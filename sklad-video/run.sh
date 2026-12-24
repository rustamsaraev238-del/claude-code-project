#!/usr/bin/env bash
# Renders all frames: ./run.sh FRAMES_DIR PERCENT SAMPLES STEP   (final quality: 100 10 1)
# Needs python with bpy 5.3 and numpy (PYTHON=...). Finished frames are skipped, so it can be resumed.
set -u
cd "$(dirname "$0")"; mkdir -p "$1"
for l in "$1"/*.lock; do [ -e "$l" ] && [ ! -s "${l%.lock}" ] && rm -f "$l"; done
for i in 1 2 3 4; do
  (for m in $([ $((i%2)) = 1 ] && echo swirl ware door || echo ware door swirl); do
     "${PYTHON:-python3}" anim.py $m "$@" 2>&1 | grep -E 'Error|line [0-9]+, in|DONE'; done) &
done; wait
