"""¿Y si caes en Plutón? — reel 9:16, 71 s, sin voz.
python3 pluton.py prueba T [T …]            -> build/p_T.jpg
python3 pluton.py render ini fin paso resto -> build/f/NNNN.jpg
python3 pluton.py audio                     -> build/audio.wav
Motores: m/ (suelo y planeta, copia del de Mercurio con radio de Plutón) y ../espacio-giro (Sistema Solar)."""
import numpy as np, cv2, sys, os, math, subprocess, ctypes as ct
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from functools import lru_cache
from scipy.interpolate import PchipInterpolator as Pch
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); os.makedirs('build', exist_ok=True)
W, H, FPS, DUR = 1080, 1920, 24, 71.0
RH = int(os.environ.get('RH', 1280))
FD = HERE + '/../../assets/fonts/'
def sm(a, b, x): x = min(1, max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x)
eo = lambda k: 1 - (1 - min(1, max(0, k))) ** 3
sys.path.insert(0, HERE + '/m'); import escena as ME; sys.path.pop(0)
ME.AMP = (1., .10 / 31.7, .35 / 1005)
RP, RC, DC = 1188., 606., 19596.      # radios de Plutón y Caronte, distancia entre ellos (km)
rad = math.radians

# ---------------- guion
T_SUELO, TOQUE, SALTO, T_OTRO, T_SIS = 17.4, 20.6, 34.0, 46.0, 54.0
V0, GP = 2.5, .62                     # salto: 2,5 m/s con la gravedad de Plutón (0,62 m/s²): 5 m y 8 s en el aire
DUR_SALTO = 2 * V0 / GP
def salto(T):
    q = T - SALTO
    if q < -.45 or q > DUR_SALTO + .6: return 0.
    if q < 0: return -.16 * math.sin(math.pi * (q + .45) / .45 * .5) ** 2 if q < -.2 else -.16 * (1 - sm(-.2, 0, q))
    if q <= DUR_SALTO: return V0 * q - GP * q * q / 2
    return -.12 * math.sin(math.pi * min(1, (q - DUR_SALTO) / .6))
RESP = [(.1, 1.05, 1.4), (3.0, 1.1, 1.6), (6.2, 1.2, 1.7), (9.6, 1.1, 1.5), (13.0, 1.0, 1.4), (16.6, .8, 1.0), (19.0, .6, .8), (21.6, 1.2, 1.6), (25.2, 1.2, 1.7),
        (29.2, 1.1, 1.6), (32.6, .8, 1.0), (35.2, 1.3, 1.9), (39.0, 1.2, 1.7), (43.0, 1.2, 1.7), (47.0, 1.1, 1.5), (50.8, 1.2, 1.7), (55.0, 1.3, 1.8), (59.4, 1.3, 1.9), (63.8, 1.2, 1.8), (67.6, 1.2, 1.7)]
ME.RESP = RESP

# ---------------- mapas (New Horizons, NASA/JHUAPL/SwRI): gris global -> color de Plutón
@lru_cache(None)
def mapas():
    f = 'build/mapas.npz'
    if os.path.exists(f): z = np.load(f); return z['P'], z['C']
    def carga(nm, w):
        g = cv2.imread('build/src/' + nm, 0).astype(np.float32) / 255; g = cv2.resize(g, (w, w // 2), interpolation=cv2.INTER_AREA)
        bad = (cv2.erode((g > .025).astype(np.uint8), np.ones((5, 5))) == 0)
        s = cv2.resize(g, (512, 256), interpolation=cv2.INTER_AREA); bs = cv2.resize(bad.astype(np.uint8), (512, 256), interpolation=cv2.INTER_NEAREST)
        s = cv2.inpaint((s * 255).astype(np.uint8), bs, 12, cv2.INPAINT_TELEA).astype(np.float32) / 255
        fill = cv2.resize(cv2.GaussianBlur(s, (0, 0), 3), (w, w // 2), interpolation=cv2.INTER_CUBIC)
        nz = cv2.resize(np.random.default_rng(3).normal(size=(w // 8, w // 16)).astype(np.float32), (w, w // 2), interpolation=cv2.INTER_CUBIC)
        g = np.where(bad, fill * (1 + .10 * nz), g); return g
    g = carga('PIA19858.jpg', 4096); L = cv2.GaussianBlur(g, (0, 0), 2)
    st = [(0, (.16, .08, .05)), (.15, (.30, .16, .09)), (.32, (.60, .40, .26)), (.52, (.84, .68, .52)), (.72, (.97, .88, .77)), (1.0, (1.0, .97, .93))]
    col = np.stack([np.interp(L, [a for a, b in st], [b[k] for a, b in st]) for k in range(3)], -1) * (g / (L + 1e-3))[..., None] ** .8
    P = np.ascontiguousarray((np.clip(col, 0, 1.2) ** 2.0 * .80)[:, ::-1].astype(np.float32))    # espejo: el motor cuenta las longitudes al revés
    c = carga('PIA19866.jpg', 2048); h, w = c.shape; lat = (.5 - (np.arange(h) + .5) / h) * 180
    rojo = np.clip((lat[:, None] - 50) / 15, 0, 1) * np.clip((.55 - c) * 3, 0, 1)
    cc = c[..., None] * np.array([.98, .96, .95]) * (1 - rojo[..., None]) + rojo[..., None] * c[..., None] * np.array([1.25, .70, .48])
    C = np.ascontiguousarray((np.clip(cc, 0, 1) ** 2.0 * .75)[:, ::-1].astype(np.float32))
    np.savez(f, P=P, C=C); return P, C

# ---------------- render del planeta desde fuera
MR = None
def R_():
    global MR
    if MR is None: MR = ME.R(RH, 4, 3 if RH <= 1280 else 2)
    return MR
def run4(r, fn, *a):
    out = np.zeros((r.h, r.w, 4), np.float32); f = getattr(ME.L, fn); f.restype = None
    c = [ct.byref(x) if isinstance(x, ct.Structure) else ME.fp(x) if isinstance(x, np.ndarray) else ct.c_float(x) if isinstance(x, float) else ct.c_int(x) for x in a]
    list(r.pool.map(lambda y: f(r.w, r.h, y, min(r.h, y + 16), *c, ME.fp(out)), range(0, r.h, 16))); return out
U_HEART, V_HEART = 1 - 178 / 360, .5 - 22 / 180      # Sputnik Planitia en el mapa (ya en espejo)
SUN_ESP = np.array([.42, .34, -.84]); SUN_ESP /= np.linalg.norm(SUN_ESP)
_n0 = np.array([0, math.sin(rad(22)), -math.cos(rad(22))]); _up = np.array([0, math.cos(rad(22)), math.sin(rad(22))]); _lat = np.array([1., 0, 0]) * .55 + _up * .83; _lat /= np.linalg.norm(_lat)
CPOS = -_n0 * math.sqrt(DC ** 2 - 7600 ** 2) + _lat * 7600          # Caronte detrás, arriba a la izquierda
def cam_esp(T):
    """km, Plutón en el origen. Se acerca de frente al corazón y cae sobre él"""
    la = rad(22); lo = 0.
    d = np.exp(np.interp(T, [0, 9, 12.4, 15.5, T_SUELO + .6], np.log([4.6, 3.3, 2.3, 1.18, 1.034]))) * RP
    k = sm(10.5, 14.5, T)
    up = np.array([0, math.cos(la), math.sin(la)]); n0 = np.array([0, math.sin(la), -math.cos(la)])
    pos = n0 * d + up * RP * .15 * (1 - k)
    f0 = -pos / np.linalg.norm(pos); a = rad(float(np.interp(T, [10.5, 14.5, 16.4, T_SUELO + .6], [70, 34, 30, 40])))
    f1 = -n0 * math.sin(a) + up * math.cos(a); f = f0 * (1 - k) + f1 * k; f /= np.linalg.norm(f)
    fov = float(np.interp(T, [0, 9, 12, 15, 18], [52, 44, 46, 58, 72])); roll = .10 * (1 - k) - .08 * k
    return pos, f, fov, roll, (ME.wob(T, 1) * .0012, ME.wob(T, 4) * .0012)
def rot_esp(T): return 2 * math.pi * (U_HEART - .5) - .004 * T
def esfera(c, P0, R, h, w):
    """máscara de una esfera (centro relativo a la cámara) en la imagen"""
    f, r_, u = [np.array(list(x)) for x in (c.f, c.r, c.u)]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); d = f + r_ * ((xx + .5 - w / 2) / (h / 2) * c.t)[..., None] + u * (-(yy + .5 - h / 2) / (h / 2) * c.t)[..., None]
    d /= np.linalg.norm(d, axis=-1, keepdims=True); b = d @ P0; q = b * b - (P0 @ P0 - R * R)
    return np.clip(q / (R * R * .02), 0, 1) * (b > 0)
def espacio(T):
    r = R_(); P, C = mapas(); pos, f, fov, roll, sh = cam_esp(T)
    c = ME.cam(tuple(pos), f, fov=fov, roll=roll, sh=sh)
    im = r.run('planeta', c, P, P.shape[1], P.shape[0], ME.T_, r.A, SUN_ESP.astype(np.float32), float(rot_esp(T)), float(rad(.02)))
    cpos = CPOS; cl = ME.cam(tuple((pos - cpos) * RP / RC), f, fov=fov, roll=roll, sh=sh)
    ci = r.run('planeta', cl, C, C.shape[1], C.shape[0], ME.T_, r.A, SUN_ESP.astype(np.float32), float(2.0), float(rad(.02)))
    mc = esfera(c, cpos - pos, RC, r.h, r.w); mp = esfera(c, -pos, RP * 1.0, r.h, r.w)
    a = (mc * (1 - mp))[..., None]; im = im * (1 - a) + ci * a
    return im, c

# ---------------- en el suelo
X0, Z0 = 109.0, 47.0            # Sputnik Planitia: llanura de celdas, montañas de hielo de agua a 15-25 km al este (+x)
X1, Z1 = 110.0, 20.0            # al otro lado (para ver a Caronte): borde de las montañas
SUN_AZ, SUN_EL = 196., 22.      # Sol bajo, detrás al aterrizar: tu sombra larga delante
def camsuelo(T):
    if T < TOQUE:
        q = (T - T_SUELO) / (TOQUE - T_SUELO); hgt = math.exp(np.interp(q, [0, .5, 1], [math.log(34), math.log(1.6), math.log(.0017)]))
        x, z = X0 - 6 * (1 - q) ** 2, Z0 - 2 * (1 - q) ** 2
        yaw = float(np.interp(q, [0, 1], [70, 88])); pit = float(np.interp(q, [0, .4, .8, 1], [-62, -45, -22, -14]))
        fov = 70; roll = .06 * math.sin(T * .9) * (1 - q); sh = (ME.wob(T, 1) * .003 * (1 - q), ME.wob(T, 4) * .003 * (1 - q))
        sunv = (SUN_AZ, SUN_EL); g = ME.suelo(x, z, .0015); return (x, g + hgt, z), ME.pol(rad(yaw), rad(pit)), fov, roll, sh, sunv, 0.
    if T < T_OTRO:
        q = T - TOQUE; imp = math.exp(-q / .18) * math.sin(min(q, 1) * 40) * .0005
        x, z = X0, Z0; hgt = .0017 + imp - .0004 * math.exp(-q / .35) * (q < 1.5) + salto(T) / 1000
        yaw = float(np.interp(T, [TOQUE, 23, 25.5, 28.5, 31, 33.4, SALTO, 36, 39, 41.4, 42.6, 44, T_OTRO], [88, 78, 62, 82, 96, 92, 90, 94, 100, 104, 112, 130, 140]))
        pit = float(np.interp(T, [TOQUE, 21.2, 22.5, 25, 28.5, 31, 33.4, SALTO - .2, SALTO + 1.0, 37.0, 39.5, 41.4, 42.4, 43.4, T_OTRO], [-14, -22, -10, -8, -16, 2, 0, -26, -34, -16, -6, -20, -10, 28, 34]))
        fov = 72; roll = .02 * math.sin(T * .5); r = 1 + 9 * math.exp(-q / .25) + 5 * math.exp(-max(0, T - SALTO - DUR_SALTO) / .2) * (T > SALTO + DUR_SALTO)
        sh = (ME.wob(T, 1) * .0018 * r, ME.wob(T, 4) * .0018 * r); g = ME.suelo(x, z, .0015)
        return (x, g + hgt, z), ME.pol(rad(yaw), rad(pit)), fov, roll, sh, (SUN_AZ, SUN_EL), max(0., salto(T))
    # al otro lado: Caronte quieto sobre las montañas; luego el Sol
    x, z = X1, Z1; g = ME.suelo(x, z, .0015)
    yaw = float(np.interp(T, [T_OTRO, 49.6, 50.6, 52.4, T_SIS], [CH_AZ - 3, CH_AZ + 1, CH_AZ + 20, SOL2_AZ, SOL2_AZ]))
    pit = float(np.interp(T, [T_OTRO, 49.6, 50.6, 52.4, T_SIS], [CH_EL - 5.5, CH_EL - 4.5, CH_EL + 4, SOL2_EL - 1, SOL2_EL]))
    fov = float(np.interp(T, [T_OTRO, 49.4, 50.8, 52.4, T_SIS], [30, 25, 60, 50, 30]))
    return (x, g + .0017, z), ME.pol(rad(yaw), rad(pit)), fov, .01 * math.sin(T * .5), (ME.wob(T, 1) * .0008, ME.wob(T, 4) * .0008), (SOL2_AZ, SOL2_EL), 0.
CH_AZ, CH_EL = 84., 13.0         # Caronte en el cielo del otro lado
SOL2_AZ, SOL2_EL = 205., 24.
def dirv(az, el): return ME.pol(rad(az), rad(el))
def suelo(T):
    r = R_(); pos, look, fov, roll, sh, (saz, sel), alto = camsuelo(T); x, y, z = pos
    c = ME.cam((0, 0, 0), look, fov=fov, roll=roll, sh=sh)
    S = ME.lugar(x, z, y, .08); S.sun[:] = dirv(saz, sel); S.sunI = .62; S.amb = .016; S.lamp = 0.; S.hielo = 0.; S.hiB = 0.
    S.sombra = .75 * (1 - sm(SALTO - .6, SALTO - .1, T)); S.expo = alto; S.sx = 0.; S.sz = 0.; S.polo = 0.; S.edgeOn = 0.
    o = run4(r, 'suelo', c, ME.T_, r.A, S, float(rad(.02)), r.spp)
    return o[..., :3], o[..., 3], c, dirv(saz, sel)
def caronte(im, sk, c, T, sun):
    """Caronte en el cielo: 3,8° de diámetro (7 veces la Luna llena), siempre en el mismo sitio"""
    h, w = im.shape[:2]; P, C = mapas(); f, r_, u = [np.array(list(x)) for x in (c.f, c.r, c.u)]
    cd = dirv(CH_AZ, CH_EL); rr = math.sin(rad(1.9))
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); d = f + r_ * ((xx + .5 - w / 2) / (h / 2) * c.t)[..., None] + u * (-(yy + .5 - h / 2) / (h / 2) * c.t)[..., None]
    d /= np.linalg.norm(d, axis=-1, keepdims=True); b = d @ cd; q = b * b - (1 - rr * rr); hit = (q > 0) & (b > 0)
    if not hit.any(): return im
    t = b - np.sqrt(np.maximum(q, 0)); n = (d * t[..., None] - cd) / rr
    ex = np.cross([0, 1, 0], cd); ex /= np.linalg.norm(ex); ey = np.cross(cd, ex)
    lo = np.arctan2(n @ ex, -(n @ cd)) + 3.0; la = np.arcsin(np.clip(n @ ey, -1, 1))
    al = cv2.remap(C, ((lo / (2 * math.pi)) % 1 * C.shape[1]).astype(np.float32), ((.5 - la / math.pi) * C.shape[0]).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    lam = np.clip(n @ sun, 0, 1); col = al * (lam[..., None] * 1.25 + .004)
    a = np.clip(q / (rr * rr * .004), 0, 1) * hit * sk; return im * (1 - a[..., None]) + col * a[..., None]
def estrella_sol(im, sk, c, sun, T, k=1.0):
    h, w = im.shape[:2]; f, r_, u = [np.array(list(x)) for x in (c.f, c.r, c.u)]; z = sun @ f
    if z <= .05: return im
    X = w / 2 + (sun @ r_) / z / c.t * h / 2; Y = h / 2 - (sun @ u) / z / c.t * h / 2
    if not (-200 < X < w + 200 and -200 < Y < h + 200): return im
    v = float(sk[int(min(h - 1, max(0, Y))), int(min(w - 1, max(0, X)))]) if 0 <= X < w and 0 <= Y < h else 1.
    if v < .05: return im
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); dx, dy = (xx - X) / h, (yy - Y) / h; dd = np.sqrt(dx * dx + dy * dy) + 1e-5
    g = 3.0 * np.exp(-dd / .0016) + .55 * np.exp(-dd / .007) + .10 * np.exp(-dd / .035) + .03 * np.exp(-dd / .12)
    for a in (0, math.pi / 2, math.pi / 4 + .1, -math.pi / 4 + .1):
        g += np.exp(-np.abs(dx * math.sin(a) - dy * math.cos(a)) / .0008) * np.exp(-dd / (.05 if a in (0, math.pi / 2) else .025)) * .45
    g *= (1 + .08 * math.sin(T * 9)) * v * k; return im + g[..., None] * np.array([1.0, .93, .82], np.float32)
def horizonte_azul(im, sk, c):
    h, w = im.shape[:2]; f, r_, u = [np.array(list(x)) for x in (c.f, c.r, c.u)]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); d = f + r_ * ((xx + .5 - w / 2) / (h / 2) * c.t)[..., None] + u * (-(yy + .5 - h / 2) / (h / 2) * c.t)[..., None]
    el = np.degrees(np.arcsin(np.clip(d[..., 1] / np.linalg.norm(d, axis=-1), -1, 1)))
    g = np.exp(-np.maximum(el + .3, 0) / 2.2) * .030 * sk; return im + g[..., None] * np.array([.30, .55, 1.0], np.float32)

# ---------------- el Sistema Solar visto desde Plutón (motor del loop de planetas)
sys.path.insert(0, HERE + '/../espacio-giro'); import giro3d as G3; sys.path.pop(0); os.chdir(HERE)
PLx = G3.PL; KK, S0 = G3.K, G3.S0; TAU = 2 * math.pi
A_P, E_P, I_P = 23.0, .25, rad(17.)
def orbita_pluton(nu):
    r = A_P * (1 - E_P ** 2) / (1 + E_P * np.cos(nu)); x, y = r * np.cos(nu + 1.9), r * np.sin(nu + 1.9)
    return np.stack([x, y * math.cos(I_P), y * math.sin(I_P)], -1)
NU_P = 1.05
def ppos_(i): a = TAU * PLx[i][7]; return np.array([PLx[i][2] * math.cos(a), PLx[i][2] * math.sin(a), 0.])
PPL = orbita_pluton(np.array([NU_P]))[0]; RPL, RCH = .16, .08
CHL = PPL + np.array([.55, -.25, .12])
def cam_sis(T):
    q = sm(T_SIS + 2.2, T_SIS + 9.5, T); k2 = sm(T_SIS + 9.5, DUR, T)
    u = PPL / np.linalg.norm(PPL); z = np.array([0, 0, 1.]); tg = np.cross(z, u)
    cA = PPL + u * 1.1 + z * .42 + tg * .35; lA = PPL * .35
    cB = -u * (44 + 6 * k2) + tg * (18 - 10 * k2) + z * (36 + 4 * k2); lB = PPL * .12 - z * 3
    n0, n1 = np.linalg.norm(cA - lA), np.linalg.norm(cB - lB); look = lA * (1 - q) + lB * q
    dv = (cA - lA) / n0 * (1 - q) + (cB - lB) / n1 * q; dv /= np.linalg.norm(dv); c = look + dv * math.exp(math.log(n0) * (1 - q) + math.log(n1) * q)
    fw = look - c; fw /= np.linalg.norm(fw); R = np.cross(fw, z); R /= np.linalg.norm(R); U = np.cross(R, fw)
    return G3.F32(np.concatenate([S0 + c * KK, R, U, fw, [W * 1.25, W * .5, H * .53]]))
TXP = None
def sistema(T):
    global TXP
    G0 = G3.G0; G0.init(); fp, f, F32, L = G3.fp, G3.f, G3.F32, G3.L
    if not getattr(sistema, 'mapa', False): L.mapa(6000000); sistema.mapa = True
    if TXP is None:
        P, C = mapas(); TXP = (F32(cv2.resize(P[:, ::-1], (2048, 1024), interpolation=cv2.INTER_AREA) * 1.3), F32(cv2.resize(C[:, ::-1], (1024, 512), interpolation=cv2.INTER_AREA) * 1.3))
    cam = cam_sis(T); o = np.zeros((H, W, 3), np.float32)
    k = .5; w, h = int(W * k), int(H * k); v = np.zeros((h, w, 3), np.float32)
    L.estrellas(fp(o), W, H, fp(cam), f(.45), f(1.4), f(.02))
    sw = S0; P = [S0 + ppos_(i) * KK for i in range(8)]; Pp = S0 + PPL * KK; Pc = S0 + CHL * KK
    E = F32([(*sw, G3.RSOL * KK)] + [(*P[i], PLx[i][3] * KK) for i in range(8)] + [(*Pp, RPL * KK), (*Pc, RCH * KK)])
    def lineas(pts, col, wmin=2.2, luz=1.0):
        p = pts.copy(); p[:, :3] = S0 + p[:, :3] * KK; p[:, 4] *= KK
        L.estela(fp(o), W, H, fp(cam), fp(F32(p)), len(p), fp(F32(col)), fp(E), len(E), f(wmin), f(luz))
    for i in range(8):
        r = PLx[i][2]; th = TAU * PLx[i][7] - np.linspace(0, TAU, 900)
        lineas(np.stack([np.cos(th) * r, np.sin(th) * r, 0 * th, np.full(900, .22), np.full(900, .03)], 1), G3.COL[i], 2.2, .75)
    nu = NU_P - np.linspace(0, TAU, 1400); op = orbita_pluton(nu); a = sm(T_SIS + 3, T_SIS + 6, T)
    lineas(np.concatenate([op, np.full((1400, 1), .55 * a + .12), np.full((1400, 1), .05)], 1), (1.6, .9, .45), 2.6, 1.0)
    zs = G3.proy(cam, sw)[2]
    def pinta(i):
        p = PLx[i]; ring = i in (5, 6); tx = G0.TX[p[1]]; an = (G0.TX['anillo'] if i == 5 else G0.TX['anillo_u']) if ring else None
        r0, r1 = (1.24, 2.30) if i == 5 else (1.36, 1.56)
        L.planeta(fp(o), W, H, fp(cam), fp(F32(P[i])), f(p[3] * KK), fp(F32(G3.eje(i))), f(0.), fp(tx), tx.shape[1], tx.shape[0], fp(F32(sw)),
                  fp(an) if ring else None, len(an) if ring else 0, f(r0), f(r1), fp(F32(p[8])), f(1.0))
    def pinta_p(X, Rr, tx, g):
        L.planeta(fp(o), W, H, fp(cam), fp(F32(X)), f(Rr * KK), fp(F32((0, -.3, .95))), f(g), fp(tx), tx.shape[1], tx.shape[0], fp(F32(sw)), None, 0, f(0), f(0), fp(F32((.05, .10, .25))), f(1.0))
    cs = [(G3.proy(cam, P[i])[2], i) for i in range(8)] + [(G3.proy(cam, Pp)[2], 'P'), (G3.proy(cam, Pc)[2], 'C')]; cs.sort(key=lambda x: -x[0])
    def dib(i): pinta_p(Pp, RPL, TXP[0], 3.1 + T * .01) if i == 'P' else pinta_p(Pc, RCH, TXP[1], 1.0) if i == 'C' else pinta(i)
    for zz, i in cs:
        if zz > zs and zz > 1e-6: dib(i)
    L.sol(fp(o), W, H, fp(cam), f(sw[0]), f(sw[1]), f(sw[2]), f(G3.RSOL * KK), f(T * .6), f(1.0))
    for zz, i in cs:
        if 1e-6 < zz <= zs: dib(i)
    return G3.pelicula(o, T), cam

# ---------------- montaje de la imagen
def escena(T):
    if T < T_SUELO + .4:
        im, c = espacio(T)
        if T > T_SUELO - .4:
            a = sm(T_SUELO - .4, T_SUELO + .4, T); o, sk, c2, sun = suelo(T); im = im * (1 - a) + o * a
        x = grade(im, T)
    else:
        im, sk, c, sun = suelo(T)
        if T >= T_OTRO: im = caronte(im, sk, c, T, sun)
        im = horizonte_azul(im, sk, c); im = estrella_sol(im, sk, c, sun, T, 1.0 + 1.5 * sm(50.5, 53, T))
        x = grade(im, T)
        if T < T_OTRO + .35:   # corte al otro lado: destello
            e = math.exp(-abs(T - T_OTRO) / .12); x = x + e * .8
    return x
def grade(im, T):
    h, w = im.shape[:2]; im = np.maximum(im, 0) * 1.45
    s4 = cv2.resize(im, (w // 4, h // 4), interpolation=cv2.INTER_AREA); b = np.minimum(np.maximum(s4 - .8, 0), 6)
    bl = sum(cv2.GaussianBlur(b, (0, 0), h / 4 * q) * g for q, g in ((.005, .30), (.022, .16), (.07, .10))); im = im + cv2.resize(bl, (w, h), interpolation=cv2.INTER_CUBIC)
    a, b_, c, d, e = 2.51, .03, 2.43, .59, .14; x = im * .80; x = np.clip(x * (a * x + b_) / (x * (c * x + d) + e), 0, 1) ** (1 / 2.2)
    x = x * np.array([.97, .99, 1.03], np.float32)            # luz fría y débil: 1.000 veces menos Sol
    if not hasattr(grade, 'vg'):
        yy, xx = np.mgrid[0:h, 0:w]; grade.vg = (1 - .28 * np.clip(np.hypot((xx - w / 2) / w * 1.1, (yy - h / 2) / h) * 1.45 - .35, 0, 1) ** 1.5)[..., None].astype(np.float32)
        X = (xx - w / 2) / (w / 2); Y = (yy - h * .5) / (h / 2); e = np.sqrt((np.abs(X) / 1.10) ** 3.4 + (np.abs(Y) / 1.045) ** 3.4 + 1e-6)
        grade.vis = (1 - np.clip((e - .90) / .12, 0, 1) ** 1.3).astype(np.float32); grade.edge = (np.exp(-((e - .905) / .012) ** 2) * np.clip(.4 - Y * .5 - X * .5, 0, 1)).astype(np.float32)
        A = R_().A; grade.fogm = (np.clip((Y - .42) * 1.7, 0, 1) ** 1.4 * (.75 + .5 * cv2.GaussianBlur(cv2.resize(A[20], (w, h), interpolation=cv2.INTER_CUBIC), (0, 0), h / 30))).astype(np.float32)
    v = 0. if __import__('os').environ.get('SIN_VISOR') else 1.0; x = x * grade.vg; x = x * (1 - v * (1 - grade.vis))[..., None] + v * (grade.edge * .12)[..., None] * np.array([.8, .9, 1.], np.float32)
    fog = ME.vaho(T) * .42; x = x * (1 - (grade.fogm * fog)[..., None]) + (grade.fogm * fog)[..., None] * np.array([.62, .66, .72], np.float32)
    return x

# ---------------- textos y marcador
A, N, CH, CS = 'BarlowCondensed-ExtraBold', 'BarlowCondensed-Bold', 'ChakraPetch-Bold', 'ChakraPetch-SemiBold'
Fo = lru_cache(None)(lambda n, s: ImageFont.truetype(FD + n + '.ttf', s))
G = (255, 200, 92); B = (255, 255, 255); AZ = (140, 210, 255)
CAP = [(0, 4.2, [('SI CAES EN PLUTÓN', B, A, 118), ('¿SOBREVIVIRÍAS?', G, A, 156)]),
       (4.5, 8.3, [('Está tan lejos que la luz', B, N, 90), ('del Sol tarda', B, N, 90), ('5 HORAS Y MEDIA', G, A, 128), ('en llegar', B, N, 90)]),
       (8.6, 12.4, [('Y tiene un CORAZÓN:', B, N, 92), ('un glaciar de nitrógeno', G, A, 116), ('de 1.000 km', G, A, 116)]),
       (12.7, 16.5, [('Casi no tiene aire…', B, N, 92), ('pero su cielo tiene capas', B, N, 88), ('de NEBLINA AZUL', G, A, 124)]),
       (16.8, 20.4, [('Gravedad: solo el 6 %', G, A, 118), ('si pesas 70 kg', B, N, 90), ('aquí pesarías 4 kg', B, N, 90)]),
       (20.8, 24.8, [('AL TOCAR SUELO', B, N, 92), ('−230 °C', AZ, A, 200), ('el sitio más frío que pisarías', B, N, 86)]),
       (25.1, 29.0, [('¿Podrías quitarte el casco?', B, N, 90), ('NO: casi no hay aire', G, A, 116), ('y te congelas en segundos', B, N, 90)]),
       (29.3, 33.4, [('El suelo es HIELO DE NITRÓGENO', B, N, 88), ('y esas montañas son', B, N, 88), ('HIELO DE AGUA duro como roca', G, A, 104)]),
       (33.7, 37.6, [('¿Y si saltas?', B, N, 96), ('Subirías 5 metros…', G, A, 124)]),
       (37.9, 41.9, [('…y estarías', B, N, 92), ('8 SEGUNDOS', G, A, 156), ('en el aire', B, N, 92)]),
       (42.3, 45.8, [('Desde aquí NUNCA verías', B, N, 90), ('a Caronte, su luna:', B, N, 90), ('está justo al otro lado', G, A, 112)]),
       (46.3, 50.0, [('Al otro lado, CARONTE', G, A, 124), ('no se mueve nunca del cielo', B, N, 86), ('y se ve 7 veces más grande que la Luna', B, N, 82)]),
       (50.4, 54.0, [('Y el Sol… es solo', B, N, 92), ('UNA ESTRELLA', G, A, 150), ('que brilla 250 veces más que la Luna llena', B, N, 80)]),
       (54.4, 58.2, [('Así se ve', B, N, 92), ('el Sistema Solar', G, A, 132), ('desde Plutón', B, N, 92)]),
       (58.5, 62.3, [('Un año aquí dura 248 años:', B, N, 90), ('desde que lo descubrimos (1930)', B, N, 86), ('aún no ha dado NI UNA VUELTA', G, A, 112)]),
       (62.6, 65.8, [('En 2006 dejó de ser planeta…', B, N, 90), ('¿para ti lo sigue siendo?', G, A, 116)]),
       (66.1, DUR + .1, [('SÍGUENOS', G, A, 196)]),
       (66.9, DUR + .1, [('y escribe en comentarios', B, N, 92), ('cuál será el', G, A, 124), ('siguiente planeta', G, A, 124)])]
NC = len(CAP) - 2; YD = {NC: 1090, NC + 1: 1390}; YC, XI, XD = 1330, 72, 868
@lru_cache(None)
def bloque(i):
    Lns = CAP[i][2]; Rr = []; Tt = []; tot = 0
    for s, c, f, z in Lns:
        while Fo(f, z).getlength(s) > XD - XI: z -= 2
        Tt.append((s, c, Fo(f, z), z)); tot += int(z * 1.03)
    y = YD.get(i, YC) - tot // 2; n = 0
    for s, c, f, z in Tt:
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
        if i != NC: im.alpha_composite(fade(velo(tot, YD.get(i, YC)), out * (1 if a == 0 else eo((t - a) / .35))))
    for i, a, b, Rr, tot, out in act:
        for w, x, y, n in Rr:
            k = 1 if a == 0 else eo((t - a - n * .06) / .28)
            if k > 0: im.alpha_composite(fade(w, k * out), (max(0, x), y + int((1 - k) * 34 - (1 - out) * 14)))
def es(v, d=0): return (f'{v:,.{d}f}').replace(',', 'X').replace('.', ',').replace('X', '.')
@lru_cache(None)
def sombra_hud():
    y, x = np.mgrid[0:560, 0:W].astype(np.float32); m = np.exp(-((x - 260) / 420) ** 4 - ((y - 300) / 160) ** 4) * 135
    return Image.fromarray(np.dstack([np.zeros_like(m)] * 3 + [m]).astype(np.uint8), 'RGBA').filter(ImageFilter.GaussianBlur(30))
def altitud(T):
    if T < T_SUELO: p = cam_esp(T)[0]; return np.linalg.norm(p) - RP
    if T < TOQUE: return camsuelo(T)[0][1] - ME.suelo(camsuelo(T)[0][0], camsuelo(T)[0][2], .0015)
    return 0.
def hud(im, T):
    on = sm(4.6, 5.4, T) * (1 - sm(T_OTRO - .4, T_OTRO, T))
    if on <= 0: return
    z = altitud(T); o = Image.new('RGBA', (W, 560), (0, 0, 0, 0)); o.alpha_composite(sombra_hud()); d = ImageDraw.Draw(o); X, Y = 72, 232
    C = (150, 220, 255) if z > 0 else AZ
    d.rectangle((X, Y - 26, X + 7, Y + 2), fill=C + (255,)); d.text((X + 20, Y + 3), 'ALTITUD' if z > .002 else 'EN LA SUPERFICIE', font=Fo(CS, 34), fill=C + (255,), anchor='ls')
    s = (es(z) if z >= 10 else es(z, 1) if z >= .1 else '0') + ' km'
    if T >= TOQUE and salto(T) > .05: s = es(salto(T), 1) + ' m'
    f = Fo(CH, 100); x = X; w0 = f.getlength('0')
    for ch in s:
        cw = w0 if ch.isdigit() else f.getlength(ch); d.text((x + (cw - f.getlength(ch)) / 2 if ch.isdigit() else x, Y + 108), ch, font=f, fill=(255, 255, 255, 255), anchor='ls', stroke_width=2, stroke_fill=(0, 0, 0, 160)); x += cw
    tc = -230 if z < 5 else -200 if z < 300 else -220
    info = [('TEMPERATURA', f'{tc} °C'), ('PRESIÓN', 'vacío' if z > 400 else '1/100.000 de la Tierra'), ('GRAVEDAD', '0,06 g')]
    for j, (lb, v) in enumerate(info):
        yy = Y + 170 + j * 52; d.text((X, yy), lb, font=Fo(CS, 30), fill=(200, 210, 220, 230), anchor='ls', stroke_width=2, stroke_fill=(0, 0, 0, 140))
        d.text((X + 250, yy), v, font=Fo(CH, 38), fill=(AZ if j == 0 else (255, 255, 255)) + (255,), anchor='ls', stroke_width=2, stroke_fill=(0, 0, 0, 140))
    d.text((X, Y + 330), 'Recreación 3D con Kometa Sym · sonido recreado', font=Fo(CS, 24), fill=(205, 200, 200, 175), anchor='ls')
    im.alpha_composite(fade(o, on), (0, 0))
def marcas(im, T):
    """al otro lado: Caronte comparado con la Luna; en el Sistema Solar: nombres y TÚ ESTÁS AQUÍ"""
    if T_OTRO + .6 < T < 50.4:
        a = sm(T_OTRO + .6, T_OTRO + 1.2, T) * (1 - sm(49.8, 50.4, T)); pos, look, fov, roll, sh, _, _ = camsuelo(T); c = ME.cam((0, 0, 0), look, fov=fov, roll=roll, sh=sh)
        f, r_, u = [np.array(list(x)) for x in (c.f, c.r, c.u)]; cd = dirv(CH_AZ, CH_EL); zz = cd @ f
        X = W / 2 + (cd @ r_) / zz / c.t * H / 2; Y = H / 2 - (cd @ u) / zz / c.t * H / 2; Rp = math.tan(rad(1.9)) / c.t * H / 2; Rl = math.tan(rad(.26)) / c.t * H / 2
        o = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
        d.ellipse((X - Rp - 14, Y - Rp - 14, X + Rp + 14, Y + Rp + 14), outline=G + (220,), width=3)
        lx, ly = X + Rp + 120, Y - Rp - 40; d.ellipse((lx - Rl, ly - Rl, lx + Rl, ly + Rl), outline=(255, 255, 255, 230), width=3)
        d.text((lx, ly - Rl - 14), 'nuestra Luna', font=Fo(CS, 30), fill=(255, 255, 255, 240), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0, 180))
        d.text((X, Y - Rp - 30), 'CARONTE', font=Fo(A, 54), fill=G + (255,), anchor='ms', stroke_width=3, stroke_fill=(0, 0, 0, 180))
        im.alpha_composite(fade(o, a))
    if T >= T_SIS:
        cam = cam_sis(T); o = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o); a = sm(T_SIS + 1, T_SIS + 2, T) * (1 - sm(65.6, 66.1, T))
        def pon(P, s, col, dy=-44, z=40):
            x, y, zz = G3.proy(cam, S0 + P * KK)
            if zz > 0 and -50 < x < W + 50: d.text((x, y + dy), s, font=Fo(A, z), fill=col + (int(255 * a),), anchor='ms', stroke_width=3, stroke_fill=(0, 0, 0, int(200 * a)))
            return x, y, zz
        pon(np.zeros(3), 'SOL', (255, 230, 160), -70, 46); pon(ppos_(2), 'TIERRA', (140, 200, 255), -26, 34); pon(ppos_(4), 'JÚPITER', (255, 210, 160), -40, 34); pon(ppos_(7), 'NEPTUNO', (140, 170, 255), -34, 34)
        x, y, zz = G3.proy(cam, S0 + PPL * KK)
        a = a * min(1, max(0, (1100 - y) / 120))
        if zz > 0 and a > 0:
            pu = .5 + .5 * math.sin(T * 5); rr = 26 + 10 * pu
            d.ellipse((x - rr, y - rr, x + rr, y + rr), outline=G + (int(255 * a),), width=4)
            d.text((x, y - rr - 16), 'TÚ ESTÁS AQUÍ', font=Fo(A, 46), fill=G + (int(255 * a),), anchor='ms', stroke_width=3, stroke_fill=(0, 0, 0, int(200 * a)))
        im.alpha_composite(o)
def pie_sis(im, T):
    if T < T_SIS + .5: return
    o = Image.new('RGBA', (W, 60), (0, 0, 0, 0)); ImageDraw.Draw(o).text((72, 40), 'Recreación 3D con Kometa Sym · tamaños y distancias no a escala', font=Fo(CS, 24), fill=(210, 210, 220, 190), anchor='ls')
    im.alpha_composite(fade(o, sm(T_SIS + .5, T_SIS + 1.5, T)), (0, 1530))

def cuadro(T):
    if T >= T_SIS:
        x, _ = sistema(T)
        if T < T_SIS + .5: x = x + math.exp(-(T - T_SIS) / .15) * .9
        x = x * (1 - .35 * sm(65.6, 66.4, T))
    else:
        x = escena(T); x = cv2.resize(x, (W, H), interpolation=cv2.INTER_LANCZOS4); x = x + (x - cv2.GaussianBlur(x, (0, 0), 1.6)) * .35
        if T > T_SIS - .5: x = x + math.exp(-(T_SIS - T) / .15) * .9
    x = x + np.random.default_rng(int(T * FPS)).normal(size=(H, W, 1)).astype(np.float32) * .010
    im = Image.fromarray((np.clip(x, 0, 1) * 255 + .5).astype(np.uint8)).convert('RGBA')
    hud(im, T); marcas(im, T); pie_sis(im, T); rotulos(im, T)
    return np.asarray(im.convert('RGB'))

# ---------------- sonido
def audio():
    from scipy.signal import butter, sosfilt
    sr = 48000; n = int(DUR * sr); t = np.arange(n) / sr; r = np.random.default_rng(7)
    bp = lambda x, lo, hi: sosfilt(butter(2, [lo, hi], 'band', fs=sr, output='sos'), x)
    lp = lambda x, fc: sosfilt(butter(2, fc, 'low', fs=sr, output='sos'), x)
    env = lambda P: np.interp(t, [a for a, b in P], [b for a, b in P])
    out = np.zeros((n, 2)); st = lambda x, d=900: np.stack([x, np.roll(x, d)], 1)
    def put(x, at, d=0):
        i = int(at * sr)
        if i < 0: x = x[-i:]; i = 0
        L = min(len(x), n - i)
        if L > 0: out[i:i + L] += st(x[:L], d)
    # espacio: vacío grave y frío
    out += st((np.sin(2 * np.pi * 38 * t) * .04 + lp(r.normal(size=n), 80) * 1.2) * env([(0, .7), (10, 1), (14, .6), (17.6, 0)]), 1400)
    sh = bp(r.normal(size=n), 2500, 9000) * (1 + .4 * np.sin(t * 2.1)); out += st(sh * env([(0, .05), (8, .05), (12, .02), (13, 0)]), 2600)
    # caída: la neblina roza el casco (siseo suave que crece) y frenado
    wi = bp(r.normal(size=n), 300, 2400) * .7 + lp(r.normal(size=n), 200) * 3
    out += st(wi * env([(12.5, 0), (15, .10), (17.4, .35), (19.5, .55), (20.5, .30), (TOQUE, 0)]), 700)
    L = int(1.6 * sr); k = np.arange(L) / sr; put(lp(r.normal(size=L), 300) * np.exp(-k / .25) * (1 - np.exp(-k / .2)) * 3, TOQUE - .9, 400)   # retros
    # aterrizaje: golpe sordo + crujido del hielo de nitrógeno
    def golpe(at, g):
        L = int(2.2 * sr); k = np.arange(L) / sr; e = np.exp(-k / .22)
        put((np.sin(2 * np.pi * (40 + 50 * np.exp(-k / .04)) * k) * 2.2 + lp(r.normal(size=L), 350) * 5) * e * g, at)
        cr = np.zeros(int(.9 * sr))
        for j in range(60):
            a = int(r.uniform(0, .7) ** 1.5 * sr); Lc = int(r.integers(300, 1400)); cr[a:a + Lc] += bp(r.normal(size=Lc), 1200, 7000) * np.exp(-np.arange(Lc) / (Lc / 5)) * r.uniform(.2, 1.0)
        put(cr * g * .8, at + .01, 150)
    golpe(TOQUE, 1.0)
    # el hielo cruje lejos (el glaciar se mueve)
    for j in range(9):
        a = r.uniform(22, 45); L = int(r.uniform(1.2, 2.4) * sr); k = np.arange(L) / sr; f0 = r.uniform(60, 140)
        put(np.sin(2 * np.pi * np.cumsum(f0 * (1 + .25 * np.sin(k * 3) - .2 * k)) / sr) * np.exp(-k / .5) * (1 - np.exp(-k / .1)) * .14 + bp(r.normal(size=L), 400, 2500) * np.exp(-k / .2) * .05, a, int(r.integers(-1500, 1500)))
    # pasos (crujidos cortos) antes del salto
    for a in (26.4, 27.5, 28.6, 29.7, 30.8):
        L = int(.35 * sr); k = np.arange(L) / sr; put(bp(r.normal(size=L), 600, 5000) * np.exp(-k / .05) * .5 + lp(r.normal(size=L), 200) * np.exp(-k / .08) * 1.2, a, 200)
    # el salto: impulso, 8 s de silencio flotando (tono que sube y baja) y caída
    golpe(SALTO - .05, .45)
    L = int(DUR_SALTO * sr); k = np.arange(L) / sr; ph = np.sin(np.pi * k / DUR_SALTO)
    put(np.sin(2 * np.pi * np.cumsum(220 + 110 * ph) / sr) * .05 * ph + np.sin(2 * np.pi * np.cumsum(330 + 165 * ph) / sr) * .03 * ph, SALTO, 900)
    golpe(SALTO + DUR_SALTO, .8)
    # al otro lado: Caronte aparece (barrido + dron enorme)
    L = int(1.4 * sr); k = np.arange(L) / sr; put(bp(r.normal(size=L), 400, 6000) * (k / 1.4) ** 3 * 1.2, T_OTRO - 1.4, 500)
    L = int(1.2 * sr); k = np.arange(L) / sr; put((np.sin(2 * np.pi * 32 * k) * 1.4 + lp(r.normal(size=L), 250) * 4) * np.exp(-k / .35), T_OTRO, 300)
    dr = (np.sin(2 * np.pi * 43.65 * t) + .5 * np.sin(2 * np.pi * 65.4 * t) + .25 * np.sin(2 * np.pi * 87.3 * t + np.sin(t * .5))) * .30
    out += st(dr * env([(T_OTRO, 0), (47, .6), (50, .7), (52, .4), (T_SIS, .2), (T_SIS + 1, 0)]), 1800)
    # el Sol: brillo cristalino
    sp = sum(np.sin(2 * np.pi * f * t + i) * g for i, (f, g) in enumerate(((1318.5, .5), (1975.5, .35), (2637, .2)))) * (1 + .5 * np.sin(t * 9)) * .05
    out += st(sp * env([(50.4, 0), (51.8, .7), (53.6, .6), (T_SIS, 0)]), 400)
    # el Sistema Solar: golpe de apertura y pad que crece
    L = int(3.0 * sr); k = np.arange(L) / sr; put((np.sin(2 * np.pi * 36 * k) * 1.6 + lp(r.normal(size=L), 300) * 3) * np.exp(-k / .6) + bp(r.normal(size=L), 2000, 10000) * np.exp(-k / .15) * .6, T_SIS, 300)
    pad = sum(np.sin(2 * np.pi * f * t + .3 * np.sin(t * (.2 + .05 * i))) * g for i, (f, g) in enumerate(((65.4, .6), (98.0, .45), (130.8, .35), (164.8, .25), (196.0, .2), (261.6, .12))))
    out += st(pad * env([(T_SIS, 0), (T_SIS + 2, .35), (62, .45), (65.8, .50), (66.4, .22), (DUR, .12)]), 2400)
    # casco: respiración (gancho), zumbido del traje, latidos al aterrizar y en el salto
    sys.path.insert(0, HERE + '/../comun'); from casco import Casco, campana; sys.path.pop(0)
    C = Casco(DUR, sr); C.respira(RESP, lambda a: float(np.interp(a, [0, 3, 13, 17, 21, 26, 34, 42, 46, 54, 66, DUR], [1.2, 1.15, 1.0, .9, 1.15, 1.0, 1.15, 1.0, 1.05, .8, .7, .7])))
    C.zumbido(lambda tt: np.interp(tt, [0, 17, 20, 46, 54, 56, DUR], [1, 1, .8, .8, .7, .4, .4]))
    C.latido(TOQUE + .2, 24.5, .30, .16, .82); C.latido(SALTO, SALTO + DUR_SALTO, .14, .22, .80)
    du = np.abs(C.mix).mean(1); du = np.convolve(du, np.ones(4800) / 4800, 'same'); du = np.clip(du / (np.percentile(du, 99) + 1e-9), 0, 1)
    out = out / (np.abs(out).max() + 1e-9) * .62 * (1 - .35 * du)[:, None] + C.mix
    out += campana(DUR, sr, 66.1)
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
