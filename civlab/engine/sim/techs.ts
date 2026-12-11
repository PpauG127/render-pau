// Tech trees: each civilization follows a path (list of technologies). A tech unlocks
// when the civ has enough science AND the materials it needs. Effects multiply the
// economy, science, growth, military and defence. Eras follow the number of techs.
// Add a path or a tech here; nothing else in the engine needs to change.

export interface TechFx { food?: number; prod?: number; science?: number; growth?: number; military?: number; defense?: number; longevity?: number; robots?: boolean; warbots?: boolean; shield?: boolean }
export interface Tech { id: string; name: string; desc: string; icon: string; needs?: { stone?: number; ore?: number; special?: number; gold?: number }; fx: TechFx }

const T = (id: string, name: string, desc: string, icon: string, fx: TechFx, needs?: Tech['needs']): Tech => ({ id, name, desc, icon, fx, needs });

export const PATHS: Record<string, Tech[]> = {
  // fast, science-driven, sci-fi branch (small populations, machines do the work)
  genius: [
    T('fire', 'Fire', 'Warmth, cooked food and light at night', 'fire', { food: 1.2 }),
    T('tools', 'Precision Tools', 'Perfectly balanced stone and bone tools', 'tools', { prod: 1.4 }),
    T('farming', 'Optimized Farming', 'Crop rotation figured out on day one', 'wheat', { food: 1.6 }),
    T('medicine', 'Herbal Medicine', 'Fewer deaths, longer lives', 'heart', { longevity: 1.4, growth: 1.2 }),
    T('writing', 'Writing & Math', 'Knowledge now survives its inventors', 'book', { science: 1.5 }),
    T('metallurgy', 'Metallurgy', 'Smelting ore into steel', 'anvil', { prod: 1.4, military: 1.3 }, { ore: 40 }),
    T('engineering', 'Engineering', 'Cranes, pulleys and aqueducts', 'gear', { prod: 1.5 }),
    T('electricity', 'Electricity', 'Generators light up the city', 'bolt', { prod: 1.4, science: 1.4 }, { ore: 120 }),
    T('computers', 'Computers', 'Calculations a million times faster', 'chip', { science: 1.8 }),
    T('robotics', 'Robotics', 'Robot workers join the colony', 'robot', { prod: 1.6, robots: true }, { ore: 300 }),
    T('ai', 'Artificial Intelligence', 'The robots start thinking for themselves', 'brain', { science: 2.2, prod: 1.3 }),
    T('fusion', 'Fusion Power', 'A star in a box: unlimited energy', 'atom', { prod: 2, food: 1.5 }, { special: 20 }),
    T('warbots', 'Combat Robots', 'Steel soldiers that never get tired', 'robot', { military: 1.5, warbots: true }, { ore: 800 }),
    T('shields', 'Energy Shields', 'An invisible dome protects the city', 'shield', { defense: 2.2, shield: true }, { special: 60 }),
    T('plasma', 'Plasma Weapons', 'Rifles that fire superheated plasma', 'plasma', { military: 2.2 }, { special: 90 }),
    T('antigrav', 'Anti-Gravity Tanks', 'Floating tanks that ignore terrain', 'ufo', { military: 1.8 }, { special: 140, ore: 1500 }),
  ],
  // the classic human branch: numbers, food and steel
  human: [
    T('fire', 'Fire', 'Warmth, cooked food and light at night', 'fire', { food: 1.2 }),
    T('tools', 'Stone Tools', 'Sharp flint for cutting and building', 'tools', { prod: 1.3 }),
    T('farming', 'Agriculture', 'Planting seeds instead of chasing animals', 'wheat', { food: 1.7 }),
    T('pottery', 'Pottery', 'Storing food for the winter', 'pot', { food: 1.2 }),
    T('bronze', 'Bronze Working', 'The first metal weapons', 'anvil', { military: 1.2, prod: 1.2 }, { ore: 30 }),
    T('masonry', 'Masonry', 'Stone walls and bigger homes', 'wall', { defense: 1.3 }, { stone: 200 }),
    T('iron', 'Iron Weapons', 'Swords and spears for everyone', 'sword', { military: 1.25 }, { ore: 120 }),
    T('irrigation', 'Irrigation', 'Water channels feed thousands', 'drop', { food: 1.5, growth: 1.2 }),
    T('writing', 'Writing', 'Laws, records and schools', 'book', { science: 1.4 }),
    T('gunpowder', 'Gunpowder', 'Black powder changes warfare', 'bomb', { military: 1.35 }, { ore: 300 }),
    T('steam', 'Steam Engine', 'Factories and mass production', 'gear', { prod: 1.7 }, { ore: 500 }),
    T('rifles', 'Rifles', 'Accurate guns for a huge army', 'rifle', { military: 1.3 }, { ore: 700 }),
    T('railways', 'Railways', 'Moving armies and food at speed', 'train', { prod: 1.3, food: 1.2 }, { ore: 1000 }),
    T('artillery', 'Artillery', 'Cannons that hit from miles away', 'cannon', { military: 1.3 }, { ore: 1400 }),
    T('machineguns', 'Machine Guns', 'One soldier, the firepower of fifty', 'rifle', { military: 1.35 }, { ore: 2000 }),
    T('tanks', 'Tanks', 'Armored machines roll out', 'tank', { military: 1.4 }, { ore: 3000 }),
  ],
};

/** Science needed for the k-th tech of any path. */
export const techCost = (k: number) => Math.round(60 * Math.pow(1.62, k));
/** Techs needed to reach each era (index = era). */
export const ERA_AT_TECHS = [0, 3, 6, 9, 12, 15];
export const eraFromTechs = (n: number) => { let e = 0; for (let i = 0; i < ERA_AT_TECHS.length; i++) if (n >= ERA_AT_TECHS[i]) e = i; return e; };
