// Backgrounds ("sets") for the close-up town Shorts. World units like the characters
// (adult = 1.7). Ground line at y = 0; x grows to the right. Everything procedural and
// deterministic, so any set can be extended sideways for camera pans.
import type { Ctx } from '../core/platform.js';
import { FONT_TITLE, FONT_UI } from '../core/platform.js';
import { shade, mix } from '../core/math.js';
import { hash01 } from '../core/rng.js';

const OUT = '#2a2230';
export interface SetOpts { door?: number; sign?: string; signs?: string[]; board?: string[]; night?: number; theme?: string; seed?: number; wall?: string }
export interface View { x0: number; x1: number; y0: number; y1: number; zoom: number }

const outlined = (g: Ctx, col: string, lw = 0.025) => { g.fillStyle = col; g.fill(); g.strokeStyle = OUT; g.lineWidth = lw; g.stroke(); };

export function sky(g: Ctx, v: View, top = '#7ec8ef', bottom = '#d8f0fb', t = 0, seed = 1) {
  const gr = g.createLinearGradient(0, v.y0, 0, 0); gr.addColorStop(0, top); gr.addColorStop(1, bottom);
  g.fillStyle = gr; g.fillRect(v.x0 - 1, v.y0 - 1, v.x1 - v.x0 + 2, -v.y0 + 1.2);
  // clouds (slow drift, parallax 0.3)
  for (let i = -3; i < 12; i++) {
    const cx = i * 3.1 + (t * 0.05) + v.x0 * 0.7, cy = -4.2 - hash01(seed, i) * 2.5;
    g.fillStyle = 'rgba(255,255,255,0.92)';
    for (const [dx, dy, r] of [[0, 0, 0.45], [0.45, 0.1, 0.35], [-0.45, 0.12, 0.32], [0.2, -0.22, 0.32]]) { g.beginPath(); g.arc(cx + dx, cy + dy, r, 0, 7); g.fill(); }
  }
}

const SHOPS = ['QUANTUM BAKERY', 'BRAIN GYM', 'LIBRARY', 'ROCKET REPAIRS', 'THINK TANK CAFE', 'GENIUS SCHOOL', 'PHYSICS FOR PETS', 'MATH & MUFFINS', 'INVENTIONS', 'TOWN HALL'];
const WALLS = ['#f2c9a0', '#a9d1e8', '#f5e3a3', '#d9b8e0', '#b8e0c2', '#f2a99b', '#e8e0d0', '#c9d6f2'];

function facade(g: Ctx, x: number, w: number, h: number, seed: number, sign: string | null, night: number) {
  const wall = WALLS[Math.floor(hash01(seed, 1) * WALLS.length)], roof = ['#b5523b', '#5a6b8c', '#3f7a5a', '#8c5a3b'][Math.floor(hash01(seed, 2) * 4)];
  g.beginPath(); g.rect(x, -h, w, h); outlined(g, wall);
  // roof / cornice
  g.beginPath(); g.moveTo(x - 0.12, -h); g.lineTo(x + w * 0.5, -h - 0.9 * (hash01(seed, 3) < 0.5 ? 1 : 0.15)); g.lineTo(x + w + 0.12, -h); g.closePath(); outlined(g, roof);
  // windows: 2 floors
  const cols = w > 2 ? 3 : 2;
  for (let f = 0; f < 2; f++) for (let c = 0; c < cols; c++) {
    const wx = x + (c + 0.5) * w / cols - 0.22, wy = -h + 0.45 + f * 1.15;
    if (f === 1 && c === Math.floor(cols / 2)) continue;
    g.beginPath(); g.roundRect(wx, wy, 0.44, 0.6, 0.06); outlined(g, night > 0.5 && hash01(seed, f, c) < 0.7 ? '#ffd982' : '#9fd3ee');
    g.strokeStyle = '#ffffff'; g.lineWidth = 0.03; g.beginPath(); g.moveTo(wx + 0.22, wy + 0.04); g.lineTo(wx + 0.22, wy + 0.56); g.moveTo(wx + 0.04, wy + 0.3); g.lineTo(wx + 0.4, wy + 0.3); g.stroke();
    g.fillStyle = shade(wall, 0.8); g.fillRect(wx - 0.05, wy + 0.6, 0.54, 0.07);
  }
  // door
  const dx = x + w / 2 - 0.3;
  g.beginPath(); g.roundRect(dx, -1.15, 0.6, 1.15, [0.3, 0.3, 0, 0]); outlined(g, shade(roof, 0.9));
  g.fillStyle = '#ffd34a'; g.beginPath(); g.arc(dx + 0.48, -0.55, 0.04, 0, 7); g.fill();
  // shop sign + awning
  if (sign) {
    const sw = Math.min(w - 0.3, 0.25 + sign.length * 0.14);
    g.beginPath(); g.roundRect(x + w / 2 - sw / 2, -1.75, sw, 0.38, 0.06); outlined(g, '#fff8e8');
    g.fillStyle = OUT; g.font = `0.2px ${FONT_TITLE}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(sign, x + w / 2, -1.55, sw - 0.12);
    const aw = roof; for (let i = 0; i < 6; i++) { g.beginPath(); g.rect(x + 0.1 + i * (w - 0.2) / 6, -1.32, (w - 0.2) / 6, 0.22); outlined(g, i % 2 ? '#ffffff' : aw, 0.015); }
  }
}

function lamp(g: Ctx, x: number, night: number) {
  g.beginPath(); g.rect(x - 0.035, -2.3, 0.07, 2.3); outlined(g, '#3c4450');
  g.beginPath(); g.roundRect(x - 0.15, -2.55, 0.3, 0.3, 0.06); outlined(g, night > 0.5 ? '#ffe9a6' : '#d9eef7');
}
function bush(g: Ctx, x: number, s = 1) { g.fillStyle = '#5aa64a'; for (const [dx, dy, r] of [[0, -0.2, 0.3], [0.3, -0.15, 0.25], [-0.3, -0.15, 0.25]]) { g.beginPath(); g.arc(x + dx * s, dy * s, r * s, 0, 7); outlined(g, '#5aa64a', 0.02); } }
function tree(g: Ctx, x: number, s = 1, col = '#4f9a45') {
  g.beginPath(); g.rect(x - 0.08 * s, -1.3 * s, 0.16 * s, 1.3 * s); outlined(g, '#8a5a3a');
  for (const [dx, dy, r] of [[0, -1.9, 0.6], [-0.45, -1.45, 0.45], [0.45, -1.45, 0.45], [0, -1.35, 0.5]]) { g.beginPath(); g.arc(x + dx * s, dy * s, r * s, 0, 7); outlined(g, col, 0.025); }
}

/** Draw a set in world coordinates (the caller has set the camera transform). */
export function drawSet(g: Ctx, name: string, v: View, t: number, o: SetOpts = {}) {
  const seed = o.seed ?? 7, night = o.night ?? 0;
  switch (name) {
    case 'street': default: {
      sky(g, v, night > 0.5 ? '#1c2350' : '#7ec8ef', night > 0.5 ? '#4b4f86' : '#d8f0fb', t, seed);
      // far rooftops (parallax)
      g.save(); g.translate(v.x0 * 0.4, 0);
      for (let i = -6; i < 20; i++) { const x = i * 1.6, h = 3.6 + hash01(seed, i, 5) * 1.6; g.fillStyle = mix('#b6d4e6', '#8fb3cc', hash01(i, 6)); g.fillRect(x, -h - 1, 1.5, h); }
      g.restore();
      const i0 = Math.floor(v.x0 / 2.6) - 1, i1 = Math.ceil(v.x1 / 2.6) + 1;
      for (let i = i0; i <= i1; i++) { const w = 2.5, h = 3.1 + hash01(seed, i, 7) * 0.8; const signs = o.signs ?? SHOPS; facade(g, i * 2.6, w, h, seed * 31 + i, hash01(seed, i, 8) < 0.7 ? signs[((i % signs.length) + signs.length) % signs.length] : null, night); }
      for (let i = i0; i <= i1; i++) { if (((i % 2) + 2) % 2) lamp(g, i * 2.6 - 0.05, night); else bush(g, i * 2.6 - 0.05, 0.8); }
      // sidewalk + road
      g.fillStyle = '#d9d2c5'; g.fillRect(v.x0 - 1, 0, v.x1 - v.x0 + 2, 0.7);
      g.strokeStyle = 'rgba(0,0,0,0.12)'; g.lineWidth = 0.02; for (let x = Math.floor(v.x0); x < v.x1 + 1; x += 0.8) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x - 0.2, 0.7); g.stroke(); }
      g.fillStyle = '#a69d8f'; g.fillRect(v.x0 - 1, 0.7, v.x1 - v.x0 + 2, 0.1);
      g.fillStyle = '#4f535c'; g.fillRect(v.x0 - 1, 0.8, v.x1 - v.x0 + 2, 6);
      g.fillStyle = '#f2efe6'; for (let x = Math.floor(v.x0 / 1.2) * 1.2; x < v.x1 + 1; x += 1.2) g.fillRect(x, 1.6, 0.6, 0.08);
      break;
    }
    case 'classroom': {
      const wall = o.wall ?? '#f2e2b8';
      g.fillStyle = wall; g.fillRect(v.x0 - 1, v.y0 - 1, v.x1 - v.x0 + 2, -v.y0 + 1);
      g.fillStyle = shade(wall, 0.9); g.fillRect(v.x0 - 1, -0.9, v.x1 - v.x0 + 2, 0.9);
      g.fillStyle = shade(wall, 0.75); g.fillRect(v.x0 - 1, -0.95, v.x1 - v.x0 + 2, 0.06);
      // chalkboard
      g.beginPath(); g.rect(-2.2, -3.1, 4.4, 1.8); outlined(g, '#2f5d4a', 0.06);
      g.strokeStyle = '#9b6a3f'; g.lineWidth = 0.1; g.strokeRect(-2.2, -3.1, 4.4, 1.8);
      g.fillStyle = 'rgba(255,255,255,0.85)'; g.font = `0.2px ${FONT_UI}`; g.textAlign = 'left'; g.textBaseline = 'middle';
      (o.board ?? ['E = mc²      a² + b² = c²', 'x = (-b ± (b² - 4ac)^½) / 2a', 'P = NP  (solved by Timmy, age 6)']).forEach((l, i) => g.fillText(l, -2.0, -2.75 + i * 0.45, 4.0));
      // windows + clock
      for (const x of [-4.6, 3.4]) { g.beginPath(); g.rect(x, -3.3, 1.3, 1.6); outlined(g, '#a9daf2'); g.strokeStyle = '#fff'; g.lineWidth = 0.05; g.beginPath(); g.moveTo(x + 0.65, -3.3); g.lineTo(x + 0.65, -1.7); g.moveTo(x, -2.5); g.lineTo(x + 1.3, -2.5); g.stroke(); }
      g.beginPath(); g.arc(2.8, -3.6, 0.25, 0, 7); outlined(g, '#fff'); g.strokeStyle = OUT; g.lineWidth = 0.025; g.beginPath(); g.moveTo(2.8, -3.6); g.lineTo(2.8 + Math.sin(t) * 0.15, -3.6 - Math.cos(t) * 0.15); g.moveTo(2.8, -3.6); g.lineTo(2.9, -3.55); g.stroke();
      g.fillStyle = '#c9a27a'; g.fillRect(v.x0 - 1, 0, v.x1 - v.x0 + 2, 6);
      g.strokeStyle = 'rgba(0,0,0,0.1)'; g.lineWidth = 0.02; for (let y = 0.2; y < 6; y += 0.3) { g.beginPath(); g.moveTo(v.x0 - 1, y); g.lineTo(v.x1 + 1, y); g.stroke(); }
      break;
    }
    case 'park': {
      sky(g, v, '#7ec8ef', '#e3f5fb', t, seed);
      g.fillStyle = '#9fd18a'; g.beginPath(); g.moveTo(v.x0 - 2, -0.4); for (let x = v.x0 - 2; x < v.x1 + 2; x += 0.5) g.lineTo(x, -0.9 - Math.sin(x * 0.4 + seed) * 0.5); g.lineTo(v.x1 + 2, 0); g.lineTo(v.x0 - 2, 0); g.fill();
      for (let i = Math.floor(v.x0 / 3) - 1; i < v.x1 / 3 + 1; i++) tree(g, i * 3 + hash01(seed, i) * 1.2, 1 + hash01(i, 2) * 0.3, mix('#4f9a45', '#6fb04f', hash01(i, 3)));
      g.fillStyle = '#7cc160'; g.fillRect(v.x0 - 1, 0, v.x1 - v.x0 + 2, 6);
      g.fillStyle = '#e6d3a8'; g.fillRect(v.x0 - 1, 0.25, v.x1 - v.x0 + 2, 0.45);
      break;
    }
    case 'gate': {
      sky(g, v, '#7ec8ef', '#e3f5fb', t, seed);
      // town wall
      g.beginPath(); g.rect(v.x0 - 1, -4.2, v.x1 - v.x0 + 2, 4.2); outlined(g, '#b9b2a6', 0.03);
      g.strokeStyle = 'rgba(60,50,40,0.25)'; g.lineWidth = 0.025;
      for (let y = -4.2; y < 0; y += 0.45) for (let x = Math.floor(v.x0) - 1 + ((y / 0.45) % 2 ? 0.4 : 0); x < v.x1 + 1; x += 0.8) g.strokeRect(x, y, 0.8, 0.45);
      for (let x = Math.floor(v.x0) - 1; x < v.x1 + 1; x += 0.9) { g.beginPath(); g.rect(x, -4.65, 0.5, 0.45); outlined(g, '#b9b2a6', 0.03); }
      // the huge door (opens outwards towards the viewer = gets narrower)
      const open = o.door ?? 0, dw = 1.5;
      g.beginPath(); g.roundRect(-dw - 0.15, -3.9, dw * 2 + 0.3, 3.9, [1.6, 1.6, 0, 0]); outlined(g, '#5a4636', 0.04);
      g.fillStyle = '#fff6d6'; g.globalAlpha = Math.min(1, open * 1.5); g.beginPath(); g.roundRect(-dw, -3.75, dw * 2, 3.75, [1.5, 1.5, 0, 0]); g.fill(); g.globalAlpha = 1;
      for (const sd of [-1, 1]) {
        const w = dw * (1 - open * 0.85);
        g.save(); g.beginPath(); g.roundRect(-dw, -3.75, dw * 2, 3.75, [1.5, 1.5, 0, 0]); g.clip();
        g.beginPath(); g.rect(sd < 0 ? -dw : dw - w, -3.75, w, 3.75); outlined(g, '#9b6a3f', 0.035);
        g.strokeStyle = 'rgba(60,35,20,0.35)'; g.lineWidth = 0.03; for (let k = 1; k < 5; k++) { const xx = (sd < 0 ? -dw : dw - w) + w * k / 5; g.beginPath(); g.moveTo(xx, -3.75); g.lineTo(xx, 0); g.stroke(); }
        g.fillStyle = '#4a4f57'; g.fillRect(sd < 0 ? -dw : dw - w, -3.0, w, 0.12); g.fillRect(sd < 0 ? -dw : dw - w, -0.9, w, 0.12);
        g.restore();
        g.beginPath(); g.arc(sd * (dw - w) * 0.98 + (sd < 0 ? -0.15 : 0.15) * (1 - open), -1.5, 0.09, 0, 7); outlined(g, '#ffd34a');
      }
      if (o.sign) { g.beginPath(); g.roundRect(-0.55, -2.3, 1.1, 0.5, 0.06); outlined(g, '#fff8e8', 0.03); g.fillStyle = '#c23b3b'; g.font = `0.34px ${FONT_TITLE}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(o.sign, 0, -2.04); }
      g.fillStyle = '#c9b48f'; g.fillRect(v.x0 - 1, 0, v.x1 - v.x0 + 2, 6);
      g.fillStyle = 'rgba(0,0,0,0.08)'; for (let x = Math.floor(v.x0); x < v.x1 + 1; x += 0.6) g.fillRect(x, 0.2 + hash01(x * 10 | 0, 1) * 1.5, 0.25, 0.08);
      break;
    }
    case 'plaza': {
      drawSet(g, 'street', v, t, { ...o, signs: o.signs ?? ['TOWN HALL', 'PARTY TIME', 'BAKERY', 'LIBRARY'] });
      // bunting
      for (let k = -1; k < 2; k++) {
        const y0 = -3.0 - k * 0.3; g.strokeStyle = '#6b5a4a'; g.lineWidth = 0.02; g.beginPath(); g.moveTo(v.x0 - 1, y0); g.quadraticCurveTo((v.x0 + v.x1) / 2, y0 + 0.6, v.x1 + 1, y0); g.stroke();
        for (let i = 0; i < 18; i++) { const u = i / 17, x = v.x0 - 1 + (v.x1 - v.x0 + 2) * u, y = y0 + 0.6 * 4 * u * (1 - u) * 0.5 + 0.02; g.fillStyle = ['#e2483d', '#ffd34a', '#4f7ad6', '#5aa67a'][(i + k) % 4]; g.beginPath(); g.moveTo(x - 0.1, y); g.lineTo(x + 0.1, y); g.lineTo(x, y + 0.25); g.closePath(); g.fill(); }
      }
      break;
    }
    case 'home': {
      const wall = o.wall ?? '#cfe3d6';
      g.fillStyle = wall; g.fillRect(v.x0 - 1, v.y0 - 1, v.x1 - v.x0 + 2, -v.y0 + 1);
      for (let x = Math.floor(v.x0) - 1; x < v.x1 + 1; x += 0.5) { g.fillStyle = shade(wall, x % 1 === 0 ? 0.96 : 1); g.fillRect(x, v.y0 - 1, 0.5, -v.y0 + 1); }
      g.beginPath(); g.rect(-1.0, -3.2, 1.6, 1.3); outlined(g, '#a9daf2'); // window
      g.beginPath(); g.rect(1.4, -2.9, 0.9, 0.7); outlined(g, '#f5e3a3'); g.beginPath(); g.arc(1.85, -2.55, 0.2, 0, 7); outlined(g, '#e2a33d'); // picture
      g.fillStyle = '#b07a52'; g.fillRect(v.x0 - 1, 0, v.x1 - v.x0 + 2, 6);
      // kitchen counter
      g.beginPath(); g.rect(-3.6, -1.0, 2.2, 1.0); outlined(g, '#e7e2d6'); g.beginPath(); g.rect(-3.7, -1.1, 2.4, 0.12); outlined(g, '#9b8f80');
      break;
    }
  }
}
