# APRENDIZAJE — lo que nos gustó y lo que no (leer ANTES de cada video)

Archivo «bola de nieve»: cada corrección del usuario y cada dato propio se apunta aquí, con fecha, para que el
siguiente video salga mejor que el anterior. Regla: si el usuario corrige algo, se anota aquí en el mismo turno.

## 1. Lecciones del usuario (feedback real)
| Fecha | Lo que pasó | Regla que queda |
|---|---|---|
| 12/2026 | La voz gratuita sonaba «demasiado robótica» | Narrador SIEMPRE con voz buena (la graba el usuario en ElevenLabs). Voces gratis/Chatterbox solo para personajes secundarios. |
| 12/2026 | «La voz va un poco lenta» | Todo narrador pasa por `prep.py`: pausas ≤0,32 s y atempo 1,10. |
| 18/12 | «No hiciste lo de decir al inicio ganó tal…» | «Ganó la A/B» = etiqueta en pantalla ≤1,5 s encima de la acción; nunca la primera frase hablada. |
| 18/12 | Final con tarjeta crema/amarilla | Prohibida. Final = animación cool + «Vota en los comentarios para la siguiente parte» hablado. |
| 18/12 | Comentario fijado largo | Solo `🅰️ … / 🅱️ …`, nada más. |
| 19/12 | «Quiero que te esfuerces» (guion No te mires) | Antes de escribir, desmontar la referencia beat a beat (segundo a segundo) y copiar la ESTRUCTURA, no la trama. |
| 19/12 | «Ese fantasma del espejo asusta 0» (bolita negra con ojos y sonrisa) | Nada tierno: el monstruo es «tu cara, pero mal» (`series/creepy.js` → `wrong()`): proporciones humanas rotas, ojos negros con pupila mínima, boca demasiado ancha, cabeza ladeada, tics. Se ve en destellos, cada vez más cerca, y hay UN susto real con golpe. |
| 19/12 | «La voz está más bajita que los sonidos» | La voz manda: con voz la cama (música+efectos) baja a −12 dB; sin voz vuelve a −2 dB. Solo los golpes de susto/suspenso quedan libres. |
| 19/12 | (detectado en revisión) El susto del reflejo tapaba «moverse» | El golpe de susto va DESPUÉS de la palabra (en la pausa), nunca encima. Comprobar con `tools/revisar.py`. |
| 19/12 | Short YSTT «nazis»: «Esas animaciones NO ME GUSTAN… no estás aplicando lo aprendido» (toon plano con TOMI cabezón, fondos de cajas) | Para Shorts de historia el estilo toon simple NO va. Referencia en tendencia (`investigacion/ref_pangea_reel.png`, 147 mil ♥): globo terráqueo realista con relieve que gira y hace zoom al lugar, etiquetas de país en mayúsculas con sombra, título grande con serif en caja blanca arriba sobre fondo de papel cuadriculado, subtítulo en caja gris translúcida, «PARTE 1». Y SIEMPRE: primero UNA escena de prueba para aprobar el estilo, luego el video entero. |
| 19/12 | Nuevo logo del canal YSTT (globo con corona dorada, Sudamérica, anillo dorado, botón rojo de YouTube) | Logo en `projects/branding/ystt/logo_2026-12.png`; el canal se está actualizando: usar el logo nuevo (cierre y pedido) y la estética globo + dorado en lo nuevo. |
| 19/12 | Prueba del globo: «las letras con los fondos y más están descuadrados» | Todo texto en caja: medir con `measureText` (ancho y `actualBoundingBoxAscent/Descent`), caja ajustada al texto con padding igual a los lados, texto centrado horizontal Y verticalmente; nunca cajas de ancho fijo. Revisar stills al 100 % antes de entregar. |
| 19/12 | «Todo me sale pago» (recursos) | Recursos gratis conectados: SFXMint CC0, Poly Haven, ambientCG, Hugging Face, Wikimedia. Efectos propios con ElevenLabs sin preguntar (no guiones largos). |

## 2. Datos propios del canal
- IG/TikTok: la Parte 1 tiene 5–7× más vistas que la P3. YouTube: la P4 de 90 s cayó a 27,6 % visto → duración 60–75 s.
- 22/12 · YSTT Short «¿Y si ganaban los nazis?» (estilo globo realista + fotos de archivo + textos centrados, 1:26): 1,3 mil vistas en 14 h, **65,9 % de reproducción promedio**, 2.º de los últimos 10. → Este estilo SE QUEDA para YSTT. Los comentarios debaten el «qué pasaría en otros países» (Italia, España): buena semilla para el siguiente.
- 23/12 · Archivo Oscuro (23 suscriptores, 6 mil vistas en 28 días): La Circular P3 457 vistas en 23 h con 48,1 % de reproducción (sube vs. partes anteriores); No te mires P1 1,2 mil en 3,5 días. Ganó la B en la P3.
- 24/12 · Usuario: al final de los videos (sobre todo en el FINAL de una serie) pedir que se suscriban para más historias → en el cierre usar la frase del canal «Si llegaste hasta aquí, suscríbete y activa la campanita…» con botón SUSCRÍBETE animado + campanita.
- Lo que más funciona en la referencia: gancho imposible en la 1.ª frase, reglas numeradas en pantalla, dilema A/B tipo videojuego.

## 3. Método aprendido (tutorial «canal de 300 M de vistas en 2 meses», youtu.be/TNT-9x8NCY0)
1. **Motor = fábrica.** Carpeta con: hoja de reglas (biblia + `patron.md` + este archivo), piezas que se repiten
   (`series/la-circular/metro.js`, `series/safe.js`, `series/creepy.js`) y el programa (`render.mjs`). El primer video cuesta; los siguientes reacomodan piezas.
2. **Esencia propia.** Se copia el FORMATO, nunca la idea ni el personaje: «si lo haces igual vas a ser uno más». Cada serie tiene su monstruo/regla/objeto propio.
3. **Investigación** (`series/investigacion/`): lo que funciona en canales de referencia (ganchos, miniaturas, textos, ritmo). Actualizar cada 1–2 semanas.
4. **Aprendizaje** (este archivo): leerlo antes de cada video.
5. **La cámara está viva casi todo el tiempo** (aunque casi no se note) y **viaja con la voz**: empuja hacia el objeto cuando el narrador lo nombra y se acerca a la cara cuando el personaje se asusta → `Z.wordPush()` en `series/safe.js`.
6. **Primero una escena**, se compara con la referencia («¿por qué no se ve como la de ellos?»), se corrige, y solo entonces el video entero.
7. **Correcciones en un solo mensaje** (gasta menos): juntar todos los fallos con su segundo exacto.
8. **Revisión en dos pasadas antes de entregar**: una solo mirando la imagen, otra solo escuchando; anotar el segundo de cada fallo y corregir solo esos tramos → `python3 tools/revisar.py <video.mp4> --project projects/<p>`.
9. **Voz**: elegirla escuchando varias (la que dan ganas de seguir oyendo). Ya elegidas: Edoardo (Circular), Alberto Rodríguez (No te mires).
10. Opus construye (trabajo pesado); las decisiones se piensan antes de gastar.

## 4. Pendiente de aplicar en las siguientes partes
- 19/12: «No crees nuevamente los videos, ya los subí» → una vez entregado y subido, no se rehace; lo aprendido va a la siguiente parte.
- No te mires P1 (ya subido) tenía el susto encima de «vidrio»: en `projects/notemires-p1` ya está corregido (susto tras la palabra) para reutilizar en la P2.
