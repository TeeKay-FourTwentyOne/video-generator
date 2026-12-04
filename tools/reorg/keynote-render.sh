#!/bin/zsh
# Import a PPTX through Keynote, export PDF, rasterize at 1920x1080 (supersampled).
# usage: [RW=1920 RH=1080] [SS=2] [FIRST=1] keynote-render.sh DECK.pptx OUT_DIR [png-prefix]
# PDFRASTER names the compiled pdfraster.swift binary (default: the reorg-v1 workspace build).
# Rasterizes with the Quartz tool built from pdfraster.swift (PREFIX-0001.png ...).
# Opens with the Finder-style `open` (scripted `open` of a PPTX can fail), then
# scripts only the export. Prints open/export/raster seconds as JSON.
set -e
deck=${1:A}; out=${2:A}; prefix=${3:-slide}
mkdir -p "$out"
pdf="$out/${deck:t:r}.pdf"
rm -f "$pdf"
before=$(osascript -e 'tell application "Keynote" to count documents' 2>/dev/null || echo 0)
t0=$(python3 -c 'import time;print(time.time())')
open -a Keynote "$deck"
for i in {1..1800}; do
  n=$(osascript -e 'tell application "Keynote" to count documents' 2>/dev/null || echo 0)
  [[ $n -gt $before ]] && break
  sleep 0.5
done
[[ $n -gt $before ]] || { echo "Keynote did not open $deck" >&2; exit 1; }
t1=$(python3 -c 'import time;print(time.time())')
osascript - "$pdf" <<'EOF'
on run argv
  with timeout of 3600 seconds
    tell application "Keynote"
      set d to front document
      export d to (POSIX file (item 1 of argv)) as PDF with properties {all stages:false, skipped slides:false, slide numbers:false, borders:false, include comments:false, PDF image quality:Best}
      close d saving no
    end tell
  end timeout
end run
EOF
t2=$(python3 -c 'import time;print(time.time())')
"${PDFRASTER:-${0:A:h}/../../data/workspace/reorg-v1/render/bin/pdfraster}" "$pdf" "$out" "$prefix" ${RW:-1920} ${RH:-1080} ${SS:-2} ${FIRST:-1} >/dev/null
t3=$(python3 -c 'import time;print(time.time())')
python3 - "$t0" "$t1" "$t2" "$t3" "$pdf" <<'EOF'
import sys,json,os
t=[float(x) for x in sys.argv[1:5]]
print(json.dumps({'deck':os.path.basename(sys.argv[5]),'openSeconds':round(t[1]-t[0],1),'exportSeconds':round(t[2]-t[1],1),'rasterSeconds':round(t[3]-t[2],1),'pdfBytes':os.path.getsize(sys.argv[5])}))
EOF
