# GEOMINUTO — render en la nube

Independiente del resto del repo. Para renderizar un vídeo: escribir su nombre en `geominuto/jobs/render.txt` y hacer push
(o Actions → geominuto → Run workflow). El mp4 aparece en Releases con la etiqueta `geo-<vídeo>-<n>`.

- `sites/<vídeo>/`: vídeo ya compilado (bundle.js) y su nº de fotogramas (`frames.txt`).
- `audio/<vídeo>.m4a`: mezcla final (música + efectos, o voces cuando las haya).
- `fonts/`: tipografías fijas para que el render sea idéntico al local.
