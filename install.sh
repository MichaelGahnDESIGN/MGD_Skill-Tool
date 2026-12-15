#!/usr/bin/env bash
# MGD Skill-Tool – Installation für Codex, weitere Agenten und Claude Code ohne Plugin.
# Aufruf:  curl -fsSL https://raw.githubusercontent.com/MichaelGahnDESIGN/MGD_Skill-Tool/main/install.sh | bash
# Optionen: --ohne-taeglich (keinen täglichen Lauf einrichten)  --entfernen-taeglich
set -euo pipefail
REPO="https://github.com/MichaelGahnDESIGN/MGD_Skill-Tool"
HOME_TOOL="$HOME/.mgd/skill-tool"
TAEGLICH=1
for a in "$@"; do
  case "$a" in
    --ohne-taeglich) TAEGLICH=0 ;;
    --entfernen-taeglich)
      launchctl unload "$HOME/Library/LaunchAgents/de.michael-gahn.skill-tool.plist" 2>/dev/null || true
      rm -f "$HOME/Library/LaunchAgents/de.michael-gahn.skill-tool.plist"
      (crontab -l 2>/dev/null | grep -v mgd_skill_tool) | crontab - 2>/dev/null || true
      echo "Täglicher Lauf entfernt."; exit 0 ;;
  esac
done

command -v python3 >/dev/null || { echo "Python 3 fehlt. Bitte zuerst installieren."; exit 1; }
mkdir -p "$HOME_TOOL"
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
curl -fsSL "$REPO/archive/refs/heads/main.tar.gz" | tar -xz -C "$TMP"
SRC="$(find "$TMP" -maxdepth 1 -mindepth 1 -type d | head -1)/skills/mgd-skill-tool"

# Das Tool selbst als Skill in jedes vorhandene Werkzeug legen
for base in "$HOME/.claude" "$HOME/.codex" "$HOME/.agents"; do
  [ -d "$base" ] || continue
  if [ "$base" = "$HOME/.claude" ] && grep -qs '"mgd-skill-tool' "$HOME/.claude/plugins/installed_plugins.json"; then
    echo "• Claude Code nutzt das Plugin – kein zusätzlicher Tool-Skill nötig."; continue
  fi
  mkdir -p "$base/skills"
  rm -rf "$base/skills/mgd-skill-tool.neu"
  cp -R "$SRC" "$base/skills/mgd-skill-tool.neu"
  if [ -d "$base/skills/mgd-skill-tool" ]; then
    mkdir -p "$HOME_TOOL/backups/install"; rm -rf "$HOME_TOOL/backups/install/$(basename "$base")"
    mv "$base/skills/mgd-skill-tool" "$HOME_TOOL/backups/install/$(basename "$base")"
  fi
  mv "$base/skills/mgd-skill-tool.neu" "$base/skills/mgd-skill-tool"
  echo "✓ Tool-Skill in $base/skills"
done
rm -rf "$HOME_TOOL/bin"; mkdir -p "$HOME_TOOL/bin"; cp -R "$SRC/scripts/." "$HOME_TOOL/bin/"
TOOL="$HOME_TOOL/bin/mgd_skill_tool.py"

echo; python3 "$TOOL" status || true

if [ "$TAEGLICH" = 1 ]; then
  if [ "$(uname)" = "Darwin" ]; then
    PL="$HOME/Library/LaunchAgents/de.michael-gahn.skill-tool.plist"
    mkdir -p "$(dirname "$PL")"
    cat > "$PL" <<P
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>de.michael-gahn.skill-tool</string>
  <key>ProgramArguments</key><array><string>$(command -v python3)</string><string>$TOOL</string><string>auto</string><string>--foreground</string></array>
  <key>StartCalendarInterval</key><dict><key>Hour</key><integer>7</integer><key>Minute</key><integer>13</integer></dict>
  <key>RunAtLoad</key><true/>
  <key>StandardOutPath</key><string>$HOME_TOOL/auto.log</string>
  <key>StandardErrorPath</key><string>$HOME_TOOL/auto.log</string>
</dict></plist>
P
    launchctl unload "$PL" 2>/dev/null || true; launchctl load "$PL"
    echo "✓ Täglicher Abgleich um 7:13 Uhr (macOS). Entfernen: install.sh --entfernen-taeglich"
  elif command -v crontab >/dev/null; then
    (crontab -l 2>/dev/null | grep -v mgd_skill_tool; echo "13 7 * * * python3 $TOOL auto --foreground >> $HOME_TOOL/auto.log 2>&1") | crontab -
    echo "✓ Täglicher Abgleich um 7:13 Uhr (cron)."
  fi
fi
echo
echo "Fertig. Jetzt alle Skills holen:  python3 $TOOL sync"
