"""Heat layer for the ThreadLab map preview: Mexico City surface heat on clear summer days
(Landsat 8-9, from data/detail/mexico-city), rendered sharp on the same frame as the place portrait.
Writes assets/portraits/mexico-city-heat.webp (transparent where heat is at or below the city's typical).
Run: python3 -I pipeline/lab_preview.py
"""
import json, os, glob
import numpy as np
from scipy.spatial import cKDTree
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = json.load(open(os.path.join(ROOT, 'pipeline', 'portrait_frames.json')))
fr = [p for p in F['places'] if p['slug'] == 'mexico-city'][0]
W, H = F['w'] * F['scale'], F['h'] * F['scale']
lat, lng, heat = [], [], []
for f in glob.glob(os.path.join(ROOT, 'data', 'detail', 'mexico-city', '*.json')):
    if f.endswith('index.json'): continue
    t = json.load(open(f))
    for a, b, h in zip(t['lat'], t['lng'], t['heat']):
        if h is None: continue
        lat.append(a); lng.append(b); heat.append(h)
lat, lng, heat = np.array(lat), np.array(lng), np.array(heat, float)
(x0, y0), (x1, y1) = fr['bounds']
def merc(la): return np.log(np.tan(np.pi / 4 + np.radians(la) / 2))
gx = np.linspace(x0, x1, W); gy = np.linspace(merc(y1), merc(y0), H)   # web mercator rows, like the map render
PX, PY = np.meshgrid(gx, gy)
kx = np.cos(np.radians(lat.mean()))
tree = cKDTree(np.c_[lng * kx, merc(lat) * 180 / np.pi])
d, idx = tree.query(np.c_[PX.ravel() * kx, PY.ravel() * 180 / np.pi])
near = (d < 0.0011).reshape(H, W)          # within about one cell
h = heat[idx].reshape(H, W)
t = np.clip(h / 6.0, 0, 1)                 # 0 to +6 °C above the city's typical
stops = np.array([[255, 222, 128], [242, 140, 40], [196, 52, 30], [128, 16, 40]], float)
pos = t * (len(stops) - 1); i0 = np.minimum(pos.astype(int), len(stops) - 2); fr_ = (pos - i0)[..., None]
rgb = stops[i0] * (1 - fr_) + stops[i0 + 1] * fr_
alpha = np.where(near & (h > 0.5), np.clip(0.45 + 0.5 * t, 0, 0.92), 0) * 255
img = Image.fromarray(np.dstack([rgb, alpha]).astype(np.uint8), 'RGBA')
o = os.path.join(ROOT, 'assets', 'portraits', 'mexico-city-heat.webp'); img.save(o, 'WEBP', quality=82, method=6)
print(o, os.path.getsize(o) // 1024, 'KB', 'cells', len(heat), 'range', round(float(heat.min()), 1), round(float(heat.max()), 1))
