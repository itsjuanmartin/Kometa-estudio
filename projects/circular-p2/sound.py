# Sonido de LA CIRCULAR · Parte 2. Narrador ElevenLabs (Edoardo) cortado frase a frase + voces Chatterbox niveladas frase a frase (megafonía con filtro de altavoz, Amparo susurrada),
# música (Static Motion, K. MacLeod CC BY) con ducking, traqueteo del metro y efectos sincronizados a palabras.
# uso: python3 projects/circular-p2/sound.py salida.wav
import sys, json, subprocess, unicodedata, re, numpy as np
sys.path.insert(0, 'audio')
from dsp import SR, secs, t_axis, noise, lp, hp, bp, stereo, reverb, fade, write_wav
import sfx as S, trend as TR
from scipy.ndimage import uniform_filter1d
smooth = lambda x, w: uniform_filter1d(x.astype(np.float32), max(1, secs(w)), mode='nearest')
E = json.load(open('projects/circular-p2/edl.json')); CL = E['clips']; D = E['end']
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
tc = wi('clac', 'clac'); sw = wi('panel', 'Vuelta'); t180 = wi('fotos', '180'); tv = wi('fotos', 'ninguna')
tm = wi('reflejo', 'tarda'); f1, f2 = wi('fondo', 'clac'), wi('fondo', 'otro'); a150, a120 = wi('fotos2', '150'), wi('fotos2', '120')
tt = wi('msg', 'tuyo'); OT = [c for c in CL if c['shot'] == 'outro'][0]['t'] - 0.15; tq = K('ab')['t']; tcar = wi('teaser', 'carrito')

# ---------- música: Static Motion (distinta a la Parte 1) ----------
mus = load('assets/music/terror/Static_Motion.mp3', 20, D + 1, 2)[:n]
if len(mus) < n: mus = np.vstack([mus, np.zeros((n - len(mus), 2), np.float32)])
mus /= np.sqrt(np.mean(mus ** 2)) + 1e-9; mus *= 10 ** (-19 / 20)
env = np.ones(n, np.float32)
for a, b, l in [(tv - 0.2, tv + 1.2, 0.3), (tm + 0.9, tm + 1.6, 0.15), (tt - 0.1, tt + 0.6, 0.2), (OT - 0.05, OT + 0.9, 0.25)]:
    env[secs(a):secs(b)] = l
env = smooth(env, 0.12); duck = 1 - 0.55 * np.clip(venv, 0, 1)
add(mus * (env * duck)[:, None], 0, -11)

# ---------- ambiente ----------
run = np.ones(n, np.float32); run[secs(OT):] = 0
tr = np.concatenate([S.train(6.0, seed=51 + k) for k in range(int(D / 6) + 2)])[:n]
add((tr if tr.ndim == 2 else stereo(tr)) * run[:, None], 0, -24); add(S.roomtone(D, seed=4), 0, -34); add(S.hum(D), 0, -36)

# ---------- efectos ----------
addh(TR.boom(1.8, 0.85), 0.02, -6); add(TR.reverse_swell(0.4), 0.0, -18); add(S.stamp(0.6), 0.05, -14)            # GANÓ LA B (sello)
addh(S.stamp(0.6), tc, -3); add(S.hit(0.6, seed=9, pitch=0.5), tc + 0.05, -9)                                         # clac al boleto de Amparo
addh(S.stinger(2.0, seed=5), K('sonrie')['t'], -14)
add(S.radio(0.5, seed=6), sw - 0.35, -14); add(TR.glitch_stutter(0.4, 7), sw - 0.3, -12); addh(TR.braam(2.5, 0.9), sw, -7)   # VUELTA 12
add(TR.reverse_swell(0.6), K('doce')['t'] - 0.6, -12); addh(TR.boom(1.4, 1.0), K('doce')['t'], -9)
add(S.swish(0.4), K('crees')['t'] + 1.0, -16); add(S.tick(0.1, pitch=1.2), t180, -10); add(TR.sub808(0.9, 1.0), t180, -12)
add(TR.reverse_swell(0.5), tv - 0.5, -9); addh(TR.braam(2.2, 0.8), tv + 0.3, -8)                                     # ya no sales tú
add(TR.vibrate(0.9), K('mama')['t'] + 0.05, -7); add(TR.wa_pop(), wi('mama', 'Quién') - 0.1, -9); add(TR.wa_pop(), wi('mama', 'Por') - 0.1, -9)
add(S.whoosh(0.8, pitch=0.6), K('tunel')['t'] - 0.1, -10); add(TR.heartbeat(3.0, 70, 90), tm, -12); 
for cc in (f1, f2): addh(S.stamp(0.6), cc, -5); add(S.hit(0.6, seed=9, pitch=0.5), cc + 0.05, -10); add(S.buzz(0.3), cc + 0.05, -18)
for i in range(7): add(S.footstep(0.25, seed=40 + i), K('regreso')['t'] - 0.5 + i * 0.5, -16)
add(TR.tick_tock(1.2, 4.0), a150 - 0.2, -12); add(TR.sub808(0.9, 1.0), a150, -11); add(TR.sub808(0.9, 1.0), a120, -10); add(TR.glitch_stutter(0.3, 3), a120, -12)
add(TR.vibrate(0.9), K('msg')['t'] + 0.05, -8); add(TR.reverse_swell(0.5), tt - 0.5, -8); addh(TR.boom(1.4, 1.1), wi('msg', 'tuyo', 0, True), -7)   # el tuyo
for w in ('No', 'Yo', 'contestame'): add(TR.wa_pop(), wi('msg2', w) - 0.1, -9)
add(TR.whoosh_up(0.5), tq - 0.3, -10); addh(TR.boom(1.2, 1.3), tq, -10)
add(TR.tick_tock(8.5, 2.0), tq + 0.4, -16); add(S.pop(0.15), wi('ab', 'A') - 0.2, -12); add(S.pop(0.15, pitch=0.8), wi('ab', 'B') - 0.2, -12)
add(TR.heartbeat(9.0, 80, 130), tq, -12)
addh(S.stinger(3.0, seed=7), K('teaser')['t'] + 0.2, -12); add(TR.reverse_swell(0.5), tcar - 0.5, -10); addh(TR.boom(1.4, 1.0), tcar, -8); add(S.buzz(0.6), tcar + 0.3, -16)
add(TR.glitch_stutter(0.4, 11), OT, -9); add(S.whoosh(0.6, pitch=0.9), OT + 0.05, -12)                              # animación final
addh(S.stamp(0.6), OT + 0.9, -3); addh(TR.boom(1.4, 1.0), OT + 0.92, -8)
add(S.pop(0.15), OT + 1.2, -12); add(S.pop(0.15), OT + 1.7, -12); add(S.pop(0.15, pitch=0.8), OT + 1.95, -12); add(TR.wa_pop(), OT + 2.45, -12)


# ---------- CAPA PRO: ElevenLabs (assets/sfx/eleven) + SFXMint CC0 ----------
EL = lambda f: load(f'assets/sfx/eleven/{f}.mp3', ch=2); MT = lambda f: load(f'assets/sfx/sfxmint/_muestra/{f}.mp3', ch=2)
def nrm(x, db): x = x / (np.sqrt(np.mean(x ** 2)) + 1e-9); return x * 10 ** (db / 20)
add(nrm(MT('subway-train-01'), -30), 0, 0)
add(nrm(EL('metro_frenos'), -18), sw - 1.2, 0); add(nrm(EL('glitch'), -17), sw - 0.05, 0)                          # VUELTA 12
add(nrm(EL('drone_latido'), -24), K('crees')['t'], 0)
add(nrm(EL('braam'), -16), tv + 0.3, 0)                                                                              # ya no sales tú
JS = wi('reflejo', 'moverse', 0, True) + 0.03                                                                                                         # el reflejo te mira: SUSTO
g0, g1 = secs(JS - 0.3), secs(JS - 0.02); mix[g0:g1] *= np.linspace(1, 0.1, g1 - g0)[:, None]
add(nrm(EL('riser'), -27), JS - 4.0, 0); add(nrm(EL('jumpscare'), -9), JS, 0); add(nrm(EL('grito'), -14), JS + 0.03, 0); add(nrm(EL('susurro'), -22), JS + 0.6, 0)
for cc in (f1, f2): add(nrm(MT('impact-slam-35'), -18), cc, 0)
add(nrm(EL('glitch'), -17), wi('msg', 'tuyo', 0, True) - 0.02, 0)                                                                            # es tu número
add(nrm(MT('tension-drone-01'), -26), tq, 0)
add(nrm(MT('horror-creak-17'), -20), tcar + 0.2, 0); add(nrm(EL('susurro'), -21), tcar + 0.5, 0)                      # algo en el carrito
add(nrm(EL('glitch'), -16), OT - 0.02, 0)

# ---------- BALANCE: la voz manda ----------
# sin voz: música y efectos casi completos (-2 dB). Con voz: bajan a -12 dB para que el guion se entienda.
# Los golpes de susto/suspenso quedan libres (fuertes) aunque haya voz.
bed = (10 ** (-2 / 20) - (10 ** (-2 / 20) - 10 ** (-12 / 20)) * np.clip(venv, 0, 1)).astype(np.float32)
for a, d in [(tc, 0.4), (sw, 0.8), (tv + 0.3, 0.7), (wi('reflejo', 'moverse', 0, True) + 0.03, 0.5), (f1, 0.25), (f2, 0.25), (tcar, 0.6)]: bed[secs(a - 0.04):secs(a + d)] = 10 ** (-2 / 20)
bed = smooth(bed, 0.06)
mix = mix * bed[:, None] + (stereo(voice) + vx) * 10 ** (2 / 20)
from pedalboard import Pedalboard, Compressor, HighShelfFilter, LowShelfFilter
mix = Pedalboard([LowShelfFilter(cutoff_frequency_hz=90, gain_db=2.0), HighShelfFilter(cutoff_frequency_hz=7000, gain_db=1.5), Compressor(threshold_db=-18, ratio=2.5, attack_ms=8, release_ms=120)])(mix.T.astype(np.float32), SR).T

mix = fade(mix, 0.0, 0.4); mix = mix / (np.abs(mix).max() + 1e-9) * 0.89
write_wav(sys.argv[1], mix)
