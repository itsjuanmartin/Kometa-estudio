"""Sonido de la Luna -> build/audio.wav"""
import sys, os, re; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + '/../comun')
import luna as L, sonido as S
T = L.T; MU = HERE + '/../comun/musica/'
ev = [('bouuum', 0, .9), ('subida', L.t_choque - 1.2, .5), ('explosion', L.t_choque, .9), ('bouuum', L.t_choque, .6)]
for k, c in enumerate(L.CORTES): ev.append((lambda k=k: S.whoosh(.45, k, k % 2 == 0), c - .22, .35, (-.4, .4)[k % 2]))
for txt, a, b, y, s, c2 in L.TX:
    if re.search(r'\d', txt): ev.append(('ping', a, .32)); ev.append(('barrido', a - .3, .25))
tv = T('que venía'); ev += [('latido', tv + i * .8, .9) for i in range(3)]
ev += [('subida', L.t_imp - 1.4, .6), ('explosion', L.t_imp, 1.2), ('bouuum', L.t_imp, .9)]
ev += [('bouuum', T('nació') + .1, .5), ('lluvia', T('el vapor'), .8)]
ev += [('trueno', T('el vapor') + d, .7, p) for d, p in ((.5, -.5), (2.2, .3), (3.6, .6))]
ev += [('burbujas', T('y en esa'), .6), ('burbujas', T('unos de ellos'), .5), ('burbujas', T('oxígeno') - .5, .7), ('burbujas', T('2.400'), .5)]
ev += [('subida', T('asteroide') - 1.0, .5), ('explosion', T('asteroide') + .3, 1.0), ('bouuum', T('es la cicatriz', 150) + .2, .7), ('bouuum', T('júpiter'), .6), ('ping', T('existiríamos'), .25)]
S.mezcla(HERE + '/voz/voz.wav', None, ev, L.D, HERE + '/build/audio.wav', mus_g=.30,
         seg_mus=[(0, 61, MU + 'Odyssey.mp3', 0), (59.5, L.D, MU + 'Enchanted_Journey.mp3', 8)])
