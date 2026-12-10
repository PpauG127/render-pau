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
| `coins` | `amount?` | Solo efecto visual de monedas. |
| `set` | `stat`, `value` | Fija una estadística (`pop`, `gold`, `food`, `science`, `era`…). |

## `camera`

```json
{ "t": 12, "target": "civ:aurelia", "view": 11, "ease": "inOut", "cut": false, "drift": 1 }
```
- Cada clave dice dónde **llega** la cámara en `t`; entre claves se interpola con `ease` (`inOut`, `out`, `in`, `linear`, `back`).
- `cut: true` ⇒ corte seco en `t` (suena un whoosh).
- Objetivos: `world`, `civ:<id>`, `island:<id>`, `between:<a>:<b>`, `villager:<civ>:<n>` (sigue a un habitante),
  `boat:<n>` (sigue a un barco comercial), o coordenadas `x`, `y`.
- `view` = unidades visibles en el lado corto de la imagen (menor = más cerca; 5–8 primer plano, 11–18 ciudad, 40+ mundo).
  En Short el mismo `view` se mide sobre el ancho; los objetivos `world`/`island`/`between` se encuadran solos para cada formato.
- `drift` = balanceo suave (0 = fija).

## `texts`

```json
{ "t": 0.4, "d": 5.4, "text": "I GAVE TWO CIVILIZATIONS 1,000 YEARS", "style": "title", "format": "long" }
```
Estilos: `title` (grande, centrado), `chapter` (capítulo), `caption`/`subtitle` (subtítulos abajo, por encima de la zona segura del Short), `label`.

## `ui`

```json
{ "t": 228, "show": ["compare"], "compare": "pop" }
```
Elementos: `year`, `civs` (tarjetas), `compare` (barra comparativa), `toasts` (notificaciones), `labels` (cartel
sobre cada ciudad), `territory` (fronteras). Por defecto todo visible salvo `compare`.
`compare`: `pop`, `gold`, `science`, `territory`, `food`, `wood`, `stone`, `era`.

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
