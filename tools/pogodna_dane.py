"""Wycina dane do sektora Pogodna: drogi i budynki (Overture Maps) oraz wysokości (Copernicus DEM GLO-30).
Użycie: python pogodna_dane.py <katalog z building.pkl, segment.pkl> <dem.tif>  →  tools/pogodna.json
Układ jak w mapa_dane.py: metry od rynku, x na wschód, y na północ."""
import sys, json, math, pickle, numpy as np, shapely, tifffile
from pathlib import Path
from shapely import wkb
from shapely.geometry import LineString, box
from scipy.ndimage import map_coordinates, gaussian_filter
W, DEM = Path(sys.argv[1]), sys.argv[2]
LA, LO = 52.51348, 21.07310; KX, KY = 111320 * math.cos(math.radians(LA)), 111230
def load(f): return [(r, shapely.transform(wkb.loads(r['geometry']), lambda c: (c - [LO, LA]) * [KX, KY])) for r in pickle.load(open(W / f'{f}.pkl', 'rb'))]
TR = LineString([(-120, 31), (-242, 31), (-240, 81), (-238, 182), (-235, 272), (-232, 397), (-229, 500), (-226, 598), (-224, 682), (-219, 844), (-216, 956), (-214, 1055), (-210, 1166), (-209, 1214), (-206, 1330)])
REJ = box(-470, 1120, -165, 1420)
r1 = lambda c: [[round(x, 1), round(y, 1)] for x, y in c]
bud, dro = [], []
for i, (r, g) in enumerate(load('building')):
    for p in getattr(g, 'geoms', [g]):
        if p.geom_type == 'Polygon' and p.area > 9 and (p.distance(TR) < 62 or p.intersects(REJ)) and p.centroid.x < -133: bud.append(dict(i=i, p=r1(shapely.geometry.polygon.orient(p).exterior.coords[:-1])))
for r, g in load('segment'):
    for l in getattr(g, 'geoms', [g]):
        if l.geom_type == 'LineString' and (l.distance(TR) < 70 or l.intersects(REJ)): c = l.intersection(TR.buffer(130).union(REJ.buffer(60))); [dro.append(dict(k=r['class'], n=(r.get('names') or {}).get('primary'), p=r1(q.coords))) for q in getattr(c, 'geoms', [c]) if q.geom_type == 'LineString' and q.length > 4]
a = tifffile.imread(DEM); n = a.shape[1]; s = gaussian_filter(a[1300:1960, 0:460].astype(float), 2.6); d = 10; X0, Y0, NX, NY = -640, -80, 56, 166
X, Y = np.meshgrid(X0 + d * np.arange(NX), Y0 + d * np.arange(NY)); la, lo = LA + Y / KY, LO + X / KX
z = map_coordinates(s, [(53 - la) * 3600 - .5 - 1300, (lo - 21) * n - .5], order=3) - 77.5
o = Path(__file__).parent / 'pogodna.json'; json.dump(dict(bud=bud, dro=dro, dem=dict(x=X0, y=Y0, d=d, nx=NX, ny=NY, z=z.round(1).ravel().tolist())), open(o, 'w'), separators=(',', ':')); print(len(bud), len(dro), o.stat().st_size // 1024, 'KB')
