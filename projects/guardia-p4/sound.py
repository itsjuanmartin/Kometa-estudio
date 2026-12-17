# Sonido de LA GUARDIA DE NOCHE · Parte 4 · FINAL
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

E = json.load(open('projects/guardia-p4/edl.json')); CL = E['clips']; D = E['end']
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

# ---------- música: suspense hasta las 05:00 (corte seco), piano al amanecer ----------
def track(path, ss, n0):
    m = load(path, ss, None, 2); m = np.tile(m, (int(np.ceil(n0 / max(1, len(m)))) + 1, 1))[:n0]; return m / (np.sqrt(np.mean(m ** 2)) + 1e-9) * 10 ** (-19 / 20)
FREEZE = wt(14, 'quieto'); DAWN = CL[15]['t'] - 0.4; OUT = E['outro']
mus = track('assets/music/terror/Spider_Eyes.mp3', 112, n); env = np.ones(n, np.float32)
for a, b, l in [(CL[4]['t'] - 0.3, CL[4]['t'] + CL[4]['d'], 0.5), (CL[5]['t'], CL[8]['t'], 0.45),          # Ramírez / la música ambiental manda
                (CL[10]['t'] - 0.3, CL[11]['t'] + CL[11]['d'], 0.5), (wt(14, 'punto') - 0.3, n / SR, 0.0)]:
    env[secs(a):secs(min(b, D))] = l
env = smooth(env, 0.15); duck = 1 - 0.55 * np.clip(venv, 0, 1); add(mus * (env * duck)[:, None], 0, -9)
pia = track('assets/music/terror/Unease_Piano.mp3', 0, secs(D - DAWN)); pe = np.clip(t_axis(len(pia)) / 1.5, 0, 1); pd = 1 - 0.5 * np.clip(venv[secs(DAWN):secs(DAWN) + len(pia)], 0, 1)
add(pia * (pe * pd[:len(pe)])[:, None], DAWN, -11)

# ---------- ambiente ----------
add(S.roomtone(D, seed=8), 0, -33); add(S.hum(D), 0, -37)
add(stereo(lp(noise(secs(CL[1]['t']), 31, 'pink'), 900).astype(np.float32)) * 0.6, 0, -28)                      # estacionamiento: viento
mz = muzak(CL[14]['t'] + 3 - CL[5]['t'] + 1); i0 = wt(5, 'música') - 0.2; mz = mz[:secs(FREEZE - i0)]; mz = fade(mz, 0.4, 0.02); add(mz, i0, -15)   # la música ambiental vuelve… y se corta a las 05:00

# ---------- efectos ----------
add(TR.boom(1.8, 0.85), 0.02, -5); add(TR.whoosh_up(0.4), 0.35, -14); add(S.hit(0.5, seed=21, pitch=0.8), 0.75, -7); add(TR.sub808(0.8, 1.0), 0.75, -10); add(TR.whoosh_up(0.35), 1.55, -15)   # «GANÓ LA B»
add(S.blip(0.1, pitch=1.4), 2.2, -15); add(TR.reverse_swell(0.7), 3.3, -17)                                       # CAM 02 · el celular encendido (detalle escondido)
add(TR.sub808(1.0, 0.9), wt(0, 'vacío'), -8); add(TR.braam(2.4, 0.85), wt(0, 'vacío') + 0.05, -9)
add(TR.whoosh_up(0.5), CL[1]['t'] - 0.3, -12); add(S.stinger(2.6, seed=17), wt(1, 'círculo') - 0.1, -10)
add(TR.sub808(0.9, 1.0), wt(2, 'Reservado'), -9); add(TR.boom(1.4, 1.0), wt(2, '5'), -8)
for i in range(5): add(S.footstep(0.25, seed=60 + i), CL[3]['t'] + 0.1 + i * 0.38, -15)                          # Ramírez se acerca
add(TR.heartbeat(CL[5]['t'] - CL[4]['t'], 66, 90), CL[4]['t'], -14)
add(TR.tick_tock(2.0, 2.0), CL[5]['t'], -15); add(TR.sub808(0.9, 1.0), wt(6, 'Regla'), -10)
c = CL[7]
for h in (c['t'] + 0.1, wt(7, 'maniquí', 0), wt(7, 'maniquí', 1), wt(7, 'acercándose')): add(TR.glitch_stutter(0.2, 3), h - 0.04, -13); add(S.footstep(0.35, seed=int(h * 10)), h, -9)
for w in (wt(8, 'Miras', 0), wt(8, 'Miras', 1), wt(8, 'Miras', 2)): add(S.hit(0.4, seed=int(w * 3), pitch=1.1), w, -14)
add(S.stinger(2.8, seed=33), wt(9, 'gorra'), -12); add(TR.heartbeat(CL[12]['t'] - CL[10]['t'], 80, 120), CL[10]['t'], -11)
for w in (wt(12, 'arranca', 0), wt(12, 'arranca', 1)): add(bp(noise(secs(0.35), int(w * 9), 'white'), 900, 6000) * np.exp(-t_axis(secs(0.35)) * 9) * 0.8, w, -8); add(TR.glitch_stutter(0.15, 5), w, -12)   # papel arrancado
add(TR.boom(1.6, 1.0), wt(12, 'pecho'), -7); add(TR.sub808(1.0, 0.9), wt(12, 'pega'), -10)
add(TR.tick_tock(CL[14]['t'] - CL[13]['t'] + 1.5, 2.4), CL[13]['t'], -13); add(TR.braam(3.2, 0.75), wt(13, 'cabeza'), -10)
add(TR.reverse_swell(1.0), FREEZE - 1.0, -7); add(TR.boom(2.4, 0.8), FREEZE, -3); add(TR.glitch_stutter(0.3, 9), FREEZE - 0.03, -9); add(TR.tape_stop(0.8, 300), FREEZE + 0.1, -12)
for i in range(3): add(bp(noise(secs(1.4), 90 + i, 'white'), 200, 2500) * np.clip(t_axis(secs(1.4)) / 1.2, 0, 1) * 0.35, CL[15]['t'] + i * 0.12, -16)   # suben las cortinas
for i in range(int(CL[15]['d'] / 0.45)): add(S.footstep(0.2, seed=120 + i), CL[15]['t'] + 1.5 + i * 0.45, -17)
add(TR.whoosh_up(0.5), CL[16]['t'] - 0.4, -11); add(TR.boom(1.4, 1.0), CL[16]['t'] + 0.05, -9)
add(S.tick(0.05, pitch=1.6), CL[17]['t'] + 0.6, -15); add(TR.reverse_swell(0.8), wt(17, 'yo') - 0.8, -12); add(TR.glitch_stutter(0.2, 13), wt(17, 'yo'), -12)
add(TR.reverse_swell(0.9), wt(18, 'saluda') - 0.9, -9); add(TR.braam(3.0, 0.8), wt(18, 'saluda'), -6); add(TR.sub808(1.0, 0.9), wt(18, 'saluda'), -9)
F = CL[19]['t'] - 0.1   # animación final
add(TR.boom(1.8, 0.9), F + 0.55, -6); add(S.hit(0.4, seed=5, pitch=1.2), F + 0.75, -9); add(TR.whoosh_up(0.5), F + 1.2, -12); add(TR.wa_pop(), F + 1.9, -11); add(TR.wa_pop(), F + 2.6, -11)

mix = fade(mix, 0.0, 0.6); mix = mix / (np.abs(mix).max() + 1e-9) * 0.89
write_wav(sys.argv[1], mix)
