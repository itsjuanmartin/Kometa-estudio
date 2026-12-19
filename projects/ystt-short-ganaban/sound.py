# Sonido del Short YSTT «¿Y si los nazis hubieran ganado?»: voz entera (Alberto Rodríguez, prep.py), música Killers
# (K. MacLeod, CC BY 4.0) con ducking, efectos ElevenLabs/SFXMint sincronizados DESPUÉS de las palabras. Regla: la voz manda.
# uso: python3 projects/ystt-short-ganaban/sound.py salida.wav
import sys, json, subprocess, unicodedata, re, numpy as np
sys.path.insert(0, 'audio')
from dsp import SR, secs, t_axis, noise, lp, hp, bp, stereo, reverb, fade, write_wav
import sfx as S, trend as TR
from scipy.ndimage import uniform_filter1d
smooth = lambda x, w: uniform_filter1d(x.astype(np.float32), max(1, secs(w)), mode='nearest')
E = json.load(open('projects/ystt-short-ganaban/edl.json')); CL = E['clips']; D = E['end']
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
def wi(ci, word, nth=0, end=False):
    ws = [w for w in CL[ci]['words'] if norm(w['w']) == norm(word)]; w = ws[min(nth, len(ws) - 1)] if ws else None
    return (w['e'] if end else w['s']) if w else CL[ci]['t']
EL = lambda f: load(f'assets/sfx/eleven/{f}.mp3', ch=2); MT = lambda f: load(f'assets/sfx/sfxmint/_muestra/{f}.mp3', ch=2)
def nrm(x, db): x = x / (np.sqrt(np.mean(x ** 2)) + 1e-9); return x * 10 ** (db / 20)
shot = lambda name: next(c['t'] for c in CL if c['shot'] == name) - 0.12

# ---------- voz (entera, normalizada) ----------
v = load(E['voice']); fr = secs(0.03)
act = [v[i:i+fr] for i in range(0, len(v) - fr, fr)]; act = [f for f in act if np.sqrt(np.mean(f ** 2)) > 10 ** (-42 / 20)]
r = np.sqrt(np.mean(np.concatenate(act) ** 2)); v = v * 10 ** ((-19 - 20 * np.log10(r)) / 20)
add(np.tanh(v * 1.25) / 1.25, 0, 0, voice)
fr = secs(0.05); venv = np.repeat([np.sqrt(np.mean(voice[i:i+fr] ** 2)) for i in range(0, n, fr)], fr)[:n]
venv = smooth((venv > 10 ** (-45 / 20)), 0.35)

# ---------- tiempos ----------
T62 = wi(0, '1962', 0, True); TALT = wi(1, 'altavoz', 0, True); TPRO = wi(2, 'nada', 0, True) + 0.03
TGER = wi(3, 'Germania'); TCU = wi(4, 'centro') + 0.3; TIN = wi(4, 'dentro') - 0.1
TCASI = wi(5, 'pasa', 0, True) + 0.02; TFIR = wi(6, 'firmó'); T50 = wi(7, '1950', 0, True) + 0.05
TUK = wi(9, 'cayó'); TLIS = wi(10, 'lista'); TREAL1 = wi(11, 'verdad', 0, True) + 0.02; TCH = wi(14, 'Churchill') - 0.15; TWE = wi(15, 'escritor') - 0.15
TPQ = shot('porque'); TERR = wi(17, 'error') + 0.05; TDK = shot('dunkerque'); TALTO = wi(18, 'detenerse', 0, True) + 0.02
TB = shot('barcos'); TREAL2 = wi(20, 'verdad', 0, True) + 0.02; TAQ = wi(22, 'aquí', 0, True) + 0.02
TDI = shot('dilema'); TA = wi(24, 'Opción'); TBB = wi(25, 'Opción'); TPE = shot('pedido'); TS = wi(27, 'Síguenos'); TG = wi(27, 'guarda')

# ---------- música: Killers; baja en el «mundo normal», sube con los barcos ----------
mus = load('assets/music/historia/Killers.mp3', 0, D + 1, 2)[:n]
if len(mus) < n: mus = np.vstack([mus, np.zeros((n - len(mus), 2), np.float32)])
mus /= np.sqrt(np.mean(mus ** 2)) + 1e-9; mus *= 10 ** (-19 / 20)
env = np.ones(n, np.float32)
for a, b, l in [(TPQ, TDK, 0.35), (TAQ - 0.35, TAQ + 0.9, 0.05), (TPE, D, 0.7)]: env[secs(a):secs(b)] = l
env = smooth(env, 0.15); duck = 1 - 0.5 * np.clip(venv, 0, 1)
add(mus * (env * duck)[:, None], 0, -10)

# ---------- ambiente ----------
add(nrm(EL('marcha'), -30), shot('altavoz'), 0); add(nrm(EL('marcha'), -32), shot('invasion') + 1.5, 0)
add(nrm(MT('ambience-rain-03'), -24)[:secs(TB - TIN)], TIN, 0)
add(nrm(MT('owner-continuous-20260922-ocean-arriving-ships-composite'), -26)[:secs(TAQ - TDK)], TDK, 0)
add(S.roomtone(D, seed=5), 0, -36)

# ---------- efectos (siempre DESPUÉS de la palabra) ----------
SC = []  # ventanas de golpe libres del ducking
def hit(x, at, db, d=0.4): add(nrm(x, db), at, 0); SC.append((at, d))
add(TR.reverse_swell(0.5), 0.0, -18); hit(TR.boom(1.6, 0.9), 0.05, -16)                                  # gancho
hit(EL('sello'), T62 + 0.05, -14)                                                                         # 1962
add(nrm(EL('altavoz_marcha'), -21), TALT - 0.1, 0)                                                        # altavoz + himno
add(S.swish(0.5), wi(1, 'despertador'), -18)
hit(EL('sello'), TPRO, -14)                                                                                # PROHIBIDO
add(S.whoosh(0.8, pitch=0.7), TGER - 0.2, -14); hit(TR.boom(1.2, 1.1), TGER + 0.15, -18)                  # GERMANIA (cae el cartel)
add(TR.whoosh_up(1.2), TCU - 0.4, -16); hit(TR.braam(2.4, 0.8), TCU + 0.9, -17, 0.6)                       # cúpula
add(S.thunder(4.0), TIN + 0.2, -16)
hit(EL('sello'), TCASI, -12)                                                                               # ESTO CASI PASA
add(nrm(MT('paper-fabric-card-flip-06'), -24), TFIR, 0); hit(EL('sello'), T50, -14)                        # orden / 1950
add(TR.whoosh_up(0.8), wi(8, '300') - 0.3, -18); add(TR.tick_tock(1.2, 6.0), wi(8, '180'), -22)
add(S.whoosh(0.7, pitch=0.6), TUK, -16); hit(TR.boom(1.2, 0.9), TUK + 0.2, -18)                            # Inglaterra cayó
add(S.swish(0.5), TLIS, -16)
hit(EL('sello'), TREAL1, -12)                                                                              # ESTO PASÓ DE VERDAD
add(nrm(MT('paper-fabric-card-flip-06'), -22), wi(12, 'lista'), 0); add(nrm(MT('paper-fabric-card-flip-06'), -24), wi(12, 'lista') + 0.25, 0)
add(TR.tick_tock(1.0, 8.0), wi(13, 'nombres') - 0.4, -22)
add(S.pop(0.15), TCH, -14); add(S.pop(0.15, pitch=0.8), TWE, -14)
add(TR.tape_stop(0.5, 200), TPQ - 0.1, -16)                                                                # vuelta al mundo real
hit(TR.boom(1.0, 1.2), TERR, -18)
add(nrm(EL('marcha'), -30), wi(18, '300') + 0.4, 0)
hit(EL('sello'), TALTO, -12); add(TR.boom(1.0, 0.9), TALTO, -18)                                          # ALTO
for k in range(3): add(S.pop(0.15, pitch=1 + k * 0.1), wi(19, 'Tres') + k * 0.35, -16)
hit(EL('sello'), TREAL2, -12)
add(nrm(MT('old-car-horn-01'), -30), wi(21, 'botes'), 0)
add(TR.reverse_swell(0.6), TAQ - 0.6, -12); hit(EL('boom_reveal'), TAQ, -10, 0.8)                         # HOY VIVIRÍAS AQUÍ
add(TR.whoosh_up(0.5), TDI - 0.2, -14); add(S.pop(0.15), TA, -12); add(S.pop(0.15, pitch=0.8), TBB, -12)
add(TR.tick_tock(5.0, 2.0), TDI + 0.5, -20)
add(S.swish(0.5), TPE, -14); add(S.ding(1.0, pitch=1.3), TS + 0.9, -18); add(S.pop(0.15), TG + 0.6, -14)

# ---------- BALANCE: la voz manda ----------
bed = (10 ** (-2 / 20) - (10 ** (-2 / 20) - 10 ** (-12 / 20)) * np.clip(venv, 0, 1)).astype(np.float32)
for a, d in SC: bed[secs(a - 0.04):secs(a + d)] = np.maximum(bed[secs(a - 0.04):secs(a + d)], 10 ** (-5 / 20))
bed = smooth(bed, 0.06)
mix = mix * bed[:, None] + stereo(voice) * 10 ** (2 / 20)
from pedalboard import Pedalboard, Compressor, HighShelfFilter, LowShelfFilter
mix = Pedalboard([LowShelfFilter(cutoff_frequency_hz=90, gain_db=2.0), HighShelfFilter(cutoff_frequency_hz=7000, gain_db=1.5), Compressor(threshold_db=-18, ratio=2.5, attack_ms=8, release_ms=120)])(mix.T.astype(np.float32), SR).T
mix = fade(mix, 0.0, 0.6); mix = mix / (np.abs(mix).max() + 1e-9) * 0.89
write_wav(sys.argv[1], mix)
print('ok', round(D, 2))
