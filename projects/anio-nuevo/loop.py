"""Loop de Año Nuevo: la medianoche da la vuelta al mundo — 9:16, 50 s, sin voz ni música.
La Tierra de noche vista desde el lado opuesto al Sol (el Sol detrás: anillo dorado), gira; cada país que llega a las 00:00
se llena de fuegos artificiales. Banderas pequeñas en los sitios clave y un contador de la humanidad que ya está en 2027.
python3 loop.py prueba T… | render ini fin paso resto | audio | nframes"""
import numpy as np, cv2, sys, os, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from functools import lru_cache
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); os.makedirs('build', exist_ok=True)
W, H, FPS, DUR = 1080, 1920, 24, 50.0
RH = int(os.environ.get('RH', 1280)); RW = RH * 9 // 16
TEXD = '/tmp/claude-0/s/074450258894/scratchpad/tex/'; FD = HERE + '/../../assets/fonts/'
F32 = lambda a: np.ascontiguousarray(a, np.float32)
def sm(a, b, x): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
eo = lambda k: 1 - (1 - min(1, max(0, k))) ** 3

# ---------------- reloj: segundos de vídeo -> horas UTC desde el 31 dic 00:00 (despacio en los momentos estrella)
KT = [(0, 9.80), (2.4, 10.0), (4.4, 10.3), (6.4, 11.15), (8.0, 12.4), (10.4, 13.15), (12.0, 14.6), (14.2, 15.15), (16.0, 18.5), (18.2, 20.15),
      (20.0, 22.6), (23.0, 23.2), (25.2, 24.15), (27.0, 26.4), (29.4, 27.2), (31.0, 28.5), (33.6, 29.2), (35.0, 30.2), (37.0, 32.15), (39.0, 34.1),
      (42.0, 35.15), (45.5, 36.15), (50.0, 36.5)]
def utc(t): return float(np.interp(t, [a for a, b in KT], [b for a, b in KT]))
# (hora UTC de su 00:00, lat, lon, bandera, nombre, curiosidad, fuerza)
SITIOS = [(10.0, 1.87, -157.4, '🇰🇮', 'Kiribati', 'el primer lugar habitado en 2027', 1.0),
          (11.0, -36.85, 174.76, '🇳🇿', 'Nueva Zelanda', 'el primer país grande', 1.0),
          (13.0, -33.87, 151.21, '🇦🇺', 'Sídney', '', 1.3),
          (15.0, 35.68, 139.69, '🇯🇵', 'Japón', '108 campanadas', 1.0),
          (16.0, 14.60, 120.98, '🇵🇭', 'Filipinas', '', .9),
          (17.0, 13.75, 100.50, '🇹🇭', 'Tailandia', '', .9),
          (18.5, 28.61, 77.21, '🇮🇳', 'India', '', 1.0),
          (20.0, 25.20, 55.27, '🇦🇪', 'Dubái', '', 1.2),
          (22.0, 30.04, 31.24, '🇪🇬', 'Egipto', '', .9),
          (21.0, 55.75, 37.62, '🇷🇺', 'Moscú', '', .8),
          (23.0, 40.42, -3.70, '🇪🇸', 'España', '12 uvas', 1.0),
          (24.0, 51.50, -0.13, '🇬🇧', 'Londres', '', 1.0),
          (27.0, -22.91, -43.20, '🇧🇷', 'Río de Janeiro', '2 millones de personas de blanco', 1.3),
          (25.0, 14.93, -23.51, '🇨🇻', 'Cabo Verde', '', .8),
          (27.0, -34.60, -58.38, '🇦🇷', 'Argentina', '', 1.1),
          (28.0, 10.49, -66.88, '🇻🇪', 'Venezuela', '', 1.1),
          (29.0, 40.71, -74.00, '🇺🇸', 'Nueva York', '', 1.2),
          (29.0, 23.11, -82.37, '🇨🇺', 'Cuba', '', .9),
          (29.0, 4.71, -74.07, '🇨🇴', 'Colombia', '', 1.0),
          (30.0, 19.43, -99.13, '🇲🇽', 'México', '', .9),
          (32.0, 49.28, -123.12, '🇨🇦', 'Canadá', '', .9),
          (34.0, -17.53, -149.57, '🇵🇫', 'Tahití', '', .8),
          (35.0, -14.28, -170.70, '🇦🇸', 'Samoa Americana', 'el último lugar habitado', 1.1),
          (36.0, .19, -176.48, '🏝️', 'Isla Baker', 'la última de todas… y no vive nadie', .5)]
EXTRA = [(11.0, -21.14, -175.2), (11.0, -13.83, -171.76), (13.0, -37.81, 144.96), (15.0, 37.57, 126.98), (16.0, 14.6, 120.98), (16.0, 1.35, 103.82),
         (17.0, 13.75, 100.50), (18.5, 19.08, 72.88), (18.5, 28.61, 77.21), (22.0, 30.04, 31.24), (22.0, 37.98, 23.73),
         (23.0, 48.86, 2.35), (23.0, 41.90, 12.50), (23.0, 52.52, 13.40), (24.0, 38.72, -9.14), (27.0, -33.05, -71.62),
         (27.0, -23.55, -46.63), (29.0, 4.71, -74.07), (29.0, -12.05, -77.04), (29.0, 43.65, -79.38), (29.0, 25.76, -80.19), (30.0, 41.88, -87.63)]
PCU = [(10, 0), (11, .07), (12, .09), (13, .35), (14, .6), (15, 3.0), (16, 23.3), (17, 28.6), (18, 31.6), (18.5, 50.0), (19, 53.7), (20, 54.7), (20.5, 55.8),
       (21, 64.5), (22, 70.9), (23, 82.2), (24, 85.4), (27, 88.8), (28, 89.9), (29, 93.7), (30, 97.1), (31, 97.5), (32, 98.33)]   # suma por husos (ONU 2025, aprox.)
def poblacion(u):   # % aproximado de la humanidad que ya está en 2027
    if u <= 32: return float(np.interp(u, [a for a, b in PCU], [b for a, b in PCU])) / 98.33 * 99.98
    return float(np.interp(u, [32, 34, 35], [99.98, 99.998, 100]))

# ---------------- la Tierra
@lru_cache(None)
def tex(n, w=4096):
    im = cv2.imread(TEXD + n)[..., ::-1]; im = cv2.resize(im, (w, w // 2), interpolation=cv2.INTER_AREA); return F32((im.astype(np.float32) / 255) ** 2.2)
def samp(t, lon, lat):
    h, w = t.shape[:2]; return cv2.remap(t, F32(((lon / (2 * math.pi) + .5) % 1) * w), F32(np.clip(.5 - lat / math.pi, 0, 1) * (h - 1)), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
LAT_C = math.radians(14)
ZT = {'t': -1.0}
FOCO = [(1.0, 2.3, 4.6, 5.8, 1.87, -157.4, 2.4), (40.4, 41.5, 44.2, 46.8, -14.28, -170.7, 2.4)]   # (entra, llega, aguanta, sale, lat, lon, zoom)
def foco(t):
    for a, b, c, d, la, lo, z in FOCO:
        if a < t < d: k = float(sm(a, b, t) * (1 - sm(c, d, t))); return k, la, lo, z
    return 0., 0., 0., 1.
def geometria(u):
    R = .60 * RW; cx, cy = RW / 2, RH * .57
    k, fla, flo, fz = foco(ZT['t'])
    if k > 0:
        lc = math.radians(-15 * u); f = np.array([math.cos(LAT_C) * math.cos(lc), math.cos(LAT_C) * math.sin(lc), math.sin(LAT_C)])
        e = np.cross([0, 0, 1], f); e /= np.linalg.norm(e); nn = np.cross(f, e); la, lo = math.radians(fla), math.radians(flo)
        p = np.array([math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la)]); px, py = cx + (p @ e) * R, cy - (p @ nn) * R
        Z = 1 + (fz - 1) * k; tx, ty = px + (RW / 2 - px) * k, py + (RH * .58 - py) * k
        cx, cy = tx - (px - cx) * Z, ty - (py - cy) * Z; R = R * Z
    lc = math.radians(-15 * u)            # el meridiano de la medianoche UTC mira a la cámara
    s_lon = lc + math.pi; s_lat = math.radians(-23.1)
    S = np.array([math.cos(s_lat) * math.cos(s_lon), math.cos(s_lat) * math.sin(s_lon), math.sin(s_lat)])
    f = np.array([math.cos(LAT_C) * math.cos(lc), math.cos(LAT_C) * math.sin(lc), math.sin(LAT_C)])   # de la Tierra a la cámara
    e = np.cross([0, 0, 1], f); e /= np.linalg.norm(e); nn = np.cross(f, e)
    return R, cx, cy, f, e, nn, S
def proyecta(u, lat, lon, alt=0.):
    R, cx, cy, f, e, nn, S = geometria(u); la, lo = math.radians(lat), math.radians(lon)
    p = np.array([math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la)]) * (1 + alt)
    return cx + (p @ e) * R, cy - (p @ nn) * R, p @ f
@lru_cache(None)
def estrellas():
    r = np.random.default_rng(9); o = np.zeros((RH, RW), np.float32)
    for _ in range(1100): o[r.integers(0, RH), r.integers(0, RW)] += r.uniform(.15, 1) ** 3 * 2
    return cv2.GaussianBlur(o, (0, 0), .7)[..., None] * np.array([.9, .95, 1.1], np.float32)
def tierra(u, t):
    R, cx, cy, f, e, nn, S = geometria(u); yy, xx = np.mgrid[0:RH, 0:RW].astype(np.float32)
    x = (xx - cx) / R; y = -(yy - cy) / R; r2 = x * x + y * y; ins = r2 < 1; z = np.sqrt(np.clip(1 - r2, 0, 1))
    P = x[..., None] * e + y[..., None] * nn + z[..., None] * f
    lat = np.arcsin(np.clip(P[..., 2], -1, 1)); lon = np.arctan2(P[..., 1], P[..., 0])
    d = P @ S; day = samp(tex('2k_earth_daymap.jpg'), lon, lat); ni = samp(tex('2k_earth_nightmap.jpg', 2048), lon, lat)
    cl = samp(tex('2k_earth_clouds.jpg'), lon + .02 * t * 0, lat)[..., :1]
    lit = np.clip(d * 3 + .05, 0, 1)[..., None]; dark = sm(.05, -.18, d)[..., None]
    col = (day * (1 - cl * .8) + cl * .9) * lit * 1.4 + ni ** 1.35 * np.array([1.0, .74, .40], np.float32) * 7.5 * dark * (1 - cl * .55)
    col += (cl * .035 + day * .012) * np.array([.55, .7, 1.0], np.float32) * dark          # luz de luna en nubes y océano
    tw = sm(-.25, 0, d) * sm(.25, 0, d); col += (tw * .5)[..., None] * np.array([1.0, .45, .15], np.float32)   # crepúsculo
    col = col * ins[..., None] * (.55 + .45 * z ** .5)[..., None]
    rr = np.sqrt(r2); fw = max(0., float(-f @ S))      # el Sol está detrás: anillo de atmósfera encendido
    ang = np.arctan2(y, x); sdir = np.array([S @ e, S @ nn]); sa = math.atan2(sdir[1], sdir[0])
    bias = .55 + .45 * np.cos(ang - sa)
    ring = np.exp(-np.abs(rr - 1.004) / .010) * (1.3 + 2.5 * bias ** 3) * fw + np.exp(-np.clip(rr - 1, 0, None) / .06) * (rr >= 1) * .35 * bias * fw
    rc = np.stack([np.interp(rr, [1, 1.01, 1.05], [1.6, .9, .25]), np.interp(rr, [1, 1.01, 1.05], [.85, .75, .45]), np.interp(rr, [1, 1.01, 1.05], [.4, .7, 1.1])], -1).astype(np.float32)
    col = col + ring[..., None] * rc
    col += estrellas() * (rr > 1.02)[..., None]
    return col, ins

# ---------------- fuegos artificiales
PAL = [(1.0, .75, .25), (1.0, .25, .2), (.35, 1.0, .45), (.35, .6, 1.0), (.9, .4, 1.0), (1.0, 1.0, .95), (1.0, .55, .1), (.3, 1.0, 1.0)]
ISLAS = {'Cabo Verde', 'Kiribati', 'Samoa Americana', 'Tahití', 'Isla Baker'}
@lru_cache(None)
def _tierra_mask():
    d = cv2.imread(TEXD + '2k_earth_daymap.jpg').astype(np.float32); b, g, r_ = d[..., 0], d[..., 1], d[..., 2]
    m = ~((b > r_ * 1.25) & (b > g * .95) & (r_ < 90)); return cv2.erode(m.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
def en_tierra(la, lo):
    m = _tierra_mask(); h, w = m.shape; return bool(m[min(h - 1, int((90 - la) / 180 * h)), int(((lo + 180) % 360) / 360 * w) % w])
def _pon(r, la, lo, sd):
    for _ in range(12):
        a, b = la + r.normal(0, sd), lo + r.normal(0, sd)
        if en_tierra(a, b): return a, b
    return None
@lru_cache(None)
def eventos():
    r = np.random.default_rng(2027); ev = []
    for u0, la, lo, fl, nom, cur, fz in SITIOS:
        nb = int(7 * fz) + 2
        for j in range(nb):
            p = (la + r.normal(0, .12), lo + r.normal(0, .12)) if nom in ISLAS else _pon(r, la, lo, 1.0)
            if p: ev.append((u0 + r.uniform(-.06, .30), p[0], p[1], int(r.integers(0, 8)), r.uniform(.8, 1.3) * fz, int(r.integers(1e9))))
    for u0, la, lo in EXTRA:
        for j in range(3):
            p = _pon(r, la, lo, .7)
            if p: ev.append((u0 + r.uniform(-.05, .3), p[0], p[1], int(r.integers(0, 8)), r.uniform(.5, .8), int(r.integers(1e9))))
    # ola: chispas pequeñas donde hay luces de ciudad, cuando les llega su medianoche (hora solar)
    ni = cv2.imread(TEXD + '2k_earth_nightmap.jpg', 0).astype(np.float32); p = (ni / ni.sum()).ravel(); idx = r.choice(len(p), 700, p=p)
    for k in idx:
        la = 90 - (k // ni.shape[1] + .5) / ni.shape[0] * 180; lo = (k % ni.shape[1] + .5) / ni.shape[1] * 360 - 180
        if 73 < lo < 135 and 18 < la < 54 and r.random() < .85: continue
        if not en_tierra(la, lo) or ni.ravel()[k] < 40: continue
        u0 = (-lo / 15) % 24; u0 = u0 + 24 if u0 < 9.5 else u0
        ev.append((u0 + r.uniform(0, .25), la, lo, int(r.integers(0, 8)), r.uniform(.22, .42), int(r.integers(1e9))))
    return ev
def fuegos(u, t):
    o = np.zeros((RH, RW, 3), np.float32); R = geometria(u)[0]; LW = 2 if RH >= 1000 else 1
    for u0, la, lo, ci, sz, sd in eventos():
        q = (u - u0) * 3600 / 3600   # horas desde el disparo
        # pasar a segundos de vídeo: cuánto vídeo ha pasado desde u0
        if not -.12 < u - u0 < 1.5: continue
        tq = t - t_de(u0)
        if not -.7 < tq < 2.4: continue
        x, y, zf = proyecta(u, la, lo, .012)
        if zf < .08: continue
        fade_edge = float(sm(.08, .3, zf)); s = sz * R * .16 * (.7 + .3 * zf) / (R / (.60 * RW)) ** .55
        rg = np.random.default_rng(sd); col = np.array(PAL[ci], np.float32); col2 = np.array(PAL[(ci + 3) % 8], np.float32)
        if tq < 0 and sz < .6: continue
        if tq < 0:   # cohete subiendo
            k = (tq + .7) / .7; y0 = y + s * .9 * (1 - k)
            cv2.line(o, (int(x), int(y0 + s * .25)), (int(x), int(y0)), tuple(float(c) * .9 * fade_edge for c in (1, .8, .5)), 1, cv2.LINE_AA); continue
        n = int(40 + 70 * min(1, sz)); a = rg.uniform(0, 2 * math.pi, n); el = rg.uniform(-1, 1, n); sp = np.sqrt(1 - el ** 2) * rg.uniform(.85, 1.0, n)
        dx, dy = np.cos(a) * sp, np.sin(a) * sp
        def pos(T): k = 1 - math.exp(-T / .35); return x + dx * s * k, y - s * .9 + dy * s * k + s * .25 * T * T
        br = math.exp(-tq / .9) * (1.6 if tq < .08 else 1) * fade_edge * min(1, sz * 1.4)
        if br < .01: continue
        x1, y1 = pos(tq); x0, y0 = pos(max(0, tq - .12))
        flick = (rg.random(n) < .5 + .5 * math.exp(-tq)) if tq > .9 else np.ones(n, bool)
        for j in range(n):
            if not flick[j]: continue
            c = (col if j % 3 else col2) * br * (.6 + .6 * rg.random())
            cv2.line(o, (int(x0[j]), int(y0[j])), (int(x1[j]), int(y1[j])), tuple(float(v) for v in c), LW, cv2.LINE_AA)
        if tq < .25 and sz > .6: cv2.circle(o, (int(x), int(y - s * .9)), max(1, int(s * .12)), tuple(float(v) * 4 * (1 - tq / .25) * fade_edge for v in (1, .95, .85)), -1, cv2.LINE_AA)
    return o
@lru_cache(None)
def _tabla():
    ts = np.linspace(0, DUR, 4001); return ts, np.array([utc(x) for x in ts])
def t_de(u0):
    ts, us = _tabla(); return float(np.interp(u0, us, ts))

# ---------------- letreros (pequeños, no invasivos)
Fo = lru_cache(None)(lambda n, s: ImageFont.truetype(FD + n + '.ttf', s))
@lru_cache(None)
def bandera(fl):
    f = ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf', 109); im = Image.new('RGBA', (160, 136), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((4, 4), fl, font=f, embedded_color=True); bb = im.getbbox(); im = im.crop(bb); return im.resize((int(im.width * 72 / im.height), 72), Image.LANCZOS)
def sombra_txt(d, xy, s, f, col, anchor='ls'):
    d.text(xy, s, font=f, fill=col, anchor=anchor, stroke_width=3, stroke_fill=(0, 0, 0, 170))
def letreros(im, u, t):
    o = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o); sc = W / RW
    for u0, la, lo, fl, nom, cur, fz in SITIOS:
        a = t - t_de(u0) - {'Cuba': .3, 'Colombia': 1.0, 'Argentina': .5, 'México': .5, 'Egipto': .7}.get(nom, 0); dur = 2.6 if cur else 2.0
        if not -.1 < a < dur: continue
        al = min(1, eo(a / .35)) * (1 - float(sm(dur - .4, dur, a)))
        x, y, zf = proyecta(u, la, lo, .012); x *= sc; y *= sc
        izq = {'Filipinas': False, 'Tailandia': True, 'India': True, 'Egipto': True, 'Cabo Verde': False, 'Japón': False, 'Argentina': True, 'Río de Janeiro': False, 'Cuba': True, 'Nueva York': False, 'Colombia': False, 'Venezuela': False, 'Kiribati': False, 'Samoa Americana': False}.get(nom, x > W * .55); lx = x - 70 if izq else x + 70; ly = y - 150 + (150 if nom == 'China' else 0)
        d.line([(x, y - 20), (lx, ly + 34)], fill=(255, 255, 255, int(170 * al)), width=2)
        d.ellipse((x - 6, y - 26, x + 6, y - 14), fill=(255, 220, 140, int(230 * al)))
        b = bandera(fl); fn = Fo('BarlowCondensed-ExtraBold', 58); w = fn.getlength(nom)
        bx = lx - b.width - 14 - w if izq else lx
        cw = Fo('BarlowCondensed-Bold', 40).getlength(cur) if cur else 0; bx = min(max(bx, 40), W - 40 - max(b.width + 14 + w, cw))
        bb = b.copy(); bb.putalpha(bb.getchannel('A').point(lambda v: int(v * al))); o.alpha_composite(bb, (int(bx), int(ly - 40)))
        tx = bx + b.width + 14; sombra_txt(d, (tx, ly + 20), nom, fn, (255, 255, 255, int(255 * al)))
        sombra_txt(d, (tx, ly + 66), '00:00', Fo('ChakraPetch-Bold', 40), (255, 200, 92, int(255 * al)))
        if cur: sombra_txt(d, (bx, ly + 112), cur, Fo('BarlowCondensed-Bold', 40), (235, 235, 240, int(240 * al)))
    # foco: anillo dorado sobre el primero y el último, y un rótulo grande
    k, fla, flo, fz = foco(t)
    if k > .05:
        x, y, _ = proyecta(u, fla, flo, .012); x *= sc; y *= sc; pu = .5 + .5 * math.sin(t * 5); rr_ = 70 + 10 * pu
        for w_, a_ in ((10, 60), (4, 230)): d.ellipse((x - rr_, y - rr_, x + rr_, y + rr_), outline=(255, 200, 92, int(a_ * k)), width=w_)
        tx = 'EL PRIMERO' if t < 20 else 'EL ÚLTIMO'; sub = 'en recibir el 2027' if t < 20 else 'en despedir el 2026'
        sombra_txt(d, (W / 2, 470), tx, Fo('BarlowCondensed-ExtraBold', 130), (255, 200, 92, int(255 * k)), 'ms')
        sombra_txt(d, (W / 2, 530), sub, Fo('BarlowCondensed-Bold', 50), (255, 255, 255, int(235 * k)), 'ms')
    # contador arriba: humanidad que ya está en 2027
    pc = poblacion(u); al = float(sm(.3, 1.0, t) * (1 - sm(DUR - .5, DUR, t)))
    sombra_txt(d, (W / 2, 170), 'YA ESTÁN EN 2027', Fo('ChakraPetch-Bold', 38), (255, 255, 255, int(220 * al)), 'ms')
    sombra_txt(d, (W / 2, 262), (f'{pc:.1f}' if pc < 10 else f'{pc:.0f}').replace('.', ',') + ' %', Fo('BarlowCondensed-ExtraBold', 96), (255, 200, 92, int(255 * al)), 'ms')
    sombra_txt(d, (W / 2, 306), 'de la humanidad (aprox.)', Fo('BarlowCondensed-Bold', 34), (220, 220, 230, int(200 * al)), 'ms')
    sombra_txt(d, (W / 2, H - 70), 'Recreación 3D con Kometa Sym · fuegos no a escala', Fo('ChakraPetch-SemiBold', 22), (220, 220, 225, int(150 * al)), 'ms')
    im.alpha_composite(o)

XL = .6   # fundido del punto del loop: el final se funde con el principio
DURV = DUR - XL
def cuadro(t):
    if t < XL:
        k = float(sm(0, XL, t)); return (cuadro_(t).astype(np.float32) * k + cuadro_(t + DURV).astype(np.float32) * (1 - k) + .5).astype(np.uint8)
    return cuadro_(t)
def cuadro_(t):
    ZT['t'] = t; u = utc(t); col, ins = tierra(u, t); fw = fuegos(u, t)
    x = col + fw + cv2.GaussianBlur(fw, (0, 0), RH / 300) * .9 + cv2.GaussianBlur(fw, (0, 0), RH / 80) * .45
    s4 = cv2.resize(x, (RW // 4, RH // 4), interpolation=cv2.INTER_AREA); b = np.maximum(s4 - .9, 0)
    x = x + cv2.resize(cv2.GaussianBlur(b, (0, 0), RH / 120) * .5, (RW, RH), interpolation=cv2.INTER_CUBIC)
    x = np.clip(x * .9 / (1 + x * .9 * .55), 0, 1) ** (1 / 2.2)
    x = cv2.resize(x, (W, H), interpolation=cv2.INTER_LANCZOS4); x = x + (x - cv2.GaussianBlur(x, (0, 0), 1.4)) * .3
    x = x + np.random.default_rng(int(t * FPS)).normal(size=(H, W, 1)).astype(np.float32) * .008
    im = Image.fromarray((np.clip(x, 0, 1) * 255 + .5).astype(np.uint8)).convert('RGBA'); letreros(im, u, t)
    return np.asarray(im.convert('RGB'))

def audio():
    from scipy.signal import butter, sosfilt
    sr = 48000; n = int(DUR * sr); r = np.random.default_rng(1); out = np.zeros((n, 2)); t = np.arange(n) / sr
    bp = lambda x, lo, hi: sosfilt(butter(2, [lo, hi], 'band', fs=sr, output='sos'), x)
    lp = lambda x, fc: sosfilt(butter(2, fc, 'low', fs=sr, output='sos'), x)
    def put(x, at, pan=0.):
        i = int(at * sr)
        if i < 0: x = x[-i:]; i = 0
        L = min(len(x), n - i)
        if L > 0: out[i:i + L, 0] += x[:L] * (1 - pan) ** .5; out[i:i + L, 1] += x[:L] * (1 + pan) ** .5
    out += (lp(r.normal(size=n), 80) * .6 + np.sin(2 * np.pi * 45 * t) * .02)[:, None]      # espacio: zumbido grave
    for u0, la, lo, ci, sz, sd in eventos():
        ts = t_de(u0)
        if not 0 <= ts < DUR or sz < .3: continue
        x, y, zf = proyecta(utc(ts), la, lo, .012)
        if zf < .1: continue
        pan = float(np.clip((x / RW - .5) * 1.4, -.9, .9)); g = min(1, sz) ** 1.5 * (.4 + .6 * zf)
        if sz > .6:
            L = int(.7 * sr); k = np.arange(L) / sr; put(np.sin(2 * np.pi * np.cumsum(900 + 1400 * k / .7) / sr) * .05 * g * (k / .7), ts - .7, pan)   # silbido
        L = int(1.6 * sr); k = np.arange(L) / sr; e = np.exp(-k / .25)
        boom = (np.sin(2 * np.pi * (55 + 90 * np.exp(-k / .03)) * k) * 1.2 + lp(r.normal(size=L), 500) * 2.5) * e * g * (.9 if sz > .6 else .35)
        put(boom, ts, pan)
        cr = np.zeros(int(2.0 * sr))
        for j in range(int(40 * g)):
            a = int(r.uniform(.3, 1.9) * sr); Lc = int(r.integers(60, 300)); cr[a:a + Lc] += bp(r.normal(size=Lc), 2500, 9000) * np.exp(-np.arange(Lc) / (Lc / 5)) * r.uniform(.05, .25)
        put(cr * g, ts, pan * .6)
    for u0, la, lo, fl, nom, cur, fz in SITIOS:   # gente celebrando, lejos (suave)
        ts = t_de(u0); L = int(3.0 * sr); k = np.arange(L) / sr
        put(bp(r.normal(size=L), 300, 2500) * np.sin(np.pi * k / 3.0) ** 2 * .08 * fz * (1 + .3 * np.sin(2 * np.pi * 3 * k)), ts + .2, 0)
    m = np.abs(out).max(); out = np.tanh(out / m * 1.6) / np.tanh(1.6) * .9
    nl = int(XL * sr); k = np.linspace(0, 1, nl)[:, None]; out[:nl] = out[:nl] * k + out[n - nl:] * (1 - k); out = out[:n - nl]
    import wave
    with wave.open('build/audio.wav', 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((out * 32767).astype(np.int16).tobytes())

if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'prueba':
        import time
        for x in sys.argv[2:]:
            a = time.time(); im = cuadro(float(x)); cv2.imwrite(f'build/p_{float(x):05.2f}.jpg', im[..., ::-1], [1, 90]); print(x, round(time.time() - a, 2), flush=True)
    elif m == 'render':
        a, b, p, r = map(int, sys.argv[2:6]); os.makedirs('build/f', exist_ok=True)
        for n in range(a, b)[r::p]:
            q = f'build/f/{n:04d}.jpg'
            if not os.path.exists(q): cv2.imwrite(q + '.t.jpg', cuadro(n / FPS)[..., ::-1], [1, 95]); os.replace(q + '.t.jpg', q); print(n, flush=True)
    elif m == 'audio': audio()
    elif m == 'nframes': print(int(DURV * FPS))
