// HUD: year, civilization cards, comparison bar, toasts, titles and captions.
// Layout adapts to long (16:9) and Short (9:16) formats; Shorts keep clear of
// YouTube's overlay zones (bottom ~300px and right edge).
import type { Ctx } from '../core/platform.js';
import { FONT_TITLE, FONT_UI, FONT_UI_M } from '../core/platform.js';
import type { Chronicle, LogEv, Stat } from '../sim/sim.js';
import type { Episode, FormatId } from '../config/schema.js';
import { clamp, easeOut, easeOutBack, shade, smooth } from '../core/math.js';
import { eraName } from '../sim/catalog.js';

export const fmt = (n: number) => {
  const a = Math.abs(n);
  if (a >= 1e9) return (n / 1e9).toFixed(a >= 1e10 ? 0 : 1) + 'B';
  if (a >= 1e6) return (n / 1e6).toFixed(a >= 1e7 ? 0 : 1) + 'M';
  if (a >= 1e4) return (n / 1e3).toFixed(a >= 1e5 ? 0 : 1) + 'K';
  return Math.round(n).toLocaleString('en-US');
};

const PANEL = 'rgba(16,24,42,0.80)';
const TOAST_KINDS = new Set(['era', 'tech', 'trade', 'crisis', 'boom', 'disaster', 'spawn', 'bridge', 'build', 'resources']);
const TOAST_TIME = 3.6;
/** Vector icons (fonts lack these glyphs). Drawn centred at (x, y), size s. */
function icon(g: Ctx, kind: string, x: number, y: number, s: number) {
  g.save(); g.translate(x, y); g.fillStyle = '#fff'; g.strokeStyle = '#fff'; g.lineWidth = s * 0.14; g.lineCap = 'round'; g.lineJoin = 'round';
  const star = (r: number) => { g.beginPath(); for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, rr = i % 2 ? r * 0.45 : r; g.lineTo(Math.cos(a) * rr, Math.sin(a) * rr); } g.closePath(); g.fill(); };
  const tri = (up: boolean) => { g.beginPath(); g.moveTo(-s * 0.36, up ? s * 0.22 : -s * 0.22); g.lineTo(s * 0.36, up ? s * 0.22 : -s * 0.22); g.lineTo(0, up ? -s * 0.32 : s * 0.32); g.closePath(); g.fill(); };
  switch (kind) {
    case 'era': star(s * 0.42); break;
    case 'tech': { g.beginPath(); for (let i = 0; i < 16; i++) { const a = i / 16 * Math.PI * 2, r = i % 2 ? s * 0.28 : s * 0.4; g.lineTo(Math.cos(a) * r, Math.sin(a) * r); } g.closePath(); g.fill(); g.fillStyle = 'rgba(0,0,0,0.35)'; g.beginPath(); g.arc(0, 0, s * 0.12, 0, 7); g.fill(); break; }
    case 'trade': case 'bridge': { g.beginPath(); g.moveTo(-s * 0.35, -s * 0.12); g.lineTo(s * 0.3, -s * 0.12); g.moveTo(s * 0.15, -s * 0.27); g.lineTo(s * 0.32, -s * 0.12); g.lineTo(s * 0.15, s * 0.03); g.moveTo(s * 0.35, s * 0.16); g.lineTo(-s * 0.3, s * 0.16); g.moveTo(-s * 0.15, s * 0.01); g.lineTo(-s * 0.32, s * 0.16); g.lineTo(-s * 0.15, s * 0.31); g.stroke(); break; }
    case 'crisis': tri(false); break;
    case 'boom': tri(true); break;
    case 'disaster': { g.fillRect(-s * 0.07, -s * 0.34, s * 0.14, s * 0.42); g.beginPath(); g.arc(0, s * 0.26, s * 0.08, 0, 7); g.fill(); break; }
    case 'spawn': { g.fillRect(-s * 0.32, -s * 0.07, s * 0.64, s * 0.14); g.fillRect(-s * 0.07, -s * 0.32, s * 0.14, s * 0.64); break; }
    case 'resources': coinIcon(g, 0, 0, s * 0.9); break;
    default: { g.beginPath(); g.moveTo(-s * 0.32, 0); g.lineTo(0, -s * 0.3); g.lineTo(s * 0.32, 0); g.lineTo(s * 0.32, s * 0.3); g.lineTo(-s * 0.32, s * 0.3); g.closePath(); g.fill(); }
  }
  g.restore();
}

export const STAT_LABEL: Record<string, string> = { pop: 'POPULATION', gold: 'WEALTH', science: 'TECHNOLOGY', territory: 'TERRITORY', food: 'FOOD', wood: 'WOOD', stone: 'STONE', era: 'ERA' };

function rr(g: Ctx, x: number, y: number, w: number, h: number, r: number, fill: string | CanvasGradient, stroke?: string, lw = 2) {
  g.beginPath(); g.roundRect(x, y, w, h, r); g.fillStyle = fill as any; g.fill();
  if (stroke) { g.strokeStyle = stroke; g.lineWidth = lw; g.stroke(); }
}
function panel(g: Ctx, x: number, y: number, w: number, h: number, r: number, s: number) {
  g.save(); g.shadowColor = 'rgba(0,0,0,0.35)'; g.shadowBlur = 18 * s; g.shadowOffsetY = 6 * s;
  rr(g, x, y, w, h, r, PANEL); g.restore();
  const gr = g.createLinearGradient(0, y, 0, y + h); gr.addColorStop(0, 'rgba(255,255,255,0.10)'); gr.addColorStop(0.5, 'rgba(255,255,255,0)');
  rr(g, x, y, w, h, r, gr, 'rgba(255,255,255,0.14)', 1.5 * s);
}
function text(g: Ctx, s: string, x: number, y: number, size: number, font: string, color = '#fff', align: CanvasTextAlign = 'left', stroke = 0) {
  g.font = `${size}px ${font}`; g.textAlign = align; g.textBaseline = 'middle';
  if (stroke) { g.lineJoin = 'round'; g.strokeStyle = 'rgba(10,14,28,0.95)'; g.lineWidth = stroke; g.strokeText(s, x, y); }
  g.fillStyle = color; g.fillText(s, x, y);
}
function personIcon(g: Ctx, x: number, y: number, s: number, col: string) {
  g.fillStyle = col; g.beginPath(); g.arc(x, y - s * 0.32, s * 0.22, 0, 7); g.fill();
  g.beginPath(); g.roundRect(x - s * 0.32, y - s * 0.06, s * 0.64, s * 0.46, s * 0.2); g.fill();
}
function coinIcon(g: Ctx, x: number, y: number, s: number) {
  g.fillStyle = '#c98a12'; g.beginPath(); g.arc(x, y + s * 0.04, s * 0.34, 0, 7); g.fill();
  g.fillStyle = '#ffd54a'; g.beginPath(); g.arc(x, y, s * 0.34, 0, 7); g.fill();
  g.fillStyle = '#c98a12'; g.font = `${s * 0.42}px ${FONT_TITLE}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('$', x, y + s * 0.02);
}

export class Hud {
  private s: number; private short: boolean;
  constructor(private ch: Chronicle, private ep: Episode, private W: number, private H: number, private format: FormatId) {
    this.s = Math.min(W, H) / 1080; this.short = format === 'short';
  }

  /** 0..1 visibility of a HUD element at time t (with fades). */
  vis(key: string, t: number): number {
    let on = ['year', 'civs', 'toasts', 'labels', 'territory'].includes(key), since = -10;
    for (const u of this.ep.ui!) {
      if (u.t > t) break;
      if (u.show?.includes(key) && !on) { on = true; since = u.t; }
      if (u.hide?.includes(key) && on) { on = false; since = u.t; }
    }
    const k = smooth((t - since) / 0.45);
    return on ? k : 1 - k;
  }
  compareStat(t: number): string {
    let st = 'pop'; for (const u of this.ep.ui!) { if (u.t > t) break; if (u.compare) st = u.compare; } return st;
  }

  draw(g: Ctx, t: number) {
    const { s } = this;
    const a = this.vis('year', t); if (a > 0) { g.globalAlpha = a; this.year(g, t); }
    const c = this.vis('civs', t); if (c > 0) { g.globalAlpha = c; this.cards(g, t, c); }
    const m = this.vis('compare', t); if (m > 0) { g.globalAlpha = m; this.compare(g, t, m); }
    g.globalAlpha = 1;
    if (this.vis('toasts', t) > 0) this.toasts(g, t);
    this.texts(g, t);
    void s;
  }

  private year(g: Ctx, t: number) {
    const { s, W } = this;
    const yr = Math.floor(this.ch.year(t));
    const y = this.short ? 150 * s : 34 * s, w = 300 * s, h = 92 * s, x = W / 2 - w / 2;
    panel(g, x, y, w, h, h / 2, s);
    text(g, 'YEAR', W / 2, y + 22 * s, 20 * s, FONT_UI, 'rgba(255,255,255,0.7)', 'center');
    text(g, yr.toLocaleString('en-US'), W / 2, y + 58 * s, 50 * s, FONT_TITLE, '#ffe07a', 'center');
    // speed chip: years per second right now
    const rate = (this.ch.year(t + 0.5) - this.ch.year(t - 0.5));
    if (rate > 0.5) {
      const label = `${rate >= 10 ? Math.round(rate) : rate.toFixed(1)} years / sec`;
      g.font = `${18 * s}px ${FONT_UI}`; const tw = g.measureText(label).width + 52 * s;
      rr(g, W / 2 - tw / 2, y + h + 8 * s, tw, 30 * s, 15 * s, 'rgba(16,24,42,0.65)');
      g.fillStyle = 'rgba(255,224,122,0.95)';
      for (const dx of [0, 9]) { const ax = W / 2 - tw / 2 + 12 * s + dx * s, ay = y + h + 23 * s; g.beginPath(); g.moveTo(ax, ay - 6 * s); g.lineTo(ax + 9 * s, ay); g.lineTo(ax, ay + 6 * s); g.closePath(); g.fill(); }
      text(g, label, W / 2 + 14 * s, y + h + 23 * s, 18 * s, FONT_UI, 'rgba(255,255,255,0.85)', 'center');
    }
  }

  private cards(g: Ctx, t: number, vis: number) {
    const { s, W } = this, civs = this.ch.civs;
    const n = civs.length;
    const cw = this.short ? Math.min(470, (1000 - (n - 1) * 20) / n) * s : 380 * s, ch = 132 * s;
    civs.forEach((c, i) => {
      let x: number, y: number;
      if (this.short) { const total = n * cw + (n - 1) * 20 * s; x = W / 2 - total / 2 + i * (cw + 20 * s); y = 300 * s; }
      else { const left = i % 2 === 0; x = left ? 36 * s : W - 36 * s - cw; y = 34 * s + Math.floor(i / 2) * (ch + 16 * s); }
      const slide = (1 - easeOut(vis)) * 40 * s * (i % 2 === 0 ? -1 : 1);
      x += this.short ? 0 : slide;
      panel(g, x, y, cw, ch, 22 * s, s);
      rr(g, x, y, 12 * s, ch, 6 * s, c.color);
      g.save(); g.beginPath(); g.roundRect(x, y, cw, ch, 22 * s); g.clip(); g.fillStyle = c.color; g.fillRect(x, y, 12 * s, ch); g.restore();
      const pad = 30 * s;
      text(g, c.name.toUpperCase(), x + pad, y + 30 * s, 30 * s, FONT_TITLE, '#fff');
      const era = this.ch.stat(c.idx, 'era', t);
      text(g, eraName(Math.round(era)), x + cw - 18 * s, y + 31 * s, 19 * s, FONT_UI_M, shade(c.color, 1.45), 'right');
      personIcon(g, x + pad + 10 * s, y + 76 * s, 30 * s, 'rgba(255,255,255,0.9)');
      text(g, fmt(this.ch.stat(c.idx, 'pop', t)), x + pad + 34 * s, y + 78 * s, 36 * s, FONT_TITLE, '#fff');
      coinIcon(g, x + cw * 0.62, y + 78 * s, 30 * s);
      text(g, fmt(this.ch.stat(c.idx, 'gold', t)), x + cw * 0.62 + 22 * s, y + 79 * s, 28 * s, FONT_TITLE, '#ffe07a');
      // tech progress bar towards next era
      const frac = era - Math.floor(era) || clamp(Math.log10(1 + this.ch.stat(c.idx, 'science', t)) / 6);
      rr(g, x + pad, y + 108 * s, cw - pad - 20 * s, 8 * s, 4 * s, 'rgba(255,255,255,0.15)');
      rr(g, x + pad, y + 108 * s, (cw - pad - 20 * s) * clamp(frac), 8 * s, 4 * s, c.color);
      const mood = this.ch.stat(c.idx, 'mood', t);
      if (Math.abs(mood) > 0.3) {
        const col = mood < 0 ? '#ff5a5a' : '#5ee08a', lbl = mood < 0 ? 'CRISIS' : 'BOOM';
        const pulse = 0.75 + 0.25 * Math.sin(t * 6);
        g.globalAlpha *= pulse; rr(g, x + cw - 112 * s, y + 60 * s, 96 * s, 32 * s, 16 * s, col);
        text(g, lbl, x + cw - 64 * s, y + 77 * s, 18 * s, FONT_UI, '#10182a', 'center'); g.globalAlpha /= pulse;
      }
    });
  }

  private compare(g: Ctx, t: number, vis: number) {
    const { s, W, H } = this, civs = this.ch.civs.slice(0, 2);
    if (civs.length < 2) return;
    const stat = this.compareStat(t) as Stat;
    const w = this.short ? 940 * s : 980 * s, h = 112 * s, x = W / 2 - w / 2;
    const y = (this.short ? H - 640 * s : H - 160 * s) + (1 - easeOut(vis)) * 50 * s;
    panel(g, x, y, w, h, 24 * s, s);
    text(g, STAT_LABEL[stat] ?? stat.toUpperCase(), W / 2, y + 26 * s, 22 * s, FONT_UI, 'rgba(255,255,255,0.75)', 'center');
    const va = Math.max(0, this.ch.stat(civs[0].idx, stat, t)), vb = Math.max(0, this.ch.stat(civs[1].idx, stat, t));
    const k = va + vb > 0 ? va / (va + vb) : 0.5;
    const bx = x + 150 * s, bw = w - 300 * s, by = y + 54 * s, bh = 36 * s;
    g.save(); g.beginPath(); g.roundRect(bx, by, bw, bh, bh / 2); g.clip();
    g.fillStyle = civs[1].color; g.fillRect(bx, by, bw, bh);
    g.fillStyle = civs[0].color; g.fillRect(bx, by, bw * k, bh);
    g.fillStyle = 'rgba(255,255,255,0.18)'; g.fillRect(bx, by, bw, bh * 0.4);
    g.restore();
    rr(g, bx + bw * k - 3 * s, by - 6 * s, 6 * s, bh + 12 * s, 3 * s, '#fff');
    const fv = (v: number) => stat === 'era' ? eraName(Math.round(v)).split(' ')[0] : fmt(v);
    text(g, fv(va), x + 78 * s, by + bh / 2, 34 * s, FONT_TITLE, shade(civs[0].color, 1.3), 'center');
    text(g, fv(vb), x + w - 78 * s, by + bh / 2, 34 * s, FONT_TITLE, shade(civs[1].color, 1.3), 'center');
  }

  private toasts(g: Ctx, t: number) {
    const { s, W } = this;
    const active = this.ch.log.filter(e => e.text && TOAST_KINDS.has(e.kind) && e.t <= t && t < e.t + TOAST_TIME && (e.kind !== 'build' || e.text.length > 12));
    const list = active.slice(-3).reverse();
    list.forEach((e, i) => this.toast(g, e, t - e.t, i, s, W));
  }
  private toast(g: Ctx, e: LogEv, age: number, slot: number, s: number, W: number) {
    const civ = this.ch.civs[e.civ];
    const inK = easeOutBack(clamp(age / 0.45)), outK = clamp((TOAST_TIME - age) / 0.4);
    const size = 30 * s;
    g.font = `${size}px ${FONT_UI}`; const tw = g.measureText(e.text!).width;
    const w = tw + 110 * s, h = 66 * s;
    const baseY = this.short ? 430 * s : 190 * s;
    const x = W / 2 - w / 2, y = baseY + slot * (h + 12 * s) - (1 - inK) * 30 * s;
    g.save(); g.globalAlpha = outK * clamp(age / 0.2);
    const col = e.kind === 'crisis' || e.kind === 'disaster' ? '#ff5a5a' : e.kind === 'boom' ? '#5ee08a' : civ?.color ?? '#ffe07a';
    panel(g, x, y, w, h, h / 2, s);
    g.beginPath(); g.arc(x + h / 2, y + h / 2, h / 2 - 8 * s, 0, 7); g.fillStyle = col; g.fill();
    icon(g, e.kind, x + h / 2, y + h / 2, 46 * s);
    text(g, e.text!, x + h + 12 * s, y + h / 2 + 1 * s, size, FONT_UI, '#fff');
    g.restore();
  }

  private texts(g: Ctx, t: number) {
    const { s, W, H } = this;
    for (const tx of this.ep.texts!) {
      if (tx.format && tx.format !== this.format) continue;
      const age = t - tx.t; if (age < 0 || age > tx.d) continue;
      const out = clamp((tx.d - age) / 0.35), inn = clamp(age / 0.35);
      const st = tx.style ?? 'caption';
      g.save(); g.globalAlpha = Math.min(out, inn);
      if (st === 'title' || st === 'chapter') {
        const big = st === 'title';
        const size = (big ? (this.short ? 92 : 110) : (this.short ? 70 : 78)) * s;
        const lines = wrap(g, tx.text, size, FONT_TITLE, W * (this.short ? 0.86 : 0.8));
        const sc = 0.85 + 0.15 * easeOutBack(clamp(age / 0.5));
        const cy = big ? (this.short ? H * 0.36 : H * 0.42) : (this.short ? H * 0.42 : H * 0.48);
        g.translate(W / 2, cy); g.scale(sc, sc);
        lines.forEach((l, i) => {
          const ly = (i - (lines.length - 1) / 2) * size * 1.08;
          g.save(); g.shadowColor = 'rgba(0,0,0,0.45)'; g.shadowBlur = 24 * s; g.shadowOffsetY = 8 * s;
          text(g, l, 0, ly, size, FONT_TITLE, '#ffffff', 'center', size * 0.16); g.restore();
          text(g, l, 0, ly, size, FONT_TITLE, big ? '#ffffff' : '#ffe07a', 'center');
        });
      } else if (st === 'caption' || st === 'subtitle') {
        const size = (this.short ? 58 : 54) * s;
        const lines = wrap(g, tx.text, size, FONT_UI, W * (this.short ? 0.84 : 0.7));
        const by = this.short ? H - 470 * s : H - 70 * s;
        lines.forEach((l, i) => { const ly = by - (lines.length - 1 - i) * size * 1.15; text(g, l, W / 2, ly, size, FONT_UI, '#fff', 'center', size * 0.2); });
      } else if (st === 'label') {
        text(g, tx.text, W / 2, this.short ? H * 0.6 : H * 0.75, 44 * s, FONT_UI, '#fff', 'center', 9 * s);
      }
      g.restore();
    }
  }
}

function wrap(g: Ctx, s: string, size: number, font: string, maxW: number): string[] {
  g.font = `${size}px ${font}`;
  const words = s.split(' '), out: string[] = []; let cur = '';
  for (const w of words) { const n = cur ? cur + ' ' + w : w; if (g.measureText(n).width > maxW && cur) { out.push(cur); cur = w; } else cur = n; }
  if (cur) out.push(cur); return out;
}

/** World-space civ banner (drawn above the town centre). */
export function civLabel(g: Ctx, sx: number, sy: number, name: string, color: string, pop: number, s: number, a: number) {
  if (a <= 0) return;
  g.save(); g.globalAlpha = a;
  const size = 26 * s; g.font = `${size}px ${FONT_TITLE}`;
  const label = name.toUpperCase(), tw = g.measureText(label).width;
  g.font = `${20 * s}px ${FONT_UI}`; const pw = g.measureText(fmt(pop)).width;
  const w = tw + pw + 74 * s, h = 44 * s, x = sx - w / 2, y = sy - h;
  g.shadowColor = 'rgba(0,0,0,0.35)'; g.shadowBlur = 10 * s; g.shadowOffsetY = 4 * s;
  rr(g, x, y, w, h, h / 2, color); g.shadowColor = 'transparent';
  rr(g, x, y, w, h, h / 2, 'rgba(255,255,255,0)', 'rgba(255,255,255,0.5)', 2 * s);
  g.beginPath(); g.moveTo(sx - 9 * s, y + h); g.lineTo(sx + 9 * s, y + h); g.lineTo(sx, y + h + 11 * s); g.closePath(); g.fillStyle = color; g.fill();
  text(g, label, x + 20 * s, y + h / 2 + 1 * s, size, FONT_TITLE, '#fff', 'left', 5 * s);
  rr(g, x + tw + 32 * s, y + 8 * s, pw + 30 * s, h - 16 * s, (h - 16 * s) / 2, 'rgba(0,0,0,0.25)');
  personIcon(g, x + tw + 46 * s, y + h / 2 + 2 * s, 16 * s, '#fff');
  text(g, fmt(pop), x + tw + 56 * s, y + h / 2 + 1 * s, 20 * s, FONT_UI, '#fff');
  g.restore();
}
