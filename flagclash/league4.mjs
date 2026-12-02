// FLAG CLASH #1 — Eliminatoria de 32 países, 10 pruebas + final (USA vs India)
import fs from 'fs';
import { Resvg } from '@resvg/resvg-js';
import { clamp, lerp, easeOut, easeOutBack, f1, flagCircle, MAINCOL } from './common.mjs';
import * as G4 from './games4.mjs';
import { buildChain } from './chain.mjs';
const { TEAMS, NT, FPS, TAU } = G4;
const W = 1920, H = 1080;
const hsl = (h, s, l) => `hsl(${Math.round(((h % 360) + 360) % 360)},${s}%,${l}%)`;
const easeInOut = x => x < 0.5 ? 2 * x * x : 1 - (-2 * x + 2) ** 2 / 2;
const sc = v => (Math.max(0.02, v) * 100 | 0) / 100;
const txt = (x, y, s, size, fill = '#fff', anchor = 'start', weight = 800, extra = '') => `<text x="${f1(x)}" y="${f1(y)}" text-anchor="${anchor}" font-family="Poppins" font-weight="${weight}" font-size="${size}" fill="${fill}" ${extra}>${s}</text>`;
const stroked = (x, y, s, size, fill, anchor = 'middle', sw = 10) => txt(x, y, s, size, 'none', anchor, 800, `stroke="#000" stroke-width="${sw}" stroke-linejoin="round"`) + txt(x, y, s, size, fill, anchor);
let CUR_ROT = null;   // giro de rodadura de cada bola (solo juegos de vista lateral)
const fl = (id, r, x, y, stroke = '#fff', sw = 3) => { const a = CUR_ROT && r >= 23.5 ? CUR_ROT.get(id) : undefined; return `<g transform="translate(${f1(x)},${f1(y)})${a !== undefined ? ` rotate(${f1(a % 360)})` : ''}">${flagCircle(TEAMS[id][0], r, stroke, sw)}</g>`; };
const ROLL = new Set(['race', 'hill', 'floor', 'spikes']), ROTC = new Map();
function rotMap(G, st) { if (!ROLL.has(G.key)) return null; let A = ROTC.get(G); const F_ = G.sim.frames, R = { race: 24, hill: 28, floor: 31, spikes: 21 }[G.key];
  if (!A) { A = []; let cur = G.sim.ids.map(() => 0); F_.forEach((fr, f) => { if (f) cur = cur.map((v, k) => { const p = F_[f - 1][k], q = fr[k]; if (!p || !q || !q[2]) return v; const dx = q[0] - p[0]; return Math.abs(dx) < 120 ? v + dx / R * 57.3 : v; }); A.push(cur); }); ROTC.set(G, A); }
  const x = clamp(st * FPS, 0, A.length - 1), i = Math.floor(x), j = Math.min(i + 1, A.length - 1), m = new Map(); G.sim.ids.forEach((id, k) => m.set(id, A[i][k] + (A[j][k] - A[i][k]) * (x - i))); return m; }
const ok = (x, y, m = 40) => x > -m && x < W + m && y > -m && y < H + m;
const GREEN = '#22c55e', GREEN_D = '#15803d';

const CH = buildChain(false);
const META = {
  track: { name: 'MARBLE RACE', col: '#f59e0b', bg: '#0b1220', rule: 'Last 4 to the finish go home' },
  laser: { name: 'LASER MAZE', col: '#ef4444', bg: '#1a0508', rule: 'Dodge the lasers' },
  rings: { name: 'ESCAPE THE RINGS', col: '#a855f7', bg: '#170d33', rule: 'Break out to the green zone' },
  spikes: { name: 'SPIKE RAIN', col: '#ef4444', bg: '#1a0606', rule: 'Dodge the falling spikes' },
  funnel: { name: 'FUNNEL', col: '#06b6d4', bg: '#021a20', rule: "Don't fall in the hole" },
  race: { name: 'PLINKO RACE', col: '#22c55e', bg: '#0d1a2e', rule: 'Last 3 to the finish go home' },
  bomb: { name: 'HOT BOMB', col: '#ef4444', bg: '#1f0505', rule: 'Pass the bomb before it explodes' },
  royale: { name: 'LAVA RING', col: '#f97316', bg: '#2a0d12', rule: 'Touch the lava and you are out' },
  hill: { name: 'WRECKING BALL', col: '#8b5cf6', bg: '#0f0a24', rule: 'Stay on the green island' },
  floor: { name: 'SINKING FLOOR', col: '#3b82f6', bg: '#030d1f', rule: 'Red tiles fall — stay on green' },
  spinner: { name: 'SPINNER ARENA', col: '#ec4899', bg: '#1f0516', rule: 'Stay on the green platform' },
  duel: { name: 'THE FINAL', col: '#facc15', bg: '#1a1403', rule: 'USA vs India · 8 arrows each' },
};
const GAMES = CH.map(c => ({ key: c.key, ...META[c.key], sim: c.r }));
const FINAL = GAMES[GAMES.length - 1], US = 0, IN = 1;
const THIRD = GAMES[GAMES.length - 2].sim.out.slice(-1)[0];

// ---------- línea de tiempo ----------
const PRE = 2.3, POST = 4.0, ELIM = 8.0;
const SEG = []; let T = 0; const push = (type, dur, extra = {}) => { SEG.push({ type, t0: T, dur, ...extra }); T += dur; };
const OPEN = 14.6, ZOOM0 = 13.3; push('open', OPEN);
GAMES.forEach((G, gi) => { push('play', PRE + G.sim.endT + POST, { gi }); if (G.key !== 'duel') push('elim', ELIM, { gi }); });
push('champion', 15);
const RF = 60; let DUR = T, N = Math.ceil(DUR * RF);
const HOOK = GAMES.find(g => g.key === 'bomb'), HOOK_FROM = Math.max(0, HOOK.sim.endT - 13.6);
// eventos de audio
const AEV = [];
for (const sg of SEG) {
  AEV.push({ t: sg.t0, type: 'seg', seg: sg.type, gi: sg.gi });
  if (sg.type === 'open') { for (const e of HOOK.sim.ev) { const d = e.t - HOOK_FROM; if (d >= 0.5 && d < ZOOM0) AEV.push({ ...e, t: sg.t0 + d, vol: 0.4 }); } [1.42, 2.82, 4.7, 6.1, 9.24, 11.24, ZOOM0].forEach(d => AEV.push({ t: sg.t0 + d, type: 'hit' })); }
  if (sg.type === 'play') { const G = GAMES[sg.gi]; [0.8, 1.3, 1.8].forEach(d => AEV.push({ t: sg.t0 + d, type: 'beep' })); AEV.push({ t: sg.t0 + PRE, type: 'go' }); for (const e of G.sim.ev) AEV.push({ ...e, t: sg.t0 + PRE + e.t }); AEV.push({ t: sg.t0 + PRE + G.sim.endT, type: 'win' }); }
  if (sg.type === 'elim') { GAMES[sg.gi].sim.out.forEach((_, k) => AEV.push({ t: sg.t0 + 1.0 + k * 0.35, type: 'stamp' })); }
  if (sg.type === 'champion') AEV.push({ t: sg.t0 + 0.8, type: 'win' });
}

// ---------- piezas comunes ----------
const bg = (c1, t, rays = true) => { let g = `<defs><radialGradient id="bg" cx="60%" cy="50%" r="80%"><stop offset="0" stop-color="${c1}"/><stop offset="1" stop-color="#020205"/></radialGradient></defs><rect width="${W}" height="${H}" fill="url(#bg)"/>`; if (rays) for (let i = 0; i < 16; i++) { const a = i / 16 * TAU + t * 0.08, b = a + TAU / 32; g += `<path d="M960,540 L${f1(960 + Math.cos(a) * 1500)},${f1(540 + Math.sin(a) * 1500)} L${f1(960 + Math.cos(b) * 1500)},${f1(540 + Math.sin(b) * 1500)} Z" fill="#fff" opacity="0.035"/>`; } return g; };
const logo = (x, y, s = 1) => `<g transform="translate(${x},${y}) scale(${s})"><rect x="-10" y="-46" width="290" height="64" rx="16" fill="#111827" stroke="#facc15" stroke-width="4"/>${txt(18, 0, 'FLAG', 38, '#fff')}${txt(128, 0, 'CLASH', 38, '#facc15')}</g>`;
const confetti = (d, n = 90) => { let g = ''; for (let i = 0; i < n; i++) { const x = (i * 157) % W + Math.sin(d * 3 + i) * 30, y = d * (380 + (i * 37) % 260) - ((i * 89) % 600); if (y > 5 && y < H - 20 && x > 10 && x < W - 26) g += `<rect x="${f1(x)}" y="${f1(y)}" width="18" height="10" fill="${hsl(i * 47, 90, 60)}" transform="rotate(${f1((d * 200 + i * 30) % 360)} ${f1(x)} ${f1(y)})"/>`; } return g; };
const ELIM_T = ['elim', 'drop', 'boom', 'splash', 'fall'];
function burst(ev, t, life = 0.7, n = 20) { let g = ''; for (const e of ev) { if (!ELIM_T.includes(e.type) || e.x === undefined) continue; const d = t - e.t; if (d < 0 || d > life) continue; for (let i = 0; i < n; i++) { const a = i / n * TAU + e.ball, v = 220 + (i * 61) % 420, x = e.x + Math.cos(a) * v * d, y = e.y + Math.sin(a) * v * d + 500 * d * d; if (x > 5 && x < W - 5 && y > 5 && y < H - 5) g += `<circle cx="${f1(x)}" cy="${f1(y)}" r="6" fill="${i % 2 ? '#ff5a1f' : MAINCOL[TEAMS[e.ball][0]]}" opacity="${f1(Math.max(0.01, 1 - d / life))}"/>`; } } return g; }
const outBy = (G, st) => new Set(G.sim.ev.filter(e => ELIM_T.includes(e.type) && e.t <= st && e.ball !== undefined).map(e => e.ball));
// panel: 2 columnas si hay muchos
function panel(G, st, tagFn, order) {
  const ids = order || G.sim.ids, dead = outBy(G, st), need = G.sim.out.length;
  const alive = ids.filter(i => !dead.has(i)), gone = G.sim.out.filter(i => dead.has(i)), rows = [...alive, ...gone];
  let g = `<rect x="24" y="30" width="452" height="76" rx="20" fill="${G.col}"/>${txt(250, 82, G.name, G.name.length > 13 ? 34 : 42, G.key === 'duel' ? '#111' : '#fff', 'middle')}`;
  const two = rows.length > 8, rh = two ? Math.min(54, 580 / Math.ceil(rows.length / 2)) : 64, colW = two ? 222 : 452;
  g += `<rect x="24" y="120" width="452" height="${f1((two ? Math.ceil(rows.length / 2) : rows.length) * rh + 20)}" rx="20" fill="#000" opacity="0.5"/>`;
  rows.forEach((i, k) => { const c = two ? k % 2 : 0, r = two ? Math.floor(k / 2) : k, x = 34 + c * colW, y = 150 + r * rh, isOut = dead.has(i), nm = TEAMS[i][1]; const fs_ = two ? Math.min(20, rh * 0.52) : 28; g += `<g opacity="${isOut ? 0.35 : 1}">${fl(i, two ? Math.min(17, rh * 0.42) : 22, x + 24, y, '#fff', 2)}${txt(x + 50, y + fs_ * 0.36, two && nm.length > 10 ? nm.slice(0, 9) + '.' : nm, fs_, '#fff', 'start', 700)}${isOut ? `<line x1="${x + 8}" y1="${y}" x2="${x + colW - 16}" y2="${y}" stroke="#ef4444" stroke-width="3"/>` : tagFn ? txt(x + colW - 18, y + fs_ * 0.36, tagFn(i), fs_, '#facc15', 'end') : ''}</g>`; });
  // marcador de eliminados
  g += `<rect x="1430" y="30" width="460" height="76" rx="20" fill="#000" opacity="0.6"/>${txt(1500, 82, 'OUT', 34, '#f87171', 'middle')}`;
  for (let k = 0; k < need; k++) g += `<circle cx="${1570 + k * 52}" cy="68" r="19" fill="${k < dead.size ? '#ef4444' : '#374151'}" stroke="#fff" stroke-width="3"/>${k < dead.size ? txt(1570 + k * 52, 79, '✕', 26, '#fff', 'middle') : ''}`;
  return g;
}
function feed(G, st) {
  let g = ''; const es = G.sim.ev.filter(e => ELIM_T.includes(e.type) && e.ball !== undefined && st - e.t >= 0 && st - e.t < 2.2).slice(-3);
  es.forEach((e, k) => { const d = st - e.t, a = clamp(d / 0.15), o = Math.min(a, clamp((2.2 - d) / 0.3)), y = 660 - (es.length - 1 - k) * 60; g += `<g opacity="${f1(Math.max(0.01, o))}" transform="translate(${f1((1 - easeOut(a)) * 80)},0)"><rect x="1430" y="${y - 40}" width="440" height="52" rx="26" fill="#7f1d1d" opacity="0.92"/>${fl(e.ball, 20, 1462, y - 14, '#fff', 2)}${txt(1494, y - 3, `${TEAMS[e.ball][1]} is OUT`, 28, '#fff', 'start', 700)}</g>`; });
  // "1 MORE TO GO" cuando falta uno
  const all = G.sim.ev.filter(e => ELIM_T.includes(e.type) && e.ball !== undefined).sort((a, b) => a.t - b.t), need = G.sim.out.length;
  if (need > 1) { const e = all[need - 2]; if (e) { const d = st - e.t; if (d > 0.2 && d < 1.6) { const k = easeOutBack(clamp((d - 0.2) / 0.3)), o = clamp((1.6 - d) / 0.3); g += `<g transform="translate(1210,150) scale(${sc(k)})" opacity="${f1(Math.max(0.01, o))}"><rect x="-260" y="-56" width="520" height="92" rx="20" fill="#facc15" stroke="#000" stroke-width="5"/>${txt(0, 12, 'ONE MORE OUT!', 56, '#111', 'middle')}</g>`; } } }
  return g;
}
const lerpN = (v, w, a) => Number.isInteger(v) && Number.isInteger(w) || Math.abs(w - v) > 250 ? (a < 0.5 ? v : w) : v + (w - v) * a;
const lerpFr = (A, B, a) => { if (Array.isArray(A) && Array.isArray(B)) return A.map((v, i) => typeof v === 'number' && typeof B[i] === 'number' ? lerpN(v, B[i], a) : lerpFr(v, B[i], a));
  if (A && B && typeof A === 'object' && typeof B === 'object') { const o = {}; for (const k in A) o[k] = typeof A[k] === 'number' && typeof B[k] === 'number' ? lerpN(A[k], B[k], a) : lerpFr(A[k], B[k], a); return o; }
  return a < 0.5 ? A : B; };
const sceneFrame = (G, st) => { const fs_ = G.sim.frames, x = clamp(st * FPS, 0, fs_.length - 1), i = Math.floor(x), j = Math.min(i + 1, fs_.length - 1); return i === j || x === i ? fs_[i] : lerpFr(fs_[i], fs_[j], x - i); };
const balls = (G, fr, BR, draw = (k, x, y) => true) => { let g = ''; fr.forEach((p, k) => { const [x, y, al] = p; if (al && ok(x, y) && draw(k, x, y)) g += fl(G.sim.ids[k], BR, x, y); }); return g; };

// ---------- ESCENAS ----------
function cupsScene(G, st) {
  const C = G4.CUPS, fr = sceneFrame(G, st), S = G.sim; let g = bg(G.bg, st, false);
  const floorY = x => C.FLOOR - Math.abs(x - C.CX) * 0.05;
  g += `<rect x="${C.L - 14}" y="40" width="14" height="${C.FLOOR - 40}" fill="#fbbf24" opacity="0.5"/><rect x="${C.R}" y="40" width="14" height="${C.FLOOR - 40}" fill="#fbbf24" opacity="0.5"/><path d="M${C.L},${f1(floorY(C.L))} L${C.CX},${C.FLOOR} L${C.R},${f1(floorY(C.R))} L${C.R},1080 L${C.L},1080 Z" fill="#3f2a10" stroke="#fbbf24" stroke-width="5"/>`;
  const bo = S.ev.some(e => e.type === 'boing' && st - e.t >= 0 && st - e.t < 0.25);
  for (const [a, z] of C.tramps) { const y = floorY((a + z) / 2), sq = bo ? 8 * Math.abs(Math.sin(st * 40)) : 0; g += `<path d="M${a + 10},${f1(y)} ${Array.from({ length: 8 }, (_, k) => `L${f1(a + 10 + (k + 0.5) * (z - a - 20) / 8)},${f1(y - 10 - (k % 2) * 14 + sq)}`).join(' ')} L${z - 10},${f1(y)}" fill="none" stroke="#9ca3af" stroke-width="4"/><rect x="${a}" y="${f1(y - 30 + sq)}" width="${z - a}" height="14" rx="7" fill="#22d3ee" stroke="#fff" stroke-width="3"/>`; }
  const rd = S.extra.rounds.filter(r => r.t0 <= st).pop() || S.extra.rounds[0], caught = fr.filter(p => p[3] === 'cup' && p[2]).length;
  for (let c = 0; c < 2; c++) { const [cx, cy] = G4.cupPos(c, st); g += `<line x1="${f1(cx)}" y1="${f1(cy - C.CUPR - 10)}" x2="${f1(cx)}" y2="40" stroke="${GREEN}" stroke-opacity="0.4" stroke-width="3"/><path d="M${f1(cx - C.CUPR)},${f1(cy)} A${C.CUPR},${C.CUPR} 0 0 0 ${f1(cx + C.CUPR)},${f1(cy)}" fill="${GREEN}" fill-opacity="0.18" stroke="${GREEN}" stroke-width="14" stroke-linecap="round"/>${txt(cx, cy - 20, 'SAFE', 30, GREEN, 'middle')}`; }
  const last = S.ev.filter(e => e.type === 'cannon' && e.t <= st).pop(), ang = last ? last.ang : -Math.PI / 2, rec = last && st - last.t < 0.12 ? -14 : 0;
  g += `<g transform="translate(${C.CX},${C.FLOOR - 70}) rotate(${f1(ang * 180 / Math.PI)})"><rect x="${-10 + rec}" y="-28" width="120" height="56" rx="14" fill="#374151" stroke="#111" stroke-width="5"/></g><circle cx="${C.CX}" cy="${C.FLOOR - 70}" r="48" fill="#1f2937" stroke="#111" stroke-width="5"/>`;
  if (last && st - last.t < 0.1) g += `<circle cx="${f1(C.CX + Math.cos(ang) * 120)}" cy="${f1(C.FLOOR - 70 + Math.sin(ang) * 120)}" r="28" fill="#fff6c2"/>`;
  const q = fr.map((p, k) => [p, k]).filter(([p]) => p[2] && p[3] === 'queue'); q.forEach(([p, k], j) => { g += fl(S.ids[k], 17, C.CX - 90 - (j % 8) * 36 - (j >= 8 ? 0 : 0), C.FLOOR - 24 - Math.floor(j / 8) * 34, '#fff', 2); });
  const glow = new Set(S.ev.filter(e => e.type === 'elim' && e.t > st && e.t - 0.9 <= st).map(e => e.ball));
  fr.forEach(([x, y, al, stt], k) => { if (!al || stt === 'queue' || !ok(x, y)) return; const id = S.ids[k]; if (glow.has(id)) g += `<circle cx="${f1(x)}" cy="${f1(y)}" r="${f1(C.BR + 12 + 5 * Math.sin(st * 30))}" fill="#ef4444" opacity="0.6"/>`; g += fl(id, C.BR, x, y); });
  g += burst(S.ev, st) + panel(G, st);
  g += `<rect x="900" y="30" width="420" height="76" rx="20" fill="#000" opacity="0.55"/>${txt(1110, 84, `CUPS ${caught}/${rd.cap}`, 46, caught >= rd.cap ? '#f87171' : GREEN, 'middle')}`;
  if (S.ev.some(e => e.type === 'full' && st - e.t >= 0 && st - e.t < 1.2)) g += stroked(1210, 590, 'CUPS FULL!', 110, '#f87171', 'middle', 14);
  return g;
}
function laserScene(G, st, hud = true) {
  const L = G4.LASER, fr = sceneFrame(G, st), S = G.sim; let g = bg(G.bg, st, false);
  g += `<rect x="${L.X1}" y="${L.Y1}" width="${L.X2 - L.X1}" height="${L.Y2 - L.Y1}" fill="#000" opacity="0.35" stroke="#ef4444" stroke-width="6"/>`;
  for (const ls of S.extra.lasers) { if (st < ls.tw || st > ls.te + 0.25) continue; const [x1, y1] = ls.p1, [x2, y2] = ls.p2; g += `<circle cx="${f1(x1)}" cy="${f1(y1)}" r="12" fill="#7f1d1d" stroke="#fff" stroke-width="3"/><circle cx="${f1(x2)}" cy="${f1(y2)}" r="12" fill="#7f1d1d" stroke="#fff" stroke-width="3"/>`; if (st < ls.ta) { const b = Math.floor(st * 12) % 2; g += `<line x1="${f1(x1)}" y1="${f1(y1)}" x2="${f1(x2)}" y2="${f1(y2)}" stroke="#ff4d4d" stroke-width="${b ? 4 : 2}" stroke-dasharray="16 10" opacity="${b ? 0.9 : 0.5}"/>`; } else { const k = st <= ls.te ? 1 : 1 - (st - ls.te) / 0.25; g += `<line x1="${f1(x1)}" y1="${f1(y1)}" x2="${f1(x2)}" y2="${f1(y2)}" stroke="#ff1f1f" stroke-width="${f1(40 * k)}" opacity="${f1(Math.max(0.01, 0.35 * k))}" stroke-linecap="round"/><line x1="${f1(x1)}" y1="${f1(y1)}" x2="${f1(x2)}" y2="${f1(y2)}" stroke="#ff3b3b" stroke-width="${f1(16 * k)}" stroke-linecap="round"/><line x1="${f1(x1)}" y1="${f1(y1)}" x2="${f1(x2)}" y2="${f1(y2)}" stroke="#fff" stroke-width="${f1(5 * k)}" stroke-linecap="round"/>`; } }
  g += balls(G, fr, 26) + burst(S.ev, st);
  return hud ? g + panel(G, st) : g;
}
function ringsScene(G, st) {
  const R = G4.RINGS, fr = sceneFrame(G, st), S = G.sim; let g = bg(G.bg, st, false);
  g += `<circle cx="${R.cx}" cy="${R.cy}" r="520" fill="none" stroke="${GREEN}" stroke-width="80" opacity="0.18"/>${txt(R.cx, R.cy - 470, 'SAFE ZONE', 28, GREEN, 'middle')}`;
  R.list.forEach((rg, ri) => { const gc = rg.spin * st, a0 = gc + rg.gap / 2, a1 = gc + TAU - rg.gap / 2, col = hsl([190, 280, 330][ri] + st * 30, 90, 60), p = `M${f1(R.cx + Math.cos(a0) * rg.R)},${f1(R.cy + Math.sin(a0) * rg.R)} A${rg.R},${rg.R} 0 1 1 ${f1(R.cx + Math.cos(a1) * rg.R)},${f1(R.cy + Math.sin(a1) * rg.R)}`; g += `<path d="${p}" fill="none" stroke="${col}" stroke-width="30" stroke-linecap="round" opacity="0.16"/><path d="${p}" fill="none" stroke="${col}" stroke-width="11" stroke-linecap="round"/><path d="${p}" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" opacity="0.85"/>`; });
  const glow = new Set(S.ev.filter(e => e.type === 'elim' && e.t > st && e.t - 0.8 <= st).map(e => e.ball));
  fr.forEach(([x, y, al, safe], k) => { const id = S.ids[k]; if (!al || !ok(x, y)) return; if (safe) g += `<circle cx="${f1(x)}" cy="${f1(y)}" r="33" fill="${GREEN}" opacity="0.5"/>`; if (glow.has(id)) g += `<circle cx="${f1(x)}" cy="${f1(y)}" r="${f1(35 + 5 * Math.sin(st * 30))}" fill="#ef4444" opacity="0.6"/>`; g += fl(id, 25, x, y); });
  const safeN = fr.filter(p => p[3]).length;
  g += burst(S.ev, st) + panel(G, st) + `<rect x="900" y="30" width="420" height="76" rx="20" fill="#000" opacity="0.55"/>${txt(1110, 84, `ESCAPED ${safeN}/${S.survivors.length}`, 40, GREEN, 'middle')}`;
  return g;
}
function funnelScene(G, st) {
  const F = G4.FUNNEL, fr = sceneFrame(G, st), S = G.sim; let g = bg(G.bg, st, false);
  g += `<defs><radialGradient id="fun"><stop offset="0" stop-color="#000"/><stop offset="0.25" stop-color="#083344"/><stop offset="1" stop-color="#155e75"/></radialGradient></defs><circle cx="${F.cx}" cy="${F.cy}" r="${F.R}" fill="url(#fun)" stroke="#67e8f9" stroke-width="10"/>`;
  for (let a = 0; a < 8; a++) { let d = ''; for (let s = 0; s <= 30; s++) { const r = F.HOLE + (F.R - F.HOLE) * s / 30, th = a * TAU / 8 + st * 0.8 + s * 0.12; d += `${s ? 'L' : 'M'}${f1(F.cx + Math.cos(th) * r)},${f1(F.cy + Math.sin(th) * r)}`; } g += `<path d="${d}" fill="none" stroke="#a5f3fc" stroke-opacity="0.12" stroke-width="3"/>`; }
  g += `<circle cx="${F.cx}" cy="${F.cy}" r="${F.HOLE + 10}" fill="#000" stroke="#ef4444" stroke-width="6"/>`;
  fr.forEach(([x, y, al], k) => { if (!al) return; const s = 0.65 + 0.35 * Math.hypot(x - F.cx, y - F.cy) / F.R; g += fl(S.ids[k], 26 * s, x, y); });
  for (const e of S.ev) { if (e.type !== 'drop') continue; const d = st - e.t; if (d >= 0 && d < 0.5) g += `<g opacity="${f1(Math.max(0.01, 1 - d / 0.5))}">${fl(e.ball, Math.max(2, 13 * (1 - d / 0.5)), lerp(e.x, F.cx, d / 0.5), lerp(e.y, F.cy, d / 0.5))}</g>`; }
  return g + panel(G, st);
}
const CAMS = new Map();
function camRace(G) { if (CAMS.has(G)) return CAMS.get(G); const FIN = G4.RACE.FIN, arr = []; let c = 0; G.sim.frames.forEach((fr, f) => { const lead = Math.max(...fr.map(p => Math.min(p[1], FIN + 200))), tg = clamp(lead - H * 0.6, -150, FIN + 300 - H); c = f === 0 ? tg : lerp(c, tg, 0.12); arr.push(c); }); CAMS.set(G, arr); return arr; }
function raceScene(G, st) {
  const C = G4.COURSE, X0 = G4.RACE.X0, FIN = G4.RACE.FIN, fr = sceneFrame(G, st), S = G.sim, f = Math.floor(st * FPS);
  const camY = camRace(G)[clamp(f, 0, G.sim.frames.length - 1)];
  let g = bg(G.bg, st, false), w = ''; const vis = y => y > camY - 100 && y < camY + H + 100;
  for (const pg of C.pegs) { if (!vis(pg.y)) continue; w += pg.bumper ? `<circle cx="${pg.x}" cy="${pg.y}" r="${pg.r}" fill="#ff2e88" stroke="#fff" stroke-width="5"/>` : `<circle cx="${pg.x}" cy="${pg.y}" r="${pg.r}" fill="#7dd3fc"/>`; }
  for (const sg of C.segs) { if (Math.max(sg.y1, sg.y2) < camY - 100 || Math.min(sg.y1, sg.y2) > camY + H + 100) continue; const y1 = clamp(sg.y1, camY - 200, camY + H + 200), y2 = clamp(sg.y2, camY - 200, camY + H + 200), k1 = (y1 - sg.y1) / ((sg.y2 - sg.y1) || 1), k2 = (y2 - sg.y1) / ((sg.y2 - sg.y1) || 1); w += `<line x1="${f1(sg.x1 + (sg.x2 - sg.x1) * k1)}" y1="${f1(y1)}" x2="${f1(sg.x1 + (sg.x2 - sg.x1) * k2)}" y2="${f1(y2)}" stroke="#c4b5fd" stroke-width="12" stroke-linecap="round"/>`; }
  for (const sp of C.spinners) { if (!vis(sp.cy)) continue; const a = sp.ph + sp.w * st, ca = Math.cos(a) * sp.len / 2, sa = Math.sin(a) * sp.len / 2; w += `<line x1="${f1(sp.cx - ca)}" y1="${f1(sp.cy - sa)}" x2="${f1(sp.cx + ca)}" y2="${f1(sp.cy + sa)}" stroke="#fbbf24" stroke-width="14" stroke-linecap="round"/><circle cx="${sp.cx}" cy="${sp.cy}" r="11" fill="#fff"/>`; }
  if (vis(FIN)) w += `<rect x="${X0 + 70}" y="${FIN}" width="940" height="300" fill="${GREEN}" opacity="0.35"/><rect x="${X0 + 70}" y="${FIN}" width="940" height="12" fill="${GREEN}"/>${txt(X0 + 540, FIN + 90, 'SAFE · FINISH', 60, '#fff', 'middle')}`;
  fr.forEach(([x, y, al, done], k) => { const yy = y - camY; if (!al || !ok(x, yy)) return; w += fl(S.ids[k], 24, x, y); });
  g += `<g transform="translate(0,${f1(-camY)})">${w}</g>`;
  const finN = fr.filter(p => p[3]).length;
  g += panel(G, st) + `<rect x="900" y="30" width="420" height="76" rx="20" fill="#000" opacity="0.55"/>${txt(1110, 84, `FINISHED ${finN}/${S.survivors.length}`, 40, GREEN, 'middle')}`;
  return g;
}
function bombScene(G, st, hud = true) {
  const B = G4.BOMB, S = G.sim, fr = sceneFrame(G, st); let g = bg(G.bg, st, false);
  g += `<rect x="${B.X1}" y="${B.Y1}" width="${B.X2 - B.X1}" height="${B.Y2 - B.Y1}" rx="30" fill="#000" opacity="0.35" stroke="#f87171" stroke-width="6"/>`;
  const hd = fr.holder, left = hd >= 0 ? fr.boomAt - st : 0;
  fr.p.forEach(([x, y, al], k) => { if (!al) return; if (k === hd) g += `<circle cx="${f1(x)}" cy="${f1(y)}" r="${f1(32 + 10 + 6 * Math.abs(Math.sin(st * (6 + 10 / Math.max(0.5, left)))))}" fill="#ef4444" opacity="0.45"/>`; g += fl(S.ids[k], 32, x, y); });
  if (hd >= 0) { const [x, y] = fr.p[hd]; g += `<g transform="translate(${f1(x + 26)},${f1(y - 34)})"><circle r="20" fill="#111" stroke="#fff" stroke-width="3"/><path d="M8,-16 Q18,-30 28,-26" stroke="#d97706" stroke-width="4" fill="none"/><circle cx="28" cy="-26" r="${f1(5 + 3 * Math.sin(st * 40))}" fill="#fde047"/></g>${stroked(x, y - 78, left.toFixed(1), 44, left < 1.5 ? '#f87171' : '#fff', 'middle', 8)}`; }
  for (const e of S.ev) { if (e.type !== 'boom') continue; const d = st - e.t; if (d < 0 || d > 0.7) continue; const o = 1 - d / 0.7; g += `<circle cx="${f1(e.x)}" cy="${f1(e.y)}" r="${f1(30 + d * 500)}" fill="none" stroke="#fff" stroke-width="${f1(10 * o)}" opacity="${f1(o)}"/><circle cx="${f1(e.x)}" cy="${f1(e.y)}" r="${f1(40 + d * 200)}" fill="#ff7a1f" opacity="${f1(o)}"/><circle cx="${f1(e.x)}" cy="${f1(e.y)}" r="${f1(20 + d * 110)}" fill="#ffd166" opacity="${f1(o)}"/>`; }
  g += burst(S.ev, st, 0.8, 24);
  return hud ? g + panel(G, st) : g;
}
function royaleScene(G, st) {
  const R = G4.ROY, fr = sceneFrame(G, st), S = G.sim; let g = bg(G.bg, st, false);
  const L = G4.lava(st), arc = (a0, a1) => { const large = ((a1 - a0) % TAU + TAU) % TAU > Math.PI ? 1 : 0; return `M${f1(R.cx + Math.cos(a0) * R.R)},${f1(R.cy + Math.sin(a0) * R.R)} A${R.R},${R.R} 0 ${large} 1 ${f1(R.cx + Math.cos(a1) * R.R)},${f1(R.cy + Math.sin(a1) * R.R)}`; };
  g += `<circle cx="${R.cx}" cy="${R.cy}" r="${R.R}" fill="#000" opacity="0.25"/><path d="${arc(L.c + L.hw, L.c + TAU - L.hw)}" fill="none" stroke="${GREEN}" stroke-width="16" stroke-linecap="round"/><path d="${arc(L.c + L.hw, L.c + TAU - L.hw)}" fill="none" stroke="#bbf7d0" stroke-width="4" stroke-linecap="round"/>`;
  g += `<path d="${arc(L.c - L.hw, L.c + L.hw)}" fill="none" stroke="#ff3d00" stroke-width="50" stroke-linecap="round" opacity="${f1(0.25 + 0.15 * Math.abs(Math.sin(st * 9)))}"/><path d="${arc(L.c - L.hw, L.c + L.hw)}" fill="none" stroke="#ff6a00" stroke-width="22" stroke-linecap="round"/><path d="${arc(L.c - L.hw, L.c + L.hw)}" fill="none" stroke="#ffd166" stroke-width="7" stroke-linecap="round"/>`;
  return g + balls(G, fr, 31) + burst(S.ev, st) + panel(G, st);
}
function hillScene(G, st) {
  const Hh = G4.HILL, fr = sceneFrame(G, st), S = G.sim;
  let g = `<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1e1b4b"/><stop offset="1" stop-color="#7c3aed"/></linearGradient></defs><rect width="${W}" height="${H}" fill="url(#sky)"/>`;
  const half = G4.hillHalf(st), x1 = Hh.cx - half, x2 = Hh.cx + half; let top = ''; for (let k = 0; k <= 30; k++) { const x = x1 + (x2 - x1) * k / 30; top += `${k ? 'L' : 'M'}${f1(x)},${f1(G4.hillY(x))}`; }
  g += `<path d="${top} L${f1(x2 - 40)},${f1(G4.hillY(x2) + 140)} L${Hh.cx},${f1(G4.hillY(x2) + 230)} L${f1(x1 + 40)},${f1(G4.hillY(x1) + 140)} Z" fill="#57534e" stroke="#292524" stroke-width="5"/><path d="${top}" fill="none" stroke="${GREEN}" stroke-width="20" stroke-linecap="round"/>`;
  if (st < 4) g += `<rect x="${Hh.X1 - 8}" y="380" width="8" height="260" fill="#93c5fd" opacity="${f1(0.6 * (1 - st / 4))}"/><rect x="${Hh.X2}" y="380" width="8" height="260" fill="#93c5fd" opacity="${f1(0.6 * (1 - st / 4))}"/>`;
  let wave = `M520,${Hh.WATER}`; for (let k = 0; k <= 40; k++) wave += ` L${f1(520 + k * 35)},${f1(Hh.WATER + 8 * Math.sin(st * 2 + k * 0.6))}`; g += `<path d="${wave} L1920,1080 L520,1080 Z" fill="#0ea5e9" opacity="0.9"/>`;
  const a = G4.wreckAng(st), wx = Hh.PIV[0] + Math.sin(a) * Hh.LEN, wy = Hh.PIV[1] + Math.cos(a) * Hh.LEN;
  g += `<line x1="${Hh.PIV[0]}" y1="${Hh.PIV[1]}" x2="${f1(wx)}" y2="${f1(wy)}" stroke="#9ca3af" stroke-width="8" stroke-dasharray="14 6"/><g transform="translate(${f1(wx)},${f1(wy)}) rotate(${f1((st * 120) % 360)})">${Array.from({ length: 8 }, (_, k) => `<path d="M0,${-Hh.WR - 18} L-10,${-Hh.WR + 4} L10,${-Hh.WR + 4} Z" fill="#d1d5db" transform="rotate(${k * 45})"/>`).join('')}<circle r="${Hh.WR}" fill="#374151" stroke="#111" stroke-width="6"/></g>`;
  g += balls(G, fr, 28);
  for (const e of S.ev) { if (e.type !== 'splash') continue; const d = st - e.t; if (d < 0 || d > 0.9) continue; for (let k = 0; k < 14; k++) { const an = -Math.PI * (0.15 + 0.7 * k / 13), v = 380 + (k * 37) % 200, x = e.x + Math.cos(an) * v * d, y = e.y + Math.sin(an) * v * d + 900 * d * d; if (y < Hh.WATER + 10) g += `<circle cx="${f1(x)}" cy="${f1(y)}" r="7" fill="#bae6fd" opacity="${f1(Math.max(0.01, 1 - d / 0.9))}"/>`; } }
  return g + panel(G, st);
}
function floorScene(G, st) {
  const F = G4.FLOOR, fr = sceneFrame(G, st), S = G.sim; let g = bg(G.bg, st, false);
  g += `<rect x="${F.X1 - 12}" y="120" width="12" height="900" fill="#93c5fd" opacity="0.6"/><rect x="${F.X2}" y="120" width="12" height="900" fill="#93c5fd" opacity="0.6"/>`;
  for (const tl of S.extra.tiles) { if (st > tl.fall + 0.8) continue; let y = tl.y, rot = 0, op = 1, col = GREEN; if (st >= tl.warn && st < tl.fall) col = Math.floor(st * 10) % 2 ? '#ef4444' : '#f59e0b'; if (st >= tl.fall) { const d = st - tl.fall; y += 900 * d * d + 40 * d; rot = d * 40 * (tl.x % 2 ? 1 : -1); op = Math.max(0.01, 1 - d / 0.8); col = '#ef4444'; } g += `<g transform="translate(${f1(tl.x + tl.w / 2)},${f1(y + 16)}) rotate(${f1(rot % 360)})" opacity="${f1(op)}"><rect x="${f1(-tl.w / 2 + 3)}" y="-16" width="${f1(tl.w - 6)}" height="32" rx="8" fill="${col}" stroke="#fff" stroke-width="3"/></g>`; }
  fr.forEach(([x, y, al], k) => { if (al && y < H + 40) g += fl(S.ids[k], 31, x, y); });
  return g + burst(S.ev, st) + panel(G, st);
}
function spikesScene(G, st) {
  const P = G4.SPK, fr = sceneFrame(G, st), S = G.sim; let g = bg(G.bg, st, false);
  g += `<rect x="${P.X1 - 14}" y="${P.TOP - 20}" width="14" height="${P.FY - P.TOP + 20}" fill="#fca5a5" opacity="0.5"/><rect x="${P.X2}" y="${P.TOP - 20}" width="14" height="${P.FY - P.TOP + 20}" fill="#fca5a5" opacity="0.5"/>`;
  g += `<rect x="${P.X1 - 14}" y="${P.FY}" width="${P.X2 - P.X1 + 28}" height="40" rx="8" fill="${GREEN}"/><rect x="${P.X1 - 14}" y="${P.FY + 40}" width="${P.X2 - P.X1 + 28}" height="${H - P.FY - 40}" fill="#052e16"/>`;
  g += `<rect x="${P.X1}" y="${P.TOP - 30}" width="${P.X2 - P.X1}" height="26" fill="#334155"/>`;
  for (const sp of S.extra.spikes) { if (st < sp.t0 || (sp.tl !== null && st > sp.tl + 0.5)) continue;
    if (st < sp.tf) { const k = (st - sp.t0) / (sp.tf - sp.t0), bl = Math.floor(st * 12) % 2; g += `<rect x="${f1(sp.x - 26)}" y="${P.TOP}" width="52" height="${P.FY - P.TOP}" fill="#ef4444" opacity="${f1(0.06 + 0.14 * k)}"/><path d="M${f1(sp.x - 22)},${P.TOP + 6} L${f1(sp.x + 22)},${P.TOP + 6} L${f1(sp.x)},${P.TOP + 44}Z" fill="${bl ? '#fde047' : '#ef4444'}"/><ellipse cx="${f1(sp.x)}" cy="${P.FY + 4}" rx="${f1(16 + 20 * k)}" ry="7" fill="#000" opacity="${f1(0.25 + 0.3 * k)}"/>`; continue; }
    const y = G4.spikeY(sp, st), o = sp.tl !== null ? clamp(1 - (st - sp.tl) / 0.5) : 1;
    g += `<g opacity="${f1(Math.max(0.01, o))}"><path d="M${f1(sp.x - 18)},${f1(y - 48)} L${f1(sp.x + 18)},${f1(y - 48)} L${f1(sp.x)},${f1(y + 46)}Z" fill="#cbd5e1" stroke="#111" stroke-width="4" stroke-linejoin="round"/><path d="M${f1(sp.x - 4)},${f1(y - 44)} L${f1(sp.x)},${f1(y + 30)}" stroke="#fff" stroke-width="4" opacity="0.7"/></g>`;
    if (sp.tl !== null && st - sp.tl < 0.3) { const d = st - sp.tl; for (let i = 0; i < 6; i++) { const a = Math.PI + i / 5 * Math.PI; g += `<circle cx="${f1(sp.x + Math.cos(a) * d * 260)}" cy="${f1(P.FY + Math.sin(a) * d * 160)}" r="5" fill="#a3e635" opacity="${f1(1 - d / 0.3)}"/>`; } } }
  fr.forEach(([x, y, al], k) => { if (al) g += fl(S.ids[k], 24, x, y); });
  return g + burst(S.ev, st) + panel(G, st);
}
function spinnerScene(G, st) {
  const P = G4.SPIN, fr = sceneFrame(G, st), S = G.sim; let g = bg(G.bg, st, false);
  for (let i = 0; i < 60; i++) g += `<circle cx="${(i * 263) % W}" cy="${(i * 517) % H}" r="${1 + i % 3}" fill="#fff" opacity="0.2"/>`;
  const R = G4.spinR(st);
  g += `<circle cx="${P.cx}" cy="${P.cy}" r="${f1(R + 14)}" fill="${GREEN_D}"/><circle cx="${P.cx}" cy="${P.cy}" r="${f1(R)}" fill="#bbf7d0" stroke="${GREEN}" stroke-width="10"/>`;
  for (let k = 1; k < 5; k++) g += `<circle cx="${P.cx}" cy="${P.cy}" r="${f1(R * k / 5)}" fill="none" stroke="${GREEN}" stroke-opacity="0.3" stroke-width="3"/>`;
  for (const q of G4.spinners(st)) { for (const arm of [0, Math.PI / 2]) { const a = q.a + arm, ca = Math.cos(a) * q.len / 2, sa = Math.sin(a) * q.len / 2; g += `<line x1="${f1(q.x - ca)}" y1="${f1(q.y - sa)}" x2="${f1(q.x + ca)}" y2="${f1(q.y + sa)}" stroke="#111" stroke-width="26" stroke-linecap="round"/><line x1="${f1(q.x - ca)}" y1="${f1(q.y - sa)}" x2="${f1(q.x + ca)}" y2="${f1(q.y + sa)}" stroke="#f472b6" stroke-width="16" stroke-linecap="round"/>`; } g += `<circle cx="${f1(q.x)}" cy="${f1(q.y)}" r="18" fill="#fff" stroke="#111" stroke-width="4"/>`; }
  fr.forEach(([x, y, al, fall], k) => { const id = S.ids[k]; if (al) { g += fl(id, 34, x, y); return; } if (fall !== null && st - fall < 0.7) { const d = (st - fall) / 0.7; g += `<g opacity="${f1(Math.max(0.01, 1 - d))}">${fl(id, Math.max(3, 34 * (1 - d * 0.8)), x, y)}</g>`; } });
  return g + panel(G, st);
}
function duelScene(G, st) {
  const A = G4.ARCH, S = G.sim, shots = S.extra.shots; let g = bg(G.bg, st, false);
  g += `<rect x="520" y="980" width="1400" height="100" fill="#14532d"/><rect x="520" y="975" width="1400" height="10" fill="#4ade80" opacity="0.6"/>`;
  const ty = G4.targetY(st);
  g += `<rect x="${A.TX + 30}" y="100" width="16" height="880" rx="8" fill="#334155"/><g transform="translate(${A.TX},${f1(ty)})">${['#fff', '#111', '#2563eb', '#dc2626', '#facc15'].map((c, k) => `<ellipse rx="${f1(40 * (A.RINGS[4 - k] / A.RINGS[4]))}" ry="${A.RINGS[4 - k]}" fill="${c}" stroke="#111" stroke-width="2"/>`).join('')}</g>`;
  for (const s of shots.filter(s => s.tHit <= st && s.pts > 0).slice(-8)) g += fl(s.bi, A.BR * 0.8, A.TX - 26, ty + s.off);
  for (const s of shots) { if (s.pts > 0 || st < s.tHit) continue; const d = st - s.tHit; if (d < 1.2) g += fl(s.bi, A.BR, A.TX - 40 - d * 60, Math.min(960, G4.targetY(s.tHit) + s.off + 600 * d * d)); }
  const cur = shots.find(s => st >= s.tf - 1.1 && st < s.tHit) || null;
  g += `<g transform="translate(${A.LX},${A.LY})"><rect x="-70" y="40" width="140" height="70" rx="14" fill="#78350f" stroke="#111" stroke-width="5"/><g transform="rotate(${f1(cur ? Math.atan2(cur.vy, cur.vx) * 180 / Math.PI : -35)})"><rect x="-10" y="-18" width="140" height="36" rx="12" fill="#a16207" stroke="#111" stroke-width="5"/></g><circle r="36" fill="#1f2937" stroke="#111" stroke-width="5"/></g>`;
  if (cur && st < cur.tf) g += fl(cur.bi, A.BR, A.LX, A.LY - 60);
  if (cur && st >= cur.tf) { const d = st - cur.tf; g += fl(cur.bi, A.BR, A.LX + cur.vx * d, A.LY + cur.vy * d + 0.5 * A.G * d * d); }
  for (const s of shots) { const d = st - s.tHit; if (d < 0 || d > 0.9) continue; const k = easeOutBack(clamp(d / 0.2)); g += `<g transform="translate(${A.TX - 170},${f1(G4.targetY(s.tHit) - 140)}) scale(${sc(k)})" opacity="${f1(Math.max(0.01, clamp((0.9 - d) / 0.3)))}">${stroked(0, 0, s.pts === 10 ? 'BULLSEYE! +10' : s.pts ? '+' + s.pts : 'MISS', s.pts === 10 ? 60 : 54, s.pts === 10 ? '#facc15' : s.pts ? '#fff' : '#f87171', 'middle', 10)}</g>`; }
  // marcador grande
  const sc_ = { [US]: 0, [IN]: 0 }; let n = { [US]: 0, [IN]: 0 }; for (const s of shots) if (s.tHit <= st) { sc_[s.bi] += s.pts; n[s.bi]++; }
  g += `<rect x="560" y="30" width="800" height="150" rx="28" fill="#000" opacity="0.65" stroke="#facc15" stroke-width="4"/>${fl(US, 46, 640, 105)}${txt(715, 125, sc_[US], 84, sc_[US] >= sc_[IN] ? '#facc15' : '#fff')}${txt(960, 125, 'VS', 44, '#fff', 'middle')}${txt(1205, 125, sc_[IN], 84, sc_[IN] >= sc_[US] ? '#facc15' : '#fff', 'end')}${fl(IN, 46, 1280, 105)}${txt(960, 168, `ARROW ${Math.min(8, Math.max(n[US], n[IN]) + (cur ? 0 : 0))}/8`, 26, '#cbd5e1', 'middle', 700)}`;
  return g + `<rect x="24" y="30" width="452" height="76" rx="20" fill="${G.col}"/>${txt(250, 82, 'THE FINAL', 44, '#111', 'middle')}`;
}
function camTrack(G) { if (CAMS.has(G)) return CAMS.get(G); const T = G4.TRACK, arr = []; let c = 0; const keep = G.sim.survivors.length;
  G.sim.frames.forEach((fr, f) => { const pr = fr.map(p => ({ y: p[1], fin: p[3], al: p[2] })).filter(o => o.al).sort((a, b) => b.y - a.y); const nFin = pr.filter(o => o.fin).length;
    let tg; const run = pr.filter(o => !o.fin); if (nFin >= keep - 6 && run.length) { const bub = run[Math.min(run.length - 1, keep - nFin - 1 < 0 ? 0 : keep - nFin - 1)]; tg = bub.y - H * 0.42; } else tg = (run[0] || pr[0]).y - H * 0.62;
    tg = clamp(tg, 0, T.END + 60 - H); c = f === 0 ? tg : lerp(c, tg, 0.07); arr.push(c); }); CAMS.set(G, arr); return arr; }
function trackScene(G, st) {
  const T = G4.TRACK, S = G.sim, f = clamp(Math.floor(st * FPS), 0, S.frames.length - 1), fr = sceneFrame(G, st), camA = camTrack(G), cxf = clamp(st * FPS, 0, camA.length - 1), ci = Math.floor(cxf), camY = camA[ci] + (camA[Math.min(ci + 1, camA.length - 1)] - camA[ci]) * (cxf - ci);
  let g = `<rect width="${W}" height="${H}" fill="#0b1026"/>`; for (let k = -1; k < 13; k++) { const yy = k * 100 - (camY % 100); g += `<rect x="0" y="${f1(yy)}" width="${W}" height="2" fill="#312e81"/>`; } for (let x = 0; x < W; x += 100) g += `<rect x="${x}" y="0" width="2" height="${H}" fill="#312e81"/>`;
  let w = ''; const y0 = camY - 80, y1 = camY + H + 80, vis = (a, b) => Math.max(a, b) > y0 && Math.min(a, b) < y1;
  const Lv = T.L.filter(p => p[1] > y0 - 60 && p[1] < y1 + 60), Rv = T.R.filter(p => p[1] > y0 - 60 && p[1] < y1 + 60), pl = P => P.map(p => `${f1(p[0])},${f1(p[1])}`).join(' ');
  if (Lv.length > 1) {
    w += `<polygon points="${pl(Lv)} ${pl(Rv.slice().reverse())}" fill="#e0f2fe"/>`;
    for (const m of T.muds) if (vis(m.y0, m.y1)) { const ml = T.L.filter(p => p[1] > m.y0 && p[1] < m.y1), mr = T.R.filter(p => p[1] > m.y0 && p[1] < m.y1); w += `<polygon points="${pl(ml)} ${pl(mr.slice().reverse())}" fill="#a855f7" opacity="0.75"/>`; for (let k = 0; k < 10; k++) { const yy = m.y0 + 20 + k * 16, xx = T.cx(yy) + Math.sin(k * 2.3) * T.hw(yy) * 0.6; w += `<circle cx="${f1(xx)}" cy="${f1(yy)}" r="${f1(8 + 4 * Math.sin(st * 4 + k))}" fill="#d8b4fe"/>`; } w += txt(T.cx(m.y0 + 75), m.y0 + 85, 'SLIME', 34, '#fff', 'middle', 800, ' opacity="0.9"'); }
    // meta y zona segura
    if (vis(T.FINY - 40, T.END)) { const fl_ = T.L.filter(p => p[1] >= T.FINY), fr_ = T.R.filter(p => p[1] >= T.FINY); w += `<polygon points="${pl(fl_)} ${pl(fr_.slice().reverse())}" fill="${GREEN}" opacity="0.28"/>`; const hwF = T.hw(T.FINY), xc = T.cx(T.FINY); for (let k = 0; k < 14; k++) for (let r = 0; r < 2; r++) w += `<rect x="${f1(xc - hwF + k * hwF / 7)}" y="${f1(T.FINY - 24 + r * 12)}" width="${f1(hwF / 7)}" height="12" fill="${(k + r) % 2 ? '#111' : '#fff'}"/>`; w += txt(T.cx(T.FINY + 260), T.FINY + 280, 'SAFE', 64, '#fff', 'middle', 800, ' opacity="0.85"'); }
    // muros con bordillo rojo/blanco
    for (const P of [Lv, Rv]) w += `<polyline points="${pl(P)}" fill="none" stroke="#ec4899" stroke-width="34" stroke-linejoin="round" opacity="0.25"/><polyline points="${pl(P)}" fill="none" stroke="#0f172a" stroke-width="20" stroke-linejoin="round"/><polyline points="${pl(P)}" fill="none" stroke="#f472b6" stroke-width="9" stroke-linejoin="round"/>`;
  }
  if (vis(T.Y0 - 140, T.Y0 - 120)) w += `<line x1="${f1(T.L[0][0])}" y1="${f1(T.L[0][1])}" x2="${f1(T.R[0][0])}" y2="${f1(T.R[0][1])}" stroke="#0f172a" stroke-width="22"/>`;
  if (st < 1.0 && vis(T.GATE_Y, T.GATE_Y)) { const gw = T.hw(T.GATE_Y); w += `<line x1="${f1(T.cx(T.GATE_Y) - gw)}" y1="${T.GATE_Y}" x2="${f1(T.cx(T.GATE_Y) + gw)}" y2="${T.GATE_Y}" stroke="#facc15" stroke-width="12"/>`; }
  for (const bo of T.boosts) if (vis(bo.y - 90, bo.y + 90)) { const x = T.cx(bo.y) + bo.u * T.hw(bo.y), ang = Math.atan2(1, T.dcx(bo.y)) * 180 / Math.PI - 90; w += `<g transform="translate(${f1(x)},${f1(bo.y)}) rotate(${f1(ang)})"><rect x="-48" y="-80" width="96" height="160" rx="16" fill="#0e7490" opacity="0.8"/>`; for (let k = 0; k < 3; k++) w += `<path d="M-28,${-50 + k * 40} l28,22 l28,-22" fill="none" stroke="#67e8f9" stroke-width="9" stroke-linecap="round" opacity="${(Math.floor(st * 8) - k) % 3 === 0 ? 1 : 0.35}"/>`; w += '</g>'; }
  for (const p of T.pegs) if (vis(p.y - 20, p.y + 20)) w += `<circle cx="${f1(p.x)}" cy="${f1(p.y + 4)}" r="${p.r + 3}" fill="#000" opacity="0.35"/><circle cx="${f1(p.x)}" cy="${f1(p.y)}" r="${p.r + 2}" fill="#0f172a"/><circle cx="${f1(p.x)}" cy="${f1(p.y)}" r="${p.r - 2}" fill="#e2e8f0"/>`;
  for (const p of T.islands) if (vis(p.y - 70, p.y + 70)) w += `<circle cx="${f1(p.x)}" cy="${f1(p.y + 6)}" r="${p.r + 4}" fill="#000" opacity="0.35"/><circle cx="${f1(p.x)}" cy="${f1(p.y)}" r="${p.r}" fill="#57534e" stroke="#0f172a" stroke-width="6"/><circle cx="${f1(p.x - 16)}" cy="${f1(p.y - 14)}" r="${p.r * 0.4}" fill="#78716c"/>`;
  for (const p of T.bumpers) if (vis(p.y - 40, p.y + 40)) { const pu = 1 + 0.08 * Math.sin(st * 9 + p.x); w += `<circle cx="${f1(p.x)}" cy="${f1(p.y)}" r="${f1(p.r * pu + 6)}" fill="#be185d" stroke="#0f172a" stroke-width="4"/><circle cx="${f1(p.x)}" cy="${f1(p.y)}" r="${f1(p.r * pu - 4)}" fill="#f472b6"/><circle cx="${f1(p.x)}" cy="${f1(p.y)}" r="${f1(p.r * 0.35)}" fill="#fff" opacity="0.85"/>`; }
  for (const sp of T.spinners) { if (!vis(sp.cy - 110, sp.cy + 110)) continue; const a = ((sp.ph + sp.w * st) % (2 * Math.PI) + 2 * Math.PI) % (2 * Math.PI), ca = Math.cos(a) * sp.len / 2, sa = Math.sin(a) * sp.len / 2; w += `<line x1="${f1(sp.cx - ca)}" y1="${f1(sp.cy - sa)}" x2="${f1(sp.cx + ca)}" y2="${f1(sp.cy + sa)}" stroke="#0f172a" stroke-width="24" stroke-linecap="round"/><line x1="${f1(sp.cx - ca)}" y1="${f1(sp.cy - sa)}" x2="${f1(sp.cx + ca)}" y2="${f1(sp.cy + sa)}" stroke="#fb923c" stroke-width="14" stroke-linecap="round"/><circle cx="${f1(sp.cx)}" cy="${f1(sp.cy)}" r="12" fill="#fff" stroke="#0f172a" stroke-width="4"/>`; }
  const glow = new Set(S.ev.filter(e => e.type === 'elim' && e.t > st && e.t - 0.7 <= st).map(e => e.ball));
  fr.forEach(([x, y, al, fin, hold], k) => { if (hold || !al) return; const yy = y - camY; if (!ok(x, yy, 60)) return; const id = S.ids[k]; if (glow.has(id)) w += `<circle cx="${f1(x)}" cy="${f1(y)}" r="${f1(36 + 5 * Math.sin(st * 30))}" fill="#ef4444" opacity="0.6"/>`; if (fin) w += `<circle cx="${f1(x)}" cy="${f1(y)}" r="33" fill="${GREEN}" opacity="0.45"/>`; w += `<circle cx="${f1(x + 5)}" cy="${f1(y + 7)}" r="26" fill="#000" opacity="0.25"/>` + fl(id, 26, x, y); });
  g += `<g transform="translate(0,${f1(-camY)})">${w}</g>`;
  // panel ordenado por posición en carrera
  const order = fr.map((p, k) => ({ id: S.ids[k], pg: p[3] ? 100 + (S.ev.find(e => e.type === 'finish' && e.ball === S.ids[k])?.place ? 100 - S.ev.find(e => e.type === 'finish' && e.ball === S.ids[k]).place : 0) : p[4] ? -1 : G4.trackProgress(p[0], p[1]) })).sort((a, b) => b.pg - a.pg).map(o => o.id);
  const nFin = fr.filter(p => p[3]).length;
  g += panel(G, st, null, order) + `<rect x="900" y="30" width="420" height="76" rx="20" fill="#000" opacity="0.55"/>${txt(1110, 84, `FINISHED ${nFin}/${S.survivors.length}`, 40, GREEN, 'middle')}`;
  return g;
}
const SCENE = { spikes: spikesScene, track: trackScene, cups: cupsScene, laser: laserScene, rings: ringsScene, funnel: funnelScene, race: raceScene, bomb: bombScene, royale: royaleScene, hill: hillScene, floor: floorScene, spinner: spinnerScene, duel: duelScene };

const SLOWK = 0.35;
GAMES.forEach(G => { const S = G.sim; let tE;
  if (G.key === 'duel') tE = S.extra.shots[S.extra.shots.length - 1].tHit;
  else if (G.key === 'track') tE = (S.ev.find(e => e.type === 'finish' && e.place === S.survivors.length) || { t: S.endT - 0.5 }).t;
  else { const es = S.ev.filter(e => ELIM_T.includes(e.type)); tE = es.length ? es[es.length - 1].t : S.endT - 0.5; }
  const a = Math.max(0.5, tE - 1.6), b = Math.min(S.endT, tE + 0.35); G.slow = { a, b, ex: (b - a) * (1 / SLOWK - 1), v1: a + (b - a) / SLOWK }; });
const toSim = (G, u) => { const { a, b, ex, v1 } = G.slow; return u < a ? u : u < v1 ? a + (u - a) * SLOWK : u - ex; };
const toVid = (G, s) => { const { a, b, ex } = G.slow; return s < a ? s : s < b ? a + (s - a) / SLOWK : s + ex; };
function playFrame(t, gi) {
  const G = GAMES[gi], st = Math.max(0, toSim(G, t - PRE)), end = st > G.sim.endT;
  CUR_ROT = rotMap(G, st); let g = SCENE[G.key](G, st); CUR_ROT = null;
  if (G.key !== 'duel') g += feed(G, st);
  { const u = t - PRE, { a, v1 } = G.slow; if (u > a - 0.3 && u < v1 + 0.4) { const o = Math.min(clamp((u - a + 0.3) / 0.3), clamp((v1 + 0.4 - u) / 0.4)), p = 0.85 + 0.15 * Math.abs(Math.sin(u * 5.2));
    g += `<defs><radialGradient id="vig" cx="50%" cy="50%" r="72%"><stop offset="0.55" stop-color="#7f1d1d" stop-opacity="0"/><stop offset="1" stop-color="#450a0a" stop-opacity="${f1(0.85 * p)}"/></radialGradient></defs><rect width="${W}" height="${H}" fill="url(#vig)" opacity="${f1(Math.max(0.01, o))}"/>`; } }
  if (t < PRE) {
    const k = easeOutBack(clamp(t / 0.35)), o = clamp((PRE - 0.3 - t) / 0.3);
    g += `<rect width="${W}" height="${H}" fill="#000" opacity="${f1(0.45 * o)}"/><g transform="translate(1210,430) scale(${sc(k)})" opacity="${f1(Math.max(0.01, o))}"><rect x="-600" y="-110" width="1200" height="200" rx="30" fill="${G.col}" stroke="#fff" stroke-width="7"/>${txt(0, -45, G.key === 'duel' ? 'GRAND FINAL' : `GAME ${gi + 1} / ${GAMES.length - 1} · ${G.sim.ids.length} → ${G.sim.survivors.length}`, 36, G.key === 'duel' ? '#111' : '#fff', 'middle', 700)}${txt(0, 40, G.name, G.name.length > 13 ? 84 : 100, G.key === 'duel' ? '#111' : '#fff', 'middle')}</g>${txt(1210, 600, G.rule, 44, '#fff', 'middle', 700, `opacity="${f1(Math.max(0.01, o))}"`)}`;
    if (t > 0.8) { const c = Math.floor((t - 0.8) / 0.5), kk = ((t - 0.8) % 0.5) / 0.5; if (c < 3) g += `<g transform="translate(1210,820) scale(${sc(1.3 - 0.3 * easeOut(kk))})">${stroked(0, 60, String(3 - c), 170, '#fff')}</g>`; }
  } else if (t < PRE + 0.5) g += `<g transform="translate(1210,560) scale(${sc(1.5 - (t - PRE))})" opacity="${f1(Math.max(0.01, 1 - (t - PRE) / 0.5))}">${stroked(0, 60, 'GO!', 200, '#4ade80')}</g>`;
  if (end) {
    const d = st - G.sim.endT, kk = easeOutBack(clamp(d / 0.45));
    g += `<rect width="${W}" height="${H}" fill="#000" opacity="${f1(0.6 * clamp(d / 0.4))}"/>`;
    if (G.key === 'duel') { g += `<g transform="translate(1210,450) scale(${sc(kk)})">${flagCircle(TEAMS[US][0], 170, '#facc15', 10)}${stroked(0, 270, 'USA WINS THE FINAL!', 90, '#facc15')}</g>${confetti(d, 90)}`; }
    else { const out = G.sim.out; g += `<g transform="translate(1210,330) scale(${sc(kk)})">${stroked(0, 0, 'GOING HOME', 110, '#f87171', 'middle', 14)}</g>`; out.forEach((id, k) => { const x = 1210 + (k - (out.length - 1) / 2) * 190, kk2 = easeOutBack(clamp((d - 0.2 - k * 0.12) / 0.35)); g += `<g transform="translate(${f1(x)},600) scale(${sc(kk2)})">${flagCircle(TEAMS[id][0], 70, '#ef4444', 7)}${txt(0, 115, TEAMS[id][1], 32, '#fff', 'middle', 700)}</g>`; }); }
  }
  return g;
}
// pantalla de eliminación: rejilla de 32 banderas
function elimFrame(t, gi) {
  const G = GAMES[gi], outNow = G.sim.out, before = new Set(); for (let k = 0; k < gi; k++) GAMES[k].sim.out.forEach(i => before.add(i));
  let g = bg('#1e1b4b', t);
  const left = NT - before.size - outNow.length;
  g += `<g transform="translate(${W / 2},110) scale(${sc(easeOutBack(clamp(t / 0.4)))})">${stroked(0, 0, `${left} COUNTRIES LEFT`, 84, '#facc15', 'middle', 12)}</g>`;
  TEAMS.forEach((_, i) => {
    const c = i % 8, r = Math.floor(i / 8), x = 270 + c * 196, y = 260 + r * 190, wasOut = before.has(i), k = outNow.indexOf(i);
    let g2 = `<g transform="translate(${x},${y})" opacity="${wasOut ? 0.22 : 1}">${flagCircle(TEAMS[i][0], 58, wasOut ? '#6b7280' : '#fff', 5)}${txt(0, 92, TEAMS[i][1], 24, '#fff', 'middle', 700)}`;
    if (k >= 0) { const d = t - 1.0 - k * 0.35; if (d > 0) { const s = easeOutBack(clamp(d / 0.25)); g2 += `<circle r="60" fill="#000" opacity="${f1(0.45 * clamp(d / 0.25))}"/><g transform="scale(${sc(1.6 - 0.6 * s)})" opacity="${f1(Math.max(0.01, clamp(d / 0.15)))}"><path d="M-42,-42 L42,42 M42,-42 L-42,42" stroke="#ef4444" stroke-width="16" stroke-linecap="round"/></g>`; } }
    if (!wasOut && k < 0 && t > 1.0 + outNow.length * 0.35 + 0.2) g2 += `<circle r="64" fill="none" stroke="${GREEN}" stroke-width="5" opacity="${f1(0.5 + 0.5 * Math.sin(t * 6 + i))}"/>`;
    g += g2 + '</g>';
  });
  const next = GAMES[gi + 1]; if (next && t > 4.4) { const kk = easeOutBack(clamp((t - 4.4) / 0.35)); g += `<g transform="translate(${W / 2},1010) scale(${sc(kk)})"><rect x="-360" y="-56" width="720" height="92" rx="24" fill="${next.col}" stroke="#fff" stroke-width="5"/>${txt(0, 14, next.key === 'duel' ? 'NEXT: THE FINAL · USA vs INDIA' : `NEXT: ${next.name}`, 42, next.key === 'duel' ? '#111' : '#fff', 'middle')}</g>`; }
  return g;
}
const crown = () => `<path d="M-90,40 L-90,-20 L-45,15 L0,-45 L45,15 L90,-20 L90,40 Z" fill="#facc15" stroke="#a16207" stroke-width="6" stroke-linejoin="round"/><circle cx="0" cy="-45" r="10" fill="#fff"/><circle cx="-90" cy="-20" r="8" fill="#fff"/><circle cx="90" cy="-20" r="8" fill="#fff"/>`;
function championFrame(t) {
  const fs_ = FINAL.sim.extra.score, ord = [US, IN, THIRD];
  let g = bg('#3b0764', t);
  g += `<g transform="translate(${W / 2},130) scale(${sc(easeOutBack(clamp(t / 0.6)))})">${stroked(0, 0, 'FLAG CLASH CHAMPION', 92, '#facc15', 'middle', 12)}</g>`;
  for (const [p, x] of [[1, 640], [0, 960], [2, 1280]]) { const kk = easeOutBack(clamp((t - 0.8 - (2 - p) * 0.35) / 0.5)), hh = [330, 240, 170][p], bi = ord[p]; g += `<g transform="translate(${x},0)"><rect x="-140" y="${f1(1080 - hh * Math.min(1, kk))}" width="280" height="${f1(hh * Math.min(1, kk))}" fill="${['#facc15', '#cbd5e1', '#f97316'][p]}"/>${kk > 0.05 ? txt(0, 1040, ['1st', '2nd', '3rd'][p], 60, '#111', 'middle') : ''}<g transform="translate(0,${1080 - hh - (p === 0 ? 170 : 120)}) scale(${sc(kk)})">${flagCircle(TEAMS[bi][0], p === 0 ? 150 : 100, p === 0 ? '#facc15' : '#fff', 8)}${txt(0, p === 0 ? -265 : -125, TEAMS[bi][1], p === 0 ? 60 : 44, '#fff', 'middle')}</g>${kk > 0.5 && p < 2 ? txt(0, 1080 - hh + 60, fs_[bi] + ' pts', 40, '#111', 'middle') : ''}</g>`; if (p === 0 && kk > 0.3) g += `<g transform="translate(${x},${1080 - hh - 170 - 185}) scale(0.8)">${crown()}</g>`; }
  if (t > 2.5) g += confetti(t - 2.5, 110);
  if (t > 4) g += `<g opacity="${f1(clamp((t - 4) / 0.4))}"><rect x="1420" y="210" width="470" height="130" rx="24" fill="#000" opacity="0.5"/>${txt(1655, 265, 'Can India get revenge?', 32, '#fff', 'middle', 700)}${txt(1655, 315, 'Comment your country!', 34, '#facc15', 'middle', 800)}</g>`;
  return g;
}
// INTRO: juego a pantalla completa + palabras rápidas en el centro
// ===== INTRO: plató de TV; la Tierra presenta sentada con micro, pantalla con juego + palabras, zoom a la pantalla =====
const SCR = { x: 840, y: 150, w: 1000, h: 562 };
const TALK = [[0.3, 'hype', 'Hey everyone, welcome to FLAG CLASH!'], [2.36, 'proud', 'Today we have 32 COUNTRIES...'], [4.7, 'hype', '10 GAMES...'], [5.76, 'evil', "and it's an ELIMINATION. Lose, and you go home."], [9.24, 'think', 'ONLY ONE WINS.'], [10.38, 'nervous', 'So tell me... WHO SURVIVES?'], [12.38, 'scream', "Let's find out!"]];
const WORDS = [[1.42, 2.82, 'FLAG CLASH', '#facc15', 150], [2.82, 4.7, '32 COUNTRIES', '#fff', 130], [4.7, 6.1, '10 GAMES', '#fff', 150], [6.1, 9.24, 'ELIMINATION', '#f87171', 140], [9.24, 11.24, 'ONLY ONE WINS', '#facc15', 125], [11.24, 13.6, 'WHO SURVIVES?', '#facc15', 125]];
function screenContent(t) {
  if (t >= ZOOM0) return playFrame(0, 0);
  let g = `<g transform="translate(960,540) scale(1.42) translate(-1210,-560)">${bombScene(HOOK, HOOK_FROM + t, false)}</g><rect width="${W}" height="${H}" fill="#000" opacity="0.3"/>`;
  for (const [t0, t1, w, col, size] of WORDS) { const d = t - t0; if (d < 0 || t > t1) continue; const k = 1.3 - 0.3 * easeOut(clamp(d / 0.14)), o = Math.min(clamp(d / 0.06), clamp((t1 - t) / 0.1)); g += `<g transform="translate(${W / 2},${H / 2}) scale(${sc(k)})" opacity="${f1(Math.max(0.01, o))}">${stroked(0, 45, w, size, col, 'middle', 18)}${w === 'FLAG CLASH' ? stroked(0, 150, 'ELIMINATION LEAGUE #1', 60, '#fff', 'middle', 10) : ''}</g>`; }
  return g;
}
function openFrame(t) {
  let g = `<defs><linearGradient id="wallG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0b1030"/><stop offset="1" stop-color="#1e1b4b"/></linearGradient><radialGradient id="spot" cx="0.5" cy="0" r="1"><stop offset="0" stop-color="#fef3c7" stop-opacity="0.35"/><stop offset="1" stop-color="#fef3c7" stop-opacity="0"/></radialGradient><linearGradient id="floorG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#312e81"/><stop offset="1" stop-color="#0f0d2e"/></linearGradient><clipPath id="scrC"><rect x="${SCR.x}" y="${SCR.y}" width="${SCR.w}" height="${SCR.h}"/></clipPath></defs>`;
  let st = `<rect width="${W}" height="${H}" fill="url(#wallG)"/>`;
  for (let k = 0; k < 9; k++) st += `<rect x="${k * 220 + 20}" y="0" width="8" height="820" fill="#4338ca" opacity="${f1(0.25 + 0.2 * Math.sin(t * 3 + k))}"/>`;          // tiras LED
  st += `<rect x="0" y="820" width="${W}" height="260" fill="url(#floorG)"/><rect x="0" y="816" width="${W}" height="6" fill="#facc15" opacity="0.7"/>`;
  for (const x of [380, 1340]) st += `<path d="M${x - 40},0 L${x + 40},0 L${x + 320},1080 L${x - 320},1080Z" fill="url(#spot)"/>`;
  // pantalla gigante
  st += `<rect x="${SCR.x - 22}" y="${SCR.y - 22}" width="${SCR.w + 44}" height="${SCR.h + 44}" rx="18" fill="#0f172a" stroke="#475569" stroke-width="6"/><rect x="${SCR.x + SCR.w / 2 - 14}" y="${SCR.y + SCR.h + 22}" width="28" height="${820 - SCR.y - SCR.h - 22}" fill="#334155"/>`;
  st += `<g clip-path="url(#scrC)"><g transform="translate(${SCR.x},${SCR.y}) scale(${SCR.w / W})">${screenContent(t)}</g></g>`;
  if (t < ZOOM0) st += `<rect x="${SCR.x + 20}" y="${SCR.y + 20}" width="104" height="40" rx="8" fill="#dc2626"/><circle cx="${SCR.x + 40}" cy="${SCR.y + 40}" r="7" fill="#fff" opacity="${Math.sin(t * 6) > 0 ? 1 : 0.3}"/>${txt(SCR.x + 82, SCR.y + 52, 'LIVE', 28, '#fff', 'middle', 800)}`;
  // sillón + Tierra + micro
  const ex = 420, ey = 590, R = 150;
  st += `<ellipse cx="${ex}" cy="900" rx="300" ry="36" fill="#000" opacity="0.4"/><rect x="${ex - 40}" y="820" width="80" height="70" fill="#111"/>`;
  st += `<rect x="${ex - 210}" y="${ey - 210}" width="420" height="380" rx="70" fill="#b91c1c" stroke="#111" stroke-width="8"/><rect x="${ex - 175}" y="${ey - 180}" width="350" height="320" rx="55" fill="#dc2626"/>`;
  let cur = TALK[0]; for (const c of TALK) if (t >= c[0]) cur = c; const d = t - cur[0], face = F[cur[1]][0], talking = t > 0.3 && t < 13.2;
  const pop = d < 0.3 ? 1 + 0.12 * Math.sin(d / 0.3 * Math.PI) : 1, tk = talking ? 1 + 0.035 * Math.sin(t * 24) : 1, bob = 5 * Math.sin(t * 2.4);
  st += `<g transform="translate(${ex},${f1(ey + bob)}) scale(${sc(pop * tk)},${sc(pop / tk)})"><image href="${EFACE[face]}" x="${-R * 1.3}" y="${-R * 1.3}" width="${R * 2.6}" height="${R * 2.6}"/>${headset(R)}</g>`;
  st += `<rect x="${ex - 250}" y="${ey + 100}" width="500" height="110" rx="40" fill="#991b1b" stroke="#111" stroke-width="8"/>`;                 // cojín delante
  for (const sx of [-1, 1]) st += `<rect x="${ex + sx * 235 - 45}" y="${ey - 20}" width="90" height="230" rx="40" fill="#b91c1c" stroke="#111" stroke-width="8"/>`;  // brazos
  st += `<path d="M${ex + 330},820 L${ex + 330},${ey + 80} Q${ex + 330},${ey - 20} ${ex + 200},${ey + 40}" fill="none" stroke="#1f2937" stroke-width="14" stroke-linecap="round"/><ellipse cx="${ex + 330}" cy="822" rx="60" ry="12" fill="#1f2937"/>`;
  st += `<g transform="translate(${ex + 175},${ey + 50}) rotate(-35)"><rect x="-26" y="-50" width="52" height="86" rx="26" fill="#111" stroke="#9ca3af" stroke-width="5"/>${[0, 1, 2, 3].map(k => `<line x1="-20" y1="${-38 + k * 12}" x2="20" y2="${-38 + k * 12}" stroke="#6b7280" stroke-width="3"/>`).join('')}</g>`;
  // bocadillo
  if (false) { const k = easeOutBack(clamp(d / 0.2)), L = wrap(cur[2]), bw = Math.max(...L.map(l => l.length)) * 25 + 70, bh = 40 + L.length * 52, bx = ex - bw / 2 + 60, by = 110;
    st += `<g transform="translate(${ex},${by + bh}) scale(${sc(k)}) translate(${-ex},${-(by + bh)})"><path d="M${ex - 10},${by + bh - 4} L${ex + 10},${ey - R - 4} L${ex + 50},${by + bh - 4}Z" fill="#fff" stroke="#111" stroke-width="6" stroke-linejoin="round"/><rect x="${f1(bx)}" y="${by}" width="${f1(bw)}" height="${bh}" rx="30" fill="#fff" stroke="#111" stroke-width="6"/><rect x="${ex - 6}" y="${by + bh - 10}" width="54" height="12" fill="#fff"/>${L.map((l, i) => txt(bx + bw / 2, by + 64 + i * 52, l, 42, '#111', 'middle', 800)).join('')}</g>`; }
  // público
  const cheer = t < 1.4 || t > 12.4 ? 1 : 0.25;
  for (const [row, yb, r, n, off] of [[0, 965, 46, 17, 0], [1, 1050, 60, 13, 60]]) for (let k = 0; k < n; k++) { const id = (k * 7 + row * 11) % TEAMS.length, x = off + k * (W / (n - 0.5)), j = Math.abs(Math.sin(t * (7 + (k % 3)) + k * 1.7)) * 22 * cheer;
    st += `<ellipse cx="${f1(x)}" cy="${yb + r - 4}" rx="${r * 0.8}" ry="${r * 0.18}" fill="#000" opacity="0.4"/>` + fl(id, r, x, yb - j, '#111', 4) + `<circle cx="${f1(x)}" cy="${f1(yb - j)}" r="${r}" fill="#0b1030" opacity="${row ? 0.42 : 0.55}"/>`; }
  // zoom a la pantalla
  if (t >= ZOOM0) { const e = easeInOut(clamp((t - ZOOM0) / (OPEN - ZOOM0 - 0.15))), k = 1 + (W / SCR.w - 1) * e, cx0 = SCR.x + SCR.w / 2, cy0 = SCR.y + SCR.h / 2, tx = lerp(cx0, W / 2, e), ty = lerp(cy0, H / 2, e);
    return g + `<g transform="translate(${f1(tx)},${f1(ty)}) scale(${(k).toFixed(4)}) translate(${-cx0},${-cy0})">${st}</g>`; }
  return g + st;
}
function stingFrame(t) { let g = bg('#1e1b4b', t); g += `<g transform="translate(${W / 2},400) scale(${sc(easeOutBack(clamp(t / 0.45)))})">${stroked(0, 0, 'FLAG CLASH', 170, '#facc15', 'middle', 16)}${stroked(0, 110, 'ELIMINATION LEAGUE #1', 60, '#fff', 'middle', 10)}</g>`; TEAMS.forEach(([c], i) => { const kk = easeOutBack(clamp((t - 0.35 - i * 0.03) / 0.25)); g += `<g transform="translate(${150 + (i % 16) * 108},${700 + Math.floor(i / 16) * 120}) scale(${sc(kk)})">${flagCircle(c, 44, '#fff', 4)}</g>`; }); return g; }
// ===== COMENTARISTA: la bola Tierra (40 caras de Google Flow en ./earth) =====
const EDIR = new URL('./earth/', import.meta.url).pathname;
const EFACE = Array.from({ length: 41 }, (_, n) => n ? 'data:image/png;base64,' + fs.readFileSync(`${EDIR}e${String(n).padStart(2, '0')}.png`).toString('base64') : '');
const F = { shock: [1, 21], laugh: [2, 22], hype: [3, 23], angry: [4, 24], cry: [5, 25], nervous: [6, 26], smug: [7, 27], think: [8, 28], scream: [9, 29], sad: [10, 30], love: [11, 31], gasp: [12, 32], evil: [13, 33], confused: [14, 34], bored: [15, 35], proud: [16, 36], scared: [17, 37], yuck: [18, 38], wink: [19, 39], dizzy: [20, 40] };
const COMM = []; let crng = 7; const cr = () => (crng = (crng * 16807) % 2147483647) / 2147483647;
// frases ya grabadas: se prefieren para no tener que regrabar
const REC = new Map(), USED = new Map();
try { for (const k of Object.keys(JSON.parse(fs.readFileSync(new URL('./voice_lines.json', import.meta.url))).lines)) { const x = k.replace(/#\d+$/, ''); REC.set(x, (REC.get(x) || 0) + 1); } } catch (e) {}
const avail = x => (REC.get(x) || 0) > (USED.get(x) || 0);
const pick = cands => cands.find(([, x]) => avail(x)) || cands[0];
const shuf = a => a.map(v => [cr(), v]).sort((p, q) => p[0] - q[0]).map(p => p[1]);
const say = (t, mood, text, dur = 3.0) => { const last = COMM[COMM.length - 1]; if (last && (t < last.t + 2.6 || last.text === text)) return; COMM.push({ t, face: F[mood][cr() < 0.5 ? 0 : 1], text, dur }); USED.set(text, (USED.get(text) || 0) + 1); };
const INTRO = { track: ['hype', "Marble race time! The last four to cross the line are going home!"], laser: ['evil', "First game: the lasers! Touch one and you're out, so don't get zapped!"], spikes: ['scared', 'Spike rain! Watch the sky and dodge the spikes, or you are done!'], rings: ['think', 'Escape the rings! Stay inside or you are done, it is that simple!'], funnel: ['wink', 'Into the funnel we go! Fall through the hole and say goodbye!'], race: ['hype', 'Plinko race! This one is pure luck and pure chaos!'], bomb: ['evil', "Hot bomb! Whoever is holding it when it explodes is going home!"], royale: ['nervous', 'The lava ring is closing in! Stay away from the edge!'], hill: ['proud', 'Wrecking ball! Stay on the island if you can!'], floor: ['scared', 'The floor is sinking! Stay on the tiles as long as you can!'], spinner: ['dizzy', 'Spinner arena! Only the strongest will survive the spin!'], duel: ['hype', 'This is it, the GRAND FINAL! USA versus INDIA, winner takes it all!'] };
const BYE = [['laugh', 'Bye bye {c}, thanks for playing!'], ['scream', 'NOOO! {c} is eliminated!'], ['shock', 'Oh my god, {c} is OUT!'], ['smug', 'See ya later, {c}! Off you go!'], ['sad', 'Ouch... that is the end for {c}.'], ['cry', '{c} is going home... I am so sad!'], ['gasp', 'Wait, what?! {c} is gone already?!'], ['yuck', 'Yikes! That was painful for {c}!']];
const SAFE = [['proud', 'USA is still alive and looking good!'], ['nervous', 'India, be careful, please be careful!'], ['think', 'Who do you think will survive this one?'], ['hype', 'This is absolutely INSANE, look at them go!']];
for (const sg of SEG) {
  if (sg.type === 'play') { const G = GAMES[sg.gi], t0 = sg.t0 + PRE; const [m, tx] = INTRO[G.key]; say(sg.t0 + 0.4, m, tx, 2.0);
    if (G.key === 'duel') { const L = G.sim.endT; let lead = null; G.sim.extra.shots.forEach((sh, i) => { const c = TEAMS[sh.bi][1], a = sh.sc[US], b = sh.sc[IN], ld = a > b ? US : b > a ? IN : 'tie', tt = t0 + sh.tHit + 0.1; let m = null, tx = null;
      if (ld !== lead && i > 0) { if (ld === 'tie') [m, tx] = ['shock', `It is TIED, ${a} to ${b}! Unbelievable!`]; else if (ld === IN) [m, tx] = ['scared', 'India takes the lead! USA is in trouble!']; else [m, tx] = ['hype', 'USA is back in front! What a shot!']; }
      else if (sh.pts === 10) [m, tx] = ['gasp', `BULLSEYE for ${c}! Perfect ten!`]; else if (sh.pts === 0) [m, tx] = ['laugh', `${c} MISSED! Oh no, zero points!`]; else if (i === G.sim.extra.shots.length - 2) [m, tx] = ['nervous', 'Last arrow! Everything comes down to this!'];
      lead = ld; if (m) say(tt, m, tx, 2.6); }); say(t0 + L + 0.3, 'love', 'USA WINS IT ALL! What a final, what a champion!', 3.6); continue; }
    const es = G.sim.ev.filter(e => ELIM_T.includes(e.type) && e.ball !== undefined).sort((a, b) => a.t - b.t);
    if (es.length && es[0].t > 6) say(t0 + Math.min(es[0].t - 3, 2 + cr() * 3), ...pick(shuf(SAFE)));
    for (const e of es) { const [mm, tt] = pick(shuf(BYE).map(([m, x]) => [m, x.replace('{c}', TEAMS[e.ball][1])])); say(t0 + e.t + 0.15, mm, tt); }
    { const [mm, tt] = pick(shuf([['laugh', 'That was brutal! Nobody is safe in this league!'], ['cry', 'Pack your bags, it is time to go home!']])); say(t0 + G.sim.endT + 0.6, mm, tt, 3.0); } }
  if (sg.type === 'elim') { const G = GAMES[sg.gi], nx = GAMES[sg.gi + 1], cap = w => w.charAt(0) + w.slice(1).toLowerCase(); say(sg.t0 + 0.8, cr() < 0.5 ? 'sad' : 'smug', `Only ${G.sim.survivors.length} countries left! It is getting serious now!`, 3.2); if (nx) say(sg.t0 + 4.4, nx.key === 'duel' ? 'scream' : 'evil', nx.key === 'duel' ? 'Next up... THE FINAL! I am so nervous!' : `Next up: ${nx.name.split(' ').map(cap).join(' ')}! Get ready!`, 3.0); }
  if (sg.type === 'champ' || sg === SEG[SEG.length - 1]) say(sg.t0 + 1.0, 'love', 'Thanks for watching! Comment your country and I will add it next time!', 6);
}
// relleno: si hay más de 7 s sin hablar durante un juego, comenta algo de un país vivo (en la carrera, quién lidera)
const FILL = [['hype', 'Nobody can stop {c} right now!'], ['gasp', 'Did you see that move from {c}?!'], ['nervous', 'Careful {c}, you are so close to the edge!'], ['laugh', '{c} is having way too much fun!'], ['scared', 'Oh no, I can not even watch this!'], ['evil', 'Somebody is going home very soon...'], ['think', 'My money is on {c} for this one!'], ['proud', 'What a smart move by {c}!'], ['shock', 'WOW! That was SO close!'], ['hype', 'Tell me in the comments who you support!'], ['dizzy', 'My head is spinning just watching this!'], ['wink', '{c} knows exactly what to do!'], ['hype', 'Go {c}, go go go!'], ['gasp', 'Look at {c}, that was crazy!'], ['nervous', '{c} is in real danger now!'], ['laugh', '{c} is flying all over the place!'], ['think', 'Hmm... is {c} planning something?'], ['proud', 'USA is looking really strong today!'], ['scared', 'India, watch out behind you!'], ['dizzy', 'So much chaos, I love it!']];
for (const sg of SEG) { if (sg.type !== 'play') continue; const G = GAMES[sg.gi]; const t0 = sg.t0 + PRE, S = G.sim; if (G.key === 'duel') { const DL = [['nervous', 'My heart can not take this anymore!'], ['hype', 'Come on USA, you can do it!'], ['gasp', 'India is SO good at this, wow!'], ['scared', 'Who is going to win this?!'], ['think', 'Every single point counts now!']]; let q = 0; for (let t = t0 + 2; t < t0 + S.endT - 1; t += 0.5) { if (COMM.some(c => Math.abs(c.t - t) < 3.8)) continue; const [m, x] = DL[q++ % DL.length]; COMM.push({ t, face: F[m][q % 2], text: x, dur: 3.0 }); COMM.sort((a, b) => a.t - b.t); } continue; }
  for (let t = t0 + 3; t < t0 + S.endT - 2; t += 0.5) { const near = COMM.some(c => Math.abs(c.t - t) < 3.8); if (near) continue;
    const st = t - t0, fr = S.frames[clamp(Math.floor(st * FPS), 0, S.frames.length - 1)], alive0 = S.ids.filter((id, k) => Array.isArray(fr) && Array.isArray(fr[k]) && fr[k][2] && !fr[k][3]), alive = alive0.length ? alive0 : S.survivors;
    const cands = [];
    if (G.key === 'track') { let best = -1, bi = 0; fr.forEach((p, k) => { if (p[2] && !p[3]) { const pg = G4.trackProgress(p[0], p[1]); if (pg > best) { best = pg; bi = k; } } }); cands.push(['hype', `${TEAMS[S.ids[bi]][1]} is in the lead now!`]); }
    for (const [m, tx] of shuf(FILL)) { if (!tx.includes('{c}')) cands.push([m, tx]); else for (const id of shuf(alive)) cands.push([m, tx.replace('{c}', TEAMS[id][1])]); }
    const ok = cands.filter(([, x]) => !COMM.some(c => c.text === x && Math.abs(c.t - t) < 60)); if (!ok.length) continue;
    const [mood, text] = ok.find(([, x]) => avail(x)) || (G.key === 'track' && cr() < 0.6 ? ok[0] : ok[Math.floor(cr() * ok.length)]);
    COMM.push({ t, face: F[mood][cr() < 0.5 ? 0 : 1], text, dur: 3.0 }); USED.set(text, (USED.get(text) || 0) + 1); COMM.sort((a, b) => a.t - b.t); } }
COMM.sort((a, b) => a.t - b.t);
const wrap = s => { if (s.length <= 18) return [s]; const w = s.split(' '); let a = '', i = 0; while (i < w.length && (a + ' ' + w[i]).trim().length <= Math.ceil(s.length / 2) + 2) a = (a + ' ' + w[i++]).trim(); return [a, w.slice(i).join(' ')]; };
// accesorios de streamer (auriculares + micro de diadema) alrededor de la bola de radio R centrada en 0,0
const headset = R => `<path d="M${-R * 0.98},${-R * 0.05} A${R * 1.02},${R * 1.1} 0 0 1 ${R * 0.98},${-R * 0.05}" fill="none" stroke="#111" stroke-width="${R * 0.2}" stroke-linecap="round"/><path d="M${-R * 0.98},${-R * 0.05} A${R * 1.02},${R * 1.1} 0 0 1 ${R * 0.98},${-R * 0.05}" fill="none" stroke="#ef4444" stroke-width="${R * 0.07}" stroke-linecap="round"/>`
  + [-1, 1].map(sx => `<rect x="${f1(sx * R * 0.98 - R * 0.2)}" y="${f1(-R * 0.36)}" width="${f1(R * 0.4)}" height="${f1(R * 0.7)}" rx="${f1(R * 0.16)}" fill="#111"/><rect x="${f1(sx * R * 0.98 - R * 0.12)}" y="${f1(-R * 0.26)}" width="${f1(R * 0.24)}" height="${f1(R * 0.5)}" rx="${f1(R * 0.1)}" fill="#ef4444"/>`).join('')
  + `<path d="M${-R * 0.95},${R * 0.2} Q${-R * 0.85},${R * 0.75} ${-R * 0.3},${R * 0.62}" fill="none" stroke="#111" stroke-width="${R * 0.07}" stroke-linecap="round"/><circle cx="${-R * 0.27}" cy="${R * 0.61}" r="${R * 0.11}" fill="#1f2937" stroke="#111" stroke-width="${R * 0.03}"/>`;
const CAM = { x: 24, y: 748, w: 452, h: 300 };
function earth(time, sgType) {
  if (sgType === 'open') return '';
  let cur = null; for (const c of COMM) { if (c.t <= time) cur = c; else break; }
  const { x: X, y: Y, w: Wc, h: Hc } = CAM, ex = X + Wc / 2, ey = Y + Hc * 0.6, R = 100;
  const face = cur && time < cur.t + cur.dur + 1.0 ? cur.face : 36, d = cur ? time - cur.t : 9;
  const pop = d < 0.3 ? 1 + 0.12 * Math.sin(d / 0.3 * Math.PI) : 1, talk = cur && cur.text && d < cur.dur ? 1 + 0.03 * Math.sin(time * 26) : 1;
  const bob = 4 * Math.sin(time * 2.6), rot = 3 * Math.sin(time * 1.7);
  let g = `<defs><clipPath id="camC"><rect x="${X}" y="${Y}" width="${Wc}" height="${Hc}" rx="18"/></clipPath><linearGradient id="camBg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2e1065"/><stop offset="1" stop-color="#0c0a1f"/></linearGradient></defs>`;
  g += `<rect x="${X - 8}" y="${Y - 8}" width="${Wc + 16}" height="${Hc + 16}" rx="24" fill="#000" opacity="0.45"/>`;
  g += `<g clip-path="url(#camC)"><rect x="${X}" y="${Y}" width="${Wc}" height="${Hc}" fill="url(#camBg)"/>`;
  g += `<rect x="${X}" y="${Y + 40}" width="${Wc}" height="6" fill="#a855f7" opacity="${f1(0.5 + 0.3 * Math.sin(time * 2))}"/><rect x="${X + 20}" y="${Y + 92}" width="90" height="8" rx="3" fill="#4c1d95"/>${[0, 1, 2].map(k => `<rect x="${X + 26 + k * 26}" y="${Y + 62 + k * 4}" width="18" height="${30 - k * 4}" fill="${['#f59e0b', '#22c55e', '#3b82f6'][k]}" opacity="0.8"/>`).join('')}`;
  // silla gaming
  g += `<rect x="${ex - 105}" y="${ey - 120}" width="210" height="300" rx="46" fill="#111" stroke="#000" stroke-width="5"/><rect x="${ex - 72}" y="${ey - 104}" width="144" height="280" rx="34" fill="#dc2626"/><rect x="${ex - 40}" y="${ey - 112}" width="80" height="26" rx="10" fill="#111"/>`;
  g += `<g transform="translate(${ex},${f1(ey + bob)}) rotate(${f1(rot)}) scale(${sc(pop * talk)},${sc(pop / talk)})"><image href="${EFACE[face]}" x="${-R * 1.3}" y="${-R * 1.3}" width="${R * 2.6}" height="${R * 2.6}"/>${headset(R)}</g>`;
  g += `<rect x="${ex - 150}" y="${Y + Hc - 22}" width="300" height="40" rx="10" fill="#111"/></g>`;          // borde de la mesa
  g += `<rect x="${X}" y="${Y}" width="${Wc}" height="${Hc}" rx="18" fill="none" stroke="#facc15" stroke-width="6"/>`;
  g += `<rect x="${X + 14}" y="${Y + 14}" width="78" height="30" rx="7" fill="#dc2626"/><circle cx="${X + 30}" cy="${Y + 29}" r="6" fill="#fff" opacity="${Math.sin(time * 6) > 0 ? 1 : 0.3}"/>${txt(X + 62, Y + 38, 'LIVE', 22, '#fff', 'middle', 800)}`;
  g += `<rect x="${X + Wc / 2 - 70}" y="${Y + Hc - 20}" width="140" height="38" rx="10" fill="#facc15" stroke="#111" stroke-width="4"/>${txt(X + Wc / 2, Y + Hc + 9, 'EARTH', 26, '#111', 'middle', 800)}`;
  if (sgType === 'elim') g = `<g transform="translate(${W - 12},${H - 4}) scale(0.4) translate(${-(X + Wc)},${-(Y + Hc + 22)})">${g}</g>`;
  if (false) {
    const k = easeOutBack(clamp(d / 0.22)), o = clamp((cur.dur - d) / 0.2), L = wrap(cur.text), bw = Math.max(...L.map(l => l.length)) * 21 + 60, bh = 34 + L.length * 44, ax = X - 10, ay = Y + Hc * 0.45, top = sgType === 'elim', bx = top ? W - 40 - bw : ax - 24 - bw, by = top ? 28 : ay - bh / 2;
    g += `<g opacity="${f1(Math.max(0.01, o))}" transform="translate(${ax},${ay}) scale(${sc(k)}) translate(${-ax},${-ay})">${top ? '' : `<path d="M${bx + bw - 6},${f1(ay - 16)} L${ax},${ay} L${bx + bw - 6},${f1(ay + 14)}Z" fill="#fff" stroke="#111" stroke-width="5" stroke-linejoin="round"/>`}<rect x="${f1(bx)}" y="${f1(by)}" width="${f1(bw)}" height="${f1(bh)}" rx="26" fill="#fff" stroke="#111" stroke-width="5"/>${top ? '' : `<rect x="${f1(bx + bw - 14)}" y="${f1(ay - 13)}" width="14" height="26" fill="#fff"/>`}`;
    L.forEach((l, i) => g += txt(bx + bw / 2, by + 56 + i * 44, l, 36, '#111', 'middle', 700));
    g += '</g>';
  }
  return g;
}
function frame(time) {
  const sg = SEG.find(s => time >= s.t0 && time < s.t0 + s.dur) || SEG[SEG.length - 1], t = time - sg.t0;
  let g = sg.type === 'open' ? openFrame(t) : sg.type === 'sting' ? stingFrame(t) : sg.type === 'play' ? playFrame(t, sg.gi) : sg.type === 'elim' ? elimFrame(t, sg.gi) : championFrame(t);
  if (t < 0.28 && sg !== SEG[0]) { const k = t / 0.28; g += `<g transform="translate(${f1(-2600 + k * 4800)},0) skewX(-20)"><rect x="0" y="-50" width="320" height="1200" fill="#38bdf8"/><rect x="320" y="-50" width="320" height="1200" fill="#facc15"/><rect x="640" y="-50" width="320" height="1200" fill="#ef4444"/></g>`; }
  if (sg.type !== 'sting' && sg.type !== 'open') g += logo(W - 330, H - 30, 0.75);
  g += earth(time, sg.type);
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}">${g}</svg>`;
}
const FONT_DIR = new URL('./fonts/', import.meta.url).pathname;
const FONT_OPTS = fs.existsSync(FONT_DIR) ? { loadSystemFonts: false, fontFiles: fs.readdirSync(FONT_DIR).filter(f => f.endsWith('.ttf')).map(f => FONT_DIR + f), defaultFontFamily: 'Poppins' } : { loadSystemFonts: true, defaultFontFamily: 'Poppins' };
// ===== aplicar cámara lenta a la línea de tiempo: todo se genera en tiempo base y aquí se remapea =====
{ let acc = 0; for (const s of SEG) { s.b0 = s.t0; s.bd = s.dur; s.t0 = acc; if (s.type === 'play') s.dur += GAMES[s.gi].slow.ex; acc += s.dur; } DUR = acc; N = Math.ceil(DUR * RF);
  const M = tb => { const s = SEG.find(x => tb >= x.b0 && tb < x.b0 + x.bd) || SEG[SEG.length - 1]; let l = tb - s.b0; if (s.type === 'play' && l > PRE) l = PRE + toVid(GAMES[s.gi], l - PRE); return s.t0 + l; };
  for (const c of COMM) c.t = M(c.t); for (const e of AEV) e.t = M(e.t);
  for (const s of SEG) { if (s.type === 'play') { const G = GAMES[s.gi]; for (let u = G.slow.a; u < G.slow.v1; u += 0.62) AEV.push({ t: s.t0 + PRE + u, type: 'heart' }); AEV.push({ t: s.t0 + PRE + G.slow.a, type: 'slowmo' }); }
    if (s.type === 'elim') AEV.push({ t: s.t0 + 0.05, type: 'drumroll' }); }
  AEV.sort((a, b) => a.t - b.t); }
fs.writeFileSync('league4_audio.json', JSON.stringify({ dur: DUR, seg: SEG.map(s => ({ type: s.type, t0: s.t0, dur: s.dur, gi: s.gi, key: s.gi !== undefined ? GAMES[s.gi].key : null })), ev: AEV.filter(e => !['catch', 'whack', 'smash', 'hop', 'cross'].includes(e.type)) }));
console.log('duración', DUR.toFixed(1), 's =', (DUR / 60).toFixed(2), 'min', N);
{ const mood = f => Object.keys(F).find(k => F[k].includes(f)); const segAt = t => { const sg = SEG.find(x => t >= x.t0 && t < x.t0 + x.dur) || SEG[SEG.length - 1]; return sg.type === 'play' || sg.type === 'elim' ? (sg.type === 'elim' ? 'Results: ' : '') + GAMES[sg.gi].name : sg.type === 'champion' ? 'Champion' : sg.type; }; const rows = TALK.map(([t, m, x]) => ({ t, m, x, s: 'Intro (TV studio)' })).concat(COMM.filter(c => c.text).map(c => ({ t: c.t, m: mood(c.face), x: c.text, s: segAt(c.t) }))); fs.writeFileSync('league4_voice.json', JSON.stringify(rows.map(r => [r.t, r.x]))); if (process.env.SCRIPTLOG) fs.writeFileSync('/tmp/script.json', JSON.stringify(rows)); }
if (process.env.COMMLOG) COMM.forEach(c => console.log(c.t.toFixed(1), c.face, c.text));
if (process.env.ONLY_SIM) process.exit(0);
const S0 = +(process.env.START || 0), E0 = +(process.env.END || N), STEP = +(process.env.STEP || 1);
const OUT = process.env.OUT || 'league4_frames';
fs.mkdirSync(OUT, { recursive: true });
// calentamiento: recorre los fotogramas previos sin dibujarlos para que la cámara llegue igual que en un render continuo
for (let f = Math.max(0, S0 - 120); f < S0; f++) frame(f / RF);
for (let f = S0; f < Math.min(E0, N); f += STEP) fs.writeFileSync(`${OUT}/f${String(f).padStart(5, '0')}.png`, new Resvg(frame(f / RF), { font: FONT_OPTS }).render().asPng());
console.log('ok', N);
