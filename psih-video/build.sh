#!/usr/bin/env bash
# Builds the video. Needs ffmpeg and python with bpy, piper-tts, numpy, pillow.
# Usage: PYTHON=... ./build.sh <folder with Piper voices dmitri.onnx, denis.onnx> [work dir]
# QUALITY="percent samples" sets the render size, default "67 10"; use "50 8" for a draft.
# Finished frames in the work dir are reused; use a new work dir after changing the scene or script.
set -euo pipefail
cd "$(dirname "$0")"; PY="${PYTHON:-python3}"; W="${2:-$(mktemp -d)}"; mkdir -p "$W/raw"
[ -f audio.wav ] || "$PY" audio.py "$1"
n=$("$PY" -c 'import json;print(json.load(open("timing.json"))["frames"])')
"$PY" scene.py "$W/raw" ${QUALITY:-67 10} $(seq 0 2 $((n-1))) > "$W/a.log" 2>&1 & a=$!
"$PY" scene.py "$W/raw" ${QUALITY:-67 10} $(seq 1 2 $((n-1))) > "$W/b.log" 2>&1 & b=$!
wait $a; wait $b
rm -rf "$W/post"; "$PY" post.py "$W/raw" "$W/post"
ffmpeg -v error -y -framerate 12 -i "$W/post/%04d.png" -i audio.wav -r 24 -c:v libx264 -preset medium -crf 25 -pix_fmt yuv420p \
  -vf scale=out_color_matrix=bt709:out_range=tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
  -c:a aac -b:a 192k -af loudnorm=I=-15:TP=-1.5 -ar 44100 -shortest -movflags +faststart "${OUT:-S.MOTORS_panika.mp4}"
