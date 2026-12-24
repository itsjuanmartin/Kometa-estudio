# Voz de Doña Amparo (Chatterbox, gratis y local) para LA CIRCULAR · Parte 4. Se comprueba con Whisper y se repite con otra semilla si no se entiende.
import sys, os, re, unicodedata, subprocess, difflib, json, numpy as np
sys.path.insert(0, 'tools'); import voz_natural as V
from faster_whisper import WhisperModel
P = 'projects/circular-p4/'
LINES = {'cabina0': ('A', 'La cabina. Si alguien puede parar este tren... es desde ahí.'), 'otro': ('Y', 'Señores pasajeros. No bajen en ninguna estación que esté a oscuras.')}
REF = {'A': P + 'voz_ref/amparo.wav', 'Y': P + 'voz_ref/tu.wav'}; EXA = {'A': 0.6, 'Y': 0.35}
norm = lambda s: re.sub(r'[^a-z0-9ñ ]', '', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode()).split()
wm = WhisperModel('small', device='cpu', compute_type='int8'); words = {}
for k, (v, txt) in LINES.items():
    best = None
    for seed in range(1, 7):
        w, ok = V.synth(txt, REF[v], EXA[v], seed=seed, temp=0.75)
        a16 = np.interp(np.arange(0, len(w), 1.5), np.arange(len(w)), w).astype(np.float32)
        heard = ' '.join(s.text for s in wm.transcribe(a16, language='es')[0])
        r = difflib.SequenceMatcher(None, norm(txt), norm(heard)).ratio(); score = r - (0.3 if not ok else 0)
        print(k, seed, round(len(w) / V.SR, 2), round(r, 2), heard, flush=True)
        if best is None or score > best[0]: best = (score, w)
        if score >= 0.95: break
    tmp = P + f'voz/{k}.tmp.wav'; V.save(tmp, best[1]); out = P + f'voz/{k}.wav'
    af = 'silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,highpass=f=70,asetrate=24000*0.97,aresample=24000'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-af', af, '-ar', '44100', '-ac', '1', out], check=True); os.remove(tmp)
    pcm = subprocess.run(['ffmpeg', '-v', 'error', '-i', out, '-f', 'f32le', '-ac', '1', '-ar', '16000', '-'], capture_output=True).stdout
    segs, _ = wm.transcribe(np.frombuffer(pcm, np.float32), language='es', word_timestamps=True)
    words[k] = [{'w': x.word.strip(), 's': round(x.start, 3), 'e': round(x.end, 3)} for s in segs for x in s.words]
json.dump(words, open(P + 'voz/words.json', 'w'), ensure_ascii=False, indent=1); print('LISTO')
