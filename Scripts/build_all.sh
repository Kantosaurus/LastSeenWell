#!/usr/bin/env bash
# Rebuild every map of the game, one editor at a time (each run is memory-capped by ue.sh).
#   Scripts/build_all.sh            all maps
#   Scripts/build_all.sh ch03 ch04  only these chapter files
set -uo pipefail
cd "$(dirname "$0")/.."
if [ $# -gt 0 ]; then files=("$@"); else
  files=(build_title build_evening build_nightdesk build_mvp $(ls Scripts/chapters/ch*.py | xargs -n1 basename | sed 's/\.py$//'))
fi
for f in "${files[@]}"; do
  if [ -f "Scripts/$f.py" ]; then s="Scripts/$f.py"; else s="Scripts/chapters/$f.py"; fi
  Scripts/ue.sh py "$s" >/dev/null 2>&1
  r=$(grep -a -E 'EVENING built|NIGHTDESK built|MVP built|CHAPTER built|TITLE built|LogPython: Error' Saved/Logs/LastSeenWell.log | grep -v -i 'toolset\|init_unreal' | tail -3)
  echo "== $f: ${r:-NO OUTPUT}"
done
