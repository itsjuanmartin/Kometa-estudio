"""Relieve de Plutón (4096², km, cuadro de 160 km): llanura de hielo de nitrógeno en celdas (Sputnik Planitia), hoyos y montañas de hielo de agua."""
import numpy as np, os
from scipy.spatial import cKDTree
N = 4096; L = 160.; PX = L / N
def hace():
    r = np.random.default_rng(31); k = np.fft.fftfreq(N) * N; kk = np.hypot(k[:, None], k[None]); kk[0, 0] = 1
    def fbm(b, lo):
        y = np.real(np.fft.ifft2(np.fft.fft2(r.normal(size=(N, N))) * kk ** (-b / 2 - .5) * (kk >= lo))); return ((y - y.mean()) / y.std()).astype(np.float32)
    g = (np.arange(N) + .5) * PX; X, Z = np.meshgrid(g, g)
    # celdas de convección de 10-30 km separadas por surcos
    pts = []; 
    while len(pts) < 95:
        p = r.uniform(0, L, 2)
        if all(min(abs(p[0] - q[0]), L - abs(p[0] - q[0])) ** 2 + min(abs(p[1] - q[1]), L - abs(p[1] - q[1])) ** 2 > 11 ** 2 for q in pts): pts.append(p)
    tr = cKDTree(np.array(pts), boxsize=L); P = np.stack([X.ravel(), Z.ravel()], 1) % L
    d, _ = tr.query(P, k=2, workers=4); e = ((d[:, 1] - d[:, 0]) / 2).reshape(N, N).astype(np.float32)
    w1 = fbm(2.2, 6) * .25; e2 = e * (1 + w1 * .3)
    h = -.10 * np.exp(-(e2 / .55) ** 2) + .045 * np.clip(e2 / 5, 0, 1) ** .6 + .012 * fbm(2.4, 3)
    # montañas de bloques de hielo de agua al fondo (franja de 30 km)
    cx = 128.; dx = np.minimum(np.abs(X - cx), L - np.abs(X - cx)); band = np.clip((16 - dx + fbm(2.4, 2) * 5) / 7, 0, 1) ** 1.5 * (.6 + .4 * np.clip(fbm(2.6, 2) + .3, 0, 1))
    rid = np.clip(1 - np.abs(fbm(2.9, 3)) * .6, 0, 1) ** 1.6; blk = np.clip((fbm(2.2, 6) + .3) * 2.0, 0, 1)
    mont = band * (2.1 * rid * (.5 + .5 * blk) + .10 * fbm(2.4, 12) * band)
    import cv2; mont = cv2.GaussianBlur(mont, (0, 0), 4) + .03 * fbm(2.0, 40) * band
    h = h * (1 - band) + mont
    # hoyos de sublimación: agrupados cerca de los bordes de las celdas
    for i in range(2600):
        while True:
            c = r.uniform(0, L, 2); ix, iz = int(c[0] / PX), int(c[1] / PX)
            if e[iz % N, ix % N] < 3.5 and r.random() < .7: break
        R = r.uniform(.06, .45); n = int(R * 2.2 / PX) + 2; a = np.arange(-n, n + 1); i_ = np.ix_((iz + a) % N, (ix + a) % N)
        dd = np.hypot(a[None] * PX, a[:, None] * PX) / R; h[i_] += np.where(dd < 1, -R * .18 * (1 - dd ** 2), R * .03 * np.exp(-((dd - 1) / .3) ** 2)) * (1 - band[i_])
    h += fbm(1.6, 60) * .004
    return h.astype(np.float32)
if __name__ == '__main__':
    h = hace(); print(h.min(), h.max(), h.std()); np.save(os.path.dirname(os.path.abspath(__file__)) + '/build/relieve.npy', h)
