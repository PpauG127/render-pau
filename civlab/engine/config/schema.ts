// Episode file format. One JSON file = one video (long and/or Short).
// The engine never needs code changes per episode: everything is declared here.
// See docs/EPISODE_FORMAT.md for the full reference with examples.

export type FormatId = 'long' | 'short';
export const FORMATS: Record<FormatId, { w: number; h: number }> = {
  long: { w: 1920, h: 1080 },
  short: { w: 1080, h: 1920 },
};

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
}

export interface CivCfg {
  id: string; name: string; color: string;
  /** Start tile (on land). */
  start: { x: number; y: number };
  population?: number;
  /** Economy/social traits, multipliers around 1. */
  traits?: { growth?: number; industry?: number; science?: number; trade?: number; farming?: number };
  /** Starting era index (0 primitive .. 5 future). */
  era?: number;
  food?: number; wood?: number; stone?: number; gold?: number;
}

/** Any event may be pinned to video time `t` (seconds) or to world `year`. */
export interface EventBase { t?: number; year?: number; civ?: string; toast?: string | false; sfx?: string }
export type EventCfg = EventBase & (
  | { type: 'era'; era: number }                                     // jump to a new era (technology)
  | { type: 'tech'; name: string; science?: number }                  // named discovery (toast + boost)
  | { type: 'spawn'; count: number }                                   // add inhabitants
  | { type: 'population'; target: number; over?: number }              // steer population to target over N seconds
  | { type: 'build'; building: string; at?: { x: number; y: number }; count?: number }
  | { type: 'resources'; food?: number; wood?: number; stone?: number; gold?: number }
  | { type: 'crisis'; name?: string; duration?: number; severity?: number }   // fictional economic crisis
  | { type: 'boom'; duration?: number; strength?: number }                   // economic boom
  | { type: 'trade'; with: string }                                    // open trade route (boats)
  | { type: 'bridge'; with: string }                                   // connect two islands
  | { type: 'disaster'; kind: 'storm' | 'fire' | 'flood'; duration?: number; at?: { x: number; y: number } }
  | { type: 'weather'; kind: 'clear' | 'rain' | 'snow'; duration?: number }
  | { type: 'coins'; amount?: number }                                 // visual coin shower over city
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
  style?: 'title' | 'subtitle' | 'caption' | 'chapter' | 'label';
  /** Only for one format. */
  format?: FormatId;
}

export interface UiCfg { t: number; show?: string[]; hide?: string[]; compare?: string }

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
  /** For a Short cut from the same episode: video window of the long timeline. */
  shortWindow?: { from: number; to: number };
}

/** Fill defaults + light validation with readable errors. */
export function normalize(ep: Episode): Episode {
  const err = (m: string) => { throw new Error(`episode "${ep.id ?? '?'}": ${m}`); };
  if (!ep.world) err('missing "world"');
  if (!ep.civs?.length) err('needs at least one civ in "civs"');
  if (!ep.time?.length) ep.time = [{ t: 0, year: 0 }, { t: ep.duration, year: 1000 }];
  ep.fps ??= 30;
  ep.events ??= []; ep.camera ??= []; ep.texts ??= []; ep.ui ??= [];
  ep.audio ??= {}; ep.sim ??= {};
  ep.sim.autoEra ??= ep.mode === 'simulation';
  ep.sim.randomEvents ??= ep.mode === 'simulation';
  ep.sim.maxVisibleVillagers ??= 90;
  ep.sim.buildSeconds ??= 2.4;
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
