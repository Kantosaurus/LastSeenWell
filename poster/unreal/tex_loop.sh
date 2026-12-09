#!/usr/bin/env bash
# Downloads texture sources one editor session at a time (see tex_cast.py) until every roster name is in textured.txt.
# The editor runs as its own systemd unit so a memory kill takes only the editor, and the unit's
# journal says why it ended. Stops after 3 sessions in a row that rig nothing.
set -uo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
PROJ="$HOME/Documents/Unreal Projects/LastSeenWell"
count() { [ -f "$HERE/textured.txt" ] && sort -u "$HERE/textured.txt" | grep -c . || echo 0; }
N=$(python3 "$HERE/roster.py")
fails=0
while [ "$(count)" -lt $N ] && [ $fails -lt 3 ]; do
  before=$(count)
  systemctl --user reset-failed lsw-tex 2>/dev/null
  systemd-run --user --wait --collect --quiet --unit=lsw-tex --working-directory="$PROJ" \
    --setenv=DISPLAY="${DISPLAY:-}" --setenv=WAYLAND_DISPLAY="${WAYLAND_DISPLAY:-}" \
    --setenv=XDG_RUNTIME_DIR="${XDG_RUNTIME_DIR:-}" --setenv=XAUTHORITY="${XAUTHORITY:-}" \
    "$HOME/UnrealEngine/Engine/Binaries/Linux/UnrealEditor" "$PROJ/LastSeenWell.uproject" /Game/KeyArt/Lineup \
    -ExecCmds="py $HERE/tex_cast.py" -nosplash
  echo "$(date +%T) session ended: $(count)/$N textured ($(tr '\n' ' ' < "$HERE/textured.txt" 2>/dev/null))"
  if [ "$(count)" -gt "$before" ]; then fails=0; else fails=$((fails + 1)); fi
done
echo "texture loop finished: $(count)/$N"
