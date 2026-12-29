"""Gancho de apertura (≈6 s) para los vídeos largos: cortes rápidos de lo más espectacular, con empujes de zoom,
barridos con desenfoque de movimiento, golpes de sonido y una pregunta grande. Después entra el vídeo sin el arranque muerto.
python3 gancho.py v1|v2   -> build/{V}_gancho.mp4 (vídeo+audio) y build/{V}_corte.txt (segundo donde empieza el resto)"""
import os, sys, math, json, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.signal import butter, sosfilt
HERE = os.path.dirname(os.path.abspath(__file__)); FD = HERE + '/../../../assets/fonts/'
W, H, FPS, SR = 1920, 1080, 24, 48000
GO = (255, 200, 92); B = (255, 255, 255)
# (plano, fracción inicial, segundos, velocidad, texto grande, texto pequeño)
CLIPS = {
 'v1': [('ve', .30, 1.0, 1.6, 'EN UNO', 'te cocinas'), ('ju', .62, 1.0, 1.4, 'EN OTRO', 'te aplasta'),
        ('ne_diam', .45, 1.1, 1.0, 'EN OTRO', 'llueven diamantes'), ('pl_salto', .30, .9, 1.3, '', ''),
        ('sa_anillos', .40, 1.0, 1.0, '9 MUNDOS', 'UN SOLO TRAJE'), ('ma', .65, 1.2, 1.0, '¿EN CUÁL', 'SOBREVIVES?')],
 'v2': [('b_marte', .50, 1.0, 1.5, 'HAY QUE IRSE', 'de la Tierra'), ('d_ciudad', .50, 1.1, 1.0, 'CIUDADES', 'que flotan'),
        ('e_tunel', .55, .9, 1.6, '', ''), ('c_hielo', .45, 1.0, 1.0, 'HIELO', 'bajo tierra'),
        ('g_vuelo', .45, 1.0, 1.3, 'Y UN MUNDO', 'donde VOLAR'), ('f_sol', .60, 1.2, 1.0, '¿CUÁL', 'ELEGIRÍAS?')],
}
def F(n, s): return ImageFont.truetype(FD + n + '.ttf', s)
def sm(a, b, x): x = min(1, max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x)
def texto(t1, t2, k):
    """capa RGBA: palabra grande dorada + subtítulo blanco, entra con un pequeño golpe de escala"""
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    if not t1 and not t2: return im
    sc = 1.18 - .18 * (1 - (1 - min(1, k / .18)) ** 3); a = int(255 * min(1, k / .08))
    d = ImageDraw.Draw(im); y = H * .44
    for s, col, sz, dy in ((t1, GO, int(190 * sc), 0), (t2, B, int(92 * sc), 150 * sc)):
        if not s: continue
        f = F('BarlowCondensed-ExtraBold', sz)
        sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).text((W / 2, y + dy), s, font=f, fill=(0, 0, 0, int(a * .75)), anchor='mm')
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
        d.text((W / 2, y + dy), s, font=f, fill=col + (a,), anchor='mm', stroke_width=3, stroke_fill=(0, 0, 0, int(a * .5)))
    return im
def lee(V, p, fr):
    fs = sorted(os.listdir(f'{HERE}/build/{V}/{p}')); i = min(len(fs) - 1, max(0, int(fr)))
    return cv2.imread(f'{HERE}/build/{V}/{p}/{fs[i]}')[..., ::-1].astype(np.float32) / 255, len(fs)
def video(V):
    cl = CLIPS[V]; frames = []; cortes = []; t = 0.
    for j, (p, f0, d, v, t1, t2) in enumerate(cl):
        _, n = lee(V, p, 0); i0 = f0 * n; nf = int(round(d * FPS)); cortes.append(t)
        for k in range(nf):
            q = k / nf; im, _ = lee(V, p, i0 + k * v)
            z = 1.0 + .10 * q + .05 * (1 - min(1, k / 3)) ** 2                  # empuje de zoom continuo + golpe al entrar
            M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, z); im = cv2.warpAffine(im, M, (W, H), borderMode=cv2.BORDER_REFLECT)
            # barrido de entrada/salida: desenfoque de movimiento horizontal, sin destellos blancos
            wb = max(1 - k / 3, (k - (nf - 3)) / 3 if k >= nf - 3 and j < len(cl) - 1 else 0)
            if wb > 0:
                ks = int(4 + 120 * wb) | 1; im = cv2.blur(im, (ks, 1)); im = im * (1 + .25 * wb)
            im = np.clip(im * (1.04 + .1 * math.exp(-k / 2)), 0, 1)
            vg = frames and None
            lay = texto(t1, t2, k / FPS)
            o = Image.fromarray((im * 255 + .5).astype(np.uint8)).convert('RGBA'); o.alpha_composite(lay)
            frames.append(np.asarray(o.convert('RGB')))
        t += nf / FPS
    return frames, cortes, t
def audio(cortes, dur):
    n = int(dur * SR) + SR; t = np.arange(n) / SR; out = np.zeros((n, 2)); r = np.random.default_rng(9)
    lp = lambda x, f: sosfilt(butter(2, f, 'low', fs=SR, output='sos'), x); bp = lambda x, a, b: sosfilt(butter(2, [a, b], 'band', fs=SR, output='sos'), x)
    def put(x, at, pan=0.):
        i = int(at * SR); L = min(len(x), n - i)
        if L > 0: out[i:i + L, 0] += x[:L] * (1 - pan); out[i:i + L, 1] += x[:L] * (1 + pan)
    for j, c in enumerate(cortes):   # golpe grave + chasquido + barrido de aire en cada corte
        L = int(1.4 * SR); k = np.arange(L) / SR
        put((np.sin(2 * np.pi * (38 + 90 * np.exp(-k / .05)) * k) * 1.4 + lp(r.normal(size=L), 250) * 3 * np.exp(-k / .25)) * np.exp(-k / .45) * (1.3 if j == len(cortes) - 1 else 1), c)
        Lc = int(.06 * SR); put(bp(r.normal(size=Lc), 2000, 9000) * np.exp(-np.arange(Lc) / SR / .01) * .8, c)
        if j: Lw = int(.35 * SR); kw = np.arange(Lw) / SR; put(bp(r.normal(size=Lw), 400, 6000) * (kw / .35) ** 2 * .9, c - .35, .3 * (-1) ** j)
    # cama: subida tensa que crece hasta el último golpe
    rise = (bp(r.normal(size=n), 150, 3000) * .25 + np.sin(2 * np.pi * 55 * t) * .15) * np.clip(t / cortes[-1], 0, 1) ** 2 * (t < cortes[-1])
    out += rise[:, None]
    out = out / np.abs(out).max() * .9; return out.astype(np.float32)
if __name__ == '__main__':
    V = sys.argv[1]; fr, cortes, dur = video(V)
    tl = json.load(open(f'{HERE}/../voz/{V}_tl.json')); S = round(tl['frases'][0]['a'] - .5, 3)
    open(f'{HERE}/build/{V}_corte.txt', 'w').write(str(S))
    from scipy.io import wavfile
    a = audio(cortes, dur); wavfile.write(f'{HERE}/build/{V}_gancho.wav', SR, (a[:int(dur * SR)] * 32767).astype(np.int16))
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-i', f'{HERE}/build/{V}_gancho.wav', '-c:v', 'libx264', '-preset', 'fast', '-crf', '12', '-pix_fmt', 'yuv420p',
                          '-c:a', 'pcm_s16le', f'{HERE}/build/{V}_gancho.mov'], stdin=subprocess.PIPE)
    for f in fr: p.stdin.write(f.tobytes())
    p.stdin.close(); p.wait(); print(V, 'gancho', round(dur, 2), 's · corte del resto en', S)
