// Composes one frame: terrain → ground overlays → depth-sorted objects → effects
// → weather → labels → HUD. Pure function of (chronicle, time, format).
import type { Ctx, Cnv } from '../core/platform.js';
import { newCanvas, finalize } from '../core/platform.js';
import type { Chronicle, Building } from '../sim/sim.js';
import { styleAt, restyleAge } from '../sim/sim.js';
import type { TerrainTex } from '../world/terrain.js';
import type { Episode, FormatId } from '../config/schema.js';
import { FORMATS } from '../config/schema.js';
import { P, unP, GROUND, HZ } from '../core/proj.js';
import { Camera, type Cam } from './camera.js';
import { Agents } from './agents.js';
import { Hud, civLabel } from './ui.js';
import * as fx from './fx.js';
import { buildingSprite, natureSprite, personSprite, boatSprite, farmSprite, blit, level, type Sprite } from '../art/sprites.js';
import { clamp, easeOut, smooth, mix } from '../core/math.js';
import { hash01 } from '../core/rng.js';
import { ZMAX } from '../art/buildings.js';

const SWAY = new Set(['oak', 'pine', 'palm', 'snowpine', 'bush', 'grass', 'reed']);
const ROAD_COL = ['#c19a64', '#c19a64', '#aaa196', '#5f646b', '#55595f', '#e3e9ee'];

export class Scene {
  W: number; H: number; cam: Camera; agents: Agents; hud: Hud;
  private roadT: Float32Array; private roadCiv: Int8Array;
  private vignette: Cnv;
  private eraLog; private coinLog;

  constructor(public ch: Chronicle, public tex: TerrainTex, public ep: Episode, public format: FormatId) {
    const F = FORMATS[format]; this.W = F.w; this.H = F.h;
    this.agents = new Agents(ch);
    const keys = format === 'short' && ep.cameraShort?.length ? ep.cameraShort : ep.camera!;
    this.cam = new Camera(ch, keys, this.W, this.H, this.agents.resolve);
    this.hud = new Hud(ch, ep, this.W, this.H, format);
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

  draw(g: Ctx, t: number) {
    if (this.prof) this.prof._last = performance.now();
    const cam = this.cam.at(t);
    const { W, H } = this, z = cam.zoom;
    const ox = W / 2 - cam.x * z, oy = H / 2 - cam.y * z;
    const S = (x: number, y: number, h = 0): [number, number] => { const [a, b] = P(x, y, h); return [a * z + ox, b * z + oy]; };
    const ground = () => g.setTransform(GROUND.a * z, GROUND.b * z, GROUND.c * z, GROUND.d * z, ox, oy);
    const screen = () => g.setTransform(1, 0, 0, 1, 0, 0);
    // visible world rectangle
    const corners = [[0, 0], [W, 0], [0, H], [W, H]].map(([sx, sy]) => unP((sx - ox) / z, (sy - oy) / z));
    const vx0 = Math.min(...corners.map(c => c[0])) - 3, vx1 = Math.max(...corners.map(c => c[0])) + 3;
    const vy0 = Math.min(...corners.map(c => c[1])) - 3, vy1 = Math.max(...corners.map(c => c[1])) + 8;
    const inView = (x: number, y: number) => x > vx0 && x < vx1 && y > vy0 && y < vy1 && (x + y) > vx0 + vy0 && (x + y) < vx1 + vy1;
    const ch = this.ch, world = ch.world;
    (g as any).imageSmoothingQuality = 'low';

    // ---- 1. sea + land ----
    screen(); g.fillStyle = '#184d86'; g.fillRect(0, 0, W, H);
    const iso = this.tex.iso, k = z / iso.ppu;
    const bx = ox - iso.ox * z, by = oy - iso.oy * z;
    g.drawImage(this.isoLevel(z), bx, by, iso.base.width * k, iso.base.height * k);
    this.waves(g, t, cam, ox, oy);
    g.globalAlpha = 0.45 + 0.35 * Math.sin(t * 1.1 + 1.8); g.drawImage(iso.surf, bx, by, iso.base.width * k, iso.base.height * k); g.globalAlpha = 1;
    this.mark('terrain');
    // ---- 2. ground overlays ----
    if (this.hud.vis('territory', t) > 0) this.territory(g, t, z, ox, oy);
    this.mark('territory');
    ground(); this.roads(g, t, vx0, vx1, vy0, vy1);
    const alive = ch.buildings.filter(b => b.t0 <= t && (b.destroyed == null || b.destroyed + 1.5 > t));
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
    // ---- 3. depth-sorted objects ----
    screen();
    type Item = { d: number; f: () => void };
    const items: Item[] = [];
    const sway = z > 34;
    world.objects.forEach((o, i) => {
      const gone = ch.treeGone[i];
      if (t > gone + 0.6 || !inView(o.x, o.y)) return;
      if (o.kind === 'grass' && z < 30) return;
      if (o.kind === 'flower' && z < 40) return;
      items.push({ d: o.x + o.y, f: () => {
        const [sx, sy] = S(o.x, o.y); const sp = natureSprite(o.kind, o.v); const sc = o.s * z * (o.kind === 'grass' ? 0.6 : 1);
        const fall = t > gone ? clamp((t - gone) / 0.6) : 0;
        if (sway && SWAY.has(o.kind) || fall > 0) {
          const k = fall > 0 ? fall * 1.2 * (o.v > 0.5 ? 1 : -1) : Math.sin(t * 1.6 + o.v * 40) * 0.045 + Math.sin(t * 0.7 + o.x * 0.3) * 0.03;
          g.save(); g.translate(sx, sy); g.transform(1, 0, -k, 1, 0, 0); if (fall) g.globalAlpha = 1 - fall;
          g.drawImage(level(sp, sc), sp.x0 * sc, sp.y0 * sc, (sp.x1 - sp.x0) * sc, (sp.y1 - sp.y0) * sc); g.restore();
        } else blit(g, sp, sx, sy, sc);
      } });
    });
    for (const b of alive) {
      if (b.type === 'farm' || b.type === 'bridge' || !inView(b.x, b.y)) continue;
      items.push({ d: b.x + b.y + (b.w + b.h) / 2, f: () => this.building(g, b, t, z, S) });
    }
    for (const v of this.agents.villagers(t)) {
      if (!inView(v.x, v.y)) continue;
      items.push({ d: v.x + v.y + 0.05, f: () => { const [sx, sy] = S(v.x, v.y); blit(g, personSprite(ch.civs[v.civ].color, v.frame, v.carry, v.era, hash01(v.civ, v.i)), sx, sy, z * 0.82, v.dir < 0, v.alpha); } });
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
    items.sort((a, b) => a.d - b.d);
    for (const it of items) it.f();

    this.mark('objects');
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
    if (storm > 0) { const k = Math.floor(t * 2.5); if (hash01(k, 77) < 0.12) { const a = 1 - (t * 2.5 - k); g.fillStyle = `rgba(235,240,255,${0.5 * a * storm})`; g.fillRect(0, 0, W, H); } }

    this.mark('weather');
    // ---- 6. labels + vignette + HUD ----
    const lv = this.hud.vis('labels', t) * smooth((z - 22) / 14) * smooth((90 - z) / 30);
    if (lv > 0) for (const c of ch.civs) {
      const e = styleAt(c.center, t).era; const [sx, sy] = S(c.cx, c.cy, (ZMAX.center[e] ?? 2) + 0.4);
      civLabel(g, sx, sy, c.name, c.color, ch.stat(c.idx, 'pop', t), Math.min(W, H) / 1080, lv);
    }
    g.drawImage(this.vignette, 0, 0, W, H);
    this.mark('labels+vig');
    this.hud.draw(g, t);
    this.mark('hud');
  }

  private landMips: Cnv[] = [];
  /** Pre-projected terrain at roughly the on-screen resolution. */
  private isoLevel(z: number): Cnv {
    const base = this.tex.iso.ppu;
    const i = Math.max(0, Math.min(3, Math.floor(Math.log2(base / Math.max(1, z)))));
    if (i === 0) return this.tex.iso.base;
    if (!this.landMips[i]) {
      const prev = i === 1 ? this.tex.iso.base : this.isoLevel(base / 2 ** (i - 1));
      const { c, g } = newCanvas(prev.width / 2, prev.height / 2); (g as any).imageSmoothingQuality = 'high'; g.drawImage(prev, 0, 0, c.width, c.height);
      this.landMips[i] = c; finalize(c, img => { this.landMips[i] = img; });
    }
    return this.landMips[i];
  }

  private building(g: Ctx, b: Building, t: number, z: number, S: (x: number, y: number, h?: number) => [number, number]) {
    const c = this.ch.civs[b.civ];
    const st = styleAt(b, t), era = Math.min(5, st.era);
    const sp: Sprite = buildingSprite(b.type, era, c.color, b.v, b.dir);
    const [sx, sy] = S(b.x, b.y);
    const [cx, cy] = S(b.x + b.w / 2, b.y + b.h / 2);
    if (b.destroyed != null && t >= b.destroyed) { fx.smoke(g, cx, cy, z, t, b.id, true, 0.6); return; }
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
        if (b.civ !== c.idx || b.type === 'bridge' || b.t0 > t || (b.destroyed != null && b.destroyed <= t)) continue;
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
    for (let y = offY; y < this.H; y += tile) for (let x = offX; x < this.W; x += tile) g.drawImage(this.tex.waves, x, y, tile, tile);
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
