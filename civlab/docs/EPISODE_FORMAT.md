# Formato del episodio (`experiments/<episodio>/episode.json`)

Un episodio describe todo un vídeo: mundo, civilizaciones, línea temporal, acontecimientos, cámara, textos,
interfaz y audio. El motor no se modifica por episodio. Tipos exactos en `engine/config/schema.ts`.

## Campos principales

| Campo | Descripción |
|---|---|
| `id` | Nombre del vídeo (se usa en el archivo final). |
| `seed` | Semilla: mismo valor ⇒ mismo mundo y misma simulación. |
| `fps` | 30 por defecto. |
| `duration` | Duración en segundos. |
| `mode` | `"director"` (los eventos mandan; sin eras automáticas ni eventos aleatorios) o `"simulation"` (eras por ciencia acumulada + crisis, bonanzas e incendios aleatorios reproducibles). |
| `world` | Mundo (ver abajo). |
| `civs` | Civilizaciones. |
| `time` | Correspondencia tiempo de vídeo → año: `[{ "t": 0, "year": 0 }, { "t": 470, "year": 1000 }]`. Entre puntos se interpola: así se acelera o frena el tiempo. |
| `events` | Acontecimientos (modo director). |
| `camera` / `cameraShort` | Fotogramas clave de cámara (para Short se usa `cameraShort` si existe). |
| `texts` | Títulos, capítulos y subtítulos. |
| `ui` | Mostrar/ocultar elementos de la interfaz. |
| `audio` | Música, volumen y narración. |
| `resolution` | `hd` (1080p), `qhd` (1440p, por defecto: YouTube lo recodifica con más calidad y se ve más nítido) o `4k`. |
| `sim` | Ajustes finos: `buildSeconds` (duración visual de cada construcción), `maxVisibleVillagers`, `autoEra`, `randomEvents`. |
| `extends` | Hereda de otro archivo y sobrescribe claves (así `short.json` reutiliza el mundo del largo). |

## `world`

```json
{ "width": 128, "height": 80,
  "islands": [ { "x": 34, "y": 42, "r": 21, "rough": 0.35, "sx": 1, "sy": 1, "height": 1 } ],
  "temperature": 0.55, "moisture": 0.5, "forest": 1.1, "mountains": 1, "fertility": 1, "rivers": 0, "landBias": 0 }
```
- Sin `islands`, la semilla genera un archipiélago. Un continente = una isla grande (`r` alto, `sx`/`sy` para alargar).
- `temperature` baja ⇒ tundra y nieve; alta y seca ⇒ desierto; alta y húmeda ⇒ jungla.
- `forest`, `mountains`, `fertility` multiplican la densidad de recursos.

## `civs`

```json
{ "id": "aurelia", "name": "Aurelia", "color": "#e5533d", "start": { "x": 32, "y": 44 },
  "population": 12, "era": 0, "food": 100, "wood": 50, "gold": 0,
  "traits": { "growth": 1, "industry": 1.3, "science": 1.2, "trade": 1, "farming": 0.9 } }
```
El punto de inicio se ajusta solo a la casilla libre más cercana (lejos de montañas y agua).

**Demografía:** `women` = proporción de mujeres entre los adultos (0 = solo hombres, 1 = solo mujeres; por defecto 0,5)
y `kids` = proporción de niños (por defecto 0,25). Los nacimientos necesitan hombres **y** mujeres; los niños tardan
~15 años en ser adultos; la mortalidad sube con hambre, crisis y epidemias. Sin mujeres la población solo baja y la
ciudad se va abandonando (casas en ruinas). `traits.military` multiplica la fuerza en combate.

## Eras (`era`)

`0` Stone Age · `1` Farming Age · `2` Medieval Age · `3` Industrial Age · `4` Modern Age · `5` Future Age.
Al cambiar de era, los edificios se reconstruyen en oleada desde el centro con el estilo nuevo.

## `events`

Cada evento lleva `t` (segundo del vídeo) **o** `year`, y casi siempre `civ`. Opcionales en todos:
`toast` (texto propio de la notificación, o `false` para no mostrarla) y `sfx` (sonido propio).

| `type` | Parámetros | Efecto |
|---|---|---|
| `era` | `era` | Nueva etapa tecnológica (reconstrucción visual en oleada). |
| `tech` | `name`, `science?` | Descubrimiento con notificación. |
| `spawn` | `count` | Llegan habitantes. |
| `population` | `target`, `over` (s) | Lleva la población a una cifra exacta en N segundos (para que coincida con la narración). |
| `build` | `building`, `at?`, `count?` | Construye ya (`center`, `house`, `farm`, `workshop`, `market`, `dock`, `tower`, `mine`). |
| `resources` | `food`, `wood`, `stone`, `gold` | Suma/resta recursos (`gold` lanza monedas). |
| `crisis` | `name?`, `duration?`, `severity?` | Crisis económica ficticia: cae la producción, la población y el oro; se frena la construcción. |
| `boom` | `duration?`, `strength?` | Bonanza: más oro, construcción más rápida, lluvia de monedas. |
| `trade` | `with` | Ruta comercial: construye muelles si faltan y barcos entre ambas. |
| `bridge` | `with` | Puente entre las dos islas (se construye progresivamente). |
| `disaster` | `kind`: `storm`/`fire`/`flood`, `duration?`, `at?` | Tormenta (lluvia, relámpagos) o incendio (edificios arden y desaparecen). |
| `weather` | `kind`: `rain`/`snow`/`clear`, `duration` | Clima visual. |
| `coins` | `amount?`, `duration?` | Lluvia de monedas (con `duration` sigue lloviendo por toda la ciudad: "dinero infinito"). |
| `set` | `stat`, `value` | Fija una estadística (`pop`, `men`, `women`, `kids`, `gold`, `food`, `science`, `era`, `soldiers`…). |
| `demographics` | `men?`, `women?`, `kids?` | Fija los grupos exactos de población. |
| `spawn` | `count`, `sex?`: `male`/`female`/`mixed` | Llegan habitantes (p. ej. solo mujeres). |
| `war` | `with`, `duration?`, `winner?`, `conquer?`, `army?`, `enemyArmy?`, `draft?`, `travel?` | Guerra: se reclutan ejércitos, construyen cuarteles, marchan (o cruzan el mar en barcos de guerra y desembarcan; o cruzan el puente si existe) y combaten. Sin `winner` decide la fuerza (nº × tecnología × murallas); con `winner` el resultado está guionizado. `conquer: true` ⇒ el ganador se queda la ciudad (los edificios cambian de color). `travel` = segundos de marcha/navegación. |
| `peace` | `with` | Notificación de paz. |
| `conquer` | `with` | Conquista instantánea sin batalla. |
| `army` | `soldiers` | Fija el tamaño del ejército antes de una guerra. |
| `fortify` | — | Murallas alrededor de la ciudad (empalizada → piedra con torres → hormigón → escudo de energía). Dan ventaja defensiva. |
| `plague` | `name?`, `duration?`, `severity?` | Epidemia: niebla verde, más muertes, menos nacimientos. |
| `migrate` | `to`, `count`, `duration?` | Emigración en barcos (o por el puente) de una civilización a otra. |
| `meteor` / `explosion` | `at?`, `size?` | Impacto con cráter, edificios destruidos y temblor de cámara. |
| `quake` | `duration?`, `size?` | Terremoto: la cámara tiembla y se derrumban casas. |
| `volcano` | `duration?`, `at?` | Erupción en la montaña más cercana: ceniza, lava, destrucción alrededor. |
| `night` | `duration` | Se hace de noche (ventanas iluminadas, grillos). |
| `revolt` | `as`, `share?` | Revolución: una parte de la ciudad (los edificios más cercanos al `start` de la civ `as`) se independiza como nueva civilización con su color, gente y tarjeta. La civ `as` se declara en `civs` con `"dormant": true` (no existe hasta la revuelta). Después se le puede declarar la guerra (guerra civil). |
| `riot` | `duration?`, `count?`, `fires?` | Disturbios: multitud furiosa con antorchas en el centro, incendios y caída económica (sociedad sin leyes). |
| `rocket` | — | Lanzamiento de un cohete al espacio desde la ciudad. |
| `ufo` | `duration?`, `abduct?`, `size?` | Ovni sobre la ciudad con rayo abductor; la población baja en `abduct`. |
| `fireworks` | `duration?` | Fuegos artificiales sobre la ciudad (mejor de noche). |
| `winter` / `drought` | `duration?` | Invierno (nieve en el suelo, nevada, menos comida) o sequía (tierra seca, cosechas perdidas). Sin `civ` afecta a todo el mundo. |
| `discover` | `resource?`: `gold`/`oil`/`diamonds`, `amount?`, `at?` | Descubrimiento: nueva mina con destellos, lluvia de monedas y bonanza. |
| `bubble` | `icon`, `count?`, `duration?` | Bocadillos sobre los habitantes: `heart`, `baby`, `angry`, `sad`, `happy`, `sick`, `money`, `sword`, `question`, `exclaim`. Las crisis, bonanzas y epidemias ya los añaden solos. |

## `camera`

```json
{ "t": 12, "target": "civ:aurelia", "view": 11, "ease": "inOut", "cut": false, "drift": 1 }
```
- Cada clave dice dónde **llega** la cámara en `t`; entre claves se interpola con `ease` (`inOut`, `out`, `in`, `linear`, `back`).
- `cut: true` ⇒ corte seco en `t` (suena un whoosh).
- Objetivos: `world`, `civ:<id>`, `island:<id>`, `between:<a>:<b>`, `villager:<civ>:<n>` (sigue a un habitante),
  `boat:<n>` (sigue a un barco comercial), `battle:<n>` (campo de la n-ésima batalla), `fleet:<n>` (sigue a la flota
  invasora), `landing:<n>` (playa del desembarco), o coordenadas `x`, `y`.
- `view` = unidades visibles en el lado corto de la imagen (menor = más cerca; 5–8 primer plano, 11–18 ciudad, 40+ mundo).
  En Short el mismo `view` se mide sobre el ancho; los objetivos `world`/`island`/`between` se encuadran solos para cada formato.
- `drift` = balanceo suave (0 = fija).

## `texts`

```json
{ "t": 0.4, "d": 5.4, "text": "I GAVE TWO CIVILIZATIONS 1,000 YEARS", "style": "title", "format": "long" }
```
Estilos: `title` (grande, centrado), `chapter` (capítulo), `caption`/`subtitle` (subtítulos abajo, por encima de la zona segura del Short), `label`,
`marker` (flecha con texto sobre algo del mundo: `"target": "civ:x"` / `"villager:x:3"` / `"boat:0"` o `x`,`y`) y
`counter` (número grande en directo de una estadística: `"stat": "women", "civ": "x"`; sirve para `pop`, `men`,
`women`, `kids`, `births`, `deaths`, `soldiers`, `casualties`, `gold`…).

## `ui`

```json
{ "t": 228, "show": ["compare"], "compare": "pop" }
```
Elementos: `year`, `civs` (tarjetas), `compare` (barra comparativa), `toasts` (notificaciones), `labels` (cartel
sobre cada ciudad), `territory` (fronteras), `demographics` (hombres/mujeres/niños bajo cada tarjeta). Por defecto todo
visible salvo `compare`, `chart` y `demographics`. `chart` = gráfica de líneas en directo de una estadística (`{ "show": ["chart"], "chart": "pop" }`). Durante una guerra aparece solo el marcador de tropas.
`compare`: `pop`, `men`, `women`, `kids`, `soldiers`, `casualties`, `births`, `deaths`, `gold`, `science`, `territory`, `food`, `wood`, `stone`, `era`.

## `audio`

```json
{ "music": "civ", "musicVolume": 0.28, "narration": "narration.mp3", "ambience": true, "sfx": true }
```
- `music`: nombre de lista en `audio/library.json` (`civ`) o ruta a un archivo del repositorio.
- `narration`: archivo dentro de la carpeta del episodio; la música baja automáticamente bajo la voz.
- Los efectos se generan solos a partir de lo que ocurre en pantalla (construcciones, eras, monedas, crisis, cortes…).

## Short a partir de un largo

`short.json` con `"extends": "episode.json"` y sus propios `duration`, `time`, `events`, `camera`, `texts`, `ui`
(mismo mundo y civilizaciones). También existe `shortWindow: { from, to }` para recortar un tramo del largo.

## Ejemplos incluidos

- `two-islands-1000-years/` — evolución completa de dos civilizaciones (largo + Short).
- `island-war/short.json` — tres guerras a lo largo de las eras (canoas y garrotes; caballeros, murallas y galeones; tanques por el puente y conquista).
- `no-women-island/short.json` — isla superpoblada solo de hombres frente a una pequeña isla mixta (demografía, ciudad fantasma).
- `_feature-test/`, `_sim-sandbox/` — pruebas (las carpetas que empiezan por `_` no se renderizan solas en GitHub).

## Head-to-head experiments (example: `geniuses-vs-humans`)

Mode `simulation`: the outcome comes from the rules; nothing is scripted except the final `campaign` start.

| Field | What it does |
|---|---|
| `world.mirror: true` | the right half of the map mirrors the left one (fair, equivalent territories) |
| `barrier: {x0,y0,x1,y1,untilYear}` | energy wall between the civs; nobody builds across it; it collapses (FX + shake + `barrier` log) at `untilYear` |
| `sim.popScale` | people per house/farm multiplier (lets 1,000+ people live in the Stone Age) |
| `sim.randomRate` | random events per civ per 10 years (plague, fire, meteor, quake, famine, baby boom, lab accident, rebellion, crisis, rare material, golden age) |
| civ `empty: true`, `emptyAt` | starts with nothing; the first shelter is built at `emptyAt` |
| civ `techPath` | tech tree from `engine/sim/techs.ts` (`genius`, `human`); techs need science + ore/stone/special materials; era follows the number of techs |
| civ `maxEra` | era cap for that path (humans stop at Modern) |
| civ `founders: [{name, sex, diesYear}]` | named villagers (slots 0..n); markers `villager:<civ>:<n>`; `founderDeath` log |
| traits `science`, `growth`, `longevity`, `military`, `industry` | multipliers |
| event `{type:'campaign', civ, with, duration}` | total war resolved by Lanchester rules: chained battles, reinforcements, robots converted, front advances, capital captured |
| `hud: {mode:'versus'}` | side stat panels, year + barrier countdown, discovery cards, decade stamps + reports, war panel, final results (`ui show final`) |
| `camera2` + `ui show split` | split screen: left = `camera`, right = `camera2` |
| text style `number` | big number + caption at `x`,`y` (0..1 of the screen): `"2|GENIUSES"` |
| `audio.musicPlan: [{t, track, vol}]` | music sections with crossfades (`synth:music_mystery`, `synth:music_future`, `synth:music_tension`, or a repo file; `null` = silence) |
| `audio.narrationClips` | one clip per line, written by `tools/place_narration.py` |

Narration workflow: write `narration.json` → `python tools/build_voice_script.py experiments/<slug>` →
the user runs `voice/GENERAR_VOCES_*.bat` (ElevenLabs, their key) → `python tools/place_narration.py experiments/<slug> <clips folder>`.

## Fantasy-world features (WorldBox-style, our own take)

See `experiments/feature-showcase` for everything in one episode; sandboxes: `_kingdoms`, `_powers`, `_creatures`.

**Races** — civ `race`: `human`, `orc` (strong, aggressive, fewer ideas), `elf` (science, very long lives, slow growth),
`dwarf` (industry, sturdy), `goblin` (breed fast, weak). Changes people (skin, size, ears, tusks, beards), town tint
and traits (multiplied into the civ's own `traits`). Defined in `engine/sim/races.ts`.

**Kingdoms** — `sim.diplomacy: true`: named kings/queens with reigns (`ch.rulers`), deaths and coronations, succession
crises that split the realm (a splinter kingdom is created automatically per civ), relations that drift (race, religion,
borders, aggression), alliances that join wars, automatic wars (`campaign` with `partial`: winners capture towns),
peace treaties and cooldowns. Labels show the current ruler.

**Religions & cultures** — on with `sim.diplomacy` or `sim.beliefs: true`. Civs found faiths ("Order of the Flame"…) and
cultures that spread to neighbours/allies. Map overlays: `ui show ["religion"]` / `["culture"]`.

**God powers** (events; `civ` = target, optional `at`, `duration`, `toast`): `tornado`, `lightning`, `storm`, `acidrain`,
`lava` (`count` tiles), `nuke` (`radius`), `blackhole`, `bless`, `curse`, `vanish` (`share` of everyone), `zombies`
(spreads to neighbours), `terraform` (`kind: island|mountain|sink`, `at`, `radius`: the map really changes).

**Creatures** — wildlife on by default (`sim.animals: 0` to turn off; 2 = more): sheep at farms, deer and wolves in forests.
`monster` events: `kind: dragon|crab|serpent`; the town fights back and wins or loses by its strength (`outcome` forces it).
`bandits` (`count`): a real battle against raiders who loot gold if they win.

**World ages** — `{ "type": "age", "kind": ..., "duration": s }`: `shadows`, `frost`, `embers`, `fury`, `marvels`, `sun`,
`rain`, `bloodmoon`, `hope` (ends the current one). Each tints the world, adds particles, changes food/growth/science/
mortality/aggression and shows a banner + chip.

**Magic biomes** — `world.magic: [{kind, x, y, r}]` from the start or `{ "type": "biome", "kind", "at", "radius" }` later:
`crystal`, `candy`, `corrupted`, `mushroom`, `swamp` (ground colour + their own trees).
