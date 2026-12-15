# ❓ FAQ & Probleme

**Ich sehe den neuen Skill noch nicht.**
Starte eine neue Sitzung, denn laufende Sitzungen behalten den alten Stand. Prüfe außerdem mit `status`, ob er schon da ist. Die Liste wird nachts erneuert. Sofort geht es über *Actions → Run workflow*.

**`status` zeigt „fremd“.**
Die Kopie war schon da, bevor das Tool sie kannte, und weicht von GitHub ab. Mit `adopt NAME` wird sie ersetzt. Die alte Fassung liegt danach unter `~/.mgd/skill-tool/backups/`.

**Ich will eine eigene Anpassung behalten.**
Dann tu nichts. Geänderte Kopien werden nie überschrieben. Soll ein Skill gar nicht installiert werden: `config exclude_skills '["name"]'`.

**Wie mache ich ein Update rückgängig?**
Kopiere den Ordner aus `~/.mgd/skill-tool/backups/<Zeit>/` zurück.

**Funktioniert das mit ChatGPT?**
Ja, mit **Codex**. ChatGPT im Browser kennt keine Skill-Ordner.

**Meldung „Limit von 60 Anfragen“.**
Das betrifft nur `discover` auf deinem Rechner. Melde dich mit `gh auth login` an. Normale Updates brauchen die GitHub-API nicht.

**Offline?**
Dann nutzt das Tool den letzten bekannten Stand und versucht es später erneut.

**Automatik ausschalten.**
`config auto_update false`. Für den täglichen Lauf zusätzlich `install.sh --entfernen-taeglich`.
