"""Si saltas a Marte, ¿llegas vivo al suelo? — reel 9:16, 56 s, sin voz (v3: pasa el Perseverance y el cielo sin corte).
Gancho en órbita con la respiración del casco (más baja), Marte visto desde fuera, entrada con plasma, descenso,
peso al 38 %, salto, atardecer azul y mirada al cielo (la Tierra). Un dato claro por rótulo.
python3 marte5.py prueba T [T …]          -> build/m5_T.jpg
python3 marte5.py render ini fin paso resto -> build/m5/NNNN.jpg
python3 marte5.py audio                   -> build/marte5.wav
python3 marte5.py montaje                 -> out/YSTT_Marte_v6.mp4"""
import os, sys, math, subprocess, numpy as np, cv2
os.environ.setdefault('RH', '1280'); os.environ.setdefault('ASPECTO', '0.5625')
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from functools import lru_cache
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0, HERE)
import marte_short as MS
W, H, FPS, DUR = 1080, 1920, 24, 56.0
FD = HERE + '/../../assets/fonts/'
Fo = lru_cache(None)(lambda n, s: ImageFont.truetype(FD + n + '.ttf', s))
def sm(a, b, x): x = min(1, max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x)
def eo(k): k = min(1, max(0, k)); return 1 - (1 - k) ** 3
ENTRA, BAJA, TOQUE, ATARD, SUBE = 12.0, 19.0, 24.0, 38.0, 46.0
F1, F2 = 13.0, 14.2     # globo → foto de Jezero
S1, S2 = 18.5, 19.4     # foto → suelo
ROV0, ROV1 = 24.6, 28.2           # el rover pasa por delante

# ---------------- Marte desde fuera (motor de globos de los largos, en vertical)
_GL = None
def gl():
    global _GL
    if _GL is None:
        d = HERE + '/../video-largo/largo'; sys.path.insert(0, d); cw = os.getcwd(); import mundos as M; os.chdir(cw)
        M.RW, M.RH = W, H; _GL = M
    return _GL
@lru_cache(1)
def fondo():
    c = np.zeros((H, W, 3), np.float32); r = np.random.default_rng(5)
    for n, hi, sz in ((5000, .25, 1), (900, .55, 1), (160, 1.0, 2), (25, 1.6, 3)):
        for x, y, v in zip(r.integers(0, W, n), r.integers(0, H, n), r.uniform(.3, 1, n)):
            t = r.random(); col = (v * hi, v * hi * .95, v * hi * (.85 + .3 * t)); cv2.circle(c, (int(x), int(y)), sz - 1, col, -1, cv2.LINE_AA)
    return c + cv2.GaussianBlur(c, (0, 0), 2) * .6
def dist(T):   # radios de Marte desde el centro
    if T < 4.2: return 3.3 - .35 * T / 4.2
    if T > 14.0: return math.exp(math.log(1.045) + (math.log(1.022) - math.log(1.045)) * min(1, (T - 14) / 1.4))
    k = sm(4.2, 14.0, T) ** 1.5; return math.exp(math.log(2.95) * (1 - k) + math.log(1.045) * k)
def globo(T):
    M = gl(); d = dist(T); az = .3 + .05 * T / ENTRA; el = .12
    p = np.array([d * math.cos(el) * math.cos(az), d * math.cos(el) * math.sin(az), d * math.sin(el)])
    q = sm(9, 14, T); ph = p / np.linalg.norm(p); zt = np.array([0., 0., 1.]); tn = zt - ph * (ph @ zt); tn /= np.linalg.norm(tn)
    fin = -ph * math.sin(math.radians(50)) + tn * math.cos(math.radians(50)); fw = -ph * (1 - q) + fin * q; fw /= np.linalg.norm(fw)
    up = zt + 2.2 * ph * q                                   # el horizonte queda arriba, como al caer de verdad
    c = M.cam(p, p + fw, up=tuple(up / np.linalg.norm(up)), fov=46 + 14 * q, roll=.04 * math.sin(T * .7))
    sol = (math.cos(az + 1.0), math.sin(az + 1.0), .40)
    im = M.globo(c, 'mars', eje=(0, -.42, .9), giro=.9 + T * .004, sol=sol, atm=(.30, .17, .10), noche=.10, base=fondo().copy(), estrellas=0.)
    im = M.tono(im, 1.35)
    L = im.mean(2, keepdims=True); im = L + (im - L) * .78                       # caramelo, no naranja chillón
    return im * np.array([1.0, .97, .93], np.float32)

# ---------------- descenso sobre una foto real (NASA/JPL-Caltech/Univ. of Arizona, PIA24331: el lugar donde aterrizó el Perseverance en Jezero)
@lru_cache(1)
def jezero():
    g = cv2.imread(HERE + '/assets_marte/jezero_gris.png', -1).astype(np.float32) / 65535
    g = (g - g.mean()) / (g.std() + 1e-6) * .16 + .5; g = np.clip(g, 0, 1)
    lut = np.array([[.20, .11, .07], [.46, .29, .18], [.70, .48, .32], [.88, .70, .52], [1.0, .86, .70]], np.float32)
    idx = g * 4; i0 = np.clip(idx.astype(int), 0, 3); fr = (idx - i0)[..., None]
    return lut[i0] * (1 - fr) + lut[i0 + 1] * fr
def foto(T):
    F = jezero(); fh, fw_ = F.shape[:2]; u = min(1, max(0, (T - F1) / (S2 - F1)))
    z = math.exp(math.log(1.0) * (1 - u) + math.log(3.4) * u); s0 = H / fh * 1.05 * z
    cx, cy = 945 + 60 * u, 517 - 40 * u; ang = math.radians(8 - 10 * u)
    M_ = cv2.getRotationMatrix2D((cx, cy), math.degrees(ang), s0); M_[0, 2] += W / 2 - cx; M_[1, 2] += H * .58 - cy
    im = cv2.warpAffine(F, M_, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    src = np.float32([[0, 0], [W, 0], [W, H], [0, H]]); k = .30 * (1 - .4 * u); dst = np.float32([[W * k, -H * .05], [W * (1 - k), -H * .05], [W * 1.12, H], [-W * .12, H]])
    im = cv2.warpPerspective(im, cv2.getPerspectiveTransform(src, dst), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)   # vista oblicua
    y = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    neb = np.clip(1 - y / .55, 0, 1) ** 1.6 * (.75 - .35 * u)                                                                        # bruma hacia el horizonte
    im = im * (1 - neb) + np.array([.80, .62, .48], np.float32) * neb
    return im * (1 + .04 * math.sin(T * 13))
# ---------------- Fobos pasa por delante
def fobos(x, T):
    k = (T - 8.2) / 4.0
    if not 0 <= k <= 1: return x
    fx, fy, fr = 1260 - k * 1520, 640 + k * 380, 130 + 70 * k
    n = int(fr * 1.4); yy, xx = np.mgrid[-n:n, -n:n].astype(np.float32); a = np.arctan2(yy, xx)
    rr = fr * (1 + .13 * np.sin(2 * a + .5) + .06 * np.sin(5 * a + 1)); dsk = np.clip((rr - np.hypot(xx, yy)) / 2, 0, 1)
    luz = np.clip((xx * .75 - yy * .45) / fr + .25, 0, 1) ** 1.1
    tx = cv2.resize(MS.luna_tex(), (2 * n, 2 * n))
    col = np.array([.55, .47, .40], np.float32) * 2.1 * (luz * tx)[..., None]
    x0, y0 = int(fx - n), int(fy - n); X0, Y0 = max(0, x0), max(0, y0); X1, Y1 = min(W, x0 + 2 * n), min(H, y0 + 2 * n)
    if X1 <= X0 or Y1 <= Y0: return x
    sl = x[Y0:Y1, X0:X1]; d = dsk[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0, None]; c = col[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]
    sl[:] = sl * (1 - d) + c * d; return x

# ---------------- entrada: plasma alrededor (rayas que vienen hacia ti)
@lru_cache(1)
def rayas():
    r = np.random.default_rng(9); p = r.random((720, 1024)).astype(np.float32) ** 6
    return cv2.GaussianBlur(p, (0, 0), sigmaX=40, sigmaY=.8)   # filas = ángulo, columnas = radio: rayas largas
def plasma(x, T):
    k = sm(ENTRA + .2, ENTRA + 1.6, T) * (1 - sm(16.4, 17.6, T))
    if k <= 0: return x
    p = np.roll(rayas(), int(T * 900) % 1024, 1); p = np.tile(p, (1, 2))[:, :1024]
    c = (540, 1000); R = 1200
    car = cv2.warpPolar(p, (W, H), c, R, cv2.WARP_POLAR_LINEAR | cv2.WARP_INVERSE_MAP)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); rr = np.hypot(xx - c[0], yy - c[1]) / 900
    m = (car * 2.6 * np.clip(rr - .30, 0, 1) ** 1.6 + np.clip(rr - .62, 0, 1) ** 2 * 1.0)[..., None]
    cal = np.array([1.6, .75, .30], np.float32); x = x * (1 - .15 * k) + m * cal * k * .8
    s = int(10 * k * math.sin(T * 61)), int(8 * k * math.sin(T * 47 + 1))       # temblor
    return np.roll(np.roll(x, s[0], 1), s[1], 0)

# ---------------- suelo (motor de Marte) sin marco ni oscurecer
def mcont(T):     # la cámara de la mañana, continua (también durante el fundido al atardecer)
    if T < TOQUE: return 3.5 + (T - BAJA) * .9                # 3,5..8: últimos 300 m y toca suelo
    if T < 29.0: return 8 + (T - TOQUE) * .4                  # pasan los rovers
    return T - 19 if T < 36 else 17 + (T - 36) * .55          # peso y salto (14 → T=33), la cámara sigue moviéndose
def mtarde(T):
    if T < SUBE: return 30 + (T - ATARD) * 6.5 / 8            # 30..36,5: atardecer azul
    return 36.5 + 4.5 * sm(SUBE, SUBE + 4.5, T)               # y la cámara sube al cielo, sin corte
def mt(T): return mcont(T) if T < ATARD else mtarde(T)
def suelo(T, m=None):
    import marte as MA
    if not hasattr(MA.escena, 'vis'):
        h = int(os.environ['RH']); w = int(h * .5625) // 2 * 2; yy, xx = np.mgrid[0:h, 0:w]
        MA.escena.vis = np.ones((h, w, 1), np.float32); MA.escena.vg = (1 - .18 * np.clip(np.hypot((xx - w / 2) / w * 1.1, (yy - h / 2) / h) * 1.45 - .35, 0, 1) ** 1.5)[..., None].astype(np.float32)
    m = mt(T) if m is None else m; x = MA.escena(m)
    ta = sm(20, 34, min(m, 34)); lum = x.mean(2, keepdims=True); sat = x.max(2, keepdims=True) - x.min(2, keepdims=True)
    msk = np.clip((lum - .55) / .35, 0, 1) * np.clip(1 - sat / .25, 0, 1)
    hh, ww = x.shape[:2]; yy, xx = np.mgrid[0:hh, 0:ww]; d = np.hypot((xx - ww * .5) / ww, (yy - hh * .56) / hh)[..., None]
    azul = np.exp(-(d / .22) ** 2).astype(np.float32)
    cara = np.array([.93, .74, .55], np.float32) * (1 - ta) + np.array([.42, .30, .26], np.float32) * ta
    tgt = cara * lum * (1 - azul * ta) + np.array([.62, .82, 1.05], np.float32) * lum * azul * ta
    x = x * (1 - msk * .75) + tgt * msk * .75
    x = cv2.resize(x, (W, H), interpolation=cv2.INTER_LANCZOS4); x = x + (x - cv2.GaussianBlur(x, (0, 0), 1.6)) * .3
    return x * (1 + math.exp(-((m - 8.0) / .12) ** 2) * .25)

def cielo(T):
    c = MS.cielo_base().copy(); u = T - SUBE
    fx, fy, fr = 830 - u * 7, 860, 66; yy, xx = np.mgrid[-90:90, -90:90].astype(np.float32); a = np.arctan2(yy, xx)
    rr = fr * (1 + .12 * np.sin(2 * a + .5) + .06 * np.sin(5 * a)); dsk = np.clip((rr - np.hypot(xx, yy)) / 1.5, 0, 1)
    luz = np.clip((xx * .8 - yy * .3) / fr + .35, 0, 1) ** 1.2
    col = np.array([.62, .55, .48], np.float32) * 1.6 * (luz * MS.luna_tex())[..., None]; y0, x0 = int(fy - 90), int(fx - 90)
    sl = c[y0:y0 + 180, x0:x0 + 180]; sl[:] = sl * (1 - dsk[..., None]) + col * dsk[..., None]
    ex, ey = 400, 1050
    for (x, y_, rad, v, cc) in ((ex, ey, 7, 2.4, (.55, .75, 1.2)), (ex + 26, ey - 10, 3, .9, (.9, .9, .9))):
        g = np.zeros((H, W, 3), np.float32); cv2.circle(g, (x, y_), rad, cc, -1, cv2.LINE_AA); c += g * v + cv2.GaussianBlur(g, (0, 0), 14) * v * 3
    if T > 42.4:
        k = sm(42.4, 42.9, T); cv2.circle(c, (ex, ey), int(60 + 8 * math.sin(T * 4)), (.5 * k, .8 * k, 1.1 * k), 3, cv2.LINE_AA)
        im = Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(im)
        d.text((ex, ey + 100), 'LA TIERRA', font=Fo('Nunito-Black', 40), fill=(150, 205, 255), anchor='ms'); d.text((fx, fy + 125), 'FOBOS', font=Fo('Nunito-Black', 36), fill=(220, 200, 180), anchor='ms')
        c = np.asarray(im).astype(np.float32) / 255
    return c

RSEQ = os.environ.get('RSEQ', '/tmp/claude-0/s/074450258894/scratchpad/rover3d/seq2')
RMETA = {}
def rover(x, T):
    """dos rovers de la NASA (modelo 3D oficial) renderizados en la misma cámara, con luz de Marte y sombras reales"""
    n = int(round(T * FPS)); q = f'{RSEQ}/{n:04d}.png'
    if not os.path.exists(q): return x
    if not RMETA:
        import json, glob
        for fj in glob.glob(RSEQ + '/meta_*.json'): RMETA.update({int(a): b for a, b in json.load(open(fj)).items()})
    sp = cv2.imread(q, -1).astype(np.float32) / 255; al = sp[..., 3:]; rgb = sp[..., 2::-1]
    rgb = rgb * np.array([1.0, .93, .85], np.float32); rgb = cv2.GaussianBlur(rgb, (0, 0), .55); al = cv2.GaussianBlur(al, (0, 0), .55)[..., None]
    cnt = x.mean((0, 1)); rgb = rgb * .9 + cnt * .1 * (rgb.mean(2, keepdims=True) > .02)
    x = x * (1 - al) + rgb * al
    m = RMETA.get(n)
    k = sm(ROV0 + .8, ROV0 + 1.3, T) * (1 - sm(ROV1 - .2, ROV1 + .2, T))
    if m and k > 0:
        im = Image.fromarray((np.clip(x, 0, 1) * 255).astype(np.uint8)).convert('RGBA'); o = Image.new('RGBA', im.size); d = ImageDraw.Draw(o)
        kc = min(1., max(0., (abs(m['p'][0] - m['c'][0]) - 330) / 140))   # Curiosity: su rótulo se apaga cuando el Perseverance pasa por delante
        k0 = k
        for (px, py, _), t1, t2, kk in ((m['p'], 'PERSEVERANCE', 'desde 2021', 1.), (m['c'], 'CURIOSITY', 'desde 2012', kc)):
            k = k0 * kk
            if not (60 < px < W - 60) or k <= 0: continue
            ty = py - 90; d.line((px, py - 8, px, ty + 8), fill=(255, 255, 255, int(170 * k)), width=2); d.ellipse((px - 4, py - 12, px + 4, py - 4), fill=(255, 255, 255, int(220 * k)))
            d.text((px, ty), t1, font=Fo('Nunito-Black', 32), fill=(255, 214, 140, int(255 * k)), anchor='ms', stroke_width=3, stroke_fill=(0, 0, 0, int(120 * k)))
            d.text((px, ty + 34), t2, font=Fo('Nunito-Black', 26), fill=(240, 240, 240, int(235 * k)), anchor='ms', stroke_width=3, stroke_fill=(0, 0, 0, int(120 * k)))
        im.alpha_composite(o); x = np.asarray(im.convert('RGB')).astype(np.float32) / 255
    return x
# ---------------- remolinos de polvo (dust devils): el orbitador MRO los ha fotografiado de hasta ~20 km de alto
DEV = [dict(az=47., dist=30., alto=13., w0=.9, w1=3.6, a=.80, hz=.30, fase=0.), dict(az=24., dist=3.0, alto=.75, w0=.07, w1=.26, a=.85, hz=.10, fase=2.1)]
NZ = None
def cambase(T):
    import marte as MA
    ME = MA.ME; m = mcont(T); (x, y, z), look, roll = MA.cam(m); sh = (ME.wob(m, 1) * .002, ME.wob(m, 4) * .002)
    f = np.array(look, float); f /= np.linalg.norm(f); r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r); u = np.cross(r, f)
    f = f + r * sh[0] + u * sh[1]; f /= np.linalg.norm(f); r = np.cross(f, u); r /= np.linalg.norm(r); u = np.cross(r, f); c_, s_ = math.cos(roll), math.sin(roll)
    return f, r * c_ + u * s_, u * c_ - r * s_
def remolinos(x, T):
    global NZ
    if NZ is None:
        rg = np.random.default_rng(5); NZ = sum(cv2.resize(rg.random((8 * 2 ** i, 4 * 2 ** i)).astype(np.float32), (256, 512), interpolation=cv2.INTER_CUBIC) * .5 ** i for i in range(4)); NZ = (NZ - NZ.min()) / (NZ.max() - NZ.min())
    hh, ww = x.shape[:2]; fpx = hh / 2 / math.tan(math.radians(35)); f, r, u = cambase(T)
    for dv in DEV:
        az = math.radians(dv['az']); dh = np.array([math.sin(az), 0, math.cos(az)]); lat = np.array([dh[2], 0, -dh[0]])
        hs = np.linspace(0, 1, 80); pts = []
        for h in hs:
            P = dh * dv['dist'] + np.array([0, h * dv['alto'], 0]) + lat * dv['w1'] * .35 * h * math.sin(h * 3 - T * .6 + dv['fase'])
            dep = P @ f
            if dep <= .01: pts = []; break
            pts.append((ww / 2 + fpx * (P @ r) / dep, hh / 2 - fpx * (P @ u) / dep, fpx * (dv['w0'] + (dv['w1'] - dv['w0']) * h ** 1.4) / dep))
        if not pts: continue
        pts = np.array(pts); yb, yt = pts[0, 1], pts[-1, 1]
        if yt > hh or yb < 0 or (pts[:, 0] + pts[:, 2]).max() < 0 or (pts[:, 0] - pts[:, 2]).min() > ww: continue
        y0, y1 = int(max(0, math.floor(yt))), int(min(hh, math.ceil(yb)))
        if y1 - y0 < 3: continue
        ys = np.arange(y0, y1, dtype=np.float32); cx = np.interp(ys, pts[::-1, 1], pts[::-1, 0]); hw = np.maximum(np.interp(ys, pts[::-1, 1], pts[::-1, 2]), 1.)
        v = np.clip((yb - ys) / (yb - yt), 0, 1)
        x0, x1 = int(max(0, (cx - hw).min() - 2)), int(min(ww, (cx + hw).max() + 2))
        if x1 - x0 < 2: continue
        xs = np.arange(x0, x1, dtype=np.float32)[None, :]; U = (xs - cx[:, None]) / hw[:, None]; V = v[:, None]
        den = np.clip(1 - U ** 2, 0, 1) ** .9 * (.62 + .38 * np.exp(-V * 6)) * (1 - np.clip((V - .62) / .38, 0, 1) ** 1.3)
        mu = ((np.arcsin(np.clip(U, -1, 1)) / math.pi + .5) * .5 + T * .35 + V * 1.3 + dv['fase']) % 1 * 255; mv = np.broadcast_to((V * 3.2 - T * .25 + dv["fase"]) % 1 * 511, mu.shape)
        tx = cv2.remap(NZ, mu.astype(np.float32), mv.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
        al = (den * (.45 + .75 * tx) * dv['a'])[..., None]
        ky = int(max(0, min(hh - 1, yt - 10))); sky = x[ky:ky + 8, x0:x1].reshape(-1, 3).mean(0) if ky < y1 else x[y0, x0:x1].mean(0)
        col = np.array([.60, .43, .30], np.float32) * (1 - .28 * U[..., None]) * (.75 + .5 * tx[..., None])
        col = col * (1 - dv['hz']) + sky * dv['hz'] * 1.02
        x[y0:y1, x0:x1] = x[y0:y1, x0:x1] * (1 - al) + col * al
    return x
EST = None
def noche(x, T):
    """al mirar arriba: salen las estrellas y la Tierra, un punto azul sobre el resplandor del atardecer"""
    global EST
    k = sm(SUBE + 1.5, SUBE + 5.5, T)
    if EST is None:
        r = np.random.default_rng(7); EST = np.zeros((H, W, 3), np.float32); n = 1600
        for a_, b_, v in zip(r.integers(0, W, n), r.integers(0, H, n), r.random(n) ** 3):
            cv2.circle(EST, (int(a_), int(b_)), 1, (v * .9, v * .92, v), -1, cv2.LINE_AA)
        EST = EST + cv2.GaussianBlur(EST, (0, 0), 1.2) * .6
    lum = x.mean(2, keepdims=True); osc = np.clip(1 - lum / .65, 0, 1)
    x = x * (1 - .5 * k) + EST * osc * k * 1.1
    p = 36.5 + 4.5 * sm(SUBE, SUBE + 4.5, T)                      # misma curva que la cámara
    pit = float(np.interp(p, [36, 37, 41], [5, 5, 30])); ex = 560 + (T - SUBE) * 4; ey = int(H / 2 - (36 - pit) * PXG)
    ke = sm(SUBE + 2.0, SUBE + 3.2, T)
    if ke > 0:
        g = np.zeros((H, W, 3), np.float32); cv2.circle(g, (int(ex), ey), 6, (.6, .8, 1.25), -1, cv2.LINE_AA); cv2.circle(g, (int(ex) + 22, ey - 8), 2, (.9, .9, .9), -1, cv2.LINE_AA)
        x = x + (g * 2.2 + cv2.GaussianBlur(g, (0, 0), 12) * 5) * ke
        if T > SUBE + 3.4:
            k2 = sm(SUBE + 3.4, SUBE + 3.9, T); cv2.circle(x, (int(ex), ey), int(58 + 6 * math.sin(T * 4)), (.5 * k2, .8 * k2, 1.1 * k2), 3, cv2.LINE_AA)
            im = Image.fromarray((np.clip(x, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(im)
            d.text((ex, ey + 100), 'LA TIERRA', font=Fo('Nunito-Black', 40), fill=(150, 205, 255), anchor='ms')
            d.text((ex, ey + 140), 'y la Luna, a su lado', font=Fo('Nunito-Black', 28), fill=(200, 210, 225), anchor='ms')
            x = np.asarray(im).astype(np.float32) / 255
    return x
PXG = H / 70.0
def casco(x, T):   # el gancho: estás dentro del casco (sin marco negro, solo cristal y viñeta)
    v = 1 - sm(3.6, 5.0, T)
    if v <= 0: return x
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); r = np.hypot((xx - W / 2) / W, (yy - H * .48) / H * .62)
    vg = 1 - .45 * v * np.clip((r - .30) / .35, 0, 1) ** 1.6
    ref = np.exp(-((xx * .55 + yy * .35 - 380) / 60) ** 2) * np.exp(-((yy - 420) / 520) ** 2) * .06 * v     # reflejo del cristal
    return x * vg[..., None] + ref[..., None] * np.array([.8, .9, 1.], np.float32)

def escena(T):
    if T < F1: x = plasma(casco(fobos(globo(T), T), T), T)
    elif T < F2: a = sm(F1, F2, T); x = plasma(globo(T) * (1 - a) + foto(T) * a, T)
    elif T < S1: x = plasma(foto(T), T)
    elif T < S2: a = sm(S1, S2, T); x = plasma(foto(T) * (1 - a) + remolinos(suelo(T, mcont(T)), T) * a, T)
    else:
        x = None
        if T < ATARD + .5:
            x = remolinos(suelo(T, mcont(T)), T)
            if T >= ROV0: x = rover(x, T)
        if T > ATARD - .5:                                       # fundido suave a la tarde (sin negro)
            y = suelo(T, mtarde(T)); a = sm(ATARD - .5, ATARD + .5, T); x = y if x is None else x * (1 - a) + y * a
        if T > SUBE: x = noche(x, T)
    return x

# ---------------- rótulos (estilo Venus/Mercurio)
A, N, CH, CS = 'BarlowCondensed-ExtraBold', 'BarlowCondensed-Bold', 'ChakraPetch-Bold', 'ChakraPetch-SemiBold'
G = (255, 200, 92); B = (255, 255, 255); RJ = (255, 120, 70); AZ = (140, 210, 255)
CAP = [(0, 4.2, [('SI SALTAS A MARTE', B, A, 118), ('¿LLEGAS VIVO', G, A, 156), ('AL SUELO?', G, A, 156)]),
       (4.5, 8.0, [('Marte mide', B, N, 92), ('la MITAD que la Tierra', G, A, 124)]),
       (8.4, 12.0, [('Esa es FOBOS, su luna,', B, N, 90), ('y algún día', B, N, 90), ('CHOCARÁ CONTRA MARTE', G, A, 118)]),
       (12.4, 16.0, [('Entras a 20.000 km/h:', G, A, 116), ('tu escudo térmico llega a', B, N, 88), ('2.000 °C', RJ, A, 176)]),
       (16.4, 20.0, [('Pero su aire es', B, N, 90), ('100 VECES MÁS FINO', G, A, 124), ('el paracaídas casi no frena', B, N, 88)]),
       (20.3, 23.8, [('Por eso los robots', B, N, 92), ('aterrizan con COHETES', G, A, 124)]),
       (24.5, 28.0, [('Y no estás solo:', B, N, 92), ('2 ROBOTS DE LA NASA', G, A, 124), ('siguen explorando Marte', B, N, 88)]),
       (28.2, 30.6, [('Y al fondo…', B, N, 92), ('REMOLINOS DE POLVO', G, A, 124), ('de hasta 20 km de alto', B, N, 88)]),
       (30.8, 32.9, [('Aquí pesas el 38 %:', B, N, 92), ('si en la Tierra pesas 70 kg,', B, N, 88), ('AQUÍ PESAS 27', G, A, 146)]),
       (33.0, 37.6, [('¿Y si saltas?', B, N, 92), ('llegas 3 VECES', G, A, 146), ('MÁS ALTO', G, A, 146)]),
       (38.4, 42.6, [('Y al atardecer…', B, N, 92), ('el cielo se vuelve', B, N, 92), ('AZUL', AZ, A, 190)]),
       (42.9, 46.2, [('El polvo de Marte', B, N, 90), ('deja pasar la luz azul', G, A, 116), ('justo alrededor del Sol', B, N, 88)]),
       (49.6, 52.6, [('Y ese punto azul…', B, N, 92), ('ES LA TIERRA', AZ, A, 156)]),
       (52.8, DUR, [('¿Qué planeta', G, A, 146), ('hacemos ahora?', G, A, 146), ('Te leo en comentarios', B, N, 88)])]
YD = {10: 1400}; YC, XI, XD = 1270, 72, 868
@lru_cache(None)
def bloque(i):
    Lns = CAP[i][2]; Rr = []; T = []; tot = 0
    for s, c, f, z in Lns:
        while Fo(f, z).getlength(s) > XD - XI: z -= 2
        T.append((s, c, Fo(f, z), z)); tot += int(z * 1.03)
    y = YD.get(i, YC) - tot // 2; n = 0
    for s, c, f, z in T:
        x = XI
        for w in s.split(' '):
            l = f.getlength(w); P = 36; im = Image.new('RGBA', (int(l) + 2 * P, int(z * 1.35) + 2 * P), (0, 0, 0, 0)); m = Image.new('L', im.size, 0)
            ImageDraw.Draw(m).text((P, P + 5), w, font=f, fill=255, stroke_width=5)
            im.putalpha(m.filter(ImageFilter.GaussianBlur(9)).point(lambda v: int(v * .85))); ImageDraw.Draw(im).text((P, P), w, font=f, fill=c + (255,), stroke_width=1, stroke_fill=(0, 0, 0, 120))
            Rr.append((im, int(x) - P, int(y) - P, n)); x += l + f.getlength(' '); n += 1
        y += int(z * 1.03)
    return Rr, tot
@lru_cache(None)
def velo(h, yc):
    y, x = np.mgrid[0:H // 4, 0:W // 4]; m = np.exp(-((y * 4 - yc - 20) / (h * .66 + 110)) ** 2 - ((x * 4 - 430) / 560) ** 4) * 120
    return Image.fromarray(np.dstack([np.zeros_like(m)] * 3 + [m]).astype(np.uint8), 'RGBA').resize((W, H), Image.BILINEAR)
def fade(im, al):
    if al >= .995: return im
    im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * max(0, al)))); return im
def rotulos(im, t):
    act = [(i, a, b, *bloque(i), min(1, (b - t) / .22) if b < DUR else 1) for i, (a, b, L) in enumerate(CAP) if a <= t < b]
    for i, a, b, Rr, tot, out in act: im.alpha_composite(fade(velo(tot, YD.get(i, YC)), out * (1 if a == 0 else eo((t - a) / .35))))
    for i, a, b, Rr, tot, out in act:
        for w, x, y, n in Rr:
            k = 1 if a == 0 else eo((t - a - n * .06) / .28)
            if k > 0: im.alpha_composite(fade(w, k * out), (max(0, x), y + int((1 - k) * 34 - (1 - out) * 14)))
    f = Fo('Nunito-Black', 23); s = 'Video creado con KometaSym.com'; o = Image.new('RGBA', im.size); ImageDraw.Draw(o).text((505 - f.getlength(s) / 2, 1500), s, font=f, fill=(255, 255, 255, 80)); im.alpha_composite(o)

# ---------------- indicador: altitud, temperatura y aire (datos reales de Marte)
def es(v, d=0): return (f'{v:,.{d}f}').replace(',', 'X').replace('.', ',').replace('X', '.')
def hgt(m):
    q = min(1, m / 8); return math.exp(np.interp(q, [0, .6, 1], [math.log(2.5), math.log(.15), math.log(.0017)]))
def altitud(T):
    if T < F1: return (dist(T) - 1) * 3390
    if T < BAJA: return math.exp(np.interp(T, [F1, BAJA], [math.log((dist(F1) - 1) * 3390), math.log(hgt(3.5))]))
    if T < TOQUE - .05: return hgt(mcont(T))
    return 0.
def datos(T):
    z = altitud(T)
    if z > 130: return z, '−100 °C', 'vacío'
    tc = -20 - 2.2 * z if T < ATARD else -20 - 35 * sm(ATARD, SUBE, T)
    p = 0.6 * math.exp(-z / 11.1)            # % de la presión de la Tierra (0,6 % en el suelo)
    return z, f'{max(tc, -130):.0f} °C'.replace('-', '−'), (es(p, 2) if p >= .01 else es(p, 3) if p >= .001 else '≈ 0') + ' %'
@lru_cache(None)
def sombra_hud():
    y, x = np.mgrid[0:560, 0:W].astype(np.float32); m = np.exp(-((x - 260) / 420) ** 4 - ((y - 300) / 160) ** 4) * 135
    return Image.fromarray(np.dstack([np.zeros_like(m)] * 3 + [m]).astype(np.uint8), 'RGBA').filter(ImageFilter.GaussianBlur(30))
def hud(im, T):
    on = sm(4.6, 5.4, T) * (1 - sm(SUBE - .4, SUBE, T))
    if on <= 0: return
    z, tc, ai = datos(T)
    o = Image.new('RGBA', (W, 560), (0, 0, 0, 0)); o.alpha_composite(sombra_hud()); d = ImageDraw.Draw(o); X, Y = 72, 232
    C = (255, 160, 100) if ENTRA + .5 < T < BAJA else (150, 232, 255)
    d.rectangle((X, Y - 26, X + 7, Y + 2), fill=C + (255,)); d.text((X + 20, Y + 3), 'ALTITUD' if z > 0 else 'EN LA SUPERFICIE', font=Fo(CS, 34), fill=C + (255,), anchor='ls')
    s = (es(z) if z >= 10 else es(z, 1) if z >= .1 else '0') + ' km'; f = Fo(CH, 100); x = X; w0 = f.getlength('0')
    for ch in s:
        cw = w0 if ch.isdigit() else f.getlength(ch); d.text((x + (cw - f.getlength(ch)) / 2 if ch.isdigit() else x, Y + 108), ch, font=f, fill=(255, 255, 255, 255), anchor='ls', stroke_width=2, stroke_fill=(0, 0, 0, 160)); x += cw
    for j, (lb, v) in enumerate([('TEMPERATURA', tc), ('AIRE (vs. Tierra)', ai)]):
        yy = Y + 170 + j * 54; d.text((X, yy), lb, font=Fo(CS, 32), fill=(200, 210, 220, 230), anchor='ls', stroke_width=2, stroke_fill=(0, 0, 0, 140))
        d.text((X + 310, yy), v, font=Fo(CH, 40), fill=(255, 255, 255, 255), anchor='ls', stroke_width=2, stroke_fill=(0, 0, 0, 140))
    d.text((X, Y + 272), 'Recreación con datos reales · sonido recreado', font=Fo(CS, 24), fill=(205, 200, 200, 175), anchor='ls')
    im.alpha_composite(fade(o, on), (0, 0))

def cuadro(T):
    x = escena(T)
    x = x + np.random.default_rng(int(T * FPS)).normal(size=(H, W, 1)).astype(np.float32) * .009
    im = Image.fromarray((np.clip(x, 0, 1) * 255 + .5).astype(np.uint8)).convert('RGBA')
    hud(im, T); rotulos(im, T)
    return np.asarray(im.convert('RGB'))

# ---------------- sonido
def audio():
    sys.path.insert(0, HERE + '/../voz-semanal/comun'); import sonido as S
    sys.path.insert(0, HERE + '/../comun'); from casco import Casco
    from scipy.signal import butter, sosfilt
    sr = S.SR; n = int(DUR * sr); t = np.arange(n) / sr; r = np.random.default_rng(3); out = np.zeros((n, 2))
    lp = lambda x, f: sosfilt(butter(2, f, 'low', fs=sr, output='sos'), x); bp = lambda x, a, b: sosfilt(butter(2, [a, b], 'band', fs=sr, output='sos'), x)
    env = lambda P: np.interp(t, [a for a, b in P], [b for a, b in P]); st = lambda x, d=900: np.stack([x, np.roll(x, d)], 1)
    def put(x, at, g=1.):
        i = int(at * sr); x = x if x.ndim == 2 else np.stack([x, x], 1); x = x[:n - i]; out[i:i + len(x)] += x * g
    out += st(lp(r.normal(size=n), 300) * 1.2 * env([(0, .3), (8, .5), (11.5, .9), (12, 0)]), 700)                                   # caída en el vacío: solo un rumor
    out += st(lp(r.normal(size=n), 500) * 3.2 * env([(12, 0), (12.6, .8), (14.5, 1.3), (15.6, 1.0), (16.2, .5), (23.6, .25), (24.0, 0)]), 500)   # entrada: rugido
    cr = np.zeros(n); k = int(12.4 * sr)
    while k < int(15.8 * sr):
        k += int(r.exponential(sr * .03)); L = int(r.integers(200, 1200)); cr[k:k + L] += bp(r.normal(size=L), 900, 7000)[:len(cr[k:k + L])] * np.exp(-np.arange(L) / (L / 6))[:len(cr[k:k + L])] * r.uniform(.2, 1)
    out += st(cr * env([(12.4, 0), (13.2, .9), (15.4, .7), (16, 0)]) * .8, 300)                                                    # plasma que crepita
    out += st(lp(r.normal(size=n), 160) * 2.2 * (1 + .4 * np.sin(t * .5)) * env([(24, 0), (24.6, .5), (46, .5), (48, .25), (DUR, .25)]), 2400)   # viento fino de Marte
    for a_, g in ((.2, .9), (ENTRA + .2, 1.0), (TOQUE, 1.0), (ATARD, .7), (SUBE + .3, .6)): put(S.metalbajo(41.2, 3.6), a_, g)
    put(S.whoosh(1.2, 6, True), ENTRA - .3, .5); put(S.whoosh(1.0, 5, True), ATARD - .3, .35); put(S.whoosh(1.2, 6, True), SUBE, .4)
    L = int(2 * sr); put(lp(r.normal(size=L), 500) * np.exp(-np.arange(L) / (.25 * sr)) * 3, TOQUE)                                # golpe al tocar suelo
    J = 33.0; put(S.whoosh(.7, 4, True), J - .3, .5); put(lp(r.normal(size=int(1.2 * sr)), 400) * np.exp(-np.arange(int(1.2 * sr)) / (.2 * sr)) * 2, J + 2 * 4.5 / 3.71, .8)
    pad = (np.sin(2 * np.pi * 55 * t) + .5 * np.sin(2 * np.pi * 82.5 * t)) * env([(ATARD, 0), (40, .08), (46, .10), (53, .12), (DUR, 0)]); out += pad[:, None]
    mot = (np.sin(2 * np.pi * 180 * t) * .3 + np.sin(2 * np.pi * 361 * t) * .15 + bp(r.normal(size=n), 250, 1400) * .8) * env([(ROV0 - .3, 0), (ROV0 + 1.2, .35), (ROV1 - 1, .35), (ROV1 + .5, 0)])
    out += st(mot * (1 + .3 * np.sin(2 * np.pi * 7 * t)), 200)                                                             # motor y ruedas del rover
    L = int(.03 * sr); q = np.arange(L); clic = (bp(r.normal(size=L), 2500, 9000) * .7 + np.sin(2 * np.pi * 3200 * q / sr)) * np.exp(-q / (.004 * sr))
    for a_, b_, _ in CAP[1:]: put(clic, a_ + .02, .3)
    # casco: la respiración del gancho, más baja que en Venus; el resto se aparta cuando respiras
    C = Casco(DUR, sr)
    C.respira([(.15, 1.05, 1.4), (3.0, 1.1, 1.6), (6.2, 1.2, 1.7), (9.6, 1.0, 1.3), (12.6, .6, .7), (13.9, .6, .7), (15.0, .6, .7), (24.8, 1.2, 1.7), (31.0, .9, 1.2), (47.6, 1.3, 1.9)],
              lambda a: float(np.interp(a, [0, 9, 12, 16, 24, 30, 47, 56], [1.0, .9, 1.1, 1.0, .9, .8, .9, .9])))
    C.zumbido(lambda tt: np.interp(tt, [0, 4, 6, 12, 16, 56], [.8, .8, .5, .5, .35, .35]), .22)
    C.latido(12.5, 16.2, .22, .32, .78)
    du = np.abs(C.mix).mean(1); du = np.convolve(du, np.ones(4800) / 4800, 'same'); du = np.clip(du / (np.percentile(du, 99) + 1e-9), 0, 1)
    out = out / (np.abs(out).max() + 1e-9) * .62 * (1 - .35 * du)[:, None] + C.mix * .62
    out *= env([(0, 0), (.08, 1), (DUR - .6, 1), (DUR, 0)])[:, None]; out = np.tanh(out * 1.1) / 1.05; out = out / np.abs(out).max() * .89
    import wave
    with wave.open('build/marte5.wav', 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((out * 32767).astype(np.int16).tobytes())

def rovjson():
    import json, marte as MA
    ME = MA.ME; g0 = ME.suelo(MA.X0, MA.Z0, .0015)
    def hs(dx, dz): return (ME.suelo(MA.X0 + dx / 1000, MA.Z0 + dz / 1000, .0015) - g0) * 1000
    fy = math.radians(37); fh = np.array([math.sin(fy), 0, math.cos(fy)]); rh = np.array([-fh[2], 0, fh[0]])
    p0 = fh * 11.5 - rh * 8.5; v = rh * 1.0 + fh * .12; yawP = math.atan2(v[0], v[2]); pc = fh * 56 + rh * 9.5
    out = {}
    for n in range(int(ROV0 * FPS), int((ATARD + .5) * FPS) + 2):
        T = n / FPS; m = mcont(T); (x, y, z), look, roll = MA.cam(m); sh = (ME.wob(m, 1) * .002, ME.wob(m, 4) * .002)
        f = np.array(look, float); f /= np.linalg.norm(f); r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r); u = np.cross(r, f)
        f = f + r * sh[0] + u * sh[1]; f /= np.linalg.norm(f); r = np.cross(f, u); r /= np.linalg.norm(r); u = np.cross(r, f); c_, s_ = math.cos(roll), math.sin(roll); r, u = r * c_ + u * s_, u * c_ - r * s_
        camy = (y - ME.suelo(x, z, .0015)) * 1000
        d = (T - ROV0) * np.linalg.norm(v); P = p0 + v * (T - ROV0); fw = v / np.linalg.norm(v); lx = np.array([fw[2], 0, -fw[0]])
        hP = hs(P[0], P[2]); hf, hb = hs(*(P + fw * 1.5)[[0, 2]]), hs(*(P - fw * 1.5)[[0, 2]]); hr, hl = hs(*(P + lx * 1.2)[[0, 2]]), hs(*(P - lx * 1.2)[[0, 2]])
        ta = sm(20, 34, m); az = math.radians(-10 * (1 - ta) - 36 * ta); el = math.radians(34 * (1 - ta) + 2.5 * ta); sun = ME.pol(az, el)
        head = .9 * sm(25.6, 26.6, T) - .5 * sm(28.6, 29.6, T)
        out[n] = {'cam': {'pos': [0, camy, 0], 'r': r.tolist(), 'u': u.tolist(), 'f': f.tolist()}, 'fovy': 70,
                  'P': {'pos': [P[0], hP, P[2]], 'yaw': yawP, 'pit': math.atan((hb - hf) / 3), 'rol': math.atan((hr - hl) / 2.4), 'spin': d / .2625, 'head': head},
                  'C': {'pos': [pc[0], hs(pc[0], pc[2]), pc[2]], 'yaw': -.6, 'spin': 0}, 'sun': [float(a) for a in sun]}
    json.dump(out, open('build/rov5.json', 'w'))

if __name__ == '__main__':
    m = sys.argv[1]; os.makedirs('build/m5', exist_ok=True)
    if m == 'prueba':
        import time
        for x in sys.argv[2:]:
            a = time.time(); cv2.imwrite(f'build/m5_{float(x):05.1f}.jpg', cuadro(float(x))[..., ::-1], [1, 88]); print(x, round(time.time() - a, 1), flush=True)
    elif m == 'render':
        a, b, p, r = map(int, sys.argv[2:6])
        for k in range(a, b)[r::p]:
            q = f'build/m5/{k:04d}.jpg'
            if not os.path.exists(q): cv2.imwrite(q + '.t.jpg', cuadro(k / FPS)[..., ::-1], [1, 95]); os.replace(q + '.t.jpg', q)
    elif m == 'audio': audio()
    elif m == 'rovjson': rovjson()
    elif m == 'montaje':
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', 'build/m5/%04d.jpg', '-i', 'build/marte5.wav',
                        '-af', 'acompressor=threshold=0.25:ratio=3:attack=5:release=150,volume=4.1dB,alimiter=limit=0.8:attack=1:release=60:level=false', '-ar', '48000',
                        '-c:v', 'libx264', '-preset', 'slow', '-crf', '20', '-maxrate', '6M', '-bufsize', '12M', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
                        '-movflags', '+faststart', '-shortest', 'out/YSTT_Marte_v6.mp4'], check=True)
