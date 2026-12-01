"""Topic layers for news pictures: each place's flood screening and surface heat, drawn on the
same frame as its map portrait so the two images stack exactly.
Writes assets/portraits/topic/<slug>-flood.webp and <slug>-heat.webp (transparent outside the layer).
  flood: the 0-1 flood screening score per grid cell (low ground close to water). A screening
         measure, not a flood forecast or a flood map.
  heat:  satellite surface temperature relative to the region's typical (lst_rel, °C), shown
         from +0.5 to +6 °C. Surface heat, not air temperature.
Run: python3 -I pipeline/topic_layers.py [slug ...]
"""
import json, os, sys, math
from PIL import Image, ImageDraw
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = json.load(open(os.path.join(ROOT, 'pipeline', 'portrait_frames.json')))
W, H, SS = F['w'] * F['scale'], F['h'] * F['scale'], 2          # draw at 2x, then downscale for clean edges
OUT = os.path.join(ROOT, 'assets', 'portraits', 'topic'); os.makedirs(OUT, exist_ok=True)

def merc(la): return math.log(math.tan(math.pi / 4 + math.radians(la) / 2))
def ramp(stops, t):
    t = min(1, max(0, t)); p = t * (len(stops) - 1); i = min(int(p), len(stops) - 2); f = p - i
    return tuple(round(stops[i][k] * (1 - f) + stops[i + 1][k] * f) for k in range(3))
FLOOD = [(150, 205, 232), (74, 150, 210), (36, 104, 184)]
HEAT = [(255, 222, 128), (242, 140, 40), (196, 52, 30), (128, 16, 40)]

def render(fr):
    p = os.path.join(ROOT, 'data', 'places', fr['slug'] + '.json')
    if not os.path.exists(p): return None
    c = json.load(open(p))['cells']
    (x0, y0), (x1, y1) = fr['bounds']; m0, m1 = merc(y0), merc(y1)
    def px(lat, lng): return ((lng - x0) / (x1 - x0) * W * SS, (m1 - merc(lat)) / (m1 - m0) * H * SS)
    out = {}
    for name in ('flood', 'heat'):
        img = Image.new('RGBA', (W * SS, H * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(img); n = 0
        for i, poly in enumerate(c['poly']):
            if not poly: continue
            if name == 'flood':
                v = c['flood'][i]
                if v is None or v < 0.15 or (c.get('water') and (c['water'][i] or 0) > 0.5): continue   # open water is not "flood-prone land"
                col, a = ramp(FLOOD, (v - 0.15) / 0.85), 0.3 + 0.35 * v
            else:
                v = c['lst_rel'][i] if c.get('lst_rel') else None
                if v is None or v <= 0.5: continue
                col, a = ramp(HEAT, v / 6.0), 0.45 + 0.5 * min(1, v / 6.0)
            pts = [px(poly[k], poly[k + 1]) for k in range(0, len(poly) - 1, 2)]
            d.polygon(pts, fill=col + (round(255 * min(a, 0.9)),)); n += 1
        if not n: continue
        o = os.path.join(OUT, f"{fr['slug']}-{name}.webp")
        img.resize((W, H), Image.LANCZOS).save(o, 'WEBP', quality=80, method=6); out[name] = os.path.getsize(o)
    return out

if __name__ == '__main__':
    only = set(sys.argv[1:]); tot = 0; made = 0
    for fr in F['places']:
        if only and fr['slug'] not in only: continue
        r = render(fr) or {}
        tot += sum(r.values()); made += len(r)
    print('layers', made, 'total KB', tot // 1024)
