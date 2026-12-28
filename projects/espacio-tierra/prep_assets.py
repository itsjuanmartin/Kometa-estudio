"""Descarga y prepara lo que usa tierra.py y no va en git (≈ 300 MB):
  tex/       texturas Poly Haven (CC0) a 2k: difusa + normal (+ desplazamiento)
  build/sat_suelo.npy, build/sat_nubes.npy   foto real Sentinel‑2 (ESA Copernicus), tesela 30TUN, julio 2023:
             un día despejado (suelo) y otro con cúmulos (capa de nubes = lo que brilla de más respecto al despejado).
python3 prep_assets.py"""
import os, urllib.request, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); os.makedirs('tex', exist_ok=True); os.makedirs('build', exist_ok=True)
PH = ['aerial_grass_rock', 'aerial_rocks_02', 'cliff_side', 'dark_rock', 'forest_ground_04', 'lichen_rock', 'marble_cliff_02', 'quarry_wall',
      'red_laterite_soil_stones', 'rock_boulder_cracked', 'rock_face']
for t in PH:
    for k in ('diff', 'nor_gl', 'disp'):
        q = f'tex/{t}_{k}.jpg'
        if os.path.exists(q): continue
        try: b = urllib.request.urlopen(f'https://dl.polyhaven.org/file/ph-assets/Textures/jpg/4k/{t}/{t}_{k}_4k.jpg').read()
        except Exception: continue
        im = cv2.imdecode(np.frombuffer(b, np.uint8), 1); cv2.imwrite(q, cv2.resize(im, (2048, 2048), interpolation=cv2.INTER_AREA), [1, 95]); print(q)
S2 = 'https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/30/T/UN/2023/7/'
def tci(sc):
    q = f'build/{sc}_TCI.tif'
    if not os.path.exists(q): urllib.request.urlretrieve(S2 + sc + '/TCI.tif', q)
    im = cv2.imread(q, 1); h, w = im.shape[:2]; cy, cx = int(h * .56), int(w * .50)
    return im[cy - 3000:cy + 3000, cx - 3000:cx + 3000, ::-1].astype(np.float32) / 255
if not os.path.exists('build/sat_nubes.npy'):
    A = tci('S2A_30TUN_20230710_0_L2A'); B = tci('S2B_30TUN_20230725_0_L2A')
    la, lb = A.mean(2), B.mean(2)
    al = cv2.GaussianBlur(np.clip((lb - la - .10) / .30, 0, 1), (0, 0), 1.2)
    sh = cv2.GaussianBlur(np.clip(lb / (la + .02), .35, 1) * (al < .05) + 1 * (al >= .05), (0, 0), 2)   # sombra de cada nube en el suelo
    G = A * sh[..., None]; C = np.where(al[..., None] > 0, np.clip(B * 1.05, 0, 1), 1)
    np.save('build/sat_suelo.npy', (np.clip(G, 0, 1) * 255).astype(np.uint8)[..., ::-1].copy())
    np.save('build/sat_nubes.npy', np.dstack([(C * 255).astype(np.uint8)[..., ::-1], (al * 255).astype(np.uint8)]))
