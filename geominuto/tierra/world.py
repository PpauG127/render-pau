# -*- coding: utf-8 -*-
"""Render de un fotograma completo de una escena."""
import math, random
import cairocffi as cairo
from engine import *
from timeline import CHAR_DEFAULTS

FONT_BK, FONT_EB, FONT_B = 'MontBK', 'MontEB', 'MontB'

def font(c, face, size):
    c.select_font_face(face, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size)

def text_w(c, s):
    return c.text_extents(s)[4]

def wrap(c, text, maxw):
    words = text.split(' ')
    lines, cur = [], ''
    for w in words:
        tst = (cur + ' ' + w).strip()
        if text_w(c, tst) > maxw and cur:
            lines.append(cur); cur = w
        else:
            cur = tst
    if cur: lines.append(cur)
    return lines

def card(c, x, y, w, h, r=18, fill=WHITE, border=INK, shadow=7, bw=4.5):
    rrect(c, x + shadow, y + shadow, w, h, r); c.set_source_rgba(0.05, 0.07, 0.1, 0.55); c.fill()
    rrect(c, x, y, w, h, r); setc(c, fill); c.fill_preserve(); setc(c, border); c.set_line_width(bw); c.stroke()

def noise1(x, seed=0):
    return (math.sin(x * 1.7 + seed) * 0.5 + math.sin(x * 3.1 + seed * 1.3) * 0.3 + math.sin(x * 7.3 + seed * 2.1) * 0.2)

# ================================================================== estado de personaje en t
def char_state(S, who, t):
    st = {}
    for k, d in CHAR_DEFAULTS.items():
        tr = S.tracks.get((who, k))
        st[k] = tr.get(t, d) if tr else d
    if st['hidden']:
        return None
    # auto parpadeo
    rnd = random.Random(hash(who) % 997)
    period = 3.2 + rnd.random() * 1.6
    ph = (t + rnd.random() * 5) % period
    st['blink'] = 1.0 if ph < 0.11 else 0.0
    # boca por lipsync
    mo = 0.0
    talking = False
    for (w, t0, env, d) in S.lips:
        if w == who and t0 <= t < t0 + d:
            i = int((t - t0) * FPS)
            if 0 <= i < len(env):
                mo = max(mo, env[i]); talking = True
    st['mouth'] = mo
    st['talking'] = talking
    # --- expresividad automática: reacción al cambiar de emoción
    E = CH[who]['eye']
    et = S.tracks.get((who, 'expr'))
    if et:
        last = None
        for (tk, v, e) in et.keys:
            if tk <= t: last = (tk, v)
            else: break
        if last and last[0] > 0.05:
            dt = t - last[0]; ex = last[1]
            if ex in ('shocked', 'surprised', 'scared'):
                k = math.exp(-dt * 7)
                st['sy'] *= 1 + 0.16 * k * math.cos(dt * 22); st['sx'] *= 1 - 0.08 * k * math.cos(dt * 22)
                st['y'] -= E * 1.2 * math.exp(-dt * 9) * abs(math.sin(dt * 9))
            elif ex in ('angry', 'furious'):
                k = math.exp(-dt * 2.5)
                st['x'] += math.sin(dt * 70) * E * 0.12 * k
                st['sy'] *= 1 - 0.06 * k; st['sx'] *= 1 + 0.06 * k
            elif ex in ('happy', 'excited', 'laugh', 'proud'):
                k = math.exp(-dt * 2.5)
                st['y'] -= E * 0.7 * abs(math.sin(dt * 11)) * k
                st['sy'] *= 1 + 0.05 * k * math.sin(dt * 22)
            elif ex in ('sad', 'guilty', 'tired'):
                st['sy'] *= 1 - 0.04 * min(1, dt * 2); st['rot'] += 3 * min(1, dt * 2)
    # respiración / bote
    b = st.get('bob', 1.0)
    st['y'] = st['y'] + math.sin(t * 2.2 + hash(who) % 7) * E * 0.06 * b - (mo * E * 0.15 if talking else 0)
    st['sy'] = st['sy'] * (1 + math.sin(t * 2.2 + hash(who) % 7) * 0.012 * b + (mo * 0.035 if talking else 0))
    st['tilt'] = (math.sin(t * 3.1 + hash(who) % 5) * 6 + mo * 4) if talking else math.sin(t * 0.9 + hash(who) % 5) * 2
    if talking:
        aL, bL, aR, bR = st['arms']
        g = math.sin(t * 5.3 + hash(who) % 3) * 18 * (0.4 + mo)
        st['arms'] = (aL - g, bL + g * 0.5, aR + g * 0.8, bR - g * 0.4)
    if st['tremble'] > 0:
        st['x'] += math.sin(t * 61) * st['tremble']; st['y'] += math.cos(t * 53) * st['tremble'] * 0.6
    # caminar: fase según desplazamiento
    xt = S.tracks.get((who, 'x')); yt = S.tracks.get((who, 'y'))
    if xt and yt:
        dt = 1 / 30
        vx = xt.get(t + dt) - xt.get(t - dt); vy = yt.get(t + dt) - yt.get(t - dt)
        sp = math.hypot(vx, vy)
        if sp > 0.6:
            st['walk'] = t * (9 + min(sp, 30) * 0.5)
            st['rot'] += max(-8, min(8, vx * 0.35))
    return st

def look_vector(S, who, st, t, states):
    lk = st.get('look')
    if isinstance(lk, tuple):
        return lk
    tgt = None
    if isinstance(lk, str) and lk in states and states[lk]:
        tgt = lk
    else:
        # mira a quien habla (si no es él mismo)
        for (w, t0, t1) in S.speakers:
            if t0 - 0.2 <= t <= t1 + 0.6 and w != who and w in states and states[w]:
                tgt = w
        if tgt is None:
            return (0.0, 0.15)
    o = states[tgt]
    dx, dy = o['x'] - st['x'], o['y'] - st['y']
    L = math.hypot(dx, dy) + 1e-6
    return (dx / L * 0.9, dy / L * 0.7)

# ================================================================== fondos
def draw_bg(c, kind, t, cam):
    cx, cy, z = cam[:3]
    if kind in ('ocean', 'ocean_dawn', 'pangea', 'ocean_dark', 'arctic'):
        base = {'ocean': OCEAN, 'ocean_dawn': hexc('#1d4a66'), 'pangea': hexc('#5a4632'), 'ocean_dark': hexc('#0b2a3c'),
                'arctic': hexc('#2f6680')}[kind]
        setc(c, base); c.paint()
        # rejilla de mapa en coords mundo
        c.save(); apply_cam(c, cam)
        x0 = cx - 960 / z - 300; x1 = cx + 960 / z + 300; y0 = cy - 540 / z - 300; y1 = cy + 540 / z + 300
        c.set_source_rgba(1, 1, 1, 0.0); c.set_line_width(2 / z)
        g = 240
        for x in range(int(x0 // g * g), int(x1), g):
            c.move_to(x, y0); c.line_to(x, y1)
        for y in range(int(y0 // g * g), int(y1), g):
            c.move_to(x0, y); c.line_to(x1, y)
        c.stroke()
        # mapamundi: contorno Robinson, retícula y marco
        if kind != 'arctic':
            ol = GEO['OUTLINE']
            c.rectangle(x0, y0, x1 - x0, y1 - y0)
            c.move_to(*ol[0])
            for p in ol[1:]: c.line_to(*p)
            c.close_path(); c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
            c.set_source_rgba(0.02, 0.08, 0.13, 0.55); c.fill(); c.set_fill_rule(cairo.FILL_RULE_WINDING)
            c.set_source_rgba(1, 1, 1, 0.06); c.set_line_width(2.2 / z)
            for ln in GEO['GRAT']:
                c.move_to(*ln[0])
                for p in ln[1:]: c.line_to(*p)
            c.stroke()
            c.move_to(*ol[0])
            for p in ol[1:]: c.line_to(*p)
            c.close_path(); c.set_source_rgba(0.55, 0.8, 0.9, 0.45); c.set_line_width(4 / z); c.stroke()
            rrect(c, -1880, -980, 3760, 1960, 30); c.set_source_rgba(1, 1, 1, 0.18); c.set_line_width(5 / z); c.stroke()
        # olitas
        c.set_source_rgba(1, 1, 1, 0.07 if kind != 'pangea' else 0.1); c.set_line_width(3 / max(z, 0.5)); c.set_line_cap(cairo.LINE_CAP_ROUND)
        gs = 150
        for gx in range(int(x0 // gs), int(x1 // gs) + 1):
            for gy in range(int(y0 // gs), int(y1 // gs) + 1):
                h = (gx * 73856093 ^ gy * 19349663) & 0xffff
                if h % 3: continue
                px = gx * gs + (h % 97) + math.sin(t * 0.8 + h) * 6
                py = gy * gs + (h // 97 % 89)
                c.move_to(px - 14, py); c.curve_to(px - 7, py - 6, px, py - 6, px + 2, py)
                c.curve_to(px + 8, py + 6, px + 14, py + 6, px + 20, py)
        c.stroke()
        if kind == 'arctic':
            rnd = random.Random(4)
            for i in range(26):
                px = rnd.uniform(x0, x1); py = rnd.uniform(y0, y1); r = rnd.uniform(40, 120)
                c.save(); c.translate(px, py); c.rotate(rnd.uniform(0, 3))
                for k in range(7):
                    a = k * 2 * math.pi / 7; rr = r * rnd.uniform(0.7, 1.1)
                    (c.move_to if k == 0 else c.line_to)(rr * math.cos(a), rr * math.sin(a) * 0.7)
                c.close_path(); c.restore()
                c.set_source_rgba(0.93, 0.97, 1, 0.9); c.fill_preserve(); c.set_source_rgba(0.6, 0.78, 0.88, 1); c.set_line_width(4); c.stroke()
        c.restore()
    elif kind == 'abyss':
        g = cairo.LinearGradient(0, 0, 0, H)
        g.add_color_stop_rgb(0, 0.05, 0.22, 0.32); g.add_color_stop_rgb(0.55, 0.02, 0.09, 0.15); g.add_color_stop_rgb(1, 0.01, 0.03, 0.06)
        c.set_source(g); c.paint()
        # rayos de luz
        for i in range(6):
            x = 200 + i * 330 + math.sin(t * 0.3 + i) * 40
            c.move_to(x - 40, -10); c.line_to(x + 60, -10); c.line_to(x + 260, H); c.line_to(x + 60, H); c.close_path()
            g2 = cairo.LinearGradient(0, 0, 0, H); g2.add_color_stop_rgba(0, 0.6, 0.9, 1, 0.09); g2.add_color_stop_rgba(1, 0.6, 0.9, 1, 0)
            c.set_source(g2); c.fill()
        # partículas en suspensión (parallax con cámara)
        rnd = random.Random(11)
        for i in range(90):
            px = (rnd.uniform(0, W) - (cx - 960) * 0.3 * rnd.uniform(0.3, 1)) % W
            py = (rnd.uniform(0, H) - t * rnd.uniform(4, 14) - (cy - 540) * 0.3) % H
            c.arc(px, py, rnd.uniform(1, 3), 0, 6.3); c.set_source_rgba(0.7, 0.9, 1, rnd.uniform(0.1, 0.35)); c.fill()
    elif kind == 'black':
        c.set_source_rgb(0, 0, 0); c.paint()
    elif kind == 'title':
        setc(c, OCEAN); c.paint()

def draw_seabed(c, t, y=860, rift=True, x0=-3000, x1=5000, glow=0.0):
    rnd = random.Random(2)
    c.move_to(x0, H + 2000); c.line_to(x0, y)
    x = x0
    while x < x1:
        x += 60
        yy = y + noise1(x * 0.004, 3) * 50
        if rift and 820 < x < 1100:
            yy = y + 700
        c.line_to(x, yy)
    c.line_to(x1, H + 2000); c.close_path()
    g = cairo.LinearGradient(0, y - 100, 0, y + 600)
    g.add_color_stop_rgb(0, 0.09, 0.16, 0.22); g.add_color_stop_rgb(1, 0.02, 0.04, 0.07)
    c.set_source(g); c.fill_preserve()
    c.set_source_rgba(0.3, 0.5, 0.6, 0.6); c.set_line_width(5); c.stroke()
    # rocas
    for i in range(26):
        rx = rnd.uniform(x0, x1); ry = y + noise1(rx * 0.004, 3) * 50 + 10
        if rift and 780 < rx < 1140: continue
        r = rnd.uniform(18, 60)
        c.save(); c.translate(rx, ry); c.scale(1, 0.6); c.arc(0, 0, r, math.pi, 2 * math.pi); c.restore()
        c.set_source_rgba(0.12, 0.2, 0.27, 1); c.fill_preserve(); c.set_source_rgba(0.25, 0.4, 0.48, 1); c.set_line_width(3); c.stroke()
    # algas
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(30):
        rx = rnd.uniform(x0, x1); ry = y + noise1(rx * 0.004, 3) * 50 + 8
        if rift and 780 < rx < 1140: continue
        hgt = rnd.uniform(40, 130)
        c.move_to(rx, ry)
        for k in range(1, 6):
            c.line_to(rx + math.sin(t * 1.5 + i + k) * 8 * k / 5, ry - hgt * k / 5)
        c.set_source_rgba(0.15, 0.45, 0.4, 0.9); c.set_line_width(7); c.stroke()
    if rift and glow > 0:
        g = cairo.RadialGradient(960, y + 300, 10, 960, y + 300, 420)
        g.add_color_stop_rgba(0, 0.45, 0.85, 1, 0.55 * glow); g.add_color_stop_rgba(1, 0.45, 0.85, 1, 0)
        c.set_source(g); c.arc(960, y + 300, 420, 0, 6.3); c.fill()

def apply_cam(c, cam):
    cx, cy, z = cam[:3]
    rot = cam[3] if len(cam) > 3 else 0
    c.translate(W / 2, H / 2)
    if rot: c.rotate(math.radians(rot))
    c.scale(z, z)
    c.translate(-cx, -cy)

def to_screen(cam, x, y):
    cx, cy, z = cam[:3]
    return ((x - cx) * z + W / 2, (y - cy) * z + H / 2)

# ================================================================== grietas
def draw_crack(c, cr, t, open_):
    k = (t - cr['t0']) / max(cr['dur'], 1e-3)
    if k <= 0: return
    k = min(1.0, ease(k, 'out'))
    pts = cr['pts']
    n = max(2, int(len(pts) * k))
    w0 = cr['width'] * open_
    if w0 <= 0.2: return
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    style = cr.get('style', 'lava')
    glowc = (1, 0.5, 0.18) if style == 'lava' else (0.45, 0.85, 1)
    total = len(pts) - 1
    # brillo
    c.move_to(*pts[0])
    for p in pts[1:n]: c.line_to(*p)
    c.set_line_cap(cairo.LINE_CAP_BUTT); c.set_source_rgba(glowc[0], glowc[1], glowc[2], 0.13); c.set_line_width(w0 * 2.4); c.stroke(); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for layer, (mult, col, a) in enumerate(((1.0, (0.03, 0.05, 0.07), 1.0),)):
        for i in range(n - 1):
            s = i / total
            taper = math.sin(math.pi * min(1, max(0.0, s))) ** 0.45 if total > 2 else 1
            tip = 1.0 if i < n - 4 else max(0.25, (n - 1 - i) / 4)
            w = max(1.2, w0 * (0.35 + 0.65 * taper) * tip * mult)
            c.move_to(*pts[i]); c.line_to(*pts[i + 1])
            c.set_source_rgba(col[0], col[1], col[2], a); c.set_line_width(w); c.stroke()
    c.move_to(*pts[0])
    for p in pts[1:n]: c.line_to(*p)
    c.set_source_rgba(glowc[0], glowc[1], glowc[2], 0.95); c.set_line_width(max(1.5, w0 * 0.2)); c.stroke()
    # esquirlas en la punta mientras crece
    if k < 1:
        x, y = pts[n - 1]
        rnd = random.Random(int(t * 30))
        for i in range(6):
            a = rnd.uniform(0, 6.3); r = rnd.uniform(6, 30)
            c.arc(x + r * math.cos(a), y + r * math.sin(a), rnd.uniform(2, 5), 0, 6.3)
            c.set_source_rgba(1, 0.75, 0.4, 0.9); c.fill()

# ================================================================== props
def prop_state(S, pid, t):
    st = {}
    for k in ('x', 'y', 'scale', 'rot', 'alpha', 'attach'):
        tr = S.tracks.get((pid, k))
        st[k] = tr.get(t, None) if tr else None
    for (obj, k), tr in S.tracks.items():
        if obj == pid and k not in st:
            st[k] = tr.get(t, None)
    return st

def draw_prop(c, kind, st, p, t, S, states):
    a = st.get('alpha') or 0
    if a <= 0.01: return
    x, y = st['x'], st['y']
    att = st.get('attach')
    if att and states.get(att[0]):
        who, side, dx, dy = att
        cs = states[who]
        if side == 0:
            x, y = char_to_world(cs, dx, dy, who)
        else:
            _, _, (hx, hy) = hand_pos(who, cs, side)
            x, y = char_to_world(cs, hx + dx, hy + dy, who)
    sc = st.get('scale') or 1.0
    c.save(); c.translate(x, y); c.rotate(math.radians(st.get('rot') or 0)); c.scale(sc, sc)
    if a < 1: c.push_group()
    fn = PROPS.get(kind)
    if fn: fn(c, st, p, t)
    if a < 1:
        c.pop_group_to_source(); c.paint_with_alpha(a)
    c.restore()

def p_table(c, st, p, t):
    c.save(); c.scale(1, 0.55); c.arc(0, 30, 150, 0, 6.3); c.restore()
    c.set_source_rgba(0, 0, 0, 0.25); c.fill()
    c.save(); c.scale(1, 0.55); c.arc(0, 0, 150, 0, 6.3); c.restore()
    setc(c, hexc('#b07a45')); c.fill_preserve(); setc(c, INK); c.set_line_width(6); c.stroke()
    c.save(); c.scale(1, 0.55); c.arc(0, -8, 120, 0, 6.3); c.restore()
    setc(c, hexc('#c98f55')); c.fill()
    # cartel
    card(c, -120, -150, 240, 56, 12, fill=hexc('#ffffff'), shadow=5)
    font(c, FONT_BK, 26); setc(c, RED)
    s = p.get('text', 'MESA DE CRISIS'); c.move_to(-text_w(c, s) / 2, -112); c.show_text(s)
    c.move_to(0, -94); c.line_to(0, -20); setc(c, INK); c.set_line_width(6); c.stroke()

def p_board(c, st, p, t):
    prog = st.get('prog') if st.get('prog') is not None else 1.0
    w, h = p.get('w', 620), p.get('h', 400)
    for lx in (-w * 0.3, w * 0.3):
        c.move_to(lx, h / 2 - 20); c.line_to(lx * 1.15, h / 2 + 90); setc(c, INK); c.set_line_width(9); c.stroke()
    card(c, -w / 2, -h / 2, w, h, 14, fill=hexc('#fbfbf7'), shadow=8, bw=7)
    font(c, FONT_BK, 30); setc(c, hexc('#2f6fe0'))
    title = p.get('title', '')
    c.move_to(-w / 2 + 28, -h / 2 + 50); c.show_text(title)
    # trazos: lista de (tipo, datos, color)
    items = p.get('items', [])
    n = len(items)
    for i, it in enumerate(items):
        k = max(0.0, min(1.0, prog * n - i))
        if k <= 0: break
        kind = it[0]; col = hexc(it[2] if len(it) > 2 else '#1f2a44')
        c.new_path()
        c.set_line_width(6); c.set_line_cap(cairo.LINE_CAP_ROUND); setc(c, col)
        if kind == 'circle':
            (cx, cy, r) = it[1]
            c.arc(cx, cy, r, -math.pi / 2, -math.pi / 2 + 2 * math.pi * k); c.stroke()
        elif kind == 'arrow':
            (x0, y0, x1, y1) = it[1]
            xe, ye = x0 + (x1 - x0) * k, y0 + (y1 - y0) * k
            c.move_to(x0, y0); c.line_to(xe, ye); c.stroke()
            if k > 0.95:
                ang = math.atan2(y1 - y0, x1 - x0)
                for s in (-1, 1):
                    c.move_to(x1, y1); c.line_to(x1 - 22 * math.cos(ang + s * 0.5), y1 - 22 * math.sin(ang + s * 0.5))
                c.stroke()
        elif kind == 'text':
            (tx, ty, s, size) = it[1]
            font(c, FONT_EB, size)
            m = max(1, int(len(s) * k))
            c.move_to(tx, ty); c.show_text(s[:m])
        elif kind == 'cross':
            (cx, cy, r) = it[1]
            c.set_line_width(9)
            c.move_to(cx - r, cy - r); c.line_to(cx - r + 2 * r * min(1, k * 2), cy - r + 2 * r * min(1, k * 2)); c.stroke()
            if k > 0.5:
                kk = (k - 0.5) * 2
                c.move_to(cx + r, cy - r); c.line_to(cx + r - 2 * r * kk, cy - r + 2 * r * kk); c.stroke()
        elif kind == 'blob':
            (cx, cy, r, colf) = it[1]
            c.arc(cx, cy, r * k, 0, 6.3); setc(c, hexc(colf)); c.fill_preserve(); setc(c, INK); c.set_line_width(3); c.stroke()
        elif kind == 'line':
            pts = it[1]
            m = max(2, int(len(pts) * k))
            c.move_to(*pts[0])
            for q in pts[1:m]: c.line_to(*q)
            c.stroke()

def p_machine(c, st, p, t):
    power = st.get('power') or 0
    on = power > 0.5
    jit = math.sin(t * 50) * min(power, 100) * 0.04 if on else 0
    c.translate(jit, 0)
    # base
    c.save(); c.scale(1, 0.4); c.arc(0, 130, 170, 0, 6.3); c.restore(); c.set_source_rgba(0, 0, 0, 0.25); c.fill()
    rrect(c, -140, 0, 280, 130, 18); setc(c, hexc('#5c6b7a')); c.fill_preserve(); setc(c, INK); c.set_line_width(6); c.stroke()
    rrect(c, -120, 20, 160, 90, 10); setc(c, hexc('#2b3440')); c.fill_preserve(); setc(c, INK); c.set_line_width(4); c.stroke()
    # dial grande con escala -100..100 (pista para el final)
    c.arc(80, 65, 44, 0, 6.3); setc(c, hexc('#f1f3f5')); c.fill_preserve(); setc(c, INK); c.set_line_width(4); c.stroke()
    for i in range(11):
        a = math.radians(-210 + i * 24)
        c.move_to(80 + 34 * math.cos(a), 65 + 34 * math.sin(a)); c.line_to(80 + 41 * math.cos(a), 65 + 41 * math.sin(a))
    c.set_line_width(3); c.stroke()
    font(c, FONT_BK, 13); setc(c, INK)
    c.move_to(46, 102); c.show_text('-100'); c.move_to(96, 102); c.show_text('+100')
    ang = math.radians(-90 + (power / 100.0) * 120)
    c.move_to(80, 65); c.line_to(80 + 34 * math.cos(ang), 65 + 34 * math.sin(ang)); setc(c, RED); c.set_line_width(5); c.stroke()
    # pantalla
    font(c, FONT_BK, 30); c.set_source_rgba(0.3, 1, 0.6, 1 if on else 0.3)
    s = '%d%%' % round(power); c.move_to(-100, 78); c.show_text(s)
    # imán en herradura
    c.save(); c.translate(0, -10)
    c.new_path(); c.arc(0, -110, 95, math.pi, 2 * math.pi); c.line_to(95, -10); c.line_to(45, -10); c.arc_negative(0, -110, 45, 0, math.pi)
    c.line_to(-45, -10); c.line_to(-95, -10); c.close_path()
    setc(c, hexc('#e03131')); c.fill_preserve(); setc(c, INK); c.set_line_width(6); c.stroke()
    for sx in (-70, 70):
        rrect(c, sx - 25, -45, 50, 38, 4); setc(c, hexc('#dee2e6')); c.fill_preserve(); setc(c, INK); c.set_line_width(5); c.stroke()
    c.restore()
    # luz
    blink = on and (int(t * 3) % 2 == 0)
    c.arc(-120, -10, 13, 0, 6.3); c.set_source_rgba(1, 0.2, 0.2, 1 if blink else 0.35); c.fill_preserve(); setc(c, INK); c.set_line_width(3); c.stroke()
    if blink:
        c.arc(-120, -10, 30, 0, 6.3); c.set_source_rgba(1, 0.2, 0.2, 0.25); c.fill()
    # rótulo
    card(c, -120, 140, 240, 40, 8, fill=hexc('#ffd43b'), shadow=4, bw=3.5)
    font(c, FONT_BK, 21); setc(c, INK); s = 'ACERCADOR 3000'; c.move_to(-text_w(c, s) / 2, 168); c.show_text(s)
    # ondas magnéticas
    if on:
        for i in range(3):
            ph = (t * 1.2 + i / 3) % 1
            c.arc(0, -110, 120 + ph * 400, 0, 6.3); c.set_source_rgba(1, 0.4, 0.4, 0.35 * (1 - ph) * min(1, power / 50)); c.set_line_width(6); c.stroke()

def p_remote(c, st, p, t):
    rrect(c, -22, -50, 44, 92, 10); setc(c, hexc('#343a40')); c.fill_preserve(); setc(c, INK); c.set_line_width(4); c.stroke()
    c.arc(0, -18, 14, 0, 6.3); setc(c, hexc('#f1f3f5')); c.fill_preserve(); setc(c, INK); c.set_line_width(3); c.stroke()
    v = st.get('power') or 0
    ang = math.radians(-90 + v / 100 * 120)
    c.move_to(0, -18); c.line_to(11 * math.cos(ang), -18 + 11 * math.sin(ang)); setc(c, RED); c.set_line_width(3); c.stroke()
    c.arc(-9, 16, 6, 0, 6.3); setc(c, hexc('#51cf66')); c.fill()
    c.arc(9, 16, 6, 0, 6.3); setc(c, hexc('#ff6b6b')); c.fill()
    c.move_to(0, -50); c.line_to(6, -78); setc(c, INK); c.set_line_width(4); c.stroke()
    c.arc(6, -80, 5, 0, 6.3); setc(c, RED); c.fill()

def p_sub(c, st, p, t):
    c.save(); c.scale(1.4, 1)
    c.arc(0, 0, 70, 0, 6.3); c.restore(); setc(c, hexc('#ffd43b')); c.fill_preserve(); setc(c, INK); c.set_line_width(6); c.stroke()
    rrect(c, -30, -100, 60, 40, 8); setc(c, hexc('#fab005')); c.fill_preserve(); setc(c, INK); c.set_line_width(5); c.stroke()
    c.move_to(15, -100); c.line_to(15, -130); c.line_to(40, -130); c.set_line_width(6); c.stroke()
    for i, xx in enumerate((-45, 0, 45)):
        c.arc(xx, -5, 20, 0, 6.3); c.set_source_rgba(0.55, 0.85, 1, 1); c.fill_preserve(); setc(c, INK); c.set_line_width(5); c.stroke()
    # hélice
    ang = t * 20
    c.save(); c.translate(-105, 0)
    c.save(); c.scale(0.4, 1); c.arc(0, -25 * math.sin(ang), 14, 0, 6.3); c.arc(0, 25 * math.sin(ang), 14, 0, 6.3); c.restore()
    setc(c, hexc('#868e96')); c.fill(); c.restore()
    # foco
    if p.get('light', True):
        c.move_to(95, 0); c.line_to(520, -160); c.line_to(520, 160); c.close_path()
        g = cairo.LinearGradient(95, 0, 520, 0); g.add_color_stop_rgba(0, 1, 1, 0.8, 0.35); g.add_color_stop_rgba(1, 1, 1, 0.8, 0)
        c.set_source(g); c.fill()
    font(c, FONT_BK, 18); setc(c, INK); c.move_to(-50, 50); c.show_text('BUZOTRÓN')

def mech_socket_pos(i, R=250):
    a = -math.pi / 2 + i * 2 * math.pi / 7
    return R * math.cos(a), R * math.sin(a)

MECH_ORDER = ['EU', 'AS', 'AF', 'NA', 'SA', 'OC', 'AN']

def p_mech(c, st, p, t):
    lit = st.get('lit') if st.get('lit') is not None else 6
    spin = st.get('spin') if st.get('spin') is not None else 1.0
    glow = st.get('glow') if st.get('glow') is not None else 1.0
    timer = st.get('timer')   # segundos restantes o None
    glyph = st.get('glyph') if st.get('glyph') is not None else 1.0
    # halo
    g = cairo.RadialGradient(0, 0, 100, 0, 0, 520)
    g.add_color_stop_rgba(0, 0.4, 0.85, 1, 0.35 * glow); g.add_color_stop_rgba(1, 0.4, 0.85, 1, 0)
    c.set_source(g); c.arc(0, 0, 520, 0, 6.3); c.fill()
    # disco de piedra con teselado hexagonal
    c.arc(0, 0, 340, 0, 6.3); setc(c, hexc('#3d4b5c')); c.fill_preserve(); setc(c, INK); c.set_line_width(9); c.stroke()
    c.save(); c.arc(0, 0, 336, 0, 6.3); c.clip()
    c.set_source_rgba(0.6, 0.75, 0.85, 0.12); c.set_line_width(3)
    r = 34
    for i in range(-12, 13):
        for j in range(-12, 13):
            hx = i * r * 1.732 + (j % 2) * r * 0.866; hy = j * r * 1.5
            crystal_shape(c, hx, hy, r, 0); c.stroke()
    c.restore()
    c.arc(0, 0, 300, 0, 6.3); setc(c, INK); c.set_line_width(4); c.stroke()
    # anillos giratorios con glifos
    for k, (rr, sp) in enumerate(((190, 0.25), (150, -0.4))):
        c.save(); c.rotate(t * sp * spin)
        c.arc(0, 0, rr, 0, 6.3); setc(c, hexc('#2a3644')); c.set_line_width(30); c.stroke()
        c.arc(0, 0, rr, 0, 6.3); c.set_source_rgba(0.45, 0.85, 1, 0.35 * glow + 0.1); c.set_line_width(2); c.stroke()
        for i in range(14):
            a = i * 2 * math.pi / 14
            c.save(); c.rotate(a); c.translate(rr, 0)
            c.set_source_rgba(0.55, 0.9, 1, 0.55 * glow + 0.15); c.set_line_width(3)
            c.move_to(-6, -8); c.line_to(6, 0); c.line_to(-6, 8)
            if (i + k) % 3 == 0: c.move_to(0, -10); c.line_to(0, 10)
            c.stroke(); c.restore()
        c.restore()
    # centro: contador
    c.arc(0, 0, 118, 0, 6.3); setc(c, hexc('#0d1820')); c.fill_preserve(); setc(c, INK); c.set_line_width(6); c.stroke()
    if timer is not None:
        hh = int(timer // 3600); mm = int(timer % 3600 // 60); ss = int(timer % 60)
        if glyph > 0.5:
            # símbolos antiguos: barras y puntos
            font(c, FONT_BK, 30)
            for gi, val in enumerate((hh, mm, ss)):
                gx = -70 + gi * 70
                for b in range(val // 10):
                    c.rectangle(gx - 16, 18 - b * 10, 32, 6)
                for d in range(val % 10):
                    c.arc(gx - 18 + (d % 5) * 9, -30 + (d // 5) * 12, 3.5, 0, 6.3)
                c.set_source_rgba(0.5, 0.95, 1, 0.95); c.fill()
        else:
            font(c, FONT_BK, 44); s = '%02d:%02d:%02d' % (hh, mm, ss)
            c.set_source_rgba(0.5, 0.95, 1, 1); c.move_to(-text_w(c, s) / 2, 16); c.show_text(s)
    # zócalos
    for i, key in enumerate(MECH_ORDER):
        sx, sy = mech_socket_pos(i)
        on = i < lit if key != 'AN' else lit >= 7
        c.save(); c.translate(sx, sy)
        c.arc(0, 0, 62, 0, 6.3); setc(c, hexc('#1c2630')); c.fill_preserve(); setc(c, INK); c.set_line_width(6); c.stroke()
        if on:
            pulse = 0.75 + 0.25 * math.sin(t * 3 + i)
            g = cairo.RadialGradient(0, 0, 10, 0, 0, 90)
            col = hexc(CH[key]['color'])
            g.add_color_stop_rgba(0, col[0], col[1], col[2], 0.7 * pulse * glow); g.add_color_stop_rgba(1, col[0], col[1], col[2], 0)
            c.set_source(g); c.arc(0, 0, 90, 0, 6.3); c.fill()
        # silueta
        b = body_bbox(key)
        s_ = 80 / max(b[2] - b[0], b[3] - b[1])
        c.save(); c.scale(s_, s_)
        cxb, cyb = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
        c.translate(-cxb, -cyb)
        c.append_path(get_path(key))
        c.restore()
        if on:
            col = mix(hexc(CH[key]['color']), hexc('#ffffff'), 0.15); c.set_source_rgba(col[0], col[1], col[2], 1); c.fill_preserve()
            c.set_source_rgba(1, 1, 1, 0.9); c.set_line_width(2.5); c.stroke()
        else:
            c.set_source_rgba(0.06, 0.09, 0.12, 1); c.fill_preserve(); c.set_source_rgba(0.45, 0.85, 1, 0.5); c.set_line_width(2); c.stroke()
        c.restore()

def p_net(c, st, p, t):
    prog = st.get('prog') if st.get('prog') is not None else 1.0
    R = p.get('r', 520)
    c.set_line_width(5); c.set_source_rgba(1, 0.85, 0.3, 0.9)
    n = 7
    for i in range(n):
        a0 = i * 2 * math.pi / n; a1 = a0 + 2 * math.pi / n * prog
        c.arc(0, 0, R, a0, a1); c.stroke()
    a1 = 2 * math.pi * prog
    for rr_ in (R - 26, R + 26):
        c.new_path(); c.arc(0, 0, rr_, 0, a1); c.set_source_rgba(1, 0.85, 0.3, 0.8); c.set_line_width(4); c.stroke()
    c.set_source_rgba(1, 0.85, 0.3, 0.55); c.set_line_width(3)
    n = 90
    for i in range(int(n * prog)):
        a = i * 2 * math.pi / n; b = a + 2 * math.pi / n
        c.move_to(math.cos(a) * (R - 26), math.sin(a) * (R - 26)); c.line_to(math.cos(b) * (R + 26), math.sin(b) * (R + 26))
        c.move_to(math.cos(a) * (R + 26), math.sin(a) * (R + 26)); c.line_to(math.cos(b) * (R - 26), math.sin(b) * (R - 26))
    c.stroke()
    for i in range(7):
        a = -math.pi / 2 + i * 2 * math.pi / 7
        if a % (2 * math.pi) <= a1:
            c.arc(math.cos(a) * R, math.sin(a) * R, 12, 0, 6.3); setc(c, hexc('#ffd43b')); c.fill_preserve(); setc(c, INK); c.set_line_width(3); c.stroke()

def p_iceberg(c, st, p, t):
    melt = st.get('melt') or 0
    s = 1 - melt * 0.8
    c.save(); c.scale(s, s)
    c.move_to(-90, 40); c.line_to(-60, -60); c.line_to(-10, -100); c.line_to(40, -70); c.line_to(85, 30); c.close_path()
    setc(c, hexc('#f1f8ff')); c.fill_preserve(); setc(c, INK); c.set_line_width(6); c.stroke()
    c.move_to(-10, -100); c.line_to(0, 40); c.move_to(40, -70); c.line_to(30, 40)
    c.set_source_rgba(0.6, 0.8, 0.95, 1); c.set_line_width(4); c.stroke()
    c.restore()
    if melt > 0:
        c.save(); c.scale(1, 0.35); c.arc(0, 120, 60 + melt * 90, 0, 6.3); c.restore()
        c.set_source_rgba(0.6, 0.85, 1, 0.5); c.fill()

def p_coconut(c, st, p, t):
    c.arc(0, 0, 26, 0, 6.3); setc(c, hexc('#7a4a2a')); c.fill_preserve(); setc(c, INK); c.set_line_width(4); c.stroke()
    c.move_to(5, -22); c.line_to(25, -60); setc(c, hexc('#ff6b9a')); c.set_line_width(6); c.stroke()
    c.save(); c.scale(1, 0.4); c.arc(0, -40, 18, 0, 6.3); c.restore(); setc(c, hexc('#fff3d6')); c.fill()
    if p.get('ice'):
        draw_crystal(c, -10, -22, 11, t, glow=0.8)

def p_crystal(c, st, p, t):
    g = st.get('glow') if st.get('glow') is not None else 0.8
    draw_crystal(c, 0, 0, p.get('r', 34), t, glow=g, rot=t * 0.6)

def p_plaque(c, st, p, t):
    w = p.get('w', 420)
    card(c, -w / 2, -60, w, 120, 14, fill=hexc('#ffd43b'), shadow=7, bw=6)
    font(c, FONT_BK, p.get('size', 34)); setc(c, INK)
    lines = p.get('text', '').split('\n')
    for i, s in enumerate(lines):
        c.move_to(-text_w(c, s) / 2, -10 + i * 40 - (len(lines) - 1) * 14); c.show_text(s)

def p_clipboard(c, st, p, t):
    rrect(c, -28, -36, 56, 72, 6); setc(c, hexc('#b07a45')); c.fill_preserve(); setc(c, INK); c.set_line_width(4); c.stroke()
    c.rectangle(-21, -26, 42, 56); setc(c, WHITE); c.fill()
    setc(c, INK); c.set_line_width(2.5)
    for i in range(5):
        c.move_to(-15, -16 + i * 10); c.line_to(15, -16 + i * 10)
    c.stroke()
    rrect(c, -12, -42, 24, 12, 3); setc(c, hexc('#adb5bd')); c.fill()

def p_whistle(c, st, p, t):
    rrect(c, -20, -10, 34, 20, 8); setc(c, hexc('#ffd43b')); c.fill_preserve(); setc(c, INK); c.set_line_width(3.5); c.stroke()
    c.arc(14, 0, 12, 0, 6.3); setc(c, hexc('#ffd43b')); c.fill_preserve(); setc(c, INK); c.stroke()

def p_glowpoint(c, st, p, t):
    k = st.get('glow') if st.get('glow') is not None else 1.0
    for i in range(3):
        ph = (t * 0.7 + i / 3) % 1
        c.arc(0, 0, 20 + ph * 160, 0, 6.3); c.set_source_rgba(0.45, 0.9, 1, 0.5 * (1 - ph) * k); c.set_line_width(5); c.stroke()
    g = cairo.RadialGradient(0, 0, 0, 0, 0, 70)
    g.add_color_stop_rgba(0, 0.7, 0.95, 1, 0.9 * k); g.add_color_stop_rgba(1, 0.45, 0.85, 1, 0)
    c.set_source(g); c.arc(0, 0, 70, 0, 6.3); c.fill()
    if p.get('label'):
        font(c, FONT_BK, 26); s = p['label']; w = text_w(c, s) + 30
        card(c, -w / 2, 70, w, 46, 10, shadow=4, bw=3.5)
        setc(c, INK); c.move_to(-w / 2 + 15, 102); c.show_text(s)

def p_dots(c, st, p, t):
    prog = st.get('prog') if st.get('prog') is not None else 1.0
    c.set_source_rgba(0.55, 0.92, 1, 0.9)
    for path in p.get('paths', []):
        (x0, y0), (x1, y1) = path
        L = math.hypot(x1 - x0, y1 - y0)
        n = int(L / 30)
        for i in range(int(n * prog)):
            k = i / n
            c.arc(x0 + (x1 - x0) * k, y0 + (y1 - y0) * k, 5, 0, 6.3); c.fill()

def p_puddle(c, st, p, t):
    c.save(); c.scale(1, 0.4); c.arc(0, 0, 90, 0, 6.3); c.restore()
    c.set_source_rgba(0.75, 0.9, 1, 0.55); c.fill()
    rnd = random.Random(1)
    for i in range(8):
        crystal_shape(c, rnd.uniform(-70, 70), rnd.uniform(-20, 20), rnd.uniform(5, 11), rnd.uniform(0, 1))
        c.set_source_rgba(0.95, 0.98, 1, 1); c.fill_preserve(); setc(c, INK); c.set_line_width(2); c.stroke()

def p_surf(c, st, p, t):
    c.save(); c.scale(1, 0.28); c.arc(0, 0, 120, 0, 6.3); c.restore()
    setc(c, hexc('#ff922b')); c.fill_preserve(); setc(c, INK); c.set_line_width(5); c.stroke()
    c.move_to(-110, 0); c.line_to(110, 0); setc(c, WHITE); c.set_line_width(5); c.stroke()

def p_sign(c, st, p, t):
    s = p.get('text', ''); font(c, FONT_BK, p.get('size', 40))
    w = text_w(c, s) + 50
    card(c, -w / 2, -38, w, 76, 14, fill=hexc(p.get('fill', '#ffffff')), shadow=6)
    setc(c, hexc(p.get('color', '#17181c'))); c.move_to(-w / 2 + 25, 14); c.show_text(s)

def p_bubbles(c, st, p, t):
    rnd = random.Random(p.get('seed', 3))
    for i in range(p.get('n', 14)):
        ph = (t * rnd.uniform(0.3, 0.7) + rnd.random()) % 1
        x = rnd.uniform(-60, 60) + math.sin(t * 3 + i) * 8; y = -ph * 260
        c.arc(x, y, rnd.uniform(4, 10), 0, 6.3); c.set_source_rgba(0.8, 0.95, 1, 0.7 * (1 - ph)); c.set_line_width(2.5); c.stroke()

def p_rock(c, st, p, t):
    c.move_to(-30, -10); c.line_to(-10, -32); c.line_to(25, -24); c.line_to(34, 8); c.line_to(5, 30); c.line_to(-28, 18); c.close_path()
    setc(c, hexc('#495867')); c.fill_preserve(); setc(c, INK); c.set_line_width(5); c.stroke()

def p_pangea_label(c, st, p, t):
    font(c, FONT_BK, 70); s = p.get('text', 'PANGEA')
    c.move_to(-text_w(c, s) / 2, 0); c.text_path(s)
    c.set_source_rgba(0.35, 0.22, 0.1, 1); c.set_line_width(12); c.stroke_preserve(); setc(c, hexc('#f4e2c0')); c.fill()

def p_pool(c, st, p, t):
    c.arc(0, 0, 420, 0, 6.3)
    g = cairo.RadialGradient(0, 0, 200, 0, 0, 440)
    g.add_color_stop_rgba(0, 0.2, 0.55, 0.75, 0.18); g.add_color_stop_rgba(0.85, 0.2, 0.55, 0.75, 0.3); g.add_color_stop_rgba(1, 0.2, 0.55, 0.75, 0)
    c.set_source(g); c.fill()
    for i in range(4):
        ph = (t * 0.25 + i / 4) % 1
        c.save(); c.scale(1, 0.92); c.arc(0, 0, 120 + ph * 330, 0, 6.3); c.restore()
        c.set_source_rgba(0.75, 0.95, 1, 0.22 * (1 - ph)); c.set_line_width(5); c.stroke()

def p_summary(c, st, p, t):
    prog = st.get('prog') if st.get('prog') is not None else 1.0
    rows = p['rows']; w, rh = 980, 62
    h = 150 + rh * len(rows)
    card(c, -w / 2, -h / 2, w, h, 20, shadow=10, bw=6)
    font(c, FONT_BK, 40); s = p['title']; setc(c, INK); c.move_to(-text_w(c, s) / 2, -h / 2 + 66); c.show_text(s)
    for i, (k, v) in enumerate(rows):
        a = max(0.0, min(1.0, prog * len(rows) - i))
        if a <= 0: break
        y = -h / 2 + 130 + i * rh
        font(c, FONT_EB, 32); c.set_source_rgba(0.1, 0.1, 0.12, a); c.move_to(-w / 2 + 40, y); c.show_text(k)
        font(c, FONT_BK, 32); c.set_source_rgba(0.1, 0.64, 0.6, a) if i < len(rows) - 1 else c.set_source_rgba(0.88, 0.2, 0.24, a)
        c.move_to(w / 2 - 40 - text_w(c, v), y); c.show_text(v)
        c.move_to(-w / 2 + 40, y + 18); c.line_to(w / 2 - 40, y + 18); c.set_source_rgba(0, 0, 0, 0.08 * a); c.set_line_width(2); c.stroke()

def p_hole(c, st, p, t):
    c.save(); c.scale(1, 0.45); c.arc(0, 0, 150, 0, 6.3); c.restore()
    c.set_source_rgba(0.85, 0.95, 1, 0.9); c.fill()
    crystal_shape(c, 0, 0, 52, 0); c.save(); c.scale(1, 1); c.restore()
    c.save(); c.scale(1, 0.55); crystal_shape(c, 0, 0, 70, 0); c.restore()
    c.set_source_rgba(0.05, 0.12, 0.2, 1); c.fill_preserve(); c.set_source_rgba(0.4, 0.75, 0.95, 1); c.set_line_width(5); c.stroke()
    rnd = random.Random(2)
    for i in range(10):
        crystal_shape(c, rnd.uniform(-140, 140), rnd.uniform(-50, 50), rnd.uniform(6, 14), rnd.uniform(0, 1))
        c.set_source_rgba(0.95, 0.98, 1, 1); c.fill_preserve(); setc(c, INK); c.set_line_width(2); c.stroke()

PROPS = dict(hole=p_hole, summary=p_summary, pool=p_pool, table=p_table, board=p_board, machine=p_machine, remote=p_remote, sub=p_sub, mech=p_mech, net=p_net,
             iceberg=p_iceberg, coconut=p_coconut, crystal=p_crystal, plaque=p_plaque, clipboard=p_clipboard,
             whistle=p_whistle, glowpoint=p_glowpoint, dots=p_dots, puddle=p_puddle, surf=p_surf, sign=p_sign,
             bubbles=p_bubbles, rock=p_rock, label=p_pangea_label)

# ================================================================== cuerdas
def rope_end(e, states):
    if isinstance(e[0], str):
        who, side = e[0], e[1]
        cs = states.get(who)
        if not cs: return None
        _, _, (hx, hy) = hand_pos(who, cs, side)
        return char_to_world(cs, hx, hy, who)
    return e

def draw_rope(c, ev, states, t):
    a = rope_end(ev['a'], states); b = rope_end(ev['b'], states)
    if a is None or b is None: return
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    sag = ev['sag'] * (1 + 0.1 * math.sin(t * 3))
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + sag
    c.move_to(*a); c.curve_to(mx, my, mx, my, *b)
    setc(c, INK); c.set_line_width(10); c.stroke()
    c.move_to(*a); c.curve_to(mx, my, mx, my, *b)
    setc(c, hexc(ev['color'])); c.set_line_width(5.5); c.stroke()

# ================================================================== efectos
def draw_fx_world(c, ev, t, states):
    k = (t - ev['t0']) / max(ev['t1'] - ev['t0'], 1e-3)
    kind = ev['kind']
    rnd = random.Random(ev['seed'])
    if kind == 'splash':
        x, y = ev['x'], ev['y']; s = ev.get('size', 1.0)
        for i in range(3):
            kk = k - i * 0.15
            if 0 < kk < 1:
                c.save(); c.translate(x, y); c.scale(1, 0.45); c.arc(0, 0, 30 * s + kk * 160 * s, 0, 6.3); c.restore()
                c.set_source_rgba(0.8, 0.95, 1, 0.7 * (1 - kk)); c.set_line_width(6 * s); c.stroke()
        for i in range(14):
            a = rnd.uniform(math.pi * 1.05, math.pi * 1.95); v = rnd.uniform(120, 320) * s
            px = x + math.cos(a) * v * k; py = y + math.sin(a) * v * k + 500 * s * k * k
            if k < 1:
                c.arc(px, py, rnd.uniform(4, 9) * s * (1 - k * 0.5), 0, 6.3); c.set_source_rgba(0.85, 0.96, 1, 0.9 * (1 - k)); c.fill()
    elif kind == 'dust':
        x, y = ev['x'], ev['y']; s = ev.get('size', 1.0)
        for i in range(16):
            a = rnd.uniform(0, 6.3); v = rnd.uniform(60, 260) * s
            px = x + math.cos(a) * v * ease(k, 'out'); py = y + math.sin(a) * v * ease(k, 'out') * 0.6
            r = (14 + 30 * k) * s * rnd.uniform(0.6, 1.2)
            c.arc(px, py, r, 0, 6.3); c.set_source_rgba(0.85, 0.85, 0.82, 0.55 * (1 - k)); c.fill()
    elif kind == 'shock':
        x, y = ev['x'], ev['y']; s = ev.get('size', 1.0)
        c.arc(x, y, 20 + 600 * s * ease(k, 'out'), 0, 6.3)
        col = ev.get('color', (1, 1, 1))
        c.set_source_rgba(col[0], col[1], col[2], 0.8 * (1 - k)); c.set_line_width(14 * (1 - k) + 2); c.stroke()
    elif kind == 'stars':
        who = ev['who']; cs = states.get(who)
        if not cs: return
        hx, hy = char_to_world(cs, 0, -CH[who]['eye'] * 2.8, who)
        for i in range(5):
            a = t * 4 + i * 2 * math.pi / 5
            px = hx + math.cos(a) * 70; py = hy + math.sin(a) * 20
            star(c, px, py, 16, 7); setc(c, YEL); c.fill_preserve(); setc(c, INK); c.set_line_width(3); c.stroke()
    elif kind == 'sparkle':
        x, y = ev['x'], ev['y']
        for i in range(10):
            a = rnd.uniform(0, 6.3); r = rnd.uniform(20, 120) * ease(k, 'out')
            s = (1 - k) * rnd.uniform(8, 18)
            star(c, x + math.cos(a) * r, y + math.sin(a) * r, s, s * 0.3, 4, 0)
            c.set_source_rgba(1, 1, 0.8, 1 - k); c.fill()
    elif kind == 'debris':
        x, y = ev['x'], ev['y']
        for i in range(ev.get('n', 10)):
            a = rnd.uniform(0, 6.3); v = rnd.uniform(100, 400)
            px = x + math.cos(a) * v * k; py = y + math.sin(a) * v * k + 300 * k * k
            c.save(); c.translate(px, py); c.rotate(k * 6 + i)
            c.rectangle(-8, -6, 16, 12); c.restore()
            c.set_source_rgba(0.4, 0.3, 0.25, 1 - k); c.fill()
    elif kind == 'sweatfly':
        who = ev['who']; cs = states.get(who)
        if not cs: return
        hx, hy = char_to_world(cs, 0, -CH[who]['eye'] * 2.0, who)
        for i in range(4):
            a = -math.pi / 2 + (i - 1.5) * 0.6
            px = hx + math.cos(a) * (60 + 90 * k); py = hy + math.sin(a) * (60 + 90 * k)
            c.arc(px, py, 7, 0, 6.3); c.set_source_rgba(0.6, 0.85, 1, 1 - k); c.fill()

def draw_mark(c, ev, t, states, cam):
    who = ev['who']; cs = states.get(who)
    if not cs: return
    k = (t - ev['t0']) / max(ev['t1'] - ev['t0'], 1e-3)
    hx, hy = char_to_world(cs, CH[who]['eye'] * 2.0, -CH[who]['eye'] * 3.1, who)
    sx, sy = to_screen(cam, hx, hy)
    pop = ease(min(1, k * 5), 'back')
    a = 1 if k < 0.8 else (1 - k) * 5
    sym = ev['sym']
    c.save(); c.translate(sx, sy); c.scale(pop, pop); c.rotate(math.sin(t * 8) * 0.08)
    if sym == 'anger':
        c.set_line_width(7); c.set_source_rgba(0.9, 0.15, 0.2, a)
        for i in range(4):
            c.save(); c.rotate(i * math.pi / 2); c.move_to(8, 26); c.curve_to(8, 10, 10, 8, 26, 8); c.stroke(); c.restore()
    elif sym == 'zzz':
        font(c, FONT_BK, 40)
        for i in range(3):
            c.move_to(i * 24, -i * 26); c.text_path('z'); c.set_source_rgba(1, 1, 1, a); c.fill_preserve(); c.set_source_rgba(0, 0, 0, a); c.set_line_width(3); c.stroke()
    else:
        font(c, FONT_BK, 78)
        c.move_to(-text_w(c, sym) / 2, 26); c.text_path(sym)
        c.set_source_rgba(0.09, 0.09, 0.11, a); c.set_line_width(12); c.stroke_preserve()
        col = YEL if sym in ('!', '!!', '!?') else WHITE
        c.set_source_rgba(col[0], col[1], col[2], a); c.fill()
    c.restore()

# ================================================================== UI
def draw_bubbles(c, S, t, states, cam):
    active = [b for b in S.bubbles if b['t0'] <= t < b['t1']]
    placed = []
    for b in active[-3:]:
        who = b['who']
        k = (t - b['t0'])
        pop = ease(min(1, k / 0.18), 'back')
        out = min(1, (b['t1'] - t) / 0.15)
        cs = states.get(who)
        font(c, FONT_EB, 34)
        lines = wrap(c, b['text'], 560)
        tw = max(text_w(c, l) for l in lines)
        bw = tw + 52; bh = 26 + 44 * len(lines) + 4
        radio = False
        if cs:
            hx, hy = head_top(who, cs)
            ax, ay = to_screen(cam, hx, hy)
            if not (-100 < ax < W + 100 and -200 < ay < H + 150):
                radio = True
        else:
            radio = True
        if radio:
            bx = 50; by = H - 170 - bh
            ax, ay = None, None
            for (px, py, pw, ph) in placed:
                if by < py + ph and py < by + bh: by = py - bh - 50
        else:
            # caras de otros personajes en pantalla (para no taparlas)
            faces = []
            for w2, s2 in states.items():
                if not s2 or w2 == who: continue
                fx, fy = to_screen(cam, s2['x'], s2['y'])
                r = CH[w2]['eye'] * 1.45 * s2.get('scale', 1) * cam[2] * 2.2
                faces.append((fx - r, fy - r * 1.2, 2 * r, 2.2 * r))
            sx_, sy_ = to_screen(cam, cs['x'], cs['y'])
            rs = CH[who]['eye'] * 1.45 * cs.get('scale', 1) * cam[2] * 2.2
            faces.append((sx_ - rs, sy_ - rs * 1.1, 2 * rs, 2 * rs))
            blocks = [(20, 15, 620, 75), (W - 420, 15, 410, 175), (W / 2 - 360, H - 120, 720, 110)]
            cands = [(ax + 50, ay - bh - 70), (ax - 50 - bw, ay - bh - 70), (ax + rs + 40, ay - bh * 0.3),
                     (ax - rs - 40 - bw, ay - bh * 0.3), (ax - bw / 2, ay - bh - 90), (ax + 60, sy_ + rs + 40), (ax - 60 - bw, sy_ + rs + 40)]
            best = None
            for k, (cx_, cy_) in enumerate(cands):
                x_ = max(30, min(W - bw - 30, cx_)); y_ = max(100, min(H - bh - 130, cy_))
                def ov(r):
                    ox = max(0, min(x_ + bw, r[0] + r[2]) - max(x_, r[0])); oy = max(0, min(y_ + bh, r[1] + r[3]) - max(y_, r[1]))
                    return ox * oy
                sc_ = sum(ov(f) for f in faces) * 1.0 + sum(ov(b) for b in blocks) * 8.0 + sum(ov(p) for p in placed) * 3.0
                sc_ += (abs(x_ - cx_) + abs(y_ - cy_)) * 40 + k * 1500
                sc_ += math.hypot(x_ + bw / 2 - ax, y_ + bh / 2 - ay) * 20
                if best is None or sc_ < best[0]: best = (sc_, x_, y_)
            bx, by = best[1], best[2]
        placed.append((bx, by, bw, bh))
        c.save()
        cxp, cyp = bx + bw / 2, by + bh / 2
        c.translate(cxp, cyp); c.scale(pop * out, pop * out); c.translate(-cxp, -cyp)
        # cola
        if ax is not None:
            ccx, ccy = bx + bw / 2, by + bh / 2
            dx_, dy_ = ax - ccx, ay - ccy
            L_ = math.hypot(dx_, dy_) + 1e-6
            tip = (ax - dx_ / L_ * 30, ay - dy_ / L_ * 30)
            px_, py_ = -dy_ / L_, dx_ / L_
            # base de la cola sobre el borde de la tarjeta
            kk = min((bw / 2 - 26) / (abs(dx_) + 1e-6), (bh / 2 - 14) / (abs(dy_) + 1e-6))
            kb = min((bw / 2) / (abs(dx_) + 1e-6), (bh / 2) / (abs(dy_) + 1e-6))
            bxx, byy = ccx + dx_ * min(kk, kb), ccy + dy_ * min(kk, kb)
            if abs(dx_) * (bh / 2) > abs(dy_) * (bw / 2):
                bxx = bx + (bw if dx_ > 0 else 0); px_, py_ = 0.0, 1.0
                byy = max(by + 24, min(by + bh - 24, byy))
            else:
                byy = by + (bh if dy_ > 0 else 0); px_, py_ = 1.0, 0.0
                bxx = max(bx + 30, min(bx + bw - 30, bxx))
            if math.hypot(ax - bxx, ay - byy) < 40:
                tip = (bxx + dx_ / L_ * 40, byy + dy_ / L_ * 40)
            c.move_to(bxx + px_ * 20, byy + py_ * 20); c.line_to(*tip); c.line_to(bxx - px_ * 20, byy - py_ * 20); c.close_path()
            setc(c, WHITE); c.fill_preserve(); setc(c, INK); c.set_line_width(4.5); c.stroke()
        card(c, bx, by, bw, bh, 16)
        if ax is not None:
            c.move_to(bxx + px_ * 17, byy + py_ * 17); c.line_to(*tip); c.line_to(bxx - px_ * 17, byy - py_ * 17); c.close_path()
            setc(c, WHITE); c.fill()
            c.move_to(*tip); c.line_to(bxx + px_ * 20, byy + py_ * 20); c.move_to(*tip); c.line_to(bxx - px_ * 20, byy - py_ * 20)
            setc(c, INK); c.set_line_width(4.5); c.stroke()
            rrect(c, bx, by, bw, bh, 16); setc(c, INK); c.set_line_width(4.5)
            c.save(); c.rectangle(0, 0, W, H); c.move_to(*tip); c.line_to(bxx + px_ * 18, byy + py_ * 18); c.line_to(bxx - px_ * 18, byy - py_ * 18); c.close_path()
            c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); c.clip(); rrect(c, bx, by, bw, bh, 16); c.stroke(); c.restore()
        # nombre
        font(c, FONT_BK, 22)
        nm = CH[who]['name'] if who in CH else who
        if radio: nm = nm + '  ·  POR RADIO' if (cs is None or radio) else nm
        col = hexc(CH[who]['color']) if who in CH else RED
        c.move_to(bx + 10, by - 12); c.text_path(nm)
        c.set_source_rgba(1, 1, 1, 1); c.set_line_width(6); c.stroke_preserve(); setc(c, mix(col, hexc('#000000'), 0.25) if who != 'AN' else hexc('#3b78b5')); c.fill()
        font(c, FONT_EB, 34); setc(c, INK)
        for i, l in enumerate(lines):
            c.move_to(bx + 26, by + 50 + i * 44); c.show_text(l)
        c.restore()

def draw_nameplate(c, S, t):
    cur = None
    for (w, t0, t1) in S.speakers:
        if w in CH and t0 <= t < t1 + 0.4:
            cur = (w, t0)
    if not cur or S.get('scene', 'noplate', t, False):
        return
    w, t0 = cur
    k = min(1, (t - t0) / 0.2)
    font(c, FONT_BK, 38)
    nm = CH[w]['name']; tw = text_w(c, nm)
    font(c, FONT_EB, 22); sub = CH[w]['sub']; sw = text_w(c, sub)
    bw = max(tw, sw) + 150; bh = 82
    bx = W / 2 - bw / 2; by = H - 104 + (1 - ease(k, 'out')) * 40
    card(c, bx, by, bw, bh, 14)
    # icono silueta
    b = body_bbox(w); s_ = 56 / max(b[2] - b[0], b[3] - b[1])
    c.save(); c.translate(bx + 58, by + bh / 2)
    rrect(c, -40, -32, 80, 64, 8); setc(c, hexc('#e9f1f5')); c.fill_preserve(); setc(c, INK); c.set_line_width(3); c.stroke()
    c.scale(s_, s_); c.translate(-(b[0] + b[2]) / 2, -(b[1] + b[3]) / 2); c.append_path(get_path(w))
    c.restore()
    setc(c, hexc(CH[w]['color']) if w != 'AN' else hexc('#bfe3fb')); c.fill_preserve(); setc(c, INK); c.set_line_width(1.5); c.stroke()
    font(c, FONT_BK, 38); setc(c, INK); c.move_to(bx + 112, by + 42); c.show_text(nm)
    font(c, FONT_EB, 22); setc(c, hexc('#1aa39a')); c.move_to(bx + 112, by + 70); c.show_text(sub)

def draw_hud(c, S, t):
    part = S.get('hud', 'part', t, None)
    if part:
        lab, title = part.split('|')
        font(c, FONT_BK, 30); w1 = text_w(c, lab) + 24
        font(c, FONT_BK, 30); w2 = text_w(c, title)
        card(c, 28, 24, w1 + w2 + 48, 56, 14, shadow=5)
        rrect(c, 40, 34, w1, 36, 8); setc(c, TEAL); c.fill()
        font(c, FONT_BK, 26); setc(c, WHITE); c.move_to(52, 62); c.show_text(lab)
        font(c, FONT_BK, 30); setc(c, INK); c.move_to(40 + w1 + 14, 63); c.show_text(title)
    integ = S.get('hud', 'integ', t, None)
    timer = S.get('hud', 'timer', t, None)
    if timer is not None:
        x, y, w, h = W - 410, 24, 382, 150
        card(c, x, y, w, h, 18, shadow=6)
        font(c, FONT_BK, 24); setc(c, INK); c.move_to(x + 22, y + 40); c.show_text('REINICIO DE LA TIERRA EN')
        hh = int(timer // 3600); mm = int(timer % 3600 // 60); ss = int(timer % 60)
        s = '%02d:%02d:%02d' % (hh, mm, ss)
        font(c, FONT_BK, 64)
        urgent = timer < 600
        setc(c, RED if urgent and int(t * 3) % 2 == 0 else hexc('#e0333c') if urgent else hexc('#1f2a44'))
        c.move_to(x + 20, y + 104); c.show_text(s)
        frac = max(0, min(1, timer / 86400))
        rrect(c, x + 22, y + 118, w - 44, 18, 9); setc(c, hexc('#eef1f4')); c.fill_preserve(); setc(c, INK); c.set_line_width(3); c.stroke()
        if frac > 0:
            rrect(c, x + 24, y + 120, max(14, (w - 48) * frac), 14, 7); setc(c, RED); c.fill()
    elif integ is not None:
        x, y, w, h = W - 410, 24, 382, 150
        card(c, x, y, w, h, 18, shadow=6)
        font(c, FONT_BK, 24); setc(c, INK); c.move_to(x + 22, y + 40); c.show_text('INTEGRIDAD DE LA TIERRA')
        font(c, FONT_BK, 66)
        col = hexc('#2bb673') if integ > 70 else hexc('#f59f00') if integ > 40 else RED
        setc(c, col); s = '%d %%' % round(integ); c.move_to(x + 20, y + 104); c.show_text(s)
        rrect(c, x + 22, y + 118, w - 44, 18, 9); setc(c, hexc('#eef1f4')); c.fill_preserve(); setc(c, INK); c.set_line_width(3); c.stroke()
        rrect(c, x + 24, y + 120, max(14, (w - 48) * integ / 100), 14, 7); setc(c, col); c.fill()
    note = S.get('hud', 'note', t, None)
    if note:
        lab, txt = note.split('|')
        font(c, FONT_EB, 27); lines = txt.split('\n')
        w = max(text_w(c, l) for l in lines) + 50
        h = 56 + 34 * len(lines)
        x, y = 28, 110
        card(c, x, y, w, h, 14, shadow=6)
        c.rectangle(x + 2, y + 2, 8, h - 4); setc(c, YEL); c.fill()
        font(c, FONT_BK, 19); setc(c, hexc('#6b6b6b')); c.move_to(x + 26, y + 32); c.show_text(lab)
        font(c, FONT_EB, 27); setc(c, INK)
        for i, l in enumerate(lines):
            c.move_to(x + 26, y + 66 + i * 34); c.show_text(l)

def draw_banner(c, ev, t):
    k = (t - ev['t0']) / (ev['t1'] - ev['t0'])
    if k < 0 or k > 1: return
    d = ev['t1'] - ev['t0']
    tin = min(1, (t - ev['t0']) / 0.35); tout = min(1, (ev['t1'] - t) / 0.35)
    off = (1 - ease(tin, 'out')) * -W * 1.2 + (1 - ease(tout, 'in')) * W * 1.2
    c.save(); c.translate(W / 2 + off, H / 2 + 40); c.rotate(math.radians(-5))
    font(c, FONT_BK, 92); tw = text_w(c, ev['title'])
    bw = max(tw + 160, 900)
    c.rectangle(-bw / 2 + 10, -70 + 10, bw, 150); c.set_source_rgba(0, 0, 0, 0.35); c.fill()
    c.rectangle(-bw / 2, -70, bw, 150); setc(c, hexc(ev['color'])); c.fill()
    c.set_source_rgba(1, 1, 1, 0.12)
    for i in range(-20, 20):
        c.move_to(i * 60, -70); c.line_to(i * 60 + 40, -70); c.line_to(i * 60 - 110, 80); c.line_to(i * 60 - 150, 80); c.close_path()
    c.fill()
    font(c, FONT_BK, 34); lw = text_w(c, ev['label'])
    c.move_to(-tw / 2, -32); c.text_path(ev['label']); setc(c, hexc('#ffd43b')); c.fill()
    font(c, FONT_BK, 92); c.move_to(-tw / 2, 52); c.text_path(ev['title'])
    setc(c, INK); c.set_line_width(14); c.stroke_preserve(); setc(c, WHITE); c.fill()
    c.restore()

def draw_stamp(c, ev, t):
    k = (t - ev['t0']) / (ev['t1'] - ev['t0'])
    if k < 0 or k > 1: return
    pop = ease(min(1, (t - ev['t0']) / 0.22), 'back')
    a = min(1, (ev['t1'] - t) / 0.25)
    c.save(); c.translate(ev['x'], ev['y']); c.rotate(math.radians(ev['rot'])); c.scale(pop, pop)
    font(c, FONT_BK, ev['size']); tw = text_w(c, ev['text'])
    c.move_to(-tw / 2, ev['size'] * 0.35); c.text_path(ev['text'])
    c.set_source_rgba(0.09, 0.09, 0.11, a); c.set_line_width(ev['size'] * 0.2); c.stroke_preserve()
    col = hexc(ev['color']); c.set_source_rgba(col[0], col[1], col[2], a); c.fill()
    if ev.get('sub'):
        font(c, FONT_BK, 34); sw = text_w(c, ev['sub'])
        card(c, -sw / 2 - 20, ev['size'] * 0.55, sw + 40, 52, 10, shadow=4)
        setc(c, INK); c.move_to(-sw / 2, ev['size'] * 0.55 + 37); c.show_text(ev['sub'])
    c.restore()

def draw_title(c, ev, t):
    k = (t - ev['t0']) / (ev['t1'] - ev['t0'])
    if k < 0 or k > 1: return
    a = min(1, (t - ev['t0']) / 0.3, (ev['t1'] - t) / 0.4)
    c.set_source_rgba(0.02, 0.06, 0.09, 0.55 * a); c.paint()
    c.save(); c.translate(W / 2, H / 2 - 30)
    sh = math.sin(t * 40) * 3 * max(0, 1 - k * 3)
    c.translate(sh, 0)
    sc = 1 + 0.04 * k
    c.scale(sc, sc)
    lines = ev['lines']
    tot = sum(sz * 1.12 for (_, sz, _) in lines) + 30
    yy = -tot / 2
    for i, (s, size, col) in enumerate(lines):
        font(c, FONT_BK, size); tw = text_w(c, s)
        yy += size * 1.12 + (30 if i == len(lines) - 1 and len(lines) > 2 else 0)
        y = yy - size * 0.15
        c.move_to(-tw / 2, y); c.text_path(s)
        c.set_source_rgba(0.09, 0.09, 0.11, a); c.set_line_width(size * 0.22); c.stroke_preserve()
        cc = hexc(col); c.set_source_rgba(cc[0], cc[1], cc[2], a); c.fill()
    # grieta atravesando el título
    if ev.get('crack'):
        rnd = random.Random(5)
        x = -760; y0c = -tot / 2 + lines[0][1] * 1.12 + 8; pts = [(x, y0c)]
        while x < 760:
            x += 40; pts.append((x, y0c + rnd.uniform(-14, 14)))
        kk = min(1, k * 4)
        n = int(len(pts) * kk)
        if n > 1:
            c.move_to(*pts[0])
            for p in pts[1:n]: c.line_to(*p)
            c.set_source_rgba(1, 0.5, 0.18, 0.5 * a); c.set_line_width(26); c.stroke()
            c.move_to(*pts[0])
            for p in pts[1:n]: c.line_to(*p)
            c.set_source_rgba(0.02, 0.03, 0.05, a); c.set_line_width(9); c.stroke()
    c.restore()

# ================================================================== frame
def render(S, t, c):
    cam = [S.get('cam', 'x', t), S.get('cam', 'y', t), S.get('cam', 'zoom', t), S.get('cam', 'rot', t, 0.0)]
    shx = shy = 0
    for ev in S.events:
        if ev['kind'] == 'shake' and ev['t0'] <= t < ev['t1']:
            k = (t - ev['t0']) / (ev['t1'] - ev['t0'])
            amp = ev['amp'] * (1 - k)
            shx += math.sin(t * 67) * amp; shy += math.cos(t * 59) * amp
    cam[0] += shx / cam[2]; cam[1] += shy / cam[2]
    import engine as _e; _e.CAMZ = cam[2]
    bg = S.get('scene', 'bg', t, 'ocean')
    c.save()
    c.set_operator(cairo.OPERATOR_OVER)
    draw_bg(c, bg, t, cam)
    states = {}
    for who in S.chars:
        st = char_state(S, who, t)
        states[who] = st
    for who, st in states.items():
        if st:
            st['look'] = look_vector(S, who, st, t, states)
    c.save(); apply_cam(c, cam)
    if bg == 'abyss':
        sb = S.get('scene', 'seabed', t, None)
        if sb is not None:
            draw_seabed(c, t, y=sb, rift=S.get('scene', 'rift', t, True), glow=S.get('scene', 'riftglow', t, 0.0))
    # huecos del mapa original cuando un continente se ha movido
    if S.get('scene', 'ghosts', t, True):
        for w, st in states.items():
            if not st: continue
            hx, hy = HOME[w]
            if math.hypot(st['x'] - hx, st['y'] - hy) > 60:
                c.save(); c.translate(hx, hy); c.append_path(get_path(w)); c.restore()
                c.set_source_rgba(1, 1, 1, 0.05); c.fill_preserve()
                c.set_dash([18 / cam[2], 14 / cam[2]]); c.set_source_rgba(1, 1, 1, 0.35); c.set_line_width(2.5 / cam[2]); c.stroke(); c.set_dash([])
    # grietas
    for cid, cr in S.cracks.items():
        draw_crack(c, cr, t, S.get(cid, 'open', t, 1.0))
    # props capa 0
    pstates = {pid: prop_state(S, pid, t) for pid in S.props}
    hud_t = S.get('hud', 'timer', t, None)
    for pid, p in S.props.items():
        if p['kind'] == 'mech' and hud_t is not None and not (pstates[pid].get('glyph') or 0) > 0.5 and pstates[pid].get('timer') is not None:
            pstates[pid]['timer'] = hud_t
    for pid, p in S.props.items():
        if p['layer'] == 0: draw_prop(c, p['kind'], pstates[pid], p['params'], t, S, states)
    for ev in S.events:
        if ev['kind'] in ('splash', 'shock', 'dust') and ev['t0'] <= t < ev['t1'] and ev.get('under', True):
            draw_fx_world(c, ev, t, states)
    # personajes
    order = sorted([w for w in states if states[w]], key=lambda w: (states[w].get('layer', 0), states[w]['y']))
    for pid, p in S.props.items():
        if p['layer'] == 1: draw_prop(c, p['kind'], pstates[pid], p['params'], t, S, states)
    for w in order:
        st = states[w]
        if st['x'] < -5000: continue
        draw_character(c, w, st, t)
    for pid, p in S.props.items():
        if p['layer'] == 2: draw_prop(c, p['kind'], pstates[pid], p['params'], t, S, states)
    for ev in S.events:
        if ev['kind'] == 'rope' and ev['t0'] <= t < ev['t1']:
            draw_rope(c, ev, states, t)
    for ev in S.events:
        if ev['t0'] <= t < ev['t1'] and ev['kind'] in ('stars', 'sparkle', 'debris', 'sweatfly'):
            draw_fx_world(c, ev, t, states)
    for pid, p in S.props.items():
        if p['layer'] == 3: draw_prop(c, p['kind'], pstates[pid], p['params'], t, S, states)
    c.restore()
    # tinte / gradación
    tint = S.get('scene', 'tint', t, None)
    if tint and tint[3] > 0:
        c.set_source_rgba(*tint); c.paint()
    if bg == 'pangea':
        c.set_operator(cairo.OPERATOR_HSL_COLOR); c.set_source_rgba(0.62, 0.45, 0.25, 0.65); c.paint(); c.set_operator(cairo.OPERATOR_OVER)
    # viñeta
    g = cairo.RadialGradient(W / 2, H / 2, H * 0.45, W / 2, H / 2, W * 0.72)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.42)
    c.set_source(g); c.paint()
    for ev in S.events:
        if ev['kind'] == 'mark' and ev['t0'] <= t < ev['t1']:
            draw_mark(c, ev, t, states, cam)
    # UI
    if not S.get('scene', 'noui', t, False):
        draw_hud(c, S, t)
        draw_bubbles(c, S, t, states, cam)
        draw_nameplate(c, S, t)
    for ev in S.events:
        if ev['t0'] <= t < ev['t1']:
            if ev['kind'] == 'banner': draw_banner(c, ev, t)
            elif ev['kind'] == 'stamp': draw_stamp(c, ev, t)
            elif ev['kind'] == 'title': draw_title(c, ev, t)
            elif ev['kind'] == 'speed':
                k = (t - ev['t0']) / (ev['t1'] - ev['t0'])
                rnd = random.Random(int(t * 15))
                for i in range(40):
                    a = rnd.uniform(0, 6.3); r0 = rnd.uniform(380, 700)
                    c.move_to(W / 2 + math.cos(a) * r0, H / 2 + math.sin(a) * r0); c.line_to(W / 2 + math.cos(a) * 1400, H / 2 + math.sin(a) * 1400)
                    c.set_source_rgba(1, 1, 1, 0.35 * (1 - k)); c.set_line_width(rnd.uniform(2, 7)); c.stroke()
    for ev in S.events:
        if ev['kind'] == 'flash' and ev['t0'] <= t < ev['t1']:
            k = (t - ev['t0']) / (ev['t1'] - ev['t0'])
            col = ev['color']; c.set_source_rgba(col[0], col[1], col[2], 1 - k); c.paint()
    # fundidos
    fa = 0
    if S.fade_in > 0 and t < S.fade_in:
        fa = max(fa, 1 - t / S.fade_in)
    D = S.duration
    if S.fade_out > 0 and t > D - S.fade_out:
        fa = max(fa, (t - (D - S.fade_out)) / S.fade_out)
    blk = S.get('scene', 'black', t, 0.0)
    fa = max(fa, blk or 0)
    if fa > 0:
        c.set_source_rgba(0, 0, 0, min(1, fa)); c.paint()
    c.restore()
