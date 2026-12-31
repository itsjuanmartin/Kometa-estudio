"""Loop: por qué siempre vemos la misma cara de la Luna — 9:16, 24 s (3 órbitas), sin música.
Órbita 1: la Luna gira y nos muestra siempre la misma cara (recuadro «desde la Tierra»: cambian las fases, no la cara).
Órbita 2: «si NO girara» → en el recuadro aparece la cara oculta.  Órbita 3: vuelve a girar + gancho a las 18:00.
python3 luna_cara.py prueba T… | render ini fin paso resto | audio | montaje"""
import numpy as np, cv2, sys, os, math, subprocess
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
import giro3d as G3
G0, L, fp, f, F32 = G3.G0, G3.L, G3.fp, G3.f, G3.F32
W, H, FPS, DUR = 1080, 1920, 30, 24.0
TAU = 2 * math.pi; K = G3.K; S0 = G3.S0; P = 8.0
def sm(a, b, x): x = min(1., max(0., (x - a) / (b - a))); return x * x * (3 - 2 * x)
eo = lambda k: 1 - (1 - min(1., max(0., k))) ** 3
def bump(a, b, c, d, t): return sm(a, b, t) * (1 - sm(c, d, t))
TEX = G0.TEX
@lru_cache(None)
def tx(n):
    G0.init()
    if n == 'moon':
        im = cv2.resize(cv2.imread(TEX + '8k_moon.jpg'), (4096, 2048), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; return F32(im[..., ::-1] ** 2.2 * 1.15)
    return G0.TX[n]

RE, RM, DM = .34, .135, 1.55
EC = np.array([0., 0., 0.])                      # Tierra en el centro de la escena
SUN = np.array([-60., 25., 6.]) * 3                # Sol lejano: fases
SG, S0M = -1., .25                                # sentido del giro de bloqueo (ajustado a ojo) y longitud que mira a la Tierra
def th(t): return TAU * t / P + .35
def mpos(t): a = th(t); return EC + np.array([DM * math.cos(a), DM * math.sin(a), 0.])
def libre(t): return sm(7.2, 8.8, t) * (1 - sm(15.2, 16.8, t))   # 0 = bloqueada, 1 = no gira
def mspin(t):
    # bloqueada: el giro sigue a la órbita. Libre: se congela. Las dos coinciden en t=8 y t=16 (misma fase orbital)
    lock = S0M + SG * th(t) / TAU; frz = S0M + SG * th(8.0) / TAU
    a = libre(t); return lock * (1 - a) + frz * a
def wp(p): return S0 + np.asarray(p, float) * K
def mkcam(c, look, fo, cx, cy, up=(0, 0, 1.)):
    fw = np.asarray(look, float) - c; fw /= np.linalg.norm(fw); R = np.cross(fw, up); R /= np.linalg.norm(R); U = np.cross(R, fw)
    return F32(np.concatenate([wp(c), R, U, fw, [fo, cx, cy]]))
def camara(t):
    a = .55 + .25 * math.sin(TAU * t / DUR); r = 3.15; z = 1.55 + .12 * math.cos(TAU * t / DUR)
    c = np.array([r * math.cos(a - 1.75), r * math.sin(a - 1.75), z]); look = np.array([0., 0., -.05])
    return mkcam(c, look, W * 1.25, W * .5, H * .50)
def proy(cam, Pw): d = np.asarray(Pw, float) - cam[:3]; z = d @ cam[9:12]; return cam[13] + cam[12] * (d @ cam[3:6]) / max(z, 1e-9), cam[14] - cam[12] * (d @ cam[6:9]) / max(z, 1e-9), z
AXM = np.array([0, 0, 1.]); AXE = np.array([math.sin(.41) * .7, -math.sin(.41) * .7, math.cos(.41)])

def planeta(o, w, h, cam, n, c, r, ax, sp, atm):
    T = tx(n); L.planeta(fp(o), w, h, fp(cam), fp(F32(wp(c))), f(r * K), fp(F32(ax)), f(sp), fp(T), T.shape[1], T.shape[0], fp(F32(wp(SUN))), None, 0, f(1.24), f(2.3), fp(F32(atm)), f(1.0))
def escena(t):
    G0.init()
    if not G3.MAPA: L.mapa(6000000); G3.MAPA = True
    cam = camara(t); o = np.zeros((H, W, 3), np.float32)
    k = .5; w, h = int(W * k), int(H * k); v = np.zeros((h, w, 3), np.float32)
    L.volumen(fp(v), w, h, f(k), fp(cam), f(.30), f(1.0), 90); v = cv2.GaussianBlur(v, (0, 0), .8); o += cv2.resize(v, (W, H), interpolation=cv2.INTER_CUBIC).clip(0) * .3
    L.estrellas(fp(o), W, H, fp(cam), f(.9), f(1.4), f(.05))
    # órbita tenue y estela
    E = F32([(*wp(EC), RE * K)])
    th0 = np.linspace(0, TAU, 900); pts = np.stack([np.cos(th0) * DM, np.sin(th0) * DM, 0 * th0], 1) * K + S0
    L.estela(fp(o), W, H, fp(cam), fp(F32(np.concatenate([pts, np.full((900, 1), .22), np.full((900, 1), .012 * K)], 1))), 900, fp(F32((.6, .7, .9))), fp(E), 1, f(2.2), f(.75))
    a0 = th(t); u = np.linspace(0, 1, 500) ** 1.3; tt = a0 - u * 2.0; pts = np.stack([np.cos(tt) * DM, np.sin(tt) * DM, 0 * tt], 1) * K + S0
    L.estela(fp(o), W, H, fp(cam), fp(F32(np.concatenate([pts, ((1 - u) ** 1.4 * .8)[:, None], (RM * K * (.5 - .3 * u))[:, None]], 1))), 500, fp(F32((.75, .8, 1.0))), fp(E), 1, f(3.2), f(1.5))
    M = mpos(t); cuerpos = [('earth', EC, RE, AXE, -t * .09, (.18, .45, 1.2)), ('moon', M, RM, AXM, mspin(t), (0, 0, 0))]
    cuerpos.sort(key=lambda c_: -proy(cam, wp(c_[1]))[2])
    for n, c, r, ax, sp, atm in cuerpos: planeta(o, W, H, cam, n, c, r, ax, sp, atm)
    return o, cam
def inset(t, S=440):
    """la Luna vista desde la Tierra (zoom): se ve igual que en el cielo, con su fase"""
    M = mpos(t); c = EC + (M - EC) / DM * (RE * 1.02); d = np.linalg.norm(M - c)
    cam = mkcam(c, M, S * .40 * d / RM, S / 2, S / 2, up=(0, 0, 1.))
    o = np.zeros((S, S, 3), np.float32); L.estrellas(fp(o), S, S, fp(cam), f(.6), f(1.2), f(.03))
    planeta(o, S, S, cam, 'moon', M, RM, AXM, mspin(t), (0, 0, 0))
    # tierra-luz: la cara oscura se ve apenas (luz cenicienta)
    return o
@lru_cache(None)
def mascara(S):
    m = np.zeros((S, S), np.float32); cv2.circle(m, (S // 2, S // 2), S // 2 - 3, 1., -1, cv2.LINE_AA); return m[..., None]

A, N, CH, CS = 'BarlowCondensed-ExtraBold', 'BarlowCondensed-Bold', 'ChakraPetch-Bold', 'ChakraPetch-SemiBold'
Fo = G0.Fo; GO = (255, 200, 92); B = (255, 255, 255); RJ = (255, 110, 80); AZ = (140, 210, 255)
CAP = [(-0.8, 7.3, [('La Luna gira…', B, 74), ('PERO SIEMPRE NOS', GO, 128), ('MUESTRA LA MISMA CARA', GO, 128), ('una vuelta sobre sí misma por cada vuelta a la Tierra', B, 46)]),
       (8.0, 15.4, [('Si NO girara…', B, 80), ('VERÍAMOS SU', RJ, 132), ('OTRA CARA', RJ, 150)]),
       (16.0, 23.2, [('Por eso hay una cara', B, 74), ('QUE NUNCA VEMOS', GO, 140), ('¿cómo es? hoy a las 18:00 👀', B, 60)])]
def caja(t):   # cajas de texto que se repiten en el loop sin saltos: la primera entra antes de 0 y vuelve después de 23.6
    for a, b, lin in CAP:
        for off in (0, DUR):
            aa, bb = a + off, b + off
            if aa - .1 < t + (DUR if t < 1 and off else 0) * 0 < bb: pass
    return
def textos(im, t, cam):
    o = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    for a, b, lin in CAP:
        for tt in (t, t - DUR, t + DUR):
            if not a < tt < b: continue
            al = min(1, eo((tt - a) / .45)) * (1 - sm(b - .45, b, tt))
            if a < 0: al *= 1.   # la del inicio viene de la vuelta anterior del loop
            y = 260 + (1 - al) * 24
            for s, c, z in lin:
                fn = A if z > 100 else N
                if '👀' in s:
                    s2 = s.replace(' 👀', ''); z = int(min(z, z * 860 / Fo(fn, z).getlength(s2)))
                    d.text((72, y), s2, font=Fo(fn, z), fill=c + (int(255 * al),), anchor='lt', stroke_width=4, stroke_fill=(0, 0, 0, int(150 * al)))
                    e = G3emo('👀', int(z * .95)); e2 = e.copy(); e2.putalpha(e2.getchannel('A').point(lambda v: int(v * al)))
                    o.alpha_composite(e2, (int(72 + Fo(fn, z).getlength(s2) + 14), int(y + z * .08)))
                else:
                    z = int(min(z, z * 930 / Fo(fn, z).getlength(s)))
                    d.text((72, y), s, font=Fo(fn, z), fill=c + (int(255 * al),), anchor='lt', stroke_width=5 if z > 100 else 4, stroke_fill=(0, 0, 0, int(150 * al)))
                y += int(z * 1.08)
    # marca en la cara visible: un punto que siempre mira a la Tierra (o deja de mirarla si no gira)
    M = mpos(t); ang = th(t) + math.pi + (th(t) - th(8.0)) * -libre(t) * 0
    ex = (EC - M) / np.linalg.norm(EC - M)
    if libre(t) > 0:   # dirección de la cara congelada
        a8 = th(8.0) + math.pi; fz = np.array([math.cos(a8), math.sin(a8), 0.])
        ex = ex * (1 - libre(t)) + fz * libre(t); ex /= np.linalg.norm(ex)
    x0, y0, z0 = proy(cam, wp(M)); x1, y1, z1 = proy(cam, wp(M + ex * RM * 2.4))
    col = GO if libre(t) < .5 else RJ
    d.line((x0 + (x1 - x0) * .42, y0 + (y1 - y0) * .42, x1, y1), fill=col + (230,), width=5)
    ang2 = math.atan2(y1 - y0, x1 - x0); s = 18
    d.polygon([(x1 + math.cos(ang2) * s, y1 + math.sin(ang2) * s), (x1 + math.cos(ang2 + 2.4) * s, y1 + math.sin(ang2 + 2.4) * s), (x1 + math.cos(ang2 - 2.4) * s, y1 + math.sin(ang2 - 2.4) * s)], fill=col + (230,))
    d.text((x1 + math.cos(ang2) * 26, y1 + math.sin(ang2) * 26 - 4), 'cara visible', font=Fo(CH, 30), fill=col + (230,), anchor='lm' if math.cos(ang2) > 0 else 'rm', stroke_width=3, stroke_fill=(0, 0, 0, 160))
    # recuadro «desde la Tierra»
    S = 380; ins = inset(t, S); xi = G3.pelicula(np.ascontiguousarray(ins), t) if False else None
    x = np.clip(ins * 1.0, 0, 50); x = x * (2.51 * x + .03) / (x * (2.43 * x + .59) + .14); x = np.clip(x, 0, 1) ** (1 / 2.2)
    rgba = np.concatenate([x * 255, mascara(S) * 255], 2).astype(np.uint8); ci = Image.fromarray(rgba, 'RGBA')
    X0, Y0 = W - S - 70, 1040
    d.ellipse((X0 - 6, Y0 - 6, X0 + S + 6, Y0 + S + 6), outline=(255, 255, 255, 120), width=3)
    o.alpha_composite(ci, (X0, Y0))
    lab = 'DESDE LA TIERRA' if libre(t) < .5 else 'ASÍ LA VERÍAS'
    d.text((X0 - 34, Y0 + S / 2 - 10), lab, font=Fo(CH, 34), fill=(235, 235, 240, 235), anchor='rs', stroke_width=3, stroke_fill=(0, 0, 0, 160))
    sub = 'cambia la fase… pero no la cara' if libre(t) < .5 else 'aparece la cara oculta'
    d.text((X0 - 34, Y0 + S / 2 + 40), sub, font=Fo(N, 40), fill=(GO if libre(t) < .5 else RJ) + (235,), anchor='rs', stroke_width=3, stroke_fill=(0, 0, 0, 160))
    d.text((W / 2, 1560), 'Video creado con KometaSym.com', font=Fo(CS, 22), fill=(220, 220, 228, 85), anchor='ms')
    im.alpha_composite(o)
@lru_cache(None)
def G3emo(s, h):
    fn = ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf', 109); im = Image.new('RGBA', (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((4, 4), s, font=fn, embedded_color=True); im = im.crop(im.getbbox()); return im.resize((int(im.width * h / im.height), h), Image.LANCZOS)
def cuadro(t):
    t = t % DUR; o, cam = escena(t); x = G3.pelicula(o, t)
    im = Image.fromarray((np.clip(x, 0, 1) * 255 + .5).astype(np.uint8)).convert('RGBA'); textos(im, t, cam)
    return np.asarray(im.convert('RGB'))

def audio():   # loop: sin música, solo un ambiente espacial suave que empalma
    import wave
    from scipy.signal import butter, sosfilt
    sr = 48000; n = int(DUR * sr); t = np.arange(n) / sr; r = np.random.default_rng(3)
    x = sum(np.sin(TAU * fq * t + r.uniform(0, 6)) * (1 + .25 * np.sin(TAU * t / DUR * m + k)) for k, (fq, m) in enumerate([(55, 1), (82.5, 2), (110, 3), (165, 1)])) * .05
    nz = sosfilt(butter(2, 160, 'low', fs=sr, output='sos'), r.normal(size=n * 2))[n:] * .5; x = x + nz
    x = np.stack([x, np.roll(x, 900)], 1); x = x / np.abs(x).max() * .5
    with wave.open(HERE + '/build/lc_audio.wav', 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((x * 32767).astype(np.int16).tobytes())

if __name__ == '__main__':
    m = sys.argv[1]; os.makedirs('build', exist_ok=True)
    if m == 'prueba':
        for x in sys.argv[2:]: cv2.imwrite(f'build/lc_{float(x):05.2f}.jpg', cuadro(float(x))[..., ::-1], [1, 90]); print(x, flush=True)
    elif m == 'render':
        a, b, p, r = map(int, sys.argv[2:6]); os.makedirs('build/lc', exist_ok=True)
        for k in range(a, b)[r::p]:
            q = f'build/lc/{k:04d}.jpg'
            if not os.path.exists(q): cv2.imwrite(q + '.t.jpg', cuadro(k / FPS)[..., ::-1], [1, 95]); os.replace(q + '.t.jpg', q)
    elif m == 'audio': audio()
    elif m == 'montaje':
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', 'build/lc/%04d.jpg', '-i', 'build/lc_audio.wav', '-af', 'loudnorm=I=-16:TP=-1.5', '-ar', '48000',
                        '-c:v', 'libx264', '-preset', 'slow', '-crf', '19', '-maxrate', '6M', '-bufsize', '12M', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', 'out/YSTT_Luna_MismaCara.mp4'], check=True)
