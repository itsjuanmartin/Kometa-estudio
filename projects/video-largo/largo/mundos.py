"""Planos de los gigantes (Saturno, Urano, Neptuno) y globos genéricos para los vídeos largos 16:9.
Globo: motor de giro3d (texturas reales, anillos, atmósfera). Nubes: motor de Júpiter tintado por planeta."""
import numpy as np, cv2, os, sys, math, importlib, ctypes as ct
HERE = os.path.dirname(os.path.abspath(__file__)); P = HERE + '/../..'
RH = int(os.environ.get('RH', 720)); RW = int(RH * 16 / 9) // 2 * 2
def sm(a, b, x): x = min(1, max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x)
_cwd = os.getcwd(); sys.path.insert(0, P + '/espacio-giro'); import giro as G0; os.chdir(_cwd)
L, fp, f, F32 = G0.L, G0.fp, G0.f, G0.F32
TAU = 2 * math.pi
# ---------------- texturas extra
def hexagono(tx):
    """Pinta la tormenta hexagonal en el polo norte de Saturno (textura equirectangular, lineal)."""
    h, w = tx.shape[:2]; n = int(h * .16); yy, xx = np.mgrid[0:n, 0:w].astype(np.float32)
    co = (yy + .5) / h * 180.; th = (xx + .5) / w * TAU                # colatitud en grados y longitud
    R0 = 15.0; a = np.mod(th, TAU / 6) - TAU / 12; rh = R0 * math.cos(TAU / 12) / np.cos(a)
    d = co - rh; band = np.exp(-(d / .55) ** 2); fuera = np.exp(-((d - 1.3) / .7) ** 2); dentro = 1 / (1 + np.exp(d / .35))
    base = tx[:n].copy(); lum = base.mean(2, keepdims=True)
    azul = np.array([.30, .36, .42], np.float32) * (lum * .8 + .05)
    o = base * (1 - dentro[..., None] * .40) + azul * 1.6 * dentro[..., None] * .40
    o = o * (1 - band[..., None] * .70) + np.array([.20, .24, .30], np.float32) * band[..., None] * .70 * (lum * 1.4 + .1)
    o = o * (1 + fuera[..., None] * .25)
    rr = np.exp(-(co / 3.2) ** 2)[..., None]; o = o * (1 - rr * .7) + np.array([.08, .10, .12], np.float32) * rr * .7      # vórtice central
    rng = np.random.default_rng(3); ruido = cv2.GaussianBlur(rng.normal(size=(n, w)).astype(np.float32), (0, 0), 3)[..., None]
    o = o * (1 + .10 * ruido * dentro[..., None]); tx[:n] = np.clip(o, 0, 1); return tx
def bandas(tx, k=.05, seed=1):
    h, w = tx.shape[:2]; r = np.random.default_rng(seed); y = np.linspace(0, 1, h)[:, None]
    b = sum(np.sin(y * TAU * fq + r.uniform(0, TAU)) * a for fq, a in ((6, .5), (13, .3), (29, .2)))
    return F32(np.clip(tx * (1 + k * b[..., None]), 0, 1))
def tex_europa():
    h, w = 1024, 2048; r = np.random.default_rng(11); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    lat = (.5 - (yy + .5) / h) * math.pi; lon = (xx + .5) / w * TAU; P = np.stack([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)], -1)
    base = np.ones((h, w), np.float32) * .78; ruido_ = cv2.resize(r.random((64, 128)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC); base += (ruido_ - .5) * .18
    lin = np.zeros((h, w), np.float32)
    for i in range(55):                      # líneas: círculos máximos (las «lineae» de Europa)
        n = r.normal(size=3); n /= np.linalg.norm(n); d = np.abs(P @ n); wd = r.uniform(.0015, .007) * (2.2 if i < 10 else 1)
        lo = r.uniform(0, TAU); ext = r.uniform(.6, 2.4); seg = np.cos(np.arctan2(P @ np.cross(n, [0, 0, 1]) / (np.linalg.norm(np.cross(n, [0, 0, 1])) + 1e-6), P @ np.cross(n, np.cross(n, [0, 0, 1])) / (np.linalg.norm(np.cross(n, [0, 0, 1])) + 1e-6)) - lo) > math.cos(ext)
        lin = np.maximum(lin, np.exp(-(d / wd) ** 2) * seg * r.uniform(.4, 1))
    manchas = np.clip((cv2.resize(r.random((24, 48)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) - .62) * 3, 0, 1)
    col = base[..., None] * np.array([.96, .93, .86], np.float32)
    lin = cv2.GaussianBlur(lin, (0, 0), 1.2); col = col * (1 - lin[..., None] * .45) + lin[..., None] * .45 * np.array([.58, .36, .22], np.float32)
    col = col * (1 - manchas[..., None] * .35) + manchas[..., None] * .35 * np.array([.62, .45, .32], np.float32)
    return F32(np.clip(col, 0, 1) ** 2.2)
def tex_titan():
    im = cv2.imread(HERE + '/build/titan_pia19658.jpg')[99:979, 85:1861].astype(np.float32) / 255
    g = cv2.resize(im.mean(2), (2048, 1024), interpolation=cv2.INTER_AREA)[:, ::-1]
    g = cv2.GaussianBlur(g, (0, 0), 5); g = (g - g.mean()) * .28 + .5; col = g[..., None] * np.array([1.0, .62, .26], np.float32) * .9
    return F32(np.clip(col, 0, 1) ** 2.2)
def tex_luna():
    im = cv2.imread('/tmp/claude-0/s/074450258894/scratchpad/tex/2k_moon.jpg')[..., ::-1].astype(np.float32) / 255
    return F32(cv2.resize(im, (2048, 1024), interpolation=cv2.INTER_AREA) ** 2.2)
TXS = {}
def tex(n):
    if n in TXS: return TXS[n]
    if n in ('europa', 'titan', 'luna'): TXS[n] = {'europa': tex_europa, 'titan': tex_titan, 'luna': tex_luna}[n](); return TXS[n]
    G0.init(); t = G0.TX[n].copy()
    if n == 'saturn': t = hexagono(t)
    if n == 'uranus': t = bandas(t, .06, 2)
    TXS[n] = F32(t); return TXS[n]
# ---------------- cámara y globo
def cam(pos, look, up=(0, 0, 1), fov=40., roll=0.):
    fw = np.array(look, float) - pos; fw /= np.linalg.norm(fw); R = np.cross(fw, up); R /= np.linalg.norm(R); U = np.cross(R, fw)
    R, U = R * math.cos(roll) + U * math.sin(roll), U * math.cos(roll) - R * math.sin(roll)
    fpx = RW / 2 / math.tan(math.radians(fov) / 2)
    return F32(np.concatenate([pos, R, U, fw, [fpx, RW * .5, RH * .5]]))
def globo(c, n, R=1., eje=(0, 0, 1), giro=0., sol=(1, 0, 0), anillo=None, r01=(1.24, 2.30), atm=(0, 0, 0), estrellas=1., base=None, noche=None, centro=(0, 0, 0)):
    if noche is not None:   # el motor ilumina mucho la cara de noche: la separamos con una segunda pasada con el Sol al otro lado
        a = globo(c, n, R, eje, giro, sol, anillo, r01, atm, 0., centro=centro); b = globo(c, n, R, eje, giro, tuple(-np.array(sol, float)), anillo, r01, atm, 0., centro=centro)
        amb = np.minimum(a, b); o = np.zeros_like(a) if base is None else base
        if estrellas: L.estrellas(fp(o), RW, RH, fp(c), f(.9 * estrellas), f(1.4), f(.05))
        m = (np.maximum(a, b).max(2, keepdims=True) > 1e-4).astype(np.float32); o[:] = o * (1 - m) + (a - amb + amb * noche); return o
    o = np.zeros((RH, RW, 3), np.float32) if base is None else base
    if estrellas: L.estrellas(fp(o), RW, RH, fp(c), f(.9 * estrellas), f(1.4), f(.05))
    s = np.array(sol, float); s = s / np.linalg.norm(s) * 1e4
    an = None
    if anillo == 'saturn': G0.init(); an = G0.TX['anillo']
    if anillo == 'urano': G0.init(); an = G0.TX['anillo_u']
    L.planeta(fp(o), RW, RH, fp(c), fp(F32(centro)), f(R), fp(F32(eje)), f(giro), fp(tex(n)), tex(n).shape[1], tex(n).shape[0], fp(F32(s)),
              fp(an) if an is not None else None, len(an) if an is not None else 0, f(r01[0]), f(r01[1]), fp(F32(atm)), f(1.0))
    return o
def tono(im, ex=1.0):
    im = np.maximum(im, 0) * ex; h, w = im.shape[:2]
    s4 = cv2.resize(im, (w // 4, h // 4), interpolation=cv2.INTER_AREA); b = np.minimum(np.maximum(s4 - .8, 0), 6)
    im = im + cv2.resize(sum(cv2.GaussianBlur(b, (0, 0), h / 4 * q) * g for q, g in ((.006, .3), (.025, .18), (.08, .1))), (w, h), interpolation=cv2.INTER_CUBIC)
    a, b_, c, d, e = 2.51, .03, 2.43, .59, .14; x = im * .8; return np.clip(x * (a * x + b_) / (x * (c * x + d) + e), 0, 1) ** (1 / 2.2)
_VIS = {}
def visera(x, v=1.):
    h, w = x.shape[:2]
    if (h, w) not in _VIS:
        yy, xx = np.mgrid[0:h, 0:w]; X = (xx - w / 2) / (w / 2); Y = (yy - h * .5) / (h / 2); e = np.sqrt((np.abs(X) / 1.10) ** 3.4 + (np.abs(Y) / 1.045) ** 3.4 + 1e-6)
        vis = (1 - np.clip((e - .90) / .12, 0, 1) ** 1.3).astype(np.float32)[..., None]; vg = (1 - .28 * np.clip(np.hypot((xx - w / 2) / w * 1.1, (yy - h / 2) / h) * 1.45 - .35, 0, 1) ** 1.5)[..., None].astype(np.float32)
        edge = (np.exp(-((e - .905) / .012) ** 2) * np.clip(.4 - Y * .5 - X * .5, 0, 1)).astype(np.float32)[..., None]; _VIS[(h, w)] = (vis, vg, edge)
    vis, vg, edge = _VIS[(h, w)]; v = 0. if __import__('os').environ.get('SIN_VISOR') else v; x = x * vg; return x * (1 - v * (1 - vis)) + v * edge * .10
# ---------------- nubes (motor de Júpiter)
JE = None; JR_ = None
def je():
    global JE, JR_
    if JE is None:
        for k in ('escena', 'tiempo'): sys.modules.pop(k, None)
        sys.path.insert(0, P + '/espacio-venus/j'); JE = importlib.import_module('escena'); sys.path.pop(0)
        for k in ('escena', 'tiempo'): sys.modules.pop(k, None)
        os.environ['ASPECTO'] = '1.7778'; JR_ = JE.R(RH); JE.FLASH = []
    return JR_
def nubes(T, t, col, osc=1., rayos=False):
    r = je(); r.T = T + 300; r.fr = int(T * 24); im, c = r.seg(t, 1)
    lum = im.mean(2, keepdims=True); im = lum ** .95 * np.array(col, np.float32) * osc
    return im, c
