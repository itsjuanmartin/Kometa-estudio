"""Motor común de la serie con voz (9:16, 1080x1920): fondo de nebulosa, esferas texturizadas (con lava,
atmósfera y anillo de escombros), partículas que brillan, rótulos grandes con relieve, subtítulos palabra a palabra,
tarjetas de foto y acabado (bloom, viñeta, grano). Cada vídeo define sus escenas en su propio guion .py"""
import numpy as np, cv2, os, math, json
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1920, 30
C = os.path.dirname(os.path.abspath(__file__)); FD = C + '/../../../assets/fonts/'
TAU = math.pi * 2
ss = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(np.clip((x - a) / (b - a + 1e-9), 0, 1))
lerp = lambda a, b, u: a + (b - a) * u
def ease(u): u = min(1., max(0., u)); return 1 - (1 - u) ** 3
def pop(u):   # 0 -> 1 con rebote
    u = max(0., u); return 1 + 0.32 * math.exp(-u * 9) * math.cos(u * 18) - math.exp(-u * 30) * 1.0 if u < 1.5 else 1.

# ---------------------------------------------------------------- ruido
def fbm(h, w, seed, oct=6, base=4, wrap=True, pers=.55):
    r = np.random.default_rng(seed); o = np.zeros((h, w), np.float32); a = 1.; s = 0
    for k in range(oct):
        gw = base * 2 ** k + 2; gh = max(3, int(base * 2 ** k * h / w) + 2)
        g = r.random((gh, gw - 2)).astype(np.float32)
        if wrap: o += cv2.resize(np.tile(g, (1, 3)), (w * 3, h), interpolation=cv2.INTER_CUBIC)[:, w:2 * w] * a
        else: o += cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC) * a
        s += a; a *= pers
    o /= s; o = (o - o.min()) / (o.max() - o.min() + 1e-6); return o

# ---------------------------------------------------------------- texturas
@lru_cache(None)
def tex(n):
    p = C + '/' + n
    im = cv2.imread(p, cv2.IMREAD_UNCHANGED)
    if im is None: raise SystemExit('falta ' + p)
    if im.ndim == 3: im = im[..., :3][..., ::-1]
    return np.ascontiguousarray(im.astype(np.float32) / 255)

def polos(n):
    """ensancha el ruido hacia los polos (en equirect los rasgos se estrechan allí): evita el pellizco"""
    h, w = n.shape; o = n.copy()
    for y in range(h):
        c = math.cos((y + .5) / h * math.pi - math.pi / 2); k = int(min(w // 2, 1 / max(c, .02))) | 1
        if k > 1: o[y] = cv2.blur(np.tile(n[y:y + 1], (1, 3)), (k, 1))[0, w:2 * w]
    return (o - o.min()) / (o.max() - o.min() + 1e-6)
@lru_cache(None)
def tex_lava(seed=1, mar=.64, roca=(0.20, 0.10, 0.08)):
    """planeta fundido: corteza oscura con grietas incandescentes y mares de magma (albedo, emisión)"""
    h, w = 1024, 2048
    base = tex('2k_moon.jpg').mean(2); base = cv2.resize(base, (w, h))
    n1, n2, n3 = [polos(fbm(h, w, seed + o, oc, b)) for o, oc, b in ((0, 7, 6), (7, 6, 10), (3, 5, 3))]
    r1 = 1 - np.abs(n1 - .5) * 2; r2 = 1 - np.abs(n2 - .5) * 2
    grieta = np.maximum(ss(.90, .985, r1), ss(.93, .99, r2) * .8)
    marm = ss(mar, mar + .12, n3 + (n1 - .5) * .3)
    alb = (base[..., None] * .9 + .1) * np.array(roca, np.float32) * (1 - grieta[..., None] * .6) * (1 - marm[..., None] * .7)
    g = grieta + cv2.GaussianBlur(grieta, (0, 0), 6) * 1.2 + marm * (.7 + .5 * n2)
    em = np.clip(g, 0, 3)[..., None] * np.array([1.9, .62, .12], np.float32) + (g ** 2)[..., None] * np.array([.5, .45, .2], np.float32) * .35
    return np.ascontiguousarray(alb.astype(np.float32)), np.ascontiguousarray(em.astype(np.float32))

def rotm(yaw, pitch=0., roll=0.):
    cy, sy, cp, sp, cr, sr = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch), math.cos(roll), math.sin(roll)
    Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]); Rx = np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]]); Rz = np.array([[cr, -sr, 0], [sr, cr, 0], [0, 0, 1]])
    return (Rz @ Rx @ Ry).astype(np.float32)

def nrm(v): v = np.array(v, np.float32); return v / np.linalg.norm(v)

def esfera(img, cx, cy, R, alb, rot=None, luz=(-.6, .45, .65), emis=None, emis_k=1., atm=None, amb=.03,
           noche=None, nubes=None, nubes_rot=None, halo=1., recorte=None, sol=(1.0, .97, .92), sombra_k=1.):
    """dibuja una esfera texturizada. alb/emis: equirect float RGB. atm=(rgb, fuerza). recorte: función (x,y)->alpha extra"""
    if R < 1: return
    R = float(R); pad = 1.28 if atm is not None else 1.02
    x0, x1 = int(max(0, cx - R * pad)), int(min(W, cx + R * pad + 1)); y0, y1 = int(max(0, cy - R * pad)), int(min(H, cy + R * pad + 1))
    if x1 <= x0 or y1 <= y0: return
    xs = (np.arange(x0, x1, dtype=np.float32) + .5 - cx) / R; ys = (np.arange(y0, y1, dtype=np.float32) + .5 - cy) / R
    X, Y = np.meshgrid(xs, ys); r2 = X * X + Y * Y; r = np.sqrt(r2)
    inside = r2 < 1.0; Z = np.sqrt(np.clip(1 - r2, 0, 1))
    Lv = nrm(luz); d = X * Lv[0] - Y * Lv[1] + Z * Lv[2]
    a = np.clip((1 - r) * R + .5, 0, 1)
    region = img[y0:y1, x0:x1]
    if inside.any():
        rot = np.eye(3, dtype=np.float32) if rot is None else rot
        N = np.stack([X, -Y, Z], -1) @ rot          # cuerpo = R^T * n  (n @ R)
        lon = np.arctan2(N[..., 0], N[..., 2]); lat = np.arcsin(np.clip(N[..., 1], -1, 1))
        def mapa(T):
            th, tw = T.shape[:2]
            mx = ((lon / TAU + .5) * tw).astype(np.float32) % tw; my = ((.5 - lat / math.pi) * th).astype(np.float32)
            return cv2.remap(T, mx, np.clip(my, 0, th - 1), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
        c = mapa(alb)
        if c.ndim == 2: c = np.repeat(c[..., None], 3, 2)
        dif = np.clip(d * 1.05 + .02, 0, 1) ** .85
        if nubes is not None:
            if nubes_rot is not None:
                N2 = np.stack([X, -Y, Z], -1) @ nubes_rot; lon2 = np.arctan2(N2[..., 0], N2[..., 2]); lat2 = np.arcsin(np.clip(N2[..., 1], -1, 1))
                th, tw = nubes.shape[:2]; cl = cv2.remap(nubes, ((lon2 / TAU + .5) * tw).astype(np.float32) % tw, ((.5 - lat2 / math.pi) * th).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
            else: cl = mapa(nubes)
            cl = cl if cl.ndim == 2 else cl.mean(2)
            c = c * (1 - cl[..., None] * .9) + cl[..., None] * .95
        col = c * (amb + dif[..., None] * np.array(sol, np.float32) * sombra_k + (1 - sombra_k) * .0)
        if noche is not None:
            nl = mapa(noche); nl = nl if nl.ndim == 3 else nl[..., None]
            col += nl * np.array([1.0, .75, .45], np.float32) * (ss(.15, -.25, d))[..., None] * 1.2
        if emis is not None:
            col += mapa(emis) * emis_k * (1 - .35 * dif[..., None])
        if atm is not None:
            ac, ak = np.array(atm[0], np.float32), atm[1]
            fr = (1 - Z) ** 2.2
            col = col * (1 - fr[..., None] * .5 * ak) + ac * (fr * np.clip(d + .35, 0, 1.2) * ak)[..., None]
        al = a * (recorte(X, Y) if recorte else 1.)
        region[:] = region * (1 - al[..., None]) + col * al[..., None]
    if atm is not None and halo > 0:
        ac, ak = np.array(atm[0], np.float32), atm[1]
        out = np.clip(r - 1, 0, None)
        g = np.exp(-out * 9) * (r > .98) * np.clip(d * 0 + (X * Lv[0] - Y * Lv[1]) / np.maximum(r, 1e-3) * .7 + .45, 0, 1) * (1 - inside * .85)
        region += ac * (g * ak * halo * .9)[..., None]

# ---------------------------------------------------------------- fondo de nebulosa
PAL = {'morado': [(.02, .01, .05), (.25, .08, .45), (.55, .20, .70), (.95, .55, .55)],
       'azul': [(.01, .02, .05), (.05, .15, .40), (.20, .45, .85), (.75, .85, 1.0)],
       'fuego': [(.03, .01, .01), (.35, .07, .03), (.85, .30, .06), (1.0, .75, .35)],
       'verde': [(.00, .03, .03), (.02, .20, .18), (.10, .55, .40), (.70, 1.0, .75)],
       'espacio': [(.003, .004, .008), (.015, .022, .04), (.05, .065, .10), (.30, .30, .36)],
       'calido': [(.004, .003, .003), (.04, .025, .02), (.14, .08, .05), (.55, .40, .30)],
       'noche': [(.005, .008, .02), (.03, .05, .12), (.10, .14, .30), (.40, .45, .70)]}
@lru_cache(None)
def cielo(seed=3, ang=.62, banda=1.):
    """cielo estrellado fotográfico: Vía Láctea en diagonal con nubes y polvo, estrellas de colores reales"""
    h, w = 2400, 1400; r = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:h // 2, 0:w // 2].astype(np.float32) * 2
    d = ((xx - w * .5) * math.sin(ang) - (yy - h * .45) * math.cos(ang)) / (w * .32)
    n1 = fbm(h // 2, w // 2, seed + 1, 7, 5, False); n2 = fbm(h // 2, w // 2, seed + 2, 6, 12, False); n3 = fbm(h // 2, w // 2, seed + 3, 6, 3, False)
    band = np.exp(-(d + (n3 - .5) * .9) ** 2 * 1.6) * banda
    clouds = band * (.35 + n1 * .9) ** 2.2
    rift = ss(.55, .8, 1 - np.abs(n2 - .5) * 2) * np.exp(-(d * 1.4) ** 2) * .85
    glow = clouds * (1 - rift)
    ad = np.clip(np.abs(d), 0, 1.5)[..., None]
    glow = cv2.GaussianBlur(glow.astype(np.float32), (0, 0), 3) * .6 + band * .25          # nubes suaves, sin manchas
    col = glow[..., None] * (np.array([.70, .60, .50], np.float32) * np.clip(1 - ad * 1.2, 0, 1) + np.array([.24, .36, .62], np.float32) * np.clip(ad * 1.2, 0, 1)) * .62
    col += np.array([.010, .016, .032], np.float32) + (n3[..., None] * np.array([.012, .020, .040], np.float32)) * (1 + band[..., None])
    col = cv2.resize(col.astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    G = cv2.resize(glow.astype(np.float32), (w, h))
    st = np.zeros((h, w, 3), np.float32)
    TEMP = np.array([[.62, .74, 1.0], [.85, .9, 1.0], [1.0, 1.0, 1.0], [1.0, .93, .78], [1.0, .78, .55], [1.0, .62, .42]], np.float32)
    def pon(n, dens=None, bmax=1.0):
        ys = r.integers(0, h, n * 3); xs = r.integers(0, w, n * 3)
        if dens is not None: keep = r.random(n * 3) < dens[ys, xs]; ys, xs = ys[keep][:n], xs[keep][:n]
        else: ys, xs = ys[:n], xs[:n]
        b = (r.pareto(2.2, len(ys)) * .12 + .03).clip(0, 3) * bmax; c = TEMP[r.choice(6, len(ys), p=[.08, .17, .3, .25, .14, .06])]
        np.add.at(st, (ys, xs), c * b[:, None])
    pon(26000); pon(60000, np.clip(G * 2.2, 0, 1), .7)
    st = cv2.GaussianBlur(st, (0, 0), .65) * 2.6
    col += st
    for _ in range(140):     # estrellas brillantes con halo
        y, x = r.integers(0, h), r.integers(0, w); c = TEMP[r.integers(0, 6)]; b = .6 + r.random() * 1.6
        sz = int(30 + b * 30); y0, y1, x0, x1 = max(0, y - sz), min(h, y + sz), max(0, x - sz), min(w, x + sz)
        gy, gx = np.mgrid[y0:y1, x0:x1].astype(np.float32); rr = np.sqrt((gy - y) ** 2 + (gx - x) ** 2)
        col[y0:y1, x0:x1] += (np.exp(-rr ** 2 / 2.2) * 1.5 + np.exp(-rr / (3 + b * 3)) * .12)[..., None] * c * b
    for _ in range(14):      # difracción en cruz
        y, x = r.integers(80, h - 80), r.integers(80, w - 80); c = TEMP[r.integers(0, 4)]; L = 60 + r.random() * 90
        for dy, dx in ((0, 1), (1, 0)):
            t = np.arange(-L, L); py = (y + t * dy).astype(int).clip(0, h - 1); px = (x + t * dx).astype(int).clip(0, w - 1)
            col[py, px] += c * (np.exp(-np.abs(t) / (L * .35)) * .9)[:, None]
        col[y - 40:y + 40, x - 40:x + 40] += (np.exp(-((np.mgrid[-40:40, -40:40] ** 2).sum(0)) / 18.) * 2)[..., None] * c
    col = cv2.GaussianBlur(col, (0, 0), .5)
    return np.ascontiguousarray(col)

@lru_cache(None)
def nebulosa(pal='morado', seed=3):
    if pal == 'espacio': return cielo(seed)
    if pal == 'calido': return cielo(seed) * np.array([1.08, .98, .9], np.float32)
    h, w = 2400, 1400
    n = fbm(h // 2, w // 2, seed, 7, 3, False); m = fbm(h // 2, w // 2, seed + 11, 6, 2, False); k = fbm(h // 2, w // 2, seed + 5, 6, 6, False)
    v = np.clip((n * .65 + m * .35 - .30) * 1.7, 0, 1) ** 1.6
    P = np.array(PAL[pal], np.float32)
    col = np.zeros((h // 2, w // 2, 3), np.float32)
    for i in range(3): col += ((v >= i / 3) * np.clip(1 - np.abs(v * 3 - i - .5), 0, 1))[..., None] * 0
    xp = np.array([0, .35, .7, 1.]); col = np.stack([np.interp(v, xp, P[:, c]) for c in range(3)], -1).astype(np.float32)
    col *= (.55 + .6 * k[..., None])
    dust = ss(.55, .8, fbm(h // 2, w // 2, seed + 9, 6, 5, False))[..., None]; col *= 1 - dust * .45
    col = cv2.resize(col, (w, h), interpolation=cv2.INTER_CUBIC)
    r = np.random.default_rng(seed); st = np.zeros((h, w), np.float32)
    for _ in range(5200):
        y, x = r.integers(0, h), r.integers(0, w); st[y, x] = r.random() ** 3 * 1.6 + .08
    big = np.zeros_like(st)
    for _ in range(90):
        y, x = r.integers(0, h), r.integers(0, w); big[y, x] = 6 + r.random() * 10
    st = cv2.GaussianBlur(st, (0, 0), .7) * 2.2 + cv2.GaussianBlur(big, (0, 0), 1.2) + cv2.GaussianBlur(big, (0, 0), 6) * .25
    col += st[..., None] * np.array([.95, .95, 1.0], np.float32)
    return np.ascontiguousarray(col)

def fondo(t, pal='espacio', seed=3, zoom=1.0, dx=0., dy=0., deriva=(6, -10), k=1.):
    N = nebulosa(pal, seed); h, w = N.shape[:2]
    s = 1.0 / zoom; cx = w / 2 + dx + deriva[0] * t; cy = h / 2 + dy + deriva[1] * t
    M = np.float32([[s, 0, cx - s * W / 2], [0, s, cy - s * H / 2]])
    out = cv2.warpAffine(N, M, (W, H), flags=cv2.WARP_INVERSE_MAP | cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT) * k
    if ENC['on']:       # cielo para una escena que luego se reduce: se amplía al revés para que encaje
        ENC['last'] = out
        return cv2.warpAffine(out, _enc_M(), (W, H), flags=cv2.WARP_INVERSE_MAP | cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return out

# ---------------------------------------------------------------- partículas y brillos
def glow_pts(img, pts, rad, col, k=1., blur=(1.0, 4.0), lineas=None):
    """pts Nx2 (px), rad N, col N x3 o 3. Dibuja puntos con halo (aditivo). lineas: Nx2 extremo anterior (estela)"""
    if len(pts) == 0: return
    g = np.zeros((H // 2, W // 2, 3), np.float32); col = np.broadcast_to(np.array(col, np.float32), (len(pts), 3))
    for i, (p, rr, cc) in enumerate(zip(pts, np.broadcast_to(rad, len(pts)), col)):
        x, y = p[0] / 2, p[1] / 2
        if not (-50 < x < W / 2 + 50 and -50 < y < H / 2 + 50): continue
        c = tuple(float(v) for v in cc)
        if lineas is not None:
            q = lineas[i]; cv2.line(g, (int(q[0] * 8), int(q[1] * 8)), (int(x * 16), int(y * 16)), c, max(1, int(rr)), cv2.LINE_AA, 4)
        else: cv2.circle(g, (int(x * 16), int(y * 16)), max(1, int(rr * 8)), c, -1, cv2.LINE_AA, 4)
    out = g + cv2.GaussianBlur(g, (0, 0), blur[1]) * 1.4
    if blur[0] > 0: out = cv2.GaussianBlur(out, (0, 0), blur[0])
    img += cv2.resize(out, (W, H), interpolation=cv2.INTER_LINEAR) * k

def destello(img, cx, cy, R, col=(1.3, 1.0, .8), k=1.):
    y0, y1, x0, x1 = int(max(0, cy - R * 3)), int(min(H, cy + R * 3)), int(max(0, cx - R * 3)), int(min(W, cx + R * 3))
    if y1 <= y0 or x1 <= x0: return
    ys, xs = np.mgrid[y0:y1, x0:x1].astype(np.float32); d = np.sqrt((xs - cx) ** 2 + (ys - cy) ** 2) / max(R, 1)
    g = np.exp(-d * d * 2.5) * 1.6 + np.exp(-d * 1.4) * .5
    ray = np.exp(-np.abs(ys - cy) / max(R * .05, 1)) * np.exp(-np.abs(xs - cx) / (R * 2.5)) * .9
    img[y0:y1, x0:x1] += (g + ray)[..., None] * np.array(col, np.float32) * k

def onda(img, cx, cy, R, ancho, col=(1.4, .9, .5), k=1., aspecto=1.):
    y0, y1, x0, x1 = int(max(0, cy - R * 1.3 - 20)), int(min(H, cy + R * 1.3 + 20)), int(max(0, cx - R * 1.3 - 20)), int(min(W, cx + R * 1.3 + 20))
    if y1 <= y0 or x1 <= x0: return
    ys, xs = np.mgrid[y0:y1, x0:x1].astype(np.float32); d = np.sqrt((xs - cx) ** 2 + ((ys - cy) / aspecto) ** 2)
    g = np.exp(-((d - R) / max(ancho, 1)) ** 2)
    img[y0:y1, x0:x1] += g[..., None] * np.array(col, np.float32) * k

def disco(img, cx, cy, R, col, k=1., suave=1.5):
    y0, y1, x0, x1 = int(max(0, cy - R - 4)), int(min(H, cy + R + 4)), int(max(0, cx - R - 4)), int(min(W, cx + R + 4))
    if y1 <= y0 or x1 <= x0: return
    ys, xs = np.mgrid[y0:y1, x0:x1].astype(np.float32); d = np.sqrt((xs - cx) ** 2 + (ys - cy) ** 2)
    a = np.clip((R - d) / suave + .5, 0, 1)[..., None] * k
    img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - a) + np.array(col, np.float32) * a

# ---------------------------------------------------------------- texto
@lru_cache(64)
def fuente(n, s): return ImageFont.truetype(FD + n, s)
F_BIG = 'Nunito-Black.ttf'; F_SUB = 'Nunito-Black.ttf'

SEG_X, SEG_Y0, SEG_Y1 = 500, 290, 1400   # centro horizontal seguro y franja vertical (evita botones laterales y textos de la app)
@lru_cache(128)
def rotulo(txt, size=150, c1=(255, 255, 255), c2=(255, 200, 90), borde=(20, 10, 40), fuente_n=F_BIG, ancho_max=800):
    """RGBA float (H,W,4) de un rótulo grande con degradado, relieve, borde y halo"""
    lines = txt.split('\n'); s = size
    while True:
        f = fuente(fuente_n, s); ws = [f.getbbox(l)[2] - f.getbbox(l)[0] for l in lines]
        if max(ws) <= ancho_max or s < 40: break
        s = int(s * .93)
    asc, desc = f.getmetrics(); lh = int((asc + desc) * .92); pad = int(s * .35)
    w = max(ws) + pad * 2; h = lh * len(lines) + pad * 2 + int(s * .12)
    m = Image.new('L', (w, h)); dm = ImageDraw.Draw(m)
    st = Image.new('L', (w, h)); ds = ImageDraw.Draw(st)
    sw = max(4, s // 14)
    for i, l in enumerate(lines):
        x = (w - ws[i]) / 2 - f.getbbox(l)[0]; y = pad + i * lh
        dm.text((x, y), l, font=f, fill=255)
        ds.text((x, y), l, font=f, fill=255, stroke_width=sw, stroke_fill=255)
    M = np.asarray(m, np.float32) / 255; S = np.asarray(st, np.float32) / 255
    ext = int(s * .07); E = np.zeros_like(S)
    for k in range(1, ext + 1): E = np.maximum(E, np.roll(S, k, 0))
    yy = np.linspace(0, 1, h, dtype=np.float32)[:, None]
    # degradado por línea (arriba claro -> abajo color)
    g = np.zeros((h, w), np.float32)
    for i in range(len(lines)):
        a0, a1 = (pad + i * lh + s * .12) / h, (pad + i * lh + s * .95) / h
        g = np.where((yy >= a0 - .02) & (yy <= a1 + .2), np.clip((yy - a0) / (a1 - a0), 0, 1), g)
    c1 = np.array(c1, np.float32) / 255; c2 = np.array(c2, np.float32) / 255; b = np.array(borde, np.float32) / 255
    fill = c1 * (1 - g[..., None]) + c2 * g[..., None]
    shine = np.clip(1 - g * 3, 0, 1)[..., None] * .25
    rgb = np.zeros((h, w, 3), np.float32); al = np.zeros((h, w), np.float32)
    halo = cv2.GaussianBlur(np.maximum(S, E), (0, 0), s * .12)
    rgb += c2 * halo[..., None] * .0; al = np.maximum(al, halo * .55)
    rgb = rgb * 0 + b * .6
    ext_col = b * .55 + c2 * .25
    rgb = np.where(E[..., None] > 0, ext_col, rgb); al = np.maximum(al, E)
    rgb = np.where(S[..., None] > 0, rgb * (1 - S[..., None]) + b * S[..., None], rgb); al = np.maximum(al, S)
    rgb = rgb * (1 - M[..., None]) + (fill + shine) * M[..., None]
    return np.dstack([rgb, al]).astype(np.float32)

def pega(img, rgba, cx, cy, esc=1., alpha=1., rot=0.):
    if alpha <= 0.01 or esc <= 0.02: return
    h, w = rgba.shape[:2]
    if abs(esc - 1) > .01 or rot:
        M = cv2.getRotationMatrix2D((w / 2, h / 2), rot, esc); nw, nh = int(w * esc * 1.1 + 4), int(h * esc * 1.1 + 4)
        M[0, 2] += nw / 2 - w / 2; M[1, 2] += nh / 2 - h / 2
        rgba = cv2.warpAffine(rgba, M, (nw, nh), flags=cv2.INTER_LINEAR); h, w = nh, nw
    x0, y0 = int(cx - w / 2), int(cy - h / 2)
    a0, b0 = max(0, -x0), max(0, -y0); a1, b1 = min(w, W - x0), min(h, H - y0)
    if a1 <= a0 or b1 <= b0: return
    p = rgba[b0:b1, a0:a1]; a = p[..., 3:4] * alpha
    reg = img[y0 + b0:y0 + b1, x0 + a0:x0 + a1]; reg[:] = reg * (1 - a) + p[..., :3] * a

def rotulo_anim(img, txt, cx, cy, t, t0, t1, size=150, c2=(255, 200, 90), c1=(255, 255, 255), flota=True):
    """aparece con rebote en t0 y se va en t1"""
    if t < t0 - .01 or t > t1 + .25: return
    u = t - t0; e = pop(u * 1.0) if u < 1.5 else 1.
    sal = ss(t1, t1 + .22, t); esc = e * (1 + sal * .25); al = min(1, u / .08) * (1 - sal)
    dy = math.sin(t * 2.2) * 6 if flota else 0
    r = rotulo(txt, size, c1, c2); h = r.shape[0]
    if cx == 540: cx = SEG_X
    cy = min(cy, SEG_Y1 - h / 2 + 10)
    pega(img, r, cx, cy + dy - sal * 30, esc, al)

# ---------------------------------------------------------------- subtítulos
def grupos(W_, maxw=4, maxc=24):
    """agrupa palabras (dicts w,a,b) en bloques cortos que se muestran juntos"""
    G = []; cur = []
    for k, w in enumerate(W_):
        cur.append(w); txt = ' '.join(x['w'] for x in cur)
        fin = w['w'][-1] in '.,?!:;…' or len(cur) >= maxw or len(txt) >= maxc
        gap = k + 1 < len(W_) and W_[k + 1]['a'] - w['b'] > .35
        if fin or gap or k == len(W_) - 1: G.append(cur); cur = []
    return G

def subtitulo(img, G, t, y=330, size=60, hl=(255, 205, 70)):
    g = None
    for i, gr in enumerate(G):
        a = gr[0]['a'] - .08; b = (G[i + 1][0]['a'] - .08) if i + 1 < len(G) else gr[-1]['b'] + .6
        b = min(b, gr[-1]['b'] + .9)
        if a <= t < b: g = gr; break
    if g is None: return
    f = fuente(F_SUB, size); sp = size * .28
    ws = [w['w'] for w in g]; widths = [f.getbbox(x)[2] - f.getbbox(x)[0] for x in ws]
    tot = sum(widths) + sp * (len(ws) - 1)
    lines = [list(range(len(ws)))]
    if tot > 800:
        acc = 0; cut = len(ws)
        for i, wd in enumerate(widths):
            acc += wd + sp
            if acc > tot / 2: cut = max(1, i + (acc - wd / 2 < tot / 2)); break
        lines = [list(range(cut)), list(range(cut, len(ws)))]
    hh = int(size * 1.25) * len(lines) + 30
    im = Image.new('RGBA', (W, hh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for li, L in enumerate(lines):
        lw = sum(widths[i] for i in L) + sp * (len(L) - 1); x = (W - lw) / 2 - (540 - SEG_X); yy = 10 + li * int(size * 1.25)
        for i in L:
            act = g[i]['a'] - .04 <= t
            cur = act and (t < g[i]['b'] + .05 or i == len(g) - 1 and t < g[i]['b'] + .3)
            col = hl + (255,) if cur else ((255, 255, 255, 255) if act else (255, 255, 255, 150))
            d.text((x - f.getbbox(ws[i])[0], yy), ws[i], font=f, fill=col, stroke_width=max(3, size // 12), stroke_fill=(10, 6, 25, 255))
            x += widths[i] + sp
    a = np.asarray(im, np.float32) / 255
    sh = cv2.GaussianBlur(a[..., 3], (0, 0), 8) * .55
    reg = img[y:y + hh]; reg *= (1 - sh[..., None]); reg[:] = reg * (1 - a[..., 3:4]) + a[..., :3] * a[..., 3:4]

def pie(img, txt='Video creado con KometaSym.com'):
    a = pie_cache(txt) * .42; reg = img[1412:1462]; reg[:] = reg * (1 - a[..., None]) + a[..., None] * .95
@lru_cache(4)
def pie_cache(txt):
    im = Image.new('L', (W, 50)); ImageDraw.Draw(im).text((SEG_X, 25), txt, font=fuente('Nunito-Black.ttf', 25), fill=255, anchor='mm')
    return np.asarray(im, np.float32) / 255

# ---------------------------------------------------------------- foto en tarjeta
@lru_cache(16)
def foto(n, crop=None):
    im = cv2.imread(C + '/fotos/' + n)[..., ::-1].astype(np.float32) / 255
    if crop: h, w = im.shape[:2]; im = im[int(crop[1] * h):int(crop[3] * h), int(crop[0] * w):int(crop[2] * w)]
    return np.ascontiguousarray(im)

def tarjeta(img, n, cx, cy, tw, th, u, crop=None, zoom=(1.0, 1.15), borde=(1.0, .8, .4), alpha=1., radio=40, rot=0.):
    """foto con Ken Burns dentro de una tarjeta redondeada con borde que brilla. u: 0..1 progreso"""
    F = foto(n, crop); fh, fw = F.shape[:2]; z = lerp(zoom[0], zoom[1], u)
    s = max(tw / fw, th / fh) * z; cw, ch = tw / s, th / s
    x0 = (fw - cw) / 2 + (fw - cw) * .1 * (u - .5); y0 = (fh - ch) / 2
    M = np.float32([[s, 0, -x0 * s], [0, s, -y0 * s]])
    card = cv2.warpAffine(F, M, (int(tw), int(th)), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    m = np.zeros((int(th), int(tw)), np.float32); cv2.rectangle(m, (radio, 0), (int(tw) - radio, int(th)), 1, -1); cv2.rectangle(m, (0, radio), (int(tw), int(th) - radio), 1, -1)
    for px, py in ((radio, radio), (int(tw) - radio, radio), (radio, int(th) - radio), (int(tw) - radio, int(th) - radio)): cv2.circle(m, (px, py), radio, 1, -1, cv2.LINE_AA)
    m = cv2.GaussianBlur(m, (3, 3), 0)
    ed = np.clip(cv2.dilate(m, np.ones((15, 15))) - m, 0, 1); glow = cv2.GaussianBlur(cv2.dilate(m, np.ones((9, 9))), (0, 0), 22)
    pad = 60; Hh, Ww = int(th) + pad * 2, int(tw) + pad * 2
    rgba = np.zeros((Hh, Ww, 4), np.float32)
    G = np.zeros((Hh, Ww), np.float32); G[pad:-pad, pad:-pad] = glow; rgba[..., :3] = np.array(borde, np.float32); rgba[..., 3] = np.clip(G * .9, 0, 1)
    sl = (slice(pad, pad + int(th)), slice(pad, pad + int(tw)))
    vig = card * (1 - .25 * ((np.linspace(-1, 1, int(tw))[None] ** 2 + np.linspace(-1, 1, int(th))[:, None] ** 2) / 2)[..., None])
    inner = rgba[sl]; mm = m[..., None]; inner[..., :3] = inner[..., :3] * (1 - mm) + vig * mm; inner[..., 3] = np.maximum(inner[..., 3], m)
    e3 = ed[..., None]; inner[..., :3] = inner[..., :3] * (1 - e3) + np.array(borde, np.float32) * 1.2 * e3; inner[..., 3] = np.maximum(inner[..., 3], ed)
    pega(img, rgba, cx, cy, 1., alpha, rot)

# ---------------------------------------------------------------- acabado
def acabado(img, t, bloom=.5, vig=.55):
    b = np.clip(img - .75, 0, None); small = cv2.resize(b, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    bl = cv2.GaussianBlur(small, (0, 0), 6) + cv2.GaussianBlur(small, (0, 0), 20) * .8
    img += cv2.resize(bl, (W, H)) * bloom
    img[:] = np.where(img < .8, img, .8 + .2 * (1 - np.exp(-(img - .8) / .2)))   # rodilla suave: nada quemado
    v = vig_mask(); img *= (1 - vig * v)[..., None]
    img *= CALIDO; img += CALIDO_SOMBRA
    return np.clip(img, 0, 1)
CALIDO = np.array([1.035, 1.0, .95], np.float32); CALIDO_SOMBRA = np.array([.010, .006, .0], np.float32)
def grano(img, t, grano=.018, seed=0):
    if grano: img += (np.random.default_rng(int(t * 1000) + seed).standard_normal((H // 2, W // 2, 1)).astype(np.float32).repeat(2, 0).repeat(2, 1)) * grano
    return np.clip(img, 0, 1)
@lru_cache(1)
def vig_mask():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32); return np.clip(((x / W - .5) ** 2 * 1.6 + (y / H - .5) ** 2 * 1.0) * 1.6, 0, 1) ** 1.3

def latigo(img, k, ang=0.):
    """desenfoque de movimiento para cortes rápidos (k 0..1)"""
    if k <= .02: return img
    n = int(3 + k * 70) | 1; ker = np.zeros((n, n), np.float32); ker[n // 2, :] = 1 / n
    if ang: ker = cv2.warpAffine(ker, cv2.getRotationMatrix2D((n / 2, n / 2), ang, 1), (n, n))
    sm = cv2.resize(img, (W // 2, H // 2)); sm = cv2.filter2D(sm, -1, ker / max(ker.sum(), 1e-6))
    return img * (1 - k) + cv2.resize(sm, (W, H)) * k

# ---------------------------------------------------------------- tiempos de la voz
class Voz:
    def __init__(self, path, fix=None):
        W_ = json.load(open(path)); out = []
        for w in W_:
            if out and (w['w'].startswith('.') and w['w'][1:].replace('.', '').isdigit()):
                out[-1] = dict(w=out[-1]['w'] + w['w'], a=out[-1]['a'], b=w['b']); continue
            out.append(dict(w))
        for w in out:
            for a, b in (fix or {}).items():
                if w['w'].strip('¿?¡!.,;:').lower() == a.lower(): w['w'] = w['w'].replace(w['w'].strip('¿?¡!.,;:'), b)
        self.w = out; self.G = grupos(out)
        self.plain = [w['w'].strip('¿?¡!.,;:…').lower() for w in out]
    def t(self, frase, desde=0., fin=False):
        """instante en que empieza (o acaba) la frase (busca a partir de 'desde' segundos)"""
        q = [x.lower() for x in frase.split()]
        for i in range(len(self.plain) - len(q) + 1):
            if self.w[i]['a'] >= desde - .01 and self.plain[i:i + len(q)] == q:
                return self.w[i + len(q) - 1]['b'] if fin else self.w[i]['a']
        raise KeyError(frase)

# ---------------------------------------------------------------- foto a pantalla completa (referencia real)
def foto_full(img, n, u, zoom=(1.04, 1.18), pan=(0., 0.), foco=(.5, .5), k=1., oscurece=.55):
    """llena la pantalla con la foto (recorte 9:16 centrado en 'foco'), Ken Burns lento y degradado abajo para el rótulo"""
    F = foto(n); fh, fw = F.shape[:2]; z = lerp(zoom[0], zoom[1], ease(u) * .5 + u * .5)
    s = max(W / fw, H / fh) * z; cw, ch = W / s, H / s
    x0 = np.clip(foco[0] * fw - cw / 2 + pan[0] * fw * u, 0, max(0, fw - cw)); y0 = np.clip(foco[1] * fh - ch / 2 + pan[1] * fh * u, 0, max(0, fh - ch))
    Mx = np.float32([[s, 0, -x0 * s], [0, s, -y0 * s]])
    ph = cv2.warpAffine(F, Mx, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    y = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    ph = ph * (1 - oscurece * ss(.55, 1., y)) * (1 - .35 * ss(.25, 0, y))
    if ENC['on']:       # la foto llena la pantalla también después de reducir la escena
        full = (ENC['last'] if ENC['last'] is not None else img) * (1 - k) + ph * k; ENC['last'] = full
        ph = cv2.warpAffine(ph, _enc_M(), (W, H), flags=cv2.WARP_INVERSE_MAP | cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    img[:] = img * (1 - k) + ph * k

def etiqueta(img, txt, k=1.):
    if k <= 0: return
    if ENC['on']: ENC.setdefault('etq', []).append((txt, k)); return
    a = etq(txt); pega(img, a, 70 + a.shape[1] / 2, 505, 1., k * .9)
@lru_cache(16)
def etq(txt):
    f = fuente('Nunito-Black.ttf', 26); w = f.getbbox(txt)[2] + 40
    im = Image.new('RGBA', (w, 50)); d = ImageDraw.Draw(im); d.rounded_rectangle((0, 4, w - 1, 46), 21, fill=(0, 0, 0, 140), outline=(255, 255, 255, 90), width=2)
    d.text((20, 25), txt, font=f, fill=(255, 255, 255, 230), anchor='lm'); return np.asarray(im, np.float32) / 255


# ---------------------------------------------------------------- encuadre seguro (Reels/Shorts/TikTok)
ENC_S, ENC_C = .86, (505, 830)      # la escena se reduce y sube: lo importante queda entre los botones y los textos de la app
def enc_y(y): return ENC_C[1] + ENC_S * (y - 1000)
@lru_cache(1)
def _enc_mask():
    m = np.ones((H, W), np.float32); m = cv2.warpAffine(m, _enc_M(), (W, H)); m = cv2.erode(m, np.ones((121, 121), np.uint8))
    return cv2.GaussianBlur(m, (0, 0), 38)[..., None]       # borde muy suave: el brillo de la escena se funde con el cielo, sin recuadro
def _enc_M(): return np.float32([[ENC_S, 0, ENC_C[0] - ENC_S * 540], [0, ENC_S, ENC_C[1] - ENC_S * 1000]])
ENC = {'on': False, 'last': None}
def encuadre(img, relleno=None):
    """reduce la escena hacia la zona segura; el cielo de la escena se pintó ya «pre-ampliado» (ver fondo),
    así que al reducir coincide exactamente con el cielo de relleno: sin costuras"""
    w = cv2.warpAffine(img, _enc_M(), (W, H), flags=cv2.INTER_AREA)
    fill = ENC['last'] if relleno is None else relleno
    if fill is None:
        for txt, k in ENC.pop('etq', []): etiqueta(w, txt, k)
        return w
    m = _enc_mask(); out = w * m + fill * (1 - m)
    for txt, k in ENC.pop('etq', []): etiqueta(out, txt, k)
    return out
def atenua(img, f):
    img *= f
    if ENC['on'] and ENC['last'] is not None: ENC['last'] = ENC['last'] * f

# Rótulos grandes: sutiles y solo para lo clave (cifras y llamadas a comentar). Regla para todas las ediciones.
CTA_CLAVE = {'COMENTA', '¿QUÉ EXPLORAMOS?', '¿ESTAMOS\nSOLOS?', '¿Y LA TIERRA?'}
def es_clave(txt): return any(ch.isdigit() for ch in txt) or '×' in txt or txt in CTA_CLAVE
def rotulo_clave(img, txt, t, a, b, s, c2):
    if es_clave(txt): rotulo_anim(img, txt, 540, 1335, t, a, b, int(s * .55), c2, flota=False)
