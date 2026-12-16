import * as THREE from 'three';
import React, {useEffect, useMemo} from 'react';
import {toon, TEX, INK_COLOR} from './toon';
import {V3, noise1, rng, lerp} from './core';

// Points of a hanging rope between a and b: parabolic sag reduced by tension, plus an optional travelling wobble.
export function ropePoints(a: V3, b: V3, o: {sag?: number; tension?: number; n?: number; wob?: number; t?: number; seed?: number; ground?: number} = {}) {
  const {sag = 0.22, tension = 0, n = 18, wob = 0, t = 0, seed = 0, ground = 0.03} = o;
  const d = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]);
  const out: V3[] = [];
  for (let i = 0; i <= n; i++) {
    const u = i / n; const s = 4 * u * (1 - u);
    const w = wob * Math.sin(u * Math.PI) * noise1(t * 3 + u * 2.5, seed);
    const y = Math.max(ground, lerp(a[1], b[1], u) - sag * d * s * (1 - tension) + w * 0.5);
    out.push([lerp(a[0], b[0], u) + w * 0.3, y, lerp(a[2], b[2], u) + w * 0.3]);
  }
  return out;
}
// A messy loop path around a center (for the knot); deterministic per seed.
export function tanglePoints(center: V3, R: number, seed: number, n = 18, height = 2.2): V3[] {
  const r = rng(seed * 31 + 7); const ph = r() * 6.28, turns = 1 + r() * 1.3, tilt = (r() - 0.5) * 1.2, yb = 0.5 + r() * (height - 0.8);
  const out: V3[] = [];
  for (let i = 0; i <= n; i++) {
    const u = i / n, a = ph + u * turns * Math.PI * 2, rr = R * (0.75 + 0.35 * Math.sin(u * 7 + seed));
    out.push([center[0] + Math.cos(a) * rr, Math.max(0.15, center[1] + yb + Math.sin(a + tilt) * R * 0.45 * Math.cos(u * 3)), center[2] + Math.sin(a) * rr]);
  }
  return out;
}
export const blendPts = (A: V3[], B: V3[], k: number): V3[] => A.map((p, i) => [lerp(p[0], B[i][0], k), lerp(p[1], B[i][1], k), lerp(p[2], B[i][2], k)]);

const inkMats = new Map<number, THREE.MeshBasicMaterial>();
const inkMat = () => { if (!inkMats.has(0)) inkMats.set(0, new THREE.MeshBasicMaterial({color: INK_COLOR, side: THREE.BackSide})); return inkMats.get(0)!; };
// Tube rope with painted twist texture + ink hull. grow (0..1) draws it progressively from the start.
export const Rope: React.FC<{pts: V3[]; radius?: number; color?: string; grow?: number; glow?: number; ink?: boolean}> = ({pts, radius = 0.055, color = '#c9a26a', grow = 1, glow = 0, ink = true}) => {
  const key = pts.map((p) => p[0].toFixed(3) + ',' + p[1].toFixed(3) + ',' + p[2].toFixed(3)).join('|') + grow.toFixed(3) + radius;
  const geos = useMemo(() => {
    if (grow <= 0.001 || pts.length < 2) return null;
    const v = pts.map((p) => new THREE.Vector3(...p));
    let curve: THREE.Curve<THREE.Vector3> = new THREE.CatmullRomCurve3(v, false, 'centripetal');
    if (grow < 1) { const full = curve as THREE.CatmullRomCurve3; const m = Math.max(2, Math.round(v.length * 2 * grow)); const sub: THREE.Vector3[] = []; for (let i = 0; i <= m; i++) sub.push(full.getPointAt((i / m) * grow)); curve = new THREE.CatmullRomCurve3(sub); }
    const len = curve.getLength(); const seg = Math.max(8, Math.min(90, Math.round(len * 14)));
    const g = new THREE.TubeGeometry(curve, seg, radius, 7, false);
    const uv = g.attributes.uv as THREE.BufferAttribute; for (let i = 0; i < uv.count; i++) uv.setX(i, uv.getX(i) * len * 3.2);
    const gi = ink ? new THREE.TubeGeometry(curve, seg, radius * 1.45, 7, false) : null;
    return {g, gi};
  }, [key]);
  useEffect(() => () => { geos?.g.dispose(); geos?.gi?.dispose(); }, [geos]);
  if (!geos) return null;
  const mat = toon('#ffffff', TEX.rope(color), glow > 0 ? color : undefined, glow);
  return <>
    <mesh geometry={geos.g} material={mat} castShadow />
    {geos.gi && <mesh geometry={geos.gi} material={inkMat()} />}
  </>;
};
