// Animals and monsters (original vector art, units = tiles, origin at the feet).
// frame: 0-3 walk cycle, 4 idle/graze, 5-6 attack.
import type { Ctx } from '../core/platform.js';
import { shade } from '../core/math.js';

const shadow = (g: Ctx, w: number) => { g.fillStyle = 'rgba(20,30,20,0.28)'; g.beginPath(); g.ellipse(0, 0.01, w, w * 0.32, 0, 0, 7); g.fill(); };
const legs = (g: Ctx, xs: number[], top: number, frame: number, col: string, w = 0.035) => {
  g.strokeStyle = col; g.lineWidth = w; g.lineCap = 'round';
  xs.forEach((x, i) => { const sw = frame < 4 ? Math.sin(frame / 4 * Math.PI * 2 + (i % 2) * Math.PI) * 0.04 : 0; g.beginPath(); g.moveTo(x, top); g.lineTo(x + sw, 0); g.stroke(); });
};

export function drawSheep(g: Ctx, frame: number, v: number) {
  shadow(g, 0.16);
  legs(g, [-0.08, -0.03, 0.05, 0.1], -0.08, frame, '#3b3330');
  const wool = v > 0.8 ? '#4a403a' : '#f3efe6', graze = frame === 4;
  g.fillStyle = wool; for (const [x, y, r] of [[-0.06, -0.14, 0.07], [0.02, -0.16, 0.08], [0.08, -0.13, 0.065], [-0.01, -0.11, 0.07]]) { g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); }
  g.fillStyle = shade(wool, 0.85); g.beginPath(); g.arc(0.05, -0.1, 0.055, 0, 7); g.fill();
  g.fillStyle = '#3b3330'; g.beginPath(); g.ellipse(0.15, graze ? -0.06 : -0.15, 0.045, 0.035, 0.3, 0, 7); g.fill();
}

export function drawDeer(g: Ctx, frame: number, v: number) {
  shadow(g, 0.17);
  const fur = '#9b6a3f', graze = frame === 4;
  legs(g, [-0.1, -0.05, 0.06, 0.11], -0.12, frame, shade(fur, 0.7), 0.03);
  g.fillStyle = fur; g.beginPath(); g.ellipse(0, -0.17, 0.15, 0.065, 0, 0, 7); g.fill();
  g.fillStyle = '#f0e2cc'; g.beginPath(); g.arc(-0.14, -0.18, 0.025, 0, 7); g.fill();
  const hx = 0.17, hy = graze ? -0.07 : -0.3;
  g.strokeStyle = fur; g.lineWidth = 0.05; g.beginPath(); g.moveTo(0.1, -0.2); g.lineTo(hx, hy + 0.03); g.stroke();
  g.fillStyle = fur; g.beginPath(); g.ellipse(hx + 0.02, hy, 0.045, 0.03, 0.4, 0, 7); g.fill();
  if (v > 0.45) { g.strokeStyle = '#d9c39a'; g.lineWidth = 0.014; g.beginPath(); g.moveTo(hx, hy - 0.02); g.lineTo(hx - 0.04, hy - 0.12); g.lineTo(hx - 0.08, hy - 0.14); g.moveTo(hx - 0.04, hy - 0.12); g.lineTo(hx - 0.02, hy - 0.17); g.moveTo(hx + 0.02, hy - 0.02); g.lineTo(hx + 0.05, hy - 0.12); g.lineTo(hx + 0.09, hy - 0.15); g.stroke(); }
}

export function drawWolf(g: Ctx, frame: number, v: number) {
  shadow(g, 0.17);
  const fur = v > 0.5 ? '#7d8088' : '#5d5f66';
  legs(g, [-0.1, -0.05, 0.06, 0.11], -0.1, frame, shade(fur, 0.7), 0.032);
  g.fillStyle = fur; g.beginPath(); g.ellipse(0, -0.15, 0.15, 0.06, 0, 0, 7); g.fill();
  g.strokeStyle = fur; g.lineWidth = 0.035; g.beginPath(); g.moveTo(-0.14, -0.16); g.quadraticCurveTo(-0.23, -0.15, -0.25, -0.08); g.stroke();
  const att = frame >= 5, hx = 0.17, hy = att ? -0.12 : -0.2;
  g.fillStyle = fur; g.beginPath(); g.moveTo(0.1, -0.2); g.lineTo(hx + 0.08, hy + 0.02); g.lineTo(hx - 0.02, hy + 0.05); g.closePath(); g.fill();
  g.beginPath(); g.arc(hx, hy, 0.05, 0, 7); g.fill();
  g.beginPath(); g.moveTo(hx - 0.03, hy - 0.03); g.lineTo(hx - 0.02, hy - 0.1); g.lineTo(hx + 0.02, hy - 0.04); g.fill();
  g.fillStyle = '#ffd34a'; g.beginPath(); g.arc(hx + 0.02, hy - 0.01, 0.009, 0, 7); g.fill();
}

/** Dragon (side view, flying). frame 0-7 wing cycle; breath handled by the scene. */
export function drawDragon(g: Ctx, frame: number, col = '#3d8f4f') {
  const flap = Math.sin(frame / 8 * Math.PI * 2), belly = '#e8c66a', dark = shade(col, 0.65);
  // far wing
  g.fillStyle = dark; g.beginPath(); g.moveTo(-0.1, -0.05); g.lineTo(-0.35, -0.45 - flap * 0.35); g.lineTo(0.15, -0.5 - flap * 0.3); g.lineTo(0.2, -0.05); g.closePath(); g.fill();
  // tail
  g.strokeStyle = col; g.lineWidth = 0.09; g.lineCap = 'round'; g.beginPath(); g.moveTo(-0.3, 0); g.quadraticCurveTo(-0.65, 0.05 + flap * 0.05, -0.85, -0.1); g.stroke();
  g.fillStyle = dark; g.beginPath(); g.moveTo(-0.85, -0.1); g.lineTo(-1.0, -0.2); g.lineTo(-0.95, -0.02); g.closePath(); g.fill();
  // body + belly
  g.fillStyle = col; g.beginPath(); g.ellipse(0, 0, 0.38, 0.15, -0.05, 0, 7); g.fill();
  g.fillStyle = belly; g.beginPath(); g.ellipse(0.03, 0.07, 0.3, 0.06, -0.05, 0, Math.PI); g.fill();
  // spikes
  g.fillStyle = dark; for (let i = 0; i < 6; i++) { const x = -0.3 + i * 0.11; g.beginPath(); g.moveTo(x, -0.12); g.lineTo(x + 0.04, -0.21); g.lineTo(x + 0.08, -0.12); g.fill(); }
  // legs
  g.strokeStyle = dark; g.lineWidth = 0.05; g.beginPath(); g.moveTo(-0.15, 0.1); g.lineTo(-0.2, 0.22); g.moveTo(0.15, 0.1); g.lineTo(0.12, 0.22); g.stroke();
  // neck + head
  g.strokeStyle = col; g.lineWidth = 0.1; g.beginPath(); g.moveTo(0.3, -0.05); g.quadraticCurveTo(0.45, -0.2, 0.55, -0.18); g.stroke();
  g.fillStyle = col; g.beginPath(); g.ellipse(0.6, -0.18, 0.12, 0.07, 0.15, 0, 7); g.fill();
  g.fillStyle = dark; g.beginPath(); g.moveTo(0.55, -0.24); g.lineTo(0.48, -0.36); g.lineTo(0.6, -0.25); g.fill();
  g.fillStyle = '#ffdf3a'; g.beginPath(); g.arc(0.62, -0.2, 0.018, 0, 7); g.fill();
  // near wing
  g.fillStyle = col; g.beginPath(); g.moveTo(-0.05, -0.05); g.lineTo(-0.2, -0.55 - flap * 0.45); g.lineTo(0.05, -0.42 - flap * 0.4); g.lineTo(0.28, -0.6 - flap * 0.35); g.lineTo(0.25, -0.05); g.closePath(); g.fill();
  g.strokeStyle = dark; g.lineWidth = 0.02; g.beginPath(); g.moveTo(0.1, -0.05); g.lineTo(-0.2, -0.55 - flap * 0.45); g.moveTo(0.1, -0.05); g.lineTo(0.05, -0.42 - flap * 0.4); g.moveTo(0.1, -0.05); g.lineTo(0.28, -0.6 - flap * 0.35); g.stroke();
}

/** Titan crab (walks out of the sea). */
export function drawCrab(g: Ctx, frame: number) {
  const shell = '#d4512f', dark = '#8f2f1a', step = frame < 4 ? Math.sin(frame / 4 * Math.PI * 2) * 0.05 : 0, pinch = frame >= 5 ? (frame === 5 ? 0.25 : -0.1) : 0;
  g.fillStyle = 'rgba(20,30,20,0.3)'; g.beginPath(); g.ellipse(0, 0.02, 0.65, 0.2, 0, 0, 7); g.fill();
  g.strokeStyle = dark; g.lineWidth = 0.06; g.lineCap = 'round';
  for (let i = 0; i < 4; i++) for (const sd of [-1, 1]) { const x = sd * (0.25 + i * 0.07), s2 = (i % 2 ? step : -step) * sd; g.beginPath(); g.moveTo(sd * 0.2, -0.25); g.lineTo(x + sd * 0.18, -0.35 + i * 0.02); g.lineTo(x + sd * 0.28 + s2, 0); g.stroke(); }
  g.fillStyle = shell; g.beginPath(); g.ellipse(0, -0.32, 0.42, 0.2, 0, 0, 7); g.fill();
  g.fillStyle = shade(shell, 1.2); g.beginPath(); g.ellipse(-0.08, -0.38, 0.25, 0.09, 0, 0, 7); g.fill();
  for (const sd of [-1, 1]) { // claws
    g.strokeStyle = shell; g.lineWidth = 0.08; g.beginPath(); g.moveTo(sd * 0.3, -0.35); g.lineTo(sd * 0.52, -0.55 - pinch * 0.3); g.stroke();
    g.fillStyle = shell; g.beginPath(); g.ellipse(sd * 0.6, -0.65 - pinch * 0.3, 0.14, 0.09, sd * 0.6, 0, 7); g.fill();
    g.fillStyle = dark; g.beginPath(); g.moveTo(sd * 0.62, -0.7 - pinch * 0.3); g.lineTo(sd * (0.78 + pinch * 0.2), -0.8); g.lineTo(sd * 0.7, -0.65 - pinch * 0.3); g.fill();
  }
  for (const sd of [-1, 1]) { g.strokeStyle = dark; g.lineWidth = 0.02; g.beginPath(); g.moveTo(sd * 0.08, -0.45); g.lineTo(sd * 0.1, -0.56); g.stroke(); g.fillStyle = '#111'; g.beginPath(); g.arc(sd * 0.1, -0.57, 0.03, 0, 7); g.fill(); }
}

/** One coil/arc of the sea serpent (drawn several times by the scene), plus the head. */
export function drawSerpentHead(g: Ctx, open: number) {
  const col = '#2f7f8f', dark = shade(col, 0.65);
  g.fillStyle = col; g.beginPath(); g.ellipse(0, -0.5, 0.11, 0.5, 0.15, 0, 7); g.fill();
  g.beginPath(); g.ellipse(0.12, -0.98, 0.2, 0.1, 0.2, 0, 7); g.fill();
  g.fillStyle = dark; g.beginPath(); g.moveTo(0.05, -1.05); g.lineTo(-0.1, -1.25); g.lineTo(0.12, -1.06); g.fill();
  g.fillStyle = '#c23b3b'; g.beginPath(); g.moveTo(0.2, -0.95); g.lineTo(0.36, -0.95 + open * 0.1); g.lineTo(0.2, -0.9); g.fill();
  g.fillStyle = '#ffe36a'; g.beginPath(); g.arc(0.15, -1.01, 0.022, 0, 7); g.fill();
  g.fillStyle = 'rgba(255,255,255,0.6)'; g.beginPath(); g.ellipse(0, 0, 0.22, 0.06, 0, 0, 7); g.fill();
}
export function drawSerpentCoil(g: Ctx) {
  const col = '#2f7f8f';
  g.strokeStyle = col; g.lineWidth = 0.18; g.lineCap = 'round'; g.beginPath(); g.arc(0, 0, 0.28, Math.PI * 1.05, Math.PI * 1.95); g.stroke();
  g.strokeStyle = shade(col, 1.35); g.lineWidth = 0.05; g.beginPath(); g.arc(0, -0.03, 0.28, Math.PI * 1.2, Math.PI * 1.7); g.stroke();
  g.fillStyle = 'rgba(255,255,255,0.55)'; for (const sd of [-1, 1]) { g.beginPath(); g.ellipse(sd * 0.28, 0, 0.1, 0.035, 0, 0, 7); g.fill(); }
}
