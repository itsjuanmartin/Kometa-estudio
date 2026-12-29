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
TA, TE = M.tex_lava(5, .74, (.30, .22, .17))            # Theia: roca con pocas grietas
TA = (TA * .3 + tex('2k_mercury.jpg') * np.array([1.05, .9, .75], np.float32) * .8).astype(np.float32)     # Theia: roca parda, distinta de la Tierra fundida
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
def choque(img, t, ti, cx, cy, R, rT, n_ang, lento=.45, llega=1.6, gancho=False):
    """Theia golpea de verdad: llega en diagonal, toca el borde de la Tierra, se hunde en ella (aplastándose)
    y de la zona de contacto salta roca fundida. Sin destello que tape la pantalla."""
    n = np.array([math.cos(n_ang), math.sin(n_ang)]); tg = np.array([-n[1], n[0]])
    d = -n * .8 + tg * .6; d /= np.linalg.norm(d)                       # dirección de viaje: oblicua (choque rasante)
    C = np.array([cx, cy]); Pc = C + n * R                               # punto de contacto en el borde
    c0 = Pc + n * rT * .98                                               # centro de Theia en el instante del toque
    v = (t - ti) * lento if t > ti else t - ti                           # cámara lenta después del toque
    if v < 0:
        k = max(0., -v / llega); pos = c0 - d * (R * 1.6) * k ** 1.2; r = rT * (1 - .25 * k)
        for i in range(10):                                              # estela tenue
            q = pos - d * (i + 1) * rT * .12
            M.glow_pts(img, q[None], np.array([rT * (.5 - i * .04)]), (1.2, .5, .2), .05)
        theia(img, pos[0], pos[1], r, t, k=.15 + .5 * ss(-.5, 0, v))
        tierra(img, cx, cy, R, t)
        kc = ss(-.6, 0, v); M.destello(img, Pc[0], Pc[1], R * .5, (1.4, .6, .2), .5 * kc)      # la cara de la Tierra se calienta
        return
    pos = c0 - d * rT * 1.15 * (1 - math.exp(-v * 1.4)); r = rT * (1 - .35 * min(1, v / 1.6))
    theia(img, pos[0], pos[1], r, t, k=.6 + 1.2 * min(1, v))                          # Theia queda medio enterrada...
    tierra(img, cx, cy, R, t)                                            # ...la Tierra la tapa: se ve que entra en ella
    g = np.zeros((H, W), np.float32)                                     # herida fundida que se abre en el borde
    ancho = rT * (1.0 + .6 * min(1, v)); fondo = rT * (.25 + .45 * min(1, v))
    ang = math.degrees(math.atan2(tg[1], tg[0]))
    cv2.ellipse(g, (int(Pc[0] - n[0] * fondo * .4), int(Pc[1] - n[1] * fondo * .4)), (int(ancho), int(fondo)), ang, 0, 360, 1, -1, cv2.LINE_AA)
    disco = np.zeros((H, W), np.float32); cv2.circle(disco, (int(cx), int(cy)), int(R), 1, -1, cv2.LINE_AA)
    g = cv2.GaussianBlur(g * disco, (0, 0), 18)
    heat = math.exp(-v * .5)
    img += g[..., None] * np.array([1.7, .75, .22], np.float32) * (.9 * heat + .3)
    M.destello(img, Pc[0], Pc[1], rT * (.45 * math.exp(-v * 1.5) + .25), (1.5, .9, .5), .7 * math.exp(-v * 1.3) + .2)
    M.onda(img, Pc[0], Pc[1], rT * .5 + v * 650, 26 + v * 30, (1.3, .7, .35), .9 * math.exp(-v * 1.4))
    a_out = math.atan2(n[1] + d[1] * .5, n[0] + d[0] * .5)              # la roca sale hacia fuera y en el sentido del golpe
    Pz.impacto(img, Pc, a_out, v * .9, seed=5, n=650 if not gancho else 420, vel=1.6 * rT * 2.6, cono=.55, gotas=70)
    Pz.impacto(img, Pc + tg * rT * .3, math.atan2(n[1], n[0]), v * .7, seed=6, n=260, vel=rT * 2.6, cono=.4, gotas=30)

t_choque = T('choque') + .05
def e_gancho(img, t):
    img[:] = M.fondo(t, 'espacio', 3, 1.05 + t * .01)
    v = (t - t_choque) * .45
    sh = (np.random.default_rng(int(t * 60)).normal(0, 1, 2) * 12 * math.exp(-max(v, 0) * 3)) if v > 0 else np.zeros(2)
    choque(img, t, t_choque, 620 + sh[0], 1300 + sh[1], 380 + t * 4, 185, math.radians(-118), llega=2.4, gancho=True)

def e_sin_golpe(img, t):
    u = t - T('y que sin')
    if t > T('no estarías') - .1:
        M.foto_full(img, 'limbo.jpg', (t - T('no estarías')) / 1.4, zoom=(1.0, 1.12), oscurece=.3); M.etiqueta(img, 'FOTO REAL · NASA'); return
    img[:] = M.fondo(t, 'espacio', 5, 1.0 + u * .02)
    tierra(img, 540, 1130, 380, t, 1, 1, luz=(-.7, .3, .6))
    a = .9 + u * .25; luna(img, 540 + math.cos(a) * 520, 1130 - 260 + math.sin(a) * 120, 95, t, luz=(-.7, .3, .6))
    if t > T('no estarías'):
        k = ss(T('no estarías'), T('no estarías') + .6, t); M.onda(img, 540, 1130, 400 + 30 * math.sin(t * 6), 14, (.5, .8, 1.4), .8 * k)
rot('CICATRIZ', T('cicatriz'), T('dos planetas') - .05, 1580, 175, ROJO)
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
        theia(img, lerp(250, 360, k), lerp(560, 760, k), lerp(130, 200, k ** 1.6), t, k=.15)
        if t > tv:
            hb = abs(math.sin((t - tv) * 7.5)) ** 8; M.atenua(img, 1 + .12 * hb)
    else:
        k = ease((t - tm + .1) / .5)
        theia(img, 320, 1050, 210, t, k=.15); M.esfera(img, 780, 1050, 205 * k, MARS, rotm(t * .1, .1), (-.55, .4, .7), atm=((1.0, .5, .3), .5))
        Pz.texto(img, 'THEIA', 320, 1320, 54, (1, .7, .95)); Pz.texto(img, 'MARTE', 780, 1320, 54, (1, .7, .5), k)
rot('THEIA', T('apareció') + .2, T('tamaño de marte') - .1, 1700, 170, LILA)
rot('COMO MARTE', T('tamaño de marte'), T('que venía') - .05, 1530, 140, ROJO)
rot('¡DIRECTO A NOSOTROS!', T('directo') - .1, T('el impacto') - .05, 1700, 115, ROJO)

t_imp = T('el impacto') + .25
def e_impacto(img, t):
    img[:] = M.fondo(t, 'espacio', 3, 1.08 + (t - T('el impacto')) * .01)
    v = (t - t_imp) * .45; sh = np.random.default_rng(int(t * 60)).normal(0, 1, 2) * 16 * math.exp(-max(v, 0) * 2.5) if v > 0 else np.zeros(2)
    choque(img, t, t_imp, 620 + sh[0], 1380 + sh[1], 440, 220, math.radians(-118), llega=.55)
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
    t0 = T('las rocas', 45); t1 = T('apolo') - .15; t2 = T('huella')
    if t < t1:
        M.foto_full(img, 'apolo_aldrin.jpg', (t - t0) / (t1 - t0), zoom=(1.0, 1.08), foco=(.5, .45), oscurece=.35); M.etiqueta(img, 'APOLO 11 · FOTO REAL NASA')
    else:
        M.foto_full(img, 'apolo_bandera.jpg', (t - t1) / (t2 - t1 + .5), zoom=(1.0, 1.1), foco=(.42, .5), oscurece=.35); M.etiqueta(img, 'APOLO 15 · FOTO REAL NASA')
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
    M.tarjeta(img, 'roca_genesis.jpg', 500, 685, 780, 330, min(1, u / 4), crop=(.06, .48, .7, .84), zoom=(1.0, 1.08), borde=(.85, .85, 1.0), alpha=k1)
    if k2 > 0: M.tarjeta(img, 'pilbara.jpg', 500, 1170, 780, 330, min(1, u / 4), crop=(.3, .2, .75, .8), zoom=(1.0, 1.08), borde=(.5, 1.0, .6), alpha=k2)
    Pz.texto(img, 'ROCA DE LA LUNA', 500, 480, 44, (.9, .9, 1), k1); Pz.texto(img, 'ROCAS DE LA TIERRA', 500, 1370, 44, (.6, 1, .7), k2)

rot('CASI IGUALES', T('química') if 'química' in V.plain else T('huella') + 1, T('es la teoría') - .05, 1116, 125, AZ)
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
    t0 = T('unos cristales'); u = (t - t0) / (T('y en esa') - t0)
    M.foto_full(img, 'jack_hills.jpg', u, zoom=(1.0, 1.35), foco=(.5, .5), oscurece=.35); M.etiqueta(img, 'JACK HILLS, AUSTRALIA · NASA')
    k = ss(T('australia') - .2, T('australia') + .4, t); pul = .8 + .2 * math.sin(t * 5)
    M.onda(img, 560, 900, 150 + 10 * math.sin(t * 3), 10, (1.4, 1.0, .5), k * pul); M.destello(img, 560, 900, 70, (1.2, .9, .5), .35 * k)
    Pz.texto(img, 'CRISTALES DE ZIRCÓN', 560, 700, 44, (1, .9, .6), k)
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
    t0 = T('ese oxígeno'); u = (t - t0) / (T('2.400') - t0)
    M.foto_full(img, 'pilbara.jpg', u, zoom=(1.05, 1.3), foco=(.62, .5), oscurece=.35); M.etiqueta(img, 'HIERRO OXIDADO · PILBARA, AUSTRALIA · NASA')
rot('HIERRO', T('hierro') - .1, T('2.400') - .1, 1250, 190, ROJO)
def e_aire(img, t):
    t0 = T('2.400'); u = (t - t0) / (T('hace 470') - t0)
    M.foto_full(img, 'atmosfera.jpg', u, zoom=(1.0, 1.15), foco=(.5, .4), oscurece=.35); M.etiqueta(img, 'NUESTRA ATMÓSFERA DESDE LA ISS · NASA')
rot('2.400', T('2.400') + .1, T('aire') - .15, 1560, 200, ORO)
rot('MILLONES DE AÑOS', T('2.400') + .3, T('aire') - .15, 1730, 76, ORO)
rot('AIRE', T('aire') - .6, T('hace 470') + .05, 1600, 200, AZ)

def e_musgo(img, t):
    t0 = T('hace 470'); tf = T('tierra firme') - .3
    if t > tf:
        M.foto_full(img, 'bosque.jpg', (t - tf) / 1.6, zoom=(1.0, 1.1)); M.etiqueta(img, 'FOTO REAL · NASA'); return
    u = (t - t0) / (tf - t0)
    M.foto_full(img, 'musgo.jpg', u, zoom=(1.1, 1.2), oscurece=.2)
    img[:] = cv2.GaussianBlur(img, (0, 0), 28) * .45                    # fondo: la misma foto desenfocada
    M.tarjeta(img, 'musgo.jpg', 540, 930, 920, 1000, u, zoom=(1.0, 1.15), borde=(.6, 1.0, .5))
    M.etiqueta(img, 'MUSGO SOBRE ROCA · FOTO REAL · LOC')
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
DINOS = [('dino_trex.jpg', (0, .05, 1, .7)), ('dino_esq.jpg', (.3, .2, .95, 1)), ('dino_modelo.jpg', (.35, .1, 1, 1)), ('garza.jpg', (.0, 0, .75, 1))]
def e_especies(img, t):
    t0 = T('3 de cada'); u = t - t0; img[:] = M.fondo(t, 'espacio', 51, 1.03)
    for i, (f, cr) in enumerate(DINOS):
        cx, cy = 300 + (i % 2) * 410, 620 + (i // 2) * 395; muere = i != 3
        ka = ease((u + .3 - i * .08) / .35)
        M.tarjeta(img, f, cx, cy, 370, 370, min(1, u / 3), crop=cr, borde=(1.0, .5, .35) if muere else (.5, 1.0, .6), alpha=ka)
        if muere:
            kd = ss(.35 + i * .28, .7 + i * .28, u)
            if kd > 0:
                sub = img[cy - 185:cy + 185, cx - 185:cx + 185]; gris = sub.mean(2, keepdims=True)
                sub[:] = (sub * (1 - kd) + gris * kd * np.array([.75, .62, .6])) * (1 - .35 * kd)
                g = np.zeros((H, W, 3), np.float32); L = 105 * kd
                cv2.line(g, (int(cx - L), int(cy - L)), (int(cx + L), int(cy + L)), (1.6, .2, .1), 20, cv2.LINE_AA); cv2.line(g, (int(cx + L), int(cy - L)), (int(cx - L), int(cy + L)), (1.6, .2, .1), 20, cv2.LINE_AA)
                img += g + cv2.GaussianBlur(g, (0, 0), 14) * .6
        else: M.onda(img, cx, cy, 205, 9, (.5, 1.3, .6), ss(1.2, 1.6, u) * (.7 + .3 * math.sin(t * 5)))
rot('3 DE CADA 4', T('3 de cada') + .1, T('dinosaurios') - .2, 1640, 150, ROJO)
def pajaro(img, x, y, s, ph, k=1.):
    g = np.zeros((H, W, 3), np.float32); f = math.sin(ph) * .6
    pts = np.array([[-1, -f], [-.5, -f * .3 - .15], [0, 0], [.5, -f * .3 - .15], [1, -f]]) * s + [x, y]
    cv2.polylines(g, [(pts * 16).astype(np.int32)], False, (1, .95, .8), max(3, int(s * .12)), cv2.LINE_AA, 4)
    cv2.ellipse(g, (int(x), int(y + s * .06)), (int(s * .18), int(s * .08)), 0, 0, 360, (1, .95, .8), -1, cv2.LINE_AA)
    img += (g + cv2.GaussianBlur(g, (0, 0), 10) * .6) * k
def e_aves(img, t):
    t0 = T('dinosaurios') - .2; ta = T('aves') - .15
    if t < ta:
        M.foto_full(img, 'dino_trex.jpg', (t - t0) / (ta - t0 + .3), zoom=(1.0, 1.08), foco=(.5, .35), oscurece=.4); M.etiqueta(img, 'T. REX · FOTO REAL · C. M. HIGHSMITH, LOC'); return
    M.foto_full(img, 'garza.jpg', (t - ta) / (T('y nosotros') - ta), zoom=(1.0, 1.1), foco=(.32, .45), oscurece=.4); M.etiqueta(img, 'LAS AVES SON DINOSAURIOS · FOTO REAL NASA')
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

SIN_ENC = {e_huella, e_especies, e_gigante, e_aves, e_microbios, e_ciano, e_hierro, e_aire, e_musgo, e_apolo, e_cristal, e_teoria, e_lluvia, e_sin_golpe}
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
