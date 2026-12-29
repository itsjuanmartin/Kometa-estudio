"""Cuenta atrás: la medianoche recorre el planeta — 9:16, ~50 s. Curiosidades de los husos horarios, con la línea dorada
de la medianoche barriendo la Tierra de noche, y cuenta atrás final con fuegos sobre todo el planeta.
python3 cuenta.py prueba T… | render ini fin paso resto | audio | nframes"""
import numpy as np, cv2, sys, os, math
from PIL import Image, ImageDraw
from functools import lru_cache
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import loop as L                                         # Tierra de noche, texturas, estrellas, banderas, fuentes
W, H, FPS, DUR = 1080, 1920, 24, 50.0
RH, RW = L.RH, L.RW; sm, eo, F32 = L.sm, L.eo, L.F32

# ---------------- guion: (t, hora UTC, lon cámara, lat cámara, zoom)
CAMK = [(0, 9.0, 150, 10, .78), (3.6, 9.6, -170, 5, .78), (5.0, 10.0, -157, 2, 1.25), (9.6, 10.6, -165, -8, 1.25),
        (11.0, 11.0, -172, -14, 1.35), (15.6, 11.6, -172, -14, 1.35), (17.4, 16.0, 110, 30, .9), (22.0, 16.6, 104, 32, .95),
        (23.6, 18.25, 85, 28, 1.25), (27.6, 18.6, 85, 28, 1.25), (29.4, 23.0, 5, 40, 1.0), (33.6, 23.4, 2, 42, 1.0),
        (35.0, 24.0, -20, 25, .78), (39.4, 24.4, -25, 25, .78), (40.8, 35.0, -172, -14, 1.35), (44.2, 35.3, -171, -14, 1.35),
        (45.4, 35.6, -171, 10, .85), (50.0, 36.0, -175, 10, .85)]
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
    o = np.zeros((RH, RW, 3), np.float32); al = float(sm(34.8, 35.6, t) * (1 - sm(40.0, 40.6, t)))
    if al <= 0: return o
    inc = math.radians(51.6); prev = None
    for k in np.linspace(0, 1, 90):
        ph = (t - 35) * 1.3 - k * 1.6; v = np.array([math.cos(ph), math.sin(ph) * math.cos(inc), math.sin(ph) * math.sin(inc)])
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
    for t0, la, lo, nb in [(5.6, 1.87, -157.4, 7), (11.6, -13.83, -171.76, 6), (18.0, 31.2, 121.5, 8), (18.4, 39.9, 116.4, 5), (24.2, 27.7, 85.3, 6), (30.0, 48.86, 2.35, 7), (30.2, 40.4, -3.7, 5), (41.4, -14.28, -170.7, 6)]:
        for j in range(nb): ev.append((t0 + j * .3 + r.uniform(-.1, .1), la + r.normal(0, 1.3), lo + r.normal(0, 1.3), int(r.integers(0, 8)), r.uniform(.7, 1.1), int(r.integers(1e9))))
    for j in range(60):   # final: todo el planeta a la vez
        ev.append((46.0 + r.uniform(0, 3.4), r.uniform(-50, 60), -175 + r.normal(0, 40), int(r.integers(0, 8)), r.uniform(.6, 1.2), int(r.integers(1e9))))
    return ev
def fuegos(u, t):
    o = np.zeros((RH, RW, 3), np.float32); R = geometria(u)[0]; LW = 2 if RH >= 1000 else 1
    for t0, la, lo, ci, sz, sd in eventos():
        tq = t - t0
        if not 0 <= tq < 2.2: continue
        x, y, z = L.proyecta(u, la, lo, .01)
        if z < .1: continue
        burst(o, x, y - R * .03, R * .11 * sz, tq, ci, sd, LW)
    return o

# ---------------- textos (arriba, grandes pero limpios) — (ini, fin, líneas [(texto, color, tamaño)])
GO, B, RJ, AZ = (255, 200, 92), (255, 255, 255), (255, 110, 80), (140, 210, 255)
CAP = [(0.3, 4.6, [('El Año Nuevo tarda', B, 76), ('26 HORAS', GO, 150), ('en dar la vuelta al mundo', B, 64)]),
       (5.2, 10.6, [('Kiribati', B, 76), ('LOS PRIMEROS', GO, 132), ('en 1995 movieron la línea', B, 60), ('de cambio de fecha para serlo', B, 60)]),
       (11.2, 16.8, [('Samoa se saltó', B, 76), ('UN DÍA ENTERO', GO, 132), ('el 30 de diciembre de 2011', B, 60), ('nunca existió allí', B, 60)]),
       (17.6, 23.0, [('China es tan ancha', B, 76), ('como 5 husos', GO, 132), ('y usa UNA sola hora', B, 64)]),
       (23.8, 28.8, [('Nepal va', B, 76), ('+5 h 45 min', GO, 132), ('respecto a Londres:', B, 60), ('ni hora exacta, ni media', B, 60)]),
       (29.6, 34.6, [('Francia, con sus territorios,', B, 66), ('tiene 12 HUSOS', GO, 124), ('el país con más del mundo', B, 60)]),
       (35.2, 40.4, [('En la Estación Espacial', B, 70), ('16 AMANECERES', GO, 128), ('al día… y brindan', B, 60), ('con la hora de Londres', B, 60)]),
       (41.0, 45.0, [('Samoa Americana: a 130 km', B, 66), ('de Samoa…', B, 66), ('¡UN DÍA DESPUÉS!', GO, 124)])]
CUENTA = [(45.5, '3'), (46.3, '2'), (47.1, '1')]
def capa_txt(im, t, u):
    o = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    for a, b, lin in CAP:
        if not a - .1 < t < b: continue
        al = min(1, eo((t - a) / .4)) * (1 - float(sm(b - .4, b, t))); y = 250 + (1 - al) * 26
        for s, c, z in lin:
            fn = L.Fo('BarlowCondensed-ExtraBold' if z > 100 else 'BarlowCondensed-Bold', z)
            d.text((72, y), s, font=fn, fill=c + (int(255 * al),), anchor='lt', stroke_width=5 if z > 100 else 4, stroke_fill=(0, 0, 0, int(150 * al))); y += int(z * 1.08)
    for a, s in CUENTA:
        k = t - a
        if 0 <= k < .8:
            al = (1 - float(sm(.55, .8, k))); z = int(560 * (1.25 - .25 * eo(k / .25)))
            d.text((W / 2, H * .42), s, font=L.Fo('BarlowCondensed-ExtraBold', z), fill=GO + (int(255 * al),), anchor='mm', stroke_width=10, stroke_fill=(0, 0, 0, int(140 * al)))
    if t > 47.9:
        al = min(1, eo((t - 47.9) / .35)) * (1 - float(sm(DUR - .5, DUR, t))); z = int(210 * (1.1 - .1 * eo((t - 47.9) / .4)))
        d.text((W / 2, H * .30), '¡FELIZ', font=L.Fo('BarlowCondensed-ExtraBold', z), fill=B + (int(255 * al),), anchor='mm', stroke_width=8, stroke_fill=(0, 0, 0, int(150 * al)))
        d.text((W / 2, H * .30 + z * 1.0), '2027!', font=L.Fo('BarlowCondensed-ExtraBold', int(z * 1.35)), fill=GO + (int(255 * al),), anchor='mm', stroke_width=9, stroke_fill=(0, 0, 0, int(150 * al)))
        a2 = min(1, eo((t - 48.6) / .35)) * al
        if a2 > 0: d.text((W / 2, H * .78), 'SÍGUEME para más viajes así', font=L.Fo('BarlowCondensed-ExtraBold', 70), fill=B + (int(255 * a2),), anchor='mm', stroke_width=5, stroke_fill=(0, 0, 0, int(150 * a2)))
    # reloj UTC pequeño y pie
    al = float(sm(.3, 1, t) * (1 - sm(45.2, 45.5, t)))
    hh = int(u) % 24; mm = int((u % 1) * 60); dia = '31 DIC' if u < 24 else '1 ENE'
    d.text((W - 60, 120), f'{dia} · {hh:02d}:{mm:02d} UTC', font=L.Fo('ChakraPetch-Bold', 38), fill=(255, 255, 255, int(200 * al)), anchor='rs', stroke_width=3, stroke_fill=(0, 0, 0, 150))
    d.text((W / 2, H - 70), 'Recreación 3D con Kometa Sym · línea dorada: medianoche solar', font=L.Fo('ChakraPetch-SemiBold', 22), fill=(220, 220, 225, int(150 * al)), anchor='ms')
    im.alpha_composite(o)

def cuadro(t):
    u, lo, la, z = camara(t); CAM.update(lon=lo, lat=la, z=z)
    col, ins = L.tierra(u, t)
    ln = linea_medianoche(u, np.zeros((RH, RW, 3), np.float32)) * float(1 - sm(45.0, 45.6, t)); ln += iss(u, t)
    fw = fuegos(u, t)
    x = col + ln + cv2.GaussianBlur(ln, (0, 0), RH / 200) * 1.2 + fw + cv2.GaussianBlur(fw, (0, 0), RH / 300) * .9 + cv2.GaussianBlur(fw, (0, 0), RH / 80) * .45
    pulse = sum(max(0., 1 - abs(t - a) / .12) for a, s in CUENTA) * .25 + max(0., 1 - abs(t - 47.9) / .25) * .9
    x = x + pulse * np.array([1, .9, .7], np.float32)
    x = np.clip(x * .9 / (1 + x * .9 * .55), 0, 1) ** (1 / 2.2)
    x = cv2.resize(x, (W, H), interpolation=cv2.INTER_LANCZOS4); x = x + (x - cv2.GaussianBlur(x, (0, 0), 1.4)) * .3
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
    for a, s in CUENTA:     # tic-tac de la cuenta atrás
        Lb = int(.6 * sr); k = np.arange(Lb) / sr; put((np.sin(2 * np.pi * 880 * k) * .4 + np.sin(2 * np.pi * 55 * k) * 1.2) * np.exp(-k / .15), a)
    for t0, la, lo, ci, sz, sd in eventos():
        Lb = int(1.6 * sr); k = np.arange(Lb) / sr; e = np.exp(-k / .25); pan = r.uniform(-.6, .6)
        boom = (np.sin(2 * np.pi * (55 + 90 * np.exp(-k / .03)) * k) * 1.2 + lp(r.normal(size=Lb), 600) * 2.5) * e * sz * (.5 if t0 > 46 else .8)
        cr = np.zeros(Lb)
        for j in range(25):
            a0 = int(r.uniform(.3, 1.5) * sr); Lc = int(r.integers(60, 300)); cr[a0:a0 + Lc] += bp(r.normal(size=Lc), 2500, 9000) * np.exp(-np.arange(Lc) / (Lc / 5)) * r.uniform(.05, .2)
        put(boom + cr, t0, pan)
    Lc = int(3 * sr); k = np.arange(Lc) / sr; put(bp(r.normal(size=Lc), 300, 2500) * np.sin(np.pi * k / 3) ** 2 * .6 * (1 + .3 * np.sin(2 * np.pi * 3 * k)), 47.9)   # gente celebrando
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
