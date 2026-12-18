# LA CIRCULAR · Parte 1 (v3, 19 dic 2026) — narrador ElevenLabs (Edoardo, acelerado con series/la-circular/voz/prep.py).
# Guion con las reglas de retención: arranca en el momento más raro (el revisor apagando vagones), contexto después,
# un giro cada 10–15 s, la respuesta al final y cierre hablado «Vota en los comentarios para la siguiente parte».
# (id, voz, primera palabra | archivo, última palabra, texto en pantalla, plano, hueco antes)
# N = narrador (1_p1_fast.wav) · C = frase del canal (0_canal_fast.wav) · M = megafonía · A = Doña Amparo (voces Chatterbox)
LINES = [
 ('hombre',  'N', 'Un', 'vagón#2', 'Un hombre altísimo, con gorra de revisor, va marcando boletos vagón por vagón…', 'domino', 0.35),
 ('oscuras', 'N', 'y', 'oscuras', 'y cada vagón que deja atrás se queda a oscuras.', 'domino', 0.12),
 ('tu',      'N', 'Y', 'siguiente', 'Y tú vas en el siguiente.', 'despierta', 0.3),
 ('hora',    'N', 'es', 'mañana', 'Es la 1:34 de la mañana.', 'movil', 0.25),
 ('dormido', 'N', 'Te', 'circular', 'Te quedaste dormido en el último metro de la línea circular…', 'estaciones', 0.15),
 ('nopara',  'N', 'y', 'estación', 'y el tren ya no para en ninguna estación.', 'andenes', 0.1),
 ('altavoz', 'N', 'Por', 'cansada', 'Por el altavoz, una voz cansada:', 'megafonia', 0.25),
 ('mega',    'M', 'voz/03.wav', None, '«Señores pasajeros: no bajen en ninguna estación que esté a oscuras.»', 'megafonia', 0.2),
 ('senora',  'N', 'contigo', 'mandado', 'Contigo solo quedan una señora con un carrito de mandado…', 'pasajeros', 0.3),
 ('chaval',  'N', 'y', 'celular', 'y un muchacho con capucha, pegado al celular.', 'chaval', 0.1),
 ('entra',   'N', 'Se', 'revisor', 'Se abre la puerta del fondo. Entra el revisor.', 'revisor', 0.25),
 ('alto',    'N', 'demasiado', 'vagón', 'Demasiado delgado. Demasiado alto para el vagón.', 'revisor', 0.1),
 ('clac',    'N', 'Clac', 'luz', 'Clac. Marca el boleto del muchacho… y se apaga la luz.', 'clac', 0.2),
 ('vuelve',  'N', 'Cuando', 'vibrando', 'Cuando vuelve, del muchacho solo queda su celular en el piso… todavía vibrando.', 'clac', 0.75),
 ('susurra', 'N', 'La', 'susurra', 'La señora aprieta su carrito y te susurra:', 'amparo', 0.3),
 ('once',    'A', 'voz/16.wav', None, '«Si te marca, te quedas. Yo ya llevo once vueltas.»', 'amparo', 0.2),
 ('frena',   'N', 'El', 'oscuras', 'El tren frena en una estación sin nombre, completamente a oscuras.', 'frenada', 0.35),
 ('saluda',  'N', 'En', 'saluda', 'En el andén, alguien te saluda.', 'saluda', 0.2),
 ('cara',    'N', 'trae', 'cara', 'Trae tu chaqueta. Tiene tu cara.', 'cara', 0.15),
 ('mama',    'N', 'te', 'casa', 'Te vibra el celular. Es tu mamá: «¿Ya llegaste? Te acabo de ver entrar a la casa.»', 'chat', 0.3),
 ('tres',    'N', 'al', 'ti', 'Al revisor le quedan tres asientos para llegar a ti.', 'revisor2', 0.25),
 ('pitan',   'N', 'Las', 'haces', 'Las puertas empiezan a pitar. ¿Qué haces?', 'pitan', 0.2),
 ('ab',      'N', 'Opción', 'revisor', 'Opción A: saltas al andén, donde te espera el otro tú. Opción B: le quitas el boleto a la señora… y se lo das al revisor.', 'dilema', 0.2),
 ('teaser',  'N', 'En', 'tren', 'En la parte dos vas a descubrir por qué esa señora lleva once vueltas en este tren.', 'teaser', 0.3),
 ('vota',    'C', 'Vota', 'parte', 'Vota en los comentarios para la siguiente parte.', 'outro', 0.25),
]
