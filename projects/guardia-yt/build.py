# LA GUARDIA DE NOCHE · historia completa para YouTube (16:9). Usa las 4 partes ya entregadas, quita los «vota» y los
# finales de cada parte, mete tarjetas «EL PÚBLICO ELIGIÓ», abre con el momento más tenso (regla: primera imagen = pregunta),
# y cierra con lo que pasaba si elegías la otra opción (voz del narrador) + pedido de suscripción.
# uso: python3 projects/guardia-yt/build.py   → entregas/guardia_historia_completa_youtube.mp4
import os, sys, subprocess, json, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, 'audio')
from dsp import SR, secs, write_wav, lp, hp, noise
import sfx as S, trend as TR
P = 'projects/guardia-yt/'; B = P + 'build/'; os.makedirs(B, exist_ok=True)
F = {k: f'assets/fonts/{v}' for k, v in dict(ui='Nunito-Black.ttf', big='Anton-Regular.ttf', mono='SpecialElite-Regular.ttf').items()}
font = lambda k, s: ImageFont.truetype(F[k], s)
GV = 'projects/guardia/voz/'; CV = 'series/la-circular/voz/'
ENT = {n: f'entregas/guardia_parte{n}.mp4' for n in (1, 2, 3, 4)}
RED, CREAM, INK = (195, 18, 31), (244, 239, 226), (12, 11, 14)
def run(*a): subprocess.run(a, check=True, capture_output=True)
VENC = ['-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-r', '30']
AENC = ['-c:a', 'pcm_s16le', '-ar', '48000', '-ac', '2']

def ctext(d, xy, s, f, fill, anchor='mm', spacing=0):
    d.text(xy, s, font=f, fill=fill, anchor=anchor)

def tag(d, cx, top, lines, scale=1.0):   # etiqueta de precio (sello de la serie)
    w, h = int(340 * scale), int(560 * scale)
    d.polygon([(cx, top), (cx + w // 2, top + int(90 * scale)), (cx + w // 2, top + h), (cx - w // 2, top + h), (cx - w // 2, top + int(90 * scale))], fill=CREAM)
    d.ellipse([cx - 18 * scale, top + 44 * scale, cx + 18 * scale, top + 80 * scale], fill=INK)
    y = top + int(150 * scale)
    for s, sz, col in lines:
        ctext(d, (cx, y), s, font('ui', int(sz * scale)), col); y += int((sz + 22) * scale)

def card(path, draw):
    im = Image.new('RGB', (1080, 1920), (7, 8, 12)); d = ImageDraw.Draw(im)
    g = Image.new('L', (1080, 1920), 0); ImageDraw.Draw(g).ellipse([-200, 300, 1280, 1500], fill=120); g = g.filter(ImageFilter.GaussianBlur(220))
    im.paste(Image.new('RGB', (1080, 1920), (90, 16, 24)), (0, 0), g); d = ImageDraw.Draw(im); draw(im, d); im.save(path)

def still_card(path, src, t, label, sub, line):   # fotograma de la parte + rótulo + la frase alternativa (tapa el subtítulo original)
    run('ffmpeg', '-y', '-ss', str(t), '-i', src, '-frames:v', '1', B + 'tmp.png')
    im = Image.open(B + 'tmp.png').convert('RGB').resize((1080, 1920)).filter(ImageFilter.GaussianBlur(16))   # desenfocado: «la otra realidad» y sin subtítulos viejos
    im = Image.blend(im, Image.new('RGB', im.size, (0, 0, 0)), 0.25)
    sh = Image.new('L', im.size, 0); sd = ImageDraw.Draw(sh)
    for y in range(760, 1600): sd.line([(0, y), (1080, y)], fill=int(235 * min(1, (y - 760) / 120, (1600 - y) / 120)))
    for y in range(0, 250): sd.line([(0, y), (1080, y)], fill=int(230 * min(1, (250 - y) / 60)))
    im.paste(Image.new('RGB', im.size, (6, 6, 9)), (0, 0), sh); d = ImageDraw.Draw(im)
    d.rounded_rectangle([170, 250, 910, 460], 24, fill=(10, 10, 14)); d.rounded_rectangle([170, 250, 910, 460], 24, outline=(47, 123, 255), width=6)
    ctext(d, (540, 310), label, font('ui', 44), (120, 170, 255)); ctext(d, (540, 395), sub, font('ui', 52), (255, 255, 255))
    fl = font('ui', 54); words = line.split(); rows = ['']
    for w in words:
        tr = (rows[-1] + ' ' + w).strip()
        if d.textlength(tr, font=fl) > 700: rows.append(w)
        else: rows[-1] = tr
    y0 = 1180 - (len(rows) - 1) * 40
    for i, r in enumerate(rows): ctext(d, (540, y0 + i * 80), r, fl, (255, 255, 255))
    im.save(path)

def seg_img(out, png, dur, wav=None, zoom=0.06):
    vf = f"scale=1188:2112,zoompan=z='1+{zoom}*on/({dur}*30)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={int(dur*30)}:s=1080x1920:fps=30"
    a = ['-i', wav] if wav else ['-f', 'lavfi', '-t', str(dur), '-i', 'anullsrc=r=48000:cl=stereo']
    run('ffmpeg', '-y', '-loop', '1', '-t', str(dur), '-i', png, *a, '-vf', vf, '-t', str(dur), *VENC, *AENC, '-shortest', out)

def seg_cut(out, src, a, b, fin=0.0, fout=0.35):
    if os.path.exists(out) and os.environ.get('REUSE'): return
    d = b - a
    af = f"afade=t=in:d={max(fin,0.01)},afade=t=out:st={d - fout}:d={fout}"
    vf = f"fade=t=out:st={d - 0.12}:d=0.12" if fout > 0.2 else 'null'
    run('ffmpeg', '-y', '-ss', str(a), '-t', str(d), '-i', src, '-vf', vf, '-af', af, *VENC, *AENC, out)

def voice(src, a, b, gain_db):
    x = subprocess.run(['ffmpeg', '-v', 'quiet', '-ss', str(a), '-t', str(b - a), '-i', src, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
    x = np.frombuffer(x, np.float32).copy(); n = len(x); f = secs(0.02); x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
    r = np.sqrt(np.mean(x[np.abs(x) > 0.01] ** 2)) + 1e-9; return x * (10 ** (gain_db / 20) / r)

def bed(dur, seed=1, music=None, off=0.0, lvl=-22):
    n = secs(dur); m = np.zeros((n, 2), np.float32)
    if music:
        raw = subprocess.run(['ffmpeg', '-v', 'quiet', '-ss', str(off), '-t', str(dur), '-i', music, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
        mu = np.frombuffer(raw, np.float32).reshape(-1, 2).copy()[:n]; mu /= np.sqrt(np.mean(mu ** 2)) + 1e-9; m[:len(mu)] += mu * 10 ** (lvl / 20)
    return m

def put(buf, x, at, g=0.0):
    x = x if x.ndim == 2 else np.stack([x, x], 1); i = secs(at); k = min(len(x), len(buf) - i)
    if k > 0: buf[i:i + k] += x[:k] * 10 ** (g / 20)

def wav(path, buf, fade_out=0.3):
    k = secs(fade_out); buf[-k:] *= np.linspace(1, 0, k)[:, None]; buf = buf / max(1.0, np.abs(buf).max() / 0.89); write_wav(path, buf)

segs = []
# ---- 0 · apertura: lo más tenso, sin contexto (P3: «algo alto avanza… veinte metros… doce») ----
seg_cut(B + '00_cold.mp4', ENT[3], 65.75, 72.55, fin=0.05, fout=0.25); segs.append('00_cold.mp4')
# ---- 1 · título + voz «Esta es la historia completa…» ----
def title(im, d):
    tag(d, 540, 380, [('LA GUARDIA', 46, INK), ('DE NOCHE', 46, RED), ('', 10, INK), ('HISTORIA', 50, INK), ('COMPLETA', 50, INK)], 1.15)
    ctext(d, (540, 1150), '4 PARTES · SIN CORTES', font('ui', 56), (255, 255, 255))
    ctext(d, (540, 1240), 'Y al final: lo que pasaba si elegías lo contrario', font('ui', 34), (220, 200, 200))
    d.rounded_rectangle([330, 1330, 750, 1410], 40, fill=(255, 255, 255)); ctext(d, (540, 1370), '🎧  PONTE AUDÍFONOS'.replace('🎧  ', ''), font('ui', 38), INK)
card(B + 'title.png', title)
v = voice(CV + '0_canal.mp3', 15.70, 22.85, -18); dur = len(v) / SR + 1.1
m = bed(dur); put(m, TR.boom(1.8, 0.8), 0.0, -8); put(m, v, 0.45); put(m, S.whoosh(0.6, pitch=0.8), dur - 0.6, -14); wav(B + 'title.wav', m)
seg_img(B + '01_title.mp4', B + 'title.png', dur, B + 'title.wav'); segs.append('01_title.mp4')
# ---- partes + tarjetas «EL PÚBLICO ELIGIÓ» ----
CUT = {1: 106.5, 2: 84.35, 3: 88.75, 4: 85.75}
WIN = {1: ('TE QUEDAS QUIETO', 'con eso a tu espalda'), 2: ('CORRES A LA ENTRADA', 'a avisarle a tu hermana'), 3: ('LA DEJAS AFUERA', 'con eso a cinco metros')}
for n in (1, 2, 3, 4):
    seg_cut(B + f'1{n}_parte.mp4', ENT[n], 0, CUT[n], fin=0.02, fout=0.4); segs.append(f'1{n}_parte.mp4')
    if n in WIN:
        def elig(im, d, n=n):
            ctext(d, (540, 640), f'FIN DE LA PARTE {n}', font('ui', 40), (200, 190, 190))
            ctext(d, (540, 760), 'EL PÚBLICO ELIGIÓ', font('ui', 70), (255, 255, 255))
            d.rounded_rectangle([170, 850, 910, 1040], 30, fill=(16, 18, 26)); d.rounded_rectangle([170, 850, 910, 1040], 30, outline=(255, 46, 62), width=7)
            d.rounded_rectangle([200, 880, 330, 1010], 22, fill=(255, 46, 62)); ctext(d, (265, 945), 'B', font('ui', 96), (255, 255, 255))
            sz = 46
            while d.textlength(WIN[n][0], font=font('ui', sz)) > 520: sz -= 2
            ctext(d, (615, 922), WIN[n][0], font('ui', sz), (255, 255, 255)); ctext(d, (615, 985), WIN[n][1], font('ui', 30), (200, 200, 210))
            ctext(d, (540, 1200), '¿Tú qué habrías elegido? Comenta A o B 👇'.replace(' 👇', ''), font('ui', 34), (230, 220, 220))
        card(B + f'el{n}.png', elig); m = bed(2.6); put(m, TR.whoosh_up(0.5), 0.0, -10); put(m, TR.boom(1.6, 0.9), 0.25, -6); put(m, S.pop(0.15), 0.3, -10)
        wav(B + f'el{n}.wav', m); seg_img(B + f'1{n}_elige.mp4', B + f'el{n}.png', 2.6, B + f'el{n}.wav', zoom=0.04); segs.append(f'1{n}_elige.mp4')
# ---- 2 · ¿y si hubieras elegido distinto? ----
def otra(im, d):
    ctext(d, (540, 760), '¿Y SI HUBIERAS', font('ui', 80), (255, 255, 255)); ctext(d, (540, 860), 'ELEGIDO DISTINTO?', font('ui', 80), (255, 70, 80))
    ctext(d, (540, 990), 'Lo que pasaba con la opción A', font('ui', 38), (210, 200, 200))
card(B + 'otra.png', otra)
v = voice(CV + '0_canal.mp3', 23.15, 26.60, -18); dur = len(v) / SR + 0.7
m = bed(dur); put(m, TR.reverse_swell(0.6), 0.0, -12); put(m, v, 0.25); wav(B + 'otra.wav', m)
seg_img(B + '20_otra.mp4', B + 'otra.png', dur, B + 'otra.wav'); segs.append('20_otra.mp4')
ALTS = [(ENT[1], 51.18, 'PARTE 1 · OPCIÓN A', 'Te dabas la vuelta', GV + '1_narrador_a.mp3', 78.10, 83.35, 'Te diste la vuelta… y no había nadie. Solo el café de Ramírez, todavía caliente.'),
        (ENT[2], 56.84, 'PARTE 2 · OPCIÓN A', 'Te ibas con Ramírez', GV + '2_narrador_b.mp3', 0.0, 5.35, 'Te fuiste con Ramírez… y te llevó a un lugar que no aparece en ningún plano: la bodega del sótano.'),
        (ENT[3], 76.97, 'PARTE 3 · OPCIÓN A', 'Le abrías a tu hermana', GV + '2_narrador_b.mp3', 82.05, 87.62, 'Abriste. Tu hermana entró corriendo… pero la cortina tardó un segundo de más en bajar.')]
for i, (src, t, lab, sub, vs, a, b, line) in enumerate(ALTS):
    still_card(B + f'alt{i}.png', src, t, lab, sub, line)
    v = voice(vs, a, b, -18); dur = len(v) / SR + 1.0
    m = bed(dur, music='assets/music/terror/Long_Note_Two.mp3', off=20 + i * 9, lvl=-27); put(m, S.whoosh(0.5, pitch=0.9), 0.0, -14); put(m, v, 0.35)
    if i == 2: put(m, TR.boom(2.0, 0.7), dur - 0.9, -7)
    wav(B + f'alt{i}.wav', m); seg_img(B + f'2{i+1}_alt.mp4', B + f'alt{i}.png', dur, B + f'alt{i}.wav', zoom=0.08); segs.append(f'2{i+1}_alt.mp4')
# ---- 3 · cierre: suscríbete + siguiente historia ----
def cierre(im, d):
    tag(d, 540, 300, [('LA GUARDIA', 40, INK), ('DE NOCHE', 40, RED), ('', 6, INK), ('FIN', 120, INK)], 1.0)
    d.rounded_rectangle([260, 1010, 820, 1120], 55, fill=(255, 0, 0)); ctext(d, (540, 1065), 'SUSCRÍBETE', font('ui', 58), (255, 255, 255))
    ctext(d, (540, 1200), 'Cada semana abrimos un archivo nuevo', font('ui', 36), (230, 220, 220))
    d.rounded_rectangle([220, 1300, 860, 1420], 20, fill=(35, 48, 143)); ctext(d, (540, 1340), 'SIGUIENTE HISTORIA', font('ui', 30), (200, 210, 255)); ctext(d, (540, 1388), 'LA CIRCULAR', font('ui', 46), (255, 255, 255))
card(B + 'cierre.png', cierre)
v = voice(CV + '0_canal.mp3', 26.55, 32.30, -18); dur = len(v) / SR + 2.2
m = bed(dur, music='assets/music/terror/Unease_Piano.mp3', off=4, lvl=-24); put(m, S.pop(0.15), 0.2, -10); put(m, v, 0.4); put(m, TR.wa_pop(), 1.3, -12); wav(B + 'cierre.wav', m, 1.2)
seg_img(B + '30_cierre.mp4', B + 'cierre.png', dur, B + 'cierre.wav', zoom=0.04); segs.append('30_cierre.mp4')

# ---- unir (vertical) ----
open(B + 'list.txt', 'w').write(''.join(f"file '{s}'\n" for s in segs))
run('ffmpeg', '-y', '-f', 'concat', '-safe', '0', '-i', B + 'list.txt', '-c:v', 'copy', '-c:a', 'pcm_s16le', B + 'vertical.mkv')
durs = [float(subprocess.run(['ffprobe', '-v', 'quiet', '-show_entries', 'format=duration', '-of', 'csv=p=0', B + s], capture_output=True, text=True).stdout) for s in segs]
json.dump(list(zip(segs, durs)), open(B + 'segs.json', 'w'), indent=1)
print('vertical listo', round(sum(durs), 1), 's')
