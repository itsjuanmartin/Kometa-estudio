"""¿Y si caes hasta el centro de la Tierra? — reel 9:16, 58 s, sin voz (ASMR).
POV de cabeza: desde el espacio, el fuego de la entrada, las nubes, el suelo… y capa a capa hasta el centro.
python3 tierra.py prueba T [T …]          -> build/p_T.jpg
python3 tierra.py render ini fin paso resto -> build/f/NNNN.jpg
python3 tierra.py audio                    -> build/audio.wav
Motores: espacio-sol (Tierra y estrellas) y espacio-jupiter (nubes, magma, metal líquido)."""
import numpy as np, cv2, sys, os, math, importlib, ctypes as ct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from functools import lru_cache
from scipy.interpolate import PchipInterpolator as Pch
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); os.makedirs('build', exist_ok=True)
P = HERE + '/..'
W, H, FPS, DUR = 1080, 1920, 24, 58.0
RH = int(os.environ.get('RH', 1280)); RW = int(RH * float(os.environ.get('ASPECTO', '0.5625'))) // 2 * 2
FD = P + '/../assets/fonts/'; TEX = '/tmp/claude-0/s/074450258894/scratchpad/tex/'
def sm(a, b, x): x = min(1, max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x)
eo = lambda k: 1 - (1 - min(1, max(0, k))) ** 3
F32 = lambda x: np.ascontiguousarray(x, np.float32)

# ---------------- motores
sys.path.insert(0, P + '/espacio-venus/j'); JE = importlib.import_module('escena'); sys.path.pop(0); sys.modules.pop('escena', None)
LS = ct.CDLL(P + '/espacio-giro/build/motor.so'); fp = lambda a: a.ctypes.data_as(ct.POINTER(ct.c_float)); f = ct.c_float
class JR(JE.R):
    def __init__(s, h, threads=4):
        from concurrent.futures import ThreadPoolExecutor
        s.h = h; s.w = int(h * float(os.environ.get('ASPECTO', '0.5625'))) // 2 * 2; s.L = ct.CDLL(P + '/espacio-venus/j/build/motor.so'); s.A, s.B = JE.noise_tex(); s.n = threads; s.pool = ThreadPoolExecutor(threads)
_J = None
def J():
    global _J
    if _J is None: _J = JR(RH)
    return _J

# ---------------- guion (segundos)
T_NUB, T_SUE, T_IMP = 7.2, 10.4, 12.6         # nubes, suelo a la vista, impacto
# profundidad (km) en función del tiempo
_PZ = Pch([T_IMP, 14.6, 19.0, 21.5, 24.0, 28.0, 34.0, 41.0, 47.0, 48.5], [0, 12, 35, 150, 410, 660, 2900, 5150, 6330, 6371])
def prof(T): return 0. if T < T_IMP else float(_PZ(min(T, 48.5)))
CAPAS = [(0, 35, 'CORTEZA', (190, 160, 120)), (35, 660, 'MANTO SUPERIOR', (120, 190, 200)), (660, 2900, 'MANTO INFERIOR', (255, 110, 60)),
         (2900, 5150, 'NÚCLEO EXTERNO', (255, 170, 60)), (5150, 6371, 'NÚCLEO INTERNO', (255, 236, 170))]
# temperatura (°C), presión (atm), gravedad (g) según profundidad (modelo PREM simplificado)
_TZ = [(0, 15), (12, 180), (35, 500), (150, 1250), (410, 1500), (660, 1900), (2900, 3700), (5150, 5000), (6371, 5400)]
_PR = [(0, 1), (12, 3500), (35, 10000), (150, 50000), (410, 140000), (660, 240000), (2900, 1.36e6), (5150, 3.3e6), (6371, 3.6e6)]
_GR = [(0, 1.0), (660, 1.02), (2900, 1.09), (4000, .78), (5150, .45), (6371, 0.)]
ip = lambda z, T: float(np.interp(z, [a for a, b in T], [b for a, b in T]))
# altitud (km) antes del impacto
_AL = Pch([0, 3.6, 5.2, 6.4, T_NUB, 8.8, T_SUE, 11.6, T_IMP], [5700, 4300, 1900, 420, 100, 12, 2.2, .35, 0])
def alt(T): return float(_AL(min(T, T_IMP)))
# respiración dentro del casco: (inicio, inspira, espira)
RESP = [(.15, 1.05, 1.4), (3.0, 1.1, 1.6), (6.2, .8, 1.0), (9.0, .7, .9), (13.6, 1.0, 1.4), (17.4, 1.0, 1.4), (21.4, .9, 1.3), (25.2, .9, 1.3),
        (29.2, .8, 1.1), (33.0, .7, 1.0), (36.8, .7, 1.0), (40.6, .7, .9), (44.0, .8, 1.1), (48.2, 1.3, 1.9), (52.0, 1.2, 1.7), (55.6, 1.1, 1.6)]
JE.RESP = RESP

# ---------------- 1. la Tierra desde el espacio (motor de espacio-sol)
TXE = None
def tex_tierra():
    global TXE
    if TXE is None:
        lee = lambda n: cv2.imread(TEX + '8k_' + n + '.jpg') if os.path.getsize(TEX + '8k_' + n + '.jpg' if os.path.exists(TEX + '8k_' + n + '.jpg') else TEX + '2k_' + n + '.jpg') > 100000 and os.path.exists(TEX + '8k_' + n + '.jpg') else cv2.imread(TEX + '2k_' + n + '.jpg')
        d = lee('earth_daymap').astype(np.float32) / 255; c = cv2.cvtColor(lee('earth_clouds'), cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
        c = cv2.resize(c, (d.shape[1], d.shape[0])); d = np.clip(d + (d - cv2.GaussianBlur(d, (0, 0), 2)) * .6, 0, 1)
        im = d * (1 - c[..., None] * .9) + c[..., None] * .9 * .97
        TXE = F32(im[..., ::-1] ** 2.2)
    return TXE
S0 = np.array([8.2, 0., .42]); KE = 2e-4           # la Tierra dentro de la galaxia del motor (para la Vía Láctea de fondo)
SOL = np.array([.55, -.35, .76]); SOL /= np.linalg.norm(SOL)
MAPA = False
def camspace(T):
    a = alt(T) / 6371; r = 1 + a
    # punto debajo: se acerca al terminador iluminado; la mirada pasa de oblicua a vertical
    lat = .35 - .05 * sm(0, 7, T); lon = .55 + .03 * T
    n = np.array([math.cos(lat) * math.cos(lon), math.cos(lat) * math.sin(lon), math.sin(lat)])
    e = np.cross([0, 0, 1], n); e /= np.linalg.norm(e); nn = np.cross(n, e)
    p = n * r
    tilt = math.radians(np.interp(T, [0, 3.6, 6.0, T_NUB], [26, 22, 10, 2]))
    fw = -n * math.cos(tilt) + nn * math.sin(tilt); fw /= np.linalg.norm(fw)
    R = np.cross(fw, nn); R /= np.linalg.norm(R); U = np.cross(R, fw)
    rl = .06 * math.sin(T * .7) + .02 * math.sin(T * 2.1); R, U = R * math.cos(rl) + U * math.sin(rl), U * math.cos(rl) - R * math.sin(rl)
    sh = sm(5.2, 7.2, T) * .004; fw = fw + R * sh * math.sin(T * 41) + U * sh * math.sin(T * 37); fw /= np.linalg.norm(fw)
    return p, F32(np.concatenate([S0 + p * KE, R, U, fw, [RW * 1.15, RW * .5, RH * .5]]))
def espacio(T):
    global MAPA
    if not MAPA:
        d = os.getcwd(); os.chdir(P + '/espacio-giro'); LS.mapa(6000000); os.chdir(d); MAPA = True
    p, cam = camspace(T); o = np.zeros((RH, RW, 3), np.float32)
    k = .5; w, h = int(RW * k), int(RH * k); v = np.zeros((h, w, 3), np.float32)
    LS.volumen(fp(v), w, h, f(k), fp(cam), f(.30), f(1.0), 80); o += cv2.resize(cv2.GaussianBlur(v, (0, 0), .8), (RW, RH), interpolation=cv2.INTER_CUBIC).clip(0) * 1.1
    LS.estrellas(fp(o), RW, RH, fp(cam), f(.9), f(1.3), f(.05))
    tx = tex_tierra(); sp = S0 + SOL * 50
    LS.planeta(fp(o), RW, RH, fp(cam), fp(F32(S0)), f(KE), fp(F32([0, 0, 1])), f(.62), fp(tx), tx.shape[1], tx.shape[0], fp(F32(sp)), None, 0, f(1.2), f(2.3), fp(F32([.20, .48, 1.35])), f(1.0))
    # brillo azul de la atmósfera sobre el limbo (más grueso al acercarse)
    a = alt(T)
    if a < 800:
        g = sm(800, 120, a); yy = np.linspace(0, 1, RH)[:, None, None]
        o = o * (1 - g * .35) + g * np.array([.35, .55, .95], np.float32) * (.25 + .5 * (1 - yy)) * .5
    return o

# ---------------- 2. fuego de la entrada y nubes
def plasma(im, T):
    g = sm(5.0, 6.4, T) * (1 - sm(T_NUB + .2, T_NUB + 1.4, T))
    if g <= 0: return im
    h, w = im.shape[:2]
    if not hasattr(plasma, 'm'):
        yy, xx = np.mgrid[0:h, 0:w]; X = (xx - w / 2) / (w / 2); Y = (yy - h / 2) / (h / 2); r = np.sqrt(X ** 2 * .9 + Y ** 2)
        plasma.m = np.clip((r - .45) / .7, 0, 1).astype(np.float32); plasma.a = np.arctan2(Y, X).astype(np.float32); plasma.r = r.astype(np.float32)
    A = J().A; fl = cv2.resize(A[int(T * 24 * 3) % 128], (w, h), interpolation=cv2.INTER_CUBIC)
    fl2 = cv2.resize(A[(int(T * 24 * 3) + 40) % 128], (w, h), interpolation=cv2.INTER_CUBIC)
    m = plasma.m ** 1.4 * (.55 + .9 * fl) + .25 * np.exp(-((plasma.r - .2) / .5) ** 2) * fl2 * sm(6.2, 7.0, T)
    col = np.array([1.6, .62, .18], np.float32)[None, None] * m[..., None] * (2.4 * g) + np.array([1.4, 1.1, .8], np.float32) * (m ** 3)[..., None] * 2 * g
    fl_ = sm(6.9, T_NUB, T) * (1 - sm(T_NUB, T_NUB + .5, T)) * 2.5
    return im * (1 - .4 * g * plasma.m[..., None]) + col + fl_
def nubes(T):
    x = T - T_NUB + 1.0; r = J(); r.T = T; r.fr = int(T * FPS)
    y = -3.6 * x - .5 * x * x; fw = np.array([.22 * math.sin(x * .9), -1, .30 * math.cos(x * .7)])
    c, *_ = JE.cam([.4 * math.sin(x * .7), y, .4 * math.cos(x * .6)], fw, up=(0, 0, 1), fov=82, roll=.12 * x, sh=(JE.wob(T, 2) * .008, JE.wob(T, 5) * .008))
    im = r.run('fluido', 3, c, r.A, r.B, float(x * .45 + 30), .55, 1.0, r.fr)
    L = im.mean(2, keepdims=True); im = np.clip(L * 1.15, 0, None) ** 1.05 * np.array([.98, 1.0, 1.06], np.float32) + np.array([.04, .07, .14], np.float32) * (1 - np.clip(L, 0, 1))
    # al final se abre: aparece el suelo
    return im * 1.2, c

# ---------------- 3. el suelo se acerca (vista cenital, zoom infinito)
def smv(a, b, x): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
def hsh(cx, cy, k=0.): return (np.sin(cx * 12.9898 + cy * 78.233 + k * 37.719) * 43758.5453) % 1
# ---- imagen real del satélite Sentinel-2 (ESA/Copernicus, 10 m por píxel): campos de Burgos, 25 jul 2023, con cúmulos
SAT = {}
def sat():
    if not SAT:
        g = np.load('build/sat_suelo.npy'); n = np.load('build/sat_nubes.npy'); pg, pn = [g], [n]
        for _ in range(5): pg.append(cv2.pyrDown(pg[-1])); pn.append(cv2.pyrDown(pn[-1]))
        SAT['g'], SAT['n'] = pg, pn
    return SAT
P0 = (3360., 3206.)        # punto de caída (píxel de la imagen): un campo de cereal
FOVS = 64.
def vista(pyr, hkm, rot, cen=P0, interp=cv2.INTER_LINEAR):
    h, w = RH, RW; foot = 2 * hkm * math.tan(math.radians(FOVS) / 2) / .01; s = foot / h
    L = int(np.clip(math.floor(math.log2(max(s, 1))), 0, len(pyr) - 1)); sl = s / 2 ** L; c, sn = math.cos(rot) * sl, math.sin(rot) * sl
    cx, cy = cen[0] / 2 ** L, cen[1] / 2 ** L
    M = np.array([[c, -sn, cx - c * w / 2 + sn * h / 2], [sn, c, cy - sn * w / 2 - c * h / 2]], np.float32)
    return cv2.warpAffine(pyr[L], M, (w, h), flags=interp | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT), s
def detalle(hkm, rot):
    """detalle fotográfico (Poly Haven) multiplicado sobre el satélite cuando ya no da más resolución"""
    import tunel as TU
    h, w = RH, RW; foot = 2 * hkm * math.tan(math.radians(FOVS) / 2); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    c, sn = math.cos(rot), math.sin(rot); X = ((xx - w / 2) * c - (yy - h / 2) * sn) / h * foot; Y = ((xx - w / 2) * sn + (yy - h / 2) * c) / h * foot   # km
    out = np.ones((h, w, 3), np.float32); col = None; wc = 0.
    for per, nm in ((1.6, 'aerial_grass_rock'), (.40, 'aerial_rocks_02'), (.10, 'aerial_grass_rock'), (.025, 'aerial_rocks_02'), (.006, 'forest_ground_04'), (.0016, 'forest_ground_04')):
        pp = per / foot * h                      # píxeles por repetición
        k = smv(60, 300, pp) * (1 - smv(3000, 9000, pp))
        if k <= 0: continue
        pd, pn = TU.mat(nm); lod = math.log2(max(2048 / pp, 1)); L = int(min(lod, 6)); t = pd[L]; n = t.shape[0]
        smp = cv2.remap(t, ((X / per + .37 * per) % 1 * n).astype(np.float32), ((Y / per + .61) % 1 * n).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
        lu = smp.mean(2, keepdims=True); r = lu / (t.mean() + 1e-6)
        out *= 1 + (np.clip(r, .45, 1.7) - 1) * k * .55
        if per < .5: col = smp * k if col is None else col + smp * k; wc += k
    if col is not None: col = col / max(wc, 1e-6); wc = smv(.45, .08, hkm)
    return out, col, wc
def suelo(T):
    a = max(alt(T), .0009); rot = .22 * T + .3; S = sat()
    g, s = vista(S['g'], a, rot); col = (g.astype(np.float32) / 255) ** 2.2 * (1.35 - .35 * smv(3, .3, a))
    if s < 2.5:
        d, cl, wc = detalle(a, rot); col = col * d
        if cl is not None and wc > 0: col = col * (1 - wc) + cl * (.20 / (cl.mean() + 1e-6)) * wc
    if a > 2.05:     # capa de cúmulos reales a 2 km (con paralaje respecto al suelo)
        n, _ = vista(S['n'], a - 2.0, rot); al = n[..., 3:].astype(np.float32) / 255 * smv(2.05, 2.6, a); cn = (n[..., :3].astype(np.float32) / 255) ** 2.2 * 1.45
        col = col * (1 - al) + cn * al
    haze = sm(.8, 40, a); col = col * (1 - haze * .5) + np.array([.40, .55, .80], np.float32) * haze * .5
    sp = sm(T_SUE + .6, T_IMP, T)
    if sp > 0:     # desenfoque radial por la velocidad
        h, w = col.shape[:2]; acc = col.copy()
        for z in (1.012, 1.024, 1.038):
            M = cv2.getRotationMatrix2D((w / 2, h / 2), 0, 1 + (z - 1) * sp); acc += cv2.warpAffine(col, M, (w, h), borderMode=cv2.BORDER_REFLECT)
        col = acc / 4
    return col

# ---- el pozo: roca real capa a capa (Poly Haven, CC0), con la linterna del casco
VEL = 6.5                                     # unidades del pozo (radio 1) por segundo
_TPZ = np.linspace(T_IMP, 48.5, 4000); _ZPZ = _PZ(_TPZ)
def z_de_v(v, T): return np.interp(T_IMP + v / VEL, _TPZ, _ZPZ)   # v: profundidad visual absoluta de la pared
_POZO = None
def pozo():
    global _POZO
    import tunel as TU
    if _POZO is None: _POZO = TU.Pozo(RW, RH, 80.)
    return _POZO
def temp_rgb(k):   # incandescencia: rojo oscuro -> naranja -> amarillo
    k = np.clip(k, 0, 1.5)[..., None]
    return np.where(k < .5, np.array([.6, .05, .0]) * (k / .5) ** 1.5, np.where(k < 1, np.array([.6, .05, 0]) + (np.array([1.8, .55, .08]) - np.array([.6, .05, 0])) * (k - .5) / .5,
                    np.array([1.8, .55, .08]) + (np.array([2.6, 1.7, .7]) - np.array([1.8, .55, .08])) * (k - 1) / .5)).astype(np.float32)
def capas_roca(T):
    import tunel as TU
    # (desde km, hasta km, textura, tamaño, tinte, saturación, brillo, destellos)
    tabla = [(-1, .004, 'forest_ground_04', .9, (1, 1, 1), 1., .3, 0),
             (.004, 3.0, 'cliff_side', 1.6, (1, 1, 1), 1.05, .5, 0),
             (3.0, 20, 'rock_boulder_cracked', 1.3, (1, 1, 1), .9, .6, 0),
             (20, 35, 'rock_face', 1.2, (2.3, 2.25, 2.4), .55, .8, 0),
             (35, 140, 'marble_cliff_02', 1.4, (.78, .92, .62), .45, .7, 0),
             (140, 400, 'quarry_wall', 1.2, (.85, 1.0, 1.05), .7, 1.2, 1),
             (400, 680, 'marble_cliff_02', 1.3, (.30, .58, 1.55), .6, 1.2, 2),
             (680, 9000, 'rock_boulder_cracked', 1.2, (.55, .42, .38), .7, .4, 0)]
    def f(v):
        z = z_de_v(v, T); out = []
        for z0, z1, nm, esc, ti, sa, gl, dst in tabla:
            ez0 = max(.0008, z0 * .06); ez1 = max(.0008, z1 * .06)
            w = smv(z0 - ez0, z0 + ez0, z) * (1 - smv(z1 - ez1, z1 + ez1, z)) if z0 > -1 else (1 - smv(z1 - ez1, z1 + ez1, z))
            if w.max() <= .002: continue
            out.append((w.astype(np.float32), TU.mat(nm, ti, sa), esc, emis(T, dst), gl))
        return out
    return f
def emis(T, dst):
    def e(alb, v, uu, vv, lam, att):
        z = z_de_v(v, T); tc = np.interp(z, [a for a, b in _TZ], [b for a, b in _TZ])
        k = np.clip((tc - 600) / 2000, 0, 1.4) ** 1.5 * (.45 + .75 * smv(560, 760, z))   # brillo rojo creciente; fuerte bajo los 660 km
        lu = alb.mean(2); m = np.clip(1.25 - lu / (lu.mean() + 1e-6), 0, 1.6) ** 2.2   # grietas: brillan más
        o = temp_rgb(k * (.15 + 1.0 * m)) * (k[..., None] > 0) * 1.1
        if dst:   # destellos: diamantes (blanco) o cristales de ringwoodita (azul)
            N = 55.; cx, cy = np.floor(uu * N), np.floor(vv * N); hh = hsh(cx, cy, dst)
            fx, fy = uu * N - cx - .5, vv * N - cy - .5; d = np.sqrt(fx * fx + fy * fy)
            tw = .5 + .5 * np.sin(T * 9 + hh * 60)
            sp = (hh > .97) * np.exp(-(d / .13) ** 2) * tw * att * 16
            o = o + sp[..., None] * (np.array([1.0, 1.0, 1.1]) if dst == 1 else np.array([.45, .75, 1.6]))
        return o
    return e
def polvo(im, T, col, n=160, seed=3):
    """partículas que suben por el pozo al caer (motas iluminadas por la linterna o brasas)"""
    h, w = im.shape[:2]; lay = np.zeros((h, w), np.float32); q = np.random.default_rng(seed); f = h / 2 / math.tan(math.radians(40))
    an = q.random(n) * 6.283; rr = .15 + .8 * q.random(n); d0 = q.random(n) * 6; br = q.random(n) ** 2
    for i in range(n):
        d = (d0[i] - T * VEL) % 6 + .2; d1 = d + VEL / FPS * .8
        x0, y0 = w / 2 + math.cos(an[i]) * rr[i] / d * f, h / 2 + math.sin(an[i]) * rr[i] / d * f
        x1, y1 = w / 2 + math.cos(an[i]) * rr[i] / d1 * f, h / 2 + math.sin(an[i]) * rr[i] / d1 * f
        if not (-50 < x0 < w + 50 and -50 < y0 < h + 50): continue
        cv2.line(lay, (int(x0 * 16), int(y0 * 16)), (int(x1 * 16), int(y1 * 16)), float(br[i] * min(1, 1.5 / d)), max(1, int(3 / d)), cv2.LINE_AA, 4)
    return im + (lay[..., None] + cv2.GaussianBlur(lay, (0, 0), h * .004)[..., None]) * np.array(col, np.float32)
def roca_pozo(T):
    x = T - T_IMP; P = pozo(); z = prof(T)
    roll = .10 * x + .25 * math.sin(x * .3); tl = (.05 * math.sin(x * 1.1) + JE.wob(T, 2) * .02, .05 * math.cos(x * .8) + JE.wob(T, 5) * .02)
    off = (.18 * math.sin(x * .45), .18 * math.cos(x * .37))
    hot = sm(520, 900, z)
    im = P.render(VEL * x, capas_roca(T), roll=roll, tilt=tl, off=off, luz=1.15 * (1 - .6 * hot))
    im = polvo(im, T, (.9, .75, .55) if z < 500 else (1.6, .55, .12), 150)
    return im

# ---------------- 4. bajo tierra: capa a capa
def tunel(T, modo):
    """modo 'metal' (roca y núcleo sólido) o 'fluido' (manto y hierro líquido). Devuelve imagen y cámara"""
    r = J(); r.T = T; r.fr = int(T * FPS); x = T - T_IMP
    if modo == 'metal':
        y = -2.6 * x; fw = np.array([.40 * math.sin(T * .37), -1, .32 * math.cos(T * .29)])
        c, *_ = JE.cam([.35 * math.sin(T * .5), y, .35 * math.cos(T * .6)], fw, up=(0, 0, 1), fov=84, roll=.07 * x + .7, sh=(JE.wob(T, 2) * .005, JE.wob(T, 5) * .005))
        k01 = sm(41, 47, T) if T > 40 else .25
        return r.run('metal', 3, c, r.A, float(x * .45), float(k01)), c
    y = -3.0 * x; fw = np.array([.30 * math.sin(x * .45), -1, .42 * math.cos(x * .37)])
    c, *_ = JE.cam([.4 * math.sin(x * .7), y, .4 * math.cos(x * .6)], fw, up=(0, 0, 1), fov=80, roll=.10 * x, sh=(JE.wob(T, 2) * .006, JE.wob(T, 5) * .006))
    k01 = float(np.interp(T, [28, 34, 41], [.05, .35, .95]))
    return r.run('fluido', 3, c, r.A, r.B, float(x * .6), k01, 0.0, r.fr), c
def ramp(L, stops):
    xs = [a for a, b in stops]; out = np.zeros(L.shape[:2] + (3,), np.float32)
    for k in range(3): out[..., k] = np.interp(L, xs, [b[k] for a, b in stops])
    return out
@lru_cache(None)
def tex_roca(tipo):
    """textura de roca 1024x1024 repetible: granito con vetas (corteza), kimberlita con cristales (diamantes), ringwoodita azul"""
    n = 1024; r = np.random.default_rng({'gran': 11, 'kimb': 12, 'ring': 13}[tipo])
    def oct(k0, k1, g=.6):
        o = np.zeros((n, n), np.float32); a = 1
        for k in range(k0, k1):
            q = np.tile(r.normal(size=(2 ** k, 2 ** k)).astype(np.float32), (3, 3)); o += a * cv2.resize(q, (3 * n, 3 * n), interpolation=cv2.INTER_CUBIC)[n:2 * n, n:2 * n]; a *= g
        return (o - o.mean()) / o.std()
    base = oct(2, 8); grano = oct(7, 10, .8); strat = np.sin(np.linspace(0, 6.283 * 9, n)[:, None] + base * 1.4)
    if tipo == 'gran':
        col = np.stack([.42 + .10 * base, .36 + .08 * base, .30 + .06 * base], -1)
        g = (grano + .4 * oct(6, 9))[..., None]
        col = np.where(g > 1.0, np.array([.82, .78, .74]), np.where(g < -1.1, np.array([.06, .05, .05]), np.where(g > .4, np.array([.62, .42, .34]), col)))
        col = col * (.85 + .15 * strat[..., None])
        v = np.exp(-(oct(2, 6) / .03) ** 2)[..., None]; col = col * (1 - v) + np.array([1.6, 1.2, .45]) * v       # vetas doradas
        v2 = np.exp(-((oct(2, 5) - .6) / .03) ** 2)[..., None]; col = col * (1 - v2) + np.array([.95, .95, .92]) * v2   # cuarzo
    elif tipo == 'kimb':
        col = np.stack([.16 + .05 * base, .19 + .05 * base, .17 + .04 * base], -1)
        g = grano[..., None]; col = np.where(g > 1.2, np.array([.45, .55, .40]), np.where(g < -1.0, np.array([.04, .05, .05]), col))
        sp = (r.random((n, n)) > .9985).astype(np.float32); sp = cv2.GaussianBlur(sp, (0, 0), 1.2) * 60
        col = col + np.clip(sp, 0, 3)[..., None] * np.array([.9, 1.0, 1.15])
    else:
        col = np.stack([.08 + .05 * base, .30 + .12 * base, .36 + .12 * base], -1)
        g = grano[..., None]; col = np.where(g > .9, np.array([.35, .75, .78]), np.where(g < -1.0, np.array([.02, .08, .10]), col))
        col = col * (.85 + .15 * strat[..., None])
    return F32(np.clip(col, 0, 4))
_TUN = {}
def tunel_map(h, w, T, vel):
    if (h, w) not in _TUN:
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); X = (xx - w / 2) / h; Y = (yy - h / 2) / h; rr = np.hypot(X, Y) + .02
        _TUN[(h, w)] = (np.arctan2(Y, X) / 6.2832 * 3, .22 / rr)
    u, v = _TUN[(h, w)]; n = 1024
    return ((u + .03 * T) % 1 * n).astype(np.float32), ((v + vel * T) % 1 * n).astype(np.float32)
def roca(im, T):
    """el metal del motor da la forma; la textura de roca (mapeada en túnel, se mueve con la caída) da el material"""
    L = np.clip(im.mean(2) / .9, 0, 1.6); h, w = L.shape; z = prof(T)
    mu, mv = tunel_map(h, w, T, .9)
    def m(tp): return cv2.remap(tex_roca(tp), mu, mv, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    kk = sm(110, 160, z) * (1 - sm(380, 420, z)); kr = sm(380, 440, z)
    tx = m('gran') * (1 - kk - kr) + (m('kimb') * kk if kk > 0 else 0) + (m('ring') * kr if kr > 0 else 0)
    sh = (.06 + 1.25 * L ** 1.6)[..., None]
    out = tx * sh * 1.25 + np.clip(L - 1, 0, None)[..., None] * .35
    hot = sm(500, 650, z) * .6; dk = np.clip(.3 - L, 0, .3) / .3
    out += np.array([1.0, .30, .06], np.float32) * (dk ** 2 * hot)[..., None]
    return out
def nucleo_int(im, T):
    L = np.clip(im.mean(2) / .9, 0, 2.0)
    return ramp(L, [(0, (.35, .10, .02)), (.3, (1.1, .45, .10)), (.6, (1.8, 1.05, .40)), (1.0, (2.4, 1.9, 1.1)), (2.0, (3.2, 3.0, 2.6))])
def manto(im, T):
    L = np.clip(im.mean(2) / .8, 0, 3.0); z = prof(T); q = sm(2700, 3100, z)
    a = ramp(L, [(0, (.04, .006, .002)), (.2, (.30, .04, .01)), (.5, (.95, .20, .04)), (1.0, (1.7, .62, .14)), (3.0, (2.6, 1.5, .6))])
    return a * (1 - q) + im * 1.15 * q
def brillos(im, c, T, n, col, th, seed, vel=7.0, box=6.):
    return JE_part(im, c, T, n, box, np.array([0., vel, 0.]), col, th, seed)

# reutilizo las partículas de Venus (mismo código)
def JE_part(im, c, T, n, box, vel, col, th, seed, shut=.03):
    h, w = im.shape[:2]; lay = np.zeros((h, w, 3), np.float32)
    fw, rr, u = [np.array(list(x)) for x in (c.f, c.r, c.u)]
    q = np.random.default_rng(seed); p = q.uniform(-box, box, (n, 3)); br = q.random(n) ** 2
    P0 = (p + vel * T * .8 + box) % (2 * box) - box; P1 = P0 - vel * shut
    pr = []
    for Pp in (P0, P1): z = Pp @ fw; pr.append((np.stack([w / 2 + (Pp @ rr) / np.maximum(z, .05) / c.t * h / 2, h / 2 - (Pp @ u) / np.maximum(z, .05) / c.t * h / 2], -1), z))
    for i in range(n):
        z = pr[0][1][i]
        if z < .35 or pr[1][1][i] < .35 or z > box: continue
        a, b = pr[0][0][i], pr[1][0][i]
        if max(abs(a[0] - w / 2), abs(b[0] - w / 2)) > w * 2 or max(abs(a[1]), abs(b[1])) > h * 3 or math.hypot(a[0] - b[0], a[1] - b[1]) > h * .09: continue
        g = (1 - z / box) * (.25 + br[i]) * min(1, (z - .35) / .6)
        cv2.line(lay, tuple(int(v * 16) for v in a), tuple(int(v * 16) for v in b), tuple(float(v * g) for v in col), max(1, int(th * h / 1280 * 2.2 / z)), cv2.LINE_AA, 4)
    return im + lay + cv2.GaussianBlur(lay, (0, 0), h * .004) * 1.2

# ---------------- montaje de la imagen
def bajo(T):
    if T < 33.4: return roca_pozo(T)
    if T < 34.4:      # la roca se funde: entras al hierro líquido
        a = sm(33.4, 34.4, T); o = roca_pozo(T) if a < 1 else 0; m, c = tunel(T, 'fluido'); return o * (1 - a) + manto(m, T) * a + a * (1 - a) * 4
    if T < 40.4:
        im, c = tunel(T, 'fluido'); im = manto(im, T)
        im = brillos(im, c, T, 140, (1.6, .6, .15), 1.4, 47, 5.)
        return im
    if T < 41.6:
        a = sm(40.4, 41.6, T); o, c = tunel(T, 'fluido'); m, c2 = tunel(T, 'metal'); return manto(o, T) * (1 - a) + nucleo_int(m, T) * a + a * (1 - a) * 3
    im, c = tunel(T, 'metal'); im = nucleo_int(im, T)
    if T > 46.6:     # centro: todo se funde en blanco y flotas
        a = sm(46.6, 48.6, T); im = im * (1 - a * .6) + a * np.array([1.6, 1.35, 1.0], np.float32) * (1.0 + .3 * math.sin(T * 1.3))
        im = brillos(im, c, T * np.interp(T, [47, 50], [1, .15]), 120, (2.0, 1.7, 1.2), 1.4, 53, 2.0)
    return im

def escena(T):
    if T < 7.7:
        im = plasma(espacio(T), T)
    elif T < 8.3:     # del globo a la foto real del satélite, tapado por el fuego de la entrada
        a = sm(7.7, 8.3, T); im = plasma(espacio(T) * (1 - a) + suelo(T) * a, T)
    elif T < T_IMP:
        im = suelo(T)
        if T < 8.9: im = plasma(im, T)
        b = sm(10.05, 10.4, T) * (1 - sm(10.75, 11.1, T))   # atraviesas los cúmulos
        if b > 0:
            o, c = nubes(T); L = o.mean(2, keepdims=True); o = np.clip(L * 1.25, 0, None) * np.array([1.0, 1.0, 1.03], np.float32) + np.array([.05, .08, .12], np.float32) * (1 - np.clip(L, 0, 1))
            im = im * (1 - b) + o * b
    else:
        im = bajo(T)
        d = T - T_IMP
        if d < 1.2: im = im * sm(.12, 1.0, d) + math.exp(-d / .08) * 3.0      # golpe: destello y negro
    return grade(im, T)

def grade(im, T):
    h, w = im.shape[:2]
    im = np.maximum(im, 0)
    s4 = cv2.resize(im, (w // 4, h // 4), interpolation=cv2.INTER_AREA); b = np.minimum(np.maximum(s4 - .75, 0), 4)
    bl = sum(cv2.GaussianBlur(b, (0, 0), h / 4 * q) * g for q, g in ((.006, .35), (.025, .22), (.08, .14))); im = im + cv2.resize(bl, (w, h), interpolation=cv2.INTER_CUBIC)
    x = im * .80; x = np.clip(x * (2.51 * x + .03) / (x * (2.43 * x + .59) + .14), 0, 1) ** (1 / 2.2)
    if not hasattr(grade, 'vg'):
        yy, xx = np.mgrid[0:h, 0:w]; grade.vg = (1 - .30 * np.clip(np.hypot((xx - w / 2) / w * 1.1, (yy - h / 2) / h) * 1.45 - .35, 0, 1) ** 1.5)[..., None].astype(np.float32)
        X = (xx - w / 2) / (w / 2); Y = (yy - h * .5) / (h / 2); e = np.sqrt((np.abs(X) / 1.10) ** 3.4 + (np.abs(Y) / 1.045) ** 3.4 + 1e-6)
        grade.vis = (1 - np.clip((e - .90) / .12, 0, 1) ** 1.3).astype(np.float32); grade.edge = (np.exp(-((e - .905) / .012) ** 2) * np.clip(.4 - Y * .5 - X * .5, 0, 1)).astype(np.float32)
        A = J().A; grade.fogm = (np.clip((Y - .42) * 1.7, 0, 1) ** 1.4 * (.75 + .5 * cv2.GaussianBlur(cv2.resize(A[20], (w, h), interpolation=cv2.INTER_CUBIC), (0, 0), h / 30))).astype(np.float32)
    v = 0. if __import__('os').environ.get('SIN_VISOR') else 1.0   # visera del casco todo el viaje
    x = x * grade.vg; x = x * (1 - v * (1 - grade.vis))[..., None] + v * (grade.edge * .12)[..., None] * np.array([1., .85, .6], np.float32)
    fog = JE.vaho(T) * .55; x = x * (1 - (grade.fogm * fog)[..., None]) + (grade.fogm * fog)[..., None] * np.array([.80, .80, .82], np.float32)
    # temblor del golpe
    if T_IMP <= T < T_IMP + .6:
        d = T - T_IMP; s = int(h * .02 * math.exp(-d / .15) * math.sin(d * 90)); x = np.roll(x, s, 0)
    return x

# ---------------- textos y marcador
A_, N_, CH, CS = 'BarlowCondensed-ExtraBold', 'BarlowCondensed-Bold', 'ChakraPetch-Bold', 'ChakraPetch-SemiBold'
Fo = lru_cache(None)(lambda n, s: ImageFont.truetype(FD + n + '.ttf', s))
G = (255, 200, 92); B = (255, 255, 255); RJ = (255, 120, 70); AZ = (140, 220, 235)
CAP = [(0, 3.7, [('¿Y SI CAES', B, A_, 140), ('HASTA EL CENTRO', G, A_, 140), ('DE LA TIERRA?', G, A_, 140)]),
       (3.9, 7.0, [('Al entrar en el aire', B, N_, 88), ('vas tan rápido', B, N_, 88), ('que todo ARDE', RJ, A_, 128)]),
       (8.6, 10.3, [('10 km: aquí vuelan', B, N_, 88), ('los aviones', G, A_, 120)]),
       (10.5, 12.5, [('Y ahora…', B, N_, 92), ('EL SUELO', G, A_, 150)]),
       (13.2, 17.0, [('12 km: el pozo de Kola', G, A_, 112), ('lo más hondo que', B, N_, 86), ('ha llegado el ser humano', B, N_, 86)]),
       (17.3, 20.6, [('A 35 km se acaba', B, N_, 88), ('LA CORTEZA', G, A_, 132), ('fina como la piel de una manzana', B, N_, 72)]),
       (20.9, 24.0, [('A 150 km nacen', B, N_, 88), ('LOS DIAMANTES', AZ, A_, 140)]),
       (24.3, 28.2, [('410 km: roca azul', AZ, A_, 116), ('con agua atrapada dentro', B, N_, 84), ('¿tanta como un océano?', B, N_, 84)]),
       (28.6, 33.8, [('MANTO: roca a 3.000 °C', RJ, A_, 112), ('que fluye como plastilina,', B, N_, 84), ('muy despacio', B, N_, 84)]),
       (34.2, 37.4, [('2.900 km: un océano', B, N_, 88), ('de HIERRO LÍQUIDO', G, A_, 128)]),
       (37.6, 40.6, [('Al moverse crea', B, N_, 88), ('el campo magnético', G, A_, 120), ('que nos protege', B, N_, 88)]),
       (41.0, 44.0, [('NÚCLEO: 5.400 °C', G, A_, 128), ('tan caliente como', B, N_, 88), ('la superficie del Sol', B, N_, 88)]),
       (44.2, 47.2, [('Y aun así es SÓLIDO:', G, A_, 112), ('la presión no le', B, N_, 86), ('deja derretirse', B, N_, 86)]),
       (47.6, 51.0, [('En el centro', B, N_, 92), ('FLOTARÍAS', G, A_, 160), ('la gravedad es cero', B, N_, 88)]),
       (51.3, 54.6, [('Con un túnel, llegarías', B, N_, 86), ('al otro lado en', B, N_, 86), ('42 MINUTOS', G, A_, 150)]),
       (54.9, DUR + .1, [('SÍGUENOS', G, A_, 196)]),
       (55.7, DUR + .1, [('y guarda este vídeo', B, N_, 100), ('si te gustó', G, A_, 136)])]
HIP = (24.3, 28.2)      # la etiqueta HIPÓTESIS va con el agua de la ringwoodita
YD = {15: 1120, 16: 1370}; YC, XI, XD = 330, 72, 790
@lru_cache(None)
def bloque(i):
    Lns = CAP[i][2]; Rr = []; Tt = []; tot = 0
    for s, c, fn, z in Lns:
        while Fo(fn, z).getlength(s) > XD - XI: z -= 2
        Tt.append((s, c, Fo(fn, z), z)); tot += int(z * 1.03)
    y = YD.get(i, YC + tot // 2) - tot // 2; n = 0
    for s, c, fn, z in Tt:
        x = XI
        for wd in s.split(' '):
            l = fn.getlength(wd); Pd = 36; im = Image.new('RGBA', (int(l) + 2 * Pd, int(z * 1.35) + 2 * Pd), (0, 0, 0, 0)); m = Image.new('L', im.size, 0)
            ImageDraw.Draw(m).text((Pd, Pd + 5), wd, font=fn, fill=255, stroke_width=5)
            im.putalpha(m.filter(ImageFilter.GaussianBlur(9)).point(lambda v: int(v * .85))); ImageDraw.Draw(im).text((Pd, Pd), wd, font=fn, fill=c + (255,), stroke_width=1, stroke_fill=(0, 0, 0, 120))
            Rr.append((im, int(x) - Pd, int(y) - Pd, n)); x += l + fn.getlength(' '); n += 1
        y += int(z * 1.03)
    return Rr, tot, YD.get(i, YC + tot // 2)
@lru_cache(None)
def velo(h, yc):
    y, x = np.mgrid[0:H // 4, 0:W // 4]; m = np.exp(-((y * 4 - yc - 20) / (h * .66 + 110)) ** 2 - ((x * 4 - 430) / 560) ** 4) * 120
    return Image.fromarray(np.dstack([np.zeros_like(m)] * 3 + [m]).astype(np.uint8), 'RGBA').resize((W, H), Image.BILINEAR)
def fade(im, al):
    if al >= .995: return im
    im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * max(0, al)))); return im
def rotulos(im, t):
    act = [(i, a, b, *bloque(i), min(1, (b - t) / .22) if b < DUR else 1) for i, (a, b, L) in enumerate(CAP) if a <= t < b]
    for i, a, b, Rr, tot, yc, out in act:
        if True: im.alpha_composite(fade(velo(tot, yc), out * (1 if a == 0 else eo((t - a) / .35))))
    for i, a, b, Rr, tot, yc, out in act:
        for wd, x, y, n in Rr:
            k = 1 if a == 0 else eo((t - a - n * .06) / .28)
            if k > 0: im.alpha_composite(fade(wd, k * out), (max(0, x), y + int((1 - k) * 34 - (1 - out) * 14)))
    if HIP[0] <= t < HIP[1]:
        k = eo((t - HIP[0] - .4) / .3) * min(1, (HIP[1] - t) / .22); im.alpha_composite(fade(etiqueta('HIPÓTESIS'), k), (XI, 120))

@lru_cache(None)
def etiqueta(s):
    fn = Fo(CS, 30); l = int(fn.getlength(s)); im = Image.new('RGBA', (l + 44, 52), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, l + 40, 48), 10, fill=(10, 14, 20, 170), outline=G + (255,), width=2); d.text((20, 25), s, font=fn, fill=G + (255,), anchor='lm'); return im
def es(v, d=0): return (f'{v:,.{d}f}').replace(',', 'X').replace('.', ',').replace('X', '.')
@lru_cache(None)
def sombra_hud(w, h):
    y, x = np.mgrid[0:h, 0:w].astype(np.float32); m = np.exp(-((x - w * .40) / (w * .55)) ** 4 - ((y - h * .5) / (h * .42)) ** 4) * 140
    return Image.fromarray(np.dstack([np.zeros_like(m)] * 3 + [m]).astype(np.uint8), 'RGBA').filter(ImageFilter.GaussianBlur(30))
def numero(d, s, X, Y, fn, col):
    x = X; w0 = fn.getlength('0')
    for ch in s:
        cw = w0 if ch.isdigit() else fn.getlength(ch); d.text((x + (cw - fn.getlength(ch)) / 2 if ch.isdigit() else x, Y), ch, font=fn, fill=col + (255,), anchor='ls', stroke_width=2, stroke_fill=(0, 0, 0, 160)); x += cw
def hud(im, T):
    on = sm(3.9, 4.6, T) * (1 - sm(54.4, 55.0, T))
    if on <= 0: return
    o = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    X, Y = 72, 1330
    o.alpha_composite(sombra_hud(760, 400), (0, Y - 170))
    if T < T_IMP:
        a = alt(T); lab, s, C = 'ALTITUD', (es(a) if a >= 10 else es(a, 1) if a >= .1 else es(a * 1000) + ' m' if a > 0 else '0') + (' km' if a >= .1 else ''), (150, 220, 255)
        if a < .1: s = es(a * 1000) + ' m'
        temp = 15 if a < 12 else -56 if a < 50 else -2 if a < 85 else 1500 if T > 5.4 else -90
        info = [('TEMPERATURA', f'{es(temp)} °C' if not (5.4 < T < T_NUB + .3) else 'ARDE ~1.600 °C'), ('GRAVEDAD', '1,00 g')]
    else:
        z = prof(T); capa = next(c for c in CAPAS if z <= c[1]); lab, C = 'PROFUNDIDAD', capa[3]
        s = (es(z) if z >= 10 else es(z, 1)) + ' km'
        tc = ip(z, _TZ); pr = ip(z, _PR); g = ip(z, _GR)
        ps = es(pr) + ' atm' if pr < 1e6 else es(pr / 1e6, 1) + ' millones atm'
        info = [('TEMPERATURA', f'{es(tc)} °C'), ('PRESIÓN', ps), ('GRAVEDAD', es(g, 2) + ' g')]
    d.rectangle((X, Y - 120, X + 7, Y - 94), fill=C + (255,)); d.text((X + 20, Y - 91), lab, font=Fo(CS, 34), fill=C + (255,), anchor='ls')
    numero(d, s, X, Y + 8, Fo(CH, 108), (255, 255, 255))
    for j, (lb, v) in enumerate(info):
        yy = Y + 66 + j * 50; d.text((X, yy), lb, font=Fo(CS, 30), fill=(200, 210, 220, 230), anchor='ls', stroke_width=2, stroke_fill=(0, 0, 0, 140))
        d.text((X + 250, yy), v, font=Fo(CH, 38), fill=(C if j == 0 else (255, 255, 255)) + (255,), anchor='ls', stroke_width=2, stroke_fill=(0, 0, 0, 140))
    d.text((X, Y + 66 + len(info) * 50 + 4), 'Recreación con datos reales · sonido recreado', font=Fo(CS, 22), fill=(205, 200, 200, 175), anchor='ls')
    im.alpha_composite(fade(o, on))
    panel(im, T)

# ---------------- panel derecho: la Tierra en corte con tu posición + cinta de profundidad con los hitos
HITOS = [(-400, '400 km', 'Estación Espacial', (170, 210, 255)), (-100, '100 km', 'empieza el espacio', (170, 210, 255)),
         (-8.8, '8,8 km', 'Everest: ya no hay oxígeno', (150, 230, 255)), (0, '0 km', 'SUELO', (255, 255, 255)),
         (4, '4 km', 'la mina más honda', (230, 200, 150)), (12.3, '12 km', 'MÁXIMA EXCAVACIÓN HUMANA', (255, 200, 92)),
         (35, '35 km', 'se acaba la corteza', (220, 190, 140)), (150, '150 km', 'diamantes', (150, 230, 255)),
         (410, '410 km', 'agua atrapada en la roca', (120, 190, 255)), (660, '660 km', 'manto inferior', (255, 140, 80)),
         (2900, '2.900 km', 'hierro líquido', (255, 170, 60)), (5150, '5.150 km', 'núcleo sólido', (255, 230, 150)), (6371, '6.371 km', 'CENTRO', (255, 255, 255))]
def zsig(T): return -alt(T) if T < T_IMP else prof(T)
def sval(z): return math.copysign(abs(z) ** (1 / 3), z)
@lru_cache(None)
def corte_base(R=104):
    """dibujo de la Tierra partida: capas reales (radios a escala, la corteza exagerada para que se vea)"""
    n = 2 * R + 40; yy, xx = np.mgrid[0:n, 0:n].astype(np.float32); X = (xx - n / 2) / R; Y = (yy - n / 2) / R; r = np.sqrt(X * X + Y * Y)
    ang = np.degrees(np.arctan2(-Y, X)); cut = (ang > -95) & (ang < -5)        # cuña abierta hacia abajo a la derecha
    stops = [(0, (1.0, .97, .85)), (.19, (1.0, .86, .45)), (.20, (1.0, .62, .15)), (.545, (.95, .45, .08)), (.555, (.85, .22, .06)), (.88, (.55, .12, .05)), (.95, (.50, .30, .16)), (.965, (.42, .30, .20)), (1.0, (.42, .30, .20))]
    col = np.zeros((n, n, 3), np.float32)
    for k in range(3): col[..., k] = np.interp(r, [a for a, b in stops], [b[k] for a, b in stops])
    sh = .75 + .25 * np.clip(-X * .5 - Y * .5 + .3, 0, 1); col *= sh[..., None]
    for rb in (.19, .545, .89, .965): col *= (1 - .35 * np.exp(-((r - rb) / .006) ** 2))[..., None]
    a = np.clip((1.0 - r) * R + .5, 0, 1); return col, cut, a, r, X, Y
_TXP = None
def corte(T):
    global _TXP
    R = 104; col, cut, a, r, X, Y = corte_base(R); n = col.shape[0]
    if _TXP is None: _TXP = cv2.resize(tex_tierra() ** (1 / 2.2), (1024, 512), interpolation=cv2.INTER_AREA)
    zz = np.sqrt(np.clip(1 - X * X - Y * Y, 0, 1)); lon = np.arctan2(X, zz) + T * .12 + 2.0; lat = np.arcsin(np.clip(-Y, -1, 1))
    tx = cv2.remap(_TXP, ((lon / (2 * math.pi)) % 1 * 1024).astype(np.float32), ((.5 - lat / math.pi) * 512).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    lit = np.clip(-X * .55 - Y * .35 + zz * .75, 0, 1) ** .8 * .95 + .08
    sur = tx * lit[..., None] * 1.25 + np.array([.25, .45, .9], np.float32) * (np.clip(1 - zz, 0, 1) ** 3 * .55)[..., None]
    img = np.where(cut[..., None], col, sur)
    rim = np.exp(-((r - 1.02) / .035) ** 2) * (r > 1); glow = np.array([.35, .6, 1.0]) * rim[..., None] * .9
    rgb = np.clip(img * a[..., None] + glow, 0, 1); al = np.clip(a + rim * .9, 0, 1)
    return np.dstack([rgb * 255, al * 255]).astype(np.uint8), n, R
def panel(im, T):
    on = sm(4.2, 5.0, T) * (1 - sm(54.4, 55.0, T))
    if on <= 0: return
    cx, cy = 935, 560; ci, n, R = corte(T); o = Image.new('RGBA', (W, H), (0, 0, 0, 0)); o.alpha_composite(Image.fromarray(ci, 'RGBA'), (cx - n // 2, cy - n // 2))
    d = ImageDraw.Draw(o); z = zsig(T)
    # tú: punto que baja por el borde de la cuña (por fuera antes del impacto)
    th = math.radians(-95); rr = (1 + .25 * math.log10(1 + max(0, -z)) / 3.8) if z < 0 else 1 - z / 6371
    ux, uy = math.cos(th), -math.sin(th)
    d.line([(cx + ux * R * rr, cy + uy * R * rr), (cx + ux * R * max(rr, 1), cy + uy * R * max(rr, 1))], fill=(255, 255, 255, 120), width=2)
    if z > 0: d.line([(cx + ux * R, cy + uy * R), (cx + ux * R * rr, cy + uy * R * rr)], fill=(255, 230, 160, 230), width=3)
    px, py = cx + ux * R * rr, cy + uy * R * rr
    for rad, al_ in ((16, 50), (10, 110), (6, 255)): d.ellipse((px - rad, py - rad, px + rad, py + rad), fill=(255, 255, 255, al_) if rad == 6 else (255, 200, 92, al_))
    # cinta
    X0, Yc, sp, win = 1010, 920, 92, 2.6; sc = sval(z)
    d.line([(X0, Yc - sp * win), (X0, Yc + sp * win)], fill=(255, 255, 255, 70), width=2)
    for k in np.arange(math.floor(sc - win), math.ceil(sc + win) + 1):
        y = Yc + (k - sc) * sp; f = max(0, 1 - abs(k - sc) / win); d.line([(X0 - 8, y), (X0, y)], fill=(255, 255, 255, int(110 * f)), width=2)
    for zh, num, txt, cc in HITOS:
        sv = sval(zh); y = Yc + (sv - sc) * sp; dist = abs(sv - sc)
        if dist > win: continue
        f = (1 - dist / win) ** .7; act = math.exp(-(dist / .22) ** 2); pas = (z >= zh)
        fn = Fo(CS, int(22 + 6 * act)); fn2 = Fo(CH, int(24 + 8 * act))
        a_ = int(255 * f * (1 if not pas or act > .2 else .55))
        if act > .05: d.rounded_rectangle((X0 - 22 - max(fn.getlength(txt), fn2.getlength(num)) - 16, y - 34 - 6 * act, X0 - 14, y + 30 + 6 * act), 10, fill=(10, 12, 18, int(170 * act * f)), outline=cc + (int(200 * act),), width=2)
        d.text((X0 - 24, y - 2), num, font=fn2, fill=cc + (a_,), anchor='rs', stroke_width=2, stroke_fill=(0, 0, 0, int(.6 * a_)))
        d.text((X0 - 24, y + 24 + 4 * act), txt, font=fn, fill=(235, 235, 240, a_), anchor='rs', stroke_width=2, stroke_fill=(0, 0, 0, int(.6 * a_)))
        d.ellipse((X0 - 6, y - 6, X0 + 6, y + 6), fill=cc + (int(255 * f),))
    d.polygon([(X0 + 6, Yc), (X0 + 24, Yc - 11), (X0 + 24, Yc + 11)], fill=(255, 255, 255, 255))
    im.alpha_composite(fade(o, on))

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
    env = lambda Pp: np.interp(t, [a for a, b in Pp], [b for a, b in Pp])
    out = np.zeros((n, 2)); st = lambda x, d=900: np.stack([x, np.roll(x, d)], 1)
    # espacio: zumbido del traje
    out += ((np.sin(2 * np.pi * 41 * t) * .05 + lp(r.normal(size=n), 90) * 1.3) * env([(0, .7), (4, 1), (6, .8), (7.4, 0)]))[:, None]
    # entrada: rugido del plasma
    ro = lp(r.normal(size=n), 260) * 6 + bp(r.normal(size=n), 300, 3000) * .6; out += st(ro * env([(4.6, 0), (6.2, .6), (7.0, 1.0), (7.6, .5), (8.4, .3)]), 600)
    # nubes y caída libre: viento
    wd = bp(r.normal(size=n), 200, 2400) * 2.2 * (1 + .3 * np.sin(t * 3.1)); out += st(wd * env([(7.0, 0), (7.6, .55), (10.4, .7), (12.3, 1.0), (T_IMP, 0)]), 1600)
    # impacto
    i = int(T_IMP * sr); L = int(3.0 * sr); e = np.exp(-np.arange(L) / (.35 * sr)); x = np.sin(2 * np.pi * (34 + 40 * np.exp(-np.arange(L) / 2500)) * np.arange(L) / sr) * e * 1.6 + lp(r.normal(size=L), 600) * e * 6
    out[i:i + L] += x[:, None]; de = bp(r.normal(size=L), 900, 7000) * np.exp(-np.arange(L) / (.25 * sr)) * .8; out[i:i + L] += st(de, 700)
    # bajo tierra: retumbe grave continuo, sube al bajar
    rb = lp(r.normal(size=n), 70) * 7 * (1 + .5 * np.sin(t * .9)); out += st(rb * env([(T_IMP, 0), (T_IMP + .5, .6), (28, .8), (41, 1.0), (46.6, .7), (49, .15), (DUR, .1)]), 2600)
    # corteza: roca que cruje y se raja
    cr = np.zeros(n); k = int((T_IMP + .4) * sr)
    while k < int(28.4 * sr):
        k += int(r.exponential(sr * .22)); L = int(r.integers(1500, 9000))
        if k + L < n: cr[k:k + L] += bp(r.normal(size=L), 300, 4000) * np.exp(-np.arange(L) / (L / 5)) * r.uniform(.15, .6)
    out += st(cr, 300)
    # diamantes: destellos cristalinos
    for k in range(18):
        a = 20.0 + k * .2 + r.uniform(0, .15); i = int(a * sr); L = int(1.2 * sr); fr = r.uniform(2500, 5200)
        x = np.sin(2 * np.pi * fr * np.arange(L) / sr) * np.exp(-np.arange(L) / (.25 * sr)) * .05; out[i:i + L] += st(x, int(r.integers(100, 900)))
    # manto y hierro líquido: burbujeo y oleaje
    bb = np.zeros(n); k = int(28.4 * sr)
    while k < int(41.4 * sr):
        k += int(r.exponential(sr * .09)); L = int(r.integers(2000, 7000)); f0 = r.uniform(60, 220)
        if k + L < n: bb[k:k + L] += np.sin(2 * np.pi * np.cumsum(np.linspace(f0, f0 * 1.8, L)) / sr) * np.exp(-np.arange(L) / (L / 4)) * r.uniform(.05, .18)
    out += st(bb, 500)
    ol = lp(r.normal(size=n), 400) * 4 * (.6 + .4 * np.sin(t * 1.7)) * env([(33.6, 0), (34.6, .9), (40.4, .9), (41.6, 0)]); out += st(ol, 1900)
    # núcleo interno: zumbido metálico
    mh = (np.sin(2 * np.pi * 110 * t) + .6 * np.sin(2 * np.pi * 165.5 * t) + .3 * np.sin(2 * np.pi * 221 * t)) * .05 * env([(41, 0), (42, 1), (46.4, 1), (48.5, 0)]); out += st(mh, 700)
    # centro: casi silencio, latido
    for k in range(6):
        a = 48.2 + k * 1.05
        for d_, g in ((0, 1), (.28, .7)):
            i = int((a + d_) * sr); L = int(.25 * sr); x = np.sin(2 * np.pi * 52 * np.arange(L) / sr) * np.exp(-np.arange(L) / (.06 * sr)) * .5 * g; out[i:i + L] += x[:, None]
    # capas: al entrar en la roca, crujido y roce continuo de piedra; al llegar al calor, lava que burbujea y sisea
    gr = np.zeros(n); k = int((T_IMP + .2) * sr)
    while k < int(34 * sr):
        k += int(r.exponential(sr * .012)); L = int(r.integers(200, 1400))
        if k + L < n: gr[k:k + L] += bp(r.normal(size=L), 500, 6000) * np.exp(-np.arange(L) / (L / 5)) * r.uniform(.05, .5)
    out += st(gr * env([(T_IMP, 0), (T_IMP + .3, 1.2), (21, 1.0), (28, .5), (34, .15)]) * .8, 350)
    ro = lp(r.normal(size=n), 220) * 3.5 * (1 + .4 * np.sin(t * 2.3)); out += st(ro * env([(T_IMP, 0), (T_IMP + .2, 1.2), (20, .8), (34, .5)]), 1400)
    for a0 in (17.8, 19.0, 21.6, 24.0, 26.2, 28.0):   # paso de capa: golpe y zumbido
        i = int(a0 * sr); L = int(1.6 * sr); e = np.exp(-np.arange(L) / (.3 * sr)); out[i:i + L] += st(np.sin(2 * np.pi * (48 + 30 * np.exp(-np.arange(L) / 3000)) * np.arange(L) / sr) * e * .9 + bp(r.normal(size=L), 200, 2500) * e * 1.2, 500)
    lv = np.zeros(n); k = int(26 * sr)
    while k < int(41 * sr):
        k += int(r.exponential(sr * .07)); L = int(r.integers(2500, 9000)); f0 = r.uniform(70, 260)
        if k + L < n: lv[k:k + L] += np.sin(2 * np.pi * np.cumsum(np.linspace(f0, f0 * 2.2, L)) / sr) * np.exp(-np.arange(L) / (L / 4)) * r.uniform(.08, .3)
    out += st(lv * env([(26, 0), (28.5, .8), (34, 1.0), (41, .6), (42, 0)]), 600)
    hs = bp(r.normal(size=n), 2500, 9000) * env([(25, 0), (29, .35), (34, .5), (40.4, .3), (41.6, 0)]); out += st(hs, 900)
    cp = np.zeros(n); k = int(27 * sr)
    while k < int(41 * sr):
        k += int(r.exponential(sr * .04)); L = int(r.integers(150, 600))
        if k + L < n: cp[k:k + L] += r.normal(size=L) * np.exp(-np.arange(L) / (L / 6)) * r.uniform(.1, .7)
    out += st(cp * .6, 200)
    pad = (np.sin(2 * np.pi * 55 * t) + .5 * np.sin(2 * np.pi * 82.5 * t) + .3 * np.sin(2 * np.pi * 110 * t)) * env([(54.6, 0), (56, .10), (57.2, .10), (DUR, 0)]); out += pad[:, None]
    # ---- TIERRA: lo que se oye al atravesar el suelo, como bus aparte y bien presente
    ti = np.zeros((n, 2)); A0 = T_IMP
    ev = lambda P: env(P)
    # golpe de entrada: estallido de tierra y grava
    i = int(A0 * sr); L = int(2.2 * sr); e = np.exp(-np.arange(L) / (.45 * sr))
    g = np.zeros(L); k = 0
    while k < L - 2000:
        k += int(r.exponential(sr * .0025 * (1 + k / L * 6))); m = int(r.integers(120, 900))
        if k + m < L: g[k:k + m] += bp(r.normal(size=m), 700, 7000) * np.exp(-np.arange(m) / (m / 5)) * r.uniform(.2, 1)
    ti[i:i + L] += st(g * e * 1.4 + lp(r.normal(size=L), 300) * e * 5, 400)
    # tierra que pasa rozando: arena y polvo corriendo alrededor del casco
    ar = bp(r.normal(size=n), 180, 1600) * 2.4 * (1 + .45 * lp(r.normal(size=n), 3) * 30).clip(.3, 2)
    ti += st(ar * ev([(A0, 0), (A0 + .15, 1.3), (16, 1.0), (24, .9), (30, .7), (34, .35), (41, .15), (42, 0)]), 1300)
    # grava: granos densos que crujen
    gv = np.zeros(n); k = int(A0 * sr)
    while k < int(36 * sr):
        k += int(r.exponential(sr * .0045)); m = int(r.integers(90, 700))
        if k + m < n: gv[k:k + m] += bp(r.normal(size=m), 900, 6500) * np.exp(-np.arange(m) / (m / 5)) * r.uniform(.05, .6)
    ti += st(gv * ev([(A0, 0), (A0 + .1, 1.4), (17, 1.1), (24, .9), (30, .6), (36, 0)]), 260)
    # piedras que golpean el casco: clac con resonancia, a izquierda y derecha
    k = int((A0 + .3) * sr)
    while k < int(33 * sr):
        k += int(r.exponential(sr * .28)); m = int(.22 * sr); f = r.uniform(1800, 3600); pn = r.uniform(-.8, .8); gg = r.uniform(.15, .55)
        if k + m < n:
            tt = np.arange(m) / sr; x = (np.sin(2 * np.pi * f * tt) * np.exp(-tt / .018) + bp(r.normal(size=m), 400, 5000) * np.exp(-tt / .006) * 2 + np.sin(2 * np.pi * 90 * tt) * np.exp(-tt / .03)) * gg
            ti[k:k + m, 0] += x * (1 - pn) * .7; ti[k:k + m, 1] += x * (1 + pn) * .7
    # roca que se muele: rugido grave áspero
    gm = lp(r.normal(size=n), 140) * 9 * (1 + .6 * np.abs(np.sin(t * 1.3 + np.sin(t * .37) * 2))) + np.sign(np.sin(2 * np.pi * 37 * t + np.cumsum(r.normal(size=n)) * .002)) * .05
    ti += st(lp(gm, 260) * ev([(A0, 0), (A0 + .2, 1.0), (20, 1.1), (28, 1.0), (34, .6), (41, .3), (42.5, 0)]), 2100)
    def rms(x, a, b): return float(np.sqrt((x[int(a * sr):int(b * sr)] ** 2).mean()) + 1e-9)
    sys.path.insert(0, HERE + '/../comun'); from casco import Casco, campana; sys.path.pop(0)
    C = Casco(DUR, sr); C.respira(RESP, lambda a: float(np.interp(a, [0, 4, 7, 10, 13, 30, 46, 50, 58], [1.15, 1.05, .85, .8, 1.0, .9, .9, 1.15, 1.0])))
    C.zumbido(lambda tt: np.interp(tt, [0, 5, 8, 12.6, 13.5, 47, 50, 58], [1, 1, .5, .5, .8, .8, 1, 1]))
    du = np.abs(C.mix).mean(1); du = np.convolve(du, np.ones(4800) / 4800, 'same'); du = np.clip(du / (np.percentile(du, 99) + 1e-9), 0, 1)
    out = out / (np.abs(out).max() + 1e-9) * .6 * (1 - .4 * du)[:, None]
    ti = ti / rms(ti, 13.5, 30) * rms(C.mix, 13.5, 30) * 1.15
    out = out + ti * (1 - .3 * du)[:, None] + C.mix + campana(DUR, sr, 54.9)
    out *= env([(0, 0), (.1, 1), (DUR - .5, 1), (DUR, 0)])[:, None]
    out = np.tanh(out * 1.15) / 1.05; out = out / np.abs(out).max() * .89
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
