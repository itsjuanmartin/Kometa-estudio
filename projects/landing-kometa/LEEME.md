# Landing de Kometa (enlace de la bio)
Vive en la rama `gh-pages` (`index.html`, `m/` clips, `f/movil` y `f/ancho` fotogramas). `/ao/` es la página de Archivo Oscuro: no se toca.
- El scroll mueve la cámara del motor de `espacio-jupiter`: `a###` (espacio → tormentas, 120) y `b###` (interior, 48, detrás del precio).
- Rehacer fotogramas: `SALIDA=dir python3 fotogramas.py movil|ancho k n` (n procesos, k = cuál) y pasar a WebP calidad 62.
- Contador: constante `FIN` del `index.html`. Al llegar la fecha se oculta solo; ese día hay que subir el precio en Hotmart.
- Enlace de pago: constante `PAGO`; añade `?src=bio-hero|bio-precio|bio-barra` para saber qué botón vende.
- Los archivos del producto NO van en este repositorio, porque es público.
