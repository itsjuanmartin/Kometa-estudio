# Línea de tiempo de LA CIRCULAR · Parte 1 (voces Piper, una frase por archivo).
# Genera: edl.json (sound.py) · scenes/_edl.js · story/shots.json · config.json
import json, sys, os
sys.path.insert(0, os.path.dirname(__file__)); from lines import LINES
P = 'projects/circular-p1/'; WJ = json.load(open(P + 'voz/words.json'))
t = 0.0; clips = []
for i, ((src, spoken, shown, shot, gap), w) in enumerate(zip(LINES, WJ)):
    t += gap; d = w['dur']; txt = shown or spoken
    clips.append({'src': src, 'file': f'{P}voz/{i:02d}.wav', 't': round(t, 3), 'd': round(d, 3), 'text': txt, 'shot': shot,
                  'words': [{'w': x['w'], 's': round(x['s'] + t, 3), 'e': round(x['e'] + t, 3)} for x in w['words']]})
    t += d
END = round(t + 4.4, 2)
shots = []
for c in clips:
    if not shots or shots[-1]['params']['scene'] != c['shot']: shots.append({'id': f's{len(shots)+1:02d}', 'start': round(c['t'] - 0.12, 3), 'params': {'scene': c['shot']}})
shots.append({'id': f's{len(shots)+1:02d}', 'start': round(clips[-1]['t'] + clips[-1]['d'] + 0.25, 3), 'params': {'scene': 'replay'}})
shots[0]['start'] = 0
for i, s in enumerate(shots): s['end'] = shots[i + 1]['start'] if i + 1 < len(shots) else END
json.dump({'end': END, 'clips': clips}, open(P + 'edl.json', 'w'), ensure_ascii=False, indent=1)
open(P + 'scenes/_edl.js', 'w').write('// generado por edl.py — no editar a mano\nexport const EDL = ' + json.dumps({'end': END, 'clips': [{k: c[k] for k in ('t', 'd', 'text', 'shot', 'src', 'words')} for c in clips]}, ensure_ascii=False) + ';\n')
T = 'LA CIRCULAR · Parte 1'
json.dump({'title': T, 'duration': END, 'shots': shots}, open(P + 'story/shots.json', 'w'), ensure_ascii=False, indent=1)
json.dump({'title': T, 'aspect': '9:16', 'resolution': '1080p', 'fps': 30, 'style': 'toon', 'duration': END, 'captions': False, 'bars': 'none', 'fadeIn': 0, 'fadeOut': 0.3}, open(P + 'config.json', 'w'), indent=1)
for s in shots: print(f"{s['id']} {s['start']:7.2f}-{s['end']:7.2f} ({s['end']-s['start']:5.2f}) {s['params']['scene']}")
for i, c in enumerate(clips): print(i, c['t'], c['shot'])
print('TOTAL', END)
