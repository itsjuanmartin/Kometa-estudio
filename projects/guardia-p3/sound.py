# Sonido de LA GUARDIA DE NOCHE · Parte 3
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

E = json.load(open('projects/guardia-p3/edl.json')); CL = E['clips']; D = E['end']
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

# ---------- música de suspense ----------
mus = load('assets/music/terror/Gloom_Horizon.mp3', 26, None, 2); mus = np.concatenate([mus, mus[::-1] * 0 + mus])[:n] if len(mus) < n else mus[:n]; mus = mus[:n] if len(mus) >= n else np.pad(mus, ((0, n - len(mus)), (0, 0))); mus /= np.sqrt(np.mean(mus ** 2)) + 1e-9; mus *= 10 ** (-19 / 20)
env = np.ones(n, np.float32); OUT = E['outro']; DOOR = wt(0, 'misma') - 0.15
for a, b, l in [(wt(3, 'nombre') - 0.6, wt(3, 'nombre'), 0.15),                       # hueco antes de «tu nombre»
                (CL[6]['t'] - 0.4, CL[8]['t'] + CL[8]['d'], 0.55),                     # Ramírez habla: música más baja
                (CL[14]['t'] - 0.35, CL[14]['t'] + 0.1, 0.1),                          # silencio antes de los golpes
                (OUT - 0.2, OUT + 0.5, 0.0)]:
    env[secs(a):secs(b)] = l
env = smooth(env, 0.2)
duck = 1 - 0.55 * np.clip(venv, 0, 1)
add(mus * (env * duck)[:, None], 0, -9)

# ---------- ambiente ----------
add(S.roomtone(D, seed=8), 0, -33); add(S.hum(D), 0, -37)
tt = t_axis(secs(CL[11]['t'] - 0.2)); 
ext = lp(noise(secs(D - CL[11]['t'] + 0.2), 31, 'pink'), 900)                           # exterior: viento suave en el estacionamiento
add(stereo(ext.astype(np.float32)) * 0.6, CL[11]['t'] - 0.2, -30)

# ---------- efectos ----------
add(TR.boom(1.8, 0.85), 0.02, -5); add(TR.whoosh_up(0.4), 0.35, -14); add(S.hit(0.5, seed=21, pitch=0.8), 0.75, -7); add(TR.sub808(0.8, 1.0), 0.75, -10); add(TR.whoosh_up(0.35), 1.55, -15);   # «GANÓ LA B» add(TR.heartbeat(DOOR, 90, 130), 0.1, -13)
for i in range(int(DOOR / 0.3)): add(S.footstep(0.2, seed=i), 0.15 + i * 0.3, -13)                          # corres
add(TR.glitch_stutter(0.25, 3), DOOR - 0.05, -12); add(S.hit(0.6, seed=7, pitch=0.35), DOOR + 0.25, -9)     # la puerta de la bodega
add(lp(noise(secs(1.0), 61, 'white'), 1800) * np.exp(-t_axis(secs(1.0)) * 3) * 0.4, DOOR + 0.3, -16)        # bisagra
add(TR.reverse_swell(0.7), DOOR + 0.9, -16)                                                                  # detalle escondido (caja DEVUELTO)
for w in ('97', '2008', '2019'): add(TR.sub808(0.8, 1.0), wt(1, w), -12); add(S.tick(0.08, pitch=1.3), wt(1, w) - 0.05, -14)
add(lp(noise(secs(0.6), 71, 'white'), 3000) * np.exp(-t_axis(secs(0.6)) * 5) * 0.6, wt(2, 'Abres'), -12)    # cartón
add(TR.whoosh_up(0.5), wt(2, 'bendido') - 0.45, -12); add(TR.boom(1.4, 1.0), wt(2, 'bendido') - 0.05, -7)
add(TR.reverse_swell(0.6), wt(3, 'nombre') - 0.6, -8); add(TR.braam(2.6, 0.85), wt(3, 'nombre'), -7); add(TR.sub808(0.9, 1.0), wt(3, 'hoy'), -10)
add(TR.heartbeat(4.0, 70, 100), CL[4]['t'] + 0.3, -12); add(S.stinger(2.6, seed=41), wt(4, 'Ramírez', 0) - 0.1, -9)
le = wt(5, 'enciende'); add(S.tick(0.06, pitch=2.2), le - 0.05, -10); add(bp(noise(secs(0.5), 81, 'white'), 800, 5000) * np.exp(-t_axis(secs(0.5)) * 6) * 0.5, le, -14)   # mechero
add(TR.sub808(0.9, 0.95), wt(6, 'trece'), -11); add(TR.glitch_stutter(0.3, 5), wt(6, 'nosotros') - 0.1, -11); add(TR.boom(1.6, 0.9), wt(6, 'nosotros'), -7)
add(TR.braam(3.0, 0.8), CL[7]['t'] - 0.1, -9); add(TR.glitch_stutter(0.25, 7), wt(7, 'quieto') - 0.05, -12)
add(TR.tick_tock(3.0, 2.0), CL[9]['t'], -14); add(TR.boom(1.4, 1.1), wt(9, 'queda'), -9)
add(TR.vibrate(0.9), CL[10]['t'] + 0.05, -6)
for w in ('Estoy', 'Hay', 'Me', 'es'): add(TR.wa_pop(), wt(10, w), -10)
add(TR.heartbeat(CL[13]['t'] - CL[11]['t'], 72, 125), CL[11]['t'] + 0.3, -10); add(S.blip(0.1, pitch=1.4), CL[11]['t'], -14)
for j in (wt(11, 'mira') + 0.2, wt(12, 'mira') + 0.1): add(TR.glitch_stutter(0.2, 9), j - 0.05, -14); add(S.footstep(0.3, seed=50), j, -12)
add(TR.sub808(0.9, 1.0), wt(12, '20'), -10); add(TR.boom(1.5, 1.0), wt(12, '12'), -7); add(TR.glitch_stutter(0.3, 4), wt(12, '12') - 0.08, -11)
add(S.stinger(3.0, seed=13), CL[13]['t'] + 0.2, -12); add(S.blip(0.15, pitch=0.8), wt(13, 'abres'), -12)
for h in (wt(14, 'golpea'), wt(14, 'cortina'), wt(14, 'palma'), wt(14, '5') + 0.3):                      # golpes en la cortina metálica
    add(S.hit(0.7, seed=int(h * 10) % 50, pitch=0.5), h, -5); add(bp(noise(secs(0.8), int(h * 7), 'white'), 300, 3000) * np.exp(-t_axis(secs(0.8)) * 5) * 0.5, h, -10)
add(TR.sub808(1.0, 0.9), wt(14, '5'), -8)
add(TR.boom(1.6, 1.0), CL[15]['t'], -6); add(TR.tick_tock(8.0, 2.0), CL[16]['t'], -15); add(TR.whoosh_up(0.5), CL[16]['t'] - 0.1, -10)
add(S.stinger(3.0, seed=30), CL[17]['t'] + 0.3, -12); add(TR.sub808(1.0, 0.9), CL[17]['t'] + 1.5, -10)
# animación final
add(TR.tape_stop(0.6, 400), OUT - 0.4, -9); add(TR.boom(1.8, 0.9), OUT + 0.55, -5)
add(S.hit(0.4, seed=5, pitch=1.2), OUT + 1.25, -9); add(TR.whoosh_up(0.5), OUT + 1.45, -11)
add(TR.wa_pop(), OUT + 2.1, -10); add(TR.wa_pop(), OUT + 2.35, -10); add(TR.reverse_swell(0.8), OUT + 2.0, -18)

mix = fade(mix, 0.0, 0.45); mix = mix / (np.abs(mix).max() + 1e-9) * 0.89
write_wav(sys.argv[1], mix)
