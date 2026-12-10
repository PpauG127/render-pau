// Turns the chronicle into a list of timed sound cues for audio/mix.py.
// Only events the camera can see make noise; similar sounds are throttled.
import type { Loaded } from './load.js';
import { P } from '../core/proj.js';

export interface Cue { t: number; sfx: string; gain: number; pan: number }
export interface CueSheet {
  duration: number; fps: number;
  music?: string; musicVolume: number; narration?: string; episodeDir: string;
  ambience: { t: number; sea: number; wind: number; birds: number; rain: number; night: number }[];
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
    switch (e.kind) {
      case 'war': add(e.t, 'horn', 0.8, pan); add(e.t, 'boom', 0.5, pan); break;
      case 'victory': add(e.t, 'fanfare', 0.8, pan); break;
      case 'conquest': add(e.t, 'fanfare', 0.6, pan); add(e.t + 0.3, 'coins', 0.5, pan); break;
      case 'fortify': add(e.t, 'hammer', 0.5, pan); add(e.t + 1, 'hammer', 0.4, pan); break;
      case 'migrate': add(e.t, 'whoosh', 0.5, pan); break;
      case 'plague': add(e.t, 'boom', 0.5, pan); break;
      case 'abandon': if (vis) add(e.t + 1.4, 'pop', 0.2 * near, pan, 0.6); break;
    }
    if (e.text && ['era', 'tech', 'trade', 'crisis', 'boom', 'disaster', 'spawn', 'bridge', 'war', 'victory', 'conquest', 'plague', 'migrate', 'fortify', 'peace'].includes(e.kind)) add(e.t, 'ui', 0.35, 0, 0.3);
  }
  for (const b of ch.buildings) if (b.burnFrom != null) add(b.burnFrom, 'fire', 0.5, 0, 1);
  // battles: horn, then a bed of clashes / gunfire / lasers and explosions
  for (const bt of ch.battles) {
    const [vis, pan] = onScreen(bt.tFight0, bt.x, bt.y);
    add(bt.tFight0, 'horn', 0.6, pan);
    const era = Math.max(bt.eraA, bt.eraB), snd = era <= 2 ? 'clash' : era === 5 ? 'laser' : 'shot';
    for (let t = bt.tFight0 + 0.1; t < bt.tFight1; t += era <= 2 ? 0.22 : 0.16) {
      const h = Math.abs(Math.sin(t * 91.7 + bt.id)) ;
      if (h < 0.35) continue;
      add(t + h * 0.08, snd, (vis ? 0.5 : 0.2) * (0.5 + h * 0.5), pan + (h - 0.5) * 0.6);
      if (era === 2 && h > 0.9) add(t, 'clash', 0.3, pan);
    }
    if (era >= 2) for (let t = bt.tFight0 + 1; t < bt.tFight1; t += 1.3) add(t + 0.9, 'blast', vis ? 0.55 : 0.25, pan + Math.sin(t) * 0.4);
  }
  for (const e of ch.effects) {
    const [, pan] = onScreen(e.t, e.x, e.y);
    if (e.kind === 'meteor') { add(e.t, 'whoosh', 0.7, pan); add(e.t + 1.6, 'bigboom', 1, pan); add(e.t + 1.6, 'blast', 0.8, pan); }
    if (e.kind === 'explosion') { add(e.t, 'blast', 0.9, pan); add(e.t, 'bigboom', 0.7, pan); }
    if (e.kind === 'quake' || e.kind === 'volcano') { for (let t = e.t; t < e.t + e.dur; t += 2.4) add(t, 'rumble', 0.8, pan); if (e.kind === 'volcano') add(e.t, 'bigboom', 0.9, pan); }
  }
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
    let night = 0; for (const n of ch.night) if (t >= n.t0 && t <= n.t1) night = 1;
    ambience.push({ t: +(t - win.from).toFixed(2), sea: 0.35 + 0.35 * far, wind: 0.15 + 0.35 * far, birds: 0.45 * (1 - far), rain, night });
  }
  events.sort((a, b) => a.t - b.t);
  return { duration: win.to - win.from, fps: ep.fps!, music: ep.audio?.music, musicVolume: ep.audio?.musicVolume ?? 0.32, narration: ep.audio?.narration, episodeDir: L.dir, ambience, events };
}
