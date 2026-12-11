// Trees, rocks, mountains and ground decor. Drawn around the object's base point (0,0).
import type { Ctx } from '../core/platform.js';
import { shade, mix } from '../core/math.js';
import type { NatureKind } from '../world/generate.js';

const blob = (g: Ctx, x: number, y: number, r: number, base: string) => {
  const gr = g.createRadialGradient(x - r * 0.35, y - r * 0.4, r * 0.1, x, y, r * 1.05);
  gr.addColorStop(0, shade(base, 1.35)); gr.addColorStop(0.55, base); gr.addColorStop(1, shade(base, 0.62));
  g.fillStyle = gr; g.beginPath(); g.arc(x, y, r, 0, Math.PI * 2); g.fill();
};
const shadowE = (g: Ctx, x: number, y: number, rx: number, ry: number, a = 0.25) => {
  g.fillStyle = `rgba(20,40,20,${a})`; g.beginPath(); g.ellipse(x, y, rx, ry, 0, 0, Math.PI * 2); g.fill();
};

/** Bounds (tiles, relative to base point) for each kind's sprite canvas. */
export const NATURE_BOUNDS: Record<NatureKind, [number, number, number, number]> = {
  oak: [-0.6, -1.4, 0.8, 0.3], pine: [-0.5, -1.6, 0.7, 0.3], snowpine: [-0.5, -1.6, 0.7, 0.3], palm: [-0.8, -1.5, 0.8, 0.3],
  cactus: [-0.35, -0.9, 0.45, 0.2], bush: [-0.4, -0.5, 0.5, 0.2], rock: [-0.4, -0.45, 0.5, 0.2], grass: [-0.25, -0.3, 0.25, 0.08],
  flower: [-0.2, -0.2, 0.2, 0.08], mountain: [-1.6, -2.2, 1.8, 0.4], reed: [-0.25, -0.5, 0.25, 0.08],
  crystal: [-0.5, -1.3, 0.6, 0.25], candy: [-0.55, -1.4, 0.65, 0.25], deadtree: [-0.6, -1.4, 0.7, 0.25], shroom: [-0.6, -1.3, 0.7, 0.25], swamptree: [-0.7, -1.4, 0.8, 0.25],
};

export function drawNature(g: Ctx, kind: NatureKind, v: number) {
  const hue = (a: string, b: string) => mix(a, b, v);
  switch (kind) {
    case 'oak': {
      shadowE(g, 0.18, 0.02, 0.48, 0.18);
      g.fillStyle = '#7a5235'; g.fillRect(-0.05, -0.38, 0.1, 0.4);
      const c = v > 0.85 ? '#d8963a' : hue('#5cb847', '#3f9a3e');
      blob(g, -0.16, -0.55, 0.3, shade(c, 0.92)); blob(g, 0.18, -0.6, 0.3, shade(c, 0.85)); blob(g, 0, -0.85, 0.34, c);
      break;
    }
    case 'pine': case 'snowpine': {
      shadowE(g, 0.15, 0.02, 0.36, 0.14);
      g.fillStyle = '#6b4a30'; g.fillRect(-0.04, -0.2, 0.08, 0.22);
      const c = hue('#2f8a4f', '#256f45');
      for (let i = 0; i < 3; i++) {
        const y = -0.18 - i * 0.36, w = 0.42 - i * 0.1;
        g.fillStyle = shade(c, 1 + i * 0.06); g.beginPath(); g.moveTo(-w, y); g.lineTo(0, y - 0.62); g.lineTo(w, y); g.closePath(); g.fill();
        g.fillStyle = shade(c, 0.72); g.beginPath(); g.moveTo(0, y - 0.62); g.lineTo(w, y); g.lineTo(w * 0.15, y + 0.02); g.closePath(); g.fill();
        if (kind === 'snowpine') { g.fillStyle = '#f4f8fb'; g.beginPath(); g.moveTo(-w * 0.45, y - 0.34); g.lineTo(0, y - 0.62); g.lineTo(w * 0.45, y - 0.34); g.quadraticCurveTo(0, y - 0.28, -w * 0.45, y - 0.34); g.fill(); }
      }
      break;
    }
    case 'palm': {
      shadowE(g, 0.25, 0.02, 0.5, 0.16);
      g.strokeStyle = '#9a7146'; g.lineWidth = 0.09; g.lineCap = 'round';
      g.beginPath(); g.moveTo(0, 0); g.quadraticCurveTo(0.12, -0.5, 0.05, -1.0); g.stroke();
      const c = hue('#4fb34a', '#3a9441');
      for (let i = 0; i < 6; i++) {
        const a = -Math.PI / 2 + (i - 2.5) * 0.55, L = 0.55;
        g.strokeStyle = shade(c, 0.9 + (i % 2) * 0.2); g.lineWidth = 0.13;
        g.beginPath(); g.moveTo(0.05, -1.0); g.quadraticCurveTo(0.05 + Math.cos(a) * L * 0.6, -1.0 + Math.sin(a) * L * 0.6 - 0.15, 0.05 + Math.cos(a) * L, -1.0 + Math.sin(a) * L + 0.2); g.stroke();
      }
      g.fillStyle = '#6b4a2a'; g.beginPath(); g.arc(0.05, -0.98, 0.06, 0, 7); g.fill();
      break;
    }
    case 'cactus': {
      shadowE(g, 0.12, 0.02, 0.25, 0.08);
      g.strokeStyle = '#4b9a52'; g.lineCap = 'round'; g.lineWidth = 0.16;
      g.beginPath(); g.moveTo(0, 0); g.lineTo(0, -0.7); g.stroke();
      g.lineWidth = 0.1; g.beginPath(); g.moveTo(0, -0.35); g.lineTo(-0.2, -0.35); g.lineTo(-0.2, -0.55); g.moveTo(0, -0.45); g.lineTo(0.18, -0.45); g.lineTo(0.18, -0.62); g.stroke();
      break;
    }
    case 'bush': {
      shadowE(g, 0.1, 0.02, 0.3, 0.1);
      const c = hue('#5aa845', '#478f3c');
      blob(g, -0.12, -0.14, 0.16, shade(c, 0.9)); blob(g, 0.12, -0.13, 0.15, shade(c, 0.85)); blob(g, 0, -0.22, 0.17, c);
      if (v > 0.7) { g.fillStyle = '#e0484f'; for (const [x, y] of [[-0.08, -0.25], [0.07, -0.18], [0.0, -0.3]]) { g.beginPath(); g.arc(x, y, 0.03, 0, 7); g.fill(); } }
      break;
    }
    case 'rock': {
      shadowE(g, 0.1, 0.02, 0.32, 0.1);
      const c = hue('#a39b90', '#8c857c');
      g.fillStyle = shade(c, 0.75); g.beginPath(); g.moveTo(-0.3, 0); g.lineTo(-0.2, -0.28); g.lineTo(0.08, -0.36); g.lineTo(0.3, -0.12); g.lineTo(0.28, 0); g.closePath(); g.fill();
      g.fillStyle = shade(c, 1.12); g.beginPath(); g.moveTo(-0.2, -0.28); g.lineTo(0.08, -0.36); g.lineTo(0.12, -0.12); g.lineTo(-0.25, -0.1); g.closePath(); g.fill();
      break;
    }
    case 'grass': {
      g.strokeStyle = hue('#5fae45', '#4a9a3c'); g.lineWidth = 0.03; g.lineCap = 'round';
      for (let i = 0; i < 5; i++) { const x = -0.12 + i * 0.06; g.beginPath(); g.moveTo(x, 0); g.quadraticCurveTo(x, -0.12, x + (i - 2) * 0.04, -0.2 - (i % 2) * 0.06); g.stroke(); }
      break;
    }
    case 'flower': {
      const cols = ['#ffffff', '#ffd54a', '#ff7aa8', '#b98cff'];
      for (let i = 0; i < 3; i++) { g.fillStyle = cols[Math.floor(v * 4 + i) % 4]; g.beginPath(); g.arc(-0.1 + i * 0.1, -0.04 - (i % 2) * 0.06, 0.035, 0, 7); g.fill(); }
      break;
    }
    case 'reed': {
      g.strokeStyle = '#6f9a46'; g.lineWidth = 0.025;
      for (let i = 0; i < 4; i++) { const x = -0.1 + i * 0.07; g.beginPath(); g.moveTo(x, 0); g.lineTo(x + (i - 1.5) * 0.04, -0.35 - (i % 2) * 0.08); g.stroke(); }
      g.fillStyle = '#7a5530'; g.fillRect(0.0, -0.42, 0.03, 0.1);
      break;
    }
    case 'mountain': {
      shadowE(g, 0.4, 0.05, 1.55, 0.35, 0.22);
      const j = (n: number) => ((v * 997 * (n + 1)) % 1 - 0.5) * 0.25;
      const peak: [number, number] = [-0.1 + j(1), -1.9 + j(2) * 0.6];
      const L: [number, number][] = [[-1.4, 0.05], [-0.9 + j(3), -0.8 + j(4)], [-0.55, -1.15 + j(5)], peak];
      const R: [number, number][] = [peak, [0.4 + j(6), -1.25 + j(7)], [0.8, -0.75 + j(8)], [1.45, 0.05]];
      g.fillStyle = '#a69b8d'; g.beginPath(); g.moveTo(...L[0]); L.forEach(p => g.lineTo(...p)); g.lineTo(0.05, 0.1); g.closePath(); g.fill();
      g.fillStyle = '#7b7167'; g.beginPath(); g.moveTo(...peak); R.forEach(p => g.lineTo(...p)); g.lineTo(0.05, 0.1); g.closePath(); g.fill();
      // ridge line
      g.strokeStyle = 'rgba(60,50,45,0.35)'; g.lineWidth = 0.04; g.beginPath(); g.moveTo(...peak); g.lineTo(0.05, 0.1); g.stroke();
      // snow cap
      g.fillStyle = '#f5f8fb'; g.beginPath(); g.moveTo(peak[0] - 0.42, peak[1] + 0.5); g.lineTo(...peak); g.lineTo(peak[0] + 0.38, peak[1] + 0.48);
      g.lineTo(peak[0] + 0.18, peak[1] + 0.38); g.lineTo(peak[0] + 0.02, peak[1] + 0.55); g.lineTo(peak[0] - 0.18, peak[1] + 0.36); g.closePath(); g.fill();
      g.fillStyle = 'rgba(190,205,220,0.9)'; g.beginPath(); g.moveTo(...peak); g.lineTo(peak[0] + 0.38, peak[1] + 0.48); g.lineTo(peak[0] + 0.18, peak[1] + 0.38); g.lineTo(peak[0] + 0.05, peak[1] + 0.2); g.closePath(); g.fill();
      break;
    }
    case 'crystal': {
      shadowE(g, 0.05, 0.02, 0.4, 0.14);
      const cols = v > 0.5 ? ['#7fd6ff', '#c9f1ff', '#4aa8e0'] : ['#c58bff', '#ecd6ff', '#9b5be0'];
      for (const [x, h, w, a] of [[-0.18, 0.7, 0.12, -0.25], [0.15, 0.6, 0.11, 0.3], [0, 1.1, 0.15, 0.05], [0.28, 0.4, 0.08, 0.5], [-0.32, 0.38, 0.08, -0.5]] as const) {
        g.save(); g.translate(x, 0); g.rotate(a);
        g.fillStyle = cols[0]; g.beginPath(); g.moveTo(-w, 0); g.lineTo(-w, -h * 0.75); g.lineTo(0, -h); g.lineTo(w, -h * 0.75); g.lineTo(w, 0); g.closePath(); g.fill();
        g.fillStyle = cols[1]; g.beginPath(); g.moveTo(-w, -h * 0.75); g.lineTo(0, -h); g.lineTo(0, 0); g.lineTo(-w, 0); g.closePath(); g.fill();
        g.fillStyle = cols[2]; g.globalAlpha = 0.5; g.fillRect(w * 0.2, -h * 0.7, w * 0.6, h * 0.7); g.restore();
      }
      break;
    }
    case 'candy': {
      shadowE(g, 0.12, 0.02, 0.42, 0.15);
      g.fillStyle = '#fff4f7'; g.fillRect(-0.04, -0.75, 0.08, 0.78);
      g.strokeStyle = '#ff5c8a'; g.lineWidth = 0.035; for (let i = 0; i < 5; i++) { g.beginPath(); g.moveTo(-0.04, -0.1 - i * 0.14); g.lineTo(0.04, -0.17 - i * 0.14); g.stroke(); }
      const col = hue('#ff8fc2', '#9ee6ff');
      g.fillStyle = col; g.beginPath(); g.arc(0, -1.0, 0.36, 0, 7); g.fill();
      g.strokeStyle = '#ffffff'; g.lineWidth = 0.06; g.beginPath(); for (let a = 0; a < 12; a += 0.2) { const r = 0.02 + a * 0.027; g.lineTo(Math.cos(a) * r, -1.0 + Math.sin(a) * r); } g.stroke();
      break;
    }
    case 'deadtree': {
      shadowE(g, 0.15, 0.02, 0.4, 0.14);
      g.strokeStyle = '#3b2a3f'; g.lineCap = 'round'; g.lineWidth = 0.09; g.beginPath(); g.moveTo(0, 0); g.lineTo(0.02, -0.75); g.stroke();
      g.lineWidth = 0.05; g.beginPath(); g.moveTo(0.01, -0.45); g.lineTo(-0.3, -0.85); g.moveTo(0.02, -0.6); g.lineTo(0.3, -1.0); g.moveTo(0.02, -0.75); g.lineTo(-0.05, -1.15); g.moveTo(-0.15, -0.65); g.lineTo(-0.35, -0.6); g.stroke();
      g.fillStyle = 'rgba(170,90,220,0.7)'; for (const [x, y] of [[-0.3, -0.85], [0.3, -1.0], [-0.05, -1.15]]) { g.beginPath(); g.arc(x, y, 0.05, 0, 7); g.fill(); }
      break;
    }
    case 'shroom': {
      shadowE(g, 0.12, 0.02, 0.45, 0.16);
      g.fillStyle = '#efe6d6'; g.beginPath(); g.moveTo(-0.08, 0); g.quadraticCurveTo(-0.04, -0.45, -0.07, -0.7); g.lineTo(0.07, -0.7); g.quadraticCurveTo(0.04, -0.45, 0.08, 0); g.closePath(); g.fill();
      const cap = hue('#d9443f', '#7a5bd6');
      g.fillStyle = cap; g.beginPath(); g.ellipse(0, -0.75, 0.48, 0.28, 0, Math.PI, 0); g.fill(); g.beginPath(); g.ellipse(0, -0.75, 0.48, 0.08, 0, 0, Math.PI); g.fill();
      g.fillStyle = '#fff6e8'; for (const [x, y, r] of [[-0.2, -0.85, 0.06], [0.12, -0.92, 0.07], [0.3, -0.8, 0.045], [-0.02, -0.78, 0.04]]) { g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); }
      break;
    }
    case 'swamptree': {
      shadowE(g, 0.15, 0.02, 0.5, 0.16);
      g.fillStyle = '#4a3a28'; g.beginPath(); g.moveTo(-0.14, 0); g.lineTo(-0.05, -0.5); g.lineTo(0.05, -0.5); g.lineTo(0.14, 0); g.closePath(); g.fill();
      g.fillStyle = hue('#4f6b33', '#3d5a2c'); g.beginPath(); g.ellipse(0, -0.75, 0.5, 0.3, 0, 0, 7); g.fill();
      g.strokeStyle = '#7a8f52'; g.lineWidth = 0.025; for (let i = 0; i < 7; i++) { const x = -0.38 + i * 0.13; g.beginPath(); g.moveTo(x, -0.62); g.lineTo(x + 0.02, -0.25 - (i % 3) * 0.06); g.stroke(); }
      break;
    }
  }
}
