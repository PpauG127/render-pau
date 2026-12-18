# -*- coding: utf-8 -*-
"""Motor de dibujo: continentes-personaje, fondos, props, efectos y UI estilo Geominuto/Rodear."""
import json, math, random, os
HERE = os.path.dirname(os.path.abspath(__file__))
import cairocffi as cairo
import numpy as np

W, H = 1920, 1080
FPS = 30

def hexc(h, a=1.0):
    h = h.lstrip('#')
    return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)

def mix(c1, c2, k):
    return tuple(c1[i] * (1 - k) + c2[i] * k for i in range(4))

INK = hexc('#17181c')
OCEAN = hexc('#123e57')
OCEAN2 = hexc('#1b536c')
WHITE = hexc('#ffffff')
TEAL = hexc('#23bab1')
RED = hexc('#e0333c')
YEL = hexc('#f7c325')
BLUSH = hexc('#ff7f9e', 0.45)

GEO = json.load(open(os.path.join(HERE, 'worldmap.json')))
NEMO = tuple(GEO['NEMO'])
HOME_SET = None

CH = {
 'EU': dict(name='EUROPA', geo='EU', color='#3D6FE3', face=(280, -600), sub='El estratega', eye=38, acc='glasses', lash=False,
            sh=[(-200, 40), (110, 40)], hips=[(-25, 95), (25, 95)]),
 'AS': dict(name='ASIA', geo='AS', color='#EF4B4B', face=(930, -560), sub='El inventor', eye=68, acc='goggles', lash=False,
            sh=[(-420, 70), (240, 70)], hips=[(-50, 330), (60, 330)]),
 'AF': dict(name='ÁFRICA', geo='AF', color='#F5A524', face=(90, -150), sub='El aventurero', eye=60, acc='bandana', lash=False,
            sh=[(-190, 60), (300, 60)], hips=[(70, 500), (125, 500)]),
 'NA': dict(name='AMÉRICA DEL NORTE', geo='NA', color='#8B5CF6', face=(-760, -540), sub='El competidor', eye=62, acc='medal', lash=False,
            sh=[(-300, 60), (120, 60)], hips=[(-50, 290), (50, 300)]),
 'SA': dict(name='AMÉRICA DEL SUR', geo='SA', color='#4CBF4F', face=(-560, 95), sub='La imprevisible', eye=50, acc='crystal', lash=True,
            sh=[(-170, 50), (150, 50)], hips=[(-80, 480), (-40, 490)]),
 'OC': dict(name='OCEANÍA', geo='OC', color='#1FC8C1', face=(1310, 300), sub='La que pasa de todo', eye=46, acc='shades', lash=True,
            sh=[(-150, 40), (140, 40)], hips=[(-40, 140), (50, 140)]),
 'AN': dict(name='ANTÁRTIDA', geo='AN', color='#EAF6FF', face=(300, 815), sub='El misterioso', eye=40, acc='scarf', lash=False,
            sh=[(-300, 20), (260, 20)], hips=[(-40, 70), (40, 70)]),
}
HOME = {k: v['face'] for k, v in CH.items()}
CAMZ = 1.0
SHADE = {'AN': '#a9cde6'}

_path_cache = {}

def body_path(ctx, key):
    """append the continent body path (char coords, face at origin)."""
    g = GEO[CH[key]['geo']]
    fx, fy = CH[key]['face']
    for p in g['polys']:
        ctx.move_to(p[0][0] - fx, p[0][1] - fy)
        for q in p[1:]:
            ctx.line_to(q[0] - fx, q[1] - fy)
        ctx.close_path()

def get_path(key):
    if key not in _path_cache:
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 4, 4)
        c = cairo.Context(s)
        body_path(c, key)
        _path_cache[key] = c.copy_path()
    return _path_cache[key]

def body_bbox(key):
    g = GEO[CH[key]['geo']]
    fx, fy = CH[key]['face']
    b = g['bbox']
    return (b[0] - fx, b[1] - fy, b[2] - fx, b[3] - fy)

# ------------------------------------------------------------------ emociones
# brow: (angle_deg inner-up positive, raise px), lid: (top lid 0..1, slant), mouth kind
EMO = {
 'neutral':   dict(brow=(0, 0),    lid=0.0,  slant=0,   mouth='smile', blush=1),
 'happy':     dict(brow=(-8, 6),   lid=0.0,  slant=0,   mouth='grin', blush=1.3),
 'laugh':     dict(brow=(-10, 8),  lid=0.55, slant=0,   mouth='laugh', blush=1.5, squint=True),
 'angry':     dict(brow=(26, -6),  lid=0.25, slant=0.35, mouth='frown', blush=0.4),
 'furious':   dict(brow=(34, -10), lid=0.3,  slant=0.45, mouth='shout', blush=0.2),
 'scared':    dict(brow=(-24, 10), lid=0.0,  slant=0,   mouth='wavy', blush=0, small_pupil=True, sweat=True),
 'surprised': dict(brow=(-6, 16),  lid=0.0,  slant=0,   mouth='o', blush=0.6, small_pupil=True),
 'shocked':   dict(brow=(-14, 20), lid=0.0,  slant=0,   mouth='bigo', blush=0, small_pupil=True),
 'smug':      dict(brow=(10, 0),   lid=0.48, slant=0,   mouth='smirk', blush=1),
 'sad':       dict(brow=(-22, 4),  lid=0.3,  slant=-0.25, mouth='frown', blush=0.6),
 'thinking':  dict(brow=(12, 4),   lid=0.2,  slant=0,   mouth='flat', blush=0.6, asym=True),
 'annoyed':   dict(brow=(14, -2),  lid=0.5,  slant=0.1, mouth='flat', blush=0.3),
 'determined':dict(brow=(18, -4),  lid=0.15, slant=0.2, mouth='grit', blush=0.6),
 'worried':   dict(brow=(-18, 6),  lid=0.1,  slant=-0.1, mouth='wavy', blush=0.3, sweat=True),
 'sleepy':    dict(brow=(-4, 0),   lid=0.62, slant=0,   mouth='flat', blush=0.8),
 'mystery':   dict(brow=(6, -2),   lid=0.45, slant=0.05, mouth='flat', blush=0),
 'guilty':    dict(brow=(-20, 4),  lid=0.2,  slant=-0.2, mouth='wavy', blush=1.6, sweat=True),
 'dizzy':     dict(brow=(-10, 6),  lid=0.0,  slant=0,   mouth='wavy', blush=0.8, spiral=True),
 'proud':     dict(brow=(-6, 8),   lid=0.35, slant=0,   mouth='grin', blush=1.2),
 'tired':     dict(brow=(-14, 2),  lid=0.45, slant=-0.1, mouth='o', blush=0.8, sweat=True),
 'excited':   dict(brow=(-12, 12), lid=0.0,  slant=0,   mouth='grin', blush=1.6, sparkle=True),
}

# ------------------------------------------------------------------ poses de brazos (aL,bL,aR,bR) grados; 90 = abajo
POSE = {
 'idle':    (115, 25, 65, -25),
 'arms_up': (225, -20, -45, 20),
 'panic':   (210, 40, -30, -40),
 'hips':    (150, -125, 30, 125),
 'point':   (115, 25, 0, 0),      # brazo derecho apunta (se reorienta con target)
 'pointL':  (180, 0, 65, -25),
 'pointR':  (115, 25, 0, 0),
 'holdL':   (225, 30, 65, -25),
 'presentL':(195, 10, 65, -25),
 'wave':    (115, 25, -60, -40),
 'think':   (115, 25, 140, 115),
 'shrug':   (170, -80, 10, 80),
 'pull':    (175, 10, 5, -10),
 'pullL':   (180, -20, 180, -40),
 'pullR':   (0, 20, 0, 40),
 'hold':    (230, 30, -50, -30),
 'holdR':   (115, 25, -40, -20),
 'cross':   (60, 120, 120, -120),
 'facepalm':(115, 25, 160, 120),
 'run':     (150, 60, 30, -60),
 'present': (115, 25, -20, -10),
 'grab':    (200, 30, -20, -30),
 'dig':     (60, 40, 120, -40),
 'swim':    (190, 0, -10, 0),
 'tired':   (100, 10, 80, -10),
}

def ease(k, kind='io'):
    k = max(0.0, min(1.0, k))
    if kind == 'lin':
        return k
    if kind == 'in':
        return k * k * k
    if kind == 'out':
        return 1 - (1 - k) ** 3
    if kind == 'back':
        c1 = 1.70158; c3 = c1 + 1
        return 1 + c3 * (k - 1) ** 3 + c1 * (k - 1) ** 2
    if kind == 'elastic':
        if k == 0 or k == 1: return k
        return 2 ** (-10 * k) * math.sin((k * 10 - 0.75) * (2 * math.pi) / 3) + 1
    # in-out cubic
    return 4 * k * k * k if k < 0.5 else 1 - (-2 * k + 2) ** 3 / 2

def rrect(c, x, y, w, h, r):
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    c.close_path()

def setc(c, col):
    c.set_source_rgba(*col)

# ================================================================== personaje
def draw_character(c, key, st, t):
    """st: dict con x,y,scale,rot,expr,look(lx,ly),mouth(0..1),blink(0..1),
    arms(aL,bL,aR,bR),walk(phase or None),sx,sy,alpha,crystal(bool),hold(prop or None)"""
    cfg = CH[key]
    col = hexc(cfg['color'])
    shade = hexc(SHADE.get(key, '#000000')) if key in SHADE else mix(col, hexc('#000000'), 0.28)
    light = mix(col, hexc('#ffffff'), 0.35)
    sc = st.get('scale', 1.0) * cfg.get('base', 1.0)
    alpha = st.get('alpha', 1.0)
    if alpha <= 0.01 or sc <= 0.001:
        return
    emo = EMO.get(st.get('expr', 'neutral'), EMO['neutral'])
    c.save()
    c.translate(st['x'], st['y'])
    c.rotate(math.radians(st.get('rot', 0)))
    c.scale(sc * st.get('sx', 1.0), sc * st.get('sy', 1.0))
    if st.get('flip'):
        c.scale(-1, 1)
    if alpha < 1:
        c.push_group()
    path = get_path(key)
    walk = st.get('walk')
    # ---- piernas (detrás del cuerpo)
    hips = cfg['hips']
    fe = cfg['eye'] / 30.0
    legl = 62 * fe
    for i, (hx, hy) in enumerate(hips):
        ph = 0
        if walk is not None:
            ph = walk + (math.pi if i else 0)
        swing = math.sin(ph) * 16 * fe if walk is not None else (-6 if i == 0 else 6) * fe
        lift = max(0, math.cos(ph)) * 10 * fe if walk is not None else 0
        fx_, fy_ = hx + swing, hy + legl - lift
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(hx, hy - 10 * fe); c.line_to(fx_, fy_)
        setc(c, INK); c.set_line_width(11 * fe); c.stroke()
        c.save(); c.translate(fx_ + (9 if i else -9) * fe, fy_ + 2 * fe)
        c.scale(1.0, 0.55); c.arc(0, 0, 20 * fe, 0, 2 * math.pi); c.restore()
        setc(c, INK); c.fill()
    # ---- sombra + halo costero
    c.save(); c.translate(9 / max(CAMZ, .3), 13 / max(CAMZ, .3)); c.append_path(path)
    c.set_source_rgba(0, 0, 0, 0.22); c.fill(); c.restore()
    c.append_path(path)
    c.set_source_rgba(0.43, 0.68, 0.76, 0.55); c.set_line_width(max(14, 12 / max(CAMZ, 0.05)) / max(sc, 0.3)); c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.stroke()
    # ---- cuerpo
    c.append_path(path)
    c.save(); c.clip_preserve(); c.new_path()
    bb = body_bbox(key)
    setc(c, shade); c.rectangle(bb[0] - 10, bb[1] - 10, bb[2] - bb[0] + 20, bb[3] - bb[1] + 20); c.fill()
    c.save(); c.translate(-5 / max(CAMZ, .3), -7 / max(CAMZ, .3)); c.append_path(path); setc(c, col); c.fill(); c.restore()
    # brillo superior
    c.save(); c.translate(-14, -16); c.append_path(path); c.restore()
    c.save(); c.translate(-6, -8); c.append_path(path); c.restore()
    c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    c.set_source_rgba(1, 1, 1, 0.0); c.new_path()
    # textura de identidad
    draw_identity(c, key, bb, col, t)
    # grietas internas
    for cr in st.get('cracks', []):
        draw_body_crack(c, cr)
    c.restore()
    c.append_path(path)
    setc(c, INK); c.set_line_width(max(4.0, 3.2 / max(CAMZ, 0.05)) / max(sc, 0.3)); c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.stroke()
    # ---- cara
    draw_face(c, key, st, emo, t)
    # ---- brazos
    draw_arms(c, key, st, t)
    if alpha < 1:
        c.pop_group_to_source(); c.paint_with_alpha(alpha)
    c.restore()

def draw_identity(c, key, bb, col, t):
    x0, y0, x1, y1 = bb
    lt = mix(col, hexc('#ffffff'), 0.5)
    dk = mix(col, hexc('#000000'), 0.4)
    if key == 'EU':      # cuadrícula de planificador
        c.set_source_rgba(1, 1, 1, 0.09); c.set_line_width(2)
        for x in range(int(x0), int(x1), 34):
            c.move_to(x, y0); c.line_to(x, y1)
        for y in range(int(y0), int(y1), 34):
            c.move_to(x0, y); c.line_to(x1, y)
        c.stroke()
    elif key == 'AS':    # circuitos
        rnd = random.Random(3)
        c.set_source_rgba(1, 1, 1, 0.13); c.set_line_width(3)
        for i in range(28):
            x = rnd.uniform(x0, x1); y = rnd.uniform(y0, y1)
            c.move_to(x, y); l = rnd.uniform(25, 60)
            c.line_to(x + l, y); c.line_to(x + l + 14, y + 14 * rnd.choice([-1, 1]))
            c.stroke()
            c.arc(x, y, 4, 0, 6.3); c.fill()
    elif key == 'AF':    # dunas / ondas
        c.set_source_rgba(1, 1, 1, 0.12); c.set_line_width(5)
        for y in range(int(y0), int(y1), 42):
            c.move_to(x0, y)
            for x in range(int(x0), int(x1), 30):
                c.curve_to(x + 8, y - 9, x + 22, y - 9, x + 30, y)
            c.stroke()
    elif key == 'NA':    # estrellas de trofeo
        rnd = random.Random(5)
        c.set_source_rgba(1, 1, 1, 0.12)
        for i in range(22):
            star(c, rnd.uniform(x0, x1), rnd.uniform(y0, y1), 9, 4)
            c.fill()
    elif key == 'SA':    # hojas / confeti
        rnd = random.Random(7)
        for i in range(34):
            c.set_source_rgba(1, 1, 1, 0.12)
            x = rnd.uniform(x0, x1); y = rnd.uniform(y0, y1)
            c.save(); c.translate(x, y); c.rotate(rnd.uniform(0, 6)); c.scale(1, 0.45)
            c.arc(0, 0, 11, 0, 6.3); c.restore(); c.fill()
    elif key == 'OC':    # olas
        c.set_source_rgba(1, 1, 1, 0.14); c.set_line_width(4)
        for y in range(int(y0), int(y1), 30):
            for x in range(int(x0) + (y // 30 % 2) * 30, int(x1), 60):
                c.arc(x, y, 12, math.pi, 2 * math.pi); c.stroke()
    elif key == 'AN':    # cristales de hielo
        rnd = random.Random(9)
        c.set_source_rgba(0.55, 0.78, 0.92, 0.35); c.set_line_width(2.5)
        for i in range(26):
            x = rnd.uniform(x0, x1); y = rnd.uniform(y0, y1); r = rnd.uniform(5, 11)
            for k in range(3):
                a = k * math.pi / 3
                c.move_to(x - r * math.cos(a), y - r * math.sin(a)); c.line_to(x + r * math.cos(a), y + r * math.sin(a))
            c.stroke()

def draw_body_crack(c, cr):
    pts, k = cr
    n = max(2, int(len(pts) * k))
    if k <= 0: return
    c.move_to(*pts[0])
    for p in pts[1:n]:
        c.line_to(*p)
    c.set_source_rgba(0.05, 0.05, 0.07, 0.9); c.set_line_width(7); c.set_line_join(cairo.LINE_JOIN_MITER); c.stroke()
    c.move_to(*pts[0])
    for p in pts[1:n]:
        c.line_to(*p)
    c.set_source_rgba(1, 0.6, 0.25, 0.9); c.set_line_width(2.2); c.stroke()

def star(c, x, y, r1, r2, n=5, rot=-math.pi / 2):
    for i in range(2 * n):
        r = r1 if i % 2 == 0 else r2
        a = rot + i * math.pi / n
        if i == 0: c.move_to(x + r * math.cos(a), y + r * math.sin(a))
        else: c.line_to(x + r * math.cos(a), y + r * math.sin(a))
    c.close_path()

def draw_face(c, key, st, emo, t):
    cfg = CH[key]
    c.save(); f = cfg['eye'] / 30.0
    tilt = st.get('tilt', 0.0)
    if tilt: c.rotate(math.radians(tilt))
    c.scale(f, f)
    st = dict(st); st['_E'] = 30.0
    E = 30.0 * 1.45
    EW, EH = E * 0.82, E
    gap = EW * 1.18
    col = hexc(cfg['color'])
    lx, ly = st.get('look', (0, 0))
    blink = st.get('blink', 0)
    lidk = max(emo['lid'], blink)
    if st.get('lid') is not None:
        lidk = max(st['lid'], blink)
    slant = emo['slant']
    # blush
    if emo.get('blush', 1) > 0 and key != 'AN':
        c.set_source_rgba(1, 0.5, 0.62, 0.42 * min(1, emo['blush']))
        for sx in (-1, 1):
            c.save(); c.translate(sx * (gap + EW * 0.55), EH * 0.85); c.scale(1, 0.55)
            c.arc(0, 0, EW * 0.62, 0, 6.3); c.restore(); c.fill()
    elif key == 'AN':
        c.set_source_rgba(0.55, 0.75, 0.95, 0.5)
        for sx in (-1, 1):
            c.save(); c.translate(sx * (gap + EW * 0.55), EH * 0.85); c.scale(1, 0.55)
            c.arc(0, 0, EW * 0.55, 0, 6.3); c.restore(); c.fill()
    for side in (-1, 1):
        ex = side * gap
        c.save(); c.translate(ex, 0)
        # ojo
        c.save(); c.scale(EW, EH); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
        setc(c, WHITE); c.fill_preserve(); setc(c, INK); c.set_line_width(4.2); c.stroke()
        # pupila
        if emo.get('spiral'):
            c.set_line_width(3); setc(c, INK)
            for i in range(28):
                a = i * 0.45 + t * 6 * side; r = i * 0.55
                (c.move_to if i == 0 else c.line_to)(r * math.cos(a), r * math.sin(a))
            c.stroke()
        else:
            pr = EW * (0.42 if emo.get('small_pupil') else 0.6)
            px, py = lx * EW * 0.38, ly * EH * 0.4 + EH * 0.08
            c.save(); c.scale(EW, EH); c.arc(0, 0, 0.96, 0, 2 * math.pi); c.restore(); c.clip()
            c.arc(px, py, pr, 0, 2 * math.pi); setc(c, INK); c.fill()
            c.arc(px - pr * 0.32, py - pr * 0.38, pr * 0.3, 0, 6.3); setc(c, WHITE); c.fill()
            c.arc(px + pr * 0.3, py + pr * 0.28, pr * 0.13, 0, 6.3); c.fill()
            # párpado
            if lidk > 0.01:
                top = -EH - 2
                ylid = -EH + 2 * EH * lidk
                sl = slant * EH * side * -1  # interior (hacia el centro) más bajo si slant>0
                c.move_to(-EW - 2, top); c.line_to(EW + 2, top)
                c.line_to(EW + 2, ylid - sl); c.line_to(-EW - 2, ylid + sl); c.close_path()
                setc(c, col if key != 'AN' else hexc('#dbeefa')); c.fill()
                c.move_to(-EW - 2, ylid + sl); c.line_to(EW + 2, ylid - sl)
                setc(c, INK); c.set_line_width(4); c.stroke()
            c.reset_clip()
            c.save(); c.scale(EW, EH); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
            setc(c, INK); c.set_line_width(4.2); c.stroke()
        # pestañas
        if cfg.get('lash'):
            c.set_line_width(3.5); setc(c, INK); c.set_line_cap(cairo.LINE_CAP_ROUND)
            for k in range(3):
                a = math.radians(-120 + k * 22) if side < 0 else math.radians(-60 - k * 22)
                x0 = EW * math.cos(a); y0 = EH * math.sin(a)
                c.move_to(x0, y0); c.line_to(x0 * 1.3, y0 * 1.22); c.stroke()
        # ceja
        ang, rise = emo['brow']
        if emo.get('asym') and side > 0:
            ang, rise = -ang, rise + 8
        by = -EH - 12 - rise - st.get('mouth', 0) * 7
        c.save(); c.translate(0, by); c.rotate(math.radians(ang) * -side)
        c.move_to(-EW * 0.8, 3); c.curve_to(-EW * 0.3, -5, EW * 0.3, -5, EW * 0.8, 3)
        setc(c, INK); c.set_line_width(7); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
        c.restore()
        c.restore()
    # boca
    mo = st.get('mouth', 0.0)
    my = EH + EH * 0.55
    draw_mouth(c, emo['mouth'], mo, my, EW, key, st)
    if emo.get('sweat') and key != 'AN':
        x = gap + EW * 1.25; y = -EH * 0.9 + (t * 20 % 10)
        c.move_to(x, y - 14); c.curve_to(x + 9, y, x + 9, y + 10, x, y + 10); c.curve_to(x - 9, y + 10, x - 9, y, x, y - 14)
        c.set_source_rgba(0.6, 0.85, 1, 1); c.fill_preserve(); setc(c, INK); c.set_line_width(2.5); c.stroke()
    draw_accessory(c, key, st, EW, EH, gap, t)
    c.restore()

def draw_mouth(c, kind, mo, my, EW, key, st):
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    w = EW * 0.85
    if key == 'AN' and st.get('scarf_up', True):
        return  # la bufanda tapa la boca
    open_ = mo
    if kind in ('bigo', 'shout') : open_ = max(open_, 0.75)
    if kind in ('o',): open_ = max(open_, 0.45)
    if kind == 'laugh': open_ = max(open_, 0.6)
    if open_ > 0.08:
        h = EW * (0.25 + 0.85 * open_)
        ww = w * (0.75 if kind in ('o', 'bigo') else 1.0)
        c.save(); c.translate(0, my)
        if kind in ('frown', 'angry'):
            c.move_to(-ww, h * 0.3); c.curve_to(-ww * 0.6, -h * 0.9, ww * 0.6, -h * 0.9, ww, h * 0.3)
            c.curve_to(ww * 0.5, h * 0.4, -ww * 0.5, h * 0.4, -ww, h * 0.3)
        elif kind in ('o', 'bigo', 'wavy'):
            c.save(); c.scale(ww * 0.7, h * 0.6); c.arc(0, 0, 1, 0, 6.3); c.restore()
        else:
            c.move_to(-ww, -h * 0.15); c.curve_to(-ww * 0.5, -h * 0.25, ww * 0.5, -h * 0.25, ww, -h * 0.15)
            c.curve_to(ww * 0.8, h * 0.95, -ww * 0.8, h * 0.95, -ww, -h * 0.15)
        c.close_path()
        setc(c, hexc('#3a0d14')); c.fill_preserve()
        c.save(); c.clip()
        c.save(); c.translate(0, h * 0.55); c.scale(ww * 0.6, h * 0.4); c.arc(0, 0, 1, 0, 6.3); c.restore()
        setc(c, hexc('#ff5d73')); c.fill()
        if kind in ('grin', 'laugh', 'smile', 'shout', 'grit'):
            c.rectangle(-ww, -h, 2 * ww, h * 0.62); setc(c, WHITE); c.fill()
        c.restore()
        c.save(); c.scale(1, 1)
        setc(c, INK); c.set_line_width(4); c.stroke() if False else None
        c.restore()
        # contorno
        if kind in ('frown', 'angry'):
            c.move_to(-ww, h * 0.3); c.curve_to(-ww * 0.6, -h * 0.9, ww * 0.6, -h * 0.9, ww, h * 0.3)
            c.curve_to(ww * 0.5, h * 0.4, -ww * 0.5, h * 0.4, -ww, h * 0.3)
        elif kind in ('o', 'bigo', 'wavy'):
            c.save(); c.scale(ww * 0.7, h * 0.6); c.arc(0, 0, 1, 0, 6.3); c.restore()
        else:
            c.move_to(-ww, -h * 0.15); c.curve_to(-ww * 0.5, -h * 0.25, ww * 0.5, -h * 0.25, ww, -h * 0.15)
            c.curve_to(ww * 0.8, h * 0.95, -ww * 0.8, h * 0.95, -ww, -h * 0.15)
        c.close_path(); setc(c, INK); c.set_line_width(4); c.stroke()
        c.restore()
        return
    c.save(); c.translate(0, my)
    setc(c, INK); c.set_line_width(5)
    if kind in ('smile', 'grin', 'proud'):
        c.move_to(-w * 0.7, -4); c.curve_to(-w * 0.3, 8, w * 0.3, 8, w * 0.7, -4); c.stroke()
    elif kind == 'smirk':
        c.move_to(-w * 0.6, 2); c.curve_to(-w * 0.1, 6, w * 0.4, 2, w * 0.75, -8); c.stroke()
    elif kind in ('frown', 'sad'):
        c.move_to(-w * 0.6, 6); c.curve_to(-w * 0.3, -6, w * 0.3, -6, w * 0.6, 6); c.stroke()
    elif kind == 'flat':
        c.move_to(-w * 0.5, 0); c.line_to(w * 0.5, 0); c.stroke()
    elif kind == 'wavy':
        c.move_to(-w * 0.7, 0)
        for i in range(4):
            x = -w * 0.7 + (i + 1) * w * 0.35
            c.line_to(x, -5 if i % 2 == 0 else 5)
        c.stroke()
    elif kind == 'grit':
        c.rectangle(-w * 0.6, -7, w * 1.2, 14); setc(c, WHITE); c.fill_preserve(); setc(c, INK); c.set_line_width(4); c.stroke()
        c.move_to(-w * 0.2, -7); c.line_to(-w * 0.2, 7); c.move_to(w * 0.2, -7); c.line_to(w * 0.2, 7); c.stroke()
    else:
        c.move_to(-w * 0.6, -4); c.curve_to(-w * 0.3, 8, w * 0.3, 8, w * 0.6, -4); c.stroke()
    c.restore()

def crystal_shape(c, x, y, r, rot=0):
    for i in range(6):
        a = rot + i * math.pi / 3 + math.pi / 6
        (c.move_to if i == 0 else c.line_to)(x + r * math.cos(a), y + r * math.sin(a))
    c.close_path()

def draw_crystal(c, x, y, r, t, glow=0.0, rot=0):
    if glow > 0:
        for k in range(5, 0, -1):
            c.arc(x, y, r * (1 + k * 0.45 * glow), 0, 6.3)
            c.set_source_rgba(0.45, 0.85, 1, 0.07 * glow); c.fill()
    crystal_shape(c, x, y, r, rot)
    c.set_source_rgba(0.62, 0.9, 1, 1); c.fill_preserve(); setc(c, INK); c.set_line_width(3.5); c.stroke()
    crystal_shape(c, x - r * 0.15, y - r * 0.15, r * 0.5, rot)
    c.set_source_rgba(1, 1, 1, 0.75); c.fill()
    s = 0.5 + 0.5 * math.sin(t * 5)
    star(c, x + r * 0.55, y - r * 0.6, r * 0.35 * s + 1, r * 0.08, 4, 0); setc(c, WHITE); c.fill()

def draw_accessory(c, key, st, EW, EH, gap, t):
    acc = CH[key]['acc']
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    if key == 'EU':  # gafas redondas
        c.set_line_width(4.5); setc(c, INK)
        for s in (-1, 1):
            c.arc(s * gap, 0, EW + 7, 0, 6.3); c.stroke()
        c.move_to(-gap + EW + 7, -4); c.curve_to(-6, -12, 6, -12, gap - EW - 7, -4); c.stroke()
    elif key == 'AS':  # gafas de inventor en la frente
        y = -EH - 44
        c.rectangle(-gap - EW - 14, y - 7, 2 * (gap + EW + 14), 14); setc(c, hexc('#3b3f4a')); c.fill()
        for s in (-1, 1):
            c.arc(s * gap * 0.9, y, 21, 0, 6.3); setc(c, hexc('#ffd43b')); c.fill_preserve()
            setc(c, INK); c.set_line_width(4); c.stroke()
            c.arc(s * gap * 0.9, y, 13, 0, 6.3); c.set_source_rgba(0.55, 0.85, 1, 1); c.fill_preserve(); setc(c, INK); c.set_line_width(3); c.stroke()
            c.arc(s * gap * 0.9 - 4, y - 4, 4, 0, 6.3); setc(c, WHITE); c.fill()
    elif key == 'AF':  # pañuelo / cinta roja de aventurero
        y = -EH - 38
        c.move_to(-gap - EW - 20, y + 6); c.curve_to(-20, y - 10, 20, y - 10, gap + EW + 20, y + 6)
        c.line_to(gap + EW + 20, y + 24); c.curve_to(20, y + 8, -20, y + 8, -gap - EW - 20, y + 24); c.close_path()
        setc(c, hexc('#d63a2f')); c.fill_preserve(); setc(c, INK); c.set_line_width(4); c.stroke()
        wv = math.sin(t * 6) * 6
        x0 = gap + EW + 18
        for k, dy in ((0, 0), (1, 14)):
            c.move_to(x0, y + 10 + dy * 0.5); c.curve_to(x0 + 20, y + 4 + dy + wv, x0 + 34, y + 14 + dy - wv, x0 + 50, y + 8 + dy + wv)
            c.line_to(x0 + 44, y + 22 + dy); c.curve_to(x0 + 30, y + 26 + dy, x0 + 16, y + 20 + dy, x0, y + 20)
            c.close_path(); setc(c, hexc('#d63a2f')); c.fill_preserve(); setc(c, INK); c.set_line_width(3.5); c.stroke()
        for k in range(5):
            c.arc(-gap + k * gap * 0.5, y + 8, 3, 0, 6.3)
        setc(c, hexc('#ffe0a6')); c.fill()
    elif key == 'NA':  # medalla de oro
        y = EH + 80
        c.move_to(-26, EH + 40); c.line_to(-10, y - 18); c.line_to(10, y - 18); c.line_to(26, EH + 40)
        c.line_to(12, EH + 40); c.line_to(0, y - 30); c.line_to(-12, EH + 40); c.close_path()
        setc(c, hexc('#e03131')); c.fill_preserve(); setc(c, INK); c.set_line_width(3); c.stroke()
        c.arc(0, y, 22, 0, 6.3); setc(c, hexc('#ffc93c')); c.fill_preserve(); setc(c, INK); c.set_line_width(4); c.stroke()
        star(c, 0, y, 12, 5); setc(c, hexc('#f08c00')); c.fill()
    elif key == 'SA':  # cristal (la pieza) en la cabeza + flor
        if st.get('crystal', True):
            gl = st.get('glow', 0.0)
            draw_crystal(c, 18, -EH - 52, 20, t, gl, rot=math.sin(t * 2) * 0.15)
        fx = -gap - EW - 10; fy = -EH - 24
        for k in range(5):
            a = k * 2 * math.pi / 5 + t * 0.5
            c.arc(fx + 11 * math.cos(a), fy + 11 * math.sin(a), 8, 0, 6.3)
            setc(c, hexc('#ff8cc6')); c.fill_preserve(); setc(c, INK); c.set_line_width(2.5); c.stroke()
        c.arc(fx, fy, 6, 0, 6.3); setc(c, hexc('#ffd43b')); c.fill_preserve(); setc(c, INK); c.stroke()
    elif key == 'OC':  # gafas de sol en la frente
        y = -EH - 30
        for s in (-1, 1):
            c.save(); c.translate(s * gap * 0.95, y); c.scale(1, 0.62); c.arc(0, 0, 24, 0, 6.3); c.restore()
            setc(c, hexc('#20262e')); c.fill_preserve(); setc(c, INK); c.set_line_width(4); c.stroke()
            c.save(); c.translate(s * gap * 0.95 - 7, y - 5); c.scale(1, 0.5); c.arc(0, 0, 6, 0, 6.3); c.restore()
            c.set_source_rgba(1, 1, 1, 0.6); c.fill()
        c.move_to(-gap * 0.95 + 24, y); c.line_to(gap * 0.95 - 24, y); setc(c, INK); c.set_line_width(4); c.stroke()
    elif key == 'AN':  # bufanda
        if st.get('scarf_up', True):
            y = EH * 1.45
            c.move_to(-gap - EW - 22, y - 8); c.curve_to(-30, y - 22, 30, y - 22, gap + EW + 22, y - 8)
            c.line_to(gap + EW + 26, y + 34); c.curve_to(30, y + 22, -30, y + 22, -gap - EW - 26, y + 34); c.close_path()
        else:
            y = EH * 2.2
            c.move_to(-gap - EW - 22, y - 8); c.curve_to(-30, y - 18, 30, y - 18, gap + EW + 22, y - 8)
            c.line_to(gap + EW + 26, y + 26); c.curve_to(30, y + 16, -30, y + 16, -gap - EW - 26, y + 26); c.close_path()
        setc(c, hexc('#2b4c9b')); c.fill_preserve(); setc(c, INK); c.set_line_width(4); c.stroke()
        c.set_source_rgba(1, 1, 1, 0.35); c.set_line_width(4)
        for k in range(-3, 4):
            c.move_to(k * 22, y - 12); c.line_to(k * 22 + 6, y + 22); c.stroke()
        wv = math.sin(t * 3) * 5
        x0 = gap + EW + 10
        c.move_to(x0, y + 10); c.curve_to(x0 + 20, y + 30 + wv, x0 + 24, y + 60, x0 + 30 + wv, y + 80)
        c.line_to(x0 + 6 + wv, y + 84); c.curve_to(x0, y + 60, x0 - 8, y + 40, x0 - 14, y + 22); c.close_path()
        setc(c, hexc('#2b4c9b')); c.fill_preserve(); setc(c, INK); c.set_line_width(3.5); c.stroke()

def hand_pos(key, st, side):
    """posición de la mano en coords del personaje (sin rotación global)."""
    cfg = CH[key]
    sx, sy = cfg['sh'][0 if side < 0 else 1]
    aL, bL, aR, bR = st.get('arms', POSE['idle'])
    a, b = (aL, bL) if side < 0 else (aR, bR)
    L = CH[key]['eye'] * 1.45
    a1 = math.radians(a); a2 = math.radians(a + b)
    ex, ey = sx + L * math.cos(a1), sy + L * math.sin(a1)
    hx, hy = ex + L * math.cos(a2), ey + L * math.sin(a2)
    return (sx, sy), (ex, ey), (hx, hy)

def draw_arms(c, key, st, t):
    for side in (-1, 1):
        (sx, sy), (ex, ey), (hx, hy) = hand_pos(key, st, side)
        c.move_to(sx, sy); c.curve_to(sx + (ex - sx) * 0.6, sy + (ey - sy) * 0.6, ex, ey, hx, hy)
        fe = CH[key]['eye'] / 30.0
        setc(c, INK); c.set_line_width(11 * fe); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
        c.arc(hx, hy, 17 * fe, 0, 6.3); setc(c, WHITE); c.fill_preserve(); setc(c, INK); c.set_line_width(4 * fe); c.stroke()
        c.arc(hx - 5 * fe, hy - 12 * fe, 8 * fe, 0, 6.3); setc(c, WHITE); c.fill_preserve(); setc(c, INK); c.set_line_width(3 * fe); c.stroke()

def char_to_world(st, px, py, key=None):
    sc = st.get('scale', 1.0) * (CH[key].get('base', 1.0) if key else 1.0)
    a = math.radians(st.get('rot', 0))
    fx = -1 if st.get('flip') else 1
    px *= sc * st.get('sx', 1.0) * fx; py *= sc * st.get('sy', 1.0)
    return (st['x'] + px * math.cos(a) - py * math.sin(a), st['y'] + px * math.sin(a) + py * math.cos(a))

def head_top(key, st):
    E = CH[key]['eye'] * 1.45
    return char_to_world(st, 0, -E * 2.6, key)
