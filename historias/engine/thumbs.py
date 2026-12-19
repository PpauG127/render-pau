"""Thumbnail proposals from content.THUMBS: [dict(name, photo, words, accent)] → 3840×2160 PNG + 1280×720 JPG."""
import os, sys, cv2
sys.path.insert(0, os.path.abspath(os.environ.get('EPDIR', '.')))
from render import *
import content
OUT = f'{ROOT}/out/deliver'; os.makedirs(OUT, exist_ok=True)
import common as _cm
_fallback = [k for k in _cm.A if _cm.A[k]['kind'] == 'og' and _cm.usable(k) and os.path.exists(f'{ROOT}/.cache/work/{k}.jpg')]
for n, t in enumerate(getattr(content, 'THUMBS', [])):
    if not (_cm.usable(t['photo']) and os.path.exists(f'{ROOT}/.cache/work/{t["photo"]}.jpg')): t = dict(t, photo=_fallback[n % len(_fallback)])
    img = load_photo(t['photo']); h, w = img.shape[:2]; pw = 2100
    out = np.full((H, W, 3), (0x16, 0x14, 0x10), np.uint8)
    out[:, :pw] = panel(t['photo'], pw, H, 0, 1)
    s, c = new_surface()
    lines = t['words'].split('\n'); size = 360 if max(len(l) for l in lines) <= 8 else 280
    y = H / 2 - (len(lines) - 1) * size * .5 + size * .35
    for i, l in enumerate(lines):
        text(c, l, pw + 120, y + i * size, BARLOW, size, (LIME if i == len(lines) - 1 else WHITE) if t.get('accent', 'lime') == 'lime' else (RED if i == len(lines) - 1 else WHITE), True)
    blend(out, to_np(s))
    cv2.imwrite(f"{OUT}/{t['name']}_3840x2160.png", out)
    cv2.imwrite(f"{OUT}/{t['name']}_1280x720.jpg", cv2.resize(out, (1280, 720), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 92])
print('thumbs ok')
