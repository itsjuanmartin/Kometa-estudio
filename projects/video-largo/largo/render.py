"""python3 render.py v1 PLANO [paso resto]  -> build/v1/PLANO/NNNNN.jpg (n = fotograma global a 24 fps)"""
import os, sys, numpy as np, cv2, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import planos
FPS = 24
v, nombre = sys.argv[1], sys.argv[2]; paso, resto = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (1, 0)
L = planos.VIDEOS[v]; i = [p[0] for p in L].index(nombre); _, src, op, keys = L[i]
seguido = i + 1 < len(L) and abs(L[i + 1][3][0][0] - keys[-1][0]) < 1e-6
a, b = keys[0][0], keys[-1][0] + (planos.XF if seguido else 0)
ks = np.array(keys, float)
def motor(t):
    if t <= ks[-1, 0]: return float(np.interp(t, ks[:, 0], ks[:, 1]))
    s = (ks[-1, 1] - ks[-2, 1]) / (ks[-1, 0] - ks[-2, 0]); return float(ks[-1, 1] + s * (t - ks[-1, 0]))
PR = os.environ.get('PRUEBA')
out = PR + '/' + nombre if PR else f'{HERE}/build/{v}' + ('s' if os.environ.get('SIN_VISOR') else '') + f'/{nombre}'; os.makedirs(out, exist_ok=True)
import fuentes; F = fuentes.fuente(src)
ns = list(range(int(round(a * FPS)), int(round(b * FPS))))[resto::paso]
if PR: ns = [ns[0], ns[len(ns) // 2], ns[-1]]
for n in ns:
    q = f'{out}/{n:05d}.jpg'
    if os.path.exists(q): continue
    t0 = time.time(); x = F(motor(n / FPS), **op)
    cv2.imwrite(q + '.t.jpg', (np.clip(x, 0, 1)[..., ::-1] * 255 + .5).astype(np.uint8), [1, 93]); os.replace(q + '.t.jpg', q)
    print(nombre, n, round(time.time() - t0, 2), flush=True)
