# usage: mux.sh <frames dir> ; frames + caption (first 3 s) + untouched original audio
cd "$(dirname "$0")"
ffmpeg -v error -y -framerate 15 -pattern_type glob -i "$1/*.png" -loop 1 -framerate 30 -i caption.png -i audio_original.m4a -filter_complex \
"[0]fps=30,scale=1080:1920:flags=lanczos,unsharp=5:5:0.4[a];[a][1]overlay=enable='lt(n,90)':shortest=1,format=yuv420p[v]" \
-map "[v]" -map 2:a -c:v libx264 -preset slow -crf 17 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a copy -movflags +faststart vrach_baza.mp4
