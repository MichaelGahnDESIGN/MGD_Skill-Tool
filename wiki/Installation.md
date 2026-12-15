# 📥 Installation

## Claude Code
```text
/plugin marketplace add MichaelGahnDESIGN/MGD_Skill-Tool
/plugin install mgd-skill-tool@mgd
```
Starte danach eine **neue Sitzung**. Ab dann prüft das Plugin bei jedem Start höchstens einmal am Tag im Hintergrund, ob es Neues gibt. Was es erledigt hat, meldet es beim nächsten Start.

Für den ersten Überblick: `/mgd-skills`. Um sofort alles zu holen: `/mgd-skills-update`.

## Codex, Gemini CLI, Cursor & Co.
```bash
curl -fsSL https://raw.githubusercontent.com/MichaelGahnDESIGN/MGD_Skill-Tool/main/install.sh | bash
python3 ~/.mgd/skill-tool/bin/mgd_skill_tool.py sync
```
Was der Installer macht:
1. Er legt den Tool-Skill in jedes vorhandene Werkzeug: `~/.codex/skills`, `~/.agents/skills` und, falls das Plugin fehlt, auch `~/.claude/skills`.
2. Er legt das Skript nach `~/.mgd/skill-tool/bin/`.
3. Er richtet einen täglichen Abgleich um 7:13 Uhr ein (abschalten mit `--ohne-taeglich`, entfernen mit `--entfernen-taeglich`).

Ein Werkzeug, dessen Ordner es auf dem Rechner nicht gibt, wird einfach übersprungen.

## Claude-Konto
1. Öffne den Release [**skills-latest**](https://github.com/MichaelGahnDESIGN/MGD_Skill-Tool/releases/tag/skills-latest).
2. Lade die gewünschten `.skill`-Dateien herunter.
3. Lade sie in Claude unter **Einstellungen → Skills** hoch.

Bei einem Update lädst du die neue Datei einfach noch einmal hoch.

## Erster Lauf auf einem Rechner mit alten Kopien
Sind Skills schon installiert, prüft das Tool beim ersten `sync`:
- **Gleich wie auf GitHub?** Dann wird die Kopie stillschweigend übernommen und künftig aktualisiert.
- **Anders?** Dann gilt sie als „fremd“ und bleibt unangetastet. Mit `adopt NAME` oder `adopt --all` ersetzt du sie bewusst. Vorher wird alles gesichert.
