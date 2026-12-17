import {clamp, lerp, ease, inv} from '../../lib/core';
import {Shot, Actor, C, still, walker, A, path, SIT, HOLD_L, HOLD_R, ARMS_UP, POINT_UP, CROSSED, HIPS, V3} from './kit';
import {L2W, faceTo, BOARD, CABIN, OFFICE, V2} from './map';
import {CROWD3} from './shotsA';

const D = () => 'day' as const, N = () => 'night' as const;
const MAY: V2 = [0, 0.4];
const MEET_POS: Record<string, V2> = {ROSA: [-2.2, 3.4], TIM: [2.0, 3.6], TOM: [3.1, 3.1], BRAM: [-3.5, 2.4], YOU: [-0.6, 4.3], HER: [0.6, 4.6], x1: [-4.6, 4.8], x2: [4.4, 4.6], x3: [-1.9, 5.9], x4: [1.9, 6.2], x5: [-3.6, 6.6], x6: [3.6, 7.0], DOG: [-0.2, 5.6]};
const meet = (f: number, angry = false): Actor[] => [A('MAYOR', MAY, 0, {expr: angry ? 'angry' : 'smug', mouthOpen: angry ? Math.abs(Math.sin(f / 3)) : undefined, ...(f > 5612 && f < 5721 ? {armR: [-2.4, 0, -0.3], elbowR: -0.3} : {})}, {y: 0.5, noObst: true}),
  ...Object.entries(MEET_POS).map(([id, p], i) => A(id, p, faceTo(p, MAY), {expr: angry ? (i % 2 ? 'angry' : 'surprised') : 'neutral', mouthOpen: angry ? Math.abs(Math.sin(f / (2.6 + i * 0.3) + i)) * 0.8 : undefined, ...(angry && i % 3 === 0 ? ARMS_UP : {})}, id === 'DOG' ? {r: 0.4} : {}))];
// the boat
const BOAT_PTS: [number, number, number][] = [[6520, -22.4, 10], [6600, -25.2, 6.4], [6806, -37.6, 6.4], [6816, -37.3, 6.4]];
export const boat = (f: number) => { const m = path(f, BOAT_PTS, -Math.PI / 2); const rot = f < 6520 ? -Math.PI / 2 : (f >= 6806 ? -Math.PI / 2 : m.rot); return {c: m.p, rot}; };
const inBoat = (f: number, pose: Record<string, any> = {}): Actor[] => { const b = boat(f); const fw: V2 = [Math.sin(b.rot), Math.cos(b.rot)]; const row = f >= 6520 && f < 6806 ? Math.sin(f / 5) * 0.6 : 0;
  const bump = f >= 6806 && f < 6818 ? Math.sin((f - 6806) / 12 * Math.PI) * 0.12 : 0;
  return [A('YOU', [b.c[0] - fw[0] * 0.55, b.c[1] - fw[1] * 0.55], b.rot, {...SIT, armL: [-1.1 + row, 0, 0.3], armR: [-1.1 + row, 0, -0.3], hold: 'oar', holdL: 'oar', expr: 'grin', ...pose.YOU}, {y: -0.1 + bump, noObst: true}),
    A('HER', [b.c[0] + fw[0] * 0.6, b.c[1] + fw[1] * 0.6], b.rot, {...SIT, expr: 'neutral', ...pose.HER}, {y: -0.1 + bump, noObst: true})]; };
// the balloon (patchwork of Rosa's tablecloths)
export const balloon = (f: number): V3 => { const k = ease.inOut(inv(7508, 7927, f)); return [lerp(28, 29, k), 16.9 * k, lerp(17, -4, k)]; };
const inBalloon = (f: number, e1 = 'grin', e2 = 'wonder'): Actor[] => { const b = balloon(f); return [A('YOU', [b[0] - 0.42, b[2]], Math.PI * 0.9, {expr: e1, ...(f > 7560 ? POINT_UP : {})}, {y: b[1] + 0.15, noObst: true}), A('HER', [b[0] + 0.43, b[2]], Math.PI * 1.1, {expr: e2}, {y: b[1] + 0.15, noObst: true})]; };
// night-2 ring around you in the plaza (gap on the camera side)
const RING_IDS = ['HER', 'TIM', 'TOM', 'x2', 'x4', 'MAYOR', 'x6', 'x5', 'BRAM', 'x3', 'x1', 'ROSA'];
const YOU_N: V2 = [0, 3.6];
const ring = (f: number, herOut = 0): Actor[] => [A('YOU', YOU_N, 0, {expr: f > 10580 ? 'sad' : 'neutral', droop: f > 10580 ? 1 : 0, look: [0, f > 10590 ? -0.4 : 0]}),
  ...RING_IDS.map((id, i) => { const ang = (40 + i * (280 / (RING_IDS.length - 1))) * Math.PI / 180; let p: V2 = [YOU_N[0] + Math.sin(ang) * 2.3, YOU_N[1] + Math.cos(ang) * 2.3];
    if (id === 'HER' && herOut > 0) p = [lerp(p[0], 1.2, herOut), lerp(p[1], 4.6, herOut)];
    return A(id, p, faceTo(p, YOU_N), {expr: 'sad'}); }), A('DOG', [-2.6, 6.6], faceTo([-2.6, 6.6], YOU_N), {}, {r: 0.4})];
// day-3 work montage (continuous paths 11270-11831)
const work = (f: number): Actor[] => { const k = (a: number) => f / 14 + a;
  return [A('YOU', [-2.2, 1.6], Math.PI * 0.85, {expr: 'grin', armL: [-1.3, 0, 0.2], armR: [-1.3, 0, -0.2], ...(f > 11600 ? {hold: 'chalk'} : {})}), A('HER', [-1.1, 1.7], Math.PI * 1.1, {expr: 'happy', armL: [-1.0, 0, 0.2], armR: [-1.0, 0, -0.2]}),
    walker('TIM', f, [[11270, -7.6, 7.6], [11600, -3.0, 7.6], [11620, -3.0, 7.6], [11831, -6.0, 7.6]], {armL: [-1.4, 0, 0.3], armR: [-1.4, 0, -0.3], hold: 'hay', walk: k(0)}),
    walker('TOM', f, [[11270, 7.6, 7.6], [11600, 3.0, 7.6], [11620, 3.0, 7.6], [11831, 6.0, 7.6]], {armL: [-1.4, 0, 0.3], armR: [-1.4, 0, -0.3], hold: 'hay', walk: k(0.5)}),
    walker('ROSA', f, [[11270, -4, 9.6], [11831, 5, 9.6]], {expr: 'happy', armR: [-2.4, 0, -0.3]}), walker('x1', f, [[11270, -5.1, 9.6], [11831, 3.9, 9.6]], {hold: 'hay', armL: [-1.4, 0, 0.3], armR: [-1.4, 0, -0.3]}),
    walker('x2', f, [[11270, -6.2, 9.6], [11831, 2.8, 9.6]], {hold: 'hay', armL: [-1.4, 0, 0.3], armR: [-1.4, 0, -0.3]}),
    A('MAYOR', [4.2, 1.4], faceTo([4.2, 1.4], [0, 4.5]), {expr: f > 11500 && f < 11565 ? 'angry' : 'smug', armL: [-1.2, 0, 0.1], holdL: 'clipboard', ...(f > 11500 && f < 11565 ? {armR: [-2.4, 0, -0.3]} : {})}),
    walker('BRAM', f, [[11270, -4.4, 0.8], [11563, -4.4, 0.8], [11600, -3.3, 1.2]], {expr: 'happy', ...(f > 11590 && f < 11610 ? {armR: [-1.2, 0, -0.1], hold: 'chalk'} : {})}, faceTo([-3.3, 1.2], [-2.2, 1.6])),
    walker('DOG', f, [[11270, 1.0, 2.2], [11400, 2.6, 1.8], [11550, 1.0, 2.4], [11700, 2.6, 1.8], [11831, 0, 2.3]], {}, Math.PI, 8)].map((a) => a.id === 'DOG' ? {...a, r: 0.4} : a); };
const help = (f: number) => inv(11300, 11830, f);
const hover = (f: number) => f < 12588 ? 0 : 1;
export const cursorAt = (f: number): V3 => { if (f < 12207) return [0, 70, -8]; if (f < 12272) return [0, lerp(70, 26, ease.out(inv(12207, 12265, f))), lerp(-8, -6, inv(12207, 12265, f))];
  if (f < 12420) return [Math.sin((f - 12272) / 40) * 4, lerp(26, 22, inv(12272, 12420, f)), lerp(-6, 4, ease.inOut(inv(12272, 12400, f)))];
  if (f < 12588) return [lerp(0, 1.4, inv(12420, 12460, f)), lerp(22, 15.9, ease.inOut(inv(12420, 12460, f))), lerp(4, -12.4, ease.inOut(inv(12420, 12460, f)))];
  return [1.4, lerp(15.9, 12.9, ease.inOut(inv(12588, 12598, f))), -12.4]; };
const cheer = (f: number): Actor[] => CROWD3(f).map((a, i) => a.id === 'DOG' ? {...a, pose: {...a.pose}, y: Math.abs(Math.sin(f / 4)) * 0.3} : {...a, pose: {...a.pose, ...ARMS_UP, expr: 'grin', head: [0, 0, 0]}, y: Math.abs(Math.sin(f / 5 + i)) * 0.12});

export const SHOTS_B: Shot[] = [
  // ================= TOWN MEETING (day 2 morning) =================
  {id: 'e1', a: 5506, b: 5612, lt: () => ['day', 'sunrise', 0.4], cam: C([[5506, [0, 6.5, 15], [0, 1.2, 2.5], 44], [5612, [0, 4.6, 12.4], [0, 1.3, 2.6], 42]]), actors: (f) => meet(f)},
  {id: 'e2', a: 5612, b: 5721, lt: D, cam: still([0.3, 2.6, 2.6], [0, 2.1, 0.4], 42), actors: (f) => meet(f)},
  {id: 'e3', a: 5721, b: 5841, lt: D, cam: still([-2.2, 4.6, 9.0], [-2.2, 1.5, 3.4], 36), actors: (f) => meet(f).map((a) => a.id === 'ROSA' ? {...a, rot: faceTo(MEET_POS.ROSA, [-2.6, 10]), pose: {...a.pose, ...HIPS, expr: 'angry'}} : a)},
  {id: 'e4', a: 5841, b: 5926, lt: D, cam: still([1.6, 1.75, 1.5], [2.5, 1.35, 3.4], 40), actors: (f) => meet(f).map((a) => a.id === 'TIM' || a.id === 'TOM' ? {...a, pose: {...a.pose, expr: 'grin', ...POINT_UP}} : a)},
  {id: 'e5', a: 5926, b: 6020, lt: D, cam: still([-2.6, 1.75, 0.3], [-3.5, 1.4, 2.4], 40), actors: (f) => meet(f).map((a) => a.id === 'BRAM' ? {...a, pose: {...a.pose, ...ARMS_UP, expr: 'angry', lift: Math.abs(Math.sin(f / 4)) * 0.06}} : a)},
  {id: 'e6', a: 6020, b: 6118, lt: D, cam: C([[6020, [0, 3.8, 11.5], [0, 1.3, 3], 42], [6118, [0, 3.6, 10.6], [0, 1.4, 3], 40]]), actors: (f) => meet(f, true)},
  {id: 'e7', a: 6118, b: 6292, lt: D, cam: still([1.0, 1.7, 2.3], [0.6, 1.5, 4.6], 40),
    actors: (f) => meet(f, f < 6150).map((a) => a.id === 'HER' ? {...a, rot: f > 6160 ? faceTo(MEET_POS.HER, MEET_POS.YOU) : a.rot, pose: {expr: 'neutral', mouthOpen: undefined}} : a)},
  {id: 'e8', a: 6292, b: 6446, lt: D, cam: still([-2.6, 1.8, 1.6], [-0.4, 1.4, 4.4], 40),
    actors: (f) => meet(f).map((a) => a.id === 'YOU' ? {...a, rot: faceTo(MEET_POS.YOU, [-0.5, 2.2]), pose: {expr: 'grin', ...(f > 6300 ? POINT_UP : {})}} : a.id === 'HER' ? {...a, rot: faceTo(MEET_POS.HER, MEET_POS.YOU)} : a),
    over: [{t: 'card', text: 'ATTEMPT #10', sub: 'THE LAKE', from: 6370, to: 6444}]},
  // ================= THE LAKE =================
  {id: 'a1', a: 6446, b: 6520, lt: D, cam: still([-16.2, 1.9, 12.8], [-20, 1.0, 10], 42),
    actors: () => [A('YOU', [-18.6, 10], -Math.PI / 2 + 0.6, {expr: 'grin', armR: [-1.0, 0, -0.1], hold: 'oar'}, {y: 0.31, noObst: true}), A('HER', [-19.8, 10], -Math.PI / 2 + 0.9, {...CROSSED, expr: 'smug'}, {y: 0.31, noObst: true})]},
  {id: 'a2', a: 6520, b: 6675, lt: D, cam: C([[6520, [-18, 9, 18], [-25, 0, 8], 46], [6675, [-22, 10, 16], [-30, 0, 7], 46]]), radius: 60, actors: (f) => inBoat(f)},
  {id: 'a3', a: 6675, b: 6806, lt: D, radius: 60, cam: (f) => { const b = boat(f).c; return {pos: [b[0] + 2.0, 1.8, b[1] - 5.6], look: [b[0], 0.9, b[1]], fov: 42}; }, actors: (f) => inBoat(f)},
  {id: 'a4', a: 6806, b: 6842, lt: D, cam: still([-35.0, 1.8, 9.6], [-38.2, 0.9, 6.4], 44), hits: [{f0: 6806, p: [-39, 1.0, 6.4], face: 'x-', s: 4}], shake: [6806],
    actors: (f) => inBoat(f, {YOU: {expr: 'surprised'}, HER: {expr: 'surprised'}})},
  {id: 'a5', a: 6842, b: 6979, lt: D, cam: still([-36.4, 1.5, 8.4], [-39, 1.3, 6.2], 46), hits: [0, 1, 2, 3, 4, 5].map((i) => ({f0: 6846 + i * 22, p: [-39, 1.3, 6.1] as V3, face: 'x-' as const, s: 3.2})),
    actors: (f) => inBoat(f, {HER: {expr: 'wonder', armR: [-1.6, 0, -0.1], elbowR: 0, legL: -1.45, legR: -1.45, kneeL: 1.45, kneeR: 1.45}, YOU: {expr: 'wonder', armL: [-0.5, 0, 0.3], armR: [-0.5, 0, -0.3]}})},
  {id: 'a6', a: 6979, b: 7175, lt: D, hits: [0, 1, 2, 3, 4, 5, 6, 7].map((i) => ({f0: 6980 + i * 24, p: [-39, 1.3, 6.1] as V3, face: 'x-' as const, s: 3.2})),
    cam: (f) => f < 7015 ? still([-36.2, 1.5, 7.9], [-37.9, 1.2, 6.4], 38)() : f < 7050 ? still([-35.4, 1.5, 4.9], [-36.75, 1.2, 6.4], 38)() : still([-35.8, 1.6, 8.2], [-38, 1.3, 6.4], 36)(),
    actors: (f) => inBoat(f, {HER: {expr: f < 7050 ? 'wonder' : 'neutral', look: f < 7015 ? [0.4, 0] : [0, 0]}, YOU: {expr: 'surprised', armL: [-0.5, 0, 0.3], armR: [-0.5, 0, -0.3]}}),
    over: [{t: 'card', text: 'ATTEMPT #11', sub: 'THE BALLOON', from: 7102, to: 7173}]},
  // ================= THE BALLOON =================
  {id: 'b1', a: 7175, b: 7325, lt: D, cam: C([[7175, [22.6, 2.2, 14.6], [28, 2.4, 17.2], 46], [7325, [23.0, 2.4, 14.2], [28, 3.0, 17.2], 46]]),
    actors: (f) => [A('YOU', [26.5, 16.6], -1.9, {expr: 'grin', ...(f < 7222 ? POINT_UP : {})}), A('HER', [26.8, 18.4], -1.3, {expr: f > 7222 ? 'smug' : 'neutral'}),
      A('TIM', [29.7, 16.1], -1.4, {armL: [-1.0 + Math.sin(f / 4) * 0.4, 0, 0.3], armR: [-1.0 + Math.sin(f / 4) * 0.4, 0, -0.3], expr: 'grin'}), A('TOM', [29.8, 18.0], -1.8, {armL: [-1.0 + Math.cos(f / 4) * 0.4, 0, 0.3], armR: [-1.0 + Math.cos(f / 4) * 0.4, 0, -0.3], expr: 'grin'})]},
  {id: 'b2', a: 7325, b: 7508, lt: D, cam: C([[7325, [23.6, 1.8, 20.6], [26.6, 1.4, 16.6], 42], [7508, [23.4, 1.8, 20.0], [26.6, 1.4, 16.6], 40]]),
    actors: (f) => [A('YOU', [26.5, 16.6], -1.9, {expr: f > 7446 ? 'surprised' : 'grin'}), A('HER', [26.8, 18.4], -1.3, {expr: 'smug'}),
      A('TIM', [29.7, 16.1], -1.4, {expr: f > 7446 ? 'scared' : 'grin'}), A('TOM', [29.8, 18.0], -1.8, {expr: f > 7446 ? 'scared' : 'grin'}),
      walker('ROSA', f, [[7325, 23.6, 13.6], [7420, 25.0, 15.4]], f > 7440 ? {...HIPS, expr: 'angry', lift: Math.abs(Math.sin(f / 4)) * 0.05} : {expr: 'angry'}, faceTo([25, 15.4], [28, 17]))]},
  {id: 'b3', a: 7508, b: 7723, lt: D, radius: 999, cam: C([[7508, [22, 1.6, 21], [28, 3, 17], 48], [7600, [21, 3, 15], [28.3, 7, 12], 50], [7723, [20, 9, 6], [28.6, 11, 4], 50]]),
    actors: (f) => [...inBalloon(f), A('TIM', [29.7, 16.1], -1.4, {...ARMS_UP, expr: 'grin'}), A('TOM', [29.8, 18.0], -1.8, {...ARMS_UP, expr: 'grin'}), A('ROSA', [25.0, 15.4], faceTo([25, 15.4], [28, 17]), {...HIPS, expr: 'angry'})]},
  {id: 'b4', a: 7723, b: 7927, lt: D, radius: 999, vis: () => 0.3, cam: C([[7723, [0, 52, 50], [0, 0, 0], 50], [7927, [0, 64, 34], [0, 0, 0], 50]]), actors: (f) => inBalloon(f)},
  {id: 'b5', a: 7927, b: 7960, lt: D, radius: 999, cam: still([22, 18, 4], [29, 20, -4], 50), hits: [{f0: 7927, p: [29, 24, -4], face: 'top', s: 7}], actors: (f) => inBalloon(f, 'surprised', 'surprised')},
  {id: 'b6', a: 7960, b: 8105, lt: D, cam: still([28.2, 1.5, 21.6], [29.7, 2.4, 17.0], 40),
    actors: (f) => [A('TIM', [29.7, 16.1], Math.PI * 0.95, {expr: f > 7990 ? 'deadpan' : 'surprised', look: [0, 0.8], head: [-0.4, 0, 0]}), A('TOM', [29.8, 18.0], Math.PI * 1.05, {expr: 'surprised', look: [0, 0.8], head: [-0.4, 0, 0]})],
    over: [{t: 'card', text: "THE MAYOR'S SECRET", from: 8030, to: 8102}]},
  // ================= THE MAYOR'S SECRET =================
  {id: 'q1', a: 8105, b: 8308, lt: D, cam: C([[8105, [3.2, 1.9, -7.4], [0, 1.3, -11.6], 42], [8253, [2.6, 1.8, -8.4], [0, 1.4, -12.2], 40], [8308, [2.6, 1.8, -8.4], [-0.6, 1.4, -12.6], 40]]),
    actors: (f) => { const m = f < 8268 ? A('MAYOR', [0, -13.2], 0, {expr: f > 8250 ? 'angry' : 'smug', ...(f > 8253 ? {armR: [-2.4, 0, -0.3]} : {})}) : walker('MAYOR', f, [[8268, 0, -13.2], [8300, -2.1, -14.7]], {expr: 'smug'});
      const out = [walker('YOU', f, [[8105, -1.4, -6], [8180, -0.9, -11.0]], {expr: 'grin'}, Math.PI), walker('HER', f, [[8105, 0.2, -5.6], [8180, 0.6, -11.2]], {expr: 'neutral'}, Math.PI)];
      if (f < 8302) out.push({...m, noObst: f >= 8268}); return out; }},
  {id: 'q3', a: 8308, b: 8425, lt: D, cam: still([1.0, 1.75, -7.6], [0.6, 1.4, -12], 40),
    actors: (f) => [A('YOU', [-0.9, -11.0], faceTo([-0.9, -11], [1.6, -12.2]), {expr: 'surprised'}), A('HER', [0.6, -11.2], faceTo([0.6, -11.2], [1.6, -12.2]), {expr: 'smug'}),
      walker('ROSA', f, [[8308, 3.6, -10.4], [8340, 1.6, -12.2]], {expr: f > 8388 ? 'smug' : 'grin', armR: [-1.6, 0, -0.1], hold: 'key'}, faceTo([1.6, -12.2], [0, -9]))]},
  {id: 'q4', a: 8425, b: 8824, lt: () => 'interior', office: true, cam: C([[8425, [300, 2.6, 4.2], [300, 1.2, -1.4], 46], [8563, [300.4, 2.2, 1.6], [300.7, 1.15, -1.5], 40], [8824, [300.5, 2.1, 1.4], [300.7, 1.15, -1.5], 36]]),
    actors: (f) => [A('YOU', [299.0, 0.4], Math.PI - 0.2, {expr: 'wonder', look: [0, -0.5]}), A('HER', [300.6, 0.2], Math.PI, {expr: f > 8677 ? 'scared' : 'wonder', look: [0, -0.5]}),
      A('ROSA', [302.0, 0.9], Math.PI + 0.5, {expr: 'surprised', armR: [-1.0, 0, -0.1], hold: 'key'})],
    over: [{t: 'page', text: 'THE WORLD ENDS AT THE WALL.', sub: 'Page 1', from: 8566, to: 8672}, {t: 'page', text: 'WHEN THE WORLD IS FORGOTTEN, IT SHRINKS.', sub: 'Last page', from: 8680, to: 8820}]},
  {id: 'q5', a: 8824, b: 9042, lt: () => 'interior', office: true, cam: C([[8824, [298.0, 1.8, 3.6], [301.8, 1.5, 2.0], 40], [9042, [298.4, 1.7, 3.4], [301.9, 1.55, 2.2], 32]]),
    actors: (f) => [A('YOU', [299.0, 0.4], faceTo([299, 0.4], [301.9, 2.4]), {expr: 'surprised'}), A('HER', [300.6, 0.2], faceTo([300.6, 0.2], [301.9, 2.4]), {expr: 'surprised'}),
      A('ROSA', [302.0, 0.9], faceTo([302, 0.9], [301.9, 2.4]), {expr: 'scared', armR: [-1.0, 0, -0.1], hold: 'key'}),
      walker('MAYOR', f, [[8824, 303.6, 3.4], [8850, 301.9, 2.4]], {expr: f < 8910 ? 'sad' : 'scared', look: [-0.3, -0.2]}, faceTo([301.9, 2.4], [300, 0.2]))],
    over: [{t: 'card', text: 'THAT EVENING', from: 8978, to: 9040}]},
  // ================= THE DOCK =================
  {id: 'g1', a: 9042, b: 9214, lt: () => 'dusk', cam: C([[9042, [-14.6, 1.7, 11.2], [-22, 1.2, 10], 44], [9214, [-15.4, 1.6, 10.9], [-22, 1.2, 10], 42]]),
    actors: () => [A('YOU', [-20.55, 9.55], -Math.PI / 2, {...SIT, expr: 'happy'}, {y: -0.24, noObst: true}), A('HER', [-20.55, 10.45], -Math.PI / 2, {...SIT, expr: 'happy'}, {y: -0.24, noObst: true})]},
  {id: 'g2', a: 9214, b: 9405, lt: () => 'dusk', cam: still([-24.4, 1.3, 11.4], [-20.5, 0.9, 10], 40),
    actors: (f) => [A('YOU', [-20.55, 9.55], -Math.PI / 2 + (f > 9300 ? 0.35 : 0), {...SIT, expr: f > 9317 ? 'happy' : 'neutral', look: [f > 9300 ? -0.6 : 0, 0]}, {y: -0.24, noObst: true}),
      A('HER', [-20.55, 10.45], -Math.PI / 2 - (f > 9214 && f < 9317 ? 0.35 : 0), {...SIT, expr: f > 9330 ? 'wonder' : 'neutral', look: [f < 9317 ? 0.6 : 0.3, 0]}, {y: -0.24, noObst: true})]},
  {id: 'g3', a: 9405, b: 9537, lt: () => 'dusk', cam: (f) => f < 9460 ? still([-23.0, 1.15, 11.4], [-20.55, 0.95, 10.45], 34)() : still([-23.0, 1.15, 8.6], [-20.55, 0.95, 9.55], 34)(),
    actors: (f) => [A('YOU', [-20.55, 9.55], -Math.PI / 2 + 0.35, {...SIT, expr: f > 9460 ? 'grin' : 'happy', look: [-0.6, 0]}, {y: -0.24, noObst: true}),
      A('HER', [-20.55, 10.45], -Math.PI / 2 - 0.35, {...SIT, expr: 'smug', look: [0.6, 0], head: [0, 0, 0.12]}, {y: -0.24, noObst: true})]},
  {id: 'g4', a: 9537, b: 9761, lt: () => 'dusk', cam: C([[9537, [-16.4, 1.5, 10.0], [-22, 1.3, 10], 42], [9761, [-15.0, 2.4, 10.0], [-24, 2.0, 10], 44]]),
    actors: (f) => { const l = f < 9600 ? Math.abs(Math.sin(f / 3.5)) : 0; return [A('YOU', [-20.55, 9.55], -Math.PI / 2, {...SIT, expr: 'happy', head: [0, 0, -0.08]}, {y: -0.24, noObst: true}),
      A('HER', [-20.55, 10.45], -Math.PI / 2, {...SIT, expr: f < 9600 ? 'grin' : 'happy', lift: l * 0.05, head: f > 9600 ? [0, 0, 0.3] : [0, 0, 0], mouthOpen: l * 0.6}, {y: -0.24, noObst: true})]; },
    over: [{t: 'card', text: 'NIGHT 2', from: 9700, to: 9758}]},
  // ================= NIGHT 2 =================
  {id: 'n1', a: 9761, b: 9883, lt: N, night: 1, radius: 999, vis: () => 1, shake: [9850, 9860, 9870], cam: C([[9761, [2, 7, 4], [32, 5, -6], 46], [9883, [3, 7.5, 3.5], [32, 5, -8], 46]]), actors: () => []},
  {id: 'n2', a: 9883, b: 10039, lt: N, night: 1, vis: () => 1, cam: C([[9883, [23, 3.2, -18.5], [33, 2, -30], 46], [10039, [24, 3.0, -19.5], [33, 2, -30], 44]]),
    actors: (f) => [A('BRAM', L2W(BOARD, CABIN.r, 0.3, 0.7), CABIN.r + Math.PI, {armL: [-1.4, 0, 0.2], armR: [-1.4, 0, -0.2], expr: 'scared'})]},
  {id: 'n3', a: 10039, b: 10087, lt: N, night: 1, vis: () => 1, cam: still([30.0, 1.6, -24.6], [31.0, 1.4, -26.9], 38),
    actors: () => [A('BRAM', L2W(BOARD, CABIN.r, 0.3, 0.7), CABIN.r + 0.5, {armL: [-1.4, 0, 0.2], armR: [-1.4, 0, -0.2], expr: 'angry'})]},
  {id: 'n4', a: 10087, b: 10156, lt: N, night: 1, vis: () => 1, cam: still([25.0, 2.0, -19.8], [30, 1.4, -25.5], 44),
    actors: (f) => [walker('YOU', f, [[10087, 26.4, -21.4], [10110, 30.0, -25.6], [10122, 30.0, -25.6], [10156, 26.0, -21.6]], {expr: 'scared', armR: f > 10110 ? [-1.2, 0, 0.3] : undefined}, faceTo([30, -25.6], [31, -26.9]), 7),
      walker('BRAM', f, [[10087, 31.0, -26.9], [10122, 31.0, -26.9], [10156, 27.2, -22.6]], {expr: 'scared'}, CABIN.r + 0.5, 7)]},
  {id: 'n5', a: 10156, b: 10317, lt: N, night: 1, vis: () => 1, cam: C([[10156, [22.2, 2.2, -17.8], [30, 2.2, -28], 44], [10317, [22.6, 2.0, -18.4], [30, 1.8, -28], 42]]),
    actors: (f) => [A('YOU', [26.0, -21.6], faceTo([26, -21.6], [31, -31]), {expr: 'sad'}), A('BRAM', [27.2, -22.6], faceTo([27.2, -22.6], [31, -31]), f > 10230 ? {...SIT, expr: 'sad', head: [0.3, 0, 0]} : {expr: 'scared', armL: [-1.4, 0, 0.3], armR: [-1.4, 0, -0.3]}, {y: f > 10230 ? -0.5 : 0})]},
  {id: 'n6', a: 10317, b: 10388, lt: N, night: 1, vis: () => 1, cam: still([24.2, 1.4, -24.6], [26.6, 0.9, -22.1], 38),
    actors: () => [A('YOU', [26.0, -21.6], faceTo([26, -21.6], [27.2, -22.6]), {expr: 'sad'}), A('BRAM', [27.2, -22.6], faceTo([27.2, -22.6], [25, -20.2]), {...SIT, expr: 'sad', head: [0.2, 0, 0]}, {y: -0.5})]},
  {id: 'n7', a: 10388, b: 10587, lt: N, night: 1, vis: () => 1, radius: 999, cam: C([[10388, [0, 9, 15], [0, 1, 3], 42], [10529, [0, 6, 12], [0, 1.2, 3.4], 42], [10587, [0.5, 4.2, 9.6], [0, 1.3, 3.6], 40]]), actors: (f) => ring(f)},
  {id: 'n8', a: 10587, b: 10666, lt: N, night: 1, vis: () => 1, cam: still([0.3, 1.75, 6.4], [0, 1.45, 3.6], 38), actors: (f) => ring(f)},
  {id: 'n9', a: 10666, b: 10830, lt: N, night: 1, vis: () => 1, radius: 999, cam: C([[10666, [0.5, 4.2, 9.6], [0, 1.3, 3.6], 40], [10830, [0, 24, 22], [0, 0, 2], 44]]), actors: (f) => ring(f)},
  // ================= HER PLAN =================
  {id: 'h1', a: 10830, b: 11008, lt: N, night: 1, vis: () => 1, cam: (f) => f < 10876 ? still([2.6, 1.7, 7.6], [1.3, 1.4, 4.8], 38)() : still([0.4, 1.7, 6.6], [1.2, 1.45, 4.6], 40)(),
    actors: (f) => ring(f, ease.inOut(inv(10834, 10870, f))).map((a) => a.id === 'HER' ? {...a, rot: f > 10870 ? faceTo([1.2, 4.6], YOU_N) : a.rot, pose: {expr: 'neutral'}} : a.id === 'YOU' ? {...a, rot: faceTo(YOU_N, [1.2, 4.6]), pose: {expr: 'wonder'}} : a)},
  {id: 'h3', a: 11008, b: 11039, lt: N, night: 1, vis: () => 1, cam: still([2.2, 1.6, 6.2], [0, 1.4, 3.6], 38),
    actors: (f) => ring(f, 1).map((a) => a.id === 'HER' ? {...a, rot: faceTo([1.2, 4.6], YOU_N), pose: {expr: 'neutral'}} : a.id === 'YOU' ? {...a, rot: faceTo(YOU_N, [1.2, 4.6]), pose: {expr: 'surprised'}} : a)},
  {id: 'h4', a: 11039, b: 11270, lt: N, night: 1, vis: () => 0.9, radius: 999, cam: C([[11039, [0.2, 0.5, 8.8], [1.0, 9, 0], 52], [11270, [0.2, 0.5, 8.8], [1.2, 14, -4], 56]]),
    actors: (f) => ring(f, 1).map((a) => a.id === 'HER' ? {...a, rot: Math.PI, pose: {...POINT_UP, expr: 'neutral', look: [0, 0.8], head: [-0.35, 0, 0]}} : {...a, pose: {...a.pose, look: [0, 0.8], head: [-0.4, 0, 0]}}),
    over: [{t: 'card', text: 'DAY 3', from: 11200, to: 11268}]},
  // ================= HELP (day 3) =================
  {id: 'w1', a: 11270, b: 11356, lt: () => ['dawn', 'day', 0.5], help, vis: () => 0.6, radius: 999, cam: C([[11270, [0, 9, 18], [0, 0.6, 4], 42], [11356, [2, 7, 16], [0, 0.6, 4], 42]]), actors: work},
  {id: 'w2', a: 11356, b: 11502, lt: D, help, vis: () => 0.6, cam: C([[11356, [-4.0, 1.8, 11.6], [-5.4, 1.2, 7.6], 40], [11502, [-2.6, 1.8, 11.6], [-3.4, 1.2, 7.6], 40]]), actors: work},
  {id: 'w3', a: 11502, b: 11563, lt: D, help, vis: () => 0.6, cam: still([4.0, 1.7, 4.6], [4.2, 1.6, 1.4], 38), actors: work},
  {id: 'w4', a: 11563, b: 11683, lt: D, help, vis: () => 0.6, cam: still([-2.6, 1.6, 4.6], [-2.8, 1.35, 1.4], 40), actors: work},
  {id: 'w5', a: 11683, b: 11831, lt: D, help, vis: () => 0.6, radius: 999, cam: C([[11683, [0, 6, 14], [0, 0.5, 4], 44], [11831, [0, 26, 12], [0, 0, 3.5], 44]]), actors: work},
  {id: 'w6', a: 11831, b: 11954, lt: D, help, vis: () => 0.7, radius: 999, cam: C([[11831, [0, 34, 10], [0, 0, 3.8], 40], [11954, [0, 30, 9], [0, 0, 3.8], 40]]), actors: (f) => CROWD3(f, [0, 0])},
  {id: 'w7', a: 11954, b: 12076, lt: D, help: () => 1, vis: () => 1, radius: 999, cam: C([[11954, [0.6, 3.2, 6.6], [0, 2.5, -12], 50], [12076, [0.6, 3.2, 6.4], [0, 2.5, -12], 50]]),
    actors: (f) => CROWD3(f, [0, 0.2]).map((a) => ({...a, pose: {...a.pose, expr: 'scared', head: [0, 0, 0]}}))},
  {id: 'w8', a: 12076, b: 12139, lt: D, help: () => 1, vis: () => 1, cam: still([8, 3, 9], [0, 1.5, 0], 44), actors: (f) => CROWD3(f, [0, 0.8])},
  {id: 'w9', a: 12139, b: 12207, lt: D, help: () => 1, vis: () => 1, cam: still([1.4, 0.7, 4.6], [0, 0.8, 2.3], 40),
    actors: (f) => CROWD3(f, [0, 0.8]).map((a) => a.id === 'DOG' ? {...a, y: Math.max(0, Math.sin((f - 12139) / 4)) * 0.35} : a)},
  {id: 'w10', a: 12207, b: 12272, lt: D, help: () => 1, vis: () => 1, radius: 999, cam: still([0.4, 1.0, 5.2], [0, 20, -6], 56), actors: (f) => CROWD3(f, [0, 0.9])},
  {id: 'w11', a: 12272, b: 12424, lt: D, help: () => 1, vis: () => 1, radius: 999, cam: C([[12272, [10, 6, 16], [0, 12, 0], 50], [12424, [8, 5, 15], [0, 13, -6], 50]]), actors: (f) => CROWD3(f, [0, 0.9])},
  {id: 'w12', a: 12424, b: 12511, lt: D, help: () => 1, vis: () => 1, radius: 999, cam: C([[12424, [0.6, 1.6, 5.4], [0, 11, -12], 50], [12511, [0.6, 1.6, 5.0], [0, 12, -12], 48]]),
    actors: (f) => CROWD3(f, [0, 0.9]).map((a) => ({...a, pose: {...a.pose, expr: 'scared'}}))},
  {id: 'w13', a: 12511, b: 12585, lt: D, help: () => 1, vis: () => 1,
    cam: (f) => f < 12529 ? still([0, 1.7, -0.4], [0, 1.3, 1.1], 40)() : f < 12547 ? still([-2.0, 1.65, -1.1], [-2.0, 1.4, 0.8], 38)() : f < 12565 ? still([2.0, 1.65, -1.3], [2.0, 1.45, 0.6], 38)() : still([-3.2, 1.65, -0.6], [-3.2, 1.4, 1.4], 38)(),
    actors: (f) => CROWD3(f, [0, 0.4]).map((a) => ({...a, pose: {...a.pose, expr: 'scared', head: [-0.2, 0, 0]}}))},
  {id: 'w14', a: 12585, b: 12697, lt: D, help: () => 1, vis: () => 1, radius: 999, cam: C([[12585, [0.6, 1.6, 5.0], [0, 12, -12], 48], [12697, [0.6, 1.6, 4.8], [0, 9, -10], 50]]),
    actors: (f) => CROWD3(f, [0, 0.9]).map((a) => ({...a, pose: {...a.pose, expr: f > 12610 ? 'wonder' : 'scared'}})), over: [{t: 'card', text: '', from: 12600, to: 12606}]},
  // ================= THE WORLD =================
  {id: 'x1', a: 12697, b: 12749, lt: D, help: () => 1, vis: () => 1, crack: (f) => inv(12697, 12745, f), radius: 999, shake: [12700, 12720, 12740], cam: still([0.6, 3.4, 6.4], [0, 6, -10], 52), actors: (f) => CROWD3(f, [0, 0.8])},
  {id: 'x2', a: 12749, b: 12921, lt: D, help: () => 1, vis: () => 1, crack: () => 1, shatter: (f) => inv(12749, 12800, f), radius: 999, shake: [12750],
    cam: C([[12749, [0.6, 1.6, 5.4], [0, 4, -10], 52], [12800, [0, 8, 18], [0, 1, 0], 48], [12921, [0, 40, 70], [0, 0, 0], 46]]), actors: (f) => f < 12790 ? CROWD3(f, [0, 0.6]) : cheer(f)},
  {id: 'x3', a: 12921, b: 13095, lt: D, help: () => 1, radius: 999, cam: C([[12921, [10, 12, -2], [80, 4, -10], 44], [13095, [14, 12, -4], [80, 4, -14], 40]]), actors: (f) => cheer(f)},
  {id: 'x4', a: 13095, b: 13157, lt: D, help: () => 1, radius: 999, cam: C([[13095, [40, 8, -6], [78, 3, -18], 40], [13157, [52, 6, -10], [78, 3, -18], 36]]), actors: () => []},
  {id: 'x5', a: 13157, b: 13219, lt: D, help: () => 1, radius: 999, cam: C([[13157, [0, 30, 46], [0, 0, -10], 50], [13219, [0, 34, 52], [0, 0, -10], 50]]), actors: (f) => cheer(f)},
  {id: 'x6', a: 13219, b: 13343, lt: D, help: () => 1, radius: 999, cam: still([6.4, 1.9, 5.6], [10.5, 1.2, 0.4], 50),
    actors: (f) => [...CROWD3(f, [0.4, 0]).filter((a) => a.id !== 'MAYOR'), walker('MAYOR', f, [[13219, 2.0, 0.6], [13226, 3.2, -0.4], [13240, 6.8, -0.4], [13248, 8.6, 0.6], [13300, 12.6, 0.6]], {expr: f > 13280 ? 'grin' : 'smug'}, Math.PI / 2)]},
  {id: 'x7', a: 13343, b: 13432, lt: D, help: () => 1, radius: 999, cam: C([[13343, [6, 1.2, 6.6], [4, 0.6, 3.5], 44], [13432, [12.5, 1.6, 3.4], [17, 0.6, 0.8], 44]]),
    actors: (f) => [...CROWD3(f, [0.5, 0]).filter((a) => a.id !== 'DOG' && a.id !== 'MAYOR'), {...walker('DOG', f, [[13343, 0, 2.3], [13352, 0.3, 4.2], [13380, 8, 4.2], [13392, 10.5, 0.6], [13432, 18.2, 0.6]], {}, Math.PI / 2, 5), r: 0.4}]},
  {id: 'x8', a: 13432, b: 13631, lt: () => ['day', 'sunrise', 0.4], radius: 999, cam: C([[13432, [4.6, 2.0, 1.6], [30, 3, 1.5], 44], [13631, [5.6, 2.0, 1.6], [30, 3.5, 1.5], 44]]),
    actors: (f) => [A('YOU', [9.4, 1.0], Math.PI / 2, {...HOLD_R, expr: 'happy'}), A('HER', [9.4, 2.0], Math.PI / 2, {...HOLD_L, expr: 'happy', head: [0, 0, -0.15]}), walker('MAYOR', f, [[13432, 13.0, 0.6], [13631, 18.2, 0.6]], {expr: 'grin'})]},
  {id: 'x9', a: 13631, b: 13947, lt: () => ['day', 'sunrise', 0.4], radius: 999, cam: C([[13631, [12.6, 1.6, 1.5], [9.4, 1.4, 1.5], 40], [13720, [12.6, 1.6, 1.5], [9.4, 1.4, 1.5], 40], [13760, [12.6, 7, 2], [14, 1, 1.5], 44], [13820, [6, 7.5, 10], [16, 1, 1.5], 44], [13947, [6, 7, 11], [20, 1, 1.5], 44]]),
    actors: (f) => { if (f < 13730) return [A('YOU', [9.4, 1.0], f < 13720 ? 0 : Math.PI / 2, {expr: 'grin', look: [0, 0]}), A('HER', [9.4, 2.0], f < 13720 ? Math.PI : Math.PI / 2, {expr: f > 13673 ? 'grin' : 'smug'})];
      return [walker('YOU', f, [[13730, 9.4, 1.0], [13760, 11, 0.4], [13947, 18.2, 0.4]], {...HOLD_R, expr: 'grin'}, Math.PI / 2, 9), walker('HER', f, [[13730, 9.4, 2.0], [13760, 11, 1.3], [13947, 18.2, 1.3]], {...HOLD_L, expr: 'grin'}, Math.PI / 2, 9)]; },
    over: [{t: 'question', text: 'WHERE SHOULD THEY GO FIRST?', sub: 'Tell them in the comments 👇', from: 13770, to: 13944}]},
  // ================= TEASER =================
  {id: 'z1', a: 13947, b: 14460, lt: D, radius: 999, cam: C([[13947, [66, 3.5, -4], [76.5, 2, -14.5], 44], [14100, [67, 3.4, -5], [77, 6, -16], 44]]),
    actors: (f) => [A('x7', [76.5, -14.5], faceTo([76.5, -14.5], [70, -8]) + 0.6, {expr: f > 14060 ? 'surprised' : 'neutral', look: [0, f > 14040 ? 0.8 : 0], head: [f > 14040 ? -0.4 : 0, 0, 0]})],
    over: [{t: 'end', text: 'TO BE CONTINUED...', sub: 'THE TOWN NOBODY CAN LEAVE', from: 14120, to: 14460}]},
];
