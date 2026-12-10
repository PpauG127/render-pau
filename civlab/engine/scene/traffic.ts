// Road traffic and aircraft as pure functions of time. Vehicles drive along the
// civ's road network (only roads that exist at that moment); planes fly between cities.
import type { Chronicle } from '../sim/sim.js';
import { hash01 } from '../core/rng.js';
import { along, pathLength, type Pt } from '../world/nav.js';
import { clamp, easeInOut } from '../core/math.js';

export interface Car { x: number; y: number; dir: number; era: number; civ: number; v: number; kind: number }
export interface Plane { x: number; y: number; z: number; dir: number; era: number; civ: number }

const PER_ERA = [0, 2, 4, 9, 16, 14];

export class Traffic {
  private roadT: Float32Array; private roadCiv: Int8Array; private tiles: number[][] = [];
  private cache = new Map<string, Pt[] | null>();
  constructor(private ch: Chronicle) {
    const { W, H } = ch.world;
    this.roadT = new Float32Array(W * H).fill(Infinity); this.roadCiv = new Int8Array(W * H).fill(-1);
    for (const r of ch.roads) if (r.t < this.roadT[r.k]) { this.roadT[r.k] = r.t; this.roadCiv[r.k] = r.civ; }
    ch.civs.forEach((_, ci) => { this.tiles[ci] = ch.roads.filter(r => r.civ === ci).sort((a, b) => a.t - b.t).map(r => r.k); });
  }

  /** BFS over road tiles that exist at time ts (epoch-cached). */
  private path(ci: number, a: number, b: number, ts: number): Pt[] | null {
    const epoch = Math.floor(ts / 8) * 8, key = `${ci}:${a}:${b}:${epoch}`;
    if (this.cache.has(key)) return this.cache.get(key)!;
    const W = this.ch.world.W, prev = new Map<number, number>([[a, a]]), q = [a];
    while (q.length) {
      const c = q.shift()!; if (c === b) break;
      for (const d of [1, -1, W, -W]) {
        const n = c + d; if (prev.has(n) || this.roadT[n] > epoch || this.roadCiv[n] !== ci) continue;
        if ((d === 1 || d === -1) && Math.floor(n / W) !== Math.floor(c / W)) continue;
        prev.set(n, c); q.push(n);
      }
    }
    let out: Pt[] | null = null;
    if (prev.has(b)) { const tl: number[] = []; for (let c = b; c !== a; c = prev.get(c)!) tl.push(c); tl.push(a); tl.reverse(); out = tl.map(k => [k % W + 0.5, Math.floor(k / W) + 0.5] as Pt); }
    if (this.cache.size > 4000) this.cache.clear();
    this.cache.set(key, out); return out;
  }

  cars(t: number): Car[] {
    const out: Car[] = [];
    this.ch.civs.forEach((c, ci) => {
      const era = Math.round(this.ch.stat(ci, 'era', t)); if (era < 1) return;
      const tiles = this.tiles[ci], avail = tiles.filter(k => this.roadT[k] <= t - 1);
      if (avail.length < 6) return;
      const n = Math.min(PER_ERA[Math.min(5, era)], Math.floor(avail.length / 5));
      for (let j = 0; j < n; j++) {
        const P = 6 + hash01(ci, j, 'P') * 5, off = hash01(ci, j, 'o') * P, k = Math.floor((t + off) / P), ts = k * P - off;
        const pool = tiles.filter(q => this.roadT[q] <= Math.floor(ts / 8) * 8); if (pool.length < 4) continue;
        const a = pool[Math.floor(hash01(ci, j, k, 1) * pool.length)], b = pool[Math.floor(hash01(ci, j, k, 2) * pool.length)];
        const p = this.path(ci, a, b, ts); if (!p || p.length < 2) continue;
        const L = pathLength(p), speed = era <= 2 ? 0.9 : era === 3 ? 2 : 2.8, d = Math.min(L, (t - ts) * speed);
        const [x, y] = along(p, d), [ax, ay] = along(p, Math.max(0, d - 0.15));
        const dx = x - ax, dy = y - ay, len = Math.hypot(dx, dy) || 1;
        // keep to the right-hand lane
        out.push({ x: x - dy / len * 0.12, y: y + dx / len * 0.12, dir: (dx - dy) >= 0 ? 1 : -1, era, civ: ci, v: hash01(ci, j, 'c'), kind: hash01(ci, j, 'k') < 0.2 ? 1 : 0 });
      }
    });
    return out;
  }

  planes(t: number): Plane[] {
    const out: Plane[] = [], civs = this.ch.civs.filter(c => t >= c.appearsAt);
    civs.forEach((c, i) => {
      const era = Math.round(this.ch.stat(c.idx, 'era', t)); if (era < 4) return;
      const other = civs[(i + 1) % civs.length];
      for (let j = 0; j < (era >= 5 ? 3 : 2); j++) {
        const per = 16 + j * 3, u = ((t / per + hash01(c.idx, j)) % 1);
        const go = u < 0.5, k = easeInOut(clamp(go ? u * 2 : (u - 0.5) * 2));
        const [ax, ay] = [c.cx + j * 2 - 2, c.cy - j], [bx, by] = other && other !== c ? [other.cx, other.cy] : [c.cx + 25, c.cy - 18];
        const x = go ? ax + (bx - ax) * k : bx + (ax - bx) * k, y = go ? ay + (by - ay) * k : by + (ay - by) * k;
        const dxs = go ? (bx - ax) - (by - ay) : (ax - bx) - (ay - by);
        const z = 1 + Math.sin(k * Math.PI) * 4.5;
        out.push({ x, y, z, dir: dxs >= 0 ? 1 : -1, era, civ: c.idx });
      }
    });
    return out;
  }
}
