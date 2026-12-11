// Bakes the static terrain into a few large bitmaps once per world.
// Per frame the renderer only blits the visible part (fast, deterministic).
import { World, SUB } from './generate.js';
import { GROUND, C45, SQ } from '../core/proj.js';
import { newCanvas, finalize, type Cnv } from '../core/platform.js';
import { clamp, smooth, hexToRgb } from '../core/math.js';
import { ihash } from '../core/rng.js';
import { vnoise } from '../core/noise.js';

/** Pixels per tile of the land texture. */
export const TPX = 48;
/** Pixels per screen unit of the pre-projected terrain. */
export const ISO_PPU = 48;

export interface TerrainTex {
  /** Pre-projected (isometric) composites used per frame: sea+land and the animated surf. */
  iso: { base: Cnv; surf: Cnv; snow: Cnv; dry: Cnv; ox: number; oy: number; ppu: number };
  land: Cnv;      // TPX px/tile, alpha = 0 over water
  water: Cnv;     // TPX/4 px/tile, depth-coloured sea
  foamA: Cnv;     // TPX/2 px/tile, white surf band near coast
  foamB: Cnv;     // TPX/2 px/tile, outer band
  waves: Cnv;     // 512x512 tileable sparkle pattern
  scale: { land: number; water: number; foam: number };
}

const C = (h: string) => hexToRgb(h);
const PAL = {
  sand: C('#ecd8a0'), wetSand: C('#cdb57f'),
  dry: C('#a8c65c'), grass: C('#7cc157'), lush: C('#4f9f46'), jungle: C('#3c8f3d'),
  desert: C('#e8c77e'), tundra: C('#a8b78c'), snow: C('#f3f7fb'),
  rock: C('#9b9184'), rockDark: C('#7a7066'),
  shallow: C('#63d8cf'), mid: C('#33a9c8'), deep: C('#1f6aa6'), abyss: C('#184d86'),
};

type V3 = [number, number, number];
const mixc = (a: V3, b: V3, k: number): V3 => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k];

export function bakeTerrain(w: World): TerrainTex {
  const { W, H, gw, height, temp, moist, seed } = w;
  // gradient of height on the grid (for hillshading)
  const gxA = new Float32Array(height.length), gyA = new Float32Array(height.length);
  for (let j = 1; j < w.gh - 1; j++) for (let i = 1; i < gw - 1; i++) {
    const k = j * gw + i;
    gxA[k] = (height[k + 1] - height[k - 1]) * SUB * 0.5;
    gyA[k] = (height[k + gw] - height[k - gw]) * SUB * 0.5;
  }
  const bil = (f: Float32Array, gx: number, gy: number) => {
    const i = gx | 0, j = gy | 0, fx = gx - i, fy = gy - j, k = j * gw + i;
    const a = f[k], b = f[k + 1], c = f[k + gw], d = f[k + gw + 1];
    return a + (b - a) * fx + (c - a) * fy + (a - b - c + d) * fx * fy;
  };

  // ---- land ----
  const LW = W * TPX, LH = H * TPX;
  const land = newCanvas(LW, LH);
  const img = land.g.createImageData(LW, LH); const px = img.data;
  const inv = SUB / TPX;
  for (let y = 0; y < LH; y++) {
    const gy = Math.min((y + 0.5) * inv, w.gh - 1.001);
    for (let x = 0; x < LW; x++) {
      const gx = Math.min((x + 0.5) * inv, gw - 1.001);
      const h = bil(height, gx, gy);
      const o = (y * LW + x) * 4;
      if (h < -0.012) { px[o + 3] = 0; continue; }
      const t = bil(temp, gx, gy), m = bil(moist, gx, gy);
      const tx = x / TPX, ty = y / TPX;
      // base vegetation colour by moisture
      let c: V3 = m < 0.5 ? mixc(PAL.dry, PAL.grass, smooth((m - 0.2) / 0.3)) : mixc(PAL.grass, PAL.lush, smooth((m - 0.5) / 0.3));
      c = mixc(c, PAL.jungle, smooth((t - 0.66) / 0.08) * smooth((m - 0.6) / 0.1));
      c = mixc(c, PAL.desert, smooth((t - 0.66) / 0.08) * smooth((0.42 - m) / 0.1));
      c = mixc(c, PAL.tundra, smooth((0.32 - t) / 0.06));
      c = mixc(c, PAL.snow, smooth((0.21 - t) / 0.05));
      // painterly patches
      const patch = vnoise(tx * 0.9, ty * 0.9, seed + 3) - 0.5, fine = vnoise(tx * 3, ty * 3, seed + 4) - 0.5;
      const pk = 1 + patch * 0.16 + fine * 0.07;
      c = [c[0] * pk, c[1] * pk, c[2] * pk];
      // magic biomes painted over the land (soft, wobbly edges)
      for (const mb of (w as any).magic ?? []) {
        const d = Math.hypot(tx - mb.x, ty - mb.y) / mb.r; if (d > 1.15) continue;
        const wob = (vnoise(tx * 0.6, ty * 0.6, seed + 51) - 0.5) * 0.35, kk = smooth((1.05 - d + wob) / 0.25);
        const MC: Record<string, V3> = { crystal: [170, 220, 240], candy: [245, 170, 205], corrupted: [92, 60, 110], mushroom: [120, 150, 170], swamp: [86, 104, 60] };
        if (MC[mb.kind]) c = mixc(c, MC[mb.kind], kk * 0.85);
      }
      // rock & peaks
      const rocky = smooth((h - 0.68) / 0.22);
      c = mixc(c, mixc(PAL.rock, PAL.rockDark, fine + 0.5), rocky);
      c = mixc(c, PAL.snow, smooth((h - 1.05) / 0.12) * smooth((0.5 - t) / 0.2));
      // beach
      const beach = 1 - smooth((h - 0.015) / 0.05);
      c = mixc(c, PAL.sand, beach);
      c = mixc(c, PAL.wetSand, 1 - smooth((h + 0.004) / 0.012));
      // hillshade (light from top-left)
      const gxv = bil(gxA, gx, gy), gyv = bil(gyA, gx, gy);
      const sh = clamp(1 - (gxv + gyv) * 0.55, 0.62, 1.32);
      const grain = 1 + (ihash(x, y, seed) - 0.5) * 0.045;
      const k = sh * grain;
      px[o] = clamp(c[0] * k, 0, 255); px[o + 1] = clamp(c[1] * k, 0, 255); px[o + 2] = clamp(c[2] * k, 0, 255);
      px[o + 3] = Math.round(255 * smooth((h + 0.012) / 0.014));
    }
  }
  land.g.putImageData(img, 0, 0);

  // ---- water (low-res; it is smooth) ----
  const WS = TPX / 4, WW = W * WS, WH = H * WS;
  const water = newCanvas(WW, WH); const wi = water.g.createImageData(WW, WH); const wp = wi.data;
  const winv = SUB / WS;
  for (let y = 0; y < WH; y++) for (let x = 0; x < WW; x++) {
    const h = bil(height, Math.min((x + 0.5) * winv, gw - 1.001), Math.min((y + 0.5) * winv, w.gh - 1.001));
    const d = clamp(-h);
    let c = mixc(PAL.shallow, PAL.mid, smooth(d / 0.12));
    c = mixc(c, PAL.deep, smooth((d - 0.1) / 0.25));
    c = mixc(c, PAL.abyss, smooth((d - 0.35) / 0.25));
    const n = 1 + (vnoise(x / WS * 0.5, y / WS * 0.5, seed + 8) - 0.5) * 0.08;
    const o = (y * WW + x) * 4;
    wp[o] = c[0] * n; wp[o + 1] = c[1] * n; wp[o + 2] = c[2] * n; wp[o + 3] = 255;
  }
  water.g.putImageData(wi, 0, 0);

  // ---- foam bands ----
  const FS = TPX / 2, FW = W * FS, FH = H * FS, finv = SUB / FS;
  const mk = (lo: number, hi: number) => {
    const f = newCanvas(FW, FH); const fi = f.g.createImageData(FW, FH); const fp = fi.data;
    for (let y = 0; y < FH; y++) for (let x = 0; x < FW; x++) {
      const h = bil(height, Math.min((x + 0.5) * finv, gw - 1.001), Math.min((y + 0.5) * finv, w.gh - 1.001));
      if (h < lo - 0.02 || h > hi + 0.01) continue;
      const mid = (lo + hi) / 2, half = (hi - lo) / 2;
      const a = clamp(1 - Math.abs(h - mid) / half) * (0.55 + 0.45 * vnoise(x / FS * 1.5, y / FS * 1.5, seed + 21));
      const o = (y * FW + x) * 4; fp[o] = 255; fp[o + 1] = 255; fp[o + 2] = 255; fp[o + 3] = 255 * a;
    }
    f.g.putImageData(fi, 0, 0); return f.c;
  };
  const foamA = mk(-0.03, -0.004), foamB = mk(-0.075, -0.045);

  // ---- tileable wave sparkle pattern ----
  const waves = newCanvas(512, 512);
  for (let i = 0; i < 140; i++) {
    const x = ihash(i, 1, seed) * 512, y = ihash(i, 2, seed) * 512, l = 10 + ihash(i, 3, seed) * 26;
    waves.g.strokeStyle = `rgba(255,255,255,${0.25 + ihash(i, 4, seed) * 0.5})`;
    waves.g.lineWidth = 2; waves.g.lineCap = 'round';
    for (const ox of [-512, 0, 512]) for (const oy of [-512, 0, 512]) {
      waves.g.beginPath(); waves.g.moveTo(x + ox, y + oy);
      waves.g.quadraticCurveTo(x + ox + l / 2, y + oy - 3, x + ox + l, y + oy); waves.g.stroke();
    }
  }
  // ---- pre-project into isometric screen space (axis-aligned => cheap per-frame blits) ----
  const ppu = ISO_PPU; // pixels per screen unit
  const ox = H * C45, oy = 0; // screen-unit offset so the map's left corner is at x=0
  const IW = Math.ceil((W + H) * C45 * ppu), IH = Math.ceil((W + H) * C45 * SQ * ppu);
  const base = newCanvas(IW, IH), surf = newCanvas(IW / 2, IH / 2);
  const toIso = (g: any, k: number) => g.setTransform(GROUND.a * ppu * k, GROUND.b * ppu * k, GROUND.c * ppu * k, GROUND.d * ppu * k, ox * ppu * k, oy * ppu * k);
  base.g.fillStyle = '#184d86'; base.g.fillRect(0, 0, IW, IH);
  (base.g as any).imageSmoothingQuality = 'high';
  toIso(base.g, 1); base.g.drawImage(water.c, 0, 0, W, H);
  base.g.globalAlpha = 0.35; base.g.drawImage(foamB, 0, 0, W, H); base.g.globalAlpha = 1;
  base.g.drawImage(land.c, 0, 0, W, H);
  toIso(surf.g, 0.5); surf.g.drawImage(foamA, 0, 0, W, H);
  // land masks for seasons (winter snow / drought), quarter resolution is plenty
  const mkMask = (col: string) => { const m = newCanvas(IW / 4, IH / 4); toIso(m.g, 0.25); m.g.drawImage(land.c, 0, 0, W, H); m.g.setTransform(1, 0, 0, 1, 0, 0); m.g.globalCompositeOperation = 'source-in'; m.g.fillStyle = col; m.g.fillRect(0, 0, m.c.width, m.c.height); return m.c; };
  const snow = mkMask("#f4f8fc"), dry = mkMask("#c8a566");
  const out: TerrainTex = { iso: { base: base.c, surf: surf.c, snow, dry, ox, oy, ppu }, land: land.c, water: water.c, foamA, foamB, waves: waves.c, scale: { land: TPX, water: WS, foam: FS } };
  finalize(base.c, i => { out.iso.base = i; }); finalize(snow, i => { out.iso.snow = i; }); finalize(dry, i => { out.iso.dry = i; }); finalize(surf.c, i => { out.iso.surf = i; }); finalize(waves.c, i => { out.waves = i; });
  return out;
}
