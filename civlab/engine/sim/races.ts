// Playable peoples. Each race changes how its people look, how its towns are tinted and
// how its civilization behaves (traits are multiplied into the civ's own traits).
export type RaceId = 'human' | 'orc' | 'elf' | 'dwarf' | 'goblin' | 'zombie';

export interface Race {
  name: string; plural: string;
  /** behaviour multipliers (science, growth, military, industry, longevity, aggression) */
  traits: Record<string, number>;
  /** skin tones (picked per person) */
  skin: string[];
  /** body size: x and y scale of people */
  sx: number; sy: number;
  /** extra features drawn on the head */
  ears?: boolean; tusks?: boolean; beard?: boolean; bigEars?: boolean;
  /** town tint over buildings (multiply), alpha */
  tint?: [string, number];
  /** syllables for names */
  syl: [string[], string[], string[]];
  kingdom: string[];
}

export const RACES: Record<RaceId, Race> = {
  human: { name: 'Human', plural: 'Humans', traits: {}, skin: ['#f1c7a1', '#d9a47a', '#a8714b', '#7a4e33'], sx: 1, sy: 1,
    syl: [['Al', 'Bran', 'Cor', 'Ed', 'Har', 'Leo', 'Mar', 'Ros', 'Wil', 'Ger'], ['a', 'e', 'o', 'i', ''], ['ric', 'win', 'ton', 'mund', 'ard', 'bert', 'ius']],
    kingdom: ['Kingdom of {n}', '{n} Empire', 'Free Cities of {n}'] },
  orc: { name: 'Orc', plural: 'Orcs', traits: { military: 1.5, growth: 1.15, science: 0.65, aggression: 1.8 }, skin: ['#7fae4f', '#6c9a43', '#8fb85d'], sx: 1.08, sy: 1.08, tusks: true,
    tint: ['#9c3b26', 0.45],
    syl: [['Gro', 'Mog', 'Zug', 'Thra', 'Ug', 'Kro', 'Gash', 'Dur'], ['', 'a', 'u', 'o'], ['nak', 'gor', 'zul', 'mash', 'rok', 'th', 'gul']],
    kingdom: ['{n} Horde', 'Clan {n}', 'Warband of {n}'] },
  elf: { name: 'Elf', plural: 'Elves', traits: { science: 1.35, longevity: 2.2, growth: 0.65, military: 0.95, aggression: 0.6 }, skin: ['#f6dcc0', '#efd0b0', '#e2c3a8'], sx: 0.96, sy: 1.1, ears: true,
    tint: ['#5fd18a', 0.32],
    syl: [['Ae', 'Lith', 'Syl', 'Ela', 'Thal', 'Cael', 'Ili', 'Nim'], ['a', 'e', 'i', 'ia', 'ae'], ['wen', 'riel', 'dor', 'las', 'thir', 'nor', 'mir']],
    kingdom: ['{n} Realm', 'Woods of {n}', 'Court of {n}'] },
  dwarf: { name: 'Dwarf', plural: 'Dwarves', traits: { industry: 1.6, military: 1.15, growth: 0.8, longevity: 1.6, science: 1.05, aggression: 1.0 }, skin: ['#e8b48f', '#d9a07a', '#c98d6a'], sx: 1.1, sy: 0.82, beard: true,
    tint: ['#8f9aa8', 0.55],
    syl: [['Bor', 'Brak', 'Hald', 'Kor', 'Bal', 'Kaz', 'Grum', 'Dva'], ['', 'a', 'u', 'o'], ['rek', 'grim', 'dal', 'nur', 'bek', 'mund', 'ok']],
    kingdom: ['{n} Hold', 'Halls of {n}', 'Mountain of {n}'] },
  goblin: { name: 'Goblin', plural: 'Goblins', traits: { growth: 1.6, military: 0.8, science: 0.9, industry: 0.9, aggression: 1.4 }, skin: ['#9cc35a', '#b4cc5e', '#8db64f'], sx: 0.86, sy: 0.8, bigEars: true,
    tint: ['#a8b04a', 0.45],
    syl: [['Snik', 'Grub', 'Zit', 'Nok', 'Rik', 'Skab', 'Fiz'], ['', 'i', 'a'], ['bit', 'gle', 'zz', 'nak', 'wort', 'snot', 'kin']],
    kingdom: ['{n} Rabble', 'Tunnels of {n}', '{n} Gang'] },
  // not playable: used to draw the infected during a zombie plague
  zombie: { name: 'Zombie', plural: 'Zombies', traits: {}, skin: ['#8fae7e', '#7f9c70', '#9db48a'], sx: 1, sy: 0.97,
    syl: [['Grr'], [''], ['']], kingdom: ['{n}'] },
};

export const raceOf = (r?: string): Race => RACES[(r as RaceId) ?? 'human'] ?? RACES.human;

/** Deterministic name from a race's syllables. */
export function raceName(r: Race, a: number, b: number, c: number) {
  const p = (arr: string[], x: number) => arr[Math.floor(Math.abs(x) * 9973) % arr.length];
  return p(r.syl[0], a) + p(r.syl[1], b) + p(r.syl[2], c);
}
