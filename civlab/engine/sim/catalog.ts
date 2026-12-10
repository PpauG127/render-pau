// Data tables for eras and building types. Add a new era or building here
// (plus its art in art/buildings.ts) — no other engine code needs to change.

export interface Era {
  id: string; name: string;
  /** People housed per house. */
  houseCap: number;
  /** Food per farm per year. */
  farmYield: number;
  /** Science needed to reach this era (autoEra / simulation mode). */
  science: number;
  /** Growth multiplier. */
  growth: number;
  /** Gold per person per year. */
  income: number;
  /** Max houses a civ builds in this era (keeps each era visually distinct). */
  maxHouses: number;
}

export const ERAS: Era[] = [
  { id: 'primitive', name: 'Stone Age', houseCap: 5, farmYield: 0, science: 0, growth: 1.0, income: 0, maxHouses: 8 },
  { id: 'farming', name: 'Farming Age', houseCap: 9, farmYield: 60, science: 150, growth: 1.25, income: 0.02, maxHouses: 26 },
  { id: 'medieval', name: 'Medieval Age', houseCap: 22, farmYield: 120, science: 1200, growth: 1.1, income: 0.05, maxHouses: 55 },
  { id: 'industrial', name: 'Industrial Age', houseCap: 260, farmYield: 1500, science: 9000, growth: 2.2, income: 0.12, maxHouses: 90 },
  { id: 'modern', name: 'Modern Age', houseCap: 2000, farmYield: 12000, science: 40000, growth: 2.6, income: 0.3, maxHouses: 120 },
  { id: 'future', name: 'Future Age', houseCap: 9000, farmYield: 60000, science: 160000, growth: 2.6, income: 0.6, maxHouses: 140 },
];
export const eraName = (e: number) => ERAS[Math.max(0, Math.min(ERAS.length - 1, Math.floor(e)))].name;

export type BuildingType = 'center' | 'house' | 'farm' | 'workshop' | 'market' | 'dock' | 'tower' | 'mine' | 'bridge' | 'barracks';

export interface BuildingDef {
  w: number; h: number;
  minEra: number;
  /** Ground buildings are drawn under everything else (farms, plazas). */
  ground?: boolean;
  /** Placement rule. */
  place: 'core' | 'town' | 'ring' | 'coast' | 'edge' | 'hill' | 'free';
  /** Construction time multiplier. */
  buildTime: number;
  /** Visible roles for villagers (where they go to work). */
  work?: 'farm' | 'craft' | 'trade' | 'fish' | 'mine' | 'home' | 'gather';
  /** Smoke from this building from this era on. */
  smokeEra?: number;
}

export const BUILDINGS: Record<BuildingType, BuildingDef> = {
  center: { w: 2, h: 2, minEra: 0, place: 'core', buildTime: 1.6, work: 'gather' },
  house: { w: 1, h: 1, minEra: 0, place: 'town', buildTime: 1, work: 'home', smokeEra: 1 },
  farm: { w: 2, h: 2, minEra: 1, ground: true, place: 'ring', buildTime: 0.8, work: 'farm' },
  workshop: { w: 1, h: 1, minEra: 1, place: 'town', buildTime: 1.2, work: 'craft', smokeEra: 2 },
  market: { w: 1, h: 1, minEra: 1, place: 'town', buildTime: 1.1, work: 'trade' },
  dock: { w: 1, h: 1, minEra: 1, place: 'coast', buildTime: 1.2, work: 'fish' },
  tower: { w: 1, h: 1, minEra: 2, place: 'town', buildTime: 1.8 },
  mine: { w: 1, h: 1, minEra: 1, place: 'hill', buildTime: 1.2, work: 'mine' },
  bridge: { w: 1, h: 1, minEra: 0, place: 'free', buildTime: 4 },
  barracks: { w: 1, h: 1, minEra: 0, place: 'town', buildTime: 1 },
};
