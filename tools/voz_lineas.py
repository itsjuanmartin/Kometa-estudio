# tools/voz_lineas.py — genera frases sueltas con voz natural (Chatterbox) y las comprueba con Whisper.
# uso: python3 tools/voz_lineas.py lineas.json carpeta_salida
# lineas.json: [{"id": "c1", "text": "...", "ref": "ruta/ref.wav", "exag": 0.5}, ...]
import sys, os, re, json, unicodedata, difflib, subprocess, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import voz_natural as V
from faster_whisper import WhisperModel
norm = lambda s: re.sub(r'[^a-z0-9ñ ]', '', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode()).split()
wm = WhisperModel('small', device='cpu', compute_type='int8')
lines = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
for L in lines:
    best = None
    for seed in L.get('seeds', [0, 1, 2, 3, 4, 5, 6, 7]):
        w, ok = V.synth(L['text'], L.get('ref'), L.get('exag', 0.5), seed=seed, temp=0 if seed == 0 else 0.75)
        a16 = np.interp(np.arange(0, len(w), 1.5), np.arange(len(w)), w).astype(np.float32)
        heard = ' '.join(s.text for s in wm.transcribe(a16, language='es')[0])
        r = difflib.SequenceMatcher(None, norm(L.get('check', L['text'])), norm(heard)).ratio() - (0 if ok else 0.3)
        print(f"{L['id']} seed{seed} {len(w)/V.SR:5.2f}s {r:.2f} | {heard.strip()}", flush=True)
        if best is None or r > best[0]: best = (r, w)
        if r >= 0.97: break
    tmp = f"{out}/{L['id']}.tmp.wav"; V.save(tmp, best[1])
    af = 'silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,highpass=f=70'
    if L.get('tempo'): af += f",rubberband=tempo={L['tempo']}:pitch=1:formant=preserved"
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-af', af, '-ar', '44100', '-ac', '1', f"{out}/{L['id']}.wav"], check=True); os.remove(tmp)
print('LISTO')
