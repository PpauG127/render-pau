import React from 'react';
import {AbsoluteFill, staticFile, useCurrentFrame} from 'remotion';
import {spring01, clamp, inv, FPS} from './core';

export const FONT_CSS = `@font-face{font-family:'Lilita';src:url(${staticFile('fonts/LilitaOne.woff2')}) format('woff2');}
@font-face{font-family:'Marker';src:url(${staticFile('fonts/PermanentMarker.woff2')}) format('woff2');}`;

export type Word = {text: string; start: number; end: number; line: string};
// Word-by-word captions in the Shorts safe zone (center ~ y 1230 of 1920)
export const Captions: React.FC<{words: Word[]; y?: number; emphasis?: string[]}> = ({words, y = 1235, emphasis = []}) => {
  const f = useCurrentFrame(); const t = f / FPS;
  let idx = -1;
  for (let i = 0; i < words.length; i++) { if (t >= words[i].start - 0.04) idx = i; }
  if (idx < 0) return null;
  const w = words[idx], next = words[idx + 1];
  const hideAt = next && next.line !== w.line ? Math.min(w.end + 0.25, next.start - 0.04) : w.end + 0.6;
  if (t > hideAt && (!next || t < next.start - 0.04)) return null;
  const pop = spring01(f, Math.round((w.start - 0.04) * FPS), 14, 260);
  const clean = w.text.replace(/[.,:;!?…]+$/g, '').replace(/\.\.\.$/, '').toUpperCase();
  const emph = emphasis.includes(clean);
  const size = emph ? 132 : 112;
  return <div style={{position: 'absolute', left: 0, right: 0, top: y - size / 2, textAlign: 'center', fontFamily: 'Lilita', fontSize: size, color: '#fff', letterSpacing: 2,
    WebkitTextStroke: `${emph ? 18 : 16}px #0d0810`, paintOrder: 'stroke fill', transform: `scale(${0.82 + 0.18 * pop}) translateY(${(1 - pop) * 14}px)`, textShadow: '0 8px 0 rgba(0,0,0,.35)', lineHeight: 1}}>{clean}</div>;
};

// Hand-lettered label with drawn arrow (pops in, wiggles)
export const Label: React.FC<{text: string; x: number; y: number; from: number; to: number; arrow?: 'down' | 'left' | 'right' | 'up' | 'none'; rot?: number; size?: number; color?: string}> = ({text, x, y, from, to, arrow = 'down', rot = -6, size = 92, color = '#fff6d8'}) => {
  const f = useCurrentFrame(); if (f < from || f > to) return null;
  const p = spring01(f, from, 11, 220); const out = clamp(1 - (f - (to - 6)) / 6);
  const wig = Math.sin(f * 0.35) * 1.2;
  const arrows: Record<string, React.ReactNode> = {
    down: <path d="M60 4 C 70 40, 50 70, 64 104 M40 84 L64 108 L84 80" />, up: <path d="M60 108 C 70 70, 50 40, 64 8 M40 30 L64 6 L86 32" />,
    left: <path d="M110 40 C 80 30, 50 60, 10 50 M30 28 L8 50 L34 70" />, right: <path d="M10 40 C 40 30, 70 60, 110 50 M88 28 L112 50 L86 70" />, none: null};
  const svg = arrow !== 'none' && <svg width={120} height={112} viewBox="0 0 120 112" style={{position: 'absolute', left: arrow === 'left' ? -120 : arrow === 'right' ? '100%' : '50%', marginLeft: arrow === 'down' || arrow === 'up' ? -60 : 0, top: arrow === 'down' ? '100%' : arrow === 'up' ? -112 : 0, overflow: 'visible'}}>
    <g fill="none" stroke="#0d0810" strokeWidth={16} strokeLinecap="round" strokeLinejoin="round">{arrows[arrow]}</g>
    <g fill="none" stroke={color} strokeWidth={8} strokeLinecap="round" strokeLinejoin="round">{arrows[arrow]}</g></svg>;
  return <div style={{position: 'absolute', left: x, top: y, transform: `translate(-50%,-50%) rotate(${rot + wig}deg) scale(${p * out})`, fontFamily: 'Marker', fontSize: size, color, whiteSpace: 'nowrap',
    WebkitTextStroke: `${Math.round(size*0.2)}px #0d0810`, paintOrder: 'stroke fill', textShadow: '0 6px 0 rgba(0,0,0,.35)'}}>{text}{svg}</div>;
};

// in-game style system message banner (original styling)
export const SystemMessage: React.FC<{text: string; from: number; to: number; y?: number}> = ({text, from, to, y = 470}) => {
  const f = useCurrentFrame(); if (f < from || f > to) return null;
  const p = spring01(f, from, 13, 200); const n = Math.floor(clamp((f - from) / 14) * text.length);
  return <div style={{position: 'absolute', left: '50%', top: y, transform: `translate(-50%,-50%) scale(${0.7 + 0.3 * p})`, opacity: clamp(p * 1.4) * clamp((to - f) / 6),
    background: 'rgba(12,10,24,.72)', border: '5px solid rgba(255,230,150,.9)', borderRadius: 22, padding: '22px 40px', fontFamily: 'Lilita', fontSize: 62, color: '#ffe066', whiteSpace: 'nowrap',
    boxShadow: '0 0 60px rgba(255,210,90,.45)'}}>
    <span style={{color: '#9ff0ff'}}>▶ </span>{text.slice(0, n)}<span style={{opacity: f % 16 < 8 ? 1 : 0}}>▌</span></div>;
};

export const Stamp: React.FC<{text: string; sub?: string; x: number; y: number; from: number; to: number; rot?: number; bg?: string; size?: number}> = ({text, sub, x, y, from, to, rot = 4, bg = '#f5e6c4', size = 84}) => {
  const f = useCurrentFrame(); if (f < from || f > to) return null;
  const p = spring01(f, from, 10, 260); const out = clamp((to - f) / 5);
  return <div style={{position: 'absolute', left: x, top: y, transform: `translate(-50%,-50%) rotate(${rot}deg) scale(${(1.6 - 0.6 * p) * out})`, opacity: clamp(p * 2) * out,
    background: bg, border: '8px solid #0d0810', borderRadius: 18, padding: '10px 34px 14px', fontFamily: 'Lilita', fontSize: size, color: '#0d0810', textAlign: 'center', lineHeight: 1.05, boxShadow: '0 12px 0 rgba(0,0,0,.35)'}}>
    {text}{sub && <div style={{fontFamily: 'Marker', fontSize: size * 0.42, marginTop: 4}}>{sub}</div>}</div>;
};

export const Flash: React.FC<{at: number[]; len?: number; color?: string; max?: number}> = ({at, len = 7, color = '#fff', max = 0.85}) => {
  const f = useCurrentFrame(); let o = 0; for (const a of at) { const d = f - a; if (d >= 0 && d < len) o = Math.max(o, (1 - d / len) * max); }
  return o > 0 ? <AbsoluteFill style={{background: color, opacity: o}} /> : null;
};
export const Grade: React.FC<{vignette?: number; tint?: string; tintOp?: number}> = ({vignette = 0.55, tint, tintOp = 0}) => <>
  <AbsoluteFill style={{background: `radial-gradient(ellipse 75% 60% at 50% 45%, rgba(0,0,0,0) 55%, rgba(8,4,16,${vignette}) 100%)`}} />
  {tint && <AbsoluteFill style={{background: tint, opacity: tintOp, mixBlendMode: 'soft-light'}} />}
</>;
