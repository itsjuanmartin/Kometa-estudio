import sys, json
from faster_whisper import WhisperModel
m = WhisperModel(sys.argv[2] if len(sys.argv) > 2 else 'small', device='cpu', compute_type='int8', cpu_threads=4)
for v in sys.argv[1].split(','):
    import scipy.io.wavfile as wf; sr, x = wf.read(f'voz/{v}_16k.wav'); x = x.astype('float32') / 32768
    seg, info = m.transcribe(x, language='es', word_timestamps=True, beam_size=5, vad_filter=False)
    W = [{'w': w.word.strip(), 'a': round(w.start, 3), 'b': round(w.end, 3)} for s in seg for w in s.words]
    json.dump(W, open(f'voz/{v}_words.json', 'w'), ensure_ascii=False); print(v, len(W), flush=True)
