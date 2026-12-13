# Sonido de LA GUARDIA DE NOCHE · Parte 1
# Voces (narrador ElevenLabs + Central/Ramírez libres) cortadas según edl.json y niveladas frase a frase,
# música de suspense (Gloom Horizon, K. MacLeod CC BY) con ducking bajo la voz y huecos de silencio antes de los golpes,
# «música ambiental» del centro comercial sintetizada (alegre y desafinada) y efectos de tendencia (audio/trend.py).
# uso: python3 projects/guardia-p1/sound.py salida.wav
import sys, json, subprocess, unicodedata, re, numpy as np
sys.path.insert(0, 'audio')
from dsp import SR, secs, t_axis, noise, lp, hp, bp, stereo, reverb, fade, write_wav, sine, midi_hz
import sfx as S, trend as TR
from scipy.ndimage import uniform_filter1d
smooth = lambda x, w: uniform_filter1d(x.astype(np.float32), max(1, secs(w)), mode='nearest')

E = json.load(open('projects/guardia-p1/edl.json')); CL = E['clips']; D = E['end']
n = secs(D); mix = np.zeros((n, 2), np.float32); voice = np.zeros(n, np.float32)
def add(x, at, g, buf=None):
    buf = mix if buf is None else buf; x = x if (x.ndim == 2 or buf.ndim == 1) else stereo(x); i = secs(at)
    if i < 0: x = x[-i:]; i = 0
    m = min(len(x), len(buf) - i)
    if m > 0: buf[i:i+m] += x[:m] * 10 ** (g / 20)
def load(path, ss=None, dur=None, ch=1):
    a = ['ffmpeg', '-loglevel', 'error'] + (['-ss', str(ss)] if ss is not None else []) + (['-t', str(dur)] if dur else []) + ['-i', path, '-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-']
    x = np.frombuffer(subprocess.run(a, capture_output=True).stdout, np.float32).copy(); return x.reshape(-1, ch) if ch > 1 else x
norm = lambda s: re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode())
def wt(ci, word, nth=0):
    ws = [w for w in CL[ci]['words'] if norm(w['w']) == norm(word)]; return ws[min(nth, len(ws) - 1)]['s'] if ws else CL[ci]['t']

# ---------- voces: nivel igualado frase a frase (RMS de la parte hablada → −19 dBFS) ----------
TARGET = -19.0
for c in CL:
    x = load(c['file'], c['s'], c['d'])
    fr = secs(0.03); frames = [x[i:i+fr] for i in range(0, len(x) - fr, fr)]; act = [f for f in frames if np.sqrt(np.mean(f ** 2)) > 10 ** (-42 / 20)]
    r = np.sqrt(np.mean(np.concatenate(act) ** 2)) if act else 1e-3; g = TARGET - 20 * np.log10(r + 1e-9)
    if c['src'] == 'C': g += 0.5
    x = fade(x * 10 ** (g / 20), 0.012, 0.04); add(x, c['t'], 0, voice)
voice = np.tanh(voice * 1.25) / 1.25                                               # limitador suave
# envolvente de voz (para el ducking de la música)
fr = secs(0.05); venv = np.repeat([np.sqrt(np.mean(voice[i:i+fr] ** 2)) for i in range(0, n, fr)], fr)[:n]
venv = smooth((venv > 10 ** (-45 / 20)), 0.35)
mix += stereo(voice) * 1.0

# ---------- música de suspense ----------
mus = load('assets/music/terror/Gloom_Horizon.mp3', 0, D + 1, 2)[:n]; mus /= np.sqrt(np.mean(mus ** 2)) + 1e-9; mus *= 10 ** (-19 / 20)
env = np.ones(n, np.float32)
fz = wt(15, 'congela'); muz = wt(19, 'música')
for a, b, l in [(fz - 0.45, CL[16]['t'] + 0.05, 0.0),                                  # silencio: imagen congelada
                (wt(18, 'detrás') - 0.5, wt(18, 'detrás'), 0.15),                      # hueco antes de «y detrás»
                (muz - 0.6, D, 0.35)]:                                                 # cuando entra la música ambiental, la de suspense baja
    env[secs(a):secs(b)] = l
env = smooth(env, 0.15)
duck = 1 - 0.55 * np.clip(venv, 0, 1)                                                 # −7 dB bajo la voz
add(mus * (env * duck)[:, None], 0, -9)

# ---------- «música ambiental» del centro comercial (sintetizada: piano eléctrico + bajo, alegre y desafinada) ----------
def muzak(dur):
    m = secs(dur); out = np.zeros(m, np.float32); bpm = 104; beat = 60 / bpm
    prog = [(60, [0, 4, 7, 11]), (57, [0, 3, 7, 10]), (62, [0, 3, 7, 10]), (55, [0, 4, 7, 10])]   # Cmaj7 Am7 Dm7 G7
    mel = [76, 74, 72, 74, 76, 76, 76, None, 74, 74, 74, None, 76, 79, 79, None]
    t = 0.0; k = 0
    while t < dur:
        root, iv = prog[k % 4]
        for b in range(4):
            for j, s in enumerate(iv):
                f = midi_hz(root + s) * (1 + 0.004 * np.sin(t * 1.7)); nn = secs(beat * 0.9); tt = t_axis(nn)
                tone = (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt) * np.exp(-tt * 6)) * np.exp(-tt * 3.2) * (0.16 if b % 2 == 0 else 0.1)
                i = secs(t + b * beat + j * 0.012); mm = min(nn, m - i)
                if mm > 0: out[i:i+mm] += tone[:mm].astype(np.float32)
            bf = midi_hz(root - 24 + (0 if b % 2 == 0 else 7)); nn = secs(beat * 0.8); tt = t_axis(nn); i = secs(t + b * beat); mm = min(nn, m - i)
            if mm > 0: out[i:i+mm] += (np.sin(2 * np.pi * bf * tt) * np.exp(-tt * 4) * 0.35)[:mm].astype(np.float32)
            note = mel[(k * 4 + b) % len(mel)]
            if note:
                f = midi_hz(note) * (1 + 0.006 * np.sin(t * 5)); nn = secs(beat * 0.95); tt = t_axis(nn); i = secs(t + b * beat); mm = min(nn, m - i)
                if mm > 0: out[i:i+mm] += ((np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(2 * np.pi * 2 * f * tt)) * np.exp(-tt * 2.2) * 0.22)[:mm].astype(np.float32)
        t += 4 * beat; k += 1
    wow = 1 + 0.003 * np.sin(t_axis(m) * 2 * np.pi * 0.6)                           # cinta vieja: wow
    idx = np.clip(np.cumsum(wow) - wow[0], 0, m - 1).astype(int); out = out[idx]
    out = bp(out, 220, 3800); out = np.tanh(out * 1.6) / 1.6                          # altavoces del techo
    return reverb(stereo(out, width=0.4), size=2.8, wet=0.45)
mz = muzak(D - muz + 0.5); mzenv = 1 - 0.6 * np.clip(venv[secs(muz):secs(muz) + len(mz)], 0, 1)
mz = mz[:len(mzenv)] * mzenv[:, None]; rp = CL[-1]['t'] + CL[-1]['d'] + 0.2
cut = secs(rp - muz); mz[cut:] = 0                                                    # se corta en seco en el «¿lo has visto?»
add(mz / (np.abs(mz).max() + 1e-9), muz, -15)

# ---------- ambiente ----------
add(S.roomtone(D, seed=3), 0, -34); add(S.hum(D), 0, -38)

# ---------- efectos (en tendencia) ----------
add(TR.boom(1.8, 0.85), 0.02, -4); add(TR.reverse_swell(0.7), 3.15, -16)          # golpe de arranque · detalle escondido
# cortinas metálicas bajando en cadena
for i in range(8): add(lp(noise(secs(0.9), 40 + i, 'white'), 2500) * np.exp(-t_axis(secs(0.9)) * 2.5) * 0.5, CL[1]['t'] + 0.9 + i * 0.32, -14)
add(S.hit(0.5, seed=9, pitch=0.5), CL[2]['t'] + 2.2, -10)
# radio: estática + pitido de canal (antes y después de Central) + braam al decir «tres reglas»
add(S.radio(1.2, seed=5), CL[4]['t'] + 0.9, -10); add(S.blip(0.12, pitch=1.6), CL[5]['t'] - 0.15, -12); add(S.blip(0.12, pitch=1.2), CL[5]['t'] + CL[5]['d'] + 0.05, -14)
add(TR.braam(3.0, 0.9), wt(5, 'reglas') - 0.1, -6)
# cada regla: golpe + whoosh al fijarse
for k in (6, 7, 8): add(TR.whoosh_up(0.5), CL[k]['t'] - 0.2, -12); add(TR.boom(1.2, 1.3), CL[k]['t'] + 0.15, -10); add(S.blip(0.12, pitch=0.9), CL[k]['t'] + 2.6, -16)
# cuenta de maniquíes (regla 1): tic por número
t0, t1 = wt(6, 'cuenta'), CL[6]['words'][-1]['e']
for i in range(12): add(S.tick(0.1, pitch=1.2 + i * 0.03), t0 + (t1 - t0) * i / 11, -14)
# conteo 12 · 12 · 13: 808 + interferencia en los saltos de reloj
for w, nth in (('12', 0), ('12', 2), ('13', 0)): add(TR.sub808(0.9, 1.0), wt(11, w, nth), -12)
for w, nth in (('12', 1), ('una', 0)): add(TR.glitch_stutter(0.25, 5), wt(11, w, nth) - 0.1, -12)
add(TR.boom(1.5, 1.1), wt(11, '13'), -11)
add(S.whoosh(0.5, pitch=1.3), CL[12]['t'] + 0.05, -10); add(S.stinger(2.5, seed=4), CL[12]['t'] + 0.6, -14)          # zoom al que sobra
add(S.tick(0.08, pitch=0.7), wt(13, 'linterna'), -8)                                                                  # clic de la linterna
for i in range(7): add(S.footstep(0.25, seed=i), CL[15]['t'] + 0.15 + i * 0.36, -16)                                 # pasos en la cámara 7
add(TR.heartbeat(2.6, 70, 110), CL[15]['t'] + 0.8, -10)
add(TR.reverse_swell(0.9), fz - 0.9, -8); add(TR.tape_stop(0.6, 260), fz, -8)                                         # se congela → silencio
add(TR.glitch_stutter(0.5, 8), CL[16]['t'], -11); add(TR.boom(1.8, 0.8), CL[16]['t'] + 0.02, -9)                      # vuelve: catorce
add(TR.sub808(0.9, 0.95), wt(16, 'hay', 0) + 0.5, -11); add(S.stinger(3.0, seed=16), wt(16, 'uniforme'), -10)
add(TR.vibrate(0.9), CL[17]['t'] + 0.05, -6); add(TR.wa_pop(), CL[17]['t'] + 0.3, -9); add(TR.wa_pop(), wt(17, 'quién'), -9)   # celular
add(TR.heartbeat(10.5, 72, 135), CL[18]['t'] + 0.2, -8)                                                                          # la foto
add(TR.reverse_swell(0.6), wt(18, 'detrás') - 0.6, -8); add(TR.boom(1.6, 1.0), wt(18, 'detrás'), -5); add(TR.braam(2.5, 0.8), wt(18, 'precio'), -7)
add(TR.glitch_stutter(0.4, 2), muz - 0.35, -10)                                                                                    # entra la música ambiental
add(TR.tick_tock(6.0, 2.0), CL[21]['t'], -14); add(TR.whoosh_up(0.5), CL[21]['t'] + 0.1, -10)                                     # dilema
add(S.stinger(3.0, seed=7), CL[22]['t'] + 0.3, -12)                                                                                # el guante se acerca
add(TR.tape_stop(0.6, 400), rp, -8); add(TR.glitch_stutter(0.5, 11), rp, -8); add(TR.boom(1.8, 1.0), rp + 0.15, -4); add(TR.whoosh_up(0.6), rp + 1.8, -10); add(TR.wa_pop(), rp + 2.05, -10)

mix = fade(mix, 0.0, 0.4); mix = mix / (np.abs(mix).max() + 1e-9) * 0.89
write_wav(sys.argv[1], mix)
