#!/usr/bin/env python3
"""MGD Skill-Tool: alle MGD-Skills finden, installieren und aktuell halten.

Nur Python-Standardbibliothek. Befehle:
  discover   GitHub nach Skill-Repos durchsuchen und skills.json schreiben
  status     Zeigen, was installiert ist und was neuer ist
  sync       Neue Skills installieren und unveränderte Kopien aktualisieren
  adopt      Eine vorhandene, nicht verwaltete Kopie übernehmen (mit Sicherung)
  package    .skill-Pakete für das Claude-Konto bauen
  auto       Für den Session-Hook: höchstens einmal täglich sync im Hintergrund
  config     Einstellungen anzeigen oder setzen
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

VERSION = "1.0.0"
OWNER = "MichaelGahnDESIGN"
TOOL_REPO = "MGD_Skill-Tool"
MANIFEST_URL = f"https://raw.githubusercontent.com/{OWNER}/{TOOL_REPO}/main/skills.json"
MARKER = ".mgd-skill-origin.json"
HOME = Path(os.environ.get("MGD_HOME_OVERRIDE", str(Path.home())))
STATE_DIR = HOME / ".mgd" / "skill-tool"

TARGETS = {
    "claude": HOME / ".claude" / "skills",
    "codex": HOME / ".codex" / "skills",
    "agents": HOME / ".agents" / "skills",
}
DEFAULT_CONFIG = {
    "targets": ["claude", "codex", "agents"],
    "auto_update": True,
    "include_private": False,
    "exclude_skills": [],
    "manifest_url": MANIFEST_URL,
}
IGNORE = {".git", ".github", "__pycache__", ".DS_Store", ".tmp", "node_modules", MARKER}


# --------------------------------------------------------------------------- Hilfen
def log(msg: str, quiet: bool = False) -> None:
    if not quiet:
        print(msg)


def load_json(path: Path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default


def save_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    tmp.replace(path)


def config() -> dict:
    cfg = dict(DEFAULT_CONFIG)
    cfg.update(load_json(STATE_DIR / "config.json", {}))
    return cfg


def github_token() -> str | None:
    tok = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if tok:
        return tok
    if shutil.which("gh"):
        try:
            out = subprocess.run(["gh", "auth", "token"], capture_output=True, text=True, timeout=10)
            return out.stdout.strip() or None
        except (OSError, subprocess.SubprocessError):
            return None
    return None


def http_get(url: str, token: str | None = None, accept: str | None = None) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": f"mgd-skill-tool/{VERSION}"})
    if token and ("api.github.com" in url or "codeload.github.com" in url):
        req.add_header("Authorization", f"Bearer {token}")
    if accept:
        req.add_header("Accept", accept)
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.read()


def api(path: str, token: str | None) -> object:
    return json.loads(http_get(f"https://api.github.com/{path}", token, "application/vnd.github+json"))


def frontmatter(text: str) -> dict:
    """Liest name/description aus dem YAML-Kopf (einfacher Parser, ohne PyYAML)."""
    m = re.match(r"^---\s*\n(.*?)\n---", text, re.S)
    if not m:
        return {}
    data, key, buf = {}, None, []
    for line in m.group(1).splitlines():
        top = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", line)
        if top:
            if key:
                data[key] = " ".join(buf).strip()
            key, val = top.group(1), top.group(2).strip()
            buf = [] if val in (">-", ">", "|", "|-", "") else [val.strip("\"'")]
        elif key and line.startswith((" ", "\t")):
            buf.append(line.strip())
    if key:
        data[key] = " ".join(buf).strip()
    return data


def tree_hash(folder: Path) -> str:
    h = hashlib.sha256()
    for p in sorted(folder.rglob("*")):
        rel = p.relative_to(folder)
        if any(part in IGNORE for part in rel.parts) or not p.is_file():
            continue
        h.update(str(rel).replace(os.sep, "/").encode())
        h.update(b"\0")
        h.update(p.read_bytes())
        h.update(b"\0")
    return h.hexdigest()


def copy_tree(src: Path, dst: Path) -> None:
    def ignore(_d, names):
        return [n for n in names if n in IGNORE]
    shutil.copytree(src, dst, ignore=ignore, symlinks=False)


# --------------------------------------------------------------------------- discover
def repo_slug(repo: str, fam: dict) -> str:
    """Name für Skills ohne eigenen Namen: Befehl aus family.json oder gekürzter Repo-Name."""
    if fam.get("befehl", "").startswith("/"):
        return fam["befehl"][1:]
    s = re.sub(r"(?i)^mgd[-_]|[-_]skill$", "", repo)
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def version_key(v: str | None) -> tuple:
    return tuple(int(x) if x.isdigit() else 0 for x in re.split(r"[.\-]", (v or "0").lstrip("vV")))

def find_skills_in_tree(paths: list[str]) -> list[str]:
    """Liefert die Ordner (relativ zum Repo, '' = Wurzel), die eine SKILL.md enthalten."""
    dirs = []
    for p in paths:
        if p == "SKILL.md" or p.endswith("/SKILL.md"):
            d = p[: -len("SKILL.md")].rstrip("/")
            if any(part.startswith(".") for part in d.split("/") if part):
                continue  # z. B. .claude/… oder .codex/… – Kopien, keine Quellen
            if re.search(r"(^|/)(tests?|examples?|templates?|vorlagen?|vendor|node_modules)(/|$)", d):
                continue
            dirs.append(d)
    return sorted(set(dirs))


def discover(args) -> int:
    token = github_token()
    if not token:
        log("Hinweis: Ohne GitHub-Token gilt ein Limit von 60 Anfragen pro Stunde.")
    repos, page = [], 1
    while True:
        batch = api(f"users/{OWNER}/repos?per_page=100&page={page}&type=owner", token)
        repos += batch
        if len(batch) < 100:
            break
        page += 1
    if args.private and token:
        try:
            mine = api("user/repos?per_page=100&affiliation=owner&visibility=private", token)
            repos += [r for r in mine if r["owner"]["login"].lower() == OWNER.lower()]
        except urllib.error.HTTPError:
            log("Private Repos nicht lesbar – übersprungen.")

    family = {}
    try:
        fam = json.loads(http_get(
            f"https://raw.githubusercontent.com/{OWNER}/MGD_Todo_SKILL/main/skills/repo-update/family.json"))
        family = {r["repo"]: r for r in fam.get("repos", [])}
    except (urllib.error.URLError, ValueError, KeyError):
        pass

    out = []
    for r in sorted(repos, key=lambda r: r["name"].lower()):
        if r.get("archived") or r.get("fork") or r["name"] == TOOL_REPO or r.get("size", 1) == 0:
            continue
        branch = r.get("default_branch", "main")
        try:
            tree = api(f"repos/{OWNER}/{r['name']}/git/trees/{branch}?recursive=1", token)
        except urllib.error.HTTPError:
            continue
        files = [t["path"] for t in tree.get("tree", []) if t.get("type") == "blob"]
        dirs = find_skills_in_tree(files)
        if not dirs:
            continue
        commit = tree.get("sha", "")
        release = None
        try:
            rel = api(f"repos/{OWNER}/{r['name']}/releases/latest", token)
            release = rel.get("tag_name")
        except urllib.error.HTTPError:
            pass
        fam = family.get(r["name"], {})
        skills = []
        for d in dirs:
            raw = f"https://raw.githubusercontent.com/{OWNER}/{r['name']}/{commit}/{(d + '/') if d else ''}SKILL.md"
            try:
                text = http_get(raw).decode("utf-8", "replace")
            except urllib.error.URLError:
                continue
            fm = frontmatter(text)
            if not fm.get("name"):
                if len(dirs) > 1:
                    continue  # SKILL.md ohne Kopf in einem Repo mit mehreren: Vorlage/Notiz, kein Skill
                fm["name"] = repo_slug(r["name"], fam)
            ver = re.search(r"^\s*version:\s*[\"']?([\w.\-]+)", text.split("\n---", 1)[0], re.M)
            skills.append({"name": fm["name"], "path": d, "description": fm.get("description", "")[:300],
                           "version": ver.group(1) if ver else None})
        if not skills:
            continue
        out.append({
            "repo": r["name"],
            "url": r["html_url"],
            "private": bool(r.get("private")),
            "description": r.get("description") or fam.get("kurz", ""),
            "command": fam.get("befehl", ""),
            "category": fam.get("kategorie", ""),
            "branch": branch,
            "commit": commit,
            "release": release,
            "pushed_at": r.get("pushed_at"),
            "skills": skills,
        })
    manifest = {
        "tool_version": VERSION,
        "owner": OWNER,
        "generated_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "repos": out,
    }
    target = Path(args.output)
    old = load_json(target, {})
    save_json(target, manifest)
    for doc in args.readme or []:
        update_marked(Path(doc), render_table(manifest))
    n = sum(len(r["skills"]) for r in out)
    log(f"{len(out)} Skill-Repos mit {n} Skills gefunden → {target}")
    old_repos = {r["repo"]: r.get("commit") for r in old.get("repos", [])}
    for r in out:
        if r["repo"] not in old_repos:
            log(f"  NEU: {r['repo']}")
        elif old_repos[r["repo"]] != r["commit"]:
            log(f"  geändert: {r['repo']} ({r['release'] or r['commit'][:7]})")
    return 0


def render_table(manifest: dict) -> str:
    rows = ["| Skill-Repo | Befehl | Skills | Version | Wofür |", "|---|---|---|---|---|"]
    for r in manifest.get("repos", []):
        if r.get("private"):
            continue
        names = ", ".join(f"`{s['name']}`" for s in r["skills"][:8]) + (" …" if len(r["skills"]) > 8 else "")
        ver = r.get("release") or r.get("commit", "")[:7]
        desc = (r.get("description") or "").replace("|", "/")
        rows.append(f"| [{r['repo']}]({r['url']}) | {r.get('command') or '–'} | {names} | {ver} | {desc} |")
    n = sum(len(r["skills"]) for r in manifest.get("repos", []) if not r.get("private"))
    stamp = manifest.get("generated_at", "")[:10]
    return "\n".join(rows) + f"\n\n**{n} Skills** in {len(rows) - 2} Repos · automatisch aktualisiert am {stamp}\n"


def update_marked(path: Path, block: str) -> None:
    if not path.exists():
        return
    text = path.read_text(encoding="utf-8")
    new = re.sub(r"(<!-- MGD-SKILLS:START -->\n).*?(<!-- MGD-SKILLS:END -->)",
                 lambda m: m.group(1) + block + m.group(2), text, flags=re.S)
    if new != text:
        path.write_text(new, encoding="utf-8")


# --------------------------------------------------------------------------- manifest laden
def load_manifest(args) -> dict:
    cfg = config()
    if getattr(args, "manifest", None):
        return load_json(Path(args.manifest), {"repos": []})
    cache = STATE_DIR / "skills.json"
    try:
        data = json.loads(http_get(cfg["manifest_url"]))
        save_json(cache, data)
    except (urllib.error.URLError, ValueError) as exc:
        data = load_json(cache, None)
        if data is None:
            raise SystemExit(f"Manifest nicht erreichbar ({exc}) und kein Zwischenstand vorhanden.")
        log("Offline – nutze den letzten bekannten Stand.")
    if cfg.get("include_private"):
        local = load_json(STATE_DIR / "private-skills.json", {"repos": []})
        data["repos"] = data.get("repos", []) + [r for r in local.get("repos", []) if r.get("private")]
    return data


def wanted_skills(manifest: dict) -> list[tuple[dict, dict, str]]:
    """(repo, skill, ordnername) – erste Fundstelle eines Namens gewinnt."""
    """Bei gleichem Namen in mehreren Repos gewinnt die höhere Skill-Version, danach der jüngere Push."""
    excl = set(config().get("exclude_skills", []))
    best: dict[str, tuple[dict, dict]] = {}
    for repo in manifest.get("repos", []):
        for sk in repo.get("skills", []):
            folder = re.sub(r"[^A-Za-z0-9._-]", "-", sk["name"])
            if folder in excl:
                continue
            cur = best.get(folder)
            rank = (version_key(sk.get("version")), repo.get("pushed_at") or "")
            if cur is None or rank > (version_key(cur[1].get("version")), cur[0].get("pushed_at") or ""):
                best[folder] = (repo, sk)
    return [(r, s, f) for f, (r, s) in sorted(best.items())]


# --------------------------------------------------------------------------- status
def classify(dest: Path, repo: dict) -> str:
    """neu | aktuell | veraltet | geändert | fremd"""
    if not dest.exists():
        return "neu"
    marker = load_json(dest / MARKER, None)
    if not marker:
        return "fremd"
    if tree_hash(dest) != marker.get("hash"):
        return "geändert"
    return "aktuell" if marker.get("commit") == repo.get("commit") else "veraltet"


def selected_targets(args) -> list[str]:
    t = getattr(args, "target", None) or "all"
    return config()["targets"] if t == "all" else [t]


def status(args) -> int:
    manifest = load_manifest(args)
    items = wanted_skills(manifest)
    for tname in selected_targets(args):
        base = TARGETS[tname]
        counts: dict[str, list[str]] = {}
        for repo, _sk, folder in items:
            counts.setdefault(classify(base / folder, repo), []).append(folder)
        log(f"\n[{tname}] {base}")
        for state in ("veraltet", "neu", "geändert", "fremd", "aktuell"):
            names = counts.get(state, [])
            if names:
                show = ", ".join(names) if state != "aktuell" else f"{len(names)} Skills"
                log(f"  {state:9} {show}")
    log("\nveraltet/neu → `sync` erledigt das. geändert/fremd → bleibt unangetastet (siehe `adopt`).")
    return 0


# --------------------------------------------------------------------------- download
_tar_cache: dict[str, Path] = {}


def fetch_repo(repo: dict, workdir: Path) -> Path:
    key = f"{repo['repo']}@{repo['commit']}"
    if key in _tar_cache:
        return _tar_cache[key]
    url = f"https://codeload.github.com/{OWNER}/{repo['repo']}/tar.gz/{repo['commit']}"
    data = http_get(url, github_token() if repo.get("private") else None)
    dest = workdir / repo["repo"]
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tar:
        for m in tar.getmembers():  # Schutz vor Pfad-Tricks im Archiv
            if m.name.startswith("/") or ".." in Path(m.name).parts or m.issym() or m.islnk():
                raise SystemExit(f"Unsicherer Archivinhalt in {repo['repo']}: {m.name}")
        tar.extractall(dest)
    root = next(p for p in dest.iterdir() if p.is_dir())
    _tar_cache[key] = root
    return root


def install_one(src: Path, dest: Path, repo: dict, sk: dict, backup_root: Path) -> None:
    if dest.exists():
        bdir = backup_root / dest.parent.parent.name / dest.name
        bdir.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(dest), str(bdir))
    tmp = dest.parent / f".{dest.name}.neu"
    if tmp.exists():
        shutil.rmtree(tmp)
    copy_tree(src, tmp)
    marker = {
        "repo": repo["repo"], "path": sk["path"], "commit": repo["commit"],
        "release": repo.get("release"), "installed_at": dt.datetime.now().isoformat(timespec="seconds"),
        "tool": f"mgd-skill-tool {VERSION}",
    }
    marker["hash"] = tree_hash(tmp)
    save_json(tmp / MARKER, marker)
    tmp.rename(dest)


def sync(args, quiet: bool = False) -> int:
    manifest = load_manifest(args)
    items = wanted_skills(manifest)
    stamp = dt.datetime.now().strftime("%Y-%m-%d_%H%M%S")
    backup_root = STATE_DIR / "backups" / stamp
    report = {"neu": [], "aktualisiert": [], "übernommen": [], "übersprungen": []}
    with tempfile.TemporaryDirectory(prefix="mgd-skill-") as wd:
        work = Path(wd)
        for tname in selected_targets(args):
            base = TARGETS[tname]
            if not base.parent.exists():
                log(f"[{tname}] {base.parent} fehlt – Werkzeug nicht installiert, übersprungen.", quiet)
                continue
            base.mkdir(parents=True, exist_ok=True)
            for repo, sk, folder in items:
                if args.only and folder not in args.only:
                    continue
                dest = base / folder
                state = classify(dest, repo)
                if state == "aktuell":
                    continue
                if state == "fremd" and not args.dry_run:
                    try:  # identisch zur Quelle? Dann einfach als verwaltet markieren
                        root = fetch_repo(repo, work)
                        src = root / sk["path"] if sk["path"] else root
                        if tree_hash(src) == tree_hash(dest):
                            mark = {"repo": repo["repo"], "path": sk["path"], "commit": repo["commit"],
                                    "release": repo.get("release"), "tool": f"mgd-skill-tool {VERSION}",
                                    "installed_at": dt.datetime.now().isoformat(timespec="seconds")}
                            mark["hash"] = tree_hash(dest)
                            save_json(dest / MARKER, mark)
                            report["übernommen"].append(f"{tname}:{folder}")
                            continue
                    except (urllib.error.URLError, OSError):
                        pass
                if state in ("geändert", "fremd"):
                    report["übersprungen"].append(f"{tname}:{folder} ({state})")
                    continue
                if args.dry_run:
                    report["neu" if state == "neu" else "aktualisiert"].append(f"{tname}:{folder} (Probelauf)")
                    continue
                try:
                    root = fetch_repo(repo, work)
                    src = root / sk["path"] if sk["path"] else root
                    install_one(src, dest, repo, sk, backup_root)
                    report["neu" if state == "neu" else "aktualisiert"].append(f"{tname}:{folder}")
                except (urllib.error.URLError, OSError) as exc:
                    report["übersprungen"].append(f"{tname}:{folder} (Fehler: {exc})")
    for k, v in report.items():
        if v:
            log(f"{k}: {', '.join(v)}", quiet and k == "übersprungen")
    if not any(report.values()):
        log("Alles aktuell.", quiet)
    if backup_root.exists():
        log(f"Sicherung: {backup_root}", quiet)
    save_json(STATE_DIR / "last-sync.json", {"at": stamp, **report})
    return 0


def adopt(args) -> int:
    """Eine fremde oder geänderte Kopie bewusst durch die GitHub-Fassung ersetzen (mit Sicherung)."""
    manifest = load_manifest(args)
    stamp = dt.datetime.now().strftime("%Y-%m-%d_%H%M%S")
    backup_root = STATE_DIR / "backups" / stamp
    with tempfile.TemporaryDirectory(prefix="mgd-skill-") as wd:
        for tname in selected_targets(args):
            for repo, sk, folder in wanted_skills(manifest):
                if not args.all and folder != args.name:
                    continue
                dest = TARGETS[tname] / folder
                if not dest.parent.exists() or (args.all and classify(dest, repo) not in ("fremd", "geändert")):
                    continue
                root = fetch_repo(repo, Path(wd))
                install_one(root / sk["path"] if sk["path"] else root, dest, repo, sk, backup_root)
                log(f"{tname}:{folder} übernommen (alte Fassung in {backup_root})")
    return 0


# --------------------------------------------------------------------------- package
def package(args) -> int:
    manifest = load_manifest(args)
    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="mgd-skill-") as wd:
        for repo, sk, folder in wanted_skills(manifest):
            if repo.get("private") or (args.only and folder not in args.only):
                continue
            root = fetch_repo(repo, Path(wd))
            src = root / sk["path"] if sk["path"] else root
            zpath = out / f"{folder}.skill"
            with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
                for p in sorted(src.rglob("*")):
                    rel = p.relative_to(src)
                    if p.is_file() and not any(part in IGNORE for part in rel.parts):
                        if not sk["path"] and rel.parts[0] == "skills":
                            continue  # Unter-Skills kommen als eigene Pakete
                        z.write(p, Path(folder) / rel)
            log(f"  {zpath.name}")
    log(f"Pakete in {out}. Im Claude-Konto unter Einstellungen → Skills hochladen.")
    return 0


# --------------------------------------------------------------------------- auto / config
def auto(args) -> int:
    """Vom Session-Hook aufgerufen. Meldet das letzte Ergebnis und startet höchstens 1×/Tag sync im Hintergrund."""
    cfg = config()
    last = load_json(STATE_DIR / "last-sync.json", {})
    seen = STATE_DIR / "last-reported"
    if last and (not seen.exists() or seen.read_text() != last.get("at")):
        parts = [f"{len(last[k])} {k}" for k in ("neu", "aktualisiert") if last.get(k)]
        if parts:
            print(f"MGD Skill-Tool: {', '.join(parts)} ({', '.join(last.get('neu', []) + last.get('aktualisiert', []))[:400]}). "
                  "Neue Fassungen gelten ab der nächsten Sitzung.")
        seen.parent.mkdir(parents=True, exist_ok=True)
        seen.write_text(last.get("at", ""))
    if not cfg.get("auto_update", True):
        return 0
    stampf = STATE_DIR / "last-auto"
    if stampf.exists() and time.time() - stampf.stat().st_mtime < 20 * 3600:
        return 0
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    stampf.touch()
    if args.foreground:
        return sync(argparse.Namespace(target="all", only=None, dry_run=False, manifest=None), quiet=True)
    logf = open(STATE_DIR / "auto.log", "a")
    subprocess.Popen([sys.executable, os.path.abspath(__file__), "auto", "--foreground"],
                     stdout=logf, stderr=logf, stdin=subprocess.DEVNULL, start_new_session=True)
    return 0


def config_cmd(args) -> int:
    path = STATE_DIR / "config.json"
    cur = load_json(path, {})
    if args.key:
        val: object = args.value
        if args.value in ("true", "false"):
            val = args.value == "true"
        elif args.value and args.value.startswith("["):
            val = json.loads(args.value)
        cur[args.key] = val
        save_json(path, cur)
    print(json.dumps({**DEFAULT_CONFIG, **cur}, indent=2, ensure_ascii=False))
    return 0


# --------------------------------------------------------------------------- CLI
def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="mgd-skill-tool", description="Alle MGD-Skills finden, installieren, aktuell halten.")
    p.add_argument("--version", action="version", version=VERSION)
    sub = p.add_subparsers(dest="cmd", required=True)

    d = sub.add_parser("discover", help="GitHub durchsuchen und skills.json schreiben")
    d.add_argument("--output", default="skills.json")
    d.add_argument("--private", action="store_true", help="auch eigene private Repos (braucht Token)")
    d.add_argument("--readme", nargs="*", help="Dateien mit MGD-SKILLS-Markern, deren Tabelle erneuert wird")

    for name in ("status", "sync", "adopt", "package"):
        s = sub.add_parser(name)
        s.add_argument("--target", choices=["all", *TARGETS], default="all")
        s.add_argument("--manifest", help="lokale skills.json statt GitHub")
        if name in ("sync", "package"):
            s.add_argument("--only", nargs="*", help="nur diese Skills")
        if name == "sync":
            s.add_argument("--dry-run", action="store_true", help="nur anzeigen, nichts ändern")
        if name == "adopt":
            s.add_argument("name", nargs="?")
            s.add_argument("--all", action="store_true", help="alle fremden/geänderten Kopien übernehmen")
        if name == "package":
            s.add_argument("--output", default="dist")

    a = sub.add_parser("auto")
    a.add_argument("--foreground", action="store_true")
    c = sub.add_parser("config")
    c.add_argument("key", nargs="?")
    c.add_argument("value", nargs="?")

    args = p.parse_args(argv)
    if args.cmd == "adopt" and not (args.all or args.name):
        p.error("adopt braucht einen Skill-Namen oder --all")
    return {"discover": discover, "status": status, "sync": sync, "adopt": adopt,
            "package": package, "auto": auto, "config": config_cmd}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
