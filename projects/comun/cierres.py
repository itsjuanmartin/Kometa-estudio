"""Cierres animados para Shorts/Reels 9:16 (1080x1920). Tres tipos que se alternan:
  'seguir'  -> tarjeta de perfil de cristal + botón Seguir que se pulsa y pasa a Siguiendo
  'guardar' -> Compártelo y guárdalo: botones Compartir y Guardar que se pulsan
  'link'    -> ¿Quieres crear videos así? tarjeta KometaSym + botón Link en la descripción
Uso:  im = cierres.aplicar(im, t, 'seguir', t0)      (im = PIL RGBA del cuadro ya compuesto)
      for at, tipo in cierres.sonidos('seguir', t0): ...   (tipo: whoosh, pop, clic, ding)
Zona segura: frase arriba (y≈330), tarjeta en y≈830-1000 (encima de los botones de IG/TikTok)."""
import math, os
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, ImageFilter

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
FD = RAIZ + '/assets/fonts/'
W, H = 1080, 1920
B, GR, GO = (255, 255, 255), (170, 170, 178), (226, 196, 92)
AZ, AZ2, GRIS = (66, 150, 240), (100, 175, 255), (112, 112, 122)
CANAL = dict(nombre='Y Si Te Tocará', handle='@YSiTeTocaraATi', logo=RAIZ + '/assets/marca/logo_canal.png')
LOGO_KS = RAIZ + '/assets/marca/logo_kometasym.png'
PERFIL = dict(usuario='y.si.te.tocara.a.ti', nombre='Crea tus videos con Kometa', bio=[('🏆', '#1 Top en creación 3D'), ('⭐', '¿Quieres crear videos así?'), ('👇', '- Te enseño -', '👇')], link='kometasym.com')
DUR_MIN = 3.6
CY = 915   # centro vertical de la tarjeta (se puede bajar por vídeo con aplicar(..., cy=))

Fo = lru_cache(None)(lambda n, s: ImageFont.truetype(FD + n + '.ttf', s))
eo = lambda x: 1 - (1 - min(1., max(0., x))) ** 3
def rebote(x):
    x = min(1., max(0., x)); return 1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2 if x < 1 else 1.


# ---------- piezas gráficas (se dibujan a 2x y se reducen: bordes limpios)
def _aa(w, h, dibuja, s=2):
    im = Image.new('RGBA', (w * s, h * s), (0, 0, 0, 0)); dibuja(ImageDraw.Draw(im), s); return im.resize((w, h), Image.LANCZOS)

def cristal(base, box, r, tinte=(28, 28, 44), k=.58, borde=70):
    """panel de cristal esmerilado sobre 'base' (toma lo que hay detrás y lo desenfoca)"""
    x0, y0, x1, y1 = map(int, box); w, h = x1 - x0, y1 - y0
    fondo = base.crop((x0 - 40, y0 - 40, x1 + 40, y1 + 40)).filter(ImageFilter.GaussianBlur(22)).crop((40, 40, 40 + w, 40 + h))
    fondo = Image.blend(fondo.convert('RGBA'), Image.new('RGBA', (w, h), tinte + (255,)), k)
    brillo = Image.linear_gradient('L').resize((w, h)).point(lambda v: int(38 * (1 - v / 255) ** 2))
    fondo.alpha_composite(Image.merge('RGBA', (*[Image.new('L', (w, h), 255)] * 3, brillo)))
    m = _aa(w, h, lambda d, s: d.rounded_rectangle((0, 0, w * s - 1, h * s - 1), r * s, fill=(255, 255, 255, 255))).getchannel('A')
    fondo.putalpha(m)
    ln = _aa(w, h, lambda d, s: d.rounded_rectangle((s, s, w * s - s - 1, h * s - s - 1), r * s, outline=(255, 255, 255, borde), width=2 * s))
    fondo.alpha_composite(ln); return fondo

def sombra(w, h, r, a=120, blur=26):
    im = Image.new('RGBA', (w + 120, h + 120), (0, 0, 0, 0)); ImageDraw.Draw(im).rounded_rectangle((60, 70, 60 + w, 70 + h), r, fill=(0, 0, 0, a))
    return im.filter(ImageFilter.GaussianBlur(blur))

def con_alfa(im, a):
    if a >= .999: return im
    im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * a))); return im

def escala(im, z):
    return im if abs(z - 1) < .003 else im.resize((max(1, int(im.width * z)), max(1, int(im.height * z))), Image.LANCZOS)

@lru_cache(None)
def avatar(diam, fn=None, cometa=False):
    def d_(d, s):
        D = diam * s; d.ellipse((0, 0, D - 1, D - 1), fill=(255, 255, 255, 255))
    m = _aa(diam, diam, d_).getchannel('A')
    if cometa: ic = icono_cometa(diam)
    else:
        ic = Image.open(fn).convert('RGBA'); m0 = int(ic.width * .015); ic = ic.crop((m0, m0, ic.width - m0, ic.height - m0)).resize((diam, diam), Image.LANCZOS)
    ic.putalpha(Image.composite(ic.getchannel('A'), Image.new('L', (diam, diam), 0), m))
    out = Image.new('RGBA', (diam + 12, diam + 12), (0, 0, 0, 0))
    out.alpha_composite(_aa(diam + 12, diam + 12, lambda d, s: d.ellipse((0, 0, (diam + 12) * s - 1, (diam + 12) * s - 1), outline=(255, 255, 255, 110), width=3 * s)))
    out.alpha_composite(ic, (6, 6)); return out

def icono_cometa(D):
    im = Image.new('RGBA', (D, D), (14, 16, 34, 255)); d = ImageDraw.Draw(im)
    for i in range(40):
        a = i / 40; r = D * (.07 + .11 * (1 - a)); cx, cy = D * (.28 + .42 * a), D * (.72 - .42 * a)
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(226, 196, 92, int(18 + 60 * a)))
    r = D * .14; cx, cy = D * .7, D * .3; d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(255, 236, 170, 255))
    return im.filter(ImageFilter.GaussianBlur(D / 90))

@lru_cache(None)
def icono(nombre, tam, col, lleno=False):
    """iconos dibujados: avion (compartir), marcador (guardar), flecha (abajo)"""
    def d_(d, s):
        T = tam * s; c = col + (255,); w = max(2, int(T * .085))
        if nombre == 'avion':
            p = [(T * .08, T * .46), (T * .92, T * .1), (T * .6, T * .92), (T * .45, T * .56)]
            d.polygon(p, fill=c if lleno else None, outline=c, width=w) if lleno else d.line(p + [p[0]], fill=c, width=w, joint='curve')
            d.line([(T * .45, T * .56), (T * .92, T * .1)], fill=c, width=w)
        elif nombre == 'marcador':
            p = [(T * .22, T * .08), (T * .78, T * .08), (T * .78, T * .92), (T * .5, T * .68), (T * .22, T * .92)]
            if lleno: d.polygon(p, fill=c)
            else: d.line(p + [p[0]], fill=c, width=w, joint='curve')
        elif nombre == 'enlace':
            for dx in (-.16, .16):
                cx, cy = T * (.5 + dx), T * (.5 - dx)
                d.rounded_rectangle((cx - T * .3, cy - T * .13, cx + T * .3, cy + T * .13), int(T * .13), outline=c, width=w)
        elif nombre == 'flecha':
            d.line([(T * .5, T * .12), (T * .5, T * .82)], fill=c, width=w)
            d.line([(T * .22, T * .56), (T * .5, T * .86), (T * .78, T * .56)], fill=c, width=w, joint='curve')
    return _aa(tam, tam, d_)


# ---------- frase arriba, palabra a palabra (blanco / gris / dorado como en los reels que funcionan)
def frase(base, t, t0, palabras, y=330):
    """palabras: [(texto, color)], aparecen escalonadas 0.11 s con pequeño rebote"""
    a = t - t0
    if a < 0: return
    f = Fo('Nunito-Black', 84); esp = 22
    anchos = [f.getlength(p) for p, c in palabras]; tw = sum(anchos) + esp * (len(palabras) - 1)
    pw, ph = int(tw + 110), 130; x0 = int(W / 2 - pw / 2); y0 = int(y - ph / 2)
    ap = eo(a / .18); z = .93 + .07 * rebote(a / .3)
    panel = cristal(base, (x0, y0, x0 + pw, y0 + ph), ph // 2, k=.5, borde=90)
    capa = Image.new('RGBA', (pw, ph), (0, 0, 0, 0)); capa.alpha_composite(panel); d = ImageDraw.Draw(capa)
    x = 55
    for i, ((p, c), aw) in enumerate(zip(palabras, anchos)):
        q = eo((a - .09 * i) / .2)
        if q > 0: d.text((x + aw / 2, ph / 2 + 6 + 14 * (1 - q)), p, font=f, fill=c + (int(255 * q),), anchor='mm')
        x += aw + esp
    capa = escala(con_alfa(capa, ap), z)
    base.alpha_composite(con_alfa(sombra(capa.width, capa.height, ph // 2, 90, 20), ap), (int(W / 2 - capa.width / 2) - 60, int(y - capa.height / 2) - 70))
    base.alpha_composite(capa, (int(W / 2 - capa.width / 2), int(y - capa.height / 2)))

def onda(base, cx, cy, a, r0=40, r1=150):
    """pulsación: anillo que se expande desde el dedo"""
    if not 0 <= a < .55: return
    q = a / .55; r = r0 + (r1 - r0) * eo(q); al = (1 - q) ** 1.5
    o = _aa(int(2 * r + 8), int(2 * r + 8), lambda d, s: (d.ellipse((4 * s, 4 * s, (2 * r + 4) * s, (2 * r + 4) * s), fill=(255, 255, 255, int(70 * al))),
                                                         d.ellipse((4 * s, 4 * s, (2 * r + 4) * s, (2 * r + 4) * s), outline=(255, 255, 255, int(230 * al)), width=int(4 * s))))
    base.alpha_composite(o, (int(cx - r - 4), int(cy - r - 4)))

def boton(texto, w, h, col, txtcol=B, fz=52, icon=None):
    def d_(d, s):
        d.rounded_rectangle((0, 0, w * s - 1, h * s - 1), h * s // 2, fill=col + (255,))
    im = _aa(w, h, d_); d = ImageDraw.Draw(im)
    f = Fo('Nunito-Black', fz); tw = f.getlength(texto) + (fz * .9 if icon else 0); x = w / 2 - tw / 2
    if icon: ic = icono(icon, int(fz * .72), txtcol); im.alpha_composite(ic, (int(x), int(h / 2 - ic.height / 2))); x += fz * .9
    d.text((x, h / 2 + 3), texto, font=f, fill=txtcol + (255,), anchor='lm'); return im


# ---------- tarjetas
def _entrada(base, t, t0, tarjeta, cy=None):
    cy = CY if cy is None else cy; a = t - t0; ap = eo(a / .4); z = .94 + .06 * rebote(a / .45)
    c = escala(con_alfa(tarjeta, ap), z); x = int(W / 2 - c.width / 2); y = int(cy - c.height / 2 + 70 * (1 - eo(a / .45)))
    base.alpha_composite(con_alfa(sombra(c.width, c.height, 40, 130), ap), (x - 60, y - 70)); base.alpha_composite(c, (x, y))
    return x, y, z

def _tarjeta_perfil(base, cy, nombre, handle, av, btn, bw):
    tw, th = 960, 200; x0, y0 = W // 2 - tw // 2, cy - th // 2
    c = cristal(base, (x0, y0, x0 + tw, y0 + th), 44); d = ImageDraw.Draw(c)
    c.alpha_composite(av, (34, th // 2 - av.height // 2))
    tx = 34 + av.width + 28; fn = Fo('Nunito-Black', 56)
    while fn.getlength(nombre) > tw - tx - bw - 40 and fn.size > 38: fn = Fo('Nunito-Black', fn.size - 2)
    d.text((tx, th / 2 - 10), nombre, font=fn, fill=B + (255,), anchor='ls')
    d.text((tx, th / 2 + 44), handle, font=Fo('Nunito-Black', 36), fill=(215, 215, 222, 235), anchor='ls')
    c.alpha_composite(btn, (tw - 32 - btn.width, th // 2 - btn.height // 2)); return c

def seguir(base, t, t0, tap=1.35):
    """tarjeta del canal + Seguir -> Siguiendo"""
    a = t - t0; on = a >= tap; k = math.exp(-max(a - tap, 0) / .11) if on else 0
    bw = int(250 + (40 * eo((a - tap) / .25) if on else 0)); bh = 96
    btn = escala(boton('Siguiendo' if on else 'Seguir', bw, bh, GRIS if on else AZ, fz=46), 1 - .08 * k)
    c = _tarjeta_perfil(base, CY, CANAL['nombre'], CANAL['handle'], avatar(130, CANAL['logo']), btn, bw)
    x, y, z = _entrada(base, t, t0, c)
    onda(base, x + (960 - 32 - bw / 2) * z, y + 100 * z, a - tap)

def guardar(base, t, t0, tap1=1.1, tap2=1.9):
    """dos botones redondos: Compartir (avión) y Guardar (marcador que se rellena dorado)"""
    a = t - t0; tw, th = 700, 230; x0, y0 = W // 2 - tw // 2, CY - th // 2
    c = cristal(base, (x0, y0, x0 + tw, y0 + th), 48); d = ImageDraw.Draw(c)
    for i, (ic, lab, tp) in enumerate((('avion', 'Compartir', tap1), ('marcador', 'Guardar', tap2))):
        cx = tw / 2 + (i * 2 - 1) * 170; on = a >= tp; k = math.exp(-max(a - tp, 0) / .12) if on else 0
        col = (GO if i else B) if on else B; R = 62 * (1 - .12 * k + .1 * math.exp(-max(a - tp - .12, 0) / .15) * (a > tp + .12))
        d.ellipse((cx - R, 92 - R, cx + R, 92 + R), fill=(255, 255, 255, 46 if not on else 70), outline=(255, 255, 255, 120), width=2)
        g = icono(ic, int(R * 1.05), col, lleno=on and i == 1)
        dx = (26 * math.sin(min(1, (a - tp) / .5) * math.pi) if on and i == 0 else 0)
        c.alpha_composite(g, (int(cx - g.width / 2 + dx), int(92 - g.height / 2 - dx * .6)))
        d.text((cx, 196), lab, font=Fo('Nunito-Black', 38), fill=(GO if on and i else B) + (255,), anchor='ms')
    x, y, z = _entrada(base, t, t0, c)
    for i, tp in enumerate((tap1, tap2)): onda(base, x + (tw / 2 + (i * 2 - 1) * 170) * z, y + 92 * z, a - tp, 30, 120)

@lru_cache(None)
def emoji(ch, tam):
    f = ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf', 109); im = Image.new('RGBA', (160, 140), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((4, 4), ch, font=f, embedded_color=True); im = im.crop(im.getbbox())
    return im.resize((int(im.width * tam / im.height), tam), Image.LANCZOS)

@lru_cache(None)
def anillo_historia(diam):
    """aro degradado tipo historia de Instagram"""
    D = diam + 16; g = Image.new('RGBA', (D, D)); px = g.load()
    for y in range(D):
        for x in range(D):
            u = (x + (D - y)) / (2 * D); c0, c1, c2 = (250, 200, 60), (235, 60, 90), (180, 60, 200)
            c = tuple(int(a + (b - a) * (u * 2)) for a, b in zip(c0, c1)) if u < .5 else tuple(int(a + (b - a) * (u * 2 - 1)) for a, b in zip(c1, c2))
            px[x, y] = c + (255,)
    m = _aa(D, D, lambda d, s: (d.ellipse((0, 0, D * s - 1, D * s - 1), fill=(255, 255, 255, 255)), d.ellipse((5 * s, 5 * s, (D - 5) * s, (D - 5) * s), fill=(0, 0, 0, 0))))
    g.putalpha(m.getchannel('A') if m.mode == 'RGBA' else m); return g

def link(base, t, t0, tap=2.15):
    """perfil animado: avatar, bio que se escribe línea a línea y el link kometasym.com que se pulsa"""
    a = t - t0; P = PERFIL; tw, th = 900, 560; x0, y0 = W // 2 - tw // 2, CY - 15 - th // 2
    c = cristal(base, (x0, y0, x0 + tw, y0 + th), 46); d = ImageDraw.Draw(c)
    av = avatar(150, CANAL['logo']); rg = anillo_historia(162)
    rot = rg.rotate(-a * 40, resample=Image.BICUBIC) if a < 1.2 else rg
    c.alpha_composite(rot, (36, 36)); c.alpha_composite(av, (36 + 8 + (162 - av.width) // 2 + 0, 36 + 8 + (162 - av.height) // 2))
    d.text((240, 92), P['usuario'], font=Fo('Nunito-Black', 50), fill=B + (255,), anchor='ls')
    d.text((240, 150), P['nombre'], font=Fo('Nunito-Black', 38), fill=(220, 220, 228, 255), anchor='ls')
    e = emoji('🚀', 36); c.alpha_composite(e, (int(248 + Fo('Nunito-Black', 38).getlength(P['nombre'])), 116))
    fb = Fo('Nunito-Black', 40)
    for i, (em, tx, *em2) in enumerate(P['bio']):
        q = eo((a - .45 - .28 * i) / .3)
        if q <= 0: continue
        yy = 270 + 62 * i + 12 * (1 - q); ei = con_alfa(emoji(em, 40), q); c.alpha_composite(ei, (44, int(yy - 34)))
        n = int(len(tx) * min(1, (a - .45 - .28 * i) / .35)); d.text((100, yy), tx[:n], font=fb, fill=B + (int(255 * q),), anchor='ls')
        if em2 and n == len(tx): c.alpha_composite(con_alfa(emoji(em2[0], 40), q), (int(112 + fb.getlength(tx)), int(yy - 34)))
    ql = eo((a - 1.45) / .3)
    if ql > 0:   # fila del link
        on = a >= tap; k = math.exp(-max(a - tap, 0) / .16) if on else 0
        fl = Fo('Nunito-Black', 46); lw = fl.getlength(P['link']); yl = 470
        if on: d.rounded_rectangle((28, yl - 44, 112 + lw + 24, yl + 24), 34, fill=AZ + (int(70 + 80 * k),))
        g = emoji('🔗', 40); c.alpha_composite(con_alfa(g, ql), (46, yl - 38))
        d.text((104, yl + 2), P['link'], font=fl, fill=(AZ2 if not on else B) + (int(255 * ql),), anchor='ls')
        d.line((104, yl + 10, 104 + lw, yl + 10), fill=AZ2 + (int(200 * ql * (1 - k) if on else 200 * ql),), width=3)
    x, y, z = _entrada(base, t, t0, c, cy=CY - 15)
    onda(base, x + (104 + Fo('Nunito-Black', 46).getlength(P['link']) / 2) * z, y + 455 * z, a - tap, 30, 140)
    if a > tap + .35:   # al pulsar: se abre KometaSym
        q = a - tap - .35; kw, kh = 760, 150; kx, ky = W // 2 - kw // 2, int(y + th * z + 30)
        k = cristal(base, (kx, ky, kx + kw, ky + kh), 40, tinte=(40, 30, 12), k=.62, borde=110); dk = ImageDraw.Draw(k)
        lg = avatar(112, LOGO_KS); k.alpha_composite(lg, (22, kh // 2 - lg.height // 2))
        dk.text((160, 68), 'KometaSym', font=Fo('Nunito-Black', 50), fill=GO + (255,), anchor='ls')
        dk.text((160, 116), 'Crea videos como este', font=Fo('Nunito-Black', 36), fill=(235, 230, 220, 255), anchor='ls')
        k = escala(con_alfa(k, eo(q / .3)), .9 + .1 * rebote(q / .35))
        base.alpha_composite(k, (W // 2 - k.width // 2, ky + int(30 * (1 - eo(q / .35)))))
    if False:
        q = a - tap - .25; g = con_alfa(emoji('👆', 96), eo(q / .3))
        base.alpha_composite(g, (int(x + (120 + Fo('Nunito-Black', 46).getlength(P['link'])) * z), int(y + 470 * z + 14 * abs(math.sin(q * 5)))))

FRASES = {
    'seguir': [(0, [('Síguenos', GO)]), (1.0, [('para', B), ('no', GR), ('perderte', GO)]), (2.2, [('nada', B), ('del', GR), ('espacio.', GO)])],
    'guardar': [(0, [('Compártelo', GO)]), (1.0, [('y', GR), ('guarda', B), ('este', GR), ('video', GO)]), (2.2, [('para', B), ('verlo', GR), ('otra', B), ('vez.', GO)])],
    'link': [(0, [('¿Quieres', B), ('crear', GO)]), (.9, [('videos', B), ('así?', GO)]), (1.9, [('Entra', B), ('al', GR), ('link', GO)]), (2.9, [('de', GR), ('la', GR), ('descripción', GO)])],
}

def aplicar(im, t, tipo, t0, frases=None, fin=None, cy=915):
    global CY; CY = cy
    """dibuja el cierre 'tipo' que empieza en t0 (segundos). fin: desvanecer al final (opcional)"""
    if t < t0: return im
    base = im if im.mode == 'RGBA' else im.convert('RGBA')
    {'seguir': seguir, 'guardar': guardar, 'link': link}[tipo](base, t, t0)
    fr = frases or FRASES[tipo]; act = [x for x in fr if t - t0 >= x[0]][-1]
    frase(base, t, t0 + act[0], act[1])
    return base

def sonidos(tipo, t0):
    ev = [(t0, 'whoosh'), (t0 + .05, 'pop')]
    if tipo == 'seguir': ev += [(t0 + 1.35, 'clic'), (t0 + 1.4, 'ding')]
    if tipo == 'guardar': ev += [(t0 + 1.1, 'clic'), (t0 + 1.9, 'clic'), (t0 + 1.95, 'ding')]
    if tipo == 'link': ev += [(t0 + .45, 'pop'), (t0 + 2.15, 'clic'), (t0 + 2.2, 'ding')]
    return ev

ROTACION = ['seguir', 'guardar', 'link']   # alternar en este orden entre vídeos
