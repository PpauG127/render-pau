import * as THREE from 'three';
import React, {useMemo} from 'react';
import {Block, toon, TEX, BOX} from './toon';
import {FPS, noise1, rng, clamp, inv, ease} from './core';

const basicCache = new Map<string, THREE.MeshBasicMaterial>();
const glow = (c: string, o = 1) => { const k = c + o; if (!basicCache.has(k)) basicCache.set(k, new THREE.MeshBasicMaterial({color: c, transparent: o < 1, opacity: o, depthWrite: o >= 1, toneMapped: false})); return basicCache.get(k)!; };
const plane = new THREE.PlaneGeometry(1, 1);
let _gt: THREE.Texture | null = null;
const glowTex = () => { if (_gt) return _gt; const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d')!; const r = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(0.35, 'rgba(255,255,255,0.45)'); r.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = r; g.fillRect(0, 0, 128, 128); _gt = new THREE.CanvasTexture(c); return _gt; };
const haloCache = new Map<string, THREE.MeshBasicMaterial>();
export const halo = (c: string, o = 1) => { const k = c + o; if (!haloCache.has(k)) haloCache.set(k, new THREE.MeshBasicMaterial({color: c, map: glowTex(), transparent: true, opacity: o, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false})); return haloCache.get(k)!; };

// ---------- Gloomling: original shadow-cube creature ----------
export const Gloomling: React.FC<{position: [number, number, number]; f: number; seed?: number; crawl?: number; rotation?: number; s?: number; alert?: number}> = ({position, f, seed = 1, crawl = 0, rotation = 0, s = 1, alert = 0}) => {
  const t = f / FPS; const ph = crawl * Math.PI * 2;
  const body = toon('#2a1838'), dark = toon('#160c20');
  const sq = Math.sin(ph * 2) * 0.08 + noise1(t * 2, seed) * 0.03;
  const eyeC = '#ff5be0';
  return <group position={position} rotation={[0, rotation, 0]} scale={s}>
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.02, 0]}><circleGeometry args={[0.7, 16]} /><meshBasicMaterial color="#000" transparent opacity={0.3} depthWrite={false} /></mesh>
    <group position={[0, 0.55 + Math.abs(Math.sin(ph)) * 0.08, 0]} scale={[1 + sq, 1 - sq, 1 + sq]}>
      <Block size={[1.0, 0.9, 1.0]} material={body} ink={0.04} />
      {/* smoky wisps */}
      {Array.from({length: 6}).map((_, i) => { const a = i * 1.05 + t * 0.8 + seed; const r = 0.55 + 0.08 * Math.sin(t * 3 + i);
        return <Block key={i} size={[0.28, 0.28, 0.28]} position={[Math.cos(a) * r, 0.35 + 0.15 * Math.sin(t * 2.3 + i), Math.sin(a) * r * 0.8]} rotation={[a, a * 0.7, 0]} material={dark} ink={0.02} />; })}
      {/* three eyes */}
      {[[-0.24, 0.08, 0.16], [0.24, 0.08, 0.16], [0, 0.28, 0.12]].map(([x, y, w], i) => {
        const bl = ((Math.floor(t * 1.7 + i * 0.37 + seed) % 5) === 0 && (t * 1.7 + i * 0.37 + seed) % 1 < 0.15) ? 0.15 : 1;
        return <group key={i} position={[x, y, 0.505]}>
          <mesh geometry={plane} material={halo(eyeC, 0.9)} scale={[w * 4.5, w * 3.5 * bl, 1]} />
          <mesh geometry={plane} material={glow('#ffe6fb')} scale={[w * (1 + alert * 0.3), w * 0.7 * bl * (1 + alert * 0.4), 1]} position={[0, 0, 0.002]} />
        </group>; })}
      <mesh geometry={plane} material={glow('#0a0510')} scale={[0.36, 0.06, 1]} position={[0, -0.2, 0.505]} />
    </group>
    {/* stubby legs */}
    {[[-0.35, 0.3], [0.35, 0.3], [-0.35, -0.3], [0.35, -0.3]].map(([x, z], i) => <Block key={i} size={[0.2, 0.3, 0.2]} position={[x, 0.15 + Math.max(0, Math.sin(ph + i * Math.PI / 2)) * 0.12, z + Math.sin(ph + i * Math.PI / 2) * 0.08]} material={dark} ink={0.02} />)}
  </group>;
};

// ---------- Clay Guardian: original terracotta protector with a lantern heart ----------
export type GuardPose = {f: number; walk?: number; walkAmt?: number; armR?: number; armL?: number; lean?: number; head?: number; heart?: number; eyes?: number; angry?: number; lift?: number; twist?: number};
export const ClayGuardian: React.FC<{position: [number, number, number]; pose: GuardPose; rotation?: number; s?: number}> = ({position, pose, rotation = 0, s = 1}) => {
  const clay = toon('#ffffff', TEX.clay()), clayDark = toon('#a35a32'), stone = toon('#ffffff', TEX.cobble());
  const t = pose.f / FPS, wp = (pose.walk ?? 0) * Math.PI * 2, wa = pose.walkAmt ?? 0;
  const heart = pose.heart ?? 1, eyes = pose.eyes ?? 1; const pulse = 1 + 0.15 * Math.sin(t * 5);
  const leg = (side: number) => <group position={[side * 0.75, 1.6, 0]} rotation={[Math.sin(wp) * 0.4 * wa * side, 0, 0]}>
    <Block size={[0.95, 1.6, 1.0]} position={[0, -0.8, 0]} material={clay} ink={0.05} />
    <Block size={[1.1, 0.35, 1.25]} position={[0, -1.45, 0.08]} material={stone} ink={0.05} />
  </group>;
  const arm = (side: number, rot: number) => <group position={[side * 1.55, 3.55, 0]} rotation={[rot, 0, side * 0.08]}>
    <Block size={[0.8, 0.8, 0.8]} position={[0, -0.1, 0]} material={stone} ink={0.05} />
    <Block size={[0.7, 1.4, 0.75]} position={[0, -1.0, 0]} material={clay} ink={0.05} />
    <Block size={[0.85, 1.0, 0.9]} position={[0, -2.1, 0]} material={clay} ink={0.05} />
    <Block size={[1.0, 0.6, 1.0]} position={[0, -2.85, 0]} material={stone} ink={0.05} />
  </group>;
  return <group position={[position[0], position[1] + Math.abs(Math.sin(wp)) * 0.12 * wa + (pose.lift ?? 0), position[2]]} rotation={[0, rotation, 0]} scale={s}>
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.02, 0]}><circleGeometry args={[1.8, 20]} /><meshBasicMaterial color="#000" transparent opacity={0.28} depthWrite={false} /></mesh>
    {leg(-1)}{leg(1)}
    <group position={[0, 1.6, 0]} rotation={[pose.lean ?? 0, pose.twist ?? 0, 0]}>
      <Block size={[2.4, 2.2, 1.5]} position={[0, 1.2, 0]} material={clay} ink={0.06} />
      <Block size={[2.7, 0.5, 1.7]} position={[0, 2.35, 0]} material={stone} ink={0.05} />
      {/* lantern heart */}
      <group position={[0, 1.25, 0.76]}>
        <Block size={[0.95, 0.95, 0.1]} material={toon('#3a2418')} ink={0.03} />
        <mesh geometry={plane} position={[0, 0, 0.2]} scale={[2.6 * pulse * heart, 2.6 * pulse * heart, 1]} material={halo('#ffb347', 0.9)} />
        <mesh geometry={plane} position={[0, 0, 0.07]} scale={[0.5, 0.5, 1]} material={glow('#ffe7a8')} />
        {[-0.2, 0, 0.2].map((x) => <Block key={x} size={[0.06, 0.8, 0.06]} position={[x, 0, 0.1]} material={toon('#3a2418')} ink={0} />)}
        <pointLight position={[0, 0, 1]} color="#ffaa44" intensity={heart * 14 * pulse} distance={10} decay={1.5} />
      </group>
      {arm(-1, pose.armL ?? Math.sin(wp) * 0.3 * wa)}{arm(1, pose.armR ?? -Math.sin(wp) * 0.3 * wa)}
      {/* head */}
      <group position={[0, 2.6, 0.1]} rotation={[pose.head ?? 0, 0, 0]}>
        <Block size={[1.3, 1.1, 1.15]} position={[0, 0.5, 0]} material={clay} ink={0.05} />
        <Block size={[1.4, 0.22, 0.3]} position={[0, 0.78 - (pose.angry ?? 0) * 0.08, 0.5]} rotation={[0, 0, 0]} material={clayDark} ink={0.03} />
        {[-0.3, 0.3].map((x) => <group key={x} position={[x, 0.5, 0.58]} rotation={[0, 0, (x > 0 ? 1 : -1) * 0.35 * (pose.angry ?? 0)]}>
          <mesh geometry={plane} scale={[0.34, 0.14 * eyes, 1]} material={glow('#ffd36b')} />
          <mesh geometry={plane} scale={[1.1, 0.8 * eyes, 1]} position={[0, 0, 0.01]} material={halo('#ff9a3c', 0.9)} />
        </group>)}
        <Block size={[0.5, 0.12, 0.05]} position={[0, 0.15, 0.58]} material={toon('#5a2a14')} ink={0} />
      </group>
    </group>
  </group>;
};

// ---------- the Cursor (the "player") ----------
let cursorGeo: THREE.ExtrudeGeometry | null = null;
function getCursorGeo() {
  if (cursorGeo) return cursorGeo;
  const s = new THREE.Shape(); const P: [number, number][] = [[0, 0], [0, -1.7], [0.42, -1.32], [0.72, -1.98], [0.98, -1.86], [0.7, -1.22], [1.22, -1.2]];
  s.moveTo(...P[0]); P.slice(1).forEach((p) => s.lineTo(...p)); s.closePath();
  cursorGeo = new THREE.ExtrudeGeometry(s, {depth: 0.22, bevelEnabled: true, bevelSize: 0.05, bevelThickness: 0.05, bevelSegments: 1}); cursorGeo.center(); return cursorGeo;
}
export const Cursor: React.FC<{position: [number, number, number]; s?: number; press?: number; f: number; rotation?: [number, number, number]; glowAmt?: number}> = ({position, s = 1, press = 0, f, rotation = [0, 0, 0.0], glowAmt = 1}) => {
  const g = getCursorGeo(); const t = f / FPS;
  const wob = Math.sin(t * 1.6) * 0.04;
  const sc = s * (1 - press * 0.18);
  return <group position={position} rotation={[rotation[0], rotation[1], rotation[2] + wob]} scale={sc}>
    <mesh geometry={g} material={glow('#ffffff')} />
    <mesh geometry={g} scale={1.12} position={[0, 0, -0.03]} ><meshBasicMaterial color="#14101c" side={THREE.BackSide} /></mesh>
    <mesh position={[0, 0, -0.3]} scale={[6 * glowAmt, 6 * glowAmt, 1]} geometry={plane} material={halo('#7fdcff', 0.7)} />
  </group>;
};

// ---------- particles ----------
export const Motes: React.FC<{f: number; n?: number; center?: [number, number, number]; spread?: [number, number, number]; color?: string; size?: number; seed?: number; opacity?: number}> = ({f, n = 40, center = [0, 2, 0], spread = [8, 4, 8], color = '#fff3c8', size = 0.05, seed = 2, opacity = 0.8}) => {
  const P = useMemo(() => { const R = rng(seed); return Array.from({length: n}).map(() => [R(), R(), R(), R()]); }, [n, seed]);
  const t = f / FPS; const m = glow(color, opacity);
  return <>{P.map(([a, b, c, d], i) => <mesh key={i} geometry={plane} material={m} scale={size * (0.6 + d)}
    position={[center[0] + (a - 0.5) * spread[0] + Math.sin(t * 0.5 + i) * 0.3, center[1] + (((b + t * 0.03 * (0.5 + d)) % 1) - 0.5) * spread[1], center[2] + (c - 0.5) * spread[2] + Math.cos(t * 0.4 + i) * 0.3]} />)}</>;
};
// burst of cubes from origin starting at f0
export const Poof: React.FC<{f: number; f0: number; origin: [number, number, number]; color?: string; color2?: string; n?: number; power?: number; seed?: number; life?: number}> = ({f, f0, origin, color = '#b45cff', color2 = '#ffd6ff', n = 22, power = 2.4, seed = 5, life = 22}) => {
  const P = useMemo(() => { const R = rng(seed); return Array.from({length: n}).map(() => { const th = R() * Math.PI * 2, ph = R() * Math.PI * 0.5; return [Math.cos(th) * Math.cos(ph), Math.sin(ph) + 0.3, Math.sin(th) * Math.cos(ph), R(), R()]; }); }, [n, seed]);
  const k = (f - f0) / life; if (k < 0 || k > 1) return null; const e = ease.out(k);
  const m1 = toon(color, undefined, color, 0.9), m2 = toon(color2, undefined, color2, 1.2);
  return <>{P.map(([x, y, z, r1, r2], i) => { const d = e * power * (0.6 + r1 * 0.8); const sz = (0.35 + r2 * 0.3) * (1 - k) ;
    return <mesh key={i} geometry={BOX} material={i % 3 ? m1 : m2} scale={sz} position={[origin[0] + x * d, origin[1] + y * d - k * k * 0.8, origin[2] + z * d]} rotation={[r1 * 6 + k * 4, r2 * 6 + k * 3, 0]} />; })}</>;
};
