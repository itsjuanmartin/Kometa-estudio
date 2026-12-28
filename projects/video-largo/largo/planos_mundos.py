"""Planos hechos con mundos.py (globos y nubes tintadas). Cada función: T (s desde el inicio del plano) -> imagen float a RH."""
import numpy as np, math, cv2
import mundos as M
from mundos import sm, cam, globo, tono, visera, nubes
def pol(d, el, az): return np.array([d * math.cos(el) * math.cos(az), d * math.cos(el) * math.sin(az), d * math.sin(el)])
def lerp_log(a, b, k): return math.exp(math.log(a) * (1 - k) + math.log(b) * k)
TIERRA = dict(atm=(.18, .45, 1.2), noche=.18)
# ---------------- Tierra
def tierra_sale(T):     # te alejas de la Tierra (intro)
    k = sm(0, 14, T); d = lerp_log(2.5, 6.5, k); p = pol(d, .25, -.6 + .15 * k)
    c = cam(p, (0, 0, -.35 * (1 - k)), fov=52, roll=.06 * math.sin(T * .3))
    return visera(tono(globo(c, 'earth', eje=(.0, -.40, .92), giro=.25 + T * .01, sol=(1, -.9, .3), **TIERRA), 1.25))
def tierra_orbita(T):   # la Tierra desde la órbita baja, casco que se abre
    p = pol(1.32, .05, -.2 + T * .004); c = cam(p, pol(1, -.55, .35 + T * .004), fov=62)
    v = 1 - sm(4.6, 6.8, T)
    return visera(tono(globo(c, 'earth', eje=(.0, -.40, .92), giro=.4 + T * .004, sol=(1, -.2, .5), **TIERRA), 1.2), v)
def tierra_heroe(T):    # el final: la Tierra entera, amanece por el borde
    k = sm(0, 24, T); p = pol(lerp_log(3.0, 2.4, k), .12, 2.75 + .05 * k); c = cam(p, (0, 0, 0), fov=50, roll=.03 * math.sin(T * .2))
    s = pol(1, .25, 2.75 - 1.9 + 1.15 * sm(0, 8, T))
    return visera(tono(globo(c, 'earth', eje=(.0, -.40, .92), giro=1.1 + T * .006, sol=s, **TIERRA), 1.3), .35)
def tierra_globo(T):    # la Tierra tranquila: el único sitio sin marcador
    p = pol(lerp_log(3.0, 3.5, sm(0, 11, T)), .18, 3.55 + .02 * T); c = cam(p, (0, 0, -.15), fov=50)
    return visera(tono(globo(c, 'earth', eje=(.0, -.40, .92), giro=1.25 + T * .006, sol=pol(1, .3, 3.55 - 1.5), **TIERRA), 1.3), .5)
def tierra_fondo(T):    # pantalla final: la Tierra girando despacio, a la derecha
    p = pol(3.2, .1, 0.); c = cam(p, (0, -1.05, .1), fov=48)
    return tono(globo(c, 'earth', eje=(.0, -.40, .92), giro=T * .012, sol=(1, .6, .3), **TIERRA), 1.15)
def marte_globo(T):
    p = pol(lerp_log(4.2, 3.4, sm(0, 6, T)), .2, .3); c = cam(p, (0, 0, 0), fov=45)
    return visera(tono(globo(c, 'mars', eje=(.0, -.42, .9), giro=T * .03, sol=(1, -.3, .3), atm=(.32, .15, .08), noche=.15), 1.3))
# ---------------- Saturno
SAT = dict(anillo='saturn', atm=(.13, .11, .06))
def saturno_llega(T):
    k = sm(0, 12.6, T); p = pol(lerp_log(15, 4.6, k), .16 - .05 * k, .55 + .35 * k)
    c = cam(p, (0, 0, -.4 * k), fov=40, roll=-.05 + .04 * k)
    return visera(tono(globo(c, 'saturn', sol=(1, -.5, .35), giro=.3 + T * .02, **SAT), 1.3))
def saturno_polo(T):
    k = sm(0, 10.4, T); z = lerp_log(3.6, 1.75, k)
    c = cam(np.array([.55 - .3 * k, -.85 + .4 * k, z]), (0, 0, .92), up=(0, 1, 0), fov=50, roll=T * .012)
    return visera(tono(globo(c, 'saturn', sol=(1, -.5, .6), giro=.3 + T * .025, **SAT), 1.3))
def saturno_anillos(T):   # rozando el plano de los anillos
    a = .25 + T * .018; p = np.array([2.55 * math.cos(a), 2.55 * math.sin(a), .045 + .01 * math.sin(T * .5)])
    look = np.array([1.3 * math.cos(a + .55), 1.3 * math.sin(a + .55), -.02])
    c = cam(p, look, fov=62, roll=.04)
    return visera(tono(globo(c, 'saturn', sol=(1, -.3, .25), giro=.3 + T * .02, **SAT), 1.35))
def saturno_nubes(T):
    im, _ = nubes(T, 10.4 + T * .9, (.98, .86, .60), 1.05); return visera(tono(im, 1.12))
# ---------------- Urano
URA = dict(anillo='urano', r01=(1.36, 1.56), atm=(.09, .26, .30))
def urano_llega(T):
    k = sm(0, 16.4, T); p = pol(lerp_log(7.5, 3.4, k), .08, -1.35 + .25 * k); c = cam(p, (0, 0, 0), fov=42)
    return visera(tono(globo(c, 'uranus', eje=(.99, .0, .14), giro=T * .06, sol=(1, -.55, .15), **URA), 1.35))
def urano_nubes(T):
    im, _ = nubes(T, 11.5 + T * .85, (.60, .90, .95), .95); return visera(tono(im, 1.12))
# ---------------- Neptuno
def neptuno_viento(T):
    im, _ = nubes(T, 10.5 + T * 2.4, (.30, .50, 1.25), 1.0)
    h, w = im.shape[:2]; k = int(w * .035) | 1; ker = np.zeros((1, k), np.float32); ker[0] = 1 / k
    im = im * .45 + cv2.filter2D(im, -1, ker) * .55
    return visera(tono(im, 1.15))
def neptuno_diamantes(T):
    im, c = nubes(T, 24 + T * .6, (.22, .36, 1.0), .55); h, w = im.shape[:2]
    r = np.random.default_rng(7); n = 260; x = r.uniform(0, w, n); y0 = r.uniform(-h, h, n); v = r.uniform(.05, .22, n) * h; z = r.uniform(.3, 1, n)
    y = (y0 + v * T) % (h * 1.2) - h * .1; lay = np.zeros((h, w), np.float32)
    for i in range(n):
        tw = .5 + .5 * math.sin(T * 9 + i * 1.7); b = z[i] * (.6 + .9 * tw)
        cv2.line(lay, (int(x[i]), int(y[i] - v[i] * .02)), (int(x[i]), int(y[i])), float(b), 1, cv2.LINE_AA)
        if tw > .92: cv2.circle(lay, (int(x[i]), int(y[i])), 1, float(b * 2), -1, cv2.LINE_AA)
    g = cv2.GaussianBlur(lay, (0, 0), h / 300) * 2 + cv2.GaussianBlur(lay, (0, 0), h / 90) * .8 + lay
    im = im + g[..., None] * np.array([.85, .95, 1.1], np.float32)
    return visera(tono(im, 1.1))
def neptuno_globo(T):
    k = sm(0, 16, T); p = pol(lerp_log(3.3, 5.6, k), -.25, .4 + .3 * k); c = cam(p, (0, 0, 0), fov=42)
    return visera(tono(globo(c, 'neptune', eje=(.0, -.47, .88), giro=1.2 + T * .05, sol=(1, -.6, .3), atm=(.07, .16, .55), noche=.15), 1.3))
# ---------------- vídeo 2
def tierra_alerta(T):   # la Tierra desde la órbita, despacio (la alarma va en los rótulos)
    p = pol(lerp_log(2.4, 3.1, sm(0, 18, T)), .2, -.9 + T * .006); c = cam(p, (0, -.2, -.25), fov=50, roll=.03 * math.sin(T * .4))
    return visera(tono(globo(c, 'earth', eje=(.0, -.40, .92), giro=.8 + T * .004, sol=pol(1, .2, -.9 - 1.3), **TIERRA), 1.3))
def luna_llega(T):
    k = sm(0, 9.6, T); p = pol(lerp_log(4.2, 1.9, k), .1, .4 + .2 * k); c = cam(p, (0, 0, -.2 * k), fov=46)
    o = globo(c, 'earth', R=3.67, centro=(-60, -40, 6), eje=(0, -.4, .92), giro=.5, sol=(1, -.5, .2), atm=(.18, .45, 1.2))   # la Tierra al fondo
    return visera(tono(globo(c, 'luna', sol=(1, -.5, .2), base=o, estrellas=0., noche=.06), 1.3))
JUP = dict(atm=(.16, .12, .08))
def europa_llega(T):
    k = sm(0, 25.6, T); p = pol(lerp_log(5.0, 2.6, k), .10, 3.0 + .22 * k); c = cam(p, (0, .25 * k, -.1 * k), fov=48)
    o = globo(c, 'jupiter', R=26.0, centro=(150, 40, 8), sol=(-1, .35, .25), noche=.08, **JUP)                       # Júpiter enorme detrás
    return visera(tono(globo(c, 'europa', sol=(-1, .35, .25), base=o, estrellas=0., noche=.05), .95))
def titan_llega(T):
    k = sm(0, 10.1, T); p = pol(lerp_log(4.6, 1.8, k), .15, -.4 + .2 * k); c = cam(p, (0, 0, -.2 * k), fov=46)
    o = globo(c, 'saturn', R=9.1, centro=(-70, 45, 12), anillo='saturn', eje=(.2, -.3, .93), sol=(1, -.2, .3), atm=(.13, .11, .06))
    return visera(tono(globo(c, 'titan', sol=(1, -.2, .3), base=o, estrellas=0., atm=(1.1, .62, .22), noche=.12), 1.3))
TIT = (1.05, .66, .30)
def titan_nubes(T):
    im, _ = nubes(T, 10.2 + T * .62, TIT, .95); h, w = im.shape[:2]
    neb = np.array([.50, .30, .12], np.float32) * (.5 + .5 * np.linspace(1, 0, h)[:, None, None])
    return visera(tono(im * .85 + neb * .18, 1.12))
def alas(im, T):
    h, w = im.shape[:2]; m = np.zeros((h, w), np.float32); fl = math.sin(T * 2.2) * .04
    for sg in (-1, 1):
        x0 = w / 2 + sg * w * .14; pts = np.array([[x0, h * .98], [w / 2 + sg * w * .58, h * (.62 + fl)], [w / 2 + sg * w * .72, h * (.70 + fl)], [w / 2 + sg * w * .38, h * 1.05]], np.int32)
        cv2.fillPoly(m, [pts], 1., cv2.LINE_AA)
        for k in range(4):   # varillas
            a = k / 4; cv2.line(m, (int(x0), int(h * 1.02)), (int(w / 2 + sg * w * (.58 + .12 * a)), int(h * (.62 + fl + .08 * a))), 1.6, 2, cv2.LINE_AA)
    m = cv2.GaussianBlur(m, (0, 0), 1.2)
    mem = np.clip(m, 0, 1)[..., None]; var = np.clip(m - 1, 0, 1)[..., None]
    return im * (1 - mem * .80) + mem * .80 * np.array([.30, .16, .07], np.float32) * (.5 + im.mean()) + var * np.array([.08, .05, .03], np.float32) - var * im * .3
def titan_vuelo(T):
    im, _ = nubes(T, 11.0 + T * .45, TIT, .95); h, w = im.shape[:2]
    neb = np.array([.6, .38, .16], np.float32); im = im * .85 + neb * .15
    return visera(tono(alas(im, T), 1.15))
