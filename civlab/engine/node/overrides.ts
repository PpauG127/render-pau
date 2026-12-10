// Optional PNG sprite overrides (e.g. art generated with Google Flow).
// assets/sprites/manifest.json: { "house:2": { "file": "house_medieval.png", "bounds": [-0.9,-1.4,1.1,0.9] } }
// bounds = [x0,y0,x1,y1] in screen units relative to the anchor (see assets/sprites/README.md).
import fs from 'fs';
import path from 'path';
import { createCanvas, Image } from '@napi-rs/canvas';
import { ROOT } from './platform-node.js';
import { overrides } from '../art/sprites.js';

let loaded = false;
export function loadOverrides() {
  if (loaded) return; loaded = true;
  const dir = path.join(ROOT, 'assets/sprites'), man = path.join(dir, 'manifest.json');
  if (!fs.existsSync(man)) return;
  const m = JSON.parse(fs.readFileSync(man, 'utf8')) as Record<string, { file: string; bounds: [number, number, number, number] }>;
  for (const [key, v] of Object.entries(m)) {
    const img = new Image(); img.src = fs.readFileSync(path.join(dir, v.file));
    const c = createCanvas(img.width, img.height); c.getContext('2d').drawImage(img, 0, 0);
    const [x0, y0, x1, y1] = v.bounds; overrides.set(key, { c, x0, y0, x1, y1 });
  }
}

/** Load Google Flow art (assets/sprites/flow) — call once before rendering. */
import { registerFlow, type FlowEntry } from '../art/flow.js';
let flowLoaded = false;
export async function loadFlowArt() {
  if (flowLoaded) return; flowLoaded = true;
  const dir = path.join(ROOT, 'assets/sprites/flow'), man = path.join(dir, 'manifest.json');
  if (!fs.existsSync(man)) return;
  const m = JSON.parse(fs.readFileSync(man, 'utf8')) as Record<string, FlowEntry[]>;
  for (const [type, list] of Object.entries(m)) for (const e of list) {
    const img = new Image(); img.src = fs.readFileSync(path.join(dir, e.file)); await img.decode();
    const c = createCanvas(img.width, img.height); c.getContext('2d').drawImage(img, 0, 0);
    registerFlow(type, { ...e, w: img.width, h: img.height }, c);
  }
}
