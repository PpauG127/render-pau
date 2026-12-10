#!/usr/bin/env bash
# Join rendered parts, mix the soundtrack and mux the final MP4.
# Usage: tools/finish.sh <episode> <long|short> <parts_dir> <out.mp4>
set -euo pipefail
EP=$1; FMT=$2; PARTS=$3; OUT=$4
cd "$(dirname "$0")/.."
TMP=$(mktemp -d)
for f in $(ls "$PARTS"/part_*.mp4 | sort); do echo "file '$(realpath "$f")'"; done > "$TMP/list.txt"
ffmpeg -y -v error -f concat -safe 0 -i "$TMP/list.txt" -c copy "$TMP/video.mp4"
[ -f dist/cli.mjs ] || npx esbuild engine/node/cli.ts --bundle --platform=node --format=esm --external:@napi-rs/canvas --outfile=dist/cli.mjs --log-level=warning
node dist/cli.mjs cues "$EP" --format "$FMT" --out "$TMP/cues.json"
python3 audio/mix.py "$TMP/cues.json" "$TMP/audio.wav"
mkdir -p "$(dirname "$OUT")"
ffmpeg -y -v error -i "$TMP/video.mp4" -i "$TMP/audio.wav" -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart "$OUT"
rm -rf "$TMP"
ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT"
