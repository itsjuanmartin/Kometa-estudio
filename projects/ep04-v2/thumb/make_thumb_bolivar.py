# Portada EP04: Sudamérica en satélite con borde dorado + "UN SOLO PAÍS".
import numpy as np, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = os.path.dirname(os.path.abspath(__file__)); A = R + '/../assets'; F = R + '/../../../assets/fonts/'
W, H = 1280, 720
bg = Image.new('RGB', (W, H)); g = np.zeros((H, W, 3))
yy, xx = np.mgrid[0:H, 0:W]; d = np.sqrt(((xx - 380) / W) ** 2 + ((yy - 360) / H) ** 2)
for c, (a, b) in enumerate([(40, 6), (34, 6), (90, 14)]): g[..., c] = a + (b - a) * np.clip(d / 0.8, 0, 1)
bg = Image.fromarray(g.astype('uint8'))
sa = Image.open(A + '/sat_sa.jpg').convert('RGB').crop((700, 120, 2300, 2480))   # continente sin Centroamérica
s = np.asarray(sa).astype(int); r, gg, b = s[..., 0], s[..., 1], s[..., 2]
land = ~((b > r + 18) & (b > gg + 6))
from scipy import ndimage
land = ndimage.binary_opening(land, iterations=3); lab, n = ndimage.label(land); sz = ndimage.sum(land, lab, range(1, n + 1)); land = lab == (1 + int(np.argmax(sz)))
# corta el istmo de Panamá (todo lo que queda al noroeste del Darién)
yy0, xx0 = np.mgrid[0:land.shape[0], 0:land.shape[1]]; land &= ~((yy0 < 290) & (xx0 < 135)); lab, n = ndimage.label(land); sz = ndimage.sum(land, lab, range(1, n + 1)); land = lab == (1 + int(np.argmax(sz))); land = ndimage.binary_fill_holes(land)
m = Image.fromarray((land * 255).astype('uint8')).filter(ImageFilter.MedianFilter(9)).filter(ImageFilter.GaussianBlur(1.2))
h = 600; w = int(sa.width * h / sa.height); sa = sa.resize((w, h), Image.LANCZOS); m = m.resize((w, h), Image.LANCZOS)
from PIL import ImageEnhance
sa = ImageEnhance.Color(ImageEnhance.Brightness(sa).enhance(1.25)).enhance(1.3)
x0, y0 = 20, 90
glow = Image.new('L', (W, H)); glow.paste(m.point(lambda v: 255 if v > 90 else 0), (x0, y0))
edge = glow.filter(ImageFilter.MaxFilter(9)); g1 = edge.filter(ImageFilter.GaussianBlur(26))
bg = Image.composite(Image.new('RGB', (W, H), (255, 196, 40)), bg, g1.point(lambda v: int(v * 0.85)))
bg = Image.composite(Image.new('RGB', (W, H), (255, 214, 60)), bg, edge)
bg.paste(sa, (x0, y0), m)
bo = Image.open(A + '/real/bolivar.jpg').convert('RGB').crop((80, 60, 1280, 1500)); bh = 760; bw = int(bo.width * bh / bo.height); bo = bo.resize((bw, bh), Image.LANCZOS)
bo = ImageEnhance.Contrast(bo).enhance(1.15); fm = np.ones((bh, bw)); ramp = np.clip(np.arange(bw) / (bw * 0.42), 0, 1); fm *= ramp[None, :] ** 1.4
fm *= np.clip((bh - np.arange(bh)) / 120, 0, 1)[:, None] * 0 + 1
bg.paste(bo, (W - bw + 120, -10), Image.fromarray((fm * 255).astype('uint8')))
dr = ImageDraw.Draw(bg); AN = lambda s: ImageFont.truetype(F + 'Anton-Regular.ttf', s)
def txt(t, x, y, sz, fill, sw=10):
    dr.text((x + 6, y + 8), t, font=AN(sz), fill=(0, 0, 0), stroke_width=sw, stroke_fill=(0, 0, 0))
    dr.text((x, y), t, font=AN(sz), fill=fill, stroke_width=sw, stroke_fill=(0, 0, 0))
txt('UN SOLO', 420, 60, 140, (255, 255, 255))
txt('PAÍS', 420, 205, 250, (255, 210, 31))
# etiqueta roja
lab = 'MÁS GRANDE QUE RUSIA'; f = AN(58); tw = dr.textbbox((0, 0), lab, font=f)[2]
box = Image.new('RGBA', (tw + 50, 96), (0, 0, 0, 0)); bd = ImageDraw.Draw(box)
bd.rounded_rectangle((0, 0, tw + 49, 95), 10, fill=(232, 50, 42), outline=(0, 0, 0), width=5); bd.text((25, 8), lab, font=f, fill='white')
box = box.rotate(3, expand=True, resample=Image.BICUBIC); bg.paste(box, (400, 560), box)
bg = bg.convert('RGB'); bg.save(R + '/../out/portada_EP04_bolivar.jpg', quality=93); bg.save(R + '/../out/portada_EP04_bolivar.png')
print('ok')
