#!/usr/bin/env bash
# Builds the video: voice and music -> frames -> mp4.
# Needs ffmpeg, node with playwright, python with piper-tts and numpy.
# Usage: ./build.sh path/to/ru_RU-dmitri-medium.onnx   (PYTHON=... to pick the interpreter)
# Voice (CC0): https://huggingface.co/rhasspy/piper-voices/tree/main/ru/ru_RU/dmitri/medium
set -euo pipefail
voice=$(realpath "$1"); cd "$(dirname "$0")"
"${PYTHON:-python3}" audio.py "$voice"
n=$(node -e 'window={};require("./timing.js");console.log(Math.floor(window.TIMING.dur*30))')
frames=$(mktemp -d); trap 'rm -rf "$frames"' EXIT
q=$(( (n+3)/4 )); pids=()
for i in 0 1 2 3; do
  e=$(( (i+1)*q )); if [ $e -gt $n ]; then e=$n; fi
  node shot.js frames $((i*q)) $e "$frames" 30 & pids+=($!)
done
for p in "${pids[@]}"; do wait "$p"; done
ffmpeg -v error -y -framerate 30 -i "$frames/%05d.jpg" -i audio.wav -c:v libx264 -preset fast -crf 19 -pix_fmt yuv420p \
  -vf scale=in_color_matrix=bt601:in_range=pc:out_color_matrix=bt709:out_range=tv \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
  -c:a aac -b:a 192k -af loudnorm=I=-15:TP=-1.5 -ar 44100 -shortest -movflags +faststart S.MOTORS_CVT_5_oshibok.mp4
