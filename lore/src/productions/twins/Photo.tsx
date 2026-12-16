import React from 'react';
import {useCurrentFrame} from 'remotion';
import {spring01, clamp, keys, ease} from '../../lib/core';
// 2D insert: a torn baby photo. 'left' = new kid's half (dark-haired baby), 'right' = your half (baby with a sprout).
const W = 760, H = 560;
const tear = 'M380 0 L398 40 L370 82 L392 120 L366 168 L394 206 L372 252 L400 296 L368 340 L396 384 L370 430 L394 474 L374 520 L388 560';
const Baby: React.FC<{x: number; sprout?: boolean}> = ({x, sprout}) => <g transform={`translate(${x},250)`}>
  <rect x={-70} y={-70} width={140} height={140} rx={6} fill="#f2c8a4" stroke="#1b1220" strokeWidth={8} />
  {sprout ? <g><rect x={-4} y={-118} width={8} height={48} fill="#4f8a35" stroke="#1b1220" strokeWidth={3} /><rect x={-40} y={-128} width={38} height={14} fill="#7cc24f" stroke="#1b1220" strokeWidth={3} transform="rotate(20 -21 -121)" /><rect x={4} y={-124} width={38} height={14} fill="#7cc24f" stroke="#1b1220" strokeWidth={3} transform="rotate(-20 23 -117)" /><rect x={-70} y={-70} width={140} height={22} fill="#7a4a26" /></g>
    : <g><rect x={-70} y={-70} width={140} height={34} fill="#1a1410" /><rect x={-30} y={-92} width={40} height={26} fill="#1a1410" stroke="#1b1220" strokeWidth={4} /></g>}
  {[-30, 30].map((ex) => <g key={ex}><rect x={ex - 15} y={-16} width={30} height={34} fill="#fbf7ee" stroke="#1b1220" strokeWidth={5} /><rect x={ex - 7} y={-6} width={14} height={20} fill="#1d1a2a" /></g>)}
  <ellipse cx={-42} cy={30} rx={14} ry={8} fill="#e8857a" opacity={0.6} /><ellipse cx={42} cy={30} rx={14} ry={8} fill="#e8857a" opacity={0.6} />
  <path d="M-18 40 Q0 58 18 40" stroke="#2a1418" strokeWidth={7} fill="none" strokeLinecap="round" />
</g>;
const Scene: React.FC = () => <g>
  <rect x={0} y={0} width={W} height={H} fill="#f3e4c8" />
  <rect x={0} y={0} width={W} height={H} fill="url(#g)" />
  {Array.from({length: 13}).map((_, i) => <rect key={i} x={40 + i * 56} y={60} width={16} height={320} fill="#c08a52" stroke="#1b1220" strokeWidth={4} />)}
  <rect x={30} y={50} width={700} height={22} fill="#c08a52" stroke="#1b1220" strokeWidth={5} />
  <Baby x={230} /><Baby x={530} sprout />
  <rect x={40} y={330} width={680} height={190} rx={18} fill="#7fa8d8" stroke="#1b1220" strokeWidth={8} />
  {Array.from({length: 12}).map((_, i) => <path key={i} transform={`translate(${80 + (i % 6) * 120},${375 + Math.floor(i / 6) * 80}) scale(1.1)`} d="M0 -18 L5 -6 L18 -6 L8 2 L12 15 L0 7 L-12 15 L-8 2 L-18 -6 L-5 -6 Z" fill="#ffe066" stroke="#1b1220" strokeWidth={3} />)}
  <text x={W / 2} y={548} textAnchor="middle" fontFamily="Marker" fontSize={30} fill="#5a4030">Day 1</text>
</g>;
export const TornPhoto: React.FC<{from: number; to: number; show: 'left' | 'right' | 'both'; joinAt?: number; edgeGlow?: number; y?: number}> = ({from, to, show, joinAt, edgeGlow = 0, y = 760}) => {
  const f = useCurrentFrame(); if (f < from || f > to) return null;
  const p = spring01(f, from, 13, 180), out = clamp((to - f) / 6);
  const j = joinAt !== undefined ? ease.out(clamp((f - joinAt) / 16)) : 1;
  const gap = show === 'both' ? (1 - j) * 260 : 0; const fitted = show === 'both' && f >= (joinAt ?? 0) + 16;
  const glow = edgeGlow > 0 ? 0.5 + 0.5 * Math.sin(f / 3) : 0;
  const half = (side: 'left' | 'right', dx: number, rot: number) => <g transform={`translate(${dx},0) rotate(${rot} ${W / 2} ${H / 2})`}>
    <clipPath id={'c' + side}><path d={side === 'left' ? `M0 0 ${tear.slice(1)} L0 560 Z` : `M${W} 0 L${tear.slice(1)} L${W} 560 Z`} /></clipPath>
    <g clipPath={`url(#c${side})`}><rect x={-20} y={-20} width={W + 40} height={H + 40} fill="#fbf7ee" /><g transform="translate(0,0)"><Scene /></g></g>
    <path d={tear} stroke={glow ? `rgba(255,220,120,${0.6 + 0.4 * glow})` : '#d8ccb4'} strokeWidth={glow ? 10 : 4} fill="none" />
  </g>;
  const cx = show === 'left' ? 190 : show === 'right' ? -190 : 0;
  return <div style={{position: 'absolute', left: '50%', top: y, transform: `translate(calc(-50% + ${cx * 1.25}px),-50%) scale(${(0.9 + 0.3 * p) * out}) rotate(${(1 - p) * -8}deg)`, filter: 'drop-shadow(0 18px 0 rgba(0,0,0,.35))'}}>
    <svg width={W + 300} height={H + 40} viewBox={`-150 -20 ${W + 300} ${H + 40}`} style={{overflow: 'visible'}}>
      <defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#fff6e0" stopOpacity="0.5" /><stop offset="1" stopColor="#d9b890" stopOpacity="0.4" /></linearGradient></defs>
      <rect x={-14} y={-14} width={W + 28} height={H + 28} fill="none" />
      {(show === 'left' || show === 'both') && half('left', -gap / 2, show === 'both' ? -3 * (1 - j) : -2)}
      {(show === 'right' || show === 'both') && half('right', gap / 2, show === 'both' ? 3 * (1 - j) : 2)}
      {show !== 'both' && <rect x={show === 'left' ? 0 : 380} y={0} width={380} height={H} fill="none" />}
      {fitted && <rect x={-10} y={-10} width={W + 20} height={H + 20} fill="none" stroke="#ffe066" strokeWidth={10} opacity={clamp(1 - (f - (joinAt! + 16)) / 20)} />}
    </svg>
  </div>;
};
