"""Mezcla de sonido de los vídeos largos: voz + sonido de los motores (re-cronometrado con los planos) + ambientes nuevos
+ efectos de rótulos y resaltes + música (Kevin MacLeod, CC BY) que se aparta cuando habla la voz."""
import os, sys, json, math, subprocess, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
HERE = os.path.dirname(os.path.abspath(__file__)); P = HERE + '/../..'
SR = 48000
sys.path.insert(0, P + '/comun'); from casco import Casco, campana
MS = HERE + '/build/motor_sr/'
MOTOR = {'venus': (MS + 'espacio-venus.wav', [(57.0, 60.5)]), 'centro': (MS + 'espacio-jupiter-centro.wav', [(61.2, 64.5)]),
         'pluton': (MS + 'espacio-pluton.wav', [(65.7, 68.5)]), 'tierra': (MS + 'espacio-tierra.wav', [(54.6, 57.5)]),
         'mercurio': (MS + 'espacio-mercurio.wav', [])}
def lee(f):
    sr, x = wavfile.read(f); x = x.astype(np.float32) / (32768 if x.dtype == np.int16 else 1)
    if x.ndim == 1: x = np.stack([x, x], 1)
    assert sr == SR, f; return x
def mp3(f, off=0., dur=None):
    cmd = ['ffmpeg', '-v', 'error', '-ss', str(off), '-i', f] + (['-t', str(dur)] if dur else []) + ['-ac', '2', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
bp = lambda x, lo, hi: sosfilt(butter(2, [lo, hi], 'band', fs=SR, output='sos'), x, axis=0)
lp = lambda x, fc: sosfilt(butter(2, fc, 'low', fs=SR, output='sos'), x, axis=0)
hp = lambda x, fc: sosfilt(butter(2, fc, 'high', fs=SR, output='sos'), x, axis=0)
def env(t, P): return np.interp(t, [a for a, b in P], [b for a, b in P])

def warp(src, ks, va, vb, mute=()):
    """lee el audio del motor en el instante T(v) con granos solapados (no cambia el tono; vale para cámara lenta o al revés)"""
    ks = np.array(ks, float); n0, n1 = int(va * SR), int(vb * SR); out = np.zeros((n1 - n0, 2), np.float32)
    G = 2048; hop = G // 2; win = np.hanning(G).astype(np.float32)[:, None]
    def T(v):
        if v <= ks[-1, 0]: return float(np.interp(v, ks[:, 0], ks[:, 1]))
        s = (ks[-1, 1] - ks[-2, 1]) / (ks[-1, 0] - ks[-2, 0]); return float(ks[-1, 1] + s * (v - ks[-1, 0]))
    gm = np.ones(len(src), np.float32)
    for a, b in mute: gm[int(a * SR):int(b * SR)] = 0
    for i in range(0, n1 - n0 - G, hop):
        c = int(T(va + (i + G / 2) / SR) * SR) - G // 2
        if c < 0 or c + G > len(src): continue
        out[i:i + G] += src[c:c + G] * win * gm[c:c + G, None]
    return out
def media(x, k):
    c = np.cumsum(np.concatenate([[0.], x])); i = np.arange(len(x)); a = np.clip(i - k // 2, 0, len(x)); b = np.clip(i + k // 2, 0, len(x)); return (c[b] - c[a]) / np.maximum(b - a, 1)
def ruido(n, seed): return np.random.default_rng(seed).normal(size=(n, 2)).astype(np.float32)

class Mezcla:
    def __init__(s, dur): s.N = int(dur * SR); s.dur = dur; s.t = np.arange(s.N) / SR; s.sfx = np.zeros((s.N, 2), np.float32); s.ui = np.zeros((s.N, 2), np.float32)
    def put(s, x, at, g=1., capa='sfx'):
        b = getattr(s, capa); i = int(at * SR)
        if x.ndim == 1: x = np.stack([x, x], 1)
        if i < 0: x = x[-i:]; i = 0
        L = min(len(x), s.N - i)
        if L > 0: b[i:i + L] += x[:L] * g
    # efectos sintetizados
    def boom(s, at, g=1.):
        L = int(2.4 * SR); k = np.arange(L) / SR; e = np.exp(-k / .5) * (1 - np.exp(-k / .01))
        x = np.sin(2 * np.pi * (32 + 60 * np.exp(-k / .08)) * k) * e * 1.4 + lp(ruido(L, 3)[:, 0], 160) * e * 3
        s.put(x * .5, at, g)
    def whoosh(s, at, d=.7, g=1., sube=True):
        L = int(d * SR); k = np.arange(L) / SR; u = k / d; e = (u if sube else 1 - u) ** 2 * np.sin(np.pi * np.minimum(1, u * 1.05)) ** .5
        x = bp(ruido(L, int(at * 10)), 500, 6000) * e[:, None] * .35; s.put(x, at - (d if sube else 0), g)
    def hit(s, at, g=1.):
        L = int(.8 * SR); k = np.arange(L) / SR
        x = (np.sin(2 * np.pi * (55 + 90 * np.exp(-k / .03)) * k) * 1.2 + hp(ruido(L, int(at * 7))[:, 0], 2500) * np.exp(-k / .04) * .8) * np.exp(-k / .18)
        s.put(x * .6, at, g)
    def tick(s, at, g=1.):
        L = int(.5 * SR); k = np.arange(L) / SR
        x = sum(np.sin(2 * np.pi * f * k) * gg * np.exp(-k / d) for f, gg, d in ((1760, .5, .12), (2640, .3, .08), (880, .3, .2)))
        s.put(x * .25, at, g, 'ui')
    def blip(s, at, g=1.):
        L = int(.35 * SR); k = np.arange(L) / SR; f = 600 + 900 * np.minimum(1, k / .06)
        s.put(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-k / .09) * .16, at, g, 'ui')
    def fuego(s, a, d, g=1.):
        L = int(d * SR); k = np.arange(L) / SR; e = np.sin(np.pi * k / d) ** .6
        x = lp(ruido(L, 11), 900) * 2.2 + bp(ruido(L, 12), 1500, 5000) * (np.random.default_rng(4).random((L, 1)) > .9985) * 6
        s.put(x * e[:, None] * .35, a, g)
    def viento(s, a, b, lo, hi, g, seed, raf=.4, rap=.25):
        L = int((b - a) * SR); k = np.arange(L) / SR; x = bp(ruido(L, seed), lo, hi)
        m = 1 + raf * np.sin(2 * np.pi * rap * k + seed) * np.sin(2 * np.pi * rap * .37 * k + 2 * seed)
        e = np.minimum(1, np.minimum(k / 1.2, (k[-1] - k) / 1.2 + 1e-3)); s.put(x * (m * e)[:, None] * g, a)
    def tintineo(s, a, b, n, g, seed):
        r = np.random.default_rng(seed)
        for i in range(n):
            at = r.uniform(a, b); L = int(.6 * SR); k = np.arange(L) / SR; f = r.uniform(2500, 6500)
            x = (np.sin(2 * np.pi * f * k) + .4 * np.sin(2 * np.pi * f * 2.7 * k)) * np.exp(-k / r.uniform(.05, .25)) * r.uniform(.2, 1)
            pan = r.uniform(-1, 1); s.put(np.stack([x * (1 - pan) * .5, x * (1 + pan) * .5], 1) * .08, at, g)

def mezcla(V):
    import importlib; sys.path.insert(0, HERE)
    import planos; G = importlib.import_module('guion_' + V)
    TL = json.load(open(f'{HERE}/../voz/{V}_tl.json')); dur = TL['dur']; M = Mezcla(dur)
    frase = lambda sub, d=0: next(f for f in TL['frases'] if f['a'] >= d - .01 and sub.lower() in f['texto'].lower())
    SH = planos.VIDEOS[V]
    # 1) voz (tratada) — ARIA va aparte en el vídeo 2
    vp = f'{HERE}/build/{V}_voz.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{HERE}/../voz/{V}_pista.wav', '-af',
                    'highpass=f=85,equalizer=f=140:t=q:w=1:g=1.5,equalizer=f=320:t=q:w=1.2:g=-3,equalizer=f=3500:t=q:w=1.0:g=3.5,highshelf=f=9000:g=2.5,deesser=i=0.4,acompressor=threshold=0.07:ratio=2.5:attack=10:release=180:makeup=1.8,alimiter=limit=0.95:level=false',
                    '-ar', str(SR), '-ac', '2', vp], check=True)
    voz = lee(vp)[:M.N]; voz = np.pad(voz, ((0, M.N - len(voz)), (0, 0))); voz = voz / (np.abs(voz).max() + 1e-9) * .80
    if hasattr(G, 'aria'): voz = voz + G.aria(M, SR)
    # 2) sonido de los motores, plano a plano
    cache = {}
    for i, (nom, src, op, ks) in enumerate(SH):
        if src not in MOTOR: continue
        if src not in cache: cache[src] = lee(MOTOR[src][0])
        seg = i + 1 < len(SH) and abs(SH[i + 1][3][0][0] - ks[-1][0]) < 1e-6
        va, vb = ks[0][0], ks[-1][0] + (planos.XF if seg else 0)
        x = warp(cache[src], ks, va, vb, MOTOR[src][1]); L = len(x); f = int(planos.XF * SR)
        x[:f] *= np.linspace(0, 1, f)[:, None] if i > 0 else 1; x[-f:] *= np.linspace(1, 0, f)[:, None] if seg else 1
        M.put(x, va, .85)
    # 3) ambientes nuevos (planos sin sonido propio) + respiración del casco
    rng = lambda n: next((ks[0][0], ks[-1][0]) for nm, s_, o, ks in SH if nm == n)
    resp = []
    def respirar(a, b, per=3.7, ins=1.1, esp=1.5):
        t = a + .3
        while t < b - 2.6: resp.append((t, ins, esp)); t += per
    for nm, src, op, ks in SH:
        a, b = ks[0][0], ks[-1][0]
        if src == 'marte':
            M.viento(a, b + .4, 300, 3500, .05, 31, .6, .18); respirar(a, b)
            for T0, g in ((8.0, 1.0), (14.0 + 2 * 4.5 / 3.71, .8)):
                if not (ks[0][1] <= T0 <= ks[-1][1]): continue
                v = float(np.interp(T0, [k[1] for k in ks], [k[0] for k in ks])); M.boom(v, .5 * g); M.put(lp(ruido(int(.9 * SR), 8), 1200) * np.exp(-np.arange(int(.9 * SR)) / SR / .2)[:, None] * .5 * g, v)
        elif src == 'mundos':
            fn = op['fn']
            if fn.startswith(('saturno', 'urano', 'tierra', 'marte', 'neptuno_globo')):
                M.put(lp(ruido(int((b - a) * SR), 41), 90) * 1.2 * np.minimum(1, np.minimum(np.arange(int((b - a) * SR)) / SR / 1.5, ((b - a) - np.arange(int((b - a) * SR)) / SR) / 1.5 + .01))[:, None], a)
                respirar(a, b, 4.2)
            if fn == 'saturno_anillos': M.tintineo(a, b, 70, 1.0, 5)
            if fn.endswith('_nubes'): M.viento(a, b + .4, 200, 2500, .16, 51 + len(fn), .5, .3); respirar(a, b, 3.3, 1.0, 1.3)
            if fn == 'neptuno_viento': M.viento(a, b + .4, 120, 4000, .45, 61, .7, .9); M.boom(a + .2, .8); respirar(a, b, 2.6, .8, 1.0)
            if fn == 'neptuno_diamantes': M.viento(a, b + .4, 150, 1800, .12, 62, .4, .3); M.tintineo(a, b, 90, 1.3, 7); respirar(a, b, 3.4)
        elif src == 'fila':
            M.put(lp(ruido(int((b - a) * SR), 77), 70) * .9, a)
    # sin respiración: distraía de la voz
    # 4) efectos de rótulos, resaltes y momentos especiales
    M.boom(.6, .9); M.whoosh(.6, .9, .7)
    for c, *_ in G.CAPS:
        if c in TL['marcas']: M.whoosh(TL['marcas'][c] + .1, .8, .9)
    for c, ic, nom, val, sub in G.SCORE: M.tick(frase(sub, TL['marcas'].get(c, 0))['a'], 1.)
    for sub, *_ in G.CARDS: M.blip(frase(sub)['a'], 1.)
    for t0, t1, kf, lab in G.RESALTES: M.whoosh(t0, 1.0, .8, False); M.boom(t0, .7)
    for lab, sub, d in G.ESPECIALES:
        a = frase(sub)['a']
        if 'INFIERNO' in lab: M.boom(a, 1.4); M.fuego(a - .2, 3.5, 1.2)
        elif 'NO' in lab: M.hit(a, 1.3); M.boom(a, .6)
        else: M.whoosh(a, 1.2, .5); M.put(campana(1.0, SR, 0, .12)[:int(1.0 * SR)], a + .1, 1., 'ui')
    for sub, d in getattr(G, 'DRAMA', []):
        a = frase(sub)['a']; M.boom(a, 1.0); M.put(lp(ruido(int(d * SR), 90), 60) * 3 * np.sin(np.pi * np.arange(int(d * SR)) / SR / d)[:, None], a)
    for k, nm in enumerate(('i_f1', 'i_f2', 'i_f3', 'i_f4')):
        try: M.hit(rng(nm)[0], 1.1)
        except StopIteration: pass
    for c in G.CTAS:
        a = c[0] if isinstance(c[0], float) else frase(c[0])['a']
        M.whoosh(a + .05, .5, .6); M.hit(a + 1.5, .35); M.ui += campana(dur, SR, a + 1.55, .28).astype(np.float32)
    for t0, t1, kf, lab in G.RESALTES:
        if kf is None: M.put(lp(ruido(int((t1 - t0) * SR), 66), 400) * .0, t0)
    # 4b) momentos sin voz: que siempre pase algo en el sonido
    for sv in TL['sv']:
        i, a, b = sv['id'], sv['a'], sv['b']
        if i == 'alarma':
            for k in range(6):
                L = int(.28 * SR); kk = np.arange(L) / SR
                x = np.sign(np.sin(2 * np.pi * 880 * kk)) * .5 + np.sin(2 * np.pi * 1320 * kk) * .5; x = lp(x, 3000) * np.minimum(1, np.minimum(kk / .01, (kk[-1] - kk) / .02 + .001))
                M.put(x * .22, a + .25 + k * .6, 1., 'ui')
            M.put(lp(ruido(int((b - a + .5) * SR), 91), 120) * 1.5, a)
        elif i.startswith('cae_'):
            M.whoosh(a + .1, 1.4, 1.0, False); M.viento(a, b, 250, 5000, .14, int(a), .5, .7)
        elif i == 'valvula':
            L = int(1.6 * SR); kk = np.arange(L) / SR; M.put(hp(ruido(L, 92), 3000) * (np.exp(-kk / .5) * .5)[:, None], a + .2); M.hit(a + .2, .3)
        elif i in ('vuelo_titan', 'ciudad_venus', 'tunel_europa'):
            M.viento(a, b + .5, 150, 3000, .12, int(a) + 5, .6, .25)
        elif i == 'tierra_vuelve':
            M.whoosh(a + .6, 1.2, 1.0); M.boom(a + .6, .5)
        elif i in ('salto_marte', 'salto_pluton', 'golpe_jupiter', 'anillos_saturno', 'viento_neptuno', 'visor_tierra', 'flashes', 'intro', 'pantalla_final'):
            pass
    sinvoz = np.zeros(M.N, np.float32)
    for sv in TL['sv']: sinvoz[int(sv['a'] * SR):int(sv['b'] * SR)] = 1
    sinvoz = media(sinvoz, int(1.2 * SR))
    # 5) música: tramos con fundidos, apartándose bajo la voz
    mus = np.zeros((M.N, 2), np.float32)
    for a, b, nm, off, g in G.MUSICA:
        x = mp3(f'{HERE}/musica/{nm}.mp3', off, b - a + 3)
        L = min(len(x), M.N - int(a * SR)); x = x[:L]; k = np.arange(L) / SR; d = b - a
        e = np.minimum(1, k / 2.5) * np.clip((d + 1.2 - k) / 2.4, 0, 1); mus[int(a * SR):int(a * SR) + L] += x * e[:, None] * g
    vv = np.abs(voz).mean(1); k = int(.25 * SR); vv = media(vv, k); du = np.clip(vv / (np.percentile(vv, 95) + 1e-9), 0, 1)
    du = media(du, int(.4 * SR))
    mus *= ((1 - .80 * du) * (.20 + .14 * sinvoz))[:, None]
    sfx = M.sfx / (np.percentile(np.abs(M.sfx), 99.9) + 1e-9) * .34 * (1 - .65 * du)[:, None]
    out = voz + sfx + M.ui * .9 + mus
    out = np.tanh(out * .9) / .9
    out *= env(M.t, [(0, 0), (.05, 1), (dur - 1.5, 1), (dur, 0)])[:, None]
    wavfile.write(f'{HERE}/build/{V}_audio.wav', SR, (np.clip(out, -1, 1) * 32767).astype(np.int16)); print('audio', V, round(dur, 1), 's')
