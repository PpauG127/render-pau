import * as THREE from 'three';
import React, {useMemo} from 'react';
import {rng} from './core';

// ---------- shared gradient map (3-band cel shading, soft) ----------
let _grad: THREE.DataTexture | null = null;
export function gradientMap() {
  if (_grad) return _grad;
  const d = new Uint8Array([90, 90, 90, 255, 170, 170, 170, 255, 235, 235, 235, 255, 255, 255, 255, 255]);
  _grad = new THREE.DataTexture(d, 4, 1, THREE.RGBAFormat);
  _grad.minFilter = _grad.magFilter = THREE.NearestFilter; _grad.needsUpdate = true; return _grad;
}

// ---------- painted procedural textures (storybook voxel, not pixel-art) ----------
type Painter = (g: CanvasRenderingContext2D, s: number, r: () => number) => void;
const texCache = new Map<string, THREE.Texture>();
function makeTex(key: string, paint: Painter, size = 128, seed = 1) {
  if (texCache.has(key)) return texCache.get(key)!;
  const c = document.createElement('canvas'); c.width = c.height = size; const g = c.getContext('2d')!;
  paint(g, size, rng(seed));
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  t.wrapS = t.wrapT = THREE.RepeatWrapping; texCache.set(key, t); return t;
}
const blotch = (g: CanvasRenderingContext2D, s: number, r: () => number, cols: string[], n: number, rad: [number, number]) => {
  for (let i = 0; i < n; i++) { g.fillStyle = cols[Math.floor(r() * cols.length)]; g.globalAlpha = 0.25 + r() * 0.35;
    const x = r() * s, y = r() * s, w = rad[0] + r() * (rad[1] - rad[0]); g.beginPath(); g.ellipse(x, y, w, w * (0.5 + r() * 0.6), r() * 3, 0, 7); g.fill(); }
  g.globalAlpha = 1;
};
const seam = (g: CanvasRenderingContext2D, s: number, col = 'rgba(20,12,10,0.45)', w = 5) => {
  const gr = (x0: number, y0: number, x1: number, y1: number) => { const l = g.createLinearGradient(x0, y0, x1, y1); l.addColorStop(0, col); l.addColorStop(1, 'rgba(0,0,0,0)'); return l; };
  g.fillStyle = gr(0, 0, 0, w); g.fillRect(0, 0, s, w); g.fillStyle = gr(0, s, 0, s - w); g.fillRect(0, s - w, s, w);
  g.fillStyle = gr(0, 0, w, 0); g.fillRect(0, 0, w, s); g.fillStyle = gr(s, 0, s - w, 0); g.fillRect(s - w, 0, w, s);
};
export const TEX = {
  grassTop: () => makeTex('grassTop', (g, s, r) => { g.fillStyle = '#7fb24a'; g.fillRect(0, 0, s, s); blotch(g, s, r, ['#8fc455', '#6a9c3c', '#9bcf5e', '#5f8f36'], 70, [4, 14]);
    for (let i = 0; i < 90; i++) { g.strokeStyle = r() > .5 ? '#a8d86a' : '#4f7d2c'; g.globalAlpha = .5; g.lineWidth = 1.5; const x = r() * s, y = r() * s; g.beginPath(); g.moveTo(x, y); g.lineTo(x + r() * 3 - 1.5, y - 4 - r() * 4); g.stroke(); } g.globalAlpha = 1; seam(g, s, 'rgba(30,50,10,0.35)', 4); }, 128, 2),
  grassSide: () => makeTex('grassSide', (g, s, r) => { g.fillStyle = '#9a6b45'; g.fillRect(0, 0, s, s); blotch(g, s, r, ['#875a38', '#a87a52', '#7a5032'], 50, [4, 12]);
    g.fillStyle = '#7fb24a'; g.beginPath(); g.moveTo(0, 0); g.lineTo(s, 0); for (let x = s; x >= 0; x -= 8) g.lineTo(x, 22 + r() * 12); g.closePath(); g.fill(); seam(g, s); }, 128, 3),
  dirt: () => makeTex('dirt', (g, s, r) => { g.fillStyle = '#8c5f3c'; g.fillRect(0, 0, s, s); blotch(g, s, r, ['#7a5032', '#a07048', '#6b452a'], 60, [3, 12]); seam(g, s); }, 128, 4),
  farmland: () => makeTex('farmland', (g, s, r) => { g.fillStyle = '#6e4529'; g.fillRect(0, 0, s, s); for (let y = 8; y < s; y += 22) { g.fillStyle = '#563520'; g.fillRect(0, y, s, 7); } blotch(g, s, r, ['#7d5232', '#5e3a22'], 40, [3, 9]); seam(g, s); }, 128, 5),
  planks: () => makeTex('planks', (g, s, r) => { g.fillStyle = '#c08a52'; g.fillRect(0, 0, s, s); for (let y = 0; y < s; y += 32) { g.fillStyle = r() > .5 ? '#b57e48' : '#c9955c'; g.fillRect(0, y, s, 31); g.fillStyle = 'rgba(60,30,10,.55)'; g.fillRect(0, y + 30, s, 3); const x = (r() * s) | 0; g.fillRect(x, y, 3, 31); }
    for (let i = 0; i < 40; i++) { g.strokeStyle = 'rgba(90,50,20,.25)'; g.lineWidth = 1; const y = r() * s; g.beginPath(); g.moveTo(0, y); g.bezierCurveTo(s * .3, y + 2, s * .6, y - 2, s, y + 1); g.stroke(); } seam(g, s); }, 128, 6),
  log: () => makeTex('log', (g, s, r) => { g.fillStyle = '#6b4a2f'; g.fillRect(0, 0, s, s); for (let x = 0; x < s; x += 6) { g.fillStyle = r() > .5 ? 'rgba(40,25,12,.4)' : 'rgba(140,100,60,.25)'; g.fillRect(x, 0, 3, s); } seam(g, s); }, 128, 7),
  cobble: () => makeTex('cobble', (g, s, r) => { g.fillStyle = '#6f6a66'; g.fillRect(0, 0, s, s); for (let i = 0; i < 26; i++) { const x = r() * s, y = r() * s, w = 12 + r() * 18; g.fillStyle = ['#8a8580', '#7b7672', '#9a958f', '#6a6560'][(r() * 4) | 0]; g.beginPath(); g.ellipse(x, y, w, w * .7, r() * 3, 0, 7); g.fill(); g.strokeStyle = 'rgba(30,28,26,.6)'; g.lineWidth = 2.5; g.stroke(); } seam(g, s); }, 128, 8),
  leaves: () => makeTex('leaves', (g, s, r) => { g.fillStyle = '#4f8a35'; g.fillRect(0, 0, s, s); blotch(g, s, r, ['#5f9c40', '#3f7429', '#76b24f', '#356523'], 120, [3, 10]); seam(g, s, 'rgba(20,40,10,.4)'); }, 128, 9),
  roof: () => makeTex('roof', (g, s, r) => { g.fillStyle = '#b5523b'; g.fillRect(0, 0, s, s); for (let y = 0; y < s; y += 16) for (let x = (y / 16) % 2 ? -8 : 0; x < s; x += 16) { g.fillStyle = r() > .5 ? '#c45f45' : '#a2472f'; g.fillRect(x + 1, y + 1, 14, 14); g.fillStyle = 'rgba(60,15,8,.5)'; g.fillRect(x, y + 14, 16, 2); } seam(g, s); }, 128, 10),
  roofGrey: () => makeTex('roofGrey', (g, s, r) => { g.fillStyle = '#d8d8d8'; g.fillRect(0, 0, s, s); for (let y = 0; y < s; y += 16) for (let x = (y / 16) % 2 ? -8 : 0; x < s; x += 16) { g.fillStyle = r() > .5 ? '#e8e8e8' : '#c4c4c4'; g.fillRect(x + 1, y + 1, 14, 14); g.fillStyle = 'rgba(30,30,30,.45)'; g.fillRect(x, y + 14, 16, 2); } seam(g, s); }, 128, 16),
  plaster: () => makeTex('plaster', (g, s, r) => { g.fillStyle = '#efe0c2'; g.fillRect(0, 0, s, s); blotch(g, s, r, ['#e4d2b0', '#f6ead2', '#dcc7a2'], 50, [6, 18]); seam(g, s, 'rgba(80,60,30,.25)'); }, 128, 11),
  clay: () => makeTex('clay', (g, s, r) => { g.fillStyle = '#c4703f'; g.fillRect(0, 0, s, s); blotch(g, s, r, ['#d07c49', '#b06034', '#d98d5a', '#9e5530'], 80, [3, 12]);
    g.strokeStyle = 'rgba(70,30,15,.55)'; g.lineWidth = 2; for (let i = 0; i < 4; i++) { let x = r() * s, y = r() * s; g.beginPath(); g.moveTo(x, y); for (let k = 0; k < 4; k++) { x += r() * 20 - 10; y += r() * 20; g.lineTo(x, y); } g.stroke(); } seam(g, s); }, 128, 12),
  rope: (hex: string) => makeTex('rope' + hex, (g, s, r) => { g.fillStyle = hex; g.fillRect(0, 0, s, s); g.lineWidth = 7;
    for (let k = -s; k < s * 2; k += 16) { g.strokeStyle = 'rgba(0,0,0,0.28)'; g.beginPath(); g.moveTo(k, 0); g.lineTo(k + s * 0.6, s); g.stroke(); g.strokeStyle = 'rgba(255,255,255,0.18)'; g.beginPath(); g.moveTo(k + 5, 0); g.lineTo(k + 5 + s * 0.6, s); g.stroke(); } }, 64, 15),
  cloth: (hex: string) => makeTex('cloth' + hex, (g, s, r) => { g.fillStyle = hex; g.fillRect(0, 0, s, s); g.globalAlpha = .12; for (let y = 0; y < s; y += 4) { g.fillStyle = y % 8 ? '#000' : '#fff'; g.fillRect(0, y, s, 2); } g.globalAlpha = 1; seam(g, s, 'rgba(0,0,0,.25)', 4); }, 64, 13),
  straw: () => makeTex('straw', (g, s, r) => { g.fillStyle = '#e3c06a'; g.fillRect(0, 0, s, s); for (let i = 0; i < 70; i++) { g.strokeStyle = r() > .5 ? '#c9a24c' : '#f2d98e'; g.lineWidth = 2; const x = r() * s, y = r() * s; g.beginPath(); g.moveTo(x, y); g.lineTo(x + 12, y + r() * 4 - 2); g.stroke(); } seam(g, s, 'rgba(90,60,10,.35)'); }, 64, 14),
};

// ---------- materials ----------
const matCache = new Map<string, THREE.Material>();
export function toon(color: string, map?: THREE.Texture, emissive?: string, emissiveIntensity = 1) {
  const key = color + (map?.uuid ?? '') + (emissive ?? '') + emissiveIntensity;
  if (matCache.has(key)) return matCache.get(key)!;
  const m = new THREE.MeshToonMaterial({color, map, gradientMap: gradientMap(), emissive: emissive ? new THREE.Color(emissive) : undefined, emissiveIntensity});
  matCache.set(key, m); return m;
}
export const INK_COLOR = '#1b1220';
let _ink: THREE.MeshBasicMaterial | null = null;
export const inkMat = () => (_ink ??= new THREE.MeshBasicMaterial({color: INK_COLOR, side: THREE.BackSide}));
const boxGeo = new THREE.BoxGeometry(1, 1, 1);
export const BOX = boxGeo;

// ---------- Block: box with optional ink hull ----------
export type BlockProps = {size?: [number, number, number]; position?: [number, number, number]; rotation?: [number, number, number];
  material?: THREE.Material | THREE.Material[]; color?: string; ink?: number; shadow?: boolean; children?: React.ReactNode; pivot?: [number, number, number]};
export const Block: React.FC<BlockProps> = ({size = [1, 1, 1], position = [0, 0, 0], rotation = [0, 0, 0], material, color = '#ccc', ink = 0.03, shadow = true, children, pivot}) => {
  const mat = material ?? toon(color);
  const off: [number, number, number] = pivot ? [-pivot[0], -pivot[1], -pivot[2]] : [0, 0, 0];
  return (
    <group position={position} rotation={rotation}>
      <mesh geometry={boxGeo} material={mat} scale={size} position={off} castShadow={shadow} receiveShadow={shadow} />
      {ink > 0 && <mesh geometry={boxGeo} material={inkMat()} scale={[size[0] + ink * 2, size[1] + ink * 2, size[2] + ink * 2]} position={off} />}
      {children}
    </group>
  );
};
// six-face material helper for grass blocks etc. order: +x,-x,+y,-y,+z,-z
export const faces = (side: THREE.Material, top: THREE.Material, bottom: THREE.Material) => [side, side, top, bottom, side, side];
export const useOnce = <T,>(fn: () => T) => useMemo(fn, []);
