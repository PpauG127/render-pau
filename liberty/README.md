# Nobody Wanted the Statue of Liberty
Vídeo largo (25 min, 1920x1080, 30 fps) del canal de construcciones y motor 3D reutilizable.
- `film/`: escenas en three.js. Cambiar `film/job.json` y hacer push a `liberty-film` lanza el render en paralelo; el MP4 sale en Releases.
- `voice/`: voces provisionales (Chatterbox). `lines.json` = narrador, `dialog.json` = personajes (cada push las regenera).
- `tools/`: voz y tiempos (`long.py`), música y efectos (`audio.py`, `sfx.mjs`) y revisiones.

## Estilo del canal (decidido con el usuario)
- Inglés, humor ligero, soleado. Personajes que hablan entre ellos (1-4 frases cortas, un remate) entre bloques del narrador.
- Sin subtítulos incrustados y con muy poco texto. El dato va en una ficha pequeña a un lado (`panel`), nunca a pantalla completa.
- Fondos siempre llenos: ningún color plano. Mapas con costas reales; la línea llega hasta el barco y el barco apunta al destino.
- Nada flota ni parpadea. Lo importante (aquí la estatua) debe parecer real desde el segundo uno.
- Nunca decir "quédate hasta el final". Pregunta abierta al principio, resuelta al final; algo importante en cada párrafo.

## Orden de trabajo
1. `script.js` (narrador: `|` cambia de plano, `^` marca un momento) y `conv.js` (diálogos).
2. `export.mjs` → voces en GitHub → `long.py` → `sfx.mjs` → `audio.py` (-14 LUFS).
3. Revisar todos los planos: `sheets.mjs 0 999 .5` y `.85`, `zf.mjs` (parpadeos), `ground.mjs` (gente flotando), `strip2.mjs` (labios).
4. `sync.sh`, subir `v` en `job.json` y push.
