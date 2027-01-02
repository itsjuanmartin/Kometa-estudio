"""Urano: el planeta que rueda tumbado — 9:16, 41 s, sin voz, una toma continua con el motor 3D.
python3 urano.py prueba T… | render ini fin paso resto | audio | montaje"""
import numpy as np, cv2, sys, os, math, subprocess
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
import giro3d as G3
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'comun')); import cierres as CI
CIERRE, T_CIERRE = 'guardar', 36.5
G0, L, fp, f, F32 = G3.G0, G3.L, G3.fp, G3.f, G3.F32
W, H, FPS, DUR = 1080, 1920, 30, 41.0
TAU = 2 * math.pi; K = G3.K; S0 = G3.S0
def sm(a, b, x): x = min(1., max(0., (x - a) / (b - a))); return x * x * (3 - 2 * x)
eo = lambda k: 1 - (1 - min(1., max(0., k))) ** 3
def bump(a, b, c, d, t): return sm(a, b, t) * (1 - sm(c, d, t))
TEX = G0.TEX
@lru_cache(None)
def tx(n):
    G0.init()
    if n == 'mercury': im = cv2.resize(cv2.imread(TEX + '8k_mercury.jpg'), (4096, 2048), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; return F32(im[..., ::-1] ** 2.2 * .8)
    return G0.TX[n]

RU, RE, RO, RSV = .5, .125, 6.0, .9
PHI0 = math.radians(58)
DC = np.array([.68, -.73, 0.]); DC /= np.linalg.norm(DC); RC = np.array([-DC[1], DC[0], 0.]); ZC = np.array([0, 0, 1.])   # cámara: el Sol queda a la izquierda
AZ0 = math.atan2(-RC[1], -RC[0])                                                     # el eje apunta a la izquierda de la pantalla
def fase(t): return PHI0 + TAU * sm(13.6, 23.4, t)          # una vuelta al Sol (84 años) en ~10 s
def upos(t): a = fase(t); return np.array([RO * math.cos(a), RO * math.sin(a), 0.])
def years(t): return 84 * sm(13.6, 23.4, t)
def tilt(t):   # grados: 98 → 0 (rebobinado) → choque → 98
    if t < 25.2: return 97.8
    if t < 26.6: return 97.8 * (1 - sm(25.2, 26.6, t))
    if t < TIMP: return 0.
    q = (t - TIMP) / 2.5
    return 97.8 * min(1.0, 1 - (1 - min(q, 1)) ** 3) + 9 * math.sin(q * 7.5) * math.exp(-q * 2.6) * (q > 0)
def azi(t):
    q = max(t - TIMP, 0) / 2.5; return AZ0 + .45 * math.sin(q * 6.5) * math.exp(-q * 2.2) * (t > TIMP)
def axu(t): e = math.radians(tilt(t)); az = azi(t); return np.array([math.sin(e) * math.cos(az), math.sin(e) * math.sin(az), math.cos(e)])
AXE = np.array([math.sin(math.radians(23.4)) * math.cos(AZ0), math.sin(math.radians(23.4)) * math.sin(AZ0), math.cos(math.radians(23.4))])
def spin(t): return -t / 2.4                                   # visible, sin ser real
TIMP = 28.2
def epos(t): return upos(t) - RC * 1.35
IMPD = RC * .75 + ZC * .5 + DC * .35; IMPD /= np.linalg.norm(IMPD)
def ipos(t):
    q = min(max((t - 26.6) / (TIMP - 26.6), 0.), 1.); hit = upos(t) + IMPD * (RU + .1); start = upos(t) + IMPD * 3.0
    return start + (hit - start) * q ** 1.9

def orbcam(d, dist, look_off=(0, 0, 0)):
    def fn(t):
        P = upos(t); dd = np.asarray(d(t) if callable(d) else d, float); dd /= np.linalg.norm(dd); return P + dd * dist, P + np.asarray(look_off)
    return fn
k_hook = orbcam(lambda t: DC - RC * (.25 - .04 * t) + ZC * .30, 1.75)
k_comp = orbcam(DC + ZC * .06, 3.9, tuple(-RC * .62))
def k_top(t): return np.array([0., -5.5, 21.]), np.array([0., -.6, 0.])
k_imp = orbcam(lambda t: DC + RC * (.2 + .03 * (t - 24)) + ZC * .28, 2.4, tuple(RC * .1))
k_frio = orbcam(lambda t: DC - RC * (.3 + .04 * (t - 31)) + ZC * .42, 1.9)
KEYS = [(0., k_hook), (4.8, k_hook), (6.6, k_comp), (11.8, k_comp), (13.6, k_top), (23.4, k_top), (25.2, k_imp), (30.8, k_imp), (32.4, k_frio), (DUR + 1, k_frio)]
def camara(t):
    j = min(max(i for i, k in enumerate(KEYS) if k[0] <= t), len(KEYS) - 2)
    (t0, f0), (t1, f1) = KEYS[j], KEYS[j + 1]; a = sm(t0, t1, t); c0, l0 = f0(t); c1, l1 = f1(t)
    if a <= 0: c, look = c0, l0
    elif a >= 1: c, look = c1, l1
    else:
        n0, n1 = np.linalg.norm(c0 - l0), np.linalg.norm(c1 - l1); look = l0 * (1 - a) + l1 * a
        dv = (c0 - l0) / n0 * (1 - a) + (c1 - l1) / n1 * a; dv /= np.linalg.norm(dv); c = look + dv * math.exp(math.log(n0) * (1 - a) + math.log(n1) * a)
    fw = look - c; fw /= np.linalg.norm(fw); R = np.cross(fw, [0, 0, 1.]); R /= np.linalg.norm(R); U = np.cross(R, fw)
    sh = .0
    if TIMP < t < TIMP + 1.2: sh = .006 * math.exp(-(t - TIMP) * 3) * math.sin(t * 90)
    fw = fw + U * sh; fw /= np.linalg.norm(fw)
    return F32(np.concatenate([S0 + c * K, R, U, fw, [W * 1.25, W * .5, H * .53]]))
def proy(cam, Pw): d = np.asarray(Pw, float) - cam[:3]; z = d @ cam[9:12]; return cam[13] + cam[12] * (d @ cam[3:6]) / max(z, 1e-9), cam[14] - cam[12] * (d @ cam[6:9]) / max(z, 1e-9), z
def wp(p): return S0 + np.asarray(p, float) * K

@lru_cache(None)
def anillo():
    a = G0.TX['anillo_u'].copy(); a[:, 3] = np.clip(a[:, 3] * 1.9, 0, .9); return F32(a)
_ND = np.random.default_rng(5).normal(size=(16, 3)); _ND /= np.linalg.norm(_ND, axis=1, keepdims=True); _NP = np.random.default_rng(6).uniform(0, 6.3, 16); _NF = np.random.default_rng(7).uniform(9, 34, 16)
def _deb():
    r = np.random.default_rng(21); N = 900; a = np.cross(IMPD, [0, 0, 1.]); a /= np.linalg.norm(a); b = np.cross(IMPD, a)
    th = r.uniform(0, TAU, N); sp = r.uniform(.25, 1.25, N) ** 1.4
    dv = IMPD[None] * (1.0 - .35 * sp)[:, None] + (np.cos(th)[:, None] * a + np.sin(th)[:, None] * b) * sp[:, None]
    dv /= np.linalg.norm(dv, axis=1, keepdims=True); v = dv * r.uniform(.08, .55, N)[:, None] * np.where(r.random(N) < .10, 1.6, 1.)[:, None]
    return v, r.uniform(.4, 1.6, N), r.random(N) < .05
DEB = _deb()
def impacto(o, cam, t):
    """choque realista: destello breve, cráter de magma sobre la esfera (trazado por píxel), onda que recorre la superficie y eyecciones en 3D"""
    q = max(t - TIMP, 0.); C = wp(upos(t)); R = RU * K; pos = cam[:3].astype(np.float64); Rr, Uu, Fw = cam[3:6], cam[6:9], cam[9:12]; fo, cx, cy = cam[12], cam[13], cam[14]
    xc, yc, zc = proy(cam, C); rp = fo * R / zc; x0, x1 = int(max(0, xc - rp - 4)), int(min(W, xc + rp + 4)); y0, y1 = int(max(0, yc - rp - 4)), int(min(H, yc + rp + 4))
    if x1 > x0 and y1 > y0:
        X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5)
        D = Fw[None, None] + ((X - cx) / fo)[..., None] * Rr[None, None] - ((Y - cy) / fo)[..., None] * Uu[None, None]; D /= np.linalg.norm(D, axis=2, keepdims=True)
        oc = pos - C; bq = D @ oc; disc = bq * bq - (oc @ oc - R * R); hit = disc > 0
        tt = -bq - np.sqrt(np.maximum(disc, 0)); P = pos[None, None] + tt[..., None] * D; n = (P - C) / R
        ang = np.arccos(np.clip(n @ IMPD, -1, 1)); mu = np.clip(-(D * n).sum(2), 0, 1)
        nz = sum(np.sin(_NF[k] * (n @ _ND[k]) + _NP[k] + np.sin(_NF[15 - k] * .7 * (n @ _ND[15 - k])) * 1.3) for k in range(16)) / 5.5; vein = np.exp(-(nz / .12) ** 2)
        sg = .07 + .17 * eo(min(q / 1.2, 1)); temp = min(1, q / .08 + .05) * (.3 + .7 * math.exp(-q / 1.6))
        hm = np.exp(-(ang / sg) ** 2) * temp * (.55 + .45 * vein + .25 * nz) * hit
        rr = 1.6 * eo(min(q / 2.6, 1)); ring = np.exp(-((ang - rr) / (.025 + .03 * q)) ** 2) * math.exp(-q / 1.1) * 1.3 * hit
        dust = np.exp(-(ang / max(rr * .8, .01)) ** 3) * .8 * min(1, q / .3) * math.exp(-max(q - 2.5, 0) / 1.5) * hit
        reg = o[y0:y1, x0:x1]; reg *= (1 - dust[..., None] * np.array([.62, .7, .78])); reg *= (1 - (np.exp(-(ang / (sg * 1.5)) ** 2) * min(1, q / .1) * hit)[..., None] * .85)
        h = hm[..., None]; reg += (h * np.array([2.6, .55, .08]) + h ** 2.5 * np.array([2.2, 1.3, .5])) * (.5 + .5 * mu[..., None])
        reg += ring[..., None] * np.array([1.5, 1.05, .7])
    g = np.zeros_like(o); P0 = upos(t) + IMPD * RU; x, y, z = proy(cam, wp(P0))
    if z > 0:
        fl = math.exp(-q / .1) * 7 + math.exp(-q / .6) * .8
        for rad, gk in ((10, 1.), (34, .35), (110, .08)): cv2.circle(g, (int(x), int(y)), rad, (fl * gk, fl * gk * .8, fl * gk * .55), -1, cv2.LINE_AA)
        v, br, big = DEB; gr = -IMPD * .27
        for qq, w_ in ((q, 1.), (max(q - .05, 0), 0)):
            pass
        p1 = P0[None] + v * q + gr[None] * q * q; p0 = P0[None] + v * max(q - .06, 0) + gr[None] * max(q - .06, 0) ** 2
        out = np.linalg.norm(p1 - upos(t), axis=1) > RU * .995
        for k in np.nonzero(out)[0]:
            a_ = proy(cam, wp(p0[k])); b_ = proy(cam, wp(p1[k]))
            if a_[2] <= 0 or b_[2] <= 0: continue
            if b_[2] > zc and (b_[0] - xc) ** 2 + (b_[1] - yc) ** 2 < rp * rp: continue   # detrás de Venus
            cool = math.exp(-q / (.9 * br[k])) * math.exp(-max(q - 1.0, 0) / .45); c_ = (2.6 * cool + .25, 1.1 * cool ** 1.5 + .12, .35 * cool ** 3 + .06)
            if big[k]: cv2.circle(g, (int(b_[0]), int(b_[1])), 4, tuple(x_ * 1.3 for x_ in c_), -1, cv2.LINE_AA)
            cv2.line(g, (int(a_[0]), int(a_[1])), (int(b_[0]), int(b_[1])), c_, 2, cv2.LINE_AA)
    o += g + cv2.GaussianBlur(g, (0, 0), 6) * .9 + cv2.GaussianBlur(g, (0, 0), 30) * .6
def escena(t):
    G0.init()
    if not G3.MAPA: L.mapa(6000000); G3.MAPA = True
    cam = camara(t); o = np.zeros((H, W, 3), np.float32)
    k = .5; w, h = int(W * k), int(H * k); v = np.zeros((h, w, 3), np.float32)
    L.volumen(fp(v), w, h, f(k), fp(cam), f(.30), f(1.0), 90); v = cv2.GaussianBlur(v, (0, 0), .8); o += cv2.resize(v, (W, H), interpolation=cv2.INTER_CUBIC).clip(0) * .55
    L.estrellas(fp(o), W, H, fp(cam), f(.9), f(1.4), f(.05))
    sw = S0; E = F32([(*sw, RSV * K)]); ko = bump(12.2, 13.6, 23.4, 24.8, t)
    if ko > .01:
        th = np.linspace(0, TAU, 1200); pts = np.stack([np.cos(th) * RO, np.sin(th) * RO, 0 * th], 1) * K + S0
        L.estela(fp(o), W, H, fp(cam), fp(F32(np.concatenate([pts, np.full((1200, 1), .5 * ko), np.full((1200, 1), .03 * K)], 1))), 1200, fp(F32(G3.COL[6])), fp(E), 1, f(2.2), f(.75))
        a0 = fase(t); u = np.linspace(0, 1, 500) ** 1.3; tt = a0 - u * min(a0 - PHI0 + .001, 2.6); pts = np.stack([np.cos(tt) * RO, np.sin(tt) * RO, 0 * tt], 1) * K + S0
        L.estela(fp(o), W, H, fp(cam), fp(F32(np.concatenate([pts, ((1 - u) ** 1.3 * ko)[:, None], (RU * K * (.6 - .3 * u))[:, None]], 1))), 500, fp(F32(G3.COL[6])), fp(E), 1, f(3.2), f(1.5))
    cs = [('uranus', upos(t), RU, axu(t), spin(t), (.09, .26, .30), True)]
    ke = bump(4.8, 6.6, 11.8, 13.0, t)
    if ke > .01: cs.append(('earth', epos(t) + np.array([0, -2.5 * (1 - ke), 0]), RE, AXE, spin(t) * 1.4, (.18, .45, 1.2), False))
    if 26.6 < t < TIMP + .03: cs.append(('mercury', ipos(t), .17, np.array([0, 0, 1.]), .03 * t, (0, 0, 0), False))
    zS = proy(cam, sw)[2]; cs.sort(key=lambda c_: -proy(cam, wp(c_[1]))[2])
    def pinta(c_):
        n, P, r, ax, sp, atm, ring = c_; T = tx(n); an = anillo() if ring else None
        L.planeta(fp(o), W, H, fp(cam), fp(F32(wp(P))), f(r * K), fp(F32(ax)), f(sp), fp(T), T.shape[1], T.shape[0], fp(F32(sw)), fp(an) if ring else None, len(an) if ring else 0, f(1.36), f(1.56), fp(F32(atm)), f(1.0))
    for c_ in cs:
        if proy(cam, wp(c_[1]))[2] > zS: pinta(c_)
    L.sol(fp(o), W, H, fp(cam), f(sw[0]), f(sw[1]), f(sw[2]), f(RSV * K), f(t * .6), f(1.0))
    for c_ in cs:
        if proy(cam, wp(c_[1]))[2] <= zS: pinta(c_)
    if TIMP - .02 < t < TIMP + 4.2: impacto(o, cam, t)
    if 26.6 < t < TIMP:
        x1, y1, z1 = proy(cam, wp(ipos(t))); x0, y0, z0 = proy(cam, wp(ipos(max(26.6, t - .3))))
        if z1 > 0 and z0 > 0:
            g = np.zeros_like(o)
            for k_ in range(12):
                a_ = k_ / 12; cv2.line(g, (int(x0 + (x1 - x0) * a_), int(y0 + (y1 - y0) * a_)), (int(x1), int(y1)), (1.1 * a_, .55 * a_, .25 * a_), int(3 + 8 * a_), cv2.LINE_AA)
            o += cv2.GaussianBlur(g, (0, 0), 3) * 1.4
    return o, cam

A, N, CH, CS = 'BarlowCondensed-ExtraBold', 'BarlowCondensed-Bold', 'ChakraPetch-Bold', 'ChakraPetch-SemiBold'
Fo = G0.Fo; GO = (255, 200, 92); B = (255, 255, 255); RJ = (255, 110, 80); AZ = (140, 220, 235); CY = (130, 230, 240)
@lru_cache(None)
def emo(s, h):
    fn = ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf', 109); im = Image.new('RGBA', (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((4, 4), s, font=fn, embedded_color=True); im = im.crop(im.getbbox()); return im.resize((int(im.width * h / im.height), h), Image.LANCZOS)
CAP = [(0.25, 4.8, [('Hay un planeta que', B, 74), ('GIRA TUMBADO', CY, 150), ('y al final te digo por qué', B, 60)]),
       (6.4, 12.0, [('La Tierra está inclinada 23°…', B, 64), ('URANO, 98°', CY, 150), ('está literalmente de lado', B, 60)]),
       (13.6, 23.6, [('Por eso, en su vuelta al Sol (84 años)', B, 56), ('CADA POLO TIENE', GO, 112), ('42 AÑOS DE DÍA', GO, 112), ('y luego 42 de noche', (170, 185, 240), 62)]),
       (24.4, 26.6, [('El porqué:', B, 80), ('REBOBINEMOS…', CY, 130)]),
       (26.8, 30.9, [('Hace 4.000 millones de años', B, 66), ('UN CHOQUE', RJ, 150), ('lo dejó tumbado para siempre', B, 60)]),
       (31.4, 36.0, [('Ese golpe es la razón de', B, 70), ('42 AÑOS DE DÍA', GO, 124), ('Y 42 DE NOCHE', (170, 185, 240), 124), ('sigue tumbado hasta hoy', B, 58)])]
def eje(d, cam, P, ax, r, col, al, lab=None, w=5):
    x0, y0, _ = proy(cam, wp(P - ax * r * 1.9)); x1, y1, _ = proy(cam, wp(P + ax * r * 1.9))
    d.line((x0, y0, x1, y1), fill=col + (int(220 * al),), width=w)
    for xx, yy in ((x0, y0), (x1, y1)): d.ellipse((xx - 6, yy - 6, xx + 6, yy + 6), fill=col + (int(240 * al),))
    return (x0, y0), (x1, y1)
def cta(o, d, t, al):
    """cierre: botón de seguir que se pulsa y compartir"""
    tap = 37.6; on = t >= tap; k = math.exp(-max(t - tap, 0) / .12) if on else 0
    bw, bh = 520 * (1 - .06 * k), 120 * (1 - .06 * k); x0, y0 = W / 2 - bw / 2, 1010 - bh / 2
    d.rounded_rectangle((x0, y0, x0 + bw, y0 + bh), int(bh / 2), fill=((60, 60, 70) if on else (255, 60, 80)) + (int(245 * al),))
    d.text((W / 2, 1012), 'SIGUIENDO' if on else '+ SEGUIR', font=Fo(A, 66), fill=(255, 255, 255, int(255 * al)), anchor='mm')
    if t > tap - .7:   # dedo que pulsa
        q = min(1, (t - tap + .7) / .6); e = emo('👆', 110); e2 = e.copy(); e2.putalpha(e2.getchannel('A').point(lambda v: int(v * al * min(1, q * 2) * (1 - sm(tap + .5, tap + .9, t)))))
        o.alpha_composite(e2, (int(W / 2 + 120 - 60 * eo(q)), int(1060 + 120 * (1 - eo(q)) - 20 * (k > .3))))
    if on and k > .02:
        rr = int(bw / 2 + 120 * (1 - k)); d.rounded_rectangle((W / 2 - rr, 1010 - bh / 2 - 60 * (1 - k), W / 2 + rr, 1010 + bh / 2 + 60 * (1 - k)), int(bh / 2 + 60 * (1 - k)), outline=(255, 255, 255, int(200 * k * al)), width=4)
    a2 = al * eo(min(1, max(0, (t - 38.4) / .4)))
    if a2 > 0:
        b_ = 1 + .12 * math.exp(-max(t - 38.4, 0) / .2) * math.cos((t - 38.4) * 20)
        e = emo('📤', int(84 * b_)); e2 = e.copy(); e2.putalpha(e2.getchannel('A').point(lambda v: int(v * a2))); o.alpha_composite(e2, (int(W / 2 - 300 - e.width / 2), int(1210 - e.height / 2)))
        d.text((W / 2 - 230, 1200), 'Compártelo con quien', font=Fo(N, 58), fill=(255, 255, 255, int(255 * a2)), anchor='lm', stroke_width=3, stroke_fill=(0, 0, 0, int(160 * a2)))
        d.text((W / 2 - 230, 1262), 'no sabía esto', font=Fo(A, 70), fill=GO + (int(255 * a2),), anchor='lm', stroke_width=4, stroke_fill=(0, 0, 0, int(160 * a2)))
def textos(im, t, cam):
    o = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    for a, b, lin in CAP:
        if not a - .1 < t < b: continue
        al = min(1, eo((t - a) / .4)) * (1 - sm(b - .4, b, t)); y = 260 + (1 - al) * 24
        for s, c, z in lin:
            fn = A if z > 100 else N; z = int(min(z, z * 930 / Fo(fn, z).getlength(s)))
            d.text((72, y), s, font=Fo(fn, z), fill=c + (int(255 * al),), anchor='lt', stroke_width=5 if z > 100 else 4, stroke_fill=(0, 0, 0, int(150 * al))); y += int(z * 1.08)
    al = bump(1.0, 1.6, 4.6, 5.2, t)
    if al > 0:   # gancho: el eje tumbado y la flecha de giro alrededor de él
        P_ = upos(t); ax = axu(t); xc, yc, zc = proy(cam, wp(P_)); rp = cam[12] * RU * K / zc
        (xa, ya), (xb, yb) = eje(d, cam, P_, ax, RU * .9, CY, al, w=6)
        ang = math.degrees(math.atan2(yb - ya, xb - xa))
        lay = Image.new('RGBA', (int(rp * 3), int(rp * 3)), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay); c0 = rp * 1.5
        ex, ey = rp * .45, rp * 1.2; bb = (c0 - ex, c0 - ey, c0 + ex, c0 + ey)
        dl.ellipse(bb, outline=GO + (int(90 * al),), width=4)
        for m in range(2):
            a0 = (t * 160 + m * 180) % 360; dl.arc(bb, a0, a0 + 75, fill=GO + (int(255 * al),), width=11)
            th = math.radians(a0 + 75); px, py = c0 + ex * math.cos(th), c0 + ey * math.sin(th)
            tx_, ty_ = -ex * math.sin(th), ey * math.cos(th); nn = math.hypot(tx_, ty_); tx_, ty_ = tx_ / nn, ty_ / nn
            dl.polygon([(px + tx_ * 34, py + ty_ * 34), (px - ty_ * 20, py + tx_ * 20), (px + ty_ * 20, py - tx_ * 20)], fill=GO + (int(255 * al),))
        lay = lay.rotate(-ang, resample=Image.BICUBIC); o.alpha_composite(lay, (int(xc - lay.width / 2), int(yc - lay.height / 2)))
    # ejes y grados (comparación con la Tierra)
    al = bump(7.4, 8.0, 11.6, 12.2, t)
    if al > 0:
        for P_, ax, r, col, lab, ta in [(epos(t), AXE, RE, AZ, 'TIERRA', 7.6), (upos(t), axu(t), RU, CY, 'URANO', 8.6)]:
            a2 = al * min(1, max(0, (t - ta) / .3));
            if a2 <= 0: continue
            # vertical de referencia
            x0, y0, _ = proy(cam, wp(P_ - np.array([0, 0, r * 1.9]))); x1, y1, _ = proy(cam, wp(P_ + np.array([0, 0, r * 1.9])))
            for k in range(14):
                if k % 2 == 0: d.line((x0 + (x1 - x0) * k / 14, y0 + (y1 - y0) * k / 14, x0 + (x1 - x0) * (k + 1) / 14, y0 + (y1 - y0) * (k + 1) / 14), fill=(255, 255, 255, int(120 * a2)), width=3)
            eje(d, cam, P_, ax, r, col, a2)
            xc, yc, _ = proy(cam, wp(P_)); rp = cam[12] * r * K / proy(cam, wp(P_))[2]
            deg = '23°' if lab == 'TIERRA' else '98°'
            yl_ = min(yc + rp * 2.1 + 70, 1370); d.text((xc, yl_), deg, font=Fo(A, 84 if lab == 'URANO' else 64), fill=col + (int(255 * a2),), anchor='ms', stroke_width=4, stroke_fill=(0, 0, 0, int(170 * a2)))
            d.text((xc, yl_ + 48), lab, font=Fo(CH, 34), fill=(235, 235, 240, int(235 * a2)), anchor='ms', stroke_width=3, stroke_fill=(0, 0, 0, int(160 * a2)))
    # vista de la órbita: contador de años y polo norte
    al = bump(14.0, 14.6, 23.2, 23.8, t)
    if al > 0:
        P_ = upos(t); ax = axu(t); sd = -P_ / np.linalg.norm(P_); c_ = ax @ sd
        (xa, ya), (xb, yb) = eje(d, cam, P_, ax, RU * 1.6, CY, al, w=4)
        d.text((xb + 10, yb - 10), 'N', font=Fo(A, 44), fill=CY + (int(255 * al),), anchor='ls', stroke_width=3, stroke_fill=(0, 0, 0, 160))
        if c_ > .45: st, col, em = 'POLO NORTE: DE DÍA', GO, '☀️'
        elif c_ < -.45: st, col, em = 'POLO NORTE: DE NOCHE', (160, 175, 230), '🌑'
        else: st, col, em = 'POLO NORTE: AMANECER' if (np.cross(sd, ax)[2] > 0) else 'POLO NORTE: ATARDECER', (235, 235, 240), '🌗'
        x, y, z = proy(cam, wp(P_)); yy = y + 115
        fn = Fo(A, 52); ln = fn.getlength(st) + 58; xx = W / 2 - ln / 2; yy = 1435
        d.text((xx, yy), st, font=fn, fill=col + (int(255 * al),), anchor='ls', stroke_width=4, stroke_fill=(0, 0, 0, 170))
        e = emo(em, 44); e2 = e.copy(); e2.putalpha(e2.getchannel('A').point(lambda v: int(v * al))); o.alpha_composite(e2, (int(xx + fn.getlength(st) + 10), int(yy - 42)))
        yr = int(round(years(t)))
        sx, sy, _ = proy(cam, S0); d.text((sx, sy + 200), f'AÑO {yr}', font=Fo(A, 84), fill=(255, 255, 255, int(255 * al)), anchor='ms', stroke_width=5, stroke_fill=(0, 0, 0, 170))
        d.text((sx, sy + 244), 'de 84', font=Fo(N, 38), fill=(220, 220, 230, int(230 * al)), anchor='ms', stroke_width=3, stroke_fill=(0, 0, 0, 160))
        sx, sy, _ = proy(cam, S0); d.text((sx, sy + 95), 'SOL', font=Fo(A, 46), fill=GO + (int(255 * al),), anchor='ms', stroke_width=4, stroke_fill=(0, 0, 0, 170))
    # rebobinado
    al = bump(25.0, 25.2, 26.4, 26.7, t)
    if al > 0:
        e = emo('⏪', 90); e2 = e.copy(); e2.putalpha(e2.getchannel('A').point(lambda v: int(v * al * (.75 + .25 * math.sin(t * 20))))); o.alpha_composite(e2, (int(W / 2 - e.width / 2), 1300))
        d.text((W / 2, 1440), 'hace unos 4.000 millones de años', font=Fo(N, 44), fill=(235, 235, 240, int(240 * al)), anchor='ms', stroke_width=3, stroke_fill=(0, 0, 0, 160))
        for k in range(6):   # líneas de vídeo rebobinando
            yy = int((t * 900 + k * 330) % H); d.rectangle((0, yy, W, yy + 3), fill=(255, 255, 255, int(40 * al)))
    al = bump(25.3, 25.6, 30.9, 31.3, t)
    if al > 0:
        P_ = upos(t); ax = axu(t); xc, yc, zc = proy(cam, wp(P_)); rp = cam[12] * RU * K / zc
        xr, yr, _ = proy(cam, wp(P_ + ZC * RU)); a_ref = math.atan2(yr - yc, xr - xc)
        xa, ya, _ = proy(cam, wp(P_ + ax * RU)); a_ax = math.atan2(ya - yc, xa - xc)
        R1 = rp * 1.95
        for k_ in range(14):   # eje de referencia (vertical) en discontinua
            u0, u1 = -1 + k_ / 7, -1 + (k_ + .55) / 7
            d.line((xc + math.cos(a_ref) * R1 * 1.05 * u0, yc + math.sin(a_ref) * R1 * 1.05 * u0, xc + math.cos(a_ref) * R1 * 1.05 * u1, yc + math.sin(a_ref) * R1 * 1.05 * u1), fill=(255, 255, 255, int(150 * al)), width=3)
        dg = tilt(t); da = (a_ax - a_ref + math.pi) % TAU - math.pi
        if abs(da) > .02:
            st_, en_ = sorted((math.degrees(a_ref), math.degrees(a_ref + da)))
            for rr, wd, aa in ((R1 * .78, 26, 50), (R1 * .78, 5, 230)): d.arc((xc - rr, yc - rr, xc + rr, yc + rr), st_, en_, fill=GO + (int(aa * al),), width=wd)
        eje(d, cam, P_, ax, RU * .98, CY, al, w=5)
        am = a_ref + da / 2; tx_, ty_ = xc + math.cos(am) * R1 * .78 + (60 if math.cos(am) >= 0 else -60) * 1.4, yc + math.sin(am) * R1 * .78
        tx_ = min(max(tx_, 150), 930); ty_ = min(max(ty_, 560), 1330)
        d.text((tx_, ty_), f'{int(round(max(0, dg)))}°', font=Fo(A, 110), fill=GO + (int(255 * al),), anchor='mm', stroke_width=5, stroke_fill=(0, 0, 0, int(170 * al)))
        d.text((W / 2, 1440), 'RECREACIÓN', font=Fo(CS, 30), fill=(235, 235, 235, int(170 * al * sm(26.6, 27.0, t))), anchor='ms')
    # termómetro
    al = 0   # termómetro retirado (ya no se habla del frío)
    if al > 0:
        X, Y0, Y1 = 900, 900, 1320; d.rounded_rectangle((X - 22, Y0, X + 22, Y1), 22, fill=(255, 255, 255, int(50 * al)), outline=(255, 255, 255, int(160 * al)), width=3)
        lvl = .08 + .5 * (1 - eo((t - 32.2) / 1.6)); yl = Y1 - (Y1 - Y0) * lvl
        d.rounded_rectangle((X - 12, yl, X + 12, Y1 - 6), 12, fill=CY + (int(235 * al),)); d.ellipse((X - 40, Y1 - 30, X + 40, Y1 + 50), fill=CY + (int(235 * al),))
        v = int(round(15 + (-224 - 15) * eo((t - 32.2) / 1.6)))
        d.text((X - 60, yl + 14), f'{v} °C'.replace('-', '−'), font=Fo(A, 64), fill=CY + (int(255 * al),), anchor='rs', stroke_width=4, stroke_fill=(0, 0, 0, 170))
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
    sr = 48000; n = int(DUR * sr); r = np.random.default_rng(31); out = np.zeros((n, 2)); t = np.arange(n) / sr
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
    env = np.clip(t / 2.0, 0, 1) * (1 - np.clip((t - DUR + 1.5) / 1.5, 0, 1))
    pad = sum(np.sin(2 * np.pi * fq * t + r.uniform(0, 6)) * (1 + .3 * np.sin(2 * np.pi * .05 * t + k)) for k, fq in enumerate([46.2, 69.3, 92.5, 138.6]))
    out += (pad * .05 * env + lp(r.normal(size=n), 110) * .3 * env)[:, None]
    for a, b, lin in CAP: put(clic(.8), a + .05)
    for a in (4.9, 11.9, 23.5, 30.9): put(whoosh(1.9, .32), a)
    put(bouum(.8), 6.5); put(pop(1100, 380, .9), 7.6); put(pop(1300, 440, 1.0), 8.6); put(ding(1568, .5), 8.75); put(pop(1000, 360, .7), 9.6)
    last = -1
    for tt in np.arange(13.6, 23.5, 1 / 200):
        y = int(years(tt) / 3)
        if y != last: put(clic(.35), tt); last = y
    for tt in (14.6, 18.5, 23.4): put(ding(1318, .3), tt)
    Lr = int(1.5 * sr); k = np.arange(Lr) / sr; put(np.sin(2 * np.pi * np.cumsum(900 - 500 * k / 1.5) / sr) * .15 * np.sin(np.pi * k / 1.5) + bp(r.normal(size=Lr), 800, 4000) * .2 * np.sin(np.pi * k / 1.5), 25.2)   # rebobinado
    put(whoosh(1.6, .45, 120, 1200), TIMP - 1.6)
    [put({'whoosh': whoosh(.8, .25), 'pop': pop(1200, 420, .8), 'clic': clic(1.2), 'ding': ding(1568, .5)}[k_], at_ - (.4 if k_ == 'whoosh' else 0)) for at_, k_ in CI.sonidos(CIERRE, T_CIERRE)]
    last = None
    for tt in np.arange(25.2, TIMP + 3.0, 1 / 300):   # clic cada 10° de inclinación (rebobinado y vuelco)
        dd = int(tilt(tt) // 10)
        if last is not None and dd != last: put(clic(.5), tt)
        last = dd
    Lb = int(4 * sr); k = np.arange(Lb) / sr; put((np.sin(2 * np.pi * (36 + 70 * np.exp(-k / .08)) * k) * 1.6 + lp(r.normal(size=Lb), 500) * 3.0) * np.exp(-k / .9), TIMP)
    Lf = int(2 * sr); k = np.arange(Lf) / sr; put(np.sin(2 * np.pi * np.cumsum(1200 - 700 * k / 2) / sr) * .06 * np.exp(-k / 1.2) * 0, 32.2)    # el termómetro baja (retirado)
    put(ding(1046, .5), 33.9)
    put(pop(1250, 420, .9), 36.7); put(pop(1000, 360, .9), 36.9)
    out = np.tanh(out / np.abs(out).max() * 1.5) / np.tanh(1.5) * .9; out *= np.minimum(1, np.minimum(t / .05, (DUR - t) / .4))[:, None]
    with wave.open(HERE + '/build/ur_audio.wav', 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((out * 32767).astype(np.int16).tobytes())

if __name__ == '__main__':
    m = sys.argv[1]; os.makedirs('build', exist_ok=True)
    if m == 'prueba':
        for x in sys.argv[2:]: cv2.imwrite(f'build/ur_{float(x):05.2f}.jpg', cuadro(float(x))[..., ::-1], [1, 90]); print(x, flush=True)
    elif m == 'render':
        a, b, p, r = map(int, sys.argv[2:6]); os.makedirs('build/ur', exist_ok=True)
        for k in range(a, b)[r::p]:
            q = f'build/ur/{k:04d}.jpg'
            if not os.path.exists(q): cv2.imwrite(q + '.t.jpg', cuadro(k / FPS)[..., ::-1], [1, 95]); os.replace(q + '.t.jpg', q)
    elif m == 'audio': audio()
    elif m == 'montaje':
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', 'build/ur/%04d.jpg', '-i', 'build/ur_audio.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000',
                        '-c:v', 'libx264', '-preset', 'slow', '-crf', '19', '-maxrate', '6M', '-bufsize', '12M', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', 'out/YSTT_Urano_Tumbado.mp4'], check=True)
