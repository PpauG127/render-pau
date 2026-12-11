// Sprite cache: every drawable is rendered once into an offscreen canvas at SPX
// pixels per tile, then blitted scaled each frame. Optional PNG overrides
// (e.g. art generated with Google Flow) replace any key — see assets/sprites/README.md.
import { raceOf } from '../sim/races.js';
import { drawSheep, drawDeer, drawWolf, drawDragon, drawCrab, drawSerpentHead, drawSerpentCoil } from './creatures.js';
import { newCanvas, finalize, type Cnv, type Ctx } from '../core/platform.js';
import { K } from './draw3d.js';
import { C45, SQ, HZ } from '../core/proj.js';
import { drawBuilding, drawFarm, ZMAX } from './buildings.js';
import { drawNature, NATURE_BOUNDS } from './nature.js';
import { drawPerson, drawBoat, PERSON_BOUNDS, BOAT_BOUNDS, drawCar, CAR_BOUNDS, drawPlane, PLANE_BOUNDS, drawRocket, drawUfo, type Carry } from './units.js';
import { drawSoldier, drawVehicle, drawWarship, drawRuin, drawBubble, SOLDIER_BOUNDS, VEHICLE_BOUNDS, WARSHIP_BOUNDS, type Role } from './military.js';
import { BUILDINGS, type BuildingType } from '../sim/catalog.js';
import type { NatureKind } from '../world/generate.js';
import { flowSprite } from './flow.js';

export const SPX = 192;
export interface Sprite { c: Cnv | any; x0: number; y0: number; x1: number; y1: number; spx?: number; mips?: Cnv[] }

const cache = new Map<string, Sprite>();
/** PNG overrides registered by key (see assets/sprites/manifest.json). */
export const overrides = new Map<string, Sprite>();

function bake(key: string, b: [number, number, number, number], draw: (g: Ctx) => void, spx = SPX): Sprite {
  const o = overrides.get(key) ?? overrides.get(key.split(':').slice(0, 2).join(':'));
  if (o) return o;
  const hit = cache.get(key); if (hit) return hit;
  const [x0, y0, x1, y1] = b;
  const { c, g } = newCanvas((x1 - x0) * spx, (y1 - y0) * spx);
  g.scale(spx, spx); g.translate(-x0, -y0);
  draw(g);
  const s: Sprite = { c, x0, y0, x1, y1, spx };
  finalize(c, img => { s.c = img; });
  cache.set(key, s);
  return s;
}

/** Race tint over a building sprite (colour wash on its opaque pixels). */
function tinted(base: Sprite, key: string, col: string, a: number): Sprite {
  return bake(`tint:${key}:${col}`, [base.x0, base.y0, base.x1, base.y1], g => {
    g.drawImage(base.c, base.x0, base.y0, base.x1 - base.x0, base.y1 - base.y0);
    // recolour with the 'color' blend (keeps shading), then mask back to the sprite's own shape
    g.globalCompositeOperation = 'color'; g.globalAlpha = a; g.fillStyle = col; g.fillRect(base.x0, base.y0, base.x1 - base.x0, base.y1 - base.y0);
    g.globalCompositeOperation = 'destination-in'; g.globalAlpha = 1; g.drawImage(base.c, base.x0, base.y0, base.x1 - base.x0, base.y1 - base.y0);
  }, base.spx ?? SPX);
}
export function buildingSprite(type: BuildingType, era: number, color: string, v: number, dir?: [number, number], race?: string): Sprite {
  const R = race ? raceOf(race) : null;
  if (R?.tint && type !== 'farm' && type !== 'bridge') { const b = buildingSprite(type, era, color, v, dir); return tinted(b, `${type}:${era}:${color}:${v.toFixed(2)}:${dir ?? ''}`, R.tint[0], R.tint[1]); }
  if (type !== 'dock' && type !== 'farm' && type !== 'bridge') { const f = flowSprite(type, era, color, v); if (f) return f; }
  const d = BUILDINGS[type], vq = type === 'house' ? Math.floor(v * 3) / 3 + 0.15 : 0.5;
  const zmax = ZMAX[type]?.[Math.min(5, era)] ?? 1.5;
  const ext = type === 'dock' ? 1.8 : 0;
  const b: [number, number, number, number] = [-d.h * C45 - 0.4 - ext, -zmax * HZ - 0.5 - ext, d.w * C45 + zmax * 0.6 + 0.5 + ext, (d.w + d.h) * C45 * SQ + 0.4 + ext];
  return bake(`${type}:${era}:${color}:${vq.toFixed(2)}:${dir ?? ''}`, b, g => drawBuilding(new K(g), type, era, color, vq, dir));
}

export function farmSprite(era: number, phase: number, v: number): Sprite {
  const q = Math.round(phase * 12) / 12;
  return bake(`farm:${era}:${q}:${v > 0.5 ? 1 : 0}`, [0, 0, 2, 2], g => drawFarm(g, era, q, v), 96);
}

export function natureSprite(kind: NatureKind, v: number): Sprite {
  if (kind === 'mountain') { const f = flowSprite('mountain', 0, '#000000', v); if (f) return f; }
  const vq = Math.floor(v * 6) / 6 + 0.08;
  return bake(`nature:${kind}:${vq.toFixed(2)}`, NATURE_BOUNDS[kind], g => drawNature(g, kind, vq), kind === 'mountain' ? 128 : 128);
}

export function personSprite(color: string, frame: number, carry: Carry, era: number, v: number, sex: 'm' | 'f' | 'k' | 'r' = 'm', race = 'human'): Sprite {
  const vq = Math.floor(v * 4) / 4 + 0.1, R = raceOf(race);
  return bake(`person:${color}:${frame}:${carry}:${Math.min(era, 5)}:${vq}:${sex}:${race}`, PERSON_BOUNDS, g => { g.scale(R.sx, R.sy); drawPerson(g, color, frame, carry, era, vq, sex, R); }, 160);
}
export function soldierSprite(color: string, era: number, frame: number, role: Role, v: number, race = 'human'): Sprite {
  const vq = Math.floor(v * 3) / 3 + 0.1, R = raceOf(race);
  return bake(`soldier:${color}:${Math.min(era, 5)}:${frame}:${role}:${vq}:${race}`, SOLDIER_BOUNDS, g => { if (role !== 'bot') g.scale(R.sx, R.sy); drawSoldier(g, color, Math.min(era, 5), frame, role, vq, R); }, 160);
}
export function vehicleSprite(era: number, color: string, frame: number): Sprite {
  return bake(`vehicle:${era}:${color}:${frame}`, VEHICLE_BOUNDS, g => drawVehicle(g, era, color, frame), 128);
}
export function warshipSprite(era: number, color: string): Sprite {
  return bake(`warship:${era}:${color}`, WARSHIP_BOUNDS, g => drawWarship(g, era, color), 128);
}
export function ruinSprite(v: number): Sprite {
  const vq = Math.floor(v * 4) / 4; return bake(`ruin:${vq}`, [-0.6, -0.4, 0.6, 0.3], g => drawRuin(g, vq), 128);
}
export function bubbleSprite(icon: string): Sprite { return bake(`bubble:${icon}`, [-0.26, -0.46, 0.26, 0.06], g => drawBubble(g, icon), 192); }

export function boatSprite(era: number, color: string, kind: 'trade' | 'fish'): Sprite {
  return bake(`boat:${era}:${color}:${kind}`, BOAT_BOUNDS, g => drawBoat(g, era, color, kind), 160);
}

/** Generic cached drawing (icons, UI bits). */
export function animalSprite(kind: 'sheep' | 'deer' | 'wolf', frame: number, v: number): Sprite {
  const vq = Math.floor(v * 3) / 3 + 0.1;
  return bake(`animal:${kind}:${frame}:${vq}`, [-0.3, -0.5, 0.3, 0.08], g => (kind === 'sheep' ? drawSheep : kind === 'deer' ? drawDeer : drawWolf)(g, frame, vq), 160);
}
export function monsterSprite(kind: string, frame: number): Sprite {
  if (kind === 'dragon') return bake(`dragon:${frame}`, [-1.1, -1.2, 0.8, 0.35], g => drawDragon(g, frame), 128);
  if (kind === 'crab') return bake(`crab:${frame}`, [-1.0, -1.0, 1.0, 0.25], g => drawCrab(g, frame), 128);
  if (kind === 'serpentcoil') return bake('serpentcoil', [-0.45, -0.45, 0.45, 0.1], g => drawSerpentCoil(g), 128);
  return bake(`serpent:${frame}`, [-0.35, -1.35, 0.5, 0.1], g => drawSerpentHead(g, frame / 4), 128);
}
export function custom(key: string, b: [number, number, number, number], draw: (g: Ctx) => void, spx = SPX) { return bake(key, b, draw, spx); }

/** Draw a sprite with its origin at screen (sx, sy), z px per tile. flip mirrors horizontally. */
/** Pick a pre-shrunk copy close to the drawn size (much faster than shrinking a big image every frame). */
export function level(s: Sprite, z: number): Cnv {
  if (!s.spx) return s.c;
  const i = Math.max(0, Math.min(4, Math.floor(Math.log2(s.spx / Math.max(1, z)))));
  if (i === 0) return s.c;
  s.mips ??= [];
  if (!s.mips[i]) {
    const prev = level(s, s.spx / 2 ** (i - 1));
    const { c, g } = newCanvas(Math.max(1, prev.width / 2), Math.max(1, prev.height / 2));
    (g as any).imageSmoothingQuality = 'high'; g.drawImage(prev, 0, 0, c.width, c.height);
    s.mips[i] = c; const mips = s.mips; finalize(c, img => { mips[i] = img; });
  }
  return s.mips[i];
}

export function blit(g: Ctx, s: Sprite, sx: number, sy: number, z: number, flip = false, alpha = 1) {
  if (alpha <= 0) return;
  if (alpha < 1) g.globalAlpha = alpha;
  const img = level(s, z);
  if (!flip) g.drawImage(img, sx + s.x0 * z, sy + s.y0 * z, (s.x1 - s.x0) * z, (s.y1 - s.y0) * z);
  else { g.save(); g.translate(sx, sy); g.scale(-1, 1); g.drawImage(img, s.x0 * z, s.y0 * z, (s.x1 - s.x0) * z, (s.y1 - s.y0) * z); g.restore(); }
  if (alpha < 1) g.globalAlpha = 1;
}

export function clearSpriteCache() { cache.clear(); }

export function carSprite(era: number, color: string, v: number, kind: number): Sprite { const vq = Math.floor(v * 6) / 6 + 0.05; return bake(`car:${Math.min(5, era)}:${color}:${vq}:${kind}`, CAR_BOUNDS, g => drawCar(g, Math.min(5, era), color, vq, kind), 128); }
export function planeSprite(era: number, color: string): Sprite { return bake(`plane:${era >= 5 ? 5 : 4}:${color}`, PLANE_BOUNDS, g => drawPlane(g, era, color), 128); }
export function rocketSprite(color: string): Sprite { return bake(`rocket:${color}`, [-0.3, -1.7, 0.3, 0.05], g => drawRocket(g, color), 160); }
export function ufoSprite(): Sprite { return bake('ufo', [-0.9, -0.4, 0.9, 0.2], g => drawUfo(g), 160); }
