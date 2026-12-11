// Live terrain changes ("terraform" events): each event produces a new version of the world
// that the renderer cross-fades to at the event time. The simulation keeps the original map.
import type { World } from './generate.js';
import { classify, SUB } from './generate.js';
import { bakeTerrain, type TerrainTex } from './terrain.js';
import type { Episode } from '../config/schema.js';

export interface TerrainStage { t: number; tex: TerrainTex }

export function applyTerraform(w: World, e: { kind: 'island' | 'mountain' | 'sink'; at: { x: number; y: number }; radius?: number; height?: number }): World {
  const height = w.height.slice(), r = e.radius ?? 5, amp = e.height ?? (e.kind === 'mountain' ? 1.0 : e.kind === 'island' ? 0.45 : 0.6);
  for (let j = 0; j < w.gh; j++) for (let i = 0; i < w.gw; i++) {
    const x = i / SUB, y = j / SUB, d = Math.hypot(x - e.at.x, y - e.at.y) / r; if (d >= 1) continue;
    // irregular coast: wobble the radius a little
    const ang = Math.atan2(y - e.at.y, x - e.at.x), wob = 1 + 0.18 * Math.sin(ang * 3 + e.at.x) + 0.1 * Math.sin(ang * 7 + e.at.y);
    const p = Math.max(0, 1 - (d / wob) ** 2), k = j * w.gw + i;
    const blend = p * p * (3 - 2 * p); // soft edge: no visible seam with the old sea floor
    if (e.kind === 'island') height[k] = Math.max(height[k], height[k] + (-0.18 + (amp + 0.18) * Math.pow(p, 0.6) - height[k]) * Math.min(1, blend * 1.6));
    else if (e.kind === 'mountain') height[k] = height[k] + amp * blend;
    else height[k] = Math.min(height[k], height[k] - amp * blend);
  }
  const tileH = new Float32Array(w.W * w.H), biome = new Uint8Array(w.W * w.H);
  const at = (f: Float32Array, x: number, y: number) => f[(y * SUB + SUB / 2) * w.gw + (x * SUB + SUB / 2)];
  for (let y = 0; y < w.H; y++) for (let x = 0; x < w.W; x++) { const h = at(height, x, y); tileH[y * w.W + x] = h; biome[y * w.W + x] = classify(h, at(w.temp, x, y), at(w.moist, x, y)); }
  return { ...w, height, tileH, biome };
}

/** Terrain versions over time: [base, after event 1, after event 2...]. */
export function terrainStages(ep: Episode, world: World, base: TerrainTex): TerrainStage[] {
  const stages: TerrainStage[] = [{ t: -1e9, tex: base }];
  let w = world;
  const evs = (ep.events ?? []).filter((e: any) => e.type === 'terraform' || e.type === 'biome').sort((a: any, b: any) => (a.t ?? 0) - (b.t ?? 0));
  for (const e of evs as any[]) {
    w = e.type === 'biome' ? { ...w, magic: [...((w as any).magic ?? []), { kind: e.kind, x: e.at.x, y: e.at.y, r: e.radius ?? 6 }] } as any : applyTerraform(w, e);
    stages.push({ t: (e.t ?? 0) + (e.type === 'biome' ? 0.2 : 0.6), tex: bakeTerrain(w) });
  }
  return stages;
}
