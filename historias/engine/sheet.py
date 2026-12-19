"""Review contact sheets of every downloaded photo (key, size, source title) → out/review/."""
import os, json, cv2, numpy as np
EP = os.path.abspath(os.environ.get('EPDIR', '.')); A = json.load(open(f'{EP}/assets.json'))
rep = json.load(open(f'{EP}/.cache/work/report.json'))
os.makedirs(f'{EP}/out/review', exist_ok=True)
keys = [k for k in A if A[k]['kind'] != 'pdf' and rep.get(k, {}).get('ok')]
tw, th = 640, 400; tiles = []
for k in keys:
    im = cv2.imread(f'{EP}/.cache/work/{k}.jpg'); h, w = im.shape[:2]; s = min(tw / w, (th - 60) / h)
    t = np.full((th, tw, 3), 24, np.uint8); r = cv2.resize(im, (int(w * s), int(h * s)), interpolation=cv2.INTER_AREA)
    t[:r.shape[0], :r.shape[1]] = r
    cv2.putText(t, f'{k}  {w}x{h}', (6, th - 30), cv2.FONT_HERSHEY_SIMPLEX, .62, (80, 255, 200), 2)
    title = (rep[k].get('meta') or {}).get('og:title', '')[:70]
    cv2.putText(t, title, (6, th - 8), cv2.FONT_HERSHEY_SIMPLEX, .42, (220, 220, 220), 1)
    tiles.append(t)
for p in range(0, len(tiles), 12):
    pg = tiles[p:p + 12]
    while len(pg) % 3: pg.append(np.zeros_like(tiles[0]))
    cv2.imwrite(f'{EP}/out/review/sheet_{p // 12 + 1}.jpg', np.vstack([np.hstack(pg[i:i + 3]) for i in range(0, len(pg), 3)]), [cv2.IMWRITE_JPEG_QUALITY, 85])
json.dump({k: dict(ok=v.get('ok'), size=v.get('size'), meta=v.get('meta'), error=v.get('error')) for k, v in rep.items()}, open(f'{EP}/out/review/report.json', 'w'), indent=1)
print('sheets', -(-len(tiles) // 12), 'photos', len(tiles))
