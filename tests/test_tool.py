"""Tests ohne Netz: GitHub-Downloads werden durch lokale Ordner ersetzt."""
import importlib.util
import os
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "skills/mgd-skill-tool/scripts/mgd_skill_tool.py"


@pytest.fixture()
def tool(tmp_path, monkeypatch):
    monkeypatch.setenv("MGD_HOME_OVERRIDE", str(tmp_path / "home"))
    spec = importlib.util.spec_from_file_location("mst", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    for t in ("claude", "codex"):
        (tmp_path / "home" / f".{t}").mkdir(parents=True)
    src = tmp_path / "src" / "repo"
    (src / "skills" / "alpha").mkdir(parents=True)
    (src / "SKILL.md").write_text("---\nname: beta\ndescription: >-\n  Wurzel-Skill\n  zweite Zeile\n---\n# beta\n")
    (src / "skills" / "alpha" / "SKILL.md").write_text("---\nname: alpha\ndescription: Alpha\n---\n# a1\n")
    mod.fetch_repo = lambda repo, wd: src
    mod._src = src
    mod.TEST_MANIFEST = {"repos": [{"repo": "MGD_Test_SKILL", "commit": "c1", "release": "v1", "skills": [
        {"name": "alpha", "path": "skills/alpha"}, {"name": "beta", "path": ""}]}]}
    mod.load_manifest = lambda args: mod.TEST_MANIFEST
    return mod


def run(tool, *argv):
    return tool.main(list(argv))


def test_frontmatter_folded():
    spec = importlib.util.spec_from_file_location("m2", SCRIPT)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    fm = m.frontmatter("---\nname: x\ndescription: >-\n  eins\n  zwei\nmetadata:\n  version: 1\n---\n")
    assert fm["name"] == "x" and fm["description"] == "eins zwei"


def test_find_skills_ignores_copies_and_tests():
    spec = importlib.util.spec_from_file_location("m3", SCRIPT)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    paths = ["SKILL.md", "skills/a/SKILL.md", ".claude/skills/a/SKILL.md", "tests/x/SKILL.md", "README.md"]
    assert m.find_skills_in_tree(paths) == ["", "skills/a"]


def test_install_update_and_protect(tool):
    home = tool.HOME
    run(tool, "sync", "--target", "claude")
    a = home / ".claude/skills/alpha"
    assert (a / "SKILL.md").exists() and (a / tool.MARKER).exists()
    assert (home / ".claude/skills/beta/skills/alpha/SKILL.md").exists()  # Wurzel-Skill = ganzes Repo
    assert tool.classify(a, tool.TEST_MANIFEST["repos"][0]) == "aktuell"

    # neue Version auf GitHub → wird aktualisiert, mit Sicherung
    (tool._src / "skills/alpha/SKILL.md").write_text("---\nname: alpha\n---\n# a2\n")
    tool.TEST_MANIFEST["repos"][0]["commit"] = "c2"
    run(tool, "sync", "--target", "claude")
    assert "# a2" in (a / "SKILL.md").read_text()
    assert list((tool.STATE_DIR / "backups").rglob("alpha"))

    # lokale Änderung → bleibt unangetastet
    (a / "SKILL.md").write_text("meine Anpassung")
    tool.TEST_MANIFEST["repos"][0]["commit"] = "c3"
    run(tool, "sync", "--target", "claude")
    assert (a / "SKILL.md").read_text() == "meine Anpassung"


def test_foreign_identical_is_adopted_foreign_different_skipped(tool):
    home = tool.HOME
    same = home / ".codex/skills/alpha"
    shutil.copytree(tool._src / "skills/alpha", same)
    other = home / ".codex/skills/beta"
    other.mkdir(parents=True)
    (other / "SKILL.md").write_text("eigene Fassung")
    run(tool, "sync", "--target", "codex")
    assert (same / tool.MARKER).exists()
    assert not (other / tool.MARKER).exists()
    run(tool, "adopt", "--all", "--target", "codex")
    assert (other / tool.MARKER).exists()
    assert list((tool.STATE_DIR / "backups").rglob("beta"))


def test_missing_tool_dir_is_skipped(tool):
    run(tool, "sync", "--target", "agents")
    assert not (tool.HOME / ".agents").exists()


def test_package(tool, tmp_path):
    run(tool, "package", "--output", str(tmp_path / "dist"))
    names = zipfile.ZipFile(tmp_path / "dist/beta.skill").namelist()
    assert "beta/SKILL.md" in names and not any("skills/alpha" in n for n in names)
    assert "alpha/SKILL.md" in zipfile.ZipFile(tmp_path / "dist/alpha.skill").namelist()


def test_auto_runs_once_per_day(tool, monkeypatch):
    calls = []
    monkeypatch.setattr(tool.subprocess, "Popen", lambda *a, **k: calls.append(a))
    run(tool, "auto")
    run(tool, "auto")
    assert len(calls) == 1


def test_duplicate_prefers_higher_version_then_newer_push(tool):
    m = {"repos": [
        {"repo": "A", "commit": "1", "pushed_at": "2026-12-01", "skills": [{"name": "w", "path": "a", "version": "1.2.0"}]},
        {"repo": "B", "commit": "2", "pushed_at": "2026-11-01", "skills": [{"name": "w", "path": "b", "version": "1.10.0"}]},
        {"repo": "C", "commit": "3", "pushed_at": "2026-12-09", "skills": [{"name": "x", "path": "c"}]},
        {"repo": "D", "commit": "4", "pushed_at": "2026-12-10", "skills": [{"name": "x", "path": "d"}]},
    ]}
    got = {f: r["repo"] for r, _s, f in tool.wanted_skills(m)}
    assert got == {"w": "B", "x": "D"}


def test_repo_slug(tool):
    assert tool.repo_slug("MGD_BugReport_SKILL", {"befehl": "/bugreport"}) == "bugreport"
    assert tool.repo_slug("MGD_Software-Updater_SKILL", {}) == "software-updater"
