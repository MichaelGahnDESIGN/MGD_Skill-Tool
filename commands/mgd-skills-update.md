---
description: Installiert neue MGD-Skills und aktualisiert unveränderte Kopien mit Sicherung.
---

Wende den Skill `mgd-skill-tool` an und führe aus:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/mgd-skill-tool/scripts/mgd_skill_tool.py" sync $ARGUMENTS
```

Fasse das Ergebnis in einfachem Deutsch zusammen. Bei „geändert“ oder „fremd“ nichts erzwingen, sondern nachfragen, ob `adopt` gewünscht ist.
