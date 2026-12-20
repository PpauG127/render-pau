"""Episode renderer. Design lives here; content lives in script.py; timing lives in build/scenes.json.
Every animation is driven by the local frame index of its scene (24 fps), never by wall-clock time.
Usage: python3 render.py <scene_index> [<scene_index> ...]   (writes out/scenes/NNN.mp4)
       python3 render.py --still <scene_index> <frame>       (writes a PNG for review)
"""
import json, os, sys, math, subprocess
import numpy as np, cv2, cairocffi as cairo

ROOT = os.path.abspath(os.environ.get('EPDIR', '.'))
CASE = {k for k, a in json.load(open(f'{ROOT}/assets.json')).items() if a['kind'] in ('case_img', 'og')}
W, H, FPS = 3840, 2160, 24
MX, MY = int(W * .06), int(H * .06)          # 6 % safe margin
BG = (0x10/255, 0x14/255, 0x16/255); WHITE = (0xF8/255, 0xF7/255, 0xF1/255)
LIME = (0xC4/255, 0xFF/255, 0x55/255); RED = (0xF0/255, 0x51/255, 0x36/255)
GREY = (0.56, 0.59, 0.60); PANEL = (0.10, 0.125, 0.135); LINE = (0.22, 0.25, 0.26)
ACC = dict(white=WHITE, lime=LIME, red=RED)
INTER, BARLOW, MONO = 'Inter', 'Barlow Condensed', 'DM Mono'
BASE_W, BASE_H = 4224, 2376                   # 16:9 working crop before motion (≥ 3840×2160 after 6 % zoom)

def clamp(x, a=0., b=1.): return a if x < a else b if x > b else x
def smooth(t): t = clamp(t); return t * t * (3 - 2 * t)
def ease_in(f, n=8): return smooth(f / max(1, n - 1))

# ----------------------------------------------------------------------------- cairo helpers
def new_surface():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s); return s, c

def font(c, fam, size, bold=False):
    c.select_font_face(fam, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size)

def text(c, s, x, y, fam, size, col, bold=False, a=1., align='l', track=0):
    font(c, fam, size, bold); c.set_source_rgba(*col, a)
    if track:
        ws = [c.text_extents(ch)[4] + track for ch in s]; tw = sum(ws) - track
    else:
        tw = c.text_extents(s)[4]
    if align == 'c': x -= tw / 2
    elif align == 'r': x -= tw
    if track:
        for ch, w in zip(s, ws): c.move_to(x, y); c.show_text(ch); x += w
    else:
        c.move_to(x, y); c.show_text(s)
    return tw

def width(c, s, fam, size, bold=False): font(c, fam, size, bold); return c.text_extents(s)[4]

def wrap(c, s, fam, size, maxw, bold=False):
    out = []
    for para in s.split('\n'):
        line = ''
        for w_ in para.split(' '):
            t = (line + ' ' + w_).strip()
            if width(c, t, fam, size, bold) <= maxw or not line: line = t
            else: out.append(line); line = w_
        out.append(line)
    return out

def rrect(c, x, y, w, h, r):
    c.new_sub_path(); c.arc(x + w - r, y + r, r, -math.pi/2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi/2)
    c.arc(x + r, y + h - r, r, math.pi/2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5*math.pi); c.close_path()

PLAIN = [False]; TRANSP = [False]
def fill_bg(c):
    if TRANSP[0]: return
    c.set_source_rgb(*BG); c.paint()
    if PLAIN[0]: return
    g = cairo.RadialGradient(W*.5, H*.42, 200, W*.5, H*.5, W*.75)
    g.add_color_stop_rgba(0, 1, 1, 1, .035); g.add_color_stop_rgba(1, 0, 0, 0, .25)
    c.set_source(g); c.paint()

def source_tag(c, s, a=1., y=None):
    if s: text(c, s.upper(), MX, y or H - MY + 10, MONO, 46, GREY, a=a, track=1)

def pill(c, s, x, y, a=1., col=WHITE):
    font(c, MONO, 46); tw = c.text_extents(s.upper())[4] + len(s) * 1
    c.set_source_rgba(*BG, .72 * a); rrect(c, x - 26, y - 56, tw + 52, 80, 14); c.fill()
    text(c, s.upper(), x, y, MONO, 46, col, a=a, track=1)

def to_np(surf):
    surf.flush()
    return np.ndarray((H, W, 4), np.uint8, surf.get_data()).copy()   # BGRA premultiplied

def bgr(arr): return np.ascontiguousarray(arr[:, :, :3])

# ----------------------------------------------------------------------------- photo layer
_cache = {}
def photo_base(img, fx, fy):
    key = (img, fx, fy)
    if key in _cache: return _cache[key]
    im = cv2.imread(f'{ROOT}/.cache/work/{img}.jpg', cv2.IMREAD_COLOR)
    h, w = im.shape[:2]
    cw, ch = (w, int(w * 9 / 16)) if w / h < 16 / 9 else (int(h * 16 / 9), h)
    if cw < BASE_W or ch < BASE_H:
        _cache[key] = (None, im, 0); return _cache[key]
    x0 = int(clamp(fx * w - cw / 2, 0, w - cw)); y0 = int(clamp(fy * h - ch / 2, 0, h - ch))
    base = cv2.resize(im[y0:y0 + ch, x0:x0 + cw], (BASE_W, BASE_H), interpolation=cv2.INTER_AREA)
    # local focus point inside the crop
    lfx = clamp((fx * w - x0) / cw, .2, .8); lfy = clamp((fy * h - y0) / ch, .2, .8)
    _cache[key] = (base, lfx, lfy); return _cache[key]

def photo_frame(v, f, n):
    base, lfx, lfy = photo_base(v['img'], v['fx'], v['fy'])
    if base is None: return framed_frame(v, lfx, f, n)
    p = smooth(f / max(1, n - 1)); mv = v['mv']
    zmax = 1.06
    if mv == 'in': s = 1 + (zmax - 1) * p
    elif mv == 'out': s = zmax - (zmax - 1) * p
    elif mv in ('pl', 'pr'): s = zmax
    else: s = 1.0
    ww, wh = BASE_W / s, BASE_H / s
    if mv in ('pl', 'pr'):
        slack = BASE_W - ww; x0 = slack * (p if mv == 'pr' else 1 - p)
        y0 = clamp(lfy * BASE_H - wh / 2, 0, BASE_H - wh)
    else:
        # zoom toward the focus point
        cx = BASE_W / 2 + (lfx * BASE_W - BASE_W / 2) * (s - 1) / (zmax - 1 + 1e-9) * .9
        cy = BASE_H / 2 + (lfy * BASE_H - BASE_H / 2) * (s - 1) / (zmax - 1 + 1e-9) * .9
        x0 = clamp(cx - ww / 2, 0, BASE_W - ww); y0 = clamp(cy - wh / 2, 0, BASE_H - wh)
    k = W / ww
    M = np.float32([[k, 0, -x0 * k], [0, k, -y0 * k]])
    return cv2.warpAffine(base, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

FR_TOP, FR_BOT = MY + 40, H - MY - 300          # framed photos live between these lines
_fr = {}
def framed_layers(v, im):
    """Sub-4K original: shown at native size or smaller (never enlarged), on charcoal with a dim blurred wash."""
    key = v['img']
    if key in _fr: return _fr[key]
    h, w = im.shape[:2]
    s = min(ENL_MAX if v['img'] in CASE else 1.0, (W - 2 * MX) / w, (FR_BOT - FR_TOP) / h)
    if s > 1: ENLARGED[v['img']] = round(s, 2)
    fw, fh = int(w * s), int(h * s)
    fg = cv2.resize(im, (fw, fh), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_LANCZOS4) if s != 1 else im.copy()
    small = cv2.resize(im, (W // 8, H // 8), interpolation=cv2.INTER_AREA)
    small = cv2.GaussianBlur(small, (0, 0), 9)
    wash = cv2.resize(small, (W, H), interpolation=cv2.INTER_LINEAR)
    bg = np.full((H, W, 3), (0x16, 0x14, 0x10), np.uint8)
    bg = cv2.addWeighted(bg, 0.78, wash, 0.22, 0)
    x0 = (W - fw) // 2; y0 = FR_TOP + (FR_BOT - FR_TOP - fh) // 2
    # soft shadow + thin frame
    cv2.rectangle(bg, (x0 - 14, y0 - 14), (x0 + fw + 14, y0 + fh + 14), (0x2a, 0x26, 0x22), -1)
    _fr[key] = (bg, fg, x0, y0, s); return _fr[key]

def framed_frame(v, im, f, n):
    bg, fg, x0, y0, s = framed_layers(v, im)
    out = bg.copy(); fh, fw = fg.shape[:2]
    e = ease_in(f, 8)
    if e < 1:
        out[y0:y0 + fh, x0:x0 + fw] = cv2.addWeighted(fg, e, out[y0:y0 + fh, x0:x0 + fw], 1 - e, 0)
    else:
        out[y0:y0 + fh, x0:x0 + fw] = fg
    return out

def photo_overlay(v):
    """Static overlay for a photo scene → (BGRA premultiplied full frame, y_top of text block)."""
    s, c = new_surface()
    if photo_base(v['img'], v['fx'], v['fy'])[0] is None:
        y = H - MY - 30
        if v.get('credit'): text(c, v['credit'].upper(), W - MX, y, MONO, 42, GREY, align='r', track=1)
        if v.get('tag'): text(c, v['tag'], MX, y - 70, INTER, 56, WHITE)
        y -= 170
        if v.get('over'):
            tw = text(c, v['over'], MX - 4, y, BARLOW, 170, LIME if v['over'].startswith('$') else WHITE, bold=True)
            if v.get('sub'): text(c, v['sub'], MX + tw + 60, y - 10, INTER, 76, WHITE)
        elif v.get('sub'): text(c, v['sub'], MX, y - 10, INTER, 80, WHITE)
        return to_np(s)
    # legibility gradient: left/bottom
    g = cairo.LinearGradient(0, H * .45, 0, H)
    g.add_color_stop_rgba(0, *BG, 0); g.add_color_stop_rgba(1, *BG, .82 if v.get('over') else .45)
    c.set_source(g); c.rectangle(0, H * .45, W, H * .55); c.fill()
    g = cairo.LinearGradient(0, 0, 0, 260); g.add_color_stop_rgba(0, *BG, .55); g.add_color_stop_rgba(1, *BG, 0)
    c.set_source(g); c.rectangle(0, 0, W, 260); c.fill()
    if v.get('tag'): pill(c, v['tag'], MX + 26, MY + 40)
    if v.get('credit'): text(c, v['credit'].upper(), W - MX, MY + 30, MONO, 40, WHITE, a=.8, align='r', track=1)
    y = H - MY - 40
    if v.get('small'): text(c, v['small'].upper(), MX, y, MONO, 52, GREY, track=1); y -= 110
    if v.get('sub'): text(c, v['sub'], MX, y, INTER, 84, WHITE); y -= 130
    if v.get('over'):
        col = LIME if v['over'].startswith('$') else WHITE
        text(c, v['over'], MX - 8, y, BARLOW, 300, col, bold=True)
    return to_np(s)

def blend(dst, ov, o=1., dy=0, rows=None):
    """Composite premultiplied BGRA overlay onto BGR frame (in place). rows=(y0,y1) restricts work."""
    y0, y1 = rows or (0, H)
    src = ov[y0:y1]
    if dy:
        src = np.roll(src, dy, axis=0)
    a = src[:, :, 3]
    if o < 1:
        a = cv2.convertScaleAbs(a, alpha=o); col = cv2.convertScaleAbs(src[:, :, :3], alpha=o)
    else:
        col = src[:, :, :3]
    inv = cv2.merge([255 - a] * 3)
    region = dst[y0:y1]
    cv2.add(cv2.multiply(region, inv, scale=1 / 255), col, dst=region)

# ----------------------------------------------------------------------------- graphic scenes
def anim(f, delay=0, n=8):
    e = ease_in(f - delay, n) if f >= delay else 0.
    return e, (1 - e) * 24

def draw_card(c, v, f, cont):
    fill_bg(c)
    acc = ACC.get(v.get('accent', 'white'), WHITE)
    e, dy = (1, 0) if cont else anim(f)
    y = H * .30
    text(c, v['kicker'], MX, y + dy, MONO, 74, acc if acc != WHITE else LIME, a=e, track=2)
    c.set_source_rgba(*acc, e); c.rectangle(MX, y + 50 + dy, 160 * e, 10); c.fill()
    e2, dy2 = (1, 0) if cont else anim(f, 3)
    yy = y + 300
    for ln in v['big'].split('\n'):
        for l2 in wrap(c, ln, BARLOW, 230, W - 2 * MX, True):
            text(c, l2, MX - 6, yy + dy2, BARLOW, 230, WHITE, True, a=e2); yy += 230
    if v.get('sub'):
        e3, dy3 = anim(f, 6)
        yy += 50
        for l2 in wrap(c, v['sub'], INTER, 84, W - 2 * MX):
            text(c, l2, MX, yy + dy3, INTER, 84, GREY if acc == WHITE else WHITE, a=e3 * .95); yy += 112
    source_tag(c, v.get('src'))

def draw_num(c, v, f, cont):
    fill_bg(c)
    acc = ACC.get(v.get('accent', 'lime'))
    e, dy = (1, 0) if cont else anim(f, 0, 10)
    val = v['value'] if cont else count_up(v['value'], f)
    sz = 520 * (1 + .08 * (1 - ease_in(f - 18, 6))) if (not cont and 18 <= f < 24) else 520
    text(c, val, W / 2, H * .56 + dy, BARLOW, sz, acc, True, a=e, align='c')
    if not cont:   # a lime rule that draws under the figure
        c.set_source_rgba(*acc, .9 * e); c.rectangle(W / 2 - 700 * ease_in(f - 4, 16), H * .56 + 70, 1400 * ease_in(f - 4, 16), 10); c.fill()
    if v.get('label'): text(c, v['label'], W / 2, H * .56 + 180 + dy, INTER, 88, WHITE, a=e, align='c')
    if v.get('note'):
        e2, dy2 = anim(f, 0 if cont else 8)
        text(c, v['note'].upper(), W / 2, H * .56 + 330 + dy2, MONO, 64, RED if acc != RED else WHITE, a=e2, align='c', track=2)
    source_tag(c, v.get('src'))

import re as _re
def count_up(value, f, n=20):
    """Animate the first number in a label from 0 to its value, keeping prefix/suffix and formatting."""
    m = _re.search(r'(\d[\d,]*\.?\d*)', value)
    if not m or f >= n: return value
    raw = m.group(1); num = float(raw.replace(',', '')); p = smooth(f / n)
    dec = len(raw.split('.')[1]) if '.' in raw else 0
    cur = num * p
    txt = f'{cur:,.{dec}f}' if ',' in raw or num >= 10000 else f'{cur:.{dec}f}'
    return value[:m.start()] + txt + value[m.end():]

def doc_box(c, x, y, w, h, a=1.):
    c.set_source_rgba(*PANEL, a); rrect(c, x, y, w, h, 28); c.fill()
    c.set_source_rgba(*LINE, a); c.set_line_width(3); rrect(c, x, y, w, h, 28); c.stroke()

def draw_times(c, v, f, cont):
    fill_bg(c)
    stage = v['stage']
    text(c, 'TWO FUNDRAISERS · FRIDAY, NOV 10, 2017', MX, MY + 120, MONO, 64, GREY, track=2)
    cards = [('¶7 · CREATED BY MARK D\'AMICO', '5:48 PM', 'Fundraiser #1'), ('¶8 · CREATED BY KATE McCLURE', '5:57 PM', 'Fundraiser #2')]
    cw, chh = 1560, 900; gap = W - 2 * MX - 2 * cw; ys = H * .26
    for i, (k, t, l) in enumerate(cards):
        e, dy = (1, 0) if (cont or stage > 0) else anim(f, i * 6)
        x = MX + i * (cw + gap)
        doc_box(c, x, ys + dy, cw, chh, e)
        text(c, k, x + 80, ys + 140 + dy, MONO, 54, GREY, a=e, track=1)
        text(c, t, x + 80, ys + 560 + dy, BARLOW, 400, WHITE, True, a=e)
        text(c, l, x + 80, ys + 760 + dy, INTER, 80, WHITE, a=e * .8)
        # highlight the time
        if stage >= 0:
            hp = ease_in(f - (14 if not cont else 0), 12) if stage == 0 else 1
            c.set_source_rgba(*LIME, .22); c.rectangle(x + 60, ys + 240 + dy, (cw - 120) * hp, 380); c.fill()
    if stage >= 1:
        bp = ease_in(f, 14); x1 = MX + 80 + 700; x2 = MX + cw + gap + 80 + 700; yb = ys + chh + 110
        c.set_source_rgba(*LIME, 1); c.set_line_width(10)
        c.move_to(x1, yb - 60); c.line_to(x1, yb); c.line_to(x1 + (x2 - x1) * bp, yb)
        if bp >= .999: c.line_to(x2, yb - 60)
        c.stroke()
        e3, dy3 = anim(f, 12, 8)
        text(c, '9 MINUTES APART', (x1 + x2) / 2, yb + 170 + dy3, BARLOW, 170, LIME, True, a=e3, align='c')
    source_tag(c, 'Summary of U.S. v. D\'Amico, FBI affidavit ¶7–8 · Eastern Time · not a scan')

CAMP_ROWS = {
    0: ([('Created', 'Nov 10 · 5:48 PM'), ('By', 'Mark D\'Amico'), ('Title', '"Paying it forward"'), ('Goal', '$10,000'), ('Donations', '$0')], [('Created', 'Nov 10 · 5:57 PM'), ('By', 'Kate McClure'), ('Goal', '$10,000')], 0),
    1: ([('Created', 'Nov 10 · 5:48 PM'), ('By', 'Mark D\'Amico'), ('Title', '"Paying it forward"'), ('Goal', '$10,000'), ('Donations', '$0')], [('Created', 'Nov 10 · 5:57 PM'), ('By', 'Kate McClure'), ('Goal', '$10,000'), ('Story', 'Out of gas on I-95 · his last $20'), ('Raised', '$400,000+ by December')], 1),
    2: ([('Created', 'Nov 10 · 5:48 PM'), ('By', 'Mark D\'Amico'), ('Goal', '$10,000'), ('Donations', '$0'), ('Status', 'Shut down weeks later')], [('Created', 'Nov 10 · 5:57 PM'), ('By', 'Kate McClure'), ('Goal', '$10,000'), ('Status', 'Live that night')], 0),
    3: ([('Created', 'Nov 10 · 5:48 PM'), ('Title', '"Paying it forward"'), ('Goal', '$10,000'), ('Story', 'Not described in the complaint'), ('Donations', '$0')], [('Created', 'Nov 10 · 5:57 PM'), ('Goal', '$10,000'), ('Story', 'Out of gas on I-95 · his last $20'), ('Donations', 'Thousands of donors')], 1),
    4: (None, [('Created', 'Nov 10 · 5:57 PM'), ('By', 'Kate McClure'), ('Goal', '$10,000'), ('Donations', '$0')], 1),
}

def camp_card(c, x, y, w, title, rows, lit, e, dy, stage_new):
    h = 200 + 150 * len(rows) + 40
    doc_box(c, x, y + dy, w, h, e)
    text(c, title, x + 80, y + 150 + dy, BARLOW, 120, LIME if lit else WHITE, True, a=e * (1 if lit else .55))
    for i, (k, val) in enumerate(rows):
        yy = y + 320 + i * 150 + dy
        a = e * (1 if lit else .5)
        text(c, k.upper(), x + 80, yy, MONO, 52, GREY, a=a, track=1)
        col = WHITE
        if k == 'Donations' and val == '$0': col = RED
        if k in ('Story', 'Raised') and lit and 'Not' not in val: col = LIME
        if k == 'Status' and 'Shut' in val: col = RED
        text(c, val, x + 520, yy, INTER, 62 if width(c, val, INTER, 74) > w - 620 else 74, col, bold=(col != WHITE), a=a)

def draw_camp(c, v, f, cont):
    fill_bg(c)
    l, r, lit = CAMP_ROWS[v['stage']]
    cw = 1600; gap = W - 2 * MX - 2 * cw; y = H * .17
    e, dy = (1, 0) if cont else anim(f)
    if l is None:
        camp_card(c, (W - cw) / 2, y, cw, 'FUNDRAISER #2 · KATE', r, True, e, dy, True)
    else:
        camp_card(c, MX, y, cw, 'FUNDRAISER #1 · MARK', l, lit == 0, e, dy, False)
        e2, dy2 = (1, 0) if cont else anim(f, 5)
        camp_card(c, MX + cw + gap, y, cw, 'FUNDRAISER #2 · KATE', r, lit == 1, e2, dy2, True)
    source_tag(c, 'Schematic based on U.S. v. D\'Amico ¶7–9, ¶11 · not a screenshot of the pages')

def draw_tl(c, v, f, cont):
    fill_bg(c)
    text(c, v['title'], MX, MY + 120, MONO, 64, GREY, track=2)
    items = v['items']; n = len(items); x0, x1 = MX + 380, W - MX - 380; y = H * .52
    lp = 1 if cont else ease_in(f, 14)
    c.set_source_rgba(*LINE, 1); c.set_line_width(8); c.move_to(x0, y); c.line_to(x0 + (x1 - x0) * lp, y); c.stroke()
    for i, (t, lab) in enumerate(items):
        x = x0 + (x1 - x0) * (i / (n - 1) if n > 1 else .5)
        e, dy = (1, 0) if cont else anim(f, 4 + i * 4)
        hi = v['hi'] is not None and i == v['hi']
        past = v['hi'] is not None and i < v['hi']
        col = LIME if hi else WHITE
        a = e * (1 if (hi or v['hi'] is None) else (.75 if past else .4))
        c.set_source_rgba(*col, a); c.arc(x, y, 34 if hi else 22, 0, 2 * math.pi); c.fill()
        if hi:
            hp = ease_in(f, 10) if not cont else ease_in(f, 10)
            c.set_source_rgba(*LIME, .35 * hp); c.arc(x, y, 34 + 40 * hp, 0, 2 * math.pi); c.set_line_width(6); c.stroke()
        if t: text(c, t, x, y - 120 + dy, MONO, 92 if hi else 80, col, a=a, align='c')
        for j, l2 in enumerate(wrap(c, lab, INTER, 76, (x1 - x0) / max(n, 2) * .95)):
            text(c, l2, x, y + 170 + j * 96 + dy, INTER, 76, col, bold=hi, a=a, align='c')
    source_tag(c, v.get('src'))

def draw_msg(c, v, f, cont, dur_f):
    fill_bg(c)
    # phone-like column, centred
    colw = 2200; x0 = (W - colw) / 2
    if v.get('head'): text(c, v['head'].upper(), W / 2, MY + 150, MONO, 66, GREY, align='c', track=2)
    bub = v['bubbles']; nb = len(bub)
    # timing: first bubble at 6 f; later bubbles spaced to leave reading time
    gap = min(int(2.2 * FPS), max(int(1.0 * FPS), (dur_f - 12) // max(1, nb) // 1))
    y = H * .30
    for i, (who, s, side) in enumerate(bub):
        t0 = 6 + i * gap
        if f < t0: break
        p = ease_in(f - t0, 7); dy = 24 * (1 - p)
        lines = wrap(c, s, INTER, 100, colw * .72)
        bw = max(width(c, l, INTER, 100) for l in lines) + 140; bh = len(lines) * 130 + 90
        bx = x0 + colw - bw if side == 'R' else x0
        text(c, who.upper(), bx + (bw - 30 if side == 'R' else 30), y - 30 + dy, MONO, 54, GREY, a=p, align='r' if side == 'R' else 'l', track=1)
        c.set_source_rgba(*(LIME if side == 'R' else (0.20, 0.235, 0.25)), p)
        rrect(c, bx, y + dy, bw, bh, 56); c.fill()
        for j, l in enumerate(lines):
            text(c, l, bx + 70, y + 125 + j * 130 + dy, INTER, 100, BG if side == 'R' else WHITE, a=p)
        y += bh + 170
    pill(c, v['tag'], MX + 26, H - MY + 10, col=WHITE)

def draw_para(c, v, f, cont):
    fill_bg(c)
    e, dy = (1, 0) if cont else anim(f)
    text(c, v['date'], MX, H * .30 + dy, MONO, 96, LIME, a=e, track=3)
    c.set_source_rgba(*LIME, e); c.rectangle(MX, H * .30 + 50 + dy, 160, 10); c.fill()
    e2, dy2 = anim(f, 0 if cont else 4)
    yy = H * .30 + 260
    for l in wrap(c, v['text'], INTER, 120, W - 2 * MX - 200, True):
        text(c, l, MX, yy + dy2, INTER, 120, WHITE, True, a=e2); yy += 160
    e3, _ = anim(f, 8)
    source_tag(c, v['src'], a=e3)

def draw_doc(c, v, f, cont):
    fill_bg(c)
    text(c, v['label'].upper(), MX, MY + 120, MONO, 56, GREY, track=2)
    text(c, v['src'], MX, MY + 230, INTER, 76, WHITE, True)
    bx, by, bw = MX, H * .27, W - 2 * MX; lh = 170
    bh = len(v['lines']) * lh + 160
    e, dy = (1, 0) if cont else anim(f)
    doc_box(c, bx, by + dy, bw, bh, e)
    for i, l in enumerate(v['lines']):
        yy = by + 150 + i * lh + dy
        dim = v['hl'] is not None and i != v['hl']
        if v['hl'] == i:
            hp = ease_in(f - 10, 12)
            tw = width(c, l, MONO, 96)
            c.set_source_rgba(*LIME, .28); c.rectangle(bx + 90, yy - 90, (tw + 40) * hp, 125); c.fill()
        text(c, l, bx + 110, yy, MONO, 96, WHITE, a=e * (.55 if dim else 1))
    source_tag(c, 'Transcribed summary · not a scan of the original document')

def draw_ledger(c, v, f, cont):
    fill_bg(c)
    text(c, v['title'], MX, MY + 120, MONO, 64, GREY, track=2)
    rows = v['rows']; y0 = H * .24; rh = 300
    for i, (k, val, src) in enumerate(rows):
        e, dy = (1, 0) if cont and i < len(rows) - (1 if v.get('_new_row') else 0) else anim(f, i * 4)
        y = y0 + i * rh + dy
        hi = v['hi'] == i
        a = e * (1 if (v['hi'] is None or hi) else .45)
        if hi:
            hp = ease_in(f, 12)
            c.set_source_rgba(*LIME, .12 * e); c.rectangle(MX - 40, y - 30, (W - 2 * MX + 80) * hp, rh - 40); c.fill()
            c.set_source_rgba(*LIME, e); c.rectangle(MX - 40, y - 30, 14, rh - 40); c.fill()
        c.set_source_rgba(*LINE, a); c.rectangle(MX, y + rh - 50, W - 2 * MX, 3); c.fill()
        text(c, k, MX + 30, y + 110, INTER, 84, WHITE, bold=hi, a=a)
        if src: text(c, src.upper(), MX + 30, y + 200, MONO, 48, GREY, a=a, track=1)
        col = RED if val.startswith('$0') or 'gone' in val or 'not made' in val else (LIME if hi else WHITE)
        nums = [_num(r[1]) for r in rows]; mx = max([x for x in nums if x] or [0])
        if mx and nums[i]:   # proportional bar under the row, grows in
            bw = (W - 2 * MX - 60) * (nums[i] / mx) * (1 if cont else ease_in(f - i * 4 - 2, 16))
            c.set_source_rgba(*(LIME if hi else WHITE), (.55 if hi else .22) * a); c.rectangle(MX + 30, y + rh - 78, max(6, bw), 12); c.fill()
        vs = 120 if width(c, val, MONO, 120) < 1900 else 92
        text(c, val, W - MX - 30, y + 140, MONO, vs, col, a=a, align='r')
    if v.get('note'):
        e, _ = anim(f, 0 if cont else 10)
        text(c, v['note'].upper(), MX, H - MY - 70, MONO, 50, RED if 'not' in v['note'].lower() or 'do not' in v['note'].lower() else GREY, a=e, track=1)
    source_tag(c, 'Figures as stated in the cited records')

def _num(s):
    m = _re.search(r'(\d[\d,]*\.?\d*)', s or '')
    if not m: return None
    x = float(m.group(1).replace(',', ''))
    if _re.search(r'\d\s*M\b|million', s): x *= 1e6
    return x

def draw_head(c, v, f, cont):
    fill_bg(c)
    e, dy = (1, 0) if cont else anim(f)
    bx, by, bw, bh = MX + 200, H * .14, W - 2 * MX - 400, 1300
    c.set_source_rgba(0.96, 0.955, 0.94, e); rrect(c, bx, by + dy, bw, bh, 18); c.fill()
    ink = (0.08, 0.09, 0.10)
    text(c, v['outlet'], bx + 120, by + 190 + dy, BARLOW, 110, ink, True, a=e)
    c.set_source_rgba(*ink, .25 * e); c.rectangle(bx + 120, by + 250 + dy, bw - 240, 4); c.fill()
    text(c, v['date'].upper(), bx + 120, by + 350 + dy, MONO, 54, (0.35, 0.36, 0.37), a=e, track=1)
    yy = by + 560
    for l in wrap(c, v['headline'], BARLOW, 150, bw - 240, True):
        text(c, l, bx + 120, yy + dy, BARLOW, 150, ink, True, a=e); yy += 160
    if v.get('note'):
        if v.get('hi_note'):
            hp = 1 if (cont and 'EDITOR' not in v['note']) else ease_in(f - 6, 12)
            ny = by + bh - 330
            c.set_source_rgba(*RED, e * hp); rrect(c, bx + 100, ny + dy, bw - 200, 250, 14); c.fill()
            for j, l in enumerate(wrap(c, v['note'], INTER, 66, bw - 320, True)[:3]):
                text(c, l, bx + 160, ny + 95 + j * 82 + dy, INTER, 66, WHITE, True, a=e * hp)
        else:
            text(c, v['note'], bx + 120, by + bh - 120 + dy, INTER, 62, (0.35, 0.36, 0.37), a=e)
    source_tag(c, v.get('src') or f"Headline as published · {v['outlet']} · re-set in type, not a screenshot")

def draw_vs(c, v, f, cont):
    fill_bg(c)
    cw = 1600; gap = W - 2 * MX - 2 * cw; y = H * .2
    for i, (title, lines) in enumerate([v['left'], v['right']]):
        e, dy = (1, 0) if cont else anim(f, i * 5)
        x = MX + i * (cw + gap)
        lit = v.get('hi') is None or v['hi'] == ('L' if i == 0 else 'R')
        h = 330 + 170 * len(lines)
        doc_box(c, x, y + dy, cw, h, e)
        if lit and v.get('hi'):
            hp = ease_in(f - 4, 12)
            c.set_source_rgba(*LIME, e * hp); c.rectangle(x, y + dy, 14, h); c.fill()
        text(c, title, x + 90, y + 160 + dy, MONO, 60, LIME if lit else GREY, a=e, track=2)
        for j, l in enumerate(lines):
            big = len(lines) <= 2 and j == 0
            text(c, l, x + 90, y + 340 + j * 170 + dy, BARLOW if big else INTER, 150 if big else 84, WHITE, bold=big, a=e * (1 if lit else .55))
    source_tag(c, v.get('src'))

ROLE_DATA = [('NOV 2017', 'BENEFICIARY', 'The man the money is for'), ('AUG 2018', 'PLAINTIFF', 'Says he was cheated'), ('MAR 2019', 'DEFENDANT', 'Admits his part')]
def draw_roles(c, v, f, cont):
    fill_bg(c)
    text(c, 'JOHNNY BOBBITT JR. · ONE PERSON, THREE ROLES', MX, MY + 120, MONO, 64, GREY, track=2)
    cw = 1050; gap = (W - 2 * MX - 3 * cw) / 2; y = H * .3
    for i, (d, r, s) in enumerate(ROLE_DATA):
        e, dy = (1, 0) if cont else anim(f, i * 5)
        lit = v['hi'] == i or v['hi'] == 3
        x = MX + i * (cw + gap)
        doc_box(c, x, y + dy, cw, 900, e)
        a = e * (1 if lit else .45)
        if lit:
            hp = ease_in(f, 10) if v['hi'] != 3 else 1
            c.set_source_rgba(*LIME, e * hp); c.rectangle(x, y + dy, cw * hp, 14); c.fill()
        text(c, d, x + 80, y + 170 + dy, MONO, 74, LIME if lit else GREY, a=a, track=2)
        text(c, r, x + 70, y + 420 + dy, BARLOW, 170, WHITE, True, a=a)
        for j, l in enumerate(wrap(c, s, INTER, 78, cw - 160)):
            text(c, l, x + 80, y + 600 + j * 100 + dy, INTER, 78, WHITE, a=a)
    source_tag(c, 'U.S. v. D\'Amico · Burlington County affidavit · DOJ, Mar 6, 2019')

DOTS_N, DOTS_COLS = 14347, 160
def dots_layout(N=DOTS_N):
    pitch = 18.0 * min(1.0, math.sqrt(DOTS_N / max(N, 1))); cols = int(DOTS_COLS * 18.0 / pitch)
    rows = math.ceil(N / cols); gw = cols * pitch
    x0 = (W - gw) / 2 + pitch / 2; y0 = H * .5 - rows * pitch / 2 + 30
    return pitch, x0, y0, cols, 4.8 * pitch / 18.0

def draw_dots(c, v, f, cont, dur_f):
    fill_bg(c)
    stage = v['stage']
    # reveal in groups of rows during stage 1 only (not the order of real donations)
    N_ = v.get('n', DOTS_N)
    pitch, x0, y0, cols, rad = dots_layout(N_)
    if stage == 1:
        shown = int(N_ * smooth(f / max(1, dur_f * .85 - 1)))
        shown = (shown // (cols * 3)) * cols * 3 if shown < N_ else N_
    else: shown = N_
    c.set_source_rgba(*WHITE, .92)
    for i in range(shown):
        r, k = divmod(i, cols)
        c.arc(x0 + k * pitch, y0 + r * pitch, rad, 0, 2 * math.pi); c.new_sub_path()
    c.fill()
    unit, note = (v.get('label') or 'DONORS|One dot per donor · Burlington County affidavit, p. 2 · arranged in rows, not in order of giving').split('|')
    text(c, f'{shown:,} {unit}', W / 2, y0 - 70, MONO, 72, LIME, align='c', track=3)
    text(c, note.upper(), W / 2, H - MY + 10, MONO, 44, GREY, align='c', track=1)


# ----------------------------------------------------------------------------- real document pages
_pg = {}
def page_img(asset, page):
    k = (asset, page)
    if k not in _pg:
        import glob as _g
        pages = sorted(_g.glob(f'{ROOT}/.cache/work/{asset}/p-*.png'))
        if pages: _pg[k] = cv2.imread(pages[page - 1], cv2.IMREAD_COLOR)
        else:   # layout preview only: low-res review page enlarged to the 400-dpi page size the real render uses
            p = cv2.imread(f'{ROOT}/review/pdf/{asset}_p{page:02d}.jpg', cv2.IMREAD_COLOR); _pg[k] = cv2.resize(p, (3400, int(3400 * p.shape[0] / p.shape[1])))
    return _pg[k]

def page_frame(v, f, n, cont):
    """A crop of the real filing at its rasterised resolution (never enlarged), with one highlighted passage."""
    im = page_img(v['asset'], v['page']); PH, PW = im.shape[:2]
    x0, y0, x1, y1 = [int(a * (PW if i % 2 == 0 else PH)) for i, a in enumerate(v['fbox'])]
    crop = im[y0:y1, x0:x1]
    ch, cw = crop.shape[:2]
    s = min(1.0, (W - 2 * MX - 120) / cw, (H - 2 * MY - 380) / ch)
    if s < 1: crop = cv2.resize(crop, (int(cw * s), int(ch * s)), interpolation=cv2.INTER_AREA)
    ch, cw = crop.shape[:2]
    crop = crop.copy()
    hp = ease_in(f - 10, 12) if not cont else 1
    for (hx0, hy0, hx1, hy1) in [[int(a * (PW if i % 2 == 0 else PH)) for i, a in enumerate(r)] for r in v.get('fhl', [])]:
        a0, b0 = int((hx0 - x0) * s), int((hy0 - y0) * s); a1, b1 = int((hx1 - x0) * s), int((hy1 - y0) * s)
        a1 = int(a0 + (a1 - a0) * hp)
        if a1 > a0 and b1 > b0:
            reg = crop[b0:b1, a0:a1]
            tint = np.empty_like(reg); tint[:] = (0x55, 0xFF, 0xC4)
            crop[b0:b1, a0:a1] = cv2.multiply(reg, tint, scale=1 / 255)
    s2, c = new_surface()
    if not v.get('side'): fill_bg(c)
    text(c, v['label'].upper(), MX, MY + 110, MONO, 60, LIME, track=2)
    if v.get('note'): text(c, v['note'], MX, MY + 220, INTER, 74, WHITE)
    source_tag(c, v['src'])
    if v.get('side'):
        bd, m = rot_panel(v, W, H, f, n, lambda k, pw, ph, fl, ln: backdrop(k, fl, ln))
        out = bd.copy(); blend(out, to_np(s2))
        side_caption(out, v, full=True, m=m)
    else:
        out = bgr(to_np(s2))
    px = (W - cw) // 2; py = MY + 290 + (H - 2 * MY - 380 - ch) // 2
    e = 1 if cont else ease_in(f, 8); dy = int(24 * (1 - e))
    cv2.rectangle(out, (px - 10, py - 10 + dy), (px + cw + 10, py + ch + 10 + dy), (0x2a, 0x26, 0x22), -1)
    reg = out[py + dy:py + dy + ch, px:px + cw]
    out[py + dy:py + dy + ch, px:px + cw] = cv2.addWeighted(crop, e, reg, 1 - e, 0)
    return out

DRAW = dict(card=draw_card, num=draw_num, times=draw_times, camp=draw_camp, tl=draw_tl, para=draw_para,
            doc=draw_doc, ledger=draw_ledger, head=draw_head, vs=draw_vs, roles=draw_roles)

# ----------------------------------------------------------------------------- photo panels (split screen / backdrops)
ENL_MAX = 2.0          # case photos that only exist small may be enlarged up to 2x (logged in out/enlarged.json)
ENLARGED = {}
_ph = {}
def load_photo(key):
    if key not in _ph:
        im = cv2.imread(f'{ROOT}/.cache/work/{key}.jpg', cv2.IMREAD_COLOR)
        if im is None:
            import glob as _g
            im = cv2.imread(sorted(_g.glob(f'{ROOT}/.cache/work/*.jpg'))[0], cv2.IMREAD_COLOR)
        _ph[key] = im
    return _ph[key]

_wash = {}
def wash_of(key, pw, ph):
    k = (key, pw, ph)
    if k not in _wash:
        im = load_photo(key); h, w = im.shape[:2]; sc = max(pw / w, ph / h)
        small = cv2.resize(im, (max(8, int(w * sc / 8)), max(8, int(h * sc / 8))), interpolation=cv2.INTER_AREA)
        small = cv2.GaussianBlur(small, (0, 0), 6)
        big = cv2.resize(small, (int(w * sc) + 2, int(h * sc) + 2), interpolation=cv2.INTER_LINEAR)
        y0 = (big.shape[0] - ph) // 2; x0 = (big.shape[1] - pw) // 2
        bg = np.full((ph, pw, 3), (0x16, 0x14, 0x10), np.uint8)
        _wash[k] = cv2.addWeighted(bg, 0.62, big[y0:y0 + ph, x0:x0 + pw], 0.38, 0)
    return _wash[k]

def panel(key, pw, ph, f, n):
    """Photo filling a pw×ph panel. Large originals: cover crop with a slow 4 % push-in.
    Small originals: fitted (≤2x) on a blurred wash of themselves, still."""
    im = load_photo(key); h, w = im.shape[:2]
    sc = max(pw / w, ph / h)
    if sc * 1.04 <= 1.0:
        p = smooth(f / max(1, n - 1)); z = sc * (1 + 0.04 * p)
        ww, hh = pw / z, ph / z
        x0 = clamp(w / 2 - ww / 2, 0, w - ww); y0 = clamp(h * .45 - hh / 2, 0, h - hh)
        M = np.float32([[z, 0, -x0 * z], [0, z, -y0 * z]])
        return cv2.warpAffine(im, M, (pw, ph), flags=cv2.INTER_AREA if z < .5 else cv2.INTER_LINEAR)
    fs = min(pw * .92 / w, ph * .86 / h, ENL_MAX)
    if fs > 1.0: ENLARGED[key] = round(fs, 2)
    out = wash_of(key, pw, ph).copy()
    fw, fh = int(w * fs), int(h * fs)
    fg = cv2.resize(im, (fw, fh), interpolation=cv2.INTER_AREA if fs < 1 else cv2.INTER_LANCZOS4)
    x0 = (pw - fw) // 2; y0 = (ph - fh) // 2 - int(ph * .03)
    out[y0:y0 + fh, x0:x0 + fw] = fg
    return out

_bd = {}
def backdrop(key, f, n):
    if key not in _bd:
        im = load_photo(key); h, w = im.shape[:2]; sc = max(W / w, H / h)
        big = cv2.resize(im, (int(w * sc) + 2, int(h * sc) + 2), interpolation=cv2.INTER_AREA if sc < 1 else cv2.INTER_LINEAR)
        y0 = (big.shape[0] - H) // 2; x0 = (big.shape[1] - W) // 2; big = big[y0:y0 + H, x0:x0 + W]
        small = cv2.GaussianBlur(cv2.resize(big, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 3)
        big = cv2.resize(small, (W, H), interpolation=cv2.INTER_LINEAR)
        bg = np.full((H, W, 3), (0x16, 0x14, 0x10), np.uint8)
        _bd[key] = cv2.addWeighted(bg, 0.55, big, 0.45, 0)
    return _bd[key]

_cap = {}
def side_caption(out, v, full=False, x0=0, pw=W, m=None):
    m = m or dict(key=v.get('side'), caption=v.get('side_caption'), credit=v.get('side_credit'))
    key = (m['key'], full, x0, pw)
    if key not in _cap:
        s, c = new_surface()
        y = H - MY + 10 if not full else MY + 200
        xr = (x0 + pw - 70) if not full else W - MX
        cap = m.get('caption') or ''
        if cap:
            g = cairo.LinearGradient(0, H - 420, 0, H); g.add_color_stop_rgba(0, *BG, 0); g.add_color_stop_rgba(1, *BG, .85)
            if not full: c.set_source(g); c.rectangle(x0, H - 420, pw, 420); c.fill()
            text(c, cap, xr, y - 70, INTER, 50 if not full else 44, WHITE, align='r')
        text(c, (m.get('credit') or '').upper(), xr, y, MONO, 34, GREY if full else WHITE, a=.85, align='r', track=1)
        _cap[key] = to_np(s)
    blend(out, _cap[key], rows=(0, 420) if full else (H - 520, H))

SPLIT_X = 2035
XF = 6   # crossfade frames between rotated photos
def rot_at(v, f):
    R = v.get('rot') or [dict(key=v.get('side'), caption=v.get('side_caption'), credit=v.get('side_credit'))]
    L = v.get('rot_len') or 10 ** 9
    j = min(f // L, len(R) - 1); return R, L, j, f - j * L
def rot_panel(v, pw, ph, f, n, fn):
    R, L, j, fl = rot_at(v, f)
    ln = L if j < len(R) - 1 else n - j * L
    img = fn(R[j]['key'], pw, ph, fl, ln)
    if j > 0 and fl < XF:
        prev = fn(R[j - 1]['key'], pw, ph, L - 1, L)
        img = cv2.addWeighted(img, (fl + 1) / (XF + 1), prev, 1 - (fl + 1) / (XF + 1), 0)
    return img, R[j]
_left = {}
def split_frame(v, G, f, n, static):
    """Graphic on the left (scaled), real photo on the right."""
    sc = SPLIT_X / W; gh = int(H * sc)
    key = id(v)
    if static and key in _left: left = _left[key]
    else:
        left = cv2.resize(G, (SPLIT_X, gh), interpolation=cv2.INTER_AREA)
        if static: _left[key] = left
    out = np.full((H, W, 3), (0x16, 0x14, 0x10), np.uint8)
    y0 = (H - gh) // 2; out[y0:y0 + gh, :SPLIT_X] = left
    pw = W - SPLIT_X
    img, m = rot_panel(v, pw, H, f, n, panel)
    out[:, SPLIT_X:] = img
    side_caption(out, v, x0=SPLIT_X, pw=pw, m=m)
    return out


# ----------------------------------------------------------------------------- full-screen photo under graphics
_ub = {}
def under(key, pw, ph, f, n):
    """Full-bleed photo with a slow push-in, darkened so the graphic on top stays legible."""
    if key not in _ub:
        im = load_photo(key); h, w = im.shape[:2]; sc = max(W * 1.06 / w, H * 1.06 / h)
        big = cv2.resize(im, (int(w * sc) + 2, int(h * sc) + 2), interpolation=cv2.INTER_AREA if sc < 1 else cv2.INTER_CUBIC)
        if sc > 1.6: big = cv2.GaussianBlur(big, (0, 0), min(6.0, sc))   # soften enlarged pixels
        y0 = (big.shape[0] - int(H * 1.06)) // 2; x0 = (big.shape[1] - int(W * 1.06)) // 2
        big = big[y0:y0 + int(H * 1.06), x0:x0 + int(W * 1.06)]
        _ub[key] = cv2.convertScaleAbs(big, alpha=0.40)
    base = _ub[key]; bh, bw = base.shape[:2]
    p = smooth(f / max(1, n - 1)); z = 1 + 0.05 * p
    k = W / (bw / z) * (1 / 1.0); ww, hh = bw / z, bh / z
    x0 = (bw - ww) / 2; y0 = (bh - hh) / 2
    M = np.float32([[W / ww, 0, -x0 * W / ww], [0, H / hh, -y0 * H / hh]])
    return cv2.warpAffine(base, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

_vig = None
def vignette():
    global _vig
    if _vig is None:
        s, c = new_surface()
        g = cairo.LinearGradient(0, 0, W, 0); g.add_color_stop_rgba(0, *BG, .70); g.add_color_stop_rgba(.55, *BG, .25); g.add_color_stop_rgba(1, *BG, .10)
        c.set_source(g); c.paint()
        _vig = to_np(s)
    return _vig

_ovc = {}
def over_frame(v, f, n, draw):
    """Graphic drawn straight onto a moving, darkened full-screen photo (the default look)."""
    img, m = rot_panel(v, W, H, f, n, under)
    blend(img, vignette())
    key = id(v)
    if key in _ovc and f >= ANIM_FRAMES and v['t'] not in ('msg', 'dots'): ov = _ovc[key]
    else:
        TRANSP[0] = True; s, c = new_surface(); draw(c); TRANSP[0] = False; ov = to_np(s)
        if f >= ANIM_FRAMES - 1: _ovc[key] = ov
    blend(img, ov)
    side_caption(img, v, full=True, m=m)
    return img

# ----------------------------------------------------------------------------- video clips
_clips = {}
def clip_frame_raw(key, f):
    """Clips are pre-converted to 24 fps 1920x1080 by fetch.py; play forward, then back (ping-pong) if the scene is longer."""
    if key not in _clips:
        cap = cv2.VideoCapture(f'{ROOT}/.cache/work/{key}.mp4'); fr = []
        while True:
            ok, im = cap.read()
            if not ok: break
            fr.append(im)
        _clips[key] = fr or [load_photo(key)]
    fr = _clips[key]; L = len(fr)
    if L == 1: return fr[0]
    k = f % (2 * L - 2); return fr[k if k < L else 2 * L - 2 - k]

def clip_frame(v, f, n):
    im = clip_frame_raw(v['key'], f)
    h, w = im.shape[:2]
    if h >= 700:   # good source: full screen
        sc = max(W / w, H / h)
        out = cv2.resize(im, (int(w * sc) + 1, int(h * sc) + 1), interpolation=cv2.INTER_CUBIC)
        y0 = (out.shape[0] - H) // 2; x0 = (out.shape[1] - W) // 2; out = np.ascontiguousarray(out[y0:y0 + H, x0:x0 + W])
    else:          # low-res archive source: framed like a TV inset over a blurred fill of itself, never stretched past 3x
        small = cv2.GaussianBlur(cv2.resize(im, (W // 8, H // 8), interpolation=cv2.INTER_AREA), (0, 0), 4)
        out = cv2.convertScaleAbs(cv2.resize(small, (W, H), interpolation=cv2.INTER_LINEAR), alpha=.45)
        sc = min(3.0, (H * .72) / h, (W * .8) / w); fw, fh = int(w * sc), int(h * sc)
        fg = cv2.resize(im, (fw, fh), interpolation=cv2.INTER_CUBIC)
        x0 = (W - fw) // 2; y0 = int(H * .44 - fh / 2)
        cv2.rectangle(out, (x0 - 10, y0 - 10), (x0 + fw + 10, y0 + fh + 10), (0x55, 0xFF, 0xC4), -1)
        out[y0:y0 + fh, x0:x0 + fw] = fg
    ovk = ('clip', id(v))
    if ovk not in _ovc:
        s, c = new_surface()
        g = cairo.LinearGradient(0, H * .62, 0, H); g.add_color_stop_rgba(0, *BG, 0); g.add_color_stop_rgba(1, *BG, .85)
        c.set_source(g); c.rectangle(0, H * .62, W, H * .38); c.fill()
        g = cairo.LinearGradient(0, 0, 0, 260); g.add_color_stop_rgba(0, *BG, .6); g.add_color_stop_rgba(1, *BG, 0)
        c.set_source(g); c.rectangle(0, 0, W, 260); c.fill()
        # red "archive footage" bug, caption and credit
        c.set_source_rgba(*RED, 1); c.arc(MX + 20, MY + 22, 16, 0, 2 * math.pi); c.fill()
        text(c, 'ARCHIVE FOOTAGE', MX + 60, MY + 40, MONO, 48, WHITE, track=2)
        if v.get('credit'): text(c, v['credit'].upper(), W - MX, MY + 40, MONO, 40, WHITE, a=.85, align='r', track=1)
        y = H - MY - 40
        if v.get('tag'): text(c, v['tag'], MX, y, INTER, 84, WHITE); y -= 140
        if v.get('over'): text(c, v['over'], MX - 8, y, BARLOW, 260, LIME if v['over'][:1] in '$0123456789' else WHITE, bold=True)
        _ovc[ovk] = to_np(s)
    blend(out, _ovc[ovk], o=1 if f >= 8 else ease_in(f, 8))
    return out

# ----------------------------------------------------------------------------- transitions
TF = dict(xfade=6, whip=9, zoom=8, flash=7, glitch=6, wipe=10, slide=9)
def _scale(img, z, cx=.5, cy=.5):
    M = np.float32([[z, 0, (1 - z) * W * cx], [0, z, (1 - z) * H * cy]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

def _hblur(img, k):
    if k < 3: return img
    sm = cv2.resize(img, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    sm = cv2.blur(sm, (max(3, k // 4) | 1, 1))
    return cv2.resize(sm, (W, H), interpolation=cv2.INTER_LINEAR)

def transition(kind, prev, cur, f):
    n = TF[kind]; t = (f + 1) / (n + 1); e = smooth(t)
    if kind == 'xfade': return cv2.addWeighted(cur, e, prev, 1 - e, 0)
    if kind == 'zoom':      # punch through: old frame rushes at the camera, new frame settles back
        a = _scale(prev, 1 + .35 * e); b = _scale(cur, 1.15 - .15 * e)
        return cv2.addWeighted(b, e, a, 1 - e, 0)
    if kind in ('whip', 'slide'):   # fast horizontal pan with motion blur
        off = int(W * e); out = np.empty_like(cur)
        out[:, :W - off] = prev[:, off:]; out[:, W - off:] = cur[:, :off]
        if kind == 'whip': out = _hblur(out, int(260 * math.sin(math.pi * t)))
        return out
    if kind == 'flash':
        k = math.sin(math.pi * t); base = prev if t < .5 else cur
        flash = np.full_like(cur, (200, 255, 225))
        return cv2.addWeighted(base, 1 - .85 * k, flash, .85 * k, 0)
    if kind == 'glitch':
        base = cur.copy() if t > .35 else prev.copy(); rng = np.random.default_rng(f * 7 + 3)
        for _ in range(9):
            y0 = int(rng.integers(0, H - 120)); hh = int(rng.integers(40, 220)); dx = int(rng.integers(-260, 260))
            src = prev if rng.random() < .4 else cur
            base[y0:y0 + hh] = np.roll(src[y0:y0 + hh], dx, axis=1)
        b, g, r = cv2.split(base); sh = int(40 * math.sin(math.pi * t))
        return cv2.merge([np.roll(b, -sh, axis=1), g, np.roll(r, sh, axis=1)])
    if kind == 'wipe':      # a lime bar sweeps across and reveals the new scene
        x = int((W + 300) * e) - 150; out = prev.copy()
        if x > 0: out[:, :min(W, x)] = cur[:, :min(W, x)]
        x0, x1 = max(0, x - 40), min(W, x + 40)
        if x1 > x0: out[:, x0:x1] = (0x55, 0xFF, 0xC4)
        return out
    return cur

def pick_transition(i, sc, prev):
    v, pv = sc['v'], prev['v']
    if v['t'] == 'card' and (v.get('kicker') or '').startswith('PART'): return ('glitch', 'flash')[i % 2]
    if v['t'] == 'clip' or pv['t'] == 'clip': return ('flash', 'zoom')[i % 2]
    if v['t'] == 'photo' and pv['t'] == 'photo': return ('zoom', 'whip', 'xfade', 'slide')[i % 4]
    if v['t'] == 'photo': return ('zoom', 'whip')[i % 2]
    return ('wipe', 'whip', 'zoom', 'xfade')[i % 4]

# ----------------------------------------------------------------------------- scene rendering
def ffmpeg_writer(path):
    return subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}',
                             '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19',
                             '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-level', '5.1', '-g', '48', '-threads', '2',
                             '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', path], stdin=subprocess.PIPE)

ANIM_FRAMES = 40       # graphic scenes are fully static after this many frames (except msg / dots)

def frame_at(sc, f, prev_v):
    v = sc['v']; n = sc['frames']
    if v['t'] == 'photo' and v.get('rot') and f >= v['rot_len']:
        R, L, j, fl = rot_at(v, f)
        m = R[j]; ln = L if j < len(R) - 1 else n - j * L
        vj = dict(v, img=m['key'], tag=m.get('tag') or 'Philadelphia', credit=m.get('credit'), over=None, sub=None, small=None, mv=('in', 'pl', 'out', 'pr')[j % 4], fx=.5, fy=.45)
        img = photo_frame(vj, fl, ln)
        kind = ('zoom', 'xfade', 'whip', 'xfade')[j % 4]
        if fl < TF[kind]:
            pk = R[j - 1]['key']
            vp = dict(vj, img=pk) if j > 1 else v
            prev = photo_frame(vp, (L - 1) if j > 1 else L - 1, L)
            img = transition(kind, prev, img, fl)
        ovk = '_ov%d' % j
        if ovk not in sc: sc[ovk] = photo_overlay(vj)
        blend(img, sc[ovk])
        return img
    if v['t'] == 'photo':
        L = v.get('rot_len') or n
        img = photo_frame(v, f, min(n, L))
        ov = sc.setdefault('_ov', photo_overlay(v))
        e = 1 if f >= 8 else ease_in(f, 8)
        blend(img, ov, o=e)
        return img
    if v['t'] == 'clip': return clip_frame(v, f, n)
    cont = bool(prev_v and prev_v.get('t') == v['t'] and same_key(prev_v, v))
    if v.get('side') and v.get('lay', 'over') == 'over' and v['t'] != 'page':
        def _draw(c):
            if v['t'] == 'msg': draw_msg(c, v, f, cont, n)
            elif v['t'] == 'dots': draw_dots(c, v, f, cont, n)
            else: DRAW[v['t']](c, v, f, cont)
        return over_frame(v, f, n, _draw)
    if v['t'] == 'page': return page_frame(v, f, n, cont and prev_v.get('fbox') == v.get('fbox') and prev_v.get('fhl') == v.get('fhl'))
    s, c = new_surface()
    PLAIN[0] = bool(v.get('side'))
    static = v['t'] not in ('msg', 'dots') and f >= ANIM_FRAMES and id(v) in _left
    if not static:
        if v['t'] == 'msg': draw_msg(c, v, f, cont, n)
        elif v['t'] == 'dots': draw_dots(c, v, f, cont, n)
        else: DRAW[v['t']](c, v, f, cont)
    if v.get('side'):
        G = None if static else bgr(to_np(s))
        return split_frame(v, G, f, n, static=(v['t'] not in ('msg', 'dots') and f >= ANIM_FRAMES - 1))
    return bgr(to_np(s))

def same_key(a, b):
    if a['t'] == 'page': return a.get('asset') == b.get('asset') and a.get('page') == b.get('page') and a.get('fbox') == b.get('fbox')
    for k in ('title', 'kicker', 'date', 'headline', 'src', 'head'):
        if k in a and k in b and a.get(k) == b.get(k) and a.get(k): return True
    if a['t'] in ('times', 'camp', 'roles', 'dots'): return True
    return False

def static_after(v):
    if v['t'] in ('photo', 'clip') or v.get('side'): return None
    if v['t'] in ('msg', 'dots'): return None
    return ANIM_FRAMES

def render_scene(i, scenes):
    sc = scenes[i]; prev_v = scenes[i - 1]['v'] if i > 0 else None
    out = f'{ROOT}/out/scenes/{i:03d}.mp4'; tmp = out[:-4] + '.part.mp4'
    os.makedirs(os.path.dirname(out), exist_ok=True)
    p = ffmpeg_writer(tmp); n = sc['frames']; sa = static_after(sc['v']); last = None
    kind = pick_transition(i, sc, scenes[i - 1]) if i > 0 else None
    prevF = frame_at(scenes[i - 1], scenes[i - 1]['frames'] - 1, scenes[i - 2]['v'] if i > 1 else None) if kind else None
    for f in range(n):
        if sa is not None and f >= sa and last is not None:
            p.stdin.write(last); continue
        fr = frame_at(sc, f, prev_v)
        if kind and f < TF[kind]: fr = transition(kind, prevF, fr, f)
        if sc.get('final_fade') and f >= n - sc['final_fade']:
            k = (n - 1 - f) / sc['final_fade']; fr = cv2.convertScaleAbs(fr, alpha=k)
        last = fr.tobytes(); p.stdin.write(last)
    p.stdin.close(); rc = p.wait()
    if ENLARGED:
        os.makedirs(f'{ROOT}/out/enlarged', exist_ok=True); json.dump(ENLARGED, open(f'{ROOT}/out/enlarged/{i:03d}.json', 'w'))
    if rc == 0: os.replace(tmp, out)
    return rc

def load_scenes():
    return json.load(open(f'{ROOT}/build/scenes.json'))

if __name__ == '__main__':
    scenes = load_scenes()
    if sys.argv[1] == '--still':
        i, f = int(sys.argv[2]), int(sys.argv[3]); prev = scenes[i - 1]['v'] if i else None
        fr = frame_at(scenes[i], f, prev)
        kind = pick_transition(i, scenes[i], scenes[i - 1]) if i > 0 else None
        if kind and f < TF[kind]: fr = transition(kind, frame_at(scenes[i - 1], scenes[i - 1]['frames'] - 1, scenes[i - 2]['v'] if i > 1 else None), fr, f); os.makedirs(f'{ROOT}/out/stills', exist_ok=True)
        cv2.imwrite(f'{ROOT}/out/stills/s{i:03d}_f{f}.png', fr); print('ok')
    else:
        for a in sys.argv[1:]:
            rc = render_scene(int(a), scenes); print(a, 'rc', rc, flush=True)
