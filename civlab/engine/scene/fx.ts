// Stateless visual effects: every particle position is a closed-form function
// of (seed, time), so effects look identical in any process and when scrubbing.
import type { Ctx } from '../core/platform.js';
import { custom, blit } from '../art/sprites.js';
import { hash01 } from '../core/rng.js';
import { clamp, easeOut } from '../core/math.js';

const puff = (col: string) => custom(`puff:${col}`, [-1, -1, 1, 1], g => {
  const gr = g.createRadialGradient(0, 0, 0, 0, 0, 1); gr.addColorStop(0, col); gr.addColorStop(0.55, col.replace(/[\d.]+\)$/, '0.55)')); gr.addColorStop(1, col.replace(/[\d.]+\)$/, '0)'));
  g.fillStyle = gr; g.beginPath(); g.arc(0, 0, 1, 0, 7); g.fill();
}, 32);
const SMOKE = 'rgba(235,235,235,1)', DARK = 'rgba(90,90,95,1)', DUST = 'rgba(214,190,150,1)', FIRE = 'rgba(255,170,60,1)', GLOW = 'rgba(255,240,170,1)';

/** Chimney smoke at screen (sx, sy). z = px per screen unit. */
export function smoke(g: Ctx, sx: number, sy: number, z: number, t: number, seed: number, dark = false, amount = 1) {
  const every = 0.6 / amount, n = 7;
  const k0 = Math.floor(t / every);
  const sp = puff(dark ? DARK : SMOKE);
  for (let i = 0; i < n; i++) {
    const k = k0 - i, age = t - k * every; const life = n * every;
    if (age < 0 || age > life) continue;
    const u = age / life, r = hash01(seed, k);
    const x = sx + (age * 0.25 + Math.sin(age * 1.3 + r * 6) * 0.05) * z;
    const y = sy - age * 0.38 * z;
    const rad = (0.12 + u * 0.32) * z * (0.8 + r * 0.4);
    blit(g, sp, x, y, rad, false, (1 - u) * (dark ? 0.5 : 0.42) * clamp(age / 0.3));
  }
}

/** Construction dust around a footprint centre while building. */
export function dust(g: Ctx, sx: number, sy: number, z: number, t: number, seed: number, w = 1) {
  const sp = puff(DUST);
  for (let i = 0; i < 6; i++) {
    const per = 0.9, ph = hash01(seed, i) * per, age = (t + ph) % per, u = age / per;
    const a = hash01(seed, i, 2) * Math.PI * 2;
    blit(g, sp, sx + Math.cos(a) * (0.25 + u * 0.5) * w * z, sy + Math.sin(a) * (0.1 + u * 0.2) * w * z - u * 0.15 * z, (0.08 + u * 0.14) * z, false, (1 - u) * 0.6);
  }
}

/** One-shot puff burst (finished building / restyle). */
export function poof(g: Ctx, sx: number, sy: number, z: number, age: number, seed: number, w = 1) {
  if (age < 0 || age > 0.9) return;
  const u = easeOut(age / 0.9), sp = puff(DUST);
  for (let i = 0; i < 10; i++) {
    const a = i / 10 * Math.PI * 2 + hash01(seed, i);
    blit(g, sp, sx + Math.cos(a) * u * 0.7 * w * z, sy + Math.sin(a) * u * 0.32 * w * z, (0.1 + u * 0.12) * z, false, (1 - age / 0.9) * 0.7);
  }
}

export function fire(g: Ctx, sx: number, sy: number, z: number, t: number, seed: number, size = 1) {
  const sp = puff(FIRE), gl = puff(GLOW);
  blit(g, puff('rgba(255,140,40,1)'), sx, sy - 0.1 * z * size, 0.55 * z * size, false, 0.25);
  for (let i = 0; i < 7; i++) {
    const per = 0.55, ph = hash01(seed, i) * per, age = (t + ph) % per, u = age / per;
    const x = sx + (hash01(seed, i, 3) - 0.5) * 0.35 * z * size + Math.sin(t * 9 + i) * 0.03 * z;
    blit(g, i % 3 ? sp : gl, x, sy - u * 0.55 * z * size, (0.16 - u * 0.1) * z * size, false, (1 - u) * 0.9);
  }
  smoke(g, sx, sy - 0.5 * z * size, z, t, seed, true, 1.4);
}

/** Coin shower: gold coins pop up and fall with spin. */
export function coins(g: Ctx, sx: number, sy: number, z: number, age: number, seed: number, n = 16) {
  if (age < 0 || age > 2) return;
  for (let i = 0; i < n; i++) {
    const d = hash01(seed, i) * 0.4, a = age - d; if (a < 0) continue;
    const vx = (hash01(seed, i, 1) - 0.5) * 2.2, vy = -2.6 - hash01(seed, i, 2) * 1.6;
    const x = sx + vx * a * z * 0.6, y = sy + (vy * a + 4.2 * a * a) * z * 0.6;
    const spin = Math.abs(Math.cos(a * 10 + i)), r = 0.09 * z;
    const al = clamp((2 - age) / 0.4);
    g.globalAlpha = al;
    g.fillStyle = '#c98a12'; g.beginPath(); g.ellipse(x, y + r * 0.15, r * Math.max(0.2, spin), r, 0, 0, 7); g.fill();
    g.fillStyle = '#ffd54a'; g.beginPath(); g.ellipse(x, y, r * Math.max(0.2, spin), r, 0, 0, 7); g.fill();
    if (spin > 0.7) { g.fillStyle = '#fff6c4'; g.beginPath(); g.ellipse(x - r * 0.3 * spin, y - r * 0.3, r * 0.25 * spin, r * 0.25, 0, 0, 7); g.fill(); }
    g.globalAlpha = 1;
  }
}

/** Era-up celebration: expanding light ring + rays. */
export function eraBurst(g: Ctx, sx: number, sy: number, z: number, age: number, color: string) {
  if (age < 0 || age > 2.2) return;
  const u = easeOut(age / 2.2), a = 1 - age / 2.2;
  g.save();
  g.globalAlpha = a * 0.8; g.strokeStyle = '#fff4c2'; g.lineWidth = 0.12 * z * a;
  g.beginPath(); g.ellipse(sx, sy, u * 5 * z, u * 5 * z * 0.58, 0, 0, 7); g.stroke();
  g.globalAlpha = a * 0.5; g.strokeStyle = color; g.lineWidth = 0.08 * z * a;
  g.beginPath(); g.ellipse(sx, sy, u * 3.6 * z, u * 3.6 * z * 0.58, 0, 0, 7); g.stroke();
  const gl = puff(GLOW); blit(g, gl, sx, sy - 1.5 * z, (1 + u * 2) * z, false, a * 0.5);
  for (let i = 0; i < 10; i++) {
    const ang = i / 10 * Math.PI * 2 + age * 0.3;
    g.globalAlpha = a * 0.35; g.strokeStyle = '#fffbe0'; g.lineWidth = 0.1 * z;
    g.beginPath(); g.moveTo(sx + Math.cos(ang) * 0.8 * z, sy - 1.5 * z + Math.sin(ang) * 0.8 * z); g.lineTo(sx + Math.cos(ang) * (1.5 + u * 3) * z, sy - 1.5 * z + Math.sin(ang) * (1.5 + u * 3) * z); g.stroke();
  }
  g.restore();
}

/** Screen-space rain / snow. intensity 0..1 */
export function precipitation(g: Ctx, W: number, H: number, t: number, kind: 'rain' | 'snow', intensity: number) {
  if (intensity <= 0) return;
  const n = Math.floor((kind === 'rain' ? 420 : 260) * intensity * (W * H) / (1920 * 1080));
  g.save();
  if (kind === 'rain') { g.strokeStyle = 'rgba(210,225,255,0.55)'; g.lineWidth = 1.6 * Math.min(W, H) / 1080; g.beginPath(); }
  else g.fillStyle = 'rgba(255,255,255,0.9)';
  for (let i = 0; i < n; i++) {
    const sp = kind === 'rain' ? 1400 : 120, x0 = hash01(i, 1) * (W + 200), y0 = hash01(i, 2) * H;
    const y = (y0 + t * sp * (0.8 + hash01(i, 3) * 0.4)) % (H + 40) - 20;
    const x = (x0 - t * (kind === 'rain' ? 300 : 30) + Math.sin(t + i) * (kind === 'snow' ? 20 : 0)) % (W + 200);
    const xx = x < 0 ? x + W + 200 : x;
    if (kind === 'rain') { g.moveTo(xx, y); g.lineTo(xx - 6 * H / 1080, y + 26 * H / 1080); }
    else { g.beginPath(); g.arc(xx, y, (1.5 + hash01(i, 4) * 2.5) * Math.min(W, H) / 1080, 0, 7); g.fill(); }
  }
  if (kind === 'rain') g.stroke();
  g.restore();
}

/** Small birds crossing the sky in V-formation (screen space, ambient). */
export function birds(g: Ctx, W: number, H: number, t: number, seed: number) {
  const per = 26, kk = Math.floor(t / per), age = t - kk * per;
  if (hash01(seed, kk) < 0.35) return;
  const y0 = H * (0.15 + hash01(seed, kk, 1) * 0.5), dir = hash01(seed, kk, 2) > 0.5 ? 1 : -1;
  const x0 = dir > 0 ? -100 + age * (W + 200) / 14 : W + 100 - age * (W + 200) / 14;
  const k = Math.min(W, H) / 1080; g.strokeStyle = 'rgba(40,40,50,0.7)'; g.lineWidth = 2 * k;
  for (let i = 0; i < 5; i++) {
    const x = x0 - dir * (Math.abs(i - 2) * 22 + i * 4) * k, y = y0 + (Math.abs(i - 2) * 14 + i * 2) * k, f = Math.sin(t * 10 + i) * 5 * k;
    g.beginPath(); g.moveTo(x - 8 * k, y - f); g.quadraticCurveTo(x - 4 * k, y - 4 * k, x, y); g.quadraticCurveTo(x + 4 * k, y - 4 * k, x + 8 * k, y - f); g.stroke();
  }
}

export { puff };

/** Explosion: flash, fireball, smoke column, debris and a shock ring. age 0..1.3 s. */
export function explosion(g: Ctx, sx: number, sy: number, z: number, age: number, seed: number, size = 1) {
  if (age < 0 || age > 1.6) return;
  const u = age / 1.6, k = size * z;
  if (age < 0.25) blit(g, puff('rgba(255,250,220,1)'), sx, sy - 0.2 * k, (0.5 + age * 3) * k, false, 1 - age / 0.25);
  g.save(); g.globalAlpha = Math.max(0, 0.6 - u * 0.9); g.strokeStyle = '#fff2c8'; g.lineWidth = 0.05 * k;
  g.beginPath(); g.ellipse(sx, sy, (0.3 + u * 1.6) * k, (0.3 + u * 1.6) * k * 0.58, 0, 0, 7); g.stroke(); g.restore();
  const fire = puff('rgba(255,140,40,1)'), dark = puff('rgba(70,62,58,1)');
  for (let i = 0; i < 8; i++) {
    const a = hash01(seed, i) * Math.PI * 2, r = (0.15 + hash01(seed, i, 1) * 0.35) * k * Math.min(1, age * 4);
    if (age < 0.7) blit(g, fire, sx + Math.cos(a) * r, sy - 0.25 * k + Math.sin(a) * r * 0.6 - age * 0.5 * k, (0.25 - age * 0.2) * k, false, 1 - age / 0.7);
    blit(g, dark, sx + Math.cos(a) * r * 1.3, sy - (0.3 + age * 0.9) * k + Math.sin(a) * r * 0.4, (0.18 + u * 0.35) * k, false, (1 - u) * 0.55 * clamp(age / 0.2));
  }
  g.fillStyle = '#3b3029';
  for (let i = 0; i < 10; i++) {
    const a = hash01(seed, i, 5) * Math.PI * 2, v = 1.5 + hash01(seed, i, 6) * 1.5;
    const x = sx + Math.cos(a) * v * age * k * 0.8, y = sy - 0.2 * k + (Math.sin(a) * 0.4 * v * age - v * age + 4 * age * age) * k * 0.6;
    if (age < 0.9) { g.globalAlpha = 1 - age / 0.9; g.fillRect(x, y, 0.05 * k, 0.05 * k); }
  }
  g.globalAlpha = 1;
}

/** Projectile in flight between two screen points (u = 0..1). */
export function projectile(g: Ctx, kind: string, x0: number, y0: number, x1: number, y1: number, u: number, z: number, color: string) {
  const arc = kind === 'arrow' ? 0.9 : kind === 'shell' ? 1.6 : 0;
  const pt = (k: number) => [x0 + (x1 - x0) * k, y0 + (y1 - y0) * k - Math.sin(k * Math.PI) * arc * z] as const;
  const [x, y] = pt(u);
  if (kind === 'laser') {
    if (u > 0.95) return;
    g.save(); g.globalCompositeOperation = 'lighter'; g.strokeStyle = 'rgba(90,230,255,0.9)'; g.lineWidth = 0.05 * z;
    g.beginPath(); g.moveTo(x0, y0 - 0.3 * z); g.lineTo(x1, y1 - 0.25 * z); g.stroke();
    g.strokeStyle = 'rgba(255,255,255,0.9)'; g.lineWidth = 0.02 * z; g.stroke(); g.restore(); return;
  }
  if (kind === 'bullet') {
    const [bx, by] = pt(Math.max(0, u - 0.25));
    g.strokeStyle = 'rgba(255,230,150,0.95)'; g.lineWidth = 0.03 * z; g.beginPath(); g.moveTo(bx, by - 0.3 * z); g.lineTo(x, y - 0.3 * z); g.stroke();
    if (u < 0.3) blit(g, puff('rgba(255,220,140,1)'), x0, y0 - 0.3 * z, 0.12 * z, false, 1 - u / 0.3);
    if (u < 0.6) blit(g, puff('rgba(235,235,235,1)'), x0 + 0.05 * z, y0 - 0.32 * z, (0.12 + u * 0.2) * z, false, 0.4 * (1 - u / 0.6));
    return;
  }
  if (kind === 'arrow') {
    const [px, py] = pt(Math.max(0, u - 0.04)); const ang = Math.atan2(y - py, x - px);
    g.save(); g.translate(x, y - 0.3 * z); g.rotate(ang); g.strokeStyle = '#5a4030'; g.lineWidth = 0.02 * z; g.beginPath(); g.moveTo(-0.22 * z, 0); g.lineTo(0, 0); g.stroke();
    g.fillStyle = '#ddd'; g.beginPath(); g.moveTo(0.04 * z, 0); g.lineTo(-0.02 * z, -0.025 * z); g.lineTo(-0.02 * z, 0.025 * z); g.fill(); g.restore(); return;
  }
  // shell / stone
  g.fillStyle = '#2a2a2e'; g.beginPath(); g.arc(x, y - 0.3 * z, 0.06 * z, 0, 7); g.fill();
  blit(g, puff('rgba(200,200,200,1)'), x - (x1 - x0) * 0.03, y - 0.3 * z, 0.08 * z, false, 0.35);
  void color;
}

/** Meteor streak falling towards (sx, sy) — u 0..1 until impact. */
export function meteor(g: Ctx, sx: number, sy: number, z: number, u: number, W: number) {
  const fx = sx - W * 0.5 * (1 - u), fy = sy - W * 0.7 * (1 - u);
  const tail = 0.25;
  const gx = sx - W * 0.5 * (1 - Math.max(0, u - tail)), gy = sy - W * 0.7 * (1 - Math.max(0, u - tail));
  const gr = g.createLinearGradient(gx, gy, fx, fy); gr.addColorStop(0, 'rgba(255,160,60,0)'); gr.addColorStop(1, 'rgba(255,230,160,0.95)');
  g.strokeStyle = gr; g.lineWidth = 0.35 * z; g.lineCap = 'round'; g.beginPath(); g.moveTo(gx, gy); g.lineTo(fx, fy); g.stroke();
  blit(g, puff('rgba(255,240,200,1)'), fx, fy, 0.45 * z, false, 1);
}

/** Volcano eruption at a mountain peak: glow, ash column, lava bombs. */
export function eruption(g: Ctx, sx: number, sy: number, z: number, t: number, age: number, dur: number, seed: number) {
  const k = clamp(age / 1.5) * clamp((dur - age) / 3);
  if (k <= 0) return;
  blit(g, puff('rgba(255,110,30,1)'), sx, sy, 1.2 * z, false, 0.5 * k);
  for (let i = 0; i < 4; i++) smoke(g, sx + (i - 1.5) * 0.3 * z, sy - 0.2 * z, z * 2.4, t + i * 0.37, seed + i, true, 1.2 * k);
  for (let i = 0; i < 10; i++) {
    const per = 1.6, ph = hash01(seed, i) * per, a = (t + ph) % per, vx = (hash01(seed, i, 1) - 0.5) * 3;
    const x = sx + vx * a * z, y = sy - (3.2 * a - 3 * a * a) * z;
    blit(g, puff('rgba(255,150,40,1)'), x, y, 0.12 * z, false, k * (1 - a / per));
  }
}

/** Ground crater (drawn over terrain). */
export function crater(g: Ctx, sx: number, sy: number, z: number, size: number, a: number) {
  g.save(); g.globalAlpha = a;
  g.fillStyle = 'rgba(60,45,35,0.75)'; g.beginPath(); g.ellipse(sx, sy, 1.4 * size * z, 0.8 * size * z, 0, 0, 7); g.fill();
  g.fillStyle = 'rgba(30,22,18,0.8)'; g.beginPath(); g.ellipse(sx, sy + 0.05 * z, 0.9 * size * z, 0.48 * size * z, 0, 0, 7); g.fill();
  g.restore();
}

/** Firework bursts over (sx, sy) — additive coloured sparks. */
export function fireworks(g: Ctx, sx: number, sy: number, z: number, t: number, t0: number, dur: number, seed: number) {
  const cols = ['255,90,90', '255,210,80', '90,200,255', '140,255,140', '230,120,255', '255,255,255'];
  g.save(); g.globalCompositeOperation = 'lighter';
  const every = 0.32;
  for (let k = Math.floor((t - t0 - 2.2) / every); k <= Math.floor((t - t0) / every); k++) {
    const tl = t0 + k * every; if (tl < t0 || tl > t0 + dur) continue;
    const age = t - tl, bx = sx + (hash01(seed, k) - 0.5) * 7 * z, by = sy - (3.2 + hash01(seed, k, 1) * 2.5) * z;
    const col = cols[Math.floor(hash01(seed, k, 2) * cols.length)];
    if (age < 0.6) { const u = age / 0.6; g.fillStyle = `rgba(255,230,180,0.9)`; g.beginPath(); g.arc(sx + (bx - sx) * u * 0.2 + (bx - sx) * 0.8 * u, sy + (by - sy) * Math.sqrt(u), 0.05 * z, 0, 7); g.fill(); continue; }
    const a = age - 0.6; if (a > 1.6) continue;
    for (let i = 0; i < 28; i++) {
      const ang = i / 28 * Math.PI * 2 + hash01(seed, k, i) * 0.2, sp = (1.4 + hash01(seed, k, i, 3) * 0.6) * z;
      const x = bx + Math.cos(ang) * sp * a * (1 - a * 0.25), y = by + Math.sin(ang) * sp * a * (1 - a * 0.25) + 0.9 * z * a * a;
      g.fillStyle = `rgba(${col},${Math.max(0, 1 - a / 1.6)})`; g.beginPath(); g.arc(x, y, 0.045 * z * (1 - a / 2), 0, 7); g.fill();
    }
    if (a < 0.2) blit(g, puff(`rgba(${col},1)`), bx, by, 1.2 * z, false, 0.6 * (1 - a / 0.2));
  }
  g.restore();
}

/** Golden sparkles around a point (discoveries). */
export function sparkle(g: Ctx, sx: number, sy: number, z: number, t: number, age: number, dur: number, seed: number) {
  const k = clamp(age / 0.4) * clamp((dur - age) / 1);
  if (k <= 0) return;
  g.save(); g.globalCompositeOperation = 'lighter';
  blit(g, puff('rgba(255,215,90,1)'), sx, sy - 0.4 * z, 1.1 * z, false, 0.35 * k);
  for (let i = 0; i < 14; i++) {
    const ph = (t * 1.3 + hash01(seed, i)) % 1, x = sx + (hash01(seed, i, 1) - 0.5) * 1.6 * z, y = sy - (0.2 + ph * 1.4) * z, r = (1 - Math.abs(ph - 0.5) * 2) * 0.09 * z;
    g.fillStyle = `rgba(255,240,170,${k})`; g.beginPath(); g.moveTo(x, y - r * 2); g.lineTo(x + r * 0.5, y); g.lineTo(x, y + r * 2); g.lineTo(x - r * 0.5, y); g.closePath(); g.fill();
    g.beginPath(); g.moveTo(x - r * 2, y); g.lineTo(x, y + r * 0.5); g.lineTo(x + r * 2, y); g.lineTo(x, y - r * 0.5); g.closePath(); g.fill();
  }
  g.restore();
}

/** Tractor beam cone from (ux, uy) down to the ground at (gx, gy). */
export function beam(g: Ctx, ux: number, uy: number, gx: number, gy: number, z: number, k: number, t: number) {
  if (k <= 0) return;
  g.save(); g.globalCompositeOperation = 'lighter';
  const w0 = 0.35 * z, w1 = 1.4 * z;
  const gr = g.createLinearGradient(0, uy, 0, gy); gr.addColorStop(0, `rgba(150,255,200,${0.55 * k})`); gr.addColorStop(1, `rgba(150,255,200,${0.12 * k})`);
  g.fillStyle = gr; g.beginPath(); g.moveTo(ux - w0, uy); g.lineTo(ux + w0, uy); g.lineTo(gx + w1, gy); g.lineTo(gx - w1, gy); g.closePath(); g.fill();
  g.fillStyle = `rgba(180,255,220,${0.25 * k})`; g.beginPath(); g.ellipse(gx, gy, w1, w1 * 0.5, 0, 0, 7); g.fill();
  for (let i = 0; i < 6; i++) { const u = (t * 0.8 + i / 6) % 1; g.strokeStyle = `rgba(220,255,240,${0.35 * k * (1 - u)})`; g.lineWidth = 0.03 * z; g.beginPath(); g.ellipse(ux + (gx - ux) * (1 - u), uy + (gy - uy) * (1 - u), w0 + (w1 - w0) * (1 - u), (w0 + (w1 - w0) * (1 - u)) * 0.45, 0, 0, 7); g.stroke(); }
  g.restore();
}
