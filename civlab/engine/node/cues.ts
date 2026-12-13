// Turns the chronicle into a list of timed sound cues for audio/mix.py.
// Only events the camera can see make noise; similar sounds are throttled.
import type { Loaded } from './load.js';
import { P } from '../core/proj.js';

export interface Cue { t: number; sfx: string; gain: number; pan: number }
export interface CueSheet {
  duration: number; fps: number;
  music?: string; musicVolume: number; narration?: string; episodeDir: string;
  musicPlan?: { t: number; track: string | null; vol?: number }[]; narrationClips?: { t: number; file: string; gain?: number }[];
  ambience: { t: number; sea: number; wind: number; birds: number; rain: number; night: number }[];
  events: Cue[];
}

export function buildCues(L: Loaded, win: { from: number; to: number }): CueSheet {
  const shift = <T extends { t: number }>(a?: T[]) => a?.map(x => ({ ...x, t: x.t - win.from }));
  if (L.town) {
    const e: any = L.ep;
    return { duration: win.to - win.from, fps: e.fps ?? 30, music: e.audio?.music, musicVolume: e.audio?.musicVolume ?? 0.3, narration: e.audio?.narration,
      musicPlan: shift(e.audio?.musicPlan), narrationClips: shift(e.audio?.narrationClips), episodeDir: L.dir, ambience: [], events: (L.scene as any).cues(win) };
  }
  const { scene, ch, ep } = L;
  const events: Cue[] = [];
  const last: Record<string, number> = {};
  const add = (t: number, sfx: string, gain: number, pan = 0, gap = 0) => {
    if (t < win.from || t > win.to) return;
    if (gap && last[sfx] != null && t - last[sfx] < gap) return;
    if (sfx === 'boom') gain *= 0.3; // the library boom is a long, very dense sample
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
  // head-to-head HUD: discovery cards, decade stamps, barrier, founders, final war
  const vs = scene.hud.versus;
  if (vs) {
    for (const c of vs.cards) { add(c.t0, 'unlock', 0.75, c.e.civ === 0 ? -0.5 : 0.5); }
    for (const d of vs.decadeTimes) { add(d.t - 0.45, 'decade', 0.85); }
  }
  for (const e of ch.log) {
    const pan = e.civ === 0 ? -0.4 : 0.4;
    switch (e.kind) {
      case 'age': add(e.t - 0.4, 'decade', 0.9); add(e.t, 'riser', 0.5); break;
      case 'faith': add(e.t, 'chime', 0.5, pan); break;
      case 'birth': add(e.t, 'chime', 0.45, pan); add(e.t + 0.15, 'pop', 0.35, pan); break;
      case 'ruler': add(e.t, (e.text ?? '').includes('has died') ? 'bell' : 'fanfare', 0.45, pan); break;
      case 'alliance': add(e.t, 'chime', 0.5, pan); break;
      case 'war': add(e.t, 'horn', 0.7, pan); break;
      case 'revolt': add(e.t, 'horn', 0.6, pan); add(e.t, 'boom', 0.5, pan); break;
      case 'barrier': add(e.t - 3.2, 'riser', 0.8); add(e.t, 'shatter', 1); add(e.t + 0.1, 'bigboom', 0.9); break;
      case 'founderDeath': add(e.t, 'bell', 0.8, pan); break;
      case 'drought': add(e.t, 'boom', 0.6, pan); add(e.t, 'ui', 0.35, 0); break;
      case 'riot': add(e.t, 'horn', 0.4, pan); break;
      case 'discover': case 'resources': add(e.t, 'chime', 0.6, pan); add(e.t, 'ui', 0.35, 0); break;
      case 'campaign': add(e.t, 'horn', 0.9, pan); add(e.t + 0.3, 'boom', 0.7); break;
      case 'winner': add(e.t, 'fanfare', 1, pan); break;
    }
  }
  if (ch.barrier) { // heartbeat in the final seconds before the barrier falls
    for (let t = ch.barrier.t - 9; t < ch.barrier.t - 0.6; t += t > ch.barrier.t - 4 ? 0.7 : 1.0) add(t, 'heartbeat', 0.55 + 0.3 * (1 - (ch.barrier.t - t) / 9));
  }
  // close-up work sounds: chopping / hammering / robot servos near the camera
  for (let t = win.from + 0.3; t < win.to; t += 0.55) {
    const c = scene.cam.at(t); if (c.view > 15) continue;
    const vill = scene.agents.villagers(t).filter(v => v.frame >= 5);
    if (!vill.length) continue;
    const v = vill[Math.floor(Math.abs(Math.sin(t * 77.1)) * vill.length) % vill.length];
    const [vis, pan, near] = onScreen(t, v.x, v.y); if (!vis) continue;
    add(t, v.sex === 'r' ? 'servo' : 'chop', 0.35 * near * (1 - c.view / 18), pan);
  }
  for (const b of ch.buildings) if (b.burnFrom != null) add(b.burnFrom, 'fire', 0.5, 0, 1);
  // battles: horn, then a bed of clashes / gunfire / lasers and explosions
  for (const bt of ch.battles) {
    const [vis, pan] = onScreen(bt.tFight0, bt.x, bt.y);
    add(bt.tFight0, 'horn', 0.6, pan);
    const era = Math.max(bt.eraA, bt.eraB), mixed = bt.eraA !== bt.eraB && Math.min(bt.eraA, bt.eraB) >= 3;
    const sndAt = (h: number) => mixed ? (h > 0.65 ? 'laser' : 'shot') : era <= 2 ? 'clash' : era === 5 ? 'laser' : 'shot';
    for (let t = bt.tFight0 + 0.1; t < bt.tFight1; t += era <= 2 ? 0.22 : 0.16) {
      const h = Math.abs(Math.sin(t * 91.7 + bt.id)) ;
      if (h < 0.35) continue;
      add(t + h * 0.08, sndAt(h), (vis ? 0.5 : 0.2) * (0.5 + h * 0.5), pan + (h - 0.5) * 0.6);
      if (era === 2 && h > 0.9) add(t, 'clash', 0.3, pan);
    }
    if (era >= 2) for (let t = bt.tFight0 + 1; t < bt.tFight1; t += 1.3) add(t + 0.9, 'blast', vis ? 0.55 : 0.25, pan + Math.sin(t) * 0.4);
  }
  for (const e of ch.effects) {
    const [, pan] = onScreen(e.t, e.x, e.y);
    if (e.kind === 'meteor') { add(e.t, 'whoosh', 0.7, pan); add(e.t + 1.6, 'bigboom', 1, pan); add(e.t + 1.6, 'blast', 0.8, pan); }
    if (e.kind === 'explosion') { add(e.t, 'blast', 0.9, pan); add(e.t, 'bigboom', 0.7, pan); }
    // god powers, monsters, terrain
    if (e.kind === 'tornado') for (let q = 0; q < e.dur; q += 1.8) add(e.t + q, 'whoosh', 0.8, pan);
    if (e.kind === 'lightning') { add(e.t, 'shot', 0.9, pan); add(e.t + 0.05, 'bigboom', 0.55, pan); }
    if (e.kind === 'nuke') { add(e.t, 'whoosh', 0.6, pan); add(e.t + 1.15, 'bigboom', 1, pan); add(e.t + 1.2, 'blast', 1, pan); add(e.t + 1.4, 'shatter', 0.6, pan); }
    if (e.kind === 'lava') { add(e.t, 'boom', 0.8, pan); for (let q = 1; q < e.dur; q += 2.5) add(e.t + q, 'fire', 0.5, pan); }
    if (e.kind === 'blackhole') { add(e.t - 1.5, 'riser', 0.8, pan); add(e.t, 'bigboom', 0.6, pan); for (let q = 1; q < e.dur; q += 2) add(e.t + q, 'whoosh', 0.6, pan); }
    if (e.kind === 'bless') { add(e.t, 'chime', 0.9, pan); add(e.t + 0.3, 'fanfare', 0.6, pan); }
    if (e.kind === 'curse') { add(e.t, 'bell', 0.8, pan); add(e.t, 'boom', 0.5, pan); }
    if (e.kind === 'vanish') { add(e.t, 'riser', 0.5, pan); add(e.t + 1.5, 'whoosh', 0.8, pan); }
    if (e.kind === 'acid') add(e.t, 'boom', 0.4, pan);
    if (e.kind === 'zombies') add(e.t, 'horn', 0.5, pan);
    if (e.kind === 'terraform') { add(e.t, 'boom', 0.9, pan); add(e.t + 0.3, 'bigboom', 0.6, pan); }
    if (e.kind === 'monster') {
      add(e.t, 'horn', 0.8, pan); add(e.t + 0.4, 'boom', 0.6, pan);
      for (let q = 1.5; q < e.dur; q += e.color === 'dragon' ? 1.8 : 2.2) add(e.t + q, e.color === 'dragon' ? 'fire' : 'hammer', 0.7, pan);
      if (e.count === 1) { add(e.t + e.dur, 'bigboom', 0.8, pan); add(e.t + e.dur + 0.4, 'fanfare', 0.7, pan); }
    }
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
  return { duration: win.to - win.from, fps: ep.fps!, music: ep.audio?.music, musicVolume: ep.audio?.musicVolume ?? 0.32, narration: ep.audio?.narration, musicPlan: shift((ep.audio as any)?.musicPlan), narrationClips: shift((ep.audio as any)?.narrationClips), episodeDir: L.dir, ambience, events };
}
