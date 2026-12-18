# Pasa el montaje vertical a 16:9 (1920x1080): fondo desenfocado + video al centro + paneles laterales por tramo.
import json, subprocess
from PIL import Image, ImageDraw, ImageFont
P = 'projects/guardia-yt/'; B = P + 'build/'
f = lambda s: ImageFont.truetype('assets/fonts/Nunito-Black.ttf', s)
SEGS = json.load(open(B + 'segs.json'))
def label(s):
    if s.startswith('1') and s[1] in '1234': return 'p' + s[1]
    return {'00': 'intro', '01': 'intro', '20': 'alt', '21': 'alt', '22': 'alt', '23': 'alt', '30': 'fin'}[s[:2]]
def panel(lab):
    im = Image.new('RGBA', (1920, 1080), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    # izquierda: sello de la serie y en qué parte vas
    cx = 328; d.polygon([(cx, 250), (cx + 150, 330), (cx + 150, 700), (cx - 150, 700), (cx - 150, 330)], fill=(244, 239, 226, 235)); d.ellipse([cx - 16, 290, cx + 16, 322], fill=(10, 10, 12, 255))
    d.text((cx, 400), 'LA GUARDIA', font=f(40), fill=(16, 13, 14), anchor='mm'); d.text((cx, 450), 'DE NOCHE', font=f(40), fill=(195, 18, 31), anchor='mm')
    d.line([(cx - 110, 490), (cx + 110, 490)], fill=(16, 13, 14), width=3)
    sub = {'intro': ('HISTORIA', 'COMPLETA'), 'alt': ('FINAL', 'ALTERNATIVO'), 'fin': ('FIN', '')}.get(lab, ('PARTE', f'{lab[1]} DE 4'))
    d.text((cx, 560), sub[0], font=f(44), fill=(16, 13, 14), anchor='mm'); d.text((cx, 625), sub[1], font=f(44), fill=(16, 13, 14), anchor='mm')
    if lab[0] == 'p':   # barra de progreso de las 4 partes
        for i in range(4):
            x0 = cx - 150 + i * 78; d.rounded_rectangle([x0, 760, x0 + 66, 776], 8, fill=(255, 46, 62, 255) if i < int(lab[1]) else (255, 255, 255, 70))
    # derecha: pedido de comentario (fijo durante todo el video)
    rx = 1592; d.rounded_rectangle([rx - 230, 380, rx + 230, 700], 28, fill=(10, 11, 16, 210)); d.rounded_rectangle([rx - 230, 380, rx + 230, 700], 28, outline=(255, 46, 62, 255), width=4)
    d.text((rx, 440), '¿QUÉ HABRÍAS', font=f(40), fill=(255, 255, 255), anchor='mm'); d.text((rx, 490), 'ELEGIDO TÚ?', font=f(40), fill=(255, 255, 255), anchor='mm')
    for j, (L, col) in enumerate((('A', (47, 123, 255)), ('B', (255, 46, 62)))):
        x = rx - 70 + j * 140; d.rounded_rectangle([x - 45, 535, x + 45, 625], 18, fill=col + (255,)); d.text((x, 580), L, font=f(60), fill=(255, 255, 255), anchor='mm')
    d.text((rx, 665), 'Comenta abajo', font=f(30), fill=(220, 210, 210), anchor='mm')
    im.save(B + f'panel_{lab}.png')
labs = []; t = 0.0
for s, d_ in SEGS:
    lab = label(s)
    if labs and labs[-1][0] == lab: labs[-1][2] = t + d_
    else: labs.append([lab, t, t + d_])
    t += d_
for lab in {l[0] for l in labs}: panel(lab)
inp = ['-i', B + 'vertical.mkv']; fc = "[0:v]split[a][b];[a]scale=1920:-2,crop=1920:1080,boxblur=28:3,eq=brightness=-0.28:saturation=0.8[bg];[b]scale=-2:1080[fg];[bg][fg]overlay=(W-w)/2:0[v0]"
for i, (lab, a, b) in enumerate(labs):
    inp += ['-loop', '1', '-t', str(t), '-i', B + f'panel_{lab}.png']
    fc += f";[v{i}][{i+1}:v]overlay=0:0:enable='between(t,{a:.3f},{b:.3f})'[v{i+1}]"
cmd = ['ffmpeg', '-y', *inp, '-filter_complex', fc, '-map', f'[v{len(labs)}]', '-map', '0:a', '-t', str(t), '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-tune', 'animation', '-pix_fmt', 'yuv420p', '-c:a', 'pcm_s16le', B + 'wide.mkv']
subprocess.run(cmd, check=True, capture_output=True)
# volumen: −14 LUFS
m = subprocess.run(['ffmpeg', '-i', B + 'wide.mkv', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
I = float([l for l in m.splitlines() if l.strip().startswith('I:')][-1].split()[1]); g = -14 - I + 0.5
subprocess.run(['ffmpeg', '-y', '-i', B + 'wide.mkv', '-c:v', 'copy', '-af', f'volume={g:.2f}dB,alimiter=limit=0.72:attack=2:release=60:level=disabled', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', 'entregas/guardia_historia_completa_youtube.mp4'], check=True, capture_output=True)
print('medido', I, 'ganancia', round(g, 2)); print(labs)
