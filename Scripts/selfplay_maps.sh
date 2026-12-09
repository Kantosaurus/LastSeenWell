#!/usr/bin/env bash
# Targeted self-play: Scripts/selfplay_maps.sh OUTDIR Map1 Map2 ...  plays each map until the next map loads, keeps
# its shots in OUTDIR and prints the maps loaded, autoplay warnings, ending and the game's peak memory.
cd "$(dirname "$0")/.."
OUT=$1; shift; mkdir -p "$OUT"
LOG=Saved/Logs/LastSeenWell.log
for m in "$@"; do
  rm -f Saved/Screenshots/LinuxEditor/*.png "$LOG"
  echo "== $m"
  LSW_MAP=/Game/Maps/$m Scripts/ue.sh play ${PLAYARGS:-} >/dev/null 2>&1 &
  for i in $(seq 1 150); do
    sleep 4
    [ -f "$LOG" ] && [ "$(grep -ac 'LoadMap: /Game/Maps/' "$LOG")" -ge 2 ] && break
  done
  sleep 1; echo "peak $(systemctl --user show lsw-play -p MemoryPeak --value 2>/dev/null | numfmt --to=iec)"
  systemctl --user stop lsw-play 2>/dev/null; wait
  grep -a -E "LoadMap: /Game/Maps/|Warning: autoplay|LogStory: Display: state.Ending" "$LOG" | cut -c1-230
  grep -ac "autoplay: path" "$LOG" | sed 's/^/paths planned: /'
  cp Saved/Screenshots/LinuxEditor/*.png "$OUT/" 2>/dev/null
  cp "$LOG" "$OUT/$m.log"
done
