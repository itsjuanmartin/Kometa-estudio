"""Sonido de Júpiter -> build/audio.wav"""
import sys, os, re; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + '/../comun')
import jupiter as J, sonido as S
T = J.T; MU = HERE + '/../comun/musica/'
ev = [('bouuum', 0, .9), ('ping', .15, .3), ('subida', T('la estrella') - .6, .5), ('bouuum', T('la estrella') + .6, .7)]
for k, c in enumerate(J.CORTES): ev.append((lambda k=k: S.whoosh(.45, k, k % 2 == 0), c - .22, .35, (-.4, .4)[k % 2]))
for txt, a, b, y, s, c2 in J.TX:
    if re.search(r'\d', txt): ev.append(('ping', a, .32)); ev.append(('barrido', a - .3, .25))
ev += [('bouuum', T('metal') , .45), ('subida', T('júpiter brilla') - 1, .4), ('latido', T('pero hay'), .9), ('latido', T('pero hay') + .8, .9),
       ('subida', T('necesitaría') + .2, .5), ('bouuum', T('necesitaría') + 2.1, .7), ('bouuum', T('así que no') + .6, .6),
       ('subida', T('se acercó') - .3, .4), ('trueno', T('arrastrando'), .4), ('bouuum', T('y si de verdad'), .6),
       ('latido', T('y las órbitas'), .9), ('latido', T('y las órbitas') + .8, .9), ('explosion', T('caos'), .6), ('ping', T('déjamelo'), .3)]
S.mezcla(HERE + '/voz/voz.wav', None, ev, J.D, HERE + '/build/audio.wav', mus_g=.30,
         seg_mus=[(0, J.D, MU + 'Mirage.mp3', 0)])
