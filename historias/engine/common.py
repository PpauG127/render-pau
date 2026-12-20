"""Shared content toolkit for every episode: scene constructors, real-photo assignment and 5-second photo rotation.
An episode's content.py does `from common import *`, calls seg(...) for every line, then finalize(RULES, BLOCK_POOL, PLACE)."""
import json, os, math
EPDIR = os.path.abspath(os.environ.get('EPDIR', '.'))
A = json.load(open(os.path.join(EPDIR, 'assets.json')))
S = []
_rp = os.path.join(EPDIR, '.cache', 'work', 'report.json')
OK = json.load(open(_rp)) if os.path.exists(_rp) else {}
# identical pictures published by several outlets count once
DUP = {}
def _dedupe():
    try:
        import cv2
    except Exception: return
    seen = {}
    for k in A:
        p = os.path.join(EPDIR, '.cache', 'work', k + '.jpg')
        if not os.path.exists(p): continue
        im = cv2.imread(p, cv2.IMREAD_GRAYSCALE)
        if im is None: continue
        hh, ww = im.shape[:2]
        # logos, icons and placeholder graphics: too small, too flat or extreme shapes
        if min(hh, ww) < 330 or ww / hh > 3.2 or hh / ww > 2.2 or float(im.std()) < 28: DUP[k] = None; continue
        h = cv2.resize(im, (9, 8), interpolation=cv2.INTER_AREA); bits = (h[:, 1:] > h[:, :-1]).flatten()
        for k2, b2 in seen.items():
            if (bits != b2).sum() <= 6: DUP[k] = k2; break
        else: seen[k] = bits
_dedupe()
def seg(block, vo, v, p=0.5, m=None, src=""):
    S.append(dict(block=block, vo=vo, v=v, p=p, m=m, src=src))

def P(img, fx=.5, fy=.5, mv="in", tag="", over=None, sub=None, small=None):
    return dict(t="photo", img=img, fx=fx, fy=fy, mv=mv, tag=tag, over=over, sub=sub, small=small)
def CARD(kicker, big, sub=None, src=None, accent="white"):
    return dict(t="card", kicker=kicker, big=big, sub=sub, src=src, accent=accent)
def NUM(value, label, src=None, accent="lime", note=None):
    return dict(t="num", value=value, label=label, src=src, accent=accent, note=note)
def TL(title, items, hi, src=None):
    return dict(t="tl", title=title, items=items, hi=hi, src=src)
def MSG(bubbles, tag, head=None):
    return dict(t="msg", bubbles=bubbles, tag=tag, head=head)
def PARA(date, text, src):
    return dict(t="para", date=date, text=text, src=src)
def DOC(src, lines, hl=None, label="Transcribed excerpt"):
    return dict(t="doc", src=src, lines=lines, hl=hl, label=label)
def LEDGER(title, rows, hi=None, note=None):
    return dict(t="ledger", title=title, rows=rows, hi=hi, note=note)
def HEAD(outlet, date, headline, note=None, hi_note=False):
    return dict(t="head", outlet=outlet, date=date, headline=headline, note=note, hi_note=hi_note)
def VS(left, right, src=None, hi=None):
    return dict(t="vs", left=left, right=right, src=src, hi=hi)
def DOTS(stage, n, label):
    return dict(t="dots", stage=stage, n=n, label=label)

def CLIP(key, tag=None, over=None):
    """Archive news footage, full screen, muted under the narration."""
    return dict(t="clip", key=key, tag=tag, over=over)

def cred(k):
    a = A[k]
    if a['kind'] == 'commons': return f"Photo: {a.get('author','')[:40]} / Wikimedia Commons · {a.get('license','')}"
    if a['kind'] == 'unsplash': return f"Photo: {a['author']} / Unsplash"
    if a['kind'] == 'video': return a.get('credit', '')
    return a.get('credit', '')
C = cred
PLACE = {}
def CP(key, tag=None, fx=.5, fy=.45, mv="in", over=None, sub=None):
    """Full-screen real photo with its own credit."""
    v = P(key, fx, fy, mv, tag or label(key), over, sub); v['credit'] = cred(key); return v
def _ogtitle(k):
    t = ((OK.get(k) or {}).get('meta') or {}).get('og:title', '')
    for sep in (' | ', ' - ', ' – ', ' — '):
        if sep in t and len(t.split(sep)[0]) > 25: t = t.split(sep)[0]
    return ('Coverage: ' + (t if len(t) <= 80 else t[:77].rsplit(' ', 1)[0] + '…')) if t else ''
def label(k):
    a = A[k]
    if a['kind'] in ('case_img', 'og'):
        cap = a.get('caption') or _ogtitle(k)
        return f"{cap} · {a.get('date','')}".strip(' ·')
    return PLACE.get(k, a.get('caption', ''))

# ---- real-document crops (only for episodes with court PDFs)
def DP(key, page, hl, lab, above=0.03, below=0.03, note=None, src=None, xr=(0.07, 0.93)):
    import docfind as _df
    rects = []
    for ph in hl:
        h = [x for x in _df.find(key, ph) if x[0] == page]
        assert h, (key, page, ph)
        rects.append(h[0][1:])
    y0 = max(0.0, min(r[1] for r in rects) - above); y1 = min(1.0, max(r[3] for r in rects) + below)
    ws = sorted(_df.load(key)[page - 1], key=lambda w: (w[1], w[0])); rows = []
    for w in ws:
        if rows and abs(rows[-1][-1][1] - w[1]) < 0.005: rows[-1].append(w)
        else: rows.append([w])
    ln = [(min(w[1] for w in L), max(w[3] for w in L)) for L in rows]
    inside = [l for l in ln if y0 <= (l[0] + l[1]) / 2 <= y1]
    if inside: y0 = max(0.0, min(l[0] for l in inside) - .008); y1 = min(1.0, max(l[1] for l in inside) + .008)
    return dict(t="page", asset=key, page=page, fbox=(xr[0], y0, xr[1], y1), fhl=[(r[0] - .004, r[1] - .003, r[2] + .004, r[3] + .003) for r in rects],
                label=lab, note=note, src=src or A[key].get('credit', ''))

# ---- photo pass + rotation
def usable(k): return k in A and k not in DUP and (not OK or k not in OK or OK[k]['ok'])
def photo_ok(k): return usable(k) and A[k]['kind'] not in ('video', 'pdf')
RULES, BLOCK_POOL = [], {}
MAX_HOLD_F = 120
def meta(k):
    a = A[k]
    if a['kind'] in ('case_img', 'og'):
        cap = label(k); return dict(key=k, credit=a.get('credit', ''), caption=cap, tag=cap)
    return dict(key=k, credit=cred(k), caption=PLACE.get(k), tag=PLACE.get(k, ''))
def _pool_for(s_):
    out = []
    for keys, pool in RULES:
        if any(k.lower() in s_['vo'].lower() for k in keys): out += pool
    out += BLOCK_POOL.get(s_['block'], [])
    res = []
    for k in out:
        if k not in res and photo_ok(k): res.append(k)
    return res or [k for k in A if photo_ok(k)][:3]
def finalize(rules, block_pool, place):
    RULES[:] = rules; BLOCK_POOL.update(block_pool); PLACE.update(place)
    last = None
    for s_ in S:
        v = s_['v']
        if v['t'] == 'clip':
            if usable(v['key']): v['credit'] = cred(v['key']); last = None; continue
            alt = _pool_for(s_)[0]; s_['v'] = v = CP(alt, over=v.get('over'), sub=v.get('tag'))
        if v['t'] == 'photo':
            if not photo_ok(v['img']):
                _pl = _pool_for(s_); alt = ([k for k in _pl if k != last] or _pl)[0]; nv = CP(alt, mv=v['mv'], over=v.get('over'), sub=v.get('sub')); s_['v'] = nv; v = nv
            v['tag'] = v.get('tag') or label(v['img']); v['credit'] = v.get('credit') or cred(v['img'])
            last = v['img']; continue
        if v['t'] == 'dots': continue
        pool = _pool_for(s_); c = [k for k in pool if k != last] or pool
        k = c[(len(S) + S.index(s_)) % len(c)] if v['t'] not in ('page',) else c[0]
        k = c[0]
        m = meta(k); v['side'] = k; v['side_credit'] = m['credit']; v['side_caption'] = m['caption']; last = k
        # split screen is the exception: side-by-side comparisons and a few others; everything else sits on a full-screen photo
        nG = sum(1 for x in S[:S.index(s_)] if x['v'].get('side'))
        v['lay'] = 'split' if (v['t'] == 'vs' or nG % 11 == 5) else 'over'
def rotate(scenes):
    from collections import Counter
    used = Counter()
    for sc in scenes:
        v = sc['v']
        first = v.get('side') or (v.get('img') if v['t'] == 'photo' else None)
        if not first or v['t'] == 'clip': continue
        n = -(-sc['frames'] // MAX_HOLD_F)
        keys = [first]; used[first] += 1
        pool = _pool_for(sc)
        for j in range(1, n):
            cand = [k for k in pool if k != keys[-1] and k not in keys[-2:]] or [k for k in pool if k != keys[-1]] or pool
            k = min(cand, key=lambda k: (used[k], cand.index(k))); keys.append(k); used[k] += 1
        v['rot'] = [meta(k) for k in keys]; v['rot_len'] = -(-sc['frames'] // n)
    return used
