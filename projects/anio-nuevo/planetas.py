"""¿Cada cuánto es Año Nuevo en cada planeta? — bucle 9:16 de 56 s, sin voz ni música (motor 3D de espacio-giro/giro3d.py).
La cámara visita los 8 planetas; en cada visita, fuegos artificiales alrededor del planeta y su dato de «año».
python3 planetas.py prueba T… | render ini fin paso resto | audio | nframes"""
import os, sys, math, numpy as np, cv2
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = HERE + '/build'
sys.path.insert(0, HERE + '/../espacio-giro'); import giro3d as G   # (hace chdir a espacio-giro)
os.makedirs(OUT, exist_ok=True)
W, H, FPS, D, ss, A, N, B, GO = G.W, G.H, G.FPS, G.D, G.ss, G.A, G.N, G.B, G.GO

AÑOS = ['1 año = 88 días', '1 año = 225 días', '1 año = 365 días', '1 año = 687 días', '1 año = 12 años', '1 año = 29 años', '1 año = 84 años', '1 año = 165 años']
G.PL = [p[:9] + (AÑOS[i],) + p[10:] for i, p in enumerate(G.PL)]
G.HERO = [('CADA 88 DÍAS', (255, 200, 92), 'brindarías 4 veces', 'en un solo año nuestro'),
          ('CADA 225 DÍAS', (255, 150, 80), 'y su día dura 243:', 'el año acaba antes que el día'),
          ('CADA 365 DÍAS', (120, 200, 255), 'el tuyo: esta noche', 'empiezas una vuelta nueva'),
          ('CADA 687 DÍAS', (255, 130, 90), 'casi dos de los nuestros:', 'la mitad de cumpleaños'),
          ('CADA 12 AÑOS', (255, 205, 130), 'si tienes 24 años,', 'allí tendrías solo 2'),
          ('CADA 29 AÑOS', (255, 215, 140), 'con suerte, celebrarías', '3 en toda tu vida'),
          ('CADA 84 AÑOS', (130, 230, 240), 'un solo Año Nuevo', 'en toda una vida'),
          ('CADA 165 AÑOS', (110, 160, 255), 'lo descubrimos en 1846…', 'y solo ha dado UNA vuelta')]
G.titulo.cache_clear(); G.ficha.cache_clear(); G.chip.cache_clear(); G.brillo.cache_clear()
G.titulo = lambda: _c('t', lambda: G.capa([('¿CADA CUÁNTO', B, A, 124), ('ES AÑO NUEVO', GO, A, 146), ('en cada planeta?', B, N, 72)], 300))
G.cta = lambda: _c('c', lambda: G.capa([('¡FELIZ 2027!', GO, A, 170), ('SÍGUENOS', B, A, 120), ('¿cuántos años tendrías en Marte?', B, N, 60)], 1120))
G.pie = lambda: _c('p', lambda: G.capa([('Recreación 3D con Kometa Sym · órbitas aceleradas · tamaños no a escala', (210, 210, 220), G.CS, 24)], 1872))
_K = {}
# ---------------- cámara distinta al vídeo de giros: cenital, por fuera de la órbita, mirando hacia el Sol
_pose0 = G.pose
def _pose(k, t):
    if not isinstance(k, int): return _pose0(k, t)
    i = k; P = G.ppos(i, t); u = P / np.linalg.norm(P); tg = np.array([-u[1], u[0], 0.]); R = G.PL[i][3] * (2.25 if i == 5 else 1.0)
    d = R * 6.5; c = P + u * d * .55 + tg * d * .25 + np.array([0, 0, d * 1.05])
    look = P - u * R * 1.6 + np.array([0, 0, -R * .2])
    return c, look, R
G.pose = _pose
G.ficha = lambda i: _c('f%d' % i, lambda: G.capa([(G.PL[i][0], B, A, 84), (G.HERO[i][0], G.HERO[i][1], A, min(150, int(150 * 860 / G.Fo(A, 150).getlength(G.HERO[i][0])))), ('', B, N, 10), (G.HERO[i][2], B, N, 62), (G.HERO[i][3], B, N, 62)], 1440))
def _c(k, fn):
    if k not in _K: _K[k] = fn()
    return _K[k]

# ---------------- fuegos artificiales alrededor del planeta que se visita
PAL = [(1.0, .75, .25), (1.0, .3, .25), (.4, 1.0, .5), (.4, .65, 1.0), (.9, .45, 1.0), (1.0, 1.0, .95), (1.0, .55, .15), (.35, 1.0, 1.0)]
def eventos():
    r = np.random.default_rng(31); ev = []
    for i, c in enumerate(G.CEN):
        for j in range(12): ev.append((i, c - .15 + j * .2 + r.uniform(-.08, .08), r.uniform(0, 2 * math.pi), r.uniform(1.5, 2.6), int(r.integers(0, 8)), r.uniform(.8, 1.2), int(r.integers(1e9))))
    return ev
EV = eventos()
def orbita(ov, u):
    """una vuelta = un año: la estela dorada recorre la órbita entera y se cierra sobre el planeta"""
    cam = G.camara(u)
    for i, c in enumerate(G.CEN):
        k = float(G.ss(c - 2.0, c - .1, u)); al = float(G.ss(c - 2.3, c - 1.8, u) * (1 - G.ss(c + 1.6, c + 2.3, u)))
        if al <= 0: continue
        a1 = G.ang(i, u); r = G.PL[i][2]; pts = []
        px, py, pz = G.proy(cam, G.S0 + G.ppos(i, u) * G.K); rho = G.PL[i][3] * G.K * cam[12] / max(pz, 1e-6) * (2.0 if i == 5 else 1.0)
        for q in np.linspace(0, 1, 360):
            th = a1 - TAU * (1 - q)
            P = G.S0 + np.array([r * math.cos(th), r * math.sin(th), 0.]) * G.K; x, y, z = G.proy(cam, P)
            pts.append((x, y, z, q))
        for (x0, y0, z0, q0), (x1, y1, z1, q1) in zip(pts, pts[1:]):
            if z0 <= 0 or z1 <= 0 or max(abs(x0), abs(x1)) > 5 * W or max(abs(y0), abs(y1)) > 5 * H: continue
            if math.hypot(x1 - px, y1 - py) < rho * 1.02: continue
            on = q1 >= 1 - k; base = .10 * al
            g = (.25 + 1.5 * (q1 - (1 - k)) / max(k, 1e-3)) * al if on else base
            col = (1.0 * g, .70 * g, .25 * g) if on else (.45 * g, .55 * g, .75 * g)
            cv2.line(ov, (int(x0 * 4), int(y0 * 4)), (int(x1 * 4), int(y1 * 4)), col, 3 if on else 2, cv2.LINE_AA, 2)
        # destello cuando la vuelta se cierra
        fl = max(0., 1 - abs(u - c + .1) / .35) * al
        if fl > 0:
            if pz > 0: cv2.circle(ov, (int(px * 4), int(py * 4)), int((rho * 1.15 + 120 * (1 - fl)) * 4), (1.6 * fl, 1.2 * fl, .6 * fl), 5, cv2.LINE_AA, 2)
TAU = 2 * math.pi
def fuegos(u):
    ov = np.zeros((H, W, 3), np.float32); orbita(ov, u)
    for i, t0, th, dr, ci, sz, sd in EV:
        tq = u - t0
        if not 0 <= tq < 2.2: continue
        cam = G.camara(u); C = G.S0 + G.ppos(i, u) * G.K; cx, cy, cz = G.proy(cam, C)
        if cz <= 0: continue
        rho = G.PL[i][3] * G.K * cam[12] / cz * (2.0 if i == 5 else 1.0)
        x = cx + math.cos(th) * rho * dr; y = cy - abs(math.sin(th)) * rho * dr * .8 - rho * .3
        s = min(380., rho * 1.25) * sz; rg = np.random.default_rng(sd); n = 90
        a = rg.uniform(0, 2 * math.pi, n); sp = np.sqrt(1 - rg.uniform(-1, 1, n) ** 2) * rg.uniform(.85, 1, n); dx, dy = np.cos(a) * sp, np.sin(a) * sp
        def pos(T): k = 1 - math.exp(-T / .35); return x + dx * s * k, y + dy * s * k + s * .22 * T * T
        br = math.exp(-tq / .8) * (1.7 if tq < .07 else 1); x1, y1 = pos(tq); x0, y0 = pos(max(0, tq - .1))
        c1 = np.array(PAL[ci], np.float32); c2 = np.array(PAL[(ci + 3) % 8], np.float32)
        on = rg.random(n) < (.45 + .55 * math.exp(-(tq - .9))) if tq > .9 else np.ones(n, bool)
        for j in range(n):
            if on[j]: cv2.line(ov, (int(x0[j] * 4), int(y0[j] * 4)), (int(x1[j] * 4), int(y1[j] * 4)), ((c1 if j % 3 else c2) * br * (.6 + .6 * rg.random())).tolist(), 2, cv2.LINE_AA, 2)
        if tq < .2: cv2.circle(ov, (int(x * 4), int(y * 4)), int(max(4, s * .1) * 4), [v * 3 * (1 - tq / .2) for v in (1, .95, .85)], -1, cv2.LINE_AA, 2)
    return ov + cv2.GaussianBlur(ov, (0, 0), 6) * .9 + cv2.GaussianBlur(ov, (0, 0), 22) * .5, []
G.guias = fuegos

def audio():
    from scipy.signal import butter, sosfilt
    import wave
    sr = 48000; n = int(D * sr); r = np.random.default_rng(3); out = np.zeros((n, 2)); t = np.arange(n) / sr
    lp = lambda x, fc: sosfilt(butter(2, fc, 'low', fs=sr, output='sos'), x); bp = lambda x, lo, hi: sosfilt(butter(2, [lo, hi], 'band', fs=sr, output='sos'), x)
    out += (lp(r.normal(size=n), 90) * .5)[:, None] + (np.sin(2 * np.pi * 55 * t) * .015)[:, None]
    for c in G.CEN:   # paso de cámara entre planetas
        L = int(2.0 * sr); k = np.arange(L) / sr; i0 = int((c - 3.0) * sr)
        if 0 <= i0 < n - L: out[i0:i0 + L] += (bp(r.normal(size=L), 200, 1500) * np.sin(np.pi * k / 2.0) ** 2 * .25)[:, None]
    for i, t0, th, dr, ci, sz, sd in EV:
        i0 = int(t0 * sr); pan = math.cos(th) * .6
        if not 0 <= i0 < n: continue
        L = int(1.6 * sr); k = np.arange(L) / sr; e = np.exp(-k / .25)
        x = (np.sin(2 * np.pi * (55 + 90 * np.exp(-k / .03)) * k) * 1.2 + lp(r.normal(size=L), 600) * 2.5) * e * sz * .8
        cr = np.zeros(L)
        for j in range(30):
            a = int(r.uniform(.3, 1.5) * sr); Lc = int(r.integers(60, 300)); cr[a:a + Lc] += bp(r.normal(size=Lc), 2500, 9000) * np.exp(-np.arange(Lc) / (Lc / 5)) * r.uniform(.05, .2)
        x = x + cr; L = min(L, n - i0); out[i0:i0 + L, 0] += x[:L] * (1 - pan) ** .5; out[i0:i0 + L, 1] += x[:L] * (1 + pan) ** .5
    out = np.tanh(out / np.abs(out).max() * 1.6) / np.tanh(1.6) * .9
    out *= np.minimum(1, np.minimum(t / .03, (D - t) / .03))[:, None]
    with wave.open(OUT + '/pl_audio.wav', 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((out * 32767).astype(np.int16).tobytes())

if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'prueba':
        for x in sys.argv[2:]: cv2.imwrite(f'{OUT}/q_{float(x):05.2f}.jpg', G.cuadro(float(x))[..., ::-1], [1, 90]); print(x, flush=True)
    elif m == 'render':
        a, b, p, r = map(int, sys.argv[2:6]); os.makedirs(OUT + '/pl', exist_ok=True)
        for n in range(a, b)[r::p]:
            q = f'{OUT}/pl/{n:04d}.jpg'
            if not os.path.exists(q): cv2.imwrite(q + '.t.jpg', G.cuadro(n / FPS)[..., ::-1], [1, 95]); os.replace(q + '.t.jpg', q); print(n, flush=True)
    elif m == 'audio': audio()
    elif m == 'nframes': print(int(D * FPS))
