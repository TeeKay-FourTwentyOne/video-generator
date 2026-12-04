#!/bin/zsh
# Render every deck of a source version through Keynote and assemble the frame map.
# usage: render-sequence.sh SOURCE_DIR RENDER_DIR OUT.mp4
set -e
src=${1:A}; out=${2:A}; mp4=${3:A}; here=${0:A:h}
mkdir -p "$out/frames" "${mp4:h}"
chunk=$(python3 -c "import json,sys;print(json.load(open('$src/timeline.json'))['chunk'])")
: > "$out/render-times.jsonl"
i=0
for deck in "$src"/deck-*.pptx; do
  FIRST=$((i * chunk + 1)) "$here/keynote-render.sh" "$deck" "$out/frames" slide | tail -1 >> "$out/render-times.jsonl"
  [[ -n "$KEEP_PDF" ]] || rm -f "$out/frames/${deck:t:r}.pdf"   # oversize slides make very large PDFs
  i=$((i + 1))
done
python3 - "$src" "$out" <<'PY'
import json, sys
src, out = sys.argv[1:3]
t = json.load(open(src + '/timeline.json'))
step = t['step'] or 1
with open(out + '/concat.txt', 'w') as f:
    for im in t['images']:
        f.write(f"file 'frames/slide-{im['slide']:04}.png'\nduration {step / t['fps']:.6f}\n")
    f.write(f"file 'frames/slide-{t['images'][-1]['slide']:04}.png'\n")
PY
ffmpeg -v error -y -f concat -safe 0 -i "$out/concat.txt" -vf "fps=24,format=yuv420p" -c:v libx264 -crf 14 -preset slow -frames:v $(python3 -c "import json;print(json.load(open('$src/timeline.json'))['frames'])") -movflags +faststart -colorspace bt709 -color_primaries bt709 -color_trc bt709 "$mp4"
ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate,nb_frames,duration -of json "$mp4"
