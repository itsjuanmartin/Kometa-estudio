# LA CIRCULAR · Parte 4 «La cabina» — GANÓ LA B (escondiste tu boleto en el carrito).
# Narrador ElevenLabs (Edoardo, 4_p4_fast.wav). Se salta la frase de la rama A. «GANÓ LA B» va solo en pantalla (≤1.5 s).
# (id, voz, primera palabra | archivo, última palabra, texto en pantalla, plano, hueco antes)
# N = narrador · C = frase del canal · A = Doña Amparo (Chatterbox) · M = el otro tú por el altavoz (Chatterbox con tu voz + filtro de altavoz)
LINES = [
 ('escondiste', 'N', 'escondiste', 'carrito', 'Escondiste tu boleto en el carrito.', 'mano', 0.3),
 ('metio',   'N', 'el', 'azar', 'El revisor metió su mano larga entre los boletos, sacó uno al azar…', 'mano', 0.12),
 ('clac',    'N', 'clac', 'tuyo', 'Clac. No era el tuyo.', 'mano', 0.12),
 ('luz',     'N', 'y', 'apagó', 'Y en algún lugar del tren, una luz se apagó.', 'luz', 0.3),
 ('senala',  'N', 'Toña', 'tren', 'Doña Amparo señala hacia el frente del tren:', 'senala', 0.3),
 ('cabina0', 'A', 'voz/cabina0.wav', None, '«La cabina. Si alguien puede parar este tren, es desde ahí.»', 'senala', 0.2),
 ('vagones', 'N', 'seis', 'vacíos', '6 vagones. 5. 4. Todos vacíos.', 'vagones', 0.35),
 ('celus',   'N', 'en', 'vibrando', 'En cada uno, un celular tirado en el piso… vibrando.', 'celus', 0.3),
 ('ventana', 'N', 'en', 'contestes', 'En el último, alguien escribió con el dedo en la ventana empañada: «no contestes».', 'ventana', 0.3),
 ('cabina',  'N', 'llegas', 'sola', 'Llegas a la cabina. La puerta está abierta. No hay conductor. La palanca se mueve sola.', 'cabina', 0.35),
 ('aviso',   'N', 'y', 'siempre', 'Y por el altavoz, el aviso de siempre:', 'altavoz', 0.3),
 ('otro',    'M', 'voz/otro.wav', None, '«Señores pasajeros. No bajen en ninguna estación que esté a oscuras.»', 'altavoz', 0.2),
 ('tuvoz',   'N', 'pero', 'voz#2', 'Pero esta vez no es la voz cansada. Es tu voz.', 'altavoz', 0.3),
 ('radio',   'N', 'en', 'contestes', 'En el radio de la cabina parpadea una luz roja. Alguien espera que contestes.', 'radio', 0.35),
 ('mama',    'N', 'te', 'cenando', 'Te vibra el celular. Tu mamá, por fin: «Ya llegó mi hijo. Está aquí conmigo, cenando.»', 'mama', 0.3),
 ('foto',    'N', 'y', 'cámara', 'Y una foto: el otro tú, sentado en tu lugar de la mesa… mirando a la cámara.', 'mama', 0.15),
 ('panel',   'N', 'en', '13', 'En el panel aparece: «vuelta 13».', 'panel', 0.35),
 ('nadie',   'N', 'y', '13', 'Y nadie ha pasado nunca de la vuelta 13.', 'panel', 0.12),
 ('ab',      'N', 'qué', 'oscuras', '¿Qué haces? Opción A: contestas el radio y hablas con el otro tú. Opción B: jalas el freno de emergencia… aunque la próxima estación esté a oscuras.', 'dilema', 0.35),
 ('teaser',  'N', 'la', 'tren', 'La parte 5 es el final… y solo uno de ustedes dos se baja de este tren.', 'teaser', 0.3),
 ('vota',    'C', 'Vota', 'parte', 'Vota en los comentarios para la siguiente parte.', 'outro', 0.25),
]
