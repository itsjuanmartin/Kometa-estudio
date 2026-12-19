# Portada vertical 1080×1920 desde un fotograma del video + texto grande dentro de la zona segura.
# uso: python3 projects/portadas/portada.py video.mp4 segundo salida.png "LÍNEA 1" "LÍNEA 2" "chip" [color]
import sys, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
vid, sec, out, l1, l2, chip = sys.argv[1:7]; col = sys.argv[7] if len(sys.argv) > 7 else '#ff2e3e'
tmp = out + '.tmp.png'; subprocess.run(['ffmpeg', '-y', '-v', 'quiet', '-ss', sec, '-i', vid, '-frames:v', '1', tmp], check=True)
im = Image.open(tmp).convert('RGB'); im = ImageEnhance.Brightness(im).enhance(1.15)
band = im.crop((0, 1150, 1080, 1480)).filter(ImageFilter.GaussianBlur(28)); im.paste(band, (0, 1150))   # borra el subtítulo quemado detrás del título
d = ImageDraw.Draw(im, 'RGBA'); F = lambda n, s: ImageFont.truetype(f'assets/fonts/{n}', s)
for y in range(1100, 1920): d.line([(0, y), (1080, y)], fill=(0, 0, 0, int(min(220, (y - 1100) * 0.45))))
def fit(txt, fn, size, maxw):
    while ImageFont.truetype(f'assets/fonts/{fn}', size).getlength(txt) > maxw: size -= 4
    return F(fn, size)
f1 = fit(l1, 'Anton-Regular.ttf', 190, 760); f2 = fit(l2, 'Nunito-Black.ttf', 74, 740); fc = F('Nunito-Black.ttf', 40)
cw = fc.getlength(chip) + 60; d.rounded_rectangle([540 - cw / 2, 1060, 540 + cw / 2, 1124], 32, fill=col); d.text((540, 1093), chip, font=fc, fill='white', anchor='mm')
d.text((540, 1250), l1, font=f1, fill='white', anchor='mm', stroke_width=6, stroke_fill='black')
d.text((540, 1395), l2, font=f2, fill=col, anchor='mm', stroke_width=4, stroke_fill='black')
im.save(out); import os; os.remove(tmp); print(out)
