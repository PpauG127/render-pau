"""Downloads every asset in assets.json into .cache/ (never committed).
mode=review: also writes review/ (Commons thumbnails, PDF page previews + word boxes, report.json) to commit.
mode=render: prepares full-size working files only."""
import json, os, sys, subprocess, time, urllib.request, glob
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
HERE = os.path.abspath(os.environ.get('EPDIR', '.')); C = f'{HERE}/.cache'; R = f'{HERE}/review'
mode = sys.argv[1] if len(sys.argv) > 1 else 'render'
A = json.load(open(f'{HERE}/assets.json'))
UA = {'User-Agent': 'RealStoriesDoc/1.0 (github.com/PpauG127/render-pau)'}
os.makedirs(f'{C}/raw', exist_ok=True); os.makedirs(f'{C}/work', exist_ok=True)
BROWSER = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36'
def curl(url, out, ua=None, maxt=60):
    r = subprocess.run(['curl', '-sSL', '--compressed', '--max-time', str(maxt), '-A', ua or UA['User-Agent'], '-o', out, url], capture_output=True, text=True)
    return r.returncode == 0 and os.path.exists(out) and os.path.getsize(out) > 1000, r.stderr[:200]
def get(url, out, ua=None):
    if os.path.exists(out) and os.path.getsize(out) > 1000: return True
    for k in range(2):
        if 'wikimedia' in url:
            try:
                d = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90).read()
                ok, err = len(d) > 1000, 'tiny'
                if ok: open(out + '.part', 'wb').write(d)
            except Exception as e: ok, err = False, repr(e)
        else:
            ok, err = curl(url, out + '.part', ua, 60)
        if ok: os.replace(out + '.part', out); return True
        print('retry', url, err, flush=True); time.sleep((10 if '429' in err else 3) * (k + 1))
    return False

def prepare(k, a, raw, r):
    if a['kind'] in ('commons', 'case_img', 'unsplash'):
        im = Image.open(raw); im.load()
        if im.mode in ('I;16', 'I;16B', 'I'): im = im.point(lambda x: x * (1 / 256)).convert('L')
        im = im.convert('RGB')
        im.save(f'{C}/work/{k}.jpg', quality=95); r['size'] = im.size
        if mode == 'review' and a['kind'] == 'commons':
            os.makedirs(f'{R}/commons', exist_ok=True); t = im.copy(); t.thumbnail((960, 960)); t.save(f'{R}/commons/{k}.jpg', quality=80)
    else:
        d = f'{C}/work/{k}'; os.makedirs(d, exist_ok=True)
        if not glob.glob(f'{d}/p-*.png'):
            subprocess.run(['pdftoppm', '-r', '400' if mode == 'render' else '150', '-png', raw, f'{d}/p'], check=True)
        pages = sorted(glob.glob(f'{d}/p-*.png')); r['pages'] = len(pages); r['page_px'] = Image.open(pages[0]).size
        if mode == 'review':
            os.makedirs(f'{R}/pdf', exist_ok=True)
            for i, p in enumerate(pages, 1):
                t = Image.open(p).convert('RGB'); t.thumbnail((1100, 1100)); t.save(f'{R}/pdf/{k}_p{i:02d}.jpg', quality=70)
            subprocess.run(['pdftotext', '-bbox', raw, f'{R}/pdf/{k}_words.html'])

def thumb_url(a):
    """Wikimedia only serves thumbnails at its standard widths (originals get rate-limited): 1920 px is the largest allowed."""
    u = a['url']; name = u.rsplit('/', 1)[1]
    base = u.replace('/wikipedia/commons/', '/wikipedia/commons/thumb/')
    return f"{base}/1920px-{name}" + ('.jpg' if name.lower().endswith(('.tif', '.tiff')) else '')
import re as _re, html as _html
def og_image(page_url, raw):
    tmp = raw + '.html'
    ok, err = curl(page_url, tmp, BROWSER, 45)
    if not ok:
        try:
            d = urllib.request.urlopen(urllib.request.Request(page_url, headers={'User-Agent': BROWSER, 'Accept': 'text/html'}), timeout=45).read()
            open(tmp, 'wb').write(d); ok = len(d) > 1000
        except Exception as e: err = repr(e)[:150]
    if not ok: print('og fail', page_url, err); return False, {}
    h = open(tmp, encoding='utf-8', errors='ignore').read()
    meta = {}
    for prop in ('og:image', 'twitter:image', 'og:title', 'og:site_name', 'og:image:alt'):
        m = _re.search(r'<meta[^>]+(?:property|name)=["\']' + _re.escape(prop) + r'["\'][^>]*content=["\']([^"\']+)', h) or \
            _re.search(r'<meta[^>]+content=["\']([^"\']+)["\'][^>]*(?:property|name)=["\']' + _re.escape(prop) + r'["\']', h)
        if m: meta[prop] = _html.unescape(m.group(1))
    img = meta.get('og:image') or meta.get('twitter:image')
    if not img: return False, meta
    if img.startswith('//'): img = 'https:' + img
    return get(_html.unescape(img), raw, BROWSER), meta
rep = {}
def video(k, a):
    """Archive clip: download only the needed section, then 1920x1080, 24 fps, no audio (narration goes on top)."""
    out = f'{C}/work/{k}.mp4'; raw = f'{C}/raw/{k}_v2.mp4'
    if not os.path.exists(raw):
        if a.get('dm'): src = f"https://www.dailymotion.com/video/{a['dm']}"
        elif a.get('ia'):
            import urllib.parse
            md = json.load(urllib.request.urlopen(f"https://archive.org/metadata/{a['ia']}", timeout=60))
            fs = sorted([f for f in md['files'] if f['name'].endswith(('.mp4', '.webm', '.mkv'))], key=lambda f: -int(f.get('size', 0) or 0))
            src = f"https://archive.org/download/{a['ia']}/{urllib.parse.quote(fs[0]['name'])}"
        else: src = a['url']
        ss, du = a.get('ss', 0), a.get('dur', 12)
        r = subprocess.run(['yt-dlp', '-q', '--no-warnings', '-f', 'bv*[height<=1080]/b[height<=1080]/best', '-S', 'res,br', '--download-sections', f'*{ss}-{ss + du}',
                            '--force-keyframes-at-cuts', '-o', raw, '--merge-output-format', 'mp4', src], capture_output=True, text=True, timeout=600)
        if not os.path.exists(raw): return dict(ok=False, error=(r.stderr or r.stdout)[-300:])
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', raw, '-an', '-vf',
                    'scale=w=trunc(min(1920\\,iw)/2)*2:h=-2,fps=24,eq=saturation=1.05', '-c:v', 'libx264', '-crf', '16', '-preset', 'veryfast', out], check=True)
    r2 = None
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', '1', '-i', out, '-frames:v', '1', f'{C}/work/{k}.jpg'])
    h = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=height', '-of', 'csv=p=0', raw], capture_output=True, text=True).stdout.strip()
    return dict(ok=os.path.exists(out), src_height=h)
from concurrent.futures import ThreadPoolExecutor
def _og(k):
    a = A[k]; raw = f'{C}/raw/{k}.jpg'
    ok, meta = og_image(a['page'], raw); r = dict(ok=bool(ok), meta=meta)
    if ok:
        try: prepare(k, dict(a, kind='case_img'), raw, r)
        except Exception as e: r['ok'] = False; r['error'] = repr(e)[:200]
    print(k, r, flush=True); return k, r
with ThreadPoolExecutor(8) as ex:
    for k, r in ex.map(_og, [k for k in A if A[k]['kind'] == 'og']): rep[k] = r
for k, a in A.items():
    if a['kind'] != 'video': continue
    try: rep[k] = video(k, a)
    except Exception as e: rep[k] = dict(ok=False, error=repr(e)[:300])
    print(k, rep[k], flush=True)
for k, a in A.items():
    if a['kind'] in ('og', 'video'): continue
    ext = '.pdf' if a['kind'] == 'pdf' else ('.tif' if a.get('url', '').lower().endswith(('.tif', '.tiff')) else '.jpg')
    raw = f'{C}/raw/{k}{ext}'
    if a['kind'] == 'og':
        ok, meta = og_image(a['page'], raw); rep[k] = dict(ok=bool(ok), meta=meta)
        a = dict(a, kind='case_img')
        if ok:
            try: prepare(k, a, raw, rep[k])
            except Exception as e: rep[k]['ok'] = False; rep[k]['error'] = repr(e)[:200]
        print(k, rep[k], flush=True); continue
    ok = (a['kind'] == 'commons' and a.get('w', 0) > 1920 and get(thumb_url(a), raw)) or get(a['url'], raw) or (a.get('alt') and get(a['alt'], raw))
    for u in a.get('alt_urls', []):
        if ok: break
        ok = get(u, raw)
    if a['kind'] == 'commons': time.sleep(1.5)
    r = rep[k] = dict(ok=bool(ok))
    if not ok: continue
    try:
        prepare(k, a, raw, r)
    except Exception as e:
        r['ok'] = False; r['error'] = repr(e)[:300]
    print(k, r, flush=True)

if mode == 'review':
    os.makedirs(R, exist_ok=True); json.dump(rep, open(f'{R}/report.json', 'w'), indent=1)
json.dump(rep, open(f'{C}/work/report.json', 'w'), indent=1)
missing = [k for k, r in rep.items() if not r['ok']]
print('MISSING', missing)
# filings and handouts are required; a missing Commons/Unsplash photo falls back to a credited Philadelphia photo
if mode == 'render' and any(A[k]['kind'] in ('pdf', 'case_img') for k in missing): sys.exit(1)
