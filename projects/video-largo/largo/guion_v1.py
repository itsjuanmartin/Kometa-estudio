"""Datos de montaje del vídeo 1: «¿Qué pasaría si caes en CADA planeta?»"""
TITULO_GANCHO = ('9 MUNDOS', 'UN SOLO TRAJE')
CAPS = [('mercurio', 'MERCURIO', 'MUNDO 1 DE 9 · a 58 millones de km del Sol'), ('venus', 'VENUS', 'MUNDO 2 DE 9 · a 108 millones de km del Sol'),
        ('tierra', 'LA TIERRA', 'MUNDO 3 DE 9 · a 150 millones de km del Sol'), ('marte', 'MARTE', 'MUNDO 4 DE 9 · a 228 millones de km del Sol'),
        ('jupiter', 'JÚPITER', 'MUNDO 5 DE 9 · a 778 millones de km del Sol'), ('saturno', 'SATURNO', 'MUNDO 6 DE 9 · a 1.430 millones de km del Sol'),
        ('urano', 'URANO', 'MUNDO 7 DE 9 · a 2.870 millones de km del Sol'), ('neptuno', 'NEPTUNO', 'MUNDO 8 DE 9 · a 4.500 millones de km del Sol'),
        ('pluton', 'PLUTÓN', 'MUNDO 9 DE 9 · a 5.900 millones de km del Sol')]
# marcador: (capítulo, icono, nombre, valor, frase que lo dispara)
SCORE = [('mercurio', 'mercurio', 'Mercurio', 'HORAS*', 'De noche, aguantarías'), ('venus', 'venus', 'Venus', 'SEGUNDOS', 'Aquí aguantarías segundos'),
         ('tierra', 'tierra', 'Tierra', 'SIN CASCO', 'El único planeta donde'), ('marte', 'marte', 'Marte', 'HORAS', 'Aquí aguantarías horas'),
         ('jupiter', 'jupiter', 'Júpiter', '< 1 HORA', 'Aquí aguantarías menos'), ('saturno', 'saturno', 'Saturno', '< 1 HORA', 'Aquí, menos de una hora'),
         ('urano', 'urano', 'Urano', '< 1 HORA', 'Menos de una hora'), ('neptuno', 'neptuno', 'Neptuno', '< 1 HORA', 'Menos de una hora'),
         ('pluton', 'pluton', 'Plutón', 'HORAS', 'Aquí aguantarías unas horas')]
SCORE_DESDE = 'Y vamos a llevar la cuenta'
SCORE_NOTA = '* de noche · tiempos: MODELO'
MALO = {'SEGUNDOS': (255, 95, 80), 'SIN CASCO': (120, 230, 140), 'HORAS': (255, 205, 100), 'HORAS*': (255, 205, 100), '< 1 HORA': (255, 150, 90)}
# tarjetas de dato: (frase, etiqueta, grande, pequeño)
CARDS = [('Has caído en el lado de noche', 'DATO MEDIDO', '−180 °C', 'en el lado de noche'),
         ('Ahí está amaneciendo', 'DATO MEDIDO', '430 °C', 'en el lado de día: funde el plomo'),
         ('Y algo que casi nadie sabe', 'DATO MEDIDO', 'EL SOL VUELVE ATRÁS', 'visto desde algunos puntos de Mercurio'),
         ('Mientras bajas, te llueve', 'DATO MEDIDO', 'ÁCIDO SULFÚRICO', 'nubes entre 50 y 70 km de altura'),
         ('Y entonces lo ves', 'DATO MEDIDO', '465 °C', 'en el suelo de Venus'),
         ('Y la presión es noventa', 'DATO MEDIDO', '× 92', 'la presión de la Tierra'),
         ('La nave más dura', 'DATO MEDIDO', '127 min', 'aguantó la Venera 13 (1982)'),
         ('El aire es tan fino', 'DATO MEDIDO', '0,6 %', 'de la presión del aire de la Tierra'),
         ('Pesas un treinta', 'DATO MEDIDO', '38 %', 'de lo que pesas en la Tierra'),
         ('Y si esperas a que se ponga', 'DATO MEDIDO', 'ATARDECER AZUL', 'fotografiado por los rovers de la NASA'),
         ('Debajo hay un planeta', 'DATO MEDIDO', '1.300 TIERRAS', 'cabrían dentro de Júpiter'),
         ('Caes.', 'DATO MEDIDO', '600 km/h', 'vientos de sus nubes'),
         ('El gas se va volviendo', 'MODELO', 'HIDRÓGENO METÁLICO', 'a miles de km de profundidad'),
         ('La sonda Galileo', 'DATO MEDIDO', '58 min', 'aguantó la sonda Galileo (1995)'),
         ('Primero, un dato absurdo', 'DATO MEDIDO', '0,69 g/cm³', 'su densidad · la del agua: 1'),
         ('Bajas hacia su polo norte', 'DATO MEDIDO', 'HEXÁGONO', 'cada lado, más ancho que la Tierra'),
         ('La sonda Cassini', 'DATO MEDIDO', '2017', 'Cassini se lanzó dentro a propósito'),
         ('Es el planeta más frío', 'DATO MEDIDO', '−224 °C', 'la temperatura más baja medida'),
         ('Y está tumbado', 'DATO MEDIDO', '98°', 'de inclinación: gira de lado'),
         ('Así que en sus polos', 'DATO MEDIDO', '42 AÑOS', 'de día… y 42 de noche'),
         ('Sus nubes tienen', 'DATO MEDIDO', 'H₂S', 'sulfuro de hidrógeno: huevo podrido'),
         ('Neptuno tiene los vientos', 'DATO MEDIDO', '2.000 km/h', 'los vientos más rápidos medidos'),
         ('Y dentro, según los experimentos', 'HIPÓTESIS', 'LLUVIA DE DIAMANTES', 'según experimentos de laboratorio'),
         ('Un año aquí dura', 'DATO MEDIDO', '165 AÑOS', 'dura un año en Neptuno'),
         ('Has caído en su corazón', 'DATO MEDIDO', '−230 °C', 'glaciar de hielo de nitrógeno'),
         ('Aquí pesas cuatro', 'MODELO', '4 kg', 'si en la Tierra pesas 60 kg'),
         ('Si saltas, subes', 'MODELO', '5 m · 8 s', 'de salto… en el aire'),
         ('Caminas al otro lado', 'DATO MEDIDO', '× 7', 'más grande que nuestra Luna en el cielo'),
         ('Su luz tarda', 'DATO MEDIDO', '5 h 30 min', 'tarda la luz del Sol en llegar'),
         ('Ahí, entre las nubes', 'DATO MEDIDO', '50 km', '1 atmósfera y unos 25 °C'),
         ('La NASA ha estudiado', 'DATO MEDIDO', 'HAVOC', 'concepto de la NASA de naves flotantes')]
# resaltes (cámara lenta + círculo + zoom): (t0, t1, [(t, x, y, r) en fracciones de pantalla], etiqueta)
RESALTES = [(40.0, 43.8, [(40.0, .55, .52, .14), (43.8, .52, .55, .20)], 'CRÁTERES'),
            (61.8, 64.8, [(61.8, .43, .44, .08), (63.0, .42, .41, .09), (64.0, .455, .39, .11), (64.8, .49, .385, .11)], 'AQUÍ AMANECE'),
            (201.9, 206.6, None, 'SALTO EN MARTE'),
            (136.4, 140.0, [(136.4, .50, .65, .11), (137.5, .49, .60, .10), (138.75, .49, .42, .10), (140.0, .49, .39, .10)], 'VENERA 13'),
            (211.0, 214.5, [(211.0, .63, .55, .07), (214.5, .63, .56, .08)], 'ATARDECER AZUL'),
            (235.0, 237.8, [(235.0, .72, .64, .06), (237.8, .72, .64, .08)], '¡IMPACTO!'),
            (303.6, 309.6, [(303.6, .50, .42, .17), (309.6, .50, .45, .26)], 'EL HEXÁGONO'),
            (431.0, 436.0, [(431.0, .42, .26, .06), (436.0, .45, .28, .06)], 'CARONTE')]
CTAS = [(225.6, 233.6), ('Si te ha gustado, suscríbete', 501.3)]
FIN_CAPS = 450.3   # a partir de aquí no hay capítulo: se oculta el nombre fijo
FINAL = 501.3
ESPECIALES = [('NO ES MARTE', 'No es Marte.', 2.0), ('SIN CASCO', 'Aquí puedes quitarte el casco', 4.0)]
MUSICA = [(0, 93.0, 'Spellbound', 0, .55), (91.7, 236.0, 'Immersed', 0, .55), (233.6, 406.0, 'Mirage', 6, .50), (403.9, 452.0, 'Night_Cave', 0, .55), (450.3, 515.3, 'Floating_Cities', 0, .75)]
ESPECIALES += [('EL INFIERNO', 'El infierno.', 2.6)]
# momentos dramáticos: (frase, duración) -> rojo, temblor y golpe grave
DRAMA = [('Y entonces lo ves', 3.2), ('Tu traje dura segundos', 2.4), ('Vuelve a Venus', 6.5)]
FINAL_TXT = ('¿En cuál aguantarías tú más?', 'Cuéntamelo en los comentarios 👇')
