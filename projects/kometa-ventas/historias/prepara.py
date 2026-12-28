"""Prepara las historias: corta la voz ya grabada, calcula subtítulos y crea los proyectos del motor. python3 historias/prepara.py (desde projects/kometa-ventas)"""
import json, os, shutil, subprocess
AQ = os.path.dirname(os.path.abspath(__file__)); KV = os.path.dirname(AQ); PR = os.path.dirname(KV)
# voz: (inicio y fin en la grabación original, inicio en el video) · planos: (escena, inicio, opciones)
H = {
 'torpedo': dict(src='ep01-guardaespaldas', fin=37.9, voz=[(8.40, 26.88, .10), (510.80, 514.68, 18.80), (507.14, 510.62, 22.85), (527.42, 531.38, 26.45), (499.60, 503.0, 31.15), (531.48, 533.98, 35.20)],
   planos=[('torpedo', 0, {}), ('estela', 2.72, {}), ('cubierta', 4.95, dict(s0=1.18, s1=1.3, x0=700, run=True, shake=1)), ('cubierta', 9.2, dict(s0=1.9, s1=2.12, x0=790, y0=700, ex=[[0, 'surprised'], [1.6, 'smile']])), ('cubierta', 12.78, dict(s0=1.55, s1=1.72, x0=610, y0=680)), ('cara', 14.1, {}), ('duda', 15.6, {}), ('cubierta', 18.72, dict(s0=1.35, s1=1.4, x0=690, punch=1.1, pz=.55, px=790, py=690, ex=[[0, 'surprised'], [1.1, 'determined']])), ('gira', 22.8, {}), ('explota', 26.4, {}), ('negro', 30.35, {}), ('porter', 31.7, {}), ('marinero', 35.1, {})]),
 'veinte': dict(src='ao-001-binance', fin=33.1, voz=[(0, 3.55, .05), (6.03, 7.75, 3.72), (7.98, 27.75, 5.6), (881.08, 888.05, 25.95)],
   planos=[('reloj', 0, {}), ('dinero', 5.5, {}), ('sin', 12.95, dict(at=[.1, 1.1, 1.95])), ('llamada', 17.5, dict(glitch=6.3)), ('final', 25.85, dict(at=[.6, 3.35, 5.05]))]),
}
# tiempos medidos a oído de máquina (los del episodio se desvían 0,3 s en esta frase)
CORR = [('desde', 499.62, 499.78), ('el', 499.78, 499.98), ('William', 500.0, 500.22), ('D.', 500.24, 500.44), ('Porter…', 500.46, 500.82), ('un', 500.97, 501.08), ('barco', 501.09, 501.3), ('estadounidense,', 501.31, 502.04), ('de', 502.08, 502.16), ('tu', 502.17, 502.27), ('propio', 502.28, 502.5), ('bando…', 502.51, 502.95)]
for n, h in H.items():
    P = f'{PR}/{h["src"]}'; D = f'{KV}/build/p_{n}'; os.makedirs(D + '/scenes', exist_ok=True); os.makedirs(D + '/story', exist_ok=True); os.makedirs(D + '/timeline', exist_ok=True)
    s = open(P + '/scenes/director.js', encoding='utf-8').read(); s = s[:s.rindex('// ---------- registration')]; s = s.replace("import './", "import './") + open(f'{AQ}/{n}.js', encoding='utf-8').read()
    open(D + '/scenes/director.js', 'w', encoding='utf-8').write(s); shutil.copy(P + '/scenes/lib.js', D + '/scenes/lib.js')
    if os.path.exists(P + '/timeline/mouth.json'): shutil.copy(P + '/timeline/mouth.json', D + '/timeline/mouth.json')
    c = json.load(open(P + '/config.json')); c.update(aspect='9:16', fps=30, captions=False, fadeIn=0, fadeOut=0, duration=h['fin']); json.dump(c, open(D + '/config.json', 'w'))
    pl = h['planos']; json.dump(dict(title=n, duration=h['fin'], shots=[dict(id=f'v{i:02}', start=a, end=(pl[i + 1][1] if i + 1 < len(pl) else h['fin']), scene=e, params=dict(o, scene=e), vignette=n == 'torpedo', **{'in': dict(type='cut')}) for i, (e, a, o) in enumerate(pl)]), open(D + '/story/shots.json', 'w'))
    w = json.load(open(P + '/timeline/words.json')); w = w if isinstance(w, list) else w['words']; w = [dict(word=x[0], start=x[1], end=x[2]) if isinstance(x, tuple) else x for x in (w if n != 'torpedo' else [q for q in w if not 499.7 < q['start'] < 503.58] + CORR)]; w.sort(key=lambda q: q['start']); g = lambda x, *k: next(x[q] for q in k if q in x); sub = []; linea = []
    for a, b, o in h['voz']:
        for x in w:
            t0, t1, tx = g(x, 'start', 's'), g(x, 'end', 'e'), g(x, 'w', 'word', 'text')
            if not (a - .06 <= t0 and t1 <= b + .2): continue
            if len(linea) == 3 or linea and (linea[-1][2][-1] in '.,…:?!' or t0 - a + o - linea[-1][1] > .5 or sum(len(q[2]) for q in linea) + len(tx) > 19): sub.append(linea); linea = []
            linea.append([round(t0 - a + o, 3), round(t1 - a + o, 3), tx])
        if linea: sub.append(linea); linea = []
    json.dump(dict(fin=h['fin'], voz=h['voz'], src=h['src'], sub=sub), open(f'{KV}/build/{n}.json', 'w'), ensure_ascii=False); open(f'{KV}/build/{n}.js', 'w').write(f'window.SUB=window.SUB||{{}};SUB.{n}=' + json.dumps(sub, ensure_ascii=False))
    print(n, len(sub), ' | '.join(' '.join(q[2] for q in l) for l in sub))
