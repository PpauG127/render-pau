"""Import building/mountain art generated with Google Flow into the engine.

Usage: python3 tools/import_flow.py <folder with civ_*.png>

Each source image is a single object on a solid magenta (#FF00FF) background, named
civ_<type>_<era><variant>.png (e.g. civ_house_2a.png, civ_center_3.png, civ_mountain_b.png).
The script keys out the magenta, removes colour spill on the edges, crops, downsizes and
writes assets/sprites/flow/<name>.png plus assets/sprites/flow/manifest.json.
Parts painted pure red in the prompt are recoloured to each civilization's colour at runtime.
"""
import json, os, re, sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'assets', 'sprites', 'flow')
MAX = 900  # longest side after import (px)

# footprint (tiles) and on-screen width factor per type (width relative to the footprint diamond)
TYPES = {
    'house': ((1, 1), 1.18), 'center': ((2, 2), 1.08), 'workshop': ((1, 1), 1.25), 'market': ((1, 1), 1.2),
    'tower': ((1, 1), 0.9), 'barracks': ((1, 1), 1.25), 'mine': ((1, 1), 1.3), 'mountain': ((0, 0), 1.0),
}
# tallest an object may be (screen units) — very tall images are scaled down to this
MAXH = {'house': [1.5, 1.5, 1.7, 2.0, 3.0, 3.4], 'center': [2.0, 2.2, 2.8, 3.2, 5.2, 6.0], 'workshop': [1.4, 1.4, 1.8, 2.2, 2.4, 2.4],
        'market': [1.4, 1.4, 1.8, 2.0, 2.2, 2.2], 'tower': [2.4, 2.4, 2.6, 3.2, 4.2, 4.6], 'barracks': [1.5, 1.5, 1.8, 1.9, 1.8, 1.8],
        'mine': [1.5, 1.5, 1.5, 2.4, 2.4, 2.4], 'mountain': [9, 9, 9, 9, 9, 9]}
RENAME = {'civ_workshop_2': 'civ_workshop_3'}  # that image came out as a factory

def key_magenta(rgb):
    """Key out the background using its actual colour (sampled on the border), then un-mix it from edge pixels."""
    img = rgb.astype(np.float32)
    border = np.concatenate([img[:6].reshape(-1, 3), img[-6:].reshape(-1, 3), img[:, :6].reshape(-1, 3), img[:, -6:].reshape(-1, 3)])
    bg = np.median(border, 0)
    d = np.sqrt(((img - bg) ** 2).sum(-1))
    mag = np.minimum(img[..., 0], img[..., 2]) - img[..., 1]          # magenta-ness, also catches gradients
    alpha = np.clip((d - 38) / 70, 0, 1)
    alpha = np.where((mag > 110) & (d < 120), np.minimum(alpha, np.clip((150 - mag) / 60, 0, 1)), alpha)
    a3 = np.maximum(alpha, 1e-3)[..., None]
    col = np.clip((img - (1 - a3) * bg) / a3, 0, 255)
    col = np.where(alpha[..., None] > 0.98, img, col)
    # leftover magenta/purple fringe (background mixed with shadows): fade it and remove its tint
    r, g, b = col[..., 0], col[..., 1], col[..., 2]
    fr = np.clip((np.minimum(r, b) - g - 45) / 70, 0, 1) * (np.abs(r - b) < 110)
    alpha = alpha * (1 - fr)
    grey = (r + g + b)[..., None] / 3
    col = col * (1 - fr[..., None]) + grey * fr[..., None]
    return np.concatenate([col, alpha[..., None] * 255], -1).astype(np.uint8)

def main(src):
    os.makedirs(OUT, exist_ok=True)
    man = {}
    jobs = []  # (name, rgba array)
    for f in sorted(os.listdir(src)):
        m = re.match(r'civ_(.+)\.(png|jpe?g|webp)$', f)
        if not m: continue
        rgba = key_magenta(np.asarray(Image.open(os.path.join(src, f)).convert('RGB')))
        stem = m.group(1)
        if stem.startswith('pair_'):
            # two objects side by side: split at the emptiest column near the middle
            a, b = stem[5:].split('+')
            cols = (rgba[..., 3] > 40).sum(0).astype(float)
            W = len(cols); lo, hi = int(W * 0.3), int(W * 0.7)
            cut = lo + int(np.argmin(np.convolve(cols[lo:hi], np.ones(9) / 9, 'same')))
            jobs += [('civ_' + a, rgba[:, :cut]), ('civ_' + b, rgba[:, cut:])]
        else:
            jobs.append(('civ_' + stem, rgba))
    for name, rgba in jobs:
        name = RENAME.get(name, name)
        f = name
        _, typ, tag = name.split('_')
        if typ not in TYPES: print('skip', f); continue
        a = rgba[..., 3]
        ys, xs = np.where(a > 24)
        if not len(xs): print('empty', f); continue
        pad = 4
        y0, y1, x0, x1 = max(0, ys.min() - pad), min(a.shape[0], ys.max() + pad), max(0, xs.min() - pad), min(a.shape[1], xs.max() + pad)
        crop = Image.fromarray(rgba[y0:y1, x0:x1], 'RGBA')
        k = min(1, MAX / max(crop.size))
        if k < 1: crop = crop.resize((round(crop.width * k), round(crop.height * k)), Image.LANCZOS)
        crop.save(os.path.join(OUT, name + '.png'))
        era = int(tag[0]) if tag[0].isdigit() else -1
        variant = tag[1:] if tag[0].isdigit() else tag
        (fw, fh), wk = TYPES[typ]
        man.setdefault(typ, []).append({'file': name + '.png', 'era': era, 'variant': variant or 'a',
                                        'w': crop.width, 'h': crop.height, 'footprint': [fw, fh], 'widthK': wk,
                                        'maxH': MAXH[typ][max(0, min(5, era))]})
        print(f'{f}: {crop.width}x{crop.height}')
    json.dump(man, open(os.path.join(OUT, 'manifest.json'), 'w'), indent=1)
    print('manifest:', sum(len(v) for v in man.values()), 'sprites')

if __name__ == '__main__':
    main(sys.argv[1])
