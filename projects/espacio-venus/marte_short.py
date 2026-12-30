"""Si caes en Marte, ¿qué te mata primero? — short 9:16 sin voz, 38 s.
python3 marte_short.py prueba T…  ·  render ini fin paso resto  ·  audio  ·  montaje"""
import os, sys, math, subprocess, numpy as np, cv2
os.environ.setdefault('RH', '1280'); os.environ.setdefault('ASPECTO', '0.5625')
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from functools import lru_cache
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0, HERE)
W, H, FPS, DUR = 1080, 1920, 30, 44.0
SUBE = 38.6          # la cámara mira al cielo (38,6 → 39,8)
FD = HERE + '/../../assets/fonts/'
Fo = lru_cache(None)(lambda n, s: ImageFont.truetype(FD + n + '.ttf', s))
def sm(a, b, x): x = min(1, max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x)
BL, ORO, ROJO, AZ = (255, 255, 255), (255, 200, 70), (255, 95, 70), (130, 200, 255)
# (inicio, fin, [(texto, color, tamaño)])  — cada aparición lleva un clic
CAP = [(0.0, 3.0, [('Se abre la escotilla…', BL, 84), ('¿qué te mata primero?', ORO, 92)]),
       (3.2, 7.8, [('El aire de Marte', BL, 78), ('es el 0,6 % del nuestro', ORO, 84)]),
       (8.4, 13.6, [('Sin presión, tu saliva', BL, 80), ('HIERVE a 37 °C', ROJO, 104)]),
       (13.8, 18.6, [('Gravedad: 38 %', BL, 84), ('saltas casi 3× más alto', ORO, 80)]),
       (18.9, 24.0, [('En 15 segundos', BL, 92), ('pierdes el conocimiento', ROJO, 84)]),
       (24.2, 28.6, [('El frío, −63 °C,', AZ, 86), ('tardaría horas', BL, 84)]),
       (28.8, 32.8, [('La radiación, 100× más,', BL, 76), ('tardaría años', BL, 84)]),
       (33.0, 36.0, [('Te mata el aire.', ROJO, 92), ('Y lo último que ves…', BL, 80)]),
       (36.0, 38.8, [('un atardecer AZUL', AZ, 100)]),
       (39.6, 42.0, [('Y si miras arriba…', BL, 86), ('ese punto azul es la Tierra', AZ, 76)]),
       (42.1, 44.0, [('¿Sobrevivirías?', BL, 92), ('¿Qué planeta sigue?', ORO, 82)])]
CLICS = [a for a, b, L in CAP]
@lru_cache(None)
def palabra(s, c, z):
    f = Fo('Nunito-Black', z); l = f.getlength(s); P = 34; im = Image.new('RGBA', (int(l) + 2 * P, int(z * 1.4) + 2 * P), (0, 0, 0, 0)); m = Image.new('L', im.size, 0)
    ImageDraw.Draw(m).text((P, P + 5), s, font=f, fill=255, stroke_width=6); im.putalpha(m.filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * .9)))
    ImageDraw.Draw(im).text((P, P), s, font=f, fill=c + (255,), stroke_width=2, stroke_fill=(0, 0, 0, 150)); return im
def rotulos(im, t):
    for a, b, L in CAP:
        if not a <= t < b: continue
        out = min(1, (b - t) / .2) if b < DUR else 1; y = 330
        for j, (s, c, z) in enumerate(L):
            w = palabra(s, c, z); k = 1 if a == 0 and j == 0 else sm(0, 1, (t - a - j * .12) / .25)
            if k <= 0: continue
            sc = .85 + .15 * k; ww = w.resize((int(w.width * sc), int(w.height * sc))) if sc < .999 else w
            al = k * out
            if al < .995: ww = ww.copy(); ww.putalpha(ww.getchannel('A').point(lambda v: int(v * al)))
            im.alpha_composite(ww, (int(505 - ww.width / 2), int(y - (ww.height - w.height) / 2)))
            y += int(z * 1.12)
    f = Fo('Nunito-Black', 26); d = ImageDraw.Draw(im); s = 'Video creado con KometaSym.com'
    d.text((505 - f.getlength(s) / 2, 1440), s, font=f, fill=(255, 255, 255, 95))
def fbm(h, w, seed, oct=6):
    r = np.random.default_rng(seed); o = np.zeros((h, w), np.float32); a = 1.
    for k in range(oct):
        n = r.random((max(2, h >> (oct - k)), max(2, w >> (oct - k)))).astype(np.float32); o += cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC) * a; a *= .55
    o -= o.min(); return o / o.max()
@lru_cache(1)
def cielo_base():
    h4, w4 = H // 2, W // 2; yy, xx = np.mgrid[0:h4, 0:w4].astype(np.float32) * 2
    y = (yy / H)[..., None]
    c = np.array([.006, .008, .02], np.float32) * (1 - y) + np.array([.05, .08, .16], np.float32) * y ** 3     # noche marciana, azul cerca del horizonte
    # Vía Láctea: banda diagonal con polvo oscuro y núcleo cálido
    d = ((xx - 0) * (1500 - 250) - (yy - 1500) * (1080 - 0) * -1) / np.hypot(1250, 1080)
    d = (yy - (1500 - xx * 1.12)) * .67
    band = np.exp(-(d / 230) ** 2); core = np.exp(-(d / 110) ** 2) * np.exp(-((xx - 640) / 420) ** 2 - ((yy - 780) / 520) ** 2)
    n1 = fbm(h4, w4, 3); n2 = fbm(h4, w4, 7, 7); polvo = np.clip((n2 - .45) * 3, 0, 1) * np.exp(-(d / 70) ** 2)
    luz = (band * (.35 + .9 * n1 ** 2) + core * 1.6 * n1) * (1 - .85 * polvo)
    c += luz[..., None] * (np.array([.20, .21, .26], np.float32) + core[..., None] * np.array([.30, .20, .08], np.float32))
    c = cv2.resize(c, (W, H), interpolation=cv2.INTER_CUBIC); r = np.random.default_rng(11)
    dens = cv2.resize(band.astype(np.float32), (W, H))
    for lo, hi, sz in ((9000, .22, 1), (1800, .5, 1), (420, .9, 2), (60, 1.4, 3)):
        xs = r.integers(0, W, lo * 2); ys = r.integers(0, H, lo * 2); ok = r.random(lo * 2) < .35 + .65 * dens[ys, xs]; xs, ys = xs[ok][:lo], ys[ok][:lo]
        tint = r.random(len(xs))
        for x, yv, tt in zip(xs, ys, tint):
            v = r.uniform(.3, 1) * hi; col = (v, v * (.92 + .08 * tt), v * (.8 + .3 * tt)) if tt > .3 else (v * .8, v * .9, v * 1.15)
            cv2.circle(c, (int(x), int(yv)), sz - 1 if sz > 1 else 0, col, -1, cv2.LINE_AA)
    c = c + cv2.GaussianBlur(c, (0, 0), 2.5) * .7 + cv2.GaussianBlur(c, (0, 0), 12) * .4
    # horizonte: silueta del terreno con el último resplandor azul
    xs = np.arange(W); hz = (1690 + 40 * np.sin(xs * .004 + 1) + 22 * np.sin(xs * .013) + 9 * np.sin(xs * .05)).astype(int)
    Y = np.arange(H)[:, None]; glow = np.exp(-np.clip(hz[None] - Y, 0, None) / 160)[..., None] * np.array([.10, .20, .40], np.float32) * np.exp(-((xs[None] - 700) / 500) ** 2)[..., None]
    c = c + glow; m = (Y >= hz[None])[..., None]; c = np.where(m, np.array([.022, .017, .016], np.float32) + glow * .15, c)
    return c.astype(np.float32)
@lru_cache(1)
def luna_tex():
    m = cv2.imread('/tmp/claude-0/s/074450258894/scratchpad/tex/2k_moon.jpg', 0); m = m[300:700, 600:1000] if m is not None else np.full((400, 400), 128, np.uint8)
    return (cv2.resize(m, (180, 180)).astype(np.float32) / 128) ** 1.3
def cielo(T):
    c = cielo_base().copy(); u = T - SUBE
    # Fobos: luna irregular en fase creciente, se mueve rápido (da 3 vueltas al día)
    fx, fy, fr = 830 - u * 7, 860, 66; yy, xx = np.mgrid[-90:90, -90:90].astype(np.float32); a = np.arctan2(yy, xx)
    rr = fr * (1 + .12 * np.sin(2 * a + .5) + .06 * np.sin(5 * a)); dsk = np.clip((rr - np.hypot(xx, yy)) / 1.5, 0, 1)
    luz = np.clip((xx * .8 - yy * .3) / fr + .35, 0, 1) ** 1.2; tx = luna_tex()
    col = np.array([.62, .55, .48], np.float32) * 1.6 * (luz * tx)[..., None]; y0, x0 = int(fy - 90), int(fx - 90)
    sl = c[y0:y0 + 180, x0:x0 + 180]; sl[:] = sl * (1 - dsk[..., None]) + col * dsk[..., None]
    # la Tierra: punto azul brillante con la Luna al lado
    ex, ey = 400, 1050
    for (x, y_, rad, v, cc) in ((ex, ey, 7, 2.4, (.55, .75, 1.2)), (ex + 26, ey - 10, 3, .9, (.9, .9, .9))):
        g = np.zeros((H, W, 3), np.float32); cv2.circle(g, (x, y_), rad, cc, -1, cv2.LINE_AA); c += g * v + cv2.GaussianBlur(g, (0, 0), 14) * v * 3
    if T > 40.2:
        k = sm(40.2, 40.7, T); cv2.circle(c, (ex, ey), int(60 + 8 * math.sin(T * 4)), (.5 * k, .8 * k, 1.1 * k), 3, cv2.LINE_AA)
        im = Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(im)
        d.text((ex, ey + 100), 'LA TIERRA', font=Fo('Nunito-Black', 40), fill=(150, 205, 255), anchor='ms'); d.text((fx, fy + 125), 'FOBOS', font=Fo('Nunito-Black', 36), fill=(220, 200, 180), anchor='ms')
        c = np.asarray(im).astype(np.float32) / 255
    return c
@lru_cache(1)
def nave():
    """interior de la nave: chapa con paneles, remaches y bandas de peligro; hueco circular de la escotilla"""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); n = fbm(H // 4, W // 4, 21); n = cv2.resize(n, (W, H))
    base = (.09 + .07 * (1 - np.hypot(xx - 540, yy - 900) / 1300) + .04 * n)[..., None] * np.array([.78, .84, .92], np.float32)
    for y0 in range(120, H, 300): base[y0:y0 + 4] *= .45; base[y0 + 4:y0 + 7] *= 1.3
    for x0 in (90, 990):
        for y0 in range(160, H, 120): cv2.circle(base, (x0, y0), 7, (.55, .58, .62), -1, cv2.LINE_AA)
    r = np.hypot(xx - 540, yy - 930); hueco = np.clip((455 - r) / 2, 0, 1)
    bis = np.clip(-((xx - 540) * .6 + (yy - 930) * .8) / np.maximum(r, 1), -1, 1)              # bisel: luz arriba-izquierda
    aro = np.exp(-((r - 488) / 34) ** 2)[..., None] * (np.array([.30, .32, .36], np.float32) + (bis * .22)[..., None]); base = base + aro
    base = base * (1 - .6 * np.exp(-((r - 462) / 10) ** 2))[..., None]                         # sombra interior del borde
    ang = np.arctan2(yy - 930, xx - 540); raya = ((np.floor(ang / .14) % 2) == 0)[..., None] * (np.abs(r - 540) < 9)[..., None]
    base = np.where(raya, np.array([.85, .65, .08], np.float32), base)
    return base.astype(np.float32), hueco[..., None].astype(np.float32)
@lru_cache(1)
def nave_luz():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); return np.exp(-((yy - 60) / 700) ** 2)[..., None].astype(np.float32)
def puertas(T):
    ab = sm(.45, 1.55, T); g = np.zeros((H, W, 3), np.float32); m = np.zeros((H, W, 1), np.float32); sh = int(ab * 470)
    pan = np.linspace(.32, .22, W // 2, dtype=np.float32)[None, :, None] * np.array([.8, .85, .92], np.float32)
    L = np.broadcast_to(pan, (H, W // 2, 3)).copy(); L[:, -26:] = np.where((np.arange(H)[:, None] // 40 % 2 == 0)[..., None], np.array([.85, .65, .08], np.float32), np.array([.05, .05, .05], np.float32))
    for y0 in range(300, H, 260): L[y0:y0 + 5] *= .5
    R = L[:, ::-1]; xl = W // 2 - sh
    if xl > 0: g[:, :xl] = L[:, W // 2 - xl:]; m[:, :xl] = 1
    xr = W // 2 + sh
    if xr < W: g[:, xr:] = R[:, :W - xr]; m[:, xr:] = 1
    return g, m
def escotilla(x, T):
    if T >= 2.7: return x
    base, hueco = nave(); alarma = (.5 + .5 * math.sin(T * 14)) * (1 - sm(1.2, 1.8, T))
    base = base + np.array([.30, .02, .0], np.float32) * alarma * .45 * nave_luz()
    g, m = puertas(T); m = m * (1 - sm(1.6, 2.0, T)); x2 = x * (1 - m) + g * m
    k = sm(1.7, 2.7, T); s_ = 1 + 2.2 * k                                    # te asomas y saltas: el marco se agranda y se va
    if s_ > 1.001:
        M = cv2.getRotationMatrix2D((540, 930), 0, s_); base = cv2.warpAffine(base, M, (W, H)); hueco = cv2.warpAffine(hueco, M, (W, H), borderValue=1)[..., None]
    out = x2 * hueco + base * (1 - hueco)
    return out * (1 - k) + x * k if k > 0 else out
def cuadro(T):
    if T < 2.7:
        x = escotilla(suelo(3.2 + T * .4) * (1 - sm(1.9, 2.7, T)) + suelo(T) * sm(1.9, 2.7, T) if T > 1.9 else suelo(3.2 + T * .4), T)
        im = Image.fromarray((np.clip(x, 0, 1) * 255 + .5).astype(np.uint8)).convert('RGBA'); rotulos(im, T); return np.asarray(im.convert('RGB'))
    if T >= SUBE:
        k = sm(SUBE, SUBE + 1.2, T); cs = cielo(T)
        g = suelo(min(T, SUBE + 1.2)) if k < 1 else None
        if g is None: x = cs
        else:
            dy = int(k * H); x = np.zeros_like(cs); x[dy:] = g[:H - dy]; x[:dy] = cs[H - dy:]
            b = np.clip((np.arange(H) - dy + 120) / 240, 0, 1)[:, None, None]; up = np.roll(cs, dy, 0); x = x * b + (x * (1 - b) + up * 0) * (1 - b) if False else x
        x = x + np.random.default_rng(int(T * FPS)).normal(size=(H, W, 1)).astype(np.float32) * .008
        im = Image.fromarray((np.clip(x, 0, 1) * 255 + .5).astype(np.uint8)).convert('RGBA'); rotulos(im, T); return np.asarray(im.convert('RGB'))
    im = Image.fromarray((np.clip(suelo(T), 0, 1) * 255 + .5).astype(np.uint8)).convert('RGBA'); rotulos(im, T)
    return np.asarray(im.convert('RGB'))
def suelo(T):
    import marte as MA
    if not hasattr(MA.escena, 'vis'):      # sin marco de visor: nada de bordes negros
        h = int(os.environ['RH']); w = int(h * .5625) // 2 * 2; yy, xx = np.mgrid[0:h, 0:w]
        MA.escena.vis = np.ones((h, w, 1), np.float32); MA.escena.vg = (1 - .18 * np.clip(np.hypot((xx - w / 2) / w * 1.1, (yy - h / 2) / h) * 1.45 - .35, 0, 1) ** 1.5)[..., None].astype(np.float32)
    x = MA.escena(min(T, 36.5) if T < 36 else 36 + (T - 36) * .3)
    ta = sm(20, 34, min(T, 36)); lum = x.mean(2, keepdims=True); sat = x.max(2, keepdims=True) - x.min(2, keepdims=True)
    m = np.clip((lum - .55) / .35, 0, 1) * np.clip(1 - sat / .25, 0, 1)                 # cielo pálido
    hh, ww = x.shape[:2]; yy, xx = np.mgrid[0:hh, 0:ww]; d = np.hypot((xx - ww * .5) / ww, (yy - hh * .56) / hh)[..., None]
    azul = np.exp(-(d / .22) ** 2).astype(np.float32)                                     # halo azul alrededor del Sol
    cara = np.array([.93, .74, .55], np.float32) * (1 - ta) + np.array([.42, .30, .26], np.float32) * ta
    tgt = cara * lum * (1 - azul * ta) + np.array([.62, .82, 1.05], np.float32) * lum * azul * ta
    x = x * (1 - m * .75) + tgt * m * .75
    x = cv2.resize(x, (W, H), interpolation=cv2.INTER_LANCZOS4); x = x + (x - cv2.GaussianBlur(x, (0, 0), 1.6)) * .3
    x = x + np.random.default_rng(int(T * FPS)).normal(size=(H, W, 1)).astype(np.float32) * .008
    k = math.exp(-((T - 8.0) / .12) ** 2) * .25                     # destello al tocar suelo
    x = x * (1 + k) * (1 - .35 * sm(20, 24, T) * (1 - sm(24, 25, T)))  # se oscurece al perder el conocimiento
    return x
def audio():
    sys.path.insert(0, HERE + '/../voz-semanal/comun'); import sonido as S
    from scipy.signal import butter, sosfilt
    sr = S.SR; n = int(DUR * sr); t = np.arange(n) / sr; r = np.random.default_rng(3); out = np.zeros((n, 2))
    lp = lambda x, f: sosfilt(butter(2, f, 'low', fs=sr, output='sos'), x); bp = lambda x, a, b: sosfilt(butter(2, [a, b], 'band', fs=sr, output='sos'), x)
    env = lambda P: np.interp(t, [a for a, b in P], [b for a, b in P]); st = lambda x, d=900: np.stack([x, np.roll(x, d)], 1)
    def put(x, at, g=1.):
        i = int(at * sr); x = x if x.ndim == 2 else np.stack([x, x], 1); x = x[:n - i]; out[i:i + len(x)] += x * g
    out += st(lp(r.normal(size=n), 400) * 3 * env([(0, 0), (1.8, 0), (2.6, .6), (6, 1), (7.9, 1.1), (8.05, 0)]), 500)          # caída: viento que crece
    out += st(lp(r.normal(size=n), 160) * 2.5 * (1 + .4 * np.sin(t * .5)) * env([(8, 0), (8.6, .55), (38, .55), (40, .3), (44, .3)]), 2400)  # viento fino de Marte
    for k in range(4): put(np.sin(2 * np.pi * (880 if k % 2 == 0 else 660) * np.arange(int(.22 * sr)) / sr) * .25, .05 + k * .28)
    L = int(.5 * sr); put(lp(r.normal(size=L), 200) * np.exp(-np.arange(L) / (.08 * sr)) * 3, .45, .8)
    L = int(2.6 * sr); hs = bp(r.normal(size=L), 2000, 12000) * np.interp(np.arange(L) / sr, [0, .15, 1.2, 2.6], [0, 1.2, .7, 0]); put(np.stack([hs, np.roll(hs, 300)], 1), .5, .9)
    put(S.metalbajo(41.2, 3.6), 2.3, .9); put(S.metalbajo(41.2, 3.6), 8.0, 1.0); put(S.metalbajo(41.2, 3.6), 18.9, .8); put(S.metalbajo(41.2, 3.6), 33.0, .7); put(S.metalbajo(41.2, 3.6), SUBE + .3, .6); put(S.whoosh(1.2, 6, True), SUBE, .4)
    i = int(8 * sr); L = int(2 * sr); e = np.exp(-np.arange(L) / (.25 * sr)); put(lp(r.normal(size=L), 500) * e * 3, 8.0)   # tierra al aterrizar
    put(S.whoosh(.7, 4, True), 13.7, .5); put(lp(r.normal(size=int(1.2 * sr)), 400) * np.exp(-np.arange(int(1.2 * sr)) / (.2 * sr)) * 2, 14 + 2 * 4.5 / 3.71, .8)
    for k in range(int((24 - 19.2) / .78)): put(S.latido(.6), 19.2 + k * .78 * (1 - k * .02), .9)             # latido al perder el conocimiento
    out[int(19 * sr):int(24.5 * sr)] *= np.linspace(1, .55, int(5.5 * sr))[:, None] ** 1
    pad = (np.sin(2 * np.pi * 55 * t) + .5 * np.sin(2 * np.pi * 82.5 * t)) * env([(33, 0), (35, .08), (39, .10), (43, .10), (44, 0)]); out += pad[:, None]
    L = int(.03 * sr); q = np.arange(L)                                                                    # clic sutil en cada rótulo
    clic = (bp(r.normal(size=L), 2500, 9000) * .7 + np.sin(2 * np.pi * 3200 * q / sr)) * np.exp(-q / (.004 * sr))
    for a in CLICS: put(clic, a + .02, .35)
    out *= env([(0, 0), (.05, 1), (DUR - .5, 1), (DUR, 0)])[:, None]; out = out / np.abs(out).max() * .9
    import wave
    with wave.open('build/marte_base.wav', 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((out * 32767).astype(np.int16).tobytes())
if __name__ == '__main__':
    m = sys.argv[1]; os.makedirs('build/ms', exist_ok=True)
    if m == 'prueba':
        for x in sys.argv[2:]: cv2.imwrite(f'build/ms_{float(x):05.1f}.jpg', cuadro(float(x))[..., ::-1], [1, 88])
    elif m == 'render':
        a, b, p, r = map(int, sys.argv[2:6])
        for k in range(a, b)[r::p]:
            q = f'build/ms/{k:04d}.jpg'
            if not os.path.exists(q): cv2.imwrite(q + '.t.jpg', cuadro(k / FPS)[..., ::-1], [1, 95]); os.replace(q + '.t.jpg', q)
    elif m == 'audio': audio()
    elif m == 'montaje':
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', 'build/ms/%04d.jpg', '-i', 'build/marte_base.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000',
                        '-c:v', 'libx264', '-preset', 'slow', '-crf', '20', '-maxrate', '6M', '-bufsize', '12M', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', 'out/YSTT_Marte_QueTeMata.mp4'], check=True)
