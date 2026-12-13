"""audio/trend.py — efectos «de tendencia» para reels/shorts de terror, sintetizados (0 créditos, sin derechos de terceros).
boom (golpe grave tipo 'vine boom'), braam (bocina de tráiler), tape_stop (apagado de cinta), reverse_swell (succión antes del golpe),
heartbeat (latido acelerando), sub808 (808 distorsionado), wa_pop (notificación tipo mensajería, genérica), vibrate (móvil vibrando),
glitch_stutter, whoosh_up, shutter (foto), tick_tock."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from dsp import SR, secs, t_axis, noise, lp, hp, bp, expdec, sine, stereo, reverb, fade, normalize

def _sat(x, k=3.0): return np.tanh(x * k) / np.tanh(k)
def boom(dur=1.8, pitch=1.0):
    n = secs(dur); t = t_axis(n); f = 38 * pitch + 140 * pitch * np.exp(-t / 0.05)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.55); x[:secs(0.01)] += noise(secs(0.01), 1) * 0.6
    return normalize(reverb(stereo(_sat(x, 2.5)), 1.2, 0.18, 1), -1)
def braam(dur=3.0, pitch=1.0):
    n = secs(dur); t = t_axis(n); x = np.zeros(n, np.float32)
    for h, a in [(1, 1), (1.005, 0.8), (2, 0.5), (3, 0.3), (0.5, 0.6)]: x += a * np.sign(np.sin(2 * np.pi * 55 * pitch * h * t)) * 0.3
    x = lp(x, 900) * np.clip(t / 0.08, 0, 1) * np.exp(-t / 1.4)
    return normalize(reverb(stereo(_sat(x, 2)), 2.5, 0.35, 2), -1)
def tape_stop(dur=0.9, base=220):
    n = secs(dur); t = t_axis(n); f = base * (1 - t / dur) ** 2 + 20
    x = (np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.4 * np.sin(4 * np.pi * np.cumsum(f) / SR)) * (1 - t / dur)
    return normalize(stereo(lp(_sat(x, 2), 2000)), -2)
def reverse_swell(dur=1.4):
    n = secs(dur); x = bp(noise(n, 4), 300, 6000) * np.linspace(0, 1, n) ** 3; x += sine(110, n) * np.linspace(0, 1, n) ** 4 * 0.6
    return normalize(stereo(x), -2)
def heartbeat(dur=3.0, bpm0=70, bpm1=130):
    n = secs(dur); x = np.zeros(n, np.float32); tt = 0.0
    while tt < dur - 0.3:
        bpm = bpm0 + (bpm1 - bpm0) * tt / dur
        for d, a in [(0, 1), (0.16, 0.7)]:
            m = secs(0.25); tk = t_axis(m); hb = np.sin(2 * np.pi * (50 + 60 * np.exp(-tk / 0.03)) * tk) * np.exp(-tk / 0.07) * a
            i = secs(tt + d); k = min(m, n - i); x[i:i + k] += hb[:k]
        tt += 60 / bpm
    return normalize(stereo(lp(x, 400)), -1)
def sub808(dur=0.9, pitch=1.0):
    n = secs(dur); t = t_axis(n); f = 45 * pitch + 60 * np.exp(-t / 0.03)
    return normalize(stereo(_sat(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.4), 4)), -1)
def wa_pop():
    out = []
    for f, d in [(880, 0.07), (1320, 0.09)]:
        m = secs(d); tk = t_axis(m); out.append(np.sin(2 * np.pi * f * tk) * np.exp(-tk / 0.03))
    return normalize(stereo(np.concatenate(out)), -3)
def vibrate(dur=1.2):
    n = secs(dur); t = t_axis(n); gate = ((t % 0.5) < 0.35).astype(np.float32)
    x = (np.sin(2 * np.pi * 150 * t) + 0.5 * np.sign(np.sin(2 * np.pi * 75 * t))) * gate
    return normalize(stereo(lp(x, 600) * 0.8), -3)
def glitch_stutter(dur=0.5, seed=3):
    n = secs(dur); r = np.random.default_rng(seed); x = np.zeros(n, np.float32); i = 0
    while i < n: m = secs(0.02 + r.random() * 0.05); f = 200 + r.random() * 2000; k = min(m, n - i); x[i:i + k] = (np.sign(np.sin(2 * np.pi * f * t_axis(k))) * 0.5 + noise(k, int(r.random() * 99)) * 0.5) * (r.random() > 0.3); i += m
    return normalize(stereo(bp(x, 300, 8000)), -3)
def whoosh_up(dur=0.6):
    n = secs(dur); u = np.linspace(0, 1, n); x = bp(noise(n, 9), 400, 7000) * np.sin(np.pi * u) ** 2
    return normalize(stereo(x), -3)
def tick_tock(dur=3.0, rate=2.0):
    n = secs(dur); x = np.zeros(n, np.float32); k = 0
    while k / rate < dur - 0.05:
        m = secs(0.03); tk = t_axis(m); c = np.sin(2 * np.pi * (2400 if k % 2 == 0 else 1800) * tk) * np.exp(-tk / 0.006); i = secs(k / rate); x[i:i + m] += c[:max(0, min(m, n - i))]; k += 1
    return normalize(stereo(x), -6)
