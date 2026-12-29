"""Serie con voz 01 — «La Luna es la cicatriz de un choque». 9:16, voz de ElevenLabs (voz/voz.wav).
python3 luna.py T [T …]                  -> build/p_T.jpg
python3 luna.py render ini fin paso resto -> build/f/NNNNN.jpg"""
import sys, os, math, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0, HERE + '/../comun')
import motor as M, piezas as Pz
from motor import W, H, FPS, ss, ease, lerp, rotm, tex
V = M.Voz('voz/words.json', {'tea': 'Theia', 'luna': 'Luna', 'sol': 'Sol', 'apolo': 'Apolo', 'tierra': 'Tierra'})
V.w = [w for w in V.w if w['a'] < 175.9]; V.G = M.grupos(V.w)
D = 177.4
T = lambda p, d=0.: V.t(p, d)

# ------------------------------------------------------------ materiales
LA, LE = M.tex_lava(1)
TA, TE = M.tex_lava(5, .74, (.30, .22, .17))            # Theia: roca morada con pocas grietas
DAY = tex('2k_earth_daymap.jpg'); NUB = tex('2k_earth_clouds.jpg'); NIG = tex('2k_earth_night.jpg') if os.path.exists(M.C + '/2k_earth_night.jpg') else tex('2k_earth_nightmap.jpg')
LUNA = tex('2k_moon.jpg'); MARS = tex('2k_mars.jpg'); SOL = tex('2k_sun.jpg'); JUP = tex('2k_jupiter.jpg')
CORTEZA = (LA * .9 + np.array([.05, .05, .055], np.float32)).astype(np.float32)
def tierra_mat(k_frio, k_agua):
    """0: lava; k_frio 1: corteza oscura; k_agua 1: océanos actuales"""
    alb = LA * (1 - k_frio) + CORTEZA * k_frio
    alb = alb * (1 - k_agua) + DAY * k_agua
    return alb, LE * (1 - k_frio) ** 1.5
AZUL = ((.35, .6, 1.2), .9); FUEGO = ((1.0, .45, .12), .8)

def tierra(img, cx, cy, R, t, k_frio=0., k_agua=0., luz=(-.55, .4, .7), giro=.08, pitch=.38, atm=None, nubes=None, emis_k=1.):
    alb, em = tierra_mat(k_frio, k_agua)
    if atm is None: atm = (tuple(np.array(FUEGO[0]) * (1 - k_agua) + np.array(AZUL[0]) * k_agua), .8)
    M.esfera(img, cx, cy, R, alb, rotm(1.2 + t * giro, pitch), luz, em if k_frio < 1 else None, emis_k, atm,
             nubes=NUB * k_agua if (nubes or k_agua > .5) else None, nubes_rot=rotm(1.2 + t * giro * 1.15, pitch))

def theia(img, cx, cy, R, t, luz=(-.55, .4, .7), k=1.):
    M.esfera(img, cx, cy, R, TA, rotm(2 + t * .2, -.3), luz, TE, .5 * k, ((1.0, .5, .25), .6))

def luna(img, cx, cy, R, t, luz=(-.55, .4, .7), emis=0., atm=None):
    M.esfera(img, cx, cy, R, LUNA, rotm(.6 + t * .05, .1), luz, LE if emis else None, emis, atm, amb=.035)

def sol(img, cx, cy, R, t, k=1.):
    M.destello(img, cx, cy, R * 1.4, (1.3, .8, .4), .6 * k)
    M.esfera(img, cx, cy, R, SOL * 1.6, rotm(t * .05, .2), (0, 0, 1), None, 0, ((1.3, .7, .25), 1.2), amb=1.2)

# ------------------------------------------------------------ rótulos (todos después del acabado)
TX = []
def rot(txt, t0, t1, y=1430, size=150, c2=(255, 200, 90)): TX.append((txt, t0, t1, y, size, c2))
ORO, ROJO, AZ, VERDE, LILA = (255, 200, 90), (255, 120, 60), (120, 200, 255), (140, 255, 150), (255, 175, 120)

# ------------------------------------------------------------ escenas: (inicio, función)
t_choque = T('cicatriz') - .1
def e_gancho(img, t):
    img[:] = M.fondo(t, 'espacio', 3, 1.05 + t * .01)
    u = t - t_choque
    sh = (np.random.default_rng(int(t * 60)).normal(0, 1, 2) * 18 * math.exp(-max(u, 0) * 2.5)) if u > 0 else np.zeros(2)
    cx, cy = 560 + sh[0], 1180 + sh[1]
    tierra(img, cx, cy, 430 + t * 6, t)
    if u < .05:
        k = ease((t + .4) / (t_choque + .4)); th_x, th_y, th_r = lerp(-150, cx - 330, k), lerp(380, cy - 330, k), lerp(140, 230, k)
        theia(img, th_x, th_y, th_r, t)
        Pz.impacto(img, np.array([th_x, th_y]), 2.3, 0)      # nada
    else:
        P = np.array([cx - 300, cy - 300])
        theia(img, cx - 330 + u * 40, cy - 330 + u * 40, 230 * max(.0, 1 - u * .25), t, k=1.5)
        M.destello(img, P[0], P[1], 260 * math.exp(-u * 1.6) + 40, (1.4, 1.0, .7), 2.2 * math.exp(-u * 1.2))
        M.onda(img, P[0], P[1], 120 + u * 900, 30 + u * 40, (1.3, .7, .4), 1.2 * math.exp(-u * 1.5))
        Pz.impacto(img, P, -2.35, u * .7, seed=3, n=420, vel=1100)
    if u > 0 and u < .12: img += (1 - u / .12) * .8

def e_sin_golpe(img, t):
    u = t - T('y que sin')
    if t > T('no estarías') - .1:
        M.foto_full(img, 'limbo.jpg', (t - T('no estarías')) / 1.4, zoom=(1.0, 1.12), oscurece=.3); M.etiqueta(img, 'FOTO REAL · NASA'); return
    img[:] = M.fondo(t, 'espacio', 5, 1.0 + u * .02)
    tierra(img, 540, 1130, 380, t, 1, 1, luz=(-.7, .3, .6))
    a = .9 + u * .25; luna(img, 540 + math.cos(a) * 520, 1130 - 260 + math.sin(a) * 120, 95, t, luz=(-.7, .3, .6))
    if t > T('no estarías'):
        k = ss(T('no estarías'), T('no estarías') + .6, t); M.onda(img, 540, 1130, 400 + 30 * math.sin(t * 6), 14, (.5, .8, 1.4), .8 * k)
rot('CICATRIZ', T('cicatriz'), T('dos planetas') - .05, 1500, 175, ROJO)
rot('2 PLANETAS', T('dos planetas'), T('y que sin') - .1, 1500, 165, LILA)
rot('SIN ESE GOLPE', T('golpe') - .2, T('no estarías') - .05, 1500, 130, AZ)
rot('¿EXISTIRÍAS?', T('no estarías'), T('hace 4.540') - .1, 1500, 145, ORO)

def e_disco(img, t):
    t0 = T('hace 4.540'); u = t - t0
    img[:] = M.fondo(t, 'calido', 7, 1.1 + u * .015, deriva=(0, -4))
    cx, cy = 540, 1050; r = np.random.default_rng(9); n = 1800
    rr = .25 + r.random(n) ** .8 * 1.6; th = r.random(n) * M.TAU + u * .8 / rr ** 1.5 + rr * 2.2
    junta = ss(T('chocaban'), T('formar un planeta') + 1.0, t)
    tgt = 1.05; ang_p = u * .8 / tgt ** 1.5 + 2.0
    if junta > 0:
        d = (th - ang_p + math.pi) % M.TAU - math.pi; th = th - d * junta ** 1.5 * .97; rr = rr + (tgt - rr) * junta ** 1.5
    x = cx + np.cos(th) * rr * 420; y = cy + np.sin(th) * rr * 150
    z = np.sin(th) < 0
    hot = np.clip(1.2 - rr * .5, .2, 1)
    col = np.stack([1.3 * hot, .75 * hot ** 1.3, .35 * hot ** 2], 1)
    M.glow_pts(img, np.stack([x, y], 1)[z], (1 + r.random(n) * 2.2)[z], col[z], .9)
    sol(img, cx, cy, 120, t)
    M.glow_pts(img, np.stack([x, y], 1)[~z], (1 + r.random(n) * 2.2)[~z], col[~z], 1.)
    if junta > .55:
        k = ss(.55, 1, junta); px, py = cx + math.cos(ang_p) * tgt * 420, cy + math.sin(ang_p) * tgt * 150
        tierra(img, px, py, 12 + 95 * k, t); M.destello(img, px, py, 90 * k, (1.3, .7, .3), .6 * k)
rot('4.540', T('hace 4.540') + .2, T('alrededor') + 1.2, 1420, 210, ORO)
rot('MILLONES DE AÑOS', T('hace 4.540') + .5, T('alrededor') + 1.2, 1590, 80, ORO)
rot('LA TIERRA', T('formar un planeta') + 1.0, T('pero no') - .1, 1450, 160, ROJO)

def e_no_azul(img, t):
    t0 = T('pero no'); u = t - t0; img[:] = M.fondo(t, 'espacio', 11, 1.05)
    k = ss(T('era una bola') - .3, T('era una bola') + .6, t)
    tierra(img, 540, 1130, 400, t, 1 - k, 1 - k)
    if 0 < u < .1: M.atenua(img, 1.0); img += .3; M.ENC['last'] = None if M.ENC['last'] is None else M.ENC['last'] + .3
def e_magma(img, t):
    t0 = T('océanos de magma'); u = t - t0
    img[:] = M.fondo(t, 'fuego', 13, 1.2, deriva=(0, 0), k=.6)
    tierra(img, 540, 2650 - u * 25, 1850, t * .3, luz=(-.2, .8, .5), giro=.05, pitch=-.35, emis_k=1.3)
    Pz.burbujas(img, t, 40, 6, 0, W, 1500, 700, 90, (3, 9), (1.4, .6, .15), .8)
rot('NO ERA AZUL', T('pero no') + .1, T('era una bola') + .4, 1500, 150, AZ)
rot('MAGMA', T('magma') - .1, T('entonces') - .1, 1450, 200, ROJO)

def e_theia(img, t):
    t0 = T('entonces'); u = t - t0
    img[:] = M.fondo(t, 'espacio', 3, 1.0 + u * .02)
    tm = T('tamaño de marte'); tv = T('que venía')
    if t < tm - .1 or t > tv:
        tierra(img, 620, 1420, 420, t)
        k = ss(tv, T('el impacto'), t)
        theia(img, lerp(330, 470, k), lerp(620, 900, k), lerp(150, 330, k ** 1.6), t)
        if t > tv:
            hb = abs(math.sin((t - tv) * 7.5)) ** 8; M.atenua(img, 1 + .12 * hb)
    else:
        k = ease((t - tm + .1) / .5)
        theia(img, 320, 1050, 210, t); M.esfera(img, 780, 1050, 205 * k, MARS, rotm(t * .1, .1), (-.55, .4, .7), atm=((1.0, .5, .3), .5))
        Pz.texto(img, 'THEIA', 320, 1320, 54, (1, .7, .95)); Pz.texto(img, 'MARTE', 780, 1320, 54, (1, .7, .5), k)
rot('THEIA', T('apareció') + .2, T('tamaño de marte') - .1, 1700, 170, LILA)
rot('COMO MARTE', T('tamaño de marte'), T('que venía') - .05, 1530, 140, ROJO)
rot('¡DIRECTO A NOSOTROS!', T('directo') - .1, T('el impacto') - .05, 1700, 115, ROJO)

t_imp = T('el impacto') + .25
def e_impacto(img, t):
    u = t - T('el impacto'); te = t_imp + (t - t_imp) * .45 if t > t_imp else t
    img[:] = M.fondo(t, 'espacio', 3, 1.08 + u * .01)
    v = te - t_imp; sh = np.random.default_rng(int(t * 60)).normal(0, 1, 2) * 26 * math.exp(-max(v, 0) * 1.5) if v > 0 else np.zeros(2)
    cx, cy = 640 + sh[0], 1350 + sh[1]
    tierra(img, cx, cy, 520, te)
    P = np.array([cx - 360, cy - 370])
    if v < 0:
        k = ease((t - T('el impacto')) / .25); theia(img, lerp(250, P[0] - 60, k), lerp(700, P[1] - 70, k), 310, te)
    else:
        theia(img, P[0] - 60 + v * 30, P[1] - 70 + v * 30, 310 * max(.0, 1 - v * .35), te, k=1.6)
        M.destello(img, P[0], P[1], 300 * math.exp(-v * 1.2) + 70, (1.5, 1.0, .7), 2.4 * math.exp(-v * .9))
        M.onda(img, P[0], P[1], 150 + v * 700, 40 + v * 30, (1.4, .8, .45), 1.3 * math.exp(-v * 1.1))
        Pz.impacto(img, P, -2.35, v * .9, seed=5, n=700, vel=1300, cono=.9, gotas=80)
        Pz.impacto(img, P, -1.6, v * .7, seed=6, n=300, vel=900, cono=.6)
        if v < .1: img += (1 - v / .1) * 1.0
rot('IMPACTO', t_imp + .1, T('arrancó') + 1.0, 1700, 190, ROJO)
rot('ROCA FUNDIDA', T('roca fundida'), T('esos restos') - .05, 1700, 140, ORO)

def e_anillo(img, t):
    t0 = T('esos restos'); u = t - t0
    img[:] = M.fondo(t, 'espacio', 17, 1.0 + u * .015)
    cx, cy, R = 540, 1120, 300
    kj = ss(T('se fueron'), T('nació') + .2, t); la = 1.0 + t * .25
    Pz.anillo(img, cx, cy, R, t, kj, la, delante=False, k=1 - kj * .6)
    lx, ly = cx + math.cos(la) * 1.75 * R, cy + math.sin(la) * 1.75 * R * .28
    if math.sin(la) <= 0 and kj > .5: luna(img, lx, ly, 70 * ss(.5, 1, kj), t, emis=.8 * (1 - ss(.9, 1.6, kj + (t - T('nació')) * .4)))
    tierra(img, cx, cy, R, t, .25)
    Pz.anillo(img, cx, cy, R, t, kj, la, delante=True, k=1 - kj * .6)
    if math.sin(la) > 0 and kj > .5: luna(img, lx, ly, 70 * ss(.5, 1, kj), t, emis=.8 * (1 - ss(.9, 1.6, kj + (t - T('nació')) * .4)))
    tn = T('nació') + .1
    if t > tn: v = t - tn; M.destello(img, lx, ly, 90, (1.2, 1.1, 1.0), 1.4 * math.exp(-v * 2.5))
rot('ANILLO', T('anillo') - .1, T('se fueron') - .05, 1550, 180, ORO)
rot('LA LUNA', T('nació') + .1, T('cómo lo') - .1, 1550, 190, (230, 230, 255))

def e_como(img, t):
    t0 = T('cómo lo'); u = (t - t0) / (T('las rocas', 45) - t0)
    img[:] = M.fondo(t, 'espacio', 19, 1.0); luna(img, 540, 1050, 400 + u * 30, t, luz=(-.55, .3, .78))
rot('¿CÓMO LO\nSABEMOS?', T('cómo lo'), T('las rocas', 45) - .05, 1150, 150, ORO)
def e_apolo(img, t):
    t0 = T('las rocas', 45); u = (t - t0) / (T('huella') - t0)
    img[:] = M.fondo(t, 'noche', 21, 1.05)
    M.tarjeta(img, 'astronauta.jpg', 540, 1000, 920, 820, u, zoom=(1.05, 1.35), borde=(.8, .85, 1.0))
rot('APOLO', T('apolo') - .1, T('huella') - .1, 1560, 190, (220, 225, 255))
@__import__('functools').lru_cache(1)
def roca_tierra():
    h, w = 600, 700; n = M.fbm(h, w, 31, 7, 5, False); m = M.fbm(h, w, 33, 5, 14, False)
    base = np.dstack([n * .5 + .25, n * .48 + .22, n * .45 + .2]); spk = (m > .7)[..., None] * np.array([.15, .1, .08])
    img = np.clip(base + spk - (m < .25)[..., None] * .12, 0, 1).astype(np.float32)
    yy, xx = np.mgrid[0:h, 0:w]; mask = (((xx - w / 2) / (w * .42)) ** 2 + ((yy - h / 2) / (h * .36)) ** 2 + (n - .5) * .5) < 1
    bg = np.zeros_like(img) + .08; return np.where(mask[..., None], img * (.6 + .6 * (1 - yy / h))[..., None], bg).astype(np.float32)
if not os.path.exists(M.C + '/fotos/_roca_tierra.jpg'): cv2.imwrite(M.C + '/fotos/_roca_tierra.jpg', (roca_tierra()[..., ::-1] * 255).astype(np.uint8))
def e_huella(img, t):
    t0 = T('huella'); u = t - t0; img[:] = M.fondo(t, 'espacio', 23, 1.05)
    k1 = ease(u / .4); k2 = ease((u - .25) / .4)
    M.tarjeta(img, 'roca.jpg', 290, 980, 470, 520, min(1, u / 4), crop=(.1, .52, .9, 1.0), borde=(.85, .85, 1.0), alpha=k1)
    if k2 > 0:
        M.tarjeta(img, '_roca_tierra.jpg', 790, 980, 470, 520, min(1, u / 4), borde=(.5, 1.0, .6), alpha=k2)
    Pz.texto(img, 'LUNA', 290, 700, 58, (.9, .9, 1), k1); Pz.texto(img, 'TIERRA', 790, 700, 58, (.6, 1, .7), k2)
    kf = ss(T('misma huella') if 'misma' in V.plain else t0 + .8, (T('misma huella') if 'misma' in V.plain else t0 + .8) + .4, t)
    for i in range(6):
        Mx = np.zeros((H, W), np.float32)
        cv2.ellipse(Mx, (540, 1330), (40 + i * 26, 55 + i * 30), 0, 200, 520 - i * 8, 1, 6, cv2.LINE_AA)
        img += (Mx[..., None] * np.array([.5, 1.0, 1.2]) + cv2.GaussianBlur(Mx, (0, 0), 12)[..., None] * np.array([.3, .7, 1.0]) * 1.5) * kf * .8
rot('CASI IGUALES', T('química') if 'química' in V.plain else T('huella') + 1, T('es la teoría') - .05, 1640, 140, AZ)
def e_teoria(img, t):
    t0 = T('es la teoría'); u = (t - t0) / (T('aquella') - t0)
    M.foto_full(img, 'choque.jpg', u, foco=(.42, .5), pan=(.04, 0)); M.etiqueta(img, 'ILUSTRACIÓN · NASA/JPL-Caltech')
    ka = ss(T('aunque'), T('aunque') + .5, t)
    for i in range(5):
        a = i * 1.3 + t * .6; Pz.texto(img, '?', 540 + math.cos(a) * 380, 1000 + math.sin(a * 1.3) * 420, 120, (1, .85, .4), ka * (.6 + .4 * math.sin(t * 3 + i)))
rot('TEORÍA PRINCIPAL', T('es la teoría') + .1, T('aunque') + .3, 1520, 120, VERDE)
rot('AÚN SE INVESTIGA', T('aunque') + .3, T('aquella') - .05, 1520, 120, ORO)

def e_gigante(img, t):
    t0 = T('aquella'); u = t - t0
    sky = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    img[:] = M.fondo(t, 'fuego', 27, 1.0) * .45 + (sky ** 2 * np.array([.5, .12, .03]))
    k = ss(T('15 veces') - .3, T('15 veces') + 1.0, t); R = lerp(140, 560, k)
    luna(img, 560, 900 - k * 120, R, t, luz=(-.2, .5, .85), emis=.07)
    tierra(img, 540, 1450 + 2900, 2900, t * .2, luz=(0, .9, .4), giro=.02, pitch=1.2, emis_k=1.4)
rot('15×\nMÁS CERCA', T('15 veces'), T('y la tierra giraba') - .05, 1560, 140, ORO)
def e_reloj(img, t):
    t0 = T('y la tierra giraba'); u = t - t0; img[:] = M.fondo(t, 'espacio', 29, 1.03)
    tierra(img, 540, 1650, 260, t * 8, .3, giro=.6)
    Pz.reloj(img, 540, 900, 330, 24 * ease(u / .8) if u < .8 else lerp(24, 6, ease((u - .9) / 1.4)))
rot('UN DÍA = 6 H', T('y la tierra giraba') + 1.6, T('poco a poco') - .05, 1350, 130, ORO)

def e_enfria(img, t):
    t0 = T('poco a poco'); u = t - t0; img[:] = M.fondo(t, 'espacio', 31, 1.03)
    k = ss(t0, T('corteza') + .4, t); tierra(img, 540, 1120, 400, t, k, 0)
rot('CORTEZA', T('corteza') - .1, T('el vapor') - .05, 1600, 170, (210, 200, 190))
def e_lluvia(img, t):
    t0 = T('el vapor'); u = (t - t0) / (T('llenar') - t0); hz = 1250
    M.foto_full(img, 'tormenta.jpg', u, zoom=(1.1, 1.3), oscurece=.3); M.atenua(img, .8)
    r = np.random.default_rng(3); n = 380
    x = r.random(n) * W; ph = r.random(n); sp = 1600 + r.random(n) * 900
    yy = (ph * (H + 200) + t * sp) % (H + 200) - 100
    g = np.zeros((H // 2, W // 2, 3), np.float32)
    for i in range(n): cv2.line(g, (int(x[i] / 2 - 4), int(yy[i] / 2 - 22)), (int(x[i] / 2), int(yy[i] / 2)), (.35, .4, .5), 1, cv2.LINE_AA)
    img += g.repeat(2, 0).repeat(2, 1)
    for k, tt in enumerate((t0 + .5, t0 + 2.2, t0 + 3.6)):
        v = t - tt
        if 0 < v < .35: img += (1 - v / .35) * .25 * np.array([.8, .85, 1.0], np.float32)
    M.etiqueta(img, 'FOTO REAL · NASA')
rot('LLUEVE SIGLOS', T('lluvia') - .1, T('llenar') - .05, 1550, 140, AZ)
def e_oceanos(img, t):
    t0 = T('llenar'); u = t - t0; img[:] = M.fondo(t, 'espacio', 37, 1.03)
    k = ss(t0 - .2, t0 + .9, t); tierra(img, 540, 1120, 400, t, 1, k * .85)
rot('OCÉANOS', T('océanos', T('llenar')) - .1, T('unos cristales') - .05, 1600, 175, AZ)

def e_cristal(img, t):
    t0 = T('unos cristales'); u = t - t0; img[:] = M.fondo(t, 'espacio', 39, 1.05 + u * .01)
    M.destello(img, 540, 1000, 260, (1.0, .7, .4), .25)
    Pz.cristal(img, 540, 1000 + math.sin(t * 1.5) * 15, 380, u * .6, .35, (.85, .45, .22))
    r = np.random.default_rng(int(t * 6)); pts = np.stack([540 + r.normal(0, 260, 14), 1000 + r.normal(0, 340, 14)], 1)
    M.glow_pts(img, pts, r.random(14) * 3 + 1, (1.5, 1.2, 1.0), .8)
rot('AUSTRALIA', T('australia') - .1, T('4.400') - .1, 1640, 120, ORO)
rot('4.400', T('4.400') + .1, T('y en esa') - .05, 1560, 200, ORO)
rot('MILLONES DE AÑOS', T('4.400') + .3, T('y en esa') - .05, 1730, 76, ORO)
def e_microbios(img, t):
    t0 = T('y en esa'); tm = T('microbios') - .1; u = (t - t0) / (T('unos de ellos') - t0)
    if t < tm:
        M.foto_full(img, 'sharkbay.jpg', (t - t0) / (tm - t0), foco=(.45, .45)); M.etiqueta(img, 'SHARK BAY, AUSTRALIA · NASA')
    else:
        y = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]; img[:] = np.array([.02, .09, .11]) * (1 - y) + np.array([.0, .02, .03]) * y
        M.tarjeta(img, 'estromatolito.jpg', 540, 1000, 900, 800, u, crop=(.1, .1, .9, .85), borde=(.6, .9, .85))
        Pz.burbujas(img, t, 40, 3, 0, W, H, 0, 140, (5, 18), (.7, .9, .9), .7); M.etiqueta(img, 'ESTROMATOLITO FÓSIL · NASA')
rot('3.500', T('3.500') + .1, T('microbios') - .05, 1560, 200, VERDE)
rot('MILLONES DE AÑOS', T('3.500') + .3, T('microbios') - .05, 1730, 76, VERDE)
rot('MICROBIOS', T('microbios') - .05, T('unos de ellos') - .05, 1600, 170, VERDE)
def e_ciano(img, t):
    t0 = T('unos de ellos'); u = t - t0
    if t < T('comer luz') - .1:
        M.foto_full(img, 'bloom.jpg', u / 3.2, foco=(.5, .45)); M.etiqueta(img, 'CIANOBACTERIAS VISTAS DESDE LA ISS · NASA'); return
    y = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    img[:] = np.array([.0, .12, .1]) * (1 - y) + np.array([.0, .03, .03]) * y
    sol_k = ss(T('comer luz') - .3, T('comer luz') + .5, t)
    img += np.exp(-((np.arange(W)[None, :, None] - 700) ** 2 / 9e4 + (np.arange(H)[:, None, None] / 900) ** 2)) * np.array([.9, 1.0, .5]) * .5 * sol_k
    M.foto_full(img, 'bloom.jpg', .5 + u / 8, zoom=(1.0, 1.5), foco=(.45, .55)); M.atenua(img, .85); M.etiqueta(img, 'CIANOBACTERIAS VISTAS DESDE LA ISS · NASA')
    ko = ss(T('oxígeno') - .6, T('oxígeno'), t)
    Pz.burbujas(img, t, int(10 + 70 * ko), 8, 0, W, H, 0, 220, (8, 26), (.8, 1.0, 1.1), .4 + ko)
rot('CIANOBACTERIAS', T('cianobacterias'), T('comer luz') + .4, 1400, 120, VERDE)
rot('OXÍGENO', T('oxígeno') - .1, T('ese oxígeno') + .5, 1400, 190, AZ)
def e_hierro(img, t):
    t0 = T('ese oxígeno'); k = ss(t0 + .3, T('hierro') + 1.0, t); y = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    sea = np.array([.02, .12, .14]) * (1 - k) + np.array([.35, .08, .02]) * k
    img[:] = sea * (1 - y * .6)
    ns = M.fbm(H, W, 43, 5, 4, False); yy = np.arange(H, dtype=np.float32)[:, None] + ns * 120
    band = (np.sin(yy * .06) > 0).astype(np.float32); bmask = ss(0, .02, y[..., 0] - (1 - .5 * ss(T('hierro') - .5, T('hierro') + 2.0, t)))
    bc = band[..., None] * np.array([.55, .12, .06]) + (1 - band[..., None]) * np.array([.22, .2, .22])
    img[:] = img * (1 - bmask[..., None]) + bc * (.6 + ns[..., None] * .7) * bmask[..., None]
    Pz.burbujas(img, t, 40, 9, 0, W, 1000, 0, 180, (6, 18), (1.0, .7, .5), .6)
rot('HIERRO', T('hierro') - .1, T('2.400') - .1, 1250, 190, ROJO)
def e_aire(img, t):
    t0 = T('2.400'); k = ss(t0 + .8, T('aire') + .2, t); y = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    sky = (np.array([.55, .25, .1]) * (1 - k) + np.array([.15, .4, .95]) * k) * (1 - y * .5) + np.array([.9, .7, .5]) * (y ** 6) * .4
    img[:] = sky; M.destello(img, 780, 520, 120, (1.4, 1.2, .9), .8)
    hz = 1350; img[hz:] = np.array([.03, .12, .2]) * (1 - k) + np.array([.05, .25, .45]) * k
    img[hz:] += np.exp(-((np.arange(W)[None] - 780) / 120.) ** 2)[..., None] * np.array([.6, .5, .3]) * .5
    Pz.burbujas(img, t, 60, 11, 0, W, 1400, 200, 260, (8, 24), (.9, 1, 1.1), .9)
rot('2.400', T('2.400') + .1, T('aire') - .15, 1560, 200, ORO)
rot('MILLONES DE AÑOS', T('2.400') + .3, T('aire') - .15, 1730, 76, ORO)
rot('AIRE', T('aire') - .6, T('hace 470') + .05, 1600, 200, AZ)

def e_musgo(img, t):
    t0 = T('hace 470'); u = t - t0
    if t > T('tierra firme') - .3:
        M.foto_full(img, 'bosque.jpg', (t - T('tierra firme') + .3) / 1.6, zoom=(1.0, 1.1)); M.etiqueta(img, 'FOTO REAL · NASA'); return
    rk = M.fbm(H // 2, W // 2, 45, 7, 12, False); rk2 = M.fbm(H // 2, W // 2, 46, 5, 14, False)
    base = np.dstack([rk * .45 + .12, rk * .4 + .1, rk * .36 + .09]) * (.7 + rk2[..., None] * .5)
    gr = ss(T('musgo') - 2.5, T('tierra firme') + 1.0, t); field = M.fbm(H // 2, W // 2, 47, 6, 5, False) * .7 + M.fbm(H // 2, W // 2, 48, 4, 40, False) * .3
    m = ss(1 - gr * 1.05, 1.03 - gr * 1.05, field)[..., None]
    fine = M.fbm(H // 2, W // 2, 49, 3, 120, False)[..., None]
    moss = np.dstack([.10 + rk2 * .15, .38 + rk2 * .35, .06 + rk2 * .1]) * (.35 + fine * 1.1)
    img[:] = cv2.resize((base * (1 - m) + moss * m).astype(np.float32), (W, H))
    r = np.random.default_rng(5); n = 260; px = r.random(n) * W; py = r.random(n) * H
    vis = cv2.resize(m[..., 0], (W, H))[py.astype(int).clip(0, H - 1), px.astype(int).clip(0, W - 1)] > .8
    M.glow_pts(img, np.stack([px, py], 1)[vis], 2.2, (.9, 1.0, .4), .7)
    M.atenua(img, .8 + .2 * min(1, u / 1))
rot('470', T('hace 470') + .1, T('musgo') - .4, 1560, 210, VERDE)
rot('MILLONES DE AÑOS', T('hace 470') + .3, T('musgo') - .4, 1730, 76, VERDE)
rot('PLANTAS', T('musgo') - .3, T('tierra firme') - .1, 1560, 180, VERDE)
rot('TIERRA FIRME', T('tierra firme'), T('hace 66') - .05, 1560, 150, VERDE)

def e_asteroide(img, t):
    t0 = T('hace 66'); ti = T('asteroide') + .3; u = t - ti
    img[:] = M.fondo(t, 'espacio', 49, 1.04)
    sh = np.random.default_rng(int(t * 60)).normal(0, 1, 2) * 20 * math.exp(-max(u, 0) * 2) if u > 0 else np.zeros(2)
    cx, cy = 540 + sh[0], 1400 + sh[1]; tierra(img, cx, cy, 560, t * .3, 1, 1, luz=(-.5, .5, .7))
    P = np.array([cx + 260, cy - 480])
    if u < 0:
        k = ease((t - t0) / (ti - t0)); ax, ay = lerp(1150, P[0], k), lerp(150, P[1], k)
        M.glow_pts(img, np.array([[ax - (i + 1) * 9, ay - (i + 1) * 16] for i in range(30)]) + np.array([30, 50]) * 0, np.linspace(9, 1, 30), (1.5, .6, .2), .5)
        M.esfera(img, ax, ay, 30, LUNA * .5, rotm(t, 0), (-.5, .5, .7))
    else:
        M.destello(img, P[0], P[1], 230 * math.exp(-u * 1.3) + 50, (1.5, .9, .5), 2.2 * math.exp(-u))
        M.onda(img, P[0], P[1] + 20, 80 + u * 500, 25, (1.4, .7, .3), math.exp(-u * 1.2), .45)
        Pz.impacto(img, P, -1.4, u * .8, seed=7, n=350, vel=800)
        if u < .1: img += (1 - u / .1) * .9
rot('66', T('hace 66') + .1, T('asteroide') + .2, 1000, 230, ROJO)
rot('MILLONES DE AÑOS', T('hace 66') + .3, T('asteroide') + .2, 1180, 76, ROJO)
def e_especies(img, t):
    t0 = T('3 de cada'); u = t - t0; img[:] = M.fondo(t, 'calido', 51, 1.03, k=.7)
    for i in range(4):
        cx, cy = 300 + (i % 2) * 480, 760 + (i // 2) * 480; muere = i != 3; kd = ss(.5 + i * .3, .9 + i * .3, u) if muere else 0
        col = np.array([.4, 1.0, .5]) * (1 - kd) + np.array([.25, .2, .2]) * kd
        M.disco(img, cx, cy, 190, col * .35); M.onda(img, cx, cy, 190, 8, col * 1.4, 1.)
        if muere and kd > 0:
            g = np.zeros((H, W, 3), np.float32); L = 120 * kd
            cv2.line(g, (int(cx - L), int(cy - L)), (int(cx + L), int(cy + L)), (1.6, .2, .1), 22, cv2.LINE_AA); cv2.line(g, (int(cx + L), int(cy - L)), (int(cx - L), int(cy + L)), (1.6, .2, .1), 22, cv2.LINE_AA)
            img += g + cv2.GaussianBlur(g, (0, 0), 14) * .6
        elif not muere: M.destello(img, cx, cy, 80, (.5, 1.2, .6), .5 + .2 * math.sin(t * 5))
rot('3 DE CADA 4', T('3 de cada') + .1, T('dinosaurios') - .2, 1560, 160, ROJO)
def pajaro(img, x, y, s, ph, k=1.):
    g = np.zeros((H, W, 3), np.float32); f = math.sin(ph) * .6
    pts = np.array([[-1, -f], [-.5, -f * .3 - .15], [0, 0], [.5, -f * .3 - .15], [1, -f]]) * s + [x, y]
    cv2.polylines(g, [(pts * 16).astype(np.int32)], False, (1, .95, .8), max(3, int(s * .12)), cv2.LINE_AA, 4)
    cv2.ellipse(g, (int(x), int(y + s * .06)), (int(s * .18), int(s * .08)), 0, 0, 360, (1, .95, .8), -1, cv2.LINE_AA)
    img += (g + cv2.GaussianBlur(g, (0, 0), 10) * .6) * k
def e_aves(img, t):
    t0 = T('dinosaurios') - .2; u = t - t0; y = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    ka = ss(T('aves') - .3, T('aves') + .3, t)
    img[:] = (np.array([.45, .12, .05]) * (1 - ka) + np.array([.95, .55, .3]) * ka) * (1 - y * .7) + M.fondo(t, 'fuego', 53, 1.0) * .2
    hz = 1500; img[hz:] = .03
    if ka < 1:
        M.destello(img, 700, hz, 260, (1.5, .5, .15), (1 - ka) * .9)
        r = np.random.default_rng(int(t * 3)); M.glow_pts(img, np.stack([r.random(40) * W, hz - r.random(40) * 900], 1), r.random(40) * 3 + 1, (1.5, .6, .2), 1 - ka)
    if ka > 0:
        for i in range(6): pajaro(img, (200 + i * 170 + (t - T('aves')) * 260) % 1300 - 100, 700 + (i % 3) * 140 + math.sin(t + i) * 20, 70 + (i % 2) * 30, t * 9 + i, ka)
rot('DINOSAURIOS', T('dinosaurios') - .1, T('aves') - .1, 1200, 140, ROJO)
rot('AVES', T('aves'), T('y nosotros') - .17, 1200, 210, ORO)

EV = [('LUNA', 4.5), ('OCÉANOS', 4.4), ('VIDA', 3.5), ('OXÍGENO', 2.4), ('PLANTAS', .47), ('DINOS ✝', .066)]
def e_linea(img, t):
    t0 = T('y nosotros'); u = t - t0
    if t > T('somos') - .1:
        M.foto_full(img, 'earthset.jpg', (t - T('somos')) / 1.8, zoom=(1.0, 1.1), foco=(.5, .5)); M.etiqueta(img, 'LA TIERRA DESDE LA LUNA · NASA ARTEMIS'); return
    img[:] = M.fondo(t, 'espacio', 55, 1.03)
    x0, x1, y = 90, 990, 1000; k = ease(u / 1.2)
    g = np.zeros((H, W, 3), np.float32); cv2.line(g, (x0, y), (int(lerp(x0, x1, k)), y), (1, .8, .4), 10, cv2.LINE_AA)
    img += g + cv2.GaussianBlur(g, (0, 0), 12) * .7
    for i, (nm, ga) in enumerate(EV):
        x = x1 - (x1 - x0) * ga / 4.54; kk = ss(.15 * i, .15 * i + .3, u)
        M.disco(img, x, y, 13, (1, 1, 1), kk); Pz.texto(img, nm.replace(' ✝', ''), x, y + (-70 if i % 2 else 70), 32, (1, .9, .7), kk)
    Pz.texto(img, 'HACE 4.540 M', x0 + 70, y - 150, 36, (1, .7, .4), k); Pz.texto(img, 'HOY', x1 - 30, y - 150, 40, (.7, .9, 1), k)
    kn = ss(T('300.000') - .3, T('300.000') + .2, t)
    M.destello(img, x1, y, 60, (.6, .9, 1.4), kn * (1 + .4 * math.sin(t * 6)))
    Pz.texto(img, 'NOSOTROS', x1 - 110, y + 150, 46, (.7, .95, 1), kn)
rot('300.000 AÑOS', T('300.000') + .1, T('somos') - .05, 1450, 150, AZ)
rot('LOS RECIÉN\nLLEGADOS', T('somos') + .1, T('pero la luna') - .05, 1450, 140, ORO)

def e_mareas(img, t):
    t0 = T('pero la luna'); u = t - t0
    if u < 1.25:
        M.foto_full(img, 'dscovr.jpg', u / 1.25, zoom=(1.0, 1.06), oscurece=.3); M.etiqueta(img, 'LA LUNA PASANDO FRENTE A LA TIERRA · NASA DSCOVR'); return
    img[:] = M.fondo(t, 'espacio', 57, 1.02)
    la = 2.6 + u * .35; cx, cy = 540, 1050
    lx, ly = cx + math.cos(la) * 420, cy + math.sin(la) * 420
    g = np.zeros((H, W, 3), np.float32); km = ss(t0 + .6, t0 + 1.4, t)
    cv2.ellipse(g, (cx, cy), (int(330 + 40 * km), int(290)), math.degrees(la), 0, 360, (.25, .55, 1.2), -1, cv2.LINE_AA)
    img += g * .35 * km + cv2.GaussianBlur(g, (0, 0), 20) * .3 * km
    tierra(img, cx, cy, 280, t * (1 - .7 * ss(T('frena'), T('frena') + 1.5, t)), 1, 1, giro=.5, pitch=.2)
    luna(img, lx, ly, 80, t)
rot('MAREAS', T('pero la luna') + 1.3, T('frena') - .05, 1560, 180, AZ)
rot('FRENA SU GIRO', T('frena'), T('inclinación') - .4, 1560, 140, ORO)
def e_eje(img, t):
    t0 = T('inclinación') - .4; u = t - t0; img[:] = M.fondo(t, 'espacio', 59, 1.02)
    cx, cy, R = 540, 1000, 330; tilt = math.radians(23.4)
    amp = math.radians(12) * math.exp(-u * .9); a = tilt + amp * math.sin(u * 5)
    M.esfera(img, cx, cy, R, DAY, rotm(t * .5, 0, a), (-.6, .3, .7), atm=AZUL, nubes=NUB, nubes_rot=rotm(t * .55, 0, a))
    g = np.zeros((H, W, 3), np.float32); dx, dy = math.sin(a) * R * 1.45, -math.cos(a) * R * 1.45
    cv2.line(g, (int(cx - dx), int(cy - dy)), (int(cx + dx), int(cy + dy)), (1, .85, .4), 6, cv2.LINE_AA)
    img += g + cv2.GaussianBlur(g, (0, 0), 10) * .6
    Pz.texto(img, '23,4°', cx + 190, cy - 420, 52, (1, .85, .4))
rot('CLIMA ESTABLE', T('clima') - .2, T('y cada año') - .05, 1560, 150, VERDE)

def e_aleja(img, t):
    t0 = T('y cada año'); u = t - t0; img[:] = M.fondo(t, 'noche', 61, 1.02)
    tierra(img, 230, 900, 170, t, 1, 1, luz=(.3, .3, .9)); lx = 760 + u * 18; luna(img, lx, 900, 70, t, luz=(-.6, .3, .7))
    Pz.flecha_doble(img, 420, 1080, lx, k=ss(t0 + .3, t0 + .8, t))
    k = ss(T('4 centímetros') - .2, T('4 centímetros') + 1.2, t); g = np.zeros((H, W, 3), np.float32)
    x0, x1, y = 140, 940, 1250
    cv2.rectangle(g, (x0, y), (int(lerp(x0, x0 + (x1 - x0) * 3.8 / 4, k)), y + 70), (1.0, .7, .2), -1)
    cv2.rectangle(g, (x0, y), (x1, y + 70), (1, 1, 1), 3, cv2.LINE_AA)
    for i in range(41): cv2.line(g, (int(x0 + (x1 - x0) * i / 40), y), (int(x0 + (x1 - x0) * i / 40), y + (40 if i % 10 == 0 else 20)), (1, 1, 1), 3 if i % 10 == 0 else 1, cv2.LINE_AA)
    img += g * ss(t0 + .5, t0 + 1, t)
    for i in range(5): Pz.texto(img, str(i), x0 + (x1 - x0) * i / 4, y + 110, 34, (1, 1, 1), ss(t0 + .5, t0 + 1, t))
rot('3,8 CM\nCADA AÑO', T('4 centímetros'), T('uñas') - .5, 1600, 130, ORO)
rot('COMO TUS UÑAS', T('uñas') - .6, T('dentro de') - .05, 1600, 130, (255, 190, 200))

def e_eclipse(img, t):
    t0 = T('dentro de'); u = t - t0; te = T('eclipses')
    img[:] = M.fondo(t, 'noche', 63, 1.02, k=.6)
    if t < te - .9:
        M.tarjeta(img, 'eclipse.jpg', 540, 1000, 900, 760, min(1, u / 5), crop=(.2, 0, .8, 1), borde=(1, .9, .6))
    else:
        k = ss(te - .9, te + .8, t); cx, cy = 540, 1000; R = 300
        sol(img, cx, cy, R, t); M.disco(img, cx, cy, lerp(R * 1.02, R * .78, k), (.0, .0, .0))
rot('600', T('600') + .1, T('eclipses') - .9, 1600, 210, ORO)
rot('MILLONES DE AÑOS', T('600') + .3, T('eclipses') - .9, 1770, 76, ORO)
rot('ADIÓS ECLIPSES\nTOTALES', T('eclipses') - .2, T('así que') - .05, 1600, 120, ORO)

def e_noche(img, t):
    t0 = T('así que'); u = t - t0
    if t < T('es la cicatriz', 150) - .1:
        M.foto_full(img, 'superluna.jpg', u / 5.5, zoom=(1.0, 1.25), foco=(.42, .45), oscurece=.3); M.etiqueta(img, 'FOTO REAL · NASA'); return
    img[:] = M.fondo(t, 'noche', 65, 1.0 + u * .02)
    kc = ss(T('es la cicatriz', 150) - .2, T('chocaron') + .5, t)
    luna(img, 540, 760, 230 + u * 18 + kc * 100, t, luz=(0, .1, 1), emis=kc * 1.2, atm=((1, .5, .2), kc * .8) if kc > 0 else None)
    xs = np.arange(W); hill = (1560 - 70 * np.sin(xs * .006 + 1) - 40 * np.sin(xs * .017) - 25 * M.fbm(1, W, 66, 4, 8, False)[0] * 3).astype(int)
    yy = np.arange(H)[:, None]; img[yy >= hill[None]] = .01
rot('NUESTRA VECINA', T('vecina') - .5, T('es la cicatriz', 150) - .05, 1350, 120, (220, 225, 255))
rot('CICATRIZ', T('es la cicatriz', 150) + .2, T('chocaron') - .05, 1350, 180, ROJO)
rot('2 PLANETAS', T('chocaron') + .1, T('tú crees') - .05, 1350, 170, LILA)
def e_sin(img, t):
    t0 = T('tú crees'); u = t - t0; img[:] = M.fondo(t, 'espacio', 67, 1.02)
    tierra(img, 290, 1000, 210, t, 1, 1); luna(img, 470, 790, 50, t)
    M.esfera(img, 790, 1000, 210, CORTEZA * .8, rotm(t * .1, .3), (-.6, .4, .7), atm=((.6, .3, .3), .3))
    g = np.zeros((H, W, 3), np.float32); cv2.line(g, (540, 720), (540, 1280), (1, 1, 1), 3, cv2.LINE_AA); img += g * .6
    Pz.texto(img, 'CON CHOQUE', 290, 1290, 50, (.6, .9, 1)); Pz.texto(img, 'SIN CHOQUE', 790, 1290, 50, (1, .6, .5))
    Pz.texto(img, '?', 790, 1000, 200, (1, .85, .4), .7 + .3 * math.sin(t * 4))
rot('¿EXISTIRÍAMOS?', T('existiríamos') - .1, T('te leo') - .05, 1550, 140, ORO)
def e_cierre(img, t):
    t0 = T('te leo'); u = t - t0; img[:] = M.fondo(t, 'espacio', 69, 1.02)
    tj = T('la semana')
    if t < tj:
        Pz.globo(img, 540, 900, t, ease(u / .3))
        if t > T('sígueme') - .2: Pz.boton(img, 540, 1250, 'SÍGUEME', t, k=ease((t - T('sígueme') + .2) / .3))
    else:
        k = ease((t - tj) / 1.2); M.esfera(img, 540, lerp(2400, 1020, k), 380, JUP, rotm(t * .25, .1), (-.5, .3, .8), atm=((1.0, .8, .6), .6))
        if t > T('encenderse') - .4: M.destello(img, 540, 1020, 300, (1.4, .8, .4), ss(T('encenderse') - .4, T('encenderse') + .3, t) * (1 - ss(T('encenderse') + .3, D, t)) * 1.5)
        Pz.boton(img, 540, 1700, 'SÍGUEME', t, k=.9)
rot('COMENTA', T('te leo'), T('sígueme') - .3, 1500, 170, ORO)
rot('PRÓXIMA SEMANA', T('la semana') + .1, D, 600, 90, ORO)
rot('JÚPITER', T('júpiter') - .05, D, 1500, 200, (255, 190, 130))

SC = [(0, e_gancho), (T('y que sin'), e_sin_golpe), (T('hace 4.540'), e_disco), (T('pero no'), e_no_azul), (T('océanos de magma'), e_magma),
      (T('entonces'), e_theia), (T('el impacto'), e_impacto), (T('esos restos'), e_anillo), (T('cómo lo'), e_como), (T('las rocas', 45), e_apolo),
      (T('huella'), e_huella), (T('es la teoría'), e_teoria), (T('aquella'), e_gigante), (T('y la tierra giraba'), e_reloj),
      (T('poco a poco'), e_enfria), (T('el vapor'), e_lluvia), (T('llenar'), e_oceanos), (T('unos cristales'), e_cristal),
      (T('y en esa'), e_microbios), (T('unos de ellos'), e_ciano), (T('ese oxígeno'), e_hierro), (T('2.400'), e_aire),
      (T('hace 470'), e_musgo), (T('hace 66'), e_asteroide), (T('3 de cada'), e_especies), (T('dinosaurios') - .2, e_aves),
      (T('y nosotros'), e_linea), (T('pero la luna'), e_mareas), (T('inclinación') - .4, e_eje), (T('y cada año'), e_aleja),
      (T('dentro de'), e_eclipse), (T('así que'), e_noche), (T('tú crees'), e_sin), (T('te leo'), e_cierre)]
SC = [(max(0, a - .12) if i else 0, f) for i, (a, f) in enumerate(SC)]     # el plano cambia un pelín antes de la palabra
CORTES = [a for a, _ in SC[1:]]

SIN_ENC = {e_gigante, e_aves, e_microbios, e_ciano, e_hierro, e_aire, e_musgo}
def cuadro(t):
    i = max(k for k, (a, _) in enumerate(SC) if a <= t)
    img = np.zeros((H, W, 3), np.float32)
    enc = SC[i][1] not in SIN_ENC; M.ENC['on'] = enc; M.ENC['last'] = None
    SC[i][1](img, t); M.ENC['on'] = False
    if enc: img = M.encuadre(img)
    img = M.acabado(img, t)
    d = min([abs(t - c) for c in CORTES] + [9]);
    if d < .1: img = M.latigo(img, (1 - d / .1) * .75, 0 if i % 2 else 90)
    for txt, a, b, y, s, c2 in TX: M.rotulo_anim(img, txt, 540, M.enc_y(y), t, a, b, int(s * .92), c2)
    M.subtitulo(img, V.G, t, 300); M.pie(img)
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
