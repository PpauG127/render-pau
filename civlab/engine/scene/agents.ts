// Inhabitants and boats as pure functions of time: no per-frame state, so any
// frame can be computed directly (parallel rendering, scrubbing in the preview).
import { clamp } from '../core/math.js';
import type { Chronicle, Building, Route } from '../sim/sim.js';
import { isAlive, civAt } from '../sim/sim.js';
import { hash01 } from '../core/rng.js';
import { along, pathLength } from '../world/nav.js';
import type { Carry } from '../art/units.js';

export interface Villager { civ: number; i: number; x: number; y: number; dir: number; frame: number; carry: Carry; alpha: number; era: number; sex: 'm' | 'f' | 'k' | 'r'; name?: string }
export interface Boat { x: number; y: number; dir: number; era: number; civ: number; kind: 'trade' | 'fish'; moving: boolean }

type Dest = { x: number; y: number; kind: 'home' | 'farm' | 'craft' | 'trade' | 'center' | 'forest' | 'mine' | 'fish' };
const SPEED = 1.5;

export class Agents {
  private byCiv: Building[][] = [];
  private trees: number[][] = [];
  constructor(private ch: Chronicle) {
    ch.civs.forEach((c, ci) => {
      this.byCiv[ci] = ch.buildings.filter(b => (b.civ === ci || b.owners?.some(o => o.civ === ci)) && b.type !== 'bridge');
      // trees within reach of the town, on the same island
      const W = ch.world.W;
      this.trees[ci] = ch.world.objects.map((o, i) => [o, i] as const)
        .filter(([o]) => (o.kind === 'oak' || o.kind === 'pine' || o.kind === 'palm' || o.kind === 'snowpine') && ch.world.island[o.tile] === c.island && Math.hypot(o.x - c.cx, o.y - c.cy) < 16)
        .map(([, i]) => i);
      void W;
    });
  }

  private dest(ci: number, vi: number, k: number, ts: number): Dest {
    const civ = this.ch.civs[ci];
    const r = (n: number) => hash01(ci, vi, k, n);
    const ready = (b: Building) => isAlive(b, ts) && b.t1 <= ts && civAt(b, ts) === ci;
    const list = this.byCiv[ci];
    const houses = list.filter(b => b.type === 'house' && ready(b));
    const pick = (type: string) => { const l = list.filter(b => b.type === type && ready(b)); return l.length ? l[Math.floor(r(2) * l.length)] : null; };
    const roll = r(1);
    const door = (b: Building): Dest => ({ x: b.x + b.w * 0.5 + (r(3) - 0.5) * 0.3, y: b.y + b.h + 0.15, kind: 'home' });
    if (roll < 0.26 && houses.length) { const h = houses[Math.floor(hash01(ci, vi, 'home') * houses.length)]; return door(h); }
    if (roll < 0.5) { const f = pick('farm'); if (f) return { x: f.x + 0.3 + r(4) * 1.4, y: f.y + 0.3 + r(5) * 1.4, kind: 'farm' }; }
    if (roll < 0.64) {
      const trees = this.trees[ci].filter(i => this.ch.treeGone[i] > ts + 8);
      if (trees.length) { const o = this.ch.world.objects[trees[Math.floor(r(6) * trees.length)]]; return { x: o.x - 0.25, y: o.y + 0.1, kind: 'forest' }; }
    }
    if (roll < 0.72) { const b = pick('workshop'); if (b) return { ...door(b), kind: 'craft' }; }
    if (roll < 0.8) { const b = pick('market'); if (b) return { ...door(b), kind: 'trade' }; }
    if (roll < 0.85) { const b = pick('mine'); if (b) return { ...door(b), kind: 'mine' }; }
    if (roll < 0.9) { const b = pick('dock'); if (b) return { x: b.x + 0.5, y: b.y + 0.5, kind: 'fish' }; }
    const a = r(7) * Math.PI * 2, R = 1.3 + r(8) * 1.4;
    return { x: civ.cx + Math.cos(a) * R, y: civ.cy + Math.sin(a) * R, kind: 'center' };
  }

  villager(ci: number, vi: number, t: number): Villager | null {
    const civ = this.ch.civs[ci], born = civ.villagerBorn[vi];
    if (born == null || born > t) return null;
    // villagers beyond the current visible count leave (fade out)
    const vis = this.ch.visibleVillagers(ci, t);
    let alpha = Math.min(1, (t - born) / 0.8);
    if (vi >= vis && !(civ.founders[vi] && t < civ.founders[vi].diesAt)) { alpha = Math.min(alpha, 1 - (vi - vis + 1) * 0.5); if (alpha <= 0) return null; }
    const L = 5 + hash01(ci, vi, 'L') * 5, off = hash01(ci, vi, 'o') * L;
    const k = Math.floor((t + off) / L), ts = k * L - off;
    const to = this.dest(ci, vi, k, ts);
    const from = t - born < L ? { x: civ.cx + (hash01(vi, 1) - 0.5) * 2, y: civ.cy + 1 + hash01(vi, 2), kind: 'center' as const } : this.dest(ci, vi, k - 1, ts - L);
    const path = this.ch.landNav.path(from.x, from.y, to.x, to.y);
    const len = pathLength(path), travel = len / SPEED, el = t - ts;
    const era = Math.round(this.ch.stat(ci, 'era', t));
    const pop = Math.max(1, this.ch.stat(ci, 'pop', t)), u = hash01(ci, vi, 'sex');
    const kidsF = this.ch.stat(ci, 'kids', t) / pop, womenF = this.ch.stat(ci, 'women', t) / pop;
    const rob = this.ch.stat(ci, 'robots', t) * 0.5, robF = rob / (pop + rob);
    const fd = civ.founders[vi];
    if (fd && t > fd.diesAt) { alpha *= clamp(1 - (t - fd.diesAt) / 1.5); if (alpha <= 0) return null; }
    let sex: 'm' | 'f' | 'k' | 'r' = fd ? fd.sex : hash01(ci, vi, 'rob') < robF ? 'r' : u < kidsF * 0.8 ? 'k' : u < kidsF * 0.8 + womenF ? 'f' : 'm';
    if (!fd && sex !== 'r' && vi < civ.founders.length + 2 && robF > 0.5) sex = 'r';
    if (el < travel && len > 0.05) {
      const [x, y, d] = along(path, el * SPEED);
      const carry: Carry = from.kind === 'forest' ? 'wood' : from.kind === 'farm' ? 'wheat' : from.kind === 'mine' ? 'stone' : from.kind === 'fish' ? 'fish' : from.kind === 'trade' ? 'crate' : 'none';
      // screen direction of travel: +x or +y world → screen right/left
      const [ax, ay] = along(path, Math.max(0, el * SPEED - 0.1));
      const sdx = (x - ax) - (y - ay);
      return { civ: ci, i: vi, x, y, dir: sdx >= 0 ? 1 : -1, frame: Math.floor(t * 9 + vi) % 4, carry: sex === 'k' ? 'none' : carry, alpha, era, sex };
    }
    const work = to.kind === 'farm' || to.kind === 'forest' || to.kind === 'mine';
    if (to.kind === 'home' || to.kind === 'craft' || to.kind === 'trade') {
      // step inside: fade out shortly after arriving, reappear before leaving
      const inside = el - travel, left = L - el;
      const k = Math.max(Math.min(1, Math.max(0, 1 - inside / 0.5)), Math.min(1, Math.max(0, 1 - (left - 0.1) / 0.5)));
      if (k <= 0) return null;
      alpha *= k;
    }
    return { civ: ci, i: vi, x: to.x, y: to.y, dir: hash01(vi, k) > 0.5 ? 1 : -1, frame: work && sex !== 'k' ? 5 + (Math.floor(t * 3 + vi) % 2) : 4, carry: 'none', alpha, era, sex };
  }

  /** All visible villagers at time t. */
  villagers(t: number): Villager[] {
    const out: Villager[] = [];
    this.ch.civs.forEach((c, ci) => { for (let i = 0; i < c.villagerBorn.length; i++) { const v = this.villager(ci, i, t); if (v) out.push(v); } });
    return out;
  }

  boats(t: number): Boat[] {
    const out: Boat[] = [];
    this.ch.routes.forEach((r, ri) => {
      if (t < r.t0 || (r.t1 != null && t > r.t1 + 8)) return;
      const L = pathLength(r.path); if (L < 0.5) return;
      const era = Math.round(this.ch.stat(r.civ, 'era', t));
      const n = r.kind === 'fish' ? 1 + Math.min(2, Math.floor(era / 2)) : r.kind === 'migrate' ? 3 : 1 + Math.min(3, Math.floor(era / 1.5));
      for (let j = 0; j < n; j++) {
        const age = t - r.t0 - j * 2.5; if (age < 0) continue;
        out.push(this.boatOn(r, ri, j, n, age, L, era));
      }
    });
    return out;
  }

  private boatOn(r: Route, ri: number, j: number, n: number, age: number, L: number, era: number): Boat {
    const speed = r.kind === 'fish' ? 0.7 : 1.4 + era * 0.35, pause = r.kind === 'fish' ? 0 : 2;
    const civ = r.kind === 'trade' && j % 2 === 1 ? r.b : r.a;
    if (r.kind === 'migrate') { // one-way trips, staggered; boats fade out on arrival
      const speed = 1.6, T = L / speed, u = ((age + j * T / n) % (T + 1)) / T;
      const [x, y] = along(r.path, Math.min(1, u) * L), [ax, ay] = along(r.path, Math.max(0, Math.min(1, u) * L - 0.1));
      return { x, y, dir: (x - ax) - (y - ay) >= 0 ? 1 : -1, era, civ, kind: 'trade', moving: u < 1 };
    }
    if (r.kind === 'fish') {
      const d = (age * speed + j * L / n) % L; const [x, y] = along(r.path, d); const [ax, ay] = along(r.path, Math.max(0, d - 0.1));
      return { x, y, dir: (x - ax) - (y - ay) >= 0 ? 1 : -1, era, civ, kind: 'fish', moving: true };
    }
    const T = L / speed, period = 2 * (T + pause);
    let u = (age + j * period / n) % period;
    let d: number, moving = true, fwd = true;
    if (u < T) d = u * speed; else if (u < T + pause) { d = L; moving = false; } else if (u < 2 * T + pause) { d = L - (u - T - pause) * speed; fwd = false; } else { d = 0; moving = false; fwd = false; }
    const [x, y] = along(r.path, d); const [ax, ay] = along(r.path, Math.max(0, Math.min(L, d + (fwd ? -0.1 : 0.1))));
    void ri;
    return { x, y, dir: (x - ax) - (y - ay) >= 0 ? 1 : -1, era, civ, kind: 'trade', moving };
  }

  resolve = (target: string, t: number): [number, number] | null => {
    const p = target.split(':');
    if (p[0] === 'villager') {
      const ci = this.ch.civs.findIndex(c => c.id === p[1]); if (ci < 0) return null;
      const n = +p[2] || 0; const v = this.villager(ci, n, t) ?? this.villager(ci, 0, t);
      return v ? [v.x, v.y] : [this.ch.civs[ci].cx, this.ch.civs[ci].cy];
    }
    if (p[0] === 'boat') { const b = this.boats(t).filter(b => b.kind === 'trade')[+p[1] || 0]; return b ? [b.x, b.y] : null; }
    return null;
  };
}

