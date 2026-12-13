# PATRÓN DE VÍDEO — Archivo Oscuro (definido con el ejemplo 3 de LA CIRCULAR)

Referencia visual: `projects/ao-circular-ej3` (arranque de la Parte 1) y `projects/ao-circular-ej2` (estación a oscuras).
Escenario y utilidades compartidas: `series/la-circular/metro.js`. Efectos de tendencia: `audio/trend.py`. Música: `series/musica_terror.md`.
Todo se hace con el motor propio: **0 créditos**. Cualquier herramienta de pago se pregunta antes.

## 1. Imagen
- 3D low-poly pulido, noche, paleta fría (azul) con luces cálidas o rojas de emergencia. Grano de cine + viñeta (`L.look`).
- **Cambio de plano cada 2–4 s.** Cámara siempre viva: `L.sway` (tren) o `L.handheld` (en mano). Nada de planos fijos.
- Primera persona para «tú» (manos con la **chaqueta mostaza**, nunca la cara). El doble lleva la misma chaqueta.
- El Revisor: cara de billete «Nº 0134» que brilla un poco; se agacha al cruzar puertas.

## 2. Subtítulos
- Frases cortas (2–4 palabras), centradas en el tercio superior (y≈470). Palabra activa en blanco con un pequeño «pop», el resto gris.
- Si tapan una cara, bajarlos al tercio inferior (y≈1500–1560).
- Citas de personajes entre «comillas».

## 3. Ganchos de retención (TODOS en cada parte)
| Momento | Gancho | Función en `metro.js` |
|---|---|---|
| 0–1,5 s | Despertar en primera persona (párpados) + golpe grave | `eyelids`, `trend.boom` |
| 0–3 s | Primera frase = situación entera (gancho imposible en 2ª persona) | `caption` |
| ≈ s. 4 | **Detalle escondido** (el Revisor asoma en el cristal 0,5 s). Se revela al final | — |
| Siempre | Chip «● PARTE N» arriba a la izquierda | `partChip` |
| Desde la regla | **Regla fija en pantalla** (pegatina roja) hasta el final | `ruleSticker` |
| ≈ s. 9 | **iPhone con WhatsApp** (pantalla bloqueada, notificaciones, batería baja) | `iphone`, `drawLock`, `drawWA`, `drawCall`, `notifBanner` |
| Mitad | **Contador que sube** (estaciones, asientos, vueltas) con golpe 808 | `counter`, `trend.sub808` |
| Mitad | Pista visual señalada con círculo rojo (las 11 marcas del carrito) | `redCircle`, `toScreen` |
| Clímax | Silencio de 0,5 s → golpe + apagón total | música con hueco, `trend.reverse_swell`, `trend.boom` |
| Final | Dilema A/B en tarjetas tipo videojuego con barra de tiempo | `abCards` |
| Últimos 4 s | **«¿LO HAS VISTO? ◀◀ SEGUNDO 4»** + círculo en el detalle + «SÍGUEME PARA LA PARTE 2» | `redCircle` |
- Cada parte esconde un detalle nuevo (en el cristal, en un anuncio, en el plano de la línea, en la pantalla del móvil…) y lo revela al final, o lo deja para que lo encuentren en los comentarios.
- El móvil sale **al menos una vez por parte** con WhatsApp (madre, el doble escribiendo desde tu número, llamada entrante…).

## 4. Sonido
- **Música de suspense** a −10 dB, distinta en cada parte (rotación en `series/musica_terror.md`), con **huecos de silencio** justo antes de los sustos.
- **Efectos de tendencia** (`audio/trend.py`): `boom` al empezar y en cada revelación · `braam` al fijar la regla · `sub808` en cada número del contador · `heartbeat` acelerando cuando se acerca el Revisor · `tape_stop` en los apagones · `reverse_swell` antes de los golpes · `glitch_stutter` en megafonía y en el rebobinado · `wa_pop` + `vibrate` en el móvil.
- Ambiente continuo: rumor del tren, traqueteo de las ruedas, zumbido de fluorescentes (`audio/sfx.py`).
- **Audio en tendencia de la app:** los sonidos virales de TikTok/Instagram tienen derechos y solo se pueden usar desde la propia app. Al publicar, añadir el sonido en tendencia desde la app a volumen muy bajo (≈5 %) debajo del vídeo.

## 5. Estructura de cada parte (110–118 s)
1. 0–3 s: despertar/resumen de la opción ganadora + golpe.
2. 3–12 s: la regla (o un recordatorio de la regla) + detalle escondido.
3. 12–35 s: aislamiento, personajes, móvil.
4. 35–65 s: contador que aprieta + alguien rompe la regla.
5. 65–100 s: el giro (móvil/doble).
6. 100–112 s: tarjetas A/B.
7. 112–118 s: «¿Lo has visto?» + «Te leo en los comentarios. Sígueme para la parte N+1».

## 6. Publicación
- Comentarios fijados «OPCIÓN A» y «OPCIÓN B» nada más subir.
- Descripción: gancho + «¿Qué harías tú, la A o la B?» + crédito de la música (`assets/music/CREDITOS_MUSICA.txt`).

## 7. Marca de agua (petición del usuario)
- En todos los vídeos, pequeña y discreta: nombre del canal (por defecto «ARCHIVO OSCURO», o el @ que confirme el usuario) en blanco al 35 % de opacidad, unos 26 px, en la esquina inferior derecha, por encima de la zona de botones de Reels/TikTok (y ≈ 1640). En YouTube horizontal, esquina inferior derecha.
- Es la marca del canal de historias, no de Kometa (Kometa solo en la bio o en un reel aparte).
