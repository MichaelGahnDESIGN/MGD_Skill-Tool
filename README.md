<!-- MGD-HEADER -->
<p align="center"><a href="https://Michael-Gahn.de"><img src="assets/mgd-logo.png" alt="Michael Gahn DESIGN" width="48"></a></p>

<p align="center"><img src="assets/banner.svg" alt="MGD Skill-Tool" width="100%"></p>

<p align="center">
  <img alt="Lizenz" src="https://img.shields.io/github/license/MichaelGahnDESIGN/MGD_Skill-Tool?label=Lizenz">
  <a href="https://github.com/MichaelGahnDESIGN/MGD_Skill-Tool/releases/tag/skills-latest"><img alt="Skill-Pakete" src="https://img.shields.io/badge/Skill--Pakete-skills--latest-0f9b8e"></a>
  <a href="https://github.com/MichaelGahnDESIGN/MGD_Skill-Tool/actions/workflows/skills-sync.yml"><img alt="Nächtlicher Abgleich" src="https://img.shields.io/github/actions/workflow/status/MichaelGahnDESIGN/MGD_Skill-Tool/skills-sync.yml?label=n%C3%A4chtlicher%20Abgleich"></a>
  <img alt="Sprache" src="https://img.shields.io/badge/Sprache-Python%203-2f6fed">
  <a href="https://Michael-Gahn.de"><img alt="by Michael Gahn DESIGN" src="https://img.shields.io/badge/by-Michael%20Gahn%20DESIGN-cd1616"></a>
</p>
<!-- /MGD-HEADER -->

# 🧰 MGD Skill-Tool

**Ein Werkzeug für alle MGD-Skills: Es findet neue Skill-Repos und Releases von selbst und hält deine KI-Werkzeuge automatisch aktuell.**
Für Claude Code, ChatGPT Codex, das Claude-Konto und weitere Agenten wie Gemini CLI, Cursor oder Kiro. Kein Server und keine Datenbank. Es braucht nur Python 3, und das ist auf dem Mac schon da.

<p align="center">
  <b>/mgd-skills</b> · <b>/mgd-skills-update</b> · <b>status</b> · <b>sync</b> · <b>adopt</b> · <b>package</b>
</p>

> [!TIP]
> **Einmal installieren, nie wieder von Hand aktualisieren.** Jede Nacht schaut GitHub nach neuen Skills. Deine Rechner holen sich das Neue beim nächsten Start selbst.

---

## ✨ Was kann das Tool?

| | Funktion | Was passiert |
|---|---|---|
| 🔭 | **Neue Skills finden** | Jede Nacht durchsucht eine GitHub-Action alle öffentlichen Repos von MichaelGahnDESIGN. Jedes Repo mit einer `SKILL.md` wird erkannt, auch ein ganz neues. |
| 🏷️ | **Releases erkennen** | Für jedes Repo werden der neueste Stand und die Release-Version gespeichert (`skills.json`). |
| 🔄 | **Automatisch aktualisieren** | Neue Skills kommen dazu, veraltete werden ersetzt. Vorher wird alles gesichert. |
| 🛡️ | **Deine Änderungen schützen** | Hast du einen Skill selbst angepasst, bleibt er unangetastet. Das Tool sagt dir nur Bescheid. |
| 🧩 | **Überall installieren** | Claude Code, Codex und `~/.agents/skills` (Gemini CLI, Cursor, Kiro und Co.). |
| 📦 | **Pakete fürs Claude-Konto** | Fertige `.skill`-Dateien liegen immer aktuell im Release [`skills-latest`](https://github.com/MichaelGahnDESIGN/MGD_Skill-Tool/releases/tag/skills-latest). |
| 🔒 | **Private Skills** | Auf Wunsch auch deine privaten Repos, nur lokal und mit deinem `gh`-Login. Sie landen nie im öffentlichen Repo. |

---

## 🧭 So funktioniert es

```mermaid
flowchart LR
    subgraph GitHub
      R1[MGD_Todo_SKILL]
      R2[MGD_DEV_SKILL]
      R3[… jedes neue Skill-Repo]
      A[🌙 Nacht-Action<br/>sucht & prüft] --> M[(skills.json)]
      A --> P[📦 Release<br/>skills-latest]
      R1 & R2 & R3 --> A
    end
    M --> T{{🧰 MGD Skill-Tool<br/>auf deinem Rechner}}
    T --> C[Claude Code<br/>~/.claude/skills]
    T --> X[Codex / ChatGPT<br/>~/.codex/skills]
    T --> G[Weitere Agenten<br/>~/.agents/skills]
    P --> K[Claude-Konto<br/>.skill hochladen]
```

**Wichtig:** Die Quelle bleibt immer das einzelne Skill-Repo. Das Tool kopiert nichts dauerhaft in dieses Repo, sondern führt nur die Liste. Neue Funktionen veröffentlichst du also wie gewohnt im jeweiligen Skill-Repo, den Rest erledigt das Tool.

---

## 🚀 In 2 Schritten starten

### Claude Code (als Plugin)

```text
/plugin marketplace add MichaelGahnDESIGN/MGD_Skill-Tool
/plugin install mgd-skill-tool@mgd
```

Danach prüft das Plugin bei jedem Sitzungsstart höchstens einmal am Tag im Hintergrund. Was es erledigt hat, siehst du beim nächsten Start. Mit `/mgd-skills` bekommst du jederzeit einen Überblick.

### Codex, Gemini CLI, Cursor & Co. (und Claude Code ohne Plugin)

```bash
curl -fsSL https://raw.githubusercontent.com/MichaelGahnDESIGN/MGD_Skill-Tool/main/install.sh | bash
python3 ~/.mgd/skill-tool/bin/mgd_skill_tool.py sync
```

Der Installer richtet einen **täglichen Abgleich um 7:13 Uhr** ein (macOS: LaunchAgent, Linux: cron). Ohne diesen Abgleich: `--ohne-taeglich`.

### Claude-Konto (claude.ai)

Lade aus dem Release [`skills-latest`](https://github.com/MichaelGahnDESIGN/MGD_Skill-Tool/releases/tag/skills-latest) die gewünschten `.skill`-Dateien herunter. Im Konto lädst du sie dann unter **Einstellungen → Skills** hoch. Das Konto lässt sich nicht von außen beschreiben, deshalb bleibt dieser eine Schritt Handarbeit.

> [!NOTE]
> **ChatGPT im Browser** kennt keine Skill-Ordner. Für ChatGPT nutzt du **Codex**, und das wird voll unterstützt.

---

## 🎛️ Befehle

| Befehl | Was passiert |
|---|---|
| `status` | Zeigt pro Werkzeug: **neu**, **veraltet**, **geändert**, **fremd**, **aktuell** |
| `sync` | Holt Neues und aktualisiert Veraltetes mit Sicherung (`--dry-run` zeigt es nur an) |
| `sync --target codex` | Nur ein Werkzeug: `claude`, `codex` oder `agents` |
| `sync --only wissen idee` | Nur bestimmte Skills |
| `adopt NAME` / `adopt --all` | Eigene oder fremde Kopie bewusst durch die GitHub-Fassung ersetzen (mit Sicherung) |
| `package` | `.skill`-Pakete selbst bauen |
| `discover --private` | Auch private Repos suchen (nur lokal, braucht `gh auth login`) |
| `config auto_update false` | Automatik ausschalten |
| `config exclude_skills '["name"]'` | Einzelne Skills nie installieren |

Alle Befehle: `python3 ~/.mgd/skill-tool/bin/mgd_skill_tool.py <befehl>`. Im Claude-Code-Plugin erledigen das `/mgd-skills` und `/mgd-skills-update` für dich.

---

## 🛡️ Sicherheit

- **Nichts geht verloren:** Vor jedem Ersetzen kommt eine Sicherung nach `~/.mgd/skill-tool/backups/<Datum>/`. Gelöscht wird nie etwas.
- **Deine Anpassungen bleiben:** Jede installierte Kopie bekommt einen Fingerabdruck. Weicht er ab, wird nicht überschrieben.
- **Genau der geprüfte Stand:** Geladen wird der Commit aus `skills.json`. Archive mit unsicheren Pfaden werden abgelehnt.
- **Keine Geheimnisse:** Tokens werden nie gespeichert oder ausgegeben. Private Repos tauchen nie in der öffentlichen Liste auf.
- **Neue Fassungen gelten ab der nächsten Sitzung.** Laufende KI-Sitzungen behalten ihren alten Stand.

---

## 📚 Alle Skills

<!-- MGD-SKILLS:START -->
| Skill-Repo | Befehl | Skills | Version | Wofür |
|---|---|---|---|---|
| [MGD-DevOS](https://github.com/MichaelGahnDESIGN/MGD-DevOS) | – | `mgd-devos`, `commerce-content`, `repository-documentation` | v0.6.0 | Lokale Desktop-Zentrale (Flutter) für Projekt-Dashboards in Tabs: macOS, Windows, Linux. |
| [MGD-Foundry-VTT_Skill](https://github.com/MichaelGahnDESIGN/MGD-Foundry-VTT_Skill) | /vttl-notizbuch | `vttl-notizbuch` | e599a61 | Werkzeuge und Anleitungen für Foundry Virtual Tabletop und D&D-Notizbücher (Skill /vttl-Notizbuch). |
| [MGD-GameDev-Skill](https://github.com/MichaelGahnDESIGN/MGD-GameDev-Skill) | – | `mgd-gamedev` | 8387d3c |  |
| [MGD-Maintenance-WordPress](https://github.com/MichaelGahnDESIGN/MGD-Maintenance-WordPress) | – | `mgd-plugin-builder` | v2.5.12 | Gestaltbarer WordPress-Wartungsmodus mit geschützter Vorschau, klaren Zugriffsregeln und GitHub-Updates. |
| [MGD-Motion-Graphics-Video-Skill](https://github.com/MichaelGahnDESIGN/MGD-Motion-Graphics-Video-Skill) | /mgd-video | `mgd-anime`, `mgd-erklaervideo`, `mgd-logo-animation`, `mgd-loop`, `mgd-motion`, `mgd-motion-graphic-animation`, `mgd-motion-graphics-video`, `mgd-produktvideo` … | v0.4.0 | MGD Motion Graphics Video Skill: Reels, YouTube-Videos, Werbefilme und Animationen mit lokalen Tools, ECC und geprüften Exporten. |
| [MGD-Plattform-Builder](https://github.com/MichaelGahnDESIGN/MGD-Plattform-Builder) | – | `platform`, `anmeldung`, `code-kommentare`, `datenschutz`, `mgd-plugin-builder`, `mgd-system-resources`, `notification-center`, `stripe-settings` … | v0.16.1 | AI-Agenten-gesteuerter Plattform- und CMS-Builder: Foundation, CLI, Briefing, Pflichtfunktionen (Versionierung, Release Notes, Credits, Rechtstexte, Light/Dark) und Starter-Templates. powered by Michael Gahn DESIGN |
| [MGD-SEO](https://github.com/MichaelGahnDESIGN/MGD-SEO) | /seo | `mgd-seo`, `mgd-akquise` | 34ac7c3 | Deutschsprachiger SEO-Skill für Codex und Claude mit lokalem Prüfkern, B2B-Akquise-Assistent und CSV-Export |
| [MGD_AI-PlayTest_SKILL](https://github.com/MichaelGahnDESIGN/MGD_AI-PlayTest_SKILL) | /playtest | `playtest` | v1.0.1 | Dieser Skill führt einen PlayTest durch der die von KI Agenten erstellte Funktionen testet. |
| [MGD_AI-Testaccount_SKILL](https://github.com/MichaelGahnDESIGN/MGD_AI-Testaccount_SKILL) | /testaccount | `testaccount` | 0af0ba2 | Testkonten per Plus-Adresse für KI-Agenten: Mails lesen, Konten verwalten, klare Sicherheitsregeln (Claude Code & Co.) |
| [MGD_AI-Thread](https://github.com/MichaelGahnDESIGN/MGD_AI-Thread) | /thread | `thread` | v1.3.0 | Skill für Claude Code & ChatGPT Codex: schreibt eine ehrliche Übergabe, bevor das Kontextfenster voll ist — damit ein neuer Thread nahtlos weiterarbeitet. |
| [MGD_AI_Skill](https://github.com/MichaelGahnDESIGN/MGD_AI_Skill) | – | `mgd-ai-skill` | 90d432d |  |
| [MGD_Autopilot_SKILL](https://github.com/MichaelGahnDESIGN/MGD_Autopilot_SKILL) | /autopilot | `autopilot` | 9dfe55f | Skill für Claude Code & ChatGPT Codex: Projektziele sicher unbeaufsichtigt abarbeiten. Vertrag vor dem Start, Validierung nach jeder Änderung, zehn Härtungsregeln aus echten Fehlschlägen, harte Sicherheitsleitplanken. |
| [MGD_BugReport_SKILL](https://github.com/MichaelGahnDESIGN/MGD_BugReport_SKILL) | /bugreport | `bugreport` | v0.1.0 | Das deutschsprachige Open-Source-Handbuch für professionelle Bug-Report-, Feedback- und QA-Systeme in Apps. |
| [MGD_DEV_SKILL](https://github.com/MichaelGahnDESIGN/MGD_DEV_SKILL) | /dev | `dev`, `fast-dev`, `mgd-design-check` | v1.5.0 | Projektneutraler DEV-Skill für Release, Sync, Backup, Cleanup, Tests und Wissensdokumentation. |
| [MGD_Divi5-Dev_SKILL](https://github.com/MichaelGahnDESIGN/MGD_Divi5-Dev_SKILL) | /divi | `divi5-dev`, `fast-dev` | v1.14.0 | Skill für Claude Code & ChatGPT Codex: professionell mit WordPress und Divi 5 entwickeln und designen. Animationen, Three.js, eigene Plugins, Child-Themes — DSGVO-konform und kommerziell nutzbar. |
| [MGD_Living-Documentation](https://github.com/MichaelGahnDESIGN/MGD_Living-Documentation) | /doku | `idee`, `living-documentation`, `project-start-assistant`, `sicherheit`, `wissen`, `wissen-ansehen` | v0.5.0 | Eine lebendige Dokumentation für deine Projekte. Vergiss keine Entscheidung und habe immer einen Überblick |
| [MGD_ProjectClean_SKILL](https://github.com/MichaelGahnDESIGN/MGD_ProjectClean_SKILL) | /projectclean | `projectclean` | v1.0.1 | Allgemeiner Abschluss- und Aufräum-Skill für KI-Agenten: Version erhöhen, testen, committen, pushen, Dokumentation aktualisieren, Backup erstellen, alte Backups löschen, Ordner aufräumen. |
| [MGD_Software-Updater_SKILL](https://github.com/MichaelGahnDESIGN/MGD_Software-Updater_SKILL) | /software-updater | `software-updater` | 1d6a38e | Skill für Claude Code & ChatGPT Codex: Update-Systeme planen und implementieren — für Desktop, Mobile, Web und Backend, mit Reifegraden, Rollback-Strategie und DSGVO-Leitplanken. |
| [MGD_Todo_SKILL](https://github.com/MichaelGahnDESIGN/MGD_Todo_SKILL) | /todo | `todo`, `board`, `dashboard-update`, `fragenkatalog`, `idee`, `living-doku-update`, `messageboard-update`, `mgd-update` … | v1.7.0 | Universeller /todo-Skill für KI-Agenten (Claude Code & ChatGPT Codex): sortierbare, durchsuchbare TODO.html im eigenen Repo — kein Service, kein Framework. |
| [Spreadshirt-Produkt-Design-Skill](https://github.com/MichaelGahnDESIGN/Spreadshirt-Produkt-Design-Skill) | – | `spreadshirt-product-design` | d087843 | Spreadshirt Produkt-Design Skill |

**71 Skills** in 20 Repos · automatisch aktualisiert am 2027-01-01
<!-- MGD-SKILLS:END -->

---

## 📖 Dokumentation

- [Wiki: Start](https://github.com/MichaelGahnDESIGN/MGD_Skill-Tool/wiki)
- [Installation](wiki/Installation.md) · [Befehle](wiki/Befehle.md) · [Automatik](wiki/Automatik.md)
- [Für Skill-Autoren: neuen Skill veröffentlichen](wiki/Neuen-Skill-veroeffentlichen.md)
- [Fragen & Probleme](wiki/FAQ.md)
- [Änderungen (CHANGELOG)](CHANGELOG.md)

<!-- MGD-RELATED:START -->
## Skill-Empfehlungen

| Skill | Befehl | Wofür |
|---|---|---|
| [MGD_Todo_SKILL](https://github.com/MichaelGahnDESIGN/MGD_Todo_SKILL) | `/todo` | Aufgaben, Board, `/wissen` und `/skill-update` für Projektkopien |
| [MGD_DEV_SKILL](https://github.com/MichaelGahnDESIGN/MGD_DEV_SKILL) | `/dev` | Release, Sync, Backup, Cleanup, Tests und Wissensdokumentation |
| [MGD_Living-Documentation](https://github.com/MichaelGahnDESIGN/MGD_Living-Documentation) | `/doku` | Lebendige Dokumentation: keine Entscheidung geht verloren |
<!-- MGD-RELATED:END -->

---

<p align="center"><sub>MIT-Lizenz · <a href="IMPRESSUM.md">Impressum</a> · Gemacht mit ❤️ in Plauen von <a href="https://michael-gahn.de">Michael Gahn DESIGN</a></sub></p>
