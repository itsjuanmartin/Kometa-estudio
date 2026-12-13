# Alinea un audio de voz palabra por palabra (faster-whisper) -> JSON [{w, s, e}]
# uso: python3 tools/align_words.py audio.mp3 salida.json [modelo]
import sys, json, subprocess, numpy as np
from faster_whisper import WhisperModel
src, out = sys.argv[1], sys.argv[2]; size = sys.argv[3] if len(sys.argv) > 3 else 'small'
m = WhisperModel(size, device='cpu', compute_type='int8')
pcm = np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',src,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout, np.float32)
segs, _ = m.transcribe(pcm, language='es', word_timestamps=True, vad_filter=False, beam_size=5)
words = [{'w': w.word.strip(), 's': round(w.start, 3), 'e': round(w.end, 3)} for s in segs for w in s.words]
json.dump(words, open(out, 'w'), ensure_ascii=False, indent=0); print(len(words), 'palabras')
