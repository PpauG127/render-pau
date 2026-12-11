// Cinematic camera: keyframes with easing, dynamic targets (civs, villagers,
// boats), gentle drift so the world never feels frozen, and per-format framing.
import type { CameraKey } from '../config/schema.js';
import type { Chronicle } from '../sim/sim.js';
import { EASES, lerp, clamp } from '../core/math.js';
import { P } from '../core/proj.js';

export interface Cam { x: number; y: number; zoom: number; /** screen-units across short side */ view: number }
/** Resolves dynamic targets (villagers, boats) to world tile coords at time t. */
export type TargetResolver = (target: string, t: number) => [number, number] | null;

export function islandBounds(ch: Chronicle) {
  let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
  const W = ch.world.W;
  for (const list of ch.world.islandTiles) for (const k of list) {
    const [sx, sy] = P(k % W + 0.5, Math.floor(k / W) + 0.5);
    x0 = Math.min(x0, sx); x1 = Math.max(x1, sx); y0 = Math.min(y0, sy); y1 = Math.max(y1, sy);
  }
  return { x0, y0, x1, y1 };
}

export class Camera {
  constructor(private ch: Chronicle, private keys: CameraKey[], private W: number, private H: number, private resolve: TargetResolver) {
    if (!keys.length) this.keys = [{ t: 0, target: 'world' }];
  }

  /** Screen-space centre + view for one key at time t. */
  private frame(k: CameraKey, t: number): { sx: number; sy: number; view: number } {
    const aspect = this.W / this.H, short = Math.min(this.W, this.H);
    const fit = (x0: number, y0: number, x1: number, y1: number, pad = 1.15) => {
      const w = (x1 - x0) * pad, h = (y1 - y0) * pad;
      // view is measured across the short side
      const need = Math.max(w / (this.W / short), h / (this.H / short));
      return { sx: (x0 + x1) / 2, sy: (y0 + y1) / 2, view: need };
    };
    let res: { sx: number; sy: number; view: number };
    const tg = k.target ?? '';
    if (k.x != null && k.y != null && !tg) { const [sx, sy] = P(k.x, k.y); res = { sx, sy, view: k.view ?? 22 }; }
    else if (tg === 'world') { const b = islandBounds(this.ch); res = fit(b.x0, b.y0 - 2, b.x1, b.y1, 1.12); }
    else if (tg.startsWith('civ:')) {
      const c = this.ch.civs.find(c => c.id === tg.slice(4)); const [sx, sy] = c ? P(c.cx, c.cy) : [0, 0];
      res = { sx, sy: sy - 0.8, view: 18 };
    } else if (tg.startsWith('island:')) {
      const c = this.ch.civs.find(c => c.id === tg.slice(7)) ?? this.ch.civs[0];
      const W = this.ch.world.W; let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
      for (const kk of this.ch.world.islandTiles[c.island]) { const [sx, sy] = P(kk % W + 0.5, Math.floor(kk / W) + 0.5); x0 = Math.min(x0, sx); x1 = Math.max(x1, sx); y0 = Math.min(y0, sy); y1 = Math.max(y1, sy); }
      res = fit(x0, y0 - 2, x1, y1, 1.08);
    } else if (tg.startsWith('battle:')) {
      const bt = this.ch.battles[+tg.split(':')[1] || 0];
      const [sx, sy] = bt ? P(bt.x, bt.y) : [0, 0]; res = { sx, sy: sy - 0.5, view: 9 };
    } else if (tg.startsWith('fleet:')) {
      const p = this.resolve(tg, t); const [sx, sy] = p ? P(p[0], p[1]) : [0, 0]; res = { sx, sy, view: 10 };
    } else if (tg.startsWith('landing:')) {
      const bt = this.ch.battles[+tg.split(':')[1] || 0];
      const [sx, sy] = bt ? P(bt.landX ?? bt.x, bt.landY ?? bt.y) : [0, 0]; res = { sx, sy, view: 14 };
    } else if (tg.startsWith('between:')) {
      const [, a, b] = tg.split(':'); const A = this.ch.civs.find(c => c.id === a)!, B = this.ch.civs.find(c => c.id === b)!;
      const [ax, ay] = P(A.cx, A.cy), [bx, by] = P(B.cx, B.cy);
      res = fit(Math.min(ax, bx) - 8, Math.min(ay, by) - 8, Math.max(ax, bx) + 8, Math.max(ay, by) + 6, 1.05);
    } else {
      const p = this.resolve(tg, t);
      const [sx, sy] = p ? P(p[0], p[1]) : [0, 0];
      res = { sx, sy: sy - 0.3, view: 7 };
    }
    if (k.view != null) res.view = k.view;
    if (k.x != null && k.y != null && tg) { const [ox, oy] = P(k.x, k.y); res.sx += ox; res.sy += oy; }
    void aspect;
    return res;
  }

  /** Same keyframes framed for a viewport of a different width (split screen). */
  atSize(t: number, w: number): Cam { const W0 = this.W; this.W = w; const c = this.at(t); this.W = W0; return c; }

  at(t: number): Cam {
    const ks = this.keys;
    let i = 0; while (i + 1 < ks.length && ks[i + 1].t <= t) i++;
    const A = ks[i], B = ks[i + 1];
    const fa = this.frame(A, t);
    let sx = fa.sx, sy = fa.sy, view = fa.view;
    if (B && !B.cut && t >= A.t) {
      const fb = this.frame(B, t);
      const u = (EASES[B.ease ?? 'inOut'] ?? EASES.inOut)((t - A.t) / Math.max(0.001, B.t - A.t));
      sx = lerp(fa.sx, fb.sx, u); sy = lerp(fa.sy, fb.sy, u);
      view = Math.exp(lerp(Math.log(fa.view), Math.log(fb.view), u));
    }
    // living drift (slow Lissajous + breathing zoom), scaled by view size
    const dr = (B && !B.cut ? lerp(A.drift ?? 1, B.drift ?? 1, clamp((t - A.t) / Math.max(0.001, B.t - A.t))) : (A.drift ?? 1)) * view * 0.012;
    sx += Math.sin(t * 0.21) * dr; sy += Math.sin(t * 0.17 + 1.3) * dr * 0.6;
    view *= 1 + Math.sin(t * 0.13) * 0.012 * (A.drift ?? 1);
    // camera shake from explosions / quakes (deterministic)
    for (const sh of this.ch.shakes) {
      const age = t - sh.t; if (age < 0 || age > sh.dur) continue;
      const k = sh.amp * (1 - age / sh.dur) * view * 0.008;
      sx += (Math.sin(t * 53 + sh.t) + Math.sin(t * 31)) * 0.5 * k; sy += (Math.sin(t * 47 + 1 + sh.t) + Math.sin(t * 29)) * 0.5 * k;
    }
    const short = Math.min(this.W, this.H);
    return { x: sx, y: sy, view, zoom: short / view };
  }
}
