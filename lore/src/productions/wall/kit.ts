// Shot description kit (pure data, no JSX)
import {ease, clamp, lerp} from '../../lib/core';
import type {V2} from './map';
import {camBlocked} from './map';
export type V3 = [number, number, number];
export type Hit = {f0: number; p: V3; face: 'x+' | 'x-' | 'z+' | 'z-' | 'top'; s?: number};
export type Actor = {id: string; p: V2; y?: number; rot: number; pose?: Record<string, any>; r?: number; noObst?: boolean; noWall?: boolean};
export type Cam = {pos: V3; look: V3; fov?: number};
export type Over = {t: 'label' | 'stamp' | 'card' | 'clue' | 'page' | 'title' | 'day' | 'question' | 'end'; text: string; sub?: string; from: number; to: number; x?: number; y?: number; rot?: number; size?: number; bg?: string};
export type Light = string | [string, string, number];
export type Shot = {id: string; a: number; b: number; lt: (f: number) => Light; cam: (f: number) => Cam; actors: (f: number) => Actor[];
  tw?: (f: number) => number; near?: V2; radius?: number; vis?: (f: number) => number; hits?: Hit[]; crack?: (f: number) => number; shatter?: (f: number) => number;
  dig?: (f: number) => number; help?: (f: number) => number; night?: number; over?: Over[]; office?: boolean; shake?: number[]};

export const SIT = {legL: -1.45, legR: -1.45, kneeL: 1.45, kneeR: 1.45};
export const HOLD_L = {armR: [-0.2, 0, 0.72], elbowR: -0.1}; // reaches to own right (partner on the right)
export const HOLD_R = {armL: [-0.2, 0, -0.72], elbowL: -0.1};
export const ARMS_UP = {armL: [-2.9, 0, 0.25], armR: [-2.9, 0, -0.25], elbowL: -0.1, elbowR: -0.1};
export const POINT_UP = {armR: [-2.9, 0, -0.15], elbowR: 0};
export const CROSSED = {armL: [-1.2, 0, -0.55], armR: [-1.2, 0, 0.55], elbowL: -1.6, elbowR: -1.6};
export const HIPS = {armL: [-0.2, 0, 0.6], armR: [-0.2, 0, -0.6], elbowL: -1.6, elbowR: -1.6};

const lerpN = (a: number[], b: number[], t: number) => a.map((v, i) => lerp(v, b[i], t));
// camera keyframes: [frame, pos, look, fov?]
export function C(k: [number, V3, V3, number?][]): (f: number) => Cam {
  return (f) => { if (f <= k[0][0]) return {pos: k[0][1], look: k[0][2], fov: k[0][3] ?? 40};
    for (let i = 1; i < k.length; i++) { const A = k[i - 1], B = k[i]; if (f <= B[0]) { const t = ease.inOut(clamp((f - A[0]) / Math.max(1, B[0] - A[0])));
      return {pos: lerpN(A[1], B[1], t) as V3, look: lerpN(A[2], B[2], t) as V3, fov: lerp(A[3] ?? 40, B[3] ?? 40, t)}; } }
    const L = k[k.length - 1]; return {pos: L[1], look: L[2], fov: L[3] ?? 40}; };
}
export const still = (pos: V3, look: V3, fov = 40) => () => ({pos, look, fov});
// path with timing: [frame, x, z]; returns position, facing and whether moving
export function path(f: number, pts: [number, number, number][], idleRot?: number) {
  if (f <= pts[0][0]) { const d = pts.length > 1 ? Math.atan2(pts[1][1] - pts[0][1], pts[1][2] - pts[0][2]) : (idleRot ?? 0); return {p: [pts[0][1], pts[0][2]] as V2, rot: idleRot ?? d, moving: false}; }
  for (let i = 1; i < pts.length; i++) { const A = pts[i - 1], B = pts[i]; if (f <= B[0]) { const t = clamp((f - A[0]) / Math.max(1, B[0] - A[0])); const still = A[1] === B[1] && A[2] === B[2];
    const rot = still ? (idleRot ?? 0) : Math.atan2(B[1] - A[1], B[2] - A[2]); return {p: [lerp(A[1], B[1], t), lerp(A[2], B[2], t)] as V2, rot, moving: !still}; } }
  const L = pts[pts.length - 1], P = pts[pts.length - 2]; const rot = idleRot ?? (P ? Math.atan2(L[1] - P[1], L[2] - P[2]) : 0); return {p: [L[1], L[2]] as V2, rot, moving: false};
}
// walking actor helper
export function walker(id: string, f: number, pts: [number, number, number][], pose: Record<string, any> = {}, idleRot?: number, speed = 14): Actor {
  const m = path(f, pts, idleRot); return {id, p: m.p, rot: m.rot, pose: {...pose, walk: f / speed, walkAmt: m.moving ? 1 : 0}};
}
export const A = (id: string, p: V2, rot: number, pose: Record<string, any> = {}, extra: Partial<Actor> = {}): Actor => ({id, p, rot, pose, ...extra});
export const at = (f: number, a: number, b: number) => f >= a && f < b;
export const day = () => 'day' as Light;
export const night = () => 'night' as Light;

// Camera solver: nobody in view may be closer than minD; pull back along the view axis, lift if the new spot is inside a building.
export function solveCam(cam: Cam, acts: Actor[], t: number, office = false, minD = 4.0): Cam {
  let [px, py, pz] = cam.pos; const [lx, ly, lz] = cam.look;
  const dir = () => { const L = Math.hypot(lx - px, ly - py, lz - pz) || 1; return [(lx - px) / L, (ly - py) / L, (lz - pz) / L, L]; };
  for (let i = 0; i < 60; i++) {
    const [dx, dy, dz, L] = dir(); const hz = Math.hypot(dx, dz) || 1; let near = false, occl = false;
    for (const a of acts) { const ax = a.p[0] - px, az = a.p[1] - pz, ay = (a.y ?? 0) + 1.3 - py; const d = Math.hypot(ax, az, ay); const along = ax * dx + ay * dy + az * dz;
      if (along / (d || 1) > 0.45 && d < minD) near = true;
      // someone standing in the line of sight, well in front of what we look at
      const lat = Math.hypot(ax - along * dx, ay - along * dy, az - along * dz); if (along > 0.5 && along < L - 1.6 && lat < 0.55) occl = true; }
    if (!near && !occl) break;
    if (occl && py < cam.pos[1] + 2.4) { py += 0.2; continue; }
    if (!near) break;
    const nx = px - dx / hz * 0.2, nz = pz - dz / hz * 0.2;
    if (!office && camBlocked(nx, py, nz, t)) py += 0.25; else { px = nx; pz = nz; }
  }
  return {pos: [px, py, pz], look: cam.look, fov: cam.fov};
}
