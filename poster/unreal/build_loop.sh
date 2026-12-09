#!/usr/bin/env bash
# Builds the cast one GUI editor session at a time (see build_one.py) until every roster name is in built.txt.
# The editor runs as its own systemd unit so a memory kill takes only the editor, and the unit's
# journal says why it ended. Stops after 3 sessions in a row that rig nothing. It opens the empty Entry map:
# the Lineup map kept six MetaHumans in VRAM. Strand hair is off for the session: Kelvin's save rendered groom
# thumbnails that each asked Vulkan for a 512 MB buffer and crashed six times (2026-12-09). The assets are unchanged.
set -uo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
PROJ="$HOME/Documents/Unreal Projects/LastSeenWell"
count() { [ -f "$HERE/built.txt" ] && sort -u "$HERE/built.txt" | grep -c . || echo 0; }
N=$(python3 "$HERE/roster.py")
fails=0
while [ "$(count)" -lt $N ] && [ $fails -lt 3 ]; do
  before=$(count)
  systemctl --user reset-failed lsw-build 2>/dev/null
  systemd-run --user --wait --collect --quiet --unit=lsw-build --working-directory="$PROJ" \
    --setenv=DISPLAY="${DISPLAY:-}" --setenv=WAYLAND_DISPLAY="${WAYLAND_DISPLAY:-}" \
    --setenv=XDG_RUNTIME_DIR="${XDG_RUNTIME_DIR:-}" --setenv=XAUTHORITY="${XAUTHORITY:-}" \
    "$HOME/UnrealEngine/Engine/Binaries/Linux/UnrealEditor" "$PROJ/LastSeenWell.uproject" /Engine/Maps/Entry \
    -ExecCmds="r.HairStrands.Strands 0, py $HERE/build_one.py" -nosplash
  echo "$(date +%T) session ended: $(count)/$N built ($(tr '\n' ' ' < "$HERE/built.txt" 2>/dev/null))"
  if [ "$(count)" -gt "$before" ]; then fails=0; else fails=$((fails + 1)); fi
done
echo "build loop finished: $(count)/$N"
