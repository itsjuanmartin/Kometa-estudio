"""Viaje al centro de Júpiter atravesando sus anillos — reel 9:16, 66 s.
python3 centro.py prueba T [T …]           -> build/p_T.jpg
python3 centro.py render ini fin paso resto -> build/f/NNNN.jpg
python3 centro.py audio                     -> build/audio.wav
Motor de Júpiter (nubes, líquido, metal, núcleo) de ../espacio-venus/j. Anillos, rocas y grieta del casco aquí."""
import numpy as np, cv2, sys, os, math, subprocess, importlib, ctypes as ct
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from functools import lru_cache
from scipy.interpolate import PchipInterpolator as Pch
from scipy.ndimage import map_coordinates
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); os.makedirs('build', exist_ok=True)
W, H, FPS, DUR = 1080, 1920, 24, 66.0
RH = int(os.environ.get('RH', 1280))
FD = HERE + '/../../assets/fonts/'
def sm(a, b, x): x = min(1, max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x)
eo = lambda k: 1 - (1 - min(1, max(0, k))) ** 3
VEN = HERE + '/../espacio-venus'
def carga(sub):
    for k in ('escena', 'tiempo'): sys.modules.pop(k, None)
    sys.path.insert(0, VEN + '/' + sub); m = importlib.import_module('escena'); sys.path.pop(0)
    for k in ('escena', 'tiempo'): sys.modules.pop(k, None)
    return m
JE = carga('j')
OFF = 100.      # el motor de Júpiter usa su propio reloj para rayos y paradas: lo apartamos

# ---------------- guion
T_HIT, T_ENT = 1.9, 13.0
_tm = Pch([13, 33, 41, 49.5, 57.5, 66], [9.6, 37, 44.4, 51.2, 60.0, 61.6])
def t_jup(T):
    if T < T_ENT: return float(np.interp(T, [0, 9.6, T_ENT], [0, 6.2, 9.6]))
    return float(_tm(min(T, DUR)))
FLASH = [(24.3, (-9, -4, 26)), (25.4, (14, -9, 30)), (26.1, (-3, -14, 17)), (27.0, (-15, -10, 36)), (28.0, (8, -16, 20))]
JE.FLASH = [(a + OFF, p) for a, p in FLASH]
RESP = [(.1, 1.0, 1.3), (2.55, .45, .6), (3.65, .45, .6), (4.8, .55, .75), (6.3, .75, 1.0), (8.4, .95, 1.3), (11.6, .9, 1.2), (15.6, 1.0, 1.4), (19.8, 1.0, 1.4), (29.2, 1.0, 1.4),
        (33.6, 1.1, 1.5), (41.4, 1.1, 1.6), (49.8, 1.2, 1.7), (54.2, 1.3, 1.8), (58.4, 1.4, 2.0), (62.6, 1.2, 1.7)]
JE.RESP = RESP
SUN = np.array([-.55, .30, -.78]); SUN /= np.linalg.norm(SUN); RJ_ = 71.492

# ---------------- cámara en el espacio (unidades: miles de km, Júpiter en el origen, anillos en y=0)
AZS = math.atan2(SUN[0], -SUN[2]); HK = [64, -.30]
def pol_(rho, y, az): return np.array([rho * math.sin(az), y, -rho * math.cos(az)])
def cam_esp(T):
    k = sm(3.2, 9.4, T)
    rho = 126.0 + 64 * k; y = 1.6 + 26 * k ** 1.3; az = AZS + 1.05 - .25 * k
    pos = pol_(rho, y, az)
    tg = np.array([math.cos(az), 0, math.sin(az)]); inw = -pos * np.array([1, 0, 1]); inw /= np.linalg.norm(inw)
    fA = tg * math.cos(math.radians(HK[0])) + inw * math.sin(math.radians(HK[0])) + np.array([0, HK[1], 0])
    fB = -pos + np.array([0, 44, 0])
    fA /= np.linalg.norm(fA); fB /= np.linalg.norm(fB); f = fA * (1 - k) + fB * k
    fov = 70 - 12 * k; roll = -.20 * (1 - k) + .06 * k
    q = T - T_HIT
    if q > 0:   # golpe: el casco gira y se balancea
        e = math.exp(-q / 1.1); roll += .9 * e * math.sin(q * 3.1); f = f + np.array([.35, .18, 0]) * e * math.sin(q * 2.3 + .4)
    sh = (JE.wob(T, 1) * (.0015 + .03 * math.exp(-max(0, q) / .35) * (q > 0)), JE.wob(T, 4) * (.0015 + .03 * math.exp(-max(0, q) / .35) * (q > 0)))
    w = sm(9.6, 12.4, T)
    if w > 0:   # caída: se une al camino del motor original
        t = t_jup(T); c0, f0, r0, u0, p0 = JE.cam0(t, T); q0 = t / 9.6
        rA, rB = np.linalg.norm(pos), np.linalg.norm(p0); rr = math.exp(math.log(rA) * (1 - w) + math.log(rB) * w)
        d = pos / rA * (1 - w) + p0 / rB * w; pos = d / np.linalg.norm(d) * rr
        f = f / np.linalg.norm(f) * (1 - w) + f0 * w; fov = fov * (1 - w) + float(np.interp(q0, [0, 1], [38, 70])) * w; roll = roll * (1 - w) + (.30 * (1 - q0) - .05) * w
        sh = (sh[0] + JE.wob(T, 1) * .01 * w * sm(11, 12.6, T), sh[1] + JE.wob(T, 4) * .01 * w * sm(11, 12.6, T))
    return pos, f / np.linalg.norm(f), fov, roll, sh
def altitud_km(T):
    if T < T_ENT - .3:
        p = cam_esp(T)[0]; return (math.sqrt(p[0] ** 2 + (p[1] / .935) ** 2 + p[2] ** 2) - RJ_) * 1000
    return float(JE.alt(t_jup(T)))

# ---------------- anillos: plano y=0. Halo 92-122,5 · principal 122,5-129 · telarañas 129-226 (miles de km)
def perfil(rr):
    main = np.clip((rr - 122.5) / .8, 0, 1) * np.clip((129.2 - rr) / .9, 0, 1) * (1 + .35 * np.sin(rr * 9.1) * np.sin(rr * 2.3) + .2 * np.sin(rr * 31))
    halo = np.clip((rr - 92) / 10, 0, 1) * np.clip((122.6 - rr) / 2, 0, 1) * .16
    am = np.clip((rr - 128) / 2, 0, 1) * np.clip((182 - rr) / 6, 0, 1) * .10 * (1 + .6 * np.clip((rr - 170) / 10, 0, 1)); th = np.clip((rr - 181) / 2, 0, 1) * np.clip((226 - rr) / 8, 0, 1) * .05
    return main + halo + am + th
def anillo(im, c, pos, T):
    h, w = im.shape[:2]; f, r_, u = [np.array(list(x)) for x in (c.f, c.r, c.u)]
    if not hasattr(anillo, 'g') or anillo.g[0].shape != (h, w):
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); anillo.g = ((xx + .5 - w / 2) / (h / 2), -(yy + .5 - h / 2) / (h / 2))
    X, Y = anillo.g; d = f[None, None] + r_[None, None] * (X * c.t)[..., None] + u[None, None] * (Y * c.t)[..., None]
    dy = d[..., 1]; s = -pos[1] / np.where(np.abs(dy) < 1e-6, 1e-6, dy); ok = s > 0
    hx = pos[0] + d[..., 0] * s; hz = pos[2] + d[..., 2] * s; rr = np.hypot(hx, hz)
    fl = 1 / .935; oo = np.array([pos[0], pos[1] * fl, pos[2]]); dd = d * np.array([1, fl, 1]); a = (dd * dd).sum(-1); b = (dd * oo).sum(-1); q = b * b - a * (oo @ oo - RJ_ ** 2)
    sp = np.where((q > 0) & (b < 0), (-b - np.sqrt(np.maximum(q, 0))) / a, 1e9); ok &= s < sp
    Q = np.stack([hx, np.zeros_like(hx), hz], -1); pr = Q @ SUN; perp = np.linalg.norm(Q - pr[..., None] * SUN, axis=-1); somb = (pr < 0) & (perp < RJ_)
    dn = d / np.linalg.norm(d, axis=-1, keepdims=True); fw = np.clip(dn @ SUN, 0, 1)
    I = perfil(rr) * ok * (.55 + 2.6 * fw ** 4) / np.maximum(np.abs(dn[..., 1]), .03) * .085 * np.where(somb, .04, 1.0)
    I = cv2.GaussianBlur(I.astype(np.float32), (0, 0), .6)
    return im + I[..., None] * np.array([1.0, .74, .52], np.float32)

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
GX, GY = .84, .84     # punto del golpe en pantalla (fracción): esquina de la visera, lejos de los textos
def rocas(im, c, T):
    """piedras del anillo alrededor; una viene directa al casco"""
    on = 1 - sm(4.5, 7.5, T)
    if on <= 0: return im
    h, w = im.shape[:2]; f, r_, u = [np.array(list(x)) for x in (c.f, c.r, c.u)]
    rg = np.random.default_rng(7); n = 14; base = rg.uniform(-1, 1, (n, 3)) * np.array([30, 10, 30]); sz = rg.uniform(.3, 1.2, n) ** 1.5
    vel = np.array([-1.1, .12, -1.8]); L = []
    for i in range(n):
        p = (base[i] + vel * T + 30) % 60 - 30; z = p @ f
        if z > 1.5: L.append((z, i, p))
    q = T_HIT - T
    if 0 < q < 2.4:
        xs, ys = (GX - .5) * w / (h / 2) * c.t, -(GY - .5) * h / (h / 2) * c.t; dc = f + r_ * xs + u * ys; dc /= np.linalg.norm(dc)
        L.append((1e9, -1, dc * 1.25 + (f * 30 + r_ * 1.5 + u * 2.0) * q))
    for z, i, p in sorted(L, key=lambda x: -x[0]):
        if i < 0: o = roca_ray(c, p, 1.0, rotm(T * 1.4, T * 1.1 + 1, T * .6), h, w, 3, 1.0, .5)
        else: o = roca_ray(c, p, sz[i], rotm(T * .4 + i, T * .3 + i * 2, i), h, w, 5, on * min(1, (z - 1.5) / 2), .5)
        if o is not None: im = im * (1 - o[1]) + o[0]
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
    if JRr is None: JRr = JE.R(RH)
    return JRr
def espacio(T):
    r = JR_(); t = t_jup(T); r.T = T + OFF; r.fr = int(T * FPS)
    pos, f, fov, roll, sh = cam_esp(T); c = JE.cam(pos, f, fov=fov, roll=roll, sh=sh)[0]
    hgt = np.linalg.norm(pos) / RJ_ - 1; near = sm(.55, .04, hgt)
    im = r.run('planeta', 3, c, r.M, r.M.shape[1], r.M.shape[0], r.A, r.B, float(JE.ROT + .012 * t), float(near), float(t))
    im = anillo(im, c, pos, T)
    on = 1 - sm(4.5, 8, T)
    if on > 0: im = particulas(im, c, T, 520, 9., np.array([-1.3, .1, -2.0]) * 1.4, (.55 * on, .42 * on, .30 * on), 1.6, 41, .05)
    im = rocas(im, c, T)
    return im, c, t
def interior(T):
    r = JR_(); t = t_jup(T); r.T = T + OFF; r.fr = int(T * FPS)
    k = sum(t >= x for x in JE.CUTS); im, c = r.seg(t, k)
    X = [0, .8, .7, .7]
    for i, cut in enumerate(JE.CUTS):
        if i and cut - X[i] / 2 <= t < cut + X[i] / 2:
            o = r.seg(t, i if k == i + 1 else i + 1)[0]; a = sm(cut - X[i] / 2, cut + X[i] / 2, t); b = im if k == i + 1 else o; p = o if k == i + 1 else im; im = p * (1 - a) + b * a
    return im, c, t
def escena(T):
    if T < T_ENT - .4: im, c, t = espacio(T)
    else:
        im, c, t = interior(T)
        if T < T_ENT + .4:
            a = sm(T_ENT - .4, T_ENT + .4, T); o = espacio(T)[0]; im = o * (1 - a) + im * a
    r = JR_(); r.T = T + OFF
    im = r.fx(im, c, t)
    return grade(im, T, t)

def grade(im, T, t):
    h, w = im.shape[:2]
    ex = np.interp(t, [0, 9, 10, 13, 20, 25, 30, 36, 38, 44, 45, 51, 52, 56.5, 62], [1.0, 1.0, .95, .92, 1.05, 1.25, 1.45, 1.75, 1.0, 1.0, .95, .95, .85, 1.0, 1.1]); im = np.maximum(im, 0) * ex
    s4 = cv2.resize(im, (w // 4, h // 4), interpolation=cv2.INTER_AREA); b = np.minimum(np.maximum(s4 - .75, 0), 4)
    bl = sum(cv2.GaussianBlur(b, (0, 0), h / 4 * q) * g for q, g in ((.006, .35), (.025, .22), (.08, .14))); im = im + cv2.resize(bl, (w, h), interpolation=cv2.INTER_CUBIC)
    q = T - T_HIT
    if -.05 < q < 1.2: im = im + (math.exp(-max(q, 0) / .10) * 6 + .4 * math.exp(-max(q, 0) / .5)) * np.array([1.0, .95, .9], np.float32) * (q > 0)
    a, b_, c_, d, e = 2.51, .03, 2.43, .59, .14; x = im * .78; x = np.clip(x * (a * x + b_) / (x * (c_ * x + d) + e), 0, 1) ** (1 / 2.2)
    if not hasattr(grade, 'vg'):
        yy, xx = np.mgrid[0:h, 0:w]; grade.vg = (1 - .30 * np.clip(np.hypot((xx - w / 2) / w * 1.1, (yy - h / 2) / h) * 1.45 - .35, 0, 1) ** 1.5)[..., None].astype(np.float32)
        X = (xx - w / 2) / (w / 2); Y = (yy - h * .5) / (h / 2); e = np.sqrt((np.abs(X) / 1.10) ** 3.4 + (np.abs(Y) / 1.045) ** 3.4 + 1e-6)
        grade.vis = (1 - np.clip((e - .90) / .12, 0, 1) ** 1.3).astype(np.float32); grade.edge = (np.exp(-((e - .905) / .012) ** 2) * np.clip(.4 - Y * .5 - X * .5, 0, 1)).astype(np.float32)
        A = JR_().A; grade.fogm = (np.clip((Y - .42) * 1.7, 0, 1) ** 1.4 * (.75 + .5 * cv2.GaussianBlur(cv2.resize(A[20], (w, h), interpolation=cv2.INTER_CUBIC), (0, 0), h / 30))).astype(np.float32)
    x = x * (1 - .5 * sm(61.2, 62.4, T))
    v = visera(T)
    x = x * grade.vg; x = x * (1 - v * (1 - grade.vis))[..., None] + v * (grade.edge * .12)[..., None] * np.array([.8, .9, 1.], np.float32)
    fog = JE.vaho(T) * (.30 + .25 * v); x = x * (1 - (grade.fogm * fog)[..., None]) + (grade.fogm * fog)[..., None] * np.array([.60, .62, .66], np.float32)
    return x
def visera(T): return 0. if __import__('os').environ.get('SIN_VISOR') else float(np.interp(T, [0, 11.5, 13.5, 50, 54, DUR], [1, 1, 0, 0, 1, 1]))

# ---------------- grieta del casco: aparece con el golpe y se queda todo el viaje
@lru_cache(None)
def grieta_lineas():
    rg = np.random.default_rng(23); L = []
    cx, cy = GX * W, GY * H
    for k in range(11):
        an = k / 11 * 2 * math.pi + rg.normal(0, .22); ln = rg.uniform(.35, 1) * H * .19; x, y = cx, cy; pts = [(x, y)]; st = 0
        while st < ln:
            an += rg.normal(0, .18); dl = rg.uniform(10, 26); x += math.cos(an) * dl; y += math.sin(an) * dl; st += dl; pts.append((x, y))
            if rg.random() < .08: 
                a2 = an + rg.choice([-1, 1]) * rg.uniform(.5, 1.1); xx, yy = x, y; p2 = [(xx, yy)]
                for _ in range(rg.integers(3, 8)): a2 += rg.normal(0, .25); xx += math.cos(a2) * 14; yy += math.sin(a2) * 14; p2.append((xx, yy))
                L.append((p2, st / ln, .6))
        L.append((pts, 0, 1.0))
    for ring in (34, 70, 118):   # anillos de la telaraña
        n = 18; base = rg.uniform(0, 1)
        for k in range(n):
            if rg.random() < .45: continue
            a0 = (k + base) / n * 2 * math.pi; a1 = a0 + 2 * math.pi / n * rg.uniform(.6, 1); R0 = ring * rg.uniform(.85, 1.15)
            pts = [(cx + math.cos(a) * R0 * (1 + .1 * math.sin(a * 7)), cy + math.sin(a) * R0 * (1 + .1 * math.sin(a * 5))) for a in np.linspace(a0, a1, 6)]
            L.append((pts, ring / 140, .7))
    return L
def grieta(x, T):
    q = T - T_HIT
    if q < 0: return x
    k = sm(0, .22, q); ly = np.zeros((H, W), np.float32); dk = np.zeros((H, W), np.float32)
    for pts, d0, g in grieta_lineas():
        if k < d0: continue
        m = max(2, int(len(pts) * min(1, (k - d0) / max(1e-3, 1 - d0) + .05))); pp = np.int32(np.array(pts[:m]) * 4)
        cv2.polylines(ly, [pp], False, g, 2, cv2.LINE_AA, 2); cv2.polylines(dk, [pp + np.int32([[6, 6]])], False, g, 3, cv2.LINE_AA, 2)
    cx, cy = int(GX * W), int(GY * H); cv2.circle(ly, (cx, cy), 16, .55, -1, cv2.LINE_AA); cv2.circle(ly, (cx, cy), 26, .35, 2, cv2.LINE_AA)
    gl = cv2.GaussianBlur(ly, (0, 0), 5)
    v = .70 + .30 * visera(T)
    x = x * (1 - .45 * v * np.clip(dk, 0, 1))[..., None]
    return x + (ly * .70 + gl * .35)[..., None] * v * np.array([.92, .96, 1.0], np.float32)

# ---------------- textos, marcador y panel
A, N, CH, CS = 'BarlowCondensed-ExtraBold', 'BarlowCondensed-Bold', 'ChakraPetch-Bold', 'ChakraPetch-SemiBold'
Fo = lru_cache(None)(lambda n, s: ImageFont.truetype(FD + n + '.ttf', s))
G = (255, 200, 92); B = (255, 255, 255); RJ = (255, 120, 70)
CAP = [(0, T_HIT, [('Estás en los', B, N, 96), ('ANILLOS DE JÚPITER…', G, A, 124)]),
       (T_HIT + .15, 4.5, [('VIAJE AL CENTRO', B, A, 130), ('DE JÚPITER', G, A, 176)]),
       (4.8, 8.4, [('Sí: Júpiter tiene anillos', B, N, 92), ('de polvo y rocas', G, A, 126), ('casi invisibles', B, N, 92)]),
       (8.7, 12.3, [('Es tan enorme que', B, N, 92), ('cabrían 1.300', G, A, 132), ('Tierras dentro', G, A, 132)]),
       (12.6, 15.9, [('Entras a 170.000 km/h', G, A, 116), ('y el aire te frena', B, N, 90), ('al rojo vivo', B, N, 90)]),
       (16.2, 19.7, [('Primeras nubes:', B, N, 92), ('hielo de AMONIACO', G, A, 122), ('a −130 °C', B, N, 92)]),
       (20.0, 23.6, [('Vientos de', B, N, 92), ('600 km/h', G, A, 176), ('que nunca paran', B, N, 90)]),
       (23.9, 27.5, [('Nubes de agua', B, N, 92), ('y RAYOS', G, A, 150), ('más potentes que aquí', B, N, 88)]),
       (27.8, 32.3, [('La sonda Galileo', B, N, 92), ('llegó hasta aquí en 1995', G, A, 112), ('y aguantó 58 minutos', B, N, 90)]),
       (32.6, 36.5, [('Y debajo…', B, N, 92), ('NO HAY SUELO', G, A, 150), ('el gas se vuelve líquido', B, N, 88)]),
       (36.8, 40.7, [('El océano más grande', B, N, 92), ('del sistema solar:', B, N, 92), ('HIDRÓGENO LÍQUIDO', G, A, 122)]),
       (41.0, 44.9, [('La presión es tan brutal', B, N, 90), ('que el hidrógeno', B, N, 90), ('SE VUELVE METAL', G, A, 128)]),
       (45.2, 49.3, [('Ese metal crea', B, N, 92), ('el campo magnético', G, A, 120), ('más fuerte de los planetas', B, N, 86)]),
       (49.7, 53.6, [('EL NÚCLEO', G, A, 156), ('roca y hielo disueltos', B, N, 90), ('como azúcar en el café', B, N, 90)]),
       (54.0, 57.8, [('Centro de Júpiter:', B, N, 92), ('24.000 °C', RJ, A, 180), ('4 veces el Sol por fuera', B, N, 86)]),
       (58.2, 61.5, [('Y aquí…', B, N, 92), ('NO PESAS NADA', G, A, 150), ('la gravedad es cero', B, N, 88)]),
       (61.8, DUR + .1, [('SÍGUENOS', G, A, 196)]),
       (62.6, DUR + .1, [('y guarda este vídeo', B, N, 100), ('si te gustó', G, A, 136)])]
NC = len(CAP) - 2      # los dos últimos son el cierre
YD = {NC: 1120, NC + 1: 1370}; YC, XI, XD = 330, 72, 790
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
# perfil interior (profundidad en km bajo el nivel de 1 bar): medido por Galileo hasta 146 km, el resto modelos
_Z = [-60000, -50, -10, 0, 60, 146, 1000, 14000, 30000, 55000, 69911]
_TC = [-160, -160, -130, -108, 0, 152, 1700, 6000, 10000, 18000, 24000]
_PB = [1e-9, .1, .5, 1, 6, 22, 2e3, 2e6, 8e6, 3e7, 4e7]
_GZ = [-60000, -1000, 0, 146, 14000, 30000, 55000, 69911]; _GV = [.81, 2.45, 2.53, 2.53, 2.6, 2.3, 1.2, 0]
def ip(z, X, Y): return float(np.interp(z, X, Y))
def hud(im, T):
    on = sm(T_HIT + .6, T_HIT + 1.4, T) * (1 - sm(61.2, 61.8, T))
    al = alarma(im, T)
    if on <= 0: return
    o = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o); X, Y = 72, 1330
    o.alpha_composite(sombra_hud(760, 420), (0, Y - 180))
    a = altitud_km(T); z = -a
    if a > 0: lab, s, C = 'ALTITUD', (es(a) if a >= 10 else es(a, 1)) + ' km', (150, 220, 255)
    else: lab, s, C = 'PROFUNDIDAD', (es(-a) if -a >= 10 else es(-a, 1)) + ' km', (255, 170, 90) if z < 14000 else (190, 200, 255) if z < 55000 else (255, 220, 150)
    tc = ip(z, _Z, _TC); pb = math.exp(ip(z, _Z, [math.log(v) for v in _PB])); g = ip(z, _GZ, _GV)
    ps = 'vacío' if pb < 1e-3 else es(pb, 1) + ' bar' if pb < 100 else es(pb) + ' bar' if pb < 1e6 else es(pb / 1e6, 1) + ' millones bar'
    info = [('TEMPERATURA', f'{es(tc)} °C'), ('PRESIÓN', ps), ('GRAVEDAD', es(g, 2) + ' g')]
    d.rectangle((X, Y - 120, X + 7, Y - 94), fill=C + (255,)); d.text((X + 20, Y - 91), lab, font=Fo(CS, 34), fill=C + (255,), anchor='ls')
    tag, tc_ = ('DATO MEDIDO', (120, 255, 160)) if z <= 146 else ('MODELO', (255, 200, 92))
    if z < -300: tag = ''
    fn = Fo(CS, 24); lw = fn.getlength(tag); xt = X + 20 + Fo(CS, 34).getlength(lab) + 18
    if tag: d.rounded_rectangle((xt, Y - 122, xt + lw + 24, Y - 88), 8, outline=tc_ + (230,), width=2); d.text((xt + 12, Y - 96), tag, font=fn, fill=tc_ + (255,), anchor='ls')
    numero(d, s, X, Y + 8, Fo(CH, 108), (255, 255, 255))
    for j, (lb, v) in enumerate(info):
        yy = Y + 66 + j * 50; d.text((X, yy), lb, font=Fo(CS, 30), fill=(200, 210, 220, 230), anchor='ls', stroke_width=2, stroke_fill=(0, 0, 0, 140))
        d.text((X + 250, yy), v, font=Fo(CH, 38), fill=(C if j == 0 else (255, 255, 255)) + (255,), anchor='ls', stroke_width=2, stroke_fill=(0, 0, 0, 140))
    d.text((X, Y + 66 + len(info) * 50 + 4), 'Recreación 3D con Kometa Sym · sonido recreado', font=Fo(CS, 22), fill=(205, 200, 200, 175), anchor='ls')
    im.alpha_composite(fade(o, on))
    panel(im, T, z)
def alarma(im, T):
    q = T - T_HIT
    if not 0 < q < 3.4: return
    k = (1 if int(q * 4) % 2 == 0 else .35) * (1 - sm(2.9, 3.4, q))
    o = Image.new('RGBA', (560, 96), (0, 0, 0, 0)); d = ImageDraw.Draw(o); R_ = (255, 70, 55)
    d.rounded_rectangle((2, 2, 556, 92), 16, fill=(30, 6, 6, 190), outline=R_ + (255,), width=3)
    d.polygon([(30, 74), (58, 22), (86, 74)], outline=R_ + (255,), width=4); d.text((58, 66), '!', font=Fo(CH, 40), fill=R_ + (255,), anchor='ms')
    d.text((106, 62), 'IMPACTO EN EL CASCO', font=Fo(CH, 40), fill=(255, 235, 230, 255), anchor='ls')
    im.alpha_composite(fade(o, k), (72, 150))

HITOS = [(-53000, '53.000 km', 'ANILLO PRINCIPAL', (255, 200, 140)), (-10, '+10 km', 'nubes de amoniaco', (230, 230, 255)), (0, '0 km', '"superficie": 1 bar', (255, 255, 255)),
         (70, '70 km', 'nubes de agua y rayos', (150, 210, 255)), (146, '146 km', 'aquí murió la Galileo', (120, 255, 160)), (1000, '1.000 km', 'no hay suelo', (255, 170, 90)),
         (14000, '14.000 km', 'HIDRÓGENO METÁLICO', (190, 200, 255)), (55000, '55.000 km', 'núcleo difuso', (255, 200, 120)), (69911, '69.911 km', 'CENTRO', (255, 255, 255))]
def sval(z): return math.copysign(abs(z) ** (1 / 3), z)
@lru_cache(None)
def corte_base(R=104):
    n = 2 * R + 40; yy, xx = np.mgrid[0:n, 0:n].astype(np.float32); X = (xx - n / 2) / R; Y = (yy - n / 2) / R; r = np.sqrt(X * X + Y * Y)
    ang = np.degrees(np.arctan2(-Y, X)); cut = (ang > -95) & (ang < -5)
    stops = [(0, (1.0, .92, .70)), (.12, (.95, .66, .32)), (.22, (.62, .48, .44)), (.26, (.55, .62, .85)), (.78, (.40, .50, .78)), (.80, (.18, .28, .52)), (.965, (.26, .36, .58)), (.975, (.80, .66, .50)), (1.0, (.80, .66, .50))]
    col = np.zeros((n, n, 3), np.float32)
    for k in range(3): col[..., k] = np.interp(r, [a for a, b in stops], [b[k] for a, b in stops])
    sh = .75 + .25 * np.clip(-X * .5 - Y * .5 + .3, 0, 1); col *= sh[..., None]
    for rb in (.24, .79, .97): col *= (1 - .30 * np.exp(-((r - rb) / .006) ** 2))[..., None]
    a = np.clip((1.0 - r) * R + .5, 0, 1); return col, cut, a, r, X, Y
_TXP = None
def corte(T):
    global _TXP
    R = 104; col, cut, a, r, X, Y = corte_base(R); n = col.shape[0]
    if _TXP is None: _TXP = cv2.resize(cv2.imread(VEN + '/j/build/jupiter.jpg')[:, :, ::-1].astype(np.float32) / 255, (1024, 512), interpolation=cv2.INTER_AREA)
    zz = np.sqrt(np.clip(1 - X * X - Y * Y, 0, 1)); lon = np.arctan2(X, zz) + T * .25 + 2.0; lat = np.arcsin(np.clip(-Y, -1, 1))
    tx = cv2.remap(_TXP, ((lon / (2 * math.pi)) % 1 * 1024).astype(np.float32), ((.5 - lat / math.pi) * 512).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    lit = np.clip(-X * .55 - Y * .35 + zz * .75, 0, 1) ** .8 * .95 + .08
    img = np.where(cut[..., None], col, tx * lit[..., None] * 1.15)
    rim = np.exp(-((r - 1.02) / .035) ** 2) * (r > 1); glow = np.array([.9, .75, .55]) * rim[..., None] * .6
    rgb = np.clip(img * a[..., None] + glow, 0, 1); al = np.clip(a + rim * .9, 0, 1)
    return np.dstack([rgb * 255, al * 255]).astype(np.uint8), n, R
def panel(im, T, z):
    on = sm(T_HIT + .9, T_HIT + 1.7, T) * (1 - sm(61.2, 61.8, T))
    if on <= 0: return
    cx, cy = 935, 560; ci, n, R = corte(T); o = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    # anillo alrededor del corte (a escala: 1,72-1,81 radios), visto casi de canto
    for rr_, aa in ((1.81, 150), (1.76, 220), (1.72, 150)): d.ellipse((cx - R * rr_, cy - R * rr_ * .16, cx + R * rr_, cy + R * rr_ * .16), outline=(230, 190, 140, aa), width=2)
    o.alpha_composite(Image.fromarray(ci, 'RGBA'), (cx - n // 2, cy - n // 2))
    d = ImageDraw.Draw(o)
    for rr_, aa in ((1.81, 150), (1.76, 220), (1.72, 150)): d.arc((cx - R * rr_, cy - R * rr_ * .16, cx + R * rr_, cy + R * rr_ * .16), 0, 180, fill=(230, 190, 140, aa), width=2)
    th = math.radians(-95); rr = (1 + max(0, -z) / 71492) if z < 0 else 1 - z / 69911
    ux, uy = math.cos(th), -math.sin(th)
    if z > 0: d.line([(cx + ux * R, cy + uy * R), (cx + ux * R * rr, cy + uy * R * rr)], fill=(255, 230, 160, 230), width=3)
    px, py = cx + ux * R * rr, cy + uy * R * rr
    for rad, al_ in ((16, 50), (10, 110), (6, 255)): d.ellipse((px - rad, py - rad, px + rad, py + rad), fill=(255, 255, 255, al_) if rad == 6 else (255, 200, 92, al_))
    X0, Yc, sp, win = 1010, 940, 34, 6.5; sc = sval(z)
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

def cuadro(T):
    x = escena(T)
    x = cv2.resize(x, (W, H), interpolation=cv2.INTER_LANCZOS4); x = x + (x - cv2.GaussianBlur(x, (0, 0), 1.6)) * .35
    x = grieta(x, T)
    x = x + np.random.default_rng(int(T * FPS)).normal(size=(H, W, 1)).astype(np.float32) * .010
    im = Image.fromarray((np.clip(x, 0, 1) * 255 + .5).astype(np.uint8)).convert('RGBA')
    hud(im, T); rotulos(im, T)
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
    # la roca se acerca (silbido que crece) y GOLPE
    L = int(2.0 * sr); k = np.arange(L) / sr; e = (k / 2.0) ** 3.5; x = bp(r.normal(size=L), 150, 1800) * e * 2.2 + np.sin(2 * np.pi * np.cumsum(60 + 120 * e) / sr) * e * .5; put(x, T_HIT - 2.0, 300)
    L = int(3.2 * sr); k = np.arange(L) / sr; e = np.exp(-k / .35)
    x = np.sin(2 * np.pi * (34 + 60 * np.exp(-k / .05)) * k) * e * 2.4 + lp(r.normal(size=L), 400) * e * 6 + bp(r.normal(size=L), 1500, 9000) * np.exp(-k / .06) * 2.5; put(x, T_HIT)
    cr = np.zeros(int(.6 * sr))   # el cristal se agrieta
    for j in range(70):
        a = int(r.uniform(0, .45) ** 1.6 * sr); Lc = int(r.integers(200, 900)); cr[a:a + Lc] += bp(r.normal(size=Lc), 2500, 12000) * np.exp(-np.arange(Lc) / (Lc / 5)) * r.uniform(.3, 1.4)
    put(cr, T_HIT + .02, 120)
    L = int(3.0 * sr); k = np.arange(L) / sr; put(np.sin(2 * np.pi * 3600 * k) * np.exp(-k / 1.0) * .06, T_HIT + .05, 0)   # pitido en los oídos
    for j in range(7):   # alarma: dos tonos
        a = T_HIT + .05 + j * .5; L = int(.22 * sr); k = np.arange(L) / sr; fq = 1320 if j % 2 == 0 else 990
        put(np.sign(np.sin(2 * np.pi * fq * k)) * .10 * np.minimum(1, (L - np.arange(L)) / 400) * np.minimum(1, np.arange(L) / 200), a, 0)
    for j in range(26):   # polvo del anillo contra el casco
        a = r.uniform(.2, 7.5); Lc = int(r.integers(150, 700)); put(bp(r.normal(size=Lc), 2000, 9000) * np.exp(-np.arange(Lc) / (Lc / 6)) * r.uniform(.08, .35), a, int(r.integers(-400, 400)))
    # caída y entrada: viento creciente y rugido del plasma
    ro = lp(r.normal(size=n), 260) * 6 + bp(r.normal(size=n), 300, 3000) * .5
    out += st(ro * env([(9.8, 0), (12, .35), (13.2, .95), (15.2, .55), (17, .28), (33, .30), (33.6, 0)]), 600)
    gu = lp(r.normal(size=n), 120) * 7 * (1 + .6 * np.sin(t * .7) * np.sin(t * .23)); out += st(gu * env([(14, 0), (16, .5), (32, .55), (34, 0)]), 2000)
    hail = np.zeros(n); k_ = int(14.5 * sr)
    while k_ < int(20.8 * sr):
        k_ += int(r.exponential(sr * .025)); Lc = int(r.integers(150, 500)); hail[k_:k_ + Lc] += bp(r.normal(size=Lc), 1800, 7000) * np.exp(-np.arange(Lc) / (Lc / 5)) * r.uniform(.1, .5)
    out += st(hail, 300)
    out += st(bp(r.normal(size=n), 3000, 11000) * env([(21.5, 0), (23, .18), (28.5, .16), (30, 0)]), 1500)
    for a, p in FLASH:
        i = int(a * sr); L = int(3.5 * sr); k = np.arange(L); e = np.exp(-k / (.7 * sr)) * (1 - np.exp(-k / (.02 * sr)))
        x = lp(r.normal(size=L), 180) * e * 9 + bp(r.normal(size=L), 600, 4000) * np.exp(-k / (.12 * sr)) * .8; out[i:i + L] += st(x, 300)[:len(out[i:i + L])]
    for j in range(12):   # telemetría de la Galileo
        a = 29.0 + j * .32; L = int(.06 * sr); put(np.sin(2 * np.pi * 1760 * np.arange(L) / sr) * np.minimum(1, (L - np.arange(L)) / 300) * .35, a, 0)
    L = int(2.2 * sr); k = np.arange(L) / sr; put(np.sin(2 * np.pi * np.cumsum(np.interp(k, [0, 2.2], [170, 110])) / sr) * np.exp(-k / .7) * .15, 31.6, 500)
    # océano de hidrógeno: grave, líquido, burbujas
    fl = lp(r.normal(size=n), 70) * 9 * (1 + .5 * np.sin(t * 1.3)); out += st(fl * env([(32.6, 0), (34.5, .7), (40.5, .7), (42, 0)]), 2400)
    bub = np.zeros(n)
    for j in range(120):
        a = int(r.uniform(33, 41) * sr); Lc = int(r.integers(1500, 5000)); f0 = r.uniform(120, 420); k = np.arange(Lc) / sr
        bub[a:a + Lc] += np.sin(2 * np.pi * f0 * (1 + 2.5 * k) * k) * np.exp(-k / .03) * r.uniform(.05, .2)
    out += st(bub, 700)
    # hidrógeno metálico: zumbido eléctrico y chasquidos
    hum = (np.sign(np.sin(2 * np.pi * 50 * t)) * .3 + np.sin(2 * np.pi * 100 * t) * .5 + np.sin(2 * np.pi * 150 * t) * .25) * (1 + .3 * np.sin(t * 5)); hum = lp(hum, 900)
    out += st(hum * env([(40.6, 0), (42.5, .18), (49, .18), (50.5, 0)]), 200)
    zz = np.zeros(n); k_ = int(41 * sr)
    while k_ < int(50 * sr):
        k_ += int(r.exponential(sr * .12)); Lc = int(r.integers(200, 1200)); zz[k_:k_ + Lc] += bp(r.normal(size=Lc), 1500, 9000) * np.exp(-np.arange(Lc) / (Lc / 6)) * r.uniform(.15, .8)
    out += st(zz, 250)
    # núcleo: dron profundo que crece y crujidos de presión
    dr = (np.sin(2 * np.pi * 36 * t) + .6 * np.sin(2 * np.pi * 54 * t) + .3 * np.sin(2 * np.pi * 72.3 * t)) * .35 + lp(r.normal(size=n), 60) * 4
    out += st(dr * env([(48.8, 0), (51, .5), (57.5, .8), (60, .5), (62, .2), (DUR, 0)]), 1800)
    cr = np.zeros(n); k_ = int(50 * sr)
    while k_ < int(60 * sr):
        k_ += int(r.exponential(sr * 1.1)); Lc = int(r.integers(3000, 12000)); k = np.arange(Lc) / sr; cr[k_:k_ + Lc] += np.sin(2 * np.pi * r.uniform(90, 200) * k * (1 - .3 * k)) * np.exp(-k / .15) * r.uniform(.05, .15)
    out += st(cr, 400)
    pad = (np.sin(2 * np.pi * 55 * t) + .5 * np.sin(2 * np.pi * 82.5 * t) + .3 * np.sin(2 * np.pi * 110 * t)) * env([(61, 0), (62.5, .10), (65, .10), (DUR, 0)]); out += pad[:, None]
    # casco: respiración (protagonista), latidos después del golpe y cerca del centro
    sys.path.insert(0, HERE + '/../comun'); from casco import Casco, campana; sys.path.pop(0)
    C = Casco(DUR, sr); C.respira(RESP, lambda a: float(np.interp(a, [0, 2, 3, 8, 13, 33, 50, 62], [1.15, 1.1, 1.25, 1.1, .85, .8, .95, 1.0])))
    C.zumbido(lambda tt: np.interp(tt, [0, 12, 14, 50, 54, DUR], [1, 1, .5, .5, .9, .9]))
    C.latido(T_HIT + .3, 8.0, .34, .20, .80); C.latido(53.5, 61.0, .18, .30, .78)
    du = np.abs(C.mix).mean(1); du = np.convolve(du, np.ones(4800) / 4800, 'same'); du = np.clip(du / (np.percentile(du, 99) + 1e-9), 0, 1)
    out = out / (np.abs(out).max() + 1e-9) * .62 * (1 - .40 * du)[:, None] + C.mix
    out += campana(DUR, sr, 61.8)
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
