// Deterministic randomness. Never use Math.random() anywhere in the engine:
// every frame must be reproducible in any process from (config, time) alone.

/** 32-bit string/number hash (FNV-1a + avalanche). */
export function hash(...parts: (string | number)[]): number {
  let h = 2166136261 >>> 0;
  for (const p of parts) {
    const s = typeof p === 'number' ? String(Math.round(p * 1000)) : p;
    for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); }
    h ^= 0x9e37; h = Math.imul(h, 16777619);
  }
  h ^= h >>> 16; h = Math.imul(h, 0x85ebca6b); h ^= h >>> 13; h = Math.imul(h, 0xc2b2ae35); h ^= h >>> 16;
  return h >>> 0;
}

/** Hash → float in [0,1). */
export const hash01 = (...parts: (string | number)[]) => hash(...parts) / 4294967296;

/** Integer hash of 2-3 ints, fast (used in noise and per-tile variation). */
export function ihash(x: number, y: number, z = 0): number {
  let h = (x | 0) * 374761393 + (y | 0) * 668265263 + (z | 0) * 2147483647;
  h = Math.imul(h ^ (h >>> 13), 1274126177);
  return ((h ^ (h >>> 16)) >>> 0) / 4294967296;
}

/** Seeded PRNG (mulberry32) for sequential decisions inside the simulation. */
export class Rng {
  private s: number;
  constructor(seed: number | string) { this.s = typeof seed === 'number' ? seed >>> 0 : hash(seed); }
  next(): number {
    let t = (this.s = (this.s + 0x6d2b79f5) >>> 0);
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  }
  range(a: number, b: number) { return a + (b - a) * this.next(); }
  int(a: number, b: number) { return Math.floor(this.range(a, b + 1)); }
  pick<T>(arr: T[]): T { return arr[Math.floor(this.next() * arr.length)]; }
  chance(p: number) { return this.next() < p; }
}
