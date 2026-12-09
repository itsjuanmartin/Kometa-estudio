"""Satellite-textured maps in the same sinusoidal projection as scenes/geo.js (NASA Blue Marble, public domain).
   python3 story/build_sat.py  -> assets/sat_sa.jpg, assets/sat_<cmp>.jpg + assets/sat.json (origins)"""
import json, math, os, numpy as np
from PIL import Image
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = np.asarray(Image.open(f'{P}/assets/real/earth.jpg').convert('RGB')).astype(np.float32); Hs, Ws = src.shape[:2]
g = open(f'{P}/scenes/geo.js').read()
GEO = dict(S=float(g.split('S: ')[1].split(',')[0]), lon0=-60, cx=float(g.split('cx: ')[1].split(',')[0]), cy=float(g.split('cy: ')[1].split(' ')[0]))
S = GEO['S']
def sample(lon, lat):
    u = ((lon + 180) % 360) / 360 * Ws - 0.5; v = (90 - lat) / 180 * Hs - 0.5
    u0 = np.floor(u).astype(int); v0 = np.clip(np.floor(v).astype(int), 0, Hs - 2); fu = (u - u0)[..., None]; fv = (v - v0)[..., None]
    u0 %= Ws; u1 = (u0 + 1) % Ws
    a = src[v0, u0] * (1 - fu) + src[v0, u1] * fu; b = src[v0 + 1, u0] * (1 - fu) + src[v0 + 1, u1] * fu
    return a * (1 - fv) + b * fv
def render(x0, x1, y0, y1, lon0, latc, xoff, scale=2):
    xs = np.arange(x0, x1, 1 / scale); ys = np.arange(y0, y1, 1 / scale); X, Y = np.meshgrid(xs, ys)
    lat = latc - Y / S; xsn = (X + xoff) / S; lon = lon0 + xsn / np.maximum(np.cos(np.radians(lat)), 0.05)
    img = sample(lon, np.clip(lat, -89.9, 89.9)); return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
meta = {}
# South America: px space of geo.js (x = (x_s - cx)*S, y = -(lat - cy)*S)
box = (-700, 700, -620, 620)
render(*box, GEO['lon0'], GEO['cy'], GEO['cx'] * S).save(f'{P}/assets/sat_sa.jpg', quality=92); meta['sa'] = dict(x=box[0], y=box[2], w=box[1] - box[0], h=box[3] - box[2])
# comparison countries need their own lon0 / centroid (same as build_geo.py)
fc = json.load(open('/tmp/claude-0/s/941175364898/scratchpad/geo/ne.geojson'))
for iso, name, lon0 in [('RUS', 'rusia', 100), ('CAN', 'canada', -96), ('CHN', 'china', 104), ('USA', 'eeuu', -105)]:
    f = next(f for f in fc['features'] if f['properties'].get('ADM0_A3') == iso); cs = f['geometry']['coordinates']
    ps = [p[0] for p in cs] if f['geometry']['type'] == 'MultiPolygon' else [cs[0]]
    if iso == 'USA': ps = [p for p in ps if min(x for x, _ in p) > -130 or max(y for _, y in p) > 50]
    def sinu(lon, lat):
        l = lon - lon0; l = l + 360 if l < -180 else l - 360 if l > 180 else l; return l * math.cos(math.radians(lat)), lat
    pp = [[sinu(x, y) for x, y in p] for p in ps]; cy = sum(y for p in pp for _, y in p) / sum(len(p) for p in pp)
    xs = [x * S for p in pp for x, _ in p]; ys = [-(y - cy) * S for p in pp for _, y in p]
    b = (int(min(xs)) - 20, int(max(xs)) + 20, int(min(ys)) - 20, int(max(ys)) + 20)
    render(*b, lon0, cy, 0).save(f'{P}/assets/sat_{name}.jpg', quality=90); meta[name] = dict(x=b[0], y=b[2], w=b[1] - b[0], h=b[3] - b[2])
json.dump(meta, open(f'{P}/assets/sat.json', 'w')); print(meta)
