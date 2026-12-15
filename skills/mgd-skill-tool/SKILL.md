---
name: mgd-skill-tool
description: >-
  Installiert alle MGD-Skills von GitHub und hält sie in Claude Code, Codex und
  weiteren Agenten aktuell. Für /mgd-skills, /mgd-skills-update, „sind meine Skills
  aktuell?“, neue Skill-Repos oder Releases übernehmen und .skill-Pakete fürs
  Claude-Konto bauen.
metadata:
  version: 1.0.0
---

# MGD Skill-Tool

Ein Werkzeug für alle MGD-Skills. Quelle ist immer das jeweilige GitHub-Repo von
`MichaelGahnDESIGN`. Die Liste aller Skill-Repos (`skills.json`) erneuert eine
GitHub-Action jede Nacht. Neue Repos und Releases tauchen dadurch von selbst auf.

Skript: `scripts/mgd_skill_tool.py` in diesem Skill-Ordner (nur Python 3, keine
Zusatzpakete). Im Claude-Code-Plugin: `${CLAUDE_PLUGIN_ROOT}/skills/mgd-skill-tool/scripts/mgd_skill_tool.py`.

## Befehle

| Wunsch | Aufruf |
|---|---|
| Überblick | `status` |
| Alles aktualisieren | `sync` (vorher gern `sync --dry-run`) |
| Nur ein Werkzeug | `sync --target claude` · `codex` · `agents` |
| Nur bestimmte Skills | `sync --only wissen idee` |
| Eigene Kopie durch GitHub-Fassung ersetzen | `adopt NAME` oder `adopt --all` |
| Pakete fürs Claude-Konto | `package --output dist` |
| Einstellungen | `config` · `config auto_update false` · `config exclude_skills '["name"]'` |

## Regeln

1. Zuerst `status` zeigen und kurz erklären: **neu** und **veraltet** werden
   aktualisiert. **geändert** (lokal angepasst) und **fremd** (nicht vom Tool
   installiert, weicht ab) bleiben unangetastet.
2. `adopt` nur nach ausdrücklicher Zustimmung. Jede ersetzte Fassung wird vorher
   unter `~/.mgd/skill-tool/backups/<Zeit>/` gesichert.
3. Nichts löschen. Skills, die es auf GitHub nicht mehr gibt, bleiben liegen.
4. Keine Tokens oder Passwörter ausgeben. Private Repos nur, wenn der Nutzer das
   mit `config include_private true` eingeschaltet hat und `gh` angemeldet ist.
5. Am Ende sagen: Neue Skill-Fassungen gelten erst in einer **neuen Sitzung**.

## Automatik

- **Claude Code (Plugin):** Beim Sitzungsstart prüft ein Hook höchstens einmal
  am Tag im Hintergrund und meldet das Ergebnis beim nächsten Start.
- **Codex und andere Agenten:** `install.sh` richtet auf Wunsch einen täglichen
  Lauf ein (macOS: LaunchAgent, Linux: cron).
- **Claude-Konto (claude.ai):** Das Konto kann nicht von außen beschrieben
  werden. Fertige `.skill`-Pakete liegen im Release „skills-latest“ des Repos
  und werden dort hochgeladen.
- **ChatGPT im Browser** kennt keine Skill-Ordner. Für ChatGPT gilt Codex.
