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
  if (kind === 'rain') { g.strokeStyle = 'rgba(210,225,255,0.55)'; g.lineWidth = 1.6; g.beginPath(); }
  else g.fillStyle = 'rgba(255,255,255,0.9)';
  for (let i = 0; i < n; i++) {
    const sp = kind === 'rain' ? 1400 : 120, x0 = hash01(i, 1) * (W + 200), y0 = hash01(i, 2) * H;
    const y = (y0 + t * sp * (0.8 + hash01(i, 3) * 0.4)) % (H + 40) - 20;
    const x = (x0 - t * (kind === 'rain' ? 300 : 30) + Math.sin(t + i) * (kind === 'snow' ? 20 : 0)) % (W + 200);
    const xx = x < 0 ? x + W + 200 : x;
    if (kind === 'rain') { g.moveTo(xx, y); g.lineTo(xx - 6, y + 26); }
    else { g.beginPath(); g.arc(xx, y, 1.5 + hash01(i, 4) * 2.5, 0, 7); g.fill(); }
  }
  if (kind === 'rain') g.stroke();
  g.restore();
}

/** Small birds crossing the sky in V-formation (screen space, ambient). */
export function birds(g: Ctx, W: number, H: number, t: number, seed: number) {
  const per = 26, k = Math.floor(t / per), age = t - k * per;
  if (hash01(seed, k) < 0.35) return;
  const y0 = H * (0.15 + hash01(seed, k, 1) * 0.5), dir = hash01(seed, k, 2) > 0.5 ? 1 : -1;
  const x0 = dir > 0 ? -100 + age * (W + 200) / 14 : W + 100 - age * (W + 200) / 14;
  g.strokeStyle = 'rgba(40,40,50,0.7)'; g.lineWidth = 2;
  for (let i = 0; i < 5; i++) {
    const x = x0 - dir * Math.abs(i - 2) * 22 - dir * i * 4, y = y0 + Math.abs(i - 2) * 14 + i * 2, f = Math.sin(t * 10 + i) * 5;
    g.beginPath(); g.moveTo(x - 8, y - f); g.quadraticCurveTo(x - 4, y - 4, x, y); g.quadraticCurveTo(x + 4, y - 4, x + 8, y - f); g.stroke();
  }
}

export { puff };
