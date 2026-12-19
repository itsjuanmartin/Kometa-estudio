# Planos del Short v2 (estilo globo): parte las escenas de la v1 en globo 3D / foto de archivo según palabras.
import json, re, unicodedata
P = 'projects/ystt-ganaban-v2/'; E = json.load(open('projects/ystt-short-ganaban/edl.json')); CL = E['clips']
norm = lambda s: re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode())
def wi(i, w, nth=0): ws = [x for x in CL[i]['words'] if norm(x['w']) == norm(w)]; return ws[min(nth, len(ws) - 1)]['s']
st = lambda name: next(c['t'] for c in CL if c['shot'] == name) - 0.12
cuts = [(0, 'despertar'), (st('altavoz'), 'altavoz'), (st('escuela'), 'escuela'), (st('germania'), 'germania'), (wi(4, 'En') - 0.12, 'cupula'),
        (st('casi'), 'casi'), (st('invasion'), 'invasion'), (st('lista'), 'lista'), (st('porque'), 'porque'), (st('dunkerque'), 'dunkerque'),
        (wi(18, 'atrapados') - 0.1, 'playa'), (st('barcos'), 'dias'), (CL[21]['t'] - 0.12, 'canal'), (st('aqui'), 'aqui'), (st('dilema'), 'dilema'), (st('pedido'), 'pedido')]
shots = [{'id': f's{i+1:02d}', 'start': round(a, 3), 'params': {'scene': n}} for i, (a, n) in enumerate(cuts)]
for i, s in enumerate(shots): s['end'] = shots[i + 1]['start'] if i + 1 < len(shots) else E['end']
json.dump({'title': '¿Y si los nazis hubieran ganado?', 'duration': E['end'], 'shots': shots}, open(P + 'story/shots.json', 'w'), ensure_ascii=False, indent=1)
for s in shots: print(s['id'], s['start'], s['end'], s['params']['scene'])
