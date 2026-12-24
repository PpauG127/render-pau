import * as THREE from 'three'; import { std } from './look.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
export { THREE };

// ---------- azar determinista ----------
export function rng(seed) { let a = seed >>> 0; return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }

// ---------- materiales y texturas ----------
const cache = {};
export function mat(c, o = {}) {
  const k = c + JSON.stringify(o); if (cache[k]) return cache[k];
  return cache[k] = std({ color: c, emissive: o.e ?? 0x000000, emissiveIntensity: o.ei ?? 1, transparent: !!o.o, opacity: o.o ?? 1, side: o.d ? THREE.DoubleSide : THREE.FrontSide, roughness: o.r ?? .82, metalness: o.m ?? 0 }, o.g ?? .13, 0, o.b ?? 0);
}
export function tex(w, h, draw, rx = 1, ry = 1) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rx, ry); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
export const tmat = (map, r = 0.85) => std({ map, roughness: r }, .10);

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
export const sph = (p, m, r, x, y, z, o = {}) => add(p, new THREE.SphereGeometry(r, o.seg ?? 18, Math.max(6, (o.seg ?? 18) * .7 | 0)), m, x, y, z, o);
export const cyl = (p, m, r0, r1, h, x, y, z, o = {}) => add(p, new THREE.CylinderGeometry(r0, r1, h, o.seg ?? 18), m, x, y, z, o);
export const cap = (p, m, r, len, x, y, z, o = {}) => add(p, new THREE.CapsuleGeometry(r, len, 4, 12), m, x, y, z, o);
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
  rope2: { aR: [.35, 2.55, .35], aL: [1.35, .05, 1.5], tx: -.03 }, toast: { aR: [1.9, .15, .35], aL: [-.35, .7, 1.4] }, sitT: { lL: [1.5, 1.5], lR: [1.5, 1.5], aL: [.9, .15, .9], aR: [.9, .15, .9] }, sitU: { lL: [1.5, 1.5], lR: [1.5, 1.5], aR: [1.9, .2, .35], aL: [.9, .15, .9] }, bow: { tx: .75, hx: .2, aR: [.6, .1, 1.7], aL: [-.4, .4, .3] }, write: { aR: [.95, .05, .95], aL: [.7, .1, 1.1], tx: .25, hx: .3 }, proud: { aL: [-.35, .75, 1.5], aR: [-.35, .75, 1.5], tx: -.12, hx: -.12 }, give: { aR: [1.35, .1, .3], aL: [1.35, .1, .3], tx: .08 }, shrug: { aL: [.5, .75, 1.4], aR: [.5, .75, 1.4], hz: .15 }, no: { aL: [.95, -.35, 1.5], aR: [.95, -.35, 1.5], tx: -.05 }, salute: { aR: [1.15, .95, 2.2], aL: [0, .08, .05] }, hang: { aR: [2.9, .1, .15], aL: [1.2, .2, .9], lL: [.5, .7], lR: [.15, .4] }, dead: { aL: [0, .5, .1], aR: [0, .5, .1] }, read: { aL: [1.0, .02, 1.15], aR: [1.0, .02, 1.15], hx: .22, tx: .05 }, wave: { aR: [.2, 2.55, .4], aL: [.05, .16, .22] }, speech: { aR: [1.1, .5, .7], aL: [.8, .1, 1.4], tx: -.04 }, sadp: { tx: .22, hx: .4, aL: [.15, .05, .1], aR: [.15, .05, .1] }, dance: { aL: [.4, 1.6, 1.2], aR: [.4, 1.6, 1.2] },
  point: { aR: [1.5, .35, .15] }, think: { aR: [1.0, -.1, 2.2], aL: [.7, -.3, 1.5], hz: .12, hx: .05 }, cook: { aR: [1.0, .1, .8], aL: [.8, .1, 1.0], tx: .1 }, hammer: { aR: [1.6, .2, .7], aL: [.9, .2, .8], tx: .15 },
};
const full = n => ({ ...P.idle, ...(typeof n === 'string' ? P[n] : n) });
export function blend(t, K, d = .2) { // K=[[t,pose],...]
  let i = 0; while (i + 1 < K.length && t >= K[i + 1][0]) i++;
  const b = full(K[i][1]); if (!i || t > K[i][0] + d) return b; const a = full(K[i - 1][1]), k = ease((t - K[i][0]) / d), o = {};
  for (const q in b) o[q] = Array.isArray(b[q]) ? b[q].map((v, j) => lerp(a[q][j], v, k)) : lerp(a[q], b[q], k); return o;
}
export function person(par, c) {
  const root = grp(par), hip = grp(root, 0, .62, 0), S = c.s ?? 1; root.scale.setScalar(S);
  const top = mat(c.top, { r: .85 }), leg = mat(c.leg, { r: .85 }), skin = mat(c.skin, { r: .6 }), shoe = mat(c.shoe), hair = mat(c.hair, { r: .7 });
  const torso = grp(hip), w = c.w ?? 1;
  lathe(torso, top, [[.001, -.07], [.1 * w, -.065], [.128 * w, -.02], [.122 * w, .1], [.135, .25], [.125, .35], [.075, .41], [.04, .43]], { s: [1.08, 1, .82] });
  if (c.robe) lathe(torso, top, [[.13, .06], [.17, -.08], [.19, -.2]], { s: [1.05, 1, .9] }).material = mat(c.top, { r: .85, d: 1 });
  const hgrp = null; if (c.hood) { add(torso, new THREE.TorusGeometry(.082, .036, 12, 24), top, 0, .4, -.012, { rx: 1.35 }); box(torso, mat(c.top2), .15, .085, .03, 0, .06, .1, { rad: .014 }); for (const s of [-1, 1]) cap(torso, mat('#ffffff'), .006, .08, s * .032, .325, .108); }
  if (c.apron) { box(torso, mat('#fff6e6'), .19, .24, .02, 0, .17, .108, { rad: .009 }); lathe(torso, mat('#fff6e6', { d: 1 }), [[.137, .04], [.15, -.08], [.158, -.2]], { s: [1, 1, .88] }).geometry = new THREE.CylinderGeometry(.137, .16, .25, 24, 1, true, -1.1, 2.2).translate(0, -.08, 0); sph(torso, mat('#e4572e'), .022, 0, .2, .118, { s: [1, 1, .4] }); }
  if (c.coat) { const cm = mat(c.coat, { d: 1 }); const sk = add(torso, new THREE.CylinderGeometry(.138, .2, c.long ?? .34, 20, 1, true, .32, 5.65), cm, 0, -.1 - ((c.long ?? .34) - .34) / 2, 0, { s: [1.05, 1, .9] }); for (const s of [-1, 1]) box(torso, cm, .05, .26, .02, s * .058, .27, .112, { rad: .009, rz: s * -.22, rx: -.06 }); }
  if (c.shirt) box(torso, mat(c.shirt), .1, .24, .02, 0, .27, .102, { rad: .009, rx: -.08 });
  if (c.tie) { sph(torso, mat(c.tie), .026, 0, .385, .098); for (const s of [-1, 1]) sph(torso, mat(c.tie), .03, s * .035, .385, .09, { s: [1.2, .75, .5] }); }
  if (c.sash) box(torso, mat(c.sash), .055, .5, .02, 0, .2, .118, { rad: .009, rz: .6 }); if (c.medal) for (let i = 0; i < 3; i++) sph(torso, mat('#ffd23f'), .018, .05 + i * .03, .29 - i * .012, .1);
  if (c.dress) { const dm = mat(c.dress, { d: 1 }); lathe(hip, dm, [[.12, .1], [.15, -.02], [.21, -.25], [.27, -.6]]).material = dm; add(hip, new THREE.TorusGeometry(.265, .02, 8, 28), mat(c.trim ?? c.dress), 0, -.585, 0, { rx: 1.5708 }); }
  if (c.shawl) lathe(torso, mat(c.shawl, { d: 1 }), [[.045, .43], [.12, .38], [.175, .24], [.18, .16]], { s: [1.06, 1, .95] }).material = mat(c.shawl, { d: 1 });
  if (c.vest) { box(torso, mat(c.vest), .19, .3, .02, 0, .2, .108, { rad: .009, rx: -.05 }); for (let i = 0; i < 3; i++) sph(torso, mat('#ffd23f'), .009, 0, .12 + i * .07, .122); }
  if (c.belt) { cyl(torso, mat(c.belt), .134, .137, .04, 0, .07, 0, { s: [1.08, 1, .84] }); }
  cyl(torso, skin, .04, .045, .1, 0, .44, 0);
  const head = grp(torso, 0, .47, 0), H = grp(head, 0, .15, 0);
  sph(H, skin, .165, 0, 0, 0, { s: [.95, 1.04, .94], seg: 32 }); for (const s of [-1, 1]) sph(H, skin, .034, s * .155, -.01, 0, { s: [.6, 1, .9] });
  sph(H, mat(c.nose ?? c.skin, { r: .6 }), .022, 0, -.012, .158);
  const eyes = [], pup = [], brow = [];
  for (const s of [-1, 1]) {
    const e = grp(H, s * .062, .028, .13); sph(e, mat('#ffffff', { r: .25 }), .044, 0, 0, 0, { s: [.88, 1.12, .55], cast: false }); const q = sph(e, mat('#16130f', { r: .15 }), .021, 0, 0, .019, { s: [1, 1.1, .5], cast: false }); sph(q, mat('#ffffff', { e: '#ffffff' }), .007, .007, .008, .018, { cast: false }); eyes.push(e); pup.push(q);
    brow.push(cap(H, hair, .0095, .05, s * .064, .1, .146, { rz: Math.PI / 2, cast: false }));
  }
  if (c.freck) for (const s of [-1, 1]) for (let i = 0; i < 3; i++) sph(H, mat('#d98a5b'), .006, s * (.075 + i * .017), -.04 - (i % 2) * .014, .138 - i * .01, { cast: false, seg: 8 });
  const mo = grp(H, 0, -.075, .143), mouth = sph(mo, mat('#5a1420'), .034, 0, 0, 0, { s: [1, 1, .35], cast: false }), tongue = sph(mo, mat('#e8707a'), .02, 0, -.014, .006, { s: [1, .6, .4], cast: false }), smile = add(mo, new THREE.TorusGeometry(.034, .0062, 8, 20, Math.PI), mat('#5a1420'), 0, .014, .004, { rz: Math.PI, cast: false });
  if (c.style === 'boy') { const R = rng(4); sph(H, hair, .17, 0, .045, -.022, { s: [1, .9, .96] }); for (let i = 0; i < 26; i++) { const a = i / 26 * 6.283 * 2, r = i < 13 ? .13 : .075; const z = Math.sin(a) * r; sph(H, hair, .045 + R() * .022, Math.cos(a) * r, (i < 13 ? .115 : .172) + (z > .05 ? .022 : 0) + R() * .015, z - .008, { seg: 14 }); } }
  if (c.style === 'mom') { sph(H, hair, .178, 0, .032, -.03, { s: [1, .99, .95] }); sph(H, hair, .08, 0, .215, -.06); for (const s of [-1, 1]) sph(H, hair, .075, s * .092, .115, .075, { s: [1.15, .62, .8], rz: -s * .45 }); for (const s of [-1, 1]) sph(H, mat('#ffd23f', { m: .5, r: .3 }), .014, s * .165, -.05, .01); }
  const hm2 = mat(c.hair2 ?? c.hair);
  if (c.style === 'man' || c.style === 'side' || c.style === 'bald') { if (c.style === 'man') { sph(H, hair, .172, 0, .04, -.026, { s: [1, .95, .97] }); sph(H, hair, .09, -.05, .125, .07, { s: [1.3, .55, .8], rz: .2 }); sph(H, hair, .07, .07, .12, .075, { s: [1, .5, .8], rz: -.35 }); } if (c.style === 'side') { sph(H, hair, .17, 0, .02, -.045, { s: [1.02, .92, .92] }); } for (const s of [-1, 1]) sph(H, hair, .055, s * .14, .0, .0, { s: [.55, 1.35, .9] }); }
  if (c.style === 'bun') { sph(H, hair, .176, 0, .03, -.03, { s: [1, .98, .95] }); sph(H, hair, .075, 0, .13, -.15); for (const s of [-1, 1]) sph(H, hair, .08, s * .075, .115, .08, { s: [1.25, .5, .7], rz: -s * .3 }); }
  if (c.beard) { const b = c.beard; sph(H, hm2, .1, 0, -.12 - b * .03, .085, { s: [1.15, .75 + b * .5, .75] }); for (const s of [-1, 1]) sph(H, hm2, .06, s * .115, -.07, .06, { s: [.6, 1.3, .9] }); }
  if (c.goatee) sph(H, hm2, .05, 0, -.15, .125, { s: [.8, 1.5, .7] });
  if (c.mus) for (const s of [-1, 1]) sph(H, hm2, .04, s * .037, -.047, .158, { s: [1.25 + c.mus * .3, .42 + c.mus * .1, .55], rz: s * -.25 });
  if (c.burns) for (const s of [-1, 1]) sph(H, hm2, .055, s * .135, -.07, .045, { s: [.6, 1.6, .9] });
  if (c.hat) { const h = grp(H, 0, .13, -.02), m = mat(c.hatc ?? '#2a2a33'), band = mat(c.band ?? '#8a1f2b'); if (c.hat === 'top') { cyl(h, m, .125, .118, .24, 0, .13, 0); cyl(h, m, .205, .205, .018, 0, .015, 0); cyl(h, band, .12, .121, .04, 0, .045, 0); } if (c.hat === 'bowler') { sph(h, m, .14, 0, .02, 0, { s: [1, .95, 1] }); cyl(h, m, .195, .195, .018, 0, .01, 0); cyl(h, band, .142, .142, .03, 0, .035, 0); } if (c.hat === 'cap') { sph(h, m, .165, 0, .0, 0, { s: [1.05, .55, 1.08] }); box(h, m, .2, .018, .12, 0, -.015, .15, { rad: .008, rx: .15 }); } if (c.hat === 'fez') { cyl(h, m, .095, .125, .16, 0, .07, 0); cyl(h, mat('#1a1a1a'), .008, .008, .12, .07, .1, .03); } if (c.hat === 'kepi') { cyl(h, m, .12, .135, .12, 0, .05, 0); box(h, mat('#1a1a1a'), .18, .015, .09, 0, 0, .15, { rad: .007 }); cyl(h, mat('#ffd23f'), .137, .137, .02, 0, .01, 0); } if (c.hat === 'hard') { sph(h, m, .175, 0, -.01, 0, { s: [1, .8, 1.05] }); cyl(h, m, .205, .205, .016, 0, -.01, .015); box(h, m, .03, .02, .3, 0, .13, 0, { rad: .008 }); } if (c.hat === 'bonnet') { const b2 = sph(h, m, .185, 0, -.06, -.03, { s: [1.02, 1.02, .95] }); add(h, new THREE.TorusGeometry(.172, .026, 8, 26), m, 0, -.07, .045); } if (c.hat === 'lady') { cyl(h, m, .2, .215, .02, 0, .02, 0); cyl(h, m, .1, .12, .08, 0, .06, 0); sph(h, band, .05, .09, .08, .05); sph(h, mat('#ffffff'), .035, .05, .1, .08); } if (c.hat === 'crown') { cyl(h, mat('#ffd23f'), .13, .125, .07, 0, .03, 0, { seg: 16 }); for (let i = 0; i < 7; i++) add(h, new THREE.ConeGeometry(.026, .08, 4), mat('#ffd23f'), Math.sin(i * .9) * .115, .1, Math.cos(i * .9) * .115); } if (c.hat === 'laurel') for (const s of [-1, 1]) for (let i = 0; i < 6; i++) sph(h, mat('#d9b23a'), .03, s * (.05 + .03 * i > .15 ? .15 : .05 + .03 * i), .04 - i * .012, .11 - i * .035, { s: [.6, .4, 1.3], ry: s * .6 }); if (c.hat === 'ball') { sph(h, m, .16, 0, -.0, 0, { s: [1.05, .75, 1.05] }); box(h, m, .19, .015, .15, 0, -.015, .19, { rad: .007 }); } }
  if (c.glasses) { for (const s of [-1, 1]) add(H, new THREE.TorusGeometry(.055, .007, 8, 28), mat(c.glasses), s * .063, .024, .158, { cast: false }); box(H, mat(c.glasses), .02, .008, .008, 0, .03, .168); }
  if (c.curlers) for (let i = 0; i < 7; i++) { const a = -1.2 + i * .4; cyl(H, mat(i % 2 ? '#ff7eb6' : '#6fd3ff'), .036, .036, .12, Math.sin(a) * .15, .1 + Math.cos(a) * .1, .035, { rx: 1.57, rz: 0, seg: 14 }); }
  const arm = s => { const sh = grp(torso, s * .128, .355, 0); sph(sh, top, .056, 0, 0, 0); cap(sh, top, .05, .15, s * .004, -.09, 0); const el = grp(sh, s * .006, -.19, 0); sph(el, top, .046, 0, 0, 0); cap(el, top, .044, .12, 0, -.065, 0); cyl(el, mat(c.top2 ?? c.top), .046, .046, .03, 0, -.143, 0); const hd = grp(el, 0, -.185, 0); sph(hd, skin, .043, 0, 0, 0, { s: [.85, 1.1, .95] }); cap(hd, skin, .014, .025, -s * .028, .004, .026, { rz: s * .5 }); return { sh, el, hd }; };
  const lg = s => { const th = grp(hip, s * .068, -.04, 0); cap(th, c.robe ? top : leg, c.robe ? .085 : .068, .22, 0, -.12, 0); const kn = grp(th, 0, -.27, 0); sph(kn, leg, .062, 0, 0, 0); cap(kn, leg, .058, .19, 0, -.11, 0); const ft = grp(kn, 0, -.265, 0); sph(ft, shoe, .062, 0, .005, .035, { s: [.9, .72, 1.6] }); box(ft, mat(c.sole ?? '#ffffff'), .105, .022, .19, 0, -.034, .036, { rad: .01 }); if (c.fluff) sph(ft, mat('#ffffff'), .045, 0, .04, .07, { s: [1, .7, 1] }); return { th, kn, ft }; };
  const A = { L: arm(1), R: arm(-1) }, G = { L: lg(1), R: lg(-1) };
  const o = { root, hip, torso, head, H, hand: A.R.hd, handL: A.L.hd, S };
  o.set = p => {
    torso.rotation.set(p.tx, p.ty, p.tz); head.rotation.set(p.hx, p.hy, p.hz);
    for (const [k, s] of [['L', 1], ['R', -1]]) { const a = p['a' + k], l = p['l' + k]; A[k].sh.rotation.set(-a[0], 0, s * a[1]); A[k].el.rotation.set(-a[2], 0, 0); G[k].th.rotation.set(-l[0], 0, s * .03); G[k].kn.rotation.x = l[1]; G[k].ft.rotation.x = cl(l[0] - l[1], -.6, .6) * .5; }
  };
  // cara: open 0..1.4, look [x,y], brow [altura, enfado], m: smile|open|o|flat|chew
  o.face = (f, t) => {
    const bl = ((t * 1.0 + (c.seed ?? 0)) % 2.7) < .1 ? .08 : 1, op = (f.open ?? 1) * bl; eyes.forEach(e => e.scale.set(1, op, 1));
    pup.forEach(q => { q.position.x = (f.look?.[0] ?? 0) * .018; q.position.y = (f.look?.[1] ?? 0) * .02; q.scale.setScalar(f.ps ?? 1); });
    brow.forEach((b, i) => { const s = i ? 1 : -1; b.position.y = .1 + (f.brow?.[0] ?? 0) * .03; b.rotation.z = Math.PI / 2 + s * (f.brow?.[1] ?? 0) * .5; });
    const m = f.m ?? 'smile'; smile.visible = m === 'smile' || m === 'flat' || m === 'sad'; smile.scale.set(1, m === 'flat' ? .12 : 1, 1); smile.rotation.z = m === 'sad' ? 0 : Math.PI; smile.position.y = m === 'sad' ? -.014 : m === 'flat' ? 0 : .014; mouth.visible = !smile.visible; tongue.visible = m === 'open' || m === 'talk';
    const k = m === 'talk' ? .35 + .65 * Math.abs(Math.sin(t * 13) * Math.sin(t * 7.3 + 1)) : 1;
    if (m === 'o') mouth.scale.set(.62, .85, .35); else if (m === 'chew') mouth.scale.set(.6, .25 + .3 * Math.abs(Math.sin(t * 11)), .35); else mouth.scale.set(1.05, .95 * k, .35);
  };
  o.walk = (p, ph, amp = .55) => { const s = Math.sin(ph), q = { ...p }; q.lL = [s * amp, Math.max(0, -Math.cos(ph)) * .8 * amp + .08]; q.lR = [-s * amp, Math.max(0, Math.cos(ph)) * .8 * amp + .08]; q.swing = s * amp; return q; };
  return o;
}

export function cat(par) {
  const root = grp(par), m = mat('#8c93a3', { r: .9 }), w = mat('#f7f4ee', { r: .9 }), d = mat('#5d6474', { r: .9 }); root.scale.setScalar(1.15);
  const body = grp(root, 0, .2, 0); cap(body, m, .095, .2, 0, 0, 0, { rx: Math.PI / 2 }); sph(body, w, .08, 0, -.02, .11); for (let i = 0; i < 3; i++) add(body, new THREE.TorusGeometry(.094, .011, 8, 20, 2.4), d, 0, 0, -.09 + i * .07, { rz: .37, cast: false });
  const head = grp(body, 0, .11, .17); sph(head, m, .098, 0, 0, 0, { s: [1.08, .94, .92] }); sph(head, w, .046, 0, -.032, .066, { s: [1.25, .8, .8] }); sph(head, mat('#ff8fa3'), .013, 0, -.012, .1); for (const s of [-1, 1]) { add(head, new THREE.ConeGeometry(.04, .075, 4), m, s * .06, .095, 0, { rz: -s * .22 }); sph(head, mat('#d9f24f', { r: .2 }), .026, s * .042, .02, .075, { cast: false }); sph(head, mat('#111111', { r: .1 }), .013, s * .044, .02, .096, { s: [.6, 1.3, .6], cast: false }); }
  add(body, new THREE.TorusGeometry(.07, .014, 8, 20), mat('#e63946'), 0, .055, .135, { rx: 1.1 }); sph(body, mat('#ffd23f', { m: .5, r: .3 }), .02, 0, -.0, .205);
  const legs = [[-.05, .11], [.05, .11], [-.05, -.11], [.05, -.11]].map(([x, z]) => { const l = grp(body, x, -.05, z); cap(l, m, .03, .08, 0, -.06, 0); sph(l, w, .034, 0, -.125, .008, { s: [1, .75, 1.2] }); return l; });
  const tail = []; let q = grp(body, 0, .04, -.18); for (let i = 0; i < 6; i++) { cap(q, i == 5 ? w : m, .023, .05, 0, .03, 0); tail.push(q); q = grp(q, 0, .062, 0); }
  return { root, body, head, legs, tail, set(t, walk, paw = 0) { legs.forEach((l, i) => l.rotation.x = walk ? Math.sin(t * 16 + (i % 3 ? 0 : Math.PI)) * .6 : 0); if (paw) legs[1].rotation.x = -paw; tail.forEach((a, i) => a.rotation.set(i ? .22 : -.9, 0, Math.sin(t * 4 - i * .6) * .22)); } };
}
