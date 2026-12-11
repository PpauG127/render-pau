// Builds the GitHub Actions matrix: which episodes/formats to render and how to
// split their frames across machines. Usage:
//   tsx engine/node/ci-plan.ts --episodes "two-islands-1000-years" --formats long,short --parts 20
//   tsx engine/node/ci-plan.ts --changed "civlab/experiments/x/episode.json civlab/experiments/x/short.json" --parts 20
import path from 'path';
import { resolveEpisode, readEpisode } from './load.js';

const args = process.argv.slice(2);
const opt = (k: string, d = '') => { const i = args.indexOf('--' + k); return i >= 0 ? args[i + 1] ?? d : d; };
const parts = +opt('parts', '20');
type Job = { ep: string; format: string };
const jobs: Job[] = [];
// folders starting with _ are sandboxes (never auto-rendered); a file named short*.json renders as a Short, anything else as a long video
const fmtOf = (file: string) => (path.basename(file).startsWith('short') ? 'short' : 'long');

if (opt('changed')) {
  for (const f of opt('changed').split(/\s+/).filter(f => /civlab\/experiments\/.+\/(episode|short[^/]*)\.json$/.test(f) && !/experiments\/_/.test(f))) {
    const rel = f.replace(/^civlab\/experiments\//, '');
    jobs.push({ ep: rel, format: fmtOf(rel) });
  }
} else {
  for (const e of opt('episodes').split(',').filter(Boolean)) {
    for (const fm of opt('formats', 'long').split(',').filter(Boolean)) {
      if (fm === 'short') {
        // prefer a dedicated short.json next to the episode
        const dir = path.dirname(resolveEpisode(e).file);
        let ep = e;
        try { resolveEpisode(path.join(dir, 'short.json')); ep = path.join(path.basename(dir), 'short.json'); } catch { /* use the episode itself */ }
        jobs.push({ ep, format: 'short' });
      } else jobs.push({ ep: e, format: fm });
    }
  }
}

const include: { job: string; ep: string; format: string; part: number; from: number; to: number }[] = [];
const outputs: { job: string; ep: string; format: string; id: string; frames: number; parts: number }[] = [];
for (const j of jobs) {
  const ep = readEpisode(resolveEpisode(j.ep).file);
  const win = j.format === 'short' && ep.shortWindow ? ep.shortWindow : { from: 0, to: ep.duration };
  const N = Math.round((win.to - win.from) * (ep.fps ?? 30));
  const P = j.format === 'short' ? Math.max(2, Math.round(parts / 4)) : parts;
  const per = Math.ceil(N / P);
  const job = `${ep.id}-${j.format}`;
  outputs.push({ job, ep: j.ep, format: j.format, id: ep.id, frames: N, parts: Math.ceil(N / per) });
  for (let i = 0; i * per < N; i++) include.push({ job, ep: j.ep, format: j.format, part: i, from: i * per, to: Math.min(N, (i + 1) * per) });
}
console.log('matrix=' + JSON.stringify({ include }));
console.log('jobs=' + JSON.stringify({ include: outputs }));
console.log('count=' + include.length);
