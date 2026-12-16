import * as THREE from 'three';
import React, {useMemo} from 'react';
import {AbsoluteFill, Audio, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import {FPS, V3, keys, keys3, ease, inv, clamp, lerp, spring01, shake, rng} from '../../lib/core';
import {Block, toon, TEX} from '../../lib/toon';
import {Character, Look, Pose} from '../../lib/Character';
import {LIGHTS, mixLights, Sky, Lighting, Ground, makeTerrain, House, Well, Tree, Lantern, Clouds, LightSet} from '../../lib/World';
import {Motes, Poof} from '../../lib/Creatures';
import {Dog} from '../../lib/Animals';
import {YOU_LOOK, GOLDIE} from '../../lib/Cast';
import {Captions, Label, Stamp, Flash, Grade, FONT_CSS, Word} from '../../lib/Overlays';
import {TornPhoto} from './Photo';
import wordsData from './words.json';

const WORDS = (wordsData as any).words as Word[];
const L = LIGHTS;
const terrain = makeTerrain(9, 16);
const NEWKID: Look = {outfit: 'villager', shirt: '#4a6fa8', hair: '#1a1410', glasses: true, pants: '#3a3a46', seed: 31};
const TWIN = (k: number): Look => ({outfit: 'villager', shirt: ['#c9a36b', '#8fae6b', '#b8695a', '#9a7fb8', '#d6b45a', '#6aa6a0', '#c98a5a', '#7a9cc6'][k % 8], hair: ['#5a3620', '#2a1a14', '#8a5a2e', '#c99a4a', '#3a2418'][k % 5], pants: k % 2 ? '#6b5a48' : '#4a5a7a', seed: 60 + k});
const HOUSES: {p: V3; r: number}[] = [{p: [-12, 0, -2], r: Math.PI / 2}, {p: [12, 0, -2], r: -Math.PI / 2}, {p: [-10, 0, 10], r: Math.PI * 0.75}, {p: [10, 0, 10], r: -Math.PI * 0.75}];
const TREES: V3[] = (() => { const R = rng(33); const out: V3[] = []; for (let i = 0; i < 22; i++) { const a = (i / 22) * Math.PI * 2 + R() * 0.2, r = 20 + R() * 5; const x = Math.cos(a) * r, z = Math.sin(a) * r; if (z > 12 && Math.abs(x) < 8) continue; out.push([x, terrain.heightAt(Math.round(x), Math.round(z)), z]); } return out; })();
const SCHOOL: V3 = [0, 0, -19];
const BENCH: V3 = [7, 0, -9];
const ROOM: V3 = [100, 0, 0];

// ---------- set pieces ----------
let signTex: THREE.CanvasTexture | null = null;
const schoolSign = () => { if (signTex) return signTex; const c = document.createElement('canvas'); c.width = 512; c.height = 128; const g = c.getContext('2d')!;
  g.fillStyle = '#2f5a8a'; g.fillRect(0, 0, 512, 128); g.strokeStyle = '#f3e4c8'; g.lineWidth = 10; g.strokeRect(8, 8, 496, 112); g.fillStyle = '#f3e4c8'; g.font = 'bold 82px sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('SCHOOL', 256, 68);
  signTex = new THREE.CanvasTexture(c); signTex.colorSpace = THREE.SRGBColorSpace; return signTex; };
const School: React.FC<{f: number}> = ({f}) => <group position={SCHOOL}>
  <House position={[0, 0, 0]} w={11} d={6} h={4.5} />
  <mesh position={[2.2, 3.4, 3.07]}><planeGeometry args={[3.4, 0.85]} /><meshBasicMaterial map={schoolSign()} toneMapped={false} /></mesh>
  <Block size={[0.15, 6.5, 0.15]} position={[6.8, 3.25, 3.5]} material={toon('#9aa3ad')} ink={0.02} />
  <group position={[6.8, 6.0, 3.5]} rotation={[0, Math.sin(f / 20) * 0.15, 0]}><Block size={[1.3, 0.75, 0.04]} position={[0.65, 0, 0]} material={toon('#d8453a')} ink={0.02} /></group>
  {[-5, -3, 3, 5].map((x) => <Block key={x} size={[0.25, 1.1, 0.25]} position={[x, 0.55, 8.5]} material={toon('#ffffff', TEX.planks())} ink={0.02} />)}
</group>;
const Bench: React.FC = () => <group position={BENCH}>
  <Block size={[2.4, 0.12, 0.7]} position={[0, 0.55, 0]} material={toon('#ffffff', TEX.planks())} ink={0.03} />
  <Block size={[2.4, 0.5, 0.1]} position={[0, 0.95, -0.32]} material={toon('#ffffff', TEX.planks())} ink={0.03} />
  {[-1.05, 1.05].map((x) => <Block key={x} size={[0.12, 0.55, 0.6]} position={[x, 0.27, 0]} material={toon('#ffffff', TEX.log())} ink={0.02} />)}
</group>;
const Town: React.FC<{f: number; lit?: number}> = ({f, lit = 0}) => <>
  <Ground terrain={terrain} size={30} />
  {HOUSES.map((h, i) => <House key={i} position={h.p} rotation={h.r} lit={lit} />)}
  <Well position={[0, 0, -2]} />
  {TREES.map((p, i) => <Tree key={i} position={p} f={f} seed={i} s={0.95 + (i % 3) * 0.12} />)}
  <Tree position={[BENCH[0] + 1.8, 0, BENCH[2] - 1.6]} f={f} seed={77} s={1.1} />
  <School f={f} /><Bench />
</>;
const Room: React.FC<{f: number; open: number}> = ({f, open}) => <group position={ROOM}>
  <Block size={[8, 0.2, 8]} position={[0, -0.1, 0]} material={toon('#ffffff', TEX.planks())} ink={0} />
  <Block size={[8, 5, 0.3]} position={[0, 2.5, -2.2]} material={toon('#ffffff', TEX.plaster())} ink={0.03} />
  <Block size={[0.3, 5, 8]} position={[-3.4, 2.5, 0.8]} material={toon('#ffffff', TEX.plaster())} ink={0.03} />
  <Block size={[1.2, 1.0, 0.1]} position={[1.5, 2.6, -2.03]} material={toon('#0b1030', undefined, '#26346a', 0.8)} ink={0.05} />
  <Block size={[2.2, 0.5, 1.2]} position={[-2.0, 0.35, -1.2]} material={toon('#9fc4e8', TEX.cloth('#9fc4e8'))} ink={0.03} />
  <Block size={[2.3, 0.3, 1.3]} position={[-2.0, 0.08, -1.2]} material={toon('#ffffff', TEX.planks())} ink={0.03} />
  <Lantern position={[2.6, -1.1, -1.4]} on={1} f={f} />
  {/* old box */}
  <group position={[0.2, 0, 0.3]}>
    <Block size={[1.3, 0.7, 0.9]} position={[0, 0.35, 0]} material={toon('#ffffff', TEX.log())} ink={0.03} />
    <group position={[0, 0.72, -0.45]} rotation={[-open * 1.6, 0, 0]}><Block size={[1.34, 0.14, 0.94]} position={[0, 0.06, 0.45]} material={toon('#ffffff', TEX.log())} ink={0.03} /></group>
    {open > 0.05 && <pointLight position={[0, 0.75, 0]} color="#ffe08a" intensity={open * 3.5} distance={2.6} />}
    {open > 0.05 && <mesh position={[0, 0.71, 0]} rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[1.1, 0.7]} /><meshBasicMaterial color="#ffe9a8" transparent opacity={0.6 * open} toneMapped={false} /></mesh>}
  </group>
  <pointLight position={[2.0, 2.2, 1.6]} color="#ffb052" intensity={9} distance={9} decay={1.5} />
</group>;

// ---------- poses ----------
const point = (f: number, k = 0): Partial<Pose> => ({armR: [-1.55, 0.25, -0.1], elbowR: 0, lean: 0.06 + 0.05 * Math.sin(f / 2.5 + k), head: [Math.sin(f / 2.5 + k) * 0.12, 0, 0], expr: 'grin'});
const laugh = (f: number, k = 0): Partial<Pose> => ({armL: [-0.4, 0, 0.6], armR: [-0.4, 0, -0.6], elbowL: -1.4, elbowR: -1.4, head: [-0.2 + Math.sin(f / 2.2 + k) * 0.15, 0, 0], lift: Math.abs(Math.sin(f / 2.2 + k)) * 0.05, expr: 'grin'});
const sit: Partial<Pose> = {legL: -1.45, legR: -1.45, kneeL: 1.45, kneeR: 1.45};
const scratch = (f: number): Partial<Pose> => ({armR: [-2.9, 0, -0.35], elbowR: -1.7 + Math.sin(f / 1.6) * 0.15, expr: 'deadpan', head: [0, 0, 0.12]});
const clap = (f: number, k = 0): Partial<Pose> => ({armL: [-1.3, 0, 0.35 + 0.3 * Math.max(0, Math.sin(f / 2.4 + k))], armR: [-1.3, 0, -0.35 - 0.3 * Math.max(0, Math.sin(f / 2.4 + k))], elbowL: -0.5, elbowR: -0.5, expr: 'grin', lift: Math.max(0, Math.sin(f / 3 + k)) * 0.08});
const wave = (f: number): Partial<Pose> => ({armR: [-2.7, 0, -0.4 + Math.sin(f / 3) * 0.35], elbowR: -0.3, expr: 'happy'});
// a pair of identical twins doing the same thing
const Twins: React.FC<{look: Look; p: V3; rot?: number; gap?: number; f: number; pose?: Partial<Pose>; size?: 'adult' | 'kid'}> = ({look, p, rot = 0, gap = 0.95, f, pose = {}, size = 'adult'}) => <>
  {[-1, 1].map((s) => <Character key={s} look={look} size={size} position={[p[0] + Math.cos(rot) * gap / 2 * s, p[1], p[2] - Math.sin(rot) * gap / 2 * s]} rotation={rot} pose={{f, ...pose}} />)}
</>;

// ---------- camera ----------
type Cam = {pos: V3; look: V3; fov?: number; roll?: number};
const CamRig: React.FC<{cam: Cam; f: number; hits?: number[]; shakeAmp?: number}> = ({cam, f, hits = [], shakeAmp = 0.2}) => {
  const {camera} = useThree(); const c = camera as THREE.PerspectiveCamera; const t = f / FPS; const sh = shake(f, hits, shakeAmp);
  c.position.set(cam.pos[0] + Math.sin(t * 0.8) * 0.04 + sh.x, cam.pos[1] + Math.sin(t * 1.1) * 0.03 + sh.y, cam.pos[2]);
  c.up.set(0, 1, 0); c.lookAt(cam.look[0], cam.look[1], cam.look[2]); c.rotateZ((cam.roll ?? 0) + sh.r); c.fov = cam.fov ?? 40; c.near = 0.1; c.far = 500; c.updateProjectionMatrix(); return null;
};
type Shot = {a: number; b: number; L: (f: number) => LightSet; cam: (f: number) => Cam; target?: V3; extent?: number; hits?: number[]; scene: (f: number) => React.ReactNode; over?: (f: number) => React.ReactNode; room?: boolean};
const MORNING = mixLights(L.day, L.sunrise, 0.35);

// plaza crowd of twins (hook + ending)
const PlazaTwins: React.FC<{f: number; mode: 'hook' | 'end'}> = ({f, mode}) => {
  const sync = mode === 'end' ? clap : (ff: number, k: number) => (Math.floor(ff / 45 + k) % 2 ? wave(ff) : {expr: 'happy' as const});
  return <>
    <Twins look={GOLDIE} p={[-1.6, 0, 1.2]} rot={0.35} f={f} pose={mode === 'end' ? clap(f, 1) : {expr: 'happy', head: [0, 0.2 * Math.sin(f / 20), 0], look: [0.4, 0]}} />
    <Twins look={TWIN(0)} p={[2.4, 0, 0.6]} rot={-0.4} f={f} pose={sync(f, 0)} />
    <Twins look={TWIN(1)} p={[-4.2, 0, -1.2]} rot={0.6} f={f} pose={sync(f, 1)} />
    <Twins look={TWIN(2)} p={[4.6, 0, -2.6]} rot={-0.7} f={f} pose={sync(f, 2)} />
    <Twins look={TWIN(3)} p={[-2.6, 0, -4.6]} rot={0.3} f={f} pose={{walk: f / 14, walkAmt: 0.6, expr: 'neutral'}} />
    <Twins look={TWIN(4)} p={[1.8, 0, -5.2]} rot={-0.2} f={f} pose={sync(f, 3)} />
    <Twins look={TWIN(5)} size="kid" p={[-0.4, 0, -0.2]} rot={0.1} gap={0.8} f={f} pose={mode === 'end' ? clap(f, 2) : {expr: 'happy'}} />
  </>;
};
const KIDS = [6, 7, 2, 4];
const Bullies: React.FC<{f: number; at: V3; mode: 'idle' | 'point'}> = ({f, at, mode}) => <>
  {KIDS.map((k, i) => { const p: V3 = [at[0] + (i - 1.5) * 2.1, 0, at[2] - Math.abs(i - 1.5) * 0.5]; const rot = Math.atan2(-(i - 1.5) * 2.1, 3.2);
    return <Twins key={k} look={TWIN(k)} size="kid" p={p} rot={rot} gap={0.78} f={f} pose={mode === 'point' ? (i % 2 ? point(f, i) : laugh(f, i)) : {expr: 'neutral'}} />; })}
</>;

const SHOTS: Shot[] = [
  // A hook: you in front, twins everywhere behind you
  {a: 0, b: 162, L: () => MORNING, target: [0, 0, 0], extent: 12,
    cam: (f) => ({pos: keys3(f, [[0, [0.4, 1.9, 9.6]], [40, [0.5, 1.95, 9.9]], [100, [2.4, 5.8, 13.5]], [118, [2.2, 5.6, 13.0]], [162, [0.9, 1.7, 7.4]]], ease.inOut), look: keys3(f, [[0, [-0.2, 1.3, 1.6]], [40, [-0.2, 1.3, 1.6]], [100, [0, 0.6, -1.5]], [118, [0, 0.6, -1.5]], [162, [0.6, 1.25, 3.2]]], ease.inOut), fov: keys(f, [[0, 40], [100, 48], [162, 38]])}),
    scene: (f) => <><Town f={f} /><PlazaTwins f={f} mode="hook" />
      <Character look={YOU_LOOK} position={[0.6, 0, 3.2]} rotation={0} pose={{f, blink: f < 45 ? -1 : 0, expr: f < 118 ? 'neutral' : f < 140 ? 'deadpan' : 'smug', look: f < 118 ? [-0.5, 0] : [0, 0], armL: f > 136 ? [-0.3, 0, 0.8] : undefined, armR: f > 136 ? [-0.3, 0, -0.8] : undefined, elbowL: f > 136 ? -0.6 : undefined, elbowR: f > 136 ? -0.6 : undefined}} />
      <Motes f={f} center={[0, 2.5, 1]} spread={[10, 4, 8]} opacity={0.5} /></>,
    over: (f) => <><Label text="YOU" x={600} y={330} from={0} to={60} arrow="down" /><Stamp text="NO TWIN" x={540} y={520} from={132} to={160} rot={-5} size={80} bg="#ffd6d0" /></>},
  // B1 two farmers
  {a: 162, b: 187, L: () => MORNING, target: [-6, 0, 4], extent: 8,
    cam: (f) => ({pos: keys3(f, [[162, [-5.6, 2.0, 11.6]], [187, [-5.5, 1.9, 11.0]]]), look: [-6, 1.0, 5], fov: 42}),
    scene: (f) => <><Town f={f} /><Twins look={{outfit: 'farmer', hat: true, seed: 90}} p={[-6, 0, 5]} rot={0} gap={1.4} f={f} pose={{lean: 0.2 + 0.15 * Math.sin(f / 3), armL: [-0.9 - 0.6 * Math.sin(f / 3), 0, 0.15], armR: [-0.9 - 0.6 * Math.sin(f / 3), 0, -0.15], expr: 'happy', holding: <group rotation={[Math.PI / 2, 0, 0]}><Block size={[0.07, 1.3, 0.07]} position={[0, 0.3, 0]} material={toon('#ffffff', TEX.log())} ink={0.015} /></group>}} /></>},
  // B2 two mayors
  {a: 187, b: 211, L: () => MORNING, target: [0, 0, -12], extent: 8,
    cam: (f) => ({pos: keys3(f, [[187, [0.3, 1.8, -6.0]], [211, [0.3, 1.8, -6.6]]]), look: [0, 1.3, -12.4], fov: 42}),
    scene: (f) => <><Town f={f} /><Twins look={{outfit: 'librarian', glasses: true, shirt: '#8a2f3b', seed: 91}} p={[0, 0, -12.4]} rot={0} gap={1.3} f={f} pose={wave(f)} /></>},
  // B3 two dogs
  {a: 211, b: 245, L: () => MORNING, target: [3, 0, 4], extent: 6,
    cam: (f) => ({pos: keys3(f, [[211, [3.0, 1.4, 8.8]], [245, [3.0, 1.3, 8.2]]]), look: [3, 0.5, 4], fov: 40}),
    scene: (f) => <><Town f={f} />{[-1, 1].map((s) => <Dog key={s} position={[3 + s * 0.42, 0, 4]} rotation={0} f={f} />)}</>,
    over: (f) => <Stamp text="x2" x={540} y={520} from={218} to={243} rot={6} size={90} />},
  // C1 school: you walk in alone
  {a: 245, b: 300, L: () => MORNING, target: [0, 0, -12], extent: 10,
    cam: (f) => ({pos: keys3(f, [[245, [4.8, 2.6, -3.2]], [300, [3.6, 2.2, -4.4]]]), look: keys3(f, [[245, [0, 1.2, -11]], [300, [0.6, 1.0, -10]]]), fov: 46}),
    scene: (f) => <><Town f={f} /><Bullies f={f} at={[0, 0, -12.5]} mode="idle" />
      <Twins look={GOLDIE} p={[-4.6, 0, -10.6]} rot={0.5} gap={0.95} f={f} pose={{expr: 'neutral'}} />
      <Character look={YOU_LOOK} position={[keys(f, [[245, 2.6], [300, 1.0]]), 0, keys(f, [[245, -6.6], [300, -8.6]])]} rotation={Math.PI + 0.65} pose={{f, walk: f / 14, walkAmt: f < 296 ? 1 : 0, expr: 'neutral'}} /></>},
  // C2 where's your other half?
  {a: 300, b: 357, L: () => MORNING, target: [0, 0, -11], extent: 8,
    cam: (f) => ({pos: keys3(f, [[300, [3.4, 4.4, -3.6]], [357, [3.0, 4.1, -4.2]]]), look: [-0.4, 0.8, -10.6], fov: 50}),
    scene: (f) => <><Town f={f} /><Bullies f={f} at={[0, 0, -12.5]} mode={f > 306 ? 'point' : 'idle'} />
      <Twins look={GOLDIE} p={[-2.6, 0, -10.4]} rot={0.6} gap={0.95} f={f} pose={{expr: f > 320 ? 'scared' : 'neutral'}} />
      <Character look={YOU_LOOK} position={[1.0, 0, -8.6]} rotation={Math.PI - 0.2} pose={{f, expr: 'scared', head: [0.25, 0, 0], armL: [0.1, 0, 0.05], armR: [0.1, 0, -0.05]}} /></>,
    over: (f) => <Label text="(not laughing)" x={200} y={700} from={322} to={355} arrow="down" size={50} rot={-6} />},
  // D new kid moves in (carrying a box)
  {a: 357, b: 450, L: () => MORNING, target: [2, 0, -6], extent: 10,
    cam: (f) => f < 407 ? (() => { const z = keys(f, [[357, -3.4], [405, -7.0]]); return {pos: [3.9, 1.75, z - 4.2] as V3, look: [2.3, 1.1, z] as V3, fov: 44}; })()
      : {pos: keys3(f, [[407, [2.5, 1.7, -1.4]], [450, [2.4, 1.65, -2.0]]]), look: [2.2, 1.15, -7.2], fov: 40},
    scene: (f) => { const walking = f < 405; const z = keys(f, [[357, -3.4], [405, -7.0]]);
      return <><Town f={f} /><Bullies f={f} at={[0, 0, -12.5]} mode="idle" />
        <Character look={NEWKID} position={[2.3, 0, z]} rotation={f > 405 ? Math.sin((f - 410) / 8) * 0.6 * clamp((f - 405) / 6) : Math.PI} pose={{f, walk: f / 13, walkAmt: walking ? 1 : 0, expr: f < 407 ? 'happy' : 'wonder', look: f > 410 ? [Math.sin((f - 410) / 8) * 0.8, 0] : [0, 0], armL: f < 430 ? [-1.1, 0, 0.25] : undefined, armR: f < 430 ? [-1.1, 0, -0.25] : undefined, holding: f < 430 ? <Block size={[0.7, 0.55, 0.55]} position={[0.32, -0.05, 0.25]} material={toon('#c9a26a')} ink={0.025} /> : undefined}} /></>; },
    over: (f) => <><Label text="new kid" x={560} y={290} from={366} to={404} arrow="down" size={76} /><Stamp text="NO TWIN" x={540} y={470} from={415} to={448} rot={5} size={72} bg="#ffd6d0" /></>},
  // E now they laugh at both
  {a: 450, b: 511, L: () => MORNING, target: [1.5, 0, -9], extent: 9,
    cam: (f) => ({pos: keys3(f, [[450, [1.1, 1.8, -2.4]], [511, [1.0, 1.75, -3.2]]]), look: [0.8, 1.15, -9.6], fov: 44}),
    scene: (f) => <><Town f={f} /><Bullies f={f} at={[0, 0, -12.5]} mode="point" />
      <Twins look={GOLDIE} p={[-2.6, 0, -10.4]} rot={0.6} gap={0.95} f={f} pose={{expr: 'scared'}} />
      <Character look={YOU_LOOK} position={[0.3, 0, -8.2]} rotation={f > 478 ? 0.7 : 0.1} pose={{f, expr: f > 478 ? 'wonder' : 'scared', look: f > 478 ? [0.8, 0] : [0, 0]}} />
      <Character look={NEWKID} position={[1.7, 0, -8.0]} rotation={f > 478 ? -0.7 : -0.1} pose={{f, expr: f > 478 ? 'wonder' : 'scared', look: f > 478 ? [-0.8, 0] : [0, 0]}} /></>},
  // F sit together, he shows a photo
  {a: 511, b: 601, L: () => mixLights(L.day, L.sunrise, 0.6), target: BENCH, extent: 6,
    cam: (f) => ({pos: keys3(f, [[511, [BENCH[0] - 0.4, 1.8, BENCH[2] + 6.4]], [601, [BENCH[0] - 0.2, 1.5, BENCH[2] + 4.6]]]), look: [BENCH[0], 1.0, BENCH[2]], fov: 40}),
    scene: (f) => { const show = keys(f, [[551, 0], [566, 1]], ease.backOut);
      return <><Town f={f} />
        <Character look={YOU_LOOK} position={[BENCH[0] - 0.55, -0.02, BENCH[2] + 0.05]} rotation={0.12} pose={{f, ...sit, expr: f > 566 ? 'wonder' : 'neutral', look: f > 556 ? [0.7, -0.3] : [0.3, 0], head: [0, f > 556 ? 0.35 : 0.1, 0]}} />
        <Character look={NEWKID} position={[BENCH[0] + 0.55, -0.02, BENCH[2] + 0.05]} rotation={-0.12} pose={{f, ...sit, expr: 'neutral', look: [-0.5, -0.3], armR: [-1.1 * show - 0.1, 0, -0.1], elbowR: -0.4 * show, holding: show > 0.05 ? <mesh rotation={[0.5, 0.3, 0]} scale={show}><planeGeometry args={[0.36, 0.28]} /><meshBasicMaterial color="#fbf7ee" side={THREE.DoubleSide} /></mesh> : undefined}} /></>; }},
  // G photo insert (left half)
  {a: 601, b: 694, L: () => mixLights(L.day, L.sunrise, 0.6), target: BENCH, extent: 6,
    cam: (f) => ({pos: [BENCH[0] + 0.2, 1.4, BENCH[2] + 4.2], look: [BENCH[0] + 0.2, 0.95, BENCH[2]], fov: 38}),
    scene: (f) => <><Town f={f} />
      <Character look={YOU_LOOK} position={[BENCH[0] - 0.55, -0.02, BENCH[2] + 0.05]} rotation={0.12} pose={{f, ...sit, expr: 'wonder', look: [0.7, -0.3], head: [0, 0.35, 0]}} />
      <Character look={NEWKID} position={[BENCH[0] + 0.55, -0.02, BENCH[2] + 0.05]} rotation={-0.12} pose={{f, ...sit, expr: 'neutral', look: [-0.5, -0.3], armR: [-1.2, 0, -0.1], elbowR: -0.4}} /></>,
    over: () => <><div style={{position: 'absolute', inset: 0, background: 'rgba(10,6,20,.45)'}} /><TornPhoto from={603} to={692} show="left" edgeGlow={1} y={720} /></>},
  // H he has never met his twin
  {a: 694, b: 757, L: () => mixLights(L.day, L.sunrise, 0.7), target: BENCH, extent: 6,
    cam: (f) => ({pos: keys3(f, [[694, [BENCH[0] + 1.2, 1.5, BENCH[2] + 4.4]], [757, [BENCH[0] + 1.0, 1.45, BENCH[2] + 3.8]]]), look: [BENCH[0] + 0.45, 1.25, BENCH[2]], fov: 38}),
    scene: (f) => <><Town f={f} />
      <Character look={YOU_LOOK} position={[BENCH[0] - 0.55, -0.02, BENCH[2] + 0.05]} rotation={0.12} pose={{f, ...sit, expr: 'neutral', look: [0.7, 0], head: [0, 0.35, 0]}} />
      <Character look={NEWKID} position={[BENCH[0] + 0.55, -0.02, BENCH[2] + 0.05]} rotation={-0.12} pose={{f, ...sit, expr: 'sleepy', look: [0, -0.8], head: [0.3, 0, 0]}} /></>},
  // I night: the old box
  {a: 757, b: 907, L: () => L.interior, room: true, target: ROOM, extent: 6,
    cam: (f) => f < 822 ? {pos: keys3(f, [[757, [ROOM[0] + 5.6, 2.6, 1.6]], [822, [ROOM[0] + 5.0, 2.5, 1.4]]]), look: [ROOM[0] + 0.1, 0.9, 0.7], fov: 40}
      : {pos: keys3(f, [[822, [ROOM[0] + 4.8, 3.4, 1.0]], [907, [ROOM[0] + 4.2, 3.4, 0.9]]]), look: [ROOM[0] + 0.2, 0.6, 0.5], fov: 40},
    scene: (f) => { const open = keys(f, [[790, 0], [812, 1]], ease.out);
      return <><Room f={f} open={open} />
        <Character look={YOU_LOOK} position={[ROOM[0] + 0.2, 0, 1.3]} rotation={Math.PI} pose={{f, expr: f < 790 ? 'neutral' : 'wonder', lean: 0.35, kneeL: 0.5, kneeR: 0.5, armL: [-1.0, 0, 0.2], armR: [-1.0, 0, -0.2], look: [0, -0.6]}} />
        {open > 0.5 && <Motes f={f} center={[ROOM[0] + 0.2, 1.2, 0.3]} spread={[1.2, 1.2, 1]} n={22} color="#ffe9a8" size={0.05} />}</>; },
    over: () => <TornPhoto from={866} to={905} show="right" edgeGlow={1} y={760} />},
  // J the tear fits perfectly
  {a: 907, b: 972, L: () => mixLights(L.day, L.sunrise, 0.4), target: BENCH, extent: 6, hits: [925], 
    cam: (f) => ({pos: [BENCH[0], 1.7, BENCH[2] + 6.6], look: [BENCH[0], 1.3, BENCH[2] + 1.0], fov: 40}),
    scene: (f) => <><Town f={f} />
      <Character look={YOU_LOOK} position={[BENCH[0] - 0.6, 0, BENCH[2] + 1.0]} rotation={0.5} pose={{f, expr: f < 950 ? 'wonder' : 'surprised', armR: [-1.3, 0, -0.1]}} />
      <Character look={NEWKID} position={[BENCH[0] + 0.6, 0, BENCH[2] + 1.0]} rotation={-0.5} pose={{f, expr: f < 950 ? 'wonder' : 'surprised', armL: [-1.3, 0, 0.1]}} /></>,
    over: (f) => <><div style={{position: 'absolute', inset: 0, background: `rgba(10,6,20,${f < 948 ? 0.45 : 0.45 * clamp((962 - f) / 14)})`}} /><TornPhoto from={907} to={962} show="both" joinAt={918} y={720} /><Flash at={[934]} len={8} max={0.5} /></>},
  // K never alone — same face? no. same moves: yes.
  {a: 972, b: 1095, L: () => MORNING, target: [0, 0, 1], extent: 12,
    cam: (f) => ({pos: keys3(f, [[972, [0.4, 2.1, 9.8]], [1095, [0.5, 2.0, 8.8]]]), look: [0.4, 1.3, 2.2], fov: 42}),
    scene: (f) => <><Town f={f} /><PlazaTwins f={f} mode="hook" />
      {[[-0.15, YOU_LOOK], [1.15, NEWKID]].map(([x, lk], i) => <Character key={i} look={lk as Look} position={[x as number, 0, 3.0]} rotation={i ? -0.25 : 0.25} pose={{f, ...(f > 1048 && f < 1090 ? scratch(f) : {expr: f < 1000 ? 'happy' : 'grin'}), blink: f >= 1018 && f < 1024 ? 1 : 0, look: f < 1040 ? [i ? -0.7 : 0.7, 0] : [0, 0]}} />)}</>,
    over: (f) => <Label text="(in sync)" x={540} y={470} from={1052} to={1092} arrow="none" size={70} rot={-4} />},
  // L where's your other half? right here.
  {a: 1095, b: 1200, L: () => MORNING, target: [0, 0, 1], extent: 12,
    cam: (f) => ({pos: keys3(f, [[1095, [0.5, 2.0, 8.6]], [1150, [0.55, 2.05, 9.2]], [1200, [0.6, 2.2, 10.4]]]), look: [0.4, 1.3, 1.8], fov: 44}),
    scene: (f) => <><Town f={f} /><PlazaTwins f={f} mode={f > 1150 ? 'end' : 'hook'} />
      {[[-0.15, YOU_LOOK], [1.15, NEWKID]].map(([x, lk], i) => <Character key={i} look={lk as Look} position={[x as number, 0, 3.0]} rotation={f > 1138 ? (i ? -0.9 : 0.9) : (i ? -0.25 : 0.25)}
        pose={{f, expr: f < 1138 ? 'smug' : 'grin', ...(f > 1138 ? {armR: [-1.5, 0, i ? -0.1 : -0.1], elbowR: 0} : {})}} />)}</>,
    over: (f) => <Stamp text="TWINS" sub="(not identical)" x={540} y={470} from={1150} to={1199} rot={-4} size={86} bg="#ffd35a" />},
];

export const TwinsFilm: React.FC<{captions?: boolean; audio?: boolean}> = ({captions = true, audio = true}) => {
  const f = useCurrentFrame(); const {width, height} = useVideoConfig();
  const shot = SHOTS.find((s) => f >= s.a && f < s.b) ?? SHOTS[SHOTS.length - 1];
  const Lt = shot.L(f);
  return <AbsoluteFill style={{background: '#000'}}>
    <style>{FONT_CSS}</style>
    <ThreeCanvas width={width} height={height} shadows gl={{antialias: true, toneMapping: THREE.ACESFilmicToneMapping, outputColorSpace: THREE.SRGBColorSpace}} camera={{fov: 40, position: [0, 2, 10]}}>
      <CamRig cam={shot.cam(f)} f={f} hits={shot.hits} />
      <Sky L={Lt} />
      <Lighting L={Lt} target={shot.target ?? [0, 0, 0]} extent={shot.extent ?? 14} />
      {shot.scene(f)}
      {!shot.room && <Clouds f={f} y={22} n={8} />}
    </ThreeCanvas>
    <Grade vignette={shot.room ? 0.7 : 0.42} />
    {shot.over?.(f)}
    {captions && <Captions words={WORDS} emphasis={['THIS', 'TOWN', 'TWIN', 'YOU', 'HALF', 'PHOTO', 'PERFECTLY', 'ALONE', 'HERE']} />}
    {audio && <Audio src={staticFile('audio/twins_mix.wav')} />}
  </AbsoluteFill>;
};
