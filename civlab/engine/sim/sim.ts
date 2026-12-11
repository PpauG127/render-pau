// The simulation turns an episode config into a Chronicle: a complete, immutable
// timeline of everything that happens (stats, buildings, roads, boats, events).
// It runs in well under a second, so every render process rebuilds it from scratch
// and any frame can be drawn independently => deterministic parallel rendering.
import type { Episode, EventCfg } from '../config/schema.js';
import { World, isBuildable, isWater, isLand, B } from '../world/generate.js';
import { Nav, type Pt } from '../world/nav.js';
import { hash01, ihash } from '../core/rng.js';
import { clamp, easeInOut, piecewise, lastLE } from '../core/math.js';
import { ERAS, BUILDINGS, type BuildingType } from './catalog.js';
import { ERA_POWER, fightCurves, strengthAt, type Battle } from './war.js';
import { PATHS, techCost, eraFromTechs, type TechFx } from './techs.js';

export const DT = 0.1; // simulation step, video seconds
const fmtN = (n: number) => n >= 1e6 ? (n / 1e6).toFixed(1) + 'M' : n >= 1e4 ? Math.round(n / 1e3) + 'K' : Math.round(n).toLocaleString('en-US');

export interface Building {
  id: number; type: BuildingType; civ: number;
  x: number; y: number; w: number; h: number;
  t0: number; t1: number;
  /** Visual era changes over time (first entry = original). */
  styles: { t: number; era: number }[];
  destroyed?: number; burnFrom?: number;
  v: number;
  /** bridge end */
  x2?: number; y2?: number;
  /** dock: water side direction */
  dir?: [number, number];
  /** Ownership changes (conquest). First owner = civ at construction. */
  owners?: { t: number; civ: number }[];
  /** Destroyed buildings that leave rubble (abandoned, quake, meteor). */
  ruin?: boolean;
}
export const civAt = (b: Building, t: number) => {
  if (!b.owners) return b.civ; let c = b.owners[0].civ; for (const o of b.owners) if (o.t <= t) c = o.civ; return c;
};
export interface Wall { civ: number; t0: number; t1: number; cx: number; cy: number; r: number; destroyed?: number }
export interface Effect { kind: 'meteor' | 'volcano' | 'quake' | 'explosion' | 'rocket' | 'ufo' | 'fireworks' | 'riot' | 'sparkle'; t: number; dur: number; x: number; y: number; civ: number; size: number; count?: number }
export interface Bubble { civ: number; t0: number; t1: number; icon: string; count: number }
export interface LogEv { t: number; kind: string; civ: number; text?: string; x?: number; y?: number; value?: number; sfx?: string; sub?: string; icon?: string }
export interface Route { a: number; b: number; t0: number; t1?: number; path: Pt[]; kind: 'trade' | 'fish' | 'migrate'; civ: number }
export interface RoadTile { k: number; t: number; civ: number }

export const STATS = ['pop', 'food', 'wood', 'stone', 'gold', 'science', 'era', 'territory', 'mood', 'cap', 'men', 'women', 'kids', 'soldiers', 'casualties', 'sick', 'births', 'deaths', 'ore', 'special', 'robots', 'warbots', 'tech', 'military', 'workers'] as const;
export type Stat = typeof STATS[number];

export interface CivRun {
  idx: number; id: string; name: string; color: string;
  cx: number; cy: number; island: number;
  samples: Record<Stat, Float32Array>;
  /** Time each visible villager slot first appears. */
  villagerBorn: number[];
  center: Building;
  /** Time this civ first exists (revolutions create civs mid-video). */
  appearsAt: number;
  /** Named founders (villager slots 0..n-1) and the time each one dies. */
  founders: { name: string; sex: 'm' | 'f'; diesAt: number }[];
  /** Barrier side (+1 / -1) when a barrier splits the world. */
  side: number;
}

export interface Chronicle {
  ep: Episode; world: World; n: number;
  civs: CivRun[];
  buildings: Building[];
  roads: RoadTile[];
  treeGone: Float32Array; // per nature object: removal time (Infinity = stays)
  log: LogEv[];
  routes: Route[];
  weather: { t0: number; t1: number; kind: string }[];
  battles: Battle[]; walls: Wall[]; effects: Effect[]; bubbles: Bubble[];
  night: { t0: number; t1: number }[];
  seasons: { t0: number; t1: number; kind: 'winter' | 'drought'; civ: number }[];
  shakes: { t: number; amp: number; dur: number }[];
  /** Energy barrier separating the civs until time `t`. */
  barrier?: { x0: number; y0: number; x1: number; y1: number; untilYear: number; t: number };
  year(t: number): number;
  stat(civ: number, s: Stat, t: number): number;
  visibleVillagers(civ: number, t: number): number;
  landNav: Nav; waterNav: Nav;
}

interface CivState {
  pop: number; food: number; wood: number; stone: number; gold: number; science: number; era: number;
  crisisUntil: number; crisisSev: number; boomUntil: number; boomK: number;
  steer?: { from: number; to: number; t0: number; t1: number };
  nextBuild: number; cand: number[]; tradeWith: Set<number>;
  eraShown: number;
  men: number; women: number; kids: number; soldiers: number; casualties: number; births: number; deaths: number;
  sickUntil: number; sickSev: number; nextAbandon: number; peak?: number; dormant: boolean;
  techs: number; mult: Required<Omit<TechFx, 'robots' | 'warbots' | 'shield'>> & { robots: boolean; warbots: boolean; shield: boolean };
  ore: number; special: number; robots: number; warbots: number; babyUntil: number; nextRandom: number;
}

export function simulate(ep: Episode, world: World): Chronicle {
  const { W, H } = world;
  const N = Math.ceil(ep.duration / DT) + 1;
  const yearKeys = ep.time.map(k => ({ x: k.t, y: k.year }));
  const year = (t: number) => piecewise(yearKeys, t);
  const timeOfYear = (y: number) => piecewise(ep.time.map(k => ({ x: k.year, y: k.t })), y);
  const buildSec = ep.sim!.buildSeconds!;

  const occ = new Int32Array(W * H).fill(-1);
  const roadMask = new Uint8Array(W * H);
  const treeGone = new Float32Array(world.objects.length).fill(Infinity);
  const buildings: Building[] = [];
  const roads: RoadTile[] = [];
  const log: LogEv[] = [];
  const routes: Route[] = [];
  const weather: Chronicle['weather'] = [];
  const battles: Battle[] = [], walls: Wall[] = [], effects: Effect[] = [], bubbles: Bubble[] = [];
  const night: Chronicle['night'] = [], shakes: Chronicle['shakes'] = [], seasons: Chronicle['seasons'] = [];
  const later: { t: number; f: () => void }[] = [];
  const flows: { a: number; b: number; t0: number; t1: number; perSec: number }[] = [];
  const blocked = new Uint8Array(W * H);
  const nearMtn = new Uint8Array(W * H);
  for (const o of world.objects) if (o.kind === 'mountain') {
    blocked[o.tile] = 1;
    const ox = Math.floor(o.x), oy = Math.floor(o.y), R = Math.ceil(1.2 * o.s);
    for (let j = -R; j <= 1; j++) for (let i = -R; i <= R; i++) { const x = ox + i, y = oy + j; if (x >= 0 && y >= 0 && x < W && y < H) nearMtn[y * W + x] = 1; }
  }

  const clearTile = (k: number, t: number) => {
    const l = world.objByTile.get(k); if (!l) return;
    for (const i of l) if (treeGone[i] > t) treeGone[i] = t;
  };

  // ---- civs ----
  const civs: CivRun[] = []; const st: CivState[] = [];
  ep.civs.forEach((c, idx) => {
    // snap start to a buildable tile
    // nearest buildable tile, preferring open ground (no mountains/water within ~4 tiles)
    let best = -1, bd = Infinity;
    const openness = (k: number) => { let bad = 0; const x = k % W, y = (k / W) | 0;
      for (let j = -4; j <= 4; j++) for (let i = -4; i <= 4; i++) { const n = (y + j) * W + x + i; if (n < 0 || n >= W * H || nearMtn[n] || !isLand(world.biome[n])) bad++; } return bad; };
    for (let k = 0; k < W * H; k++) {
      if (!isBuildable(world.biome[k]) || blocked[k] || nearMtn[k]) continue;
      const d = Math.hypot(k % W - c.start.x, ((k / W) | 0) - c.start.y); if (d > 9) continue;
      const sc = d + openness(k) * 0.6; if (sc < bd) { bd = sc; best = k; }
    }
    if (best < 0) for (let k = 0; k < W * H; k++) { if (!isBuildable(world.biome[k]) || blocked[k]) continue; const d = Math.hypot(k % W - c.start.x, ((k / W) | 0) - c.start.y); if (d < bd) { bd = d; best = k; } }
    const cx = best % W, cy = (best / W) | 0, island = world.island[best];
    const cand = (world.islandTiles[island] ?? []).slice().sort((a, b) => score(a) - score(b));
    function score(k: number) { return Math.hypot(k % W - cx, ((k / W) | 0) - cy) + ihash(k, 7, ep.seed) * 1.6; }
    const samples = {} as Record<Stat, Float32Array>;
    for (const s of STATS) samples[s] = new Float32Array(N);
    const run: CivRun = { idx, id: c.id, name: c.name, color: c.color, cx: cx + 1, cy: cy + 1, island, samples, villagerBorn: [], center: null as any, appearsAt: (c as any).dormant ? 1e9 : -1e9,
      founders: ((c as any).founders ?? []).map((f: any, j: number) => ({ name: f.name, sex: f.sex ?? (j % 2 ? 'f' : 'm'), diesAt: f.diesYear != null ? timeOfYear(f.diesYear) : 1e9 })), side: 0 };
    civs.push(run);
    const kidsF = c.kids ?? 0.25, womenF = c.women ?? 0.5, adults = c.population! * (1 - kidsF);
    st.push({ techs: 0, mult: { food: 1, prod: 1, science: 1, growth: 1, military: 1, defense: 1, longevity: 1, robots: false, warbots: false, shield: false }, ore: 0, special: 0, robots: 0, warbots: 0, babyUntil: -1, nextRandom: 0,
      dormant: !!(c as any).dormant, men: adults * (1 - womenF), women: adults * womenF, kids: c.population! * kidsF, soldiers: 0, casualties: 0, births: 0, deaths: 0, sickUntil: -1, sickSev: 0, nextAbandon: 0,
      pop: c.population!, food: c.food ?? 100, wood: c.wood ?? 50, stone: c.stone ?? 0, gold: c.gold ?? 0, science: ERAS[c.era!].science, era: c.era!,
      crisisUntil: -1, crisisSev: 0, boomUntil: -1, boomK: 1, nextBuild: 0.3, cand, tradeWith: new Set(), eraShown: c.era! });
  });

  // world barrier: a straight wall that keeps civilizations apart until a given year
  const bar = (ep as any).barrier as { x0: number; y0: number; x1: number; y1: number; untilYear: number } | undefined;
  const barrierT = bar ? timeOfYear(bar.untilYear) : -1;
  const sideOf = (x: number, y: number) => bar ? Math.sign((bar.x1 - bar.x0) * (y - bar.y0) - (bar.y1 - bar.y0) * (x - bar.x0)) || 1 : 0;
  civs.forEach(c => { c.side = sideOf(c.cx, c.cy); });
  if (bar) { shakes.push({ t: barrierT, amp: 1.4, dur: 2.5 }); log.push({ t: barrierT, kind: 'barrier', civ: 0, text: 'THE BARRIER IS DOWN' }); }
  // reserved street grid (every 3rd row/col through the town centre)
  const isStreet = (civ: number, x: number, y: number) => {
    const c = civs[civ]; return ((x - c.cx + 300) % 3 === 0) || ((y - c.cy + 300) % 3 === 0);
  };

  const fits = (civ: number, type: BuildingType, x: number, y: number) => {
    const d = BUILDINGS[type];
    for (let j = 0; j < d.h; j++) for (let i = 0; i < d.w; i++) {
      const tx = x + i, ty = y + j; if (tx < 1 || ty < 1 || tx >= W - 1 || ty >= H - 1) return false;
      const k = ty * W + tx;
      if (occ[k] >= 0 || blocked[k] || (nearMtn[k] && type !== 'mine') || !isBuildable(world.biome[k]) || world.island[k] !== civs[civ].island) return false;
      if (type !== 'farm' && type !== 'center' && type !== 'dock' && isStreet(civ, tx, ty)) return false;
      if (type === 'farm' && roadMask[k]) return false;
      if (bar && sideOf(tx + 0.5, ty + 0.5) !== civs[civ].side) return false;
      if (bar && Math.abs((bar.x1 - bar.x0) * (ty + 0.5 - bar.y0) - (bar.y1 - bar.y0) * (tx + 0.5 - bar.x0)) / Math.hypot(bar.x1 - bar.x0, bar.y1 - bar.y0) < 1.6) return false;
    }
    return true;
  };

  const addBuilding = (civ: number, type: BuildingType, x: number, y: number, t: number, extra: Partial<Building> = {}): Building => {
    const d = BUILDINGS[type];
    const s = st[civ];
    const era = Math.max(s.era, d.minEra);
    const b: Building = { id: buildings.length, type, civ, x, y, w: d.w, h: d.h, t0: t, t1: t + buildSec * d.buildTime, styles: [{ t, era }], v: hash01(ep.seed, buildings.length), ...extra };
    buildings.push(b);
    for (let j = 0; j < d.h; j++) for (let i = 0; i < d.w; i++) { const k = (y + j) * W + x + i; occ[k] = b.id; clearTile(k, t); }
    // streets next to the new building appear with it
    if (type !== 'farm' && type !== 'dock' && type !== 'bridge') {
      for (let j = -1; j <= d.h; j++) for (let i = -1; i <= d.w; i++) {
        const tx = x + i, ty = y + j, k = ty * W + tx;
        if (tx < 0 || ty < 0 || tx >= W || ty >= H || roadMask[k] || occ[k] >= 0) continue;
        if (!isLand(world.biome[k]) || blocked[k] || world.island[k] !== civs[civ].island) continue;
        if (!isStreet(civ, tx, ty)) continue;
        roadMask[k] = 1; roads.push({ k, t: t + 0.2, civ }); clearTile(k, t + 0.2);
      }
    }
    log.push({ t, kind: 'build', civ, x: x + d.w / 2, y: y + d.h / 2, text: type });
    log.push({ t: b.t1, kind: 'built', civ, x: x + d.w / 2, y: y + d.h / 2, text: type });
    return b;
  };

  const coastal = (k: number) => {
    const x = k % W, y = (k / W) | 0;
    for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
      const n = (y + dy) * W + x + dx; if (isWater(world.biome[n])) return [dx, dy] as [number, number];
    }
    return null;
  };

  const findSite = (civ: number, type: BuildingType, t: number): [number, number, Partial<Building>] | null => {
    const s = st[civ], c = civs[civ], d = BUILDINGS[type];
    const nHouses = buildings.filter(b => b.civ === civ && b.type === 'house' && !b.destroyed).length;
    const townR = 2.5 + Math.sqrt(nHouses + 4) * 1.25;
    if (type === 'dock') {
      // coastal tile closest to the trade partner (or to the centre)
      const partner = [...s.tradeWith][0];
      const tx = partner != null ? civs[partner].cx : c.cx, ty = partner != null ? civs[partner].cy : c.cy;
      let best: [number, number, Partial<Building>] | null = null, bd = Infinity;
      for (const k of s.cand) {
        if (occ[k] >= 0 || blocked[k]) continue; const dir = coastal(k); if (!dir) continue;
        const x = k % W, y = (k / W) | 0;
        const dd = Math.hypot(x - tx, y - ty) + Math.hypot(x - c.cx, y - c.cy) * 0.6;
        if (dd < bd) { bd = dd; best = [x, y, { dir }]; }
      }
      return best;
    }
    for (const k of s.cand) {
      const x = k % W, y = (k / W) | 0, dist = Math.hypot(x - c.cx, y - c.cy);
      if (type === 'farm' && (dist < townR + 1 || world.biome[k] === B.SAND || world.biome[k] === B.HILL)) continue;
      if (type === 'house' && dist > townR + 2.5) continue;
      if (type === 'mine') {
        let nearHill = false;
        for (let j = -1; j <= 1; j++) for (let i = -1; i <= 1; i++) { const n = (y + j) * W + x + i; if (blocked[n] || world.biome[n] === B.HILL) nearHill = true; }
        if (!nearHill) continue;
      }
      if (fits(civ, type, x, y)) return [x, y, {}];
    }
    return null;
  };

  const doBuild = (civ: number, type: BuildingType, t: number, at?: { x: number; y: number }) => {
    let site: [number, number, Partial<Building>] | null = null;
    if (at) {
      // nearest free fitting tile to the requested position
      const order = st[civ].cand.slice().sort((a, b) => Math.hypot(a % W - at.x, ((a / W) | 0) - at.y) - Math.hypot(b % W - at.x, ((b / W) | 0) - at.y));
      for (const k of order) if (fits(civ, type, k % W, (k / W) | 0)) { site = [k % W, (k / W) | 0, {}]; break; }
    } else site = findSite(civ, type, t);
    if (!site) return null;
    return addBuilding(civ, type, site[0], site[1], t, site[2]);
  };

  // town centres
  civs.forEach((c, i) => {
    if ((ep.civs[i] as any).empty) {
      // starting from nothing: the first shelter (centre) is built by hand during the first seconds
      let x = c.cx - 1, y = c.cy - 1;
      if (!fits(i, 'center', x, y)) { const s2 = findSite(i, 'center', 0); if (s2) [x, y] = s2; }
      const t0 = (ep.civs[i] as any).emptyAt ?? 0.6; c.center = addBuilding(i, 'center', x, y, t0); c.center.t1 = t0 + buildSec * 2.2;
      c.cx = x + 1; c.cy = y + 1; st[i].food = 0; st[i].wood = 0; st[i].stone = 0; st[i].gold = 0; st[i].nextBuild = c.center.t1;
      st[i].cand.sort((a, b) => Math.hypot(a % W - c.cx, ((a / W) | 0) - c.cy) + ihash(a, 7, ep.seed) * 1.6 - Math.hypot(b % W - c.cx, ((b / W) | 0) - c.cy) - ihash(b, 7, ep.seed) * 1.6);
      return;
    }
    if (st[i].dormant) { st[i].pop = st[i].men = st[i].women = st[i].kids = 0; c.center = { id: -1, type: 'center', civ: i, x: c.cx - 1, y: c.cy - 1, w: 2, h: 2, t0: 1e9, t1: 1e9, styles: [{ t: 0, era: 0 }], v: 0 } as Building; return; }
    let x = c.cx - 1, y = c.cy - 1;
    if (!fits(i, 'center', x, y)) { const s = findSite(i, 'center', 0); if (s) [x, y] = s; }
    c.center = addBuilding(i, 'center', x, y, -10);
    c.center.t1 = -10 + 0.01;
    c.cx = x + 1; c.cy = y + 1;
    st[i].cand.sort((a, b) => Math.hypot(a % W - c.cx, ((a / W) | 0) - c.cy) + ihash(a, 7, ep.seed) * 1.6 - Math.hypot(b % W - c.cx, ((b / W) | 0) - c.cy) - ihash(b, 7, ep.seed) * 1.6);
  });
  // initial houses already standing at t=0
  civs.forEach((c, i) => {
    if (st[i].dormant || (ep.civs[i] as any).empty) return;
    const n = Math.ceil(st[i].pop / ERAS[st[i].era].houseCap);
    for (let h = 0; h < n; h++) { const b = doBuild(i, 'house', -5); if (b) { b.t1 = -5 + 0.01; } }
  });

  // ---- events (resolved to video time) ----
  const evs = (ep.events ?? []).map(e => ({ ...e, _t: e.t ?? timeOfYear(e.year!) })).sort((a, b) => a._t - b._t);
  let ei = 0;
  const civIdx = (id?: string) => (id == null ? -1 : ep.civs.findIndex(c => c.id === id));

  /** Change total population keeping the men/women/kids proportions. */
  const scalePop = (s: CivState, to: number) => {
    to = Math.max(0, to); const tot = s.men + s.women + s.kids;
    if (tot <= 0) { s.men = to * 0.375; s.women = to * 0.375; s.kids = to * 0.25; }
    else { const k = to / tot; s.men *= k; s.women *= k; s.kids *= k; }
    s.pop = s.men + s.women + s.kids;
  };
  const addPeople = (s: CivState, n: number, sex: 'male' | 'female' | 'mixed' = 'mixed') => {
    if (sex === 'male') s.men += n; else if (sex === 'female') s.women += n; else { s.men += n * 0.4; s.women += n * 0.4; s.kids += n * 0.2; }
    s.men = Math.max(0, s.men); s.women = Math.max(0, s.women); s.kids = Math.max(0, s.kids);
    s.pop = s.men + s.women + s.kids;
  };
  const townRadius = (civ: number, t: number) => {
    const n = buildings.filter(b => b.civ === civ && b.type === 'house' && b.t0 <= t && !(b.destroyed != null && b.destroyed <= t)).length;
    return 2.5 + Math.sqrt(n + 4) * 1.25;
  };
  const nearestLand = (x: number, y: number, island: number) => {
    let best = -1, bd = Infinity;
    for (const k of world.islandTiles[island] ?? []) { const d = Math.hypot(k % W + 0.5 - x, ((k / W) | 0) + 0.5 - y); if (d < bd && !blocked[k]) { bd = d; best = k; } }
    return best < 0 ? [x, y] : [best % W + 0.5, ((best / W) | 0) + 0.5];
  };
  const destroyNear = (civ: number, x: number, y: number, r: number, t: number, max = 99, fire = true) => {
    const v = buildings.filter(b => (civ < 0 || b.civ === civ) && b.type !== 'bridge' && b.type !== 'center' && b.t0 <= t && (b.destroyed == null || b.destroyed > t) && Math.hypot(b.x + b.w / 2 - x, b.y + b.h / 2 - y) < r)
      .sort((a, b) => Math.hypot(a.x - x, a.y - y) - Math.hypot(b.x - x, b.y - y)).slice(0, max);
    v.forEach((b, i) => { if (fire) b.burnFrom = t + i * 0.15; b.destroyed = t + (fire ? 3 + i * 0.15 : 0.6 + i * 0.1); b.ruin = true; });
    return v.length;
  };
  const coastTile = (island: number, tx: number, ty: number, nearX: number, nearY: number) => {
    let best = -1, bd = Infinity;
    for (const k of world.islandTiles[island] ?? []) {
      if (!coastal(k) || blocked[k]) continue; const x = k % W, y = (k / W) | 0;
      const d = Math.hypot(x - nearX, y - nearY) + Math.hypot(x - tx, y - ty) * 0.5; if (d < bd) { bd = d; best = k; }
    }
    return best;
  };
  const connected = (a: number, b: number, t: number) => civs[a].island === civs[b].island ||
    buildings.some(x => x.type === 'bridge' && x.t1 <= t && ((x.civ === a || x.civ === b)));

  function planBattle(a: number, b: number, t: number, e: any) {
    const A = civs[a], Bc = civs[b], sa = st[a], sb = st[b];
    for (const [k, other] of [[a, b], [b, a]] as const) {
      const s2 = st[k];
      // draft: a share of the men (more in early eras, smaller professional armies later)
      const draft = e.draft ?? [0.3, 0.3, 0.25, 0.12, 0.05, 0.03][st[k].era];
      if (e.noDraft) continue;
      s2.soldiers = Math.max(s2.soldiers, 4, Math.round(s2.men * draft * (ep.civs[k].traits?.military ?? 1)));
      s2.soldiers = Math.min(s2.soldiers, Math.max(4, s2.men));
      if (!buildings.some(x => x.civ === k && x.type === 'barracks' && !x.destroyed)) doBuild(k, 'barracks', t);
      void other;
    }
    if (e.army != null) sa.soldiers = e.army;
    if (e.enemyArmy != null) sb.soldiers = e.enemyArmy;
    const naval = !connected(a, b, t);
    let x: number, y: number, travel: number, shipPath: Pt[] | undefined, landX: number | undefined, landY: number | undefined;
    let dir: [number, number];
    if (!naval) {
      const f = e.at ? null : 0.62;
      [x, y] = (e.at ? nearestLand(e.at.x, e.at.y, Bc.island) : nearestLand(A.cx + (Bc.cx - A.cx) * f!, A.cy + (Bc.cy - A.cy) * f!, Bc.island)) as [number, number];
      travel = Math.min(10, Math.max(2.5, Math.hypot(x - A.cx, y - A.cy) / 2.5));
      const L = Math.hypot(Bc.cx - A.cx, Bc.cy - A.cy) || 1; dir = [(Bc.cx - A.cx) / L, (Bc.cy - A.cy) / L];
    } else {
      if (!buildings.some(q => q.civ === a && q.type === 'dock' && !q.destroyed)) doBuild(a, 'dock', t);
      const dock = buildings.find(q => q.civ === a && q.type === 'dock' && !q.destroyed)!;
      const lt = coastTile(Bc.island, A.cx, A.cy, Bc.cx, Bc.cy);
      const lx = lt % W + 0.5, ly = ((lt / W) | 0) + 0.5, cd = coastal(lt) ?? [0, 1];
      const wx = lx + cd[0] * 1.6, wy = ly + cd[1] * 1.6;
      const [dx0, dy0] = dock ? [dock.x + 0.5 + (dock.dir?.[0] ?? 0) * 1.2, dock.y + 0.5 + (dock.dir?.[1] ?? 0) * 1.2] : [A.cx, A.cy];
      shipPath = waterNav.path(dx0, dy0, wx, wy);
      let L = 0; for (let i = 1; i < shipPath.length; i++) L += Math.hypot(shipPath[i][0] - shipPath[i - 1][0], shipPath[i][1] - shipPath[i - 1][1]);
      landX = lx; landY = ly;
      x = lx + (Bc.cx - lx) * 0.42; y = ly + (Bc.cy - ly) * 0.42;
      [x, y] = nearestLand(x, y, Bc.island) as [number, number];
      travel = Math.min(9, Math.max(3, L / 5)) + 1 + Math.min(4, Math.max(1, Math.hypot(x - lx, y - ly) / 3));
      const D = Math.hypot(Bc.cx - lx, Bc.cy - ly) || 1; dir = [(Bc.cx - lx) / D, (Bc.cy - ly) / D];
    }
    // prefer open ground near the planned spot (fields, not forest), on the defender's island
    {
      let bx = x, by = y, bs = Infinity;
      for (let dy2 = -4; dy2 <= 4; dy2++) for (let dx2 = -4; dx2 <= 4; dx2++) {
        const px = Math.floor(x) + dx2, py = Math.floor(y) + dy2, k = py * W + px;
        if (px < 2 || py < 2 || px >= W - 2 || py >= H - 2 || world.island[k] !== Bc.island || blocked[k] || nearMtn[k]) continue;
        let trees = 0; for (let j = -2; j <= 2; j++) for (let i2 = -2; i2 <= 2; i2++) trees += (world.objByTile.get((py + j) * W + px + i2)?.length ?? 0) + (occ[(py + j) * W + px + i2] >= 0 ? 3 : 0);
        for (let j = -4; j <= 4; j++) for (let i2 = -4; i2 <= 4; i2++) { const q = (py + j) * W + px + i2; if (q < 0 || q >= W * H || !isLand(world.biome[q])) trees += 6; }
        const sc = trees + Math.hypot(dx2, dy2) * 0.8; if (sc < bs) { bs = sc; bx = px + 0.5; by = py + 0.5; }
      }
      x = bx; y = by;
    }
    if (e.travel != null) travel = e.travel;
    const dur = e.duration ?? 12;
    const tArrive = t + 1.5 + travel, tFight0 = tArrive + 0.6, tFight1 = tFight0 + dur;
    // armies trample the battlefield (trees fall as they arrive)
    for (let j = -3; j <= 3; j++) for (let i2 = -3; i2 <= 3; i2++) if (i2 * i2 + j * j <= 10) clearTile((Math.floor(y) + j) * W + Math.floor(x) + i2, tArrive - 1 + Math.hypot(i2, j) * 0.1);
    const walled = walls.some(w => w.civ === b && w.t1 <= t && !w.destroyed);
    const home = Math.hypot(x - Bc.cx, y - Bc.cy) < townRadius(b, t) + 3;
    const bk = e.botF ?? [0, 0]; // robots hit 50% harder than people
    const pA = ERA_POWER[sa.era] * sa.mult.military * (1 + 0.5 * bk[0]) * (ep.civs[a].traits?.military ?? 1), pB = ERA_POWER[sb.era] * sb.mult.military * (ep.civs[b].traits?.military ?? 1) * (1.15 + (walled ? 0.4 : 0)) * (home ? sb.mult.defense : 1) * (1 + 0.5 * bk[1]);
    if (e.noDraft) { /* campaign: armies are managed by the caller */ }
    const forced = e.winner ? (e.winner === A.id ? 'a' : 'b') as 'a' | 'b' : null;
    const fc = fightCurves(sa.soldiers, sb.soldiers, pA, pB, dur, forced, !!e.noDraft);
    let via: [number, number][] | undefined;
    if (!naval && civs[a].island !== Bc.island) {
      const br = buildings.find(q => q.type === 'bridge' && q.t1 <= t);
      if (br) { const d1 = Math.hypot(br.x - A.cx, br.y - A.cy), d2 = Math.hypot(br.x2! - A.cx, br.y2! - A.cy); via = d1 < d2 ? [[br.x, br.y], [br.x2!, br.y2!]] : [[br.x2!, br.y2!], [br.x, br.y]]; }
    }
    const bt: Battle = { via, id: battles.length, a, b, t0: t, tArrive, tFight0, tFight1, tEnd: tFight1 + 6, x, y, dir, naval, shipPath, landX, landY,
      eraA: sa.era, eraB: sb.era, n0A: sa.soldiers, n0B: sb.soldiers, curveA: fc.A, curveB: fc.B, winner: fc.winner === 'a' ? a : b,
      conquer: !!e.conquer, homeA: [A.cx, A.cy], homeB: [Bc.cx, Bc.cy] };
    (bt as any).pA = pA; (bt as any).pB = pB; (bt as any).home = home; (bt as any).phase = e.phase;
    battles.push(bt);
    if (e.toast !== false) log.push({ t, kind: 'war', civ: a, text: typeof e.toast === 'string' ? e.toast : `${A.name} declared war on ${Bc.name}`, x, y });
    log.push({ t: tFight0, kind: 'battle', civ: a, x, y });
    log.push({ t: tFight1, kind: 'victory', civ: bt.winner, x, y, text: `${civs[bt.winner].name} won the battle` });
    if (!e.noDraft) later.push({ t: tFight1 + 0.5, f: () => {
      const W2 = bt.winner, L2 = W2 === a ? b : a;
      if (W2 === a && bt.conquer) conquer(a, b, tFight1 + 0.8, x, y);
      else if (W2 === a) { destroyNear(b, x + dir[0] * 2, y + dir[1] * 2, 5, tFight1 + 0.5, 5); }
      st[L2].soldiers = Math.round(strengthAt(bt, L2 === a ? 'a' : 'b', tFight1));
    } });
  }

  function conquer(a: number, b: number, t: number, x: number, y: number, toast?: string | false) {
    const list = buildings.filter(q => q.civ === b && q.t0 <= t && (q.destroyed == null || q.destroyed > t))
      .sort((p, q) => Math.hypot(p.x - x, p.y - y) - Math.hypot(q.x - x, q.y - y));
    list.forEach((q, i) => { const tt = t + 0.3 + (i / Math.max(1, list.length)) * 5; (q.owners ??= [{ t: -1e9, civ: q.civ }]).push({ t: tt, civ: a }); q.civ = a; });
    walls.forEach(w => { if (w.civ === b && !w.destroyed) w.destroyed = t; });
    const moved = st[b].pop * 0.7;
    addPeople(st[a], moved); scalePop(st[b], 0); st[b].soldiers = 0;
    if (toast !== false) log.push({ t, kind: 'conquest', civ: a, text: toast || `${civs[a].name} conquered ${civs[b].name}`, x, y });
    log.push({ t, kind: 'coins', civ: a, value: 100 });
  }

  const restyle = (civ: number, era: number, t: number) => {
    const c = civs[civ];
    const list = buildings.filter(b => b.civ === civ && !b.destroyed && b.type !== 'bridge' && b.t0 <= t)
      .sort((a, b) => Math.hypot(a.x - c.cx, a.y - c.cy) - Math.hypot(b.x - c.cx, b.y - c.cy));
    const span = Math.min(14, 2 + list.length * 0.12);
    list.forEach((b, i) => {
      const tt = t + 0.4 + (i / Math.max(1, list.length)) * span + hash01(b.id, era) * 0.4;
      b.styles.push({ t: tt, era: Math.max(era, BUILDINGS[b.type].minEra) });
      if (i % 4 === 0) log.push({ t: tt, kind: 'restyle', civ, x: b.x + b.w / 2, y: b.y + b.h / 2 });
    });
  };

  const setEra = (civ: number, era: number, t: number, toast?: string | false) => {
    const s = st[civ]; era = clamp(Math.round(era), 0, ERAS.length - 1);
    if (era === s.era) return;
    s.era = era; s.science = Math.max(s.science, ERAS[era].science);
    restyle(civ, era, t);
    if (toast !== false) log.push({ t, kind: 'era', civ, value: era, text: toast || `${civs[civ].name} entered the ${ERAS[era].name}` });
  };

  const addRoute = (a: number, b: number, t: number) => {
    const da = buildings.find(x => x.civ === a && x.type === 'dock' && !x.destroyed), db = buildings.find(x => x.civ === b && x.type === 'dock' && !x.destroyed);
    if (!da || !db) return;
    const wa = waterNext(da), wb = waterNext(db);
    const path = waterNav.path(wa[0], wa[1], wb[0], wb[1]);
    routes.push({ a, b, t0: Math.max(t, da.t1, db.t1), path, kind: 'trade', civ: a });
  };
  const waterNext = (d: Building): [number, number] => [d.x + 0.5 + (d.dir?.[0] ?? 0) * 1.2, d.y + 0.5 + (d.dir?.[1] ?? 0) * 1.2];

  const waterNav = new Nav(world, 'water');
  const landNav = new Nav(world, 'land', blocked);

  function applyEvent(e: EventCfg & { _t: number }, t: number) {
    const ci = civIdx(e.civ);
    const targets = ci >= 0 ? [ci] : civs.map(c => c.idx);
    const say = (civ: number, kind: string, text: string, extra: Partial<LogEv> = {}) => {
      if (e.toast === false) return;
      log.push({ t, kind, civ, text: typeof e.toast === 'string' ? e.toast : text, sfx: e.sfx, ...extra });
    };
    for (const c of targets) {
      const s = st[c], name = civs[c].name;
      switch (e.type) {
        case 'era': setEra(c, e.era, t, e.toast); break;
        case 'tech': s.science += e.science ?? 0; say(c, 'tech', `${name} discovered ${e.name}`); break;
        case 'spawn': addPeople(s, e.count, (e as any).sex ?? 'mixed'); say(c, 'spawn', `+${e.count} ${(e as any).sex === 'female' ? 'women' : (e as any).sex === 'male' ? 'men' : 'settlers'} arrive`); break;
        case 'demographics': { const d = e as any; if (d.men != null) s.men = d.men; if (d.women != null) s.women = d.women; if (d.kids != null) s.kids = d.kids; s.pop = s.men + s.women + s.kids; if (d.toast) say(c, 'demographics', d.toast); break; }
        case 'campaign': { const o = civIdx((e as any).with); if (o >= 0) campaign(c, o, t, e as any); break; }
        case 'war': { const o = civIdx((e as any).with); if (o >= 0) planBattle(c, o, t, e); break; }
        case 'peace': { const o = civIdx((e as any).with); say(c, 'peace', `${name} and ${o >= 0 ? civs[o].name : 'its enemies'} signed peace`); break; }
        case 'conquer': { const o = civIdx((e as any).with); if (o >= 0) conquer(c, o, t, civs[o].cx, civs[o].cy, e.toast); break; }
        case 'army': s.soldiers = (e as any).soldiers; if (e.toast) say(c, 'army', e.toast); break;
        case 'fortify': { const r = townRadius(c, t) + 1.3; walls.push({ civ: c, t0: t, t1: t + 3.5, cx: civs[c].cx, cy: civs[c].cy, r }); say(c, 'fortify', `${name} built city walls`); break; }
        case 'plague': { const d = e as any; s.sickUntil = t + (d.duration ?? 15); s.sickSev = d.severity ?? 0.6; say(c, 'plague', `${d.name ?? 'A plague'} spreads in ${name}`); bubbles.push({ civ: c, t0: t, t1: s.sickUntil, icon: 'sick', count: 6 }); break; }
        case 'migrate': {
          const d = e as any, o = civIdx(d.to); if (o < 0) break; const dur = d.duration ?? 12;
          flows.push({ a: c, b: o, t0: t, t1: t + dur, perSec: (d.count ?? 100) / dur });
          for (const k of [c, o]) if (!buildings.some(b => b.civ === k && b.type === 'dock' && !b.destroyed)) doBuild(k, 'dock', t);
          const da = buildings.find(b => b.civ === c && b.type === 'dock')!, db = buildings.find(b => b.civ === o && b.type === 'dock')!;
          const wa = waterNext(da), wb = waterNext(db);
          if (!connected(c, o, t)) routes.push({ a: c, b: o, t0: Math.max(t, da.t1, db.t1), t1: t + dur, path: waterNav.path(wa[0], wa[1], wb[0], wb[1]), kind: 'migrate', civ: c });
          say(c, 'migrate', `${fmtN(d.count ?? 100)} people leave ${name} for ${civs[o].name}`); break;
        }
        case 'meteor': case 'volcano': case 'quake': case 'explosion': {
          const d = e as any, dur = d.duration ?? (e.type === 'volcano' ? 14 : e.type === 'quake' ? 5 : 3);
          let at = d.at ?? { x: civs[c].cx + (hash01(t, 1) - 0.5) * 4, y: civs[c].cy + (hash01(t, 2) - 0.5) * 4 };
          if (e.type === 'volcano' && !d.at) { const m = world.objects.filter(o => o.kind === 'mountain').sort((p, q) => Math.hypot(p.x - civs[c].cx, p.y - civs[c].cy) - Math.hypot(q.x - civs[c].cx, q.y - civs[c].cy))[0]; if (m) at = { x: m.x, y: m.y }; }
          const impact = e.type === 'meteor' ? t + 1.6 : t;
          effects.push({ kind: e.type as any, t, dur, x: at.x, y: at.y, civ: c, size: d.size ?? 1 });
          if (e.type === 'meteor' || e.type === 'explosion') { shakes.push({ t: impact, amp: 1.2 * (d.size ?? 1), dur: 1.2 }); destroyNear(-1, at.x, at.y, 2.5 * (d.size ?? 1), impact, 99); if (e.type === 'meteor') s.pop *= 0.97; }
          if (e.type === 'quake') { shakes.push({ t, amp: 0.8 * (d.size ?? 1), dur }); const vic = buildings.filter(b => b.civ === c && b.type === 'house' && b.t1 <= t && !b.destroyed && hash01(b.id, t) < 0.15 * (d.size ?? 1)); vic.forEach((b, i) => { b.destroyed = t + 0.5 + i * 0.08; b.ruin = true; }); }
          if (e.type === 'volcano') { shakes.push({ t, amp: 0.5, dur: 3 }); later.push({ t: t + dur * 0.4, f: () => { destroyNear(-1, at.x, at.y, 5 * (d.size ?? 1), t + dur * 0.4, 12); } }); }
          const label = { meteor: `A meteor strikes ${name}!`, volcano: `The volcano erupts near ${name}!`, quake: `Earthquake in ${name}!`, explosion: '' }[e.type];
          if (label) say(c, 'disaster', label);
          break;
        }
        case 'night': night.push({ t0: t, t1: t + ((e as any).duration ?? 10) }); break;
        case 'revolt': {
          const d = e as any, o = civIdx(d.as); if (o < 0 || !st[o].dormant) break;
          const share = d.share ?? 0.4, C2 = civs[o];
          const list = buildings.filter(b => b.civ === c && b.type !== 'center' && b.type !== 'bridge' && b.t0 <= t && (b.destroyed == null || b.destroyed > t))
            .sort((p, q) => Math.hypot(p.x - C2.cx, p.y - C2.cy) - Math.hypot(q.x - C2.cx, q.y - C2.cy));
          const take = list.slice(0, Math.max(1, Math.round(list.length * share)));
          take.forEach((b, i) => { (b.owners ??= [{ t: -1e9, civ: b.civ }]).push({ t: t + 0.5 + i / take.length * 3, civ: o }); b.civ = o; });
          const hq = take.find(b => b.type === 'tower' || b.type === 'market' || b.type === 'barracks') ?? take[0];
          C2.center = hq; C2.cx = hq.x + hq.w / 2; C2.cy = hq.y + hq.h / 2; C2.appearsAt = t;
          const so = st[o]; so.dormant = false; so.era = s.era; so.eraShown = s.era; so.science = s.science; so.nextBuild = t + 4; so.food = s.food * share;
          addPeople(so, s.pop * share); scalePop(s, s.pop * (1 - share)); so.gold = s.gold * share; s.gold *= 1 - share;
          so.cand = (world.islandTiles[world.island[Math.floor(C2.cy) * W + Math.floor(C2.cx)]] ?? []).slice().sort((a2, b2) => Math.hypot(a2 % W - C2.cx, ((a2 / W) | 0) - C2.cy) - Math.hypot(b2 % W - C2.cx, ((b2 / W) | 0) - C2.cy));
          C2.island = civs[c].island;
          log.push({ t, kind: 'revolt', civ: o, text: typeof e.toast === 'string' ? e.toast : `Revolution! ${C2.name} breaks away from ${name}`, x: C2.cx, y: C2.cy });
          bubbles.push({ civ: c, t0: t, t1: t + 6, icon: 'angry', count: 8 }); bubbles.push({ civ: o, t0: t + 1, t1: t + 7, icon: 'exclaim', count: 6 });
          break;
        }
        case 'riot': {
          const d = e as any, dur = d.duration ?? 10;
          s.crisisUntil = Math.max(s.crisisUntil, t + dur); s.crisisSev = Math.max(s.crisisSev, 0.35);
          effects.push({ kind: 'riot', t, dur, x: civs[c].cx, y: civs[c].cy, civ: c, size: 1, count: d.count ?? 18 });
          bubbles.push({ civ: c, t0: t, t1: t + dur, icon: 'angry', count: 10 });
          destroyNear(c, civs[c].cx, civs[c].cy, townRadius(c, t), t + dur * 0.3, d.fires ?? 3);
          say(c, 'riot', `Riots break out in ${name}`); break;
        }
        case 'rocket': effects.push({ kind: 'rocket', t, dur: 9, x: civs[c].cx + 2.5, y: civs[c].cy + 1.5, civ: c, size: 1 }); shakes.push({ t: t + 1.2, amp: 0.4, dur: 2.5 }); say(c, 'rocket', `${name} launched a rocket into space!`); break;
        case 'ufo': {
          const d = e as any, dur = d.duration ?? 10, n = d.abduct ?? Math.round(s.pop * 0.05);
          effects.push({ kind: 'ufo', t, dur, x: civs[c].cx + 1, y: civs[c].cy + 1, civ: c, size: d.size ?? 1, count: n });
          flows.push({ a: c, b: -1, t0: t + 2, t1: t + dur - 1, perSec: n / Math.max(1, dur - 3) });
          bubbles.push({ civ: c, t0: t + 0.5, t1: t + dur, icon: 'exclaim', count: 10 });
          say(c, 'ufo', `UFO sighted over ${name}!`); break;
        }
        case 'fireworks': effects.push({ kind: 'fireworks', t, dur: (e as any).duration ?? 8, x: civs[c].cx, y: civs[c].cy, civ: c, size: 1 }); bubbles.push({ civ: c, t0: t, t1: t + ((e as any).duration ?? 8), icon: 'happy', count: 8 }); break;
        case 'winter': case 'drought': {
          const d = e as any; seasons.push({ t0: t, t1: t + (d.duration ?? 15), kind: e.type, civ: ci });
          if (e.type === 'winter') weather.push({ t0: t, t1: t + (d.duration ?? 15), kind: 'snow' });
          if (ci < 0 || c === targets[0]) say(c, e.type, e.type === 'winter' ? 'A harsh winter begins' : `Drought in ${name}: the crops fail`);
          if (ci < 0 && e.type === 'winter') { /* global winter: one toast only */ }
          break;
        }
        case 'discover': {
          const d = e as any, res = d.resource ?? 'gold';
          const b = doBuild(c, 'mine', t, d.at); if (b) { effects.push({ kind: 'sparkle', t: b.t1, dur: 6, x: b.x + 0.5, y: b.y + 0.5, civ: c, size: 1 }); (b as any).resource = res; }
          s.gold += d.amount ?? Math.max(500, s.gold * 0.6); s.boomUntil = Math.max(s.boomUntil, t + 8); s.boomK = 2;
          log.push({ t: t + 0.5, kind: 'coins', civ: c, value: 200 });
          say(c, 'discover', `${name} struck ${res === 'oil' ? 'oil' : res === 'diamonds' ? 'diamonds' : 'gold'}!`); break;
        }
        case 'bubble': { const d = e as any; bubbles.push({ civ: c, t0: t, t1: t + (d.duration ?? 4), icon: d.icon ?? 'heart', count: d.count ?? 6 }); break; }
        case 'population': s.steer = { from: s.pop, to: e.target, t0: t, t1: t + (e.over ?? 10) }; break;
        case 'build': for (let n = 0; n < (e.count ?? 1); n++) doBuild(c, e.building as BuildingType, t + n * 0.25, e.at); if (e.toast) say(c, 'build', e.toast); break;
        case 'resources': s.food += e.food ?? 0; s.wood += e.wood ?? 0; s.stone += e.stone ?? 0; s.gold += e.gold ?? 0;
          if (e.gold) log.push({ t, kind: 'coins', civ: c, value: e.gold }); if (e.toast) say(c, 'resources', e.toast); break;
        case 'crisis': s.crisisUntil = t + (e.duration ?? 15); s.crisisSev = e.severity ?? 0.6; say(c, 'crisis', `${e.name ?? 'Economic crisis'} hits ${name}`); bubbles.push({ civ: c, t0: t, t1: s.crisisUntil, icon: 'angry', count: 5 }); break;
        case 'boom': s.boomUntil = t + (e.duration ?? 15); s.boomK = e.strength ?? 2; say(c, 'boom', `Golden age in ${name}`); log.push({ t, kind: 'coins', civ: c, value: 100 }); bubbles.push({ civ: c, t0: t, t1: s.boomUntil, icon: 'money', count: 5 }); break;
        case 'trade': {
          const o = civIdx(e.with); if (o < 0) break;
          s.tradeWith.add(o); st[o].tradeWith.add(c);
          for (const k of [c, o]) if (!buildings.some(b => b.civ === k && b.type === 'dock' && !b.destroyed)) doBuild(k, 'dock', t);
          addRoute(c, o, t + buildSec * 1.3);
          say(c, 'trade', `Trade route opened: ${name} & ${civs[o].name}`);
          break;
        }
        case 'bridge': {
          const o = civIdx(e.with); if (o < 0) break;
          const A = world.islandTiles[civs[c].island], Bt = world.islandTiles[civs[o].island];
          let best: number[] = [], bd = Infinity;
          for (const a of A) { if (!coastal(a)) continue; for (const b of Bt) { if (!coastal(b)) continue;
            const d = Math.hypot(a % W - b % W, ((a / W) | 0) - ((b / W) | 0)) + (Math.hypot(a % W - civs[c].cx, ((a / W) | 0) - civs[c].cy) + Math.hypot(b % W - civs[o].cx, ((b / W) | 0) - civs[o].cy)) * 0.15;
            if (d < bd) { bd = d; best = [a, b]; } } }
          if (best.length) {
            const [a, b] = best; const len = Math.hypot(a % W - b % W, ((a / W) | 0) - ((b / W) | 0));
            const br: Building = { id: buildings.length, type: 'bridge', civ: c, x: a % W + 0.5, y: ((a / W) | 0) + 0.5, x2: b % W + 0.5, y2: ((b / W) | 0) + 0.5, w: 1, h: 1, t0: t, t1: t + Math.max(4, len * 0.25), styles: [{ t, era: s.era }], v: 0 };
            buildings.push(br); say(c, 'bridge', `${name} and ${civs[o].name} are now connected`);
            log.push({ t: br.t1, kind: 'built', civ: c, x: (br.x + br.x2!) / 2, y: (br.y + br.y2!) / 2, text: 'bridge' });
          }
          break;
        }
        case 'disaster': {
          const dur = e.duration ?? 8;
          if (e.kind === 'storm' || e.kind === 'flood') { weather.push({ t0: t, t1: t + dur, kind: 'storm' }); say(c, 'disaster', `A great storm strikes ${name}`); }
          if (e.kind === 'fire') {
            const at = e.at ?? { x: civs[c].cx, y: civs[c].cy };
            const vict = buildings.filter(b => b.civ === c && !b.destroyed && b.type !== 'center' && b.type !== 'bridge' && b.t1 <= t)
              .sort((a, b) => Math.hypot(a.x - at.x, a.y - at.y) - Math.hypot(b.x - at.x, b.y - at.y)).slice(0, 6);
            vict.forEach((b, i) => { b.burnFrom = t + i * 0.4; b.destroyed = t + i * 0.4 + 4; });
            s.pop *= 0.92; say(c, 'disaster', `Fire in ${name}!`);
          }
          break;
        }
        case 'weather': weather.push({ t0: t, t1: t + (e.duration ?? 10), kind: e.kind }); break;
        case 'coins': { const dur = (e as any).duration ?? 0; for (let q = 0; q <= dur; q += 0.7) log.push({ t: t + q, kind: 'coins', civ: c, value: e.amount ?? 100, x: q ? civs[c].cx + (hash01(q, c) - 0.5) * townRadius(c, t) * 1.4 : undefined, y: q ? civs[c].cy + (hash01(q, c, 2) - 0.5) * townRadius(c, t) * 1.4 : undefined }); if (dur) bubbles.push({ civ: c, t0: t, t1: t + dur, icon: 'money', count: 8 }); break; }
        case 'set': if (e.stat === 'pop') scalePop(s, e.value); else (s as any)[e.stat] = e.value; if (e.stat === 'era') setEra(c, e.value, t); if (['men', 'women', 'kids'].includes(e.stat)) s.pop = s.men + s.women + s.kids; break;
      }
      if (['trade', 'bridge', 'war', 'peace', 'conquer', 'migrate', 'revolt'].includes(e.type)) break; // pairwise events apply once
      if ((e.type === 'winter' || e.type === 'drought') && ci < 0) break; // global season: once
    }
  }

  /** Total war resolved by the rules: battles chain one after another, the winner of each
   *  battle pushes the front toward the loser's capital, losers draft reinforcements,
   *  shields defend home, and a capital that falls is conquered. Nothing is scripted. */
  function campaign(a0: number, b0: number, t: number, e: { maxPhases?: number; duration?: number }) {
    // planning copies: soldiers (people), warbots, men at home, worker robots
    const P = [a0, b0].map(k => ({ sol: st[k].soldiers, bot: st[k].warbots, men: st[k].men, rob: st[k].robots, conv: !!st[k].mult.warbots }));
    const pi = (k: number) => k === a0 ? 0 : 1;
    const unitsOf = (k: number) => P[pi(k)].sol + P[pi(k)].bot;
    const setUnits = (k: number, n: number) => { const q = P[pi(k)], tot = Math.max(1e-6, unitsOf(k)), r = clamp(n / tot, 0, 1); q.men -= q.sol * (1 - r); q.sol *= r; q.bot *= r; };
    // the stronger army attacks first; the front starts on the barrier line
    const power = (k: number) => (P[pi(k)].sol + P[pi(k)].bot * 1.5) * ERA_POWER[st[k].era] * st[k].mult.military * (ep.civs[k].traits?.military ?? 1);
    let att = power(a0) >= power(b0) ? a0 : b0;
    let front = 0.5; // 0 = capital of a0, 1 = capital of b0
    const A = civs[a0], B = civs[b0];
    let tt = t, phase = 1;
    log.push({ t, kind: 'campaign', civ: att, text: `${civs[att].name} attacks first!`, value: power(a0) / Math.max(1, power(b0)) });
    while (phase <= (e.maxPhases ?? 7)) {
      const def = att === a0 ? b0 : a0;
      // reinforcements: men still at home are drafted, factories turn robots into warbots
      const reinf: [number, number][] = [[0, 0], [0, 0]];
      for (const k of [att, def]) {
        const q = P[pi(k)], rate = phase === 1 ? 0 : 0.2;
        const dm = Math.max(0, q.men - q.sol) * rate, db = q.conv && phase > 1 ? q.rob * 0.15 : 0;
        q.sol += dm; q.bot += db; q.rob -= db; reinf[pi(k)] = [dm, db];
      }
      // where: the front advances toward the defender's capital
      const target = att === a0 ? Math.min(1, front + 0.2) : Math.max(0, front - 0.2);
      const atCapital = att === a0 ? target >= 0.95 : target <= 0.05;
      const fx = A.cx + (B.cx - A.cx) * target, fy = A.cy + (B.cy - A.cy) * target + (phase % 2 ? 2 : -2);
      const nA = unitsOf(att), nB = unitsOf(def);
      if (nA < 3 || nB < 3) break;
      const dur = (e.duration ?? 9) + (atCapital ? 3 : 0);
      const savedA = st[att].soldiers, savedB = st[def].soldiers;
      st[att].soldiers = nA; st[def].soldiers = nB;
      planBattle(att, def, tt, { noDraft: true, botF: [P[pi(att)].bot / Math.max(1e-6, nA), P[pi(def)].bot / Math.max(1e-6, nB)], duration: dur, travel: phase === 1 ? 2 : 2.5, at: { x: fx, y: fy }, toast: false, phase, conquer: atCapital });
      st[att].soldiers = savedA; st[def].soldiers = savedB;
      const bt = battles[battles.length - 1];
      const qa = P[pi(att)], qb = P[pi(def)];
      (bt as any).botF = [qa.bot / Math.max(1e-6, nA), qb.bot / Math.max(1e-6, nB)];
      // reinforcements join when the battle starts (applied to the real state then)
      const ra = reinf[pi(att)], rb = reinf[pi(def)];
      later.push({ t: bt.t0, f: () => { for (const [k, r] of [[att, ra], [def, rb]] as const) { const s = st[k]; s.soldiers += r[0]; s.warbots += r[1]; s.robots = Math.max(0, s.robots - r[1]); } } });
      const endA = strengthAt(bt, 'a', bt.tFight1), endB = strengthAt(bt, 'b', bt.tFight1);
      setUnits(att, endA); setUnits(def, endB);
      const won = bt.winner === att;
      log.push({ t: bt.tFight0, kind: 'phase', civ: att, value: phase, text: `Battle ${phase}`, x: fx, y: fy });
      if (won) {
        front = target;
        if (atCapital) {
          const tc = bt.tFight1 + 0.8;
          later.push({ t: tc, f: () => conquer(att, def, tc, civs[def].cx, civs[def].cy, `${civs[att].name} captured the capital of ${civs[def].name}!`) });
          log.push({ t: tc + 1, kind: 'winner', civ: att, text: `${civs[att].name} wins the war`, value: phase });
          return;
        }
        later.push({ t: bt.tFight1 + 0.5, f: () => destroyNear(def, fx + bt.dir[0] * 2, fy + bt.dir[1] * 2, 4, bt.tFight1 + 0.5, 4) });
      } else {
        // a failed attack: the defender counter-attacks from where it stands
        att = def;
      }
      tt = bt.tFight1 + 1.2; phase++;
      if (unitsOf(def) < 3 && st[def].men < 5) {
        const tc = tt;
        later.push({ t: tc, f: () => conquer(att, def, tc, civs[def].cx, civs[def].cy, `${civs[def].name} surrenders!`) });
        log.push({ t: tc + 1, kind: 'winner', civ: att, text: `${civs[att].name} wins the war`, value: phase });
        return;
      }
    }
    const w = power(a0) >= power(b0) ? a0 : b0;
    log.push({ t: tt, kind: 'winner', civ: w, text: `${civs[w].name} wins the war`, value: phase });
  }

  /** Seeded random events with real consequences (simulation mode). */
  function randomEvent(ci: number, t: number) {
    const s = st[ci], c = civs[ci], tr = ep.civs[ci].traits ?? {};
    const pool: [string, number][] = [
      ['plague', s.pop > 20 ? 1.2 : 0.2], ['fire', s.era >= 1 ? 1 : 0.3], ['meteor', 0.35], ['quake', 0.5], ['famine', 1],
      ['babyboom', s.women >= 1 ? 1.1 : 0], ['lab', (tr.science ?? 1) > 5 && s.techs >= 4 ? 1.3 : 0], ['rebellion', s.pop > 150 ? 0.9 : 0],
      ['crisis', s.era >= 1 ? 0.9 : 0], ['material', 1.2], ['golden', 1],
    ];
    const tot = pool.reduce((a, p) => a + p[1], 0); let r = hash01(ep.seed, ci, t, 'pick') * tot, kind = 'golden';
    for (const [k, w] of pool) { if ((r -= w) < 0) { kind = k; break; } }
    const ev = (o: any) => applyEvent({ civ: c.id, _t: t, ...o }, t);
    const name = c.name;
    switch (kind) {
      case 'plague': ev({ type: 'plague', duration: 10, severity: 0.5 + hash01(t, 2) * 0.4, name: ['A mystery fever', 'The Grey Cough', 'A deadly plague'][Math.floor(hash01(t, 3) * 3)] }); break;
      case 'fire': ev({ type: 'disaster', kind: 'fire' }); break;
      case 'meteor': ev({ type: 'meteor', size: 0.9 }); s.special += 25 + hash01(t, 4) * 25; log.push({ t: t + 2.5, kind: 'resources', civ: ci, text: 'The meteor contained rare crystals!' }); break;
      case 'quake': ev({ type: 'quake', duration: 5 }); break;
      case 'famine': ev({ type: 'drought', duration: 12, toast: `Famine! The harvest fails in ${name}` }); break;
      case 'babyboom': s.babyUntil = t + 10; bubbles.push({ civ: ci, t0: t, t1: t + 10, icon: 'baby', count: 8 }); log.push({ t, kind: 'spawn', civ: ci, text: `Baby boom in ${name}!` }); break;
      case 'lab': {
        const b = buildings.filter(q => q.civ === ci && (q.type === 'workshop' || q.type === 'tower') && q.t1 <= t && !q.destroyed)[0];
        const x = b ? b.x + 0.5 : c.cx + 2, y = b ? b.y + 0.5 : c.cy + 1;
        effects.push({ kind: 'explosion', t, dur: 3, x, y, civ: ci, size: 1 }); shakes.push({ t, amp: 0.7, dur: 1 });
        destroyNear(ci, x, y, 1.5, t, 2); scalePop(s, s.pop * 0.96); s.science += techCost(s.techs) * 0.6;
        log.push({ t, kind: 'disaster', civ: ci, text: `Lab explosion in ${name}!`, x, y });
        log.push({ t: t + 3, kind: 'tech', civ: ci, text: 'The accident led to a breakthrough!' });
        break;
      }
      case 'rebellion': ev({ type: 'riot', duration: 9 }); break;
      case 'crisis': ev({ type: 'crisis', duration: 12, severity: 0.5, name: 'An economic crisis' }); break;
      case 'material': {
        const res = hash01(t, 5) < 0.5 ? 'Aetherium' : 'Star Iron';
        ev({ type: 'discover', resource: 'gold', toast: `${name} found ${res}, a strange glowing ore!` }); s.special += 40 + hash01(t, 6) * 40; s.ore += 60; break;
      }
      case 'golden': ev({ type: 'boom', duration: 12, strength: 2 }); break;
    }
  }

  // ---- main loop ----
  for (let i = 0; i < N; i++) {
    const t = i * DT, y0 = year(t), dy = Math.max(0, year(t + DT) - y0);
    while (ei < evs.length && evs[ei]._t <= t + 1e-6) applyEvent(evs[ei++], t);
    later.sort((p, q) => p.t - q.t);
    while (later.length && later[0].t <= t + 1e-6) later.shift()!.f();
    for (const fl of flows) if (t >= fl.t0 && t < fl.t1) { const n = Math.min(fl.perSec * DT, st[fl.a].pop); scalePop(st[fl.a], st[fl.a].pop - n); if (fl.b >= 0) addPeople(st[fl.b], n); }
    // soldiers lost in battle leave the population
    for (const bt of battles) if (t >= bt.tFight0 && t <= bt.tFight1 + DT) for (const [k, side] of [[bt.a, 'a'], [bt.b, 'b']] as const) {
      const now = strengthAt(bt, side, t), prev = strengthAt(bt, side, t - DT); const loss = Math.max(0, prev - now);
      if (loss > 0) {
        const s2 = st[k], bf = (bt as any).botF?.[side === 'a' ? 0 : 1] ?? 0, lb = loss * bf, lm = loss * (1 - bf);
        s2.casualties += lm + lb; s2.deaths += lm; s2.men = Math.max(0, s2.men - lm); s2.soldiers = Math.max(0, s2.soldiers - lm); s2.warbots = Math.max(0, s2.warbots - lb); s2.pop = s2.men + s2.women + s2.kids;
      }
    }

    // free tiles of destroyed buildings
    for (const b of buildings) if (b.destroyed != null && b.destroyed <= t && b.destroyed > t - DT - 1e-6 && b.type !== 'bridge') {
      for (let j = 0; j < b.h; j++) for (let q = 0; q < b.w; q++) occ[(b.y + j) * W + b.x + q] = -1;
    }

    civs.forEach((c, ci) => {
      const s = st[ci], cfg = ep.civs[ci], tr = cfg.traits!;
      if (s.dormant) { for (const k of STATS) c.samples[k][i] = 0; return; }
      const era = ERAS[s.era];
      const alive = buildings.filter(b => b.civ === ci && (b.destroyed == null || b.destroyed > t));
      const done = alive.filter(b => b.t1 <= t);
      const styleEra = (b: Building) => b.styles[lastLE(b.styles, t, x => x.t)]?.era ?? 0;
      const houses = alive.filter(b => b.type === 'house');
      const PS = (ep.sim as any).popScale ?? 1;
      const cap = 12 + houses.reduce((a, b) => a + ERAS[Math.max(styleEra(b), 0)].houseCap * PS * (b.t1 <= t ? 1 : 0.0), 0);
      const capPlanned = 12 + houses.length * era.houseCap * PS;
      const farms = done.filter(b => b.type === 'farm').length;
      const crisis = t < s.crisisUntil, boom = t < s.boomUntil;
      let seasonK = 1; for (const se of seasons) if (t >= se.t0 && t < se.t1 && (se.civ < 0 || se.civ === ci)) seasonK *= se.kind === 'winter' ? 0.5 : 0.25;
      const fert = (ep.world.fertility ?? 1) * (tr.farming ?? 1) * seasonK;

      // economy
      const M = s.mult, workers = Math.max(0, s.men + s.women - s.soldiers) + s.robots * 1.5;
      const foodProd = (s.pop * (s.era === 0 ? 1.08 : 0.6) + s.robots * 0.6 + farms * era.farmYield * PS * fert * (crisis ? 0.5 : 1)) * M.food * (s.era === 0 ? seasonK : 1);
      const foodCons = s.pop;
      s.food = Math.min(Math.max(0, s.food + (foodProd - foodCons) * dy * 0.5), 60 + s.pop * 1.5 + farms * 40);
      const ratio = s.pop < 1 ? 1 : foodProd / Math.max(1, foodCons) + (s.food > s.pop ? 0.2 : 0);
      const sick = t < s.sickUntil;
      if (s.steer && t <= s.steer.t1 + DT) {
        const k = easeInOut((t - s.steer.t0) / Math.max(0.01, s.steer.t1 - s.steer.t0));
        scalePop(s, s.steer.from + (s.steer.to - s.steer.from) * k);
        if (t >= s.steer.t1) s.steer = undefined;
      } else if (dy > 0) {
        // demography: births need both women and men; kids grow up in ~15 years; adults die of age/hunger/disease
        const room = clamp(1 - s.pop / Math.max(1, cap), 0, 1);
        const G = (tr.growth ?? 1) * era.growth * M.growth * (crisis ? 0.35 : 1) * (boom ? 1.3 : 1) * (sick ? 0.5 : 1) * (t < s.babyUntil ? 3 : 1);
        const pairs = Math.min(s.women, s.men * 2);
        const births = Math.min(pairs * 0.092 * G * room * clamp(ratio, 0, 1) * dy, pairs * 0.6);
        const hunger = ratio >= 1 ? 1 : 1 + (1 - ratio) * 3;
        const mort = Math.min(0.5, 0.017 / (1 + s.era * 0.3) / M.longevity / ((tr as any).longevity ?? 1) * hunger * (sick ? 1 + 8 * s.sickSev : 1) * (crisis ? 1 + s.crisisSev : 1) * dy);
        const mature = s.kids / 15 * Math.min(dy, 15);
        const dA = (s.men + s.women) * mort, dK = s.kids * mort * 0.5;
        const adults = Math.max(1e-6, s.men + s.women);
        s.men = Math.max(0, s.men + mature * 0.5 - dA * s.men / adults);
        s.women = Math.max(0, s.women + mature * 0.5 - dA * s.women / adults);
        s.kids = Math.max(0, s.kids + births - mature - dK);
        s.births += births; s.deaths += dA + dK;
        s.pop = s.men + s.women + s.kids;
      }
      // abandoned homes when the population collapses (ghost towns)
      s.peak = Math.max(s.peak ?? 0, s.pop);
      if (s.pop < (s.peak ?? 0) * 0.8 && s.pop < cap * 0.55 && !s.steer && t >= s.nextAbandon && t > 0) {
        const h = houses.filter(b => b.t1 <= t && !b.ruin).sort((p, q) => Math.hypot(q.x - c.cx, q.y - c.cy) - Math.hypot(p.x - c.cx, p.y - c.cy))[0];
        if (h) { h.destroyed = t + 1.5; h.ruin = true; log.push({ t, kind: 'abandon', civ: ci, x: h.x, y: h.y }); }
        s.nextAbandon = t + 0.3;
      }
      const mines = done.filter(b => b.type === 'mine').length;
      s.wood += workers * 0.08 * (tr.industry ?? 1) * M.prod * dy * (crisis ? 0.4 : 1);
      s.stone += (mines * 6 + workers * 0.015) * M.prod * dy;
      s.ore += (mines * 3 + workers * 0.006) * M.prod * (tr.industry ?? 1) * dy;
      // robots are built from ore; each human can supervise a few of them
      // keep enough ore for the next technology (research has priority over production)
      const warSoon = bar ? bar.untilYear - year(t) < 25 : false;
      const nextNeed = warSoon ? 0 : (PATHS[(cfg as any).techPath ?? '']?.[s.techs]?.needs?.ore ?? 0), spare = Math.max(0, s.ore - nextNeed);
      if (M.robots) { const n = Math.max(0, Math.min((5 + s.robots * 0.25) * dy, Math.max(20, s.pop * 8) - s.robots, spare / 5)); s.robots += n; s.ore -= n * 5; }
      if (M.warbots) { const n = Math.max(0, Math.min(s.robots * 0.08 * dy, s.robots * 0.4 - s.warbots, Math.max(0, s.ore - nextNeed) / 15)); s.warbots += n; s.ore -= n * 15; }
      if (s.era >= 3) s.special += mines * 0.03 * M.prod * dy;
      const tradeK = 1 + s.tradeWith.size * 0.6 * (tr.trade ?? 1);
      s.gold = Math.max(0, s.gold + s.pop * era.income * tradeK * dy * (crisis ? -0.8 : 1) * (boom ? s.boomK : 1));
      s.science += (Math.pow(s.pop, 0.8) * 0.06 * (tr.science ?? 1) + Math.pow(s.robots, 0.8) * 0.05) * M.science * dy * (1 + s.era * 0.4) * (crisis ? 0.5 : 1) * (sick ? 0.7 : 1);
      // tech tree: unlock the next tech of this civ's path when science and materials allow it
      const path = PATHS[(cfg as any).techPath ?? ''];
      if (path) {
        while (s.techs < path.length && s.science >= techCost(s.techs)) {
          const tech = path[s.techs], nd = tech.needs ?? {};
          if ((nd.ore ?? 0) > s.ore || (nd.special ?? 0) > s.special || (nd.stone ?? 0) > s.stone || (nd.gold ?? 0) > s.gold) {
            if (!(s as any).waiting || (s as any).waiting !== tech.id) { (s as any).waiting = tech.id; log.push({ t, kind: 'blocked', civ: ci, text: tech.name, sub: nd.special ? 'special' : nd.ore ? 'ore' : 'stone' }); }
            break;
          }
          s.ore -= (nd.ore ?? 0) * 0.5; s.special -= (nd.special ?? 0) * 0.5; s.stone -= (nd.stone ?? 0) * 0.5;
          for (const [k, v] of Object.entries(tech.fx)) { if (typeof v === 'number') (M as any)[k] *= v; else if (v) (M as any)[k] = true; }
          s.techs++;
          log.push({ t, kind: 'discovery', civ: ci, text: tech.name, sub: tech.desc, icon: tech.icon, value: s.techs, x: c.cx, y: c.cy });
          const ne = Math.min(eraFromTechs(s.techs), (cfg as any).maxEra ?? 5); if (ne > s.era) setEra(ci, ne, t + 1.2, false);
        }
      } else if (ep.sim!.autoEra && s.era < ERAS.length - 1 && s.science >= ERAS[s.era + 1].science) setEra(ci, s.era + 1, t);
      // armies get ready while the barrier countdown runs out
      if (bar && t < barrierT) {
        const yearsLeft = bar.untilYear - year(t), k = clamp(1 - yearsLeft / 25);
        const want = s.men * 0.4 * k;
        if (want > s.soldiers) s.soldiers += Math.min(want - s.soldiers, s.men * 0.02 * dy + 0.05);
      }
      // founders die of old age (named characters)
      c.founders.forEach((f, j) => { if (f.diesAt <= t && !(f as any).dead) { (f as any).dead = true; log.push({ t, kind: 'founderDeath', civ: ci, text: `${f.name} has died`, value: j }); scalePop(s, Math.max(0, s.pop - 1)); } });
      if (ep.sim!.randomEvents && dy > 0 && t >= s.nextRandom && (!bar || t < barrierT - 2)) {
        const rate = ((ep.sim as any).randomRate ?? 1.2) / 10; // events per civ per year
        if (hash01(ep.seed, ci, i, 'ev') < rate * dy) { randomEvent(ci, t); s.nextRandom = t + 6; }
      }

      // builder: one construction start per interval
      if (t >= s.nextBuild && t >= 0) {
        const cnt = (ty: BuildingType) => alive.filter(b => b.type === ty).length;
        const H = houses.length; let want: BuildingType | null = null;
        const target = (s.steer ? Math.max(s.pop, s.steer.to * 0.5) : s.pop);
        const houseOk = H < era.maxHouses;
        if (houseOk && target * 1.4 > capPlanned) want = 'house';
        else if (s.era >= 1 && (ratio < 1.25 || farms < 1 + H / 6) && cnt('farm') < Math.min(22, 4 + H / 3)) want = 'farm';
        else if (s.era >= 1 && cnt('workshop') < 1 + H / 9) want = 'workshop';
        else if (s.era >= 1 && cnt('market') < Math.floor(H / 12) + (s.era >= 2 ? 1 : 0)) want = 'market';
        else if (s.era >= 1 && cnt('dock') < 1) want = 'dock';
        else if (s.era >= 1 && cnt('mine') < 1 + Math.floor(s.era / 2)) want = 'mine';
        else if (s.era >= 2 && cnt('tower') < s.era - 1) want = 'tower';
        else if (houseOk && target * 1.8 > capPlanned) want = 'house';
        if (want && !(crisis && hash01(i, ci) < 0.7)) {
          const b = doBuild(ci, want, t);
          if (!b && want !== 'house' && houseOk && target * 1.12 > capPlanned) doBuild(ci, 'house', t);
        }
        s.nextBuild = t + (want ? 0.42 : 0.25) / (boom ? 1.8 : 1) * (crisis ? 2.5 : 1);
      }

      // visible era (for UI) eases towards the real era
      s.eraShown += (s.era - s.eraShown) * 0.08;
      const terr = Math.PI * Math.pow(2.5 + Math.sqrt(alive.length + 4) * 1.6, 2);
      const sm = c.samples;
      sm.pop[i] = s.pop; sm.food[i] = s.food; sm.wood[i] = s.wood; sm.stone[i] = s.stone; sm.gold[i] = s.gold;
      sm.science[i] = s.science; sm.era[i] = s.eraShown; sm.territory[i] = Math.min(terr, world.islandTiles[c.island].length); sm.cap[i] = cap;
      sm.mood[i] = crisis ? -1 : boom ? 1 : 0;
      sm.men[i] = s.men; sm.women[i] = s.women; sm.kids[i] = s.kids; sm.soldiers[i] = s.soldiers; sm.casualties[i] = s.casualties;
      sm.sick[i] = sick ? 1 : 0; sm.births[i] = s.births; sm.deaths[i] = s.deaths;
      sm.ore[i] = s.ore; sm.special[i] = s.special; sm.robots[i] = s.robots; sm.warbots[i] = s.warbots; sm.tech[i] = s.techs;
      sm.workers[i] = Math.max(0, s.men + s.women - s.soldiers) + s.robots;
      sm.military[i] = (s.soldiers + s.warbots * 1.5) * ERA_POWER[s.era] * s.mult.military * (tr.military ?? 1);
    });
  }

  // trade routes whose docks were built later than the event
  routes.forEach(r => { r.t0 = Math.max(r.t0, ...buildings.filter(b => b.type === 'dock' && (b.civ === r.a || b.civ === r.b)).map(b => b.t1)); });
  // fishing loops around each civ's first dock
  for (const b of buildings) if (b.type === 'dock' && !routes.some(r => r.kind === 'fish' && r.civ === b.civ)) {
    const [wx, wy] = waterNext(b); const pts: Pt[] = []; const R = 3.2;
    for (let a = 0; a < 8; a++) {
      const ang = a / 8 * Math.PI * 2, px = wx + Math.cos(ang) * R + (b.dir?.[0] ?? 0) * 2.5, py = wy + Math.sin(ang) * R * 0.8 + (b.dir?.[1] ?? 0) * 2.5;
      const k = Math.floor(py) * W + Math.floor(px); if (k >= 0 && k < W * H && isWater(world.biome[k])) pts.push([px, py]);
    }
    if (pts.length >= 3) { pts.push(pts[0]); routes.push({ a: b.civ, b: b.civ, t0: b.t1, path: pts, kind: 'fish', civ: b.civ }); }
  }

  // visible villager slots
  const maxV = ep.sim!.maxVisibleVillagers!;
  const vis = (p: number) => Math.min(maxV, Math.ceil(Math.max(0, p) - 1e-6), Math.round(3 + Math.sqrt(Math.max(0, p)) * 2.2));
  civs.forEach(c => {
    for (let i = 0; i < N; i++) { const v = vis(c.samples.pop[i] + c.samples.robots[i] * 0.5); while (c.villagerBorn.length < v) c.villagerBorn.push(i === 0 ? -100 : i * DT); }
  });

  log.sort((a, b) => a.t - b.t);
  const idx = (t: number) => clamp(t / DT, 0, N - 1);
  return {
    barrier: bar ? { ...bar, t: barrierT } : undefined,
    ep, world, n: N, civs, buildings, roads, treeGone, log, routes, weather, landNav, waterNav, battles, walls, effects, bubbles, night, shakes, seasons,
    year,
    stat(civ, s, t) { const f = idx(t), i = Math.floor(f), k = f - i, a = civs[civ].samples[s]; return i + 1 < N ? a[i] + (a[i + 1] - a[i]) * k : a[i]; },
    visibleVillagers(civ, t) { return vis(this.stat(civ, 'pop', t) + this.stat(civ, 'robots', t) * 0.5); },
  };
}

export const styleAt = (b: Building, t: number) => {
  const i = lastLE(b.styles, t, x => x.t); return i < 0 ? b.styles[0] : b.styles[i];
};
/** Seconds since the latest restyle (for the little rebuild animation). */
export const restyleAge = (b: Building, t: number) => {
  const i = lastLE(b.styles, t, x => x.t); return i <= 0 ? Infinity : t - b.styles[i].t;
};
export const isAlive = (b: Building, t: number) => b.t0 <= t && (b.destroyed == null || b.destroyed > t);
