// High-quality static art generated with Google Flow (see tools/import_flow.py).
// Buildings and mountains use these images when available; everything that moves
// stays procedural. Pure-red parts of the images (roofs, flags, awnings…) are
// recoloured to each civilization's colour.
import { newCanvas, finalize, type Cnv } from '../core/platform.js';
import { C45, SQ } from '../core/proj.js';
import { hexToRgb } from '../core/math.js';
import type { Sprite } from './sprites.js';

export interface FlowEntry { file: string; era: number; variant: string; w: number; h: number; footprint: [number, number]; widthK: number; maxH?: number }
interface Loaded extends FlowEntry { img: Cnv }

const ART = new Map<string, Loaded[]>();
const cache = new Map<string, Sprite>();
export const flowStats = () => [...ART.entries()].map(([k, v]) => `${k}:${v.length}`).join(' ');

/** Register an already-loaded image (canvas with pixels) for a type. */
export function registerFlow(type: string, e: FlowEntry, img: Cnv) {
  const list = ART.get(type) ?? []; list.push({ ...e, img }); ART.set(type, list);
}
export const hasFlow = (type: string) => ART.has(type);

function rgb2hsv(r: number, g: number, b: number): [number, number, number] {
  const mx = Math.max(r, g, b), mn = Math.min(r, g, b), d = mx - mn;
  let h = 0;
  if (d) { if (mx === r) h = ((g - b) / d) % 6; else if (mx === g) h = (b - r) / d + 2; else h = (r - g) / d + 4; h *= 60; if (h < 0) h += 360; }
  return [h, mx ? d / mx : 0, mx / 255];
}

/** Copy of the image with pure-red regions turned into `color`. */
function recolor(src: Cnv, color: string): Cnv {
  const { c, g } = newCanvas(src.width, src.height);
  g.drawImage(src, 0, 0);
  const im = g.getImageData(0, 0, c.width, c.height), p = im.data;
  const [cr, cg, cb] = hexToRgb(color);
  for (let i = 0; i < p.length; i += 4) {
    if (p[i + 3] < 8) continue;
    const r = p[i], gg = p[i + 1], b = p[i + 2];
    if (r < 90 || r < gg * 1.6 || r < b * 1.6) continue;
    const [h, s, v] = rgb2hsv(r, gg, b);
    const hd = Math.min(h, 360 - h);               // distance from pure red
    if (hd > 18 || s < 0.5 || v < 0.22) continue;
    const w = Math.min(1, (18 - hd) / 6) * Math.min(1, (s - 0.5) / 0.15);
    const k = v / 0.82;                            // keep the original shading
    const nr = Math.min(255, cr * k), ng = Math.min(255, cg * k), nb = Math.min(255, cb * k);
    p[i] = r + (nr - r) * w; p[i + 1] = gg + (ng - gg) * w; p[i + 2] = b + (nb - b) * w;
  }
  g.putImageData(im, 0, 0);
  return c;
}

function pick(type: string, era: number, v: number): Loaded | null {
  const list = ART.get(type); if (!list?.length) return null;
  let best = Infinity; for (const e of list) best = Math.min(best, Math.abs(e.era - era) + (e.era > era ? 0.1 : 0));
  const same = list.filter(e => Math.abs(e.era - era) + (e.era > era ? 0.1 : 0) === best);
  return same[Math.min(same.length - 1, Math.floor(v * same.length))];
}

/** Sprite for a building (footprint anchored at its north corner) or a mountain (base point). */
export function flowSprite(type: string, era: number, color: string, v: number, size = 1): Sprite | null {
  const e = pick(type, era, v); if (!e) return null;
  const key = `${e.file}:${color}`;
  const hit = cache.get(key); if (hit) return hit;
  const colored = type === 'mountain' ? e.img : recolor(e.img, color);
  // soft contact shadow under the object (towards the east, like the procedural art)
  const pad = Math.round(e.w * 0.18);
  const { c, g } = newCanvas(e.w + pad, e.h + Math.round(e.h * 0.04));
  g.fillStyle = 'rgba(20,30,20,0.26)';
  g.beginPath(); g.ellipse(e.w * 0.58, e.h * 0.955, e.w * 0.46, e.w * 0.15, 0, 0, Math.PI * 2); g.fill();
  g.drawImage(colored, 0, 0);
  let x0: number, y0: number, x1: number, y1: number;
  if (type === 'mountain') {
    const W = 2.7 * e.widthK * size, H = W * e.h / e.w;
    x0 = -W / 2; y1 = 0.18 * size + H * 0.04; y0 = y1 - H * (c.height / e.h); x1 = x0 + W * (c.width / e.w);
  } else {
    const [fw, fh] = e.footprint;
    let W = (fw + fh) * C45 * e.widthK, H = W * e.h / e.w;
    if (e.maxH && H > e.maxH) { W *= e.maxH / H; H = e.maxH; }
    const cx = (fw - fh) * C45 / 2, bottom = (fw + fh) * C45 * SQ + 0.05;
    x0 = cx - W / 2; y0 = bottom - H; x1 = x0 + W * (c.width / e.w); y1 = y0 + H * (c.height / e.h);
  }
  const s: Sprite = { c, x0, y0, x1, y1, spx: c.width / (x1 - x0) };
  finalize(c, img => { s.c = img; });
  cache.set(key, s);
  return s;
}
