import {clamp, lerp, ease, inv} from '../../lib/core';
import {Shot, Actor, C, still, walker, A, SIT, HOLD_L, HOLD_R, ARMS_UP, POINT_UP, CROSSED, HIPS, V3} from './kit';
import {L2W, faceTo, BOARD, CABIN, BENCH, BENCH_R, DIG, HAY, V2} from './map';

const D = () => 'day' as const, N = () => 'night' as const;
const YOU_DOOR: V2 = [-8.31, 6.31];
const ROSA_DOOR: V2 = [18.8, -0.9];
const BRAM_B = L2W(BOARD, CABIN.r, 1.7, 0.9), YOU_B = L2W(BOARD, CABIN.r, -0.9, 2.7), HER_B = L2W(BOARD, CABIN.r, 0.2, 3.1);
const HER_BENCH = L2W(BENCH, BENCH_R, 0, 0.05);
export const flight = (f: number): V3 => { const t = clamp((f - 3006) / (3150 - 3006)); return [lerp(16.6, 34.5, t), 0.9 + 21.1 * (1 - (1 - t) ** 2), 26]; };
const fall = (f: number): V3 => { const t = clamp((f - 3152) / (3300 - 3152)); return [lerp(34.5, HAY[0], t), Math.max(0.95, 22 - 21.05 * t * t), lerp(26, HAY[1], t)]; };
// day-3 crowd used by the flash-forward and the climax
export const CROWD3 = (f: number, look: [number, number] = [0, 0.6]): Actor[] => [
  A('YOU', [-0.55, 1.1], Math.PI, {...HOLD_R, look, head: [-0.45, 0, 0]}), A('HER', [0.55, 1.1], Math.PI, {...HOLD_L, look, head: [-0.45, 0, 0]}),
  A('BRAM', [-2.0, 0.8], Math.PI + 0.15, {look, head: [-0.4, 0, 0]}), A('MAYOR', [2.0, 0.6], Math.PI - 0.15, {look, head: [-0.4, 0, 0]}),
  A('ROSA', [-3.2, 1.4], Math.PI + 0.2, {look, head: [-0.4, 0, 0]}), A('TIM', [3.1, 1.4], Math.PI - 0.2, {look}), A('TOM', [4.15, 1.2], Math.PI - 0.25, {look}),
  A('x1', [-4.3, 1.0], Math.PI + 0.2, {look}), A('x2', [5.2, 0.8], Math.PI - 0.3, {look}), A('x3', [-5.4, 1.5], Math.PI + 0.3, {look}), A('x4', [6.2, 1.4], Math.PI - 0.3, {look}),
  A('x5', [-1.4, 2.2], Math.PI, {look}), A('x6', [1.4, 2.3], Math.PI, {look}), A('DOG', [0, 2.3], Math.PI, {}, {r: 0.4}),
];

export const SHOTS_A: Shot[] = [
  // ================= COLD OPEN =================
  {id: 'c1', a: 0, b: 118, lt: D, cam: C([[0, [33, 1.7, 6.2], [37, 1.2, 0], 42], [118, [34.2, 1.6, 5.6], [38.6, 1.0, 0.6], 40]]), shake: [27],
    hits: [{f0: 27, p: [40, 1.7, 0], face: 'x+', s: 5}],
    actors: (f) => { if (f < 26) { const x = lerp(30, 39.55, ease.in(clamp(f / 26))); return [A('YOU', [x, 0], Math.PI / 2, {walk: f / 6, walkAmt: 1.3, expr: 'grin'})]; }
      const x = lerp(39.55, 38.4, ease.out(clamp((f - 26) / 10))); const sit = f > 34;
      return [A('YOU', [x, 0], Math.PI / 2, sit ? {...SIT, expr: 'sleepy', head: [0, 0, Math.sin(f / 5) * 0.15], armL: [-0.4, 0, 0.3], armR: [-0.4, 0, -0.3]} : {expr: 'surprised', armL: [-1.4, 0, 0.6], armR: [-1.4, 0, -0.6]}, {y: sit ? -0.5 : 0.15})]; }},
  {id: 'c2', a: 118, b: 188, lt: D, cam: still([34.4, 1.8, 6.0], [38.4, 1.2, 1.6], 42), shake: [159], hits: [{f0: 159, p: [40, 1.75, 3.2], face: 'x+', s: 5}],
    actors: (f) => { const mx = f < 158 ? lerp(36.6, 39.55, (f - 118) / 40) : lerp(39.55, 39.0, ease.out(clamp((f - 158) / 8)));
      return [A('YOU', [38.4, 0], Math.PI / 2 - 0.5, {...SIT, expr: 'sleepy', look: [0.6, 0]}, {y: -0.5}),
        A('MAYOR', [mx, 3.2], Math.PI / 2, f < 158 ? {walk: f / 15, walkAmt: 1, expr: 'smug', armR: [-1.2, 0, -0.2], elbowR: -1.2} : {expr: f < 172 ? 'surprised' : 'smug', armR: [-2.4, 0, -0.4], elbowR: -1.9})]; }},
  {id: 'c3', a: 188, b: 262, lt: D, radius: 999, cam: C([[188, [62, 24, 44], [0, 0, 0], 40], [262, [58, 28, 40], [0, 0, 0], 40]]), vis: (f) => 0.35 + 0.15 * Math.sin(f / 8), actors: () => []},
  {id: 'c4', a: 262, b: 345, lt: D, tw: (f) => 12697 + (f - 262) * 0.55, vis: () => 1, crack: (f) => inv(262, 330, f), cam: C([[262, [0.2, 3.2, 10.5], [0, 6, -10], 50], [345, [0.2, 3.3, 9.5], [0, 7, -10], 48]]),
    actors: (f) => CROWD3(f, [0, 0.8]), over: [{t: 'card', text: 'DAY 3', from: 268, to: 300, y: 160, size: 70}]},
  {id: 'c5', a: 345, b: 497, lt: D, radius: 999, cam: C([[345, [30, 22, 34], [0, 0, -2], 40], [497, [22, 18, 26], [0, 0, -2], 40]]),
    actors: (f) => [walker('x1', f, [[345, 6, 0.4], [497, 13, 0.4]]), walker('x2', f, [[345, 14, 1.3], [497, 8, 1.3]])],
    over: [{t: 'title', text: 'THE TOWN NOBODY CAN LEAVE', from: 352, to: 428}, {t: 'card', text: '3 DAYS EARLIER', from: 434, to: 495}]},
  // ================= THE TOWN =================
  {id: 't1', a: 497, b: 578, lt: D, cam: C([[497, [26, 5, 12], [14, 1, 2], 42], [578, [17, 3.4, 7], [8, 1, 0], 42]]), radius: 40,
    actors: (f) => [walker('x1', f, [[497, 8, 0.4], [578, 13, 0.4]]), walker('x2', f, [[497, 14.5, 1.3], [578, 10, 1.3]]), A('x3', [15.3, 3.5], Math.PI / 2, {armR: [-0.8, 0, -0.1]}), A('x4', [15.3, -3.0], Math.PI / 2),
      A('ROSA', ROSA_DOOR, -Math.PI / 2), walker('DOG', f, [[497, 6, 2.2], [578, 9, 2.8]], {}, undefined, 8)]},
  {id: 't2a', a: 578, b: 640, lt: D, cam: still([18.2, 1.7, 2.9], [18.2, 1.3, -0.85], 40),
    actors: (f) => [A('ROSA', ROSA_DOOR, -Math.PI / 2, {expr: 'happy', armR: [-1.1, 0, -0.1], hold: f < 615 ? 'bread' : undefined}), A('x5', [17.55, -0.8], Math.PI / 2, {expr: 'happy', armR: [-1.1, 0, -0.1], hold: f >= 615 ? 'bread' : undefined})]},
  {id: 't2b', a: 640, b: 690, lt: D, cam: still([-17.6, 1.4, 12.6], [-20.6, 0.6, 10], 42),
    actors: () => [A('BRAM', [-20.3, 10], -Math.PI / 2, {...SIT, expr: 'happy', armR: [-1.0, 0, -0.1], hold: 'rod'}, {y: -0.24, noObst: true})]},
  {id: 't3', a: 690, b: 778, lt: D, cam: C([[690, [2.9, 0.9, 6.6], [2.5, 0.5, 3.2], 40], [778, [2.8, 0.8, 5.4], [2.5, 0.55, 3.2], 36]]),
    actors: (f) => [A('DOG', [2.5, 3.2], 0.3, {}, {r: 0.4}), walker('x6', f, [[690, -3, -5], [778, 3, -5.5]])], over: [{t: 'label', text: 'BISCUIT', from: 726, to: 775, x: 980, y: 330}]},
  {id: 't4', a: 778, b: 925, lt: D, cam: C([[778, [15.4, 1.7, 0.6], [18.8, 1.35, -0.9], 38], [925, [15.9, 1.65, 0.2], [18.8, 1.4, -0.9], 34]]),
    actors: (f) => [A('ROSA', ROSA_DOOR, f < 885 ? -Math.PI / 2 : -Math.PI / 2 + 0.5, {expr: f < 885 ? 'happy' : 'smug', look: f < 885 ? [0, 0] : [0.7, 0], head: f < 885 ? [0, 0, 0] : [0, 0.3, 0.15], ...(f < 885 ? {} : HIPS)})],
    over: [{t: 'label', text: 'ROSA', from: 785, to: 878, x: 1240, y: 250}]},
  {id: 't5', a: 925, b: 1111, lt: D, cam: C([[925, [21.65, 1.8, 19.0], [21.65, 1.25, 23.2], 40], [1111, [21.65, 1.75, 19.8], [21.65, 1.3, 23.2], 36]]),
    actors: (f) => [A('TIM', [21.0, 23.2], Math.PI, {expr: f > 1020 && f < 1047 ? 'grin' : 'happy', look: f > 1040 && f < 1060 ? [0.7, 0] : [0, 0], armR: [-1.3, 0, -0.1], hold: 'hammer'}),
      A('TOM', [22.3, 23.2], Math.PI, {expr: f > 1045 ? 'grin' : 'happy', look: f > 1015 && f < 1045 ? [-0.7, 0] : [0, 0], armL: [-1.0, 0, 0.1], hold: undefined, holdL: 'wrench'})],
    over: [{t: 'label', text: 'TIM & TOM', from: 932, to: 1012, x: 960, y: 250}]},
  {id: 't6', a: 1111, b: 1274, lt: D, cam: C([[1111, [1.0, 1.7, -8.2], [0, 1.55, -13.2], 40], [1274, [0.8, 1.65, -9.2], [0, 1.6, -13.2], 36]]),
    actors: (f) => [A('MAYOR', [0, -13.2], 0, {expr: f < 1191 ? 'smug' : 'angry', ...(f > 1191 ? {armR: [-2.5, 0, -0.3], elbowR: -0.4} : {armL: [-0.3, 0, 0.5], armR: [-0.3, 0, -0.5], elbowL: -1.5, elbowR: -1.5})})],
    over: [{t: 'label', text: 'THE MAYOR', from: 1118, to: 1186, x: 960, y: 230}]},
  {id: 't7', a: 1274, b: 1518, lt: N, night: 1, cam: C([[1274, [27.6, 1.8, -22.8], [31.4, 1.35, -26.6], 42], [1518, [28.3, 1.7, -23.6], [31.5, 1.4, -26.7], 38]]),
    actors: (f) => [A('BRAM', BRAM_B, faceTo(BRAM_B, [27.9, -23.1]), f < 1411 ? {expr: 'neutral', armL: [-0.8, 0, 0.5], elbowL: -0.8} : {expr: 'angry', ...ARMS_UP, lift: Math.abs(Math.sin(f / 5)) * 0.06})],
    over: [{t: 'label', text: 'OLD BRAM', from: 1282, to: 1400, x: 1180, y: 240}]},
  {id: 't8', a: 1518, b: 1643, lt: D, cam: C([[1518, [-3.0, 1.55, -3.0], [-4.98, 1.1, -6.95], 40], [1643, [-3.3, 1.5, -3.8], [-4.98, 1.15, -6.95], 34]]),
    actors: (f) => [A('HER', HER_BENCH, BENCH_R, {...SIT, expr: f < 1568 ? 'neutral' : 'smug', head: f < 1568 ? [0, 0, 0] : [0, 0, 0.12], look: [0.3, 0]}, {y: -0.02, noObst: true})],
    over: [{t: 'label', text: 'HER', from: 1525, to: 1600, x: 1250, y: 200}]},
  {id: 't9', a: 1643, b: 1928, lt: D, cam: C([[1643, [-5.5, 1.7, 2.9], [-8.31, 1.35, 6.31], 40], [1928, [-6.1, 1.6, 3.6], [-8.31, 1.4, 6.31], 34]]),
    actors: (f) => [A('YOU', YOU_DOOR, Math.PI * 0.75, {expr: f < 1690 ? 'grin' : f < 1735 ? 'smug' : 'grin', ...(f > 1700 ? {armR: [-0.9, 0, -0.1], hold: 'scroll'} : {})})],
    over: [{t: 'label', text: 'YOU', from: 1650, to: 1700, x: 960, y: 300}, {t: 'stamp', text: "TODAY'S PLAN: GET OUT", from: 1770, to: 1845, y: 230}, {t: 'card', text: 'ATTEMPT #1', sub: 'DIG', from: 1852, to: 1926}]},
  // ================= DIG =================
  {id: 'd1', a: 1928, b: 2003, lt: D, cam: C([[1928, [37.0, 1.8, -1.2], [33.6, 1.1, -5.2], 42], [2003, [36.8, 1.75, -1.6], [33.6, 1.1, -5.2], 40]]),
    actors: (f) => [A('YOU', [34.0, -6.0], Math.PI / 2, {expr: 'grin', armR: [-1.0, 0, -0.1], hold: 'shovel', ...(f > 1960 ? {armL: [-1.6, 0, 0.1]} : {})}), A('HER', [32.2, -4.4], faceTo([32.2, -4.4], [34, -6]), {...CROSSED, expr: 'smug'})]},
  {id: 'd2', a: 2003, b: 2058, lt: (f) => ['day', 'sunrise', inv(2003, 2058, f) * 0.7], dig: (f) => inv(2003, 2055, f), cam: C([[2003, [31.0, 2.4, -1.8], [34.2, 0.6, -5.6], 44], [2058, [31.0, 2.6, -1.8], [34.2, 0.3, -5.6], 44]]),
    actors: (f) => [A('YOU', DIG, Math.PI / 2, {expr: 'grin', armR: [-1.2 + Math.sin(f / 2.5) * 0.7, 0, -0.1], hold: 'shovel'}, {y: -1.35 * inv(2003, 2055, f), noObst: true}),
      A('HER', [32.2, -4.4], faceTo([32.2, -4.4], DIG), {...SIT, expr: 'sleepy'}, {y: -0.5})], over: [{t: 'stamp', text: '+6 HOURS', from: 2010, to: 2055, y: 230}]},
  {id: 'd3', a: 2058, b: 2190, lt: () => ['day', 'sunrise', 0.7], dig: () => 1, cam: (f) => f < 2144 ? C([[2058, [27.0, 2.6, -1.4], [32.6, 0.7, -6.2], 44], [2144, [27.4, 2.4, -1.8], [32.6, 0.7, -6.2], 42]])(f) : still([33.0, 1.6, -3.0], [35, 0.2, -6], 44)(),
    actors: (f) => [A('YOU', DIG, Math.PI / 2, {armR: [-1.2 + Math.sin(f / 2.5) * 0.7, 0, -0.1], hold: 'shovel'}, {y: -1.35, noObst: true}),
      A('HER', [32.2, -4.4], faceTo([32.2, -4.4], DIG), {...SIT, expr: 'sleepy'}, {y: -0.5}), walker('ROSA', f, [[2058, 28.0, -10.4], [2090, 31.0, -8.8]], {armR: [-0.9, 0, -0.1], hold: 'basket', expr: 'happy'}, faceTo([31, -8.8], DIG)),
      A('x1', [30.0, -6.4], Math.PI / 2, {...SIT, expr: 'happy'}, {y: -0.5}), A('x2', [30.2, -3.2], 2.2, {...SIT}, {y: -0.5}), A('x3', [29.3, -8.4], 1.1, {...SIT, expr: 'happy'}, {y: -0.5})]},
  {id: 'd4', a: 2190, b: 2316, lt: () => ['day', 'sunrise', 0.7], shake: [2195, 2205, 2215], cam: C([[2190, [3.6, 1.5, 3.2], [0, 0.9, -2], 44], [2222, [3.8, 1.7, 3.6], [0.4, 1.1, -1.4], 42], [2316, [4.2, 1.7, 4.0], [0.4, 1.1, -1.4], 42]]),
    actors: (f) => { const y = f < 2222 ? -1.3 : lerp(-1.3, 0.45, ease.out(clamp((f - 2222) / 14))); const laugh = f > 2268 ? Math.abs(Math.sin((f - 2268) / 3.3)) : 0;
      return [A('ROSA', [2.4, -0.2], faceTo([2.4, -0.2], [0, -2]), {...SIT, expr: f > 2268 ? 'grin' : 'happy', armR: [-0.9, 0, -0.1], hold: 'basket', lift: laugh * 0.05, head: [laugh * -0.2, 0, 0]}, {y: -0.5}),
        A('YOU', [0, -2], 0.6, {expr: f < 2240 ? 'grin' : 'deadpan', ...(f < 2245 ? ARMS_UP : {}), look: f > 2245 ? [0.7, 0] : [0, 0]}, {y, noObst: true})]; }},
  {id: 'd5', a: 2316, b: 2549, lt: () => ['day', 'sunrise', 0.7], cam: C([[2316, [2.6, 1.8, 6.4], [-0.4, 1.2, 0], 42], [2549, [2.2, 1.8, 5.6], [-0.2, 1.2, 0], 40]]),
    actors: (f) => { const j = clamp((f - 2338) / 14); const out = f >= 2338;
      return [walker('HER', f, [[2316, -3.6, 3.2], [2350, -1.6, 0.6]], {expr: 'smug'}, faceTo([-1.6, 0.6], [0.9, 0.1])),
        A('YOU', out ? [lerp(0, 0.9, j), lerp(-2, 0.1, j)] : [0, -2], out ? faceTo([0.9, 0.1], [-1.6, 0.6]) : 0.6, {expr: f < 2380 ? 'deadpan' : 'neutral'}, {y: out ? (j < 1 ? 0.45 + Math.sin(j * Math.PI) * 0.8 - 0.45 * j : 0) : 0.45, noObst: f < 2353}),
        A('ROSA', [2.4, -0.2], faceTo([2.4, -0.2], [0, -2]), {...SIT, expr: 'happy', armR: [-0.9, 0, -0.1], hold: 'basket'}, {y: -0.5})]; },
    over: [{t: 'clue', text: 'CLUE #1', sub: 'IT GOES ALL THE WAY DOWN', from: 2370, to: 2462}, {t: 'card', text: 'ATTEMPT #2', sub: 'THE CATAPULT', from: 2470, to: 2547}]},
  // ================= CATAPULT =================
  {id: 'k1', a: 2549, b: 2727, lt: D, cam: C([[2549, [21.2, 1.8, 18.4], [21.2, 1.3, 22.2], 40], [2727, [21.2, 1.7, 19.2], [21.2, 1.35, 22.2], 36]]),
    actors: (f) => [A('YOU', [20.6, 22.4], Math.PI, {expr: 'grin', ...(f > 2594 ? POINT_UP : {}), look: f > 2600 ? [0, 0.7] : [0, 0]}), A('HER', [21.85, 22.0], Math.PI - 0.3, {expr: f > 2640 ? 'smug' : 'neutral', look: [-0.6, 0]})]},
  {id: 'k2', a: 2727, b: 2929, lt: D, cam: C([[2727, [18.0, 2.0, 20.6], [18.0, 1.0, 25.4], 42], [2929, [18.0, 1.9, 21.4], [18.0, 1.1, 25.4], 40]]),
    actors: (f) => [A('TIM', [16.2, 24.2], f > 2840 && f < 2876 ? Math.PI - 0.2 : 0.6, {expr: 'grin', armR: [-1.2 + (f < 2840 ? Math.abs(Math.sin(f / 4)) * 0.8 : 0), 0, -0.1], hold: 'hammer'}),
      A('TOM', [19.8, 24.2], f > 2870 ? Math.PI + 0.2 : -0.6, {expr: f > 2870 ? 'grin' : 'happy', armL: [-1.0, 0, 0.1], holdL: 'wrench'})]},
  {id: 'k3', a: 2929, b: 3038, lt: D, cam: C([[2929, [17.4, 2.3, 33.0], [18.2, 1.3, 26], 42], [3005, [17.4, 2.3, 33.0], [18.2, 1.6, 26], 42], [3038, [18.4, 3.4, 34.0], [22, 5, 26], 46]]),
    actors: (f) => { const fl = f >= 3006; const p = fl ? flight(f) : [16.6, 0.55, 26] as V3;
      return [A('YOU', [p[0], p[2]], Math.PI / 2, fl ? {...ARMS_UP, expr: 'surprised'} : {...SIT, expr: 'grin'}, {y: fl ? p[1] : 0.55, noObst: true}),
        A('TIM', [17.8, 27.6], Math.PI, {armR: [-1.4, 0, -0.1], expr: 'grin'}), A('TOM', [19.4, 27.7], Math.PI, {expr: 'happy'}),
        A('HER', [21.2, 24.0], faceTo([21.2, 24], [17, 26]), {...CROSSED, expr: f > 3006 ? 'surprised' : 'smug'}), A('x1', [22.4, 25.4], -1.6, {expr: 'happy'}), A('x2', [23.4, 26.6], -1.8, {expr: 'happy'}),
        A('DOG', [21.0, 27.6], -1.4, {}, {r: 0.4})]; }},
  {id: 'k4', a: 3038, b: 3152, lt: D, cam: (f) => { const p = flight(f); return {pos: [p[0] - 5, Math.max(1.5, p[1] - 1.2), p[2] + 9], look: [p[0] + 2, p[1] + 1, p[2]], fov: 48}; }, radius: 999,
    actors: (f) => { const p = flight(f); return [A('YOU', [p[0], p[2]], Math.PI / 2, {...ARMS_UP, expr: f < 3110 ? 'grin' : 'surprised'}, {y: p[1], noObst: true})]; }},
  {id: 'k5', a: 3152, b: 3325, lt: D, radius: 999, hits: [{f0: 3150, p: [34.5, 24, 26], face: 'top', s: 12}], vis: (f) => 0.9 * Math.max(0, 1 - (f - 3150) / 110),
    cam: C([[3152, [30.5, 1.6, 19.5], [34, 16, 26], 52], [3210, [30.5, 1.6, 19.5], [31, 12, 25], 52], [3300, [30.5, 1.8, 18.5], [26, 1.4, 22.5], 44], [3325, [30.5, 1.8, 18.5], [26, 1.3, 22.5], 44]]),
    actors: (f) => { const p = fall(f); return [A('YOU', [p[0], p[2]], Math.PI / 2 + clamp((f - 3152) / 148) * 12, f < 3300 ? {...ARMS_UP, expr: 'scared'} : {...ARMS_UP, expr: 'sleepy'}, {y: p[1], noObst: true})]; }},
  {id: 'k6', a: 3325, b: 3429, lt: D, cam: still([23.2, 1.6, 27.6], [25.4, 1.3, 22.8], 40),
    actors: (f) => [A('YOU', [HAY[0], HAY[1]], 0.5, {...ARMS_UP, expr: 'sleepy', head: [0, 0, Math.sin(f / 6) * 0.2]}, {y: 0.95, noObst: true}), walker('DOG', f, [[3325, 22.5, 25.5], [3370, 24.4, 24.2]], {}, faceTo([24.4, 24.2], HAY), 8)]},
  {id: 'k7', a: 3429, b: 3572, lt: D, cam: C([[3429, [21.6, 1.7, 29.6], [24.4, 1.25, 23.8], 40], [3572, [21.9, 1.7, 29.0], [24.4, 1.3, 23.8], 38]]),
    actors: (f) => [A('YOU', [HAY[0], HAY[1]], 0.5, {expr: 'deadpan', armL: [-0.4, 0, 0.6], armR: [-0.4, 0, -0.6]}, {y: 0.95, noObst: true}), A('DOG', [24.4, 24.2], faceTo([24.4, 24.2], HAY), {}, {r: 0.4}),
      walker('HER', f, [[3429, 21.4, 27.2], [3458, 23.4, 25.8]], {expr: f > 3460 ? 'smug' : 'neutral'}, faceTo([23.4, 25.8], HAY))]},
  // ================= MONTAGE: attempts 3-9 (north edge) =================
  {id: 'm0', a: 3572, b: 3653, lt: D, cam: still([-5.2, 1.8, -33.6], [-8, 1.3, -38.6], 42), actors: (f) => [A('YOU', [-8, -38.4], Math.PI, {expr: 'smug', ...(f > 3600 ? {armL: [-0.3, 0, 0.5], armR: [-0.3, 0, -0.5], elbowL: -1.5, elbowR: -1.5} : {})})],
    over: [{t: 'card', text: 'ATTEMPTS #3 – #9', from: 3576, to: 3648}]},
  {id: 'm1', a: 3653, b: 3698, lt: D, cam: still([-4.2, 2.6, -33.2], [-8, 2.4, -38.6], 46), hits: [{f0: 3677, p: [-8, 4.6, -40], face: 'z-', s: 4}],
    actors: (f) => { const up = clamp((f - 3653) / 23); const fallK = clamp((f - 3677) / 13);
      return [A('YOU', [-8, lerp(lerp(-37.2, -38.9, up), -36.6, fallK)], Math.PI, f < 3677 ? {armL: [-2.6, 0, 0.2], armR: [-2.2, 0, -0.2], walk: f / 6, walkAmt: 0.6, expr: 'grin'} : {...ARMS_UP, expr: 'scared'}, {y: f < 3677 ? up * 3 : Math.max(-0.5, 3 - fallK * 3.5), noObst: true})]; }},
  {id: 'm2', a: 3698, b: 3752, lt: D, cam: still([-1.2, 2.0, -32.8], [-4, 2.2, -38.4], 46), hits: [{f0: 3730, p: [-4, 3, -40], face: 'z-', s: 4}],
    actors: (f) => { const b = f < 3730; const z = b ? lerp(-37.6, -39.5, clamp((f - 3698) / 32)) : lerp(-39.5, -36.4, ease.out(clamp((f - 3730) / 16)));
      const y = b ? 0.3 + 2.6 * Math.abs(Math.sin((f - 3698) / 32 * Math.PI * 1.5)) : Math.max(-0.5, 3 - (f - 3730) * 0.22);
      return [A('YOU', [-4, z], Math.PI, b ? {...ARMS_UP, expr: 'grin'} : {...SIT, expr: 'sleepy'}, {y, noObst: true})]; }},
  {id: 'm3', a: 3752, b: 3813, lt: D, cam: still([-4.6, 1.7, -33.4], [-8, 1.2, -37.6], 46), hits: [{f0: 3772, p: [-8, 1.3, -40], face: 'z-', s: 3}],
    actors: (f) => [A('YOU', [-8, f < 3772 ? lerp(-34.8, -35.4, (f - 3752) / 20) : lerp(-35.4, -34.6, ease.out(clamp((f - 3772) / 8)))], Math.PI, {armL: [-1.2, 0, 0.1], armR: [-1.2, 0, -0.1], hold: 'pole', expr: f < 3772 ? 'grin' : 'surprised'})]},
  {id: 'm4', a: 3813, b: 3857, lt: D, cam: still([-4.8, 1.6, -33.2], [-8, 0.6, -37.8], 44), hits: [{f0: 3835, p: [-8, 0.6, -40], face: 'z-', s: 3}], actors: () => []},
  {id: 'm5', a: 3857, b: 3966, lt: D, cam: still([-5.4, 1.6, -36.6], [-8, 1.45, -38.8], 38),
    actors: (f) => [A('YOU', [-8, -38.6], Math.PI, {expr: 'happy', armL: [-0.7, 0, 0.35], armR: [-0.7, 0, -0.35], elbowL: -1.0, elbowR: -1.0, head: f > 3900 ? [0.1, 0, 0.12] : [0, 0, 0]})]},
  {id: 'm6', a: 3966, b: 4100, lt: D, cam: C([[3966, [-5.4, 1.6, -36.6], [-8, 1.45, -38.8], 38], [4100, [-5.9, 1.6, -37.0], [-8, 1.5, -38.8], 32]]),
    actors: (f) => [A('YOU', [-8, -38.6], f < 4010 ? Math.PI : lerp(Math.PI, Math.PI * 0.6, clamp((f - 4010) / 10)), {expr: 'deadpan', look: f > 4020 ? [0.6, 0] : [0, 0]})]},
  {id: 'm7', a: 4100, b: 4204, lt: (f) => ['day', 'dusk', inv(4100, 4204, f)], radius: 999, vis: () => 0.45, cam: C([[4100, [50, 30, 50], [0, 4, 0], 40], [4204, [46, 34, 46], [0, 4, 0], 40]]), actors: () => [],
    over: [{t: 'clue', text: 'CLUE #2', sub: "IT'S NOT A WALL. IT'S A BOX.", from: 4104, to: 4200}]},
  // ================= BRAM'S CABIN (night 1) =================
  {id: 'p1', a: 4204, b: 4333, lt: N, night: 1, cam: C([[4204, [16.5, 2.0, -13.2], [21, 1.2, -17], 44], [4333, [23.2, 2.0, -19.6], [27.4, 1.2, -23.6], 44]]),
    actors: (f) => { const h = walker('HER', f, [[4204, 20.6, -16.6], [4320, 27.6, -24.0]], {expr: 'neutral', armL: [-0.9, 0, -0.5]}); const y = walker('YOU', f, [[4204, 20.41, -15.67], [4320, 27.41, -23.07]], {expr: 'surprised', armR: [-1.0, 0, 0.3]}); return [h, y]; },
    over: [{t: 'card', text: 'NIGHT 1', from: 4206, to: 4262, y: 160, size: 70}]},
  {id: 'p2', a: 4333, b: 4595, lt: N, night: 1, cam: (f) => f < 4454 ? still([28.45, 2.2, -23.93], [31.28, 1.45, -27.61], 34)() : still([27.4, 1.8, -27.9], [31.85, 1.5, -25.77], 40)(),
    actors: (f) => [A('BRAM', BRAM_B, f < 4454 ? CABIN.r : faceTo(BRAM_B, YOU_B), f < 4454 ? {armR: [-1.6, 0, 0.6], elbowR: -0.2, expr: 'neutral'} : {expr: 'happy', armL: [-1.2 + Math.sin(f / 6) * 0.3, 0, 0.4], armR: [-1.0, 0, -0.4]}),
      A('YOU', YOU_B, f < 4454 ? CABIN.r + Math.PI : faceTo(YOU_B, BRAM_B), {expr: 'wonder'}), A('HER', HER_B, f < 4454 ? CABIN.r + Math.PI : faceTo(HER_B, BRAM_B), {expr: 'neutral', ...CROSSED})]},
  {id: 'p3', a: 4595, b: 4812, lt: N, night: 1, cam: (f) => f < 4641 ? still([30.6, 1.7, -24.0], [28.73, 1.4, -26.34], 38)() : still([30.2, 1.7, -23.6], [31.85, 1.55, -25.77], 36)(),
    actors: (f) => { const look = f > 4735; return [A('BRAM', BRAM_B, look ? Math.PI / 2 - 0.3 : faceTo(BRAM_B, YOU_B), {expr: look ? 'neutral' : 'sad', armR: f > 4700 && f < 4740 ? [-2.4, 0, -0.3] : undefined, elbowR: -0.3}),
      A('YOU', YOU_B, look ? Math.PI / 2 - 0.4 : faceTo(YOU_B, BRAM_B), {expr: f < 4641 ? 'neutral' : 'wonder'}), A('HER', HER_B, look ? Math.PI / 2 - 0.5 : faceTo(HER_B, BRAM_B), {expr: 'neutral'})]; }},
  {id: 'p4', a: 4812, b: 5017, lt: N, night: 1, radius: 999, vis: (f) => inv(4812, 4870, f), cam: C([[4812, [22, 9, -28], [40, 5, -32], 46], [5017, [22.6, 9, -28.4], [40, 6, -32], 44]]), shake: [4905, 4915, 4925],
    actors: () => [A('BRAM', BRAM_B, Math.PI / 2 - 0.3, {expr: 'scared'}), A('YOU', YOU_B, Math.PI / 2 - 0.4, {expr: 'scared'}), A('HER', HER_B, Math.PI / 2 - 0.5, {expr: 'surprised'})],
    over: [{t: 'stamp', text: 'MIDNIGHT', from: 4816, to: 4868, y: 220}]},
  {id: 'p5', a: 5017, b: 5145, lt: N, night: 1, radius: 999, tw: (f) => f < 5040 ? 4904 : 4904 + Math.min(31, (f - 5040) * 0.5), vis: () => 0.8, cam: C([[5017, [-47, 4.0, -16.5], [-38.4, 3, -20], 44], [5145, [-46, 3.8, -17.2], [-38.4, 2.8, -20], 40]]), actors: () => []},
  {id: 'p6', a: 5145, b: 5331, lt: N, night: 1, cam: C([[5145, [30.2, 1.7, -23.6], [31.85, 1.55, -25.77], 38], [5331, [30.5, 1.65, -24.0], [31.85, 1.55, -25.77], 30]]),
    actors: (f) => [A('BRAM', BRAM_B, faceTo(BRAM_B, [30.2, -23.6]) - 0.3, {expr: f < 5265 ? 'sad' : 'scared', look: [0.3, 0]}), A('YOU', YOU_B, faceTo(YOU_B, BRAM_B), {expr: 'scared'}), A('HER', HER_B, faceTo(HER_B, BRAM_B), {expr: 'sad'})]},
  {id: 'p7', a: 5331, b: 5506, lt: N, night: 1, radius: 999, vis: () => 0.55, cam: C([[5331, [48, 26, 48], [0, 2, 0], 40], [5506, [44, 30, 44], [0, 2, 0], 40]]), actors: () => [],
    over: [{t: 'clue', text: 'CLUE #3', sub: 'THE TOWN IS SHRINKING', from: 5335, to: 5440}, {t: 'card', text: 'DAY 2', from: 5446, to: 5504}]},
];
