import * as THREE from 'three';
import React from 'react';
import {AbsoluteFill, Audio, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import {FPS, V3, keys, keys3, ease, inv, clamp, lerp, spring01, shake, rng, noise1} from '../../lib/core';
import {Block, toon, TEX} from '../../lib/toon';
import {Character, Look, Pose} from '../../lib/Character';
import {LIGHTS, mixLights, Sky, Lighting, Ground, makeTerrain, House, Well, Tree, Fence, Carrot, CropRow, Lantern, Crib, Gem, Book, Lectern, Clouds, LightSet} from '../../lib/World';
import {Gloomling, ClayGuardian, Cursor, Motes, Poof} from '../../lib/Creatures';
import {Captions, Label, SystemMessage, Stamp, Flash, Grade, FONT_CSS, Word} from '../../lib/Overlays';
import wordsData from './words.json';

const WORDS = (wordsData as any).words as Word[];
const terrain = makeTerrain(3, 13);
const FARM = (x: number, z: number) => x >= -4 && x <= 4 && z >= 6 && z <= 11;
const HOME: V3 = [-8, 0, -7];
const HOUSES: {p: V3; r: number}[] = [{p: HOME, r: 0}, {p: [0, 0, -11], r: 0}, {p: [8, 0, -7], r: 0}, {p: [-11, 0, 4], r: Math.PI / 2}, {p: [11, 0, 3], r: -Math.PI / 2}, {p: [7, 0, 14], r: Math.PI}];
const TREES: V3[] = (() => { const R = rng(11); const out: V3[] = []; for (let i = 0; i < 26; i++) { const a = (i / 26) * Math.PI * 2 + R() * 0.2, r = 17 + R() * 6; const x = Math.cos(a) * r, z = Math.sin(a) * r; out.push([x, terrain.heightAt(Math.round(x), Math.round(z)), z]); } return out; })();
const ME = {outfit: 'farmer', sprout: true, hat: true, seed: 7} as Look;
const COUSIN = (seed: number): Look => ({outfit: 'villager', seed, shirt: ['#c9a36b', '#b98d5a', '#d4b07a'][seed % 3]});

// ---------------- camera ----------------
type Cam = {pos: V3; look: V3; fov?: number; roll?: number};
const CamRig: React.FC<{cam: Cam; f: number; hits?: number[]; shakeAmp?: number}> = ({cam, f, hits = [], shakeAmp = 0.25}) => {
  const {camera} = useThree(); const c = camera as THREE.PerspectiveCamera; const t = f / FPS;
  const sh = shake(f, hits, shakeAmp);
  const drift: V3 = [Math.sin(t * 0.8) * 0.04 + Math.sin(t * 1.9 + 0.7) * 0.02, Math.sin(t * 1.1) * 0.03, 0];
  c.position.set(cam.pos[0] + drift[0] + sh.x, cam.pos[1] + drift[1] + sh.y, cam.pos[2]);
  c.up.set(0, 1, 0); c.lookAt(cam.look[0] + sh.x * 0.5, cam.look[1] + sh.y * 0.5, cam.look[2]);
  c.rotateZ((cam.roll ?? 0) + sh.r); c.fov = cam.fov ?? 38; c.near = 0.1; c.far = 500; c.updateProjectionMatrix();
  return null;
};

// ---------------- reusable village set ----------------
const Hoe: React.FC = () => <group rotation={[Math.PI / 2, 0, 0]}><Block size={[0.07, 1.3, 0.07]} position={[0, 0.3, 0]} material={toon('#ffffff', TEX.log())} ink={0.015} /><Block size={[0.32, 0.1, 0.1]} position={[0.12, 0.92, 0]} material={toon('#8d9aa3')} ink={0.015} /></group>;
const Village: React.FC<{f: number; lanterns?: number; lit?: number; crops?: boolean; doorOpen?: number; hide?: number[]; well?: boolean; fences?: boolean}> = ({f, lanterns = 0, lit = 0, crops = true, doorOpen = 0, hide = [], well = true, fences = true}) => <>
  <Ground terrain={terrain} farm={FARM} size={30} />
  {HOUSES.map((h, i) => !hide.includes(i) && <House key={i} position={h.p} rotation={h.r} lit={lit} door={i === 0 ? doorOpen : 0} />)}
  {well && <Well position={[0, 0, 0]} />}
  {TREES.map((p, i) => <Tree key={i} position={p} f={f} seed={i} s={0.9 + (i % 3) * 0.15} />)}
  {fences && <><Fence from={[-5, 5.5]} to={[5, 5.5]} /><Fence from={[-5, 11.5]} to={[5, 11.5]} /></>}
  {crops && [6, 7, 9, 10, 11].map((z) => <CropRow key={z} x0={-4} x1={4} z={z} f={f} />)}
  {[[-6.5, 0, 5.5], [3.5, 0, 2.5], [-8.5, 0, 2.5]].map((p, i) => <Lantern key={i} position={p as V3} on={lanterns} f={f} />)}
</>;

// ---------------- shots ----------------
type Shot = {a: number; b: number; L: (f: number) => LightSet; cam: (f: number) => Cam; hits?: number[]; shakeAmp?: number; scene: (f: number) => React.ReactNode; over?: (f: number) => React.ReactNode; target?: V3; extent?: number};
const L = LIGHTS;

const babyPose = (f: number, extra: Partial<Pose> = {}): Pose => ({f, armL: [-0.4 + Math.sin(f / 9) * 0.3, 0, 0.5], armR: [-0.4 + Math.sin(f / 9 + 2) * 0.3, 0, -0.5], legL: -1.3, legR: -1.3, expr: 'wonder', ...extra});
const CRIB: V3 = [3, 0, -4];

const SHOTS: Shot[] = [
  // A1 hook: baby in crib under a strange light
  {a: 0, b: 78, L: () => L.dawn, target: CRIB, extent: 8,
    cam: (f) => ({pos: keys3(f, [[0, [3.3, 2.5, -0.9]], [40, [3.25, 2.7, -0.5]], [78, [3.9, 4.0, 1.4]]], ease.inOut), look: keys3(f, [[0, [3, 1.15, -4]], [78, [3, 1.0, -4.5]]]), fov: keys(f, [[0, 36], [78, 44]]), roll: -0.03}),
    scene: (f) => <>
      <Village f={f} />
      <Crib position={CRIB} />
      <Character look={{outfit: 'baby', sprout: true, seed: 7}} size="baby" position={[CRIB[0], 0.75, CRIB[2] - 0.05]} rotation={0} pose={babyPose(f, {look: [Math.sin(f / 14) * 0.6, 0.8], head: [-0.25 + Math.sin(f / 20) * 0.05, Math.sin(f / 17) * 0.2, 0], expr: f < 25 ? 'wonder' : 'happy', blink: f < 40 ? -1 : 0})} />
      <pointLight position={[CRIB[0], 5, CRIB[2] + 1]} color="#bff2ff" intensity={18 + 6 * Math.sin(f / 5)} distance={10} decay={1.4} />
      <Motes f={f} center={[CRIB[0], 2, CRIB[2]]} spread={[4, 3, 3]} color="#d8f6ff" />
    </>,
    over: (f) => <><Label text="YOU" x={540} y={560} from={6} to={76} arrow="down" />
      <Label text="(NPC)" x={790} y={720} from={26} to={76} arrow="none" rot={8} size={52} color="#9ff0ff" /></>},
  // A2 job roulette above head
  {a: 78, b: 142, L: () => L.dawn, target: CRIB, extent: 8,
    cam: (f) => ({pos: keys3(f, [[78, [3, 2.3, 1.6]], [142, [3, 2.3, 0.9]]]), look: keys3(f, [[78, [3, 1.9, -4]], [142, [3, 2.0, -4]]]), fov: 40}),
    scene: (f) => { const sp = keys(f, [[78, 0], [126, 7.5]], ease.out); const items = 4;
      return <>
        <Village f={f} />
        <Crib position={CRIB} />
        <Character look={{outfit: 'baby', sprout: true, seed: 7}} size="baby" position={[CRIB[0], 0.75, CRIB[2] - 0.05]} pose={babyPose(f, {look: [Math.sin(sp * Math.PI * 2 / items) * 0.8, 1], head: [-0.35, 0, 0], expr: f > 118 ? 'surprised' : 'wonder'})} />
        <group position={[CRIB[0], 2.55, CRIB[2]]} scale={0.6 * spring01(f, 80, 12, 200)}>
          {Array.from({length: items}).map((_, i) => { const a = ((i / items) + sp / items * 1) * Math.PI * 2; const x = Math.sin(a) * 1.0, z = Math.cos(a) * 0.5; const front = (z + 0.5);
            const o = [<Carrot key="c" s={1.1} />, <Book key="b" open={0.3} color="#6a4c9c" />, <Gem key="g" s={1.3} spin={f / 10} />, <Hoe key="h" />][i];
            return <group key={i} position={[x, 0, z]} scale={0.7 + front * 0.4} rotation={[0, f / 12, 0]}>{o}</group>; })}
        </group>
        <pointLight position={[CRIB[0], 4, CRIB[2] + 1]} color="#bff2ff" intensity={16} distance={10} decay={1.4} />
        <Motes f={f} center={[CRIB[0], 2.2, CRIB[2]]} spread={[4, 3, 3]} color="#d8f6ff" />
      </>; },
    over: (f) => <Stamp text="JOB: ???" x={540} y={1530} from={92} to={140} rot={-5} size={70} />},
  // A3 tilt up: someone up there
  {a: 142, b: 202, L: () => L.dawn, target: CRIB, extent: 10,
    cam: (f) => ({pos: keys3(f, [[142, [3, 1.2, 1.5]], [202, [3, 0.9, 3.2]]]), look: keys3(f, [[142, [3, 1.5, -4]], [202, [3, 9.5, -8]]], ease.inOut), fov: keys(f, [[142, 44], [202, 50]])}),
    scene: (f) => <>
      <Village f={f} />
      <Crib position={CRIB} />
      <Character look={{outfit: 'baby', sprout: true, seed: 7}} size="baby" position={[CRIB[0], 0.75, CRIB[2] - 0.05]} pose={babyPose(f, {look: [0, 1], head: [-0.6, 0, 0], expr: 'surprised'})} />
      <Cursor position={keys3(f, [[142, [5.5, 15, -12]], [202, [3.6, 11.2, -9]]], ease.out)} s={1.9} f={f} rotation={[0.25, 0.1, 0.25]} glowAmt={1.3} />
      <pointLight position={[3.6, 10, -8]} color="#bff2ff" intensity={30} distance={20} decay={1.2} />
      <Clouds f={f} y={14} n={12} />
    </>},
  // B1 village aerial
  {a: 202, b: 282, L: () => L.day, target: [0, 0, 0], extent: 22,
    cam: (f) => ({pos: keys3(f, [[202, [14, 13, 22]], [282, [-6, 10, 20]]], ease.inOut), look: keys3(f, [[202, [0, 0, -2]], [282, [-1, 0, -3]]]), fov: 44}),
    scene: (f) => <>
      <Village f={f} />
      {[0, 1, 2, 3, 4, 5, 6, 7].map((i) => { const R = rng(i + 40); const a = R() * 6.28 + f * 0.004 * (i % 2 ? 1 : -1); const r = 3 + R() * 4; const ph = f / 16 + i;
        return <Character key={i} look={COUSIN(i)} position={[Math.cos(a) * r, 0, Math.sin(a) * r + 1]} rotation={-a + (i % 2 ? Math.PI : 0)} pose={{f, walk: ph / 2, walkAmt: 1}} />; })}
      <Clouds f={f} y={20} />
    </>,
    over: (f) => <>{[0, 1, 2, 3, 4, 5].map((i) => { const xy = [[300, 830], [520, 690], [770, 790], [170, 1010], [910, 1020], [690, 1240]][i];
      return <Label key={i} text={String(i + 1)} x={xy[0]} y={xy[1]} from={238 + i * 3} to={280} arrow="none" size={70} rot={(i % 2 ? 6 : -6)} />; })}
      <Label text="ONE WELL" x={540} y={1060} from={258} to={280} arrow="up" size={58} color="#9ff0ff" /></>},
  // B2 cousins line-up
  {a: 282, b: 338, L: () => L.day, target: [0, 0, 2], extent: 10,
    cam: (f) => ({pos: keys3(f, [[282, [-1.3, 1.35, 9.2]], [338, [0.2, 1.3, 8.4]]]), look: keys3(f, [[282, [-0.5, 0.95, 2.2]], [338, [0.3, 1.0, 2.6]]]), fov: 50}),
    scene: (f) => <>
      <Village f={f} well={false} crops={false} fences={false} />
      {Array.from({length: 13}).map((_, i) => { const x = (i - 6) * 0.95, z = 2.5 - Math.abs(i - 6) * 0.25 - (i === 6 ? -0.6 : 0); const me = i === 6;
        const turn = keys(f, [[300 + Math.abs(i - 6) * 1.5, 0], [308 + Math.abs(i - 6) * 1.5, 1]], ease.backOut);
        return <Character key={i} size="kid" look={me ? {outfit: 'villager', sprout: true, seed: 7} : COUSIN(3 + i * 0)} position={[x, 0, z]} rotation={lerp(i < 6 ? 0.9 : -0.9, 0, turn) * (me ? 0 : 1)}
          pose={{f: me ? f : 300, expr: f >= 318 ? 'grin' : 'neutral', blink: f >= 318 && f < 324 ? 1 : 0, look: [0, 0], head: [0, 0, Math.sin(f / 10 + i) * 0.03]}} />; })}
    </>,
    over: (f) => <><Label text="YOU" x={555} y={540} from={290} to={336} arrow="down" /><Label text="cousins #1-40" x={240} y={1500} from={287} to={336} arrow="up" size={50} rot={-4} /></>},
  // C1 age eight: farmer
  {a: 338, b: 388, L: () => L.day, target: [0, 0, 8], extent: 8,
    cam: (f) => ({pos: keys3(f, [[338, [2.4, 1.6, 13.6]], [388, [1.6, 1.4, 12.4]]]), look: keys3(f, [[338, [0, 1.0, 8.4]], [388, [0, 0.95, 8.4]]]), fov: 40}),
    scene: (f) => { const hatY = keys(f, [[344, 3.5], [354, 0]], ease.in); const hoeS = spring01(f, 364, 11, 240);
      return <>
        <Village f={f} />
        <Character size="kid" look={{...ME, hat: f >= 354}} position={[0, 0, 8.6]} rotation={0.25}
          pose={{f, expr: f < 364 ? 'surprised' : 'happy', look: f < 354 ? [0, 1] : [0.3, 0], squash: f >= 354 && f < 360 ? 0.6 : 0, armR: f >= 364 ? [-0.9, 0, -0.2] : undefined, holding: f >= 364 ? <group scale={hoeS}><Hoe /></group> : undefined}} />
        {f < 354 && <group position={[0, 0.3 + hatY + 1.4, 8.6]} rotation={[0.2, f / 6, 0.1]}><Block size={[1.0, 0.05, 1.0]} material={toon('#ffffff', TEX.straw())} /><Block size={[0.62, 0.2, 0.62]} position={[0, 0.12, 0]} material={toon('#ffffff', TEX.straw())} /></group>}
      </>; },
    over: (f) => <><Stamp text="AGE 8" x={260} y={560} from={344} to={386} rot={-7} size={66} /><Stamp text="FARMER" sub="(assigned)" x={760} y={1540} from={364} to={386} rot={5} /></>},
  // C2 Same carrot. Every. Single. Day.  (match cuts; the farmer ages)
  {a: 388, b: 470, L: (f) => f < 416 ? L.day : f < 430 ? mixLights(L.day, L.sunrise, 0.7) : f < 442 ? L.dusk : mixLights(L.dusk, L.day, 0.4), target: [0, 0, 8], extent: 7,
    cam: (f) => { const base = f < 416 ? 388 : f < 430 ? 416 : f < 442 ? 430 : 442; const k = (f - base) / 30;
      return {pos: [1.1 - k * 0.2, 1.3 + k * 0.05, 12.6 - k * 0.4], look: [0, 0.95, 8.3], fov: 38, roll: base === 430 ? 0.04 : base === 416 ? -0.04 : 0}; },
    hits: [400, 416, 430, 442], shakeAmp: 0.05,
    scene: (f) => { const base = f < 416 ? 400 : f < 430 ? 416 : f < 442 ? 430 : 442; const size = f < 416 ? 'kid' : f < 430 ? 'kid' : 'adult'; const pull = keys(f, [[base - 2, 0], [base + 4, 1]], ease.backOut);
      const H = size === 'kid' ? 0.75 : 1.05;
      return <>
        <Village f={f} />
        <Character size={size as any} look={ME} position={[0, 0, 8.55]} rotation={0}
          pose={{f, lean: 0.25 - pull * 0.15, armL: [-0.9 - pull * 1.6, 0, 0.15], armR: [-0.9 - pull * 1.6, 0, -0.15], elbowL: -0.3, elbowR: -0.3, kneeL: 0.25, kneeR: 0.25, expr: f < 442 ? 'happy' : 'grin', look: [0, -0.4]}} />
        <Carrot position={[0, lerp(-0.1, H + 0.55, pull), 8.0]} s={1.25} rot={[0, f / 20, (1 - pull) * 0.2]} />
        <Poof f={f} f0={base} origin={[0, 0.1, 8]} color="#8c5f3c" color2="#a07048" n={14} power={1.2} life={14} seed={base} />
      </>; },
    over: (f) => <><Stamp text="DAY 1" x={790} y={520} from={398} to={415} rot={6} size={64} /><Stamp text="DAY 2" x={790} y={520} from={416} to={429} rot={-5} size={64} />
      <Stamp text="DAY 3" x={790} y={520} from={430} to={441} rot={4} size={64} /><Stamp text="DAY 4,380" x={760} y={520} from={442} to={468} rot={-4} size={64} bg="#ffd35a" /></>},
  // D1 the sun goes down
  {a: 470, b: 528, L: (f) => f < 492 ? mixLights(L.day, L.dusk, inv(470, 492, f)) : mixLights(L.dusk, L.night, inv(492, 518, f)), target: [0, 0, 6], extent: 16,
    cam: (f) => ({pos: keys3(f, [[470, [4.2, 3.0, 14.2]], [528, [3.4, 2.4, 13.2]]]), look: keys3(f, [[470, [-1, 2.2, 4]], [528, [-0.5, 1.6, 5]]]), fov: 48}),
    scene: (f) => <>
      <Village f={f} lanterns={clamp((f - 503) / 6)} lit={clamp((f - 505) / 8)} />
      <Character look={ME} position={[0, 0, 8.4]} rotation={keys(f, [[470, 0.5], [490, -2.4]])} pose={{f, expr: f < 500 ? 'neutral' : 'scared', look: [0.6, 0.2], head: [-0.15, 0, 0], holding: <Hoe />, armR: [-0.4, 0, -0.1]}} />
    </>},
  // D2 Gloomlings crawl out of the treeline
  {a: 528, b: 588, L: () => L.night, target: [4, 0, -16], extent: 12,
    cam: (f) => ({pos: keys3(f, [[528, [4.2, 2.0, -9.6]], [588, [4.0, 1.85, -10.4]]]), look: keys3(f, [[528, [4.6, 1.5, -17]], [588, [4.6, 1.3, -15]]]), fov: 44, roll: 0.05}),
    scene: (f) => <>
      <Village f={f} lanterns={1} lit={1} />
      {[[2.2, -18.5, 0], [4.6, -19.5, 7], [7.0, -18.0, 13], [3.6, -21, 19], [6.2, -21.5, 25]].map(([x, z, d], i) => {
        const go = clamp((f - 535 - d) / 40); const zz = z + 2.2 + go * 2.6;
        return <Gloomling key={i} position={[x, terrain.heightAt(Math.round(x), Math.round(zz)), zz]} f={f} seed={i + 1} crawl={go * 2.5} s={0.95 + (i % 2) * 0.15} alert={f > 560 ? 1 : 0} />; })}
      <pointLight position={[4.6, 3, -13]} color="#8a7dff" intensity={10} distance={14} decay={1.3} />
      <Motes f={f} center={[4.6, 1.5, -15]} spread={[10, 3, 8]} color="#c79bff" opacity={0.6} />
    </>},
  // D3 your door is made of wood (interior)
  {a: 588, b: 652, L: () => L.interior, target: [100, 0, 0], extent: 6, hits: [632, 643], shakeAmp: 0.09,
    cam: (f) => ({pos: keys3(f, [[588, [100.3, 1.35, 3.6]], [652, [100.15, 1.3, 2.9]]]), look: [100, 1.25, 0], fov: 40}),
    scene: (f) => { const thump = Math.max(0, 1 - (f - 632) / 6) * (f >= 632 ? 1 : 0) + Math.max(0, 1 - (f - 643) / 6) * (f >= 643 ? 1 : 0);
      return <group>
        <group position={[100, 0, 0]}>
          <Block size={[8, 0.2, 8]} position={[0, -0.1, 1.5]} material={toon('#ffffff', TEX.planks())} ink={0} />
          <Block size={[8, 5, 0.3]} position={[0, 2.5, -0.9]} material={toon('#ffffff', TEX.planks())} ink={0.03} />
          <Block size={[0.3, 5, 8]} position={[-3.2, 2.5, 2.5]} material={toon('#ffffff', TEX.plaster())} ink={0.03} />
          <Block size={[0.3, 5, 8]} position={[3.2, 2.5, 2.5]} material={toon('#ffffff', TEX.plaster())} ink={0.03} />
          {/* door */}
          <group position={[0, 0, -0.72 + thump * 0.08]} rotation={[thump * -0.04, 0, 0]}><Block size={[1.3, 2.4, 0.18]} position={[0, 1.2, 0]} material={toon('#ffffff', TEX.planks())} ink={0.035} />
            <Block size={[1.1, 0.12, 0.05]} position={[0, 0.6, 0.1]} material={toon('#5a3a20')} ink={0} /><Block size={[1.1, 0.12, 0.05]} position={[0, 1.8, 0.1]} material={toon('#5a3a20')} ink={0} /></group>
          {/* window with eyes outside */}
          <Block size={[1.1, 1.0, 0.1]} position={[-1.8, 2.0, -0.72]} material={toon('#0b1030', undefined, '#1a2260', 0.6)} ink={0.05} />
          {[[-2.05, 2.05], [-1.6, 1.95]].map(([x, y], i) => f > 600 + i * 7 && <mesh key={i} position={[x, y, -0.66]} scale={[0.14, 0.09 * (Math.floor(f / 9 + i) % 6 ? 1 : 0.2), 1]}><planeGeometry /><meshBasicMaterial color="#ffd6fb" toneMapped={false} /></mesh>)}
          <pointLight position={[-1.8, 2, 0.6]} color="#7d6bff" intensity={4} distance={5} />
          <Lantern position={[2.2, -0.9, 0.8]} on={1} f={f} />
          <pointLight position={[1.5, 1.8, 2]} color="#ffb052" intensity={8} distance={8} decay={1.5} />
        </group>
        <Character look={ME} position={[100, 0, -0.32]} rotation={0} pose={{f, expr: f > 630 ? 'scared' : 'scared', tremble: 1 + thump * 2, look: [keys(f, [[588, -0.8], [610, -0.8], [618, 0.2]]), 0.1], armL: [0.1, 0, 0.55], armR: [0.1, 0, -0.55], lean: -0.05 - thump * 0.08, mouthOpen: thump > 0.3 ? 1 : 0, squash: thump * 0.25}} />
      </group>; }},
  // E1 the ground shakes
  {a: 652, b: 702, L: () => L.night, target: [-8, 0, -3], extent: 10, hits: [656, 673, 690], shakeAmp: 0.22,
    cam: (f) => ({pos: keys3(f, [[652, [-3.5, 1.4, 1.8]], [702, [-3.8, 1.5, 2.6]]]), look: [-8.4, 1.2, -3.5], fov: 42}),
    scene: (f) => <>
      <Village f={f} lanterns={1} lit={1} />
      {[[-9.4, -3.9], [-8.2, -3.2], [-7.0, -4.0], [-10.4, -2.6]].map(([x, z], i) => { const turn = keys(f, [[662 + i * 3, Math.PI + 0.3 * (i - 1.5)], [676 + i * 3, -Math.PI / 2 - 0.4]], ease.backOut);
        return <Gloomling key={i} position={[x, Math.max(0, Math.sin((f - 656) / 2) * 0.15 * clamp(1 - (f - 656) / 20)) + (f > 673 && f < 680 ? 0.15 : 0), z]} rotation={turn} f={f} seed={i + 2} alert={f > 660 ? 1 : 0} s={0.9} />; })}
      <Motes f={f} center={[-8, 1, -3]} spread={[6, 2, 4]} color="#c9b49a" size={0.07} />
    </>},
  // E2 The Clay Guardian (low angle)
  {a: 702, b: 740, L: () => L.night, target: [-3, 0, -3], extent: 10, hits: [712, 732], shakeAmp: 0.3,
    cam: (f) => ({pos: keys3(f, [[702, [-5.6, 0.35, 0.9]], [740, [-5.9, 0.3, 1.3]]]), look: keys3(f, [[702, [-2.5, 3.2, -3.2]], [740, [-2.4, 4.4, -3.2]]]), fov: 52, roll: -0.08}),
    scene: (f) => <>
      <Village f={f} lanterns={1} lit={1} />
      <ClayGuardian position={[keys(f, [[702, 1.5], [740, -1.5]]), 0, -3.4]} rotation={-Math.PI / 2 + 0.25} pose={{f, walk: (f - 702) / 28, walkAmt: 1, heart: clamp((f - 704) / 4), eyes: clamp((f - 713) / 3), angry: 0.5, head: -0.1}} />
    </>,
    over: (f) => <Label text="CLAY GUARDIAN" x={540} y={470} from={708} to={738} arrow="none" size={72} color="#ffcf7a" rot={-3} />},
  // E3 ten feet of angry pottery
  {a: 740, b: 800, L: () => L.night, target: [-7, 0, -3.5], extent: 10, hits: [757, 768], shakeAmp: 0.2,
    cam: (f) => ({pos: keys3(f, [[740, [-3.0, 2.8, 8.4]], [800, [-3.6, 2.5, 7.2]]]), look: [-6.8, 2.0, -3.4], fov: 48}),
    scene: (f) => { const swing = keys(f, [[740, 0.2], [752, -2.4], [759, 1.2], [770, 0.3]], ease.inOut);
      const gone = (i: number) => f >= 758 + (i % 2) * 10;
      return <>
        <Village f={f} lanterns={1} lit={1} />
        <ClayGuardian position={[-4.6, 0, -3.3]} rotation={-Math.PI / 2} pose={{f, armR: swing, armL: 0.2, angry: 1, heart: 1.3, eyes: 1, twist: keys(f, [[740, 0], [752, 0.3], [759, -0.4], [775, 0]]), lean: 0.08}} />
        {[[-9.0, -3.7], [-8.0, -2.8], [-7.2, -4.1], [-9.9, -2.4]].map(([x, z], i) => !gone(i) && <Gloomling key={i} position={[x, 0, z]} rotation={Math.PI / 2} f={f} seed={i + 2} alert={1} s={0.9} />)}
        {[[-9.0, -3.7], [-8.0, -2.8], [-7.2, -4.1], [-9.9, -2.4]].map(([x, z], i) => <Poof key={'p' + i} f={f} f0={758 + (i % 2) * 10} origin={[x, 0.6, z]} seed={i * 3 + 1} n={18} power={2.6} />)}
      </>; },
    over: (f) => <Stamp text="10 FT" sub="of angry pottery" x={300} y={560} from={745} to={798} rot={-6} size={70} />},
  // F1 Sunrise. Player joined the game.
  {a: 800, b: 866, L: (f) => mixLights(L.night, L.sunrise, inv(800, 822, f)), target: [0, 0, 0], extent: 22,
    cam: (f) => ({pos: keys3(f, [[800, [-3.2, 5.6, 14.6]], [866, [-2.4, 4.6, 13.6]]]), look: keys3(f, [[800, [2, 3.0, -4]], [866, [1, 4.6, -2]]]), fov: 48}),
    scene: (f) => <>
      <Village f={f} lanterns={clamp(1 - (f - 800) / 15)} />
      <Character look={ME} position={[0, 0, 8.4]} rotation={0.9} pose={{f, expr: f > 845 ? 'surprised' : 'happy', look: [0, 1], head: [-0.4, 0, 0], holding: <Carrot s={0.8} />}} />
      <Cursor position={keys3(f, [[818, [-6, 24, -14]], [866, [-1.5, 12, -2]]], ease.out)} s={2.8} f={f} rotation={[0.2, -0.3, 0.2]} />
      <Clouds f={f} y={18} />
    </>,
    over: (f) => <SystemMessage text="Player joined the game" from={822} to={864} y={460} />},
  // F2 one click -> librarian
  {a: 866, b: 958, L: () => L.sunrise, target: [0, 0, 8], extent: 8,
    cam: (f) => ({pos: keys3(f, [[866, [2.6, 2.1, 13.2]], [885, [2.1, 1.9, 12.4]], [958, [1.6, 1.7, 11.6]]]), look: [0, 1.6, 8.3], fov: 40}),
    hits: [886], shakeAmp: 0.12,
    scene: (f) => { const lib = f >= 889; const press = keys(f, [[880, 0], [885, 1], [892, 0]]);
      return <>
        <Village f={f} />
        <Character look={lib ? {outfit: 'librarian', glasses: true, seed: 7} : ME} position={[0, 0, 8.4]} rotation={0.2}
          pose={{f, expr: f < 886 ? 'surprised' : f < 910 ? 'wonder' : 'grin', look: f < 886 ? [0.3, 1] : [0.2, -0.2], squash: f >= 889 && f < 896 ? -0.5 : 0, lift: keys(f, [[886, 0], [892, 0.35], [900, 0]]),
            holding: lib ? (f > 915 ? <Book open={0.4} color="#5a3a8a" /> : undefined) : <Carrot s={0.8} />, armR: lib && f > 915 ? [-1.1, 0, -0.2] : undefined}} />
        <Cursor position={keys3(f, [[866, [-1.5, 6, 6]], [880, [0.95, 3.35, 8.6]], [905, [0.95, 3.4, 8.6]], [930, [3, 9, 5]]], ease.inOut)} s={0.75} press={press} f={f} rotation={[0, 0.2, 0.15]} />
        <Lectern position={[0, 0, 9.5]} s={spring01(f, 905, 10, 240)} />
        <Poof f={f} f0={887} origin={[0, 1.2, 8.4]} color="#9ff0ff" color2="#ffffff" n={26} power={2.2} seed={9} life={18} />
        {f > 905 && [0, 1, 2].map((i) => <Book key={i} position={[Math.cos(f / 18 + i * 2.1) * 1.4, 2.0 + Math.sin(f / 14 + i) * 0.3, 8.4 + Math.sin(f / 18 + i * 2.1) * 0.8]} open={0.5 + 0.4 * Math.sin(f / 4 + i)} color={['#7a2f3b', '#2f5a7a', '#5a7a2f'][i]} s={spring01(f, 906 + i * 4)} rot={[0.3, f / 15, 0]} />)}
      </>; },
    over: (f) => <><Label text="click" x={660} y={560} from={884} to={900} arrow="none" size={64} rot={-10} color="#9ff0ff" /><Stamp text="LIBRARIAN" sub="(no training)" x={540} y={1530} from={914} to={956} rot={-4} bg="#d9c8ff" /></>, },
  // G1 first customer wants the rarest spellbook
  {a: 958, b: 1032, L: () => L.sunrise, target: [6, 0, 2], extent: 8,
    cam: (f) => ({pos: keys3(f, [[958, [3.2, 2.7, 7.6]], [1032, [3.7, 2.5, 6.6]]]), look: keys3(f, [[958, [6.0, 1.6, 1.8]], [1032, [5.9, 1.8, 1.8]]]), fov: 44}),
    scene: (f) => { const rise = keys(f, [[998, 0], [1012, 1]], ease.backOut);
      return <>
        <Village f={f} hide={[]} />
        <Stall />
        <Character look={{outfit: 'librarian', glasses: true, seed: 7}} position={[5.6, 0, 1.0]} rotation={0.25} pose={{f, expr: f < 1000 ? 'happy' : 'smug', look: [0.6, 0], armL: [-1.2 * rise, 0, 0.2], armR: [-1.2 * rise, 0, -0.2]}} />
        <Character look={{outfit: 'adventurer', seed: 21}} position={[keys(f, [[958, 10.2], [985, 7.6]]), 0, keys(f, [[958, 4.0], [985, 3.0]])]} rotation={keys(f, [[958, -1.9], [985, -2.6]])} pose={{f, walk: (f - 958) / 16, walkAmt: f < 985 ? 1 : 0, expr: 'happy', lean: f > 990 ? 0.15 : 0, look: [-0.4, 0]}} />
        <Book position={[6.5, 1.5 + rise * 0.85, 2.0]} open={rise * 0.9} color="#3a1f5c" glow={rise * 1.2} s={0.95} rot={[0.5, -0.4, 0]} />
        {rise > 0.05 && <Motes f={f} center={[6.5, 2.4, 2]} spread={[1.6, 1.2, 1.2]} n={26} color="#e3d1ff" size={0.07} />}
        {rise > 0.05 && <pointLight position={[5.6, 2.8, 2.6]} color="#b28cff" intensity={rise * 14} distance={6} />}
      </>; },
    over: (f) => <Label text="RAREST" x={340} y={620} from={1000} to={1030} arrow="right" size={60} color="#e3d1ff" />},
  // G2 price + G3 payment in carrots (single continuous setup, two framings)
  {a: 1032, b: 1200, L: () => L.sunrise, target: [6, 0, 2], extent: 8, hits: [1152, 1158, 1164], shakeAmp: 0.04,
    cam: (f) => f < 1098 ? {pos: keys3(f, [[1032, [4.6, 2.5, 5.2]], [1098, [4.8, 2.4, 4.7]]]), look: [5.6, 1.95, 1.2], fov: 40}
      : {pos: keys3(f, [[1098, [4.4, 2.9, 7.0]], [1150, [4.6, 2.85, 6.6]], [1175, [5.35, 2.55, 4.4]], [1200, [5.45, 2.45, 3.9]]], ease.inOut), look: keys3(f, [[1098, [6.2, 1.5, 2.0]], [1175, [5.6, 1.78, 1.0]]]), fov: keys(f, [[1098, 46], [1200, 36]])},
    scene: (f) => { const R = rng(77);
      const carrots = Array.from({length: 26}).map((_, i) => { const t0 = 1150 + i * 1.0 + R() * 4; const x = 5.6 + (R() - 0.5) * 1.6, z = 1.9 + (R() - 0.5) * 0.7; const yEnd = 1.12 + (i / 26) * 0.3 + R() * 0.1; const k = (f - t0) / 10;
        const y = k < 0 ? 9 : k < 1 ? lerp(7, yEnd, k * k) : yEnd + Math.abs(Math.sin((k - 1) * 6)) * 0.12 * Math.exp(-(k - 1) * 3); return {x, y, z, r: [R() * 3, R() * 6, R() * 3] as V3, vis: f >= t0 - 12}; });
      const twitch = f > 1180 && f % 11 < 3;
      return <>
        <Village f={f} />
        <Stall />
        <Character look={{outfit: 'librarian', glasses: true, seed: 7}} position={[5.6, 0, 1.0]} rotation={0.2}
          pose={{f, expr: f < 1100 ? 'smug' : f < 1150 ? 'happy' : 'deadpan', look: f < 1150 ? [0.5, 0] : [0, 0], blink: twitch ? 0.6 : 0, armL: f < 1100 ? [-1.3, 0, 0.2] : [-0.2, 0, 0.1], armR: f < 1100 ? [-1.3, 0, -0.2] : [-0.2, 0, -0.1]}} />
        {f < 1100 && <Book position={[6.5, 2.35, 2.0]} open={0.9} color="#3a1f5c" glow={1.2} s={0.95} rot={[0.5, -0.4, 0]} />}
        <Character look={{outfit: 'adventurer', seed: 21}} position={[7.6, 0, 3.0]} rotation={-2.6} pose={{f, expr: 'happy', head: [f > 1104 && f < 1130 ? Math.sin((f - 1104) / 3) * 0.2 : 0, 0, 0], lean: 0.1, armR: f > 1138 && f < 1160 ? [-2.4, 0, 0] : undefined}} />
        {carrots.map((c, i) => c.vis && <Carrot key={i} position={[c.x, c.y, c.z]} rot={c.r} s={0.9} />)}
        {f > 1176 && <pointLight position={[5.6, 6, 2]} color="#bff2ff" intensity={keys(f, [[1176, 0], [1200, 14]])} distance={8} />}
      </>; },
    over: (f) => <><Stamp text="64 SUNSTONES" x={540} y={560} from={1047} to={1098} rot={-4} bg="#ffd35a" size={74} />
      <Label text="...carrots." x={770} y={1500} from={1152} to={1190} arrow="none" size={56} rot={5} /></>},
];
const Stall: React.FC = () => <group>
  <Lectern position={[5.6, 0, 1.95]} s={1.15} />
  <Block size={[3.2, 0.9, 0.9]} position={[5.6, 0.45, 2.1]} material={toon('#ffffff', TEX.planks())} ink={0.035} />
  {[[4.1, 1.5], [7.1, 1.5], [4.1, -0.2], [7.1, -0.2]].map(([x, z], i) => <Block key={i} size={[0.2, 3.2, 0.2]} position={[x, 1.6, z]} material={toon('#ffffff', TEX.log())} ink={0.025} />)}
  {Array.from({length: 6}).map((_, i) => <Block key={'a' + i} size={[0.52, 0.12, 2.2]} position={[4.1 + 0.26 + i * 0.52, 3.2, 0.65]} rotation={[0.18, 0, 0]} material={toon(i % 2 ? '#f4ead6' : '#6a4c9c')} ink={0.02} />)}
  {Array.from({length: 7}).map((_, i) => <Block key={'b' + i} size={[0.18, 0.5, 0.4]} position={[4.3 + i * 0.2, 1.15, 2.35]} material={toon(['#7a2f3b', '#2f5a7a', '#5a7a2f', '#7a6a2f'][i % 4])} ink={0.015} />)}
</group>;

export const SHOT_LIST = SHOTS;
// ---------------- the film ----------------
export const NpcFilm: React.FC<{captions?: boolean; audio?: boolean}> = ({captions = true, audio = true}) => {
  const f = useCurrentFrame(); const {width, height} = useVideoConfig();
  const shot = SHOTS.find((s) => f >= s.a && f < s.b) ?? SHOTS[SHOTS.length - 1];
  const Lt = shot.L(f);
  return <AbsoluteFill style={{background: '#000'}}>
    <style>{FONT_CSS}</style>
    <ThreeCanvas width={width} height={height} shadows gl={{antialias: true, toneMapping: THREE.ACESFilmicToneMapping, outputColorSpace: THREE.SRGBColorSpace}} camera={{fov: 40, position: [0, 2, 10]}}>
      <CamRig cam={shot.cam(f)} f={f} hits={shot.hits} shakeAmp={shot.shakeAmp} />
      <Sky L={Lt} />
      <Lighting L={Lt} target={shot.target ?? [0, 0, 0]} extent={shot.extent ?? 14} />
      {shot.scene(f)}
    </ThreeCanvas>
    <Grade vignette={f >= 470 && f < 800 ? 0.75 : 0.45} />
    {shot.over?.(f)}
    <Flash at={[886]} len={8} />
    <Flash at={[0]} len={5} color="#000" max={1} />
    {captions && <Captions words={WORDS} emphasis={['NPC', 'FARMER', 'GLOOMLINGS', 'WOOD', 'GUARDIAN', 'POTTERY', 'LIBRARIAN', 'CARROTS', 'SUNSTONES', 'CLICK']} />}
    {audio && <Audio src={staticFile('audio/npc_mix.wav')} />}
  </AbsoluteFill>;
};
