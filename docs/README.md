# Sitio web de Integrated

El workflow `.github/workflows/deploy-pages.yml` publica la carpeta `docs` en
GitHub Pages cuando cambian los archivos del sitio en `main`, después de cada
GitHub Release publicada y cuando el workflow `Build installers` termina con
éxito. Este último disparador también cubre releases creadas automáticamente
con `GITHUB_TOKEN`. La primera vez, habilita **Settings → Pages → Build and
deployment → Source: GitHub Actions**. Después, el sitio y su archivo
`release.json` se actualizan automáticamente; la página consulta ese manifiesto
al abrirse y cada 30 segundos si permanece abierta. El archivo se solicita sin
caché del navegador. Si el manifiesto aún no está disponible, la página usa
GitHub Releases como respaldo.

La sección de descargas enlaza directamente los instaladores adjuntos a la
release más reciente. Los ejemplos se mantienen en `examples.json`;
`tests/test_vocabulario.py` verifica que el traductor acepte cada programa
publicado.

La versión inicial no permite subir imágenes ni comentarios públicos y no
inventa enlaces de tutoriales. Para añadirlos, primero habrá que seleccionar
material aprobado y valorar almacenamiento, moderación y protección contra
spam. Los cambios de contenido pueden probarse abriendo `index.html` en un
navegador; la consulta de descargas y la carga de ejemplos requieren servir la
carpeta por HTTP. `release.json` se genera durante el despliegue; no se mantiene
a mano en la rama.
