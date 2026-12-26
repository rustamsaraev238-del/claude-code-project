# usage: render.sh <frames dir> ; resumable, 2 workers share the frames through lock files
cd "$(dirname "$0")"; mkdir -p "$1"
for l in "$1"/*.lock; do [ -e "$l" ] && [ ! -s "${l%.lock}" ] && rm -f "$l"; done
for k in 1 2; do DQ=BALANCED python3 scene.py "$1" 540 3 2 0 0:561:2 > "$1/w$k.log" 2>&1 & done; wait
ls "$1"/*.png | wc -l
