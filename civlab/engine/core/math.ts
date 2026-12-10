export const clamp = (x: number, a = 0, b = 1) => (x < a ? a : x > b ? b : x);
export const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
export const invLerp = (a: number, b: number, x: number) => clamp((x - a) / (b - a));
export const smooth = (x: number) => { x = clamp(x); return x * x * (3 - 2 * x); };
export const easeInOut = (x: number) => { x = clamp(x); return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; };
export const easeOut = (x: number) => 1 - Math.pow(1 - clamp(x), 3);
export const easeIn = (x: number) => Math.pow(clamp(x), 3);
export const easeOutBack = (x: number) => { x = clamp(x); const c = 1.6; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };
export const EASES: Record<string, (x: number) => number> = {
  linear: clamp, inOut: easeInOut, out: easeOut, in: easeIn, back: easeOutBack, smooth,
};
export const dist = (ax: number, ay: number, bx: number, by: number) => Math.hypot(ax - bx, ay - by);

/** Piecewise-linear interpolation over sorted keyframes [{x, y}]. */
export function piecewise(keys: { x: number; y: number }[], x: number): number {
  if (!keys.length) return 0;
  if (x <= keys[0].x) return keys[0].y;
  for (let i = 1; i < keys.length; i++) {
    if (x <= keys[i].x) { const a = keys[i - 1], b = keys[i]; return lerp(a.y, b.y, (x - a.x) / (b.x - a.x || 1)); }
  }
  return keys[keys.length - 1].y;
}

/** Binary search: index of last element with key <= x (or -1). */
export function lastLE<T>(arr: T[], x: number, key: (v: T) => number): number {
  let lo = 0, hi = arr.length - 1, r = -1;
  while (lo <= hi) { const m = (lo + hi) >> 1; if (key(arr[m]) <= x) { r = m; lo = m + 1; } else hi = m - 1; }
  return r;
}

export function hexToRgb(hex: string): [number, number, number] {
  const h = hex.replace('#', '');
  const n = parseInt(h.length === 3 ? h.split('').map(c => c + c).join('') : h, 16);
  return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
}
export const rgb = (r: number, g: number, b: number, a = 1) =>
  a >= 1 ? `rgb(${r | 0},${g | 0},${b | 0})` : `rgba(${r | 0},${g | 0},${b | 0},${a.toFixed(3)})`;
/** Shade a hex colour: k>1 lighter, k<1 darker. */
export function shade(hex: string, k: number, a = 1): string {
  const [r, g, b] = hexToRgb(hex);
  if (k >= 1) { const t = k - 1; return rgb(r + (255 - r) * t, g + (255 - g) * t, b + (255 - b) * t, a); }
  return rgb(r * k, g * k, b * k, a);
}
export function mix(h1: string, h2: string, k: number): string {
  const a = hexToRgb(h1), b = hexToRgb(h2);
  return '#' + [0, 1, 2].map(i => Math.round(lerp(a[i], b[i], k)).toString(16).padStart(2, '0')).join('');
}
