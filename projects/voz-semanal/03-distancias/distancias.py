"""Serie con voz 03 — «¿Qué tan lejos estamos de todo?». 9:16, voz de ElevenLabs (voz/voz.wav).
python3 distancias.py T [T …]                  -> build/p_T.jpg
python3 distancias.py render ini fin paso resto -> build/f2/NNNNN.jpg"""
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
MER, VEN, MAR, JUPT, SATT, URAT = tex('2k_mercury.jpg'), tex('2k_venus_atmosphere.jpg'), tex('2k_mars.jpg'), tex('2k_jupiter.jpg'), tex('2k_saturn.jpg'), tex('2k_uranus.jpg')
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

# ------------------------------------------------------------ escenas (estilo de la referencia: 3D + rutas con la luz viajando)
PLAN = [(.39, MER, 7), (.72, VEN, 11), (1.0, None, 12), (1.52, MAR, 9), (2.6, JUPT, 26), (3.6, SATT, 22), (4.6, URAT, 16), (5.6, NEP, 16)]
def sistema(img, t, cx, cy, S, inc=.42, Rs=55, k=1., etiquetas=(), hasta=8, sin_tierra=False):
    """sistema solar 3D: órbitas inclinadas, planetas como esferas que giran; devuelve posiciones"""
    g = np.zeros((H, W, 3), np.float32); pos = []
    for i, (r, tx, rad) in enumerate(PLAN[:hasta]):
        cv2.ellipse(g, (int(cx), int(cy)), (int(r * S), int(r * S * inc)), 0, 0, 360, (.45, .55, .85), 2, cv2.LINE_AA)
        a = t * .5 / r ** 1.2 + i * 2.1; pos.append((cx + math.cos(a) * r * S, cy + math.sin(a) * r * S * inc, rad * S / 100, tx, math.sin(a)))
    img += g * .45 * k
    if sin_tierra: pos = [p for p in pos if p[3] is not None]
    det = [p for p in pos if p[4] < 0]; dl = [p for p in pos if p[4] >= 0]
    for p in det: planeta(img, p, t)
    sol(img, cx, cy, Rs * S / 100, t, k=k)
    for p in dl: planeta(img, p, t)
    return pos
def planeta(img, p, t):
    x, y, r, tx, _ = p; r = max(r, 3)
    if tx is None: tierra(img, x, y, r, t)
    else: M.esfera(img, x, y, r, tx, rotm(t * .2, .2), (-(x - 540) / 600, .2, .7), atm=((.8, .8, 1), .2))
def ruta(img, p0, p1, t, ta, dur, col=(1.4, 1.35, 1.2), k=1., tag0=None, tag1=None, off1=60):
    """línea punteada entre dos puntos y la luz que la recorre (sale en ta, llega en ta+dur)"""
    g = np.zeros((H, W, 3), np.float32); L = math.dist(p0, p1); n = int(L / 22)
    for i in range(n):
        q0 = np.array(p0) + (np.array(p1) - p0) * (i / n); q1 = np.array(p0) + (np.array(p1) - p0) * ((i + .55) / n)
        cv2.line(g, tuple(q0.astype(int)), tuple(q1.astype(int)), (.85, .85, 1), 2, cv2.LINE_AA)
    img += g * .5 * k
    if t > ta:
        v = min(1, (t - ta) / dur); q = np.array(p0) + (np.array(p1) - p0) * v
        tr = np.array([np.array(p0) + (np.array(p1) - p0) * max(0, v - j * .012) for j in range(1, 16)])
        M.glow_pts(img, tr, np.linspace(6, 1, 15), np.array(col) * .55, k)
        M.glow_pts(img, q[None], 9, col, k * 1.3); M.destello(img, q[0], q[1], 40, col, .35 * k)
    if tag0: Pz.texto(img, tag0, p0[0], p0[1] + 52, 34, (1, .95, .8), k)
    if tag1: Pz.texto(img, tag1, p1[0], p1[1] - off1, 34 if off1 < 100 else 44, (1, .95, .8), k)
def numero(img, txt, sub, x, y, k, size=150):
    if k <= 0: return
    M.pega(img, M.rotulo(txt, size, (255, 255, 255), ORO), x, y, M.pop(k) if k < 1 else 1., min(1, k * 3))
    Pz.texto(img, sub, x, y + size * .62, 40, (1, 1, 1), min(1, k * 3))

def e_gancho(img, t):
    img[:] = M.fondo(t, 'espacio', 3, 1.0 + t * .02)
    sistema(img, t * 1.5, 540, 960, 150 - t * 8, inc=.45 - t * .02)
def e_promesa(img, t):
    u = t - T('quédate'); img[:] = M.fondo(t, 'espacio', 3, 1.05 + u * .01)
    z = ease(u / 1.6); sistema(img, t * 1.5, 540, 960, lerp(130, 600, z), inc=.4, k=(1 - z) ** 2, sin_tierra=True)
    tierra(img, 540, 960, lerp(30, 330, z) + u * 4, t)
rot('¿QUÉ TAN LEJOS?', .15, T('quédate') - .05, 1450, 150, ORO)
rot('QUÉDATE\nHASTA EL FINAL', T('quédate'), T('te voy') + .3, 1450, 130, BL)
rot('MÁS LEJOS\nQUE AHORA', T('ahora mismo') + .1, T('para medirlo') - .05, 1450, 140, ORO)

def e_luz(img, t):
    t0 = T('para medirlo'); u = t - t0; img[:] = M.fondo(t, 'calido', 5, 1.04)
    tv = T('siete vueltas') - .3
    if t < tv:     # el Sol suelta un rayo de luz
        sol(img, 760, 700, 380 + u * 6, t)
        if t > T('la luz') - .3:
            v = ((t - T('la luz') + .3) * .7) % 1
            q0 = np.array([700., 760.]); q1 = np.array([-100., 1500.]); p = q0 + (q1 - q0) * v
            tr = np.array([q0 + (q1 - q0) * max(0, v - j * .01) for j in range(1, 30)])
            M.glow_pts(img, tr, np.linspace(14, 2, 29), (1.4, 1.2, .8), 1.); M.destello(img, p[0], p[1], 120, (1.4, 1.2, .9), .8)
    else:          # la luz da 7,5 vueltas a la Tierra en un segundo
        w = t - tv; img[:] = M.fondo(t, 'espacio', 5, 1.04)
        cx, cy, R = 540, 900, 300; tierra(img, cx, cy, R, t)
        ph = min(w, 1.6) / 1.6 * 7.5 * M.TAU; a = ph - np.arange(30) * .06
        pts = np.stack([cx + np.cos(a) * R * 1.18, cy + np.sin(a) * R * 1.18 * .25], 1)
        M.glow_pts(img, pts, np.linspace(9, 1, 30), np.array([1.4, 1.35, 1.2]) * np.linspace(1.3, .1, 30)[:, None], 1.)
        kk = ss(0, .3, w); vv = min(7.5, w / 1.6 * 7.5); ss_ = min(1.0, w / 1.6)
        numero(img, f'{vv:.1f}'.replace('.', ','), 'vueltas', 290, 1360, kk, 180); numero(img, f'{ss_:.2f}'.replace('.', ','), 'segundo', 760, 1360, kk, 180)
rot('LA LUZ', T('la luz') - .05, Tn('300') - .05, 1500, 170, BL)
rot('300.000 KM\nCADA SEGUNDO', Tn('300'), T('siete vueltas') - .9, 1530, 120, ORO)

def e_despegue(img, t):
    t0 = T('imagina'); u = t - t0; img[:] = M.fondo(t, 'espacio', 7, 1.0 + u * .05, k=.7)
    k = ss(T('ahora') - .5, T('ahora') + .2, t)
    img[:] = img * (1 - .55 * k)
    r = np.random.default_rng(4); n = 1000; a = r.random(n) * M.TAU; d0 = r.random(n); tint = r.random(n)
    vel = .06 + k * 1.1; d = (d0 + u * vel) % 1; rr = 40 + d ** 2.4 * 1500; L = (.01 + k * .16) * 1500 * d ** 1.2
    g = np.zeros((H * 2 // 2, W, 3), np.float32)
    for i in range(n):
        x1, y1 = 540 + math.cos(a[i]) * rr[i], 960 + math.sin(a[i]) * rr[i]; x0, y0 = 540 + math.cos(a[i]) * max(30, rr[i] - L[i]), 960 + math.sin(a[i]) * max(30, rr[i] - L[i])
        v = (.25 + d[i] * .9); c = (v * (.85 + .3 * tint[i]), v * .95, v * (1.15 - .2 * tint[i]))
        cv2.line(g, (int(x0 * 8), int(y0 * 8)), (int(x1 * 8), int(y1 * 8)), c, 1 + int(d[i] * 2.2), cv2.LINE_AA, 3)
    img += g * (.55 + .5 * k) + cv2.GaussianBlur(g, (0, 0), 5) * .9 * k
    yy, xx = np.ogrid[:H, :W]; rc = np.hypot(xx - 540, yy - 960)
    img += (np.exp(-rc / 90) * (.25 + .9 * k))[..., None] * np.array([.75, .85, 1.1], np.float32)       # el punto de fuga brilla
    img += (np.exp(-((rc - 520) / 260) ** 2) * .10 * k)[..., None] * np.array([.3, .5, 1.0], np.float32)  # túnel azulado
rot('DESPEGAS', T('imagina') + .4, T('ahora') - .05, 1500, 150, BL)

def e_luna(img, t):
    """primero la Luna grande; luego se aleja y 30 Tierras en fila llenan el hueco; la luz lo cruza"""
    t0 = T('la luna'); u = t - t0; img[:] = M.fondo(t, 'espacio', 9, 1.03 + u * .01)
    E = np.array([200., 1240.]); Mo = np.array([840., 620.])
    k = ease(ss(Tn('30') - .7, Tn('30') + .3, t))            # 0: Luna de cerca · 1: vista de la fila
    Rm = lerp(270, 46, k); mp = np.array([540., 880.]) * (1 - k) + Mo * k
    Re = 90 * k
    if k > .01: tierra(img, E[0] - 200 * (1 - k), E[1] + 200 * (1 - k), Re, t, luz=(.6, -.4, .7))
    # 30 Tierras: tamaños en perspectiva, una pegada a la otra hasta la Luna
    n = 30; r = 34 * (.42 ** (np.arange(n) / (n - 1)))
    p0 = E + (Mo - E) / np.linalg.norm(Mo - E) * Re; L = np.linalg.norm(Mo - E) - Re - 46
    sc = L / (2 * r.sum()); r = r * sc; cen = np.cumsum(2 * r) - r
    kr = ss(Tn('30') - .2, Tn('30') + 1.6, t)
    for i in range(n - 1, -1, -1):
        ki = ss(i / n * .9, i / n * .9 + .1, kr)
        if ki <= 0: continue
        p = p0 + (Mo - E) / np.linalg.norm(Mo - E) * cen[i]; tierra(img, p[0], p[1], r[i] * 1.9 * ki, t + i * .7, luz=(.6, -.4, .7))
    luna(img, mp[0], mp[1], Rm, t, luz=(-.5, .4, .75))
    Pz.texto(img, 'Luna', mp[0], mp[1] + Rm + 40, 40, (1, 1, 1), k); Pz.texto(img, 'Tierra', E[0], E[1] + 110, 40, (1, 1, 1), k)
    if t > T('tú llegas') - .3: ruta(img, tuple(p0), tuple(Mo), t, T('tú llegas') - .1, 1.3, k=ss(T('tú llegas') - .3, T('tú llegas'), t))
rot('LA LUNA', T('la luna') + .1, Tn('30') - .3, 1450, 160, BL)
rot('30 TIERRAS\nEN FILA', Tn('30') - .1, T('tú llegas') - .05, 1450, 140, AZ)
rot('1,3 SEGUNDOS', T('tú llegas') + .1, T('y el sol') - .05, 1450, 150, ORO)

def e_sol(img, t):
    t0 = T('y el sol'); u = t - t0; img[:] = M.fondo(t, 'espacio', 11, 1.03)
    E = (220., 1300.); S_ = (790., 600.)
    ta = T('apagara'); k = 1 - ss(ta, ta + .4, t)
    sol(img, S_[0], S_[1], 170 + u * 2, t, k=max(.05, k))
    tierra(img, E[0], E[1], 70, t, luz=(.7, -.5, .5)); luna(img, E[0] + 110, E[1] - 30, 19, t, luz=(.7, -.5, .5))
    ruta(img, S_, E, t, T('tardas') - .2, 1.6, col=(1.4, 1.2, .8), tag0=None, tag1=None)
    if t > ta:     # el Sol se apaga, pero su última luz sigue viajando
        v = min(1, (t - ta) / 2.6); q = np.array(S_) + (np.array(E) - S_) * v
        M.onda(img, S_[0], S_[1], 60 + v * 1050, 10, (1.3, 1.0, .6), .8 * (1 - v * .6))
    Pz.texto(img, 'Tierra', E[0], E[1] + 105, 36, (1, 1, 1)); Pz.texto(img, 'Sol', S_[0], S_[1] + 220, 36, (1, .9, .6))
rot('400× MÁS LEJOS', Tn('400') - .1, T('tardas') - .05, 1500, 130, ORO)
rot('8 MINUTOS', T('tardas'), T('por eso') - .05, 1500, 170, ORO)
rot('NI TE\nENTERARÍAS', T('apagara') + .5, T('neptuno') - .05, 1450, 140, BL)

def e_neptuno(img, t):
    t0 = T('neptuno'); u = t - t0; img[:] = M.fondo(t, 'espacio', 13, 1.03 + u * .02)
    S = 88; cx, cy = 540, 960
    pos = sistema(img, t * .8, cx, cy, S, inc=.5, Rs=45)
    v = ss(t0 + .2, Tn('4', t0) + .6, t); r = v * 5.6 * S
    M.onda(img, cx, cy, r, 6, (1.3, 1.2, .9), .9 * (1 - ss(.95, 1, v)), aspecto=.5)
    x, y = pos[-1][:2]; M.onda(img, x, y, 34, 4, (.5, .8, 1.4), ss(t0, t0 + .4, t))
    Pz.texto(img, 'Neptuno', x, y - 58, 36, (.7, .85, 1))
rot('NEPTUNO', T('neptuno') + .1, Tn('4', T('neptuno')) - .05, 1500, 170, AZ)
rot('4 HORAS', Tn('4', T('neptuno')), T('y aquí') - .05, 1500, 170, ORO)
def e_voyager(img, t):
    t0 = T('y aquí'); u = (t - t0) / (T('pero apenas') - t0)
    img[:] = M.fondo(t, 'espacio', 15, 1.0); M.foto_full(img, 'voyager.jpg', u, zoom=(1.05, 1.25), foco=(.35, .4), oscurece=.45); None
rot('VOYAGER 1', T('voyager') - .1, Tn('50') - .05, 1450, 160, BL)
rot('50 AÑOS\nVIAJANDO', Tn('50'), T('alcanzas') - .05, 1450, 130, ORO)
rot('TÚ: MENOS\nDE 1 DÍA', T('alcanzas') - .1, T('pero apenas') - .05, 1450, 130, AZ)
def e_casa(img, t):
    t0 = T('pero apenas'); u = t - t0; img[:] = M.fondo(t, 'espacio', 17, 1.0 + u * .04)
    k = ease(u / 2.0); sistema(img, t * .8, 540, 960, lerp(80, 6, k), inc=.5, Rs=lerp(45, 300, k), k=1 - k * .5)
    M.onda(img, 540, 960, lerp(500, 40, k), 3, (1, .9, .6), .7 * k)
    Pz.texto(img, 'Nuestra casa', 540, 1030, 40, (1, .95, .8), ss(.5, 1, k))
rot('Y APENAS\nSALES DE CASA', T('pero apenas') + .1, T('la estrella') - .05, 1500, 130, BL)

def e_proxima(img, t):
    t0 = T('la estrella'); u = t - t0; img[:] = M.fondo(t, 'espacio', 19, 1.03 + u * .005)
    zc = 1 + .05 * ss(0, 8, u); A = (230., 1290.); B = (790., 800.)
    sol(img, A[0], A[1], 34 * zc, t); M.destello(img, A[0], A[1], 160, (1.3, 1.1, .8), .5)
    sol(img, B[0], B[1], (135 + u * .8) * zc, t, tinte=(1.0, .50, .30)); M.destello(img, B[0], B[1], 380, (1.4, .55, .3), .35)
    ruta(img, A, B, t, T('tú tardas') - .1, 1.8, tag0='Nuestra casa (el Sol)', tag1='Próxima Centauri', off1=200)
    if t > T('la voyager tardaría') - .2:     # la Voyager: apenas se ha movido
        kv = ss(T('la voyager tardaría') - .2, T('la voyager tardaría') + .3, t); q = np.array(A) + (np.array(B) - A) * .02
        M.glow_pts(img, q[None], 5, (1, .7, .4), kv); Pz.texto(img, 'Voyager', q[0] + 95, q[1] + 10, 32, (1, .8, .5), kv)
rot('PRÓXIMA\nCENTAURI', T('la estrella') + .5, Tn('40') - .35, 1500, 130, ROJO)
rot('40 BILLONES\nDE KM', Tn('40'), T('aquí los') - .05, 1500, 130, ORO)
rot('AÑOS LUZ', T('años luz') - .1, T('próxima está') - .05, 1500, 170, BL)
rot('4,2 AÑOS LUZ', T('próxima está') + .2, T('tú tardas') - .05, 1500, 150, ORO)
rot('TÚ: 4 AÑOS', T('tú tardas'), T('la voyager tardaría') - .05, 1500, 150, AZ)
rot('75.000 AÑOS', Tn('75') - .1, T('el centro') - .05, 1500, 150, ROJO)

def e_centro(img, t):
    t0 = T('el centro'); u = t - t0; img[:] = M.fondo(t, 'espacio', 21, 1.0)
    GZ = 1000 + u * 6; cx, cy = 540, 900
    M.tarjeta(img, 'galaxia.jpg', cx, cy, int(GZ), int(GZ), .0, borde=(0, 0, 0), alpha=1., radio=0, rot=-u * 1.5) if False else None
    F = M.foto('galaxia.jpg'); s = GZ / F.shape[1]
    Mx = cv2.getRotationMatrix2D((F.shape[1] / 2, F.shape[0] / 2), -u * 1.2, s); Mx[0, 2] += cx - F.shape[1] / 2; Mx[1, 2] += cy - F.shape[0] / 2
    gal = cv2.warpAffine(F, Mx, (W, H)); img += gal * 1.0
    a = math.radians(90 + u * 1.2); here = (cx + math.cos(a) * GZ * .245, cy + math.sin(a) * GZ * .245)
    ruta(img, here, (cx, cy), t, Tn('27') + .1, 2.0, tag0='Estamos aquí', tag1=None)
    M.onda(img, here[0], here[1], 22, 3, (.6, .9, 1.4), 1.); Pz.texto(img, 'El centro', cx, cy - 70, 36, (1, .95, .8), ss(t0 + .5, t0 + 1, t))
    None
rot('CENTRO DE\nLA GALAXIA', T('el centro') + .1, Tn('27') - .05, 1500, 130, BL)
rot('27.000\nAÑOS LUZ', Tn('27'), T('la luz que') - .05, 1500, 140, ORO)
rot('AÚN HABÍA\nMAMUTS', T('mamuts') - .3, Tn('andr') - .05, 1500, 140, ORO)
def e_andromeda(img, t):
    t0 = Tn('andr'); u = (t - t0) / (T('y el borde') - t0)
    M.foto_full(img, 'andromeda.jpg', u, zoom=(1.0, 1.3), oscurece=.4); M.etiqueta(img, 'ANDRÓMEDA · FOTO REAL NASA/GALEX')
rot('ANDRÓMEDA', Tn('andr') + .1, Tn('2', Tn('andr')) - .05, 1450, 160, AZ)
rot('2,5 MILLONES\nDE AÑOS LUZ', Tn('2', Tn('andr')), T('especie') - .3, 1450, 120, ORO)
rot('NI EXISTÍAMOS', T('especie') - .2, T('y el borde') - .05, 1450, 140, BL)
def e_borde(img, t):
    t0 = T('y el borde'); u = (t - t0) / (T('pero hay') - t0)
    M.foto_full(img, 'webb_campo.jpg', u, zoom=(1.0, 1.35), foco=(.5, .5), oscurece=.30); M.etiqueta(img, 'CADA PUNTO ES UNA GALAXIA · NASA/JAMES WEBB')
rot('EL BORDE\nDEL UNIVERSO', T('y el borde') + .1, Tn('46') - .05, 1450, 130, BL)
rot('46.000 MILLONES\nDE AÑOS LUZ', Tn('46'), T('pero hay') - .05, 1450, 110, ORO)
def e_estira(img, t):
    t0 = T('pero hay'); u = t - t0; img[:] = M.fondo(t, 'espacio', 23, 1.0, k=.55)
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
    if t > T('y tú', 100) - .3:      # la luz persigue el borde y se queda atrás
        k = ss(T('y tú', 100) - .3, T('y tú', 100) + .3, t); v = t - T('y tú', 100)
        A = (240., 1250.); B = (800. + v * 40, 720. - v * 25)
        ruta(img, A, B, t, T('y tú', 100), 9., k=k, tag0='Tú', tag1='El borde')
rot('EL ESPACIO\nSE ESTIRA', T('el espacio') + .3, T('en cada segundo') + .6, 1500, 130, AZ)
rot('1 MILLÓN DE KM\nCADA SEGUNDO', T('millón') - .2, T('y tú', 100) - .05, 1500, 110, ROJO)
rot('TÚ: 300.000', T('y tú', 100) + .3, T('así que', 100) - .05, 1500, 140, ORO)
rot('NUNCA\nLLEGARÍAS', T('nunca') - .1, T('te acuerdas') - .05, 1500, 150, ROJO)
def e_promesa2(img, t):
    t0 = T('te acuerdas'); u = t - t0; img[:] = M.fondo(t, 'espacio', 3, 1.0 + u * .02)
    tierra(img, 540, 930, 240 + u * 6, t)
rot('¿TE ACUERDAS?', T('te acuerdas') + .1, T('ahora mismo', 100) - .05, 1500, 150, BL)
rot('MÁS LEJOS QUE\nAL EMPEZAR', T('ahora mismo', 100) + .1, T('y con tanta') - .05, 1450, 120, ORO)
def e_solos(img, t):
    t0 = T('y con tanta'); u = (t - t0) / (T('porque la pregunta') - t0)
    fo = (1141 / 1899, 986 / 1920); zz = (1.0, 1.7)
    M.foto_full(img, 'punto_azul.jpg', u, zoom=zz, foco=fo, oscurece=.35); M.etiqueta(img, 'LA TIERRA DESDE 6.000 MILLONES DE KM · NASA')
    F = M.foto('punto_azul.jpg'); fh, fw = F.shape[:2]; z = lerp(zz[0], zz[1], ease(u) * .5 + u * .5); s_ = max(W / fw, H / fh) * z; cw, ch = W / s_, H / s_
    x0 = np.clip(fo[0] * fw - cw / 2, 0, max(0, fw - cw)); y0 = np.clip(fo[1] * fh - ch / 2, 0, max(0, fh - ch)); ex, ey = (1141 - x0) * s_, (986 - y0) * s_
    ke = ss(.12, .3, u); pul = 1 + .06 * math.sin(t * 5)
    g = np.zeros((H, W, 3), np.float32); cv2.circle(g, (int(ex * 8), int(ey * 8)), int(70 * pul * 8), (.55, .8, 1.2), 3, cv2.LINE_AA, 3)
    img += (g + cv2.GaussianBlur(g, (0, 0), 8) * 1.5) * ke
    M.glow_pts(img, np.array([[ex, ey]]), 5, (.7, .9, 1.4), ke)
    Pz.texto(img, 'LA TIERRA', ex, ey + 115, 44, (.7, .88, 1), ke); Pz.texto(img, 'todos estamos aquí', ex, ey + 160, 30, (.85, .9, 1), ke * .9)
rot('¿ESTAMOS\nSOLOS?', T('estamos solos') - .5, T('te leo') + .4, 1500, 150, ORO)
rot('COMENTA', T('te leo') + .4, T('compártelo') - .05, 1500, 170, ORO)
rot('¿QUÉ TAN LEJOS?', T('qué tan', 120) + .1, D, 1450, 150, ORO)

SC = [(0, e_gancho), (T('quédate'), e_promesa), (T('para medirlo'), e_luz), (T('imagina'), e_despegue), (T('la luna'), e_luna),
      (T('y el sol'), e_sol), (T('neptuno'), e_neptuno), (T('y aquí'), e_voyager), (T('pero apenas'), e_casa), (T('la estrella'), e_proxima),
      (T('el centro'), e_centro), (Tn('andr'), e_andromeda), (T('y el borde'), e_borde), (T('pero hay'), e_estira),
      (T('te acuerdas'), e_promesa2), (T('y con tanta'), e_solos), (T('porque la pregunta'), None)]
SC = [(max(0, a - .12) if i else 0, f) for i, (a, f) in enumerate(SC)]
CORTES = [a for a, _ in SC[1:]]
def e_vuelta(img, t):
    """vuelve al principio: el sistema solar se acerca hasta la Tierra (enlaza con el inicio)"""
    t0 = SC[-1][0]; u = (t - t0) / (D - t0); img[:] = M.fondo(t, 'espacio', 3, 1.0)
    sistema(img, t * 1.5, 540, 960, lerp(60, 150, ease(u)), inc=.45)
SC[-1] = (SC[-1][0], e_vuelta)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'comun')); import cierres as CI
CIERRE, T_CI = 'guardar', T('compártelo') - .25
SIN_ENC = {e_voyager, e_andromeda, e_borde, e_solos}

def cuadro(t):
    i = max(k for k, (a, _) in enumerate(SC) if a <= t)
    img = np.zeros((H, W, 3), np.float32)
    enc = SC[i][1] not in SIN_ENC; M.ENC['on'] = enc; M.ENC['last'] = None
    SC[i][1](img, t); M.ENC['on'] = False
    if enc: img = M.encuadre(img)
    img = M.acabado(img, t)
    d = min([abs(t - c) for c in CORTES] + [9])
    if d < .1: img = M.latigo(img, (1 - d / .1) * .75, 0 if i % 2 else 90)
    for txt, a, b, y, s, c2 in TX: M.rotulo_clave(img, txt, t, a, b, s, c2)   # más arriba y más pequeño: lejos de los textos de la app
    if t < T_CI: M.subtitulo(img, V.G, t, 300)
    M.pie(img); img = M.grano(img, t)
    if t >= T_CI:   # cierre rotativo (projects/comun/cierres.py)
        from PIL import Image as _I
        im = _I.fromarray((np.clip(img, 0, 1) * 255 + .5).astype(np.uint8)).convert('RGBA'); CI.aplicar(im, t, CIERRE, T_CI, cy=1275)
        img = np.asarray(im.convert('RGB')).astype(np.float32) / 255
    return img

if __name__ == '__main__':
    import time
    os.makedirs('build/f', exist_ok=True)
    if sys.argv[1] == 'render':
        a, b, p, r = map(int, sys.argv[2:6])
        for n in range(a, b):
            if n % p != r: continue
            q = f'build/f2/{n:05d}.jpg'
            if not os.path.exists(q): cv2.imwrite(q + '.t.jpg', (cuadro(n / FPS)[..., ::-1] * 255).astype(np.uint8), [1, 93]); os.replace(q + '.t.jpg', q)
    else:
        for x in sys.argv[1:]:
            a = time.time(); im = cuadro(float(x)); cv2.imwrite(f'build/p_{float(x):06.2f}.jpg', cv2.resize((im[..., ::-1] * 255).astype(np.uint8), (540, 960)), [1, 88]); print(x, round(time.time() - a, 2), flush=True)
