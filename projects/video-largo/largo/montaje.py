"""Montador de los vídeos largos 16:9 (1920x1080, 24 fps).
python3 montaje.py v1 prueba t [t …]          -> build/prueba_v1_T.jpg
python3 montaje.py v1 video ini fin out.mp4   -> tramo de vídeo sin audio (fotogramas ini..fin-1)
python3 montaje.py v1 audio                   -> build/v1_audio.wav
Placas: build/v1/PLANO/NNNNN.jpg (render.py). Rótulos, marcador, resaltes, subtítulos y sonido, aquí."""
import os, sys, json, math, importlib, subprocess, numpy as np, cv2
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import planos
W, H, FPS = 1920, 1080, 24
FD = HERE + '/../../../assets/fonts/'
VOZ = HERE + '/../voz/'
V = sys.argv[1] if len(sys.argv) > 1 else 'v1'
G = importlib.import_module('guion_' + V)
TL = json.load(open(VOZ + V + '_tl.json')); DUR = TL['dur']
ORO = (255, 200, 92); BL = (255, 255, 255); ROJO = (255, 90, 70)
TAGCOL = {'DATO MEDIDO': (90, 200, 255), 'MODELO': (255, 190, 80), 'HIPÓTESIS': (200, 140, 255)}
def sm(a, b, x): x = min(1, max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x)
def eo(k): k = min(1, max(0, k)); return 1 - (1 - k) ** 3
@lru_cache(None)
def F(n, s): return ImageFont.truetype(FD + n + '.ttf', s)
A, N, CH, CS = 'BarlowCondensed-ExtraBold', 'BarlowCondensed-Bold', 'ChakraPetch-Bold', 'ChakraPetch-SemiBold'

# ---------------- tiempos desde la voz
FR = TL['frases']
def frase(sub, desde=0.):
    for f in FR:
        if f['a'] >= desde - .01 and sub.lower() in f['texto'].lower(): return f
    raise SystemExit('no encuentro la frase: ' + sub)
MARCA = TL['marcas']
def cap_de(t):
    k = None
    for c, *_ in G.CAPS:
        if c in MARCA and MARCA[c] <= t + 1e-6: k = c
    return k

# ---------------- palabras para subtítulos (tiempos de la pista ralentizada)
def palabras():
    Fo = json.load(open(VOZ + V + '_frases.json')); Wd = json.load(open(VOZ + V + '_words.json')); TEMPO = 1.0   # voz sin estirar (pista_natural.py)
    usados = set(); out = []
    for f in FR:
        j = next(i for i, x in enumerate(Fo) if x['texto'] == f['texto'] and i not in usados); usados.add(j); fo = Fo[j]
        ws = [w for w in Wd if w['a'] >= fo['a'] - .05 and w['a'] < fo['b'] - .02]
        t0 = f['a']; ch = []
        for w in ws:
            ch.append(dict(w=w['w'], a=t0 + (w['a'] - fo['a']) / TEMPO, b=t0 + (w['b'] - fo['a']) / TEMPO))
        # trozos de hasta 5 palabras / 30 letras, cortando en signos
        cur = []
        for k, w in enumerate(ch):
            cur.append(w); txt = ' '.join(x['w'] for x in cur)
            if len(cur) >= 5 or len(txt) >= 28 or (w['w'][-1] in '.,?!…:;' and len(cur) >= 3) or k == len(ch) - 1:
                out.append(cur); cur = []
    for i, c in enumerate(out):
        c_end = c[-1]['b'] + .35
        if i + 1 < len(out): c_end = min(c_end, out[i + 1][0]['a'] - .02)
        out[i] = (c[0]['a'] - .08, c_end, c)
    return out
SUBS = palabras()

# ---------------- sprites de texto (RGBA float premultiplicado, con sombra)
def sprite_pil(im, sombra=10, al=.85, glow=None):
    a = np.asarray(im).astype(np.float32) / 255; al_ = a[..., 3:]
    sh = cv2.GaussianBlur(al_[..., 0], (0, 0), sombra) * al if sombra else 0 * al_[..., 0]
    out = np.zeros_like(a); out[..., :3] = a[..., :3] * al_; out[..., 3] = al_[..., 0]
    out[..., 3] = out[..., 3] + sh * (1 - out[..., 3])        # sombra negra
    if glow is not None:
        g = cv2.GaussianBlur(al_[..., 0], (0, 0), glow[1]) * glow[2]
        out[..., :3] += (g[..., None] * np.array(glow[0], np.float32) / 255) * (1 - al_)
    return out
@lru_cache(4096)
def texto(s, fuente, tam, col=BL, sombra=10, glow=None, trazo=0):
    f = F(fuente, tam); pad = int(tam * .5) + sombra * 2
    bb = f.getbbox(s, stroke_width=trazo, anchor='ls'); asc, desc = f.getmetrics()
    w, h = bb[2] - bb[0] + pad * 2, asc + desc + pad * 2
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((pad - bb[0], pad + asc), s, font=f, fill=col + (255,), stroke_width=trazo, stroke_fill=(0, 0, 0, 255), anchor='ls')
    return sprite_pil(im, sombra, glow=glow), pad
def pon(base, spr, x, y, al=1., anchor='lt', esc=1.):
    """compone un sprite (premultiplicado) sobre base float RGB"""
    s, pad = spr if isinstance(spr, tuple) else (spr, 0)
    if esc != 1.: s = cv2.resize(s, (max(1, int(s.shape[1] * esc)), max(1, int(s.shape[0] * esc))), interpolation=cv2.INTER_AREA if esc < 1 else cv2.INTER_LINEAR); pad = int(pad * esc)
    h, w = s.shape[:2]
    if anchor[0] == 'm': x -= w / 2 - pad
    if anchor[0] == 'r': x -= w - 2 * pad
    if anchor[1] == 'm': y -= h / 2 - pad
    if anchor[1] == 'b': y -= h - 2 * pad
    x, y = int(round(x - pad)), int(round(y - pad))
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0 or al <= 0: return
    p = s[y0 - y:y1 - y, x0 - x:x1 - x] * al
    base[y0:y1, x0:x1] = base[y0:y1, x0:x1] * (1 - p[..., 3:]) + p[..., :3]
def caja(base, x0, y0, x1, y1, col=(0, 0, 0), al=.5, r=14):
    m = np.zeros((int(y1 - y0), int(x1 - x0)), np.uint8); cv2.rectangle(m, (r, 0), (m.shape[1] - r, m.shape[0]), 255, -1); cv2.rectangle(m, (0, r), (m.shape[1], m.shape[0] - r), 255, -1)
    for cx, cy in ((r, r), (m.shape[1] - r, r), (r, m.shape[0] - r), (m.shape[1] - r, m.shape[0] - r)): cv2.circle(m, (cx, cy), r, 255, -1, cv2.LINE_AA)
    a = m.astype(np.float32)[..., None] / 255 * al; xs, ys = int(x0), int(y0); h, w = a.shape[:2]
    if xs < 0 or ys < 0 or xs + w > W or ys + h > H: return
    base[ys:ys + h, xs:xs + w] = base[ys:ys + h, xs:xs + w] * (1 - a) + a * np.array(col, np.float32) / 255

# ---------------- iconos
@lru_cache(None)
def icono(n, alto):
    im = cv2.imread(f'{HERE}/build/iconos/{n}.png', -1).astype(np.float32) / 255
    k = alto / im.shape[0]; im = cv2.resize(im, (max(1, int(im.shape[1] * k)), int(alto)), interpolation=cv2.INTER_AREA)
    out = np.zeros((im.shape[0], im.shape[1], 4), np.float32); out[..., :3] = im[..., [2, 1, 0]] * im[..., 3:]; out[..., 3] = im[..., 3]; return out

# ---------------- placas
SH = planos.VIDEOS[V]
def rango(p):
    ks = p[3]; return int(round(ks[0][0] * FPS)), int(round(ks[-1][0] * FPS))
RANGOS = [rango(p) for p in SH]
XFN = int(round(planos.XF * FPS))
CORTE = {'i_f1', 'i_f2', 'i_f3', 'i_f4', 'i_venus'}
def leer(nombre, n):
    im = cv2.imread(f'{HERE}/build/{V}s/{nombre}/{n:05d}.jpg')   # planos sin visera (dic 2026)
    if im is None: im = cv2.imread(f'{HERE}/build/{V}/{nombre}/{n:05d}.jpg')
    if im is None: return None
    return im[..., ::-1].astype(np.float32) / 255
def placa(n):
    i = max(k for k, (a, b) in enumerate(RANGOS) if a <= n) if n >= RANGOS[0][0] else 0
    p = SH[i]; x = fuente_placa(p, n)
    if i > 0 and n < RANGOS[i][0] + XFN and p[0] not in CORTE:
        q = SH[i - 1]; y = fuente_placa(q, n)
        if y is not None and x is not None:
            a = sm(0, 1, (n - RANGOS[i][0] + .5) / XFN); x = y * (1 - a) + x * a
    if x is None: x = np.full((H, W, 3), .12, np.float32)
    return x, p[0]
def fuente_placa(p, n):
    if p[1] == 'fila': return fila(n / FPS, p[0])
    return leer(p[0], n)
def motorT(nombre, t):
    p = next(q for q in SH if q[0] == nombre); ks = np.array(p[3], float); return float(np.interp(t, ks[:, 0], ks[:, 1]))

# ---------------- la fila de los 9 mundos
ORDEN = ['mercurio', 'venus', 'tierra', 'marte', 'jupiter', 'saturno', 'urano', 'neptuno', 'pluton']
NOMBRES = ['Mercurio', 'Venus', 'Tierra', 'Marte', 'Júpiter', 'Saturno', 'Urano', 'Neptuno', 'Plutón']
TAM = [66, 92, 96, 76, 170, 118, 120, 116, 52]
if hasattr(G, 'FILA'): ORDEN, NOMBRES, TAM, _ = [list(z) for z in zip(*G.FILA)]
NF = len(ORDEN)
@lru_cache(1)
def estrellas():
    os.environ['RH'] = str(H); import mundos as Mu
    c = Mu.cam(np.array([0., 0, 0]), (1, .1, .05), fov=60); o = np.zeros((H, W, 3), np.float32)
    Mu.L.estrellas(Mu.fp(o), W, H, Mu.fp(c), Mu.f(.7), Mu.f(1.4), Mu.f(.05)); return np.clip(o, 0, 1) ** (1 / 2.2) * .8
def fila(t, cual):
    x = estrellas().copy()
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    x += (np.exp(-((xx + 260) / 520) ** 2 - ((yy - 540) / 700) ** 2) * 1.1)[..., None] * np.array([1., .72, .38], np.float32)   # el Sol a la izquierda
    xs = np.linspace(250, 1760, NF) if NF == 9 else np.linspace(330, 1590, NF); cy = 500
    t0 = planos_t0(cual); u = t - t0
    zoom = 1.
    if cual == 'i_fila':
        zoom = 1 + 1.6 * eo((u - 7.4) / 2.2) ** 2 if u > 7.4 else 1.
    for k in range(NF):
        if cual in ('i_fila', 'a_fila'): ap = eo((u - .2 - k * .32) / .45)
        else: ap = 1.
        if ap <= 0: continue
        sc = (.6 + .4 * ap) * zoom; dim = 1.
        if cual == 'i_fila' and u > 7.0 and k > 0: dim = 1 - .75 * sm(7.0, 7.8, u)
        px = xs[k] + (xs[k] - xs[0]) * (zoom - 1); py = cy
        pon(x, icono(ORDEN[k], int(TAM[k] * sc)), px, py, ap * dim, 'mm')
        pon(x, texto(NOMBRES[k], CS, 30), px, py + 112 * min(zoom, 1.3), ap * dim, 'mt')
        if cual == 'a_fila':
            tm = frase('no es Marte')['a'] - t0 + 1.2; tp = frase('Ni siquiera es un planeta')['a'] - t0
            if ORDEN[k] == 'marte' and u > tm:
                k2 = eo((u - tm) / .35); r = 70 * k2; col = (1., .3, .25)
                cv2.line(x, (int(px - r), int(py - r)), (int(px + r), int(py + r)), col, 9, cv2.LINE_AA); cv2.line(x, (int(px + r), int(py - r)), (int(px - r), int(py + r)), col, 9, cv2.LINE_AA)
            if u > tp:
                if G.FILA[k][3]: b = .5 + .5 * math.sin(u * 6 + k); g = np.zeros((H, W), np.float32); cv2.circle(g, (int(px), py), 80, 1., 6, cv2.LINE_AA)
                if G.FILA[k][3]: x += cv2.GaussianBlur(g, (0, 0), 8)[..., None] * np.array([1., .75, .35], np.float32) * (.6 + .9 * b) * sm(tp, tp + .4, u); cv2.circle(x, (int(px), py), 80, (1., .8, .4), 3, cv2.LINE_AA)
                else: mk = np.zeros((190, 190), np.float32); cv2.circle(mk, (95, 95), 88, 1., -1, cv2.LINE_AA); mk = cv2.GaussianBlur(mk, (0, 0), 6); x[int(py - 95):int(py + 95), int(px - 95):int(px + 95)] *= 1 - .6 * sm(tp, tp + .5, u) * mk[..., None]
                if G.FILA[k][3]: pon(x, texto('LUNA', CH, 26, ORO), px, py - 120, sm(tp, tp + .4, u), 'mb')
        if cual in ('i_fila', 'a_fila') and u > 3.4:
            b = .55 + .45 * math.sin(u * 5 + k)
            pon(x, texto('?', A, 64, ORO), px, py + 160, ap * dim * sm(3.4, 3.9, u) * b, 'mt')
        if cual == 'f_fila':
            val = G.SCORE[k][3]; col = G.MALO.get(val, ORO)
            pon(x, texto(val, A, 40, col), px, py + 158, 1, 'mt')
    pon(x, texto('TAMAÑOS Y DISTANCIAS NO ESTÁN A ESCALA', CS, 28, (215, 215, 225), 5), 66, 968, .9 if cual != 'i_fila' else .9 * sm(1.5, 2.2, u))
    if cual == 'f_fila':
        k = 1; b = .5 + .5 * math.sin(u * 6); px = xs[k]
        cv2.circle(x, (int(px), cy), 78, (1., .78, .36), 4, cv2.LINE_AA); x[:] = x  # anillo sobre Venus
        g = np.zeros((H, W), np.float32); cv2.circle(g, (int(px), cy), 78, 1., 6, cv2.LINE_AA); x += cv2.GaussianBlur(g, (0, 0), 9)[..., None] * np.array([1., .7, .3], np.float32) * b * 1.4
    return np.clip(x, 0, 1)
def planos_t0(cual): return next(q for q in SH if q[0] == cual)[3][0][0]

# ---------------- rótulos
def subtitulo(x, t):
    for a, b, ch in SUBS:
        if a <= t < b:
            al = sm(a, a + .12, t) * (1 - sm(b - .12, b, t))
            fs = 66; sp = texto(' ', A, fs)[0].shape[1] - 2 * texto(' ', A, fs)[1]
            sprs = []
            for w in ch:
                act = w['a'] - .03 <= t < max(w['b'], w['a'] + .18)
                dig = any(c.isdigit() for c in w['w'])
                sprs.append(texto(w['w'], A, fs, ORO if (act or dig) else BL, 8, ((255, 170, 60), 10, .9) if act else None, 2))
            ws = [s.shape[1] - 2 * p for s, p in sprs]; tot = sum(ws) + sp * .35 * (len(ws) - 1)
            cx = W / 2 - tot / 2; y = 948
            for (s, p), w_ in zip(sprs, ws):
                pon(x, (s, p), cx, y, al); cx += w_ + sp * .35
            return
def pie(x, t):
    if t >= G.FINAL: return
    pon(x, texto('Recreación 3D con Kometa Sym', CS, 22, (225, 225, 235), 5), 66, 1040, .62, 'lb')
    pon(x, texto('Y SI TE TOCARÁ (a ti)', CH, 22, (255, 225, 160), 5), W - 66, 1040, .62, 'rb')
def capitulo(x, t):
    for c, nom, sub in G.CAPS:
        if c not in MARCA: continue
        a = MARCA[c] + .25; b = a + 4.4
        if a <= t < b:
            al = sm(a, a + .35, t) * (1 - sm(b - .5, b, t)); dx = (1 - eo((t - a) / .6)) * -60
            pon(x, texto(sub, CS, 30, (230, 230, 240), 8), 110 + dx, 112, al)
            pon(x, texto(nom, A, 150, BL, 14, ((255, 190, 90), 22, .35), 0), 104 + dx, 150, al)
            y = 330; w = 260 * eo((t - a - .2) / .7); caja(x, 110, y, 110 + max(2, w), y + 5, ORO, al, 2)
    # nombre fijo y pequeño durante todo el capítulo (para que nunca haya dudas de dónde estamos)
    c = cap_de(t)
    FC = getattr(G, 'FIN_CAPS', G.FINAL)
    if c and t < FC:
        k = [q[0] for q in G.CAPS].index(c); nom = G.CAPS[k][1]; a = MARCA[c]
        sig = [MARCA[q[0]] for q in G.CAPS[k + 1:] if q[0] in MARCA] + [FC]
        b = min(sig[0], FC); al = sm(a, a + .4, t) * (1 - sm(b - .4, b, t)) * (1 - .85 * sm(a + .25, a + .6, t) * (1 - sm(a + 4.2, a + 4.65, t)))
        ic = next((q[1] for q in G.SCORE if q[0] == c), None)
        ts = texto(nom, A, 46, BL, 8); tw = ts[0].shape[1] - 2 * ts[1]
        caja(x, 40, 34, 40 + tw + (78 if ic else 30), 94, (0, 0, 0), .45 * al, 12)
        if ic: pon(x, icono(ic, 38), 70, 64, al, 'mm')
        pon(x, ts, 96 if ic else 55, 38, al)
def tarjetas(x, t):
    L = []
    for sub, tag, big, small in G.CARDS:
        f = frase(sub); L.append((f['a'], tag, big, small))
    L.sort()
    for i, (a, tag, big, small) in enumerate(L):
        b = min(a + 5.8, (L[i + 1][0] - .15) if i + 1 < len(L) else a + 5.8)
        if a <= t < b:
            u = t - a; al = sm(0, .3, u) * (1 - sm(b - a - .35, b - a, u)); dx = (1 - eo(u / .45)) * -80
            y = 640; c = TAGCOL[tag]
            ts = texto(tag, CH, 32, c, 5); tw = ts[0].shape[1] - 2 * ts[1]
            caja(x, 104 + dx, y - 14, 104 + dx + tw + 30, y + 34, (0, 0, 0), .62 * al, 8); caja(x, 104 + dx, y - 14, 104 + dx + 6, y + 34, c, al, 2)
            pon(x, ts, 120 + dx, y - 9, al)
            pul = .55 + .45 * math.cos(min(u, 1.6) / 1.6 * math.pi * 4) if u < 1.6 else 1.   # parpadeo al aparecer
            fs = 112 if len(big) <= 10 else 84
            pon(x, texto(big, A, fs, ORO, 12, ((255, 160, 50), 26, .9)), 100 + dx, y + 46, al * (.65 + .35 * pul))
            pon(x, texto(small, N, 44, BL, 9), 106 + dx, y + 52 + fs * 1.02, al)
            return
SC_T = None
def marcador(x, t):
    global SC_T
    if SC_T is None:
        SC_T = []
        for c, ic, nom, val, sub in G.SCORE: SC_T.append(frase(sub, MARCA.get(c, 0))['a'])
    t0 = frase(G.SCORE_DESDE)['a']
    if t < t0 or t >= G.FINAL - .5: return
    al = sm(t0, t0 + .6, t) * (1 - sm(G.FINAL - 1.0, G.FINAL - .5, t))
    for a, b in [c for c in G.CTAS if isinstance(c[0], float)]:
        al *= 1 - .7 * sm(a, a + .4, t) * (1 - sm(b - .4, b, t))
    for r_ in getattr(G, 'RESALTES', []):   # en un resalte, el marcador se aparta para que se vea lo importante
        al *= 1 - sm(r_[0] - .3, r_[0], t) * (1 - sm(r_[1], r_[1] + .4, t))
    for lab, sub, d in G.ESPECIALES:   # los rótulos grandes mandan: el marcador se aparta
        a = frase(sub)['a']; al *= 1 - sm(a - .3, a, t) * (1 - sm(a + d, a + d + .4, t))
    X0, Y0, RW, RHh = 1500, 54, 360, 36
    NS = len(G.SCORE)
    caja(x, X0, Y0, X0 + RW, Y0 + 58 + RHh * NS + 34, (0, 0, 0), .46 * al, 16)
    pon(x, texto(getattr(G, 'SCORE_TITULO', 'MARCADOR DE SUPERVIVENCIA'), CH, 21, ORO, 4), X0 + 18, Y0 + 16, al)
    cur = cap_de(t)
    for k, (c, ic, nom, val, sub) in enumerate(G.SCORE):
        y = Y0 + 58 + k * RHh; hecho = t >= SC_T[k]; es = c == cur and not hecho
        if es: caja(x, X0 + 8, y - 3, X0 + RW - 8, y + RHh - 5, (255, 200, 92), .16 * al * (.7 + .3 * math.sin(t * 4)), 8)
        pon(x, icono(ic, 24), X0 + 30, y + 15, al, 'mm')
        pon(x, texto(nom, CS, 24, BL if (hecho or es) else (150, 150, 160), 3), X0 + 52, y + 2, al)
        v = val if hecho else ('?' if es else '—'); col = G.MALO.get(val, ORO) if hecho else (ORO if es else (120, 120, 130))
        pon(x, texto(v, A, 28, col, 3), X0 + RW - 18, y + 1, al, 'rt')
        if hecho and t < SC_T[k] + 1.4:   # parpadeo al apuntarlo
            u = t - SC_T[k]; g = (.5 + .5 * math.cos(u * 2 * math.pi * 2.2)) * (1 - u / 1.4)
            caja(x, X0 + 8, y - 3, X0 + RW - 8, y + RHh - 5, (255, 200, 92), .35 * g * al, 8)
    pon(x, texto(G.SCORE_NOTA, CS, 17, (190, 190, 200), 3), X0 + 18, Y0 + 58 + RHh * NS + 6, al * .9)
    if hasattr(G, 'MOCHILA'): mochila(x, t, X0, Y0 + 58 + RHh * NS + 50, RW, al)
MO_T = None
def mochila(x, t, X0, Y0, RW, al):
    global MO_T
    if MO_T is None: MO_T = [frase(sub)['a'] for sub, _ in G.MOCHILA]
    hay = [(k, o) for k, (sub, o) in enumerate(G.MOCHILA) if t >= MO_T[k]]
    if not hay: return
    RH2 = 30; caja(x, X0, Y0, X0 + RW, Y0 + 50 + RH2 * len(hay), (0, 0, 0), .46 * al, 16)
    pon(x, texto('🎒 MOCHILA' if False else 'MOCHILA', CH, 21, ORO, 4), X0 + 18, Y0 + 14, al)
    for j, (k, o) in enumerate(hay):
        u = t - MO_T[k]; e = eo(u / .35); y = Y0 + 48 + j * RH2
        pon(x, texto('+ ' + o, CS, 22, BL, 3), X0 + 18 + 40 * (1 - e), y, al * e)
        if u < 1.4:
            g = (.5 + .5 * math.cos(u * 2 * math.pi * 2.2)) * (1 - u / 1.4); caja(x, X0 + 8, y - 3, X0 + RW - 8, y + RH2 - 3, (255, 200, 92), .35 * g * al, 8)
def resaltes(x, t):
    for t0, t1, kf, lab in G.RESALTES:
        if not (t0 - .2 <= t < t1 + .3): continue
        al = sm(t0 - .2, t0 + .25, t) * (1 - sm(t1 - .1, t1 + .3, t)); u = t - t0
        if kf:
            k = np.array(kf, float); cx = np.interp(t, k[:, 0], k[:, 1]) * W; cy = np.interp(t, k[:, 0], k[:, 2]) * H; r = np.interp(t, k[:, 0], k[:, 3]) * H
            r = r * (1.6 - .6 * eo(u / .5)); g = np.zeros((H, W), np.float32)
            cv2.circle(g, (int(cx), int(cy)), int(r), 1., 3, cv2.LINE_AA)
            ang = (u * 90) % 360
            cv2.ellipse(g, (int(cx), int(cy)), (int(r + 14), int(r + 14)), ang, 0, 70, .8, 2, cv2.LINE_AA); cv2.ellipse(g, (int(cx), int(cy)), (int(r + 14), int(r + 14)), ang + 180, 0, 70, .8, 2, cv2.LINE_AA)
            pul = .75 + .25 * math.sin(u * 7)
            glow = cv2.GaussianBlur(g, (0, 0), 7) * 1.6 + g
            x[:] = x * (1 - np.clip(g * al, 0, 1)[..., None] * .2) + (glow * al * pul)[..., None] * np.array([1., .80, .40], np.float32)
            tl = texto(lab, A, 54, ORO, 9, ((255, 160, 50), 16, .6)); tw = (tl[0] if isinstance(tl, tuple) else tl).shape[1]; izq = cx + r + 26 + tw > W - 40   # si no cabe a la derecha, a la izquierda
            sx = -1 if izq else 1; lx, ly = cx + sx * (r * .72 + 26), cy - r * .72 - 20
            cv2.line(x, (int(cx + sx * r * .707), int(cy - r * .707)), (int(lx - 6 * sx), int(ly + 26)), (al, al * .8, al * .4), 2, cv2.LINE_AA)
            pon(x, tl, lx - (tw if izq else 0), ly - 24, al)
        else:
            pon(x, texto(lab, A, 64, ORO, 10, ((255, 160, 50), 18, .6)), W / 2, 150, al, 'mt')
def zoom_resalte(x, t):
    for t0, t1, kf, lab in G.RESALTES:
        if t0 - .2 <= t < t1 + .6:
            z = .10 * sm(t0 - .2, t0 + .9, t) * (1 - sm(t1 - .2, t1 + .6, t))
            if z <= 0: return x
            if kf: k = np.array(kf, float); cx = np.interp(t, k[:, 0], k[:, 1]) * W; cy = np.interp(t, k[:, 0], k[:, 2]) * H
            else: cx, cy = W / 2, H / 2
            cx = W / 2 + (cx - W / 2) * .6; cy = H / 2 + (cy - H / 2) * .6; s = 1 + z
            M = np.float32([[s, 0, cx * (1 - s)], [0, s, cy * (1 - s)]])
            x = cv2.warpAffine(x, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
            yy, xx = np.mgrid[0:H:4, 0:W:4]; v = cv2.resize((1 - .35 * z / .1 * np.clip(np.hypot((xx - W / 2) / W, (yy - H / 2) / H) * 1.6 - .3, 0, 1)).astype(np.float32), (W, H))
            return x * v[..., None]
    return x
def especiales(x, t):
    for lab, sub, d in G.ESPECIALES:
        a = frase(sub)['a']
        if a <= t < a + d:
            u = t - a; al = sm(0, .08, u) * (1 - sm(d - .3, d, u)); esc = 1 + .5 * (1 - eo(u / .25))
            col = ROJO if ('NO' in lab or 'INFIERNO' in lab) else (130, 235, 150)
            if 'INFIERNO' in lab: esc *= 1 + .02 * math.sin(u * 40) * math.exp(-u * 2)
            pon(x, texto(lab, A, 170, col, 16, (col, 28, .7), 3), W / 2, H * .40, al, 'mm', esc)
def drama(x, t):
    for sub, d in getattr(G, 'DRAMA', []):
        a = frase(sub)['a']
        if a - .1 <= t < a + d:
            u = t - a; k = sm(-.1, .25, u) * (1 - sm(d - .6, d, u)); pul = .75 + .25 * math.sin(u * 5.5)
            L = x.mean(2, keepdims=True); roj = np.concatenate([L * 1.35, L * .55, L * .25], 2)
            x = x * (1 - .45 * k * pul) + roj * .45 * k * pul
            e = math.exp(-max(u, 0) / .5) * 14 * k
            if e > .5:
                M = np.float32([[1.03, 0, -W * .015 + e * math.sin(u * 63)], [0, 1.03, -H * .015 + e * math.cos(u * 51)]]); x = cv2.warpAffine(x, M, (W, H), borderMode=cv2.BORDER_REFLECT)
            return x
    return x
def gancho(x, t):
    if t >= 6.4: return
    al = sm(.6, 1.2, t) * (1 - sm(5.6, 6.4, t))
    pon(x, texto(G.TITULO_GANCHO[0], A, 170, BL, 16, ((255, 190, 90), 30, .35)), W / 2, 390, al, 'mm')
    pon(x, texto(G.TITULO_GANCHO[1], A, 96, ORO, 12, ((255, 160, 50), 22, .6)), W / 2, 540, al * sm(1.5, 2.1, t), 'mm')
def cta(x, t):
    for c in G.CTAS:
        if isinstance(c[0], float): a, b = c
        else: a, b = frase(c[0])['a'], c[1]
        if not (a <= t < b): continue
        u = t - a; al = sm(0, .3, u) * (1 - sm(b - a - .4, b - a, u)); clic = 1.5
        y = 770; cx = W / 2; up = 0.
        bo = 1 + .18 * math.exp(-u * 5) * math.sin(u * 18) if u < 1.2 else 1.     # entra con rebote
        bw, bh = 430 * bo, 96 * bo
        g = np.zeros((H // 4, W // 4), np.float32); cv2.rectangle(g, (int((cx - bw / 2) / 4), int((y - bh / 2) / 4)), (int((cx + bw / 2) / 4), int((y + bh / 2) / 4)), 1., -1)
        x += cv2.resize(cv2.GaussianBlur(g, (0, 0), 9), (W, H))[..., None] * np.array([1., .25, .2] if u < clic else [1., .8, .4], np.float32) * .55 * al * (.8 + .2 * math.sin(u * 6))
        hecho = u > clic; col = (90, 90, 96) if hecho else (230, 33, 35)
        sc = 1 - .08 * math.exp(-((u - clic) / .08) ** 2)
        caja(x, cx - bw / 2 * sc, y + up - bh / 2 * sc, cx + bw / 2 * sc, y + up + bh / 2 * sc, col, .95 * al, 14)
        if not hecho:   # brillo que barre el botón
            sx = int(cx - bw / 2 + (u % 1.1) / 1.1 * bw * 1.4 - bw * .2); y0b, y1b = int(y - bh / 2 + 4), int(y + bh / 2 - 4)
            for dx in range(-26, 27, 2):
                xx = sx + dx
                if cx - bw / 2 + 10 < xx < cx + bw / 2 - 10: x[y0b:y1b, xx] += .22 * al * (1 - abs(dx) / 26)
        pon(x, texto('SUSCRITO' if hecho else 'SUSCRÍBETE', A, 64, BL, 4), cx + 20, y + up, al, 'mm')
        if hecho and u < clic + 1.2:   # chispas doradas al pulsar
            q = u - clic; r = np.random.default_rng(5)
            for i in range(28):
                an = r.uniform(0, 6.283); v = r.uniform(180, 420); px_ = cx + math.cos(an) * v * q; py_ = y + math.sin(an) * v * q * .6 + 220 * q * q
                cv2.circle(x, (int(px_), int(py_)), int(r.uniform(2, 5)), (al * (1 - q / 1.2), al * .8 * (1 - q / 1.2), al * .35 * (1 - q / 1.2)), -1, cv2.LINE_AA)
        bx, by = int(cx - bw / 2 + 46), int(y + up); rot = math.sin(u * 30) * .4 * math.exp(-(u - clic) * 2) if hecho else 0
        pts = np.array([[-14, 10], [-12, -4], [-8, -12], [0, -15], [8, -12], [12, -4], [14, 10]], np.float32)
        pts = pts @ np.array([[math.cos(rot), math.sin(rot)], [-math.sin(rot), math.cos(rot)]], np.float32) + [bx, by]
        cv2.fillPoly(x, [pts.astype(np.int32)], (al, al, al), cv2.LINE_AA); cv2.circle(x, (bx, by + 14), 4, (al, al, al), -1, cv2.LINE_AA)
        if u < clic + .5:   # el cursor que pulsa
            k = eo(u / clic); mx, my = cx + 300 - 230 * k, y + 160 - 130 * k + up
            m = np.array([[0, 0], [0, 34], [9, 26], [16, 40], [22, 37], [15, 24], [27, 24]], np.float32) + [mx, my]
            cv2.fillPoly(x, [m.astype(np.int32)], (al, al, al), cv2.LINE_AA); cv2.polylines(x, [m.astype(np.int32)], True, (0, 0, 0), 2, cv2.LINE_AA)
def final(x, t):
    if t < G.FINAL: return
    u = t - G.FINAL; al = sm(0, .6, u)
    pon(x, texto(G.FINAL_TXT[0], A, 78, BL, 12), W / 2, 92, al, 'mt')
    pon(x, texto(G.FINAL_TXT[1], N, 46, ORO, 10), W / 2, 190, al * sm(.4, 1.0, u), 'mt')
def salto_regla(x, t):
    for t0, t1, kf, lab in G.RESALTES:
        if kf is None and t0 - .2 <= t < t1 + .3:
            sys.path.insert(0, HERE + '/../../espacio-venus')
            import marte as Ma
            hgt = max(0., Ma.salto(motorT('ma', t))); al = sm(t0 - .2, t0 + .2, t) * (1 - sm(t1, t1 + .3, t))
            X, Y0, Y1 = 1700, 820, 420; cv2.line(x, (X, Y0), (X, Y1), (al * .8,) * 3, 2, cv2.LINE_AA)
            for m in range(4):
                yy = int(Y0 - (Y0 - Y1) * m / 3); cv2.line(x, (X - 12, yy), (X + 12, yy), (al * .8,) * 3, 2, cv2.LINE_AA); pon(x, texto(f'{m} m', CS, 24, BL, 4), X + 22, yy - 14, al)
            yy = int(Y0 - (Y0 - Y1) * min(hgt, 3) / 3); cv2.circle(x, (X, yy), 10, (al, al * .78, al * .36), -1, cv2.LINE_AA)
            pon(x, texto(f'{hgt:.1f} m'.replace('.', ','), A, 56, ORO, 8), X - 26, yy - 30, al, 'rt')

def cuadro(n):
    t = n / FPS; x, nom = placa(n)
    x = zoom_resalte(x, t); x = drama(x, t)
    x = x + np.random.default_rng(n).normal(size=(H // 2, W // 2, 1)).astype(np.float32).repeat(2, 0).repeat(2, 1) * .008
    x = np.clip(x, 0, 1).astype(np.float32)
    gancho(x, t); capitulo(x, t); resaltes(x, t); salto_regla(x, t); tarjetas(x, t); especiales(x, t); marcador(x, t); cta(x, t); final(x, t); subtitulo(x, t); pie(x, t)
    return (np.clip(x, 0, 1) * 255 + .5).astype(np.uint8)

if __name__ == '__main__':
    modo = sys.argv[2]
    if modo == 'prueba':
        os.makedirs(HERE + '/build/prueba', exist_ok=True)
        for s in sys.argv[3:]:
            n = int(round(float(s) * FPS)); cv2.imwrite(f'{HERE}/build/prueba/{V}_{float(s):07.2f}.jpg', cuadro(n)[..., ::-1], [1, 90])
    elif modo == 'video':
        a, b, out = int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                              '-c:v', 'libx264', '-preset', 'fast', '-crf', '12', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
        for n in range(a, b):
            p.stdin.write(cuadro(n).tobytes())
            if n % 240 == 0: print(V, n, flush=True)
        p.stdin.close(); p.wait()
    elif modo == 'audio':
        import sonido_largo; sonido_largo.mezcla(V)
