// World ages: long periods that change how the whole world looks and behaves.
export type AgeId = 'hope' | 'shadows' | 'frost' | 'embers' | 'fury' | 'marvels' | 'sun' | 'rain' | 'bloodmoon';
export interface AgeDef {
  name: string; desc: string;
  /** screen tint (multiply-ish wash), alpha */
  tint?: [string, number];
  particles?: 'snow' | 'ash' | 'sparkle' | 'rain' | 'ember';
  night?: boolean;
  mods: { food?: number; growth?: number; science?: number; mortality?: number; aggression?: number };
}
export const AGES: Record<AgeId, AgeDef> = {
  hope: { name: 'Age of Hope', desc: 'Peace and calm return to the world', mods: {} },
  shadows: { name: 'Age of Shadows', desc: 'The sun fades. A long night begins', tint: ['#1c2350', 0.45], night: true, mods: { growth: 0.8, science: 0.8, aggression: 1.3 } },
  frost: { name: 'The Great Frost', desc: 'Everything freezes over', tint: ['#bfe3ff', 0.25], particles: 'snow', mods: { food: 0.55, growth: 0.7, mortality: 1.3 } },
  embers: { name: 'Age of Embers', desc: 'Ash falls from a burning sky', tint: ['#6b5a52', 0.35], particles: 'ash', mods: { food: 0.6, mortality: 1.4 } },
  fury: { name: 'Age of Fury', desc: 'Kingdoms turn on each other', tint: ['#b0302a', 0.18], particles: 'ember', mods: { aggression: 2.6, growth: 0.9 } },
  marvels: { name: 'Age of Marvels', desc: 'Genius sparks everywhere', tint: ['#c9a7ff', 0.12], particles: 'sparkle', mods: { science: 2.2, growth: 1.1 } },
  sun: { name: 'Golden Sun', desc: 'Warm years and endless harvests', tint: ['#ffcf6a', 0.16], mods: { food: 1.4, growth: 1.2 } },
  rain: { name: 'Age of Rain', desc: 'It never stops raining', tint: ['#5a7a9a', 0.22], particles: 'rain', mods: { food: 1.1, growth: 0.9, mortality: 1.1 } },
  bloodmoon: { name: 'Blood Moon', desc: 'A red moon drives everyone to madness', tint: ['#5a0f18', 0.4], night: true, particles: 'ember', mods: { aggression: 2.2, mortality: 1.2 } },
};
export const ageOf = (id?: string) => AGES[(id as AgeId) ?? 'hope'] ?? AGES.hope;
