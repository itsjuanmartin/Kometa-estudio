"""¿De verdad estamos en 2027? — 9:16, ~47 s, sin voz. La Tierra de noche (motor de la cuenta atrás), un contador gigante que
rueda como un cuentakilómetros y la cámara visita Roma, Israel, La Meca, Tailandia y Etiopía; al final, el año de la Tierra.
python3 calendarios.py prueba T… | render ini fin paso resto | audio | montaje"""
import numpy as np, cv2, sys, os, math, subprocess
from PIL import Image, ImageDraw
from functools import lru_cache
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import cuenta as C
L = C.L; W, H, FPS = 1080, 1920, 24; DUR = 51.8
RH, RW = L.RH, L.RW; sm, eo = L.sm, L.eo
GO, B, RJ, AZ = (255, 200, 92), (255, 255, 255), (255, 96, 80), (140, 210, 255)

# ---------------- cámara: (t, hora UTC, lon, lat, zoom) — siempre de noche sobre la zona que se cuenta
C.CAMK = [(0, 20.30, 16, 30, .80), (3.9, 20.34, 14, 34, .86), (5.4, 20.38, 12.5, 41.9, 1.95), (9.8, 20.42, 12.5, 41.9, 2.05),
          (10.8, 20.46, 22, 32, 1.0), (14.9, 20.5, 26, 31, 1.02), (19.2, 20.56, 31, 30, 1.06),
          (20.0, 20.6, 35.1, 31.4, 2.25), (23.4, 20.62, 35.1, 31.4, 2.35), (24.2, 20.65, 39.8, 21.6, 1.95), (27.6, 20.68, 39.8, 21.6, 2.05),
          (28.8, 20.72, 101, 15, 1.6), (32.2, 20.76, 101, 15, 1.7), (33.4, 20.8, 39.5, 9.5, 1.85), (37.6, 20.84, 39.5, 9.5, 1.95),
          (38.8, 20.88, 30, 14, .95), (42.6, 20.95, 22, 14, .36), (47.0, 21.0, 18, 14, .40)]
C.luna = lambda col, u, t: col
C.SKY = False
C.PAISES = [(5.4, 9.8, ('ITA',), 3), (20.0, 23.4, ('ISR',), 6), (24.2, 27.6, ('SAU',), 0), (28.8, 32.2, ('THA',), 0), (33.4, 37.6, ('ETH',), 0)]
C.PINES = [(5.4, 9.8, '🇮🇹', 'Roma', 41.9, 12.5), (20.0, 23.4, '🇮🇱', 'Israel', 31.5, 35.0), (24.2, 27.6, '🇸🇦', 'La Meca', 21.4, 39.8),
           (28.8, 32.2, '🇹🇭', 'Tailandia', 15.0, 101.0), (33.4, 37.6, '🇪🇹', 'Etiopía', 9.0, 39.5)]
CIUD = [(41.9, 12.5), (48.9, 2.35), (40.4, -3.7), (52.5, 13.4), (51.5, -.1), (30.0, 31.2), (6.5, 3.4), (-1.3, 36.8), (33.6, -7.6), (45.5, 9.2), (38.0, 23.7), (41.0, 29.0), (55.7, 37.6), (-26.2, 28.0), (24.7, 46.7), (25.2, 55.3), (31.8, 35.2)]
@lru_cache(None)
def eventos():
    r = np.random.default_rng(27); ev = []
    for j in range(34):   # gancho: fiestas de medianoche sobre Europa, África y Oriente Medio
        la, lo = CIUD[j % len(CIUD)]; ev.append((.15 + j * .11 + r.uniform(0, .25), la + r.normal(0, .6), lo + r.normal(0, .6), int(r.integers(0, 8)), r.uniform(.7, 1.1), int(r.integers(1e9))))
    for j in range(70):   # final: todo el planeta
        la, lo = r.uniform(-40, 60), 18 + r.normal(0, 45)
        if L.en_tierra(la, lo) or r.random() < .08: ev.append((43.0 + r.uniform(0, 3.6), la, lo, int(r.integers(0, 8)), r.uniform(.8, 1.3), int(r.integers(1e9))))
    return ev
C.eventos = eventos

# ---------------- textos (arriba, zona segura)
CAP = [(0.3, 4.3, [('Hoy empieza 2027…', B, 72), ('PERO NO PARA', GO, 120), ('TODO EL MUNDO', GO, 120)]),
       (5.4, 9.9, [('Nuestro año 1 lo calculó', B, 66), ('UN MONJE', GO, 150), ('Dionisio el Exiguo, en Roma, en el 525', B, 54)]),
       (10.8, 15.0, [('Pero 2027', B, 76), ('ES SOLO UNA FORMA', GO, 132), ('de contar los años', B, 60)]),
       (15.5, 19.4, [('Cada calendario empieza', B, 70), ('EN OTRO MOMENTO', GO, 132), ('y hoy cada uno va en otro año', B, 58)]),
       (20.0, 23.5, [('En Israel', B, 76), ('CALENDARIO HEBREO', GO, 132), ('cuenta desde la creación del mundo', B, 56)]),
       (24.2, 27.7, [('En La Meca', B, 76), ('CALENDARIO ISLÁMICO', GO, 132), ('cuenta desde la Hégira, en el 622', B, 56)]),
       (28.8, 32.3, [('En Tailandia', B, 76), ('CALENDARIO BUDISTA', GO, 132), ('cuenta desde la muerte de Buda', B, 56)]),
       (33.4, 37.7, [('Y en Etiopía', B, 76), ('VAN 7 AÑOS ATRÁS', GO, 140), ('su año tiene 13 meses', B, 60)]),
       (38.8, 42.9, [('Y para la Tierra es el', B, 70), ('AÑO 4.500 MILLONES', GO, 124), ('y aún le quedan otros 5.000 millones', B, 56)])]
# fotos reales de referencia (Wikimedia Commons): (ini, fin, archivo, pie, crédito)
FOTOS = [(5.7, 9.7, 'dionisio.jpg', 'Dionisio el Exiguo', 'dominio público'),
         (20.3, 23.3, 'muro.jpg', 'Muro de los Lamentos, Jerusalén', 'Someone35 · CC BY-SA 3.0'),
         (24.5, 27.5, 'kaaba.jpg', 'La Kaaba, La Meca', 'Wikimedia Commons · CC BY-SA 4.0'),
         (29.1, 32.1, 'watarun.jpg', 'Templo Wat Arun, Bangkok', 'Don Ramey Logan · CC BY-SA 3.0'),
         (33.7, 37.5, 'lalibela.jpg', 'Iglesia de San Jorge, Lalibela', 'Wikimedia Commons · CC BY-SA 4.0')]
@lru_cache(None)
def foto_card(fn, lab, cr):
    im = Image.open(HERE + '/assets/fotos/' + fn).convert('RGB'); tw, th = (250, 250) if 'dionisio' in fn else (380, 250)
    r = max(tw / im.width, th / im.height); im = im.resize((int(im.width * r + 1), int(im.height * r + 1)), Image.LANCZOS)
    oy = 0 if 'dionisio' in fn else (im.height - th) // 2
    im = im.crop(((im.width - tw) // 2, oy, (im.width - tw) // 2 + tw, oy + th)).convert('RGBA')
    g = Image.new('RGBA', (tw, th), (0, 0, 0, 0)); dg = ImageDraw.Draw(g)
    for yy in range(th - 90, th): dg.line((0, yy, tw, yy), fill=(0, 0, 0, int(200 * (yy - th + 90) / 90)))
    im.alpha_composite(g); di = ImageDraw.Draw(im)
    fz = 34 if L.Fo('BarlowCondensed-Bold', 34).getlength(lab) < tw - 24 else 28
    di.text((tw / 2, th - 36), lab, font=L.Fo('BarlowCondensed-Bold', fz), fill=(255, 255, 255, 255), anchor='ms')
    di.text((tw / 2, th - 12), 'foto: ' + cr, font=L.Fo('BarlowCondensed-Bold', 19), fill=(210, 210, 215, 230), anchor='ms')
    c = Image.new('RGBA', (tw + 12, th + 12), (0, 0, 0, 0)); dc = ImageDraw.Draw(c); dc.rounded_rectangle((0, 0, tw + 11, th + 11), 18, fill=(245, 240, 228, 255))
    m = Image.new('L', (tw, th), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, tw - 1, th - 1), 13, fill=255); c.paste(im, (6, 6), m); return c
def fotos(o, d, t):
    for a, b, fn, lab, cr in FOTOS:
        if not a < t < b: continue
        al = min(1, eo((t - a) / .45)) * (1 - float(sm(b - .4, b, t))); c = foto_card(fn, lab, cr)
        zk = .9 + .1 * eo(min(1, (t - a) / .5)); c2 = c.resize((int(c.width * zk), int(c.height * zk)), Image.LANCZOS)
        c2.putalpha(c2.getchannel('A').point(lambda v: int(v * al))); x0 = int(W / 2 - c2.width / 2); y0 = int(912 - c2.height / 2 + (1 - al) * 24)
        sh = Image.new('RGBA', c2.size, (0, 0, 0, int(110 * al))); o.alpha_composite(sh, (x0 + 8, y0 + 12)); o.alpha_composite(c2, (x0, y0))
def cta(o, d, t, al, tap, t2):
    """cierre: botón de seguir que se pulsa y compartir"""
    on = t >= tap; k = math.exp(-max(t - tap, 0) / .12) if on else 0; F = L.Fo
    bw, bh = 520 * (1 - .06 * k), 120 * (1 - .06 * k); x0, y0 = W / 2 - bw / 2, 1010 - bh / 2
    d.rounded_rectangle((x0, y0, x0 + bw, y0 + bh), int(bh / 2), fill=((60, 60, 70) if on else (255, 60, 80)) + (int(245 * al),))
    d.text((W / 2, 1012), 'SIGUIENDO' if on else '+ SEGUIR', font=F('BarlowCondensed-ExtraBold', 66), fill=(255, 255, 255, int(255 * al)), anchor='mm')
    if t > tap - .7:
        q = min(1, (t - tap + .7) / .6); e = L.bandera('👆'); e = e.resize((int(e.width * 110 / e.height), 110)); e.putalpha(e.getchannel('A').point(lambda v: int(v * al * min(1, q * 2) * (1 - float(sm(tap + .5, tap + .9, t))))))
        o.alpha_composite(e, (int(W / 2 + 120 - 60 * eo(q)), int(1060 + 120 * (1 - eo(q)) - 20 * (k > .3))))
    if on and k > .02:
        rr = int(bw / 2 + 120 * (1 - k)); d.rounded_rectangle((W / 2 - rr, 1010 - bh / 2 - 60 * (1 - k), W / 2 + rr, 1010 + bh / 2 + 60 * (1 - k)), int(bh / 2 + 60 * (1 - k)), outline=(255, 255, 255, int(200 * k * al)), width=4)
    a2 = al * eo(min(1, max(0, (t - t2) / .4)))
    if a2 > 0:
        b_ = 1 + .12 * math.exp(-max(t - t2, 0) / .2) * math.cos((t - t2) * 20)
        e = L.bandera('📤'); h = int(84 * b_); e = e.resize((int(e.width * h / e.height), h)); e.putalpha(e.getchannel('A').point(lambda v: int(v * a2))); o.alpha_composite(e, (int(W / 2 - 300 - e.width / 2), int(1210 - e.height / 2)))
        d.text((W / 2 - 230, 1200), 'Compártelo con quien', font=F('BarlowCondensed-Bold', 58), fill=(255, 255, 255, int(255 * a2)), anchor='lm', stroke_width=3, stroke_fill=(0, 0, 0, int(160 * a2)))
        d.text((W / 2 - 230, 1262), 'hoy brinda por 2027', font=F('BarlowCondensed-ExtraBold', 70), fill=GO + (int(255 * a2),), anchor='lm', stroke_width=4, stroke_fill=(0, 0, 0, int(160 * a2)))
# contador: (t inicio, valor, duración del rodaje) — entre 15,5 y 19,6 pasa a texto (el año 0)
KV = [(0.35, 0, 0), (0.45, 2027, 1.3), (5.5, 525, .9), (10.9, 2027, .7), (16.0, 5787, .28), (16.6, 1448, .28), (17.2, 2570, .28), (17.8, 2019, .28), (18.4, 2027, .3), (19.7, 5787, .8), (24.3, 1448, .8), (28.9, 2570, .8), (33.5, 2019, .8), (38.9, 4500000000, 3.2)]
TXT = []
def valor(t):
    v = 0.
    for i, (a, x, d) in enumerate(KV):
        if t < a: break
        p = 1. if d == 0 else float(eo((t - a) / d)) if (t - a) < d else 1.
        v0 = KV[i - 1][1] if i else 0; v = v0 + (x - v0) * p
    return v
@lru_cache(None)
def tira(z, col):
    """columna 0..9,0 de dígitos (con contorno) para el rodaje"""
    f = L.Fo('BarlowCondensed-ExtraBold', z); cw = int(f.getlength('0') * 1.02); ch = int(z * 1.0)
    im = Image.new('RGBA', (cw + 20, ch * 11), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for k in range(11): d.text((10 + cw / 2, ch * k + ch / 2), str(k % 10), font=f, fill=col + (255,), anchor='mm', stroke_width=max(5, z // 28), stroke_fill=(0, 0, 0, 170))
    return im, cw, ch
def contador(o, t):
    al = float(sm(.3, .5, t) * (1 - sm(42.9, 43.4, t)))
    if al <= 0: return
    y0 = 690
    tx = [x for x in TXT if x[0] <= t]
    if 15.4 <= t < 19.7 and tx:
        a, s, col = tx[-1]; k = t - a; z = int(210 * (1.18 - .18 * eo(k / .25))); sh = (math.sin(k * 60) * 10 * math.exp(-k / .15)) if s == '0' else 0
        al2 = al * min(1, k / .12) * (1 - float(sm(19.3, 19.7, t)))
        d = ImageDraw.Draw(o); d.text((W / 2 + sh, y0), s, font=L.Fo('BarlowCondensed-ExtraBold', z), fill=col + (int(255 * al2),), anchor='mm', stroke_width=8, stroke_fill=(0, 0, 0, int(170 * al2)))
        if s == '0' and k > .15:
            q = min(1, (k - .15) / .2); hw = z * .42
            d.line((W / 2 - hw, y0 + hw * .9, W / 2 - hw + 2 * hw * q, y0 + hw * .9 - 1.8 * hw * q), fill=RJ + (int(255 * al2),), width=14)
        return
    v = valor(t); n = max(1, len(str(int(round(v))))) if v >= 1 else 1
    big = v > 99999; nd = 10 if big else max(n, len(str(int(KV[max([0] + [i for i, k in enumerate(KV) if k[0] <= t])][1]))))
    z = 175 if nd <= 4 else int(min(175, 880 / (nd * .53 + (nd - 1) // 3 * .22)))
    col = GO
    im, cw, ch = tira(z, col); dw = int(z * .22)
    cells = [];
    for k in range(nd - 1, -1, -1):
        q = v / 10 ** k; base = int(q) % 10
        frac = (q - int(q) if v < 1e5 else 0.) if k == 0 else max(0., min(1., (v % 10 ** k - (10 ** k - 1)) / 1.)) if v < 1e5 else 0.
        cells.append(('d', base, frac))
        if big and k % 3 == 0 and k: cells.append(('.', 0, 0))
    out = list(cells)
    while len(out) > 1 and (out[0][0] == '.' or (out[0][1] == 0 and out[0][2] < .02)): out.pop(0)
    tw = sum(cw if c[0] == 'd' else dw for c in out)
    settle = max([0.] + [1 - (t - (a + d)) / .25 for a, xv, d in KV if 0 <= t - (a + d) < .25])
    sc = 1 + .06 * settle
    lay = Image.new('RGBA', (int(tw + 40), ch + 20), (0, 0, 0, 0))
    xx = 20
    for typ, base, frac in out:
        if typ == '.':
            ImageDraw.Draw(lay).text((xx + dw / 2, 10 + ch * .5 + z * .36), '.', font=L.Fo('BarlowCondensed-ExtraBold', z), fill=col + (255,), anchor='ms', stroke_width=max(5, z // 28), stroke_fill=(0, 0, 0, 170)); xx += dw; continue
        oy = int((base + frac) * ch); lay.alpha_composite(im.crop((0, oy, im.width, oy + ch)), (int(xx - 10), 10)); xx += cw
    if sc != 1: lay = lay.resize((int(lay.width * sc), int(lay.height * sc)), Image.LANCZOS)
    a = lay.getchannel('A').point(lambda p: int(p * al)); lay.putalpha(a)
    o.alpha_composite(lay, (int(W / 2 - lay.width / 2), int(y0 - lay.height / 2)))

def textos(im, t, u):
    o = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    for a, b, lin in CAP:
        if not a - .1 < t < b: continue
        al = min(1, eo((t - a) / .4)) * (1 - float(sm(b - .4, b, t))); y = 250 + (1 - al) * 26
        for s, c, z in lin:
            fn = 'BarlowCondensed-ExtraBold' if z > 100 else 'BarlowCondensed-Bold'; z = int(min(z, z * 930 / L.Fo(fn, z).getlength(s)))
            d.text((72, y), s, font=L.Fo(fn, z), fill=c + (int(255 * al),), anchor='lt', stroke_width=5 if z > 100 else 4, stroke_fill=(0, 0, 0, int(150 * al))); y += int(z * 1.08)
    contador(o, t)
    C.pines_txt(d, u, t)
    fotos(o, d, t)
    if t > 43.0:   # cierre: felicitación + síguenos + compártelo
        al = min(1, eo((t - 43.0) / .4)) * (1 - float(sm(DUR - .35, DUR, t))); z = int(150 * (1.1 - .1 * eo((t - 43.0) / .4)))
        d.text((W / 2, 330), '¡FELIZ 2027!', font=L.Fo('BarlowCondensed-ExtraBold', z), fill=GO + (int(255 * al),), anchor='mm', stroke_width=8, stroke_fill=(0, 0, 0, int(150 * al)))
        a2 = min(1, eo((t - 45.1) / .4)) * al
        d.text((W / 2, 480), 'SÍGUENOS', font=L.Fo('BarlowCondensed-ExtraBold', 120), fill=B + (int(255 * a2),), anchor='mm', stroke_width=6, stroke_fill=(0, 0, 0, int(150 * a2)))
        d.text((W / 2, 570), 'para más videos así', font=L.Fo('BarlowCondensed-Bold', 60), fill=B + (int(235 * a2),), anchor='mm', stroke_width=4, stroke_fill=(0, 0, 0, int(150 * a2)))
        if a2 > 0: cta(o, d, t, a2, 45.6, 47.9)
    d.text((W / 2, 1560), 'Video creado con KometaSym.com', font=L.Fo('ChakraPetch-SemiBold', 22), fill=(220, 220, 228, 85), anchor='ms')
    im.alpha_composite(o)

def cuadro(t):
    u, lo, la, z = C.camara(t); C.CAM.update(lon=lo, lat=la, z=z)
    col, ins = L.tierra(u, t)
    po, apaga = C.pais(u, t)
    if po is not None: col = col * (1 - .45 * apaga)[..., None] + po
    fw = C.fuegos(u, t)
    x = col + fw + cv2.GaussianBlur(fw, (0, 0), RH / 300) * .9 + cv2.GaussianBlur(fw, (0, 0), RH / 80) * .45
    pulse = max([0.] + [max(0., 1 - abs(t - (a + d)) / .14) * .10 for a, xv, d in KV if d]) + (math.exp(-(t - 43.0) / .07) * .8 if t >= 43.0 else 0)
    x = x * (1 + pulse * 3.5 * np.array([1, .92, .78], np.float32))
    x = np.clip(x * .9 / (1 + x * .9 * .55), 0, 1) ** (1 / 2.2)
    x = cv2.resize(x, (W, H), interpolation=cv2.INTER_LANCZOS4); x = x + (x - cv2.GaussianBlur(x, (0, 0), 1.4)) * .3
    x = x + np.random.default_rng(int(t * FPS) + 7).normal(size=(H, W, 1)).astype(np.float32) * .008
    im = Image.fromarray((np.clip(x, 0, 1) * 255 + .5).astype(np.uint8)).convert('RGBA'); textos(im, t, u)
    return np.asarray(im.convert('RGB'))

VOZ = [('v1', .3), ('v2', 5.4), ('v3', 10.8), ('v4', 15.5), ('v5', 19.9), ('v6', 24.2), ('v7', 28.8), ('v8', 33.4), ('v9', 38.7), ('v10', 43.4)]
def audio():
    from scipy.signal import butter, sosfilt
    import wave
    sr = 48000; n = int(DUR * sr); r = np.random.default_rng(9); out = np.zeros((n, 2)); t = np.arange(n) / sr
    lp = lambda x, fc: sosfilt(butter(2, fc, 'low', fs=sr, output='sos'), x); bp = lambda x, lo, hi: sosfilt(butter(2, [lo, hi], 'band', fs=sr, output='sos'), x)
    def put(x, at, pan=0., g=1.):
        i = int(at * sr); Lx = min(len(x), n - i)
        if i >= 0 and Lx > 0: out[i:i + Lx, 0] += x[:Lx] * g * (1 - pan) ** .5; out[i:i + Lx, 1] += x[:Lx] * g * (1 + pan) ** .5
    def pop(f0=1100, f1=380, g=1.):
        Lq = int(.12 * sr); k = np.arange(Lq) / sr; ph = 2 * np.pi * np.cumsum(f1 + (f0 - f1) * np.exp(-k / .018)) / sr
        return (np.sin(ph) * np.exp(-k / .035) + bp(r.normal(size=Lq), 2000, 8000) * np.exp(-k / .003) * .6) * g
    def clic(g=1.):
        Lq = int(.05 * sr); k = np.arange(Lq) / sr; return bp(r.normal(size=Lq), 1800, 7000) * np.exp(-k / .0022) * 2.2 * g
    def ding(f=1568, g=1.):
        Lq = int(1.4 * sr); k = np.arange(Lq) / sr
        return sum(np.sin(2 * np.pi * f * m * k) * a_ * np.exp(-k / d) for m, a_, d in ((1, 1, .45), (2.76, .35, .18), (5.4, .15, .08))) * g * .5
    def whoosh(d=1.0, g=.3):
        Lq = int(d * sr); k = np.arange(Lq) / sr; return bp(r.normal(size=Lq), 250, 2800) * np.sin(np.pi * k / d) ** 2 * g
    env = np.clip(t / 2, 0, 1) * (1 - np.clip((t - DUR + 1.2) / 1.2, 0, 1))
    pad = sum(np.sin(2 * np.pi * f * t + r.uniform(0, 6)) * (1 + .3 * np.sin(2 * np.pi * .1 * t + k)) for k, f in enumerate([55, 82.4, 110, 164.8]))
    out += (pad * .045 * env + lp(r.normal(size=n), 120) * .25 * env)[:, None]
    # tic del cuentakilómetros: cada vez que cambia la cifra que rueda (máx. ~24 por segundo)
    last = None; tl = -1
    for tt in np.arange(0, DUR, 1 / 400):
        if 15.4 <= tt < 19.7: continue
        v = valor(tt); key = int(v) if v < 1e5 else int(v / 1e7)
        if last is not None and key != last and tt - tl > 1 / 24: put(clic(.55), tt, r.uniform(-.2, .2)); tl = tt
        last = key
    for a, x, d in KV:
        if d: put(ding(1568 if x != 2019 else 1318, .45), a + d - .02)
    for a, s, col in TXT: put(pop(900, 300, .9) if s != '0' else np.zeros(10), a)
    Lz = int(.45 * sr); k = np.arange(Lz) / sr; pass   # «error»: el año 0
    for a, *_ in C.PINES: put(pop(1250, 420, .95), a + .35, .15)
    for a, b, lin in CAP: put(clic(.8), a + .05)
    for a in (4.4, 10.0, 19.4, 23.6, 27.8, 32.4, 38.0): put(whoosh(1.2, .28), a)
    for t0, la, lo, ci, sz, sd in eventos():
        Lb = int(1.6 * sr); k = np.arange(Lb) / sr; e = np.exp(-k / .25); pan = r.uniform(-.6, .6)
        boom = (np.sin(2 * np.pi * (55 + 90 * np.exp(-k / .03)) * k) * 1.2 + lp(r.normal(size=Lb), 600) * 2.5) * e * sz * (.45 if t0 < 5 else .6)
        cr = np.zeros(Lb)
        for j in range(25):
            a0 = int(r.uniform(.3, 1.5) * sr); Lc = int(r.integers(60, 300)); cr[a0:a0 + Lc] += bp(r.normal(size=Lc), 2500, 9000) * np.exp(-np.arange(Lc) / (Lc / 5)) * r.uniform(.05, .2)
        put(boom + cr, t0, pan)
    put(clic(1.2), 45.6); put(ding(1568, .5), 45.65); put(pop(1200, 420, .9), 47.9)
    for a_ in (5.7, 20.3, 24.5, 29.1, 33.7): put(pop(1300, 500, .6), a_)
    out = np.tanh(out / np.abs(out).max() * 1.5) / np.tanh(1.5) * .9
    vz = np.zeros(n)
    for f, at in VOZ:
        with wave.open(HERE + '/voz27/' + f + '.wav') as w: x = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768.
        x = x / np.sqrt(np.mean(x[np.abs(x) > .01] ** 2)) * .16; i = int(at * sr); Lx = min(len(x), n - i); vz[i:i + Lx] += x[:Lx]
    ev = np.convolve(np.abs(vz) > .01, np.ones(int(.25 * sr)) / int(.25 * sr), 'same'); ev = np.clip(ev * 4, 0, 1)
    out = out * (1 - .5 * ev)[:, None] + vz[:, None]
    out = np.tanh(out * 1.2) / np.tanh(1.2) * .9; out *= np.minimum(1, np.minimum(t / .05, (DUR - t) / .3))[:, None]
    with wave.open(HERE + '/build/cal_audio.wav', 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((out * 32767).astype(np.int16).tobytes())

if __name__ == '__main__':
    m = sys.argv[1]; os.chdir(HERE)
    if m == 'prueba':
        for x in sys.argv[2:]: cv2.imwrite(f'build/cal_{float(x):05.2f}.jpg', cuadro(float(x))[..., ::-1], [1, 90]); print(x, flush=True)
    elif m == 'render':
        a, b, p, r = map(int, sys.argv[2:6]); os.makedirs('build/cal', exist_ok=True)
        for k in range(a, b)[r::p]:
            q = f'build/cal/{k:04d}.jpg'
            if not os.path.exists(q): cv2.imwrite(q + '.t.jpg', cuadro(k / FPS)[..., ::-1], [1, 95]); os.replace(q + '.t.jpg', q)
    elif m == 'audio': audio()
    elif m == 'montaje':
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', 'build/cal/%04d.jpg', '-i', 'build/cal_audio.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000',
                        '-c:v', 'libx264', '-preset', 'slow', '-crf', '19', '-maxrate', '6M', '-bufsize', '12M', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', 'YSTT_2027_Calendarios.mp4'], check=True)
