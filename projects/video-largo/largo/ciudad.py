"""Ciudad flotante en las nubes de Venus: una cúpula transparente con la ciudad dentro (sobre imagen 1920x1080 float)."""
import numpy as np, cv2, math
W, H = 1920, 1080
def cupula(x, cx, cy, R, T, brillo=1., niebla=0.):
    x0, x1, y0, y1 = int(max(0, cx - R * 1.15)), int(min(W, cx + R * 1.15)), int(max(0, cy - R * 1.1)), int(min(H, cy + R * 1.5))
    if x1 <= x0 or y1 <= y0: return x
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32); X = (xx - cx) / R; Y = (yy - cy) / R; r2 = X * X + Y * Y
    den = (r2 < 1).astype(np.float32); nz = np.sqrt(np.clip(1 - r2, 0, 1)); fr = (1 - nz) ** 3
    reg = x[y0:y1, x0:x1].copy(); fondo = cv2.GaussianBlur(reg, (0, 0), 3)
    # dentro de la cúpula: el aire respirable (más claro, algo verde-azulado)
    dentro = fondo * .80 + np.array([.10, .14, .13], np.float32)
    # plataforma: elipse en Y=.35 con edificios
    plat = ((np.abs(X) < .88) & (np.abs(Y - .38) < .10 * np.sqrt(np.clip(1 - (X / .88) ** 2, 0, 1)))).astype(np.float32)
    ed = np.zeros_like(X); sh = np.zeros_like(X); luz = np.zeros_like(X); r = np.random.default_rng(3)
    for i in range(30):
        bx = r.uniform(-.68, .68); bw = r.uniform(.04, .10); bh = r.uniform(.12, .48) * (1 - abs(bx) * .8)
        m = (np.abs(X - bx) < bw / 2) & (Y < .36) & (Y > .36 - bh); ed = np.maximum(ed, m.astype(np.float32))
        sh = np.where(m, (X - bx) / bw + .5, sh)
        win = m & (np.sin((Y) * 160) > .55) & (np.sin((X - bx) * 210) > 0) & (r.random() > .15)
        luz = np.maximum(luz, win.astype(np.float32) * r.uniform(.5, 1))
    arbol = ((np.abs(Y - .30) < .04) & (np.abs(X) < .8) & (np.sin(X * 60) > -.2)).astype(np.float32) * (1 - ed)
    edc = np.array([.62, .58, .52], np.float32) * (1.05 - .55 * sh[..., None])          # luz del lado izquierdo
    c = dentro * (1 - ed[..., None]) + ed[..., None] * edc
    c = c * (1 - arbol[..., None] * .7) + arbol[..., None] * .7 * np.array([.20, .42, .18], np.float32)
    pl2 = ((np.abs(X) < .88) & (Y - .40 > 0) & (Y - .40 < .06 * np.sqrt(np.clip(1 - (X / .88) ** 2, 0, 1)))).astype(np.float32)
    c = c * (1 - plat[..., None]) + plat[..., None] * np.array([.60, .57, .52], np.float32) * (.8 + .3 * (Y[..., None] < .38))
    c = c * (1 - pl2[..., None]) + pl2[..., None] * np.array([.28, .26, .24], np.float32)
    c = c + luz[..., None] * np.array([1.0, .78, .42], np.float32) * (.8 + .2 * math.sin(T * 3))
    # el cristal: borde brillante y reflejo
    sp = np.exp(-(((X + .45) ** 2 + (Y + .52) ** 2) / .006)) * .55 + np.exp(-(((X + .45) ** 2 + (Y + .52) ** 2) / .05)) * .12
    c = c * np.array([1.0, .93, .80], np.float32) + (fr * .45 + sp)[..., None] * np.array([1.0, .95, .85], np.float32)
    # bajo la cúpula: anillo y cables
    ani = ((np.abs(Y - .55) < .05) & (np.abs(X) < .75)).astype(np.float32) * (r2 >= 1).astype(np.float32)
    cab = np.zeros_like(X)
    for bx in (-.6, -.2, .2, .6):
        cab = np.maximum(cab, (np.abs(X - bx * (1 - (Y - .6) * .5)) < .006) & (Y > .5) & (Y < 1.35))
    gond = (((X / .24) ** 2 + ((Y - 1.33) / .09) ** 2) < 1).astype(np.float32)
    est = np.clip(ani + cab + gond, 0, 1)[..., None]
    out = reg * (1 - den[..., None]) + c * den[..., None]
    out = out * (1 - est) + est * np.array([.25, .22, .20], np.float32) * (1 + .6 * gond[..., None])
    a = np.clip(den + est[..., 0], 0, 1)[..., None] * (1 - niebla)
    x[y0:y1, x0:x1] = reg * (1 - a) + (out * brillo) * a
    return x
def pinta(x, T, t0=0.):
    u = T - t0
    x = cupula(x, 1500 + 18 * math.sin(u * .3), 330 + 10 * math.sin(u * .5 + 1), 95, T, .9, .45)     # otra, lejos
    x = cupula(x, 760 + 40 * math.sin(u * .21), 470 + 22 * math.sin(u * .4), 300 + 4 * u, T)
    return x
