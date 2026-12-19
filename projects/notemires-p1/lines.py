# NO TE MIRES · Parte 1 — narrador ElevenLabs (Alberto Rodríguez), acelerado con series/la-circular/voz/prep.py.
# Estructura copiada del reel de referencia (fórmula, no trama): regla del monstruo → alerta con 2 reglas → alguien la rompe (número)
# → regla 1 → riesgo propio (batería) → voz conocida + dato lógico → regla 2 → inocente rompe la regla → dilema moral.
# (id, voz, primera palabra, última palabra, texto en pantalla, plano, hueco antes)
LINES = [
 ('hook',     'N', 'Lo', 'ojos', 'Lo que vive en los espejos no puede tocarte… mientras no lo mires a los ojos.', 'espejo', 0.25),
 ('hace',     'N', 'Hace', 'apagados', 'Hace cinco horas, sonó la misma alerta en todos los celulares. Hasta en los que estaban apagados:', 'edificio', 0.2),
 ('alerta',   'N', 'Tapa', 'nadie', '«Tapa todos los espejos. Y no le abras la puerta a nadie».', 'alerta', 0.12),
 ('vecina',   'N', 'La', 'ascensor', 'La vecina del segundo pensó que era una broma… y se quedó mirándose en el espejo del ascensor.', 'ascensor', 0.2),
 ('parpadeo', 'N', 'Su', 'primero', 'Su reflejo parpadeó primero.', 'parpadeo', 0.15),
 ('siete',    'N', 'Siete', 'baja', 'Siete segundos después, el ascensor llegó a planta baja.', 'vacio', 0.15),
 ('vacio',    'N', 'Vacío', 'Vacío', 'Vacío.', 'vacio', 0.1),
 ('regla1',   'N', 'primera', 'apagada', 'Primera regla: nada que refleje. Ni el espejo, ni la ventana, ni la tele apagada.', 'regla1', 0.25),
 ('dos',      'N', 'Son', 'apague', 'Son las dos, me queda 19 %, y no dejo que el celular se apague…', 'cama', 0.2),
 ('negra',    'N', 'porque', 'espejo', 'porque una pantalla negra también es un espejo.', 'pantalla', 0.1),
 ('toc',      'N', 'A', 'puerta', 'A las dos y diez, tocan mi puerta.', 'puerta', 0.25),
 ('abreme',   'N', 'Ábreme', 'frío', '«Ábreme… soy yo. Tengo mucho frío».', 'puerta', 0.15),
 ('mivoz',    'N', 'Es', 'adentro', 'Es mi voz. Pero yo estoy aquí adentro.', 'adentro', 0.2),
 ('regla2',   'N', 'Segunda', 'tuya', 'Segunda regla: no abras, aunque la voz sea la tuya.', 'regla2', 0.2),
 ('cuarenta', 'N', 'Se', 'nada', 'Se quedó 40 minutos al otro lado, respirando contra la puerta. Luego, nada.', 'sombra', 0.2),
 ('ernesto',  'N', 'Y', 'pasillo', 'Y a las 4:52, oigo a don Ernesto en el pasillo.', 'ernesto', 0.25),
 ('ochenta',  'N', 'Tiene', 'alerta', 'Tiene 80 años. No tiene celular. Nunca le llegó la alerta.', 'ernesto', 0.1),
 ('vela',     'N', 'Camina', 'pasillo', 'Camina con una vela… directo al espejo grande del pasillo.', 'pasillo', 0.2),
 ('algo',     'N', 'Y', 'vidrio', 'Y adentro del espejo, algo ya se está acercando al vidrio.', 'vidrio', 0.15),
 ('ab',       'N', 'Salgo', 'mirar', '¿Salgo a taparle los ojos… o me quedo encerrado sin mirar?', 'dilema', 0.25),
 ('vota',     'N', 'Vota', 'parte', 'Vota en los comentarios para la siguiente parte.', 'outro', 0.25),
]
