"""Fondos de «Este planeta huele a huevo podrido». python3 urano.py T [T…] (prueba) · python3 urano.py render ini fin
Geometría a escala: eje a 98°, anillos entre 1,64 y 2,00 radios. Nubes: recreación."""
import numpy as np, cv2, ctypes as C, sys, os, math, time
os.chdir(os.path.dirname(os.path.abspath(__file__)))
L = C.CDLL('./build/urano.so'); f = C.c_float
F32 = lambda x: np.ascontiguousarray(x, np.float32); fp = lambda a: a.ctypes.data_as(C.POINTER(C.c_float)); up = lambda a: a.ctypes.data_as(C.POINTER(C.c_uint8))
W, H, FPS, FIN = 1080, 1920, 30, 24.2
def ss(a, b, x): u = min(1, max(0, (x - a) / (b - a))); return u * u * (3 - 2 * u)
def camara(o, look, roll=0.):
    o, look = np.array(o, float), np.array(look, float); F = look - o; F /= np.linalg.norm(F); R = np.cross(F, [0, 1, 0]); R /= np.linalg.norm(R); U = np.cross(R, F)
    c, s = math.cos(roll), math.sin(roll); return F32(np.concatenate([o, F, R * c + U * s, U * c - R * s]))
def polo(g, az=.0):      # inclinación en pantalla: 0 = de pie, 98 = tumbado; az lo acerca a la cámara
    e = math.radians(g); return F32([math.sin(e) * math.cos(az), math.cos(e), math.sin(e) * math.sin(az)])
def escarcha():
    """mapa de escarcha: valor = momento (0..1) en que cada píxel se congela, de los bordes al centro"""
    r = np.random.default_rng(4); h, w = H // 2, W // 2; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); u, v = (xx - w / 2) / (w / 2), (yy - h / 2) / (h / 2)
    d = (np.abs(u) ** 3.2 + np.abs(v) ** 3.2) ** (1 / 3.2)
    from scipy.spatial import cKDTree                # cristales: celdas alargadas hacia el centro
    ang = np.arctan2(v, u); ra = np.hypot(u, v); q = np.stack([ang * 30, np.log(ra + .02) * 16], -1)
    g = sum(cv2.resize(r.random((6 * 2 ** k + 2, 4 * 2 ** k + 2)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) / 2 ** k for k in range(5)); q = q + (g[..., None] - g.mean()) * [5, 3.4]
    lo, hi = q.reshape(-1, 2).min(0), q.reshape(-1, 2).max(0); S = r.uniform(lo, hi, (int(np.prod(hi - lo) * .9), 2)); em = lambda m: np.stack([30 * np.cos(m[:, 0] / 30), 30 * np.sin(m[:, 0] / 30), m[:, 1]], -1)   # cilindro: sin costura
    D, I = cKDTree(em(S)).query(em(q.reshape(-1, 2)), k=2)
    e = (D[:, 1] - D[:, 0]).reshape(h, w).astype(np.float32); ce = r.random(len(S)).astype(np.float32)[I[:, 0]].reshape(h, w)
    cu = 1.42 - d + (g - g.mean()) * .22 + (ce - .5) * .16
    return cv2.resize(cu.astype(np.float32), (W, H)), cv2.resize(np.exp(-e * 7) * .75 + ce * .30, (W, H))[..., None]
ESC = None
def cuadro(t):
    global ESC
    o = np.zeros((H, W, 3), np.uint8)
    if t < 14.2:
        if t < 4.2:                                  # órbita: Urano llena la pantalla
            a = t / 4.2; ang = -.62 + .16 * a; d = 2.45 - .22 * a
            cam = camara([d * math.sin(ang), .50 - .10 * a, d * math.cos(ang)], [.42 - .10 * a, .50, 0], .22 - .10 * a); po = polo(98, .80); sol = [.75, .62, .55]; foco = 1500; ar = 1.; gan = 1.12
        else:                                        # se aleja: eje y anillos; luego gira la luz (un año = 84 nuestros)
            a = ss(4.2, 6.0, t); k = ss(9.0, 10.4, t); d = 4.6 + 1.75 * a + .75 * k
            g = 8 + 90 * ss(5.3, 7.0, t); po = polo(g, .55 + .42 * k); q = .12 * (t - 4.2) / 10
            cam = camara([d * math.sin(q), .75 - .3 * k, d * math.cos(q)], [0, .02, 0], 0); foco = 1500; ar = 1.; gan = 1.12
            anio = float(np.interp(t, [9.8, 13.9], [6, 78])); th = 2 * math.pi * anio / 84; P = np.array(po, float); P /= np.linalg.norm(P); e2 = np.cross(P, [0, 1, 0]); e2 /= np.linalg.norm(e2); e2 = -e2
            s1 = P * math.sin(th) + e2 * math.cos(th); s0 = np.array([.62, .45, .65]); kk = ss(9.0, 9.8, t); sol = s0 * (1 - kk) + s1 * kk
        L.espacio(up(o), W, H, fp(cam), fp(F32(po)), f(-t * .16), fp(F32(sol)), f(foco), f(gan), f(ar), 2); return o
    u = t - 14.2; w, h = W // 2, H // 2; p = np.zeros((h, w, 3), np.uint8)
    y = float(np.interp(u, [0, 4.2, 6.2, 7.6, 10], [6.2, 2.55, 1.35, -.2, -3.4])); z = -u * 2.3 - .10 * u * u
    pit = float(np.interp(u, [0, 3, 6, 10], [-.42, -.16, -.22, -.42])); ro = .06 * math.sin(u * .8) + .015 * math.sin(u * 5.1)
    cam = camara([.8 * math.sin(u * .35), y, z], [.8 * math.sin(u * .35) + .10, y + math.sin(pit), z - math.cos(pit)], ro)
    luz = float(np.interp(y, [-3.4, -.4, 1.5], [.10, .55, 1.])); L.nubes(up(p), w, h, fp(cam), fp(F32([.30, .34, -.9])), f(430), f(luz), f(.86), int(t * 30))
    o = cv2.resize(p, (W, H), interpolation=cv2.INTER_CUBIC); 
    if ESC is None: ESC = escarcha()
    g = float(np.interp(t, [17.0, 19.0, 24.2], [.30, .52, .86])); al = np.clip((g - ESC[0]) / .16, 0, 1)[..., None] ; cr = np.array([.80, .95, 1.]) * (.35 + .65 * luz)
    x = o.astype(np.float32) / 255; bl = cv2.GaussianBlur(x, (0, 0), 9); x = x * (1 - al * .8) + (bl * .72 + .13 * cr) * al * .8 + ESC[1] * al * cr * .42
    return np.uint8(np.clip(x, 0, 1) * 255)
if __name__ == '__main__':
    if sys.argv[1] == 'render':
        os.makedirs('build/u', exist_ok=True)
        for n in range(int(sys.argv[2]), int(sys.argv[3])):
            q = f'build/u/{n:04d}.jpg'
            if not os.path.exists(q): cv2.imwrite(q, cuadro(n / FPS)[..., ::-1], [1, 95])
    else:
        ims = []
        for x in sys.argv[1:]: a = time.time(); ims.append(cv2.resize(cuadro(float(x)), (432, 768), interpolation=cv2.INTER_AREA)); print(x, round(time.time() - a, 2), 's')
        cv2.imwrite('build/prueba.jpg', np.hstack(ims)[..., ::-1], [1, 92])
