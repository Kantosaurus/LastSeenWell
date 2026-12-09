#!/usr/bin/env bash
# render_map.sh <map> <out.png> [WxH]  — one HighResShot of a KeyArt map from its auto-activated camera.
set -euo pipefail
MAP=$1; OUTFILE=$2; RES=${3:-2160x3840}
PROJ="$HOME/Documents/Unreal Projects/LastSeenWell"
SHOTS="$PROJ/Saved/Screenshots/LinuxEditor"
before=$(ls "$SHOTS" 2>/dev/null | grep -c '^HighresScreenshot' || true)
systemctl --user stop lsw-play 2>/dev/null || true
systemd-run --user --collect --quiet --unit=lsw-play -p MemoryMax=16G --working-directory="$PROJ" \
  "$HOME/UnrealEngine/Engine/Binaries/Linux/UnrealEditor" "$PROJ/LastSeenWell.uproject" "$MAP" \
  -game -RenderOffscreen -nosplash \
  -ExecCmds="r.SetRes ${RES}w, DisableAllScreenMessages, r.HighResScreenshotDelay 150, HighResShot $RES"
for i in $(seq 1 120); do
  sleep 2
  now=$(ls "$SHOTS" 2>/dev/null | grep -c '^HighresScreenshot' || true)
  [ "$now" -gt "$before" ] && { sleep 3; break; }
  systemctl --user is-active -q lsw-play || break
done
systemctl --user stop lsw-play 2>/dev/null || true
shot=$(ls -t "$SHOTS"/HighresScreenshot*.png 2>/dev/null | head -1)
[ -n "$shot" ] || { echo "no screenshot"; exit 1; }
mkdir -p "$(dirname "$OUTFILE")"; cp "$shot" "$OUTFILE"
identify -format '%f %wx%h\n' "$OUTFILE"
