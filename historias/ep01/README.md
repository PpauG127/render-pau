# EP01 · They Raised $400,000 for Him. Then He Sued Them.
Documentary, 3840×2160, 24 fps, exactly 25:00 (36,000 frames). No narration yet: scene lengths are planned at 167 wpm.

- `content.py` — narration lines + visuals (real filings `DP(...)`, real places / handouts `CP(...)`).
- `assets.json` — every photo/document with source URL and licence. Case documents and handouts are downloaded at render time and never committed.
- `review/` — low-res previews of the filings + word boxes (used to place crops), Commons thumbnails.
- `render.py` (design + components), `build.py` (timeline), `audio.py` (original score, ducked where narration will go), `deliverables.py` (SRT, scene table, script).
- Render: push a change to `render.json` → Actions "historias" → artifact **EP01** (MP4 + SRT + tables + stems). Nothing goes to Releases.
- When the voice exists: put one WAV per line and an `audio/vo_manifest.json` (index → file, dur); `build.py` re-times everything to the real audio.
