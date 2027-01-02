"""El lado oscuro de la Luna… no es oscuro — 9:16, 39,5 s, sin voz, una sola toma continua.
python3 lado_oscuro.py prueba T… | render ini fin paso resto | audio | montaje"""
import numpy as np, cv2, sys, os, math, subprocess
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
import luna_cara as LC
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'comun')); import cierres as CI
CIERRE, T_CIERRE = 'link', 37.25
G3, G0, L, fp, f, F32 = LC.G3, LC.G0, LC.L, LC.fp, LC.f, LC.F32
W, H, FPS, DUR = 1080, 1920, 30, 42.0
TAU = 2 * math.pi; K = LC.K; S0 = LC.S0
sm, eo, bump, wp, mkcam, proy, tx = LC.sm, LC.eo, LC.bump, LC.wp, LC.mkcam, LC.proy, LC.tx
import ctypes as _C
LA = _C.CDLL(HERE + '/motor_amb/motor_amb.so'); LA.set_amb.argtypes = [_C.c_float]

RM = 1.0; MC = np.array([0., 0., 0.]); EC = np.array([-7.0, 0., 0.]); RE = .9
SD = np.array([1., .62, .05]); SD /= np.linalg.norm(SD); SUNL = SD * 400.; SUNV = SD * 10.; RS = 1.7
SPIN = .25                                          # la cara visible mira a -x (a la Tierra)
def sel(lat, lon):   # punto de la superficie (lon este positiva; lon 0 mira a la Tierra)
    la, lo = math.radians(lat), math.radians(lon); return np.array([-math.cos(lo) * math.cos(la), -math.sin(lo) * math.cos(la), math.sin(la)])
def orb(d, dist, z=0.):
    d = np.asarray(d, float); d /= np.linalg.norm(d); return MC + d * dist + np.array([0, 0, z])
def k_hook(t): a = .05 * t; return orb([-1, .08 + a, .12], 3.1), MC
def k_lado(t): return orb([-.15, -1, .25], 3.4), MC
def k_far(t): a = .04 * (t - 7.5); return orb([1, -.25 + a, .18], 3.0), MC
def k_wide(t): return np.array([1.2, -27., 13.5]) + np.array([.08 * (t - 12), 0, 0]), np.array([1.2, 0., -1.6])
PD = sel(-12, 158)
def k_pin(t): a = .015 * (t - 19.5); return orb(PD + np.array([a, -a, .05]), 2.55), MC + np.array([0, 0, -.05])
def k_fin(t): a = .03 * (t - 33); return orb([1, .1 + a, .35], 3.25), MC
KEYS = [(0., k_hook), (3.6, k_hook), (5.6, k_lado), (7.5, k_far), (10.6, k_far), (12.6, k_wide), (17.6, k_wide), (19.6, k_pin), (32.0, k_pin), (34.0, k_fin), (DUR + 1, k_fin)]
def camara(t):
    j = min(max(i for i, k in enumerate(KEYS) if k[0] <= t), len(KEYS) - 2)
    (t0, f0), (t1, f1) = KEYS[j], KEYS[j + 1]; a = sm(t0, t1, t); c0, l0 = f0(t); c1, l1 = f1(t)
    if a <= 0: c, look = c0, l0
    elif a >= 1: c, look = c1, l1
    else:
        n0, n1 = np.linalg.norm(c0 - l0), np.linalg.norm(c1 - l1); look = l0 * (1 - a) + l1 * a
        dv = (c0 - l0) / n0 * (1 - a) + (c1 - l1) / n1 * a; dv /= np.linalg.norm(dv); c = look + dv * math.exp(math.log(n0) * (1 - a) + math.log(n1) * a)
    return mkcam(c, look, W * 1.25, W * .5, H * .53)

def pl(o, cam, n, c, r, ax, sp, atm):
    T = tx(n); LA.set_amb(.17 if n == 'moon' else .6); LA.planeta(fp(o), W, H, fp(cam), fp(F32(wp(c))), f(r * K), fp(F32(ax)), f(sp), fp(T), T.shape[1], T.shape[0], fp(F32(wp(SUNL))), None, 0, f(1.24), f(2.3), fp(F32(atm)), f(1.0))
def escena(t):
    G0.init()
    if not G3.MAPA: L.mapa(6000000); G3.MAPA = True
    cam = camara(t); o = np.zeros((H, W, 3), np.float32)
    k = .5; w, h = int(W * k), int(H * k); v = np.zeros((h, w, 3), np.float32)
    L.volumen(fp(v), w, h, f(k), fp(cam), f(.30), f(1.0), 90); v = cv2.GaussianBlur(v, (0, 0), .8); o += cv2.resize(v, (W, H), interpolation=cv2.INTER_CUBIC).clip(0) * .3
    L.estrellas(fp(o), W, H, fp(cam), f(.9), f(1.4), f(.05))
    sv = wp(SUNV); L.sol(fp(o), W, H, fp(cam), f(sv[0]), f(sv[1]), f(sv[2]), f(RS * K), f(t * .6), f(1.0))
    g = 1 + 1.3 * bump(10.6, 12.6, 17.6, 19.6, t)
    cs = [('earth', EC, RE * g, LC.AXE, -t * .02, (.18, .45, 1.2)), ('moon', MC, RM * g, np.array([0, 0, 1.]), SPIN, (0, 0, 0))]
    cs.sort(key=lambda c_: -proy(cam, wp(c_[1]))[2])
    for c_ in cs:
        if proy(cam, wp(c_[1]))[2] > .0001: pl(o, cam, *c_)
    # luz cenicienta: la cara de noche no queda negra del todo (la ilumina la Tierra)
    return o, cam

A, N, CH, CS = 'BarlowCondensed-ExtraBold', 'BarlowCondensed-Bold', 'ChakraPetch-Bold', 'ChakraPetch-SemiBold'
Fo = G0.Fo; GO = (255, 200, 92); B = (255, 255, 255); RJ = (255, 110, 80); AZ = (140, 210, 255)
emo = LC.G3emo
CAP = [(0.25, 3.7, [('El lado oscuro de la Luna…', B, 74), ('¿DE VERDAD', GO, 140), ('ES OSCURO?', GO, 150)]),
       (7.3, 10.7, [('Míralo bien:', B, 76), ('ESTÁ A PLENO SOL', GO, 138), ('ahora mismo es de día ahí', B, 58)]),
       (12.4, 17.6, [('Cuando tú ves', B, 72), ('LUNA NUEVA…', AZ, 140), ('la cara oculta tiene su día', B, 60), ('14 días de sol y 14 de noche, como la otra', B, 50)]),
       (19.6, 25.6, [('Y es OTRA Luna:', B, 76), ('CASI SIN MARES', GO, 134)]),
       (25.8, 27.0, [('Nadie la vio hasta', B, 74), ('1959', GO, 160), ('la sonda soviética Luna 3', B, 60)]),
       (27.05, 29.4, [('Y en 2026, con ojos humanos:', B, 66), ('ARTEMIS II', GO, 150), ('la Tierra ocultándose tras la cara oculta', B, 52)]),
       (29.6, 33.4, [('Y nadie la pisó hasta', B, 74), ('2019', GO, 160), ('China aterrizó allí con Chang\u2019e 4', B, 58)]),
       (33.6, 37.0, [('¿Entonces por qué «oscuro»?', B, 66), ('PORQUE ERA', GO, 132), ('DESCONOCIDO', RJ, 150)])]
PINES = [(22.6, 25.6, 'MAR DE MOSCÚ', 'uno de sus pocos mares', 27, 148), (23.2, 25.6, 'TSIOLKOVSKI', 'cráter de 185 km', -20, 129),
         (29.9, 33.4, 'CHANG\u2019E 4 · 🇨🇳', 'cráter Von Kármán', -45.4, 177.6)]
ZK = [1.0]
def zoomk(im, k):
    if not k or ZK[0] <= 1.001: return im
    z = ZK[0]; w_, h_ = im.size; cw, ch = w_ / z, h_ / z; x0, y0 = (w_ - cw) * .5, (h_ - ch) * .35
    return im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch)))
def foto(k=0):
    fn, lab, w = (('luna3_1959.jpg', 'Luna 3 · 7 oct 1959', 600), ('artemis2_earthset_2026.jpg', 'Artemis II · 6 abr 2026 · NASA', 960))[k]
    im = Image.open(HERE + '/assets/' + fn).convert('RGB'); im = im.crop((0, int(im.height * .30), im.width, im.height)) if k else im; im = zoomk(im, k); im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
    c = Image.new('RGBA', (w + 28, im.height + 90), (245, 242, 235, 255)); c.paste(im, (14, 14))
    ImageDraw.Draw(c).text((c.width / 2, im.height + 56), lab, font=Fo(CH, 34), fill=(40, 40, 46, 255), anchor='ms'); return c
@lru_cache(None)
def _banda():
    y = np.arange(H, dtype=np.float32); a = np.clip(np.minimum((y - 120) / 140, (760 - y) / 220), 0, 1) ** 1.3
    im = np.zeros((H, W, 4), np.uint8); im[..., 3] = (a[:, None] * 255).astype(np.uint8); return Image.fromarray(im, 'RGBA')
def banda(al):
    b = _banda().copy(); b.putalpha(b.getchannel('A').point(lambda v: v * al // 255)); return b
@lru_cache(None)
def disco(fn, lab, pct, col):
    im = Image.open(HERE + '/assets/' + fn).convert('RGB'); s_ = min(im.size); im = im.crop(((im.width - s_) // 2, (im.height - s_) // 2, (im.width + s_) // 2, (im.height + s_) // 2)).resize((330, 330), Image.LANCZOS).convert('RGBA')
    m = Image.new('L', (330, 330), 0); ImageDraw.Draw(m).ellipse((4, 4, 326, 326), fill=255); im.putalpha(m)
    c = Image.new('RGBA', (400, 520), (0, 0, 0, 0)); dc = ImageDraw.Draw(c); dc.rounded_rectangle((0, 0, 399, 519), 30, fill=(10, 10, 16, 215), outline=col + (255,), width=4)
    c.alpha_composite(im, (35, 30)); dc.text((200, 415), lab, font=Fo(CH, 34), fill=(235, 235, 240, 255), anchor='ms')
    dc.text((200, 488), pct, font=Fo(A, 66), fill=col + (255,), anchor='ms'); return c
def linea_txt(d, o, x, y, s, fn, z, col, al):
    if '🇨🇳' in s:
        s2 = s.replace(' 🇨🇳', ''); d.text((x, y), s2, font=Fo(fn, z), fill=col + (int(255 * al),), anchor='ls', stroke_width=3, stroke_fill=(0, 0, 0, int(170 * al)))
        e = emo('🇨🇳', int(z * .8)); e2 = e.copy(); e2.putalpha(e2.getchannel('A').point(lambda v: int(v * al))); o.alpha_composite(e2, (int(x + Fo(fn, z).getlength(s2) + 10), int(y - z * .78)))
    else: d.text((x, y), s, font=Fo(fn, z), fill=col + (int(255 * al),), anchor='ls', stroke_width=3, stroke_fill=(0, 0, 0, int(170 * al)))
def emo(s, h):
    fn = ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf', 109); im = Image.new('RGBA', (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((4, 4), s, font=fn, embedded_color=True); im = im.crop(im.getbbox()); return im.resize((int(im.width * h / im.height), h), Image.LANCZOS)
def cta(o, d, t, al, tap, t2):
    """cierre: botón de seguir que se pulsa y compartir"""
    on = t >= tap; k = math.exp(-max(t - tap, 0) / .12) if on else 0
    bw, bh = 520 * (1 - .06 * k), 120 * (1 - .06 * k); x0, y0 = W / 2 - bw / 2, 1010 - bh / 2
    d.rounded_rectangle((x0, y0, x0 + bw, y0 + bh), int(bh / 2), fill=((60, 60, 70) if on else (255, 60, 80)) + (int(245 * al),))
    d.text((W / 2, 1012), 'SIGUIENDO' if on else '+ SEGUIR', font=Fo(A, 66), fill=(255, 255, 255, int(255 * al)), anchor='mm')
    if t > tap - .7:
        q = min(1, (t - tap + .7) / .6); e = emo('👆', 110); e2 = e.copy(); e2.putalpha(e2.getchannel('A').point(lambda v: int(v * al * min(1, q * 2) * (1 - sm(tap + .5, tap + .9, t)))))
        o.alpha_composite(e2, (int(W / 2 + 120 - 60 * eo(q)), int(1060 + 120 * (1 - eo(q)) - 20 * (k > .3))))
    if on and k > .02:
        rr = int(bw / 2 + 120 * (1 - k)); d.rounded_rectangle((W / 2 - rr, 1010 - bh / 2 - 60 * (1 - k), W / 2 + rr, 1010 + bh / 2 + 60 * (1 - k)), int(bh / 2 + 60 * (1 - k)), outline=(255, 255, 255, int(200 * k * al)), width=4)
    a2 = al * eo(min(1, max(0, (t - t2) / .4)))
    if a2 > 0:
        b_ = 1 + .12 * math.exp(-max(t - t2, 0) / .2) * math.cos((t - t2) * 20)
        e = emo('📤', int(84 * b_)); e2 = e.copy(); e2.putalpha(e2.getchannel('A').point(lambda v: int(v * a2))); o.alpha_composite(e2, (int(W / 2 - 300 - e.width / 2), int(1210 - e.height / 2)))
        d.text((W / 2 - 230, 1200), 'Compártelo con quien', font=Fo(N, 58), fill=(255, 255, 255, int(255 * a2)), anchor='lm', stroke_width=3, stroke_fill=(0, 0, 0, int(160 * a2)))
        d.text((W / 2 - 230, 1262), 'no sabía esto', font=Fo(A, 70), fill=GO + (int(255 * a2),), anchor='lm', stroke_width=4, stroke_fill=(0, 0, 0, int(160 * a2)))
def textos(im, t, cam):
    o = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    ab = max([min(1, eo((t - a) / .4)) * (1 - sm(b - .4, b, t)) for a, b, _ in CAP if a - .1 < t < b] + [0])
    if ab > 0: o.alpha_composite(banda(int(150 * ab)))
    d = ImageDraw.Draw(o)
    for a, b, lin in CAP:
        if not a - .1 < t < b: continue
        al = min(1, eo((t - a) / .4)) * (1 - sm(b - .4, b, t)); y = 260 + (1 - al) * 24
        for s, c, z in lin:
            fn = A if z > 100 else N
            if '🙋' in s:
                parts = [('sí ', None), ('🙋', 1), ('   ·   no ', None), ('🤯', 1)]; x = 72
                for p, e in parts:
                    if e: em = emo(p, int(z * .82)); e2 = em.copy(); e2.putalpha(e2.getchannel('A').point(lambda v: int(v * al))); o.alpha_composite(e2, (int(x), int(y - z * .06))); x += em.width + 6
                    else: d.text((x, y), p, font=Fo(fn, z), fill=c + (int(255 * al),), anchor='lt', stroke_width=4, stroke_fill=(0, 0, 0, int(150 * al))); x += Fo(fn, z).getlength(p)
            else:
                z = int(min(z, z * 930 / Fo(fn, z).getlength(s)))
                d.text((72, y), s, font=Fo(fn, z), fill=c + (int(255 * al),), anchor='lt', stroke_width=5 if z > 100 else 4, stroke_fill=(0, 0, 0, int(150 * al)))
            y += int(z * 1.08)
    al = bump(20.0, 20.5, 22.1, 22.6, t)
    if al > 0:
        for k, (fn, lab, pct, col) in enumerate((('clementine_cara_visible.jpg', 'LA QUE VES', '31 % mares', AZ), ('clementine_cara_oculta.jpg', 'LA OCULTA', 'solo 2 %', GO))):
            ak = al * eo(min(1, max(0, (t - 20.0 - .25 * k) / .4))); c = disco(fn, lab, pct, col).copy(); c.putalpha(c.getchannel('A').point(lambda v: int(v * ak)))
            o.alpha_composite(c, (int(W / 2 - 430 + k * 460), int(780 + (1 - ak) * 50)))
        d.text((W / 2, 1390), 'fotos reales: sonda Clementine (NASA)', font=Fo(N, 36), fill=(225, 225, 232, int(220 * al)), anchor='ms', stroke_width=3, stroke_fill=(0, 0, 0, int(160 * al)))
    # etiquetas del plano general
    al = bump(13.0, 13.6, 17.2, 17.8, t)
    if al > 0:
        g = 1 + 1.3 * bump(10.6, 12.6, 17.6, 19.6, t)
        for P_, r_, lab, col, dy in [(SUNV, RS, 'SOL', GO, 1), (MC, RM * g, 'LUNA', B, 1), (EC, RE * g, 'TIERRA', AZ, 1)]:
            x, y, z = proy(cam, wp(P_)); rp = cam[12] * r_ * K / z
            d.text((x, y + rp + 58), lab, font=Fo(A, 54), fill=col + (int(255 * al),), anchor='ms', stroke_width=4, stroke_fill=(0, 0, 0, int(170 * al)))
        x0, y0, _ = proy(cam, wp(MC)); x1, y1, _ = proy(cam, wp(MC + SD * 1.55 * g)); x2, y2, _ = proy(cam, wp(MC - np.array([1.55 * g, 0, 0])))
        d.text((x1 + 10, y1 - 40), 'de día', font=Fo(N, 40), fill=GO + (int(255 * al),), anchor='ms', stroke_width=3, stroke_fill=(0, 0, 0, int(170 * al)))
        d.text((x2 - 6, y2 - 40), 'de noche', font=Fo(N, 40), fill=(190, 200, 225, int(255 * al)), anchor='ms', stroke_width=3, stroke_fill=(0, 0, 0, int(170 * al)))
    # marcadores en la cara oculta
    for k, (a, b, nom, sub, la, lo) in enumerate(PINES):
        al = min(1, eo((t - a) / .3)) * (1 - sm(b - .35, b, t)) if a < t < b else 0
        if al <= 0: continue
        p = sel(la, lo) * RM; x, y, z = proy(cam, wp(MC + p))
        n_ = p / np.linalg.norm(p); cdir = cam[:3] - wp(MC + p)
        if n_ @ cdir <= 0: continue
        sc = 1 + .5 * (1 - eo((t - a) / .25)); dx = 1 if x < W * .55 else -1
        d.ellipse((x - 11 * sc, y - 11 * sc, x + 11 * sc, y + 11 * sc), outline=(255, 255, 255, int(240 * al)), width=4)
        d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=GO + (int(255 * al),))
        lx, ly = x + dx * 70, (y - 70 if y > 640 else y + 90); d.line((x + dx * 12, y + (-12 if ly < y else 12), lx, ly - (0 if ly < y else 40)), fill=(255, 255, 255, int(220 * al)), width=3)
        tx_ = lx + (6 if dx > 0 else -6)
        fn = Fo(A, 50); ln = fn.getlength(nom.replace(' 🇨🇳', '')) + (52 if '🇨🇳' in nom else 0)
        xx = tx_ if dx > 0 else tx_ - ln
        xx = min(max(xx, 60), 1010 - ln)
        linea_txt(d, o, xx, ly - 8, nom, A, 50, GO, al)
        d.text((xx, ly + 34), sub, font=Fo(N, 38), fill=(235, 235, 240, int(240 * al)), anchor='ls', stroke_width=3, stroke_fill=(0, 0, 0, int(170 * al)))
    # fotos reales: Luna 3 (1959) → se encoge a la esquina y entra Artemis II (2026)
    al = bump(26.0, 26.5, 29.0, 29.5, t)
    if al > 0:
        mv = eo(min(1, max(0, (t - 26.85) / .45)))
        for k in (0, 1):
            if k == 1 and t < 26.85: continue
            c = foto(k)
            if k == 0: sc = (.92 + .08 * eo((t - 26) / .5)) * (1 - .58 * mv); ang = (4 - 2 * eo((t - 26) / .5)) * (1 - mv) - 6 * mv; cxp, cyp = W / 2 + (-340 + W / 2 - W / 2) * mv * 1.0, 1020 - 330 * mv
            else: a1 = eo(min(1, (t - 26.85) / .4)); sc = 1.08 - .08 * a1; ang = 2 - 3 * a1; cxp, cyp = W / 2 + 10, 1060 + (1 - a1) * 40; ZK[0] = 1 + .22 * sm(26.9, 29.5, t)
            ak = al * ((1 - eo(min(1, max(0, (t - 26.85) / .5)))) if k == 0 else eo(min(1, (t - 26.85) / .3)))
            c2 = c.resize((int(c.width * sc), int(c.height * sc)), Image.LANCZOS).rotate(ang, expand=True, resample=Image.BICUBIC)
            sh = Image.new('RGBA', c2.size, (0, 0, 0, 0)); sh.putalpha(c2.getchannel('A').point(lambda v: int(v * .5 * ak)))
            c2.putalpha(c2.getchannel('A').point(lambda v: int(v * ak)))
            xo, yo = int(cxp - c2.width / 2), int(cyp - c2.height / 2 + (1 - al) * 30)
            o.alpha_composite(sh, (xo + 12, yo + 16)); o.alpha_composite(c2, (xo, yo))
            if k == 0 and mv < 1: d.text((W / 2, yo + c2.height + 50), 'la primera foto de la cara oculta', font=Fo(N, 42), fill=(235, 235, 240, int(240 * al * (1 - mv))), anchor='ms', stroke_width=3, stroke_fill=(0, 0, 0, int(170 * al * (1 - mv))))
    d.text((W / 2, 1560), 'Video creado con KometaSym.com', font=Fo(CS, 22), fill=(220, 220, 228, 85), anchor='ms')
    im.alpha_composite(o)
    CI.aplicar(im, t, CIERRE, T_CIERRE)
def cuadro(t):
    o, cam = escena(t); x = G3.pelicula(o, t)
    im = Image.fromarray((np.clip(x, 0, 1) * 255 + .5).astype(np.uint8)).convert('RGBA'); textos(im, t, cam)
    return np.asarray(im.convert('RGB'))

def audio():
    from scipy.signal import butter, sosfilt
    import wave
    sr = 48000; n = int(DUR * sr); r = np.random.default_rng(21); out = np.zeros((n, 2)); t = np.arange(n) / sr
    lp = lambda x, fc: sosfilt(butter(2, fc, 'low', fs=sr, output='sos'), x); bp = lambda x, lo, hi: sosfilt(butter(2, [lo, hi], 'band', fs=sr, output='sos'), x)
    def put(x, at, pan=0., g=1.):
        i = int(at * sr); Lx = min(len(x), n - i)
        if i >= 0 and Lx > 0: out[i:i + Lx, 0] += x[:Lx] * g * (1 - pan) ** .5; out[i:i + Lx, 1] += x[:Lx] * g * (1 + pan) ** .5
    def pop(f0=1100, f1=380, g=1.):
        Lq = int(.12 * sr); k = np.arange(Lq) / sr; ph = 2 * np.pi * np.cumsum(f1 + (f0 - f1) * np.exp(-k / .018)) / sr
        return (np.sin(ph) * np.exp(-k / .035) + bp(r.normal(size=Lq), 2000, 8000) * np.exp(-k / .003) * .6) * g
    def clic(g=1.):
        Lq = int(.05 * sr); k = np.arange(Lq) / sr; return bp(r.normal(size=Lq), 1800, 7000) * np.exp(-k / .0022) * 2.2 * g
    def ding(fq=1568, g=1.):
        Lq = int(1.4 * sr); k = np.arange(Lq) / sr
        return sum(np.sin(2 * np.pi * fq * m * k) * a_ * np.exp(-k / d) for m, a_, d in ((1, 1, .45), (2.76, .35, .18), (5.4, .15, .08))) * g * .5
    def whoosh(d=1.2, g=.3, lo=250, hi=2800):
        Lq = int(d * sr); k = np.arange(Lq) / sr; return bp(r.normal(size=Lq), lo, hi) * np.sin(np.pi * k / d) ** 2 * g
    def bouum(g=1.):
        Lq = int(2.5 * sr); k = np.arange(Lq) / sr; return (np.sin(2 * np.pi * (42 + 30 * np.exp(-k / .1)) * k) * 1.4 + lp(r.normal(size=Lq), 300) * 1.5) * np.exp(-k / .7) * g
    def camara_foto(g=1.):
        Lq = int(.25 * sr); k = np.arange(Lq) / sr; return (bp(r.normal(size=Lq), 1500, 6000) * (np.exp(-k / .006) + .6 * np.exp(-np.maximum(k - .08, 0) / .01) * (k > .08))) * 1.6 * g
    env = np.clip(t / 2.0, 0, 1) * (1 - np.clip((t - DUR + 1.5) / 1.5, 0, 1))
    pad = sum(np.sin(2 * np.pi * fq * t + r.uniform(0, 6)) * (1 + .3 * np.sin(2 * np.pi * .06 * t + k)) for k, fq in enumerate([55, 82.4, 110, 164.8]))
    out += (pad * .05 * env + lp(r.normal(size=n), 120) * .3 * env)[:, None]
    for a, b, lin in CAP: put(clic(.8), a + .05)
    [put({'whoosh': whoosh(.8, .25), 'pop': pop(1200, 420, .8), 'clic': clic(1.2), 'ding': ding(1568, .5)}[k_], at_ - (.4 if k_ == 'whoosh' else 0)) for at_, k_ in CI.sonidos(CIERRE, T_CIERRE)]
    for a in (3.7, 10.7, 17.7, 32.1): put(whoosh(2.0, .32), a)
    put(bouum(.9), 7.4); put(ding(1568, .45), 7.6)
    for tt in (13.1, 13.35, 13.6): put(pop(1150, 400, .8), tt)
    for a, b, *_ in PINES: put(pop(1200, 420, .95), a); put(ding(1760, .3), a + .15)
    put(camara_foto(1.0), 26.0); put(bouum(.6), 25.9); put(camara_foto(1.0), 26.85); put(ding(1760, .35), 27.0); put(pop(1150, 400, .9), 20.05); put(pop(1000, 360, .9), 20.3)
    put(bouum(.8), 33.6); put(pop(1250, 420, .9), 37.25); put(pop(1000, 360, .9), 37.45)
    out = np.tanh(out / np.abs(out).max() * 1.5) / np.tanh(1.5) * .9; out *= np.minimum(1, np.minimum(t / .05, (DUR - t) / .4))[:, None]
    with wave.open(HERE + '/build/lo_audio.wav', 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((out * 32767).astype(np.int16).tobytes())

if __name__ == '__main__':
    m = sys.argv[1]; os.makedirs('build', exist_ok=True)
    if m == 'prueba':
        for x in sys.argv[2:]: cv2.imwrite(f'build/lo_{float(x):05.2f}.jpg', cuadro(float(x))[..., ::-1], [1, 90]); print(x, flush=True)
    elif m == 'render':
        a, b, p, r = map(int, sys.argv[2:6]); os.makedirs('build/lo', exist_ok=True)
        for k in range(a, b)[r::p]:
            q = f'build/lo/{k:04d}.jpg'
            if not os.path.exists(q): cv2.imwrite(q + '.t.jpg', cuadro(k / FPS)[..., ::-1], [1, 95]); os.replace(q + '.t.jpg', q)
    elif m == 'audio': audio()
    elif m == 'montaje':
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', 'build/lo/%04d.jpg', '-i', 'build/lo_audio.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000',
                        '-c:v', 'libx264', '-preset', 'slow', '-crf', '19', '-maxrate', '6M', '-bufsize', '12M', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', 'out/YSTT_Luna_LadoOscuro.mp4'], check=True)
