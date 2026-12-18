# -*- coding: utf-8 -*-
"""Constructor de escenas: pistas con keyframes, diálogos con TTS, eventos."""
import math, random
from engine import ease, POSE, CH, char_to_world

class Track:
    __slots__ = ('keys',)
    def __init__(self):
        self.keys = []  # (t, v, ease)
    def add(self, t, v, e='io'):
        self.keys.append((t, v, e))
        self.keys.sort(key=lambda k: k[0])
    def get(self, t, default=None):
        ks = self.keys
        if not ks:
            return default
        if t <= ks[0][0]:
            return ks[0][1]
        prev = ks[0]
        for k in ks[1:]:
            if k[0] > t:
                v0, v1 = prev[1], k[1]
                if k[2] == 'step':
                    return v0
                if isinstance(v0, (int, float)) and isinstance(v1, (int, float)) and not isinstance(v0, bool):
                    dt = k[0] - prev[0]
                    a = ease((t - prev[0]) / dt, k[2]) if dt > 0 else 1
                    return v0 + (v1 - v0) * a
                if isinstance(v0, tuple) and isinstance(v1, tuple) and len(v0) == len(v1):
                    dt = k[0] - prev[0]
                    a = ease((t - prev[0]) / dt, k[2]) if dt > 0 else 1
                    return tuple(p + (q - p) * a for p, q in zip(v0, v1))
                return v0
            prev = k
        return prev[1]

CHAR_DEFAULTS = dict(x=-9999, y=-9999, scale=1.0, rot=0.0, alpha=1.0, expr='neutral', look=None,
                     arms=POSE['idle'], sx=1.0, sy=1.0, flip=False, crystal=True, glow=0.0,
                     scarf_up=True, lid=None, tremble=0.0, layer=0, hidden=False, bob=1.0, cracks=(), tilt=0.0)

class Scene:
    def __init__(self, name, tts=None, bg='ocean', music=None, part=None, fade_in=0.35):
        self.name = name
        self.t = 0.0
        self.tracks = {}
        self.events = []
        self.audio = []      # (t, path, gain)
        self.lips = []       # (who, t0, env, d)
        self.bubbles = []    # dict(who,text,t0,t1)
        self.cracks = {}
        self.props = {}
        self.tts = tts
        self.speakers = []   # (who, t0, t1)
        self.music = music
        self.music_events = []  # (t, cue)
        self.sfx = []        # (t, name, gain)
        self.chars = set()
        self.set('cam', 'x', 960); self.set('cam', 'y', 540); self.set('cam', 'zoom', 1.0); self.set('cam', 'rot', 0.0)
        self.set('scene', 'bg', bg)
        self.part = part
        self.fade_in = fade_in
        self.fade_out = 0.0
        self.tail = 0.4
        self.lines = []
        self.ac_on = False
        self.ac_lines = []
        self.wide = (0, 0, 0.53)

    # ---------------------------------------------------------- pistas
    def tr(self, obj, prop):
        k = (obj, prop)
        if k not in self.tracks:
            self.tracks[k] = Track()
        return self.tracks[k]
    def get(self, obj, prop, t=None, default=None):
        if t is None: t = self.t
        k = (obj, prop)
        if k not in self.tracks:
            if obj in self.chars and prop in CHAR_DEFAULTS:
                return CHAR_DEFAULTS[prop] if default is None else default
            return default
        return self.tracks[k].get(t, default)
    def set(self, obj, prop, v, at=None):
        t = self.t if at is None else at
        self.tr(obj, prop).add(t, v, 'step')
    def anim(self, obj, prop, v, dur=0.6, at=None, e='io'):
        t = self.t if at is None else at
        cur = self.get(obj, prop, t)
        if cur is None:
            cur = v
        tr = self.tr(obj, prop)
        tr.add(t, cur, 'step')
        tr.add(t + dur, v, e)
        return t + dur

    # ---------------------------------------------------------- personajes
    def place(self, who, x, y, scale=None, **kw):
        self.chars.add(who)
        self.set(who, 'x', x); self.set(who, 'y', y)
        if scale is not None: self.set(who, 'scale', scale)
        for k, v in kw.items():
            if k in ('arms',) and isinstance(v, str): v = POSE[v]
            self.set(who, k, v)
    def move(self, who, x=None, y=None, dx=0, dy=0, dur=1.0, at=None, e='io', scale=None, rot=None):
        t = self.t if at is None else at
        if x is None: x = self.get(who, 'x', t) + dx
        if y is None: y = self.get(who, 'y', t) + dy
        self.anim(who, 'x', x, dur, t, e); self.anim(who, 'y', y, dur, t, e)
        if scale is not None: self.anim(who, 'scale', scale, dur, t, e)
        if rot is not None: self.anim(who, 'rot', rot, dur, t, e)
        return t + dur
    def expr(self, who, e, at=None):
        self.set(who, 'expr', e, at)
    def pose(self, who, p, at=None, dur=0.25):
        v = POSE[p] if isinstance(p, str) else p
        self.anim(who, 'arms', v, dur, at, 'out')
    def look(self, who, target, at=None):
        """target: None (auto), (lx,ly) tuple or nombre de personaje"""
        self.set(who, 'look', target, at)
    def hide(self, who, at=None):
        self.set(who, 'hidden', True, at)
    def show(self, who, at=None):
        self.set(who, 'hidden', False, at)
    def all(self):
        return sorted(self.chars)

    # ---------------------------------------------------------- tiempo
    def wait(self, d):
        self.t += d
        return self.t

    # ---------------------------------------------------------- diálogo
    def say(self, who, text, expr=None, pose=None, look=None, at=None, gap=0.34, bubble=True, gain=1.0, then=None):
        t0 = self.t if at is None else at
        path, d, env = self.tts(who, text)
        if expr: self.expr(who, expr, t0)
        if pose: self.pose(who, pose, t0)
        if look is not None: self.look(who, look, t0)
        self.audio.append((t0, path, gain, who))
        self.lips.append((who, t0, env, d))
        self.speakers.append((who, t0, t0 + d))
        if bubble:
            self.bubbles.append(dict(who=who, text=text, t0=t0, t1=t0 + d + 0.45))
        self.lines.append((who, text))
        self.ac_lines.append((t0, t0 + d, who, self.ac_on))
        if then:
            self.expr(who, then, t0 + d)
        if at is None:
            self.t = t0 + d + gap
        return t0, t0 + d
    def n(self, text, gap=0.25, at=None):
        return self.say('N', text, gap=gap, at=at, bubble=False)

    # ---------------------------------------------------------- cámara y escena
    def cam(self, x=None, y=None, zoom=None, dur=0.0, at=None, e='io', rot=None):
        t = self.t if at is None else at
        for p, v in (('x', x), ('y', y), ('zoom', zoom), ('rot', rot)):
            if v is None: continue
            if dur <= 0: self.set('cam', p, v, t)
            else: self.anim('cam', p, v, dur, t, e)
    def shake(self, amp=14, dur=0.6, at=None):
        t = self.t if at is None else at
        self.events.append(dict(kind='shake', t0=t, t1=t + dur, amp=amp))
    def bg(self, kind, at=None):
        self.set('scene', 'bg', kind, at)
    def sound(self, name, at=None, gain=1.0):
        t = self.t if at is None else at
        self.sfx.append((t, name, gain))
    def cue(self, name, at=None):
        t = self.t if at is None else at
        self.music_events.append((t, name))
    def fx(self, kind, at=None, dur=1.0, **kw):
        t = self.t if at is None else at
        ev = dict(kind=kind, t0=t, t1=t + dur, seed=random.random() * 1000)
        ev.update(kw)
        self.events.append(ev)
        return ev
    def banner(self, label, title, color='#e0333c', at=None, dur=2.6):
        return self.fx('banner', at=at, dur=dur, label=label, title=title, color=color)
    def stamp(self, text, x=960, y=760, color='#f7c325', at=None, dur=1.6, rot=-6, size=92, sub=None):
        return self.fx('stamp', at=at, dur=dur, text=text, x=x, y=y, color=color, rot=rot, size=size, sub=sub)
    def mark(self, who, sym='!', at=None, dur=1.0):
        return self.fx('mark', at=at, dur=dur, who=who, sym=sym)
    def flash(self, at=None, dur=0.35, color=(1, 1, 1)):
        return self.fx('flash', at=at, dur=dur, color=color)
    def crack(self, cid, pts, dur=0.8, at=None, width=26, seed=None, style='lava', jag=13):
        t = self.t if at is None else at
        rnd = random.Random(seed if seed is not None else hash(cid) % 10000)
        out = []
        for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
            L = math.hypot(x1 - x0, y1 - y0)
            n = max(1, int(L / 22))
            nx, ny = -(y1 - y0) / (L + 1e-6), (x1 - x0) / (L + 1e-6)
            for i in range(n):
                k = i / n
                off = rnd.uniform(-jag, jag) if i else 0
                out.append((x0 + (x1 - x0) * k + nx * off, y0 + (y1 - y0) * k + ny * off))
        out.append(pts[-1])
        self.cracks[cid] = dict(pts=out, t0=t, dur=dur, width=width, style=style)
        self.set(cid, 'open', 1.0, t)
        return cid
    def prop(self, pid, kind, x, y, at=None, scale=1.0, rot=0.0, alpha=1.0, layer=1, **kw):
        t = self.t if at is None else at
        if pid not in self.props:
            self.props[pid] = dict(kind=kind, layer=layer, params=kw)
            self.set(pid, 'alpha', 0.0, 0)
        else:
            self.props[pid]['params'].update(kw)
        self.set(pid, 'x', x, t); self.set(pid, 'y', y, t); self.set(pid, 'scale', scale, t)
        self.set(pid, 'rot', rot, t); self.set(pid, 'alpha', alpha, t)
    def pset(self, pid, key, v, at=None, dur=0.0, e='io'):
        if dur > 0: self.anim(pid, key, v, dur, at, e)
        else: self.set(pid, key, v, at)
    def pmove(self, pid, x=None, y=None, dur=1.0, at=None, e='io', **kw):
        t = self.t if at is None else at
        if x is not None: self.anim(pid, 'x', x, dur, t, e)
        if y is not None: self.anim(pid, 'y', y, dur, t, e)
        for k, v in kw.items(): self.anim(pid, k, v, dur, t, e)
        return t + dur
    def attach(self, pid, who, side=1, at=None, dx=0, dy=0):
        self.set(pid, 'attach', (who, side, dx, dy), at)
    def detach(self, pid, at=None):
        self.set(pid, 'attach', None, at)
    def rope(self, rid, a, b, at=None, sag=40, until=None, color='#c8a165', tension_track=True):
        """a, b: (who, side) o (x,y)"""
        t = self.t if at is None else at
        self.events.append(dict(kind='rope', t0=t, t1=until if until else 1e9, a=a, b=b, sag=sag, rid=rid, color=color))
    def end_rope(self, rid, at=None):
        t = self.t if at is None else at
        for e in self.events:
            if e['kind'] == 'rope' and e['rid'] == rid and e['t1'] > t:
                e['t1'] = t
    def hud(self, key, v, at=None, dur=0.0):
        if dur > 0: self.anim('hud', key, v, dur, at, 'lin')
        else: self.set('hud', key, v, at)

    def ac(self, on=True, wide=None):
        self.ac_on = on
        if wide: self.wide = wide
    def direct(self):
        from engine import CH
        prev = None; last_end = -1
        for (t0, t1, who, on) in sorted(self.ac_lines):
            if not on:
                prev = who if who != 'N' else prev; continue
            if who == 'N':
                x, y, z = self.wide
            else:
                fx, fy = self.get(who, 'x', t0), self.get(who, 'y', t0)
                E = CH[who]['eye'] * 1.45
                z = min(1.9, 95.0 / E)
                x, y = fx, fy + E * 0.4
                if prev and prev != who and prev in self.chars and prev != 'N' and t0 - last_end < 4.0:
                    px, py = self.get(prev, 'x', t0), self.get(prev, 'y', t0)
                    if not self.get(prev, 'hidden', t0, False):
                        dist = max(abs(px - fx) + 500, abs(py - fy) * 1.8 + 500)
                        z2 = min(z, 1450.0 / dist)
                        if z2 > 0.45:
                            x, y, z = (fx + px) / 2, (fy + py) / 2 + E * 0.3, z2
            ts = max(0, t0 - 0.25)
            for p, v in (('x', x), ('y', y), ('zoom', z)):
                self.anim('cam', p, v, 0.45, ts, 'io')
            prev = who if who != 'N' else prev; last_end = t1

    @property
    def duration(self):
        return self.t + self.tail
