# 🎛️ Befehle

Aufruf: `python3 ~/.mgd/skill-tool/bin/mgd_skill_tool.py <befehl>`. Im Claude-Code-Plugin erledigen das `/mgd-skills` und `/mgd-skills-update`.

| Befehl | Wirkung |
|---|---|
| `status` | Überblick pro Werkzeug |
| `sync` | Neue holen, veraltete ersetzen (mit Sicherung) |
| `sync --dry-run` | Nur anzeigen, was passieren würde |
| `sync --target claude\|codex\|agents` | Nur ein Werkzeug |
| `sync --only NAME …` | Nur bestimmte Skills |
| `adopt NAME` | Eine fremde oder geänderte Kopie durch die GitHub-Fassung ersetzen |
| `adopt --all` | Alle fremden und geänderten Kopien ersetzen |
| `package --output dist` | `.skill`-Pakete bauen |
| `discover` | GitHub selbst durchsuchen (macht sonst die Nacht-Action) |
| `config` | Einstellungen zeigen |
| `config KEY WERT` | Einstellung setzen |

## Was bedeuten die Zustände?
| Zustand | Bedeutung | Was `sync` tut |
|---|---|---|
| **aktuell** | Entspricht GitHub | nichts |
| **neu** | Noch nicht installiert | installieren |
| **veraltet** | Auf GitHub gibt es Neueres | mit Sicherung ersetzen |
| **geändert** | Du hast die Kopie angepasst | **nichts**, nur melden |
| **fremd** | Nicht vom Tool installiert und anders als GitHub | **nichts**, nur melden |

## Einstellungen
| Schlüssel | Standard | Bedeutung |
|---|---|---|
| `targets` | `["claude","codex","agents"]` | Welche Werkzeuge versorgt werden |
| `auto_update` | `true` | Täglicher Abgleich an oder aus |
| `include_private` | `false` | Private Skills aus `discover --private` einbeziehen |
| `exclude_skills` | `[]` | Diese Skills nie installieren |

Beispiel: `config exclude_skills '["foundry-vtt"]'`

## Private Skills
```bash
gh auth login
python3 ~/.mgd/skill-tool/bin/mgd_skill_tool.py discover --private --output ~/.mgd/skill-tool/private-skills.json
python3 ~/.mgd/skill-tool/bin/mgd_skill_tool.py config include_private true
```
Die Liste bleibt auf deinem Rechner. Wiederhole `discover --private`, wenn du ein neues privates Skill-Repo angelegt hast.
