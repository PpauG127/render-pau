// Tiny 2.5D drawing kit in soft-isometric projection. World units are tiles;
// x → east (screen down-right), y → south (screen down-left), z → up.
// Light comes from the north-west: top faces bright, south (+y) faces mid, east (+x) faces dark.
import type { Ctx } from '../core/platform.js';
import { shade } from '../core/math.js';
import { P, SQ } from '../core/proj.js';
export { P };

export class K {
  constructor(public g: Ctx) {}
  outline = 'rgba(40,30,25,0.35)';
  lw = 0.025;

  poly(pts: [number, number, number][], fill: string | CanvasGradient, stroke = true) {
    const g = this.g; g.beginPath();
    pts.forEach((p, i) => { const [x, y] = P(p[0], p[1], p[2]); i ? g.lineTo(x, y) : g.moveTo(x, y); });
    g.closePath(); g.fillStyle = fill as any; g.fill();
    if (stroke) { g.strokeStyle = this.outline; g.lineWidth = this.lw; g.lineJoin = 'round'; g.stroke(); }
  }

  /** Soft ground shadow for a footprint of height h. */
  shadow(x: number, y: number, w: number, d: number, h: number, a = 0.26) {
    // footprint extruded along the light direction (towards east / screen right)
    const ex = h * 0.42, ey = -h * 0.1;
    const pts: [number, number][] = [[x, y], [x + w, y], [x + w + ex, y + ey], [x + w + ex, y + d + ey], [x + ex, y + d + ey], [x, y + d]];
    const g = this.g; g.save(); g.fillStyle = `rgba(20,30,20,${a})`; g.beginPath();
    pts.forEach(([px, py], i) => { const [sx, sy] = P(px, py, 0); i ? g.lineTo(sx, sy) : g.moveTo(sx, sy); });
    g.closePath(); g.fill(); g.restore();
  }

  /** Axis-aligned box. base colour = front face. */
  box(x: number, y: number, z: number, w: number, d: number, h: number, base: string, topCol?: string) {
    const x1 = x + w, y1 = y + d, z1 = z + h;
    this.poly([[x1, y, z], [x1, y1, z], [x1, y1, z1], [x1, y, z1]], shade(base, 0.7));
    this.poly([[x, y1, z], [x1, y1, z], [x1, y1, z1], [x, y1, z1]], base);
    this.poly([[x, y, z1], [x1, y, z1], [x1, y1, z1], [x, y1, z1]], topCol ?? shade(base, 1.15));
  }

  /** Gable roof with the ridge running east-west, sitting on z. */
  gable(x: number, y: number, z: number, w: number, d: number, rh: number, col: string, over = 0.06) {
    const x0 = x - over, x1 = x + w + over, y0 = y - over, y1 = y + d + over, ym = y + d / 2;
    this.poly([[x0, y0, z], [x1, y0, z], [x1, ym, z + rh], [x0, ym, z + rh]], shade(col, 1.18));
    this.poly([[x1, y0, z], [x1, y1, z], [x1, ym, z + rh]], shade(col, 0.62));
    this.poly([[x0, ym, z + rh], [x1, ym, z + rh], [x1, y1, z], [x0, y1, z]], col);
  }

  /** Hip/pyramid roof. */
  pyramid(x: number, y: number, z: number, w: number, d: number, rh: number, col: string, over = 0.05) {
    const x0 = x - over, x1 = x + w + over, y0 = y - over, y1 = y + d + over, cx = x + w / 2, cy = y + d / 2;
    this.poly([[x0, y0, z], [x1, y0, z], [cx, cy, z + rh]], shade(col, 1.2));
    this.poly([[x0, y0, z], [x0, y1, z], [cx, cy, z + rh]], shade(col, 1.12));
    this.poly([[x1, y0, z], [x1, y1, z], [cx, cy, z + rh]], shade(col, 0.65));
    this.poly([[x0, y1, z], [x1, y1, z], [cx, cy, z + rh]], col);
  }

  /** Vertical cylinder (approximated) with optional cone/dome cap. */
  cyl(cx: number, cy: number, z: number, r: number, h: number, col: string) {
    const g = this.g;
    const [ax, ay] = P(cx, cy, z), [bx, by] = P(cx, cy, z + h);
    const ry = r * SQ;
    const grad = g.createLinearGradient(ax - r, 0, ax + r, 0);
    grad.addColorStop(0, shade(col, 1.15)); grad.addColorStop(0.55, col); grad.addColorStop(1, shade(col, 0.62));
    g.beginPath(); g.moveTo(ax - r, ay); g.lineTo(bx - r, by); g.lineTo(bx + r, by); g.lineTo(ax + r, ay);
    g.ellipse(ax, ay, r, ry, 0, 0, Math.PI, false); g.closePath();
    g.fillStyle = grad; g.fill(); g.strokeStyle = this.outline; g.lineWidth = this.lw; g.stroke();
    g.beginPath(); g.ellipse(bx, by, r, ry, 0, 0, Math.PI * 2); g.fillStyle = shade(col, 1.2); g.fill(); g.stroke();
  }
  cone(cx: number, cy: number, z: number, r: number, h: number, col: string) {
    const g = this.g; const [ax, ay] = P(cx, cy, z), [tx, ty] = P(cx, cy, z + h);
    const grad = g.createLinearGradient(ax - r, 0, ax + r, 0);
    grad.addColorStop(0, shade(col, 1.2)); grad.addColorStop(0.5, col); grad.addColorStop(1, shade(col, 0.6));
    g.beginPath(); g.moveTo(ax - r, ay); g.lineTo(tx, ty); g.lineTo(ax + r, ay); g.ellipse(ax, ay, r, r * SQ, 0, 0, Math.PI, false); g.closePath();
    g.fillStyle = grad; g.fill(); g.strokeStyle = this.outline; g.lineWidth = this.lw; g.stroke();
  }
  dome(cx: number, cy: number, z: number, r: number, col: string, hk = 1) {
    const g = this.g; const [ax, ay] = P(cx, cy, z);
    const grad = g.createRadialGradient(ax - r * 0.4, ay - r * 0.7 * hk, r * 0.1, ax, ay - r * 0.3, r * 1.2);
    grad.addColorStop(0, shade(col, 1.35)); grad.addColorStop(0.6, col); grad.addColorStop(1, shade(col, 0.6));
    g.beginPath(); g.ellipse(ax, ay, r, r * hk, 0, Math.PI, 0, false); g.ellipse(ax, ay, r, r * SQ, 0, 0, Math.PI, false);
    g.closePath(); g.fillStyle = grad; g.fill(); g.strokeStyle = this.outline; g.lineWidth = this.lw; g.stroke();
  }

  /** Grid of windows on the front face (y = fy) between x0..x1, z0..z1. */
  windowsFront(x0: number, x1: number, fy: number, z0: number, z1: number, cols: number, rows: number, col: string, frame?: string) {
    const ww = (x1 - x0) / cols, hh = (z1 - z0) / rows;
    for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
      const a = x0 + c * ww + ww * 0.22, b = a + ww * 0.56, zb = z0 + r * hh + hh * 0.22, zt = zb + hh * 0.56;
      this.poly([[a, fy, zb], [b, fy, zb], [b, fy, zt], [a, fy, zt]], col, !!frame);
    }
  }
  windowsSide(fx: number, y0: number, y1: number, z0: number, z1: number, cols: number, rows: number, col: string) {
    const ww = (y1 - y0) / cols, hh = (z1 - z0) / rows;
    for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
      const a = y0 + c * ww + ww * 0.25, b = a + ww * 0.5, zb = z0 + r * hh + hh * 0.25, zt = zb + hh * 0.5;
      this.poly([[fx, a, zb], [fx, b, zb], [fx, b, zt], [fx, a, zt]], shade(col, 0.75), false);
    }
  }
  flag(x: number, y: number, z: number, h: number, col: string) {
    const g = this.g; const [ax, ay] = P(x, y, z), [bx, by] = P(x, y, z + h);
    g.strokeStyle = '#5a4634'; g.lineWidth = 0.035; g.beginPath(); g.moveTo(ax, ay); g.lineTo(bx, by); g.stroke();
    g.fillStyle = col; g.beginPath(); g.moveTo(bx, by); g.quadraticCurveTo(bx + 0.18, by + 0.02, bx + 0.34, by + 0.06);
    g.lineTo(bx + 0.32, by + 0.2); g.quadraticCurveTo(bx + 0.16, by + 0.16, bx, by + 0.2); g.closePath(); g.fill();
    g.strokeStyle = this.outline; g.lineWidth = 0.02; g.stroke();
  }
}
