# Sonido de LA GUARDIA DE NOCHE · Parte 2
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

E = json.load(open('projects/guardia-p2/edl.json')); CL = E['clips']; D = E['end']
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
    if c['src'] == 'C': g += 0.5; x = np.tanh(bp(x, 320, 3300) * 3.0) / 3.0 + noise(len(x), 9, 'white') * 0.004   # filtro de radio
    x = fade(x * 10 ** (g / 20), 0.012, 0.04); add(x, c['t'], 0, voice)
voice = np.tanh(voice * 1.25) / 1.25                                               # limitador suave
# envolvente de voz (para el ducking de la música)
fr = secs(0.05); venv = np.repeat([np.sqrt(np.mean(voice[i:i+fr] ** 2)) for i in range(0, n, fr)], fr)[:n]
venv = smooth((venv > 10 ** (-45 / 20)), 0.35)
mix += stereo(voice) * 1.0

# ---------- música de suspense (entra cuando acaba la canción del centro comercial) ----------
mus = load('assets/music/terror/Gloom_Horizon.mp3', 20, D + 1, 2)[:n]; mus /= np.sqrt(np.mean(mus ** 2)) + 1e-9; mus *= 10 ** (-19 / 20)
env = np.ones(n, np.float32); OUT = E['outro']
for a, b, l in [(0, CL[1]['t'] - 0.3, 0.0),                                           # la canción ocupa el arranque
                (CL[11]['t'] + CL[11]['d'] - 1.0, CL[11]['t'] + CL[11]['d'] + 0.35, 0.1),   # hueco tras «1994»
                (CL[15]['t'] - 0.4, CL[15]['t'] + 0.1, 0.2),
                (OUT - 0.2, OUT + 0.5, 0.0)]:                                          # parón antes de la animación final
    env[secs(a):secs(b)] = l
env = smooth(env, 0.25)
duck = 1 - 0.55 * np.clip(venv, 0, 1)
add(mus * (env * duck)[:, None], 0, -9)

# ---------- «música ambiental» del centro comercial: sigue sonando desde la Parte 1 y termina ----------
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

mz = muzak(8.0)[secs(3.0):]; endm = secs(CL[1]['t'] - 0.05); mz = mz[:endm]
mz[-secs(0.6):] *= np.linspace(1, 0, secs(0.6))[:, None] ** 2
mz *= (1 - 0.5 * np.clip(venv[:len(mz)], 0, 1))[:, None]
add(mz / (np.abs(mz).max() + 1e-9), 0, -14)

# ---------- ambiente ----------
add(S.roomtone(D, seed=5), 0, -34); add(S.hum(D), 0, -38)

# ---------- efectos ----------
add(TR.heartbeat(4.0, 60, 80), 0.3, -14)                                                       # la respiración en la nuca
add(TR.reverse_swell(0.6), 2.4, -18)                                                           # el auto en la CAM 02 (detalle escondido)
add(TR.tape_stop(0.5, 300), CL[1]['t'] - 0.35, -12)                                            # se acaba la canción
add(S.whoosh(0.5, pitch=0.8), CL[1]['t'] + 0.05, -12)
for i in range(9): add(S.tick(0.06, pitch=1.6 + i * 0.05), CL[1]['t'] + 0.4 + i * 0.32, -20)   # puntadas
add(TR.boom(1.4, 1.0), wt(2, 'reservado') - 0.02, -8); add(TR.sub808(0.9, 1.0), wt(2, '5'), -9)
add(TR.braam(2.4, 0.9), CL[3]['t'] + 0.1, -10)
for i in range(int(CL[4]['t'] - CL[3]['t'])): add(S.tick(0.08, pitch=1.0), CL[3]['t'] + 0.3 + i, -17)  # el reloj LED
add(S.tick(0.08, pitch=0.7), wt(4, 'linterna'), -8)
for i in range(8): add(S.footstep(0.25, seed=i + 3), CL[4]['t'] + 0.9 + i * 0.36, -17)        # subes la escalera parada
add(TR.whoosh_up(0.5), CL[5]['t'] - 0.25, -12); add(TR.boom(1.6, 0.9), CL[5]['t'] + 0.05, -8)
add(S.stinger(2.5, seed=21), wt(5, 'centro'), -12)
add(TR.sub808(0.9, 1.0), wt(6, 'ramirez'), -10)
for i in range(int((CL[8]['t'] - wt(6, 'reloj')) / 0.5)): add(S.tick(0.05, pitch=1.4 if i % 2 else 1.1), wt(6, 'reloj') + i * 0.5, -18)  # segundero
add(TR.boom(1.2, 1.2), wt(7, 'reservado'), -10)
# radio
add(S.radio(1.0, seed=7), CL[8]['t'] + 0.2, -10); add(S.blip(0.12, pitch=1.6), CL[9]['t'] - 0.15, -12); add(S.blip(0.12, pitch=1.2), CL[9]['t'] + CL[9]['d'] + 0.05, -14)
add(S.blip(0.12, pitch=1.6), CL[11]['t'] - 0.15, -12); add(S.blip(0.12, pitch=1.2), CL[11]['t'] + CL[11]['d'] + 0.05, -14)
add(TR.reverse_swell(0.8), CL[11]['t'] - 0.6, -10); add(TR.boom(1.8, 0.85), CL[11]['t'] + 0.05, -6)      # periódico
add(TR.braam(3.0, 0.85), CL[11]['t'] + CL[11]['d'] - 1.0, -7)                                             # «1994»
add(TR.glitch_stutter(0.4, 4), CL[12]['t'] - 0.1, -12); add(S.stinger(2.5, seed=12), CL[12]['t'] + 0.4, -13)
add(S.hit(0.4, seed=3, pitch=0.6), CL[14]['t'] + 0.1, -14)
# escalera eléctrica que se enciende sola: golpe + motor
ec = wt(15, 'enciende'); add(TR.glitch_stutter(0.3, 6), ec - 0.1, -11); add(S.hit(0.5, seed=11, pitch=0.4), ec, -8)
tt = t_axis(secs(D - ec)); mot = (np.sin(2 * np.pi * 50 * tt) * 0.5 + np.sin(2 * np.pi * 100 * tt) * 0.3 + lp(noise(len(tt), 77, 'white'), 600) * 0.6) * np.clip(tt / 0.8, 0, 1)
mot *= (1 + 0.2 * np.sin(2 * np.pi * 7.5 * tt)); mot[secs(E['outro'] - ec):] = 0
add(stereo(mot.astype(np.float32)), ec, -27)
add(TR.heartbeat(4.0, 80, 120), wt(15, 'alto'), -10)
add(TR.whoosh_up(0.5), CL[16]['t'] + 1.5, -12)
add(TR.vibrate(0.9), CL[17]['t'] + 0.05, -6); add(TR.wa_pop(), wt(17, 'estoy'), -10); add(TR.wa_pop(), wt(17, 'contestabas'), -10); add(TR.wa_pop(), wt(17, 'voy'), -10)
add(TR.boom(1.6, 1.0), CL[18]['t'], -6); add(TR.tick_tock(8.0, 2.0), CL[19]['t'], -15); add(TR.whoosh_up(0.5), CL[19]['t'] - 0.1, -10)
add(S.stinger(3.0, seed=30), CL[20]['t'] + 0.3, -13)
# animación final: corte con cinta, golpe al caer la etiqueta, sello, pops en A/B
add(TR.tape_stop(0.6, 400), OUT - 0.4, -9); add(TR.boom(1.8, 0.9), OUT + 0.55, -5)
add(S.hit(0.4, seed=5, pitch=1.2), OUT + 1.25, -9); add(TR.whoosh_up(0.5), OUT + 1.45, -11)
add(TR.wa_pop(), OUT + 2.1, -10); add(TR.wa_pop(), OUT + 2.35, -10); add(TR.reverse_swell(0.8), OUT + 2.0, -18)

mix = fade(mix, 0.0, 0.45); mix = mix / (np.abs(mix).max() + 1e-9) * 0.89
write_wav(sys.argv[1], mix)
