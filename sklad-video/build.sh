#!/usr/bin/env bash
# Builds the video: audio -> 3D frames (about 45 min on 4 cores) -> mp4. Unfinished renders resume.
# Needs ffmpeg with rubberband, python with bpy, numpy, pillow. Usage: ./build.sh [FRAMES_DIR]
set -euo pipefail
cd "$(dirname "$0")"
frames="${1:-$(mktemp -d)}"
python3 audio.py
python3 scene.py "$frames" 67 5 0:501:1
python3 finish.py "$frames" S.MOTORS_menedzher_na_sklade.mp4
