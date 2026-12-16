// Pure data for "The Town Nobody Can Leave": layout, wall size over time, obstacles, cast. No JSX here,
// so the overlap checker (tools/check_wall.mts) can import it.
import type {Look} from '../../lib/Character';

export type V2 = [number, number];
export const W0 = 40; // half-size of the walled square
export const LID = 24; // height of the invisible lid

// ---- key frames (from docs/timing.txt) ----
export const F = {
  night1Move: 4905, night2Jump: 9850, cabinGo: 10160, plazaSize: 10560, day3: 11270, steps10: 11954, steps5: 11995, steps3: 12030,
  click: 12585, crack: 12697, fall: 12749, expand: 12800, end: 14460,
};
const seg = (f: number, pts: [number, number][]) => { if (f <= pts[0][0]) return pts[0][1]; for (let i = 1; i < pts.length; i++) { const [a, va] = pts[i - 1], [b, vb] = pts[i]; if (f <= b) { const t = (f - a) / Math.max(1, b - a); const e = t * t * (3 - 2 * t); return va + (vb - va) * e; } } return pts[pts.length - 1][1]; };
// half-size of the wall at frame f (shrinks), 400 after the map expands
export const W = (f: number) => f >= F.fall + 6 ? 400 : seg(f, [[F.night1Move, 40], [F.night1Move + 30, 39], [F.night2Jump, 39], [F.night2Jump + 30, 34], [F.cabinGo, 33.4], [F.cabinGo + 25, 29], [10390, 29], [F.plazaSize, 17], [F.steps10, 17], [F.steps5, 12.5], [F.steps3, 10.4], [F.click, 10.2]]);
// first frame where an object (max-norm extent e) falls outside the wall (or Infinity)
export function goneAt(e: number): number { let lo = 0, hi = F.fall; if (W(hi) >= e) return Infinity; while (hi - lo > 1) { const m = (lo + hi) >> 1; if (W(m) < e) hi = m; else lo = m; } return hi; }
export const ext = (x: number, z: number, r = 0) => Math.max(Math.abs(x), Math.abs(z)) + r;

// ---- layout ----
export const WELL: V2 = [0, -2];
export const HOUSES: {p: V2; r: number; w?: number; d?: number; roof?: string; id: string}[] = [
  {id: 'hW', p: [-12, -3], r: Math.PI / 2}, {id: 'hE', p: [12, -3], r: -Math.PI / 2}, {id: 'hNW', p: [-9, -12], r: 0.3}, {id: 'hNE', p: [9, -12], r: -0.3},
  {id: 'hYOU', p: [-11, 9], r: Math.PI * 0.75}, {id: 'hSE', p: [11, 9], r: -Math.PI * 0.75},
];
export const HALL = {p: [0, -18] as V2, w: 9, d: 6, h: 4.6};
export const BAKERY = {p: [22, 0.5] as V2, r: -Math.PI / 2};
export const STALLS: V2[] = [[16.5, -3], [16.5, 3.5]];
export const BENCH: V2 = [-5, -7]; export const BENCH_R = 0.4;
export const LAKE = {x0: -40, x1: -16, z0: 2, z1: 18};
export const DOCK = {x0: -21, x1: -15.6, z: 10, w: 1.4};
export const ISLAND = {p: [-29, 10] as V2, r: 2.4};
export const FARM = {x0: 12, x1: 32, z0: 14, z1: 34};
export const BARN = {p: [28, 30] as V2, r: Math.PI};
export const CATAPULT: V2 = [18, 26];
export const HAY: V2 = [26, 22];
export const MILL: V2 = [33, -22];
export const TOWER: V2 = [33, 8];
export const CABIN = {p: [31, -31] as V2, r: -Math.PI / 4};
export const BOARD: V2 = [31.28, -27.61]; // beside the porch, facing the plaza (same rotation as the cabin)
export const DIG: V2 = [35, -6];
export const OAK: V2 = [-38.4, -20];
export const FOREST: V2[] = (() => { const out: V2[] = []; let s = 7; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let x = -37; x <= -19; x += 3.4) for (let z = -37; z <= -8; z += 3.4) { const p: V2 = [x + (r() - 0.5) * 1.6, z + (r() - 0.5) * 1.6]; if (ext(p[0], p[1], 1) < 38.7 && !(p[0] > -24 && p[1] > -12)) out.push(p); }
  return out; })();
export const HELP_ORIGIN: V2 = [-7.2, 3.0]; // letters H E L P, 3 wide x 4 deep each, spacing 4.2, in front of the well
export const OFFICE: V2 = [300, 0]; // interior set, far away

// static obstacles as oriented boxes (centre, half sizes in local x/z, rotation, height); e = max-norm extent for deletion
export type OBB = {id: string; c: V2; hw: number; hd: number; r?: number; h?: number; e?: number};
const hb = (id: string, c: V2, hw: number, hd: number, r = 0, h = 6, e?: number): OBB => ({id, c, hw, hd, r, h, e});
export const OBST: OBB[] = [
  ...HOUSES.map((h) => hb(h.id, h.p, 2.75, 2.75, h.r, 6, ext(h.p[0], h.p[1], 2.5))),
  hb('hall', HALL.p, 4.7, 3.2, 0, 7, ext(HALL.p[0], HALL.p[1], 4.5)), hb('hallsteps', [HALL.p[0], HALL.p[1] + 3.6], 1.5, 0.6, 0, 0.3),
  hb('bakery', BAKERY.p, 2.75, 2.75, BAKERY.r, 6, ext(BAKERY.p[0], BAKERY.p[1], 2.5)),
  hb('well', WELL, 1.15, 1.15, 0, 3.2), ...STALLS.map((s, i) => hb('stall' + i, s, 0.55, 1.15, 0, 2.6)),
  hb('bench', BENCH, 1.2, 0.35, BENCH_R, 1.2), hb('barn', BARN.p, 2.75, 2.75, BARN.r, 6), hb('hay', HAY, 1.4, 1.4, 0, 1.8),
  hb('catapult', CATAPULT, 1.3, 0.8, 0, 1.5),
  hb('mill', MILL, 1.6, 1.6, 0, 9, ext(MILL[0], MILL[1], 1.5)), hb('tower', TOWER, 1.3, 1.3, 0, 11, ext(TOWER[0], TOWER[1], 1.5)),
  hb('cabin', CABIN.p, 2.15, 2.15, CABIN.r, 5, ext(CABIN.p[0], CABIN.p[1], 2.2)), hb('board', BOARD, 1.15, 0.2, CABIN.r, 2.3, ext(CABIN.p[0], CABIN.p[1], 2.2)),
  ...FOREST.map((p, i) => hb('tree' + i, p, 0.45, 0.45, 0, 4, ext(p[0], p[1], 1))), hb('oak', OAK, 0.6, 0.6, 0, 6, ext(OAK[0], OAK[1], 1)),
];
export const inOBB = (o: OBB, x: number, z: number, pad = 0) => { const r = o.r ?? 0, dx = x - o.c[0], dz = z - o.c[1]; const lx = dx * Math.cos(r) - dz * Math.sin(r), lz = dx * Math.sin(r) + dz * Math.cos(r); return Math.abs(lx) < o.hw + pad && Math.abs(lz) < o.hd + pad; };
export const L2W = (b: V2, r: number, lx: number, lz: number): V2 => [b[0] + lx * Math.cos(r) + lz * Math.sin(r), b[1] - lx * Math.sin(r) + lz * Math.cos(r)];
export const faceTo = (a: V2, b: V2) => Math.atan2(b[0] - a[0], b[1] - a[1]);

// ---- cast ----
export const LOOKS: Record<string, Look> = {
  YOU: {outfit: 'villager', sprout: true, scarf: '#d8453a', shirt: '#e9dcb8', seed: 7, hairStyle: 'wavy', hair: '#2a1a12', skin: '#e2ae84', brows: 1.6, iris: '#5a3a22', braces: true},
  HER: {outfit: 'villager', hairStyle: 'long', hair: '#b98c4e', hairLight: '#f0d894', skin: '#f2c8a4', iris: '#7d9a5e', lashes: true, necklace: true, shirt: '#22202a', pants: '#3d5a86', seed: 3},
  MAYOR: {outfit: 'villager', shirt: '#2c3e6b', pants: '#22283a', hair: '#9a9a9a', glasses: true, belt: '#c0392b', brows: 1.8, seed: 11, skin: '#e8b890'},
  BRAM: {outfit: 'farmer', hat: true, shirt: '#4a6a8a', pants: '#5a4a3a', hair: '#dcdcdc', beard: '#ececec', brows: 1.4, seed: 21, skin: '#d9a07a'},
  ROSA: {outfit: 'villager', hairStyle: 'long', hair: '#c0392b', hairLight: '#e8705a', shirt: '#f4ead6', pants: '#8a4a3a', lashes: true, seed: 31, skin: '#f0c098'},
  TIM: {outfit: 'adventurer', shirt: '#d9822b', hair: '#6a4020', glasses: true, seed: 41, skin: '#e4b48a'},
  TOM: {outfit: 'adventurer', shirt: '#2b9ad9', hair: '#6a4020', glasses: true, seed: 41, skin: '#e4b48a'},
};
const SH = ['#c9a36b', '#8fae6b', '#b8695a', '#9a7fb8', '#d6b45a', '#6aa6a0', '#c98a5a', '#7a9cc6'];
export const EXTRA = (k: number): Look => { const m = k % 2 === 0; return {outfit: k % 5 === 3 ? 'farmer' : 'villager', shirt: SH[k % 8], hair: ['#5a3620', '#2a1a14', '#8a5a2e', '#3a2418', '#c99a4a'][k % 5], hairStyle: m ? undefined : 'long', hairLight: m ? undefined : '#b07a44', lashes: !m, pants: k % 3 ? '#6b5a48' : '#4a5a7a', seed: 60 + k}; };

export const restoreAt = (e: number) => F.expand + 40 + Math.max(0, e - 8) * 4;
export const present = (e: number | undefined, t: number) => e === undefined || t < goneAt(e) || t >= restoreAt(e) + 10;
export const camBlocked = (x: number, y: number, z: number, t: number) => OBST.some((o) => present(o.e, t) && y < (o.h ?? 6) + 0.4 && inOBB(o, x, z, 0.35));
