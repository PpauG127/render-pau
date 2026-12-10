// Battles: planned at event time into a fully determined record (phases, place,
// strength curves, outcome), so the renderer can draw soldiers/projectiles as pure functions of time.
import type { Pt } from '../world/nav.js';

/** Combat power per soldier by era (spears < swords < rifles < tanks < lasers). */
export const ERA_POWER = [1, 1.4, 2.2, 4.5, 9, 18];

export interface Battle {
  id: number; a: number; b: number;          // attacker, defender civ index
  t0: number; tArrive: number; tFight0: number; tFight1: number; tEnd: number;
  x: number; y: number;                       // front line centre (world tiles)
  dir: [number, number];                      // unit vector attacker → defender
  naval: boolean; shipPath?: Pt[]; landX?: number; landY?: number;
  /** Waypoints for the attacker's march (e.g. across a bridge). */
  via?: [number, number][];
  eraA: number; eraB: number;
  n0A: number; n0B: number;                   // soldiers at start
  /** Remaining soldiers per side sampled every DTB seconds from tFight0. */
  curveA: Float32Array; curveB: Float32Array;
  winner: number; conquer: boolean;
  homeA: [number, number]; homeB: [number, number];
}
export const DTB = 0.1;

/** Lanchester square-law fight, or a scripted outcome when `forced` names the winner side. */
export function fightCurves(nA: number, nB: number, pA: number, pB: number, dur: number, forced: 'a' | 'b' | null) {
  const n = Math.max(2, Math.ceil(dur / DTB) + 1);
  const A = new Float32Array(n), B = new Float32Array(n);
  if (forced) {
    // scripted: the loser melts to ~4%, the winner keeps 35–75% depending on the odds
    const wIsA = forced === 'a', W0 = wIsA ? nA : nB, L0 = wIsA ? nB : nA;
    const keep = Math.max(0.35, Math.min(0.75, 0.55 * Math.sqrt(W0 / Math.max(1, L0))));
    for (let i = 0; i < n; i++) {
      const u = i / (n - 1), lose = 1 - Math.pow(u, 0.8) * 0.96, win = 1 - (1 - keep) * Math.pow(u, 0.9);
      (wIsA ? A : B)[i] = W0 * win; (wIsA ? B : A)[i] = L0 * lose;
    }
    return { A, B, winner: forced };
  }
  let a = nA, b = nB;
  const c = 2.2 / (dur * Math.sqrt(Math.max(1e-6, pA * pB)));
  for (let i = 0; i < n; i++) {
    A[i] = a; B[i] = b;
    const da = c * pB * b * DTB, db = c * pA * a * DTB;
    a = Math.max(0, a - da); b = Math.max(0, b - db);
    if (a < nA * 0.04 || b < nB * 0.04) { for (let j = i + 1; j < n; j++) { A[j] = a; B[j] = b; } break; }
  }
  return { A, B, winner: A[n - 1] / Math.max(1, nA) >= B[n - 1] / Math.max(1, nB) ? 'a' as const : 'b' as const };
}

export function strengthAt(bt: Battle, side: 'a' | 'b', t: number) {
  const c = side === 'a' ? bt.curveA : bt.curveB, n0 = side === 'a' ? bt.n0A : bt.n0B;
  if (t <= bt.tFight0) return n0;
  const f = Math.min(c.length - 1, (t - bt.tFight0) / DTB), i = Math.floor(f), k = f - i;
  return i + 1 < c.length ? c[i] + (c[i + 1] - c[i]) * k : c[c.length - 1];
}
