import { createCanvas, GlobalFonts, loadImage, Image } from '@napi-rs/canvas';
import { setPlatform, pending } from '../core/platform.js';
import { fileURLToPath } from 'url';
import path from 'path';

import fs from 'fs';
/** civlab/ folder (works from engine/node/*.ts and from the bundled dist/cli.mjs). */
export const ROOT = (() => { let d = path.dirname(fileURLToPath(import.meta.url)); while (!fs.existsSync(path.join(d, 'assets/fonts')) && d !== path.dirname(d)) d = path.dirname(d); return d; })();
export function initNode() {
  const f = (n: string) => path.join(ROOT, 'assets/fonts', n);
  GlobalFonts.registerFromPath(f('LilitaOne.ttf'), 'Lilita');
  GlobalFonts.registerFromPath(f('Fredoka-Bold.ttf'), 'FredokaB');
  GlobalFonts.registerFromPath(f('Fredoka-Medium.ttf'), 'FredokaM');
  setPlatform({
    createCanvas: (w, h) => createCanvas(w, h) as any,
    loadImage: (p) => loadImage(p),
    // drawing from a canvas snapshots it every time; a decoded Image is ~30x faster to blit
    finalize: (c, ready) => {
      const img = new Image(); img.src = c.toBuffer('image/png');
      const p: Promise<void> = img.decode().then(() => { ready(img as any); pending.delete(p); });
      pending.add(p);
    },
  });
}
