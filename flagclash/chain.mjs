import * as G from './games4.mjs';
export function buildChain(log = true) {
  const US = 0, IN = 1;
  const plan = [['laser', G.simLaser, 28, [18, 50]], ['track', G.simTrack, 25, [36, 55]], ['rings', G.simRings, 22, [35, 62]], ['funnel', G.simFunnel, 19, [22, 50]], ['race', G.simRace, 16, [22, 40]], ['bomb', G.simBomb, 13, [30, 50]], ['royale', G.simRoyale, 10, [12, 40]], ['hill', G.simHill, 7, [20, 50]], ['floor', G.simFloor, 5, [14, 48]], ['spinner', G.simSpinner, 2, [18, 48]]];
  let ids = G.TEAMS.map((_, i) => i); const res = [];
  plan.forEach(([key, fn, keep, [lo, hi]], gi) => {
    let r = null;
    for (let s = 1; s < 400 && !r; s++) { const x = fn(ids, keep, s * 977 + gi * 31); if (x.endT && x.endT >= lo && x.endT <= hi && x.survivors.includes(US) && x.survivors.includes(IN)) r = x; }
    if (!r) throw new Error('sin semilla ' + key);
    if (log) console.log(key, ids.length, '->', keep, r.endT.toFixed(1), 'out:', r.out.map(i => G.TEAMS[i][1]).join(','));
    res.push({ key, r }); ids = r.survivors;
  });
  // --- reetiquetado (no cambia la física, solo quién es quién) ---
  const relabel = (r, m) => { const f = i => m.has(i) ? m.get(i) : i; r.ids = r.ids.map(f); r.out = r.out.map(f); r.survivors = r.survivors.map(f);
    for (const e of r.ev) for (const k of ['ball', 'by', 'winner', 'from', 'to', 'id']) if (typeof e[k] === 'number' && m.has(e[k])) e[k] = m.get(e[k]); return r; };
  // 1) España aguanta hasta la 3ª ronda: se intercambia con un eliminado de la ronda 3
  const ES = G.TEAMS.findIndex(t => t[0] === 'es');
  if (res[0].r.out.includes(ES)) { const X = res[2].r.out.find(i => i !== US && i !== IN); const m = new Map([[ES, X], [X, ES]]); for (const k of [0, 1, 2]) relabel(res[k].r, m); }
  // 2) el embudo se sustituye por SPIKE RAIN, que elimina a los mismos 3 países
  { const fi = res.findIndex(x => x.key === 'funnel'); if (fi >= 0) { const F = res[fi].r, ids3 = F.ids; let sp = null;
      for (let s = 1; s < 600 && !sp; s++) { const x = G.simSpikes(ids3, F.survivors.length, s * 977 + 7); if (x.endT && x.endT >= 20 && x.endT <= 40 && x.survivors.includes(US) && x.survivors.includes(IN)) sp = x; }
      if (!sp) throw new Error('sin semilla spikes');
      const lab = new Map(ids3.map(i => [i, i])); sp.out.forEach((a, i) => { const b = F.out[i]; if (a === b) return; const ka = [...lab].find(([, v]) => v === a)[0], kb = [...lab].find(([, v]) => v === b)[0]; lab.set(ka, b); lab.set(kb, a); });
      relabel(sp, lab); sp.survivors = F.survivors.slice(); res[fi] = { key: 'spikes', r: sp };
      if (log) console.log('spikes', ids3.length, '->', sp.survivors.length, sp.endT.toFixed(1), 'out:', sp.out.map(i => G.TEAMS[i][1]).join(',')); } }
  // 3) Argentina y México (mucha audiencia) no caen al principio: se intercambian con países que caen tarde
  for (const [code, gi] of [['mx', 8], ['ar', 7]]) { const C = G.TEAMS.findIndex(t => t[0] === code); const g0 = res.findIndex(x => x.r.out.includes(C)); if (g0 < 0 || g0 >= gi) continue;
    const X = res[gi].r.out.find(i => i !== US && i !== IN && i !== ES && !res.slice(0, gi).some(x => x.r.out.includes(i))); if (X === undefined) continue;
    const m = new Map([[C, X], [X, C]]); for (let k = 0; k <= gi; k++) relabel(res[k].r, m);
    if (log) console.log('swap', G.TEAMS[C][1], '<->', G.TEAMS[X][1], 'rondas 1..' + (gi + 1)); }
  let d = null;
  for (let s = 1; s < 3000 && !d; s++) { const x = G.simDuel([US, IN], s * 13); const sc = x.extra.score, diff = sc[US] - sc[IN]; const leadIndia = x.extra.shots.some(q => q.sc[IN] > q.sc[US]); const tieLate = x.extra.shots.slice(-4).some(q => q.sc[IN] === q.sc[US] || q.sc[IN] > q.sc[US]); if (diff >= 1 && diff <= 2 && leadIndia && tieLate) d = x; }
  if (!d) throw new Error('sin duelo');
  if (log) console.log('duel', d.endT.toFixed(1), d.extra.score[US], '-', d.extra.score[IN]);
  res.push({ key: 'duel', r: d });
  return res;
}
if (process.argv[1].endsWith('chain.mjs')) { const t0 = Date.now(); buildChain(); console.log((Date.now() - t0) / 1000 + 's'); }
