import * as THREE from 'three';
import React from 'react';
import {AbsoluteFill, Audio, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import {FPS, V3, keys, keys3, ease, inv, clamp, lerp, spring01, shake, rng} from '../../lib/core';
import {Block, toon, TEX} from '../../lib/toon';
import {Character, Look, Pose} from '../../lib/Character';
import {LIGHTS, mixLights, Sky, Lighting, Ground, makeTerrain, House, Well, Tree, Clouds, LightSet} from '../../lib/World';
import {Motes} from '../../lib/Creatures';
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

const Town: React.FC<{f: number; x?: number; roof?: string; decor?: boolean}> = ({f, x = 0, roof, decor = true}) => <group position={[x, 0, 0]}>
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
const Stroll: React.FC<{f: number; k: number; ph: number; speed?: number}> = ({f, k, ph, speed = 0.05}) => {
  const a = ph + (f / FPS) * speed * Math.PI * 2, cx = 0, cz = -8.2, rx = 6, rz = 1.0;
  const x = cx + Math.cos(a) * rx, z = cz + Math.sin(a) * rz;
  const dx = -Math.sin(a) * rx, dz = Math.cos(a) * rz; const yaw = Math.atan2(dx, dz);
  const sx = Math.cos(yaw) * 0.5, sz = -Math.sin(yaw) * 0.5;          // side offset (local +x)
  const wk = {walk: f / 14 + k * 0.3, walkAmt: 1};
  return <>
    <Character look={V(k)} position={[x - sx, 0, z - sz]} rotation={yaw} pose={{f, ...wk, ...holdL, expr: 'happy', look: [0.6, 0], head: [0, 0.2, 0]}} />
    <Character look={V(k + 3, false)} position={[x + sx, 0, z + sz]} rotation={yaw} pose={{f, walk: f / 14 + k * 0.3 + 0.5, walkAmt: 1, ...holdR, expr: 'happy', look: [-0.6, 0], head: [0, -0.2, 0]}} />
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

type Cam = {pos: V3; look: V3; fov?: number; roll?: number};
const CamRig: React.FC<{cam: Cam; f: number}> = ({cam, f}) => { const {camera} = useThree(); const c = camera as THREE.PerspectiveCamera; const t = f / FPS;
  c.position.set(cam.pos[0] + Math.sin(t * 0.8) * 0.04, cam.pos[1] + Math.sin(t * 1.1) * 0.03, cam.pos[2]); c.up.set(0, 1, 0); c.lookAt(...cam.look); c.rotateZ(cam.roll ?? 0); c.fov = cam.fov ?? 40; c.near = 0.1; c.far = 500; c.updateProjectionMatrix(); return null; };
type Shot = {a: number; b: number; L: (f: number) => LightSet; cam: (f: number) => Cam; target?: V3; extent?: number; scene: (f: number) => React.ReactNode; over?: (f: number) => React.ReactNode};
const DAY = mixLights(L.day, L.sunrise, 0.3);
const YOU_P: V3 = [0.4, 0, 4.4];

const SHOTS: Shot[] = [
  // A hook: you alone, couples everywhere
  {a: 0, b: 145, L: () => DAY, target: [0, 0, 0], extent: 12,
    cam: (f) => ({pos: keys3(f, [[0, [0.6, 2.2, 11.4]], [40, [0.7, 2.25, 11.7]], [95, [2.2, 5.6, 15.0]], [104, [2.1, 5.5, 14.8]], [145, [0.6, 1.8, 9.0]]], ease.inOut), look: keys3(f, [[0, [0.1, 1.25, 2.2]], [40, [0.1, 1.25, 2.2]], [95, [0, 0.6, -1.5]], [104, [0, 0.6, -1.5]], [145, [0.4, 1.3, 4.4]]], ease.inOut), fov: keys(f, [[0, 44], [95, 48], [145, 40]])}),
    scene: (f) => <><Town f={f} /><CouplesA f={f} />
      <Character look={YOU_LOOK} position={YOU_P} rotation={0} pose={{f, blink: f < 45 ? -1 : 0, expr: f < 101 ? 'grin' : f < 120 ? 'deadpan' : 'sleepy', look: f < 60 ? [-0.6, 0] : f < 101 ? [0.6, 0] : [0, -0.3], head: f > 116 ? [0.18, 0, 0] : [0, 0, 0]}} /></>,
    over: (f) => <><Label text="YOU" x={560} y={330} from={0} to={60} arrow="down" /><Stamp text="0 GIRLFRIENDS" x={540} y={330} from={116} to={143} rot={-5} size={72} bg="#ffd6e0" /></>},
  // B1 couples on every bench
  {a: 145, b: 191, L: () => DAY, target: BENCH_A, extent: 7,
    cam: (f) => ({pos: keys3(f, [[145, [BENCH_A[0] + 2.6, 1.9, BENCH_A[2] + 7.8]], [191, [BENCH_A[0] + 2.2, 1.8, BENCH_A[2] + 7.0]]]), look: [BENCH_A[0], 0.95, BENCH_A[2]], fov: 40}),
    scene: (f) => <><Town f={f} />
      <Character look={V(5)} position={[BENCH_A[0] - 0.4, -0.02, BENCH_A[2] + 0.05]} rotation={0.5} pose={{f, legL: -1.45, legR: -1.45, kneeL: 1.45, kneeR: 1.45, expr: 'happy', look: [0.7, 0], head: [0, 0.3, 0]}} />
      <Character look={V(6, false)} position={[BENCH_A[0] + 0.45, -0.02, BENCH_A[2] - 0.2]} rotation={0.5} pose={{f, legL: -1.45, legR: -1.45, kneeL: 1.45, kneeR: 1.45, expr: 'happy', look: [-0.7, 0], head: [0, -0.3, 0.12]}} />
      <Hearts f={f} at={[BENCH_A[0], 1.8, BENCH_A[2]]} n={3} /></>},
  // B2 couples at the well
  {a: 191, b: 222, L: () => DAY, target: [0, 0, -2], extent: 7,
    cam: (f) => ({pos: keys3(f, [[191, [0.5, 1.9, 5.4]], [222, [0.4, 1.85, 4.8]]]), look: [0, 1.15, -0.8], fov: 42}),
    scene: (f) => <><Town f={f} /><Couple p={[0, 0, -0.4]} rot={0} f={f} k={6} facing /></>},
  // B3 even the dogs
  {a: 222, b: 264, L: () => DAY, target: [-3, 0, 5], extent: 6,
    cam: (f) => ({pos: keys3(f, [[222, [-3, 1.5, 10.6]], [264, [-3, 1.4, 9.9]]]), look: [-3, 0.6, 5], fov: 40}),
    scene: (f) => <><Town f={f} /><Dog position={[-3.72, 0, 5]} rotation={0.55} f={f} /><Dog position={[-2.28, 0, 5]} rotation={-0.55} f={f} color="#f2f0ea" />
      <Hearts f={f} at={[-3, 1.1, 5]} n={3} size={0.25} seed={9} /></>},
  // C1 valentine's: you buy flowers
  {a: 264, b: 342, L: () => mixLights(L.day, L.sunrise, 0.5), target: STALL, extent: 7,
    cam: (f) => ({pos: keys3(f, [[264, [STALL[0] - 5.2, 2.0, STALL[2] + 0.4]], [342, [STALL[0] - 4.6, 1.9, STALL[2] + 0.8]]]), look: [STALL[0] - 0.4, 1.1, STALL[2] + 1.0], fov: 44}),
    scene: (f) => { const has = f > 312; return <><Town f={f} />
      <Character look={YOU_LOOK} position={[STALL[0] - 1.0, 0, STALL[2] + 1.6]} rotation={2.6} pose={{f, expr: has ? 'happy' : 'neutral', armR: has ? [-1.1, 0, -0.15] : undefined, holding: has ? <group scale={spring01(f, 312, 12, 220)}><Flowers seed={3} /></group> : undefined}} />
      <Hearts f={f} at={[STALL[0], 2.6, STALL[2]]} n={3} seed={5} /></>; },
    over: (f) => <Stamp text="FEB 14" x={540} y={480} from={268} to={330} rot={-6} size={80} bg="#ffd6e0" />},
  // C2 for yourself
  {a: 342, b: 392, L: () => mixLights(L.day, L.sunrise, 0.5), target: STALL, extent: 6,
    cam: (f) => ({pos: keys3(f, [[342, [STALL[0] - 1.3, 1.75, STALL[2] + 5.8]], [392, [STALL[0] - 1.2, 1.7, STALL[2] + 5.1]]]), look: [STALL[0] - 1.0, 1.3, STALL[2] + 1.6], fov: 38}),
    scene: (f) => <><Town f={f} />
      <Character look={YOU_LOOK} position={[STALL[0] - 1.0, 0, STALL[2] + 1.6]} rotation={0.3} pose={{f, expr: f < 360 ? 'smug' : 'deadpan', look: [0.4, -0.5], armR: [-1.5, 0, -0.1], elbowR: -0.6, head: [0.12, 0, 0], holding: <Flowers seed={3} />}} /></>,
    over: (f) => <Label text="for me." x={780} y={470} from={350} to={390} arrow="none" size={70} rot={6} />},
  // D1 meanwhile... town next door (aerial)
  {a: 392, b: 467, L: () => DAY, target: [BX, 0, 0], extent: 16,
    cam: (f) => ({pos: [BX + keys(f, [[392, -5], [467, 4]]), 14, 15], look: [BX, 0, -1], fov: 48}),
    scene: (f) => <><Town f={f} x={BX} roof="#5a8ad8" /><group position={[BX, 0, 0]}><CouplesA f={f} /></group></>,
    over: (f) => <div style={{position: 'absolute', inset: 0, background: `rgba(8,6,16,${f < 410 ? 0.9 * clamp((418 - f) / 12) : 0})`, display: f < 418 ? 'flex' : 'none', alignItems: 'center', justifyContent: 'center'}}>
      <div style={{fontFamily: 'Lilita', fontSize: 96, color: '#ffd6e0', WebkitTextStroke: '14px #0d0810', paintOrder: 'stroke fill', transform: `scale(${0.8 + 0.2 * spring01(f, 392)})`}}>MEANWHILE...</div></div>},
  // D2 everyone has a boyfriend
  {a: 467, b: 517, L: () => DAY, target: [BX, 0, 0], extent: 10,
    cam: (f) => ({pos: keys3(f, [[467, [BX - 1.0, 3.6, 11.6]], [517, [BX - 0.8, 3.4, 10.8]]]), look: [BX, 0.9, -1.2], fov: 46}),
    scene: (f) => <><Town f={f} x={BX} roof="#5a8ad8" /><group position={[BX, 0, 0]}><CouplesA f={f} /></group></>,
    over: (f) => <Label text="(different town)" x={540} y={420} from={470} to={514} arrow="none" size={56} rot={-4} color="#cfe0ff" />},
  // D3 except her
  {a: 517, b: 554, L: () => DAY, target: BENCH_B, extent: 6,
    cam: (f) => ({pos: keys3(f, [[517, [BENCH_B[0] + 0.3, 1.7, BENCH_B[2] + 6.4]], [554, [BENCH_B[0] + 0.25, 1.6, BENCH_B[2] + 5.4]]]), look: [BENCH_B[0], 1.05, BENCH_B[2]], fov: 40}),
    scene: (f) => <><Town f={f} x={BX} roof="#5a8ad8" />
      <Character look={GOLDIE} position={[BENCH_B[0], -0.02, BENCH_B[2] + 0.05]} rotation={0} pose={{f, legL: -1.45, legR: -1.45, kneeL: 1.45, kneeR: 1.45, expr: 'sleepy', look: [0.5, -0.2], head: [0.1, 0.2, 0]}} /></>,
    over: (f) => <Label text="HER" x={540} y={360} from={527} to={552} arrow="down" />},
  // E1 the wrong road
  {a: 554, b: 619, L: () => mixLights(L.day, L.sunrise, 0.4), target: [RX, 0, 4], extent: 8,
    cam: (f) => ({pos: keys3(f, [[554, [RX - 0.7, 2.3, 12.4]], [619, [RX - 0.8, 2.2, 11.6]]]), look: [RX - 0.8, 1.4, 4.2], fov: 56}),
    scene: (f) => { const turn = keys(f, [[585, 0], [600, 1]]); return <><Road f={f} />
      <Character look={YOU_LOOK} position={[RX + lerp(0.8, 1.6, turn), 0, keys(f, [[554, 7.6], [580, 5.2], [619, 3.4]])]} rotation={Math.PI + lerp(0, -0.6, turn)} pose={{f, walk: f / 14, walkAmt: 1, expr: 'neutral'}} /></>; },
    over: (f) => <Stamp text="WRONG WAY" x={540} y={460} from={597} to={617} rot={6} size={70} bg="#ffd6d0" />},
  // E2 walk for hours -> her town
  {a: 619, b: 716, L: (f) => mixLights(L.day, L.dusk, inv(619, 660, f) * 0.6 * (1 - inv(670, 716, f))), target: [RX, 0, -6], extent: 12,
    cam: (f) => { const z = keys(f, [[619, 0], [716, -14]]); return {pos: [RX + 4.2, 1.8, z + 2.0], look: [RX + 0.3, 1.0, z], fov: 44}; },
    scene: (f) => { const z = keys(f, [[619, 0], [716, -14]]); return <><Road f={f} />
      {f > 680 && <group position={[RX, 0, -26]}>{[[-4, 0], [4, 0], [0, -4]].map(([x, zz], i) => <House key={i} position={[x, 0, zz]} roof="#5a8ad8" rotation={0} />)}</group>}
      <Character look={YOU_LOOK} position={[RX + Math.sin(z * 0.25) * 0.6, 0, z]} rotation={Math.PI} pose={{f, walk: f / 12, walkAmt: 1, expr: f < 690 ? 'sleepy' : 'surprised', holding: <Flowers seed={3} s={0.8} />, armR: [-0.9, 0, -0.1]}} /></>; },
    over: (f) => <Stamp text="+3 HOURS" x={540} y={460} from={630} to={680} rot={-5} size={70} />},
  // F1 then you see her (wide)
  {a: 716, b: 801, L: () => mixLights(L.day, L.sunrise, 0.6), target: BENCH_B, extent: 9,
    cam: (f) => f < 747 ? {pos: [BENCH_B[0] - 3.4, 1.7, BENCH_B[2] + 7.8], look: [BENCH_B[0] - 0.4, 1.0, BENCH_B[2]], fov: 44}
      : {pos: keys3(f, [[747, [BENCH_B[0] + 0.4, 1.6, BENCH_B[2] + 5.8]], [801, [BENCH_B[0] + 0.3, 1.55, BENCH_B[2] + 5.0]]]), look: [BENCH_B[0], 1.05, BENCH_B[2]], fov: 40},
    scene: (f) => <><Town f={f} x={BX} roof="#5a8ad8" /><group position={[BX, 0, 0]}><Couple p={[-4.4, 0, -3.6]} rot={0.5} f={f} k={2} /><Couple p={[4.2, 0, -4.2]} rot={-0.4} f={f} k={3} /></group>
      <Character look={GOLDIE} position={[BENCH_B[0], -0.02, BENCH_B[2] + 0.05]} rotation={0} pose={{f, legL: -1.45, legR: -1.45, kneeL: 1.45, kneeR: 1.45, expr: 'neutral', look: [0, -0.4], armR: [-1.2, 0, -0.1], elbowR: -0.5, holding: <Flowers seed={7} />}} />
      {f < 747 && <Character look={YOU_LOOK} position={[BENCH_B[0] - 3.2, 0, BENCH_B[2] + 3.2]} rotation={2.5} pose={{f, expr: 'wonder', look: [0.6, 0], armR: [-0.9, 0, -0.1], holding: <Flowers seed={3} s={0.8} />}} />}</>},
  // F2 for herself
  {a: 801, b: 848, L: () => mixLights(L.day, L.sunrise, 0.6), target: BENCH_B, extent: 6,
    cam: (f) => ({pos: keys3(f, [[801, [BENCH_B[0] + 0.25, 1.45, BENCH_B[2] + 4.2]], [848, [BENCH_B[0] + 0.2, 1.4, BENCH_B[2] + 3.7]]]), look: [BENCH_B[0], 1.15, BENCH_B[2]], fov: 38}),
    scene: (f) => <><Town f={f} x={BX} roof="#5a8ad8" />
      <Character look={GOLDIE} position={[BENCH_B[0], -0.02, BENCH_B[2] + 0.05]} rotation={0} pose={{f, legL: -1.45, legR: -1.45, kneeL: 1.45, kneeR: 1.45, expr: 'deadpan', look: [0, -0.4], armR: [-1.3, 0, -0.1], elbowR: -0.6, holding: <Flowers seed={7} />}} /></>,
    over: (f) => <Label text="for me." x={300} y={470} from={808} to={846} arrow="none" size={70} rot={-6} />},
  // G look at your flowers / she looks at hers
  {a: 848, b: 936, L: () => mixLights(L.day, L.sunrise, 0.7), target: BENCH_B, extent: 6,
    cam: (f) => ({pos: keys3(f, [[848, [BENCH_B[0], 1.7, BENCH_B[2] + 7.4]], [936, [BENCH_B[0], 1.65, BENCH_B[2] + 6.6]]]), look: [BENCH_B[0], 1.15, BENCH_B[2] + 1.2], fov: 40}),
    scene: (f) => <><Town f={f} x={BX} roof="#5a8ad8" />
      <Character look={YOU_LOOK} position={[BENCH_B[0] - 0.75, 0, BENCH_B[2] + 1.3]} rotation={0.7} pose={{f, expr: f < 889 ? 'wonder' : 'neutral', look: f < 889 ? [0.2, -0.8] : [0.8, 0], head: [f < 889 ? 0.3 : 0, 0, 0], armR: [-1.1, 0, -0.1], holding: <Flowers seed={3} />}} />
      <Character look={GOLDIE} position={[BENCH_B[0] + 0.75, 0, BENCH_B[2] + 1.3]} rotation={-0.7} pose={{f, expr: f < 889 ? 'neutral' : 'wonder', look: f < 889 ? [-0.8, 0] : [-0.2, -0.8], head: [f > 889 ? 0.3 : 0, 0, 0], armL: [-1.1, 0, 0.1], holdingL: <Flowers seed={7} />}} /></>},
  // H so you trade
  {a: 936, b: 988, L: () => mixLights(L.day, L.sunrise, 0.7), target: BENCH_B, extent: 6,
    cam: (f) => ({pos: keys3(f, [[936, [BENCH_B[0], 1.7, BENCH_B[2] + 6.4]], [988, [BENCH_B[0], 1.8, BENCH_B[2] + 7.4]]]), look: [BENCH_B[0], 1.2, BENCH_B[2] + 1.2], fov: 40}),
    scene: (f) => { const ext = keys(f, [[936, 0], [946, 1], [956, 1], [968, 0.55]], ease.inOut); const swapped = f >= 948;
      return <><Town f={f} x={BX} roof="#5a8ad8" />
        <Character look={YOU_LOOK} position={[BENCH_B[0] - 0.75, 0, BENCH_B[2] + 1.3]} rotation={0.7} pose={{f, expr: f < 950 ? 'surprised' : 'grin', look: [0.8, 0], armR: [-0.5 - ext * 0.9, 0, -0.05 - ext * 0.25], elbowR: -0.2, holding: <Flowers seed={swapped ? 7 : 3} />}} />
        <Character look={GOLDIE} position={[BENCH_B[0] + 0.75, 0, BENCH_B[2] + 1.3]} rotation={-0.7} pose={{f, expr: f < 950 ? 'surprised' : 'grin', look: [-0.8, 0], armL: [-0.5 - ext * 0.9, 0, 0.05 + ext * 0.25], elbowL: -0.2, holdingL: <Flowers seed={swapped ? 3 : 7} />}} />
        <HeartBurst f={f} f0={948} at={[BENCH_B[0], 1.7, BENCH_B[2] + 1.6]} n={16} /></>; }},
  // I back home: including you (mirror of frame 1)
  {a: 988, b: 1200, L: () => DAY, target: [0, 0, 0], extent: 12,
    cam: (f) => ({pos: keys3(f, [[988, [2.2, 5.6, 14.0]], [1030, [1.6, 3.8, 12.0]], [1079, [0.7, 1.95, 9.6]], [1200, [0.6, 1.95, 9.8]]], ease.inOut), look: keys3(f, [[988, [0, 0.6, -1.5]], [1079, [0.3, 1.3, 3.2]], [1200, [0.3, 1.3, 3.2]]], ease.inOut), fov: keys(f, [[988, 48], [1079, 40]])}),
    scene: (f) => { const z = keys(f, [[988, 0.3], [1070, 4.2]]); const walking = f < 1068;
      return <><Town f={f} /><CouplesA f={f} cheer={f > 1080} />
        <Character look={YOU_LOOK} position={[-0.1, 0, z]} rotation={0} pose={{f, walk: f / 14, walkAmt: walking ? 1 : 0, ...holdL, expr: 'grin', look: [0.6, 0]}} />
        <Character look={GOLDIE} position={[0.8, 0, z]} rotation={0} pose={{f, walk: f / 14 + 0.5, walkAmt: walking ? 1 : 0, ...holdR, expr: 'grin', look: [-0.6, 0]}} />
        <Hearts f={f} at={[0.4, 2.1, z]} n={4} seed={21} />
        <HeartBurst f={f} f0={1100} at={[0.35, 2.0, 4.2]} n={18} seed={4} /></>; },
    over: (f) => <Stamp text="1 GIRLFRIEND" x={540} y={460} from={1100} to={1199} rot={-4} size={76} bg="#ffd6e0" />},
];

export const CouplesFilm: React.FC<{captions?: boolean; audio?: boolean}> = ({captions = true, audio = true}) => {
  const f = useCurrentFrame(); const {width, height} = useVideoConfig();
  const shot = SHOTS.find((s) => f >= s.a && f < s.b) ?? SHOTS[SHOTS.length - 1]; const Lt = shot.L(f);
  return <AbsoluteFill style={{background: '#000'}}>
    <style>{FONT_CSS}</style>
    <ThreeCanvas width={width} height={height} shadows gl={{antialias: true, toneMapping: THREE.ACESFilmicToneMapping, outputColorSpace: THREE.SRGBColorSpace}} camera={{fov: 40, position: [0, 2, 10]}}>
      <CamRig cam={shot.cam(f)} f={f} /><Sky L={Lt} /><Lighting L={Lt} target={shot.target ?? [0, 0, 0]} extent={shot.extent ?? 14} />
      {shot.scene(f)}<Clouds f={f} y={22} n={8} />
    </ThreeCanvas>
    <Grade vignette={0.42} />
    {shot.over?.(f)}
    {captions && <Captions words={WORDS} emphasis={['THIS', 'TOWN', 'GIRLFRIEND', 'YOU', 'FLOWERS', 'YOURSELF', 'HER', 'HERSELF', 'TRADE', 'BOYFRIEND']} />}
    {audio && <Audio src={staticFile('audio/couples_mix.wav')} />}
  </AbsoluteFill>;
};
