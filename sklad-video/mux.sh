#!/usr/bin/env bash
# Frames -> video: ./mux.sh FRAMES_DIR STEP SOUND.wav OUT.mp4
# audio.py writes audio.wav (own music + effects) and audio_fx.wav (effects only).
set -euo pipefail
D="$(cd "$(dirname "$0")" && pwd)"
ffmpeg -v error -y -framerate $((24/$2)) -pattern_type glob -i "$1/*.png" -loop 1 -framerate 24 -i "$D/cap0.png" -loop 1 -framerate 24 -i "$D/cap1.png" -i "$3" \
 -filter_complex "[0]fps=24,scale=720:1280:flags=lanczos:in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p[a];[a][1]overlay=enable='lt(t,2.17)'[b];[b][2]overlay=enable='gte(t,2.17)',format=yuv420p[v]" \
 -map "[v]" -map 3 -t 28.75 -r 24 -c:v libx264 -preset slow -crf 17 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -af loudnorm=I=-15:TP=-1.5 -ar 44100 -movflags +faststart "$4"
