# «¿Y si te tocará… si los nazis hubieran ganado?» — Short YSTT. Voz Alberto Rodríguez (grabada por el usuario),
# pasada por prep.py (pausas ≤0,32 s, atempo 1,10). La voz va ENTERA y continua; las frases salen de la alineación.
# Genera: edl.json (sound.py) · scenes/_edl.js · story/shots.json · config.json
import json
P = 'projects/ystt-short-ganaban/'; V = 'guiones/short-si-ganaban/voz/'
W = json.load(open(V + 'align/1_voz_fast.json'))
FIX = {'sí': 'si', 'vídeo': 'video', 'Y': '¿Y'}
# arreglos de texto en pantalla (no cambian tiempos)
sents, cur = [], []
for i, w in enumerate(W):
    cur.append(dict(w))
    if w['w'][-1] in '.?' or i == len(W) - 1: sents.append(cur); cur = []
# fusiona tokens rotos («2 .800» → «2.800»)
for s in sents:
    k = 0
    while k < len(s) - 1:
        if s[k + 1]['w'].startswith('.') and s[k]['w'].isdigit(): s[k]['w'] += s[k + 1]['w']; s[k]['e'] = s[k + 1]['e']; del s[k + 1]
        else: k += 1
SHOT = ['despertar', 'altavoz', 'escuela', 'germania', 'germania', 'casi', 'casi', 'casi', 'casi', 'invasion', 'invasion',
        'lista', 'lista', 'lista', 'lista', 'lista', 'porque', 'porque', 'dunkerque', 'barcos', 'barcos', 'barcos', 'aqui',
        'dilema', 'dilema', 'dilema', 'dilema', 'pedido']
assert len(SHOT) == len(sents), (len(SHOT), len(sents))
clips = []
for i, s in enumerate(sents):
    words = [{'w': w['w'], 's': w['s'], 'e': w['e']} for w in s]
    txt = ' '.join(w['w'] for w in words)
    if i == 0: txt = txt.replace('Y sí', '¿Y si').replace('guerra.', 'guerra?')
    txt = txt.replace('vídeo', 'video').replace('la guerra de los mundos', '«La guerra de los mundos»').replace(' 2.800', ' 2.800')
    t0 = s[0]['s']; t1 = s[-1]['e']
    clips.append({'id': f'c{i:02d}', 't': round(t0, 3), 'd': round(t1 - t0, 3), 'text': txt, 'shot': SHOT[i], 'words': words})
dur = float(__import__('subprocess').run(['ffprobe', '-v', 'quiet', '-show_entries', 'format=duration', '-of', 'csv=p=0', V + '1_voz_fast.wav'], capture_output=True, text=True).stdout)
END = round(max(dur, clips[-1]['t'] + clips[-1]['d']) + 1.6, 2)
shots = []
for c in clips:
    if not shots or shots[-1]['params']['scene'] != c['shot']:
        shots.append({'id': f's{len(shots)+1:02d}', 'start': round(c['t'] - 0.12, 3) if shots else 0, 'params': {'scene': c['shot']}})
for i, s in enumerate(shots): s['end'] = shots[i + 1]['start'] if i + 1 < len(shots) else END
json.dump({'end': END, 'voice': V + '1_voz_fast.wav', 'clips': clips}, open(P + 'edl.json', 'w'), ensure_ascii=False, indent=1)
open(P + 'scenes/_edl.js', 'w').write('// generado por edl.py — no editar a mano\nexport const EDL = ' + json.dumps({'end': END, 'clips': clips}, ensure_ascii=False) + ';\n')
T = '¿Y si te tocará vivir si los nazis hubieran ganado?'
json.dump({'title': T, 'duration': END, 'shots': shots}, open(P + 'story/shots.json', 'w'), ensure_ascii=False, indent=1)
json.dump({'title': T, 'aspect': '9:16', 'resolution': '1080p', 'fps': 30, 'style': 'toon', 'duration': END, 'captions': False, 'bars': 'none', 'fadeIn': 0, 'fadeOut': 0.3}, open(P + 'config.json', 'w'), indent=1)
for s in shots: print(f"{s['id']} {s['start']:6.2f}-{s['end']:6.2f} {s['params']['scene']}")
for c in clips: print(c['id'], c['t'], c['text'])
