"""Por qué la Tierra es perfecta para la vida: bucle 3D de 54 s, 1080x1920, sin música.
Misma galaxia, Sol y planetas que el loop de giros (giro3d.py). La cámara sale de la Tierra a contraluz, enseña la zona habitable,
el agua, el eje y la Luna, el escudo magnético, la atmósfera, Júpiter el guardián, se aleja hasta la galaxia y vuelve:
«Eres afortunado de estar vivo». El empalme se esconde en el primer plano de la Tierra (fundido de 1,2 s).
python3 vida.py T [T …]                  -> build/v_T.jpg
python3 vida.py render ini fin paso resto -> build/v/NNNN.jpg"""
import numpy as np, cv2, sys, os, math
from PIL import Image, ImageDraw, ImageFilter
from functools import lru_cache
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
import giro3d as G3
G0, L, fp, f, F32 = G3.G0, G3.L, G3.fp, G3.f, G3.F32
W, H, FPS = 1080, 1920, 30
D, XF = 54.0, 1.2
TAU = 2 * math.pi; ss = G3.ss; K = G3.K; S0 = G3.S0; RSOL = G3.RSOL; PL = G3.PL
A, N, CH, CS, Fo, GO, B = G3.A, G3.N, G3.CH, G3.CS, G3.Fo, G3.GO, G3.B
VE, AZ, RJ = (120, 235, 140), (120, 200, 255), (255, 120, 70)
AÑO = 400.0                     # órbitas casi quietas: aquí lo que importa son las cosas, no el año
def ang(i, t): return TAU * (PL[i][7] + t / AÑO / PL[i][4])
def ppos(i, t): a = ang(i, t); r = PL[i][2]; return np.array([r * math.cos(a), r * math.sin(a), 0.])
eje = G3.eje
def giro(i, t): return -(t / 9.0) * (23.93 / abs(PL[i][5])) + (2.35 if i == 2 else 0)
RT = PL[2][3]                   # radio de la Tierra en la escena
def luna(t):
    P = ppos(2, t); a = 2.2 + t * .05; return P + np.array([math.cos(a), math.sin(a), .12]) * RT * 4.2
RL = RT * .27

# ---------------- cámara: llaves (tiempo, pose)
def base(t):
    P = ppos(2, t); u = P / np.linalg.norm(P); tg = np.array([-u[1], u[0], 0.]); z = np.array([0, 0, 1.]); return P, u, tg, z
def pose(k, t):
    P, u, tg, z = base(t)
    if k == 'tierra':                                    # a contraluz: el Sol asoma detrás del borde
        d = RT * 4.3; c = P + d * (u * math.cos(.50) - tg * math.sin(.50)) + z * d * .10
        return c, P - u * RT * .9 + z * RT * .35, 1.0
    if k == 'zona': return np.array([.6, -13.5, 16.5]), np.array([.6, 1.4, -.6]), 1.0
    if k == 'agua': c = P - u * RT * 3.4 + tg * RT * .6 + z * RT * .5; return c, P + z * RT * .25, 1.0
    if k == 'luna': c = P + (-u * .55 + tg * .85) * RT * 6.8 + z * RT * 1.6; return c, P * .62 + luna(t) * .38 + z * RT * .9, 1.0
    if k == 'escudo': c = P + tg * RT * 17 + z * RT * 4 - u * RT * 2; return c, P - u * RT * 2.2 + z * RT * 1.9, 1.0
    if k == 'atm': c = P + (-u * .80 + z * .62) * RT * 1.13 + tg * RT * .05; return c, P + (-u * .2 + z * 1.15) * RT * 1.0 + tg * RT * .9, 1.0
    if k == 'jupiter':
        J = ppos(4, t); uj = J / np.linalg.norm(J); tj = np.array([-uj[1], uj[0], 0.]); RJ_ = PL[4][3]
        return J + (-uj * .55 + tj * .9) * RJ_ * 9 + z * RJ_ * 2.4, J + tj * RJ_ * 1.8 + z * RJ_ * .9, 1.0
    if k == 'galaxia':                                   # muy lejos, encima del disco de la galaxia
        pw = np.array([5.0, -11.0, 15.0]); lw = np.array([4.4, -.2, 0.]); return (pw - S0) / K, (lw - S0) / K, 1.0
KEYS = [(0, 'tierra'), (3.2, 'tierra'), (5.6, 'zona'), (11.0, 'zona'), (13.0, 'agua'), (17.2, 'agua'), (19.4, 'luna'), (24.6, 'luna'),
        (26.8, 'escudo'), (31.6, 'escudo'), (33.6, 'atm'), (37.6, 'atm'), (39.8, 'jupiter'), (44.2, 'jupiter'), (46.6, 'galaxia'),
        (49.0, 'galaxia'), (51.8, 'tierra'), (D + XF + .1, 'tierra')]
def camara(t):
    t = max(0., t); j = max(n for n in range(len(KEYS)) if KEYS[n][0] <= t) if t < KEYS[-1][0] else len(KEYS) - 2
    (t0, k0), (t1, k1) = KEYS[j], KEYS[min(j + 1, len(KEYS) - 1)]
    a = ss(t0, t1, t) if t1 > t0 else 0.
    c0, l0, _ = pose(k0, t); c1, l1, _ = pose(k1, t)
    if k0 != k1:
        n0, n1 = np.linalg.norm(c0 - l0), np.linalg.norm(c1 - l1); look = l0 * (1 - a) + l1 * a
        dirv = (c0 - l0) / n0 * (1 - a) + (c1 - l1) / n1 * a; dirv /= np.linalg.norm(dirv)
        dist = math.exp(math.log(n0) * (1 - a) + math.log(n1) * a) * (1 + .6 * math.sin(math.pi * a) * (np.linalg.norm(l1 - l0) > 2))
        c = look + dirv * dist
    else: c, look = c0, l0
    fw = look - c; fw /= np.linalg.norm(fw); R = np.cross(fw, [0, 0, 1]); R /= np.linalg.norm(R); U = np.cross(R, fw)
    rl = .04 * math.sin(TAU * t / D); R, U = R * math.cos(rl) + U * math.sin(rl), U * math.cos(rl) - R * math.sin(rl)
    return F32(np.concatenate([S0 + c * K, R, U, fw, [W * 1.25, W * .5, H * .53]]))
def proy(cam, P): return G3.proy(cam, P)

# ---------------- texturas extra: Luna y luces de las ciudades
@lru_cache(None)
def tx_extra():
    T = G0.TEX
    m = cv2.imread(T + '2k_moon.jpg').astype(np.float32) / 255; m = F32(cv2.resize(m, (2048, 1024))[..., ::-1] ** 2.2)
    n = cv2.imread(T + '2k_earth_nightmap.jpg').astype(np.float32) / 255; n = F32(cv2.resize(n, (2048, 1024))[..., ::-1] ** 2.0)
    return m, n

def lineas(o, cam, pts, col, E, wmin=2.2, luz=1.0):
    """pts: (n,5) en escena: x y z alfa ancho"""
    p = pts.copy(); p[:, :3] = S0 + p[:, :3] * K; p[:, 4] *= K
    L.estela(fp(o), W, H, fp(cam), fp(F32(p)), len(p), fp(F32(col)), fp(E), len(E), f(wmin), f(luz))

MAPA = False
def escena(t):
    global MAPA
    G0.init()
    if not MAPA: L.mapa(6000000); MAPA = True
    cam = camara(t); o = np.zeros((H, W, 3), np.float32)
    k = .5; w, h = int(W * k), int(H * k); v = np.zeros((h, w, 3), np.float32)
    L.volumen(fp(v), w, h, f(k), fp(cam), f(.30), f(1.0), 90); v = cv2.GaussianBlur(v, (0, 0), .8); o += cv2.resize(v, (W, H), interpolation=cv2.INTER_CUBIC).clip(0) * 1.2
    L.estrellas(fp(o), W, H, fp(cam), f(.9), f(1.4), f(.05))
    sw = S0; P = [S0 + ppos(i, t) * K for i in range(8)]; ML = S0 + luna(t) * K
    E = F32([(*sw, RSOL * K)] + [(*P[i], PL[i][3] * K) for i in range(8)] + [(*ML, RL * K)])
    # órbitas tenues
    for i in range(8):
        r = PL[i][2]; th = ang(i, t) - np.linspace(0, TAU, 900)
        pts = np.stack([np.cos(th) * r, np.sin(th) * r, 0 * th, np.full(900, .20), np.full(900, .03)], 1)
        lineas(o, cam, pts, G3.COL[i], E, 2.2, .75)
    # zona habitable: anillo verde
    a = ss(4.2, 5.4, t) * (1 - ss(11.2, 12.6, t))
    if a > 0:
        th = np.linspace(0, TAU, 1400)
        for rr, al, wd in ((5.6, .30, 1.25), (5.6, .45, .35), (4.98, .8, .05), (6.22, .8, .05)):
            pts = np.stack([np.cos(th) * rr, np.sin(th) * rr, 0 * th, np.full(1400, al * a), np.full(1400, wd)], 1); lineas(o, cam, pts, (.25, 1.3, .45), E, 2.5, 1.1)
    zs = proy(cam, sw)[2]
    def pinta(i):
        p = PL[i]; ring = i in (5, 6); tx = G0.TX[p[1]]; an = (G0.TX['anillo'] if i == 5 else G0.TX['anillo_u']) if ring else None
        r0, r1 = (1.24, 2.30) if i == 5 else (1.36, 1.56)
        L.planeta(fp(o), W, H, fp(cam), fp(F32(P[i])), f(p[3] * K), fp(F32(eje(i))), f(giro(i, t)), fp(tx), tx.shape[1], tx.shape[0], fp(F32(sw)),
                  fp(an) if ring else None, len(an) if ring else 0, f(r0), f(r1), fp(F32(p[8]) * (1.6 if i == 2 else 1)), f(1.0))
        if i == 2:     # luces de las ciudades en el lado de noche: misma Tierra iluminada desde el lado contrario
            _, nt = tx_extra(); nb = np.zeros_like(o); anti = 2 * P[2] - sw
            L.planeta(fp(nb), W, H, fp(cam), fp(F32(P[2])), f(p[3] * K * .999), fp(F32(eje(2))), f(giro(2, t)), fp(nt), nt.shape[1], nt.shape[0], fp(F32(anti)),
                      None, 0, f(0), f(0), fp(F32((0, 0, 0))), f(1.0))
            o[:] += nb * np.array([2.6, 1.9, 1.1], np.float32) * 1.4
    def pinta_luna():
        m, _ = tx_extra()
        L.planeta(fp(o), W, H, fp(cam), fp(F32(ML)), f(RL * K), fp(F32((0, 0, 1))), f(t * .02), fp(m), m.shape[1], m.shape[0], fp(F32(sw)), None, 0, f(0), f(0), fp(F32((0, 0, 0))), f(1.0))
    cuerpos = [(proy(cam, P[i])[2], i) for i in range(8)] + [(proy(cam, ML)[2], 'L')]
    cuerpos.sort(key=lambda x: -x[0])
    for z, i in cuerpos:
        if z > zs and z > 1e-6: pinta_luna() if i == 'L' else pinta(i)
    L.sol(fp(o), W, H, fp(cam), f(sw[0]), f(sw[1]), f(sw[2]), f(RSOL * K), f(t * .6), f(1.0))
    for z, i in cuerpos:
        if 1e-6 < z <= zs: pinta_luna() if i == 'L' else pinta(i)
    extras(o, cam, t, E)
    return o, cam

def extras(o, cam, t, E):
    Pt, u, tg, z = base(t)
    # eje de la Tierra (23,4°)
    a = ss(19.0, 19.8, t) * (1 - ss(25.0, 25.8, t))
    if a > 0:
        e = eje(2); n = 120; s = np.linspace(-1.9, 1.9, n)
        pts = np.concatenate([(Pt + e[None] * s[:, None] * RT), np.full((n, 1), .9 * a), np.full((n, 1), RT * .02)], 1); lineas(o, cam, pts, (1.4, 1.4, 1.5), E, 2.4, 1.2)
    # escudo magnético: líneas de campo (comprimidas hacia el Sol, estiradas en la cola) y viento solar que las rodea
    a = ss(25.6, 26.8, t) * (1 - ss(31.8, 33.0, t))
    if a > 0:
        e = eje(2); sunw = -u
        for Lk in (2.2, 3.2, 4.6, 6.4):
            for az in np.linspace(0, TAU, 8, endpoint=False):
                h_ = np.cross(e, [0, 0, 1.]) if abs(e[2]) < .99 else np.array([1., 0, 0]); h_ /= np.linalg.norm(h_)
                hv = h_ * math.cos(az) + np.cross(e, h_) * math.sin(az)
                lat = np.linspace(-1.35, 1.35, 160); r = Lk * np.cos(lat) ** 2
                pp = (np.cos(lat)[:, None] * hv[None] + np.sin(lat)[:, None] * e[None]) * r[:, None]
                dp = pp @ sunw; sq = np.where(dp > 0, .62, 1 + .55 * np.clip(-dp / Lk, 0, 2)); pp = pp - sunw[None] * dp[:, None] + sunw[None] * (dp * sq)[:, None]
                ok = r > 1.02
                pts = np.concatenate([Pt + pp * RT, (np.full((160, 1), .55) * a * ok[:, None]), np.full((160, 1), RT * .025)], 1)
                lineas(o, cam, pts, (.35, .75, 1.6), E, 2.0, 1.0)
        rng = np.random.default_rng(3); Rb = RT * 7.5
        for k in range(90):
            b = rng.uniform(-1, 1, 2) * RT * 16; sp = rng.uniform(.6, 1.0); ph = rng.random()
            x0 = ((t * sp * .55 + ph) % 1) * 2 - 1      # -1 (lado del Sol) .. 1 (cola)
            xs = (x0 - np.linspace(0, .22, 24)) * RT * 30
            rb = np.hypot(*b); bn = b / (rb + 1e-9)
            lat_ = np.sqrt(rb ** 2 + Rb ** 2 * (1 / (1 + np.exp(xs / (RT * 2.2)))) * 0 + Rb ** 2 * np.clip(1 - np.maximum(-xs, 0) / (RT * 14), 0, 1) ** 2 * (rb < Rb * 1.6))
            lat_ = np.maximum(lat_, rb)
            perp1 = np.cross(sunw, z); perp1 /= np.linalg.norm(perp1); perp2 = np.cross(sunw, perp1)
            pts3 = Pt - sunw[None] * xs[:, None] + (perp1[None] * bn[0] + perp2[None] * bn[1]) * lat_[:, None]
            al = np.linspace(1, 0, 24) * .9 * a * (1 - abs(x0) ** 4)
            pts = np.concatenate([pts3, al[:, None], np.full((24, 1), RT * .05)], 1); lineas(o, cam, pts, (1.6, 1.05, .45), E, 2.0, 1.1)
    # Júpiter desvía asteroides: trayectorias curvas que pasan cerca y salen despedidas
    a = ss(40.0, 41.0, t) * (1 - ss(44.4, 45.4, t))
    if a > 0:
        J = ppos(4, t); RJ_ = PL[4][3]; zz = np.array([0, 0, 1.]); uj = J / np.linalg.norm(J); tj = np.array([-uj[1], uj[0], 0.])
        rng = np.random.default_rng(11)
        for k in range(7):
            q = rng.uniform(2.2, 4.5) * RJ_; e_ = rng.uniform(1.3, 2.2); rot = rng.uniform(0, TAU); t0 = 40.2 + k * .55
            nu_max = math.acos(-1 / e_) * .97
            s_ = (t - t0) / 2.6; nh = np.clip(-nu_max + 2 * nu_max * s_, -nu_max, nu_max); nus = np.linspace(nh - .9, nh, 60); nus = np.clip(nus, -nu_max, nu_max)
            rr = q * (1 + e_) / (1 + e_ * np.cos(nus)); ax1 = uj * math.cos(rot) + zz * math.sin(rot) * .45; ax1 /= np.linalg.norm(ax1); ax2 = np.cross(zz * .9 + uj * .1, ax1); ax2 /= np.linalg.norm(ax2)
            pts3 = J + (np.cos(nus)[:, None] * ax1 + np.sin(nus)[:, None] * ax2) * rr[:, None]
            al = np.linspace(0, 1, 60) ** 1.5 * a * (0 < s_ < 1.05) * 1.6
            pts = np.concatenate([pts3, al[:, None], np.full((60, 1), RJ_ * .05)], 1); lineas(o, cam, pts, (2.2, 1.5, .9), E, 3.0, 1.6)

def pelicula(o, t): return G3.pelicula(o, t)

# ---------------- textos
capa, fade = G3.capa, G3.fade
@lru_cache(None)
def titulo(): return capa([('POR QUÉ', B, A, 120), ('LA TIERRA', GO, A, 168), ('ES PERFECTA PARA LA VIDA', B, A, 92)], 280)
FACT = [(5.9, 11.0, '1', 'A LA DISTANCIA JUSTA', VE, ['ni muy cerca ni muy lejos del Sol:', 'el agua no hierve ni se congela']),
        (13.2, 17.6, '2', 'AGUA LÍQUIDA', AZ, ['cubre el 71 % del planeta', 'y es donde empezó la vida']),
        (19.6, 25.0, '3', 'INCLINADA 23,4°', GO, ['por eso hay estaciones…', 'y la Luna la mantiene estable']),
        (27.0, 31.8, '4', 'UN ESCUDO INVISIBLE', AZ, ['su campo magnético desvía', 'el viento solar que nos arrasaría']),
        (33.8, 38.0, '5', 'UNA ATMÓSFERA FINÍSIMA', (150, 205, 255), ['nos da oxígeno', 'y frena la radiación del Sol']),
        (40.0, 44.6, '6', 'JÚPITER, EL GUARDIÁN', (255, 200, 140), ['su gravedad desvía', 'muchos asteroides lejos de nosotros'])]
@lru_cache(None)
def ficha(i):
    a, b, n, h, c, ls = FACT[i]; hz = min(132, int(132 * 820 / Fo(A, 132).getlength(h)))
    return capa([(n + ' de 6', B, CH, 50), ('', B, N, 34), (h, c, A, hz), ('', B, N, 12), (ls[0], B, N, 64), (ls[1], B, N, 64)], 250)
@lru_cache(None)
def univ(): return capa([('Y en todo el universo', B, N, 84), ('observable…', B, N, 84), ('', B, N, 20), ('aún no hemos encontrado', GO, A, 96), ('vida en ningún otro sitio', GO, A, 96)], 250)
@lru_cache(None)
def suerte(): return capa([('Eres', B, A, 130), ('AFORTUNADO', GO, A, 178), ('de estar vivo', B, A, 130)], 1120)
@lru_cache(None)
def cta(): return capa([('SÍGUENOS', GO, A, 170), ('para más vídeos así', B, N, 90)], 1210)
@lru_cache(None)
def pie(): return capa([('Recreación 3D con Kometa Sym · tamaños y distancias no a escala', (210, 210, 220), CS, 24)], 1560)
@lru_cache(None)
def etiqueta(s, c, z=46):
    fn = Fo(A, z); l = int(fn.getlength(s)); im = Image.new('RGBA', (l + 40, z + 30), (0, 0, 0, 0)); m = Image.new('L', im.size, 0)
    ImageDraw.Draw(m).text((20, 12), s, font=fn, fill=255, stroke_width=5); sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); sh.putalpha(m.filter(ImageFilter.GaussianBlur(6))); im.alpha_composite(sh)
    ImageDraw.Draw(im).text((20, 12), s, font=fn, fill=c + (255,)); return im
def pon(im, cam, P, s, c, a, dy=-60, z=46):
    x, y, zz = proy(cam, S0 + P * K)
    if zz <= 0 or a <= 0: return
    e = etiqueta(s, c, z); im.alpha_composite(fade(e, a), (int(max(10, min(W - e.size[0] - 10, x - e.size[0] / 2))), int(y + dy - e.size[1] / 2)))
def textos(im, t, cam):
    a = (1 - ss(2.6, 3.2, t)) if t < D / 2 else ss(D - .6, D - .02, t)
    if a > 0: im.alpha_composite(fade(titulo(), a))
    for i, (t0, t1, *_r) in enumerate(FACT):
        a = ss(t0 - .5, t0, t) * (1 - ss(t1, t1 + .5, t))
        if a > 0: im.alpha_composite(fade(ficha(i), a), (0, int((1 - a) * 20)))
    a = ss(6.4, 7.2, t) * (1 - ss(11.0, 11.6, t))
    if a > 0:
        pon(im, cam, ppos(1, t), 'DEMASIADO CALOR', RJ, a, -54, 40); pon(im, cam, ppos(3, t), 'DEMASIADO FRÍO', AZ, a, -50, 40)
        pon(im, cam, ppos(2, t), 'JUSTO', VE, a, -60, 56); pon(im, cam, np.array([0, 0, 0.]), 'SOL', GO, a * .8, 110, 40)
    a = ss(20.4, 21.0, t) * (1 - ss(24.6, 25.2, t))
    if a > 0:
        pon(im, cam, luna(t), 'LUNA', (220, 220, 230), a, -46, 40)
        tp = getattr(eje_2d, 'top', None)
        if tp: e_ = etiqueta('23,4°', GO, 46); im.alpha_composite(fade(e_, a), (int(tp[0] + 12), int(tp[1] - 30)))
    a = ss(47.0, 47.6, t) * (1 - ss(50.2, 50.8, t))
    if a > 0:
        im.alpha_composite(fade(univ(), a))
        x, y, zz = proy(cam, S0)
        if zz > 0:
            d = ImageDraw.Draw(im); r = 16 + 6 * math.sin(t * 6)
            d.ellipse((x - r, y - r, x + r, y + r), outline=GO + (int(255 * a),), width=4); d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=GO + (int(255 * a),))
            e = etiqueta('TÚ ESTÁS AQUÍ', GO, 44); im.alpha_composite(fade(e, a), (int(x - e.size[0] / 2), int(y + 26)))
    a = ss(50.6, 51.4, t) * (1 - ss(52.9, 53.4, t))
    if a > 0: im.alpha_composite(fade(suerte(), a), (0, int((1 - a) * 24)))
    a = ss(53.2, 53.6, t) * (1 - ss(D + .5, D + .9, t)) if t > 40 else 0
    if a > 0: im.alpha_composite(fade(cta(), a))
    im.alpha_composite(fade(pie(), .9))

def eje_2d(x, t, cam):
    a = ss(19.6, 20.4, t) * (1 - ss(24.8, 25.6, t))
    if a <= 0: return x
    Pt = S0 + ppos(2, t) * K; R = RT * K; e = eje(2); cx, cy, cz = proy(cam, Pt); rho = R * cam[12] / cz; cp = cam[:3]
    ov = np.zeros_like(x); prev = None; top = None
    for s_ in np.linspace(-1.8, 1.8, 160):
        P = Pt + e * R * s_; q = P - Pt; px, py, pz = proy(cam, P)
        vis = pz > 0 and abs(s_) > 1.0 and not (q @ (cp - Pt) < 0 and math.hypot(px - cx, py - cy) < rho)
        if vis and prev is not None: cv2.line(ov, (int(prev[0] * 8), int(prev[1] * 8)), (int(px * 8), int(py * 8)), (1, 1, 1), 3, cv2.LINE_AA, 3)
        prev = (px, py) if vis else None; top = (px, py) if s_ > 1.7 else top
    ov = ov * .95 + cv2.GaussianBlur(ov, (0, 0), 7) * 1.2
    # arco que marca la inclinación respecto a la vertical de la órbita
    z = np.array([0, 0, 1.]); pts = []
    for k in np.linspace(0, 1, 40):
        v = z * (1 - k) + e * k; v /= np.linalg.norm(v); px, py, _ = proy(cam, Pt + v * R * 1.55); pts.append((px * 8, py * 8))
    cv2.polylines(ov, [np.int32(pts)], False, (1.0, .78, .36), 3, cv2.LINE_AA, 3)
    zx, zy, _ = proy(cam, Pt + z * R * 1.75); px0, py0, _ = proy(cam, Pt + z * R * 1.0)
    for k in range(0, 10, 2):
        a0, b0 = k / 10, (k + 1) / 10
        cv2.line(ov, (int((px0 + (zx - px0) * a0) * 8), int((py0 + (zy - py0) * a0) * 8)), (int((px0 + (zx - px0) * b0) * 8), int((py0 + (zy - py0) * b0) * 8)), (.6, .6, .6), 2, cv2.LINE_AA, 3)
    x = 1 - (1 - np.clip(x, 0, 1)) * (1 - np.clip(ov * a, 0, 1)); eje_2d.top = top; return x

def render(t): o, cam = escena(t); return pelicula(o, t), cam
def cuadro(u):
    if u < XF:
        a = ss(0, XF, u); x1, cam = render(u); x0, _ = render(u + D); x = x1 * a + x0 * (1 - a)
    else: x, cam = render(u)
    x = x + np.random.default_rng(int(u * FPS)).normal(size=(H, W, 1)).astype(np.float32) * .006
    x = eje_2d(x, u, cam)
    im = Image.fromarray((np.clip(x, 0, 1) * 255 + .5).astype(np.uint8)).convert('RGBA')
    textos(im, u, cam)
    if u < XF:   # el cierre del final se funde con el título
        b = 1 - ss(0, XF, u);
        if b > 0: im.alpha_composite(fade(cta(), b))
    return np.asarray(im.convert('RGB'))

if __name__ == '__main__':
    if sys.argv[1] == 'render':
        a, b, p, r = map(int, sys.argv[2:6]); os.makedirs('build/v', exist_ok=True)
        for n in range(a, b)[r::p]:
            q = f'build/v/{n:04d}.jpg'
            if not os.path.exists(q): cv2.imwrite(q + '.t.jpg', cuadro(n / FPS)[..., ::-1], [1, 95]); os.replace(q + '.t.jpg', q); print(n, flush=True)
    else:
        import time
        for x in sys.argv[1:]:
            a = time.time(); im = cuadro(float(x)); cv2.imwrite(f'build/v_{float(x):05.2f}.jpg', im[..., ::-1], [1, 90]); print(x, round(time.time() - a, 2), 's', flush=True)
