// The engine draws with the standard Canvas 2D API only. In Node the canvas comes
// from @napi-rs/canvas (Skia); in the browser preview from the DOM. Nothing else differs.

export type Ctx = CanvasRenderingContext2D;
export type Cnv = any; // HTMLCanvasElement | OffscreenCanvas | @napi-rs Canvas
export interface Platform {
  createCanvas(w: number, h: number): Cnv;
  /** Optional: load a PNG override for a sprite key (assets/sprites/<key>.png). */
  loadImage?(path: string): Promise<any>;
  /** Turn a finished offscreen canvas into a faster drawable; calls ready(img) when available. */
  finalize?(c: Cnv, ready: (img: Cnv) => void): void;
}

let P: Platform | null = null;
export function setPlatform(p: Platform) { P = p; }
export function platform(): Platform {
  if (!P) throw new Error('Platform not set: call setPlatform() first');
  return P;
}
export function newCanvas(w: number, h: number): { c: Cnv; g: Ctx } {
  const c = platform().createCanvas(Math.max(1, Math.ceil(w)), Math.max(1, Math.ceil(h)));
  return { c, g: c.getContext('2d') as Ctx };
}

/** Font families (registered by the platform layer from assets/fonts). */
/** Freeze a baked canvas into a fast image source. Returns the canvas now and hands the
 *  faster image to `ready` once decoded (Node). Pixels are identical either way. */
export const pending = new Set<Promise<void>>();
export function finalize(c: Cnv, ready: (img: Cnv) => void): Cnv {
  if (P?.finalize) P.finalize(c, ready);
  return c;
}
/** Wait until all queued image decodes are done (Node). */
export async function settle() { while (pending.size) await Promise.all([...pending]); }

export const FONT_TITLE = 'Lilita';
export const FONT_UI = 'FredokaB';
export const FONT_UI_M = 'FredokaM';
