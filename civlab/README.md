# Civilization Engine (Civilization Lab)

Herramienta interna para producir los vídeos del canal **Civilization Lab**: un pequeño mundo vivo en
perspectiva isométrica suave (islas, bosques, montañas, habitantes, barcos, ciudades que evolucionan de la
Edad de Piedra al futuro) que se controla **solo con un archivo JSON por episodio**.

- Mismo motor para vídeos largos (1920×1080) y Shorts (1080×1920).
- **Modo director** (los acontecimientos del guion ocurren exactamente cuando se piden) y **modo simulación**
  (reglas de producción, consumo, crecimiento y eventos aleatorios reproducibles con una semilla).
- Render **determinista**: cualquier fotograma se calcula solo a partir de (episodio, tiempo), así que el vídeo
  se reparte entre muchas máquinas de GitHub Actions y se une sin recodificar.
- Vista previa en el navegador para revisar escenas sin renderizar (también publicada en GitHub Pages).
- Sistemas incluidos: eras (Piedra → Futuro), economía, demografía (hombres, mujeres, niños, nacimientos, muertes),
  guerras (ejércitos por era, marchas, desembarcos navales, asedios, murallas, conquista), comercio, puentes,
  migraciones, epidemias, meteoritos, volcanes, terremotos, tormentas, noche, bocadillos de emoción, marcadores y contadores,
  revoluciones y guerras civiles, disturbios, cohetes, ovnis, fuegos artificiales, invierno, sequía, descubrimientos de oro/petróleo,
  tráfico por las carreteras (carros → coches → autobuses → coches flotantes), aviones entre ciudades y gráficas en directo.
- Arte fijo (edificios de todas las épocas y montañas) generado con Google Flow: `assets/sprites/flow/` (ver `tools/import_flow.py`);
  lo que se mueve (personas, árboles, barcos, vehículos) es procedural.

```
civlab/
  engine/            código del motor (TypeScript, Canvas 2D)
    core/            semillas, ruido, proyección isométrica, plataforma (Node / navegador)
    config/          formato del episodio (schema.ts)
    world/           generación del mundo, textura del terreno, rutas
    sim/             simulación + modo director → "Chronicle" (línea temporal completa)
    art/             arte procedural: edificios por era, naturaleza, habitantes, barcos
    scene/           cámara, agentes, efectos, interfaz, composición del fotograma
    node/            CLI de render, hojas de revisión, cues de audio, plan de GitHub
    preview/         vista previa en el navegador
  audio/             mezclador (mix.py), efectos sintetizados (synth.py), biblioteca de sonidos
  assets/fonts/      Lilita One + Fredoka (OFL)
  assets/sprites/    (opcional) PNG que sustituyen sprites procedurales — ver su README
  experiments/       un episodio por carpeta: episode.json (largo) + short.json (Short)
  docs/              formato del episodio y cómo ampliar el motor
  tools/             render local y scripts usados por GitHub Actions
```

## Uso rápido

```bash
cd civlab && npm ci
# hoja de revisión (24 fotogramas repartidos por el vídeo)
npx tsx engine/node/cli.ts sheet two-islands-1000-years --n 24 --out /tmp/sheet.jpg
# un fotograma concreto
npx tsx engine/node/cli.ts still two-islands-1000-years 150 --out /tmp/f.png
# Short (usa experiments/<ep>/short.json)
npx tsx engine/node/cli.ts sheet two-islands-1000-years/short.json --format short
# vista previa interactiva → http://localhost:8080/preview/
npm run preview
# render completo en esta máquina (vídeo + audio)
tools/render-local.sh two-islands-1000-years long
```

## Render en GitHub

- **Automático:** hacer push de un `episode.json` o `short.json` nuevo o modificado en `civlab/experiments/`
  renderiza ese episodio (`short*.json` → Short 1080×1920; el resto → largo 1920×1080).
- **Manual:** Actions → **civlab** → Run workflow (episodios, formatos y nº de máquinas).
- Flujo: `plan` reparte los fotogramas → `render` (hasta 20 máquinas, todos los núcleos de cada una) →
  `finish` une las partes sin recodificar, mezcla el audio y publica el MP4 en **Releases** (`civlab-…`).

## Rendimiento

~170 ms por fotograma 1440p en un núcleo. Un vídeo de 8 min (14.400 fotogramas) en 20 máquinas de
4 núcleos tarda unos pocos minutos de render por máquina. Las claves: terreno pre-proyectado en isométrico,
sprites cocinados una vez con niveles de detalle (mipmaps) y convertidos a imágenes, y efectos sin estado.

## Documentación

- [docs/EPISODE_FORMAT.md](docs/EPISODE_FORMAT.md) — referencia completa del JSON de episodio.
- [docs/EXTENDING.md](docs/EXTENDING.md) — añadir eras, edificios, acontecimientos, civilizaciones, sonidos y arte.
- [CLAUDE.md](CLAUDE.md) — flujo de producción de un vídeo nuevo.
