// FLAG CLASH · SPEAR vs KNIFE (Short 1080x1920, 60 fps). USA (lanza: daño x2 por golpe) vs MÉXICO (cuchillo: gira más rápido por golpe)
import fs from 'fs';
import { Resvg } from '@resvg/resvg-js';
import { flagCircle, clamp, lerp, easeOut, easeOutBack, f1 } from '../common.mjs';
import { simBattle, weaponSeg, WEAP, BOX, R, FPS } from './sim.mjs';

const W = 1080, H = 1920, SEED = +(process.env.SEED || 137);
const OPT = { kdmg: 9, kspin: 1.6, spd: 820, sdmg: 2 };
const S = simBattle(SEED, OPT), END = S.end;
const NAMES = { us: 'USA', mx: 'MEXICO' }, COL = { us: '#3b82f6', mx: '#22c55e' };
const txt = (x, y, s, size, fill = '#fff', anchor = 'middle', weight = 800, extra = '') => `<text x="${f1(x)}" y="${f1(y)}" text-anchor="${anchor}" font-family="Poppins" font-weight="${weight}" font-size="${size}" fill="${fill}" ${extra}>${s}</text>`;
const stroked = (x, y, s, size, fill, anchor = 'middle', sw = 12) => txt(x, y, s, size, 'none', anchor, 800, `stroke="#000" stroke-width="${sw}" stroke-linejoin="round"`) + txt(x, y, s, size, fill, anchor);
const sc = v => Math.max(0.02, v).toFixed(3);

// ---- línea de tiempo: intro con reglas, combate (con cámara lenta en el KO), ganador ----
const INTRO = 0, SLOWK = 0.25, SA = Math.max(0, END - 1.1), SB = END + 0.25, EX = (SB - SA) * (1 / SLOWK - 1), OUTRO = 6.0;
const FIGHT = END + 0.25 + EX + 0.6, DUR = INTRO + FIGHT + OUTRO, N = Math.ceil(DUR * FPS);
const toSim = u => u < SA ? u : u < SA + (SB - SA) / SLOWK ? SA + (u - SA) * SLOWK : u - EX;
const toVid = s => s < SA ? s : s < SB ? SA + (s - SA) / SLOWK : s + EX;
const frAt = st => { const x = clamp(st * FPS, 0, S.frames.length - 1), i = Math.floor(x), j = Math.min(i + 1, S.frames.length - 1), a = x - i; return S.frames[i].map((p, k) => p.map((v, m) => m === 2 ? v + (S.frames[j][k][m] - v) * a : m < 2 ? v + (S.frames[j][k][m] - v) * a : (a < 0.5 ? v : S.frames[j][k][m]))); };

// ---- audio (eventos en tiempo de vídeo) ----
const AEV = [{ t: 0.02, type: 'go' }];
for (const e of S.ev) if (e.type !== 'bump' || Math.random() < 0) AEV.push({ ...e, t: INTRO + toVid(e.t) });
AEV.push({ t: INTRO + SA, type: 'slowmo' }); for (let u = 0; u < (SB - SA) / SLOWK; u += 0.55) AEV.push({ t: INTRO + SA + u, type: 'heart' });
AEV.push({ t: INTRO + FIGHT, type: 'win' });
fs.writeFileSync('battle_audio.json', JSON.stringify({ dur: DUR, ev: AEV.sort((a, b) => a.t - b.t) }));
const hits = S.ev.filter(e => e.type === 'hit'), ko = S.ev.find(e => e.type === 'ko'), LAST = S.frames[S.frames.length - 1];
console.log(`seed ${SEED} · KO ${END.toFixed(1)}s · winner ${ko.winner} · HP final US ${LAST[0][3]} MX ${LAST[1][3]} · hits US ${hits.filter(h => h.by === 'us').length} MX ${hits.filter(h => h.by === 'mx').length} · ${DUR.toFixed(1)}s ${N}`);
if (process.env.ONLY_SIM) process.exit(0);

// ---- dibujo ----
function bg(t) { return `<defs><radialGradient id="bg" cx="50%" cy="45%" r="75%"><stop offset="0" stop-color="#1e1b4b"/><stop offset="1" stop-color="#05040f"/></radialGradient></defs><rect width="${W}" height="${H}" fill="url(#bg)"/>` + Array.from({ length: 14 }, (_, i) => { const a = i / 14 * Math.PI * 2 + t * 0.06; return `<path d="M540,1010 L${f1(540 + Math.cos(a) * 1600)},${f1(1010 + Math.sin(a) * 1600)} L${f1(540 + Math.cos(a + 0.12) * 1600)},${f1(1010 + Math.sin(a + 0.12) * 1600)}Z" fill="#fff" opacity="0.025"/>`; }).join(''); }
function weapon(p, wk) {
  const [x1, y1, x2, y2] = weaponSeg({ x: p[0], y: p[1], ang: p[2] }, WEAP[wk]), ang = p[2] * 180 / Math.PI, L = R + WEAP[wk].len;
  if (wk === 'spear') return `<g transform="translate(${f1(p[0])},${f1(p[1])}) rotate(${f1(ang % 360)})"><rect x="${R - 10}" y="-7" width="${L - R - 30}" height="14" rx="6" fill="#92400e" stroke="#111" stroke-width="4"/><rect x="${R + 40}" y="-9" width="10" height="18" fill="#facc15" stroke="#111" stroke-width="3"/><path d="M${L - 44},-20 L${L + 6},0 L${L - 44},20 L${L - 34},0Z" fill="#e5e7eb" stroke="#111" stroke-width="4" stroke-linejoin="round"/></g>`;
  return `<g transform="translate(${f1(p[0])},${f1(p[1])}) rotate(${f1(ang % 360)})"><rect x="${R - 10}" y="-9" width="30" height="18" rx="5" fill="#1f2937" stroke="#111" stroke-width="4"/><rect x="${R + 16}" y="-15" width="8" height="30" rx="3" fill="#9ca3af" stroke="#111" stroke-width="3"/><path d="M${R + 24},-12 L${L - 6},-3 L${L + 6},0 L${L - 6},6 L${R + 24},12Z" fill="#f1f5f9" stroke="#111" stroke-width="4" stroke-linejoin="round"/><path d="M${R + 30},-4 L${L - 12},-1" stroke="#94a3b8" stroke-width="3"/></g>`;
}
function card(x, code, wk, p, t, flash) {
  const hp = p[3], k = hp / 100, col = hp > 50 ? '#22c55e' : hp > 20 ? '#f59e0b' : '#ef4444', shake = flash > 0 ? Math.sin(t * 90) * 8 * flash : 0;
  let g = `<g transform="translate(${f1(x + shake)},0)"><rect x="0" y="150" width="490" height="300" rx="28" fill="#0b1026" stroke="${COL[code]}" stroke-width="6"/>`;
  g += `<g transform="translate(78,232)">${flagCircle(code, 52, '#fff', 4)}</g>${txt(150, 222, NAMES[code], 46, '#fff', 'start')}${txt(150, 266, wk === 'spear' ? 'SPEAR' : 'KNIFE', 32, wk === 'spear' ? '#facc15' : '#cbd5e1', 'start')}`;
  g += `<rect x="28" y="306" width="434" height="44" rx="22" fill="#1f2937"/><rect x="28" y="306" width="${f1(Math.max(0, 434 * k))}" height="44" rx="22" fill="${col}"/>${flash > 0 ? `<rect x="28" y="306" width="434" height="44" rx="22" fill="#fff" opacity="${f1(flash * 0.6)}"/>` : ''}${txt(245, 341, `${Math.ceil(hp)} HP`, 32, '#fff', 'middle', 800, 'stroke="#000" stroke-width="5" paint-order="stroke"')}`;
  g += wk === 'spear' ? txt(245, 410, `DAMAGE: ${p[4]}  (x2 per hit)`, 30, '#fde68a') : txt(245, 410, `SPIN: ${p[5].toFixed(1)}  (+ per hit)`, 30, '#bbf7d0');
  return g + '</g>';
}
function fightFrame(u, tg) {
  const st = Math.max(0, toSim(u)), fr = frAt(st), slow = u > SA && u < SA + (SB - SA) / SLOWK;
  let shake = 0; for (const e of S.ev) if (e.type === 'hit') { const d = st - e.t; if (d >= 0 && d < 0.25) shake = Math.max(shake, (1 - d / 0.25) * Math.min(28, 6 + e.dmg * 0.6)); }
  const sx = Math.sin(tg * 97) * shake, sy = Math.cos(tg * 83) * shake;
  let g = `<g transform="translate(${f1(sx)},${f1(sy)})">`;
  g += `<rect x="${BOX.x - 14}" y="${BOX.y - 14}" width="${BOX.s + 28}" height="${BOX.s + 28}" rx="26" fill="#0b1026" stroke="#facc15" stroke-width="10"/><rect x="${BOX.x}" y="${BOX.y}" width="${BOX.s}" height="${BOX.s}" rx="14" fill="#111827"/>`;
  for (let i = 1; i < 6; i++) g += `<line x1="${BOX.x + i * BOX.s / 6}" y1="${BOX.y}" x2="${BOX.x + i * BOX.s / 6}" y2="${BOX.y + BOX.s}" stroke="#1f2a44" stroke-width="3"/><line x1="${BOX.x}" y1="${BOX.y + i * BOX.s / 6}" x2="${BOX.x + BOX.s}" y2="${BOX.y + i * BOX.s / 6}" stroke="#1f2a44" stroke-width="3"/>`;
  // estelas
  for (const k of [0, 1]) for (let q = 1; q <= 5; q++) { const pp = frAt(Math.max(0, st - q * 0.03)); g += `<circle cx="${f1(pp[k][0])}" cy="${f1(pp[k][1])}" r="${R}" fill="${COL[k ? 'mx' : 'us']}" opacity="${f1(0.06 * (6 - q))}"/>`; }
  const dead = st >= END;
  [[0, 'us', 'spear'], [1, 'mx', 'knife']].forEach(([k, code, wk]) => { const p = fr[k]; if (dead && code !== ko.winner && st > END + 0.05) return;
    let hitFl = 0; for (const e of S.ev) if (e.type === 'hit' && e.by !== code) { const d = st - e.t; if (d >= 0 && d < 0.3) hitFl = 1 - d / 0.3; }
    g += `<circle cx="${f1(p[0] + 6)}" cy="${f1(p[1] + 10)}" r="${R}" fill="#000" opacity="0.35"/>` + weapon(p, wk) + `<g transform="translate(${f1(p[0])},${f1(p[1])}) rotate(${f1((p[2] * 57.3) % 360)})">${flagCircle(code, R, '#fff', 5)}</g>`;
    if (hitFl > 0) g += `<circle cx="${f1(p[0])}" cy="${f1(p[1])}" r="${R}" fill="#ef4444" opacity="${f1(hitFl * 0.6)}"/>`; });
  // chispas de bloqueo, números de daño
  for (const e of S.ev) { const d = st - e.t;
    if (e.type === 'parry' && d >= 0 && d < 0.35) { const o = 1 - d / 0.35; for (let i = 0; i < 8; i++) { const a = i / 8 * 6.28 + e.t; g += `<line x1="${f1(e.x + Math.cos(a) * d * 160)}" y1="${f1(e.y + Math.sin(a) * d * 160)}" x2="${f1(e.x + Math.cos(a) * (d * 160 + 26))}" y2="${f1(e.y + Math.sin(a) * (d * 160 + 26))}" stroke="#fde047" stroke-width="6" stroke-linecap="round" opacity="${f1(o)}"/>`; } }
    if (e.type === 'hit' && d >= 0 && d < 0.9) { const o = Math.min(1, (0.9 - d) / 0.3), k = easeOutBack(clamp(d / 0.18)), big = e.dmg >= 16; g += `<g transform="translate(${f1(e.x)},${f1(e.y - 80 - d * 90)}) scale(${sc(k * (big ? 1.4 : 1))})" opacity="${f1(o)}">${stroked(0, 0, `-${e.dmg}`, big ? 96 : 70, e.by === 'us' ? '#fde047' : '#f87171', 'middle', 12)}</g>`; }
    if (e.type === 'ko' && d >= 0) { const o = clamp(1 - d / 1.2); for (let i = 0; i < 18; i++) { const a = i / 18 * 6.28; g += `<circle cx="${f1(e.x + Math.cos(a) * d * 420)}" cy="${f1(e.y + Math.sin(a) * d * 420)}" r="${f1(16 * o + 2)}" fill="${i % 2 ? '#22c55e' : '#fff'}" opacity="${f1(o)}"/>`; } g += `<circle cx="${f1(e.x)}" cy="${f1(e.y)}" r="${f1(R + d * 500)}" fill="none" stroke="#fff" stroke-width="${f1(20 * o)}" opacity="${f1(o)}"/>`; } }
  g += '</g>';
  // tarjetas
  const fl = code => { let m = 0; for (const e of S.ev) if (e.type === 'hit' && e.by !== code) { const d = st - e.t; if (d >= 0 && d < 0.3) m = 1 - d / 0.3; } return m; };
  g += card(40, 'us', 'spear', fr[0], tg, fl('us')) + card(550, 'mx', 'knife', fr[1], tg, fl('mx')) + `<g transform="translate(540,300)"><circle r="46" fill="#facc15" stroke="#111" stroke-width="5"/>${txt(0, 14, 'VS', 40, '#111')}</g>`;
  // abajo: tensión
  const nextSpear = fr[0][4];
  if (u < 3.8) { const o = Math.min(clamp(u / 0.15), clamp((3.8 - u) / 0.3)); g += `<g opacity="${f1(Math.max(0.01, o))}"><rect x="40" y="1490" width="1000" height="300" rx="30" fill="#0b1026" stroke="#facc15" stroke-width="6"/>${txt(540, 1570, 'SPEAR: damage x2 every hit', 52, '#93c5fd')}${txt(540, 1650, 'KNIFE: spins faster every hit', 52, '#86efac')}${stroked(540, 1745, 'WHO WINS?', 70, '#facc15', 'middle', 10)}</g>`; return g; }
  g += `<rect x="60" y="1520" width="960" height="150" rx="30" fill="#000" opacity="0.45"/>${txt(540, 1585, 'NEXT SPEAR HIT', 40, '#fde68a')}${stroked(540, 1655, `${nextSpear} DAMAGE`, 70, nextSpear >= 32 ? '#ef4444' : '#facc15', 'middle', 10)}`;
  const mxHits = S.ev.filter(e => e.type === 'hit' && e.by === 'mx' && e.t <= st).length, usHits = S.ev.filter(e => e.type === 'hit' && e.by === 'us' && e.t <= st).length;
  g += txt(270, 1750, `USA hits: ${usHits}`, 36, '#93c5fd') + txt(810, 1750, `MEXICO hits: ${mxHits}`, 36, '#86efac');
  if (slow) { const o = Math.min(clamp((u - SA) / 0.3), clamp((SA + (SB - SA) / SLOWK - u) / 0.3)); g += `<defs><radialGradient id="vig" r="75%"><stop offset="0.55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#7f1d1d" stop-opacity="0.8"/></radialGradient></defs><rect width="${W}" height="${H}" fill="url(#vig)" opacity="${f1(Math.max(0.01, o))}"/>`; }
  if (fr[0][3] <= 20 && !dead) g += `<rect x="0" y="0" width="${W}" height="${H}" fill="none" stroke="#ef4444" stroke-width="${f1(16 + 10 * Math.abs(Math.sin(tg * 6)))}" opacity="0.55"/>${stroked(540, 1470 + 0, '', 10, '#fff')}`;
  return g;
}
function introFrame(t) {
  let g = '';
  const k = easeOutBack(clamp(t / 0.45)), k2 = easeOutBack(clamp((t - 0.2) / 0.45));
  g += `<g transform="translate(${f1(lerp(-400, 290, k))},560)">${flagCircle('us', 170, '#fff', 8)}</g><g transform="translate(${f1(lerp(1480, 790, k2))},560)">${flagCircle('mx', 170, '#fff', 8)}</g>`;
  g += `<g transform="translate(540,560) scale(${sc(easeOutBack(clamp((t - 0.45) / 0.35)))})">${stroked(0, 40, 'VS', 150, '#facc15', 'middle', 16)}</g>`;
  g += stroked(290, 820, 'USA', 76, '#fff') + stroked(790, 820, 'MEXICO', 76, '#fff');
  g += `<g transform="translate(540,210) scale(${sc(easeOutBack(clamp((t - 0.1) / 0.4)))})">${stroked(0, 0, 'SPEAR vs KNIFE', 96, '#fff', 'middle', 14)}</g>`;
  const r1 = clamp((t - 1.1) / 0.3), r2 = clamp((t - 1.9) / 0.3);
  g += `<g opacity="${f1(Math.max(0.01, r1))}"><rect x="60" y="960" width="960" height="190" rx="30" fill="#0b1026" stroke="#3b82f6" stroke-width="6"/>${txt(540, 1035, 'USA · SPEAR', 54, '#93c5fd')}${txt(540, 1105, 'Damage DOUBLES every hit', 46, '#fde68a')}</g>`;
  g += `<g opacity="${f1(Math.max(0.01, r2))}"><rect x="60" y="1190" width="960" height="190" rx="30" fill="#0b1026" stroke="#22c55e" stroke-width="6"/>${txt(540, 1265, 'MEXICO · KNIFE', 54, '#86efac')}${txt(540, 1335, 'Spins FASTER every hit', 46, '#bbf7d0')}</g>`;
  if (t > 2.7) { const kk = easeOutBack(clamp((t - 2.7) / 0.35)); g += `<g transform="translate(540,1560) scale(${sc(kk)})">${stroked(0, 0, 'WHO WINS?', 120, '#facc15', 'middle', 14)}</g>`; }
  return g;
}
function outroFrame(t) {
  const st = END + 0.3, fr = frAt(st), k = easeOutBack(clamp(t / 0.5));
  let g = `<rect width="${W}" height="${H}" fill="#000" opacity="${f1(0.55 * clamp(t / 0.4))}"/>`;
  g += `<g transform="translate(540,760) scale(${sc(k)})">${flagCircle(ko.winner, 230, '#facc15', 12)}<path d="M-130,-250 L-80,-330 L-30,-270 L0,-350 L30,-270 L80,-330 L130,-250Z" fill="#facc15" stroke="#111" stroke-width="8" stroke-linejoin="round"/></g>`;
  g += `<g transform="translate(540,1130) scale(${sc(easeOutBack(clamp((t - 0.25) / 0.4)))})">${stroked(0, 0, `${NAMES[ko.winner]} WINS!`, 130, '#facc15', 'middle', 16)}</g>`;
  if (t > 0.9) g += `<g opacity="${f1(clamp((t - 0.9) / 0.3))}">${stroked(540, 1250, `with only ${fr[0][3]} HP left!`, 70, '#f87171', 'middle', 10)}</g>`;
  if (t > 2.2) g += `<g opacity="${f1(clamp((t - 2.2) / 0.3))}"><rect x="90" y="1390" width="900" height="200" rx="30" fill="#0b1026" stroke="#facc15" stroke-width="6"/>${txt(540, 1470, 'Who should fight next?', 56, '#fff')}${txt(540, 1545, 'COMMENT BELOW!', 56, '#facc15')}</g>`;
  for (let i = 0; i < 40; i++) { const x = (i * 263) % W, y = ((t * (240 + (i % 5) * 60) + i * 97) % (H + 100)) - 50; g += `<rect x="${x}" y="${f1(y)}" width="16" height="26" fill="${['#facc15', '#3b82f6', '#ef4444', '#22c55e', '#fff'][i % 5]}" transform="rotate(${f1((t * 200 + i * 40) % 360)},${x + 8},${f1(y + 13)})"/>`; }
  return g;
}
function frame(time) {
  let g = bg(time);
  if (time < INTRO) g += introFrame(time);
  else if (time < INTRO + FIGHT) g += fightFrame(time - INTRO, time);
  else g += fightFrame(FIGHT - 0.01, time) + outroFrame(time - INTRO - FIGHT);
  if (time < 0.75) { const d = time; g += `<g transform="translate(540,1010) scale(${sc(1.6 - d)})" opacity="${f1(Math.max(0.01, 1 - d / 0.75))}">${stroked(0, 50, 'FIGHT!', 190, '#ef4444', 'middle', 18)}</g>`; }
  g += `<g transform="translate(40,1860)"><rect x="0" y="-44" width="270" height="60" rx="14" fill="#111827" stroke="#facc15" stroke-width="4"/>${txt(22, 0, 'FLAG', 36, '#fff', 'start')}${txt(126, 0, 'CLASH', 36, '#facc15', 'start')}</g>`;
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}">${g}</svg>`;
}
const FONT_DIR = new URL('../fonts/', import.meta.url).pathname;
const FONT_OPTS = { loadSystemFonts: false, fontFiles: fs.readdirSync(FONT_DIR).filter(f => f.endsWith('.ttf')).map(f => FONT_DIR + f), defaultFontFamily: 'Poppins' };
const S0 = +(process.env.START || 0), E0 = +(process.env.END || N), STEP = +(process.env.STEP || 1), OUT = process.env.OUT || 'battle_frames';
fs.mkdirSync(OUT, { recursive: true });
for (let f = S0; f < Math.min(E0, N); f += STEP) fs.writeFileSync(`${OUT}/f${String(f).padStart(5, '0')}.png`, new Resvg(frame(f / FPS), { font: FONT_OPTS }).render().asPng());
console.log('ok', N);
