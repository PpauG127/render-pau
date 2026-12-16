import * as THREE from 'three';
import React from 'react';
import {AbsoluteFill, Audio, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import {FPS, V3, keys, keys3, ease, inv, clamp, lerp, spring01, shake, rng, noise1} from '../../lib/core';
import {Block, toon, TEX} from '../../lib/toon';
import {Character, Look, PROP} from '../../lib/Character';
import {LIGHTS, mixLights, Sky, Lighting, Ground, makeTerrain, House, Well, Tree, Lantern, Clouds, LightSet} from '../../lib/World';
import {Motes, Poof} from '../../lib/Creatures';
import {Rope, ropePoints, tanglePoints, blendPts} from '../../lib/Rope';
import {Dog} from '../../lib/Animals';
import {Captions, Label, Stamp, Flash, Grade, FONT_CSS, Word} from '../../lib/Overlays';
import wordsData from './words.json';

const WORDS = (wordsData as any).words as Word[];
const L = LIGHTS;
const terrain = makeTerrain(5, 15.5);
const HOUSES: {p: V3; r: number}[] = [{p: [-12.5, 0, -6], r: Math.PI / 4}, {p: [-6.5, 0, -15.5], r: 0.3}, {p: [12.5, 0, -6], r: -Math.PI / 4}, {p: [-13.5, 0, 6.5], r: Math.PI / 2}, {p: [13.5, 0, 6.5], r: -Math.PI / 2}];
const TREES: V3[] = (() => { const R = rng(21); const out: V3[] = []; for (let i = 0; i < 24; i++) { const a = (i / 24) * Math.PI * 2 + R() * 0.2, r = 19 + R() * 5; const x = Math.cos(a) * r, z = Math.sin(a) * r; if (z > 12 && Math.abs(x) < 9) continue; out.push([x, terrain.heightAt(Math.round(x), Math.round(z)), z]); } return out; })();

// ---------------- the people ----------------
const N = 14, YOU = 6, KID = 13, SP = 2.2, R0 = 5.5;
const SHIRTS = ['#c9a36b', '#7a9cc6', '#b8695a', '#8fae6b', '#d6b45a', '#9a7fb8', '#e9dcb8', '#6aa6a0', '#c98a5a', '#a6a6b8', '#b87a9a', '#7fae8f', '#d69a6a', '#5a8ac6'];
const HAIRS = ['#5a3620', '#2a1a14', '#8a5a2e', '#c99a4a', '#3a2418', '#6a3a1a', '#1a1410'];
const lookOf = (i: number, belt?: string): Look => i === YOU ? {outfit: 'villager', sprout: true, scarf: '#d8453a', shirt: '#e9dcb8', seed: 7, belt}
  : {outfit: 'villager', shirt: SHIRTS[i], hair: HAIRS[i % HAIRS.length], seed: 20 + i, belt, pants: i % 3 ? '#6b5a48' : '#4a5a7a'};
const sizeOf = (i: number) => (i === KID ? 'kid' : 'adult') as 'kid' | 'adult';

// path: arc of the ring (i=0..13) continued by the kid's chase route
const arcAng = (i: number) => (i - YOU) * (300 / 13) * Math.PI / 180;
const WAY: [number, number][] = [[-2, -7.6], [-7, -6.4], [-9.2, -1.5], [-7, 4.6], [0, 7.4], [6.8, 5], [4.6, 1.6], [2.9, -2.1], [-0.6, -3.2], [-3.1, -0.3], [-1.2, 3], [2.4, 2.6], [5.6, -0.6], [8, -3.2], [8, -6.6], [4.6, -8.6], [0.4, -6.6], [-2.6, -3]];
const PATH = (() => {
  const raw: THREE.Vector3[] = [];
  for (let k = 0; k <= 60; k++) { const a = arcAng(0) + (arcAng(13) - arcAng(0)) * k / 60; raw.push(new THREE.Vector3(R0 * Math.sin(a), 0, R0 * Math.cos(a))); }
  const c = new THREE.CatmullRomCurve3([raw[raw.length - 1], ...WAY.map(([x, z]) => new THREE.Vector3(x, 0, z))], false, 'centripetal');
  const pts = [...raw, ...c.getPoints(400).slice(1)];
  const cum = [0]; for (let i = 1; i < pts.length; i++) cum.push(cum[i - 1] + pts[i].distanceTo(pts[i - 1]));
  // cumulative s at each waypoint (nearest sample)
  const wS = WAY.map(([x, z]) => { let best = 0, bd = 1e9; for (let i = 61; i < pts.length; i++) { const d = Math.hypot(pts[i].x - x, pts[i].z - z); if (d < bd) { bd = d; best = i; } } return cum[best]; });
  return {pts, cum, arcLen: cum[60], wS};
})();
function pathAt(s: number): {p: [number, number]; dir: [number, number]} {
  const {pts, cum} = PATH; s = clamp(s, 0, cum[cum.length - 1] - 0.01);
  let lo = 0, hi = cum.length - 1; while (hi - lo > 1) { const m = (lo + hi) >> 1; if (cum[m] <= s) lo = m; else hi = m; }
  const u = (s - cum[lo]) / Math.max(1e-6, cum[hi] - cum[lo]); const a = pts[lo], b = pts[hi];
  const dx = b.x - a.x, dz = b.z - a.z, l = Math.hypot(dx, dz) || 1;
  return {p: [a.x + dx * u, a.z + dz * u], dir: [dx / l, dz / l]};
}
const W = PATH.wS;
// head (kid) progress along the path
const sHead = (f: number) => keys(f, [[0, PATH.arcLen], [339, PATH.arcLen], [356, PATH.arcLen + 1.2], [385, W[2]], [397, W[5]], [421, W[11]], [446, W[14]], [470, W[17] - 0.2]], ease.linear);
const knotK = (f: number) => keys(f, [[452, 0], [500, 1]], ease.inOut) * (1 - keys(f, [[885, 0], [935, 1]], ease.inOut));
const tight = (f: number) => keys(f, [[600, 0], [650, 1]]) * (1 - keys(f, [[743, 0], [765, 1]]));
const relax = (f: number) => keys(f, [[743, 0], [770, 1]]);
const released = (i: number, f: number) => i === YOU - 1 ? keys(f, [[825, 0], [840, 1]]) : i === YOU + 1 ? keys(f, [[852, 0], [866, 1]]) : keys(f, [[885, 0], [930, 1]]);
const untied = (f: number) => f >= 932;
const KC: V3 = [0, 0, 0];
const slot = (i: number) => { const r = rng(i * 17 + 3); const a = (i - YOU) / N * Math.PI * 2; return {a, r: 2.5 + r() * 0.3, lift: r() > 0.7 ? 0.22 : 0, tilt: (r() - 0.5) * 0.35}; };

type PS = {p: V3; yaw: number; walk: number; walkAmt: number; roll: number; pitch: number; lift: number};
function person(i: number, f: number): PS {
  // chain/conga position
  const s = sHead(f) - (KID - i) * SP;
  let off = 0;
  if (i === YOU) off -= keys(f, [[177, 0], [190, 0.8]], ease.backOut);
  if (i === YOU + 1) off -= keys(f, [[214, 0], [232, 0.8]], ease.backOut);
  const pa = pathAt(s + off);
  const moving = clamp(Math.abs(sHead(f + 1) - sHead(f)) * 3);
  const outward = Math.atan2(pa.p[0], pa.p[1]);
  const along = Math.atan2(-pa.dir[0], -pa.dir[1]); // chain is dragged toward the head: face the direction of travel
  let yaw = moving > 0.05 ? along : outward;
  if (f > 339 && f < 470 && moving > 0.05) yaw = Math.atan2(pa.dir[0], pa.dir[1]);
  let p: V3 = [pa.p[0], 0, pa.p[1]];
  // hook jolt: the rope is pulled from the kid's end
  const jolt = keys(f, [[141 + Math.abs(KID - i) * 0.8, 0], [146 + Math.abs(KID - i) * 0.8, 1], [160 + Math.abs(KID - i), 0]], ease.out);
  p = [p[0] + Math.cos(yaw) * 0.25 * jolt, 0, p[2] - Math.sin(yaw) * 0.25 * jolt];
  // knot
  const k = knotK(f);
  if (k > 0) {
    const sl = slot(i); const rr = sl.r * (1 - 0.1 * tight(f)) + 0.35 * relax(f) + 1.7 * released(i, f);
    let kp: V3 = [KC[0] + Math.sin(sl.a) * rr, sl.lift * (1 - relax(f)), KC[2] + Math.cos(sl.a) * rr];
    let kyaw = sl.a;
    if (i === YOU && f >= 784) { // you walk around the knot, following your rope back
      const a = sl.a + keys(f, [[784, 0], [879, 2.4]], ease.inOut); const r2 = rr + 0.9 * keys(f, [[784, 0], [800, 1]]);
      kp = [Math.sin(a) * r2, 0, Math.cos(a) * r2]; kyaw = a + Math.PI / 2;
    }
    p = [lerp(p[0], kp[0], k), lerp(0, kp[1], k), lerp(p[2], kp[2], k)];
    yaw = lerp(yaw, kyaw, k);
    if (k >= 1 || f > 600) yaw = kyaw;
  }
  // free: step outward into a relaxed circle
  const fr = keys(f, [[905, 0], [975, 1]], ease.inOut);
  if (fr > 0) {
    const a = arcAng(i); const target: V3 = [Math.sin(a) * 5.2, 0, Math.cos(a) * 5.2];
    const ya = a; p = [lerp(p[0], target[0], fr), lerp(p[1], 0, fr), lerp(p[2], target[2], fr)]; yaw = fr > 0.5 ? ya : yaw;
  }
  const walkAmt = Math.max(moving, k > 0 && k < 1 ? 0.8 : 0, fr > 0 && fr < 1 ? 0.8 : 0, i === YOU && f > 784 && f < 879 ? 0.9 : 0);
  const walk = f / 14 + i * 0.37;
  // sneeze domino (7,8,9 fall over)
  const fallStart = {7: 284, 8: 292, 9: 300} as Record<number, number>;
  const roll = fallStart[i] ? keys(f, [[fallStart[i], 0], [fallStart[i] + 8, 1.45], [318, 1.45], [330, 0]], ease.in) * (i % 2 ? 1 : -1) : 0;
  return {p, yaw, walk, walkAmt: walkAmt * (Math.abs(roll) > 0.1 ? 0 : 1), roll, pitch: 0, lift: 0};
}
function beltPoint(st: PS, i: number, side: number): V3 {
  const P = PROP[sizeOf(i)]; const lx = side * P.w * 0.56, ly = P.leg * 2 + P.torso * 0.1;
  const x1 = lx * Math.cos(st.roll) - ly * Math.sin(st.roll), y1 = lx * Math.sin(st.roll) + ly * Math.cos(st.roll);
  return [st.p[0] + x1 * Math.cos(st.yaw), st.p[1] + y1, st.p[2] - x1 * Math.sin(st.yaw)];
}
function sideToward(st: PS, target: V3) { const xa = [Math.cos(st.yaw), -Math.sin(st.yaw)]; return (target[0] - st.p[0]) * xa[0] + (target[2] - st.p[2]) * xa[1] >= 0 ? 1 : -1; }

// ---------------- scene pieces ----------------
const Town: React.FC<{f: number; lanterns?: number}> = ({f, lanterns = 0}) => <>
  <Ground terrain={terrain} size={30} />
  {HOUSES.map((h, i) => <House key={i} position={h.p} rotation={h.r} lit={lanterns} />)}
  <Well position={[0, 0, 0]} />
  {TREES.map((p, i) => <Tree key={i} position={p} f={f} seed={i} s={0.95 + (i % 3) * 0.12} />)}
  {[[-10.5, 0, 9], [10.5, 0, 9], [10.8, 0, -10.5]].map((p, i) => <Lantern key={i} position={p as V3} on={lanterns} f={f} />)}
  <Market />
</>;
const Market: React.FC = () => { const cloth = ['#d8453a', '#e9dcb8', '#5a8ac6'];
  return <group position={[9.3, 0, -3.4]} rotation={[0, -0.95, 0]}>
    {[-1.6, 1.6].map((x) => <group key={x} position={[x, 0, 0]}>
      <Block size={[1.0, 0.8, 1.6]} position={[0, 0.4, 0]} material={toon('#ffffff', TEX.planks())} ink={0.03} />
      {[[-0.45, -0.75], [0.45, -0.75], [-0.45, 0.75], [0.45, 0.75]].map(([a, b], i) => <Block key={i} size={[0.12, 2.3, 0.12]} position={[a, 1.15, b]} material={toon('#ffffff', TEX.log())} ink={0.02} />)}
      {[0, 1, 2, 3].map((k) => <Block key={k} size={[1.3, 0.1, 0.45]} position={[0, 2.35, -0.68 + k * 0.45]} rotation={[0, 0, (x > 0 ? -1 : 1) * 0.15]} material={toon(cloth[(k + (x > 0 ? 1 : 0)) % 3])} ink={0.02} />)}
      {[0, 1, 2].map((k) => <Block key={'c' + k} size={[0.28, 0.28, 0.28]} position={[0, 0.95, -0.5 + k * 0.5]} material={toon(['#f08a2c', '#7fb24a', '#d8453a'][k])} ink={0.02} />)}
    </group>)}
  </group>; };

const People: React.FC<{f: number; only?: number[]; exprFor?: (i: number) => any; poseFor?: (i: number) => any}> = ({f, only, exprFor, poseFor}) => {
  const belted = !untied(f) || f >= 1050;
  return <>{Array.from({length: N}).map((_, i) => {
    if (only && !only.includes(i)) return null; const st = person(i, f); const P = PROP[sizeOf(i)];
    const beltCol = f >= 1050 ? (i === YOU ? '#d8453a' : ['#5a8ac6', '#e0b84a', '#7fb24a', '#c46ab0'][i % 4]) : (i === YOU ? '#d8453a' : '#c9a26a');
    const tieBack = f >= 1050 ? (i === YOU ? 1 : clamp((f - (1062 + (i % 7) * 6)) / 6)) : 1;
    return <group key={i} position={st.p} rotation={[0, st.yaw, 0]}>
      <group rotation={[st.pitch, 0, st.roll]}>
        <Character look={lookOf(i, belted && tieBack > 0.5 ? beltCol : undefined)} size={sizeOf(i)} pose={{f: f + i * 11, walk: st.walk, walkAmt: st.walkAmt, expr: exprFor?.(i) ?? 'neutral', ...(poseFor?.(i) ?? {})}} />
      </group>
    </group>; })}</>;
};
const Ropes: React.FC<{f: number}> = ({f}) => {
  const out: React.ReactNode[] = []; const t = f / FPS;
  const frozen = untied(f);
  const S = frozen ? null : Array.from({length: N}).map((_, i) => person(i, f));
  const S930 = Array.from({length: N}).map((_, i) => person(i, 931));
  for (let i = 0; i < N - 1; i++) {
    const A = frozen ? S930[i] : S![i], B = frozen ? S930[i + 1] : S![i + 1];
    let a = beltPoint(A, i, sideToward(A, B.p)), b = beltPoint(B, i + 1, sideToward(B, A.p));
    const tens = tight(f); const jolt = keys(f, [[141, 0], [146, 1], [165, 0]]);
    let pts = ropePoints(a, b, {sag: 0.22 * (1 - jolt * 0.8) + 0.25 * relax(f), tension: Math.max(tens, jolt * 0.7), wob: 0.05 + 0.12 * jolt + 0.06 * tens, t, seed: i});
    const kk = knotK(f) * (1 - 0.85 * Math.max(released(i, f) * 0, 0));
    if (kk > 0) { const tp = tanglePoints(KC, 2.1 + 0.4 * relax(f) - 0.25 * tens, i, pts.length - 1, 2.6); tp[0] = a; tp[tp.length - 1] = b; const rel = Math.max(i === YOU - 1 ? keys(f, [[825, 0], [845, 1]]) : 0, i === YOU ? keys(f, [[852, 0], [872, 1]]) : 0); pts = blendPts(pts, tp, kk * (1 - rel * 0.9)); }
    if (frozen) { const d = keys(f, [[932, 0], [950, 1]], ease.in); pts = pts.map((p) => [p[0], lerp(p[1], 0.06, d), p[2]] as V3); }
    const mine = i === YOU || i === YOU - 1;
    const fade = frozen ? 1 - keys(f, [[1030, 0], [1050, 1]]) : 1;
    if (fade > 0.02) out.push(<Rope key={'r' + i} pts={pts} color={mine ? '#d8453a' : '#c9a26a'} radius={(mine ? 0.06 : 0.05) * fade} glow={mine && f > 743 && f < 932 ? 0.35 : 0} />);
  }
  // new ropes by choice
  if (f >= 1060) {
    const pairs: [number, number, string, number][] = [[0, 1, '#5a8ac6', 1064], [2, 3, '#e0b84a', 1074], [3, 4, '#7fb24a', 1086], [8, 9, '#c46ab0', 1080], [9, 10, '#5a8ac6', 1094], [11, 12, '#e0b84a', 1070], [12, 13, '#7fb24a', 1100], [YOU, YOU + 1, '#d8453a', 1128]];
    for (const [x, y, c, f0] of pairs) {
      const A = person(x, f), B = person(y, f); const a = beltPoint(A, x, sideToward(A, B.p)), b = beltPoint(B, y, sideToward(B, A.p));
      out.push(<Rope key={'n' + x} pts={ropePoints(a, b, {sag: 0.3, wob: 0.03, t, seed: x + 50})} color={c} grow={ease.out(clamp((f - f0) / 18))} radius={0.055} />);
    }
  }
  return <>{out}</>;
};

// ---------------- camera ----------------
type Cam = {pos: V3; look: V3; fov?: number; roll?: number};
const CamRig: React.FC<{cam: Cam; f: number; hits?: number[]; shakeAmp?: number}> = ({cam, f, hits = [], shakeAmp = 0.25}) => {
  const {camera} = useThree(); const c = camera as THREE.PerspectiveCamera; const t = f / FPS; const sh = shake(f, hits, shakeAmp);
  c.position.set(cam.pos[0] + Math.sin(t * 0.8) * 0.04 + sh.x, cam.pos[1] + Math.sin(t * 1.1) * 0.03 + sh.y, cam.pos[2]);
  c.up.set(0, 1, 0); c.lookAt(cam.look[0] + sh.x * 0.5, cam.look[1] + sh.y * 0.5, cam.look[2]); c.rotateZ((cam.roll ?? 0) + sh.r);
  c.fov = cam.fov ?? 40; c.near = 0.1; c.far = 500; c.updateProjectionMatrix(); return null;
};
const follow = (i: number, f: number, off: V3, lookY = 1.2, fov = 40): Cam => { const st = person(i, f); const fx = Math.sin(st.yaw), fz = Math.cos(st.yaw); const rx = Math.cos(st.yaw), rz = -Math.sin(st.yaw);
  return {pos: [st.p[0] + fx * off[2] + rx * off[0], off[1], st.p[2] + fz * off[2] + rz * off[0]], look: [st.p[0], lookY, st.p[2]], fov}; };

type Shot = {a: number; b: number; L: (f: number) => LightSet; cam: (f: number) => Cam; hits?: number[]; shakeAmp?: number; target?: V3; extent?: number; extra?: (f: number) => React.ReactNode; over?: (f: number) => React.ReactNode; expr?: (f: number) => (i: number) => any; pose?: (f: number) => (i: number) => any};
const MORNING = mixLights(L.day, L.sunrise, 0.45);
const youExpr = (f: number) => (i: number) => i === YOU ? (f < 141 ? 'neutral' : f < 165 ? 'surprised' : 'happy') : (f > 129 && f < 141 ? 'wonder' : f >= 141 && f < 170 ? 'surprised' : 'neutral');
const SHOTS: Shot[] = [
  // A hook: you, two ropes, the whole tied town
  {a: 0, b: 173, L: () => MORNING, target: [0, 0, 3], extent: 13, hits: [143], shakeAmp: 0.12,
    cam: (f) => ({pos: keys3(f, [[0, [0.3, 1.6, 10.6]], [30, [0.3, 1.65, 10.9]], [100, [3.2, 7.2, 16.5]], [128, [3.0, 7.4, 16.8]], [140, [0.4, 1.55, 10.2]], [173, [0.3, 1.5, 9.8]]], ease.inOut),
      look: keys3(f, [[0, [0, 1.25, 5.5]], [30, [0, 1.25, 5.5]], [100, [0, 0.6, 0]], [128, [0, 0.6, 0]], [140, [0, 1.25, 5.4]], [173, [0, 1.25, 5.4]]], ease.inOut), fov: keys(f, [[0, 38], [100, 46], [130, 46], [140, 38]])}),
    expr: youExpr, pose: (f) => (i) => ({blink: i === YOU && f < 45 ? -1 : 0, look: f > 129 && f < 170 ? [i === YOU ? 0.8 : 0.6, 0.1] : [0, 0], head: f > 129 && f < 170 ? [0, i === YOU ? 0.5 : 0.4, 0] : [0, 0, 0]}),
    over: (f) => <><Label text="YOU" x={540} y={330} from={0} to={60} arrow="down" />
      <Stamp text="1 TOWN. 1 ROPE." x={540} y={520} from={66} to={126} rot={-4} size={72} /></>},
  // B a step for a step
  {a: 173, b: 247, L: () => MORNING, target: [1, 0, 5], extent: 8,
    cam: (f) => ({pos: keys3(f, [[173, [0.7, 1.7, 13.4]], [247, [0.6, 1.65, 12.8]]]), look: [0.6, 1.05, 5.0], fov: 44}),
    expr: (f) => (i) => i === YOU ? (f < 200 ? 'smug' : 'grin') : i === YOU + 1 ? (f < 214 ? 'neutral' : 'surprised') : 'neutral',
    pose: (f) => (i) => i === YOU + 1 && f > 214 && f < 235 ? {lean: 0.25, armL: [-1.2, 0, 0.5], armR: [-1.0, 0, -0.5]} : i === YOU ? {look: [0.8, 0], head: [0, 0.45, 0]} : {},
    over: (f) => <Label text="neighbor" x={800} y={560} from={208} to={244} arrow="down" size={70} />},
  // C sneeze domino
  {a: 247, b: 331, L: () => MORNING, target: [2, 0, 5], extent: 9, hits: [256], shakeAmp: 0.07,
    cam: (f) => ({pos: keys3(f, [[247, [2.4, 1.6, 11.6]], [331, [2.8, 1.8, 12.2]]]), look: [2.6, 0.9, 4.6], fov: 46}),
    expr: (f) => (i) => i === YOU ? (f < 253 ? 'wonder' : f < 262 ? 'angry' : f < 300 ? 'surprised' : 'grin') : [YOU + 1, YOU + 2, YOU + 3].includes(i) ? (f < 280 ? 'neutral' : 'surprised') : 'neutral',
    pose: (f) => (i) => i === YOU ? {squash: keys(f, [[247, 0], [252, -0.4], [255, 0.6], [262, 0]]), head: [keys(f, [[247, 0], [252, -0.3], [255, 0.45], [264, 0]]), 0, 0], mouthOpen: f >= 253 && f < 258 ? 1 : 0, blink: f >= 250 && f < 256 ? 1 : 0} : {},
    extra: (f) => <Poof f={f} f0={254} origin={[person(YOU, f).p[0], 1.6, person(YOU, f).p[2] + 0.4]} color="#ffffff" color2="#e8f4ff" n={16} power={1.1} life={16} seed={4} />,
    over: (f) => <Stamp text="ACHOO!" x={330} y={560} from={253} to={282} rot={-8} size={86} />},
  // D the kid and the dog
  {a: 331, b: 385, L: () => mixLights(L.day, L.sunrise, 0.3), target: [1, 0, -6], extent: 10,
    cam: (f) => ({pos: keys3(f, [[331, [3.6, 1.6, -11.6]], [358, [4.2, 2.4, -13.2]], [385, [4.4, 3.2, -14.4]]]), look: keys3(f, [[331, [1.0, 0.8, -5.6]], [385, [-3.0, 0.8, -7.0]]]), fov: 44}),
    expr: (f) => (i) => i === KID ? (f < 345 ? 'wonder' : 'happy') : f > 360 ? 'surprised' : 'neutral',
    pose: (f) => (i) => i === KID && f > 345 ? {lean: 0.3, armL: [-1.4, 0, 0.3], armR: [-1.3, 0, -0.3]} : {},
    extra: (f) => { const s = keys(f, [[331, 0], [345, 0.5], [385, 7]], ease.in); const p = pathAt(PATH.arcLen + 2.8 + s);
      return <Dog position={[p.p[0], 0, p.p[1]]} rotation={Math.atan2(p.dir[0], p.dir[1])} f={f} run={f / 9} runAmt={f > 343 ? 1 : 0.2} />; },
    over: (f) => <><Label text="the kid" x={420} y={560} from={339} to={362} arrow="down" size={74} /><Stamp text="the dog" sub="(not tied)" x={540} y={470} from={362} to={384} rot={4} size={64} /></>},
  // E1 Left / Right (aerial)
  {a: 385, b: 410, L: () => L.day, target: [0, 0, 0], extent: 16,
    cam: (f) => ({pos: [keys(f, [[385, -4], [410, 4]]), 17, 12.5], look: [0, 0, 0], fov: 46, roll: keys(f, [[385, -0.06], [397, 0.06], [410, 0]])})},
  // E2 Around the well
  {a: 410, b: 431, L: () => L.day, target: [0, 0, 0], extent: 10,
    cam: (f) => ({pos: [Math.sin(f / 18) * 3.0, 13.5, 9.5 + Math.cos(f / 18) * 1.0], look: [0, 0.3, -0.5], fov: 50})},
  // E3 Through the market
  {a: 431, b: 464, L: () => L.day, target: [8, 0, -4], extent: 9,
    cam: (f) => ({pos: keys3(f, [[431, [5.6, 3.2, -13.0]], [464, [5.0, 3.0, -13.4]]]), look: keys3(f, [[431, [7.6, 1.0, -3.4]], [464, [6.4, 1.0, -6.2]]]), fov: 48}),
    expr: () => () => 'surprised', extra: (f) => { const s = keys(f, [[431, W[13]], [464, W[17]]]); const p = pathAt(s + 3);
      return <Dog position={[p.p[0], 0, p.p[1]]} rotation={Math.atan2(p.dir[0], p.dir[1])} f={f} run={f / 9} runAmt={1} />; }},
  // F the giant knot forms
  {a: 464, b: 553, L: () => mixLights(L.day, L.sunrise, 0.3), target: [0, 0, 0], extent: 9, hits: [528], shakeAmp: 0.08,
    cam: (f) => ({pos: [Math.sin(f / 45 + 0.4) * 9.5, keys(f, [[464, 7.5], [553, 5.0]]), Math.cos(f / 45 + 0.4) * 9.5], look: [0, 1.0, 0], fov: 46}),
    expr: (f) => (i) => f < 500 ? 'surprised' : i === YOU ? 'deadpan' : ['scared', 'surprised', 'angry', 'deadpan'][i % 4],
    extra: (f) => <Dog position={[keys(f, [[464, 3.5], [520, 4.2]]), 0, keys(f, [[464, 4.5], [520, 4.8]])]} rotation={-2.4} f={f} run={f / 12} runAmt={f < 515 ? 0.6 : 0} />,
    over: (f) => <Stamp text="1 GIANT KNOT" x={540} y={520} from={528} to={551} rot={-4} size={78} />},
  // G nobody can move / night / tighter
  {a: 553, b: 674, L: (f) => mixLights(L.sunrise, L.night, inv(590, 612, f)), target: [0, 0, 0], extent: 8, hits: [645, 652], shakeAmp: 0.05,
    cam: (f) => f < 594 ? {pos: keys3(f, [[553, [0.6, 3.4, 7.6]], [594, [0.4, 3.1, 7.0]]]), look: [0, 1.2, 0], fov: 46}
      : f < 623 ? {pos: [5.5, 6.5, 9.0], look: [0, 1.0, 0], fov: 50}
      : follow(YOU, f, [0.3, 1.7, 4.4], 1.35, keys(f, [[623, 44], [674, 38]])),
    expr: (f) => (i) => i === YOU ? (f < 623 ? 'deadpan' : 'scared') : f < 594 ? ['deadpan', 'angry', 'scared'][i % 3] : 'scared',
    pose: (f) => (i) => ({tremble: f > 623 ? 0.8 : 0, armL: [0, 0, 0.05], armR: [0, 0, -0.05]}),
    over: () => null},
  // H you stop pulling
  {a: 674, b: 784, L: () => L.night, target: [0, 0, 0], extent: 8,
    cam: (f) => follow(YOU, f, [keys(f, [[674, 0.4], [784, 0.15]]), keys(f, [[674, 1.7], [784, 1.6]]), keys(f, [[674, 4.4], [784, 3.3]])], 1.4, 38),
    expr: (f) => (i) => i === YOU ? (f < 740 ? 'wonder' : f < 772 ? 'sleepy' : 'happy') : f > 760 ? 'surprised' : 'scared',
    pose: (f) => (i) => i === YOU ? {lean: -0.06 * relax(f), squash: -0.1 * relax(f), armL: [0, 0, 0.12 * relax(f)], armR: [0, 0, -0.12 * relax(f)]} : {tremble: 0.6 * (1 - relax(f))},
    over: (f) => <Label text="*stops pulling*" x={540} y={560} from={746} to={782} arrow="none" size={66} rot={-3} />},
  // I follow your rope back
  {a: 784, b: 879, L: () => mixLights(L.night, L.dawn, inv(784, 879, 784 + 0.3 * (879 - 784))), target: [0, 0, 0], extent: 8,
    cam: (f) => { const p = person(YOU, f).p; const a = Math.atan2(p[0], p[2]); const r = Math.hypot(p[0], p[2]) + 4.6; return {pos: [Math.sin(a + 0.55) * r, 2.4, Math.cos(a + 0.55) * r], look: [p[0], 1.1, p[2]], fov: 46}; },
    expr: (f) => (i) => i === YOU ? 'happy' : (i === YOU - 1 && f > 825) || (i === YOU + 1 && f > 852) ? 'grin' : 'wonder',
    extra: (f) => <>{f > 825 && f < 860 && <Poof f={f} f0={826} origin={[person(YOU - 1, f).p[0], 1.2, person(YOU - 1, f).p[2]]} color="#ffe39a" color2="#ffffff" n={14} power={1.2} life={18} seed={8} />}
      {f > 852 && <Poof f={f} f0={853} origin={[person(YOU + 1, f).p[0], 1.2, person(YOU + 1, f).p[2]]} color="#ffe39a" color2="#ffffff" n={14} power={1.2} life={18} seed={9} />}</>,
    over: (f) => <><Stamp text="1" x={300} y={600} from={826} to={852} rot={-6} size={96} /><Stamp text="2" x={780} y={600} from={853} to={877} rot={6} size={96} /></>},
  // J the knot lets go (dawn)
  {a: 879, b: 962, L: (f) => mixLights(L.dawn, L.sunrise, inv(879, 962, f)), target: [0, 0, 0], extent: 12,
    cam: (f) => ({pos: keys3(f, [[879, [0.5, 4.6, 10.5]], [962, [0.3, 8.5, 15.0]]], ease.inOut), look: [0, 1.0, 0], fov: 46}),
    expr: (f) => () => f < 905 ? 'wonder' : 'grin',
    extra: (f) => <>{f > 930 && f < 960 && Array.from({length: 6}).map((_, k) => <Poof key={k} f={f} f0={932 + k * 2} origin={[Math.sin(k) * 4, 0.8, Math.cos(k) * 4]} color="#ffe39a" color2="#ffffff" n={10} power={1.4} life={18} seed={k + 30} />)}</>},
  // K for once, everyone is free
  {a: 962, b: 1044, L: () => L.sunrise, target: [0, 0, 2], extent: 12,
    cam: (f) => ({pos: keys3(f, [[962, [0.8, 6.0, 15.0]], [1044, [0.4, 5.2, 13.6]]]), look: [0, 0.9, 0.5], fov: 46}),
    expr: () => (i) => (i === KID ? 'happy' : 'grin'),
    pose: (f) => (i) => f > 990 ? {armL: [-2.6 - 0.2 * Math.sin(f / 8 + i), 0, 0.35], armR: [-2.6 - 0.2 * Math.sin(f / 8 + i + 1), 0, -0.35], lift: Math.max(0, Math.sin((f - 990) / 6 + i)) * 0.15} : {},
    extra: (f) => <Dog position={[person(KID, f).p[0] + 0.9, 0, person(KID, f).p[2] + 0.6]} rotation={-1.6} f={f} run={f / 10} runAmt={f > 1000 ? 0.5 : 0} />,
    over: (f) => <Stamp text="FREE" x={540} y={520} from={1017} to={1042} rot={-5} size={96} bg="#ffd35a" />},
  // L tied again, by choice (ends on a mirror of frame 1)
  {a: 1044, b: 1200, L: () => MORNING, target: [0, 0, 3], extent: 13,
    cam: (f) => f < 1120 ? {pos: keys3(f, [[1044, [6.0, 3.6, 13.0]], [1120, [4.6, 3.0, 12.0]]]), look: [0, 1.0, 1.5], fov: 50}
      : {pos: keys3(f, [[1120, [1.1, 1.6, 12.2]], [1165, [1.0, 1.6, 12.0]], [1200, [0.3, 1.6, 10.6]]], ease.inOut), look: keys3(f, [[1120, [1.0, 1.1, 5.0]], [1165, [1.0, 1.1, 5.0]], [1200, [0.3, 1.2, 5.4]]]), fov: keys(f, [[1120, 40], [1200, 38]])},
    expr: (f) => (i) => i === YOU ? (f < 1140 ? 'happy' : 'grin') : i === YOU + 1 && f > 1135 ? 'grin' : 'happy',
    pose: (f) => (i) => i === YOU && f > 1112 && f < 1150 ? {armR: [-1.3, 0, -0.2], elbowR: -0.2} : i === YOU + 1 && f > 1130 && f < 1155 ? {armL: [-1.2, 0, 0.2]} : {},
    over: (f) => <Label text="by choice" x={540} y={1500} from={1147} to={1199} arrow="up" size={84} color="#ffd6d0" />},
];

export const TiedFilm: React.FC<{captions?: boolean; audio?: boolean}> = ({captions = true, audio = true}) => {
  const f = useCurrentFrame(); const {width, height} = useVideoConfig();
  const shot = SHOTS.find((s) => f >= s.a && f < s.b) ?? SHOTS[SHOTS.length - 1];
  const Lt = shot.L(f); const night = f >= 600 && f < 880;
  return <AbsoluteFill style={{background: '#000'}}>
    <style>{FONT_CSS}</style>
    <ThreeCanvas width={width} height={height} shadows gl={{antialias: true, toneMapping: THREE.ACESFilmicToneMapping, outputColorSpace: THREE.SRGBColorSpace}} camera={{fov: 40, position: [0, 2, 10]}}>
      <CamRig cam={shot.cam(f)} f={f} hits={shot.hits} shakeAmp={shot.shakeAmp} />
      <Sky L={Lt} />
      <Lighting L={Lt} target={shot.target ?? [0, 0, 0]} extent={shot.extent ?? 14} />
      {night && <pointLight position={[0, 5.5, 2]} color="#8fa0ff" intensity={8} distance={18} decay={1.3} />}
      {night && <pointLight position={[2, 2.5, 5]} color="#ffb052" intensity={8} distance={10} decay={1.5} />}
      <Town f={f} lanterns={night ? 1 : 0} />
      <People f={f} exprFor={shot.expr?.(f)} poseFor={shot.pose?.(f)} />
      <Ropes f={f} />
      {shot.extra?.(f)}
      {night && <Motes f={f} center={[0, 2, 0]} spread={[10, 4, 10]} color="#c9c2ff" opacity={0.5} />}
      {!night && <Motes f={f} center={[0, 2.5, 3]} spread={[12, 4, 10]} color="#fff3c8" opacity={0.5} />}
      <Clouds f={f} y={22} n={8} />
    </ThreeCanvas>
    <Grade vignette={night ? 0.7 : 0.42} />
    {shot.over?.(f)}
    {captions && <Captions words={WORDS} emphasis={['THIS', 'TOWN', 'TIED', 'PULLS', 'SNEEZE', 'KNOT', 'TIGHTER', 'STOP', 'FREE', 'CHOICE', 'DOG', 'KID']} />}
    {audio && <Audio src={staticFile('audio/tied_mix.wav')} />}
  </AbsoluteFill>;
};
