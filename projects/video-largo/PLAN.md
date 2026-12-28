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
- Pie: «Recreación 3D con Kometa Sym». Créditos: Solar System Scope (CC BY 4.0), NASA/JPL, NASA/JHUAPL/SwRI, NASA/JPL/SSI, Kevin MacLeod (incompetech.com) CC BY 4.0.

## Control de calidad antes de entregar (siempre, cada vídeo)
- Cada resalte cae sobre el objeto real del plano (posición, tamaño y momento exactos), con su slow.
- Ningún plano negro, quemado, con banda rara o con salto de luz entre planos; transiciones limpias.
- Rótulos y subtítulos legibles en móvil, sin tapar lo importante ni solaparse entre sí.
- Datos y etiquetas (DATO MEDIDO / MODELO / HIPÓTESIS) coinciden con lo que dice la voz.
- Audio: voz clara por encima de todo, música que baja con la voz, efectos sincronizados con la imagen, sin picos ni cortes; −14 LUFS.
- CTA y animación de suscripción vistosos; momentos clave con dramatismo (imagen + sonido).
- Revisar el vídeo final completo a trozos (hoja de contacto cada pocos segundos) antes de subirlo.

## Siguiente (después de los dos largos)
- Short «¿Por qué pasa eso en Mercurio?» respondiendo a los comentarios del reel de Mercurio.
  Estilo comunidad: comentario real en pantalla con NOMBRE Y FOTO DE PERFIL BORROSOS (siempre, en cualquier vídeo que muestre comentarios), flechas/círculos/notas a mano,
  como si el creador lo hubiera montado él. Que se vea cool (3D del motor de Mercurio ya hecho).
  Falta: las capturas de esos comentarios (no están en esta sesión).
