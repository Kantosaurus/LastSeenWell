#!/usr/bin/env bash
# Renders /Game/KeyArt/Lineup at 3840x2160 and copies the shot to ../renders/lineup/lineup.png.
# Runs the game offscreen, takes one HighResShot after the scene settles, then stops the game.
set -euo pipefail
PROJ="$HOME/Documents/Unreal Projects/LastSeenWell"
OUT="$(cd "$(dirname "$0")/.." && pwd)/renders/lineup"
SHOTS="$PROJ/Saved/Screenshots/LinuxEditor"
mkdir -p "$OUT"
before=$(ls "$SHOTS" 2>/dev/null | grep -c '^HighresScreenshot' || true)
systemctl --user stop lsw-play 2>/dev/null || true
cd "$PROJ"
systemd-run --user --collect --quiet --unit=lsw-play -p MemoryMax=16G --working-directory="$PROJ" \
  "$HOME/UnrealEngine/Engine/Binaries/Linux/UnrealEditor" "$PROJ/LastSeenWell.uproject" /Game/KeyArt/Lineup \
  -game -RenderOffscreen -nosplash \
  -ExecCmds="r.SetRes 3840x2160w, DisableAllScreenMessages, r.HighResScreenshotDelay 90, HighResShot 3840x2160"
for i in $(seq 1 90); do
  sleep 2
  now=$(ls "$SHOTS" 2>/dev/null | grep -c '^HighresScreenshot' || true)
  [ "$now" -gt "$before" ] && { sleep 3; break; }
  systemctl --user is-active -q lsw-play || break
done
systemctl --user stop lsw-play 2>/dev/null || true
shot=$(ls -t "$SHOTS"/HighresScreenshot*.png 2>/dev/null | head -1)
[ -n "$shot" ] || { echo "no screenshot"; exit 1; }
cp "$shot" "$OUT/lineup.png"
identify -format '%f %wx%h\n' "$OUT/lineup.png"
