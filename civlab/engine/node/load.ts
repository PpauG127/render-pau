import fs from 'fs';
import path from 'path';
import { ROOT } from './platform-node.js';
import { normalize, type Episode, type FormatId } from '../config/schema.js';
import { generateWorld } from '../world/generate.js';
import { bakeTerrain } from '../world/terrain.js';
import { terrainStages } from '../world/terraform.js';
import { simulate } from '../sim/sim.js';
import { Scene } from '../scene/frame.js';
import { loadOverrides } from './overrides.js';
import { TownScene } from '../town/scene.js';
import { autoCamera } from '../scene/autodirector.js';

export function resolveEpisode(arg: string): { file: string; dir: string } {
  let file = arg;
  if (!fs.existsSync(file)) file = path.join(ROOT, 'experiments', arg);
  if (!fs.existsSync(file) && fs.existsSync(path.join(ROOT, 'experiments', arg + '.json'))) file = path.join(ROOT, 'experiments', arg + '.json');
  if (fs.existsSync(file) && fs.statSync(file).isDirectory()) file = path.join(file, 'episode.json');
  if (!fs.existsSync(file)) throw new Error(`episode not found: ${arg}`);
  return { file, dir: path.dirname(file) };
}

/** Reads an episode, resolving "extends": "<file>" (shallow merge: the child's keys win). */
export function readEpisode(file: string): Episode {
  const raw = JSON.parse(fs.readFileSync(file, 'utf8'));
  if (!raw.extends) return raw;
  const parent = readEpisode(path.resolve(path.dirname(file), raw.extends));
  const { extends: _x, ...rest } = raw; void _x;
  return { ...parent, ...rest };
}

export function load(arg: string, format: FormatId) {
  const { file, dir } = resolveEpisode(arg);
  const raw: any = readEpisode(file);
  if (raw.kind === 'town') {
    // close-up story Shorts: no world, no simulation
    raw.fps ??= 30;
    const scene = new TownScene(raw, format === 'short' ? 'short' : 'long');
    const ch: any = { buildings: [], year: () => 0 };
    return { ep: raw as Episode, world: null as any, tex: null as any, ch, scene: scene as unknown as Scene, dir, format, town: true };
  }
  const ep: Episode = normalize(raw);
  loadOverrides();
  const world = generateWorld(ep.world, ep.seed);
  const tex = bakeTerrain(world);
  const ch = simulate(ep, world);
  if ((ep as any).autoCamera) {
    const A = autoCamera(ch, ep); ep.camera = A.camera;
    if (!(ep as any).camera2?.length && A.camera2.length) (ep as any).camera2 = A.camera2;
    ep.ui = [...(ep.ui ?? []), ...A.ui].sort((a: any, b: any) => a.t - b.t);
  }
  const scene = new Scene(ch, tex, ep, format);
  scene.stages = terrainStages(ep, world, tex);
  return { ep, world, tex, ch, scene, dir, format, town: false };
}
export type Loaded = ReturnType<typeof load>;
