import * as THREE from 'three';
import React from 'react';
import {AbsoluteFill, Audio, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import {FPS, V3, keys, keys3, ease, inv, clamp, lerp, spring01, shake, rng} from '../../lib/core';
import {Block, toon, TEX} from '../../lib/toon';
import {Character, Look, Pose} from '../../lib/Character';
import {LIGHTS, mixLights, Sky, Lighting, Ground, makeTerrain, House, Well, Tree, Clouds, LightSet, Lantern} from '../../lib/World';
import {Motes, Poof} from '../../lib/Creatures';
import {Dog} from '../../lib/Animals';
import {Flowers, Hearts, HeartBurst, Signpost, Bench} from '../../lib/Props';
import {YOU_LOOK, GOLDIE} from '../../lib/Cast';
import {Captions, Label, Stamp, Flash, Grade, FONT_CSS, Word} from '../../lib/Overlays';
import wordsData from './words.json';

const WORDS = (wordsData as any).words as Word[];
const L = LIGHTS;
const terrain = makeTerrain(11, 16);
const BX = 300, RX = 150; // town B and the road are separate places in the same world
const V = (k: number, male = true): Look => ({outfit: 'villager', shirt: ['#c9a36b', '#8fae6b', '#b8695a', '#9a7fb8', '#d6b45a', '#6aa6a0', '#c98a5a', '#7a9cc6'][k % 8], hair: male ? ['#5a3620', '#2a1a14', '#8a5a2e', '#3a2418'][k % 4] : ['#6a3a1a', '#c99a4a', '#2a1a14', '#8a5a2e'][k % 4], hairStyle: male ? undefined : 'long', hairLight: male ? undefined : ['#8a5a2e', '#e9c47a', '#4a3020', '#b07a44'][k % 4], lashes: !male, pants: k % 2 ? '#6b5a48' : '#4a5a7a', seed: 40 + k});
const HOUSES: {p: V3; r: number}[] = [{p: [-12, 0, -3], r: Math.PI / 2}, {p: [12, 0, -3], r: -Math.PI / 2}, {p: [-7, 0, -13], r: 0.3}, {p: [7, 0, -13], r: -0.3}, {p: [-11, 0, 9], r: Math.PI * 0.75}, {p: [11, 0, 9], r: -Math.PI * 0.75}];
const TREES: V3[] = (() => { const R = rng(41); const out: V3[] = []; for (let i = 0; i < 22; i++) { const a = (i / 22) * Math.PI * 2 + R() * 0.2, r = 20 + R() * 5; const x = Math.cos(a) * r, z = Math.sin(a) * r; if (z > 12 && Math.abs(x) < 8) continue; out.push([x, terrain.heightAt(Math.round(x), Math.round(z)), z]); } return out; })();
const BENCH_A: V3 = [-5.5, 0, 2.5], BENCH_B: V3 = [BX + 1.5, 0, 1.5], STALL: V3 = [6, 0, 3];

const Town: React.FC<{f: number; x?: number; roof?: string; decor?: boolean; gate?: number}> = ({f, x = 0, roof, decor = true, gate}) => <group position={[x, 0, 0]}>
  {!x && <Gate open={gate ?? 0} />}
  <Ground terrain={terrain} size={30} />
  {HOUSES.map((h, i) => <House key={i} position={h.p} rotation={h.r} roof={roof} />)}
  <Well position={[0, 0, -2]} />
  {TREES.map((p, i) => <Tree key={i} position={p} f={f} seed={i + (x ? 9 : 0)} s={0.95 + (i % 3) * 0.12} />)}
  <Bench position={x ? [1.5, 0, 1.5] : [-5.5, 0, 2.5]} rotation={x ? 0 : 0.5} />
  {!x && <Stall />}
  {decor && [[-3, 3.2, 0], [3, 3.2, 0]].map(([a, y], i) => <group key={i} position={[a, 0, -6]}>
    <Block size={[0.12, 3.4, 0.12]} position={[0, 1.7, 0]} material={toon('#ffffff', TEX.log())} ink={0.02} /></group>)}
  {decor && Array.from({length: 9}).map((_, i) => <Block key={'b' + i} size={[0.3, 0.3, 0.05]} position={[-2.6 + i * 0.65, 3.0 - Math.sin(i / 8 * Math.PI) * 0.35, -6]} rotation={[0, 0, 0.785]} material={toon(i % 2 ? '#ff5a7a' : '#ffd6e0')} ink={0.015} />)}
</group>;
const Stall: React.FC = () => <group position={STALL} rotation={[0, -0.6, 0]}>
  <Block size={[2.2, 0.9, 1.0]} position={[0, 0.45, 0]} material={toon('#ffffff', TEX.planks())} ink={0.03} />
  {[[-1, -0.45], [1, -0.45], [-1, 0.45], [1, 0.45]].map(([a, b], i) => <Block key={i} size={[0.12, 2.4, 0.12]} position={[a, 1.2, b]} material={toon('#ffffff', TEX.log())} ink={0.02} />)}
  {[0, 1, 2, 3, 4].map((k) => <Block key={k} size={[0.46, 0.1, 1.3]} position={[-0.92 + k * 0.46, 2.45, 0]} rotation={[0.12, 0, 0]} material={toon(k % 2 ? '#ffd6e0' : '#ff5a7a')} ink={0.02} />)}
  {[-0.7, -0.2, 0.3, 0.8].map((x, i) => <group key={i} position={[x, 0.85, 0.1]}><Flowers s={0.9} seed={i + 2} /></group>)}
</group>;
const Road: React.FC<{f: number}> = ({f}) => <group position={[RX, 0, 0]}>
  <Ground terrain={terrain} size={22} />
  {Array.from({length: 40}).map((_, i) => <Block key={i} size={[2.2, 0.06, 1.0]} position={[Math.sin(i * 0.25) * 1.5, 0.03, 10 - i]} material={toon('#c9a26a')} ink={0} shadow={false} />)}
  {Array.from({length: 18}).map((_, i) => { const side = i % 2 ? 1 : -1; return <Tree key={i} position={[side * (5 + (i % 3)), 0, 12 - i * 2.4]} f={f} seed={i + 30} s={0.9 + (i % 4) * 0.1} />; })}
  <Signpost position={[-1.6, 0, 4.2]} rotation={0.15} left="HOME" right="???" wobble={Math.sin(f / 6) * 0.05} />
</group>;

// poses
const holdL: Partial<Pose> = {armR: [-0.2, 0, 0.72], elbowR: -0.1};   // left partner reaches right
const holdR: Partial<Pose> = {armL: [-0.2, 0, -0.72], elbowL: -0.1};  // right partner reaches left
const Couple: React.FC<{p: V3; rot?: number; f: number; k: number; heart?: boolean; facing?: boolean}> = ({p, rot = 0, f, k, heart = true, facing = false}) => {
  const c = Math.cos(rot), s = Math.sin(rot); const g = 1.22, t = f / FPS + k * 1.7;
  const laugh = Math.max(0, Math.sin(t * 1.3)) ** 6;                // occasional shared laugh bounce
  const talkA = (Math.floor(t * 0.8) % 2 === 0), sway = Math.sin(t * 1.6) * 0.05;
  const fa = facing ? 0.22 : 0.1;
  return <>
    <Character look={V(k)} position={[p[0] - c * g / 2, 0, p[2] + s * g / 2]} rotation={rot + fa + sway} pose={{f: f + k * 7, ...holdL, expr: laugh > 0.3 ? 'grin' : 'happy', look: [0.7, 0], head: [Math.sin(t * 2.1) * 0.06, 0.25, Math.sin(t * 1.4) * 0.08], lift: laugh * 0.06, mouthOpen: talkA ? Math.max(0, Math.sin(t * 14)) * 0.6 : 0}} />
    <Character look={V(k + 3, false)} position={[p[0] + c * g / 2, 0, p[2] - s * g / 2]} rotation={rot - fa - sway} pose={{f: f + k * 7 + 11, ...holdR, expr: laugh > 0.3 ? 'grin' : 'happy', look: [-0.7, 0], head: [Math.sin(t * 1.8 + 1) * 0.06, -0.25, -0.1 + Math.sin(t * 1.2) * 0.06], lift: laugh * 0.05, mouthOpen: !talkA ? Math.max(0, Math.sin(t * 13)) * 0.6 : 0}} />
    {heart && <Hearts f={f + k * 13} at={[p[0], 2.0, p[2]]} n={2} spread={0.6} size={0.28} seed={k} rise={1.0} />}
  </>;
};
// a couple strolling hand in hand around an ellipse behind the well (clear of well, posts and houses)
const Stroll: React.FC<{f: number; k: number; ph: number; speed?: number; A?: Look; B?: Look; c?: [number, number, number, number]}> = ({f, k, ph, speed = 0.05, A, B, c: E = [0, -8.2, 6, 1.0]}) => {
  const a = ph + (f / FPS) * speed * Math.PI * 2, [cx, cz, rx, rz] = E;
  const x = cx + Math.cos(a) * rx, z = cz + Math.sin(a) * rz;
  const dx = -Math.sin(a) * rx, dz = Math.cos(a) * rz; const yaw = Math.atan2(dx, dz);
  const sx = Math.cos(yaw) * 0.5, sz = -Math.sin(yaw) * 0.5;          // side offset (local +x)
  const wk = {walk: f / 14 + k * 0.3, walkAmt: 1};
  return <>
    <Character look={A ?? V(k)} position={[x - sx, 0, z - sz]} rotation={yaw} pose={{f, ...wk, ...holdL, expr: 'happy', look: [0.6, 0], head: [0, 0.2, 0]}} />
    <Character look={B ?? V(k + 3, false)} position={[x + sx, 0, z + sz]} rotation={yaw} pose={{f, walk: f / 14 + k * 0.3 + 0.5, walkAmt: 1, ...holdR, expr: 'happy', look: [-0.6, 0], head: [0, -0.2, 0]}} />
  </>;
};
const CouplesA: React.FC<{f: number; cheer?: boolean}> = ({f, cheer}) => <>
  <Couple p={[-3.1, 0, 3.0]} rot={0.3} f={f} k={0} facing />
  <Couple p={[3.6, 0, 2.8]} rot={-0.3} f={f} k={1} facing />
  <Couple p={[-4.4, 0, -3.6]} rot={0.5} f={f} k={2} />
  <Couple p={[4.2, 0, -4.2]} rot={-0.4} f={f} k={3} />
  <Stroll f={f} k={4} ph={0.3} />
  <Stroll f={f} k={5} ph={0.3 + Math.PI} />
</>;


// ---------- new props for the long cut ----------
const Gate: React.FC<{open: number}> = ({open}) => { const wood = toon('#ffffff', TEX.log()), pl = toon('#ffffff', TEX.planks());
  return <group position={[0, 0, 12.5]}>
    {[-1.7, 1.7].map((x) => <Block key={x} size={[0.36, 3.6, 0.36]} position={[x, 1.8, 0]} material={wood} ink={0.03} />)}
    <Block size={[4.2, 0.4, 0.42]} position={[0, 3.5, 0]} material={wood} ink={0.03} />
    {[-1, 1].map((s) => <group key={s} position={[s * 1.52, 0, 0]} rotation={[0, s * -open * 1.7, 0]}>
      <Block size={[1.5, 2.6, 0.14]} position={[-s * 0.75, 1.35, 0]} material={pl} ink={0.025} /></group>)}
    {[-1, 1].map((s) => <group key={'f' + s}>{[0.55, 1.05].map((y) => <Block key={y} size={[6, 0.14, 0.12]} position={[s * 4.9, y, 0]} material={wood} ink={0.02} />)}
      {[0, 1, 2, 3].map((i) => <Block key={i} size={[0.16, 1.3, 0.16]} position={[s * (2.2 + i * 1.9), 0.65, 0]} material={wood} ink={0.02} />)}</group>)}
  </group>; };
const STRING_Y = 2.75;
const Festival: React.FC<{f: number; on?: boolean}> = ({f}) => { const wood = toon('#ffffff', TEX.planks()), cloth = toon('#f6e6e6');
  const seats = [-3.0, -2.2, -1.2, -0.4, 0.4, 1.2, 2.2, 3.0];
  return <group>
    <Block size={[7.4, 0.1, 1.0]} position={[0, 0.95, 1.65]} material={cloth} ink={0.02} />
    {[-3.4, 3.4].map((x) => <Block key={x} size={[0.14, 0.9, 0.8]} position={[x, 0.45, 1.65]} material={wood} ink={0.02} />)}
    {[-2.5, 0, 2.5].map((x) => <Bench key={x} position={[x, 0, 0.95]} />)}
    {seats.map((x, i) => <group key={i}>
      <Character look={V(i >> 1 << 1 === i ? i : i + 2, i % 2 === 1)} position={[x, -0.02, 1.0]} rotation={0} pose={{f: f + i * 9, legL: -1.45, legR: -1.45, kneeL: 1.45, kneeR: 1.45, expr: Math.sin(f / 20 + i) > 0.6 ? 'grin' : 'happy', look: [i % 2 ? -0.7 : 0.7, 0], head: [Math.sin(f / 17 + i) * 0.05, i % 2 ? -0.25 : 0.25, (i % 2 ? -1 : 1) * 0.1], armL: [-0.9, 0, 0.05], armR: [-0.9, 0, -0.05], elbowL: -0.6, elbowR: -0.6}} />
      <Block size={[0.3, 0.2, 0.3]} position={[x, 1.1, 1.9]} material={toon(['#e8556a', '#ffd35a', '#f08ac0'][i % 3])} ink={0.015} /></group>)}
    {[-4.2, 4.2].map((x) => <Lantern key={x} position={[x, 0, 1.6]} on={1} f={f} />)}
    {Array.from({length: 15}).map((_, i) => { const u = i / 14; return <Block key={'s' + i} size={[0.16, 0.16, 0.16]} position={[-4.2 + u * 8.4, STRING_Y - Math.sin(u * Math.PI) * 0.45, 1.6]} material={toon('#fff4c8', undefined, ['#ffb347', '#ff6a8a', '#ffe27a'][i % 3], 2.4)} ink={0.01} />; })}
  </group>; };
const T1: V3 = [5.2, 0, 5.4]; // table for one (you sit at T1, table in front)
const Table1: React.FC<{f: number; candle?: boolean; second?: boolean; vase?: boolean}> = ({f, candle = true, second = false, vase = true}) => { const wood = toon('#ffffff', TEX.planks());
  return <group>
    <Block size={[1.0, 0.08, 0.9]} position={[T1[0], 0.95, T1[2] + 0.72]} material={toon('#f6e6e6')} ink={0.02} />
    <Block size={[0.14, 0.92, 0.14]} position={[T1[0], 0.46, T1[2] + 0.72]} material={wood} ink={0.02} />
    <Block size={[0.6, 0.5, 0.6]} position={[T1[0], 0.27, T1[2] - 0.05]} material={wood} ink={0.02} />
    {second && <Block size={[0.6, 0.5, 0.6]} position={[T1[0] + 0.95, 0.27, T1[2] + 0.72]} material={wood} ink={0.02} />}
    {candle && <><Block size={[0.08, 0.22, 0.08]} position={[T1[0] - 0.3, 1.1, T1[2] + 0.85]} material={toon('#fff4e0')} ink={0.01} />
      <Block size={[0.06, 0.09, 0.06]} position={[T1[0] - 0.3, 1.26, T1[2] + 0.85]} material={toon('#ffd27a', undefined, '#ffb347', 3 + Math.sin(f / 3) * 0.6)} ink={0} />
      <pointLight position={[T1[0] - 0.3, 1.4, T1[2] + 0.9]} color="#ffb052" intensity={3} distance={4} decay={1.5} /></>}
    {vase && <group position={[T1[0] + 0.25, 1.0, T1[2] + 0.8]}><Flowers seed={3} s={0.8} /></group>}
  </group>; };
const Rain: React.FC<{f: number; at: V3; r?: number; n?: number; o?: number}> = ({f, at, r = 9, n = 700, o = 0.55}) => {
  const geo = React.useMemo(() => new THREE.BufferGeometry(), []); const mat = React.useMemo(() => new THREE.LineBasicMaterial({color: '#bcd0f0', transparent: true, opacity: o}), [o]);
  const R = rng(77); const pos = new Float32Array(n * 6);
  for (let i = 0; i < n; i++) { const x = (R() - 0.5) * 2 * r, z = (R() - 0.5) * 2 * r, ph = R(); const y = ((ph * 8 - f * 0.55) % 8 + 8) % 8;
    pos.set([at[0] + x, y, at[2] + z, at[0] + x + 0.03, y + 0.45, at[2] + z], i * 6); }
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3)); return <lineSegments geometry={geo} material={mat} />; };
const Bag: React.FC = () => <group><Block size={[0.36, 0.34, 0.22]} position={[0, -0.12, 0]} material={toon('#8a5a32')} ink={0.02} /><Block size={[0.06, 0.22, 0.06]} position={[0, 0.12, 0]} material={toon('#5a3a20')} ink={0.01} /></group>;
const Bread: React.FC = () => <Block size={[0.5, 0.18, 0.2]} position={[0, 0, 0.05]} rotation={[0, 0, 0.2]} material={toon('#d49a52')} ink={0.02} />;
const SIT: Partial<Pose> = {legL: -1.45, legR: -1.45, kneeL: 1.45, kneeR: 1.45};
const STORM = mixLights(L.night, L.day, 0.35);
const NIGHT = mixLights(L.night, L.dusk, 0.15);
const GOLD = mixLights(L.day, L.sunrise, 0.6);
type Cam = {pos: V3; look: V3; fov?: number; roll?: number};
const CamRig: React.FC<{cam: Cam; f: number}> = ({cam, f}) => { const {camera} = useThree(); const c = camera as THREE.PerspectiveCamera; const t = f / FPS;
  c.position.set(cam.pos[0] + Math.sin(t * 0.8) * 0.04, cam.pos[1] + Math.sin(t * 1.1) * 0.03, cam.pos[2]); c.up.set(0, 1, 0); c.lookAt(...cam.look); c.rotateZ(cam.roll ?? 0); c.fov = cam.fov ?? 40; c.near = 0.1; c.far = 500; c.updateProjectionMatrix(); return null; };
type View = {L: (f: number) => LightSet; cam: (f: number) => Cam; target?: V3; extent?: number; scene: (f: number) => React.ReactNode};
type Shot = View & {a: number; b: number; over?: (f: number) => React.ReactNode; split?: [View, View]};
const DAY = mixLights(L.day, L.sunrise, 0.3);
const YOU_P: V3 = [0.4, 0, 4.4];
const BB = BENCH_B, BA = BENCH_A;
const lin = (f: number, a: number, b: number, p: V3, q: V3): V3 => { const k = clamp((f - a) / (b - a)); return [lerp(p[0], q[0], k), lerp(p[1], q[1], k), lerp(p[2], q[2], k)]; };
const benchSit = (bx: V3, rot = 0.5) => ({pos: [bx[0], -0.02, bx[2] + 0.05] as V3, rot});
const ST = (f: number) => <><Stroll f={f} k={4} ph={0.3} /><Stroll f={f} k={5} ph={0.3 + Math.PI} /></>;

const SHOTS: Shot[] = [
  // ---------------- ACT 1: hook (0-269) ----------------
  {a: 0, b: 148, L: () => DAY, target: [0, 0, 0], extent: 12,
    cam: (f) => ({pos: keys3(f, [[0, [0.6, 2.2, 11.4]], [40, [0.7, 2.25, 11.7]], [92, [2.2, 5.6, 15.0]], [101, [2.1, 5.5, 14.8]], [148, [0.6, 1.8, 9.0]]], ease.inOut), look: keys3(f, [[0, [0.1, 1.25, 2.2]], [40, [0.1, 1.25, 2.2]], [92, [0, 0.6, -1.5]], [101, [0, 0.6, -1.5]], [148, [0.4, 1.3, 4.4]]], ease.inOut), fov: keys(f, [[0, 44], [92, 48], [148, 40]])}),
    scene: (f) => <><Town f={f} /><CouplesA f={f} />
      <Character look={YOU_LOOK} position={YOU_P} rotation={0} pose={{f, blink: f < 45 ? -1 : 0, expr: f < 101 ? 'grin' : f < 120 ? 'deadpan' : 'sad', look: f < 60 ? [-0.6, 0] : f < 101 ? [0.6, 0] : [0, -0.3], head: f > 116 ? [0.18, 0, 0] : [0, 0, 0]}} /></>,
    over: (f) => <><Label text="YOU" x={560} y={330} from={0} to={60} arrow="down" /><Stamp text="0 GIRLFRIENDS" x={540} y={330} from={116} to={146} rot={-5} size={72} bg="#ffd6e0" /></>},
  {a: 148, b: 193, L: () => DAY, target: BA, extent: 7,
    cam: (f) => ({pos: keys3(f, [[148, [BA[0] + 2.6, 1.9, BA[2] + 7.8]], [193, [BA[0] + 2.2, 1.8, BA[2] + 7.0]]]), look: [BA[0], 0.95, BA[2]], fov: 40}),
    scene: (f) => <><Town f={f} />
      <Character look={V(5)} position={[BA[0] - 0.45, -0.02, BA[2] + 0.05]} rotation={0.5} pose={{f, ...SIT, expr: 'happy', look: [0.7, 0], head: [0, 0.3, 0]}} />
      <Character look={V(6, false)} position={[BA[0] + 0.5, -0.02, BA[2] - 0.22]} rotation={0.5} pose={{f, ...SIT, expr: 'happy', look: [-0.7, 0], head: [0, -0.3, 0.12]}} />
      <Hearts f={f} at={[BA[0], 1.8, BA[2]]} n={3} /></>},
  {a: 193, b: 224, L: () => DAY, target: [0, 0, -2], extent: 7,
    cam: (f) => ({pos: keys3(f, [[193, [0.5, 1.9, 5.4]], [224, [0.4, 1.85, 4.8]]]), look: [0, 1.15, -0.8], fov: 42}),
    scene: (f) => <><Town f={f} /><Couple p={[0, 0, -0.4]} rot={0} f={f} k={6} facing /></>},
  {a: 224, b: 269, L: () => DAY, target: [-3, 0, 5], extent: 6,
    cam: (f) => ({pos: keys3(f, [[224, [-3, 1.5, 10.6]], [269, [-3, 1.4, 9.9]]]), look: [-3, 0.6, 5], fov: 40}),
    scene: (f) => <><Town f={f} /><Dog position={[-3.72, 0, 5]} rotation={0.55} f={f} /><Dog position={[-2.28, 0, 5]} rotation={-0.55} f={f} color="#f2f0ea" />
      <Hearts f={f} at={[-3, 1.1, 5]} n={3} size={0.25} seed={9} /></>},
  // ---------------- ACT 2: attempts (269-574) ----------------
  {a: 269, b: 309, L: () => DAY, target: YOU_P, extent: 6,
    cam: (f) => ({pos: keys3(f, [[269, [0.4, 1.8, 10.2]], [309, [0.4, 1.7, 8.6]]], ease.out), look: [0.4, 1.25, 4.4], fov: 40}),
    scene: (f) => <><Town f={f} />{ST(f)}
      <Character look={YOU_LOOK} position={YOU_P} rotation={0} pose={{f, expr: f < 283 ? 'neutral' : 'smug', look: [0, 0], armR: f < 290 ? [-2.2, 0, -0.4] : undefined, elbowR: f < 290 ? -1.6 : undefined, lift: spring01(f, 283, 10, 260) * 0.05}} /></>,
    over: () => <Stamp text="OPERATION: GIRLFRIEND" x={540} y={420} from={280} to={307} rot={-4} size={60} />},
  {a: 309, b: 389, L: () => DAY, target: [-1, 0, 7], extent: 6,
    cam: (f) => ({pos: keys3(f, [[309, [-0.9, 2.0, 12.1]], [389, [-1.0, 1.95, 11.8]]]), look: [-1.3, 1.15, 7], fov: 54}),
    scene: (f) => { const yx = keys(f, [[309, 1.9], [340, -0.1]]); const bf = f >= 352;
      return <><Town f={f} />
        <Character look={YOU_LOOK} position={[yx, 0, 7.2]} rotation={f < 340 ? -Math.PI / 2 : -1.0} pose={{f, walk: f / 13, walkAmt: f < 340 ? 1 : 0, expr: f < 354 ? 'grin' : 'deadpan', look: [-0.5, 0], lift: f > 354 ? 0 : 0}} />
        <Character look={V(1, false)} position={[-1.35, 0, 7.0]} rotation={f < 354 ? 0.9 : -0.3} pose={{f, expr: f < 354 ? 'surprised' : 'happy', look: f < 354 ? [0.6, 0] : [-0.8, 0], ...(bf ? holdR : {})}} />
        {bf && <Character look={V(2)} position={[-2.55, 0, 6.9]} rotation={0.5} pose={{f, expr: 'smug', look: [0.6, 0], ...holdL, lift: (1 - spring01(f, 352, 10, 260)) * 0.5}} />}
        <Poof f={f} f0={350} origin={[-2.45, 1.0, 6.9]} color="#ffd6e0" color2="#ffffff" /></>; },
    over: () => <Stamp text="TAKEN" x={540} y={430} from={354} to={386} rot={-8} size={110} bg="#ffb3b3" />},
  {a: 389, b: 465, L: () => DAY, target: [0.8, 0, -1], extent: 6,
    cam: (f) => ({pos: keys3(f, [[389, [1.8, 1.9, 5.6]], [465, [1.6, 1.85, 5.0]]]), look: [0.8, 1.2, -0.8], fov: 44}),
    scene: (f) => { const yx = keys(f, [[389, 3.6], [418, 2.2]]); const up = keys(f, [[426, -1.7], [436, 0.3]], ease.out);
      return <><Town f={f} />
        <Character look={YOU_LOOK} position={[yx, 0, 0.4]} rotation={f < 418 ? -Math.PI / 2 : -0.9} pose={{f, walk: f / 13, walkAmt: f < 418 ? 1 : 0, expr: f < 430 ? 'grin' : 'deadpan', look: [-0.5, 0]}} />
        <Character look={V(3, false)} position={[1.0, 0, -0.25]} rotation={f < 430 ? 0.8 : -0.6} pose={{f, expr: 'happy', look: f < 430 ? [0.6, 0] : [-0.6, 0.3]}} />
        {f > 424 && <Character look={V(4)} position={[0, up, -2]} rotation={0.4} pose={{f, expr: 'grin', look: [0.5, 0], armR: [-2.6, 0, -0.5], elbowR: -0.3}} />}
        <Poof f={f} f0={430} origin={[0, 1.4, -2]} color="#9ed0ff" color2="#ffffff" /></>; },
    over: () => <Stamp text="TAKEN" x={540} y={430} from={430} to={462} rot={6} size={110} bg="#ffb3b3" />},
  {a: 465, b: 574, L: () => DAY, target: STALL, extent: 7,
    cam: (f) => ({pos: keys3(f, [[465, [4.6, 1.95, 11.2]], [529, [4.3, 1.9, 10.4]], [574, [4.4, 1.95, 10.8]]]), look: [3.9, 1.2, 4.6], fov: 44}),
    scene: (f) => { const laugh = f > 529 ? Math.abs(Math.sin((f - 529) / 3.2)) : 0; const leave = keys(f, [[552, 0], [574, 1]]);
      return <><Town f={f} />
        <Character look={{...V(5, false), hair: '#c0392b', hairLight: '#e8705a', shirt: '#f4ead6'}} position={[4.5, 0, 4.4]} rotation={-0.9} pose={{f, expr: f < 529 ? 'surprised' : 'grin', look: [0, 0], lift: laugh * 0.08, head: [f > 529 ? -0.25 : 0, 0, 0], mouthOpen: laugh, armR: [-1.0, 0, -0.1], holding: <Bread />, armL: f > 529 ? [-1.6, 0, 0.3] : undefined, elbowL: f > 529 ? -1.2 : undefined}} />
        <Character look={YOU_LOOK} position={[3.3 - leave * 1.6, 0, 5.2 + leave * 0.6]} rotation={leave > 0 ? -Math.PI / 2 : 0.95} pose={{f, walk: f / 15, walkAmt: leave > 0 ? 1 : 0, expr: f < 520 ? 'grin' : f < 545 ? 'deadpan' : 'sad', droop: keys(f, [[540, 0], [560, 1]])}} /></>; },
    over: () => <Label text="HA HA HA" x={760} y={470} from={531} to={566} arrow="none" size={70} rot={8} />},
  // ---------------- festival (574-768) ----------------
  {a: 574, b: 676, L: () => NIGHT, target: [0, 0, 2], extent: 10,
    cam: (f) => ({pos: keys3(f, [[574, [1.5, 4.5, 12.5]], [676, [0.8, 3.0, 9.6]]], ease.inOut), look: [0.5, 1.2, 2.2], fov: 44}),
    scene: (f) => <><Town f={f} /><Festival f={f} /><Table1 f={f} /><Hearts f={f} at={[0, 2.0, 1.3]} n={6} spread={6} seed={11} />
      <Character look={YOU_LOOK} position={[T1[0], -0.06, T1[2] - 0.05]} rotation={0} pose={{f, ...SIT, expr: 'neutral', look: [-0.7, 0]}} /></>,
    over: () => <Stamp text="COUPLES FESTIVAL" x={540} y={420} from={592} to={672} rot={-4} size={74} bg="#ffd6e0" />},
  {a: 676, b: 768, L: () => NIGHT, target: T1, extent: 6,
    cam: (f) => ({pos: keys3(f, [[676, [T1[0] + 0.6, 2.2, T1[2] + 6.6]], [768, [T1[0] + 0.4, 2.0, T1[2] + 5.0]]]), look: [T1[0], 1.15, T1[2] + 0.3], fov: 40}),
    scene: (f) => <><Town f={f} /><Festival f={f} /><Table1 f={f} />
      <Character look={YOU_LOOK} position={[T1[0], -0.06, T1[2] - 0.05]} rotation={0} pose={{f, ...SIT, expr: f < 720 ? 'neutral' : 'sad', look: f < 720 ? [-0.8, 0] : [0, -0.5], armL: [-0.9, 0, 0.1], armR: [-0.9, 0, -0.1], elbowL: -0.5, elbowR: -0.5, droop: keys(f, [[730, 0], [760, 0.6]])}} /></>,
    over: () => <Label text="table for 1" x={540} y={440} from={724} to={764} arrow="none" size={72} rot={-5} />},
  // ---------------- low point (768-952) ----------------
  {a: 768, b: 870, L: () => mixLights(L.night, L.night, 0), target: BA, extent: 7,
    cam: (f) => ({pos: keys3(f, [[768, [BA[0] + 3.4, 2.3, BA[2] + 9.0]], [870, [BA[0] + 2.0, 1.8, BA[2] + 6.0]]]), look: [BA[0], 1.0, BA[2]], fov: 42}),
    scene: (f) => <><Town f={f} /><Lantern position={[BA[0] + 1.8, 0, BA[2] - 0.6]} on={0.7} f={f} />
      <Character look={YOU_LOOK} position={[BA[0], -0.02, BA[2] + 0.05]} rotation={0.5} pose={{f, ...SIT, expr: 'sad', look: [0, -0.5], head: [0.25, 0, 0], droop: 1, armL: [-0.7, 0, 0.1], armR: [-0.7, 0, -0.1], elbowL: -0.9, elbowR: -0.9}} /></>},
  {a: 870, b: 952, L: () => L.night, target: BA, extent: 5,
    cam: (f) => ({pos: keys3(f, [[870, [BA[0] + 1.8, 1.55, BA[2] + 4.6]], [952, [BA[0] + 1.5, 1.5, BA[2] + 3.9]]]), look: [BA[0], 1.2, BA[2]], fov: 38}),
    scene: (f) => <><Town f={f} /><Lantern position={[BA[0] + 1.8, 0, BA[2] - 0.6]} on={0.7} f={f} />
      <Character look={YOU_LOOK} position={[BA[0], -0.02, BA[2] + 0.05]} rotation={0.5} pose={{f, ...SIT, expr: 'sad', look: f < 905 ? [0, -0.5] : [0.3, 0.6], head: [f < 905 ? 0.25 : -0.2, 0, 0], droop: 1, armL: [-0.7, 0, 0.1], armR: [-0.7, 0, -0.1], elbowL: -0.9, elbowR: -0.9}} /></>},
  // ---------------- ACT 3: her (952-1375) ----------------
  {a: 952, b: 1028, L: () => DAY, target: [BX, 0, 0], extent: 16,
    cam: (f) => ({pos: [BX + keys(f, [[952, -5], [1028, 4]]), 14, 15], look: [BX, 0, -1], fov: 48}),
    scene: (f) => <><Town f={f} x={BX} roof="#5a8ad8" /><group position={[BX, 0, 0]}><CouplesA f={f} /></group></>,
    over: (f) => <div style={{position: 'absolute', inset: 0, background: `rgba(8,6,16,${f < 975 ? 0.9 * clamp((980 - f) / 12) : 0})`, display: f < 980 ? 'flex' : 'none', alignItems: 'center', justifyContent: 'center'}}>
      <div style={{fontFamily: 'Lilita', fontSize: 96, color: '#ffd6e0', WebkitTextStroke: '14px #0d0810', paintOrder: 'stroke fill', transform: `scale(${0.8 + 0.2 * spring01(f, 952)})`}}>MEANWHILE...</div></div>},
  {a: 1028, b: 1076, L: () => DAY, target: [BX, 0, 0], extent: 10,
    cam: (f) => ({pos: keys3(f, [[1028, [BX - 1.0, 3.6, 11.6]], [1076, [BX - 0.8, 3.4, 10.8]]]), look: [BX, 0.9, -1.2], fov: 46}),
    scene: (f) => <><Town f={f} x={BX} roof="#5a8ad8" /><group position={[BX, 0, 0]}><CouplesA f={f} /></group></>,
    over: () => <Label text="(different town)" x={540} y={420} from={1030} to={1074} arrow="none" size={56} rot={-4} color="#cfe0ff" />},
  {a: 1076, b: 1112, L: () => DAY, target: BB, extent: 6,
    cam: (f) => ({pos: keys3(f, [[1076, [BB[0] + 0.3, 1.7, BB[2] + 6.4]], [1112, [BB[0] + 0.25, 1.6, BB[2] + 5.4]]]), look: [BB[0], 1.05, BB[2]], fov: 40}),
    scene: (f) => <><Town f={f} x={BX} roof="#5a8ad8" />
      <Character look={GOLDIE} position={[BB[0], -0.02, BB[2] + 0.05]} rotation={0} pose={{f, ...SIT, expr: 'sleepy', look: [0.5, -0.2], head: [0.1, 0.2, 0]}} /></>,
    over: () => <Label text="HER" x={540} y={360} from={1086} to={1110} arrow="down" />},
  {a: 1112, b: 1198, L: () => DAY, target: [BX, 0, 6], extent: 8,
    cam: (f) => ({pos: [BX, 2.2, 13.2], look: [BX, 1.1, 6.6], fov: 50}),
    scene: (f) => { const boys = [-2.0, 0, 2.0]; const at = [1146, 1158, 1171];
      const gx = keys(f, [[1112, -3.4], [1140, -2.0], [1150, -2.0], [1153, 0], [1162, 0], [1165, 2.0]]);
      return <><Town f={f} x={BX} roof="#5a8ad8" />
        {boys.map((x, i) => <React.Fragment key={i}>
          <Character look={V(i * 2)} position={[BX + x, 0, 6.0]} rotation={f < at[i] ? 0.2 : 0.6} pose={{f: f + i * 5, expr: f < at[i] ? 'neutral' : 'grin', look: f < at[i] ? [0, 0] : [0.7, 0], ...(f >= at[i] ? holdL : {})}} />
          {f >= at[i] - 2 && <Character look={V(i * 2 + 1, false)} position={[BX + x + 0.95, 0, 5.8]} rotation={-0.5} pose={{f, expr: 'smug', look: [-0.7, 0], ...holdR, lift: (1 - spring01(f, at[i], 10, 260)) * 0.5}} />}
          <Poof f={f} f0={at[i] - 2} origin={[BX + x + 0.95, 1, 5.8]} color="#ffd6e0" color2="#fff" seed={i + 3} /></React.Fragment>)}
        <Character look={GOLDIE} position={[BX + gx, 0, 7.4]} rotation={f < 1140 ? Math.PI / 2 : Math.PI} pose={{f, walk: f / 12, walkAmt: (f < 1140 || (f > 1150 && f < 1153) || (f > 1162 && f < 1165)) ? 1 : 0, expr: f < 1146 ? 'grin' : f < 1171 ? 'surprised' : 'sad', look: [0, 0]}} /></>; },
    over: () => <><Stamp text="TAKEN" x={300} y={480} from={1146} to={1196} rot={-8} size={80} bg="#ffb3b3" /><Stamp text="TAKEN" x={560} y={400} from={1158} to={1196} rot={5} size={80} bg="#ffb3b3" /><Stamp text="TAKEN" x={800} y={500} from={1171} to={1196} rot={-3} size={80} bg="#ffb3b3" /></>},
  {a: 1198, b: 1288, L: () => L.night, target: BB, extent: 7,
    cam: (f) => ({pos: keys3(f, [[1198, [BB[0] - 2.4, 2.3, BB[2] + 8.6]], [1288, [BB[0] - 1.3, 1.8, BB[2] + 5.8]]]), look: [BB[0], 1.0, BB[2]], fov: 42}),
    scene: (f) => <><Town f={f} x={BX} roof="#5a8ad8" /><Lantern position={[BB[0] - 1.8, 0, BB[2] - 0.6]} on={0.7} f={f} />
      <Character look={GOLDIE} position={[BB[0], -0.02, BB[2] + 0.05]} rotation={-0.3} pose={{f, ...SIT, expr: 'sad', look: [0, -0.5], head: [0.25, 0, 0], armR: [-1.1, 0, -0.1], elbowR: -0.5, holding: <Flowers seed={7} s={0.85} />}} /></>},
  // split: same thing, same night
  {a: 1288, b: 1375, L: () => L.night, cam: () => ({pos: [0, 0, 0], look: [0, 0, -1]}), scene: () => null,
    split: [
      {L: () => L.night, target: BA, extent: 5, cam: (f) => ({pos: keys3(f, [[1288, [BA[0] + 1.9, 1.5, BA[2] + 3.9]], [1375, [BA[0] + 1.7, 1.45, BA[2] + 3.4]]]), look: [BA[0], 1.05, BA[2]], fov: 40}),
        scene: (f) => <><Town f={f} /><Lantern position={[BA[0] + 1.8, 0, BA[2] - 0.6]} on={0.7} f={f} />
          <Character look={YOU_LOOK} position={[BA[0], -0.02, BA[2] + 0.05]} rotation={0.5} pose={{f, ...SIT, expr: 'sad', look: f < 1335 ? [0, -0.5] : [0.3, 0.7], head: [f < 1335 ? 0.25 : -0.25, 0, 0], droop: 1, armL: [-0.7, 0, 0.1], armR: [-0.7, 0, -0.1], elbowL: -0.9, elbowR: -0.9}} /></>},
      {L: () => L.night, target: BB, extent: 5, cam: (f) => ({pos: keys3(f, [[1288, [BB[0] - 1.9, 1.5, BB[2] + 3.9]], [1375, [BB[0] - 1.7, 1.45, BB[2] + 3.4]]]), look: [BB[0], 1.05, BB[2]], fov: 40}),
        scene: (f) => <><Town f={f} x={BX} roof="#5a8ad8" /><Lantern position={[BB[0] - 1.8, 0, BB[2] - 0.6]} on={0.7} f={f} />
          <Character look={GOLDIE} position={[BB[0], -0.02, BB[2] + 0.05]} rotation={-0.3} pose={{f, ...SIT, expr: 'sad', look: f < 1335 ? [0, -0.5] : [-0.3, 0.7], head: [f < 1335 ? 0.25 : -0.25, 0, 0], armR: [-1.1, 0, -0.1], elbowR: -0.5, holding: <Flowers seed={7} s={0.85} />}} /></>},
    ]},
  // ---------------- ACT 4: journey (1375-1689) ----------------
  {a: 1375, b: 1469, L: () => mixLights(L.sunrise, L.dawn, 0.3), target: [0, 0, 9], extent: 10,
    cam: (f) => ({pos: keys3(f, [[1375, [0.9, 1.9, 2.4]], [1469, [0.6, 2.1, 3.4]]]), look: [0.3, 1.5, 11], fov: 44}),
    scene: (f) => { const z = keys(f, [[1380, 5.0], [1440, 11.6], [1452, 11.6], [1469, 13.4]]); const back = f > 1440 && f < 1452;
      return <><Town f={f} gate={keys(f, [[1395, 0], [1420, 1]])} />
        <Character look={YOU_LOOK} position={[0.3, 0, z]} rotation={back ? Math.PI * 0.85 : 0} pose={{f, walk: f / 14, walkAmt: back ? 0 : 1, expr: back ? 'sad' : 'neutral', armR: [-0.3, 0, -0.1], holding: <Bag />, armL: [-0.9, 0, 0.1], holdingL: <Flowers seed={3} s={0.8} />}} /></>; },
    over: () => <Stamp text="GOODBYE, TOWN" x={540} y={430} from={1440} to={1466} rot={-4} size={64} />},
  {a: 1469, b: 1553, L: () => mixLights(L.day, L.sunrise, 0.4), target: [RX, 0, 4], extent: 8,
    cam: (f) => ({pos: keys3(f, [[1469, [RX - 0.7, 2.3, 12.4]], [1553, [RX - 0.8, 2.2, 11.6]]]), look: [RX - 0.8, 1.4, 4.2], fov: 56}),
    scene: (f) => { const turn = keys(f, [[1505, 0], [1520, 1]]); return <><Road f={f} />
      <Character look={YOU_LOOK} position={[RX + lerp(0.8, 1.6, turn), 0, keys(f, [[1469, 7.6], [1500, 5.2], [1553, 3.4]])]} rotation={Math.PI + lerp(0, -0.6, turn)} pose={{f, walk: f / 14, walkAmt: 1, expr: 'neutral', armR: [-0.3, 0, -0.1], holding: <Bag />}} /></>; },
    over: () => <Stamp text="WRONG WAY" x={540} y={460} from={1517} to={1550} rot={6} size={70} bg="#ffd6d0" />},
  {a: 1553, b: 1620, L: () => STORM, target: [RX, 0, -6], extent: 12,
    cam: (f) => { const z = keys(f, [[1553, 0], [1620, -12]]); return {pos: [RX + 4.2, 1.8, z + 2.0], look: [RX + 0.3, 1.0, z], fov: 44}; },
    scene: (f) => { const z = keys(f, [[1553, 0], [1620, -12]]); return <><Road f={f} /><Rain f={f} at={[RX, 0, z]} />
      <Character look={YOU_LOOK} position={[RX + Math.sin(z * 0.25) * 0.6, 0, z]} rotation={Math.PI} pose={{f, walk: f / 16, walkAmt: 1, expr: 'sad', droop: 1, head: [0.2, 0, 0], armR: [-0.3, 0, -0.1], holding: <Bag />, armL: [-0.9, 0, 0.1], holdingL: <Flowers seed={3} s={0.8} />}} /></>; },
    over: () => <Stamp text="+5 HOURS" x={540} y={460} from={1572} to={1617} rot={-5} size={70} />},
  {a: 1620, b: 1689, L: (f) => mixLights(STORM, L.dusk, inv(1620, 1680, f)), target: [BX, 0, 6], extent: 14,
    cam: (f) => ({pos: keys3(f, [[1620, [BX + 1.4, 2.4, 21.5]], [1689, [BX + 1.6, 3.6, 22.5]]], ease.inOut), look: [BX, 1.2, 6], fov: 46}),
    scene: (f) => <><Town f={f} x={BX} roof="#5a8ad8" />{f < 1650 && <Rain f={f} at={[BX, 0, 14]} o={0.55 * (1 - inv(1630, 1650, f))} />}
      <Character look={YOU_LOOK} position={[BX + 0.4, 0, keys(f, [[1620, 16.2], [1689, 13.6]])]} rotation={Math.PI} pose={{f, walk: f / 15, walkAmt: 1, expr: 'neutral', droop: keys(f, [[1650, 1], [1680, 0]]), armR: [-0.3, 0, -0.1], holding: <Bag />, armL: [-0.9, 0, 0.1], holdingL: <Flowers seed={3} s={0.8} />}} /></>},
  // ---------------- ACT 5: meeting (1689-1982) ----------------
  {a: 1689, b: 1788, L: () => GOLD, target: BB, extent: 9,
    cam: (f) => f < 1732 ? {pos: [BB[0] - 3.4, 1.7, BB[2] + 7.8], look: [BB[0] - 0.4, 1.0, BB[2]], fov: 44}
      : {pos: keys3(f, [[1732, [BB[0] + 0.4, 1.6, BB[2] + 5.8]], [1788, [BB[0] + 0.3, 1.55, BB[2] + 4.8]]]), look: [BB[0], 1.05, BB[2]], fov: 40},
    scene: (f) => <><Town f={f} x={BX} roof="#5a8ad8" /><group position={[BX, 0, 0]}><Couple p={[-4.4, 0, -3.6]} rot={0.5} f={f} k={2} /><Couple p={[4.2, 0, -4.2]} rot={-0.4} f={f} k={3} /></group>
      <Character look={GOLDIE} position={[BB[0], -0.02, BB[2] + 0.05]} rotation={0} pose={{f, ...SIT, expr: 'neutral', look: [0, -0.4], armR: [-1.2, 0, -0.1], elbowR: -0.5, holding: <Flowers seed={7} />}} />
      {f < 1732 && <Character look={YOU_LOOK} position={[BB[0] - 3.2, 0, BB[2] + 3.2]} rotation={2.5} pose={{f, expr: 'wonder', look: [0.6, 0], armL: [-0.9, 0, 0.1], holdingL: <Flowers seed={3} s={0.8} />, armR: [-0.3, 0, -0.1], holding: <Bag />}} />}</>},
  {a: 1788, b: 1837, L: () => GOLD, target: BB, extent: 6,
    cam: (f) => ({pos: keys3(f, [[1788, [BB[0] + 0.25, 1.45, BB[2] + 4.2]], [1837, [BB[0] + 0.2, 1.4, BB[2] + 3.7]]]), look: [BB[0], 1.15, BB[2]], fov: 38}),
    scene: (f) => <><Town f={f} x={BX} roof="#5a8ad8" />
      <Character look={GOLDIE} position={[BB[0], -0.02, BB[2] + 0.05]} rotation={0} pose={{f, ...SIT, expr: 'deadpan', look: [0, -0.4], armR: [-1.3, 0, -0.1], elbowR: -0.6, holding: <Flowers seed={7} />}} /></>,
    over: () => <Label text="for me." x={300} y={470} from={1795} to={1835} arrow="none" size={70} rot={-6} />},
  {a: 1837, b: 1928, L: () => GOLD, target: BB, extent: 6,
    cam: (f) => ({pos: keys3(f, [[1837, [BB[0], 1.7, BB[2] + 7.4]], [1928, [BB[0], 1.65, BB[2] + 6.6]]]), look: [BB[0], 1.15, BB[2] + 1.2], fov: 40}),
    scene: (f) => <><Town f={f} x={BX} roof="#5a8ad8" />
      <Character look={YOU_LOOK} position={[BB[0] - 0.75, 0, BB[2] + 1.3]} rotation={0.7} pose={{f, expr: f < 1881 ? 'wonder' : 'neutral', look: f < 1881 ? [0.2, -0.8] : [0.8, 0], head: [f < 1881 ? 0.3 : 0, 0, 0], armR: [-1.1, 0, -0.1], holding: <Flowers seed={3} />}} />
      <Character look={GOLDIE} position={[BB[0] + 0.75, 0, BB[2] + 1.3]} rotation={-0.7} pose={{f, expr: f < 1881 ? 'neutral' : 'wonder', look: f < 1881 ? [-0.8, 0] : [-0.2, -0.8], head: [f > 1881 ? 0.3 : 0, 0, 0], armL: [-1.1, 0, 0.1], holdingL: <Flowers seed={7} />}} /></>},
  {a: 1928, b: 1982, L: () => GOLD, target: BB, extent: 6,
    cam: (f) => ({pos: keys3(f, [[1928, [BB[0], 1.7, BB[2] + 6.4]], [1982, [BB[0], 1.8, BB[2] + 7.4]]]), look: [BB[0], 1.2, BB[2] + 1.2], fov: 40}),
    scene: (f) => { const ext = keys(f, [[1928, 0], [1938, 1], [1948, 1], [1960, 0.55]], ease.inOut); const sw = f >= 1940;
      return <><Town f={f} x={BX} roof="#5a8ad8" />
        <Character look={YOU_LOOK} position={[BB[0] - 0.75, 0, BB[2] + 1.3]} rotation={0.7} pose={{f, expr: f < 1942 ? 'surprised' : 'grin', look: [0.8, 0], armR: [-0.5 - ext * 0.9, 0, -0.05 - ext * 0.25], elbowR: -0.2, holding: <Flowers seed={sw ? 7 : 3} />}} />
        <Character look={GOLDIE} position={[BB[0] + 0.75, 0, BB[2] + 1.3]} rotation={-0.7} pose={{f, expr: f < 1942 ? 'surprised' : 'grin', look: [-0.8, 0], armL: [-0.5 - ext * 0.9, 0, 0.05 + ext * 0.25], elbowL: -0.2, holdingL: <Flowers seed={sw ? 3 : 7} />}} />
        <HeartBurst f={f} f0={1940} at={[BB[0], 1.7, BB[2] + 1.6]} n={16} /></>; }},
  // ---------------- ACT 6: the week & goodbye (1982-2302) ----------------
  {a: 1982, b: 2023, L: () => DAY, target: [BX, 0, -2], extent: 9,
    cam: (f) => { const x = BX + keys(f, [[1982, -3.0], [2023, -0.6]]); return {pos: [x + 3.2, 2.1, 9.6], look: [x, 1.1, 3.2], fov: 46}; },
    scene: (f) => { const x = BX + keys(f, [[1982, -3.0], [2023, -0.6]]); const wk = {walk: f / 14, walkAmt: 1};
      return <><Town f={f} x={BX} roof="#5a8ad8" />
        <Character look={YOU_LOOK} position={[x, 0, 3.7]} rotation={Math.PI / 2} pose={{f, ...wk, ...holdL, expr: 'grin', look: [0.6, 0], head: [0, 0.35, 0]}} />
        <Character look={GOLDIE} position={[x, 0, 2.7]} rotation={Math.PI / 2} pose={{f, walk: f / 14 + 0.5, walkAmt: 1, ...holdR, expr: 'grin', look: [-0.6, 0], head: [0, -0.35, 0]}} />
        <Hearts f={f} at={[x, 2.0, 3.2]} n={2} seed={5} /></>; },
    over: () => <Stamp text="DAY 1" x={540} y={420} from={1984} to={2020} rot={-5} size={80} bg="#ffd6e0" />},
  {a: 2023, b: 2050, L: () => GOLD, target: BB, extent: 6,
    cam: (f) => ({pos: keys3(f, [[2023, [BB[0] + 0.4, 1.6, BB[2] + 4.8]], [2050, [BB[0] + 0.3, 1.55, BB[2] + 4.2]]]), look: [BB[0], 1.1, BB[2]], fov: 40}),
    scene: (f) => { const lg = Math.abs(Math.sin(f / 3.5)); return <><Town f={f} x={BX} roof="#5a8ad8" />
      <Character look={YOU_LOOK} position={[BB[0] - 0.5, -0.02, BB[2] + 0.05]} rotation={0.15} pose={{f, ...SIT, expr: 'grin', look: [0.7, 0], lift: lg * 0.05, mouthOpen: lg * 0.7}} />
      <Character look={GOLDIE} position={[BB[0] + 0.5, -0.02, BB[2] + 0.05]} rotation={-0.15} pose={{f, ...SIT, expr: 'grin', look: [-0.7, 0], lift: (1 - lg) * 0.05, head: [-0.2, -0.2, 0], mouthOpen: (1 - lg) * 0.7}} />
      <Hearts f={f} at={[BB[0], 1.9, BB[2]]} n={3} seed={7} /></>; },
    over: () => <Stamp text="DAY 3" x={540} y={420} from={2025} to={2048} rot={4} size={80} bg="#ffd6e0" />},
  {a: 2050, b: 2081, L: () => L.dusk, target: BB, extent: 8,
    cam: (f) => ({pos: keys3(f, [[2050, [BB[0] + 0.3, 1.8, BB[2] + 6.6]], [2081, [BB[0] + 0.2, 1.75, BB[2] + 5.9]]]), look: [BB[0], 1.05, BB[2]], fov: 40}),
    scene: (f) => <><Town f={f} x={BX} roof="#5a8ad8" />
      <Character look={YOU_LOOK} position={[BB[0] - 0.42, -0.02, BB[2] + 0.05]} rotation={0} pose={{f, ...SIT, expr: 'happy', head: [0, 0, 0.18]}} />
      <Character look={GOLDIE} position={[BB[0] + 0.42, -0.02, BB[2] + 0.05]} rotation={0} pose={{f, ...SIT, expr: 'happy', head: [0, 0, -0.25], armL: [-0.2, 0, -0.55]}} />
      <Hearts f={f} at={[BB[0], 1.9, BB[2] + 0.3]} n={2} seed={3} /></>,
    over: () => <Stamp text="DAY 6" x={540} y={420} from={2052} to={2079} rot={-4} size={80} bg="#ffd6e0" />},
  {a: 2081, b: 2140, L: () => L.dusk, target: [BX, 0, 12], extent: 9,
    cam: (f) => ({pos: keys3(f, [[2081, [BX - 1.2, 1.7, 9.2]], [2140, [BX - 1.0, 1.65, 8.6]]]), look: [BX + 0.4, 1.3, 13], fov: 40}),
    scene: (f) => <><Town f={f} x={BX} roof="#5a8ad8" />
      <Signpost position={[BX + 1.8, 0, 15.5]} rotation={Math.PI} left="HOME" right="???" />
      <Character look={YOU_LOOK} position={[BX + 0.2, 0, 12.6]} rotation={Math.PI * 0.95} pose={{f, expr: 'sad', look: [0, 0.1]}} /></>},
  {a: 2140, b: 2233, L: () => L.dawn, target: BB, extent: 6,
    cam: (f) => ({pos: keys3(f, [[2140, [BB[0] + 1.3, 1.85, BB[2] + 6.4]], [2233, [BB[0] + 1.2, 1.7, BB[2] + 5.6]]]), look: [BB[0] + 1.2, 0.95, BB[2] + 0.4], fov: 42}),
    scene: (f) => { const put = f > 2195; return <><Town f={f} x={BX} roof="#5a8ad8" />
      <Character look={YOU_LOOK} position={[BB[0] + 1.75, 0, BB[2] + 0.5]} rotation={-Math.PI / 2 + 0.35} pose={{f, expr: 'sad', look: [0, -0.6], head: [0.3, 0, 0], lift: -keys(f, [[2175, 0], [2195, 0.25], [2212, 0]]), armR: [-keys(f, [[2175, 0.6], [2195, 1.2], [2212, 0.3]]), 0, -0.1], holding: put ? undefined : <Flowers seed={7} />}} />
      {put && <group position={[BB[0] + 0.75, 0.66, BB[2] + 0.05]} rotation={[0, 0, Math.PI / 2 - 0.2]}><Flowers seed={7} s={0.9} /></group>}</>; },
    over: () => <Stamp text="DAY 7" x={540} y={420} from={2142} to={2190} rot={5} size={80} bg="#e8e8f8" />},
  {a: 2233, b: 2302, L: () => L.dawn, target: [RX, 0, -2], extent: 10,
    cam: (f) => ({pos: [RX + 0.4, 1.6, 6.5], look: [RX, 1.2, -6], fov: 42}),
    scene: (f) => { const z = keys(f, [[2233, 3.0], [2302, -6.0]]); const lb = f > 2252 && f < 2272;
      return <><Road f={f} /><Character look={YOU_LOOK} position={[RX + Math.sin(z * 0.25) * 0.6, 0, z]} rotation={lb ? -0.2 : Math.PI} pose={{f, walk: f / 16, walkAmt: lb ? 0 : 1, expr: 'sad', droop: 1, armR: [-0.3, 0, -0.1], holding: <Bag />}} /></>; }},
  // ---------------- ACT 7: festival again & twist (2302-2850) ----------------
  {a: 2302, b: 2376, L: () => NIGHT, target: [0, 0, 2], extent: 10,
    cam: (f) => ({pos: keys3(f, [[2302, [1.5, 4.5, 12.5]], [2376, [3.0, 2.8, 10.0]]], ease.inOut), look: [2.0, 1.2, 3.0], fov: 44}),
    scene: (f) => <><Town f={f} /><Festival f={f} /><Table1 f={f} vase={false} /><Hearts f={f} at={[0, 2.0, 1.3]} n={6} spread={6} seed={11} />
      <Character look={YOU_LOOK} position={[T1[0], -0.06, T1[2] - 0.05]} rotation={0} pose={{f, ...SIT, expr: 'sad', look: [0, -0.5], droop: 1}} /></>},
  {a: 2376, b: 2477, L: () => NIGHT, target: T1, extent: 5,
    cam: (f) => ({pos: keys3(f, [[2376, [T1[0] + 0.4, 2.0, T1[2] + 5.4]], [2477, [T1[0] + 0.2, 1.8, T1[2] + 4.1]]]), look: [T1[0], 1.2, T1[2] + 0.1], fov: 38}),
    scene: (f) => <><Town f={f} /><Festival f={f} /><Table1 f={f} vase={false} />
      <Character look={YOU_LOOK} position={[T1[0], -0.06, T1[2] - 0.05]} rotation={0} pose={{f, ...SIT, expr: 'sad', look: [0, -0.6], head: [0.25, 0, 0], droop: 1, armL: [-0.9, 0, 0.1], armR: [-0.9, 0, -0.1], elbowL: -0.5, elbowR: -0.5}} /></>,
    over: () => <Label text="again." x={540} y={440} from={2425} to={2474} arrow="none" size={80} rot={-4} />},
  {a: 2477, b: 2537, L: () => NIGHT, target: [2, 0, 9], extent: 10,
    cam: (f) => ({pos: keys3(f, [[2477, [4.4, 1.95, 3.2]], [2537, [4.3, 1.9, 3.6]]]), look: [1.2, 1.5, 12], fov: 44}),
    scene: (f) => <><Town f={f} gate={keys(f, [[2492, 0], [2515, 1]], ease.out)} /><Festival f={f} /><Table1 f={f} vase={false} />
      <Character look={YOU_LOOK} position={[T1[0], -0.06, T1[2] - 0.05]} rotation={0} pose={{f, ...SIT, expr: f < 2500 ? 'sad' : 'surprised', look: [-0.4, 0.1], head: [0, f > 2500 ? -0.4 : 0, 0], droop: f < 2500 ? 1 : 0}} />
      {f > 2505 && <Character look={GOLDIE} position={[0, 0, 13.6]} rotation={Math.PI} pose={{f, expr: 'sad', look: [0.4, 0], armL: [-0.9, 0, 0.1], holdingL: <Flowers seed={3} />}} />}
      {f > 2492 && <Rain f={f} at={[0, 0, 17]} r={4} n={250} />}</>},
  {a: 2537, b: 2655, L: () => NIGHT, target: [2.5, 0, 9], extent: 10,
    cam: (f) => f < 2575 ? {pos: [0.3, 1.6, 9.6], look: [0, 1.4, 13.2], fov: 36}
      : {pos: keys3(f, [[2575, [3.6, 2.4, 11.8]], [2655, [3.8, 2.3, 11.2]]]), look: [4.0, 1.1, 5.0], fov: 50},
    scene: (f) => { const p = lin(f, 2560, 2640, [0, 0, 13.4], [T1[0] - 1.95, 0, T1[2] - 0.2]); const walking = f > 2560 && f < 2640; const up = f > 2605;
      return <><Town f={f} gate={1} /><Festival f={f} /><Table1 f={f} vase={false} />{f < 2575 && <Rain f={f} at={[0, 0, 17]} r={4} n={250} />}
        <Character look={GOLDIE} position={p} rotation={walking ? Math.atan2(4.7, -6.0) : (f > 2640 ? Math.PI + 0.4 : Math.PI)} pose={{f, walk: f / 15, walkAmt: walking ? 1 : 0, expr: f < 2600 ? 'sad' : 'happy', look: [0, 0], armL: [-1.0, 0, 0.1], holdingL: <Flowers seed={3} />}} />
        <Character look={YOU_LOOK} position={[T1[0], up ? 0 : -0.06, T1[2] - (up ? 0.6 : 0.05)]} rotation={up ? -0.42 : 0} pose={{f, ...(up ? {} : SIT), expr: up ? 'wonder' : 'surprised', look: [0, 0.1]}} /></>; }},
  {a: 2655, b: 2764, L: () => NIGHT, target: T1, extent: 6,
    cam: (f) => ({pos: keys3(f, [[2655, [T1[0] - 1.1, 2.1, T1[2] + 6.2]], [2764, [T1[0] - 1.1, 2.0, T1[2] + 5.2]]]), look: [T1[0] - 1.25, 1.25, T1[2] - 0.2], fov: 40}),
    scene: (f) => { const give = keys(f, [[2660, 0], [2675, 1]]);
      return <><Town f={f} gate={1} /><Festival f={f} /><Table1 f={f} vase={false} />
        <Character look={GOLDIE} position={[T1[0] - 1.95, 0, T1[2] - 0.2]} rotation={Math.PI / 2 - 0.6} pose={{f, expr: f < 2690 ? 'happy' : 'grin', look: [0.6, 0.1], armL: [-0.6 - give * 0.7, 0, 0.1], holdingL: f < 2700 ? <Flowers seed={3} /> : undefined, ...(f >= 2700 ? holdR : {})}} />
        <Character look={YOU_LOOK} position={[T1[0] - 0.6, 0, T1[2] - 0.35]} rotation={-Math.PI / 2 + 0.6} pose={{f, expr: f < 2700 ? 'wonder' : 'grin', look: [-0.6, 0.1], ...(f >= 2700 ? holdL : {}), armR: f >= 2700 ? holdL.armR : [-1.3, 0, -0.1], holding: f >= 2700 ? undefined : undefined}} />
        {f >= 2700 && <group position={[T1[0] + 0.25, 1.0, T1[2] + 0.8]}><Flowers seed={3} s={0.8} /></group>}
        <HeartBurst f={f} f0={2704} at={[T1[0], 2.0, T1[2]]} n={18} seed={4} />
        <HeartBurst f={f} f0={2730} at={[0, 2.1, 1.3]} n={22} seed={6} /></>; },
    over: () => <Flash at={[2704]} color="#ffd6e0" max={0.35} />},
  {a: 2764, b: 2850, L: () => NIGHT, target: T1, extent: 7,
    cam: (f) => ({pos: keys3(f, [[2764, [T1[0] - 1.4, 2.0, T1[2] + 4.8]], [2850, [T1[0] - 1.8, 2.8, T1[2] + 6.6]]], ease.inOut), look: [T1[0] + 0.4, 1.2, T1[2] + 0.4], fov: 42}),
    scene: (f) => <><Town f={f} gate={1} /><Festival f={f} /><Table1 f={f} second vase />
      <Character look={YOU_LOOK} position={[T1[0], -0.06, T1[2] - 0.05]} rotation={0.3} pose={{f, ...SIT, expr: 'grin', look: [0.7, 0], armR: [-0.9, 0, 0.4], elbowR: -0.4}} />
      <Character look={GOLDIE} position={[T1[0] + 0.95, -0.06, T1[2] + 0.72]} rotation={-Math.PI / 2 + 0.3} pose={{f, ...SIT, expr: 'grin', look: [-0.6, 0], armL: [-0.9, 0, -0.4], elbowL: -0.4}} />
      <Hearts f={f} at={[T1[0] + 0.4, 2.0, T1[2] + 0.4]} n={4} seed={21} /></>,
    over: () => <Stamp text="TABLE FOR 2" x={540} y={430} from={2788} to={2850} rot={-4} size={84} bg="#ffd6e0" />},
];

const Scene3: React.FC<{v: View; f: number; w: number; h: number}> = ({v, f, w, h}) => { const Lt = v.L(f);
  return <ThreeCanvas width={w} height={h} shadows gl={{antialias: true, toneMapping: THREE.ACESFilmicToneMapping, outputColorSpace: THREE.SRGBColorSpace}} camera={{fov: 40, position: [0, 2, 10]}}>
    <CamRig cam={v.cam(f)} f={f} /><Sky L={Lt} /><Lighting L={Lt} target={v.target ?? [0, 0, 0]} extent={v.extent ?? 14} />
    {v.scene(f)}<Clouds f={f} y={22} n={8} />
  </ThreeCanvas>; };

export const CouplesLongFilm: React.FC<{captions?: boolean; audio?: boolean}> = ({captions = true, audio = true}) => {
  const f = useCurrentFrame(); const {width, height} = useVideoConfig();
  const shot = SHOTS.find((s) => f >= s.a && f < s.b) ?? SHOTS[SHOTS.length - 1];
  return <AbsoluteFill style={{background: '#000'}}>
    <style>{FONT_CSS}</style>
    {shot.split ? <>
      <div style={{position: 'absolute', left: 0, top: 0, width, height: height / 2, overflow: 'hidden'}}><Scene3 v={shot.split[0]} f={f} w={width} h={height / 2} /></div>
      <div style={{position: 'absolute', left: 0, top: height / 2, width, height: height / 2, overflow: 'hidden'}}><Scene3 v={shot.split[1]} f={f} w={width} h={height / 2} /></div>
      <div style={{position: 'absolute', left: 0, top: height / 2 - 6, width, height: 12, background: '#0d0810'}} />
    </> : <Scene3 v={shot} f={f} w={width} h={height} />}
    <Grade vignette={0.42} />
    {shot.over?.(f)}
    {captions && <Captions words={WORDS} emphasis={['THIS', 'TOWN', 'GIRLFRIEND', 'YOU', 'TAKEN', 'ONE', 'WRONG', 'HER', 'HERSELF', 'TRADE', 'ALONE', 'GOODBYE', 'AGAIN', 'GATE', 'FLOWERS', 'BOYFRIEND', 'RAINS']} />}
    {audio && <Audio src={staticFile('audio/couples2_mix.wav')} />}
  </AbsoluteFill>;
};
