#!/usr/bin/env bash
# Render frames [FROM, TO) of an episode using every CPU core, then join the pieces.
# Usage: tools/render-part.sh <episode> <long|short> <from> <to> <out.mp4>
set -euo pipefail
EP=$1; FMT=$2; FROM=$3; TO=$4; OUT=$5
cd "$(dirname "$0")/.."
# one pre-bundled CLI (no per-process TypeScript compile, no shared cache races)
[ -f dist/cli.mjs ] || npx esbuild engine/node/cli.ts --bundle --platform=node --format=esm --external:@napi-rs/canvas --outfile=dist/cli.mjs --log-level=warning
K=${JOBS:-$(nproc)}; N=$((TO - FROM)); [ "$K" -gt "$N" ] && K=$N
STEP=$(( (N + K - 1) / K )); TMP=$(mktemp -d); PIDS=()
for i in $(seq 0 $((K - 1))); do
  A=$((FROM + i * STEP)); B=$((A + STEP)); [ $B -gt $TO ] && B=$TO; [ $A -ge $B ] && continue
  ( node dist/cli.mjs render "$EP" --format "$FMT" --from $A --to $B --out "$TMP/p$(printf %03d $i).mp4" \
    || { echo "retrying $A-$B" >&2; node dist/cli.mjs render "$EP" --format "$FMT" --from $A --to $B --out "$TMP/p$(printf %03d $i).mp4"; } ) &
  PIDS+=($!)
done
for p in "${PIDS[@]}"; do wait "$p"; done   # fails the job if a piece failed twice
mkdir -p "$(dirname "$OUT")"
ls "$TMP"/p*.mp4 | sort | sed "s/^/file '/; s/$/'/" > "$TMP/list.txt"
ffmpeg -y -v error -f concat -safe 0 -i "$TMP/list.txt" -c copy "$OUT"
rm -rf "$TMP"
echo "part $FROM-$TO -> $OUT"
