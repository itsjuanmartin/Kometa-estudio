# Sonido del ejemplo 3: música de suspense (Static Motion) + efectos de tendencia (audio/trend.py) + ambiente (audio/sfx.py)
import sys, subprocess, numpy as np
sys.path.insert(0, 'audio')
from dsp import SR, secs, t_axis, noise, lp, bp, stereo, reverb, fade, normalize, write_wav, sine
import sfx as S, trend as TR
D = 34.5; n = secs(D); t = t_axis(n); mix = np.zeros((n, 2), np.float32)
def add(x, at, g):
    x = x if x.ndim == 2 else stereo(x); i = secs(at); m = min(len(x), n - i)
    if m > 0: mix[i:i+m] += x[:m] * 10 ** (g / 20)
raw = subprocess.run(['ffmpeg','-loglevel','error','-ss','40','-t',str(D),'-i','assets/music/terror/Static_Motion.mp3','-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout
mus = np.frombuffer(raw, np.float32).reshape(-1, 2).copy()[:n]; mus /= np.abs(mus).max() + 1e-9
env = np.ones(n, np.float32)
for a, b, l in [(0, 1.2, 0.0), (1.2, 2.8, 0.6), (24.55, 25.2, 0.0), (30.5, 30.7, 0.0)]: env[secs(a):secs(b)] = l     # silencios antes de los golpes
env = np.convolve(env, np.ones(secs(0.12)) / secs(0.12), 'same').astype(np.float32)
add(mus * env[:, None], 0, -10)
# ambiente del tren
rum = lp(noise(n, 2, 'brown'), 150); rum /= np.abs(rum).max(); add(rum * 0.6, 0, -14)
for k in np.arange(0.9, D - 1, 0.92):
    for d in (0, 0.11): add(S.hit(0.3, seed=int(k * 10), pitch=0.6) * 0.25, k + d, -22)
add(S.hum(D), 0, -32)
# 0:00 despertar: golpe grave + succión
add(TR.boom(1.8, 0.9), 0.05, -3); add(S.heartbeat(1.0, bpm=60), 0.4, -14)
# 0:03 andenes que pasan (whoosh) + detalle escondido (sutil)
for a in (2.85, 3.95): add(S.carpass(1.4), a, -12)
add(TR.reverse_swell(0.6), 3.9, -18)
# 0:06 megafonía: ding-dong + interferencia + braam al fijar la regla
add(S.ding(1.2, pitch=0.8), 5.85, -10); add(S.ding(1.2, pitch=0.67), 6.2, -10); add(TR.glitch_stutter(0.5), 5.9, -12); add(TR.glitch_stutter(0.4, 7), 7.5, -16)
add(TR.braam(3.0, 0.9), 8.0, -6)
# 0:09 móvil: vibración + notificaciones
add(TR.vibrate(0.55), 9.8, -8); add(TR.wa_pop(), 9.8, -10); add(TR.vibrate(0.55), 11.1, -8); add(TR.wa_pop(), 11.1, -10)
# 0:12 pasajeros: tic-tac sutil
add(TR.tick_tock(3.6, 2.0), 12.6, -18)
# 0:16 estaciones: whoosh por andén + 808 en cada número
for i, a in enumerate((16.35, 17.45, 18.55)): add(S.carpass(1.2), a - 0.1, -12); add(TR.sub808(0.9, 1 + i * 0.06), a, -7)
# 0:19 revisor: latido que acelera + clac + tape stop
add(TR.heartbeat(4.0, 70, 125), 19.6, -9)
add(S.hit(0.6, seed=5, pitch=1.4), 20.85, -3); add(TR.tape_stop(0.8), 20.9, -10); add(TR.boom(1.5, 1.1), 20.85, -6)
# 0:23 clac en el chaval: succión → silencio → golpe + apagón; móvil vibrando
add(TR.reverse_swell(1.0), 23.6, -8); add(S.hit(0.6, seed=6, pitch=1.5), 24.6, -2); add(TR.boom(1.8, 0.8), 24.6, -4); add(TR.tape_stop(0.6, 180), 24.62, -10)
add(TR.vibrate(2.0), 25.25, -6)
# 0:27 susurro de Amparo: golpe suave
add(S.stinger(3.0, seed=16), 27.5, -14)
# 0:30 ¿lo has visto?: rebobinado + golpe + whoosh al botón
add(TR.glitch_stutter(0.5, 11), 30.6, -8); add(TR.tape_stop(0.5, 400), 30.6, -12); add(TR.boom(1.8, 1.0), 30.75, -4); add(TR.whoosh_up(0.6), 32.6, -10); add(TR.wa_pop(), 32.85, -12)
mix = fade(mix, 0.0, 0.5); mix = normalize(mix, -1.0)
write_wav(sys.argv[1], mix)
