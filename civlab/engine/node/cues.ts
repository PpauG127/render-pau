// Turns the chronicle into a list of timed sound cues for audio/mix.py.
// Only events the camera can see make noise; similar sounds are throttled.
import type { Loaded } from './load.js';
import { P } from '../core/proj.js';

export interface Cue { t: number; sfx: string; gain: number; pan: number }
export interface CueSheet {
  duration: number; fps: number;
  music?: string; musicVolume: number; narration?: string; episodeDir: string;
  ambience: { t: number; sea: number; wind: number; birds: number; rain: number }[];
  events: Cue[];
}

export function buildCues(L: Loaded, win: { from: number; to: number }): CueSheet {
  const { scene, ch, ep } = L;
  const events: Cue[] = [];
  const last: Record<string, number> = {};
  const add = (t: number, sfx: string, gain: number, pan = 0, gap = 0) => {
    if (t < win.from || t > win.to) return;
    if (gap && last[sfx] != null && t - last[sfx] < gap) return;
    last[sfx] = t; events.push({ t: +(t - win.from).toFixed(3), sfx, gain, pan: Math.max(-1, Math.min(1, pan)) });
  };
  const onScreen = (t: number, x: number, y: number): [boolean, number, number] => {
    const c = scene.cam.at(t); const [sx, sy] = P(x, y);
    const px = (sx - c.x) * c.zoom / scene.W * 2, py = (sy - c.y) * c.zoom / scene.H * 2;
    const vis = Math.abs(px) < 1.1 && Math.abs(py) < 1.1;
    return [vis, px, Math.min(1, 40 / c.view)];
  };
  for (const e of ch.log) {
    const civ = ch.civs[e.civ];
    const [vis, pan, near] = e.x != null ? onScreen(e.t, e.x, e.y!) : onScreen(e.t, civ.cx, civ.cy);
    if (e.sfx) { add(e.t, e.sfx, 0.9, pan); continue; }
    switch (e.kind) {
      case 'build': if (vis && e.text !== 'farm') add(e.t + 0.1, 'hammer', 0.3 * near, pan, 0.9); break;
      case 'built': if (vis) add(e.t, 'pop', 0.35 * near, pan, 0.4); break;
      case 'restyle': if (vis) add(e.t, 'pop', 0.25 * near, pan, 0.4); break;
      case 'era': add(e.t - 1.4, 'riser', 0.55, pan); add(e.t, 'fanfare', 0.75, pan); break;
      case 'coins': add(e.t, 'coins', vis ? 0.7 : 0.35, pan); break;
      case 'crisis': add(e.t, 'boom', 0.8, pan); break;
      case 'boom': add(e.t, 'fanfare', 0.5, pan); break;
      case 'disaster': add(e.t, 'thunder', 0.8, pan); break;
      case 'trade': case 'bridge': add(e.t, 'whoosh', 0.6, pan); add(e.t + 0.2, 'chime', 0.5, pan); break;
      case 'tech': add(e.t, 'chime', 0.6, pan); break;
      case 'spawn': add(e.t, 'chime', 0.4, pan); break;
    }
    if (e.text && ['era', 'tech', 'trade', 'crisis', 'boom', 'disaster', 'spawn', 'bridge'].includes(e.kind)) add(e.t, 'ui', 0.35, 0, 0.3);
  }
  for (const b of ch.buildings) if (b.burnFrom != null) add(b.burnFrom, 'fire', 0.5, 0, 1);
  const keys = L.format === 'short' && ep.cameraShort?.length ? ep.cameraShort : ep.camera!;
  for (const k of keys) if (k.cut && k.t > 0) add(k.t - 0.25, 'whoosh', 0.45);
  for (const tx of ep.texts!) {
    if (tx.format && tx.format !== L.format) continue;
    if (tx.style === 'title') add(tx.t, 'hit', 0.7); else if (tx.style === 'chapter') add(tx.t, 'whoosh', 0.5);
  }
  for (const w of ch.weather) if (w.kind === 'storm') for (let t = w.t0 + 1.5; t < w.t1; t += 2.7) add(t, 'thunder', 0.45, 0, 1.5);

  const ambience: CueSheet['ambience'] = [];
  for (let t = win.from; t <= win.to; t += 0.5) {
    const c = scene.cam.at(t); const far = Math.min(1, c.view / 60);
    let rain = 0; for (const w of ch.weather) if (t >= w.t0 && t <= w.t1 && w.kind !== 'snow') rain = 1;
    ambience.push({ t: +(t - win.from).toFixed(2), sea: 0.35 + 0.35 * far, wind: 0.15 + 0.35 * far, birds: 0.45 * (1 - far), rain });
  }
  events.sort((a, b) => a.t - b.t);
  return { duration: win.to - win.from, fps: ep.fps!, music: ep.audio?.music, musicVolume: ep.audio?.musicVolume ?? 0.32, narration: ep.audio?.narration, episodeDir: L.dir, ambience, events };
}
