// Automatic camera ("camera": "auto"): turns the chronicle into shots, so a new episode
// only needs its world, civs and narration. Big moments get the camera first; gaps are
// filled with tours of each civilization; decades get a wide establishing shot.
import type { Chronicle } from '../sim/sim.js';
import type { CameraKey, Episode } from '../config/schema.js';
import { hash01 } from '../core/rng.js';

const PRIO: Record<string, number> = {
  campaign: 10, war: 9, conquest: 9, revolt: 8, winner: 9, barrier: 10, ruler: 5, founderDeath: 7, age: 7, disaster: 7, plague: 6,
  victory: 6, discovery: 5, tech: 4, era: 6, drought: 5, riot: 5, crisis: 5, boom: 3, discover: 4, resources: 3, alliance: 4,
  peace: 4, faith: 3, birth: 3, spawn: 2, trade: 2, bridge: 3, fortify: 3,
};
const VIEW: Record<string, number> = { war: 15, campaign: 16, conquest: 10, revolt: 10, ruler: 7, founderDeath: 5, age: 22, disaster: 10, plague: 9, discovery: 7, tech: 7, era: 9, birth: 5, faith: 9, alliance: 16, peace: 16, boom: 9, drought: 11, riot: 7 };

export interface AutoCfg { hookEnd?: number; minGap?: number; maxShot?: number; splitEvery?: number; splitFor?: number }

export function autoCamera(ch: Chronicle, ep: Episode): { camera: CameraKey[]; camera2: CameraKey[]; ui: any[] } {
  const cfg: AutoCfg = typeof (ep as any).autoCamera === 'object' ? (ep as any).autoCamera : {};
  const H = cfg.hookEnd ?? 20, gap = cfg.minGap ?? 3.6, maxShot = cfg.maxShot ?? 7, D = ep.duration;
  const civs = ch.civs.filter(c => !((ep.civs[c.idx] as any)?._splinter) && !((ep.civs[c.idx] as any)?._bandit));
  const tgt = (ci: number) => `civ:${ch.civs[ci].id}`;
  const alive = (ci: number, t: number) => ch.civs[ci].appearsAt <= t && ch.stat(ci, 'pop', t) > 1;
  type Shot = { t: number; key: CameraKey; p: number };
  const shots: Shot[] = [];
  // hook: close on the first civ, then the second, then the whole world
  shots.push({ t: 0, p: 99, key: { t: 0, target: tgt(civs[0].idx), view: 6 } });
  if (civs[1]) shots.push({ t: H * 0.3, p: 99, key: { t: H * 0.3, target: tgt(civs[1].idx), view: 7, cut: true } });
  shots.push({ t: H * 0.6, p: 99, key: { t: H * 0.6, target: 'world', cut: true } });
  // battles: approach, close fight, wider
  ch.battles.forEach((b, i) => {
    if (b.tArrive < H) return;
    shots.push({ t: b.tArrive - 1.2, p: 9, key: { t: b.tArrive - 1.2, target: `battle:${i}`, view: 13, cut: true } });
    shots.push({ t: b.tFight0 + 0.4, p: 9, key: { t: b.tFight0 + 0.4, target: `battle:${i}`, view: 8 } });
    shots.push({ t: (b.tFight0 + b.tFight1) / 2, p: 8, key: { t: (b.tFight0 + b.tFight1) / 2, target: `battle:${i}`, view: 11 } });
  });
  // effects with a position
  for (const e of ch.effects) if (e.t >= H && ['meteor', 'volcano', 'nuke', 'tornado', 'blackhole', 'monster', 'lava', 'skythreat', 'explosion'].includes(e.kind))
    shots.push({ t: e.t - 0.8, p: 8, key: { t: e.t - 0.8, x: e.kind === 'monster' || e.kind === 'skythreat' ? ch.civs[e.civ].cx : e.x, y: e.kind === 'monster' || e.kind === 'skythreat' ? ch.civs[e.civ].cy : e.y, view: e.kind === 'nuke' ? 20 : 12, cut: true } });
  // log beats
  for (const e of ch.log) {
    const p = PRIO[e.kind]; if (p == null || e.t < H || e.t > D - 2) continue;
    if (e.civ < 0 || !ch.civs[e.civ]) continue;
    const key: CameraKey = e.x != null && e.kind !== 'discovery' ? { t: e.t - 0.6, x: e.x, y: e.y, view: VIEW[e.kind] ?? 9 } : { t: e.t - 0.6, target: tgt(e.civ), view: VIEW[e.kind] ?? 9 };
    if (e.kind === 'age') { key.target = 'world'; delete key.x; delete key.y; delete key.view; }
    shots.push({ t: e.t - 0.6, p, key: { ...key, cut: true } });
  }
  // decades: wide shot
  const yrs = ep.time!; const y0 = yrs[0].year, y1 = yrs[yrs.length - 1].year, step = (y1 - y0) > 400 ? 50 : (y1 - y0) > 150 ? 25 : 10;
  for (let y = Math.ceil((y0 + 1) / step) * step; y < y1; y += step) {
    let t = -1; for (let i = 0; i + 1 < yrs.length; i++) if (yrs[i + 1].year >= y && yrs[i + 1].year > yrs[i].year) { t = yrs[i].t + (y - yrs[i].year) / (yrs[i + 1].year - yrs[i].year) * (yrs[i + 1].t - yrs[i].t); break; }
    if (t > H) shots.push({ t: t - 0.3, p: 6, key: { t: t - 0.3, target: 'world', cut: true } });
  }
  // pick: higher priority wins inside the minimum gap
  shots.sort((a, b) => a.t - b.t);
  const picked: Shot[] = [];
  for (const s of shots) {
    const last = picked[picked.length - 1];
    if (!last || s.t - last.t >= gap || s.p >= 99) picked.push(s);
    else if (s.p > last.p && last.p < 99) picked[picked.length - 1] = s;
  }
  // fill long gaps with tours of the civs (alternating), slow push-ins
  const out: CameraKey[] = [];
  let tour = 0;
  for (let i = 0; i < picked.length; i++) {
    out.push(picked[i].key);
    const tEnd = picked[i + 1]?.t ?? D;
    let t = picked[i].t + maxShot;
    while (t < tEnd - 2.5) {
      const cands = civs.filter(c => alive(c.idx, t)); if (!cands.length) break;
      const c = cands[tour++ % cands.length], v = 6 + hash01(t, 3) * 7;
      out.push({ t, target: tgt(c.idx), view: v, cut: true, drift: 0.15 });
      out.push({ t: t + 0.1, target: tgt(c.idx), view: v * 0.85 });
      t += maxShot;
    }
  }
  out.push({ t: D, target: 'world' });
  out.sort((a, b) => a.t - b.t);
  // split screen every so often when there are two main civs
  const camera2: CameraKey[] = [], ui: any[] = [];
  if (civs.length === 2 && (cfg.splitEvery ?? 75) > 0) {
    const every = cfg.splitEvery ?? 75, len = cfg.splitFor ?? 7;
    for (let t = H + every * 0.5; t < D - 60; t += every) {
      ui.push({ t, show: ['split'] }, { t: t + len, hide: ['split'] });
      out.push({ t, target: tgt(civs[0].idx), view: 9, cut: true }, { t: t + len, target: 'world', cut: true });
      camera2.push({ t, target: tgt(civs[1].idx), view: 9, cut: true });
    }
    out.sort((a, b) => a.t - b.t);
    // drop keys that fall inside split windows (except the split's own)
    for (const u of ui.filter(u => u.show)) for (let k = out.length - 1; k >= 0; k--) if (out[k].t > u.t + 0.05 && out[k].t < u.t + len - 0.05) out.splice(k, 1);
  }
  return { camera: out, camera2, ui };
}
