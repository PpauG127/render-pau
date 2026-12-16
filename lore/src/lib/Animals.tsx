import React from 'react';
import {Block, toon} from './toon';
import {FPS} from './core';
import * as THREE from 'three';
const plane = new THREE.PlaneGeometry(1, 1);
const black = new THREE.MeshBasicMaterial({color: '#1b1220'}), white = new THREE.MeshBasicMaterial({color: '#fbf7ee'});
// Original blocky dog: run cycle, tail wag, ear flop, tongue.
export const Dog: React.FC<{position: [number, number, number]; rotation?: number; f: number; run?: number; runAmt?: number; s?: number; color?: string}> = ({position, rotation = 0, f, run = 0, runAmt = 0, s = 1, color = '#d9a35b'}) => {
  const t = f / FPS, ph = run * Math.PI * 2, body = toon(color), dark = toon('#8a5a2e');
  const bob = Math.abs(Math.sin(ph)) * 0.08 * runAmt; const wag = Math.sin(t * 18) * 0.6;
  return <group position={[position[0], position[1] + bob, position[2]]} rotation={[0, rotation, 0]} scale={s}>
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.01 - bob, 0]}><circleGeometry args={[0.45, 14]} /><meshBasicMaterial color="#000" transparent opacity={0.22} depthWrite={false} /></mesh>
    <Block size={[0.42, 0.38, 0.8]} position={[0, 0.5, 0]} rotation={[Math.sin(ph) * 0.06 * runAmt, 0, 0]} material={body} ink={0.025} />
    <group position={[0, 0.78, 0.42]} rotation={[Math.sin(ph * 2) * 0.08 * runAmt, Math.sin(t * 2) * 0.15, 0]}>
      <Block size={[0.42, 0.38, 0.38]} material={body} ink={0.025} />
      <Block size={[0.24, 0.18, 0.2]} position={[0, -0.07, 0.26]} material={toon('#e9c08a')} ink={0.02} />
      <Block size={[0.1, 0.08, 0.06]} position={[0, -0.01, 0.37]} material={toon('#2a1a14')} ink={0} />
      {[-1, 1].map((k) => <Block key={k} size={[0.1, 0.24, 0.16]} position={[k * 0.2, 0.12, -0.04]} rotation={[0, 0, k * (0.5 + Math.sin(t * 9 + k) * 0.2 * (0.4 + runAmt))]} material={dark} ink={0.015} />)}
      {[-1, 1].map((k) => <group key={'e' + k} position={[k * 0.1, 0.06, 0.195]}><mesh geometry={plane} material={black} scale={[0.09, 0.1, 1]} /><mesh geometry={plane} material={white} scale={[0.03, 0.03, 1]} position={[0.015, 0.02, 0.001]} /></group>)}
      {runAmt > 0.3 && <Block size={[0.08, 0.03, 0.12]} position={[0.04, -0.17, 0.3]} rotation={[0.5, 0, 0]} material={toon('#e86a7a')} ink={0} />}
    </group>
    <group position={[0, 0.62, -0.4]} rotation={[0.6, wag, 0]}><Block size={[0.08, 0.08, 0.32]} position={[0, 0, -0.15]} material={dark} ink={0.015} /></group>
    {[[-0.13, 0.28], [0.13, 0.28], [-0.13, -0.28], [0.13, -0.28]].map(([x, z], i) => <group key={i} position={[x, 0.34, z]} rotation={[Math.sin(ph + (i % 2 ? Math.PI : 0) + (i > 1 ? Math.PI / 2 : 0)) * 0.8 * runAmt, 0, 0]}>
      <Block size={[0.12, 0.34, 0.12]} position={[0, -0.17, 0]} material={body} ink={0.02} /></group>)}
  </group>;
};
