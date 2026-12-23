"""Wycina dane do sektorów Narvil i Zatoka: budynki, drogi, las i woda (Overture Maps) oraz wysokości (Copernicus DEM GLO-30).
Użycie: python okolice_dane.py <katalog z mapą południa> <katalog z mapą północy> <dem.tif>  →  tools/narvil.json, tools/zatoka.json
Układ jak w mapa_dane.py: metry od rynku, x na wschód, y na północ."""
import sys, json, math, pickle, numpy as np, shapely, tifffile
from pathlib import Path
from shapely import wkb
from shapely.geometry import LineString, box
from shapely.ops import unary_union
from scipy.ndimage import map_coordinates, gaussian_filter
LA, LO = 52.51348, 21.07310; KX, KY = 111320 * math.cos(math.radians(LA)), 111230
def load(W, f): return [(r, shapely.transform(wkb.loads(r['geometry']), lambda c: (c - [LO, LA]) * [KX, KY])) for r in pickle.load(open(Path(W) / f'{f}.pkl', 'rb'))]
r1 = lambda c: [[round(x, 1), round(y, 1)] for x, y in c]
a = tifffile.imread(sys.argv[3]); n = a.shape[1]; s = gaussian_filter(a.astype(float), 2.2)
def dem(X, Y): la, lo = LA + Y / KY, LO + X / KX; return map_coordinates(s, [(53 - la) * 3600 - .5, (lo - 21) * n - .5], order=1) - 77.5
SEK = dict(
    narvil=(sys.argv[1], LineString([(177, -261), (131, -417), (121, -445), (92, -549), (84, -643), (52, -782), (-15, -953), (-78, -1336), (-138, -1476), (-179, -1566), (-189, -1612), (-231, -1604), (-308, -1613), (-388, -1586), (-404, -1639), (-414, -1665), (-431, -1722)]), box(-640, -1900, -215, -1540), box(-660, -1980, 480, -250)),
    zatoka=(sys.argv[2], LineString([(-203, 1410), (-198, 1576), (-196, 1650), (-190, 1750), (-190, 1935), (-143, 1984), (-73, 2017), (60, 2050), (260, 2102)]), box(-110, 1850, 240, 2110), box(-300, 280, 480, 2190)))
for naz, (W, TR, REJ, OB) in SEK.items():
    bud, dro, las, wod = [], [], [], []; ZAS = TR.buffer(62).union(REJ)
    for i, (r, g) in enumerate(load(W, 'building')):
        for p in getattr(g, 'geoms', [g]):
            if p.geom_type == 'Polygon' and p.area > 9 and p.intersects(ZAS) and p.centroid.y < 2160: p = shapely.geometry.polygon.orient(p); bud.append(dict(i=i, p=r1(p.exterior.coords[:-1]), **(dict(d=[r1(h.coords[:-1]) for h in p.interiors]) if p.interiors else {})))
    for r, g in load(W, 'segment'):
        if r['class'] is None: continue
        c = g.intersection(ZAS.buffer(40)); [dro.append(dict(k=r['class'], n=(r.get('names') or {}).get('primary'), p=r1(q.coords))) for q in getattr(c, 'geoms', [c]) if q.geom_type == 'LineString' and q.length > 4]
    L_ = unary_union([g.buffer(0) for r, g in load(W, 'land') if r.get('class') in ('forest', 'wood', 'scrub') and g.area < 3e6 and g.intersects(ZAS)]).intersection(ZAS.buffer(60)).simplify(.8)
    las = [r1(p.exterior.coords[:-1]) for p in getattr(L_, 'geoms', [L_]) if p.geom_type == 'Polygon' and p.area > 60]
    H_ = unary_union([g.buffer(0) for r, g in load(sys.argv[1], 'water') if g.geom_type != 'Point' and g.area > 2e4]).intersection(OB).simplify(.4); wod = [dict(p=r1(p.exterior.coords[:-1]), d=[r1(h.coords[:-1]) for h in p.interiors]) for p in getattr(H_, 'geoms', [H_]) if p.geom_type == 'Polygon' and p.area > 200]
    x0, y0, x1, y1 = OB.bounds; d = 10; nx, ny = int((x1 - x0) // d) + 1, int((y1 - y0) // d) + 1; X, Y = np.meshgrid(x0 + d * np.arange(nx), y0 + d * np.arange(ny))
    o = Path(__file__).parent / f'{naz}.json'; json.dump(dict(bud=bud, dro=dro, las=las, woda=wod, dem=dict(x=x0, y=y0, d=d, nx=nx, ny=ny, z=dem(X, Y).round(1).ravel().tolist())), open(o, 'w'), separators=(',', ':')); print(naz, 'budynki', len(bud), 'drogi', len(dro), 'las', len(las), 'woda', [(len(w['p']), len(w['d'])) for w in wod], o.stat().st_size // 1024, 'KB')
