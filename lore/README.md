# lore — voxel story shorts (Remotion + three.js)
Cloud render: edit `render.json` (composition, frames, audio, title) and push, or Actions → **lore** → Run workflow.
The video is split across up to 20 machines, joined, muxed with `audio/<audio>` and published in **Releases** as `lore-N`.

Re-join only (new audio, no re-render): add `"reuse_run": <run id>` to `render.json`; the 20 parts of that run (kept 1 day) are reused.
Public repo: Actions minutes are free; ~95 s video ≈ 7 min end to end.
