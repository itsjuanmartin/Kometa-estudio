"""Diamantes de verdad: octaedros/talla brillante en 3D con facetas, reflejos del entorno, fuego (dispersión de colores),
destellos en estrella y bokeh. capa(h, w, T, entorno) -> imagen HDR aditiva + máscara de oclusión."""
import numpy as np, cv2, math
from functools import lru_cache

@lru_cache(None)
def gema(kind):
    """vértices y caras (triángulos) de una gema: 'oct' = octaedro natural, 'bri' = talla brillante simplificada"""
    if kind == 'oct':
        V = np.array([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1.15], [0, 0, -1.15]], float)
        Fc = [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]
        return V, Fc
    n = 8; V = [[0, 0, .42]]; Fc = []
    for i in range(n): a = 2 * math.pi * i / n; V.append([.55 * math.cos(a), .55 * math.sin(a), .42])          # mesa
    for i in range(n): a = 2 * math.pi * (i + .5) / n; V.append([math.cos(a), math.sin(a), .12])               # cintura
    V.append([0, 0, -1.0])                                                                                      # culata
    for i in range(n):
        a, b = 1 + i, 1 + (i + 1) % n; c = 1 + n + i; cp = 1 + n + (i - 1) % n
        Fc += [(0, a, b), (a, c, b), (a, cp, c)]
    for i in range(n): Fc.append((1 + n + i, 1 + n + (i + 1) % n, 2 * n + 1))
    return np.array(V, float), Fc

def rot(a, b, c):
    ca, sa, cb, sb, cc, sc = math.cos(a), math.sin(a), math.cos(b), math.sin(b), math.cos(c), math.sin(c)
    return np.array([[1, 0, 0], [0, ca, -sa], [0, sa, ca]]) @ np.array([[cb, 0, sb], [0, 1, 0], [-sb, 0, cb]]) @ np.array([[cc, -sc, 0], [sc, cc, 0], [0, 0, 1]])

def hsv(hh):
    return np.array([max(0, min(1, abs((hh * 6 + k) % 6 - 3) - 1)) for k in (0, 4, 2)], np.float32)   # arcoíris (R,G,B)

def destello(o, x, y, s, col, ang=.35):
    for k, (L, a) in enumerate(((s * 9, ang), (s * 9, ang + math.pi / 2), (s * 4.5, ang + math.pi / 4), (s * 4.5, ang - math.pi / 4))):
        dx, dy = math.cos(a) * L, math.sin(a) * L; th = max(1, int(s * (.5 if k < 2 else .35)))
        cv2.line(o, (int(x - dx), int(y - dy)), (int(x + dx), int(y + dy)), tuple(float(c) * (.8 if k < 2 else .45) for c in col), th, cv2.LINE_AA)
    cv2.circle(o, (int(x), int(y)), max(1, int(s * 1.1)), tuple(float(c) * 2.2 for c in col), -1, cv2.LINE_AA)

def capa(h, w, T, env=(.25, .45, 1.2), n=95, seed=7, caida=.075, heroe=True):
    """lluvia de diamantes cayendo despacio (cámara lenta); devuelve (aditivo HDR, oclusión 0..1)"""
    r = np.random.default_rng(seed)
    Z = r.uniform(1.4, 9, n); X = r.uniform(-1.1, 1.1, n) * Z * w / h; Y0 = r.uniform(-1.3, 1.3, n); S = r.uniform(.05, .12, n)
    A0 = r.uniform(0, 6.3, (n, 3)); Wr = r.normal(0, .35, (n, 3)); K = r.random(n) < .25; Vf = r.uniform(.6, 1.4, n)
    if heroe:   # uno grande que pasa cerca de la cámara
        X = np.append(X, -.35 + .05 * T); Y0 = np.append(Y0, -.6); Z = np.append(Z, 1.25 + .02 * T); S = np.append(S, .2)
        A0 = np.vstack([A0, [.4, .2, 0]]); Wr = np.vstack([Wr, [.12, .22, .05]]); K = np.append(K, False); Vf = np.append(Vf, .9)
    env = np.array(env, np.float32); L = np.array([-.5, -.7, .5]); L /= np.linalg.norm(L); f = h * 1.2
    add = np.zeros((h, w, 3), np.float32); occ = np.zeros((h, w), np.float32); fl = []
    for i in np.argsort(-Z):
        y = ((Y0[i] + caida * Vf[i] * T * 3 / Z[i] ** .5 + 1.3) % 2.6) - 1.3 if i < n else Y0[i] + .028 * T
        z = Z[i]; cx, cy = w / 2 + X[i] / z * h * .5, h / 2 + y * h * .5; s = S[i] / z * f
        if not (-s * 2 < cx < w + s * 2 and -s * 2 < cy < h + s * 2) or s < .8: continue
        V, Fc = gema('oct' if K[i] else 'bri'); R = rot(*(A0[i] + Wr[i] * T)); P = V @ R.T
        depth = 1 / (1 + (z / 6) ** 2)   # niebla: lejos se funden con el azul
        lay = np.zeros((h, w, 3), np.float32) if s > 6 else None
        for fa in sorted(Fc, key=lambda q: P[list(q), 2].mean()):
            p = P[list(fa)]; nrm = np.cross(p[1] - p[0], p[2] - p[0]); nn = np.linalg.norm(nrm)
            if nn < 1e-9: continue
            nrm /= nn
            if nrm[2] > 0: nrm = -nrm
            pts = np.int32(np.stack([cx + p[:, 0] * s, cy + p[:, 1] * s], 1))
            dif = max(0, -nrm @ L); refl = nrm - 2 * (nrm @ np.array([0, 0, -1.])) * np.array([0, 0, -1.])
            ph = math.sin(nrm[0] * 11 + nrm[1] * 8 + nrm[2] * 5 + T * 1.3 + i * 1.9); up = .5 + .5 * -refl[1]
            spec = max(0, refl @ -L) ** 14 * 4 + max(0, ph) ** 16 * 3.5
            fire = hsv((nrm[0] * 1.7 + nrm[1] * 1.3 + T * .06 + i * .13) % 1) * max(0, -ph) ** 8 * 2.4
            col = env * (.05 + .35 * up ** 2) + np.array([.95, .97, 1.0], np.float32) * (dif * .18 + spec) + fire
            col = col * (.35 + .65 * depth)
            tgt = lay if lay is not None else add
            cv2.fillConvexPoly(tgt, pts, tuple(float(c) for c in col), cv2.LINE_AA)
            if s > 3: cv2.polylines(tgt, [pts], True, tuple(float(c) * .6 + .22 * depth for c in col), max(1, int(s / 30)), cv2.LINE_AA)
        if lay is not None:
            m = (lay.max(2) > 0).astype(np.float32); m = cv2.GaussianBlur(m, (0, 0), .8)
            add = add * (1 - m[..., None]) + lay; occ = np.maximum(occ, m * .85)
        tw = max(0, math.sin(T * 2.3 + i * 2.1)) ** 22
        if tw > .05: fl.append((cx + s * .3, cy - s * .4, max(1.5, s * .16) * (.6 + tw), hsv((i * .37 + T * .05) % 1) * .35 + .75, tw * depth))
    o = np.zeros((h, w, 3), np.float32)
    for x, y, s, c, a in fl: destello(o, x, y, s, c * a * 2.0)
    add += o + cv2.GaussianBlur(o, (0, 0), h / 200) * 1.5
    # bokeh: luces desenfocadas delante de la cámara
    b = np.zeros((h, w, 3), np.float32); rb = np.random.default_rng(seed + 50)
    for j in range(14):
        x = (rb.uniform(0, 1) * w + T * rb.uniform(-6, 6)) % w; y = (rb.uniform(0, 1) * h + T * h * .012 * rb.uniform(.5, 1.5)) % h; rad = int(h * rb.uniform(.03, .08))
        cv2.circle(b, (int(x), int(y)), rad, tuple(float(c) for c in (hsv(rb.random()) * .25 + env * .2) * rb.uniform(.15, .4)), -1, cv2.LINE_AA)
    add += cv2.GaussianBlur(b, (0, 0), h / 220)
    return add, occ
