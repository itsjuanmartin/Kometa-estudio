# Genera las voces con Piper (gratis, local), una frase por archivo, y saca los tiempos de cada palabra con faster-whisper.
# uso: python3 projects/circular-p1/voices.py   → voz/NN.wav + voz/words.json
import sys, os, json, subprocess, re, unicodedata, difflib
sys.path.insert(0, os.path.dirname(__file__)); from lines import LINES
P = 'projects/circular-p1/voz/'; M = 'assets/piper/'
VOX = {'N': ('es_MX-claude-high', 1.12, 0.6, 0.8), 'M': ('es_MX-ald-medium', 1.18, 0.5, 0.6), 'A': ('es_AR-daniela-high', 1.15, 0.55, 0.7)}
norm = lambda s: re.sub(r'[^a-z0-9ñ]', '', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode())
for i, (v, txt, *_ ) in enumerate(LINES):
    out = f'{P}{i:02d}.wav'
    if os.path.exists(out): continue
    m, ls, ns, nw = VOX[v]; raw = f'{P}{i:02d}_raw.wav'
    subprocess.run(['piper', '-m', M + m + '.onnx', '-f', raw, '--length-scale', str(ls), '--noise-scale', str(ns), '--noise-w-scale', str(nw), '--sentence-silence', '0.32'],
                   input=txt.replace('…', '...').encode(), check=True, capture_output=True)
    af = 'silenceremove=start_periods=1:start_threshold=-50dB,areverse,silenceremove=start_periods=1:start_threshold=-50dB,areverse'
    if v == 'A': af = 'asetrate=22050*0.93,aresample=22050,' + af + ',highpass=f=90,lowpass=f=7000,volume=0.9'   # señora mayor: más grave y pausada
    if v == 'N': af = af + ',bass=g=3:f=120,equalizer=f=3000:t=q:w=1:g=1.5'                                                  # narrador más cálido
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', raw, '-af', af, '-ar', '44100', '-ac', '1', out], check=True); os.remove(raw)
# tiempos por palabra
from faster_whisper import WhisperModel
wm = WhisperModel('small', device='cpu', compute_type='int8'); res = []
for i, (v, txt, *_ ) in enumerate(LINES):
    f = f'{P}{i:02d}.wav'; dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout)
    import numpy as np; au = np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout, np.float32)
    segs, _ = wm.transcribe(au, language='es', word_timestamps=True)
    rec = [(w.word.strip(), w.start, w.end) for s in segs for w in s.words]
    sw = txt.split(); a = [norm(w) for w in sw]; b = [norm(r[0]) for r in rec]; tim = [None] * len(sw)
    for blk in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        for k in range(blk.size): tim[blk.a + k] = rec[blk.b + k][1:]
    # interpolar las que no casaron (por longitud de letras)
    for k in range(len(sw)):
        if tim[k] is None:
            j0 = k - 1; j1 = k
            while j1 < len(sw) and tim[j1] is None: j1 += 1
            s0 = tim[j0][1] if j0 >= 0 else 0.0; s1 = tim[j1][0] if j1 < len(sw) else dur
            seg = sw[k:j1]; tot = sum(len(x) + 1 for x in seg); acc = 0
            for q, x in enumerate(seg):
                a0 = s0 + (s1 - s0) * acc / tot; acc += len(x) + 1; tim[k + q] = (a0, s0 + (s1 - s0) * acc / tot)
    res.append({'dur': dur, 'words': [{'w': w, 's': round(t[0], 3), 'e': round(t[1], 3)} for w, t in zip(sw, tim)]})
    print(f'{i:02d} {v} {dur:5.2f}s  match {sum(1 for x in a if x in b)}/{len(a)}')
json.dump(res, open(P + 'words.json', 'w'), ensure_ascii=False)
print('TOTAL voz', round(sum(r['dur'] for r in res), 1), 's')
