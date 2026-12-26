# usage: part.sh from to ; resumable
cd "$(dirname "$0")"; mkdir -p frames
for l in frames/*.lock; do [ -e "$l" ] && [ ! -s "${l%.lock}" ] && rm -f "$l"; done
F=$(seq -s, $1 $2)
for w in 1 2; do DQ=BALANCED python3 anim.py render 576 8 2 frames $F > log$w.txt 2>&1 & done; wait
ls frames/*.png | wc -l; grep -hE 'Error' log?.txt | grep -v CUEW | head
