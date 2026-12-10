"""tools/short_follow.py — rehace un Short ya montado con make_short.py:
  1) gancho animado en los 2 primeros segundos (texto que entra de golpe + impacto + whoosh),
  2) «PARTE N» grande y fija bajo el vídeo,
  3) cierre nuevo animado: móvil con el perfil del canal, el dedo pulsa «Seguir» → «Siguiendo», chispas,
     «SÍGUENOS · Una historia real cada día» y la parte siguiente,
  4) voz del cierre y todo el audio igualados en volumen (-14 LUFS).

  python3 tools/short_follow.py --in shorts/short_1.mp4 --out serie/short_1.mp4 --part 1 --next "¿DÓNDE PONDRÍAS|LA CAPITAL?" \
      --hook "MÁS GRANDE|QUE RUSIA" --audio assets/cierres_shorts/audio/cierre_siguiente_parte.mp3 --grid a.jpg b.jpg ...
"""
import argparse, math, os, random, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'audio'))
import make_short as MS
import reend_short as RE
import sfx as SFX
from dsp import write_wav

ROOT = MS.ROOT; FB = MS.FB; AN = os.path.join(ROOT, 'assets/fonts/Anton-Regular.ttf')
W, H, FPS = 1080, 1920, 30
YEL, OL, WHITE, BLUE, GOLD = (255, 210, 31), (20, 16, 14), (255, 255, 255), (0, 149, 246), (255, 200, 60)
HANDLE, BIO = 'y.si.te.tocara.a.ti', ['Historias reales contadas', 'como si te pasaran a ti']
F = lambda p, s: ImageFont.truetype(p, s)


def ease_out(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def back(x): x = min(max(x, 0), 1); c = 1.9; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def run(c): subprocess.run(c, check=True)


def background():
    yy, xx = np.mgrid[0:H, 0:W]; t = yy / H; bg = np.zeros((H, W, 3))
    for c, (a, b) in enumerate([(4, 10), (6, 22), (20, 60)]): bg[..., c] = a + (b - a) * np.sin(t * math.pi) ** 0.8
    d = np.sqrt(((xx - 540) / W) ** 2 + ((yy - 900) / H * 1.4) ** 2); bg += (np.clip(1 - d / 0.6, 0, 1) ** 2)[..., None] * np.array([110, 78, 8])
    im = Image.fromarray(np.clip(bg, 0, 255).astype('uint8')); st = Image.new('L', (W, H)); sd = ImageDraw.Draw(st); rnd = random.Random(3)
    for _ in range(700):
        x, y, r = rnd.randrange(W), rnd.randrange(H), rnd.choice([0, 0, 1, 1, 2]); sd.ellipse((x - r, y - r, x + r, y + r), fill=rnd.randint(80, 255))
    return Image.composite(Image.new('RGB', (W, H), (255, 248, 230)), im, st.filter(ImageFilter.GaussianBlur(0.6)))


def pill(text, font, fill, fg, pad=(34, 14), r=None, outline=OL, ow=6):
    d = ImageDraw.Draw(Image.new('RGB', (1, 1))); b = d.textbbox((0, 0), text, font=font); w, h = b[2] - b[0], b[3] - b[1]
    im = Image.new('RGBA', (w + 2 * pad[0], h + 2 * pad[1] + 8), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
    dd.rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=r or im.height // 2, fill=fill, outline=outline, width=ow)
    dd.text((pad[0] - b[0], pad[1] - b[1] + 2), text, font=font, fill=fg); return im


def paste_scaled(dst, im, cx, cy, s, rot=0, alpha=1.0):
    if s <= 0.01 or alpha <= 0: return
    im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
    if rot: im = im.rotate(rot, expand=True, resample=Image.BICUBIC)
    if alpha < 1: a = im.getchannel('A').point(lambda v: int(v * alpha)); im.putalpha(a)
    dst.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))


def phone_screen(logo, grid, scroll, following, press):
    """Pantalla del móvil (560x1060): perfil del canal + cuadrícula de vídeos que se desplaza."""
    sw, sh = 560, 1060; sc = Image.new('RGBA', (sw, sh), (255, 255, 255, 255)); d = ImageDraw.Draw(sc)
    gw = sw // 3; th = int(gw * 1.33); y0 = 300
    for i, g in enumerate(grid * 3):
        x, y = (i % 3) * gw, y0 + (i // 3) * (th + 3) - int(scroll)
        if y > sh or y + th < y0 - th: continue
        sc.paste(g.resize((gw - 3, th)), (x, y))
    d.rectangle((0, 0, sw, y0 - 2), fill=WHITE); d.rounded_rectangle((200, 18, 360, 52), 17, fill=(10, 10, 10))
    av = logo.resize((120, 120)); m = Image.new('L', (120, 120)); ImageDraw.Draw(m).ellipse((0, 0, 119, 119), fill=255); sc.paste(av, (26, 84), m)
    d.text((166, 92), HANDLE, font=F(FB, 32), fill=(15, 15, 15))
    for k, l in enumerate(BIO): d.text((166, 140 + k * 34), l, font=F(FB, 26), fill=(110, 110, 110))
    bx0, by0, bx1, by1 = 26, 222, sw - 26, 284; s = 1 - 0.06 * press; cx, cy = (bx0 + bx1) / 2, (by0 + by1) / 2
    bx0, bx1, by0, by1 = cx - (cx - bx0) * s, cx + (bx1 - cx) * s, cy - (cy - by0) * s, cy + (by1 - cy) * s
    d.rounded_rectangle((bx0, by0, bx1, by1), 16, fill=(225, 228, 233) if following else BLUE)
    lab = 'Siguiendo' if following else 'Seguir'; f = F(FB, 34); w = d.textbbox((0, 0), lab, font=f)[2]
    d.text((cx - w / 2, cy - 22), lab, font=f, fill=(20, 20, 20) if following else WHITE)
    return sc, (cx, cy)


def end_clip(out, logo_path, grid_paths, part, of, nxt, audio, tmp):
    logo = Image.open(logo_path).convert('RGB'); grid = []
    for p in grid_paths:
        g = Image.open(p).convert('RGB'); tw = int(g.height * 0.75); grid.append(g.crop(((g.width - tw) // 2, 0, (g.width + tw) // 2, g.height)))
    vd = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', audio]).decode())
    T = max(5.2, 1.2 + vd + 1.2); N = int(T * FPS); bg = background().convert('RGBA')
    last = part >= of
    title = pill('¿TE GUSTÓ ESTA HISTORIA?', F(FB, 56), YEL, OL, pad=(36, 14), r=24)
    if last: chip = pill('MIRA EL VÍDEO COMPLETO', F(AN, 92), (232, 50, 42), WHITE, pad=(44, 4), r=28, ow=7); sub = 'LINK EN MI PERFIL'
    else: chip = pill(f'MIRA LA PARTE {part + 1}', F(AN, 104), (232, 50, 42), WHITE, pad=(44, 4), r=28, ow=7); sub = '«' + nxt.replace('|', ' ') + '» · EN MI PERFIL'
    subp = pill(sub, F(FB, 34), WHITE, OL, pad=(26, 8), ow=4)
    follow = pill('SÍGUENOS', F(AN, 120), YEL, OL, pad=(60, 10), r=34, ow=8); tag = F(FB, 46)
    bez = Image.new('RGBA', (600, 1100), (0, 0, 0, 0)); ImageDraw.Draw(bez).rounded_rectangle((0, 0, 599, 1099), 70, fill=(12, 12, 14), outline=(70, 70, 80), width=4)
    mask = Image.new('L', (560, 1060)); ImageDraw.Draw(mask).rounded_rectangle((0, 0, 559, 1059), 52, fill=255)
    tap_t = 1.55; sparks = [(random.Random(i).uniform(0, 2 * math.pi), random.Random(i + 99).uniform(380, 900)) for i in range(26)]
    for i in range(N):
        t = i / FPS; fr = bg.copy()
        # halo que respira
        paste_scaled(fr, title, 540, 120, back((t - 0.08) / 0.35), rot=-2)
        paste_scaled(fr, chip, 540, 250, back((t - 0.4) / 0.3) * (1 + 0.035 * math.sin(max(0, t - 0.8) * 6)), rot=2)
        paste_scaled(fr, subp, 540, 368, back((t - 0.6) / 0.3))
        py = 1920 + 600 - (1920 + 600 - 940) * back((t - 0.25) / 0.55)
        following = t >= tap_t + 0.08; press = max(0, 1 - abs(t - tap_t) / 0.12)
        sc, (bcx, bcy) = phone_screen(logo, grid, max(0, t - 0.6) * 60, following, press)
        ph = Image.new('RGBA', (600, 1100), (0, 0, 0, 0)); ph.alpha_composite(bez); ph.paste(sc, (20, 20), mask)
        phs = 0.9; px0 = 540 - 300 * phs; py0 = py - 550 * phs
        fr.alpha_composite(ph.resize((int(600 * phs), int(1100 * phs)), Image.LANCZOS), (int(px0), int(py0)))
        bx, by = px0 + (20 + bcx) * phs, py0 + (20 + bcy) * phs
        # dedo: llega, pulsa y se va
        if 0.9 < t < tap_t + 0.6:
            k = ease_out((t - 0.9) / (tap_t - 0.9)); fx = bx + 120 + (1 - k) * 260; fy = by + 70 + (1 - k) * 380 + (14 if abs(t - tap_t) < 0.08 else 0)
            fd = ImageDraw.Draw(fr); fd.ellipse((fx - 46, fy - 46, fx + 46, fy + 46), fill=(255, 255, 255, 210), outline=OL, width=5)
            if abs(t - tap_t) < 0.25:
                rr = 60 + (t - tap_t + 0.25) * 260; fd.ellipse((bx - rr, by - rr * 0.45, bx + rr, by + rr * 0.45), outline=(255, 255, 255, int(200 * (1 - (t - tap_t + 0.25) / 0.5))), width=6)
        # chispas doradas al seguir
        if tap_t < t < tap_t + 1.0:
            k = (t - tap_t) / 1.0; fd = ImageDraw.Draw(fr)
            for a, v in sparks:
                x, y = bx + math.cos(a) * v * k, by + math.sin(a) * v * k * 0.8 + 300 * k * k; r = 9 * (1 - k) + 2
                fd.ellipse((x - r, y - r, x + r, y + r), fill=GOLD + (int(255 * (1 - k)),))
            if k < 0.6: paste_scaled(fr, pill('+1', F(FB, 54), YEL, OL, pad=(22, 6)), bx + 170, by - 60 - 140 * k, 1.0, alpha=1 - k / 0.6)
        # SÍGUENOS que late + frase
        s = back((t - tap_t - 0.15) / 0.35); s *= 1 + 0.04 * math.sin(max(0, t - tap_t - 0.5) * 7)
        paste_scaled(fr, follow, 540, 1620, s, rot=-3)
        if t > tap_t + 0.4:
            a = min(1, (t - tap_t - 0.4) / 0.3); dd = ImageDraw.Draw(fr); s2 = 'Una historia real cada día'; w = dd.textbbox((0, 0), s2, font=tag)[2]
            dd.text((540 - w / 2, 1745), s2, font=tag, fill=(255, 255, 255, int(255 * a)), stroke_width=4, stroke_fill=(0, 0, 0, int(200 * a)))
        if t > T - 0.25: fr = Image.blend(fr, Image.new('RGBA', (W, H), (0, 0, 0, 255)), (t - T + 0.25) / 0.25)
        fr.convert('RGB').save(f'{tmp}/e_{i:04d}.jpg', quality=90)
    # audio: whoosh de entrada, voz normalizada, pop al pulsar, ding al seguir, brillo final
    sr = 48000; mix = np.zeros((int(T * sr) + sr, 2), np.float32)
    def put(x, at, db): a = int(at * sr); x = x[: len(mix) - a]; mix[a:a + len(x)] += x * 10 ** (db / 20)
    put(SFX.make('whoosh', dur=0.7), 0.15, -10); put(SFX.make('pop'), tap_t, -6); put(SFX.make('ding'), tap_t + 0.06, -12); put(SFX.make('shimmer'), tap_t + 0.1, -18)
    write_wav(f'{tmp}/sfx.wav', mix[: int(T * sr)])
    run(['ffmpeg', '-v', 'error', '-y', '-i', audio, '-af', 'loudnorm=I=-15:TP=-1.5:LRA=7,aresample=48000', '-ac', '2', f'{tmp}/voice.wav'])
    run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', f'{tmp}/e_%04d.jpg', '-i', f'{tmp}/sfx.wav', '-i', f'{tmp}/voice.wav',
         '-filter_complex', '[2:a]adelay=1000|1000[v];[1:a][v]amix=inputs=2:normalize=0:duration=first[a]', '-map', '0:v', '-map', '[a]', '-t', f'{T:.3f}',
         '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', '-r', str(FPS), '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', out])


def hook_frames(tmp, hook, dur=1.9):
    lines = hook.split('|'); f = F(AN, 150); frames = int(dur * FPS)
    blocks = [pill(l, f, YEL if k == 0 else WHITE, OL, pad=(40, 6), r=22, ow=8) for k, l in enumerate(lines)]
    for i in range(frames):
        t = i / FPS; im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        a = 1 if t < dur - 0.25 else max(0, (dur - t) / 0.25)
        d.rectangle((0, 610, W, 1218), fill=(0, 0, 0, int(110 * a)))
        for k, b in enumerate(blocks):
            s = back((t - 0.05 - k * 0.12) / 0.28) * (1 + 0.03 * math.sin(t * 9)); sh = (6 if t < 0.25 else 0) * math.sin(t * 80)
            paste_scaled(im, b, 540 + sh, 830 + k * 190, s * 0.9, rot=-3 if k == 0 else 2, alpha=a)
        if t < 0.1: d.rectangle((0, 0, W, H), fill=(255, 255, 255, int(160 * (1 - t / 0.1))))
        im.save(f'{tmp}/h_{i:04d}.png')
    return dur


def parte_label(path, part, of):
    """«PARTE N» grande y fijo bajo el vídeo (como los reels por partes que la gente busca)."""
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    big = pill(f'PARTE {part}', F(AN, 150), (232, 50, 42), WHITE, pad=(56, 2), r=34, ow=9)
    paste_scaled(im, big, 540, 1440, 1.0, rot=-3)
    s = f'DE {of}' if part < of else 'FINAL'
    paste_scaled(im, pill(s, F(FB, 44), YEL, OL, pad=(26, 6), ow=5), 540, 1572, 1.0, rot=2)
    im.save(path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--in', dest='inp', required=True); ap.add_argument('--out', required=True); ap.add_argument('--part', type=int, required=True)
    ap.add_argument('--of', type=int, default=5); ap.add_argument('--next', default=''); ap.add_argument('--hook', required=True); ap.add_argument('--audio', required=True)
    ap.add_argument('--grid', nargs='+', required=True); ap.add_argument('--logo', default=os.path.join(ROOT, MS.BRANDS['ytt']['logo']))
    a = ap.parse_args()
    tmp = os.path.splitext(a.out)[0] + '_tmp'; os.makedirs(tmp, exist_ok=True)
    cut = RE.card_start(a.inp); parte_label(f'{tmp}/sticker.png', a.part, a.of)
    hd = hook_frames(tmp, a.hook)
    sr = 48000; fx = np.zeros((int(3 * sr), 2), np.float32)
    for name, at, db, kw in [('impact', 0.0, -4, {}), ('whoosh', 0.02, -9, {'dur': 0.6}), ('hit', 0.17, -8, {})]:
        x = SFX.make(name, **kw); s = int(at * sr); x = x[: len(fx) - s]; fx[s:s + len(x)] += x * 10 ** (db / 20)
    write_wav(f'{tmp}/hook.wav', fx)
    run(['ffmpeg', '-v', 'error', '-y', '-i', a.inp, '-i', f'{tmp}/sticker.png', '-framerate', str(FPS), '-i', f'{tmp}/h_%04d.png', '-i', f'{tmp}/hook.wav', '-t', f'{cut:.3f}',
         '-filter_complex', f'[0:v][1:v]overlay=0:0[s];[s][2:v]overlay=0:0:eof_action=pass[v];'
                            f'[0:a]afade=t=in:d=0.08,afade=t=out:st={max(0, cut - 0.15):.3f}:d=0.15[b];[b][3:a]amix=inputs=2:normalize=0:duration=first[a]',
         '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-r', str(FPS), '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', f'{tmp}/body.mp4'])
    end_clip(f'{tmp}/end.mp4', a.logo, a.grid, a.part, a.of, a.next, a.audio, tmp)
    open(f'{tmp}/list.txt', 'w').write("file 'body.mp4'\nfile 'end.mp4'\n")
    run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{tmp}/list.txt', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11',
         '-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', a.out])
    print('OK', a.out, f'cut {cut:.2f}s + hook {hd}s')


if __name__ == '__main__':
    main()
