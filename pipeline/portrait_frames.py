"""Frames and city outlines for the place portraits.

For each place: the view to frame (the main body of the city, not far-off islands) and a smooth
outline traced from the city's own cells. Writes pipeline/portrait_frames.json, which the
GitHub workflow renders into sharp map portraits (pipeline/portraits_render.js).
Run: python3 -I pipeline/portrait_frames.py
"""
import json, os, glob
import numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
from skimage.measure import find_contours, approximate_polygon

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 1200, 540

def frame(slug):
    d = json.load(open(os.path.join(ROOT, 'data', 'places', slug + '.json')))
    c = d['cells']; lat, lng = np.array(c['lat']), np.array(c['lng'])
    inside = np.array(c.get('inside') or [1] * len(lat), bool)
    wat = np.nan_to_num(np.array(c.get('water') or [0] * len(lat), float))
    kx = np.cos(np.radians(lat.mean())); x, y = lng * kx, lat
    core = inside & (wat < 0.5)
    if core.sum() < 20: core = inside if inside.sum() > 20 else np.ones(len(x), bool)
    mx, my = np.median(x[core]), np.median(y[core]); dd = np.hypot(x[core] - mx, y[core] - my)
    keep = dd <= max(np.percentile(dd, 50) * 2.6, 1e-3)
    fx, fy = x[core][keep], y[core][keep]
    x0, x1, y0, y1 = fx.min(), fx.max(), fy.min(), fy.max()
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    span = max((x1 - x0) * 1.4, (y1 - y0) * 1.4 * W / H, 0.06)
    hw, hh = span / 2, span / 2 * H / W
    bounds = [[(cx - hw) / kx, cy - hh], [(cx + hw) / kx, cy + hh]]
    # Smooth outline of the city cells, traced on a fine grid over a wider area than the frame
    G = 700; gx = np.linspace(cx - hw * 1.6, cx + hw * 1.6, G); gy = np.linspace(cy - hh * 1.6 * W / H, cy + hh * 1.6 * W / H, G)
    PX, PY = np.meshgrid(gx, gy)
    dist, idx = cKDTree(np.c_[x, y]).query(np.c_[PX.ravel(), PY.ravel()])
    cell = np.sqrt(d.get('hex_km2', 0.11)) / 111.0
    m = (inside[idx] & (dist < cell * 1.2)).reshape(G, G).astype(float)
    step = gx[1] - gx[0]
    m = gaussian_filter(m, max(1.0, 0.55 * cell / step))
    rings = []
    for ct in find_contours(m, 0.5):
        if len(ct) < 12: continue
        ct = approximate_polygon(ct, tolerance=0.6)
        ring = [[round(float(np.interp(p[1], np.arange(G), gx) / kx), 5), round(float(np.interp(p[0], np.arange(G), gy)), 5)] for p in ct]
        if ring[0] != ring[-1]: ring.append(ring[0])
        rings.append(ring)
    return {'slug': slug, 'bounds': [[round(v, 5) for v in b] for b in bounds], 'outline': rings}

if __name__ == '__main__':
    out = []
    for p in sorted(glob.glob(os.path.join(ROOT, 'data', 'places', '*.json'))):
        s = os.path.basename(p)[:-5]
        try: out.append(frame(s))
        except Exception as e: print(s, 'FAILED', e)
    json.dump({'w': W // 2, 'h': H // 2, 'scale': 2, 'places': out}, open(os.path.join(ROOT, 'pipeline', 'portrait_frames.json'), 'w'), separators=(',', ':'))
    print(len(out), 'frames', os.path.getsize(os.path.join(ROOT, 'pipeline', 'portrait_frames.json')) // 1024, 'KB')
