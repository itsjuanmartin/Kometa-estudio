"""Builds story/shots.json for EP04 (¿Y si toda Sudamérica fuera un solo país?). Run: python3 projects/ep04-sudamerica/story/build_shots.py"""
import json, os
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = json.load(open(os.path.join(P, 'timeline', 'sentences.json')))
cfg = json.load(open(os.path.join(P, 'config.json'))); DUR = cfg['duration']
s = lambda k, dt=0.0: ('s', k, dt)
PH = os.path.join(P, 'assets', 'photos')
def ph(key, at, dur, cap, credit):
    return dict(rphoto=dict(key=key, at=at, dur=dur, cap=cap, credit=credit)) if os.path.exists(os.path.join(PH, key + '.jpg')) else {}
FACE = lambda **kw: dict({'scene': 'face', 'talk': True, **kw})
Z = lambda a=1.0, b=1.08, **kw: dict(z0=a, z1=b, **kw)

PLAN = [
  # ---------- HOOK ----------
  (0,  dict(scene='hookMap', labels=0.1, crisis=0.6, cam=Z(1.0, 1.08), sfx=[(0.05, 'impact', -10)], amb=('waves', -28))),
  (1,  dict(scene='hookMap', labels=False, crisis=-9, no=0.2, cam=Z(1.05, 1.0), sfx=[(0.2, 'hit', -8)])),
  (2,  dict(scene='hookMap', labels=False, merge=s(2, 1.0), union=s(2, 2.6), cam=Z(1.0, 1.1), sfx=[(s(2, 1.0), 'riser', -12), (s(2, 2.6), 'shimmer', -12)])),
  (3,  dict(scene='hookMap', merged=True, union=-9, big=0.2, cam=Z(1.1, 1.18), sfx=[(0.2, 'stinger', -8)])),
  (4,  dict(scene='wakeUp', up=s(4, 1.6), phone=0.4, ex=[(0, 'shocked')], cam=Z(1.0, 1.06), sfx=[(0.4, 'phonering', -14)])),
  (5,  dict(scene='wakeUp', up=-9, you=0.05, ex=[(0, 'shocked')], cam=Z(1.15, 1.25, fx=760, fy=560), sfx=[(0.05, 'hit', -8)])),
  (6,  dict(scene='desk', clock=True, folder=s(6, 3.5), ex=[(0, 'neutral'), (s(6, 3.5), 'surprised')], cam=Z(1.0, 1.1), sfx=[(s(6, 3.5), 'whoosh', -12)], amb=('roomtone', -28))),
  (7,  dict(scene='desk', folder=-9, i1=s(7, 0.05), i2=s(8, 0.05), i3=s(9, 0.05), i4=s(10, 1.0), ex=[(0, 'neutral'), (s(10, 1.0), 'smirk')], cam=Z(1.0, 1.04), sfx=[(s(7, 0.05), 'pop', -10), (s(8, 0.05), 'pop', -10), (s(9, 0.05), 'pop', -10), (s(10, 1.0), 'ding', -8)])),
  (11, dict(scene='agenda', a=s(11, 2.2), b=s(11, 3.3), c=s(11, 4.5), d=s(11, 6.0), cam=Z(1.0, 1.06), sfx=[(s(11, 2.2), 'pop', -12), (s(11, 3.3), 'pop', -12), (s(11, 4.5), 'pop', -12), (s(11, 6.0), 'pop', -12)])),
  (12, dict(scene='agenda', a=-9, b=-9, c=-9, d=-9, lock=s(12, 2.0), cam=Z(1.06, 1.12), sfx=[(s(12, 2.0), 'stamp', -8)])),
  (13, FACE(expr='smirk', cam=Z(1.0, 1.12))),
  # ---------- POWER ----------
  (14, dict(scene='desk', folder=0.2, ex=[(0, 'smile')], cam=Z(1.0, 1.06))),
  (15, dict(scene='hookMap', labels=0.3, cam=Z(1.0, 1.06), sfx=[(0.1, 'swish', -12)], amb=('waves', -30))),
  (16, dict(scene='sizeCompare', a=0.3, crown=s(16, 3.0), cam=Z(1.0, 1.04), sfx=[(0.3, 'pop', -10)])),
  (17, dict(scene='sizeCompare', a=-9, b=0.05, c=s(18, 0.05), dd=s(19, 0.05), cam=Z(1.04, 1.0), sfx=[(0.05, 'pop', -10), (s(18, 0.05), 'pop', -10), (s(19, 0.05), 'pop', -10)])),
  (20, dict(scene='sizeCompare', a=-9, b=-9, c=-9, dd=-9, crown=-9, lang=s(20, 2.0), cam=Z(1.0, 1.08, fx=470, fy=520), sfx=[(s(20, 2.0), 'blip', -12)])),
  (21, dict(scene='popBars', a=s(22, 0.3), b=s(23, 0.3), c=s(24, 0.3), cam=Z(1.0, 1.04), sfx=[(0.05, 'swish', -12), (s(22, 0.3), 'pop', -10), (s(23, 0.3), 'pop', -10), (s(24, 0.3), 'pop', -10)])),
  (25, dict(scene='gdp', sa=s(26, 4.0), rank=s(27, 0.8), cam=Z(1.0, 1.04), sfx=[(s(26, 4.0), 'ding', -8), (s(27, 0.8), 'stamp', -8)])),
  (28, dict(scene='perCapita', far=s(28, 1.8), cam=Z(1.0, 1.04), sfx=[(s(28, 1.8), 'stamp', -8)])),
  (29, dict(scene='summit', seat=s(30, 0.1), lbl='DONDE SE DECIDE EL MUNDO', cam=Z(1.0, 1.08), amb=('murmur', -28), sfx=[(s(30, 0.1), 'whoosh', -14)])),
  (31, dict(scene='resources', merge=0.85, icons=[dict(k='oil', ll=[-66, 7], at=s(32, 0.5), label='PETRÓLEO')], side=['VENEZUELA', 'Nº 1 EN RESERVAS'], sideAt=s(32, 1.2), cam=Z(1.0, 1.05), amb=('waves', -30), sfx=[(s(32, 0.5), 'pop', -10)])),
  (33, dict(scene='resources', merge=0.85, lith=s(33, 2.0), icons=[dict(k='lithium', ll=[-66.5, -23.5], at=s(33, 2.4), s=0.8)], side=['TRIÁNGULO DEL LITIO', '+ DE LA MITAD DEL MUNDO'], sideAt=s(33, 3.0), side2='MÓVILES · COCHES ELÉCTRICOS', side2At=s(34, 0.2), cam=Z(1.0, 1.06), sfx=[(s(33, 2.4), 'pop', -10), (s(34, 0.2), 'blip', -12)])),
  (36, dict(scene='resources', merge=0.85, icons=[dict(k='copper', ll=[-70, -24], at=0.4, label='COBRE')], side=['CHILE', '¼ DEL COBRE MUNDIAL'], sideAt=0.9, cam=Z(1.0, 1.05), sfx=[(0.4, 'pop', -10)])),
  (37, dict(scene='resources', merge=0.85, icons=[dict(k='soy', ll=[-55, -14], at=s(37, 1.5)), dict(k='coffee', ll=[-46, -20], at=s(37, 2.1)), dict(k='beef', ll=[-52, -5], at=s(37, 2.9))], side=['BRASIL', 'Nº 1 EN SOJA, CAFÉ Y CARNE'], sideAt=0.5, cam=Z(1.0, 1.05), sfx=[(s(37, 1.5), 'pop', -10), (s(37, 2.1), 'pop', -10), (s(37, 2.9), 'pop', -10)])),
  (38, dict(scene='resources', merge=0.85, amazon=s(39, 0.3), icons=[dict(k='water', ll=[-49, 1], at=s(39, 2.0))], side=['RÍO AMAZONAS', '≈ 1/5 DEL AGUA DULCE'], sideAt=s(39, 2.4), side2='TÚ TENDRÍAS EL GRIFO', side2At=s(40, 3.0), cam=Z(1.0, 1.06), amb=('rain', -30), sfx=[(s(39, 0.3), 'splash', -14), (s(40, 3.0), 'ding', -10)])),
  (41, dict(scene='army', lbl=s(41, 3.0), vs=s(42, 0.2), cam=Z(1.0, 1.06), amb=('wind', -30), sfx=[(0.3, 'footsteps', -16), (s(41, 3.0), 'stamp', -8)])),
  (43, dict(scene='recap', at=s(44, 0.3), step=1.4, ring=s(45, 0.5), cam=Z(1.0, 1.06), amb=('roomtone', -28), sfx=[(s(45, 0.5), 'phonering', -14)])),
  (46, dict(scene='call', q='¿DÓNDE PONEMOS LA CAPITAL?', qAt=0.4, mt=True, ex=[(0, 'surprised')], cam=Z(1.0, 1.06), sfx=[(0.4, 'pop', -12)])),
  # ---------- CAPITAL ----------
  (48, dict(scene='capital', easy=0.1, notEasy=s(49, 0.05), q=-9, cam=Z(1.0, 1.04), amb=('waves', -30), sfx=[(s(49, 0.05), 'stamp', -8)])),
  (50, dict(scene='capital', cities=[dict(c='buenosaires', label='BUENOS AIRES', at=0.1, angry=s(50, 1.4)), dict(c='saopaulo', label='SÃO PAULO', at=s(51, 0.1), angry=s(51, 2.5), dx=40), dict(c='bogota', label='BOGOTÁ', at=s(52, 0.1)), dict(c='lima', label='LIMA', at=s(52, 0.6), angry=s(52, 2.0), dx=-60)], q=0.1, cam=Z(1.0, 1.06), sfx=[(s(50, 1.4), 'buzz', -14), (s(51, 2.5), 'buzz', -14), (s(52, 2.0), 'buzz', -14)])),
  (53, FACE(expr='thinking', cam=Z(1.0, 1.1))),
  (54, dict(scene='brasilia', empty=True, build=99, date='AÑOS 50 · BRASIL', lbl='RÍO EN LA COSTA… EL INTERIOR, VACÍO', lblAt=2.0, cam=Z(1.0, 1.06), amb=('wind', -28))),
  (55, dict(scene='brasilia', build=s(56, 0.5), bd=7, months=s(57, 2.0), **ph('brasilia', s(57, 0.3), 3.6, 'Construcción de Brasilia · 1959', 'Foto: autor desconocido · dominio público'), cam=Z(1.0, 1.08), sfx=[(s(56, 0.5), 'riser', -14), (s(57, 2.0), 'stamp', -8)])),
  (58, dict(scene='brasilia', build=-20, bd=1, lbl='CAPITAL DESDE 1960', lblAt=s(59, 0.5), sky='golden', cam=Z(1.06, 1.14), sfx=[(s(59, 0.5), 'ding', -10)])),
  (60, dict(scene='capital', cities=[dict(c='iguazu', label='CAPITAL NUEVA', at=s(61, 0.5), col='#2a8a4a')], cam=Z(1.0, 1.0, punch=[dict(at=s(61, 0.5), z=1.8, fx=830, fy=760, d=1.2)]), sfx=[(s(61, 0.5), 'pop', -8)])),
  (61, dict(scene='iguazu', city=s(61, 3.0), flags=0.6, **ph('iguazu', s(62, 0.0), 3.4, 'Cataratas del Iguazú', 'Foto: W. Bulach · CC BY-SA 4.0 · Wikimedia Commons'), cam=Z(1.0, 1.06), amb=('waves', -24))),
  (63, dict(scene='sign', at=0.1, next=s(64, 1.5), cam=Z(1.0, 1.08), amb=('roomtone', -28), sfx=[(0.1, 'swish', -14), (s(64, 1.5), 'stamp', -8)])),
  # ---------- LANGUAGE ----------
  (65, dict(scene='call', q='¿EN QUÉ IDIOMA HABLAMOS?', qAt=0.3, mt=True, ex=[(0, 'worried')], cam=Z(1.0, 1.06), sfx=[(0.3, 'pop', -12)])),
  (67, FACE(expr='smirk', lbl='AQUÍ ESTÁ LA TRAMPA', lblAt=0.2, cam=Z(1.0, 1.12))),
  (68, dict(scene='langMap', es=0.3, pt=s(69, 0.5), half=s(69, 2.5), cam=Z(1.0, 1.04), amb=('waves', -30), sfx=[(s(69, 0.5), 'whoosh', -12), (s(69, 2.5), 'ding', -10)])),
  (70, dict(scene='langMap', es=-9, pt=-9, oth=s(70, 2.5), cam=Z(1.0, 1.06), sfx=[(s(70, 2.5), 'pop', -12), (s(70, 3.0), 'pop', -12), (s(70, 3.5), 'pop', -12), (s(70, 4.0), 'pop', -12)])),
  (71, dict(scene='dilemma', a=0.1, b=s(72, 0.1), both=s(73, 1.5), cam=Z(1.0, 1.04), sfx=[(s(72, 0.1), 'pop', -10), (s(73, 1.5), 'ding', -8)])),
  (74, dict(scene='kids', b1=s(75, 2.0), b2=s(75, 3.2), lbl='YA SE ENTIENDEN BASTANTE', lblAt=s(76, 0.3), cam=Z(1.0, 1.06), amb=('city', -30), sfx=[(s(75, 2.0), 'pop', -12), (s(75, 3.2), 'pop', -12)])),
  # ---------- COMMENT ASK ----------
  (78, dict(scene='vote', a=s(79, 1.5), b=s(79, 3.2), later=s(81, 0.5), ex=[(0, 'smile')], cam=Z(1.0, 1.04), sfx=[(s(79, 1.5), 'pop', -8), (s(79, 3.2), 'pop', -8), (s(80, 0.3), 'ding', -10)])),
  # ---------- MONEY ----------
  (82, FACE(expr='worried', cam=Z(1.0, 1.15), sfx=[(0.2, 'heartbeat', -14)])),
  (84, dict(scene='coins', at=0.2, step=0.55, title='EL DINERO', ecu=s(85, 6.5), cam=Z(1.0, 1.05), sfx=[(0.2, 'counter', -12), (s(85, 6.5), 'stamp', -8)])),
  (86, dict(scene='inflation', at=s(86, 2.5), pct=s(86, 6.0), tag=s(87, 0.2), tag2=s(87, 2.3), cam=Z(1.0, 1.04), sfx=[(s(86, 6.0), 'stamp', -8), (s(87, 2.3), 'hit', -10)])),
  (89, FACE(expr='confused', cam=Z(1.0, 1.12))),
  (90, dict(scene='euro', split=s(91, 2.2), crisis=s(92, 0.5), crowd=s(93, 0.2), cam=Z(1.0, 1.06), sfx=[(s(91, 2.2), 'glass', -12), (s(92, 0.5), 'stamp', -8)], amb=('murmur', -30))),
  (94, dict(scene='surCoin', at=s(95, 0.5), idea=s(97, 0.1), cam=Z(1.0, 1.08), sfx=[(s(95, 0.5), 'shimmer', -10), (s(97, 0.1), 'stamp', -8)])),
  (98, dict(scene='plan', a=s(98, 1.5), b=s(99, 0.2), old=s(100, 0.0), kids=s(101, 0.3), cam=Z(1.0, 1.04), sfx=[(s(98, 1.5), 'pop', -10), (s(99, 0.2), 'pop', -10)])),
  # ---------- FOOTBALL ----------
  (102, FACE(expr='smirk', cam=Z(1.0, 1.12))),
  (104, dict(scene='jersey', stars=s(109, 0.5), br=s(106, 0.2), ar=s(107, 0.1), uy=s(108, 0.1), none=s(110, 0.2), cam=Z(1.0, 1.06), amb=('cheer', -26), sfx=[(0.1, 'whistle', -12), (s(106, 0.2), 'pop', -10), (s(107, 0.1), 'pop', -10), (s(108, 0.1), 'pop', -10), (s(109, 0.5), 'shimmer', -10)])),
  (111, FACE(expr='worried', cam=Z(1.0, 1.14))),
  (112, dict(scene='worldCup', merge=s(113, 0.2), one=s(114, 0.0), cam=Z(1.0, 1.06), sfx=[(s(113, 0.2), 'whoosh', -12), (s(114, 0.0), 'hit', -8)])),
  (115, dict(scene='overStamps', a=s(116, 0.1), b=s(117, 0.1), c=s(118, 0.1), cam=Z(1.0, 1.06), amb=('cheer', -30), sfx=[(s(116, 0.1), 'stamp', -8), (s(117, 0.1), 'stamp', -8), (s(118, 0.1), 'stamp', -8)])),
  (119, dict(scene='lineup', gk=s(120, 1.0), gkq=s(120, 1.5), df=s(120, 5.0), mf=s(121, 0.5), fw=s(122, 0.6), best=s(123, 0.3), cam=Z(1.0, 1.04), amb=('cheer', -30), sfx=[(s(120, 1.0), 'pop', -10), (s(121, 0.5), 'pop', -10), (s(122, 0.6), 'pop', -10), (s(123, 0.3), 'ding', -8)])),
  (124, dict(scene='protest', crisis=s(126, 2.0), cam=Z(1.0, 1.06), amb=('murmur', -22), sfx=[(s(126, 2.0), 'stamp', -8)])),
  (127, FACE(expr='shocked', cam=Z(1.15, 1.3), sfx=[(0.1, 'hit', -8)])),
  # ---------- HISTORY ----------
  (128, dict(scene='book', open=s(130, 2.0), tried=s(132, 0.4), cam=Z(1.0, 1.1), amb=('roomtone', -28), sfx=[(s(130, 2.0), 'swish', -12), (s(132, 0.4), 'stamp', -8)])),
  (133, dict(scene='granColombia', date='1819', gran=s(134, 3.0), lbl='LA GRAN COLOMBIA', lblAt=s(134, 3.5), bol=0, **ph('bolivar', s(134, 0.3), 3.2, 'Simón Bolívar · José Gil de Castro, c. 1823', 'Pintura: dominio público · Wikimedia Commons'), cam=Z(1.0, 1.06), sfx=[(s(134, 3.0), 'shimmer', -10)])),
  (136, dict(scene='congress', lbl='PANAMÁ · 1826', lblAt=s(137, 0.3), cam=Z(1.0, 1.06), amb=('roomtone', -28))),
  (139, dict(scene='congress', empty=s(140, 0.6), sad=s(141, 0.5), cam=Z(1.05, 1.15), sfx=[(s(140, 0.6), 'stamp', -8)])),
  (142, dict(scene='breakup', date='1830', shatter=s(142, 2.2), cam=Z(1.0, 1.06), sfx=[(s(142, 2.2), 'glass', -10)])),
  (143, FACE(who='bolivar', bg='sepia', expr='sad', talk=False, cam=Z(1.0, 1.12), amb=('wind', -30))),
  (144, dict(scene='quill', at=0.1, cam=Z(1.0, 1.08), amb=('waves', -26), sfx=[(0.1, 'typewriter', -18)])),
  (146, FACE(who='bolivar', bg='sepia', expr='sleepy', talk=False, cam=Z(1.12, 1.2))),
  (147, dict(scene='unasur', **ph('unasur', s(149, 0.3), 3.6, 'Sede de Unasur · Mitad del Mundo, Ecuador', 'Foto: Cancillería del Ecuador · CC BY-SA 2.0 · Wikimedia Commons'), cam=Z(1.0, 1.04), amb=('waves', -30))),
  (150, dict(scene='unasur', leave=0.2, half=s(150, 2.0), year='UNASUR · 2018', cam=Z(1.0, 1.06), sfx=[(0.2, 'whoosh', -14), (s(150, 2.0), 'stamp', -8)])),
  (152, dict(scene='mercosur', nopass=s(153, 3.5), seed=s(154, 0.2), cam=Z(1.0, 1.06), sfx=[(s(153, 3.5), 'stamp', -8)])),
  # ---------- CLOSE ----------
  (156, dict(scene='closing', list=s(158, 1.5), who=s(160, 1.5), ex=[(0, 'thinking'), (s(160, 1.5), 'worried')], cam=Z(1.0, 1.06), amb=('roomtone', -28), sfx=[(s(160, 1.5), 'stinger', -10)])),
  (161, dict(scene='myChoice', a=s(162, 2.8), b=s(162, 3.8), c=s(162, 4.6), d=s(162, 6.5), untouch=s(164, 1.2), cam=Z(1.0, 1.04), sfx=[(s(162, 2.8), 'pop', -10), (s(162, 3.8), 'pop', -10), (s(162, 4.6), 'pop', -10), (s(162, 6.5), 'hit', -10), (s(164, 1.2), 'stamp', -8)])),
  (165, dict(scene='end', q=0.1, first=s(167, 0.5), sub=s(168, 0.2), press=s(168, 1.2), save=s(168, 2.0), cam=Z(1.0, 1.03), sfx=[(s(168, 1.2), 'ding', -8)])),
]

def resolve(v, base):
    if isinstance(v, tuple) and v and v[0] == 's': return round(S[v[1]]['start'] + (v[2] if len(v) > 2 else 0) - base, 3)
    if isinstance(v, dict): return {k: resolve(x, base) for k, x in v.items()}
    if isinstance(v, (list, tuple)): return [resolve(x, base) for x in v]
    return v

shots = []
for i, (k, prm) in enumerate(PLAN):
    start = 0.0 if i == 0 else round(S[k]['start'] - 0.12, 3)
    nk = PLAN[i + 1][0] if i + 1 < len(PLAN) else len(S)
    end = DUR if i == len(PLAN) - 1 else round(S[nk]['start'] - 0.12, 3)
    prm = dict(prm); sfx = list(prm.pop('sfx', [])); amb = prm.pop('amb', None)
    p = resolve(prm, start)
    sh = {"id": f"s{i + 1:03d}", "start": start, "end": end, "line": ' '.join(x['text'] for x in S[k:nk]), "scene": p['scene'], "params": p,
          "bars": "none", "in": {"type": "fade", "dur": 0.25}, "captions": False, "sfx": [{"at": resolve(a, start), "name": n, "gain": g} for a, n, g in sfx]}
    if amb: sh['amb'] = {"name": amb[0], "gain": amb[1]}
    shots.append(sh)

prev = None
for sh in shots:
    p = sh['params']
    if 'amb' not in sh and prev and sh['scene'] == 'face': sh['amb'] = {"name": prev['name'], "gain": prev['gain'] - 3}
    if sh.get('amb'): prev = sh['amb']
    fx = sh['sfx']
    if p.get('date'): fx.append({"at": 0.15, "name": "typewriter", "gain": -16})
    if p.get('rphoto'): fx += [{"at": p['rphoto']['at'], "name": "camflash", "gain": -10}]
k = 0
for a, b in zip(shots, shots[1:]):
    if a['scene'] != b['scene'] and 'face' not in (a['scene'], b['scene']) and not any(x['at'] < 0.3 and x['name'] in ('whoosh', 'swish', 'hit', 'impact') for x in b['sfx']):
        k += 1
        if k % 2: b['sfx'].append({"at": 0.0, "name": "swish", "gain": -22})
for sh in shots:
    if sh['params'].get('date'): sh['in'] = {"type": "whip", "dur": 0.35, "dir": 1}
T = lambda k: S[k]['start']
music = [
  {"start": 0, "end": T(14), "mood": "tension", "intensity": 0.7}, {"start": T(14), "end": T(46), "mood": "hopeful", "intensity": 0.55},
  {"start": T(46), "end": T(78), "mood": "mystery", "intensity": 0.45}, {"start": T(78), "end": T(102), "mood": "tension", "intensity": 0.5},
  {"start": T(102), "end": T(128), "mood": "hopeful", "intensity": 0.65}, {"start": T(128), "end": T(156), "mood": "sad", "intensity": 0.4},
  {"start": T(156), "end": DUR, "mood": "hopeful", "intensity": 0.5}]
json.dump({"title": cfg['title'], "duration": DUR, "shots": shots, "music": music, "sfx": []}, open(os.path.join(P, 'story', 'shots.json'), 'w'), ensure_ascii=False, indent=1)
print(len(shots), 'shots, avg', round(DUR / len(shots), 2), 's')
