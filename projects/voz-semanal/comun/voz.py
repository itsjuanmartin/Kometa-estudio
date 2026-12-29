"""Prepara la voz de ElevenLabs: acorta pausas largas (sin estirar la voz) y saca tiempos por palabra.
python3 comun/voz.py 01-luna 0.42 0.60   -> 01-luna/voz/voz.wav, words.json"""
import sys, json, subprocess, numpy as np, scipy.io.wavfile as wf
d, CAP, CAPL = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]); SR = 48000
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{d}/voz/orig.mp3', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
x = np.frombuffer(raw, np.float32).copy(); fr = int(.01 * SR); n = len(x) // fr
e = np.sqrt(np.mean(x[:n * fr].reshape(-1, fr) ** 2, 1)); sil = e < e.max() * .018
out = []; i = 0; lead = True
while i < n:
    j = i
    while j < n and sil[j] == sil[i]: j += 1
    seg = x[i * fr:j * fr]; L = (j - i) * .01
    if sil[i]:
        keep = .15 if lead else (CAPL if L > 1.0 else CAP)
        if L > keep:
            k = int(keep * SR); h = k // 2; seg = np.concatenate([seg[:h], seg[-(k - h):]])
    out.append(seg); lead = False; i = j
y = np.concatenate(out); y = np.concatenate([y, np.zeros(int(.3 * SR), np.float32)])
wf.write(f'{d}/voz/voz.wav', SR, (np.clip(y, -1, 1) * 32767).astype(np.int16)); print(d, round(len(x) / SR, 1), '->', round(len(y) / SR, 1), 's', flush=True)
from faster_whisper import WhisperModel
import scipy.signal as ss
m = WhisperModel('small', device='cpu', compute_type='int8', cpu_threads=3)
seg, _ = m.transcribe(ss.resample_poly(y, 1, 3).astype(np.float32), language='es', word_timestamps=True, beam_size=5)
W = [{'w': w.word.strip(), 'a': round(w.start, 3), 'b': round(w.end, 3)} for s in seg for w in s.words]
json.dump(W, open(f'{d}/voz/words.json', 'w'), ensure_ascii=False); print(' '.join(w['w'] for w in W))
