#!/usr/bin/env python3
"""KOMETA — motor de reels animados 9:16 (1080x1920, 30 fps) que corre dentro de Claude.

    python3 kometa.py guion.json            → reel.mp4 + portada.png (en la carpeta de salida)

guion.json (lo escribe Claude siguiendo SKILL.md):
{
  "titulo": "¿Pagar deudas o ahorrar?",           # portada
  "estilo": "finanzas",                            # terror | historia | negocios | finanzas | administracion | motivacion | curiosidades
  "usuario": "@tucuenta",                          # marca de agua (opcional)
  "voz": "voz.mp3",                                # MP3/WAV de ElevenLabs o grabado con el celular · "auto" = voz automática si el entorno la tiene · null = sin voz
  "musica": true,
  "escenas": [
    {"texto": "Frase que se dice en esta escena.", "icono": "dinero", "titular": "TEXTO GRANDE (opcional)"},
    ...
  ],
  "cierre": "Sígueme para la parte 2"              # tarjeta final (opcional)
}
Todo el texto queda dentro de la zona segura de Reels / TikTok / Shorts (x 130–950, y 300–1520).
Sin dependencias raras: Python 3 + Pillow + numpy + ffmpeg (si no hay ffmpeg, lo instala con imageio-ffmpeg).
"""
import json, math, os, random, shutil, struct, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS, SR = 1080, 1920, 30, 44100
HERE = os.path.dirname(os.path.abspath(__file__))
SAFE = dict(x0=130, x1=950, y0=300, y1=1520, cx=540, maxw=700)

# ---------------------------------------------------------------- utilidades
def ffmpeg_bin():
    p = shutil.which('ffmpeg')
    if p: return p
    try:
        import imageio_ffmpeg
    except ImportError:
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'imageio-ffmpeg'], check=False)
        import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()

def font(name, size):
    f = {'titular': 'Anton-Regular.ttf', 'sub': 'Nunito-Black.ttf', 'terror': 'Creepster-Regular.ttf', 'maquina': 'SpecialElite-Regular.ttf'}[name]
    for d in (os.path.join(HERE, 'fonts'), '/usr/share/fonts/truetype/dejavu'):
        p = os.path.join(d, f)
        if os.path.exists(p): return ImageFont.truetype(p, size)
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',):
        if os.path.exists(p): return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def hexrgb(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
ease_out = lambda x: 1 - (1 - min(1, max(0, x))) ** 3
def ease_back(x):
    x = min(1, max(0, x)); c = 1.70158; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

# ---------------------------------------------------------------- estilos
STY = {
    'terror':        dict(bg=('#04050a', '#1c0d1c'), acc='#ff2e3e', hi='#ff2e3e', fondo='niebla', head='terror', bpm=0),
    'historia':      dict(bg=('#1d140b', '#5a3d22'), acc='#e8c27a', hi='#ffd98a', fondo='columnas', head='maquina', bpm=0),
    'negocios':      dict(bg=('#060d22', '#14306b'), acc='#3ad1ff', hi='#3ad1ff', fondo='ciudad', head='titular', bpm=104),
    'finanzas':      dict(bg=('#03110a', '#0d3b2a'), acc='#3dff9a', hi='#3dff9a', fondo='grafica', head='titular', bpm=100),
    'administracion': dict(bg=('#0d1116', '#2a3340'), acc='#ffb23a', hi='#ffc85a', fondo='cuadricula', head='titular', bpm=96),
    'motivacion':    dict(bg=('#1b0b3a', '#c2412a'), acc='#ffd84a', hi='#ffd84a', fondo='montanas', head='titular', bpm=92),
    'curiosidades':  dict(bg=('#04161c', '#0c4a5a'), acc='#5ef2ff', hi='#5ef2ff', fondo='estrellas', head='titular', bpm=108),
}

def gradient(c0, c1, w=W, h=H):
    a, b = np.array(hexrgb(c0), float), np.array(hexrgb(c1), float); t = np.linspace(0, 1, h)[:, None]
    g = (a * (1 - t) + b * t).astype(np.uint8); return Image.fromarray(np.repeat(g[:, None, :], w, axis=1).reshape(h, w, 3))

def fondo_layer(kind, acc, seed, w, h):
    """capa media (RGBA) con dibujo procedural según el estilo; se pinta más grande para el paneo."""
    r = random.Random(seed); im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); A = hexrgb(acc)
    if kind == 'niebla':
        for _ in range(14):
            x, y, s = r.randint(0, w), r.randint(int(h * .45), h), r.randint(250, 600); d.ellipse([x - s, y - s // 3, x + s, y + s // 3], fill=(200, 205, 230, 22))
        base = int(h * .72)
        for i in range(9):   # árboles secos / postes
            x = r.randint(0, w); th = r.randint(380, 900); d.rectangle([x, base - th, x + r.randint(14, 30), h], fill=(6, 6, 10, 235))
            for k in range(4): yy = base - th + r.randint(40, th // 2); d.line([x + 10, yy, x + 10 + r.choice([-1, 1]) * r.randint(60, 160), yy - r.randint(40, 120)], fill=(6, 6, 10, 235), width=10)
        d.ellipse([w * .62, h * .12, w * .62 + 230, h * .12 + 230], fill=(235, 230, 210, 60))
        im = im.filter(ImageFilter.GaussianBlur(2))
    elif kind == 'columnas':
        for i in range(6):
            x = 80 + i * (w - 160) // 5; d.rectangle([x - 45, int(h * .35), x + 45, int(h * .9)], fill=(240, 215, 160, 38)); d.rectangle([x - 70, int(h * .33), x + 70, int(h * .36)], fill=(240, 215, 160, 50))
        for _ in range(500): x, y = r.randint(0, w), r.randint(0, h); d.point((x, y), fill=(255, 230, 180, r.randint(20, 70)))
    elif kind == 'ciudad':
        x = 0
        while x < w:
            bw, bh = r.randint(90, 200), r.randint(350, 1100); d.rectangle([x, h - bh, x + bw, h], fill=(10, 22, 50, 230))
            for yy in range(h - bh + 30, h - 40, 46):
                for xx in range(x + 16, x + bw - 20, 34):
                    if r.random() < .35: d.rectangle([xx, yy, xx + 14, yy + 20], fill=A + (r.randint(60, 150),))
            x += bw + r.randint(6, 30)
    elif kind == 'grafica':
        for yy in range(0, h, 120): d.line([0, yy, w, yy], fill=A + (18,), width=2)
        pts, y = [], h * .8
        for i in range(14): y += r.uniform(-140, 60); pts.append((i * w / 13, max(h * .2, y)))
        d.line(pts, fill=A + (90,), width=10, joint='curve')
        for _ in range(9): x, y, s = r.randint(0, w), r.randint(0, h), r.randint(30, 70); d.ellipse([x - s, y - s, x + s, y + s], outline=A + (60,), width=6)
    elif kind == 'cuadricula':
        for yy in range(0, h, 150):
            for xx in range(0, w, 150):
                if r.random() < .5: d.rounded_rectangle([xx + 12, yy + 12, xx + 138, yy + 138], 14, outline=A + (40,), width=3)
                if r.random() < .12: d.rounded_rectangle([xx + 12, yy + 12, xx + 138, yy + 138], 14, fill=A + (35,))
    elif kind == 'montanas':
        for k, (al, hh) in enumerate([(60, .55), (110, .68), (190, .8)]):
            pts = [(0, h)]; x = 0
            while x <= w + 200: pts.append((x, h * hh + r.uniform(-160, 120))); x += r.randint(160, 320)
            pts.append((w, h)); d.polygon(pts, fill=(20 + k * 8, 8, 30, al))
        for i in range(16): a = -math.pi / 2 + (i - 8) * .12; d.line([w / 2, h * .5, w / 2 + math.cos(a) * 1400, h * .5 + math.sin(a) * 1400], fill=A + (14,), width=40)
    else:  # estrellas
        for _ in range(260): x, y, s = r.randint(0, w), r.randint(0, h), r.choice([2, 2, 3, 5]); d.ellipse([x, y, x + s, y + s], fill=(255, 255, 255, r.randint(60, 220)))
        d.ellipse([w * .1, h * .62, w * .1 + 900, h * .62 + 900], outline=A + (50,), width=6)
    return im

def vignette(strength=0.75):
    y, x = np.ogrid[:H, :W]; dd = np.sqrt(((x - W / 2) / (W * .62)) ** 2 + ((y - H / 2) / (H * .62)) ** 2)
    a = (np.clip(dd - .45, 0, 1) / .55) ** 1.6 * 255 * strength; v = np.zeros((H, W, 4), np.uint8); v[..., 3] = a.clip(0, 255).astype(np.uint8)
    return Image.fromarray(v, 'RGBA')

# ---------------------------------------------------------------- iconos (dibujados, sin imágenes externas)
def icono(nombre, acc, s=520):
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im); A = hexrgb(acc) + (255,); Wt = (245, 246, 250, 255); D = (14, 16, 22, 255)
    c, n = s // 2, (nombre or '').lower()
    def circ(cx, cy, r, **k): d.ellipse([cx - r, cy - r, cx + r, cy + r], **k)
    if n in ('dinero', 'moneda', 'ahorro', 'money'):
        circ(c, c, 200, fill=A); circ(c, c, 160, outline=D, width=14); d.text((c, c + 6), '$', font=font('titular', 230), fill=D, anchor='mm')
    elif n in ('grafica', 'sube', 'crecer', 'grafica_sube'):
        d.rounded_rectangle([60, 60, s - 60, s - 60], 40, fill=(20, 24, 34, 240)); pts = [(110, 380), (200, 300), (280, 330), (400, 170)]; d.line(pts, fill=A, width=26, joint='curve'); d.polygon([(400, 130), (440, 210), (360, 200)], fill=A)
    elif n in ('baja', 'grafica_baja', 'perdida'):
        d.rounded_rectangle([60, 60, s - 60, s - 60], 40, fill=(20, 24, 34, 240)); pts = [(110, 170), (200, 250), (280, 220), (400, 380)]; d.line(pts, fill=(255, 70, 80, 255), width=26, joint='curve'); d.polygon([(400, 420), (440, 340), (360, 350)], fill=(255, 70, 80, 255))
    elif n in ('casa', 'hogar'):
        d.polygon([(c, 70), (s - 70, 250), (70, 250)], fill=A); d.rectangle([120, 250, s - 120, s - 80], fill=Wt); d.rectangle([c - 50, s - 220, c + 50, s - 80], fill=D)
    elif n in ('reloj', 'tiempo', 'hora'):
        circ(c, c, 210, fill=Wt); circ(c, c, 210, outline=A, width=24); d.line([c, c, c, c - 140], fill=D, width=22); d.line([c, c, c + 110, c + 40], fill=A, width=18); circ(c, c, 18, fill=D)
    elif n in ('celular', 'telefono', 'movil'):
        d.rounded_rectangle([140, 50, s - 140, s - 50], 50, fill=D, outline=Wt, width=14); d.rounded_rectangle([170, 110, s - 170, s - 110], 20, fill=A); circ(c, s - 80, 14, fill=Wt)
    elif n in ('persona', 'yo', 'cliente'):
        circ(c, 170, 100, fill=Wt); d.rounded_rectangle([110, 290, s - 110, s - 40], 120, fill=A)
    elif n in ('personas', 'equipo', 'gente'):
        for dx, col in ((-130, Wt), (130, Wt), (0, A)): circ(c + dx, 190, 80, fill=col); d.rounded_rectangle([c + dx - 110, 290, c + dx + 110, s - 60], 100, fill=col)
    elif n in ('puerta',):
        d.rectangle([150, 50, s - 150, s - 40], fill=(60, 40, 30, 255)); d.rectangle([170, 70, s - 170, s - 40], fill=D); circ(s - 200, c + 20, 16, fill=A)
    elif n in ('ojo', 'ver', 'mirar'):
        d.ellipse([40, 150, s - 40, s - 150], fill=Wt); circ(c, c, 105, fill=A); circ(c, c, 50, fill=D); circ(c + 30, c - 30, 18, fill=Wt)
    elif n in ('luna', 'noche'):
        circ(c, c, 200, fill=(240, 236, 214, 255)); circ(c + 110, c - 70, 190, fill=(0, 0, 0, 0))
    elif n in ('fantasma', 'sombra'):
        d.rounded_rectangle([120, 60, s - 120, s - 60], 190, fill=(235, 238, 245, 235)); d.rectangle([120, c, s - 120, s - 60], fill=(235, 238, 245, 235))
        for i in range(4): circ(150 + i * 75, s - 60, 38, fill=(0, 0, 0, 0))
        circ(c - 70, c - 40, 34, fill=D); circ(c + 70, c - 40, 34, fill=D); d.ellipse([c - 30, c + 40, c + 30, c + 120], fill=D)
    elif n in ('idea', 'foco', 'bombilla'):
        circ(c, 210, 160, fill=A); d.rectangle([c - 70, 340, c + 70, 440], fill=Wt); d.line([c - 70, 380, c + 70, 380], fill=D, width=10)
    elif n in ('meta', 'objetivo', 'diana'):
        for k, col in enumerate((A, Wt, A, Wt)): circ(c, c, 220 - k * 55, fill=col)
        d.line([c, c, s - 40, 40], fill=D, width=20)
    elif n in ('calendario', 'fecha', 'agenda'):
        d.rounded_rectangle([70, 90, s - 70, s - 60], 40, fill=Wt); d.rounded_rectangle([70, 90, s - 70, 200], 40, fill=A); d.rectangle([70, 160, s - 70, 200], fill=A)
        for i in range(3):
            for j in range(4): d.rounded_rectangle([110 + j * 80, 240 + i * 70, 160 + j * 80, 285 + i * 70], 8, fill=(200, 204, 214, 255))
    elif n in ('maletin', 'trabajo', 'negocio'):
        d.rounded_rectangle([60, 160, s - 60, s - 70], 40, fill=A); d.rounded_rectangle([c - 90, 90, c + 90, 180], 24, outline=A, width=26); d.rectangle([60, 280, s - 60, 300], fill=D)
    elif n in ('alerta', 'cuidado', 'peligro'):
        d.polygon([(c, 50), (s - 40, s - 60), (40, s - 60)], fill=A); d.rectangle([c - 22, 180, c + 22, 340], fill=D); circ(c, 400, 26, fill=D)
    elif n in ('si', 'check', 'bien'):
        circ(c, c, 210, fill=(60, 200, 120, 255)); d.line([(150, 270), (230, 350), (380, 180)], fill=Wt, width=40, joint='curve')
    elif n in ('no', 'error', 'mal'):
        circ(c, c, 210, fill=(230, 60, 70, 255)); d.line([170, 170, 350, 350], fill=Wt, width=44); d.line([350, 170, 170, 350], fill=Wt, width=44)
    elif n in ('pregunta', 'duda'):
        circ(c, c, 210, fill=A); d.text((c, c + 10), '?', font=font('titular', 300), fill=D, anchor='mm')
    elif n in ('libro', 'historia', 'estudio'):
        d.polygon([(60, 120), (c, 160), (c, s - 60), (60, s - 100)], fill=Wt); d.polygon([(s - 60, 120), (c, 160), (c, s - 60), (s - 60, s - 100)], fill=(225, 228, 236, 255)); d.line([c, 160, c, s - 60], fill=A, width=12)
    elif n in ('cohete', 'lanzar', 'despegar'):
        d.ellipse([c - 90, 40, c + 90, 400], fill=Wt); circ(c, 190, 46, fill=A); d.polygon([(c - 90, 300), (c - 170, 420), (c - 70, 390)], fill=A); d.polygon([(c + 90, 300), (c + 170, 420), (c + 70, 390)], fill=A); d.polygon([(c - 50, 400), (c + 50, 400), (c, 500)], fill=(255, 150, 60, 255))
    elif n in ('candado', 'seguro', 'privado'):
        d.rounded_rectangle([110, 230, s - 110, s - 50], 40, fill=A); d.arc([150, 60, s - 150, 380], 180, 360, fill=Wt, width=40); circ(c, 350, 30, fill=D)
    elif n in ('mundo', 'planeta', 'global'):
        circ(c, c, 210, fill=(40, 120, 220, 255)); d.ellipse([c - 210, c - 80, c + 210, c + 80], outline=Wt, width=10); d.ellipse([c - 80, c - 210, c + 80, c + 210], outline=Wt, width=10); d.line([40, c, s - 40, c], fill=Wt, width=10)
    elif n in ('corazon', 'amor', 'salud'):
        circ(c - 95, 200, 115, fill=A); circ(c + 95, 200, 115, fill=A); d.polygon([(c - 205, 240), (c + 205, 240), (c, 470)], fill=A)
    elif n in ('tren', 'metro'):
        d.rounded_rectangle([90, 60, s - 90, s - 110], 60, fill=Wt); d.rounded_rectangle([130, 110, s - 130, 260], 20, fill=D); circ(170, 340, 30, fill=A); circ(s - 170, 340, 30, fill=A); d.line([120, s - 60, 60, s - 20], fill=Wt, width=18); d.line([s - 120, s - 60, s - 60, s - 20], fill=Wt, width=18)
    else:  # estrella genérica
        pts = [(c + math.cos(-math.pi / 2 + k * math.pi / 5) * (210 if k % 2 == 0 else 90), c + math.sin(-math.pi / 2 + k * math.pi / 5) * (210 if k % 2 == 0 else 90)) for k in range(10)]; d.polygon(pts, fill=A)
    sh = Image.new('RGBA', (s, s), (0, 0, 0, 0)); sh.putalpha(im.split()[3].point(lambda a: int(a * .55))); sh = sh.filter(ImageFilter.GaussianBlur(18))
    out = Image.new('RGBA', (s, s), (0, 0, 0, 0)); out.alpha_composite(Image.composite(Image.new('RGBA', (s, s), (0, 0, 0, 255)), sh, sh.split()[3]), (0, 14)); out.alpha_composite(im); return out

# ---------------------------------------------------------------- texto
def fit_lines(text, fnt_name, size, maxw, maxlines=3):
    while size > 30:
        f = font(fnt_name, size); words, lines, cur = text.split(), [], ''
        for w in words:
            t = (cur + ' ' + w).strip()
            if f.getlength(t) <= maxw or not cur: cur = t
            else: lines.append(cur); cur = w
        lines.append(cur)
        if len(lines) <= maxlines and all(f.getlength(l) <= maxw for l in lines): return f, lines
        size -= 6
    return font(fnt_name, size), [text]

def titular_img(text, sty, maxw=SAFE['maxw']):
    f, lines = fit_lines(text.upper(), STY[sty]['head'], 112, maxw - 60, 3); lh = int(f.size * 1.12)
    im = Image.new('RGBA', (maxw, lh * len(lines) + 70), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, im.width - 1, im.height - 1], 30, fill=(8, 10, 16, 200)); d.rectangle([0, 22, 10, im.height - 22], fill=hexrgb(STY[sty]['acc']))
    for i, l in enumerate(lines): d.text((im.width // 2, 35 + i * lh + lh // 2), l, font=f, fill=(255, 255, 255), anchor='mm')
    return im

def chunks_of(words):
    out, cur, ln = [], [], 0
    for i, w in enumerate(words):
        if cur and (len(cur) >= 4 or ln + len(w) > 16): out.append(cur); cur, ln = [], 0
        cur.append(i); ln += len(w) + 1
        if w[-1] in '.,;:?!…»': out.append(cur); cur, ln = [], 0
    if cur: out.append(cur)
    return out

# ---------------------------------------------------------------- audio
def decode(path, ff, sr=SR):
    raw = subprocess.run([ff, '-loglevel', 'error', '-i', path, '-ac', '1', '-ar', str(sr), '-f', 's16le', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768

def tts_auto(texto, out_wav, ff):
    """voz automática gratuita si el entorno la tiene (gTTS necesita internet; espeak-ng es local). Devuelve ruta o None."""
    try:
        from gtts import gTTS
    except ImportError:
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'gTTS'], capture_output=True);
        try: from gtts import gTTS
        except ImportError: gTTS = None
    if gTTS:
        try:
            mp3 = out_wav.replace('.wav', '.mp3'); gTTS(texto, lang='es', tld='com.mx').save(mp3)
            subprocess.run([ff, '-y', '-loglevel', 'error', '-i', mp3, '-af', 'atempo=1.12', out_wav], check=True); return out_wav
        except Exception as e: print('gTTS no disponible aquí:', str(e)[:80])
    for exe in ('espeak-ng', 'espeak'):
        if shutil.which(exe):
            subprocess.run([exe, '-v', 'es-419', '-s', '165', '-w', out_wav, texto], check=False)
            if os.path.exists(out_wav): return out_wav
    return None

def split_by_pauses(x, sr, fracs):
    """reparte el audio en escenas usando los silencios más cercanos a donde 'tocaría' cortar."""
    fr = int(sr * .02); env = np.array([np.sqrt(np.mean(x[i:i + fr] ** 2) + 1e-12) for i in range(0, len(x) - fr, fr)])
    thr = max(10 ** (-42 / 20), np.percentile(env, 30) * 1.2); sil = env < thr; runs, i = [], 0
    while i < len(sil):
        if sil[i]:
            j = i
            while j < len(sil) and sil[j]: j += 1
            if (j - i) * .02 >= .14: runs.append(((i + j) / 2 * .02, (j - i) * .02))
            i = j
        else: i += 1
    dur = len(x) / sr; speech = [k for k in range(len(env)) if not sil[k]]
    s0, s1 = (speech[0] * .02, speech[-1] * .02 + .02) if speech else (0, dur)
    bounds, used = [], set()
    for f in fracs:
        target = s0 + (s1 - s0) * f; best = None
        for k, (m, L) in enumerate(runs):
            if k in used or (bounds and m <= bounds[-1] + .3): continue
            sc = abs(m - target) - min(L, .6) * .8
            if best is None or sc < best[0]: best = (sc, k, m)
        if best and abs(best[2] - target) < 2.5: used.add(best[1]); bounds.append(best[2])
        else: bounds.append(max(target, (bounds[-1] + .3) if bounds else target))
    return s0, s1, bounds, dur

def synth_music(sty, dur):
    n = int(dur * SR); t = np.arange(n) / SR; out = np.zeros(n, np.float32); r = np.random.default_rng(7)
    def pad(freqs, t0, t1, amp):
        i0, i1 = int(t0 * SR), min(n, int(t1 * SR)); tt = np.arange(i1 - i0) / SR; env = np.minimum(1, tt / .8) * np.minimum(1, (t1 - t0 - tt) / .8)
        for f in freqs:
            for det in (-.6, .6): out[i0:i1] += (np.sin(2 * np.pi * (f + det) * tt) + .3 * np.sin(4 * np.pi * (f + det) * tt)) * env * amp
    m = lambda k: 440 * 2 ** ((k - 69) / 12)
    if sty == 'terror':
        out += (np.sin(2 * np.pi * 55 * t) * .25 + np.sin(2 * np.pi * 58.3 * t) * .18) * (0.7 + .3 * np.sin(2 * np.pi * .07 * t))
        for k in range(int(dur / 1.1)):
            i = int(k * 1.1 * SR); L = min(n - i, int(.25 * SR)); tt = np.arange(L) / SR; out[i:i + L] += np.sin(2 * np.pi * 48 * tt) * np.exp(-tt * 14) * .5
        nz = r.standard_normal(n).astype(np.float32); nz = np.convolve(nz, np.ones(400) / 400, 'same'); out += nz * .35 * (0.5 + .5 * np.sin(2 * np.pi * .05 * t))
        pad([m(62), m(63), m(69)], 0, dur, .05)
    elif sty == 'historia':
        prog = [[50, 57, 62, 65], [46, 53, 58, 62], [48, 55, 60, 64], [45, 52, 57, 61]]
        for k in range(int(dur / 4) + 1): pad([m(x) for x in prog[k % 4]], k * 4, k * 4 + 4.4, .05)
    else:
        prog = {'negocios': [[57, 60, 64, 67], [53, 57, 60, 64], [48, 52, 55, 59], [55, 59, 62, 65]], 'finanzas': [[48, 52, 55, 59], [57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 65]],
                'administracion': [[50, 53, 57, 60], [55, 59, 62, 65], [48, 52, 55, 59], [57, 60, 64, 67]], 'motivacion': [[48, 55, 60, 64], [55, 59, 62, 67], [57, 60, 64, 69], [53, 57, 60, 65]],
                'curiosidades': [[52, 55, 59, 62], [48, 52, 55, 59], [50, 53, 57, 60], [47, 50, 55, 59]]}[sty]
        bar = 4 * 60 / STY[sty]['bpm']
        for k in range(int(dur / bar) + 1): pad([m(x) for x in prog[k % 4]], k * bar, k * bar + bar + .3, .045)
        beat = 60 / STY[sty]['bpm']
        for k in range(int(dur / beat)):
            i = int(k * beat * SR); L = min(n - i, int(.3 * SR)); tt = np.arange(L) / SR
            if k % 2 == 0: out[i:i + L] += np.sin(2 * np.pi * (50 + 90 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 9) * .5
            h = int(beat / 2 * SR); j = i + h; L2 = min(n - j, int(.05 * SR))
            if L2 > 0: out[j:j + L2] += r.standard_normal(L2).astype(np.float32) * np.exp(-np.arange(L2) / SR * 80) * .08
    out *= .25 / (np.sqrt(np.mean(out ** 2)) + 1e-9) * .5; return out

def whoosh(dur=.5):
    n = int(dur * SR); x = np.random.default_rng(3).standard_normal(n).astype(np.float32); x = np.convolve(x, np.ones(30) / 30, 'same')
    return x * np.sin(np.linspace(0, np.pi, n)) ** 2 * .5
def pop():
    n = int(.12 * SR); tt = np.arange(n) / SR; return (np.sin(2 * np.pi * (900 - 3000 * tt) * tt) * np.exp(-tt * 40) * .4).astype(np.float32)

def write_wav(path, x):
    x = np.clip(x, -1, 1); w = wave.open(path, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes()); w.close()

# ---------------------------------------------------------------- render
def render(spec_path):
    spec = json.load(open(spec_path, encoding='utf-8')); base = os.path.dirname(os.path.abspath(spec_path)); ff = ffmpeg_bin()
    sty = spec.get('estilo', 'negocios'); sty = sty if sty in STY else 'negocios'; S = STY[sty]
    out_dir = os.path.join(base, spec.get('salida', 'kometa_salida')); os.makedirs(out_dir, exist_ok=True)
    esc = spec['escenas']; textos = [e['texto'] for e in esc]
    # ---- voz y tiempos
    voz = spec.get('voz'); vx = None
    if voz == 'auto':
        voz = tts_auto(' '.join(textos), os.path.join(out_dir, 'voz_auto.wav'), ff)
        if not voz: print('⚠ No hay voz automática en este entorno: el reel sale con música y subtítulos. Sube un MP3 (ElevenLabs o tu celular) para ponerle voz.')
    elif voz and not os.path.isabs(voz): voz = os.path.join(base, voz)
    if voz and os.path.exists(voz):
        vx = decode(voz, ff); lens = np.cumsum([len(t) for t in textos]); fr = list(lens[:-1] / lens[-1])
        s0, s1, b, vdur = split_by_pauses(vx, SR, fr); starts = [s0] + b; ends = b + [s1]; lead = .25
        starts = [s + lead for s in starts]; ends = [e + lead for e in ends]; starts[0] = 0
        total = ends[-1] + .6
    else:
        starts, t = [], 0.0
        for tx in textos: starts.append(t); t += max(2.2, len(tx.split()) / 2.4 + .5)
        ends = starts[1:] + [t]; total = t; vdur = 0; lead = 0
    end_card = 2.2 if spec.get('cierre') else 0; total += end_card
    # tiempos de palabra (proporcionales a las letras dentro de cada escena)
    wtimes = []
    for k, tx in enumerate(textos):
        ws = tx.split(); a, b2 = (starts[k] + (lead if k == 0 and vx is not None else 0)), ends[k]; tot = sum(len(w) + 2 for w in ws); acc, tl = 0, []
        for w in ws: tl.append(a + (b2 - a) * acc / tot * .97); acc += len(w) + 2
        wtimes.append(tl)
    # ---- capas pre-pintadas
    print(f'Kometa · estilo {sty} · {len(esc)} escenas · {total:.1f} s')
    bg = gradient(*S['bg'], W + 160, H + 240).convert('RGBA'); vig = vignette(.7 if sty != 'terror' else .85)
    mids = [fondo_layer(S['fondo'], S['acc'], 11 + k, W + 300, H + 300) for k in range(len(esc))]
    icons = [icono(e.get('icono'), S['acc']) for e in esc]; heads = [titular_img(e['titular'], sty) if e.get('titular') else None for e in esc]
    sub_f = font('sub', 88); grain = [] if sty not in ('terror', 'historia') else [Image.fromarray((np.random.default_rng(k).integers(0, 255, (H // 2, W // 2), dtype=np.uint8)), 'L').resize((W, H)) for k in range(3)]
    user = spec.get('usuario', ''); wm_f = font('sub', 28)
    nfr = int(total * FPS)
    proc = subprocess.Popen([ff, '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', os.path.join(out_dir, '_video.mp4')], stdin=subprocess.PIPE)
    for fi in range(nfr):
        t = fi / FPS; k = max(0, sum(1 for s in starts if s <= t) - 1); lt = t - starts[k]; dur_k = ends[k] - starts[k]
        frame = bg.crop((int(80 + 60 * math.sin(t * .2)), int(120 - 100 * (t / total)), int(80 + 60 * math.sin(t * .2)) + W, int(120 - 100 * (t / total)) + H))
        m = mids[k]; ox = int(150 + 120 * (lt / max(dur_k, .1)) * (1 if k % 2 else -1)); oy = int(150 - 60 * (lt / max(dur_k, .1)))
        frame.alpha_composite(m.crop((ox, oy, ox + W, oy + H)))
        if t < ends[-1] or not end_card:
            # icono: entra con rebote y flota
            ic = icons[k]; sc = ease_back(lt / .45) * (1 + .03 * math.sin(t * 2.2)); sz = max(1, int(ic.width * sc * (1.15 if heads[k] is None else .95)))
            if sz > 4:
                icr = ic.resize((sz, sz), Image.LANCZOS); y_ic = 1060 if heads[k] is None else 1150
                frame.alpha_composite(icr, (SAFE['cx'] - sz // 2, int(y_ic - sz // 2 + 10 * math.sin(t * 1.6))))
            if heads[k] is not None:
                hk = ease_back((lt - .15) / .4)
                if hk > 0:
                    hd = heads[k].resize((max(1, int(heads[k].width * hk)), max(1, int(heads[k].height * hk))), Image.LANCZOS); frame.alpha_composite(hd, (SAFE['cx'] - hd.width // 2, 760 - hd.height // 2))
            # subtítulos palabra a palabra
            ws = textos[k].split(); tl = wtimes[k]; cur = max(0, sum(1 for x in tl if x <= t) - 1); ch = next(c for c in chunks_of(ws) if cur in c)
            d = ImageDraw.Draw(frame); f = sub_f; widths = [f.getlength(ws[j]) for j in ch]; sp = f.getlength(' '); tw = sum(widths) + sp * (len(ch) - 1)
            if tw > SAFE['maxw']: f = font('sub', int(88 * SAFE['maxw'] / tw)); widths = [f.getlength(ws[j]) for j in ch]; sp = f.getlength(' '); tw = sum(widths) + sp * (len(ch) - 1)
            x = SAFE['cx'] - tw / 2; ysub = 520 if heads[k] is None else 1440 - 40
            for j, wd in zip(ch, widths):
                clean = ''.join(ch_ for ch_ in ws[j] if ch_.isalnum())
                if j == cur and len(clean) >= 5:   # palabra clave: caja blanca con letras negras (formato en tendencia)
                    d.rounded_rectangle([x - 12, ysub - f.size * .62, x + wd + 12, ysub + f.size * .62], 14, fill=(255, 255, 255)); d.text((x, ysub), ws[j], font=f, fill=(12, 12, 16), anchor='lm')
                else:
                    col = hexrgb(S['hi']) if j == cur else ((255, 255, 255) if j < cur else (200, 204, 212))
                    d.text((x, ysub), ws[j], font=f, fill=col, anchor='lm', stroke_width=7, stroke_fill=(0, 0, 0))
                x += wd + sp
        else:
            ct = t - ends[-1]; d = ImageDraw.Draw(frame); kk = ease_back(ct / .4)
            if kk > 0:
                f, lines = fit_lines(spec['cierre'], 'titular', int(96 * min(1, kk)), SAFE['maxw'] - 60, 3)
                for i, l in enumerate(lines): d.text((SAFE['cx'], 860 + i * int(f.size * 1.15)), l.upper(), font=f, fill=(255, 255, 255), anchor='mm', stroke_width=6, stroke_fill=(0, 0, 0))
                d.rounded_rectangle([SAFE['cx'] - 200, 1180, SAFE['cx'] + 200, 1270], 45, fill=hexrgb(S['acc'])); d.text((SAFE['cx'], 1225), 'SÍGUEME', font=font('titular', 54), fill=(10, 10, 14), anchor='mm')
        frame.alpha_composite(vig)
        if user: ImageDraw.Draw(frame).text((SAFE['cx'], 1500), user, font=wm_f, fill=(255, 255, 255, 110), anchor='mm')
        rgb = frame.convert('RGB')
        if sty in ('terror', 'historia'): rgb = Image.blend(rgb, Image.merge('RGB', [grain[fi % 3]] * 3), .035)
        # transición: destello corto al cambiar de escena
        if k > 0 and lt < .12: rgb = Image.blend(rgb, Image.new('RGB', (W, H), (255, 255, 255)), .18 * (1 - lt / .12))
        proc.stdin.write(rgb.tobytes())
        if fi % (FPS * 5) == 0: print(f'  {t:5.1f}/{total:.1f} s')
    proc.stdin.close(); proc.wait()
    # ---- audio
    n = int(total * SR) + SR; mix = np.zeros(n, np.float32)
    if vx is not None:
        v = vx / (np.sqrt(np.mean(vx[np.abs(vx) > .01] ** 2)) + 1e-9) * .12; i = int(lead * SR); mix[i:i + len(v)] += v[:n - i]
    if spec.get('musica', True):
        mu = synth_music(sty, total + .5)[:n]; duck = np.ones(len(mu), np.float32) * (.38 if vx is not None else 1.0); mix[:len(mu)] += mu * duck * .55
    for k in range(1, len(starts)): i = int((starts[k] - .2) * SR); w_ = whoosh(); mix[i:i + len(w_)] += w_[:max(0, n - i)] * .25
    for k in range(len(starts)): i = int((starts[k] + .05) * SR); p = pop(); mix[i:i + len(p)] += p[:max(0, n - i)] * .5
    fo = int(.5 * SR); mix[int(total * SR) - fo:int(total * SR)] *= np.linspace(1, 0, fo); mix = mix[:int(total * SR)]
    write_wav(os.path.join(out_dir, '_audio.wav'), mix)
    final = os.path.join(out_dir, spec.get('archivo', 'reel') + '.mp4')
    subprocess.run([ff, '-y', '-loglevel', 'error', '-i', os.path.join(out_dir, '_video.mp4'), '-i', os.path.join(out_dir, '_audio.wav'), '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', final], check=True)
    for f_ in ('_video.mp4', '_audio.wav'): os.remove(os.path.join(out_dir, f_))
    portada(spec, sty, os.path.join(out_dir, 'portada.png'))
    print('✔ Listo:', final, '·', os.path.join(out_dir, 'portada.png'))
    return final

def portada(spec, sty, path):
    S = STY[sty]; im = gradient(*S['bg']).convert('RGBA'); im.alpha_composite(fondo_layer(S['fondo'], S['acc'], 3, W, H)); im.alpha_composite(vignette(.8))
    ic = icono(spec['escenas'][0].get('icono'), S['acc'], 600); im.alpha_composite(ic, (SAFE['cx'] - 300, 900))
    titulo = spec.get('titulo') or spec['escenas'][0]['texto']; fname = 'terror' if sty == 'terror' else 'titular'
    f, lines = fit_lines(titulo.upper(), fname, 150, SAFE['maxw'], 4); d = ImageDraw.Draw(im); lh = int(f.size * 1.08); y0 = (470 if spec.get('parte') else 400) + lh / 2
    for i, l in enumerate(lines): d.text((SAFE['cx'], y0 + i * lh), l, font=f, fill=(255, 255, 255), anchor='mm', stroke_width=8, stroke_fill=(0, 0, 0))
    if spec.get('parte'): d.rounded_rectangle([SAFE['cx'] - 150, 330, SAFE['cx'] + 150, 400], 35, fill=hexrgb(S['acc'])); d.text((SAFE['cx'], 365), f"PARTE {spec['parte']}", font=font('titular', 48), fill=(10, 10, 14), anchor='mm')
    if spec.get('usuario'): d.text((SAFE['cx'], 1480), spec['usuario'], font=font('sub', 34), fill=(255, 255, 255, 160), anchor='mm')
    im.convert('RGB').save(path)

if __name__ == '__main__':
    if len(sys.argv) < 2: print(__doc__); sys.exit(1)
    render(sys.argv[1])
