// Browser preview: same engine, drawn live in a <canvas>. Scrub, play, switch
// format, reload the episode JSON after editing it — no video render needed.
import { setPlatform } from '../core/platform.js';
import { normalize, type Episode, type FormatId } from '../config/schema.js';
import { generateWorld } from '../world/generate.js';
import { bakeTerrain } from '../world/terrain.js';
import { terrainStages } from '../world/terraform.js';
import { autoCamera } from '../scene/autodirector.js';
import { simulate, type Chronicle } from '../sim/sim.js';
import { Scene } from '../scene/frame.js';
import { clearSpriteCache } from '../art/sprites.js';
import { registerFlow, type FlowEntry } from '../art/flow.js';

async function loadFlowArt() {
  try {
    const m = await (await fetch('../assets/sprites/flow/manifest.json')).json() as Record<string, FlowEntry[]>;
    await Promise.all(Object.entries(m).flatMap(([type, list]) => list.map(e => new Promise<void>(res => {
      const img = new Image(); img.onload = () => { const c = document.createElement('canvas'); c.width = img.width; c.height = img.height; c.getContext('2d')!.drawImage(img, 0, 0); registerFlow(type, { ...e, w: img.width, h: img.height }, c); res(); };
      img.onerror = () => res(); img.src = '../assets/sprites/flow/' + e.file;
    }))));
  } catch { /* no Flow art: procedural fallback */ }
}

setPlatform({ createCanvas: (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; } });

const $ = (id: string) => document.getElementById(id) as any;
const canvas = $('view') as HTMLCanvasElement, g = canvas.getContext('2d')!;
let scene: Scene | null = null, ch: Chronicle | null = null, ep: Episode | null = null;
let t = 0, playing = false, speed = 1, last = 0, format: FormatId = 'long';
let cache: { key: string; world: any; tex: any } | null = null;

async function readEpisode(path: string): Promise<Episode> {
  const raw = await (await fetch(path + '?v=' + Date.now())).json();
  if (!raw.extends) return raw;
  const parent = await readEpisode(path.replace(/[^/]+$/, '') + raw.extends);
  const { extends: _x, ...rest } = raw; void _x;
  return { ...parent, ...rest };
}

async function load() {
  const name = $('episode').value.trim();
  const path = name.endsWith('.json') ? `../experiments/${name}` : `../experiments/${name}/episode.json`;
  $('status').textContent = 'Loading…';
  await new Promise(r => setTimeout(r, 10));
  try {
    const t0 = performance.now();
    ep = normalize(await readEpisode(path));
    const key = JSON.stringify([ep.world, ep.seed]);
    if (!cache || cache.key !== key) { const world = generateWorld(ep.world, ep.seed); cache = { key, world, tex: bakeTerrain(world) }; }
    ch = simulate(ep, cache.world);
    build();
    $('scrub').max = ep.duration; t = Math.min(t, ep.duration);
    $('status').textContent = `${ep.id} · ${ch.buildings.length} buildings · ${Math.round(performance.now() - t0)} ms`;
    events();
  } catch (e: any) { $('status').textContent = 'Error: ' + e.message; console.error(e); }
}

function build() {
  if (!ch || !ep || !cache) return;
  clearSpriteCache();
  if ((ep as any).autoCamera) { const A = autoCamera(ch, ep); ep.camera = A.camera; if (!(ep as any).camera2?.length) (ep as any).camera2 = A.camera2; ep.ui = [...(ep.ui ?? []), ...A.ui].sort((a: any, b: any) => a.t - b.t); }
  scene = new Scene(ch, cache.tex, ep, format);
  scene.stages = terrainStages(ep, cache.world, cache.tex);
  canvas.width = scene.W; canvas.height = scene.H;
  canvas.style.aspectRatio = `${scene.W} / ${scene.H}`;
}

function events() {
  if (!ch) return;
  const list = $('events'); list.innerHTML = '';
  for (const e of ch.log.filter(e => e.text && e.kind !== 'build' && e.kind !== 'built')) {
    const li = document.createElement('li');
    li.textContent = `${e.t.toFixed(1)}s · ${e.text}`; li.onclick = () => { t = Math.max(0, e.t - 1); };
    list.appendChild(li);
  }
}

function frame(now: number) {
  const dt = Math.min(0.1, (now - last) / 1000); last = now;
  if (playing && ep) { t += dt * speed; if (t > ep.duration) { t = ep.duration; playing = false; } }
  if (scene && ch) {
    scene.draw(g as any, t);
    $('scrub').value = t; $('time').textContent = `${t.toFixed(2)}s · year ${Math.floor(ch.year(t))} · frame ${Math.round(t * (ep?.fps ?? 30))}`;
  }
  requestAnimationFrame(frame);
}

$('load').onclick = load;
$('play').onclick = () => { playing = !playing; $('play').textContent = playing ? '❚❚' : '▶'; };
$('scrub').oninput = (e: any) => { t = +e.target.value; };
$('format').onchange = (e: any) => { format = e.target.value; build(); };
$('speed').onchange = (e: any) => { speed = +e.target.value; };
addEventListener('keydown', e => {
  if (e.target instanceof HTMLInputElement && e.target.type === 'text') return;
  if (e.code === 'Space') { e.preventDefault(); $('play').click(); }
  if (e.code === 'ArrowRight') t += e.shiftKey ? 10 : 1;
  if (e.code === 'ArrowLeft') t = Math.max(0, t - (e.shiftKey ? 10 : 1));
  if (e.code === 'KeyR') load();
});
const q = new URLSearchParams(location.search);
if (q.get('ep')) $('episode').value = q.get('ep');
if (q.get('format')) { format = q.get('format') as FormatId; $('format').value = format; }
if (q.get('t')) t = +q.get('t')!;
loadFlowArt().then(load).then(() => requestAnimationFrame(frame));
