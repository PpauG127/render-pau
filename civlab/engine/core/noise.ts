import { ihash } from './rng.js';

const fade = (t: number) => t * t * t * (t * (t * 6 - 15) + 10);

/** Smooth value noise in [0,1], seeded. */
export function vnoise(x: number, y: number, seed: number): number {
  const xi = Math.floor(x), yi = Math.floor(y);
  const xf = x - xi, yf = y - yi;
  const u = fade(xf), v = fade(yf);
  const a = ihash(xi, yi, seed), b = ihash(xi + 1, yi, seed);
  const c = ihash(xi, yi + 1, seed), d = ihash(xi + 1, yi + 1, seed);
  return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v;
}

/** Fractal noise (fbm) in ~[0,1]. */
export function fbm(x: number, y: number, seed: number, octaves = 5, lac = 2, gain = 0.5): number {
  let amp = 0.5, f = 1, sum = 0, norm = 0;
  for (let o = 0; o < octaves; o++) {
    sum += amp * vnoise(x * f, y * f, seed + o * 1013);
    norm += amp; amp *= gain; f *= lac;
  }
  return sum / norm;
}
