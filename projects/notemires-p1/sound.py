# Sonido de NO TE MIRES · Parte 1: narrador ElevenLabs cortado frase a frase, «Ábreme…» filtrado como detrás de una puerta, lluvia, alerta, golpes.
# música (Static Motion, K. MacLeod CC BY) con ducking, traqueteo del metro y efectos sincronizados a palabras.
# uso: python3 projects/circular-p2/sound.py salida.wav
import sys, json, subprocess, unicodedata, re, numpy as np
sys.path.insert(0, 'audio')
from dsp import SR, secs, t_axis, noise, lp, hp, bp, stereo, reverb, fade, write_wav
import sfx as S, trend as TR
from scipy.ndimage import uniform_filter1d
smooth = lambda x, w: uniform_filter1d(x.astype(np.float32), max(1, secs(w)), mode='nearest')
E = json.load(open('projects/notemires-p1/edl.json')); CL = E['clips']; D = E['end']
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

TARGET = -19.0
for c in CL:
    x = load(c['file'], c['s'], c['d'])
    act = [x[i:i+secs(0.03)] for i in range(0, len(x) - secs(0.03), secs(0.03))]; act = [f for f in act if np.sqrt(np.mean(f ** 2)) > 10 ** (-42 / 20)]
    r = np.sqrt(np.mean(np.concatenate(act) ** 2)) if act else 1e-3; g = TARGET - 20 * np.log10(r + 1e-9)
    x = fade(x * 10 ** (g / 20), 0.02, 0.05)
    if c['id'] == 'abreme':   # su voz detrás de la puerta: sin agudos, con cuerpo y un poco de sala
        x = lp(x, 1500) * 1.5; add(reverb(stereo(x), size=0.9, wet=0.3), c['t'], -1, vx); add(x * 0.0, c['t'], 0, voice); continue
    if c['id'] == 'alerta': x = np.tanh(bp(x, 250, 5000) * 1.6) / 1.4
    add(x, c['t'], 0, voice)
vtot = voice.copy(); i = secs(K('abreme')['t']); vtot[i:i + secs(K('abreme')['d'])] += 0.05
voice = np.tanh(voice * 1.25) / 1.25
fr = secs(0.05); venv = np.repeat([np.sqrt(np.mean(vtot[i:i+fr] ** 2)) for i in range(0, n, fr)], fr)[:n]
venv = smooth((venv > 10 ** (-45 / 20)), 0.35)

# ---------- tiempos clave ----------
OT = K('vota')['t'] - 0.15; ts = wi('hace', 'sonó'); tb = wi('parpadeo', 'parpadeó'); tpb = wi('siete', 'baja'); tv = K('vacio')['t']
tk = wi('toc', 'tocan'); tad = wi('mivoz', 'adentro'); tn = wi('cuarenta', 'nada'); tvd = wi('algo', 'vidrio'); te = wi('negra', 'espejo')
ED, AL = [c for c in CL if c['shot'] == 'edificio'][0]['t'] - 0.1, K('alerta')['t']

# ---------- música: Land of Phantoms (no usada en Circular) ----------
mus = load('assets/music/terror/Land_of_Phantoms.mp3', 6, D + 1, 2)[:n]
if len(mus) < n: mus = np.vstack([mus, np.zeros((n - len(mus), 2), np.float32)])
mus /= np.sqrt(np.mean(mus ** 2)) + 1e-9; mus *= 10 ** (-19 / 20)
env = np.ones(n, np.float32)
for a, b, l in [(tv - 0.1, tv + 0.8, 0.1), (tn - 0.1, tn + 1.0, 0.0), (wi('algo', 'vidrio', 0, True) - 0.3, wi('algo', 'vidrio', 0, True) + 0.8, 0.2), (OT - 0.05, OT + 0.9, 0.25)]:
    env[secs(a):secs(b)] = l
env = smooth(env, 0.12); duck = 1 - 0.55 * np.clip(venv, 0, 1)
add(mus * (env * duck)[:, None], 0, -11)

# ---------- ambiente: lluvia todo el video (más fuerte en el exterior), zumbido de pasillo ----------
rn = np.concatenate([S.rain(6.0, seed=26 + k, heavy=0.6) for k in range(int(D / 6) + 2)])[:n]; rn = rn if rn.ndim == 2 else stereo(rn)
renv = np.full(n, 0.45, np.float32); renv[secs(ED):secs(AL)] = 1.0; renv[secs(OT):] = 0.6; renv = smooth(renv, 0.3)
add(rn * renv[:, None], 0, -22); add(S.roomtone(D, seed=5), 0, -34); add(S.hum(D), 0, -38)
add(S.thunder(5.0), ED + 0.1, -12)

# ---------- efectos ----------
addh(TR.boom(1.8, 0.85), 0.02, -6); add(TR.reverse_swell(0.4), 0.0, -18); add(S.buzz(0.4), 1.2, -20)                  # gancho
add(TR.tape_stop(0.6, 200), ED - 0.1, -12); add(S.whoosh(0.8, pitch=0.6), ED, -12)                                      # HACE 5 HORAS
for k in range(6): add(TR.vibrate(0.6), ts + k * 0.06, -12 - k)
add(S.alarm(2.4), ts, -14); add(S.alarm(3.0, pitch=1.03), AL - 0.4, -12); addh(TR.braam(2.5, 0.9), AL, -9)              # alerta
add(S.ding(1.2, pitch=1.4), K('vecina')['t'] - 0.1, -16)
add(TR.reverse_swell(0.6), tb - 0.6, -10); addh(TR.boom(1.4, 1.1), tb, -8)                                              # parpadeó primero
add(TR.tick_tock(3.0, 2.3), K('siete')['t'], -12); add(S.ding(1.6, pitch=0.9), tpb, -12); add(S.swish(0.6), tpb + 0.1, -14)
addh(TR.braam(2.0, 0.7), tv, -7)                                                                                       # VACÍO
for w in ('espejo', 'ventana', 'tele'): add(S.swish(0.5), wi('regla1', w) + 0.1, -12); add(S.pop(0.15), wi('regla1', w) + 0.45, -16)
add(S.stamp(0.5), K('regla1')['t'], -10)
add(TR.heartbeat(4.0, 60, 75), K('dos')['t'], -16); add(S.blip(0.15, pitch=0.7), wi('dos', '19'), -12)
add(S.buzz(0.3), wi('negra', 'negra'), -14); add(TR.reverse_swell(0.5), te - 0.5, -10); addh(S.stinger(1.6, seed=9), te, -10)
for k in range(3): addh(S.knock(0.6, seed=62 + k), tk + k * 0.3, -9)                                                   # TOC TOC TOC
add(TR.reverse_swell(0.6), tad - 0.6, -9); addh(TR.boom(1.4, 1.1), tad, -7)                                            # aquí adentro
add(S.stamp(0.5), K('regla2')['t'], -10)
br = np.concatenate([lp(noise(secs(1.4), 70 + k, 'pink'), 700) * np.sin(np.linspace(0, np.pi, secs(1.4))) ** 2 for k in range(4)]).astype(np.float32) * 0.5
add(br, K('cuarenta')['t'] + 0.3, -16); add(TR.tick_tock(3.0, 6.0), K('cuarenta')['t'], -16)
for i in range(4): add(S.footstep(0.3, seed=80 + i), tn - 0.6 + i * 0.35, -18 - i * 2)
add(S.buzz(0.5), K('ernesto')['t'], -18); add(lp(noise(secs(2.5), 5, 'pink'), 2500) * 0.1, K('ernesto')['t'], -20)
for i in range(10): add(S.footstep(0.3, seed=90 + i), K('ernesto')['t'] + 0.4 + i * 0.75, -20)
add(TR.heartbeat(8.0, 80, 120), K('vela')['t'], -12)
addh(TR.boom(1.6, 1.0), wi('algo', 'vidrio', 0, True) + 0.02, -8)            # mano en el vidrio (capa pro abajo)
add(TR.whoosh_up(0.5), K('ab')['t'] - 0.3, -10); add(TR.tick_tock(4.5, 2.0), K('ab')['t'], -15); add(S.pop(0.15), K('ab')['t'], -12); add(S.pop(0.15, pitch=0.8), wi('ab', 'o'), -12)
add(TR.glitch_stutter(0.4, 11), OT, -9); add(S.swish(0.6), OT + 0.2, -10); addh(TR.boom(1.4, 1.0), OT + 0.7, -9)       # animación final
add(S.pop(0.15), OT + 1.2, -12); add(S.pop(0.15), OT + 1.7, -12); add(S.pop(0.15, pitch=0.8), OT + 1.95, -12)


# ---------- CAPA PRO: ElevenLabs (assets/sfx/eleven) + SFXMint CC0 (assets/sfx/sfxmint) ----------
EL = lambda f: load(f'assets/sfx/eleven/{f}.mp3', ch=2); MT = lambda f: load(f'assets/sfx/sfxmint/_muestra/{f}.mp3', ch=2)
def nrm(x, db): x = x / (np.sqrt(np.mean(x ** 2)) + 1e-9); return x * 10 ** (db / 20)
# gancho: cada apagón del espejo = glitch + golpe sub; al quedarse, riser → braam
for f in (0.95, 1.85, 2.7, 3.35): add(nrm(EL('glitch'), -20), f - 0.02, 0); add(TR.sub808(0.6, 0.85), f, -10)
add(nrm(EL('susurro'), -24), 0.6, 0); add(nrm(EL('riser')[-secs(1.6):], -22), 3.85 - 1.6, 0); add(nrm(EL('braam'), -15), 3.85, 0)
add(nrm(MT('ambience-rain-03'), -30), 0, 0)
add(nrm(MT('door-knock-01'), -14), tk - 0.05, 0)
add(nrm(EL('glitch'), -18), te - 0.22, 0); add(nrm(EL('susurro'), -20), te, 0)                      # cara detrás de tu hombro
add(nrm(EL('drone_latido'), -24), K('vela')['t'] - 0.5, 0)                                          # pasillo
TA = wi('algo', 'algo')
for k, dt in enumerate((-0.1, 0.45, 0.85)): add(nrm(EL('glitch'), -19), TA + dt - 0.02, 0); add(TR.sub808(0.5, 0.8), TA + dt, -12)
add(nrm(EL('riser'), -18), wi('algo', 'vidrio', 0, True) + 0.02 - 4.0, 0)
JS = wi('algo', 'vidrio', 0, True) + 0.02                                                                                      # ¡SUSTO!
add(nrm(EL('jumpscare'), -8), JS, 0); add(nrm(EL('grito'), -12), JS + 0.03, 0); add(nrm(EL('mano_vidrio'), -14), JS, 0); add(nrm(MT('glass-shatter-01'), -14), JS + 0.02, 0)
add(nrm(MT('tension-drone-01'), -26), K('ab')['t'], 0)
add(nrm(EL('glitch'), -16), OT - 0.02, 0)
# silencio total 0.25 s antes del susto (el contraste hace el miedo)
g0, g1 = secs(JS - 0.32), secs(JS - 0.02); mix[g0:g1] *= np.linspace(1, 0.08, g1 - g0)[:, None]
# master: compresión suave y brillo (pedalboard)

# ---------- BALANCE: la voz manda ----------
# sin voz: música y efectos casi completos (-2 dB). Con voz: bajan a -12 dB para que el guion se entienda.
# Los golpes de susto/suspenso quedan libres (fuertes) aunque haya voz.
bed = (10 ** (-2 / 20) - (10 ** (-2 / 20) - 10 ** (-12 / 20)) * np.clip(venv, 0, 1)).astype(np.float32)
for a, d in [(f, 0.35) for f in (0.95, 1.85, 2.7, 3.35)] + [(3.85, 0.8), (tb, 0.5), (tv, 0.7), (te, 0.5), (tk, 1.0), (tad, 0.5), (wi('algo', 'vidrio', 0, True) + 0.02, 0.3)]: bed[secs(a - 0.04):secs(a + d)] = 10 ** (-2 / 20)
bed = smooth(bed, 0.06)
mix = mix * bed[:, None] + (stereo(voice) + vx) * 10 ** (2 / 20)
from pedalboard import Pedalboard, Compressor, HighShelfFilter, LowShelfFilter
mix = Pedalboard([LowShelfFilter(cutoff_frequency_hz=90, gain_db=2.0), HighShelfFilter(cutoff_frequency_hz=7000, gain_db=1.5), Compressor(threshold_db=-18, ratio=2.5, attack_ms=8, release_ms=120)])(mix.T.astype(np.float32), SR).T

mix = fade(mix, 0.0, 0.4); mix = mix / (np.abs(mix).max() + 1e-9) * 0.89
write_wav(sys.argv[1], mix)
