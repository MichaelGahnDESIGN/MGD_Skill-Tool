# 15.12.2026 – Repository angelegt

**Auftrag:** Ein öffentliches Repo, das alle MGD-Skills kennt, neue Skill-Repos und Releases selbst findet und Claude, Codex und weitere Agenten aktuell hält.

**Entscheidungen**
- Manifest und Sync statt Kopien oder Submodulen: Die Quelle bleibt das einzelne Skill-Repo.
- Erkennung über vorhandene `SKILL.md`, nicht über den Repo-Namen. So werden auch `MGD-SEO` oder `MGD_AI-Thread` gefunden.
- Schutz lokaler Anpassungen über einen Fingerabdruck (`.mgd-skill-origin.json`). Nichts wird gelöscht, alles wird vorher gesichert.
- Das Claude-Konto lässt sich nicht von außen beschreiben, deshalb gibt es `.skill`-Pakete im Release `skills-latest`.

**Prüfung:** 7 Offline-Tests (Installation, Update, Schutz, Übernahme, Paketbau, Tageslimit). Dazu ein Live-Lauf von `discover` und `sync --dry-run` auf dem Mac.
