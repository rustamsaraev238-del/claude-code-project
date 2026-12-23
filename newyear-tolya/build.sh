#!/usr/bin/env bash
# Builds the greeting: audio -> frames -> mp4. Needs ffmpeg, node with playwright, python with numpy.
# Add the voice-over as voice.m4a (or .mp3/.wav) and adjust scene times in timing.js, then run ./build.sh [out.mp4]
set -euo pipefail
cd "$(dirname "$0")"
out=${1:-tolya_new_year.mp4}
"${PYTHON:-python3}" audio.py
n=$(node -p 'Math.round(require("./timing.js").dur*30)')
frames=$(mktemp -d); trap 'rm -rf "$frames"' EXIT
q=$(( (n+3)/4 )); pids=()
for i in 0 1 2 3; do
  e=$(( (i+1)*q )); if [ $e -gt $n ]; then e=$n; fi
  node shot.js frames $((i*q)) $e "$frames" 30 & pids+=($!)
done
for p in "${pids[@]}"; do wait "$p"; done
ffmpeg -v error -y -framerate 30 -i "$frames/%05d.jpg" -i audio.wav -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p \
  -vf scale=in_color_matrix=bt601:in_range=pc:out_color_matrix=bt709:out_range=tv \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
  -c:a aac -b:a 192k -af loudnorm=I=-15:TP=-1.5 -ar 44100 -t "$(node -p 'require("./timing.js").dur')" -movflags +faststart "$out"
