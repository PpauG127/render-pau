// Inhabitants and boats. Drawn around (0,0) = feet / waterline centre, facing right.
import type { Ctx } from '../core/platform.js';
import { shade } from '../core/math.js';

export type Carry = 'none' | 'wood' | 'wheat' | 'stone' | 'fish' | 'crate';
export const PERSON_BOUNDS: [number, number, number, number] = [-0.22, -0.5, 0.26, 0.06];

/** frame: 0-3 walk cycle, 4 idle, 5-6 work swing. era tints clothing. */
export function drawPerson(g: Ctx, civ: string, frame: number, carry: Carry, era: number, v: number, sex: 'm' | 'f' | 'k' = 'm') {
  const skin = ['#f1c7a1', '#d9a47a', '#a8714b', '#7a4e33'][Math.floor(v * 4)];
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
