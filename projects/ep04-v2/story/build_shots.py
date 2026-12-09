"""EP04 v2 pilot — shot list on the tightened voice (cuts land on key words). python3 story/build_shots.py"""
import json, os
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DUR = 91.6
SA_ = dict(lon=-60, lat=-18)
# (start, scene, params, transition, sfx)
L = [
 (0.00, 'globe', dict(keys=[dict(t=0, lon=40, lat=10, d=5.2), dict(t=1.9, lon=-60, lat=-18, d=3.6)]), None, [('whoosh', 0.0, -8), ('impact', 0.05, -12)]),
 (1.90, 'satMap', dict(split='out', borders=1, s0=0.8, s1=0.86), 'flash', [('glass', 0.0, -12)]),
 (3.00, 'photo', dict(img='protesta2', z=[1.1, 1.3], red=1, shake=0.0, stamps=[('CRISIS', 1350, 300, 0.45, -0.12)], credit='Foto: Valecorteselastra · CC BY-SA 4.0'), 'flash', [('hit', 0.0, -8), ('stamp', 0.45, -6)]),
 (4.80, 'slam', dict(s='NO.', size=420, under='protesta2'), None, [('impact', 0.0, -6)]),
 (6.20, 'satMap', dict(split='in', mergeAt=0.15, gold=2.0, borders=0.9, s0=0.82, s1=0.9), 'flash', [('riser', 0.0, -12), ('shimmer', 1.9, -10)]),
 (8.90, 'globe', dict(keys=[dict(t=0, lon=-60, lat=-18, d=3.2), dict(t=1.9, lon=-50, lat=-14, d=4.4)], gold=0.0, tag=('EL PAÍS MÁS GRANDE DEL PLANETA', 960, 140, 62, 0.4)), None, [('whoosh', 0.0, -10)]),
 (10.75, 'compare', dict(who='rusia', crown=0.4), 'flash', [('hit', 0.0, -6), ('ding', 0.4, -12)]),
 (11.85, 'photo', dict(img='planalto', z=[1.05, 1.3], fy=[0.5, 0.45], dark=0.15, tag=('¿Y EL PRESIDENTE?', 960, 140, 64, 0.3), credit='Foto: Senado Federal · CC BY 2.0'), None, [('whoosh', 0.0, -12)]),
 (14.50, 'slam', dict(s='TÚ.', size=460, col='#ffd21f'), None, [('impact', 0.0, -4)]),
 (14.95, 'photo', dict(img='sa_coast_night', z=[1.0, 1.25], fx=[0.45, 0.55], real=0.3, tag=('LUNES · 06:00', 960, 140, 70, 0.2), credit='NASA · Dominio público'), 'zoom', [('clock', 0.0, -18)]),
 (17.00, 'folder', dict(z0=0.85, z1=1.0), None, [('swish', 0.0, -10)]),
 (19.20, 'folder', dict(z0=1.0, z1=1.1, type=0.6, full=1), None, [('typewriter', 0.6, -8)]),
 (21.50, 'folder', dict(z0=1.1, z1=1.15, full=1, stampAt=0.25), None, [('stamp', 0.25, -4)]),
 (22.25, 'flags', dict(step=0.055, count=1), 'flash', [('counter', 0.0, -12)]),
 (23.05, 'flags', dict(step=0.0, merge=0.0), None, [('whoosh', 0.0, -10), ('shimmer', 0.3, -12)]),
 (23.95, 'passport', dict(), 'flash', [('stamp', 0.4, -8)]),
 (25.40, 'you', dict(img='casarosada', at=1.25, credit='Foto: Diego Delso · CC BY-SA 3.0'), None, [('riser', 0.0, -14), ('impact', 1.25, -8)]),
 (27.30, 'capitals', dict(), 'flash', [('pop', 0.15, -10), ('pop', 0.47, -10), ('pop', 0.79, -10), ('pop', 1.11, -10), ('pop', 1.43, -10), ('pop', 1.75, -10)]),
 (30.55, 'lang', dict(), None, [('whoosh', 0.0, -10)]),
 (31.55, 'money', dict(), None, [('counter', 0.0, -14)]),
 (32.75, 'photo', dict(img='maracana', z=[1.05, 1.35], fy=[0.5, 0.55], warm=1, tag=('LA SELECCIÓN MÁS TEMIDA', 960, 140, 66, 0.9), credit='Foto: Gobierno de Brasil · CC BY 3.0 BR'), 'flash', [('cheer', 0.0, -12), ('whistle', 0.9, -14)]),
 (35.50, 'bolivar', dict(name=1, z0=1.0, z1=1.15), 'dip', [('slowmo', 0.0, -12)]),
 (38.45, 'bolivar', dict(quote=1, z0=1.6, z1=1.8, fy=0.32, x=520), None, [('typewriter', 0.3, -12)]),
 (41.85, 'photo', dict(img='uyuni', z=[1.05, 1.22], filter='saturate(1.1) contrast(1.05)', tag=('LA ÚLTIMA DECISIÓN', 960, 140, 66, 0.4), credit='Foto: Christopher Crouzet · CC BY-SA 4.0'), 'dip', [('heartbeat', 0.2, -10), ('heartbeat', 1.2, -10)]),
 (44.85, 'photo', dict(img='earth_limb', z=[1.0, 1.25], fx=[0.6, 0.55], real=0.4, credit='NASA · Dominio público'), 'fade', [('riser', 0.8, -14)]),
 (47.10, 'globe', dict(keys=[dict(t=0, lon=-20, lat=0, d=6), dict(t=0.9, lon=-60, lat=-18, d=3.3)], lines=[0.6, None]), 'flash', [('whoosh', 0.0, -8)]),
 (48.55, 'route', dict(), None, [('swish', 0.0, -12)]),
 (50.95, 'counter', dict(), None, [('counter', 0.1, -10), ('ding', 2.2, -12)]),
 (53.90, 'overlay', dict(who='rusia', note='CASI DEL MISMO TAMAÑO', noteAt=0.7), 'flash', [('whoosh', 0.0, -8), ('hit', 0.5, -8)]),
 (55.45, 'overlay', dict(who='canada', note='CANADÁ: LA MITAD', noteAt=0.5), None, [('whoosh', 0.0, -8), ('hit', 0.4, -8)]),
 (56.65, 'overlay', dict(who='chus', note='CADA UNO: LA MITAD DE SUDAMÉRICA', noteAt=1.4), None, [('whoosh', 0.0, -8), ('whoosh', 0.35, -10), ('ding', 1.4, -12)]),
 (59.25, 'langMap', dict(), 'flash', [('pop', 0.2, -8), ('pop', 0.9, -8), ('shimmer', 2.3, -14)]),
 (63.30, 'card', dict(img='saopaulo', kicker='PÁGINA 2', title='LA GENTE'), 'whip', [('swish', 0.0, -6)]),
 (64.30, 'people', dict(solo=1), 'flash', [('counter', 0.3, -12)]),
 (67.19, 'people', dict(us=0.2, eu=2.7, note='MÁS QUE EE. UU.', noteAt=1.4), None, [('pop', 0.2, -10), ('ding', 1.4, -12), ('pop', 2.7, -10)]),
 (72.30, 'card', dict(img='bsas', kicker='CAPÍTULO 2', title='LA ECONOMÍA'), 'whip', [('swish', 0.0, -6), ('impact', 0.05, -12)]),
 (73.60, 'gdp', dict(), None, [('hit', 1.5, -10), ('hit', 2.05, -10), ('hit', 2.7, -10), ('hit', 3.2, -10), ('hit', 3.7, -10), ('hit', 4.1, -10), ('impact', 5.6, -10)]),
 (81.13, 'rank', dict(), 'flash', [('riser', 0.0, -14), ('ding', 1.2, -10)]),
 (85.33, 'perCapita', dict(), 'flash', [('blip', 0.1, -10), ('blip', 0.25, -10), ('blip', 0.4, -10), ('blip', 0.55, -10), ('hit', 1.3, -10)]),
 (87.98, 'table', dict(), None, [('footsteps', 0.9, -14), ('impact', 2.0, -12)]),
]
shots = []
for i, (st, sc, p, tr, fx) in enumerate(L):
    en = L[i + 1][0] if i + 1 < len(L) else DUR
    p = dict(p, scene=sc)
    shots.append(dict(id=f'v{i+1:03d}', start=st, end=en, scene=sc, params=p, bars='none', vignette=False,
                      **({'in': {'type': tr, 'dur': 0.2 if tr in ('flash', 'zoom') else 0.3}} if tr else {}),
                      sfx=[dict(at=a, name=n, gain=gn) for n, a, gn in fx]))
d = dict(title='EP04 v2 piloto', duration=DUR, shots=shots, music=[dict(start=0, end=DUR, mood='epic', intensity=0.75)], sfx=[])
json.dump(d, open(f'{P}/story/shots.json', 'w'), ensure_ascii=False, indent=1)
print(len(shots), 'shots, avg', round(DUR / len(shots), 2), 's')
