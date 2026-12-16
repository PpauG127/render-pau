import * as THREE from 'three';
import React from 'react';
import {Block, toon, TEX} from './toon';
import {FPS, rng, noise1, clamp} from './core';

export type Expr = 'sad' | 'neutral' | 'happy' | 'surprised' | 'scared' | 'angry' | 'smug' | 'deadpan' | 'grin' | 'wonder' | 'sleepy';
export type Outfit = 'baby' | 'farmer' | 'librarian' | 'villager' | 'adventurer';
export type Look = {outfit: Outfit; skin?: string; shirt?: string; pants?: string; hair?: string; sprout?: boolean; glasses?: boolean; hat?: boolean; seed?: number; belt?: string; scarf?: string; hairStyle?: 'short' | 'long' | 'wavy'; beard?: string; brows?: number; braces?: boolean; hairLight?: string; iris?: string; lashes?: boolean; necklace?: boolean};
export type Pose = {
  f: number; // absolute frame (drives idle, blink)
  walk?: number; walkAmt?: number; // walk phase in cycles
  armL?: [number, number, number]; armR?: [number, number, number]; elbowL?: number; elbowR?: number;
  legL?: number; legR?: number; kneeL?: number; kneeR?: number;
  head?: [number, number, number]; lean?: number; twist?: number; lift?: number; squash?: number;
  droop?: number; expr?: Expr; look?: [number, number]; blink?: number; tremble?: number; mouthOpen?: number; holding?: React.ReactNode; holdingL?: React.ReactNode;
};

// ---- mouth textures ----
const mouthCache = new Map<string, THREE.Texture>();
function mouthTex(kind: string) {
  if (mouthCache.has(kind)) return mouthCache.get(kind)!;
  const c = document.createElement('canvas'); c.width = 256; c.height = 128; const g = c.getContext('2d')!;
  g.lineCap = 'round'; g.lineJoin = 'round'; g.strokeStyle = '#2a1418'; g.lineWidth = 14; g.fillStyle = '#5a1e26';
  const W = 256, H = 128, cx = 128, cy = 64;
  g.beginPath();
  switch (kind) {
    case 'line': g.moveTo(cx - 50, cy); g.lineTo(cx + 50, cy); g.stroke(); break;
    case 'smile': g.moveTo(cx - 60, cy - 14); g.quadraticCurveTo(cx, cy + 40, cx + 60, cy - 14); g.stroke(); break;
    case 'grin': case 'grinB': g.moveTo(cx - 80, cy - 24); g.quadraticCurveTo(cx, cy + 70, cx + 80, cy - 24); g.closePath(); g.fill(); g.stroke();
      g.fillStyle = '#fff'; g.beginPath(); g.moveTo(cx - 66, cy - 18); g.lineTo(cx + 66, cy - 18); g.lineTo(cx + 50, cy - 2); g.lineTo(cx - 50, cy - 2); g.closePath(); g.fill();
      if (kind === 'grinB') { g.fillStyle = '#9aa3ad'; g.fillRect(cx - 58, cy - 12, 116, 4); for (let x = -48; x <= 48; x += 16) { g.fillStyle = '#c9d0d6'; g.fillRect(cx + x - 4, cy - 15, 8, 9); g.strokeStyle = '#6c7680'; g.lineWidth = 1.5; g.strokeRect(cx + x - 4, cy - 15, 8, 9); } } break;
    case 'o': g.ellipse(cx, cy, 30, 40, 0, 0, 7); g.fill(); g.stroke(); break;
    case 'scream': g.ellipse(cx, cy, 46, 52, 0, 0, 7); g.fill(); g.stroke(); g.fillStyle = '#e07a86'; g.beginPath(); g.ellipse(cx, cy + 28, 26, 14, 0, 0, 7); g.fill(); break;
    case 'frown': g.moveTo(cx - 55, cy + 22); g.quadraticCurveTo(cx, cy - 30, cx + 55, cy + 22); g.stroke(); break;
    case 'wavy': g.moveTo(cx - 70, cy); for (let i = 0; i <= 8; i++) g.lineTo(cx - 70 + i * 17.5, cy + (i % 2 ? -12 : 12)); g.stroke(); break;
    case 'smirk': g.moveTo(cx - 55, cy + 6); g.quadraticCurveTo(cx + 10, cy + 16, cx + 62, cy - 22); g.stroke(); break;
    case 'flat': g.moveTo(cx - 40, cy + 4); g.lineTo(cx + 40, cy + 4); g.stroke(); break;
    case 'gritted': g.rect(cx - 70, cy - 22, 140, 44); g.fillStyle = '#fff'; g.fill(); g.stroke(); g.beginPath(); for (let x = -46; x <= 46; x += 23) { g.moveTo(cx + x, cy - 22); g.lineTo(cx + x, cy + 22); } g.moveTo(cx - 70, cy); g.lineTo(cx + 70, cy); g.lineWidth = 6; g.stroke(); break;
  }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; mouthCache.set(kind, t); return t;
}
const mouthMats = new Map<string, THREE.MeshBasicMaterial>();
const mouthMat = (k: string) => mouthMats.get(k) ?? (mouthMats.set(k, new THREE.MeshBasicMaterial({map: mouthTex(k), transparent: true, depthWrite: false})), mouthMats.get(k)!);
const flat = new Map<string, THREE.MeshBasicMaterial>();
const basic = (c: string) => flat.get(c) ?? (flat.set(c, new THREE.MeshBasicMaterial({color: c})), flat.get(c)!);
const plane = new THREE.PlaneGeometry(1, 1);
const circle = new THREE.CircleGeometry(0.5, 20);
let blushMat: THREE.MeshBasicMaterial | null = null;
const beardMats = new Map<string, THREE.MeshBasicMaterial>();
const beardMat = (c: string) => beardMats.get(c) ?? (beardMats.set(c, new THREE.MeshBasicMaterial({color: c, transparent: true, opacity: 0.72, depthWrite: false})), beardMats.get(c)!);

const EXPR: Record<Expr, {brow: number; browY: number; mouth: string; eye: number; pupil: number}> = {
  sad: {brow: -0.5, browY: 0.03, mouth: 'frown', eye: 0.8, pupil: 1.1},
  neutral: {brow: 0, browY: 0, mouth: 'smile', eye: 1, pupil: 1},
  happy: {brow: -0.15, browY: 0.02, mouth: 'grin', eye: 0.85, pupil: 1},
  surprised: {brow: -0.25, browY: 0.07, mouth: 'o', eye: 1.25, pupil: 0.7},
  scared: {brow: -0.55, browY: 0.05, mouth: 'wavy', eye: 1.3, pupil: 0.55},
  angry: {brow: 0.55, browY: -0.03, mouth: 'gritted', eye: 0.8, pupil: 1},
  smug: {brow: 0.12, browY: -0.01, mouth: 'smirk', eye: 0.7, pupil: 1},
  deadpan: {brow: 0.0, browY: -0.035, mouth: 'flat', eye: 0.55, pupil: 1},
  grin: {brow: -0.1, browY: 0.03, mouth: 'grin', eye: 1, pupil: 1},
  wonder: {brow: -0.3, browY: 0.05, mouth: 'o', eye: 1.15, pupil: 1.15},
  sleepy: {brow: 0.1, browY: -0.02, mouth: 'line', eye: 0.35, pupil: 1},
};

function blinkAt(f: number, seed: number) {
  // deterministic blinks every ~1.3-3.2 s, 5 frames long
  const r = rng(seed * 77 + 3); let t = r() * 40;
  while (t < f + 10) { const d = f - t; if (d >= 0 && d < 5) return Math.sin((d / 5) * Math.PI); t += 40 + r() * 56; }
  return 0;
}

export const PROP = {
  adult: {leg: 0.31, torso: 0.66, head: 0.74, arm: 0.3, w: 0.56},
  kid: {leg: 0.22, torso: 0.48, head: 0.66, arm: 0.22, w: 0.46},
  baby: {leg: 0.12, torso: 0.3, head: 0.58, arm: 0.14, w: 0.36},
};

export const Character: React.FC<{look: Look; pose: Pose; size?: 'adult' | 'kid' | 'baby'; position?: [number, number, number]; rotation?: number; scale?: number}> = ({look, pose, size = 'adult', position = [0, 0, 0], rotation = 0, scale = 1}) => {
  const P = PROP[size];
  const seed = look.seed ?? 1;
  const skin = look.skin ?? '#e2a878';
  const shirtC = look.shirt ?? (look.outfit === 'librarian' ? '#6a4c9c' : look.outfit === 'farmer' ? '#e9dcb8' : look.outfit === 'adventurer' ? '#3b6ea8' : '#c9a36b');
  const pantsC = look.pants ?? (look.outfit === 'farmer' ? '#3f7d4a' : look.outfit === 'adventurer' ? '#4a3a2c' : '#6b5a48');
  const hairC = look.hair ?? '#5a3620';
  const skinM = toon(skin), shirtM = toon('#ffffff', TEX.cloth(shirtC)), pantsM = toon('#ffffff', TEX.cloth(pantsC)), hairM = toon(hairC), shoeM = toon('#3a2a20');
  const f = pose.f, t = f / FPS;
  const wp = (pose.walk ?? 0) * Math.PI * 2, wa = pose.walkAmt ?? 0;
  const breath = Math.sin(t * 2.4 + seed) * 0.012;
  const trem = pose.tremble ?? 0;
  const tx = trem * 0.025 * noise1(t * 40, seed), tr = trem * 0.04 * noise1(t * 37, seed + 5);
  const bob = Math.abs(Math.sin(wp)) * 0.06 * wa;
  const legSw = Math.sin(wp) * 0.65 * wa;
  const ex = EXPR[pose.expr ?? 'neutral'];
  const blink = (pose.blink ?? 0) < 0 ? 0 : Math.max(pose.blink ?? 0, blinkAt(f, seed));
  const lookv = pose.look ?? [0, 0];
  const sq = pose.squash ?? 0; // + squash, - stretch
  const hipY = P.leg * 2;
  const robe = look.outfit === 'librarian';
  const legPart = (side: number, rot: number, knee: number) => (
    <group position={[side * P.w * 0.23, hipY, 0]} rotation={[rot, 0, 0]}>
      <Block size={[P.w * 0.4, P.leg, P.w * 0.42]} position={[0, -P.leg / 2, 0]} material={pantsM} ink={0.022} />
      <group position={[0, -P.leg, 0]} rotation={[knee, 0, 0]}>
        <Block size={[P.w * 0.38, P.leg, P.w * 0.4]} position={[0, -P.leg / 2, 0]} material={pantsM} ink={0.022} />
        <Block size={[P.w * 0.42, P.leg * 0.28, P.w * 0.5]} position={[0, -P.leg + P.leg * 0.14, 0.03]} material={shoeM} ink={0.022} />
      </group>
    </group>
  );
  const armPart = (side: number, rot: [number, number, number], elbow: number, held?: React.ReactNode) => (
    <group position={[side * (P.w / 2 + P.w * 0.15), P.torso * 0.88, 0]} rotation={rot}>
      <Block size={[P.w * 0.3, P.arm, P.w * 0.3]} position={[0, -P.arm / 2, 0]} material={shirtM} ink={0.022} />
      <group position={[0, -P.arm, 0]} rotation={[elbow, 0, 0]}>
        <Block size={[P.w * 0.28, P.arm, P.w * 0.28]} position={[0, -P.arm / 2, 0]} material={robe ? shirtM : skinM} ink={0.022} />
        <Block size={[P.w * 0.3, P.w * 0.28, P.w * 0.3]} position={[0, -P.arm - P.w * 0.1, 0]} material={skinM} ink={0.022} />
        {held && <group position={[0, -P.arm - P.w * 0.12, 0]} rotation={[-(rot[0] + elbow), 0, -rot[2]]}><group position={[0, -0.02, 0.06]}>{held}</group></group>}
      </group>
    </group>
  );
  const H = P.head;
  const fz = H / 2 + 0.004;
  const eyeY = H * 0.06, eyeX = H * 0.2, eyeW = H * 0.2 * ex.eye ** 0.3, eyeH = H * 0.25 * ex.eye;
  const lid = clamp(blink + (1 - ex.eye) * 0.35, 0, 1);
  const browAng = ex.brow;
  blushMat ??= new THREE.MeshBasicMaterial({color: '#e8857a', transparent: true, opacity: 0.45, depthWrite: false});
  const legL = pose.legL ?? legSw, legR = pose.legR ?? -legSw;
  const kneeL = pose.kneeL ?? Math.max(0, -Math.sin(wp)) * 0.7 * wa, kneeR = pose.kneeR ?? Math.max(0, Math.sin(wp)) * 0.7 * wa;
  const armL = pose.armL ?? [-legSw * 0.8, 0, 0.08], armR = pose.armR ?? [legSw * 0.8, 0, -0.08];
  const headR = pose.head ?? [0, 0, 0];
  return (
    <group position={[position[0] + tx, position[1] + bob + (pose.lift ?? 0), position[2]]} rotation={[0, rotation, 0]} scale={[scale * (1 + sq * 0.12), scale * (1 - sq * 0.15), scale * (1 + sq * 0.12)]}>
      {/* contact shadow blob */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.012 - (pose.lift ?? 0) - bob, 0]} geometry={circle} scale={[P.w * 1.6, P.w * 1.2, 1]}>
        <meshBasicMaterial color="#000" transparent opacity={0.22 / (1 + (pose.lift ?? 0) * 2)} depthWrite={false} />
      </mesh>
      {legPart(-1, legL, kneeL)}{legPart(1, legR, kneeR)}
      <group position={[0, hipY, 0]} rotation={[pose.lean ?? 0, (pose.twist ?? 0) + Math.sin(wp) * 0.08 * wa, tr]}>
        <group scale={[1, 1 + breath, 1]}>
          <Block size={[P.w, P.torso, P.w * 0.6]} position={[0, P.torso / 2, 0]} material={shirtM} ink={0.025} />
          {look.necklace && <>
            <Block size={[P.w * 0.5, 0.018, 0.02]} position={[0, P.torso * 0.86, P.w * 0.305]} material={toon('#f2c14e', undefined, '#c99a2e', 0.3)} ink={0} />
            <Block size={[P.w * 0.36, 0.018, 0.02]} position={[0, P.torso * 0.74, P.w * 0.305]} material={toon('#f2c14e', undefined, '#c99a2e', 0.3)} ink={0} />
            <Block size={[0.06, 0.07, 0.025]} position={[0, P.torso * 0.68, P.w * 0.31]} rotation={[0, 0, 0.785]} material={toon('#f2c14e', undefined, '#c99a2e', 0.4)} ink={0.01} />
          </>}
          {look.belt && <Block size={[P.w * 1.12, P.torso * 0.13, P.w * 0.72]} position={[0, P.torso * 0.1, 0]} material={toon('#ffffff', TEX.rope(look.belt))} ink={0.02} />}
          {look.scarf && <Block size={[P.w * 0.9, P.torso * 0.14, P.w * 0.66]} position={[0, P.torso * 0.96, 0]} material={toon('#ffffff', TEX.cloth(look.scarf))} ink={0.02} />}
          {look.outfit === 'farmer' && <>
            <Block size={[P.w * 1.02, P.torso * 0.55, P.w * 0.62]} position={[0, P.torso * 0.27, 0]} material={pantsM} ink={0} />
            <Block size={[P.w * 0.12, P.torso * 0.5, 0.02]} position={[-P.w * 0.28, P.torso * 0.72, P.w * 0.31]} material={pantsM} ink={0} />
            <Block size={[P.w * 0.12, P.torso * 0.5, 0.02]} position={[P.w * 0.28, P.torso * 0.72, P.w * 0.31]} material={pantsM} ink={0} />
          </>}
          {robe && <>
            <Block size={[P.w * 1.08, P.leg * 1.55, P.w * 0.7]} position={[0, -P.leg * 0.75, 0]} material={shirtM} ink={0.025} />
            <Block size={[P.w * 0.22, P.torso * 0.98, 0.03]} position={[0, P.torso * 0.5 - P.leg * 0.3, P.w * 0.34]} material={toon('#e8c35a')} ink={0} />
          </>}
          {look.outfit === 'adventurer' && <Block size={[P.w * 0.8, P.torso * 0.8, P.w * 0.4]} position={[0, P.torso * 0.55, -P.w * 0.48]} material={toon('#8a5a32')} ink={0.022} />}
          {look.outfit === 'baby' && <Block size={[P.w * 1.05, P.torso * 0.5, P.w * 0.64]} position={[0, P.torso * 0.25, 0]} material={toon('#f4f0e6')} ink={0} />}
          {armPart(-1, armL as any, pose.elbowL ?? -0.15, pose.holdingL)}
          {armPart(1, armR as any, pose.elbowR ?? -0.15, pose.holding)}
          {/* head */}
          <group position={[0, P.torso + 0.02, 0]} rotation={headR}>
            <group position={[0, H / 2, 0]}>
              <Block size={[H, H, H]} material={skinM} ink={0.03} />
              {/* hair cap */}
              {look.outfit !== 'adventurer' && look.hairStyle !== 'wavy' && <Block size={[H * 1.04, H * 0.22, H * 1.04]} position={[0, H * 0.43, 0]} material={hairM} ink={0} />}
              {look.outfit !== 'adventurer' && look.hairStyle !== 'long' && look.hairStyle !== 'wavy' && <Block size={[H * 1.04, H * 0.5, H * 0.2]} position={[0, H * 0.2, -H * 0.43]} material={hairM} ink={0} />}
              {look.beard && <group position={[0, 0, fz + 0.0008]}>
                <mesh geometry={plane} material={beardMat(look.beard)} scale={[H * 0.86, H * 0.1, 1]} position={[0, -H * 0.45, 0]} />
                <mesh geometry={plane} material={beardMat(look.beard)} scale={[H * 0.3, H * 0.08, 1]} position={[0, -H * 0.37, 0]} />
                {[-1, 1].map((k) => <mesh key={k} geometry={plane} material={beardMat(look.beard!)} scale={[H * 0.09, H * 0.34, 1]} position={[k * H * 0.455, -H * 0.27, 0]} />)}
                <mesh geometry={plane} material={beardMat(look.beard)} scale={[H * 0.3, H * 0.035, 1]} position={[0, -H * 0.135, 0]} />
              </group>}
              {look.hairStyle === 'wavy' && <>
                <Block size={[H * 1.08, H * 0.26, H * 1.08]} position={[0, H * 0.5, -H * 0.02]} material={hairM} ink={0.02} />
                <Block size={[H * 1.06, H * 0.55, H * 0.22]} position={[0, H * 0.18, -H * 0.45]} material={hairM} ink={0} />
                {[[-0.3, 0.62, 0.1, 0.4], [0.05, 0.66, -0.05, -0.3], [0.32, 0.6, 0.15, 0.5], [-0.12, 0.58, -0.35, 0.2], [0.22, 0.57, -0.3, -0.4]].map(([x, y, z, r], i) => <Block key={i} size={[H * 0.3, H * 0.2, H * 0.34]} position={[x * H, y * H, z * H]} rotation={[0.2 * r, r, 0.35 * r]} material={hairM} ink={0.018} />)}
                {[[-0.3, 0.42, 0.5], [-0.06, 0.41, -0.35], [0.22, 0.43, 0.3]].map(([x, y, r], i) => <Block key={'f' + i} size={[H * 0.15, H * 0.15, H * 0.08]} position={[x * H, y * H, H * 0.51]} rotation={[0, 0, r]} material={hairM} ink={0.012} />)}
                {[-1, 1].map((k) => <Block key={'s' + k} size={[H * 0.08, H * 0.36, H * 0.5]} position={[k * H * 0.52, H * 0.2, -H * 0.1]} material={hairM} ink={0} />)}
              </>}
              {look.hairStyle === 'long' && (() => { const hl = toon(look.hairLight ?? hairC); const sw = Math.sin(t * 1.6 + seed) * 0.04;
                const lock = (x: number, z: number, w: number, d: number, top: number, len: number, k: number, mat: any) => <group key={`${x}${z}${k}`} position={[x, top, z]} rotation={[sw * (z < 0 ? 1 : 0.5), 0, sw * 0.5 * Math.sign(x || 1)]}>
                  {Array.from({length: 5}).map((_, j) => <Block key={j} size={[w * (1 - j * 0.05), len / 5 + H * 0.04, d]} position={[Math.sin(j * 1.9 + k) * H * 0.08, -len / 10 - j * len / 5, Math.cos(j * 1.3 + k) * H * 0.03]} material={j % 2 ? mat : hairM} ink={0.018} />)}</group>;
                return <>
                  <Block size={[H * 1.1, H * 0.3, H * 1.1]} position={[0, H * 0.42, -H * 0.02]} material={hairM} ink={0.02} />
                  <Block size={[H * 0.62, H * 0.16, H * 0.14]} position={[-H * 0.2, H * 0.3, H * 0.5]} rotation={[0, 0, 0.32]} material={hl} ink={0.015} />
                  <Block size={[H * 0.36, H * 0.13, H * 0.14]} position={[H * 0.33, H * 0.33, H * 0.5]} rotation={[0, 0, -0.18]} material={hairM} ink={0.015} />
                  {lock(0, -H * 0.5, H * 1.14, H * 0.24, H * 0.42, H * 2.0, 0, hl)}
                  {lock(-H * 0.33, -H * 0.4, H * 0.5, H * 0.26, H * 0.4, H * 2.1, 1, hairM)}
                  {lock(H * 0.33, -H * 0.4, H * 0.5, H * 0.26, H * 0.4, H * 2.05, 2, hl)}
                  {lock(-H * 0.6, -H * 0.05, H * 0.2, H * 0.6, H * 0.4, H * 1.6, 3, hl)}
                  {lock(H * 0.6, -H * 0.05, H * 0.2, H * 0.6, H * 0.4, H * 1.55, 4, hairM)}
                  {lock(-H * 0.55, H * 0.28, H * 0.2, H * 0.3, H * 0.2, H * 1.7, 5, hairM)}
                  {lock(H * 0.55, H * 0.28, H * 0.2, H * 0.3, H * 0.2, H * 1.65, 6, hl)}
                </>; })()}
              {look.outfit === 'adventurer' && <>
                <Block size={[H * 1.08, H * 0.45, H * 1.08]} position={[0, H * 0.32, 0]} material={toon('#9aa3ad')} ink={0.025} />
                <Block size={[H * 1.1, H * 0.08, H * 0.2]} position={[0, H * 0.1, H * 0.48]} material={toon('#6c7680')} ink={0.015} />
              </>}
              {/* face */}
              {[-1, 1].map((s) => (
                <group key={s} position={[s * eyeX, eyeY, fz]}>
                  <mesh geometry={plane} material={basic('#1b1220')} scale={[eyeW + 0.035, eyeH + 0.035, 1]} position={[0, 0, -0.001]} />
                  <mesh geometry={plane} material={basic('#fbf7ee')} scale={[eyeW, eyeH, 1]} />
                  {look.iris && <mesh geometry={plane} material={basic(look.iris)} scale={[eyeW * 0.72 * ex.pupil, eyeH * 0.74 * ex.pupil, 1]} position={[lookv[0] * eyeW * 0.25, lookv[1] * eyeH * 0.2 - eyeH * 0.05, 0.0005]} />}
                  <mesh geometry={plane} material={basic('#1d1a2a')} scale={[eyeW * (look.iris ? 0.36 : 0.5) * ex.pupil, eyeH * (look.iris ? 0.4 : 0.55) * ex.pupil, 1]} position={[lookv[0] * eyeW * 0.25, lookv[1] * eyeH * 0.2 - eyeH * 0.05, 0.001]} />
                  {look.lashes && <mesh geometry={plane} material={basic('#1b1220')} scale={[eyeW * 0.32, H * 0.05, 1]} position={[s * (eyeW * 0.5 + H * 0.03), eyeH / 2 + H * 0.005, 0.004]} rotation={[0, 0, s * 0.55]} />}
                  <mesh geometry={plane} material={basic('#ffffff')} scale={[eyeW * 0.16, eyeW * 0.16, 1]} position={[lookv[0] * eyeW * 0.25 + eyeW * 0.1, lookv[1] * eyeH * 0.2 + eyeH * 0.12, 0.002]} />
                  {/* eyelid slides down */}
                  <mesh geometry={plane} material={skinM as any} scale={[eyeW + 0.04, (eyeH + 0.04) * lid, 1]} position={[0, (eyeH + 0.04) * (1 - lid) / 2, 0.003]} />
                  {/* brow */}
                  <mesh geometry={plane} material={basic('#3a2418')} scale={[H * 0.24 * (look.brows ? 1.08 : 1), H * 0.055 * (look.brows ?? 1), 1]} position={[-s * 0.0, eyeH / 2 + H * 0.07 + ex.browY, 0.004]} rotation={[0, 0, s * browAng]} />
                  <mesh geometry={circle} material={blushMat!} scale={[H * 0.13, H * 0.08, 1]} position={[s * H * 0.06, -eyeH / 2 - H * 0.06, 0.002]} />
                </group>
              ))}
              <mesh geometry={plane} material={mouthMat(pose.mouthOpen && pose.mouthOpen > 0.5 ? 'scream' : (look.braces && ex.mouth === 'grin' ? 'grinB' : ex.mouth))} scale={[H * 0.4, H * 0.2, 1]} position={[0, -H * 0.24, fz + 0.002]} />
              {look.glasses && [-1, 1].map((s) => <group key={'g' + s} position={[s * eyeX, eyeY, fz + 0.03]}>
                <mesh geometry={plane} scale={[eyeW + 0.09, 0.025, 1]} position={[0, eyeH / 2 + 0.03, 0]} material={basic('#2a2030')} />
                <mesh geometry={plane} scale={[eyeW + 0.09, 0.025, 1]} position={[0, -eyeH / 2 - 0.03, 0]} material={basic('#2a2030')} />
                <mesh geometry={plane} scale={[0.025, eyeH + 0.085, 1]} position={[-(eyeW + 0.09) / 2, 0, 0]} material={basic('#2a2030')} />
                <mesh geometry={plane} scale={[0.025, eyeH + 0.085, 1]} position={[(eyeW + 0.09) / 2, 0, 0]} material={basic('#2a2030')} />
                {s === 1 && <mesh geometry={plane} scale={[eyeX * 2 - eyeW - 0.09, 0.025, 1]} position={[-eyeX, eyeH / 2 + 0.01, 0]} material={basic('#2a2030')} />}
              </group>)}
              {look.hat && look.outfit === 'farmer' && <group position={[0, H * 0.56, 0]} rotation={[0.06, 0, 0]}>
                <Block size={[H * 1.55, H * 0.06, H * 1.55]} material={toon('#ffffff', TEX.straw())} ink={0.02} />
                <Block size={[H * 0.95, H * 0.3, H * 0.95]} position={[0, H * 0.17, 0]} material={toon('#ffffff', TEX.straw())} ink={0.02} />
                <Block size={[H * 0.97, H * 0.07, H * 0.97]} position={[0, H * 0.06, 0]} material={toon('#c0473a')} ink={0} />
              </group>}
              {look.outfit === 'librarian' && <group position={[0, H * 0.56, 0]}>
                <Block size={[H * 1.1, H * 0.12, H * 1.1]} material={toon('#4b3473')} ink={0.02} />
                <Block size={[H * 0.7, H * 0.4, H * 0.7]} position={[0, H * 0.24, 0]} material={toon('#4b3473')} ink={0.02} />
                <Block size={[H * 0.12, H * 0.12, H * 0.12]} position={[H * 0.3, H * 0.5, 0]} material={toon('#e8c35a', undefined, '#e8c35a', 0.4)} ink={0.015} />
              </group>}
              {look.sprout && !(look.hat && look.outfit === 'farmer') && look.outfit !== 'librarian' && <group position={[0, H * (look.hairStyle === 'wavy' ? 0.68 : 0.55), 0]} rotation={[0, 0, Math.sin(t * 3 + 1) * 0.15 * (1 - (pose.droop ?? 0)) + (pose.droop ?? 0) * 1.4]}>
                <Block size={[0.04, H * 0.22, 0.04]} position={[0, H * 0.11, 0]} material={toon('#4f8a35')} ink={0.012} />
                <Block size={[H * 0.22, 0.03, H * 0.12]} position={[-H * 0.1, H * 0.22, 0]} rotation={[0, 0, 0.4]} material={toon('#7cc24f')} ink={0.012} />
                <Block size={[H * 0.22, 0.03, H * 0.12]} position={[H * 0.1, H * 0.24, 0]} rotation={[0, 0, -0.4]} material={toon('#7cc24f')} ink={0.012} />
              </group>}
            </group>
          </group>
        </group>
      </group>
    </group>
  );
};
