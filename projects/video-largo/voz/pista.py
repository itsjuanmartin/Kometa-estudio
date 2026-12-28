"""Pista de voz con ritmo: cada frase del original se corta, se ralentiza (rubberband) y se coloca con pausas
y con los huecos [SIN VOZ] del guion. Escribe voz/vN_pista.wav y voz/vN_tl.json (frases, ARIA y marcas)."""
import json, subprocess, numpy as np, scipy.io.wavfile as wf, sys
SR = 48000; TEMPO = 0.88; GAP = .42
def lee(p):
    sr, x = wf.read(p); x = x.astype(np.float32) / 32768; return x if x.ndim == 1 else x.mean(1)
def estira(x):
    wf.write('/tmp/claude-0/s/074450258894/scratchpad/_a.wav', SR, (x * 32767).astype(np.int16))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', '/tmp/claude-0/s/074450258894/scratchpad/_a.wav', '-af', f'rubberband=tempo={TEMPO}:transients=smooth:detector=soft:window=standard:pitchq=quality', '/tmp/claude-0/s/074450258894/scratchpad/_b.wav'], check=True)
    return lee('/tmp/claude-0/s/074450258894/scratchpad/_b.wav')
# guion de montaje: ('B', bloque) narra todas sus frases; ('sv', s, marca) hueco sin voz; ('tras', 'texto inicial', s) pausa extra tras esa frase; ('aria', n)
V1 = [('sv', 6.5, 'intro'), ('B', 'BLOQUE 1'), ('sv', 2.0, None),
      ('marca', 'mercurio'), ('sv', 8.0, 'cae_mercurio'), ('B', 'BLOQUE 2'), ('sv', 1.5, None),
      ('marca', 'venus'), ('sv', 9.0, 'cae_venus'), ('B', 'BLOQUE 3'), ('sv', 1.5, None),
      ('marca', 'tierra'), ('sv', 7.0, 'cae_tierra'), ('B', 'BLOQUE 4'), ('sv', 1.2, None),
      ('marca', 'marte'), ('sv', 4.0, 'cae_marte'), ('B', 'BLOQUE 5'), ('sv', .8, None),
      ('marca', 'cta'), ('B', 'BLOQUE 6'), ('sv', .8, None),
      ('marca', 'jupiter'), ('sv', 6.5, 'golpe_jupiter'), ('B', 'BLOQUE 7'), ('sv', 1.2, None),
      ('marca', 'saturno'), ('sv', 4.0, 'cae_saturno'), ('B', 'BLOQUE 8'), ('sv', 1.2, None),
      ('marca', 'urano'), ('sv', 4.0, 'cae_urano'), ('B', 'BLOQUE 9'), ('sv', 1.2, None),
      ('marca', 'neptuno'), ('sv', 6.0, 'viento_neptuno'), ('B', 'BLOQUE 10'), ('sv', 1.2, None),
      ('marca', 'pluton'), ('sv', 6.0, 'cae_pluton'), ('B', 'BLOQUE 11'), ('sv', 2.0, None),
      ('marca', 'final'), ('B', 'BLOQUE 12'), ('sv', 14.0, 'pantalla_final')]
P1 = {'Aquí puedes quitarte el casco.': (3.0, 'visor_tierra'), 'Das saltos de casi tres metros.': (7.0, 'salto_marte'),
      'Y nadie sabe del todo por qué tiene esa forma.': (6.5, 'anillos_saturno'), 'Si saltas, subes cinco metros… y te quedas ocho segundos en el aire.': (7.0, 'salto_pluton'),
      'Tu traje dura segundos.': (1.2, None), 'Uno detrás de otro.': (1.0, 'flashes'), 'No es Marte.': (.6, None),
      'Y una acaba de rajarte el casco.': (1.0, None), 'La NASA ha estudiado mandar allí naves que floten.': (1.6, None),
      'Este.': (1.2, None), 'Eres afortunado de estar vivo.': (1.8, None), 'Y el Sol… ya es solo una estrella.': (1.0, None)}
V2 = [('sv', 4.0, 'alarma'), ('aria', 1), ('sv', .8, None), ('B', 'N1'), ('sv', 1.5, None),
      ('marca', 'marte'), ('sv', 7.0, 'cae_marte'), ('B', 'N2'), ('aria', 2), ('B', 'N3'), ('sv', 1.2, None),
      ('marca', 'luna'), ('sv', 5.0, 'cae_luna'), ('B', 'N4'), ('sv', 1.2, None),
      ('marca', 'venus'), ('sv', 5.0, 'cae_venus'), ('B', 'N5'), ('sv', 9.0, 'ciudad_venus'), ('aria', 3), ('B', 'N6'), ('sv', .8, None),
      ('marca', 'cta'), ('B', 'N7'), ('sv', .8, None),
      ('marca', 'europa'), ('sv', 6.0, 'cae_europa'), ('B', 'N8'), ('aria', 4), ('sv', 7.0, 'tunel_europa'), ('B', 'N9'), ('sv', 1.2, None),
      ('marca', 'mercurio'), ('sv', 4.0, 'cae_mercurio'), ('B', 'N10'), ('sv', 1.5, None),
      ('marca', 'titan'), ('sv', 10.0, 'cae_titan'), ('B', 'N11'), ('aria', 5), ('sv', 2.0, 'valvula'), ('B', 'N12'), ('sv', 14.0, 'vuelo_titan'), ('B', 'N13'), ('sv', 1.5, None),
      ('marca', 'final'), ('B', 'N14'), ('sv', 2.0, 'tierra_vuelve'), ('aria', 6), ('sv', 1.0, None), ('B', 'N15'), ('sv', 14.0, 'pantalla_final')]
P2 = {'No importa por qué.': (.4, None), 'O sea, nuestra propia ciudad sería el globo.': (.6, None), 'Y quizá… vida.': (.8, None),
      'Y aquí todo cambia.': (.8, None), 'Y aquí… lo tenemos gratis.': (1.0, None), 'No hay planeta B.': (.6, None)}
def hace(v, plan, pausas):
    F = json.load(open(f'voz/{v}_frases.json')); x = lee(f'voz/{v}_orig.wav'); N = len(x)
    out = np.zeros(int(900 * SR), np.float32); t = 0.; tl = {'frases': [], 'aria': [], 'marcas': {}, 'sv': []}
    def pon(y, at):
        i = int(at * SR); out[i:i + len(y)] += y
    for it in plan:
        if it[0] == 'sv':
            if it[2]: tl['sv'].append({'id': it[2], 'a': t, 'b': t + it[1]})
            t += it[1]
        elif it[0] == 'marca': tl['marcas'][it[1]] = t
        elif it[0] == 'aria':
            y = lee(f'voz/aria/a{it[1]}.wav') if False else None
            sr, y = wf.read(f'voz/aria/a{it[1]}.wav'); y = y.astype(np.float32) / 32768
            d = len(y) / sr; tl['aria'].append({'n': it[1], 'a': t + .35, 'b': t + .35 + d}); t += d + .35 + .5
        else:
            fr = [f for f in F if f['bloque'] == it[1]]
            for k, f in enumerate(fr):
                j = F.index(f); a0 = F[j - 1]['b'] if j > 0 else 0; b1 = F[j + 1]['a'] if j + 1 < len(F) else N / SR
                ca = max(a0, f['a'] - .06) if j > 0 else 0; cb = min(b1, f['b'] + .12)
                ca = (ca + f['a']) / 2 if j > 0 else 0; ca = min(ca, f['a'] - .02) if j > 0 else 0
                y = x[int(max(0, ca) * SR):int(cb * SR)].copy(); fl = int(.012 * SR); y[:fl] *= np.linspace(0, 1, fl); y[-fl:] *= np.linspace(1, 0, fl)
                y = estira(y); d = len(y) / SR
                pon(y, t); tl['frases'].append({'bloque': it[1], 'texto': f['texto'], 'a': t + (f['a'] - ca) / TEMPO, 'b': t + d - .1, 'ws': []})
                # palabras dentro de la frase (para subtítulos)
                import json as _j
                t += d + (pausas.get(f['texto'], (0, None))[0]) + (GAP if k < len(fr) - 1 else .15)
                if f['texto'] in pausas and pausas[f['texto']][1]: tl['sv'].append({'id': pausas[f['texto']][1], 'a': t - pausas[f['texto']][0] - GAP, 'b': t - GAP})
    tl['dur'] = t; out = out[:int(t * SR)]
    W = json.load(open(f'voz/{v}_words.json'))
    wf.write(f'voz/{v}_pista.wav', SR, (np.clip(out, -1, 1) * 32767).astype(np.int16)); json.dump(tl, open(f'voz/{v}_tl.json', 'w'), ensure_ascii=False, indent=0)
    print(v, 'duración', round(t, 1), 's =', f'{int(t // 60)}:{int(t % 60):02d}', {k: round(a, 1) for k, a in tl['marcas'].items()})
hace('v1', V1, P1); hace('v2', V2, P2)
