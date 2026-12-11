// Inhabitants and boats. Drawn around (0,0) = feet / waterline centre, facing right.
import { RACES, type Race } from '../sim/races.js';
import type { Ctx } from '../core/platform.js';
import { shade } from '../core/math.js';

export type Carry = 'none' | 'wood' | 'wheat' | 'stone' | 'fish' | 'crate';
export const PERSON_BOUNDS: [number, number, number, number] = [-0.22, -0.5, 0.26, 0.06];

/** frame: 0-3 walk cycle, 4 idle, 5-6 work swing. era tints clothing. */
export function drawPerson(g: Ctx, civ: string, frame: number, carry: Carry, era: number, v: number, sex: 'm' | 'f' | 'k' | 'r' = 'm', race?: Race) {
  if (sex === 'r') return drawRobot(g, civ, frame, carry, v);
  const R = race ?? RACES.human, skin = R.skin[Math.floor(v * R.skin.length) % R.skin.length];
  const shirt = era >= 4 ? shade(civ, 1.1) : civ, pants = era >= 3 ? '#3d4a5c' : '#6b5038';
  const walk = frame < 4, ph = (frame % 4) / 4 * Math.PI * 2;
  const bob = walk ? Math.abs(Math.sin(ph)) * 0.025 : 0;
  g.fillStyle = 'rgba(20,30,20,0.28)'; g.beginPath(); g.ellipse(0.02, 0.01, 0.1, 0.035, 0, 0, 7); g.fill();
  // legs
  g.strokeStyle = pants; g.lineWidth = 0.055; g.lineCap = 'round';
  const s = walk ? Math.sin(ph) * 0.06 : 0;
  g.beginPath(); g.moveTo(-0.02, -0.14 - bob); g.lineTo(-0.02 + s, 0); g.moveTo(0.03, -0.14 - bob); g.lineTo(0.03 - s, 0); g.stroke();
  // body (women wear a dress in the civ colour; kids a lighter shirt)
  if (sex === 'f') {
    const dress = shade(civ, 1.18);
    g.fillStyle = dress; g.beginPath(); g.moveTo(-0.06, -0.31 - bob); g.lineTo(0.06, -0.31 - bob); g.lineTo(0.1, -0.08 - bob); g.lineTo(-0.1, -0.08 - bob); g.closePath(); g.fill();
    g.fillStyle = shade(dress, 0.78); g.beginPath(); g.moveTo(0.02, -0.31 - bob); g.lineTo(0.06, -0.31 - bob); g.lineTo(0.1, -0.08 - bob); g.lineTo(0.04, -0.08 - bob); g.closePath(); g.fill();
  } else {
    const sh = sex === 'k' ? shade(shirt, 1.3) : shirt;
    g.fillStyle = sh; g.beginPath(); g.roundRect(-0.07, -0.31 - bob, 0.14, 0.19, 0.05); g.fill();
    g.fillStyle = shade(sh, 0.75); g.beginPath(); g.roundRect(0.02, -0.31 - bob, 0.05, 0.19, 0.03); g.fill();
  }
  // head
  g.fillStyle = skin; g.beginPath(); g.arc(0.005, -0.38 - bob, 0.065, 0, 7); g.fill();
  const hair = ['#3b2a1e', '#6b4226', '#d9a84e', '#1f1a17'][Math.floor(v * 7) % 4];
  g.fillStyle = era >= 5 && sex !== 'f' ? '#e8f3f8' : hair;
  g.beginPath(); g.arc(0.0, -0.4 - bob, 0.066, Math.PI * 1.05, Math.PI * 1.95); g.fill();
  if (sex === 'f') { g.beginPath(); g.moveTo(-0.07, -0.41 - bob); g.quadraticCurveTo(-0.1, -0.3 - bob, -0.05, -0.26 - bob); g.lineTo(-0.02, -0.38 - bob); g.closePath(); g.fill(); }
  raceFeatures(g, R, -0.38 - bob, skin, sex === 'f');
  // arms / tool
  g.strokeStyle = skin; g.lineWidth = 0.035;
  if (frame >= 5) {
    const up = frame === 5;
    g.beginPath(); g.moveTo(0.04, -0.27); g.lineTo(up ? 0.12 : 0.15, up ? -0.4 : -0.2); g.stroke();
    g.strokeStyle = '#6b4a2a'; g.lineWidth = 0.025; g.beginPath(); g.moveTo(up ? 0.12 : 0.15, up ? -0.4 : -0.2); g.lineTo(up ? 0.2 : 0.24, up ? -0.5 : -0.08); g.stroke();
  } else {
    g.beginPath(); g.moveTo(0.0, -0.27 - bob); g.lineTo(0.0 - s * 0.8, -0.16 - bob); g.stroke();
  }
  // carried item
  if (carry !== 'none') {
    const cy = -0.47 - bob;
    if (carry === 'wood') { g.fillStyle = '#9b6a3f'; g.beginPath(); g.roundRect(-0.11, cy - 0.03, 0.22, 0.06, 0.03); g.fill(); }
    if (carry === 'wheat') { g.fillStyle = '#e8c45a'; g.beginPath(); g.ellipse(0, cy, 0.08, 0.05, 0, 0, 7); g.fill(); }
    if (carry === 'stone') { g.fillStyle = '#9b958c'; g.beginPath(); g.arc(0, cy, 0.05, 0, 7); g.fill(); }
    if (carry === 'fish') { g.fillStyle = '#8fb8d0'; g.beginPath(); g.ellipse(0, cy, 0.08, 0.03, 0, 0, 7); g.fill(); }
    if (carry === 'crate') { g.fillStyle = '#c69a5c'; g.fillRect(-0.06, cy - 0.05, 0.12, 0.1); g.strokeStyle = '#7a5a34'; g.lineWidth = 0.015; g.strokeRect(-0.06, cy - 0.05, 0.12, 0.1); }
  }
}

/** Worker robot: white shell, civ-colour panels, glowing visor. Same frames as people. */
export function drawRobot(g: Ctx, civ: string, frame: number, carry: Carry, v: number) {
  const walk = frame < 4, ph = (frame % 4) / 4 * Math.PI * 2, bob = walk ? Math.abs(Math.sin(ph)) * 0.02 : 0;
  const shell = '#e9eef3', dark = '#8d98a6', s = walk ? Math.sin(ph) * 0.055 : 0;
  g.fillStyle = 'rgba(20,30,20,0.3)'; g.beginPath(); g.ellipse(0.02, 0.01, 0.11, 0.04, 0, 0, 7); g.fill();
  g.strokeStyle = dark; g.lineWidth = 0.05; g.lineCap = 'round';
  g.beginPath(); g.moveTo(-0.03, -0.13 - bob); g.lineTo(-0.03 + s, 0); g.moveTo(0.04, -0.13 - bob); g.lineTo(0.04 - s, 0); g.stroke();
  g.fillStyle = shell; g.beginPath(); g.roundRect(-0.085, -0.32 - bob, 0.17, 0.2, 0.04); g.fill();
  g.fillStyle = shade(shell, 0.82); g.beginPath(); g.roundRect(0.03, -0.32 - bob, 0.055, 0.2, 0.03); g.fill();
  g.fillStyle = civ; g.fillRect(-0.06, -0.25 - bob, 0.09, 0.05);
  g.fillStyle = '#7ef0ff'; g.beginPath(); g.arc(-0.015, -0.27 - bob, 0.012, 0, 7); g.fill();
  // head + visor + antenna
  g.fillStyle = shell; g.beginPath(); g.roundRect(-0.065, -0.45 - bob, 0.13, 0.11, 0.035); g.fill();
  g.fillStyle = '#1b2633'; g.beginPath(); g.roundRect(-0.05, -0.425 - bob, 0.1, 0.045, 0.02); g.fill();
  g.fillStyle = '#6ff3ff'; g.beginPath(); g.roundRect(-0.04 + (v * 0.02), -0.415 - bob, 0.05, 0.022, 0.01); g.fill();
  g.strokeStyle = dark; g.lineWidth = 0.012; g.beginPath(); g.moveTo(0.02, -0.45 - bob); g.lineTo(0.035, -0.51 - bob); g.stroke();
  g.fillStyle = civ; g.beginPath(); g.arc(0.035, -0.515 - bob, 0.018, 0, 7); g.fill();
  g.strokeStyle = dark; g.lineWidth = 0.032;
  if (frame >= 5) {
    const up = frame === 5;
    g.beginPath(); g.moveTo(0.05, -0.28); g.lineTo(up ? 0.13 : 0.16, up ? -0.4 : -0.2); g.stroke();
    g.fillStyle = '#ffd86b'; g.beginPath(); g.arc(up ? 0.13 : 0.16, up ? -0.4 : -0.2, 0.025, 0, 7); g.fill();
  } else { g.beginPath(); g.moveTo(0.0, -0.27 - bob); g.lineTo(-s * 0.8, -0.16 - bob); g.stroke(); }
  if (carry !== 'none') { g.fillStyle = carry === 'wood' ? '#9b6a3f' : carry === 'stone' ? '#9b958c' : carry === 'wheat' ? '#e8c45a' : '#c69a5c'; g.beginPath(); g.roundRect(-0.09, -0.55 - bob, 0.18, 0.07, 0.03); g.fill(); }
}

export const BOAT_BOUNDS: [number, number, number, number] = [-0.9, -1.2, 0.9, 0.3];

export function drawBoat(g: Ctx, era: number, civ: string, kind: 'trade' | 'fish') {
  g.fillStyle = 'rgba(10,40,70,0.25)'; g.beginPath(); g.ellipse(0.05, 0.08, 0.55, 0.12, 0, 0, 7); g.fill();
  if (era <= 1 || kind === 'fish' && era <= 2) { // canoe / small fishing boat
    g.fillStyle = '#8a5a34'; g.beginPath(); g.moveTo(-0.45, -0.06); g.quadraticCurveTo(0, 0.12, 0.45, -0.06); g.lineTo(0.38, -0.12); g.lineTo(-0.38, -0.12); g.closePath(); g.fill();
    g.fillStyle = '#5c3a22'; g.fillRect(-0.3, -0.13, 0.6, 0.03);
    if (kind === 'fish' || era >= 1) { g.strokeStyle = '#5a4634'; g.lineWidth = 0.025; g.beginPath(); g.moveTo(0, -0.12); g.lineTo(0, -0.62); g.stroke(); g.fillStyle = '#f3ead6'; g.beginPath(); g.moveTo(0.02, -0.6); g.lineTo(0.3, -0.18); g.lineTo(0.02, -0.18); g.closePath(); g.fill(); }
    return;
  }
  if (era === 2) { // sailing ship
    g.fillStyle = '#7a4f2e'; g.beginPath(); g.moveTo(-0.6, -0.15); g.lineTo(0.62, -0.15); g.quadraticCurveTo(0.5, 0.1, 0, 0.1); g.quadraticCurveTo(-0.5, 0.1, -0.6, -0.15); g.fill();
    g.fillStyle = civ; g.fillRect(-0.58, -0.2, 1.18, 0.06);
    g.strokeStyle = '#4a3324'; g.lineWidth = 0.03; g.beginPath(); g.moveTo(-0.1, -0.2); g.lineTo(-0.1, -1.0); g.moveTo(0.25, -0.2); g.lineTo(0.25, -0.8); g.stroke();
    for (const [x, h] of [[-0.1, 0.7], [0.25, 0.5]] as [number, number][]) { g.fillStyle = '#f5eedc'; g.beginPath(); g.moveTo(x - 0.22, -0.28 - h); g.quadraticCurveTo(x + 0.06, -0.25 - h * 0.55, x - 0.22, -0.28); g.lineTo(x + 0.22, -0.28); g.quadraticCurveTo(x + 0.32, -0.25 - h * 0.55, x + 0.22, -0.28 - h); g.closePath(); g.fill(); }
    g.fillStyle = civ; g.beginPath(); g.moveTo(-0.1, -1.0); g.lineTo(0.1, -0.95); g.lineTo(-0.1, -0.9); g.fill();
    return;
  }
  if (era === 3) { // steamship
    g.fillStyle = '#2f3440'; g.beginPath(); g.moveTo(-0.7, -0.15); g.lineTo(0.75, -0.15); g.lineTo(0.6, 0.08); g.lineTo(-0.6, 0.08); g.closePath(); g.fill();
    g.fillStyle = '#d14a3a'; g.fillRect(-0.68, -0.02, 1.38, 0.05);
    g.fillStyle = '#f1ede4'; g.fillRect(-0.45, -0.36, 0.8, 0.21);
    g.fillStyle = civ; g.fillRect(-0.15, -0.66, 0.14, 0.3); g.fillRect(0.12, -0.6, 0.12, 0.24);
    g.fillStyle = '#222'; g.fillRect(-0.15, -0.66, 0.14, 0.05); g.fillRect(0.12, -0.6, 0.12, 0.05);
    return;
  }
  if (era === 4) { // container ship
    g.fillStyle = '#304a68'; g.beginPath(); g.moveTo(-0.85, -0.14); g.lineTo(0.9, -0.14); g.lineTo(0.72, 0.08); g.lineTo(-0.75, 0.08); g.closePath(); g.fill();
    const cols = [civ, '#e9a23b', '#4aa3d8', '#d9534f', '#6cbf6a'];
    for (let i = 0; i < 6; i++) for (let r = 0; r < 2; r++) { g.fillStyle = cols[(i + r * 2) % 5]; g.fillRect(-0.62 + i * 0.2, -0.27 - r * 0.12, 0.18, 0.11); }
    g.fillStyle = '#f1f1ee'; g.fillRect(0.55, -0.5, 0.22, 0.36);
    return;
  }
  // future hover-ferry
  g.fillStyle = 'rgba(120,230,255,0.45)'; g.beginPath(); g.ellipse(0, 0.0, 0.7, 0.1, 0, 0, 7); g.fill();
  g.fillStyle = '#eef3f6'; g.beginPath(); g.ellipse(0, -0.18, 0.7, 0.18, 0, 0, 7); g.fill();
  g.fillStyle = '#8fdcf5'; g.beginPath(); g.ellipse(0.1, -0.3, 0.35, 0.12, 0, 0, 7); g.fill();
  g.fillStyle = civ; g.fillRect(-0.6, -0.2, 1.2, 0.04);
}

export const CAR_BOUNDS: [number, number, number, number] = [-0.45, -0.5, 0.45, 0.12];
/** Road vehicle facing right. kind: 0 small, 1 large (bus/wagon). */
export function drawCar(g: Ctx, era: number, civ: string, v: number, kind: number) {
  const paint = ['#e04a3a', '#2f7fe0', '#f2c230', '#3aa35a', '#f3f3f3', '#26292e'][Math.floor(v * 6)];
  g.fillStyle = 'rgba(20,30,20,0.28)'; g.beginPath(); g.ellipse(0.02, 0.03, 0.36, 0.07, 0, 0, 7); g.fill();
  const wheel = (x: number, r = 0.055) => { g.fillStyle = '#1f2226'; g.beginPath(); g.arc(x, -0.03, r, 0, 7); g.fill(); g.fillStyle = '#9aa1a8'; g.beginPath(); g.arc(x, -0.03, r * 0.4, 0, 7); g.fill(); };
  if (era <= 2) { // ox cart
    g.fillStyle = '#8a5a34'; g.fillRect(-0.32, -0.2, 0.36, 0.12); g.fillStyle = '#6e4428'; g.fillRect(-0.32, -0.26, 0.36, 0.06);
    g.fillStyle = '#e3c157'; g.beginPath(); g.ellipse(-0.14, -0.27, 0.15, 0.06, 0, Math.PI, 0); g.fill();
    g.fillStyle = '#5c3b22'; g.beginPath(); g.arc(-0.14, -0.06, 0.08, 0, 7); g.fill();
    g.strokeStyle = '#6e4428'; g.lineWidth = 0.025; g.beginPath(); g.moveTo(0.04, -0.15); g.lineTo(0.16, -0.15); g.stroke();
    g.fillStyle = '#8b6b4a'; g.beginPath(); g.ellipse(0.27, -0.16, 0.12, 0.07, 0, 0, 7); g.fill(); g.beginPath(); g.ellipse(0.38, -0.2, 0.05, 0.04, 0, 0, 7); g.fill();
    g.fillStyle = '#6b4e33'; for (const x of [0.2, 0.34]) g.fillRect(x, -0.12, 0.025, 0.1);
    return;
  }
  if (era >= 5) { // hover car
    g.fillStyle = 'rgba(110,230,255,0.4)'; g.beginPath(); g.ellipse(0, -0.02, 0.3, 0.05, 0, 0, 7); g.fill();
    g.fillStyle = '#eef3f6'; g.beginPath(); g.ellipse(0, -0.17, 0.3, 0.1, 0, 0, 7); g.fill();
    g.fillStyle = '#8fdcf5'; g.beginPath(); g.ellipse(0.06, -0.24, 0.14, 0.07, 0, 0, 7); g.fill();
    g.fillStyle = civ; g.fillRect(-0.28, -0.18, 0.56, 0.025);
    return;
  }
  if (kind === 1 && era >= 4) { // bus
    g.fillStyle = civ; g.beginPath(); g.roundRect(-0.4, -0.34, 0.8, 0.28, 0.05); g.fill();
    g.fillStyle = '#cfe9f6'; for (let i = 0; i < 5; i++) g.fillRect(-0.34 + i * 0.14, -0.3, 0.1, 0.09);
    wheel(-0.25); wheel(0.25); return;
  }
  if (era === 3) { // vintage car
    g.fillStyle = '#23262b'; g.beginPath(); g.roundRect(-0.3, -0.18, 0.6, 0.11, 0.03); g.fill();
    g.beginPath(); g.roundRect(-0.18, -0.32, 0.3, 0.15, 0.04); g.fill();
    g.fillStyle = '#cfe9f6'; g.fillRect(-0.14, -0.29, 0.1, 0.08); g.fillRect(-0.01, -0.29, 0.09, 0.08);
    g.fillStyle = '#c9a227'; g.fillRect(0.27, -0.15, 0.03, 0.03);
    wheel(-0.2, 0.06); wheel(0.2, 0.06); return;
  }
  // modern car
  g.fillStyle = paint; g.beginPath(); g.roundRect(-0.32, -0.19, 0.64, 0.12, 0.05); g.fill();
  g.beginPath(); g.moveTo(-0.18, -0.19); g.lineTo(-0.1, -0.3); g.lineTo(0.12, -0.3); g.lineTo(0.2, -0.19); g.closePath(); g.fill();
  g.fillStyle = '#bfe3f2'; g.beginPath(); g.moveTo(-0.13, -0.2); g.lineTo(-0.08, -0.27); g.lineTo(0.1, -0.27); g.lineTo(0.15, -0.2); g.closePath(); g.fill();
  wheel(-0.2); wheel(0.2);
}

export const PLANE_BOUNDS: [number, number, number, number] = [-0.9, -0.5, 0.9, 0.3];
export function drawPlane(g: Ctx, era: number, civ: string) {
  if (era >= 5) { // sleek drone ship
    g.fillStyle = '#eef3f6'; g.beginPath(); g.moveTo(0.8, 0); g.lineTo(-0.6, -0.18); g.lineTo(-0.7, 0); g.lineTo(-0.6, 0.18); g.closePath(); g.fill();
    g.fillStyle = civ; g.fillRect(-0.4, -0.02, 0.8, 0.04); g.fillStyle = '#5be7ff'; g.beginPath(); g.arc(-0.68, 0, 0.06, 0, 7); g.fill(); return;
  }
  g.fillStyle = '#f4f6f8'; g.beginPath(); g.ellipse(0, 0, 0.75, 0.1, 0, 0, 7); g.fill();
  g.fillStyle = '#dfe4e8'; g.beginPath(); g.moveTo(0.1, 0); g.lineTo(-0.15, 0.42); g.lineTo(-0.3, 0.42); g.lineTo(-0.1, 0); g.fill();
  g.beginPath(); g.moveTo(0.1, 0); g.lineTo(-0.15, -0.3); g.lineTo(-0.28, -0.3); g.lineTo(-0.1, 0); g.fill();
  g.fillStyle = civ; g.beginPath(); g.moveTo(-0.55, -0.05); g.lineTo(-0.72, -0.32); g.lineTo(-0.62, -0.32); g.lineTo(-0.45, -0.05); g.fill();
  g.fillStyle = '#7fb3d0'; for (let i = 0; i < 7; i++) g.fillRect(-0.4 + i * 0.12, -0.04, 0.05, 0.03);
}

export function drawRocket(g: Ctx, civ: string) {
  g.fillStyle = '#f2f4f6'; g.beginPath(); g.moveTo(0, -1.6); g.quadraticCurveTo(0.14, -1.3, 0.13, -1.0); g.lineTo(0.13, 0); g.lineTo(-0.13, 0); g.lineTo(-0.13, -1.0); g.quadraticCurveTo(-0.14, -1.3, 0, -1.6); g.fill();
  g.fillStyle = '#c9d1d8'; g.fillRect(0.03, -1.0, 0.1, 1.0);
  g.fillStyle = civ; g.fillRect(-0.13, -0.75, 0.26, 0.08); g.fillRect(-0.13, -0.2, 0.26, 0.05);
  g.fillStyle = '#3b4148'; for (const d of [-1, 1]) { g.beginPath(); g.moveTo(d * 0.13, -0.3); g.lineTo(d * 0.26, 0.02); g.lineTo(d * 0.13, 0); g.closePath(); g.fill(); }
  g.fillStyle = '#7fb3d0'; g.beginPath(); g.arc(0, -1.1, 0.05, 0, 7); g.fill();
}

export function drawUfo(g: Ctx) {
  g.fillStyle = '#9fe9c8'; g.beginPath(); g.ellipse(0, -0.12, 0.3, 0.22, 0, Math.PI, 0); g.fill();
  g.fillStyle = '#aab4bd'; g.beginPath(); g.ellipse(0, -0.05, 0.85, 0.2, 0, 0, 7); g.fill();
  g.fillStyle = '#d5dde3'; g.beginPath(); g.ellipse(0, -0.1, 0.8, 0.13, 0, 0, 7); g.fill();
  g.fillStyle = '#6b757e'; g.beginPath(); g.ellipse(0, 0.06, 0.45, 0.08, 0, 0, 7); g.fill();
}

/** Ears, tusks, beards: drawn over a head centred at (0, hy). */
export function raceFeatures(g: Ctx, R: Race, hy: number, skin: string, female = false) {
  if (R.ears) { g.fillStyle = skin; g.beginPath(); g.moveTo(-0.055, hy - 0.005); g.lineTo(-0.13, hy - 0.06); g.lineTo(-0.06, hy + 0.03); g.closePath(); g.fill(); g.beginPath(); g.moveTo(0.065, hy - 0.005); g.lineTo(0.14, hy - 0.06); g.lineTo(0.07, hy + 0.03); g.closePath(); g.fill(); }
  if (R.bigEars) { g.fillStyle = skin; g.beginPath(); g.ellipse(-0.09, hy - 0.01, 0.06, 0.03, -0.4, 0, 7); g.fill(); g.beginPath(); g.ellipse(0.1, hy - 0.01, 0.06, 0.03, 0.4, 0, 7); g.fill(); }
  if (R.tusks) { g.fillStyle = '#f4ecd8'; g.beginPath(); g.moveTo(-0.03, hy + 0.035); g.lineTo(-0.02, hy + 0.0); g.lineTo(-0.012, hy + 0.035); g.fill(); g.beginPath(); g.moveTo(0.022, hy + 0.035); g.lineTo(0.032, hy + 0.0); g.lineTo(0.04, hy + 0.035); g.fill(); }
  if (R.beard && !female) { g.fillStyle = '#8a4b26'; g.beginPath(); g.moveTo(-0.06, hy + 0.0); g.quadraticCurveTo(0.005, hy + 0.17, 0.07, hy + 0.0); g.lineTo(0.05, hy + 0.03); g.lineTo(-0.04, hy + 0.03); g.closePath(); g.fill(); }
}
