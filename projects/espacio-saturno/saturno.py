"""Si caes en Saturno… ¿flotas? — reel 9:16 (POV con casco, respiración y rótulos).
python3 saturno.py prueba T [T …]           -> build/p_T.jpg
python3 saturno.py render ini fin paso resto -> build/f/NNNN.jpg
python3 saturno.py audio                     -> build/audio.wav
Motor de gigantes gaseosos (nubes, líquido, metal, núcleo) de ../espacio-venus/j con la textura real de Saturno (NASA/JPL/SSI)
y sus anillos (perfil real de opacidad). Fotos: PIA04603 y PIA21895 (NASA/JPL-Caltech/SSI)."""
import numpy as np, cv2, sys, os, math, subprocess, importlib, ctypes as ct
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from functools import lru_cache
from scipy.interpolate import PchipInterpolator as Pch
from scipy.ndimage import map_coordinates
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); os.makedirs('build', exist_ok=True)
sys.path.insert(0, HERE + '/../comun'); import cierres as CI; sys.path.pop(0)
CIERRE, T_CI = 'guardar', 61.6
W, H, FPS, DUR = 1080, 1920, 24, 66.2
RH = int(os.environ.get('RH', 1280))
FD = HERE + '/../../assets/fonts/'
def sm(a, b, x): x = min(1, max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x)
eo = lambda k: 1 - (1 - min(1, max(0, k))) ** 3
VEN = HERE + '/../espacio-venus'
def carga(sub):
    for k in ('escena', 'tiempo'): sys.modules.pop(k, None)
    sys.path.insert(0, HERE + '/' + sub); m = importlib.import_module('escena'); sys.path.pop(0)
    for k in ('escena', 'tiempo'): sys.modules.pop(k, None)
    return m
JE = carga('j')      # copia local (HERE apunta al original) con el plasma en naranja
OFF = 100.      # el motor usa su propio reloj para rayos y paradas: lo apartamos

# ---------------- guion
T_PASS, T_ENT = 2.3, 12.5          # el bloque de hielo pasa rozando · entrada en la atmósfera
_tm = Pch([12.5, 35.0, 39.3, 47.7, 56.0, 61.6, 70], [9.6, 37, 44.4, 51.2, 59.4, 60.4, 61.6])
def t_jup(T):
    if T < T_ENT: return float(np.interp(T, [0, 9.0, T_ENT], [0, 6.2, 9.6]))
    return float(_tm(min(T, DUR)))
FLASH = [(27.6, (-9, -4, 26)), (28.5, (14, -9, 30)), (29.3, (-3, -14, 17)), (30.0, (-15, -10, 36)), (30.8, (8, -16, 20))]
JE.FLASH = [(a + OFF, p) for a, p in FLASH]
RESP = [(.1, 1.0, 1.3), (2.5, .45, .6), (3.55, .45, .6), (4.7, .55, .75), (6.2, .75, 1.0), (8.3, .95, 1.3), (11.4, .9, 1.2), (15.6, 1.0, 1.4), (19.8, 1.0, 1.4), (24.0, 1.1, 1.5),
        (32.4, 1.1, 1.5), (36.6, 1.1, 1.6), (44.2, 1.2, 1.7), (49.6, 1.3, 1.8), (54.4, 1.4, 2.0), (58.6, 1.2, 1.7)]
JE.RESP = RESP
SUN = np.array([-.55, .30, -.78]); SUN /= np.linalg.norm(SUN); RJ_ = 71.492      # radio del motor
KS = 60.268 / 71.492            # unidades del motor -> km de Saturno (radio ecuatorial 60.268 km)
RIN, ROUT = 74.658 / KS, 140.22 / KS     # anillos C..A (textura de opacidad real)

# ---------------- cámara en el espacio (Saturno en el origen, anillos en y=0)
AZS = math.atan2(SUN[0], -SUN[2])
def pol_(rho, y, az): return np.array([rho * math.sin(az), y, -rho * math.cos(az)])
def cam_esp(T):
    k = sm(2.6, 9.6, T)
    rho = 158.0 - 12 * k; y = 4.0 + 24 * k ** 1.2; az = AZS + 1.0 - .30 * k
    pos = pol_(rho, y, az)
    tg = np.array([math.cos(az), 0, math.sin(az)]); inw = -pos * np.array([1, 0, 1]); inw /= np.linalg.norm(inw)
    a0 = math.radians(76); fA = tg * math.cos(a0) + inw * math.sin(a0) + np.array([0, -.24, 0])       # a lo largo del anillo, Saturno a un lado
    fB = -pos + np.array([0, 8, 0])
    fA /= np.linalg.norm(fA); fB /= np.linalg.norm(fB); f = fA * (1 - k) + fB * k
    fov = 64 - 4 * k; roll = -.12 * (1 - k) + .05 * k
    q = T - T_PASS; e = math.exp(-max(0, q) / .5) * (q > -.15)
    roll += .25 * e * math.sin(q * 5); sh0 = .0015 + .018 * e
    sh = (JE.wob(T, 1) * sh0, JE.wob(T, 4) * sh0)
    w = sm(9.2, 12.4, T)
    if w > 0:   # caída: se une al camino del motor
        t = t_jup(T); c0, f0, r0, u0, p0 = JE.cam0(t, T); q0 = t / 9.6
        rA, rB = np.linalg.norm(pos), np.linalg.norm(p0); rr = math.exp(math.log(rA) * (1 - w) + math.log(rB) * w)
        d = pos / rA * (1 - w) + p0 / rB * w; pos = d / np.linalg.norm(d) * rr
        f = f / np.linalg.norm(f) * (1 - w) + f0 * w; fov = fov * (1 - w) + float(np.interp(q0, [0, 1], [38, 70])) * w; roll = roll * (1 - w) + (.30 * (1 - q0) - .05) * w
        sh = (sh[0] + JE.wob(T, 1) * .01 * w * sm(11, 12.6, T), sh[1] + JE.wob(T, 4) * .01 * w * sm(11, 12.6, T))
    return pos, f / np.linalg.norm(f), fov, roll, sh
_PROF = Pch([35.0, 37.2, 39.5, 43.6, 47.7, 52.0, 56.0, 61.6, 70], [204, 2500, 29000, 34000, 45000, 52500, 57400, 58232, 58232])
def altitud_km(T):
    """km sobre el nivel de 1 bar (negativo = profundidad), ya en escala de Saturno"""
    if T < T_ENT - .3:
        p = cam_esp(T)[0]; return (math.sqrt(p[0] ** 2 + (p[1] / .935) ** 2 + p[2] ** 2) - RJ_) * 1000 * KS
    if T < 35: a = float(JE.alt(t_jup(T))); return a * KS if a > 0 else a * 1.4
    return -float(_PROF(T))

# ---------------- anillos: plano y=0, opacidad y color reales (C, B, división de Cassini, A)
_RT = cv2.imread(HERE + '/build/2k_saturn_ring_alpha.png', -1)
RCOL = ((_RT[0, :, 2::-1].astype(np.float32) / 255) ** 2.2); ROP = _RT[0, :, 3].astype(np.float32) / 255
RCOL = cv2.GaussianBlur(RCOL[None], (0, 0), 1.2)[0]; ROP = cv2.GaussianBlur(ROP[None], (0, 0), 1.0)[0]
def anillo_mira(rr):
    u = (rr - RIN) / (ROUT - RIN); ok = (u >= 0) & (u < 1); i = np.clip(u * (len(ROP) - 1), 0, len(ROP) - 1.001)
    i0 = i.astype(np.int32); fr = i - i0; op = (ROP[i0] * (1 - fr) + ROP[i0 + 1] * fr) * ok
    col = RCOL[i0] * (1 - fr)[..., None] + RCOL[i0 + 1] * fr[..., None]
    return op, col
def anillo(im, c, pos, T):
    h, w = im.shape[:2]; f, r_, u = [np.array(list(x)) for x in (c.f, c.r, c.u)]
    if not hasattr(anillo, 'g') or anillo.g[0].shape != (h, w):
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); anillo.g = ((xx + .5 - w / 2) / (h / 2), -(yy + .5 - h / 2) / (h / 2))
    X, Y = anillo.g; d = f[None, None] + r_[None, None] * (X * c.t)[..., None] + u[None, None] * (Y * c.t)[..., None]
    d = d / np.linalg.norm(d, axis=-1, keepdims=True)
    dy = d[..., 1]; s = -pos[1] / np.where(np.abs(dy) < 1e-6, 1e-6, dy); ok = s > 0
    hx = pos[0] + d[..., 0] * s; hz = pos[2] + d[..., 2] * s; rr = np.hypot(hx, hz)
    fl = 1 / .935; oo = np.array([pos[0], pos[1] * fl, pos[2]]); dd = d * np.array([1, fl, 1]); a = (dd * dd).sum(-1); b = (dd * oo).sum(-1); q = b * b - a * (oo @ oo - RJ_ ** 2)
    hitp = (q > 0) & (b < 0); sp = np.where(hitp, (-b - np.sqrt(np.maximum(q, 0))) / a, 1e9)
    # sombra de los anillos sobre el planeta
    P = pos[None, None] + d * np.minimum(sp, 1e4)[..., None]; s2 = -P[..., 1] / SUN[1]
    Qx, Qz = P[..., 0] + SUN[0] * s2, P[..., 2] + SUN[2] * s2; op2, _ = anillo_mira(np.hypot(Qx, Qz))
    som_pl = 1 - .82 * op2 * (s2 > 0) * hitp; som_pl = cv2.GaussianBlur(som_pl.astype(np.float32), (0, 0), .8)
    im = im * som_pl[..., None]
    ok &= s < sp
    op, col = anillo_mira(rr); op = op * ok
    Q = np.stack([hx, np.zeros_like(hx), hz], -1); pr = Q @ SUN; perp = np.linalg.norm(Q - pr[..., None] * SUN, axis=-1); somb = (pr < 0) & (perp < RJ_)
    ady = np.maximum(np.abs(dy), .012); ope = 1 - (1 - np.clip(op, 0, .995)) ** (1 / ady)          # más opaco visto de canto
    arriba = pos[1] > 0; fw = np.clip(d @ SUN, 0, 1)
    luz = (1.15 if arriba else .35 + .9 * (1 - op)) * (1 + 1.2 * fw ** 6) * np.where(somb, .03, 1.0)
    ope = cv2.GaussianBlur(ope.astype(np.float32), (0, 0), .6)
    return im * (1 - ope[..., None]) + (col * luz[..., None] * 1.15) * ope[..., None]

# ---------------- rocas: cuerpo irregular (mapa de radios) trazado por rayos, sombreado suave
@lru_cache(None)
def roca_mapas(seed, Hm=256, Wm=512):
    A = JR_().A; rg = np.random.default_rng(seed); o = rg.uniform(0, 128, 3)
    th = (np.arange(Hm) + .5) / Hm * math.pi; ph = np.arange(Wm) / Wm * 2 * math.pi
    D = np.stack([np.sin(th)[:, None] * np.cos(ph)[None], np.cos(th)[:, None] + 0 * ph[None], np.sin(th)[:, None] * np.sin(ph)[None]], -1)
    def nz(k, sc): p = (D * sc + o + k * 17).reshape(-1, 3).T % 128; return (map_coordinates(A, p, order=1, mode='wrap').reshape(D.shape[:2]) - .5) * 2
    rad = 1 + .26 * nz(0, 4) + .11 * nz(1, 11) + .045 * nz(2, 28) + .018 * nz(3, 70)
    alb = .10 + .035 * nz(4, 20) + .02 * nz(5, 60)
    for _ in range(7):   # cráteres
        cc = rg.normal(size=3); cc /= np.linalg.norm(cc); ra = rg.uniform(.18, .5); ang = np.arccos(np.clip(D @ cc, -1, 1)) / ra
        dep = ra * .15; rad += np.where(ang < 1, -dep * (1 - ang ** 2), dep * .25 * np.exp(-((ang - 1) / .25) ** 2)); alb -= .008 * (ang < .8)
    e = 1 / np.sqrt((D[..., 0] / 1.22) ** 2 + (D[..., 1] / .80) ** 2 + (D[..., 2] / .96) ** 2); rad *= e
    P = D * rad[..., None]; dv = np.gradient(P, axis=0); du = np.roll(P, -1, 1) - np.roll(P, 1, 1)
    n = np.cross(du, dv); n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9; n *= np.sign((n * D).sum(-1, keepdims=True))
    return rad.astype(np.float32), n.astype(np.float32), np.clip(alb, .03, .3).astype(np.float32), float(rad.max())
def roca_ray(c, C, Rk, rot, h, w, seed, luz=1.0, esc=.5):
    """roca de radio Rk con centro C (relativo a la cámara). Devuelve color y alfa a tamaño (h, w) o None"""
    rad, nm, alb, rmax = roca_mapas(seed); Hm, Wm = rad.shape; Rm = rmax * Rk
    f, r_, u = [np.array(list(x)) for x in (c.f, c.r, c.u)]; zc = C @ f
    if zc < -Rm: return None
    hh, ww = int(h * esc), int(w * esc)
    if zc > Rm * 1.3:
        sx = ww / 2 + (C @ r_) / zc / c.t * hh / 2; sy = hh / 2 - (C @ u) / zc / c.t * hh / 2; rp = Rm / math.sqrt(max(zc * zc - Rm * Rm, 1e-6)) / c.t * hh / 2 * 1.15 + 2
        x0, x1, y0, y1 = int(max(0, sx - rp)), int(min(ww, sx + rp + 1)), int(max(0, sy - rp)), int(min(hh, sy + rp + 1))
    else: x0, x1, y0, y1 = 0, ww, 0, hh
    if x1 - x0 < 1 or y1 - y0 < 1: return None
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    d = f[None, None] + r_[None, None] * ((xx + .5 - ww / 2) / (hh / 2) * c.t)[..., None] + u[None, None] * (-(yy + .5 - hh / 2) / (hh / 2) * c.t)[..., None]
    d /= np.linalg.norm(d, axis=-1, keepdims=True); b = d @ C; disc = b * b - (C @ C - Rm * Rm); val = disc > 0
    t = np.maximum(b - np.sqrt(np.maximum(disc, 0)), .02); tmax = b + np.sqrt(np.maximum(disc, 0))
    def look(p):
        rp = np.linalg.norm(p, axis=-1); dl = (p @ rot) / rp[..., None]
        mu = ((np.arctan2(dl[..., 2], dl[..., 0]) / (2 * math.pi)) % 1 * Wm).astype(np.float32); mv = (np.arccos(np.clip(dl[..., 1], -1, 1)) / math.pi * Hm - .5).astype(np.float32)
        return rp, mu, mv
    for it in range(36):
        p = d * t[..., None] - C; rp, mu, mv = look(p); rl = cv2.remap(rad, mu, mv, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP) * Rk
        t = t + (rp - rl) * .6
    p = d * t[..., None] - C; rp, mu, mv = look(p); rl = cv2.remap(rad, mu, mv, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP) * Rk
    hit = val & (np.abs(rp - rl) < .01 * Rk) & (t < tmax) & (t > .01)
    if not hit.any(): return None
    n = cv2.remap(nm, mu, mv, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP) @ rot.T; a_ = cv2.remap(alb, mu, mv, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    inw = -np.array(list(c.p)); inw /= np.linalg.norm(inw) + 1e-9
    lam = np.clip(n @ SUN, 0, 1); bo = np.clip(n @ inw, 0, 1) * .28; rim = np.clip(1 + (n * d).sum(-1), 0, 1) ** 4 * lam * .6
    col = a_[..., None] * (lam[..., None] * 1.5 * np.array([1.0, .97, .92]) + bo[..., None] * np.array([1.0, .58, .30]) + .012) + rim[..., None] * np.array([.5, .45, .4]) * .3
    col = col * luz * hit[..., None]
    out = np.zeros((hh, ww, 3), np.float32); al = np.zeros((hh, ww), np.float32); out[y0:y1, x0:x1] = col; al[y0:y1, x0:x1] = hit
    al = cv2.GaussianBlur(al, (0, 0), .5)
    return cv2.resize(out, (w, h), interpolation=cv2.INTER_LINEAR), cv2.resize(al, (w, h), interpolation=cv2.INTER_LINEAR)[..., None]
def rotm(a, b, g):
    ca, sa, cb, sb, cg, sg = math.cos(a), math.sin(a), math.cos(b), math.sin(b), math.cos(g), math.sin(g)
    return np.array([[1, 0, 0], [0, ca, -sa], [0, sa, ca]]) @ np.array([[cb, 0, sb], [0, 1, 0], [-sb, 0, cb]]) @ np.array([[cg, -sg, 0], [sg, cg, 0], [0, 0, 1]])
ICE = np.array([.86, .93, 1.0], np.float32) * 4.2
def rocas(im, c, T, pos):
    """bloques de hielo del anillo alrededor (en el mundo); uno pasa rozando el casco"""
    on = 1 - sm(4.8, 8.2, T)
    if on <= 0: return im
    h, w = im.shape[:2]; f, r_, u = [np.array(list(x)) for x in (c.f, c.r, c.u)]
    rg = np.random.default_rng(9); n = 30; p0 = cam_esp(0)[0]
    base = rg.uniform(-1, 1, (n, 3)) * np.array([12, .6, 12]); sz = rg.uniform(.08, .9, n) ** 1.6 * 1.1
    vel = np.array([.35, 0, .55]); L = []
    for i in range(n):
        wp = p0 + (base[i] + vel * T + 12) % 24 - 12; wp[1] = p0[1] + base[i][1] - .1; p = wp - pos; z = p @ f
        if z > 1.2: L.append((z, i, p))
    q = T_PASS - T
    if -.6 < q < 2.6:   # el bloque que pasa rozando por la derecha
        L.append((1e9, -1, f * (26 * q + .6) + r_ * (1.35 + .25 * max(0, q)) + u * (.55 + .5 * max(0, q))))
    for z, i, p in sorted(L, key=lambda x: -x[0]):
        if i < 0: o = roca_ray(c, p, .8, rotm(T * 1.2, T * .9 + 1, T * .5), h, w, 3, 1.0, .5)
        else: o = roca_ray(c, p, sz[i], rotm(T * .3 + i, T * .25 + i * 2, i), h, w, 5 + i % 3, on * min(1, (z - 1.2) / 2), .5)
        if o is not None: im = im * (1 - o[1]) + (o[0] @ np.array([.3, .5, .2], np.float32))[..., None] * ICE
    return im

def particulas(im, c, T, n, box, vel, col, th, seed, shut=.03):
    h, w = im.shape[:2]; lay = np.zeros((h, w, 3), np.float32)
    f, rr, u = [np.array(list(x)) for x in (c.f, c.r, c.u)]
    q = np.random.default_rng(seed); p = q.uniform(-box, box, (n, 3)); br = q.random(n) ** 2
    P0 = (p + vel * T * .8 + box) % (2 * box) - box; P1 = P0 - vel * shut; pr = []
    for P in (P0, P1): z = P @ f; pr.append((np.stack([w / 2 + (P @ rr) / np.maximum(z, .05) / c.t * h / 2, h / 2 - (P @ u) / np.maximum(z, .05) / c.t * h / 2], -1), z))
    for i in range(n):
        z = pr[0][1][i]
        if z < .35 or pr[1][1][i] < .35 or z > box: continue
        a, b = pr[0][0][i], pr[1][0][i]
        if max(abs(a[0] - w / 2), abs(b[0] - w / 2)) > w * 2 or max(abs(a[1]), abs(b[1])) > h * 3 or math.hypot(a[0] - b[0], a[1] - b[1]) > h * .07: continue
        g = (1 - z / box) * (.25 + br[i]) * min(1, (z - .35) / .6)
        cv2.line(lay, tuple(int(v * 16) for v in a), tuple(int(v * 16) for v in b), tuple(float(v * g) for v in col), max(1, int(th * h / 1280 * 2.2 / z)), cv2.LINE_AA, 4)
    return im + lay + cv2.GaussianBlur(lay, (0, 0), h * .003) * .6

# ---------------- render 3D
JRr = None
def JR_():
    global JRr
    if JRr is None:
        JRr = JE.R(RH); r = JRr
        m = cv2.imread(HERE + '/build/8k_saturn.jpg')[:, :, ::-1].astype(np.float32) / 255
        m = cv2.resize(m, (r.M.shape[1], r.M.shape[0]), interpolation=cv2.INTER_AREA); m = np.clip(m + (m - cv2.GaussianBlur(m, (0, 0), 2.5)) * .7, 0, 1); mu = m.mean((0, 1)); m = np.clip((m - mu) * 1.7 + mu, 0, 1)
        r.M = np.ascontiguousarray((m ** 2.3 * .60 * np.array([1.04, 1.0, .92], np.float32)).astype(np.float32))
        run0 = r.run
        def run(fn, ch, *a):     # sin la sonda Galileo (es de Júpiter)
            if fn == 'probe': return np.zeros((r.h, r.w, 4), np.float32)
            return run0(fn, ch, *a)
        r.run = run
    return JRr
def espacio(T):
    r = JR_(); t = t_jup(T); r.T = T + OFF; r.fr = int(T * FPS)
    pos, f, fov, roll, sh = cam_esp(T); c = JE.cam(pos, f, fov=fov, roll=roll, sh=sh)[0]
    hgt = np.linalg.norm(pos) / RJ_ - 1; near = sm(.55, .04, hgt)
    im = r.run('planeta', 3, c, r.M, r.M.shape[1], r.M.shape[0], r.A, r.B, float(.6 + .010 * t), float(near), float(t))
    im = anillo(im, c, pos, T)
    on = 1 - sm(5.0, 8.5, T)
    if on > 0: im = particulas(im, c, T, 700, 8., np.array([-.9, .05, -1.5]), (.62 * on, .66 * on, .72 * on), 1.4, 41, .05)
    im = rocas(im, c, T, pos)
    return im, c, t
SATC = np.array([1.0, .84, .60], np.float32)
def tinte(im, t):   # las nubes de Saturno: amoniaco pálido y amarillo mantequilla
    k = sm(9.0, 11.0, t) * (1 - sm(36.6, 38, t)); L = im @ np.array([.3, .5, .2], np.float32)
    im = im * (1 - .72 * k) + (L[..., None] * SATC * 1.05) * .72 * k
    km = sm(44.0, 45.0, t) * (1 - sm(50.8, 51.6, t)); L = im @ np.array([.3, .5, .2], np.float32)     # metal: acero, sin lila
    im = im * (1 - .45 * km) + L[..., None] * np.array([.80, .90, 1.0], np.float32) * .45 * km
    kc = sm(50.8, 52.0, t); L = im @ np.array([.3, .5, .2], np.float32)                                 # núcleo: blanco caliente
    return im * (1 - .75 * kc) + L[..., None] * np.array([1.15, .88, .62], np.float32) * .75 * kc
def interior(T):
    r = JR_(); t = t_jup(T); r.T = T + OFF; r.fr = int(T * FPS)
    k = sum(t >= x for x in JE.CUTS); im, c = r.seg(t, k)
    X = [0, .8, .7, .7]
    for i, cut in enumerate(JE.CUTS):
        if i and cut - X[i] / 2 <= t < cut + X[i] / 2:
            o = r.seg(t, i if k == i + 1 else i + 1)[0]; a = sm(cut - X[i] / 2, cut + X[i] / 2, t); b = im if k == i + 1 else o; p = o if k == i + 1 else im; im = p * (1 - a) + b * a
    return tinte(im, t), c, t
def lluvia_helio(im, c, T):
    k = sm(43.4, 44.4, T) * (1 - sm(47.4, 48.2, T))
    if k <= 0: return im
    return particulas(im, c, T, 420, 6., np.array([.2, 11., .3]), (1.5 * k, 1.35 * k, 1.05 * k), 2.6, 61, .04)
def escena(T):
    if T < T_ENT - .4: im, c, t = espacio(T)
    else:
        im, c, t = interior(T)
        if T < T_ENT + .4:
            a = sm(T_ENT - .4, T_ENT + .4, T); o = espacio(T)[0]; im = o * (1 - a) + im * a
    r = JR_(); r.T = T + OFF
    im = r.fx(im, c, t); im = lluvia_helio(im, c, T)
    return grade(im, T, t)

def grade(im, T, t):
    h, w = im.shape[:2]
    im = im * float(np.interp(t, [28.5, 31.5, 36.2, 37.4], [1, 2.8, 2.8, 1]))   # bajo las nubes: que no quede negro
    kk = sm(31.4, 32.6, T) * (1 - sm(34.9, 35.5, T))
    if kk > 0:     # el calor de abajo ilumina la niebla (nunca negro)
        if not hasattr(grade, 'gy'): grade.gy = (np.linspace(0, 1, h, dtype=np.float32) ** 1.6)[:, None, None]
        im = im + kk * (.10 + .55 * grade.gy) * np.array([.55, .30, .12], np.float32)
    ex = np.interp(t, [0, 9, 10, 13, 20, 25, 30, 36, 38, 44, 45, 51, 52, 56.5, 62], [1.0, 1.0, .95, .92, 1.05, 1.25, 1.45, 1.75, 1.0, 1.0, .95, .95, .85, 1.0, 1.1]); im = np.maximum(im, 0) * ex
    s4 = cv2.resize(im, (w // 4, h // 4), interpolation=cv2.INTER_AREA); b = np.minimum(np.maximum(s4 - .75, 0), 4)
    bl = sum(cv2.GaussianBlur(b, (0, 0), h / 4 * q) * g for q, g in ((.006, .35), (.025, .22), (.08, .14))); im = im + cv2.resize(bl, (w, h), interpolation=cv2.INTER_CUBIC)
    a, b_, c_, d, e = 2.51, .03, 2.43, .59, .14; x = im * .78; x = np.clip(x * (a * x + b_) / (x * (c_ * x + d) + e), 0, 1) ** (1 / 2.2)
    if not hasattr(grade, 'vg'):
        yy, xx = np.mgrid[0:h, 0:w]; grade.vg = (1 - .30 * np.clip(np.hypot((xx - w / 2) / w * 1.1, (yy - h / 2) / h) * 1.45 - .35, 0, 1) ** 1.5)[..., None].astype(np.float32)
        X = (xx - w / 2) / (w / 2); Y = (yy - h * .5) / (h / 2); e = np.sqrt((np.abs(X) / 1.10) ** 3.4 + (np.abs(Y) / 1.045) ** 3.4 + 1e-6)
        grade.vis = (1 - np.clip((e - .90) / .12, 0, 1) ** 1.3).astype(np.float32); grade.edge = (np.exp(-((e - .905) / .012) ** 2) * np.clip(.4 - Y * .5 - X * .5, 0, 1)).astype(np.float32)
        A = JR_().A; grade.fogm = (np.clip((Y - .42) * 1.7, 0, 1) ** 1.4 * (.75 + .5 * cv2.GaussianBlur(cv2.resize(A[20], (w, h), interpolation=cv2.INTER_CUBIC), (0, 0), h / 30))).astype(np.float32)
    x = x * (1 - .25 * sm(61.2, 62.4, T))
    v = visera(T)
    x = x * grade.vg; x = x * (1 - v * (1 - grade.vis))[..., None] + v * (grade.edge * .12)[..., None] * np.array([.8, .9, 1.], np.float32)
    fog = JE.vaho(T) * (.30 + .25 * v); x = x * (1 - (grade.fogm * fog)[..., None]) + (grade.fogm * fog)[..., None] * np.array([.60, .62, .66], np.float32)
    return x
def visera(T): return 0. if __import__('os').environ.get('SIN_VISOR') else float(np.interp(T, [0, 11.5, 13.5, 50, 54, DUR], [1, 1, 0, 0, 1, 1]))

# ---------------- textos, marcador y panel
A, N, CH, CS = 'BarlowCondensed-ExtraBold', 'BarlowCondensed-Bold', 'ChakraPetch-Bold', 'ChakraPetch-SemiBold'
Fo = lru_cache(None)(lambda n, s: ImageFont.truetype(FD + n + '.ttf', s))
G = (255, 200, 92); B = (255, 255, 255); RJ = (255, 120, 70); AZ = (150, 215, 255)
CAP = [(0, 3.5, [('Saturno flotaría en el agua…', B, N, 86), ('SI CAES EN ÉL,', G, A, 124), ('¿FLOTAS?', G, A, 180)]),
       (3.8, 7.4, [('Estás en sus anillos:', B, N, 92), ('trozos de HIELO', G, A, 132), ('algunos como casas', B, N, 90)]),
       (7.7, 11.2, [('280.000 km de ancho…', B, N, 92), ('y solo 10 METROS', G, A, 132), ('de grosor en partes', B, N, 90)]),
       (11.5, 15.0, [('Caes a 90.000 km/h', G, A, 118), ('y entras ardiendo', B, N, 90), ('como un meteorito', B, N, 90)]),
       (15.3, 19.0, [('Así terminó la sonda', B, N, 90), ('CASSINI en 2017', G, A, 128), ('tras 13 años aquí', B, N, 90)]),
       (19.3, 23.0, [('Nubes de amoniaco', B, N, 92), ('a −140 °C', AZ, A, 170)]),
       (23.3, 27.0, [('Vientos de', B, N, 92), ('1.800 km/h', G, A, 172), ('7 veces un huracán', B, N, 90)]),
       (27.3, 31.0, [('Tormentas con rayos', B, N, 92), ('MILES DE VECES', G, A, 132), ('más potentes que aquí', B, N, 88)]),
       (31.3, 35.0, [('Y aquí pesas casi', B, N, 92), ('LO MISMO', G, A, 164), ('que en la Tierra', B, N, 92)]),
       (35.3, 39.0, [('Pero no hay suelo:', B, N, 92), ('el gas se vuelve', B, N, 90), ('LÍQUIDO', G, A, 172)]),
       (39.3, 43.2, [('A mitad de camino', B, N, 92), ('el hidrógeno', B, N, 92), ('SE VUELVE METAL', G, A, 128)]),
       (43.5, 47.5, [('Y aquí dentro', B, N, 92), ('LLUEVE HELIO', G, A, 144), ('según los modelos', B, N, 84)]),
       (47.8, 51.8, [('EL NÚCLEO:', G, A, 150), ('roca y hielo', B, N, 92), ('hasta 11.700 °C', RJ, A, 140)]),
       (52.1, 56.5, [('La respuesta:', B, N, 92), ('NO FLOTAS', G, A, 164), ('te hundes miles de km', B, N, 88)]),
       (56.8, 61.3, [('Solo flotarías donde el gas,', B, N, 84), ('aplastado, pesa', B, N, 88), ('COMO EL AGUA', G, A, 132)])]
NC = len(CAP)
YD = {}; YC, XI, XD = 340, 72, 790
@lru_cache(None)
def bloque(i):
    Lns = CAP[i][2]; Rr = []; Tt = []; tot = 0
    xd = 868 if i >= NC else XD
    for s, c, f, z in Lns:
        while Fo(f, z).getlength(s) > xd - XI: z -= 2
        Tt.append((s, c, Fo(f, z), z)); tot += int(z * 1.03)
    y = YD.get(i, YC + tot // 2) - tot // 2; n = 0
    for s, c, f, z in Tt:
        x = XI
        for w in s.split(' '):
            l = f.getlength(w); P = 36; im = Image.new('RGBA', (int(l) + 2 * P, int(z * 1.35) + 2 * P), (0, 0, 0, 0)); m = Image.new('L', im.size, 0)
            ImageDraw.Draw(m).text((P, P + 5), w, font=f, fill=255, stroke_width=5)
            im.putalpha(m.filter(ImageFilter.GaussianBlur(9)).point(lambda v: int(v * .85))); ImageDraw.Draw(im).text((P, P), w, font=f, fill=c + (255,), stroke_width=1, stroke_fill=(0, 0, 0, 120))
            Rr.append((im, int(x) - P, int(y) - P, n)); x += l + f.getlength(' '); n += 1
        y += int(z * 1.03)
    return Rr, tot, YD.get(i, YC + tot // 2)
@lru_cache(None)
def velo(h, yc):
    y, x = np.mgrid[0:H // 4, 0:W // 4]; m = np.exp(-((y * 4 - yc) / (h * .66 + 110)) ** 2 - ((x * 4 - 430) / 560) ** 4) * 120
    return Image.fromarray(np.dstack([np.zeros_like(m)] * 3 + [m]).astype(np.uint8), 'RGBA').resize((W, H), Image.BILINEAR)
def fade(im, al):
    if al >= .995: return im
    im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * max(0, al)))); return im
def rotulos(im, t):
    act = [(i, a, b, *bloque(i), min(1, (b - t) / .22) if b < DUR else 1) for i, (a, b, L) in enumerate(CAP) if a <= t < b]
    for i, a, b, Rr, tot, yc, out in act:
        if i != NC: im.alpha_composite(fade(velo(tot, yc), out * (eo((t - a) / .35) if a > 0 else 1)))
    for i, a, b, Rr, tot, yc, out in act:
        for w, x, y, n in Rr:
            k = 1 if a == 0 else eo((t - a - n * .06) / .28) if i != 1 else eo((t - a) / .12)
            if k > 0: im.alpha_composite(fade(w, k * out), (max(0, x), y + int((1 - k) * 34 - (1 - out) * 14)))
def es(v, d=0): return (f'{v:,.{d}f}').replace(',', 'X').replace('.', ',').replace('X', '.')
@lru_cache(None)
def sombra_hud(w, h):
    y, x = np.mgrid[0:h, 0:w].astype(np.float32); m = np.exp(-((x - w * .40) / (w * .55)) ** 4 - ((y - h * .5) / (h * .42)) ** 4) * 140
    return Image.fromarray(np.dstack([np.zeros_like(m)] * 3 + [m]).astype(np.uint8), 'RGBA').filter(ImageFilter.GaussianBlur(30))
def numero(d, s, X, Y, fn, col):
    x = X; w0 = fn.getlength('0')
    for ch in s:
        cw = w0 if ch.isdigit() else fn.getlength(ch); d.text((x + (cw - fn.getlength(ch)) / 2 if ch.isdigit() else x, Y), ch, font=fn, fill=col + (255,), anchor='ls', stroke_width=2, stroke_fill=(0, 0, 0, 160)); x += cw
# perfil interior de Saturno (profundidad en km bajo el nivel de 1 bar): modelos
_Z = [-90000, -300, -50, 0, 100, 204, 1000, 2500, 29000, 34000, 45000, 58232]
_TC = [-180, -180, -175, -140, -40, 60, 1000, 2000, 6000, 6500, 9000, 11700]
_PB = [1e-9, .01, .2, 1, 8, 20, 1e3, 1e4, 2e6, 3e6, 1e7, 4e7]
_GZ = [-90000, -60000, -1000, 0, 2500, 29000, 45000, 58232]; _GV = [.16, .22, 1.03, 1.07, 1.1, 1.2, .7, 0]
def ip(z, X, Y): return float(np.interp(z, X, Y))
def hud(im, T):
    on = sm(.6, 1.4, T) * (1 - sm(61.2, 61.8, T)) * (1 - .85 * sm(15.1, 15.5, T) * (1 - sm(18.9, 19.3, T)))
    if on <= 0: return
    o = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o); X, Y = 72, 1330
    o.alpha_composite(sombra_hud(760, 420), (0, Y - 180))
    a = altitud_km(T); z = -a
    if a > 0: lab, s, C = 'ALTITUD', (es(a) if a >= 10 else es(a, 1)) + ' km', (150, 220, 255)
    else: lab, s, C = 'PROFUNDIDAD', (es(-a) if -a >= 10 else es(-a, 1)) + ' km', (255, 170, 90) if z < 29000 else (190, 200, 255) if z < 45000 else (255, 220, 150)
    tc = ip(z, _Z, _TC); pb = math.exp(ip(z, _Z, [math.log(v) for v in _PB])); g = ip(z, _GZ, _GV)
    ps = 'vacío' if pb < 1e-3 else es(pb, 1) + ' bar' if pb < 100 else es(pb) + ' bar' if pb < 1e6 else es(pb / 1e6, 1) + ' millones bar'
    info = [('TEMPERATURA', f'{es(tc)} °C'), ('PRESIÓN', ps), ('GRAVEDAD', es(g, 2) + ' g')]
    d.rectangle((X, Y - 120, X + 7, Y - 94), fill=C + (255,)); d.text((X + 20, Y - 91), lab, font=Fo(CS, 34), fill=C + (255,), anchor='ls')
    tag, tc_ = ('MODELO', (255, 200, 92))
    if z < 0: tag = ''
    fn = Fo(CS, 24); lw = fn.getlength(tag); xt = X + 20 + Fo(CS, 34).getlength(lab) + 18
    if tag: d.rounded_rectangle((xt, Y - 122, xt + lw + 24, Y - 88), 8, outline=tc_ + (230,), width=2); d.text((xt + 12, Y - 96), tag, font=fn, fill=tc_ + (255,), anchor='ls')
    numero(d, s, X, Y + 8, Fo(CH, 108), (255, 255, 255))
    for j, (lb, v) in enumerate(info):
        yy = Y + 66 + j * 50; d.text((X, yy), lb, font=Fo(CS, 30), fill=(200, 210, 220, 230), anchor='ls', stroke_width=2, stroke_fill=(0, 0, 0, 140))
        d.text((X + 250, yy), v, font=Fo(CH, 38), fill=(C if j == 0 else (255, 255, 255)) + (255,), anchor='ls', stroke_width=2, stroke_fill=(0, 0, 0, 140))
    d.text((X, Y + 66 + len(info) * 50 + 4), 'Video creado con KometaSym.com · recreación 3D', font=Fo(CS, 22), fill=(205, 200, 200, 175), anchor='ls')
    im.alpha_composite(fade(o, on))
    panel(im, T, z)
HITOS = [(-45000, '45.000 km', 'ANILLOS: HIELO', (200, 225, 255)), (-1500, '+1.500 km', 'aquí ardió la Cassini', (255, 170, 90)), (0, '0 km', '"superficie": 1 bar', (255, 255, 255)),
         (200, '200 km', 'nubes de agua y rayos', (150, 210, 255)), (2000, '2.000 km', 'el gas se vuelve líquido', (255, 170, 90)),
         (29000, '29.000 km', 'HIDRÓGENO METÁLICO', (190, 200, 255)), (34000, '34.000 km', 'lluvia de helio', (255, 235, 190)), (45000, '45.000 km', 'núcleo difuso', (255, 200, 120)), (58232, '58.232 km', 'CENTRO', (255, 255, 255))]
def sval(z): return math.copysign(abs(z) ** (1 / 3), z)
@lru_cache(None)
def corte_base(R=88):
    n = 2 * R + 40; yy, xx = np.mgrid[0:n, 0:n].astype(np.float32); X = (xx - n / 2) / R; Y = (yy - n / 2) / R; r = np.sqrt(X * X + Y * Y)
    ang = np.degrees(np.arctan2(-Y, X)); cut = (ang > -95) & (ang < -5)
    stops = [(0, (1.0, .92, .70)), (.14, (.95, .70, .36)), (.24, (.64, .52, .46)), (.27, (.55, .62, .85)), (.48, (.42, .52, .80)), (.50, (.20, .30, .54)), (.965, (.30, .38, .58)), (.975, (.86, .76, .56)), (1.0, (.86, .76, .56))]
    col = np.zeros((n, n, 3), np.float32)
    for k in range(3): col[..., k] = np.interp(r, [a for a, b in stops], [b[k] for a, b in stops])
    sh = .75 + .25 * np.clip(-X * .5 - Y * .5 + .3, 0, 1); col *= sh[..., None]
    for rb in (.25, .49, .97): col *= (1 - .30 * np.exp(-((r - rb) / .006) ** 2))[..., None]
    a = np.clip((1.0 - r) * R + .5, 0, 1); return col, cut, a, r, X, Y
_TXP = None
def corte(T):
    global _TXP
    R = 88; col, cut, a, r, X, Y = corte_base(R); n = col.shape[0]
    if _TXP is None: _TXP = cv2.resize(cv2.imread(HERE + '/build/8k_saturn.jpg')[:, :, ::-1].astype(np.float32) / 255, (1024, 512), interpolation=cv2.INTER_AREA)
    zz = np.sqrt(np.clip(1 - X * X - Y * Y, 0, 1)); lon = np.arctan2(X, zz) + T * .25 + 2.0; lat = np.arcsin(np.clip(-Y, -1, 1))
    tx = cv2.remap(_TXP, ((lon / (2 * math.pi)) % 1 * 1024).astype(np.float32), ((.5 - lat / math.pi) * 512).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    lit = np.clip(-X * .55 - Y * .35 + zz * .75, 0, 1) ** .8 * .95 + .08
    img = np.where(cut[..., None], col, tx * lit[..., None] * 1.15)
    rim = np.exp(-((r - 1.02) / .035) ** 2) * (r > 1); glow = np.array([.9, .75, .55]) * rim[..., None] * .6
    rgb = np.clip(img * a[..., None] + glow, 0, 1); al = np.clip(a + rim * .9, 0, 1)
    return np.dstack([rgb * 255, al * 255]).astype(np.uint8), n, R
def panel(im, T, z):
    on = sm(.9, 1.7, T) * (1 - sm(61.2, 61.8, T))
    if on <= 0: return
    on *= 1 - sm(15.1, 15.5, T) * (1 - sm(18.9, 19.3, T))    # deja sitio a las fotos de la Cassini
    if on <= 0: return
    cx, cy = 860, 775; ci, n, R = corte(T); o = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    # anillos alrededor del corte (a escala: C 1,24 · B 1,53-1,95 · A 2,03-2,27), vistos casi de canto
    for rr_, aa in ((2.27, 170), (2.03, 170), (1.95, 230), (1.53, 200), (1.24, 110)): d.ellipse((cx - R * rr_, cy - R * rr_ * .16, cx + R * rr_, cy + R * rr_ * .16), outline=(230, 190, 140, aa), width=2)
    o.alpha_composite(Image.fromarray(ci, 'RGBA'), (cx - n // 2, cy - n // 2))
    d = ImageDraw.Draw(o)
    for rr_, aa in ((2.27, 170), (2.03, 170), (1.95, 230), (1.53, 200), (1.24, 110)): d.arc((cx - R * rr_, cy - R * rr_ * .16, cx + R * rr_, cy + R * rr_ * .16), 0, 180, fill=(230, 190, 140, aa), width=2)
    th = math.radians(-95); rr = min(2.3, 1 + max(0, -z) / 60268) if z < 0 else 1 - z / 58232
    ux, uy = math.cos(th), -math.sin(th)
    if z > 0: d.line([(cx + ux * R, cy + uy * R), (cx + ux * R * rr, cy + uy * R * rr)], fill=(255, 230, 160, 230), width=3)
    px, py = cx + ux * R * rr, cy + uy * R * rr
    for rad, al_ in ((16, 50), (10, 110), (6, 255)): d.ellipse((px - rad, py - rad, px + rad, py + rad), fill=(255, 255, 255, al_) if rad == 6 else (255, 200, 92, al_))
    X0, Yc, sp, win = 1010, 1085, 34, 6.0; sc = sval(z)
    d.line([(X0, Yc - sp * win), (X0, Yc + sp * win)], fill=(255, 255, 255, 70), width=2)
    for zh, num, txt, cc in HITOS:
        sv = sval(zh); y = Yc + (sv - sc) * sp; dist = abs(sv - sc)
        if dist > win: continue
        f = (1 - dist / win) ** .7; act = math.exp(-(dist / 1.0) ** 2); pas = (z >= zh)
        fn = Fo(CS, int(22 + 6 * act)); fn2 = Fo(CH, int(24 + 8 * act)); a_ = int(255 * f * (1 if not pas or act > .2 else .55))
        if act > .05: d.rounded_rectangle((X0 - 22 - max(fn.getlength(txt), fn2.getlength(num)) - 16, y - 34 - 6 * act, X0 - 14, y + 30 + 6 * act), 10, fill=(10, 12, 18, int(170 * act * f)), outline=cc + (int(200 * act),), width=2)
        d.text((X0 - 24, y - 2), num, font=fn2, fill=cc + (a_,), anchor='rs', stroke_width=2, stroke_fill=(0, 0, 0, int(.6 * a_)))
        d.text((X0 - 24, y + 24 + 4 * act), txt, font=fn, fill=(235, 235, 240, a_), anchor='rs', stroke_width=2, stroke_fill=(0, 0, 0, int(.6 * a_)))
        d.ellipse((X0 - 6, y - 6, X0 + 6, y + 6), fill=cc + (int(255 * f),))
    d.polygon([(X0 + 6, Yc), (X0 + 24, Yc - 11), (X0 + 24, Yc + 11)], fill=(255, 255, 255, 255))
    im.alpha_composite(fade(o, on))

# ---------------- fotos reales de la Cassini (NASA/JPL-Caltech/SSI)
FOTOS = [(15.4, 17.35, 'PIA04603', 'La sonda Cassini', 'NASA/JPL'), (17.3, 19.05, 'PIA21895', 'Su última foto: donde iba a caer', 'NASA/JPL-Caltech/SSI')]
@lru_cache(None)
def tarjeta(nid, txt, cred):
    f = cv2.imread(HERE + f'/build/fotos/{nid}.jpg')[:, :, ::-1]; h0, w0 = f.shape[:2]; s_ = min(h0, w0)
    f = f[(h0 - s_) // 2:(h0 + s_) // 2, (w0 - s_) // 2:(w0 + s_) // 2]; tw = 440; f = cv2.resize(f, (tw, tw), interpolation=cv2.INTER_AREA)
    P = 40; cw, chh = tw + 2 * P, tw + 2 * P + 96
    o = Image.new('RGBA', (cw, chh), (0, 0, 0, 0)); sh = Image.new('L', (cw, chh), 0); ImageDraw.Draw(sh).rounded_rectangle((P - 6, P, P + tw + 6, P + tw + 92), 26, fill=190)
    o.putalpha(sh.filter(ImageFilter.GaussianBlur(18))); d = ImageDraw.Draw(o)
    d.rounded_rectangle((P - 8, P - 8, P + tw + 8, P + tw + 86), 24, fill=(14, 16, 22, 235), outline=(255, 255, 255, 60), width=2)
    m = Image.new('L', (tw, tw), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, tw - 1, tw - 1), 18, fill=255); ph = Image.fromarray(f).convert('RGBA'); ph.putalpha(m); o.alpha_composite(ph, (P, P))
    d.text((P + 14, P + tw + 42), txt, font=Fo(N, 40), fill=(255, 255, 255, 255), anchor='ls')
    d.text((P + 14, P + tw + 72), 'Foto real · ' + cred, font=Fo(CS, 22), fill=(200, 205, 215, 210), anchor='ls')
    return o
def fotos(im, T):
    for a, b, nid, txt, cred in FOTOS:
        if not a <= T < b: continue
        k = eo((T - a) / .35) * min(1, (b - T) / .25); c = tarjeta(nid, txt, cred); z = .92 + .08 * k + .015 * (T - a)
        cc = c.resize((int(c.width * z), int(c.height * z)), Image.BICUBIC); cc = fade(cc, k)
        im.alpha_composite(cc, (int(W / 2 - cc.width / 2), int(955 - cc.height / 2 + (1 - k) * 30)))

def cuadro(T):
    x = escena(T)
    x = cv2.resize(x, (W, H), interpolation=cv2.INTER_LANCZOS4); x = x + (x - cv2.GaussianBlur(x, (0, 0), 1.6)) * .35
    x = x + np.random.default_rng(int(T * FPS)).normal(size=(H, W, 1)).astype(np.float32) * .010
    im = Image.fromarray((np.clip(x, 0, 1) * 255 + .5).astype(np.uint8)).convert('RGBA')
    hud(im, T); fotos(im, T); rotulos(im, T)
    if T >= T_CI: CI.aplicar(im, T, CIERRE, T_CI)
    return np.asarray(im.convert('RGB'))

def audio():
    from scipy.signal import butter, sosfilt
    sr = 48000; n = int(DUR * sr); t = np.arange(n) / sr; r = np.random.default_rng(4)
    bp = lambda x, lo, hi: sosfilt(butter(2, [lo, hi], 'band', fs=sr, output='sos'), x)
    lp = lambda x, fc: sosfilt(butter(2, fc, 'low', fs=sr, output='sos'), x)
    env = lambda P: np.interp(t, [a for a, b in P], [b for a, b in P])
    out = np.zeros((n, 2)); st = lambda x, d=900: np.stack([x, np.roll(x, d)], 1)
    def put(x, at, d=0):
        i = int(at * sr)
        if i < 0: x = x[-i:]; i = 0
        L = min(len(x), n - i)
        if L > 0: out[i:i + L] += st(x[:L], d)
    # espacio: zumbido grave
    out += ((np.sin(2 * np.pi * 41 * t) * .05 + lp(r.normal(size=n), 90) * 1.3) * env([(0, .8), (9, 1), (12, .6), (13.5, 0)]))[:, None]
    # el bloque de hielo pasa rozando: silbido que crece, zumbido que cruza de derecha a izquierda
    L = int(2.6 * sr); k = np.arange(L) / sr; tc = 2.0; e = np.exp(-((k - tc) / .55) ** 2) + .25 * (k / tc) ** 3 * (k < tc)
    x = bp(r.normal(size=L), 180, 2600) * e * 2.0 + np.sin(2 * np.pi * np.cumsum(70 + 40 * np.tanh((tc - k) * 4)) / sr) * e * .9
    pan = np.tanh((k - tc) * 5); i0 = int((T_PASS - tc) * sr); m = min(L, n - i0)
    out[i0:i0 + m, 0] += x[:m] * (1 + pan[:m]) * .7; out[i0:i0 + m, 1] += x[:m] * (1 - pan[:m]) * .7
    for j in range(26):   # polvo del anillo contra el casco
        a = r.uniform(.2, 7.5); Lc = int(r.integers(150, 700)); put(bp(r.normal(size=Lc), 2000, 9000) * np.exp(-np.arange(Lc) / (Lc / 6)) * r.uniform(.08, .35), a, int(r.integers(-400, 400)))
    # caída y entrada: viento creciente y rugido del plasma
    ro = lp(r.normal(size=n), 260) * 6 + bp(r.normal(size=n), 300, 3000) * .5
    out += st(ro * env([(9.6, 0), (11.6, .35), (12.8, .95), (14.8, .55), (16.6, .28), (34.2, .30), (35.2, 0)]), 600)
    gu = lp(r.normal(size=n), 120) * 7 * (1 + .6 * np.sin(t * .7) * np.sin(t * .23)); out += st(gu * env([(13.8, 0), (15.8, .5), (33, .55), (35.2, 0)]), 2000)
    hail = np.zeros(n); k_ = int(14.0 * sr)
    while k_ < int(22.0 * sr):
        k_ += int(r.exponential(sr * .025)); Lc = int(r.integers(150, 500)); hail[k_:k_ + Lc] += bp(r.normal(size=Lc), 1800, 7000) * np.exp(-np.arange(Lc) / (Lc / 5)) * r.uniform(.1, .5)
    out += st(hail, 300)
    out += st(bp(r.normal(size=n), 3000, 11000) * env([(22.2, 0), (23.6, .18), (30.6, .16), (32, 0)]), 1500)
    for a, p in FLASH:
        i = int(a * sr); L = int(3.5 * sr); k = np.arange(L); e = np.exp(-k / (.7 * sr)) * (1 - np.exp(-k / (.02 * sr)))
        x = lp(r.normal(size=L), 180) * e * 9 + bp(r.normal(size=L), 600, 4000) * np.exp(-k / (.12 * sr)) * .8; out[i:i + L] += st(x, 300)[:len(out[i:i + L])]
    for j in range(9):   # últimas señales de la Cassini: pitidos y un tono que se corta
        a = 15.7 + j * .34; L = int(.06 * sr); put(np.sin(2 * np.pi * 1760 * np.arange(L) / sr) * np.minimum(1, (L - np.arange(L)) / 300) * .30, a, 0)
    L = int(1.5 * sr); k = np.arange(L) / sr; put(np.sin(2 * np.pi * 1760 * k) * .16 * np.minimum(1, (L - np.arange(L)) / 60), 18.75 - 1.5, 0)
    for a in (T_ENT - .2, 35.0, 39.3, 47.7):   # bouuum en los cambios de capa
        L = int(2.6 * sr); k = np.arange(L) / sr; put((np.sin(2 * np.pi * (38 + 40 * np.exp(-k / .12)) * k) * 1.6 + lp(r.normal(size=L), 160) * 3) * np.exp(-k / .7) * (1 - np.exp(-k / .01)), a, 500)
    # océano de hidrógeno: grave, líquido, burbujas
    fl = lp(r.normal(size=n), 70) * 9 * (1 + .5 * np.sin(t * 1.3)); out += st(fl * env([(34.6, 0), (36, .7), (38.8, .7), (40, 0)]), 2400)
    bub = np.zeros(n)
    for j in range(120):
        a = int(r.uniform(35, 39.5) * sr); Lc = int(r.integers(1500, 5000)); f0 = r.uniform(120, 420); k = np.arange(Lc) / sr
        bub[a:a + Lc] += np.sin(2 * np.pi * f0 * (1 + 2.5 * k) * k) * np.exp(-k / .03) * r.uniform(.05, .2)
    out += st(bub, 700)
    # hidrógeno metálico: zumbido eléctrico y chasquidos
    hum = (np.sign(np.sin(2 * np.pi * 50 * t)) * .3 + np.sin(2 * np.pi * 100 * t) * .5 + np.sin(2 * np.pi * 150 * t) * .25) * (1 + .3 * np.sin(t * 5)); hum = lp(hum, 900)
    out += st(hum * env([(38.8, 0), (40.4, .18), (46.6, .18), (48.2, 0)]), 200)
    zz = np.zeros(n); k_ = int(39.4 * sr)
    while k_ < int(47.6 * sr):
        k_ += int(r.exponential(sr * .12)); Lc = int(r.integers(200, 1200)); zz[k_:k_ + Lc] += bp(r.normal(size=Lc), 1500, 9000) * np.exp(-np.arange(Lc) / (Lc / 6)) * r.uniform(.15, .8)
    out += st(zz, 250)
    # núcleo: dron profundo que crece y crujidos de presión
    dr = (np.sin(2 * np.pi * 36 * t) + .6 * np.sin(2 * np.pi * 54 * t) + .3 * np.sin(2 * np.pi * 72.3 * t)) * .35 + lp(r.normal(size=n), 60) * 4
    out += st(dr * env([(47.0, 0), (49, .5), (56, .8), (60, .5), (62, .2), (DUR, 0)]), 1800)
    cr = np.zeros(n); k_ = int(50 * sr)
    while k_ < int(60 * sr):
        k_ += int(r.exponential(sr * 1.1)); Lc = int(r.integers(3000, 12000)); k = np.arange(Lc) / sr; cr[k_:k_ + Lc] += np.sin(2 * np.pi * r.uniform(90, 200) * k * (1 - .3 * k)) * np.exp(-k / .15) * r.uniform(.05, .15)
    out += st(cr, 400)
    pad = (np.sin(2 * np.pi * 55 * t) + .5 * np.sin(2 * np.pi * 82.5 * t) + .3 * np.sin(2 * np.pi * 110 * t)) * env([(61, 0), (62.5, .10), (65, .10), (DUR, 0)]); out += pad[:, None]
    # casco: respiración (protagonista), latidos después del golpe y cerca del centro
    sys.path.insert(0, HERE + '/../comun'); from casco import Casco; sys.path.pop(0)
    C = Casco(DUR, sr); C.respira(RESP, lambda a: float(np.interp(a, [0, 2.4, 3.5, 8, 14, 25, 40, 55, 62], [1.2, 1.15, 1.25, 1.0, .82, .68, .58, .55, .5])))   # protagonista al inicio y más baja después
    C.zumbido(lambda tt: np.interp(tt, [0, 12, 14, 50, 54, DUR], [1, 1, .5, .5, .9, .9]))
    C.latido(T_PASS + .2, 7.5, .34, .18, .80); C.latido(53.5, 61.0, .16, .28, .78)
    du = np.abs(C.mix).mean(1); du = np.convolve(du, np.ones(4800) / 4800, 'same'); du = np.clip(du / (np.percentile(du, 99) + 1e-9), 0, 1)
    out = out / (np.abs(out).max() + 1e-9) * .62 * (1 - .40 * du)[:, None] + C.mix
    def clic(): L = int(.05 * sr); return bp(r.normal(size=L), 1800, 7000) * np.exp(-np.arange(L) / sr / .0022) * 1.0
    def pop(): L = int(.12 * sr); k = np.arange(L) / sr; return np.sin(2 * np.pi * np.cumsum(420 + 800 * np.exp(-k / .018)) / sr) * np.exp(-k / .035) * .35
    def ding(): L = int(1.4 * sr); k = np.arange(L) / sr; return sum(np.sin(2 * np.pi * 1568 * m_ * k) * a_ * np.exp(-k / d_) for m_, a_, d_ in ((1, 1, .45), (2.76, .35, .18), (5.4, .15, .08))) * .25
    def whoosh(): L = int(.8 * sr); k = np.arange(L) / sr; return bp(r.normal(size=L), 250, 2800) * np.sin(np.pi * k / .8) ** 2 * .25
    for at, kk in CI.sonidos(CIERRE, T_CI):
        g = {'whoosh': whoosh, 'pop': pop, 'clic': clic, 'ding': ding}[kk](); i = int((at - (.4 if kk == 'whoosh' else 0)) * sr); m = min(len(g), n - i)
        if m > 0: out[i:i + m] += g[:m, None]
    out *= env([(0, 0), (.1, 1), (DUR - .6, 1), (DUR, 0)])[:, None]
    out = np.tanh(out * 1.15) / 1.05; out = out / np.abs(out).max() * .89
    import wave
    with wave.open('build/audio.wav', 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((out * 32767).astype(np.int16).tobytes())

if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'prueba':
        import time
        for x in sys.argv[2:]:
            a = time.time(); im = cuadro(float(x)); cv2.imwrite(f'build/p_{float(x):05.2f}.jpg', im[..., ::-1], [1, 90]); print(x, round(time.time() - a, 2), flush=True)
    elif m == 'render':
        a, b, p, r = map(int, sys.argv[2:6]); os.makedirs('build/f', exist_ok=True)
        for n in range(a, b)[r::p]:
            q = f'build/f/{n:04d}.jpg'
            if not os.path.exists(q): cv2.imwrite(q + '.t.jpg', cuadro(n / FPS)[..., ::-1], [1, 95]); os.replace(q + '.t.jpg', q); print(n, flush=True)
    elif m == 'audio': audio()
    elif m == 'nframes': print(int(DUR * FPS))
