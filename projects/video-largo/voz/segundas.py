"""Segundas voces en los largos (sin re-render de imagen): Control de misión (V1) y más ARIA (V2), con filtro de radio.
python3 voz/segundas.py v1|v2  -> entrega/YSTT_V?_..._v2.mp4"""
import sys, os, subprocess, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE + '/..')
SR = 48000
V = {'v1': ('entrega/YSTT_V1_CadaPlaneta.mp4', 'voz/control/c', [37.0, 91.2, 148.3, 163.6, 203.0, 235.5, 247.65, 313.4, 334.6, 367.0, 403.3, 423.0, 488.55], 'entrega/YSTT_V1_CadaPlaneta_v2.mp4', (300, 3400)),
     'v2': ('entrega/YSTT_V2_DejarLaTierra.mp4', 'voz/aria2/b', [30.0, 76.0, 104.5, 132.0, 156.6, 195.3, 218.0, 265.0, 305.0], 'entrega/YSTT_V2_DejarLaTierra_v2.mp4', (380, 3600))}
v = sys.argv[1]; src, pre, ts, dst, band = V[v]
tmp = f'/tmp/claude-0/s/074450258894/scratchpad/{v}_a.wav'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-vn', '-ac', '2', '-ar', str(SR), tmp], check=True)
sr, a = wavfile.read(tmp); a = a.astype(np.float32) / 32768; N = len(a)
# nivel de referencia: la voz del narrador (RMS de los tramos más altos)
w = int(.4 * SR); m2 = a.mean(1)[:len(a) // w * w] ** 2; rms = np.sqrt(m2.reshape(-1, w).mean(1)); ref = np.percentile(rms, 92)
bp = butter(4, list(band), 'band', fs=SR, output='sos'); duck = np.ones(N, np.float32); add = np.zeros(N, np.float32)
for k, t0 in enumerate(ts, 1):
    s, x = wavfile.read(f'{pre}{k}.wav'); x = x.astype(np.float32) / 32768
    if x.ndim > 1: x = x.mean(1)
    y = sosfilt(bp, x); y = np.tanh(y * 3) / 3; y += np.random.default_rng(k).normal(size=len(y)) * .003
    kk = np.arange(len(y)) / SR; y += .04 * np.sin(2 * np.pi * 1200 * kk) * (kk < .06)           # pitido de radio al abrir
    sq = np.random.default_rng(100 + k).normal(size=int(.09 * SR)) * np.linspace(.05, 0, int(.09 * SR))   # chasquido al cerrar
    y = np.concatenate([y, sosfilt(bp, sq)])
    yr = np.sqrt(np.mean(y[:int(len(y) * .9)] ** 2)) + 1e-9; y *= ref * .68 / yr
    i = int(t0 * SR); L = min(len(y), N - i); add[i:i + L] += y[:L]
    e = np.ones(L, np.float32); r = int(.15 * SR); e[:r] = np.linspace(1, .55, r); e[r:] = .55; e[-r:] = np.linspace(.55, 1, r) if L > 2 * r else e[-r:]
    duck[i:i + L] = np.minimum(duck[i:i + L], e)
out = a * duck[:, None] + add[:, None]
pk = np.abs(out).max(); out = out / max(1, pk / .97)
wavfile.write(tmp.replace('_a', '_b'), SR, (out * 32767).astype(np.int16))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-i', tmp.replace('_a', '_b'), '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', str(SR), '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', dst], check=True)
print('ok', dst, round(ref, 4))
