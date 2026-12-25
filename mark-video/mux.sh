#!/usr/bin/env bash
# ./mux.sh FRAMES_DIR SOUND.wav TITLE.png OUT.mp4
ffmpeg -v error -y -framerate 30 -i "$1/%04d.jpg" -i "$2" -i "$3" -filter_complex "[0:v][2:v]overlay=format=auto,scale=out_range=tv:out_color_matrix=bt709,format=yuv420p[v]" -map "[v]" -map 1:a -c:v libx264 -preset medium -crf 17 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -movflags +faststart "$4"
