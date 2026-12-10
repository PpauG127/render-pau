# Sustituir sprites por PNG (opcional)

Todo el arte se dibuja por código. Para usar ilustraciones propias (p. ej. generadas con Google Flow):

1. Exportar el PNG con fondo transparente, perspectiva isométrica (paredes visibles: sur-izquierda y
   este-derecha), luz desde arriba a la izquierda.
2. Guardarlo en esta carpeta y declararlo en `manifest.json`:

```json
{
  "house:2": { "file": "house_medieval.png", "bounds": [-1.2, -1.6, 1.3, 1.0] },
  "nature:oak": { "file": "oak.png", "bounds": [-0.6, -1.4, 0.8, 0.3] }
}
```

- Clave = `tipo:era` para edificios (`house:2`, `center:3`…) o `nature:<tipo>` (`oak`, `pine`, `mountain`…).
- `bounds` = rectángulo `[x0, y0, x1, y1]` en unidades de pantalla respecto al punto de anclaje: esquina norte de
  la parcela para edificios, base del tronco para la naturaleza. Una casilla mide ≈1,41 de ancho y 0,82 de alto.
- La forma rápida de acertar: `npx tsx engine/node/cli.ts still <ep> <t>` y ajustar `bounds` hasta que encaje.

Los colores de civilización no se aplican a PNG; para tejados/banderas del color de cada civilización se
recomienda mantener el arte procedural o crear una versión por color con la clave completa
(`house:2:#e5533d:0.48` — ver `buildingSprite` en `engine/art/sprites.ts`).
