"""Así gira cada planeta (v2, 3D): bucle de 36 s, 1080x1920, sin música.
El Sol, las órbitas encendidas y la Vía Láctea al fondo; la cámara sale del Sol, ve el sistema entero
y visita los 8 planetas uno a uno (con el Sol detrás), girando a su velocidad real entre ellos.
El empalme se esconde en el primer plano del Sol (fundido de 1,2 s).
python3 giro3d.py T [T …]                 -> build/q_T.jpg
python3 giro3d.py render ini fin paso resto -> build/g/NNNN.jpg"""
import numpy as np, cv2, sys, os, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from functools import lru_cache
from scipy.interpolate import PchipInterpolator as PC
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
import giro as G0
L, fp, f, F32 = G0.L, G0.fp, G0.f, G0.F32
W, H, FPS, D = 1080, 1920, 30, 56.0
XF = 1.2                                   # fundido del empalme
TAU = 2 * math.pi
ss = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(min(1., max(0., (x - a) / (b - a))))
K = .01; S0 = np.array([8.2, 0., .42])     # escala y posición del Sistema Solar dentro de la galaxia del motor
RSOL = 1.5
# nombre, textura, radio órbita, radio, periodo orbital (años), día (h, negativo = al revés), inclinación, fase, atm, día texto, dato
PL = [('MERCURIO', 'mercury', 3.0, .16, .241, 1407.6, .03, .55, (0, 0, 0), '1 día = 59 días', ['Casi no gira: de un amanecer', 'al siguiente pasan 176 días']),
      ('VENUS', 'venus_atmosphere', 4.3, .30, .615, -5832.5, 177.4, .10, (.55, .40, .18), '1 día = 243 días', ['Gira al revés: allí el Sol', 'sale por el oeste']),
      ('TIERRA', 'earth', 5.6, .32, 1.0, 23.93, 23.4, .78, (.18, .45, 1.2), '1 día = 24 h', ['En el ecuador te mueves', 'a 1.670 km/h sin notarlo']),
      ('MARTE', 'mars', 7.0, .22, 1.88, 24.62, 25.2, .40, (.32, .15, .08), '1 día = 24 h 37 min', ['Su día es casi', 'igual que el nuestro']),
      ('JÚPITER', 'jupiter', 10.0, .95, 11.86, 9.93, 3.1, .05, (.16, .12, .08), '1 día = 9 h 56 min', ['El más grande…', 'y el que más rápido gira']),
      ('SATURNO', 'saturn', 13.2, .80, 29.46, 10.66, 26.7, .62, (.13, .11, .06), '1 día = 10 h 34 min', ['Gira tan rápido', 'que está achatado']),
      ('URANO', 'uranus', 16.0, .50, 84.0, -17.24, 97.8, .25, (.09, .26, .30), '1 día = 17 h 14 min', ['Gira tumbado,', 'como una pelota rodando']),
      ('NEPTUNO', 'neptune', 18.6, .48, 164.8, 16.11, 28.3, .90, (.07, .16, .55), '1 día = 16 h 6 min', ['Su año dura', '165 de los nuestros'])]
RJ = (255, 120, 70); AZ = (140, 220, 255)
HERO = [('CASI NO GIRA', (255, 200, 92), 'de un amanecer al siguiente', 'pasan 176 días'),
        ('GIRA AL REVÉS', (255, 120, 70), 'allí el Sol sale por el oeste', 'y su día dura más que su año'),
        ('1.670 km/h', (120, 200, 255), 'a esa velocidad giras tú', 'ahora mismo… y no lo notas'),
        ('UN DÍA COMO EL NUESTRO', (255, 140, 90), 'solo 37 minutos más largo', 'que el de la Tierra'),
        ('EL MÁS RÁPIDO', (255, 200, 120), 'el más grande da una vuelta', 'en menos de 10 horas'),
        ('ACHATADO', (255, 215, 140), 'gira tan rápido que', 'se ensancha por el ecuador'),
        ('GIRA TUMBADO', (130, 230, 240), 'su eje está a 98°:', 'rueda como una pelota'),
        ('VIENTOS DE 2.000 km/h', (110, 150, 255), 'los más fuertes', 'de todo el Sistema Solar')]
COL = [(.85, .78, .70), (1.2, .85, .40), (.30, .70, 1.6), (1.4, .45, .22), (1.2, .90, .60), (1.15, .98, .62), (.45, 1.15, 1.2), (.30, .50, 1.6)]
AÑO = 26.0     # segundos que tarda la Tierra en dar la vuelta al Sol (órbitas aceleradas)
DIA = 4.0      # segundos que dura un día terrestre (giros a velocidad real entre planetas)

def ang(i, t): return TAU * (PL[i][7] + t / AÑO / PL[i][4])
def ppos(i, t):    # posición del planeta (unidades de escena)
    a = ang(i, t); r = PL[i][2]; return np.array([r * math.cos(a), r * math.sin(a), 0.])
def eje(i):
    e = math.radians(PL[i][6]); az = .7 + i
    return np.array([math.sin(e) * math.cos(az), math.sin(e) * math.sin(az), math.cos(e)])
def giro(i, t): return -(t / DIA) * (23.93 / abs(PL[i][5]))   # el giro al revés (Venus, Urano) ya lo da el eje volcado (>90°)

# ---------------- cámara: llaves (tiempo, cuál) y tramos suaves entre ellas
CEN = [6.6 + 6.0 * i for i in range(8)]             # centro de cada visita
KEYS = [(0, 'sol'), (.6, 'sol'), (3.9, 'todo')] + [(c - 1.9, i) for i, c in enumerate(CEN)] + [(c + 1.9, i) for i, c in enumerate(CEN)] + [(D - .9, 'sol'), (D + XF + .1, 'sol')]
KEYS.sort(key=lambda k: k[0])
def pose(k, t):
    """posición y punto mirado (escena) para una llave en el instante t"""
    if k == 'sol': return np.array([0., -4.6, 1.0]), np.array([0., 0., .55]), 1.0
    if k == 'todo': return np.array([3.0, -31., 15.5]), np.array([1.0, 0., -1.2]), 1.0
    i = k; P = ppos(i, t); u = P / np.linalg.norm(P); tg = np.array([-u[1], u[0], 0.]); R = PL[i][3] * (2.25 if i == 5 else 1.0)
    d = R * 5.6; c = P + d * (u * math.cos(.72) - tg * math.sin(.72)) + np.array([0, 0, d * .16])
    look = P + (-u) * R * 1.2 + np.array([0, 0, R * .55])     # mira un poco hacia el Sol: el planeta queda abajo y el Sol detrás
    return c, look, R
def camara(t):
    t = max(0., t); j = max(n for n, k in enumerate(KEYS) if KEYS[n][0] <= t) if t < KEYS[-1][0] else len(KEYS) - 2
    (t0, k0), (t1, k1) = KEYS[j], KEYS[min(j + 1, len(KEYS) - 1)]
    a = ss(t0, t1, t) if t1 > t0 else 0.
    c0, l0, r0 = pose(k0, t); c1, l1, r1 = pose(k1, t)
    if k0 != k1:   # viaje: distancia en log para que no se sienta lineal, y un arco por encima
        n0, n1 = np.linalg.norm(c0 - l0), np.linalg.norm(c1 - l1); look = l0 * (1 - a) + l1 * a
        dirv = (c0 - l0) / n0 * (1 - a) + (c1 - l1) / n1 * a; dirv /= np.linalg.norm(dirv)
        dist = math.exp(math.log(n0) * (1 - a) + math.log(n1) * a) * (1 + .9 * math.sin(math.pi * a) * (np.linalg.norm(l1 - l0) > 2))
        c = look + dirv * dist
    else: c, look = c0, l0
    fw = look - c; fw /= np.linalg.norm(fw); R = np.cross(fw, [0, 0, 1]); R /= np.linalg.norm(R); U = np.cross(R, fw)
    rl = .05 * math.sin(TAU * t / D); R, U = R * math.cos(rl) + U * math.sin(rl), U * math.cos(rl) - R * math.sin(rl)
    pw = S0 + c * K
    return F32(np.concatenate([pw, R, U, fw, [W * 1.25, W * .5, H * .53]]))

def proy(cam, P): d = np.asarray(P) - cam[:3]; z = d @ cam[9:12]; return cam[13] + cam[12] * (d @ cam[3:6]) / z, cam[14] - cam[12] * (d @ cam[6:9]) / z, z
MAPA = False
def escena(t):
    global MAPA
    G0.init()
    if not MAPA: L.mapa(6000000); MAPA = True
    cam = camara(t); o = np.zeros((H, W, 3), np.float32)
    k = .5; w, h = int(W * k), int(H * k); v = np.zeros((h, w, 3), np.float32)
    L.volumen(fp(v), w, h, f(k), fp(cam), f(.30), f(1.0), 90); v = cv2.GaussianBlur(v, (0, 0), .8); o += cv2.resize(v, (W, H), interpolation=cv2.INTER_CUBIC).clip(0) * 1.2
    L.estrellas(fp(o), W, H, fp(cam), f(.9), f(1.4), f(.05))
    sw = S0; esf = [(*sw, RSOL * K)]; P = [S0 + ppos(i, t) * K for i in range(8)]
    for i in range(8): esf.append((*P[i], PL[i][3] * K))
    E = F32(esf)
    # órbitas: anillo tenue completo + estela brillante detrás de cada planeta
    for i in range(8):
        a0 = ang(i, t); r = PL[i][2]
        th = a0 - np.linspace(0, TAU, 900); pts = np.stack([np.cos(th) * r, np.sin(th) * r, 0 * th], 1) * K + S0
        al = np.full(900, .28)
        L.estela(fp(o), W, H, fp(cam), fp(F32(np.concatenate([pts, al[:, None], np.full((900, 1), .03 * K)], 1))), 900, fp(F32(COL[i])), fp(E), len(E), f(2.2), f(.75))
        span = min(.55 * TAU, TAU * 2.2 / (AÑO * PL[i][4]) * 3)
        u = np.linspace(0, 1, 700) ** 1.4; th = a0 - u * span; pts = np.stack([np.cos(th) * r, np.sin(th) * r, 0 * th], 1) * K + S0
        g = (1 - u) ** 1.3 * 1.0; wd = PL[i][3] * K * (.65 - .35 * u)
        L.estela(fp(o), W, H, fp(cam), fp(F32(np.concatenate([pts, g[:, None], wd[:, None]], 1))), 700, fp(F32(COL[i])), fp(E), len(E), f(3.2), f(1.5))
    zS = proy(cam, sw)[2]; zs = [proy(cam, p)[2] for p in P]
    def pinta(i):
        p = PL[i]; ring = i in (5, 6); tx = G0.TX[p[1]]; an = (G0.TX['anillo'] if i == 5 else G0.TX['anillo_u']) if ring else None
        r0, r1 = (1.24, 2.30) if i == 5 else (1.36, 1.56)
        L.planeta(fp(o), W, H, fp(cam), fp(F32(P[i])), f(p[3] * K), fp(F32(eje(i))), f(giro(i, t)), fp(tx), tx.shape[1], tx.shape[0], fp(F32(sw)),
                  fp(an) if ring else None, len(an) if ring else 0, f(r0), f(r1), fp(F32(p[8])), f(1.0))
    orden = sorted(range(8), key=lambda i: -zs[i])
    for i in orden:                      # los que están detrás del Sol: antes, para que el Sol los tape
        if zs[i] > zS and zs[i] > .0005: pinta(i)
    L.sol(fp(o), W, H, fp(cam), f(sw[0]), f(sw[1]), f(sw[2]), f(RSOL * K), f(t * .6), f(1.0))
    for i in orden:
        if .0005 < zs[i] <= zS: pinta(i)
    return o, cam, P

def pelicula(o, t):
    b = np.zeros_like(o); s = np.minimum(o, 12)
    for z, w in [(2, .06), (4, .055), (8, .05), (16, .05), (32, .04)]:
        a = cv2.resize(s, (W // z, H // z), interpolation=cv2.INTER_AREA); a = cv2.GaussianBlur(np.maximum(a - .3, 0), (0, 0), 3.0); b += cv2.resize(a, (W, H), interpolation=cv2.INTER_LINEAR) * w
    x = (o + b) * .95; x = x * (2.51 * x + .03) / (x * (2.43 * x + .59) + .14); return np.clip(x, 0, 1) ** (1 / 2.2)

# ---------------- textos
A, N, CH, CS = 'BarlowCondensed-ExtraBold', 'BarlowCondensed-Bold', 'ChakraPetch-Bold', 'ChakraPetch-SemiBold'
Fo = G0.Fo; GO = (255, 200, 92); B = (255, 255, 255)
def capa(lineas, y0, anchor='lm', x=72):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); m = Image.new('L', (W, H), 0); dm = ImageDraw.Draw(m); y = y0
    for s, c, fn, z in lineas:
        dm.text((x, y), s, font=Fo(fn, z), fill=255, anchor=anchor, stroke_width=6); y += int(z * 1.05)
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sh.putalpha(m.filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * .8))); im.alpha_composite(sh)
    d = ImageDraw.Draw(im); y = y0
    for s, c, fn, z in lineas: d.text((x, y), s, font=Fo(fn, z), fill=c + (255,), anchor=anchor); y += int(z * 1.05)
    return im
@lru_cache(None)
def titulo(): return capa([('ASÍ GIRA', B, A, 130), ('CADA PLANETA', GO, A, 150), ('(y uno lo hace al revés)', B, N, 64)], 300)
@lru_cache(None)
def cta(): return capa([('SÍGUENOS', GO, A, 190), ('para más vídeos así', B, N, 96)], 1180)
@lru_cache(None)
def cta2(): return capa([('y guarda el vídeo para verlo con sonido', B, N, 62), ('¿En qué planeta caemos', GO, A, 88), ('en el siguiente vídeo?', GO, A, 88)], 1310)
@lru_cache(None)
def ficha(i):
    p = PL[i]; h, c, l1, l2 = HERO[i]; hz = min(138, int(138 * 800 / Fo(A, 138).getlength(h)))
    return capa([(p[0], B, A, 96), (h, c, A, hz), ('', B, N, 14), (l1, B, N, 66), (l2, B, N, 66)], 240)
@lru_cache(None)
def brillo():
    c = chip(1); w, h = c.size; im = Image.new('RGBA', (w + 60, h + 60), (0, 0, 0, 0)); m = Image.new('L', im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((30, 30, w + 28, h + 28), 22, outline=255, width=12)
    g = m.filter(ImageFilter.GaussianBlur(13)).point(lambda v: min(255, v * 4)); col = Image.new('RGBA', im.size, HERO[1][1] + (255,)); col.putalpha(g); im.alpha_composite(col)
    d = ImageDraw.Draw(im); d.rounded_rectangle((30, 30, w + 28, h + 28), 22, outline=(255, 210, 180, 255), width=4); return im
@lru_cache(None)
def chip(i):
    s = PL[i][9]; fn = Fo(CH, 46); l = int(fn.getlength(s)); im = Image.new('RGBA', (l + 60, 84), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((2, 2, l + 56, 80), 20, fill=(8, 10, 16, 175), outline=HERO[i][1] + (255,), width=3); d.text((30, 42), s, font=fn, fill=(255, 255, 255, 255), anchor='lm'); return im
@lru_cache(None)
def pie(): return capa([('Giros a velocidad real entre planetas · órbitas aceleradas · tamaños no a escala', (210, 210, 220), CS, 24)], 1560)
def fade(im, a):
    if a >= .995: return im
    im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * max(0, a)))); return im
def textos(im, t):
    a = (1 - ss(3.3, 3.9, t)) if t < D / 2 else ss(D - .65, D - .03, t)
    if a > 0: im.alpha_composite(fade(titulo(), a))
    for i, c in enumerate(CEN):
        a = ss(c - 2.2, c - 1.6, t) * (1 - ss(c + 1.9, c + 2.4, t))
        if a <= 0: continue
        im.alpha_composite(fade(ficha(i), a), (0, int((1 - a) * 20))); im.alpha_composite(fade(chip(i), a), (72, 690 + int((1 - a) * 20)))
        if i == 1: im.alpha_composite(fade(brillo(), a * (.15 + .85 * (.5 + .5 * math.sin(t * 6.0)) ** 1.5)), (72 - 30, 690 - 30 + int((1 - a) * 20)))
    a = ss(CEN[-1] + 2.5, CEN[-1] + 3.0, t) * (1 - ss(D - 1.15, D - .7, t))
    if a > 0: im.alpha_composite(fade(cta(), a))
    im.alpha_composite(fade(pie(), .9))

def guias(u):
    """eje de giro y flecha del sentido de giro, en 3D sobre el planeta que se visita"""
    ov = np.zeros((H, W, 3), np.float32); tx = []
    for i, c in enumerate(CEN):
        a = ss(c - 1.5, c - .8, u) * (1 - ss(c + 1.7, c + 2.2, u))
        if a <= 0: continue
        cam = camara(u); C = S0 + ppos(i, u) * K; R = PL[i][3] * K; e = eje(i); sg = 1   # mismo sentido que la textura (respecto a su eje)
        cpos = cam[:3]; cx, cy, cz = proy(cam, C); rho = R * cam[12] / cz
        def vis(P):
            q = P - C; x, y, z = proy(cam, P)
            if np.linalg.norm(q) < R * 1.001: return False, x, y
            if q @ (cpos - C) < 0 and math.hypot(x - cx, y - cy) < rho: return False, x, y
            return z > 0, x, y
        col = np.array(HERO[i][1][::-1], np.float32) / 255 * 1.3 * ((1 + .7 * math.sin(u * 6.0)) if i == 1 else 1); colA = np.array([1, 1, 1], np.float32)
        # eje
        pts = [C + e * R * k for k in np.linspace(-1.75, 1.75, 140)]
        prev = None
        for P in pts:
            v, x, y = vis(P)
            if v and prev is not None: cv2.line(ov, (int(prev[0] * 8), int(prev[1] * 8)), (int(x * 8), int(y * 8)), (colA * .9 * a).tolist(), 3, cv2.LINE_AA, 3)
            prev = (x, y) if v else None
        tp = proy(cam, C + e * R * 1.9); tx.append((tp[0], tp[1], f'eje {PL[i][6]:.0f}°'.replace('.', ','), a))
        # flecha: anillo en el ecuador, rayas que fluyen en el sentido del giro
        rr = R * (2.6 if i == 5 else 1.8 if i == 6 else 1.32)
        b1 = np.cross(e, [0.3, 0.5, 0.8]); b1 /= np.linalg.norm(b1); b2 = np.cross(e, b1)
        dcam = cpos - C; fr = math.atan2(dcam @ b2, dcam @ b1)
        ph = np.linspace(fr - 2.3, fr + 2.3, 260); flow = u * 1.6 * sg
        prev = None; last = None
        for k, f_ in enumerate(ph):
            P = C + rr * (math.cos(f_) * b1 + math.sin(f_) * b2); v, x, y = vis(P)
            dash = (math.sin((f_ - flow) * 9) > -.2); w_ = min(1, (k / 30), (259 - k) / 30)
            if v and prev is not None and dash: cv2.line(ov, (int(prev[0] * 8), int(prev[1] * 8)), (int(x * 8), int(y * 8)), (col * a * w_).tolist(), 6, cv2.LINE_AA, 3)
            prev = (x, y) if v else None
        # punta de flecha en el extremo hacia el que gira
        f1 = fr + 1.25 * sg; P1 = C + rr * (math.cos(f1) * b1 + math.sin(f1) * b2); dv = sg * (-math.sin(f1) * b1 + math.cos(f1) * b2)
        v1, x1, y1 = vis(P1); x2, y2, _ = proy(cam, P1 + dv * rr * .25)
        if v1:
            dx, dy = x2 - x1, y2 - y1; n = math.hypot(dx, dy) + 1e-6; dx, dy = dx / n, dy / n; L_ = 34
            tri = np.array([[x1 + dx * L_, y1 + dy * L_], [x1 - dy * L_ * .6, y1 + dx * L_ * .6], [x1 + dy * L_ * .6, y1 - dx * L_ * .6]]) * 8
            cv2.fillPoly(ov, [tri.astype(np.int32)], (col * a).tolist(), cv2.LINE_AA, 3)
    ov = ov + cv2.GaussianBlur(ov, (0, 0), 9) * 1.4
    return ov[..., ::-1], tx

def render(t):   # t en [0, D + XF): lo que pasa de verdad
    o, cam, P = escena(t); return pelicula(o, t)
def cuadro(u):
    """fotograma del bucle: en los primeros XF s se funde lo que sigue tras D (mismo encuadre del Sol)"""
    x = render(u + D) * 0 if False else None
    if u < XF:
        a = ss(0, XF, u); x = render(u) * a + render(u + D) * (1 - a); tt = u
    else: x = render(u); tt = u
    x = x + np.random.default_rng(int(u * FPS)).normal(size=(H, W, 1)).astype(np.float32) * .006
    ov, tx = guias(u); x = 1 - (1 - np.clip(x, 0, 1)) * (1 - np.clip(ov, 0, 1))
    im = Image.fromarray((np.clip(x, 0, 1) * 255 + .5).astype(np.uint8)).convert('RGBA')
    if tx:
        d = ImageDraw.Draw(im)
        for x_, y_, s_, a_ in tx:
            if 40 < x_ < W - 40 and 40 < y_ < H - 40: d.text((x_ + 14, y_), s_, font=Fo(CS, 34), fill=(255, 255, 255, int(230 * a_)), anchor='lm', stroke_width=3, stroke_fill=(0, 0, 0, int(160 * a_)))
    textos(im, u if u >= XF else u)
    return np.asarray(im.convert('RGB'))

if __name__ == '__main__':
    if sys.argv[1] == 'render':
        a, b, p, r = map(int, sys.argv[2:6]); os.makedirs('build/g', exist_ok=True)
        for n in range(a, b)[r::p]:
            q = f'build/g/{n:04d}.jpg'
            if not os.path.exists(q): cv2.imwrite(q + '.t.jpg', cuadro(n / FPS)[..., ::-1], [1, 95]); os.replace(q + '.t.jpg', q); print(n, flush=True)
    else:
        import time
        for x in sys.argv[1:]:
            a = time.time(); im = cuadro(float(x)); cv2.imwrite(f'build/q_{float(x):05.2f}.jpg', im[..., ::-1], [1, 90]); print(x, round(time.time() - a, 2), 's', flush=True)
