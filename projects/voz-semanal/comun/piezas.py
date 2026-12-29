"""Piezas reutilizables: impacto con salpicadura fundida, anillo de escombros, rayo, reloj, cristal onírico,
burbujas, campana + botón de seguir, globo de comentario, flechas/medidas."""
import numpy as np, cv2, math
from functools import lru_cache
import motor as M
W, H = M.W, M.H

def impacto(img, P, ang, tr, seed=1, n=320, vel=900., k=1., frio=2.2, cono=.75, gotas=46):
    """salpicadura de roca fundida desde P (px) hacia el ángulo ang (rad, pantalla). tr: segundos desde el choque"""
    if tr < 0: return
    r = np.random.default_rng(seed)
    a = ang + r.normal(0, cono, n); s = vel * (.25 + r.random(n) ** 1.5 * .95); dr = 1.3 + r.random(n) * 1.6
    f = lambda x: (1 - np.exp(-x * dr)) / dr
    d = np.stack([np.cos(a), np.sin(a)], 1)
    p = P + d * (s * f(tr))[:, None]; q = P + d * (s * f(max(0, tr - .06)))[:, None]
    heat = np.exp(-tr / frio * (0.6 + r.random(n)))
    col = np.stack([1.6 * heat + .25, .95 * heat ** 1.6 + .05, .45 * heat ** 3], 1) * k
    rad = (1.2 + r.random(n) * 2.8) * (0.4 + .6 * heat)
    M.glow_pts(img, p, rad, col, 1., (0.8, 3.5), lineas=q)
    if gotas:
        a = ang + r.normal(0, cono * .8, gotas); s = vel * (.15 + r.random(gotas) * .55); dr = .9 + r.random(gotas)
        f = (1 - np.exp(-tr * dr)) / dr; p = P + np.stack([np.cos(a), np.sin(a)], 1) * (s * f)[:, None]
        heat = np.exp(-tr / (frio * 1.4)); rad = (3 + r.random(gotas) * 9) * (1 - .3 * min(1, tr / 4))
        col = np.array([1.5 * heat + .3, .7 * heat ** 1.4 + .08, .2 * heat ** 2.5]) * k
        M.glow_pts(img, p, rad, col, 1., (1.2, 6.))

def anillo(img, cx, cy, R, t, k_junta=0., luna_ang=0., n=900, seed=4, inc=.28, delante=None, k=1.):
    """anillo de escombros alrededor de un planeta. delante: True dibuja solo la mitad delantera, False la de atrás.
    k_junta 0..1 junta los trozos hacia la posición de la luna (luna_ang)"""
    r = np.random.default_rng(seed)
    th0 = r.random(n) * M.TAU; rr = 1.3 + r.random(n) ** 1.3 * .8; hz = r.normal(0, .03, n)
    th = th0 + t * .35 / rr ** 1.5
    if k_junta > 0:
        dth = (th - luna_ang + math.pi) % M.TAU - math.pi
        th = th - dth * k_junta ** .8; rr = rr + (1.75 - rr) * k_junta ** .8
    x = cx + np.cos(th) * rr * R; y = cy + (np.sin(th) * rr * inc + hz) * R; z = np.sin(th)
    sel = np.ones(n, bool) if delante is None else (z > 0 if delante else z <= 0)
    heat = .55 + .45 * r.random(n)
    col = np.stack([1.25 * heat, .55 * heat ** 1.5, .2 * heat ** 2], 1) * k
    rad = 1.2 + r.random(n) * 3.0
    M.glow_pts(img, np.stack([x, y], 1)[sel], rad[sel], col[sel] * 1.4, 1., (0.7, 3.))

def rayo_pts(x0, y0, x1, y1, seed, rough=.22, depth=6):
    r = np.random.default_rng(seed); P = [(x0, y0), (x1, y1)]
    for _ in range(depth):
        Q = [P[0]]
        for a, b in zip(P[:-1], P[1:]):
            mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2; L = math.hypot(b[0] - a[0], b[1] - a[1])
            nx, ny = -(b[1] - a[1]) / (L + 1e-6), (b[0] - a[0]) / (L + 1e-6); o = r.normal(0, rough) * L
            Q += [(mx + nx * o, my + ny * o), b]
        P = Q
    return np.array(P, np.float32)

def rayo(img, pts, k=1., col=(1.4, 1.2, 2.2)):
    g = np.zeros((H // 2, W // 2, 3), np.float32)
    cv2.polylines(g, [(pts / 2 * 16).astype(np.int32)], False, col, 2, cv2.LINE_AA, 4)
    img += (g * 1.5 + cv2.GaussianBlur(g, (0, 0), 6) * 6 + cv2.GaussianBlur(g, (0, 0), 30) * 10).repeat(2, 0).repeat(2, 1)[:H, :W] * k

def reloj(img, cx, cy, R, horas, k=1.):
    """esfera de reloj de 24 h: la cuña rellena muestra 'horas'"""
    g = np.zeros((H, W, 3), np.float32); c = (int(cx), int(cy))
    cv2.circle(g, c, int(R * 1.04), (.05, .04, .1), -1, cv2.LINE_AA)
    cv2.ellipse(g, c, (int(R * .92), int(R * .92)), -90, 0, 360 * horas / 24, (1.0, .62, .15), -1, cv2.LINE_AA)
    cv2.circle(g, c, int(R), (1.0, .9, .7), max(4, int(R * .05)), cv2.LINE_AA)
    for i in range(24):
        a = i / 24 * M.TAU - math.pi / 2; l = .80 if i % 6 == 0 else .88
        cv2.line(g, (int(cx + math.cos(a) * R * l), int(cy + math.sin(a) * R * l)), (int(cx + math.cos(a) * R * .95), int(cy + math.sin(a) * R * .95)), (1, 1, 1), 5 if i % 6 == 0 else 2, cv2.LINE_AA)
    a = horas / 24 * M.TAU - math.pi / 2
    cv2.line(g, c, (int(cx + math.cos(a) * R * .8), int(cy + math.sin(a) * R * .8)), (1, 1, 1), max(5, int(R * .05)), cv2.LINE_AA)
    cv2.circle(g, c, int(R * .06), (1, .8, .4), -1, cv2.LINE_AA)
    m = (g.max(2) > 0).astype(np.float32)[..., None] * k
    img[:] = img * (1 - m) + g * m
    img += cv2.GaussianBlur(g * np.array([1, .6, .2], np.float32), (0, 0), 25) * .35 * k

def cristal(img, cx, cy, S, yaw, pitch=.35, col=(1.0, .55, .25), k=1.):
    """cristal de circón (prisma de 4 caras con puntas) con brillo onírico"""
    a, h, p = .26, 1.0, .38
    V = np.array([[sx * a, sy * a, sz * h] for sz in (-1, 1) for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1))] + [[0, 0, h + p], [0, 0, -h - p]], np.float32)
    Fc = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)] + [(4 + i, 4 + (i + 1) % 4, 8) for i in range(4)] + [((i + 1) % 4, i, 9) for i in range(4)]
    R = M.rotm(yaw, pitch, .3); P = V @ R.T
    L = M.nrm((-.5, .6, .7)); cb = np.array(col, np.float32)
    g = np.zeros((H, W, 3), np.float32); faces = []
    for f in Fc:
        q = P[list(f)]; n = np.cross(q[1] - q[0], q[2] - q[0]); n /= np.linalg.norm(n) + 1e-9
        if n[2] <= 0: continue
        faces.append((q[:, 2].mean(), q, n))
    for _, q, n in sorted(faces, key=lambda z: z[0]):
        dif = max(0, n @ np.array([L[0], -L[1], L[2]])); spec = max(0, n[2]) ** 18
        c = cb * (.35 + .9 * dif) + np.array([1, .9, .8]) * spec * .9 + np.array([.3, .15, .05]) * (1 - n[2]) * .5
        pts = np.stack([cx + q[:, 0] * S, cy - q[:, 1] * S], 1)
        cv2.fillPoly(g, [(pts * 16).astype(np.int32)], tuple(float(v) for v in c), cv2.LINE_AA, 4)
        cv2.polylines(g, [(pts * 16).astype(np.int32)], True, tuple(float(v) for v in np.minimum(c * 1.6 + .2, 2)), 2, cv2.LINE_AA, 4)
    m = (g.max(2) > 0).astype(np.float32)[..., None]
    img += cv2.GaussianBlur(g, (0, 0), S * .25) * .8 * k
    img[:] = img * (1 - m * k) + g * m * k

def burbujas(img, t, n=60, seed=2, x0=0, x1=W, y0=H, y1=0, vel=160, rad=(6, 22), col=(.7, 1.0, 1.0), k=1.):
    r = np.random.default_rng(seed); g = np.zeros((H // 2, W // 2, 3), np.float32)
    for i in range(n):
        ph = r.random(); sp = vel * (.6 + r.random() * .8); rr = rad[0] + r.random() * (rad[1] - rad[0])
        span = abs(y0 - y1) + 100; yy = y0 - ((ph * span + t * sp) % span); xx = x0 + r.random() * (x1 - x0) + math.sin(t * 2 + i) * 14
        cv2.circle(g, (int(xx * 8), int(yy * 8)), int(rr * 8), col, 2, cv2.LINE_AA, 4)
        cv2.circle(g, (int((xx - rr * .35) * 8), int((yy - rr * .35) * 8)), int(rr * 2), (1, 1, 1), -1, cv2.LINE_AA, 4)
    img += (g + cv2.GaussianBlur(g, (0, 0), 4) * .8).repeat(2, 0).repeat(2, 1) * k

def campana(img, cx, cy, S, ang, col=(1.0, .85, .3), k=1.):
    g = np.zeros((H, W, 3), np.float32); c = tuple(col)
    R = cv2.getRotationMatrix2D((0, 0), ang, 1.)
    def tr(p): p = np.array(p, np.float32); return (p @ R[:, :2].T + [cx, cy])
    body = [(-.55, .45), (-.5, .1), (-.42, -.35), (-.25, -.6), (0, -.68), (.25, -.6), (.42, -.35), (.5, .1), (.55, .45), (.7, .55), (-.7, .55)]
    cv2.fillPoly(g, [(tr(np.array(body) * S) * 16).astype(np.int32)], c, cv2.LINE_AA, 4)
    q = tr(np.array([[0, .72]]) * S)[0]; cv2.circle(g, (int(q[0]), int(q[1])), int(S * .16), c, -1, cv2.LINE_AA)
    q = tr(np.array([[0, -.78]]) * S)[0]; cv2.circle(g, (int(q[0]), int(q[1])), int(S * .1), c, -1, cv2.LINE_AA)
    m = (g.max(2) > 0).astype(np.float32)[..., None] * k
    img[:] = img * (1 - m) + g * m; img += cv2.GaussianBlur(g, (0, 0), S * .3) * .5 * k

def boton(img, cx, cy, txt, t, col=(.95, .15, .2), k=1.):
    """botón 'SEGUIR' con campana que se balancea"""
    from PIL import Image, ImageDraw
    f = M.fuente('Nunito-Black.ttf', 70); tw = f.getbbox(txt)[2]; w, h = tw + 230, 130
    im = Image.new('RGBA', (w + 40, h + 40)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((20, 20, 20 + w, 20 + h), 65, fill=tuple(int(c * 255) for c in col) + (255,))
    d.text((150, 20 + h / 2), txt, font=f, fill=(255, 255, 255, 255), anchor='lm')
    a = np.asarray(im, np.float32) / 255; M.pega(img, a, cx, cy, 1., k)
    campana(img, cx - (w + 40) / 2 + 85, cy, 46, math.sin(t * 9) * 22 * math.exp(-((t * 1.3) % 2.2)), (1, 1, 1), k)

def globo(img, cx, cy, t, k=1., txt=None):
    """globo de comentario con tres puntos escribiendo"""
    from PIL import Image, ImageDraw
    w, h = 560, 230; im = Image.new('RGBA', (w + 40, h + 90)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((20, 20, 20 + w, 20 + h), 60, fill=(255, 255, 255, 245)); d.polygon([(110, 20 + h - 5), (90, h + 80), (190, 20 + h - 5)], fill=(255, 255, 255, 245))
    a = np.asarray(im, np.float32) / 255; M.pega(img, a, cx, cy, 1., k)
    for i in range(3):
        b = max(0, math.sin(t * 7 - i * .9)) * 22
        M.disco(img, cx - 110 + i * 110, cy - 45 + 0 - b, 30, (.35, .25, .6), k)

def flecha_doble(img, x0, y, x1, col=(1, .85, .4), k=1.):
    g = np.zeros((H, W, 3), np.float32)
    cv2.arrowedLine(g, (int((x0 + x1) / 2), int(y)), (int(x0), int(y)), col, 6, cv2.LINE_AA, 0, .12)
    cv2.arrowedLine(g, (int((x0 + x1) / 2), int(y)), (int(x1), int(y)), col, 6, cv2.LINE_AA, 0, .12)
    m = (g.max(2) > 0).astype(np.float32)[..., None] * k; img[:] = img * (1 - m) + g * m; img += cv2.GaussianBlur(g, (0, 0), 10) * .5 * k

def texto(img, txt, x, y, size=40, col=(1, 1, 1), k=1., anchor='mm'):
    from PIL import Image, ImageDraw
    f = M.fuente('Nunito-Black.ttf', size); bb = f.getbbox(txt); w, h = bb[2] - bb[0] + 20, bb[3] - bb[1] + 20
    im = Image.new('RGBA', (w, h)); ImageDraw.Draw(im).text((w / 2, h / 2), txt, font=f, fill=tuple(int(c * 255) for c in col) + (255,), anchor='mm', stroke_width=max(2, size // 14), stroke_fill=(10, 6, 25, 255))
    M.pega(img, np.asarray(im, np.float32) / 255, x, y, 1., k)
