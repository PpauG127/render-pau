# Canal: Civilization Lab (inglés, EE. UU.)

Experimentos de civilizaciones, sociedades ficticias y mundos hipotéticos ("I Gave Two Civilizations 1,000 Years
to Evolve", "I Gave One Island Infinite Money"…). Largos ~8 min 1920×1080; Shorts 35–55 s 1080×1920.
Se presentan como **experimentos hipotéticos animados**, no como simulaciones científicas.
Hablar con el usuario en español; todo el contenido del vídeo en inglés.

## Flujo para un vídeo nuevo (no tocar `engine/` salvo para añadir capacidades reutilizables)
1. Guion por escenas (tabla: tiempo, narración EN, acontecimiento, plano). El usuario aprueba.
2. Narración (voz IA) → `experiments/<slug>/narration.mp3`; ajustar tiempos del guion a la voz.
3. `experiments/<slug>/episode.json` (copiar `two-islands-1000-years` como base): mundo, civs, `time`,
   `events` (modo director, sincronizados con la voz), `camera`, `texts`, `ui`, `audio`.
   Short: `short.json` con `"extends": "episode.json"`.
4. Revisión: `npx tsx engine/node/cli.ts sheet <slug> --n 24 --out /tmp/s.jpg` (y `--format short`). Corregir todo junto.
5. Push → Actions **civlab** renderiza en paralelo y publica en Releases (`civlab-<id>-<formato>-N`).
6. Paquete: 5 títulos (<60 car.), descripción con keywords, 10 hashtags, texto miniatura (≤4 palabras).

## Reglas visuales
Gancho en 0–3 s (título grande + mundo vivo); un cambio de plano cada 4–10 s; interfaz mínima en Shorts
(nada importante en los 300 px inferiores ni en el borde derecho); cifras en pantalla = cifras de la narración
(usar eventos `population`/`set`).

## Ahorro de tokens
Editar JSON con scripts cortos; revisar con hojas pequeñas (`--n 12`) y `still` solo en las escenas tocadas;
render pesado siempre en GitHub.
