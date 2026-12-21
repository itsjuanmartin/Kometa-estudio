# LA CIRCULAR · Parte 3 «El carrito» — GANÓ LA B (le contestaste al otro tú).
# Narrador ElevenLabs (Edoardo, 3_p3_fast.wav). Se salta la frase de la rama A. «GANÓ LA B» va solo en pantalla (≤1.5 s) sobre la acción.
# (id, voz, primera palabra | archivo, última palabra, texto en pantalla, plano, hueco antes)
# N = narrador · C = frase del canal (0_canal_fast.wav) · A = Doña Amparo (Chatterbox, voz/<id>.wav)
LINES = [
 ('contesta', 'N', 'Le', 'tú', 'Le contestaste al otro tú.', 'chat', 0.3),
 ('rapido',   'N', 'escribía', 'señora', 'Escribía rápido, igualito que tú: «Mira lo que hay en el carrito de la señora.»', 'chat', 0.15),
 ('dormida',  'N', 'Doña', 'dormida', 'Doña Amparo se queda dormida.', 'dormida', 0.3),
 ('suelta',   'N', 'por', 'carrito', 'Por primera vez, su mano suelta el carrito.', 'dormida', 0.12),
 ('abres',    'N', 'lo', 'despacio', 'Lo abres despacio.', 'abrir', 0.3),
 ('lleno',    'N', 'está', 'agujero', 'Está lleno de boletos. Cientos. Todos con el mismo agujero.', 'boletos', 0.15),
 ('fotos',    'N', 'Y', 'celular', 'Y en cada boleto, una foto pegada. Tus fotos. Las que desaparecieron de tu celular.', 'boletos', 0.3),
 ('nueva',    'N', 'hasta', 'noche', 'Hasta abajo hay una nueva. Es de esta noche:', 'nueva', 0.3),
 ('dormido',  'N', 'tú', 'enfrente', 'tú, dormido en este vagón… tomada desde el asiento de enfrente.', 'nueva', 0.12),
 ('asiento',  'N', 'el', 'Amparo', 'El asiento de doña Amparo.', 'frente', 0.35),
 ('ojos',     'N', 'cuando', 'abiertos', 'Cuando levantas la vista, ella ya tiene los ojos abiertos.', 'ojos', 0.3),
 ('sonrie',   'N', 'no', 'carrito', 'No dice nada. Solo te sonríe… y cierra el carrito.', 'ojos', 0.35),
 ('f90',      'N', '90', 'cumpleaños', '90 fotos. 60. Ya no queda ninguna de tu cumpleaños.', 'galeria', 0.35),
 ('clac',     'N', 'Clac', 'lado', 'Clac. Se apaga el vagón de al lado.', 'apagon', 0.3),
 ('quedan',   'N', 'al', 'dos', 'Al revisor le quedan tres asientos. Dos.', 'revisor', 0.25),
 ('vibra',    'N', 'te', 'vez', 'Te vibra el celular. Tu propio número otra vez:', 'yo', 0.3),
 ('rompe',    'N', 'ya', 'boleto', '«Ya viene. Rompe tu boleto.»', 'yo', 0.12),
 ('muneca',   'N', 'pero', 'muñeca', 'Pero doña Amparo te agarra la muñeca:', 'muneca', 0.3),
 ('esconde',  'A', 'voz/esconde.wav', None, '«No. Escóndelo aquí. Lo que está en el carrito, él no lo ve.»', 'muneca', 0.2),
 ('ab',       'N', 'qué', 'marcados', '¿Qué haces? Opción A: rompes tu boleto, como dice el otro tú. Opción B: lo escondes en el carrito, como dice doña Amparo… entre cientos de boletos marcados.', 'dilema', 0.35),
 ('teaser',   'N', 'En', 'bien', 'En la parte 4 llegas a la cabina del conductor… y escuchas una voz que conoces muy bien.', 'teaser', 0.3),
 ('vota',     'C', 'Vota', 'parte', 'Vota en los comentarios para la siguiente parte.', 'outro', 0.25),
]
