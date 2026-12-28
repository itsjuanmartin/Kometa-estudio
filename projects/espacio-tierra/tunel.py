"""Túnel vertical en 3D con texturas fotográficas (Poly Haven, CC0): roca real con su mapa de normales, iluminada por la linterna del casco.
La cámara cae por el eje del pozo mirando hacia abajo. Cada material va pegado a su profundidad: los cambios de capa se ven venir desde el fondo."""
import numpy as np, cv2, os, math
TX = os.path.dirname(os.path.abspath(__file__)) + '/tex/'
_C = {}
def mat(nombre, tinte=(1, 1, 1), sat=1.0, gam=1.0):
    k = (nombre, tinte, sat, gam)
    if k not in _C:
        d = cv2.imread(TX + nombre + '_diff.jpg')[..., ::-1].astype(np.float32) / 255
        d = d ** 2.2; g = d.mean(2, keepdims=True); d = g + (d - g) * sat; d = np.clip(d * np.array(tinte, np.float32), 0, None) ** gam
        n = cv2.imread(TX + nombre + '_nor_gl.jpg')[..., ::-1].astype(np.float32) / 127.5 - 1
        pd, pn = [d], [n]
        for _ in range(6): pd.append(cv2.pyrDown(pd[-1])); pn.append(cv2.pyrDown(pn[-1]))
        _C[k] = (pd, pn)
    return _C[k]
def muestrea(pyr, u, v, lod):
    """u, v en repeticiones de la textura (envuelve); lod por píxel (0 = 2048 px)"""
    out = None; L = np.clip(lod, 0, len(pyr) - 1.001); l0 = np.floor(L).astype(np.int32); f = (L - l0)[..., None]
    res = np.zeros(u.shape + (3,), np.float32)
    for l in range(len(pyr)):
        m0 = l0 == l; m1 = l0 + 1 == l
        if not (m0.any() or m1.any()): continue
        t = pyr[l]; s = t.shape[0]
        x = ((u % 1) * s).astype(np.float32); y = ((v % 1) * s).astype(np.float32)
        smp = cv2.remap(t, x, y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
        res += smp * (m0[..., None] * (1 - f) + m1[..., None] * f)
    return res
class Pozo:
    def __init__(s, w, h, fov=78.):
        s.w, s.h = w, h; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        t = math.tan(math.radians(fov) / 2); s.X = (xx + .5 - w / 2) / (h / 2) * t; s.Y = (yy + .5 - h / 2) / (h / 2) * t
    def rayos(s, roll=0., tilt=(0., 0.)):
        # cámara mirando hacia abajo (+depth); X,Y del sensor -> dirección lateral en el plano del pozo
        c, sn = math.cos(roll), math.sin(roll); X = s.X * c - s.Y * sn; Y = s.X * sn + s.Y * c
        dx = X + tilt[0]; dz = Y + tilt[1]; dy = np.ones_like(X); n = np.sqrt(dx * dx + dy * dy + dz * dz)
        return dx / n, dy / n, dz / n
    def render(s, prof, capas, roll=0., tilt=(0., 0.), off=(0., 0.), R=1.0, luz=1.0, rug=1.0, emis=None):
        """prof: profundidad visual de la cámara (unidades del pozo). capas(yv) -> lista de (peso, material, escala, emisivo, brillo)
        off: la cámara no va justo por el eje (radio)."""
        dx, dy, dz = s.rayos(roll, tilt); ox, oz = off
        a = dx * dx + dz * dz + 1e-9; b = 2 * (ox * dx + oz * dz); cc = ox * ox + oz * oz - R * R
        t = (-b + np.sqrt(np.maximum(b * b - 4 * a * cc, 0))) / (2 * a)
        px, py, pz = ox + dx * t, dy * t, oz + dz * t
        th = np.arctan2(pz, px); u = th / (2 * math.pi) * 3.0; v = prof + py
        foot = t / s.h * 2 * math.tan(math.radians(39)) / np.maximum(np.sqrt(a) / np.sqrt(a + dy * dy), .05)   # tamaño del píxel en la pared
        nx, nz = -px / R, -pz / R
        col = np.zeros((s.h, s.w, 3), np.float32)
        for wgt, nm, esc, em, gl in capas(v):
            if isinstance(wgt, float) and wgt <= 0: continue
            if not isinstance(wgt, float) and wgt.max() <= 0: continue
            pd, pn = nm
            lod = np.log2(np.maximum(foot / esc * 2048, 1e-6)) + .8; uu = u * (3.0 / esc) / 3.0 * 1.0; vv = v / esc
            uu = th / (2 * math.pi) * (2 * math.pi * R / esc)
            alb = muestrea(pd, uu, vv, lod); nm_ = muestrea(pn, uu, vv, lod)
            # normal en espacio de la pared: tangente = dirección angular, bitangente = vertical
            tx, tz = -nz, nx
            Nx = nx * nm_[..., 2] + tx * nm_[..., 0] * rug; Ny = -nm_[..., 1] * rug; Nz = nz * nm_[..., 2] + tz * nm_[..., 0] * rug
            nn = np.sqrt(Nx * Nx + Ny * Ny + Nz * Nz) + 1e-6
            # linterna en la cámara (ligeramente arriba): luz = hacia la cámara
            Lx, Ly, Lz = -px / t, -py / t, -pz / t
            lam = np.clip((Nx * Lx + Ny * Ly + Nz * Lz) / nn, 0, 1)
            hx, hy, hz = Lx, Ly, Lz   # especular (vista = luz)
            spec = np.clip((Nx * hx + Ny * hy + Nz * hz) / nn, 0, 1) ** 24 * gl
            att = 1.0 / (1 + (t / 2.2) ** 2) * luz
            cone = np.exp(-((dx ** 2 + dz ** 2) / .55) ** 1.0) * .55 + .45
            c = alb * (lam * att * cone)[..., None] * 2.2 + (spec * att)[..., None] * .5
            if em is not None: c = c + em(alb, v, uu, vv, lam, att)
            c = c * np.exp(-t / 9.)[..., None]
            w_ = wgt if isinstance(wgt, float) else wgt[..., None]
            col += c * w_
        s.t = t; s.v = v; s.th = th
        return col
