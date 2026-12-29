"""Viaje al centro del Sol — reel 9:16, 52 s, sin voz (rótulos + sonido), serie «Sistema Solar».
python3 sol.py prueba T [T …]            -> build/p_T.jpg
python3 sol.py render ini fin paso resto -> build/f/NNNN.jpg
python3 sol.py audio                     -> build/audio.wav
Capas: espacio -> corona -> fotosfera (granulación, mancha) -> convección -> zona radiativa (fotón) -> núcleo (fusión) -> la luz sale."""
import numpy as np, cv2, sys, os, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from functools import lru_cache
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); os.makedirs('build', exist_ok=True)
W, H, FPS, DUR = 1080, 1920, 24, 52.0
RH = int(os.environ.get('RH', 1280)); RW = RH * 9 // 16
FD = HERE + '/../../assets/fonts/'
TEXD = '/tmp/claude-0/s/074450258894/scratchpad/tex/'
F32 = lambda a: np.ascontiguousarray(a, np.float32)
def sm(a, b, x): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
eo = lambda k: 1 - (1 - min(1, max(0, k))) ** 3
def ip(x, X, Y): return float(np.interp(x, X, Y))

# ---------------- tiempos (fronteras entre capas)
T_SUP, T_CONV, T_RAD, T_NUC, T_OUT = 13.6, 22.6, 30.2, 38.0, 45.4
def R_disco(T):   # radio del Sol en pantalla (en medias alturas): de lejos a la granulación gigante
    return math.exp(np.interp(T, [0, 5, 8.5, 11.5, T_SUP, 18, T_CONV], np.log([.60, .80, 2.2, 9, 40, 900, 9000])))
def prof_km(T):   # <0 altitud sobre la superficie, >0 profundidad
    if T < T_CONV: return -ip(T, [0, 4, 8, 11.5, T_SUP, 18, T_CONV], [9.0e5, 6.0e5, 2.6e5, 2.2e4, 0, 0, 0]) if T < T_SUP else ip(T, [T_SUP, T_CONV], [0, 900])
    return ip(T, [T_CONV, T_RAD, T_NUC, T_OUT - .6], [900, 2.0e5, 5.2e5, 6.96e5])

# ---------------- texturas procedurales (tileables)
@lru_cache(None)
def fbm(n=1024, beta=1.8, seed=1):
    r = np.random.default_rng(seed); k = np.fft.fftfreq(n)[:, None] ** 2 + np.fft.fftfreq(n)[None] ** 2; k[0, 0] = 1
    a = np.fft.ifft2(np.exp(2j * np.pi * r.random((n, n))) / k ** (beta / 2)).real; lo, hi = np.percentile(a, [1, 99]); return F32(np.clip((a - lo) / (hi - lo), 0, 1))
@lru_cache(None)
def granos(seed=3, n=1024, m=90):
    from scipy.spatial import cKDTree
    r = np.random.default_rng(seed); p = r.random((m, 2)) * n; P = np.concatenate([p + [dx * n, dy * n] for dx in (-1, 0, 1) for dy in (-1, 0, 1)])
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32); wy = (fbm(n, 2.4, seed + 3) - .5) * 70; wx = (fbm(n, 2.4, seed + 4) - .5) * 70
    d, _ = cKDTree(P).query(np.stack([(yy + wy).ravel() % n, (xx + wx).ravel() % n], 1), 2); d = d.reshape(n, n, 2)
    edge = np.clip((d[..., 1] - d[..., 0]) / (d[..., 1] + d[..., 0] + 1e-3) * 5, 0, 1) ** .7; cen = np.clip(1 - d[..., 0] / 75, 0, 1) ** .8
    g = edge * (.55 + .45 * cen) * (.75 + .5 * fbm(n, 1.4, seed + 7)); return F32(cv2.GaussianBlur(g, (0, 0), 1.2))
def samp(t, u, v):
    n = t.shape[0]; return cv2.remap(t, F32((u % 1) * n), F32((v % 1) * n), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
@lru_cache(None)
def sol_tex():
    im = cv2.imread(TEXD + '2k_sun.jpg')[..., ::-1].astype(np.float32) / 255; return F32(im ** 2.2)
@lru_cache(None)
def rejilla():
    yy, xx = np.mgrid[0:RH, 0:RW].astype(np.float32); X = (xx - RW / 2) / (RH / 2); Y = (yy - RH / 2) / (RH / 2)
    return X, Y, np.hypot(X, Y) + 1e-4, np.arctan2(Y, X)
@lru_cache(None)
def estrellas_img():
    r = np.random.default_rng(9); o = np.zeros((RH, RW), np.float32)
    for _ in range(900):
        x, y = r.integers(0, RW), r.integers(0, RH); o[y, x] += r.uniform(.2, 1) ** 3 * 2.5
    return cv2.GaussianBlur(o, (0, 0), .7)[..., None] * np.array([.9, .95, 1.1], np.float32)
def cmap(v, stops):
    xs = [a for a, _ in stops]; return np.stack([np.interp(v, xs, [c[k] for _, c in stops]) for k in range(3)], -1).astype(np.float32)

# ---------------- 1-3. espacio, corona y fotosfera: un solo descenso hacia el centro del disco
SPOT = (.010, -.004)
def superficie(T, X, Y, R):
    x, y = (X - cx_disco(T)) / R, (Y - cy_disco(T)) / R; r2 = x * x + y * y; ins = r2 < 1; z = np.sqrt(np.clip(1 - r2, 0, 1))
    lon = np.arctan2(x, z) + .035 * T + 1.3; lat = np.arcsin(np.clip(-y, -1, 1))
    st = sol_tex(); base = samp(st, lon / (2 * math.pi), .5 - lat / math.pi)
    lum = base.mean(2, keepdims=True); base = (lum * .6 + .4 * base.mean()) * 1.0
    hi = samp(fbm(1024, 1.25, 17), lon / (2 * math.pi) * 9 + T * .002, lat / math.pi * 4.5); hi2 = samp(fbm(1024, 1.1, 18), lon / (2 * math.pi) * 30, lat / math.pi * 15)
    base = base + ((hi - .5) * .55 + (hi2 - .5) * .35)[..., None] * float(1 - sm(30, 120, R))
    # granulación a dos escalas (cada una aparece cuando su tamaño en pantalla es visible) + hervor
    ev = T * .9; acc = np.zeros_like(x)
    for K, a0, a1, s in ((260, 3, 40, 3), (2600, 40, 900, 5), (26000, 900, 20000, 7)):
        w = float(sm(a0 * .5, a0 * 2, R) * (1 - sm(a1, a1 * 4, R)))
        if w <= 0: continue
        u = lon / (2 * math.pi) * K; v = lat / math.pi * K * .5; wa = samp(fbm(512, 2.2, s), u * .3 + ev * .02, v * .3) - .5
        g = samp(granos(s), u + wa * .08 * math.sin(ev * .7), v + wa * .08 * math.cos(ev * .6))
        acc += w * (g - .40) * 1.5
    fine = float(sm(2, 8, R))
    I = base * (1 + fine * 0) ; I = I[..., 0] * (1 - .25 * fine) + .25 * fine * .7 + acc * .55
    # mancha solar (umbra + penumbra con filamentos)
    dl, dt = (lon - SPOT[0] - 1.3 - .035 * T) * np.cos(lat), lat - SPOT[1]; ds = np.hypot(dl, dt) / .0045
    fil = .6 + .4 * samp(fbm(512, 1.2, 21), np.arctan2(dt, dl) / (2 * math.pi) * 8, ds * .02)
    I = I * (1 - .55 * sm(1.6, 1.0, ds) * fil) * (1 - .8 * sm(.75, .45, ds))
    mu = z; ld = (1 - .62 * (1 - mu) - .18 * (1 - mu) ** 2)
    col = cmap(np.clip(I * ld * 1.15, 0, 1.6), [(0, (.18, .02, 0)), (.4, (.75, .14, .01)), (.75, (1.7, .62, .10)), (1.05, (2.6, 1.45, .45)), (1.6, (3.6, 2.6, 1.4))])
    col *= (.75 + .25 * mu ** .4)[..., None]
    return col * ins[..., None], ins, r2
def cy_disco(T): return ip(T, [0, 5, 8.5], [.18, .12, 0]) if T < 30 else 0.
def cx_disco(T): return ip(T, [0, 5, 8.5], [-.58, -.46, 0]) if T < 30 else 0.
def corona(T, X, Y, R, r2):
    rr = np.sqrt(r2) + 1e-4; th = np.arctan2((Y - cy_disco(T)) / R, (X - cx_disco(T)) / R)
    s1 = samp(fbm(1024, 1.6, 11), th / (2 * math.pi) * 3, np.log(rr) * .08 - T * .004); s2 = samp(fbm(1024, 1.3, 12), th / (2 * math.pi) * 5, np.log(rr) * .05)
    st = (.25 + 1.6 * s1 ** 3 + .6 * s2 ** 4)
    out = (r2 >= 1) * (np.clip(rr - 1, 0, None) + .02) ** -1.1 * .011 * st
    glow = np.exp(-np.clip(rr - 1, 0, None) * 14) * .5 * (r2 >= 1)
    c = ((out + glow) * float(1 - .8 * sm(4, 14, R)))[..., None] * np.array([1.0, .82, .58], np.float32)
    if R < 4:   # borde en llamas (espículas) y una erupción que crece despacio
        k = float(1 - sm(2.5, 4, R)); fr = np.clip(rr - 1, 0, None) * R * 14
        n = samp(fbm(1024, 1.5, 13), th / (2 * math.pi) * 9, (rr - 1) * 3 - T * .06); n2 = samp(fbm(1024, 1.2, 16), th / (2 * math.pi) * 40, (rr - 1) * 9 - T * .2)
        fringe = np.exp(-fr * 2 / (.35 + 1.4 * n ** 2)) * (.45 + .9 * n2 ** 2) * .22 * (r2 >= 1)
        da = np.angle(np.exp(1j * (th + .22))); hh = .06 + .55 * float(sm(.3, 8, T)) if T < 30 else .10 + .12 * float(sm(33, 36.6, T)); dr = np.clip(rr - 1, 0, None)
        wa = samp(fbm(1024, 2.0, 15), da * 2 + T * .01, dr * 3 - T * .05) - .5
        msk = np.exp(-((da + wa * .12 + .25 * dr) / (.035 + .45 * dr)) ** 2) * sm(hh, hh * .4, dr) * (r2 >= 1)
        tx = samp(fbm(1024, 1.7, 14), da * 4 + wa * .4, dr * 5 - T * .09)
        c = c + ((fringe * 2.5 + msk * (.3 + tx ** 1.4) * 9) * k)[..., None] * np.array([2.6, .80, .14], np.float32)
    return c
PROM = [(-.35, .55, .22, 7), (2.55, .35, .14, 8), (1.25, .45, .18, 9)]
def protuberancias(T, R, X, Y):
    if R > 3.5: return 0
    o = np.zeros((RH, RW), np.float32); cy = cy_disco(T)
    for ang, h, wdt, s in PROM:
        r = np.random.default_rng(s); cx_, cy_ = RW / 2 + math.cos(ang) * R * RH / 2, RH / 2 + (cy - math.sin(ang) * R) * RH / 2
        for j in range(9):
            k = j / 8; hh = h * R * RH / 2 * (.75 + .3 * k) * (1 + .06 * math.sin(T * 1.1 + j)); ww = wdt * R * RH / 2 * (.7 + .5 * k)
            pts = [(cx_ + math.cos(ang) * hh * math.sin(math.pi * q) ** .8 - math.sin(ang) * ww * (q - .5) * 2, cy_ - math.sin(ang) * hh * math.sin(math.pi * q) ** .8 - math.cos(ang) * ww * (q - .5) * 2) for q in np.linspace(0, 1, 40)]
            cv2.polylines(o, [np.int32(pts)], False, float(.25 + .3 * r.random()), max(1, int(R * 6)), cv2.LINE_AA)
    n = samp(fbm(512, 1.6, 5), np.broadcast_to(np.arange(RW)[None] / 90 + T * .02, (RH, RW)), np.broadcast_to(np.arange(RH)[:, None] / 90, (RH, RW)))
    o = cv2.GaussianBlur(o * (.4 + n), (0, 0), 2.5 + R) * 1.4 + cv2.GaussianBlur(o, (0, 0), 10 + 3 * R) * .7
    return o[..., None] * np.array([2.6, .55, .45], np.float32) * float(1 - sm(2.2, 3.5, R))
def estelas(T, X, Y, rr, th, amp, sp=1.0, col=(1., .85, .6)):
    if amp <= 0: return 0
    z = .25 / rr; u = th / (2 * math.pi) * 9; v = z * .5 + T * sp
    s = samp(fbm(1024, 1.2, 31), u * 1.0, v * .05) ** 6 * 5 + samp(fbm(1024, 1.5, 32), u * .5, v * .03) ** 4 * 2
    return (s * amp * np.clip(rr * 1.6, 0, 1) ** 2)[..., None] * np.array(col, np.float32)
def exterior(T):
    X, Y, rr, th = rejilla(); R = R_disco(T)
    col, ins, r2 = superficie(T, X, Y, R)
    im = col + corona(T, X, Y, R, r2) + llamarada(T, R, cx_disco(T), cy_disco(T), -.22, 2.2) + llamarada(T, R, cx_disco(T), cy_disco(T), .55, 6.4) * .8
    im += estrellas_img() * (1 - ins[..., None]) * float(1 - sm(6, 9.5, T))
    im += estelas(T, X, Y, rr, th, float(sm(6, 9, T) * (1 - sm(12.5, 14.5, T))) * .30, .5)
    # plasma tenue de la cromosfera entre la cámara y la superficie (parallax)
    for k, sc in ((.0, 1.0), (.5, 1.7)):
        q = (T - 10.5) * .35 + k; zz = math.exp((q % 1) * 2.3); a = float(sm(10, 12, T) * (1 - sm(19, 21.5, T))) * math.sin(math.pi * (q % 1))
        if a > 0: im += (samp(fbm(1024, 1.7, 41 + int(q)), X / zz * sc * .4 + .3, Y / zz * sc * .4) ** 5 * 3.5 * a)[..., None] * np.array([2.2, .7, .15], np.float32)
    return im

# ---------------- 4. convección: túnel de plasma que hierve
def conveccion(T):
    X, Y, rr, th = rejilla(); t = T - T_CONV
    z = .32 / rr; u = th / (2 * math.pi) * 3 + t * .09 + z * .55; v = z * .35 - t * .55   # espiral: el plasma gira hacia el centro
    wa = samp(fbm(1024, 2.0, 51), u, v * .4) - .5
    a = samp(fbm(1024, 1.7, 52), u + wa * .35, v + wa * .5); col_ = samp(fbm(1024, 1.3, 53), u * 2 + wa * .2, v * .06) ** 3
    val = np.clip(a * 1.1 + col_ * .35 - .2, 0, 1.4)
    im = cmap(val, [(0, (.05, .005, 0)), (.35, (.45, .06, .005)), (.65, (1.3, .35, .03)), (.9, (2.4, 1.1, .25)), (1.4, (3.6, 2.2, .9))])
    fog = np.exp(-rr * 3.0)[..., None]; im = im * (1 - fog * .5) + fog * np.array([3.0, 1.5, .4], np.float32) * .5
    return im * np.clip(rr * 2.2, .35, 1)[..., None] ** .5
# ---------------- 5. zona radiativa: niebla brillantísima y el fotón que rebota
@lru_cache(None)
def camino_foton():
    r = np.random.default_rng(77); p = [np.array([0., 0.])]
    for _ in range(4000):
        q = p[-1] + r.normal(size=2) * .10; q = np.clip(q, [-.5, -.85], [.5, .85]); p.append(q)
    return np.array(p)
def radiativa(T):
    X, Y, rr, th = rejilla(); t = T - T_RAD
    z = .3 / rr; sh = np.sin(2 * math.pi * (z * 2.2 - t * .6)) ** 12 * .35
    n = samp(fbm(1024, 1.5, 61), th / (2 * math.pi) * 4 + z * .45 + t * .07, z * .2 - t * .12)
    sh = np.sin(2 * math.pi * (z * 2.2 - t * .6)) ** 10 * .9
    im = np.ones((RH, RW, 3), np.float32) * np.array([.95, .55, .20], np.float32) * (.35 + .9 * n ** 1.5 + sh)[..., None]
    im += np.exp(-rr * 2.4)[..., None] * np.array([1.0, .75, .4], np.float32)
    # fotón: un punto azul-blanco que rebota, con estela
    P = camino_foton(); k = int(t * 14) + 1; seg = P[max(0, k - 40):k + 1]
    o = np.zeros((RH, RW), np.float32)
    if len(seg) > 1:
        pts = np.int32(np.stack([seg[:, 0] * RH / 2 + RW / 2, seg[:, 1] * RH / 2 + RH / 2], 1))
        for j in range(1, len(pts)): cv2.line(o, tuple(pts[j - 1]), tuple(pts[j]), float(j / len(pts)) ** 1.5 * 1.2, max(2, RH // 213), cv2.LINE_AA)
        cv2.circle(o, tuple(pts[-1]), max(4, RH // 90), 5.0, -1, cv2.LINE_AA)
    o = o + cv2.GaussianBlur(o, (0, 0), 5) * 1.5 + cv2.GaussianBlur(o, (0, 0), 18) * 1.2
    al = float(sm(T_RAD + .6, T_RAD + 1.5, T) * (1 - sm(T_NUC - .8, T_NUC - .1, T)))
    return im * (1 - (np.clip(o, 0, 1) * al * .7)[..., None]) + (o * al)[..., None] * np.array([1.4, 2.6, 6.0], np.float32)
# ---------------- 6. núcleo: plasma blanco y fusiones
@lru_cache(None)
def fusiones():
    r = np.random.default_rng(88); return [(T_NUC + .5 + j * .22 + r.uniform(0, .15), r.uniform(-.45, .45), r.uniform(-.75, .75), r.uniform(0, math.pi)) for j in range(40)]
def nucleo(T):
    X, Y, rr, th = rejilla(); t = T - T_NUC
    z = .3 / rr; n = samp(fbm(1024, 1.6, 71), th / (2 * math.pi) * 3 + t * .10 + z * .5, z * .25 - t * .2); m = samp(fbm(1024, 2.2, 72), X * .5 + t * .01, Y * .5)
    im = cmap(n * .6 + m * .4, [(0, (.45, .24, .09)), (.5, (1.15, .80, .45)), (1, (1.9, 1.7, 1.45))])
    o = np.zeros((RH, RW), np.float32); rg = np.random.default_rng(int(T * FPS) // 3)
    P = np.random.default_rng(5).random((260, 2)) * [RW, RH]; V = np.random.default_rng(6).normal(size=(260, 2)) * 60
    for (x0, y0), (vx, vy) in zip(P, V):
        x, y = (x0 + vx * t + 9 * math.sin(t * 3 + x0)) % RW, (y0 + vy * t + 9 * math.cos(t * 2.6 + y0)) % RH; cv2.circle(o, (int(x), int(y)), 2, 1.0, -1, cv2.LINE_AA)
    o = cv2.GaussianBlur(o, (0, 0), 1.5)
    f = np.zeros((RH, RW), np.float32)
    for a, fx, fy, ang in fusiones():
        q = T - a
        if not -.25 < q < .9: continue
        cx, cy = int(RW / 2 + fx * RH / 2), int(RH / 2 + fy * RH / 2); d = 70
        if q < 0:   # dos protones que se acercan
            s = -q / .25 * d
            for sg in (-1, 1): cv2.circle(f, (int(cx + sg * s * math.cos(ang)), int(cy + sg * s * math.sin(ang))), 5, 2.5, -1, cv2.LINE_AA)
        else:
            e = math.exp(-q / .18); cv2.circle(f, (cx, cy), int(6 + 30 * e), 6 * e, -1, cv2.LINE_AA)
            cv2.circle(f, (cx, cy), int(10 + q * 260), 1.5 * math.exp(-q / .35), 2, cv2.LINE_AA)
            for sg in (-1, 1): cv2.line(f, (cx, cy), (int(cx + sg * 160 * e * math.cos(ang + 1.3)), int(cy + sg * 160 * e * math.sin(ang + 1.3))), 3 * e, 2, cv2.LINE_AA)
    f = f + cv2.GaussianBlur(f, (0, 0), 6) * 1.3 + cv2.GaussianBlur(f, (0, 0), 22) * 1.0
    return im + o[..., None] * np.array([.8, 1.2, 2.2], np.float32) + f[..., None] * np.array([2.6, 3.0, 4.2], np.float32)
# ---------------- 7. la luz sale: túnel inverso y el Sol de lejos
def tunel_fuera(q):
    X, Y, rr, th = rejilla(); z = .32 / rr; u = th / (2 * math.pi) * 3; v = z * .35 + q * 2.6
    wa = samp(fbm(1024, 2.0, 51), u, v * .4) - .5; a = samp(fbm(1024, 1.7, 52), u + wa * .35, v + wa * .5)
    blanco = float(1 - sm(0, 1.1, q)); val = np.clip(a * 1.1 - .15 + blanco * .5, 0, 1.4)
    im = cmap(val, [(0, (.10, .02, 0)), (.35, (.7, .16, .02)), (.65, (1.6, .55, .08)), (.9, (2.6, 1.4, .4)), (1.4, (3.4, 2.6, 1.6))])
    st = samp(fbm(1024, 1.2, 81), th / (2 * math.pi) * 12, z * .02 - q * 3.0) ** 5 * 6
    return im + (st * np.clip(rr * 2, 0, 1) ** 2)[..., None] * np.array([2.5, 2.0, 1.4], np.float32) + np.exp(-rr * 3)[..., None] * np.array([3, 2.2, 1.2], np.float32) * blanco
def R_salida(q): return math.exp(np.interp(q, [1.0, 1.6, 2.2, 2.8, 3.4, 4.6, 6.6], np.log([20000, 700, 30, 4, 1.3, .6, .48])))
def salida(T):
    X, Y, rr, th = rejilla(); q = T - T_OUT
    if q < 1.0: return tunel_fuera(q)
    R = R_salida(q); col, ins, r2 = superficie(30 + q, X, Y, R)
    im = col + corona(30 + q, X, Y, R, r2) + estrellas_img() * (1 - ins[..., None]) * float(sm(2.6, 3.6, q))
    im = im + llamarada(T, R, 0., 0., -.22, T_OUT + 3.6)
    if q < 1.7:   # el túnel se abre desde el centro hacia fuera: la superficie aparece debajo, sin corte
        k = float(sm(1.0, 1.65, q)); m = sm(-.1, .25, k * 1.9 - rr)[..., None]; im = tunel_fuera(q) * (1 - m) + im * m
    return im
def llamarada(T, R, cx, cy, ang, t0):
    """erupción en el borde: destello, onda de choque y plasma eyectado (en coordenadas de rejilla)"""
    q = T - t0
    if not -.05 < q < 4.5 or R > 4: return 0
    X, Y, rr, th = rejilla(); px, py = cx + R * math.cos(ang), cy + R * math.sin(ang)
    dx, dy = X - px, Y - py; d = np.hypot(dx, dy) + 1e-4; a_ = np.arctan2(dy, dx); fu = np.cos(a_ - ang)   # hacia fuera del Sol
    e = math.exp(-q / .35); fuera = np.clip(fu + .35, 0, 1.35)
    nucleo_ = np.exp(-d / (.012 + .02 * R * e)) * 5 * e
    onda = np.exp(-((d - q * R * .9) / (.02 + .05 * R * q)) ** 2) * 1.6 * math.exp(-q / 1.4) * fuera ** 2
    n = samp(fbm(1024, 1.8, 91), a_ / (2 * math.pi) * 6, d * 2 - q * .5)
    pluma = np.exp(-d / (.08 + .5 * R * max(q, 0) ** .7)) * np.clip(fu, 0, 1) ** 3 * (n ** 2) * 6 * math.exp(-q / 2.0) * float(sm(0, .3, q))
    return (nucleo_[..., None] * np.array([3.0, 2.0, 1.0], np.float32) + onda[..., None] * np.array([2.6, 1.5, .6], np.float32) + pluma[..., None] * np.array([3.2, 1.1, .2], np.float32)) * float(sm(-.05, .05, q))

# ---------------- efectos «de película»: escombros que pasan rozando la cámara y rayos magnéticos
def escombros(T, t0, t1, col, n=170, seed=7, vel=1.0):
    if not t0 - .3 < T < t1 + .3: return None
    al = float(sm(t0 - .3, t0 + .4, T) * (1 - sm(t1 - .4, t1 + .3, T))); r = np.random.default_rng(seed)
    o = np.zeros((RH, RW), np.float32); A = r.uniform(0, 2 * math.pi, n); ph = r.random(n); sp = r.uniform(.6, 1.4, n) * vel; sz = r.uniform(.5, 1.6, n)
    for a, p, v, z in zip(A, ph, sp, sz):
        q = (p + (T - t0) * v * .55) % 1.0; d = 1.0 - q * .97                         # profundidad: de lejos (1) a la cámara (~0)
        r0 = .06 / d; r1 = .06 / max(d - .022 * v, .02)                                 # estela con desenfoque de movimiento
        if r0 > 1.3: continue
        x0, y0 = RW / 2 + math.cos(a) * r0 * RH / 2, RH / 2 + math.sin(a) * r0 * RH / 2; x1, y1 = RW / 2 + math.cos(a) * min(r1, 1.6) * RH / 2, RH / 2 + math.sin(a) * min(r1, 1.6) * RH / 2
        b = min(1.0, q * 2.2) * (1.6 - d); w = max(1, int(z * (1 + 5 * (1 - d)) * RH / 640))
        cv2.line(o, (int(x0), int(y0)), (int(x1), int(y1)), b * .55, w, cv2.LINE_AA)
    o = o + cv2.GaussianBlur(o, (0, 0), RH / 300) * 1.2
    return o[..., None] * np.array(col, np.float32) * al
@lru_cache(None)
def rayo_pts(seed):
    r = np.random.default_rng(seed); a = r.uniform(0, 2 * math.pi); b = a + r.uniform(1.2, 2.6)
    p0 = np.array([math.cos(a), math.sin(a)]) * 1.3; p1 = np.array([math.cos(b), math.sin(b)]) * r.uniform(.2, .8)
    def parte(p, q, k, out):
        if k == 0: out.append((p, q)); return
        m = (p + q) / 2 + np.array([-(q - p)[1], (q - p)[0]]) * r.normal(0, .22); parte(p, m, k - 1, out); parte(m, q, k - 1, out)
        if k >= 3 and r.random() < .45: parte(m, m + (q - p) * .5 @ np.array([[math.cos(.6), -math.sin(.6)], [math.sin(.6), math.cos(.6)]]) * r.uniform(.4, .8), k - 2, out)
    out = []; parte(p0, p1, 6, out); return out
RAYOS = [(T_CONV + 1.6, 11), (T_CONV + 3.3, 12), (T_CONV + 5.1, 13), (T_CONV + 6.6, 14), (T_RAD + 2.0, 15), (T_RAD + 4.6, 16)]
def rayos(T):
    o = np.zeros((RH, RW), np.float32); on = False
    for a, sd in RAYOS:
        q = T - a
        if not 0 <= q < .32: continue
        on = True; fl = (1 if q < .05 else .55 if q < .1 else .9 if q < .14 else .3) * math.exp(-q / .2)
        for p, qq in rayo_pts(sd):
            P = lambda v: (int(RW / 2 + v[0] * RH / 2), int(RH / 2 + v[1] * RH / 2))
            cv2.line(o, P(p), P(qq), 3.0 * fl, max(2, RH // 300), cv2.LINE_AA)
    if not on: return None
    o = o + cv2.GaussianBlur(o, (0, 0), RH / 200) * 1.5 + cv2.GaussianBlur(o, (0, 0), RH / 40) * .8
    return o[..., None] * np.array([1.6, 1.0, 2.6], np.float32)
def escena(T):
    def capa(T):
        if T < T_CONV: return exterior(T)
        if T < T_RAD: return conveccion(T)
        if T < T_NUC: return radiativa(T)
        if T < T_OUT: return nucleo(T)
        return salida(T)
    im = capa(T)
    for b, d in ((T_CONV, .5), (T_RAD, .6), (T_NUC, .6), (T_OUT, .4)):
        if b - d < T < b: a = float(sm(b - d, b, T)); im = im * (1 - a) + capa(b + .001) * a
    for e in (escombros(T, T_CONV, T_RAD, (2.6, 1.1, .25), 70, 7), escombros(T, T_RAD, T_NUC, (2.2, 1.9, 1.5), 45, 8, .8),
              escombros(T, T_NUC, T_OUT, (3.0, 2.8, 2.6), 40, 9, 1.3), rayos(T)):
        if e is not None: im = im + e
    return im
FLASH = [(T_CONV, 1.0), (T_RAD, .7), (T_NUC, 1.2)]
def grade(im, T):
    h, w = im.shape[:2]
    ex = ip(T, [0, 8, T_SUP - 2.6, T_CONV - .5, T_CONV, T_RAD, T_RAD + 1, T_NUC, T_NUC + 1, T_OUT, T_OUT + 1.2, T_OUT + 2.4, T_OUT + 3.6, DUR], [1.0, .8, .62, .62, .9, .9, .8, .8, .7, .7, .42, .5, .9, 1.0])
    im = np.maximum(im, 0) * ex
    for a, p in FLASH:
        q = T - a
        if -.1 < q < 1.2: im = im + (math.exp(-max(q, 0) / .12) * 3 * p) * np.array([1.0, .9, .8], np.float32) * (q > 0)
    s4 = cv2.resize(im, (w // 4, h // 4), interpolation=cv2.INTER_AREA); b = np.minimum(np.maximum(s4 - .8, 0), 5)
    bl = sum(cv2.GaussianBlur(b, (0, 0), h / 4 * q) * g for q, g in ((.006, .30), (.025, .20), (.08, .14))); im = im + cv2.resize(bl, (w, h), interpolation=cv2.INTER_CUBIC)
    hb = np.minimum(np.maximum(s4 - 2.2, 0), 6); an = cv2.blur(cv2.blur(hb, (w // 5 | 1, 1)), (w // 9 | 1, 3)) * .9; im = im + cv2.resize(an, (w, h), interpolation=cv2.INTER_CUBIC) * np.array([.55, .75, 1.3], np.float32)
    # calor: el aire del casco tiembla
    hz = float(sm(5, 9, T) * (1 - sm(T_OUT + 1.4, T_OUT + 2, T)))
    if hz > 0:
        n = fbm(256, 2.0, 99); X, Y, _, _ = rejilla(); dx = (samp(n, X * .6, Y * .6 + T * .5) - .5) * 5 * hz; dy = (samp(n, X * .6 + .5, Y * .6 + T * .45) - .5) * 5 * hz
        xx, yy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)); im = cv2.remap(im, xx + dx, yy + dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    a, b_, c_, d, e = 2.51, .03, 2.43, .59, .14; x = im * .78; x = np.clip(x * (a * x + b_) / (x * (c_ * x + d) + e), 0, 1) ** (1 / 2.2)
    if not hasattr(grade, 'vg'):
        yy, xx = np.mgrid[0:h, 0:w]; grade.vg = (1 - .30 * np.clip(np.hypot((xx - w / 2) / w * 1.1, (yy - h / 2) / h) * 1.45 - .35, 0, 1) ** 1.5)[..., None].astype(np.float32)
        X = (xx - w / 2) / (w / 2); Y = (yy - h * .5) / (h / 2); e = np.sqrt((np.abs(X) / 1.10) ** 3.4 + (np.abs(Y) / 1.045) ** 3.4 + 1e-6)
        grade.vis = (1 - np.clip((e - .90) / .12, 0, 1) ** 1.3).astype(np.float32); grade.edge = (np.exp(-((e - .905) / .012) ** 2) * np.clip(.4 - Y * .5 - X * .5, 0, 1)).astype(np.float32)
    v = 1.0
    x = x * grade.vg; x = x * (1 - v * (1 - grade.vis))[..., None] + v * (grade.edge * .14)[..., None] * np.array([1., .85, .7], np.float32)
    x = x * (1 - .45 * float(sm(T_OUT + 5.4, DUR - .3, T)))
    return x

# ---------------- textos
A, N, CH, CS = 'BarlowCondensed-ExtraBold', 'BarlowCondensed-Bold', 'ChakraPetch-Bold', 'ChakraPetch-SemiBold'
Fo = lru_cache(None)(lambda n, s: ImageFont.truetype(FD + n + '.ttf', s))
G = (255, 200, 92); B = (255, 255, 255); RJ = (255, 120, 70); AZ = (150, 210, 255)
CAP = [(0, 3.0, [('Te lanzas', B, N, 100), ('AL SOL…', G, A, 170)]),
       (3.15, 6.7, [('VIAJE AL CENTRO', B, A, 130), ('DEL SOL', G, A, 190)]),
       (6.9, 10.4, [('La corona:', B, N, 92), ('1 MILLÓN °C', RJ, A, 150), ('y nadie sabe bien por qué', B, N, 86)]),
       (10.6, 13.4, [('Es más caliente', B, N, 92), ('que la superficie', G, A, 120), ('que tienes debajo', B, N, 90)]),
       (13.7, 17.2, [('La superficie:', B, N, 92), ('5.500 °C', RJ, A, 176), ('y burbujea', B, N, 90)]),
       (17.4, 20.9, [('Cada burbuja es', B, N, 92), ('del tamaño de', B, N, 92), ('UN PAÍS', G, A, 160)]),
       (23.0, 26.4, [('Debajo, el Sol', B, N, 92), ('HIERVE', G, A, 190), ('como una olla gigante', B, N, 88)]),
       (26.6, 29.9, [('El plasma sube,', B, N, 92), ('se enfría y vuelve', B, N, 92), ('A CAER', G, A, 150)]),
       (30.6, 34.0, [('Aquí la luz', B, N, 92), ('SE QUEDA ATRAPADA', G, A, 118), ('rebota y rebota…', B, N, 90)]),
       (34.2, 37.7, [('y tarda hasta', B, N, 92), ('170.000 AÑOS', G, A, 150), ('en salir de aquí', B, N, 90)]),
       (38.4, 41.6, [('EL NÚCLEO', G, A, 160), ('15 MILLONES °C', RJ, A, 128)]),
       (41.8, 45.2, [('Cada segundo convierte', B, N, 88), ('600 MILLONES', G, A, 150), ('de toneladas de hidrógeno', B, N, 86), ('en luz', G, A, 110)]),
       (46.0, 49.4, [('La luz que hoy', B, N, 94), ('TE DA EN LA CARA', G, A, 128), ('empezó su viaje ahí dentro', B, N, 86)]),
       (49.5, DUR + .1, [('SÍGUEME', G, A, 196)]),
       (49.9, DUR + .1, [('próximo viaje:', B, N, 96), ('EL FONDO DEL MAR', AZ, A, 124)])]
NC = len(CAP) - 2
YD = {NC: 1080, NC + 1: 1330}; YC, XI, XD = 330, 72, 790
@lru_cache(None)
def bloque(i):
    Lns = CAP[i][2]; Rr = []; Tt = []; tot = 0; xd = 940 if i >= NC else XD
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
    y, x = np.mgrid[0:H // 4, 0:W // 4]; m = np.exp(-((y * 4 - yc) / (h * .66 + 110)) ** 2 - ((x * 4 - 430) / 560) ** 4) * 135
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
# perfiles (modelo solar estándar; corona y fotosfera medidas)
_Z = [-2.4e6, -1e4, -2500, -2100, -500, 0, 900, 2e4, 2e5, 3.5e5, 5.2e5, 6e5, 6.96e5]
_TC = [1.5e6, 1.5e6, 1.0e6, 2e4, 4400, 5500, 9000, 1.5e5, 2.0e6, 4.5e6, 7e6, 1.1e7, 1.57e7]
_RHO = [1e-15, 1e-12, 1e-11, 1e-10, 3e-8, 2e-7, 3e-7, 1e-4, .2, 1.3, 20, 60, 150]
def capa_de(z): return 'CORONA' if z < -2100 else 'CROMOSFERA' if z < 0 else 'FOTOSFERA' if z < 600 else 'ZONA DE CONVECCIÓN' if z < 2e5 else 'ZONA RADIATIVA' if z < 5.2e5 else 'NÚCLEO'
def hud(im, T):
    on = float(sm(3.0, 3.8, T) * (1 - sm(T_OUT - .4, T_OUT + .2, T)))
    alarma(im, T)
    if on <= 0: return
    o = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o); X, Y = 72, 1350
    o.alpha_composite(sombra_hud(760, 420), (0, Y - 180))
    z = prof_km(T)
    if z < 0: lab, s, C = 'ALTITUD', es(-z) + ' km', AZ
    else: lab, s, C = 'PROFUNDIDAD', es(z) + ' km', (255, 170, 90) if z < 2e5 else (255, 225, 140) if z < 5.2e5 else (255, 255, 255)
    tc = math.exp(ip(z, _Z, [math.log(v) for v in _TC])); rho = math.exp(ip(z, _Z, [math.log(v) for v in _RHO]))
    ts = es(tc / 1e6, 1) + ' millones °C' if tc >= 1e6 else es(tc) + ' °C'
    ds = 'casi vacío' if rho < 1e-5 else es(rho, 4) + ' × agua' if rho < .01 else es(rho, 2) + ' × agua' if rho < 1 else es(rho, 1) + ' × agua' if rho < 10 else es(rho) + ' × agua'
    info = [('TEMPERATURA', ts), ('DENSIDAD', ds), ('CAPA', capa_de(z))]
    d.rectangle((X, Y - 120, X + 7, Y - 94), fill=C + (255,)); d.text((X + 20, Y - 91), lab, font=Fo(CS, 34), fill=C + (255,), anchor='ls')
    tag, tc_ = ('DATO MEDIDO', (120, 255, 160)) if z < 600 else ('MODELO', (255, 200, 92))
    fn = Fo(CS, 26); lw = fn.getlength(tag); xt = X + 20 + Fo(CS, 34).getlength(lab) + 18
    d.rounded_rectangle((xt, Y - 124, xt + lw + 26, Y - 86), 8, fill=(8, 10, 14, 170), outline=tc_ + (235,), width=2); d.text((xt + 13, Y - 96), tag, font=fn, fill=tc_ + (255,), anchor='ls')
    numero(d, s, X, Y + 8, Fo(CH, 108), (255, 255, 255))
    for j, (lb, v) in enumerate(info):
        yy = Y + 66 + j * 50; d.text((X, yy), lb, font=Fo(CS, 30), fill=(200, 210, 220, 230), anchor='ls', stroke_width=2, stroke_fill=(0, 0, 0, 140))
        d.text((X + 250, yy), v, font=Fo(CH, 38), fill=(RJ if j == 0 else (255, 255, 255)) + (255,), anchor='ls', stroke_width=2, stroke_fill=(0, 0, 0, 140))
    d.text((X, Y + 66 + len(info) * 50 + 4), 'Recreación 3D con Kometa Sym · tamaños no a escala', font=Fo(CS, 22), fill=(205, 200, 200, 175), anchor='ls')
    if T_RAD + 1 < T < T_NUC - .3:   # contador de rebotes del fotón
        k = (T - T_RAD - 1) / (T_NUC - T_RAD - 1.3); nb = 10 ** (1 + k * 21)
        txt = es(nb) if nb < 1e6 else es(nb / 1e6, 0) + ' millones' if nb < 1e12 else es(nb / 1e12, 0) + ' billones' if nb < 1e18 else es(nb / 1e18, 0) + ' trillones'
        d.text((X, Y - 170), 'REBOTES DEL FOTÓN', font=Fo(CS, 28), fill=(170, 215, 255, 240), anchor='ls', stroke_width=2, stroke_fill=(0, 0, 0, 150))
        d.text((X + 330, Y - 170), txt, font=Fo(CH, 36), fill=(255, 255, 255, 255), anchor='ls', stroke_width=2, stroke_fill=(0, 0, 0, 160))
    im.alpha_composite(fade(o, on)); panel(im, T, z)
def alarma(im, T):
    if not 6.6 < T < 11.6: return
    q = T - 6.6; k = (1 if int(q * 4) % 2 == 0 else .35) * float(1 - sm(4.4, 5.0, q))
    o = Image.new('RGBA', (640, 96), (0, 0, 0, 0)); d = ImageDraw.Draw(o); R_ = (255, 70, 55)
    d.rounded_rectangle((2, 2, 636, 92), 16, fill=(30, 6, 6, 190), outline=R_ + (255,), width=3)
    d.polygon([(30, 74), (58, 22), (86, 74)], outline=R_ + (255,), width=4); d.text((58, 66), '!', font=Fo(CH, 40), fill=R_ + (255,), anchor='ms')
    d.text((106, 62), 'TEMPERATURA CRÍTICA', font=Fo(CH, 40), fill=(255, 235, 230, 255), anchor='ls')
    im.alpha_composite(fade(o, k), (72, 150))
@lru_cache(None)
def corte_sol(R=112):
    n = 2 * R + 60; yy, xx = np.mgrid[0:n, 0:n].astype(np.float32); X = (xx - n / 2) / R; Y = (yy - n / 2) / R; r = np.sqrt(X * X + Y * Y)
    ang = np.degrees(np.arctan2(-Y, X)); cut = (ang > -95) & (ang < -5)
    stops = [(0, (1.0, 1.0, .95)), (.25, (1.0, .93, .62)), (.26, (1.0, .80, .38)), (.70, (1.0, .62, .22)), (.71, (.95, .40, .10)), (1.0, (.80, .22, .04))]
    col = np.zeros((n, n, 3), np.float32)
    for k in range(3): col[..., k] = np.interp(r, [a for a, b in stops], [b[k] for a, b in stops])
    gr = granos(3)[:n, :n]; col = np.where(cut[..., None], col * (1 - .25 * ((r > .71) * (1 - gr))[..., None]), col)
    zz = np.sqrt(np.clip(1 - r * r, 0, 1)); surf = np.array([1.0, .62, .18]) * (.55 + .45 * zz[..., None]) * (.8 + .4 * gr[..., None])
    img = np.where(cut[..., None], col, surf)
    for rb in (.25, .70): img *= (1 - .35 * np.exp(-((r - rb) / .008) ** 2) * cut)[..., None]
    a = np.clip((1.0 - r) * R + .5, 0, 1); rim = np.exp(-((r - 1.04) / .05) ** 2) * (r > 1)
    rgb = np.clip(img * a[..., None] + np.array([1, .7, .35]) * rim[..., None] * .7, 0, 1); al = np.clip(a + rim * .8, 0, 1)
    return Image.fromarray(np.dstack([rgb * 255, al * 255]).astype(np.uint8), 'RGBA'), n, R
def panel(im, T, z):
    on = float(sm(3.6, 4.4, T) * (1 - sm(T_OUT - .4, T_OUT + .2, T)))
    if on <= 0: return
    ci, n, R = corte_sol(); cx, cy = 920, 600; o = Image.new('RGBA', (W, H), (0, 0, 0, 0)); o.alpha_composite(ci, (cx - n // 2, cy - n // 2)); d = ImageDraw.Draw(o)
    th = math.radians(-50); rr = 1 + max(0, -z) / 6.96e5 * .9 if z < 0 else 1 - z / 6.96e5
    rr = min(rr, 1.55); px, py = cx + math.cos(th) * R * rr, cy - math.sin(th) * R * rr
    for rad, al_ in ((17, 50), (11, 110), (6, 255)): d.ellipse((px - rad, py - rad, px + rad, py + rad), fill=(255, 255, 255, al_) if rad == 6 else (255, 200, 92, al_))
    lab = capa_de(z); fn = Fo(CH, 30); lw = fn.getlength(lab)
    d.rounded_rectangle((cx - lw / 2 - 16, cy + R + 22, cx + lw / 2 + 16, cy + R + 70), 10, fill=(10, 12, 18, 170), outline=G + (210,), width=2)
    d.text((cx, cy + R + 58), lab, font=fn, fill=G + (255,), anchor='ms')
    im.alpha_composite(fade(o, on))

def cuadro(T):
    x = grade(escena(T), T)
    x = cv2.resize(x, (W, H), interpolation=cv2.INTER_LANCZOS4); x = x + (x - cv2.GaussianBlur(x, (0, 0), 1.6)) * .30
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
        i = int(at * sr); L = min(len(x), n - i)
        if L > 0: out[i:i + L] += st(x[:L], d)
    # espacio: zumbido grave; el Sol "ruge" cada vez más cerca
    out += ((np.sin(2 * np.pi * 38 * t) * .05 + lp(r.normal(size=n), 90) * 1.2) * env([(0, .7), (6, 1), (T_SUP, .5), (T_SUP + 1, 0)]))[:, None]
    ro = lp(r.normal(size=n), 220) * 6 + bp(r.normal(size=n), 250, 2600) * .55
    out += st(ro * env([(2, 0), (8, .35), (12.5, .9), (T_SUP, 1.0), (16, .55), (T_CONV, .5), (T_CONV + 1, .9), (T_RAD, .6), (T_RAD + 1, .25), (T_NUC, .2), (T_OUT, .3), (T_OUT + 1.4, .9), (T_OUT + 2, 0)]), 600)
    for j in range(30):   # chispas del viento solar contra el casco
        a = r.uniform(6, 13.5); Lc = int(r.integers(150, 700)); put(bp(r.normal(size=Lc), 2000, 9000) * np.exp(-np.arange(Lc) / (Lc / 6)) * r.uniform(.08, .3), a, int(r.integers(-400, 400)))
    for j in range(7):   # alarma de temperatura
        a = 6.65 + j * .6; L = int(.22 * sr); k = np.arange(L) / sr; fq = 1320 if j % 2 == 0 else 990
        put(np.sign(np.sin(2 * np.pi * fq * k)) * .09 * np.minimum(1, (L - np.arange(L)) / 400) * np.minimum(1, np.arange(L) / 200), a, 0)
    # fotosfera: burbujeo grave (granos que revientan)
    bub = np.zeros(n)
    for j in range(140):
        a = int(r.uniform(T_SUP, T_CONV) * sr); Lc = int(r.integers(3000, 9000)); f0 = r.uniform(50, 140); k = np.arange(Lc) / sr
        bub[a:a + Lc] += np.sin(2 * np.pi * f0 * (1 + 1.2 * k) * k) * np.exp(-k / .06) * r.uniform(.08, .25)
    out += st(bub, 900)
    # convección: hervor profundo, oleaje de plasma
    fl = lp(r.normal(size=n), 80) * 9 * (1 + .6 * np.sin(t * 1.1)); out += st(fl * env([(T_CONV, 0), (T_CONV + 1, .8), (T_RAD - .5, .8), (T_RAD + .3, 0)]), 2400)
    # zona radiativa: zumbido brillante, agudo y quieto + "ping" de cada rebote
    pad = (np.sin(2 * np.pi * 220 * t) + .5 * np.sin(2 * np.pi * 330 * t) + .25 * np.sin(2 * np.pi * 440.7 * t)) * .05 + bp(r.normal(size=n), 3000, 9000) * .2
    out += st(pad * env([(T_RAD, 0), (T_RAD + 1, 1), (T_NUC - .5, 1), (T_NUC + .3, 0)]), 300)
    for j in range(36):
        a = T_RAD + 1 + j * .19; L = int(.05 * sr); k = np.arange(L) / sr; put(np.sin(2 * np.pi * (1800 + 400 * r.random()) * k) * np.exp(-k / .012) * .12, a, int(r.integers(-300, 300)))
    # núcleo: dron enorme y estallidos de fusión
    dr = (np.sin(2 * np.pi * 33 * t) + .6 * np.sin(2 * np.pi * 49.5 * t) + .3 * np.sin(2 * np.pi * 66.2 * t)) * .4 + lp(r.normal(size=n), 60) * 4
    out += st(dr * env([(T_NUC, 0), (T_NUC + 1, .8), (T_OUT, .8), (T_OUT + .6, 0)]), 1800)
    for a, fx, fy, ang in fusiones():
        L = int(.5 * sr); k = np.arange(L) / sr; put((np.sin(2 * np.pi * (60 + 200 * np.exp(-k / .02)) * k) * 1.2 + bp(r.normal(size=L), 800, 6000) * .6) * np.exp(-k / .08) * .5, a, int(fx * 800))
    for a, p in FLASH:   # golpes en cada frontera
        L = int(3.0 * sr); k = np.arange(L) / sr; e = np.exp(-k / .5)
        put((np.sin(2 * np.pi * (30 + 70 * np.exp(-k / .06)) * k) * 2.0 + lp(r.normal(size=L), 300) * 5 + bp(r.normal(size=L), 1500, 8000) * np.exp(-k / .05) * 1.5) * e * p, a)
        Lw = int(1.2 * sr); kw = np.arange(Lw) / sr; put(bp(r.normal(size=Lw), 300, 4000) * (kw / 1.2) ** 3 * 1.4, a - 1.2, 500)
    for a, p in ((2.2, 1.0), (6.4, .8), (T_OUT + 3.6, .7)):   # erupciones: estallido grave + crepitar de plasma
        L = int(4.0 * sr); k = np.arange(L) / sr
        put((np.sin(2 * np.pi * (28 + 60 * np.exp(-k / .08)) * k) * 2.2 + lp(r.normal(size=L), 400) * 6 * np.exp(-k / .9) + bp(r.normal(size=L), 2000, 9000) * np.exp(-k / .6) * (1 + np.sin(2 * np.pi * 13 * k)) * .8) * np.exp(-k / 1.1) * p, a, 700)
    Lw = int(2.4 * sr); kw = np.arange(Lw) / sr; put(bp(r.normal(size=Lw), 200, 5000) * np.sin(np.pi * kw / 2.4) ** 2 * 2.2, T_OUT - .2, 400)   # subida hacia fuera
    for a, sd in RAYOS:   # rayos: chasquido eléctrico + trueno grave
        Lr = int(2.2 * sr); k = np.arange(Lr) / sr
        put(bp(r.normal(size=Lr), 2500, 10000) * np.exp(-k / .04) * 1.2 + lp(r.normal(size=Lr), 160) * 7 * np.exp(-k / .7) * np.minimum(1, k / .06), a, int(r.integers(-600, 600)))
    # salida: whoosh de luz y calma
    pd = (np.sin(2 * np.pi * 55 * t) + .5 * np.sin(2 * np.pi * 82.5 * t) + .3 * np.sin(2 * np.pi * 110 * t)) * env([(T_OUT + 1.2, 0), (T_OUT + 2.5, .12), (DUR, .06)]); out += pd[:, None]
    sys.path.insert(0, HERE + '/../comun'); from casco import Casco, campana; sys.path.pop(0)
    C = Casco(DUR, sr); C.respira([(.2, 1.0, 1.3), (8.8, .5, .6), (10.0, .5, .6), (11.3, .6, .7), (46.8, 1.2, 1.8)], lambda a: float(np.interp(a, [0, 8, 12, 20, 38, 45, 52], [1.0, 1.2, 1.3, 1.0, .9, 1.1, .9])))
    C.zumbido(lambda tt: np.interp(tt, [0, 12, 14, DUR], [1, 1, .6, .6]))
    C.latido(7.0, 13.0, .30, .25, .78); C.latido(T_NUC, T_OUT, .20, .30, .80)
    du = np.abs(C.mix).mean(1); du = np.convolve(du, np.ones(4800) / 4800, 'same'); du = np.clip(du / (np.percentile(du, 99) + 1e-9), 0, 1)
    out = out / (np.abs(out).max() + 1e-9) * .62 * (1 - .40 * du)[:, None] + C.mix
    out += campana(DUR, sr, 49.5)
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
