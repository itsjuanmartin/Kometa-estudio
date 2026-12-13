# Línea de tiempo de la Parte 1: corta cada frase de las voces (alineadas con whisper) y las coloca sin huecos muertos.
# Genera: edl.json (para sound.py) · scenes/_edl.js (tiempos para la imagen) · story/shots.json · config.json
import json, re, unicodedata
V = 'projects/guardia/voz/'
A = {k: json.load(open(V + f'align/{f}.json')) for k, f in [('N', '1_narrador_a'), ('C', '3_central_libre'), ('R', '4_ramirez_libre')]}
FILES = {'N': V + '1_narrador_a.mp3', 'C': V + '3_central_libre.mp3', 'R': V + '4_ramirez_libre.mp3'}
norm = lambda s: re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode())
def find(src, first, last, after=0.0):
    W = A[src]; f, l = norm(first), norm(last)
    for i, w in enumerate(W):
        if w['s'] < after - 0.01 or norm(w['w']) != f: continue
        for j in range(i, min(i + 60, len(W))):
            if norm(W[j]['w']) == l: return W[i]['s'], W[j]['e']
    raise SystemExit(f'no encontrado {src}: {first} … {last} (después de {after})')
# (voz, primera palabra, última palabra, texto en pantalla, plano, hueco antes)
L = [
 ('N', 'Imagina', 'maniquíes', 'Imagina que es tu primera noche como guardia de seguridad en un centro comercial… y alguien está cambiando de lugar los maniquíes.', 'pasillo', 0.15),
 ('N', '10', 'noche', 'Diez de la noche.', 'cortinas', 0.3),
 ('N', 'Bajan', 'tú', 'Bajan las cortinas metálicas. Adentro solo quedan tú…', 'cortinas', 0.2),
 ('N', 'Y', 'turno', 'y Ramírez, un guardia de sesenta años que lleva treinta haciendo este turno.', 'ramirez', 0.35),
 ('N', 'y', 'solo', 'Y el radio se enciende solo.', 'radio', 0.25),
 ('C', 'Central', 'reglas', '«Central a Galerías Aurora. Esta noche se aplica el protocolo nocturno. Tres reglas.»', 'radio', 0.3),
 ('C', 'Uno', 'doce', '«Uno: cada hora, cuenta los maniquíes de la cámara siete. Son doce. Siempre doce.»', 'regla1', 0.45),
 ('C', 'Dos', 'canción', '«Dos: si suena la música ambiental, no te muevas hasta que termine la canción.»', 'regla2', 0.4),
 ('C', 'Tres', 'uniforme', '«Tres: nadie entra después del cierre. Nadie. Aunque traiga uniforme.»', 'regla3', 0.4),
 ('N', 'Ramírez', 'café', 'Ramírez ni se inmuta. Te pasa un café:', 'cafe', 0.4),
 ('R', 'Tú', 'yo', '«Tú cumple las reglas y vas a llegar a jubilarte… como yo.»', 'cafe2', 0.2),
 ('N', '11', '13', 'Once de la noche: doce maniquíes. Doce y media: doce. A la una cuentas otra vez… y hay trece.', 'conteo', 0.4),
 ('N', 'El', 'pared', 'El que sobra está mirando hacia la pared.', 'sobra', 0.25),
 ('N', 'Ramírez', 'linterna', 'Ramírez agarra la linterna:', 'linterna', 0.2),
 ('R', 'Tú', 'aquí', '«Tú no te muevas de aquí.»', 'linterna', 0.15),
 ('N', 'en', 'congela', 'En la cámara siete lo ves llegar. Le toca el hombro… y la imagen se congela.', 'cam7', 0.3),
 ('N', 'Cuando', 'guardia', 'Cuando vuelve la imagen, no hay trece maniquíes. Hay catorce. Y uno trae uniforme de guardia.', 'catorce', 1.0),
 ('N', 'te', 'mandar', 'Te vibra el celular. Es tu hermana: «¿Quién es el que está detrás de ti en la foto que me acabas de mandar?»', 'celular', 0.35),
 ('N', 'Tú', 'cara', 'Tú no mandaste ninguna foto. Pero ahí está, enviada desde tu celular: tú, de espaldas, mirando las cámaras. Y detrás, algo muy alto… con una etiqueta de precio en lugar de cara.', 'foto', 0.4),
 ('N', 'Y', 'ambiental', 'Y justo en ese momento… empieza a sonar la música ambiental.', 'musica', 0.6),
 ('N', 'La', 'haces', 'La canción dura tres minutos. ¿Qué haces?', 'cancion', 0.3),
 ('N', 'Rompes', 'espalda', 'A: rompes la regla dos y te das la vuelta. B: te quedas quieto hasta que termine… con eso a tu espalda.', 'dilema', 0.25),
 ('N', 'Elige', 'Ramírez', 'Elige en los comentarios. En la parte dos vas a ver qué le pasó de verdad a Ramírez.', 'cierre', 0.3),
]
after = {'N': 0, 'C': 19.5, 'R': 0}; t = 0.0; clips = []
for src, a, b, txt, shot, gap in L:
    s, e = find(src, a, b, after[src]); after[src] = e
    s = max(0, s - 0.06); e = e + 0.12; t += gap
    clips.append({'src': src, 'file': FILES[src], 's': round(s, 3), 'e': round(e, 3), 't': round(t, 3), 'd': round(e - s, 3), 'text': txt, 'shot': shot,
                  'words': [{'w': w['w'], 's': round(w['s'] - s + t, 3), 'e': round(w['e'] - s + t, 3)} for w in A[src] if w['s'] >= s and w['e'] <= e + 0.01]})
    t += e - s
END = round(t + 4.2, 2)       # «¿lo has visto?» + sígueme
# planos: cada plano empieza con su primera frase
shots = []; 
for c in clips:
    if not shots or shots[-1]['params']['scene'] != c['shot']: shots.append({'id': f's{len(shots)+1:02d}', 'start': round(max(0, c['t'] - (c is not clips[0]) * 0.0), 3), 'params': {'scene': c['shot']}})
shots.append({'id': f's{len(shots)+1:02d}', 'start': round(clips[-1]['t'] + clips[-1]['d'] + 0.2, 3), 'params': {'scene': 'replay'}})
shots[0]['start'] = 0
for i, s in enumerate(shots): s['end'] = shots[i + 1]['start'] if i + 1 < len(shots) else END
json.dump({'end': END, 'clips': clips}, open('projects/guardia-p1/edl.json', 'w'), ensure_ascii=False, indent=1)
open('projects/guardia-p1/scenes/_edl.js', 'w').write('// generado por edl.py — no editar a mano\nexport const EDL = ' + json.dumps({'end': END, 'clips': [{k: c[k] for k in ('t', 'd', 'text', 'shot', 'src', 'words')} for c in clips]}, ensure_ascii=False) + ';\n')
json.dump({'title': 'LA GUARDIA DE NOCHE · Parte 1', 'duration': END, 'shots': shots}, open('projects/guardia-p1/story/shots.json', 'w'), ensure_ascii=False, indent=1)
json.dump({'title': 'LA GUARDIA DE NOCHE · Parte 1', 'aspect': '9:16', 'resolution': '1080p', 'fps': 30, 'style': 'toon', 'duration': END, 'captions': False, 'bars': 'none', 'fadeIn': 0, 'fadeOut': 0.3}, open('projects/guardia-p1/config.json', 'w'), indent=1)
for s in shots: print(f"{s['id']} {s['start']:7.2f}-{s['end']:7.2f} ({s['end']-s['start']:5.2f}) {s['params']['scene']}")
print('TOTAL', END)
