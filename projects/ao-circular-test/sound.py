import sys, numpy as np
sys.path.insert(0, '/home/user/Kometa-estudio/audio')
from dsp import SR, secs, t_axis, noise, lp, hp, bp, expdec, sine, stereo, reverb, fade, normalize, write_wav
import sfx as S
D = 11.0; n = secs(D); t = t_axis(n)
mix = np.zeros((n, 2), np.float32)
def add(x, at, g):
    x = x if x.ndim == 2 else stereo(x); i = secs(at); m = min(len(x), n - i); mix[i:i+m] += x[:m] * 10 ** (g / 20)
# train rumble (from 1.6s): low-passed noise + wheel clacks every ~0.9 s
rum = lp(noise(n, 1, 'brown') if True else noise(n,1), 160) ; rum = rum / (np.abs(rum).max() + 1e-9)
rum *= (0.8 + 0.2 * np.sin(2 * np.pi * 0.7 * t)); env = np.clip((t - 1.4) / 0.4, 0, 1) * np.clip((10.9 - t) / 0.5, 0, 1)
add(rum * env * 0.5, 0, -6)
for k in np.arange(1.9, 10.4, 0.92):
    for d in (0, 0.11): add(S.hit(0.3, seed=int(k*10), pitch=0.6) * 0.25, k + d, -18)
# drone: low minor dyad
dr = (sine(55, n) * 0.5 + sine(65.4, n) * 0.35 + sine(82.4, n) * 0.2) * (0.7 + 0.3 * np.sin(2*np.pi*0.15*t))
add(lp(dr, 300) * np.clip(t / 1.5, 0, 1) * np.clip((10.9 - t)/0.5, 0, 1), 0, -12)
# fluorescent hum in the car
add(S.hum(9.4) , 1.6, -26)
# cover hit
add(S.impact(2.5, seed=3, pitch=0.7), 0.0, -6)
# CLAC: hard metallic click + low thump + lights-off thunk
def clac():
    m = secs(1.2); x = hp(noise(m, 7), 2500) * expdec(m, 0.012) * 1.5 + bp(noise(m, 8), 1800, 5000) * expdec(m, 0.03)
    x += S._thump(m, 140, 40, 0.3, 0.2, 9) * 0.9
    return normalize(reverb(stereo(x), 1.4, 0.3, 3), -1)
add(clac(), 5.6 + 1.25, -2)
add(S.stinger(3.0, seed=16), 5.6 + 1.3, -10)
# footsteps of the Revisor (slow, heavy)
for k in np.arange(7.4, 9.8, 0.57): add(S.footstep(0.3, seed=int(k*7)), k, -14)
# final flicker + glitch
add(S.glitch(0.6), 5.6 + 4.55, -10)
add(S.riser(1.6, seed=5, pitch=0.6), 8.6, -16)
mix = fade(mix, 0.0, 0.4); mix = normalize(mix, -1.5)
write_wav(sys.argv[1], mix)
