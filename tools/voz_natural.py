# tools/voz_natural.py — voz natural gratis y local con Chatterbox Multilingual (ONNX, licencia MIT).
# Mucho más humana que Piper. Clona el timbre de un audio de referencia de 6–12 s.
# Modelo en assets/chatterbox/ (no va a git; se baja de huggingface.co/onnx-community/chatterbox-multilingual-ONNX).
# uso:  python3 tools/voz_natural.py "texto" salida.wav [--ref voz.wav] [--exag 0.5] [--lang es] [--seed 1]
import os, sys, json, subprocess, argparse, wave
import numpy as np, onnxruntime as ort
from tokenizers import Tokenizer

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'chatterbox')
SR = 24000; START, STOP = 6561, 6562; LAYERS, KVH, HD = 30, 16, 64
_S = {}

def _sess():
    if not _S:
        o = ort.SessionOptions(); o.intra_op_num_threads = os.cpu_count() or 4
        for k in ('speech_encoder', 'embed_tokens', 'language_model', 'conditional_decoder'):
            _S[k] = ort.InferenceSession(f'{D}/onnx/{k}.onnx', o, providers=['CPUExecutionProvider'])
        _S['tok'] = Tokenizer.from_file(f'{D}/tokenizer.json')
    return _S

def load(path):
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', path, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()

_refcache = {}
def synth(text, ref=None, exag=0.5, lang='es', temp=0.75, top_p=0.9, rep=1.25, seed=1, max_tokens=700):
    S = _sess(); ref = ref or f'{D}/default_voice.wav'; rng = np.random.default_rng(seed)
    if ref not in _refcache: _refcache[ref] = S['speech_encoder'].run(None, {'audio_values': load(ref)[None, :]})
    cond, prompt_tok, xvec, feat = _refcache[ref]
    ids = np.array([S['tok'].encode(f'[{lang}]{text}').ids], np.int64)
    pos = np.where(ids >= START, 0, np.arange(ids.shape[1])[None, :] - 1).astype(np.int64)
    feed = {'input_ids': ids, 'position_ids': pos, 'exaggeration': np.array([exag], np.float32)}
    gen = [START]; pkv = None; mask = None
    for i in range(max_tokens):
        emb = S['embed_tokens'].run(None, feed)[0]
        if i == 0:
            emb = np.concatenate((cond, emb), 1)
            pkv = {f'past_key_values.{l}.{kv}': np.zeros([1, KVH, 0, HD], np.float32) for l in range(LAYERS) for kv in ('key', 'value')}
            mask = np.ones((1, emb.shape[1]), np.int64)
        logits, *pres = S['language_model'].run(None, dict(inputs_embeds=emb, attention_mask=mask, **pkv))
        lg = logits[0, -1].astype(np.float64)
        prev = np.unique(gen); sc = lg[prev]; lg[prev] = np.where(sc < 0, sc * rep, sc / rep)   # penaliza repetir
        if temp <= 0: nxt = int(np.argmax(lg))
        else:
            p = np.exp((lg - lg.max()) / temp); p /= p.sum(); o = np.argsort(-p); c = np.cumsum(p[o]); keep = o[:max(1, int(np.searchsorted(c, top_p)) + 1)]
            q = p[keep] / p[keep].sum(); nxt = int(rng.choice(keep, p=q))
        gen.append(nxt)
        if nxt == STOP: break
        feed['input_ids'] = np.array([[nxt]], np.int64); feed['position_ids'] = np.array([[i + 1]], np.int64)
        mask = np.concatenate([mask, np.ones((1, 1), np.int64)], 1)
        for j, k in enumerate(pkv): pkv[k] = pres[j]
    toks = np.array([gen[1:-1] if gen[-1] == STOP else gen[1:]], np.int64)
    toks = toks[toks < START][None, :]
    wav = S['conditional_decoder'].run(None, {'speech_tokens': np.concatenate([prompt_tok, toks], 1), 'speaker_embeddings': xvec, 'speaker_features': feat})[0]
    return np.squeeze(wav).astype(np.float32), gen[-1] == STOP

def save(path, wav, sr=SR):
    w = np.clip(wav, -1, 1); w = (w * 32767).astype('<i2')
    with wave.open(path, 'wb') as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(sr); f.writeframes(w.tobytes())

if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('text'); a.add_argument('out'); a.add_argument('--ref'); a.add_argument('--exag', type=float, default=0.5)
    a.add_argument('--lang', default='es'); a.add_argument('--seed', type=int, default=1); a.add_argument('--temp', type=float, default=0.75); r = a.parse_args()
    w, ok = synth(r.text, r.ref, r.exag, r.lang, r.temp, seed=r.seed); save(r.out, w); print(r.out, f'{len(w)/SR:.2f}s', 'ok' if ok else 'SIN STOP')
