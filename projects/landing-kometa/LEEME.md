# Landing de Kometa (enlace de la bio)
Vive en la rama `gh-pages` (`index.html`, `m/` clips, `f/movil` y `f/ancho` fotogramas, `s/` versión ligera). `/ao/` y `/ytt/` no se tocan.
- Fuente: `plantilla.html`. No editar `index.html` a mano.
- El scroll mueve dos videos en 2K que pasó el dueño: Júpiter (IMG_5914, arriba) y agujero negro (IMG_5922, precio).
- Rehacer: carpeta `$TRABAJO` con `v14/%04d.png` (500) y `v22/%04d.png` (480) extraídos con ffmpeg a 2560x1440 y carpetas `sq2/movil`, `sq2/ancho`; `TRABAJO=… python3 compon.py`; `TRABAJO=… SITIO=<copia de gh-pages> python3 mete.py`. Si cambian los fotogramas, subir el número `?v=` de la plantilla.
- Letra: Barlow Condensed (la de los videos) + Figtree. Oro = marca y botones; sin azul ni morado (lo pidió el dueño).
- Contador: constantes `INI` y `FIN`. Al llegar la fecha se oculta solo; ese día hay que subir el precio en Hotmart.
- Pago: constante `PAGO`; añade `?src=bio-hero|antes|precio|cierre|barra` para saber qué botón vende.
- Los archivos del producto NO van en este repositorio, porque es público.
- Logo dorado: `../branding/kometa/*.svg`, sacado de la hoja de marca con `logo_vector.py`.
- Carrusel «canales de verdad»: listas `PERF` y `VIST` (datos reales). `RESENAS` está vacía: solo opiniones reales de compradores con permiso, nunca las ficticias del zip.
- Videos de `m/`: 720p, crf 25, faststart. Si el iPhone está en ahorro de batería sale ▶ y se tocan.

## Versión del Sol (la actual)
- Fondo propio: `../espacio-sol/web.py render` (MODO=movil|ancho) → 168 fotogramas de presentación + 40 de la galaxia tras el precio. `mete.py` los pasa a WebP y monta la página. Sustituye a los clips de Júpiter y a `compon.py`.
- `VIA` en el JS decide cuándo viaja la cámara: entre textos se mueve, mientras se lee casi se para. No se mezclan fotogramas (evita el efecto borroso).
- Orden: qué es → tres pasos → la IA trabajando → resultado → paquete y compra → ejemplos → comparación → negocios → IA → canales → precio → dudas.
- El crédito de texturas del pie es obligatorio (CC BY 4.0).
