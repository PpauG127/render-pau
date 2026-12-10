// Command line entry point (Node). Usage:
//   tsx engine/node/cli.ts sheet  <episode> [--format long|short] [--n 12] [--out sheet.jpg] [--times 0,10,20]
//   tsx engine/node/cli.ts still  <episode> <seconds> [--format] [--out still.png]
//   tsx engine/node/cli.ts render <episode> [--format] [--from 0] [--to 480] [--out part.mp4] [--scale 1]
//   tsx engine/node/cli.ts plan   <episode> [--format] [--parts 20]   → GitHub Actions matrix JSON
//   tsx engine/node/cli.ts cues   <episode> [--format] [--out cues.json]
//   tsx engine/node/cli.ts bench  <episode> [--format]
// <episode> is a folder in experiments/ (or a path to an episode.json).
import fs from 'fs';
import path from 'path';
import { spawn } from 'child_process';
import { createCanvas } from '@napi-rs/canvas';
import { initNode, ROOT } from './platform-node.js';
import { settle, pending } from '../core/platform.js';
import { load } from './load.js';
import { buildCues } from './cues.js';
import { loadFlowArt } from './overrides.js';
import type { FormatId } from '../config/schema.js';

const args = process.argv.slice(2);
const cmd = args[0], epArg = args[1];
const opt = (k: string, d?: string) => { const i = args.indexOf('--' + k); return i >= 0 ? args[i + 1] : d; };
const format = (opt('format', 'long') as FormatId);

async function main() {
  if (!cmd || !epArg) { console.log(fs.readFileSync(new URL(import.meta.url)).toString().split('\n').slice(0, 9).join('\n')); return; }
  initNode();
  await loadFlowArt();
  const t0 = Date.now();
  const L = load(epArg, format);
  const { scene, ep } = L;
  const fps = ep.fps!;
  const win = format === 'short' && ep.shortWindow ? ep.shortWindow : { from: 0, to: ep.duration };
  const log = (...a: unknown[]) => console.error(...a);
  await settle();
  const warm = createCanvas(scene.W, scene.H); scene.draw(warm.getContext('2d') as any, win.from + 1); await settle();
  log(`[civlab] ${ep.id} ${format} ready in ${Date.now() - t0} ms (${L.ch.buildings.length} buildings)`);

  if (cmd === 'still') {
    const t = +args[2]; const c = createCanvas(scene.W, scene.H); scene.draw(c.getContext('2d') as any, t); await settle(); scene.draw(c.getContext('2d') as any, t);
    const out = opt('out', `/tmp/still_${t}.png`)!; fs.writeFileSync(out, out.endsWith('.jpg') ? c.toBuffer('image/jpeg', 88) : c.toBuffer('image/png')); log('wrote', out); return;
  }
  if (cmd === 'sheet') {
    const times = opt('times') ? opt('times')!.split(',').map(Number) : Array.from({ length: +opt('n', '12')! }, (_, i) => win.from + (win.to - win.from) * (i + 0.5) / +opt('n', '12')!);
    const cols = format === 'short' ? 6 : 4, tw = format === 'short' ? 270 : 480, th = format === 'short' ? 480 : 270;
    const rows = Math.ceil(times.length / cols);
    const sheet = createCanvas(cols * tw, rows * (th + 26)); const sg = sheet.getContext('2d');
    sg.fillStyle = '#111'; sg.fillRect(0, 0, sheet.width, sheet.height);
    const c = createCanvas(scene.W, scene.H); const g = c.getContext('2d') as any;
    for (const t of times) { scene.draw(g, t); await settle(); }
    times.forEach((t, i) => {
      scene.draw(g, t);
      const x = (i % cols) * tw, y = Math.floor(i / cols) * (th + 26);
      sg.drawImage(c, x, y + 26, tw, th); sg.fillStyle = '#fff'; sg.font = '18px FredokaB'; sg.fillText(`t=${t.toFixed(1)}s  year ${Math.floor(L.ch.year(t))}`, x + 8, y + 19);
    });
    const out = opt('out', '/tmp/sheet.jpg')!; fs.writeFileSync(out, sheet.toBuffer('image/jpeg', 85)); log('wrote', out); return;
  }
  if (cmd === 'plan') {
    const N = Math.round((win.to - win.from) * fps), P = +opt('parts', '20')!;
    const per = Math.ceil(N / P);
    const include = Array.from({ length: P }, (_, i) => ({ part: i, from: i * per, to: Math.min(N, (i + 1) * per) })).filter(p => p.from < p.to);
    console.log(JSON.stringify({ frames: N, include })); return;
  }
  if (cmd === 'cues') {
    const cues = buildCues(L, win);
    const out = opt('out', '/tmp/cues.json')!; fs.writeFileSync(out, JSON.stringify(cues, null, 1)); log(`wrote ${cues.events.length} cues to ${out}`); return;
  }
  if (cmd === 'bench') {
    const c = createCanvas(scene.W, scene.H); const g = c.getContext('2d') as any;
    for (const t of [win.from + 1, (win.from + win.to) / 2, win.to - 1]) { scene.draw(g, t); await settle(); const a = Date.now(); for (let i = 0; i < 10; i++) { scene.draw(g, t + i / fps); (c as any).data(); } log(`t=${t}: ${((Date.now() - a) / 10).toFixed(1)} ms/frame`); }
    return;
  }
  if (cmd === 'render') {
    // frames are numbered from the start of the window; --from/--to are frame indices
    const N = Math.round((win.to - win.from) * fps);
    const f0 = +opt('from', '0')!, f1 = Math.min(N, +opt('to', String(N))!);
    const out = opt('out', path.join(ROOT, 'out', `${ep.id}_${format}.mp4`))!;
    fs.mkdirSync(path.dirname(out), { recursive: true });
    const sc = +opt('scale', '1')!; const W = Math.round(scene.W * sc / 2) * 2, H = Math.round(scene.H * sc / 2) * 2;
    const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', `${W}x${H}`, '-r', String(fps), '-i', '-',
      '-c:v', 'libx264', '-preset', opt('preset', 'veryfast')!, '-crf', opt('crf', '17')!, '-pix_fmt', 'yuv420p', '-r', String(fps), out], { stdio: ['pipe', 'inherit', 'inherit'] });
    const c = createCanvas(W, H); const g = c.getContext('2d') as any;
    if (sc !== 1) g.scale(sc, sc);
    const tStart = Date.now();
    for (let f = f0; f < f1; f++) {
      scene.draw(g, win.from + f / fps);
      // a sprite baked during this frame is still a canvas: wait for its image and redraw,
      // so every frame is drawn from identical sources whichever process renders it
      if (pending.size) { await settle(); scene.draw(g, win.from + f / fps); }
      const buf: Buffer = (c as any).data();
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
      if ((f - f0) % 150 === 0) log(`frame ${f}/${f1} (${((Date.now() - tStart) / Math.max(1, f - f0)).toFixed(0)} ms/f)`);
    }
    ff.stdin.end();
    await new Promise(r => ff.on('close', r));
    log(`done ${f1 - f0} frames in ${((Date.now() - tStart) / 1000).toFixed(1)} s → ${out}`);
    return;
  }
  throw new Error('unknown command ' + cmd);
}
main().catch(e => { console.error(e); process.exit(1); });
