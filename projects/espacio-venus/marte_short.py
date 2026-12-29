"""Si caes en Marte, ¿qué te mata primero? — short 9:16 sin voz, 38 s.
python3 marte_short.py prueba T…  ·  render ini fin paso resto  ·  audio  ·  montaje"""
import os, sys, math, subprocess, numpy as np, cv2
os.environ.setdefault('RH', '1280'); os.environ.setdefault('ASPECTO', '0.5625')
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from functools import lru_cache
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0, HERE)
W, H, FPS, DUR = 1080, 1920, 30, 38.0
FD = HERE + '/../../assets/fonts/'
Fo = lru_cache(None)(lambda n, s: ImageFont.truetype(FD + n + '.ttf', s))
def sm(a, b, x): x = min(1, max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x)
BL, ORO, ROJO, AZ = (255, 255, 255), (255, 200, 70), (255, 95, 70), (130, 200, 255)
# (inicio, fin, [(texto, color, tamaño)])  — cada aparición lleva un clic
CAP = [(0.0, 3.0, [('Si caes en Marte,', BL, 92), ('¿qué te mata primero?', ORO, 92)]),
       (3.2, 7.8, [('El aire de Marte', BL, 78), ('es el 0,6 % del nuestro', ORO, 84)]),
       (8.4, 13.6, [('Sin presión, tu saliva', BL, 80), ('HIERVE a 37 °C', ROJO, 104)]),
       (13.8, 18.6, [('Gravedad: 38 %', BL, 84), ('saltas casi 3× más alto', ORO, 80)]),
       (18.9, 24.0, [('En 15 segundos', BL, 92), ('pierdes el conocimiento', ROJO, 84)]),
       (24.2, 28.6, [('El frío, −63 °C,', AZ, 86), ('tardaría horas', BL, 84)]),
       (28.8, 32.8, [('La radiación, 100× más,', BL, 76), ('tardaría años', BL, 84)]),
       (33.0, 36.0, [('Te mata el aire.', ROJO, 92), ('Y lo último que ves…', BL, 80)]),
       (36.0, 38.0, [('un atardecer AZUL', AZ, 96), ('¿Qué planeta sigue?', ORO, 80)])]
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
def cuadro(T):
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
    im = Image.fromarray((np.clip(x, 0, 1) * 255 + .5).astype(np.uint8)).convert('RGBA'); rotulos(im, T)
    return np.asarray(im.convert('RGB'))
def audio():
    sys.path.insert(0, HERE + '/../voz-semanal/comun'); import sonido as S
    from scipy.signal import butter, sosfilt
    sr = S.SR; n = int(DUR * sr); t = np.arange(n) / sr; r = np.random.default_rng(3); out = np.zeros((n, 2))
    lp = lambda x, f: sosfilt(butter(2, f, 'low', fs=sr, output='sos'), x); bp = lambda x, a, b: sosfilt(butter(2, [a, b], 'band', fs=sr, output='sos'), x)
    env = lambda P: np.interp(t, [a for a, b in P], [b for a, b in P]); st = lambda x, d=900: np.stack([x, np.roll(x, d)], 1)
    def put(x, at, g=1.):
        i = int(at * sr); x = x if x.ndim == 2 else np.stack([x, x], 1); x = x[:n - i]; out[i:i + len(x)] += x * g
    out += st(lp(r.normal(size=n), 400) * 3 * env([(0, .5), (6, 1), (7.9, 1.1), (8.05, 0)]), 500)          # caída: viento que crece
    out += st(lp(r.normal(size=n), 160) * 2.5 * (1 + .4 * np.sin(t * .5)) * env([(8, 0), (8.6, .55), (36, .55), (38, 0)]), 2400)  # viento fino de Marte
    put(S.metalbajo(41.2, 3.6), 0, .9); put(S.metalbajo(41.2, 3.6), 8.0, 1.0); put(S.metalbajo(41.2, 3.6), 18.9, .8); put(S.metalbajo(41.2, 3.6), 33.0, .7)
    i = int(8 * sr); L = int(2 * sr); e = np.exp(-np.arange(L) / (.25 * sr)); put(lp(r.normal(size=L), 500) * e * 3, 8.0)   # tierra al aterrizar
    put(S.whoosh(.7, 4, True), 13.7, .5); put(lp(r.normal(size=int(1.2 * sr)), 400) * np.exp(-np.arange(int(1.2 * sr)) / (.2 * sr)) * 2, 14 + 2 * 4.5 / 3.71, .8)
    for k in range(int((24 - 19.2) / .78)): put(S.latido(.6), 19.2 + k * .78 * (1 - k * .02), .9)             # latido al perder el conocimiento
    out[int(19 * sr):int(24.5 * sr)] *= np.linspace(1, .55, int(5.5 * sr))[:, None] ** 1
    pad = (np.sin(2 * np.pi * 55 * t) + .5 * np.sin(2 * np.pi * 82.5 * t)) * env([(33, 0), (35, .08), (37.5, .08), (38, 0)]); out += pad[:, None]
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
