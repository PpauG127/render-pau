import * as THREE from 'three';
import React from 'react';
import {Block, toon, TEX} from './toon';
import {rng, FPS, clamp, ease} from './core';
// Bouquet of flowers in a paper cone (hold it with pose.holding)
export const Flowers: React.FC<{s?: number; seed?: number}> = ({s = 1, seed = 1}) => { const r = rng(seed); const cols = ['#e8556a', '#ffd35a', '#f08ac0', '#ff8a4c', '#e8f0ff'];
  return <group scale={s} rotation={[0.25, 0, 0]}>
    <Block size={[0.26, 0.34, 0.26]} position={[0, 0.05, 0]} rotation={[0, 0.785, 0]} material={toon('#f4ead6')} ink={0.02} />
    {Array.from({length: 7}).map((_, i) => { const a = i * 0.9 + seed, rr = i ? 0.13 : 0; const x = Math.cos(a) * rr, z = Math.sin(a) * rr;
      return <group key={i} position={[x, 0.32 + (i ? 0 : 0.06), z]}>
        <Block size={[0.03, 0.22, 0.03]} position={[0, -0.1, 0]} material={toon('#4f8a35')} ink={0} />
        <Block size={[0.14, 0.12, 0.14]} rotation={[0, a, 0.3]} material={toon(cols[Math.floor(r() * cols.length)])} ink={0.015} />
      </group>; })}
  </group>; };
// Heart sprites (canvas texture), always facing camera
let _heart: THREE.Texture | null = null;
const heartTex = () => { if (_heart) return _heart; const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d')!;
  g.translate(64, 70); g.beginPath(); g.moveTo(0, 38); g.bezierCurveTo(-60, 0, -40, -52, 0, -22); g.bezierCurveTo(40, -52, 60, 0, 0, 38); g.closePath();
  g.fillStyle = '#ff5a7a'; g.fill(); g.lineWidth = 9; g.strokeStyle = '#1b1220'; g.stroke(); g.fillStyle = 'rgba(255,255,255,.7)'; g.beginPath(); g.ellipse(-18, -18, 9, 6, -0.6, 0, 7); g.fill();
  _heart = new THREE.CanvasTexture(c); _heart.colorSpace = THREE.SRGBColorSpace; return _heart; };
const heartMat = new Map<number, THREE.SpriteMaterial>();
const hm = () => { if (!heartMat.has(0)) heartMat.set(0, new THREE.SpriteMaterial({map: heartTex(), transparent: true, depthWrite: false})); return heartMat.get(0)!; };
// gentle rising hearts around a point
export const Hearts: React.FC<{f: number; at: [number, number, number]; n?: number; spread?: number; size?: number; seed?: number; rise?: number}> = ({f, at, n = 4, spread = 0.8, size = 0.3, seed = 1, rise = 1.4}) => { const r = rng(seed); const P = Array.from({length: n}).map(() => [r(), r(), r()]);
  return <>{P.map(([a, b, c], i) => { const k = ((f / FPS) * 0.35 + a) % 1; const o = Math.sin(k * Math.PI);
    return <sprite key={i} material={hm()} position={[at[0] + (b - 0.5) * spread + Math.sin(f / 15 + i) * 0.08, at[1] + k * rise, at[2] + (c - 0.5) * spread * 0.5]} scale={[size * (0.6 + o * 0.5), size * (0.6 + o * 0.5), 1]} />; })}</>; };
// burst of hearts at f0
export const HeartBurst: React.FC<{f: number; f0: number; at: [number, number, number]; n?: number; seed?: number}> = ({f, f0, at, n = 14, seed = 3}) => { const k = (f - f0) / 30; if (k < 0 || k > 1) return null; const r = rng(seed); const e = ease.out(k);
  return <>{Array.from({length: n}).map((_, i) => { const a = r() * Math.PI * 2, up = 0.4 + r(); const d = 1.4 * e * (0.6 + r() * 0.6);
    return <sprite key={i} material={hm()} position={[at[0] + Math.cos(a) * d, at[1] + up * e * 1.2, at[2] + Math.sin(a) * d * 0.4]} scale={[0.35 * (1 - k * 0.6), 0.35 * (1 - k * 0.6), 1]} />; })}</>; };
// signpost with two arrows (canvas text)
const signCache = new Map<string, THREE.CanvasTexture>();
const signTex = (t: string) => { if (signCache.has(t)) return signCache.get(t)!; const c = document.createElement('canvas'); c.width = 512; c.height = 128; const g = c.getContext('2d')!;
  g.fillStyle = '#c08a52'; g.fillRect(0, 0, 512, 128); g.fillStyle = '#1b1220'; g.font = 'bold 64px sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(t, 256, 68);
  const tx = new THREE.CanvasTexture(c); tx.colorSpace = THREE.SRGBColorSpace; signCache.set(t, tx); return tx; };
export const Signpost: React.FC<{position: [number, number, number]; rotation?: number; left: string; right: string; wobble?: number}> = ({position, rotation = 0, left, right, wobble = 0}) => <group position={position} rotation={[0, rotation, 0]}>
  <Block size={[0.18, 2.4, 0.18]} position={[0, 1.2, 0]} material={toon('#ffffff', TEX.log())} ink={0.02} />
  {[[left, -0.8, 2.0, 0.08], [right, 0.8, 1.55, -0.1 + wobble]].map(([t, x, y, r], i) => <group key={i} position={[x as number, y as number, 0.1]} rotation={[0, 0, r as number]}>
    <Block size={[1.6, 0.38, 0.06]} material={toon('#c08a52')} ink={0.02} />
    <mesh position={[0, 0, 0.035]}><planeGeometry args={[1.5, 0.34]} /><meshBasicMaterial map={signTex(t as string)} /></mesh></group>)}
</group>;
export const Bench: React.FC<{position: [number, number, number]; rotation?: number}> = ({position, rotation = 0}) => <group position={position} rotation={[0, rotation, 0]}>
  <Block size={[2.4, 0.12, 0.7]} position={[0, 0.55, 0]} material={toon('#ffffff', TEX.planks())} ink={0.03} />
  <Block size={[2.4, 0.5, 0.1]} position={[0, 0.95, -0.32]} material={toon('#ffffff', TEX.planks())} ink={0.03} />
  {[-1.05, 1.05].map((x) => <Block key={x} size={[0.12, 0.55, 0.6]} position={[x, 0.27, 0]} material={toon('#ffffff', TEX.log())} ink={0.02} />)}
</group>;
