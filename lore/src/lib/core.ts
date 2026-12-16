// Deterministic helpers. Every animation is a pure function of frame.
export const FPS = 30;
export const clamp = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const inv = (a: number, b: number, x: number) => clamp((x - a) / (b - a));
export const ease = {
  linear: (t: number) => t,
  inOut: (t: number) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2),
  out: (t: number) => 1 - Math.pow(1 - t, 3),
  in: (t: number) => t * t * t,
  smoother: (t: number) => t * t * t * (t * (t * 6 - 15) + 10),
  backOut: (t: number) => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2); },
};
// value from a list of [frame, value] keys with per-segment easing
export function keys(f: number, k: [number, number][], e = ease.inOut) {
  if (f <= k[0][0]) return k[0][1];
  for (let i = 0; i < k.length - 1; i++) {
    const [f0, v0] = k[i], [f1, v1] = k[i + 1];
    if (f <= f1) return lerp(v0, v1, e(inv(f0, f1, f)));
  }
  return k[k.length - 1][1];
}
export type V3 = [number, number, number];
export const lerp3 = (a: V3, b: V3, t: number): V3 => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];
export function keys3(f: number, k: [number, V3][], e = ease.inOut): V3 {
  if (f <= k[0][0]) return k[0][1];
  for (let i = 0; i < k.length - 1; i++) {
    const [f0, v0] = k[i], [f1, v1] = k[i + 1];
    if (f <= f1) return lerp3(v0, v1, e(inv(f0, f1, f)));
  }
  return k[k.length - 1][1];
}
// damped spring response 0->1 starting at frame f0 (pop-ins)
export function spring01(f: number, f0: number, damping = 12, stiffness = 170) {
  const t = (f - f0) / FPS; if (t <= 0) return 0;
  const w = Math.sqrt(stiffness), z = damping / (2 * w);
  if (z >= 1) return 1 - Math.exp(-w * t) * (1 + w * t);
  const wd = w * Math.sqrt(1 - z * z);
  return 1 - Math.exp(-z * w * t) * (Math.cos(wd * t) + (z * w / wd) * Math.sin(wd * t));
}
// seeded RNG (mulberry32)
export function rng(seed: number) { let a = seed >>> 0; return () => { a |= 0; a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
export const hash = (n: number) => { const r = rng(n * 9973 + 17); return r(); };
// smooth value noise 1D for organic wobble
export function noise1(x: number, seed = 0) { const i = Math.floor(x), f = x - i; const a = hash(i + seed * 131), b = hash(i + 1 + seed * 131); const u = f * f * (3 - 2 * f); return lerp(a, b, u) * 2 - 1; }
// camera shake: decaying trauma
export function shake(f: number, hits: number[], amp = 0.25, decay = 9) {
  let x = 0, y = 0, r = 0;
  for (const h of hits) { const t = (f - h) / FPS; if (t < 0 || t > 1.2) continue; const k = amp * Math.exp(-decay * t);
    x += k * noise1(t * 28, h); y += k * noise1(t * 31, h + 7); r += k * 0.15 * noise1(t * 24, h + 3); }
  return { x, y, r };
}
