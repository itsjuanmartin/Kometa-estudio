"""Miniaturas 1280x720 de los vídeos largos -> ../entrega/vN_miniatura.jpg"""
import sys, os, cv2, numpy as np, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); FD = HERE + '/../../../assets/fonts/'
import glob
def fuente(n, s):
    c = glob.glob(f'/home/user/Kometa-estudio/**/{n}.ttf', recursive=True); return ImageFont.truetype(c[0], s)
A = 'BarlowCondensed-ExtraBold'
W, H = 1280, 720
def icono(n, h):
    im = Image.open(f'{HERE}/build/iconos/{n}.png').convert('RGBA'); k = h / im.height; return im.resize((int(im.width * k), h), Image.LANCZOS)
def glow_text(base, xy, s, f, fill, stroke=10, glow=(255, 150, 40), gr=18, anchor='la'):
    g = Image.new('RGBA', base.size, (0, 0, 0, 0)); d = ImageDraw.Draw(g); d.text(xy, s, font=f, fill=glow + (255,), stroke_width=stroke + 6, stroke_fill=glow + (255,), anchor=anchor)
    base.alpha_composite(g.filter(ImageFilter.GaussianBlur(gr)))
    d = ImageDraw.Draw(base); d.text(xy, s, font=f, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0), anchor=anchor)
def fondo(fn, z=1., x0=0, y0=0):
    im = cv2.imread(fn); im = cv2.resize(im, (int(W * z), int(H * z)), interpolation=cv2.INTER_LANCZOS4)[y0:y0 + H, x0:x0 + W]; im = cv2.cvtColor(im, cv2.COLOR_BGR2RGB)
    return Image.fromarray(im).convert('RGBA')
V = sys.argv[1]
if V == 'v1':
    b = fondo(f'{HERE}/build/v1/ve/03290.jpg', 1.45, 0, 260)
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(sh)
    for x in range(W): d.line([(x, 0), (x, H)], fill=(0, 0, 0, int(235 * max(0, 1 - x / 760) ** 1.2)))
    b.alpha_composite(sh)
    glow_text(b, (50, 40), '¿CUÁNTO', fuente(A, 150), (255, 255, 255))
    glow_text(b, (50, 190), 'AGUANTAS?', fuente(A, 150), (255, 205, 90))
    ords = ['mercurio', 'venus', 'tierra', 'marte', 'jupiter', 'saturno', 'urano', 'neptuno', 'pluton']; tam = [44, 58, 60, 50, 92, 74, 70, 68, 36]
    x = 60
    for n, t in zip(ords, tam):
        ic = icono(n, t); b.alpha_composite(ic, (int(x), int(470 - t / 2))); x += ic.width + 14
    d = ImageDraw.Draw(b)
    d.rounded_rectangle((50, 560, 520, 660), 18, fill=(220, 40, 30, 240)); d.text((285, 610), 'EN CADA PLANETA', font=fuente(A, 62), fill=(255, 255, 255), anchor='mm')
    # sello rojo sobre Venus
    glow_text(b, (1040, 120), 'SEGUNDOS', fuente(A, 92), (255, 90, 70), 8, (255, 40, 20), 14, 'mm')
else:
    b = fondo(f'{HERE}/build/v2/g_vuelo/0{int(270*24):04d}.jpg')
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(sh)
    for x in range(W): d.line([(x, 0), (x, H)], fill=(0, 0, 0, int(225 * max(0, 1 - x / 720) ** 1.2)))
    b.alpha_composite(sh)
    glow_text(b, (50, 40), 'NO ES', fuente(A, 160), (255, 255, 255))
    glow_text(b, (50, 200), 'MARTE', fuente(A, 160), (255, 90, 70), 10, (255, 40, 20))
    m = icono('marte', 120); b.alpha_composite(m, (470, 250)); d = ImageDraw.Draw(b)
    d.line([(470, 250), (590, 370)], fill=(255, 60, 50), width=12); d.line([(590, 250), (470, 370)], fill=(255, 60, 50), width=12)
    t = icono('titan', 210); g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((880, 120, 1140, 380), outline=(255, 200, 90, 255), width=18)
    b.alpha_composite(g.filter(ImageFilter.GaussianBlur(14))); b.alpha_composite(t, (905, 145))
    d = ImageDraw.Draw(b); d.ellipse((880, 120, 1140, 380), outline=(255, 210, 100), width=6)
    glow_text(b, (1010, 440), 'Nº 1', fuente(A, 96), (255, 205, 90), 8, (255, 150, 40), 14, 'mm')
    d.rounded_rectangle((50, 560, 600, 660), 18, fill=(220, 40, 30, 240)); d.text((325, 610), '¿DÓNDE VIVIRÍAMOS?', font=fuente(A, 62), fill=(255, 255, 255), anchor='mm')
b.convert('RGB').save(f'{HERE}/../entrega/{V}_miniatura.jpg', quality=92); print('ok')
