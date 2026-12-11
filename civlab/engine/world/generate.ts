import type { WorldCfg, IslandCfg } from '../config/schema.js';
import { fbm } from '../core/noise.js';
import { Rng, ihash } from '../core/rng.js';
import { clamp, smooth } from '../core/math.js';

export const enum B { DEEP, WATER, SHALLOW, SAND, GRASS, FOREST, JUNGLE, DESERT, TUNDRA, SNOW, HILL, MOUNTAIN }
export const BIOME_NAMES = ['deep', 'water', 'shallow', 'sand', 'grass', 'forest', 'jungle', 'desert', 'tundra', 'snow', 'hill', 'mountain'];

export type NatureKind = 'oak' | 'pine' | 'palm' | 'snowpine' | 'cactus' | 'bush' | 'rock' | 'grass' | 'flower' | 'mountain' | 'reed' | 'crystal' | 'candy' | 'deadtree' | 'shroom' | 'swamptree';
export interface NatureObj { kind: NatureKind; x: number; y: number; v: number; s: number; tile: number }

/** Samples per tile of the continuous fields (height, temperature, moisture). */
export const SUB = 4;

export interface World {
  cfg: WorldCfg; seed: number; W: number; H: number;
  /** Continuous fields on a (W*SUB+1) x (H*SUB+1) grid. */
  gw: number; gh: number; height: Float32Array; temp: Float32Array; moist: Float32Array;
  /** Per tile. */
  biome: Uint8Array; tileH: Float32Array; island: Int16Array;
  objects: NatureObj[];
  /** Index of tree-like objects per tile (for clearing when building). */
  objByTile: Map<number, number[]>;
  islandCount: number;
  /** Land tiles per island id. */
  islandTiles: number[][];
}

export function generateWorld(cfg: WorldCfg, seed: number): World {
  const W = cfg.width, H = cfg.height, gw = W * SUB + 1, gh = H * SUB + 1;
  const rng = new Rng(seed * 7 + 1);
  const islands: IslandCfg[] = cfg.islands?.length ? cfg.islands : autoIslands(W, H, rng);
  const height = new Float32Array(gw * gh), temp = new Float32Array(gw * gh), moist = new Float32Array(gw * gh);
  const T = cfg.temperature ?? 0.5, M = cfg.moisture ?? 0.5, mtn = cfg.mountains ?? 1, bias = cfg.landBias ?? 0;
  const s1 = seed * 31 + 3, s2 = seed * 17 + 5, s3 = seed * 13 + 9, s4 = seed * 11 + 2;

  for (let j = 0; j < gh; j++) for (let i = 0; i < gw; i++) {
    const y = j / SUB, x = cfg.mirror && i > (gw - 1) / 2 ? (gw - 1 - i) / SUB : i / SUB;
    // warped coordinates for organic coasts
    const wx = x + (fbm(x * 0.06, y * 0.06, s1, 3) - 0.5) * 10;
    const wy = y + (fbm(x * 0.06 + 40, y * 0.06 + 40, s1, 3) - 0.5) * 10;
    let h = -0.6;
    for (const is of islands) {
      const dx = (wx - is.x) / (is.r * (is.sx ?? 1)), dy = (wy - is.y) / (is.r * (is.sy ?? 1));
      const d = Math.sqrt(dx * dx + dy * dy);
      const rough = is.rough ?? 0.35;
      const edge = 1 - d + (fbm(x * 0.12, y * 0.12, s2, 4) - 0.5) * rough * 1.6;
      const ih = edge > 0 ? Math.pow(edge, 0.9) * 0.62 * (is.height ?? 1) : edge * 1.4;
      if (ih > h) h = ih;
    }
    h += bias + (fbm(x * 0.2, y * 0.2, s3, 4) - 0.5) * 0.12;
    // ridged mountains inside land
    if (h > 0.2) {
      const r = 1 - Math.abs(fbm(x * 0.09, y * 0.09, s4, 4) * 2 - 1);
      const region = smooth((fbm(x * 0.035, y * 0.035, s4 + 7, 2) - 0.45) / 0.15);
      h += Math.pow(r, 4) * 1.1 * mtn * region * smooth((h - 0.2) / 0.3);
    }
    const k = j * gw + i;
    height[k] = h;
    // temperature: base + mild latitude + cooling with altitude
    const lat = Math.abs(y / H - 0.5) * 2;
    temp[k] = clamp(T + 0.18 - lat * 0.25 - Math.max(0, h) * 0.45 + (fbm(x * 0.05, y * 0.05, s1 + 99, 3) - 0.5) * 0.3);
    moist[k] = clamp(M + (fbm(x * 0.08, y * 0.08, s2 + 77, 4) - 0.5) * 0.9);
  }

  const biome = new Uint8Array(W * H), tileH = new Float32Array(W * H);
  const at = (f: Float32Array, x: number, y: number) => f[(y * SUB + SUB / 2) * gw + (x * SUB + SUB / 2)];
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const h = at(height, x, y), t = at(temp, x, y), m = at(moist, x, y);
    tileH[y * W + x] = h;
    biome[y * W + x] = classify(h, t, m);
  }
  carveRivers(cfg.rivers ?? 0, W, H, tileH, biome, rng, (tx, ty) => {
    for (let j = Math.max(0, ty * SUB - SUB); j <= Math.min(gh - 1, ty * SUB + 2 * SUB); j++) for (let i = Math.max(0, tx * SUB - SUB); i <= Math.min(gw - 1, tx * SUB + 2 * SUB); i++) {
      const d = Math.hypot(i / SUB - tx - 0.5, j / SUB - ty - 0.5) / 0.9; if (d >= 1) continue;
      const k = j * gw + i; height[k] = Math.min(height[k], -0.06 + (height[k] + 0.06) * d * d);
    }
  });

  // island labelling (flood fill over land)
  const island = new Int16Array(W * H).fill(-1);
  const islandTiles: number[][] = [];
  for (let k = 0; k < W * H; k++) {
    if (island[k] >= 0 || !isLand(biome[k])) continue;
    const id = islandTiles.length, list: number[] = [], st = [k]; island[k] = id;
    while (st.length) {
      const c = st.pop()!; list.push(c);
      const cx = c % W, cy = (c / W) | 0;
      for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
        const nx = cx + dx, ny = cy + dy; if (nx < 0 || ny < 0 || nx >= W || ny >= H) continue;
        const n = ny * W + nx; if (island[n] < 0 && isLand(biome[n])) { island[n] = id; st.push(n); }
      }
    }
    islandTiles.push(list);
  }

  const world: World = { cfg, seed, W, H, gw, gh, height, temp, moist, biome, tileH, island, objects: [], objByTile: new Map(), islandCount: islandTiles.length, islandTiles };
  placeNature(world);
  (world as any).magic = (cfg as any).magic ?? [];
  return world;
}

export function classify(h: number, t: number, m: number): B {
  if (h < -0.32) return B.DEEP;
  if (h < -0.1) return B.WATER;
  if (h < 0) return B.SHALLOW;
  if (h > 0.95) return t < 0.3 ? B.SNOW : B.MOUNTAIN;
  if (h > 0.72) return B.HILL;
  if (h < 0.045) return t < 0.2 ? B.TUNDRA : B.SAND;
  if (t < 0.18) return B.SNOW;
  if (t < 0.3) return B.TUNDRA;
  if (t > 0.72 && m < 0.4) return B.DESERT;
  if (t > 0.68 && m > 0.62) return B.JUNGLE;
  if (m > 0.52) return B.FOREST;
  return B.GRASS;
}

export const isLand = (b: number) => b >= B.SAND;
export const isWater = (b: number) => b <= B.SHALLOW;
export const isBuildable = (b: number) => b >= B.SAND && b <= B.TUNDRA && b !== B.SNOW || b === B.HILL;

function autoIslands(W: number, H: number, rng: Rng) {
  const n = rng.int(2, 4), out = [];
  for (let i = 0; i < n; i++) out.push({ x: rng.range(W * 0.2, W * 0.8), y: rng.range(H * 0.25, H * 0.75), r: rng.range(Math.min(W, H) * 0.14, Math.min(W, H) * 0.26) });
  return out;
}

function carveRivers(n: number, W: number, H: number, th: Float32Array, biome: Uint8Array, rng: Rng, carve: (x: number, y: number) => void) {
  const highs: number[] = [];
  for (let k = 0; k < W * H; k++) if (biome[k] === B.HILL) highs.push(k);
  for (let r = 0; r < n && highs.length; r++) {
    let c = rng.pick(highs), steps = 0;
    while (steps++ < 200) {
      if (isWater(biome[c])) break;
      if (biome[c] !== B.MOUNTAIN && biome[c] !== B.SNOW) { biome[c] = B.SHALLOW; th[c] = -0.05; carve(c % W, (c / W) | 0); }
      const cx = c % W, cy = (c / W) | 0; let best = -1, bh = Infinity;
      for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
        const nx = cx + dx, ny = cy + dy; if (nx < 0 || ny < 0 || nx >= W || ny >= H) continue;
        const nk = ny * W + nx; const hh = th[nk] + ihash(nx, ny, r) * 0.02;
        if (hh < bh && th[nk] <= th[c] + 0.03) { bh = hh; best = nk; }
      }
      if (best < 0) break; c = best;
    }
  }
}

function placeNature(w: World) {
  const { W, H, biome, cfg, seed } = w;
  const forest = cfg.forest ?? 1;
  const add = (kind: NatureKind, x: number, y: number, s: number) => {
    const tile = Math.floor(y) * W + Math.floor(x);
    const o: NatureObj = { kind, x, y, v: ihash(x * 100 | 0, y * 100 | 0, seed) , s, tile };
    const idx = w.objects.push(o) - 1;
    if (kind !== 'mountain') { const l = w.objByTile.get(tile); if (l) l.push(idx); else w.objByTile.set(tile, [idx]); }
  };
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const k = y * W + x, b = biome[k];
    const r = (n: number) => ihash(x, y, seed * 5 + n);
    const dens = fbm(x * 0.11, y * 0.11, seed + 555, 3);
    if (b === B.MOUNTAIN || b === B.SNOW && w.tileH[k] > 0.95) {
      if (r(1) < 0.55 * (cfg.mountains ?? 1)) add('mountain', x + 0.2 + r(2) * 0.6, y + 0.5 + r(3) * 0.4, 0.8 + r(4) * 0.7);
      continue;
    }
    if (b === B.HILL) {
      if (r(5) < 0.35) add('rock', x + r(6), y + r(7), 0.8 + r(8) * 0.6);
      if (r(9) < 0.4 * forest) add('pine', x + r(10), y + r(11), 0.8 + r(12) * 0.4);
      continue;
    }
    let treeP = 0, kind: NatureKind = 'oak';
    if (b === B.FOREST) { treeP = 0.55 + dens * 0.6; kind = 'oak'; }
    else if (b === B.JUNGLE) { treeP = 0.9; kind = 'palm'; }
    else if (b === B.GRASS) { treeP = dens > 0.58 ? 0.45 : 0.06; kind = 'oak'; }
    else if (b === B.TUNDRA) { treeP = 0.3; kind = 'pine'; }
    else if (b === B.SNOW) { treeP = 0.25; kind = 'snowpine'; }
    else if (b === B.DESERT) { treeP = 0.06; kind = 'cactus'; }
    else if (b === B.SAND) { treeP = 0.07; kind = 'palm'; }
    treeP *= forest;
    const nTrees = treeP > 0.7 ? 2 : 1;
    for (let n = 0; n < nTrees; n++) {
      if (r(20 + n) < treeP) {
        const k2 = kind === 'oak' && r(30 + n) < 0.3 && w.temp[0] >= 0 ? 'pine' : kind;
        add(k2, x + 0.15 + r(40 + n) * 0.7, y + 0.2 + r(50 + n) * 0.7, 0.75 + r(60 + n) * 0.5);
      }
    }
    if (b === B.GRASS || b === B.FOREST || b === B.JUNGLE) {
      if (r(70) < 0.18) add('bush', x + r(71), y + r(72), 0.7 + r(73) * 0.5);
      if (r(74) < 0.5) add('grass', x + r(75), y + r(76), 0.7 + r(77) * 0.6);
      if (r(78) < 0.12) add('flower', x + r(79), y + r(80), 1);
    }
    if (b !== B.SAND && r(81) < 0.04) add('rock', x + r(82), y + r(83), 0.5 + r(84) * 0.5);
  }
  // reeds along shallow coasts
  for (let y = 1; y < H - 1; y++) for (let x = 1; x < W - 1; x++) {
    const k = y * W + x; if (biome[k] !== B.SHALLOW) continue;
    let land = 0; for (const d of [1, -1, W, -W]) if (isLand(biome[k + d]) && biome[k + d] !== B.SAND) land++;
    if (land && ihash(x, y, seed + 9) < 0.25) add('reed', x + ihash(x, y, 1), y + ihash(x, y, 2), 1);
  }
  w.objects.sort((a, b) => a.y - b.y);
  // rebuild index after sort
  w.objByTile.clear();
  w.objects.forEach((o, i) => { if (o.kind !== 'mountain') { const l = w.objByTile.get(o.tile); if (l) l.push(i); else w.objByTile.set(o.tile, [i]); } });
}

/** Bilinear sample of a continuous field at tile coords. */
export function sampleField(w: World, f: Float32Array, x: number, y: number): number {
  const gx = clamp(x * SUB, 0, w.gw - 1.001), gy = clamp(y * SUB, 0, w.gh - 1.001);
  const i = gx | 0, j = gy | 0, fx = gx - i, fy = gy - j, k = j * w.gw + i;
  const a = f[k], b = f[k + 1], c = f[k + w.gw], d = f[k + w.gw + 1];
  return a + (b - a) * fx + (c - a) * fy + (a - b - c + d) * fx * fy;
}

