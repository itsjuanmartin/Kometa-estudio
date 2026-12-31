"""Cuenta atrás: la medianoche recorre el planeta — 9:16, ~50 s. Curiosidades de los husos horarios, con la línea dorada
de la medianoche barriendo la Tierra de noche, y cuenta atrás final con fuegos sobre todo el planeta.
python3 cuenta.py prueba T… | render ini fin paso resto | audio | nframes"""
import numpy as np, cv2, sys, os, math
from PIL import Image, ImageDraw, ImageFilter
from functools import lru_cache
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import loop as L                                         # Tierra de noche, texturas, estrellas, banderas, fuentes
W, H, FPS, DUR = 1080, 1920, 24, 50.0
RH, RW = L.RH, L.RW; sm, eo, F32 = L.sm, L.eo, L.F32

# ---------------- guion: (t, hora UTC, lon cámara, lat cámara, zoom)
CAMK = [(0, 11.0, -171.3, -14, 2.3), (4.8, 11.05, -171.2, -14, 2.45),
        (6.0, 9.0, 150, 10, .78), (9.4, 9.6, -170, 5, .78), (10.6, 10.0, -157, 2, 1.25), (14.8, 10.6, -165, -8, 1.25),
        (16.0, 11.0, -172, -14, 1.35), (20.4, 11.6, -172, -14, 1.35), (21.8, 16.0, 110, 30, .9), (25.6, 16.6, 104, 32, .95),
        (26.8, 18.25, 85, 28, 1.25), (30.6, 18.6, 85, 28, 1.25), (31.8, 24.0, -20, 25, .78), (35.8, 24.4, -25, 25, .78),
        (37.0, 30.0, -150, -68, .95), (41.2, 30.4, -165, -70, .95), (42.4, 35.8, -172, 6, .85), (45.0, 36.0, -175, 4, .92), (50.0, 36.1, -176, 4, .80)]
def _k(t, j): return float(np.interp(t, [k[0] for k in CAMK], [k[j] for k in CAMK]))
def camara(t):
    # interpolación suave (smoothstep entre llaves) para que la cámara no vaya a tirones
    ts = [k[0] for k in CAMK]; i = max(0, min(len(ts) - 2, int(np.searchsorted(ts, t, 'right') - 1))); a = float(sm(ts[i], ts[i + 1], t))
    lo0, lo1 = CAMK[i][2], CAMK[i + 1][2]; d = (lo1 - lo0 + 540) % 360 - 180
    return CAMK[i][1] + (CAMK[i + 1][1] - CAMK[i][1]) * float(np.clip((t - ts[i]) / (ts[i + 1] - ts[i]), 0, 1)), lo0 + d * a, CAMK[i][3] + (CAMK[i + 1][3] - CAMK[i][3]) * a, CAMK[i][4] * math.exp(math.log(CAMK[i + 1][4] / CAMK[i][4]) * a)
CAM = {}
def geometria(u):
    lo, la, z = CAM['lon'], CAM['lat'], CAM['z']; R = .5 * RW * z; cx, cy = RW / 2, RH * (.60 if z < 1 else .66)
    lc, lt = math.radians(lo), math.radians(la); s_lon = math.radians(-15 * u) + math.pi; s_lat = math.radians(-23.1)
    S = np.array([math.cos(s_lat) * math.cos(s_lon), math.cos(s_lat) * math.sin(s_lon), math.sin(s_lat)])
    f = np.array([math.cos(lt) * math.cos(lc), math.cos(lt) * math.sin(lc), math.sin(lt)]); e = np.cross([0, 0, 1], f); e /= np.linalg.norm(e); nn = np.cross(f, e)
    return R, cx, cy, f, e, nn, S
L.geometria = geometria

def linea_medianoche(u, o):
    """meridiano donde son las 00:00 (hora solar): línea dorada brillante que barre el planeta"""
    lm = -15 * u; pts = []
    for la in np.linspace(-89, 89, 240):
        x, y, z = L.proyecta(u, la, lm, .004); pts.append((x, y, z))
    for (x0, y0, z0), (x1, y1, z1) in zip(pts, pts[1:]):
        if z0 > 0 and z1 > 0:
            a = min(1, z0 * 4); cv2.line(o, (int(x0 * 4), int(y0 * 4)), (int(x1 * 4), int(y1 * 4)), (2.4 * a, 1.5 * a, .45 * a), max(2, RH // 400), cv2.LINE_AA, 2)
    return o

PAL = L.PAL
def iss(u, t):
    o = np.zeros((RH, RW, 3), np.float32); al = float(sm(31.4, 32.2, t) * (1 - sm(36.0, 36.6, t)))
    if al <= 0: return o
    inc = math.radians(51.6); prev = None
    for k in np.linspace(0, 1, 90):
        ph = (t - 31.6) * 1.3 - k * 1.6; v = np.array([math.cos(ph), math.sin(ph) * math.cos(inc), math.sin(ph) * math.sin(inc)])
        la = math.degrees(math.asin(v[2])); lo = math.degrees(math.atan2(v[1], v[0])) - 20
        x, y, z = L.proyecta(u, la, lo, .11)
        vis = z > -.25 and (z > 0 or math.hypot(x - RW / 2, y - geometria(u)[2]) > geometria(u)[0])
        if prev and vis: cv2.line(o, (int(prev[0] * 4), int(prev[1] * 4)), (int(x * 4), int(y * 4)), [c * al * 1.6 * (1 - k) ** 1.2 for c in (1.4, 1.6, 2.0)], max(3, RH // 300), cv2.LINE_AA, 2)
        prev = (x, y) if vis else None
        if k == 0 and vis: cv2.circle(o, (int(x * 4), int(y * 4)), max(5, RH // 140) * 4, [c * al * 4 for c in (1, 1, 1.1)], -1, cv2.LINE_AA, 2)
    return o
def burst(o, x, y, s, tq, ci, sd, LW):
    rg = np.random.default_rng(sd); n = 80; a = rg.uniform(0, 2 * math.pi, n); sp = np.sqrt(1 - rg.uniform(-1, 1, n) ** 2) * rg.uniform(.85, 1, n)
    dx, dy = np.cos(a) * sp, np.sin(a) * sp
    def pos(T): k = 1 - math.exp(-T / .35); return x + dx * s * k, y + dy * s * k + s * .22 * T * T
    br = math.exp(-tq / .8) * (1.7 if tq < .07 else 1); x1, y1 = pos(tq); x0, y0 = pos(max(0, tq - .1))
    c1 = np.array(PAL[ci], np.float32); c2 = np.array(PAL[(ci + 3) % 8], np.float32)
    for j in range(n): cv2.line(o, (int(x0[j]), int(y0[j])), (int(x1[j]), int(y1[j])), ((c1 if j % 3 else c2) * br * (.6 + .6 * rg.random())).tolist(), LW, cv2.LINE_AA)
@lru_cache(None)
def eventos():
    r = np.random.default_rng(5); ev = []
    # en cada lugar del guion, cuando le llega la medianoche
    for t0, la, lo, nb in [(.9, -13.83, -171.76, 7), (3.3, -14.28, -170.7, 7), (10.8, 1.87, -157.4, 7), (16.4, -13.83, -171.76, 6), (22.4, 39.9, 116.4, 3), (27.0, 27.7, 85.3, 6)]:
        sd = .15 if t0 < 17 else 1.0
        for j in range(nb): ev.append((t0 + j * .3 + r.uniform(-.1, .1), la + r.normal(0, sd), lo + r.normal(0, sd), int(r.integers(0, 8)), r.uniform(.7, 1.1), int(r.integers(1e9))))
    for j in range(60):   # final: todo el planeta a la vez (solo sobre tierra)
        la, lo = r.uniform(-45, 60), -175 + r.normal(0, 40)
        if L.en_tierra(la, lo) or r.random() < .1: ev.append((44.9 + r.uniform(0, 3.4), la, lo, int(r.integers(0, 8)), r.uniform(.6, 1.2), int(r.integers(1e9))))
    return ev
def fuegos(u, t):
    o = np.zeros((RH, RW, 3), np.float32); R = geometria(u)[0]; LW = 2 if RH >= 1000 else 1
    for t0, la, lo, ci, sz, sd in eventos():
        tq = t - t0
        if not 0 <= tq < 2.2: continue
        x, y, z = L.proyecta(u, la, lo, .01)
        if z < .1: continue
        burst(o, x, y - R * .03, R * .11 * sz, tq, ci, sd, LW)
    if SKY and t > FZ - .05:   # fuegos también en el cielo, alrededor del planeta
        rs = np.random.default_rng(91)
        for j in range(16):
            t0 = FZ + j * .26 + rs.uniform(0, .15); xx = rs.uniform(.12, .88) * RW; yy = rs.uniform(.16, .52) * RH; ci = int(rs.integers(0, 8)); sd = int(rs.integers(1e9)); ss = RW * rs.uniform(.09, .15)
            tq = t - t0
            if 0 <= tq < 2.2: burst(o, xx, yy, ss, tq, ci, sd, LW)
    return o

# ---------------- textos (arriba, grandes pero limpios) — (ini, fin, líneas [(texto, color, tamaño)])
GO, B, RJ, AZ = (255, 200, 92), (255, 255, 255), (255, 110, 80), (140, 210, 255)
CAP = [(0.25, 4.9, [('Aquí puedes celebrar', B, 72), ('EL AÑO NUEVO', GO, 124), ('DOS VECES', GO, 160)]),
       (5.6, 9.8, [('El Año Nuevo tarda', B, 76), ('26 HORAS', GO, 150), ('en dar la vuelta al mundo', B, 64)]),
       (10.6, 15.2, [('Kiribati', B, 76), ('LOS PRIMEROS', GO, 132), ('en 1995 movieron la línea', B, 60), ('de cambio de fecha para serlo', B, 60)]),
       (15.8, 21.0, [('Samoa se saltó', B, 76), ('UN DÍA ENTERO', GO, 132), ('el 30 de diciembre de 2011', B, 60), ('nunca existió allí', B, 60)]),
       (21.6, 26.2, [('China es tan ancha', B, 76), ('como 5 husos', GO, 132), ('y usa UNA sola hora', B, 64)]),
       (26.8, 31.2, [('Nepal va', B, 76), ('+5 h 45 min', GO, 132), ('respecto a Londres:', B, 60), ('ni hora exacta, ni media', B, 60)]),
       (31.8, 36.4, [('En la Estación Espacial', B, 70), ('16 AMANECERES', GO, 128), ('al día… y brindan', B, 60), ('con la hora de Londres', B, 60)]),
       (37.0, 41.8, [('En el Polo Sur se juntan', B, 70), ('LOS 24 HUSOS', GO, 132), ('das la vuelta a todas', B, 60), ('las horas en unos pasos', B, 60)])]
CUENTA = [(42.0, '3'), (43.0, '2'), (44.0, '1')]
FZ = 45.0
SKY = True
GANCHO = [(.8, -13.83, -171.76, '🇼🇸', 'Samoa', '00:00'), (3.2, -14.28, -170.70, '🇦🇸', 'Samoa Americana', '00:00… 24 h después')]
def avion(o, u, t):
    if not 1.3 < t < 3.6: return
    k = float(sm(1.4, 3.1, t)); al = float(sm(1.3, 1.6, t) * (1 - sm(3.3, 3.6, t))); prev = None
    for q in np.linspace(0, k, 60):
        la = -13.83 + (-14.28 + 13.83) * q; lo = -171.76 + (-170.70 + 171.76) * q
        x, y, z = L.proyecta(u, la, lo, .004 + .02 * math.sin(math.pi * q))
        if prev: cv2.line(o, (int(prev[0] * 4), int(prev[1] * 4)), (int(x * 4), int(y * 4)), (2.2 * al, 2.0 * al, 1.6 * al), max(2, RH // 400), cv2.LINE_AA, 2)
        prev = (x, y)
    if prev: cv2.circle(o, (int(prev[0] * 4), int(prev[1] * 4)), max(4, RH // 200) * 4, (4 * al, 4 * al, 3.6 * al), -1, cv2.LINE_AA, 2)
def franjas(u):
    R, cx, cy, f, e, nn, S = geometria(u); yy, xx = np.mgrid[0:RH, 0:RW].astype(np.float32)
    x = (xx - cx) / R; y = -(yy - cy) / R; r2 = x * x + y * y; z = np.sqrt(np.clip(1 - r2, 0, 1)); ins = (r2 < 1).astype(np.float32)
    P = x[..., None] * e + y[..., None] * nn + z[..., None] * f; lon = np.degrees(np.arctan2(P[..., 1], P[..., 0]))
    rel = ((lon + 15 * u + 7.5) % 360) / 15; zi = np.floor(rel); fr = rel - zi
    borde = np.exp(-np.minimum(fr, 1 - fr) * 60) * .05; tinte = (zi % 2 == 0) * .022
    oro = ((zi == 0) * .05)[..., None] * np.array([1.0, .65, .2], np.float32)
    return ((borde + tinte)[..., None] * np.array([.5, .7, 1.0], np.float32) + oro) * (ins * (.4 + .6 * z))[..., None]
def gancho_txt(d, u, t):
    for t0, la, lo, fl, nom, sub in GANCHO:
        a = t - t0
        if not 0 < a < (4.9 - t0): continue
        al = min(1, eo(a / .3)) * (1 - float(sm(4.5 - t0, 4.9 - t0, a))); x, y, _ = L.proyecta(u, la, lo, .01); sc = W / RW; x *= sc; y *= sc
        b = L.bandera(fl); bb = b.copy(); bb.putalpha(bb.getchannel('A').point(lambda v: int(v * al)))
        lx = x + 40 if nom == 'Samoa Americana' else x - 40 - b.width - L.Fo('BarlowCondensed-ExtraBold', 54).getlength(nom) - 12; ly = y + (60 if nom == 'Samoa Americana' else -130)
        d._image.alpha_composite(bb, (int(lx), int(ly)))
        d.text((lx + b.width + 12, ly + 52), nom, font=L.Fo('BarlowCondensed-ExtraBold', 54), fill=(255, 255, 255, int(255 * al)), anchor='ls', stroke_width=3, stroke_fill=(0, 0, 0, 160))
        d.text((lx + b.width + 12, ly + 96), sub, font=L.Fo('ChakraPetch-Bold', 36), fill=(255, 200, 92, int(255 * al)), anchor='ls', stroke_width=3, stroke_fill=(0, 0, 0, 160))
def capa_txt(im, t, u):
    o = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    for a, b, lin in CAP:
        if not a - .1 < t < b: continue
        al = min(1, eo((t - a) / .4)) * (1 - float(sm(b - .4, b, t))); y = 250 + (1 - al) * 26
        for s, c, z in lin:
            fn = L.Fo('BarlowCondensed-ExtraBold' if z > 100 else 'BarlowCondensed-Bold', z)
            d.text((72, y), s, font=fn, fill=c + (int(255 * al),), anchor='lt', stroke_width=5 if z > 100 else 4, stroke_fill=(0, 0, 0, int(150 * al))); y += int(z * 1.08)
    R_, cx_, cy_ = geometria(u)[:3]; sc = W / RW; gx, gy, gr = cx_ * sc, cy_ * sc, R_ * sc
    ar = float(sm(41.7, 42.0, t) * (1 - sm(45.0, 45.4, t)))
    if ar > 0:
        p = float(np.clip((t - 42.0) / 3.0, 0, 1)); rr = gr * 1.06
        d.ellipse((gx - rr, gy - rr, gx + rr, gy + rr), outline=(255, 255, 255, int(45 * ar)), width=6)
        if p > 0: d.arc((gx - rr, gy - rr, gx + rr, gy + rr), -90, -90 + 360 * p, fill=GO + (int(255 * ar),), width=12)
        a_ = math.radians(-90 + 360 * p); d.ellipse((gx + rr * math.cos(a_) - 14, gy + rr * math.sin(a_) - 14, gx + rr * math.cos(a_) + 14, gy + rr * math.sin(a_) + 14), fill=(255, 240, 200, int(255 * ar)))
    al = float(sm(41.8, 42.2, t) * (1 - sm(44.85, 45.05, t)))
    if al > 0:
        y = 250 + (1 - al) * 26
        d.text((72, y), 'El último lugar del planeta', font=L.Fo('BarlowCondensed-Bold', 70), fill=B + (int(255 * al),), anchor='lt', stroke_width=4, stroke_fill=(0, 0, 0, int(150 * al)))
        d.text((72, y + 78), 'ENTRA EN 2027 EN…', font=L.Fo('BarlowCondensed-ExtraBold', 116), fill=GO + (int(255 * al),), anchor='lt', stroke_width=5, stroke_fill=(0, 0, 0, int(150 * al)))
        x, y2, zf = L.proyecta(u, .19, -176.48, .01); x *= sc; y2 *= sc
        if zf > .05:
            d.ellipse((x - 10, y2 - 10, x + 10, y2 + 10), outline=GO + (int(255 * al),), width=4)
            d.line((x + 12, y2 + 4, x + 140, y2 + 50), fill=GO + (int(230 * al),), width=3); d.text((x + 148, y2 + 66), 'Isla Baker', font=L.Fo('BarlowCondensed-ExtraBold', 46), fill=B + (int(255 * al),), anchor='ls', stroke_width=3, stroke_fill=(0, 0, 0, 170))
    for a, s in CUENTA:
        k = t - a
        if 0 <= k < 1.0:
            rw = gr * (1.06 + .9 * eo(k / .7)); aw = (1 - float(sm(0, .7, k))) * .9
            if aw > 0: d.ellipse((gx - rw, gy - rw, gx + rw, gy + rw), outline=(255, 220, 150, int(200 * aw)), width=max(2, int(14 * aw)))
            al = (1 - float(sm(.72, .98, k))) * min(1, k / .05); z = int(460 * (1 + .55 * (1 - eo(min(1, k / .2)))))
            fn = L.Fo('BarlowCondensed-ExtraBold', z)
            g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).text((W / 2, gy), s, font=fn, fill=(255, 170, 60, int(200 * al)), anchor='mm')
            o.alpha_composite(g.filter(ImageFilter.GaussianBlur(28)))
            d.text((W / 2, gy), s, font=fn, fill=GO + (int(255 * al),), anchor='mm', stroke_width=10, stroke_fill=(40, 20, 0, int(170 * al)))
    if t > FZ:
        rg = np.random.default_rng(27); cols = [(255, 200, 92), (255, 255, 255), (255, 110, 80), (140, 210, 255), (150, 235, 140), (255, 150, 220)]
        tt = t - FZ; aa = (1 - float(sm(DUR - .6, DUR, t)))
        for j in range(230):
            x0 = rg.uniform(-40, W + 40); y0 = -rg.uniform(20, 900); vy = rg.uniform(380, 720); sw = rg.uniform(20, 60); fq = rg.uniform(1, 3); ph = rg.uniform(0, 6.3)
            sz = rg.uniform(10, 22); rot = rg.uniform(3, 9); c = cols[j % len(cols)]
            y = y0 + vy * tt; x = x0 + sw * math.sin(fq * tt + ph)
            if not -40 < y < H + 40: continue
            ca = math.cos(rot * tt + ph); sa = math.sin(rot * tt + ph); hw, hh = sz * .5, sz * .3 * (.25 + .75 * abs(math.sin(rot * tt * .7 + ph)))
            d.polygon([(x + ca * px - sa * py, y + sa * px + ca * py) for px, py in ((-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh))], fill=c + (int(235 * aa),))
    if t > FZ:
        al = min(1, eo((t - FZ) / .12)) * (1 - float(sm(DUR - .5, DUR, t))); k_ = t - FZ; z = int(210 * (1 + .45 * math.exp(-k_ / .12) * math.cos(k_ * 18))) if k_ < 1.2 else 210
        d.text((W / 2, H * .30), '¡FELIZ', font=L.Fo('BarlowCondensed-ExtraBold', z), fill=B + (int(255 * al),), anchor='mm', stroke_width=8, stroke_fill=(0, 0, 0, int(150 * al)))
        d.text((W / 2, H * .30 + z * 1.0), '2027!', font=L.Fo('BarlowCondensed-ExtraBold', int(z * 1.35)), fill=GO + (int(255 * al),), anchor='mm', stroke_width=9, stroke_fill=(0, 0, 0, int(150 * al)))
        a2 = min(1, eo((t - FZ - .7) / .35)) * al
        if a2 > 0: d.text((W / 2, H * .78), 'SÍGUEME para más viajes así', font=L.Fo('BarlowCondensed-ExtraBold', 70), fill=B + (int(255 * a2),), anchor='mm', stroke_width=5, stroke_fill=(0, 0, 0, int(150 * a2)))
    gancho_txt(d, u, t)
    pines_txt(d, u, t); polos_txt(d, u, t)
    # reloj UTC pequeño y pie
    al = float(sm(5.4, 6.0, t) * (1 - sm(42.3, 42.6, t)))
    hh = int(u) % 24; mm = int((u % 1) * 60); dia = '31 DIC' if u < 24 else '1 ENE'
    d.text((W - 60, 120), f'{dia} · {hh:02d}:{mm:02d} UTC', font=L.Fo('ChakraPetch-Bold', 38), fill=(255, 255, 255, int(200 * al)), anchor='rs', stroke_width=3, stroke_fill=(0, 0, 0, 150))
    d.text((W / 2, H - 70), 'Recreación 3D con Kometa Sym · línea dorada: medianoche solar', font=L.Fo('ChakraPetch-SemiBold', 22), fill=(220, 220, 225, int(150 * al)), anchor='ms')
    im.alpha_composite(o)

# ---------------- país señalado: silueta dorada que late + el resto del planeta se apaga un poco
PAISES = [(.3, 4.9, ('WSM', 'ASM'), 6), (10.6, 15.2, ('KIR',), 7), (15.8, 21.0, ('WSM',), 7), (21.6, 26.2, ('CHN',), 0), (26.8, 31.2, ('NPL',), 2), (37.0, 41.8, ('ATA',), 0)]
PINES = [(10.6, 15.2, '🇰🇮', 'Kiribati', 1.87, -157.4), (15.8, 21.0, '🇼🇸', 'Samoa', -13.8, -171.8), (21.6, 26.2, '🇨🇳', 'China', 34.0, 103.0), (26.8, 31.2, '🇳🇵', 'Nepal', 28.3, 84.0)]
_MK = {}
def mascara(isos, dil):
    k = (isos, dil)
    if k not in _MK:
        m = sum(cv2.imread(f'{HERE}/build/paises/{i}.png', 0).astype(np.float32) for i in isos) / 255
        m = np.clip(m, 0, 1)
        if dil: m = cv2.dilate(m, np.ones((2 * dil + 1, 2 * dil + 1), np.uint8))
        ed = np.clip(cv2.dilate(m, np.ones((5, 5), np.uint8)) - cv2.erode(m, np.ones((5, 5), np.uint8)), 0, 1)
        _MK[k] = (m, ed)
    return _MK[k]
def latlon(u):
    R, cx, cy, f, e, nn, S = geometria(u); yy, xx = np.mgrid[0:RH, 0:RW].astype(np.float32)
    x = (xx - cx) / R; y = -(yy - cy) / R; r2 = x * x + y * y; z = np.sqrt(np.clip(1 - r2, 0, 1)); ins = (r2 < 1).astype(np.float32)
    P = x[..., None] * e + y[..., None] * nn + z[..., None] * f
    return np.degrees(np.arcsin(np.clip(P[..., 2], -1, 1))), np.degrees(np.arctan2(P[..., 1], P[..., 0])), ins, z
def pais(u, t):
    act = [(a, b, isos, dl) for a, b, isos, dl in PAISES if a - .3 < t < b + .3]
    if not act: return None, 0.
    a, b, isos, dl = act[0]; al = float(sm(a - .3, a + .4, t) * (1 - sm(b - .4, b + .3, t)))
    m, ed = mascara(isos, dl); la, lo, ins, z = latlon(u); Hm, Wm = m.shape
    mx = ((lo + 180) / 360 * Wm).astype(np.float32); my = ((90 - la) / 180 * Hm).astype(np.float32)
    f = cv2.remap(m, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP) * ins; e_ = cv2.remap(ed, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP) * ins
    pu = .75 + .25 * math.sin(t * 5)
    o = (f * .22 * pu)[..., None] * np.array([1.0, .62, .18], np.float32) + (e_ * 1.3)[..., None] * np.array([1.0, .75, .3], np.float32)
    foco = cv2.GaussianBlur(f, (0, 0), RH / 60); foco = np.clip(foco / (foco.max() + 1e-6) * 3, 0, 1)
    return o * al, al * (1 - foco)
@lru_cache(None)
def _luna_tex(): return cv2.imread(L.TEXD + '2k_moon.jpg')[..., ::-1].astype(np.float32) / 255
def luna(col, u, t):
    """la Luna orbita alrededor (no a escala): pasa por delante y por detrás del planeta"""
    al = float(sm(6.0, 7.5, t) * (1 - sm(41.6, 42.4, t)))
    if al <= 0: return col
    R, cx, cy, f, e, nn, S = geometria(u); a = .26 * (t - 6) + 2.4
    mx, my, dep = cx + R * 1.42 * math.cos(a), cy - R * (.62 * math.sin(a) - .18), -math.sin(a)
    r = int(R * .15 * (1 + .12 * dep)); x0, y0 = int(mx) - r, int(my) - r
    if r < 4 or x0 > RW or y0 > RH or x0 + 2 * r < 0 or y0 + 2 * r < 0: return col
    yy, xx = np.mgrid[-r:r, -r:r].astype(np.float32) / r; rr = xx * xx + yy * yy; zz = np.sqrt(np.clip(1 - rr, 0, 1)); dk = np.clip((1 - rr) * r * .7, 0, 1)
    l = np.array([S @ e, S @ nn, S @ f]); l = l / np.linalg.norm(l)
    sh = np.clip(xx * l[0] + yy * -1 * -l[1] * -1 + zz * l[2], 0, 1) * 1.15 + .025
    tx = _luna_tex(); th, tw = tx.shape[:2]; lon = np.arctan2(xx, zz) + t * .05; lat = np.arcsin(np.clip(-yy, -1, 1))
    smp = cv2.remap(tx, ((lon / (2 * math.pi) + .5) % 1 * tw).astype(np.float32), ((.5 - lat / math.pi) * th).astype(np.float32), cv2.INTER_LINEAR)
    spr = smp * (sh * dk * al)[..., None] * 1.1
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(RW, x0 + 2 * r), min(RH, y0 + 2 * r)
    sub = spr[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]; msk = dk[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0, None] * al
    if dep < 0:   # detrás: la tapa el planeta
        gy, gx = np.mgrid[Y0:Y1, X0:X1].astype(np.float32); msk = msk * (((gx - cx) ** 2 + (gy - cy) ** 2) > R * R * 1.02)[..., None]
    col = col.copy(); col[Y0:Y1, X0:X1] = col[Y0:Y1, X0:X1] * (1 - msk) + sub * (msk > 0)
    return col
def pines_txt(d, u, t):
    sc = W / RW
    for a, b, fl, nom, la, lo in PINES:
        if not a < t < b: continue
        al = min(1, eo((t - a - .3) / .35)) * (1 - float(sm(b - .4, b, t)))
        if al <= 0: continue
        x, y, zf = L.proyecta(u, la, lo, .01); x *= sc; y *= sc
        if zf < .05: continue
        bb = L.bandera(fl); bb = bb.resize((int(bb.width * .8), int(bb.height * .8))); bb.putalpha(bb.getchannel('A').point(lambda v: int(v * al)))
        lx = x + 90; ly = y - 120
        d.line((x, y, lx - 8, ly + 40), fill=(255, 200, 92, int(230 * al)), width=3); d.ellipse((x - 9, y - 9, x + 9, y + 9), outline=(255, 200, 92, int(255 * al)), width=4)
        d._image.alpha_composite(bb, (int(lx), int(ly)))
        d.text((lx + bb.width + 12, ly + 46), nom.upper(), font=L.Fo('BarlowCondensed-ExtraBold', 58), fill=(255, 255, 255, int(255 * al)), anchor='ls', stroke_width=3, stroke_fill=(0, 0, 0, 170))
def polos_txt(d, u, t):
    al = float(sm(5.6, 6.6, t) * (1 - sm(42.1, 42.7, t)))
    if al <= 0: return
    sc = W / RW
    for la, nom in ((90, 'POLO NORTE'), (-90, 'POLO SUR')):
        x, y, zf = L.proyecta(u, la, 0, .0); x *= sc; y *= sc
        if zf < .02: continue
        a2 = al * min(1, zf * 6) * (1.6 if (la < 0 and 37 < t < 42) else 1)
        A = int(min(255, 255 * a2))
        d.ellipse((x - 8, y - 8, x + 8, y + 8), fill=(140, 220, 255, A)); d.ellipse((x - 18, y - 18, x + 18, y + 18), outline=(140, 220, 255, int(A * .7)), width=3)
        d.text((x, y + (48 if la < 0 else -30)), nom, font=L.Fo('ChakraPetch-Bold', 32), fill=(190, 235, 255, A), anchor='ms', stroke_width=3, stroke_fill=(0, 0, 0, 170))
def cuadro(t):
    u, lo, la, z = camara(t); CAM.update(lon=lo, lat=la, z=z)
    col, ins = L.tierra(u, t)
    po, apaga = pais(u, t)
    if po is not None: col = col * (1 - .45 * apaga)[..., None] + po
    col = luna(col, u, t)
    ln = linea_medianoche(u, np.zeros((RH, RW, 3), np.float32)) * float(sm(5.0, 6.0, t) * (1 - sm(42.1, 42.7, t))) + franjas(u) * float(sm(5.2, 6.4, t) * (1 - sm(42.1, 42.7, t))); ln += iss(u, t); avion(ln, u, t)
    fw = fuegos(u, t)
    x = col + ln + cv2.GaussianBlur(ln, (0, 0), RH / 200) * 1.2 + fw + cv2.GaussianBlur(fw, (0, 0), RH / 300) * .9 + cv2.GaussianBlur(fw, (0, 0), RH / 80) * .45
    pulse = sum(math.exp(-(t - a) / .08) for a, s in CUENTA if t >= a) * .10 + (math.exp(-(t - FZ) / .055) * .85 if t >= FZ else 0)
    x = x * (1 + pulse * 3.5 * np.array([1, .92, .78], np.float32))
    x = np.clip(x * .9 / (1 + x * .9 * .55), 0, 1) ** (1 / 2.2)
    x = cv2.resize(x, (W, H), interpolation=cv2.INTER_LANCZOS4)
    pk = sum(math.exp(-(t - a) / .14) for a, s_ in CUENTA if t >= a) * .6 + (math.exp(-(t - FZ) / .25) * 1.6 if t >= FZ else 0)
    if pk > .01:
        gy_ = geometria(u)[2] * W / RW; rgs = np.random.default_rng(int(t * FPS)); sz_ = 1 + .03 * pk; dx_, dy_ = rgs.normal(0, 5 * pk, 2)
        Mx = np.float32([[sz_, 0, (1 - sz_) * W / 2 + dx_], [0, sz_, (1 - sz_) * gy_ + dy_]]); x = cv2.warpAffine(x, Mx, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    x = x + (x - cv2.GaussianBlur(x, (0, 0), 1.4)) * .3
    x = x + np.random.default_rng(int(t * FPS) + 7).normal(size=(H, W, 1)).astype(np.float32) * .008
    im = Image.fromarray((np.clip(x, 0, 1) * 255 + .5).astype(np.uint8)).convert('RGBA'); capa_txt(im, t, u)
    return np.asarray(im.convert('RGB'))

def audio():
    from scipy.signal import butter, sosfilt
    import wave
    sr = 48000; n = int(DUR * sr); r = np.random.default_rng(8); out = np.zeros((n, 2)); t = np.arange(n) / sr
    lp = lambda x, fc: sosfilt(butter(2, fc, 'low', fs=sr, output='sos'), x); bp = lambda x, lo, hi: sosfilt(butter(2, [lo, hi], 'band', fs=sr, output='sos'), x)
    def put(x, at, pan=0., g=1.):
        i = int(at * sr); Lx = min(len(x), n - i)
        if i >= 0 and Lx > 0: out[i:i + Lx, 0] += x[:Lx] * g * (1 - pan) ** .5; out[i:i + Lx, 1] += x[:Lx] * g * (1 + pan) ** .5
    # colchón: acorde grave que crece hacia la cuenta atrás
    env = np.clip(t / 3, 0, 1) * (.5 + .5 * np.clip((t - 30) / 15, 0, 1)) * (1 - np.clip((t - 45.4) / .3, 0, 1) * .8)
    pad = sum(np.sin(2 * np.pi * f * t + r.uniform(0, 6)) * (1 + .3 * np.sin(2 * np.pi * .1 * t + k)) for k, f in enumerate([55, 82.4, 110, 164.8, 220]))
    out += (pad * .05 * env + lp(r.normal(size=n), 120) * .3)[:, None]
    for a, b, lin in CAP:   # golpe suave + whoosh al entrar cada dato
        Lw = int(1.0 * sr); k = np.arange(Lw) / sr; put(bp(r.normal(size=Lw), 300, 3000) * np.sin(np.pi * k / 1.0) ** 2 * .35, a - .5)
        Lb = int(.8 * sr); k = np.arange(Lb) / sr; put(np.sin(2 * np.pi * 60 * k) * np.exp(-k / .2) * .8, a)
    # soniditos virales al señalar algo: «pop» al aparecer cada país, «clic» al entrar cada dato, «ding» en el número clave
    def pop(f0=1100, f1=380, g=1.):
        L = int(.12 * sr); k = np.arange(L) / sr; ph = 2 * np.pi * np.cumsum(f1 + (f0 - f1) * np.exp(-k / .018)) / sr
        return (np.sin(ph) * np.exp(-k / .035) + bp(r.normal(size=L), 2000, 8000) * np.exp(-k / .003) * .6) * g
    def clic(g=1.):
        L = int(.06 * sr); k = np.arange(L) / sr; x = bp(r.normal(size=L), 1800, 7000) * np.exp(-k / .0025); x[int(.022 * sr):] += bp(r.normal(size=L - int(.022 * sr)), 1500, 6000) * np.exp(-k[:L - int(.022 * sr)] / .002) * .7
        return x * 2.2 * g
    def ding(f=1568, g=1.):
        L = int(1.4 * sr); k = np.arange(L) / sr
        return sum(np.sin(2 * np.pi * f * m * k) * a_ * np.exp(-k / d) for m, a_, d in ((1, 1, .45), (2.76, .35, .18), (5.4, .15, .08))) * g * .5
    for a, b, lin in CAP: put(clic(.9), a + .05, 0.)
    for t0, *_ in GANCHO: put(pop(g=.9), t0, -.2)
    for a, b, *_ in PINES: put(pop(1250, 420, .95), a + .35, .15); put(ding(1568, .5), a + .9, .1)
    for a, b, codes, _ in PAISES: put(pop(900, 300, .7), a + .1, -.15)
    Lr = int(3.0 * sr); k = np.arange(Lr) / sr; fr_ = 200 + 2600 * (k / 3.0) ** 2   # riser que sube hasta el FELIZ
    rz = bp(r.normal(size=Lr), 400, 6000) * (k / 3.0) ** 2.2 * .55 + np.sin(2 * np.pi * np.cumsum(fr_) / sr) * (k / 3.0) ** 3 * .12
    put(rz, FZ - 3.0)
    for a, s in CUENTA:     # latido grave en cada número
        Lb = int(.5 * sr); k = np.arange(Lb) / sr; put(np.sin(2 * np.pi * (48 + 60 * np.exp(-k / .04)) * k) * np.exp(-k / .18) * 1.6, a)
    Lb = int(2.5 * sr); k = np.arange(Lb) / sr   # golpe del FELIZ: sub + platillo
    put(np.sin(2 * np.pi * (40 + 120 * np.exp(-k / .05)) * k) * np.exp(-k / .6) * 2.2 + bp(r.normal(size=Lb), 3000, 12000) * np.exp(-k / .5) * .7, FZ)
    for a, s in CUENTA:     # tic-tac de la cuenta atrás
        Lb = int(.6 * sr); k = np.arange(Lb) / sr; put((np.sin(2 * np.pi * 880 * k) * .4 + np.sin(2 * np.pi * 55 * k) * 1.2) * np.exp(-k / .15), a)
    for t0, la, lo, ci, sz, sd in eventos():
        Lb = int(1.6 * sr); k = np.arange(Lb) / sr; e = np.exp(-k / .25); pan = r.uniform(-.6, .6)
        boom = (np.sin(2 * np.pi * (55 + 90 * np.exp(-k / .03)) * k) * 1.2 + lp(r.normal(size=Lb), 600) * 2.5) * e * sz * (.5 if t0 > 44.8 else .8)
        cr = np.zeros(Lb)
        for j in range(25):
            a0 = int(r.uniform(.3, 1.5) * sr); Lc = int(r.integers(60, 300)); cr[a0:a0 + Lc] += bp(r.normal(size=Lc), 2500, 9000) * np.exp(-np.arange(Lc) / (Lc / 5)) * r.uniform(.05, .2)
        put(boom + cr, t0, pan)
    Lc = int(3 * sr); k = np.arange(Lc) / sr; put(bp(r.normal(size=Lc), 300, 2500) * np.sin(np.pi * k / 3) ** 2 * .6 * (1 + .3 * np.sin(2 * np.pi * 3 * k)), FZ)   # gente celebrando
    out = np.tanh(out / np.abs(out).max() * 1.5) / np.tanh(1.5) * .9; out *= np.minimum(1, np.minimum(t / .05, (DUR - t) / .3))[:, None]
    with wave.open(HERE + '/build/cu_audio.wav', 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((out * 32767).astype(np.int16).tobytes())

if __name__ == '__main__':
    m = sys.argv[1]; os.chdir(HERE)
    if m == 'prueba':
        for x in sys.argv[2:]: cv2.imwrite(f'build/c_{float(x):05.2f}.jpg', cuadro(float(x))[..., ::-1], [1, 90]); print(x, flush=True)
    elif m == 'render':
        a, b, p, r = map(int, sys.argv[2:6]); os.makedirs('build/cu', exist_ok=True)
        for n in range(a, b)[r::p]:
            q = f'build/cu/{n:04d}.jpg'
            if not os.path.exists(q): cv2.imwrite(q + '.t.jpg', cuadro(n / FPS)[..., ::-1], [1, 95]); os.replace(q + '.t.jpg', q); print(n, flush=True)
    elif m == 'audio': audio()
    elif m == 'nframes': print(int(DUR * FPS))
