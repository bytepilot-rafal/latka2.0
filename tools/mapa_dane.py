"""Wycina centrum Serocka z danych Overture Maps (OpenStreetMap, ODbL) i modelu terenu Copernicus DEM do tools/mapa.json.
Użycie: python mapa_dane.py <folder z plikami *.pkl z Overture i dem.tif>
Układ: metry, x na wschód, y na północ, zero przy rynku; wysokość 0 = lustro Narwi."""
import sys, json, math, pickle, numpy as np, shapely
from pathlib import Path
from shapely import wkb
from shapely.geometry import box
from shapely.ops import linemerge
W = Path(sys.argv[1]); LA, LO, WODA = 52.51348, 21.07310, 77.5
KX, KY = 111320 * math.cos(math.radians(LA)), 111230; V = box(-260, -330, 520, 520)
def load(f):
    for r in pickle.load(open(W / f'{f}.pkl', 'rb')):
        g = shapely.transform(wkb.loads(r['geometry']), lambda c: (c - [LO, LA]) * [KX, KY])
        if g.intersects(V): yield r, g
name = lambda r: (r.get('names') or {}).get('primary') or ''
ring = lambda g: [[round(a, 2), round(b, 2)] for a, b, *_ in g.coords]
def polys(g): return [ring(p.exterior) for p in getattr(g, 'geoms', [g]) if p.geom_type == 'Polygon']
def lines(g): return [ring(p) for p in getattr(g, 'geoms', [g]) if p.geom_type == 'LineString']
D = dict(budynki=[dict(n=name(r), k=r['class'] or '', p=p) for r, g in load('building') for p in polys(g)],
    drogi=[dict(n=name(r), k=r['class'] or '', p=p) for r, g in load('segment') for p in lines(g)],
    woda=[p for r, g in load('water') if r['class'] != 'swimming_pool' for p in polys(g.intersection(V))],
    teren=[dict(k=r['class'] or '', p=p) for f in ('land', 'land_use') for r, g in load(f) for p in polys(g.intersection(V)) if r['class'] in ('beach', 'wood', 'forest', 'scrub', 'grass', 'grassland', 'park', 'garden')],
    drzewa=[[round(g.x, 1), round(g.y, 1)] for r, g in load('land') if g.geom_type == 'Point'],
    pomosty=[dict(p=p, linia=g.geom_type == 'LineString') for r, g in load('infrastructure') if r['class'] == 'pier' for p in polys(g) + lines(g)])
import tifffile; a = tifffile.imread(W / 'dem.tif'); n = a.shape[1]
xs = np.arange(-300, 561, 20); ys = np.arange(-360, 561, 20)
from scipy.ndimage import map_coordinates, gaussian_filter
s = gaussian_filter(a[1500:1960, 0:460], .8); X, Y = np.meshgrid(xs, ys); la, lo = LA + Y / KY, LO + X / KX
z = map_coordinates(s, [(53 - la) * 3600 - .5 - 1500, (lo - 21) * n - .5], order=3) - WODA
D['wys'] = dict(x0=-300, y0=-360, d=20, z=[[round(float(v), 2) for v in r] for r in z])
json.dump(D, open(Path(__file__).parent / 'mapa.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print({k: len(v) for k, v in D.items()}, Path(__file__).with_name('mapa.json').stat().st_size // 1024, 'KB')
