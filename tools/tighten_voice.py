#!/usr/bin/env python3
"""Tighten a voiceover for faster pacing: shorten long pauses, then speed up (pitch kept, ffmpeg atempo).
Remaps timeline/words.json and sentences.json so lip-sync, captions and shot timing stay aligned.

  python3 tools/tighten_voice.py --src projects/A --dst projects/B [--gap 0.12] [--sgap 0.22] [--speed 1.08] [--to 73.2]
--to: only keep the voice up to this source time (for a pilot cut).
"""
import argparse, json, os, subprocess, numpy as np, wave

SR = 48000

def load(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--src', required=True); ap.add_argument('--dst', required=True)
    ap.add_argument('--gap', type=float, default=0.12); ap.add_argument('--sgap', type=float, default=0.22)
    ap.add_argument('--speed', type=float, default=1.08); ap.add_argument('--to', type=float, default=None)
    ap.add_argument('--by-words', action='store_true', help='old mode: cut gaps between word timestamps (can clip speech if alignment is off)')
    a = ap.parse_args()
    words = json.load(open(f'{a.src}/timeline/words.json')); words = words.get('words', words) if isinstance(words, dict) else words
    sents = json.load(open(f'{a.src}/timeline/sentences.json'))
    y = load(f'{a.src}/input/voiceover.mp3')
    if a.to: words = [w for w in words if w['start'] < a.to]; sents = [s for s in sents if s['start'] < a.to]
    send = {round(s['end'], 2) for s in sents}
    # keep-segments: [start,end) of the source; every gap longer than target is cut in its middle
    segs, cur = [], 0.0
    if not a.by_words:   # cut only where the audio itself is silent (20 ms frames)
        fr = int(0.02 * SR); n = len(y) // fr; r = np.sqrt((y[:n * fr].reshape(n, fr) ** 2).mean(1))
        thr = 0.10 * np.percentile(r, 95); quiet = r < thr; lim = (a.to or len(y) / SR)
        i = 0
        while i < n:
            if not quiet[i]: i += 1; continue
            j = i
            while j < n and quiet[j]: j += 1
            t0, t1 = i * fr / SR, j * fr / SR; L = t1 - t0
            if 0 < t0 and t1 < lim:
                tgt = a.sgap if L >= 0.30 else a.gap
                if L > tgt + 0.04: segs.append((cur, t0 + tgt / 2)); cur = t1 - tgt / 2
            i = j
        words_iter = []
    else:
        words_iter = range(len(words) - 1)
    for i in words_iter:
        e, s2 = words[i]['end'], words[i + 1]['start']; g = s2 - e
        tgt = a.sgap if round(e, 2) in send or words[i]['word' if 'word' in words[i] else 'text'][-1:] in '.?!…,:' else a.gap
        if g > tgt + 0.02:
            segs.append((cur, e + tgt / 2)); cur = s2 - tgt / 2
    end = (a.to if a.to else len(y) / SR); end = min(end, words[-1]['end'] + 0.4)
    segs.append((cur, end))
    # build audio with 8 ms crossfades, and a source->tightened time map
    fade = int(0.008 * SR); out = []; tmap = []; pos = 0.0
    for s, e in segs:
        c = y[int(s * SR):int(e * SR)].copy()
        if len(c) > 2 * fade: c[:fade] *= np.linspace(0, 1, fade); c[-fade:] *= np.linspace(1, 0, fade)
        out.append(c); tmap.append((s, e, pos)); pos += len(c) / SR
    z = np.concatenate(out)
    def remap(t):
        for s, e, p in tmap:
            if t <= e: return (p + max(0, t - s)) / a.speed
        s, e, p = tmap[-1]; return (p + e - s) / a.speed
    os.makedirs(f'{a.dst}/input', exist_ok=True); os.makedirs(f'{a.dst}/timeline', exist_ok=True)
    tmp = f'{a.dst}/input/_tight.wav'
    with wave.open(tmp, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(z, -1, 1) * 32767).astype(np.int16).tobytes())
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-af', f'atempo={a.speed}', '-c:a', 'libmp3lame', '-b:a', '192k', f'{a.dst}/input/voiceover.mp3'], check=True); os.remove(tmp)
    nw = [dict(w, start=round(remap(w['start']), 3), end=round(remap(w['end']), 3)) for w in words]
    ns = [dict(s, start=round(remap(s['start']), 3), end=round(remap(s['end']), 3)) for s in sents]
    json.dump(nw, open(f'{a.dst}/timeline/words.json', 'w'), ensure_ascii=False)
    json.dump(ns, open(f'{a.dst}/timeline/sentences.json', 'w'), ensure_ascii=False, indent=0)
    json.dump({'speed': a.speed, 'tmap': tmap}, open(f'{a.dst}/timeline/tmap.json', 'w'))
    dur = len(z) / SR / a.speed
    print(f'{len(words)} words, {len(segs)} segments: {end:.1f}s -> {dur:.2f}s ({len(words) / dur * 60:.0f} wpm)')

if __name__ == '__main__':
    main()
