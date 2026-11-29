"""Map portraits for place cards: each city drawn from its own land cover, water and relief.

Reads data/places/<slug>.json (H3 cells with land-cover fractions and elevation) and writes
assets/portraits/<slug>.webp. No tiles and no outside data: what you see is the same data
Threadlands uses for its findings. Run: python3 -I pipeline/portraits.py [slug ...]
"""
import json, os, sys, glob
import numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter, binary_dilation
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'assets', 'portraits')
W, H = 800, 360
PAL = {   # muted cartographic colors, tuned to the Threadlands greens and creams
    'water': (52, 108, 128), 'wetland': (84, 136, 122), 'river': (52, 108, 128),
    'tree': (46, 84, 58), 'shrub': (112, 132, 84), 'grass': (160, 172, 112),
    'crop': (206, 184, 128), 'bare': (222, 210, 186), 'built': (148, 142, 136),
}
OPEN_WATER = np.array(PAL['water'], float)
PAPER = np.array((236, 232, 222), float)   # beyond the data: plain paper, not invented land or sea

def render(slug):
    d = json.load(open(os.path.join(ROOT, 'data', 'places', slug + '.json')))
    c = d.get('cells') or {}
    if not c.get('lat'): return None
    lat, lng = np.array(c['lat']), np.array(c['lng'])
    inside = np.array(c.get('inside') or [1] * len(lat), bool)
    kx = np.cos(np.radians(lat.mean()))
    x, y = lng * kx, lat
    # Frame the city itself (inside cells), with room around it for water and land that shape it
    wat_c = np.nan_to_num(np.array(c.get('water') or [0] * len(lat), float))
    core = inside & (wat_c < 0.5)
    if core.sum() < 20: core = inside if inside.sum() > 20 else np.ones(len(x), bool)
    # Frame the main body of the city: far-off islands inside the city limits (Farallones, Izu) would shrink it to a dot
    mx, my = np.median(x[core]), np.median(y[core]); dd = np.hypot(x[core] - mx, y[core] - my)
    keep = dd <= max(np.percentile(dd, 50) * 2.6, 1e-3)
    fx, fy = x[core][keep], y[core][keep]
    x0, x1 = fx.min(), fx.max(); y0, y1 = fy.min(), fy.max()
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    cell_deg = np.sqrt(d.get('hex_km2', 0.11)) / 111.0
    span = max((x1 - x0) * 1.4, (y1 - y0) * 1.4 * W / H, 0.06, cell_deg * 34)   # never so close that single cells show
    half_w, half_h = span / 2, span / 2 * H / W
    gx = np.linspace(cx - half_w, cx + half_w, W); gy = np.linspace(cy + half_h, cy - half_h, H)
    PX, PY = np.meshgrid(gx, gy)
    tree = cKDTree(np.c_[x, y])
    dist, idx = tree.query(np.c_[PX.ravel(), PY.ravel()])
    cell_r = np.sqrt(d.get('hex_km2', 0.11) / 2.6) / 111.0 * 1.6
    missing = (dist > cell_r).reshape(H, W)
    idx = idx.reshape(H, W)
    # Cells far out at sea were left out of the data, so a gap next to water is sea; a gap next to land is just the edge of the data
    sea = np.zeros((H, W), bool)
    mi = np.flatnonzero(missing)
    if len(mi):
        _, kn = tree.query(np.c_[PX.ravel()[mi], PY.ravel()[mi]], k=16)
        sea.ravel()[mi] = wat_c[kn].mean(axis=1) > 0.5
        sea = gaussian_filter(sea.astype(float), 4) > 0.5
        sea &= missing
    edge_of_data = missing & ~sea

    rgb = np.zeros((H, W, 3))
    total = np.zeros((H, W))
    for k, col in PAL.items():
        if k not in c or k == 'river': continue
        f = np.nan_to_num(np.array(c[k], float))[idx]
        rgb += f[..., None] * np.array(col, float); total += f
    total[total < 1e-6] = 1
    rgb /= total[..., None]
    rgb[sea] = OPEN_WATER
    rgb[edge_of_data] = PAPER
    px_per_cell = np.sqrt(d.get('hex_km2', 0.11)) / 111.0 / (span / W)
    rgb = np.stack([gaussian_filter(rgb[..., i], min(8.0, max(1.0, 0.32 * px_per_cell))) for i in range(3)], -1)
    fade = gaussian_filter(edge_of_data.astype(float), 10)
    rgb = rgb * (1 - fade[..., None]) + PAPER * fade[..., None]

    # Relief: soft hillshade from the cell elevations
    el = np.nan_to_num(np.array(c.get('elev') or [0] * len(lat), float))[idx].astype(float)
    el[missing] = 0
    el = gaussian_filter(el, 3)
    m_per_px = span / W * 111000
    dzdx = np.gradient(el, axis=1) / m_per_px; dzdy = np.gradient(el, axis=0) / m_per_px
    slope = np.arctan(1.6 * np.hypot(dzdx, dzdy)); aspect = np.arctan2(-dzdx, dzdy)
    az, alt = np.radians(315), np.radians(45)
    shade = np.sin(alt) * np.cos(slope) + np.cos(alt) * np.sin(slope) * np.cos(az - aspect)
    shade = 0.78 + 0.32 * (shade - shade.min()) / max(1e-6, shade.max() - shade.min())
    flat = gaussian_filter((np.hypot(dzdx, dzdy) < 0.002).astype(float), 2)
    shade = shade * (1 - flat) + 1.0 * flat
    rgb *= shade[..., None]

    # The city's own outline, as a thin light line
    ins = inside[idx] & ~missing
    edge = binary_dilation(ins, iterations=2) & ~ins
    edge = gaussian_filter(edge.astype(float), 0.7)
    rgb = rgb * (1 - 0.85 * edge[..., None]) + np.array([248, 244, 234]) * 0.85 * edge[..., None]

    img = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, slug + '.webp'); img.save(p, 'WEBP', quality=74, method=6)
    return os.path.getsize(p)

if __name__ == '__main__':
    slugs = sys.argv[1:] or sorted(os.path.basename(p)[:-5] for p in glob.glob(os.path.join(ROOT, 'data', 'places', '*.json')))
    tot = 0
    for s in slugs:
        try:
            n = render(s)
            if n: tot += n
            print(s, n)
        except Exception as e:
            print(s, 'FAILED', e)
    print('total KB', tot // 1024)
