"""Por qué Venus gira al revés — 9:16, 50 s, sin voz. Una sola toma continua con el motor 3D del Sistema Solar:
amanecer por el oeste desde la órbita de Venus → Venus y la Tierra girando en sentidos opuestos → día más largo que el año →
teoría del choque → teoría de la atmósfera → el bulo de «otra galaxia» → la Vía Láctea y las estrellas de Gaia-Encélado.
python3 venus_reves.py prueba T… | render ini fin paso resto | audio | montaje"""
import numpy as np, cv2, sys, os, math, subprocess
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
import giro3d as G3
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'comun')); import cierres as CI
CIERRE, T_CIERRE = 'seguir', 50.2
G0, L, fp, f, F32 = G3.G0, G3.L, G3.fp, G3.f, G3.F32
W, H, FPS, DUR = 1080, 1920, 30, 55.5
TAU = 2 * math.pi; K = G3.K; S0 = G3.S0
def sm(a, b, x): x = min(1., max(0., (x - a) / (b - a))); return x * x * (3 - 2 * x)
eo = lambda k: 1 - (1 - min(1., max(0., k))) ** 3
def bump(a, b, c, d, t): return sm(a, b, t) * (1 - sm(c, d, t))
TEX = G0.TEX
@lru_cache(None)
def tx(n):
    G0.init()
    if n == 'venus': im = cv2.imread(TEX + '4k_venus_atmosphere.jpg').astype(np.float32) / 255; return F32(im[..., ::-1] ** 2.2 * .85)
    if n == 'mercury': im = cv2.resize(cv2.imread(TEX + '8k_mercury.jpg'), (4096, 2048), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; return F32(im[..., ::-1] ** 2.2)
    return G0.TX[n]

# ---------------- mundo (unidades de escena; el motor usa S0 + p*K)
RV = .30; RE = .32; RSUN0 = 1.5
VPOS0 = np.array([4.3, 0., 0.])
def av(t): return TAU * eo((t - 15.2) / 6.4) if t > 15.2 else 0.          # una vuelta completa al Sol en la escena del año
def vpos(t): a = av(t); return np.array([4.3 * math.cos(a), 4.3 * math.sin(a), 0.])
def rv(t): return RV * (1 + 1.1 * bump(13.8, 15.4, 21.6, 23.0, t))       # en la vista de la órbita se ve más grande (no a escala)
def rsun(t): return .22 + (RSUN0 - .22) * bump(14.9, 15.9, 21.5, 22.4, t)
AXV = np.array([math.sin(math.radians(2.6)), 0, math.cos(math.radians(2.6))])   # Venus: eje casi derecho, gira al revés
AXE = np.array([math.sin(math.radians(23.4)) * .6, -math.sin(math.radians(23.4)) * .8, math.cos(math.radians(23.4))])
# giro de Venus (vueltas): positivo = al revés. Antes del choque, en la recreación, gira «al derecho»
def _vel(t):
    base = .015
    if 6.8 < t < 14.2: base = .015 + .085 * bump(6.8, 8.0, 13.0, 14.2, t)             # acelerado para comparar con la Tierra
    if 22.4 < t < 29.4: base = -.05 * (1 - sm(25.5, 25.9, t)) + .06 * sm(25.7, 26.6, t)   # choque: invierte el giro
    if 29.4 < t < 36.4: base = .015 + .03 * bump(29.4, 30.4, 35.4, 36.4, t)
    return base
@lru_cache(None)
def _tabla():
    ts = np.arange(0, DUR + 1, 1 / 120); v = np.array([_vel(x) for x in ts]); return ts, np.concatenate([[0], np.cumsum(v[:-1]) / 120])
def spinv(t): ts, s = _tabla(); return float(np.interp(t, ts, s))
def nubes(t): return spinv(t) + .55 * max(0., t - 29.4) * bump(29.4, 30.6, 35.6, 36.8, t)   # superrotación: las nubes corren 60 veces más
def epos(t):   # la Tierra se acerca para comparar (no a escala) y se va
    k = eo((t - 6.6) / 1.8) * (1 - sm(13.7, 15.0, t)); return vpos(t) + np.array([0., -1.0 - 3.5 * (1 - k), .02])
IMP_N = np.array([-0.297, -0.765, 0.572]); IMP_N = IMP_N / np.linalg.norm(IMP_N); RI = .13; TIMP = 25.6
def ipos(t):
    q = (t - 23.0) / (TIMP - 23.0); start = VPOS0 + IMP_N * (RV + .12) + np.array([0.224, -0.522, 0.323]); hit = VPOS0 + IMP_N * (RV + RI * .7)
    q = min(max(q, 0.), 1.); return start + (hit - start) * (q ** 1.8)

# ---------------- cámara: llaves (t, función -> (posición, mirada)) con distancia en log entre ellas
def sol_dir(c, t): d = -vpos(t) / np.linalg.norm(vpos(t)); return d
def k_amanecer(q):
    def fn(t):
        V = vpos(t); n = np.array([.40 - .18 * q, 0., 0.]); n[2] = math.sqrt(1 - n[0] ** 2); c = V + n * RV * 1.055
        s = sol_dir(c, t); h = s - (s @ n) * n; h /= np.linalg.norm(h); pit = math.radians(-14)
        d = h * math.cos(pit) + n * math.sin(pit); return c, c + d * 3.0
    return fn
def k_par(t):
    V = vpos(t); M = V + np.array([0., -.5, 0.]); dv = np.array([-1., .18, .36]); dv /= np.linalg.norm(dv); return M + dv * 2.55, M
def k_orbita(t): return np.array([.9, -6.2, 8.8]), np.array([0., -.2, 0.])
def k_choque(t):
    V = VPOS0; a = .08 * (t - 22.6); dv = np.array([-.9 * math.cos(a) + .4 * math.sin(a), -.55 * math.cos(a) - .3 * math.sin(a), .38]); dv /= np.linalg.norm(dv)
    return V + dv * 1.32, V + np.array([0., .05, .04])
def k_atmos(t):
    V = VPOS0; a = .05 * (t - 29.5); dv = np.array([-.92, .30 + a, .42]); dv /= np.linalg.norm(dv); return V + dv * 1.38, V
def k_sistema(t): return np.array([2.5, -27., 31.]), np.array([0., -1.5, 0.])
def k_galaxia(t):
    a = .03 * (t - 43); cw = np.array([16 * math.sin(.6 + a), -16 * math.cos(.6 + a), 14.0]); return (cw - S0) / K, (np.array([0., 0., 0.]) - S0) / K
KEYS = [(0., k_amanecer(0)), (6.2, k_amanecer(1)), (8.6, k_par), (13.6, k_par), (15.6, k_orbita), (21.7, k_orbita), (23.3, k_choque), (28.9, k_choque),
        (30.2, k_atmos), (36.4, k_atmos), (38.9, k_sistema), (42.0, k_sistema), (45.6, k_galaxia), (DUR + 1, k_galaxia)]
def camara(t):
    j = max(i for i, k in enumerate(KEYS) if k[0] <= t); j = min(j, len(KEYS) - 2)
    (t0, f0), (t1, f1) = KEYS[j], KEYS[j + 1]; a = sm(t0, t1, t)
    c0, l0 = f0(t); c1, l1 = f1(t)
    if a <= 0: c, look = c0, l0
    elif a >= 1: c, look = c1, l1
    else:
        n0, n1 = np.linalg.norm(c0 - l0), np.linalg.norm(c1 - l1); look = l0 * (1 - a) + l1 * a
        dv = (c0 - l0) / n0 * (1 - a) + (c1 - l1) / n1 * a; dv /= np.linalg.norm(dv); c = look + dv * math.exp(math.log(n0) * (1 - a) + math.log(n1) * a)
    fw = look - c; fw /= np.linalg.norm(fw); up = np.array([0., 0., 1.])
    R = np.cross(fw, up); R /= np.linalg.norm(R); U = np.cross(R, fw)
    rl = .03 * math.sin(t * .35); R, U = R * math.cos(rl) + U * math.sin(rl), U * math.cos(rl) - R * math.sin(rl)
    return F32(np.concatenate([S0 + c * K, R, U, fw, [W * 1.25, W * .5, H * .53]]))
def proy(cam, Pw): d = np.asarray(Pw, float) - cam[:3]; z = d @ cam[9:12]; return cam[13] + cam[12] * (d @ cam[3:6]) / max(z, 1e-9), cam[14] - cam[12] * (d @ cam[6:9]) / max(z, 1e-9), z
def wp(p): return S0 + np.asarray(p, float) * K

# ---------------- estrellas de Gaia-Encélado (halo alargado, en coordenadas del motor)
@lru_cache(None)
def gaia():
    r = np.random.default_rng(4); n = 2600
    p = np.stack([r.normal(0, 6.5, n), r.normal(0, 2.3, n), r.normal(0, 2.0, n)], 1)
    a = .9; R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]); return p @ R.T, r.uniform(.4, 1, n)
def pinta_gaia(o, cam, al):
    if al <= 0: return
    p, b = gaia(); d = p - cam[:3]; z = d @ cam[9:12]; ok = z > .1
    x = cam[13] + cam[12] * (d @ cam[3:6]) / np.where(ok, z, 1); y = cam[14] - cam[12] * (d @ cam[6:9]) / np.where(ok, z, 1)
    g = np.zeros_like(o)
    for xi, yi, bi, k in zip(x, y, b, ok):
        if k and 0 <= xi < W and 0 <= yi < H: cv2.circle(g, (int(xi), int(yi)), 2, (1.6 * bi, .85 * bi, .35 * bi), -1, cv2.LINE_AA)
    o += (g + cv2.GaussianBlur(g, (0, 0), 6) * 1.6) * al * (.75 + .25 * math.sin(time_g[0] * 3))
time_g = [0.]

# ---------------- render
_ND = np.random.default_rng(5).normal(size=(16, 3)); _ND /= np.linalg.norm(_ND, axis=1, keepdims=True); _NP = np.random.default_rng(6).uniform(0, 6.3, 16); _NF = np.random.default_rng(7).uniform(9, 34, 16)
def _deb():
    r = np.random.default_rng(21); N = 900; a = np.cross(IMP_N, [0, 0, 1.]); a /= np.linalg.norm(a); b = np.cross(IMP_N, a)
    th = r.uniform(0, TAU, N); sp = r.uniform(.25, 1.25, N) ** 1.4
    dv = IMP_N[None] * (1.0 - .35 * sp)[:, None] + (np.cos(th)[:, None] * a + np.sin(th)[:, None] * b) * sp[:, None]
    dv /= np.linalg.norm(dv, axis=1, keepdims=True); v = dv * r.uniform(.05, .32, N)[:, None] * np.where(r.random(N) < .10, 1.6, 1.)[:, None]
    return v, r.uniform(.4, 1.6, N), r.random(N) < .05
DEB = _deb()
def impacto(o, cam, t):
    """choque realista: destello breve, cráter de magma sobre la esfera (trazado por píxel), onda que recorre la superficie y eyecciones en 3D"""
    q = max(t - TIMP, 0.); C = wp(VPOS0); R = RV * K; pos = cam[:3].astype(np.float64); Rr, Uu, Fw = cam[3:6], cam[6:9], cam[9:12]; fo, cx, cy = cam[12], cam[13], cam[14]
    xc, yc, zc = proy(cam, C); rp = fo * R / zc; x0, x1 = int(max(0, xc - rp - 4)), int(min(W, xc + rp + 4)); y0, y1 = int(max(0, yc - rp - 4)), int(min(H, yc + rp + 4))
    if x1 > x0 and y1 > y0:
        X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5)
        D = Fw[None, None] + ((X - cx) / fo)[..., None] * Rr[None, None] - ((Y - cy) / fo)[..., None] * Uu[None, None]; D /= np.linalg.norm(D, axis=2, keepdims=True)
        oc = pos - C; bq = D @ oc; disc = bq * bq - (oc @ oc - R * R); hit = disc > 0
        tt = -bq - np.sqrt(np.maximum(disc, 0)); P = pos[None, None] + tt[..., None] * D; n = (P - C) / R
        ang = np.arccos(np.clip(n @ IMP_N, -1, 1)); mu = np.clip(-(D * n).sum(2), 0, 1)
        nz = sum(np.sin(_NF[k] * (n @ _ND[k]) + _NP[k] + np.sin(_NF[15 - k] * .7 * (n @ _ND[15 - k])) * 1.3) for k in range(16)) / 5.5; vein = np.exp(-(nz / .12) ** 2)
        sg = .07 + .17 * eo(min(q / 1.2, 1)); temp = min(1, q / .08 + .05) * (.3 + .7 * math.exp(-q / 1.6))
        hm = np.exp(-(ang / sg) ** 2) * temp * (.55 + .45 * vein + .25 * nz) * hit
        rr = 1.6 * eo(min(q / 2.6, 1)); ring = np.exp(-((ang - rr) / (.025 + .03 * q)) ** 2) * math.exp(-q / 1.1) * 1.3 * hit
        dust = np.exp(-(ang / max(rr * .8, .01)) ** 3) * .8 * min(1, q / .3) * math.exp(-max(q - 2.5, 0) / 1.5) * hit
        reg = o[y0:y1, x0:x1]; reg *= (1 - dust[..., None] * np.array([.62, .7, .78])); reg *= (1 - (np.exp(-(ang / (sg * 1.5)) ** 2) * min(1, q / .1) * hit)[..., None] * .85)
        h = hm[..., None]; reg += (h * np.array([2.6, .55, .08]) + h ** 2.5 * np.array([2.2, 1.3, .5])) * (.5 + .5 * mu[..., None])
        reg += ring[..., None] * np.array([1.5, 1.05, .7])
    g = np.zeros_like(o); P0 = VPOS0 + IMP_N * RV; x, y, z = proy(cam, wp(P0))
    if z > 0:
        fl = math.exp(-q / .1) * 7 + math.exp(-q / .6) * .8
        for rad, gk in ((10, 1.), (34, .35), (110, .08)): cv2.circle(g, (int(x), int(y)), rad, (fl * gk, fl * gk * .8, fl * gk * .55), -1, cv2.LINE_AA)
        v, br, big = DEB; gr = -IMP_N * .16
        for qq, w_ in ((q, 1.), (max(q - .05, 0), 0)):
            pass
        p1 = P0[None] + v * q + gr[None] * q * q; p0 = P0[None] + v * max(q - .06, 0) + gr[None] * max(q - .06, 0) ** 2
        out = np.linalg.norm(p1 - VPOS0, axis=1) > RV * .995
        for k in np.nonzero(out)[0]:
            a_ = proy(cam, wp(p0[k])); b_ = proy(cam, wp(p1[k]))
            if a_[2] <= 0 or b_[2] <= 0: continue
            if b_[2] > zc and (b_[0] - xc) ** 2 + (b_[1] - yc) ** 2 < rp * rp: continue   # detrás de Venus
            cool = math.exp(-q / (.9 * br[k])); c_ = (2.6 * cool + .25, 1.1 * cool ** 1.5 + .12, .35 * cool ** 3 + .06)
            if big[k]: cv2.circle(g, (int(b_[0]), int(b_[1])), 4, tuple(x_ * 1.3 for x_ in c_), -1, cv2.LINE_AA)
            cv2.line(g, (int(a_[0]), int(a_[1])), (int(b_[0]), int(b_[1])), c_, 2, cv2.LINE_AA)
    o += g + cv2.GaussianBlur(g, (0, 0), 6) * .9 + cv2.GaussianBlur(g, (0, 0), 30) * .6
def escena(t):
    G0.init()
    if not G3.MAPA: L.mapa(6000000); G3.MAPA = True
    cam = camara(t); o = np.zeros((H, W, 3), np.float32)
    k = .5; w, h = int(W * k), int(H * k); v = np.zeros((h, w, 3), np.float32)
    L.volumen(fp(v), w, h, f(k), fp(cam), f(.30), f(1.0), 90); v = cv2.GaussianBlur(v, (0, 0), .8); o += cv2.resize(v, (W, H), interpolation=cv2.INTER_CUBIC).clip(0) * 1.2
    L.estrellas(fp(o), W, H, fp(cam), f(.9), f(1.4), f(.05))
    sw = S0; V = vpos(t)
    # órbitas: Venus siempre; las demás al alejarnos
    ka = sm(36.6, 38.6, t); ko = bump(13.8, 15.4, 21.8, 23.2, t)
    E = F32([(*sw, rsun(t) * K)])
    for i in range(8):
        al = (.55 * ko if i == 1 else 0) + .30 * ka * (1 - sm(43.5, 45.5, t)) + (.25 * ka if i == 1 else 0)
        if al <= .01: continue
        r = G3.PL[i][2]; th = np.linspace(0, TAU, 1200); pts = np.stack([np.cos(th) * r, np.sin(th) * r, 0 * th], 1) * K + S0
        L.estela(fp(o), W, H, fp(cam), fp(F32(np.concatenate([pts, np.full((1200, 1), al), np.full((1200, 1), .035 * K)], 1))), 1200, fp(F32(G3.COL[i])), fp(E), len(E), f(2.2), f(.75))
    if ko > .01:   # estela brillante detrás de Venus en su vuelta
        a0 = av(t); u = np.linspace(0, 1, 500) ** 1.3; th = a0 - u * min(a0 + .001, 2.4); pts = np.stack([np.cos(th) * 4.3, np.sin(th) * 4.3, 0 * th], 1) * K + S0
        L.estela(fp(o), W, H, fp(cam), fp(F32(np.concatenate([pts, ((1 - u) ** 1.3 * ko)[:, None], (rv(t) * K * (.6 - .3 * u))[:, None]], 1))), 500, fp(F32(G3.COL[1])), fp(E), len(E), f(3.2), f(1.5))
    cuerpos = [('venus', wp(V), rv(t) * K, AXV, nubes(t), (.62, .44, .20))]
    if 6.4 < t < 15.2: cuerpos.append(('earth', wp(epos(t)), RE * K, AXE, -.10 * (t - 6.4) - .0 * t, (.18, .45, 1.2)))
    if 23.0 < t < TIMP + .05: cuerpos.append(('mercury', wp(ipos(t)), RI * K, np.array([0, 0, 1.]), .02 * t, (0, 0, 0)))
    if ka > .01:   # el resto de planetas al ver el sistema entero
        for i in (0, 2, 3, 4, 5, 6, 7):
            p = G3.PL[i]; cuerpos.append((p[1], wp(G3.ppos(i, 30.0)), p[3] * K * 1.6, G3.eje(i), G3.giro(i, t), p[8]))
    zS = proy(cam, sw)[2]
    cuerpos.sort(key=lambda c_: -proy(cam, c_[1])[2])
    def pinta(c_):
        n, P, r, ax, sp, atm = c_; T = tx(n); ring = n == 'saturn'; an = G0.TX['anillo'] if ring else None
        L.planeta(fp(o), W, H, fp(cam), fp(F32(P)), f(r), fp(F32(ax)), f(sp), fp(T), T.shape[1], T.shape[0], fp(F32(sw)), fp(an) if ring else None, len(an) if ring else 0, f(1.24), f(2.30), fp(F32(atm)), f(1.0))
    for c_ in cuerpos:
        if proy(cam, c_[1])[2] > zS: pinta(c_)
    L.sol(fp(o), W, H, fp(cam), f(sw[0]), f(sw[1]), f(sw[2]), f(rsun(t) * K), f(t * .6), f(1.0))
    for c_ in cuerpos:
        if proy(cam, c_[1])[2] <= zS: pinta(c_)
    if TIMP - .02 < t < TIMP + 4.2: impacto(o, cam, t)
    if 23.0 < t < TIMP:
        x1, y1, z1 = proy(cam, wp(ipos(t))); x0, y0, z0 = proy(cam, wp(ipos(max(23.0, t - .35))))
        if z1 > 0 and z0 > 0:
            g = np.zeros_like(o); u = sm(23.0, 24.0, t)
            for k_ in range(14):
                a_ = k_ / 14; cv2.line(g, (int(x0 + (x1 - x0) * a_), int(y0 + (y1 - y0) * a_)), (int(x1), int(y1)), (1.2 * a_ * u, .55 * a_ * u, .2 * a_ * u), int(3 + 9 * a_), cv2.LINE_AA)
            o += cv2.GaussianBlur(g, (0, 0), 3) * 1.5
    time_g[0] = t; pinta_gaia(o, cam, bump(43.4, 45.4, 60, 61, t))
    return o, cam

# ---------------- textos y gráficos
A, N, CH, CS = 'BarlowCondensed-ExtraBold', 'BarlowCondensed-Bold', 'ChakraPetch-Bold', 'ChakraPetch-SemiBold'
Fo = G0.Fo; GO = (255, 200, 92); B = (255, 255, 255); RJ = (255, 110, 80); AZ = (140, 210, 255); NJ = (255, 160, 80)
@lru_cache(None)
def emo(s, h=64):
    fn = ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf', 109); im = Image.new('RGBA', (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((4, 4), s, font=fn, embedded_color=True); im = im.crop(im.getbbox()); return im.resize((int(im.width * h / im.height), h), Image.LANCZOS)
CAP = [(0.3, 6.3, [('Si te tocara vivir en Venus', B, 66), ('VERÍAS EL SOL SALIR', GO, 124), ('POR EL OESTE', RJ, 150)]),
       (7.4, 13.7, [('Porque Venus', B, 76), ('GIRA AL REVÉS', RJ, 150), ('que la Tierra y casi todos los planetas', B, 52)]),
       (15.2, 21.8, [('Y gira tan lento que', B, 72), ('SU DÍA DURA', GO, 132), ('MÁS QUE SU AÑO', GO, 132)]),
       (21.9, 25.4, [('Nadie sabe seguro por qué…', B, 66), ('HAY 2 SOSPECHOSOS', GO, 136)]),
       (25.5, 29.2, [('El primero:', B, 70), ('UN CHOQUE GIGANTE', RJ, 136), ('otro planeta la golpeó de lado', B, 58)]),
       (29.6, 35.5, [('El segundo:', B, 70), ('SU ATMÓSFERA', GO, 140), ('90 veces más densa que la nuestra:', B, 54), ('la frenó… y le dio la vuelta', B, 54)]),
       (35.7, 38.3, [('¿Cuál fue?', B, 80), ('TE LO DIGO AL FINAL', GO, 130)]),
       (38.6, 45.2, [('Y no, no vino', B, 76), ('DE OTRA GALAXIA', GO, 136), ('nació con la Tierra, del mismo disco,', B, 54), ('hace 4.500 millones de años', B, 54)]),
       (45.4, 49.8, [('La respuesta:', B, 76), ('FUERON LAS DOS', GO, 146), ('el choque la tumbó y la atmósfera la frenó', B, 50)])]
def cta(o, d, t, al, tap=49.1, t2=50.6):
    """cierre: botón de seguir que se pulsa y compartir"""
    on = t >= tap; k = math.exp(-max(t - tap, 0) / .12) if on else 0
    bw, bh = 520 * (1 - .06 * k), 120 * (1 - .06 * k); x0, y0 = W / 2 - bw / 2, 1010 - bh / 2
    d.rounded_rectangle((x0, y0, x0 + bw, y0 + bh), int(bh / 2), fill=((60, 60, 70) if on else (255, 60, 80)) + (int(245 * al),))
    d.text((W / 2, 1012), 'SIGUIENDO' if on else '+ SEGUIR', font=Fo(A, 66), fill=(255, 255, 255, int(255 * al)), anchor='mm')
    if t > tap - .7:
        q = min(1, (t - tap + .7) / .6); e = emo('👆', 110); e2 = e.copy(); e2.putalpha(e2.getchannel('A').point(lambda v: int(v * al * min(1, q * 2) * (1 - sm(tap + .5, tap + .9, t)))))
        o.alpha_composite(e2, (int(W / 2 + 120 - 60 * eo(q)), int(1060 + 120 * (1 - eo(q)) - 20 * (k > .3))))
    if on and k > .02:
        rr = int(bw / 2 + 120 * (1 - k)); d.rounded_rectangle((W / 2 - rr, 1010 - bh / 2 - 60 * (1 - k), W / 2 + rr, 1010 + bh / 2 + 60 * (1 - k)), int(bh / 2 + 60 * (1 - k)), outline=(255, 255, 255, int(200 * k * al)), width=4)
    a2 = al * eo(min(1, max(0, (t - t2) / .4)))
    if a2 > 0:
        b_ = 1 + .12 * math.exp(-max(t - t2, 0) / .2) * math.cos((t - t2) * 20)
        e = emo('📤', int(84 * b_)); e2 = e.copy(); e2.putalpha(e2.getchannel('A').point(lambda v: int(v * a2))); o.alpha_composite(e2, (int(W / 2 - 300 - e.width / 2), int(1210 - e.height / 2)))
        d.text((W / 2 - 230, 1200), 'Compártelo con quien', font=Fo(N, 58), fill=(255, 255, 255, int(255 * a2)), anchor='lm', stroke_width=3, stroke_fill=(0, 0, 0, int(160 * a2)))
        d.text((W / 2 - 230, 1262), 'no sabía esto', font=Fo(A, 70), fill=GO + (int(255 * a2),), anchor='lm', stroke_width=4, stroke_fill=(0, 0, 0, int(160 * a2)))
def flecha_arco(d, cx, cy, rx, ry, a0, a1, col, al, w=7):
    """arco con punta (ángulos en grados de pantalla, de a0 a a1)"""
    pts = [(cx + rx * math.cos(math.radians(a)), cy + ry * math.sin(math.radians(a))) for a in np.linspace(a0, a1, 40)]
    for p0, p1 in zip(pts, pts[1:]): d.line((p0, p1), fill=col + (int(255 * al),), width=w)
    (x0, y0), (x1, y1) = pts[-2], pts[-1]; ang = math.atan2(y1 - y0, x1 - x0); s = w * 4.2
    d.polygon([(x1 + math.cos(ang) * s * .6, y1 + math.sin(ang) * s * .6), (x1 + math.cos(ang + 2.5) * s, y1 + math.sin(ang + 2.5) * s), (x1 + math.cos(ang - 2.5) * s, y1 + math.sin(ang - 2.5) * s)], fill=col + (int(255 * al),))
def brujula(d, cam, t, al):
    """marcas de rumbo sobre el horizonte: O donde sale el Sol"""
    if al <= 0: return
    V = vpos(t); c = (cam[:3] - S0) / K; n = (c - V) / np.linalg.norm(c - V); dist = np.linalg.norm(c - V); th = math.acos(RV / dist)
    s = sol_dir(c, t); h = s - (s @ n) * n; h /= np.linalg.norm(h); e = np.cross(n, h)
    for az, lab in [(-60, ''), (-45, 'SO'), (-30, ''), (-15, ''), (0, 'OESTE'), (15, ''), (30, ''), (45, 'NO'), (60, '')]:
        a = math.radians(az); dh = h * math.cos(a) + e * math.sin(a) * -1; P = V + RV * (n * math.cos(th) + dh * math.sin(th))
        x, y, z = proy(cam, wp(P))
        if z <= 0 or not (-50 < x < W + 50): continue
        big = lab != ''; L_ = 26 if big else 14
        d.line((x, y + 6, x, y + 6 + L_), fill=(255, 235, 200, int(220 * al)), width=3)
        if lab: d.text((x, y + 6 + L_ + 40), lab, font=Fo(CH, 40 if lab == 'OESTE' else 30), fill=((255, 200, 92) if lab == 'OESTE' else (235, 225, 210)) + (int(255 * al),), anchor='ms', stroke_width=3, stroke_fill=(0, 0, 0, int(150 * al)))
def barras(d, t):
    al = bump(15.6, 16.2, 21.4, 22.0, t)
    if al <= 0: return
    p = eo((t - 15.6) / 6.0) if t > 15.6 else 0; p = min(p, 1.); dias = 225 * p
    y0 = 1150; x0, x1 = 90, 990
    d.rounded_rectangle((60, y0 - 70, 1020, y0 + 380), 30, fill=(0, 0, 0, int(120 * al)))
    for k, (lab, tot, col) in enumerate([('1 AÑO · una vuelta al Sol', 225, AZ), ('1 DÍA · una vuelta sobre sí misma', 243, NJ)]):
        y = y0 + k * 135; fr = min(1, dias / tot)
        d.text((x0, y), lab, font=Fo(N, 44), fill=B + (int(255 * al),), anchor='ls', stroke_width=3, stroke_fill=(0, 0, 0, int(150 * al)))
        d.text((x1, y), f'{int(round(dias)) if dias < tot else tot} / {tot} días', font=Fo(CH, 38), fill=col + (int(255 * al),), anchor='rs', stroke_width=3, stroke_fill=(0, 0, 0, int(150 * al)))
        d.rounded_rectangle((x0, y + 18, x1, y + 48), 15, fill=(255, 255, 255, int(40 * al)))
        if fr > 0: d.rounded_rectangle((x0, y + 18, x0 + (x1 - x0) * fr, y + 48), 15, fill=col + (int(235 * al),))
    if p >= .999:
        k2 = min(1, (t - (15.6 + 6.0)) / .3) if t > 21.6 else 0
        if t > 21.2: d.text((W / 2, y0 + 330), '¡el año acabó y su día no!', font=Fo(A, 66), fill=GO + (int(255 * al),), anchor='ms', stroke_width=4, stroke_fill=(0, 0, 0, int(160 * al)))
@lru_cache(None)
def tarjeta(k):
    p = HERE + f'/build/vr_card{k}.png'
    if not os.path.exists(p):
        tt = (25.95, 32.4)[k]; cam = camara(tt); o_, _ = escena(tt); x = np.clip(G3.pelicula(o_, tt), 0, 1)
        xc, yc, _ = proy(cam, wp(VPOS0 if k == 0 else VPOS0)); s_ = 330
        x0 = int(np.clip(xc - s_ - (0 if k else 60), 0, W - 2 * s_)); y0 = int(np.clip(yc - s_ * 1.1, 0, H - int(2.2 * s_)))
        Image.fromarray((x[y0:y0 + int(2.2 * s_), x0:x0 + 2 * s_] * 255).astype(np.uint8)).save(p)
    im = Image.open(p).convert('RGBA').resize((400, 440), Image.LANCZOS); m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 399, 439), 34, fill=255); im.putalpha(m); return im
def textos(im, t, cam):
    o = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    for a, b, lin in CAP:
        if not a - .1 < t < b: continue
        al = min(1, eo((t - a) / .4)) * (1 - sm(b - .4, b, t)); y = 250 + (1 - al) * 26
        for s, c, z in lin:
            fn = A if z > 100 else N; z = int(min(z, z * 930 / Fo(fn, z).getlength(s)))
            d.text((72, y), s, font=Fo(fn, z), fill=c + (int(255 * al),), anchor='lt', stroke_width=5 if z > 100 else 4, stroke_fill=(0, 0, 0, int(150 * al))); y += int(z * 1.08)
    brujula(d, cam, t, bump(1.6, 2.6, 5.8, 6.6, t))
    for a0_, b0_, lab, col in ((25.5, 29.2, 'SOSPECHOSO 1', RJ), (29.6, 35.5, 'SOSPECHOSO 2', GO)):
        al = min(1, eo((t - a0_ - .15) / .35)) * (1 - sm(b0_ - .4, b0_, t)) if a0_ < t < b0_ else 0
        if al > 0:
            fn_ = Fo(CH, 34); wq = fn_.getlength(lab) + 44; xq = 72 - (1 - al) * 40
            d.rounded_rectangle((xq, 196, xq + wq, 240), 22, fill=col + (int(235 * al),)); d.text((xq + wq / 2, 219), lab, font=fn_, fill=(20, 14, 10, int(255 * al)), anchor='mm')
    # flechas de giro: la Tierra → , Venus ←
    al = bump(8.4, 9.0, 13.2, 13.8, t)
    if al > 0:
        for P, r, nom, col, sentido in [(wp(vpos(t)), RV, 'VENUS', NJ, -1), (wp(epos(t)), RE, 'LA TIERRA', AZ, 1)]:
            x, y, z = proy(cam, P); rp = cam[12] * r * K / z
            a0, a1 = (335, 205) if sentido > 0 else (205, 335)
            flecha_arco(d, x, y + rp * .05, rp * 1.18, rp * .42, a0 + 180, a1 + 180, col, al)
            d.text((x, y + rp * 1.0 + 70), nom, font=Fo(A, 58), fill=col + (int(255 * al),), anchor='ms', stroke_width=4, stroke_fill=(0, 0, 0, int(160 * al)))
            d.text((x, y + rp * 1.0 + 118), 'gira así' if sentido > 0 else 'al revés', font=Fo(N, 42), fill=B + (int(235 * al),), anchor='ms', stroke_width=3, stroke_fill=(0, 0, 0, int(160 * al)))
    barras(d, t)
    al = bump(30.2, 31.0, 35.0, 35.6, t)
    if al > 0:
        x, y, z = proy(cam, wp(VPOS0)); rp = cam[12] * RV * K / z
        for j, (ky, ry) in enumerate([(-.45, .16), (-.1, .30), (.25, .30), (.58, .16)]):
            rx = rp * math.sqrt(max(.05, 1 - ky * ky)) * 1.04; cy = y + ky * rp
            for m in range(5):
                ph = ((t * .55 + m / 5 + j * .13) % 1); a0 = 20 + ph * 140; a1 = a0 + 22
                flecha_arco(d, x, cy, rx, rp * ry, a0, a1, (90, 40, 10), al * math.sin(math.pi * ph) * .55, w=11); flecha_arco(d, x, cy, rx, rp * ry, a0, a1, (255, 150, 70), al * math.sin(math.pi * ph), w=6)
        d.text((W / 2, y + rp * 1.0 + 80), 'las nubes dan la vuelta en solo 4 días', font=Fo(N, 46), fill=(255, 235, 200, int(255 * al)), anchor='ms', stroke_width=3, stroke_fill=(0, 0, 0, int(160 * al)))
    # choque: flecha de giro antes (→) y después (←)
    al = bump(23.6, 24.2, 28.4, 29.0, t)
    if al > 0:
        x, y, z = proy(cam, wp(VPOS0)); rp = cam[12] * RV * K / z; after = t > 25.9
        a0, a1 = (155, 25) if not after else (25, 155)
        flecha_arco(d, x, y, rp * 1.16, rp * .38, a0, a1, RJ if after else AZ, al * (min(1, (t - 26.0) / .3) if after else (1 - sm(25.4, 25.7, t))) if True else al)
        d.text((W / 2, 1430), 'RECREACIÓN', font=Fo(CS, 30), fill=(235, 235, 235, int(170 * al)), anchor='ms')
    # sello de BULO
    al = bump(42.15, 42.4, 44.4, 44.8, t)
    if al > 0:
        sc = 1.25 - .25 * eo((t - 42.15) / .25); st = Image.new('RGBA', (760, 240), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
        sd.rounded_rectangle((10, 10, 750, 230), 26, outline=RJ + (255,), width=14); sd.text((380, 122), 'FALSO', font=Fo(A, 190), fill=RJ + (255,), anchor='mm')
        st = st.rotate(-12, expand=True, resample=Image.BICUBIC); st = st.resize((int(st.width * sc), int(st.height * sc)), Image.LANCZOS)
        st.putalpha(st.getchannel('A').point(lambda v: int(v * al * .92))); o.alpha_composite(st, (int(W / 2 - st.width / 2), int(1030 - st.height / 2)))
    al = 0
    if al > 0:
        d.text((W / 2, 1330), 'estrellas de GAIA-ENCÉLADO', font=Fo(CH, 40), fill=(255, 190, 120, int(255 * al)), anchor='ms', stroke_width=3, stroke_fill=(0, 0, 0, int(150 * al)))
        d.text((W / 2, 1380), 'una galaxia que se tragó la nuestra', font=Fo(N, 40), fill=(235, 235, 235, int(230 * al)), anchor='ms', stroke_width=3, stroke_fill=(0, 0, 0, int(150 * al)))
    t0c = 45.6 if t > 42 else 35.8; al = bump(35.8, 36.2, 38.0, 38.4, t) + bump(45.6, 46.0, 49.4, 49.8, t)
    if al > 0:   # las dos teorías: dos tarjetas con la escena de cada teoría
        for k, (lab, sub, col) in enumerate([('CHOQUE', 'sospechoso 1', RJ), ('ATMÓSFERA', 'sospechoso 2', GO)]):
            ak = min(1, eo((t - t0c - .18 * k) / .35)) * al; xk = 292 + k * 496; yk = 1000 + (1 - ak) * 60
            th_ = tarjeta(k); im2 = th_.copy(); im2.putalpha(im2.getchannel('A').point(lambda v: int(v * ak)))
            o.alpha_composite(im2, (int(xk - th_.width / 2), int(yk - th_.height / 2)))
            d.rounded_rectangle((xk - th_.width / 2, yk - th_.height / 2, xk + th_.width / 2, yk + th_.height / 2), 34, outline=col + (int(255 * ak),), width=6)
            d.text((xk, yk + th_.height / 2 + 78), lab, font=Fo(A, 74), fill=col + (int(255 * ak),), anchor='ms', stroke_width=4, stroke_fill=(0, 0, 0, int(170 * ak)))
            d.text((xk, yk + th_.height / 2 + 124), sub, font=Fo(N, 40), fill=B + (int(220 * ak),), anchor='ms', stroke_width=3, stroke_fill=(0, 0, 0, int(150 * ak)))
        av_ = min(1, eo((t - t0c - .35) / .3)) * al; zz = int(84 * (1 + .25 * math.exp(-max(t - t0c - .35, 0) / .15)))
        d.ellipse((W / 2 - 62, 1000 - 62, W / 2 + 62, 1000 + 62), fill=(12, 10, 16, int(230 * av_)), outline=B + (int(255 * av_),), width=4)
        d.text((W / 2, 1000), '+' if t > 42 else 'VS', font=Fo(A, int(zz * (1.3 if t > 42 else 1))), fill=B + (int(255 * av_),), anchor='mm')
    d.text((W / 2, 1560), 'Video creado con KometaSym.com', font=Fo(CS, 22), fill=(220, 220, 228, 85), anchor='ms')
    im.alpha_composite(o)
    CI.aplicar(im, t, CIERRE, T_CIERRE)
def cuadro(t):
    o, cam = escena(t); x = G3.pelicula(o, t)
    im = Image.fromarray((np.clip(x, 0, 1) * 255 + .5).astype(np.uint8)).convert('RGBA'); textos(im, t, cam)
    return np.asarray(im.convert('RGB'))

def audio():
    from scipy.signal import butter, sosfilt
    import wave
    sr = 48000; n = int(DUR * sr); r = np.random.default_rng(12); out = np.zeros((n, 2)); t = np.arange(n) / sr
    lp = lambda x, fc: sosfilt(butter(2, fc, 'low', fs=sr, output='sos'), x); bp = lambda x, lo, hi: sosfilt(butter(2, [lo, hi], 'band', fs=sr, output='sos'), x)
    def put(x, at, pan=0., g=1.):
        i = int(at * sr); Lx = min(len(x), n - i)
        if i >= 0 and Lx > 0: out[i:i + Lx, 0] += x[:Lx] * g * (1 - pan) ** .5; out[i:i + Lx, 1] += x[:Lx] * g * (1 + pan) ** .5
    def pop(f0=1100, f1=380, g=1.):
        Lq = int(.12 * sr); k = np.arange(Lq) / sr; ph = 2 * np.pi * np.cumsum(f1 + (f0 - f1) * np.exp(-k / .018)) / sr
        return (np.sin(ph) * np.exp(-k / .035) + bp(r.normal(size=Lq), 2000, 8000) * np.exp(-k / .003) * .6) * g
    def clic(g=1.):
        Lq = int(.05 * sr); k = np.arange(Lq) / sr; return bp(r.normal(size=Lq), 1800, 7000) * np.exp(-k / .0022) * 2.2 * g
    def ding(fq=1568, g=1.):
        Lq = int(1.4 * sr); k = np.arange(Lq) / sr
        return sum(np.sin(2 * np.pi * fq * m * k) * a_ * np.exp(-k / d) for m, a_, d in ((1, 1, .45), (2.76, .35, .18), (5.4, .15, .08))) * g * .5
    def whoosh(d=1.2, g=.3, lo=250, hi=2800):
        Lq = int(d * sr); k = np.arange(Lq) / sr; return bp(r.normal(size=Lq), lo, hi) * np.sin(np.pi * k / d) ** 2 * g
    env = np.clip(t / 2.5, 0, 1) * (1 - np.clip((t - DUR + 1.5) / 1.5, 0, 1))
    pad = sum(np.sin(2 * np.pi * fq * t + r.uniform(0, 6)) * (1 + .3 * np.sin(2 * np.pi * .07 * t + k)) for k, fq in enumerate([49, 73.4, 98, 146.8]))
    out += (pad * .05 * env + lp(r.normal(size=n), 110) * .3 * env)[:, None]
    # amanecer: brillo creciente
    Ls = int(6 * sr); k = np.arange(Ls) / sr; put(sum(np.sin(2 * np.pi * fq * k) for fq in (392, 587, 784)) * (k / 6) ** 2 * np.exp(-np.maximum(k - 5.4, 0) / .4) * .05, .5)
    for a, b, lin in CAP: put(clic(.8), a + .05)
    for a in (6.4, 13.9, 21.9, 29.2, 36.6, 42.4): put(whoosh(1.6, .32), a)
    put(pop(1200, 400, .9), 8.6); put(pop(900, 320, .9), 8.9)
    # barras: tic por cada 15 días y ding al completar el año
    last = -1
    for tt in np.arange(15.6, 21.7, 1 / 200):
        dd = int(225 * min(1, eo((tt - 15.6) / 6.0)) / 15)
        if dd != last: put(clic(.45), tt); last = dd
    put(ding(1568, .55), 21.6)
    # choque
    Lb = int(4 * sr); k = np.arange(Lb) / sr
    put((np.sin(2 * np.pi * (38 + 70 * np.exp(-k / .08)) * k) * 1.6 + lp(r.normal(size=Lb), 500) * 3.0) * np.exp(-k / .9), TIMP)
    put(whoosh(2.4, .45, 120, 1200), TIMP - 2.4)
    # viento de la superrotación
    Lw = int(7 * sr); k = np.arange(Lw) / sr; put(bp(r.normal(size=Lw), 200, 1600) * np.sin(np.pi * k / 7) ** 2 * (1 + .4 * np.sin(2 * np.pi * .6 * k)) * .45, 29.4)
    put(pop(1250, 420, .95), 35.8); put(pop(1000, 360, .95), 36.0)
    [put({'whoosh': whoosh(.8, .25), 'pop': pop(1200, 420, .8), 'clic': clic(1.2), 'ding': ding(1568, .5)}[k_], at_ - (.4 if k_ == 'whoosh' else 0)) for at_, k_ in CI.sonidos(CIERRE, T_CIERRE)]; put(pop(1250, 420, .95), 45.6); put(pop(1000, 360, .95), 45.8)
    Lz = int(.35 * sr); k = np.arange(Lz) / sr; put((np.sin(2 * np.pi * 70 * k) * 1.2 + bp(r.normal(size=Lz), 100, 800) * 2) * np.exp(-k / .12), 42.15)   # sello
    Lg = int(5 * sr); k = np.arange(Lg) / sr; put(sum(np.sin(2 * np.pi * fq * k + j) for j, fq in enumerate((523, 659, 784, 1046))) * np.sin(np.pi * k / 5) ** 2 * .05, 45.4)
    out = np.tanh(out / np.abs(out).max() * 1.5) / np.tanh(1.5) * .9
    # voz del narrador (ElevenLabs) con la música y efectos agachados debajo
    vz = np.zeros(n)
    for fn, at in (('l1', .4), ('l2', 7.5), ('l3', 15.4), ('m4', 21.9), ('m5', 29.4), ('m6', 36.0), ('m7', 38.5), ('m8', 45.4), ('n9s', 50.0)):
        with wave.open(HERE + f'/voz_venus/{fn}.wav') as w: x = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768.
        i = int(at * sr); vz[i:i + len(x)] += x[:n - i]
    vz = vz / (np.sqrt(np.mean(vz[np.abs(vz) > .02] ** 2)) + 1e-9) * .16
    ev = np.convolve((np.abs(vz) > .01).astype(float), np.ones(int(.25 * sr)) / int(.25 * sr), 'same'); ev = np.clip(ev * 3, 0, 1)
    out = out * (1 - .5 * ev)[:, None] + vz[:, None]
    out = np.tanh(out * 1.1) / np.tanh(1.1) * .92; out *= np.minimum(1, np.minimum(t / .05, (DUR - t) / .4))[:, None]
    with wave.open(HERE + '/build/vr_audio.wav', 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((out * 32767).astype(np.int16).tobytes())

if __name__ == '__main__':
    m = sys.argv[1]; os.makedirs('build', exist_ok=True)
    if m == 'prueba':
        for x in sys.argv[2:]: cv2.imwrite(f'build/vr_{float(x):05.2f}.jpg', cuadro(float(x))[..., ::-1], [1, 90]); print(x, flush=True)
    elif m == 'render':
        a, b, p, r = map(int, sys.argv[2:6]); os.makedirs('build/vr', exist_ok=True)
        for k in range(a, b)[r::p]:
            q = f'build/vr/{k:04d}.jpg'
            if not os.path.exists(q): cv2.imwrite(q + '.t.jpg', cuadro(k / FPS)[..., ::-1], [1, 95]); os.replace(q + '.t.jpg', q)
    elif m == 'audio': audio()
    elif m == 'montaje':
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', 'build/vr/%04d.jpg', '-i', 'build/vr_audio.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000',
                        '-c:v', 'libx264', '-preset', 'slow', '-crf', '19', '-maxrate', '6M', '-bufsize', '12M', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', 'out/YSTT_Venus_AlReves.mp4'], check=True)
