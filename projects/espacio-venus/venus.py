"""Caes en Venus… y llueve ácido — reel 9:16, 62 s, sin voz.
python3 venus.py prueba T [T …]        -> build/p_T.jpg
python3 venus.py render ini fin paso resto -> build/f/NNNN.jpg
python3 venus.py audio                  -> build/audio.wav
python3 venus.py montaje                -> out/venus_reel.mp4
Motores: j/ (nubes y planeta, de Júpiter) y m/ (suelo, de Mercurio) con cielo naranja y niebla."""
import numpy as np, cv2, sys, os, math, subprocess, importlib, ctypes as ct
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from functools import lru_cache
from scipy.interpolate import PchipInterpolator as Pch
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); os.makedirs('build', exist_ok=True)
W, H, FPS, DUR = 1080, 1920, 24, 62.0
RH = int(os.environ.get('RH', 1280))          # alto de render (se escala a 1920)
FD = HERE + '/../../assets/fonts/'
def sm(a, b, x): x = min(1, max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x)
eo = lambda k: 1 - (1 - min(1, max(0, k))) ** 3

# ---------------- motores
def carga(sub):
    for k in ('escena', 'tiempo'): sys.modules.pop(k, None)
    sys.path.insert(0, HERE + '/' + sub); m = importlib.import_module('escena'); sys.path.pop(0)
    for k in ('escena', 'tiempo'): sys.modules.pop(k, None)
    return m
JE = carga('j'); ME = carga('m')

# ---------------- guion
CUT_NUBES, CUT_SUELO, TOQUE = 8.0, 26.0, 30.6
_tsp = Pch([0, 4.2, 6.5, 8.0], [0, 3.0, 6.8, 9.6])
def t_jup(T):                                   # tiempo del motor de Júpiter
    if T < CUT_NUBES: return float(_tsp(T))
    return 9.6 + (T - CUT_NUBES) * 1.13
FLASH = [(21.2, (-9, -4, 26)), (22.5, (14, -9, 30)), (23.4, (-3, -14, 17)), (24.1, (-15, -10, 36))]
JE.FLASH = FLASH
JE.RESP = [(.1, 1.0, 1.4), (2.7, .9, 1.3), (5.3, .6, .9), (31.6, 1.2, 1.6), (35.2, 1.3, 1.8), (39.0, 1.2, 1.7), (43.4, 1.4, 1.9), (48.0, 1.3, 1.8), (52.4, 1.2, 1.7), (56.6, 1.4, 2.0)]
ME.RESP = JE.RESP
# altitud real (km) para el marcador
_alt = Pch([8, 10, 12, 16, 18, 20, 24, 26, 28, 29.8, TOQUE], [120, 80, 70, 58, 55, 52, 48, 42, 14, 1.2, 0])
def altitud(T):
    if T < CUT_NUBES: return math.exp(np.interp(T, [0, 8], [math.log(38000), math.log(120)]))
    return max(0., float(_alt(min(T, TOQUE))))
VA = [(0, 465, 92.1), (10, 385, 47.4), (20, 302, 22.5), (30, 222, 9.85), (40, 143, 3.5), (50, 75, 1.07), (55, 27, .53), (60, -10, .236), (70, -43, .0369), (80, -76, .0048), (90, -104, .00037), (100, -112, 2.7e-5), (120, -120, 1e-7)]
def atm(z):
    z = min(z, 120); a = [q[0] for q in VA]
    return float(np.interp(z, a, [q[1] for q in VA])), float(math.exp(np.interp(z, a, [math.log(q[2]) for q in VA])))

# ---------------- render 3D
class JR(JE.R):
    def __init__(s, h, threads=4):
        s.h = h; s.w = h * 9 // 16; s.L = ct.CDLL(HERE + '/j/build/motor.so'); s.A, s.B = JE.noise_tex(); s.n = threads
        from concurrent.futures import ThreadPoolExecutor; s.pool = ThreadPoolExecutor(threads)
        m = cv2.imread(HERE + '/build/venus.jpg')[:, :, ::-1].astype(np.float32) / 255
        g = m.mean(2, keepdims=True); g2 = m.mean(2, keepdims=True); m = g2 + (m - g2) * .45; m = np.clip(g.mean() + (m - g.mean()) * 2.0, 0, 1); m = np.clip(m + (m - cv2.GaussianBlur(m, (0, 0), 3)) * .9, 0, 1)
        s.M = np.ascontiguousarray(m ** 2.0 * .85 * np.array([1.06, .94, .74], np.float32))
    def giro(s, T): pass
JRr = None; MRr = None
def espacio_nubes(T):
    global JRr
    if JRr is None: JRr = JR(RH)
    r = JRr; r.T = T; r.fr = int(T * FPS); t = t_jup(T)
    k = 0 if t < 9.6 else 1
    im, c = r.seg(t, k)
    if 9.6 - .4 <= t < 9.6 + .4:   # fundido entre espacio y nubes
        o = r.seg(t, 1 - k)[0]; a = sm(9.2, 10.0, t); im = (im if k == 1 else o) * a + (o if k == 1 else im) * (1 - a)
    if k == 1 or t > 9.2:          # nubes beige -> ácido amarillo
        a = sm(9.2, 10.0, t); lum = im.mean(2, keepdims=True)
        ven = lum ** .95 * np.array([1.32, 1.06, .62], np.float32) * 1.15
        dk = 1 - .25 * sm(18, 25, T)   # se oscurece al bajar
        im = im * (1 - a) + ven * a * dk
    return im, c, t, k

# superficie: cámara a ras de suelo
X0, Z0 = 41.3, 118.6
def camsuelo(T):
    if T < TOQUE:     # descenso final en la neblina
        q = (T - CUT_SUELO) / (TOQUE - CUT_SUELO); hgt = math.exp(np.interp(q, [0, .55, 1], [math.log(1.4), math.log(.12), math.log(.0017)]))
        x, z = X0 - .03 * (1 - q), Z0 - .55 * (1 - q) ** 2
        look = ME.pol(math.radians(8 + 10 * (1 - q)), math.radians(-62 + 50 * sm(.35, 1, q)))
        fov = 74; roll = .08 * math.sin(T * .9) * (1 - q); sh = (JE.wob(T, 1) * .004, JE.wob(T, 4) * .004)
    else:
        q = T - TOQUE; im = math.exp(-q / .18) * math.sin(min(q, 1) * 40) * .0005
        hgt = .0017 + im - .0004 * math.exp(-q / .35) * (q < 1.5)
        x, z = X0, Z0
        yaw = np.interp(T, [TOQUE, 34, 38, 42, 46, 50, 54, 58, 62], [18, 10, -8, -22, -30, -12, 6, 20, 26])
        pit = np.interp(T, [TOQUE, 31.6, 33, 38, 44, 48, 52, 57, 62], [-12, -18, -10, -6, -14, -24, -9, -4, -2])
        hgt += salto(T) / 1000
        ws = sm(SALTO - .8, SALTO, T) * (1 - sm(SALTO + 2.6, SALTO + 3.4, T)); pit = pit * (1 - ws) + (-58 + 6 * math.sin((T - SALTO) * 1.3)) * ws
        wp = sm(47.4, 48.3, T) * (1 - sm(53.0, 54.2, T))
        if wp > 0:
            pp = sonda_pos(T); tp = math.degrees(math.atan2(pp[1] + .6, math.hypot(pp[0], pp[2]))) - 6
            yaw = yaw * (1 - wp) + (-14) * wp; pit = pit * (1 - wp) + tp * wp
        look = ME.pol(math.radians(yaw), math.radians(pit)); fov = 72; roll = .025 * math.sin(T * .5)
        r = 1 + 9 * math.exp(-q / .25); sh = (JE.wob(T, 1) * .0018 * r, JE.wob(T, 4) * .0018 * r)
    g = ME.suelo(x, z, .0015); return (x, g + hgt, z), look, fov, roll, sh
SUN = None
# salto: velocidad inicial 3,6 m/s, gravedad de Venus 8,87 m/s², freno del aire denso (65 kg/m³)
SALTO = 40.4
def _salto():
    ts = [0.]; ys = [0.]; v = 3.6; y = 0.; dt = 1 / 480
    while y >= 0:
        a = -8.87 - .33 * v * abs(v); v += a * dt; y += v * dt; ts.append(ts[-1] + dt); ys.append(max(y, 0))
    return np.array(ts), np.array(ys)
_ST, _SY = _salto()
def salto(T):   # altura de los pies en metros (con agacharse antes y amortiguar al caer)
    q = T - SALTO; dur = _ST[-1]
    if q < -.45 or q > dur + .6: return 0.
    if q < 0: return -.16 * math.sin(math.pi * (q + .45) / .45 * .5) ** 2 if q < -.2 else -.16 * (1 - sm(-.2, 0, q))
    if q <= dur: return float(np.interp(q, _ST, _SY))
    return -.12 * math.sin(math.pi * min(1, (q - dur) / .6))
SONDA_T0, SONDA_TOQUE = 48.5, 49.9
SONDA_P = None
def sonda_pos(T):   # metros, relativo a la cámara (y arriba)
    d = ME.pol(math.radians(-14), 0.); d = np.array(d) / np.linalg.norm(d)
    y = -1.7 + max(0., SONDA_TOQUE - T) * 5.2
    return np.array([d[0] * 8.0, y, d[2] * 8.0])
def superficie(T):
    global MRr
    if MRr is None: MRr = ME.R(RH, 4, 3 if RH <= 1280 else 2)
    pos, look, fov, roll, sh = camsuelo(T); x, y, z = pos
    c = ME.cam((0, 0, 0), look, fov=fov, roll=roll, sh=sh)
    S = ME.lugar(x, z, y, .26); S.sun[:] = ME.pol(math.radians(150), math.radians(62)); S.sunI = .30; S.amb = .55; S.lamp = 0.; S.hielo = 0.; S.hiB = 0.; S.sombra = .9 * sm(SALTO - .2, SALTO + .1, T) * (1 - sm(SALTO + 2.2, SALTO + 2.8, T)); S.expo = max(0., salto(T)); S.sx = 0.; S.sz = 0.; S.polo = 0.
    S.edgeOn = 0.
    return MRr.run('suelo', c, ME.T_, MRr.A, S, float(math.radians(6)), MRr.spp), c

def particulas(im, c, T, n, box, vel, col, th, seed, shut=.03):
    h, w = im.shape[:2]; lay = np.zeros((h, w, 3), np.float32)
    f, rr, u = [np.array(list(x)) for x in (c.f, c.r, c.u)]
    q = np.random.default_rng(seed); p = q.uniform(-box, box, (n, 3)); br = q.random(n) ** 2
    P0 = (p + vel * T * .8 + box) % (2 * box) - box; P1 = P0 - vel * shut
    pr = []
    for P in (P0, P1): z = P @ f; pr.append((np.stack([w / 2 + (P @ rr) / np.maximum(z, .05) / c.t * h / 2, h / 2 - (P @ u) / np.maximum(z, .05) / c.t * h / 2], -1), z))
    for i in range(n):
        z = pr[0][1][i]
        if z < .35 or pr[1][1][i] < .35 or z > box: continue
        a, b = pr[0][0][i], pr[1][0][i]
        if max(abs(a[0] - w / 2), abs(b[0] - w / 2)) > w * 2 or max(abs(a[1]), abs(b[1])) > h * 3 or math.hypot(a[0] - b[0], a[1] - b[1]) > h * .07: continue
        g = (1 - z / box) * (.25 + br[i]) * min(1, (z - .35) / .6)
        cv2.line(lay, tuple(int(v * 16) for v in a), tuple(int(v * 16) for v in b), tuple(float(v * g) for v in col), max(1, int(th * h / 1280 * 2.2 / z)), cv2.LINE_AA, 4)
    return im + lay + cv2.GaussianBlur(lay, (0, 0), h * .003) * .6

def rayos(im, T):
    h, w = im.shape[:2]; ov = np.zeros((h, w, 3), np.float32)
    for i, (a, p) in enumerate(FLASH):
        d = T - a
        if 0 <= d < .32:
            I = math.exp(-d / .07) + .6 * (d > .12) * math.exp(-(d - .12) / .07); q = np.random.default_rng(90 + i); lay = np.zeros((h, w, 3), np.float32)
            def bolt(x, y, ang, ln, th):
                pts = [(x, y)]
                for j in range(int(ln)):
                    ang += q.normal(0, .34); ang = ang * .90 + 1.57 * .10; x += math.cos(ang) * h * .017; y += math.sin(ang) * h * .017; pts.append((x, y))
                    if th > 1 and q.random() < .16: bolt(x, y, ang + q.choice([-1, 1]) * q.uniform(.4, .9), ln * .35, th * .45)
                cv2.polylines(lay, [np.int32(np.array(pts) * 16)], False, (1, 1, 1), max(1, int(th * h / 1280 + .5)), cv2.LINE_AA, 4)
            bolt(w * (.5 + p[0] * .022), h * .2, 1.5, 32, 3.2)
            ov += (lay * 5 + cv2.GaussianBlur(lay, (0, 0), h * .006) * 5 + cv2.GaussianBlur(lay, (0, 0), h * .03) * 6) * np.array([1.0, .86, .62], np.float32) * I
            im = im * (1 + .9 * I * np.array([1.0, .85, .6], np.float32))
    return im + ov

def grade(im, T, cielo_dentro):
    h, w = im.shape[:2]
    ex = np.interp(T, [0, 7.5, 8.5, 12, 20, 25, 26, 27, 30, 31, 62], [1.0, 1.0, .95, 1.0, 1.1, 1.25, 1.0, 1.15, 1.25, 1.05, 1.05])
    im = np.maximum(im, 0) * ex
    s4 = cv2.resize(im, (w // 4, h // 4), interpolation=cv2.INTER_AREA); b = np.minimum(np.maximum(s4 - .75, 0), 4)
    bl = sum(cv2.GaussianBlur(b, (0, 0), h / 4 * q) * g for q, g in ((.006, .35), (.025, .22), (.08, .14))); im = im + cv2.resize(bl, (w, h), interpolation=cv2.INTER_CUBIC)
    a, b_, c, d, e = 2.51, .03, 2.43, .59, .14; x = im * .78; x = np.clip(x * (a * x + b_) / (x * (c * x + d) + e), 0, 1) ** (1 / 2.2)
    if not hasattr(grade, 'vg'):
        yy, xx = np.mgrid[0:h, 0:w]; grade.vg = (1 - .30 * np.clip(np.hypot((xx - w / 2) / w * 1.1, (yy - h / 2) / h) * 1.45 - .35, 0, 1) ** 1.5)[..., None].astype(np.float32)
        X = (xx - w / 2) / (w / 2); Y = (yy - h * .5) / (h / 2); e = np.sqrt((np.abs(X) / 1.10) ** 3.4 + (np.abs(Y) / 1.045) ** 3.4 + 1e-6)
        grade.vis = (1 - np.clip((e - .90) / .12, 0, 1) ** 1.3).astype(np.float32); grade.edge = (np.exp(-((e - .905) / .012) ** 2) * np.clip(.4 - Y * .5 - X * .5, 0, 1)).astype(np.float32)
        A = JE.noise_tex()[0]; grade.fogm = (np.clip((Y - .42) * 1.7, 0, 1) ** 1.4 * (.75 + .5 * cv2.GaussianBlur(cv2.resize(A[20], (w, h), interpolation=cv2.INTER_CUBIC), (0, 0), h / 30))).astype(np.float32)
    v = float(np.interp(T, [0, 6.8, 9.5, 29.5, 31.2, 62], [1, 1, 0, 0, 1, 1]))   # visera del casco
    x = x * grade.vg; x = x * (1 - v * (1 - grade.vis))[..., None] + v * (grade.edge * .12)[..., None] * np.array([1., .85, .6], np.float32)
    fog = JE.vaho(T) * v * .5; x = x * (1 - (grade.fogm * fog)[..., None]) + (grade.fogm * fog)[..., None] * np.array([.75, .62, .48], np.float32)
    return x

def calor(x, T):   # el aire tiembla sobre el suelo a 465 °C
    if T < TOQUE - 1: return x
    h, w = x.shape[:2]; a = sm(TOQUE - 1, TOQUE + 2, T) * h / 1280 * 2.4
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); m = np.clip((yy / h - .35) * 2, 0, 1)
    return cv2.remap(x, xx + a * m * np.sin(yy / (h / 70) + T * 6.5) * np.sin(xx / (w / 9) + T * 1.3), yy + a * .7 * m * np.sin(xx / (w / 40) + T * 4.7), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

def venera(im, c, T):
    """Venera 13 cae con su paracaídas, toca suelo, suelta el paracaídas, se pone al rojo y se quema"""
    global JRr
    if JRr is None: JRr = JR(RH)
    r = JRr
    h, w = im.shape[:2]; pp = sonda_pos(T).astype(np.float32)
    sw = .12 * math.sin(T * 2.1) * (T < SONDA_TOQUE); a = np.array([[math.cos(sw), -math.sin(sw), 0], [math.sin(sw), math.cos(sw), 0], [0, 0, 1]], np.float32)
    c2 = JE.Cam((ct.c_float * 3)(0, 0, 0), c.r, c.u, c.f, c.t)
    r.h, r.w = h, w; pr = r.run('probe', 4, c2, pp, a.ravel().copy(), r.A, r.B); al = pr[..., 3:]
    F = np.array(list(c.f)); Rr = np.array(list(c.r)); U = np.array(list(c.u)); z = pp @ F
    py = h / 2 - (pp @ U) / z / c.t * h / 2; px = w / 2 + (pp @ Rr) / z / c.t * h / 2; rpx = .55 / z / c.t * h / 2
    if T > SONDA_TOQUE:   # el paracaídas se suelta y se aleja
        k = sm(SONDA_TOQUE + .1, SONDA_TOQUE + .7, T); yy = np.arange(h)[:, None, None]; al = al * (1 - k * (yy < py - rpx * .45))
    lit = pr[..., :3] * np.array([1.0, .66, .36]) * .55
    burn = sm(50.6, 52.4, T); char = sm(52.2, 53.6, T)
    hotc = np.array([1.9, .55, .12]) * (.7 + .3 * math.sin(T * 9)) * burn * (1 - .6 * char)
    lit = lit * (1 - .5 * burn) * (1 - .75 * char) + hotc * (al > .01)
    amb = cv2.GaussianBlur(im, (0, 0), h / 14); hz = math.exp(-z * .02)
    im = im * (1 - al) + (lit * hz + amb * al * (1 - hz))
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    if burn > 0:   # resplandor del metal al rojo
        g = np.exp(-((xx - px) ** 2 + (yy - py) ** 2) / (2 * (rpx * 1.8) ** 2))[..., None]; im = im + g * np.array([1.2, .35, .08]) * burn * (1 - .7 * char) * .6
    d = T - SONDA_TOQUE
    if 0 < d < 2.5:   # polvo al tocar suelo
        rr = rpx * (1.2 + 3 * d); g = np.exp(-((xx - px) ** 2 / (2 * rr ** 2) + (yy - py - rpx * .6) ** 2 / (2 * (rr * .35) ** 2)))[..., None]
        im = im * (1 - g * .5 * math.exp(-d / .8)) + g * np.array([.55, .34, .16]) * .5 * math.exp(-d / .8)
    if T > 50.8:   # humo que sube
        q = np.random.default_rng(77)
        for i in range(14):
            t0 = 50.8 + i * .32; dd = T - t0
            if dd < 0: continue
            cx = px + (q.normal() * .4 + dd * 1.4) * rpx; cy = py - rpx * (.4 + dd * 1.6); rr = rpx * (.5 + .7 * dd); op = .85 * math.exp(-dd / 2.4) * sm(0, .3, dd)
            g = np.exp(-((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * rr ** 2))[..., None]; im = im * (1 - g * op) + g * op * np.array([.10, .08, .065])
    return im

def escena(T):
    if T < CUT_SUELO - .6:
        im, c, t, k = espacio_nubes(T)
        if k == 1:
            ac = sm(11, 13, T) * (1 - sm(24, 25.6, T)); im = particulas(im, c, T, 420, 7., np.array([1.2, 17., -2.]), (.60 * ac, .46 * ac, .16 * ac), 2.3, 22)
        im = rayos(im, T)
    else:
        im, c = superficie(T)
        if T < CUT_SUELO + .6:   # paso de las nubes a la neblina
            a = sm(CUT_SUELO - .6, CUT_SUELO + .6, T); o = espacio_nubes(T)[0]; im = o * (1 - a) + im * a
        dust = sm(TOQUE, TOQUE + .2, T) * math.exp(-max(0, T - TOQUE) / 1.6)
        if dust > .01: im = particulas(im, c, T * .3, 300, 4., np.array([.5, 1.5, -.6]), (.9 * dust, .55 * dust, .25 * dust), 2.2, 31)
        fl = sm(.3, 1, 1 - abs(T - 46) / 3) * 0
        im = particulas(im, c, T, 160, 5., np.array([.6, .25, .9]), (.35, .22, .10), 1.6, 33, .05)
    if SONDA_T0 - .1 < T < 55.5: im = venera(im, c, T)
    x = grade(im, T, True); x = calor(x, T)
    return x

# ---------------- textos y marcador (mismo estilo que Kola, Júpiter y Mercurio)
A, N, CH, CS = 'BarlowCondensed-ExtraBold', 'BarlowCondensed-Bold', 'ChakraPetch-Bold', 'ChakraPetch-SemiBold'
Fo = lru_cache(None)(lambda n, s: ImageFont.truetype(FD + n + '.ttf', s))
G = (255, 200, 92); B = (255, 255, 255); RJ = (255, 120, 70)
CAP = [(0, 4.2, [('SI CAES EN VENUS', B, A, 118), ('¿TE QUEMAS', G, A, 156), ('O TE APLASTA?', G, A, 156)]),
       (4.5, 7.8, [('Es casi del tamaño', B, N, 90), ('de la Tierra…', B, N, 90), ('pero es un infierno', RJ, A, 120)]),
       (8.4, 12.0, [('A 70 km de altura:', B, N, 90), ('nubes de', B, N, 90), ('ÁCIDO SULFÚRICO', G, A, 132)]),
       (12.4, 16.0, [('¿Te quemaría? Sí:', B, N, 90), ('el ácido se come', G, A, 112), ('tu traje poco a poco', G, A, 112)]),
       (16.4, 20.0, [('A 55 km: unos 27 °C', G, A, 112), ('el sitio más parecido', B, N, 90), ('a la Tierra fuera de ella', B, N, 90)]),
       (20.4, 24.6, [('Y dentro de las nubes', B, N, 92), ('caen RAYOS', G, A, 150)]),
       (25.0, 29.4, [('Bajo las nubes', B, N, 92), ('nunca ves el Sol:', G, A, 124), ('todo es naranja', B, N, 92)]),
       (31.0, 35.0, [('AL TOCAR SUELO', B, N, 92), ('465 °C', RJ, A, 196), ('ahí se derrite el plomo', B, N, 92)]),
       (35.4, 39.4, [('¿Y la presión? 92 veces más:', B, N, 90), ('como estar a 900 m', G, A, 116), ('bajo el mar', G, A, 116)]),
       (39.8, 43.8, [('¿Y si intentas saltar?', B, N, 90), ('El aire es tan espeso', G, A, 112), ('que te frena', G, A, 112)]),
       (44.2, 48.4, [('¿Podrías quitarte el casco?', B, N, 90), ('NO: no hay oxígeno', G, A, 116), ('y te cocinas al instante', B, N, 90)]),
       (48.8, 53.0, [('La sonda Venera 13', B, N, 90), ('aguantó 127 minutos', G, A, 120), ('antes de freírse', B, N, 90)]),
       (53.4, 57.0, [('Y un día en Venus', B, N, 92), ('dura MÁS que su año', G, A, 124)]),
       (57.4, DUR + .1, [('SÍGUENOS', G, A, 196), ('para más vídeos así', B, N, 100)]),
       (59.0, DUR + .1, [('¿A qué planeta caemos mañana?', G, N, 80)])]
YD = {13: 1240, 14: 1520}; YC, XI, XD = 1330, 72, 868
@lru_cache(None)
def bloque(i):
    Lns = CAP[i][2]; Rr = []; T = []; tot = 0
    for s, c, f, z in Lns:
        while Fo(f, z).getlength(s) > XD - XI: z -= 2
        T.append((s, c, Fo(f, z), z)); tot += int(z * 1.03)
    y = YD.get(i, YC) - tot // 2; n = 0
    for s, c, f, z in T:
        x = XI
        for w in s.split(' '):
            l = f.getlength(w); P = 36; im = Image.new('RGBA', (int(l) + 2 * P, int(z * 1.35) + 2 * P), (0, 0, 0, 0)); m = Image.new('L', im.size, 0)
            ImageDraw.Draw(m).text((P, P + 5), w, font=f, fill=255, stroke_width=5)
            im.putalpha(m.filter(ImageFilter.GaussianBlur(9)).point(lambda v: int(v * .85))); ImageDraw.Draw(im).text((P, P), w, font=f, fill=c + (255,), stroke_width=1, stroke_fill=(0, 0, 0, 120))
            Rr.append((im, int(x) - P, int(y) - P, n)); x += l + f.getlength(' '); n += 1
        y += int(z * 1.03)
    return Rr, tot
@lru_cache(None)
def velo(h, yc):
    y, x = np.mgrid[0:H // 4, 0:W // 4]; m = np.exp(-((y * 4 - yc - 20) / (h * .66 + 110)) ** 2 - ((x * 4 - 430) / 560) ** 4) * 120
    return Image.fromarray(np.dstack([np.zeros_like(m)] * 3 + [m]).astype(np.uint8), 'RGBA').resize((W, H), Image.BILINEAR)
def fade(im, al):
    if al >= .995: return im
    im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * max(0, al)))); return im
def rotulos(im, t):
    act = [(i, a, b, *bloque(i), min(1, (b - t) / .22) if b < DUR else 1) for i, (a, b, L) in enumerate(CAP) if a <= t < b]
    for i, a, b, Rr, tot, out in act:
        if i != 14: im.alpha_composite(fade(velo(tot, YD.get(i, YC)), out * (1 if a == 0 else eo((t - a) / .35))))
    for i, a, b, Rr, tot, out in act:
        for w, x, y, n in Rr:
            k = 1 if a == 0 else eo((t - a - n * .06) / .28)
            if k > 0: im.alpha_composite(fade(w, k * out), (max(0, x), y + int((1 - k) * 34 - (1 - out) * 14)))
def es(v, d=0): return (f'{v:,.{d}f}').replace(',', 'X').replace('.', ',').replace('X', '.')
@lru_cache(None)
def sombra_hud():
    y, x = np.mgrid[0:560, 0:W].astype(np.float32); m = np.exp(-((x - 260) / 420) ** 4 - ((y - 300) / 160) ** 4) * 135
    return Image.fromarray(np.dstack([np.zeros_like(m)] * 3 + [m]).astype(np.uint8), 'RGBA').filter(ImageFilter.GaussianBlur(30))
def hud(im, T):
    on = sm(4.6, 5.4, T) * (1 - sm(56.8, 57.4, T))
    if on <= 0: return
    z = altitud(T); tc, p = atm(z)
    o = Image.new('RGBA', (W, 560), (0, 0, 0, 0)); o.alpha_composite(sombra_hud()); d = ImageDraw.Draw(o); X, Y = 72, 232
    k = min(1, max(0, (tc + 20) / 300)); C = tuple(int(a + (b - a) * k) for a, b in zip((150, 232, 255), (255, 130, 70)))
    d.rectangle((X, Y - 26, X + 7, Y + 2), fill=C + (255,)); d.text((X + 20, Y + 3), 'ALTITUD' if z > 0 else 'EN LA SUPERFICIE', font=Fo(CS, 34), fill=C + (255,), anchor='ls')
    s = (es(z) if z >= 10 else es(z, 1) if z >= .1 else '0') + ' km'; f = Fo(CH, 100); x = X; w0 = f.getlength('0')
    for ch in s:
        cw = w0 if ch.isdigit() else f.getlength(ch); d.text((x + (cw - f.getlength(ch)) / 2 if ch.isdigit() else x, Y + 108), ch, font=f, fill=(255, 255, 255, 255), anchor='ls', stroke_width=2, stroke_fill=(0, 0, 0, 160)); x += cw
    ps = es(p, 1) if p >= .95 else es(p, 2) if p >= .01 else '≈ 0'
    for j, (lb, v) in enumerate([('TEMPERATURA', f'{tc:.0f} °C'), ('PRESIÓN', f'{ps} bar' if p >= .01 else 'vacío')]):
        yy = Y + 170 + j * 54; d.text((X, yy), lb, font=Fo(CS, 32), fill=(200, 210, 220, 230), anchor='ls', stroke_width=2, stroke_fill=(0, 0, 0, 140))
        d.text((X + 270, yy), v, font=Fo(CH, 40), fill=(C if j == 0 else (255, 255, 255)) + (255,), anchor='ls', stroke_width=2, stroke_fill=(0, 0, 0, 140))
    d.text((X, Y + 272), 'Recreación con datos reales · sonido recreado', font=Fo(CS, 24), fill=(205, 200, 200, 175), anchor='ls')
    im.alpha_composite(fade(o, on), (0, 0))

def cuadro(T):
    x = escena(T)
    x = cv2.resize(x, (W, H), interpolation=cv2.INTER_LANCZOS4); x = x + (x - cv2.GaussianBlur(x, (0, 0), 1.6)) * .35
    x = x + np.random.default_rng(int(T * FPS)).normal(size=(H, W, 1)).astype(np.float32) * .010
    im = Image.fromarray((np.clip(x, 0, 1) * 255 + .5).astype(np.uint8)).convert('RGBA')
    hud(im, T); rotulos(im, T)
    return np.asarray(im.convert('RGB'))

# ---------------- sonido
def audio():
    from scipy.signal import butter, sosfilt
    sr = 48000; n = int(DUR * sr); t = np.arange(n) / sr; r = np.random.default_rng(4)
    bp = lambda x, lo, hi: sosfilt(butter(2, [lo, hi], 'band', fs=sr, output='sos'), x)
    lp = lambda x, fc: sosfilt(butter(2, fc, 'low', fs=sr, output='sos'), x)
    env = lambda P: np.interp(t, [a for a, b in P], [b for a, b in P])
    out = np.zeros((n, 2)); st = lambda x, d=900: np.stack([x, np.roll(x, d)], 1)
    # espacio: zumbido muy grave + el traje
    out += ((np.sin(2 * np.pi * 41 * t) * .06 + lp(r.normal(size=n), 90) * 1.5) * env([(0, .6), (5, 1), (7.5, 1), (9, 0)]))[:, None]
    # entrada: rugido del plasma y viento creciente
    ro = lp(r.normal(size=n), 260) * 6 + bp(r.normal(size=n), 300, 3000) * .5; out += st(ro * env([(5.5, 0), (7.6, .5), (8.6, .9), (10.5, .45), (13, .25), (25, .28), (26.5, .5), (30.4, .65), (30.7, 0)]), 600)
    # lluvia de ácido: siseo
    ac = bp(r.normal(size=n), 3000, 11000) * env([(11, 0), (13, .16), (24, .16), (25.6, 0)]); out += st(ac, 1500)
    # truenos
    for a, p in FLASH:
        i = int(a * sr); L = int(3.5 * sr); e = np.exp(-np.arange(L) / (.7 * sr)) * (1 - np.exp(-np.arange(L) / (.02 * sr)))
        x = lp(r.normal(size=L), 180) * e * 9 + bp(r.normal(size=L), 600, 4000) * np.exp(-np.arange(L) / (.12 * sr)) * .8
        out[i:i + L] += st(x, 300)[:len(out[i:i + L])]
    # golpe al tocar suelo
    i = int(TOQUE * sr); L = int(2.5 * sr); e = np.exp(-np.arange(L) / (.3 * sr)); x = np.sin(2 * np.pi * (36 + 30 * np.exp(-np.arange(L) / 3000)) * np.arange(L) / sr) * e * 1.2 + lp(r.normal(size=L), 500) * e * 4
    out[i:i + L] += x[:, None]; de = bp(r.normal(size=L), 900, 6000) * np.exp(-np.arange(L) / (.5 * sr)) * .3; out[i:i + L] += st(de, 700)
    # superficie: aire espesísimo, viento lento y grave; siseo del calor; crujidos del traje
    wd = lp(r.normal(size=n), 140) * 5 * (1 + .4 * np.sin(t * .4)) * env([(TOQUE, 0), (TOQUE + .5, .9), (DUR, .9)]); out += st(wd, 2400)
    hs = bp(r.normal(size=n), 4000, 12000) * env([(TOQUE, 0), (TOQUE + 1, .07), (DUR - 2, .07), (DUR, 0)]); out += st(hs, 1300)
    for a, ins, exh in JE.RESP:   # respiración dentro del casco
        for t0, du, g in ((a, ins, .10), (a + ins + .1, exh, .13)):
            i = int(t0 * sr); L = int(du * sr); e = np.sin(np.linspace(0, np.pi, L)) ** 1.5; x = bp(r.normal(size=L), 350, 2600) * e * g * (2.4 if t0 < 6 else 1.8 if t0 > 44 else 1)
            out[i:i + L] += x[:, None]
    cr = np.zeros(n); k = int((TOQUE + 1) * sr)
    while k < n - 9000:
        k += int(r.exponential(sr * 2.2)); L = int(r.integers(1500, 8000)); cr[k:k + L] += bp(r.normal(size=L), 1500, 5000) * np.exp(-np.arange(L) / (L / 5)) * r.uniform(.05, .2) if k + L < n else 0
    out += st(cr, 200)
    # Venera 13: crujido metálico grave
    i = int(49.2 * sr); L = int(3 * sr); x = np.sin(2 * np.pi * np.cumsum(np.interp(np.arange(L), [0, L], [180, 120])) / sr) * np.exp(-np.arange(L) / (.8 * sr)) * .15 * (1 + .5 * np.sin(np.arange(L) / sr * 37)); out[i:i + L] += st(x, 500)
    # cierre
    pad = (np.sin(2 * np.pi * 55 * t) + .5 * np.sin(2 * np.pi * 82.5 * t) + .3 * np.sin(2 * np.pi * 110 * t)) * env([(56.8, 0), (58.5, .10), (61, .10), (62, 0)]); out += pad[:, None]
    out *= env([(0, 0), (.15, 1), (DUR - .6, 1), (DUR, 0)])[:, None]
    out = out / np.abs(out).max() * .9
    import wave
    with wave.open('build/audio.wav', 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((out * 32767).astype(np.int16).tobytes())

if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'prueba':
        import time
        for x in sys.argv[2:]:
            a = time.time(); im = cuadro(float(x)); cv2.imwrite(f'build/p_{float(x):05.1f}.jpg', im[..., ::-1], [1, 90]); print(x, round(time.time() - a, 2), flush=True)
    elif m == 'render':
        a, b, p, r = map(int, sys.argv[2:6]); os.makedirs('build/f', exist_ok=True)
        for n in range(a, b)[r::p]:
            q = f'build/f/{n:04d}.jpg'
            if not os.path.exists(q): cv2.imwrite(q + '.t.jpg', cuadro(n / FPS)[..., ::-1], [1, 95]); os.replace(q + '.t.jpg', q); print(n, flush=True)
    elif m == 'audio': audio()
    elif m == 'montaje':
        os.makedirs('out', exist_ok=True)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', 'build/f/%04d.jpg', '-i', 'build/audio.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11',
                        '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', 'out/venus_reel.mp4'], check=True)
