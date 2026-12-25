#!/usr/bin/env bash
# ./mux.sh FRAMES_DIR SRC.mp4 OUT.mp4 : the soundtrack of the source goes in untouched (stream copy)
ffmpeg -v error -y -framerate 30 -i "$1/%04d.jpg" -i "$2" -map 0:v -map 1:a -vf "scale=out_range=tv:out_color_matrix=bt709,format=yuv420p" -c:v libx264 -preset medium -crf 17 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a copy -movflags +faststart "$3"
