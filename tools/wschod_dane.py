"""Dane do nakładanych sektorów (marina, retmanska, szkola, zakupy…): domy, ulice, las, pomosty i parkingi z Overture Maps (OpenStreetMap, ODbL) i wysokości Copernicus DEM. Układ jak w okolice_dane.py.
Użycie: python wschod_dane.py <katalog mapa> <katalog pog/dane> <dem.tif> <nazwa> x0 y0 x1 y1  →  tools/<nazwa>.json"""
import sys, json, math, pickle, numpy as np, shapely, tifffile
from pathlib import Path
from shapely import wkb
from shapely.geometry import box
from scipy.ndimage import map_coordinates, gaussian_filter
A, B, DEM, N = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], sys.argv[4]; x0, y0, x1, y1 = map(float, sys.argv[5:9]); LA, LO = 52.51348, 21.07310; KX, KY = 111320 * math.cos(math.radians(LA)), 111230; R = box(x0, y0, x1, y1).buffer(90, join_style='mitre')
def wez(f, okno=R):
    w = {}
    for k in (A, B):
        p = k / f'{f}.pkl'
        if not p.exists(): continue
        for r in pickle.load(open(p, 'rb')):
            if r['id'] in w: continue
            g = shapely.transform(wkb.loads(r['geometry']), lambda c: (c - [LO, LA]) * [KX, KY])
            if g.intersects(okno): w[r['id']] = (r, g)
    return list(w.values())
nm = lambda r: (r.get('names') or {}).get('primary'); rn = lambda c, d=1: [[round(a, d), round(b, d)] for a, b, *_ in c]; pol = lambda g: [p for p in getattr(g, 'geoms', [g]) if p.geom_type == 'Polygon']; lin = lambda g: [p for p in getattr(g, 'geoms', [g]) if p.geom_type == 'LineString']
O = dict(bud=[], dro=[], las=[], woda=[], ter=[], inne=[])
for r, g in wez('building'):
    for p in pol(g): O['bud'].append(dict(i=len(O['bud']), p=rn(p.exterior.coords[:-1]), **({'d': [rn(h.coords[:-1]) for h in p.interiors]} if p.interiors else {}), k=r.get('class'), n=nm(r), f=r.get('num_floors'), h=r.get('height')))
for r, g in wez('segment'):
    for p in lin(g.intersection(R)): O['dro'].append(dict(k=r.get('class'), n=nm(r), p=rn(p.coords)))
for f in ('land', 'land_use'):
    for r, g in wez(f):
        if g.area > 4e6: g = g.intersection(R)
        for p in pol(g.intersection(R)):
            if r.get('class') in ('wood', 'forest', 'scrub'): O['las'].append(rn(p.exterior.coords[:-1]))
            elif p.area > 60: O['ter'].append(dict(k=r.get('class'), n=nm(r), p=rn(p.exterior.coords[:-1])))
H = shapely.union_all([g.buffer(0) for r, g in wez('water') if g.geom_type != 'Point' and g.area > 2e4]).intersection(box(-300, -2100, 480, 2190)).simplify(.4); O['woda'] = [dict(p=rn(p.exterior.coords[:-1]), d=[rn(h.coords[:-1]) for h in p.interiors]) for p in pol(H) if p.area > 200]
for r, g in wez('infrastructure'):
    if r.get('class') in ('pier', 'fence', 'bus_stop', 'crossing', 'parking', 'parking_space', 'wall', 'bridge', 'traffic_signals', 'street_lamp', 'gate', 'bench', 'waste_basket'): O['inne'].append(dict(k=r['class'], n=nm(r), p=rn(g.coords) if g.geom_type in ('Point', 'LineString') else rn(pol(g)[0].exterior.coords)))
a = tifffile.imread(DEM); n = a.shape[1]; s = gaussian_filter(a.astype(float), 2.2); fl = lambda v: math.floor(v / 10) * 10; X = np.arange(fl(x0 - 130), x1 + 131, 10); Y = np.arange(fl(y0 - 130), y1 + 131, 10); XX, YY = np.meshgrid(X, Y); la, lo = LA + YY / KY, LO + XX / KX
O['dem'] = dict(x=float(X[0]), y=float(Y[0]), d=10, nx=len(X), ny=len(Y), z=(map_coordinates(s, [(53 - la) * 3600 - .5, (lo - 21) * n - .5], order=1) - 77.5).round(1).ravel().tolist())
json.dump(O, open(Path(__file__).parent / f'{N}.json', 'w'), ensure_ascii=False, separators=(',', ':')); print({k: len(v) for k, v in O.items()})
