"""¿Qué hay a 12.262 m bajo tierra? (pozo de Kola) — reel 9:16, 70 s, sin voz.
python3 kola.py mundo                 -> build/mundo.npz (roca, cielo, grietas)
python3 kola.py prueba t0 [t1 …]      -> build/p_t.jpg
python3 kola.py render ini fin paso resto -> build/f/NNNN.jpg
python3 kola.py audio                 -> build/audio.wav
python3 kola.py montaje               -> out/kola_reel.mp4"""
import numpy as np, cv2, sys, os, math, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from functools import lru_cache
from scipy.interpolate import PchipInterpolator as Pch
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); os.makedirs('build', exist_ok=True)
W, H, FPS, DUR = 1080, 1920, 30, 70.0
FD = HERE + '/../../assets/fonts/'
PY = 760                      # altura en pantalla de la sonda
BX, BR = 540, 23              # el pozo: centro y medio ancho (23 cm exagerado para que se vea)
USKY = 1800                   # filas de cielo por encima del suelo
def sm(a, b, x): x = min(1, max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x)
smv = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(np.clip((x - a) / (b - a), 0, 1))

# ---------------- profundidad real (m) a lo largo del recorrido en píxeles
ANC = [(0, 0), (1300, 105), (2900, 828), (4600, 3800), (5600, 4000), (7300, 6700), (9000, 8849), (10700, 10935), (12300, 12262), (14200, 12900)]
UEND = 14200
def zf(u): return np.interp(u, [a for a, b in ANC], [b for a, b in ANC])
def temp(z): return 2 + .01436 * z           # ≈180 °C en el fondo
def pres(z): return 1 + .27 * z              # bar, presión de la roca (≈3.300 bar abajo)

# ---------------- guion: paradas (t, u) — la cámara frena para leer y acelera entre marcas
STOPS = [(9.0, 1300), (13.4, 2900), (17.8, 4600), (22.0, 5600), (26.4, 7300), (30.8, 9000), (35.2, 10700)]
K = [(0, -560), (2.0, -520), (4.2, -470), (6.0, 120), (8.2, 760)]
for t, u in STOPS: K += [(t - .35, u - 70), (t + 3.45, u + 60)]
K += [(39.2, 12150), (39.85, 12296), (40.6, 12300), (57.5, 12302)]
_cu = Pch(*zip(*K))
def ucam(t): return float(_cu(min(max(t, 0), 57.5)))
def vel(t): return (ucam(t + 1 / 60) - ucam(t - 1 / 60)) * 30
IMPACTO = 39.85
PROBE_IN = (2.2, 4.4)          # la sonda cae del cielo al pozo

# ---------------- ruido continuo en coordenadas del mundo
R0 = np.random.default_rng(12)
NW = USKY + UEND + 400
GR = {}
def grid(cy, cx, seed):
    k = (cy, cx, seed)
    if k not in GR: GR[k] = np.random.default_rng(seed).normal(size=(NW // cy + 4, W // cx + 4)).astype(np.float32)
    return GR[k]
def fbm(R, X, oct, cy0, cx0, seed, g=.55):
    s = 0; a = 1; n = 0
    for k in range(oct):
        cy, cx = max(2, cy0 >> k), max(2, cx0 >> k); G = grid(cy, cx, seed + k)
        s = s + a * cv2.remap(G, (X / cx + 1).astype(np.float32), (R / cy + 1).astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT); n += a; a *= g
    return s / n * 1.6
def col(x, C):
    xs = np.linspace(0, 1, len(C)); return np.stack([np.interp(x, xs, [c[i] for c in C]) for i in range(3)], -1).astype(np.float32)

def mundo():
    f = 'build/mundo.npz'
    if os.path.exists(f): z = np.load(f); return z['img'], z['grieta']
    img = np.zeros((NW, W, 3), np.uint8); gri = np.zeros((NW, W), np.uint8)
    rng = np.random.default_rng(3)
    peb = [(rng.uniform(0, W), rng.uniform(70, 1500) ** 1.0, rng.uniform(5, 26), rng.uniform(.5, 1), rng.uniform(0, 180), rng.random()) for _ in range(420)]
    CH = 1024
    for r0 in range(0, NW, CH):
        r1 = min(NW, r0 + CH); R, X = np.mgrid[r0:r1, 0:W].astype(np.float32); u = R - USKY
        o = np.zeros((r1 - r0, W, 3), np.float32); g = np.zeros((r1 - r0, W), np.float32)
        # cielo polar
        sky = u < 0
        if sky.any():
            y = np.clip(-u / USKY, 0, 1)
            sk = col(y, [(.030, .070, .090), (.018, .040, .075), (.010, .016, .045), (.006, .008, .024)])
            st = (fbm(R, X, 1, 2, 2, 900) > 3.05) * np.clip(fbm(R, X, 1, 3, 3, 901) * .5 + .5, 0, 1) * 1.4
            o = np.where(sky[..., None], sk + st[..., None] * np.array([.9, .95, 1.0]), o)
        # roca
        rock = u >= 0
        if rock.any():
            z = zf(u); lf = fbm(R, X, 4, 160, 480, 10); mf = fbm(R, X, 5, 40, 120, 20); hf = fbm(R, X, 4, 6, 10, 30)
            band = (u + 30 * lf + 5 * mf) / 22.0; bw = .5 + .5 * np.sin(band * 2.1 + 3 * lf) * np.sin(band * .73 + 1)
            # morrena glaciar (gris parda con cantos)
            mor = col(np.clip(.5 + .25 * mf + .1 * hf, 0, 1), [(.16, .14, .12), (.27, .24, .20), (.38, .34, .29), (.47, .43, .37)])
            # Pechenga: lavas y pizarras verde oscuro con bandas de toba
            pech = col(np.clip(.42 + .16 * mf + .42 * (bw - .5) + .08 * hf, 0, 1), [(.07, .09, .08), (.13, .17, .14), (.20, .25, .20), (.31, .34, .27), (.42, .43, .35)])
            # Arcaico: gneis y granito rosado con bandas retorcidas
            sw = np.sin((u * .045 + 9 * lf + 3 * mf)) * .5 + .5
            arc = col(np.clip(.42 + .30 * (sw - .5) + .18 * mf + .1 * hf, 0, 1), [(.16, .12, .12), (.34, .25, .23), (.52, .40, .36), (.66, .54, .48), (.80, .70, .63)])
            k1 = smv(150, 260, z); k2 = smv(6500, 6900, z)
            c = mor * (1 - k1)[..., None] + (pech * (1 - k2)[..., None] + arc * k2[..., None]) * k1[..., None]
            # suelo: nieve y turba
            sn = smv(26, 18, u + 4 * mf); tu = smv(70, 58, u + 6 * mf) * (1 - sn)
            c = c * (1 - sn - tu)[..., None] + col(np.clip(.7 + .2 * hf, 0, 1), [(.55, .62, .72), (.86, .90, .96), (.98, 1, 1)]) * sn[..., None] + col(np.clip(.5 + .3 * mf, 0, 1), [(.05, .035, .025), (.13, .09, .06)]) * tu[..., None]
            # grietas (luego brillan con el calor) y cristales
            cr = np.clip(1 - np.abs(fbm(R, X, 4, 70, 70, 40)) * 9, 0, 1) ** 3 * smv(80, 300, u)
            cr2 = np.clip(1 - np.abs(fbm(R, X, 3, 26, 30, 50)) * 14, 0, 1) ** 3 * smv(80, 300, u) * .6
            g = np.maximum(cr, cr2)
            c = c * (1 - .75 * g)[..., None]
            gl = (fbm(R, X, 1, 2, 2, 60) > 2.6) * smv(150, 400, u)
            c = c + gl[..., None] * np.array([.45, .42, .38]) * (.4 + .6 * k2)[..., None]
            # relieve: luz rasante desde arriba a la izquierda
            hgt = .55 * lf + .9 * mf + .35 * hf - 1.4 * g
            for (px, pu, rr, e, an, sh) in peb:
                if r0 - USKY - 40 < pu < r1 - USKY + 40:
                    m = np.zeros((r1 - r0, W), np.float32); cv2.ellipse(m, (int(px * 4), int((pu + USKY - r0) * 4)), (int(rr * 4), int(rr * e * 4)), an, 0, 360, 1.0, -1, cv2.LINE_AA, 2)
                    m = cv2.GaussianBlur(m, (0, 0), 1.2); hgt += m * 1.1 * smv(70, 120, u); c = c * (1 - .35 * m[..., None]) + m[..., None] * col(np.array(sh), [(.22, .21, .19), (.42, .40, .36)]) * .35
            gy = cv2.Sobel(hgt, cv2.CV_32F, 0, 1, ksize=3); gx = cv2.Sobel(hgt, cv2.CV_32F, 1, 0, ksize=3)
            sh = np.clip(1.0 - .95 * (gx * .6 + gy * .8), .25, 1.9)
            c = c * sh[..., None]
            # el pozo: tubo de acero arriba, roca desnuda abajo
            dx = (X - BX) / BR; inb = (np.abs(dx) < 1) & (u >= 0)
            cyl = np.sqrt(np.clip(1 - dx * dx, 0, 1))
            wall = .035 + .09 * cyl + .05 * np.clip(hf * .5 + .5, 0, 1)
            steel = (u < 1500); ring = (np.abs(((u + 45) % 90) - 45) < 2.2)
            met = (.10 + .30 * cyl ** 3 + .12 * smv(-.9, -.6, dx) * (1 - smv(-.5, -.3, dx))) * (1 - .55 * ring)
            inner = np.where(steel, met, wall)
            c = np.where(inb[..., None], (np.stack([inner, inner * .97, inner * .94], -1) if True else 0), c)
            ed = np.exp(-((np.abs(dx) - 1) * BR / 2.0) ** 2) * (u >= 0)
            c = c + (ed * np.where(dx < 0, .30, .0))[..., None] * np.array([1, .96, .9]) - (ed * np.where(dx > 0, .5, 0))[..., None] * c
            ao = 1 - .35 * np.exp(-((np.abs(dx) - 1) * BR / 40.0).clip(0) ** 2) * (np.abs(dx) >= 1)
            c = c * ao[..., None]; g = g * (np.abs(dx) >= 1.05)
            o = np.where(rock[..., None], c, o)
        img[r0:r1] = (np.clip(o, 0, 1.5) / 1.5 * 255 + .5).astype(np.uint8); gri[r0:r1] = (np.clip(g, 0, 1) * 255).astype(np.uint8)
        print('mundo', r1, '/', NW, flush=True)
    # silueta del horizonte: colinas de la tundra y la vieja base
    hill = USKY - 30 - (np.sin(np.arange(W) / 140) * 18 + np.sin(np.arange(W) / 53 + 2) * 8 + 40).astype(int)
    for x in range(W): img[hill[x]:USKY - 20, x] = (img[hill[x]:USKY - 20, x] * .25).astype(np.uint8)
    for (x0, x1, h) in [(120, 330, 120), (330, 410, 70), (760, 900, 95), (900, 940, 210)]:
        img[USKY - 20 - h:USKY - 18, x0:x1] = (6, 8, 10)
        for wy in range(USKY - 10 - h, USKY - 40, 26):
            for wx in range(x0 + 14, x1 - 14, 30): img[wy:wy + 10, wx:wx + 12] = (8, 12, 14) if (wx * 7 + wy) % 5 else (46, 40, 28)
    np.savez(f, img=img, grieta=gri); return img, gri

# ---------------- textos (mismo estilo que Júpiter y Mercurio)
A, N, CH, CS = 'BarlowCondensed-ExtraBold', 'BarlowCondensed-Bold', 'ChakraPetch-Bold', 'ChakraPetch-SemiBold'
Fo = lru_cache(None)(lambda n, s: ImageFont.truetype(FD + n + '.ttf', s))
G = (255, 200, 92); B = (255, 255, 255); RJ = (255, 120, 70); AZ = (150, 220, 255)
CAP = [(0, 4.3, [('¿QUÉ HAY A', B, A, 118), ('12.262 METROS', G, A, 156), ('BAJO TIERRA?', B, A, 118)]),
       (4.7, 8.3, [('Pozo de Kola, Rusia:', B, N, 90), ('el agujero más profundo', G, A, 108), ('jamás excavado', G, A, 108)]),
       (9.0, 12.5, [('105 metros:', G, A, 110), ('aquí ya acaba el metro', B, N, 90), ('más profundo del mundo', B, N, 90)]),
       (13.4, 16.9, [('828 metros:', G, A, 110), ('cabría el edificio', B, N, 90), ('más alto del mundo', B, N, 90)]),
       (17.8, 21.3, [('3.800 metros:', G, A, 110), ('a esta profundidad', B, N, 90), ('descansa el Titanic', B, N, 90)]),
       (22.0, 25.5, [('4.000 metros:', G, A, 110), ('hasta aquí llega', B, N, 90), ('la mina más profunda', B, N, 90)]),
       (26.4, 29.9, [('6.700 metros:', G, A, 110), ('encontraron fósiles', B, N, 90), ('de plancton microscópico', B, N, 90)]),
       (30.8, 34.3, [('8.849 metros:', G, A, 110), ('un Everest entero', B, N, 90), ('puesto al revés', B, N, 90)]),
       (35.2, 38.7, [('10.935 metros:', G, A, 110), ('más hondo que el fondo', B, N, 90), ('de la fosa de las Marianas', B, N, 90)]),
       (40.0, 44.0, [('12.262 METROS', G, A, 150), ('y la roca está', B, N, 92), ('a 180 grados', RJ, A, 130)]),
       (44.4, 48.2, [('¿Por qué pararon?', B, N, 92), ('Con ese calor la roca', G, A, 104), ('se volvía casi plástica', G, A, 104)]),
       (48.6, 52.4, [('¿Cabe una persona?', B, N, 92), ('NO: el agujero', G, A, 120), ('mide 23 cm', G, A, 150)]),
       (52.8, 56.8, [('¿Y los «gritos', B, N, 92), ('del infierno»?', B, N, 92), ('Un bulo de 1989', G, A, 124)]),
       (57.6, 63.4, [('Y todo esto es solo', B, N, 92), ('el 0,2 % del camino', G, A, 120), ('al centro de la Tierra', B, N, 92)]),
       (63.8, 70.1, [('SÍGUENOS', G, A, 196), ('para más vídeos así', B, N, 100)]),
       (66.4, 70.1, [('¿A dónde bajamos mañana?', G, N, 84)])]
YD = {14: 1240, 15: 1520}; YC, XI, XD = 1330, 72, 868
def es(v): return f'{v:,.0f}'.replace(',', '.')
eo = lambda k: 1 - (1 - min(1, max(0, k))) ** 3
@lru_cache(None)
def bloque(i):
    Lns = CAP[i][2]; Rr = []; T = []; tot = 0
    for s, c, f, z in Lns:
        while Fo(f, z).getlength(s) > XD - XI: z -= 2
        T.append((s, c, Fo(f, z), z)); tot += int(z * 1.03)
    y = YD.get(i, YC) - tot // 2; n = 0
    for s, c, f, z in T:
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
        if i != 15: im.alpha_composite(fade(velo(tot, YD.get(i, YC)), out * (1 if a == 0 else eo((t - a) / .35))))
    for i, a, b, Rr, tot, out in act:
        for w, x, y, n in Rr:
            k = 1 if a == 0 else eo((t - a - n * .06) / .28)
            if k > 0: im.alpha_composite(fade(w, k * out), (max(0, x), y + int((1 - k) * 34 - (1 - out) * 14)))

# ---------------- marcador
@lru_cache(None)
def sombra_hud():
    y, x = np.mgrid[0:520, 0:W].astype(np.float32); m = np.exp(-((x - 270) / 420) ** 4 - ((y - 340) / 165) ** 2) * 150
    return Image.fromarray(np.dstack([np.zeros_like(m)] * 3 + [m]).astype(np.uint8), 'RGBA').filter(ImageFilter.GaussianBlur(30))
def hud(im, t, z):
    on = sm(4.6, 5.4, t) * (1 - sm(57.2, 57.8, t))
    if on <= 0: return
    o = Image.new('RGBA', (W, 520), (0, 0, 0, 0)); o.alpha_composite(sombra_hud()); d = ImageDraw.Draw(o); X, Y = 72, 232
    C = tuple(int(a + (b - a) * min(1, max(0, (temp(z) - 60) / 120))) for a, b in zip((150, 232, 255), (255, 150, 80)))
    d.rectangle((X, Y - 26, X + 7, Y + 2), fill=C + (255,)); d.text((X + 20, Y + 3), 'PROFUNDIDAD', font=Fo(CS, 34), fill=C + (255,), anchor='ls')
    s = es(z) + ' m'; f = Fo(CH, 100); x = X; w0 = f.getlength('0')
    for ch in s:
        cw = w0 if ch.isdigit() else f.getlength(ch); d.text((x + (cw - f.getlength(ch)) / 2 if ch.isdigit() else x, Y + 108), ch, font=f, fill=(255, 255, 255, 255), anchor='ls', stroke_width=2, stroke_fill=(0, 0, 0, 160)); x += cw
    for j, (lb, v) in enumerate([('TEMPERATURA', f'≈ {temp(z):.0f} °C'), ('PRESIÓN', f'≈ {es(pres(z))} bar')]):
        yy = Y + 170 + j * 54; d.text((X, yy), lb, font=Fo(CS, 32), fill=(200, 210, 220, 230), anchor='ls', stroke_width=2, stroke_fill=(0, 0, 0, 140))
        d.text((X + 270, yy), v, font=Fo(CH, 40), fill=(C if j == 0 else (255, 255, 255)) + (255,), anchor='ls', stroke_width=2, stroke_fill=(0, 0, 0, 140))
    d.text((X, Y + 272), 'Recreación con datos reales · sonido recreado', font=Fo(CS, 24), fill=(190, 190, 200, 170), anchor='ls')
    # regla: cuánto llevamos de los 12.262 m
    x0, y0, y1 = 1010, 300, 1080; d.line((x0, y0, x0, y1), fill=(255, 255, 255, 90), width=3)
    for k in range(0, 13): yy = y0 + (y1 - y0) * k / 12.262; d.line((x0 - (14 if k % 4 == 0 else 7), yy, x0, yy), fill=(255, 255, 255, 120), width=2)
    yy = y0 + (y1 - y0) * min(z, 12262) / 12262; d.polygon([(x0 - 6, yy), (x0 - 26, yy - 11), (x0 - 26, yy + 11)], fill=C + (255,)); d.text((x0 - 32, yy), f'{z / 1000:.1f} km', font=Fo(CS, 24), fill=C + (255,), anchor='rm')
    d.text((x0, y1 + 30), '12,3 km', font=Fo(CS, 22), fill=(255, 255, 255, 150), anchor='mm')
    im.alpha_composite(fade(o, on), (0, 0))

# ---------------- marcas en la roca: iconos dibujados a mano (línea dorada con brillo)
def icono(nombre, s=4):
    im = Image.new('L', (260 * s, 200 * s), 0); d = ImageDraw.Draw(im); w = 5 * s
    P = lambda *q: [(x * s, y * s) for x, y in zip(q[::2], q[1::2])]
    if nombre == 'metro':
        d.rounded_rectangle((40 * s, 50 * s, 220 * s, 150 * s), 22 * s, outline=255, width=w); d.line(P(40, 95, 220, 95), fill=255, width=w // 2)
        for x in (60, 105, 150): d.rounded_rectangle((x * s, 62 * s, (x + 35) * s, 88 * s), 5 * s, outline=255, width=w // 2)
        d.line(P(20, 172, 240, 172), fill=255, width=w); d.ellipse((70 * s, 142 * s, 98 * s, 170 * s), outline=255, width=w); d.ellipse((162 * s, 142 * s, 190 * s, 170 * s), outline=255, width=w)
    if nombre == 'torre':
        d.line(P(130, 6, 130, 30), fill=255, width=w // 2); d.polygon(P(122, 30, 138, 30, 146, 60, 152, 100, 158, 140, 164, 194, 96, 194, 102, 140, 108, 100, 114, 60), outline=255, width=w)
        for y in (60, 100, 140): d.line(P(104, y, 156, y), fill=255, width=w // 2)
    if nombre == 'titanic':
        d.polygon(P(10, 120, 250, 120, 232, 168, 34, 168), outline=255, width=w); d.line(P(40, 120, 40, 100, 220, 100, 220, 120), fill=255, width=w)
        for x in (70, 110, 150, 190): d.polygon(P(x, 100, x + 6, 50, x + 24, 50, x + 22, 100), outline=255, width=w // 2)
        for x in range(30, 230, 16): d.ellipse((x * s, 136 * s, (x + 5) * s, 141 * s), fill=255)
    if nombre == 'mina':
        d.line(P(60, 194, 130, 20, 200, 194), fill=255, width=w); d.line(P(85, 130, 175, 130), fill=255, width=w // 2); d.line(P(100, 90, 160, 90), fill=255, width=w // 2)
        d.ellipse((108 * s, 6 * s, 152 * s, 50 * s), outline=255, width=w); d.line(P(130, 50, 130, 194), fill=255, width=w // 3)
    if nombre == 'fosil':
        th = np.linspace(0, 5.2 * np.pi, 220); r = 4 + 9.5 * th
        d.line([(int((130 + r_ * math.cos(a) * .95) * s), int((100 + r_ * math.sin(a) * .95) * s)) for a, r_ in zip(th, r)], fill=255, width=w, joint='curve')
        for a, r_ in zip(th[20::12], r[20::12]): d.line(((130 + (r_ - 7) * math.cos(a) * .95) * s, (100 + (r_ - 7) * math.sin(a) * .95) * s, (130 + (r_ + 7) * math.cos(a) * .95) * s, (100 + (r_ + 7) * math.sin(a) * .95) * s), fill=255, width=w // 2)
    if nombre == 'everest':
        d.polygon(P(10, 190, 100, 40, 128, 70, 150, 18, 250, 190), outline=255, width=w); d.line(P(78, 78, 100, 92, 116, 76, 136, 96, 150, 72, 170, 92, 188, 84), fill=255, width=w // 2)
    if nombre == 'mar':
        for k in range(3):
            y = 40 + k * 34; d.line([(int((10 + x) * s), int((y + 10 * math.sin(x / 18)) * s)) for x in range(0, 240, 3)], fill=255, width=w if k == 0 else w // 2)
        d.line(P(130, 120, 130, 186), fill=255, width=w); d.polygon(P(112, 168, 148, 168, 130, 194), fill=255)
    if nombre == 'broca':
        d.line(P(130, 6, 130, 70), fill=255, width=w); d.polygon(P(100, 70, 160, 70, 160, 120, 130, 194, 100, 120), outline=255, width=w)
        for y in (90, 110, 130): d.line(P(104, y, 156, y + 18), fill=255, width=w // 2)
    a = im.resize((260, 200), Image.LANCZOS); g = a.filter(ImageFilter.GaussianBlur(9))
    o = Image.new('RGBA', a.size, G + (0,)); o.putalpha(Image.fromarray(np.clip(np.asarray(a) * 1.0 + np.asarray(g) * .9, 0, 255).astype(np.uint8))); return o
ICO = lru_cache(None)(icono)
MARK = [(1300, '105 m', 'METRO MÁS PROFUNDO', 'metro', 1), (2900, '828 m', 'BURJ KHALIFA', 'torre', 0), (4600, '3.800 m', 'TITANIC', 'titanic', 1),
        (5600, '4.000 m', 'MINA MÁS PROFUNDA', 'mina', 0), (7300, '6.700 m', 'FÓSILES', 'fosil', 1), (9000, '8.849 m', 'EVEREST', 'everest', 0),
        (10700, '10.935 m', 'FOSA DE LAS MARIANAS', 'mar', 1), (12300, '12.262 m', 'FONDO DEL POZO', 'broca', 0)]
@lru_cache(None)
def etiqueta(i):
    u, dep, nom, ic, lado = MARK[i]; im = Image.new('RGBA', (W, 400), (0, 0, 0, 0)); d = ImageDraw.Draw(im); y = 260
    for x in range(64, W - 64, 26):
        if abs(x + 7 - BX) > BR + 16: d.line((x, y, x + 14, y), fill=(255, 220, 150, 170), width=3)
    cx = 790 if lado else 290; im.alpha_composite(ICO(ic), (cx - 130, y - 236 + 10))
    sh = Image.new('L', im.size, 0); ds = ImageDraw.Draw(sh)
    for (tx, ty, s, f, c) in [(cx, y + 42, dep, Fo(CH, 46), G), (cx, y + 88, nom, Fo(A, 42), B)]: ds.text((tx, ty), s, font=f, fill=255, anchor='mm', stroke_width=5)
    sd = Image.new('RGBA', im.size, (0, 0, 0, 0)); sd.putalpha(sh.filter(ImageFilter.GaussianBlur(6)).point(lambda v: int(v * .8))); im.alpha_composite(sd)
    d.text((cx, y + 42), dep, font=Fo(CH, 46), fill=G + (255,), anchor='mm'); d.text((cx, y + 88), nom, font=Fo(A, 42), fill=B + (255,), anchor='mm')
    return im

# ---------------- sonda
@lru_cache(None)
def sonda():
    s = 4; im = Image.new('RGBA', (60 * s, 120 * s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for k in range(30):   # cuerpo metálico con brillo cilíndrico
        x = 13 + k; v = math.sin((k + .5) / 30 * math.pi) ** 1.5; g = int(70 + 150 * v * (1 if k < 18 else .6))
        d.line((x * s, 22 * s, x * s, 92 * s), fill=(g, g, int(g * 1.04), 255), width=s)
    d.pieslice((13 * s, 6 * s, 43 * s, 38 * s), 180, 360, fill=(190, 190, 196, 255)); d.rectangle((13 * s, 52 * s, 43 * s, 60 * s), fill=(214, 160, 60, 255))
    d.polygon([(13 * s, 80 * s), (5 * s, 98 * s), (13 * s, 92 * s)], fill=(120, 120, 126, 255)); d.polygon([(43 * s, 80 * s), (51 * s, 98 * s), (43 * s, 92 * s)], fill=(90, 90, 96, 255))
    d.ellipse((20 * s, 88 * s, 36 * s, 100 * s), fill=(255, 250, 230, 255))
    return im.resize((60, 120), Image.LANCZOS)

# ---------------- la Tierra en corte (final)
@lru_cache(None)
def estrellas():
    r = np.random.default_rng(5); o = np.zeros((H, W, 3), np.float32)
    for _ in range(1600):
        x, y = r.integers(0, W), r.integers(0, H); b = r.pareto(2.5) * .15 + .03; o[y, x] += b
    return cv2.GaussianBlur(o, (0, 0), .7) * 2.2
def tierra(t):
    q = sm(57.3, 62.6, t); RE = 6371.0
    s = math.exp(math.log(1600 / 12.3) * (1 - q) + math.log(380 / RE) * q)   # píxeles por km
    ytop = 300 * (1 - q) + 330 * q           # el pozo arranca arriba del disco
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32); kx = (X - BX) / s; ky = (Y - ytop) / s; r = np.hypot(kx, RE - ky) if True else 0
    r = np.hypot(kx, ky - RE)
    o = estrellas().copy() * q
    a = np.arctan2(kx, RE - ky)
    n = cv2.resize(np.random.default_rng(2).normal(size=(320, 180)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    c = np.zeros((H, W, 3), np.float32)
    layers = [(RE, RE - 35, (.36, .27, .21), (.22, .16, .12)), (RE - 35, 3480, (.95, .40, .10), (.62, .12, .04)), (3480, 1220, (1.25, .78, .22), (1.05, .52, .10)), (1220, 0, (1.6, 1.35, .80), (1.45, 1.1, .50))]
    for r1, r0, c1, c0 in layers:
        m = ((r <= r1) & (r > r0)).astype(np.float32); k = np.clip((r - r0) / max(1, r1 - r0), 0, 1)[..., None]
        c += m[..., None] * (np.array(c0) * (1 - k) + np.array(c1) * k) * (1 + .06 * n[..., None])
    edge = np.clip((RE - r) * s + .5, 0, 1)[..., None]
    atm = np.exp(-np.clip((r - RE) * s, 0, None) / 10) * (r > RE) * q
    o = o * (1 - edge) + c * edge + atm[..., None] * np.array([.15, .35, .9])
    # el pozo: línea roja (sale del borde superior)
    m = (np.abs(kx) * s < max(2.0, BR * (1 - q))) & (ky >= 0) & (ky < 12.262)
    o[m] = o[m] * .2 + np.array([2.2, .5, .2])
    gl = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 6) * q * 3; o += gl[..., None] * np.array([1.0, .3, .1])
    return o, s, ytop

# ---------------- cuadro
MUNDO = None
def cuadro(T):
    global MUNDO
    if MUNDO is None: MUNDO = mundo()
    img, gri = MUNDO
    uc = ucam(T); z = float(zf(max(0, uc))); v = vel(T)
    shake = 0
    if T > IMPACTO: shake = math.exp(-(T - IMPACTO) / .25) * 16 * math.sin(T * 90)
    r0 = int(round(uc - PY + USKY + shake))
    rows = np.clip(np.arange(r0, r0 + H), 0, img.shape[0] - 1)
    fr = img[rows].astype(np.float32) / 255 * 1.5 * (.62 if uc > -60 else 1.0) ** float(np.clip((uc + 300) / 300, 0, 1)); g = gri[rows].astype(np.float32) / 255
    # desenfoque de movimiento a alta velocidad
    k = int(min(60, abs(v) / FPS * .7))
    if k > 2: fr = cv2.blur(fr, (1, k)); g = cv2.blur(g, (1, k))
    u = (rows - USKY).astype(np.float32)[:, None]; zz = zf(np.clip(u, 0, None))
    # calor: las grietas brillan y la roca se tiñe
    heat = np.clip((temp(zz) - 70) / 110, 0, 1) * (u > 0)
    fr = fr * (1 + heat[..., None] * np.array([.25, .02, -.15])) + (g * heat)[..., None] ** 1.3 * np.array([1.6, .42, .08]) * (.85 + .3 * math.sin(T * 3.1))
    if T > 40.5:   # aire caliente que tiembla en el fondo
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); a = sm(40.5, 44, T) * 3.2
        fr = cv2.remap(fr, xx + a * np.sin(yy / 23 + T * 7), yy + a * .6 * np.sin(xx / 31 + T * 5), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    # aurora boreal (solo mientras se ve el cielo)
    if uc < 1200:
        ys = int(min(H, max(0, PY - uc - 20)))
        if ys > 0:
            yy, xx = np.mgrid[0:ys, 0:W].astype(np.float32); uy = yy - PY + uc
            cen = -1150 + 160 * np.sin(xx / 260 + T * .23) + 70 * np.sin(xx / 97 - T * .5)
            dd = (uy - cen) / 330; cur = np.exp(-np.clip(dd, 0, None) ** 2 * 3) * np.exp(-np.clip(-dd, 0, None) ** 2 * .7)
            rays = .55 + .45 * np.sin(xx / 9 + 3 * np.sin(xx / 70 + T * .8)) * np.sin(xx / 23 - T * .6)
            m = (cur * rays * (.7 + .3 * np.sin(xx / 180 + T * .4)))[..., None]
            fr[:ys] += m * (np.array([.10, .95, .45]) * np.clip(1 + dd, 0, 1)[..., None] + np.array([.55, .10, .55]) * np.clip(-dd - .3, 0, 1)[..., None]) * .55
    # sonda + su foco (ilumina el pozo hacia abajo)
    if T < PROBE_IN[0]: py = None
    else: py = PY + (1 - eo((T - PROBE_IN[0]) / (PROBE_IN[1] - PROBE_IN[0]))) * -900 if T < PROBE_IN[1] else PY
    if T > IMPACTO: py = PY + 56 * sm(IMPACTO - .1, IMPACTO, T)
    if py is not None and T < 57.6:
        yy = np.arange(H, dtype=np.float32)[:, None]; xx = np.arange(W, dtype=np.float32)[None]
        cone = np.clip((yy - py - 40) / 600 + 1e-3, 0, 1); beam = np.exp(-(yy - py - 40).clip(0) / 520) * (yy > py + 40) * np.exp(-((xx - BX) / (BR * (1.0 + 1.6 * cone))) ** 2)
        fr += beam[..., None] * np.array([1.0, .92, .78]) * .9
        glow = np.exp(-((xx - BX) ** 2 + (yy - py - 50) ** 2) / (2 * 26 ** 2)) * 1.4; fr += glow[..., None] * np.array([1, .9, .7])
    # polvo en suspensión (paralaje)
    pr = np.random.default_rng(8); n = 220; px_ = pr.uniform(0, W, n); pu = pr.uniform(0, H * 3, n); ps = pr.uniform(.8, 2.4, n); pb = pr.uniform(.05, .35, n)
    lay = np.zeros((H, W), np.float32); sy = (pu - uc * 1.35) % (H * 3) - H * .5
    for x, y, s_, b in zip(px_, sy, ps, pb):
        if 0 <= y < H: cv2.circle(lay, (int(x * 4), int(y * 4)), max(1, int(s_ * 4)), float(b), -1, cv2.LINE_AA, 2)
    lay = cv2.blur(lay, (1, max(1, k))) if k > 2 else lay; fr += cv2.GaussianBlur(lay, (0, 0), 1.0)[..., None] * (np.array([1, .9, .75]) if z < 8000 else np.array([1.3, .6, .25])) * (uc > 0)
    # final: la Tierra
    q = sm(56.9, 57.8, T)
    if q > 0:
        o2, s2, yt = tierra(T); fr = fr * (1 - q) + o2 * q
    # tono, viñeta, grano
    x = np.maximum(fr, 0) * 1.05; x = x * (2.51 * x + .03) / (x * (2.43 * x + .59) + .14); x = np.clip(x, 0, 1) ** (1 / 2.2)
    if not hasattr(cuadro, 'vg'):
        yy, xx = np.mgrid[0:H, 0:W]; cuadro.vg = (1 - .42 * np.clip(np.hypot((xx - W / 2) / W * 1.1, (yy - H / 2) / H) * 1.5 - .3, 0, 1) ** 1.6)[..., None].astype(np.float32)
    x = x * cuadro.vg + np.random.default_rng(int(T * FPS)).normal(size=(H, W, 1)).astype(np.float32) * .012
    im = Image.fromarray((np.clip(x, 0, 1) * 255 + .5).astype(np.uint8)).convert('RGBA')
    # sonda encima del brillo
    if py is not None and T < 57.6: im.alpha_composite(sonda(), (BX - 30, int(py) - 60))
    # marcas
    if T < 57.6:
        for i, m in enumerate(MARK):
            yy = PY + (m[0] - uc) - 260 + shake
            if -400 < yy < H:
                a = sm(PY + 700, PY + 250, PY + (m[0] - uc)) * (1 - sm(57.0, 57.5, T));
                if a > 0: im.alpha_composite(fade(etiqueta(i), a), (0, int(yy)))
        if 48.6 < T < 52.6:   # cota de 23 cm
            a = sm(48.8, 49.3, T) * (1 - sm(52.2, 52.6, T)); o = Image.new('RGBA', (W, 200), (0, 0, 0, 0)); d = ImageDraw.Draw(o); y = 100
            d.line((BX - BR, y, BX + BR, y), fill=G + (255,), width=3); d.line((BX - BR, y - 18, BX - BR, y + 18), fill=G + (255,), width=3); d.line((BX + BR, y - 18, BX + BR, y + 18), fill=G + (255,), width=3)
            d.text((BX + BR + 22, y), '23 cm', font=Fo(CH, 56), fill=G + (255,), anchor='lm', stroke_width=3, stroke_fill=(0, 0, 0, 200)); im.alpha_composite(fade(o, a), (0, PY - 300))
    else:
        o2, s2, yt = tierra(T); a = sm(61.6, 62.6, T)
        if a > 0:
            o = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o); cy = yt + 6371 * s2
            for rr, txt in [(6371 - 18, 'CORTEZA'), (4900, 'MANTO'), (2350, 'NÚCLEO EXTERNO'), (600, 'NÚCLEO INTERNO')]:
                y = cy - rr * s2; d.line((BX - 10, y, 330, y), fill=(255, 255, 255, 140), width=2); d.text((320, y), txt, font=Fo(CS, 30), fill=(255, 255, 255, 235), anchor='rm', stroke_width=2, stroke_fill=(0, 0, 0, 160))
            d.text((BX + 16, yt - 14), 'Kola: 12 km', font=Fo(CH, 34), fill=G + (255,), anchor='lb', stroke_width=3, stroke_fill=(0, 0, 0, 180))
            d.line((BX, yt + 40, BX, cy), fill=(255, 255, 255, 90), width=2); d.text((BX + 18, (yt + cy) / 2 + 60), '6.371 km', font=Fo(CH, 40), fill=(255, 255, 255, 240), anchor='lm', stroke_width=2, stroke_fill=(0, 0, 0, 180)); d.text((BX + 18, (yt + cy) / 2 + 104), 'hasta el centro', font=Fo(CS, 30), fill=(255, 255, 255, 230), anchor='lm', stroke_width=2, stroke_fill=(0, 0, 0, 180))
            im.alpha_composite(fade(o, a))
    hud(im, T, z)
    rotulos(im, T)
    return np.asarray(im.convert('RGB'))

# ---------------- sonido (sin música: ambiente, roca, golpes)
def audio():
    sr = 48000; n = int(DUR * sr); t = np.arange(n) / sr; r = np.random.default_rng(1)
    def lp(x, fc):
        a = math.exp(-2 * math.pi * fc / sr); y = np.empty_like(x); s = 0.
        from scipy.signal import lfilter
        return lfilter([1 - a], [1, -a], x)
    from scipy.signal import butter, sosfilt
    bp = lambda x, lo, hi: sosfilt(butter(2, [lo, hi], 'band', fs=sr, output='sos'), x)
    T = np.linspace(0, DUR, 2101); U = np.array([ucam(x) for x in T]); Z = zf(np.clip(U, 0, None)); V = np.abs(np.gradient(U, T))
    zt = np.interp(t, T, Z); vt = np.interp(t, T, V)
    out = np.zeros((n, 2))
    # viento polar al principio
    wn = bp(r.normal(size=n), 300, 2400) * (.18 + .1 * np.sin(t * .7)) * np.interp(t, [0, 4, 6.5, 8], [1, 1, .2, 0])
    out += np.stack([wn, np.roll(wn, 900)], 1)
    # zumbido de la tierra: graves que crecen con la profundidad
    br = lp(r.normal(size=n), 120) * 6; dep = np.clip(zt / 12262, 0, 1); und = np.interp(t, [4, 6.5], [0, 1])
    dr = br * (.15 + .45 * dep) * und + np.sin(2 * np.pi * np.cumsum(38 + 14 * dep) / sr) * .10 * und * (.4 + .6 * dep)
    out += dr[:, None]
    # rozamiento / caída rápida
    wh = bp(r.normal(size=n), 250, 3500) * np.clip(vt / 2200, 0, 1.2) ** 1.3 * .55
    out += np.stack([wh, np.roll(wh, 400)], 1)
    # crujidos de roca
    cr = np.zeros(n); k = 0
    while k < n:
        k += int(r.exponential(sr * (.9 - .55 * dep[min(k, n - 1)])));
        if 4.5 * sr < k < n - 600 and t[min(k, n - 1)] < 57: L = r.integers(80, 600); cr[k:k + L] += r.normal(size=len(cr[k:k + L])) * np.exp(-np.arange(len(cr[k:k + L])) / (L / 4)) * r.uniform(.05, .3)
    cr = bp(cr, 500, 6000); out += np.stack([cr * r.uniform(.4, 1), np.roll(cr, 300) * r.uniform(.4, 1)], 1)
    # golpe suave en cada marca
    for a, b, L in CAP[2:9]:
        i = int(a * sr); L_ = int(.9 * sr); e = np.exp(-np.arange(L_) / (.18 * sr)); th = np.sin(2 * np.pi * (52 + 30 * np.exp(-np.arange(L_) / 2400)) * np.arange(L_) / sr) * e * .55
        out[i:i + L_] += th[:, None]
    # impacto contra el fondo
    i = int(IMPACTO * sr); L_ = int(2.5 * sr); e = np.exp(-np.arange(L_) / (.35 * sr)); x = np.sin(2 * np.pi * 34 * np.arange(L_) / sr) * e * 1.1 + lp(r.normal(size=L_), 400) * e * 3
    out[i:i + L_] += x[:, None]; deb = bp(r.normal(size=L_), 800, 5000) * np.exp(-np.arange(L_) / (.6 * sr)) * .25; out[i:i + L_] += np.stack([deb, np.roll(deb, 700)], 1)
    # siseo del calor en el fondo
    hs = bp(r.normal(size=n), 2500, 9000) * np.interp(t, [40, 43, 56, 57.4], [0, .09, .09, 0]); out += np.stack([hs, np.roll(hs, 1200)], 1)
    # «gritos del infierno»: silencio tenso, solo un grave que baja
    out *= np.interp(t, [52.6, 53.2, 56.4, 56.9], [1, .35, .35, 1])[:, None]
    gr = np.sin(2 * np.pi * np.cumsum(np.interp(t, [52.8, 56.8], [70, 34])) / sr) * np.interp(t, [52.8, 53.6, 56.2, 56.9], [0, .22, .22, 0]); out += gr[:, None]
    # salida al espacio: barrido largo y calma
    sw = bp(r.normal(size=n), 120, 1800) * np.interp(t, [56.8, 58.5, 62.5, 64], [0, .5, .15, 0]); out += np.stack([sw, np.roll(sw, 2000)], 1)
    pad = (np.sin(2 * np.pi * 55 * t) + .5 * np.sin(2 * np.pi * 82.5 * t) + .3 * np.sin(2 * np.pi * 110 * t)) * np.interp(t, [61, 64, 68.5, 70], [0, .10, .10, 0]); out += pad[:, None]
    out *= np.interp(t, [0, .15, DUR - .6, DUR], [0, 1, 1, 0])[:, None]
    out = out / np.abs(out).max() * .9
    import wave
    with wave.open('build/audio.wav', 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((out * 32767).astype(np.int16).tobytes())

if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'mundo': mundo()
    elif m == 'prueba':
        for x in sys.argv[2:]:
            import time; a = time.time(); im = cuadro(float(x)); cv2.imwrite(f'build/p_{float(x):05.1f}.jpg', im[..., ::-1], [1, 90]); print(x, round(time.time() - a, 2), flush=True)
    elif m == 'render':
        a, b, p, r = map(int, sys.argv[2:6]); os.makedirs('build/f', exist_ok=True)
        for n in range(a, b)[r::p]:
            q = f'build/f/{n:04d}.jpg'
            if not os.path.exists(q): cv2.imwrite(q + '.t.jpg', cuadro(n / FPS)[..., ::-1], [1, 95]); os.replace(q + '.t.jpg', q)
    elif m == 'audio': audio()
    elif m == 'montaje':
        os.makedirs('out', exist_ok=True)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', 'build/f/%04d.jpg', '-i', 'build/audio.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11',
                        '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', 'out/kola_reel.mp4'], check=True)
