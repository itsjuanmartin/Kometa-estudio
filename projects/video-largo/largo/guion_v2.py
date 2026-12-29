"""Datos de montaje del vídeo 2: «Si tuviéramos que dejar la Tierra… ¿a qué planeta iríamos?»"""
TITULO_GANCHO = ('HAY QUE IRSE', '¿A DÓNDE?')
# fila: (icono, nombre, tamaño, es luna)
FILA = [('marte', 'Marte', 92, False), ('luna', 'La Luna', 70, True), ('venus', 'Venus', 110, False),
        ('europa', 'Europa', 66, True), ('mercurio', 'Mercurio', 74, False), ('titan', 'Titán', 92, True)]
CAPS = [('marte', 'MARTE', 'DESTINO 1 DE 6 · a 7 meses de viaje'), ('luna', 'LA LUNA', 'DESTINO 2 DE 6 · a 3 días de viaje'),
        ('venus', 'VENUS', 'DESTINO 3 DE 6 · a 5 meses de viaje'), ('europa', 'EUROPA', 'DESTINO 4 DE 6 · luna de Júpiter · ~6 años de viaje'),
        ('mercurio', 'MERCURIO', 'DESTINO 5 DE 6 · ~7 años de viaje'), ('titan', 'TITÁN', 'DESTINO 6 DE 6 · luna de Saturno · ~7 años de viaje')]
SCORE = [('marte', 'marte', 'Marte', '6/10', 'Nota: seis'), ('luna', 'luna', 'La Luna', '4/10', 'Nota: cuatro'),
         ('venus', 'venus', 'Venus', '5/10', 'Nota: cinco'), ('europa', 'europa', 'Europa', '3/10', 'Nota: tres'),
         ('mercurio', 'mercurio', 'Mercurio', '2/10', 'Nota: dos'), ('titan', 'titan', 'Titán', '7/10', 'Nota: siete')]
SCORE_DESDE = 'Empezamos por el favorito'
SCORE_TITULO = 'NOTA PARA VIVIR'
SCORE_NOTA = 'notas: OPINIÓN con datos reales'
MALO = {'2/10': (255, 95, 80), '3/10': (255, 120, 85), '4/10': (255, 160, 90), '5/10': (255, 205, 100), '6/10': (220, 225, 110), '7/10': (120, 230, 140)}
# mochila: (frase, objeto) -> se va llenando
MOCHILA = [('Pero el aire es tan fino', 'TRAJE'), ('Y no tiene escudo magnético', 'ESCUDO ANTIRRADIACIÓN'), ('Así que viviríamos bajo tierra', 'REFUGIO'),
           ('Y para cultivar', 'GRANJAS'), ('Dos semanas a oscuras', 'CALEFACCIÓN'), ('Agua para beber', 'OXÍGENO'),
           ('Un globo lleno de aire', 'GLOBO-CIUDAD'), ('Agua de sobra', 'AGUA'), ('Solo ropa muy abrigada', 'ABRIGO + MASCARILLA'), ('si te atas unas alas', 'ALAS')]
CARDS = [('Marte tiene algo increíble', 'DATO MEDIDO', '24 h 40 min', 'dura un día en Marte'),
         ('Y tiene agua', 'DATO MEDIDO', 'HIELO', 'en los polos y bajo el suelo'),
         ('Pero el aire es tan fino', 'DATO MEDIDO', '0,6 %', 'de la presión del aire de la Tierra'),
         ('Así que viviríamos bajo tierra', 'HIPÓTESIS', 'TÚNELES DE LAVA', 'refugio natural contra la radiación'),
         ('Y para cultivar', 'DATO MEDIDO', 'PERCLORATOS', 'sales tóxicas en el suelo'),
         ('La Luna está a solo', 'DATO MEDIDO', '3 DÍAS', 'de viaje (Apolo)'),
         ('Dos semanas a oscuras', 'DATO MEDIDO', '−170 °C', 'en la noche lunar'),
         ('Eso sí, en los cráteres', 'DATO MEDIDO', 'HIELO', 'en cráteres en sombra de los polos'),
         ('Pero a cincuenta kilómetros', 'DATO MEDIDO', '50 km', '1 atmósfera y unos 25 °C'),
         ('Y aquí viene lo bonito', 'DATO MEDIDO', 'NUESTRO AIRE FLOTA', 'es más ligero que el CO₂ de Venus'),
         ('O sea, nuestra propia ciudad', 'MODELO', 'HAVOC', 'concepto de la NASA de naves flotantes'),
         ('Bajo su hielo hay un océano', 'MODELO', '× 2', 'el agua de todos los océanos de la Tierra'),
         ('En la superficie, recibirías', 'DATO MEDIDO', '5,4 Sv / día', 'dosis mortal en un día'),
         ('Pues guarda una sorpresa', 'DATO MEDIDO', 'HIELO', 'en cráteres de sus polos (MESSENGER)'),
         ('Pero salir de ahí', 'DATO MEDIDO', '430 °C', 'en el lado de día'),
         ('Su aire es más denso', 'DATO MEDIDO', '× 1,5', 'la presión de la Tierra'),
         ('Hay ríos, lagos y lluvia', 'DATO MEDIDO', 'METANO', 'mares de metano líquido (Cassini)'),
         ('Con tan poca gravedad', 'MODELO', '14 %', 'de tu peso en la Tierra'),
         ('La NASA ya tiene preparada', 'DATO MEDIDO', 'DRAGONFLY', 'dron de la NASA · lanzamiento 2028')]
RESALTES = [(131.6, 136.0, [(131.6, .40, .43, .29), (136.0, .40, .43, .30)], 'NUESTRA CIUDAD-GLOBO'),
            (165.0, 169.5, [(165.0, .48, .50, .14), (169.5, .50, .50, .20)], 'OCÉANO BAJO EL HIELO'),
            (93.8, 97.8, [(93.8, .86, .42, .12), (95.2, .86, .45, .13), (96.6, .89, .48, .14), (97.8, .92, .52, .14)], 'HIELO EN LA SOMBRA'),
            (256.1, 261.5, [(256.1, .50, .82, .30), (261.5, .50, .80, .32)], 'ALAS')]
CTAS = [(149.1, 156.4), ('Si te ha gustado, suscríbete', 319.3)]
FIN_CAPS = 290.8   # a partir de aquí no hay capítulo: se oculta el nombre fijo
FINAL = 319.3
ESPECIALES = [('NO ES MARTE', 'el mejor sitio para vivir', 2.4), ('Nº 1 · TITÁN', 'El primer puesto', 2.4), ('NO HAY PLANETA B', 'No hay planeta B', 3.0)]
DRAMA = [('Pero Júpiter la baña', 2.6), ('Pero salir de ahí', 2.4)]
FINAL_TXT = ('¿Tú a cuál te irías?', 'Cuéntamelo en los comentarios 👇')
MUSICA = [(0, 37.3, 'Odyssey', 0, .55), (30.3, 104.2, 'Enchanted_Journey', 0, .50), (104.2, 196.2, 'Immersed', 12, .52),
          (196.2, 290.8, 'Mirage', 0, .50), (290.8, 333.3, 'Private_Reflection', 0, .72)]

def aria(M, SR):
    """voz de ARIA (la nave) con filtro de radio, colocada en sus huecos"""
    import json, numpy as np, os
    from scipy.io import wavfile
    from scipy.signal import butter, sosfilt
    here = os.path.dirname(os.path.abspath(__file__)); tl = json.load(open(here + '/../voz/v2_tl.json'))
    out = np.zeros((M.N, 2), np.float32); bp = butter(4, [380, 3600], 'band', fs=SR, output='sos')
    for a in tl['aria']:
        sr, x = wavfile.read(f"{here}/../voz/aria/a{a['n']}.wav"); x = x.astype(np.float32) / (32768 if x.dtype == np.int16 else 1)
        if x.ndim > 1: x = x.mean(1)
        if sr != SR: x = np.interp(np.arange(int(len(x) * SR / sr)) * sr / SR, np.arange(len(x)), x)
        y = sosfilt(bp, x); y = np.tanh(y * 3) / 3; y += np.random.default_rng(a['n']).normal(size=len(y)) * .004
        k = np.arange(len(y)) / SR; y += .05 * np.sin(2 * np.pi * 1200 * k) * (k < .06)               # pitido de radio
        y = y / (np.abs(y).max() + 1e-9) * .62; i = int(a['a'] * SR); L = min(len(y), M.N - i); out[i:i + L] += y[:L, None]
    return out
