# La Tierra se está rompiendo (Geominuto)

Película de ~25 min con los 7 continentes sobre el mapamundi. Motor propio en Python + cairo.

- Render en la nube: Actions → **tierra** → Run workflow (o push de `geominuto/tierra/job.txt`). Reparte las 51 escenas entre 20 máquinas y publica el mp4 en Releases (`tierra-<n>`).
- Audio final: `geominuto/audio/tierra.m4a` (voces + música + efectos, ya sincronizado).
- `tts/cache/*.json`: duración y movimiento de boca de cada frase (las voces ya están mezcladas en el audio).
- Revisión local de un fotograma: `python -c "import mbuild,render_gh"` y `world.render(escena, t, ctx)`.
