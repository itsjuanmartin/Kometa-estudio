"""Sonido de «¿Qué tan lejos?» -> build/audio.wav"""
import sys, os, re; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + '/../comun')
import distancias as Dd, sonido as S
T = Dd.T; MU = HERE + '/../comun/musica/'
ev = [('bouuum', 0, .9)]
for k, c in enumerate(Dd.CORTES): ev.append((lambda k=k: S.whoosh(.45, k, k % 2 == 0), c - .22, .35, (-.4, .4)[k % 2]))
for txt, a, b, y, s, c2 in Dd.TX:
    if re.search(r'\d', txt): ev.append(('ping', a, .32)); ev.append(('barrido', a - .3, .25))
ev += [('subida', T('imagina') + .3, .6), ('bouuum', T('ahora'), .8), ('latido', T('apagara') - .2, .9), ('latido', T('apagara') + .6, .9),
       ('bouuum', T('pero apenas'), .5), ('bouuum', T('el borde', 85), .6), ('latido', T('pero hay', 90), .9), ('latido', T('pero hay', 90) + .8, .9),
       ('bouuum', T('nunca', 105) , .8), ('subida', T('te acuerdas') - 1, .4), ('bouuum', T('qué tan', 120), .8)]
S.mezcla(HERE + '/voz/voz.wav', None, ev, Dd.D, HERE + '/build/audio.wav', mus_g=.30,
         seg_mus=[(0, 70, MU + 'Spellbound.mp3', 0), (68.5, Dd.D, MU + 'Odyssey.mp3', 20)])
