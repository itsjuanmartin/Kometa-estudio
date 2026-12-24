# Sonido de LA CIRCULAR · Parte 5. Narrador ElevenLabs (Edoardo) cortado frase a frase + voces Chatterbox niveladas frase a frase (megafonía con filtro de altavoz, Amparo susurrada),
# música (Crypto, K. MacLeod CC BY) con ducking, traqueteo del metro y efectos sincronizados a palabras.
# uso: python3 projects/circular-p5/sound.py salida.wav
import sys, json, subprocess, unicodedata, re, numpy as np
sys.path.insert(0, 'audio')
from dsp import SR, secs, t_axis, noise, lp, hp, bp, stereo, reverb, fade, write_wav
import sfx as S, trend as TR
from scipy.ndimage import uniform_filter1d
smooth = lambda x, w: uniform_filter1d(x.astype(np.float32), max(1, secs(w)), mode='nearest')
E = json.load(open('projects/circular-p5/edl.json')); CL = E['clips']; D = E['end']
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
tb = wi('freno', 'emergencia', 0, True) + 0.03; tr = K('grito')['t']; tn = wi('grito', 'no', 0, True) + 0.03; tam = K('amparo')['t']
tcin = K('cinco')['t']; c1, c2 = wi('clac', 'clac'), wi('clac', 'clac', 1); l1, l2 = wi('luces', 'una'), wi('luces', 'una', 1, True)
tbo = wi('boleto', 'boleto'); tma = wi('boleto', 'mano', 0, True); tpu = K('bajas')['t']; tlc = wi('bajas', 'clac', 0, True) + 0.03; tvac = wi('volteas', 'vacío', 0, True)
tcasa = K('casa')['t']; t200, t201 = wi('fotos', 'doscientas'), wi('fotos', 'doscientas', 1); TS = wi('foto', 'mano', 0, True) + 0.03
tms = K('v13')['t'] - 0.1; T13 = wi('v13', '13', 0, True) + 0.03; OT = [c for c in CL if c['shot'] == 'outro'][0]['t'] - 0.15
tsus = wi('subs', 'suscríbete'); tcam = wi('subs', 'campanita')
# ---------- música: Crypto (rotación Parte 5) — se calma al amanecer y vuelve en la foto ----------
mus = load('assets/music/terror/Crypto.mp3', 20, D + 1, 2)[:n]
if len(mus) < n: mus = np.vstack([mus, np.zeros((n - len(mus), 2), np.float32)])
mus /= np.sqrt(np.mean(mus ** 2)) + 1e-9; mus *= 10 ** (-19 / 20)
env = np.ones(n, np.float32)
for a, b, l in [(tn - 0.5, tn + 0.05, 0.05), (tcasa - 0.3, K('foto')['t'] - 1.0, 0.35), (TS - 0.5, TS + 0.05, 0.05), (T13 - 0.4, T13 + 0.05, 0.1)]:
    env[secs(a):secs(b)] = l
env = smooth(env, 0.15); duck = 1 - 0.55 * np.clip(venv, 0, 1)
add(mus * (env * duck)[:, None], 0, -11)
# ---------- ambiente ----------
run = np.ones(n, np.float32); run[secs(tcin + 2.5):] = 0
tr_ = np.concatenate([S.train(6.0, seed=81 + k) for k in range(int(D / 6) + 2)])[:n]
add((tr_ if tr_.ndim == 2 else stereo(tr_)) * smooth(run, 1.5)[:, None], 0, -24); add(S.roomtone(D, seed=8), 0, -34); add(S.hum(D), 0, -38)
# ---------- efectos ----------
addh(TR.boom(1.2, 0.85), 0.0, -12); add(S.stamp(0.4), 0.0, -16)              # GANÓ LA B
addh(S.stamp(0.6), tb, -4); add(S.hit(0.6, seed=4, pitch=0.6), tb + 0.05, -9)                                         # freno
add(S.radio(0.6, seed=4), tr - 0.3, -14); add(TR.glitch_stutter(0.4, 9), tr + 0.6, -14)
add(TR.reverse_swell(0.5), tn - 0.5, -9); addh(TR.boom(1.6, 1.0), tn, -6)                                              # ¡NO!
add(S.whoosh(0.8, pitch=0.7), tam - 0.2, -12); add(TR.sub808(0.9, 1.0), tam + 0.4, -12)
add(TR.reverse_swell(0.8), tcin - 0.4, -18)
for i in range(8): add(S.footstep(0.25, seed=70 + i), K('revisor')['t'] + i * 0.62, -19)
addh(S.stamp(0.6), c1 + 0.05, -4); addh(S.stamp(0.6), c2 + 0.05, -4)
add(S.buzz(0.3), l1 + 0.05, -15); add(S.buzz(0.3), l2 + 0.05, -14); add(TR.sub808(0.9, 1.0), l2 + 0.05, -12)
add(S.swish(0.3), tbo, -16); add(TR.wa_pop(), tma, -14); add(S.whoosh(0.6, pitch=1.2), tpu - 0.1, -15)
add(TR.reverse_swell(0.4), tlc - 0.4, -12); addh(S.stamp(0.6), tlc, -3); add(S.hit(0.6, seed=9, pitch=0.5), tlc + 0.05, -9)          # el último clac
add(S.hit(0.4, seed=5, pitch=1.2), tvac, -14)
add(TR.vibrate(0.9), K('fotos')['t'] + 0.1, -12); add(S.pop(0.15), t200, -12); add(S.pop(0.15, pitch=0.8), t201, -10)
add(TR.heartbeat(3.5, 80, 120), K('foto')['t'], -13)
add(TR.vibrate(0.9), tms - 0.6, -8); add(TR.wa_pop(), tms, -8)
add(TR.reverse_swell(0.5), T13 - 0.5, -9); addh(TR.braam(2.5, 0.9), T13, -7); add(TR.glitch_stutter(0.4, 7), T13, -12)
add(TR.glitch_stutter(0.4, 11), OT, -9); add(S.whoosh(0.6, pitch=0.9), OT + 0.05, -12); addh(S.stamp(0.6), OT + 0.55, -6)
add(S.pop(0.15), tsus + 0.5, -10); add(TR.wa_pop(), tcam, -10); add(TR.wa_pop(), tcam + 0.12, -14)
# ---------- CAPA PRO ----------
EL = lambda f: load(f'assets/sfx/eleven/{f}.mp3', ch=2); MT = lambda f: load(f'assets/sfx/sfxmint/_muestra/{f}.mp3', ch=2)
def nrm(x, db): x = x / (np.sqrt(np.mean(x ** 2)) + 1e-9); return x * 10 ** (db / 20)
add(nrm(EL('metro_frenos'), -14), tb - 0.05, 0); add(nrm(MT('impact-slam-35'), -18), tb, 0)
add(nrm(EL('glitch'), -17), tn - 0.02, 0); add(nrm(EL('grito'), -18), tn + 0.03, 0)
add(nrm(EL('drone_latido'), -26), K('revisor')['t'], 0); add(nrm(MT('impact-slam-35'), -18), tlc, 0)
g0, g1 = secs(TS - 0.3), secs(TS - 0.02); mix[g0:g1] *= np.linspace(1, 0.1, g1 - g0)[:, None]                            # la foto saluda: SUSTO
add(nrm(EL('riser'), -27), TS - 3.0, 0); add(nrm(EL('jumpscare'), -9), TS, 0); add(nrm(EL('susurro'), -22), TS + 0.4, 0)
add(nrm(EL('braam'), -16), T13, 0); add(nrm(EL('glitch'), -16), OT - 0.02, 0)

# ---------- BALANCE: la voz manda ----------
bed = (10 ** (-2 / 20) - (10 ** (-2 / 20) - 10 ** (-12 / 20)) * np.clip(venv, 0, 1)).astype(np.float32)
for a, d in [(tb, 0.5), (tn, 0.6), (c1, 0.3), (c2, 0.3), (tlc, 0.5), (TS, 0.6), (T13, 0.8)]: bed[secs(a - 0.04):secs(a + d)] = 10 ** (-2 / 20)
bed = smooth(bed, 0.06)
mix = mix * bed[:, None] + (stereo(voice) + vx) * 10 ** (2 / 20)
from pedalboard import Pedalboard, Compressor, HighShelfFilter, LowShelfFilter
mix = Pedalboard([LowShelfFilter(cutoff_frequency_hz=90, gain_db=2.0), HighShelfFilter(cutoff_frequency_hz=7000, gain_db=1.5), Compressor(threshold_db=-18, ratio=2.5, attack_ms=8, release_ms=120)])(mix.T.astype(np.float32), SR).T
mix = fade(mix, 0.0, 0.4); mix = mix / (np.abs(mix).max() + 1e-9) * 0.89
write_wav(sys.argv[1], mix)
