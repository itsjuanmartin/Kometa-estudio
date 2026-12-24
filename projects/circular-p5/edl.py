# Línea de tiempo de LA CIRCULAR · Parte 5 (v3): narrador ElevenLabs cortado frase a frase del archivo acelerado.
# Genera: edl.json (sound.py) · scenes/_edl.js · story/shots.json · config.json
import json, sys, os, re, unicodedata, subprocess
sys.path.insert(0, os.path.dirname(__file__)); from lines import LINES
P = 'projects/circular-p5/'; V = 'series/la-circular/voz/'
NARR = json.load(open(V + 'align/5_p5_fast.json')); CAN = json.load(open(V + 'align/0_canal_fast.json'))
norm = lambda s: re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode()).replace('v', 'b')
dur = lambda f: float(subprocess.run(['ffprobe', '-v', 'quiet', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout)
def find(W, a, b, after):
    a, na = (a.split('#')[0], int(a.split('#')[1])) if '#' in a else (a, 1)
    i = [k for k in range(after, len(W)) if norm(W[k]['w']) == norm(a)][na - 1]
    b, nth = (b.split('#')[0], int(b.split('#')[1])) if '#' in b else (b, 1)   # «vagón#2» = segunda vez que aparece
    js = [k for k in range(i, len(W)) if norm(W[k]['w']) == norm(b)]
    return i, js[nth - 1]
OLD = {}               # palabras de las voces Chatterbox (por id)
t = 0.0; clips = []; ptr = {'N': next(k for k, w in enumerate(NARR) if norm(w['w']) == norm('vida')) + 1, 'C': 0}   # salta la rama A
for cid, src, a, b, txt, shot, gap in LINES:
    t += gap
    if src in 'NC':
        W, f = (NARR, V + '5_p5_fast.wav') if src == 'N' else (CAN, V + '0_canal_fast.wav')
        i, j = find(W, a, b, ptr[src]); ptr[src] = j + 1
        s = max(0.0, W[i]['s'] - 0.05); e = W[j]['e'] + 0.14
        if j + 1 < len(W): e = min(e, W[j + 1]['s'] - 0.03)
        words = [{'w': {'Doñamparo': 'Doña Amparo', 'Bota': 'Vota', 'demandado': 'de Amparo'}.get(w['w'].strip(',.'), w['w']), 's': round(w['s'] - s + t, 3), 'e': round(w['e'] - s + t, 3)} for w in W[i:j + 1]]
        clips.append({'id': cid, 'src': src, 'file': f, 's': round(s, 3), 'e': round(e, 3), 't': round(t, 3), 'd': round(e - s, 3), 'text': txt, 'shot': shot, 'words': words})
    else:
        f = P + a; d = dur(f); ow = OLD[cid]
        clips.append({'id': cid, 'src': src, 'file': f, 's': 0.0, 'e': round(d, 3), 't': round(t, 3), 'd': round(d, 3), 'text': txt, 'shot': shot,
                      'words': [{'w': w['w'], 's': round(w['s'] + t, 3), 'e': round(w['e'] + t, 3)} for w in ow]})
    t += clips[-1]['d']
OUTRO_T = next(c for c in clips if c['shot'] == 'outro')['t'] - 0.15                 # la animación final arranca con la frase «Vota en los comentarios…»
END = round(clips[-1]['t'] + clips[-1]['d'] + 2.6, 2)
shots = []
for c in clips:
    if not shots or shots[-1]['params']['scene'] != c['shot']: shots.append({'id': f's{len(shots)+1:02d}', 'start': round(c['t'] - 0.1 if shots else 0, 3), 'params': {'scene': c['shot']}})
shots[-1]['start'] = round(OUTRO_T, 3)
for i, s in enumerate(shots): s['end'] = shots[i + 1]['start'] if i + 1 < len(shots) else END
keys = ('id', 't', 'd', 'text', 'shot', 'src', 'words')
json.dump({'end': END, 'clips': clips}, open(P + 'edl.json', 'w'), ensure_ascii=False, indent=1)
open(P + 'scenes/_edl.js', 'w').write('// generado por edl.py — no editar a mano\nexport const EDL = ' + json.dumps({'end': END, 'clips': [{k: c[k] for k in keys} for c in clips]}, ensure_ascii=False) + ';\n')
T = 'LA CIRCULAR · Parte 5'
json.dump({'title': T, 'duration': END, 'shots': shots}, open(P + 'story/shots.json', 'w'), ensure_ascii=False, indent=1)
json.dump({'title': T, 'aspect': '9:16', 'resolution': '1080p', 'fps': 30, 'style': 'toon', 'duration': END, 'captions': False, 'bars': 'none', 'fadeIn': 0, 'fadeOut': 0.3}, open(P + 'config.json', 'w'), indent=1)
for s in shots: print(f"{s['id']} {s['start']:7.2f}-{s['end']:7.2f} ({s['end']-s['start']:5.2f}) {s['params']['scene']}")
for c in clips: print(f"{c['id']:8s} {c['t']:6.2f} {c['d']:5.2f} {c['src']} {' '.join(w['w'] for w in c['words'])[:70]}")
print('TOTAL', END)
