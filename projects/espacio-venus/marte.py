"""Marte para los vídeos largos: aterrizaje, salto (38 % de gravedad) y atardecer azul. escena(T), sin rótulos.
T: 0-8 descenso · 8 toca suelo · 14 salto · 24-36 atardecer (el Sol baja hacia el horizonte)."""
import numpy as np, os, sys, math, importlib.util, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); RH = int(os.environ.get('RH', 720))
def carga(sub):
    sp = importlib.util.spec_from_file_location('mm_' + sub, f'{HERE}/{sub}/escena.py'); m = importlib.util.module_from_spec(sp)
    sys.path.insert(0, f'{HERE}/{sub}'); sp.loader.exec_module(m); sys.path.pop(0); return m
ME = carga('mm'); ME.AMP = (1., .12 / 31.7, .9 / 1005)
def sm(a, b, x): x = min(1, max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x)
TOQUE, SALTO = 8.0, 14.0
V0, G = 4.5, 3.71
DS = 2 * V0 / G
def salto(T):
    q = T - SALTO
    if q < -.45 or q > DS + .6: return 0.
    if q < 0: return -.16 * (1 - sm(-.2, 0, q)) if q > -.2 else -.16 * math.sin(math.pi * (q + .45) / .45 * .5) ** 2
    if q <= DS: return V0 * q - G * q * q / 2
    return -.12 * math.sin(math.pi * min(1, (q - DS) / .6))
X0, Z0 = 60.0, 52.0
def cam(T):
    if T < TOQUE:
        q = T / TOQUE; hgt = math.exp(np.interp(q, [0, .6, 1], [math.log(2.5), math.log(.15), math.log(.0017)]))
        yaw = 30 + 10 * q; pit = float(np.interp(q, [0, .5, .85, 1], [-55, -38, -18, -12])); roll = .07 * math.sin(T) * (1 - q)
        x, z = X0 - .8 * (1 - q) ** 2, Z0 - .3 * (1 - q) ** 2
    else:
        q = T - TOQUE; hgt = .0017 + math.exp(-q / .18) * math.sin(min(q, 1) * 40) * .0005 + salto(T) / 1000
        yaw = float(np.interp(T, [TOQUE, 12, 14, 17, 22, 26, 36], [40, 34, 30, 26, 0, -30, -36])); pit = float(np.interp(T, [TOQUE, 10, 13.5, 14.5, 16.5, 18, 22, 26, 36, 37, 41], [-12, -6, -18, -40, -30, -5, 0, 4, 5, 5, 30])); roll = .02 * math.sin(T * .5)
        x, z = X0, Z0
    g = ME.suelo(x, z, .0015); return (x, g + hgt, z), ME.pol(math.radians(yaw), math.radians(pit)), roll
R = None
def escena(T):
    global R
    if R is None: R = ME.R(RH, 4, 3)
    (x, y, z), look, roll = cam(T); sh = (ME.wob(T, 1) * .002, ME.wob(T, 4) * .002) if hasattr(ME, 'wob') else (0, 0)
    c = ME.cam((0, 0, 0), look, fov=70, roll=roll, sh=sh)
    S = ME.lugar(x, z, y, .18); ta = sm(20, 34, T)       # atardecer: el Sol baja al oeste (yaw -36)
    el = 34 * (1 - ta) + 2.5 * ta; az = -10 * (1 - ta) - 36 * ta
    S.sun[:] = ME.pol(math.radians(az), math.radians(el)); S.sunI = 1.0 * (1 - .75 * ta); S.amb = .28 * (1 - .7 * ta); S.lamp = 0.; S.hielo = 0.; S.hiB = 0.; S.sombra = .8 * (1 - ta); S.expo = salto(T); S.sx = 0.; S.sz = 0.; S.polo = 0.; S.edgeOn = 0.
    im = R.run('suelo', c, ME.T_, R.A, S, float(math.radians(.3)), R.spp)
    ex = 1.25 + .25 * ta; im = np.maximum(im, 0) * ex
    h, w = im.shape[:2]; s4 = cv2.resize(im, (w // 4, h // 4), interpolation=cv2.INTER_AREA); b = np.minimum(np.maximum(s4 - .8, 0), 6)
    im = im + cv2.resize(sum(cv2.GaussianBlur(b, (0, 0), h / 4 * q) * g for q, g in ((.006, .3), (.025, .18), (.08, .1))), (w, h), interpolation=cv2.INTER_CUBIC)
    a, b_, cc, d, e = 2.51, .03, 2.43, .59, .14; x = im * .8; x = np.clip(x * (a * x + b_) / (x * (cc * x + d) + e), 0, 1) ** (1 / 2.2)
    if not hasattr(escena, 'vis'):
        yy, xx = np.mgrid[0:h, 0:w]; X = (xx - w / 2) / (w / 2); Y = (yy - h * .5) / (h / 2); e2 = np.sqrt((np.abs(X) / 1.10) ** 3.4 + (np.abs(Y) / 1.045) ** 3.4 + 1e-6)
        escena.vis = (1 - np.clip((e2 - .90) / .12, 0, 1) ** 1.3).astype(np.float32)[..., None]; escena.vg = (1 - .28 * np.clip(np.hypot((xx - w / 2) / w * 1.1, (yy - h / 2) / h) * 1.45 - .35, 0, 1) ** 1.5)[..., None].astype(np.float32)
    return x * escena.vg * (1. if __import__('os').environ.get('SIN_VISOR') else escena.vis)
