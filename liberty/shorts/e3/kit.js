import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
export { THREE };

// ---------- azar determinista ----------
export function rng(seed) { let a = seed >>> 0; return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }

// ---------- materiales y texturas ----------
const cache = {};
export function mat(c, o = {}) {
  const k = c + JSON.stringify(o); if (cache[k]) return cache[k];
  const M = cache[k] = new THREE.MeshStandardMaterial({ color: c, roughness: o.r ?? 0.75, metalness: o.m ?? 0, emissive: o.e ?? 0x000000, emissiveIntensity: o.ei ?? 1, transparent: !!o.o, opacity: o.o ?? 1, side: o.d ? THREE.DoubleSide : THREE.FrontSide }); M.userData.k = o.k ?? ''; if (o.ei && 0) M; return M;
}
export function tex(w, h, draw, rx = 1, ry = 1) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rx, ry); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
}
export const tmat = (map, r = 0.85, k = 'map') => { const M = new THREE.MeshStandardMaterial({ map, roughness: r }); M.userData.k = k; return M; };

export const planks = (a, b, rx, ry, n = 6, vertical = false) => tex(512, 512, (g, w, h) => {
  const R = rng(5); if (vertical) { g.translate(w, 0); g.rotate(Math.PI / 2); }
  for (let i = 0; i < n; i++) {
    const y = i * h / n, k = R(); g.fillStyle = k > .5 ? a : b; g.fillRect(0, y, w, h / n);
    g.globalAlpha = .13; g.strokeStyle = '#3a1c08'; g.lineWidth = 2;
    for (let j = 0; j < 7; j++) { const yy = y + 6 + R() * (h / n - 12); g.beginPath(); g.moveTo(0, yy); g.bezierCurveTo(w * .3, yy + R() * 14 - 7, w * .6, yy + R() * 14 - 7, w, yy); g.stroke(); }
    g.globalAlpha = .5; g.fillStyle = '#4a2a12'; g.fillRect(0, y, w, 4); g.fillRect((R() * .8 + .1) * w, y, 4, h / n); g.globalAlpha = 1;
  }
}, rx, ry);
export const earthTex = (rx, ry) => tex(1024, 1024, (g, w, h) => {
  const R = rng(9); g.fillStyle = '#7b4a2a'; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 130; i++) { g.globalAlpha = .16; g.fillStyle = R() > .5 ? '#5a3319' : '#96603a'; g.beginPath(); g.ellipse(R() * w, R() * h, 30 + R() * 90, 14 + R() * 34, R() * 3, 0, 7); g.fill(); }
  for (let i = 0; i < 90; i++) { const x = R() * w, y = R() * h, r = 7 + R() * 20; g.globalAlpha = 1; g.fillStyle = '#4d2b15'; g.beginPath(); g.ellipse(x + 2, y + 4, r, r * .7, 0, 0, 7); g.fill(); g.fillStyle = ['#a88b72', '#8f7b6b', '#bfa48a'][i % 3]; g.beginPath(); g.ellipse(x, y, r, r * .7, 0, 0, 7); g.fill(); g.globalAlpha = .35; g.fillStyle = '#fff'; g.beginPath(); g.ellipse(x - r * .25, y - r * .25, r * .45, r * .25, 0, 0, 7); g.fill(); }
  g.globalAlpha = 1;
}, rx, ry);
export const grassTex = (rx, ry) => tex(512, 512, (g, w, h) => {
  const R = rng(3); g.fillStyle = '#6cc24a'; g.fillRect(0, 0, w, h); g.fillStyle = '#5bb03c'; g.fillRect(0, 0, w / 2, h);
  for (let i = 0; i < 1500; i++) { g.strokeStyle = R() > .5 ? '#86d861' : '#4c9c31'; g.globalAlpha = .5; g.lineWidth = 2; const x = R() * w, y = R() * h; g.beginPath(); g.moveTo(x, y); g.lineTo(x + R() * 6 - 3, y - 9); g.stroke(); } g.globalAlpha = 1;
}, rx, ry);

// ---------- geometría rápida ----------
export function add(p, geo, m, x = 0, y = 0, z = 0, o = {}) {
  const e = new THREE.Mesh(geo, m); e.position.set(x, y, z); e.castShadow = o.cast ?? true; e.receiveShadow = o.recv ?? true;
  if (o.rx) e.rotation.x = o.rx; if (o.ry) e.rotation.y = o.ry; if (o.rz) e.rotation.z = o.rz; if (o.s) e.scale.set(...o.s); p.add(e); return e;
}
export const box = (p, m, w, h, d, x, y, z, o = {}) => add(p, o.sharp ? new THREE.BoxGeometry(w, h, d) : new RoundedBoxGeometry(w, h, d, 2, Math.min(o.rad ?? .03, w / 2.1, h / 2.1, d / 2.1)), m, x, y, z, o);
// caja por límites
export const bx = (p, m, x0, x1, y0, y1, z0, z1, o = {}) => box(p, m, x1 - x0, y1 - y0, z1 - z0, (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, { sharp: true, ...o });
export const sph = (p, m, r, x, y, z, o = {}) => add(p, new THREE.SphereGeometry(r, o.seg ?? 24, (o.seg ?? 24) * .7 | 0), m, x, y, z, o);
export const cyl = (p, m, r0, r1, h, x, y, z, o = {}) => add(p, new THREE.CylinderGeometry(r0, r1, h, o.seg ?? 24), m, x, y, z, o);
export const cap = (p, m, r, len, x, y, z, o = {}) => add(p, new THREE.CapsuleGeometry(r, len, 6, 16), m, x, y, z, o);
export const grp = (p, x = 0, y = 0, z = 0) => { const g = new THREE.Group(); g.position.set(x, y, z); p.add(g); return g; };
export const lathe = (p, m, pts, o = {}) => add(p, new THREE.LatheGeometry(new THREE.SplineCurve(pts.map(q => new THREE.Vector2(...q))).getPoints(24), 28), m, 0, 0, 0, o);

// ---------- interpolación ----------
export const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const ease = x => { x = cl(x); return x * x * (3 - 2 * x); };
export const outBack = x => { x = cl(x); const c = 1.9; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };
export const lerp = (a, b, k) => a + (b - a) * k;
export function key(t, K, f = ease) {
  if (t <= K[0][0]) return K[0][1]; for (let i = 1; i < K.length; i++) if (t < K[i][0]) { const [a, va] = K[i - 1], [b, vb, g] = K[i], k = (g ?? f)((t - a) / (b - a)); return Array.isArray(va) ? va.map((v, j) => lerp(v, vb[j], k)) : lerp(va, vb, k); } return K[K.length - 1][1];
}
export const lin = x => cl(x); export const inQ = x => cl(x) ** 2; export const outQ = x => 1 - (1 - cl(x)) ** 2;
export const step = x => x >= 1 ? 1 : 0;
export const pop = (t, t0, d = .28) => t < t0 ? 0.0001 : Math.max(.0001, outBack((t - t0) / d));

// ---------- personaje articulado ----------
// pose: {aL:[adelante,afuera,codo], aR, lL:[adelante,rodilla], lR, tx, tz, ty, hx, hy, hz}
export const P = {
  idle: { aL: [.05, .16, .22], aR: [.05, .16, .22], lL: [0, 0], lR: [0, 0], tx: 0, ty: 0, tz: 0, hx: 0, hy: 0, hz: 0 },
  up: { aL: [0, 2.6, .25], aR: [0, 2.6, .25] }, panic: { aL: [.3, 2.35, .5], aR: [.3, 2.35, .5], hx: -.2, lL: [.25, .5], lR: [-.1, .3] },
  hips: { aL: [-.35, .75, 1.5], aR: [-.35, .75, 1.5], tx: -.06 }, rope: { aL: [2.75, .05, .5], aR: [2.45, .05, .8], lL: [.7, 1.2], lR: [.45, .9], hx: -.15 },
  peer: { tx: .55, hx: .3, aL: [.5, .3, .6], aR: [.5, .3, .6], lL: [-.1, .2], lR: [.15, .2] },
  reach: { aL: [1.5, .1, .15], aR: [1.3, .1, .3], tx: .2 }, hold: { aL: [.75, .05, 1.3], aR: [.75, .05, 1.3] },
  sit: { lL: [1.5, .25], lR: [1.35, .1], aL: [-.5, .5, .2], aR: [-.5, .5, .2], tx: -.2 }, sofa: { lL: [1.5, 1.45], lR: [1.5, 1.45], aL: [.6, .1, 1.5], aR: [.8, .25, 1.9], tx: -.12 },
  pull: { aL: [2.2, .1, .5], aR: [1.9, .1, .9], tx: -.25, lL: [.5, .7], lR: [-.25, .1], hx: -.2 }, press: { aR: [1.55, .15, .1], aL: [.1, .2, .4] },
  hush: { aR: [1.25, -.15, 2.05], aL: [.2, .25, .6], tx: .08 }, shock: { aL: [.9, .5, 1.9], aR: [.9, .5, 1.9], tx: -.12, hx: -.08 },
  point: { aR: [1.5, .35, .15] }, think: { aR: [1.0, -.1, 2.2], aL: [.7, -.3, 1.5], hz: .12, hx: .05 }, cook: { aR: [1.0, .1, .8], aL: [.8, .1, 1.0], tx: .1 }, hammer: { aR: [1.6, .2, .7], aL: [.9, .2, .8], tx: .15 },
};
const full = n => ({ ...P.idle, ...(typeof n === 'string' ? P[n] : n) });
export function blend(t, K, d = .2) { // K=[[t,pose],...]
  let i = 0; while (i + 1 < K.length && t >= K[i + 1][0]) i++;
  const b = full(K[i][1]); if (!i || t > K[i][0] + d) return b; const a = full(K[i - 1][1]), k = ease((t - K[i][0]) / d), o = {};
  for (const q in b) o[q] = Array.isArray(b[q]) ? b[q].map((v, j) => lerp(a[q][j], v, k)) : lerp(a[q], b[q], k); return o;
}
export function cat(par, k = {}) {
  const root = grp(par), m = mat(k.c ?? '#8c93a3', { r: .9 }), w = mat(k.w ?? '#f7f4ee', { r: .9 }), d = mat(k.d ?? '#5d6474', { r: .9 }); root.scale.setScalar(1.15);
  const body = grp(root, 0, .2, 0); cap(body, m, .095, .2, 0, 0, 0, { rx: Math.PI / 2 }); sph(body, w, .08, 0, -.02, .11); for (let i = 0; i < 3; i++) add(body, new THREE.TorusGeometry(.094, .011, 8, 20, 2.4), d, 0, 0, -.09 + i * .07, { rz: .37, cast: false });
  const head = grp(body, 0, .11, .17); sph(head, m, .098, 0, 0, 0, { s: [1.08, .94, .92] }); sph(head, w, .046, 0, -.032, .066, { s: [1.25, .8, .8] }); sph(head, mat('#ff8fa3'), .013, 0, -.012, .1); for (const s of [-1, 1]) { add(head, new THREE.ConeGeometry(.04, .075, 4), m, s * .06, .095, 0, { rz: -s * .22 }); sph(head, mat('#d9f24f', { r: .2 }), .026, s * .042, .02, .075, { cast: false }); sph(head, mat('#111111', { r: .1 }), .013, s * .044, .02, .096, { s: [.6, 1.3, .6], cast: false }); }
  add(body, new THREE.TorusGeometry(.07, .014, 8, 20), mat('#e63946'), 0, .055, .135, { rx: 1.1 }); sph(body, mat('#ffd23f', { m: .5, r: .3 }), .02, 0, -.0, .205);
  const legs = [[-.05, .11], [.05, .11], [-.05, -.11], [.05, -.11]].map(([x, z]) => { const l = grp(body, x, -.05, z); cap(l, m, .03, .08, 0, -.06, 0); sph(l, w, .034, 0, -.125, .008, { s: [1, .75, 1.2] }); return l; });
  const tail = []; let q = grp(body, 0, .04, -.18); for (let i = 0; i < 6; i++) { cap(q, i == 5 ? w : m, .023, .05, 0, .03, 0); tail.push(q); q = grp(q, 0, .062, 0); }
  return { root, body, head, legs, set(t, walk, paw = 0) { legs.forEach((l, i) => l.rotation.x = walk ? Math.sin(t * 16 + (i % 3 ? 0 : Math.PI)) * .6 : 0); if (paw) legs[1].rotation.x = -paw; tail.forEach((a, i) => a.rotation.set(i ? .22 : -.9, 0, Math.sin(t * 4 - i * .6) * .22)); } };
}

export function dog(par, k = {}) {
  const root = grp(par), m = mat(k.c ?? '#d99a5b', { r: .9 }), w = mat(k.w ?? '#fff3e2', { r: .9 }), d = mat(k.d ?? '#8a5a34', { r: .9 }); root.scale.setScalar(k.s ?? 1.25);
  const body = grp(root, 0, .27, 0); cap(body, m, .115, .22, 0, 0, 0, { rx: Math.PI / 2 }); sph(body, w, .1, 0, -.025, .12); sph(body, d, .09, .045, .06, -.06, { s: [.9, .6, 1.2] });
  const head = grp(body, 0, .17, .2), H = head; sph(head, m, .12, 0, 0, 0, { s: [1.05, .98, .95] }); sph(head, w, .066, 0, -.045, .09, { s: [1.05, .82, 1.15] }); sph(head, mat('#2a1d18', { r: .25 }), .026, 0, -.018, .162, { s: [1.2, .85, .8] });
  const ears = [-1, 1].map(s => { const e = grp(head, s * .1, .06, -.01); sph(e, d, .06, s * .012, -.05, 0, { s: [.5, 1.35, .9] }); e.rotation.z = s * .25; return e; });
  const eyes = [-1, 1].map(s => { const e = grp(head, s * .05, .03, .098); sph(e, mat('#ffffff', { r: .2 }), .029, 0, 0, 0, { s: [.9, 1.1, .5], cast: false }); const p = sph(e, mat('#16130f', { r: .1 }), .017, 0, 0, .011, { s: [1, 1.1, .5], cast: false }); sph(p, mat('#fff', { e: '#fff' }), .005, .005, .006, .013, { cast: false }); return e; });
  const tongue = sph(head, mat('#ff7d92'), .024, 0, -.1, .13, { s: [.9, 1.4, .5] }); add(body, new THREE.TorusGeometry(.088, .017, 8, 22), mat(k.col ?? '#e63946'), 0, .085, .15, { rx: 1.05 }); sph(body, mat('#ffd23f', { m: .5, r: .3 }), .024, 0, .01, .235);
  const legs = [[-.06, .13], [.06, .13], [-.06, -.13], [.06, -.13]].map(([x, z]) => { const l = grp(body, x, -.06, z); cap(l, m, .036, .1, 0, -.075, 0); sph(l, w, .042, 0, -.16, .012, { s: [1, .75, 1.25] }); return l; });
  const tail = grp(body, 0, .06, -.2); cap(tail, m, .026, .13, 0, .08, -.02, { rx: -.3 }); sph(tail, w, .03, 0, .16, -.045);
  return { root, body, head, H, legs, tail, ears, tongue, set(t, walk, wag = 1) { legs.forEach((l, i) => l.rotation.x = walk ? Math.sin(t * 15 + (i % 3 ? 0 : Math.PI)) * .6 : 0); tail.rotation.set(-.5, 0, Math.sin(t * 16) * .6 * wag); ears.forEach((e, i) => e.rotation.z = (i ? 1 : -1) * (.25 + (walk ? Math.abs(Math.sin(t * 15)) * .3 : Math.sin(t * 2.2) * .05))); const bl = ((t + .7) % 3.1) < .1 ? .1 : 1; eyes.forEach(e => e.scale.y = bl); } };
}
export function squirrel(par, k = {}) {
  const root = grp(par), m = mat(k.c ?? '#b8622e', { r: .95 }), w = mat('#ffe9cf', { r: .95 }); root.scale.setScalar(k.s ?? 1);
  const body = grp(root, 0, .1, 0); sph(body, m, .085, 0, .02, 0, { s: [.95, 1.2, .95] }); sph(body, w, .06, 0, .01, .04, { s: [.9, 1.15, .7] }); const head = grp(body, 0, .15, .02), H = head; sph(head, m, .072, 0, 0, 0); sph(head, w, .035, 0, -.02, .048); sph(head, mat('#3a201a'), .011, 0, -.008, .084);
  for (const s of [-1, 1]) { add(head, new THREE.ConeGeometry(.02, .055, 8), m, s * .042, .075, 0, { rz: -s * .25 }); sph(head, mat('#17120f', { r: .1 }), .016, s * .033, .012, .057, { cast: false }); sph(head, mat('#fff', { e: '#fff' }), .005, s * .036, .018, .071, { cast: false }); cap(body, m, .02, .05, s * .075, .035, .045, { rx: -1.1 }); sph(root, m, .038, s * .05, .025, .04, { s: [1, .6, 1.5] }); }
  const tail = grp(root, 0, .06, -.07); for (let i = 0; i < 7; i++) sph(tail, m, .05 + Math.sin(i / 6 * 3) * .035, 0, i * .055, -.05 - Math.sin(i * .42) * .06 + (i > 4 ? -(i - 4) * .03 : 0), { seg: 14 });
  return { root, body, head, H, tail, set(t) { tail.rotation.z = Math.sin(t * 3 + (k.seed ?? 0)) * .12; body.rotation.z = Math.sin(t * 2.1 + (k.seed ?? 0)) * .05; } };
}
