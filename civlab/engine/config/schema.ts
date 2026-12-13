// Episode file format. One JSON file = one video (long and/or Short).
// The engine never needs code changes per episode: everything is declared here.
// See docs/EPISODE_FORMAT.md for the full reference with examples.

export type FormatId = 'long' | 'short';
export const FORMATS: Record<FormatId, { w: number; h: number }> = {
  long: { w: 1920, h: 1080 },
  short: { w: 1080, h: 1920 },
};
/** Output resolution. 'qhd' (1440p) is the default: YouTube then serves it with its
 *  higher-quality encoder, so even 1080p viewers see a sharper picture. */
export type Resolution = 'hd' | 'qhd' | '4k';
const RES_K: Record<Resolution, number> = { hd: 1, qhd: 4 / 3, '4k': 2 };
export function frameSize(format: FormatId, res: Resolution = 'qhd') {
  const k = RES_K[res] ?? RES_K.qhd, f = FORMATS[format];
  return { w: Math.round(f.w * k / 2) * 2, h: Math.round(f.h * k / 2) * 2 };
}

export interface IslandCfg { x: number; y: number; r: number; /** 0..1 coast irregularity */ rough?: number; /** stretch */ sx?: number; sy?: number; height?: number }
export interface WorldCfg {
  width: number; height: number;
  /** Land masses. Omit for a fully procedural archipelago from the seed. */
  islands?: IslandCfg[];
  /** Extra procedural land amount (-0.3..0.3). */
  landBias?: number;
  /** 0 cold .. 1 hot; 0 dry .. 1 wet. Changes biomes (snow, desert, jungle). */
  temperature?: number; moisture?: number;
  /** Multipliers for resource density. */
  forest?: number; mountains?: number; fertility?: number;
  /** Rivers to carve (count, from mountains to sea). */
  rivers?: number;
  /** Magic biome regions from the start: [{kind, x, y, r}]. */
  magic?: { kind: 'crystal' | 'candy' | 'corrupted' | 'mushroom' | 'swamp'; x: number; y: number; r: number }[];
  /** Mirror the left half onto the right half (perfectly equivalent territories). */
  mirror?: boolean;
}

export interface CivCfg {
  id: string; name: string; color: string;
  /** Start tile (on land). */
  start: { x: number; y: number };
  population?: number;
  /** Economy/social traits, multipliers around 1. */
  traits?: { growth?: number; industry?: number; science?: number; trade?: number; farming?: number; military?: number };
  /** Share of adults that are women (0..1, default 0.5) and share of children (default 0.25). */
  women?: number; kids?: number;
  /** Starting era index (0 primitive .. 5 future). */
  era?: number;
  food?: number; wood?: number; stone?: number; gold?: number;
}

/** Any event may be pinned to video time `t` (seconds) or to world `year`. */
export interface EventBase { t?: number; year?: number; civ?: string; toast?: string | false; sfx?: string }
export type EventCfg = EventBase & (
  | { type: 'era'; era: number }                                     // jump to a new era (technology)
  | { type: 'tech'; name: string; science?: number }                  // named discovery (toast + boost)
  | { type: 'spawn'; count: number; sex?: 'male' | 'female' | 'mixed' } // add inhabitants
  | { type: 'demographics'; men?: number; women?: number; kids?: number } // set exact cohorts
  | { type: 'war'; with: string; duration?: number; winner?: string; conquer?: boolean; army?: number; enemyArmy?: number; draft?: number; travel?: number }
  /** Total war resolved by the rules (chained battles, reinforcements, front line, capital capture). */
  /** God powers (all accept civ = target, optional at {x,y}, toast). */
  | { type: 'tornado' | 'lightning' | 'storm' | 'acidrain' | 'lava' | 'nuke' | 'blackhole' | 'bless' | 'curse' | 'vanish' | 'zombies'; at?: { x: number; y: number }; duration?: number; count?: number; radius?: number; severity?: number; share?: number; all?: boolean; size?: number }
  /** Monsters attack a town; the town fights back (outcome from its strength unless forced). */
  | { type: 'monster'; kind: 'dragon' | 'crab' | 'serpent'; duration?: number; outcome?: 'slain' | 'escapes'; size?: number }
  /** A band of raiders attacks the town (real battle). */
  | { type: 'bandits'; count?: number; duration?: number }
  /** A world age: changes the look and the rules of the whole world for a while. */
  | { type: 'age'; kind: 'hope' | 'shadows' | 'frost' | 'embers' | 'fury' | 'marvels' | 'sun' | 'rain' | 'bloodmoon'; duration?: number }
  /** A magic biome spreads over an area (terrain colour + its own trees): crystal, candy, corrupted, mushroom, swamp. */
  | { type: 'biome'; kind: 'crystal' | 'candy' | 'corrupted' | 'mushroom' | 'swamp'; at: { x: number; y: number }; radius?: number }
  /** A giant meteor approaches over `hitAfter` s; a rocket (launched at `launchAfter`) destroys it in the sky + fireworks. */
  | { type: 'skythreat'; hitAfter?: number; launchAfter?: number; size?: number; fireworks?: number; saved?: string }
  /** Reshape the land: raise an island/mountain or sink land into the sea (renderer swaps the terrain). */
  | { type: 'terraform'; kind: 'island' | 'mountain' | 'sink'; at: { x: number; y: number }; radius?: number; height?: number }
  | { type: 'campaign'; with: string; maxPhases?: number; duration?: number }
  | { type: 'peace'; with: string }
  | { type: 'conquer'; with: string }                                  // instant takeover of a civ
  | { type: 'army'; soldiers: number }
  | { type: 'fortify' }                                                // city walls (era-styled)
  | { type: 'plague'; name?: string; duration?: number; severity?: number }
  | { type: 'migrate'; to: string; count?: number; duration?: number }
  | { type: 'meteor' | 'explosion' | 'quake' | 'volcano'; at?: { x: number; y: number }; size?: number; duration?: number }
  | { type: 'night'; duration?: number }
  | { type: 'revolt'; as: string; share?: number }                    // part of the civ breaks away as a new (dormant) civ
  | { type: 'riot'; duration?: number; count?: number; fires?: number }
  | { type: 'rocket' }
  | { type: 'ufo'; duration?: number; abduct?: number; size?: number }
  | { type: 'fireworks'; duration?: number }
  | { type: 'winter' | 'drought'; duration?: number }
  | { type: 'discover'; resource?: 'gold' | 'oil' | 'diamonds'; amount?: number; at?: { x: number; y: number } }
  | { type: 'bubble'; icon?: 'heart' | 'angry' | 'money' | 'sick' | 'happy' | 'sad' | 'sword' | 'question' | 'exclaim' | 'baby'; count?: number; duration?: number }
  | { type: 'population'; target: number; over?: number }              // steer population to target over N seconds
  | { type: 'build'; building: string; at?: { x: number; y: number }; count?: number }
  | { type: 'resources'; food?: number; wood?: number; stone?: number; gold?: number }
  | { type: 'crisis'; name?: string; duration?: number; severity?: number }   // fictional economic crisis
  | { type: 'boom'; duration?: number; strength?: number }                   // economic boom
  | { type: 'trade'; with: string }                                    // open trade route (boats)
  | { type: 'bridge'; with: string }                                   // connect two islands
  | { type: 'disaster'; kind: 'storm' | 'fire' | 'flood'; duration?: number; at?: { x: number; y: number } }
  | { type: 'weather'; kind: 'clear' | 'rain' | 'snow'; duration?: number }
  | { type: 'coins'; amount?: number; duration?: number }             // coin shower (duration = keeps raining)
  | { type: 'set'; stat: string; value: number }                       // hard override of a stat
);

export interface CameraKey {
  t: number;
  /** Explicit position (tiles) or a target: "civ:<id>", "world", "villager:<civ>:<n>", "boat:<n>", "between:<a>:<b>". */
  x?: number; y?: number; target?: string;
  /** Tiles visible across the short side of the frame (smaller = closer). */
  view?: number;
  ease?: string; cut?: boolean;
  /** Gentle orbit/drift amount (0 = locked). */
  drift?: number;
}

export interface TextCfg {
  t: number; d: number; text: string;
  style?: 'title' | 'subtitle' | 'caption' | 'chapter' | 'label' | 'marker' | 'counter' | 'number';
  /** marker: arrow + label pinned to a world target ("civ:<id>", "villager:<civ>:<n>", "boat:<n>") or x/y. */
  target?: string; x?: number; y?: number;
  /** counter: live number of a stat ("pop", "women", "soldiers", "casualties", "gold"…) of `civ`. */
  stat?: string; civ?: string;
  /** Only for one format. */
  format?: FormatId;
}

export interface UiCfg { t: number; show?: string[]; hide?: string[]; compare?: string; chart?: string }

export interface AudioCfg {
  /** Music file (path relative to repo root, or a key from audio/library.json). */
  music?: string; musicVolume?: number;
  /** Narration audio file (relative to the episode folder). Music ducks under it. */
  narration?: string;
  ambience?: boolean; sfx?: boolean;
}

export interface Episode {
  id: string; title?: string;
  seed: number;
  fps?: number;
  /** Seconds. */
  duration: number;
  /** 'director' = scripted events drive the story; 'simulation' = rules + randomness drive it. */
  mode: 'director' | 'simulation';
  world: WorldCfg;
  civs: CivCfg[];
  /** Video time → world year keyframes, e.g. [{t:0,year:0},{t:470,year:1000}]. */
  time: { t: number; year: number }[];
  events?: EventCfg[];
  camera?: CameraKey[];
  /** Optional per-format overrides of camera keys (same shape). */
  cameraShort?: CameraKey[];
  texts?: TextCfg[];
  ui?: UiCfg[];
  audio?: AudioCfg;
  /** Simulation tuning (rarely needed). */
  sim?: { autoEra?: boolean; maxVisibleVillagers?: number; buildSeconds?: number; randomEvents?: boolean };
  /** Output resolution: 'hd' 1080p, 'qhd' 1440p (default), '4k'. */
  resolution?: Resolution;
  /** For a Short cut from the same episode: video window of the long timeline. */
  shortWindow?: { from: number; to: number };
}

/** Fill defaults + light validation with readable errors. */
import { raceOf, raceName } from '../sim/races.js';
import { shade } from '../core/math.js';

export function normalize(ep: Episode): Episode {
  const err = (m: string) => { throw new Error(`episode "${ep.id ?? '?'}": ${m}`); };
  if (!ep.world) err('missing "world"');
  if (!ep.civs?.length) err('needs at least one civ in "civs"');
  if (!ep.time?.length) ep.time = [{ t: 0, year: 0 }, { t: ep.duration, year: 1000 }];
  ep.fps ??= 30;
  if ((ep as any).camera === 'auto') { (ep as any).autoCamera ??= true; ep.camera = []; }
  ep.events ??= []; ep.camera ??= []; ep.texts ??= []; ep.ui ??= [];
  ep.audio ??= {}; ep.sim ??= {};
  ep.sim.autoEra ??= ep.mode === 'simulation';
  ep.sim.randomEvents ??= ep.mode === 'simulation';
  ep.sim.maxVisibleVillagers ??= 90;
  ep.sim.buildSeconds ??= 2.4;
  // races: multiply race traits into the civ's traits (once)
  for (const c of ep.civs as any[]) {
    if (c.race && !c._race) { c._race = true; const R = raceOf(c.race); c.traits ??= {}; for (const [k, v] of Object.entries(R.traits)) c.traits[k] = (c.traits[k] ?? 1) * v; }
  }
  // kingdoms: every civ gets a dormant splinter kingdom that can break away when a ruler dies
  if ((ep.sim as any).diplomacy) {
    const base = ep.civs.filter((c: any) => !c.dormant && !c._splinter);
    for (const [i, c] of base.entries()) {
      if (ep.civs.some((d: any) => d._of === c.id)) continue;
      const R = raceOf((c as any).race), nm = raceName(R, ep.seed * 0.0137 + i * 0.31, i * 0.17 + 0.05, i * 0.23 + 0.11);
      const kn = R.kingdom[(i + 1) % R.kingdom.length].replace('{n}', nm);
      ep.civs.push({ ...c, id: c.id + '~', name: kn, color: ['#8e5bd6', '#e0a03a', '#2fb3c9', '#d65b9e', '#9bbf3a', '#e86a4a', '#5a7be0'][(i + ep.civs.length) % 7], population: 0, dormant: true, _splinter: true, _of: c.id, _race: true, founders: undefined } as any);
    }
  }
  // bandits: a hidden civ that only appears during raids
  if (ep.events?.some((e: any) => e.type === 'bandits') && !ep.civs.some(c => c.id === 'bandits'))
    ep.civs.push({ id: 'bandits', name: 'Bandits', color: '#4b4038', race: 'human', population: 0, dormant: true, start: ep.civs[0].start, _bandit: true, _race: true } as any);
  const ids = new Set<string>();
  for (const c of ep.civs) {
    if (ids.has(c.id)) err(`duplicate civ id "${c.id}"`); ids.add(c.id);
    c.population ??= 10; c.era ??= 0; c.traits ??= {};
  }
  for (const e of ep.events) {
    if (e.t == null && e.year == null) err(`event ${JSON.stringify(e)} needs "t" or "year"`);
    if (e.civ && !ids.has(e.civ)) err(`event references unknown civ "${e.civ}"`);
  }
  ep.time.sort((a, b) => a.t - b.t);
  ep.camera.sort((a, b) => a.t - b.t);
  ep.cameraShort?.sort((a, b) => a.t - b.t);
  ep.ui.sort((a, b) => a.t - b.t);
  return ep;
}
