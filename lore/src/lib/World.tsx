import * as THREE from 'three';
import React, {useMemo} from 'react';
import {Block, toon, TEX, faces, BOX, inkMat} from './toon';
import {rng, FPS, noise1, lerp, clamp} from './core';

// ---------------- lighting presets ----------------
export type LightSet = {skyTop: string; skyHor: string; fog: string; fogNear: number; fogFar: number; hemiSky: string; hemiGround: string; hemi: number; sun: string; sunI: number; sunDir: [number, number, number]; amb: number; stars: number; sunDisc: number};
export const LIGHTS: Record<string, LightSet> = {
  dawn: {skyTop: '#3b4f9a', skyHor: '#f3a27a', fog: '#d99a8a', fogNear: 18, fogFar: 90, hemiSky: '#b9b2e6', hemiGround: '#5a4a52', hemi: 0.9, sun: '#ffc39a', sunI: 1.6, sunDir: [-0.6, 0.35, -0.7], amb: 0.25, stars: 0.35, sunDisc: 0.6},
  day: {skyTop: '#3f86d8', skyHor: '#bfe0f7', fog: '#bcd9ef', fogNear: 25, fogFar: 120, hemiSky: '#cfe6ff', hemiGround: '#6b6a4a', hemi: 1.0, sun: '#fff1d8', sunI: 2.3, sunDir: [0.5, 0.85, 0.45], amb: 0.25, stars: 0, sunDisc: 0},
  dusk: {skyTop: '#2a2d6b', skyHor: '#ff8a4c', fog: '#c06a5a', fogNear: 15, fogFar: 80, hemiSky: '#9b7ccf', hemiGround: '#4a3040', hemi: 0.75, sun: '#ff9a55', sunI: 1.7, sunDir: [-0.8, 0.18, -0.4], amb: 0.2, stars: 0.15, sunDisc: 1},
  night: {skyTop: '#070a22', skyHor: '#26346a', fog: '#18224a', fogNear: 10, fogFar: 60, hemiSky: '#6a80d8', hemiGround: '#1a1230', hemi: 0.85, sun: '#a8bcff', sunI: 1.05, sunDir: [0.4, 0.7, -0.3], amb: 0.2, stars: 1, sunDisc: 0},
  sunrise: {skyTop: '#5a8fd8', skyHor: '#ffd08a', fog: '#f2c89a', fogNear: 18, fogFar: 100, hemiSky: '#ffe2bc', hemiGround: '#6a5040', hemi: 1.0, sun: '#ffc070', sunI: 2.4, sunDir: [-0.7, 0.3, -0.55], amb: 0.25, stars: 0, sunDisc: 1},
  interior: {skyTop: '#070a22', skyHor: '#1f2a5a', fog: '#1a1020', fogNear: 6, fogFar: 30, hemiSky: '#6a6fb0', hemiGround: '#2a1410', hemi: 0.35, sun: '#7f96e0', sunI: 0.5, sunDir: [0.2, 0.5, 1], amb: 0.12, stars: 1, sunDisc: 0},
};
const cl = (a: string, b: string, t: number) => '#' + new THREE.Color(a).lerp(new THREE.Color(b), t).getHexString();
export function mixLights(a: LightSet, b: LightSet, t: number): LightSet {
  t = clamp(t); const o: any = {};
  for (const k of Object.keys(a) as (keyof LightSet)[]) {
    const va: any = a[k], vb: any = b[k];
    o[k] = typeof va === 'string' ? cl(va, vb, t) : Array.isArray(va) ? va.map((x: number, i: number) => lerp(x, vb[i], t)) : lerp(va, vb, t);
  }
  return o;
}

// ---------------- sky dome (gradient + sun disc + stars) ----------------
const skyVS = `varying vec3 vW; void main(){ vW = normalize((modelMatrix*vec4(position,1.)).xyz - cameraPosition); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }`;
const skyFS = `uniform vec3 top; uniform vec3 hor; uniform vec3 sunDir; uniform vec3 sunCol; uniform float sunDisc; uniform float stars; varying vec3 vW;
float h(vec3 p){ return fract(sin(dot(p, vec3(12.9898,78.233,45.164)))*43758.5453); }
void main(){ vec3 d = normalize(vW); float y = clamp(d.y*1.4+0.08,0.,1.); vec3 c = mix(hor, top, pow(y,0.75));
 float s = max(dot(d, normalize(sunDir)),0.); c += sunCol*sunDisc*(smoothstep(0.9985,0.9992,s)*1.2 + pow(s,40.)*0.35 + pow(s,6.)*0.12);
 vec3 g = floor(d*260.); float st = step(0.9975, h(g)) * smoothstep(0.05,0.4,d.y); c += vec3(st)*stars*0.9;
 gl_FragColor = vec4(c,1.); }`;
export const Sky: React.FC<{L: LightSet}> = ({L}) => {
  const mat = useMemo(() => new THREE.ShaderMaterial({vertexShader: skyVS, fragmentShader: skyFS, side: THREE.BackSide, depthWrite: false, fog: false,
    uniforms: {top: {value: new THREE.Color()}, hor: {value: new THREE.Color()}, sunDir: {value: new THREE.Vector3()}, sunCol: {value: new THREE.Color()}, sunDisc: {value: 0}, stars: {value: 0}}}), []);
  mat.uniforms.top.value.set(L.skyTop); mat.uniforms.hor.value.set(L.skyHor); mat.uniforms.sunDir.value.set(...L.sunDir); mat.uniforms.sunCol.value.set(L.sun);
  mat.uniforms.sunDisc.value = L.sunDisc; mat.uniforms.stars.value = L.stars;
  return <mesh material={mat} scale={400} renderOrder={-10}><sphereGeometry args={[1, 32, 16]} /></mesh>;
};

export const Lighting: React.FC<{L: LightSet; target?: [number, number, number]; shadowSize?: number; extent?: number}> = ({L, target = [0, 0, 0], shadowSize = 2048, extent = 14}) => {
  const d = new THREE.Vector3(...L.sunDir).normalize().multiplyScalar(30);
  const light = useMemo(() => { const l = new THREE.DirectionalLight(); l.castShadow = true; l.shadow.bias = -0.0006; l.shadow.normalBias = 0.02; return l; }, []);
  light.color.set(L.sun); light.intensity = L.sunI; light.position.set(target[0] + d.x, target[1] + d.y, target[2] + d.z);
  light.target.position.set(...target); light.target.updateMatrixWorld();
  light.shadow.mapSize.set(shadowSize, shadowSize); const c = light.shadow.camera as THREE.OrthographicCamera;
  c.left = -extent; c.right = extent; c.top = extent; c.bottom = -extent; c.near = 1; c.far = 80; c.updateProjectionMatrix();
  return <>
    <primitive object={light} /><primitive object={light.target} />
    <hemisphereLight args={[L.hemiSky, L.hemiGround, L.hemi]} />
    <ambientLight intensity={L.amb} />
    <fog attach="fog" args={[L.fog, L.fogNear, L.fogFar]} />
  </>;
};

// ---------------- terrain (instanced) ----------------
export type Terrain = {heightAt: (x: number, z: number) => number};
export function makeTerrain(seed = 3, flatR = 9): Terrain {
  return {heightAt: (x, z) => { const r = Math.hypot(x, z); if (r < flatR) return 0; const n = noise1(x * 0.18 + 10, seed) + noise1(z * 0.21 + 4, seed + 2) + noise1((x + z) * 0.11, seed + 5);
    return Math.max(0, Math.round((n + 0.6) * clamp((r - flatR) / 8) * 2.2)); }};
}
export const Ground: React.FC<{size?: number; terrain: Terrain; skip?: (x: number, z: number) => boolean; farm?: (x: number, z: number) => boolean}> = ({size = 26, terrain, skip, farm}) => {
  const meshes = useMemo(() => {
    const grass = faces(toon('#ffffff', TEX.grassSide()), toon('#ffffff', TEX.grassTop()), toon('#ffffff', TEX.dirt()));
    const dirtM = toon('#ffffff', TEX.dirt()); const farmM = faces(dirtM, toon('#ffffff', TEX.farmland()), dirtM);
    const tops: THREE.Matrix4[] = [], fills: THREE.Matrix4[] = [], farms: THREE.Matrix4[] = [];
    for (let x = -size; x <= size; x++) for (let z = -size; z <= size; z++) {
      if (skip?.(x, z)) continue; const h = terrain.heightAt(x, z);
      const m = new THREE.Matrix4().makeTranslation(x, h - 0.5, z);
      if (farm?.(x, z)) { farms.push(new THREE.Matrix4().makeTranslation(x, -0.55, z)); continue; }
      tops.push(m); for (let y = h - 1; y >= Math.max(0, h - 2); y--) fills.push(new THREE.Matrix4().makeTranslation(x, y - 0.5, z));
    }
    const mk = (list: THREE.Matrix4[], mat: any) => { const im = new THREE.InstancedMesh(BOX, mat, list.length); list.forEach((m, i) => im.setMatrixAt(i, m)); im.receiveShadow = true; im.castShadow = true; im.instanceMatrix.needsUpdate = true; return im; };
    return [mk(tops, grass), mk(fills, dirtM), mk(farms, farmM)];
  }, [size, terrain]);
  return <>{meshes.map((m, i) => <primitive key={i} object={m} />)}</>;
};

// ---------------- props ----------------
export const House: React.FC<{position: [number, number, number]; rotation?: number; w?: number; d?: number; h?: number; lit?: number; door?: number; roof?: string}> = ({position, rotation = 0, w = 5, d = 5, h = 3, lit = 0, door = 0, roof}) => {
  const plaster = toon('#ffffff', TEX.plaster()), logM = toon('#ffffff', TEX.log()), roofM = roof ? toon(roof, TEX.roofGrey()) : toon('#ffffff', TEX.roof()), plank = toon('#ffffff', TEX.planks());
  const glass = toon('#3d4a6a', undefined, '#ffb347', lit * 1.6);
  const roofSteps = Math.ceil(w / 2) + 1;
  return <group position={position} rotation={[0, rotation, 0]}>
    <Block size={[w, h, d]} position={[0, h / 2, 0]} material={plaster} ink={0.04} />
    {[[-1, -1], [1, -1], [-1, 1], [1, 1]].map(([a, b], i) => <Block key={i} size={[0.42, h + 0.1, 0.42]} position={[a * w / 2, h / 2, b * d / 2]} material={logM} ink={0.03} />)}
    <Block size={[w + 0.3, 0.35, d + 0.3]} position={[0, h, 0]} material={logM} ink={0.03} />
    {Array.from({length: roofSteps}).map((_, i) => { const ww = w + 1 - i * 2 * (w / 2 + 0.5) / roofSteps; return ww > 0.3 && <Block key={'r' + i} size={[ww, 0.5, d + 1]} position={[0, h + 0.4 + i * 0.5, 0]} material={roofM} ink={0.04} />; })}
    {/* door on +z */}
    <group position={[-w * 0.18 - 0.5, 0, d / 2 + 0.03]} rotation={[0, -door * 1.3, 0]}>
      <Block size={[1, 1.9, 0.14]} position={[0.5, 0.95, 0]} material={plank} ink={0.03} />
    </group>
    <Block size={[1.0, 0.9, 0.1]} position={[w * 0.22, h * 0.58, d / 2 + 0.03]} material={glass} ink={0.05} />
    <Block size={[0.9, 0.9, 0.1]} position={[w / 2 + 0.03, h * 0.58, 0]} rotation={[0, Math.PI / 2, 0]} material={glass} ink={0.05} />
    <Block size={[0.6, 1.2, 0.6]} position={[w * 0.3, h + roofSteps * 0.5, -d * 0.2]} material={toon('#ffffff', TEX.cobble())} ink={0.03} />
  </group>;
};
export const Well: React.FC<{position: [number, number, number]}> = ({position}) => {
  const cob = toon('#ffffff', TEX.cobble()), logM = toon('#ffffff', TEX.log()), roofM = toon('#ffffff', TEX.roof());
  return <group position={position}>
    {[[-1, 0], [1, 0], [0, -1], [0, 1]].map(([a, b], i) => <Block key={i} size={[a ? 0.6 : 2.2, 1, b ? 0.6 : 2.2]} position={[a * 0.8, 0.5, b * 0.8]} material={cob} ink={0.035} />)}
    <Block size={[1.1, 0.05, 1.1]} position={[0, 0.7, 0]} material={toon('#3b7fc4', undefined, '#2a6fb4', 0.4)} ink={0} />
    {[-0.8, 0.8].map((x) => <Block key={x} size={[0.25, 1.6, 0.25]} position={[x, 1.8, 0]} material={logM} ink={0.03} />)}
    <Block size={[2.6, 0.35, 2.4]} position={[0, 2.7, 0]} material={roofM} ink={0.04} />
    <Block size={[1.6, 0.35, 2.4]} position={[0, 3.0, 0]} material={roofM} ink={0.04} />
  </group>;
};
export const Tree: React.FC<{position: [number, number, number]; f: number; s?: number; seed?: number}> = ({position, f, s = 1, seed = 1}) => {
  const logM = toon('#ffffff', TEX.log()), leafM = toon('#ffffff', TEX.leaves());
  const t = f / FPS, sway = noise1(t * 0.7 + seed, seed) * 0.035;
  return <group position={position} scale={s}>
    <Block size={[0.8, 3, 0.8]} position={[0, 1.5, 0]} material={logM} ink={0.035} />
    <group position={[0, 3, 0]} rotation={[sway, 0, sway * 0.7]}>
      <Block size={[3.4, 1.4, 3.4]} position={[0, 0.4, 0]} material={leafM} ink={0.04} />
      <Block size={[2.4, 1.2, 2.4]} position={[0, 1.5, 0]} material={leafM} ink={0.04} />
      <Block size={[1.2, 0.8, 1.2]} position={[0.3, 2.3, 0.1]} material={leafM} ink={0.035} />
    </group>
  </group>;
};
export const Fence: React.FC<{from: [number, number]; to: [number, number]}> = ({from, to}) => {
  const logM = toon('#ffffff', TEX.planks()); const n = Math.round(Math.hypot(to[0] - from[0], to[1] - from[1]));
  const ang = Math.atan2(to[1] - from[1], to[0] - from[0]);
  return <group position={[from[0], 0, from[1]]} rotation={[0, -ang, 0]}>
    {Array.from({length: n + 1}).map((_, i) => <Block key={i} size={[0.25, 1.1, 0.25]} position={[i, 0.55, 0]} material={logM} ink={0.025} />)}
    <Block size={[n, 0.15, 0.12]} position={[n / 2, 0.85, 0]} material={logM} ink={0.02} />
    <Block size={[n, 0.15, 0.12]} position={[n / 2, 0.45, 0]} material={logM} ink={0.02} />
  </group>;
};
export const Carrot: React.FC<{position?: [number, number, number]; s?: number; rot?: [number, number, number]; buried?: boolean}> = ({position = [0, 0, 0], s = 1, rot = [0, 0, 0]}) => {
  const or = toon('#f08a2c'), gr = toon('#5fae3a');
  return <group position={position} scale={s} rotation={rot}>
    <Block size={[0.26, 0.3, 0.26]} position={[0, 0.15, 0]} material={or} ink={0.025} />
    <Block size={[0.18, 0.25, 0.18]} position={[0, -0.12, 0]} material={or} ink={0.025} />
    <Block size={[0.09, 0.18, 0.09]} position={[0, -0.32, 0]} material={or} ink={0.02} />
    {[-0.35, 0, 0.35].map((a, i) => <Block key={i} size={[0.07, 0.32, 0.07]} position={[Math.sin(a) * 0.12, 0.43, 0]} rotation={[0, 0, -a]} material={gr} ink={0.015} />)}
  </group>;
};
export const CropRow: React.FC<{x0: number; x1: number; z: number; f: number; grow?: number}> = ({x0, x1, z, f, grow = 1}) => {
  const gr = toon('#5fae3a');
  return <>{Array.from({length: x1 - x0 + 1}).map((_, i) => { const sw = Math.sin(f / 20 + i) * 0.08;
    return <group key={i} position={[x0 + i, 0, z]} rotation={[0, 0, sw]} scale={grow}>
      {[-0.3, 0, 0.3].map((a, j) => <Block key={j} size={[0.08, 0.45, 0.08]} position={[Math.sin(a) * 0.15, 0.2, (j - 1) * 0.08]} rotation={[0, 0, -a]} material={gr} ink={0.015} shadow={false} />)}
    </group>; })}</>;
};
export const Lantern: React.FC<{position: [number, number, number]; on: number; f: number}> = ({position, on, f}) => {
  const flick = 1 + 0.12 * noise1(f / 3, position[0]);
  return <group position={position}>
    <Block size={[0.18, 2.2, 0.18]} position={[0, 1.1, 0]} material={toon('#ffffff', TEX.log())} ink={0.025} />
    <Block size={[0.42, 0.5, 0.42]} position={[0, 2.4, 0]} material={toon('#ffe2a0', undefined, '#ffb347', on * 2.2 * flick)} ink={0.035} />
    {on > 0.01 && <pointLight position={[0, 2.4, 0.4]} color="#ffb052" intensity={on * 9 * flick} distance={9} decay={1.6} />}
  </group>;
};
export const Crib: React.FC<{position: [number, number, number]}> = ({position}) => {
  const pl = toon('#ffffff', TEX.planks());
  return <group position={position}>
    <Block size={[1.8, 0.3, 1.2]} position={[0, 0.45, 0]} material={pl} ink={0.03} />
    {[-0.85, 0.85].map((x) => <Block key={x} size={[0.15, 1.2, 1.25]} position={[x, 0.6, 0]} material={pl} ink={0.03} />)}
    {Array.from({length: 7}).map((_, i) => <Block key={i} size={[0.07, 0.55, 0.07]} position={[-0.75 + i * 0.25, 0.85, 0.58]} material={pl} ink={0.02} />)}
    <Block size={[1.7, 0.08, 0.1]} position={[0, 1.13, 0.58]} material={pl} ink={0.02} />
    <Block size={[1.6, 0.18, 1.0]} position={[0, 0.66, 0]} material={toon('#9fc4e8', TEX.cloth('#9fc4e8'))} ink={0} />
  </group>;
};
export const Gem: React.FC<{position?: [number, number, number]; s?: number; spin?: number; glow?: number}> = ({position = [0, 0, 0], s = 1, spin = 0, glow = 0.6}) => (
  <group position={position} scale={s} rotation={[0, spin, Math.PI / 4]}>
    <Block size={[0.4, 0.4, 0.4]} material={toon('#ffb02e', undefined, '#ff8a00', glow)} ink={0.03} />
    <Block size={[0.2, 0.2, 0.42]} position={[0.05, 0.05, 0]} material={toon('#fff0a0', undefined, '#ffd060', glow)} ink={0} />
  </group>
);
export const Book: React.FC<{position?: [number, number, number]; open?: number; color?: string; glow?: number; s?: number; rot?: [number, number, number]}> = ({position = [0, 0, 0], open = 0, color = '#7a2f3b', glow = 0, s = 1, rot = [0, 0, 0]}) => {
  const cov = toon(color, undefined, glow ? '#b28cff' : undefined, glow), page = toon('#f6ecd0', undefined, glow ? '#e8dcff' : undefined, glow * 0.6);
  const a = open * 1.35;
  return <group position={position} scale={s} rotation={rot}>
    <group rotation={[0, 0, a]}><Block size={[0.5, 0.06, 0.7]} position={[-0.25, 0, 0]} material={cov} ink={0.02} /><Block size={[0.46, 0.06, 0.66]} position={[-0.24, 0.05, 0]} material={page} ink={0} /></group>
    <group rotation={[0, 0, -a]}><Block size={[0.5, 0.06, 0.7]} position={[0.25, 0, 0]} material={cov} ink={0.02} /><Block size={[0.46, 0.06, 0.66]} position={[0.24, 0.05, 0]} material={page} ink={0} /></group>
  </group>;
};
export const Lectern: React.FC<{position: [number, number, number]; s?: number}> = ({position, s = 1}) => {
  const pl = toon('#ffffff', TEX.planks());
  return <group position={position} scale={s}>
    <Block size={[1.0, 0.15, 0.8]} position={[0, 0.08, 0]} material={pl} ink={0.03} />
    <Block size={[0.4, 1.0, 0.4]} position={[0, 0.6, 0]} material={pl} ink={0.03} />
    <Block size={[1.1, 0.12, 0.8]} position={[0, 1.15, 0]} rotation={[-0.35, 0, 0]} material={pl} ink={0.03} />
  </group>;
};
export const Clouds: React.FC<{f: number; y?: number; n?: number; seed?: number; opacity?: number}> = ({f, y = 26, n = 9, seed = 4}) => {
  const r = useMemo(() => { const R = rng(seed); return Array.from({length: n}).map(() => ({x: R() * 140 - 70, z: -R() * 90 - 10, w: 6 + R() * 10, d: 3 + R() * 5, sp: 0.02 + R() * 0.03, y: R() * 8})); }, [n, seed]);
  const m = toon('#ffffff', undefined, '#ffffff', 0.25);
  return <>{r.map((c, i) => <Block key={i} size={[c.w, 1.2, c.d]} position={[((c.x + f * c.sp + 70) % 140) - 70, y + c.y, c.z]} material={m} ink={0} shadow={false} />)}</>;
};
