"""Mezcla: voz ya grabada + música (Kevin MacLeod, CC BY 4.0) + efectos sintetizados. python3 historias/sonido.py torpedo|veinte salida.wav"""
import json, os, subprocess, sys, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfiltfilt, fftconvolve
AQ = os.path.dirname(os.path.abspath(__file__)); KV = os.path.dirname(AQ); PR = os.path.dirname(KV); sys.path.insert(0, PR + '/../audio')
import sfx as F
SR = 48000; V, SAL = sys.argv[1:3]; MUS = os.environ.get('MUSICA', PR + '/../assets/music'); J = json.load(open(f'{KV}/build/{V}.json')); fin = J['fin']; TV, D = {'torpedo': (40.7, 48.3), 'veinte': (36.2, 43.8)}[V]; N = round(D * SR); T = np.arange(N) / SR; db = lambda g: 10 ** (g / 20)
def lee(p, a=0, d=None): x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a)] + (['-t', str(d)] if d else []) + ['-i', p, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(float); return x
def pon(b, x, at, g=1.):
    i = int(at * SR); x = x[max(0, -i):]; i = max(0, i); x = x[:N - i]; b[i:i + len(x)] += x * g
rms = lambda x: np.sqrt((x ** 2).mean() + 1e-12)
voz = np.zeros((N, 2))
for a, b, o in J['voz']:
    x = lee(f'{PR}/{J["src"]}/input/voiceover.mp3', a, b - a); n = int(.012 * SR); r = np.linspace(0, 1, n)[:, None]; x[:n] *= r; x[-n:] *= r[::-1]; pon(voz, x, o)
voz = sosfiltfilt(butter(2, 75, 'high', fs=SR, output='sos'), voz, axis=0); m = np.abs(voz).max(1); act = m > .02; voz *= db(-18) / rms(voz[act])
env = fftconvolve(np.abs(voz).max(1), np.ones(4800) / 4800, 'same'); voz *= (1 / np.maximum(1, env / db(-17)) ** .35)[:, None]   # compresión suave, una sola vez
hay = fftconvolve((np.abs(voz).max(1) > .012).astype(float), np.hanning(19200) / np.hanning(19200).sum(), 'same')
def musica(f, a, t0, t1, g, e=.05, s=.3):
    x = lee(f'{MUS}/{f}', a, t1 - t0); x *= db(g) / rms(x); t = np.arange(len(x)) / SR; d = len(x) / SR; x *= (np.clip(t / e, 0, 1) * np.clip((d - t) / s, 0, 1))[:, None]; b = np.zeros((N, 2)); pon(b, x, t0); return b
M = {'torpedo': [('action/The_Complex.mp3', 32.0, 0, 30.36, -25, .04, .10), ('action/The_Complex.mp3', 64.0, 31.68, fin, -26, .1, .1)], 'veinte': [('tension/Redletter.mp3', 30.0, 0, fin, -23, .04, .10)]}[V] + [('wonder/Odyssey.mp3', 58.0, TV - .05, D, -19, .25, .9)]
mus = sum(musica(*q) for q in M) * (1 - .38 * np.clip(hay, 0, 1))[:, None]
fx = np.zeros((N, 2))
def s(n, at, g=-14, **k): x = F.make(n, **k); x = np.asarray(x, float); x = x if x.ndim == 2 else np.stack([x, x], 1); pon(fx, x / (np.abs(x).max() + 1e-9), at, db(g))
if V == 'torpedo':
    s('impact', 0, -9); s('underwater', 0, -13, dur=2.7); s('whoosh', 2.55, -15); s('waves', 2.7, -25, dur=2.3)
    s('alarm', 5.0, -23); s('footsteps', 5.2, -20); s('hit', 9.2, -15); s('whoosh', 12.65, -18); s('heartbeat', 14.1, -11, dur=1.5); s('riser', 15.4, -19, dur=1.7); s('impact', 17.1, -12)
    s('whoosh', 18.6, -17); s('swish', 19.8, -17); s('alarm', 24.3, -21); s('waves', 22.8, -23, dur=3.6); s('riser', 25.4, -17, dur=1.4)
    s('impact', 26.83, -5); s('splash', 26.85, -9); s('hit', 30.38, -10); s('clock', 30.45, -17, dur=1.2, rate=3.0); s('impact', 31.7, -9); s('shiphorn', 31.6, -22, dur=2.6); s('stamp', 33.6, -11); s('whoosh', 35.0, -17); s('gasp', 34.95, -20)
else:
    s('impact', 0, -10); s('clock', .1, -20, dur=5.3, rate=2.0); s('pop', 2.6, -14); s('pop', 4.0, -14); s('tick', 5.0, -10)
    s('glitch', 5.45, -17); s('impact', 5.5, -11); s('counter', 5.7, -20, dur=6.2); s('riser', 10.6, -19, dur=1.9); s('impact', 12.25, -11)
    [s('stamp', 12.95 + a, -12) for a in (.1, 1.1, 1.95)]; s('whoosh', 17.35, -18); s('phonebuzz', 17.6, -20); s('roomtone', 17.5, -30); s('riser', 22.2, -18, dur=1.6); s('glitch', 23.8, -10); s('impact', 23.8, -8); s('stinger', 23.85, -19)
    [s('stamp', 25.85 + a, -12) for a in (.6, 3.35)]; s('ding', 30.9, -15); s('hit', 30.9, -14)
s('impact', fin + .02, -8); (s('counter', fin + .1, -18, dur=.95) if V == 'torpedo' else s('clock', fin + .3, -18, dur=2.6, rate=2.0)); s('whoosh', TV - .3, -15); 
q = np.random.default_rng(4)
for i in range(22): s('tick', TV + .35 + .95 * i / 22 + q.uniform(0, .02), -25, pitch=float(q.uniform(.7, 1.1)))
for i in range(4): s('blip', TV + 1.4 + .19 * i, -20, pitch=1 + .12 * i)
s('ding', TV + 2.08, -14); s('whoosh', TV + 4.25, -16); s('pop', TV + 5.12, -13); s('shimmer', TV + 4.6, -21)
o = voz + mus + fx; pk = np.abs(o); o = np.tanh(o * 1.6) / 1.6; o *= np.clip((D - T) / .4, 0, 1)[:, None]; o *= .9 / np.abs(o).max(); wavfile.write(SAL, SR, (o * 32767).astype(np.int16))
v = lambda b, a, c: 20 * np.log10(rms(b[int(a * SR):int(c * SR)])); print(V, 'voz %.1f · música %.1f · efectos %.1f dB (tramo con voz)' % (v(voz, 0, fin), v(mus, 0, fin), v(fx, 0, fin)), '| venta música %.1f' % v(mus, TV, D))
