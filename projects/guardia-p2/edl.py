# Línea de tiempo de LA GUARDIA DE NOCHE · Parte 2 (gana la B: te quedas quieto).
# Narrador: grabación de ElevenLabs 1_narrador_a.mp3 (ya alineada). Central y Ramírez: frases sueltas con voz natural (voz/c*.wav, r*.wav).
# Genera: edl.json (sonido) · scenes/_edl.js (imagen) · story/shots.json · config.json
import json, re, os, unicodedata, subprocess, numpy as np
P = 'projects/guardia-p2/'; V = 'projects/guardia/voz/'
NARR = json.load(open(V + 'align/1_narrador_a.json'))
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
 ('N', 'Te', 'nuca', 'Te quedaste quieto. Tres minutos sintiendo una respiración fría en la nuca.', 'quieto', 0.1),
 ('N', 'Cuando', 'uniforme', 'Cuando termina la canción, sientes algo en el hombro. Una etiqueta de precio, cosida a tu uniforme.', 'hombro', 0.35),
 ('N', 'Dice', '5', 'Dice «Reservado». Y abajo, una hora: las cinco.', 'hombro', 0.2),
 ('N', 'son', 'minutos', 'Son las dos y cuarto. Te quedan dos horas con cuarenta y cinco minutos.', 'reloj', 0.35),
 ('N', 'Tomas', '7', 'Tomas la linterna y subes al segundo piso. A la cámara siete.', 'escalera', 0.3),
 ('N', 'Los', 'uniforme', 'Los catorce maniquíes están ahí, en círculo, mirando hacia adentro. En el centro, el del uniforme.', 'circulo', 0.35),
 ('N', 'En', 'funcionando', 'En la placa dice «Ramírez». Y en la muñeca trae su reloj… todavía funcionando.', 'placa', 0.3),
 ('N', 'Tiene', 'punto', 'Tiene una etiqueta como la tuya. «Reservado. Una en punto.»', 'etiqueta', 0.25),
 ('N', 'Entonces', 'radio', 'Entonces, el radio:', 'radio', 0.4),
 ('C', 'c1', None, '«Central a Galerías Aurora. ¿Cuántos guardias tienen esta noche?»', 'radio', 0.3),
 ('N', 'Dos', 'yo', '«Dos. Ramírez y yo.»', 'radio', 0.35),
 ('C', 'c2', None, '«Muchacho… Ramírez desapareció en este edificio en mil novecientos noventa y cuatro.»', 'periodico', 1.1),
 ('N', 'Y', 'llama', 'Y desde la escalera, alguien te llama:', 'llama', 0.45),
 ('R', 'r1', None, '«¡Muchacho! ¿Qué haces aquí arriba? Te dije que no te movieras.»', 'llama', 0.2),
 ('N', 'Es', 'etiqueta', 'Es Ramírez. Con su café. Sin etiqueta.', 'llama', 0.3),
 ('N', 'Detrás', 'bajar', 'Detrás de él, la escalera eléctrica se enciende sola. Y algo muy alto empieza a bajar.', 'baja', 0.35),
 ('R', 'r2', None, '«Sé cómo salir antes de las cinco. Pero tienes que venir conmigo. Ya.»', 'brazo', 0.25),
 ('N', 'Te', 'ti', 'Te vibra el celular. Tu hermana: «Estoy en el estacionamiento. No contestabas. Voy por ti.»', 'celular', 0.3),
 ('N', 'Qué', 'haces', '¿Qué haces?', 'dilema', 0.35),
 ('N', 'Ah', 'hermana', 'A: te vas con Ramírez, aunque Central dice que lleva treinta años desaparecido. B: te sueltas y corres a la entrada, a avisarle a tu hermana.', 'dilema', 0.2),
 ('N', 'Elige', 'venir', 'Elige en los comentarios. En la parte tres descubres qué hay en la bodega… y por qué tu hermana no debió venir.', 'cierre', 0.3),
]
# el narrador de la Parte 2 empieza después de «…qué le pasó de verdad a Ramírez» y de la opción A («…todavía caliente»)
after = find('Te', 'caliente', 0)[1]
t = 0.0; clips = []
for src, a, b, txt, shot, gap in L:
    t += gap
    if src == 'N':
        s, e, i, j = find(a, b, after); after = e; s = max(0, s - 0.06); e = e + 0.12
        words = [{'w': w['w'], 's': round(w['s'] - s + t, 3), 'e': round(w['e'] - s + t, 3)} for w in NARR[i:j + 1]]
        clips.append({'src': 'N', 'file': V + '1_narrador_a.mp3', 's': round(s, 3), 'e': round(e, 3), 't': round(t, 3), 'd': round(e - s, 3), 'text': txt, 'shot': shot, 'words': words})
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
T = 'LA GUARDIA DE NOCHE · Parte 2'
json.dump({'end': END, 'outro': round(t + 0.25, 3), 'clips': clips}, open(P + 'edl.json', 'w'), ensure_ascii=False, indent=1)
open(P + 'scenes/_edl.js', 'w').write('// generado por edl.py — no editar a mano\nexport const EDL = ' + json.dumps({'end': END, 'outro': round(t + 0.25, 3), 'clips': [{k: c[k] for k in ('t', 'd', 'text', 'shot', 'src', 'words')} for c in clips]}, ensure_ascii=False) + ';\n')
json.dump({'title': T, 'duration': END, 'shots': shots}, open(P + 'story/shots.json', 'w'), ensure_ascii=False, indent=1)
json.dump({'title': T, 'aspect': '9:16', 'resolution': '1080p', 'fps': 30, 'style': 'toon', 'duration': END, 'captions': False, 'bars': 'none', 'fadeIn': 0, 'fadeOut': 0.3}, open(P + 'config.json', 'w'), indent=1)
for i, c in enumerate(clips): print(f"{i:2d} {c['src']} {c['t']:6.2f} +{c['d']:5.2f} {c['shot']:10s} {c['text'][:60]}")
print('TOTAL', END)
