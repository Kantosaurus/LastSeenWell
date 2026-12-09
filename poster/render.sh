#!/usr/bin/env bash
# render.sh <variant> [bleed] -> poster_<variant>[_bleed].pdf
set -e; cd "$(dirname "$0")"
v=$1; q="v=$v"; out="poster_$v"; [ -n "$2" ] && { q="$q&bleed=1"; out="${out}_bleed"; }
brave --headless=new --disable-gpu --no-pdf-header-footer --virtual-time-budget=10000 --print-to-pdf="$PWD/$out.pdf" "file://$PWD/keyart.html?$q" 2>/dev/null
pdftoppm -r 60 -png -singlefile "$out.pdf" "prev_$out"; echo "$out.pdf"
