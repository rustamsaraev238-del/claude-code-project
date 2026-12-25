#!/usr/bin/env bash
# ./mux.sh FRAMES_DIR SOUND.wav OUT.mp4
ffmpeg -v error -y -framerate 24 -i "$1/%04d.jpg" -i "$2" -vf "scale=out_range=tv:out_color_matrix=bt709,format=yuv420p" -c:v libx264 -preset slow -crf 17 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -af loudnorm=I=-15:TP=-1.5 -ar 44100 -c:a aac -b:a 192k -movflags +faststart -t 34.87 "$3"
