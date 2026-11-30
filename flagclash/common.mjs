import fs from 'fs';
import { Resvg } from '@resvg/resvg-js';

export const W = 1080, H = 1920, FPS = 30;
export const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const lerp = (a, b, k) => a + (b - a) * k;
export const ease = x => x < 0.5 ? 2 * x * x : 1 - Math.pow(-2 * x + 2, 2) / 2;
export const easeOut = x => 1 - Math.pow(1 - x, 3);
export const easeOutBack = x => { const c = 1.7; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };
export const f1 = v => (+v).toFixed(1);

// Banderas simplificadas dentro de un círculo de radio r centrado en (0,0)
const R = 50; // se dibujan a r=50 y se escalan
const hs = (cols) => cols.map((c, i) => `<rect x="-50" y="${-50 + i * 100 / cols.length}" width="100" height="${100 / cols.length + 0.5}" fill="${c}"/>`).join('');
const vs = (cols) => cols.map((c, i) => `<rect x="${-50 + i * 100 / cols.length}" y="-50" width="${100 / cols.length + 0.5}" height="100" fill="${c}"/>`).join('');
const UJ = `<rect x="-50" y="-50" width="50" height="50" fill="#012169"/><path d="M-50,-50 L0,0 M0,-50 L-50,0" stroke="#fff" stroke-width="10"/><path d="M-50,-50 L0,0 M0,-50 L-50,0" stroke="#c8102e" stroke-width="3"/><path d="M-25,-50 V0 M-50,-25 H0" stroke="#fff" stroke-width="14"/><path d="M-25,-50 V0 M-50,-25 H0" stroke="#c8102e" stroke-width="8"/>`;
const star = (cx, cy, r, fill) => { let p = ''; for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, rr = i % 2 ? r * 0.42 : r; p += `${i ? 'L' : 'M'}${f1(cx + Math.cos(a) * rr)},${f1(cy + Math.sin(a) * rr)}`; } return `<path d="${p}Z" fill="${fill}"/>`; };
export const FLAGS = {
  us: (() => { let s = ''; for (let i = 0; i < 13; i++) s += `<rect x="-50" y="${-50 + i * 100 / 13}" width="100" height="${100 / 13 + 0.3}" fill="${i % 2 ? '#fff' : '#b22234'}"/>`; s += `<rect x="-50" y="-50" width="50" height="${700 / 13}" fill="#3c3b6e"/>`; for (let r = 0; r < 4; r++) for (let c = 0; c < 4; c++) s += `<circle cx="${-44 + c * 12 + (r % 2) * 6}" cy="${-44 + r * 12}" r="2.2" fill="#fff"/>`; return s; })(),
  cn: `<rect x="-50" y="-50" width="100" height="100" fill="#de2910"/>${star(-22, -18, 16, '#ffde00')}${star(2, -36, 5, '#ffde00')}${star(10, -24, 5, '#ffde00')}${star(10, -8, 5, '#ffde00')}${star(2, 4, 5, '#ffde00')}`,
  ru: hs(['#ffffff', '#0039a6', '#d52b1e']),
  de: hs(['#000000', '#dd0000', '#ffce00']),
  in: hs(['#ff9933', '#ffffff', '#138808']) + `<circle r="11" fill="none" stroke="#000080" stroke-width="2.5"/><circle r="2.5" fill="#000080"/>`,
  gb: `<rect x="-50" y="-50" width="100" height="100" fill="#012169"/><path d="M-50,-50 L50,50 M50,-50 L-50,50" stroke="#fff" stroke-width="18"/><path d="M-50,-50 L50,50 M50,-50 L-50,50" stroke="#c8102e" stroke-width="6"/><path d="M0,-50 V50 M-50,0 H50" stroke="#fff" stroke-width="26"/><path d="M0,-50 V50 M-50,0 H50" stroke="#c8102e" stroke-width="15"/>`,
  ua: hs(['#0057b7', '#ffd700']),
  sa: `<rect x="-50" y="-50" width="100" height="100" fill="#006c35"/><path d="M-26,-12 q8,-8 14,0 q6,-8 12,0 q6,-8 12,0 q6,-8 14,0" stroke="#fff" stroke-width="5" fill="none"/><path d="M-30,14 H28 l6,-4" stroke="#fff" stroke-width="5" fill="none" stroke-linecap="round"/>`,
  fr: vs(['#0055a4', '#ffffff', '#ef4135']),
  jp: `<rect x="-50" y="-50" width="100" height="100" fill="#fff"/><circle r="22" fill="#bc002d"/>`,
  es: hs(['#c60b1e', '#ffc400', '#ffc400', '#c60b1e']),
  mx: vs(['#006847', '#ffffff', '#ce1126']) + `<circle r="9" fill="#8a5a2b"/>`,
  ar: hs(['#74acdf', '#ffffff', '#74acdf']) + `<circle r="9" fill="#f6b40e"/>`,
  co: `<rect x="-50" y="-50" width="100" height="50" fill="#fcd116"/><rect x="-50" y="0" width="100" height="25" fill="#003893"/><rect x="-50" y="25" width="100" height="25" fill="#ce1126"/>`,
  it: vs(['#009246', '#ffffff', '#ce2b37']),
  br: `<rect x="-50" y="-50" width="100" height="100" fill="#009c3b"/><path d="M0,-38 L44,0 L0,38 L-44,0 Z" fill="#ffdf00"/><circle r="19" fill="#002776"/>`,
  pt: `<rect x="-50" y="-50" width="40" height="100" fill="#006600"/><rect x="-10" y="-50" width="60" height="100" fill="#ff0000"/><circle cx="-10" r="16" fill="#ffcc00" stroke="#fff" stroke-width="2"/>`,
  nl: hs(['#ae1c28', '#ffffff', '#21468b']),
  be: vs(['#000000', '#fdda24', '#ef3340']),
  ch: `<rect x="-50" y="-50" width="100" height="100" fill="#da291c"/><rect x="-8" y="-28" width="16" height="56" fill="#fff"/><rect x="-28" y="-8" width="56" height="16" fill="#fff"/>`,
  se: `<rect x="-50" y="-50" width="100" height="100" fill="#006aa7"/><rect x="-22" y="-50" width="16" height="100" fill="#fecc00"/><rect x="-50" y="-8" width="100" height="16" fill="#fecc00"/>`,
  no: `<rect x="-50" y="-50" width="100" height="100" fill="#ba0c2f"/><rect x="-26" y="-50" width="24" height="100" fill="#fff"/><rect x="-50" y="-12" width="100" height="24" fill="#fff"/><rect x="-20" y="-50" width="12" height="100" fill="#00205b"/><rect x="-50" y="-6" width="100" height="12" fill="#00205b"/>`,
  dk: `<rect x="-50" y="-50" width="100" height="100" fill="#c8102e"/><rect x="-22" y="-50" width="14" height="100" fill="#fff"/><rect x="-50" y="-7" width="100" height="14" fill="#fff"/>`,
  pl: hs(['#ffffff', '#dc143c']),
  gr: (() => { let s = ''; for (let i = 0; i < 9; i++) s += `<rect x="-50" y="${-50 + i * 100 / 9}" width="100" height="${100 / 9 + 0.3}" fill="${i % 2 ? '#fff' : '#0d5eaf'}"/>`; return s + `<rect x="-50" y="-50" width="50" height="${500 / 9}" fill="#0d5eaf"/><rect x="-29" y="-50" width="8" height="${500 / 9}" fill="#fff"/><rect x="-50" y="-26" width="50" height="8" fill="#fff"/>`; })(),
  tr: `<rect x="-50" y="-50" width="100" height="100" fill="#e30a17"/><circle cx="-8" r="22" fill="#fff"/><circle cx="-1" r="18" fill="#e30a17"/>${star(20, 0, 10, '#fff')}`,
  ma: `<rect x="-50" y="-50" width="100" height="100" fill="#c1272d"/><path d="M0,-22 L13,18 L-21,-7 L21,-7 L-13,18 Z" fill="none" stroke="#006233" stroke-width="4" stroke-linejoin="round"/>`,
  ca: `<rect x="-50" y="-50" width="100" height="100" fill="#fff"/><rect x="-50" y="-50" width="26" height="100" fill="#d80621"/><rect x="24" y="-50" width="26" height="100" fill="#d80621"/><path d="M0,-22 L5,-10 L13,-14 L10,2 L17,0 L14,8 L4,10 L2,22 L-2,22 L-4,10 L-14,8 L-17,0 L-10,2 L-13,-14 L-5,-10 Z" fill="#d80621"/>`,
  kr: `<rect x="-50" y="-50" width="100" height="100" fill="#fff"/><path d="M-18,0 A18,18 0 0 1 18,0 Z" fill="#cd2e3a" transform="rotate(-30)"/><path d="M-18,0 A18,18 0 0 0 18,0 Z" fill="#0047a0" transform="rotate(-30)"/><g stroke="#000" stroke-width="4"><path d="M-40,-24 l10,-10 M-36,-20 l10,-10 M30,24 l10,-10 M34,28 l10,-10 M-40,24 l10,10 M-36,20 l10,10 M30,-24 l10,10 M34,-28 l10,10"/></g>`,
  cl: `<rect x="-50" y="-50" width="100" height="50" fill="#fff"/><rect x="-50" y="0" width="100" height="50" fill="#d52b1e"/><rect x="-50" y="-50" width="40" height="50" fill="#0039a6"/>${star(-30, -25, 12, '#fff')}`,
  pe: vs(['#d91023', '#ffffff', '#d91023']),
  ve: hs(['#ffcc00', '#00247d', '#cf142b']) + [0,1,2,3,4,5,6,7].map(i => { const a = Math.PI * (1.15 + i * 0.1); return `<circle cx="${f1(Math.cos(a) * 20)}" cy="${f1(8 + Math.sin(a) * 20)}" r="2.6" fill="#fff"/>`; }).join(''),
  ec: `<rect x="-50" y="-50" width="100" height="50" fill="#ffdd00"/><rect x="-50" y="0" width="100" height="25" fill="#034ea2"/><rect x="-50" y="25" width="100" height="25" fill="#ed1c24"/><circle cy="-2" r="10" fill="#7a5c2e" stroke="#fff" stroke-width="2"/>`,
  uy: (() => { let s = ''; for (let i = 0; i < 9; i++) s += `<rect x="-50" y="${-50 + i * 100 / 9}" width="100" height="${100 / 9 + 0.3}" fill="${i % 2 ? '#0038a8' : '#fff'}"/>`; return s + `<rect x="-50" y="-50" width="46" height="${500 / 9}" fill="#fff"/><circle cx="-27" cy="-23" r="11" fill="#fcd116" stroke="#7b3f00" stroke-width="1.5"/>`; })(),
  bo: hs(['#d52b1e', '#f9e300', '#007934']),
  py: hs(['#d52b1e', '#ffffff', '#0038a8']) + `<circle r="9" fill="none" stroke="#2e7d32" stroke-width="3"/>`,
  cr: `<rect x="-50" y="-50" width="100" height="100" fill="#002b7f"/><rect x="-50" y="-33" width="100" height="66" fill="#fff"/><rect x="-50" y="-17" width="100" height="34" fill="#ce1126"/>`,
  hn: hs(['#0073cf', '#ffffff', '#0073cf']) + [[-14,-6],[14,-6],[0,0],[-14,6],[14,6]].map(([x,y]) => star(x, y, 4, '#0073cf')).join(''),
  sv: hs(['#0047ab', '#ffffff', '#0047ab']) + `<circle r="8" fill="none" stroke="#c9a227" stroke-width="3"/>`,
  pa: `<rect x="-50" y="-50" width="100" height="100" fill="#fff"/><rect x="0" y="-50" width="50" height="50" fill="#da121a"/><rect x="-50" y="0" width="50" height="50" fill="#072357"/>${star(-25, -25, 11, '#072357')}${star(25, 25, 11, '#da121a')}`,
  jm: `<rect x="-50" y="-50" width="100" height="100" fill="#009b3a"/><path d="M-50,-50 L0,0 L-50,50 Z M50,-50 L0,0 L50,50 Z" fill="#000"/><path d="M-50,-50 L50,50 M50,-50 L-50,50" stroke="#fed100" stroke-width="16"/>`,
  gh: hs(['#ce1126', '#fcd116', '#006b3f']) + star(0, 0, 13, '#000'),
  au: `<rect x="-50" y="-50" width="100" height="100" fill="#012169"/>${UJ}${star(-25, 25, 14, '#fff')}${star(25, -28, 7, '#fff')}${star(10, 0, 7, '#fff')}${star(36, 0, 6, '#fff')}${star(25, 30, 7, '#fff')}`,
  nz: `<rect x="-50" y="-50" width="100" height="100" fill="#012169"/>${UJ}${star(25, -28, 9, '#fff')}${star(25, -28, 6, '#c8102e')}${star(10, 0, 9, '#fff')}${star(10, 0, 6, '#c8102e')}${star(36, -4, 8, '#fff')}${star(36, -4, 5, '#c8102e')}${star(25, 30, 9, '#fff')}${star(25, 30, 6, '#c8102e')}`,
  ph: `<rect x="-50" y="-50" width="100" height="50" fill="#0038a8"/><rect x="-50" y="0" width="100" height="50" fill="#ce1126"/><path d="M-50,-50 L20,0 L-50,50 Z" fill="#fff"/><circle cx="-22" cy="0" r="10" fill="#fcd116"/>${star(-42, -32, 5, '#fcd116')}${star(-42, 32, 5, '#fcd116')}${star(4, 0, 5, '#fcd116')}`,
  ng: vs(['#008751', '#ffffff', '#008751']),
  pk: `<rect x="-50" y="-50" width="100" height="100" fill="#01411c"/><rect x="-50" y="-50" width="25" height="100" fill="#fff"/><circle cx="12" cy="0" r="22" fill="#fff"/><circle cx="20" cy="-6" r="19" fill="#01411c"/>${star(26, -14, 7, '#fff')}`,
  za: `<rect x="-50" y="-50" width="100" height="50" fill="#e03c31"/><rect x="-50" y="0" width="100" height="50" fill="#001489"/><path d="M-50,-50 L0,0 L-50,50" fill="none" stroke="#fff" stroke-width="34"/><path d="M0,0 H50" stroke="#fff" stroke-width="34"/><path d="M-50,-50 L0,0 L-50,50" fill="none" stroke="#007749" stroke-width="20"/><path d="M0,0 H50" stroke="#007749" stroke-width="20"/><path d="M-50,-30 L-20,0 L-50,30 Z" fill="#000" stroke="#ffb612" stroke-width="6"/>`,
  ie: vs(['#169b62', '#ffffff', '#ff883e']),
  ke: `<rect x="-50" y="-50" width="100" height="30" fill="#000"/><rect x="-50" y="-20" width="100" height="40" fill="#fff"/><rect x="-50" y="-14" width="100" height="28" fill="#bb0000"/><rect x="-50" y="20" width="100" height="30" fill="#006600"/><ellipse rx="10" ry="22" fill="#bb0000" stroke="#000" stroke-width="3"/><ellipse rx="4" ry="18" fill="#000"/>`,
  do: `<rect x="-50" y="-50" width="50" height="50" fill="#002d62"/><rect x="0" y="-50" width="50" height="50" fill="#ce1126"/><rect x="-50" y="0" width="50" height="50" fill="#ce1126"/><rect x="0" y="0" width="50" height="50" fill="#002d62"/><rect x="-7" y="-50" width="14" height="100" fill="#fff"/><rect x="-50" y="-7" width="100" height="14" fill="#fff"/><circle r="8" fill="#fff" stroke="#006300" stroke-width="2"/>`,
  cu: `${[0,1,2,3,4].map(i => `<rect x="-50" y="${-50 + i * 20}" width="100" height="20.5" fill="${i % 2 ? '#fff' : '#002a8f'}"/>`).join('')}<path d="M-50,-50 L20,0 L-50,50 Z" fill="#cf142b"/>${star(-28, 0, 12, '#fff')}`,
  gt: vs(['#4997d0', '#ffffff', '#4997d0']) + `<circle r="11" fill="none" stroke="#2e7d32" stroke-width="4"/><circle r="4" fill="#4997d0"/>`,
};
let fid = 0;
export function flagCircle(code, r, stroke = '#111', sw = 4) {
  const id = 'fc' + (fid++);
  return `<clipPath id="${id}"><circle r="50"/></clipPath><g transform="scale(${f1(r / R * 100) / 100})"><g clip-path="url(#${id})">${FLAGS[code]}</g><circle r="50" fill="none" stroke="${stroke}" stroke-width="${f1(sw * R / r)}"/></g>`;
}

export function renderAll(dir, n, frameFn, opts = {}) {
  fs.mkdirSync(dir, { recursive: true });
  const s = +(process.env.START || 0), e = +(process.env.END || n);
  for (let f = 0; f < n; f++) {
    fid = 0;
    const svg = frameFn(f / FPS, f);
    if (f < s || f >= e || svg === null) continue;
    fs.writeFileSync(`${dir}/f${String(f).padStart(4, '0')}.png`, new Resvg(svg, { font: { loadSystemFonts: true, defaultFontFamily: 'Poppins' }, ...opts }).render().asPng());
  }
}

export const COUNTRIES32 = [['es','España'],['mx','México'],['ar','Argentina'],['co','Colombia'],['cl','Chile'],['pe','Perú'],['ve','Venezuela'],['ec','Ecuador'],['uy','Uruguay'],['br','Brasil'],['pt','Portugal'],['fr','Francia'],['it','Italia'],['de','Alemania'],['gb','Reino Unido'],['nl','P. Bajos'],['be','Bélgica'],['ch','Suiza'],['se','Suecia'],['no','Noruega'],['pl','Polonia'],['gr','Grecia'],['tr','Turquía'],['ma','Marruecos'],['us','EE.UU.'],['ca','Canadá'],['jp','Japón'],['kr','Corea del Sur'],['cn','China'],['in','India'],['ru','Rusia'],['ua','Ucrania']];
// color dominante de cada bandera (para chispas y estelas)
export const MAINCOL = { es:'#ffc400', mx:'#006847', ar:'#74acdf', co:'#fcd116', cl:'#d52b1e', pe:'#d91023', ve:'#ffcc00', ec:'#ffdd00', uy:'#0038a8', br:'#009c3b', pt:'#ff0000', fr:'#0055a4', it:'#009246', de:'#ffce00', gb:'#c8102e', nl:'#ae1c28', be:'#fdda24', ch:'#da291c', se:'#fecc00', no:'#ba0c2f', pl:'#dc143c', gr:'#0d5eaf', tr:'#e30a17', ma:'#c1272d', us:'#3c3b6e', ca:'#d80621', jp:'#bc002d', kr:'#0047a0', cn:'#de2910', in:'#ff9933', ru:'#0039a6', ua:'#ffd700', au:'#012169', nz:'#012169', ph:'#0038a8', ng:'#008751', pk:'#01411c', za:'#007749', ie:'#169b62', ke:'#bb0000', do:'#002d62', cu:'#002a8f', gt:'#4997d0', bo:'#007934', py:'#d52b1e', cr:'#ce1126', hn:'#0073cf', sv:'#0047ab', pa:'#da121a', jm:'#009b3a', gh:'#006b3f' };
