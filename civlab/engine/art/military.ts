// Soldiers, siege vehicles and warships for every era. Drawn around (0,0) = feet /
// waterline, facing right. No gore: fallen soldiers simply lie down and fade.
import { RACES, type Race } from '../sim/races.js';
import { raceFeatures } from './units.js';
import type { Ctx } from '../core/platform.js';
import { shade, mix } from '../core/math.js';

export const SOLDIER_BOUNDS: [number, number, number, number] = [-0.45, -0.75, 0.55, 0.1];
export type Role = 'melee' | 'ranged' | 'bot';

const line = (g: Ctx, col: string, w: number, pts: [number, number][]) => { g.strokeStyle = col; g.lineWidth = w; g.lineCap = 'round'; g.beginPath(); pts.forEach(([x, y], i) => i ? g.lineTo(x, y) : g.moveTo(x, y)); g.stroke(); };

/** frame: 0-3 walk, 4 idle, 5-6 attack (swing / aim+fire), 7 fallen. */
export function drawSoldier(g: Ctx, civ: string, era: number, frame: number, role: Role, v: number, race?: Race) {
  if (role === 'bot') return drawWarbot(g, civ, frame, v);
  if (frame === 7) { g.save(); g.translate(0.05, -0.04); g.rotate(-Math.PI / 2 + 0.15); g.translate(0, 0.02); }
  const R = race ?? RACES.human, skin = R.skin[Math.floor(v * R.skin.length) % R.skin.length];
  const walk = frame < 4, ph = (frame % 4) / 4 * Math.PI * 2, bob = walk ? Math.abs(Math.sin(ph)) * 0.025 : 0, s = walk ? Math.sin(ph) * 0.07 : 0;
  const tunic = era >= 4 ? (era === 5 ? '#e9eef2' : '#5d6b45') : era === 3 ? shade(civ, 0.8) : civ;
  const pants = era === 5 ? '#c9d3da' : era === 4 ? '#4d5a3a' : era === 3 ? '#e8e2d2' : '#5b4634';
  if (frame !== 7) { g.fillStyle = 'rgba(20,30,20,0.3)'; g.beginPath(); g.ellipse(0.02, 0.01, 0.12, 0.04, 0, 0, 7); g.fill(); }
  line(g, pants, 0.065, [[-0.03, -0.16 - bob], [-0.03 + s, 0]]); line(g, pants, 0.065, [[0.04, -0.16 - bob], [0.04 - s, 0]]);
  // body
  g.fillStyle = tunic; g.beginPath(); g.roundRect(-0.085, -0.36 - bob, 0.17, 0.22, 0.05); g.fill();
  g.fillStyle = shade(tunic, 0.72); g.beginPath(); g.roundRect(0.03, -0.36 - bob, 0.055, 0.22, 0.03); g.fill();
  if (era >= 2 && era <= 3) { g.fillStyle = era === 2 ? '#b9bec4' : civ; g.fillRect(-0.085, -0.25 - bob, 0.17, 0.035); }
  if (era >= 4) { g.fillStyle = civ; g.fillRect(-0.09, -0.33 - bob, 0.05, 0.05); }
  // head + headgear
  const hy = -0.44 - bob;
  g.fillStyle = skin; g.beginPath(); g.arc(0.005, hy, 0.072, 0, 7); g.fill();
  raceFeatures(g, R, hy, skin);
  if (era === 0) { g.fillStyle = '#3b2a1e'; g.beginPath(); g.arc(0, hy - 0.02, 0.074, Math.PI, 0); g.fill(); }
  if (era === 1) { g.fillStyle = '#8b5a33'; g.beginPath(); g.arc(0, hy - 0.015, 0.078, Math.PI * 1.05, Math.PI * 1.95); g.fill(); }
  if (era === 2) { g.fillStyle = role === 'ranged' ? '#5d7a3a' : '#aeb4bb'; g.beginPath(); g.arc(0, hy - 0.005, 0.082, Math.PI, 0); g.fill(); if (role === 'melee') { g.fillStyle = '#7d848c'; g.fillRect(0.03, hy - 0.02, 0.05, 0.05); g.fillStyle = civ; g.fillRect(-0.01, hy - 0.11, 0.02, 0.05); } }
  if (era === 3) { g.fillStyle = '#1f2630'; g.fillRect(-0.075, hy - 0.13, 0.15, 0.09); g.fillStyle = civ; g.fillRect(-0.075, hy - 0.06, 0.15, 0.02); }
  if (era === 4) { g.fillStyle = '#4a5636'; g.beginPath(); g.ellipse(0, hy - 0.02, 0.09, 0.065, 0, Math.PI, 0); g.fill(); g.fillRect(-0.09, hy - 0.025, 0.18, 0.02); }
  if (era === 5) { g.fillStyle = '#eef3f6'; g.beginPath(); g.arc(0, hy, 0.085, 0, 7); g.fill(); g.fillStyle = '#5be7ff'; g.beginPath(); g.roundRect(0.0, hy - 0.025, 0.08, 0.04, 0.02); g.fill(); }
  // weapons
  const atk = frame === 5 || frame === 6, swing = frame === 5;
  const ax = 0.06, ay = -0.3 - bob;
  if (role === 'melee' && era <= 2 || era <= 1) {
    if (era === 0) { // club
      const tip: [number, number] = atk ? (swing ? [0.12, -0.62] : [0.3, -0.22]) : [0.12, -0.58];
      line(g, '#7a5232', 0.045, [[ax, ay], tip]); g.fillStyle = '#7a5232'; g.beginPath(); g.arc(tip[0], tip[1], 0.05, 0, 7); g.fill();
    } else if (era === 1) { // spear + round shield
      const k = atk ? (swing ? 0.05 : 0.2) : 0;
      line(g, '#8b6a45', 0.03, [[-0.05 + k, -0.18], [0.3 + k, -0.62 + k * 1.5]]); g.fillStyle = '#c9ccd0'; g.beginPath(); g.moveTo(0.3 + k, -0.62 + k * 1.5); g.lineTo(0.27 + k, -0.54 + k * 1.5); g.lineTo(0.34 + k, -0.58 + k * 1.5); g.fill();
      g.fillStyle = civ; g.beginPath(); g.arc(-0.07, -0.27 - bob, 0.09, 0, 7); g.fill(); g.strokeStyle = shade(civ, 0.6); g.lineWidth = 0.02; g.stroke();
    } else { // sword + kite shield
      const tip: [number, number] = atk ? (swing ? [0.08, -0.68] : [0.36, -0.3]) : [0.2, -0.55];
      line(g, '#d6dbe0', 0.032, [[ax, ay], tip]); line(g, '#6b4a2a', 0.04, [[ax - 0.02, ay + 0.02], [ax + 0.03, ay - 0.03]]);
      g.fillStyle = civ; g.beginPath(); g.moveTo(-0.16, -0.36 - bob); g.lineTo(-0.02, -0.36 - bob); g.lineTo(-0.04, -0.2 - bob); g.lineTo(-0.09, -0.12 - bob); g.lineTo(-0.15, -0.2 - bob); g.closePath(); g.fill();
      g.strokeStyle = '#f2f2f2'; g.lineWidth = 0.015; g.stroke();
    }
  } else if (era === 2) { // archer
    g.strokeStyle = '#7a5232'; g.lineWidth = 0.025; g.beginPath(); g.arc(0.1, -0.32 - bob, 0.16, -1.2, 1.2); g.stroke();
    line(g, '#e8e2d2', 0.01, [[0.1 + Math.cos(-1.2) * 0.16, -0.32 - bob + Math.sin(-1.2) * 0.16], [atk ? 0.02 : 0.1, -0.32 - bob], [0.1 + Math.cos(1.2) * 0.16, -0.32 - bob + Math.sin(1.2) * 0.16]]);
    if (atk) line(g, '#c9b28a', 0.015, [[0.02, -0.32 - bob], [0.3, -0.32 - bob]]);
  } else { // rifles / lasers held at the hip or aimed
    const aim = atk; const y0 = aim ? -0.34 - bob : -0.26 - bob;
    const col = era === 3 ? '#6b4a2a' : era === 4 ? '#22262b' : '#dfe8ee';
    line(g, col, 0.04, [[-0.04, y0 + 0.03], [0.36, y0 - (aim ? 0 : 0.12)]]);
    if (era === 3) line(g, '#c9ccd0', 0.015, [[0.36, y0 - (aim ? 0 : 0.12)], [0.44, y0 - (aim ? 0 : 0.15)]]);
    if (era === 5) { g.fillStyle = '#5be7ff'; g.beginPath(); g.arc(0.36, y0 - (aim ? 0 : 0.12), 0.025, 0, 7); g.fill(); }
  }
  // arm
  line(g, skin, 0.035, [[0.0, -0.3 - bob], [ax, ay + 0.02]]);
  if (frame === 7) g.restore();
}

export const VEHICLE_BOUNDS: [number, number, number, number] = [-0.8, -0.9, 0.9, 0.2];
/** Siege / armour per era: 2 catapult, 3 cannon, 4 tank, 5 hover-tank. frame 1 = firing recoil. */
export function drawVehicle(g: Ctx, era: number, civ: string, frame: number) {
  const r = frame === 1 ? -0.05 : 0;
  g.fillStyle = 'rgba(20,30,20,0.3)'; g.beginPath(); g.ellipse(0.05, 0.02, 0.55, 0.13, 0, 0, 7); g.fill();
  if (era <= 2) { // catapult
    g.fillStyle = '#8b5a33'; g.fillRect(-0.45, -0.18, 0.9, 0.1);
    for (const x of [-0.32, 0.32]) { g.fillStyle = '#5c3b22'; g.beginPath(); g.arc(x, -0.05, 0.09, 0, 7); g.fill(); }
    line(g, '#6b4a2a', 0.06, [[-0.1, -0.18], [0.0, -0.45]]); line(g, '#6b4a2a', 0.06, [[0.1, -0.18], [0.0, -0.45]]);
    const a = frame === 1 ? -0.3 : 0.9; line(g, '#9c6b43', 0.05, [[0.0, -0.42], [Math.cos(Math.PI + a) * 0.45, -0.42 + Math.sin(Math.PI + a) * 0.45]]);
    g.fillStyle = civ; g.fillRect(-0.45, -0.2, 0.9, 0.03);
    return;
  }
  if (era === 3) { // cannon
    for (const x of [-0.12]) { g.fillStyle = '#5c3b22'; g.beginPath(); g.arc(x, -0.1, 0.13, 0, 7); g.fill(); g.fillStyle = '#8b6a45'; g.beginPath(); g.arc(x, -0.1, 0.04, 0, 7); g.fill(); }
    line(g, '#6b4a2a', 0.07, [[-0.45, -0.02], [-0.1, -0.12]]);
    line(g, '#2e3238', 0.12, [[-0.18 + r, -0.16], [0.42 + r, -0.3]]);
    g.fillStyle = civ; g.fillRect(-0.3, -0.07, 0.12, 0.05);
    return;
  }
  if (era === 4) { // tank
    g.fillStyle = '#3d4530'; g.beginPath(); g.roundRect(-0.55, -0.22, 1.1, 0.22, 0.1); g.fill();
    g.fillStyle = '#262b20'; for (let i = 0; i < 6; i++) { g.beginPath(); g.arc(-0.45 + i * 0.18, -0.07, 0.06, 0, 7); g.fill(); }
    g.fillStyle = '#56603f'; g.beginPath(); g.roundRect(-0.48, -0.36, 0.92, 0.16, 0.06); g.fill();
    g.fillStyle = '#4b5437'; g.beginPath(); g.roundRect(-0.25 + r, -0.52, 0.42, 0.18, 0.08); g.fill();
    line(g, '#3b4230', 0.07, [[0.12 + r, -0.44], [0.75 + r, -0.47]]);
    g.fillStyle = civ; g.beginPath(); g.arc(-0.05 + r, -0.43, 0.05, 0, 7); g.fill();
    return;
  }
  // hover tank
  g.fillStyle = 'rgba(110,230,255,0.45)'; g.beginPath(); g.ellipse(0, -0.02, 0.6, 0.1, 0, 0, 7); g.fill();
  g.fillStyle = '#e8eef2'; g.beginPath(); g.moveTo(-0.6, -0.12); g.lineTo(0.55, -0.12); g.lineTo(0.7, -0.26); g.lineTo(-0.45, -0.34); g.closePath(); g.fill();
  g.fillStyle = '#cdd7de'; g.beginPath(); g.roundRect(-0.2 + r, -0.48, 0.4, 0.16, 0.08); g.fill();
  line(g, '#aab6bf', 0.05, [[0.15 + r, -0.42], [0.72 + r, -0.44]]);
  g.fillStyle = civ; g.fillRect(-0.55, -0.2, 1.1, 0.03);
  g.fillStyle = '#5be7ff'; g.beginPath(); g.arc(0.72 + r, -0.44, 0.03, 0, 7); g.fill();
}

export const WARSHIP_BOUNDS: [number, number, number, number] = [-1.1, -1.4, 1.1, 0.3];
export function drawWarship(g: Ctx, era: number, civ: string) {
  g.fillStyle = 'rgba(10,40,70,0.28)'; g.beginPath(); g.ellipse(0.05, 0.1, 0.85, 0.15, 0, 0, 7); g.fill();
  if (era <= 1) { // war canoe with paddlers
    g.fillStyle = '#7a4c2a'; g.beginPath(); g.moveTo(-0.8, -0.08); g.quadraticCurveTo(0, 0.14, 0.8, -0.08); g.lineTo(0.7, -0.14); g.lineTo(-0.7, -0.14); g.closePath(); g.fill();
    for (let i = 0; i < 5; i++) { g.fillStyle = civ; g.beginPath(); g.arc(-0.5 + i * 0.25, -0.2, 0.05, 0, 7); g.fill(); g.fillStyle = '#d9a47a'; g.beginPath(); g.arc(-0.5 + i * 0.25, -0.28, 0.035, 0, 7); g.fill(); }
    return;
  }
  if (era === 2) { // galleon with cannon ports
    g.fillStyle = '#6e4428'; g.beginPath(); g.moveTo(-0.9, -0.3); g.lineTo(0.95, -0.22); g.quadraticCurveTo(0.7, 0.12, 0, 0.12); g.quadraticCurveTo(-0.7, 0.12, -0.9, -0.3); g.fill();
    g.fillStyle = '#2a1c12'; for (let i = 0; i < 6; i++) g.fillRect(-0.6 + i * 0.22, -0.12, 0.07, 0.06);
    g.fillStyle = civ; g.fillRect(-0.85, -0.3, 1.7, 0.05);
    for (const [x, h] of [[-0.35, 0.95], [0.25, 1.1]] as [number, number][]) {
      line(g, '#4a3324', 0.035, [[x, -0.3], [x, -0.3 - h]]);
      g.fillStyle = '#f3ecda'; g.beginPath(); g.roundRect(x - 0.28, -0.3 - h * 0.9, 0.56, h * 0.42, 0.05); g.fill(); g.beginPath(); g.roundRect(x - 0.24, -0.3 - h * 0.45, 0.48, h * 0.35, 0.05); g.fill();
      g.fillStyle = civ; g.beginPath(); g.moveTo(x, -0.3 - h); g.lineTo(x + 0.18, -0.27 - h); g.lineTo(x, -0.22 - h); g.fill();
    }
    return;
  }
  if (era === 3) { // ironclad
    g.fillStyle = '#3a3f47'; g.beginPath(); g.moveTo(-0.95, -0.16); g.lineTo(0.98, -0.16); g.lineTo(0.8, 0.08); g.lineTo(-0.8, 0.08); g.closePath(); g.fill();
    g.fillStyle = '#545b64'; g.beginPath(); g.roundRect(-0.4, -0.4, 0.75, 0.24, 0.04); g.fill();
    line(g, '#2a2d33', 0.08, [[0.2, -0.3], [0.6, -0.34]]);
    g.fillStyle = '#2a2d33'; g.fillRect(-0.2, -0.75, 0.12, 0.36); g.fillStyle = civ; g.fillRect(-0.2, -0.62, 0.12, 0.05);
    return;
  }
  if (era === 4) { // destroyer
    g.fillStyle = '#7d8790'; g.beginPath(); g.moveTo(-1, -0.16); g.lineTo(1.05, -0.2); g.lineTo(0.8, 0.08); g.lineTo(-0.85, 0.08); g.closePath(); g.fill();
    g.fillStyle = '#9aa4ad'; g.beginPath(); g.roundRect(-0.3, -0.48, 0.55, 0.32, 0.04); g.fill(); g.fillRect(-0.05, -0.75, 0.05, 0.28);
    g.fillStyle = '#6c757e'; g.beginPath(); g.arc(0.55, -0.24, 0.09, 0, 7); g.fill(); line(g, '#5d666e', 0.05, [[0.55, -0.26], [0.85, -0.3]]);
    g.fillStyle = civ; g.fillRect(-0.9, -0.18, 1.85, 0.03);
    return;
  }
  g.fillStyle = 'rgba(110,230,255,0.45)'; g.beginPath(); g.ellipse(0, 0, 1.0, 0.14, 0, 0, 7); g.fill();
  g.fillStyle = '#eef3f6'; g.beginPath(); g.moveTo(-1, -0.12); g.lineTo(0.9, -0.12); g.lineTo(1.1, -0.3); g.lineTo(-0.8, -0.4); g.closePath(); g.fill();
  g.fillStyle = '#8fdcf5'; g.beginPath(); g.ellipse(0.0, -0.44, 0.35, 0.12, 0, 0, 7); g.fill();
  g.fillStyle = civ; g.fillRect(-0.95, -0.2, 1.9, 0.04);
}

/** Small rubble pile left by destroyed buildings. */
export function drawRuin(g: Ctx, v: number) {
  g.fillStyle = 'rgba(40,30,20,0.35)'; g.beginPath(); g.ellipse(0, 0, 0.5, 0.22, 0, 0, 7); g.fill();
  const cols = ['#8d867c', '#6f6961', '#a39b90', '#5a4636'];
  for (let i = 0; i < 9; i++) {
    const a = (i * 2.4 + v * 7) % (Math.PI * 2), r = 0.08 + ((i * 37 + v * 100) % 10) / 30;
    g.fillStyle = cols[i % 4]; g.beginPath(); g.ellipse(Math.cos(a) * r * 1.4, Math.sin(a) * r * 0.5 - 0.04, 0.09, 0.06, a, 0, 7); g.fill();
  }
  line(g, '#3b2a1e', 0.04, [[-0.25, -0.02], [0.15, -0.18]]); line(g, '#3b2a1e', 0.04, [[0.2, 0.02], [-0.05, -0.12]]);
}

/** Speech bubble with an icon (heart, angry, money, sick, happy, sad, sword, question, exclaim, baby). */
export function drawBubble(g: Ctx, icon: string) {
  g.fillStyle = 'rgba(0,0,0,0.18)'; g.beginPath(); g.roundRect(-0.2, -0.38, 0.44, 0.36, 0.14); g.fill();
  g.fillStyle = '#ffffff'; g.beginPath(); g.roundRect(-0.22, -0.42, 0.44, 0.36, 0.14); g.fill();
  g.beginPath(); g.moveTo(-0.06, -0.07); g.lineTo(0.0, 0.03); g.lineTo(0.06, -0.07); g.fill();
  const cx = 0, cy = -0.24;
  const face = (col: string) => { g.fillStyle = col; g.beginPath(); g.arc(cx, cy, 0.12, 0, 7); g.fill(); g.fillStyle = '#222'; g.beginPath(); g.arc(cx - 0.04, cy - 0.025, 0.017, 0, 7); g.arc(cx + 0.04, cy - 0.025, 0.017, 0, 7); g.fill(); };
  g.lineCap = 'round';
  switch (icon) {
    case 'heart': g.fillStyle = '#ff4d6d'; g.beginPath(); g.moveTo(cx, cy + 0.1); g.bezierCurveTo(cx - 0.18, cy - 0.02, cx - 0.08, cy - 0.16, cx, cy - 0.06); g.bezierCurveTo(cx + 0.08, cy - 0.16, cx + 0.18, cy - 0.02, cx, cy + 0.1); g.fill(); break;
    case 'money': g.fillStyle = '#c98a12'; g.beginPath(); g.arc(cx, cy + 0.01, 0.11, 0, 7); g.fill(); g.fillStyle = '#ffd54a'; g.beginPath(); g.arc(cx, cy, 0.11, 0, 7); g.fill(); g.fillStyle = '#c98a12'; g.font = '0.16px FredokaB'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('$', cx, cy + 0.01); break;
    case 'angry': face('#ff6b4a'); g.strokeStyle = '#222'; g.lineWidth = 0.02; g.beginPath(); g.moveTo(cx - 0.07, cy - 0.07); g.lineTo(cx - 0.02, cy - 0.05); g.moveTo(cx + 0.07, cy - 0.07); g.lineTo(cx + 0.02, cy - 0.05); g.moveTo(cx - 0.05, cy + 0.06); g.quadraticCurveTo(cx, cy + 0.02, cx + 0.05, cy + 0.06); g.stroke(); break;
    case 'sick': face('#9bd36a'); g.strokeStyle = '#2f5a1e'; g.lineWidth = 0.02; g.beginPath(); g.moveTo(cx - 0.05, cy + 0.05); g.quadraticCurveTo(cx, cy + 0.02, cx + 0.05, cy + 0.06); g.stroke(); break;
    case 'happy': face('#ffd54a'); g.strokeStyle = '#222'; g.lineWidth = 0.02; g.beginPath(); g.arc(cx, cy + 0.01, 0.06, 0.2, Math.PI - 0.2); g.stroke(); break;
    case 'sad': face('#8ec5ff'); g.strokeStyle = '#222'; g.lineWidth = 0.02; g.beginPath(); g.arc(cx, cy + 0.08, 0.05, Math.PI + 0.3, -0.3); g.stroke(); g.fillStyle = '#3a8dde'; g.beginPath(); g.arc(cx + 0.06, cy + 0.03, 0.02, 0, 7); g.fill(); break;
    case 'sword': line(g, '#9aa3ad', 0.03, [[cx - 0.09, cy + 0.09], [cx + 0.09, cy - 0.09]]); line(g, '#9aa3ad', 0.03, [[cx + 0.09, cy + 0.09], [cx - 0.09, cy - 0.09]]); line(g, '#6b4a2a', 0.035, [[cx - 0.1, cy + 0.06], [cx - 0.06, cy + 0.1]]); line(g, '#6b4a2a', 0.035, [[cx + 0.1, cy + 0.06], [cx + 0.06, cy + 0.1]]); break;
    case 'question': case 'exclaim': g.fillStyle = icon === 'question' ? '#3a8dde' : '#ff4d4d'; g.font = '0.26px Lilita'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(icon === 'question' ? '?' : '!', cx, cy + 0.01); break;
    case 'baby': g.fillStyle = '#ffd9c2'; g.beginPath(); g.arc(cx, cy - 0.01, 0.09, 0, 7); g.fill(); g.fillStyle = '#8ec5ff'; g.beginPath(); g.arc(cx, cy - 0.06, 0.09, Math.PI, 0); g.fill(); g.fillStyle = '#222'; g.beginPath(); g.arc(cx - 0.03, cy, 0.012, 0, 7); g.arc(cx + 0.03, cy, 0.012, 0, 7); g.fill(); g.fillStyle = '#ff9fb0'; g.beginPath(); g.arc(cx, cy + 0.045, 0.018, 0, 7); g.fill(); break;
  }
}

export const civTint = (c: string) => mix(c, '#ffffff', 0.15);

/** Combat robot: gunmetal armour, civ-colour stripes, red visor and a plasma rifle. */
export function drawWarbot(g: Ctx, civ: string, frame: number, v: number) {
  if (frame === 7) { // wrecked: lying parts with sparks
    g.fillStyle = 'rgba(20,20,20,0.35)'; g.beginPath(); g.ellipse(0, 0, 0.22, 0.06, 0, 0, 7); g.fill();
    g.fillStyle = '#4a525c'; g.beginPath(); g.roundRect(-0.2, -0.08, 0.24, 0.08, 0.03); g.fill();
    g.fillStyle = '#5c6570'; g.beginPath(); g.roundRect(0.06, -0.09, 0.1, 0.08, 0.03); g.fill();
    g.fillStyle = '#ff7b3a'; g.beginPath(); g.arc(-0.05, -0.09, 0.02, 0, 7); g.fill(); return;
  }
  const walk = frame < 4, ph = (frame % 4) / 4 * Math.PI * 2, bob = walk ? Math.abs(Math.sin(ph)) * 0.02 : 0, s = walk ? Math.sin(ph) * 0.07 : 0;
  const armor = '#59636f', lite = '#7d8895';
  g.fillStyle = 'rgba(20,30,20,0.32)'; g.beginPath(); g.ellipse(0.02, 0.01, 0.13, 0.045, 0, 0, 7); g.fill();
  g.strokeStyle = '#3a4048'; g.lineWidth = 0.06; g.lineCap = 'round';
  g.beginPath(); g.moveTo(-0.04, -0.16 - bob); g.lineTo(-0.04 + s, 0); g.moveTo(0.05, -0.16 - bob); g.lineTo(0.05 - s, 0); g.stroke();
  g.fillStyle = armor; g.beginPath(); g.roundRect(-0.1, -0.38 - bob, 0.2, 0.24, 0.05); g.fill();
  g.fillStyle = lite; g.beginPath(); g.roundRect(-0.1, -0.38 - bob, 0.12, 0.08, 0.04); g.fill();
  g.fillStyle = civ; g.fillRect(-0.09, -0.27 - bob, 0.18, 0.035);
  g.fillStyle = armor; g.beginPath(); g.roundRect(-0.07, -0.52 - bob, 0.14, 0.12, 0.04); g.fill();
  g.fillStyle = '#ff3b3b'; g.beginPath(); g.roundRect(-0.05 + v * 0.02, -0.48 - bob, 0.09, 0.025, 0.012); g.fill();
  g.fillStyle = 'rgba(255,80,80,0.35)'; g.beginPath(); g.arc(0.0, -0.468 - bob, 0.05, 0, 7); g.fill();
  // plasma rifle
  g.fillStyle = '#2b3138'; g.beginPath(); g.roundRect(-0.02, -0.3 - bob, 0.3, 0.05, 0.02); g.fill();
  g.fillStyle = '#7ef0ff'; g.beginPath(); g.arc(0.27, -0.275 - bob, 0.022, 0, 7); g.fill();
}
