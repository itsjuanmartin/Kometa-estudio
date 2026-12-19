# LA CIRCULAR · Parte 2 «Vuelta doce» — GANÓ LA B (le diste al revisor el boleto de la señora).
# Narrador ElevenLabs (Edoardo, 2_p2_fast.wav). Se salta la frase de la rama A. «GANÓ LA B» va solo en pantalla (≤1.5 s) sobre la acción.
# (id, voz, primera palabra | archivo, última palabra, texto en pantalla, plano, hueco antes)
# N = narrador · C = frase del canal (0_canal_fast.wav) · A = Doña Amparo (Chatterbox, voz/<id>.wav)
LINES = [
 ('diste',   'N', 'Le', 'señora', 'Le diste al revisor el boleto de la señora.', 'boleto', 0.3),
 ('clac',    'N', 'Clac', 'movió', 'Clac. Lo marcó… y ella ni se movió.', 'boleto', 0.12),
 ('sonrie',  'N', 'Solo', 'supiera', 'Solo sonrió, como si ya lo supiera.', 'sonrisa', 0.15),
 ('panel',   'N', 'El', '12', 'El panel ya no dice «próxima estación». Dice: «vuelta doce».', 'panel', 0.3),
 ('cuenta',  'N', 'Doña', 'mira', 'Doña Amparo cuenta con los dedos y te mira:', 'dedos', 0.25),
 ('doce',    'A', 'voz/doce.wav', None, '«Vuelta doce. Cada vuelta que das… el mundo se olvida un poco de ti.»', 'dedos', 0.2),
 ('crees',   'N', 'No', 'galería', 'No le crees. Hasta que abres tu galería.', 'galeria', 0.35),
 ('fotos',   'N', 'Tenías', 'tú', 'Tenías 200 fotos. Ahora tienes 180. Y en ninguna sales tú.', 'galeria', 0.12),
 ('mama',    'N', 'Te', 'hijo', 'Te escribe tu mamá: «¿Quién eres? ¿Por qué tienes el celular de mi hijo?»', 'chat', 0.3),
 ('tunel',   'N', 'El', 'túnel', 'El tren entra a un túnel.', 'reflejo', 0.3),
 ('reflejo', 'N', 'En', 'moverse', 'En la ventana, tu reflejo tarda un segundo en moverse.', 'reflejo', 0.12),
 ('fondo',   'N', 'Al', 'otro', 'Al fondo, clac. Un vagón se apaga. Luego otro.', 'regreso', 0.35),
 ('regreso', 'N', 'El', 'regreso', 'El revisor ya viene de regreso.', 'regreso', 0.12),
 ('fotos2',  'N', '150', '120', '150 fotos. 120.', 'galeria2', 0.25),
 ('msg',     'N', 'Y', 'tuyo', 'Y te llega un mensaje de un número que te sabes de memoria: el tuyo.', 'yo', 0.3),
 ('msg2',    'N', 'No', 'contéstame', '«No le hagas caso a la señora. Yo sé cómo salir. Contéstame.»', 'yo', 0.15),
 ('ab',      'N', 'Qué', 'número', '¿Qué haces? Opción A: llamas a tu mamá, antes de que se olvide de ti por completo. Opción B: le contestas al otro tú… desde tu propio número.', 'dilema', 0.3),
 ('teaser',  'N', 'En', 'carrito', 'En la parte tres vas a ver qué lleva doña Amparo en su carrito.', 'teaser', 0.3),
 ('vota',    'C', 'Vota', 'parte', 'Vota en los comentarios para la siguiente parte.', 'outro', 0.25),
]
