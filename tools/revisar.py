# revisar.py — revisión en DOS PASADAS antes de entregar un video (método del tutorial, ver series/APRENDIZAJE.md §3.8).
#  1) IMAGEN: hoja de contacto cada N s (build/revision/imagen.png) + avisos de tramos negros o congelados.
#  2) AUDIO: ¿se entiende el guion? Whisper sobre la mezcla final vs. las palabras del EDL → % reconocido y la lista
#     de palabras perdidas con su segundo; volumen integrado (LUFS) y pico.
# uso: python3 tools/revisar.py entregas/VIDEO.mp4 --project projects/<p> [--cada 2]
import sys, json, re, subprocess, unicodedata, difflib, argparse, os
import numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('video'); ap.add_argument('--project'); ap.add_argument('--cada', type=float, default=2.0); a = ap.parse_args()
out = os.path.join(a.project or os.path.dirname(a.video), 'build', 'revision'); os.makedirs(out, exist_ok=True)
dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', a.video], capture_output=True, text=True).stdout)
print(f'== {a.video}  ({dur:.1f} s)')

# ---------- PASADA 1: IMAGEN ----------
n = int(dur // a.cada) + 1; cols = 6; rows = (n + cols - 1) // cols
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', a.video, '-vf', f"fps=1/{a.cada},scale=180:-1,drawtext=text='%{{pts\\:hms}}':x=4:y=4:fontsize=14:fontcolor=white:box=1:boxcolor=black@0.6,tile={cols}x{rows}", '-frames:v', '1', os.path.join(out, 'imagen.png')])
raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', a.video, '-vf', 'fps=10,scale=54:96,format=gray', '-f', 'rawvideo', '-'], capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, 96, 54).astype(np.float32)
luma = fr.mean((1, 2)); diff = np.r_[0, np.abs(np.diff(fr, axis=0)).mean((1, 2))]
def runs(mask, minlen):
    r, s = [], None
    for i, m in enumerate(list(mask) + [False]):
        if m and s is None: s = i
        if not m and s is not None:
            if i - s >= minlen: r.append((s / 10, i / 10))
            s = None
    return r
for s, e in runs(luma < 6, 8): print(f'  ⚠ IMAGEN negra {s:.1f}–{e:.1f} s')
for s, e in runs(diff < 0.15, 25): print(f'  ⚠ IMAGEN congelada {s:.1f}–{e:.1f} s (¿cámara quieta?)')
print(f'  hoja de contacto: {out}/imagen.png')

# ---------- PASADA 2: AUDIO ----------
st = subprocess.run(['ffmpeg', '-hide_banner', '-i', a.video, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
I = re.findall(r'I:\s+(-?[\d.]+) LUFS', st)[-1]; P = re.findall(r'Peak:\s+(-?[\d.]+) dBFS', st)[-1]
print(f'  volumen: {I} LUFS (objetivo −14), pico {P} dBFS (≤ −1)')
if a.project and os.path.exists(os.path.join(a.project, 'edl.json')):
    from faster_whisper import WhisperModel
    nz = lambda s: re.sub(r'[^a-z ]', '', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode()).split()
    pcm = np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', a.video, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
    seg, _ = WhisperModel('small', compute_type='int8').transcribe(pcm, language='es'); hyp = nz(' '.join(s.text for s in seg))
    ref, when = [], []
    for c in json.load(open(os.path.join(a.project, 'edl.json')))['clips']:
        for w in c['words']:
            for x in nz(w['w']): ref.append(x); when.append(w['s'])
    sm = difflib.SequenceMatcher(None, ref, hyp, autojunk=False); ok = sum(b.size for b in sm.get_matching_blocks())
    print(f'  guion entendible: {ok}/{len(ref)} palabras ({100 * ok / len(ref):.0f} %) — objetivo ≥ 95 %')
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op in ('delete', 'replace') and i2 > i1:
            lost = ' '.join(ref[i1:i2]); heard = ' '.join(hyp[j1:j2])
            if len(lost.replace(' ', '')) <= 2: continue                                                   # letras sueltas (a, b, y)
            if op == 'replace' and difflib.SequenceMatcher(None, lost, heard).ratio() > 0.7: continue   # solo ortografía
            print(f'  ⚠ AUDIO ~{when[i1]:.1f} s: «{lost}» no se entiende' + (f' (se oye «{heard}»)' if heard else ''))
