// FLAG CLASH LIVE — juego infinito para directos verticales (1080x1920) con el chat de YouTube.
// El chat escribe:  !join <país> <apodo>   → entra una bola con su bandera y su apodo.
// Cada partida: rondas de minijuegos al azar hasta que queda 1. El ganador suma al ranking. Y vuelta a empezar.
import { FLAGS, flagCircle } from './flags.js';

const W = 1080, H = 1920, AX = 40, AY = 330, AW = 1000, AH = 1000;
const Q = new URLSearchParams(location.search);
const CFG = { key: Q.get('key'), video: Q.get('video'), demo: Q.has('demo'), poll: Math.max(5, +(Q.get('poll') || 8)) * 1000, bots: +(Q.get('bots') || 16), lobby: +(Q.get('lobby') || 25) };
const cv = document.getElementById('c'), ctx = cv.getContext('2d');
const rnd = Math.random, clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), lerp = (a, b, k) => a + (b - a) * k;
const easeOutBack = x => { const c = 1.7; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2; };

// ---------- países: código + nombres (inglés, español y abreviaturas) ----------
const NAMES = {
  us: ['USA', 'united states', 'usa', 'us', 'america', 'estados unidos', 'eeuu', 'ee uu'], mx: ['Mexico', 'mexico', 'méxico', 'mx'], es: ['Spain', 'spain', 'españa', 'espana', 'es'], ar: ['Argentina', 'argentina', 'arg'],
  co: ['Colombia', 'colombia', 'col'], cl: ['Chile', 'chile'], pe: ['Peru', 'peru', 'perú'], ve: ['Venezuela', 'venezuela', 'vzla'], ec: ['Ecuador', 'ecuador'], uy: ['Uruguay', 'uruguay'], bo: ['Bolivia', 'bolivia'], py: ['Paraguay', 'paraguay'],
  cr: ['Costa Rica', 'costa rica'], hn: ['Honduras', 'honduras'], sv: ['El Salvador', 'el salvador', 'salvador'], pa: ['Panama', 'panama', 'panamá'], gt: ['Guatemala', 'guatemala'], cu: ['Cuba', 'cuba'], do: ['Dominican Rep.', 'dominican republic', 'republica dominicana', 'república dominicana', 'rd', 'dominicana'],
  jm: ['Jamaica', 'jamaica'], br: ['Brazil', 'brazil', 'brasil'], pt: ['Portugal', 'portugal'], ca: ['Canada', 'canada', 'canadá'], gb: ['UK', 'uk', 'united kingdom', 'england', 'britain', 'reino unido', 'inglaterra'], ie: ['Ireland', 'ireland', 'irlanda'],
  au: ['Australia', 'australia'], nz: ['New Zealand', 'new zealand', 'nueva zelanda'], in: ['India', 'india'], pk: ['Pakistan', 'pakistan', 'pakistán'], ph: ['Philippines', 'philippines', 'filipinas'], ng: ['Nigeria', 'nigeria'], za: ['South Africa', 'south africa', 'sudafrica', 'sudáfrica'],
  ke: ['Kenya', 'kenya', 'kenia'], gh: ['Ghana', 'ghana'], de: ['Germany', 'germany', 'alemania'], fr: ['France', 'france', 'francia'], it: ['Italy', 'italy', 'italia'], nl: ['Netherlands', 'netherlands', 'holland', 'paises bajos', 'holanda'], be: ['Belgium', 'belgium', 'belgica', 'bélgica'],
  ch: ['Switzerland', 'switzerland', 'suiza'], se: ['Sweden', 'sweden', 'suecia'], no: ['Norway', 'norway', 'noruega'], dk: ['Denmark', 'denmark', 'dinamarca'], pl: ['Poland', 'poland', 'polonia'], gr: ['Greece', 'greece', 'grecia'], tr: ['Turkey', 'turkey', 'turkiye', 'turquia', 'turquía'],
  ma: ['Morocco', 'morocco', 'marruecos'], ua: ['Ukraine', 'ukraine', 'ucrania'], ru: ['Russia', 'russia', 'rusia'], cn: ['China', 'china'], jp: ['Japan', 'japan', 'japon', 'japón'], kr: ['South Korea', 'south korea', 'korea', 'corea', 'corea del sur'], sa: ['Saudi Arabia', 'saudi arabia', 'saudi', 'arabia saudi', 'arabia saudita'],
};
const ALIAS = []; for (const [c, a] of Object.entries(NAMES)) if (FLAGS[c]) for (const n of a) ALIAS.push([n.toLowerCase(), c]);
ALIAS.sort((a, b) => b[0].length - a[0].length);
const norm = s => s.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '');
const BAD = ['fuck', 'shit', 'nigg', 'puta', 'mierda', 'cabron', 'hitler', 'nazi', 'bitch', 'cunt', 'polla', 'coño', 'pendejo', 'maric', 'fag', 'retard'];
function parseJoin(text, author) {
  const m = text.trim().replace(/^[¡!！]\s*/,'!').match(/^!\s*(?:join|unirme|unir|jugar|play)\s+(.+)$/i); if (!m) return null;
  const rest = norm(m[1]);
  for (const [n, c] of ALIAS) { const nn = norm(n); if (rest === nn || rest.startsWith(nn + ' ')) {
      let nick = m[1].trim().slice(nn.length).trim().replace(/[^\p{L}\p{N} _.-]/gu, '').slice(0, 14).trim();
      if (!nick || BAD.some(b => norm(nick).includes(b))) nick = author.replace(/^@/, '').slice(0, 14);
      if (BAD.some(b => norm(nick).includes(b))) nick = NAMES[c][0];
      return { code: c, nick }; } }
  return null;
}

// ---------- imágenes: banderas y caras de la Tierra ----------
const FIMG = {}; const flagImg = c => { if (!FIMG[c]) { const i = new Image(); i.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" width="140" height="140" viewBox="-70 -70 140 140">${flagCircle(c, 64, '#fff', 6)}</svg>`); FIMG[c] = i; } return FIMG[c]; };
for (const c of Object.keys(NAMES)) if (FLAGS[c]) flagImg(c);
const EIMG = []; for (let n = 1; n <= 40; n++) { const i = new Image(); i.src = `earth/e${String(n).padStart(2, '0')}.png`; EIMG[n] = i; }
const MOOD = { shock: [1, 21], laugh: [2, 22], hype: [3, 23], angry: [4, 24], cry: [5, 25], nervous: [6, 26], smug: [7, 27], think: [8, 28], scream: [9, 29], sad: [10, 30], love: [11, 31], gasp: [12, 32], evil: [13, 33], proud: [16, 36], scared: [17, 37], wink: [19, 39], dizzy: [20, 40] };

// ---------- audio: música CC0 + efectos sintetizados ----------
const AC = new (window.AudioContext || window.webkitAudioContext)();
const MUS = ['battleground.ogg', 'massive_hunt.ogg', 'battle_wolfgang.ogg', 'legend_will_rise.ogg'].map(f => { const a = new Audio('music/' + f); a.volume = +(Q.get('music') || 0.3); return a; });
let musI = 0; function nextMusic() { MUS.forEach(a => a.pause()); const a = MUS[musI++ % MUS.length]; a.currentTime = 0; a.play().catch(() => {}); a.onended = nextMusic; }
function beep(f = 600, d = 0.08, type = 'sine', v = 0.15, slide = 0) { if (AC.state !== 'running') return; const o = AC.createOscillator(), g = AC.createGain(); o.type = type; o.frequency.value = f; if (slide) o.frequency.exponentialRampToValueAtTime(Math.max(30, f * slide), AC.currentTime + d); g.gain.setValueAtTime(v, AC.currentTime); g.gain.exponentialRampToValueAtTime(0.001, AC.currentTime + d); o.connect(g).connect(AC.destination); o.start(); o.stop(AC.currentTime + d); }
function noise(d = 0.3, v = 0.3, f = 800) { if (AC.state !== 'running') return; const b = AC.createBuffer(1, AC.sampleRate * d, AC.sampleRate), x = b.getChannelData(0); for (let i = 0; i < x.length; i++) x[i] = (Math.random() * 2 - 1) * (1 - i / x.length) ** 2; const s = AC.createBufferSource(), fl = AC.createBiquadFilter(), g = AC.createGain(); fl.type = 'lowpass'; fl.frequency.value = f; g.gain.value = v; s.buffer = b; s.connect(fl).connect(g).connect(AC.destination); s.start(); }
const SFX = { join: () => { beep(880, 0.08, 'triangle', 0.12); setTimeout(() => beep(1320, 0.1, 'triangle', 0.1), 70); }, elim: () => { noise(0.35, 0.35, 600); beep(300, 0.3, 'sawtooth', 0.08, 0.3); }, boom: () => { noise(0.8, 0.6, 400); beep(70, 0.6, 'sine', 0.4, 0.5); }, tick: () => beep(1000, 0.04, 'square', 0.05), win: () => [523, 659, 784, 1047].forEach((f, i) => setTimeout(() => beep(f, 0.35, 'triangle', 0.15), i * 110)), go: () => { beep(440, 0.15, 'square', 0.1); setTimeout(() => beep(880, 0.25, 'square', 0.12), 150); }, warn: () => beep(1200, 0.05, 'square', 0.04) };

// ---------- jugadores ----------
const PLAYERS = new Map();   // clave nick|code → {nick, code, human, last}
const BOARD = (() => { try { return JSON.parse(localStorage.getItem('fc_board') || '{}'); } catch (e) { return {}; } })();
const saveBoard = () => { try { localStorage.setItem('fc_board', JSON.stringify(BOARD)); } catch (e) {} };
const FEED = []; const feed = (txt, col = '#fff') => { FEED.unshift({ txt, col, t: now() }); FEED.length = Math.min(FEED.length, 6); };
function addPlayer(code, nick, human = true) {
  const k = nick.toLowerCase() + '|' + code; const p = PLAYERS.get(k) || { nick, code, human }; p.last = now(); p.human = human; PLAYERS.set(k, p);
  if (human) { feed(`${nick} joined for ${NAMES[code][0]}!`, '#86efac'); SFX.join(); if (S.phase === 'lobby') say('hype', `Welcome ${nick}! Good luck, ${NAMES[code][0]}!`); }
  if (S.phase !== 'lobby' && human && !S.queue.includes(k)) S.queue.push(k);
}
const BOTNICK = ['Bot'];

// ---------- comentarista ----------
const TALK = { mood: 'proud', text: '', t: 0, dur: 0 };
function say(mood, text, dur = 2.8) { TALK.mood = mood; TALK.text = text; TALK.t = now(); TALK.dur = dur; TALK.face = MOOD[mood][rnd() < 0.5 ? 0 : 1]; }

// ---------- estado general ----------
let T0 = performance.now(); const now = () => (performance.now() - T0) / 1000;
const S = { phase: 'lobby', t0: 0, queue: [], balls: [], round: 0, game: null, last: null, winner: null, match: 0 };
const GAMES = ['spikes', 'lava', 'bomb', 'plinko'];
const GINFO = { spikes: ['SPIKE RAIN', 'Dodge the falling spikes!', '#ef4444'], lava: ['LAVA RING', 'Stay inside the shrinking ring!', '#f97316'], bomb: ['HOT BOMB', "Don't hold the bomb!", '#facc15'], plinko: ['PLINKO DROP', 'Reach the bottom first!', '#22c55e'] };

function startLobby() { S.phase = 'lobby'; S.t0 = now(); S.queue = []; S.balls = []; S.round = 0; S.winner = null; say('hype', 'Type !join, your country and your name to play!', 4); nextMusic(); }
function startMatch() {
  // humanos activos en los últimos 20 min primero, luego bots hasta el mínimo
  let hum = [...PLAYERS.entries()].filter(([, p]) => p.human && now() - p.last < 1200).sort((a, b) => b[1].last - a[1].last).slice(0, 40);
  const ids = hum.map(([k]) => k), codes = Object.keys(NAMES).filter(c => FLAGS[c]);
  while (ids.length < Math.max(CFG.bots, 6)) { const c = codes[Math.floor(rnd() * codes.length)], k = 'cpu|' + c + '|' + ids.length; PLAYERS.set(k, { nick: NAMES[c][0], code: c, human: false, last: now() }); ids.push(k); }
  S.match++; S.alive = ids; S.round = 0; feed(`Match #${S.match}: ${ids.length} players!`, '#facc15'); nextRound();
}
function nextRound() {
  S.round++; let g; do g = GAMES[Math.floor(rnd() * GAMES.length)]; while (g === S.last && GAMES.length > 1); S.last = g; S.game = g;
  const n = S.alive.length; S.target = n <= 3 ? n - 1 : Math.max(1, Math.floor(n * 0.6)); S.phase = 'intro'; S.t0 = now();
  setupGame(g); say(g === 'bomb' ? 'evil' : g === 'lava' ? 'nervous' : g === 'spikes' ? 'scared' : 'hype', `Round ${S.round}: ${GINFO[g][0]}! ${GINFO[g][1]}`, 3); SFX.go();
}
function endRound() {
  S.phase = 'outro'; S.t0 = now(); S.alive = S.balls.filter(b => b.alive).map(b => b.id);
  if (S.alive.length <= 1) { S.winner = S.alive[0] ?? S.balls[0].id; const p = PLAYERS.get(S.winner), key = p.nick + '|' + p.code; if (p.human) { BOARD[key] = (BOARD[key] || 0) + 1; saveBoard(); }
    S.phase = 'winner'; S.t0 = now(); SFX.win(); say('love', `${p.nick} (${NAMES[p.code][0]}) WINS THE MATCH!`, 5); feed(`🏆 ${p.nick} won match #${S.match}`, '#facc15'); }
  else say('think', `${S.alive.length} left! Who survives the next one?`, 2.5);
}

// ---------- física común ----------
const R = n => n > 30 ? 20 : n > 18 ? 24 : 28;
function mkBalls(place) { const n = S.alive.length, r = R(n); S.balls = S.alive.map((id, i) => ({ id, i, r, alive: true, safe: false, vx: 0, vy: 0, ...place(i, n, r) })); }
function pairs(bs, e = 0.85) { for (let i = 0; i < bs.length; i++) for (let j = i + 1; j < bs.length; j++) { const a = bs[i], b = bs[j]; const dx = b.x - a.x, dy = b.y - a.y, d = Math.hypot(dx, dy), m = a.r + b.r; if (d < m && d > 0) { const nx = dx / d, ny = dy / d, rv = (b.vx - a.vx) * nx + (b.vy - a.vy) * ny; if (rv < 0) { const k = (1 + e) / 2 * rv; a.vx += k * nx; a.vy += k * ny; b.vx -= k * nx; b.vy -= k * ny; } const o = (m - d) / 2; a.x -= nx * o; a.y -= ny * o; b.x += nx * o; b.y += ny * o; } } }
const FX = []; // partículas
function burst(x, y, col, n = 18, sp = 380) { for (let i = 0; i < n; i++) { const a = rnd() * 6.28, s = sp * (0.4 + rnd()); FX.push({ x, y, vx: Math.cos(a) * s, vy: Math.sin(a) * s, t: 0, life: 0.6 + rnd() * 0.4, col }); } }
function kill(b, why) { if (!b.alive) return; b.alive = false; b.dead = now(); burst(b.x, b.y, '#ef4444'); SFX.elim(); const p = PLAYERS.get(b.id); feed(`${p.nick} is OUT (${why})`, '#fca5a5'); if (p.human && rnd() < 0.6) say(rnd() < 0.5 ? 'shock' : 'laugh', [`Bye bye ${p.nick}!`, `NOOO, ${p.nick}!`, `${p.nick} is out! Type !join to play again!`][Math.floor(rnd() * 3)], 2.2); }
const aliveB = () => S.balls.filter(b => b.alive && !b.safe);
function needMore() { return S.balls.filter(b => b.alive).length > S.target; }

// ---------- minijuegos ----------
const G = {};
function setupGame(g) { G[g].setup(); }
G.spikes = {
  setup() { const FY = AY + AH - 40; mkBalls((i, n, r) => ({ x: AX + 40 + (i + 0.5) * (AW - 80) / n, y: FY - r - 40 * rnd(), tx: AX + 60 + rnd() * (AW - 120), react: 0.1 + rnd() * 0.3 })); G.spikes.sp = []; G.spikes.next = 1.5; G.spikes.FY = FY; },
  step(t, dt) { const P = G.spikes, FY = P.FY, top = AY + 20;
    if (t > P.next && needMore()) { const al = aliveB(), aim = al[Math.floor(rnd() * al.length)], x = rnd() < 0.4 && aim ? clamp(aim.x + (rnd() - 0.5) * 140, AX + 20, AX + AW - 20) : AX + 20 + rnd() * (AW - 40); const warn = Math.max(0.8, 1.5 - t * 0.012); P.sp.push({ x, t0: t, tf: t + warn, y: top, vy: 0, land: null }); SFX.warn(); P.next = t + Math.max(0.4, 1.4 - t * 0.02) * (0.7 + rnd() * 0.6); }
    for (const s of P.sp) if (t > s.tf && s.land === null) { s.vy += 3200 * dt; s.y += s.vy * dt; if (s.y > FY - 40) { s.y = FY - 40; s.land = t; burst(s.x, FY, '#a3e635', 6, 160); } }
    for (const b of aliveB()) { const thr = P.sp.find(s => s.land === null && t > s.t0 + b.react && Math.abs(s.x - b.x) < 115); if (thr) { const dir = b.x >= thr.x ? 1 : -1; b.tx = clamp(b.x + dir * 190, AX + b.r, AX + AW - b.r); if (Math.abs(b.vx) < 120 && Math.abs(b.vy) < 60 && t > thr.t0 + b.react + 0.2 && b.jumped !== thr) { b.vy = -640 - rnd() * 120; b.vx += dir * 260; b.jumped = thr; } } else if (Math.abs(b.tx - b.x) < 20 && rnd() < 0.02) b.tx = AX + 60 + rnd() * (AW - 120);
      const onG = b.y >= FY - b.r - 1 || Math.abs(b.vy) < 60; if (onG) b.vx += clamp((b.tx - b.x) * 6 - b.vx * 2.2, -1400, 1400) * dt;
      b.vy += 1500 * dt; b.x += b.vx * dt; b.y += b.vy * dt; if (b.y > FY - b.r) { b.y = FY - b.r; b.vy = b.vy > 200 ? -b.vy * 0.45 : 0; }
      if (b.x < AX + b.r) { b.x = AX + b.r; b.vx = Math.abs(b.vx) * 0.6; } if (b.x > AX + AW - b.r) { b.x = AX + AW - b.r; b.vx = -Math.abs(b.vx) * 0.6; }
      if (needMore()) for (const s of P.sp) if (t > s.tf && (s.land === null || t < s.land + 0.05) && Math.abs(b.x - s.x) < b.r + 6 && b.y > s.y - 45 - b.r && b.y < s.y + 45 + b.r) { kill(b, 'spiked'); break; } }
    pairs(aliveB(), 0.5); P.sp = P.sp.filter(s => s.land === null || t < s.land + 0.6);
    return !needMore(); },
  draw(t) { const P = G.spikes, FY = P.FY; ctx.fillStyle = '#22c55e'; ctx.fillRect(AX, FY, AW, 14); ctx.fillStyle = '#052e16'; ctx.fillRect(AX, FY + 14, AW, AY + AH - FY - 14);
    for (const s of P.sp) { if (t < s.tf) { const k = (t - s.t0) / (s.tf - s.t0); ctx.fillStyle = `rgba(239,68,68,${0.08 + 0.15 * k})`; ctx.fillRect(s.x - 24, AY, 48, FY - AY); ctx.fillStyle = Math.floor(t * 12) % 2 ? '#fde047' : '#ef4444'; tri(s.x, AY + 10, 22, 34); continue; }
      ctx.globalAlpha = s.land ? clamp(1 - (t - s.land) / 0.6) : 1; ctx.fillStyle = '#cbd5e1'; ctx.strokeStyle = '#111'; ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(s.x - 18, s.y - 48); ctx.lineTo(s.x + 18, s.y - 48); ctx.lineTo(s.x, s.y + 46); ctx.closePath(); ctx.fill(); ctx.stroke(); ctx.globalAlpha = 1; } } };
G.lava = {
  setup() { const cx = AX + AW / 2, cy = AY + AH / 2; mkBalls((i, n, r) => { const a = i / n * 6.28, d = 120 + rnd() * 250; const s = 300 + rnd() * 80, b = rnd() * 6.28; return { x: cx + Math.cos(a) * d, y: cy + Math.sin(a) * d, vx: Math.cos(b) * s, vy: Math.sin(b) * s }; }); G.lava.Rr = 480; G.lava.cx = cx; G.lava.cy = cy; },
  step(t, dt) { const P = G.lava; if (t > 2.5 && needMore()) P.Rr = Math.max(90, P.Rr - (10 + t * 0.9) * dt);
    for (const b of aliveB()) { const sp = Math.hypot(b.vx, b.vy) || 1, want = 230; b.vx *= lerp(1, want / sp, 0.02); b.vy *= lerp(1, want / sp, 0.02); if (rnd() < 0.01) { const a = rnd() * 6.28; b.vx += Math.cos(a) * 120; b.vy += Math.sin(a) * 120; }
      b.x += b.vx * dt; b.y += b.vy * dt; const d = Math.hypot(b.x - P.cx, b.y - P.cy);
      if (d > P.Rr - b.r * 0.2 && needMore()) kill(b, 'melted');
      else if (d > P.Rr - b.r) { const nx = (b.x - P.cx) / d, ny = (b.y - P.cy) / d, vn = b.vx * nx + b.vy * ny; if (vn > 0 && rnd() < 0.85) { b.vx -= 2 * vn * nx; b.vy -= 2 * vn * ny; } } }
    pairs(aliveB(), 0.95); return !needMore(); },
  draw(t) { const P = G.lava; const g = ctx.createRadialGradient(P.cx, P.cy, 10, P.cx, P.cy, 620); g.addColorStop(0, '#7c2d12'); g.addColorStop(1, '#f97316'); ctx.fillStyle = g; ctx.fillRect(AX, AY, AW, AH);
    for (let i = 0; i < 26; i++) { const a = i * 2.4 + t * 0.3, d = 520 + 40 * Math.sin(t * 2 + i); ctx.fillStyle = 'rgba(253,224,71,0.35)'; ctx.beginPath(); ctx.arc(P.cx + Math.cos(a) * d, P.cy + Math.sin(a) * d, 10 + 6 * Math.sin(t * 3 + i), 0, 6.28); ctx.fill(); }
    ctx.fillStyle = '#14532d'; ctx.beginPath(); ctx.arc(P.cx, P.cy, P.Rr + 10, 0, 6.28); ctx.fill(); ctx.fillStyle = '#22c55e'; ctx.beginPath(); ctx.arc(P.cx, P.cy, P.Rr, 0, 6.28); ctx.fill(); ctx.strokeStyle = 'rgba(255,255,255,0.15)'; ctx.lineWidth = 3; for (let k = 1; k < 4; k++) { ctx.beginPath(); ctx.arc(P.cx, P.cy, P.Rr * k / 4, 0, 6.28); ctx.stroke(); } } };
G.bomb = {
  setup() { mkBalls((i, n, r) => { const c = Math.ceil(Math.sqrt(n)), a = rnd() * 6.28; return { x: AX + 80 + (i % c + 0.5) * (AW - 160) / c, y: AY + 80 + (Math.floor(i / c) + 0.5) * (AH - 160) / c, vx: Math.cos(a) * 330, vy: Math.sin(a) * 330 }; }); const P = G.bomb; P.holder = S.balls[Math.floor(rnd() * S.balls.length)]; P.boom = 6 + rnd() * 2; P.cd = 0; P.lastTick = 0; },
  step(t, dt) { const P = G.bomb; P.cd -= dt;
    for (const b of aliveB()) { const sp = Math.hypot(b.vx, b.vy) || 1; b.vx *= 240 / sp; b.vy *= 240 / sp; b.x += b.vx * dt; b.y += b.vy * dt; if (b.x < AX + b.r) { b.x = AX + b.r; b.vx = Math.abs(b.vx); } if (b.x > AX + AW - b.r) { b.x = AX + AW - b.r; b.vx = -Math.abs(b.vx); } if (b.y < AY + b.r) { b.y = AY + b.r; b.vy = Math.abs(b.vy); } if (b.y > AY + AH - b.r) { b.y = AY + AH - b.r; b.vy = -Math.abs(b.vy); } }
    const h = P.holder; if (h && h.alive && P.cd <= 0) for (const b of aliveB()) if (b !== h && Math.hypot(b.x - h.x, b.y - h.y) < b.r + h.r + 2) { P.holder = b; P.cd = 0.35; beep(700, 0.05, 'triangle', 0.08); break; }
    const left = P.boom - t; if (Math.floor(left * 2) !== P.lastTick && left < 3) { P.lastTick = Math.floor(left * 2); SFX.tick(); }
    if (t >= P.boom && needMore()) { const b = P.holder; SFX.boom(); burst(b.x, b.y, '#fde047', 30, 520); for (const o of aliveB()) { const dx = o.x - b.x, dy = o.y - b.y, d = Math.hypot(dx, dy) || 1; if (d < 220) { o.vx += dx / d * 500; o.vy += dy / d * 500; } } kill(b, 'boom');
      const al = aliveB(); if (al.length && needMore()) { P.holder = al.sort((a, c) => Math.hypot(a.x - b.x, a.y - b.y) - Math.hypot(c.x - b.x, c.y - b.y))[0]; P.boom = t + 5 + rnd() * 2.5; P.cd = 0.5; } }
    pairs(aliveB(), 1); return !needMore(); },
  draw(t) { ctx.fillStyle = '#1f1300'; ctx.fillRect(AX, AY, AW, AH); ctx.strokeStyle = '#facc15'; ctx.lineWidth = 3; ctx.globalAlpha = 0.15; for (let i = 0; i <= 10; i++) { ctx.beginPath(); ctx.moveTo(AX + i * AW / 10, AY); ctx.lineTo(AX + i * AW / 10, AY + AH); ctx.moveTo(AX, AY + i * AH / 10); ctx.lineTo(AX + AW, AY + i * AH / 10); ctx.stroke(); } ctx.globalAlpha = 1; },
  over(t) { const P = G.bomb, h = P.holder; if (!h || !h.alive) return; const left = Math.max(0, P.boom - t); ctx.save(); ctx.translate(h.x + h.r * 0.7, h.y - h.r * 0.8); ctx.fillStyle = '#111'; ctx.beginPath(); ctx.arc(0, 0, 20, 0, 6.28); ctx.fill(); ctx.strokeStyle = '#f59e0b'; ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(8, -16); ctx.lineTo(18, -30); ctx.stroke(); ctx.fillStyle = Math.floor(t * 10) % 2 ? '#fde047' : '#ef4444'; ctx.beginPath(); ctx.arc(18, -32, 6, 0, 6.28); ctx.fill(); ctx.restore(); text(left.toFixed(1), h.x, h.y - h.r - 40, 34, left < 1.5 ? '#ef4444' : '#fde047'); } };
G.plinko = {
  setup() { const P = G.plinko; P.pegs = []; for (let r = 0; r < 9; r++) for (let c = 0; c < 9; c++) { const x = AX + 70 + c * 108 + (r % 2) * 54, y = AY + 190 + r * 82; if (x < AX + AW - 40) P.pegs.push({ x, y }); }
    P.fin = 0; mkBalls((i, n, r) => ({ x: AX + 50 + (i % 16) * ((AW - 100) / 16) + rnd() * 8, y: AY + 40 + Math.floor(i / 16) * (r * 2 + 6), vx: (rnd() - 0.5) * 60, vy: 0, chk: 0 })); },
  step(t, dt) { const P = G.plinko, FL = AY + AH - 70;
    for (const b of aliveB()) { b.vy += 900 * dt; b.x += b.vx * dt; b.y += b.vy * dt; if (b.x < AX + b.r) { b.x = AX + b.r; b.vx = Math.abs(b.vx) * 0.6; } if (b.x > AX + AW - b.r) { b.x = AX + AW - b.r; b.vx = -Math.abs(b.vx) * 0.6; }
      for (const p of P.pegs) { const dx = b.x - p.x, dy = b.y - p.y, d = Math.hypot(dx, dy); if (d < b.r + 9 && d > 0) { const nx = dx / d, ny = dy / d, vn = b.vx * nx + b.vy * ny; if (vn < 0) { b.vx -= 1.55 * vn * nx; b.vy -= 1.55 * vn * ny; b.vx += (rnd() - 0.5) * 60; } b.x += nx * (b.r + 9 - d); b.y += ny * (b.r + 9 - d); } }
      if (t - b.chk > 1) { if (b.cy !== undefined && b.y - b.cy < 10) { b.vx += (rnd() - 0.5) * 400; b.vy -= 200; } b.cy = b.y; b.chk = t; }
      if (b.y > FL) { b.safe = true; b.y = FL + 20 + rnd() * 20; b.vx = b.vy = 0; P.fin++; beep(500 + P.fin * 40, 0.08, 'triangle', 0.1); if (P.fin >= S.target) { for (const o of aliveB()) kill(o, 'too slow'); } } }
    pairs(aliveB(), 0.6); return !needMore() || P.fin >= S.target; },
  draw(t) { const P = G.plinko, FL = AY + AH - 70; ctx.fillStyle = '#0b1a12'; ctx.fillRect(AX, AY, AW, AH); ctx.fillStyle = 'rgba(34,197,94,0.35)'; ctx.fillRect(AX, FL, AW, AY + AH - FL); text(`SAFE ${G.plinko.fin}/${S.target}`, AX + AW / 2, FL + 48, 36, '#bbf7d0');
    for (const p of P.pegs) { ctx.fillStyle = '#e2e8f0'; ctx.beginPath(); ctx.arc(p.x, p.y, 9, 0, 6.28); ctx.fill(); } } };

// ---------- dibujo ----------
function tri(x, y, w, h) { ctx.beginPath(); ctx.moveTo(x - w, y); ctx.lineTo(x + w, y); ctx.lineTo(x, y + h); ctx.closePath(); ctx.fill(); }
function text(s, x, y, size, col = '#fff', align = 'center', stroke = true, weight = 800) { ctx.font = `${weight} ${size}px Poppins, Arial, sans-serif`; ctx.textAlign = align; ctx.textBaseline = 'alphabetic'; if (stroke) { ctx.lineWidth = Math.max(4, size / 7); ctx.strokeStyle = '#000'; ctx.lineJoin = 'round'; ctx.strokeText(s, x, y); } ctx.fillStyle = col; ctx.fillText(s, x, y); }
function rr(x, y, w, h, r, fill, stroke, lw = 4) { ctx.beginPath(); ctx.roundRect(x, y, w, h, r); if (fill) { ctx.fillStyle = fill; ctx.fill(); } if (stroke) { ctx.strokeStyle = stroke; ctx.lineWidth = lw; ctx.stroke(); } }
function ball(b, t) { const p = PLAYERS.get(b.id); if (!p) return; const a = b.alive ? 1 : clamp(1 - (now() - b.dead) / 0.4); if (a <= 0) return; ctx.globalAlpha = a;
  ctx.fillStyle = 'rgba(0,0,0,0.3)'; ctx.beginPath(); ctx.ellipse(b.x + 4, b.y + 6, b.r, b.r * 0.9, 0, 0, 6.28); ctx.fill();
  const im = flagImg(p.code); ctx.save(); ctx.translate(b.x, b.y); ctx.rotate((b.x / b.r) % 6.28); if (im.complete) ctx.drawImage(im, -b.r * 140 / 128, -b.r * 140 / 128, b.r * 280 / 128, b.r * 280 / 128); ctx.restore();
  if (S.winner === b.id) { ctx.fillStyle = '#facc15'; ctx.beginPath(); const y = b.y - b.r - 8; ctx.moveTo(b.x - 22, y); ctx.lineTo(b.x - 14, y - 22); ctx.lineTo(b.x - 4, y - 8); ctx.lineTo(b.x, y - 26); ctx.lineTo(b.x + 4, y - 8); ctx.lineTo(b.x + 14, y - 22); ctx.lineTo(b.x + 22, y); ctx.closePath(); ctx.fill(); }
  text(p.nick, b.x, b.y - b.r - 8, p.human ? 22 : 17, p.human ? '#fff' : '#94a3b8', 'center', true, p.human ? 800 : 600); ctx.globalAlpha = 1; }
function header(t) {
  const bg = ctx.createLinearGradient(0, 0, 0, H); bg.addColorStop(0, '#0b1030'); bg.addColorStop(1, '#05040f'); ctx.fillStyle = bg; ctx.fillRect(0, 0, W, H);
  rr(40, 30, 400, 76, 18, '#111827', '#facc15', 5); text('FLAG', 70, 86, 48, '#fff', 'left', false); text('CLASH', 198, 86, 48, '#facc15', 'left', false);
  rr(470, 40, 150, 56, 14, '#dc2626'); ctx.fillStyle = Math.sin(t * 6) > 0 ? '#fff' : 'rgba(255,255,255,0.3)'; ctx.beginPath(); ctx.arc(498, 68, 9, 0, 6.28); ctx.fill(); text('LIVE', 560, 82, 32, '#fff', 'center', false);
  text(`MATCH #${S.match || 1}`, 1040, 82, 40, '#cbd5e1', 'right'); text(CHATST.t, 1040, 118, 22, CHATST.c, 'right');
  rr(40, 130, 1000, 170, 26, '#0f172a', '#3b82f6', 5);
  const TIPS = [['HOW TO PLAY — TYPE IN CHAT:', '!join COUNTRY NAME'], ['EXAMPLE:', '!join Mexico Pedro'], ['EXAMPLE:', '!join USA Mike'], ['EXAMPLE:', '!join España Lucia'], ['WIN A MATCH →', 'TOP WINNERS 🏆'], ['ENGLISH OR SPANISH:', '!join Brazil / !join Brasil']];
  const ti = Math.floor(t / 4) % TIPS.length, k = clamp((t % 4) / 0.25), o = Math.min(k, clamp((4 - t % 4) / 0.25));
  ctx.globalAlpha = Math.max(0.05, o); text(TIPS[ti][0], 540, 185, 38, '#93c5fd'); text(TIPS[ti][1], 540, 264, TIPS[ti][1].length > 20 ? 60 : 72, '#facc15'); ctx.globalAlpha = 1;
}
function arena(t) {
  ctx.save(); ctx.beginPath(); ctx.roundRect(AX, AY, AW, AH, 18); ctx.clip();
  if (S.game && S.phase !== 'lobby') G[S.game].draw(S.phase === 'play' ? t - S.pt0 : 0); else { ctx.fillStyle = '#0f172a'; ctx.fillRect(AX, AY, AW, AH); }
  for (const b of S.balls) ball(b, t); if (S.game && G[S.game].over && S.phase === 'play') G[S.game].over(t - S.pt0);
  for (const p of FX) { ctx.globalAlpha = clamp(1 - p.t / p.life); ctx.fillStyle = p.col; ctx.beginPath(); ctx.arc(p.x, p.y, 6, 0, 6.28); ctx.fill(); } ctx.globalAlpha = 1;
  ctx.restore(); rr(AX, AY, AW, AH, 18, null, '#facc15', 6);
  const al = S.balls.filter(b => b.alive).length;
  if (S.phase !== 'lobby') { rr(AX + 20, AY + 20, 300, 60, 16, 'rgba(0,0,0,0.55)'); text(`${S.game ? GINFO[S.game][0] : ''}`, AX + 40, AY + 62, 32, S.game ? GINFO[S.game][2] : '#fff', 'left', false); rr(AX + AW - 270, AY + 20, 250, 60, 16, 'rgba(0,0,0,0.55)'); text(`ALIVE ${al} → ${S.target}`, AX + AW - 145, AY + 62, 30, '#fff', 'center', false); }
  const d = t - S.t0;
  if (S.phase === 'lobby') { const left = Math.max(0, CFG.lobby - d), hum = [...PLAYERS.values()].filter(p => p.human && now() - p.last < 1200);
    text('NEXT MATCH IN', 540, AY + 300, 60, '#cbd5e1'); text(Math.ceil(left) + 's', 540, AY + 460, 170, '#facc15');
    text(`${hum.length} players ready`, 540, AY + 545, 48, '#86efac');
    hum.slice(-12).forEach((p, i) => { const x = AX + 110 + (i % 6) * 156, y = AY + 740 + Math.floor(i / 6) * 150, im = flagImg(p.code); if (im.complete) ctx.drawImage(im, x - 45, y - 45, 90, 90); text(p.nick, x, y + 75, 22, '#fff'); });
    tutorial(t, AX + 60, AY + AH - 330, AW - 120, true); }
  if (S.phase === 'intro') { const k = easeOutBack(clamp(d / 0.4)); ctx.save(); ctx.translate(540, AY + AH / 2); ctx.scale(k, k); rr(-420, -150, 840, 300, 30, 'rgba(0,0,0,0.75)', GINFO[S.game][2], 6); text(`ROUND ${S.round}`, 0, -70, 44, '#cbd5e1'); text(GINFO[S.game][0], 0, 20, 96, GINFO[S.game][2]); text(GINFO[S.game][1], 0, 100, 40, '#fff'); ctx.restore(); }
  if (S.phase === 'winner' && S.winner) { const p = PLAYERS.get(S.winner), k = easeOutBack(clamp(d / 0.5)); ctx.fillStyle = 'rgba(0,0,0,0.55)'; ctx.fillRect(AX, AY, AW, AH); ctx.save(); ctx.translate(540, AY + 420); ctx.scale(k, k); const im = flagImg(p.code); if (im.complete) ctx.drawImage(im, -180, -180, 360, 360); ctx.restore(); text('WINNER!', 540, AY + 700, 110, '#facc15'); text(p.nick, 540, AY + 800, 80, '#fff'); text(NAMES[p.code][0], 540, AY + 870, 50, '#cbd5e1');
    for (let i = 0; i < 40; i++) { const x = AX + (i * 263) % AW, y = AY + ((d * (240 + (i % 5) * 60) + i * 97) % AH); ctx.fillStyle = ['#facc15', '#3b82f6', '#ef4444', '#22c55e', '#fff'][i % 5]; ctx.fillRect(x, y, 14, 22); } }
}
function bottom(t) {
  // ranking
  rr(40, 1360, 560, 330, 26, '#0f172a', '#facc15', 5); text('🏆 TOP WINNERS', 320, 1418, 40, '#facc15');
  Object.entries(BOARD).sort((a, b) => b[1] - a[1]).slice(0, 5).forEach(([k, v], i) => { const [nick, code] = k.split('|'), y = 1478 + i * 46, im = flagImg(code); if (im.complete) ctx.drawImage(im, 70, y - 30, 38, 38); text(`${i + 1}. ${nick}`, 120, y, 32, '#fff', 'left'); text(`${v}`, 570, y, 32, '#facc15', 'right'); });
  if (!Object.keys(BOARD).length) text('Win a match to appear here!', 320, 1540, 30, '#94a3b8');
  // webcam de la Tierra
  const X = 630, Y = 1360, Wc = 410, Hc = 330; rr(X, Y, Wc, Hc, 22, '#2e1065', '#facc15', 6);
  const d = now() - TALK.t, talking = d < TALK.dur, face = talking || d < TALK.dur + 1 ? TALK.face || 36 : 36, im = EIMG[face], s = 1 + (talking ? 0.03 * Math.sin(t * 24) : 0), bob = 5 * Math.sin(t * 2.6);
  ctx.fillStyle = '#111'; ctx.beginPath(); ctx.roundRect(X + Wc / 2 - 110, Y + 90, 220, 260, 40); ctx.fill(); ctx.fillStyle = '#dc2626'; ctx.beginPath(); ctx.roundRect(X + Wc / 2 - 80, Y + 104, 160, 240, 30); ctx.fill();
  if (im && im.complete) { ctx.save(); ctx.beginPath(); ctx.roundRect(X, Y, Wc, Hc, 22); ctx.clip(); ctx.translate(X + Wc / 2, Y + 195 + bob); ctx.scale(s, 1 / s); ctx.drawImage(im, -125, -125, 250, 250); ctx.restore(); }
  rr(X + 14, Y + 14, 86, 34, 8, '#dc2626'); text('LIVE', X + 57, Y + 41, 24, '#fff', 'center', false); rr(X + Wc / 2 - 70, Y + Hc - 22, 140, 40, 10, '#facc15', '#111', 4); text('EARTH', X + Wc / 2, Y + Hc + 8, 26, '#111', 'center', false);
  if (talking && TALK.text) { const lines = wrap(TALK.text, 30); const bh = 30 + lines.length * 46, by = S.phase === 'lobby' ? AY + 24 : 1250 - bh; rr(60, by, 960, bh, 24, '#fff', '#111', 5); lines.forEach((l, i) => text(l, 540, by + 52 + i * 46, 36, '#111', 'center', false)); }
  if (S.phase !== 'lobby' && (t % 15) < 5) tutorial(t, 40, 1715, 1000, false); else {
  // feed
  rr(40, 1715, 1000, 175, 22, 'rgba(15,23,42,0.85)'); FEED.slice(0, 3).forEach((f, i) => text(f.txt, 70, 1768 + i * 50, 32, f.col, 'left', false, 700)); }
}
const DEMO = [['Pedro', 'mx', '!join Mexico Pedro'], ['Mike', 'us', '!join USA Mike'], ['Lucía', 'es', '!join Spain Lucía'], ['Raj', 'in', '!join India Raj'], ['Sofi', 'ar', '!join Argentina Sofi']];
function tutorial(t, x, y, w, big) {   // muestra cómo se escribe en el chat y qué pasa
  const cyc = 5, i = Math.floor(t / cyc) % DEMO.length, u = t % cyc, [nick, code, msg] = DEMO[i], typed = msg.slice(0, Math.floor(clamp((u - 0.3) / 1.6) * msg.length));
  rr(x, y, w, big ? 300 : 150, 26, 'rgba(15,23,42,0.92)', '#22c55e', 5);
  text('💬 WRITE THIS IN THE CHAT ⬇', x + w / 2, y + (big ? 52 : 40), big ? 38 : 28, '#86efac');
  rr(x + 30, y + (big ? 78 : 56), w - 60, big ? 80 : 60, 18, '#1f2937'); text('@you', x + 60, y + (big ? 130 : 96), big ? 30 : 24, '#94a3b8', 'left', false, 700);
  text(typed + (Math.floor(t * 3) % 2 && u < 2 ? '|' : ''), x + (big ? 160 : 140), y + (big ? 130 : 96), big ? 40 : 30, '#fff', 'left', false, 800);
  if (big && u > 2.1) { const k = easeOutBack(clamp((u - 2.1) / 0.35)), im = flagImg(code); text('→', x + w / 2 - 120, y + 250, 60, '#facc15'); ctx.save(); ctx.translate(x + w / 2, y + 232); ctx.scale(k, k); if (im.complete) ctx.drawImage(im, -45, -45, 90, 90); ctx.restore(); text(nick, x + w / 2, y + 292, 26, '#fff'); text('YOU PLAY!', x + w / 2 + 190, y + 250, 40, '#facc15'); }
}
function wrap(s, n) { const w = s.split(' '), out = []; let l = ''; for (const x of w) { if ((l + ' ' + x).trim().length > n) { out.push(l); l = x; } else l = (l + ' ' + x).trim(); } if (l) out.push(l); return out.slice(0, 3); }

// ---------- bucle ----------
let lastT = now();
function loop() {
  const t = now(), dt = Math.min(0.033, t - lastT); lastT = t; const d = t - S.t0;
  if (S.phase === 'lobby' && d > CFG.lobby) startMatch();
  else if (S.phase === 'intro' && d > 2.4) { S.phase = 'play'; S.pt0 = t; }
  else if (S.phase === 'play') { const pt = t - S.pt0; let done = false; for (let k = 0; k < 2; k++) done = G[S.game].step(pt, dt / 2) || done; if (done || pt > 75) { if (pt > 75) { const al = S.balls.filter(b => b.alive); al.sort(() => rnd() - 0.5).slice(0, Math.max(0, al.length - S.target)).forEach(b => kill(b, 'time out')); } endRound(); } }
  else if (S.phase === 'outro' && d > 2.6) nextRound();
  else if (S.phase === 'winner' && d > 7) startLobby();
  for (const p of FX) { p.t += dt; p.x += p.vx * dt; p.y += p.vy * dt; p.vy += 600 * dt; } for (let i = FX.length - 1; i >= 0; i--) if (FX[i].t > FX[i].life) FX.splice(i, 1);
  header(t); arena(t); bottom(t);
  requestAnimationFrame(loop);
}

// ---------- chat de YouTube (API key + id del directo) ----------
let NPOLL = 0, CHATST = { t: 'CHAT: OFF', c: '#f87171' };
async function chat() {
  if (!CFG.key || !CFG.video) { CHATST = { t: 'CHAT: NO KEY', c: '#f87171' }; if (!CFG.demo) setInterval(() => feed('Chat OFF: missing API key', '#fca5a5'), 20000); return; }
  try {
    const v = await fetch(`https://www.googleapis.com/youtube/v3/videos?part=liveStreamingDetails&id=${CFG.video}&key=${CFG.key}`).then(r => r.json());
    if (v.error) { CHATST = { t: 'CHAT ERR: ' + v.error.message.slice(0, 30), c: '#f87171' }; feed('API error: ' + v.error.message.slice(0, 40), '#fca5a5'); setTimeout(chat, 30000); return; }
    const chatId = v.items?.[0]?.liveStreamingDetails?.activeLiveChatId; if (!chatId) { CHATST = { t: 'CHAT: NOT FOUND', c: '#f87171' }; feed('Chat: live chat not found (is the stream live?)', '#fca5a5'); setTimeout(chat, 30000); return; }
    feed('Chat connected ✅', '#86efac'); let page = '', first = true;
    const poll = async () => { try {
        const r = await fetch(`https://www.googleapis.com/youtube/v3/liveChat/messages?liveChatId=${chatId}&part=snippet,authorDetails&maxResults=200${page ? '&pageToken=' + page : ''}&key=${CFG.key}`).then(r => r.json());
        if (r.error) { CHATST = { t: 'CHAT ERR: ' + r.error.message.slice(0, 30), c: '#f87171' }; feed('Chat error: ' + r.error.message.slice(0, 40), '#fca5a5'); setTimeout(poll, 30000); return; }
        page = r.nextPageToken || page;
        CHATST = { t: `CHAT ✓ ${++NPOLL}`, c: '#4ade80' };
        for (const m of r.items || []) { if (first && Date.now() - Date.parse(m.snippet?.publishedAt || 0) > 120000) continue; const txt = m.snippet?.displayMessage || '', j = parseJoin(txt, m.authorDetails?.displayName || 'Player'); if (j) addPlayer(j.code, j.nick, true); }
        first = false; setTimeout(poll, Math.max(CFG.poll, r.pollingIntervalMillis || 0));
      } catch (e) { setTimeout(poll, 15000); } };
    poll();
  } catch (e) { setTimeout(chat, 30000); }
}
// modo demo: espectadores simulados (para probar sin directo)
if (CFG.demo) { const nicks = ['Pedro', 'Ana', 'Leo', 'Mia', 'Juan', 'Sofi', 'Max', 'Lucas', 'Emma', 'Tom', 'Raj', 'Priya', 'Kofi', 'Lia', 'Nico', 'Vale']; const cs = ['mx', 'es', 'ar', 'us', 'in', 'co', 'br', 'cl', 'pe', 'gb']; setInterval(() => { if (rnd() < 0.6) addPlayer(cs[Math.floor(rnd() * cs.length)], nicks[Math.floor(rnd() * nicks.length)] + Math.floor(rnd() * 99), true); }, 2500); }
// prueba manual: escribe en la caja de abajo (solo visible en el navegador, OBS la recorta)
window.fcJoin = (txt, author = 'You') => { const j = parseJoin(txt, author); if (j) addPlayer(j.code, j.nick, true); return j; };

document.fonts?.load('800 40px Poppins').finally(() => { startLobby(); loop(); chat(); });
const unlock = () => { AC.resume(); nextMusic(); document.getElementById('start')?.remove(); };
document.addEventListener('click', unlock, { once: true });
if (Q.has('obs')) { AC.resume().then(() => {}); document.getElementById('start')?.remove(); }
