// Grid path finding (BFS, 8-neighbour) with a deterministic result cache.
import type { World } from './generate.js';
import { isLand, isWater, B } from './generate.js';

export type Pt = [number, number];

export class Nav {
  private cache = new Map<string, Pt[]>();
  constructor(private w: World, private mode: 'land' | 'water', private blocked?: Uint8Array) {}

  passable(k: number): boolean {
    const b = this.w.biome[k];
    if (this.mode === 'water') return isWater(b);
    if (this.blocked && this.blocked[k]) return false;
    return isLand(b) && b !== B.MOUNTAIN;
  }

  /** Path of tile centres from a to b (inclusive). Falls back to a straight line. */
  path(ax: number, ay: number, bx: number, by: number): Pt[] {
    const { W, H } = this.w;
    const a = (ay | 0) * W + (ax | 0), b = (by | 0) * W + (bx | 0);
    const key = a + ':' + b;
    const hit = this.cache.get(key); if (hit) return hit;
    const prev = new Int32Array(W * H).fill(-1); prev[a] = a;
    const q = new Int32Array(W * H); let qh = 0, qt = 0; q[qt++] = a;
    let found = a === b;
    const D = [1, -1, W, -W, W + 1, W - 1, -W + 1, -W - 1];
    while (qh < qt && !found) {
      const c = q[qh++]; const cx = c % W;
      for (let i = 0; i < 8; i++) {
        const n = c + D[i]; if (n < 0 || n >= W * H || prev[n] >= 0) continue;
        const nx = n % W; if (Math.abs(nx - cx) > 1) continue;
        if (n !== b && !this.passable(n)) continue;
        prev[n] = c; q[qt++] = n; if (n === b) { found = true; break; }
      }
    }
    let out: Pt[];
    if (!found) out = [[ax, ay], [bx, by]];
    else {
      const tiles: number[] = []; for (let c = b; c !== a; c = prev[c]) tiles.push(c); tiles.push(a); tiles.reverse();
      out = simplify(tiles.map(k => [k % W + 0.5, ((k / W) | 0) + 0.5] as Pt));
      out[0] = [ax, ay]; out[out.length - 1] = [bx, by];
    }
    this.cache.set(key, out);
    return out;
  }
}

/** Drop collinear points so movement looks smooth. */
function simplify(p: Pt[]): Pt[] {
  if (p.length < 3) return p;
  const o: Pt[] = [p[0]];
  for (let i = 1; i < p.length - 1; i++) {
    const a = o[o.length - 1], b = p[i], c = p[i + 1];
    const cr = (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0]);
    if (Math.abs(cr) > 1e-6) o.push(b);
  }
  o.push(p[p.length - 1]);
  return o;
}

export function pathLength(p: Pt[]): number {
  let L = 0; for (let i = 1; i < p.length; i++) L += Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]); return L;
}

/** Point at distance d along a path; returns [x, y, dirX]. */
export function along(p: Pt[], d: number): [number, number, number] {
  if (p.length === 1) return [p[0][0], p[0][1], 1];
  for (let i = 1; i < p.length; i++) {
    const L = Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]);
    if (d <= L || i === p.length - 1) {
      const k = L > 0 ? Math.min(1, Math.max(0, d / L)) : 1;
      return [p[i - 1][0] + (p[i][0] - p[i - 1][0]) * k, p[i - 1][1] + (p[i][1] - p[i - 1][1]) * k, p[i][0] >= p[i - 1][0] ? 1 : -1];
    }
    d -= L;
  }
  const l = p[p.length - 1]; return [l[0], l[1], 1];
}
