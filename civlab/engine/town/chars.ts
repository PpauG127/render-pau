// Close-up cartoon characters for the "In this town" Shorts (side / 3-4 view, facing right).
// Units: 1 = an adult's height is ~1.7; feet at (0, 0), up is negative y.
import type { Ctx } from '../core/platform.js';
import { shade } from '../core/math.js';
import { hash01 } from '../core/rng.js';

export interface Look {
  kind?: 'human' | 'dog' | 'baby';
  height?: number;            // 1.7 adult, 1.25 kid
  skin?: string; hair?: string; hairStyle?: 'messy' | 'short' | 'long' | 'bun' | 'bald' | 'curly' | 'spiky';
  top?: string; pants?: string; shoes?: string;
  hoodie?: boolean; coat?: boolean; glasses?: boolean; bowtie?: boolean; dress?: boolean;
  fur?: string;               // dogs
}
export type Act = 'idle' | 'walk' | 'run' | 'talk' | 'laugh' | 'point' | 'sad' | 'cheer' | 'shrug' | 'push' | 'pull' | 'think' | 'read' | 'surprised' | 'write' | 'sit' | 'hold' | 'facepalm' | 'jump';
export type Face = 'neutral' | 'happy' | 'sad' | 'surprised' | 'angry' | 'smug' | 'worried' | 'laugh' | 'focused';
export interface Pose { act: Act; face?: Face; t: number; phase?: number; talking?: boolean; look?: number }

const OUT = '#2a2230';
const LW = 0.028;
const fillOut = (g: Ctx, col: string) => { g.fillStyle = col; g.fill(); g.strokeStyle = OUT; g.lineWidth = LW; g.stroke(); };
const limb = (g: Ctx, pts: [number, number][], col: string, w: number) => {
  g.lineCap = 'round'; g.lineJoin = 'round';
  g.strokeStyle = OUT; g.lineWidth = w + LW * 2; g.beginPath(); pts.forEach(([x, y], i) => i ? g.lineTo(x, y) : g.moveTo(x, y)); g.stroke();
  g.strokeStyle = col; g.lineWidth = w; g.beginPath(); pts.forEach(([x, y], i) => i ? g.lineTo(x, y) : g.moveTo(x, y)); g.stroke();
};
const ang = (x: number, y: number, a: number, l: number): [number, number] => [x + Math.sin(a) * l, y + Math.cos(a) * l];

/** Random townsperson look (deterministic from a seed); geniuses wear glasses and coats more often. */
export function randomLook(seed: number, opts: { kid?: boolean; genius?: boolean } = {}): Look {
  const r = (k: number) => hash01(seed, k, 71);
  const skins = ['#f6d5b8', '#f1c7a1', '#d9a47a', '#b97f55', '#8d5a3b', '#6b4229'];
  const hairs = ['#2b1d14', '#4a2e1c', '#6b4226', '#c58a3c', '#e3c27a', '#8a8f99', '#b33b2a', '#1d1d24'];
  const tops = ['#4f7ad6', '#e2a33d', '#5aa67a', '#9b6bd6', '#d6546a', '#3fa7b8', '#e7e2d6', '#556070', '#f08a4b'];
  const styles: Look['hairStyle'][] = ['short', 'long', 'bun', 'curly', 'spiky', 'bald', 'messy'];
  const g = opts.genius ?? true;
  return {
    height: opts.kid ? 1.15 + r(1) * 0.15 : 1.55 + r(1) * 0.25, skin: skins[Math.floor(r(2) * skins.length)],
    hair: hairs[Math.floor(r(3) * hairs.length)], hairStyle: styles[Math.floor(r(4) * (opts.kid ? 5 : styles.length))],
    top: tops[Math.floor(r(5) * tops.length)], pants: ['#3d4a5c', '#5b4a3a', '#2f3640', '#6b6f78', '#3d5a80'][Math.floor(r(6) * 5)], shoes: '#3a2a22',
    glasses: g && r(7) < 0.65, coat: g && !opts.kid && r(8) < 0.35, bowtie: g && r(9) < 0.3, dress: r(10) < 0.25,
  };
}

/** Draw a character. flip mirrors (faces left). */
export function drawChar(g: Ctx, L: Look, p: Pose, flip = false) {
  g.save(); if (flip) g.scale(-1, 1);
  if (L.kind === 'dog') drawDog(g, L, p);
  else drawHuman(g, L, p);
  g.restore();
}

function drawHuman(g: Ctx, L: Look, p: Pose) {
  const H = L.height ?? 1.7, kid = H < 1.4, k = H / 1.7;
  const skin = L.skin ?? '#f1c7a1', top = L.top ?? '#4f7ad6', pants = L.pants ?? '#3d4a5c', shoes = L.shoes ?? '#3a2a22';
  const t = p.t, act = p.act;
  const walk = act === 'walk' || act === 'run', run = act === 'run';
  const ph = (p.phase ?? t * (run ? 2.6 : 1.7)) * Math.PI * 2;
  // body motion
  let bob = walk ? Math.abs(Math.sin(ph)) * 0.035 * k : Math.sin(t * 2.2) * 0.006;
  let lean = act === 'push' ? 0.28 : act === 'pull' ? -0.3 : run ? 0.18 : act === 'sad' ? 0.06 : act === 'laugh' ? -0.08 + Math.sin(t * 18) * 0.03 : 0;
  if (act === 'cheer' || act === 'jump') bob += Math.abs(Math.sin(t * 7)) * 0.12 * k;
  if (act === 'surprised') bob += Math.max(0, Math.sin(Math.min(1, (t % 10) * 3) * Math.PI)) * 0.06;
  const legL = 0.34 * H * (kid ? 0.9 : 1), torso = 0.3 * H, headR = (kid ? 0.19 : 0.17) * H * (kid ? 1.12 : 1);
  const hipY = -legL - bob, shY = hipY - torso;
  // shadow
  g.fillStyle = 'rgba(0,0,0,0.18)'; g.beginPath(); g.ellipse(0, 0, 0.24 * k, 0.05 * k, 0, 0, 7); g.fill();
  // legs
  const sw = walk ? Math.sin(ph) * (run ? 0.7 : 0.45) : act === 'push' ? 0.35 : act === 'pull' ? -0.25 : 0;
  const legW = 0.085 * k, foot = (x: number, y: number, back: boolean) => { g.beginPath(); g.ellipse(x + 0.05 * k, y - 0.025 * k, 0.08 * k, 0.045 * k, 0, 0, 7); fillOut(g, back ? shade(shoes, 0.8) : shoes); };
  const legPts = (s: number, knee: number): [number, number][] => { const [kx, ky] = ang(0.02, hipY, s, legL * 0.5); return [[0.02, hipY], [kx + knee, ky], ang(kx + knee, ky, s * 0.4, legL * 0.5)]; };
  if (act === 'sit') {
    limb(g, [[0, hipY], [0.3 * k, hipY], [0.3 * k, -0.02]], shade(pants, 0.85), legW); foot(0.3 * k, 0, true);
  } else {
    const back = legPts(-sw, walk ? Math.max(0, -Math.sin(ph)) * 0.05 : 0), front = legPts(sw, walk ? Math.max(0, Math.sin(ph)) * 0.05 : 0);
    limb(g, back, shade(pants, 0.82), legW); foot(back[2][0], back[2][1], true);
    if (L.dress) { /* drawn with the body */ } else limb(g, front, pants, legW);
    foot(front[2][0], front[2][1], false);
    if (L.dress) limb(g, front, skin, legW * 0.7);
  }
  // back arm
  const arms = armAngles(act, t, ph, walk);
  const shX = 0.0, armL = 0.3 * H;
  const arm = (a1: number, a2: number, front: boolean) => {
    const [ex, ey] = ang(shX + (front ? 0.04 : -0.04), shY + 0.05, a1, armL * 0.5), [hx, hy] = ang(ex, ey, a1 + a2, armL * 0.48);
    limb(g, [[shX + (front ? 0.04 : -0.04), shY + 0.05], [ex, ey], [hx, hy]], front ? top : shade(top, 0.8), 0.075 * k);
    g.beginPath(); g.arc(hx, hy, 0.045 * k, 0, 7); fillOut(g, front ? skin : shade(skin, 0.9));
    return [hx, hy] as [number, number];
  };
  g.save(); g.translate(0, hipY); g.rotate(lean); g.translate(0, -hipY);
  arm(arms[2], arms[3], false);
  // torso
  const tw = 0.15 * H * (kid ? 1.05 : 1);
  g.beginPath(); g.roundRect(-tw, shY, tw * 2, torso + 0.04, 0.07 * k);
  fillOut(g, L.coat ? '#f4f4f2' : top);
  if (L.dress) { g.beginPath(); g.moveTo(-tw, hipY - 0.02); g.lineTo(tw, hipY - 0.02); g.lineTo(tw * 1.35, hipY + legL * 0.45); g.lineTo(-tw * 1.35, hipY + legL * 0.45); g.closePath(); fillOut(g, top); }
  if (L.coat) { g.fillStyle = top; g.fillRect(-tw * 0.25, shY + 0.02, tw * 0.5, torso * 0.8); g.strokeStyle = OUT; g.lineWidth = LW * 0.7; g.beginPath(); g.moveTo(0, shY + 0.02); g.lineTo(0, hipY + 0.03); g.stroke(); }
  if (L.hoodie) { g.fillStyle = shade(top, 0.85); g.beginPath(); g.roundRect(-tw * 0.55, shY + torso * 0.45, tw * 1.1, torso * 0.3, 0.03); g.fill(); g.strokeStyle = '#fff'; g.lineWidth = 0.012; g.beginPath(); g.moveTo(-0.03, shY + 0.03); g.lineTo(-0.035, shY + 0.12); g.moveTo(0.03, shY + 0.03); g.lineTo(0.035, shY + 0.12); g.stroke(); }
  if (L.bowtie) { g.fillStyle = '#c23b3b'; g.beginPath(); g.moveTo(0, shY + 0.02); g.lineTo(-0.05, shY - 0.01); g.lineTo(-0.05, shY + 0.05); g.closePath(); g.moveTo(0, shY + 0.02); g.lineTo(0.05, shY - 0.01); g.lineTo(0.05, shY + 0.05); g.closePath(); g.fill(); }
  // head
  let hy = shY - headR * 0.92, hx = 0.01, tilt = 0;
  if (act === 'sad') { hy += 0.03; tilt = 0.25; } if (act === 'laugh') tilt = -0.25; if (act === 'think') tilt = -0.15; if (act === 'read') tilt = 0.18;
  if (act === 'talk' || p.talking) tilt += Math.sin(t * 6) * 0.04;
  if (L.hoodie) { g.beginPath(); g.ellipse(hx - headR * 0.55, hy + headR * 0.55, headR * 0.7, headR * 0.5, -0.3, 0, 7); fillOut(g, shade(top, 0.82)); }
  g.save(); g.translate(hx, hy); g.rotate(tilt);
  head(g, L, p, headR, kid);
  g.restore();
  // front arm
  const hand = arm(arms[0], arms[1], true);
  void hand;
  g.restore();
}

/** [frontUpper, frontLower, backUpper, backLower] angles (0 = straight down, positive = forward). */
function armAngles(act: Act, t: number, ph: number, walk: boolean): [number, number, number, number] {
  const s = Math.sin(ph);
  switch (act) {
    case 'walk': case 'run': return [-s * 0.6, 0.3, s * 0.6, 0.3];
    case 'point': return [1.45, 0.05, -0.15, 0.2];
    case 'cheer': case 'jump': return [2.7 + Math.sin(t * 7) * 0.2, 0.2, 2.5 - Math.sin(t * 7) * 0.2, 0.2];
    case 'shrug': return [0.5, 1.3, -0.5, 1.2];
    case 'push': return [1.4, 0.15, 1.25, 0.2];
    case 'pull': return [1.5, -0.1, 1.35, -0.05];
    case 'think': return [0.4, 2.3, -0.1, 0.2];
    case 'facepalm': return [0.6, 2.4, -0.1, 0.2];
    case 'laugh': return [0.4, 1.7, -0.3, 0.4];
    case 'sad': return [0.05, 0.1, -0.05, 0.1];
    case 'surprised': return [1.9, 0.7, -1.7, -0.6];
    case 'talk': return [0.6 + Math.sin(t * 3) * 0.35, 0.8, -0.1, 0.2];
    case 'write': return [1.7 + Math.sin(t * 9) * 0.12, 0.6 + Math.cos(t * 9) * 0.15, -0.1, 0.2];
    case 'read': case 'hold': return [0.9, 1.0, 0.8, 1.1];
    case 'sit': return [0.6, 0.8, 0.4, 0.8];
    default: return [0.08 + Math.sin(t * 2.2) * 0.02, 0.12, -0.08, 0.12];
  }
}

function head(g: Ctx, L: Look, p: Pose, R: number, kid: boolean) {
  const skin = L.skin ?? '#f1c7a1', hair = L.hair ?? '#4a2e1c', st = L.hairStyle ?? 'short';
  // hair behind
  if (st === 'long' || st === 'bun') { g.beginPath(); g.ellipse(-R * 0.25, R * 0.25, R * 0.95, R * 1.15, 0, 0, 7); fillOut(g, hair); }
  // ear + head
  g.beginPath(); g.ellipse(0, 0, R, R * 1.02, 0, 0, 7); fillOut(g, skin);
  g.beginPath(); g.ellipse(-R * 0.35, R * 0.08, R * 0.16, R * 0.22, 0, 0, 7); fillOut(g, shade(skin, 0.93));
  // face
  const face = p.face ?? faceFor(p.act);
  const ex1 = R * 0.28, ex2 = R * 0.72, ey = -R * 0.05, er = R * (kid ? 0.2 : 0.17);
  const blink = (p.t + hash01(R, 3) * 3) % 3.4 < 0.12 || face === 'laugh';
  const look = p.look ?? 0;
  for (const [ex, s] of [[ex1, 0.92], [ex2, 1]] as const) {
    if (blink) { g.strokeStyle = OUT; g.lineWidth = LW * 1.2; g.beginPath(); if (face === 'laugh' || face === 'happy') g.arc(ex, ey + er * 0.3, er * 0.7, Math.PI * 1.15, Math.PI * 1.85); else { g.moveTo(ex - er * 0.8, ey); g.lineTo(ex + er * 0.8, ey); } g.stroke(); continue; }
    const wide = face === 'surprised' ? 1.25 : face === 'focused' || face === 'smug' ? 0.7 : 1;
    g.beginPath(); g.ellipse(ex, ey, er * 0.85 * s, er * 1.1 * wide, 0, 0, 7); fillOut(g, '#ffffff');
    g.fillStyle = '#2a2230'; g.beginPath(); g.arc(ex + er * 0.25 + look * er * 0.3, ey + er * 0.1 + (face === 'sad' ? er * 0.25 : 0), er * 0.48 * (face === 'surprised' ? 0.8 : 1), 0, 7); g.fill();
    g.fillStyle = '#fff'; g.beginPath(); g.arc(ex + er * 0.4 + look * er * 0.3, ey - er * 0.15, er * 0.16, 0, 7); g.fill();
    if (face === 'smug' || face === 'focused') { g.fillStyle = skin; g.fillRect(ex - er, ey - er * 1.3, er * 2, er * 0.75); g.strokeStyle = OUT; g.lineWidth = LW; g.beginPath(); g.moveTo(ex - er * 0.85, ey - er * 0.55); g.lineTo(ex + er * 0.85, ey - er * 0.55); g.stroke(); }
  }
  // brows
  const by = ey - er * 1.55, bt = { sad: [0.35, -0.35], worried: [0.3, -0.3], angry: [-0.4, 0.4], surprised: [0, 0], focused: [-0.2, 0.2] }[face as string] ?? [0, 0];
  g.strokeStyle = shade(hair, 0.8); g.lineWidth = LW * 1.5; g.lineCap = 'round';
  for (const [ex, sgn] of [[ex1, 1], [ex2, -1]] as const) { const lift = face === 'surprised' ? -er * 0.5 : 0; g.beginPath(); g.moveTo(ex - er * 0.7, by + lift + bt[0] * er * sgn); g.lineTo(ex + er * 0.7, by + lift + bt[1] * er * sgn); g.stroke(); }
  // nose + blush
  g.fillStyle = shade(skin, 0.88); g.beginPath(); g.ellipse(R * 0.95, R * 0.1, R * 0.11, R * 0.09, 0, 0, 7); g.fill();
  g.fillStyle = 'rgba(240,110,110,0.28)'; g.beginPath(); g.ellipse(R * 0.62, R * 0.32, R * 0.15, R * 0.08, 0, 0, 7); g.fill();
  // mouth
  const mx = R * 0.55, my = R * 0.48, talk = p.talking || p.act === 'talk';
  const open = talk ? 0.35 + 0.65 * Math.abs(Math.sin(p.t * 11)) : 0;
  g.strokeStyle = OUT; g.lineWidth = LW * 1.2;
  if (face === 'laugh' || (face === 'happy' && talk) || face === 'surprised' || open > 0.2) {
    const h = face === 'laugh' ? R * 0.28 : face === 'surprised' ? R * 0.22 : R * 0.18 * open + R * 0.04;
    g.beginPath(); if (face === 'surprised') g.ellipse(mx, my, R * 0.1, h * 0.7, 0, 0, 7); else { g.moveTo(mx - R * 0.2, my - h * 0.2); g.quadraticCurveTo(mx, my + h * 1.3, mx + R * 0.2, my - h * 0.2); g.closePath(); }
    fillOut(g, '#7a2a33'); if (face !== 'surprised') { g.fillStyle = '#f07a85'; g.beginPath(); g.ellipse(mx, my + h * 0.55, R * 0.08, h * 0.25, 0, 0, 7); g.fill(); }
  } else {
    g.beginPath();
    if (face === 'sad' || face === 'worried') g.arc(mx, my + R * 0.14, R * 0.15, Math.PI * 1.2, Math.PI * 1.8);
    else if (face === 'angry' || face === 'focused') { g.moveTo(mx - R * 0.14, my); g.lineTo(mx + R * 0.14, my); }
    else if (face === 'smug') { g.moveTo(mx - R * 0.15, my); g.quadraticCurveTo(mx, my + R * 0.06, mx + R * 0.18, my - R * 0.06); }
    else g.arc(mx, my - R * 0.1, R * 0.17, Math.PI * 0.2, Math.PI * 0.8);
    g.stroke();
  }
  // hair on top
  g.fillStyle = hair; g.strokeStyle = OUT; g.lineWidth = LW;
  if (st !== 'bald') {
    g.beginPath();
    if (st === 'messy' || st === 'spiky') { g.moveTo(-R * 1.0, R * 0.05); for (let i = 0; i <= 8; i++) { const a = Math.PI * (1.05 + i / 8 * 0.95), rr = R * (i % 2 ? 1.08 : st === 'spiky' ? 1.38 : 1.25); g.lineTo(Math.cos(a) * rr, Math.sin(a) * rr - R * 0.05); } g.lineTo(R * 0.6, -R * 0.55); g.quadraticCurveTo(R * 0.1, -R * 0.45, -R * 0.4, -R * 0.2); g.closePath(); }
    else if (st === 'curly') { for (let i = 0; i < 7; i++) { const a = Math.PI * (1.0 + i / 6 * 0.95); g.moveTo(Math.cos(a) * R * 0.95 + R * 0.24, Math.sin(a) * R * 0.95); g.arc(Math.cos(a) * R * 0.95, Math.sin(a) * R * 0.95, R * 0.24, 0, 7); } }
    else { g.moveTo(-R * 1.02, R * 0.25); g.quadraticCurveTo(-R * 1.15, -R * 1.15, R * 0.35, -R * 1.02); g.quadraticCurveTo(R * 0.85, -R * 0.85, R * 0.95, -R * 0.4); g.quadraticCurveTo(R * 0.3, -R * 0.6, -R * 0.35, -R * 0.2); g.lineTo(-R * 0.55, R * 0.35); g.closePath(); }
    g.fill(); g.stroke();
    if (st === 'bun') { g.beginPath(); g.arc(-R * 0.55, -R * 0.95, R * 0.32, 0, 7); fillOut(g, hair); }
  } else { g.fillStyle = hair; g.beginPath(); g.ellipse(-R * 0.75, R * 0.0, R * 0.2, R * 0.35, 0.3, 0, 7); g.fill(); }
  if (L.glasses) {
    g.strokeStyle = '#222'; g.lineWidth = LW * 1.3;
    for (const ex of [ex1, ex2]) { g.beginPath(); g.ellipse(ex, ey, er * 1.25, er * 1.15, 0, 0, 7); g.stroke(); }
    g.beginPath(); g.moveTo(ex1 + er * 1.25, ey); g.lineTo(ex2 - er * 1.25, ey); g.moveTo(ex1 - er * 1.25, ey); g.lineTo(-R * 0.4, ey - er * 0.2); g.stroke();
    g.fillStyle = 'rgba(200,230,255,0.25)'; for (const ex of [ex1, ex2]) { g.beginPath(); g.ellipse(ex, ey, er * 1.2, er * 1.1, 0, 0, 7); g.fill(); }
  }
}

function faceFor(a: Act): Face {
  return ({ laugh: 'laugh', sad: 'sad', cheer: 'happy', jump: 'happy', surprised: 'surprised', push: 'focused', pull: 'focused', think: 'neutral', read: 'focused', write: 'focused', facepalm: 'worried', shrug: 'neutral' } as Record<string, Face>)[a] ?? 'neutral';
}

function drawDog(g: Ctx, L: Look, p: Pose) {
  const fur = L.fur ?? '#c98d52', t = p.t, walk = p.act === 'walk' || p.act === 'run', ph = t * 2.4 * Math.PI * 2;
  g.fillStyle = 'rgba(0,0,0,0.18)'; g.beginPath(); g.ellipse(0, 0, 0.3, 0.05, 0, 0, 7); g.fill();
  const sit = p.act === 'sit' || p.act === 'think';
  for (const [x, d] of [[-0.18, 1], [0.15, -1]] as const) { const s = walk ? Math.sin(ph) * 0.3 * d : 0; limb(g, [[x, sit && x < 0 ? -0.08 : -0.2], [x + Math.sin(s) * 0.2, 0]], shade(fur, 0.85), 0.07); }
  g.save(); if (sit) { g.translate(-0.1, -0.05); g.rotate(-0.5); g.translate(0.1, 0.05); }
  g.beginPath(); g.ellipse(0, -0.26, 0.26, 0.13, 0, 0, 7); fillOut(g, fur);
  limb(g, [[-0.24, -0.3], [-0.36, -0.42 + Math.sin(t * 12) * 0.04]], fur, 0.05);
  g.restore();
  const hx = 0.24, hy = sit ? -0.55 : -0.42;
  g.beginPath(); g.ellipse(hx, hy, 0.15, 0.14, 0, 0, 7); fillOut(g, fur);
  g.beginPath(); g.ellipse(hx + 0.15, hy + 0.04, 0.09, 0.07, 0, 0, 7); fillOut(g, shade(fur, 1.15));
  g.fillStyle = '#2a2230'; g.beginPath(); g.arc(hx + 0.23, hy + 0.01, 0.03, 0, 7); g.fill();
  g.beginPath(); g.arc(hx + 0.06, hy - 0.04, 0.025, 0, 7); g.fill();
  g.beginPath(); g.ellipse(hx - 0.08, hy - 0.02, 0.06, 0.12, 0.4, 0, 7); fillOut(g, shade(fur, 0.7));
  if (L.glasses) { g.strokeStyle = '#222'; g.lineWidth = LW; g.beginPath(); g.arc(hx + 0.06, hy - 0.04, 0.055, 0, 7); g.stroke(); }
}
