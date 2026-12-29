"""Pista de voz SIN estirar (la versión con rubberband sonaba robótica): cada frase original se coloca de modo que
empiece a hablar en el mismo instante que en vN_tl.json; la diferencia de duración queda como pausa.
python3 voz/pista_natural.py v1|v2  (desde video-largo/)"""
import json, sys, numpy as np, scipy.io.wavfile as wf
SR = 48000; TEMPO = .88
def lee(p):
    sr, x = wf.read(p); x = x.astype(np.float32) / (32768 if x.dtype == np.int16 else 1); x = x if x.ndim == 1 else x.mean(1)
    assert sr == SR, sr; return x
v = sys.argv[1]; F = json.load(open(f'voz/{v}_frases.json')); TL = json.load(open(f'voz/{v}_tl.json')); x = lee(f'voz/{v}_orig.wav'); N = len(x)
out = np.zeros(int((TL['dur'] + 2) * SR), np.float32); usados = set()
for fr in TL['frases']:
    j = next(i for i, f in enumerate(F) if f['texto'] == fr['texto'] and i not in usados); usados.add(j); f = F[j]
    a0 = F[j - 1]['b'] if j > 0 else 0; b1 = F[j + 1]['a'] if j + 1 < len(F) else N / SR
    ca = max(a0, f['a'] - .06) if j > 0 else 0; cb = min(b1, f['b'] + .12)
    ca = (ca + f['a']) / 2 if j > 0 else 0; ca = min(ca, f['a'] - .02) if j > 0 else 0
    y = x[int(max(0, ca) * SR):int(cb * SR)].copy(); fl = int(.012 * SR); y[:fl] *= np.linspace(0, 1, fl); y[-fl:] *= np.linspace(1, 0, fl)
    at = fr['a'] - (f['a'] - ca); i = int(at * SR); out[i:i + len(y)] += y[:len(out) - i]
out = out[:int(TL['dur'] * SR)]
wf.write(f'voz/{v}_pista.wav', SR, (np.clip(out, -1, 1) * 32767).astype(np.int16)); print(v, 'pista natural', round(TL['dur'], 1), 's')
