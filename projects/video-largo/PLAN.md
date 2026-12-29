# Vídeos largos 16:9 (YouTube)

- **V1** «¿Qué pasaría si caes en CADA planeta del sistema solar?» (8:35)
- **V2** «Si tuviéramos que dejar la Tierra… ¿a qué planeta iríamos?» (5:33)

## Cadena
1. `voz/pista.py`: voz del narrador (MP3 del usuario, ElevenLabs) re-cronometrada frase a frase (tempo 0.88 + pausas + huecos SIN VOZ) → `voz/vN_pista.wav` + `voz/vN_tl.json` (frases, marcas de capítulo, huecos, ARIA).
2. `largo/planos.py`: lista de planos `(nombre, fuente, opciones, [(t_vídeo, T_motor)…])`. Si T avanza más lento que t, el plano va a **cámara lenta**.
3. `largo/render.py vN PLANO` → `largo/build/vN/PLANO/NNNNN.jpg` (los motores van a 1280×720 y se escalan; Mercurio a 1080). `cola.sh` los hace en serie, sin cortarse (setsid).
4. `largo/montaje.py vN video ini fin out.mp4`: une placas + rótulos (gancho, capítulos, tarjetas DATO MEDIDO/MODELO/HIPÓTESIS, marcador, mochila, resaltes con zoom, drama, sellos, CTA de suscripción, subtítulos karaoke, pies).
5. `largo/montaje.py vN audio` → `sonido_largo.py`: voz tratada + sonido de los motores re-cronometrado por plano (granos solapados) + ambientes nuevos + efectos de rótulos + música de Kevin MacLeod que se aparta bajo la voz.

Fuentes de imagen: motores `espacio-*` (todos aceptan `ASPECTO=1.7778`), `largo/mundos.py` (globos, nubes), `largo/ciudad.py` (ciudad flotante de Venus), `espacio-venus/marte.py` (Marte).

## Reglas fijas (del usuario)
- Datos importantes (cráteres, impactos, el hexágono…): **resalte** (anillo + etiqueta + zoom) y **cámara lenta** de verdad.
- CTA de suscripción / seguir: animado y vistoso (botón que rebota, cursor, «SUSCRITO», campana, chispas), a mitad y al final.
- Cuando se diga que Venus es un infierno: **dramatismo** (grado rojo, temblor, golpe grave, sello «EL INFIERNO», fuego).
- No volver a editar vídeos ya subidos: las mejoras van a los siguientes.
- Pie (desde el 29 dic 2026, todos los vídeos nuevos): solo «Video creado con KometaSym.com», pequeño y sutil (baja opacidad). Nada de «tamaños no a escala», «órbitas aceleradas», «fuegos no a escala» ni «Recreación 3D…». Créditos (solo en la descripción): Solar System Scope (CC BY 4.0), NASA/JPL, NASA/JHUAPL/SwRI, NASA/JPL/SSI, Kevin MacLeod (incompetech.com) CC BY 4.0.

## Control de calidad antes de entregar (siempre, cada vídeo)
- Cada resalte cae sobre el objeto real del plano (posición, tamaño y momento exactos), con su slow.
- Ningún plano negro, quemado, con banda rara o con salto de luz entre planos; transiciones limpias.
- Rótulos y subtítulos legibles en móvil, sin tapar lo importante ni solaparse entre sí.
- Datos y etiquetas (DATO MEDIDO / MODELO / HIPÓTESIS) coinciden con lo que dice la voz.
- Audio: voz clara por encima de todo, música que baja con la voz, efectos sincronizados con la imagen, sin picos ni cortes; −14 LUFS.
- CTA y animación de suscripción vistosos; momentos clave con dramatismo (imagen + sonido).
- Revisar el vídeo final completo a trozos (hoja de contacto cada pocos segundos) antes de subirlo.

## Calendario próximo (Shorts)
- Mié 30 dic: Marte.
- Jue 31 dic: edición Año Nuevo, MÁXIMA CALIDAD. Tres piezas:
  1. LOOP ~50 s (sin música, ritmo que calce, no acelerado): Tierra 3D desde fuera girando; la noche avanza y en cada país
     que llega a medianoche el cielo se llena de fuegos artificiales. Banderas en los referentes: Kiribati/Nueva Zelanda
     (primeros), Australia, Japón, ... España, Reino Unido, Brasil, EE. UU. ... hasta el último (Samoa Americana / islas Baker-Howland).
  2. Cuenta atrás: la medianoche pasando por el planeta en 24 husos.
  3. ¿Cuánto dura un año en cada planeta? (Mercurio 88 días ... Neptuno 165 años).
  (Descartada: «brindas viajando a 107.000 km/h».)
- Vie 1 ene: Saturno, el favorito de la audiencia: retocarlo a fondo, máxima calidad (lo guardamos para cuando haya más audiencia).
- Regla: si un vídeo muestra comentarios, nombre y foto de perfil SIEMPRE borrosos.

## Entrega (regla nueva)
- NO subir a Home hasta que el usuario vea los vídeos y dé el visto bueno: primero le envío los MP4 para revisar.
- Tras las correcciones: borrar lo que sobre (frames, pruebas, builds) para no cargar el disco.

## Peso de los archivos (regla)
- Calidad visual máxima, pero archivos ligeros para descargar en el móvil.
- Final: H.264 High, preset slow, CRF ~19-20 con tope (maxrate 8M largos 1080p / 6M Shorts), AAC 192k, +faststart.
- Comprobar con capturas que no hay bloques/banding en cielos, nubes y estrellas antes de entregar; si los hay, subir calidad solo en ese caso.
- Siempre decir el peso de cada archivo al entregar.

## Cristales, diamantes y minerales (regla)
- Siempre que salgan: gemas en 3D con facetas, fuego (destellos de colores), destellos en estrella, bokeh, cámara lenta. Que hagan soñar.
- Motor reutilizable: `largo/diamantes.py` (capa(h, w, T, entorno)).

## Idea de loop (inspiración viral, dic 2026)
- LO HACE LA OTRA SESIÓN (después de que terminen los largos; avisar al usuario cuando acaben). Reel viral: el Sol enorme muy de cerca ocupando un lado, borde en llamas, una erupción que sale despacio y los planetas en
  fila sobre un disco de polvo con sombras. ~10 s, cámara lenta, sin texto. Hacer nuestra versión (datos reales, loop perfecto).
- Ya aplicado: arranque del «Viaje al centro del Sol» con Sol gigante a un lado, espículas y erupción.

## Al terminar todo: traspaso
- Mandar a la sesión «Copy de mercurio para Instagram» (session_01H5FxRWbgnX8WZ9UcXdkwAa) un resumen con lo producido
  (V1, V2, Viaje al centro del Sol, Año Nuevo): rutas, rama, copys, créditos y estado (pendiente de revisión del usuario, NO en Home aún),
  para que lo tenga todo ordenado allí. Incluir la inspiración del reel viral del Sol (Sol gigante a un lado, borde en llamas, erupción lenta).

## Sonido que cuenta la historia (preferencia del creador, 29 dic 2026 — para Marte, Saturno y siguientes)
- Golpe «bouuum» al inicio que haga sentir algo gigante: `metalbajo(41.2, 3.6)` de `espacio-mercurio/sonido.py` en t=0 (ganancia .10, reverb .4); repetirlo en los cambios de escena y el más fuerte en el clímax (~.24).
- Barrido + pitidos cuando aparece un dato; latido en la tensión; silencio antes del momento grande.
- Respiración: SOLO un instante antes del momento grande, nunca de fondo continuo (el creador la rechazó en los largos).
- No rehacer vídeos ya terminados.
- (29 dic) Largos V1/V2: SÍ van a Home cuando terminen. Serie con voz (Luna, Júpiter): NO a Home; se entregan en chat para revisión.
