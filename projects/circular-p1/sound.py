# Sonido de LA CIRCULAR · Parte 1. Voces Piper niveladas frase a frase (megafonía con filtro de altavoz, Amparo susurrada),
# música (The House of Leaves, K. MacLeod CC BY) con ducking, traqueteo del metro y efectos sincronizados a palabras.
# uso: python3 projects/circular-p1/sound.py salida.wav
import sys, json, subprocess, unicodedata, re, numpy as np
sys.path.insert(0, 'audio')
from dsp import SR, secs, t_axis, noise, lp, hp, bp, stereo, reverb, fade, write_wav
import sfx as S, trend as TR
from scipy.ndimage import uniform_filter1d
smooth = lambda x, w: uniform_filter1d(x.astype(np.float32), max(1, secs(w)), mode='nearest')
E = json.load(open('projects/circular-p1/edl.json')); CL = E['clips']; D = E['end']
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
def wt(ci, word, nth=0, end=False):
    ws = [w for w in CL[ci]['words'] if norm(w['w']) == norm(word)]; w = ws[min(nth, len(ws) - 1)] if ws else None
    return (w['e'] if end else w['s']) if w else CL[ci]['t']
def beep(dur, f=1050):
    tt = t_axis(secs(dur)); return (np.sin(2 * np.pi * f * tt) * (np.sin(2 * np.pi * 4 * tt) > 0)).astype(np.float32) * 0.5

def addh(x, at, g): add(x, at, g + 2.5)     # golpes (boom, braam, clac, stinger) un poco más fuertes: más contraste

# ---------- voces ----------
TARGET = -19.0
for c in CL:
    x = load(c['file'])
    if c['src'] == 'M':   # altavoz del vagón: banda estrecha, saturado, con eco metálico
        x = np.tanh(bp(x, 350, 3200) * 3.0) / 2.2; x = x + 0.25 * noise(len(x), 5, 'white') * 0.02
    act = [x[i:i+secs(0.03)] for i in range(0, len(x) - secs(0.03), secs(0.03))]; act = [f for f in act if np.sqrt(np.mean(f ** 2)) > 10 ** (-42 / 20)]
    r = np.sqrt(np.mean(np.concatenate(act) ** 2)) if act else 1e-3; g = TARGET - 20 * np.log10(r + 1e-9)
    if c['src'] == 'A': g -= 2.0
    x = fade(x * 10 ** (g / 20), 0.01, 0.04)
    if c['src'] == 'M': rv = reverb(stereo(x), size=2.2, wet=0.35); add(rv, c['t'], -1); add(np.zeros(1), 0, 0, voice); continue
    if c['src'] == 'A': add(reverb(stereo(x), size=0.6, wet=0.12), c['t'], 0); add(x * 0.0, c['t'], 0, voice)
    add(x, c['t'], 0, voice)
# envolvente de voz (megafonía incluida) para el ducking
vtot = voice.copy()
for c in CL:
    if c['src'] in 'MA': i = secs(c['t']); vtot[i:i + secs(c['d'])] += 0.05
voice = np.tanh(voice * 1.25) / 1.25; mix += stereo(voice)
fr = secs(0.05); venv = np.repeat([np.sqrt(np.mean(vtot[i:i+fr] ** 2)) for i in range(0, n, fr)], fr)[:n]
venv = smooth((venv > 10 ** (-45 / 20)), 0.35)

# ---------- música ----------
mus = load('assets/music/terror/The_House_of_Leaves.mp3', 8, D + 1, 2)[:n]
if len(mus) < n: mus = np.vstack([mus, np.zeros((n - len(mus), 2), np.float32)])
mus /= np.sqrt(np.mean(mus ** 2)) + 1e-9; mus *= 10 ** (-19 / 20)
env = np.ones(n, np.float32); cl = CL[13]['t'] + CL[13]['d']
rp = CL[-1]['t'] + CL[-1]['d'] + 0.25
for a, b, l in [(cl - 0.3, CL[14]['t'] + 0.2, 0.0),                     # apagón: silencio total
                (CL[17]['t'] - 0.2, CL[17]['t'] + 2.0, 0.4),          # frenazo
                (wt(20, 'Tiene') - 0.4, wt(20, 'Tiene') + 0.1, 0.1),  # hueco antes de «tiene tu cara»
                (rp - 0.1, rp + 0.6, 0.0)]:
    env[secs(a):secs(b)] = l
env = smooth(env, 0.12); duck = 1 - 0.55 * np.clip(venv, 0, 1)
add(mus * (env * duck)[:, None], 0, -11)

# ---------- ambiente: traqueteo del metro (en marcha hasta el frenazo) + zumbido de fluorescentes ----------
fz = CL[17]['t']; run = np.ones(n, np.float32); run[secs(fz + 4.5):] = 0; run[secs(fz):secs(fz + 4.5)] = np.linspace(1, 0, secs(fz + 4.5) - secs(fz))
run[secs(cl):secs(CL[14]['t'])] *= 0.5
tr = np.concatenate([S.train(6.0, seed=47 + k) for k in range(int(D / 6) + 2)])[:n]
add((tr if tr.ndim == 2 else stereo(tr)) * run[:, None], 0, -24); add(S.roomtone(D, seed=3), 0, -34)
hm = S.hum(D); hm[secs(cl):secs(CL[14]['t'] - 0.1)] = 0; add(hm, 0, -36)

# ---------- efectos ----------
addh(TR.boom(1.8, 0.85), 0.02, -5); add(S.whoosh(0.6, pitch=0.8), 0.9, -16)                                  # despertar
add(TR.reverse_swell(0.7), CL[1]['t'] + 0.9, -16); addh(S.stinger(1.6, seed=3), CL[1]['t'] + 1.55, -18)      # detalle escondido (cristal)
add(S.radio(0.8, seed=5), CL[3]['t'] - 0.6, -12); add(S.blip(0.15, pitch=0.8), CL[3]['t'] - 0.25, -14)      # megafonía
addh(TR.braam(3.0, 0.9), wt(3, 'oscuras') - 0.1, -7); add(TR.whoosh_up(0.5), CL[3]['t'] + CL[3]['d'] - 0.2, -12)
add(TR.vibrate(0.5), CL[4]['t'] + 0.55, -9); add(TR.wa_pop(), CL[4]['t'] + 0.6, -12); add(TR.vibrate(0.5), CL[4]['t'] + 1.85, -9); add(TR.wa_pop(), CL[4]['t'] + 1.9, -12)
for w, nth, ci in (('frenar', 0, 7), ('siguiente', 0, 8), ('siguiente', 1, 8)):                              # estaciones: paso + golpe
    add(S.carpass(1.5, seed=20 + nth), wt(ci, w) - 0.4, -14); add(TR.sub808(0.9, 1.0), wt(ci, w), -12); add(S.tick(0.1, pitch=1.3), wt(ci, w), -12)
addh(S.stinger(2.5, seed=4), CL[10]['t'] + 0.1, -11); add(TR.reverse_swell(0.8), CL[10]['t'] - 0.75, -12)    # «entonces lo ves»
for i in range(10): add(S.footstep(0.25, seed=i), CL[11]['t'] + 0.2 + i * 0.55, -17)
addh(TR.boom(1.4, 1.2), wt(11, 'Muy'), -10); add(TR.heartbeat(6.0, 68, 105), CL[11]['t'] + 3.5, -11)
for w in ('marca', 'apaga'):                                                                                  # clac → apagón en dominó
    addh(S.stamp(0.6), wt(12, w), -4); add(S.hit(0.6, seed=9, pitch=0.5), wt(12, w) + 0.05, -9); add(S.buzz(0.3), wt(12, w) + 0.05, -20)
addh(S.stamp(0.6), cl - 0.05, -2); addh(TR.boom(2.0, 0.75), cl - 0.03, -4); add(TR.tape_stop(0.5, 200), cl - 0.4, -12)   # el muchacho
add(S.powerup(1.0), CL[14]['t'] - 0.15, -20); add(TR.vibrate(4.0), CL[14]['t'] + 0.1, -10)
add(TR.reverse_swell(0.6), wt(16, 'once') - 0.6, -12); addh(TR.boom(1.4, 1.0), wt(16, 'once'), -9)          # «once vueltas»
add(lp(hp(noise(secs(4.0), 77, 'white'), 2400), 7000) * np.exp(-np.linspace(0, 1.5, secs(4.0))).astype(np.float32) * 0.6, fz - 0.2, -14)   # frenazo
addh(TR.boom(2.0, 0.7), fz + 4.4, -9)
add(S.swish(0.5), CL[18]['t'] - 0.1, -12); add(lp(noise(secs(1.0), 9, 'pink'), 900) * 0.5, CL[18]['t'] + 0.1, -14)   # puertas
addh(S.stinger(3.0, seed=16), CL[19]['t'] + 1.0, -12)
add(TR.reverse_swell(0.5), wt(20, 'Tiene') - 0.5, -8); addh(TR.braam(2.5, 0.8), wt(20, 'Tiene'), -6)          # tiene tu cara
add(TR.vibrate(0.9), CL[21]['t'] + 0.05, -7); add(TR.wa_pop(), wt(21, 'Ya') - 0.15, -9); add(TR.wa_pop(), wt(21, 'Te', 1) - 0.15, -9)
add(TR.heartbeat(9.0, 75, 130), CL[22]['t'], -9)
for i in range(3): add(S.footstep(0.3, seed=30 + i), CL[22]['t'] + 0.3 + i * 0.7, -14)
add(TR.sub808(0.9, 1.0), wt(22, 'tres'), -10)
add(beep(CL[24]['t'] + CL[24]['d'] - CL[23]['t'] + 1.0), CL[23]['t'], -24)                                       # puertas pitando
add(TR.whoosh_up(0.5), wt(23, 'Qué') - 0.3, -10); addh(TR.boom(1.2, 1.3), wt(23, 'Qué'), -10)
add(TR.tick_tock(8.0, 2.0), CL[24]['t'], -16); add(S.pop(0.15), wt(24, 'A') - 0.2, -12); add(S.pop(0.15, pitch=0.8), wt(24, 'B') - 0.2, -12)
addh(S.stinger(3.0, seed=7), CL[25]['t'] + 0.5, -10); addh(S.stamp(0.6), CL[25]['t'] + 3.6, -4); addh(TR.boom(1.6, 0.8), CL[25]['t'] + 3.62, -6)
add(TR.tape_stop(0.6, 400), rp, -8); add(TR.glitch_stutter(0.5, 11), rp, -8); addh(TR.boom(1.8, 1.0), rp + 0.15, -4); add(TR.whoosh_up(0.6), rp + 1.7, -10); add(TR.wa_pop(), rp + 2.0, -10)

mix = fade(mix, 0.0, 0.4); mix = mix / (np.abs(mix).max() + 1e-9) * 0.89
write_wav(sys.argv[1], mix)
