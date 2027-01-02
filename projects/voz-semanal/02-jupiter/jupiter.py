"""Serie con voz 02 — «Júpiter, la estrella que no llegó a encenderse». 9:16, voz de ElevenLabs (voz/voz.wav).
python3 jupiter.py T [T …]                  -> build/p_T.jpg
python3 jupiter.py render ini fin paso resto -> build/f/NNNNN.jpg"""
import sys, os, math, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0, HERE + '/../comun')
import motor as M, piezas as Pz
from motor import W, H, FPS, ss, ease, lerp, rotm, tex
from PIL import Image, ImageDraw, ImageFilter
V = M.Voz('voz/words.json', {'sol': 'Sol', 'tierra': 'Tierra', 'hélio': 'helio', 'tierras': 'Tierras', 'marte': 'Marte', 'luna': 'Luna'})
for w in V.w:
    if w['w'].lower() == 'cabe': w['w'] = 'Caben'
    if w['w'].lower() == 'en' and False: pass
D = V.w[-1]['b'] + .6
def T(p, d=0.): return V.t(p, d)

JUP = tex('8k_jupiter.jpg') if os.path.exists(M.C + '/8k_jupiter.jpg') else tex('2k_jupiter.jpg')
JUP = cv2.resize(JUP, (4096, 2048), interpolation=cv2.INTER_AREA) if JUP.shape[1] > 4096 else JUP
SOL = tex('2k_sun.jpg'); DAY = tex('2k_earth_daymap.jpg'); NUB = tex('2k_earth_clouds.jpg'); MARS = tex('2k_mars.jpg')
MER, VEN, SAT, URA, NEP = tex('2k_mercury.jpg'), tex('2k_venus_atmosphere.jpg'), tex('2k_saturn.jpg'), tex('2k_uranus.jpg'), tex('2k_neptune.jpg')
LUZ = (-.6, .3, .75)
def jupiter(img, cx, cy, R, t, luz=LUZ, emis=0., alb=None, atm=((1.0, .85, .7), .45)):
    M.esfera(img, cx, cy, R, JUP if alb is None else alb, rotm(t * .12, .05, -.05), luz, JUP * np.array([1.6, .8, .3], np.float32) if emis else None, emis, atm)
def sol(img, cx, cy, R, t, k=1., tinte=(1, 1, 1)):
    tn = np.array(tinte, np.float32)
    M.destello(img, cx, cy, R * 1.5, tuple(np.array([1.3, .8, .4]) * tn), .55 * k)
    M.esfera(img, cx, cy, R, SOL * 1.6 * tn * k, rotm(t * .05, .2), (0, 0, 1), None, 0, (tuple(np.array([1.3, .7, .25]) * tn * k), 1.2), amb=1.2)
def tierra(img, cx, cy, R, t, luz=LUZ):
    M.esfera(img, cx, cy, R, DAY, rotm(2 + t * .1, .35), luz, None, 0, ((.35, .6, 1.2), .9), nubes=NUB, nubes_rot=rotm(2 + t * .11, .35))
@__import__('functools').lru_cache(1)
def jup_ir():
    g = JUP.mean(2); g = (g - g.min()) / (g.max() - g.min()); g = 1 - g
    g = g[..., None]; a = np.array([.22, .02, 0], np.float32); b = np.array([1., .42, .08], np.float32); c = np.array([1., .9, .55], np.float32)
    cm = np.where(g < .6, a + (b - a) * (g / .6), b + (c - b) * ((g - .6) / .4)).astype(np.float32)
    return np.ascontiguousarray(cm)

TX = []
def rot(txt, t0, t1, y=1450, size=150, c2=(255, 200, 90)): TX.append((txt, t0, t1, y, size, c2))
ORO, ROJO, AZ, VERDE, BL, CREMA = (255, 200, 90), (255, 120, 60), (120, 200, 255), (140, 255, 150), (225, 230, 255), (255, 215, 160)

@__import__('functools').lru_cache(4)
def comentario(txt):
    """comentario de ejemplo: nombre y foto difuminados (regla del canal)"""
    w, h = 900, 250; im = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 40, fill=(255, 255, 255, 245))
    av = Image.new('RGBA', (w, h)); da = ImageDraw.Draw(av); da.ellipse((35, 35, 125, 125), fill=(120, 140, 200, 255)); da.rounded_rectangle((150, 50, 420, 85), 15, fill=(60, 60, 70, 255))
    av = av.filter(ImageFilter.GaussianBlur(14)); im.alpha_composite(av)
    f = M.fuente('Nunito-Black.ttf', 44); d.text((150, 120), txt, font=f, fill=(25, 20, 35, 255))
    d.text((150, 185), '❤ 2,1 mil   Responder', font=M.fuente('Nunito-Black.ttf', 30), fill=(130, 130, 140, 255))
    return np.asarray(im, np.float32) / 255

# ------------------------------------------------------------ escenas
def e_comentario(img, t):
    img[:] = M.fondo(t, 'calido', 3, 1.02 + t * .01)
    k = ease(t / 1.2); jupiter(img, 540, lerp(2300, 1250, k), 520, t)
    M.pega(img, comentario('¿Júpiter es una estrella fallida?'), 540, 820, M.pop(t * 1.0) if t < 1.5 else 1., min(1, t / .1) * (1 - ss(T('hoy vamos') - .3, T('hoy vamos'), t)))
def e_intro(img, t):
    t0 = T('hoy vamos'); u = t - t0; tf = T('una estrella') - .25
    if t < tf:      # foto real primero: el planeta tal cual
        M.foto_full(img, 'cassini_jupiter.jpg', (t - t0) / (tf - t0 + 1), zoom=(1.0, 1.12), foco=(.38, .5), oscurece=.35); M.etiqueta(img, 'FOTO REAL · NASA CASSINI'); return
    img[:] = M.fondo(t, 'calido', 3, 1.03 + u * .01)
    ti = T('la estrella') + .6; fl = math.exp(-((t - ti) / .45) ** 2)
    jupiter(img, 540, 1080, 470 + u * 8, t, emis=1.6 * fl, atm=((1.0, .8 - .2 * fl, .6 - .4 * fl), .45 + 1.2 * fl))
    if fl > .02: M.destello(img, 540, 1080, 480, (1.4, .8, .4), fl * 1.4)
rot('¿UNA ESTRELLA?', T('una estrella') - .05, T('el planeta') + .5, 1650, 140, ORO)
rot('¿UN SEGUNDO SOL?', T('segundo sol') - .6, T('primero') - .05, 1650, 130, ORO)

def barra(img, x, y, w, h, frac, col, k=1.):
    g = np.zeros((H, W, 3), np.float32); cv2.rectangle(g, (int(x), int(y)), (int(x + w * frac * k), int(y + h)), col, -1); cv2.rectangle(g, (int(x), int(y)), (int(x + w), int(y + h)), (.6, .6, .7), 2, cv2.LINE_AA)
    m = (g.max(2) > 0)[..., None].astype(np.float32); img[:] = img * (1 - m * .9) + g * m * .9
def e_compo(img, t):
    t0 = T('primero'); u = t - t0; img[:] = M.fondo(t, 'espacio', 5, 1.02)
    jupiter(img, 300, 820, 220, t); sol(img, 800, 820, 220, t)
    k = ss(T('hidrógeno') - .2, T('hidrógeno') + .8, t)
    for i, (x, nm) in enumerate(((300, 'JÚPITER'), (800, 'SOL'))):
        Pz.texto(img, nm, x, 1080, 46, (1, .9, .7))
        barra(img, x - 200, 1150, 400, 46, .9, (1.0, .55, .25), k); barra(img, x - 200, 1215, 400, 46, .1, (.4, .7, 1.1), k)
        Pz.texto(img, 'H  90 %', x, 1173, 32, (1, 1, 1), k); Pz.texto(img, 'He 10 %', x + 60, 1238, 30, (1, 1, 1), k)
rot('HIDRÓGENO\n+ HELIO', T('hidrógeno') + .1, T('lo mismo') - .05, 1500, 120, ORO)
rot('COMO EL SOL', T('lo mismo') + .1, T('no tiene') - .05, 1500, 140, ORO)
CAPAS = [(1.0, (.85, .70, .55), 'NUBES', 'nubes'), (.93, (.55, .42, .35), 'GAS', 'nubes'), (.80, (.25, .35, .55), 'HIDRÓGENO LÍQUIDO', 'líquido'), (.62, (.45, .55, .70), 'HIDRÓGENO METÁLICO', 'metal'), (.18, (.70, .45, .30), 'NÚCLEO', 'metal')]
def e_capas(img, t):
    t0 = T('no tiene'); u = t - t0; img[:] = M.fondo(t, 'espacio', 7, 1.02)
    cx, cy, R = 170, 1000, 640
    jupiter(img, cx, cy, R, t)
    g = np.zeros((H, W, 3), np.float32); kc = ss(t0 + .3, t0 + 1.2, t)
    for f, col, nm, cue in CAPAS:
        kk = ss(T(cue) - .3, T(cue) + .3, t) if cue != 'nubes' else kc
        if kk <= 0: continue
        cv2.ellipse(g, (cx, cy), (int(R * f), int(R * f)), 0, -90, 90, col, -1, cv2.LINE_AA)
    sh = np.clip(1 - np.abs(np.arange(W)[None] - cx) / R, 0, 1)[..., None]
    m = (g.max(2) > 0)[..., None].astype(np.float32)
    img[:] = img * (1 - m) + g * (0.55 + .5 * sh) * m
    if ss(T('metal') - .3, T('metal') + .3, t) > 0: M.destello(img, cx + R * .3, cy, R * .35, (.6, .75, 1.2), .5 * ss(T('metal') - .3, T('metal') + .3, t))
    for i, (f, col, nm, cue) in enumerate(CAPAS):
        kk = ss(T(cue) - .2, T(cue) + .4, t) if cue != 'nubes' else kc
        yy = cy - 420 + i * 200; xx = cx + R * (f + (CAPAS[i + 1][0] if i + 1 < len(CAPAS) else 0)) / 2
        g2 = np.zeros((H, W, 3), np.float32); cv2.line(g2, (int(xx), int(cy - (i - 2) * 30)), (700, int(yy)), (1, 1, 1), 2, cv2.LINE_AA); img += g2 * .5 * kk
        Pz.texto(img, nm, 830, yy, 36, (1, .92, .8), kk)
rot('SIN SUELO', T('no tiene') + .1, T('si bajaras') + .8, 1650, 150, BL)
rot('HIDRÓGENO\nMETÁLICO', T('hidrógeno metálico') + .1, T('segundo', 25) - .05, 1650, 120, AZ)

def e_tam(img, t):
    t0 = T('segundo', 25); u = t - t0; img[:] = M.fondo(t, 'espacio', 9, 1.02)
    cx, cy, R = 540, 1000, 440; jupiter(img, cx, cy, R, t)
    k = ss(T('mil') - .5, T('mil') + 1.5, t); r = 14; pts = []
    for y in range(-R, R, r * 2):
        for x in range(-R, R, r * 2):
            if x * x + y * y < (R - r) ** 2: pts.append((x, y))
    pts.sort(key=lambda p: p[1]); n = int(len(pts) * k)
    if n: M.glow_pts(img, np.array(pts[:n], np.float32) + [cx, cy], r * .55, (.35, .6, 1.3), .8, (.6, 1.5))
rot('MÁS DE\nMIL TIERRAS', T('mil') - .1, T('y pesa') - .05, 1600, 130, AZ)
def e_balanza(img, t):
    t0 = T('y pesa'); u = t - t0; img[:] = M.fondo(t, 'espacio', 11, 1.02)
    a = math.radians(lerp(0, 14, ease((u - .6) / 1.5)))
    cx, cy, L = 540, 1050, 400; g = np.zeros((H, W, 3), np.float32)
    lx, ly = cx - L * math.cos(a), cy + L * math.sin(a); rx, ry = cx + L * math.cos(a), cy - L * math.sin(a)
    cv2.line(g, (int(lx), int(ly)), (int(rx), int(ry)), (.85, .8, .7), 10, cv2.LINE_AA); cv2.line(g, (cx, cy), (cx, cy + 300), (.7, .65, .6), 12, cv2.LINE_AA)
    cv2.fillPoly(g, [np.array([[cx - 90, cy + 320], [cx + 90, cy + 320], [cx, cy + 270]], np.int32)], (.7, .65, .6), cv2.LINE_AA)
    m = (g.max(2) > 0)[..., None].astype(np.float32); img[:] = img * (1 - m) + g * m
    jupiter(img, lx, ly - 175, 170, t)
    for i, (Tx, r) in enumerate(((MER, 16), (VEN, 30), (DAY, 32), (MARS, 22), (SAT, 70), (URA, 40), (NEP, 40))):
        ox = [-80, -40, 0, 40, 30, -60, 80][i]; oy = [-30, -55, -35, -60, -130, -140, -110][i]
        M.esfera(img, rx + ox, ry + oy, r, Tx, rotm(t * .1 + i, .2), LUZ)
rot('×2,5', T('dos veces') - .1, T('es tan pesado') - .05, 1600, 220, ORO)
rot('MÁS QUE TODOS\nLOS DEMÁS', T('y pesa') + .4, T('dos veces') - .15, 1600, 110, BL)
def e_baricentro(img, t):
    """vista 3D inclinada: Sol y Júpiter giran alrededor de un punto que queda FUERA del Sol"""
    t0 = T('es tan pesado'); u = t - t0; img[:] = M.fondo(t, 'espacio', 13, 1.02 + u * .01)
    cam = ease(u / 1.5); inc = lerp(.85, .42, cam)             # la cámara baja hacia el plano orbital
    bx, by = 560, 960; R = 175; rs = R * 1.07                   # el centro de giro está a 1,07 radios solares
    a = .6 + u * 1.25                                           # una vuelta cada ~5 s
    sx, sy = bx + math.cos(a) * rs, by + math.sin(a) * rs * inc
    rj = 470; jx, jy = bx - math.cos(a) * rj, by - math.sin(a) * rj * inc
    g = np.zeros((H, W, 3), np.float32)
    cv2.ellipse(g, (bx, by), (rj, int(rj * inc)), 0, 0, 360, (.35, .45, .7), 2, cv2.LINE_AA)
    img += g * .55; g[:] = 0
    # rastro del centro del Sol: un círculo pequeño alrededor del punto
    ks = ss(t0 + .8, t0 + 1.6, t)
    cv2.ellipse(g, (bx, by), (int(rs), int(rs * inc)), 0, 0, 360, (1.0, .78, .35), 3, cv2.LINE_AA)
    img += (g + cv2.GaussianBlur(g, (0, 0), 6)) * .8 * ks
    jup_front = math.sin(a) < 0                                 # Júpiter delante cuando está abajo
    def J_(): jupiter(img, jx, jy, 62, t, luz=(math.cos(a) * .9, .2 * inc, .5))
    if not jup_front: J_()
    sol(img, sx, sy, R, t)
    # el punto: cruz blanca con halo, siempre encima
    g = np.zeros((H, W, 3), np.float32); kp = ss(T('los dos') - .3, T('los dos') + .3, t)
    cv2.drawMarker(g, (bx, by), (1, 1, 1), cv2.MARKER_CROSS, 46, 5, cv2.LINE_AA); cv2.circle(g, (bx, by), 9, (1, 1, 1), -1, cv2.LINE_AA)
    cv2.line(g, (int(sx), int(sy)), (int(jx), int(jy)), (1, .9, .6), 1, cv2.LINE_AA)
    img += (g + cv2.GaussianBlur(g, (0, 0), 10) * 1.5) * kp
    g = np.zeros((H, W, 3), np.float32); cv2.line(g, (bx, by + 14), (bx, by + 300), (1, 1, 1), 2, cv2.LINE_AA); img += g * .7 * kp
    Pz.texto(img, 'CENTRO DE GIRO', bx, by + 330, 40, (1, 1, 1), kp)
    if jup_front: J_()
    Pz.texto(img, 'JÚPITER', jx, jy - 95, 34, (1, .9, .7), ss(t0, t0 + .5, t))
rot('FUERA DEL SOL', T('fuera del sol') - .2, T('y tercero') - .05, 1600, 140, ORO)
def e_calor(img, t):
    t0 = T('y tercero'); u = t - t0; img[:] = M.fondo(t, 'espacio', 15, 1.02)
    k = ss(T('júpiter brilla') - .3, T('júpiter brilla') + .8, t)
    jupiter(img, 540, 1000, 460, t, alb=JUP * (1 - k) + jup_ir() * k, atm=((1.0, .5 * (1 + k), .2), .45 + .6 * k))
    if t > T('suelta') - .2:
        r = np.random.default_rng(int(t * 10)); a = r.random(40) * M.TAU; d = 470 + ((t * 120 + r.random(40) * 300) % 300)
        M.glow_pts(img, np.stack([540 + np.cos(a) * d, 1000 + np.sin(a) * d], 1), 3, (1.4, .6, .2), .7)
rot('BRILLA\nPOR DENTRO', T('júpiter brilla') + .1, T('doble') - .2, 1650, 130, ROJO)
rot('CASI EL DOBLE\nDE CALOR', T('doble') - .1, T('de dónde') - .05, 1650, 120, ROJO)
def e_encoge(img, t):
    t0 = T('de dónde'); u = t - t0; img[:] = M.fondo(t, 'espacio', 17, 1.02)
    s = 1 - .06 * ss(T('se está'), T('se está') + 2, t) + .01 * math.sin(t * 3)
    jupiter(img, 540, 1000, 450 * s, t, alb=JUP * .5 + jup_ir() * .5)
    k = ss(T('se está'), T('se está') + .4, t); g = np.zeros((H, W, 3), np.float32)
    for i in range(8):
        a = i / 8 * M.TAU; r1, r2 = 640 - (t * 60 % 60), 520 - (t * 60 % 60)
        cv2.arrowedLine(g, (int(540 + math.cos(a) * r1), int(1000 + math.sin(a) * r1)), (int(540 + math.cos(a) * r2), int(1000 + math.sin(a) * r2)), (1, .85, .5), 6, cv2.LINE_AA, 0, .3)
    img += (g + cv2.GaussianBlur(g, (0, 0), 8) * .6) * k
rot('SE ENCOGE', T('se está') + .1, T('dos centímetros') - .05, 1650, 160, BL)
rot('2 CM\nCADA AÑO', T('dos centímetros'), T('y al apretarse') - .05, 1650, 140, ORO)
rot('Y SE CALIENTA', T('y al apretarse') + .3, T('como una estrella') - .05, 1650, 140, ROJO)
rot('UNA ESTRELLA\nSIN NACER', T('como una estrella') + .1, T('pero hay') - .05, 1650, 130, ORO)

def e_trampa(img, t):
    t0 = T('pero hay'); u = t - t0; img[:] = M.fondo(t, 'espacio', 19, 1.02)
    if t < T('necesitaría') - .1:
        sol(img, 540, 950, 380, t); jupiter(img, 540, 1550, 90, t)
    else:
        v = t - T('necesitaría'); k = ss(.2, 2.0, v)
        r = np.random.default_rng(2); n = 80; a0 = r.random(n) * M.TAU; d0 = 300 + r.random(n) * 420
        for i in range(n):
            d = d0[i] * (1 - k);
            if d > 30: jupiter(img, 540 + math.cos(a0[i] + v * .3) * d, 1000 + math.sin(a0[i] + v * .3) * d, 26, t)
        if k > .7: sol(img, 540, 1000, 200 * ss(.7, 1, k), t, k=ss(.7, 1, k), tinte=(1.0, .5, .3))
rot('LA TRAMPA', T('pero hay') + .2, T('para encenderse') + .3, 1650, 170, ROJO)
rot('80 VECES\nSU MASA', T('80') - .1, T('y lo más') - .05, 1650, 140, ORO)
def e_mismo(img, t):
    t0 = T('y lo más'); u = t - t0; img[:] = M.fondo(t, 'espacio', 21, 1.02)
    jupiter(img, 290, 1000, 220, t)
    if t > T('hay estrellas') - .3:
        k = ss(T('hay estrellas') - .3, T('hay estrellas') + .4, t); sol(img, 790, 1000, 215 * k, t, k=k, tinte=(1.0, .45, .28))
        Pz.texto(img, 'ENANA ROJA', 790, 1290, 46, (1, .6, .4), k)
    else:
        s = 1 - .05 * ss(T('se apretaría'), T('se apretaría') + 1, t); jupiter(img, 790, 1000, 220 * s, t, emis=0)
    Pz.texto(img, 'JÚPITER', 290, 1290, 46, (1, .9, .7))
rot('MÁS MASA…\n¡MÁS PEQUEÑO!', T('no crecería') - .1, T('hay estrellas') - .05, 1600, 120, ORO)
rot('MISMO TAMAÑO', T('hay estrellas') + .2, T('pero pesan') - .05, 1600, 140, BL)
rot('80× MÁS PESADA', T('pero pesan') + .1, T('así que no') - .05, 1600, 130, ROJO)
def e_hermano(img, t):
    t0 = T('así que no'); t1 = T('fue el primero')
    M.foto_full(img, 'juno_sur.jpg', (t - t0) / (t1 - t0), zoom=(1.0, 1.15), foco=(.62, .5), oscurece=.35); M.etiqueta(img, 'POLO SUR DE JÚPITER · FOTO REAL NASA JUNO')
rot('NO ES UNA\nESTRELLA FALLIDA', T('así que no') + .8, T('pero sí') - .05, 1650, 110, BL)
rot('EL HERMANO\nMAYOR', T('pero sí') + .3, T('fue el primero') - .05, 1650, 130, ORO)
PLS = [(.39, (.7, .65, .6), 3), (.72, (1, .85, .6), 5), (1.0, (.4, .65, 1.2), 5), (1.52, (1, .45, .25), 4)]
def e_tack(img, t):
    t0 = T('fue el primero'); u = t - t0; img[:] = M.fondo(t, 'espacio', 25, 1.0)
    cx, cy = 505, 780
    R = lambda r: 100 * r ** .75                       # escala comprimida: todo el sistema cabe y se ve grande
    rj = 5.2
    if t > T('se acercó') - .3: rj = lerp(5.2, 1.6, ease((t - T('se acercó') + .3) / 2.4))
    if t > T('y luego', 88) - .2: rj = lerp(1.6, 5.2, ease((t - T('y luego', 88) + .2) / 2.4))
    g = np.zeros((H, W, 3), np.float32)
    for r, c, s_ in PLS: cv2.circle(g, (cx, cy), int(R(r)), (.28, .30, .40), 2, cv2.LINE_AA)
    cv2.circle(g, (cx, cy), int(R(rj)), (.75, .55, .30), 3, cv2.LINE_AA)
    img += g
    r_ = np.random.default_rng(3); n = 1400; ar = r_.random(n) * M.TAU; rr = 2.2 + r_.random(n) * 1.1
    mix = ss(T('arrastrando') - 1, T('arrastrando') + 1, t); rr = rr + (r_.random(n) - .5) * 2.5 * mix
    rp = 100 * np.clip(rr, .5, None) ** .75
    M.glow_pts(img, np.stack([cx + np.cos(ar + t * .1) * rp, cy + np.sin(ar + t * .1) * rp], 1), 1.3, (.85, .78, .65), .55)
    sol(img, cx, cy, 52, t)
    NOM = ['MERCURIO', 'VENUS', 'TIERRA', 'MARTE']
    for i, (r, c, s_) in enumerate(PLS):
        a = t * .6 / r ** 1.5 + i * 1.4; sz = s_ * 2.4 * (1 if i != 3 else lerp(1, .6, ss(T('por eso marte'), T('por eso marte') + .6, t)))
        x, y = cx + math.cos(a) * R(r), cy + math.sin(a) * R(r); M.disco(img, x, y, sz, c)
        if i >= 2: Pz.texto(img, NOM[i], x, y + 38, 30, (.85, .9, 1.0), .85)
        if i == 2 and t > T('y por eso') - .2: M.onda(img, x, y, 30, 5, (.5, .9, 1.4), ss(T('y por eso') - .2, T('y por eso') + .3, t))
        if i == 3 and t > T('por eso marte') - .2: M.onda(img, x, y, 28, 5, (1.4, .6, .3), ss(T('por eso marte') - .2, T('por eso marte') + .3, t) * (1 - ss(T('y por eso') - .3, T('y por eso'), t)))
    a = t * .6 / 5.2 ** 1.5 + 3
    jx, jy = cx + math.cos(a) * R(rj), cy + math.sin(a) * R(rj)
    jupiter(img, jx, jy, 44, t); Pz.texto(img, 'JÚPITER', jx, jy + 66, 32, (1, .8, .5), 1.)
    Pz.texto(img, 'CINTURÓN DE ASTEROIDES', cx, cy - R(3.3) - 30, 30, (.9, .85, .75), .8 * (1 - mix * .7))
    Pz.texto(img, 'HIPÓTESIS', 505, 410, 34, (1, .85, .4), ss(T('y según'), T('y según') + .4, t) * .9)
rot('EL PRIMERO\nEN FORMARSE', T('fue el primero') + .1, T('se acercó') - .3, 1650, 120, ORO)
rot('HASTA MARTE', T('casi hasta') - .1, T('y luego') + .3, 1650, 150, ROJO)
rot('MARTE PEQUEÑO', T('por eso marte') + .3, T('y por eso') - .05, 1650, 130, ROJO)
rot('LA TIERRA,\nJUSTO AHÍ', T('y por eso') + .5, T('y si de verdad') - .05, 1650, 120, AZ)
def e_dos_soles(img, t):
    t0 = T('y si de verdad'); t1 = T('y las órbitas')
    M.foto_full(img, 'kepler16.jpg', (t - t0) / (t1 - t0), zoom=(1.0, 1.25), foco=(.5, .5), oscurece=.3)
    M.etiqueta(img, 'KEPLER-16: UN SISTEMA REAL CON DOS SOLES · NASA', ss(T('tendríamos') - .2, T('tendríamos') + .3, t))
rot('DOS SOLES', T('tendríamos') + .1, T('como otra') - .5, 1650, 160, ORO)
rot('COMO OTRA LUNA', T('como otra') - .2, T('y las órbitas') - .05, 1650, 130, ROJO)
def e_caos(img, t):
    t0 = T('y las órbitas'); u = t - t0; img[:] = M.fondo(t, 'espacio', 29, 1.0)
    cx, cy = 540, 1000; sol(img, cx - 60, cy, 50, t); sol(img, cx + 160, cy - 40, 22, t, tinte=(1, .45, .28))
    g = np.zeros((H, W, 3), np.float32); r = np.random.default_rng(1); kc = ss(t0, t0 + 2.0, t)
    for i in range(6):
        pts = []
        for s in range(160):
            a = s / 160 * M.TAU * 2; rr = (120 + i * 70) * (1 + kc * .35 * math.sin(a * (2 + i % 3) + t * (1 + i * .3) + i * 1.7))
            pts.append((cx + math.cos(a + t * .4) * rr, cy + math.sin(a + t * .4) * rr * (1 - kc * .3 * math.cos(a * 3))))
        cv2.polylines(g, [(np.array(pts) * 16).astype(np.int32)], False, (.3 + .2 * i / 6, .45, .8), 2, cv2.LINE_AA, 4)
    img += g * .8
    if t > T('puede que') - .2:
        k = ss(T('puede que') - .2, T('puede que') + .3, t); tierra(img, 540, 1500, 80 * (1 - .9 * ss(T('puede que') + .6, T('esta pregunta'), t)), t)
rot('CAOS', T('caos') - .2, T('puede que') + .2, 1650, 190, ROJO)
rot('¿Y LA TIERRA?', T('puede que') + .4, T('esta pregunta') - .05, 1650, 140, AZ)
def e_cierre(img, t):
    t0 = T('esta pregunta'); u = t - t0; img[:] = M.fondo(t, 'calido', 31, 1.02)
    jupiter(img, 540, 1500, 420, t)
    if t < T('déjamelo') - .2:
        M.pega(img, comentario('¿Júpiter es una estrella fallida?'), 540, 800, 1., ease(u / .3))
    else:
        Pz.globo(img, 540, 800, t, ease((t - T('déjamelo') + .2) / .3))
rot('¿QUÉ EXPLORAMOS?', T('qué exploramos') - .05, T('déjamelo') - .05, 1150, 130, ORO)
rot('COMENTA', T('déjamelo'), T('y el más') - .05, 1150, 170, ORO)

SC = [(0, e_comentario), (T('hoy vamos'), e_intro), (T('primero'), e_compo), (T('no tiene'), e_capas), (T('segundo', 25), e_tam),
      (T('y pesa'), e_balanza), (T('es tan pesado'), e_baricentro), (T('y tercero'), e_calor), (T('de dónde'), e_encoge),
      (T('pero hay'), e_trampa), (T('y lo más'), e_mismo), (T('así que no'), e_hermano), (T('fue el primero'), e_tack),
      (T('y si de verdad'), e_dos_soles), (T('y las órbitas'), e_caos), (T('esta pregunta'), e_cierre)]
SC = [(max(0, a - .12) if i else 0, f) for i, (a, f) in enumerate(SC)]
CORTES = [a for a, _ in SC[1:]]

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'comun')); import cierres as CI
CIERRE, T_CI = 'seguir', T('y el más') - .15
SIN_ENC = {e_dos_soles, e_hermano, e_intro, e_tack}
def cuadro(t):
    i = max(k for k, (a, _) in enumerate(SC) if a <= t)
    img = np.zeros((H, W, 3), np.float32)
    enc = SC[i][1] not in SIN_ENC; M.ENC['on'] = enc; M.ENC['last'] = None
    SC[i][1](img, t); M.ENC['on'] = False
    if enc: img = M.encuadre(img)
    img = M.acabado(img, t)
    d = min([abs(t - c) for c in CORTES] + [9])
    if d < .1: img = M.latigo(img, (1 - d / .1) * .75, 0 if i % 2 else 90)
    for txt, a, b, y, s, c2 in TX: M.rotulo_clave(img, txt, t, a, b, s, c2)   # más arriba y más pequeño: lejos de los textos de la app
    if t < T_CI: M.subtitulo(img, V.G, t, 300)
    M.pie(img); img = M.grano(img, t)
    if t >= T_CI:   # cierre rotativo (projects/comun/cierres.py)
        from PIL import Image as _I
        im = _I.fromarray((np.clip(img, 0, 1) * 255 + .5).astype(np.uint8)).convert('RGBA'); CI.aplicar(im, t, CIERRE, T_CI)
        img = np.asarray(im.convert('RGB')).astype(np.float32) / 255
    return img

if __name__ == '__main__':
    import time
    os.makedirs('build/f', exist_ok=True)
    if sys.argv[1] == 'render':
        a, b, p, r = map(int, sys.argv[2:6])
        for n in range(a, b):
            if n % p != r: continue
            q = f'build/f/{n:05d}.jpg'
            if not os.path.exists(q): cv2.imwrite(q + '.t.jpg', (cuadro(n / FPS)[..., ::-1] * 255).astype(np.uint8), [1, 93]); os.replace(q + '.t.jpg', q)
    else:
        for x in sys.argv[1:]:
            a = time.time(); im = cuadro(float(x)); cv2.imwrite(f'build/p_{float(x):06.2f}.jpg', cv2.resize((im[..., ::-1] * 255).astype(np.uint8), (540, 960)), [1, 88]); print(x, round(time.time() - a, 2), flush=True)
