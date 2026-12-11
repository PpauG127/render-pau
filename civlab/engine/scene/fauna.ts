// Wildlife: sheep herds next to farms, deer and wolf packs in the forests.
// Purely visual and deterministic (positions are functions of time).
import type { Chronicle } from '../sim/sim.js';
import { civAt } from '../sim/sim.js';
import { hash01 } from '../core/rng.js';
import { smooth } from '../core/math.js';

export interface Animal { x: number; y: number; kind: 'sheep' | 'deer' | 'wolf'; frame: number; dir: number; alpha: number; v: number }
interface Herd { kind: Animal['kind']; hx: number; hy: number; n: number; range: number; period: number; alive: (t: number) => boolean; seed: number }

export class Fauna {
  private herds: Herd[] = [];
  constructor(private ch: Chronicle, density = 1) {
    if (density <= 0) return;
    const w = ch.world, trees = w.objects.map((o, i) => ({ o, i })).filter(q => q.o.kind === 'oak' || q.o.kind === 'pine' || q.o.kind === 'palm');
    // forests: deer groups and a few wolf packs
    const nDeer = Math.round(14 * density), nWolf = Math.round(5 * density);
    for (let k = 0; k < nDeer + nWolf && trees.length; k++) {
      const { o, i } = trees[Math.floor(hash01(ch.ep.seed, k, 31) * trees.length)];
      const wolf = k >= nDeer;
      this.herds.push({ kind: wolf ? 'wolf' : 'deer', hx: o.x, hy: o.y, n: wolf ? 2 : 2 + Math.floor(hash01(k, 32) * 3), range: wolf ? 3.2 : 1.6, period: wolf ? 2.2 : 4.5, seed: k,
        alive: t => ch.treeGone[i] > t && !this.nearTown(o.x, o.y, t) });
    }
    // farms: sheep
    for (const b of ch.buildings) if (b.type === 'farm' && hash01(b.id, 33) < 0.45 * density) {
      this.herds.push({ kind: 'sheep', hx: b.x + 1, hy: b.y + 1, n: 3 + Math.floor(hash01(b.id, 34) * 3), range: 1.1, period: 5, seed: b.id + 1000,
        alive: t => t > b.t1 && (b.destroyed == null || b.destroyed > t) && civAt(b, t) >= 0 });
    }
  }
  private townCache = new Map<number, { x: number; y: number; r: number }[]>();
  private nearTown(x: number, y: number, t: number) {
    const key = Math.floor(t / 2); let towns = this.townCache.get(key);
    if (!towns) { towns = this.ch.civs.filter(c => c.appearsAt <= t && this.ch.stat(c.idx, 'pop', t) > 0).map(c => ({ x: c.cx, y: c.cy, r: 2.5 + Math.sqrt(this.ch.stat(c.idx, 'cap', t)) * 0.35 })); this.townCache.set(key, towns); }
    return towns.some(q => Math.hypot(q.x - x, q.y - y) < q.r);
  }
  at(t: number, inView: (x: number, y: number) => boolean): Animal[] {
    const out: Animal[] = [];
    for (const h of this.herds) {
      if (!inView(h.hx, h.hy) || !h.alive(t)) continue;
      for (let i = 0; i < h.n; i++) {
        const P = h.period * (0.8 + hash01(h.seed, i) * 0.5), k = Math.floor(t / P + hash01(h.seed, i, 2) * 10), f = t / P + hash01(h.seed, i, 2) * 10 - k;
        const pt = (q: number) => [h.hx + (hash01(h.seed, i, q) - 0.5) * 2 * h.range, h.hy + (hash01(h.seed, i, q, 1) - 0.5) * 2 * h.range];
        const [ax, ay] = pt(k), [bx, by] = pt(k + 1);
        const move = clampMove(f), u = smooth(move);
        const x = ax + (bx - ax) * u, y = ay + (by - ay) * u, moving = move > 0 && move < 1;
        const frame = moving ? Math.floor(t * (h.kind === 'wolf' ? 10 : 7) + i) % 4 : 4;
        out.push({ x, y, kind: h.kind, frame, dir: (bx - ax) - (by - ay) >= 0 ? 1 : -1, alpha: 1, v: hash01(h.seed, i, 5) });
      }
    }
    return out;
  }
}
// animals walk during the last 40% of each period and graze the rest
const clampMove = (f: number) => Math.max(0, Math.min(1, (f - 0.6) / 0.4));
