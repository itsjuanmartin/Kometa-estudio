import sys, subprocess, numpy as np
sys.path.insert(0, '/home/user/Kometa-estudio/audio')
from dsp import SR, secs, t_axis, noise, lp, hp, bp, expdec, sine, stereo, reverb, fade, normalize, write_wav
import sfx as S
D = 25.0; n = secs(D); t = t_axis(n)
mix = np.zeros((n, 2), np.float32)
def add(x, at, g):
    x = x if x.ndim == 2 else stereo(x); i = secs(at); m = min(len(x), n - i); mix[i:i+m] += x[:m] * 10 ** (g / 20)
# música: The House of Leaves 95 s → 120 s
raw = subprocess.run(['ffmpeg','-loglevel','error','-ss','95','-t',str(D),'-i','assets/music/terror/The_House_of_Leaves.mp3','-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout
mus = np.frombuffer(raw, np.float32).reshape(-1, 2).copy(); mus = mus[:n]; mus /= np.abs(mus).max() + 1e-9
duck = np.ones(n, np.float32)
for a, b, lvl in [(0.0, 3.8, 0.55), (10.4, 13.2, 0.5), (13.2, 17.3, 0.6)]: duck[secs(a):secs(b)] = lvl
duck = np.convolve(duck, np.ones(secs(0.25)) / secs(0.25), 'same').astype(np.float32)
add(mus * duck[:, None], 0, -9)
# 1 · frenada: rumor + chirrido de frenos + chispas
u = np.clip(t / 3.6, 0, 1); rum = lp(noise(n, 2, 'brown'), 140); rum /= np.abs(rum).max(); add(rum * (1 - u) ** 1.5 * (t < 4.2), 0, -4)
sq = np.zeros(n, np.float32); m = secs(3.8); tt = t_axis(m); f = 3100 - 900 * tt / 3.8
sq[:m] = (np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.5 + bp(noise(m, 3), 2600, 4200) * 0.6) * np.clip(tt / 0.4, 0, 1) * np.clip((3.8 - tt) / 0.5, 0, 1)
add(reverb(stereo(sq), 1.8, 0.3, 4), 0.3, -15)
cr = hp(noise(secs(3.4), 5), 4000) * (np.random.default_rng(1).random(secs(3.4)) > 0.985); add(cr * 3, 0.4, -14)
add(S.hit(0.6, seed=4, pitch=0.5), 3.65, -6)
# 2 · puertas: pss + golpe
pss = bp(noise(secs(0.9), 7), 1200, 6000) * np.linspace(1, 0, secs(0.9)) ** 2; add(pss, 4.5, -12); add(S.hit(0.4, seed=8, pitch=0.7), 5.3, -14)
# estación: viento/zumbido de túnel desde que se abren
add(S.wind(16, seed=28), 4.6, -20); add(S.hum(16), 4.6, -30)
# 3/4 · aparece el doble: golpe de suspense; «tiene tu cara»: stinger
add(S.riser(2.2, seed=5, pitch=0.7), 8.6, -14)
add(S.impact(2.5, seed=3, pitch=0.6), 11.8, -5)
add(S.stinger(3.0, seed=16), 11.8, -12)
# 5 · móvil
add(S.phonebuzz(1.2), 13.25, -8); add(S.blip(0.12, pitch=1.4), 14.1, -14); add(S.blip(0.12, pitch=1.6), 15.8, -14)
# 6 · revisor: pasos pesados + pitido de puertas
for k in np.arange(17.7, 20.0, 0.58): add(S.footstep(0.3, seed=int(k * 7)), k, -10)
for k in np.arange(18.9, 25.0, 0.52):
    bb = sine(1950, secs(0.16)) * np.concatenate([np.ones(secs(0.13)), np.linspace(1, 0, secs(0.03))]); add(bb.astype(np.float32), k, -24)
add(S.impact(2.5, seed=9, pitch=0.8), 19.6, -9)
# 7 · cartas
add(S.whoosh(0.7, seed=1), 21.0, -10); add(S.hit(0.6, seed=12), 21.25, -8); add(S.clock(3.8, rate=2.0), 21.4, -16)
mix = fade(mix, 0.05, 0.6); mix = normalize(mix, -1.0)
write_wav(sys.argv[1], mix)
