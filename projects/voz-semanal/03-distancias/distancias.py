"""Serie con voz 03 — «¿Qué tan lejos estamos de todo?». 9:16, voz de ElevenLabs (voz/voz.wav).
python3 distancias.py T [T …]                  -> build/p_T.jpg
python3 distancias.py render ini fin paso resto -> build/f/NNNNN.jpg"""
import sys, os, math, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0, HERE + '/../comun')
import motor as M, piezas as Pz
from motor import W, H, FPS, ss, ease, lerp, rotm, tex
V = M.Voz('voz/words.json', {'luna': 'Luna', 'sol': 'Sol', 'tierra': 'Tierra', 'andrômeda': 'Andrómeda', 'vídeo': 'video'})
D = V.w[-1]['b'] + .5
def T(p, d=0.): return V.t(p, d)
def Tn(tok, d=0.):     # primera palabra que empieza por tok (números)
    for w in V.w:
        x = w['w'].strip('¿?¡!.,;:').lower()
        if w['a'] >= d and (x == tok if tok.isdigit() else x.startswith(tok.lower())): return w['a']
    raise KeyError(tok)

DAY = tex('2k_earth_daymap.jpg'); NUB = tex('2k_earth_clouds.jpg'); NIG = tex('2k_earth_nightmap.jpg')
LUNA = tex('2k_moon.jpg'); SOL = tex('2k_sun.jpg'); NEP = tex('2k_neptune.jpg')
AZUL = ((.35, .6, 1.2), .9)
def tierra(img, cx, cy, R, t, luz=(-.55, .35, .75), giro=.06):
    M.esfera(img, cx, cy, R, DAY, rotm(2.2 + t * giro, .35), luz, None, 0, AZUL, noche=NIG, nubes=NUB, nubes_rot=rotm(2.2 + t * giro * 1.1, .35))
def luna(img, cx, cy, R, t, luz=(-.55, .35, .75)): M.esfera(img, cx, cy, R, LUNA, rotm(.6 + t * .03, .1), luz, amb=.035)
def sol(img, cx, cy, R, t, k=1., tinte=(1, 1, 1)):
    tn = np.array(tinte, np.float32)
    M.destello(img, cx, cy, R * 1.5, tuple(np.array([1.3, .8, .4]) * tn), .55 * k)
    M.esfera(img, cx, cy, R, SOL * 1.6 * tn * k, rotm(t * .05, .2), (0, 0, 1), None, 0, (tuple(np.array([1.3, .7, .25]) * tn * k), 1.2), amb=1.2)

TX = []
def rot(txt, t0, t1, y=1450, size=150, c2=(255, 200, 90)): TX.append((txt, t0, t1, y, size, c2))
ORO, ROJO, AZ, VERDE, BL = (255, 200, 90), (255, 120, 60), (120, 200, 255), (140, 255, 150), (225, 230, 255)

# ------------------------------------------------------------ escenas
def e_gancho(img, t):
    img[:] = M.fondo(t, 'espacio', 3, 1.0 + t * .03)
    R = 1500 * math.exp(-t * 1.9) + 150
    tierra(img, 540, 1050 + (R - 150) * .55, R, t)
def e_promesa(img, t):
    u = t - T('quédate'); img[:] = M.fondo(t, 'espacio', 3, 1.08 + u * .01)
    tierra(img, 540, 1050, 150 + u * 3, t)
rot('¿QUÉ TAN LEJOS?', .15, T('quédate') - .05, 1450, 150, ORO)
rot('QUÉDATE\nHASTA EL FINAL', T('quédate'), T('te voy') + .3, 1450, 130, BL)
rot('MÁS LEJOS\nQUE AHORA', T('ahora mismo') + .1, T('para medirlo') - .05, 1450, 140, ORO)

def e_luz(img, t):
    t0 = T('para medirlo'); u = t - t0; img[:] = M.fondo(t, 'espacio', 5, 1.04)
    cx, cy, R = 540, 1000, 330; tierra(img, cx, cy, R, t)
    if t > T('la luz') - .2:
        k = ss(T('la luz') - .2, T('la luz') + .3, t); rate = 7.5 if t > T('siete vueltas') - .3 else 1.2
        ph = (t - T('la luz')) * rate * M.TAU
        n = 40; a = ph - np.arange(n) * .05; inc = .32
        pts = np.stack([cx + np.cos(a) * R * 1.12, cy + np.sin(a) * R * 1.12 * inc - np.cos(a) * 0], 1)
        front = np.sin(a) > -.05
        M.glow_pts(img, pts[front], np.linspace(7, 1, n)[front], np.array([1.2, 1.15, 1.0]) * np.linspace(1.4, .1, n)[front, None] * k, 1.)
rot('LA LUZ', T('la luz') - .05, Tn('300') - .05, 1500, 170, BL)
rot('300.000 KM\nCADA SEGUNDO', Tn('300'), T('siete vueltas') - .05, 1530, 120, ORO)
rot('7,5 VUELTAS\nEN 1 SEGUNDO', T('siete vueltas'), T('imagina') - .05, 1530, 120, ORO)

def e_despegue(img, t):
    t0 = T('imagina'); u = t - t0; img[:] = M.fondo(t, 'espacio', 7, 1.0 + u * .05) * .7
    k = ss(T('ahora') - .5, T('ahora') + .2, t)
    r = np.random.default_rng(4); n = 500; a = r.random(n) * M.TAU; d0 = r.random(n)
    d = (d0 + u * (.08 + k * 1.2)) % 1; rr = d ** 2.2 * 1300; L = (.02 + k * .18) * 1300 * d
    p = np.stack([540 + np.cos(a) * rr, 960 + np.sin(a) * rr], 1); q = np.stack([540 + np.cos(a) * np.maximum(0, rr - L), 960 + np.sin(a) * np.maximum(0, rr - L)], 1)
    M.glow_pts(img, p, 1 + d * 2.5, np.array([.9, .95, 1.1]) * (.3 + d[:, None]), 1., (0.6, 3.), lineas=q)
    tierra(img, 540, 960 + k * 1600 + u * 30, 260 * (1 - k * .6), t)
rot('DESPEGAS', T('imagina') + .4, T('ahora') - .05, 1500, 150, BL)

def e_luna(img, t):
    t0 = T('la luna'); u = t - t0; img[:] = M.fondo(t, 'espacio', 9, 1.03)
    ex, mx, y = 110, 990, 1000; Re = 30
    tierra(img, ex, y, Re, t, luz=(.2, .3, .9)); luna(img, mx, y, 8.2, t, luz=(-.8, .3, .5))
    k = ss(Tn('30') - .6, Tn('30') + 1.2, t)
    for i in range(30):
        ki = ss(i / 30, i / 30 + .06, k)
        if ki > 0: tierra(img, ex + Re * 2 * (i + 1) * (mx - ex - 10) / (Re * 2 * 30), y, Re * .95 * ki, t + i)
    if t > T('tú llegas') - .2:
        v = ss(T('tú llegas') - .2, T('tú llegas') + 1.28, t); px = lerp(ex + 40, mx - 20, v)
        M.glow_pts(img, np.array([[px, y - 60]]), 6, (1.4, 1.35, 1.2), 1.); M.glow_pts(img, np.array([[px - i * 12, y - 60] for i in range(1, 15)]), np.linspace(5, 1, 14), (1., 1., .9), .5)
rot('LA LUNA', T('la luna') + .1, Tn('30') - .3, 1350, 160, BL)
rot('30 TIERRAS', Tn('30') - .1, T('tú llegas') - .05, 1350, 160, AZ)
rot('1,3 SEGUNDOS', T('tú llegas') + .1, T('y el sol') - .05, 1350, 150, ORO)

def e_sol(img, t):
    t0 = T('y el sol'); u = t - t0; img[:] = M.fondo(t, 'calido', 11, 1.03)
    ta = T('apagara'); k = 1 - ss(ta, ta + .4, t)
    sol(img, 540, 900, 340 + u * 6, t, k=max(.04, k))
    if t > ta:
        v = t - ta; r = 380 + v * 260
        if k < .5: M.onda(img, 540, 900, r, 18, (1.3, .9, .5), .9 * math.exp(-v * .3))
    tierra(img, 540, 1700, 90, t, luz=(0, .9, .3))
rot('400× MÁS LEJOS', Tn('400') - .1, T('tardas') - .05, 1500, 130, ORO)
rot('8 MINUTOS', T('tardas'), T('por eso') - .05, 1500, 170, ORO)
rot('NI TE\nENTERARÍAS', T('apagara') + .5, T('neptuno') - .05, 1450, 140, BL)
def e_neptuno(img, t):
    t0 = T('neptuno'); u = t - t0; img[:] = M.fondo(t, 'espacio', 13, 1.03 + u * .02)
    M.esfera(img, 560 - u * 20, 1000, 360 + u * 12, NEP, rotm(t * .1, .3), (-.6, .3, .7), None, 0, ((.4, .6, 1.3), .7))
rot('NEPTUNO', T('neptuno') + .1, Tn('4', T('neptuno')) - .05, 1550, 170, AZ)
rot('4 HORAS', Tn('4', T('neptuno')), T('y aquí') - .05, 1550, 170, ORO)
def e_voyager(img, t):
    t0 = T('y aquí'); u = (t - t0) / (T('pero apenas') - t0)
    img[:] = M.fondo(t, 'espacio', 15, 1.0); M.foto_full(img, 'voyager.jpg', u, zoom=(1.05, 1.25), foco=(.35, .4), oscurece=.45); M.etiqueta(img, 'ILUSTRACIÓN · NASA/JPL')
rot('VOYAGER 1', T('voyager') - .1, Tn('50') - .05, 1450, 160, BL)
rot('50 AÑOS\nVIAJANDO', Tn('50'), T('alcanzas') - .05, 1450, 130, ORO)
rot('TÚ: MENOS\nDE 1 DÍA', T('alcanzas') - .1, T('pero apenas') - .05, 1450, 130, AZ)
def e_casa(img, t):
    t0 = T('pero apenas'); u = t - t0; img[:] = M.fondo(t, 'espacio', 17, 1.0 + u * .08)
    k = ease(u / 2.0); sol(img, 540, 960, lerp(140, 6, k), t)
    for i, (r, c) in enumerate(((.39, (.7, .6, .5)), (.72, (1, .8, .5)), (1, (.4, .6, 1)), (1.52, (1, .5, .3)), (5.2, (1, .8, .6)), (9.5, (1, .9, .6)), (19, (.5, .9, 1)), (30, (.4, .5, 1)))):
        rr = lerp(r * 140, r * 6, k); a = t * .3 / (r ** .5) + i * 1.7
        M.onda(img, 540, 960, rr, 1.5, (.35, .35, .45), .5 * (1 - k * .7)); M.disco(img, 540 + math.cos(a) * rr, 960 + math.sin(a) * rr, max(1.5, 5 * (1 - k)), c)
rot('Y APENAS\nSALES DE CASA', T('pero apenas') + .1, T('la estrella') - .05, 1500, 130, BL)

def e_proxima(img, t):
    t0 = T('la estrella'); u = t - t0; img[:] = M.fondo(t, 'espacio', 19, 1.03)
    sol(img, 540, 950, 300 + u * 3, t, tinte=(1.0, .55, .35))
    if t > T('la voyager tardaría') - .2:
        k = ss(T('la voyager tardaría') - .2, T('la voyager tardaría') + .5, t)
        Pz.texto(img, 'TÚ', 220, 1350, 54, (.7, .9, 1), k); Pz.texto(img, 'VOYAGER', 860, 1350, 54, (1, .8, .5), k)
rot('PRÓXIMA\nCENTAURI', T('la estrella') + .5, Tn('40') - .35, 1500, 130, ROJO)
rot('40 BILLONES\nDE KM', Tn('40'), T('aquí los') - .05, 1500, 130, ORO)
rot('AÑOS LUZ', T('años luz') - .1, T('próxima está') - .05, 1500, 170, BL)
rot('4,2 AÑOS LUZ', T('próxima está') + .2, T('tú tardas') - .05, 1500, 150, ORO)
rot('TÚ: 4 AÑOS', T('tú tardas'), T('la voyager tardaría') - .05, 1500, 150, AZ)
rot('75.000 AÑOS', Tn('75') - .1, T('el centro') - .05, 1500, 150, ROJO)
def e_centro(img, t):
    t0 = T('el centro'); u = (t - t0) / (Tn('andr') - t0)
    M.foto_full(img, 'via_lactea_iss.jpg', u, zoom=(1.0, 1.2), foco=(.5, .35), oscurece=.4); M.etiqueta(img, 'LA VÍA LÁCTEA DESDE LA ISS · NASA')
rot('CENTRO DE\nLA GALAXIA', T('el centro') + .1, Tn('27') - .05, 1450, 130, BL)
rot('27.000\nAÑOS LUZ', Tn('27'), T('la luz que') - .05, 1450, 140, ORO)
rot('AÚN HABÍA\nMAMUTS', T('mamuts') - .3, Tn('andr') - .05, 1450, 140, ORO)
def e_andromeda(img, t):
    t0 = Tn('andr'); u = (t - t0) / (T('y el borde') - t0)
    M.foto_full(img, 'andromeda.jpg', u, zoom=(1.0, 1.3), oscurece=.4); M.etiqueta(img, 'ANDRÓMEDA · NASA/GALEX')
rot('ANDRÓMEDA', Tn('andr') + .1, Tn('2', Tn('andr')) - .05, 1450, 160, AZ)
rot('2,5 MILLONES\nDE AÑOS LUZ', Tn('2', Tn('andr')), T('especie') - .3, 1450, 120, ORO)
rot('NI EXISTÍAMOS', T('especie') - .2, T('y el borde') - .05, 1450, 140, BL)
def e_borde(img, t):
    t0 = T('y el borde'); u = (t - t0) / (T('pero hay') - t0)
    M.foto_full(img, 'campo_profundo.jpg', u, zoom=(1.0, 1.5), oscurece=.35); M.etiqueta(img, 'CADA PUNTO ES UNA GALAXIA · NASA/HUBBLE')
rot('EL BORDE\nDEL UNIVERSO', T('y el borde') + .1, Tn('46') - .05, 1450, 130, BL)
rot('46.000 MILLONES\nDE AÑOS LUZ', Tn('46'), T('pero hay') - .05, 1450, 110, ORO)
def e_estira(img, t):
    t0 = T('pero hay'); u = t - t0; img[:] = M.fondo(t, 'espacio', 21, 1.0) * .5
    s = 1 + max(0, t - T('el espacio')) * .09
    g = np.zeros((H, W, 3), np.float32); step = 150 * s
    for i in range(-8, 9):
        x = 540 + i * step; y = 960 + i * step
        cv2.line(g, (int(x), 0), (int(x), H), (.12, .16, .3), 2, cv2.LINE_AA); cv2.line(g, (0, int(y)), (W, int(y)), (.12, .16, .3), 2, cv2.LINE_AA)
    img += g
    r = np.random.default_rng(8)
    for i in range(-3, 4):
        for j in range(-6, 7):
            gx, gy = 540 + (i + r.random() * .5) * step * 1.6, 960 + (j + r.random() * .5) * step * 1.1
            if -60 < gx < W + 60 and -60 < gy < H + 60:
                c = np.array([1.0, .9, .75]) if r.random() > .3 else np.array([.75, .85, 1.1])
                M.destello(img, gx, gy, 14 + r.random() * 10, tuple(c), .45)
    if t > T('y tú', 100) - .3:
        k = ss(T('y tú', 100) - .3, T('y tú', 100) + .3, t); px = 540 + (t - T('y tú', 100)) * 35
        M.glow_pts(img, np.array([[px, 960]]), 7, (1.5, 1.45, 1.3), k)
rot('EL ESPACIO\nSE ESTIRA', T('el espacio') + .3, T('en cada segundo') + .6, 1500, 130, AZ)
rot('1 MILLÓN DE KM\nCADA SEGUNDO', T('millón') - .2, T('y tú', 100) - .05, 1500, 110, ROJO)
rot('TÚ: 300.000', T('y tú', 100) + .3, T('así que', 100) - .05, 1500, 140, ORO)
rot('NUNCA\nLLEGARÍAS', T('nunca') - .1, T('te acuerdas') - .05, 1500, 150, ROJO)
def e_promesa2(img, t):
    t0 = T('te acuerdas'); u = t - t0; img[:] = M.fondo(t, 'espacio', 23, 1.0 + u * .02)
    tierra(img, 540, 1650, 130, t)
rot('MÁS LEJOS QUE\nAL EMPEZAR', T('ahora mismo', 100) + .1, T('y con tanta') - .05, 1450, 120, ORO)
def e_solos(img, t):
    t0 = T('y con tanta'); u = (t - t0) / (T('porque la pregunta') - t0)
    M.foto_full(img, 'punto_azul.jpg', u, zoom=(1.0, 1.15), foco=(.45, .5), oscurece=.35); M.etiqueta(img, 'LA TIERRA DESDE 6.000 MILLONES DE KM · NASA VOYAGER')
    if t > T('compártelo') - .2: Pz.boton(img, 540, 1250, 'COMPÁRTELO', t, col=(.1, .45, .95), k=ease((t - T('compártelo') + .2) / .3))
rot('¿ESTAMOS\nSOLOS?', T('estamos solos') - .5, T('te leo') + .4, 1500, 150, ORO)
rot('COMENTA', T('te leo') + .4, T('compártelo') - .05, 1500, 170, ORO)
rot('¿QUÉ TAN LEJOS?', T('qué tan', 120) + .1, D, 1450, 150, ORO)

def e_cronometro(img, t):
    """cronómetro grande: cuánto llevas viendo"""
    t0 = T('te acuerdas'); k = ss(t0, t0 + .4, t)
    e_promesa2(img, t)
    s = int(t); txt = f'{s // 60}:{s % 60:02d}'
    M.pega(img, M.rotulo(txt, 230, (255, 255, 255), (150, 210, 255)), 540, 950, 1., k)

SC = [(0, e_gancho), (T('quédate'), e_promesa), (T('para medirlo'), e_luz), (T('imagina'), e_despegue), (T('la luna'), e_luna),
      (T('y el sol'), e_sol), (T('neptuno'), e_neptuno), (T('y aquí'), e_voyager), (T('pero apenas'), e_casa), (T('la estrella'), e_proxima),
      (T('el centro'), e_centro), (Tn('andr'), e_andromeda), (T('y el borde'), e_borde), (T('pero hay'), e_estira),
      (T('te acuerdas'), e_cronometro), (T('y con tanta'), e_solos), (T('porque la pregunta'), None)]
SC = [(max(0, a - .12) if i else 0, f) for i, (a, f) in enumerate(SC)]
CORTES = [a for a, _ in SC[1:]]
def e_vuelta(img, t):
    t0 = SC[-1][0]; u = (t - t0) / (D - t0); img[:] = M.fondo(t, 'espacio', 3, 1.0 + t * .0)
    R = 150 + 1500 * u ** 2.2
    tierra(img, 540, 1050 + (R - 150) * .55, R, t)
SC[-1] = (SC[-1][0], e_vuelta)

def chrono(img, t):
    """cronómetro pequeño de la promesa (se queda todo el video)"""
    if t < T('quédate') + .5 or t > T('te acuerdas'): return
    k = ss(T('quédate') + .5, T('quédate') + .9, t); s = int(t)
    Pz.texto(img, f'{s // 60}:{s % 60:02d}', 980, 470, 40, (.8, .9, 1), k * .85)

def cuadro(t):
    i = max(k for k, (a, _) in enumerate(SC) if a <= t)
    img = np.zeros((H, W, 3), np.float32); SC[i][1](img, t)
    img = M.acabado(img, t)
    d = min([abs(t - c) for c in CORTES] + [9])
    if d < .1: img = M.latigo(img, (1 - d / .1) * .75, 0 if i % 2 else 90)
    for txt, a, b, y, s, c2 in TX: M.rotulo_anim(img, txt, 540, y, t, a, b, s, c2)
    chrono(img, t); M.subtitulo(img, V.G, t, 300); M.pie(img)
    return M.grano(img, t)

if __name__ == '__main__':
    import time
    os.makedirs('build/f', exist_ok=True)
    if sys.argv[1] == 'render':
        a, b, p, r = map(int, sys.argv[2:6])
        for n in range(a, b):
            if n % p != r: continue
            q = f'build/f/{n:05d}.jpg'
            if not os.path.exists(q): cv2.imwrite(q + '.t.jpg', (cuadro(n / FPS)[..., ::-1] * 255).astype(np.uint8), [1, 93]); os.replace(q + '.t.jpg', q)
    else:
        for x in sys.argv[1:]:
            a = time.time(); im = cuadro(float(x)); cv2.imwrite(f'build/p_{float(x):06.2f}.jpg', cv2.resize((im[..., ::-1] * 255).astype(np.uint8), (540, 960)), [1, 88]); print(x, round(time.time() - a, 2), flush=True)
