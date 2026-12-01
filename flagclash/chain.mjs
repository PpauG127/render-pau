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
  let d = null;
  for (let s = 1; s < 3000 && !d; s++) { const x = G.simDuel([US, IN], s * 13); const sc = x.extra.score, diff = sc[US] - sc[IN]; const leadIndia = x.extra.shots.some(q => q.sc[IN] > q.sc[US]); const tieLate = x.extra.shots.slice(-4).some(q => q.sc[IN] === q.sc[US] || q.sc[IN] > q.sc[US]); if (diff >= 1 && diff <= 2 && leadIndia && tieLate) d = x; }
  if (!d) throw new Error('sin duelo');
  if (log) console.log('duel', d.endT.toFixed(1), d.extra.score[US], '-', d.extra.score[IN]);
  res.push({ key: 'duel', r: d });
  return res;
}
if (process.argv[1].endsWith('chain.mjs')) { const t0 = Date.now(); buildChain(); console.log((Date.now() - t0) / 1000 + 's'); }
