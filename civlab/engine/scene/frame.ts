// Composes one frame: terrain → ground overlays → depth-sorted objects → effects
// → weather → labels → HUD. Pure function of (chronicle, time, format).
import type { Ctx, Cnv } from '../core/platform.js';
import { newCanvas, finalize } from '../core/platform.js';
import type { Chronicle, Building } from '../sim/sim.js';
import { styleAt, restyleAge, civAt } from '../sim/sim.js';
import { Army } from './army.js';
import { Traffic } from './traffic.js';
import { carSprite, planeSprite, rocketSprite, ufoSprite } from '../art/sprites.js';
import { K } from '../art/draw3d.js';
import { SQ } from '../core/proj.js';
import { soldierSprite, vehicleSprite, warshipSprite, ruinSprite, bubbleSprite } from '../art/sprites.js';
import { shade } from '../core/math.js';
import type { TerrainTex } from '../world/terrain.js';
import type { Episode, FormatId } from '../config/schema.js';
import { frameSize } from '../config/schema.js';
import { P, unP, GROUND, HZ } from '../core/proj.js';
import { Camera, type Cam } from './camera.js';
import { Agents } from './agents.js';
import { Hud, civLabel } from './ui.js';
import { Versus } from './versus.js';
import { Fauna } from './fauna.js';
import { ageOf } from '../sim/ages.js';
import { animalSprite, monsterSprite } from '../art/sprites.js';
import * as fx from './fx.js';
import { buildingSprite, natureSprite, personSprite, boatSprite, farmSprite, blit, level, type Sprite } from '../art/sprites.js';
import { easeIn, clamp, easeOut, smooth, mix } from '../core/math.js';
import { hash01 } from '../core/rng.js';
import { ZMAX } from '../art/buildings.js';

const SWAY = new Set(['oak', 'pine', 'palm', 'snowpine', 'bush', 'grass', 'reed']);
const ROAD_COL = ['#c19a64', '#c19a64', '#aaa196', '#5f646b', '#55595f', '#e3e9ee'];

export class Scene {
  W: number; H: number; cam: Camera; cam2: Camera | null = null;
  /** Current viewport (split screen draws the world twice). */
  private offX = 0; private vw = 0; agents: Agents; hud: Hud; army: Army; traffic: Traffic;
  private roadT: Float32Array; private roadCiv: Int8Array;
  private vignette: Cnv;
  private eraLog; private coinLog;

  constructor(public ch: Chronicle, public tex: TerrainTex, public ep: Episode, public format: FormatId) {
    const F = frameSize(format, ep.resolution); this.W = F.w; this.H = F.h;
    this.agents = new Agents(ch);
    this.army = new Army(ch);
    this.traffic = new Traffic(ch);
    const keys = format === 'short' && ep.cameraShort?.length ? ep.cameraShort : ep.camera!;
    this.cam = new Camera(ch, keys, this.W, this.H, (tg, t) => tg.startsWith('fleet:') ? this.army.fleet(+tg.split(':')[1] || 0, t) : this.agents.resolve(tg, t));
    this.hud = new Hud(ch, ep, this.W, this.H, format);
    this.fauna = new Fauna(ch, (ep.sim as any)?.animals ?? 1);
    if ((ep as any).hud?.mode === 'versus') this.hud.versus = new Versus(ch, ep, this.W, this.H, (k, t) => this.hud.vis(k, t));
    const k2 = (ep as any).camera2 as any[] | undefined;
    if (k2?.length) this.cam2 = new Camera(ch, k2, this.W / 2, this.H, (tg, t) => this.agents.resolve(tg, t));
    const { W, H } = ch.world;
    this.roadT = new Float32Array(W * H).fill(Infinity); this.roadCiv = new Int8Array(W * H);
    for (const r of ch.roads) if (r.t < this.roadT[r.k]) { this.roadT[r.k] = r.t; this.roadCiv[r.k] = r.civ; }
    const v = newCanvas(this.W / 4, this.H / 4);
    const gr = v.g.createRadialGradient(this.W / 8, this.H / 8, Math.min(this.W, this.H) * 0.12, this.W / 8, this.H / 8, Math.max(this.W, this.H) * 0.16);
    gr.addColorStop(0, 'rgba(0,10,30,0)'); gr.addColorStop(1, 'rgba(0,10,30,0.32)');
    v.g.fillStyle = gr; v.g.fillRect(0, 0, this.W / 4, this.H / 4); this.vignette = v.c; finalize(v.c, img => { this.vignette = img; });
    this.eraLog = ch.log.filter(e => e.kind === 'era');
    this.coinLog = ch.log.filter(e => e.kind === 'coins');
  }

  prof: Record<string, number> | null = null;
  flush: (() => void) | null = null;
  private mark(name: string) { if (!this.prof) return; this.flush?.(); const n = performance.now(); this.prof[name] = (this.prof[name] ?? 0) + n - (this.prof._last ?? n); this.prof._last = n; }

  /** 0..1 split-screen amount at time t (ui: { show: ['split'] }). */
  /** Race id of a civ ('human' when unset). */
  race(ci: number) { return (this.ep.civs[ci] as any)?.race ?? 'human'; }
  /** Race to draw a villager with (zombie plague turns part of a town). */
  villagerRace(ci: number, i: number, t: number) {
    for (const e of this.ch.effects) if (e.kind === 'zombies' && e.civ === ci && t >= e.t && t < e.t + e.dur) {
      const share = e.size * clamp((t - e.t) / (e.dur * 0.4)) * clamp((e.t + e.dur - t) / (e.dur * 0.3));
      if (hash01(ci, i, 77) < share) return 'zombie';
    }
    return this.race(ci);
  }
  /** Magic regions (world.magic + 'biome' events): trees inside become crystals, candy trees... */
  private magicRegions: { kind: string; x: number; y: number; r: number; t: number }[] | null = null;
  private magicKind(o: { x: number; y: number; kind: string }, t: number): any {
    if (o.kind !== 'oak' && o.kind !== 'pine' && o.kind !== 'palm' && o.kind !== 'bush') return null;
    this.magicRegions ??= [...(((this.ch.world as any).magic ?? []) as any[]).map(m => ({ ...m, t: -1e9 })), ...(this.ep.events ?? []).filter((e: any) => e.type === 'biome').map((e: any) => ({ kind: e.kind, x: e.at.x, y: e.at.y, r: e.radius ?? 6, t: e.t ?? 0 }))];
    let k: string | null = null;
    for (const m of this.magicRegions) { const d = Math.hypot(o.x - m.x, o.y - m.y); if (d < m.r && t >= m.t + (d / m.r) * 2.5) k = m.kind; }
    return k == null ? null : ({ crystal: 'crystal', candy: 'candy', corrupted: 'deadtree', mushroom: 'shroom', swamp: 'swamptree' } as any)[k] ?? null;
  }
  /** Founders (and a civ's 'heroScale' people) are drawn larger. */
  heroScale(ci: number, i: number, t: number) {
    const f = this.ch.civs[ci].founders?.[i]; if (f && t < f.diesAt + 1.5) return (this.ep.civs[ci] as any).founderScale ?? 1.7;
    return (this.ep.civs[ci] as any).peopleScale ?? 1;
  }
  private townR(ci: number) { return Math.sqrt(this.ch.buildings.filter(b => b.civ === ci).length) * 0.9; }

  splitK(t: number) { return this.cam2 ? this.hud.vis('split', t) : 0; }

  draw(g: Ctx, t: number) {
    if (this.prof) this.prof._last = performance.now();
    const sk = this.splitK(t);
    if (sk <= 0) { this.offX = 0; this.vw = this.W; this.world(g, t, this.cam.at(t)); }
    else {
      // split screen: the left half slides in over the main view; each half has its own camera
      const half = this.W / 2, edge = this.W - half * easeOut(sk);
      const camL = (this.cam as any).atSize(t, half), camR = this.cam2!.at(t);
      g.save(); g.beginPath(); g.rect(0, 0, edge, this.H); g.clip();
      this.offX = 0; this.vw = half; this.world(g, t, camL, true); g.restore();
      g.save(); g.beginPath(); g.rect(edge, 0, this.W - edge, this.H); g.clip();
      this.offX = edge; this.vw = half; this.world(g, t, camR, true); g.restore();
      this.offX = 0; this.vw = this.W;
      g.setTransform(1, 0, 0, 1, 0, 0);
      const gl = g.createLinearGradient(edge - 10, 0, edge + 10, 0); gl.addColorStop(0, 'rgba(0,0,0,0)'); gl.addColorStop(0.5, 'rgba(255,255,255,0.95)'); gl.addColorStop(1, 'rgba(0,0,0,0)');
      g.fillStyle = gl; g.fillRect(edge - 10, 0, 20, this.H);
    }
    g.setTransform(1, 0, 0, 1, 0, 0);
    this.overlay(g, t);
  }

  private world(g: Ctx, t: number, cam: Cam, split = false) {
    const W = this.vw, H = this.H, z = cam.zoom, OX = this.offX;
    const ox = OX + W / 2 - cam.x * z, oy = H / 2 - cam.y * z;
    const S = (x: number, y: number, h = 0): [number, number] => { const [a, b] = P(x, y, h); return [a * z + ox, b * z + oy]; };
    const ground = () => g.setTransform(GROUND.a * z, GROUND.b * z, GROUND.c * z, GROUND.d * z, ox, oy);
    const screen = () => g.setTransform(1, 0, 0, 1, 0, 0);
    // visible world rectangle
    const corners = [[OX, 0], [OX + W, 0], [OX, H], [OX + W, H]].map(([sx, sy]) => unP((sx - ox) / z, (sy - oy) / z));
    const vx0 = Math.min(...corners.map(c => c[0])) - 3, vx1 = Math.max(...corners.map(c => c[0])) + 3;
    const vy0 = Math.min(...corners.map(c => c[1])) - 3, vy1 = Math.max(...corners.map(c => c[1])) + 8;
    const inView = (x: number, y: number) => x > vx0 && x < vx1 && y > vy0 && y < vy1 && (x + y) > vx0 + vy0 && (x + y) < vx1 + vy1;
    const ch = this.ch, world = ch.world;
    (g as any).imageSmoothingQuality = 'low';

    // ---- 1. sea + land ----
    screen(); g.fillStyle = '#184d86'; g.fillRect(OX, 0, W, H);
    const iso = this.tex.iso, k = z / iso.ppu;
    const bx = ox - iso.ox * z, by = oy - iso.oy * z;
    // terraform: cross-fade between terrain versions
    let si = 0; for (let i = 1; i < this.stages.length; i++) if (t >= this.stages[i].t) si = i;
    const fadeK = si > 0 ? clamp((t - this.stages[si].t) / 2.2) : 1;
    if (fadeK < 1) g.drawImage(this.isoLevel(z, si - 1), bx, by, iso.base.width * k, iso.base.height * k);
    if (fadeK > 0) { g.globalAlpha = easeOut(fadeK); g.drawImage(this.isoLevel(z, si), bx, by, iso.base.width * k, iso.base.height * k); g.globalAlpha = 1; }
    this.waves(g, t, cam, ox, oy);
    g.globalAlpha = 0.45 + 0.35 * Math.sin(t * 1.1 + 1.8); g.drawImage((this.stages[si]?.tex ?? this.tex).iso.surf, bx, by, iso.base.width * k, iso.base.height * k); g.globalAlpha = 1;
    let winter = 0, drought = 0;
    for (const se of ch.seasons) { const q = smooth((t - se.t0) / 2.5) * smooth((se.t1 - t) / 2.5); if (se.kind === 'winter') winter = Math.max(winter, q); else drought = Math.max(drought, q); }
    if (winter > 0) { g.globalAlpha = 0.8 * winter; g.drawImage(iso.snow, bx, by, iso.base.width * k, iso.base.height * k); g.globalAlpha = 1; }
    if (drought > 0) { g.globalAlpha = 0.45 * drought; g.drawImage(iso.dry, bx, by, iso.base.width * k, iso.base.height * k); g.globalAlpha = 1; }
    this.mark('terrain');
    // ---- 2. ground overlays ----
    if (this.hud.vis('territory', t) > 0) this.territory(g, t, z, ox, oy);
    this.mark('territory');
    ground(); this.roads(g, t, vx0, vx1, vy0, vy1);
    const alive = ch.buildings.filter(b => b.t0 <= t && (b.destroyed == null || b.destroyed + 1.5 > t || b.ruin));
    for (const b of alive) {
      if (!inView(b.x, b.y) && b.type !== 'bridge') continue;
      if (b.type === 'farm') {
        const era = styleAt(b, t).era, grow = smooth((t - b.t0) / (b.t1 - b.t0));
        const phase = t < b.t1 ? 0 : ((t - b.t1) * 0.07 + b.v) % 1;
        g.globalAlpha = grow; const sp = farmSprite(era, phase, b.v); g.drawImage(level(sp, z), b.x, b.y, 2, 2); g.globalAlpha = 1;
      } else if (b.type === 'bridge') this.bridge(g, b, t);
      else if (t < b.t1) { g.fillStyle = 'rgba(150,110,70,0.55)'; g.beginPath(); g.roundRect(b.x + 0.05, b.y + 0.05, b.w - 0.1, b.h - 0.1, 0.1); g.fill(); }
    }

    this.mark('roads+farms');
    // craters
    screen();
    // lava floods (ground level)
    for (const e of ch.effects) if (e.kind === 'lava' && t >= e.t) for (const [x, y, tr] of e.tiles!) {
      if (t < tr || !inView(x + 0.5, y + 0.5)) continue;
      const hot = clamp(1 - (t - tr - e.dur * 0.55) / (e.dur * 0.5)) * clamp((t - tr) / 0.4);
      fx.lavaTile(g, [S(x, y), S(x + 1, y), S(x + 1, y + 1), S(x, y + 1)], t - tr < 0.4 ? clamp((t - tr) / 0.4) : hot, t, x * 7 + y);
    }
    for (const e of ch.effects) if (e.kind === 'meteor' && t >= e.t + 1.6) { const [sx, sy] = S(e.x, e.y); fx.crater(g, sx, sy, z, e.size, clamp((t - e.t - 1.6) / 0.3)); }
    // ---- 3. depth-sorted objects ----
    screen();
    type Item = { d: number; f: () => void };
    const items: Item[] = [];
    const sway = z > 34;
    let winterNow = 0; for (const se of ch.seasons) if (se.kind === 'winter') winterNow = Math.max(winterNow, smooth((t - se.t0) / 2.5) * smooth((se.t1 - t) / 2.5));
    world.objects.forEach((o, i) => {
      const gone = ch.treeGone[i];
      if (t > gone + 0.6 || !inView(o.x, o.y)) return;
      if (o.kind === 'grass' && z < 30) return;
      if (o.kind === 'flower' && z < 40) return;
      items.push({ d: o.x + o.y, f: () => {
        const [sx, sy] = S(o.x, o.y); const sp = natureSprite(this.magicKind(o, t) ?? (winterNow > 0.5 && o.kind === 'pine' ? 'snowpine' : o.kind), o.v); const sc = o.s * z * (o.kind === 'grass' ? 0.6 : 1);
        const fall = t > gone ? clamp((t - gone) / 0.6) : 0;
        if (fall > 0) { // tree falls over (rotation about its base) and fades
          g.save(); g.translate(sx, sy); g.rotate(fall * fall * 1.4 * (o.v > 0.5 ? 1 : -1)); g.globalAlpha = 1 - fall;
          g.drawImage(level(sp, sc), sp.x0 * sc, sp.y0 * sc, (sp.x1 - sp.x0) * sc, (sp.y1 - sp.y0) * sc); g.restore();
        } else if (sway && SWAY.has(o.kind)) {
          const k = Math.sin(t * 1.6 + o.v * 40) * 0.045 + Math.sin(t * 0.7 + o.x * 0.3) * 0.03;
          g.save(); g.translate(sx, sy); g.transform(1, 0, -k, 1, 0, 0);
          g.drawImage(level(sp, sc), sp.x0 * sc, sp.y0 * sc, (sp.x1 - sp.x0) * sc, (sp.y1 - sp.y0) * sc); g.restore();
        } else blit(g, sp, sx, sy, sc);
      } });
    });
    for (const b of alive) {
      if (b.type === 'farm' || b.type === 'bridge' || !inView(b.x, b.y)) continue;
      items.push({ d: b.x + b.y + (b.w + b.h) / 2, f: () => this.building(g, b, t, z, S) });
    }
    const vill: { civ: number; x: number; y: number; i: number }[] = [];
    for (const v of this.agents.villagers(t)) {
      if (!inView(v.x, v.y)) continue;
      items.push({ d: v.x + v.y + 0.05, f: () => {
        const [sx, sy] = S(v.x, v.y), hero = this.heroScale(v.civ, v.i, t);
        if (hero > 1) { // named founders: bigger, with a soft glow under their feet so the eye finds them
          g.save(); const gr = g.createRadialGradient(sx, sy, 0, sx, sy, 0.6 * z * hero); gr.addColorStop(0, 'rgba(255,240,170,0.55)'); gr.addColorStop(1, 'rgba(255,240,170,0)'); g.fillStyle = gr; g.beginPath(); g.ellipse(sx, sy, 0.6 * z * hero, 0.3 * z * hero, 0, 0, 7); g.fill(); g.restore();
        }
        blit(g, personSprite(ch.civs[v.civ].color, v.frame, v.carry, v.era, hash01(v.civ, v.i), v.sex, this.villagerRace(v.civ, v.i, t)), sx, sy, z * 1.08 * (v.sex === 'k' ? 0.66 : 1) * hero, v.dir < 0, v.alpha);
      } });
      vill.push(v);
    }
    for (const bt of this.agents.boats(t)) {
      if (!inView(bt.x, bt.y)) continue;
      items.push({ d: bt.x + bt.y, f: () => {
        const [sx, sy0] = S(bt.x, bt.y); const sy = sy0 + Math.sin(t * 2.2 + bt.x) * 0.02 * z;
        if (bt.moving) { g.strokeStyle = 'rgba(255,255,255,0.5)'; g.lineWidth = 0.04 * z; g.beginPath();
          g.moveTo(sx - bt.dir * 0.3 * z, sy + 0.04 * z); g.lineTo(sx - bt.dir * 0.95 * z, sy - 0.05 * z); g.moveTo(sx - bt.dir * 0.3 * z, sy + 0.08 * z); g.lineTo(sx - bt.dir * 0.95 * z, sy + 0.18 * z); g.stroke(); }
        blit(g, boatSprite(Math.min(5, bt.era), ch.civs[bt.civ].color, bt.kind), sx, sy, z * (bt.kind === 'fish' ? 0.6 : 0.85), bt.dir < 0);
      } });
    }
    this.mark('collect');
    // road traffic
    for (const car of this.traffic.cars(t)) { if (!inView(car.x, car.y)) continue; items.push({ d: car.x + car.y, f: () => { const [sx, sy] = S(car.x, car.y, car.era >= 5 ? 0.35 : 0); blit(g, carSprite(car.era, ch.civs[car.civ].color, car.v, car.kind), sx, sy, z * 0.9, car.dir < 0); } }); }
    // armies
    const war = this.army.frame(t);
    for (const tr of war.troops) { if (!inView(tr.x, tr.y)) continue; items.push({ d: tr.x + tr.y + 0.06, f: () => { const [sx, sy] = S(tr.x, tr.y); blit(g, soldierSprite(ch.civs[tr.civ].color, tr.era, tr.frame, tr.role, tr.v, this.race(tr.civ)), sx, sy, z * 1.08, tr.dir < 0, tr.alpha); } }); }
    for (const m of war.machines) { if (!inView(m.x, m.y)) continue; items.push({ d: m.x + m.y, f: () => { const [sx, sy0] = S(m.x, m.y); const sy = m.kind === 'warship' ? sy0 + Math.sin(t * 2 + m.x) * 0.02 * z : sy0;
      if (m.kind === 'warship') { g.strokeStyle = 'rgba(255,255,255,0.45)'; g.lineWidth = 0.05 * z; g.beginPath(); g.moveTo(sx - m.dir * 0.6 * z, sy + 0.05 * z); g.lineTo(sx - m.dir * 1.5 * z, sy - 0.08 * z); g.moveTo(sx - m.dir * 0.6 * z, sy + 0.1 * z); g.lineTo(sx - m.dir * 1.5 * z, sy + 0.25 * z); g.stroke(); }
      blit(g, m.kind === 'warship' ? warshipSprite(Math.min(5, m.era), ch.civs[m.civ].color) : vehicleSprite(Math.min(5, m.era), ch.civs[m.civ].color, m.frame), sx, sy, z * (m.kind === 'warship' ? 0.95 : 0.8), m.dir < 0, m.alpha); } }); }
    // city walls (segments sorted with everything else)
    for (const w of ch.walls) {
      if (t < w.t0 || (w.destroyed != null && t > w.destroyed + 1.2)) continue;
      const era = Math.min(5, Math.round(ch.stat(w.civ, 'era', t)));
      const fade = w.destroyed != null && t > w.destroyed ? 1 - (t - w.destroyed) / 1.2 : 1;
      if (era >= 5) continue; // energy shield drawn later
      const n = Math.max(18, Math.round(2 * Math.PI * w.r / 0.8)), built = clamp((t - w.t0) / (w.t1 - w.t0));
      for (let i = 0; i < n; i++) {
        if (i / n > built) break;
        const a0 = i / n * Math.PI * 2, a1 = (i + 1) / n * Math.PI * 2;
        const x0 = w.cx + Math.cos(a0) * w.r, y0 = w.cy + Math.sin(a0) * w.r, x1 = w.cx + Math.cos(a1) * w.r, y1 = w.cy + Math.sin(a1) * w.r;
        const tile = Math.floor((y0 + y1) / 2) * world.W + Math.floor((x0 + x1) / 2);
        if (world.biome[tile] <= 2) continue; // no wall over water
        if (!inView(x0, y0)) continue;
        items.push({ d: (x0 + x1 + y0 + y1) / 2, f: () => this.wallSeg(g, x0, y0, x1, y1, era, i % 6 === 0, ch.civs[w.civ].color, z, ox, oy, fade) });
      }
    }
    // wildlife
    if (z > 14) for (const a of this.fauna.at(t, inView)) items.push({ d: a.x + a.y + 0.04, f: () => { const [qx, qy] = S(a.x, a.y); blit(g, animalSprite(a.kind, a.frame, a.v), qx, qy, z * 1.05, a.dir < 0, a.alpha * clamp((z - 14) / 6)); } });
    // walking monsters (crab, serpent) are depth-sorted with the world
    for (const e of ch.effects) if (e.kind === 'monster' && e.color !== 'dragon' && t >= e.t && t < e.t + e.dur + 2.5) {
      const u = clamp((t - e.t) / e.dur), P = e.path!, q = u * (P.length - 1), i0 = Math.min(P.length - 2, Math.floor(q)), f = q - i0;
      const mx = P[i0][0] + (P[i0 + 1][0] - P[i0][0]) * f, my = P[i0][1] + (P[i0 + 1][1] - P[i0][1]) * f, dead = e.count === 1 && t > e.t + e.dur;
      const k = clamp((t - e.t) / 1.2) * (dead ? clamp(1 - (t - e.t - e.dur) / 2.5) : t > e.t + e.dur ? clamp(1 - (t - e.t - e.dur) / 1.5) : 1);
      items.push({ d: mx + my + 0.5, f: () => {
        const [qx, qy] = S(mx, my), sz = e.size * z * (e.color === 'crab' ? 3.2 : 2.8), fr = Math.floor(t * 6) % 7;
        if (e.color === 'crab') { g.save(); if (dead) { g.translate(qx, qy); g.rotate(Math.PI * 0.85 * clamp((t - e.t - e.dur) / 0.8)); g.translate(-qx, -qy); } blit(g, monsterSprite('crab', dead ? 4 : fr), qx, qy, sz, (P[P.length - 1][0] - P[0][0]) < 0, k); g.restore(); }
        else { for (let c2 = 1; c2 <= 3; c2++) { const [cx2, cy2] = S(mx - c2 * 0.7, my - c2 * 0.3); blit(g, monsterSprite('serpentcoil', 0), cx2, cy2 + Math.sin(t * 3 + c2) * 0.08 * z, sz * 0.8, false, k); } blit(g, monsterSprite('serpent', Math.floor(t * 4) % 5), qx, qy + Math.sin(t * 2) * 0.1 * z, sz, false, k * (dead ? 1 - clamp((t - e.t - e.dur) / 1.5) : 1)); }
      } });
    }
    // peaks pushed up by terraform 'mountain' events
    for (const e of ch.effects) if (e.kind === 'terraform' && e.color === 'mountain' && t >= e.t + 0.3) {
      const k = easeOut(clamp((t - e.t - 0.3) / 2.4));
      for (let i = 0; i < 7; i++) {
        const a = hash01(e.t, i) * 6.28, d = i === 0 ? 0 : (0.25 + hash01(e.t, i, 2) * 0.45) * e.size, px = e.x + Math.cos(a) * d, py = e.y + Math.sin(a) * d * 0.8;
        if (!inView(px, py)) continue;
        items.push({ d: px + py, f: () => { const [qx, qy] = S(px, py); blit(g, natureSprite('mountain', hash01(e.t, i, 3)), qx, qy + (1 - k) * 1.2 * z, z * (i === 0 ? 1.5 : 1.0 + hash01(i, 4) * 0.3) * (0.3 + 0.7 * k), i % 2 === 0, k); } });
      }
    }
    // energy barrier: translucent wall segments sorted with the world, dissolving when it falls
    const bar = ch.barrier;
    if (bar && t < bar.t + 6) {
      const L = Math.hypot(bar.x1 - bar.x0, bar.y1 - bar.y0), n = Math.ceil(L / 0.5);
      for (let i = 0; i < n; i++) {
        const u0 = i / n, u1 = (i + 1) / n;
        const x0 = bar.x0 + (bar.x1 - bar.x0) * u0, y0 = bar.y0 + (bar.y1 - bar.y0) * u0, x1 = bar.x0 + (bar.x1 - bar.x0) * u1, y1 = bar.y0 + (bar.y1 - bar.y0) * u1;
        if (!inView(x0, y0) && !inView(x1, y1)) continue;
        items.push({ d: (x0 + x1 + y0 + y1) / 2 + 0.01, f: () => this.barrierSeg(g, S, x0, y0, x1, y1, (u0 + u1) / 2, t, bar.t, z) });
      }
    }
    items.sort((a, b) => a.d - b.d);
    for (const it of items) it.f();

    this.mark('objects');
    for (const sh of war.shots) { const [x0, y0] = S(sh.x0, sh.y0), [x1, y1] = S(sh.x1, sh.y1); fx.projectile(g, sh.kind, x0, y0, x1, y1, sh.u, z, ch.civs[sh.civ].color); }
    for (const bl of war.blasts) { const [sx, sy] = S(bl.x, bl.y); fx.explosion(g, sx, sy, z, bl.age, Math.floor(bl.x * 100 + bl.y), bl.size); }
    for (const e of ch.effects) {
      const age = t - e.t; if (age < 0 || age > e.dur + 3) continue; const [sx, sy] = S(e.x, e.y);
      if (e.kind === 'meteor') { if (age < 1.6) fx.meteor(g, sx, sy, z, age / 1.6, W); else { fx.explosion(g, sx, sy, z, age - 1.6, 7, 2.2 * e.size); if (age < e.dur + 2) fx.smoke(g, sx, sy, z * 1.8, t, 99, true, 1); } }
      if (e.kind === 'explosion') fx.explosion(g, sx, sy, z, age, 5, 1.6 * e.size);
      if (e.kind === 'tornado' && age < e.dur + 1) {
        const P = e.path!, u = clamp(age / e.dur) * (P.length - 1), i0 = Math.min(P.length - 2, Math.floor(u)), f = u - i0;
        const [tx2, ty2] = S(P[i0][0] + (P[i0 + 1][0] - P[i0][0]) * f, P[i0][1] + (P[i0 + 1][1] - P[i0][1]) * f);
        fx.tornado(g, tx2, ty2, z, t, clamp(age / 0.8) * clamp((e.dur + 1 - age) / 1), e.size);
      }
      if (e.kind === 'monster' && e.color === 'dragon' && age < e.dur + 3) {
        const P = e.path!, u = clamp(age / e.dur), q = u * (P.length - 1), i0 = Math.min(P.length - 2, Math.floor(q)), f = q - i0;
        const mx = P[i0][0] + (P[i0 + 1][0] - P[i0][0]) * f, my = P[i0][1] + (P[i0 + 1][1] - P[i0][1]) * f, dx = (P[i0 + 1][0] - P[i0][0]) - (P[i0 + 1][1] - P[i0][1]);
        const dead = e.count === 1 && age > e.dur, fall = dead ? clamp((age - e.dur) / 1.4) : 0, gone = !dead && age > e.dur ? clamp((age - e.dur) / 2.5) : 0;
        const alt = 3.2 * (1 - fall * fall) + gone * 6, [gx, gy] = S(mx, my), [ax2, ay2] = S(mx, my, alt);
        g.save(); g.globalAlpha = 0.25 * (1 - gone); g.fillStyle = '#000'; g.beginPath(); g.ellipse(gx, gy, 0.9 * z * e.size, 0.3 * z * e.size, 0, 0, 7); g.fill(); g.restore();
        // fire breath every ~1.8 s
        const br = (age % 1.8) / 1.8; if (!dead && age < e.dur && br > 0.55) { const k2 = Math.sin((br - 0.55) / 0.45 * Math.PI); const hx = ax2 + (dx >= 0 ? 1 : -1) * 0.6 * z * e.size * 1.8;
          for (let j = 0; j < 9; j++) { const v2 = j / 9; g.fillStyle = `rgba(255,${Math.round(220 - v2 * 160)},40,${0.85 * k2 * (1 - v2 * 0.5)})`; g.beginPath(); g.arc(hx + (gx + (dx >= 0 ? 0.6 : -0.6) * z - hx) * v2, ay2 + (gy - ay2) * v2, (0.12 + v2 * 0.5) * z * k2, 0, 7); g.fill(); }
          fx.fire(g, gx + (dx >= 0 ? 0.6 : -0.6) * z, gy, z, t, 13, 1.2 * k2); }
        if (fall >= 1) fx.smoke(g, gx, gy, z * 1.5, t, 41, true, 1);
        g.save(); if (fall > 0) { g.translate(ax2, ay2); g.rotate(fall * 1.2 * (dx >= 0 ? 1 : -1)); g.translate(-ax2, -ay2); }
        blit(g, monsterSprite('dragon', Math.floor(t * 10) % 8), ax2, ay2, z * 4.2 * e.size, dx < 0, clamp(age / 1) * (1 - gone)); g.restore();
      }
      if (e.kind === 'lightning') fx.lightning(g, sx, sy, z, age, Math.floor(e.t * 100), this.offX + W, H);
      if (e.kind === 'nuke') { fx.nuke(g, sx, sy, z, age, e.size, this.offX + W, H); if (age > 3 && age < e.dur + 3) fx.smoke(g, sx, sy, z * 2.5, t, 71, true, 1); }
      if (e.kind === 'blackhole' && age < e.dur + 1) fx.blackhole(g, sx, sy, z, t, clamp(age / 1) * clamp((e.dur + 1 - age) / 1.2), e.size);
      if ((e.kind === 'bless' || e.kind === 'curse') && age < e.dur + 1) fx.aura(g, sx, sy, z, t, clamp(age / 1) * clamp((e.dur + 1 - age) / 1), e.kind === 'bless', 4 + this.townR(e.civ));
      if (e.kind === 'vanish') fx.vanish(g, sx, sy, z, age, 3 + this.townR(e.civ), Math.floor(e.t * 10) + e.civ);
      if (e.kind === 'terraform' && age < 3.5) for (let i = 0; i < 8; i++) { const [dx, dy] = S(e.x + Math.cos(i * 0.8) * e.size * 0.8, e.y + Math.sin(i * 0.8) * e.size * 0.8); fx.dust(g, dx, dy, z, t, i * 17, 2.2 * clamp((3.5 - age) / 1.5)); }
      if (e.kind === 'volcano') { const [px, py] = S(e.x - 0.1, e.y, 2.1); fx.eruption(g, px, py, z, t, age, e.dur, 11); }
      if (e.kind === 'quake' && age < e.dur) for (let i = 0; i < 6; i++) { const c = ch.civs[e.civ]; const [dx, dy] = S(c.cx + (hash01(i, Math.floor(t * 3)) - 0.5) * 8, c.cy + (hash01(i, Math.floor(t * 3), 2) - 0.5) * 8); fx.dust(g, dx, dy, z, t, i * 13, 1.5); }
    }
    for (const w of ch.walls) {
      if (t < w.t0 || (w.destroyed != null && t > w.destroyed + 1.2) || Math.round(ch.stat(w.civ, 'era', t)) < 5) continue;
      const [sx, sy] = S(w.cx, w.cy); const r = w.r * z, k = clamp((t - w.t0) / (w.t1 - w.t0)) * (w.destroyed != null && t > w.destroyed ? 1 - (t - w.destroyed) / 1.2 : 1);
      const gr = g.createRadialGradient(sx, sy - r * 0.3, r * 0.2, sx, sy - r * 0.2, r * 1.05); gr.addColorStop(0, 'rgba(120,235,255,0.03)'); gr.addColorStop(0.85, 'rgba(120,235,255,0.12)'); gr.addColorStop(1, 'rgba(160,245,255,0.4)');
      g.save(); g.globalAlpha = k; g.fillStyle = gr; g.beginPath(); g.ellipse(sx, sy, r * 1.0, r * SQ, 0, 0, Math.PI); g.ellipse(sx, sy, r, r * 0.95, 0, Math.PI, 0); g.fill();
      g.strokeStyle = `rgba(150,240,255,${0.5 + 0.2 * Math.sin(t * 3)})`; g.lineWidth = 0.06 * z; g.stroke(); g.restore();
    }
    // aircraft (above everything, with a ground shadow)
    for (const pl of this.traffic.planes(t)) {
      const [gx, gy] = S(pl.x, pl.y), [ax, ay] = S(pl.x, pl.y, pl.z);
      g.fillStyle = 'rgba(10,20,30,0.18)'; g.beginPath(); g.ellipse(gx + 0.3 * z, gy, 0.6 * z, 0.12 * z, 0, 0, 7); g.fill();
      blit(g, planeSprite(pl.era, ch.civs[pl.civ].color), ax, ay, z * 0.9, pl.dir < 0);
    }
    for (const e of ch.effects) {
      const age = t - e.t; if (age < 0 || age > e.dur + 2) continue;
      const civ = ch.civs[e.civ], [sx, sy] = S(e.x, e.y);
      if (e.kind === 'fireworks') fx.fireworks(g, sx, sy, z, t, e.t, e.dur, Math.floor(e.t * 10));
      if (e.kind === 'sparkle') fx.sparkle(g, sx, sy, z, t, age, e.dur, Math.floor(e.t * 10));
      if (e.kind === 'rocket') {
        const lift = Math.max(0, age - 1.5), hz = 0.6 * lift * lift * 1.6, fade = clamp((e.dur - age) / 1);
        const [rx, ry] = S(e.x, e.y, hz);
        for (let i = 0; i < 14; i++) { const ta = Math.max(0, lift - i * 0.12); const [px, py] = S(e.x, e.y, 0.6 * ta * ta * 1.6); fx.smoke(g, px, py + 0.1 * z, z * 1.4, t + i * 0.1, e.t * 10 + i, false, 0.5); }
        if (age > 1.1) { fx.fire(g, rx, ry + 0.05 * z, z, t, 3, 0.7); }
        g.globalAlpha = fade; blit(g, rocketSprite(civ.color), rx, ry, z * 0.9); g.globalAlpha = 1;
        if (age < 3) { g.strokeStyle = '#7d858d'; g.lineWidth = 0.05 * z; const [bx2, by2] = S(e.x + 0.3, e.y + 0.3), [tx2, ty2] = S(e.x + 0.3, e.y + 0.3, 1.6); g.beginPath(); g.moveTo(bx2, by2); g.lineTo(tx2, ty2); g.stroke(); }
      }
      if (e.kind === 'ufo') {
        const k2 = clamp(age / 1.5) * clamp((e.dur - age) / 1.5), drift = Math.sin(age * 0.7) * 0.8;
        const [ux, uy] = S(e.x + drift, e.y - drift * 0.5, 3.2 + (1 - k2) * 4 + Math.sin(age * 2) * 0.1);
        const [gx, gy] = S(e.x + drift, e.y - drift * 0.5);
        const bk = clamp((age - 1.5) / 0.5) * clamp((e.dur - 1 - age) / 0.5);
        fx.beam(g, ux, uy + 0.1 * z, gx, gy, z, bk, t);
        for (let i = 0; i < 6 && bk > 0; i++) { const u = (age * 0.35 + i / 6) % 1; blit(g, personSprite(civ.color, 4, 'none', Math.round(ch.stat(e.civ, 'era', t)), i / 6), gx + Math.sin(i * 2 + age) * 0.4 * z, gy - (uy > gy ? 0 : (gy - uy) * u), z * 0.9, i % 2 === 0, bk * (1 - u)); }
        g.globalAlpha = Math.min(1, k2 * 1.5); blit(g, ufoSprite(), ux, uy, z * e.size); g.globalAlpha = 1;
        for (let i = 0; i < 8; i++) { const on = Math.floor(t * 6 + i) % 2; g.fillStyle = on ? '#ffe86b' : '#ff6b6b'; const a = i / 8 * Math.PI * 2; g.beginPath(); g.arc(ux + Math.cos(a) * 0.65 * z * e.size, uy - 0.07 * z + Math.sin(a) * 0.13 * z, 0.035 * z, 0, 7); g.fill(); }
      }
      if (e.kind === 'riot' && age < e.dur) {
        const n = e.count ?? 16;
        for (let i = 0; i < n; i++) {
          const a = hash01(e.t, i) * Math.PI * 2, r = 0.6 + hash01(e.t, i, 1) * 2.2, jump = Math.abs(Math.sin(t * 7 + i)) * 0.08;
          const [px, py] = S(e.x + Math.cos(a) * r + 0.6, e.y + Math.sin(a) * r + 1.2);
          blit(g, personSprite(civ.color, 5 + (Math.floor(t * 5 + i) % 2), 'none', Math.round(ch.stat(e.civ, 'era', t)), hash01(i, 3)), px, py - jump * z, z * 1.08, i % 2 === 0);
          if (i % 3 === 0) fx.fire(g, px + 0.12 * z, py - 0.55 * z - jump * z, z, t, i * 7, 0.18);
        }
      }
    }
    // plague haze
    for (const c of ch.civs) { const sk = ch.stat(c.idx, 'sick', t); if (sk > 0.05) { const [sx, sy] = S(c.cx, c.cy); for (let i = 0; i < 5; i++) blit(g, fx.puff('rgba(140,200,80,1)'), sx + Math.sin(t * 0.5 + i * 2) * 3 * z, sy + Math.cos(t * 0.4 + i) * 1.5 * z - 0.5 * z, 2.2 * z, false, 0.16 * sk); } }
    // emotion bubbles above villagers
    for (const bb of ch.bubbles) {
      if (t < bb.t0 || t > bb.t1) continue;
      const mine = vill.filter(v => v.civ === bb.civ); if (!mine.length) continue;
      for (let i = 0; i < bb.count; i++) {
        const per = 2.2, ph = hash01(bb.t0, i) * per, cyc = Math.floor((t - bb.t0 + ph) / per), age = (t - bb.t0 + ph) % per;
        const v = mine[Math.floor(hash01(bb.t0, i, cyc) * mine.length)];
        const pop = Math.min(1, age / 0.18) * Math.min(1, (per - age) / 0.3), [sx, sy] = S(v.x, v.y);
        if (pop <= 0) continue;
        blit(g, bubbleSprite(bb.icon), sx, sy - 0.45 * z - Math.sin(age * 3) * 0.03 * z, z * (0.7 + 0.3 * pop), false, pop);
      }
    }
    // ---- 4. one-shot effects ----
    for (const e of this.coinLog) { const age = t - e.t; if (age >= 0 && age < 2) { const c = ch.civs[e.civ]; const [sx, sy] = S(c.cx, c.cy, 1); fx.coins(g, sx, sy, z, age, e.t * 7 + e.civ, 18); } }
    for (const e of this.eraLog) { const age = t - e.t; if (age >= 0 && age < 2.2) { const c = ch.civs[e.civ]; const [sx, sy] = S(c.cx, c.cy); fx.eraBurst(g, sx, sy, z, age, c.color); } }

    this.mark('fx');
    // ---- 5. sky: clouds, birds, weather ----
    this.clouds(g, t, cam, z);
    fx.birds(g, W, H, t, this.ep.seed);
    this.mark('clouds');
    let rain = 0, snow = 0, storm = 0;
    for (const w of ch.weather) { const k = smooth((t - w.t0) / 1.2) * smooth((w.t1 - t) / 1.2); if (k <= 0) continue; if (w.kind === 'snow') snow = Math.max(snow, k); else rain = Math.max(rain, k); if (w.kind === 'storm') storm = Math.max(storm, k); }
    if (rain + storm > 0) { g.fillStyle = `rgba(20,30,55,${0.28 * Math.max(rain, storm)})`; g.fillRect(0, 0, W, H); }
    fx.precipitation(g, W, H, t, 'rain', rain); fx.precipitation(g, W, H, t, 'snow', snow);
    // world ages: colour wash + particles (cross-fade in/out over 2.5 s)
    for (const a of ch.ages ?? []) {
      const k = smooth((t - a.t0) / 2.5) * smooth((a.t1 - t) / 2.5); if (k <= 0) continue;
      const A = ageOf(a.kind);
      if (A.tint) { g.save(); g.globalAlpha = A.tint[1] * k; g.globalCompositeOperation = 'multiply'; g.fillStyle = A.tint[0]; g.fillRect(OX, 0, W, H); g.globalCompositeOperation = 'source-over'; g.globalAlpha = A.tint[1] * k * 0.35; g.fillRect(OX, 0, W, H); g.restore(); }
      if (a.kind === 'bloodmoon') { const mx = OX + W * 0.82, my = H * 0.16, r = H * 0.07; g.save(); g.globalAlpha = k; const gr = g.createRadialGradient(mx, my, r * 0.6, mx, my, r * 3); gr.addColorStop(0, 'rgba(255,60,50,0.45)'); gr.addColorStop(1, 'rgba(255,0,0,0)'); g.fillStyle = gr; g.fillRect(mx - r * 3, my - r * 3, r * 6, r * 6); g.fillStyle = '#d8392f'; g.beginPath(); g.arc(mx, my, r, 0, 7); g.fill(); g.fillStyle = 'rgba(120,10,10,0.35)'; g.beginPath(); g.arc(mx - r * 0.3, my - r * 0.2, r * 0.25, 0, 7); g.arc(mx + r * 0.35, my + r * 0.3, r * 0.18, 0, 7); g.fill(); g.restore(); }
      if (A.particles === 'ash' || A.particles === 'ember' || A.particles === 'sparkle') {
        g.save(); g.globalAlpha = k;
        for (let i = 0; i < 140; i++) {
          const sp = A.particles === 'ash' ? 40 : A.particles === 'ember' ? -50 : 0, x = OX + ((hash01(i, 11) * W + Math.sin(t * 0.7 + i) * 30 + t * 15) % W + W) % W, y = ((hash01(i, 12) * H + t * sp) % H + H) % H;
          if (A.particles === 'ash') { g.fillStyle = `rgba(${200 - (i % 3) * 40},${195 - (i % 3) * 40},${190 - (i % 3) * 40},0.7)`; g.fillRect(x, y, 3, 3); }
          else if (A.particles === 'ember') { g.fillStyle = `rgba(255,${120 + (i % 4) * 30},40,${0.5 + 0.5 * Math.sin(t * 5 + i)})`; g.beginPath(); g.arc(x, y, 1.8, 0, 7); g.fill(); }
          else { const tw = Math.max(0, Math.sin(t * 3 + i * 1.7)); g.fillStyle = `rgba(255,240,200,${tw})`; g.beginPath(); g.arc(x, y, 1.2 + tw * 2, 0, 7); g.fill(); }
        }
        g.restore();
      }
    }
    for (const e of ch.effects) if (e.kind === 'acid' && t >= e.t && t < e.t + e.dur + 1.5) {
      const k = clamp((t - e.t) / 1.2) * clamp((e.t + e.dur + 1.5 - t) / 1.5);
      g.save(); g.globalAlpha = 0.28 * k; g.globalCompositeOperation = 'multiply'; g.fillStyle = '#b6ff6a'; g.fillRect(OX, 0, W, H); g.globalCompositeOperation = 'source-over'; g.globalAlpha = 0.1 * k; g.fillStyle = '#9cff4a'; g.fillRect(OX, 0, W, H); g.restore();
      g.save(); g.globalAlpha = k; g.strokeStyle = 'rgba(150,255,90,0.55)'; g.lineWidth = 2;
      for (let i = 0; i < 160; i++) { const x = OX + ((hash01(i, 1) * W + t * 120) % W), y = (hash01(i, 2) * H + t * 900) % H; g.beginPath(); g.moveTo(x, y); g.lineTo(x - 6, y + 22); g.stroke(); }
      g.restore();
    }
    if (storm > 0) { const k = Math.floor(t * 2.5); if (hash01(k, 77) < 0.12) { const a = 1 - (t * 2.5 - k); g.fillStyle = `rgba(235,240,255,${0.5 * a * storm})`; g.fillRect(0, 0, W, H); } }

    this.mark('weather');
    // religion / culture map overlay (ui show 'religion' or 'culture')
    for (const kind of ['religion', 'culture'] as const) {
      const vk = this.hud.vis(kind, t); if (vk <= 0 || !ch.beliefs) continue;
      screen(); g.save();
      for (const c of ch.civs) {
        if (c.appearsAt > t || ch.stat(c.idx, 'pop', t) < 1) continue;
        let id = -1; for (const q of ch.beliefs.civ[c.idx][kind]) if (q.t <= t) id = q.id; if (id < 0) continue;
        const B = ch.beliefs.list[id], r = (2.5 + Math.sqrt(ch.stat(c.idx, 'cap', t)) * 0.35) * z, [qx, qy] = S(c.cx, c.cy);
        g.globalAlpha = 0.38 * vk; g.fillStyle = B.color; g.beginPath(); g.ellipse(qx, qy, r * 1.15, r * 0.6, 0, 0, 7); g.fill();
        g.globalAlpha = 0.9 * vk; g.strokeStyle = B.color; g.lineWidth = Math.max(2, 0.08 * z); g.setLineDash([0.3 * z, 0.2 * z]); g.stroke(); g.setLineDash([]);
        const sc = Math.min(W, H) / 1080, label = B.name.toUpperCase(); g.font = `${18 * sc}px FredokaB`; const tw = g.measureText(label).width + 30 * sc;
        g.globalAlpha = vk; g.fillStyle = 'rgba(12,18,34,0.8)'; g.beginPath(); g.roundRect(qx - tw / 2, qy + r * 0.62, tw, 30 * sc, 15 * sc); g.fill();
        g.fillStyle = B.color; g.beginPath(); g.arc(qx - tw / 2 + 15 * sc, qy + r * 0.62 + 15 * sc, 6 * sc, 0, 7); g.fill();
        g.fillStyle = '#fff'; g.textBaseline = 'middle'; g.textAlign = 'left'; g.fillText(label, qx - tw / 2 + 26 * sc, qy + r * 0.62 + 16 * sc);
      }
      g.restore();
    }
    // night: dark blue tint + warm window lights
    let nk = 0; for (const n of ch.night) nk = Math.max(nk, smooth((t - n.t0) / 2) * smooth((n.t1 - t) / 2));
    if (nk > 0) {
      g.fillStyle = `rgba(8,16,48,${0.58 * nk})`; g.fillRect(0, 0, W, H);
      g.save(); g.globalCompositeOperation = 'lighter';
      const glow = fx.puff('rgba(255,190,90,1)');
      for (const b of alive) { if (b.type === 'farm' || b.type === 'bridge' || (b.destroyed != null && t >= b.destroyed) || t < b.t1 || !inView(b.x, b.y)) continue;
        const e = styleAt(b, t).era; if (e < 1) { if (b.type !== 'center') continue; }
        const [sx, sy] = S(b.x + b.w / 2, b.y + b.h / 2, (ZMAX[b.type]?.[Math.min(5, e)] ?? 1) * 0.45);
        blit(g, glow, sx, sy, z * (0.45 + Math.min(0.5, (ZMAX[b.type]?.[Math.min(5, e)] ?? 1) * 0.15)) * (0.9 + 0.1 * Math.sin(t * 3 + b.id)), false, 0.28 * nk); }
      g.restore();
    }
    // ---- 6. labels + vignette + HUD ----
    const lv = this.hud.vis('labels', t) * smooth((z - 22) / 14) * smooth((90 - z) / 30);
    if (lv > 0) for (const c of ch.civs) {
      if (t < c.appearsAt + 2) continue;
      const e = styleAt(c.center, t).era; const [sx, sy] = S(c.cx, c.cy, (ZMAX.center[e] ?? 2) + 0.4);
      const rl = ch.rulers?.[c.idx]?.find(r => t >= r.t0 && t < r.t1);
      civLabel(g, sx, sy, c.name, c.color, ch.stat(c.idx, 'pop', t), Math.min(W, H) / 1080, lv, rl ? `${rl.title} ${rl.name}` : undefined);
    }
    // sky threats are drawn over night / age tints so they stay bright
    for (const e of ch.effects) { if (e.kind !== 'skythreat') continue; const age = t - e.t; if (age < 0) continue;
      if (age < e.dur + 2.5) {
        // anchored to the screen (top right → closer) so it is always in shot
        const u = clamp(age / e.dur), qx = OX + W * (0.24 + 0.14 * u), qy = H * (0.1 + 0.16 * u), r = Math.min(W, H) * (0.04 + 0.07 * u * u) * e.size;
        if (age < e.dur) {
          // danger glow over the screen
          g.save(); g.globalAlpha = 0.25 * u; g.globalCompositeOperation = 'multiply'; g.fillStyle = '#ff5a3a'; g.fillRect(OX, 0, W, H); g.restore();
          // fiery tail + rock
          const tl = g.createLinearGradient(qx, qy, qx - r * 5, qy - r * 4.5); tl.addColorStop(0, 'rgba(255,200,90,0.9)'); tl.addColorStop(1, 'rgba(255,80,20,0)');
          g.fillStyle = tl; g.beginPath(); g.moveTo(qx + r * 0.75, qy - r * 0.6); g.lineTo(qx - r * 5.2, qy - r * 4.8); g.lineTo(qx - r * 0.6, qy + r * 0.75); g.closePath(); g.fill();
          const gl = g.createRadialGradient(qx, qy, r * 0.5, qx, qy, r * 2.2); gl.addColorStop(0, 'rgba(255,150,60,0.6)'); gl.addColorStop(1, 'rgba(255,60,20,0)'); g.fillStyle = gl; g.beginPath(); g.arc(qx, qy, r * 2.2, 0, 7); g.fill();
          g.fillStyle = '#7a4a34'; g.beginPath(); for (let i = 0; i < 11; i++) { const a2 = i / 11 * Math.PI * 2, rr2 = r * (0.85 + 0.15 * hash01(i, 5)); g.lineTo(qx + Math.cos(a2) * rr2, qy + Math.sin(a2) * rr2); } g.closePath(); g.fill();
          g.strokeStyle = 'rgba(255,150,60,0.9)'; g.lineWidth = r * 0.12; g.beginPath(); g.arc(qx, qy, r * 0.95, Math.PI * 0.9, Math.PI * 1.6); g.stroke();
          g.fillStyle = 'rgba(30,20,20,0.35)'; for (const [cx2, cy2, cr] of [[0.3, -0.2, 0.22], [-0.35, -0.3, 0.15], [0.1, 0.35, 0.12]]) { g.beginPath(); g.arc(qx + cx2 * r, qy + cy2 * r, cr * r, 0, 7); g.fill(); }
          // rocket climbing towards it
          const L0 = e.count ?? e.dur - 1.6;
          if (age >= L0) {
            const v = easeIn(clamp((age - L0) / (e.dur - L0))), [bx2, by2] = S(e.x, e.y), rx = bx2 + (qx - bx2) * v, ry = by2 + (qy - by2) * v;
            const RS = Math.max(0.3 * z, r * 0.35); for (let i = 1; i < 18; i++) { const w2 = Math.max(0, v - i * 0.022); const px = bx2 + (qx - bx2) * w2, py = by2 + (qy - by2) * w2; g.fillStyle = `rgba(235,235,240,${0.55 - i * 0.028})`; g.beginPath(); g.arc(px, py, RS * (0.3 + i * 0.05), 0, 7); g.fill(); }
            g.fillStyle = '#ffffff'; g.beginPath(); g.ellipse(rx, ry, RS * 0.35, RS * 0.9, Math.atan2(qx - bx2, -(qy - by2)), 0, 7); g.fill();
            g.fillStyle = '#ffb347'; g.beginPath(); g.arc(rx - (qx - bx2) * 0.03, ry - (qy - by2) * 0.03, RS * 0.45, 0, 7); g.fill();
          }
        } else {
          fx.explosion(g, qx, qy, r / 0.5, age - e.dur, 3, 2.5);
          if (age - e.dur < 0.4) { g.save(); g.globalAlpha = 1 - (age - e.dur) / 0.4; g.fillStyle = '#fff6dc'; g.fillRect(OX, 0, W, H); g.restore(); }
        }
      }
    }
    g.drawImage(this.vignette, OX, 0, W, H);
    void split;
    for (const tx of this.ep.texts!) {
      if (tx.style !== 'marker' || (tx.format && tx.format !== this.format)) continue;
      const age = t - tx.t; if (age < 0 || age > tx.d) continue;
      let wx = tx.x ?? 0, wy = tx.y ?? 0;
      if (tx.target) { const p = tx.target.startsWith('civ:') ? (() => { const c = ch.civs.find(c => c.id === tx.target!.slice(4)); return c ? [c.cx, c.cy] as [number, number] : null; })() : this.agents.resolve(tx.target, t); if (p) [wx, wy] = p; }
      const [sx, sy] = S(wx, wy, tx.target?.startsWith('villager') ? 0.6 : 1.2);
      this.hud.marker(g, sx, sy, tx.text, age, tx.d);
    }
    this.mark('labels+vig');
  }

  private overlay(g: Ctx, t: number) {
    this.hud.draw(g, t);
    this.mark('hud');
  }

  /** One slice of the energy barrier. u = position along the wall (0..1). */
  private barrierSeg(g: Ctx, S: (x: number, y: number, h?: number) => [number, number], x0: number, y0: number, x1: number, y1: number, u: number, t: number, tFall: number, z: number) {
    const HMAX = 5.5;
    // falling: flicker, then the wall collapses from the middle outwards and burns into sparks
    let h = HMAX, a = 1;
    const age = t - tFall;
    if (age > -1.2 && age < 0) a = 0.55 + 0.45 * Math.abs(Math.sin(t * 40 + u * 9)) ;
    if (age >= 0) {
      const delay = Math.abs(u - 0.5) * 2.2, k = clamp((age - delay) / 1.1);
      h = HMAX * (1 - easeOut(k)); a = 1 - k * 0.6;
      if (k >= 1) return;
    }
    const pulse = 0.5 + 0.5 * Math.sin(t * 2.4 - u * 30);
    const [ax, ay] = S(x0, y0), [bx, by] = S(x1, y1), [cx, cy] = S(x1, y1, h), [dx, dy] = S(x0, y0, h);
    g.save(); g.globalAlpha = a;
    const gr = g.createLinearGradient(0, ay, 0, dy);
    gr.addColorStop(0, `rgba(120,240,255,${0.55 + 0.2 * pulse})`); gr.addColorStop(0.35, 'rgba(110,170,255,0.26)'); gr.addColorStop(1, 'rgba(170,120,255,0.02)');
    g.fillStyle = gr; g.beginPath(); g.moveTo(ax, ay); g.lineTo(bx, by); g.lineTo(cx, cy); g.lineTo(dx, dy); g.closePath(); g.fill();
    // scanning hex lines
    g.strokeStyle = 'rgba(190,250,255,0.35)'; g.lineWidth = Math.max(1, 0.03 * z);
    for (let j = 1; j < 5; j++) { const hh = ((j / 5 + t * 0.12 + u * 0.4) % 1) * h; const [p, q] = S(x0, y0, hh), [r2, s2] = S(x1, y1, hh); g.beginPath(); g.moveTo(p, q); g.lineTo(r2, s2); g.stroke(); }
    g.strokeStyle = 'rgba(220,255,255,0.95)'; g.lineWidth = Math.max(1.5, 0.07 * z);
    g.beginPath(); g.moveTo(ax, ay); g.lineTo(bx, by); g.stroke();
    g.globalCompositeOperation = 'lighter'; g.strokeStyle = 'rgba(120,230,255,0.35)'; g.lineWidth = Math.max(3, 0.25 * z); g.beginPath(); g.moveTo(ax, ay); g.lineTo(bx, by); g.stroke();
    if (age >= 0) { // sparks rising from the collapsing edge
      for (let i = 0; i < 3; i++) { const v = hash01(u * 1000 | 0, i), ph = (age * 0.8 + v) % 1; const [px, py] = S(x0 + (x1 - x0) * v, y0 + (y1 - y0) * v, h + ph * 2.5);
        g.fillStyle = `rgba(200,250,255,${(1 - ph) * 0.9})`; g.beginPath(); g.arc(px, py, Math.max(1.2, 0.06 * z), 0, 7); g.fill(); }
    }
    g.restore();
  }

  private landMips: Cnv[] = [];
  /** Pre-projected terrain at roughly the on-screen resolution. */
  fauna: Fauna;
  /** Terrain versions (terraform events); stage 0 = the original map. */
  stages: { t: number; tex: TerrainTex; mips?: Cnv[] }[] = [];
  private isoLevel(z: number, si = 0): Cnv {
    const st = this.stages[si] ?? { t: 0, tex: this.tex }, mips = si === 0 ? this.landMips : (st.mips ??= []);
    const base = st.tex.iso.ppu;
    const i = Math.max(0, Math.min(3, Math.floor(Math.log2(base / Math.max(1, z)))));
    if (i === 0) return st.tex.iso.base;
    if (!mips[i]) {
      const prev = i === 1 ? st.tex.iso.base : this.isoLevel(base / 2 ** (i - 1), si);
      const { c, g } = newCanvas(prev.width / 2, prev.height / 2); (g as any).imageSmoothingQuality = 'high'; g.drawImage(prev, 0, 0, c.width, c.height);
      mips[i] = c; finalize(c, img => { mips[i] = img; });
    }
    return mips[i];
  }

  private building(g: Ctx, b: Building, t: number, z: number, S: (x: number, y: number, h?: number) => [number, number]) {
    const c = this.ch.civs[civAt(b, t)];
    const st = styleAt(b, t), era = Math.min(5, st.era);
    const sp: Sprite = buildingSprite(b.type, era, c.color, b.v, b.dir, this.race(civAt(b, t)));
    const [sx, sy] = S(b.x, b.y);
    const [cx, cy] = S(b.x + b.w / 2, b.y + b.h / 2);
    if (b.destroyed != null && t >= b.destroyed) {
      if (b.ruin) { const [rx, ry] = S(b.x + b.w / 2, b.y + b.h / 2); blit(g, ruinSprite(b.v), rx, ry, z * Math.max(b.w, b.h)); }
      if (t < b.destroyed + 4) fx.smoke(g, cx, cy, z, t, b.id, true, 0.6 * (1 - (t - b.destroyed) / 4));
      return;
    }
    if (t < b.t1) {
      // construction: the building rises from the ground inside a clip
      const p = easeOut((t - b.t0) / (b.t1 - b.t0));
      const top = sy + sp.y0 * z, bottom = sy + sp.y1 * z;
      const ground = cy + (b.w + b.h) * 0.2 * z;
      const reveal = ground - (ground - top) * p;
      g.save(); g.beginPath(); g.rect(sx + sp.x0 * z - 2, reveal, (sp.x1 - sp.x0) * z + 4, bottom - reveal + 2); g.clip();
      blit(g, sp, sx, sy, z, false, 0.55 + 0.45 * p); g.restore();
      // scaffold poles
      g.strokeStyle = 'rgba(120,85,50,0.9)'; g.lineWidth = Math.max(1, 0.035 * z);
      const hgt = (ZMAX[b.type]?.[era] ?? 1) * HZ * z * 0.85;
      for (const [px, py] of [[b.x + 0.05, b.y + b.h - 0.05], [b.x + b.w - 0.05, b.y + b.h - 0.05], [b.x + b.w - 0.05, b.y + 0.05]]) {
        const [ax, ay] = S(px, py); g.beginPath(); g.moveTo(ax, ay); g.lineTo(ax, ay - hgt * Math.min(1, p * 1.3)); g.stroke();
      }
      fx.dust(g, cx, cy, z, t, b.id, Math.max(b.w, b.h));
      return;
    }
    const age = Math.min(t - b.t1, restyleAge(b, t));
    const bounce = age < 0.45 ? 1 + Math.sin(age / 0.45 * Math.PI) * 0.07 : 1;
    const burning = b.burnFrom != null && t >= b.burnFrom;
    if (bounce !== 1) { g.save(); g.translate(cx, cy); g.scale(bounce, 1 / bounce * 1.0 + (bounce - 1) * 0.5); g.translate(-cx, -cy); blit(g, sp, sx, sy, z); g.restore(); }
    else blit(g, sp, sx, sy, z, false, burning ? 1 - 0.5 * clamp((t - b.burnFrom!) / 4) : 1);
    if (age < 0.9) fx.poof(g, cx, cy + 0.2 * z, z, age, b.id, Math.max(b.w, b.h));
    if (burning) { fx.fire(g, cx, cy, z, t, b.id, Math.max(b.w, b.h) * 0.8); return; }
    // chimneys / campfire
    const zz = ZMAX[b.type]?.[era] ?? 1;
    if (b.type === 'house' && era >= 2 && era <= 3 && b.v < 0.4) { const [hx, hy] = S(b.x + 0.72, b.y + 0.32, zz * 0.92); fx.smoke(g, hx, hy, z, t, b.id, false, 0.7); }
    if (b.type === 'workshop' && era === 3) { for (const [px, h] of [[0.25, 1.75], [0.55, 1.55]]) { const [hx, hy] = S(b.x + px, b.y + 0.32, h); fx.smoke(g, hx, hy, z, t, b.id * 3 + px * 10, true, 1.3); } }
    if (b.type === 'workshop' && era === 2) { const [hx, hy] = S(b.x + 0.72, b.y + 0.36, 1.05); fx.smoke(g, hx, hy, z, t, b.id, true, 0.8); }
    if (b.type === 'center' && era === 0) { const [fx0, fy0] = S(b.x + 1.25, b.y + 1.4); fx.fire(g, fx0, fy0, z, t, b.id, 0.5); }
  }

  /** One wall segment between two world points, styled by era (palisade, stone, concrete). */
  private wallSeg(g: Ctx, x0: number, y0: number, x1: number, y1: number, era: number, tower: boolean, civ: string, z: number, ox: number, oy: number, alpha: number) {
    g.save(); g.setTransform(z, 0, 0, z, ox, oy); g.globalAlpha = alpha;
    const k = new K(g); k.lw = 0.02;
    const h = era <= 1 ? 0.42 : era === 2 ? 0.5 : 0.45, col = era <= 1 ? '#8a5f3a' : era === 2 ? '#b3aca0' : '#c9c6bf';
    const nx = -(y1 - y0), ny = x1 - x0, L = Math.hypot(nx, ny) || 1, tx = nx / L * 0.09, ty = ny / L * 0.09;
    const quad = (ax: number, ay: number, bx: number, by: number, za: number, zb: number, c: string) => k.poly([[ax, ay, za], [bx, by, za], [bx, by, zb], [ax, ay, zb]], c);
    // the face turned towards the viewer (+x+y) is drawn last
    const faceOut = (tx + ty) > 0;
    const A = faceOut ? -1 : 1, B = -A;
    quad(x0 + tx * A, y0 + ty * A, x1 + tx * A, y1 + ty * A, 0, h, shade(col, 0.75));
    quad(x0 + tx * B, y0 + ty * B, x1 + tx * B, y1 + ty * B, 0, h, col);
    k.poly([[x0 - tx, y0 - ty, h], [x1 - tx, y1 - ty, h], [x1 + tx, y1 + ty, h], [x0 + tx, y0 + ty, h]], shade(col, 1.15));
    if (era <= 1) { for (let i = 0; i < 3; i++) { const u = (i + 0.5) / 3, px = x0 + (x1 - x0) * u, py = y0 + (y1 - y0) * u; k.poly([[px - 0.06, py, h], [px + 0.06, py, h], [px, py, h + 0.14]], '#7a5232'); } }
    else if (era === 2) { for (let i = 0; i < 2; i++) { const u = 0.25 + i * 0.5, px = x0 + (x1 - x0) * u, py = y0 + (y1 - y0) * u; k.box(px - 0.07, py - 0.07, h, 0.14, 0.14, 0.12, col); } }
    if (tower) { k.cyl(x0, y0, 0, 0.22, h + 0.35, era <= 1 ? '#8a5f3a' : col); k.cone(x0, y0, h + 0.35, 0.27, 0.35, era <= 2 ? civ : '#5d666e'); }
    g.restore();
  }

  private roads(g: Ctx, t: number, vx0: number, vx1: number, vy0: number, vy1: number) {
    const { W, H } = this.ch.world, rt = this.roadT;
    const x0 = Math.max(0, Math.floor(vx0)), x1 = Math.min(W - 1, Math.ceil(vx1)), y0 = Math.max(0, Math.floor(vy0)), y1 = Math.min(H - 1, Math.ceil(vy1));
    for (let pass = 0; pass < 2; pass++) {
      for (const civ of this.ch.civs) {
        const era = Math.min(5, Math.round(this.ch.stat(civ.idx, 'era', t)));
        const col = ROAD_COL[era];
        g.strokeStyle = pass === 0 ? mix(col, '#000000', 0.25) : col; g.lineCap = 'round';
        g.lineWidth = (era >= 3 ? 0.46 : 0.34) + (pass === 0 ? 0.08 : 0);
        g.beginPath();
        for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) {
          const k = y * W + x; if (rt[k] > t || this.roadCiv[k] !== civ.idx) continue;
          let any = false;
          if (x + 1 < W && rt[k + 1] <= t) { g.moveTo(x + 0.5, y + 0.5); g.lineTo(x + 1.5, y + 0.5); any = true; }
          if (y + 1 < H && rt[k + W] <= t) { g.moveTo(x + 0.5, y + 0.5); g.lineTo(x + 0.5, y + 1.5); any = true; }
          if (!any) { g.moveTo(x + 0.45, y + 0.5); g.lineTo(x + 0.55, y + 0.5); }
        }
        g.stroke();
      }
    }
  }

  private bridge(g: Ctx, b: Building, t: number) {
    const p = clamp((t - b.t0) / (b.t1 - b.t0));
    const x2 = b.x + (b.x2! - b.x) * p, y2 = b.y + (b.y2! - b.y) * p;
    const era = Math.min(5, styleAt(b, t).era);
    const L = Math.hypot(b.x2! - b.x, b.y2! - b.y), nx = (b.x2! - b.x) / L, ny = (b.y2! - b.y) / L;
    g.lineCap = 'butt';
    g.strokeStyle = 'rgba(10,40,70,0.35)'; g.lineWidth = 0.9; g.beginPath(); g.moveTo(b.x + 0.25, b.y + 0.25); g.lineTo(x2 + 0.25, y2 + 0.25); g.stroke();
    g.strokeStyle = era >= 3 ? '#8e949b' : '#8a5f3a'; g.lineWidth = 0.86; g.beginPath(); g.moveTo(b.x, b.y); g.lineTo(x2, y2); g.stroke();
    g.strokeStyle = era >= 3 ? '#5f646b' : '#b5875a'; g.lineWidth = 0.62; g.beginPath(); g.moveTo(b.x, b.y); g.lineTo(x2, y2); g.stroke();
    if (era < 3) { g.strokeStyle = 'rgba(90,60,35,0.6)'; g.lineWidth = 0.6; g.setLineDash([0.06, 0.18]); g.beginPath(); g.moveTo(b.x, b.y); g.lineTo(x2, y2); g.stroke(); g.setLineDash([]); }
    else { g.strokeStyle = '#f0e6a0'; g.lineWidth = 0.05; g.setLineDash([0.3, 0.3]); g.beginPath(); g.moveTo(b.x, b.y); g.lineTo(x2, y2); g.stroke(); g.setLineDash([]); }
    void nx; void ny;
  }

  /** Civ borders: light tint + outer outline of the union of circles around buildings (exact arcs, no offscreen). */
  private territory(g: Ctx, t: number, z: number, ox: number, oy: number) {
    const vis = this.hud.vis('territory', t);
    g.setTransform(GROUND.a * z, GROUND.b * z, GROUND.c * z, GROUND.d * z, ox, oy);
    for (const c of this.ch.civs) {
      const cs: [number, number, number][] = [];
      for (const b of this.ch.buildings) {
        if (civAt(b, t) !== c.idx || b.type === 'bridge' || b.t0 > t || (b.destroyed != null && b.destroyed <= t)) continue;
        const r = (2.6 + (b.type === 'center' ? 2 : 0)) * easeOut((t - b.t0) / 1.5); if (r > 0.05) cs.push([b.x + b.w / 2, b.y + b.h / 2, r]);
      }
      if (!cs.length) continue;
      g.globalAlpha = 0.13 * vis; g.fillStyle = c.color; g.beginPath();
      for (const [x, y, r] of cs) { g.moveTo(x + r, y); g.arc(x, y, r, 0, Math.PI * 2); }
      g.fill();
      g.beginPath();
      for (let i = 0; i < cs.length; i++) {
        const [xi, yi, ri] = cs[i]; const cov: [number, number][] = []; let inside = false;
        for (let j = 0; j < cs.length && !inside; j++) {
          if (i === j) continue; const [xj, yj, rj] = cs[j]; const d = Math.hypot(xj - xi, yj - yi);
          if (d >= ri + rj) continue;
          if (d + ri <= rj + 1e-6) { if (d + ri < rj - 1e-6 || j < i) inside = true; continue; }
          if (d + rj <= ri) continue;
          const phi = Math.atan2(yj - yi, xj - xi), al = Math.acos(Math.max(-1, Math.min(1, (ri * ri + d * d - rj * rj) / (2 * ri * d))));
          cov.push([phi - al, phi + al]);
        }
        if (inside) continue;
        // complement of covered intervals on [0, 2π)
        const segs: [number, number][] = [];
        const norm: [number, number][] = [];
        for (const [a0, a1] of cov) { let s0 = ((a0 % (2 * Math.PI)) + 2 * Math.PI) % (2 * Math.PI), s1 = s0 + (a1 - a0); if (s1 > 2 * Math.PI) { norm.push([s0, 2 * Math.PI]); norm.push([0, s1 - 2 * Math.PI]); } else norm.push([s0, s1]); }
        norm.sort((a, b) => a[0] - b[0]);
        let cur = 0;
        for (const [a0, a1] of norm) { if (a0 > cur) segs.push([cur, a0]); cur = Math.max(cur, a1); }
        if (cur < 2 * Math.PI) segs.push([cur, 2 * Math.PI]);
        for (const [a0, a1] of segs) { if (a1 - a0 < 1e-3) continue; g.moveTo(xi + Math.cos(a0) * ri, yi + Math.sin(a0) * ri); g.arc(xi, yi, ri, a0, a1); }
      }
      g.globalAlpha = 0.9 * vis; g.strokeStyle = c.color; g.lineWidth = 0.16; g.lineCap = 'round'; g.stroke();
      g.globalAlpha = 0.5 * vis; g.strokeStyle = '#ffffff'; g.lineWidth = 0.05; g.stroke();
      g.globalAlpha = 1;
    }
    g.setTransform(1, 0, 0, 1, 0, 0);
  }

  private waves(g: Ctx, t: number, cam: Cam, ox: number, oy: number) {
    const z = cam.zoom, tile = 512 * (z / 60);
    const a = smooth((z - 40) / 25); if (a <= 0) return;
    const offX = ((ox + t * 14 * z / 60) % tile + tile) % tile - tile, offY = ((oy + t * 6 * z / 60) % tile + tile) % tile - tile;
    g.globalAlpha = (0.09 + 0.04 * Math.sin(t * 0.8)) * a;
    for (let y = offY; y < this.H; y += tile) for (let x = offX + Math.floor(this.offX / tile) * tile; x < this.offX + this.vw; x += tile) g.drawImage(this.tex.waves, x, y, tile, tile);
    g.globalAlpha = 1;
  }

  private clouds(g: Ctx, t: number, cam: Cam, z: number) {
    const a = smooth((cam.view - 34) / 24);
    if (a <= 0) return;
    const sp = fx.puff('rgba(255,255,255,1)');
    for (let i = 0; i < 5; i++) {
      const span = this.W + 1400;
      const x = ((hash01(i, 11) * span + t * (18 + hash01(i, 12) * 14) - cam.x * z * 0.25) % span + span) % span - 700;
      const y = hash01(i, 13) * this.H + (-cam.y * z * 0.25) % 200;
      const r = (220 + hash01(i, 14) * 180) * Math.min(this.W, this.H) / 1080;
      // shadow then cloud
      g.globalAlpha = 0.10 * a; g.drawImage(fx.puff('rgba(10,20,40,1)').c, x + r * 0.6 - r, y + r * 0.9 - r * 0.5, r * 2, r);
      for (let j = 0; j < 4; j++) blit(g, sp, x + (j - 1.5) * r * 0.38, y + Math.sin(j * 2.1) * r * 0.12, r * (0.42 + (j % 2) * 0.1), false, 0.38 * a);
    }
    g.globalAlpha = 1;
  }
}
