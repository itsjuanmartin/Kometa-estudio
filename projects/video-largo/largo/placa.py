"""Placas 16:9 desde los motores de los Shorts (sin rótulos).
ASPECTO=1.7778 RH=1080 python3 placa.py PROYECTO MODULO SALIDA spec.json [paso resto]
spec.json: [[n, T], ...]  ->  SALIDA/NNNNN.jpg (1920x1080)"""
import os, sys, json, importlib, numpy as np, cv2
os.environ.setdefault('ASPECTO', '1.7778')
proy, mod, sal, spec = sys.argv[1:5]; paso, resto = (int(sys.argv[5]), int(sys.argv[6])) if len(sys.argv) > 6 else (1, 0)
spec = json.load(open(spec)) if spec.endswith('.json') else [[int(a), float(b)] for a, b in (x.split(':') for x in spec.split(','))]
sal = os.path.abspath(sal); os.makedirs(sal, exist_ok=True)
sys.path.insert(0, os.path.abspath(proy)); os.chdir(os.path.abspath(proy)); M = importlib.import_module(mod)
W, H = 1920, 1080
for n, T in spec[resto::paso]:
    q = f'{sal}/{n:05d}.jpg'
    if os.path.exists(q): continue
    x = M.escena(T)
    x = cv2.resize(np.clip(x, 0, 4), (W, H), interpolation=cv2.INTER_LANCZOS4); x = x + (x - cv2.GaussianBlur(x, (0, 0), 1.4)) * .30
    cv2.imwrite(q + '.t.jpg', (np.clip(x, 0, 1)[..., ::-1] * 255 + .5).astype(np.uint8), [1, 94]); os.replace(q + '.t.jpg', q); print(n, flush=True)
