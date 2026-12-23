"""Sektor Pogodna w skali 1:1: 11 Listopada od x = -130, Pułtuska i osiedle przy Pogodnej z domem nr 5 (tools/pogodna_dom.py).
Użycie: python pogodna.py <roboczy> <web/assets> [--geom] [--spp N] [--lw N]
Potem: python pogodna_koniec.py <roboczy> <web/assets>. Dane wejściowe: tools/pogodna.json (tools/pogodna_dane.py)."""
import sys, time, zlib, base64, shapely, shapely.prepared
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); from klocki import *; import klocki
from shapely.geometry import LineString, Point, Polygon, MultiPolygon, box as sbox
from shapely.ops import unary_union, nearest_points
WORK, A = Path(sys.argv[1]), Path(sys.argv[2]); WORK.mkdir(parents=True, exist_ok=True); arg = lambda n, d: type(d)(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d
SPP = arg('--spp', 48); D = json.load(open(Path(__file__).parent / 'pogodna.json')); MATS += ['znak', 'obraz']; LIT += ['znak', 'piach']; TILE.update(znak=1, piach=4); MATS += ['piach', 'krzew', 'plot', 'brama']; LIT += ['plot', 'brama']; TILE.update(plot=TILE.get('metal', 1), brama=TILE.get('metal', 1))      # krzew: liście, które uginają się pod motorem i nie mają kolizji
XG, YG = (-480, -120), (4, 1424)      # siatka terenu do jazdy
# ================= wysokości =================
from scipy.ndimage import map_coordinates
W_ = D['dem']; WZ = np.array(W_['z']).reshape(W_['ny'], W_['nx']); _t = zlib.decompress(base64.b64decode(json.load(open(A / 'teren.json'))[0])); _i = json.load(open(A / 'street.json'))['teren']; _n = _i['nx'] * _i['ny']; _v = np.frombuffer(_t[:2 * _n], 'u1').reshape(2, -1); MIA = (np.cumsum((_v[0].astype(int) + (_v[1].astype(int) << 8)).reshape(_i['ny'], _i['nx']), 1) & 65535)[:, 0] / 200 - 5      # wysokości miasta na zachodnim brzegu mapy
U5 = np.array((-333.9, 1248.2)); FX = np.array((-.3333, -.9428)); FY = np.array((-FX[1], FX[0])); KAT5 = math.atan2(FX[1], FX[0])      # Pogodna 5: narożnik północno-wschodni, w głąb działki, na wschód
def g0(x, y):
    x, y = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(y, float)); z = map_coordinates(WZ, [(y - W_['y']) / W_['d'], (x - W_['x']) / W_['d']], order=1, mode='nearest') - 5.9
    k = np.clip((-130 - x) / 60, 0, 1); k = k * k * (3 - 2 * k); m = np.interp(y, _i['y'] + 2 * np.arange(_i['ny']), MIA); w = np.clip((y - 60) / 60, 0, 1) * np.clip((-130 - x) / 20, 0, 1); return (m * (1 - w) + z * w) * (1 - k) + z * k
Z5 = float(g0(-340, 1246)[0]) + .02
def gd(x, y):
    d = np.hypot(np.maximum(np.abs(x + 341) - 10, 0), np.maximum(np.abs(y - 1248) - 8, 0)); k = np.clip(1 - d / 16, 0, 1); k = k * k * (3 - 2 * k); return g0(x, y) * (1 - k) + (Z5 - .02) * k
SX, SY, GX, GY = -800, -100, np.arange(-800, 202, 2.), np.arange(-100, 1802, 2.); _X, _Y = np.meshgrid(GX, GY); GZ = gd(_X.ravel(), _Y.ravel()).reshape(_X.shape); GZ += .035 * np.clip((-130 - _X) / 6, 0, 1); _H = (np.cumsum((_v[0].astype(int) + (_v[1].astype(int) << 8)).reshape(_i['ny'], _i['nx']), 1) & 65535) / 200 - 5; _a, _b = int((-130 - SX) // 2), int((_i['y'] - SY) // 2); _y0 = max(0, -_b); _n0 = len(GX) - _a; GZ[_b + _y0:_b + _i['ny'], _a:] = _H[_y0:, :_n0]; GZL = GZ.tolist()      # ta sama siatka 2 m, po której jeździ się w grze
g = lambda x, y: map_coordinates(GZ, [(np.asarray(y, float) - SY) / 2, (np.asarray(x, float) - SX) / 2], order=1, mode='nearest')
def g1(x, y): a, b = (x - SX) / 2, (y - SY) / 2; i, j = int(a), int(b); u, v = a - i, b - j; r, t = GZL[j], GZL[j + 1]; return (r[i] * (1 - u) + r[i + 1] * u) * (1 - v) + (t[i] * (1 - u) + t[i + 1] * u) * v
# ================= drogi =================
class Os:
    def __init__(s, p): s.l = LineString(p); s.L = s.l.length
    def pt(s, t, o=0, dz=0):
        """punkt na osi w odległości t, przesunięty o metrów w lewo"""
        a, b = s.l.interpolate(max(0, t - .4)), s.l.interpolate(min(s.L, t + .4)); d = math.hypot(b.x - a.x, b.y - a.y); c = s.l.interpolate(t); T = ((b.x - a.x) / d, (b.y - a.y) / d); x, y = c.x - T[1] * o, c.y + T[0] * o; return x, y, g1(x, y) + dz
    def kat(s, t): a, b = s.l.interpolate(max(0, t - .4)), s.l.interpolate(min(s.L, t + .4)); return math.atan2(b.y - a.y, b.x - a.x)
PUL = Os([(-243.5, -30), (-242, 31), (-240, 81), (-238, 182), (-235, 272), (-232, 397), (-229, 500), (-226, 598), (-224, 682), (-219, 844), (-216, 956), (-214, 1055), (-210, 1166), (-209, 1214), (-206, 1330), (-202, 1480)])
LIS = Os([(-126, 32), (-164, 30), (-231, 31), (-242, 31)]); POG = Os([(-209, 1214), (-223, 1217), (-269, 1232), (-315, 1249), (-352, 1261), (-359, 1264), (-430, 1289), (-500, 1311.4)]); WIO = Os([(-359, 1264), (-355, 1385), (-351, 1463)]); SLO = Os([(-210, 1166), (-222, 1169), (-348, 1211), (-407, 1231)])
WIE = Os([(-314.4, 1249), (-309, 1266), (-306, 1270.5), (-300, 1271), (-286, 1266), (-268.5, 1261.5), (-267, 1257), (-269, 1232)])
TRASA = LineString([(-130, 31.5), (-242, 31), *[p for p in PUL.l.coords[2:14]], *POG.l.coords[1:7]]); SP5 = Point(-340, 1255)
UTW = PUL.l.buffer(3.75, cap_style='flat').union(LIS.l.buffer(3.4, cap_style='flat')); BOCZ = [LineString(r['p']) for r in D['dro'] if r['k'] == 'residential' and r['n'] not in ('Pogodna', 'Wiosenna', '11 Listopada')] + [LineString(r['p']) for r in D['dro'] if r['k'] == 'tertiary' and r['n'] == 'Nasielska']; SERW = [LineString(r['p']) for r in D['dro'] if r['k'] == 'service']
BOCZNE = unary_union([l.buffer(2.7) for l in BOCZ]).difference(UTW); SZUTER = unary_union([POG.l.intersection(sbox(-362, 1200, -200, 1300)).buffer(2.35), WIO.l.buffer(1.9), WIE.l.buffer(1.7), Point(-356, 1264.5).buffer(4.5)]).difference(UTW)
KOLE = unary_union([LineString([POG.pt(t, o)[:2] for t in np.arange(158, POG.L, 4)]).buffer(.42) for o in (-.85, .85)]).difference(SZUTER)
WLOT = Polygon([POG.pt(0, -7)[:2], POG.pt(0, 7)[:2], POG.pt(9, 2.6)[:2], POG.pt(9, -2.6)[:2]]).difference(UTW); SZUTER = SZUTER.difference(WLOT)
POB = unary_union([POG.l.intersection(sbox(-470, 1200, -212, 1330)).parallel_offset(s * 2.5, 'left').buffer(.55) for s in (1, -1)]).buffer(0); SZUTER = SZUTER.difference(POB.difference(unary_union([WIO.l.buffer(2.2), WIE.l.buffer(2.0), Point(-359, 1264).buffer(5), Polygon([tuple(U5 - FY * u - FX * d) for u, d in ((6.0, 2), (12.6, 2), (13.2, 7.5), (5.6, 7.5))])])))      # trawiaste pobocza, przerwane przy wjazdach
SER = unary_union([l.buffer(1.7) for l in SERW if l.distance(SP5) > 60]).difference(unary_union([UTW, BOCZNE, SZUTER, WLOT]))
JEZ = unary_union([UTW, BOCZNE, SZUTER, WLOT, SER, KOLE])
CHO = unary_union([PUL.l.parallel_offset(7.0, 'right').buffer(1.6, cap_style='flat'), PUL.l.parallel_offset(7.2, 'left').buffer(1.0, cap_style='flat'), LIS.l.parallel_offset(4.6, 'left').buffer(.95, cap_style='flat'), LIS.l.parallel_offset(4.6, 'right').buffer(.95, cap_style='flat')]).difference(JEZ.buffer(.05)).intersection(sbox(-300, 10, -100, 1330))
hx = lambda u, d: tuple(U5 - FY * u - FX * d)      # punkt przed domem: u na zachód wzdłuż elewacji, d w stronę ulicy
PODJ = Polygon([hx(6.3, 0), hx(13.6, 0), hx(13.6, 3.9), hx(12.6, 4.6), hx(7.0, 4.6), hx(6.3, 3.9)]).difference(JEZ)
KOR_ = Polygon([hx(6.54, .02), hx(13.4, .02), hx(13.4, -1.4), hx(6.54, -1.4)])
REJ = sbox(-480, 1110, -160, 1424); ZAS = TRASA.buffer(80).union(PUL.l.buffer(80)).intersection(sbox(-330, -20, -130, 1424)).union(REJ); BUD = [Polygon(b['p']) for b in D['bud']]; NR = {b['i']: k for k, b in enumerate(D['bud'])}
POLE = Polygon([POG.pt(166, -4)[:2], (-355.4, 1278), WIO.pt(161, 3.6)[:2], (-480, 1424), (-480, POG.pt(278, -4)[1])]).buffer(0); PAS = Polygon([(-364, 1262), (-352, 1262), (-349, 1424), (-371.5, 1424), (-374.5, 1303), (-389, 1300), (-389, 1262)]).intersection(POLE); KUK = POLE.difference(PAS.buffer(.6)); SAM = dict(x=-371.5, y=1286.5, hd=math.radians(118))      # róg pola skoszony pod lotnisko
def ukladaj(pol, mat, col, d, dn, dz=0, war=.0, sk=False):
    x0, y0, x1, y1 = pol.bounds; pr = shapely.prepared.prep(pol); los = random.Random(3)
    for gx in np.arange(math.floor(x0 / d) * d, x1, d):
        for gy in np.arange(math.floor(y0 / d) * d, y1, d):
            k = sbox(gx, gy, gx + d, gy + d)
            if not pr.intersects(k): continue
            c = k if pr.contains(k) else pol.intersection(k)
            for h in getattr(c, 'geoms', [c]):
                if h.geom_type != 'Polygon' or h.area < .02: continue
                h = shapely.geometry.polygon.orient(h.simplify(.02)); e = list(h.exterior.coords)[:-1]; E = [e] if len(e) == 4 and not h.interiors and h.convex_hull.area - h.area < .01 else [list(t.exterior.coords)[:3] for t in shapely.constrained_delaunay_triangles(h).geoms]; cc = tuple(v * (1 + los.uniform(-war, war)) for v in col)
                for e in E:
                    e = (e + [e[2]])[:4]; q(mat, [(p[0], p[1], g1(*p[:2]) + dz) for p in e], (0, 0, 1), cc, dens=dn, ns=[nor(*p[:2]) for p in e])
    if sk:
        for p in getattr(pol, 'geoms', [pol]):
            for r in (p.exterior, *p.interiors):
                c = list(r.simplify(.05).segmentize(d).coords)
                for a, b in zip(c, c[1:]):
                    if math.dist(a, b) > .05: za, zb = g1(*a) + dz, g1(*b) + dz; n = (b[1] - a[1], a[0] - b[0], 0); q('plaster' if mat == 'paving' else mat, [(*a, za - .2), (*b, zb - .2), (*b, zb), (*a, za)], n, (.8, .8, .78) if mat == 'paving' else col, dens=dn)
def nor(x, y): a, b = (g1(x + .8, y) - g1(x - .8, y)) / 1.6, (g1(x, y + .8) - g1(x, y - .8)) / 1.6; l = math.sqrt(a * a + b * b + 1); return -a / l, -b / l, 1 / l
ZIE = (.86, .95, .72); PIACH = (1.12, 1.06, .96); BL_ = SP5.buffer(75).intersection(ZAS); DAL = ZAS.difference(BL_); LOKR = random.Random(8)
LATY = unary_union([Polygon([(p[0] + r * LOKR.uniform(.5, 1.1) * math.cos(a), p[1] + r * LOKR.uniform(.5, 1.1) * math.sin(a)) for a in np.arange(0, 6.28, .7)]).buffer(.15) for p, r in [(POG.pt(LOKR.uniform(8, 158), LOKR.uniform(-1.8, 1.8)), LOKR.uniform(.4, 1.9)) for _ in range(5)]]).intersection(SZUTER)
ukladaj(UTW, 'asphalt', (1.35, 1.35, 1.38), 7, 1.7); ukladaj(BOCZNE.intersection(ZAS), 'asphalt', (1.6, 1.55, 1.45), 6, .6); ukladaj(WLOT, 'paving', (.95, .95, .95), 4, .8); ukladaj(SER.intersection(ZAS), 'paving', (.8, .8, .8), 6, .5)
ZAP = lambda p, *inne: p.buffer(.16).difference(unary_union(inne))      # droga wchodzi pod trawę, żeby na styku nie było szpary
ukladaj(ZAP(SZUTER, UTW, WLOT, BOCZNE, PODJ, SER).difference(LATY), 'piach', PIACH, 2.5, 1.0, 0, .07); ukladaj(LATY, 'piach', (.80, .78, .75), 2.5, 1.0, 0, .12); ukladaj(ZAP(KOLE, SZUTER, UTW, WLOT), 'piach', (1.0, .92, .80), 5, .7, .0, .08); ukladaj(CHO.intersection(ZAS), 'paving', (1.25, .72, .6), 5, .6, .11, 0, True)
ukladaj(PODJ, 'cobble', (.62, .56, .54), 1.6, 1.2, .015); ukladaj(KOR_, 'paving', (1.0, .8, .66), 1.4, 1.2, .03)
TWAR = unary_union([JEZ, CHO, PODJ, KOR_]); ukladaj(POLE.difference(PAS).difference(TWAR), 'grass', (1.0, .78, .5), 10, .4, .02, .1); ukladaj(PAS.difference(TWAR), 'grass', (1.9, 1.8, 1.05), 5, 1.2, .02, .08)
RABY = unary_union([Polygon([hx(-9, 3.4), hx(4, 3.4), hx(4, 2.0), hx(1.2, 1.2), hx(-9, .6)])]); ukladaj(RABY, 'grass', (.45, .36, .26), 2.5, 1, .03)
RES = ZAS.difference(unary_union([TWAR, POLE, RABY])); ukladaj(RES.intersection(BL_), 'grass', ZIE, 3.5, .9, .03, .1); ukladaj(RES.intersection(DAL), 'grass', ZIE, 10, .5, .04, .1)
ukladaj(ZAS.buffer(150, join_style='mitre').difference(ZAS).intersection(sbox(-640, 560, 60, 1574)), 'grass', (.55, .62, .5), 40, .25, -.05)
print('teren', len(Q), flush=True)
def pasek(os, t0, t1, o0, o1, kol=(1.9, 1.9, 1.85), dz=.012, k=5):
    """malowanie na jezdni: krótki pas lekko nad asfaltem; tekstura próbkowana z małego kawałka"""
    t = np.linspace(t0, t1, max(1, round((t1 - t0) / k)) + 1)
    for a, b in zip(t, t[1:]): P_ = [os.pt(a, o0, dz), os.pt(b, o0, dz), os.pt(b, o1, dz), os.pt(a, o1, dz)]; q('paving', P_, (0, 0, 1), kol, uv=[(.30, .30), (.33, .30), (.33, .31), (.30, .31)], dens=.8)
tP = lambda y: PUL.l.project(Point(-225, y)); SKR = sorted([PUL.l.project(Point(l.coords[k])) for l in BOCZ + [POG.l, LIS.l] for k in (0, -1) if PUL.l.distance(Point(l.coords[k])) < 6]); blisko = lambda t, d: any(abs(t - s) < d for s in SKR)
ZEB = [PUL.l.project(Point(p)) for p in [(-240, 81), (-237, 195), (-232, 397), (-219, 838), (-209, 1192)]]
t = 70
while t < PUL.L - 160:
    ze = any(abs(t + 1 - z) < 7 for z in ZEB)
    if not blisko(t + 1, 8) and not ze:
        for o in (3.3, -3.42): pasek(PUL, t, t + 2, o, o + .12)
        if (t // 90) % 3 < 2: [pasek(PUL, t, t + 4, o, o + .11) for o in (.09, -.2)]
        elif t % 12 < 4: pasek(PUL, t, t + 4, -.06, .06)
    t += 4
for z in ZEB:
    for k in range(7): pasek(PUL, z - 2, z + 2, -3.4 + k * .98, -2.9 + k * .98, k=2)
for z in ZEB: [pasek(PUL, z + s * 4.2 - .15, z + s * 4.2 + .15, 0 if s > 0 else -3.5, 3.5 if s > 0 else 0) for s in (-1, 1)]
exec(open(Path(__file__).parent / 'pogodna_zielen.py').read())
# ================= znaki: arkusz obrazków (pogodna-znaki.webp) =================
exec(open(Path(__file__).parent / 'pogodna_znaki.py').read())
def obraz(n, P_, nn, mat='znak', col=(1, 1, 1), dens=1.0):
    """obrazek z arkusza: P_ od lewego dolnego rogu przeciwnie do zegara, patrząc z przodu"""
    u0, v0, u1, v1 = ZN[n]; q(mat, P_, nn, col, uv=[(u0, 1 - v1), (u1, 1 - v1), (u1, 1 - v0), (u0, 1 - v0)] if mat == 'znak' else [(u0, v1), (u1, v1), (u1, v0), (u0, v0)], dens=dens if mat == 'znak' else 0)
def znak(x, y, a, lista, h=2.2, kol=(.5, .52, .53)):
    """słupek ze znakami; a = kierunek, w który patrzy lico"""
    z = g1(x, y)
    with ramka(x, y, z, a):
        tube('metal', [(0, 0, -.2), (0, 0, h + sum(l[2] for l in lista))], .032, kol, 6, .3); zz = h
        for n, w, hh in lista[::-1]: obraz(n, [(.045, -w / 2, zz), (.045, w / 2, zz), (.045, w / 2, zz + hh - .04), (.045, -w / 2, zz + hh - .04)], (1, 0, 0)); box('metal', .03, .042, -w / 2, w / 2, zz, zz + hh - .04, (.4, .41, .42), 'r', dens=.3); zz += hh
def lampa(x, y, a, h=7.2, c=(1, .72, .42), moc=3600, r=1.1):
    """stalowa latarnia uliczna: stożkowy słup z wygiętym końcem i płaską oprawą; a = kierunek wysięgnika"""
    with ramka(x, y, g1(x, y), a):
        tube('metal', [(0, 0, -.3), (0, 0, 1.0), (0, 0, 1.02), (0, 0, h - .7), (.12, 0, h - .25), (.42, 0, h), (r, 0, h + .12)], [.085, .085, .066, .05, .04, .035, .032], (.62, .64, .65), 8, .3)
        box('metal', r - .1, r + .55, -.13, .13, h + .06, h + .17, (.42, .44, .45), dens=.4); q('glow', [(r, -.1, h + .055), (r + .5, -.1, h + .055), (r + .5, .1, h + .055), (r, .1, h + .055)], (0, 0, -1), c + (1.5,), dens=0); light((r + .25, 0, h - .05), None, .18, .18, c, moc)
# ================= domy z obrysów =================
KREM, BIA, ZOL, MIE, LOS, SZA = (1.12, 1.02, .82), (1.3, 1.3, 1.26), (1.2, 1.0, .62), (.95, 1.1, .85), (1.2, .92, .74), (.8, .8, .8); CR, PO, GRA, WI = (1.0, .62, .48), (1.1, .75, .55), (.42, .42, .45), (.72, .42, .4); DOMY_ZR = {1496, 1490, 1489}
def prostokat(pol, cel):
    b = shapely.geometry.polygon.orient(pol.minimum_rotated_rectangle); c = list(b.exterior.coords)[:-1]; m = b.centroid; d = np.array(cel) - (m.x, m.y); f = []
    for k in range(4): a, e = c[k], c[(k + 1) % 4]; L = math.dist(a, e); f.append(((e[1] - a[1]) / L * d[0] - (e[0] - a[0]) / L * d[1]) / (abs(d[0]) + abs(d[1])))
    k = int(np.argmax(f)); return c[k:] + c[:k]
OSIE = [PUL, LIS, POG, WIO, SLO, WIE]
def dom_z_obrysu(i, mat=None, tint=None, dk=None, fl=None, nl=0, cel=None, det=None, zk=None, sp=.42):
    b = BUD[NR[i]]; m = b.centroid; os = min(OSIE, key=lambda o: o.l.distance(m)); d = b.distance(os.l); cel = cel or os.l.interpolate(os.l.project(m)).coords[0]; c = prostokat(b, cel); W, D_ = math.dist(c[0], c[1]), math.dist(c[1], c[2]); los = random.Random(i); DOMY_ZR.add(i)
    zs = [g1(*p) for p in c]; z = max(zs) - .1; DET[0] = det if det is not None else (d < 14 and m.distance(SP5) < 150); daleko = b.distance(TRASA) > 48 and m.distance(SP5) > 120
    r_ = los.choice([('plaster', KREM), ('plaster', BIA), ('plaster', ZOL), ('plaster', MIE), ('plaster', BIA), ('brick', (1, 1, 1)), ('plaster', LOS), ('plaster', SZA)]) + (los.choice([CR, CR, PO, WI, GRA, (.33, .3, .29, 1), (.34, .1, .08, 1)]),); mat, tint, dk = mat or r_[0], tint or r_[1], dk or r_[2]
    if b.area < 45:
        with na_krawedzi(c[0], c[1], z): sciana(W, 2.5, mat, tint)
        for k in (1, 2, 3):
            with na_krawedzi(c[k], c[(k + 1) % 4], z): sciana(math.dist(c[k], c[(k + 1) % 4]), 2.5, mat, tint)
        with na_krawedzi(c[0], c[1], z): dach(W, D_, 2.5, .7, mat, tint, dk, W > D_, .3, .2, 0); box('metal', SW - .05, SW, W * .2, W * .8, 0, 2.1, (.24, .2, .17), 'r', dens=.5)
        DET[0] = True; return
    fl = fl or (1 if b.area < 190 and los.random() < .7 else 2); top = 2.9 * fl + (.5 if fl == 1 else .3); zk = W >= D_ * .9 if zk is None else zk
    klocki.RAMA[0] = (1.2, 1.2, 1.2) if los.random() < .75 else (.2, .1, .06)
    for k in range(4):
        a, e = c[k], c[(k + 1) % 4]; w = math.dist(a, e); n = ((e[1] - a[1]) / w, -(e[0] - a[0]) / w); mm = ((a[0] + e[0]) / 2, (a[1] + e[1]) / 2); wid = max(n[0] * (p[0] - mm[0]) + n[1] * (p[1] - mm[1]) for p in ([o.l.interpolate(o.l.project(Point(mm)) + s).coords[0] for o in (os, PUL if m.x > -290 else POG) for s in (-25, 0, 25)])) > 1.5
        with na_krawedzi(a, e, z):
            if wid and not daleko:
                if DET[0]: dom(w, fl, mat, tint, .55, k == 0)
                else:
                    cokol(w, mat, tint); [okna(w, f * 2.9, (f + 1) * 2.9, mat, tint, b=3.3, lo=.95, hi=2.35, swieci=.55, detale=False) for f in range(fl)]
                    if w > 5: tube('metal', [(SW - .09, .2, top - .3), (SW - .09, .2, .2)], .05, (.3, .22, .18), 4, .2)
                    if k == 0 and w > 5: y = w / 2; box('metal', SW - .05, SW, y - .5, y + .5, 0, 2.1, (.25, .14, .09), 'r', dens=.5); tube('glow', [(SW - .15, y + .75, 2.1), (SW - .15, y + .75, 2.2), (SW - .15, y + .75, 2.3)], [.04, .08, .04], (1, .65, .3, 1.2), 5, 0); light((SW - .35, y + .75, 2.15), None, .1, .1, (1, .65, .3), 40)
                sciana(w, top, mat, tint, 2.9 * fl)
            else: sciana(w, top, mat, tint)
    with na_krawedzi(c[0], c[1], z):
        if b.area > 420: box('plaster', SW - .2, SW + D_ + .2, -.2, W + .2, top, top + .3, (.35, .35, .36), dens=.3)
        else:
            h = min(D_ if zk else W, 11) * sp; dach(W, D_, top, h, mat, tint, dk, zk, .55, .45, 1)
            if zk and W > 6:
                for t in range(nl): lukarna(W * (t + .7) / (nl + .4), top, h / (D_ / 2), 1.5, dk, los.choice([.02, .5, .8]))
    DET[0] = True; klocki.RAMA[0] = None
    return c, z, W, D_
exec(open(Path(__file__).parent / 'pogodna_dom.py').read()); print('Pogodna 5', len(Q), flush=True)
exec(open(Path(__file__).parent / 'pogodna_ulica.py').read()); print('ulica', len(Q), flush=True)
exec(open(Path(__file__).parent / 'pogodna_wypal.py').read())
