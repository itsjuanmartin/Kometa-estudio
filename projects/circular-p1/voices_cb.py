# Voces naturales con Chatterbox (tools/voz_natural.py), gratis y local. Sustituye a Piper.
# Cada frase se comprueba con Whisper; si no se entiende igual que el guion, se repite con otra semilla.
# uso: python3 projects/circular-p1/voices_cb.py  → voz/NN.wav ; luego voices.py hace los tiempos por palabra.
import sys, os, re, unicodedata, subprocess, difflib, numpy as np
sys.path.insert(0, os.path.dirname(__file__)); sys.path.insert(0, 'tools')
from lines import LINES
import voz_natural as V
from faster_whisper import WhisperModel
P = 'projects/circular-p1/'
REF = {'N': P + 'voz_ref/narradora.wav', 'M': P + 'voz_ref/megafonia.wav', 'A': P + 'voz_ref/amparo.wav'}
EXA = {'N': 0.5, 'M': 0.35, 'A': 0.6}
norm = lambda s: re.sub(r'[^a-z0-9ñ ]', '', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode()).split()
wm = WhisperModel('small', device='cpu', compute_type='int8')
only = [int(x) for x in sys.argv[1:]]
SEEDS = [0] + list(range(6, 14)) if only else list(range(1, 6))   # 0 = determinista
for i, (v, txt, *_) in enumerate(LINES):
    if only and i not in only: continue
    out = f'{P}voz/{i:02d}.wav'; best = None
    for seed in SEEDS:
        w, ok = V.synth(txt.replace('…', '...'), REF[v], EXA[v], seed=seed, temp=0 if seed == 0 else 0.75)
        a16 = np.interp(np.arange(0, len(w), 1.5), np.arange(len(w)), w).astype(np.float32)   # 24 kHz → 16 kHz
        heard = ' '.join(s.text for s in wm.transcribe(a16, language='es')[0])
        r = difflib.SequenceMatcher(None, norm(txt), norm(heard)).ratio(); dur = len(w) / V.SR
        rate = len(txt.split()) / dur; score = r - (0.3 if not ok else 0) - (0.2 if rate < 1.6 or rate > 4.2 else 0)
        print(f'{i:02d} {v} seed{seed} {dur:5.2f}s match {r:.2f} {rate:.1f} pal/s {"" if ok else "SIN-STOP"} | {heard.strip()}', flush=True)
        if best is None or score > best[0]: best = (score, w)
        if score >= (0.99 if only else 0.93): break
    tmp = out + '.tmp.wav'; V.save(tmp, best[1])
    af = 'silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,highpass=f=70'
    if v == 'A': af += ',asetrate=24000*0.97,aresample=24000'   # señora mayor: un pelín más grave
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-af', af, '-ar', '44100', '-ac', '1', out], check=True); os.remove(tmp)
print('LISTO')
