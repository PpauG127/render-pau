#!/bin/bash
set -e
cd "$(dirname "$0")"; node parse.mjs && python3 tts.py 2>&1 | grep -v Warn | tail -1 && node timeline.mjs && python3 env.py && npx esbuild film.js --bundle --loader:.woff2=dataurl --outfile=film.out.js --log-level=error
