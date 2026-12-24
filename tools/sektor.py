"""Dalsze sektory w skali 1:1: Hotel Narvil z drogą ulicą Rybaki i Cicha Zatoka z mostem. Wspólna część: teren, drogi, domy, las; miejsca opisują sektor_narvil.py i sektor_zatoka.py.
Użycie: python sektor.py <narvil|zatoka> <roboczy> <web/assets> [--geom] [--spp N] [--lw N], potem: python pogodna_koniec.py <roboczy> <web/assets> <nazwa>. Dane: tools/<nazwa>.json (okolice_dane.py)."""
import sys, ast, time, zlib, base64, shapely, shapely.prepared
from pathlib import Path
TU = Path(__file__).parent; sys.path.insert(0, str(TU)); from klocki import *; import klocki
from shapely.geometry import LineString, Point, Polygon, MultiPolygon, box as sbox
from shapely.ops import unary_union, nearest_points
from scipy.ndimage import map_coordinates
NAZWA = sys.argv[1]; WORK, A = Path(sys.argv[2]), Path(sys.argv[3]); WORK.mkdir(parents=True, exist_ok=True); arg = lambda n, d: type(d)(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d
SPP = arg('--spp', 48); D = json.load(open(TU / f'{NAZWA}.json')); MATS += ['znak', 'obraz', 'piach', 'krzew', 'plot', 'brama']; LIT += ['znak', 'piach', 'plot', 'brama']; TILE.update(znak=1, piach=4, plot=TILE.get('metal', 1), brama=TILE.get('metal', 1))
def wez(plik, *nazwy):
    """bierze z generatora Pogodnej wskazane funkcje, klasy i stałe, bez uruchamiania reszty"""
    s = (TU / plik).read_text(); L = s.split('\n'); zost = set(nazwy)
    for n in ast.parse(s).body:
        m = {n.name} if isinstance(n, (ast.FunctionDef, ast.ClassDef)) else {k.id for t in n.targets for k in ast.walk(t) if isinstance(k, ast.Name) and isinstance(k.ctx, ast.Store)} if isinstance(n, ast.Assign) else set()
        if m & zost: exec(compile(ast.Module([n], []), plik, 'exec'), globals()); zost -= m
    assert not zost, zost
# ================= wysokości: poziom Narwi = 0 =================
W_ = D['dem']; WZ = np.array(W_['z']).reshape(W_['ny'], W_['nx']); _t = zlib.decompress(base64.b64decode(json.load(open(A / 'teren.json'))[0])); _i = json.load(open(A / 'street.json'))['teren']; _n = _i['nx'] * _i['ny']; _v = np.frombuffer(_t[:2 * _n], 'u1').reshape(2, -1); MIA = (np.cumsum((_v[0].astype(int) + (_v[1].astype(int) << 8)).reshape(_i['ny'], _i['nx']), 1) & 65535) / 200 - 5
RZEKA = unary_union([Polygon(w['p']).buffer(0) for w in D['woda']]) if D['woda'] else Point(9e3, 9e3).buffer(2); BUD = [Polygon(b['p'], b.get('d') or []).buffer(0) for b in D['bud']]; BUD = [b if b.geom_type == 'Polygon' else max(b.geoms, key=lambda g_: g_.area) for b in BUD]; NR = {b['i']: k for k, b in enumerate(D['bud'])}; DOMY_ZR = set()
dem = lambda x, y: map_coordinates(WZ, [(np.asarray(y, float) - W_['y']) / W_['d'], (np.asarray(x, float) - W_['x']) / W_['d']], order=1, mode='nearest') - 5.9
gladko = lambda k: np.clip(k, 0, 1) ** 2 * (3 - 2 * np.clip(k, 0, 1)); miasto_z = lambda x, j: np.interp(x, _i['x'] + 2 * np.arange(_i['nx']), MIA[j])
PLASKO = []      # (wielokąt, wysokość albo f(x, y), szerokość przejścia): place, parkingi, nabrzeża, most
def _wys(X, Y):
    p = shapely.points(X, Y); w = shapely.contains(RZEKA, p); d = shapely.distance(RZEKA.boundary, p); L = dem(X, Y); br = np.minimum(d * .30, 1.7) + .05; k = gladko((d - 6) / 55); z = np.where(w, -np.minimum(.25 + d * .35, 3.2), np.maximum(br * (1 - k) + np.maximum(L, br) * k, .05)); z = SZWY(X, Y, z, w)
    for P_, h, r in PLASKO: d_ = shapely.distance(P_, p); kk = gladko(1 - d_ / r); z = z * (1 - kk) + (h(X, Y) if callable(h) else h) * kk
    return z
exec((TU / f'sektor_{NAZWA}.py').read_text().split('# ==== SCENA')[0])      # XG, YG, SP5, TRASA, SZWY, PLASKO
SX, SY = XG[0] - 60, YG[0] - 60; GX, GY = np.arange(SX, XG[1] + 62, 2.), np.arange(SY, YG[1] + 62, 2.); _X, _Y = np.meshgrid(GX, GY); GZ = _wys(_X.ravel(), _Y.ravel()).reshape(_X.shape); GZL = GZ.tolist()
g = lambda x, y: map_coordinates(GZ, [(np.asarray(y, float) - SY) / 2, (np.asarray(x, float) - SX) / 2], order=1, mode='nearest')
def g1(x, y): a, b = min(max((x - SX) / 2, 0), len(GX) - 1.001), min(max((y - SY) / 2, 0), len(GY) - 1.001); i, j = int(a), int(b); u, v = a - i, b - j; r, t = GZL[j], GZL[j + 1]; return (r[i] * (1 - u) + r[i + 1] * u) * (1 - v) + (t[i] * (1 - u) + t[i + 1] * u) * v
wez('pogodna.py', 'Os', 'ukladaj', 'nor', 'pasek', 'prostokat', 'obraz', 'znak', 'lampa', 'KREM', 'CR', 'dom_z_obrysu'); PUL = POG = Os(list(TRASA.coords)); ZIE = (.86, .95, .72)
exec((TU / 'pogodna_zielen.py').read_text()); exec((TU / 'pogodna_znaki.py').read_text().replace("ark.save(WORK / 'znak_c.png'); ark.save(A / 'pogodna-znaki.webp'", "ZNAKI(); ark.save(WORK / 'znak_c.png'); ark.save(A / f'{NAZWA}-znaki.webp'"))
wez('pogodna_ulica.py', 'krzak', 'siatka', 'pret', 'panele', 'szpaler', 'zaparkuj'); OBI, FLAGI, HOST = [], [], {}
# ================= drogi =================
SZ = dict(residential=2.7, tertiary=3.3, primary=3.8, service=2.3, living_street=2.6, unclassified=2.8, track=1.6, footway=.9, cycleway=1.2, path=.7, pedestrian=2); OSIE = [Os(r['p']) for r in D['dro'] if r['k'] in ('residential', 'tertiary', 'primary', 'service', 'living_street', 'unclassified') and LineString(r['p']).length > 3] or [PUL]
TER = sbox(XG[0], YG[0], XG[1], YG[1]); LAD = TER.buffer(40).difference(RZEKA); dr = lambda *k: unary_union([LineString(r['p']).buffer(SZ[r['k']]) for r in D['dro'] if r['k'] in k and LineString(r['p']).length > 3])
BLISKO = unary_union([TRASA.buffer(70), SP5.buffer(170)]).intersection(TER)
exec((TU / f'sektor_{NAZWA}.py').read_text().split('# ==== SCENA')[1])
exec((TU / 'pogodna_wypal.py').read_text())
