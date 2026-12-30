# Y Si Te Tocara — reglas de entrega
- Vídeo largo: entregar SIEMPRE la versión de `tools/deliver.sh` (1080p, CRF 29, -tune animation, AAC 128k, faststart). Objetivo ≈ 4–5 MB por minuto (EP01: 57 MB). Así se puede descargar en iPhone.
- Shorts: `tools/make_short.py` (ya pesan 10–25 MB).
- Guion: un solo bloque de ~14.000 caracteres (ElevenLabs de pago, administrar créditos).
- Nombre del canal en todo lo visible (rótulos, Shorts, portadas, descripciones): «Y Si Te Tocará» (con tilde). En guiones para ElevenLabs escribir «tocará».
- Copys de Shorts y TikTok: máximo 100 caracteres. Etiquetar IG/TikTok: @YSiTeTocaraATi (confirmado).

## Calidad extra (nov 2026)
- **Sincronización palabra a palabra con Whisper** (sustituye a align_silence cuando hay red):
  `HF_HUB_DISABLE_XET=1 python3 tools/align_whisper.py --project P --model medium`
  (~8 min por 10 min de audio en CPU). Mantiene el texto exacto del guion y toma los tiempos del audio.
  Sin `initial_prompt`: con él Whisper se salta el arranque.
- **Fotos reales** (solo dominio público / CC):
  `python3 tools/fetch_photo.py search "tema"` → `python3 tools/fetch_photo.py get "File:..." --out P/assets/photos --name x`
  Escribe `CREDITOS.txt` para la descripción. Rechaza solo licencias no libres y autores de agencia (Capa, Getty, AP…).
  En la escena: `const PH = await loadPhotos({x:'/project/assets/photos/x.jpg'})` y
  `photoMoment(g, t, PH.x, {caption, credit, theme:'warm'|'dark'})` (engine/photo.js).
  Nunca escenas del crimen, autopsias ni víctimas fallecidas.
- **Música con licencia** (Kevin MacLeod, CC BY 4.0): `python3 tools/music_lib.py fetch` → assets/music/<mood>/.
  mix.py la usa por defecto (`config.music.source = "library"`; `"procedural"` para la generada).
  Deja `out/CREDITOS_MUSICA.txt` → pegar en la descripción del vídeo.

## Cierre de los Shorts (regla fija, nov 2026)
- `tools/make_short.py` ya monta el final: pregunta gancho + «Encuentra la historia completa en YouTube ▶» (discreto) + SUSCRIBIRSE.
- En cada COPY de episodio, la sección de Shorts lleva el bloque «CIERRE DE CADA SHORT».
- En los guiones (los dos canales), cada Short planificado termina con la frase hablada «Encuentra la historia completa en YouTube.»: se genera como línea suelta en ElevenLabs (~45 caracteres) y se usa como --endvoice.

## Lip-sync real (obligatorio, nov 2026)
- Después de alinear: `python3 tools/mouth_env.py --project P` → `timeline/mouth.json` (apertura de boca cada 10 ms según la voz real; cerrada en pausas).
- En las escenas, la boca de cualquier personaje que "habla" usa `mouthAt(tiempoGlobal)` (ver `projects/ao-001-binance/scenes/director.js`: `GT`, `mouthAt`, `talkNow`). Prohibido usar `Math.sin(t * 11)` para hablar: mueve la boca en los silencios y baja la retención.
- Personajes que no son el narrador: boca cerrada (talk 0) salvo que tengan su propia línea.
- Cambios de escena: disolvencia corta (`in: {type: 'fade', dur: 0.25}`).

## Portadas de TikTok/IG (nov 2026)
- Solo Archivo Oscuro lleva portada diseñada (kit2.mjs, 1080x1920).
- Y Si Te Tocará: sin portada diseñada; se elige un fotograma del propio Short (título visible + cara expresiva).

## Estructura obligatoria (desde 14 nov 2026)
**Shorts / Reels (30–60 s):** GANCHO (0–3 s: la frase más impactante) → PROBLEMA (~35 %: el conflicto) → SOLUCIÓN (~35 %: el giro/revelación) → PEDIDO (últimos 4–5 s: voz + pantalla «SÍGUENOS · GUÁRDALO»).
- El pedido hablado es una línea suelta de ElevenLabs por episodio (ver `lineas_pedido_shorts.txt`) que se usa como `--endaudio`.
- Fin de pantalla: pregunta + «Encuentra la historia completa en YouTube» + botones SÍGUENOS / GUÁRDALO.
**Vídeos largos:** petición de comentario en un momento concreto (≈ 40 % del vídeo, tipo «escribe ESPÍA o ESCÁNDALO»), retomada al final; cierre con «guarda este vídeo y suscríbete».
**Ritmo de publicación:** 2 Shorts/Reels al día por canal (mañana ~13:00 y noche ~21:00, hora de España).

**Frase de pedido (fija):** vídeos largos → «Suscríbete y guarda este vídeo para que te salgan más historias como esta.» · Shorts/Reels → «Síguenos y guarda este vídeo para que te salgan más historias como esta.»

## Copy de Shorts/Reels (desde 14 nov 2026)
- Toda descripción (YouTube, TikTok, IG) empieza con: «VIDEO COMPLETO EN EL LINK | …»
- Comentario fijado = debate con 2 opciones votables con emoji + adelanto de algo que solo está en el vídeo completo. Nunca un simple «¿qué opinas?».

## Gancho favorito (desde 14 nov 2026)
«Te dijeron que X, ¿verdad? Pues la verdad es que no…» → y seguir con la historia. Usarlo al inicio de vídeos largos y como gancho de Shorts cuando el tema lo permita.

## Cierres hablados de Shorts (reutilizables)
- `assets/cierres_shorts/*_cierres.txt`: 5 frases por canal, grabadas una sola vez. Audios en `assets/cierres_shorts/<canal>/cierre_N.mp3`.
- Cada episodio rota los 5 cierres entre sus 5 Shorts (Short 1 → cierre 1 … Short 5 → cierre 5) usando `--endaudio`.
- (15 nov) Se usan 3 cierres compartidos por los dos canales en `assets/cierres_shorts/audio/`: `cierre_guarda.mp3`, `cierre_comenta.mp3` y `cierre_youtube.mp3` (pendiente). Rotación en 5 Shorts: guarda → comenta → youtube → guarda → comenta.
- (15 nov) `cierre_youtube.mp3` («…el expediente completo está en YouTube») = SOLO Archivo Oscuro. Y Si Te Tocará tendrá su propia versión `cierre_youtube_ystt.mp3` («…la historia completa está en YouTube», pendiente de grabar). `cierre_guarda` y `cierre_comenta` sirven para los dos canales.

- (15 nov) **Cierre «Parte 2» (prioridad, para convertir vistas en seguidores):** los Shorts 1–4 de cada episodio cierran con «Sígueme para no perderte la parte 2» + tarjeta en pantalla «PARTE 2: <título del siguiente Short>». El Short 5 (último) cierra con «la historia completa está en YouTube, link en mi perfil». Audios: `assets/cierres_shorts/audio/cierre_parte2.mp3`, `cierre_parte2_b.mp3` (variante para rotar) y `cierre_youtube_ystt.mp3`.
- Guiones de Shorts: el último segundo antes del cierre deja una pregunta abierta que la Parte 2 responde (cliffhanger), y el Short siguiente arranca con «Parte 2:» en el título superior.

## Guiones: retención ante todo (regla fija desde 15 nov 2026)
Público: 18–45 años. La retención es el mantra: cada vídeo publicado tiene que ser mejor que el anterior.
1. **Tres cosas claras desde el inicio:** qué va a ver, por qué le importa y por qué quedarse.
2. **Gancho → desarrollo → cierre, varias veces** dentro del vídeo largo (cada bloque de 2–3 min es un mini-vídeo con su propio gancho y su remate).
3. **Bucles abiertos:** plantar preguntas que solo se resuelven al final («al final te cuento cómo…»). Mínimo 2 por vídeo largo; cerrarlas todas antes del pedido final.
4. **Cero relleno:** ni al inicio ni en medio. Prueba obligatoria antes de dar un guion por bueno: leerlo como alguien que se aburre muy rápido; cada frase que aburra se corta o se reescribe.
5. **En pantalla pasa algo nuevo cada pocos segundos** (2–4 s): cambio de plano, movimiento de cámara, dato que aparece, foto real, mapa, gesto.
6. **Procesos complejos se explican con animación** (3D o diagrama animado) cuando ayuda a entender, para que se note el nivel profesional.
7. **Título ganador**, inspirado en los títulos que funcionan a otros creadores grandes del nicho; lo que promete el título se reafirma en los primeros segundos del vídeo.
8. **El inicio impacta:** primer segundo con acción, imagen fuerte o dato absurdo; nunca una presentación.

## Shorts 3D (desde 15 nov 2026)
Proyecto de referencia: `projects/ep03-3d` (mundo 3D low-poly de `engine/three-kit.js` + personajes 2D anclados a un punto 3D).
- `config.json` con `"aspect": "9:16"`, 30 fps. Render ~11 min por Short de 30 s.
- Montaje: `tools/make_short.py --vertical` (no recorta 16:9; título arriba, subtítulos a y=1390, cierre igual que siempre).
- Vehículos y uniformes con insignias de su bando (estrella blanca de EE. UU., escarapela británica…).

## Home (Centro de Canales) — producción en directo (desde 15 nov 2026)
Home: https://claude.ai/artifact/GGoMm6EWXYMFBZvhTfRnWx (colecciones: channels, posts, stats, notes, tips, ideas, voices, drafts, goals).
- Un proyecto creado en el Home vive en `drafts/<id>` (guion, review, audio[], posts[] = ids de las piezas ya creadas en el calendario con copys).
- Al producir un proyecto con «montaje pedido», actualiza `drafts/<id>.prod` en cada hito (cada 15–20 min, no más): `{pct, eta:"HH:MM", updated: ISO, frameLabel, frame: url de un fotograma subido como asset, log:[{t:"HH:MM", m:"…"}]}`. Al terminar: pct 100, stage 4, y en cada pieza de `posts[]` poner `dl`, `img`, `file`, `madeAt` y `st` = listo.
- Usa la voz subida en `drafts/<id>.audio[]` (asset; mp3 aunque se sirva como mp4).
- Abrir una sesión nueva por vídeo para gastar menos contexto.

## Código del Home
`home/centro-de-canales.html` es la fuente del Home publicado en https://claude.ai/artifact/GGoMm6EWXYMFBZvhTfRnWx. Para cambiarlo: editar este archivo y publicarlo con la herramienta Artifact pasando ese `url` (leer antes el artefacto). Las imágenes `img/…` ya están publicadas en el artefacto.

## Decisiones del creador (15 nov 2026)
- **Horario de subida fijo: 13:00 y 20:00 (hora de España)**, 2 piezas al día por canal y red; el vídeo largo a las 20:00. El Home (UPLOAD_H) ya planifica así los proyectos nuevos. Recordatorio automático a las 12:55 y 19:55 (tarea programada con aviso al móvil).
- **Logos y banners de canales nuevos:** alternar entre el motor propio (gratis) e Higgsfield. A los clientes del kit se les pide instalar Higgsfield. El asistente «Añadir canal» del Home guarda la preferencia en channels/<id>.brief.art.
- **Montaje:** el creador quiere trabajar solo desde el Home. Cuando un proyecto tenga montaje == "pedido", producirlo siguiendo la sección «Home — producción en directo».

## Estrategia de crecimiento (desde 16 nov 2026)
- **Primero Shorts, luego el largo:** cada tema se prueba como serie de 5 Shorts. Solo el tema cuyo Short pase de **1.000 vistas** en alguna red tiene vídeo largo (los dos canales). El Home propone «Primero Shorts» por defecto.
- **Y Si Te Tocará:** foco en espías y operaciones secretas de la Segunda Guerra Mundial (serie «Operaciones secretas 2ª GM»), lo que mejor funciona.
- **Archivo Oscuro:** probar casos con personas y misterio (no empresas); TikTok es la red que mejor le va.
- **Esculpe (c3): EN PAUSA** hasta que YSTT llegue a ~500 seguidores entre las 3 redes. No producir nada de Esculpe mientras tanto.
- **Métrica principal:** seguidores por cada 1.000 vistas (hoy ≈ 2 en YSTT; objetivo 10). Objetivos en el Home: `goals/plan` (items con `auto`: fol, yt, tt, ig, conv, k1, pend; o manuales con `cur`/`target`).
- Home: sección roja **«Faltan por subir»** (todo lo `listo` sin subir en alguna red) y **«Objetivos»** en Hoy.

## Gancho del dilema (desde 16 nov 2026)
Alternar con «Te dijeron que X…»: **«¿Qué preferirías: X o Y? Bueno… a él le tocó esto.»**
- Dos opciones extremas y concretas, en menos de 3 s. La historia responde cuál le tocó.
- Encaja con YSTT (segunda persona) y sirve de comentario votable («escribe X o Y»).
- Ej.: «¿Qué preferirías: saltar en paracaídas sobre la Francia ocupada… o quedarte en una celda de la Gestapo? Bueno, a este espía le tocaron las dos.»

## Cierres contundentes (desde 16 nov 2026)
Sustituyen a los cierres suaves. Ver `assets/cierres_shorts/CIERRES_CONTUNDENTES.txt` (líneas para ElevenLabs). Shorts 1–4 rotan los de «Parte 2»; el Short 5 usa el de YouTube.

## Pausa de producción (16–19 nov 2026)
- Sin crear contenido hasta el jueves 19 (memoria). Para no dejar Instagram vacío, los 5 Shorts de EP02 «Bastardos sin gloria» (antes sin IG) van a Instagram: mié 18 13:00 y 20:00, jue 19 13:00 y 20:00, vie 20 13:00.

## Copys: la mejor versión, lista para pegar (regla fija desde 28 dic 2026)
Cada copy que se escriba para el Home (título de YouTube, descripción, texto de TikTok, texto de Instagram, comentario fijado), lo escriba Claude en una sesión o el botón del Home: escribir 5 versiones, puntuarlas (gancho en las primeras palabras, curiosidad, claridad, encaje con la red, reglas de la casa) y guardar solo la mejor, pulida, para que el creador la suba tal cual sin revisarla.
- YouTube Shorts: título de 40–60 caracteres, la promesa al principio, palabra clave buscable, máximo 1 emoji.
- TikTok: primera línea = gancho; corto y conversacional; invita a comentar; «la parte siguiente está en mi perfil».
- Instagram: la primera frase (~125 caracteres, antes de «más») funciona sola; luego 1–2 frases de contexto; hashtags según las reglas de la casa.
- Comentario fijado: votación con 2 emojis que se responde en un toque + adelanto del vídeo completo.

## Horario de subida (actualizado 28 dic 2026, sustituye al de 13:00/20:00)
Según las estadísticas: en YouTube el 48 % del público es de España; en Instagram la mayoría es de Latinoamérica (Argentina 24 %, México 16 %, Colombia 11 %), activa de 15:00 a 24:00 hora de España. 3 reels al día:
- **13:00** (comida en España) · **18:00** (tarde en España, mediodía en Latinoamérica) · **21:30** (pico de Instagram).
- **Vídeo largo: 19:30, viernes o domingo.**
Toda pieza que se añada al Home lleva ya su `plan` con estas horas exactas (el Home las usa al aceptar un proyecto: UPLOAD_SLOTS / LONG_SLOT).

## Aprendizajes de las estadísticas (28 dic 2026) — OBLIGATORIO para Shorts, largos y copys de YSTT
**Qué funciona:** el espacio en formato «¿Y si te tocara caer en…?» (Sol 25 K en 48 h, Mercurio 8,4 K en IG). La historia ahora casi no tira (Bolívar: 41 vistas).
**Público:** 25–54 años, ~90 % hombres. YouTube: 48 % España. Instagram: Argentina, México, Colombia (activos 15:00–24:00 hora España). Tono: curiosidad científica seria, no infantil.
**Problemas a corregir:**
- 99,7 % son espectadores nuevos y casi nadie se suscribe → todo va en serie («Sistema Solar · N/10») con cierre que pide seguir.
- El link de la bio no funciona (130 visitas al perfil → 2 toques) → en Instagram NO poner «historia completa / link en bio»; poner «Sígueme: el próximo viaje es…».
- Las horas de Shorts no cuentan para monetizar → hacen falta largos de 10–12 min; cada Short enlaza al largo con «Vídeo relacionado» en YouTube.
- No subir reels-aviso («¡Atentos hoy!», «Mañana saldrá…»): solo historias. No subir el mismo vídeo dos veces.
- Casi nada viene de búsqueda → títulos con la frase que se busca: «Qué pasaría si caes en Marte», promesa primero, ≤60 caracteres.
- El público comparte por WhatsApp → cierre «Mándaselo a quien…».

**3 pilares, cada uno con un objetivo (campo `pillar` y `goal` en el Home):**
| Pilar | Objetivo | Cierre | Encuesta IG |
|---|---|---|---|
| 🛬 Aterrizaje («Si caes en…») | 💬 interacción | pregunta de sí/no + «¿qué planeta sigue? el que más se repita, va» | SÍ («¿Sobrevivirías?») |
| 🕳️ Meterse dentro («Viaje al centro de…», el mar) | ➕ seguidores | «Sígueme: el próximo viaje es…» | opcional («¿Qué viaje hacemos después?») |
| 🔁 Loop (visual hipnótico + dato) | 📤 compartir | «Mándaselo a quien…» | NO (que lo vean 2 veces) |
Cada día: un aterrizaje, un viaje al interior y un loop, a las 13:00 / 18:00 / 21:30. Largo: viernes o domingo a las 19:30.

**Vídeo largo prioritario:** «¿Y si te tocara caer en cada planeta del Sistema Solar?» (10–12 min), montado con los Shorts de planetas + nuevos. Está pensado para TV (20 % del público ve en TV).

## Estilo de los loops (referencia del 29 dic 2026: reel «Galactic Odyssey», 20 K likes, 2,2 K compartidos, 2,4 K guardados en 11 s)
Todos los loops 🔁 de YSTT siguen este estilo salvo que se pida otra cosa:
- 9:16, **10–12 s**, **un solo movimiento de cámara lento** (travelling en diagonal o rodeando), sin cortes.
- **Fotorrealista y bello**: colores cálidos contra fríos, bloom suave, profundidad de campo, polvo de estrellas. Que den ganas de ponerlo de fondo de pantalla.
- **Sin voz.** Solo **una línea de texto pequeña** los 2 primeros segundos (la pregunta o el dato). Nada más en pantalla.
- **Último fotograma = primero**, para que el bucle no se note y lo vean varias veces.
- **Sin música horneada**: la música se pone dentro de Instagram/TikTok desde su biblioteca (evita problemas de derechos; la referencia usa Hans Zimmer).
- Copy: dato curioso corto + cierre «Mándaselo a quien…». Sin encuesta.
Primer loop con este estilo: «Así hunde el espacio cada planeta» (gravedad), miércoles 30 a las 13:00.

## Reel de prueba de Instagram (29 dic 2026)
El Home dice en cada ficha si activar «Reel de prueba» (se calcula solo; se puede forzar con copy.trial = {yes, why}):
- SÍ: loops y especiales (formatos nuevos o arriesgados). Activar «compartir automáticamente con todos si funciona bien». Sin «Tu historia».
- NO: piezas con encuesta, partes de una serie, pilar «dentro» (busca seguidores) y aterrizajes (formato probado).

## Historias de Instagram (29 dic 2026)
Estrategia aparte de los reels: las historias son para quien ya nos sigue (preguntar, que participen). El Home genera el plan de cada día (pestaña Subir y vista previa del día):
- 11:30 Quiz sobre el vídeo de las 13:00 (preguntas en STORY_Q del Home, o p.story.quiz = [pregunta, [opciones], índice_correcta]).
- 17:30 Adelanto del vídeo de las 18:00 con sticker «Cuenta atrás».
- 22:30 Rotación semanal: lun preguntas · mar encuesta «Tú eliges» · mié deslizador · jue preguntas · vie resultado · sáb respuestas · dom lo mejor de la semana.
- Nunca compartir los reels con el interruptor «Tu historia»; solo a mano el que mejor vaya, con encuesta encima.
Cada pieza nueva debe llevar su quiz (p.story.quiz).
- Tono de las historias: serio y cinematográfico, nada infantil. Fotos reales de la NASA, tipografía limpia (Inter Display + JetBrains Mono), sin emojis decorativos en encuestas ni textos. Fondos en home/stories/.
- Quiz de historias: cada pregunta lleva su propio fondo (home/stories/quiz_<id>.png) con la pregunta ya escrita y la foto NASA del tema (si habla de la Tierra, sale la Tierra). En Instagram solo se añade el sticker «Quiz» con las opciones. Generador: tools/stories/qbg.js + quizzes.json (necesita las fotos NASA en ./nasa/).
- ESQUEMA FINAL DE HISTORIAS (29 dic 2026, decidido por el usuario): 2 al día y nada más.
  1) 12:30 Quiz: fondo con la pregunta escrita + sticker «Quiz» solo con opciones (STORY_Q / p.story.quiz).
  2) 21:00 Caja de preguntas: fondo «Pregúntame» + sticker «Preguntas» con una pregunta de opinión sobre el tema del día (STORY_ASK / p.story.ask).
  Cada pieza nueva debe traer p.story.quiz y p.story.ask. (Sustituye a la rotación anterior de 3 historias.)

## Historias de la cuenta Kometa (venta) — 29 dic 2026
Distintas a las de YSTT. 3 seguidas cada día, 1 h después del reel de Kometa, en este orden:
1) Caso de éxito: captura REAL de estadísticas de YSTT + texto con el dato + encuesta «¿Crees que se puede hacer sin saber editar?». Solo datos reales (KOM_CASES en el Home); nunca testimonios inventados.
2) Experiencia creando vídeos: grabación de pantalla escribiendo la frase a la IA con Kometa + sticker «Preguntas».
3) Venta: el reel del día compartido a mano + «¿Quieres crear vídeos así?» + sticker «Enlace» a kometasym.com («Crea el tuyo»). El enlace lo pone el usuario.
Enlace de Kometa: https://kometasym.com (sustituye a itsjuanmartin.github.io/Kometa-estudio).
- ACTUALIZADO (29 dic 2026): las historias de Kometa son 2 al día y en VÍDEO ya hecho (home/stories/kometa_exp1-4.mp4 y kometa_venta1-2.mp4, rotan solos por día). El usuario solo añade el sticker de enlace a kometasym.com en la de venta. Generador: tools/stories/story.html + render.js + variants.json (solo datos reales en los números).
- Cada historia del Home tiene botón «Marcar como subida» (se guarda en live/stories.done).
- Logo de Kometa: el dorado de la web (gradiente #ff9d2e → #ffc24a → #fff0c2). Foto de perfil: brand/kometa_perfil_borde.png.
- Feed de Kometa (propuesta del usuario): 1 reel + 1 carrusel al día, alternando en la cuadrícula carrusel · reel · carrusel. Carruseles: IA para crear contenido y para negocios, temas variados.
