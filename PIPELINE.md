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
- Comentario fijado (desde 16 nov 2026, sustituye a la regla anterior): una frase corta y natural, como si la escribiera el creador desde el móvil. Una sola pregunta concreta sobre la historia + «Te leo 👇». Ej.: «¿Tú te lo habrías creído? Te leo ⬇️», «Esta parte me rompió 💔 ¿Tú crees que los encontró?». Sin opciones en mayúsculas, sin listas, sin adelantos raros.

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

## Shorts: pantalla tranquila (desde 16 nov 2026, petición del creador)
El espectador tiene que poder quedarse mirando el vídeo de fondo; menos letras grandes.
- **Nombre del canal:** pequeño y semitransparente, nunca encima de los subtítulos (ver corrección abajo).
- **Subtítulos:** 64 px (antes 96), contorno fino, máx. 3 palabras a la vez, en la misma altura de siempre (y=1390 vertical / 1200 recortado).
- **Rótulos grandes dentro de la escena** (`big()`, `bigT()`: «SEMANAS ANTES…»…): solo en cambios de bloque, máx. 1 cada ~15 s, tamaño ≤ 80 px, ≤ 1,5 s en pantalla, y nunca repitiendo lo que ya dicen los subtítulos a la vez.
- Rótulos grandes en Shorts cortados del largo: renderizar con `node render.mjs … --calm` (en EP03 `bigT()` sale al 60 % y desaparece a los 1,5 s; el vídeo largo no cambia). Añadir el mismo `CALM` a las escenas de los próximos episodios.
- **Volumen del cierre:** `make_short.py` y `reend_short.py` igualan el audio del cierre al volumen del cuerpo del Short (antes «Sígueme para no perderte la parte 2» sonaba ~11 dB más bajo: `cierre_siguiente_parte.mp3` está grabado a −25 LUFS y el cuerpo va a −14).
- **Nombre del canal (corrección del creador, 16 nov):** en el formato recortado va pequeño DEBAJO del cuadro del vídeo (y≈1324), como al principio; solo en vertical a pantalla completa va bajo el título.
- **Calidad de la voz:** comprimir el audio UNA sola vez. `make_short.py` y `reend_short.py` usan PCM (.mov) en los pasos intermedios y AAC 192k solo al final. Al rehacer Shorts desde otros ya hechos, sacar la voz del archivo bueno una vez (ver el paso final de la reconstrucción de EP03: cuerpo del Short viejo + cierre igualado → un solo AAC). Varias pasadas de AAC dejaron la voz con ruido.
- Ya subidos (EP03 Short 1, etc.) se quedan como están; la regla vale para los siguientes.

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

## Etiquetas de YouTube (desde 15 nov 2026)
- Toda pieza que sale en YouTube (vídeo largo y Shorts) lleva `copy.tags`: etiquetas separadas por comas, listas para copiar y pegar. Largo: 12–18 (≤ 450 caracteres). Short: 8–12, con tema, personajes, nombre del canal y «shorts».
- En el Home salen en la ficha de la pieza, bajo la descripción, con botón Copiar. Si una pieza no tiene, el Home sugiere unas a partir de los hashtags del título y las del vídeo largo del episodio.

## Copy de Instagram (desde 15 nov 2026)
- Distinto al de YouTube y TikTok. Empieza siempre por una de estas tres aperturas, rotando entre Shorts (nunca dos seguidas iguales): «HISTORIA COMPLETA EN EL LINK |», «LINK EN BIO |», «HISTORIA COMPLETA EN MI PERFIL |».
- Después: 2–3 frases que enganchen + «🔖 Síguenos y guarda este vídeo para que te salgan más historias como esta.» + 5 hashtags.
- **Hashtags (Instagram y TikTok), 5 siempre:** 2 del tema concreto (personaje, caso o hecho más buscado) + **#historiareal** siempre + 1 amplio de descubrimiento que encaje (#curiosidades, #sabiasque, #casosreales, #misterio, #segundaguerramundial) + el del canal (#ysitetocara / #archivooscuro). Nada de #fyp ni hashtags genéricos vacíos.
- En la ficha del Home los copys van separados por red (YouTube / TikTok / Instagram). Si abres la pieza desde una tarea o el calendario, solo salen los de las redes que tocan en ese momento (con un botón para ver todas).
- En el Home sale como «📸 Copy de Instagram» con botón Copiar; al pasar un proyecto al calendario, el Home pone la apertura que toca.

## Consumo (desde 16 nov 2026)
- Home → Datos → «Consumo»: tarjetas de ElevenLabs (créditos, ≈ vídeos largos y series de Shorts que dan, ritmo de gasto) y Claude (sesión y semana en %, cuándo se reinicia, aviso).
- Se actualiza subiendo una captura (perfil de ElevenLabs / Claude → Ajustes → Uso). Se guarda en la colección `usage` (`svc` = eleven | claude, `at`). Si el creador manda la captura por el chat, apuntarla ahí con ArtifactData.

## «Trabajando ahora» en Hoy (desde 16 nov 2026)
- Cuando Claude trabaje en algo largo (renders, re-montajes), actualizar `live/now` SOLO en cada hito (no más de cada 15–20 min): `{title, sub, pct, eta:"HH:MM", updated: ISO, frame: url de un asset (jpg ~540 px), frameLabel, log:[{t:"HH:MM", m}]}`. Al terminar: pct 100 → sale «✅ Tarea terminada» y desaparece 1 min después de que el creador la vea (o al tocar «OK, visto»).

## Código del Home
`home/centro-de-canales.html` es la fuente del Home publicado en https://claude.ai/artifact/GGoMm6EWXYMFBZvhTfRnWx. Para cambiarlo: editar este archivo y publicarlo con la herramienta Artifact pasando ese `url` (leer antes el artefacto). Las imágenes `img/…` ya están publicadas en el artefacto.

## Decisiones del creador (15 nov 2026)
- **Horario de subida fijo: 13:00 y 20:00 (hora de España)**, 2 piezas al día por canal y red; el vídeo largo a las 20:00. El Home (UPLOAD_H) ya planifica así los proyectos nuevos. Recordatorio automático a las 12:55 y 19:55 (tarea programada con aviso al móvil).
- **Logos y banners de canales nuevos:** alternar entre el motor propio (gratis) e Higgsfield. A los clientes del kit se les pide instalar Higgsfield. El asistente «Añadir canal» del Home guarda la preferencia en channels/<id>.brief.art.
- **Montaje:** el creador quiere trabajar solo desde el Home. Cuando un proyecto tenga montaje == "pedido", producirlo siguiendo la sección «Home — producción en directo».

## Copys: la mejor versión, lista para pegar (regla fija desde 28 dic 2026)
Cada copy que se escriba para el Home (título de YouTube, descripción, texto de TikTok, texto de Instagram, comentario fijado), lo escriba Claude en una sesión o el botón del Home: escribir 5 versiones, puntuarlas (gancho en las primeras palabras, curiosidad, claridad, encaje con la red, reglas de la casa) y guardar solo la mejor, pulida, para que el creador la suba tal cual sin revisarla.
- YouTube Shorts: título de 40–60 caracteres, la promesa al principio, palabra clave buscable, máximo 1 emoji.
- TikTok: primera línea = gancho; corto y conversacional; invita a comentar; «la parte siguiente está en mi perfil».
- Instagram: la primera frase (~125 caracteres, antes de «más») funciona sola; luego 1–2 frases de contexto; hashtags según las reglas de la casa.
- Comentario fijado: ver «Comentario fijado: interacción real» abajo.

## Comentario fijado: interacción real (regla fija desde 28 dic 2026, petición del creador)
Todos los comentarios fijados tienen que hacer que la gente responda de verdad y estar atados a ESE vídeo:
- Nombrar un momento, dato o decisión concreta que sale en el vídeo y preguntar algo personal sobre eso: ¿en cuál te rindes tú?, ¿qué habrías hecho en su lugar?, ¿a quién crees tú?, ¿qué le dirías?
- Que se conteste en una línea pero deje opinar o elegir. Nada de preguntas de sí/no.
- El creador da su propia respuesta corta al final para romper el hielo.
- Prohibido lo genérico que valdría para cualquier vídeo: «¿te gustó?», «¿qué opinas?», «suscríbete».
- Ejemplo (Júpiter): «Las nubes que huelen a huevo podrido, los rayos o la presión que te aplasta… ¿en cuál te rindes tú? Yo no paso de los rayos ⚡😅»

## Tono de los copys: contárselo a un amigo (regla fija desde 28 dic 2026, petición del creador)
El creador dijo que los copys «hablan muy bot». Todos los textos se escriben como alguien que sabe mucho del tema y se lo cuenta a un amigo:
- Tutear, frases naturales: «Oye, ¿sabías que…?», «Lo que más me vuela la cabeza es…», «Y no es teoría:…».
- 1 dato concreto y real que demuestre que sabes (fecha, cifra, nombre). Nada inventado.
- Prohibidas las frases de anuncio o robot: «Descubre», «Te contamos», «Increíble historia», «No te lo pierdas», «Sumérgete».
- Terminar preguntando a los comentarios si lo sabían o qué habrían hecho: «¿Tú lo sabías? Te leo 👇».
- Ejemplo (Júpiter, IG): «Oye, ¿sabías que en Júpiter no hay suelo? 🪐 Si cayeras, no te estrellas contra nada… Y no es teoría: en 1995 la NASA mandó la sonda Galileo para allá. Aguantó menos de una hora. ¿Tú lo sabías o te acabo de volar la cabeza? Te leo 👇»

## Línea espacial (desde 28 dic 2026, petición del creador)
- 3 pilares diarios, FULL ASMR, sin voz: **13:00 loop** · **17:30 descenso** (centro de la Tierra, fondo del mar, pozo de Kola…) · **21:30 «caer en un planeta»**.
- Referencia de calidad: el vídeo de **Mercurio** (el que más seguidores trajo, sobre todo en IG).
- **Resolver las dudas de la gente** en los rótulos: «¿podrías quitarte el casco?», «¿cuánto aguantarías?», «¿te quemas o te aplasta?».
- Gancho en forma de pregunta en los primeros 4 s · marcador fijo arriba a la izquierda (altitud/profundidad, temperatura, presión) con sombra suave detrás · un dato cada 3–4 s · comparaciones (Titanic, Everest, Marianas…) · giro final · CTA «SÍGUENOS para más vídeos así» + pregunta a comentarios. Menos de 75 s.
- Rótulos dentro de la zona segura de Reels: a la izquierda (x 72–868), por encima de y≈1550, nada en los 140 px de la derecha en la mitad de abajo.
- **Loops: siempre SIN MÚSICA** (la pone el creador) y con empalme perfecto (vueltas enteras).
- Texturas de planetas: Solar System Scope (CC BY 4.0) → crédito obligatorio en la descripción.
- Exportar para Home ≤ 32 MB: 2 pasadas a ~3.300 kbps con `hqdn3d` suave (el grano por fotograma dispara el peso).
- Inspiración para próximos loops (cuenta planet.flyover, grabación del 28 dic): rejilla del espacio-tiempo que se hunde con cada astro (Tierra → Sol → gigante roja → agujero negro), contador abajo («velocidad de escape 11 km/s», «km recorridos desde que empezaste a ver»), choque Vía Láctea–Andrómeda con «años desde hoy», estrella destrozada por un agujero negro, Laniakea / Gran Atractor, campos magnéticos. Pregunta-gancho arriba, cifra viva abajo, fondo negro limpio.

### Lo que dicen las estadísticas (28 dic 2026)
- Instagram premia las caídas POV inmersivas (respiración en el casco, marcador, resolver dudas): Mercurio 4.122 vistas y 54 seguidores; Júpiter 2.739 y 33. El loop del Sol, solo 3 seguidores.
- YouTube premia los loops bonitos porque se vuelven a ver: Sol 112 % de vista media; Júpiter 81 %; Mercurio 57 %.
- Regla: caídas POV para IG/TikTok, loops 3D bonitos (no simples) para Shorts. Siempre con gancho de respiración en los primeros 2 s.

## Referencia para la próxima tanda: «Entrando a Neptuno» (vídeo viral que pasó el usuario, 74 s)
- **Gancho (0–3 s):** empieza POR EL FINAL, con lo más espectacular: diamantes naranjas cayendo en primer plano, con destellos, y el texto
  grande «DENTRO DE NEPTUNO PODRÍAN LLOVER DIAMANTES». Luego un destello blanco y empieza la caída desde 24.000 km.
  → Abrir con la escena más bonita y el dato más loco, y después contar cómo se llega.
- **HUD fijo arriba a la izquierda:** altitud (pasa a PROFUNDIDAD), temperatura, presión y gravedad, más una etiqueta de rigor
  (DATOS MEDIDOS → MODELO → HIPÓTESIS). Arriba a la derecha, un planeta en corte; arriba del todo, «RECREACIÓN 3D · SONIDO RECREADO».
- **Rótulos:** blancos y pequeños abajo (título de 2 líneas + subtítulo con la fuente: «Voyager 2 · 25 de agosto de 1989», «European XFEL, 2024»).
- **Secuencia:** planeta azul → entrada a 84.600 km/h con plasma rosa → cirros de metano → nubes con vientos de 2.100 km/h → tormenta
  con rayos y lluvia → «NO HAY SUELO» → calor naranja → lluvia de diamantes → hielo superiónico negro y ardiente → núcleo → centro, donde no pesas nada.
- Un dato nuevo cada 3–4 s, cada uno con su propio mundo visual.

## Cierres (CTA): varían según el formato (pedido del usuario)
- **Loops:** «SÍGUENOS / para más vídeos así».
- **Entrar en un planeta / caer al centro (POV de cámara):** «SÍGUENOS / y guarda este vídeo / si te gustó» + campanita (`casco.campana`).
- **Caer en un planeta como persona (astronauta):** «SÍGUENOS / y escribe en comentarios / cuál será el siguiente planeta» + campanita.
- Dato que rompe la norma (Venus gira al revés…): resaltarlo con un brillo que titila.
