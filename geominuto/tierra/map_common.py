# -*- coding: utf-8 -*-
import math, random
from timeline import Scene
from engine import POSE, HOME, NEMO, CH
import common

ALL = ['EU', 'AS', 'AF', 'NA', 'SA', 'OC', 'AN']
WIDE = (0, 0, 0.53)
TABLE = (-250, -260)
ATL = (-300, -300)
C1 = [(-250, -900), (-320, -560), (-270, -250), (-290, 100), (-330, 420), (-520, 700), (-800, 640), NEMO]
C2 = [(-1750, -700), (-1520, -350), (-1460, 0), (-1260, 300), NEMO]
C3 = [(700, 200), (650, 450), (300, 600), (-300, 650), (-800, 620), NEMO]
CRASH = (-300, -560)
SA_DRIFT = (-650, 125)
FINAL = {'EU': (230, -600), 'NA': (-640, -540), 'AS': (900, -560), 'AF': (90, -150), 'SA': (-430, 60), 'OC': (1215, 300), 'AN': (300, 700)}
PANGEA = {'NA': (-180, -470), 'EU': (240, -560), 'AS': (780, -520), 'AF': (110, -160), 'SA': (-260, 80), 'OC': (620, 260), 'AN': (180, 470)}

def new(name, **kw):
    S = Scene(name, tts=common.TTS, **kw)
    S.wide = WIDE
    return S

def home(S, scale=1.0, skip=(), **over):
    for k in ALL:
        if k in skip: continue
        x, y = HOME[k]
        S.place(k, x, y, scale)
    for k, v in over.items():
        S.place(k, *v)

def place_set(S, pos, skip=()):
    for k, (x, y) in pos.items():
        if k in skip: continue
        S.place(k, x, y, 1.0)

def part(S, n, title):
    S.hud('part', 'PARTE %d|%s' % (n, title))

def cracks_base(S, which=('c1',)):
    if 'c1' in which: S.crack('c1', C1, dur=0.01, at=0, width=34)
    if 'c2' in which: S.crack('c2', C2, dur=0.01, at=0, width=48)
    if 'c3' in which: S.crack('c3', C3, dur=0.01, at=0, width=30)

def web(S, at=0, dur=0.01, w=30, center=CRASH):
    rnd = random.Random(8)
    for i in range(7):
        a = i * 2 * math.pi / 7 + 0.3
        pts = [center]
        for j in range(1, 5):
            r = j * 260
            pts.append((center[0] + math.cos(a + rnd.uniform(-0.15, 0.15)) * r, center[1] + math.sin(a + rnd.uniform(-0.15, 0.15)) * r * 0.8))
        S.crack('w%d' % i, pts, dur=dur, at=at + (i * 0.06 if dur > 0.05 else 0), width=w)

def face(who, z=None):
    """cámara sobre la cara de alguien"""
    x, y = HOME[who]
    E = CH[who]['eye'] * 1.45
    return (x, y + E * 0.4, z or min(1.9, 95.0 / E))

def mech(S, x=None, y=None, timer=None, lit=6, glyph=1, spin=1.0, scale=0.6, alpha=0.6, pool=True):
    x = NEMO[0] if x is None else x; y = NEMO[1] if y is None else y
    S.prop('mech', 'mech', x, y, scale=scale, layer=0, alpha=alpha)
    S.set('mech', 'lit', lit); S.set('mech', 'timer', timer); S.set('mech', 'glyph', glyph); S.set('mech', 'spin', spin)
    if pool: S.prop('pool', 'pool', x, y, scale=scale * 1.1, layer=0)
