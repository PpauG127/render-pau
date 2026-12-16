import * as THREE from 'three';
import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import {Character} from '../../lib/Character';
import {LIGHTS, mixLights, Sky, Lighting, Ground, makeTerrain, House, Well, Tree} from '../../lib/World';
import {YOU_LOOK} from '../../lib/Cast';
import {Grade} from '../../lib/Overlays';
const terrain = makeTerrain(5, 15);
const Cam: React.FC = () => { const {camera} = useThree(); const c = camera as THREE.PerspectiveCamera; c.position.set(0.9, 1.75, 5.4); c.lookAt(0.05, 1.25, 0); c.fov = 32; c.updateProjectionMatrix(); return null; };
export const CastYou: React.FC = () => { const f = useCurrentFrame() + 40; const L = mixLights(LIGHTS.day, LIGHTS.sunrise, 0.35);
  return <AbsoluteFill><ThreeCanvas width={1080} height={1350} shadows gl={{antialias: true, toneMapping: THREE.ACESFilmicToneMapping}} camera={{fov: 32, position: [0, 2, 5]}}>
    <Cam /><Sky L={L} /><Lighting L={{...L, sunDir: [-0.8, 0.5, 0.7], sunI: 2.3}} target={[0, 0, 0]} extent={8} />
    <Ground terrain={terrain} size={20} />
    <House position={[-4.5, 0, -7]} rotation={0.3} /><House position={[5, 0, -9]} rotation={-0.4} /><Well position={[2.6, 0, -4]} />
    {[[-8, 0, -14], [8, 0, -15], [0, 0, -18], [-3, 0, -16]].map((p, i) => <Tree key={i} position={p as any} f={f} seed={i} />)}
    <Character look={YOU_LOOK} position={[0, 0, 0]} rotation={0.25} pose={{f, expr: 'grin', look: [0.15, 0.05], head: [0.02, -0.12, -0.05], blink: -1, armL: [0.05, 0, 0.12], armR: [0.05, 0, -0.12]}} />
  </ThreeCanvas><Grade vignette={0.4} /></AbsoluteFill>; };
