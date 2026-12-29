"""Sonido del casco: la respiración de Mercurio (la que funciona como gancho), clics de válvula, zumbido del traje y latido.
Uso: from casco import Casco;  c = Casco(dur, sr);  c.respira(RESP, nivel);  c.zumbido(nivel_t);  c.latido(a, b, ...);  c.mix -> (N, 2)"""
import numpy as np
from scipy.signal import stft, istft
bell = lambda f, c, w: np.exp(-(np.log2(f / c) / w) ** 2)
class Casco:
    def __init__(s, dur, sr=48000):
        s.SR = sr; s.N = int(dur * sr); s.mix = np.zeros((s.N, 2)); s.T = np.arange(s.N) / sr
    def put(s, x, at, g=1, pan=0):
        i = int(at * s.SR)
        if i < 0 or i >= s.N: return
        x = x[:s.N - i]
        if x.ndim == 1: x = x[:, None] * np.array([np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)]) * 1.3
        s.mix[i:i + len(x)] += x * g
    def breath(s, d, inh, seed):
        SR = s.SR; n = int((d + .25) * SR); q = np.random.default_rng(seed); t = np.arange(n) / SR; x = q.normal(size=n); F = np.fft.rfftfreq(n, 1 / SR) + 1; X = np.fft.rfft(x)
        if inh: H = bell(F, 1150, .42) * 1.0 + bell(F, 2500, .30) * .75 + bell(F, 4300, .35) * .38 + bell(F, 420, .5) * .25
        else: H = bell(F, 480, .55) * 1.0 + bell(F, 1050, .35) * .65 + bell(F, 1900, .4) * .28 + bell(F, 3600, .5) * .08
        y = np.fft.irfft(X * H, n); y /= y.std(); u = np.clip(t / d, 0, 1)
        e = np.sin(np.pi * u ** (.72 if inh else .52)) ** 1.25 * (1 + .12 * np.sin(2 * np.pi * (23 if inh else 17) * t + q.random() * 6)); e *= 1 + .18 * np.interp(t, np.linspace(0, d, 9), q.normal(size=9)); y *= e
        for dl, g in ((.0021, .45), (.0047, .30), (.0083, .18)): k = int(dl * SR); y[k:] += g * y[:-k]   # eco pegado del casco
        return y
    def click(s, f, d, seed):
        q = np.random.default_rng(seed); n = int(.12 * s.SR); t = np.arange(n) / s.SR
        return (np.sin(2 * np.pi * f * t) + .6 * np.sin(2 * np.pi * f * 2.71 * t) + q.normal(size=n) * .5) * np.exp(-t / d)
    def respira(s, RESP, nivel=lambda a: 1.0):
        import os
        if os.environ.get('SIN_RESP'): return
        for k, (a, i, o) in enumerate(RESP):
            g = nivel(a)
            s.put(s.breath(i, True, k + 1), a, .150 * g, -.08); s.put(s.breath(o, False, k + 40), a + i + .06, .190 * g, .08)
            s.put(s.click(900, .006, k), a - .02, .05 * g, -.2); s.put(s.click(620, .009, k + 9), a + i, .055 * g, .2)
    def zumbido(s, nivel=lambda t: 1.0, g=.32):    # zumbido del traje (como en Mercurio)
        q = np.random.default_rng(1); o = []; base = q.normal(size=s.N)
        for c in range(2):
            x = base * .8 + q.normal(size=s.N) * .35
            f, t, Z = stft(x, s.SR, nperseg=2048, noverlap=1536); ff = np.maximum(f, 15)[:, None]
            M = (bell(ff, 92, .18) + .5 * bell(ff, 184, .1) + .10 * bell(ff, 5200, .5)) * nivel(t[None])
            o.append(istft(Z * M, s.SR, nperseg=2048, noverlap=1536)[1][:s.N])
        s.mix[:, :] += np.stack(o, 1) * g
    def latido(s, a, b, g0, g1, p):
        n = int(.32 * s.SR); t = np.arange(n) / s.SR; hb = np.sin(2 * np.pi * (46 * t + 18 * .03 * (1 - np.exp(-t / .03)))) * np.exp(-t / .085); at = a
        while at < b: g = np.interp(at, [a, b], [g0, g1]); s.put(hb, at, g); s.put(hb * .7, at + .19, g); at += p

def campana(dur, sr, at, g=.30):
    """cierre bonito: tres notas de campanita (acorde mayor) con eco suave, en estéreo"""
    n = int(dur * sr); out = np.zeros((n, 2))
    for k, (f, d, pan) in enumerate(((1046.5, 0, -.4), (1318.5, .16, .3), (1568.0, .32, 0), (2093.0, .52, -.1))):
        i = int((at + d) * sr); L = min(int(2.6 * sr), n - i)
        if L <= 0: continue
        t = np.arange(L) / sr; e = np.exp(-t / .55) * (1 - np.exp(-t / .004))
        x = (np.sin(2 * np.pi * f * t) + .35 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t / .15) + .18 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t / .07)) * e * g * (1 if k < 3 else .55)
        for dl, gg in ((0, 1), (.19, .35), (.41, .15)):
            j = i + int(dl * sr); m = min(L, n - j)
            if m > 0: out[j:j + m, 0] += x[:m] * gg * (1 - pan) * .7; out[j:j + m, 1] += x[:m] * gg * (1 + pan) * .7
    return out
