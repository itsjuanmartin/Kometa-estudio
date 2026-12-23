# Sonido de LA CIRCULAR · Parte 4. Narrador ElevenLabs (Edoardo) cortado frase a frase + voces Chatterbox niveladas frase a frase (megafonía con filtro de altavoz, Amparo susurrada),
# música (Spider Eyes, K. MacLeod CC BY) con ducking, traqueteo del metro y efectos sincronizados a palabras.
# uso: python3 projects/circular-p4/sound.py salida.wav
import sys, json, subprocess, unicodedata, re, numpy as np
sys.path.insert(0, 'audio')
from dsp import SR, secs, t_axis, noise, lp, hp, bp, stereo, reverb, fade, write_wav
import sfx as S, trend as TR
from scipy.ndimage import uniform_filter1d
smooth = lambda x, w: uniform_filter1d(x.astype(np.float32), max(1, secs(w)), mode='nearest')
E = json.load(open('projects/circular-p4/edl.json')); CL = E['clips']; D = E['end']
IX = {c['id']: i for i, c in enumerate(CL)}; K = lambda k: CL[IX[k]]
n = secs(D); mix = np.zeros((n, 2), np.float32); voice = np.zeros(n, np.float32); vx = np.zeros((n, 2), np.float32)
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
def wi(k, word, nth=0, end=False): return wt(IX[k], word, nth, end)
def beep(dur, f=1050):
    tt = t_axis(secs(dur)); return (np.sin(2 * np.pi * f * tt) * (np.sin(2 * np.pi * 4 * tt) > 0)).astype(np.float32) * 0.5

def addh(x, at, g): add(x, at, g + 2.5)     # golpes (boom, braam, clac, stinger) un poco más fuertes: más contraste

# ---------- voces ----------
TARGET = -19.0
for c in CL:
    x = load(c['file'], c['s'], c['d']) if c['src'] in 'NC' else load(c['file'])
    if c['src'] == 'M':   # altavoz del vagón: banda estrecha, saturado, con eco metálico
        x = np.tanh(bp(x, 350, 3200) * 3.0) / 2.2; x = x + 0.25 * noise(len(x), 5, 'white') * 0.02
    act = [x[i:i+secs(0.03)] for i in range(0, len(x) - secs(0.03), secs(0.03))]; act = [f for f in act if np.sqrt(np.mean(f ** 2)) > 10 ** (-42 / 20)]
    r = np.sqrt(np.mean(np.concatenate(act) ** 2)) if act else 1e-3; g = TARGET - 20 * np.log10(r + 1e-9)
    if c['src'] == 'A': g -= 2.0
    x = fade(x * 10 ** (g / 20), 0.02, 0.05)
    if c['src'] == 'M': add(reverb(stereo(x), size=2.2, wet=0.35), c['t'], -1, vx); continue
    if c['src'] == 'A': add(reverb(stereo(x), size=0.6, wet=0.12), c['t'], 0, vx); continue
    add(x, c['t'], 0, voice)
vtot = voice.copy()
for c in CL:
    if c['src'] in 'MA': i = secs(c['t']); vtot[i:i + secs(c['d'])] += 0.05
voice = np.tanh(voice * 1.25) / 1.25
fr = secs(0.05); venv = np.repeat([np.sqrt(np.mean(vtot[i:i+fr] ** 2)) for i in range(0, n, fr)], fr)[:n]
venv = smooth((venv > 10 ** (-45 / 20)), 0.35)

# ---------- tiempos clave ----------
tm, tz, tc, tt = wi('metio', 'metió'), wi('metio', 'azar'), wi('clac', 'clac'), wi('clac', 'tuyo'); ta = wi('luz', 'apagó', 0, True) + 0.03
ts = wi('senala', 'señala'); A6, A5, A4, AV = wi('vagones', 'seis'), wi('vagones', 'cinco'), wi('vagones', 'cuatro'), wi('vagones', 'vacíos')
tvb = wi('celus', 'vibrando'); tw = wi('ventana', 'no'); te = wi('ventana', 'contestes', 0, True); tcab = K('cabina')['t']; tsol = wi('cabina', 'sola')
M = K('otro'); TV = wi('tuvoz', 'voz', 1, True) + 0.03; trr = wi('radio', 'roja'); m1, m2 = wi('mama', 'ya') - 0.1, wi('mama', 'está') - 0.1
mf = wi('foto', 'foto') - 0.1; TC = wi('foto', 'cámara', 0, True) + 0.03; sw = wi('panel', 'vuelta') - 0.05; tn = wi('nadie', 'nunca'); tq = K('ab')['t']; tu = wi('teaser', 'uno')
OT = [c for c in CL if c['shot'] == 'outro'][0]['t'] - 0.15
# ---------- música: Spider Eyes (rotación Parte 4: silencios + golpes) ----------
mus = load('assets/music/terror/Spider_Eyes.mp3', 130, D + 1, 2)[:n]
if len(mus) < n: mus = np.vstack([mus, np.zeros((n - len(mus), 2), np.float32)])
mus /= np.sqrt(np.mean(mus ** 2)) + 1e-9; mus *= 10 ** (-19 / 20)
env = np.ones(n, np.float32)
for a, b, l in [(M['t'] - 0.2, M['t'] + M['d'] + 0.1, 0.25), (TV - 0.5, TV + 0.05, 0.05), (TC - 0.5, TC + 0.05, 0.05), (OT - 0.05, OT + 0.9, 0.25)]:
    env[secs(a):secs(b)] = l
env = smooth(env, 0.12); duck = 1 - 0.55 * np.clip(venv, 0, 1)
add(mus * (env * duck)[:, None], 0, -11)
# ---------- ambiente ----------
run = np.ones(n, np.float32); run[secs(OT):] = 0
tr = np.concatenate([S.train(6.0, seed=71 + k) for k in range(int(D / 6) + 2)])[:n]
add((tr if tr.ndim == 2 else stereo(tr)) * run[:, None], 0, -24); add(S.roomtone(D, seed=6), 0, -34); add(S.hum(D), 0, -36)
# ---------- efectos ----------
addh(TR.boom(1.8, 0.85), 0.02, -6); add(TR.reverse_swell(0.4), 0.0, -18); add(S.stamp(0.6), 0.05, -14)            # GANÓ LA B
for i in range(6): add(S.swish(0.15), tm + 0.3 + i * 0.35, -20)                                                      # rebusca entre los boletos
addh(S.stamp(0.6), tc, -3); add(S.hit(0.6, seed=9, pitch=0.5), tc + 0.05, -9); add(TR.wa_pop(), tt + 0.3, -16)
add(TR.reverse_swell(0.5), ta - 0.5, -12); addh(S.stamp(0.5), ta, -10); add(S.buzz(0.4), ta + 0.03, -16)
add(S.swish(0.4), ts, -16); addh(S.stinger(2.0, seed=8), K('cabina0')['t'] - 0.1, -16)
for w in ('seis', 'cinco', 'cuatro'): add(TR.sub808(0.9, 1.0), wi('vagones', w, 0, True) + 0.03, -12)   # golpe DESPUÉS del número
for i in range(8): add(S.footstep(0.25, seed=60 + i), K('vagones')['t'] + i * 0.42, -20)
for i in range(3): add(TR.vibrate(0.9), K('celus')['t'] + 0.2 + i * 1.1, -10)
add(TR.reverse_swell(0.6), te - 0.6, -10); addh(TR.braam(2.2, 0.8), te, -8)                                         # no contestes
add(S.whoosh(0.8, pitch=0.6), tcab - 0.2, -12); add(S.hit(0.4, seed=5, pitch=1.3), tsol, -16)
add(S.radio(0.6, seed=4), M['t'] - 0.4, -14); add(TR.glitch_stutter(0.4, 9), M['t'] - 0.3, -14)
add(TR.reverse_swell(0.5), TV - 0.5, -9); addh(TR.boom(1.6, 1.0), TV, -6)                                            # ES TU VOZ
for i in range(6): add(beep(0.12, 1250), trr + i * 0.55, -26)
add(TR.vibrate(0.9), K('mama')['t'] + 0.05, -7); add(TR.wa_pop(), m1, -9); add(TR.wa_pop(), m2, -9); add(TR.wa_pop(), mf, -9)
add(TR.heartbeat(3.5, 80, 120), mf, -12)
add(S.radio(0.5, seed=6), sw - 0.35, -14); add(TR.glitch_stutter(0.4, 7), sw - 0.3, -12); addh(TR.braam(2.5, 0.9), sw, -7); add(TR.sub808(0.9, 1.0), tn, -11)
add(TR.whoosh_up(0.5), tq - 0.3, -10); addh(TR.boom(1.2, 1.3), tq, -10)
add(TR.tick_tock(7.5, 2.0), tq + 0.4, -16); add(S.pop(0.15), wi('ab', 'A') - 0.2, -12); add(S.pop(0.15, pitch=0.8), wi('ab', 'B') - 0.2, -12); add(TR.heartbeat(7.5, 90, 140), tq, -12)
add(TR.reverse_swell(0.5), tu - 0.5, -10); addh(TR.boom(1.4, 1.0), tu, -8); add(S.buzz(0.6), tu + 0.2, -16)
add(TR.glitch_stutter(0.4, 11), OT, -9); add(S.whoosh(0.6, pitch=0.9), OT + 0.05, -12)
addh(S.stamp(0.6), OT + 0.9, -3); addh(TR.boom(1.4, 1.0), OT + 0.92, -8)
add(S.pop(0.15), OT + 1.2, -12); add(S.pop(0.15), OT + 1.7, -12); add(S.pop(0.15, pitch=0.8), OT + 1.95, -12); add(TR.wa_pop(), OT + 2.45, -12)
# ---------- CAPA PRO ----------
EL = lambda f: load(f'assets/sfx/eleven/{f}.mp3', ch=2); MT = lambda f: load(f'assets/sfx/sfxmint/_muestra/{f}.mp3', ch=2)
def nrm(x, db): x = x / (np.sqrt(np.mean(x ** 2)) + 1e-9); return x * 10 ** (db / 20)
add(nrm(MT('subway-train-01'), -30), 0, 0); add(nrm(MT('impact-slam-35'), -18), tc, 0)
add(nrm(EL('drone_latido'), -24), K('vagones')['t'], 0); add(nrm(EL('braam'), -16), te, 0)
add(nrm(EL('glitch'), -17), TV - 0.02, 0); add(nrm(EL('susurro'), -22), TV + 0.4, 0)
g0, g1 = secs(TC - 0.3), secs(TC - 0.02); mix[g0:g1] *= np.linspace(1, 0.1, g1 - g0)[:, None]                         # la foto te mira: SUSTO
add(nrm(EL('riser'), -27), TC - 3.5, 0); add(nrm(EL('jumpscare'), -9), TC, 0); add(nrm(EL('grito'), -15), TC + 0.03, 0)
add(nrm(EL('metro_frenos'), -18), sw - 1.2, 0); add(nrm(EL('glitch'), -17), sw - 0.05, 0)
add(nrm(MT('tension-drone-01'), -26), tq, 0); add(nrm(EL('glitch'), -16), OT - 0.02, 0)

# ---------- BALANCE: la voz manda ----------
bed = (10 ** (-2 / 20) - (10 ** (-2 / 20) - 10 ** (-12 / 20)) * np.clip(venv, 0, 1)).astype(np.float32)
for a, d in [(tc, 0.4), (ta, 0.3), (te, 0.6), (TV, 0.6), (TC, 0.6), (sw, 0.8), (tu, 0.5)]: bed[secs(a - 0.04):secs(a + d)] = 10 ** (-2 / 20)
bed = smooth(bed, 0.06)
mix = mix * bed[:, None] + (stereo(voice) + vx) * 10 ** (2 / 20)
from pedalboard import Pedalboard, Compressor, HighShelfFilter, LowShelfFilter
mix = Pedalboard([LowShelfFilter(cutoff_frequency_hz=90, gain_db=2.0), HighShelfFilter(cutoff_frequency_hz=7000, gain_db=1.5), Compressor(threshold_db=-18, ratio=2.5, attack_ms=8, release_ms=120)])(mix.T.astype(np.float32), SR).T
mix = fade(mix, 0.0, 0.4); mix = mix / (np.abs(mix).max() + 1e-9) * 0.89
write_wav(sys.argv[1], mix)
