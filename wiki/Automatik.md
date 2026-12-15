# 🌙 Automatik

| Wann | Wo | Was |
|---|---|---|
| Jede Nacht, 2:17 UTC | GitHub-Action | Sucht alle öffentlichen Repos mit `SKILL.md`, erneuert `skills.json`, README, diese Wiki-Liste und die `.skill`-Pakete |
| Bei jedem Sitzungsstart (max. 1× am Tag) | Claude-Code-Plugin | `sync` im Hintergrund, Ergebnis kommt beim nächsten Start |
| Täglich 7:13 Uhr | macOS-LaunchAgent / cron | dasselbe für Codex und weitere Agenten |

## Woran erkennt das Tool ein Skill-Repo?
An mindestens einer `SKILL.md`, im Hauptordner oder in Unterordnern wie `skills/name/`. Nicht gezählt werden archivierte Repos, Forks und Kopien in versteckten Ordnern (`.claude/`, `.codex/`) oder Testordnern.

- Eine `SKILL.md` im **Hauptordner** heißt: Das ganze Repo ist der Skill, mit Doku, Skripten und Unter-Skills.
- Eine `SKILL.md` in **Unterordnern** heißt: Jeder Unterordner wird ein eigener Skill.

## Sofort statt nachts
Unter **Actions → „Skills abgleichen“ → Run workflow** startest du den Abgleich von Hand.
