# Línea de tiempo de LA GUARDIA DE NOCHE · Parte 3 «El almacén» (gana la B: corres a la entrada).
# Narrador: grabación de ElevenLabs 2_narrador_b.mp3. Central y Ramírez: frases sueltas con voz natural (voz/c*.wav, r*.wav).
# Genera: edl.json (sonido) · scenes/_edl.js (imagen) · story/shots.json · config.json
import json, re, os, unicodedata, subprocess, numpy as np
P = 'projects/guardia-p3/'; V = 'projects/guardia/voz/'
NARR = json.load(open(V + 'align/2_narrador_b.json'))
norm = lambda s: re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode())

# alineación de las frases sueltas (whisper, en caché)
def align_line(f):
    cj = f + '.json'
    if os.path.exists(cj) and os.path.getmtime(cj) > os.path.getmtime(f): return json.load(open(cj))
    from faster_whisper import WhisperModel
    global _wm
    try: _wm
    except NameError: _wm = WhisperModel('small', device='cpu', compute_type='int8')
    au = np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', f, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
    segs, _ = _wm.transcribe(au, language='es', word_timestamps=True)
    W = [{'w': w.word.strip(), 's': round(w.start, 3), 'e': round(w.end, 3)} for s in segs for w in s.words]; json.dump(W, open(cj, 'w'), ensure_ascii=False); return W
dur = lambda f: float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout)

def find(first, last, after):
    f, l = norm(first), norm(last)
    for i, w in enumerate(NARR):
        if w['s'] < after - 0.01 or norm(w['w']) != f: continue
        for j in range(i, min(i + 70, len(NARR))):
            if norm(NARR[j]['w']) == l: return NARR[i]['s'], NARR[j]['e'], i, j
    raise SystemExit(f'no encontrado: {first} … {last} (después de {after})')

# (voz, primera palabra | archivo, última palabra, texto en pantalla, plano, hueco antes)
L = [
 ('N', 'Corriste', 'bodega', 'Corriste hacia la entrada. Pero todos los pasillos terminaban en la misma puerta: la de la bodega.', 'corres', 0.1),
 ('N', 'Adentro', '2019', 'Adentro hay cajas hasta el techo. Cada una con un nombre y una fecha. Julián, 97. Sonia, 2008. Andrés, 2019.', 'cajas', 0.35),
 ('N', 'Abres', 'bendido', 'Abres una. Adentro hay un uniforme de guardia, doblado. Y una etiqueta: «Vendido».', 'abres', 0.35),
 ('N', 'Al', 'hoy', 'Al fondo hay una caja nueva, todavía abierta. Tiene tu nombre. Y la fecha de hoy.', 'tucaja', 0.4),
 ('N', 'Y', 'Ramírez', 'Y todos esos nombres tienen algo en común: su primera noche… la hicieron con Ramírez.', 'silueta', 0.45),
 ('N', 'Ramírez', 'cuenta', 'Ramírez enciende un cigarro y por fin te lo cuenta:', 'silueta', 0.3),
 ('R', 'r3', None, '«Cada noche alguien arma la vitrina. Necesita trece maniquíes. Y los maniquíes… somos nosotros.»', 'vitrina', 0.35),
 ('R', 'r4a', None, '«Le decimos el Encargado. Si te pone etiqueta, a esa hora te quedas quieto. Para siempre.»', 'encargado', 0.35),
 ('R', 'r4b', None, '«Yo llevo treinta años esquivando la mía.»', 'cigarro', 0.3),
 ('N', 'son', '20', 'Son las tres y cuarenta. Te queda una hora con veinte.', 'hora', 0.4),
 ('N', 'te', 'compañero', 'Te vibra el celular. Tu hermana: «Estoy en la puerta de la zona de carga. Hay un señor muy alto en el estacionamiento. Me está mirando. ¿Es tu compañero?»', 'celular', 0.3),
 ('N', 'En', 'celular', 'En la cámara dos la ves. Está sola junto a la cortina metálica. Y entre los autos, algo alto avanza cada vez que ella mira el celular.', 'cam02', 0.35),
 ('N', '20', '12', 'Veinte metros. Ella mira el celular. Doce.', 'cam02', 0.3),
 ('R', 'r5', None, '«Regla tres. Si abres, entra ella… y entra lo que la sigue.»', 'boton', 0.4),
 ('N', 'tu', 'metros', 'Tu hermana golpea la cortina con la palma. Cinco metros.', 'golpe', 0.3),
 ('N', 'qué', 'haces', '¿Qué haces?', 'dilema', 0.45),
 ('N', 'A', 'metros', 'A: abres la cortina y rompes la regla tres. B: la dejas afuera y le dices que corra al auto… con eso a cinco metros.', 'dilema', 0.2),
 ('N', 'Elige', '5', 'Elige en los comentarios. La parte cuatro es el final… y no todos salen a las cinco.', 'cierre', 0.35),
]
after = find('Te', 'sótano', 0)[1]
t = 0.0; clips = []
for src, a, b, txt, shot, gap in L:
    t += gap
    if src == 'N':
        s, e, i, j = find(a, b, after); after = e; s = max(0, s - 0.06); e = e + 0.12
        words = [{'w': w['w'], 's': round(w['s'] - s + t, 3), 'e': round(w['e'] - s + t, 3)} for w in NARR[i:j + 1]]
        clips.append({'src': 'N', 'file': V + '2_narrador_b.mp3', 's': round(s, 3), 'e': round(e, 3), 't': round(t, 3), 'd': round(e - s, 3), 'text': txt, 'shot': shot, 'words': words})
    else:
        f = P + f'voz/{a}.wav'; d = dur(f); W = align_line(f)
        clips.append({'src': src, 'file': f, 's': 0.0, 'e': round(d, 3), 't': round(t, 3), 'd': round(d, 3), 'text': txt, 'shot': shot,
                      'words': [{'w': w['w'], 's': round(w['s'] + t, 3), 'e': round(w['e'] + t, 3)} for w in W]})
    t += clips[-1]['d']
OUTRO = 5.2                                     # animación final «VOTA EN LOS COMENTARIOS»
END = round(t + 0.25 + OUTRO, 2)
shots = []
for c in clips:
    if not shots or shots[-1]['params']['scene'] != c['shot']: shots.append({'id': f's{len(shots)+1:02d}', 'start': round(c['t'] - 0.1 if shots else 0, 3), 'params': {'scene': c['shot']}})
shots.append({'id': f's{len(shots)+1:02d}', 'start': round(t + 0.25, 3), 'params': {'scene': 'outro'}})
for i, s in enumerate(shots): s['end'] = shots[i + 1]['start'] if i + 1 < len(shots) else END
T = 'LA GUARDIA DE NOCHE · Parte 3'
json.dump({'end': END, 'outro': round(t + 0.25, 3), 'clips': clips}, open(P + 'edl.json', 'w'), ensure_ascii=False, indent=1)
open(P + 'scenes/_edl.js', 'w').write('// generado por edl.py — no editar a mano\nexport const EDL = ' + json.dumps({'end': END, 'outro': round(t + 0.25, 3), 'clips': [{k: c[k] for k in ('t', 'd', 'text', 'shot', 'src', 'words')} for c in clips]}, ensure_ascii=False) + ';\n')
json.dump({'title': T, 'duration': END, 'shots': shots}, open(P + 'story/shots.json', 'w'), ensure_ascii=False, indent=1)
json.dump({'title': T, 'aspect': '9:16', 'resolution': '1080p', 'fps': 30, 'style': 'toon', 'duration': END, 'captions': False, 'bars': 'none', 'fadeIn': 0, 'fadeOut': 0.3}, open(P + 'config.json', 'w'), indent=1)
for i, c in enumerate(clips): print(f"{i:2d} {c['src']} {c['t']:6.2f} +{c['d']:5.2f} {c['shot']:10s} {c['text'][:60]}")
print('TOTAL', END)
