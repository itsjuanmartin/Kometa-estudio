# Acelera la voz del narrador sin cambiar el tono: (1) recorta pausas largas dentro de cada archivo
# (huecos entre palabras > CAP se dejan en CAP) y (2) atempo. Escribe <n>_fast.wav y align/<n>_fast.json.
import json, subprocess, sys, numpy as np
CAP, TEMPO, SR = 0.32, 1.10, 48000
def load(f):
    raw = subprocess.run(['ffmpeg', '-v', 'quiet', '-i', f, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()
for n in sys.argv[1:]:
    a = load(f'{n}.mp3'); W = json.load(open(f'align/{n}.json'))
    out, NW, pos, prev = [], [], 0.0, 0.0      # prev = fin conservado del audio original
    fade = int(0.012 * SR)
    def push(seg):
        global pos
        out.append(seg); pos += len(seg) / SR
    # tramo inicial: hasta 0.08 s antes de la primera palabra
    start = max(0.0, W[0]['s'] - 0.08); prev = start
    for i, w in enumerate(W):
        nxt = W[i + 1]['s'] if i + 1 < len(W) else None
        end = w['e']
        if nxt is None: cut = min(len(a) / SR, end + 0.35)
        else:
            gap = nxt - end
            cut = nxt if gap <= CAP else end + CAP / 2
        seg = a[int(prev * SR):int(cut * SR)].copy()
        t0 = pos
        NW.append({'w': w['w'], 's': round(t0 + (w['s'] - prev), 3), 'e': round(t0 + (w['e'] - prev), 3)})
        if nxt is not None and nxt - end > CAP:
            seg[-fade:] *= np.linspace(1, 0, fade)
            push(seg); prev = nxt - CAP / 2
            tail = a[int(prev * SR):int(nxt * SR)].copy(); tail[:fade] *= np.linspace(0, 1, fade); push(tail); prev = nxt
        else:
            push(seg); prev = cut
    y = np.concatenate(out)
    tmp = f'/tmp/claude-0/s/754945342289/scratchpad/{n}_c.f32'; y.astype(np.float32).tofile(tmp)
    subprocess.run(['ffmpeg', '-y', '-v', 'quiet', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', tmp, '-af', f'atempo={TEMPO}', '-c:a', 'pcm_s16le', f'{n}_fast.wav'], check=True)
    for w in NW: w['s'] = round(w['s'] / TEMPO, 3); w['e'] = round(w['e'] / TEMPO, 3)
    json.dump(NW, open(f'align/{n}_fast.json', 'w'), ensure_ascii=False)
    d = float(subprocess.run(['ffprobe', '-v', 'quiet', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'{n}_fast.wav'], capture_output=True, text=True).stdout)
    print(n, round(len(a) / SR, 1), '->', round(d, 1))
