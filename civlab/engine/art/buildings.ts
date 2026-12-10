// Building art, one function per type, styled per era (0 Stone Age .. 5 Future).
// To add a new era style: add a branch in the relevant function and a height in ZMAX.
// To add a new building type: add it to sim/catalog.ts and a function here.
import { K, P } from './draw3d.js';
import { shade, mix } from '../core/math.js';
import type { BuildingType } from '../sim/catalog.js';

const WOOD = '#9c6b43', DWOOD = '#6e4a2f', STRAW = '#e2bf62', STONE = '#b9b2a6', PLASTER = '#f1e6cf', BRICK = '#b65a3c',
  SLATE = '#56606e', GLASS = '#8fd3f0', CONC = '#d9d6cf', WHITE = '#f4f7fa', TENT = '#d9bf91';

/** Max height (tiles) per type per era — sets the sprite canvas bounds. */
export const ZMAX: Record<string, number[]> = {
  house: [0.9, 1.0, 1.1, 1.4, 2.6, 3.4],
  center: [1.6, 1.4, 2.4, 2.8, 5.6, 7.2],
  workshop: [0.8, 0.9, 1.2, 2.2, 1.6, 1.6],
  market: [0.8, 0.8, 1.0, 1.2, 1.4, 1.6],
  dock: [0.8, 0.8, 0.8, 1.6, 1.8, 1.4],
  tower: [1.6, 1.6, 1.9, 2.8, 4.4, 5.2],
  mine: [0.9, 0.9, 0.9, 1.9, 1.9, 1.6],
  farm: [0.6, 0.6, 0.6, 0.6, 0.7, 0.9],
  bridge: [1, 1, 1, 1, 1, 1],
  barracks: [1.0, 1.0, 1.3, 1.5, 1.2, 1.2],
};

export function drawBuilding(k: K, type: BuildingType, era: number, civ: string, v: number, dir?: [number, number]) {
  const f = ART[type]; if (f) f(k, Math.min(5, era), civ, v, dir);
}

const roofOf = (era: number, civ: string) => era <= 1 ? STRAW : era === 2 ? mix(civ, '#7a2e1e', 0.25) : SLATE;

const ART: Partial<Record<BuildingType, (k: K, e: number, c: string, v: number, dir?: [number, number]) => void>> = {
  house(k, e, c, v) {
    const j = (v - 0.5) * 0.12;
    if (e === 0) { // hide tent
      k.shadow(0.2, 0.3, 0.6, 0.5, 0.7);
      const cx = 0.5 + j, cy = 0.62;
      k.cone(cx, cy, 0, 0.36, 0.78, TENT);
      const g = k.g; const [ax, ay] = P(cx, cy, 0.32); g.strokeStyle = c; g.lineWidth = 0.05; g.beginPath(); g.ellipse(ax, ay + 0.02, 0.21, 0.08, 0, 0.1, Math.PI - 0.1); g.stroke();
      const [tx, ty] = P(cx, cy, 0.78); g.strokeStyle = DWOOD; g.lineWidth = 0.03; g.beginPath(); g.moveTo(tx - 0.08, ty - 0.1); g.lineTo(tx + 0.06, ty + 0.06); g.moveTo(tx + 0.08, ty - 0.1); g.lineTo(tx - 0.06, ty + 0.06); g.stroke();
      k.poly([[cx - 0.08, cy + 0.33, 0], [cx + 0.08, cy + 0.33, 0], [cx, cy + 0.3, 0.3]], '#4a3526', false);
      return;
    }
    if (e === 1) { // thatched hut
      k.shadow(0.15, 0.25, 0.7, 0.6, 0.8);
      k.box(0.18 + j, 0.3, 0, 0.64, 0.5, 0.32, WOOD);
      k.gable(0.18 + j, 0.3, 0.32, 0.64, 0.5, 0.36, STRAW, 0.08);
      k.poly([[0.42 + j, 0.8, 0], [0.56 + j, 0.8, 0], [0.56 + j, 0.8, 0.22], [0.42 + j, 0.8, 0.22]], '#4a3526', false);
      return;
    }
    if (e === 2) { // timber-framed house, roof in civ colour
      k.shadow(0.1, 0.2, 0.8, 0.7, 1);
      k.box(0.12 + j, 0.22, 0, 0.76, 0.6, 0.45, PLASTER);
      const g = k.g; g.strokeStyle = DWOOD; g.lineWidth = 0.035;
      for (const xx of [0.14, 0.5, 0.86]) { const [a, b] = P(xx + j, 0.82, 0), [cc, d] = P(xx + j, 0.82, 0.45); g.beginPath(); g.moveTo(a, b); g.lineTo(cc, d); g.stroke(); }
      k.windowsFront(0.12 + j, 0.88 + j, 0.82, 0.1, 0.4, 2, 1, '#5b7fa3');
      k.box(0.68 + j, 0.32, 0.5, 0.1, 0.1, 0.45, '#8d7e72');
      k.gable(0.12 + j, 0.22, 0.45, 0.76, 0.6, 0.34, roofOf(2, c), 0.07);
      return;
    }
    if (e === 3) { // brick townhouse, 2 floors
      k.shadow(0.08, 0.15, 0.84, 0.75, 1.3);
      k.box(0.1, 0.18, 0, 0.8, 0.68, 0.85, BRICK);
      k.windowsFront(0.1, 0.9, 0.86, 0.08, 0.82, 3, 2, '#cfe7f3', 'f');
      k.windowsSide(0.9, 0.18, 0.86, 0.08, 0.82, 2, 2, '#cfe7f3');
      k.poly([[0.42, 0.861, 0], [0.58, 0.861, 0], [0.58, 0.861, 0.3], [0.42, 0.861, 0.3]], c, false);
      k.box(0.66, 0.26, 0.85, 0.12, 0.12, 0.42, '#7d5747');
      k.gable(0.1, 0.18, 0.85, 0.8, 0.68, 0.26, SLATE, 0.05);
      return;
    }
    if (e === 4) { // apartment block
      const h = 1.6 + v * 0.8;
      k.shadow(0.06, 0.1, 0.88, 0.82, h);
      const wall = v < 0.33 ? '#e9e1d3' : v < 0.66 ? '#d8dde3' : '#efd9c2';
      k.box(0.08, 0.1, 0, 0.84, 0.8, h, wall, shade(wall, 0.9));
      k.windowsFront(0.08, 0.92, 0.9, 0.1, h - 0.1, 3, Math.round(h * 3), '#6fb3dc');
      k.windowsSide(0.92, 0.1, 0.9, 0.1, h - 0.1, 3, Math.round(h * 3), '#6fb3dc');
      k.poly([[0.08, 0.9, h - 0.08], [0.92, 0.9, h - 0.08], [0.92, 0.9, h], [0.08, 0.9, h]], c, false);
      k.box(0.3, 0.3, h, 0.25, 0.2, 0.12, '#9aa3ad');
      return;
    }
    // e5: futuristic residential tower with garden roof and glowing bands
    const h = 2.4 + v * 0.9;
    k.shadow(0.12, 0.12, 0.76, 0.76, h);
    k.cyl(0.5, 0.55, 0, 0.34, h, WHITE);
    const g = k.g;
    for (let z = 0.4; z < h - 0.1; z += 0.42) { const [a, b] = P(0.5, 0.55, z); g.strokeStyle = 'rgba(80,230,255,0.9)'; g.lineWidth = 0.05; g.beginPath(); g.ellipse(a, b, 0.34, 0.18, 0, 0, Math.PI); g.stroke(); }
    const [ta, tb] = P(0.5, 0.55, h); g.fillStyle = '#6cc46a'; g.beginPath(); g.ellipse(ta, tb, 0.28, 0.15, 0, 0, Math.PI * 2); g.fill();
    g.fillStyle = c; g.beginPath(); g.ellipse(ta, tb, 0.1, 0.05, 0, 0, Math.PI * 2); g.fill();
  },

  center(k, e, c) {
    if (e === 0) { // camp: big tent + totem + fire ring (fire drawn live)
      k.shadow(0.4, 0.3, 1.2, 0.8, 1.2);
      k.cone(0.75, 0.65, 0, 0.55, 1.25, TENT);
      const g = k.g; const [ax, ay] = P(0.75, 0.65, 0.45); g.strokeStyle = c; g.lineWidth = 0.08; g.beginPath(); g.ellipse(ax, ay, 0.33, 0.12, 0, 0.1, Math.PI - 0.1); g.stroke();
      k.box(1.55, 0.35, 0, 0.14, 0.14, 1.05, WOOD); k.box(1.48, 0.36, 0.7, 0.28, 0.12, 0.14, c);
      for (let i = 0; i < 9; i++) { const a = i / 9 * Math.PI * 2; k.box(1.2 + Math.cos(a) * 0.32 - 0.05, 1.35 + Math.sin(a) * 0.22 - 0.05, 0, 0.1, 0.1, 0.07, '#8b8a86'); }
      return;
    }
    if (e === 1) { // longhouse
      k.shadow(0.2, 0.4, 1.6, 1.1, 1.1);
      k.box(0.2, 0.45, 0, 1.6, 1.05, 0.5, WOOD);
      k.poly([[0.85, 1.5, 0], [1.15, 1.5, 0], [1.15, 1.5, 0.36], [0.85, 1.5, 0.36]], '#4a3526', false);
      k.gable(0.2, 0.45, 0.5, 1.6, 1.05, 0.6, STRAW, 0.1);
      k.flag(1.75, 1.5, 0, 1.1, c);
      return;
    }
    if (e === 2) { // castle keep with corner towers
      k.shadow(0.1, 0.15, 1.8, 1.7, 2);
      k.box(0.35, 0.35, 0, 1.3, 1.2, 1.25, STONE);
      k.windowsFront(0.35, 1.65, 1.55, 0.4, 1.1, 3, 1, '#3b3a40');
      k.poly([[0.85, 1.551, 0], [1.15, 1.551, 0], [1.15, 1.551, 0.45], [0.85, 1.551, 0.45]], '#5a4130', false);
      for (let i = 0; i < 5; i++) k.box(0.35 + i * 0.28, 1.45, 1.25, 0.14, 0.1, 0.14, STONE);
      for (const [tx, ty] of [[0.3, 0.3], [1.7, 0.3], [0.3, 1.6], [1.7, 1.6]]) { k.cyl(tx, ty, 0, 0.22, 1.5, shade(STONE, 0.95)); k.cone(tx, ty, 1.5, 0.27, 0.55, c); }
      k.flag(1.0, 0.9, 1.25, 1.0, c);
      return;
    }
    if (e === 3) { // town hall with clock tower and dome
      k.shadow(0.1, 0.2, 1.8, 1.6, 2.2);
      k.box(0.15, 0.4, 0, 1.7, 1.25, 0.9, '#e6dcc8');
      for (let i = 0; i < 6; i++) k.cyl(0.3 + i * 0.28, 1.72, 0, 0.06, 0.8, WHITE);
      k.poly([[0.15, 1.65, 0.8], [1.85, 1.65, 0.8], [1.0, 1.65, 1.15]], '#d6cbb5');
      k.windowsFront(0.15, 1.85, 1.65, 0.15, 0.7, 6, 1, '#4f6170');
      k.box(0.8, 0.6, 0.9, 0.4, 0.4, 1.0, '#d8ccb6');
      const g = k.g; const [cx, cy] = P(1.0, 1.0, 1.62); g.fillStyle = WHITE; g.beginPath(); g.arc(cx, cy, 0.13, 0, 7); g.fill(); g.strokeStyle = '#333'; g.lineWidth = 0.02; g.beginPath(); g.moveTo(cx, cy); g.lineTo(cx, cy - 0.09); g.moveTo(cx, cy); g.lineTo(cx + 0.06, cy); g.stroke();
      k.dome(1.0 - 0.0, 0.8, 1.9, 0.26, '#5f9e8f');
      k.flag(1.75, 1.0, 0.9, 0.9, c);
      return;
    }
    if (e === 4) { // glass skyscraper + plaza
      k.shadow(0.2, 0.2, 1.6, 1.6, 4.4);
      k.box(0.1, 1.2, 0, 1.8, 0.7, 0.06, '#cfcac0');
      k.box(0.4, 0.3, 0, 1.2, 1.0, 4.6, '#5f8fb3', '#7fb0d0');
      const g = k.g;
      for (let z = 0.2; z < 4.6; z += 0.24) { const [a, b] = P(0.4, 1.3, z), [cc, d] = P(1.6, 1.3, z); g.strokeStyle = 'rgba(255,255,255,0.35)'; g.lineWidth = 0.02; g.beginPath(); g.moveTo(a, b); g.lineTo(cc, d); g.stroke(); }
      k.poly([[0.4, 1.301, 3.9], [1.6, 1.301, 3.9], [1.6, 1.301, 4.25], [0.4, 1.301, 4.25]], c, false);
      k.box(0.9, 0.7, 4.6, 0.2, 0.2, 0.7, '#cfd5db');
      return;
    }
    // e5 spire
    k.shadow(0.3, 0.3, 1.4, 1.4, 5.5);
    k.cyl(1.0, 1.0, 0, 0.75, 0.35, '#e8eef3');
    k.cyl(1.0, 1.0, 0.35, 0.38, 4.6, WHITE);
    const g = k.g;
    for (const z of [1.2, 2.4, 3.6]) { const [a, b] = P(1.0, 1.0, z); g.strokeStyle = c; g.lineWidth = 0.09; g.beginPath(); g.ellipse(a, b, 0.62, 0.22, 0, 0, Math.PI * 2); g.stroke(); }
    k.cone(1.0, 1.0, 4.95, 0.38, 1.9, '#dfe7ee');
    const [ta, tb] = P(1.0, 1.0, 6.8); const gr = g.createRadialGradient(ta, tb, 0, ta, tb, 0.5); gr.addColorStop(0, 'rgba(120,240,255,1)'); gr.addColorStop(1, 'rgba(120,240,255,0)'); g.fillStyle = gr; g.beginPath(); g.arc(ta, tb, 0.5, 0, 7); g.fill();
  },

  workshop(k, e, c) {
    if (e <= 1) { // woodcutter shed with log pile
      k.shadow(0.1, 0.3, 0.8, 0.6, 0.6);
      k.box(0.12, 0.3, 0, 0.55, 0.45, 0.34, DWOOD);
      k.gable(0.12, 0.3, 0.34, 0.55, 0.45, 0.24, e === 0 ? STRAW : '#8a6a4a', 0.07);
      for (let i = 0; i < 3; i++) k.cyl(0.78, 0.55 + i * 0.12, 0, 0.07, 0.12, '#b07a4c');
      return;
    }
    if (e === 2) { // forge
      k.shadow(0.1, 0.25, 0.85, 0.7, 0.9);
      k.box(0.12, 0.25, 0, 0.75, 0.6, 0.48, STONE);
      k.gable(0.12, 0.25, 0.48, 0.75, 0.6, 0.28, roofOf(2, c), 0.06);
      k.box(0.65, 0.3, 0.5, 0.14, 0.14, 0.6, '#77706a');
      k.poly([[0.3, 0.851, 0], [0.55, 0.851, 0], [0.55, 0.851, 0.32], [0.3, 0.851, 0.32]], '#ff9a3c', false);
      return;
    }
    if (e === 3) { // factory: saw-tooth roofs + smokestacks
      k.shadow(0.05, 0.2, 0.9, 0.75, 1.6);
      k.box(0.05, 0.3, 0, 0.9, 0.62, 0.5, '#a5563c');
      for (let i = 0; i < 3; i++) k.poly([[0.05 + i * 0.3, 0.3, 0.5], [0.35 + i * 0.3, 0.3, 0.5], [0.35 + i * 0.3, 0.92, 0.5], [0.05 + i * 0.3, 0.92, 0.5]], '#7b4130');
      for (let i = 0; i < 3; i++) k.poly([[0.05 + i * 0.3, 0.92, 0.5], [0.35 + i * 0.3, 0.92, 0.5], [0.05 + i * 0.3, 0.92, 0.72]], '#5d6a75');
      k.windowsFront(0.05, 0.95, 0.92, 0.1, 0.45, 4, 1, '#f0c45a');
      k.cyl(0.25, 0.32, 0.5, 0.08, 1.3, '#8a4a35'); k.cyl(0.55, 0.32, 0.5, 0.08, 1.1, '#8a4a35');
      return;
    }
    if (e === 4) { // modern plant
      k.shadow(0.05, 0.15, 0.9, 0.8, 1.2);
      k.box(0.05, 0.4, 0, 0.6, 0.5, 0.55, CONC);
      k.cyl(0.78, 0.4, 0, 0.17, 0.75, '#cfd6dc'); k.cyl(0.78, 0.78, 0, 0.15, 0.6, '#cfd6dc');
      k.poly([[0.05, 0.9, 0.42], [0.65, 0.9, 0.42], [0.65, 0.9, 0.52], [0.05, 0.9, 0.52]], c, false);
      return;
    }
    k.shadow(0.1, 0.15, 0.8, 0.8, 1); // fusion dome
    k.cyl(0.5, 0.6, 0, 0.42, 0.2, '#dfe6ec');
    k.dome(0.5, 0.6, 0.2, 0.38, '#9fe9ff', 0.9);
    const g = k.g; const [a, b] = P(0.5, 0.6, 0.5); const gr = g.createRadialGradient(a, b, 0, a, b, 0.3); gr.addColorStop(0, 'rgba(255,255,255,0.95)'); gr.addColorStop(1, 'rgba(110,230,255,0)'); g.fillStyle = gr; g.beginPath(); g.arc(a, b, 0.3, 0, 7); g.fill();
  },

  market(k, e, c) {
    if (e <= 1) { // stalls with striped awnings
      for (const [x, y] of [[0.1, 0.2], [0.5, 0.5]] as [number, number][]) {
        k.shadow(x, y, 0.4, 0.32, 0.5);
        k.box(x, y + 0.1, 0, 0.4, 0.22, 0.18, WOOD);
        for (let i = 0; i < 4; i++) k.poly([[x + i * 0.1 - 0.02, y, 0.42], [x + i * 0.1 + 0.08, y, 0.42], [x + i * 0.1 + 0.08, y + 0.36, 0.3], [x + i * 0.1 - 0.02, y + 0.36, 0.3]], i % 2 ? WHITE : c, false);
      }
      return;
    }
    if (e === 2) { // covered market hall
      k.shadow(0.1, 0.2, 0.8, 0.7, 0.8);
      for (const [x, y] of [[0.15, 0.25], [0.8, 0.25], [0.15, 0.85], [0.8, 0.85]]) k.box(x, y, 0, 0.06, 0.06, 0.42, DWOOD);
      k.box(0.35, 0.45, 0, 0.3, 0.25, 0.16, '#d9a65a');
      k.pyramid(0.12, 0.22, 0.42, 0.76, 0.7, 0.32, roofOf(2, c));
      return;
    }
    if (e === 3) { // bank with columns
      k.shadow(0.08, 0.2, 0.84, 0.72, 1);
      k.box(0.1, 0.25, 0, 0.8, 0.6, 0.65, '#eee6d6');
      for (let i = 0; i < 4; i++) k.cyl(0.2 + i * 0.2, 0.9, 0, 0.04, 0.6, WHITE);
      k.poly([[0.08, 0.92, 0.62], [0.92, 0.92, 0.62], [0.5, 0.92, 0.9]], '#e3d7bf');
      k.poly([[0.42, 0.921, 0.68], [0.58, 0.921, 0.68], [0.5, 0.921, 0.8]], c, false);
      return;
    }
    // e4/e5 glass mall / holo-market
    k.shadow(0.05, 0.2, 0.9, 0.75, 1);
    k.box(0.05, 0.25, 0, 0.9, 0.65, 0.7, e === 4 ? '#a8d6ea' : WHITE, e === 4 ? '#cfeaf5' : '#e9f6fb');
    k.poly([[0.05, 0.9, 0.55], [0.95, 0.9, 0.55], [0.95, 0.9, 0.68], [0.05, 0.9, 0.68]], c, false);
    if (e === 5) k.dome(0.5, 0.58, 0.7, 0.3, '#9fe9ff', 0.8);
  },

  dock(k, e, c, v, dir) {
    const dx = dir?.[0] ?? 0, dy = dir?.[1] ?? 1;
    const plank = e >= 3 ? '#9aa1a8' : '#a77b4f';
    const len = e >= 3 ? 1.4 : 1.1;
    const x0 = 0.5 + dx * 0.3, y0 = 0.5 + dy * 0.3;
    const x1 = 0.5 + dx * (0.3 + len), y1 = 0.5 + dy * (0.3 + len);
    const nx = -dy * 0.18, ny = dx * 0.18;
    k.poly([[x0 + nx, y0 + ny, 0.05], [x1 + nx, y1 + ny, 0.05], [x1 - nx, y1 - ny, 0.05], [x0 - nx, y0 - ny, 0.05]], plank);
    k.box(0.15, 0.2, 0, 0.32, 0.26, 0.24, e >= 3 ? '#c9b48a' : '#b98d58');
    k.box(0.5, 0.25, 0, 0.22, 0.2, 0.18, e >= 3 ? c : '#a3774a');
    if (e >= 3) { k.box(x1 - 0.06, y1 - 0.06, 0, 0.12, 0.12, 1.3, '#e8b23a'); }
  },

  tower(k, e, c) {
    if (e <= 2) { // stone watchtower
      k.shadow(0.2, 0.2, 0.6, 0.6, 1.6);
      k.cyl(0.5, 0.6, 0, 0.26, 1.35, STONE);
      k.cone(0.5, 0.6, 1.35, 0.32, 0.5, c);
      k.flag(0.5, 0.6, 1.85, 0.0001, c);
      return;
    }
    if (e === 3) { // clock tower
      k.shadow(0.2, 0.2, 0.6, 0.6, 2.4);
      k.box(0.3, 0.4, 0, 0.4, 0.4, 2.0, '#cdbb9c');
      const g = k.g; const [cx, cy] = P(0.5, 0.8, 1.7); g.fillStyle = WHITE; g.beginPath(); g.arc(cx, cy, 0.12, 0, 7); g.fill(); g.strokeStyle = '#333'; g.lineWidth = 0.02; g.stroke();
      k.pyramid(0.3, 0.4, 2.0, 0.4, 0.4, 0.5, '#5a6672');
      return;
    }
    if (e === 4) { // radio / TV tower
      k.shadow(0.3, 0.3, 0.4, 0.4, 3.5);
      k.cyl(0.5, 0.6, 0, 0.1, 3.6, '#e9ecef');
      k.cyl(0.5, 0.6, 2.6, 0.26, 0.25, c);
      k.cyl(0.5, 0.6, 3.6, 0.03, 0.6, '#e33');
      return;
    }
    k.shadow(0.3, 0.3, 0.4, 0.4, 4.5); // sky needle
    k.cyl(0.5, 0.6, 0, 0.08, 4.0, WHITE);
    k.dome(0.5, 0.6, 3.9, 0.38, '#bdf3ff', 0.6);
    const g = k.g; const [a, b] = P(0.5, 0.6, 3.95); g.strokeStyle = c; g.lineWidth = 0.06; g.beginPath(); g.ellipse(a, b, 0.4, 0.14, 0, 0, Math.PI * 2); g.stroke();
  },

  barracks(k, e, c) {
    if (e <= 1) { // war camp: tent + weapon rack + banner
      k.shadow(0.15, 0.3, 0.7, 0.6, 0.8);
      k.cone(0.42, 0.62, 0, 0.3, 0.68, e === 0 ? TENT : '#a77b4f');
      for (let i = 0; i < 3; i++) k.box(0.68 + i * 0.07, 0.3, 0, 0.025, 0.025, 0.5, '#6b4a2a');
      k.flag(0.85, 0.85, 0, 0.9, c);
      return;
    }
    if (e === 2) { // stone barracks with crenellations
      k.shadow(0.08, 0.2, 0.84, 0.72, 1.1);
      k.box(0.1, 0.25, 0, 0.8, 0.62, 0.7, STONE);
      for (let i = 0; i < 4; i++) k.box(0.1 + i * 0.22, 0.79, 0.7, 0.12, 0.08, 0.12, STONE);
      k.poly([[0.42, 0.871, 0], [0.58, 0.871, 0], [0.58, 0.871, 0.32], [0.42, 0.871, 0.32]], '#4a3526', false);
      k.flag(0.85, 0.5, 0.7, 0.6, c);
      return;
    }
    if (e === 3) { // brick barracks + parade flag
      k.shadow(0.08, 0.2, 0.84, 0.72, 1.3);
      k.box(0.1, 0.25, 0, 0.8, 0.62, 0.75, '#9b4c35');
      k.windowsFront(0.1, 0.9, 0.87, 0.1, 0.7, 4, 2, '#dfe8ee');
      k.gable(0.1, 0.25, 0.75, 0.8, 0.62, 0.2, SLATE, 0.04);
      k.flag(0.95, 0.95, 0, 1.3, c);
      return;
    }
    // modern base / drone hangar
    k.shadow(0.05, 0.15, 0.9, 0.8, 0.8);
    k.box(0.05, 0.35, 0, 0.9, 0.6, 0.45, e === 5 ? WHITE : '#7d8a6a');
    k.dome(0.5, 0.6, 0.45, 0.32, e === 5 ? '#bdf3ff' : '#8f9a7d', 0.55);
    k.poly([[0.05, 0.951, 0.3], [0.95, 0.951, 0.3], [0.95, 0.951, 0.38], [0.05, 0.951, 0.38]], c, false);
  },

  mine(k, e) {
    if (e <= 2) {
      k.shadow(0.1, 0.3, 0.8, 0.6, 0.6);
      k.poly([[0.1, 0.85, 0], [0.9, 0.85, 0], [0.75, 0.4, 0.55], [0.3, 0.35, 0.6]], '#8f877c');
      k.poly([[0.38, 0.86, 0], [0.62, 0.86, 0], [0.62, 0.86, 0.3], [0.38, 0.86, 0.3]], '#2b2420', false);
      k.box(0.36, 0.84, 0.3, 0.28, 0.04, 0.05, DWOOD);
      return;
    }
    k.shadow(0.1, 0.2, 0.8, 0.7, 1.6); // derrick
    k.box(0.15, 0.55, 0, 0.5, 0.35, 0.3, '#8d8f93');
    const g = k.g; g.strokeStyle = '#596068'; g.lineWidth = 0.05;
    const [a1, b1] = P(0.6, 0.5, 0), [a2, b2] = P(0.75, 0.5, 1.7), [a3, b3] = P(0.9, 0.5, 0);
    g.beginPath(); g.moveTo(a1, b1); g.lineTo(a2, b2); g.lineTo(a3, b3); g.stroke();
  },
};

/** Farm field drawn flat on the ground (2x2). phase 0..1 = growth of the crop. */
export function drawFarm(g: CanvasRenderingContext2D, e: number, phase: number, v: number) {
  const ripe = phase;
  const green = '#7fb64a', gold = '#e3c157', soil = '#9a7048';
  const crop = ripe < 0.75 ? mix(soil, mix(green, gold, Math.max(0, (ripe - 0.4) / 0.35)), Math.min(1, ripe / 0.25)) : mix(gold, soil, (ripe - 0.75) / 0.25 * 0.6);
  g.fillStyle = e >= 5 ? '#7c8a6b' : '#8d6a44'; g.beginPath(); g.roundRect(0.08, 0.1, 1.84, 1.8, 0.12); g.fill();
  const rows = e >= 3 ? 9 : 7;
  const vert = v > 0.5;
  for (let i = 0; i < rows; i++) {
    const p = 0.2 + i * (1.6 / (rows - 1));
    g.strokeStyle = crop; g.lineWidth = 1.6 / rows * 0.62; g.lineCap = 'round';
    g.beginPath(); if (vert) { g.moveTo(p, 0.24); g.lineTo(p, 1.76); } else { g.moveTo(0.22, p); g.lineTo(1.78, p); } g.stroke();
  }
  if (e >= 5) { g.fillStyle = 'rgba(200,240,255,0.35)'; g.beginPath(); g.roundRect(0.1, 0.12, 1.8, 1.76, 0.12); g.fill(); }
  if (e >= 1 && e <= 3) { g.strokeStyle = '#7a5a3a'; g.lineWidth = 0.035; g.setLineDash([0.08, 0.06]); g.beginPath(); g.roundRect(0.06, 0.08, 1.88, 1.84, 0.12); g.stroke(); g.setLineDash([]); }
}
