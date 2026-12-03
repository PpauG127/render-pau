// Simulaciones en modo ELIMINATORIA: cada juego recibe los participantes (ids) y cuántos pasan (keep)
import { clamp } from './common.mjs';
export const FPS = 30, TAU = Math.PI * 2;
export const TEAMS = [
  ['us', 'USA'], ['in', 'India'], ['gb', 'UK'], ['ca', 'Canada'], ['au', 'Australia'], ['ph', 'Philippines'], ['ng', 'Nigeria'], ['pk', 'Pakistan'],
  ['za', 'South Africa'], ['ie', 'Ireland'], ['nz', 'New Zealand'], ['ke', 'Kenya'], ['jm', 'Jamaica'], ['gh', 'Ghana'],
  ['mx', 'Mexico'], ['es', 'Spain'], ['ar', 'Argentina'], ['co', 'Colombia'], ['cl', 'Chile'], ['pe', 'Peru'], ['ve', 'Venezuela'], ['ec', 'Ecuador'],
  ['uy', 'Uruguay'], ['do', 'Dominican Rep.'], ['cu', 'Cuba'], ['gt', 'Guatemala'], ['bo', 'Bolivia'], ['py', 'Paraguay'], ['cr', 'Costa Rica'], ['hn', 'Honduras'], ['sv', 'El Salvador'], ['pa', 'Panama'],
];
export const NT = TEAMS.length;
const RNG = seed => { let s = seed % 2147483646 + 1; return () => (s = (s * 16807) % 2147483647) / 2147483647; };
function pairs(act, BR, e = 1) {
  for (let i = 0; i < act.length; i++) for (let j = i + 1; j < act.length; j++) {
    const a = act[i], c = act[j], dx = c.x - a.x, dy = c.y - a.y; if (Math.abs(dx) > 2 * BR || Math.abs(dy) > 2 * BR) continue; const d = Math.hypot(dx, dy);
    if (d < 2 * BR && d > 0) { const nx = dx / d, ny = dy / d, rv = (c.vx - a.vx) * nx + (c.vy - a.vy) * ny; if (rv < 0) { const imp = (1 + e) / 2 * rv; a.vx += imp * nx; a.vy += imp * ny; c.vx -= imp * nx; c.vy -= imp * ny; } const o = (2 * BR - d) / 2; a.x -= nx * o; a.y -= ny * o; c.x += nx * o; c.y += ny * o; }
  }
}
function segHit(b, x1, y1, x2, y2, BR, e, svx = 0, svy = 0, TH = 6) {
  const ex = x2 - x1, ey = y2 - y1, L2 = ex * ex + ey * ey, u = clamp(((b.x - x1) * ex + (b.y - y1) * ey) / L2);
  const qx = x1 + ex * u, qy = y1 + ey * u, dx = b.x - qx, dy = b.y - qy, d = Math.hypot(dx, dy);
  if (d < BR + TH && d > 0) { const nx = dx / d, ny = dy / d, rvx = b.vx - svx, rvy = b.vy - svy, vn = rvx * nx + rvy * ny; if (vn < 0) { b.vx = rvx - (1 + e) * vn * nx + svx; b.vy = rvy - (1 + e) * vn * ny + svy; } const p = BR + TH - d; b.x += nx * p; b.y += ny * p; return { nx, ny, vn }; }
  return null;
}
// resultado común: out = eliminados en orden, frames con [x,y,alive,...] por índice local
const done = (ids, out, frames, ev, endT, extra = {}) => ({ ids, out, survivors: ids.filter(i => !out.includes(i)), frames, ev, endT, extra });

// ===== 1. CANNON CUPS (cubetas verdes = zona segura) =====
export const CUPS = { L: 560, R: 1860, FLOOR: 1000, CX: 1210, BR: 21, G: 1500, CUPR: 125, CUPY: 300, tramps: [[620, 790], [1630, 1800]] };
export const cupPos = (k, t) => k === 0 ? [940 + 250 * Math.sin(0.8 * t), CUPS.CUPY + 30 * Math.sin(1.3 * t)] : [1480 + 250 * Math.sin(1.0 * t + 2), CUPS.CUPY + 30 * Math.sin(1.1 * t + 1)];
export function simCups(ids, keep, seed) {
  const rnd = RNG(seed), C = CUPS, SUB = 8, DT = 1 / FPS / SUB, BR = C.BR, n = ids.length;
  const caps = []; let m = n; while (m > keep) { m -= Math.min(m > 20 ? 3 : 2, m - keep); caps.push(m); }
  const balls = ids.map((id, k) => ({ id, k, x: C.CX, y: C.FLOOR - 40, vx: 0, vy: 0, alive: true, st: 'queue', cup: -1, slot: 0 }));
  let queue = balls.map(b => b.k).sort(() => rnd() - 0.5), nextFire = 0.6, round = 0, cap = caps[0], caught = [[], []];
  const frames = [], ev = [], out = [], rounds = [{ t0: 0, cap }]; let endT = null, pause = 0;
  const floorY = x => C.FLOOR - Math.abs(x - C.CX) * 0.05;
  for (let f = 0; f < 120 * FPS && endT === null; f++) {
    for (let s = 0; s < SUB && endT === null; s++) {
      const t = f / FPS + s * DT;
      if (pause > 0) { pause -= DT; if (pause <= 0) { round++; cap = caps[round]; caught = [[], []]; for (const b of balls) if (b.alive) { b.st = 'queue'; b.cup = -1; } queue = balls.filter(b => b.alive).map(b => b.k).sort(() => rnd() - 0.5); nextFire = t + 0.4; rounds.push({ t0: t, cap }); ev.push({ t, type: 'round' }); } }
      if (pause <= 0 && queue.length && t >= nextFire) {
        const b = balls[queue.shift()], cc = rnd() < 0.5 ? 0 : 1, TT = 1.0 + rnd() * 0.15, [tx, ty] = cupPos(cc, t + TT), x0 = C.CX, y0 = C.FLOOR - 70;
        let vx = (tx - x0) / TT, vy = (ty - 20 - y0 - 0.5 * C.G * TT * TT) / TT; vx += (rnd() - 0.5) * 430; vy *= 0.95 + rnd() * 0.1;
        const ang = Math.atan2(vy, vx); b.st = 'air'; b.x = x0 + Math.cos(ang) * 90; b.y = y0 + Math.sin(ang) * 90; b.vx = vx; b.vy = vy; b.fireT = t; nextFire = t + 0.26; ev.push({ t, type: 'cannon', ang });
      }
      const cups = [cupPos(0, t), cupPos(1, t)], prev = [cupPos(0, t - DT), cupPos(1, t - DT)];
      for (const b of balls) {
        if (!b.alive) continue;
        if (b.st === 'cup') { const [cx, cy] = cups[b.cup], sl = b.slot, row = Math.floor(sl / 4), col = sl % 4; b.x = cx + (col - 1.5) * 42 + (row % 2) * 10; b.y = cy + 70 - row * 38; continue; }
        if (b.st !== 'air') continue;
        b.vy += C.G * DT; b.x += b.vx * DT; b.y += b.vy * DT;
        if (b.x < C.L + BR) { b.x = C.L + BR; b.vx = Math.abs(b.vx) * 0.8; } if (b.x > C.R - BR) { b.x = C.R - BR; b.vx = -Math.abs(b.vx) * 0.8; } if (b.y < 40 + BR) { b.y = 40 + BR; b.vy = Math.abs(b.vy) * 0.5; }
        for (let c = 0; c < 2; c++) {
          const [cx, cy] = cups[c], svx = (cx - prev[c][0]) / DT, svy = (cy - prev[c][1]) / DT;
          if (Math.abs(b.x - cx) > C.CUPR + 40 || Math.abs(b.y - cy) > C.CUPR + 40) continue;
          for (let q = 0; q < 12; q++) { const a1 = q / 12 * Math.PI, a2 = (q + 1) / 12 * Math.PI; segHit(b, cx + Math.cos(a1) * C.CUPR, cy + Math.sin(a1) * C.CUPR, cx + Math.cos(a2) * C.CUPR, cy + Math.sin(a2) * C.CUPR, BR, 0.3, svx, svy, 6); }
          const dx = b.x - cx, dy = b.y - cy;
          if (Math.hypot(dx, dy) < C.CUPR - BR * 0.5 && dy > -10 && pause <= 0) {
            const tot = caught[0].length + caught[1].length;
            if (tot < cap) { b.st = 'cup'; b.cup = c; b.slot = caught[c].length; caught[c].push(b.k); ev.push({ t, type: 'catch' });
              if (tot + 1 === cap) {
                const rest = balls.filter(o => o.alive && o.st !== 'cup').sort((a, z) => (a.st === 'queue' ? 1 : 0) - (z.st === 'queue' ? 1 : 0)).reverse();
                for (const o of rest) { o.alive = false; o.deathT = t + 0.9; out.push(o.id); ev.push({ t: t + 0.9, type: 'elim', ball: o.id, x: o.x, y: o.y }); }
                ev.push({ t, type: 'full' }); queue = []; pause = 1.8;
                if (round === caps.length - 1) endT = t + 1.0;
              } }
          }
        }
        const fy = floorY(b.x);
        if (b.y + BR > fy) { b.y = fy - BR; if (C.tramps.some(([a, z]) => b.x > a && b.x < z)) { b.vy = -(1500 + rnd() * 500); b.vx += (b.x < C.CX ? 1 : -1) * (150 + rnd() * 250); ev.push({ t, type: 'boing' }); } else { b.vy = -Math.abs(b.vy) * 0.25; b.vx += (b.x < C.CX ? 1 : -1) * 900 * DT; b.vx *= 0.985; if (Math.abs(b.vy) < 60) b.vy = 0; } }
        if (Math.abs(b.x - C.CX) < 50 && b.y > C.FLOOR - 90 && b.vy >= -10 && pause <= 0 && t - (b.fireT || 0) > 0.6) { b.st = 'queue'; queue.push(b.k); }
      }
      pairs(balls.filter(b => b.alive && b.st === 'air'), BR, 0.8);
    }
    frames.push(balls.map(b => [b.x, b.y, b.alive || (b.deathT && f / FPS < b.deathT), b.st]));
  }
  return done(ids, out, frames, ev, endT, { rounds });
}
// ===== 2. LASER MAZE =====
export const LASER = { X1: 600, X2: 1820, Y1: 130, Y2: 1000 };
export function simLaser(ids, keep, seed, BR = 26) {
  const rnd = RNG(seed), { X1, X2, Y1, Y2 } = LASER, SUB = 8, DT = 1 / FPS / SUB, n = ids.length, cols = Math.ceil(Math.sqrt(n * 1.4));
  const balls = ids.map((id, k) => { const a = rnd() * TAU; return { id, x: X1 + 80 + (k % cols) * ((X2 - X1 - 160) / (cols - 1)), y: Y1 + 90 + Math.floor(k / cols) * 150, vx: Math.cos(a) * 560, vy: Math.sin(a) * 560, alive: true }; });
  const lasers = []; let tw = 1.2;
  const border = () => { const s = Math.floor(rnd() * 4), u = rnd(); return s === 0 ? [X1 + u * (X2 - X1), Y1] : s === 1 ? [X2, Y1 + u * (Y2 - Y1)] : s === 2 ? [X1 + u * (X2 - X1), Y2] : [X1, Y1 + u * (Y2 - Y1)]; };
  while (tw < 120) { const p1 = [X1 + 60 + rnd() * (X2 - X1 - 120), Y1 + 60 + rnd() * (Y2 - Y1 - 120)], a = rnd() * Math.PI, L = 260 + rnd() * 200; const p2 = [clamp(p1[0] + Math.cos(a) * L, X1 + 10, X2 - 10), clamp(p1[1] + Math.sin(a) * L, Y1 + 10, Y2 - 10)]; const q1 = [clamp(p1[0] - Math.cos(a) * 60, X1 + 10, X2 - 10), clamp(p1[1] - Math.sin(a) * 60, Y1 + 10, Y2 - 10)]; lasers.push({ tw, ta: tw + 0.9, te: tw + 1.2, p1: q1, p2 }); tw += 3.0 + rnd() * 1.2; }
  const frames = [], ev = [], out = []; let endT = null;
  for (let f = 0; f < 120 * FPS && endT === null; f++) {
    for (let s = 0; s < SUB && endT === null; s++) {
      const t = f / FPS + s * DT;
      for (const b of balls) { if (!b.alive) continue; b.x += b.vx * DT; b.y += b.vy * DT; if (b.x < X1 + BR) { b.x = X1 + BR; b.vx = Math.abs(b.vx); } if (b.x > X2 - BR) { b.x = X2 - BR; b.vx = -Math.abs(b.vx); } if (b.y < Y1 + BR) { b.y = Y1 + BR; b.vy = Math.abs(b.vy); } if (b.y > Y2 - BR) { b.y = Y2 - BR; b.vy = -Math.abs(b.vy); } }
      pairs(balls.filter(b => b.alive), BR);
      for (const b of balls) { const v = Math.hypot(b.vx, b.vy); if (v > 0) { b.vx *= 560 / v; b.vy *= 560 / v; } }
      for (const L of lasers) {
        if (t < L.ta || t > L.te) continue; if (!L.fired) { L.fired = true; ev.push({ t, type: 'zap' }); }
        const [x1, y1] = L.p1, [x2, y2] = L.p2, ex = x2 - x1, ey = y2 - y1, len = Math.hypot(ex, ey), alive = balls.filter(b => b.alive);
        let hit = alive.filter(b => { const u = clamp(((b.x - x1) * ex + (b.y - y1) * ey) / (len * len)); return Math.hypot(b.x - x1 - ex * u, b.y - y1 - ey * u) < BR + 6; });
        const room = Math.min(1 - (L.kills || 0), alive.length - keep); if (hit.length > room) hit = hit.slice(0, Math.max(0, room)); L.kills = (L.kills || 0) + hit.length;
        for (const b of hit) { b.alive = false; out.push(b.id); ev.push({ t, type: 'elim', ball: b.id, x: b.x, y: b.y }); }
        if (balls.filter(b => b.alive).length <= keep) { endT = t; break; }
      }
    }
    frames.push(balls.map(b => [b.x, b.y, b.alive]));
  }
  return done(ids, out, frames, ev, endT, { lasers });
}
// ===== 3. FUNNEL ENDURANCE =====
export const FUNNEL = { cx: 1210, cy: 545, R: 470, HOLE: 48 };
export function simFunnel(ids, keep, seed, BR = 26) {
  const rnd = RNG(seed), F = FUNNEL, SUB = 8, DT = 1 / FPS / SUB, n = ids.length;
  const balls = ids.map((id, k) => { const a = k / n * TAU + rnd() * 0.2, r = F.R - 40 - (k % 3) * 55, v = 600 + rnd() * 200; return { id, x: F.cx + Math.cos(a) * r, y: F.cy + Math.sin(a) * r, vx: -Math.sin(a) * v, vy: Math.cos(a) * v, alive: true }; });
  const frames = [], ev = [], out = []; let endT = null;
  for (let f = 0; f < 150 * FPS && endT === null; f++) {
    for (let s = 0; s < SUB && endT === null; s++) {
      const t = f / FPS + s * DT;
      for (const b of balls) {
        if (!b.alive) continue; const dx = b.x - F.cx, dy = b.y - F.cy, r = Math.hypot(dx, dy), nx = dx / r, ny = dy / r, g = 420 + 9e6 / (r * r + 9000), drag = 0.055 + 0.02 * Math.sin(t * 0.3 + b.id);
        b.vx -= nx * g * DT; b.vy -= ny * g * DT; b.vx *= 1 - drag * DT; b.vy *= 1 - drag * DT; b.x += b.vx * DT; b.y += b.vy * DT;
        const r2 = Math.hypot(b.x - F.cx, b.y - F.cy);
        if (r2 > F.R - BR) { const mx = (b.x - F.cx) / r2, my = (b.y - F.cy) / r2, vn = b.vx * mx + b.vy * my; if (vn > 0) { b.vx -= 1.6 * vn * mx; b.vy -= 1.6 * vn * my; } b.x = F.cx + mx * (F.R - BR); b.y = F.cy + my * (F.R - BR); }
        if (r2 < F.HOLE) { b.alive = false; out.push(b.id); ev.push({ t, type: 'drop', ball: b.id, x: b.x, y: b.y }); if (balls.filter(o => o.alive).length <= keep) { endT = t; break; } }
      }
      pairs(balls.filter(b => b.alive), BR, 0.95);
    }
    frames.push(balls.map(b => [b.x, b.y, b.alive]));
  }
  return done(ids, out, frames, ev, endT);
}
// ===== 4. HOT BOMB =====
export const BOMB = { X1: 600, X2: 1820, Y1: 120, Y2: 1000, SPEED: 560 };
export function simBomb(ids, keep, seed, BR = 32) {
  const rnd = RNG(seed), B = BOMB, SUB = 8, DT = 1 / FPS / SUB, n = ids.length;
  const balls = ids.map((id, k) => { const a = rnd() * TAU; return { id, k, x: B.X1 + 120 + (k % 5) * 240 + rnd() * 30, y: B.Y1 + 140 + Math.floor(k / 5) * 230 + rnd() * 30, vx: Math.cos(a) * B.SPEED, vy: Math.sin(a) * B.SPEED, alive: true }; });
  const frames = [], ev = [], out = []; let endT = null, holder = -1, boomAt = 0, lastPass = -9, nextStart = 1.2;
  for (let f = 0; f < 150 * FPS && endT === null; f++) {
    for (let s = 0; s < SUB && endT === null; s++) {
      const t = f / FPS + s * DT;
      if (holder < 0 && t >= nextStart) { const al = balls.filter(b => b.alive); holder = al[Math.floor(rnd() * al.length)].k; boomAt = t + 9 + rnd() * 3; lastPass = t; ev.push({ t, type: 'bombstart' }); }
      for (const b of balls) { if (!b.alive) continue; b.x += b.vx * DT; b.y += b.vy * DT; if (b.x < B.X1 + BR) { b.x = B.X1 + BR; b.vx = Math.abs(b.vx); } if (b.x > B.X2 - BR) { b.x = B.X2 - BR; b.vx = -Math.abs(b.vx); } if (b.y < B.Y1 + BR) { b.y = B.Y1 + BR; b.vy = Math.abs(b.vy); } if (b.y > B.Y2 - BR) { b.y = B.Y2 - BR; b.vy = -Math.abs(b.vy); } }
      const act = balls.filter(b => b.alive);
      for (let i = 0; i < act.length; i++) for (let j = i + 1; j < act.length; j++) { const a = act[i], c = act[j], dx = c.x - a.x, dy = c.y - a.y, d = Math.hypot(dx, dy); if (d < 2 * BR && d > 0) { const nx = dx / d, ny = dy / d, rv = (c.vx - a.vx) * nx + (c.vy - a.vy) * ny; if (rv < 0) { a.vx += rv * nx; a.vy += rv * ny; c.vx -= rv * nx; c.vy -= rv * ny; if (holder >= 0 && t - lastPass > 0.35 && (a.k === holder || c.k === holder)) { const to = a.k === holder ? c.k : a.k; ev.push({ t, type: 'pass', to }); holder = to; lastPass = t; } } const o = (2 * BR - d) / 2; a.x -= nx * o; a.y -= ny * o; c.x += nx * o; c.y += ny * o; } }
      for (const b of balls) { const v = Math.hypot(b.vx, b.vy), tg = b.k === holder ? B.SPEED * 1.3 : B.SPEED; if (v > 0) { b.vx *= tg / v; b.vy *= tg / v; } }
      if (holder >= 0 && t >= boomAt) { const b = balls[holder]; b.alive = false; out.push(b.id); ev.push({ t, type: 'boom', ball: b.id, x: b.x, y: b.y }); holder = -1; nextStart = t + 1.2; if (balls.filter(o => o.alive).length <= keep) endT = t + 0.6; }
    }
    frames.push({ p: balls.map(b => [b.x, b.y, b.alive]), holder, boomAt });
  }
  return done(ids, out, frames, ev, endT);
}
// ===== 5. WRECKING BALL HILL (isla verde = zona segura) =====
export const HILL = { cx: 1210, X1: 780, X2: 1640, TOP: 620, EDGE: 660, WATER: 930, G: 1400, PIV: [1210, 40], LEN: 372, WR: 66 };
export const hillY = x => { const u = (x - HILL.cx) / ((HILL.X2 - HILL.X1) / 2); return HILL.TOP + (HILL.EDGE - HILL.TOP) * u * u; };
export const hillHalf = t => (HILL.X2 - HILL.X1) / 2 * Math.max(0.35, 1 - Math.max(0, t - 26) * 0.012);
export const wreckAng = t => Math.sin(t * 1.05) * Math.min(1.1, 0.12 + t * 0.009);
export function simHill(ids, keep, seed, BR = 28) {
  const rnd = RNG(seed), Hh = HILL, SUB = 8, DT = 1 / FPS / SUB, n = ids.length;
  const perm = ids.map((_, k) => k).sort(() => rnd() - 0.5); const balls = ids.map((id, k0) => { const k = perm[k0], x = Hh.X1 + 70 + (k + 0.5) * (Hh.X2 - Hh.X1 - 140) / n; return { id, x, y: hillY(x) - BR - 80 - rnd() * 160, vx: (rnd() - 0.5) * 120, vy: 0, alive: true }; });
  const frames = [], ev = [], out = []; let endT = null;
  const wpos = t => { const a = wreckAng(t); return [Hh.PIV[0] + Math.sin(a) * Hh.LEN, Hh.PIV[1] + Math.cos(a) * Hh.LEN]; };
  for (let f = 0; f < 150 * FPS && endT === null; f++) {
    for (let s = 0; s < SUB && endT === null; s++) {
      const t = f / FPS + s * DT, half = hillHalf(t), [wx, wy] = wpos(t), [px, py] = wpos(t - DT), wvx = (wx - px) / DT, wvy = (wy - py) / DT;
      for (const b of balls) {
        if (!b.alive) continue; const pyb = b.y;
        b.vy += Hh.G * DT; b.x += b.vx * DT; b.y += b.vy * DT;
        if (t < 4) { if (b.x < Hh.X1 + BR) { b.x = Hh.X1 + BR; b.vx = Math.abs(b.vx); } if (b.x > Hh.X2 - BR) { b.x = Hh.X2 - BR; b.vx = -Math.abs(b.vx); } }
        if (Math.abs(b.x - Hh.cx) < half) { const hy = hillY(b.x); if (b.y + BR > hy && pyb + BR <= hy + 40) { const sl = (hillY(b.x + 1) - hillY(b.x - 1)) / 2, nl = Math.hypot(sl, 1), nx = sl / nl, ny = -1 / nl, vn = b.vx * nx + b.vy * ny; b.y = hy - BR; if (vn < 0) { const e = Math.abs(vn) > 160 ? 0.45 : 0; b.vx -= (1 + e) * vn * nx; b.vy -= (1 + e) * vn * ny; if (Math.abs(vn) > 160) ev.push({ t, type: 'hop' }); } const vt = b.vx * -ny + b.vy * nx; if (Math.abs(vt) < 90 && Math.abs(vn) < 160) { b.vx = 0; b.vy = 0; } else { const dv = Math.sign(vt) * Math.min(Math.abs(vt), 0.35 * Hh.G * DT); b.vx -= dv * -ny; b.vy -= dv * nx; } } }
        const dx = b.x - wx, dy = b.y - wy, d = Math.hypot(dx, dy);
        if (t > 5 && d < BR + Hh.WR && d > 0) { const nx = dx / d, ny = dy / d, rvx = b.vx - wvx, rvy = b.vy - wvy, vn = rvx * nx + rvy * ny; if (vn < 0) { b.vx = rvx - 1.3 * vn * nx + wvx * 0.45; b.vy = rvy - 1.3 * vn * ny + wvy * 0.45; b.smashT = t; ev.push({ t, type: 'smash' }); } b.x = wx + nx * (BR + Hh.WR); b.y = wy + ny * (BR + Hh.WR); }
        if (b.x < 540 + BR) { b.x = 540 + BR; b.vx = Math.abs(b.vx) * 0.6; } if (b.x > 1860 - BR) { b.x = 1860 - BR; b.vx = -Math.abs(b.vx) * 0.6; }
        b.vx = clamp(b.vx, t - (b.smashT || -9) > 0.6 ? -330 : -520, t - (b.smashT || -9) > 0.6 ? 330 : 520);
        if (b.y > Hh.WATER) { b.alive = false; out.push(b.id); ev.push({ t, type: 'splash', ball: b.id, x: b.x, y: Hh.WATER }); if (balls.filter(o => o.alive).length <= keep) { endT = t; break; } }
      }
      pairs(balls.filter(b => b.alive), BR, 0.5);
    }
    frames.push(balls.map(b => [b.x, b.y, b.alive]));
  }
  return done(ids, out, frames, ev, endT);
}
// ===== 6. SINKING FLOOR (baldosas verdes = seguras; rojas = se caen) =====
export const FLOOR = { X1: 600, X2: 1820, YU: 560, YL: 900, NTL: 12, G: 1500 };
export function simFloor(ids, keep, seed, BR = 31) {
  const rnd = RNG(seed), F = FLOOR, SUB = 8, DT = 1 / FPS / SUB, TW = (F.X2 - F.X1) / F.NTL, n = ids.length;
  const tiles = []; for (const [lvl, y] of [[0, F.YU], [1, F.YL]]) for (let k = 0; k < F.NTL; k++) tiles.push({ lvl, y, x: F.X1 + k * TW, w: TW, warn: 99, fall: 99 });
  tiles.filter(t => t.lvl === 0).sort(() => rnd() - 0.5).forEach((tl, k) => { tl.warn = 1.5 + k * 0.6; tl.fall = tl.warn + 0.8; });
  tiles.filter(t => t.lvl === 1).sort(() => rnd() - 0.5).forEach((tl, k) => { tl.warn = 11 + k * 3.2; tl.fall = tl.warn + 1.0; });
  const balls = ids.map((id, k) => ({ id, x: F.X1 + 80 + k * (F.X2 - F.X1 - 160) / Math.max(1, n - 1), y: F.YU - 120 - rnd() * 200, vx: (rnd() - 0.5) * 500, vy: 0, alive: true }));
  const frames = [], ev = [], out = []; let endT = null;
  for (let f = 0; f < 120 * FPS && endT === null; f++) {
    for (let s = 0; s < SUB && endT === null; s++) {
      const t = f / FPS + s * DT;
      for (const b of balls) {
        if (!b.alive) continue; const py = b.y;
        b.vy += F.G * DT; b.x += b.vx * DT; b.y += b.vy * DT;
        if (b.x < F.X1 + BR) { b.x = F.X1 + BR; b.vx = Math.abs(b.vx) * 0.7; } if (b.x > F.X2 - BR) { b.x = F.X2 - BR; b.vx = -Math.abs(b.vx) * 0.7; }
        if (t > 1 && Math.abs(b.vx) < 30 && Math.abs(b.vy) < 1 && rnd() < 0.02) b.vx += (rnd() - 0.5) * 260;
        for (const tl of tiles) { if (t >= tl.fall || b.x < tl.x || b.x > tl.x + tl.w) continue; if (py + BR <= tl.y + 2 && b.y + BR > tl.y && b.vy > 0) { b.y = tl.y - BR; b.vy = b.vy > 220 ? -b.vy * 0.62 : 0; b.vx *= 1 - 1.2 * DT; } }
        if (Math.abs(b.vx) > 520) b.vx *= 0.97;
        if (b.y > 1140) { b.alive = false; out.push(b.id); ev.push({ t, type: 'fall', ball: b.id, x: b.x, y: 1040 }); if (balls.filter(o => o.alive).length <= keep) { endT = t; break; } }
      }
      pairs(balls.filter(b => b.alive), BR, 0.6);
      for (const tl of tiles) { if (!tl.e1 && t >= tl.warn) { tl.e1 = 1; ev.push({ t, type: 'warn' }); } if (!tl.e2 && t >= tl.fall) { tl.e2 = 1; ev.push({ t, type: 'crack' }); } }
    }
    frames.push(balls.map(b => [b.x, b.y, b.alive]));
  }
  return done(ids, out, frames, ev, endT, { tiles });
}
// ===== 7. SPINNER ARENA (plataforma verde = zona segura) =====
export const SPIN = { cx: 1210, cy: 545, R: 440 };
export const spinR = t => SPIN.R * Math.max(0.42, 1 - Math.max(0, t - 20) * 0.01);
export const spinners = t => [0, 1, 2].map(k => { const oa = t * 0.35 + k * TAU / 3; return { x: SPIN.cx + Math.cos(oa) * 200, y: SPIN.cy + Math.sin(oa) * 200, a: t * (1.7 + k * 0.3) * (k % 2 ? -1 : 1), len: 200 }; });
export function simSpinner(ids, keep, seed, BR = 34) {
  const rnd = RNG(seed), S = SPIN, SUB = 8, DT = 1 / FPS / SUB, n = ids.length;
  const balls = ids.map((id, k) => { const a = k / n * TAU; return { id, x: S.cx + Math.cos(a) * 300, y: S.cy + Math.sin(a) * 300, vx: 0, vy: 0, alive: true, falling: null }; });
  const frames = [], ev = [], out = []; let endT = null, nextDash = 0.8;
  for (let f = 0; f < 150 * FPS && endT === null; f++) {
    for (let s = 0; s < SUB && endT === null; s++) {
      const t = f / FPS + s * DT, R = spinR(t), sp = spinners(t), spp = spinners(t - DT);
      if (t >= nextDash) { for (const b of balls) if (b.alive) { const toC = Math.atan2(S.cy - b.y, S.cx - b.x), ang = rnd() < 0.55 ? toC + (rnd() - 0.5) * 1.6 : rnd() * TAU, v = 160 + rnd() * 200; b.vx += Math.cos(ang) * v; b.vy += Math.sin(ang) * v; } nextDash = t + 1.0 + rnd() * 0.6; }
      for (const b of balls) {
        if (!b.alive) continue; b.vx *= 1 - 1.5 * DT; b.vy *= 1 - 1.5 * DT; b.x += b.vx * DT; b.y += b.vy * DT;
        for (let q = 0; q < 3; q++) { const Q = sp[q], P = spp[q], w = (Q.a - P.a) / DT; for (const arm of [0, Math.PI / 2]) { const a = Q.a + arm, ca = Math.cos(a) * Q.len / 2, sa = Math.sin(a) * Q.len / 2; const h = segHit(b, Q.x - ca, Q.y - sa, Q.x + ca, Q.y + sa, BR, 0.8, (Q.x - P.x) / DT, (Q.y - P.y) / DT, 10); if (h) { b.vx += -w * (b.y - Q.y) * 0.14; b.vy += w * (b.x - Q.x) * 0.14; ev.push({ t, type: 'whack' }); } } }
        const v = Math.hypot(b.vx, b.vy); if (v > 1700) { b.vx *= 1700 / v; b.vy *= 1700 / v; }
        if (Math.hypot(b.x - S.cx, b.y - S.cy) > R + BR * 0.3) { b.falling = t; b.alive = false; out.push(b.id); ev.push({ t, type: 'fall', ball: b.id, x: b.x, y: b.y }); if (balls.filter(o => o.alive).length <= keep) { endT = t; break; } }
      }
      pairs(balls.filter(b => b.alive), BR, 0.95);
    }
    frames.push(balls.map(b => [b.x, b.y, b.alive, b.falling]));
  }
  return done(ids, out, frames, ev, endT);
}
// ===== 8. FINAL: ARCHERY DUEL =====
export const ARCH = { LX: 640, LY: 860, TX: 1700, BR: 24, G: 1300, RINGS: [26, 52, 78, 104, 130], PTS: [10, 8, 6, 4, 2] };
export const targetY = t => 560 + Math.sin(t * (1.0 + t * 0.01)) * 250;
export function simDuel(ids, seed, SHOTS = 8) {
  const rnd = RNG(seed), A = ARCH, shots = [], ev = [], score = {}; ids.forEach(i => score[i] = 0); let t = 1.0;
  for (let r = 0; r < SHOTS; r++) for (const bi of ids) {
    const tf = t, flight = 0.95, tHit = tf + flight, aimY = targetY(tHit), err = (rnd() - 0.5) * (170 + r * 25);
    const yHit = aimY + err, vx = (A.TX - A.LX) / flight, vy = (yHit - A.LY - 0.5 * A.G * flight * flight) / flight, off = yHit - targetY(tHit), d = Math.abs(off);
    let pts = 0; for (let k = 0; k < A.RINGS.length; k++) if (d <= A.RINGS[k]) { pts = A.PTS[k]; break; }
    score[bi] += pts; shots.push({ bi, round: r, tf, tHit, vx, vy, off, pts, sc: { ...score } });
    ev.push({ t: tf, type: 'shoot' }); ev.push({ t: tHit, type: pts ? (pts === 10 ? 'bull' : 'hit') : 'miss' }); t += 2.2;
  }
  const endT = shots[shots.length - 1].tHit + 0.6, rank = ids.slice().sort((a, b) => score[b] - score[a]);
  return { ids, out: [rank[1]], survivors: [rank[0]], frames: null, ev, endT, extra: { shots, score } };
}

// ===== 9. LAVA RING (tocar la lava = fuera; aro verde = zona segura) =====
export const ROY = { cx: 1210, cy: 545, R: 455 };
export const lava = t => ({ c: Math.PI / 2 + Math.sin(t * 0.5) * 1.6 + t * 0.3, hw: Math.min(1.0, 0.035 + t * 0.006) });
export function simRoyale(ids, keep, seed, BR = 31) {
  const rnd = RNG(seed), SUB = 10, DT = 1 / FPS / SUB, n = ids.length;
  const balls = []; let tries = 0; while (balls.length < n && tries++ < 100000) { const a = rnd() * TAU, r = Math.sqrt(rnd()) * 360, x = ROY.cx + Math.cos(a) * r, y = ROY.cy + Math.sin(a) * r; if (balls.every(o => Math.hypot(o.x - x, o.y - y) > 2 * BR + 2)) balls.push({ id: ids[balls.length], x, y, vx: (rnd() - 0.5) * 1300, vy: (rnd() - 0.5) * 1300, alive: true }); }
  const frames = [], ev = [], out = []; let endT = null;
  for (let f = 0; f < 120 * FPS && endT === null; f++) {
    for (let s = 0; s < SUB && endT === null; s++) {
      const t = f / FPS + s * DT;
      for (const b of balls) {
        if (!b.alive) continue; b.vy += 1500 * DT; b.x += b.vx * DT; b.y += b.vy * DT;
        const dx = b.x - ROY.cx, dy = b.y - ROY.cy, d = Math.hypot(dx, dy);
        if (d + BR > ROY.R - 6) { const ang = Math.atan2(dy, dx), L = lava(t); if (t > 3 && Math.abs(((ang - L.c) % TAU + TAU * 1.5) % TAU - Math.PI) < L.hw) { b.alive = false; out.push(b.id); ev.push({ t, type: 'elim', ball: b.id, x: b.x, y: b.y }); if (balls.filter(o => o.alive).length <= keep) { endT = t; break; } continue; }
          const nx = dx / d, ny = dy / d, vn = b.vx * nx + b.vy * ny; if (vn > 0) { b.vx -= 2 * vn * nx; b.vy -= 2 * vn * ny; } const p = d + BR - (ROY.R - 6); b.x -= nx * p; b.y -= ny * p; }
        const v = Math.hypot(b.vx, b.vy); if (v > 2400) { b.vx *= 2400 / v; b.vy *= 2400 / v; }
      }
      pairs(balls.filter(b => b.alive), BR);
    }
    frames.push(balls.map(b => [b.x, b.y, b.alive]));
  }
  return done(ids, out, frames, ev, endT);
}
// ===== 10. ESCAPE THE RINGS (los que escapan se salvan; los últimos dentro, fuera) =====
export const RINGS = { cx: 1210, cy: 545, list: [{ R: 200, spin: 1.5, gap: 0.8 }, { R: 315, spin: -1.15, gap: 0.66 }, { R: 430, spin: 0.85, gap: 0.56 }] };
export function simRings(ids, keep, seed, BR = 25) {
  const rnd = RNG(seed), SUB = 10, DT = 1 / FPS / SUB, n = ids.length, RG = RINGS.list, angD = (a, b) => ((a - b) % TAU + TAU * 1.5) % TAU - Math.PI;
  const spots = []; const sp = 2 * BR + 2; for (let r = -6; r <= 6; r++) for (let c = -6; c <= 6; c++) { const x = c * sp + (r % 2) * sp / 2, y = r * sp * 0.866; if (Math.hypot(x, y) < RG[0].R - BR - 8) spots.push([x, y]); }
  spots.sort((a, b) => Math.hypot(a[0], a[1]) - Math.hypot(b[0], b[1]));
  const balls = ids.map((id, k) => ({ id, x: RINGS.cx + spots[k][0], y: RINGS.cy + spots[k][1], vx: (rnd() - 0.5) * 1300, vy: (rnd() - 0.5) * 1300, alive: true, safe: false, side: RG.map(() => -1), passed: 0 }));
  const frames = [], ev = [], out = [], safe = []; let endT = null;
  for (let f = 0; f < 75 * FPS && endT === null; f++) {
    for (let s = 0; s < SUB && endT === null; s++) {
      const t = f / FPS + s * DT;
      for (const b of balls) {
        if (b.safe) { b.vy += 1500 * DT; b.x += b.vx * DT; b.y += b.vy * DT; continue; }
        b.vy += 1500 * DT; b.x += b.vx * DT; b.y += b.vy * DT;
        const dx = b.x - RINGS.cx, dy = b.y - RINGS.cy, d = Math.hypot(dx, dy), ang = Math.atan2(dy, dx);
        RG.forEach((rg, ri) => {
          const inGap = Math.abs(angD(ang, rg.spin * t)) < rg.gap / 2 - BR / rg.R * 0.55;
          if (b.side[ri] < 0 && d + BR > rg.R - 6) { if (inGap) { if (d > rg.R + BR * 0.2) { b.side[ri] = 1; if (b.passed === ri) { b.passed = ri + 1; ev.push({ t, type: 'cross', ring: ri }); } if (ri === RG.length - 1 && !b.safe) { b.safe = true; safe.push(b.id); ev.push({ t, type: 'escape', ball: b.id }); } } } else { const nx = dx / d, ny = dy / d, vn = b.vx * nx + b.vy * ny; if (vn > 0) { b.vx -= 2 * vn * nx; b.vy -= 2 * vn * ny; } const p = d + BR - (rg.R - 6); b.x -= nx * p; b.y -= ny * p; } }
          else if (b.side[ri] > 0 && d - BR < rg.R + 6) { if (!inGap) { const nx = -dx / d, ny = -dy / d, vn = b.vx * nx + b.vy * ny; if (vn > 0) { b.vx -= 2 * vn * nx; b.vy -= 2 * vn * ny; } const p = (rg.R + 6) - (d - BR); b.x -= nx * p; b.y -= ny * p; } else if (d < rg.R - BR * 0.2) b.side[ri] = -1; }
        });
        const v = Math.hypot(b.vx, b.vy); if (v > 2400) { b.vx *= 2400 / v; b.vy *= 2400 / v; }
      }
      pairs(balls.filter(b => !b.safe), BR);
      if (safe.length >= keep && endT === null) { const rest = balls.filter(b => !b.safe).sort((a, z) => (a.passed - z.passed)); for (const b of rest) { b.alive = false; out.push(b.id); ev.push({ t: t + 0.8, type: 'elim', ball: b.id, x: b.x, y: b.y }); } endT = t + 0.9; }
    }
    frames.push(balls.map(b => [b.x, b.y, b.alive, b.safe, b.passed]));
  }
  return done(ids, out, frames, ev, endT);
}
// ===== 11. MARBLE RACE (los últimos en llegar, fuera; meta verde) =====
export const RACE = { X0: 650, FIN: 5200 };
function buildCourse() {
  const X0 = RACE.X0, L = 70 + X0, Rw = 1010 + X0, cx = 540 + X0, pegs = [], segs = [], spinnersR = [];
  segs.push({ x1: L, y1: -400, x2: L, y2: RACE.FIN + 400, e: 0.6 }, { x1: Rw, y1: -400, x2: Rw, y2: RACE.FIN + 400, e: 0.6 });
  for (let r = 0; r < 9; r++) for (let c = 0; c < 11; c++) { const x = L + 45 + c * 88 + (r % 2) * 44; if (x < Rw - 30) pegs.push({ x, y: 380 + r * 82, r: 9 }); }
  segs.push({ x1: L, y1: 1240, x2: cx - 80, y2: 1520, e: 0.5 }, { x1: Rw, y1: 1240, x2: cx + 80, y2: 1520, e: 0.5 });
  spinnersR.push({ cx, cy: 1760, len: 330, w: 2.6, ph: 0 }, { cx: cx - 240, cy: 2000, len: 240, w: -3, ph: 1 }, { cx: cx + 240, cy: 2000, len: 240, w: 3, ph: 2 });
  for (let k = 0; k < 4; k++) { const y = 2300 + k * 230; if (k % 2 === 0) segs.push({ x1: L, y1: y, x2: 880 + X0, y2: y + 150, e: 0.4 }); else segs.push({ x1: Rw, y1: y, x2: 200 + X0, y2: y + 150, e: 0.4 }); }
  for (let r = 0; r < 4; r++) for (let c = 0; c < 4; c++) pegs.push({ x: 200 + X0 + c * 230 + (r % 2) * 115, y: 3400 + r * 190, r: 40, bumper: true });
  segs.push({ x1: L, y1: 4300, x2: cx - 110, y2: 4600, e: 0.5 }, { x1: Rw, y1: 4300, x2: cx + 110, y2: 4600, e: 0.5 });
  spinnersR.push({ cx, cy: 4850, len: 260, w: -3.4, ph: 0.5 });
  return { pegs, segs, spinners: spinnersR };
}
export const COURSE = buildCourse();
export function simRace(ids, keep, seed, BR = 24) {
  const rnd = RNG(seed), SUB = 10, DT = 1 / FPS / SUB, n = ids.length, W0 = COURSE, X0 = RACE.X0;
  const balls = ids.map((id, k) => ({ id, x: X0 + 120 + (k % 9) * 100 + rnd() * 20, y: 80 + Math.floor(k / 9) * 70, vx: (rnd() - 0.5) * 200, vy: 0, alive: true, fin: null }));
  const frames = [], ev = [], out = [], fin = []; let endT = null;
  for (let f = 0; f < 120 * FPS && endT === null; f++) {
    for (let s = 0; s < SUB && endT === null; s++) {
      const t = f / FPS + s * DT, segL = W0.segs.slice();
      for (const sp of W0.spinners) { const a = sp.ph + sp.w * t, ca = Math.cos(a) * sp.len / 2, sa = Math.sin(a) * sp.len / 2; segL.push({ x1: sp.cx - ca, y1: sp.cy - sa, x2: sp.cx + ca, y2: sp.cy + sa, e: 0.6, sp }); }
      for (const b of balls) {
        if (b.fin !== null) continue;
        b.vy += 1500 * DT; b.x += b.vx * DT; b.y += b.vy * DT;
        for (const pg of W0.pegs) { const dx = b.x - pg.x, dy = b.y - pg.y; if (Math.abs(dx) > 70 || Math.abs(dy) > 70) continue; const d = Math.hypot(dx, dy); if (d < BR + pg.r && d > 0) { const nx = dx / d, ny = dy / d, vn = b.vx * nx + b.vy * ny; if (vn < 0) { const e = pg.bumper ? 1.25 : 0.55; b.vx -= (1 + e) * vn * nx; b.vy -= (1 + e) * vn * ny; if (pg.bumper) { b.vx += nx * 250; b.vy += ny * 250; } } const p = BR + pg.r - d; b.x += nx * p; b.y += ny * p; } }
        for (const sg of segL) { let svx = 0, svy = 0; if (sg.sp) { const u = clamp(((b.x - sg.x1) * (sg.x2 - sg.x1) + (b.y - sg.y1) * (sg.y2 - sg.y1)) / ((sg.x2 - sg.x1) ** 2 + (sg.y2 - sg.y1) ** 2)), qx = sg.x1 + (sg.x2 - sg.x1) * u, qy = sg.y1 + (sg.y2 - sg.y1) * u; svx = -sg.sp.w * (qy - sg.sp.cy); svy = sg.sp.w * (qx - sg.sp.cx); } segHit(b, sg.x1, sg.y1, sg.x2, sg.y2, BR, sg.e, svx, svy, 7); }
        const v = Math.hypot(b.vx, b.vy); if (v > 2100) { b.vx *= 2100 / v; b.vy *= 2100 / v; }
        if (b.y > RACE.FIN) { b.fin = t; fin.push(b.id); ev.push({ t, type: 'finish', ball: b.id, place: fin.length }); }
      }
      pairs(balls.filter(b => b.fin === null), BR, 0.8);
      if (fin.length >= keep && endT === null) { const rest = balls.filter(b => b.fin === null).sort((a, z) => a.y - z.y); for (const b of rest) { b.alive = false; out.push(b.id); ev.push({ t: t + 0.6, type: 'elim', ball: b.id, x: b.x, y: b.y }); } endT = t + 0.8; }
    }
    frames.push(balls.map(b => [b.x, b.y, b.alive, b.fin !== null, f / FPS < b.rel]));
  }
  return done(ids, out, frames, ev, endT);
}

// ===== 12. MARBLE TRACK (vista cenital): carretera con paredes, la "gravedad" empuja a lo largo del circuito =====
export const TRACK = (() => {
  const Y0 = 250, FINY = 6400, END = FINY + 560, CX = 1200, A = 300, LAM = 1700;
  const cx = y => CX + A * Math.sin(2 * Math.PI * (y - Y0) / LAM) * clamp((y - Y0 - 250) / 500), dcx = y => (cx(y + 1) - cx(y - 1)) / 2;
  const hw = y => { let w = 150; for (const [yc, ww] of [[2600, 100], [5200, 95], [6900, 110]]) w -= ww * Math.exp(-(((y - yc) / 220) ** 2)) * 0.45; return w; };   // estrechamientos
  const segs = [], L = [], R = [];
  for (let y = Y0 - 130; y <= END; y += 25) { const d = dcx(y), n = Math.hypot(1, d), nx = 1 / n, ny = -d / n, w = hw(y); L.push([cx(y) - nx * w, y - ny * w]); R.push([cx(y) + nx * w, y + ny * w]); }
  for (const P of [L, R]) for (let i = 0; i < P.length - 1; i++) segs.push({ x1: P[i][0], y1: P[i][1], x2: P[i + 1][0], y2: P[i + 1][1], kind: 'wall', e: 0.5 });
  segs.push({ x1: L[0][0], y1: L[0][1], x2: R[0][0], y2: R[0][1], kind: 'wall', e: 0.3 }); const n1 = L.length - 1; segs.push({ x1: L[n1][0], y1: L[n1][1], x2: R[n1][0], y2: R[n1][1], kind: 'wall', e: 0.2 });
  const pegs = [], bumpers = [], spinners = [], boosts = [], muds = [], islands = [];
  const at = (y, u) => [cx(y) + u * hw(y), y];
  const types = ['pegs', 'bump', 'spin', 'zig', 'island', 'boost', 'bump', 'spin2', 'pegs', 'mud', 'island', 'bump', 'zig', 'spin', 'pegs', 'boost', 'bump', 'spin2'];
  let i = 0; for (let y = Y0 + 650; y < FINY - 300; y += 360, i++) { if ([2600, 5200, 6900].some(yc => Math.abs(y + 70 - yc) < 380)) continue; const t = types[i % types.length], sd = i % 2 ? 1 : -1;
    if (t === 'pegs') for (const [dy, u] of [[0, 0], [85, -0.5], [85, 0.5], [170, 0]]) { const [x, yy] = at(y + dy, u); pegs.push({ x, y: yy, r: 13 }); }
    if (t === 'zig') for (let k = 0; k < 5; k++) { const [x, yy] = at(y + k * 80, (k % 2 ? 0.45 : -0.45)); pegs.push({ x, y: yy, r: 13 }); }
    if (t === 'bump') for (const [dy, u] of [[0, -0.33], [0, 0.33], [150, 0]]) { const [x, yy] = at(y + dy, u); bumpers.push({ x, y: yy, r: 30 }); }
    if (t === 'spin' || t === 'spin2') { const [x, yy] = at(y, t === 'spin2' ? 0.35 * sd : 0); spinners.push({ cx: x, cy: yy, len: t === 'spin2' ? 150 : 200, w: 2.4 * sd, ph: i }); }
    if (t === 'mud') muds.push({ y0: y - 60, y1: y + 120 });
    if (t === 'island') { const [x, yy] = at(y, 0); islands.push({ x, y: yy, r: 58 }); }
    if (t === 'boost') { const [x, yy] = at(y, 0.5 * sd); boosts.push({ x, y: yy, u: 0.5 * sd, len: 160 }); }
  }
  return { Y0, FINY, END, cx, dcx, hw, L, R, segs, pegs, bumpers, spinners, boosts, muds, islands, GATE_Y: Y0 + 250, START_Y: Y0, LV: 1 };
})();
export function trackProgress(x, y) { return y / 1000; }
export function simTrack(ids, keep, seed, BR = 24) {
  const rnd = RNG(seed), T = TRACK, SUB = 8, DT = 1 / FPS / SUB, n = ids.length;
  const order0 = ids.map((_, k) => k).sort(() => rnd() - 0.5);
  const balls = ids.map((id, k) => { const q = order0.indexOf(k), row = Math.floor(q / 6), col = q % 6, y = T.GATE_Y - 40 - row * 54; return { id, x: T.cx(y) + (col - 2.5) * 50 + (row % 2) * 12 - 6, y, vx: 0, vy: 0, fin: null, alive: true }; });
  const frames = [], ev = [], out = [], fin = []; let endT = null; const GATE_T = 1.0, GT = 320, DRAG = 0.85;
  const round = (b, list, kick) => { for (const p of list) { const dx = b.x - p.x, dy = b.y - p.y; if (Math.abs(dx) > 90 || Math.abs(dy) > 90) continue; const d = Math.hypot(dx, dy); if (d < BR + p.r && d > 0) { const nx = dx / d, ny = dy / d, vn = b.vx * nx + b.vy * ny; if (vn < 0) { b.vx -= (1 + (kick ? 1.2 : 0.4)) * vn * nx; b.vy -= (1 + (kick ? 1.2 : 0.4)) * vn * ny; if (kick) { b.vx += nx * 380; b.vy += ny * 380; ev.push({ t: 0, type: 'bumper' }); } } const o = BR + p.r - d; b.x += nx * o; b.y += ny * o; } } };
  for (let f = 0; f < 150 * FPS && endT === null; f++) {
    for (let s = 0; s < SUB && endT === null; s++) {
      const t = f / FPS + s * DT, segL = [];
      if (t < GATE_T) { const w = T.hw(T.GATE_Y); segL.push({ x1: T.cx(T.GATE_Y) - w, y1: T.GATE_Y, x2: T.cx(T.GATE_Y) + w, y2: T.GATE_Y, e: 0.2 }); }
      for (const sp of T.spinners) { const a = sp.ph + sp.w * t, ca = Math.cos(a) * sp.len / 2, sa = Math.sin(a) * sp.len / 2; segL.push({ x1: sp.cx - ca, y1: sp.cy - sa, x2: sp.cx + ca, y2: sp.cy + sa, e: 0.5, sp }); }
      for (const b of balls) {
        const d = T.dcx(b.y), nn = Math.hypot(1, d), tx = d / nn, ty = 1 / nn, off = b.x - T.cx(b.y);
        let drag = DRAG; for (const m of T.muds) if (b.y > m.y0 && b.y < m.y1) drag = 3.2;
        let acc = b.y < T.END - 300 ? GT : 0; for (const bo of T.boosts) if (Math.abs(b.y - bo.y) < bo.len / 2 && Math.abs(off - bo.u * T.hw(b.y)) < 55) { acc += 900; if (!b['bo' + bo.y]) { b['bo' + bo.y] = 1; ev.push({ t, type: 'boost' }); } }
        b.vx += (tx * acc - drag * b.vx) * DT; b.vy += (ty * acc - drag * b.vy) * DT; b.x += b.vx * DT; b.y += b.vy * DT;
        for (const sg of T.segs) { if (Math.max(sg.y1, sg.y2) < b.y - 60 || Math.min(sg.y1, sg.y2) > b.y + 60) continue; segHit(b, sg.x1, sg.y1, sg.x2, sg.y2, BR, sg.e, 0, 0, 5); }
        for (const sg of segL) { if (Math.max(sg.y1, sg.y2) < b.y - 160 || Math.min(sg.y1, sg.y2) > b.y + 160) continue; let svx = 0, svy = 0; if (sg.sp) { const u = clamp(((b.x - sg.x1) * (sg.x2 - sg.x1) + (b.y - sg.y1) * (sg.y2 - sg.y1)) / ((sg.x2 - sg.x1) ** 2 + (sg.y2 - sg.y1) ** 2)), qx = sg.x1 + (sg.x2 - sg.x1) * u, qy = sg.y1 + (sg.y2 - sg.y1) * u; svx = -sg.sp.w * (qy - sg.sp.cy); svy = sg.sp.w * (qx - sg.sp.cx); } segHit(b, sg.x1, sg.y1, sg.x2, sg.y2, BR, sg.e, svx, svy, 7); }
        round(b, T.pegs, false); round(b, T.islands, false); round(b, T.bumpers, true);
        const vv = Math.hypot(b.vx, b.vy);
        if (t > 2 && b.fin === null && s === 0 && f % 15 === 0) { if (b.chkY !== undefined && b.y - b.chkY < 25) { b.stk = (b.stk || 0) + 1; const back = b.stk % 3 === 0; b.vx += (rnd() - 0.5) * 420; b.vy += back ? -(120 + rnd() * 120) : 90; } else b.stk = 0; b.chkY = b.y; }
        if (vv > 520) { b.vx *= 520 / vv; b.vy *= 520 / vv; }
        if (b.fin === null && b.y > T.FINY) { b.fin = t; fin.push(b.id); ev.push({ t, type: 'finish', ball: b.id, place: fin.length }); }
      }
      pairs(balls, BR, 0.85);
      if (fin.length >= keep && endT === null) { for (const b of balls.filter(b => b.fin === null)) { b.alive = false; out.push(b.id); ev.push({ t: t + 0.7, type: 'elim', ball: b.id, x: b.x, y: b.y }); } endT = t + 0.9; }
    }
    frames.push(balls.map(b => [b.x, b.y, b.alive, b.fin !== null, false]));
  }
  for (const e of ev) if (e.type === 'bumper' && !e.t) e.t = 0;
  return done(ids, out, frames, ev, endT);
}

// ===== 13. SPIKE RAIN: caen pinchos del cielo (aviso rojo antes), las bolas ruedan para esquivarlos =====
export const SPK = { X1: 520, X2: 1880, FY: 940, TOP: 130, G: 3000, BR: 21 };
export const spikeY = (sp, t) => t < sp.tf ? SPK.TOP : Math.min(SPK.FY - 45, SPK.TOP + 0.5 * SPK.G * (t - sp.tf) ** 2);
export function simSpikes(ids, keep, seed, BR = SPK.BR) {
  const rnd = RNG(seed), SUB = 8, DT = 1 / FPS / SUB, n = ids.length, P = SPK;
  const balls = ids.map((id, k) => ({ id, x: P.X1 + 60 + (k + 0.5) * (P.X2 - P.X1 - 120) / n + (rnd() - 0.5) * 10, y: P.FY - BR - 40 - rnd() * 120, vx: 0, vy: 0, tx: P.X1 + 80 + rnd() * (P.X2 - P.X1 - 160), alive: true, react: 0.1 + rnd() * 0.3 }));
  const spikes = [], frames = [], ev = [], out = []; let endT = null, next = 1.2;
  for (let f = 0; f < 120 * FPS && endT === null; f++) {
    for (let s = 0; s < SUB && endT === null; s++) {
      const t = f / FPS + s * DT;
      if (t >= next) { const al = balls.filter(b => b.alive), aim = al[Math.floor(rnd() * al.length)], x = rnd() < 0.35 && aim ? clamp(aim.x + (rnd() - 0.5) * 140, P.X1 + 30, P.X2 - 30) : P.X1 + 30 + rnd() * (P.X2 - P.X1 - 60);
        const warn = Math.max(0.65, 1.35 - t * 0.02); spikes.push({ x, t0: t, tf: t + warn, tl: null }); ev.push({ t, type: 'warn' }); next = t + Math.max(0.28, 1.25 - t * 0.03) * (0.7 + rnd() * 0.6); }
      for (const sp of spikes) if (sp.tl === null && t > sp.tf && spikeY(sp, t) >= P.FY - 45) { sp.tl = t; ev.push({ t, type: 'spike' }); }
      for (const b of balls) { if (!b.alive) continue;
        // esquivar: si hay un aviso cerca y ya ha reaccionado, rodar hacia el lado libre
        const thr = spikes.filter(sp => sp.tl === null && t > sp.t0 + b.react && Math.abs(sp.x - b.x) < 120);
        if (thr.length) { const sp = thr[0], dir = b.x >= sp.x ? 1 : -1; b.tx = clamp(b.x + dir * (170 + rnd() * 60), P.X1 + BR, P.X2 - BR); if (Math.abs(b.vx) < 120 && Math.abs(b.vy) < 60 && t > sp.t0 + b.react + 0.2 && !b.jumped) { b.vy = -620 - rnd() * 120; b.vx += dir * 260; b.jumped = sp; ev.push({ t, type: 'hop' }); } }
        if (b.jumped && b.jumped.tl !== null) b.jumped = null;
        else if (Math.abs(b.tx - b.x) < 20 && rnd() < 0.02) b.tx = P.X1 + 80 + rnd() * (P.X2 - P.X1 - 160);
        const onG = b.y >= P.FY - BR - 1 || Math.abs(b.vy) < 60;
        if (onG) { b.vx += clamp((b.tx - b.x) * 6 - b.vx * 2.2, -1400, 1400) * DT; }
        b.vy += 1500 * DT; b.x += b.vx * DT; b.y += b.vy * DT;
        if (b.y > P.FY - BR) { b.y = P.FY - BR; b.vy = b.vy > 200 ? -b.vy * 0.45 : 0; }
        if (b.x < P.X1 + BR) { b.x = P.X1 + BR; b.vx = Math.abs(b.vx) * 0.6; } if (b.x > P.X2 - BR) { b.x = P.X2 - BR; b.vx = -Math.abs(b.vx) * 0.6; }
        for (const sp of spikes) { if (t < sp.tf || (sp.tl !== null && t > sp.tl + 0.05)) continue; const y = spikeY(sp, t); if (b.y > y - 45 - BR && b.y < y + 45 + BR && Math.abs(b.x - sp.x) < BR + 6 && b.y + 0 > y - 45) {
          b.alive = false; out.push(b.id); ev.push({ t, type: 'elim', ball: b.id, x: b.x, y: b.y }); break; } }
      }
      pairs(balls.filter(b => b.alive), BR, 0.5);
      if (out.length >= n - keep && endT === null) endT = t + 0.9;
    }
    frames.push(balls.map(b => [b.x, b.y, b.alive]));
  }
  // si mueren de más en el mismo instante, nos quedamos con los primeros
  return done(ids, out.slice(0, n - keep), frames, ev.filter(e => e.type !== 'elim' || out.slice(0, n - keep).includes(e.ball)), endT, { spikes });
}

export const BRS = { spikes: 21,  laser: 26, funnel: 26, bomb: 32, hill: 28, floor: 31, spinner: 34, royale: 31, rings: 25, race: 24, track: 24 };
