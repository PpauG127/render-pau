// "Versus" HUD for head-to-head experiments (two civilizations): side stat panels,
// year + countdown, discovery cards, decade transitions with a report, live war
// panel (troops + territory), event toasts and a final results screen.
// Enable with  "hud": { "mode": "versus" }  in the episode.
import type { Ctx } from '../core/platform.js';
import { FONT_TITLE, FONT_UI, FONT_UI_M } from '../core/platform.js';
import type { Chronicle, LogEv, Stat } from '../sim/sim.js';
import { civAt } from '../sim/sim.js';
import type { Episode } from '../config/schema.js';
import { clamp, easeOut, easeOutBack, shade, smooth } from '../core/math.js';
import { eraName } from '../sim/catalog.js';
import { strengthAt } from '../sim/war.js';
import { PATHS } from '../sim/techs.js';
import { fmt, panel, rr, text, personIcon, coinIcon, icon, swordsIcon, wrap } from './ui.js';

const CARD_T = 3.3;
const TOASTS = new Set(['disaster', 'plague', 'crisis', 'boom', 'drought', 'riot', 'discover', 'resources', 'spawn', 'founderDeath', 'tech', 'campaign', 'conquest', 'birth']);
const BAD = new Set(['disaster', 'plague', 'crisis', 'drought', 'riot', 'founderDeath', 'conquest']);

export interface VersusCfg { mode: 'versus'; decades?: boolean; decadeStep?: number; sides?: string[][]; sideNames?: string[]; countdownLabel?: string; techTotal?: number }

export class Versus {
  cards: { e: LogEv; t0: number; d: number }[] = [];
  decadeTimes: { t: number; year: number }[] = [];
  private s: number;
  /** Each side = a group of civs (a race can split into several kingdoms); stats are summed. */
  groups: number[][]; names: string[]; colors: string[];
  sideOf(ci: number) { return this.groups.findIndex(g => g.includes(ci)); }
  constructor(private ch: Chronicle, private ep: Episode, private W: number, private H: number, private vis: (k: string, t: number) => number) {
    this.s = Math.min(W, H) / 1080;
    const cfg0 = (ep as any).hud as VersusCfg;
    this.groups = cfg0?.sides ? cfg0.sides.map(ids => ids.map(id => ch.civs.findIndex(c => c.id === id)).filter(i => i >= 0)) : [[0], [1]];
    this.names = cfg0?.sideNames ?? this.groups.map(g => ch.civs[g[0]].name);
    this.colors = this.groups.map(g => ch.civs[g[0]].color);
    // discovery cards per civ, queued so they never overlap
    for (const ci of [0, 1]) {
      let free = -1e9;
      for (const e of ch.log) if (e.kind === 'discovery' && this.sideOf(e.civ) === ci) {
        const t0 = Math.max(e.t, free + 0.15), d = t0 > e.t + 0.1 ? CARD_T - 0.6 : CARD_T;
        this.cards.push({ e, t0, d }); free = t0 + d;
      }
    }
    const cfg = (ep as any).hud as VersusCfg;
    if (cfg?.decades !== false) {
      const keys = ep.time; const st = cfg.decadeStep ?? 10, y0 = Math.ceil(keys[0].year / st) * st + st, y1 = (ep as any).barrier?.untilYear ?? keys[keys.length - 1].year;
      for (let y = y0; y <= y1; y += st) { const t = this.timeOf(y); if (t != null) this.decadeTimes.push({ t, year: y }); }
    }
  }
  private timeOf(y: number) { const k = this.ep.time; for (let i = 0; i + 1 < k.length; i++) if (k[i + 1].year >= y && k[i + 1].year > k[i].year) return k[i].t + (y - k[i].year) / (k[i + 1].year - k[i].year) * (k[i + 1].t - k[i].t); return null; }
  private st(side: number, k: Stat, t: number) {
    const g = this.groups[side] ?? [side], tt = Math.max(0, t);
    if (k === 'era' || k === 'tech' || k === 'mood' || k === 'sick') { let best = g[0], bp = -1; for (const ci of g) { const p = this.ch.stat(ci, 'pop', tt); if (p > bp) { bp = p; best = ci; } } return Math.max(0, this.ch.stat(best, k, tt)); }
    let v = 0; for (const ci of g) v += Math.max(0, this.ch.stat(ci, k, tt)); return v;
  }

  draw(g: Ctx, t: number) {
    g.save();
    const a = this.vis('year', t); if (a > 0) { g.globalAlpha = a; this.year(g, t); }
    for (const ci of [0, 1]) { const k = this.vis('civs', t); if (k > 0) { g.globalAlpha = 1; this.side(g, t, ci, k); } }
    g.globalAlpha = 1;
    this.war(g, t);
    this.decade(g, t);
    this.discoveries(g, t);
    if (this.vis('toasts', t) > 0) this.toasts(g, t);
    const f = this.vis('final', t); if (f > 0) this.final(g, t, f);
    g.restore();
  }

  // ---------- top: year + countdown ----------
  private year(g: Ctx, t: number) {
    const { s, W } = this, yr = Math.floor(this.ch.year(t) + 1e-6);
    const w = 260 * s, h = 84 * s, x = W / 2 - w / 2, y = 26 * s;
    panel(g, x, y, w, h, h / 2, s);
    text(g, 'YEAR', W / 2, y + 20 * s, 18 * s, FONT_UI, 'rgba(255,255,255,0.7)', 'center');
    text(g, String(yr), W / 2, y + 54 * s, 46 * s, FONT_TITLE, '#ffe07a', 'center');
    const bar = this.ch.barrier; if (!bar) return;
    const left = bar.untilYear - this.ch.year(t);
    const after = t - bar.t;
    if (after > 3) return;
    const label = left > 0.02 ? `BARRIER FALLS IN ${Math.ceil(left - 1e-6)} YEAR${Math.ceil(left - 1e-6) === 1 ? '' : 'S'}` : 'THE BARRIER IS DOWN';
    const urgent = left < 10;
    const pulse = urgent ? 0.5 + 0.5 * Math.sin(t * (left < 3 ? 12 : 6)) : 0;
    g.font = `${21 * s}px ${FONT_UI}`; const tw = g.measureText(label).width + 66 * s, cy = y + h + 12 * s;
    g.save(); g.globalAlpha *= clamp(1 - after / 3);
    rr(g, W / 2 - tw / 2, cy, tw, 38 * s, 19 * s, urgent ? `rgba(${150 + 80 * pulse},40,40,0.88)` : 'rgba(16,24,42,0.78)', urgent ? '#ffb0a0' : 'rgba(140,230,255,0.6)', 1.5 * s);
    // shield glyph
    const ix = W / 2 - tw / 2 + 22 * s, iy = cy + 19 * s;
    g.strokeStyle = urgent ? '#fff' : '#8ee8ff'; g.lineWidth = 2.5 * s; g.beginPath(); g.moveTo(ix, iy - 11 * s); g.lineTo(ix + 9 * s, iy - 7 * s); g.lineTo(ix + 8 * s, iy + 3 * s); g.lineTo(ix, iy + 11 * s); g.lineTo(ix - 8 * s, iy + 3 * s); g.lineTo(ix - 9 * s, iy - 7 * s); g.closePath(); g.stroke();
    text(g, label, W / 2 + 12 * s, iy + 1 * s, 21 * s, FONT_UI, '#fff', 'center');
    g.restore();
  }

  // ---------- side panels ----------
  private side(g: Ctx, t: number, ci: number, vis: number) {
    const { s, W } = this, c = { name: this.names[ci], color: this.colors[ci] }, left = ci === 0;
    const w = 318 * s, x0 = left ? 22 * s : W - 22 * s - w, slide = (1 - easeOut(vis)) * 60 * s * (left ? -1 : 1);
    const x = x0 + slide, y = 26 * s;
    g.save(); g.globalAlpha = vis;
    const St = (k: Stat) => this.st(ci, k, t), Prev = (k: Stat) => this.st(ci, k, t - 0.8);
    const robots = St('robots'), special = St('special'), warbots = St('warbots');
    const rows = 10 + (robots > 0.5 ? 1 : 0);
    const h = 132 * s + rows * 34 * s + 18 * s;
    panel(g, x, y, w, h, 20 * s, s);
    g.save(); g.beginPath(); g.roundRect(x, y, w, h, 20 * s); g.clip(); g.fillStyle = c.color; g.fillRect(x, y, w, 8 * s);
    const gr = g.createLinearGradient(0, y, 0, y + 120 * s); gr.addColorStop(0, shade(c.color, 1) + '55'); gr.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = gr; g.fillRect(x, y, w, 120 * s); g.restore();
    const pad = 20 * s;
    text(g, c.name.toUpperCase(), x + pad, y + 34 * s, 28 * s, FONT_TITLE, '#fff');
    text(g, eraName(Math.round(St('era'))).toUpperCase(), x + pad, y + 60 * s, 16 * s, FONT_UI_M, shade(c.color, 1.6));
    // population (big)
    const pop = St('pop'), dp = pop - Prev('pop');
    personIcon(g, x + pad + 14 * s, y + 98 * s, 38 * s, '#fff');
    text(g, fmt(pop), x + pad + 44 * s, y + 100 * s, 44 * s, FONT_TITLE, '#fff');
    this.delta(g, x + w - pad, y + 100 * s, dp, pop, t);
    let ry = y + 132 * s;
    const row = (ic: string, label: string, v: string, col = '#fff', dv = 0, base = 1, extra?: () => void) => {
      g.fillStyle = 'rgba(255,255,255,0.05)'; if (((ry - y) / (34 * s)) % 2 < 1) g.fillRect(x + 8 * s, ry, w - 16 * s, 34 * s);
      statIcon(g, ic, x + pad + 10 * s, ry + 17 * s, 24 * s);
      text(g, label, x + pad + 32 * s, ry + 18 * s, 17 * s, FONT_UI_M, 'rgba(255,255,255,0.72)');
      text(g, v, x + w - pad - 22 * s, ry + 18 * s, 22 * s, FONT_TITLE, col, 'right');
      if (dv) this.delta(g, x + w - pad + 2 * s, ry + 18 * s, dv, base, t, 12 * s);
      extra?.(); ry += 34 * s;
    };
    const births = St('births'), deaths = St('deaths');
    row('birth', 'Births', fmt(births), '#9ff0b8');
    row('death', 'Deaths', fmt(deaths), '#ff9a9a');
    const soldiers = St('soldiers') + warbots;
    row('warrior', 'Warriors', fmt(soldiers), '#ffd27a', soldiers - (Prev('soldiers') + Prev('warbots')), soldiers);
    row('worker', 'Workers', fmt(Math.max(0, St('men') + St('women') - St('soldiers'))));
    row('civilian', 'Children', fmt(St('kids')));
    if (robots > 0.5) row('robot', 'Robots', fmt(robots), '#8ee8ff', robots - Prev('robots'), robots);
    // resources: compact 2-column grid
    const res: [string, number, string][] = [['food', St('food'), '#ffd27a'], ['wood', St('wood'), '#e0b07a'], ['stone', St('stone'), '#d4d0c8'], ['ore', St('ore'), '#b7c8da'], ['gold', St('gold'), '#ffe07a'], ['special', special, '#d79bff']];
    const cw = (w - 16 * s) / 2;
    for (let i = 0; i < res.length; i++) {
      const [k, v, col] = res[i]; const cx = x + 8 * s + (i % 2) * cw, cy = ry + Math.floor(i / 2) * 34 * s;
      if (k === 'special' && v < 0.5) { text(g, '—', cx + cw / 2 + 20 * s, cy + 18 * s, 18 * s, FONT_UI_M, 'rgba(255,255,255,0.25)', 'center'); statIcon(g, k, cx + 22 * s, cy + 17 * s, 22 * s, 0.25); continue; }
      statIcon(g, k, cx + 22 * s, cy + 17 * s, 22 * s);
      text(g, fmt(v), cx + 44 * s, cy + 18 * s, 21 * s, FONT_TITLE, col);
    }
    ry += 3 * 34 * s;
    // tech level bar
    const path = PATHS[(this.ep.civs[this.groups[ci][0]] as any).techPath ?? ''] ?? [], noTree = !path.length, nt = noTree ? St('era') : St('tech'), tot = noTree ? 5 : path.length;
    statIcon(g, 'tech', x + pad + 10 * s, ry + 17 * s, 24 * s);
    text(g, noTree ? 'Era' : 'Tech', x + pad + 32 * s, ry + 18 * s, 17 * s, FONT_UI_M, 'rgba(255,255,255,0.72)');
    const bx = x + pad + 80 * s, bw = w - pad * 2 - 80 * s - 50 * s;
    rr(g, bx, ry + 11 * s, bw, 14 * s, 7 * s, 'rgba(255,255,255,0.12)');
    rr(g, bx, ry + 11 * s, bw * clamp(nt / tot), 14 * s, 7 * s, shade(c.color, 1.25));
    text(g, noTree ? `${Math.round(nt) + 1}/6` : `${Math.round(nt)}/${tot}`, x + w - pad, ry + 18 * s, 20 * s, FONT_TITLE, '#fff', 'right');
    ry += 34 * s;
    // military power bar (relative to the stronger side)
    const m0 = this.st(0, 'military', t), m1 = this.st(1, 'military', t), mx = Math.max(1, m0, m1), mv = ci === 0 ? m0 : m1;
    statIcon(g, 'military', x + pad + 10 * s, ry + 17 * s, 24 * s);
    text(g, 'Power', x + pad + 32 * s, ry + 18 * s, 17 * s, FONT_UI_M, 'rgba(255,255,255,0.72)');
    rr(g, bx, ry + 11 * s, bw, 14 * s, 7 * s, 'rgba(255,255,255,0.12)');
    if (mv > 0) rr(g, bx, ry + 11 * s, Math.max(14 * s, bw * mv / mx), 14 * s, 7 * s, '#ff8a5c');
    text(g, mv > 0 ? fmt(mv) : '0', x + w - pad, ry + 18 * s, 20 * s, FONT_TITLE, '#ffb89a', 'right');
    // status chip (plague / crisis / golden age)
    const sick = St('sick') > 0.5, mood = St('mood');
    const chip = sick ? ['EPIDEMIC', '#9be36b'] : mood < -0.3 ? ['CRISIS', '#ff5a5a'] : mood > 0.3 ? ['GOLDEN AGE', '#ffd34a'] : null;
    if (chip) { const p = 0.75 + 0.25 * Math.sin(t * 6); g.globalAlpha = vis * p; rr(g, x + w - 140 * s, y + 46 * s, 122 * s, 26 * s, 13 * s, chip[1]); text(g, chip[0], x + w - 79 * s, y + 59 * s, 15 * s, FONT_UI, '#10182a', 'center'); }
    g.restore();
  }
  private delta(g: Ctx, x: number, y: number, dv: number, base: number, t: number, size = 16 * this.s) {
    const rel = dv / Math.max(1, Math.abs(base));
    if (Math.abs(rel) < 0.012 || Math.abs(dv) < 0.5) return;
    const up = dv > 0, col = up ? '#5ee08a' : '#ff5a5a', k = 0.7 + 0.3 * Math.sin(t * 8);
    g.save(); g.globalAlpha *= k; g.fillStyle = col; g.beginPath();
    if (up) { g.moveTo(x, y - size * 0.55); g.lineTo(x + size * 0.5, y + size * 0.35); g.lineTo(x - size * 0.5, y + size * 0.35); }
    else { g.moveTo(x, y + size * 0.55); g.lineTo(x + size * 0.5, y - size * 0.35); g.lineTo(x - size * 0.5, y - size * 0.35); }
    g.closePath(); g.fill(); g.restore();
  }

  // ---------- discovery cards ----------
  private discoveries(g: Ctx, t: number) {
    const { s, W, H } = this;
    for (const cd of this.cards) {
      const age = t - cd.t0; if (age < 0 || age > cd.d) continue;
      const ci = this.sideOf(cd.e.civ), c = { color: this.colors[ci] }, left = ci === 0;
      const w = 470 * s, h = 116 * s, x = left ? 22 * s : W - 22 * s - w, y = H - h - 40 * s;
      const inK = easeOutBack(clamp(age / 0.45)), outK = clamp((cd.d - age) / 0.35);
      g.save(); g.globalAlpha = outK;
      g.translate(x + w / 2, y + h / 2); g.scale(0.7 + 0.3 * inK, 0.7 + 0.3 * inK); g.translate(-(x + w / 2), -(y + h / 2) + (1 - inK) * 40 * s);
      panel(g, x, y, w, h, 22 * s, s);
      // glow ring burst behind the icon
      const ix = x + 62 * s, iy = y + h / 2, ring = clamp(age / 0.8);
      if (ring < 1) { g.strokeStyle = `rgba(255,240,170,${1 - ring})`; g.lineWidth = 6 * s * (1 - ring); g.beginPath(); g.arc(ix, iy, 40 * s + ring * 70 * s, 0, 7); g.stroke(); }
      const gr = g.createRadialGradient(ix, iy - 10 * s, 4 * s, ix, iy, 44 * s); gr.addColorStop(0, shade(c.color, 1.5)); gr.addColorStop(1, shade(c.color, 0.8));
      g.fillStyle = gr; g.beginPath(); g.arc(ix, iy, 42 * s, 0, 7); g.fill();
      g.strokeStyle = '#ffe07a'; g.lineWidth = 3 * s; g.stroke();
      techIcon(g, cd.e.icon ?? 'tech', ix, iy, 50 * s);
      // shine sweep
      const sw = clamp((age - 0.2) / 0.7);
      if (sw > 0 && sw < 1) { g.save(); g.beginPath(); g.roundRect(x, y, w, h, 22 * s); g.clip(); const sx = x - 100 * s + sw * (w + 200 * s); const lg = g.createLinearGradient(sx - 60 * s, 0, sx + 60 * s, 0); lg.addColorStop(0, 'rgba(255,255,255,0)'); lg.addColorStop(0.5, 'rgba(255,255,255,0.22)'); lg.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = lg; g.fillRect(x, y, w, h); g.restore(); }
      text(g, 'NEW DISCOVERY', x + 122 * s, y + 26 * s, 16 * s, FONT_UI, '#ffe07a');
      text(g, cd.e.text ?? '', x + 122 * s, y + 58 * s, (cd.e.text ?? '').length > 18 ? 29 * s : 34 * s, FONT_TITLE, '#fff');
      text(g, cd.e.sub ?? '', x + 122 * s, y + 92 * s, 18 * s, FONT_UI_M, 'rgba(255,255,255,0.8)');
      g.restore();
    }
  }

  // ---------- decade transition + report ----------
  private decade(g: Ctx, t: number) {
    const { s, W, H } = this;
    for (const d of this.decadeTimes) {
      const age = t - d.t;
      if (age >= -0.4 && age < 1.9) {
        // big stamp with a light sweep
        const k = clamp((age + 0.4) / 0.35), out = clamp((1.9 - age) / 0.35);
        g.save(); g.globalAlpha = Math.min(k, out);
        const bandH = 150 * s, by = H * 0.42 - bandH / 2;
        const lg = g.createLinearGradient(0, 0, W, 0); lg.addColorStop(0, 'rgba(10,16,34,0)'); lg.addColorStop(0.3, 'rgba(10,16,34,0.72)'); lg.addColorStop(0.7, 'rgba(10,16,34,0.72)'); lg.addColorStop(1, 'rgba(10,16,34,0)');
        g.fillStyle = lg; g.fillRect(0, by, W, bandH);
        g.fillStyle = 'rgba(255,224,122,0.9)'; const lw = W * 0.5 * easeOut(k); g.fillRect(W / 2 - lw / 2, by, lw, 3 * s); g.fillRect(W / 2 - lw / 2, by + bandH - 3 * s, lw, 3 * s);
        const sc = 1.25 - 0.25 * easeOutBack(k);
        g.translate(W / 2, by + bandH / 2); g.scale(sc, sc);
        text(g, `YEAR ${d.year}`, 0, 0, 96 * s, FONT_TITLE, '#ffe07a', 'center', 10 * s);
        g.restore();
      }
      const ra = age - 2.0, RD = 5.2;
      if (ra >= 0 && ra < RD && d.year < (this.ch.barrier?.untilYear ?? 1e9)) this.report(g, t, d.year, ra, RD);
    }
  }
  private report(g: Ctx, t: number, year: number, age: number, D: number) {
    const { s, W, H } = this;
    const k = easeOut(clamp(age / 0.4)), out = clamp((D - age) / 0.4);
    const w = 820 * s, h = 238 * s, x = W / 2 - w / 2, y = H - h - 40 * s + (1 - k) * 60 * s;
    g.save(); g.globalAlpha = Math.min(k, out);
    panel(g, x, y, w, h, 24 * s, s);
    text(g, `YEAR ${year} REPORT`, W / 2, y + 28 * s, 22 * s, FONT_UI, '#ffe07a', 'center');
    const A = { color: this.colors[0] }, B = { color: this.colors[1] };
    const items: [string, Stat][] = [['POPULATION', 'pop'], ['TECHNOLOGY', 'tech'], ['MILITARY POWER', 'military'], ['WEALTH', 'gold']];
    items.forEach(([label, st], i) => {
      const ry = y + 62 * s + i * 42 * s, grow = easeOut(clamp((age - 0.2 - i * 0.15) / 0.8));
      const va = this.st(0, st, t) + (st === 'pop' ? this.st(0, 'robots', t) * 0 : 0), vb = this.st(1, st, t);
      const tot = va + vb, kA = tot > 0 ? va / tot : 0.5;
      text(g, label, W / 2, ry, 15 * s, FONT_UI_M, 'rgba(255,255,255,0.7)', 'center');
      const bx = x + 150 * s, bw = w - 300 * s, by = ry + 9 * s, bh = 18 * s;
      g.save(); g.beginPath(); g.roundRect(bx, by, bw, bh, bh / 2); g.clip();
      g.fillStyle = 'rgba(255,255,255,0.1)'; g.fillRect(bx, by, bw, bh);
      const mid = bx + bw / 2, la = bw * kA * grow, lb = bw * (1 - kA) * grow;
      g.fillStyle = A.color; g.fillRect(mid - (la - lb) / 2 - la / 2 - (bw / 2 - bw / 2), by, 0, 0);
      g.fillStyle = A.color; g.fillRect(bx, by, bw * kA * grow + (1 - grow) * bw / 2 * 0, bh);
      g.fillStyle = B.color; g.fillRect(bx + bw - bw * (1 - kA) * grow, by, bw * (1 - kA) * grow, bh);
      g.restore();
      const fv = (v: number) => st === 'tech' ? `${Math.round(v)}` : fmt(v);
      text(g, fv(va), x + 76 * s, by + bh / 2, 28 * s, FONT_TITLE, shade(A.color, 1.4), 'center');
      text(g, fv(vb), x + w - 76 * s, by + bh / 2, 28 * s, FONT_TITLE, shade(B.color, 1.4), 'center');
      void lb;
    });
    g.restore();
  }

  // ---------- war panel: live troops + territory tug of war ----------
  private war(g: Ctx, t: number) {
    const bars = this.ch.battles.filter(b => (b as any).phase != null && this.sideOf(b.a) >= 0 && this.sideOf(b.b) >= 0 && this.sideOf(b.a) !== this.sideOf(b.b));
    if (!bars.length || t < bars[0].t0 - 0.5) return;
    const last = bars[bars.length - 1];
    const k = clamp((t - bars[0].t0) / 0.5) * clamp((last.tEnd + 2 - t) / 0.6) * (1 - this.vis('final', t));
    if (k <= 0) return;
    const { s, W } = this, A = { color: this.colors[0] }, B = { color: this.colors[1] };
    const bt = bars.find(b => t >= b.t0 && t <= b.tEnd) ?? [...bars].reverse().find(b => t > b.tEnd) ?? bars[0];
    const units = (ci: number) => { if (t >= bt.t0) { if (this.sideOf(bt.a) === ci) return strengthAt(bt, 'a', t); if (this.sideOf(bt.b) === ci) return strengthAt(bt, 'b', t); } return this.st(ci, 'soldiers', t) + this.st(ci, 'warbots', t); };
    const w = 640 * s, h = 120 * s, x = W / 2 - w / 2, y = 26 * s + 84 * s + 14 * s;
    g.save(); g.globalAlpha = k;
    panel(g, x, y, w, h, 24 * s, s);
    g.save(); g.beginPath(); g.roundRect(x, y, w, h, 24 * s); g.clip(); g.globalAlpha = 0.28 * k; g.fillStyle = A.color; g.fillRect(x, y, w / 2, h); g.fillStyle = B.color; g.fillRect(x + w / 2, y, w / 2, h); g.restore();
    g.globalAlpha = k;
    swordsIcon(g, W / 2, y + 34 * s, 40 * s);
    const phase = (bt as any).phase ?? 1;
    text(g, `BATTLE ${phase}`, W / 2, y + 66 * s, 18 * s, FONT_UI, '#ffe07a', 'center');
    text(g, 'TROOPS', x + 26 * s, y + 24 * s, 15 * s, FONT_UI_M, 'rgba(255,255,255,0.7)');
    text(g, fmt(units(0)), x + 26 * s, y + 56 * s, 38 * s, FONT_TITLE, '#fff');
    text(g, 'TROOPS', x + w - 26 * s, y + 24 * s, 15 * s, FONT_UI_M, 'rgba(255,255,255,0.7)', 'right');
    text(g, fmt(units(1)), x + w - 26 * s, y + 56 * s, 38 * s, FONT_TITLE, '#fff', 'right');
    // territory: share of buildings each side controls
    let na = 0, nb = 0; for (const b of this.ch.buildings) { if (b.t0 > t || (b.destroyed != null && b.destroyed <= t) || b.type === 'farm') continue; const o = this.sideOf(civAt(b, t)); if (o === 0) na++; else if (o === 1) nb++; }
    const kA = na + nb ? na / (na + nb) : 0.5, bx = x + 26 * s, bw = w - 52 * s, by = y + 88 * s, bh = 16 * s;
    g.save(); g.beginPath(); g.roundRect(bx, by, bw, bh, bh / 2); g.clip(); g.fillStyle = B.color; g.fillRect(bx, by, bw, bh); g.fillStyle = A.color; g.fillRect(bx, by, bw * kA, bh); g.restore();
    rr(g, bx + bw * kA - 2 * s, by - 4 * s, 4 * s, bh + 8 * s, 2 * s, '#fff');
    text(g, 'TERRITORY', W / 2, by + bh / 2 + 1 * s, 12 * s, FONT_UI, '#fff', 'center');
    g.restore();
  }

  // ---------- event toasts (centre, below the year) ----------
  private toasts(g: Ctx, t: number) {
    const { s, W } = this;
    const warOn = this.ch.battles.some(b => (b as any).phase != null && t >= b.t0 - 0.5);
    const list = this.ch.log.filter(e => e.text && TOASTS.has(e.kind) && e.t <= t && t < e.t + 3.6).slice(-2).reverse();
    list.forEach((e, i) => {
      const age = t - e.t, inK = easeOutBack(clamp(age / 0.45)), outK = clamp((3.6 - age) / 0.4);
      const size = 27 * s; g.font = `${size}px ${FONT_UI}`; const tw = g.measureText(e.text!).width, w = tw + 100 * s, h = 60 * s;
      const x = W / 2 - w / 2, y = (warOn ? 270 : 178) * s + i * (h + 10 * s) - (1 - inK) * 24 * s;
      g.save(); g.globalAlpha = outK * clamp(age / 0.2);
      const civ = this.ch.civs[e.civ];
      const col = BAD.has(e.kind) ? '#ff5a5a' : e.kind === 'boom' || e.kind === 'spawn' || e.kind === 'birth' ? '#5ee08a' : e.kind === 'discover' || e.kind === 'resources' ? '#c27bff' : civ?.color ?? '#ffe07a';
      panel(g, x, y, w, h, h / 2, s);
      g.beginPath(); g.arc(x + h / 2, y + h / 2, h / 2 - 7 * s, 0, 7); g.fillStyle = col; g.fill();
      if (e.kind === 'discover' || e.kind === 'resources') statIcon(g, 'special', x + h / 2, y + h / 2, 34 * s, 1, '#fff');
      else if (e.kind === 'founderDeath') statIcon(g, 'death', x + h / 2, y + h / 2, 34 * s, 1, '#fff');
      else if (e.kind === 'birth') statIcon(g, 'birth', x + h / 2, y + h / 2, 34 * s, 1, '#fff');
      else icon(g, e.kind === 'drought' || e.kind === 'riot' ? 'disaster' : e.kind === 'campaign' ? 'war' : e.kind, x + h / 2, y + h / 2, 40 * s);
      g.fillStyle = civ?.color ?? '#fff'; g.beginPath(); g.arc(x + w - 22 * s, y + h / 2, 7 * s, 0, 7); g.fill();
      text(g, e.text!, x + h + 8 * s, y + h / 2 + 1 * s, size, FONT_UI, '#fff');
      g.restore();
    });
  }

  // ---------- final results ----------
  private final(g: Ctx, t: number, k: number) {
    const { s, W, H } = this;
    // winner: the side still standing (largest population at the end)
    const wi = this.st(0, 'pop', t) >= this.st(1, 'pop', t) ? 0 : 1, C = { name: this.names[wi], color: this.colors[wi] };
    let t0 = 0; for (const u of this.ep.ui!) { if (u.t > t) break; if (u.show?.includes('final')) t0 = u.t; }
    const age = t - t0;
    g.save(); g.globalAlpha = k;
    g.fillStyle = 'rgba(6,10,22,0.55)'; g.fillRect(0, 0, W, H);
    const sc = 0.8 + 0.2 * easeOutBack(clamp(age / 0.6));
    g.save(); g.translate(W / 2, H * 0.2); g.scale(sc, sc);
    text(g, 'WINNER', 0, -54 * s, 34 * s, FONT_UI, '#ffe07a', 'center', 6 * s);
    text(g, C.name.toUpperCase(), 0, 20 * s, 104 * s, FONT_TITLE, shade(C.color, 1.35), 'center', 12 * s);
    g.restore();
    // start vs end table
    const w = 1040 * s, h = 440 * s, x = W / 2 - w / 2, y = H * 0.34;
    const k2 = easeOut(clamp((age - 0.5) / 0.5));
    g.globalAlpha = k * k2;
    panel(g, x, y, w, h, 26 * s, s);
    const cols = [x + 300 * s, x + 520 * s, x + 740 * s, x + 930 * s];
    const A = { name: this.names[0], color: this.colors[0] }, B = { name: this.names[1], color: this.colors[1] }, tS = 0;
    text(g, 'YEAR 0', (cols[0] + cols[1]) / 2, y + 36 * s, 20 * s, FONT_UI, 'rgba(255,255,255,0.6)', 'center');
    text(g, `YEAR ${Math.floor(this.ch.year(t))}`, (cols[2] + cols[3]) / 2, y + 36 * s, 20 * s, FONT_UI, 'rgba(255,255,255,0.6)', 'center');
    [A, B].forEach((c, j) => { for (const col of [cols[0], cols[2]].map((cx, q) => q === 0 ? cols[j] : cols[2 + j])) text(g, c.name.split(' ').slice(-1)[0].toUpperCase(), col, y + 70 * s, 18 * s, FONT_UI, shade(c.color, 1.5), 'center'); });
    const rowsT: [string, (ci: number, tt: number) => string][] = [
      ['Population', (ci, tt) => fmt(this.st(ci, 'pop', tt))],
      ...(this.ch.log.some(e => e.kind === 'discovery') ? [['Technologies', (ci: number, tt: number) => String(Math.round(this.st(ci, 'tech', tt)))]] as any : [['Births', (ci: number, tt: number) => fmt(this.st(ci, 'births', tt))]] as any),
      ...(this.st(0, 'robots', t) + this.st(1, 'robots', t) > 0 ? [['Robots', (ci: number, tt: number) => fmt(this.st(ci, 'robots', tt))]] as any : []),
      ['Troops lost', (ci, tt) => fmt(this.st(ci, 'casualties', tt))],
      ['Buildings', (ci, tt) => String(this.ch.buildings.filter(b => b.t0 <= tt && (b.destroyed == null || b.destroyed > tt) && this.sideOf(civAt(b, tt)) === ci).length)],
    ];
    rowsT.forEach(([label, f], i) => {
      const ry = y + 118 * s + i * 62 * s, rk = easeOut(clamp((age - 0.8 - i * 0.18) / 0.4));
      g.globalAlpha = k * k2 * rk;
      if (i % 2 === 0) { g.fillStyle = 'rgba(255,255,255,0.05)'; g.fillRect(x + 16 * s, ry - 28 * s, w - 32 * s, 56 * s); }
      text(g, label, x + 40 * s, ry, 26 * s, FONT_UI_M, 'rgba(255,255,255,0.85)');
      text(g, f(0, tS), cols[0], ry, 30 * s, FONT_TITLE, '#fff', 'center');
      text(g, f(1, tS), cols[1], ry, 30 * s, FONT_TITLE, '#fff', 'center');
      text(g, f(0, t), cols[2], ry, 34 * s, FONT_TITLE, shade(A.color, 1.5), 'center');
      text(g, f(1, t), cols[3], ry, 34 * s, FONT_TITLE, shade(B.color, 1.5), 'center');
    });
    g.globalAlpha = k * k2; g.fillStyle = 'rgba(255,255,255,0.18)'; g.fillRect((cols[1] + cols[2]) / 2 - 1, y + 20 * s, 2 * s, h - 40 * s);
    g.restore();
    void wrap;
  }
}

/** Small resource / stat icons for the side panels. */
export function statIcon(g: Ctx, k: string, x: number, y: number, s: number, alpha = 1, mono?: string) {
  g.save(); g.globalAlpha *= alpha; g.translate(x, y); g.lineCap = 'round'; g.lineJoin = 'round';
  const C = (c: string) => mono ?? c;
  switch (k) {
    case 'food': g.fillStyle = C('#e8c45a'); g.beginPath(); g.ellipse(0, s * 0.05, s * 0.3, s * 0.36, 0, 0, 7); g.fill(); g.strokeStyle = C('#7fb34a'); g.lineWidth = s * 0.1; g.beginPath(); g.moveTo(0, -s * 0.28); g.lineTo(s * 0.12, -s * 0.44); g.stroke(); break;
    case 'wood': g.fillStyle = C('#9b6a3f'); g.beginPath(); g.roundRect(-s * 0.42, -s * 0.16, s * 0.84, s * 0.32, s * 0.16); g.fill(); g.fillStyle = C('#e0b07a'); g.beginPath(); g.arc(s * 0.3, 0, s * 0.13, 0, 7); g.fill(); break;
    case 'stone': g.fillStyle = C('#a9a49a'); g.beginPath(); g.moveTo(-s * 0.4, s * 0.28); g.lineTo(-s * 0.25, -s * 0.2); g.lineTo(s * 0.1, -s * 0.34); g.lineTo(s * 0.4, s * 0.0); g.lineTo(s * 0.3, s * 0.3); g.closePath(); g.fill(); break;
    case 'ore': g.fillStyle = C('#6e7f92'); g.beginPath(); g.moveTo(-s * 0.4, s * 0.3); g.lineTo(-s * 0.2, -s * 0.3); g.lineTo(s * 0.35, -s * 0.2); g.lineTo(s * 0.4, s * 0.3); g.closePath(); g.fill(); g.fillStyle = C('#d9e6f2'); g.fillRect(-s * 0.1, -s * 0.1, s * 0.14, s * 0.14); g.fillRect(s * 0.12, s * 0.06, s * 0.1, s * 0.1); break;
    case 'gold': g.restore(); coinIcon(g, x, y, s * 0.95); return;
    case 'special': { g.fillStyle = C('#c27bff'); g.beginPath(); g.moveTo(0, -s * 0.46); g.lineTo(s * 0.26, -s * 0.05); g.lineTo(0, s * 0.46); g.lineTo(-s * 0.26, -s * 0.05); g.closePath(); g.fill(); g.fillStyle = mono ? 'rgba(0,0,0,0.25)' : '#f1dcff'; g.beginPath(); g.moveTo(0, -s * 0.46); g.lineTo(s * 0.1, -s * 0.05); g.lineTo(0, s * 0.2); g.closePath(); g.fill(); break; }
    case 'birth': g.fillStyle = C('#5ee08a'); g.beginPath(); g.moveTo(0, s * 0.36); g.bezierCurveTo(-s * 0.55, -s * 0.05, -s * 0.25, -s * 0.5, 0, -s * 0.18); g.bezierCurveTo(s * 0.25, -s * 0.5, s * 0.55, -s * 0.05, 0, s * 0.36); g.fill(); break;
    case 'death': g.fillStyle = C('#ff7a7a'); g.fillRect(-s * 0.07, -s * 0.42, s * 0.14, s * 0.84); g.fillRect(-s * 0.28, -s * 0.2, s * 0.56, s * 0.13); break;
    case 'warrior': g.restore(); swordsIcon(g, x, y, s * 0.95); return;
    case 'worker': g.strokeStyle = C('#e0b07a'); g.lineWidth = s * 0.12; g.beginPath(); g.moveTo(-s * 0.3, s * 0.36); g.lineTo(s * 0.2, -s * 0.2); g.stroke(); g.fillStyle = C('#b7c8da'); g.beginPath(); g.moveTo(-s * 0.05, -s * 0.42); g.quadraticCurveTo(s * 0.35, -s * 0.38, s * 0.42, -s * 0.02); g.lineTo(s * 0.25, -s * 0.12); g.quadraticCurveTo(s * 0.2, -s * 0.28, -s * 0.05, -s * 0.3); g.closePath(); g.fill(); break;
    case 'civilian': g.restore(); personIcon(g, x, y + s * 0.08, s * 0.7, mono ?? '#ffe07a'); return;
    case 'robot': g.fillStyle = C('#dfe7ee'); g.beginPath(); g.roundRect(-s * 0.3, -s * 0.28, s * 0.6, s * 0.46, s * 0.12); g.fill(); g.fillStyle = '#1b2633'; g.fillRect(-s * 0.2, -s * 0.15, s * 0.4, s * 0.14); g.fillStyle = '#6ff3ff'; g.fillRect(-s * 0.14, -s * 0.12, s * 0.28, s * 0.07); g.strokeStyle = C('#dfe7ee'); g.lineWidth = s * 0.06; g.beginPath(); g.moveTo(0, -s * 0.28); g.lineTo(0, -s * 0.42); g.stroke(); break;
    case 'tech': g.restore(); icon(g, 'tech', x, y, s); return;
    case 'military': g.fillStyle = C('#ff8a5c'); g.beginPath(); g.moveTo(0, -s * 0.44); g.lineTo(s * 0.36, -s * 0.28); g.lineTo(s * 0.3, s * 0.12); g.lineTo(0, s * 0.44); g.lineTo(-s * 0.3, s * 0.12); g.lineTo(-s * 0.36, -s * 0.28); g.closePath(); g.fill(); g.fillStyle = 'rgba(0,0,0,0.25)'; g.beginPath(); g.moveTo(0, -s * 0.44); g.lineTo(s * 0.36, -s * 0.28); g.lineTo(s * 0.3, s * 0.12); g.lineTo(0, s * 0.44); g.closePath(); g.fill(); break;
  }
  g.restore();
}

/** White pictograms for technologies (drawn on a coloured disc). */
export function techIcon(g: Ctx, k: string, x: number, y: number, s: number) {
  g.save(); g.translate(x, y); g.fillStyle = '#fff'; g.strokeStyle = '#fff'; g.lineWidth = s * 0.08; g.lineCap = 'round'; g.lineJoin = 'round';
  const poly = (pts: number[][], fill = true) => { g.beginPath(); pts.forEach(([a, b], i) => i ? g.lineTo(a * s, b * s) : g.moveTo(a * s, b * s)); if (fill) { g.closePath(); g.fill(); } else g.stroke(); };
  switch (k) {
    case 'fire': g.beginPath(); g.moveTo(0, s * 0.38); g.bezierCurveTo(-s * 0.36, s * 0.3, -s * 0.3, -s * 0.05, -s * 0.05, -s * 0.4); g.bezierCurveTo(0, -s * 0.1, s * 0.15, -s * 0.12, s * 0.12, -s * 0.28); g.bezierCurveTo(s * 0.36, -s * 0.05, s * 0.34, s * 0.3, 0, s * 0.38); g.fill(); g.fillStyle = 'rgba(0,0,0,0.25)'; g.beginPath(); g.ellipse(0, s * 0.2, s * 0.1, s * 0.15, 0, 0, 7); g.fill(); break;
    case 'tools': g.lineWidth = s * 0.1; poly([[-0.3, 0.35], [0.2, -0.15]], false); poly([[-0.05, -0.38], [0.35, -0.3], [0.4, 0.02], [0.2, -0.06], [0.12, -0.25]]); break;
    case 'wheat': g.lineWidth = s * 0.07; poly([[0, 0.4], [0, -0.35]], false); for (let i = 0; i < 4; i++) { const yy = -0.28 + i * 0.16; g.beginPath(); g.ellipse(-0.09 * s, yy * s, s * 0.07, s * 0.12, -0.6, 0, 7); g.fill(); g.beginPath(); g.ellipse(0.09 * s, yy * s, s * 0.07, s * 0.12, 0.6, 0, 7); g.fill(); } break;
    case 'heart': g.beginPath(); g.moveTo(0, s * 0.34); g.bezierCurveTo(-s * 0.5, -s * 0.02, -s * 0.24, -s * 0.44, 0, -s * 0.15); g.bezierCurveTo(s * 0.24, -s * 0.44, s * 0.5, -s * 0.02, 0, s * 0.34); g.fill(); g.fillStyle = 'rgba(0,0,0,0.3)'; g.fillRect(-s * 0.04, -s * 0.12, s * 0.08, s * 0.26); g.fillRect(-s * 0.13, -s * 0.03, s * 0.26, s * 0.08); break;
    case 'book': poly([[-0.38, -0.26], [-0.02, -0.2], [-0.02, 0.34], [-0.38, 0.28]]); poly([[0.38, -0.26], [0.02, -0.2], [0.02, 0.34], [0.38, 0.28]]); break;
    case 'anvil': poly([[-0.4, -0.18], [0.4, -0.18], [0.25, 0.0], [0.12, 0.0], [0.18, 0.3], [-0.18, 0.3], [-0.12, 0.0], [-0.3, 0.0]]); break;
    case 'gear': { g.beginPath(); for (let i = 0; i < 16; i++) { const a = i / 16 * Math.PI * 2, r = i % 2 ? s * 0.28 : s * 0.4; g.lineTo(Math.cos(a) * r, Math.sin(a) * r); } g.closePath(); g.fill(); g.fillStyle = 'rgba(0,0,0,0.35)'; g.beginPath(); g.arc(0, 0, s * 0.12, 0, 7); g.fill(); break; }
    case 'bolt': poly([[0.08, -0.44], [-0.24, 0.06], [-0.02, 0.06], [-0.1, 0.44], [0.24, -0.08], [0.02, -0.08]]); break;
    case 'chip': g.fillRect(-s * 0.24, -s * 0.24, s * 0.48, s * 0.48); g.lineWidth = s * 0.06; for (let i = -1; i <= 1; i++) { poly([[i * 0.14, -0.24], [i * 0.14, -0.4]], false); poly([[i * 0.14, 0.24], [i * 0.14, 0.4]], false); poly([[-0.24, i * 0.14], [-0.4, i * 0.14]], false); poly([[0.24, i * 0.14], [0.4, i * 0.14]], false); } g.fillStyle = 'rgba(0,0,0,0.3)'; g.fillRect(-s * 0.1, -s * 0.1, s * 0.2, s * 0.2); break;
    case 'robot': g.beginPath(); g.roundRect(-s * 0.3, -s * 0.22, s * 0.6, s * 0.48, s * 0.1); g.fill(); g.fillStyle = 'rgba(0,0,0,0.45)'; g.fillRect(-s * 0.2, -s * 0.1, s * 0.4, s * 0.14); g.fillStyle = '#6ff3ff'; g.fillRect(-s * 0.15, -s * 0.07, s * 0.1, s * 0.08); g.fillRect(s * 0.05, -s * 0.07, s * 0.1, s * 0.08); poly([[0, -0.22], [0, -0.38]], false); g.beginPath(); g.arc(0, -s * 0.4, s * 0.05, 0, 7); g.fill(); break;
    case 'brain': g.beginPath(); g.arc(-s * 0.12, -s * 0.05, s * 0.22, 0, 7); g.arc(s * 0.12, -s * 0.05, s * 0.22, 0, 7); g.fill(); g.beginPath(); g.ellipse(0, s * 0.12, s * 0.3, s * 0.18, 0, 0, 7); g.fill(); g.strokeStyle = 'rgba(0,0,0,0.3)'; g.lineWidth = s * 0.05; poly([[0, -0.25], [0, 0.26]], false); poly([[-0.2, -0.05], [-0.08, 0.05]], false); poly([[0.2, -0.05], [0.08, 0.05]], false); break;
    case 'atom': g.lineWidth = s * 0.06; for (let i = 0; i < 3; i++) { g.save(); g.rotate(i * Math.PI / 3); g.beginPath(); g.ellipse(0, 0, s * 0.42, s * 0.15, 0, 0, 7); g.stroke(); g.restore(); } g.beginPath(); g.arc(0, 0, s * 0.09, 0, 7); g.fill(); break;
    case 'shield': poly([[0, -0.42], [0.34, -0.28], [0.3, 0.1], [0, 0.42], [-0.3, 0.1], [-0.34, -0.28]]); g.fillStyle = 'rgba(0,0,0,0.25)'; poly([[0, -0.42], [0.34, -0.28], [0.3, 0.1], [0, 0.42]]); break;
    case 'plasma': g.beginPath(); g.arc(0, 0, s * 0.18, 0, 7); g.fill(); g.lineWidth = s * 0.06; for (let i = 0; i < 8; i++) { const a = i / 8 * Math.PI * 2; poly([[Math.cos(a) * 0.26, Math.sin(a) * 0.26], [Math.cos(a + 0.3) * 0.42, Math.sin(a + 0.3) * 0.42]], false); } break;
    case 'ufo': g.beginPath(); g.ellipse(0, s * 0.06, s * 0.42, s * 0.13, 0, 0, 7); g.fill(); g.beginPath(); g.arc(0, 0, s * 0.18, Math.PI, 0); g.fill(); g.fillStyle = '#6ff3ff'; for (let i = -1; i <= 1; i++) { g.beginPath(); g.arc(i * s * 0.2, s * 0.07, s * 0.04, 0, 7); g.fill(); } break;
    case 'pot': g.beginPath(); g.moveTo(-s * 0.16, -s * 0.36); g.lineTo(s * 0.16, -s * 0.36); g.quadraticCurveTo(s * 0.06, -s * 0.2, s * 0.32, s * 0.05); g.quadraticCurveTo(s * 0.3, s * 0.38, 0, s * 0.38); g.quadraticCurveTo(-s * 0.3, s * 0.38, -s * 0.32, s * 0.05); g.quadraticCurveTo(-s * 0.06, -s * 0.2, -s * 0.16, -s * 0.36); g.fill(); break;
    case 'wall': for (let r = 0; r < 3; r++) for (let c = 0; c < 3; c++) { const off = r % 2 ? 0.12 : 0; g.fillRect((-0.4 + c * 0.27 + off) * s, (-0.3 + r * 0.22) * s, 0.22 * s, 0.17 * s); } break;
    case 'sword': g.lineWidth = s * 0.1; poly([[-0.3, 0.3], [0.32, -0.32]], false); g.lineWidth = s * 0.08; poly([[-0.24, 0.06], [-0.06, 0.24]], false); break;
    case 'drop': g.beginPath(); g.moveTo(0, -s * 0.42); g.bezierCurveTo(s * 0.32, -s * 0.05, s * 0.3, s * 0.36, 0, s * 0.36); g.bezierCurveTo(-s * 0.3, s * 0.36, -s * 0.32, -s * 0.05, 0, -s * 0.42); g.fill(); break;
    case 'bomb': g.beginPath(); g.arc(-s * 0.04, s * 0.06, s * 0.3, 0, 7); g.fill(); g.lineWidth = s * 0.06; poly([[0.14, -0.18], [0.28, -0.36]], false); g.fillStyle = '#ffd34a'; g.beginPath(); g.arc(s * 0.3, -s * 0.38, s * 0.07, 0, 7); g.fill(); break;
    case 'rifle': g.lineWidth = s * 0.1; poly([[-0.4, 0.18], [0.4, -0.12]], false); g.lineWidth = s * 0.08; poly([[-0.22, 0.12], [-0.28, 0.3]], false); break;
    case 'train': g.beginPath(); g.roundRect(-s * 0.36, -s * 0.24, s * 0.62, s * 0.4, s * 0.06); g.fill(); g.fillRect(s * 0.12, -s * 0.38, s * 0.12, s * 0.16); g.fillStyle = 'rgba(0,0,0,0.4)'; for (const xx of [-0.22, 0.04]) { g.beginPath(); g.arc(xx * s, s * 0.2, s * 0.1, 0, 7); g.fill(); } break;
    case 'cannon': g.beginPath(); g.roundRect(-s * 0.36, -s * 0.16, s * 0.62, s * 0.18, s * 0.08); g.fill(); g.beginPath(); g.arc(-s * 0.1, s * 0.18, s * 0.17, 0, 7); g.fill(); g.fillStyle = 'rgba(0,0,0,0.35)'; g.beginPath(); g.arc(-s * 0.1, s * 0.18, s * 0.06, 0, 7); g.fill(); break;
    case 'tank': g.beginPath(); g.roundRect(-s * 0.4, s * 0.0, s * 0.8, s * 0.24, s * 0.12); g.fill(); g.beginPath(); g.roundRect(-s * 0.22, -s * 0.2, s * 0.38, s * 0.2, s * 0.06); g.fill(); g.lineWidth = s * 0.08; poly([[0.12, -0.12], [0.44, -0.2]], false); break;
    default: icon(g, 'tech', 0, 0, s);
  }
  g.restore();
}
