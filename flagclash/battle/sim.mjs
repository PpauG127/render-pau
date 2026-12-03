// Duelo de armas giratorias dentro de un cuadrado. A = lanza (daño x2 por golpe), B = cuchillo (gira más rápido por golpe)
export const FPS = 60, BOX = { x: 90, y: 560, s: 900 }, R = 62;
const RNG = seed => { let s = seed % 2147483646 + 1; return () => (s = (s * 16807) % 2147483647) / 2147483647; };
const segDist = (px, py, x1, y1, x2, y2) => { const ex = x2 - x1, ey = y2 - y1, u = Math.max(0, Math.min(1, ((px - x1) * ex + (py - y1) * ey) / (ex * ex + ey * ey))); return Math.hypot(px - x1 - ex * u, py - y1 - ey * u); };
function segSeg(a, b) { // distancia mínima entre segmentos (muestreo)
  let m = 1e9; for (let i = 0; i <= 6; i++) { const u = i / 6; m = Math.min(m, segDist(a[0] + (a[2] - a[0]) * u, a[1] + (a[3] - a[1]) * u, ...b), segDist(b[0] + (b[2] - b[0]) * u, b[1] + (b[3] - b[1]) * u, ...a)); } return m; }
export const weaponSeg = (p, w) => { const c = Math.cos(p.ang), s = Math.sin(p.ang); return [p.x + c * (R - 6), p.y + s * (R - 6), p.x + c * (R + w.len), p.y + s * (R + w.len)]; };
export const WEAP = { spear: { len: 150, hitFrom: 0.55, w0: 2.6 }, knife: { len: 78, hitFrom: 0.15, w0: 3.4 } };
export function simBattle(seed, opt = {}) {
  const rnd = RNG(seed), HP = 100, SUB = 6, DT = 1 / FPS / SUB, SPD = opt.spd || 470, G = 0;
  const mk = (code, wk, x, y, dir) => ({ code, wk, x, y, vx: (rnd() - 0.5) * 2 * SPD, vy: (rnd() - 0.5) * 2 * SPD, ang: rnd() * 6.28, w: WEAP[wk].w0 * dir, hp: HP, dmg: 1, cd: 0, hits: 0 });
  const cy = BOX.y + BOX.s / 2, A = mk('us', 'spear', BOX.x + BOX.s / 2 - 150, cy + (rnd() - 0.5) * 80, 1), B = mk('mx', 'knife', BOX.x + BOX.s / 2 + 150, cy + (rnd() - 0.5) * 80, -1);
  A.vx = Math.abs(A.vx) + SPD * 0.6; B.vx = -Math.abs(B.vx) - SPD * 0.6;   // salen disparados el uno contra el otro
  B.dmg = opt.kdmg || 3; A.dmg = opt.sdmg || 1;
  const P = [A, B], frames = [], ev = []; let end = null, parryCd = 0;
  for (const p of P) { const v = Math.hypot(p.vx, p.vy); p.vx *= SPD / v; p.vy *= SPD / v; }
  for (let f = 0; f < 120 * FPS && end === null; f++) {
    for (let s = 0; s < SUB; s++) {
      const t = f / FPS + s * DT;
      for (const p of P) { p.x += p.vx * DT; p.y += p.vy * DT; p.ang += p.w * DT; p.cd -= DT;
        if (p.x < BOX.x + R) { p.x = BOX.x + R; p.vx = Math.abs(p.vx); } if (p.x > BOX.x + BOX.s - R) { p.x = BOX.x + BOX.s - R; p.vx = -Math.abs(p.vx); }
        if (p.y < BOX.y + R) { p.y = BOX.y + R; p.vy = Math.abs(p.vy); } if (p.y > BOX.y + BOX.s - R) { p.y = BOX.y + BOX.s - R; p.vy = -Math.abs(p.vy); } }
      // choque entre bolas
      { const dx = B.x - A.x, dy = B.y - A.y, d = Math.hypot(dx, dy); if (d < 2 * R) { const nx = dx / d, ny = dy / d, rv = (B.vx - A.vx) * nx + (B.vy - A.vy) * ny; if (rv < 0) { A.vx += rv * nx; A.vy += rv * ny; B.vx -= rv * nx; B.vy -= rv * ny; ev.push({ t, type: 'bump' }); } const o = (2 * R - d) / 2; A.x -= nx * o; A.y -= ny * o; B.x += nx * o; B.y += ny * o; } }
      // arma contra arma: bloqueo, ambas invierten el giro
      parryCd -= DT; const sa = weaponSeg(A, WEAP.spear), sb = weaponSeg(B, WEAP.knife);
      if (parryCd <= 0 && segSeg(sa, sb) < 12) { A.w *= -1; B.w *= -1; parryCd = 0.25; const mx = (sa[2] + sb[2]) / 2, my = (sa[3] + sb[3]) / 2; ev.push({ t, type: 'parry', x: mx, y: my }); }
      // golpes
      for (const [att, def, seg, wk] of [[A, B, sa, 'spear'], [B, A, sb, 'knife']]) {
        if (att.cd > 0) continue; const hf = WEAP[wk].hitFrom, hx = seg[0] + (seg[2] - seg[0]) * hf, hy = seg[1] + (seg[3] - seg[1]) * hf;
        if (segDist(def.x, def.y, hx, hy, seg[2], seg[3]) < R) {
          const dmg = att.dmg; def.hp = Math.max(0, def.hp - dmg); att.hits++; att.cd = 0.45; ev.push({ t, type: 'hit', by: att.code, dmg, x: def.x, y: def.y, hp: def.hp });
          if (wk === 'spear') att.dmg *= 2; else att.w = Math.sign(att.w) * (Math.abs(att.w) + (opt.kspin || 0.9));
          const nx = def.x - att.x, ny = def.y - att.y, d = Math.hypot(nx, ny) || 1; def.vx += nx / d * 260; def.vy += ny / d * 260;
          if (def.hp <= 0) { end = t; ev.push({ t, type: 'ko', winner: att.code, x: def.x, y: def.y }); break; }
        }
      }
      for (const p of P) { const v = Math.hypot(p.vx, p.vy); p.vx *= SPD / v; p.vy *= SPD / v; }   // velocidad constante
      if (end !== null) break;
    }
    frames.push(P.map(p => [p.x, p.y, p.ang, p.hp, p.dmg, Math.abs(p.w)]));
  }
  return { frames, ev, end, A, B };
}
