# ✍️ Neuen Skill veröffentlichen

Du musst im Skill-Tool **nichts** eintragen.

1. Lege ein **öffentliches** Repo bei `MichaelGahnDESIGN` an.
2. Lege eine `SKILL.md` mit Kopf hinein. Ohne `name:` wird nur die einzige SKILL.md eines Repos erkannt und nach dem Repo benannt:
   ```markdown
   ---
   name: mein-skill
   description: Was der Skill tut und wann er genutzt wird.
   ---
   ```
3. Optional kannst du einen Release taggen (`v1.0.0`). Er wird als Version angezeigt.
4. Spätestens in der nächsten Nacht steht der Skill in der Liste. Danach landet er beim nächsten Abgleich auf allen Rechnern.

## Tipps
- Der Name (`name:`) bestimmt den Ordnernamen. Er sollte über alle Repos hinweg **eindeutig** sein. Gibt es denselben Namen in mehreren Repos, gewinnt die höhere `version` im Kopf, bei Gleichstand das zuletzt geänderte Repo.
- Befehl, Kategorie und Kurzbeschreibung kommen aus `family.json` in MGD_Todo_SKILL. Fehlt ein Eintrag dort, nutzt das Tool die Repo-Beschreibung.
- Ein privates Repo erscheint nur lokal, über `discover --private`.
