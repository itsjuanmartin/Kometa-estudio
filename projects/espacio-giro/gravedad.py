"""Así hunde el espacio cada planeta — bucle 3D de 20 s, 1080x1920, sin voz y sin música.
La malla de luz (el «tejido» del espacio) se hunde bajo cada astro según su masa: el Sol abre un pozo hondo,
Júpiter uno grande, la Tierra apenas la abolla. Un solo travelling lento en diagonal; el empalme se funde (XF s).
Motor: el del loop «Así gira cada planeta» (galaxia, planetas con textura, Sol y estelas que se tapan con los planetas).
python3 gravedad.py T [T …]                 -> build/gv_T.jpg
python3 gravedad.py render ini fin paso resto -> build/gv3/NNNN.jpg"""
import numpy as np, cv2, sys, os, math
from PIL import Image, ImageDraw
from functools import lru_cache
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
import giro3d as G3
G0 = G3.G0; L, fp, f, F32 = G3.L, G3.fp, G3.f, G3.F32
W, H, FPS = 1080, 1920, 30
SS = 1.5; RW, RH = int(W * SS), int(H * SS)      # supersampling: se renderiza grande y se reduce
D, XF = 20.0, 0.0                    # bucle exacto: cada planeta da vueltas enteras en D, la cámara oscila
TAU = 2 * math.pi; ss = G3.ss; K, S0 = G3.K, G3.S0
RSOL = 1.25
# índice en G3.PL, radio de órbita, profundidad del pozo, anchura del pozo
# vueltas en D: Mercurio 4, Venus 3, Tierra 2, Marte 1; Júpiter y Saturno (lentísimos) quedan en su pozo girando sobre sí mismos
SIS = [(0, 2.7, .55, .42, 4), (1, 3.8, 1.0, .52, 3), (2, 5.0, 1.1, .55, 2), (3, 6.3, .7, .46, 1), (4, 9.0, 4.2, 1.25, 0), (5, 12.0, 3.0, 1.1, 0), (6, 15.0, 1.7, .85, 0), (7, 17.6, 1.8, .85, 0)]
POZO_SOL = (7.0, 1.6)
AÑO = 30.0                           # s que tarda la Tierra en dar la vuelta (órbitas aceleradas)

FIJO = {4: .35 + math.pi - .50, 5: .35 + math.pi + .42, 6: .35 + math.pi - .40, 7: .35 + math.pi + .30}   # los exteriores, delante y detrás del Sol: caben en vertical
def ang(j, t):
    i = SIS[j][0]
    if i in FIJO: return FIJO[i]
    return TAU * (G3.PL[i][7] + SIS[j][4] * t / D) + {1: 2.0944}.get(i, 0)
def ppos(j, t): a = ang(j, t); r = SIS[j][1]; return np.array([r * math.cos(a), r * math.sin(a)])
def hondo(x, y, t):
    """altura de la malla (negativa = hundida) en (x, y)"""
    A, s = POZO_SOL; z = -A * s / np.sqrt(x * x + y * y + s * s)
    for j, (i, r, a, w, _) in enumerate(SIS):
        px, py = ppos(j, t); z = z - a * w / np.sqrt((x - px) ** 2 + (y - py) ** 2 + w * w)
    return z + A * s / 20.0                      # que lejos quede en z≈0

def radio(j): i = SIS[j][0]; return G3.PL[i][3] * (1.05 if i == 4 else .95 if i == 5 else 1.45 if i in (6, 7) else 1.6)
def centro(j, t): x, y = ppos(j, t); return np.array([x, y, hondo(x, y, t) + radio(j) * .55])
def csol(t): return np.array([0., 0., hondo(0., 0., t) + RSOL * .55])

def camara(t):
    ph = TAU * t / D
    a = .35 + .22 * math.sin(ph)            # travelling lento en diagonal que vuelve al punto de partida
    el = math.radians(25 + 3 * math.sin(ph + 1.2))
    dist = 25.5 - 1.4 * math.cos(ph)
    look = np.array([-5.4, -1.95, -2.8])
    c = look + dist * np.array([math.cos(el) * math.cos(a), math.cos(el) * math.sin(a), math.sin(el)])
    fw = look - c; fw /= np.linalg.norm(fw); R = np.cross(fw, [0, 0, 1]); R /= np.linalg.norm(R); U = np.cross(R, fw)
    return F32(np.concatenate([S0 + c * K, R, U, fw, [RW * 1.32, RW * .5, RH * .43]]))

MAPA = False
AZUL = F32((.22, .55, 1.35)); AZUL2 = F32((.45, .75, 1.5)); ORO = F32((1.5, .85, .35))
ETQ = []
def escena(t):
    global MAPA
    G0.init()
    if not MAPA: L.mapa(6000000); MAPA = True
    cam = camara(t); o = np.zeros((RH, RW, 3), np.float32)
    k = .5; w, h = int(RW * k), int(RH * k); v = np.zeros((h, w, 3), np.float32)
    L.volumen(fp(v), w, h, f(k), fp(cam), f(.30), f(1.0), 90); v = cv2.GaussianBlur(v, (0, 0), .8); o += cv2.resize(v, (RW, RH), interpolation=cv2.INTER_CUBIC).clip(0) * .24
    L.estrellas(fp(o), RW, RH, fp(cam), f(.9), f(1.4), f(.05))
    sw = S0 + csol(t) * K; P = [S0 + centro(j, t) * K for j in range(len(SIS))]
    E = F32([(*sw, RSOL * K)] + [(*P[j], radio(j) * K) for j in range(len(SIS))])
    # malla: líneas en x e y, se apagan hacia el horizonte; más brillo donde se hunde
    ext, n = 22.0, 520; ls = np.linspace(-ext, ext, 75)
    u = np.linspace(-ext, ext, n)
    for eje in (0, 1):
        for c in ls:
            x, y = (np.full(n, c), u) if eje == 0 else (u, np.full(n, c))
            z = hondo(x, y, t); d = np.sqrt(x * x + y * y)
            al = np.clip(1 - (d / ext) ** 2, 0, 1) ** 1.8 * (.30 + .6 * np.clip(-z / 4.0, 0, 1))
            pts = np.stack([x, y, z], 1) * K + S0
            L.estela(fp(o), RW, RH, fp(cam), fp(F32(np.concatenate([pts, al[:, None], np.full((n, 1), .013 * K)], 1))), n, fp(AZUL), fp(E), len(E), f(1.6), f(.55))
            ag = np.clip(-z / 5.5, 0, 1) ** 2.2 * np.exp(-d / 6.0) * .55
            if ag.max() > .01: L.estela(fp(o), RW, RH, fp(cam), fp(F32(np.concatenate([pts, ag[:, None], np.full((n, 1), .016 * K)], 1))), n, fp(ORO), fp(E), len(E), f(1.8), f(.7))
    # órbitas: siguen la malla un poco por encima, con estela brillante detrás de cada planeta
    for j, (i, r, a_, w_, nv) in enumerate(SIS):
        a0 = ang(j, t)
        th = a0 - np.linspace(0, TAU, 700); x, y = np.cos(th) * r, np.sin(th) * r; z = hondo(x, y, t) + .04
        pts = np.stack([x, y, z], 1) * K + S0
        L.estela(fp(o), RW, RH, fp(cam), fp(F32(np.concatenate([pts, np.full((700, 1), .10), np.full((700, 1), .014 * K)], 1))), 700, fp(F32(G3.COL[i])), fp(E), len(E), f(2.0), f(.6))
        span = TAU * min(.45, .12 * nv)
        if nv == 0: continue
        q = np.linspace(0, 1, 500) ** 1.4; th = a0 - q * span; x, y = np.cos(th) * r, np.sin(th) * r; z = hondo(x, y, t) + radio(j) * .55
        pts = np.stack([x, y, z], 1) * K + S0; g = (1 - q) ** 1.5 * .65; wd = radio(j) * K * (.36 - .22 * q)
        L.estela(fp(o), RW, RH, fp(cam), fp(F32(np.concatenate([pts, g[:, None], wd[:, None]], 1))), 500, fp(F32(G3.COL[i])), fp(E), len(E), f(3.0), f(1.3))
    zS = G3.proy(cam, sw)[2]; zs = [G3.proy(cam, p)[2] for p in P]
    ETQ.clear()
    for j in range(len(SIS)):
        px, py, pz = G3.proy(cam, P[j]); rr = radio(j) * K * cam[12] / pz; ETQ.append((G3.PL[SIS[j][0]][0], px / SS, (py + rr) / SS + 26, G3.COL[SIS[j][0]]))
    def pinta(j):
        i = SIS[j][0]; p = G3.PL[i]; ring = i == 5; tx = G0.TX[p[1]]; an = G0.TX['anillo'] if ring else None
        L.planeta(fp(o), RW, RH, fp(cam), fp(F32(P[j])), f(radio(j) * K), fp(F32(G3.eje(i))), f(-TAU * (3 if i in (4, 5, 6, 7) else 1) * t / D), fp(tx), tx.shape[1], tx.shape[0], fp(F32(sw)),
                  fp(an) if ring else None, len(an) if ring else 0, f(1.24), f(2.30), fp(F32(p[8])), f(1.0))
    orden = sorted(range(len(SIS)), key=lambda j: -zs[j])
    for j in orden:
        if zs[j] > zS: pinta(j)
    L.sol(fp(o), RW, RH, fp(cam), f(sw[0]), f(sw[1]), f(sw[2]), f(RSOL * K), f(1.5 + .8 * math.sin(TAU * t / D)), f(1.0))
    for j in orden:
        if zs[j] <= zS: pinta(j)
    return cv2.resize(o, (W, H), interpolation=cv2.INTER_AREA)

def pelicula(o):
    b = np.zeros_like(o); s = np.minimum(o, 12)
    for z, w in [(2, .06), (4, .055), (8, .05), (16, .05), (32, .04)]:
        a = cv2.resize(s, (W // z, H // z), interpolation=cv2.INTER_AREA); a = cv2.GaussianBlur(np.maximum(a - .3, 0), (0, 0), 3.0); b += cv2.resize(a, (W, H), interpolation=cv2.INTER_LINEAR) * w
    x = (o + b) * .95 * np.array([1.03, 1.0, .96], np.float32)     # un pelín cálido
    x = x * (2.51 * x + .03) / (x * (2.43 * x + .59) + .14); return np.clip(x, 0, 1) ** (1 / 2.2)

A, CS = G3.A, G3.CS
@lru_cache(None)
def titulo(): return G3.capa([('Así hunde el espacio', (255, 255, 255), A, 92), ('cada planeta', G3.GO, A, 104)], 360, anchor='mm', x=500)
@lru_cache(None)
def pie(): return G3.capa([('Video creado con KometaSym.com', (205, 205, 215), CS, 24)], 1440, anchor='mm', x=500)

def cuadro(u):
    if u < XF: a = ss(0, XF, u); x = pelicula(escena(u)) * a + pelicula(escena(u + D)) * (1 - a)
    else: x = pelicula(escena(u))
    x = x + np.random.default_rng(int(u * FPS)).normal(size=(H, W, 1)).astype(np.float32) * .005
    im = Image.fromarray((np.clip(x, 0, 1) * 255 + .5).astype(np.uint8)).convert('RGBA')
    at = 1 - ss(2.2, 2.9, u)
    if at > 0: im.alpha_composite(G3.fade(titulo(), at))
    im.alpha_composite(G3.fade(pie(), .75)); d = ImageDraw.Draw(im); fo = G3.Fo(CS, 26)
    usados = []
    for nm, x, y, c in sorted(ETQ, key=lambda e: -e[2]):
        if any(abs(x - a) < 120 and abs(y - b) < 34 for a, b in usados): continue
        usados.append((x, y))
        col = tuple(int(min(255, 150 + 80 * v)) for v in c) + (215,)
        d.text((x, y), nm, font=fo, fill=col, anchor='mt', stroke_width=3, stroke_fill=(0, 0, 0, 150))
    return np.asarray(im.convert('RGB'))

if __name__ == '__main__':
    if sys.argv[1] == 'render':
        a, b, p, r = map(int, sys.argv[2:6]); os.makedirs('build/gv3', exist_ok=True)
        for n in range(a, b)[r::p]:
            q = f'build/gv3/{n:04d}.jpg'
            if not os.path.exists(q): cv2.imwrite(q + '.t.jpg', cuadro(n / FPS)[..., ::-1], [1, 95]); os.replace(q + '.t.jpg', q)
    else:
        import time
        for x in sys.argv[1:]:
            a = time.time(); im = cuadro(float(x)); cv2.imwrite(f'build/gv_{float(x):05.2f}.jpg', im[..., ::-1], [1, 90]); print(x, round(time.time() - a, 2), 's', flush=True)
