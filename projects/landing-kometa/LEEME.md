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

## Versión actual (sin escenas de scroll)
- El dueño descartó que haya que bajar para que «pase algo»: nada de secuencias ni secciones fijas atadas al scroll.
- `plantilla.html` es la página final: se copia tal cual como `index.html` en `gh-pages`.
- Fondo: `fondo.sh m` → video en bucle de 30 s (portada), giro de la galaxia (precio) e imágenes `g/` para iPhone en ahorro de batería.
- El chat, el carrusel y los canales se mueven solos. El crédito de texturas del pie es obligatorio (CC BY 4.0).
- Planetas en vivo (WebGL, `.pl[data-p]`, ajustes en `P`): mapas `m/p/*.webp` de Solar System Scope (CC BY 4.0) y NASA (Tierra, noche, Mercurio sin color). Se cargan y se liberan según la sección.
- Aviso rojo cada 40 s con la fecha real (`FIN`). No usar un contador que se reinicie en cada visita: es una oferta falsa y en España/UE está prohibido.
- Oferta de 5 minutos: apagada hasta tener `CUPON` en el script (precio normal en Hotmart = `NORMAL` + cupón que lo deje en 14,99 €). No se reinicia; al acabar, la página enseña y enlaza el precio normal. Vista previa: `?oferta=prueba`.
- `VIST`: reels de otros creadores con enlace. Si se cambia uno, actualizar la suma (`#mill` y `N`).
