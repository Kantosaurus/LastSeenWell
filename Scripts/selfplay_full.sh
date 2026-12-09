#!/usr/bin/env bash
# Full self-play from Title back to Title: Scripts/selfplay_full.sh OUTDIR [play args]
cd "$(dirname "$0")/.."
OUT=$1; shift; mkdir -p "$OUT"
LOG=Saved/Logs/LastSeenWell.log
rm -f Saved/Screenshots/LinuxEditor/*.png "$LOG"
Scripts/ue.sh play "$@" >/dev/null 2>&1 &
for i in $(seq 1 1800); do
  sleep 5
  [ -f "$LOG" ] && [ "$(grep -ac 'LoadMap: /Game/Maps/Title' "$LOG")" -ge 2 ] && break
done
sleep 3; echo "peak $(systemctl --user show lsw-play -p MemoryPeak --value 2>/dev/null | numfmt --to=iec)"
systemctl --user stop lsw-play 2>/dev/null; wait
echo "== $OUT $*"
grep -a 'LoadMap: /Game/Maps/' "$LOG" | sed 's/.*LoadMap: //' | tr '\n' ' '; echo
grep -a -E "Warning: autoplay|state.Ending|Error:" "$LOG" | grep -v -E 'GameFeature|LogPython' | cut -c1-260
echo "paths planned: $(grep -ac 'autoplay: path' "$LOG")  voice: $(grep -ac 'voice: vo_' "$LOG")  shots: $(ls Saved/Screenshots/LinuxEditor/*.png | wc -l)"
cp Saved/Screenshots/LinuxEditor/*.png "$OUT/"
cp "$LOG" "$OUT.log"
