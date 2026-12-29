import os
"""Mezcla de la serie con voz: voz natural (sin estirar) + música apartada bajo la voz + efectos que cuentan la historia
(«bouuum» de Mercurio, barridos en los cortes, pitido en cada cifra, truenos, golpes). Salida a −14 LUFS.
uso: from sonido import mezcla; mezcla(voz_wav, musica_mp3, eventos, D, salida)"""
import numpy as np, subprocess, scipy.io.wavfile as wf
from scipy.signal import butter, sosfilt, fftconvolve
SR = 48000
def lee_mp3(p, off, d):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(off), '-t', str(d), '-i', p, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
def metalbajo(f, d):    # golpe grave de cine (el de Mercurio)
    n = int(d * SR); t = np.arange(n) / SR
    o = sum((np.sin(2 * np.pi * f * k * t * (1 + .0015 * c) + c * k)) / k ** .75 * np.exp(-((k - 1 - 9 * np.exp(-t / .5)) / 5).clip(0) ** 2) for k in range(1, 16) for c in (-1, 0, 1))
    return np.tanh(o * .5) * np.minimum(1, t / .03) * np.exp(-t / (d * .30))
def ruido(n, seed): return np.random.default_rng(seed).normal(size=n)
def whoosh(d=.5, seed=1, up=True):
    n = int(d * SR); t = np.arange(n) / SR; x = ruido(n, seed)
    env = np.sin(np.pi * t / d) ** 2
    lo = sosfilt(butter(2, [300, 2500], 'band', fs=SR, output='sos'), x); hi = sosfilt(butter(2, [2000, 9000], 'band', fs=SR, output='sos'), x)
    k = t / d if up else 1 - t / d
    return (lo * (1 - k) + hi * k) * env * .8
def ping(f=1760, d=.6):
    n = int(d * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * t) + .4 * np.sin(2 * np.pi * f * 2.01 * t) + .2 * np.sin(2 * np.pi * f * 3.0 * t)) * np.exp(-t / .16) * np.minimum(1, t / .002)
def barrido(d=.35):
    n = int(d * SR); t = np.arange(n) / SR; f = 400 + 2600 * (t / d) ** 2
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d) * .35
def trueno(seed=3, d=3.):
    n = int(d * SR); t = np.arange(n) / SR; x = ruido(n, seed)
    c = sosfilt(butter(2, 3000, 'high', fs=SR, output='sos'), x) * np.exp(-t / .05)
    r = sosfilt(butter(2, 180, 'low', fs=SR, output='sos'), x) * np.exp(-t / .9) * 8 * (1 + .6 * np.sin(t * 13))
    return c * .6 + r
def explosion(d=4., seed=5):
    n = int(d * SR); t = np.arange(n) / SR; x = ruido(n, seed)
    low = sosfilt(butter(2, 140, 'low', fs=SR, output='sos'), x) * 10; mid = sosfilt(butter(2, [200, 2500], 'band', fs=SR, output='sos'), x)
    return np.tanh((low * np.exp(-t / 1.2) + mid * np.exp(-t / .35) * 1.4 + metalbajo(36, d) * 1.2) * .8)
def latido(d=.6):
    n = int(d * SR); t = np.arange(n) / SR
    b = lambda t0: np.sin(2 * np.pi * 52 * (t - t0)) * np.exp(-np.clip(t - t0, 0, None) / .08) * (t >= t0)
    return b(0) + .7 * b(.22)
def burbujas(d=3., n_=30, seed=7):
    n = int(d * SR); o = np.zeros(n); r = np.random.default_rng(seed)
    for _ in range(n_):
        i = r.integers(0, n - 4000); f = 500 + r.random() * 900; m = 3000; tt = np.arange(m) / SR
        o[i:i + m] += np.sin(2 * np.pi * f * tt * (1 + tt * 30)) * np.exp(-tt / .015) * .5
    return o
def lluvia(d=6., seed=8):
    n = int(d * SR); x = ruido(n, seed); return sosfilt(butter(2, [800, 8000], 'band', fs=SR, output='sos'), x) * .25 * np.minimum(1, np.minimum(np.arange(n) / SR / .5, (d - np.arange(n) / SR) / .5))
def subida(d=1.5):
    n = int(d * SR); t = np.arange(n) / SR; x = ruido(n, 9)
    return sosfilt(butter(2, [500, 6000], 'band', fs=SR, output='sos'), x) * (t / d) ** 2 * .7 + np.sin(2 * np.pi * (60 + 200 * (t / d) ** 2) * t) * (t / d) ** 2 * .3
FX = {'bouuum': lambda: metalbajo(41.2, 3.6), 'whoosh': whoosh, 'ping': ping, 'barrido': barrido, 'trueno': trueno, 'explosion': explosion,
      'latido': latido, 'burbujas': burbujas, 'lluvia': lluvia, 'subida': subida}

def mezcla(voz, musica, eventos, D, out, mus_off=0., mus_g=.30, seg_mus=None):
    N = int(D * SR)
    sr, v = wf.read(voz); v = v.astype(np.float32) / 32768; v = v if v.ndim == 1 else v.mean(1)
    v = np.pad(v, (0, max(0, N - len(v))))[:N]
    # voz: limpia y presente
    v = sosfilt(butter(2, 80, 'high', fs=SR, output='sos'), v)
    def media(x, n):
        c = np.concatenate([[0], np.cumsum(x, dtype=np.float64)]); h = n // 2
        i = np.arange(len(x)); a = np.clip(i - h, 0, len(x)); b = np.clip(i + n - h, 0, len(x)); return ((c[b] - c[a]) / n).astype(np.float32)
    env = np.sqrt(media(v ** 2, int(.05 * SR))); du = np.clip(env / (env.max() * .12), 0, 1)
    du = media(du, int(.25 * SR))
    mu = np.zeros((N, 2), np.float32)
    for (a, b, f, off) in (seg_mus or [(0, D, musica, mus_off)]):
        x = lee_mp3(f, off, b - a + 2.5); i = int(a * SR); L = min(len(x), N - i)
        fade = np.ones(L); fl = int(1.5 * SR); fade[:fl] = np.linspace(0, 1, fl); fade[-fl:] *= np.linspace(1, 0, fl)
        mu[i:i + L] += x[:L] * fade[:, None]
    mu *= mus_g * (1 - .62 * du)[:, None]
    fx = np.zeros((N, 2), np.float32)
    for e in eventos:
        nm, at = e[0], e[1]; g = e[2] if len(e) > 2 else 1.; pan = e[3] if len(e) > 3 else 0.
        x = FX[nm]() if not callable(nm) else nm()
        i = int(at * SR)
        if i >= N or i < 0: continue
        x = x[:N - i]; fx[i:i + len(x)] += x[:, None] * np.array([np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)]) * 1.41 * g
    # reverb corta para los efectos
    ir = np.random.default_rng(1).normal(size=int(1.2 * SR)) * np.exp(-np.arange(int(1.2 * SR)) / SR / .35) * .03
    fx = fx + np.stack([fftconvolve(fx[:, c], ir)[:N] for c in range(2)], 1)
    du2 = media(np.clip(env / (env.max() * .06), 0, 1), int(.12 * SR))     # ducking rápido y profundo: los golpes nunca tapan la voz
    fx *= (1 - .72 * du2)[:, None] * .5
    cama = mu + fx
    cama = np.tanh(cama * 1.2) / 1.2                                       # solo la música y los efectos se saturan; la voz queda limpia
    vr = np.sqrt(media(v ** 2, int(.3 * SR))); cr = np.sqrt(media((cama ** 2).mean(1), int(.3 * SR)))
    mal = (vr > env.max() * .05) & (cr > vr * .7)                           # zonas con voz donde la cama queda a menos de 3 dB de ella
    if mal.any():
        k = np.clip(vr * .7 / np.maximum(cr, 1e-6), .25, 1); k = np.where(mal, k, 1.); k = media(k.astype(np.float32), int(.2 * SR))
        cama *= k[:, None]; print('  cama bajada en', round(mal.mean() * D, 1), 's con voz', flush=True)
    o = v[:, None] * 1.0 + cama
    o = o / max(1., np.abs(o).max() / .95)                                  # sin recortes: escala, no clip
    wf.write('/tmp/_mix.wav', SR, (np.clip(o, -1, 1) * 32767).astype(np.int16))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/_mix.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.89:level=false:attack=5:release=80', '-ar', str(SR), out], check=True)
    import re as _re
    for _ in range(2):
        r = subprocess.run(['ffmpeg', '-i', out, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
        I = float(_re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1])
        if abs(I + 14) < .4: break
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', out, '-af', f'volume={-14 - I:.2f}dB,alimiter=limit=0.89:level=false', '-ar', str(SR), '/tmp/_mix2.wav'], check=True); os.replace('/tmp/_mix2.wav', out)
    print('mezcla', out, round(D, 1), 's', flush=True)
