"""Fuentes de imagen para los vídeos largos: cada una devuelve f(T, **op) -> imagen 1920x1080 float (0-1), sin rótulos.
Cada plano se renderiza en su propio proceso (los motores comparten nombres de módulo)."""
import os, sys, math, importlib, numpy as np, cv2
os.environ.setdefault('ASPECTO', '1.7778')
HERE = os.path.dirname(os.path.abspath(__file__)); P = os.path.abspath(HERE + '/../..')
W, H = 1920, 1080
def sm(a, b, x): x = min(1, max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x)
def sube(x):
    x = cv2.resize(np.clip(x, 0, 4).astype(np.float32), (W, H), interpolation=cv2.INTER_LANCZOS4); return x + (x - cv2.GaussianBlur(x, (0, 0), 1.4)) * .30
def modulo(carpeta, nombre):
    d = P + '/' + carpeta; os.chdir(d); sys.path.insert(0, d); m = importlib.import_module(nombre); os.chdir(d); return m
def fuente(nombre):
    if nombre in ('venus', 'tierra', 'marte'):
        m = modulo('espacio-venus' if nombre != 'tierra' else 'espacio-tierra', nombre)
        def f(T, **o):
            x = sube(m.escena(T)); L = x.mean(2, keepdims=True)
            if o.get('tinte') == 'rojo': x = L * np.array([1.25, .62, .38], np.float32)
            if o.get('tinte') == 'hielo': x = L ** 1.1 * np.array([.70, .95, 1.25], np.float32)
            if o.get('tinte') == 'titan': x = L ** 1.15 * np.array([1.05, .66, .34], np.float32) * .85
            if o.get('ciudad'): sys.path.insert(0, HERE); import ciudad; x = ciudad.pinta(x, T, o.get('t0', 0.))
            return x
        return f
    if nombre == 'centro':
        m = modulo('espacio-jupiter-centro', 'centro')
        def f(T, **o):
            x = sube(m.escena(T)); m.W, m.H = W, H; m.GX, m.GY = .72, .64; m.grieta_lineas.cache_clear() if not getattr(f, 'ok', 0) else None; f.ok = 1
            return m.grieta(x, T) if o.get('grieta', True) else x
        return f
    if nombre == 'pluton':
        m = modulo('espacio-pluton', 'pluton')
        def f(T, **o):
            if T >= m.T_SIS:
                m.W, m.H = W, H; m.G3.W, m.G3.H = W, H; x, _ = m.sistema(T); return x
            return sube(m.escena(T))
        return f
    if nombre == 'mercurio':
        m = modulo('espacio-mercurio', 'escena'); r = m.R(int(os.environ.get('RH_ME', 1080)), 4, 2)
        def f(T, **o):
            x = sube(r.frame(T * m.FPS).astype(np.float32) / 255)
            if o.get('gris'): L = x.mean(2, keepdims=True); x = L * np.array([.98, 1.0, 1.04], np.float32)
            return x
        return f
    if nombre == 'mundos':
        sys.path.insert(0, HERE); import planos_mundos as pm
        return lambda T, **o: sube(getattr(pm, o['fn'])(T))
    raise SystemExit('fuente desconocida ' + nombre)
