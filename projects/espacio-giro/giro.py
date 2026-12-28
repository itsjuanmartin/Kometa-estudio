"""Así de rápido gira cada planeta: bucle perfecto de 30 s, 1080x1920, sin música.
python3 giro.py t0 [t1 …]        -> build/p_t.jpg (pruebas)
python3 giro.py render ini fin paso resto -> build/f/NNNN.png
Velocidades reales entre planetas: 1 día terrestre = 6 s. En 30 s cada planeta da un número entero de vueltas,
así el último fotograma empalma con el primero."""
import numpy as np, cv2, ctypes as C, sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from functools import lru_cache
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
W, H, FPS, D = 1080, 1920, 30, 30.0
TEX = os.environ.get('TEX', '/tmp/claude-0/s/074450258894/scratchpad/tex/')
FD = HERE + '/../../assets/fonts/'
L = C.CDLL('./build/motor.so'); fp = lambda a: a.ctypes.data_as(C.POINTER(C.c_float)); f = C.c_float
F32 = lambda x: np.ascontiguousarray(x, np.float32)
ss = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(np.clip((x - a) / (b - a), 0, 1))

# nombre, textura, vueltas en 30 s (1 día terrestre = 6 s; redondeadas a entero para el bucle), inclinación del eje (grados),
# texto del día, radio en pantalla, color del brillo de la atmósfera
PL = [
    ('MERCURIO', 'mercury', 0, 0.0, '1 día = 59 días', 78, (0, 0, 0)),
    ('VENUS', 'venus_atmosphere', 0, 177.4, '1 día = 243 días', 78, (.55, .40, .18)),
    ('TIERRA', 'earth', 5, 23.4, '1 día = 24 h', 78, (.18, .45, 1.2)),
    ('MARTE', 'mars', 5, 25.2, '1 día = 24 h 37 min', 78, (.32, .15, .08)),
    ('JÚPITER', 'jupiter', 12, 3.1, '1 día = 9 h 56 min', 78, (.16, .12, .08)),
    ('SATURNO', 'saturn', 11, 26.7, '1 día = 10 h 34 min', 56, (.13, .11, .06)),
    ('URANO', 'uranus', 7, 97.8, '1 día = 17 h 14 min', 78, (.09, .26, .30)),
    ('NEPTUNO', 'neptune', 8, 28.3, '1 día = 16 h 6 min', 78, (.07, .16, .55)),
]
TOP, ROW = 498, 288
def celda(i): return (270 + 540 * (i % 2), TOP + ROW * (i // 2) + 95)   # centro del planeta

# ---------------- texturas
TX = None
def lee(n):
    im = cv2.imread(TEX + '8k_' + n + '.jpg')
    if im is None: im = cv2.imread(TEX + '2k_' + n + '.jpg')
    if im is None: raise SystemExit('falta textura ' + n)
    return im
def init():
    global TX
    if TX is not None: return
    TX = {}
    for p in PL:
        n = p[1]
        if n == 'earth':
            d = lee('earth_daymap').astype(np.float32) / 255; c = cv2.cvtColor(lee('earth_clouds'), cv2.COLOR_BGR2GRAY).astype(np.float32)[..., None] / 255
            c = cv2.resize(c, (d.shape[1], d.shape[0]))[..., None] if c.shape[:2] != d.shape[:2] else c
            im = d * (1 - c * .85) + c * .85 * .96
        else: im = lee(n).astype(np.float32) / 255
        im = cv2.resize(im, (4096, 2048) if n in ('jupiter', 'saturn') else (2048, 1024), interpolation=cv2.INTER_AREA)
        TX[n] = F32((im[..., ::-1]) ** 2.2 * (.85 if n in ('jupiter', 'venus_atmosphere', 'saturn') else 1.0))
    a = cv2.imread(TEX + '2k_saturn_ring_alpha.png', -1).astype(np.float32)[60] / 255
    TX['anillo'] = F32(np.concatenate([(a[:, 2::-1]) ** 2.2, a[:, 3:4]], 1))
    u = np.linspace(0, 1, 256); al = (np.exp(-((u - .2) / .03) ** 2) * .5 + np.exp(-((u - .55) / .02) ** 2) * .35 + np.exp(-((u - .93) / .035) ** 2) * .75) * .55
    TX['anillo_u'] = F32(np.stack([u * 0 + .55, u * 0 + .62, u * 0 + .68, al], 1))   # anillos tenues de Urano: delatan que está tumbado

# ---------------- fondo: espacio profundo estático (el bucle no se nota)
@lru_cache(None)
def fondo():
    r = np.random.default_rng(7); o = np.zeros((H, W, 3), np.float32)
    # nebulosa muy tenue
    n = np.zeros((H // 8, W // 8), np.float32); a = 1
    for k in range(5):
        q = r.normal(size=(3 * 2 ** k, 2 * 2 ** k)).astype(np.float32); n += a * cv2.resize(q, (W // 8, H // 8), interpolation=cv2.INTER_CUBIC); a *= .55
    n = cv2.resize(n / n.std(), (W, H), interpolation=cv2.INTER_CUBIC)
    m = np.clip(n * .5 + .2, 0, 2)[..., None]; y = np.linspace(0, 1, H)[:, None, None]
    o += m * (np.array([.010, .008, .020]) * (1 - y) + np.array([.004, .010, .022]) * y)
    # estrellas
    for k in range(2600):
        x, yy = r.uniform(0, W), r.uniform(0, H); b = r.pareto(2.2) * .08 + .02; s = .55 + .5 * r.random()
        c = np.array([1, .9 + .1 * r.random(), .8 + .3 * r.random()])
        x0, y0 = int(x) - 3, int(yy) - 3
        if 0 <= x0 < W - 7 and 0 <= y0 < H - 7:
            gy, gx = np.mgrid[0:7, 0:7]; g = np.exp(-((gx - (x - x0)) ** 2 + (gy - (yy - y0)) ** 2) / (2 * s * s)) * min(b, 3)
            o[y0:y0 + 7, x0:x0 + 7] += g[..., None] * c
    return o

# ---------------- planetas (2x y reducido: bordes limpios)
SS = 2
def planeta(o, i, t):
    p = PL[i]; cx, cy = celda(i); r = p[5]; ring = p[1] in ('saturn', 'uranus')
    E = int(r * (2.45 if ring else 1.32)) + 6; x0, y0 = cx - E, cy - E; P = 2 * E
    patch = cv2.resize(o[y0:y0 + P, x0:x0 + P], (P * SS, P * SS), interpolation=cv2.INTER_LINEAR)
    Dc = 30.0; fx = r * SS * Dc
    cam = F32([0, 0, Dc, 1, 0, 0, 0, 1, 0, 0, 0, -1, fx, P * SS / 2, P * SS / 2])
    e = np.radians(p[3]); hacia = np.radians(26 if ring else 14)       # el eje se inclina en pantalla y un poco hacia nosotros
    ax = F32([np.sin(e) * np.cos(hacia), np.cos(e) * np.cos(hacia), np.sin(hacia) * (1 if abs(p[3]) < 90 else -1) if p[3] < 170 else np.sin(hacia)])
    sol = F32(np.array([-.62, .42, .66]) * 1e4)
    tx = TX[p[1]]; an = (TX['anillo'] if p[1] == 'saturn' else TX['anillo_u']) if ring else None; r0, r1 = (1.24, 2.30) if p[1] == 'saturn' else (1.36, 1.56)
    gir = -p[2] * (t % D) / D
    L.planeta(fp(patch), P * SS, P * SS, fp(cam), fp(F32([0, 0, 0])), f(1.0), fp(ax), f(gir), fp(tx), tx.shape[1], tx.shape[0], fp(sol),
              fp(an) if ring else None, len(an) if ring else 0, f(r0), f(r1), fp(F32(p[6])), f(1.0))
    o[y0:y0 + P, x0:x0 + P] = cv2.resize(patch, (P, P), interpolation=cv2.INTER_AREA)
    return ax

# ---------------- textos
A, N, CH, CS = 'BarlowCondensed-ExtraBold', 'BarlowCondensed-Bold', 'ChakraPetch-Bold', 'ChakraPetch-SemiBold'
Fo = lru_cache(None)(lambda n, s: ImageFont.truetype(FD + n + '.ttf', s))
G = (255, 200, 92); B = (255, 255, 255)
def sombra(im, d, pos, s, font, fill, anchor='mm', blur=8, al=.85):
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).text(pos, s, font=font, fill=255, anchor=anchor, stroke_width=4)
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); sh.putalpha(m.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * al)))
    im.alpha_composite(sh); ImageDraw.Draw(im).text(pos, s, font=font, fill=fill, anchor=anchor)
@lru_cache(None)
def fija():
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    sombra(im, d, (W // 2, 205), 'ASÍ DE RÁPIDO GIRA', Fo(A, 104), B)
    sombra(im, d, (W // 2, 305), 'CADA PLANETA', Fo(A, 118), G)
    for i, p in enumerate(PL):
        cx, cy = celda(i)
        sombra(im, d, (cx, cy + 120), p[0], Fo(A, 50), B)
        sombra(im, d, (cx, cy + 162), p[4], Fo(CS, 32), G)
    sombra(im, d, (W // 2, TOP + 4 * ROW + 18), 'Velocidades reales entre planetas · tamaños no a escala', Fo(CS, 24), (200, 200, 210), blur=5)
    return im
# (ini, fin, planeta resaltado, líneas)
FACT = [(0, 6, 2, [('1 día en la Tierra', B), ('= 6 segundos', G)]),
        (6, 12, 4, [('Júpiter es el más rápido:', B), ('su día dura menos de 10 h', G)]),
        (12, 18, 6, [('Urano gira tumbado,', B), ('como una pelota rodando', G)]),
        (18, 24, 1, [('Venus gira al revés… y su día', B), ('dura más que su año', G)]),
        (24, 30, -1, [('Síguenos', G), ('para más vídeos así', B)])]
@lru_cache(None)
def fact(k):
    im = Image.new('RGBA', (W, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for j, (s, c) in enumerate(FACT[k][3]): sombra(im, d, (W // 2, 50 + j * 62), s, Fo(N, 58), c)
    return im
def peso(t, a, b, fi=.45):   # entra y sale suave; continuo en el empalme 30 -> 0
    def un(t): return ss(a - fi / 2, a + fi / 2, t) * (1 - ss(b - fi / 2, b + fi / 2, t))
    return max(un(t), un(t + D), un(t - D))

def pelicula(o):
    b = np.zeros_like(o); s = np.minimum(o, 9)
    for z, w in [(2, .05), (4, .045), (8, .04), (16, .04)]:
        a = cv2.resize(s, (W // z, H // z), interpolation=cv2.INTER_AREA); a = cv2.GaussianBlur(np.maximum(a - .3, 0), (0, 0), 3.0)
        b += cv2.resize(a, (W, H), interpolation=cv2.INTER_LINEAR) * w
    x = (o + b) * 1.0; x = x * (2.51 * x + .03) / (x * (2.43 * x + .59) + .14); return np.clip(x, 0, 1) ** (1 / 2.2)

def cuadro(t):
    init(); t = t % D; o = fondo().copy()
    # halo del planeta resaltado (en luz, antes del tono)
    for k, (a, b, i, _) in enumerate(FACT):
        w = peso(t, a, b)
        if w > 0 and i >= 0:
            cx, cy = celda(i); yy, xx = np.ogrid[cy - 200:cy + 200, cx - 260:cx + 260]; rr = np.hypot(xx - cx, yy - cy)
            g = np.exp(-((rr - 104) / 26) ** 2) * .55 + np.exp(-((rr - 100) / 3.2) ** 2) * 1.3
            o[cy - 200:cy + 200, cx - 260:cx + 260] += (g[..., None] * np.array([1.0, .70, .30]) * w).astype(np.float32)
    AX = [planeta(o, i, t) for i in range(len(PL))]
    x = pelicula(o)
    im = Image.fromarray((x * 255 + .5).astype(np.uint8)).convert('RGBA')
    # arco de "un día": se llena con cada vuelta
    d = ImageDraw.Draw(im)
    for i, p in enumerate(PL):
        cx, cy = celda(i); R = 96 if p[1] != 'saturn' else 70
        ux, uy = AX[i][0], -AX[i][1]; nn = np.hypot(ux, uy) + 1e-9; ux, uy = ux / nn, uy / nn; r = p[5]
        for sg in (1, -1):
            a0, a1 = r * (1.02 if sg == 1 or AX[i][2] < 0 else 1.02), r * 1.30
            d.line((cx + sg * ux * a0, cy + sg * uy * a0, cx + sg * ux * a1, cy + sg * uy * a1), fill=(255, 255, 255, 150 if sg == 1 else 90), width=3)
        if p[1] == 'saturn': continue
        d.ellipse((cx - R, cy - R, cx + R, cy + R), outline=(255, 255, 255, 38), width=3)
        fr = (p[2] * t / D) % 1
        if p[2] > 0 and fr > .002: d.arc((cx - R, cy - R, cx + R, cy + R), -90, -90 + 360 * fr, fill=G + (230,), width=5)
    im.alpha_composite(fija())
    for k in range(len(FACT)):
        w = peso(t, FACT[k][0], FACT[k][1])
        if w > .003:
            l = fact(k)
            if w < .997: l = l.copy(); l.putalpha(l.getchannel('A').point(lambda v: int(v * w)))
            im.alpha_composite(l, (0, 338 + int((1 - w) * 14)))
    return np.asarray(im.convert('RGB'))

if __name__ == '__main__':
    if sys.argv[1] == 'render':
        a, b, p, r = map(int, sys.argv[2:6]); os.makedirs('build/f', exist_ok=True)
        for n in range(a, b)[r::p]:
            q = f'build/f/{n:04d}.png'
            if not os.path.exists(q): cv2.imwrite(q + '.tmp.png', cuadro(n / FPS)[..., ::-1], [cv2.IMWRITE_PNG_COMPRESSION, 1]); os.replace(q + '.tmp.png', q)
    else:
        import time
        for x in sys.argv[1:]:
            a = time.time(); im = cuadro(float(x)); cv2.imwrite(f'build/p_{float(x):05.2f}.jpg', im[..., ::-1], [1, 92]); print(x, round(time.time() - a, 2), 's', flush=True)
