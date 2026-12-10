#!/usr/bin/env bash
# Full render on this machine (no GitHub). Usage: tools/render-local.sh <episode> [long|short]
set -euo pipefail
cd "$(dirname "$0")/.."
EP=$1; FMT=${2:-long}
N=$(npx tsx engine/node/cli.ts plan "$EP" --format "$FMT" --parts 1 2>/dev/null | python3 -c "import json,sys;print(json.load(sys.stdin)['frames'])")
mkdir -p out/parts
tools/render-part.sh "$EP" "$FMT" 0 "$N" out/parts/part_000.mp4
tools/finish.sh "$EP" "$FMT" out/parts "out/$(basename "$EP" .json)_$FMT.mp4"
rm -rf out/parts
