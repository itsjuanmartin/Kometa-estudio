"""Frases del guion (VOZ_*.txt) -> tiempos en la voz original (palabras de whisper). Escribe voz/vN_frases.json"""
import json, re, difflib, unicodedata, sys
def nw(s): s = unicodedata.normalize('NFD', s.lower()); return re.sub(r'[^a-z0-9ñ]', '', ''.join(c for c in s if unicodedata.category(c) != 'Mn'))
def bloques(f, solo_narrador=True):
    B = []; cur = None
    for l in open(f).read().split('############ ARIA')[0].splitlines():
        if l.startswith('==='): cur = {'id': l.strip('= ').split(' ·')[0], 'nombre': l.strip('= '), 'frases': []}; B.append(cur); continue
        if l.startswith('###') or not l.strip() or cur is None: continue
        for s in re.split(r'(?<=[.?!])\s+(?=[¿¡A-ZÁÉÍÓÚÑ])', l.strip()):
            if s.strip(): cur['frases'].append(s.strip())
    return B
for v, f in (('v1', 'VOZ_1_caer_en_cada_planeta.txt'), ('v2', 'VOZ_2_dejar_la_tierra.txt')):
    W = json.load(open(f'voz/{v}_words.json')); B = bloques(f)
    toks = []
    for bi, b in enumerate(B):
        for fi, s in enumerate(b['frases']):
            for w in s.split():
                if nw(w): toks.append((bi, fi, nw(w)))
    a = [t[2] for t in toks]; bw = [nw(w['w']) for w in W]
    sm = difflib.SequenceMatcher(a=a, b=bw, autojunk=False); tm = [None] * len(a)
    for blk in sm.get_matching_blocks():
        for k in range(blk.size): tm[blk.a + k] = (W[blk.b + k]['a'], W[blk.b + k]['b'])
    ok = sum(x is not None for x in tm)
    # interpolar huecos
    for i in range(len(tm)):
        if tm[i] is None:
            p = next((tm[j] for j in range(i - 1, -1, -1) if tm[j]), (0, 0)); n = next((tm[j] for j in range(i + 1, len(tm)) if tm[j]), (W[-1]['b'],) * 2)
            tm[i] = (p[1], n[0])
    out = []
    for bi, b in enumerate(B):
        for fi, s in enumerate(b['frases']):
            idx = [i for i, t in enumerate(toks) if t[0] == bi and t[1] == fi]
            out.append({'bloque': b['id'], 'texto': s, 'a': tm[idx[0]][0], 'b': tm[idx[-1]][1]})
    json.dump(out, open(f'voz/{v}_frases.json', 'w'), ensure_ascii=False, indent=0)
    print(v, f'{ok}/{len(a)} palabras emparejadas', len(out), 'frases')
    for o in out[:3] + out[-2:]: print(' ', round(o['a'], 2), round(o['b'], 2), o['texto'][:60])
