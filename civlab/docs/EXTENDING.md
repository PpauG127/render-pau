# Ampliar el motor

Regla general: los datos están en tablas y el arte en funciones pequeñas. Ningún cambio de este documento
requiere tocar la simulación ni el render salvo donde se indica.

## Añadir una era

1. `engine/sim/catalog.ts` → añadir una entrada a `ERAS` (capacidad por casa, rendimiento de granjas, ciencia
   necesaria, crecimiento, ingresos y `maxHouses`).
2. `engine/art/buildings.ts` → en cada función (`house`, `center`, `workshop`, `market`…) añadir la rama del
   nuevo índice y su altura en `ZMAX`. Sin rama, se usa el estilo más alto existente.
3. Opcional: color de carretera en `ROAD_COL` (`engine/scene/frame.ts`) y barco en `engine/art/units.ts`.

## Añadir un tipo de edificio

1. `catalog.ts` → `BuildingType` + entrada en `BUILDINGS` (huella, era mínima, regla de colocación
   `core`/`town`/`ring`/`coast`/`hill`, tiempo de obra, papel para los habitantes).
2. `buildings.ts` → función de arte con el kit `K` (`box`, `gable`, `pyramid`, `cyl`, `cone`, `dome`,
   `windowsFront`, `windowsSide`, `flag`, `shadow`). Coordenadas en casillas; `z` hacia arriba.
3. Si el constructor automático debe levantarlo, añadir la condición en el bloque *builder* de `sim/sim.ts`.
   Si solo aparece por guion, basta con `{ "type": "build", "building": "<nuevo>" }`.

## Añadir un acontecimiento

1. `engine/config/schema.ts` → añadir la variante a `EventCfg`.
2. `engine/sim/sim.ts` → `applyEvent`: cambiar estado y registrar en `log` (`kind`, `text`).
3. Opcional: efecto visual en `scene/frame.ts` (como `coins`/`eraBurst`), sonido en `node/cues.ts`, icono de
   notificación en `scene/ui.ts` (`icon`).

## Añadir civilizaciones

Solo JSON: otra entrada en `civs` con `id`, `name`, `color`, `start`. Con más de dos civilizaciones las tarjetas
se colocan solas; la barra comparativa compara las dos primeras.

## Sonidos

`audio/library.json`: nombre → archivo del repositorio (respetando su licencia: los SFX de `inkside/sfx` son
Pixabay Content License, la música de `flagclash/music` es CC0) o `synth:<nombre>` (generado en `audio/synth.py`,
sin licencia). Para usarlo en un evento concreto: `"sfx": "<nombre>"` en el evento.

## Arte generado con Google Flow (flujo actual)

1. En Flow (Nano Banana, formato 1:1) generar cada pieza fija con el estilo de los prompts existentes: objeto aislado,
   vista isométrica desde el sureste, fondo magenta liso #FF00FF, y **las partes que deben tomar el color de la
   civilización en rojo puro** (tejados, banderas, toldos). Empezar el prompt con una etiqueta `[CIV <tipo> <era><variante>]`.
2. Descargar las imágenes como `civ_<tipo>_<era><variante>.jpg/png` (si Flow junta dos objetos en una imagen:
   `civ_pair_<a>+<b>.jpg`, se separan solos).
3. `python3 tools/import_flow.py <carpeta>` → recorta, limpia el fondo y crea `assets/sprites/flow/manifest.json`.
   El motor elige la era más cercana disponible y la variante por edificio; si falta una pieza usa el dibujo procedural.

## Arte generado (otra herramienta)

El arte por defecto es procedural (coherente en luz y perspectiva, sin coste). Para sustituir cualquier pieza por
un PNG ver `assets/sprites/README.md`: la clave `house:2` reemplaza la casa medieval de todas las civilizaciones.
Mantener la misma perspectiva (isométrica, luz desde arriba-izquierda, sombra hacia la derecha) y fondo transparente.

## Mundos

Islas, continentes y clima se controlan en `world` del episodio. Para nuevas formas (anillos, archipiélagos
largos…) basta con varias `islands` con `sx`/`sy`. Biomas y colores: `world/generate.ts` (`classify`) y
`world/terrain.ts` (`PAL`).

## Comprobaciones antes de subir cambios

```bash
npm run check                                   # tipos
npx tsx engine/node/cli.ts sheet <ep> --n 12    # hoja de revisión
npx tsx engine/node/cli.ts bench <ep>           # ms por fotograma
```
