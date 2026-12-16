import * as THREE from 'three';
import React, {useMemo} from 'react';
import {FPS, clamp, ease, inv, keys, lerp, rng} from '../../lib/core';
import {Block, toon, TEX} from '../../lib/toon';
import {House, Well, Tree, Lantern} from '../../lib/World';
import {Bench} from '../../lib/Props';
import {Cursor} from '../../lib/Creatures';
import {restoreAt, W, F, W0, LID, goneAt, ext, WELL, HOUSES, HALL, BAKERY, STALLS, BENCH, BENCH_R, LAKE, DOCK, ISLAND, FARM, BARN, CATAPULT, HAY, MILL, TOWER, CABIN, BOARD, DIG, OAK, FOREST, HELP_ORIGIN, OFFICE} from './map';

// ---------- small texture helpers ----------
const texCache = new Map<string, THREE.Texture>();
export function canvasTex(key: string, w: number, h: number, paint: (g: CanvasRenderingContext2D) => void, nearest = false) {
  if (texCache.has(key)) return texCache.get(key)!;
  const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d')!; paint(g);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; if (nearest) { t.magFilter = THREE.NearestFilter; t.minFilter = THREE.NearestFilter; } texCache.set(key, t); return t;
}
const rep = (t: THREE.Texture, rx: number, ry: number) => { const k = t.clone(); k.wrapS = k.wrapT = THREE.RepeatWrapping; k.repeat.set(rx, ry); k.needsUpdate = true; return k; };
export const signTex = (text: string, bg = '#c08a52', fg = '#2a1a10', w = 512, h = 128) => canvasTex('sign' + text + bg, w, h, (g) => {
  g.fillStyle = bg; g.fillRect(0, 0, w, h); g.strokeStyle = 'rgba(40,20,10,.6)'; g.lineWidth = 10; g.strokeRect(5, 5, w - 10, h - 10);
  g.fillStyle = fg; g.font = `bold ${Math.floor(h * 0.55)}px Lilita, sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(text, w / 2, h / 2 + 4); });
const gridTex = () => canvasTex('wallgrid', 64, 64, (g) => { g.clearRect(0, 0, 64, 64); g.strokeStyle = 'rgba(150,240,255,1)'; g.lineWidth = 4; g.strokeRect(2, 2, 60, 60); g.fillStyle = 'rgba(120,220,255,0.18)'; g.fillRect(4, 4, 56, 56); });
const hitTex = () => canvasTex('wallhit', 512, 512, (g) => { const R = g.createRadialGradient(256, 256, 10, 256, 256, 256); R.addColorStop(0, 'rgba(190,250,255,1)'); R.addColorStop(0.6, 'rgba(120,220,255,0.55)'); R.addColorStop(1, 'rgba(120,220,255,0)');
  g.fillStyle = R; g.fillRect(0, 0, 512, 512); g.globalCompositeOperation = 'destination-in'; g.fillStyle = '#fff'; for (let x = 0; x < 512; x += 64) for (let y = 0; y < 512; y += 64) { g.clearRect(x, y, 64, 64); g.fillRect(x, y, 64, 5); g.fillRect(x, y, 5, 64); g.globalAlpha = 0.25; g.fillRect(x + 5, y + 5, 59, 59); g.globalAlpha = 1; } });
const crackTex = () => canvasTex('crack', 512, 512, (g) => { const r = rng(9); g.strokeStyle = 'rgba(255,255,255,1)'; g.lineWidth = 6; g.lineCap = 'round';
  for (let k = 0; k < 9; k++) { let x = 256, y = 256; const a0 = k / 9 * Math.PI * 2; g.beginPath(); g.moveTo(x, y); for (let s = 0; s < 7; s++) { const a = a0 + (r() - 0.5) * 0.9; x += Math.cos(a) * 40; y += Math.sin(a) * 40; g.lineTo(x, y); } g.stroke(); } });
export const boardTex = () => canvasTex('board', 512, 384, (g) => { const r = rng(4); g.fillStyle = '#2e3a2e'; g.fillRect(0, 0, 512, 384); g.strokeStyle = '#8a5a32'; g.lineWidth = 16; g.strokeRect(8, 8, 496, 368);
  g.fillStyle = '#f4ead6'; g.font = 'bold 40px Lilita, sans-serif'; g.fillText('PLANS', 200, 56);
  for (let i = 0; i < 16; i++) { const x = 30 + (i % 4) * 118, y = 80 + Math.floor(i / 4) * 72; g.fillStyle = ['#f4ead6', '#ffe9a0', '#cfe8ff'][i % 3]; g.save(); g.translate(x + 50, y + 30); g.rotate((r() - 0.5) * 0.2); g.fillRect(-50, -28, 100, 56);
    g.strokeStyle = '#555'; g.lineWidth = 3; g.beginPath(); for (let k = 0; k < 4; k++) { g.moveTo(-40 + r() * 20, -18 + k * 11); g.lineTo(10 + r() * 30, -18 + k * 11); } g.stroke();
    g.strokeStyle = '#d23a2a'; g.lineWidth = 6; g.beginPath(); g.moveTo(-40, -22); g.lineTo(40, 22); g.moveTo(40, -22); g.lineTo(-40, 22); g.stroke(); g.restore(); } });
const pixGrass = () => canvasTex('pixgrass', 32, 32, (g) => { const r = rng(3); for (let x = 0; x < 32; x++) for (let y = 0; y < 32; y++) { g.fillStyle = ['#7fb24a', '#86ba50', '#76a844', '#8cc055', '#6fa040'][Math.floor(r() * 5)]; g.fillRect(x, y, 1, 1); } g.fillStyle = 'rgba(30,50,10,0.25)'; g.fillRect(0, 31, 32, 1); g.fillRect(31, 0, 1, 32); }, true);
const pixDirt = () => canvasTex('pixdirt', 32, 32, (g) => { const r = rng(5); for (let x = 0; x < 32; x++) for (let y = 0; y < 32; y++) { g.fillStyle = ['#8a5a38', '#9a6b45', '#7a5032', '#a87a52'][Math.floor(r() * 4)]; g.fillRect(x, y, 1, 1); } for (let x = 0; x < 32; x++) { g.fillStyle = ['#6fa040', '#7fb24a'][x % 2]; g.fillRect(x, 0, 1, 3 + (x * 7 % 3)); } }, true);
const pixWater = () => canvasTex('pixwater', 32, 32, (g) => { const r = rng(8); for (let x = 0; x < 32; x++) for (let y = 0; y < 32; y++) { g.fillStyle = ['#3b7fc4', '#4a8fd4', '#3474b8', '#5a9fe0'][Math.floor(r() * 4)]; g.fillRect(x, y, 1, 1); } }, true);
const pixPath = () => canvasTex('pixpath', 32, 32, (g) => { const r = rng(6); for (let x = 0; x < 32; x++) for (let y = 0; y < 32; y++) { g.fillStyle = ['#c9a26a', '#b8925c', '#d4b07a', '#a8844f'][Math.floor(r() * 4)]; g.fillRect(x, y, 1, 1); } }, true);

// ---------- deletion / restoration ----------
export function delState(e: number, f: number): number { // 1 = present, 0 = gone
  const g = goneAt(e); if (f < g) return 1; if (f < g + 14) return 1 - (f - g) / 14;
  const r = restoreAt(e); if (f >= r + 20) return 1; if (f >= r) return ease.out((f - r) / 20); return 0; }
export const Del: React.FC<{e: number; f: number; at: [number, number, number]; children: React.ReactNode}> = ({e, f, at, children}) => {
  const s = delState(e, f); if (s <= 0.001) return null; const g = goneAt(e); const dying = f >= g && f < g + 14;
  return <group position={at}><group scale={[1, Math.max(0.02, s), 1]}>{children}</group>{dying && <Pixels f={f - g} />}</group>;
};
const pixMat = new THREE.MeshBasicMaterial({color: '#9ef0ff', transparent: true});
const Pixels: React.FC<{f: number}> = ({f}) => { const R = rng(13); const k = f / 14; const m = pixMat; m.opacity = 1 - k;
  return <>{Array.from({length: 26}).map((_, i) => { const x = (R() - 0.5) * 4, y = R() * 4, z = (R() - 0.5) * 4, up = 1 + R() * 2; return <mesh key={i} material={m} position={[x, y + up * k * 2.5, z]} scale={0.28 * (1 - k * 0.6)}><boxGeometry /></mesh>; })}</>; };

// ---------- ground & water ----------
const GroundBox: React.FC<{half: number}> = ({half}) => {
  const key = Math.round(half * 4) / 4; const tm = useMemo(() => rep(pixGrass(), key * 2, key * 2), [key]); const sm = useMemo(() => rep(pixDirt(), key * 2, 2), [key]);
  const mt = useMemo(() => [toon('#ffffff', sm), toon('#ffffff', sm), toon('#ffffff', tm), toon('#4a3020'), toon('#ffffff', sm), toon('#ffffff', sm)], [tm, sm]);
  return <mesh position={[0, -1, 0]} material={mt} receiveShadow><boxGeometry args={[half * 2, 2, half * 2]} /></mesh>;
};
const Water: React.FC<{x0: number; x1: number; z0: number; z1: number; f: number}> = ({x0, x1, z0, z1, f}) => {
  const t = useMemo(() => rep(pixWater(), Math.max(1, x1 - x0), Math.max(1, z1 - z0)), [x0, x1, z0, z1]); t.offset.set((f / FPS) * 0.15, 0); const m = useMemo(() => toon('#ffffff', t), [t]);
  if (x1 <= x0 || z1 <= z0) return null;
  return <mesh position={[(x0 + x1) / 2, 0.03, (z0 + z1) / 2]} material={m} receiveShadow><boxGeometry args={[x1 - x0, 0.1, z1 - z0]} /></mesh>; };
const Path: React.FC<{x0: number; x1: number; z0: number; z1: number}> = ({x0, x1, z0, z1}) => { const t = useMemo(() => rep(pixPath(), x1 - x0, z1 - z0), [x0, x1, z0, z1]);
  return <mesh position={[(x0 + x1) / 2, 0.012, (z0 + z1) / 2]} rotation={[-Math.PI / 2, 0, 0]} material={toon('#ffffff', t)} receiveShadow><planeGeometry args={[x1 - x0, z1 - z0]} /></mesh>; };

// ---------- buildings & props ----------
const Sign: React.FC<{text: string; w?: number; h?: number; position: [number, number, number]; rotation?: number; bg?: string}> = ({text, w = 2.4, h = 0.6, position, rotation = 0, bg}) =>
  <group position={position} rotation={[0, rotation, 0]}><Block size={[w + 0.1, h + 0.1, 0.08]} material={toon('#8a5a32')} ink={0.02} /><mesh position={[0, 0, 0.045]}><planeGeometry args={[w, h]} /><meshBasicMaterial map={signTex(text, bg)} /></mesh></group>;
const Stall: React.FC<{p: [number, number]; f: number}> = ({p}) => <group position={[p[0], 0, p[1]]} rotation={[0, -Math.PI / 2, 0]}>
  <Block size={[2.2, 0.9, 1.0]} position={[0, 0.45, 0]} material={toon('#ffffff', TEX.planks())} ink={0.03} />
  {[[-1, -0.45], [1, -0.45], [-1, 0.45], [1, 0.45]].map(([a, b], i) => <Block key={i} size={[0.12, 2.4, 0.12]} position={[a, 1.2, b]} material={toon('#ffffff', TEX.log())} ink={0.02} />)}
  {[0, 1, 2, 3, 4].map((k) => <Block key={k} size={[0.46, 0.1, 1.3]} position={[-0.92 + k * 0.46, 2.45, 0]} rotation={[0.12, 0, 0]} material={toon(k % 2 ? '#fff4e0' : '#e8556a')} ink={0.02} />)}
  {[-0.6, 0, 0.6].map((x, i) => <Block key={'b' + i} size={[0.42, 0.18, 0.2]} position={[x, 0.99, 0.1]} rotation={[0, 0.3, 0]} material={toon('#d49a52')} ink={0.015} />)}
</group>;
export const Mill: React.FC<{f: number}> = ({f}) => <group>
  <Block size={[3, 6, 3]} position={[0, 3, 0]} material={toon('#ffffff', TEX.plaster())} ink={0.04} />
  <Block size={[3.4, 1.2, 3.4]} position={[0, 6.6, 0]} material={toon('#ffffff', TEX.roof())} ink={0.04} />
  <group position={[0, 5, 1.7]} rotation={[0, 0, f / FPS * 0.8]}>{[0, 1, 2, 3].map((k) => <group key={k} rotation={[0, 0, k * Math.PI / 2]}><Block size={[0.3, 3.4, 0.1]} position={[0, 1.8, 0]} material={toon('#ffffff', TEX.planks())} ink={0.02} /><Block size={[0.9, 2.6, 0.06]} position={[0.55, 2.1, 0]} material={toon('#f4ead6')} ink={0.015} /></group>)}</group>
</group>;
export const Tower: React.FC = () => <group>
  {[[-1, -1], [1, -1], [-1, 1], [1, 1]].map(([a, b], i) => <Block key={i} size={[0.3, 8, 0.3]} position={[a, 4, b]} material={toon('#ffffff', TEX.log())} ink={0.03} />)}
  <Block size={[2.6, 0.25, 2.6]} position={[0, 8, 0]} material={toon('#ffffff', TEX.planks())} ink={0.03} />
  {[[0, -1.25, 2.6, 0.1], [0, 1.25, 2.6, 0.1], [-1.25, 0, 0.1, 2.6], [1.25, 0, 0.1, 2.6]].map(([x, z, w, d], i) => <Block key={'r' + i} size={[w, 0.7, d]} position={[x, 8.5, z]} material={toon('#ffffff', TEX.planks())} ink={0.02} />)}
  <Block size={[3.0, 1.0, 3.0]} position={[0, 9.9, 0]} material={toon('#ffffff', TEX.roof())} ink={0.03} />
  {Array.from({length: 9}).map((_, i) => <Block key={'l' + i} size={[0.8, 0.08, 0.08]} position={[0, 0.5 + i * 0.85, 1.1]} material={toon('#8a5a32')} ink={0.01} />)}
</group>;
export const Cabin: React.FC<{lit?: number}> = ({lit = 0}) => <group>
  <House position={[0, 0, 0]} w={4} d={4} h={2.6} lit={lit} />
  <Block size={[4.2, 0.15, 1.4]} position={[0, 0.08, 2.7]} material={toon('#ffffff', TEX.planks())} ink={0.02} />
</group>;
export const PlanBoard: React.FC<{position: [number, number, number]; rotation?: number}> = ({position, rotation = 0}) => <group position={position} rotation={[0, rotation, 0]}>
  {[-1.05, 1.05].map((x) => <Block key={x} size={[0.12, 2.2, 0.12]} position={[x, 1.1, 0]} material={toon('#ffffff', TEX.log())} ink={0.02} />)}
  <Block size={[2.1, 1.6, 0.08]} position={[0, 1.45, 0]} material={toon('#2e3a2e')} ink={0.02} />
  <mesh position={[0, 1.45, 0.045]}><planeGeometry args={[2.0, 1.5]} /><meshBasicMaterial map={boardTex()} /></mesh>
</group>;
export const Hay: React.FC<{n?: number}> = ({n = 5}) => { const m = toon('#e8c45a', TEX.planks()); const P: [number, number, number][] = [[0, 0.45, 0], [0.95, 0.45, 0], [-0.95, 0.45, 0], [0.45, 1.35, 0], [-0.45, 1.35, 0], [0, 0.45, 0.95], [0, 0.45, -0.95]];
  return <>{P.slice(0, n).map((p, i) => <Block key={i} size={[0.9, 0.9, 0.9]} position={p} material={m} ink={0.02} />)}</>; };
const Pumpkin: React.FC<{p: [number, number, number]}> = ({p}) => <group position={p}><Block size={[0.5, 0.4, 0.5]} position={[0, 0.2, 0]} material={toon('#e8832c')} ink={0.02} /><Block size={[0.08, 0.14, 0.08]} position={[0, 0.46, 0]} material={toon('#4f7a2a')} ink={0} /></group>;
const Crops: React.FC<{f: number}> = ({f}) => { const g = toon('#5fae3a'), dirt = toon('#7a5032');
  return <>{Array.from({length: 4}).map((_, r) => <group key={r}><Block size={[10, 0.12, 0.9]} position={[19, 0.06, 16 + r * 1.6]} material={dirt} ink={0} shadow={false} />
    {Array.from({length: 10}).map((_, i) => <Block key={i} size={[0.3, 0.35 + ((i + r) % 3) * 0.08, 0.3]} position={[14.5 + i, 0.3, 16 + r * 1.6]} rotation={[0, 0, Math.sin(f / 22 + i + r) * 0.08]} material={g} ink={0.01} />)}</group>)}</>; };
const FenceLine: React.FC<{a: [number, number]; b: [number, number]}> = ({a, b}) => { const n = Math.max(1, Math.round(Math.hypot(b[0] - a[0], b[1] - a[1]) / 1.6)); const ang = Math.atan2(b[1] - a[1], b[0] - a[0]); const m = toon('#ffffff', TEX.planks());
  return <>{Array.from({length: n + 1}).map((_, i) => { const x = lerp(a[0], b[0], i / n), z = lerp(a[1], b[1], i / n); return <Block key={i} size={[0.16, 1.0, 0.16]} position={[x, 0.5, z]} material={m} ink={0.015} />; })}
    {[0.4, 0.8].map((y) => <Block key={y} size={[Math.hypot(b[0] - a[0], b[1] - a[1]), 0.1, 0.08]} position={[(a[0] + b[0]) / 2, y, (a[1] + b[1]) / 2]} rotation={[0, -ang, 0]} material={m} ink={0.01} />)}</>; };

export const HelpLetters: React.FC<{f: number; built: number}> = ({built}) => { // built 0..1 progressive
  const L: Record<string, string[]> = {H: ['X.X', 'X.X', 'XXX', 'X.X', 'X.X'], E: ['XXX', 'X..', 'XX.', 'X..', 'XXX'], Lt: ['X..', 'X..', 'X..', 'X..', 'XXX'], P: ['XXX', 'X.X', 'XXX', 'X..', 'X..']};
  const cells: [number, number][] = []; ['H', 'E', 'Lt', 'P'].forEach((k, li) => L[k].forEach((row, r) => row.split('').forEach((c, ci) => { if (c === 'X') cells.push([HELP_ORIGIN[0] + li * 4.2 + ci * 0.95, HELP_ORIGIN[1] + r * 0.82]); })));
  const n = Math.floor(cells.length * clamp(built)); const m = toon('#fff4d8');
  return <>{cells.slice(0, n).map(([x, z], i) => <Block key={i} size={[0.9, 0.22, 0.78]} position={[x, 0.11, z]} material={m} ink={0.015} />)}</>;
};

// ---------- the invisible wall ----------
export type Hit = {f0: number; p: [number, number, number]; face: 'x+' | 'x-' | 'z+' | 'z-' | 'top'; s?: number};
const faceRot = (face: Hit['face']): [number, number, number] => face === 'x+' ? [0, -Math.PI / 2, 0] : face === 'x-' ? [0, Math.PI / 2, 0] : face === 'z+' ? [0, Math.PI, 0] : face === 'z-' ? [0, 0, 0] : [Math.PI / 2, 0, 0];
export const WallFX: React.FC<{f: number; vis?: number; hits?: Hit[]; crack?: number; shatter?: number}> = ({f, vis = 0, hits = [], crack = 0, shatter = 0}) => {
  const w = W(f); const half = w > 100 ? 10.2 : w;
  const gm = useMemo(() => new THREE.MeshBasicMaterial({transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending}), []);
  const g = gridTex(); const key = Math.round(half * 4); const gt = useMemo(() => rep(g, half * 2, LID), [key]); gm.map = gt; gm.opacity = vis * (0.55 + 0.15 * Math.sin(f / 6)) * (1 - shatter);
  const hm = useMemo(() => new THREE.MeshBasicMaterial({map: hitTex(), transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending}), []);
  const cm = useMemo(() => new THREE.MeshBasicMaterial({map: crackTex(), transparent: true, depthWrite: false, side: THREE.DoubleSide}), []); cm.opacity = clamp(crack * 1.5) * (1 - shatter);
  if (w > 100 && shatter >= 1) return null;
  const sides: [[number, number, number], [number, number, number]][] = [[[half, LID / 2, 0], [0, -Math.PI / 2, 0]], [[-half, LID / 2, 0], [0, Math.PI / 2, 0]], [[0, LID / 2, half], [0, Math.PI, 0]], [[0, LID / 2, -half], [0, 0, 0]]];
  return <group>
    {vis > 0.01 && sides.map(([p, r], i) => <mesh key={i} position={p} rotation={r} material={gm}><planeGeometry args={[half * 2, LID]} /></mesh>)}
    {vis > 0.01 && <mesh position={[0, LID, 0]} rotation={[Math.PI / 2, 0, 0]} material={gm}><planeGeometry args={[half * 2, half * 2]} /></mesh>}
    {hits.map((h, i) => { const k = (f - h.f0) / 26; if (k < 0 || k > 1) return null; const mat = hm.clone(); mat.opacity = (1 - k) ** 1.5; const s = (h.s ?? 5) * (0.6 + k * 0.8);
      return <mesh key={i} position={h.p} rotation={faceRot(h.face)} material={mat} scale={s}><planeGeometry args={[1, 1]} /></mesh>; })}
    {crack > 0 && shatter < 1 && sides.map(([p, r], i) => <mesh key={'c' + i} position={[p[0], 6, p[2]]} rotation={r} material={cm} scale={8 + crack * 18}><planeGeometry args={[1, 1]} /></mesh>)}
    {shatter > 0 && shatter < 1 && <Shards f={f} k={shatter} half={half} />}
  </group>;
};
const shardMat = new THREE.MeshBasicMaterial({color: '#bff6ff', transparent: true});
const Shards: React.FC<{f: number; k: number; half: number}> = ({k, half}) => { const R = rng(31); const m = shardMat; m.opacity = 1 - k;
  return <>{Array.from({length: 160}).map((_, i) => { const side = i % 4; const u = (R() - 0.5) * 2 * half, y = R() * 14; const out = 1 + R() * 3;
    const x = side === 0 ? half + out * k * 6 : side === 1 ? -half - out * k * 6 : u, z = side === 2 ? half + out * k * 6 : side === 3 ? -half - out * k * 6 : u;
    return <mesh key={i} material={m} position={[side < 2 ? x : u, y - k * k * 18, side < 2 ? u : z]} rotation={[k * 5 * R(), k * 6, 0]} scale={0.5 + R() * 0.6}><boxGeometry /></mesh>; })}</>; };

// ---------- the expanded world (beyond the wall) ----------
const MTS = Array.from({length: 14}).map((_, i) => { const a = (i / 14) * Math.PI * 2 + 0.3, r = 95 + (i % 3) * 22; return {x: Math.cos(a) * r, z: Math.sin(a) * r, h: 14 + (i * 7 % 5) * 5, w: 18 + (i % 4) * 5}; });
const Beyond: React.FC<{f: number}> = ({f}) => { const k = inv(F.expand, F.expand + 120, f); if (k <= 0) return null;
  const stone = toon('#9a9aa6'), snow = toon('#f4f6ff'), grass = toon('#6fa040'); const mts = MTS;
  return <group>
    {mts.map((m, i) => { const rise = ease.out(inv(F.expand + 10 + i * 4, F.expand + 70 + i * 4, f)); return <group key={i} position={[m.x, -m.h * (1 - rise), m.z]}>
      {[0, 1, 2, 3].map((s) => <Block key={s} size={[m.w * (1 - s * 0.22), m.h / 4, m.w * (1 - s * 0.22)]} position={[0, m.h / 8 + s * m.h / 4, 0]} material={s === 3 ? snow : s === 0 ? grass : stone} ink={0.08} shadow={false} />)}</group>; })}
    <Water x0={50} x1={58} z0={-120} z1={120} f={f} />
    {ease.out(inv(F.expand + 50, F.expand + 110, f)) > 0 && <group position={[78, 0, -18]} scale={ease.out(inv(F.expand + 50, F.expand + 110, f))}>
      {[[0, 0], [7, 3], [-6, 4], [3, -7], [-4, -6]].map(([x, z], i) => <House key={i} position={[x, 0, z]} rotation={i * 0.7} roof="#5a8ad8" />)}</group>}
  </group>; };

// ---------- the whole map ----------
export type WorldOpts = {f: number; near?: [number, number]; radius?: number; night?: number; dig?: number; help?: number; noCabinLight?: boolean; hideBoard?: boolean; hideTreeOak?: boolean; catapult?: React.ReactNode};
export const Town: React.FC<WorldOpts> = ({f, near = [0, 0], radius = 999, night = 0, dig = 0, help = 0}) => {
  const w = W(f); const half = w > 100 ? lerp(10.2, 160, ease.inOut(inv(F.expand, F.expand + 110, f))) : w;
  const vis = (x: number, z: number, r = 0) => Math.hypot(x - near[0], z - near[1]) < radius + r;
  const lx1 = Math.min(LAKE.x1, half), lx0 = Math.max(LAKE.x0, -half), lz0 = Math.max(LAKE.z0, -half), lz1 = Math.min(LAKE.z1, half);
  return <group>
    <GroundBox half={half} />
    <Water x0={lx0} x1={lx1} z0={lz0} z1={lz1} f={f} />
    <Path x0={2} x1={14.5} z0={-0.9} z1={0.9} /><Path x0={-15.5} x1={-2} z0={4.4} z1={5.8} /><Path x0={-0.8} x1={0.8} z0={-14.5} z1={-4} /><Path x0={4} x1={18} z0={11} z1={12.4} /><Path x0={5} x1={28} z0={-9.8} z1={-8.6} />
    {vis(WELL[0], WELL[1], 3) && <Well position={[WELL[0], 0, WELL[1]]} />}
    {HOUSES.map((h) => vis(h.p[0], h.p[1], 4) && <Del key={h.id} e={ext(h.p[0], h.p[1], 2.5)} f={f} at={[h.p[0], 0, h.p[1]]}><House position={[0, 0, 0]} rotation={h.r} lit={night} /></Del>)}
    {vis(HALL.p[0], HALL.p[1], 6) && <Del e={ext(HALL.p[0], HALL.p[1], 4.5)} f={f} at={[HALL.p[0], 0, HALL.p[1]]}>
      <House position={[0, 0, 0]} w={HALL.w} d={HALL.d} h={HALL.h} lit={night} roof="#8a3a3a" />
      <Block size={[3, 0.3, 1.2]} position={[0, 0.15, HALL.d / 2 + 0.6]} material={toon('#ffffff', TEX.cobble())} ink={0.02} />
      <Sign text="TOWN HALL" position={[0, HALL.h + 0.6, HALL.d / 2 + 0.1]} w={3.2} h={0.7} />
      <Block size={[0.12, 4, 0.12]} position={[3.8, HALL.h + 2, 0]} material={toon('#ffffff', TEX.log())} ink={0.02} />
      <Block size={[1.2, 0.7, 0.04]} position={[4.4, HALL.h + 3.5, 0]} rotation={[0, Math.sin(f / 9) * 0.2, 0]} material={toon('#d8453a')} ink={0.01} /></Del>}
    {vis(BAKERY.p[0], BAKERY.p[1], 5) && <Del e={ext(BAKERY.p[0], BAKERY.p[1], 2.5)} f={f} at={[BAKERY.p[0], 0, BAKERY.p[1]]}>
      <House position={[0, 0, 0]} rotation={BAKERY.r} lit={night} roof="#b8695a" /><Sign text="BAKERY" position={[-2.62, 3.3, 0]} rotation={-Math.PI / 2} w={2.2} h={0.55} bg="#f4ead6" /></Del>}
    {STALLS.map((s, i) => vis(s[0], s[1], 3) && <Del key={i} e={ext(s[0], s[1], 1.2)} f={f} at={[0, 0, 0]}><Stall p={s} f={f} /></Del>)}
    {vis(BENCH[0], BENCH[1], 2) && <Del e={ext(BENCH[0], BENCH[1], 1.3)} f={f} at={[BENCH[0], 0, BENCH[1]]}><Bench position={[0, 0, 0]} rotation={BENCH_R} /></Del>}
    {night > 0.2 && [[-4, 3], [4, 3], [-4, -7], [4, -7]].map(([x, z], i) => vis(x, z, 2) && <Del key={'lan' + i} e={ext(x, z, 0.3)} f={f} at={[0, 0, 0]}><Lantern position={[x, 0, z]} on={night} f={f} /></Del>)}
    {/* lake */}
    {vis(-18, 10, 8) && <Del e={ext(DOCK.x0, DOCK.z, 0.8)} f={f} at={[0, 0, 0]}><Block size={[DOCK.x1 - DOCK.x0, 0.14, DOCK.w]} position={[(DOCK.x0 + DOCK.x1) / 2, 0.24, DOCK.z]} material={toon('#ffffff', TEX.planks())} ink={0.02} />
      {[DOCK.x0 + 0.3, (DOCK.x0 + DOCK.x1) / 2, DOCK.x1 - 0.3].map((x) => [-1, 1].map((s) => <Block key={x + 's' + s} size={[0.16, 0.6, 0.16]} position={[x, 0.1, DOCK.z + s * DOCK.w / 2]} material={toon('#ffffff', TEX.log())} ink={0.01} />))}</Del>}
    {vis(ISLAND.p[0], ISLAND.p[1], 4) && <Del e={ext(ISLAND.p[0], ISLAND.p[1], ISLAND.r)} f={f} at={[ISLAND.p[0], 0, ISLAND.p[1]]}>
      <Block size={[ISLAND.r * 2, 0.35, ISLAND.r * 2]} position={[0, 0.12, 0]} material={toon('#ffffff', pixGrass())} ink={0.03} /><Tree position={[0, 0.28, 0]} f={f} seed={5} s={0.9} /></Del>}
    {/* forest + the old oak */}
    {FOREST.map((p, i) => vis(p[0], p[1], 3) && <Del key={'t' + i} e={ext(p[0], p[1], 1)} f={f} at={[p[0], 0, p[1]]}><Tree position={[0, 0, 0]} f={f} seed={i} s={0.9 + (i % 4) * 0.12} /></Del>)}
    {vis(OAK[0], OAK[1], 4) && <Del e={ext(OAK[0], OAK[1], 1.0)} f={f} at={[OAK[0], 0, OAK[1]]}><Tree position={[0, 0, 0]} f={f} seed={99} s={1.5} /></Del>}
    {/* farm */}
    {vis(22, 24, 14) && <group>
      <Crops f={f} />
      <FenceLine a={[FARM.x0, FARM.z0 - 1]} b={[FARM.x1, FARM.z0 - 1]} /><FenceLine a={[FARM.x0, FARM.z0 - 1]} b={[FARM.x0, FARM.z1]} />
      <Del e={ext(BARN.p[0], BARN.p[1], 2.5)} f={f} at={[BARN.p[0], 0, BARN.p[1]]}><House position={[0, 0, 0]} rotation={BARN.r} roof="#a8322a" w={5} d={5} h={3.4} /></Del>
      <group position={[HAY[0], 0, HAY[1]]}><Hay n={7} /></group>
      {[[14.5, 24], [15.6, 25.2], [14.8, 27], [16, 28.5], [22, 31], [23.4, 31.6]].map(([x, z], i) => <Pumpkin key={i} p={[x, 0, z]} />)}
    </group>}
    {/* mill, tower, cabin, dig site */}
    {vis(MILL[0], MILL[1], 8) && <Del e={ext(MILL[0], MILL[1], 1.5)} f={f} at={[MILL[0], 0, MILL[1]]}><group rotation={[0, -Math.PI / 2, 0]}><Mill f={f} /></group></Del>}
    {vis(TOWER[0], TOWER[1], 8) && <Del e={ext(TOWER[0], TOWER[1], 1.5)} f={f} at={[TOWER[0], 0, TOWER[1]]}><Tower /></Del>}
    {vis(CABIN.p[0], CABIN.p[1], 6) && <Del e={ext(CABIN.p[0], CABIN.p[1], 2.2)} f={f} at={[CABIN.p[0], 0, CABIN.p[1]]}><group rotation={[0, CABIN.r, 0]}><Cabin lit={night} /></group>
      <PlanBoard position={[BOARD[0] - CABIN.p[0], 0, BOARD[1] - CABIN.p[1]]} rotation={CABIN.r} /></Del>}
    {vis(DIG[0], DIG[1], 5) && dig > 0 && <group position={[DIG[0], 0, DIG[1]]}>
      <mesh position={[0, 0.015, 0]} rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[1.4, 1.4]} /><meshBasicMaterial color="#1a0f08" /></mesh>
      {Array.from({length: Math.round(dig * 9)}).map((_, i) => <Block key={i} size={[0.7, 0.5, 0.7]} position={[-1.6 + (i % 3) * 0.6, 0.25 + Math.floor(i / 3) * 0.45, 1.3 + (i % 2) * 0.3]} material={toon('#ffffff', pixDirt())} ink={0.02} />)}</group>}
    {help > 0 && <HelpLetters f={f} built={help} />}
    <Beyond f={f} />
  </group>;
};

// ---------- interior: the Mayor's office (far away) ----------
export const Office: React.FC<{f: number; bookOpen?: number}> = ({bookOpen = 0}) => { const wood = toon('#ffffff', TEX.planks()), wall = toon('#e8dcc4');
  return <group position={[OFFICE[0], 0, OFFICE[1]]}>
    <Block size={[10, 0.2, 8]} position={[0, -0.1, 0]} material={wood} ink={0} />
    <Block size={[10, 5, 0.3]} position={[0, 2.5, -4]} material={wall} ink={0.03} /><Block size={[0.3, 5, 8]} position={[-5, 2.5, 0]} material={wall} ink={0.03} /><Block size={[0.3, 5, 8]} position={[5, 2.5, 0]} material={wall} ink={0.03} />
    <Block size={[3.2, 0.2, 1.6]} position={[0, 1.0, -1.6]} material={wood} ink={0.03} />{[[-1.4, -2.2], [1.4, -2.2], [-1.4, -1.0], [1.4, -1.0]].map(([x, z], i) => <Block key={i} size={[0.15, 1.0, 0.15]} position={[x, 0.5, z]} material={wood} ink={0.015} />)}
    {Array.from({length: 7}).map((_, i) => <Block key={'p' + i} size={[0.6, 0.06, 0.8]} position={[-0.8 + (i % 2) * 0.12, 1.14 + i * 0.07, -1.7]} rotation={[0, i * 0.2, 0]} material={toon('#f6f0e0')} ink={0.01} />)}
    <group position={[0.7, 1.14, -1.5]}><Block size={[0.7, 0.14, 0.5]} position={[0, 0.07, 0]} material={toon('#6a2a20')} ink={0.015} />
      {bookOpen > 0 && <Block size={[0.66, 0.02, 0.46]} position={[-0.33 * bookOpen, 0.15 + 0.2 * Math.sin(bookOpen * Math.PI), 0]} rotation={[0, 0, Math.PI * bookOpen]} material={toon('#6a2a20')} ink={0.01} />}</group>
    {[-3.6, -2.4].map((x) => <group key={x}><Block size={[1.1, 3.4, 0.6]} position={[x, 1.7, -3.5]} material={wood} ink={0.02} />{[0.6, 1.4, 2.2, 3.0].map((y, i) => <Block key={i} size={[0.95, 0.5, 0.4]} position={[x, y, -3.35]} material={toon(['#8a3a3a', '#3a5a8a', '#5a7a3a', '#8a6a2a'][i])} ink={0.01} />)}</group>)}
    <Block size={[1.4, 1.0, 0.06]} position={[2.6, 3.0, -3.8]} material={toon('#3a5a8a')} ink={0.02} />
    <pointLight position={[0, 3.6, 0]} intensity={14} distance={14} color="#ffd8a0" />
  </group>;
};

export const SkyArrow: React.FC<{f: number; pos: [number, number, number]; press?: number; s?: number}> = ({f, pos, press = 0, s = 7}) => <Cursor position={pos} s={s} press={press} f={f} rotation={[0.35, 0.4, 0]} />;
export const MenuPanel: React.FC<{f: number; at: [number, number, number]; hover: number; pressed: number; show: number}> = ({at, hover, pressed, show}) => { if (show <= 0) return null;
  const del = signTex('DELETE WORLD', hover === 0 ? '#ff5a4a' : '#c0392b', '#fff', 768, 160), exp = signTex('EXPAND MAP', hover === 1 ? '#6ee06e' : '#3a9a3a', '#fff', 768, 160), ttl = signTex('WORLD SETTINGS', '#20263a', '#e8f0ff', 768, 140);
  return <group position={at} scale={show}>
    <Block size={[13, 9, 0.3]} material={toon('#2a3048')} ink={0.12} />
    <mesh position={[0, 3.2, 0.17]}><planeGeometry args={[10, 1.8]} /><meshBasicMaterial map={ttl} /></mesh>
    <mesh position={[0, 0.4, 0.17 + (hover === 0 ? 0.15 : 0)]}><planeGeometry args={[10, 2.1]} /><meshBasicMaterial map={del} /></mesh>
    <mesh position={[0, -2.6, 0.17 + (hover === 1 ? 0.15 - pressed * 0.12 : 0)]}><planeGeometry args={[10, 2.1]} /><meshBasicMaterial map={exp} /></mesh>
  </group>; };
export {W0};
