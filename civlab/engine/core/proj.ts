// The single source of truth for the view projection (soft isometric).
// World (x, y, z) in tiles → screen units (1 tile diamond ≈ 1.41 units wide).
export const C45 = Math.SQRT1_2;
/** Vertical squash of the ground plane: 0.5 = classic isometric, 1 = straight top-down. */
export const SQ = 0.58;
/** Screen units per unit of height. */
export const HZ = 0.85;
export const P = (x: number, y: number, z = 0): [number, number] => [(x - y) * C45, (x + y) * C45 * SQ - z * HZ];
/** Inverse for the ground plane (z = 0). */
export const unP = (sx: number, sy: number): [number, number] => {
  const a = sx / C45, b = sy / (C45 * SQ); return [(a + b) / 2, (b - a) / 2];
};
/** Canvas transform (a,b,c,d) mapping ground-plane world units to screen units. */
export const GROUND = { a: C45, b: C45 * SQ, c: -C45, d: C45 * SQ };
