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

export const DT = 0.1; // simulation step, video seconds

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
}
export interface LogEv { t: number; kind: string; civ: number; text?: string; x?: number; y?: number; value?: number; sfx?: string }
export interface Route { a: number; b: number; t0: number; path: Pt[]; kind: 'trade' | 'fish'; civ: number }
export interface RoadTile { k: number; t: number; civ: number }

export const STATS = ['pop', 'food', 'wood', 'stone', 'gold', 'science', 'era', 'territory', 'mood', 'cap'] as const;
export type Stat = typeof STATS[number];

export interface CivRun {
  idx: number; id: string; name: string; color: string;
  cx: number; cy: number; island: number;
  samples: Record<Stat, Float32Array>;
  /** Time each visible villager slot first appears. */
  villagerBorn: number[];
  center: Building;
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
    const run: CivRun = { idx, id: c.id, name: c.name, color: c.color, cx: cx + 1, cy: cy + 1, island, samples, villagerBorn: [], center: null as any };
    civs.push(run);
    st.push({ pop: c.population!, food: c.food ?? 100, wood: c.wood ?? 50, stone: c.stone ?? 0, gold: c.gold ?? 0, science: ERAS[c.era!].science, era: c.era!,
      crisisUntil: -1, crisisSev: 0, boomUntil: -1, boomK: 1, nextBuild: 0.3, cand, tradeWith: new Set(), eraShown: c.era! });
  });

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
    let x = c.cx - 1, y = c.cy - 1;
    if (!fits(i, 'center', x, y)) { const s = findSite(i, 'center', 0); if (s) [x, y] = s; }
    c.center = addBuilding(i, 'center', x, y, -10);
    c.center.t1 = -10 + 0.01;
    c.cx = x + 1; c.cy = y + 1;
    st[i].cand.sort((a, b) => Math.hypot(a % W - c.cx, ((a / W) | 0) - c.cy) + ihash(a, 7, ep.seed) * 1.6 - Math.hypot(b % W - c.cx, ((b / W) | 0) - c.cy) - ihash(b, 7, ep.seed) * 1.6);
  });
  // initial houses already standing at t=0
  civs.forEach((c, i) => {
    const n = Math.ceil(st[i].pop / ERAS[st[i].era].houseCap);
    for (let h = 0; h < n; h++) { const b = doBuild(i, 'house', -5); if (b) { b.t1 = -5 + 0.01; } }
  });

  // ---- events (resolved to video time) ----
  const evs = (ep.events ?? []).map(e => ({ ...e, _t: e.t ?? timeOfYear(e.year!) })).sort((a, b) => a._t - b._t);
  let ei = 0;
  const civIdx = (id?: string) => (id == null ? -1 : ep.civs.findIndex(c => c.id === id));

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
        case 'spawn': s.pop += e.count; say(c, 'spawn', `+${e.count} settlers arrive`); break;
        case 'population': s.steer = { from: s.pop, to: e.target, t0: t, t1: t + (e.over ?? 10) }; break;
        case 'build': for (let n = 0; n < (e.count ?? 1); n++) doBuild(c, e.building as BuildingType, t + n * 0.25, e.at); if (e.toast) say(c, 'build', e.toast); break;
        case 'resources': s.food += e.food ?? 0; s.wood += e.wood ?? 0; s.stone += e.stone ?? 0; s.gold += e.gold ?? 0;
          if (e.gold) log.push({ t, kind: 'coins', civ: c, value: e.gold }); if (e.toast) say(c, 'resources', e.toast); break;
        case 'crisis': s.crisisUntil = t + (e.duration ?? 15); s.crisisSev = e.severity ?? 0.6; say(c, 'crisis', `${e.name ?? 'Economic crisis'} hits ${name}`); break;
        case 'boom': s.boomUntil = t + (e.duration ?? 15); s.boomK = e.strength ?? 2; say(c, 'boom', `Golden age in ${name}`); log.push({ t, kind: 'coins', civ: c, value: 100 }); break;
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
        case 'coins': log.push({ t, kind: 'coins', civ: c, value: e.amount ?? 100 }); break;
        case 'set': (s as any)[e.stat] = e.value; if (e.stat === 'era') setEra(c, e.value, t); break;
      }
      if (e.type === 'trade' || e.type === 'bridge') break; // pairwise events apply once
    }
  }

  // ---- main loop ----
  for (let i = 0; i < N; i++) {
    const t = i * DT, y0 = year(t), dy = Math.max(0, year(t + DT) - y0);
    while (ei < evs.length && evs[ei]._t <= t + 1e-6) applyEvent(evs[ei++], t);

    // free tiles of destroyed buildings
    for (const b of buildings) if (b.destroyed != null && b.destroyed <= t && b.destroyed > t - DT - 1e-6 && b.type !== 'bridge') {
      for (let j = 0; j < b.h; j++) for (let q = 0; q < b.w; q++) occ[(b.y + j) * W + b.x + q] = -1;
    }

    civs.forEach((c, ci) => {
      const s = st[ci], cfg = ep.civs[ci], tr = cfg.traits!;
      const era = ERAS[s.era];
      const alive = buildings.filter(b => b.civ === ci && (b.destroyed == null || b.destroyed > t));
      const done = alive.filter(b => b.t1 <= t);
      const styleEra = (b: Building) => b.styles[lastLE(b.styles, t, x => x.t)]?.era ?? 0;
      const houses = alive.filter(b => b.type === 'house');
      const cap = 12 + houses.reduce((a, b) => a + ERAS[Math.max(styleEra(b), 0)].houseCap * (b.t1 <= t ? 1 : 0.0), 0);
      const capPlanned = 12 + houses.length * era.houseCap;
      const farms = done.filter(b => b.type === 'farm').length;
      const crisis = t < s.crisisUntil, boom = t < s.boomUntil;
      const fert = (ep.world.fertility ?? 1) * (tr.farming ?? 1);

      // economy
      const foodProd = s.pop * (s.era === 0 ? 1.08 : 0.6) + farms * era.farmYield * fert * (crisis ? 0.5 : 1);
      const foodCons = s.pop;
      s.food = Math.max(0, s.food + (foodProd - foodCons) * dy * 0.5);
      const ratio = foodProd / Math.max(1, foodCons) + (s.food > s.pop ? 0.2 : 0);
      if (s.steer && t <= s.steer.t1 + DT) {
        const k = easeInOut((t - s.steer.t0) / Math.max(0.01, s.steer.t1 - s.steer.t0));
        s.pop = s.steer.from + (s.steer.to - s.steer.from) * k;
        if (t >= s.steer.t1) s.steer = undefined;
      } else {
        const g = 0.022 * (tr.growth ?? 1) * era.growth * (crisis ? -0.6 * s.crisisSev : 1) * (boom ? 1.4 : 1);
        const room = 1 - s.pop / Math.max(1, cap);
        let dp = s.pop * g * dy * (g > 0 ? room : 1) * (ratio >= 1 ? 1 : (ratio - 1) * 2);
        dp = clamp(dp, -s.pop * 0.05, s.pop * 0.5);
        s.pop = Math.max(2, s.pop + dp);
      }
      s.wood += s.pop * 0.08 * (tr.industry ?? 1) * dy * (crisis ? 0.4 : 1);
      s.stone += done.filter(b => b.type === 'mine').length * 6 * dy;
      const tradeK = 1 + s.tradeWith.size * 0.6 * (tr.trade ?? 1);
      s.gold = Math.max(0, s.gold + s.pop * era.income * tradeK * dy * (crisis ? -0.8 : 1) * (boom ? s.boomK : 1));
      s.science += Math.pow(s.pop, 0.8) * 0.06 * (tr.science ?? 1) * dy * (1 + s.era * 0.4) * (crisis ? 0.5 : 1);
      if (ep.sim!.autoEra && s.era < ERAS.length - 1 && s.science >= ERAS[s.era + 1].science) setEra(ci, s.era + 1, t);
      if (ep.sim!.randomEvents && dy > 0) {
        const r = hash01(ep.seed, ci, i);
        if (r < 0.0012 * dy) applyEvent({ type: 'crisis', civ: c.id, _t: t } as any, t);
        else if (r > 1 - 0.001 * dy) applyEvent({ type: 'boom', civ: c.id, _t: t } as any, t);
        else if (Math.abs(r - 0.5) < 0.0004 * dy && s.era >= 1) applyEvent({ type: 'disaster', kind: 'fire', civ: c.id, _t: t } as any, t);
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
  const vis = (p: number) => Math.min(maxV, Math.round(3 + Math.sqrt(Math.max(0, p)) * 2.2));
  civs.forEach(c => {
    for (let i = 0; i < N; i++) { const v = vis(c.samples.pop[i]); while (c.villagerBorn.length < v) c.villagerBorn.push(i === 0 ? -100 : i * DT); }
  });

  log.sort((a, b) => a.t - b.t);
  const idx = (t: number) => clamp(t / DT, 0, N - 1);
  return {
    ep, world, n: N, civs, buildings, roads, treeGone, log, routes, weather, landNav, waterNav,
    year,
    stat(civ, s, t) { const f = idx(t), i = Math.floor(f), k = f - i, a = civs[civ].samples[s]; return i + 1 < N ? a[i] + (a[i + 1] - a[i]) * k : a[i]; },
    visibleVillagers(civ, t) { return vis(this.stat(civ, 'pop', t)); },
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
