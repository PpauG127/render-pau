// Battle visuals as pure functions of time: soldiers (muster → march/sail → fight →
// cheer/retreat), siege vehicles, warships, projectiles and explosions.
import type { Chronicle } from '../sim/sim.js';
import { strengthAt, DTB, type Battle } from '../sim/war.js';
import { hash01 } from '../core/rng.js';
import { clamp, lerp, easeInOut } from '../core/math.js';
import { along, pathLength } from '../world/nav.js';

export interface Trooper { x: number; y: number; dir: number; frame: number; alpha: number; civ: number; era: number; role: 'melee' | 'ranged' | 'bot'; v: number }
export interface Machine { x: number; y: number; dir: number; frame: number; alpha: number; civ: number; era: number; kind: 'vehicle' | 'warship' }
export interface Shot { kind: 'arrow' | 'bullet' | 'laser' | 'shell'; x0: number; y0: number; x1: number; y1: number; u: number; civ: number; age: number }
export interface Blast { x: number; y: number; age: number; size: number }

interface Prep { V: [number, number]; death: [Float32Array, Float32Array]; rank: [Int32Array, Int32Array]; veh: [number, number]; ships: number; shipLen: number }

export class Army {
  private prep = new Map<number, Prep>();
  constructor(private ch: Chronicle) {}

  private P(bt: Battle): Prep {
    let p = this.prep.get(bt.id); if (p) return p;
    const vis = (n: number) => Math.round(clamp(4 + Math.sqrt(Math.max(0, n)) * 1.4, 4, 34));
    const V: [number, number] = [vis(bt.n0A), vis(bt.n0B)];
    const death: [Float32Array, Float32Array] = [new Float32Array(V[0]).fill(Infinity), new Float32Array(V[1]).fill(Infinity)];
    const rank: [Int32Array, Int32Array] = [new Int32Array(V[0]), new Int32Array(V[1])];
    for (const s of [0, 1] as const) {
      const order = Array.from({ length: V[s] }, (_, j) => j).sort((a, b) => hash01(bt.id, s, a) - hash01(bt.id, s, b));
      order.forEach((j, r) => { rank[s][j] = r; });
      const curve = s === 0 ? bt.curveA : bt.curveB, n0 = s === 0 ? bt.n0A : bt.n0B;
      // soldier with death-rank r falls when the visible alive count drops to r or below
      for (let i = 0; i < curve.length; i++) {
        const alive = Math.ceil(V[s] * curve[i] / Math.max(1, n0) - 1e-6);
        for (let j = 0; j < V[s]; j++) if (death[s][j] === Infinity && V[s] - 1 - rank[s][j] >= alive) death[s][j] = bt.tFight0 + i * DTB + hash01(bt.id, s, j, 9) * 0.2;
      }
    }
    const veh: [number, number] = [bt.eraA >= 2 ? Math.min(3, 1 + Math.floor(bt.n0A / 400)) : 0, bt.eraB >= 2 ? Math.min(3, 1 + Math.floor(bt.n0B / 400)) : 0];
    const ships = bt.naval ? Math.min(4, 1 + Math.floor(bt.n0A / 300)) : 0;
    p = { V, death, rank, veh, ships, shipLen: bt.shipPath ? pathLength(bt.shipPath) : 0 };
    this.prep.set(bt.id, p); return p;
  }

  private slot(bt: Battle, s: 0 | 1, j: number, V: number): [number, number] {
    const f = s === 0 ? bt.dir : [-bt.dir[0], -bt.dir[1]], p = [-bt.dir[1], bt.dir[0]];
    const cols = Math.max(3, Math.ceil(V / 3)), row = Math.floor(j / cols), col = j % cols;
    const lat = (col - (cols - 1) / 2) * 0.5 + (hash01(bt.id, s, j, 1) - 0.5) * 0.18;
    const dep = 1.4 + row * 0.5 + (hash01(bt.id, s, j, 2) - 0.5) * 0.15;
    return [bt.x - f[0] * dep + p[0] * lat, bt.y - f[1] * dep + p[1] * lat];
  }

  /** Where ships stand at time t (index k). */
  private ship(bt: Battle, k: number, prep: Prep, t: number): [number, number, number] | null {
    if (!bt.shipPath) return null;
    const sail0 = bt.t0 + 1.5 + k * 0.4, land = bt.landX != null ? bt.tArrive - Math.min(4, Math.max(1, Math.hypot(bt.x - bt.landX!, bt.y - bt.landY!) / 3)) - 1 : bt.tArrive;
    if (t < sail0) return null;
    const u = clamp((t - sail0) / Math.max(0.5, land - sail0)), d = easeInOut(u) * prep.shipLen;
    const [x, y, dx] = along(bt.shipPath, d - k * 0.9);
    const side = [-bt.dir[1], bt.dir[0]], off = (k - (prep.ships - 1) / 2) * 0.9;
    return [x + side[0] * off * u, y + side[1] * off * u, dx];
  }

  frame(t: number) {
    const troops: Trooper[] = [], machines: Machine[] = [], shots: Shot[] = [], blasts: Blast[] = [];
    for (const bt of this.ch.battles) {
      if (t < bt.t0 || t > bt.tEnd + 3) continue;
      const pr = this.P(bt);
      const landT = bt.naval && bt.landX != null ? bt.tArrive - Math.min(4, Math.max(1, Math.hypot(bt.x - bt.landX!, bt.y - bt.landY!) / 3)) : 0;
      const pos = (s: 0 | 1, j: number, tt: number): { x: number; y: number; frame: number; alpha: number; dir: number } | null => {
        const civ = s === 0 ? bt.a : bt.b, home = s === 0 ? bt.homeA : bt.homeB;
        const [sx, sy] = this.slot(bt, s, j, pr.V[s]);
        const f = s === 0 ? bt.dir : [-bt.dir[0], -bt.dir[1]];
        const faceR = (f[0] - f[1]) >= 0 ? 1 : -1;
        const dt = pr.death[s][j];
        const won = bt.winner === civ;
        const hx = home[0] + (hash01(bt.id, s, j, 3) - 0.5) * 2, hy = home[1] + (hash01(bt.id, s, j, 4) - 0.5) * 2;
        // fallen
        if (tt >= dt) { const a = 1 - clamp((tt - dt - 1.2) / 1.2); if (a <= 0) return null; return { x: sx + f[0] * 0.6, y: sy + f[1] * 0.6, frame: 7, alpha: a, dir: faceR }; }
        const start = bt.t0 + 0.3 + hash01(bt.id, s, j, 5) * 1.2;
        if (tt < start) return null;
        let fromX = hx, fromY = hy, t1 = start;
        if (s === 0 && bt.naval) { if (tt < landT) return null; fromX = bt.landX! + (hash01(bt.id, j, 6) - 0.5) * 1.2; fromY = bt.landY! + (hash01(bt.id, j, 7) - 0.5) * 1.2; t1 = landT; }
        const arrive = bt.tArrive - 0.3 + hash01(bt.id, s, j, 8) * 0.5;
        if (tt < arrive) {
          const u = clamp((tt - t1) / Math.max(0.3, arrive - t1));
          const pts: [number, number][] = [[fromX, fromY], ...(s === 0 && bt.via ? bt.via.map(([vx, vy]) => [vx + (hash01(bt.id, j, 12) - 0.5) * 0.4, vy + (hash01(bt.id, j, 13) - 0.5) * 0.4] as [number, number]) : []), [sx, sy]];
          const [px, py, pd] = along(pts, u * pathLength(pts));
          return { x: px, y: py, frame: Math.floor(tt * 9 + j) % 4, alpha: clamp((tt - t1) / 0.4), dir: pd };
        }
        if (tt < bt.tFight1) {
          const melee = (s === 0 ? bt.eraA : bt.eraB) <= 1 || ((s === 0 ? bt.eraA : bt.eraB) === 2 && j < pr.V[s] * 0.6);
          const fight = tt >= bt.tFight0;
          const push = melee && fight ? 0.95 + Math.sin(tt * 3 + j) * 0.12 : 0;
          const atkF = fight ? 5 + (Math.floor(tt * (melee ? 4 : 2.2) + j * 0.37) % 2) : 4;
          return { x: sx + f[0] * push + Math.sin(tt * 2 + j) * 0.03, y: sy + f[1] * push, frame: atkF, alpha: 1, dir: faceR };
        }
        // aftermath: winners cheer then go home; losers retreat
        const ta = tt - bt.tFight1;
        if (won && ta < 2.5) return { x: sx + f[0] * 0.6, y: sy + f[1] * 0.6 - Math.abs(Math.sin(tt * 8 + j)) * 0.12, frame: 4, alpha: 1, dir: faceR };
        const leave = won ? ta - 2.5 : ta, dur = 4;
        const u = clamp(leave / dur), d = (hx - sx) - (hy - sy);
        if (s === 0 && bt.via) { const pts: [number, number][] = [[sx, sy], bt.via[1], bt.via[0], [hx, hy]]; const [px, py, pd] = along(pts, u * pathLength(pts));
          return { x: px, y: py, frame: Math.floor(tt * (won ? 9 : 13) + j) % 4, alpha: 1 - clamp((u - 0.85) / 0.15), dir: pd }; }
        if (s === 0 && bt.naval) return u > 0.5 ? null : { x: lerp(sx, bt.landX!, u * 2), y: lerp(sy, bt.landY!, u * 2), frame: Math.floor(tt * 13 + j) % 4, alpha: 1 - clamp((u - 0.35) / 0.15), dir: -d >= 0 ? -1 : 1 };
        return { x: lerp(sx, hx, u), y: lerp(sy, hy, u), frame: Math.floor(tt * (won ? 9 : 13) + j) % 4, alpha: 1 - clamp((u - 0.7) / 0.3), dir: d >= 0 ? 1 : -1 };
      };
      for (const s of [0, 1] as const) {
        const civ = s === 0 ? bt.a : bt.b, era = s === 0 ? bt.eraA : bt.eraB;
        const wb = this.ch.stat(civ, 'warbots', bt.t0) * 1.5, sol = this.ch.stat(civ, 'soldiers', bt.t0), botF = wb / Math.max(1e-6, wb + sol);
        for (let j = 0; j < pr.V[s]; j++) {
          const p = pos(s, j, t); if (!p) continue;
          const role = hash01(bt.id, s, j, 12) < botF ? 'bot' : era >= 3 || (era === 2 && j >= pr.V[s] * 0.6) ? 'ranged' : 'melee';
          troops.push({ ...p, civ, era, role, v: hash01(bt.id, s, j, 10) });
          // ranged fire
          if (role !== 'melee' && t >= bt.tFight0 && t < bt.tFight1 && p.frame !== 7) {
            const per = era === 2 ? 1.6 : era === 3 ? 1.9 : era === 4 ? 0.7 : 0.9, ph = hash01(bt.id, s, j, 11) * per;
            const k = Math.floor((t - bt.tFight0 + ph) / per), tf = bt.tFight0 - ph + k * per;
            const fly = era === 2 ? 0.75 : era === 3 ? 0.2 : era === 4 ? 0.14 : 0.12;
            for (const kk of [k, k - 1]) {
              const tfire = bt.tFight0 - ph + kk * per; if (tfire < bt.tFight0) continue;
              const age = t - tfire; if (age < 0 || age > fly + 0.15) continue;
              const o = (1 - s) as 0 | 1; const tj = Math.floor(hash01(bt.id, s, j, kk) * pr.V[o]);
              const tp = pos(o, tj, tfire); const sp = pos(s, j, tfire); if (!tp || !sp) continue;
              shots.push({ kind: era === 2 ? 'arrow' : era === 5 ? 'laser' : 'bullet', x0: sp.x + sp.dir * 0.25, y0: sp.y - 0.0, x1: tp.x, y1: tp.y, u: clamp(age / fly), civ, age });
            }
            void tf;
          }
        }
        // siege vehicles behind the lines
        for (let k = 0; k < pr.veh[s]; k++) {
          const strength = strengthAt(bt, s === 0 ? 'a' : 'b', t) / Math.max(1, s === 0 ? bt.n0A : bt.n0B);
          if (t > bt.tFight0 && strength < (k + 1) / (pr.veh[s] + 2)) continue;
          const [sx, sy] = this.slot(bt, s, k * 3 + 1, pr.V[s]); const f = s === 0 ? bt.dir : [-bt.dir[0], -bt.dir[1]];
          const vx = sx - f[0] * 1.6, vy = sy - f[1] * 1.6;
          if (s === 0 && bt.naval && t < bt.tArrive) continue;
          const appear = clamp((t - bt.tArrive + 1) / 0.8);
          if (appear <= 0 || t > bt.tFight1 + 3) continue;
          const per = 2.6, ph = hash01(bt.id, s, k, 20) * per;
          const firing = t > bt.tFight0 && t < bt.tFight1 && ((t - bt.tFight0 + ph) % per) < 0.25;
          machines.push({ x: vx, y: vy, dir: (f[0] - f[1]) >= 0 ? 1 : -1, frame: firing ? 1 : 0, alpha: appear * (1 - clamp((t - bt.tFight1 - 2) / 1)), civ, era, kind: 'vehicle' });
          if (t > bt.tFight0 && t < bt.tFight1) {
            for (let q = 0; q < 2; q++) {
              const kk = Math.floor((t - bt.tFight0 + ph) / per) - q, tfire = bt.tFight0 - ph + kk * per; if (tfire < bt.tFight0) continue;
              const fly = 0.9, age = t - tfire;
              const o = (1 - s) as 0 | 1; const [ex, ey] = this.slot(bt, o, Math.floor(hash01(bt.id, s, k, kk) * pr.V[o]), pr.V[o]);
              const jx = ex + (hash01(kk, k, 3) - 0.5) * 1.2, jy = ey + (hash01(kk, k, 4) - 0.5) * 1.2;
              if (age >= 0 && age < fly) shots.push({ kind: 'shell', x0: vx, y0: vy, x1: jx, y1: jy, u: age / fly, civ, age });
              else if (age >= fly && age < fly + 1.3) blasts.push({ x: jx, y: jy, age: age - fly, size: era >= 4 ? 1.1 : 0.8 });
            }
          }
        }
      }
      // warships (naval invasions)
      for (let k = 0; k < pr.ships; k++) {
        const sp = this.ship(bt, k, pr, t); if (!sp) continue;
        const a = 1 - clamp((t - bt.tEnd) / 2.5);
        machines.push({ x: sp[0], y: sp[1], dir: sp[2], frame: 0, alpha: a, civ: bt.a, era: bt.eraA, kind: 'warship' });
        if (bt.eraA >= 2 && t > bt.tFight0 && t < bt.tFight1) {
          const per = 3.1, ph = hash01(bt.id, k, 30) * per, kk = Math.floor((t - bt.tFight0 + ph) / per), tfire = bt.tFight0 - ph + kk * per, age = t - tfire;
          const tx = bt.x + bt.dir[0] * (2.2 + hash01(kk, k) * 2), ty = bt.y + bt.dir[1] * (2.2 + hash01(kk, k, 1) * 2);
          if (tfire >= bt.tFight0 && age < 1.1) shots.push({ kind: 'shell', x0: sp[0], y0: sp[1], x1: tx, y1: ty, u: age / 1.1, civ: bt.a, age });
          else if (tfire >= bt.tFight0 && age < 2.4) blasts.push({ x: tx, y: ty, age: age - 1.1, size: 0.9 });
        }
      }
    }
    return { troops, machines, shots, blasts };
  }

  /** Lead ship position of battle n's invasion fleet (camera target "fleet:n"). */
  fleet(n: number, t: number): [number, number] | null {
    const bt = this.ch.battles[n]; if (!bt) return null;
    const p = this.ship(bt, 0, this.P(bt), Math.max(t, bt.t0 + 1.6));
    return p ? [p[0], p[1]] : [bt.x, bt.y];
  }

  /** Active battles at time t (for the HUD banner). */
  active(t: number) { return this.ch.battles.filter(b => t >= b.t0 && t <= b.tFight1 + 2); }
}
