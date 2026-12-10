#!/usr/bin/env bash
# Render frames [FROM, TO) of an episode using every CPU core, then join the pieces.
# Usage: tools/render-part.sh <episode> <long|short> <from> <to> <out.mp4>
set -euo pipefail
EP=$1; FMT=$2; FROM=$3; TO=$4; OUT=$5
cd "$(dirname "$0")/.."
K=${JOBS:-$(nproc)}; N=$((TO - FROM)); [ "$K" -gt "$N" ] && K=$N
STEP=$(( (N + K - 1) / K )); TMP=$(mktemp -d)
for i in $(seq 0 $((K - 1))); do
  A=$((FROM + i * STEP)); B=$((A + STEP)); [ $B -gt $TO ] && B=$TO; [ $A -ge $B ] && continue
  npx tsx engine/node/cli.ts render "$EP" --format "$FMT" --from $A --to $B --out "$TMP/p$(printf %03d $i).mp4" &
done
wait
ls "$TMP"/p*.mp4 | sort | sed "s/^/file '/; s/$/'/" > "$TMP/list.txt"
ffmpeg -y -v error -f concat -safe 0 -i "$TMP/list.txt" -c copy "$OUT"
rm -rf "$TMP"
echo "part $FROM-$TO -> $OUT"
