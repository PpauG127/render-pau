# -*- coding: utf-8 -*-
# Motor de vídeos largos "countryballs": escenas con fondos de Flow, bolas animadas, bocadillos, HUD, cámara.
import sys, os, json, math, random, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
GU = os.environ.get('GUION', 'guion_a51'); G = __import__(GU); S, FLOOR, NOMBRES, ALUMNOS = G.S, G.FLOOR, G.NOMBRES, G.ALUMNOS
EP = getattr(G, 'EP', '')
BGD = os.environ.get('BGD', 'bg')
W, H, FPS = 1920, 1080, 30
VOZ = json.load(open(os.environ.get('VOZI', f'{D}/voz/index.json')))
R0 = 80  # radio base de las bolas
ss = lambda u: 0.0 if u <= 0 else 1.0 if u >= 1 else u * u * (3 - 2 * u)

# ======================= LÍNEA DE TIEMPO =======================
class Actor:
    def __init__(s, id, x=-300, y=FLOOR, d=1, sc=1.0):
        s.id = id; s.moves = []; s.x0 = x; s.y = y; s.d = d; s.sc = sc; s.vis = []; s.emos = [(0, 'normal')]; s.jumps = []; s.bigj = []; s.accs = [(0, None)]; s.ys = [(0, y, None, sc)]; s.water = None; s.ymv = []; s.weapons = [(0, None)]; s.swings = []; s.kos = []
    def x_at(s, t):
        x = s.x0
        for (a, b, xa, xb) in s.moves:
            if t >= b: x = xb
            elif t >= a: return xa + (xb - xa) * ((t - a) / (b - a))
        return x
    def moving(s, t):
        for (a, b, xa, xb) in s.moves:
            if a <= t < b: return (1 if xb > xa else -1), (t - a)
        return 0, 0
    def visible(s, t): return any(a <= t < b for a, b in s.vis)
    def sync(s, t):
        for (a, y, w, k) in s.ys:
            if t >= a: s.y, s.water, s.sc = y, w, k
        for (a, b, ya, yb, ka, kb) in s.ymv:
            if t >= b: s.y, s.sc = yb, kb
            elif t >= a: u = ss((t - a) / (b - a)); s.y, s.sc = ya + (yb - ya) * u, ka + (kb - ka) * u
        return s
    def acc(s, t):
        e = None
        for (a, v) in s.accs:
            if t >= a: e = v
        return e
    def emo(s, t):
        e = 'normal'
        for (a, v) in s.emos:
            if t >= a: e = v
        return e

ESTADO = []; MUSCH = []; SCENES = []; AUDIO = []; T = 0.0; RELOJ = []; PLAZAS = []; TEMB = []; FLASH = []; ALERTA = []; CONF = []; PUNCH = []; NOTIF = []
INT = getattr(G, 'INT', set())
KW, KWAIT, KT = .72, .74, .85   # aceleradores: caminatas, esperas, títulos
import glob as _g
VAR = {}
for f in []:
    n = os.path.basename(f)[:-4]; VAR.setdefault(n.rsplit('_v', 1)[0], []).append(n)
def shot_for(A, who, look, k, t, zoom, bgn):
    a = A[who].sync(t); x = a.x_at(t); y = a.y; sc_ = a.sc
    tg = A[look].sync(t) if (look in A and look != who and A[look].visible(t)) else None
    if k % 3 == 2 and not zoom: return (1.04, 960, 540, True, None)
    if tg is not None and not zoom:
        xb = tg.x_at(t); yb = tg.y; ms = max(sc_, tg.sc)
        wdt = abs(x - xb) + 620 * ms + 420; z = min(1.4, max(1.05, 1920 / wdt))
        return (z, (x + xb) / 2, (y + yb) / 2 - 90 * ms, True, None)
    z = min(1.4, max(1.15, 1.25 / max(.2, sc_) ** .45)) * (1.1 if zoom else 1.0)
    return (min(1.5, z), x, y - 90 * sc_, True, None)

def _kf_at(kf, t):
    if t <= kf[0][0]: return kf[0][1:4]
    for (a, xa, ya, sa), (b, xb, yb, sb) in zip(kf, kf[1:]):
        if a <= t < b:
            u = ss((t - a) / max(1e-3, b - a)); return (xa + (xb - xa) * u, ya + (yb - ya) * u, sa + (sb - sa) * u)
    return kf[-1][1:4]
def _fixk(id, k): return k if k < .35 else (max(k, .5) if not str(id).startswith('zz') else max(k, .45))
def _fixxy(x, y, k):
    R = 80 * k; x = min(max(x, 150 + R), 1770 - R); y = min(y, 965 - R); return x, y
def _layout(cast):
    P_ = {}
    for id, cv in cast.items():
        cv = list(cv); k = _fixk(id, cv[3]); x, y = _fixxy(cv[0], cv[1], k); cv[0], cv[1], cv[3] = x, y, k; P_[id] = cv
    ids = list(P_)
    for it in range(60):
        mov = False
        for i in range(len(ids)):
            for j in range(i + 1, len(ids)):
                a, b = P_[ids[i]], P_[ids[j]]; ra, rb = 80 * a[3], 80 * b[3]
                if abs(a[1] - b[1]) > (ra + rb) * .55: continue
                dx = b[0] - a[0]; need = (ra + rb) * 1.08
                if abs(dx) < need:
                    p = (need - abs(dx)) / 2 + 1; sg = 1 if dx >= 0 else -1
                    a[0] -= sg * p; b[0] += sg * p; mov = True
        for id in ids:
            c = P_[id]; c[0], c[1] = _fixxy(c[0], c[1], c[3])
        if not mov: break
    return {id: tuple(v) for id, v in P_.items()}
ESCALA = {1: 1.28, 2: 1.28, 3: 1.22, 4: 1.16, 5: 1.1, 6: 1.05, 7: .97}
def _escala(sc):
    if 'escala' in sc: return sc['escala']
    ids = set(c for c in sc['cast'] if not str(c).startswith('zz'))
    ids |= set(b[1] for b in sc['beats'] if b[0] in ('go', 'emerge', 'enter') and not str(b[1]).startswith('zz') and b[1] not in ('voz', 'jefe'))
    return ESCALA.get(len(ids), .94) if ids else 1.0
for _sc in S:
    m_ = _escala(_sc); _sc['_m'] = m_
    if m_ != 1.0:
        _sc['cast'] = {k: (v[0], v[1], v[2], v[3] * m_) + tuple(v[4:]) for k, v in _sc['cast'].items()}
        nb = []
        for b in _sc['beats']:
            if b[0] == 'go': b = b[:4] + (b[4] * m_,) + b[5:]
            elif b[0] == 'emerge': b = b[:4] + (b[4] * m_,) + b[5:7] + (b[7] * m_,) + b[8:]
            elif b[0] == 'enter' and len(b) > 6: b = b[:6] + (b[6] * m_,) + b[7:]
            nb.append(b)
        _sc['beats'] = nb
for _sc in S:
    _sc['cast'] = _layout(_sc['cast'])
    nb = []
    for b in _sc['beats']:
        if b[0] == 'go':
            k_ = _fixk(b[1], b[4]); x_, y_ = _fixxy(b[2], b[3], k_); b = (b[0], b[1], x_, y_, k_, b[5])
        elif b[0] == 'emerge':
            k_ = _fixk(b[1], b[7]); x_, y_ = _fixxy(b[5], b[6], k_); b = (b[0], b[1], b[2], b[3], b[4], x_, y_, k_, b[8])
        elif b[0] == 'enter' and len(b) > 6:
            k_ = _fixk(b[1], b[6]); x_, y_ = _fixxy(b[3], b[5], k_); b = (b[0], b[1], b[2], x_, b[4], y_, k_) + tuple(b[7:])
        elif b[0] == 'enter':
            x_, _ = _fixxy(b[3], 0, .8); b = (b[0], b[1], b[2], x_) + tuple(b[4:])
        nb.append(b)
    _sc['beats'] = nb

def _libre(pos, who, x, y, k):
    R = 80 * k
    def choca(xx):
        for o, (ox, oy, ok) in pos.items():
            if o == who: continue
            ro = 80 * ok
            if abs(oy - y) < (R + ro) * .55 and abs(ox - xx) < (R + ro) * 1.05: return True
        return False
    if not choca(x): return x
    for d in range(40, 1400, 40):
        for xx in (x + d, x - d):
            if 150 + R <= xx <= 1770 - R and not choca(xx): return xx
    return x
for _sc in S:
    pos = {id: (cv[0], cv[1], cv[3]) for id, cv in _sc['cast'].items()}; nb = []
    for b in _sc['beats']:
        if b[0] == 'enter' and len(b) > 6:
            x_ = _libre(pos, b[1], b[3], b[5], b[6]); b = (b[0], b[1], b[2], x_) + tuple(b[4:]); pos[b[1]] = (x_, b[5], b[6])
        elif b[0] == 'emerge':
            x_ = _libre(pos, b[1], b[5], b[6], b[7]); b = b[:5] + (x_,) + b[6:]; pos[b[1]] = (x_, b[6], b[7])
        elif b[0] == 'go':
            x_ = b[2]
            if not str(b[1]).startswith('zz') and not _sc.get('nolibre'):
                p2 = {o: v for o, v in pos.items() if not str(o).startswith('zz')}
                x_ = _libre(p2, b[1], b[2], b[3], b[4])
            b = (b[0], b[1], x_) + tuple(b[3:]); pos[b[1]] = (x_, b[3], b[4])
        elif b[0] in ('exit',) or (b[0] == 'ko' and str(b[1]).startswith('zz')):
            pos.pop(b[1], None)
        nb.append(b)
    _sc['beats'] = nb
for si, sc in enumerate(S):
    t = T; A = {}
    MUSCH.append((T, sc.get('music', 'lofi')))
    for id, cv in sc['cast'].items():
        x, y, d, k = cv[:4]
        A[id] = Actor(id, x, y, d, k); A[id].vis.append([t, 1e9])
        if len(cast_ := sc['cast'][id]) > 4: A[id].ys = [(0, y, cast_[4], k)]
    vels = [(t, sc.get('vel', 0), .01)]
    props = {}; beams = []; lasers = []; booms = []; focos = []
    for (pn, spn, px, py, ps, ly) in sc.get('props', []): props[pn] = dict(spr=spn, layer=ly, kf=[(t, px, py, ps)], on=t, off=1e9, flip=False)
    lines = []; fxs = []; cams = [(t, 1.0, 960, 540, True)]; huds = []; titles = []; darks = []; cards = []; votos = []; inserts = []; relojes = []
    if sc.get('reloj') is not None: RELOJ.append((t, sc['reloj']))
    def act(id):
        if id not in A: A[id] = Actor(id)
        return A[id]
    prev = None; nsay = 0; static = sc.get('confe', False) or sc.get('static', False) or (sc['bg'] == 'ext_tunel' and not sc.get('cast'))
    for bi_, b in enumerate(sc['beats']):
        k = b[0]
        if k == 'say':
            _, who, txt, emo, op = b; f, dur = VOZ[who + '|' + txt]
            if False and op.get('ov') and prev in ('say', 'wait', 'emo', 'sfx') and lines and t - (lines[-1]['t'] + lines[-1]['d']) < .5:
                L = lines[-1]; t = max(L['t'] + .35, L['t'] + L['d'] - op['ov'])
            if txt in INT and prev == 'say' and lines:
                L = lines[-1]; nt = max(L['t'] + .7, L['t'] + L['d'] - .45)
                t = nt; L['d'] = t - L['t'] + .05; AUDIO[L['ai']] = ('voz', L['t'], L['f'], L['d'] + .1)
            if who not in ('narr', 'voz') and who not in getattr(G, 'OFF', ()):
                a = act(who); a.emos.append((t, emo))
                if not static:
                    lc = cams[-1]; ex = lc[5] if len(lc) > 5 else None
                    aw = A[who].sync(t); xw = aw.x_at(t); hw_ = 960 / lc[1]; hh_ = 540 / lc[1]
                    inside = (lc[2] - hw_ + 60 < xw < lc[2] + hw_ - 60) and (lc[3] - hh_ + 120 < aw.y < lc[3] + hh_ + 40)
                    hold = bool((not op.get('zoom')) and lines and inside and t - lc[0] < 6)
                    if not hold: cams.append((t,) + shot_for(A, who, op.get('look'), nsay, t, op.get('zoom'), sc['bg'])); nsay += 1
            elif not static: cams.append((t, 1.04, 960, 540, True))
            if False:
                lk = op.get('look'); tm = t + dur * .5
                vs = VAR.get(sc['bg'], [])
                if lk in A and lk != who and A[lk].visible(tm) and vs and A[lk].sync(tm).water is None and A[who].sync(tm).water is None:
                    sd = 1 if A[who].x_at(tm) > A[lk].x_at(tm) else -1
                    cams.append((tm, 1.04, 960, 540, True, dict(bg=vs[0], kind='close', ids=[lk], d=sd)))
                cams.sort(key=lambda c: c[0])
            AUDIO.append(('sfx', t - .02, 'bocadillo'))
            lines.append(dict(t=t, d=dur, who=who, txt=txt, look=op.get('look'), f=f, ai=len(AUDIO), emo=emo))
            AUDIO.append(('voz', t, f, dur + 1))
            t += dur + .2
        elif k == 'confe':
            _, who, txt, emo = b; f, dur = VOZ[who + '|' + txt]
            t0 = t + .05; inserts.append(dict(t=t0, d=dur + .35, who=who, txt=txt, emo=emo))
            AUDIO.append(('voz', t0 + .15, f, dur + 1)); AUDIO.append(('sfx', t0, 'swish'))
            t = t0 + dur + .45
        elif k in ('walk', 'walkw'):
            _, who, x, dur = b; dur *= KW; a = act(who); xa = a.x_at(t); a.moves.append((t, t + dur, xa, x))
            if k == 'walkw': t += dur
        elif k == 'mus': MUSCH.append((t, b[1]))
        elif k == 'go':
            _, who, x, y, kk, dur = b; dur *= KW; a = act(who); a.sync(t); xa = a.x_at(t)
            a.moves.append((t, t + dur, xa, x)); a.moves.sort(); a.ymv.append((t, t + dur, a.y, y, a.sc, kk))
            for j in range(int(dur / .35)): AUDIO.append(('sfx', t + j * .35, 'paso'))
        elif k == 'emerge':
            _, who, x0, y0, k0, x, y, kk, dur = b; dur *= KW; a = act(who)
            a.vis.append([t, 1e9]); a.ys = [(0, y0, None, k0)]; a.x0 = x0
            a.moves.append((t, t + dur, x0, x)); a.moves.sort(); a.ymv.append((t, t + dur, y0, y, k0, kk))
            if not str(who).startswith('zz'):
                for j in range(int(dur / .35)): AUDIO.append(('sfx', t + j * .35, 'paso'))
            if not static and t > T + .01: cams.append((t, 1.04, 960, 540, True))
        elif k == 'enter':
            if len(b) > 5: act(b[1]).ys = [(0, b[5], None, b[6])]
            _, who, side, x, dur = b[:5]; dur *= KW; a = act(who); xs = -160 if side == 'L' else x if side == 'B' else W + 160
            if side == 'B': AUDIO.append(('sfx', t, 'pop'))
            a.vis.append([t, 1e9]); a.moves.append((t, t + dur, xs, x)); a.moves.sort()
            if a.x0 == -300: a.x0 = xs
            if not static and t > T + .01: cams.append((t, 1.04, 960, 540, True))
        elif k == 'exit':
            _, who, side, dur = b; dur *= KW; a = act(who); xa = a.x_at(t); xe = -180 if side == 'L' else W + 180
            a.moves.append((t, t + dur, xa, xe)); a.vis[-1][1] = t + dur
            if not static and dur > .05 and prev != 'exit': cams.append((t, 1.04, 960, 540, True))
        elif k == 'emo':
            _, who, e = b
            for a in (A.values() if who == 'all' else [act(who)]): a.emos.append((t, e))
            if who == 'all' and not static: cams.append((t, 1.04, 960, 540, True))
        elif k == 'salto':
            _, who, x, dur = b; a = act(who); a.sync(t); xa = a.x_at(t)
            a.moves.append((t, t + dur, xa, x)); a.moves.sort(); a.bigj.append((t, dur)); AUDIO.append(('sfx', t, 'swish'))
        elif k == 'jump':
            act(b[1]).jumps.append(t); AUDIO.append(('sfx', t, 'salto'))
        elif k == 'fx':
            _, txt, x, y, sfx = b; fxs.append(dict(t=t, txt=txt, x=x, y=y)); AUDIO.append(('sfx', t, sfx))
            if sfx in ('crash', 'golpe', 'boom'): TEMB.append((t, .35)); FLASH.append(t); PUNCH.append((t, .45))
            else: PUNCH.append((t, .3))
        elif k == 'prop':
            # ('prop', nombre, sprite, x, y, escala, dur, capa)  -> aparece o se mueve hasta (x,y,escala) en dur
            _, pn, spn, px, py, ps, pdur = b[:7]; ly = b[7] if len(b) > 7 else 'back'
            if pn not in props or props[pn]['off'] < t: props[pn] = dict(spr=spn, layer=ly, kf=[(t, px, py, ps)], on=t, off=1e9, flip=False)
            else:
                pr = props[pn]; lk = pr['kf'][-1]; pr['kf'] += [(max(t, lk[0]), ) + _kf_at(pr['kf'], t)[0:3], (t + pdur, px, py, ps)]
        elif k == 'propflip': props[b[1]]['flip'] = b[2]
        elif k == 'propoff': props[b[1]]['off'] = t
        elif k == 'rayo':
            beams.append(dict(t=t, d=b[2], prop=b[1], y1=b[3] if len(b) > 3 else 980)); AUDIO.append(('sfx', t, 'rayo_tractor'))
        elif k == 'abduce':
            _, who, pn, dur = b; a = act(who); a.sync(t)
            px, py, ps = (pn[0], pn[1], 1) if isinstance(pn, tuple) else _kf_at(props[pn]['kf'], t + dur)
            xa = a.x_at(t); a.moves.append((t, t + dur, xa, px)); a.moves.sort(); a.ymv.append((t, t + dur, a.y, py + 40, a.sc, .12)); a.vis[-1][1] = t + dur
            a.spin = (t, dur); a.emos.append((t, 'sorpresa'))
        elif k == 'laser':
            lasers.append(dict(t=t, src=b[1], dst=b[2], mode=b[3] if len(b) > 3 else 'hit')); AUDIO.append(('sfx', t, 'laser'))
            if len(b) > 3 and b[3] == 'def': AUDIO.append(('sfx', t + .14, 'espada'))
            else: AUDIO.append(('sfx', t + .14, 'impacto_laser'))
        elif k == 'boom':
            booms.append(dict(t=t, x=b[1], y=b[2], s=b[3] if len(b) > 3 else 1.0)); AUDIO.append(('sfx', t, 'explosion')); TEMB.append((t, .6)); FLASH.append(t); PUNCH.append((t, .5))
        elif k == 'foco':
            focos.append(dict(t=t, d=b[3], x0=b[1], x1=b[2], sx=b[4] if len(b) > 4 else 1500, sy=b[5] if len(b) > 5 else 120, fy=b[6] if len(b) > 6 else 930))
        elif k == 'sfx': AUDIO.append(('sfx', t, b[1]))
        elif k == 'alerta': ALERTA.append((t, b[1])); AUDIO.append(('sfx', t, 'alarma'))
        elif k == 'flash': FLASH.append(t); AUDIO.append(('sfx', t, 'boom'))
        elif k == 'punch': PUNCH.append((t, .45)); AUDIO.append(('sfx', t, 'boom'))
        elif k == 'confeti': CONF.append((t, b[1])); AUDIO.append(('sfx', t, 'aplausos')); AUDIO.append(('sfx', t, 'pop'))
        elif k == 'notif': NOTIF.append((t, b[1], b[2])); AUDIO.append(('sfx', t, 'ding'))
        elif k == 'wait': t += b[1] * KWAIT
        elif k == 'hud': huds.append((t, b[1], b[2]))
        elif k == 'cam':
            _, z, cx, cy, dur = b; c0 = cams[-1]; cams += [(t, c0[1], c0[2], c0[3], c0[4]), (t + dur, z, cx, cy, False)]
        elif k == 'title':
            _, a1, a2, dur = b; dur *= KT; titles.append(dict(t=t, d=dur, a=a1, b=a2)); AUDIO.append(('sfx', t, 'titulo')); t += dur
        elif k == 'card':
            cards.append(dict(t=t, who=b[1], a=b[2], b=b[3])); AUDIO.append(('sfx', t, 'swish'))
        elif k == 'acc': act(b[1]).accs.append((t, b[2]))
        elif k == 'arma':
            act(b[1]).weapons.append((t, b[2])); AUDIO.append(('sfx', t, 'desenvainar' if b[2] in ('katana', 'florete', 'cuchillo', 'machete') else 'swish'))
        elif k == 'golpe':
            dr_ = b[2] if len(b) > 2 else next((bb[2] for bb in sc['beats'][bi_ + 1:] if bb[0] == 'ko'), 1)
            a = act(b[1]); a.swings.append(t); a.swdir = getattr(a, 'swdir', {}); a.swdir[t] = dr_; wk = [w for (tw, w) in a.weapons if tw <= t][-1]
            AUDIO.append(('sfx', t, 'swish')); AUDIO.append(('sfx', t + .12, {'katana': 'espada', 'florete': 'espada', 'cuchillo': 'espada', 'machete': 'espada', 'pala': 'clonc', 'llave': 'clonc', 'sarten': 'clonc', 'bate': 'batazo', 'paraguas': 'punetazo'}.get(wk, 'punetazo')))
            PUNCH.append((t + .12, .3))
        elif k == 'ko':
            a = act(b[1]); a.kos.append((t, b[2])); a.vis[-1][1] = t + .9; AUDIO.append(('sfx', t + .05, 'alien_ko' if str(b[1]).startswith('zz') else 'grunido'))
        elif k == 'votos':
            votos.append((t, b[1])); AUDIO.append(('sfx', t, 'golpe'))
            if not static: cams.append((t, 1.04, 960, 540, True))
        elif k == 'dark': darks.append((t, b[1]))
        elif k == 'vel': vels.append((t, b[1], b[2] if len(b) > 2 else .01)); AUDIO.append(('sfx', t, 'frenos' if b[1] < 50 else 'paso_tren'))
        elif k == 'estado': ESTADO.append((t, b[1], b[2]))
        elif k == 'reloj': RELOJ.append((t, b[1]))
        elif k == 'plazas': PLAZAS.append((t, b[1])); AUDIO.append(('sfx', t, 'pista'))
        elif k == 'temblor': TEMB.append((t, b[1])); AUDIO.append(('sfx', t, 'thud'))
        elif k == 'tp':
            _, who, x, y, wat, kk = b; a = act(who); xa = a.x_at(t); a.moves.append((t, t + .001, xa, x)); a.moves.sort(); a.ys.append((t, y, wat, kk))
        elif k == 'agua':
            a = act(b[1]); a.ys.append((t, a.ys[-1][1], b[2], a.ys[-1][3]))
        prev = k
    end = t + .2
    if sc.get('amb'): AUDIO.append(('amb', T, end, sc['amb']))
    for a in A.values():
        for v in a.vis: v[1] = min(v[1], end)
    SCENES.append(dict(props=props, beams=beams, lasers=lasers, booms=booms, focos=focos, i=si, t0=T, t1=end, sc=sc, A=A, lines=lines, fxs=fxs, cams=sorted(cams, key=lambda c: c[0]), huds=huds, titles=titles, darks=darks, cards=cards, votos=votos, inserts=inserts, relojes=relojes, vels=vels))
    if si: AUDIO.append(('sfx', T - .05, 'whoosh'))
    T = end
DUR = T
# pasos: un toquecito suave por salto
for scn in SCENES:
    for a in scn['A'].values():
        for (ta, tb, xa, xb) in a.moves:
            n = int((tb - ta) * 3.2)
            if tb - ta > .05:
                for j in range(n): AUDIO.append(('sfx', ta + j / 3.2 + .28, 'paso'))
MUSSEG = []
for j, (a_, k_) in enumerate(MUSCH):
    b_ = MUSCH[j + 1][0] if j + 1 < len(MUSCH) else DUR
    if MUSSEG and MUSSEG[-1][2] == k_: MUSSEG[-1][1] = b_
    elif b_ > a_ + .01: MUSSEG.append([a_, b_, k_])
json.dump(dict(dur=DUR, audio=AUDIO, music=MUSSEG), open(f'{D}/timeline.json', 'w'), ensure_ascii=False)

# ======================= RECURSOS GRÁFICOS =======================
def font(n, size, w=None):
    f = ImageFont.truetype(f'{D}/fonts/{n}', size)
    if w:
        try: f.set_variation_by_axes([w, 100])
        except Exception: pass
    return f
F_BUB = font('Fredoka.ttf', 40, 560); F_HUD = font('Fredoka.ttf', 30, 650); F_HUDS = font('Fredoka.ttf', 22, 600)
F_FX = font('Bangers.ttf', 140); F_T1 = font('Bangers.ttf', 130); F_T2 = font('Fredoka.ttf', 50, 600)
BG = {}
def bg(name, light=1.0):
    key = (name, light)
    if key not in BG:
        im = cv2.imread(f'{D}/{BGD}/{name}.jpg')
        if light != 1.0: im = np.clip(im.astype(np.float32) * light + 12 * (light - 1), 0, 255).astype(np.uint8)
        BG[key] = im
    return BG[key]
FLAGCROP = dict(es=0.30)
NAVY = (16, 16, 20)
BODY = {}; FLAT = {}
def flat(id, S2):
    key = (id, S2)
    if key not in FLAT:
        f = Image.open(f'{D}/flags/{id}.png').convert('RGB'); w, h = f.size; side = min(w, h)
        cx = FLAGCROP.get(id, .5); x0 = int((w - side) * cx); FLAT[key] = f.crop((x0, (h - side) // 2, x0 + side, (h - side) // 2 + side)).resize((S2, S2), Image.LANCZOS)
    return FLAT[key]
def body(id, S2):
    key = (id, S2)
    if key in BODY: return BODY[key]
    a = np.array(flat(id, S2)).astype(np.float32)
    yy, xx = np.mgrid[0:S2, 0:S2] / S2
    r = ((xx - .5) ** 2 + (yy - .5) ** 2) ** .5 * 2
    rim = np.clip((r - .80) / .2, 0, 1) ** 2 * ((xx + yy) / 2 * .6 + .2)
    shade = 1 - .28 * rim - .10 * np.clip(yy - .55, 0, 1) * 0 
    hl = np.clip(1 - (((xx - .34) / .16) ** 2 + ((yy - .22) / .08) ** 2), 0, 1) * 28
    refl = np.exp(-((r - .80) / .05) ** 2) * np.clip((yy - .62) / .3, 0, 1) * 22
    hl = hl + refl
    a = np.clip(a * shade[..., None] + hl[..., None], 0, 255).astype(np.uint8)
    im = Image.fromarray(a).convert('RGBA')
    ss_ = 4; m = Image.new('L', (S2 * ss_, S2 * ss_), 0); ImageDraw.Draw(m).ellipse((0, 0, S2 * ss_ - 1, S2 * ss_ - 1), fill=255); im.putalpha(m.resize((S2, S2), Image.LANCZOS))
    lw = max(3, S2 // 24); ImageDraw.Draw(im).ellipse((0, 0, S2 - 1, S2 - 1), outline=NAVY + (255,), width=lw)
    BODY[key] = im; return im

def _ell(S2, x, y, ew, eh, k=3):
    im = Image.new('L', (S2 * k, S2 * k), 0); ImageDraw.Draw(im).ellipse(((x - ew) * k, (y - eh) * k, (x + ew) * k, (y + eh) * k), fill=255)
    return im.resize((S2, S2), Image.LANCZOS)
def _poly(S2, pts, k=3):
    im = Image.new('L', (S2 * k, S2 * k), 0); ImageDraw.Draw(im).polygon([(a * k, b * k) for a, b in pts], fill=255)
    return im.resize((S2, S2), Image.LANCZOS)
EYEC = {}
def draw_eyes(im, S2, emo, look, blink, sombra=False, glasses=False, id=None):
    look = round(look * 5) / 5
    key = (id, S2, emo, look, blink, glasses)
    if key in EYEC: im.alpha_composite(EYEC[key]); return
    base = im.copy(); R = S2 / 2; c = R
    ew, eh = .27 * R, .33 * R; gap = .265 * R; ey = c - .10 * R; sh = look * .12 * R
    if emo == 'sorpresa': ew, eh = ew * 1.1, eh * 1.12
    lw = max(3, int(R * .075))
    layer = Image.new('RGBA', (S2, S2), (0, 0, 0, 0))
    if emo == 'coqueto':
        d = ImageDraw.Draw(layer)
        for side in (-1, 1):
            x = c + side * .47 * R + sh * .5; y = c + .27 * R
            d.ellipse((x - .14 * R, y - .06 * R, x + .14 * R, y + .06 * R), fill=(255, 90, 120, 110))
        layer = layer.filter(ImageFilter.GaussianBlur(max(1, S2 / 120)))
    for side in (-1, 1):
        x = c + side * gap + sh; y = ey
        eye = _ell(S2, x, y, ew, eh)
        e = Image.new('RGBA', (S2, S2), (0, 0, 0, 0)); d = ImageDraw.Draw(e)
        d.ellipse((x - ew, y - eh, x + ew, y + eh), fill=(255, 255, 255, 255))
        pr = .07 * R
        if emo in ('sorpresa', 'nervioso'): pr = .05 * R
        if emo == 'zombi': pr = .035 * R
        px = x + look * .13 * R; py = y + ((.10 * R if side < 0 else -.02 * R) if emo == 'zombi' else .08 * R if emo in ('triste', 'sospecha', 'coqueto') else (-.04 * R if emo == 'feliz' else .01 * R))
        d.ellipse((px - pr, py - pr, px + pr, py + pr), fill=NAVY + (255,))
        # párpados: zona que se rellena con la propia piel de la bandera
        lid = None; line = None
        if blink:
            lid = _poly(S2, [(x - ew - 5, y - eh - 5), (x + ew + 5, y - eh - 5), (x + ew + 5, y + .1 * eh), (x - ew - 5, y + .1 * eh)]); line = [(x - ew, y + .1 * eh), (x + ew, y + .1 * eh)]
        elif emo in ('sospecha', 'coqueto', 'zombi'):
            cy = y - eh * (.02 if emo == 'sospecha' else (.22 if side < 0 else -.25) if emo == 'zombi' else (.12 if side < 0 else -.08))
            lid = _poly(S2, [(x - ew - 5, y - eh - 5), (x + ew + 5, y - eh - 5), (x + ew + 5, cy), (x - ew - 5, cy)]); line = [(x - ew, cy), (x + ew, cy)]
        elif emo in ('enfadado', 'triste'):
            inner_low = (emo == 'enfadado')
            yin = y - eh * (.30 if inner_low else .95); yout = y - eh * (.95 if inner_low else .30)
            xin, xout = (x + ew + 5, x - ew - 5) if side < 0 else (x - ew - 5, x + ew + 5)
            lid = _poly(S2, [(xout, y - eh - 5), (xin, y - eh - 5), (xin, yin + (yin - yout) * .1), (xout, yout - (yin - yout) * .1)]); line = [(xout, yout - (yin - yout) * .1), (xin, yin + (yin - yout) * .1)]
        elif emo == 'feliz':
            lid = _ell(S2, x, y, ew + lw, eh + lw)
        if lid is not None:
            lm = ImageChops.multiply(lid, eye)
            skin = base.copy(); skin.putalpha(lm); e.alpha_composite(skin)
        a_ = np.array(e); a_[..., 3] = np.minimum(a_[..., 3], np.array(eye)); e = Image.fromarray(a_)
        d = ImageDraw.Draw(e)
        if line:
            ln = Image.new('RGBA', (S2, S2), (0, 0, 0, 0)); ImageDraw.Draw(ln).line(line, fill=NAVY + (255,), width=lw)
            b_ = np.array(ln); b_[..., 3] = np.minimum(b_[..., 3], np.array(_ell(S2, x, y, ew + lw * .5, eh + lw * .5))); e.alpha_composite(Image.fromarray(b_))
        if emo == 'feliz' and not blink:
            ImageDraw.Draw(e).arc((x - ew * .8, y - eh * .55, x + ew * .8, y + eh * .75), 195, 345, fill=NAVY + (255,), width=lw + 1)
        else: ImageDraw.Draw(e).ellipse((x - ew, y - eh, x + ew, y + eh), outline=NAVY + (255,), width=lw)
        layer.alpha_composite(e)
    if glasses:
        d = ImageDraw.Draw(layer)
        for side in (-1, 1):
            x = c + side * gap + sh; y = ey
            d.rounded_rectangle((x - ew * 1.15, y - eh * .6, x + ew * 1.15, y + eh * .7), radius=int(eh * .5), fill=(18, 20, 30, 255), outline=NAVY + (255,), width=lw)
            d.line((x - ew * .7, y - eh * .25, x - ew * .15, y - eh * .25), fill=(130, 140, 170, 255), width=max(2, lw // 2))
        d.line((c - gap + sh + ew * .9, ey - eh * .35, c + gap + sh - ew * .9, ey - eh * .35), fill=(18, 20, 30, 255), width=lw + 2)
    if emo == 'nervioso':
        d = ImageDraw.Draw(layer); x = c + .66 * R; y = c - .62 * R
        d.ellipse((x - .08 * R, y, x + .08 * R, y + .19 * R), fill=(140, 210, 255, 255), outline=NAVY + (255,), width=max(2, lw // 2))
    if len(EYEC) < 3000: EYEC[key] = layer
    im.alpha_composite(layer)
time_now = 0.0

BUBC = {}
F_BUBU = font('Fredoka.ttf', 38, 700)
def wrap(txt, f, maxw):
    words = txt.split(); lines = []; cur = ''
    for w in words:
        tr = (cur + ' ' + w).strip()
        if f.getlength(tr) > maxw and cur: lines.append(cur); cur = w
        else: cur = tr
    lines.append(cur); return lines
def bubble_img(txt, n=None, susurro=False):
    T_ = txt.upper(); lines = wrap(T_, F_BUBU, 470)
    key = (T_, n, susurro)
    if key in BUBC: return BUBC[key]
    lh = 44; tw = max(F_BUBU.getlength(l) for l in lines); bw = int(tw + 64); bh = int(lh * len(lines) + 34)
    im = Image.new('RGBA', (bw + 14, bh + 14), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 9, bw + 6, bh + 9), radius=14, fill=(0, 0, 0, 70))
    d.rounded_rectangle((0, 0, bw, bh), radius=14, fill=(255, 255, 255) if not susurro else (236, 238, 244), outline=(150, 28, 40) if not susurro else (150, 155, 170), width=4)
    left = n if n is not None else 10 ** 6
    for i, l in enumerate(lines):
        if left <= 0: break
        s_ = l[:left]; left -= len(l) + 1
        x0 = bw / 2 - F_BUBU.getlength(l) / 2
        d.text((x0, 17 + lh * i + lh / 2), s_, font=F_BUBU, anchor='lm', fill=(22, 22, 26) if not susurro else (105, 108, 122))
    if n is None or len(BUBC) < 4000: BUBC[key] = (im, bw, bh)
    return (im, bw, bh)
def fx_img(txt):
    tmp = Image.new('RGBA', (1400, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(tmp)
    d.text((700, 150), txt, font=F_FX, anchor='mm', fill=(255, 214, 40), stroke_width=12, stroke_fill=(20, 20, 20))
    return tmp.crop(tmp.getbbox())
FXC = {}

LUGAR = dict(piscina_noche='PISCINA · NOCHE', piscina_dia='PISCINA', fachada='LLEGADA', salon='SALÓN', cocina='COCINA', terraza='TERRAZA', jardin='JARDÍN · NOCHE', dormitorio='DORMITORIO', gala='GALA DE NOMINACIONES', confesionario='')
def dia_de(scn):
    for p in SCENES[:scn['i'] + 1][::-1]:
        if 'dia' in p['sc']: return p['sc']['dia']
    return 1
def hud_layer(scn, t):
    key = scn['i']
    if key in HUDC: return HUDC[key]
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    dia = dia_de(scn); fs = font('Fredoka.ttf', 15, 700); fb = font('Bangers.ttf', 46)
    d.text((W - 36, 16), getattr(G, 'HUDTXT', ''), font=fs, anchor='ra', fill=(255, 255, 255), stroke_width=2, stroke_fill=(20, 20, 20))
    x0, y0 = W - 236, 42
    if not any('dia' in s for s in S): HUDC[key] = im; return im
    d.rounded_rectangle((x0 + 4, y0 + 6, W - 32, y0 + 106), radius=12, fill=(0, 0, 0, 70))
    d.rounded_rectangle((x0, y0, W - 36, y0 + 100), radius=12, fill=(255, 255, 255), outline=(30, 30, 34), width=3)
    d.rounded_rectangle((x0 + 16, y0 + 22, x0 + 66, y0 + 76), radius=8, fill=(214, 40, 50), outline=(30, 30, 34), width=3)
    d.text((x0 + 41, y0 + 52), str(dia), font=font('Bangers.ttf', 40), anchor='mm', fill=(255, 255, 255))
    d.text((x0 + 80, y0 + 20), getattr(G, 'DIALBL', 'DÍA'), font=fs, fill=(150, 28, 40))
    d.text((x0 + 80, y0 + 36), f'DÍA {dia}' if hasattr(G, 'DIALBL') else f'{dia} DE 7', font=fb, fill=(22, 22, 26))
    HUDC[key] = im; return im
CONFC = {}
def confe_layer(scn):
    key = scn['i']
    if key in CONFC: return CONFC[key]
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    yy, xx = np.mgrid[0:H, 0:W]; v = np.clip(((xx - W / 2) / (W * .62)) ** 2 + ((yy - H / 2) / (H * .62)) ** 2 - .35, 0, 1)
    vig = Image.fromarray((v * 200).astype(np.uint8)); blk = Image.new('RGBA', (W, H), (0, 0, 0, 255)); blk.putalpha(vig); im.alpha_composite(blk)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((40, 36, 470, 104), radius=12, fill=(230, 30, 90, 235)); d.text((255, 70), 'CONFESIONARIO', font=font('Bangers.ttf', 54), anchor='mm', fill=(255, 255, 255))
    who = next(iter(scn['A']))
    d.rounded_rectangle((40, 116, 40 + 40 + int(F_HUD.getlength(NOMBRES[who].upper())), 166), radius=10, fill=(12, 10, 20, 220))
    d.text((60, 141), NOMBRES[who].upper(), font=F_HUD, anchor='lm', fill=(255, 255, 255))
    d.ellipse((W - 90, 50, W - 62, 78), fill=(240, 30, 50)); d.text((W - 104, 64), 'REC', font=F_HUD, anchor='rm', fill=(255, 255, 255))
    CONFC[key] = im; return im
F_CARD = font('Bangers.ttf', 78)
F_CN = font('Fredoka.ttf', 30, 700); F_CS = font('Fredoka.ttf', 20, 500)
def draw_card(pil, c, t, scn=None, P=None, z=1.0):
    u = t - c['t']; D_ = 3.4
    if not (0 <= u < D_): return
    k = ss(u / .25) * (1 - ss((u - D_ + .25) / .25))
    w2 = int(max(F_CN.getlength(c['a']) + 80, F_CS.getlength(c['b']) + 34)); h2 = 78
    lay = Image.new('RGBA', (w2 + 10, h2 + 10), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((4, 6, w2 + 4, h2 + 6), radius=10, fill=(0, 0, 0, 70))
    d.rounded_rectangle((0, 0, w2, h2), radius=10, fill=(255, 255, 255), outline=(30, 30, 34), width=3)
    for q in range(0, w2 - 20, 18): d.rectangle((10 + q, 6, 18 + q, 10), fill=(150, 28, 40) if (q // 18) % 2 == 0 else (40, 70, 160))
    lay.alpha_composite(body(c['who'], 34), (14, 18))
    d.text((56, 34), c['a'], font=F_CN, anchor='lm', fill=(22, 22, 26))
    d.text((16, 62), c['b'], font=F_CS, anchor='lm', fill=(70, 70, 76))
    if k < 1: lay = lay.resize((max(1, int(lay.width * (.7 + .3 * k))), max(1, int(lay.height * (.7 + .3 * k))))); lay.putalpha(lay.getchannel('A').point(lambda v: int(v * k)))
    x, y = 40, 140
    if scn is not None and P is not None and c['who'] in scn['A'] and scn['A'][c['who']].visible(t):
        a = scn['A'][c['who']]; X, Y = P(a.x_at(t), a.y); Rs = R0 * a.sc * z
        x = int(X - Rs - lay.width - 18); y = int(Y + Rs * .15)
        if x < 20: x = int(X + Rs + 18)
        x = min(x, W - lay.width - 20); y = min(y, H - lay.height - 20)
    paste(pil, lay, x, y)
def draw_votos(pil, vt, vv, t):
    u = t - vt
    if u < 0: return
    items = sorted(vv.items(), key=lambda kv: -kv[1]); n = len(items)
    lay = Image.new('RGBA', (440, 90 + 90 * n), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((0, 0, 440, 80 + 90 * n), radius=18, fill=(12, 10, 20, 215))
    d.text((220, 40), 'VOTOS', font=font('Bangers.ttf', 56), anchor='mm', fill=(255, 140, 180))
    for j, (cc, nv) in enumerate(items):
        kk = ss((u - .3 - j * .35) / .3)
        if kk <= 0: continue
        y = 80 + 90 * j; lay.alpha_composite(body(cc, 64), (24, y + 6))
        d.text((104, y + 38), NOMBRES[cc], font=F_HUD, anchor='lm', fill=(255, 255, 255))
        shown = min(nv, int(max(0, u - .3 - j * .35) * 4) + 1)
        d.text((410, y + 38), str(shown), font=font('Bangers.ttf', 64), anchor='rm', fill=(255, 214, 40))
    paste(pil, lay, W - 480, 120)
def voz_img(txt, who='voz'):
    key = ('voz', txt, who)
    if key in BUBC: return BUBC[key]
    words = txt.split(); lines = []; cur = ''
    for w in words:
        tr = (cur + ' ' + w).strip()
        if F_BUB.getlength(tr) > 1300 and cur: lines.append(cur); cur = w
        else: cur = tr
    lines.append(cur); lh = 52
    bw = int(max(F_BUB.getlength(l) for l in lines) + 80); bh = lh * len(lines) + 70
    im = Image.new('RGBA', (bw, bh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 22, bw, bh), radius=18, fill=(12, 10, 20, 225), outline=(230, 30, 90), width=4)
    d.rounded_rectangle((30, 0, 210, 44), radius=10, fill=(230, 30, 90)); nm_ = NOMBRES.get(who, 'LA VOZ'); fw_ = max(180, int(F_HUD.getlength(nm_)) + 40); d.rounded_rectangle((30, 0, 30 + fw_, 44), radius=10, fill=(40, 160, 70) if who in getattr(G, 'OFF', ()) else (230, 30, 90)); d.text((30 + fw_ / 2, 22), nm_, font=F_HUD, anchor='mm', fill=(255, 255, 255))
    for i, l in enumerate(lines): d.text((bw / 2, 58 + lh * i + lh / 2 - 4), l, font=F_BUB, anchor='mm', fill=(255, 255, 255))
    BUBC[key] = (im, bw, bh); return BUBC[key]
HUDC = {}

# ======================= FRAME =======================
def cam_at(scn, t):
    sh_ = next((d for (a, d) in TEMB if a <= t < a + d), 0)
    if sh_:
        z, cx, cy = cam_at0(scn, t); return [z * 1.03 * _punch(t), cx + math.sin(t * 61) * 14, cy + math.cos(t * 47) * 10]
    z, cx, cy = cam_at0(scn, t); return [z * _punch(t), cx, cy]
def _punch(t):
    k = 1.0
    for (a, d) in PUNCH:
        u = t - a
        if 0 <= u < d: k = max(k, 1 + .09 * math.sin(math.pi * min(1, u / d)) * (1 - u / d) ** .5)
    return k
def cam_at0(scn, t):
    cs = scn['cams']; cur = cs[0]
    for i in range(len(cs)):
        if cs[i][0] <= t: cur = cs[i]; nxt = cs[i + 1] if i + 1 < len(cs) else None
        else: break
    else: nxt = None
    if nxt is not None and not nxt[4] and cur[0] <= t < nxt[0]:
        u = ss((t - cur[0]) / max(1e-3, nxt[0] - cur[0])); return [cur[1] + (nxt[1] - cur[1]) * u, cur[2] + (nxt[2] - cur[2]) * u, cur[3] + (nxt[3] - cur[3]) * u]
    z = cur[1]; cx = cur[2]; cy = cur[3]
    if cur[4]:
        u = t - cur[0]; dirn = 1 if int(cur[0] * 7) % 2 else -1
        cx += dirn * 9 * u
    return [z, cx, cy]
def cur_cam(scn, t):
    cur = scn['cams'][0]
    for c in scn['cams']:
        if c[0] <= t: cur = c
        else: break
    return cur
VCACHE = {}
def view_scene(scn, cur):
    key = (scn['i'], cur[0])
    if key in VCACHE: return VCACHE[key]
    v = cur[5]; ids = v['ids']; P_ = {}
    if v['kind'] == 'two': pos = [(680, 860, 1, 1.5), (1240, 860, -1, 1.5)]
    else: pos = [(960 - 120 * v.get('d', 1), 840, v.get('d', 1), 2.0)]
    for id_, (x, y, d, k) in zip(ids, pos):
        o = scn['A'][id_]; p = Actor(id_, x, y, d, k)
        p.emos, p.jumps, p.accs = o.emos, o.jumps, o.accs; p.bigj = getattr(o, 'bigj', []); p.vis = [[scn['t0'], scn['t1'] + 1]]; p.ys = [(0, y, None, k)]; P_[id_] = p
    f = dict(scn); f['sc'] = dict(scn['sc'], bg=v['bg']); f['A'] = P_
    f['lines'] = [l for l in scn['lines'] if l['who'] in ids or l['who'] in ('voz', 'narr')]
    f['cams'] = [(cur[0], 1.05, 960, 540, True)]; f['inserts'] = []
    VCACHE[key] = f; return f


TUNTILE = {}
PAIS = {}
def paisaje_layer(p, v, light):
    if 'far' not in PAIS:
        im = cv2.imread(f'{D}/metro_assets/paisaje.png'); im = cv2.resize(im, (int(1920 * 1.0), 1080))
        PAIS['far'] = np.concatenate([im, im[:, ::-1]], axis=1)
    far = PAIS['far']; TW = far.shape[1]; off = int(p * .35) % TW
    lay = np.concatenate([far, far], axis=1)[:, off:off + W].copy()
    bl = int(min(31, v / 160)) | 1
    if bl > 1: lay = cv2.blur(lay, (bl, 1))
    # postes de catenaria y árboles cercanos (pasan muy rápido)
    sp = 900; o2 = int(p * 1.6) % sp
    for x0 in range(-o2, W + sp, sp):
        cv2.rectangle(lay, (x0, 80), (x0 + 26, H), (40, 44, 48), -1); cv2.rectangle(lay, (x0 - 60, 120), (x0 + 120, 136), (40, 44, 48), -1)
    o3 = int(p * 1.25) % 1300
    for x0 in range(-o3, W + 1300, 1300):
        cv2.ellipse(lay, (x0 + 500, 980), (260, 330), 0, 0, 360, (40, 80, 46), -1)
    if v > 300:
        bl2 = int(min(61, v / 60)) | 1; lay = cv2.blur(lay, (bl2, 1)) if bl2 > 1 else lay
    return lay
CABV = {}
def cab_layer(p, v):
    return np.zeros((H, W, 3), np.uint8)
def tunel_tile(blur):
    if blur in TUNTILE: return TUNTILE[blur]
    TW = 2400; im = np.zeros((H, TW, 3), np.uint8)
    for y in range(H): im[y, :] = (int(46 + 24 * y / H), int(42 + 20 * y / H), int(38 + 16 * y / H))
    for x in range(0, TW, 160): cv2.rectangle(im, (x, 0), (x + 70, H), (60, 58, 56) if (x // 160) % 2 else (34, 32, 30), -1)
    for x in range(0, TW, 480): cv2.rectangle(im, (x, 0), (x + 14, H), (14, 14, 14), -1)
    for yy, c in ((300, (80, 80, 90)), (330, (60, 64, 74)), (650, (70, 66, 60)), (680, (54, 50, 46))): cv2.line(im, (0, yy), (TW, yy), c, 9)
    glow = np.zeros_like(im)
    for x in range(120, TW, 400):
        for yl in (420, 560):
            cv2.circle(glow, (x, yl), 80, (60, 170, 255), -1); cv2.circle(im, (x, yl), 18, (200, 245, 255), -1)
    for x in range(300, TW, 1200):
        cv2.circle(glow, (x, 500), 50, (30, 30, 230), -1); cv2.circle(im, (x, 500), 11, (110, 110, 255), -1)
    glow = cv2.GaussianBlur(glow, (0, 0), 28); im = cv2.add(im, glow)
    if blur > 1: im = cv2.blur(im, (blur, 1))
    TUNTILE[blur] = im; return im
WMASK = {}
def win_mask(name):
    if name not in WMASK:
        b = cv2.imread(f'{D}/{BGD}/{name}.jpg').astype(np.int16); B_, G_, R_ = b[..., 0], b[..., 1], b[..., 2]
        m = ((G_ > 130) & (G_ - R_ > 60) & (G_ - B_ > 60)).astype(np.uint8) * 255
        m = cv2.dilate(m, np.ones((5, 5), np.uint8)); m = cv2.GaussianBlur(m, (5, 5), 0)
        WMASK[name] = (m.astype(np.float32) / 255)[..., None]
    return WMASK[name]
def vel_at(scn, t):
    v0 = 0.0
    for (tv, v, d) in scn['vels']:
        if t < tv: break
        u = min(1, (t - tv) / max(d, .01)); v_prev = v0; v0 = v_prev + (v - v_prev) * u
    return v0
def pos_at(scn, t):
    key = scn['i']
    if key not in POSC:
        ts = np.arange(scn['t0'], scn['t1'] + .05, .02); vs = np.array([vel_at(scn, x) for x in ts]); POSC[key] = (ts, np.cumsum(vs) * .02)
    ts, ps = POSC[key]; return float(np.interp(t, ts, ps))
POSC = {}
TREN = {}
def tren_sprite():
    if 'im' not in TREN:
        sp = sprite('ext_tren'); TREN['im'] = sp.resize((2600, int(sp.height * 2600 / sp.width)), Image.LANCZOS)
    return TREN['im']
PARED = {}
EXTB = {}
ENG = {}
def extbg(n):
    if n not in EXTB: w_ = cv2.resize(cv2.imread(f'{D}/metro_assets/{n}.png'), (1920, 1080)); EXTB[n] = np.concatenate([w_, w_[:, ::-1]], axis=1)
    return EXTB[n]
def pared():
    if 'im' not in PARED: PARED['im'] = cv2.resize(cv2.imread(f'{D}/metro_assets/ext_tunelpared.png'), (1920, 1080))
    return PARED['im']
def bg_t(scn, t):
    sc = scn['sc']; name = sc['bg']; light = sc.get('light', 1.0)
    if sc.get('scroll'):
        key = ('scr', name, light)
        if key not in BG:
            b0 = bg(name, light); BG[key] = np.concatenate([b0, b0[:, ::-1]], axis=1)
        w = BG[key]; WW_ = w.shape[1]; off = int((t - scn['t0']) * sc['scroll']) % WW_
        img = np.concatenate([w, w], axis=1)[:, off:off + W]
        return cv2.blur(img, (5, 1))
    if name.startswith('win_') or name == 'ext_tunel':
        v = vel_at(scn, t); p = pos_at(scn, t)
    if name == 'ext_tunel':
        w = extbg(sc.get('extbg', 'ext_campo')); WW_ = w.shape[1]; off = int(p * sc.get('par', 1.0)) % WW_; img = np.concatenate([w, w], axis=1)[:, off:off + 1920].copy()
        bl = int(min(41, v / 60)) | 1
        if bl > 1: img = cv2.blur(img, (bl, 1))
        pil = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)).convert('RGBA'); sp = tren_sprite()
        if sc.get('trens', 1) != 1:
            kk_ = ('s', sc['trens'])
            if kk_ not in TREN: TREN[kk_] = sp.resize((int(sp.width * sc['trens']), int(sp.height * sc['trens'])), Image.LANCZOS)
            sp = TREN[kk_]
        bob = int(3 * math.sin(t * 23)) if v > 50 else 0
        tx = 960 + sc.get('trenx', 0)
        if sc.get('cruza'):
            x0_, x1_ = sc['cruza']; u = min(1, (t - scn['t0']) / max(.1, sc.get('cruzadur', scn['t1'] - scn['t0']))); u = 1 - (1 - u) ** 2 if sc.get('ease') == 'out' else (u * u if sc.get('ease') == 'in' else u); tx = x0_ + (x1_ - x0_) * u
        ty = sc.get('treny', 560)
        if sc.get('enganche'):
            eg = sprite('enganche'); ew = sc.get('engw', 2300); eh = int(eg.height * ew / eg.width)
            ei = ENG.get(ew)
            if ei is None: ei = ENG[ew] = eg.resize((ew, eh), Image.LANCZOS)
            pil.alpha_composite(ei, (int(960 - ew / 2), int(sc.get('engy', 1080) - eh + bob)))
        elif not sc.get('notren'): pil.alpha_composite(sp, (int(tx - sp.width / 2), int(ty - sp.height / 2 + bob)))
        if sc.get('chispas') and v > 30 and not sc.get('notren'):
            d = ImageDraw.Draw(pil); rr = np.random.default_rng(int(t * 60))
            for _ in range(60):
                x = tx + rr.uniform(-sp.width / 2, sp.width / 2); y = ty + sp.height / 2 - 10
                d.line([(x, y), (x - rr.uniform(20, 90), y - rr.uniform(0, 40))], fill=(255, int(rr.uniform(150, 240)), 60), width=3)
        img = cv2.cvtColor(np.array(pil.convert('RGB')), cv2.COLOR_RGB2BGR)
        if light != 1.0: img = np.clip(img.astype(np.float32) * light, 0, 255).astype(np.uint8)
        return img
    if name.startswith('win_'):
        base = bg(name, light); m = win_mask(name)
        if name.endswith('cab') and v >= 0:
            lay = cab_layer(p, v)
        elif name == 'win_cabina':
            lay = np.zeros((H, W, 3), np.uint8); cxw, cyw = 1180, 360
            for i in range(10):
                u = ((p / 900 + i / 10) % 1); r = 30 + (u ** 2) * 1500
                col = int(60 + 170 * u)
                cv2.ellipse(lay, (cxw, cyw), (int(r * 1.3), int(r)), 0, 0, 360, (col, col, int(col * 1.1)), max(1, int(2 + 10 * u)))
                for ang in (200, 340):
                    xx = int(cxw + math.cos(math.radians(ang)) * r * 1.3); yy = int(cyw + math.sin(math.radians(ang)) * r)
                    cv2.circle(lay, (xx, yy), max(2, int(4 + 26 * u)), (120, 220, 255), -1)
            cv2.circle(lay, (cxw, cyw), 40, (60, 60, 70), -1)
            lay = cv2.GaussianBlur(lay, (0, 0), 2)
        else:
            lay = paisaje_layer(p, v, light)
        if light != 1.0: lay = np.clip(lay.astype(np.float32) * light, 0, 255).astype(np.uint8)
        return (base.astype(np.float32) * (1 - m) + lay.astype(np.float32) * m).astype(np.uint8)
    return bg(name, light)

def frame(t):
    global time_now; time_now = t
    scn = next(s for s in SCENES if s['t0'] <= t < s['t1']) if t < DUR else SCENES[-1]
    for ins in scn['inserts']:
        if ins['t'] <= t < ins['t'] + ins['d']: return insert_frame(scn, ins, t)
    fr = frame_scene(scn, t)
    for (ta, da) in ALERTA:
        if ta <= t < ta + da:
            u = (t - ta); a_ = .32 * (.5 + .5 * math.cos(2 * math.pi * 2.0 * u)) ** 2 * min(1, (ta + da - t) / .6)
            fr = (fr.astype(np.float32) * (1 - a_) + np.array([235, 20, 25], np.float32) * a_).astype(np.uint8)
    return fr
def frame_scene(scn, t):
    cur = cur_cam(scn, t)
    if len(cur) > 5 and cur[5]: return frame_scene(view_scene(scn, cur), t)
    sc = scn['sc']; z, cx, cy = cam_at(scn, t)
    vv_ = vel_at(scn, t) if (sc['bg'].startswith('win_') or sc['bg'] == 'ext_tunel') else 0
    if vv_ > 40:
        amp = 1.5 + vv_ / 1400; cx += amp * math.sin(t * 31) * .5; cy += amp * math.sin(t * 27.7) * .4
        cy += (3 + vv_ / 900) * math.sin(2 * math.pi * 1.6 * t) + (5 if ((t * 1.4) % 1) < .06 else 0)
    hw, hh = W / 2 / z, H / 2 / z; cx = min(max(cx, hw), W - hw); cy = min(max(cy, hh), H - hh)
    M = np.float32([[1 / z, 0, cx - hw], [0, 1 / z, cy - hh]])
    img = cv2.warpAffine(bg_t(scn, t), M, (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)
    pil = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)).convert('RGBA')
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dsh = ImageDraw.Draw(sh)
    P = lambda x, y: ((x - cx) * z + W / 2, (y - cy) * z + H / 2)
    fx_capa(pil, scn, t, P, z, 'back')
    speaking = [l for l in scn['lines'] if l['t'] <= t < l['t'] + l['d']]
    spk = speaking[0] if speaking else None
    acts = sorted([a.sync(t) for a in scn['A'].values() if a.visible(t)], key=lambda a: (a.y, a.sc))
    draws = []
    for a in acts:
        x = a.x_at(t); mv, mt = a.moving(t); R = R0 * a.sc
        if a.acc(t) == 'zombi': x += math.sin(t * 1.7 + hash(a.id) % 9) * 9
        if str(a.id).startswith('zz'): pass
        rot = 0
        for (tk, dr) in a.kos:
            uk = (t - tk) / .9
            if uk >= 0: x += dr * 1300 * uk; rot = -dr * 700 * uk
        yoff = 0; sx = sy = 1.0
        if str(a.id).startswith('zz'): yoff = -R * .10 - math.sin(t * 3.1 + (hash(a.id) % 9)) * R * .07
        if sc.get('bache'): yoff += (abs(math.sin(t * 9.0 + (hash(a.id) % 5) * .4)) * -sc['bache'])
        if mv:
            ph = (mt * 4.2) % 1; yoff = -abs(math.sin(math.pi * ph)) * .32 * R
            yoff *= .6
            if ph < .12 or ph > .9: sx, sy = 1.05, .95
        for (jt, jd) in getattr(a, 'bigj', []):
            u = (t - jt) / jd
            if 0 <= u < 1: yoff += -4 * u * (1 - u) * 3.0 * R
        for jt in a.jumps:
            u = (t - jt) / .42
            if 0 <= u < 1: yoff += -4 * u * (1 - u) * .5 * R
        for (tk, dr) in a.kos:
            uk = (t - tk) / .9
            if 0 <= uk < 1: yoff += -4 * uk * (1 - uk) * 2.4 * R
        talking = spk and spk['who'] == a.id
        if talking: k = math.sin(2 * math.pi * 7 * t); sy *= 1 + .045 * k; sx *= 1 - .03 * k
        else: k = math.sin(2 * math.pi * .8 * t + hash(a.id) % 7); sy *= 1 + .012 * k
        # mirada
        if mv: look = mv
        elif talking:
            tgt = spk['look']
            if tgt and tgt != 'all' and tgt in scn['A']: look = 1 if scn['A'][tgt].x_at(t) > x else -1
            elif tgt == 'all': look = 1 if x < 960 else -1
            else: look = a.d * .4
        elif spk and spk['who'] in scn['A'] and spk['who'] != a.id: look = 1 if scn['A'][spk['who']].x_at(t) > x else -1
        else: look = a.d * .5
        for ts_ in a.swings:
            if ts_ - .15 <= t < ts_ + 1.2: look = getattr(a, 'swdir', {}).get(ts_, look)
        bl = ((t * 1.0 + (hash(a.id) % 97) / 23.) % 3.7) < .12
        if a.water is not None:
            yoff = math.sin(t * 2.2 + hash(a.id) % 5) * .05 * R; sx = sy = 1.0
        X, Y = P(x, a.y + yoff); Rs = R * z
        gx, gy = P(x, a.y + R * .95); gr = Rs * (1 - min(.4, -yoff / R * .5))
        if a.water is None: dsh.ellipse((gx - gr * .9, gy - gr * .18, gx + gr * .9, gy + gr * .18), fill=(0, 0, 0, 80))
        draws.append((a, X, Y, Rs, sx, sy, look, bl, rot))
    pil.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4)))
    mids = sorted((float(pr['layer'].split(':')[1]), pn) for pn, pr in scn['props'].items() if pr['layer'].startswith('mid'))
    for (a, X, Y, Rs, sx, sy, look, bl, rot) in draws:
        while mids and mids[0][0] <= a.y:
            fx_capa(pil, scn, t, P, z, 'mid', {mids.pop(0)[1]})
        S2 = int(max(40, min(520, Rs * 2.4)) // 4 * 4)
        if str(a.id).startswith('zz'):
            b = alien_img(a.id, S2, look, t)
        else:
            b = (body3d(a.id, S2, a.x_at(t) / (2 * math.pi * R) * (1 if True else 0)) if (sc.get('rodar') and mv) else body(a.id, S2)).copy(); zom = a.acc(t) == 'zombi'
            draw_eyes(b, S2, ('zombi' if zom else {'susurro': 'sospecha'}.get(a.emo(t), a.emo(t))), look, bl and not zom, False, glasses=(a.acc(t) == 'gafas'), id=a.id)
            if zom: b = zombify(b, S2, t, a.id)
        wd, ht = int(2 * Rs * sx), int(2 * Rs * sy)
        if wd < 4: continue
        bi = b.resize((wd, ht), Image.LANCZOS); px, py = int(X - wd / 2), int(Y + Rs - ht)
        sp_ = getattr(a, 'spin', None)
        if sp_ and sp_[0] <= t: rot += 540 * ss((t - sp_[0]) / sp_[1])
        if rot: bi = bi.rotate(rot, resample=Image.BILINEAR, expand=False)
        if a.water is not None:
            wl = int(P(0, a.water)[1] - py)
            if 0 < wl < ht:
                arr = np.array(bi); sub = arr[wl:]
                sub[..., :3] = (sub[..., :3] * .35 + np.array([60, 170, 230]) * .65).astype(np.uint8); sub[..., 3] = (sub[..., 3] * .45).astype(np.uint8)
                bi = Image.fromarray(arr)
        if a.acc(t) == 'burbuja':
            bb_ = Image.new('RGBA', (int(wd * 1.5), int(ht * 1.5)), (0, 0, 0, 0)); db_ = ImageDraw.Draw(bb_); w2_, h2_ = bb_.size
            db_.ellipse((2, 2, w2_ - 3, h2_ - 3), fill=(120, 230, 255, 55), outline=(200, 250, 255, 210), width=max(3, int(wd * .04)))
            db_.arc((w2_ * .14, h2_ * .1, w2_ * .7, h2_ * .6), 200, 270, fill=(255, 255, 255, 230), width=max(3, int(wd * .05)))
            bb_x, bb_y = int(X - w2_ / 2), int(Y - h2_ / 2 + math.sin(t * 2) * 6)
        hat = getattr(G, 'SOMBREROS', {}).get(a.id)
        if hat and not any(t >= tk for (tk, _) in a.kos):
            hs = sprite(hat); hw = int(wd * {'sombrero': 1.35, 'bombin': .8, 'boina': .85}.get(hat, 1)); hh = int(hs.height * hw / hs.width)
            hi = hs.resize((max(2, hw), max(2, hh)), Image.LANCZOS)
            if look < 0: hi = hi.transpose(Image.FLIP_LEFT_RIGHT)
            bi2 = Image.new('RGBA', (bi.width, bi.height), (0, 0, 0, 0)); paste(pil, bi, px, py)
            paste(pil, hi, int(px + wd / 2 - hw / 2), int(py - hh * {'sombrero': .55, 'bombin': .62, 'boina': .55}.get(hat, .6)))
        else:
            paste(pil, bi, px, py)
        if a.id == getattr(G, 'PERRO_DE', None) and not any(t >= tk for (tk, _) in a.kos):
            dg = sprite('perro'); dh = int(Rs * 1.75); dw = int(dg.width * dh / dg.height)
            ds = 1 if look >= 0 else -1; dx = X - ds * Rs * 2.3; dy = Y + Rs - dh
            hop = abs(math.sin(t * 9)) * Rs * .12 if a.moving(t)[0] else 0
            di = dg.resize((max(2, dw), max(2, dh)), Image.LANCZOS)
            if ds < 0: di = di.transpose(Image.FLIP_LEFT_RIGHT)
            ImageDraw.Draw(pil).line([(X - ds * Rs * .6, Y + Rs * .2), (dx + ds * dw * .25, dy - hop + dh * .32)], fill=(150, 40, 40, 255), width=max(2, int(Rs * .07)))
            paste(pil, di, int(dx - dw / 2), int(dy - hop))
        if a.acc(t) == 'burbuja': paste(pil, bb_, bb_x, bb_y)
        wk = [w for (tw, w) in a.weapons if tw <= t][-1]
        if wk and not any(t >= tk for (tk, _) in a.kos):
            side = 1 if look > 0 else (-1 if look < 0 else a.d)
            ang = 72.0 if wk == 'rayo' else 25.0
            for ts_ in a.swings:
                u = (t - ts_) / .32
                if 0 <= u < 1: ang = 25 + (-75 - 25) * (u / .3) if u < .3 else -75 + 190 * ss((u - .3) / .7)
                elif 1 <= u < 1.6: ang = 115 + (25 - 115) * ss((u - 1) / .6)
            ang *= side
            wi = weapon_img(wk, int(Rs * WLEN.get(wk, 1.4)))
            wr = wi.rotate(-ang, resample=Image.BICUBIC, expand=False)
            hx, hy = X + side * Rs * .82, Y + Rs * .18
            paste(pil, wr, int(hx - wr.width / 2), int(hy - wr.height / 2))
            for ts_ in a.swings:
                u = (t - ts_) / .32
                if .3 <= u < 1.0:
                    dd_ = ImageDraw.Draw(pil); L_ = Rs * WLEN.get(wk, 1.4) * .95; k_ = ss((u - .3) / .7)
                    a0, a1 = -75 + 190 * max(0, k_ - .35), -75 + 190 * k_
                    pts = [(hx + side * L_ * math.sin(math.radians(q)), hy - L_ * math.cos(math.radians(q))) for q in np.linspace(a0, a1, 12)]
                    if len(pts) > 1: dd_.line(pts, fill=(255, 255, 255), width=max(3, int(Rs * .08)), joint='curve')
        if a.water is not None:
            wy = P(0, a.water)[1]; dd = ImageDraw.Draw(pil); rr = Rs * 1.15
            dd.ellipse((X - rr, wy - rr * .16, X + rr, wy + rr * .16), outline=(235, 250, 255, 255), width=max(2, int(Rs * .05)))
    for _, pn in mids: fx_capa(pil, scn, t, P, z, 'mid', {pn})
    fx_capa(pil, scn, t, P, z, 'front')
    # bocadillos
    if spk:
        u = min(1, (t - spk['t']) / .14)
        if spk['who'] in ('narr', 'voz') or spk['who'] in getattr(G, 'OFF', ()):
            im, bw, bh = voz_img(spk['txt'], spk['who']); paste(pil, im, (W - bw) // 2, int((560 if spk['who'] in getattr(G, 'OFF', ()) else 130) - 30 * (1 - ss(u))))
        elif spk['who'] in scn['A']:
            a = scn['A'][spk['who']]; X, Y = P(a.x_at(t), a.y); Rs = R0 * a.sc * z
            nch = int((t - spk['t']) / max(.02, min(.045, spk['d'] * .75 / max(1, len(spk['txt'])))) ) + 1
            im, bw, bh = bubble_img(spk['txt'], nch if nch < len(spk['txt']) else None, spk.get('emo') == 'susurro')
            bx = int(min(max(X - bw / 2, 20), W - bw - 20)); by = int(max(110, min(H - bh - 140, Y - Rs * 1.05 - bh - 30)))
            if by < 300 and any(r[0] <= t for r in RELOJ) and sc.get('hud'): bx = min(bx, W - 330 - bw)
            if u < 1:
                s = .6 + .4 * u; im2 = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s)))); paste(pil, im2, int(bx + bw * (1 - s) / 2), int(by + bh * (1 - s)))
            else:
                paste(pil, im, bx, by)
                d = ImageDraw.Draw(pil); tx = min(max(X, bx + 40), bx + bw - 40)
                d.polygon([(tx - 18, by + bh - 3), (tx + 18, by + bh - 3), (X, min(Y - Rs * 1.0, by + bh + 26))], fill=(255, 255, 255), outline=(150, 28, 40))
                d.line((tx - 16, by + bh - 3, tx + 16, by + bh - 3), fill=(255, 255, 255), width=6)
    # onomatopeyas
    for f in scn['fxs']:
        u = (t - f['t'])
        if 0 <= u < 1.3:
            if f['txt'] not in FXC: FXC[f['txt']] = fx_img(f['txt'])
            im = FXC[f['txt']]; s = (1 + 2.6 * (1 - min(1, u / .25)) ** 3 * -1 + .25 * math.exp(-u * 6)) if u < .25 else 1 + .25 * math.exp(-u * 6)
            s = max(.05, min(1.3, ss(u / .2) * (1 + .15 * math.exp(-(u - .2) * 8))))
            im2 = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s)))).rotate(-5, expand=True, resample=Image.BICUBIC)
            if u > 1.1: im2.putalpha(im2.split()[3].point(lambda v: int(v * (1.3 - u) / .2)))
            paste(pil, im2, int(f['x'] - im2.width / 2), int(f['y'] - im2.height / 2))
    # apagón
    for (dt, dd) in scn['darks']:
        u = t - dt
        if 0 <= u < dd + .4:
            k = .22 if u < dd else .22 + .78 * (u - dd) / .4
            if u < .5 and int(u * 20) % 2: k = .7
            arr = np.array(pil); arr[..., :3] = (arr[..., :3] * k).astype(np.uint8); pil = Image.fromarray(arr)
    if sc.get('hud'): pil.alpha_composite(hud_layer(scn, t))
    if sc.get('hud') and getattr(G, 'LOGO', None):
        dd = ImageDraw.Draw(pil); fl = font('Bangers.ttf', 50); a1, a2 = G.LOGO
        dd.text((34, 22), a1, font=fl, fill=(255, 214, 40, 255), stroke_width=5, stroke_fill=(20, 20, 20, 255))
        dd.text((34 + fl.getlength(a1) + 12, 22), a2, font=fl, fill=(120, 255, 140, 255), stroke_width=5, stroke_fill=(20, 20, 20, 255))
    if sc.get('confe'): pil.alpha_composite(confe_layer(scn))
    for c in scn['cards']: draw_card(pil, c, t, scn, P, z)
    rl = [r for r in RELOJ if r[0] <= t] if sc.get('hud') else []
    if rl and rl[-1][1] is None: rl = []
    if rl:
        t0r, mins = rl[-1]; secs = max(0, int(mins * 60 - (t - t0r) * getattr(G, 'RELOJVEL', 7))) if mins > 0 else 0
        dd = ImageDraw.Draw(pil); x0, y0 = W - 300, 200
        urg = secs < 600; pul = urg and int(t * 3) % 2 == 0
        dd.rounded_rectangle((x0 + 4, y0 + 6, W - 32, y0 + 92), radius=12, fill=(0, 0, 0, 80))
        dd.rounded_rectangle((x0, y0, W - 36, y0 + 86), radius=12, fill=(214, 40, 50) if pul else (255, 255, 255), outline=(30, 30, 34), width=3)
        dd.text((x0 + 20, y0 + 12), getattr(G, 'RELOJTXT', 'ERUPCIÓN EN'), font=font('Fredoka.ttf', 18, 700), fill=(255, 255, 255) if pul else (150, 28, 40))
        dd.text((x0 + 20, y0 + 32), '%02d:%02d' % (secs // 60, secs % 60), font=font('Bangers.ttf', 52), fill=(255, 255, 255) if pul else (22, 22, 26))
    pl = [r for r in PLAZAS if r[0] <= t] if sc.get('hud') else []
    if pl:
        dd = ImageDraw.Draw(pil); x0, y0 = W - 300, (232 if any('dia' in s for s in S) else 142); n = pl[-1][1]
        dd.rounded_rectangle((x0 + 4, y0 + 6, W - 32, y0 + 82), radius=12, fill=(0, 0, 0, 80))
        dd.rounded_rectangle((x0, y0, W - 36, y0 + 76), radius=12, fill=(255, 255, 255), outline=(30, 30, 34), width=3)
        dd.text((x0 + 20, y0 + 10), 'PLAZAS LIBRES', font=font('Fredoka.ttf', 18, 700), fill=(40, 70, 160))
        for q in range(6):
            cx_ = x0 + 30 + q * 38; dd.rounded_rectangle((cx_ - 14, y0 + 38, cx_ + 14, y0 + 66), radius=6, fill=(60, 170, 80) if q < n else (200, 200, 205), outline=(30, 30, 34), width=2)
    for (vt, vv) in scn['votos']: draw_votos(pil, vt, vv, t)
    fi = t - scn['t0']; fo = scn['t1'] - t
    if scn['i'] >= 0:
        dd = ImageDraw.Draw(pil)
        if scn['i'] > 0 and fi < .28:
            u = ss(fi / .28); x0 = -700 + (W + 1400) * u
            dd.polygon([(x0, 0), (W + 1400, 0), (W + 1400, H), (x0 - 500, H)], fill=(10, 10, 14, 255))
            dd.line([(x0, 0), (x0 - 500, H)], fill=(230, 30, 90, 255), width=14)
        if scn['i'] < len(SCENES) - 1 and fo < .22:
            u = ss(1 - fo / .22); x1 = -700 + (W + 1400) * u
            dd.polygon([(-1400, 0), (x1, 0), (x1 - 500, H), (-1400, H)], fill=(10, 10, 14, 255))
            dd.line([(x1, 0), (x1 - 500, H)], fill=(230, 30, 90, 255), width=14)
        if sc.get('lugar') and .25 < fi < 3.0:
            k = ss(min((fi - .25) / .25, (3.0 - fi) / .25, 1)); txt = sc['lugar']
            fw = int(F_HUD.getlength(txt)) + 50; xx = W // 2 - fw // 2; yy = int(24 - 60 * (1 - k))
            dd.rounded_rectangle((xx, yy, xx + fw, yy + 50), radius=25, fill=(150, 20, 30, 255), outline=(255, 255, 255, 255), width=3)
            dd.text((W // 2, yy + 25), txt, font=F_HUD, anchor='mm', fill=(255, 255, 255, 255))
    if sc.get('vagon') or sc['bg'].startswith('win_') or sc['bg'] == 'ext_tunel':
        dd = ImageDraw.Draw(pil); fl = font('Bangers.ttf', 54)
        dd.text((34, 22), 'TREN', font=fl, fill=(255, 214, 40, 255), stroke_width=5, stroke_fill=(20, 20, 20, 255))
        dd.text((34 + fl.getlength('TREN') + 12, 22), 'ZOMBIE', font=fl, fill=(140, 200, 60, 255), stroke_width=5, stroke_fill=(20, 20, 20, 255))
        v_ = vel_at(scn, t) if (sc['bg'].startswith('win_') or sc['bg'] == 'ext_tunel') else 0; kmh = int(v_ / 25)
        cxs, cys, rs = W - 110, 92, 66
        dd.ellipse((cxs - rs, cys - rs, cxs + rs, cys + rs), fill=(22, 24, 30, 230), outline=(255, 255, 255, 255), width=4)
        for q in range(9):
            an = math.radians(210 - q * 30); dd.line([(cxs + math.cos(an) * rs * .78, cys - math.sin(an) * rs * .78), (cxs + math.cos(an) * rs * .92, cys - math.sin(an) * rs * .92)], fill=(255, 80, 60, 255) if q > 6 else (230, 230, 230, 255), width=3)
        an = math.radians(210 - min(1, kmh / 200) * 240 + math.sin(t * 20) * (1.5 if kmh > 10 else 0))
        dd.line([(cxs, cys), (cxs + math.cos(an) * rs * .8, cys - math.sin(an) * rs * .8)], fill=(255, 60, 40, 255), width=5)
        dd.ellipse((cxs - 7, cys - 7, cxs + 7, cys + 7), fill=(255, 255, 255, 255))
        dd.text((cxs, cys + 34), f'{kmh} km/h', font=font('Bangers.ttf', 26), anchor='mm', fill=(255, 255, 255, 255))
    if sc.get('vagon'):
        dd = ImageDraw.Draw(pil); txt = sc['vagon']; fw = int(F_HUD.getlength(txt)) + 44
        dd.rounded_rectangle((W // 2 - fw // 2, 18, W // 2 + fw // 2, 62), radius=22, fill=(20, 22, 30, 230), outline=(255, 214, 40, 255), width=3)
        dd.text((W // 2, 40), txt, font=F_HUD, anchor='mm', fill=(255, 214, 40, 255))
    if getattr(G, 'BARRA', None) and not sc.get('nobarra'):
        ids = G.BARRA; n = len(ids); sz = 46; gap = 8; bw = n * (sz + gap) + 30; x0 = W // 2 - bw // 2; y0 = H - sz - 22
        dd = ImageDraw.Draw(pil); dd.rounded_rectangle((x0, y0 - 8, x0 + bw, y0 + sz + 8), radius=16, fill=(15, 16, 22, 200), outline=(255, 255, 255, 120), width=2)
        est = {}
        for (te, ie, se) in ESTADO:
            if te <= t: est[ie] = se
        for j, c in enumerate(ids):
            mi = body(c, 96).resize((sz, sz), Image.LANCZOS); xx = x0 + 15 + j * (sz + gap)
            pil.alpha_composite(mi, (xx, y0))
            if est.get(c) == 'abducido':
                g_ = mi.convert('LA').convert('RGBA'); g_.putalpha(mi.getchannel('A').point(lambda v: v * 6 // 10)); pil.alpha_composite(g_, (xx, y0))
                dd.text((xx + sz / 2, y0 + sz / 2), '?', font=font('Bangers.ttf', 40), anchor='mm', fill=(120, 255, 140, 255), stroke_width=3, stroke_fill=(0, 0, 0, 255))
            if est.get(c) == 'herido':
                dd.ellipse((xx - 3, y0 - 3, xx + sz + 3, y0 + sz + 3), outline=(230, 30, 40, 255), width=4)
                dd.text((xx + sz - 4, y0 + 4), '?', font=font('Bangers.ttf', 30), anchor='mm', fill=(255, 60, 60, 255), stroke_width=3, stroke_fill=(0, 0, 0, 255))
    # títulos
    # --- efectos extra ---
    for a in FLASH:
        u = t - a
        if 0 <= u < .22: pil.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, int(170 * (1 - u / .22)))))
    for (a, dc) in CONF:
        u = t - a
        if 0 <= u < dc:
            d = ImageDraw.Draw(pil); rr = np.random.default_rng(int(a * 100))
            n = 170; xs = rr.uniform(0, W, n); vs = rr.uniform(260, 520, n); ph = rr.uniform(0, 6.3, n); dl = rr.uniform(0, 1.2, n)
            cols = [(255, 214, 40), (230, 30, 90), (40, 170, 255), (90, 220, 110), (255, 140, 30), (180, 90, 255)]
            for j in range(n):
                uu = u - dl[j]
                if uu < 0: continue
                y = -30 + vs[j] * uu; x = xs[j] + 40 * math.sin(uu * 3 + ph[j])
                if y > H + 30: continue
                an = uu * 6 + ph[j]; w_, h_ = 9 * abs(math.cos(an)) + 2, 16
                d.polygon([(x - w_, y - h_ / 2), (x + w_, y - h_ / 2 + 4), (x + w_, y + h_ / 2), (x - w_, y + h_ / 2 - 4)], fill=cols[j % 6])
    for (a, who_, txt_) in NOTIF:
        u = t - a
        if 0 <= u < 3.6:
            k = ss(u / .3) if u < 3.2 else 1 - ss((u - 3.2) / .4)
            lay = Image.new('RGBA', (900, 130), (0, 0, 0, 0)); dl_ = ImageDraw.Draw(lay)
            dl_.rounded_rectangle((6, 8, 894, 128), radius=26, fill=(0, 0, 0, 90))
            dl_.rounded_rectangle((0, 0, 888, 120), radius=26, fill=(250, 250, 252, 245), outline=(30, 30, 34), width=4)
            dl_.rounded_rectangle((22, 22, 98, 98), radius=18, fill=(230, 30, 90)); dl_.text((60, 60), '!', font=font('Bangers.ttf', 64), anchor='mm', fill=(255, 255, 255))
            dl_.text((122, 34), who_, font=font('Fredoka.ttf', 28, 700), anchor='lm', fill=(150, 28, 40))
            dl_.text((122, 80), txt_, font=font('Fredoka.ttf', 30, 600), anchor='lm', fill=(25, 25, 30))
            paste(pil, lay, int(W / 2 - 444), int(-140 + 180 * k))
    for ti in scn['titles']:
        u = t - ti['t']
        if 0 <= u < ti['d']:
            ov = Image.new('RGBA', (W, H), (10, 12, 25, int(170 * ss(u / .3)))); pil.alpha_composite(ov)
            d = ImageDraw.Draw(pil); s = ss(u / .35)
            f1 = font('Bangers.ttf', int(130 * (0.7 + .3 * s)))
            d.text((W / 2, H / 2 - 50), ti['a'], font=f1, anchor='mm', fill=(255, 214, 40), stroke_width=10, stroke_fill=(20, 20, 20))
            if u > .5: d.text((W / 2, H / 2 + 70), ti['b'], font=F_T2, anchor='mm', fill=(255, 255, 255), stroke_width=5, stroke_fill=(20, 20, 20))
    return np.array(pil.convert('RGB'))

INSA = {}
def insert_frame(scn, ins, t):
    a = INSA.setdefault((ins['t'], ins['who']), Actor(ins['who'], 960, 800, 1, 1.7)); a.emos = [(0, ins['emo'])]
    if not a.vis: a.vis.append([ins['t'], ins['t'] + ins['d']])
    fake = dict(i=-1000 - int(ins['t'] * 10), t0=ins['t'], t1=ins['t'] + ins['d'], sc=dict(bg='confesionario', confe=True), A={a.id: a},
                lines=[dict(t=ins['t'] + .15, d=ins['d'] - .25, who=a.id, txt=ins['txt'], look=None)], fxs=[], cams=[(ins['t'], 1.0, 960, 540, True)], huds=[], titles=[], darks=[], cards=[], votos=[], inserts=[])
    SC2 = SCENES; return frame_scene(fake, t)

ZC = {}
WLEN = dict(rayo=1.25, pala=2.2, machete=1.8, llave=1.5, escoba=2.2, rodillo=1.9, katana=2.5, florete=2.5, bate=2.1, sarten=1.6, paraguas=2.2, cuchillo=1.2)
WC = {}
def weapon_img(kind, L):
    L = max(20, L // 2 * 2); key = (kind, L)
    if key in WC: return WC[key]
    pf = f'{D}/armas/{kind}.png'
    if os.path.exists(pf):
        src = WC.setdefault(('src', kind), Image.open(pf).convert('RGBA'))
        h = L; w = max(2, int(src.width * h / src.height))
        sp = src.resize((w, h), Image.LANCZOS); im = Image.new('RGBA', (2 * L, 2 * L), (0, 0, 0, 0))
        im.alpha_composite(sp, (L - w // 2, L - h + int(h * .06))); WC[key] = im; return im
    k = 3; S_ = 2 * L * k; im = Image.new('RGBA', (S_, S_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx = cy = L * k; Lk = L * k; o = (16, 16, 20, 255); ow = max(3, int(Lk * .018))
    def rect(y0, y1, w0, w1, fill):
        d.polygon([(cx - w0, cy - y0), (cx + w0, cy - y0), (cx + w1, cy - y1), (cx - w1, cy - y1)], fill=fill, outline=o, width=ow)
    if kind in ('katana', 'florete', 'cuchillo'):
        hl = .30 if kind != 'cuchillo' else .38
        if kind == 'katana':
            rect(-.04 * Lk, hl * Lk, .035 * Lk, .035 * Lk, (30, 30, 36, 255))
            for q in range(5):
                yq = (.0 + q * hl / 5) * Lk; d.line((cx - .035 * Lk, cy - yq, cx + .035 * Lk, cy - yq - hl / 5 * Lk), fill=(200, 40, 50, 255), width=ow)
            d.ellipse((cx - .08 * Lk, cy - (hl + .02) * Lk, cx + .08 * Lk, cy - (hl - .02) * Lk), fill=(212, 175, 55, 255), outline=o, width=ow)
            d.polygon([(cx - .03 * Lk, cy - (hl + .02) * Lk), (cx + .03 * Lk, cy - (hl + .02) * Lk), (cx + .028 * Lk, cy - .95 * Lk), (cx - .01 * Lk, cy - 1.0 * Lk), (cx - .03 * Lk, cy - .93 * Lk)], fill=(214, 222, 232, 255), outline=o, width=ow)
            d.line((cx + .008 * Lk, cy - (hl + .04) * Lk, cx + .008 * Lk, cy - .92 * Lk), fill=(255, 255, 255, 255), width=ow)
        elif kind == 'florete':
            rect(-.04 * Lk, .2 * Lk, .03 * Lk, .03 * Lk, (40, 40, 46, 255))
            d.pieslice((cx - .1 * Lk, cy - .3 * Lk, cx + .1 * Lk, cy - .14 * Lk), 180, 360, fill=(200, 205, 215, 255), outline=o, width=ow)
            d.polygon([(cx - .012 * Lk, cy - .22 * Lk), (cx + .012 * Lk, cy - .22 * Lk), (cx + .004 * Lk, cy - 1.0 * Lk), (cx - .004 * Lk, cy - 1.0 * Lk)], fill=(225, 230, 238, 255), outline=o, width=max(2, ow // 2))
        else:
            rect(-.04 * Lk, hl * Lk, .06 * Lk, .06 * Lk, (40, 30, 26, 255))
            d.polygon([(cx - .07 * Lk, cy - hl * Lk), (cx + .08 * Lk, cy - hl * Lk), (cx + .08 * Lk, cy - .75 * Lk), (cx - .07 * Lk, cy - 1.0 * Lk)], fill=(220, 226, 236, 255), outline=o, width=ow)
    elif kind == 'bate':
        rect(-.05 * Lk, 1.0 * Lk, .04 * Lk, .1 * Lk, (176, 120, 66, 255))
        d.ellipse((cx - .1 * Lk, cy - 1.03 * Lk, cx + .1 * Lk, cy - .97 * Lk), fill=(160, 106, 56, 255), outline=o, width=ow)
        d.rectangle((cx - .055 * Lk, cy + .02 * Lk, cx + .055 * Lk, cy + .06 * Lk), fill=(30, 30, 36, 255))
    elif kind == 'sarten':
        rect(-.05 * Lk, .5 * Lk, .035 * Lk, .035 * Lk, (30, 30, 36, 255))
        d.ellipse((cx - .3 * Lk, cy - 1.05 * Lk, cx + .3 * Lk, cy - .45 * Lk), fill=(60, 62, 70, 255), outline=o, width=ow * 2)
        d.ellipse((cx - .22 * Lk, cy - .97 * Lk, cx + .22 * Lk, cy - .53 * Lk), fill=(88, 90, 100, 255))
        d.arc((cx - .18 * Lk, cy - .92 * Lk, cx + .1 * Lk, cy - .64 * Lk), 200, 280, fill=(170, 172, 182, 255), width=ow)
    elif kind == 'paraguas':
        d.arc((cx - .12 * Lk, cy - .06 * Lk, cx + .04 * Lk, cy + .1 * Lk), 0, 180, fill=(110, 70, 40, 255), width=ow * 2)
        rect(.0, .25 * Lk, .025 * Lk, .025 * Lk, (110, 70, 40, 255))
        d.polygon([(cx - .07 * Lk, cy - .25 * Lk), (cx + .07 * Lk, cy - .25 * Lk), (cx + .02 * Lk, cy - .95 * Lk), (cx - .02 * Lk, cy - .95 * Lk)], fill=(22, 22, 28, 255), outline=o, width=ow)
        d.line((cx, cy - .95 * Lk, cx, cy - 1.02 * Lk), fill=(200, 200, 210, 255), width=ow)
    w2 = int(S_ * 1.75); im = im.resize((w2, S_), Image.LANCZOS).crop(((w2 - S_) // 2, 0, (w2 - S_) // 2 + S_, S_))
    im = im.resize((2 * L, 2 * L), Image.LANCZOS); WC[key] = im; return im

ZIMG = {}
def zombie_img(id, S2, look, t):
    key = (id, S2, round(look, 1))
    if key in ZIMG: return ZIMG[key]
    h = sum(map(ord, str(id))) * 7 + len(str(id)); rnd = np.random.default_rng(h)
    SS = S2 * 2; im = Image.new('RGBA', (SS, SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    base = [(122, 170, 62), (104, 150, 52), (140, 178, 74)][h % 3]
    d.ellipse((0, 0, SS - 1, SS - 1), fill=base + (255,))
    for _ in range(4):
        cx, cy, r = rnd.uniform(.25, .75) * SS, rnd.uniform(.15, .85) * SS, rnd.uniform(.04, .08) * SS
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=tuple(int(c * .82) for c in base) + (255,))
    sh = Image.new('L', (SS, SS), 0); ImageDraw.Draw(sh).ellipse((SS * .1, SS * .14, SS * 1.15, SS * 1.2), fill=80)
    dark = Image.new('RGBA', (SS, SS), (30, 50, 10, 255)); dark.putalpha(sh.filter(ImageFilter.GaussianBlur(SS * .06)))
    im.alpha_composite(dark); m = Image.new('L', (SS, SS), 0); ImageDraw.Draw(m).ellipse((0, 0, SS - 1, SS - 1), fill=255)
    im.putalpha(ImageChops.multiply(im.getchannel('A'), m))
    d = ImageDraw.Draw(im); lw = max(4, SS // 26); O = (24, 28, 20, 255)
    d.ellipse((0, 0, SS - 1, SS - 1), outline=O, width=lw)
    lk = look * SS * .07
    for sx in (-1, 1):
        ex, ey = SS * (.5 + sx * .18) + lk, SS * .43; rw, rh = SS * .11, SS * .085
        d.ellipse((ex - rw, ey - rh, ex + rw, ey + rh), fill=(255, 222, 40, 255), outline=O, width=max(3, lw // 2))
        pr = SS * .035; d.ellipse((ex - pr + lk * .3, ey - pr * .6, ex + pr + lk * .3, ey + pr * 1.2), fill=(20, 20, 20, 255))
        x_in, x_out = ex - sx * rw * 1.1, ex + sx * rw * 1.2
        d.polygon([(x_out, ey - rh * 1.9), (x_in, ey - rh * .7), (x_in, ey - rh * 1.25), (x_out, ey - rh * 2.4)], fill=(36, 48, 18, 255))
    mx0, mx1, my = SS * .3 + lk, SS * .7 + lk, SS * .69
    d.rounded_rectangle((mx0, my - SS * .055, mx1, my + SS * .075), radius=SS * .03, fill=(70, 18, 22, 255), outline=O, width=max(3, lw // 2))
    n = 6; wdt = (mx1 - mx0) / n
    for i in range(n):
        x = mx0 + i * wdt
        d.polygon([(x + 2, my - SS * .05), (x + wdt - 2, my - SS * .05), (x + wdt / 2, my + SS * .01)], fill=(245, 240, 215, 255))
        d.polygon([(x + wdt * .5 + 2, my + SS * .07), (x + wdt * 1.5 - 2, my + SS * .07), (x + wdt, my + SS * .015)], fill=(245, 240, 215, 255)) if i < n - 1 else None
    acc = h % 4
    if acc == 1:
        d.ellipse((SS * .1, SS * .12, SS * .9, SS * .25), fill=(80, 62, 44, 255), outline=O, width=max(3, lw // 2))
        d.rounded_rectangle((SS * .3, SS * .0, SS * .7, SS * .19), radius=SS * .04, fill=(92, 72, 52, 255), outline=O, width=max(3, lw // 2))
        d.rectangle((SS * .3, SS * .13, SS * .7, SS * .17), fill=(40, 30, 24, 255))
    elif acc == 2:
        d.rounded_rectangle((SS * .16, SS * .84, SS * .84, SS * .98), radius=SS * .05, fill=(176, 38, 40, 255), outline=O, width=max(3, lw // 2))
        d.rounded_rectangle((SS * .6, SS * .88, SS * .72, SS * 1.0), radius=SS * .03, fill=(150, 30, 34, 255), outline=O, width=max(3, lw // 2))
    elif acc == 3:
        d.chord((SS * .14, -SS * .08, SS * .86, SS * .42), 180, 360, fill=(60, 70, 120, 255), outline=O, width=max(3, lw // 2))
    im = im.resize((S2, S2), Image.LANCZOS); ZIMG[key] = im; return im
SPR = {}
def sprite(name, keyw=True):
    if name not in SPR:
        im0 = Image.open(f'{D}/spr/{name}.png')
        if im0.mode == 'RGBA' and np.array(im0)[..., 3].min() < 10:
            SPR[name] = im0.crop(im0.getbbox()); return SPR[name]
        im = im0.convert('RGB'); a = np.array(im)
        bgm = ((a[..., 0] > 226) & (a[..., 1] > 226) & (a[..., 2] > 226)).astype(np.uint8)
        n, lb = cv2.connectedComponents(bgm)
        border = set(np.unique(np.concatenate([lb[0], lb[-1], lb[:, 0], lb[:, -1]]).tolist())) - {0}
        bgc = np.isin(lb, list(border))
        keep = cv2.erode((~bgc).astype(np.uint8), np.ones((3, 3), np.uint8))
        al = cv2.GaussianBlur(keep * 255, (3, 3), 0).astype(np.uint8)
        sp = Image.fromarray(np.dstack([a, al]), 'RGBA'); SPR[name] = sp.crop(sp.getbbox())
    return SPR[name]

def zombify(b, S2, t, id):
    arr = np.array(b).astype(np.float32); rgb = arr[..., :3]
    g = rgb.mean(2, keepdims=True)
    z = g * np.array([.62, .80, .55]) + rgb * .22 + np.array([18, 34, 10])
    yy, xx = np.mgrid[0:S2, 0:S2] / S2
    blot = (np.sin(xx * 23 + hash(id) % 7) * np.sin(yy * 19 + 1.3) > .82) * 22
    z = z - blot[..., None]
    arr[..., :3] = np.clip(z, 0, 255)
    return Image.fromarray(arr.astype(np.uint8))

B3D = {}
def body3d(id, S2, ph):
    """Bola que rueda: la bandera se mapea sobre una esfera y se desplaza (sensación 3D)."""
    q = int((ph % 1) * 24) / 24.0; key = (id, S2, q)
    if key in B3D: return B3D[key]
    f = Image.open(f'{D}/flags/{id}.png').convert('RGB'); fw = int(S2 * 2 * f.width / f.height)
    tex = np.array(f.resize((fw, S2), Image.LANCZOS)); tex = np.concatenate([tex, tex[:, ::-1]], 1); TW = tex.shape[1]
    yy, xx = np.mgrid[0:S2, 0:S2].astype(np.float32); nx = (xx - S2 / 2 + .5) / (S2 / 2); ny = (yy - S2 / 2 + .5) / (S2 / 2)
    rr = np.sqrt(np.clip(1 - nx ** 2 - ny ** 2, 0, 1)); lon = np.arctan2(nx, rr); lat = np.arcsin(np.clip(ny, -1, 1))
    u = ((lon / math.pi + .5) * (TW / 2) + q * TW) % TW; v = (lat / math.pi + .5) * (S2 - 1)
    a = cv2.remap(tex, u.astype(np.float32), v.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP).astype(np.float32)
    sh = .72 + .28 * rr[..., None]; hl = np.clip(1 - (((nx + .32) / .3) ** 2 + ((ny + .55) / .16) ** 2), 0, 1)[..., None] * 30
    a = np.clip(a * sh + hl, 0, 255).astype(np.uint8)
    im = Image.fromarray(a).convert('RGBA'); m = Image.new('L', (S2 * 4, S2 * 4), 0); ImageDraw.Draw(m).ellipse((0, 0, S2 * 4 - 1, S2 * 4 - 1), fill=255); im.putalpha(m.resize((S2, S2), Image.LANCZOS))
    ImageDraw.Draw(im).ellipse((0, 0, S2 - 1, S2 - 1), outline=NAVY + (255,), width=max(3, S2 // 24))
    if len(B3D) < 1500: B3D[key] = im
    return im

ALC = {}
def alien_img(id, S2, look, t):
    """Alien con forma de bola (sprite de Flow). zzc* = científico, zzj* = jefe, resto = soldado."""
    sid = str(id); nm = 'alien_jefe' if sid.startswith('zzj') else 'alien_cientifico' if sid.startswith('zzc') else 'alien_soldado'
    fl = look < -.1; key = (nm, S2, fl)
    if key in ALC: return ALC[key]
    sp = sprite(nm); k = S2 * 1.0 / max(sp.width, sp.height) * 1.12
    im = sp.resize((max(2, int(sp.width * k)), max(2, int(sp.height * k))), Image.LANCZOS)
    if fl: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    out = Image.new('RGBA', (S2, S2), (0, 0, 0, 0)); out.alpha_composite(im, ((S2 - im.width) // 2, S2 - im.height)) if im.height <= S2 else out.alpha_composite(im.crop((0, im.height - S2, im.width, im.height)), ((S2 - im.width) // 2, 0))
    ALC[key] = out; return out

PRC = {}
def prop_img(spn, w, flip=False):
    w = max(4, int(w) // 2 * 2); key = (spn, w, flip)
    if key not in PRC:
        sp = sprite(spn); im = sp.resize((w, max(2, int(sp.height * w / sp.width))), Image.LANCZOS)
        if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
        if len(PRC) > 400: PRC.clear()
        PRC[key] = im
    return PRC[key]
def glow_layer(draw_fn, blur=10, k=4):
    """Dibuja en una capa a 1/k de resolución, la difumina y la amplía (luces, haces, humo baratos)."""
    sm = Image.new('RGBA', (W // k, H // k), (0, 0, 0, 0)); draw_fn(ImageDraw.Draw(sm), k)
    if blur: sm = sm.filter(ImageFilter.GaussianBlur(blur / k))
    return sm.resize((W, H), Image.BILINEAR)
def _apos(scn, who, t, P, z, tip=False):
    if isinstance(who, (tuple, list)): return P(who[0], who[1])
    a = scn['A'].get(who)
    if a is None: return P(960, 540)
    a.sync(t); x = a.x_at(t); R = R0 * a.sc; X, Y = P(x, a.y - R * (1.1 if str(who).startswith('zz') else 1.0))
    return (X, Y)
def fx_capa(pil, scn, t, P, z, capa, names=None):
    sc = scn['sc']
    # props (sprites que se mueven: ovni, jeep, cajas, rocas, pantallas...)
    for pn, pr in scn['props'].items():
        if (pr['layer'] != capa if names is None else pn not in names) or not (pr['on'] <= t < pr['off']): continue
        x, y, s_ = _kf_at(pr['kf'], t)
        if pr['spr'] == 'ovni': y += math.sin(t * 2.4) * 10
        if pr['spr'] == 'jeep' and sc.get('bache'): y += -abs(math.sin(t * 9.0)) * sc['bache'] * .6
        im = prop_img(pr['spr'], s_ * z, pr['flip']); X, Y = P(x, y)
        if pr['spr'] == 'ovni':
            def gl(d, k, X=X, Y=Y, w=im.width):
                d.ellipse(((X - w * .55) / k, (Y + im.height * .15) / k, (X + w * .55) / k, (Y + im.height * .75) / k), fill=(120, 255, 150, 70))
            pil.alpha_composite(glow_layer(gl, 30))
        paste(pil, im, int(X - im.width / 2), int(Y - im.height / 2))
        if pr['spr'] == 'ovni':
            dd = ImageDraw.Draw(pil); n = 7
            for j in range(n):
                on = int(t * 6 + j) % 3 == 0; ang = math.pi * (j + .5) / n
                lx = X - im.width * .42 * math.cos(ang); ly = Y + im.height * .08
                if on: dd.ellipse((lx - 6, ly - 6, lx + 6, ly + 6), fill=(255, 255, 180, 255))
    if capa in ('back', 'mid'): return
    # haz tractor
    for bm in scn['beams']:
        u = t - bm['t']
        if not (0 <= u < bm['d']) or bm['prop'] not in scn['props']: continue
        x, y, s_ = _kf_at(scn['props'][bm['prop']]['kf'], t); y += math.sin(t * 2.4) * 10
        X, Y = P(x, y); _, Y1 = P(0, bm['y1']); w = s_ * z; on = min(1, u / .3, (bm['d'] - u) / .3)
        fl = .85 + .15 * math.sin(t * 40)
        def dr(d, k):
            d.polygon([((X - w * .14) / k, (Y + w * .08) / k), ((X + w * .14) / k, (Y + w * .08) / k), ((X + w * .34) / k, Y1 / k), ((X - w * .34) / k, Y1 / k)], fill=(140, 255, 160, int(110 * on * fl)))
            d.ellipse(((X - w * .34) / k, (Y1 - w * .06) / k, (X + w * .34) / k, (Y1 + w * .06) / k), fill=(180, 255, 190, int(120 * on)))
        pil.alpha_composite(glow_layer(dr, 8))
        dd = ImageDraw.Draw(pil); rr = np.random.default_rng(7)
        for j in range(26):
            ph = (rr.uniform() + u * .6) % 1; yy = Y1 + (Y + w * .1 - Y1) * ph; ww = w * (.34 - .2 * ph)
            xx = X + rr.uniform(-1, 1) * ww * .8; r_ = 3 + 3 * rr.uniform()
            dd.ellipse((xx - r_, yy - r_, xx + r_, yy + r_), fill=(220, 255, 220, int(200 * on)))
    # focos (reflectores que barren el suelo)
    for fc in scn['focos']:
        u = (t - fc['t']) / fc['d']
        if not (0 <= u < 1): continue
        xf = fc['x0'] + (fc['x1'] - fc['x0']) * (.5 - .5 * math.cos(math.pi * u)); SX, SY = P(fc['sx'], fc['sy']); FX, FY = P(xf, fc['fy'])
        def dr(d, k):
            d.polygon([(SX / k, SY / k), ((FX - 170 * z) / k, FY / k), ((FX + 170 * z) / k, FY / k)], fill=(255, 250, 200, 60))
            d.ellipse(((FX - 190 * z) / k, (FY - 45 * z) / k, (FX + 190 * z) / k, (FY + 45 * z) / k), fill=(255, 250, 210, 120))
        pil.alpha_composite(glow_layer(dr, 12))
    # láseres
    for ls in scn['lasers']:
        u = t - ls['t']
        if not (0 <= u < .55): continue
        (x0, y0) = _apos(scn, ls['src'], ls['t'], P, z); (x1, y1) = _apos(scn, ls['dst'], ls['t'] + .14, P, z)
        dx, dy = x1 - x0, y1 - y0; L = max(1, math.hypot(dx, dy))
        col = (90, 255, 110) if str(ls['src']).startswith('zz') else (255, 70, 60)
        if u < .14:
            k = u / .14; L2 = 150 * z; hx, hy = x0 + dx * k, y0 + dy * k; tx, ty = hx - dx / L * L2, hy - dy / L * L2
            def dr(d, k_, hx=hx, hy=hy, tx=tx, ty=ty): d.line([(tx / k_, ty / k_), (hx / k_, hy / k_)], fill=col + (255,), width=max(2, int(22 * z / k_)))
            pil.alpha_composite(glow_layer(dr, 10)); ImageDraw.Draw(pil).line([(tx, ty), (hx, hy)], fill=(255, 255, 255, 255), width=max(3, int(7 * z)))
        else:
            v = (u - .14) / .41
            if ls['mode'] == 'def':   # desviado: rebota hacia arriba
                hx, hy = x1 + (-dx / L) * 900 * v, y1 - 500 * v; tx, ty = hx + dx / L * 120, hy + 70
                def dr(d, k_, hx=hx, hy=hy, tx=tx, ty=ty): d.line([(tx / k_, ty / k_), (hx / k_, hy / k_)], fill=(255, 200, 60, 255), width=max(2, int(22 * z / k_)))
                pil.alpha_composite(glow_layer(dr, 10)); ImageDraw.Draw(pil).line([(tx, ty), (hx, hy)], fill=(255, 255, 240, 255), width=max(3, int(6 * z)))
            dd = ImageDraw.Draw(pil); rr = np.random.default_rng(int(ls['t'] * 100))
            for j in range(16):
                an = rr.uniform(0, 2 * math.pi); sp = rr.uniform(120, 420) * z; r2 = sp * v; px_, py_ = x1 + math.cos(an) * r2, y1 + math.sin(an) * r2 + 200 * v * v
                dd.line([(px_, py_), (px_ - math.cos(an) * 18 * z, py_ - math.sin(an) * 18 * z)], fill=(255, 240, 150, int(255 * (1 - v))), width=max(2, int(4 * z)))
            if v < .5:
                def dr(d, k_): d.ellipse(((x1 - 90 * z) / k_, (y1 - 90 * z) / k_, (x1 + 90 * z) / k_, (y1 + 90 * z) / k_), fill=col + (int(200 * (1 - 2 * v)),))
                pil.alpha_composite(glow_layer(dr, 14))
    # explosiones
    for bo in scn['booms']:
        u = t - bo['t']
        if not (0 <= u < 2.2): continue
        X, Y = P(bo['x'], bo['y']); S_ = 260 * bo['s'] * z; rr = np.random.default_rng(int(bo['t'] * 100))
        def dr(d, k_):
            for j in range(22):   # humo
                an = rr.uniform(0, 2 * math.pi); sp = rr.uniform(.3, 1.0); dl = rr.uniform(0, .3); uu = max(0, u - dl)
                if uu <= 0: continue
                cx_ = X + math.cos(an) * S_ * sp * (1 - math.exp(-uu * 3)); cy_ = Y + math.sin(an) * S_ * sp * .6 * (1 - math.exp(-uu * 3)) - 120 * z * uu
                r_ = S_ * (.25 + .35 * uu) ; g = int(70 + 40 * rr.uniform()); al = int(200 * max(0, 1 - uu / 2.0))
                d.ellipse(((cx_ - r_) / k_, (cy_ - r_) / k_, (cx_ + r_) / k_, (cy_ + r_) / k_), fill=(g, g, g + 6, al))
            if u < .7:   # bola de fuego
                v = u / .7; r_ = S_ * (.3 + .8 * v)
                for (f_, c_) in ((1.0, (255, 120, 20)), (.72, (255, 190, 40)), (.42, (255, 250, 200))):
                    d.ellipse(((X - r_ * f_) / k_, (Y - r_ * f_) / k_, (X + r_ * f_) / k_, (Y + r_ * f_) / k_), fill=c_ + (int(255 * (1 - v) ** .7),))
        pil.alpha_composite(glow_layer(dr, 6, 2))
        dd = ImageDraw.Draw(pil)
        for j in range(30):   # chispas / escombros
            an = rr.uniform(0, 2 * math.pi); sp = rr.uniform(500, 1300) * z * bo['s']; px_ = X + math.cos(an) * sp * u; py_ = Y + math.sin(an) * sp * u * .7 + 900 * u * u * z
            if u < 1.2: dd.line([(px_, py_), (px_ - math.cos(an) * 26 * z, py_ - math.sin(an) * 26 * z)], fill=(255, 200, 80, int(255 * (1 - u / 1.2))), width=max(2, int(5 * z)))
    # ambiente: humo bajo, motas de polvo, estrellas fugaces
    if sc.get('humo'):
        rr = np.random.default_rng(3)
        def dr(d, k_):
            for j in range(9):
                x0_ = rr.uniform(-300, 2200); sp = rr.uniform(15, 40); yb = rr.uniform(780, 1060); r_ = rr.uniform(160, 320)
                x_ = (x0_ + t * sp) % 2500 - 300; X_, Y_ = P(x_, yb)
                d.ellipse(((X_ - r_ * z) / k_, (Y_ - r_ * .45 * z) / k_, (X_ + r_ * z) / k_, (Y_ + r_ * .45 * z) / k_), fill=tuple(sc['humo']) + (55,))
        pil.alpha_composite(glow_layer(dr, 30, 6))
    if sc.get('motas'):
        dd = ImageDraw.Draw(pil); rr = np.random.default_rng(5)
        for j in range(40):
            x_ = (rr.uniform(0, W) + t * rr.uniform(-20, 20)) % W; y_ = (rr.uniform(0, H) - t * rr.uniform(5, 25)) % H; r_ = rr.uniform(1, 3)
            dd.ellipse((x_ - r_, y_ - r_, x_ + r_, y_ + r_), fill=tuple(sc['motas']) + (int(120 + 100 * math.sin(t * 2 + j)),))

def paste(dst, src, x, y):
    x0, y0 = max(0, x), max(0, y); x1, y1 = min(W, x + src.width), min(H, y + src.height)
    if x1 <= x0 or y1 <= y0: return
    dst.alpha_composite(src.crop((x0 - x, y0 - y, x1 - x, y1 - y)), (x0, y0))

if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'info': print('duración', round(DUR, 1), 's'); [print(s['i'], s['sc']['bg'], round(s['t0'], 1), round(s['t1'], 1)) for s in SCENES]
    elif mode == 'stills':
        for tt in [float(v) for v in sys.argv[2].split(',')]: Image.fromarray(frame(tt)).save(f'{D}/st_{tt:06.1f}.jpg', quality=88)
    elif mode == 'render':
        part, nparts = int(sys.argv[2]), int(sys.argv[3]); N = int(DUR * FPS); a, b = N * part // nparts, N * (part + 1) // nparts
        p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                              '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', os.path.join(os.environ.get('OUT', D + '/parts'), f'part_{part:03d}.mp4')], stdin=subprocess.PIPE)
        for fi in range(a, b):
            p.stdin.write(frame(fi / FPS).tobytes())
            if (fi - a) % 300 == 0: print(part, fi - a, b - a, flush=True)
        p.stdin.close(); p.wait(); print('ok', part)
