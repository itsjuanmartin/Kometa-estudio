"""Iconos de los 9 mundos (y la Luna, Europa, Titán) para la fila y el marcador -> build/iconos/NOMBRE.png (RGBA)"""
import os, sys, numpy as np, cv2, math
os.environ['RH'] = '512'
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import mundos as M
out = HERE + '/build/iconos'; os.makedirs(out, exist_ok=True)
pl = np.load(HERE + '/../../espacio-pluton/build/mapas.npz'); PT = M.F32(cv2.resize(pl['P'][:, ::-1], (2048, 1024), interpolation=cv2.INTER_AREA) * 1.3)
M.TXS['pluto'] = PT
def tx_simple(fn, tint=None):
    im = cv2.imread(fn)[..., ::-1].astype(np.float32) / 255
    if tint is not None: g = im.mean(2, keepdims=True); im = g * np.array(tint, np.float32)
    return M.F32(cv2.resize(im ** 2.2, (2048, 1024), interpolation=cv2.INTER_AREA))
TX = '/tmp/claude-0/s/074450258894/scratchpad/tex/'
M.TXS['moon'] = tx_simple(TX + '2k_moon.jpg')
L = [('mercurio', 'mercury', {}, 1.0), ('venus', 'venus_atmosphere', dict(atm=(.55, .40, .18)), 1.0), ('tierra', 'earth', dict(atm=(.18, .45, 1.2), eje=(0, -.4, .92), giro=1.2), 1.0),
     ('marte', 'mars', dict(atm=(.32, .15, .08)), 1.0), ('jupiter', 'jupiter', dict(atm=(.16, .12, .08)), 1.0), ('saturno', 'saturn', dict(anillo='saturn', atm=(.13, .11, .06), eje=(.25, -.35, .9)), 2.35),
     ('urano', 'uranus', dict(anillo='urano', r01=(1.36, 1.56), atm=(.09, .26, .30), eje=(.99, 0, .14)), 1.6), ('neptuno', 'neptune', dict(atm=(.07, .16, .55)), 1.0), ('pluton', 'pluto', {}, 1.0), ('luna', 'moon', {}, 1.0)]
L += [('europa', 'europa', {}, 1.0), ('titan', 'titan', dict(atm=(1.1, .62, .22)), 1.0)]
if len(sys.argv) > 1: L = [l for l in L if l[0] in sys.argv[1:]]
for nom, tx, op, ext in L:
    d = 6.5 * ext; c = M.cam(np.array([d * .97, -d * .2, d * .12]), (0, 0, 0), fov=56)
    im = M.globo(c, tx, sol=(1, -.9, .45), estrellas=0., **op)
    rgb = M.tono(im, 1.35); a = np.clip(im.max(2) * 40, 0, 1)
    a = cv2.GaussianBlur(a, (0, 0), .7); ys, xs = np.where(a > .02); y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max(); pad = 6
    crop = np.dstack([rgb, a])[max(0, y0 - pad):y1 + pad, max(0, x0 - pad):x1 + pad]
    cv2.imwrite(f'{out}/{nom}.png', (np.clip(crop[..., [2, 1, 0, 3]], 0, 1) * 255).astype(np.uint8)); print(nom, crop.shape)
