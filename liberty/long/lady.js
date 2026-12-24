import { THREE, rng, mat, tex, add, box, bx, sph, cyl, cap, grp, cl, lerp, key, ease } from './kit.js'; import { std } from './look.js';
// ---------- mallas esculpidas ----------
const load = async n => { const b = await (await fetch('./sculpt/' + n + '.bin')).arrayBuffer(), [nv, nf] = new Uint32Array(b, 0, 2), P = new Float32Array(b, 8, nv * 3), N8 = new Int8Array(b, 8 + nv * 12, nv * 3), A = new Uint8Array(b, 8 + nv * 15, nv), io = 8 + nv * 16 + (4 - (nv * 4) % 4) % 4, I = new Uint32Array(b.slice(io, io + nf * 12)); const g = new THREE.BufferGeometry(), C = new Float32Array(nv * 3), Nn = new Float32Array(nv * 3); for (let i = 0; i < nv; i++) { const a = A[i] / 255, k = .16 + .95 * Math.pow(a, 1.35); C[i * 3] = k; C[i * 3 + 1] = k * (.985 + .02 * a); C[i * 3 + 2] = k * (.97 + .04 * a); for (let j = 0; j < 3; j++) Nn[i * 3 + j] = N8[i * 3 + j] / 127; } g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(Nn, 3)); g.setAttribute('color', new THREE.BufferAttribute(C, 3)); g.setIndex(new THREE.BufferAttribute(I, 1)); return g; };
const [GH, GA, GB, GF] = await Promise.all(['head', 'arm', 'body', 'foot'].map(load));
const GR = GF.clone(); { for (const a of ['position', 'normal']) { const q = GR.attributes[a] = GR.attributes[a].clone(); for (let i = 0; i < q.count; i++) q.setX(i, -q.getX(i)); } const x = GR.index = GR.index.clone(); for (let i = 0; i < x.count; i += 3) { const t = x.getX(i); x.setX(i, x.getX(i + 1)); x.setX(i + 1, t); } }
const white = g => { if (!g.attributes.color) g.setAttribute('color', new THREE.BufferAttribute(new Float32Array(g.attributes.position.count * 3).fill(1), 3)); return g; };
const paint = o => o.traverse(k => { if (k.isMesh && k.material.vertexColors) k.geometry = white(k.geometry === GH || k.geometry === GA || k.geometry === GB || k.geometry === GF || k.geometry === GR ? k.geometry : k.geometry.clone()); });
const skinMat = () => std({ color: '#d98a55', vertexColors: true, side: THREE.DoubleSide, roughness: .62 }, .26);
function diadem(H, m, dark) { // corona como la real: banda con 25 ventanas, repisa y 7 rayos largos
  const D = grp(H, 0, .385, .015); D.rotation.x = -.16; const band = (r0, r1, h, y) => add(D, new THREE.CylinderGeometry(r1, r0, h, 44, 1, true, -1.72, 3.44), m, 0, y, -.05);
  band(.50, .545, .10, -.04); band(.545, .57, .13, .075); band(.57, .625, .05, .165); band(.625, .60, .05, .215); add(D, new THREE.CylinderGeometry(.605, .57, .02, 44, 1, false, -1.72, 3.44), m, 0, .235, -.05);
  for (let i = 0; i < 25; i++) { const a = -1.44 + i * .12, w = box(D, dark, .046, .092, .03, Math.sin(a) * .553, .078, Math.cos(a) * .553 - .05, { sharp: true }); w.rotation.y = a; } for (let i = 0; i < 26; i++) { const a = -1.5 + i * .12, w = box(D, m, .02, .13, .03, Math.sin(a) * .566, .078, Math.cos(a) * .566 - .05, { sharp: true }); w.rotation.y = a; }
  const rays = grp(D, 0, .2, -.05); H.userData.rays = rays; for (let i = 0; i < 7; i++) { const a = (i - 3) * .47, r = grp(rays); r.rotation.y = a; const L = .96 + .05 * (3 - Math.abs(i - 3)); const c = add(r, new THREE.ConeGeometry(.072, L, 4), m, 0, L * .5 * Math.sin(.62) + .0, .5 + L * .5 * Math.cos(.62)); c.rotation.set(1.5708 - .62, 0, 0); c.scale.set(1.15, 1, .6); } return D;
}
function flame(F, gold) { const mk = (r, h, tw, x, z) => { const fl = add(F, new THREE.LatheGeometry([[.001, 0], [.6, .02], [.95, .16], [1, .34], [.74, .58], [.36, .82], [.001, 1]].map(q => new THREE.Vector2(q[0] * r, q[1] * h)), 20), gold, x, 0, z), p = fl.geometry.attributes.position; for (let i = 0; i < p.count; i++) { const y = p.getY(i) / h, a = y * tw, X = p.getX(i), Z = p.getZ(i), k = 1 + .2 * Math.sin(Math.atan2(Z, X) * 5 + y * 6); p.setX(i, (X * Math.cos(a) - Z * Math.sin(a)) * k + y * y * .1); p.setZ(i, (X * Math.sin(a) + Z * Math.cos(a)) * k); } fl.geometry.computeVertexNormals(); }; mk(.25, .8, 2.2, 0, 0); mk(.15, .52, -2, .1, .07); mk(.14, .46, 2, -.1, .05); mk(.13, .42, 2, .01, -.12); }
// ============ LA ESTATUA (10 u. de talon a antorcha) ============
const prof = [[0, 1.18, 1.0], [.5, 1.12, .95], [1.6, 1.02, .88], [3, .98, .82], [4.2, .93, .76], [5.1, .98, .74], [5.7, .86, .62], [6.05, .5, .44], [6.25, .31, .3]];
const rad = h => key(h, prof.map(p => [p[0], [p[1], p[2]]]), x => x);
function surf(h0, h1, off, fold, nt = 120, nh = 46) {
  const pos = [], idx = []; for (let j = 0; j <= nh; j++) for (let i = 0; i <= nt; i++) {
    const th = i / nt * 6.2832, a = typeof h0 === 'function' ? h0(th) : h0, b = typeof h1 === 'function' ? h1(th) : h1, h = lerp(a, b, j / nh), [rx, rz] = rad(h), f = 1 + off / rx + fold(th, h);
    // rodilla derecha adelantada
    const kn = .13 * Math.exp(-((h - 2.5) ** 2) / 1.1) * Math.exp(-((th - 2.0) ** 2) / .16);
    pos.push(Math.cos(th) * rx * (f + kn), h, Math.sin(th) * rz * (f + kn * 1.7));
  }
  for (let j = 0; j < nh; j++) for (let i = 0; i < nt; i++) { const a = j * (nt + 1) + i, b = a + 1, c = a + nt + 1, d = c + 1; idx.push(a, c, b, b, c, d); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals(); return g;
}
const sharpS = x => { const s = Math.sin(x); return Math.sign(s) * Math.pow(Math.abs(s), .75); };
const beamGeo = new THREE.CylinderGeometry(1, 1, 1, 6);
export function beams(p, m, L) { // L: [[p0,p1,r]...]
  const im = new THREE.InstancedMesh(beamGeo, m, L.length), M = new THREE.Matrix4(), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0);
  L.forEach(([a, b, r], i) => { const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b), d = B.clone().sub(A), l = d.length(); q.setFromUnitVectors(up, d.normalize()); M.compose(A.add(B).multiplyScalar(.5), q, new THREE.Vector3(r, l, r)); im.setMatrixAt(i, M); }); im.castShadow = true; im.receiveShadow = true; im.frustumCulled = false; p.add(im); return im;
}
export const COP = [['#f2a86e', 0], ['#cf8653', .35], ['#96694a', .6], ['#86b096', .8], ['#84c2b0', 1]];
export function copper(k, out = new THREE.Color()) { for (let i = 1; i < COP.length; i++) if (k <= COP[i][1]) return out.set(COP[i - 1][0]).lerp(new THREE.Color(COP[i][0]), (k - COP[i - 1][1]) / (COP[i][1] - COP[i - 1][1])); return out.set(COP[COP.length - 1][0]); }

export function headParts(g, m, dark, opt = {}) { // origen: base del cuello
  if (!opt.egypt) { const H = grp(g, 0, .72, .04); add(H, GH, m, 0, 0, 0); diadem(H, m, dark); paint(H); return H; }
  cyl(g, m, .27, .34, .55, 0, .15, 0); const H = grp(g, 0, .72, .04);
  sph(H, m, .44, 0, 0, 0, { s: [.94, 1.24, .98], seg: 30 }); sph(H, m, .3, 0, -.32, .13, { s: [.95, .7, .9], seg: 22 });
  // rasgos
  const nose = add(H, new THREE.ConeGeometry(.075, .3, 5), m, 0, .02, .45, { rx: -.16 }); sph(H, m, .055, 0, -.105, .47, { s: [1.2, .7, .9] });
  for (const s of [-1, 1]) { box(H, m, .2, .045, .1, s * .16, .175, .4, { rad: .02, rz: s * -.07, ry: s * .3 }); sph(H, dark, .085, s * .16, .085, .375, { s: [1.2, .62, .5] }); sph(H, m, .068, s * .16, .083, .392, { s: [1.1, .72, .55] }); sph(H, dark, .024, s * .155, .08, .432, { s: [1, 1, .5] }); sph(H, m, .19, s * .17, -.1, .19, { s: [.9, .9, .95] }); }
  box(H, m, .2, .045, .06, 0, -.225, .425, { rad: .02 }); box(H, m, .17, .05, .06, 0, -.272, .418, { rad: .022 }); box(H, dark, .17, .014, .06, 0, -.247, .43, { rad: .006 }); sph(H, m, .12, 0, -.4, .28);
  if (opt.egypt) { // pañuelo y diadema sencilla
    sph(H, m, .5, 0, .06, -.07, { s: [1, 1.2, 1], seg: 26 }); for (const s of [-1, 1]) box(H, m, .2, .85, .26, s * .42, -.35, -.02, { rad: .06, rz: s * .1 }); add(H, new THREE.TorusGeometry(.46, .05, 8, 28), m, 0, .26, .0, { rx: 1.45 });
  } else {
    // pelo ondulado
    for (let k = 0; k < 2; k++) for (let i = 0; i < 9; i++) { const a = -1.35 + i * .3375, r = .43 + k * .02; sph(H, m, .1, Math.sin(a) * r, .33 - Math.abs(a) * .16 - k * .1, Math.cos(a) * r * .95 - .02, { s: [1, .75, .8], seg: 12 }); }
    sph(H, m, .47, 0, .08, -.09, { s: [.96, 1.12, .95], seg: 26 }); for (const s of [-1, 1]) sph(H, m, .15, s * .4, -.02, .02, { s: [.55, 1.2, .9] }); sph(H, m, .22, 0, -.12, -.48); for (const s of [-1, 1]) cap(H, m, .06, .5, s * .3, -.45, -.12, { rz: s * .2 });
    // diadema con ventanas y 7 rayos
    const D = grp(H, 0, .43, .0); D.rotation.x = -.18; add(D, new THREE.CylinderGeometry(.56, .5, .22, 36, 1, true, -1.75, 3.5), m, 0, .02, -.02).material = m; add(D, new THREE.CylinderGeometry(.54, .54, .02, 36), m, 0, .02, -.02); add(D, new THREE.TorusGeometry(.555, .028, 8, 40, 3.5), m, 0, .13, -.02, { rx: 1.5708, rz: -.18 }); add(D, new THREE.TorusGeometry(.505, .028, 8, 40, 3.5), m, 0, -.09, -.02, { rx: 1.5708, rz: -.18 });
    for (let i = 0; i < 13; i++) { const a = -1.32 + i * .22; const w = box(D, dark, .075, .1, .03, Math.sin(a) * .54, .02, Math.cos(a) * .54 - .02, { rad: .008 }); w.rotation.y = a; }
    const rays = grp(D, 0, .1, -.05); H.userData.rays = rays; for (let i = 0; i < 7; i++) { const a = (i - 3) * .42; const r = grp(rays); r.rotation.y = a * .96; const c = add(r, new THREE.ConeGeometry(.075, .98, 4), m, 0, .36, .84); c.rotation.set(1.02, 0, 0); c.scale.set(1, 1, .55); }
  } return H;
}
export function armParts(g, m, gold, dark, fr) { // origen: hombro. brazo hacia +y
  const A = grp(g); add(A, GA, m, 0, 0, 0); const T = grp(A, .02, 1.78, .03);
  add(T, new THREE.CylinderGeometry(.125, .07, .95, 16), m, 0, .28, 0); sph(T, m, .085, 0, -.22, 0); add(T, new THREE.TorusGeometry(.12, .025, 8, 20), m, 0, .62, 0, { rx: 1.5708 }); add(T, new THREE.CylinderGeometry(.27, .12, .24, 24), m, 0, .84, 0); cyl(T, m, .45, .34, .07, 0, .99, 0); cyl(T, m, .49, .49, .035, 0, 1.04, 0); for (const y of [1.13, 1.22]) add(T, new THREE.TorusGeometry(.47, .012, 6, 32), m, 0, y, 0, { rx: 1.5708 }); for (let i = 0; i < 20; i++) { const a = i * .31416; cyl(T, m, .009, .009, .19, Math.cos(a) * .47, 1.135, Math.sin(a) * .47, { seg: 5 }); } add(T, new THREE.CylinderGeometry(.24, .17, .16, 20), m, 0, 1.12, 0);
  const F = grp(T, 0, 1.18, 0); flame(F, gold); if (m.vertexColors) paint(A);
  return { A, T, F };
}
export function makeLady(par, o = {}) {
  const root = grp(par), skin = skinMat(), dark = std({ color: '#2d1d14', side: THREE.DoubleSide }), gold = std({ color: '#ffc83d', emissive: '#a86400', emissiveIntensity: .5 }), iron = std({ color: '#8b3a2a' }), iron2 = std({ color: '#c9583c' });
  const pS = new THREE.Plane(new THREE.Vector3(0, -1, 0), 1e4), pF = new THREE.Plane(new THREE.Vector3(0, -1, 0), 1e4); skin.clippingPlanes = dark.clippingPlanes = gold.clippingPlanes = [pS]; iron.clippingPlanes = iron2.clippingPlanes = [pF]; [skin, dark, gold, iron, iron2].forEach(m => m.clipShadows = true);
  const Sk = grp(root);
  if (o.egypt) add(Sk, surf(0, 6.25, 0, (t, h) => .07 * sharpS(15 * t + Math.sin(h * .9) * .7) * cl(1.2 - h / 6.5, .25, 1)), skin); else { add(Sk, GB, skin, 0, 0, 0); add(Sk, GF, skin, .42, .02, .98, { ry: .16 }); add(Sk, GR, skin, -.42, .25, -.80, { rx: .38, ry: 0 }); }
  const N = grp(Sk, 0, 6.2, 0); const headG = headParts(N, skin, dark, o);
  const SH = grp(Sk, -.78, 5.62, 0), arm = armParts(SH, skin, gold, dark);
  if (o.egypt) { arm.F.visible = false; const l = grp(arm.T, 0, 1.2, 0); box(l, skin, .4, .06, .4, 0, 0, 0); box(l, gold, .3, .42, .3, 0, .24, 0); box(l, skin, .42, .06, .42, 0, .48, 0); add(l, new THREE.ConeGeometry(.28, .26, 4), skin, 0, .62, 0, { ry: .785 }); }
  // brazo izquierdo y tablilla
  if (o.egypt) { sph(Sk, skin, .34, .78, 5.6, 0); cap(Sk, skin, .25, .75, .98, 5.05, .08, { rz: .16, rx: -.1 }); cap(Sk, skin, .19, .6, .92, 4.55, .5, { rx: 1.4, rz: .12 }); sph(Sk, skin, .17, .82, 4.45, .9); }
  const tab = grp(Sk, .90, 5.12, 1.02), chainH = grp(Sk, .85, 4.35, .95); tab.rotation.set(-.10, .16, -.10); box(tab, skin, .88, 1.5, .15, 0, 0, 0, { rad: .03 }); const pl = std({ transparent: true, clippingPlanes: [pS], map: tex(256, 420, (g, w, h) => { g.clearRect(0, 0, w, h); g.fillStyle = 'rgba(30,18,10,.85)'; g.font = '700 46px Georgia'; g.textAlign = 'center'; ['JULY', 'IV', 'MDCC', 'LXXVI'].forEach((s, i) => g.fillText(s, w / 2, 110 + i * 72)); }) }); add(tab, new THREE.PlaneGeometry(.8, 1.4), pl, 0, 0, .082, { cast: false });
  // cadena
  const link = (p, x, y, z, rx, ry, rz, s = 1) => { const l = add(p, new THREE.TorusGeometry(.13 * s, .042 * s, 8, 16), skin, x, y, z); l.scale.set(1, 1.5, 1); l.rotation.set(rx, ry, rz); return l; };
  for (let i = 0; i < 6; i++) link(chainH, 0, -.1 - i * .27, 0, 0, i % 2 * 1.57, 0); chainH.visible = false;
  const CH = grp(Sk, 0, 0, 0); for (let i = 0; i < 5; i++) link(CH, -.95 + i * .27, .1, 1.18 + Math.sin(i * 1.4) * .12, 1.57, 0, 1.57 + (i % 2) * .5, 1.05); for (let i = 0; i < 4; i++) link(CH, .78 + i * .25, .1, 1.05 - i * .16, 1.57, 0, 1.2 + (i % 2) * .5, 1.05); add(CH, new THREE.TorusGeometry(.17, .05, 10, 24, 4.7), skin, .84, .13, 1.24, { rx: 1.25, rz: 2.2 }); CH.visible = !o.egypt;
  cyl(Sk, skin, 1.72, 1.78, .12, 0, -.04, 0, { seg: 36 });
  paint(Sk);
  // ---- esqueleto de hierro ----
  const Fr = grp(root); { const L = [], L2 = [], c = (y, i) => { const k = y / 6.3, x = lerp(.52, .26, k), z = lerp(.42, .22, k); return [(i & 1 ? 1 : -1) * x, y, (i & 2 ? 1 : -1) * z]; }; const pr = [[0, 1], [1, 3], [3, 2], [2, 0]]; for (let i = 0; i < 4; i++) L.push([c(0, i), c(6.3, i), .042]); for (let j = 0; j < 9; j++) { const a = j * .7, b = a + .7; for (const [p, q] of pr) { L.push([c(a, p), c(a, q), .024]); L.push([c(a, p), c(b, q), .017]); L.push([c(a, q), c(b, p), .017]); } }
    for (let j = 0; j < 13; j++) { const h = .25 + j * .46, [rx, rz] = rad(h), n = 20; for (let i = 0; i < n; i++) { const a = i / n * 6.2832, b = (i + 1) / n * 6.2832, A = [Math.cos(a) * rx * .93, h, Math.sin(a) * rz * .93], B = [Math.cos(b) * rx * .93, h, Math.sin(b) * rz * .93]; L2.push([A, B, .013]); if (i % 2 === j % 2) L2.push([A, [Math.cos(a) * .38, h, Math.sin(a) * .3], .012]); if (j < 12 && i % 2 === 0) { const h2 = h + .46, [r2, z2] = rad(h2); L2.push([A, [Math.cos(a) * r2 * .93, h2, Math.sin(a) * z2 * .93], .011]); } } }
    beams(Fr, iron, L); beams(Fr, iron2, L2); }
  const FA = grp(Fr, -.78, 5.62, 0); { const L = []; for (let i = 0; i < 4; i++) { const x = (i & 1 ? 1 : -1), z = (i & 2 ? 1 : -1); L.push([[x * .2, -.3, z * .2], [x * .08, 2.9, z * .08], .03]); } for (let j = 0; j < 8; j++) { const y = -.3 + j * .4, k = j / 8, r = lerp(.2, .08, k), r2 = lerp(.2, .08, (j + 1) / 8); for (const [a, b] of [[[1, 1], [-1, 1]], [[-1, 1], [-1, -1]], [[-1, -1], [1, -1]], [[1, -1], [1, 1]]]) { L.push([[a[0] * r, y, a[1] * r], [b[0] * r, y, b[1] * r], .016]); L.push([[a[0] * r, y, a[1] * r], [b[0] * r2, y + .4, b[1] * r2], .013]); } } L.push([[.55, -.2, 0], [0, .2, 0], .035], [[.55, -.9, 0], [0, -.1, 0], .035]); beams(FA, iron, L); }
  // bandera sobre la cara
  const flag = grp(root, 0, 6.55, 0); { const G = new THREE.CylinderGeometry(.78, .95, 2.0, 40, 8, true, -1.5, 3.0); const p = G.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i), k = 1 + .05 * Math.sin(Math.atan2(x, z) * 14); p.setX(i, x * k); p.setZ(i, z * k); } G.computeVertexNormals(); const fm = std({ side: THREE.DoubleSide, map: tex(300, 100, (g, w, h) => { ['#2340a0', '#f6f4ee', '#d8283a'].forEach((c, i) => { g.fillStyle = c; g.fillRect(i * w / 3, 0, w / 3 + 1, h); }); }) }); add(flag, G, fm, 0, 0, .08); }
  // láminas volando durante el montaje
  const plates = new THREE.InstancedMesh(new THREE.BoxGeometry(.42, .5, .03), std({ color: '#d98a55', }), 14); plates.castShadow = true; plates.frustumCulled = false; root.add(plates);
  const glow = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex(256, 256, (g, w) => { const q = g.createRadialGradient(w / 2, w / 2, 0, w / 2, w / 2, w / 2); q.addColorStop(0, 'rgba(255,232,170,1)'); q.addColorStop(.18, 'rgba(255,205,110,.55)'); q.addColorStop(.5, 'rgba(255,170,60,.16)'); q.addColorStop(1, 'rgba(255,150,40,0)'); g.clearRect(0, 0, w, w); g.fillStyle = q; g.fillRect(0, 0, w, w); }), blending: THREE.AdditiveBlending, transparent: true, depthWrite: false, fog: false })); glow.position.set(0, 1.6, .3); arm.T.add(glow);
  const O = { root, skin, gold, headG, N, SH, arm, tab, chainH, CH, flag, plates };
  // estado: {x,y,z,s,ry, skinL(0-10), frameL(0-10), color(0-1), flag(0 puesto..1 caído, undefined=sin), tilt, thick, plates, xray, chainHand, glow}
  O.set = (q, t) => {
    root.visible = true; const s = q.s ?? 3.85, y = q.y ?? 0; root.position.set(q.x ?? 0, y, q.z ?? 0); root.scale.setScalar(s); root.rotation.set(q.rx ?? 0, q.ry ?? 0, q.rz ?? 0);
    pS.constant = y + (q.skinL ?? 99) * s; pF.constant = y + (q.frameL ?? 99) * s; Sk.visible = (q.skinL ?? 99) > 0; Fr.visible = q.frameL !== undefined && q.frameL > 0;
    copper(q.color ?? 0, skin.color); if (q.tint) skin.color.set(q.tint); skin.transparent = !!q.xray; skin.opacity = q.xray ?? 1; skin.depthWrite = !q.xray; tab.visible = !q.chainHand && !o.egypt; chainH.visible = !!q.chainHand; CH.visible = !o.egypt && !q.noChain; plates.visible = false;
    const ti = q.tilt ?? .13, th = q.thick ?? 1; SH.rotation.z = ti; FA.rotation.z = q.ftilt ?? ti; arm.A.scale.set(th, 1, th); arm.T.scale.set(1 / th, 1, 1 / th); N.position.x = q.headX ?? 0; N.rotation.set(q.nod ?? 0, q.look ?? 0, 0);
    flag.visible = false; if (flag.visible) { const k = q.flag; flag.position.set(k * .5, 6.55 - k * k * 7, k * 1.4); flag.rotation.set(k * 1.1, 0, k * .5); flag.scale.set(1 + Math.sin(t * 3) * .015, 1, 1 + Math.sin(t * 4.1) * .03); }
    glow.visible = !!q.glow; if (q.glow) glow.scale.setScalar(q.glow * 2.6 * (1 + Math.sin(t * 7) * .06)); gold.emissiveIntensity = q.glow ? 1.2 : .45;
    if (q.plates) { plates.visible = true; const M = new THREE.Matrix4(), E = new THREE.Euler(), Q = new THREE.Quaternion(); for (let i = 0; i < 14; i++) { const ph = (t * .55 + i / 14) % 1, a = i * 2.4, h = Math.min((q.skinL ?? 0) + .2, 6), [rx] = rad(h), r = lerp(rx + 2.6, rx, ease(ph)); E.set(ph * 5 * (1 - ph), -a + 1.57, (1 - ph) * 3); M.compose(new THREE.Vector3(Math.cos(a) * r, lerp(h - 2 - (i % 3), h, ease(ph)), Math.sin(a) * r * .85), Q.setFromEuler(E), new THREE.Vector3(1, 1, 1).multiplyScalar(Math.min(1, ph * 5))); plates.setMatrixAt(i, M); } plates.instanceMatrix.needsUpdate = true; }
  }; root.visible = false; return O;
}
// piezas sueltas a tamaño real en el mundo de los personajes
export function makeHead(par) { const root = grp(par), g = grp(root), m = skinMat(), dark = std({ color: '#2d1d14' }); headParts(g, m, dark); lathe2(g, m); paint(g); root.visible = false; return { root, g, m }; }
function lathe2(g, m) { if (m.vertexColors) return; add(g, surf(5.35, 6.25, 0, (t, h) => .06 * sharpS(12 * t), 90, 14).translate(0, -6.2, 0), m); }
export function makeArm(par) { const root = grp(par), g = grp(root), m = skinMat(), gold = std({ color: '#ffc83d', emissive: '#a86400', emissiveIntensity: .5 }); const a = armParts(g, m, gold, m); root.visible = false; return { root, g, m, ...a }; }
