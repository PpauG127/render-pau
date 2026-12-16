import * as THREE from 'three';
import React from 'react';
import {AbsoluteFill, Audio, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import {FPS, clamp, ease, inv, lerp, spring01, shake, hash} from '../../lib/core';
import {Block, toon, TEX} from '../../lib/toon';
import {Character} from '../../lib/Character';
import {LIGHTS, mixLights, Sky, Lighting, Clouds, LightSet} from '../../lib/World';
import {Dog} from '../../lib/Animals';
import {Flowers, Hearts} from '../../lib/Props';
import {Captions, Label, Stamp, FONT_CSS, Word} from '../../lib/Overlays';
import {Town, WallFX, Office, SkyArrow, MenuPanel, Del, Hay} from './World';
import {LOOKS, EXTRA, CATAPULT, F, ext} from './map';
import {Shot, Actor, Light, Over, solveCam} from './kit';
import {SHOTS_A, flight} from './shotsA';
import {SHOTS_B, boat, balloon, cursorAt} from './shotsB';
import wordsData from './words.json';
import whoData from './who.json';

const WORDS = (wordsData as any).words as (Word & {line: string})[];
const WHO = whoData as Record<string, string>;
const SHOTS: Shot[] = [...SHOTS_A, ...SHOTS_B].sort((a, b) => a.a - b.a);
// who is talking at frame f (for lip sync)
const talking = (f: number): string | null => { const t = f / FPS; for (const w of WORDS) { if (t >= w.start - 0.03 && t <= w.end + 0.02) { const who = WHO[w.line]; return who && who !== 'N' ? who : null; } if (w.start > t + 1) break; } return null; };
const LMAP: Record<string, LightSet> = {...LIGHTS, dusk: mixLights(LIGHTS.dusk, LIGHTS.sunrise, 0.35), night: mixLights(LIGHTS.night, LIGHTS.dusk, 0.12)};
const light = (l: Light): LightSet => typeof l === 'string' ? LMAP[l] ?? LMAP.day : mixLights(LMAP[l[0]] ?? LMAP.day, LMAP[l[1]] ?? LMAP.day, l[2]);

// ---------- held props ----------
const wood = () => toon('#ffffff', TEX.planks());
const HELD: Record<string, () => React.ReactNode> = {
  bread: () => <Block size={[0.46, 0.16, 0.2]} rotation={[0, 0, 0.2]} material={toon('#d49a52')} ink={0.015} />,
  rod: () => <group rotation={[-1.0, 0, 0]}><Block size={[0.05, 2.6, 0.05]} position={[0, 1.2, 0]} material={toon('#6a4020')} ink={0.008} /></group>,
  hammer: () => <group><Block size={[0.07, 0.5, 0.07]} position={[0, 0.1, 0]} material={toon('#8a5a32')} ink={0.01} /><Block size={[0.24, 0.12, 0.12]} position={[0, 0.36, 0]} material={toon('#6a6a74')} ink={0.01} /></group>,
  wrench: () => <Block size={[0.08, 0.42, 0.05]} position={[0, 0.1, 0]} material={toon('#8a8a96')} ink={0.01} />,
  scroll: () => <group position={[-0.5, -0.05, 0.12]}><Block size={[0.9, 0.62, 0.02]} material={toon('#f4ead6')} ink={0.012} />
    <mesh position={[0, 0, 0.015]}><planeGeometry args={[0.84, 0.56]} /><meshBasicMaterial map={planTex()} transparent /></mesh></group>,
  shovel: () => <group rotation={[-0.3, 0, 0]}><Block size={[0.06, 1.3, 0.06]} position={[0, 0.25, 0]} material={toon('#8a5a32')} ink={0.01} /><Block size={[0.26, 0.32, 0.04]} position={[0, -0.5, 0]} material={toon('#8a8a96')} ink={0.012} /></group>,
  basket: () => <group><Block size={[0.5, 0.3, 0.36]} position={[0, -0.12, 0]} material={toon('#b8844f')} ink={0.015} /><Block size={[0.3, 0.1, 0.2]} position={[0, 0.06, 0]} material={toon('#d49a52')} ink={0.01} /></group>,
  pole: () => <group rotation={[-Math.PI / 2, 0, 0]}><Block size={[0.07, 4.6, 0.07]} position={[0, 2.0, 0]} material={toon('#8a5a32')} ink={0.01} /></group>,
  oar: () => <group rotation={[-0.6, 0, 0]}><Block size={[0.06, 1.5, 0.06]} position={[0, 0.2, 0]} material={wood()} ink={0.01} /><Block size={[0.18, 0.42, 0.04]} position={[0, -0.6, 0]} material={wood()} ink={0.01} /></group>,
  key: () => <group><Block size={[0.06, 0.5, 0.06]} position={[0, 0.15, 0]} material={toon('#e8c45a')} ink={0.01} /><Block size={[0.2, 0.2, 0.05]} position={[0, 0.44, 0]} material={toon('#e8c45a')} ink={0.01} /></group>,
  clipboard: () => <group position={[0, 0.1, 0.1]}><Block size={[0.4, 0.52, 0.03]} material={toon('#8a5a32')} ink={0.01} /><Block size={[0.34, 0.42, 0.01]} position={[0, -0.02, 0.02]} material={toon('#ffffff')} ink={0} /></group>,
  chalk: () => <Block size={[0.06, 0.16, 0.06]} material={toon('#ffffff')} ink={0.008} />,
  hay: () => <group position={[0.3, 0, 0.35]}><Block size={[0.8, 0.6, 0.6]} material={toon('#e8c45a', TEX.planks())} ink={0.015} /></group>,
};
let _plan: THREE.Texture | null = null;
const planTex = () => { if (_plan) return _plan; const c = document.createElement('canvas'); c.width = 512; c.height = 340; const g = c.getContext('2d')!;
  g.fillStyle = '#f4ead6'; g.fillRect(0, 0, 512, 340); g.strokeStyle = '#2a3a8a'; g.lineWidth = 6; g.strokeRect(150, 120, 200, 160); g.beginPath(); g.moveTo(90, 210); g.lineTo(140, 210); g.stroke();
  g.beginPath(); g.arc(70, 210, 18, 0, 7); g.stroke(); g.strokeStyle = '#d23a2a'; g.beginPath(); g.moveTo(90, 210); g.quadraticCurveTo(250, 20, 430, 210); g.stroke();
  g.fillStyle = '#d23a2a'; g.font = 'bold 54px Lilita, sans-serif'; g.fillText('GET OUT!', 150, 70); _plan = new THREE.CanvasTexture(c); _plan.colorSpace = THREE.SRGBColorSpace; return _plan; };

// ---------- actor rendering ----------
const ActorView: React.FC<{a: Actor; f: number; talker: string | null}> = ({a, f, talker}) => {
  const y = a.y ?? 0; const pose: any = {...(a.pose ?? {})};
  if (a.id === 'DOG') return <Dog position={[a.p[0], y, a.p[1]]} rotation={a.rot} f={f} run={f / 8} runAmt={pose.walkAmt ?? 0} />;
  const look = LOOKS[a.id] ?? EXTRA(parseInt(a.id.slice(1)) || 0);
  if (talker === a.id && pose.mouthOpen === undefined) pose.mouthOpen = 0.3 + 0.5 * Math.abs(Math.sin(f * 0.95));
  if (!pose.head && !(pose.walkAmt > 0)) pose.head = [Math.sin(f / 23 + hash(a.id.length) * 6) * 0.04, Math.sin(f / 31 + a.id.length) * 0.08, Math.sin(f / 27) * 0.03];
  const held = pose.hold ? HELD[pose.hold]?.() : undefined, heldL = pose.holdL ? HELD[pose.holdL]?.() : undefined;
  delete pose.hold; delete pose.holdL;
  return <Character look={look} position={[a.p[0], y, a.p[1]]} rotation={a.rot} pose={{f: f + a.id.length * 17, ...pose, holding: held, holdingL: heldL}} />;
};

// ---------- set pieces ----------
const Catapult: React.FC<{f: number}> = ({f}) => { const arm = f < 3000 ? -0.9 : lerp(-0.9, 1.0, ease.out(clamp((f - 3000) / 8))); const w = wood();
  return <group position={[CATAPULT[0], 0, CATAPULT[1]]}>
    <Block size={[2.4, 0.5, 1.4]} position={[0, 0.55, 0]} material={w} ink={0.02} />
    {[[-0.8, -0.75], [0.8, -0.75], [-0.8, 0.75], [0.8, 0.75]].map(([x, z], i) => <group key={i} position={[x, 0.32, z]} rotation={[Math.PI / 2, 0, 0]}><mesh material={toon('#5a3a20')}><cylinderGeometry args={[0.32, 0.32, 0.12, 12]} /></mesh></group>)}
    {[-0.5, 0.5].map((z) => <Block key={z} size={[0.14, 0.9, 0.14]} position={[0, 1.15, z]} material={w} ink={0.015} />)}
    <group position={[0, 1.5, 0]} rotation={[0, 0, arm]}><Block size={[2.6, 0.14, 0.14]} position={[-0.9, 0, 0]} material={w} ink={0.015} />
      <Block size={[0.7, 0.3, 0.7]} position={[-2.1, 0.1, 0]} material={toon('#e8832c')} ink={0.02} /></group>
  </group>; };
const Boat: React.FC<{f: number}> = ({f}) => { const b = boat(f); return <group position={[b.c[0], 0.05 + Math.sin(f / 9) * 0.03, b.c[1]]} rotation={[0, b.rot, Math.sin(f / 13) * 0.03]}>
  <Block size={[1.2, 0.45, 2.8]} position={[0, 0.22, 0]} material={toon('#8a5a32', TEX.planks())} ink={0.03} />
  <Block size={[1.0, 0.1, 2.5]} position={[0, 0.4, 0]} material={toon('#6a4020')} ink={0} /></group>; };
const Balloon: React.FC<{f: number}> = ({f}) => { const b = balloon(f); const pop = f >= 7930; const k = pop ? clamp((f - 7930) / 10) : 0;
  const cloth = checkerMat(); return <group position={b}>
    <Block size={[1.6, 1.0, 1.6]} position={[0, 0.5, 0]} material={toon('#b8844f', TEX.planks())} ink={0.03} />
    {[[-0.7, -0.7], [0.7, -0.7], [-0.7, 0.7], [0.7, 0.7]].map(([x, z], i) => <Block key={i} size={[0.05, 3.4, 0.05]} position={[x, 2.6, z]} material={toon('#5a3a20')} ink={0} />)}
    {k < 1 && <mesh position={[0, 4.5 + 2.6 * (1 - k), 0]} scale={[2.6 * (1 - k), 3.0 * (1 - k * 0.7), 2.6 * (1 - k)]} material={cloth}><sphereGeometry args={[1, 18, 14]} /></mesh>}
  </group>; };
let _check: THREE.MeshToonMaterial | null = null;
const checkerMat = () => { if (_check) return _check; const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d')!;
  for (let x = 0; x < 8; x++) for (let y = 0; y < 8; y++) { g.fillStyle = (x + y) % 2 ? '#f4f0e6' : ['#d8453a', '#3a7ad8', '#e8c45a', '#6ab04a'][(Math.floor(x / 2) + Math.floor(y / 2)) % 4]; g.fillRect(x * 32, y * 32, 32, 32); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; _check = toon('#ffffff', t) as THREE.MeshToonMaterial; return _check; };
const Ladder: React.FC<{f: number}> = ({f}) => { const tilt = lerp(-0.35, 1.45, ease.in(clamp((f - 3677) / 13))); const w = wood();
  return <group position={[-8, 0, -37.4]} rotation={[tilt, 0, 0]}>
    {[-0.35, 0.35].map((x) => <Block key={x} size={[0.08, 5.4, 0.08]} position={[x, 2.7, 0]} material={w} ink={0.01} />)}
    {Array.from({length: 9}).map((_, i) => <Block key={i} size={[0.7, 0.06, 0.06]} position={[0, 0.4 + i * 0.58, 0]} material={w} ink={0.008} />)}</group>; };
const Trampoline: React.FC = () => <group position={[-4, 0, -37.6]}><Block size={[2.0, 0.08, 2.0]} position={[0, 0.5, 0]} material={toon('#2a2a3a')} ink={0.02} />
  {[[-0.9, -0.9], [0.9, -0.9], [-0.9, 0.9], [0.9, 0.9]].map(([x, z], i) => <Block key={i} size={[0.1, 0.5, 0.1]} position={[x, 0.25, z]} material={toon('#3a7ad8')} ink={0.01} />)}</group>;
const Barrel: React.FC<{f: number}> = ({f}) => { const z = f < 3835 ? lerp(-33, -39.4, ease.in(inv(3813, 3835, f))) : lerp(-39.4, -36.5, ease.out(inv(3835, 3857, f)));
  return <group position={[-8, 0.5, z]} rotation={[z * 1.6, 0, 0]}><mesh rotation={[0, 0, Math.PI / 2]} material={toon('#8a5a32', TEX.planks())}><cylinderGeometry args={[0.5, 0.5, 0.9, 12]} /></mesh></group>; };
const Fish: React.FC<{f: number}> = ({f}) => { const k = inv(652, 680, f); if (k <= 0 || k >= 1) return null; return <group position={[-22.2 - k * 0.6, 0.1 + Math.sin(k * Math.PI) * 1.4, 10.3]} rotation={[0, 0, k * 4]}>
  <Block size={[0.5, 0.2, 0.1]} material={toon('#9ac0d8')} ink={0.01} /><Block size={[0.14, 0.24, 0.06]} position={[0.3, 0, 0]} material={toon('#7aa0b8')} ink={0} /></group>; };

const sceneProps = (s: Shot, f: number) => <>
  {f >= 2549 && f < 11270 && <Del e={ext(CATAPULT[0], CATAPULT[1], 1.3)} f={f} at={[0, 0, 0]}><Catapult f={f} /></Del>}
  {s.id === 'm1' && <Ladder f={f} />}{s.id === 'm2' && <Trampoline />}{s.id === 'm4' && <Barrel f={f} />}{s.id === 't2b' && <Fish f={f} />}
  {f >= 6446 && f < 7175 && <Boat f={f} />}{f >= 7175 && f < 7990 && <Balloon f={f} />}
  {f >= 5506 && f < 6446 && <Block size={[1, 0.5, 1]} position={[0, 0.25, 0.4]} material={toon('#ffffff', TEX.planks())} ink={0.02} />}
  {s.id === 'g4' && <Hearts f={f} at={[-20.55, 1.9, 10]} n={3} seed={8} />}
  {f >= 12207 && f < 12760 && <SkyArrow f={f} pos={cursorAt(f)} s={f < 12420 ? 7 : lerp(7, 3.2, inv(12420, 12460, f))} press={f >= 12598 && f < 12612 ? 1 : 0} />}
  {f >= 12420 && f < 12640 && <MenuPanel f={f} at={[0, 13.5, -13]} hover={f < 12588 ? 0 : 1} pressed={f >= 12598 && f < 12612 ? 1 : 0} show={f < 12620 ? spring01(f, 12420, 12, 200) : 1 - inv(12620, 12640, f)} />}
  {s.id === 'k6' || s.id === 'k7' ? null : null}
</>;

// ---------- 2D overlays ----------
const panel = (op: number, sc: number): React.CSSProperties => ({position: 'absolute', left: '50%', top: '50%', transform: `translate(-50%,-50%) scale(${sc})`, opacity: op, textAlign: 'center'});
const OverView: React.FC<{o: Over; f: number}> = ({o, f}) => {
  if (f < o.from || f > o.to) return null; const p = spring01(f, o.from, 12, 200), out = clamp((o.to - f) / 6), op = clamp(p * 2) * out;
  if (o.t === 'label') return <Label text={o.text} x={o.x ?? 960} y={o.y ?? 260} from={o.from} to={o.to} size={o.size ?? 90} />;
  if (o.t === 'stamp') return <Stamp text={o.text} x={o.x ?? 960} y={o.y ?? 230} from={o.from} to={o.to} rot={o.rot ?? -4} size={o.size ?? 74} bg={o.bg ?? '#ffd6e0'} />;
  if (o.t === 'card' && !o.text) return <AbsoluteFill style={{background: '#fff', opacity: 1 - (f - o.from) / (o.to - o.from)}} />;
  if (o.t === 'card' || o.t === 'title' || o.t === 'end') { const big = o.t !== 'card';
    return <AbsoluteFill style={{background: big ? `rgba(8,6,16,${0.55 * op})` : 'transparent'}}><div style={{...panel(op, 0.85 + 0.15 * p), top: o.y ? o.y : '50%'}}>
      <div style={{fontFamily: 'Lilita', fontSize: o.size ?? (big ? 120 : 96), color: big ? '#ffe066' : '#fff', WebkitTextStroke: '16px #0d0810', paintOrder: 'stroke fill', lineHeight: 1, whiteSpace: 'nowrap'}}>{o.text}</div>
      {o.sub && <div style={{fontFamily: 'Lilita', fontSize: 64, color: '#9ef0ff', WebkitTextStroke: '12px #0d0810', paintOrder: 'stroke fill', marginTop: 10, whiteSpace: 'nowrap'}}>{o.sub}</div>}</div></AbsoluteFill>; }
  if (o.t === 'clue') return <div style={{position: 'absolute', right: 70, top: 70, transform: `rotate(3deg) scale(${0.8 + 0.2 * p})`, transformOrigin: 'top right', opacity: op,
    background: '#fff4c8', border: '8px solid #0d0810', borderRadius: 12, padding: '18px 34px', boxShadow: '0 12px 0 rgba(0,0,0,.35)', fontFamily: 'Lilita', color: '#0d0810'}}>
    <div style={{fontSize: 46, color: '#d23a2a'}}>{o.text}</div><div style={{fontSize: 54, maxWidth: 640}}>{o.sub}</div></div>;
  if (o.t === 'page') return <AbsoluteFill style={{background: `rgba(10,6,4,${0.45 * op})`}}><div style={{...panel(op, 0.9 + 0.1 * p), width: 980, padding: '60px 70px', background: '#efe2c0', border: '10px solid #6a4020', borderRadius: 10, boxShadow: '0 20px 0 rgba(0,0,0,.4)'}}>
    <div style={{fontFamily: 'Marker', fontSize: 36, color: '#8a5a32', marginBottom: 24}}>{o.sub}</div><div style={{fontFamily: 'Marker', fontSize: 70, color: '#2a1a10', lineHeight: 1.2}}>{o.text}</div></div></AbsoluteFill>;
  if (o.t === 'question') return <div style={{position: 'absolute', left: '50%', top: 150, transform: `translate(-50%,-50%) scale(${0.8 + 0.2 * p})`, opacity: op, textAlign: 'center', fontFamily: 'Lilita'}}>
    <div style={{fontSize: 92, color: '#ffe066', WebkitTextStroke: '14px #0d0810', paintOrder: 'stroke fill', whiteSpace: 'nowrap'}}>{o.text}</div><div style={{fontSize: 52, color: '#fff', WebkitTextStroke: '10px #0d0810', paintOrder: 'stroke fill'}}>{o.sub}</div></div>;
  return null;
};

type Cam = {pos: [number, number, number]; look: [number, number, number]; fov?: number};
const CamRig: React.FC<{cam: Cam; f: number; hits?: number[]}> = ({cam, f, hits = []}) => { const {camera} = useThree(); const c = camera as THREE.PerspectiveCamera; const t = f / FPS; const sh = shake(f, hits, 0.18);
  c.position.set(cam.pos[0] + Math.sin(t * 0.8) * 0.03 + sh.x, cam.pos[1] + Math.sin(t * 1.1) * 0.02 + sh.y, cam.pos[2]); c.up.set(0, 1, 0); c.lookAt(...cam.look); c.rotateZ(sh.r);
  c.fov = cam.fov ?? 40; c.near = 0.1; c.far = 600; c.updateProjectionMatrix(); return null; };

export const WallFilm: React.FC<{captions?: boolean; audio?: boolean}> = ({captions = true, audio = true}) => {
  const f = useCurrentFrame(); const {width, height} = useVideoConfig();
  const s = SHOTS.find((x) => f >= x.a && f < x.b) ?? SHOTS[SHOTS.length - 1]; const tw = s.tw ? s.tw(f) : f; const acts = s.actors(f); const aerial = (s.radius ?? 0) >= 999; let L = light(s.lt(f)); if (aerial) L = {...L, fogNear: L.fogNear * 3, fogFar: L.fogFar * 3};
  const cam = solveCam(s.cam(f) as any, acts, tw, !!s.office) as Cam;
  const talker = talking(f); const near: [number, number] = s.near ?? [cam.look[0], cam.look[2]];
  return <AbsoluteFill style={{background: '#000'}}>
    <style>{FONT_CSS}</style>
    <ThreeCanvas width={width} height={height} shadows gl={{antialias: true, toneMapping: THREE.ACESFilmicToneMapping, outputColorSpace: THREE.SRGBColorSpace}} camera={{fov: 40, position: [0, 2, 10]}}>
      <CamRig cam={cam} f={f} hits={s.shake} /><Sky L={L} /><Lighting L={L} target={[cam.look[0], 0, cam.look[2]]} extent={aerial ? 60 : 22} />
      {s.office ? <Office f={f} bookOpen={inv(8445, 8475, f)} /> : <>
        <Town f={tw} near={near} radius={s.radius ?? 48} night={s.night ?? 0} dig={s.dig?.(f) ?? 0} help={s.help?.(f) ?? 0} />
        <WallFX f={tw} vis={s.vis?.(f) ?? 0} hits={s.hits} crack={s.crack?.(f) ?? 0} shatter={s.shatter?.(f) ?? 0} />
        {sceneProps(s, f)}<Clouds f={f} y={30} n={10} /></>}
      {acts.map((a) => <ActorView key={a.id} a={a} f={f} talker={talker} />)}
    </ThreeCanvas>
    <AbsoluteFill style={{pointerEvents: 'none', background: 'radial-gradient(ellipse at center, rgba(0,0,0,0) 55%, rgba(0,0,0,.35) 100%)'}} />
    {(s.over ?? []).map((o, i) => <OverView key={i} o={o} f={f} />)}
    {captions && <Captions words={WORDS} y={930} emphasis={['WALL', 'TOWN', 'PLAN', 'BOX', 'GONE', 'SHRINKING', 'PIXELS', 'HELP', 'CLICK', 'WORLD', 'BISCUIT', 'HER', 'YOU', 'SCARED', 'TAKEN']} />}
    {audio && <Audio src={staticFile('audio/wall_mix.wav')} />}
  </AbsoluteFill>;
};
void Flowers; void Hay; void F;
