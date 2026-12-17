# Línea de tiempo de LA GUARDIA DE NOCHE · Parte 4 · FINAL (gana la B: la dejas afuera).
# Narrador: grabación de ElevenLabs 2_narrador_b.mp3. Central y Ramírez: frases sueltas con voz natural (voz/c*.wav, r*.wav).
# Genera: edl.json (sonido) · scenes/_edl.js (imagen) · story/shots.json · config.json
import json, re, os, unicodedata, subprocess, numpy as np
P = 'projects/guardia-p4/'; V = 'projects/guardia/voz/'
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
 ('N', 'La', 'vacío', 'La dejaste afuera. Y en la cámara dos, el auto de tu hermana se quedó con las luces encendidas… y vacío.', 'vacio', 0.1),
 ('N', '4', 'maniquíes', 'Cuatro y media. La encuentras en el segundo piso, dentro del círculo de maniquíes.', 'circulo', 0.45),
 ('N', 'En', '5', 'En el abrigo trae una etiqueta como la tuya. «Reservado. Las cinco.»', 'etiqueta', 0.35),
 ('N', 'Ramírez', 'baja', 'Ramírez se acerca y te dice en voz baja:', 'acerca', 0.4),
 ('R', 'r6', None, '«Las etiquetas se pueden cambiar de lugar. A quien se la pongas… se queda por ti.»', 'acerca', 0.3),
 ('N', '10', 'ambiental', 'Diez para las cinco. Y vuelve a sonar la música ambiental.', 'musica', 0.45),
 ('N', 'Regla', 'muevas', 'Regla dos: no te muevas.', 'musica', 0.3),
 ('N', 'Pero', 'acercándose', 'Pero él no se queda quieto. Va de maniquí en maniquí… acercándose.', 'avanza', 0.35),
 ('N', 'Miras', 'Ramírez', 'Miras a tu hermana. Miras su etiqueta. Miras a Ramírez.', 'miras', 0.35),
 ('N', 'Ramírez', 'gorra', 'Ramírez se quita la gorra:', 'gorra', 0.4),
 ('R', 'r7a', None, '«Denme las suyas.»', 'gorra', 0.3),
 ('R', 'r7b', None, '«Llevo treinta años esquivando la mía… y ya me cansé.»', 'gorra', 0.3),
 ('N', 'te', 'pecho', 'Te arranca tu etiqueta. Le arranca la suya a tu hermana. Y se las pega en el pecho.', 'pecho', 0.35),
 ('N', 'Un', 'vitrina', 'Un minuto para las cinco. El Encargado se detiene frente a él. Le acomoda los brazos. Le gira la cabeza hacia la vitrina…', 'acomoda', 0.4),
 ('N', 'Y', 'quieto', 'Y a las cinco en punto, Ramírez se queda quieto.', 'cinco', 0.5),
 ('N', 'Sube', 'atrás', 'Suben las cortinas. Entra el personal de limpieza. Tu hermana y tú salen sin mirar atrás.', 'amanece', 0.6),
 ('N', 'Un', 'nuevo', 'Un año después, el guardia veterano eres tú. Esta noche empieza un muchacho nuevo.', 'anio', 0.5),
 ('N', 'le', 'yo', 'Le pasas un café y sonríes: «Tú cumple las reglas y vas a llegar a jubilarte… como yo.»', 'cafe', 0.35),
 ('N', 'Y', 'saluda', 'Y en la vitrina de la entrada, un maniquí con uniforme de guardia… te saluda.', 'saluda', 0.45),
 ('N', 'te', 'mañana', '¿Te lo esperabas? Cuéntame qué habrías hecho tú. Y sígueme: la próxima historia empieza mañana.', 'fin', 0.9),
]
after = 87.5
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
OUTRO = 1.8                                     # cola de la animación final (empieza con la última frase)
END = round(t + 0.25 + OUTRO, 2)
shots = []
for c in clips:
    if not shots or shots[-1]['params']['scene'] != c['shot']: shots.append({'id': f's{len(shots)+1:02d}', 'start': round(c['t'] - 0.1 if shots else 0, 3), 'params': {'scene': c['shot']}})
for i, s in enumerate(shots): s['end'] = shots[i + 1]['start'] if i + 1 < len(shots) else END
T = 'LA GUARDIA DE NOCHE · Parte 4'
json.dump({'end': END, 'outro': round(t + 0.25, 3), 'clips': clips}, open(P + 'edl.json', 'w'), ensure_ascii=False, indent=1)
open(P + 'scenes/_edl.js', 'w').write('// generado por edl.py — no editar a mano\nexport const EDL = ' + json.dumps({'end': END, 'outro': round(t + 0.25, 3), 'clips': [{k: c[k] for k in ('t', 'd', 'text', 'shot', 'src', 'words')} for c in clips]}, ensure_ascii=False) + ';\n')
json.dump({'title': T, 'duration': END, 'shots': shots}, open(P + 'story/shots.json', 'w'), ensure_ascii=False, indent=1)
json.dump({'title': T, 'aspect': '9:16', 'resolution': '1080p', 'fps': 30, 'style': 'toon', 'duration': END, 'captions': False, 'bars': 'none', 'fadeIn': 0, 'fadeOut': 0.3}, open(P + 'config.json', 'w'), indent=1)
for i, c in enumerate(clips): print(f"{i:2d} {c['src']} {c['t']:6.2f} +{c['d']:5.2f} {c['shot']:10s} {c['text'][:60]}")
print('TOTAL', END)
