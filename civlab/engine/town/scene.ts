// "In this town" Shorts: close-up 2D scenes with a recurring protagonist.
// An episode is a list of shots; each shot has a set, a camera move, actors with
// keyframed actions (walk / talk / laugh...), speech bubbles, props and effects.
// Same render pipeline as the civilization episodes (draw(g, t) per frame).
import type { Ctx } from '../core/platform.js';
import { FONT_TITLE, FONT_UI } from '../core/platform.js';
import { clamp, easeInOut, easeOut, easeOutBack, shade } from '../core/math.js';
import { hash01 } from '../core/rng.js';
import { drawChar, randomLook, type Look, type Act, type Face } from './chars.js';
import { drawSet, type SetOpts } from './sets.js';

export interface Key { at: number; act?: Act; face?: Face; x?: number; flip?: boolean; look?: number }
export interface ActorCfg { who: string; x: number; z?: number; flip?: boolean; act?: Act; face?: Face; keys?: Key[]; say?: { at: number; d: number; text: string }[]; badge?: string; scale?: number }
export interface PropCfg { kind: string; x: number; y?: number; z?: number; at?: number; d?: number; text?: string; size?: number; to?: [number, number] }
export interface ShotCfg {
  t: number; set: string; opts?: SetOpts & { doorKeys?: [number, number][] };
  cam: { x: number; y?: number; zoom: number; toX?: number; toY?: number; toZoom?: number; shake?: [number, number][] };
  actors?: ActorCfg[]; crowd?: { n: number; x0: number; x1: number; z?: number; act?: Act; face?: Face; seed?: number; kids?: boolean; keys?: Key[] }; props?: PropCfg[];
  fx?: { kind: 'confetti' | 'flash' | 'sparkles' | 'hearts' | 'tears' | 'question'; at: number; d?: number; x?: number; y?: number }[];
}
export interface TownEpisode {
  kind: 'town'; id: string; title?: string; fps?: number; duration: number;
  cast: Record<string, Look>;
  shots: ShotCfg[];
  texts?: { t: number; d: number; text: string; style?: 'caption' | 'title' | 'big' }[];
  audio?: any; sfx?: { t: number; sfx: string; gain?: number }[];
}

export class TownScene {
  W: number; H: number;
  constructor(public ep: TownEpisode, format: 'short' | 'long' = 'short', res = 1080) {
    if (format === 'short') { this.W = res; this.H = Math.round(res * 16 / 9); } else { this.W = Math.round(res * 16 / 9); this.H = res; }
    ep.shots.sort((a, b) => a.t - b.t);
  }
  private shotAt(t: number) { let i = 0; for (let k = 0; k < this.ep.shots.length; k++) if (this.ep.shots[k].t <= t) i = k; return i; }

  draw(g: Ctx, t: number) {
    const { W, H } = this, si = this.shotAt(t), sh = this.ep.shots[si];
    const t0 = sh.t, t1 = this.ep.shots[si + 1]?.t ?? this.ep.duration, lt = t - t0, u = clamp(lt / Math.max(0.01, t1 - t0));
    g.setTransform(1, 0, 0, 1, 0, 0);
    // camera: eased move inside the shot + a gentle handheld drift
    const e = easeInOut(u), c = sh.cam;
    let cx = c.x + ((c.toX ?? c.x) - c.x) * e, cy = (c.y ?? -1.2) + (((c.toY ?? c.y) ?? -1.2) - (c.y ?? -1.2)) * e;
    const zoomU = (c.zoom + ((c.toZoom ?? c.zoom * 1.06) - c.zoom) * e) * W / 1080;
    cx += Math.sin(t * 0.7) * 0.02; cy += Math.cos(t * 0.9) * 0.015;
    for (const [at, amp] of c.shake ?? []) if (lt >= at && lt < at + 0.6) { const k = 1 - (lt - at) / 0.6; cx += Math.sin(t * 61) * 0.06 * amp * k; cy += Math.cos(t * 53) * 0.06 * amp * k; }
    const ox = W / 2 - cx * zoomU, oy = H * 0.5 - cy * zoomU;
    const view = { x0: (0 - ox) / zoomU, x1: (W - ox) / zoomU, y0: (0 - oy) / zoomU, y1: (H - oy) / zoomU, zoom: zoomU };
    g.fillStyle = '#7ec8ef'; g.fillRect(0, 0, W, H);
    g.setTransform(zoomU, 0, 0, zoomU, ox, oy);
    const opts = { ...(sh.opts ?? {}) } as SetOpts & { doorKeys?: [number, number][] };
    if (opts.doorKeys) { let d = 0; for (let k = 0; k < opts.doorKeys.length; k++) { const [a, v] = opts.doorKeys[k], nx = opts.doorKeys[k + 1]; if (lt >= a) d = nx && lt < nx[0] ? v + (nx[1] - v) * easeInOut((lt - a) / (nx[0] - a)) : v; } opts.door = d; }
    drawSet(g, sh.set, view, t, opts);

    // actors (crowd + named), back to front
    const items: { z: number; f: () => void }[] = [];
    const actors: (ActorCfg & { look: Look })[] = [];
    if (sh.crowd) for (let i = 0; i < sh.crowd.n; i++) {
      const seed = (sh.crowd.seed ?? si * 13) * 100 + i, x = sh.crowd.x0 + (sh.crowd.x1 - sh.crowd.x0) * (sh.crowd.n === 1 ? 0.5 : i / (sh.crowd.n - 1)) + (hash01(seed, 1) - 0.5) * 0.3;
      actors.push({ who: `crowd${i}`, x, z: (sh.crowd.z ?? 0.4) + (i % 2) * 0.18, flip: x > cx, act: sh.crowd.act ?? 'idle', face: sh.crowd.face, keys: sh.crowd.keys, look: randomLook(seed, { kid: sh.crowd.kids }) });
    }
    for (const a of sh.actors ?? []) actors.push({ ...a, look: this.ep.cast[a.who] ?? randomLook(hash01(a.who.length, 3) * 999) });
    for (const a of actors) {
      const st = this.actorState(a, lt), z = a.z ?? 0, sc = (1 - z * 0.32) * (a.scale ?? 1), yy = -z * 0.55;
      items.push({ z, f: () => {
        g.save(); g.translate(st.x, yy); g.scale(sc, sc);
        drawChar(g, a.look, { act: st.act, face: st.face, t: t + hash01(a.who.length, a.x) * 5, talking: st.talking, look: st.look }, st.flip);
        g.restore();
        if (a.badge) this.badge(g, st.x, yy - (a.look.height ?? 1.7) * sc - 0.25, a.badge, zoomU, lt);
      } });
    }
    for (const p of sh.props ?? []) items.push({ z: p.z ?? 0.01, f: () => this.prop(g, p, lt, t) });
    items.sort((a, b) => b.z - a.z).forEach(it => it.f());

    // night: everything in the shot gets a cool, dark wash (windows and lamps stay warm in the set)
    if (opts.night) { g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 0.45 * opts.night; g.globalCompositeOperation = 'multiply'; g.fillStyle = '#3a3f7a'; g.fillRect(0, 0, W, H); g.restore(); g.setTransform(zoomU, 0, 0, zoomU, ox, oy); }
    // effects in world space
    for (const f of sh.fx ?? []) { const age = lt - f.at; if (age < 0 || age > (f.d ?? 2.5)) continue; this.fx(g, f.kind, f.x ?? cx, f.y ?? cy, age, f.d ?? 2.5, view); }

    // speech bubbles (screen space)
    g.setTransform(1, 0, 0, 1, 0, 0);
    const S = (x: number, y: number) => [x * zoomU + ox, y * zoomU + oy];
    for (const a of actors) for (const b of a.say ?? []) {
      const age = lt - b.at; if (age < 0 || age > b.d) continue;
      const st = this.actorState(a, lt), z = a.z ?? 0, sc = (1 - z * 0.32) * (a.scale ?? 1), [hx, hy] = S(st.x, -z * 0.55 - (a.look.height ?? 1.7) * sc);
      this.bubble(g, hx, hy, b.text, age, b.d);
    }
    // flashes / transitions
    const cut = lt; if (si > 0 && cut < 0.12) { g.fillStyle = `rgba(255,255,255,${0.35 * (1 - cut / 0.12)})`; g.fillRect(0, 0, W, H); }
    for (const f of sh.fx ?? []) if (f.kind === 'flash') { const age = lt - f.at; if (age >= 0 && age < 0.5) { g.fillStyle = `rgba(255,255,255,${1 - age / 0.5})`; g.fillRect(0, 0, W, H); } }
    // vignette
    const vg = g.createRadialGradient(W / 2, H * 0.5, H * 0.35, W / 2, H * 0.5, H * 0.75); vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(0,0,0,0.28)'); g.fillStyle = vg; g.fillRect(0, 0, W, H);
    this.texts(g, t);
  }

  /** Interpolated state of an actor at shot-local time lt. */
  actorState(a: ActorCfg, lt: number) {
    let act: Act = a.act ?? 'idle', face = a.face, flip = !!a.flip, look = 0, talking = false;
    const keys = (a.keys ?? []).slice().sort((p, q) => p.at - q.at);
    for (const K of keys) if (lt >= K.at) { if (K.act) act = K.act; if (K.face) face = K.face; if (K.flip != null) flip = K.flip; if (K.look != null) look = K.look; }
    // position: walk between x keyframes (leave at the previous key's time, arrive at K.at)
    let x = a.x, prevX = a.x, prevT = 0;
    for (const K of keys) {
      if (K.x == null) continue;
      if (lt < K.at) {
        if (lt >= prevT && Math.abs(K.x - prevX) > 0.01) { const w = (lt - prevT) / Math.max(0.01, K.at - prevT); x = prevX + (K.x - prevX) * w; act = Math.abs(K.x - prevX) / (K.at - prevT) > 1.6 ? 'run' : 'walk'; flip = K.x < prevX; }
        else x = prevX;
        prevX = NaN; break;
      }
      prevX = K.x; prevT = K.at; x = K.x;
    }
    for (const b of a.say ?? []) if (lt >= b.at && lt < b.at + b.d * 0.8) talking = true;
    return { x, act, face, flip, look, talking };
  }

  private bubble(g: Ctx, hx: number, hy: number, text: string, age: number, d: number) {
    const s = this.W / 1080, k = easeOutBack(clamp(age / 0.25)) * clamp((d - age) / 0.2);
    if (k <= 0) return;
    const size = 46 * s; g.font = `${size}px ${FONT_UI}`;
    const lines = wrapText(g, text, this.W * 0.62), tw = Math.max(...lines.map(l => g.measureText(l).width)), w = tw + 60 * s, h = lines.length * size * 1.15 + 40 * s;
    const bx = clamp(hx - w / 2, 30 * s, this.W - w - 30 * s), by = Math.max(140 * s, hy - h - 70 * s);
    g.save(); g.translate(bx + w / 2, by + h); g.scale(k, k); g.translate(-(bx + w / 2), -(by + h));
    g.fillStyle = '#ffffff'; g.strokeStyle = '#2a2230'; g.lineWidth = 6 * s;
    g.beginPath(); g.roundRect(bx, by, w, h, 34 * s); g.fill(); g.stroke();
    const tx = clamp(hx, bx + 40 * s, bx + w - 40 * s);
    g.beginPath(); g.moveTo(tx - 22 * s, by + h - 3 * s); g.lineTo(tx + 6 * s, by + h + 46 * s); g.lineTo(tx + 26 * s, by + h - 3 * s); g.closePath(); g.fill(); g.stroke();
    g.fillStyle = '#ffffff'; g.fillRect(tx - 19 * s, by + h - 8 * s, 42 * s, 9 * s);
    g.fillStyle = '#2a2230'; g.textAlign = 'center'; g.textBaseline = 'middle';
    lines.forEach((l, i) => g.fillText(l, bx + w / 2, by + 20 * s + size * 0.6 + i * size * 1.15));
    g.restore();
  }

  private badge(g: Ctx, x: number, y: number, text: string, zoom: number, lt: number) {
    const s = zoom / 400, k = easeOutBack(clamp(lt / 0.4));
    g.save(); g.translate(x, y); g.scale(k * 0.0042 * Math.min(1.4, 500 / zoom), k * 0.0042 * Math.min(1.4, 500 / zoom)); void s;
    g.font = `40px ${FONT_TITLE}`; const w = g.measureText(text).width + 40;
    g.fillStyle = text.includes('100') && !text.includes('1000') ? '#9aa3ad' : '#ffd34a'; g.strokeStyle = '#2a2230'; g.lineWidth = 5;
    g.beginPath(); g.roundRect(-w / 2, -30, w, 60, 30); g.fill(); g.stroke();
    g.fillStyle = '#2a2230'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(text, 0, 2);
    g.restore();
  }

  private prop(g: Ctx, p: PropCfg, lt: number, t: number) {
    if (p.at != null && (lt < p.at || (p.d != null && lt > p.at + p.d))) return;
    const age = lt - (p.at ?? 0), y = p.y ?? 0, sz = p.size ?? 1, OUTL = '#2a2230';
    const box = (x: number, yy: number, w: number, h: number, col: string, r = 0.05) => { g.beginPath(); g.roundRect(x, yy, w, h, r); g.fillStyle = col; g.fill(); g.strokeStyle = OUTL; g.lineWidth = 0.025; g.stroke(); };
    g.save(); g.translate(p.x, y); g.scale(sz, sz);
    switch (p.kind) {
      case 'equation': { // floating glowing formula
        const fl = Math.sin(t * 1.5 + p.x) * 0.08, a = clamp(age / 0.5);
        g.globalAlpha = a * 0.9; g.font = `0.26px ${FONT_TITLE}`; g.textAlign = 'center'; g.textBaseline = 'middle';
        g.fillStyle = 'rgba(120,220,255,0.35)'; g.fillText(p.text ?? 'E=mc²', 0.02, fl + 0.02); g.fillStyle = '#7fe0ff'; g.fillText(p.text ?? 'E=mc²', 0, fl);
        break;
      }
      case 'chess': box(-0.45, -0.75, 0.9, 0.08, '#8a5a3a'); box(-0.08, -0.67, 0.16, 0.67, '#6b4a2a');
        for (let i = 0; i < 6; i++) { g.fillStyle = (i % 2) ? '#f2efe6' : '#2a2230'; g.fillRect(-0.42 + i * 0.14, -0.79, 0.14, 0.04); }
        for (const [x, c] of [[-0.3, '#f2efe6'], [0.1, '#2a2230'], [0.25, '#f2efe6']] as const) { g.beginPath(); g.moveTo(x - 0.04, -0.8); g.lineTo(x, -0.95); g.lineTo(x + 0.04, -0.8); g.closePath(); g.fillStyle = c; g.fill(); g.strokeStyle = OUTL; g.lineWidth = 0.01; g.stroke(); }
        break;
      case 'desk': box(-0.6, -0.6, 1.2, 0.1, '#c98d52'); box(-0.55, -0.5, 0.08, 0.5, '#8a5a3a'); box(0.47, -0.5, 0.08, 0.5, '#8a5a3a'); break;
      case 'sandwich': {
        const spin = p.text === 'fall' ? age * 9 : 0, fall = p.text === 'fall' ? Math.min(1, age * age * 2) * 0.9 : 0;
        g.translate(0, fall); g.rotate(spin);
        box(-0.16, -0.05, 0.32, 0.06, '#e8c27a', 0.03); g.fillStyle = '#5aa64a'; g.fillRect(-0.17, 0.0, 0.34, 0.03); g.fillStyle = '#e2483d'; g.fillRect(-0.15, 0.025, 0.3, 0.03); box(-0.16, 0.05, 0.32, 0.06, '#e8c27a', 0.03);
        break;
      }
      case 'robot': {
        const bob = Math.sin(t * 4) * 0.03, push = p.text === 'push' ? Math.sin(t * 6) * 0.05 : 0;
        box(-0.35, -1.5 + bob, 0.7, 0.75, '#c9d3da', 0.08); box(-0.25, -1.95 + bob, 0.5, 0.42, '#dfe7ee', 0.08);
        g.fillStyle = '#2a2230'; g.fillRect(-0.18, -1.85 + bob, 0.36, 0.14); g.fillStyle = '#6ff3ff'; g.fillRect(-0.12 + Math.sin(t * 3) * 0.05, -1.82 + bob, 0.1, 0.08);
        box(0.3 + push, -1.35 + bob, 0.55, 0.12, '#9aa3ad'); box(-0.15, -0.75, 0.12, 0.75, '#7d8895'); box(0.05, -0.75, 0.12, 0.75, '#7d8895');
        break;
      }
      case 'laser': { // beam from (0,y) to p.to, only while active
        const [x1, y1] = p.to ?? [3, -1.5], fl = 0.7 + 0.3 * Math.sin(t * 40);
        g.lineCap = 'round'; g.strokeStyle = `rgba(255,60,80,${0.35 * fl})`; g.lineWidth = 0.22; g.beginPath(); g.moveTo(0, 0); g.lineTo(x1 - p.x, y1 - y); g.stroke();
        g.strokeStyle = '#fff0f0'; g.lineWidth = 0.05; g.stroke();
        g.fillStyle = `rgba(255,200,120,${fl})`; g.beginPath(); g.arc(x1 - p.x, y1 - y, 0.18 * fl, 0, 7); g.fill();
        break;
      }
      case 'machine': box(-0.5, -1.1, 1.0, 1.1, '#5d6b7c', 0.08); box(-0.3, -0.9, 0.6, 0.35, '#2a2f38', 0.04); g.fillStyle = '#7dffb0'; g.fillRect(-0.25, -0.85 + ((t * 2) % 1) * 0.25, 0.5, 0.04); box(0.35, -1.5, 0.1, 0.5, '#9aa3ad'); g.beginPath(); g.arc(0.4, -1.55, 0.08, 0, 7); g.fillStyle = Math.sin(t * 8) > 0 ? '#ff5a5a' : '#ffd34a'; g.fill(); break;
      case 'paper': { const n = 6; for (let i = 0; i < n; i++) { const a = (age * 0.8 + i / n) % 1; g.save(); g.translate((hash01(i, 3) - 0.5) * 1.6, -1.2 - a * 1.2); g.rotate(a * 6 + i); box(-0.09, -0.12, 0.18, 0.24, '#ffffff', 0.01); g.restore(); } break; }
      case 'books': for (let i = 0; i < 4; i++) box(-0.22 + (i % 2) * 0.03, -0.12 - i * 0.12, 0.44, 0.11, ['#d6546a', '#4f7ad6', '#ffd34a', '#5aa67a'][i], 0.02); break;
      case 'baby': { // tiny genius in a highchair-free sitting pose
        g.translate(0, 0); drawChar(g, { height: 0.75, skin: '#f6d5b8', hairStyle: 'bald', hair: '#e3c27a', top: '#ffd34a', pants: '#ffd34a', shoes: '#ffffff', glasses: true }, { act: (p.text as Act) ?? 'write', t, face: 'focused' }); break;
      }
      case 'board': box(-0.8, -2.0, 1.6, 1.0, '#2f5d4a', 0.04); box(-0.06, -1.0, 0.12, 1.0, '#8a5a3a'); g.fillStyle = '#fff'; g.font = `0.16px ${FONT_UI}`; g.textAlign = 'center'; g.textBaseline = 'middle'; (p.text ?? '∫ x² dx|= x³/3').split('|').forEach((l, i) => g.fillText(l, 0, -1.7 + i * 0.25, 1.4)); break;
      case 'sign': box(-0.6, -0.4, 1.2, 0.5, '#fff8e8'); g.fillStyle = '#c23b3b'; g.font = `0.28px ${FONT_TITLE}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(p.text ?? 'PULL', 0, -0.14, 1.1); break;
      case 'meter': { // IQ meter: needle sweeping
        box(-0.6, -1.1, 1.2, 0.7, '#fff8e8'); g.strokeStyle = OUTL; g.lineWidth = 0.03; g.beginPath(); g.arc(0, -0.5, 0.45, Math.PI, 0); g.stroke();
        const v = clamp(age / 1.2) * (p.text === 'low' ? 0.15 : 0.97), a = Math.PI * (1 + v);
        g.strokeStyle = '#c23b3b'; g.lineWidth = 0.04; g.beginPath(); g.moveTo(0, -0.5); g.lineTo(Math.cos(a) * 0.4, -0.5 + Math.sin(a) * 0.4); g.stroke();
        g.fillStyle = OUTL; g.font = `0.13px ${FONT_TITLE}`; g.textAlign = 'center'; g.fillText('IQ', 0, -0.72); break;
      }
    }
    g.restore();
  }

  private fx(g: Ctx, kind: string, x: number, y: number, age: number, d: number, v: { x0: number; x1: number; y0: number; y1: number }) {
    if (kind === 'confetti') for (let i = 0; i < 120; i++) {
      const sx = v.x0 + hash01(i, 1) * (v.x1 - v.x0), fall = age * (1.2 + hash01(i, 2) * 1.5), sy = v.y0 - 0.5 + fall + hash01(i, 3) * 1.5;
      g.save(); g.translate(sx + Math.sin(age * 3 + i) * 0.15, sy); g.rotate(age * 5 + i); g.fillStyle = ['#e2483d', '#ffd34a', '#4f7ad6', '#5aa67a', '#d65b9e'][i % 5]; g.fillRect(-0.05, -0.025, 0.1, 0.05); g.restore();
    }
    if (kind === 'sparkles') for (let i = 0; i < 16; i++) { const a = i / 16 * 6.28, r = 0.3 + age * 0.9; g.fillStyle = `rgba(255,230,120,${1 - age / d})`; g.beginPath(); g.arc(x + Math.cos(a) * r, y + Math.sin(a) * r, 0.05, 0, 7); g.fill(); }
    if (kind === 'hearts') for (let i = 0; i < 6; i++) { const ph = (age * 0.6 + i / 6) % 1; g.fillStyle = `rgba(230,70,100,${1 - ph})`; const hx = x + (hash01(i, 4) - 0.5) * 0.8, hy = y - ph * 1.2; g.beginPath(); g.arc(hx - 0.05, hy, 0.06, 0, 7); g.arc(hx + 0.05, hy, 0.06, 0, 7); g.moveTo(hx - 0.11, hy + 0.02); g.lineTo(hx, hy + 0.15); g.lineTo(hx + 0.11, hy + 0.02); g.fill(); }
    if (kind === 'question') { const k = easeOut(clamp(age / 0.3)); g.fillStyle = '#ffd34a'; g.strokeStyle = '#2a2230'; g.lineWidth = 0.03; g.font = `${0.5 * k}px ${FONT_TITLE}`; g.textAlign = 'center'; g.strokeText('?', x, y - Math.sin(age * 3) * 0.05); g.fillText('?', x, y - Math.sin(age * 3) * 0.05); }
    if (kind === 'tears') for (let i = 0; i < 2; i++) { const ph = (age * 1.4 + i * 0.5) % 1; g.fillStyle = 'rgba(120,190,255,0.85)'; g.beginPath(); g.ellipse(x + (i ? 0.08 : -0.02), y + ph * 0.35, 0.025, 0.04, 0, 0, 7); g.fill(); }
  }

  private texts(g: Ctx, t: number) {
    const { W, H } = this, s = W / 1080;
    for (const tx of this.ep.texts ?? []) {
      const age = t - tx.t; if (age < 0 || age > tx.d) continue;
      const k = easeOutBack(clamp(age / 0.22)), out = clamp((tx.d - age) / 0.15);
      g.save(); g.globalAlpha = out;
      const style = tx.style ?? 'caption';
      const size = (style === 'title' ? 92 : style === 'big' ? 120 : 68) * s, y = style === 'title' ? H * 0.16 : style === 'big' ? H * 0.42 : H * 0.7;
      g.font = `${size}px ${FONT_TITLE}`; const lines = wrapText(g, tx.text.toUpperCase(), W * 0.86);
      g.translate(W / 2, y); g.scale(0.85 + 0.15 * k, 0.85 + 0.15 * k);
      lines.forEach((l, i) => {
        const ly = (i - (lines.length - 1) / 2) * size * 1.08;
        g.lineJoin = 'round'; g.strokeStyle = '#1a1420'; g.lineWidth = size * 0.22; g.textAlign = 'center'; g.textBaseline = 'middle'; g.strokeText(l, 0, ly);
        g.fillStyle = style === 'caption' && i === lines.length - 1 && lines.length > 0 ? '#ffffff' : '#ffe14a'; if (style !== 'caption') g.fillStyle = '#ffe14a'; g.fillText(l, 0, ly);
      });
      g.restore();
    }
  }

  /** Sound cues: cuts, bubbles, footsteps, effects + the episode's manual list. */
  cues(win: { from: number; to: number }) {
    const ev: { t: number; sfx: string; gain: number; pan: number }[] = [];
    const add = (t: number, sfx: string, gain: number, pan = 0) => { if (t >= win.from && t <= win.to) ev.push({ t: +(t - win.from).toFixed(3), sfx, gain, pan }); };
    this.ep.shots.forEach((sh, i) => {
      if (i > 0) add(sh.t, 'whoosh', 0.35);
      for (const a of sh.actors ?? []) {
        for (const b of a.say ?? []) add(sh.t + b.at, 'pop', 0.5);
        for (let lt = 0; lt < (this.ep.shots[i + 1]?.t ?? this.ep.duration) - sh.t; lt += 0.32) { const st = this.actorState(a, lt); if (st.act === 'walk' || st.act === 'run') add(sh.t + lt, 'chop', 0.12, 0); }
      }
      for (const f of sh.fx ?? []) {
        const tt = sh.t + f.at;
        if (f.kind === 'confetti') { add(tt, 'fanfare', 0.8); add(tt + 0.1, 'coins', 0.4); }
        if (f.kind === 'flash') add(tt, 'bigboom', 0.5);
        if (f.kind === 'sparkles') add(tt, 'chime', 0.6);
        if (f.kind === 'question') add(tt, 'ui', 0.5);
      }
      for (const p of sh.props ?? []) { if (p.kind === 'laser') add(sh.t + (p.at ?? 0), 'laser', 0.7); if (p.kind === 'robot') add(sh.t + (p.at ?? 0), 'servo', 0.6); }
      for (const [at] of sh.cam.shake ?? []) add(sh.t + at, 'boom', 0.5);
    });
    for (const x of this.ep.sfx ?? []) add(x.t, x.sfx, x.gain ?? 0.8);
    return ev.sort((a, b) => a.t - b.t);
  }
}

export function wrapText(g: Ctx, text: string, maxW: number) {
  const words = text.split(' '), out: string[] = []; let cur = '';
  for (const w of words) { const n = cur ? cur + ' ' + w : w; if (g.measureText(n).width > maxW && cur) { out.push(cur); cur = w; } else cur = n; }
  if (cur) out.push(cur); return out;
}
void shade;
