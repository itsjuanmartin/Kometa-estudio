"""Sonido 100 % sintetizado. python3 sonido.py loop|urano salida.wav · el loop se envuelve sobre sí mismo (empalme exacto) y va sin música."""
import numpy as np, sys
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
SR = 48000; V = sys.argv[1]; D = 15.0 if V == 'loop' else 36.6; N = round(SR * D); T = np.arange(N) / SR; r = np.random.default_rng(3); BU = V == 'loop'
mix = np.zeros((N, 2)); wet = np.zeros((N, 2))
def put(x, at, g=1., pan=0., w=.25):
    if x.ndim == 1: x = x[:, None] * np.array([np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)]) * 1.3
    i = int(at * SR) + np.arange(len(x))
    if BU: i %= N
    else: k = (i >= 0) & (i < N); i, x = i[k], x[k]
    np.add.at(mix, i, x * g); np.add.at(wet, i, x * g * w)
t_ = lambda d: np.arange(int(d * SR)) / SR
lp = lambda x, f, o=2: sosfilt(butter(o, f, fs=SR, output='sos'), x, axis=0); hp = lambda x, f, o=2: sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x, axis=0)
bell = lambda F, f, w: np.exp(-(np.log2(F / f) / w) ** 2)
def ruido(d, H, seed): n = int(d * SR); F = np.fft.rfftfreq(n, 1 / SR)[:, None] + 1; y = np.fft.irfft(np.fft.rfft(np.random.default_rng(seed).normal(size=(n, 2)), axis=0) * H(F), n, axis=0); return y / y.std()
def tecla(s): q = np.random.default_rng(s); t = t_(.07); return (hp(q.normal(size=len(t)), 1800) * np.exp(-t / .006) * .7 + np.sin(TAU * (190 + 40 * q.random()) * t) * np.exp(-t / .014)) * np.minimum(1, t / .0007)
TAU = 2 * np.pi
def nota(f, d, dec): t = t_(d); return (np.sin(TAU * f * t) + .3 * np.sin(TAU * 2.01 * f * t) * np.exp(-t / dec * 2) + .1 * np.sin(TAU * 3.98 * f * t) * np.exp(-t / dec * 5)) * np.exp(-t / dec) * np.minimum(1, t / .003) * np.minimum(1, (d - t) / .05)
def golpe(f0=44, d=2.6): t = t_(d); ph = TAU * (f0 * t + 5 * (1 - np.exp(-t / .06))); return ((np.sin(ph) + .45 * np.sin(2 * ph) + .3 * np.sin(3 * ph + 1) + .15 * np.sin(5 * ph)) * np.exp(-t / .6)   + lp(r.normal(size=len(t)), 260) * np.exp(-t / .12) * 1.4) * np.minimum(1, t / .003)
def pasa(d, pico, f0, f1, seed):   # aire que barre de f0 a f1
    n = int(d * SR); t = np.arange(n) / SR; u = t / d; e = np.where(u < pico, (u / pico) ** 2.4, np.clip((1 - u) / (1 - pico), 0, 1) ** 1.6); fs = np.geomspace(120, 7000, 11); fc = np.exp(np.log(f0) + (np.log(f1) - np.log(f0)) * np.minimum(1, u / pico)); o = 0
    for k, f in enumerate(fs): o = o + ruido(d, lambda F: bell(F, f, .36), seed * 31 + k) * np.exp(-(np.log2(f / fc) / .7) ** 2)[:, None]
    return o * e[:, None]
def breath(d, inh, seed):
    n = int((d + .25) * SR); q = np.random.default_rng(seed); t = np.arange(n) / SR; F = np.fft.rfftfreq(n, 1 / SR) + 1; X = np.fft.rfft(q.normal(size=n))
    H = bell(F, 1150, .42) + bell(F, 2500, .30) * .75 + bell(F, 4300, .35) * .38 + bell(F, 420, .5) * .25 if inh else bell(F, 480, .55) + bell(F, 1050, .35) * .65 + bell(F, 1900, .4) * .28
    y = np.fft.irfft(X * H, n); y /= y.std(); y *= np.sin(np.pi * np.clip(t / d, 0, 1) ** (.72 if inh else .52)) ** 1.25
    for dl, g in ((.0021, .45), (.0047, .30), (.0083, .18)): k = int(dl * SR); y[k:] += g * y[:-k]
    return y
def telefono(a, dur, n, ps, pp, ok):  # teclas, pasos y aviso
    q = np.random.default_rng(9)
    for i in range(0, n, 1 if dur > 2 else 2): put(tecla(i), a + dur * (i + q.uniform(-.25, .25)) / n, .10 * q.uniform(.6, 1), .15, .15)
    for i in range(4): put(nota([659, 784, 988, 1175][i], .7, .16), ps + pp * i, .10, -.25 + .15 * i, .5)
    for f, d in ((1319, 0), (1976, .09)): put(nota(f, 1.4, .35), ok + d, .10, .1, .7)
def zumbido(e, g, fs=(55, 82.5, 110.2)):  # base grave; frecuencias con vueltas enteras en el loop
    s = np.zeros((N, 2))
    for k, f in enumerate(fs): f = round(f * D) / D; s += np.stack([np.sin(TAU * f * T + k), np.sin(TAU * (f + 1 / D * (k + 1)) * T + k * 2)], 1) / (k + 1)
    global mix; mix = mix + s * (e * g)[:, None]
if V == 'loop':
    h = lambda x, y: np.interp(T, x, y)
    zumbido(h([0, 6, 8, 10, 12.5, 15], [.5, .5, 1, 1.5, 1, .5]), .035)
    telefono(-.95, 3.15, 66, 2.95, .44, 4.7)
    put(pasa(2.2, .7, 300, 2400, 1), 5.3, .035, 0, .4); put(golpe(50), 5.3, .10); put(golpe(36, 3.2), 7.85, .22, 0, .4)
    put(pasa(3.6, .72, 140, 2600, 2), 7.4, .11, 0, .5); put(golpe(32, 3.4), 10.1, .42, 0, .6)
    tun = ruido(D, lambda F: bell(F, 240, .5) + .4 * bell(F, 900, .25), 5); mix += tun * (h([0, 8.9, 10.6, 12.6, 14.4, 15], [0, 0, 1, .9, 0, 0]) * .045 * (1 + .35 * np.sin(TAU * 1.4 * T)))[:, None]
    for k in range(5): put(pasa(.7, .5, 500, 1500, 20 + k), 10.2 + k * .62, .028, (-1) ** k * .7, .5)
    put(pasa(2.9, .93, 200, 3000, 7), 12.1, .07, 0, .4); put(golpe(48), 14.8, .16)
    objetivo = None
else:
    h = lambda x, y: np.interp(T, x, y)
    zumbido(h([0, 4, 14, 14.5, 24.15, 24.2, 27.5, 27.6, 29, 36.6], [1.1, .9, .9, .5, .5, 0, 0, .8, .4, .4]), .040)
    put(golpe(40, 3), 0, .42, 0, .5); put(breath(1.35, True, 1), .15, .13, -.08); put(breath(1.6, False, 41), 1.6, .16, .08)
    esp = ruido(D, lambda F: bell(F, 170, .7), 4); mix += esp * (h([0, .5, 14, 14.4], [.3, 1, 1, 0]) * .018)[:, None]
    put(pasa(1.0, .45, 300, 1200, 2), 3.75, .07, 0, .4); put(pasa(2.0, .55, 160, 900, 3), 5.2, .07, .3, .5); put(golpe(46), 5.9, .30, 0, .4)
    for a, f in ((4.6, 220), (9.4, 246.9), (11.9, 164.8)):
        for k in (1, 1.5, 2): put(nota(f * k, 3.4, 1.1), a, .055 / k, (k - 1.5) * .8, .9)
    for k in range(20): put(nota(1568 if k < 10 else 1046, .12, .03), 9.8 + k * .205, .035, .3, .3)
    put(golpe(38), 11.9, .34, 0, .5); put(pasa(1.6, .75, 250, 3500, 8), 13.0, .13, 0, .3)
    # caída: rugido de aire que se ahoga dentro de la nube
    vi = np.zeros((N, 2))
    for k, f in enumerate(np.geomspace(90, 5000, 9)):
        fc = np.exp(h([14, 16, 20.8, 22.4, 24.2], np.log([900, 1500, 1300, 300, 220]))); vi += ruido(D, lambda F: bell(F, f, .4), 60 + k) * np.exp(-(np.log2(f / fc) / .95) ** 2)[:, None]
    raf = np.interp(T, np.linspace(0, D, 90), r.uniform(.7, 1.15, 90)); mix += vi * (h([14.05, 14.5, 18.3, 20.6, 22, 24.15, 24.2], [0, 1, .62, .8, .75, .9, 0]) * raf * .062)[:, None]
    put(golpe(42), 14.2, .4, 0, .4); put(golpe(40), 15.9, .30); put(golpe(46), 18.7, .22); put(golpe(34, 3), 21.0, .40, 0, .5)
    for k in range(70): s = 16.6 + 7.4 * r.random() ** .7; t = t_(.09); put(hp(r.normal(size=len(t)), 2500) * np.exp(-t / r.uniform(.002, .009)), s, r.uniform(.03, .12), r.uniform(-.9, .9), .5)
    for k, (a, i, o) in enumerate([(17.0, .8, .9), (18.9, .7, .8), (20.5, .5, .6), (21.7, .42, .5), (22.7, .36, .42), (23.5, .3, .35)]): put(breath(i, True, k + 5), a, .12, -.08); put(breath(o, False, k + 50), a + i + .03, .14, .08)
    for k in range(25):
        a = 24.45 + .9 * (1 - (1 - k / 25) ** (1 / 3)); put(nota(1200, .06, .012), a, .10, 0, .15)
    put(golpe(50), 25.33, .38, 0, .4); put(golpe(54), 27.2, .22); put(golpe(36, 3.2), 27.55, .75, 0, .6)
    telefono(29.55, .95, 66, 30.6, .19, 31.3); put(pasa(1.0, .5, 400, 1800, 9), 28.75, .06, 0, .4); put(pasa(.9, .5, 400, 2200, 10), 31.55, .05, 0, .4)
    for a, ch, d in ((29.2, (110, 164.8, 220, 277.2), 4.6), (33.7, (146.8, 220, 293.7, 370, 440), 3.4)):   # colchón cálido para el cierre
        t = t_(d); e = np.minimum(1, t / .5) * np.minimum(1, (d - t) / .9)
        for k, f in enumerate(ch): put(lp(sum(np.sin(TAU * f * c * j * t + j) / j for j in range(1, 6) for c in (.997, 1.003)), 1500) * e, a, .020, (k - 2) * .35, .6)
    put(golpe(48), 33.7, .28, 0, .4)
    for k, f in enumerate((587, 740, 880, 1175)): put(nota(f, 2, .6), 34.0 + k * .11, .07, -.3 + k * .2, .8)
n = int(2.4 * SR); t = np.arange(n) / SR; IR = r.normal(size=(n, 2)) * np.exp(-t / .55)[:, None]; IR = hp(lp(IR, 4800), 160); IR /= np.sqrt((IR ** 2).sum(0))
src = np.tile(wet, (2, 1)) if BU else wet; rev = np.stack([fftconvolve(src[:, k], IR[:, k])[(N if BU else 0):][:N] for k in (0, 1)], 1)
if not BU: rev *= (1 - np.interp(T, [24.12, 24.2, 24.3, 24.4], [0, 1, 1, 0]))[:, None]
o = mix + rev * .6; o = hp(np.tile(o, (2, 1)), 26)[N:] if BU else hp(o, 26)
o = np.tanh(o / np.percentile(np.abs(o), 99.9) * 1.15); o *= .84 / np.abs(o).max()
if not BU: o *= np.minimum(1, (D - T) / .5)[:, None]
wavfile.write(sys.argv[2], SR, (o * 32767).astype(np.int16))
