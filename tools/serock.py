"""Prawdziwy Serock: Kościelna, rynek z ratuszem, Brukowa, Niska, Bulwar Nadnarwiański, plaża i molo. Układ ulic i obrysy domów z OpenStreetMap, wysokości z Copernicus DEM,
wygląd ratusza, kościoła, kamienic i molo odtworzony ze zdjęć. Użycie: python serock.py <roboczy> <web/assets> [--geom] [--spp 48]"""
import sys, time, zlib, base64
from pathlib import Path
from klocki import *
import klocki as kl, trasa as tr
from trasa import D, P, T, K, S, H, HW, CH, LEN, SB, SN, SP, SBU, SM, N
from miasto import miasto
import shapely
from scipy.ndimage import gaussian_filter1d
from shapely.geometry import Polygon, LineString, Point, box as sbox
from shapely.ops import unary_union
WORK, A = Path(sys.argv[1]), Path(sys.argv[2]); WORK.mkdir(parents=True, exist_ok=True); SPP = int(sys.argv[sys.argv.index('--spp') + 1]) if '--spp' in sys.argv else 48
SIGNS.extend(json.load(open(A / 'signs.json')))
# ================= teren =================
LW_ = tr.LAD
def g(x, y):
    """wysokość gruntu: przy trasie jak jezdnia, dalej łagodnie przechodzi w model terenu"""
    x, y = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(y, float)); d2 = (x[:, None] - P[None, ::3, 0]) ** 2 + (y[:, None] - P[None, ::3, 1]) ** 2
    w = (d2 + .3) ** -3; hr = (w * tr.HG[None, ::3]).sum(1) / w.sum(1); d = np.sqrt(d2.min(1)); hw = HW[::3][d2.argmin(1)] + CH[::3][d2.argmin(1)]
    z = tr.dem(x, y); pt_ = shapely.points(x, y); dw = shapely.distance(tr.WODA, pt_); wd = shapely.distance(LW_, pt_); z = np.where(dw > 0, np.minimum(np.maximum(z, .7), -.1 + dw * .16), -.1 - wd * .25)
    ry = np.array([(56, -33), (-41, -50), (-56, 32), (39, 49)]); inr = shapely.contains(Polygon(ry), pt_)
    t = np.clip((d - hw - 1.5) / np.where(inr, 200, 16), 0, 1); t = t * t * (3 - 2 * t); z = hr * (1 - t) + z * t
    z = np.where((x > 284) & (y > 200), np.where(dw <= 0, -.1 - wd * .25, np.minimum(z, -.1 + dw * np.where((y > 228) & (y < 237.5), 1.8, .5))), z)      # pod molem jest dno i plaża, nie nasyp
    br_ = y < 128; return np.where(br_ & (dw <= 0), -.4 - wd * .3, np.where(br_, np.minimum(z, -.45 + dw * .9), z))      # wzdłuż bulwaru brzeg schodzi stromo do wody
g1 = lambda x, y: float(g(x, y)[0])
def odsun(t, od=0, do=None):
    """linia równoległa do osi, t metrów w prawo (t może zależeć od indeksu)"""
    I = range(od, N if do is None else do); return [(P[i][0] + T[i][1] * b, P[i][1] - T[i][0] * b) for i in I for b in [tr.bok(i, t(i) if callable(t) else t)]]
def tasma(a, b, od=0, do=N, k=4):
    A_, B_ = odsun(a, od, do), odsun(b, od, do); I = list(range(0, len(A_) - 1, k)) + [len(A_) - 1]; return unary_union([Polygon([A_[i], B_[i], B_[j], A_[j]]).buffer(.01) for i, j in zip(I, I[1:])])
KOR = tasma(lambda i: -(HW[i] + CH[i] + .15), lambda i: HW[i] + CH[i] + .15); OS = LineString(P)
BUD = [shapely.geometry.polygon.orient(Polygon(b['p'])) for b in D['budynki']]
idx = lambda s: int(np.searchsorted(S, s))
# --- ulice boczne ---
UL, CHO = [], []
for r in D['drogi']:
    l = LineString(r['p'])
    if l.distance(OS) > 70: continue
    k = r['k']
    if k in ('residential', 'tertiary', 'secondary', 'primary', 'unclassified', 'living_street'): UL.append(l.buffer(3.0, cap_style='flat'))
    elif k == 'service': UL.append(l.buffer(1.9, cap_style='flat')) if not Polygon([(56, -33), (-41, -50), (-56, 32), (39, 49)]).intersects(l) else None
    elif k in ('footway', 'path', 'pedestrian'): CHO.append(l.buffer(1.0, cap_style='flat'))
UL, CHO = unary_union(UL), unary_union(CHO)
# --- rynek: układ osi ratusza (u na wschód od fontanny, w na północ) ---
RA = math.radians(10.4); FO = (5, 0); ur = lambda u, w: (FO[0] + u * math.cos(RA) - w * math.sin(RA), FO[1] + u * math.sin(RA) + w * math.cos(RA))
RP = lambda *p: Polygon([ur(*k) for k in p]); RB = lambda u0, u1, w0, w1: RP((u0, w0), (u1, w0), (u1, w1), (u0, w1))
RYN = Polygon([(56, -33), (50, -31), (-41, -50), (-56, 32), (39, 49)]).difference(KOR).difference(UL)
kolo = lambda r: Point(FO).buffer(r, 16)
SZ, CZ, KO, CI = (1.25, 1.25, 1.22), (1.15, .52, .42), (1, .92, .8), (.62, .6, .6)
STREFY = [(kolo(3.4), 'paving', (.9, .36, .3)), (kolo(6.2).difference(kolo(5)), 'paving', CZ), (kolo(9), 'paving', SZ),
          (RB(-41, -10, 5, 27), 'cobble', KO), (RB(-41, -10, -27, -5), 'cobble', KO), (RB(-60, -46, -45, 45), 'paving', CZ), (RB(-46, 9, 29.5, 45), 'paving', CZ), (RB(-46, 9, -45, -29.5), 'paving', CZ),
          (RB(8, 11, -45, 45), 'cobble', (.8, .8, .8)), (RB(11, 13, -45, 45), 'paving', CZ), (RB(33, 34.5, -45, 45), 'paving', CZ)]
for s in (-1, 1):
    for k in range(5): STREFY.append((RB(13, 34, *sorted((s * (13.6 + k * 4), s * (14.3 + k * 4)))), 'paving', CZ))
    for k in range(1, 5): STREFY.append((RB(13 + k * 4.2, 13.7 + k * 4.2, *sorted((s * 13.5, s * 34))), 'paving', CZ))
    STREFY.append((RB(13, 34, *sorted((s * 13.5, s * 34))), 'paving', CI))
STREFY.append((RB(34.5, 60, -45, 45), 'paving', CZ)); STREFY.append((RB(-70, 70, -60, 60), 'paving', SZ)); STREFY = [(a.intersection(RYN), m, c) for a, m, c in STREFY]
# --- kościół: dziedziniec z czerwonej kostki; plaża i plaza miejska ---
LWO = LineString([(70.5, -110), (40.9, -120.3), (24.8, -123.9), (-5.5, -126.8), (-36.6, -127.8)])      # św. Wojciecha
STREFY += [(Polygon([(75.2, -84), (76.6, -99.3), (79.2, -112.2), (98.4, -120.9), (99, -117.6), (84, -110.8), (84.6, -92), (90, -88), (90, -84)]), 'paving', CZ), (Polygon([(66, -84), (76, -84), (76.6, -99.3), (79.6, -112.6), (86, -118), (78, -120), (66, -121)]).difference(LWO.buffer(2.6, cap_style='flat')), 'paving', (.78, .77, .76)),
           (LWO.buffer(2.6, cap_style='flat').union(Point(69.5, -111).buffer(5)), 'asphalt', (1, 1, 1)), (Polygon([(-5.6, -129), (26, -126), (26, -130), (8.6, -130), (8, -134.4), (-5.6, -135)]), 'cobble', (.95, .95, .98)), (LWO.buffer(4.5, cap_style='flat'), 'paving', (.8, .79, .78))]
PL = lambda *p: Polygon(p); PIA = (1.55, 1.12, .66)
STREFY += [(PL((246, 217), (268, 217), (268, 232), (246, 232)), 'paving', CZ), (PL((246, 203), (279, 203), (279, 210), (246, 212)), 'paving', CZ), (PL((268, 210), (283, 210), (283, 232), (268, 232)), 'paving', (1.4, 1.1, .7)),
           (PL((246, 232), (285, 230), (285, 236), (246, 238)), 'paving', (1.4, 1.1, .7)), (PL((215, 200), (246, 200), (246, 212), (215, 214)), 'paving', CI),
           (PL((248, 236), (330, 236), (330, 330), (244, 300)), 'plaster', PIA), (PL((281, 196), (300, 190), (300, 236), (283.5, 236)), 'plaster', PIA)]
RE_ = LineString([p for r in D['drogi'] if r['n'] == 'Retmańska' for p in r['p'] if p[1] < 290]); WJ_ = LineString([(190.6, 211.2), (206.3, 211.0), (211.2, 208.0), (238.2, 206.9)]); JEZ_ = unary_union([LineString(r['p']).buffer(3, cap_style='flat') for r in D['drogi'] if r['k'] in ('residential', 'tertiary')])
STREFY += [(JEZ_.intersection(sbox(150, 170, 215, 300)), 'asphalt', (1, 1, 1)), (WJ_.buffer(2.6, cap_style='flat').union(PL((193, 208.4), (193, 214), (189, 218), (189, 204))), 'paving', (.86, .84, .78)), (PL((206, 199.5), (236, 199.5), (236, 205), (206, 205.5)), 'paving', (.8, .78, .74)),
           (PL((203, 214), (240, 212), (246, 206.5), (246, 210), (240, 214.5), (203, 217)), 'paving', CZ), (PL((212, 216.5), (243, 215.8), (243, 230.3), (212, 230.8)), 'plaster', PIA), (PL((192, 213), (207, 213), (207, 222), (205.5, 234), (192.5, 234), (189, 222)), 'paving', CZ), (RE_.buffer(5.1, cap_style='flat'), 'paving', CZ)]
# --- wjazd na bulwar: kostka na Wąskiej i Piaskowej, droga gruntowa, łącznik w pasy, rabaty na korze ---
SZB, KORA, ZWI = (1.22, 1.14, 1.0), (.5, .34, .24), (1.05, .86, .64); WASKA = [(196, 105.9), (212, 103.2), (238, 98.8), (260, 95.1), (266, 94.7)]
_l = LineString([(266, 94.7), (268.4, 103), (272.2, 110.4), (277.6, 116.6), (283, 122), (286.2, 129), (286.6, 134)]); _p = gaussian_filter1d(np.array([_l.interpolate(t).coords[0] for t in np.arange(0, _l.length, 1.0)] + [_l.coords[-1]]), 2.5, axis=0, mode='nearest'); PIASK = [tuple(map(float, k)) for k in _p]
PIA2 = LineString([(286.4, 156), (283, 159), (261, 161), (226, 165.1), (196, 169.4)]); ZWI_ = LineString([(265.4, 93), (263.2, 83), (264, 67), (262, 59), (258, 47), (254, 37), (241, 8)]); LACZ_ = LineString([(267.6, 94.3), (284, 88)])
NAW_ = unary_union([LineString(WASKA).buffer(2.7, cap_style='flat'), LineString(PIASK).buffer(2.7), Point(266, 94.7).buffer(3.6), PL((263.5, 97), (268.4, 101.5), (269, 97), (266, 93)), PIA2.buffer(2.6, cap_style='flat'), PL((280, 162), (288, 164), (288, 150), (283, 156.6))]).union(ZWI_.buffer(2.3, cap_style='flat'))
RAB_ = PL((266, 95), (284, 88), (291, 104), (292.5, 113), (290.6, 121.5), (286.4, 131), (283, 124), (274, 114)).difference(NAW_)
for k in range(6): a, b = LACZ_.interpolate(k * 2.95), LACZ_.interpolate(k * 2.95 + 2.96); STREFY.append((LineString([a, b]).buffer(1.6, cap_style='flat').difference(NAW_.buffer(.0)), 'paving', CZ if k % 2 == 0 else SZB))
STREFY += [(NAW_.difference(ZWI_.buffer(2.3, cap_style='flat')).union(LineString(WASKA).buffer(2.7, cap_style='flat')), 'paving', SZB), (ZWI_.buffer(2.3, cap_style='flat'), 'plaster', ZWI), (LineString([(284, 96.4), (287, 103), (288.4, 110.4)]).buffer(3.1), 'paving', CZ), (RAB_, 'plaster', KORA), (PL((268.4, 109.6), (283.6, 122), (283.6, 146), (281, 146), (280.4, 124), (277, 121.4), (262.6, 121.2), (266.6, 115)), 'cobble', (.8, .82, .74)),
           (PL((281, 146), (283.6, 146), (283.6, 158), (281, 157)), 'plaster', KORA), (PL((290, 124.4), (299, 126.6), (299.4, 129.8), (290.6, 127)), 'paving', SZB), (PL((288, 131), (291, 121), (296.4, 116.6), (297.4, 125), (296, 130)), 'plaster', KORA), (PL((288, 134.5), (290.9, 134.5), (290.9, 151), (288, 151)), 'plaster', KORA)]
UL = UL.difference(sbox(196, 0, 300, 166)).union(NAW_)
STREFY += [(UL, 'asphalt', (1, 1, 1)), (CHO, 'paving', CZ)]
laczne = KOR; wyn = []
for a, m, c in STREFY:
    b = a.difference(laczne); laczne = laczne.union(a); wyn.append((b, m, c))
OBSZ = unary_union([OS.buffer(75), sbox(-90, -120, 130, 90)] + [LineString(r['p']).buffer(26) for r in D['drogi'] if r['n'] == 'świętego Wojciecha']); wyn.append((OBSZ.difference(laczne), 'grass', (1.9, 1.75, 1.9)))
def ukladaj(pol, mat, col, d, dn):
    x0, y0, x1, y1 = pol.bounds
    for gx in np.arange(math.floor(x0 / d) * d, x1, d):
        for gy in np.arange(math.floor(y0 / d) * d, y1, d):
            c = pol.intersection(sbox(gx, gy, gx + d, gy + d))
            if c.area < .02: continue
            for h in getattr(c, 'geoms', [c]):
                if h.geom_type != 'Polygon' or h.area < .02: continue
                h = shapely.geometry.polygon.orient(h.simplify(.02)); e = list(h.exterior.coords)[:-1]
                if len(e) == 4 and not h.interiors and h.convex_hull.area - h.area < .01: TER.append((e, mat, col, dn))
                else:
                    for t in shapely.constrained_delaunay_triangles(h).geoms: e = list(t.exterior.coords)[:3]; TER.append((e + [e[2]], mat, col, dn))
TER = []; shapely.prepare(OS)
for pol, mat, col in wyn:
    if pol.is_empty: continue
    if mat == 'grass': b = OS.buffer(24); ukladaj(pol.intersection(b), mat, col, 4, .5); ukladaj(pol.difference(b), mat, col, 9, .3)
    else: ukladaj(pol, mat, col, 2.5 if col == PIA else 5, .8)
xy = np.array([e for e, *_ in TER]); zz = g(xy[..., 0].ravel(), xy[..., 1].ravel()).reshape(-1, 4); gx, gy = [(g(xy[..., 0].ravel() + a, xy[..., 1].ravel() + b) - g(xy[..., 0].ravel() - a, xy[..., 1].ravel() - b)).reshape(-1, 4) / 1.6 for a, b in ((.8, 0), (0, .8))]; nn = np.stack([-gx, -gy, np.ones_like(gx)], -1); nn /= np.linalg.norm(nn, axis=-1, keepdims=True)
for (e, mat, col, dn), z, n_ in zip(TER, zz, nn):
    if z.max() < -1.5: continue
    q(mat, [(p[0], p[1], float(h)) for p, h in zip(e, z)], (0, 0, 1), col, dens=dn, ns=[tuple(map(float, k)) for k in n_])
print('teren', len(Q), flush=True)
# ================= jezdnia, krawężniki, chodniki =================
def rog(i, t, dz=0): b = tr.bok(i, t); return (P[i][0] + T[i][1] * b, P[i][1] - T[i][0] * b, H[i] + dz)
S_PA, S_PB = [float(S[int(np.argmin(np.hypot(P[:, 0] - a, P[:, 1] - b)))]) for a, b in ((286.6, 131.5), (286, 162))]; shapely.prepare(UL); I = list(range(0, N - 1, 4)); I = [i for i in I if N - 1 - i > 2] + [N - 1]; wjazd = {-1: [], 1: []}
for i, j in zip(I, I[1:]):
    if P[i][0] > 270 and P[i][1] > 225 and tr.WX[0] - .3 < P[(i + j) // 2][0] < tr.WX[1]: continue      # schody i podjazd rysuje molo.py
    s0, s1 = S[i], S[j]; m = (i + j) // 2; sm = S[m]; wh = HW[i]; wj = HW[j]
    mat, col = ('asphalt', (1, 1, 1)) if sm < SBU - 8 else ('paving', SZB if S_PA < sm < S_PB else CZ) if P[m][0] < tr.WX[1] else ('deck', (2.0, 1.62, 1.42)); n = 3 if mat == 'asphalt' else 2
    for k in range(n):
        a, b = -1 + 2 * k / n, -1 + 2 * (k + 1) / n; p = [rog(i, a * wh), rog(i, b * wh), rog(j, b * wj), rog(j, a * wj)]
        uv = [(a * wh / 2, s0 / 2), (b * wh / 2, s0 / 2), (b * wj / 2, s1 / 2), (a * wj / 2, s1 / 2)] if mat != 'asphalt' else None
        q(mat, p, (0, 0, 1), col, uv=uv, sr=[(s0, a * 4.5), (s0, b * 4.5), (s1, b * 4.5), (s1, a * 4.5)])
    for s in (-1, 1):
        cw = CH[m]; x, y, _ = rog(m, s * (HW[m] + .7)); W0, W1 = s * wh, s * wj
        if mat == 'asphalt' and cw > .9 and UL.contains(Point(x, y)):
            wjazd[s].append(m); q('asphalt', [rog(i, W0), rog(i, s * (wh + CH[i] + .15)), rog(j, s * (wj + CH[j] + .15)), rog(j, W1)], (0, 0, 1)); continue
        if P[m][0] > tr.WX[0] - .4 and P[m][1] > 225: continue
        dz = .13 if mat == 'asphalt' else .06; k0, k1 = s * (wh + .16), s * (wj + .16); o0, o1 = s * (wh + CH[i] + .15), s * (wj + CH[j] + .15); gr = (.82, .82, .8)
        q('plaster', [rog(i, W0, -.03), rog(j, W1, -.03), rog(j, W1, dz), rog(i, W0, dz)], (-s * T[m][1], s * T[m][0], 0), gr, dens=.8); q('plaster', [rog(i, W0, dz), rog(j, W1, dz), rog(j, k1, dz), rog(i, k0, dz)], (0, 0, 1), gr, dens=.8)
        if cw > .3: q('paving', [rog(i, k0, dz), rog(j, k1, dz), rog(j, o1, dz), rog(i, o0, dz)], (0, 0, 1), (.98, .86, .68) if sm < SB + 30 else CZ if sm < SN else (1, 1, 1), uv=[(k0 / 2, s0 / 2), (k1 / 2, s1 / 2), (o1 / 2, s1 / 2), (o0 / 2, s0 / 2)])
        q('paving', [rog(i, o0, dz), rog(j, o1, dz), rog(j, o1, -.5), rog(i, o0, -.5)], (s * T[m][1], -s * T[m][0], 0), (.6, .6, .6), dens=.3)
STUDZ = [rog(idx(s0), t)[:2] for s0, t in ((22, 1.1), (96, -1.2), (170, .8), (250, 1.3), (330, -.9), (420, 1), (505, -1.1))]      # włazy rysuje shader jezdni, z części unosi się para
for k, s0 in enumerate(np.arange(16, SBU - 14, 17.5)):      # kratki ściekowe przy krawężniku
    i = idx(s0); sd = 1 if k % 2 else -1; x, y, z = rog(i, sd * (HW[i] - .27), .004)
    if UL.contains(Point(rog(i, sd * (HW[i] + .7))[:2])): continue
    with ramka(x, y, z, math.atan2(T[i][1], T[i][0])):
        q('metal', [(-.30, -.21, 0), (.30, -.21, 0), (.30, .21, 0), (-.30, .21, 0)], (0, 0, 1), (.012, .012, .013), dens=.5)
        for g_ in range(9): box('metal', -.285 + g_ * .066, -.255 + g_ * .066, -.2, .2, 0, .012, (.17, .165, .16), 'd', dens=.4)
        for a_, b_, c_, d_ in ((-.31, .31, -.22, -.195), (-.31, .31, .195, .22), (-.31, -.285, -.22, .22), (.285, .31, -.22, .22)): box('metal', a_, b_, c_, d_, 0, .014, (.2, .195, .19), 'd', dens=.4)
# ================= budynki =================
def prostokat(i, cel=None, pol=None):
    """obrys jako prostokąt; pierwsza krawędź patrzy na cel (domyślnie na trasę)"""
    b = shapely.geometry.polygon.orient((pol or BUD[i]).minimum_rotated_rectangle); c = list(b.exterior.coords)[:-1]; m = b.centroid
    if cel is None: j = int(np.argmin((P[:, 0] - m.x) ** 2 + (P[:, 1] - m.y) ** 2)); cel = P[j]
    d = np.array(cel) - (m.x, m.y); f = []
    for k in range(4): a, e = c[k], c[(k + 1) % 4]; L = math.dist(a, e); f.append(((e[1] - a[1]) / L * d[0] - (e[0] - a[0]) / L * d[1]) / (abs(d[0]) + abs(d[1])))
    k = int(np.argmax(f)); return c[k:] + c[:k]
def szczyty(W, D_, top, mat, tint, boki=(1, 1), tyl=True, dol=-2.5):
    """boczne i tylna ściana bryły o froncie W i głębokości D_"""
    for y, n, b in ((0, -1, boki[0]), (W, 1, boki[1])):
        if b:
            x = SW
            while x < SW + D_ - .01: x2 = min(x + 6, SW + D_); q(mat, [(x, y, dol), (x2, y, dol), (x2, y, top), (x, y, top)], (0, n, 0), tint, dens=.35); x = x2
    if tyl: q(mat, [(SW + D_, 0, dol), (SW + D_, W, dol), (SW + D_, W, top), (SW + D_, 0, top)], (1, 0, 0), tint, dens=.2)
def ryzalit(y, z, k, w, mat, tint, dk):
    """szczyt w licu ściany, z drzwiami balkonowymi"""
    a, b = y - w / 2, y + w / 2; h = 2.3; g = w / 2 * .85; window(1, a, b, z, z + h, y - .6, y + .6, z + .15, z + h - .1, mat, tint, False, .7, 5); q(mat, [(SW, a, z + h), (SW, b, z + h), (SW, y, z + h + g), (SW, y, z + h + g)], (-1, 0, 0), tint); xb = SW + (h + g) / k
    for yy, n in ((a, -1), (b, 1)): q(mat, [(SW, yy, z), (SW + h / k, yy, z + h), (SW + h / k, yy, z + h), (SW, yy, z + h)], (0, n, 0), tint); e = yy + n * .25; polac((SW - .3, e, z + h - .22), (xb, e, z + h - .22), (xb, y, z + h + g), (SW - .3, y, z + h + g), dk)
    balkon(y - 1.1, y + 1.1, z - .1)
def rzad(c, dz, jedn, cofka=0):
    """pierzeja: jednostki od lewej do prawej patrząc od ulicy: (udział, piętra, materiał, tynk, dach, łukarny, szyld, pion)"""
    L = math.dist(c[0], c[1]); jedn = [j if len(j) > 8 else (*j, {}) for j in jedn]; suma = sum(j[0] for j in jedn); y = 0; D_ = min(dz, math.dist(c[1], c[2]))
    zg = [g1(c[0][0] + (c[1][0] - c[0][0]) * t, c[0][1] + (c[1][1] - c[0][1]) * t) for t in (0, .5, 1)]; z = float(np.mean(zg)) + .13
    for n, (u, fl, mat, tint, dk, lu, sz, pi, op) in enumerate(reversed(jedn)):
        W = L * u / suma
        with na_krawedzi(c[0], c[1], z), ramka(0, y, 0, 0):
            top = SHOPH + fl * FH; kamienica(W, fl, mat, tint, sz, pi, R.random() < .5, op.get('br'), op.get('balk')); szczyty(W, D_, top, mat, tint); h = 3.6 if dk != 'papa' else 1.6; k = h / (D_ / 2)
            dach(W, D_, top, h, mat, tint, (.26, .27, .29, 1) if dk == 'papa' else dk, True, .4, .02, kominy=2)
            for t in range(lu): lukarna(W * (t + .5) / lu, top, k, min(1.6, W / lu * .6), dk, R.choice([.02, .4, .6, .8]), daszek=op.get('luk', 'd' if n % 2 == 0 else 'p') == 'd')
            if 'szczyt' in op: ryzalit(W * (1 - op['szczyt']), top, k, 3.6, mat, tint, dk)
            for u_ in op.get('okd', ()): okno_dachowe(W * (1 - u_), 2.2, top, k)
        y += W
CR, PO, WI = (1, 1, 1), (1.05, .8, .7), (.95, .42, .5)      # dachówka: naturalna, pomarańczowa, wiśniowa
KREM, ZOL, ROZ, BIA, MIE, SZA, NIE, LOS = (1.5, 1.32, 1.0), (1.6, 1.25, .62), (1.5, .85, .72), (1.55, 1.5, 1.4), (1.05, 1.35, .95), (.95, .95, .98), (.65, 1.05, 1.45), (1.6, .95, .65)
ZG, CZR, LOSO, GRA, FIO = (.80, .94, .42), (1.5, .72, .56), (1.6, .98, .78), (.2, .205, .22, 1), (.33, .27, .29, 1); SR = (0, 0); zrob = set(); RAMA[0] = None
# północna pierzeja (za trasą): kremowa, biała, zielona, ceglana z czarnym dachem
rzad(prostokat(327, SR), 12, [(1.1, 1, 'plaster', KREM, PO, 4, 21, (), dict(br='L', balk=[(.45, 2.2), (.8, 2.2)], luk='p')), (1, 1, 'plaster', BIA, WI, 3, 11, (1,), dict(balk=[(.28, 2), (.72, 2)], luk='d'))]); rzad(prostokat(325, SR), 12, [(1, 1, 'plaster', MIE, PO, 4, 12, (3,), dict(br='P', balk=[(.45, 5.5)], luk='d'))]); rzad(prostokat(324, SR), 12, [(1, 1, 'brick', (1.05, 1, .95), 'papa', 0, 9, (), dict(balk=[(.25, 2.2), (.6, 2.2)]))])
rzad(prostokat(0, SR, Polygon([(-62, 40.4), (-44.6, 42.6), (-46, 53.5), (-63, 51)])), 11, [(1, 1, 'plaster', KREM, PO, 3, 20, (2,), dict(luk='d'))])
# zachodnia pierzeja: żółta, szara, kremowa, grafitowa, niebieska, żółta
rzad([(-54, -46), (-59.3, -9)][::1], 12, [(.8, 1, 'plaster', ZOL, PO, 3, 19, ()), (.8, 1, 'plaster', SZA, PO, 3, 15, (6,)), (1.6, 1, 'plaster', KREM, WI, 6, 8, (5,))]) if False else rzad([(-53.6, -46.5), (-59.4, -9.6), (-71, -11.5), (-65, -48.5)], 12, [(.8, 1, 'plaster', ZOL, PO, 3, 19, ()), (.8, 1, 'plaster', SZA, PO, 3, 15, (6,)), (1.6, 1, 'plaster', KREM, WI, 6, 8, (5,))])
rzad(prostokat(97, SR), 12, [(1, 2, 'plaster', (.42, .43, .46), 'papa', 0, 10, (7,))]); rzad([(-61.2, 2.2), (-65, 26.8), (-77, 25), (-73, .5)], 12, [(1, 1, 'plaster', NIE, PO, 4, 14, (4,)), (1.1, 1, 'plaster', ZOL, PO, 4, 13, ())])
# wschodnia pierzeja: żółta z pomarańczową bramą, drewniana z blachą, pomarańczowa
rzad(prostokat(317, SR), 11, [(1, 1, 'plaster', KREM, CR, 4, None, (), dict(balk=[(.6, 2.4)], luk='p'))]); rzad(prostokat(149, SR), 11, [(.45, 1, 'plaster', (1.7, .75, .4), CR, 1, None, (), dict(br='L', balk=[(.5, 2.2)], luk='p')), (1, 1, 'plaster', KREM, CR, 3, 12, (), dict(balk=[], luk='p'))]); rzad(prostokat(151, SR), 14, [(1, 2, 'plaster', LOSO, CR, 5, 10, (3,), dict(balk=[(.55, 2.2)], luk='p'))])
# południowa pierzeja: zielona, dwie żółte, różowa, łososiowa; dalej parterowa Żabka
_o = len(Q); rzad([(48.3, -42.6), (39.4, -44), (41.2, -56.5), (50.1, -55)], 12, [(1, 1, 'plaster', ZG, WI, 3, 14, (), dict(balk=[], luk='d'))]); Q[_o:] = [k if k[0] != 'sign' else (k[0], [(p[0], p[1], p[2] - 60) for p in k[1]], *k[2:]) for k in Q[_o:]];      # ten szyld zasłania poczta z farna.py
rzad(prostokat(153, SR), 12, [(1, 1, 'plaster', MIE, WI, 4, 18, (4,), dict(balk=[], luk='d')), (1.4, 1, 'plaster', ZOL, WI, 6, 11, (), dict(br='L', balk=[], luk='d'))]); rzad(prostokat(145, SR), 12, [(1, 1, 'plaster', CZR, CR, 4, 8, (2,), dict(balk=[(.14, 2), (.86, 2)], luk='p'))]); rzad(prostokat(146, SR), 12, [(1, 1, 'plaster', ROZ, CR, 0, 9, (), dict(br='L', balk=[], szczyt=.62, okd=(.15, .35, .88)))])
rzad(prostokat(143, (-30, 0)), 13, [(1, 0, 'plaster', KREM, PO, 0, 17, ())])
zrob |= {327, 325, 324, 354, 98, 97, 96, 317, 149, 151, 153, 145, 146, 143, 154, 147, 179, 323, 326, 155, 279, 129, 202, 139, 140}
DR, CZD, BL = ('deck', (1.5, .9, .6)), ('deck', (.55, .42, .36)), 'blacha'
PL = lambda c: ('plaster', c)
# wygląd domów odczytany ze zdjęć z powietrza: ściany, dach, piętra, lukarny
ZE_ZDJEC = {204: (*PL((1.25, 1.25, 1.28)), GRA, 2, 0), 205: (*DR, (.2, .27, .22, 1), 1, 0), 201: (*DR, (.2, .27, .22, 1), 1, 0), 156: (*PL(ZG), WI, 2, 4), 131: (*PL(ZOL), WI, 2, 2), 133: (*PL(ZG), WI, 2, 2), 132: (*PL(ZOL), WI, 1, 0), 158: (*PL((1.6, 1.16, .78)), CR, 1, 0), 159: (*PL(BIA), 'papa', 1, 0), 152: (*PL(KREM), WI, 1, 0), 157: (*CZD, (.95, .6, .6), 1, 0), 148: (*DR, BL, 1, 0),
    318: (*PL(BIA), GRA, 1, 2), 316: (*PL(BIA), CR, 1, 1), 319: (*DR, GRA, 1, 0), 320: (*DR, GRA, 1, 0), 322: ('brick', (1, 1, 1), PO, 1, 0), 326: ('brick', (1, 1, 1), (.6, .55, .55), 1, 0), 329: (*PL(BIA), (.55, .5, .52), 1, 0), 104: (*PL(KREM), BL, 2, 0), 106: (*PL(BIA), 'papa', 1, 0), 103: (*PL(KREM), PO, 1, 2), 102: (*PL(ROZ), PO, 1, 0), 101: (*PL(BIA), WI, 1, 0),
    137: (*PL(BIA), PO, 1, 2), 138: (*PL((1.1, 1.05, 1.05)), FIO, 1, 0), 139: (*DR, (.6, .56, .5, 1), 1, 0), 142: (*PL(BIA), GRA, 2, 0), 134: (*PL(KREM), PO, 1, 0), 144: (*PL(KREM), 'papa', 1, 0), 135: (*PL(KREM), FIO, 1, 0), 136: (*PL(KREM), FIO, 1, 0), 163: (*PL(KREM), PO, 1, 0), 166: (*PL(BIA), (.42, .5, .6, 1), 1, 0), 150: (*PL(BIA), 'papa', 1, 0),
    280: (*PL(KREM), FIO, 1, 1), 282: (*DR, (.95, .6, .62), 1, 0), 212: (*PL((1.05, 1.35, 1.6)), WI, 1, 0), 213: (*CZD, GRA, 1, 0), 214: (*PL(KREM), 'papa', 1, 0), 215: (*PL(ZOL), GRA, 1, 0), 216: (*PL(KREM), FIO, 2, 0), 218: (*PL(BIA), 'papa', 1, 0), 211: (*PL((.75, .9, 1.05)), 'papa', 1, 0), 209: (*DR, GRA, 1, 0), 203: (*PL(BIA), GRA, 1, 0), 220: (*PL(KREM), 'papa', 1, 0), 274: (*PL(BIA), 'papa', 1, 0), 277: (*PL((.75, 1.45, 1.1)), GRA, 1, 0)}
def zwykly(i):
    b = BUD[i]; m = b.centroid; j = int(np.argmin((P[:, 0] - m.x) ** 2 + (P[:, 1] - m.y) ** 2)); d = OS.distance(b); c = prostokat(i); W, D_ = math.dist(c[0], c[1]), math.dist(c[1], c[2]); ar = b.area
    zs = [g1(*p) for p in c]; z = float(np.mean(zs[:2])); z = max(z, max(zs) - 1.2); los = random.Random(i); DET[0] = d < 32
    if ar < 45 and i not in ZE_ZDJEC:            # szopa lub garaż
        mat, tint = los.choice([('metal', (.35, .36, .38)), ('plaster', (1.1, 1.05, .95)), ('metal', (.3, .17, .1)), ('brick', (1, 1, 1))]); h = 2.5
        with na_krawedzi(c[0], c[1], z): sciana(W, h, mat, tint); szczyty(W, D_, h, mat, tint); dach(W, D_, h, .7, mat, tint, los.choice([CR, GRA]), los.random() < .5, .25, .2, 0); box('metal', SW - .05, SW, W * .2, W * .8, 0, 2.1, (.24, .2, .17), 'r', dens=.5)
        return
    mat, tint, dk, fl = los.choice([('plaster', KREM), ('plaster', BIA), ('plaster', ZOL), ('plaster', MIE), ('plaster', BIA), ('brick', (1, 1, 1)), ('plaster', LOS)]) + (los.choice([CR, CR, PO, WI, GRA, (.33, .3, .29, 1)]), 1 if ar < 95 or los.random() < .3 else 2)
    nl = 2 if d < 32 else 0
    if i in ZE_ZDJEC: mat, tint, dk, fl, nl = ZE_ZDJEC[i]
    if dk == BL: dk = (.78, .82, .86, 1)
    top = 2.9 * fl + (.7 if fl == 1 else .3); zk = W >= D_ * .9
    for k in range(4):
        a, e = c[k], c[(k + 1) % 4]; w = math.dist(a, e); mm = ((a[0] + e[0]) / 2, (a[1] + e[1]) / 2); n = ((e[1] - a[1]) / w, -(e[0] - a[0]) / w); jj = int(np.argmin((P[:, 0] - mm[0]) ** 2 + (P[:, 1] - mm[1]) ** 2)); widac = max(n[0] * (P[jq][0] - mm[0]) + n[1] * (P[jq][1] - mm[1]) for jq in range(max(0, jj - 80), min(N, jj + 80), 16)) > 1.5
        with na_krawedzi(a, e, z):
            if widac and d < 48: dom(w, fl, mat, tint, .5, k == 0); sciana(w, top, mat, tint, 2.9 * fl)
            else: sciana(w, top, mat, tint)
    with na_krawedzi(c[0], c[1], z):
        if dk == 'papa': box('plaster', SW - .2, SW + D_ + .2, -.2, W + .2, top, top + .3, (.35, .35, .36), dens=.3)
        else:
            h = min(D_ if zk else W, 11) * .42; dach(W, D_, top, h, mat, tint, dk, zk, .5, .4, 1)
            if zk and W > 6 and nl:
                for t in range(nl): lukarna(W * (t + .7) / (nl + .4), top, h / (D_ / 2), 1.5, dk, los.choice([.02, .5, .8]))
    DET[0] = True
for i, b in enumerate(BUD):
    if i not in zrob and b.distance(OS) < 62 and b.area > 14: zwykly(i)
print('domy', len(Q), flush=True)
# ================= ratusz =================
def ratusz():
    c = prostokat(147, (-60, -10)); z = max(g1(*p) for p in c) + .05; W, D_ = math.dist(c[0], c[1]), math.dist(c[1], c[2]); B = (1.62, 1.6, 1.52); G = (1.7, 1.62, 1.45); f1, top = 3.75, 7.7; RAMA[0] = (.13, .06, .04)
    def elew(w, osie, wejscie):
        cokol(w, 'plaster', B, 2); bw = w / osie
        for fl in (0, 1):
            z0, z1 = fl * f1, f1 if not fl else top - .9
            for i in range(osie):
                a, e = i * bw, (i + 1) * bw; mid = (a + e) / 2; ww = 1.5; lo, hi = (z0 + .75, z0 + 2.95) if not fl else (z0 + .75, z0 + 2.45)
                if wejscie and i == osie // 2: ww, lo, hi = (2.2, .1, 2.9) if not fl else (2.0, z0 + .5, z0 + 2.45)
                window(1, a, e, z0, z1, mid - ww / 2, mid + ww / 2, lo, hi, 'plaster', B, False, R.uniform(.5, .9) if R.random() < .6 else .05, 5 + R.randrange(3), R.choice([.9, .75, .6]), moc=1)
                for s in (-1, 1): box('plaster', SW - .05, SW, mid + s * (ww / 2 + .16) - .11, mid + s * (ww / 2 + .16) + .11, lo - .1, hi + .12, G, 'r', dens=.6)
                box('plaster', SW - .09, SW, mid - ww / 2 - .34, mid + ww / 2 + .34, hi + .16, hi + .3, G, 'r', dens=.6)
                if fl: box('plaster', SW - .16, SW, mid - ww / 2 - .4, mid + ww / 2 + .4, hi + .3, hi + .38, G, 'r', dens=.6)
        box('plaster', SW - .05, SW, 0, w, -.1, .62, (1.35, 1.2, .95), 'r', dens=.7)
        for za, o, h in ((top - .9, .06, .9), (top - .75, .12, .12), (top - .28, .22, .12), (top - .14, .32, .14)): box('plaster', SW - o, SW, -.0, w, za, za + h, G, 'r', dens=.6)
        strip((SW - .36, .3, top - .5), (SW - .36, w - .3, top - .5), (.1, .8, 1), .55, .02, d=(-1, 0, -.7))
        for y in np.arange(bw, w - 1, bw): light((SW - 1.0, float(y), .15), (.55, 0, 1), .5, .15, (1, .84, .62), 130)
    for k in range(4):
        with na_krawedzi(c[k], c[(k + 1) % 4], z): elew(math.dist(c[k], c[(k + 1) % 4]), 7 if k % 2 == 0 else 5, k % 2 == 0)
    with na_krawedzi(c[0], c[1], z):
        o, ins, h = .55, 5.4, 3.3; x0, x1, y0, y1 = SW - o, SW + D_ + o, -o, W + o; zt = top + h; e = [(x0, y0, top), (x0, y1, top), (x1, y1, top), (x1, y0, top)]; t = [(x0 + ins, y0 + ins, zt), (x0 + ins, y1 - ins, zt), (x1 - ins, y1 - ins, zt), (x1 - ins, y0 + ins, zt)]
        for k in range(4): polac(e[k], e[(k + 1) % 4], t[(k + 1) % 4], t[k], CR, .5)
        box('metal', x0, x1, y0, y1, top - .14, top - .01, (.14, .09, .07), dens=.4); box('plaster', x0 + ins, x1 - ins, y0 + ins, y1 - ins, zt - .5, zt, (.3, .3, .3), dens=.3); k_ = h / ins
        for y in (3.2, 6.6, 10, W - 10, W - 6.6, W - 3.2): okno_dachowe(y, 1.6, top + .5, k_)
        for y in (6, W * .36, W * .64, W - 6): box('brick', x0 + ins - .2, x0 + ins + .5, y - .5, y + .5, zt - .3, zt + .75, (1.5, 1.4, 1.3), dens=.4); box('plaster', x0 + ins - .3, x0 + ins + .6, y - .6, y + .6, zt + .75, zt + .87, (.9, .9, .9), dens=.3)
        # trójkątne przeszklenie nad wejściem
        m = W / 2; w = 3.3; hh = 2.3; xf = SW - .34; q('glow', [(xf - .02, m - w * .74, top + .12), (xf - .02, m + w * .74, top + .12), (xf - .02, m, top + hh * .8), (xf - .02, m, top + hh * .8)], (-1, 0, 0), (1, .62, .3, .035), dens=0)
        q('plaster', [(xf, m - w, top - .1), (xf, m + w, top - .1), (xf, m, top + hh), (xf, m, top + hh)], (-1, 0, 0), G, dens=.6)
        for s in (-1, 1): tube('plaster', [(xf - .06, m + s * (w + .15), top - .02), (xf - .06, m, top + hh + .1)], .13, G, 5, .5); tube('metal', [(xf - .05, m + s * .9, top + .12), (xf - .05, m + s * .02, top + hh * .8)], .04, (.1, .05, .04), 4, .3); polac((xf - .2, m + s * (w + .35), top - .05), (xf + 4.2, m + s * (w + .35), top - .05), (xf + 4.2, m, top + hh + .25), (xf - .2, m, top + hh + .25))
        tube('metal', [(xf - .05, m, top + .1), (xf - .05, m, top + hh * .8)], .04, (.1, .05, .04), 4, .3)
        # półkolisty balkon, tablice, flagi
        n = 12; pk = [(SW - 1.25 * math.sin(math.pi * k / n), m - 1.7 * math.cos(math.pi * k / n)) for k in range(n + 1)]; zb = f1 - .35
        for a, e_ in zip(pk, pk[1:]): q('plaster', [a + (zb,), e_ + (zb,), e_ + (zb + 1.15,), a + (zb + 1.15,)], (a[0] - SW - .01, a[1] - m, 0), B, dens=.8); q('plaster', [a + (zb,), e_ + (zb,), (SW, m, zb), (SW, m, zb)], (0, 0, -1), B, dens=.4); q('plaster', [a + (zb + .3,), e_ + (zb + .3,), (SW, m, zb + .3), (SW, m, zb + .3)], (0, 0, 1), B, dens=.4)
        light((SW - .7, m, zb - .1), (0, 0, -1), .9, .5, (1, .85, .6), 60)
        for k in range(4): box('metal', SW - .04, SW, m - 2.35, m - 1.45, 1.0 + k * .42, 1.36 + k * .42, (.7, .03, .03), 'r', dens=.6)
        for s, cc in ((1, ((.9, .9, .9), (.8, .04, .08))), (-1, ((.05, .3, .8), (.9, .75, .1)))):
            tube('metal', [(SW - 1.1, m + s * .6, zb + 1.0), (SW - 2.1, m + s * 1.1, zb + 2.5)], .02, (.8, .8, .8), 4, .2)
            tkanina((SW - 2.06, m + s * 1.08, zb + 2.44), 1.25, .85, math.pi + s * .1, cc, 2)
        # ośmioboczna wieża z zegarem
        cx, cy = SW + 7.6, m; r = 2.75; zw = zt - .1; zg = zw + 5.0; a8 = [math.pi * (2 * k + 1) / 8 for k in range(9)]; p8 = [(cx + r * math.cos(a), cy + r * math.sin(a)) for a in a8]
        for k in range(8):
            a, e_ = p8[k], p8[(k + 1) % 8]; nn = (math.cos(a8[k] + math.pi / 8), math.sin(a8[k] + math.pi / 8), 0); pelna = k % 2 == 1
            if pelna: q('plaster', [a + (zw,), e_ + (zw,), e_ + (zg,), a + (zg,)], nn, B, dens=.9)
            else:
                q('plaster', [a + (zw,), e_ + (zw,), e_ + (zw + .8,), a + (zw + .8,)], nn, B, dens=.7); L = math.dist(a, e_); q('glass', [a + (zw + .8,), e_ + (zw + .8,), e_ + (zg,), a + (zg,)], nn, (.55, 5.5 / 8, .75, 0), [(0, 0), (L, 0), (L, 4.2), (0, 4.2)], (L, 4.2), 0)
                for zz in (zw + 2.1, zw + 3.5): tube('metal', [a + (zz,), e_ + (zz,)], .05, (.12, .07, .05), 4, .3)
            tube('metal', [a + (zw + .8,), a + (zg,)], .07, (.12, .07, .05), 5, .3)
        o8 = [(cx + (r + .5) * math.cos(a), cy + (r + .5) * math.sin(a)) for a in a8]
        for k in range(8): polac(o8[k] + (zg - .05,), o8[(k + 1) % 8] + (zg - .05,), (cx, cy, zg + 2.0), (cx, cy, zg + 2.0), CR, .6); tube('metal', [o8[k] + (zg - .1,), o8[(k + 1) % 8] + (zg - .1,)], .09, (.14, .09, .07), 5, .3)
        tube('metal', [(cx, cy, zg + 1.9), (cx, cy, zg + 2.15), (cx, cy, zg + 2.35), (cx, cy, zg + 2.5), (cx, cy, zg + 6)], [.1, .22, .22, .06, .03], (.1, .1, .1), 7, .3); tube('glow', [(cx, cy, zg + 6), (cx, cy, zg + 6.2)], .07, (1, .05, .03, .8), 6, 0)
        ap = r * math.cos(math.pi / 8)
        for a in (0, math.pi / 2, math.pi, -math.pi / 2):
            with ramka(cx, cy, 0, a), ramka(-ap - SW, 0, 0, 0):
                box('plaster', SW - .25, SW, -1.3, 1.3, zw, zg - 1.25, B, 'r', dens=.8); zegar(0, zg - .95, .78, SW - .27, .085)
                if a in (0, math.pi):
                    h_ = [(-.62, 1.2), (.62, 1.2), (.62, .1), (0, -.42), (-.62, .1)]; zc = zg - 3.5; q('metal', [(SW - .28, y, zc + zz) for y, zz in (h_[0], h_[1], h_[2], h_[4])], (-1, 0, 0), (.04, .32, .85), dens=.9); q('metal', [(SW - .28, y, zc + zz) for y, zz in (h_[4], h_[2], h_[3], h_[3])], (-1, 0, 0), (.04, .32, .85), dens=.9)
                    box('metal', SW - .31, SW - .28, -.16, .16, zc - .15, zc + .62, (1, .72, .08), 'r', dens=.8); box('metal', SW - .31, SW - .28, -.1, .1, zc + .62, zc + .95, (1, .8, .3), 'r', dens=.8); box('metal', SW - .31, SW - .28, .26, .3, zc - .1, zc + 1.05, (1, .8, .2), 'r', dens=.8)
                light((SW - 1.5, 0, zw + .3), (.5, 0, 1), 1.5, .2, (1, .86, .66), 300)
    RAMA[0] = None
ratusz()
# fontanna, ławy z granitu, maszty, klony, latarnie, auta
fz = g1(*FO)
def pierscien(r0, r1, z0, z1, col, mat='paving', od=0, do=2 * math.pi, n=32):
    a = [od + (do - od) * k / n for k in range(n + 1)]; p = lambda r, t, z: ur(r * math.cos(t), r * math.sin(t)) + (z,)
    for s, t in zip(a, a[1:]):
        m = (s + t) / 2 + RA; q(mat, [p(r0, s, z1), p(r1, s, z1), p(r1, t, z1), p(r0, t, z1)], (0, 0, 1), col, dens=.8); q(mat, [p(r1, s, z0), p(r1, t, z0), p(r1, t, z1), p(r1, s, z1)], (math.cos(m), math.sin(m), 0), col, dens=.8); q(mat, [p(r0, s, z0), p(r0, t, z0), p(r0, t, z1), p(r0, s, z1)], (-math.cos(m), -math.sin(m), 0), col, dens=.8)
GR = (.95, .30, .24); pierscien(2.7, 3.1, fz - .2, fz + .42, GR); pierscien(2.66, 3.16, fz + .42, fz + .47, tuple(v * 1.12 for v in GR), n=40); pierscien(0, 2.7, fz - .02, fz + .06, (.16, .20, .22), n=24)
for k in range(8): pierscien(.95, 1.62, fz, fz + .54, GR, od=k * math.pi / 4 + .05, do=(k + 1) * math.pi / 4 - .05, n=3)
pierscien(.88, 1.02, fz, fz + .86, tuple(v * 1.1 for v in GR), n=28); pierscien(0, .88, fz + .6, fz + .66, (.16, .20, .22), n=20); FONT = [round(FO[0], 3), round(float(fz), 3), round(-FO[1], 3), round(RA, 4)]
for k in range(8): x, y = ur(2.2 * math.cos((k + .5) * math.pi / 4), 2.2 * math.sin((k + .5) * math.pi / 4)); tube('metal', [(x, y, fz + .05), (x, y, fz + .30), (x, y, fz + .37)], [.05, .035, .022], (.75, .62, .36), 8, .3)
tube('metal', [(*FO, fz + .6), (*FO, fz + .92), (*FO, fz + 1.02)], [.11, .06, .035], (.75, .62, .36), 10, .3)
for s in (0, math.pi): pierscien(7.0, 7.9, fz - .2, fz + .5, GR, od=math.pi / 2 + s - .62, do=math.pi / 2 + s + .62, n=14)
light((*FO, fz + 1.2), None, .5, .5, (.35, .75, 1), 160)
FLAGI = [((.05, .3, .8), (.9, .8, .1)), ((.9, .9, .9), (.8, .04, .08)), ((.85, .75, .1), (.05, .5, .15)), ((.05, .55, .2), (.8, .05, .08)), ((.05, .12, .5), (.05, .12, .5))]
def maszt(x, y, z, h, fl, a=.5):
    tube('metal', [(x, y, z), (x, y, z + h * .5), (x, y, z + h)], [.07, .06, .04], (.85, .85, .85), 7, .4); tube('metal', [(x, y, z + h), (x, y, z + h + .12)], .07, (.8, .7, .3), 6, .3); tube('metal', [(x + .055, y, z + .9), (x + .05, y, z + h - .05)], .006, (.7, .7, .7), 3, .1)
    tkanina((x + .05 * math.cos(a), y + .05 * math.sin(a), z + h - .10), 1.75, 1.08, a, fl)
for k in range(5): x, y = ur(12, 16.5 + 2.6 * k); maszt(x, y, g1(x, y), 8, FLAGI[k])
x, y = ur(12, -20); maszt(x, y, g1(x, y), 8, FLAGI[1])
def na_rynku(f, u, w, *a, **k): x, y = ur(u, w); return f(x, y, g1(x, y), *a, **k)
for s in (-1, 1):
    for u in (-12.5, -20, -27.5, -35): na_rynku(klon, u, s * 4.6)
    for w in (9, 13.5, 18, 22.5): na_rynku(klon, -9.6, s * w)
    for u in (-16, -24, -31): na_rynku(lawka, u, s * 3.6, RA + (-math.pi / 2 if s > 0 else math.pi / 2))
    for w in (11, 16, 21): na_rynku(lawka, -8.3, s * w, RA)
for u in (-15, -23, -31):      # kwietniki na osi
    x, y = ur(u, 0); z = g1(x, y)
    with ramka(x, y, z, RA):
        for a, b, c, d in ((-2, 2, -1, -.8), (-2, 2, .8, 1), (-2, -1.8, -.8, .8), (1.8, 2, -.8, .8)): box('paving', a, b, c, d, -.1, .2, (1.5, 1.5, 1.5), dens=.7)
        box('grass', -1.75, 1.75, -.75, .75, .05, .2, (.4, .5, .3), 'd', dens=.5); [listki(a - .3, a + .3, b - .3, b + .3, .15, R.uniform(.4, .6), kk, 60, .1) for a in (-1.4, -.7, 0, .7, 1.4) for b, kk in ((-.4, [(.45, .8, .4), (.35, .65, .3), (2.6, .18, .2)]), (.4, [(.45, .8, .4), (.35, .65, .3), (2.6, .5, .1)]))]
for u in (-11.2, -19.2, -27.2, -38): na_rynku(latarnia, u, 0, RA + math.pi / 2, 5, 2, (1, .8, .52), 200, True)
for s in (-1, 1):
    for u in (9.4, -11): na_rynku(latarnia, u, s * 28, RA, 5, 2, (1, .8, .52), 220, True)
    na_rynku(latarnia, 9.6, s * 15, RA, 5, 2, (1, .8, .52), 220, True)
    for w in (11, 14, 17, 20, 23):      # donice i żywopłot przed ratuszem
        x, y = ur(4.5, s * w); z = g1(x, y)
        with ramka(x, y, z, RA): box('brick', -.7, .7, -1.5, 1.5, -.1, .42, (1.1, .8, .75), dens=.6); box('grass', -.62, .62, -1.42, 1.42, .4, .55, (.4, .5, .3), 'd', dens=.4); [listki(a - .3, a + .3, b - .3, b + .3, .45, R.uniform(.75, 1.15), [R.choice([(.6, .8, .4), (1.3, 1.1, .6)])], 55, .12) for a, b in ((-.3, -1.0), (.3, -.4), (-.25, .3), (.3, .95))]
for s in (-1, 1):
    w = s * 32.5
    for u in np.arange(-44, 6, 2.7):
        if R.random() < .55: na_rynku(auto, float(u), w, RA + s * math.pi / 2 + R.uniform(-.04, .04))
    for u in np.arange(-44, 7, 3.4): na_rynku(slupek, float(u), s * 29.3)
for w in np.arange(-26, 27, 2.7):
    if R.random() < .5 and abs(w) > 4: na_rynku(auto, -45.5 + 1.8, float(w), RA + R.uniform(-.04, .04))
for w in np.arange(-24, 25, 2.7):
    if R.random() < .7: na_rynku(auto, 37, float(w), RA + math.pi + R.uniform(-.04, .04))
# nocny targ przy fontannie
RS = random.Random(19)
def stragan(u, w, a, c, i):
    """stragan z osobnych części: stelaż, dach z falbaną, blat na kozłach, skrzynki, luźne owoce, lampiony i szyld. Bity: 1 stelaż, 2 dach, 4 kozły, 8 blat, od 16 skrzynki"""
    for _ in range(12): R.choice((1, 2, 3, 4, 5)); [R.uniform(0, 1) for _ in range(12)]      # tyle losowań co dawniej, żeby reszta miasta wyszła tak samo
    x, y = ur(u, w); z = g1(x, y); g = grupa(); K = (.85, .82, .74); DRW = [(2.2, 1.55, 1.05), (1.9, 1.3, .85), (2.4, 1.75, 1.25)]; OWOCE = [(.85, .30, .04), (.75, .06, .05), (.20, .48, .08), (.88, .66, .08), (.38, .10, .32), (.95, .42, .10), (.45, .60, .12)]
    X0, X1, Y0_, Y1_ = -.35, 1.95, -.1, 3.0
    def owoc(p, r, col, d=.3): tube('metal', [(p[0], p[1], p[2] - r * .92), (p[0], p[1], p[2] - r * .55), (p[0], p[1], p[2] + r * .15), (p[0], p[1], p[2] + r * .75), (p[0], p[1], p[2] + r * .95)], [r * .35, r * .84, r, r * .62, r * .1], col, 7, d)
    def skrz(bx, by, bz, bit, w_=.44, gl=.36, ow=None, luz=2, a0=0):
        """ażurowa skrzynka z owocami; kilka z wierzchu leży luzem"""
        dc = RS.choice(DRW)
        with czesc('skrz', (bx - w_ / 2, by, bz), (bx + w_ / 2, by, bz), .17, w=gl, g=g, k=bit, z=8 if bz > .5 else 0):
            box('deck', bx - w_ / 2 + .012, bx + w_ / 2 - .012, by - gl / 2 + .012, by + gl / 2 - .012, bz, bz + .025, tuple(v * .5 for v in dc), 'd', dens=.4)
            for s in (-1, 1):
                for zz in (.02, .10): box('deck', bx - w_ / 2, bx + w_ / 2, by + s * gl / 2 - .006, by + s * gl / 2 + .006, bz + zz, bz + zz + .062, tuple(v * RS.uniform(.85, 1.1) for v in dc), dens=.4); box('deck', bx + s * w_ / 2 - .006, bx + s * w_ / 2 + .006, by - gl / 2, by + gl / 2, bz + zz, bz + zz + .062, tuple(v * RS.uniform(.85, 1.1) for v in dc), dens=.4)
            for sx in (-1, 1):
                for sy in (-1, 1): box('deck', bx + sx * (w_ / 2 - .02) - .014, bx + sx * (w_ / 2 - .02) + .014, by + sy * (gl / 2 - .02) - .014, by + sy * (gl / 2 - .02) + .014, bz, bz + .175, dc, 'd', dens=.3)
            if ow:
                r = .047
                for jx in range(4):
                    for jy in range(3): owoc((bx + (jx - 1.5) * .095 + RS.uniform(-.008, .008), by + (jy - 1) * .098 + RS.uniform(-.008, .008), bz + .115 + RS.uniform(0, .02)), r * RS.uniform(.92, 1.08), tuple(v * RS.uniform(.75, 1.2) for v in ow))
                box('metal', bx - .055, bx + .055, by - gl / 2 - .02, by - gl / 2 - .014, bz + .16, bz + .27, (1.2, 1.15, .9), dens=.4)
        if ow:
            for j in range(luz):
                p = (bx + RS.uniform(-.13, .13), by + (j - .5) * .16, bz + .20)
                with czesc('owoc', (p[0], p[1], p[2] - .046), h=.092, w=.092, g=g, z=bit | 8 if bz > .5 else bit): owoc(p, .046, tuple(v * RS.uniform(.8, 1.2) for v in ow))
    with ramka(x, y, z, RA + a):
        for px in (X0 + .3, X1 - .1):      # stelaż: cztery rury ze stopami i obejmami
            for py in (Y0_ + .1, Y1_ - .1):
                hh = 2.42 if px < 1 else 2.62
                with czesc('rurka', (px, py, 0), h=hh, w=.07, g=g, k=1): tube('metal', [(px, py, .02), (px, py, hh)], .026, (.55, .56, .58), 8, .4); tube('metal', [(px, py, 0), (px, py, .025)], .085, (.25, .25, .26), 8, .2); [tube('metal', [(px, py, zz), (px, py, zz + .06)], .036, (.12, .12, .13), 8, .2) for zz in (1.2, hh - .12)]
        xg, zg_ = .85, 3.12      # kalenica
        for s, xe, ze in ((-1, X0 - .25, 2.42), (1, X1 + .2, 2.52)):      # dwie połacie po dwa płaty, każdy z falbaną
            for h_ in (0, 1):
                ya, yb = Y0_ - .15 + h_ * 1.7, Y0_ - .15 + (h_ + 1) * 1.7
                with czesc('plandeka', (min(xe, xg), (ya + yb) / 2, ze), (max(xe, xg), (ya + yb) / 2, ze), .55, w=1.6, g=g, k=2, z=1):
                    n = 5
                    for k in range(n):
                        y0, y1 = ya + (yb - ya) * k / n, ya + (yb - ya) * (k + 1) / n; cc = c if (k + h_ * n) % 2 else K; m_ = ((xe + xg) / 2, (ze + zg_) / 2 - .035)
                        for e, nz in ((0, 1), (.012, -1)): q('metal', [(xe, y0, ze - e), (xe, y1, ze - e), (m_[0], y1, m_[1] - e), (m_[0], y0, m_[1] - e)], (0, 0, nz), cc, dens=.7); q('metal', [(m_[0], y0, m_[1] - e), (m_[0], y1, m_[1] - e), (xg, y1, zg_ - e), (xg, y0, zg_ - e)], (0, 0, nz), cc, dens=.7)
                        for nx in (-1, 1): q('metal', [(xe, y0, ze), (xe, y1, ze), (xe + s * .015, y1 - .06, ze - .20), (xe + s * .015, y0 + .06, ze - .20)], (nx, 0, 0), cc, dens=.6); q('metal', [(xe + s * .015, y0 + .06, ze - .20), (xe + s * .015, y1 - .06, ze - .20), (xe + s * .018, (y0 + y1) / 2 + .03, ze - .25), (xe + s * .018, (y0 + y1) / 2 - .03, ze - .25)], (nx, 0, 0), cc, dens=.5)
                    tube('metal', [(xe, ya, ze - .02), (xe, yb, ze - .02)], .016, (.5, .5, .52), 5, .3); tube('metal', [(xg, ya, zg_ - .03), (xg, yb, zg_ - .03)], .016, (.5, .5, .52), 5, .3)
        for py in (.35, 1.45, 2.55):      # kozły
            with czesc('deska', (0, py, 0), (.95, py, 0), .84, w=.08, g=g, k=4): [box('deck', px, px + .05, py - .03, py + .03, 0, .84, (1.4, .95, .6), dens=.4) for px in (0, .9)]; box('deck', 0, .95, py - .02, py + .02, .30, .36, (1.4, .95, .6), dens=.4); box('deck', 0, .95, py - .025, py + .025, .78, .84, (1.4, .95, .6), dens=.4)
        for j in range(4):      # blat z czterech desek
            x_ = -.08 + j * .275; cc = tuple(v * RS.uniform(.85, 1.1) for v in (2.3, 1.65, 1.15))
            with czesc('deska', (x_ + .13, 0, .84), (x_ + .13, 2.9, .84), .045, w=.26, g=g, k=8, z=4): box('deck', x_, x_ + .265, 0, 2.9, .84, .885, cc, dens=.7)
        for j in range(4):      # front z desek
            zz = .10 + j * .175; cc = tuple(v * RS.uniform(.8, 1.1) for v in (1.7, 1.1, .75))
            with czesc('deska', (-.10, .05, zz), (-.10, 2.85, zz), .16, w=.03, g=g, z=4): box('deck', -.115, -.09, .05, 2.85, zz, zz + .16, cc, dens=.6)
        bit = 16
        for r_ in range(2):
            for k in range(6): skrz(.18 + r_ * .47, .28 + k * .47, .89 + r_ * .0, bit, .44, .40, OWOCE[(k * 3 + r_ * 2 + i) % 7]); bit <<= 1
        for px, py, pz, ow in ((-.62, -.35, 0, OWOCE[(i + 2) % 7]), (-.62, 3.25, 0, OWOCE[(i + 4) % 7]), (-.60, 3.25, .19, None), (1.45, 2.9, 0, None)): skrz(px, py, pz, bit if ow or pz else 1 << 28, .46, .38, ow, 2); bit <<= 1
        with czesc('worek', (1.45, .2, 0), h=.62, w=.42, g=g): tube('plaster', [(1.45, .2, 0), (1.45, .2, .05), (1.46, .2, .28), (1.45, .21, .48), (1.45, .2, .58), (1.44, .2, .64)], [.17, .21, .22, .19, .07, .10], (.95, .72, .42), 10, .5)
        with czesc('drobne', (.82, 1.45, .885), h=.30, w=.24, g=g, z=8): box('metal', .70, .94, 1.33, 1.57, .885, .97, (.62, .64, .66), dens=.4); box('metal', .72, .92, 1.35, 1.55, 1.0, 1.015, (.85, .86, .88), dens=.4); tube('metal', [(.82, 1.45, .97), (.82, 1.45, 1.0)], .03, (.4, .4, .4), 6, .2); box('glow', .695, .70, 1.38, 1.52, .905, .95, (.1, 1, .5, .5), 'r', dens=0)
        for yy in (.55, 1.45, 2.35):
            with czesc('lampion', (.1, yy, 2.0), h=.36, w=.30, g=g, z=2): lantern(.1, yy, 2.2, .15, False)
            light((.3, yy, 1.95), None, .12, .12, (1, .55, .22), 34)
        sg = SIGNS[i]; h = 2.2 / sg['asp']; u0, v0, u1, v1 = sg['uv']
        with czesc('szyld', (-.66, .35, 2.62), (-.66, 2.55, 2.62), h, w=.06, g=g, z=1): q('sign', [(-.68, 2.55, 2.62), (-.68, .35, 2.62), (-.68, .35, 2.62 + h), (-.68, 2.55, 2.62 + h)], (-1, 0, 0), (1, .3, 0), [(u0, v1), (u1, v1), (u1, v0), (u0, v0)], dens=0); box('metal', -.665, -.63, .31, 2.59, 2.58, 2.66 + h, (.16, .13, .11), dens=.4); [box('deck', -.66, -.60, y_ - .03, y_ + .03, 2.3, 2.62, (1.3, .9, .6), dens=.3) for y_ in (.6, 2.3)]
for k, (u, w) in enumerate(((-36, 12), (-36, 17), (-36, 22), (-36, -14), (-36, -19), (-36, -24))): stragan(u, w, 0, R.choice([(.6, .1, .08), (.08, .3, .4), (.65, .45, .1)]), (10, 11, 9, 14, 12, 15)[k])
print('rynek', len(Q), flush=True)
# ================= kościół =================
def kosciol():
    br = (1.12, 1, .95); bi = (1.7, 1.68, 1.6); z = g1(84, -99) + .02
    with ramka(85.6, -99.3, z, 0):
        def mur(x0, x1, y0, y1, h, skip='', cz=''): 
            zz = -1.5
            while zz < h - .01: z2 = min(zz + 4.5, h); box('brick', x0, x1, y0, y1, zz, z2, br, 'ud' + skip, dens=.6); zz = z2
        def pas(x0, x1, y0, y1, zz, h=.32, o=.07): box('plaster', x0 - o, x1 + o, y0 - o, y1 + o, zz, zz + h, bi, dens=.5)
        def fryz(x0, x1, y0, y1, zz):
            for k in range(3): box('brick', x0 - .07 * (k + 1), x1 + .07 * (k + 1), y0 - .07 * (k + 1), y1 + .07 * (k + 1), zz + k * .3, zz + k * .3 + .16, (.95, .85, .8), dens=.5)
        def baszta(x, y, r, h, ost=True, pasy=()):
            rura('brick', x, y, -1.5, h * .33, r * 1.1, br); rura('brick', x, y, h * .33, h, r, br); tube('brick', [(x, y, -.5), (x, y, .5), (x, y, .75)], [r * 1.25, r * 1.25, r * 1.1], br, 12, .4)
            for zz in (h * .33, h * .62): tube('brick', [(x, y, zz - .12), (x, y, zz), (x, y, zz + .12)], [r * 1.02, r * 1.16, r * 1.02], (.9, .8, .75), 14, .4)
            for zz in pasy: tube('plaster', [(x, y, zz), (x, y, zz + .32)], r + .05, bi, 14, .5)
            for k in range(3): tube('brick', [(x, y, h + k * .28), (x, y, h + k * .28 + .28)], r * (1.12 - .1 * k), (.95, .85, .8), 14, .4)
            tube('metal', [(x, y, h + .84), (x, y, h + .9), (x, y, h + 2.0)], [r * 1.05, r * 1.0, .03], (.16, .18, .17), 12, .4)
            if ost: krzyz(x, y, h + 1.9, 1.5)
        def krzyz(x, y, zz, s): tube('metal', [(x, y, zz), (x, y, zz + s)], .045, (.05, .05, .05), 5, .2); tube('metal', [(x, y - s * .28, zz + s * .62), (x, y + s * .28, zz + s * .62)], .04, (.05, .05, .05), 5, .2)
        Hw = 15.0; w = 4.2       # wieża frontowa
        mur(0, 7, -w, w, Hw); [pas(0, 7, -w, w, zz) for zz in (9.2, 13.6)]; fryz(0, 7, -w, w, 14.1); baszta(-.1, -w, 1.15, 17.2, True, (9.2, 13.6)); baszta(-.1, w, 1.15, 17.2, True, (9.2, 13.6))
        q('brick', [(-.05, -w, Hw), (-.05, w, Hw), (-.05, 0, Hw + 4), (-.05, 0, Hw + 4)], (-1, 0, 0), br, dens=.6)
        for s in (-1, 1): polac((-.4, s * (w + .4), Hw - .1), (7, s * (w + .4), Hw - .1), (7, 0, Hw + 4.2), (-.4, 0, Hw + 4.2)); tube('metal', [(-.35, s * (w + .3), Hw - .02), (-.35, 0, Hw + 4.2)], .14, (.12, .08, .07), 5, .3)
        box('brick', .1, .9, -.4, .4, Hw + 3.8, Hw + 5, br, dens=.4); tube('metal', [(.5, 0, Hw + 5), (.5, 0, Hw + 5.4), (.5, 0, Hw + 5.8), (.5, 0, Hw + 6.0)], [.4, .15, .28, .05], (.14, .2, .18), 9, .3); krzyz(.5, 0, Hw + 5.9, 2.0)
        def tarcza(x, yy, zz, r, a):        # okrągłe okno w białej oprawie
            with ramka(x, yy, 0, a), ramka(-SW, 0, 0, 0): n = 20; pp = [(SW - .05, r * math.cos(2 * math.pi * k / n), zz + r * math.sin(2 * math.pi * k / n)) for k in range(n + 1)]; [q('plaster', [pp[k], pp[k + 1], (SW - .05, pp[k + 1][1] * .62, zz + (pp[k + 1][2] - zz) * .62), (SW - .05, pp[k][1] * .62, zz + (pp[k][2] - zz) * .62)], (-1, 0, 0), bi, dens=.6) for k in range(n)]; [q('glow', [(SW - .04, .62 * p_[1], zz + .62 * (p_[2] - zz)) for p_ in (pp[k], pp[k + 1], pp[n - 1 - k], pp[n - k])], (-1, 0, 0), (1, .6, .25, .06), dens=0) for k in range(n // 2)]
        tarcza(-.02, 0, 5.6, 1.0, 0); tarcza(3.5, w + .02, 11.3, 1.05, -math.pi / 2); tarcza(3.5, -w - .02, 11.3, 1.05, math.pi / 2)
        with ramka(-SW, 0, 0, 0): zegar(0, 11.5, 1.1, SW - .1, .075)
        # portal
        box('brick', -.35, 0, -2.0, 2.0, -.2, 4.3, (.55, .5, .5), 'r', dens=.8); box('brick', -.42, 0, -1.55, 1.55, 4.1, 4.4, (.9, .8, .75), 'r', dens=.6); box('plaster', -.4, -.3, -1.25, 1.25, 3.0, 3.8, (1.5, 1.35, 1.1), 'r', dens=.9); q('glow', [(-.37, -1.05, 0), (-.37, 1.05, 0), (-.37, 1.05, 2.9), (-.37, -1.05, 2.9)], (-1, 0, 0), (1, .55, .22, .05), dens=0); light((-.8, 0, 2.6), (-1, 0, -.6), 1.6, .8, (1, .62, .3), 120)
        for s in (-1, 1): box('metal', -.6, -.36, s * 1.05 - .04, s * 1.05 + .04, 0, 2.9, (.09, .06, .05), dens=.5); box('plaster', -.12, 0, s * 2.6 - .5, s * 2.6 + .5, 3.3, 4.7, (1.2, 1.15, 1.05), 'r', dens=.8)
        # nawa i prezbiterium ze schodkowymi szczytami
        def schodki(x, w_, z0, h, t=.55, st=6):
            for k in range(st): ww = w_ * (1 - k / st); box('brick', x, x + t, -ww, ww, z0 + h * k / st, z0 + h * (k + 1) / st + .5, br, 'd', dens=.5); [box('plaster', x - .06, x + t + .06, *sorted((s * ww, s * (ww - w_ / st))), z0 + h * (k + 1) / st + .5, z0 + h * (k + 1) / st + .62, bi, dens=.3) for s in (-1, 1)]
        def korpus(x0, x1, w_, h, hd, okien):
            mur(x0, x1, -w_, w_, h); pas(x0, x1, -w_, w_, h - .9)
            for s in (-1, 1): polac((x0, s * (w_ + .45), h - .15), (x1, s * (w_ + .45), h - .15), (x1, 0, h + hd), (x0, 0, h + hd))
            schodki(x0, w_, h, hd); schodki(x1 - .5, w_, h, hd)
            for k in range(okien):
                xx = x0 + (x1 - x0) * (k + .5) / okien; r = .62; b, t_ = 2.6, h - 2.6
                for s in (-1, 1):
                    y = s * (w_ + .04); n = 8; ar = [(xx + r * math.cos(math.pi * j / n), t_ + r * 1.2 * math.sin(math.pi * j / n)) for j in range(n + 1)]; AR = [(xx + (r + .3) * math.cos(math.pi * j / n), t_ + (r + .3) * 1.2 * math.sin(math.pi * j / n)) for j in range(n + 1)]
                    q('glow', [(xx - r, y, b), (xx + r, y, b), (xx + r, y, t_), (xx - r, y, t_)], (0, s, 0), (1, .55, .2, .07), dens=0); [q('glow', [(xx, y, t_), (ar[j][0], y, ar[j][1]), (ar[j + 1][0], y, ar[j + 1][1]), (xx, y, t_)], (0, s, 0), (1, .55, .2, .07), dens=0) for j in range(n)]
                    for sx in (-1, 1): box('plaster', *sorted((xx + sx * r, xx + sx * (r + .3))), *sorted((s * w_, y + s * .02)), b - .2, t_, bi, dens=.5)
                    for j in range(n): q('plaster', [(ar[j][0], y + s * .02, ar[j][1]), (AR[j][0], y + s * .02, AR[j][1]), (AR[j + 1][0], y + s * .02, AR[j + 1][1]), (ar[j + 1][0], y + s * .02, ar[j + 1][1])], (0, s, 0), bi, dens=.5)
                    light((xx, s * (w_ + 1.8), .9), (0, -s * .5, 1), 1, .3, (1, .68, .4), 380)
                    if k: xb = x0 + (x1 - x0) * k / okien; box('brick', xb - .4, xb + .4, *sorted((s * w_, s * (w_ + .9))), -1, h * .55, br, dens=.4); q('roof', [(xb - .45, s * (w_ + 1), h * .55 - .1), (xb + .45, s * (w_ + 1), h * .55 - .1), (xb + .45, s * w_, h * .72), (xb - .45, s * w_, h * .72)], (0, s, 1), dens=.4)
        korpus(7, 22.5, 6.6, 9.6, 6.4, 4); korpus(22.5, 34.5, 6.6, 8.4, 5.2, 3)
        for s in (-1, 1): baszta(6.6, s * 6.9, 1.0, 11.6, False, (8.7,)); baszta(34.4, s * 6.8, .9, 11, False, (7.5,))
        mur(23, 34, 6.6, 9.6, 3.2); polac((23, 9.9, 3.1), (34, 9.9, 3.1), (34, 6.6, 5.6), (23, 6.6, 5.6)); box('brick', 33.6, 34.4, -.6, .6, 13.4, 15.4, br, dens=.4)
        for yy, c, pw in ((-6, (1, .6, .28), 1300), (0, (1, .66, .36), 900), (6, (1, .6, .28), 1300)): light((-7, yy, 1.6), (1, -yy * .04, 1.05), 1, .4, c, pw * 5)
        for s in (-1, 1): light((3.5, s * 9, 1.2), (0, -s * .5, 1), 1, .4, (1, .72, .45), 1100)
kosciol(); print('kościół', len(Q), flush=True)
# ================= przy trasie: latarnie, słupki, ogrodzenia, lampiony =================
wolne = unary_union([BUD[i] for i in range(len(BUD)) if BUD[i].distance(OS) < 30]).buffer(.5); shapely.prepare(wolne)
def lampa_b(x, y, z, kat, c):
    """szara latarnia z bulwaru: wygięty trzon i klosz jak dzwon"""
    with ramka(x, y, z, kat), czesc('lampa', h=5.2, sw=(1.2, 0, 4.1)): tube('metal', [(0, 0, -.2), (0, 0, 4.6)] + [(.6 - .6 * math.cos(t), 0, 4.6 + .6 * math.sin(t)) for t in (.5, 1, 1.6, 2.2, 2.8, 3.14)], .045, (.5, .52, .54), 7, .3); tube('metal', [(1.2, 0, 4.62), (1.2, 0, 4.45), (1.2, 0, 4.2)], [.06, .1, .3], (.6, .62, .64), 10, .3); tube('glow', [(1.2, 0, 4.2), (1.2, 0, 4.1), (1.2, 0, 4.02)], [.2, .17, .02], c + (1.3,), 8, 0); light((1.2, 0, 3.95), None, .16, .16, c, 1500)
LAMP = np.arange(7, LEN - 30, 14); bl = lambda i, t: rog(i, t)
for k, s in enumerate(LAMP):
    i = idx(s); sd = 1 if k % 2 and s < SBU - 8 else -1; w = HW[i] + .45 if CH[i] > .9 else HW[i] + CH[i] + .35; x, y, z = rog(i, sd * w, .1); c = (1, .78, .5) if k % 3 else (.6, .82, 1); kat = math.atan2(-sd * -T[i][0], -sd * T[i][1])
    if s < SBU - 8: latarnia(x, y, z, kat, 5.4, 1, c, 330, s < SB)
    elif s < SM - 4:
        lampa_b(x, y, z, kat, c)
for i in range(idx(6), idx(SN), 5):
    for s in (-1, 1):
        if CH[i] > 1.4 and i % 4 == 0 and (s > 0 or S[i] > 70) and not UL.contains(Point(bl(i, s * (HW[i] + .7))[:2])): x, y, z = rog(i, s * (HW[i] + .35), .13); slupek(x, y, z)
def plot(od, do, s, w, rodz):
    """ogrodzenie wzdłuż trasy"""
    I = list(range(od, do, 5))
    for i, j in zip(I, I[1:]):
        a, b = rog(i, s * (HW[i] + w(i))), rog(j, s * (HW[j] + w(j))); p = Point((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        if wolne.contains(p) or UL.contains(p) or CHO.contains(p) or KOR.contains(p) or RYN.contains(p): continue
        z = min(a[2], b[2]); L = math.dist(a[:2], b[:2])
        if abs(K[i]) > .05 and s * K[i] < 0: continue
        with na_krawedzi(a[:2], b[:2], z):
            if rodz == 'zywoplot':
                KZ = [(.42, .62, .36), (.34, .52, .3), (.55, .68, .36)]; h = R.uniform(1.25, 1.4); box('grass', SW - .24, SW + .24, 0, L, -.4, h - .08, (.17, .25, .14), 'd', dens=.3); listki(SW - .32, SW + .32, 0, L, .02, h + .02, KZ, 9999, .105)
            elif rodz == 'mur': box('plaster', SW - .1, SW + .1, 0, L, -.5, 1.0, (1.45, 1.4, 1.25), dens=.5); box('roof', SW - .2, SW + .2, 0, L, 1.0, 1.08, dens=.4); box('brick', SW - .2, SW + .2, -.2, .2, -.5, 1.4, dens=.5)
            elif rodz == 'siatka':
                box('plaster', SW - .08, SW + .08, 0, L, -.5, .3, (1, 1, 1), dens=.4)
                with czesc('plot', (SW, 0, .3), (SW, L, .3), 1.2):
                    tube('metal', [(SW, 0, .2), (SW, 0, 1.5)], .035, (.08, .1, .09), 5, .3)
                    for h in (.45, 1.4): tube('metal', [(SW, 0, h), (SW, L, h)], .02, (.08, .1, .09), 4, .2)
                    for y in np.arange(.15, L, .16): box('metal', SW - .008, SW + .008, float(y) - .008, float(y) + .008, .45, 1.45, (.08, .1, .09), 'udrb', dens=.12)
            elif rodz == 'krzewy':
                for _ in range(3): y, x, h, wk = R.uniform(.3, L - .3), R.uniform(-.6, .8), R.uniform(.45, .85), R.uniform(.3, .5); c = R.choice([(1.5, .75, .42), (1.2, .55, .35), (1.3, 1.0, .5), (.7, .75, .4)]); listki(SW + x - wk, SW + x + wk, y - wk, y + wk, 0, h, [c], 40, .15); tube('grass', [(SW + x, y, -.3), (SW + x, y, h * .6), (SW + x, y, h * .95)], [wk * .8, wk * .8, .1], tuple(v * .5 for v in c), 7, .3)
RODZ = ['zywoplot', 'siatka', 'mur', 'zywoplot', 'siatka']; i = idx(SB + 12); k = 0
while i < idx(SBU - 12):
    d = R.randrange(28, 56)
    for s in (-1, 1): plot(i, min(i + d, idx(SBU - 12)), s, lambda j: CH[j] + .55, RODZ[(k + (s > 0) * 2) % 5])
    i += d; k += 1
plot(idx(SBU + 4), int(np.argmin(np.hypot(P[:, 0] - 279, P[:, 1] - 80))), -1, lambda j: 1.3, 'krzewy'); plot(int(np.argmin(np.hypot(P[:, 0] - 285, P[:, 1] - 190))), idx(SM - 26), -1, lambda j: 1.3, 'krzewy')
# skarpa bulwaru: na przemian betonowe płyty i trawa z trzciną, jak na zdjęciach
KB = min(idx(SM - 110), int(np.argmin(np.hypot(P[:, 0] - 292, P[:, 1] - 112)))); I = list(range(idx(SBU + 5), KB, 4))
for i, j in zip(I, I[1:]):
    m = S[i] - SBU; bet = (m // 38) % 3 == 1; ko = (1.0, .95, .82) if bet else (.8, .78, .5); o0, o1 = HW[i] + CH[i] + .13, HW[j] + CH[j] + .13; sz = lambda n_, t: t + 2.1 + .25 * math.sin(S[n_] / 7)
    pa, pb, pc, pd = rog(i, o0, .02), rog(j, o1, .02), rog(j, sz(j, o1)), rog(i, sz(i, o0)); pc, pd = (*pc[:2], -.55), (*pd[:2], -.55); q('plaster' if bet else 'grass', [pa, pb, pc, pd], (T[i][1], -T[i][0], 1.2), ko, dens=.7)
    if not bet: a = P[i] + np.array([T[i][1], -T[i][0]]) * (o0 + .7); listki(a[0] - .8, a[0] + .8, a[1] - .8, a[1] + .8, H[i] - .8, H[i] - .1, [(.8, .95, .42), (1.3, 1.05, .5), (.6, .8, .36)], 34, .15)
for s in np.arange(SBU + 16, SM - 50, 9.5):      # szpaler kulistych klonów po stronie skarpy
    x, y, z = rog(idx(s), -(HW[idx(s)] + 3.4 + .4 * math.sin(s)))
    if not UL.buffer(.5).contains(Point(x, y)) and not wolne.contains(Point(x, y)) and not RAB_.buffer(1.5).contains(Point(x, y)) and not 78 < y < 166: klon(x, y, g1(x, y), 1.35, 2.2, None)
def kladka(s, dl, sz, z, plywa, lod=None):
    """pomost dla łodzi prostopadle do bulwaru; pływający leży na niebieskich beczkach"""
    i = idx(s); x, y, _ = rog(i, HW[i] + CH[i] + 1.3); a = math.atan2(-T[i][0], T[i][1])
    with ramka(x, y, 0, a):
        for u in np.arange(0, dl, .22): box('deck', u, u + .19, -sz / 2, sz / 2, z, z + .05, tuple(R.uniform(.85, 1.25) * k for k in (1.5, 1.4, 1.25)), 'd', dens=.35)
        for v in (-sz / 2 + .1, sz / 2 - .1): box('deck', 0, dl, v - .05, v + .05, z - .15, z, (.8, .75, .7), dens=.3)
        if plywa: [tube('metal', [(u, -sz / 2 - .05, .1), (u, sz / 2 + .05, .1)], .22, (.02, .2, .5), 9, .3) for u in np.arange(1, dl, 2.1)]
        else: [tube('plaster', [(u, v, -1.2), (u, v, z)], .07, (.35, .3, .26), 6, .3) for u in np.arange(1.2, dl, 2.6) for v in (-sz / 2 + .15, sz / 2 - .15)]
    if lod: x, y, _ = rog(i, HW[i] + CH[i] + 1.3 + dl * .6); LODZIE.append((x + T[i][0] * (sz / 2 + 1.5), y + T[i][1] * (sz / 2 + 1.5), a, lod))
WA = LineString([p for r in D['drogi'] if r['n'] == 'Wąska' for p in r['p'] if p[1] < 92 and p[0] > 200][::-1])
for k, s in enumerate(np.arange(8, WA.length, 27)):       # latarnie na Wąskiej, nad skarpą
    a, b = WA.interpolate(s), WA.interpolate(s + 1); dx, dy = b.x - a.x, b.y - a.y; o = 1 if dy > 0 else -1; x, y = a.x - dy * o * 3.4, a.y + dx * o * 3.4
    if not KOR.contains(Point(x, y)) and not wolne.contains(Point(x, y)): latarnia(x, y, g1(x, y), math.atan2(dx * -o, dy * o), 5.4, 1, (1, .74, .42), 330, False)
UB = [[], 0]
for r in D['drogi']:       # latarnie na bocznych ulicach i ścieżkach skarpy, żeby zbocze nie ginęło w czerni
    l = LineString(r['p']); ul = r['k'] in ('residential', 'tertiary', 'unclassified', 'living_street')
    if l.distance(OS) > 62 or r['n'] in ('Wąska', 'Bulwar Nadnarwiański') or not ul and r['k'] not in ('footway', 'path', 'service'): continue
    for s in np.arange(12, l.length, 30):
        a, b = l.interpolate(s), l.interpolate(min(s + 1, l.length)); L = a.distance(b)
        if L < .1: continue
        dx, dy = (b.x - a.x) / L, (b.y - a.y) / L; w = 3.4 if ul else 1.6; x, y = a.x - dy * w, a.y + dx * w; p = Point(x, y); d = OS.distance(p)
        if d < 13 or d > 62 or RYN.contains(p) or KOR.contains(p) or UL.contains(p) or wolne.contains(p) or any(b_.distance(p) < 1 for b_ in BUD) or tr.WODA.distance(p) < 3 or any(math.dist(p.coords[0], o) < 22 for o in UB[0]) or sbox(205, 78, 300, 188).contains(p) or sbox(-40, -150, 100, -108).contains(p): continue
        UB[0].append((x, y)); latarnia(x, y, g1(x, y), math.atan2(-dx, dy), 5.0, 1, (1, .74, .42), 300, False)
print('latarnie boczne', len(UB[0]))
LODZIE = []; kladka(SBU + 48, 5.5, 1.5, .38, 0); kladka(SBU + 92, 11, 1.7, .36, 1, (.03, .06, .25)); kladka(SBU + 150, 9, 1.5, .4, 0, (.5, .5, .52)); kladka(SBU + 205, 12, 1.8, .36, 1, (.4, .03, .03)); kladka(SBU + 262, 6, 1.5, .4, 0); kladka(SBU + 318, 10, 1.7, .36, 1, (.03, .2, .3))
for s in np.arange(SBU + 30, SM - 60, 46): i = idx(s); x, y, z = rog(i, -(HW[i] + 1.0)); 90 < y < 166 or lawka(x, y, z, math.atan2(-T[i][0], T[i][1]))
x, y, z = rog(idx(SBU + 14), -(HW[idx(SBU + 14)] + .8)); tube('metal', [(x, y, z), (x, y, z + 2.9)], .04, (.05, .05, .06), 7, .4)      # drogowskaz
for k, (a, c) in enumerate(((.3, (.02, .05, .4)), (.35, (.5, .02, .03)), (1.9, (.02, .05, .4)), (3.4, (.02, .05, .4)))):
    with ramka(x, y, z + 2.2 + k * .17, a): box('metal', .05, .8, -.012, .012, 0, .14, c, dens=.8)
# barierka bulwaru: niebiesko-żółta
I = list(range(idx(SBU + 4), idx(SM - 12), 4))
for n, (i, j) in enumerate(zip(I, I[1:])):
    a, b = [rog(k, HW[k] + .55) for k in (i, j)]
    if 121 < a[1] < 163 or 189.6 < a[1] < 195.4 or 189.6 < b[1] < 195.4: continue      # przy jezdni Piaskowej barierki nie ma
    c = ((.02, .42, .85), (.95, .68, .08))[(n // 2) % 2]
    with czesc('plot', a, b, 1.05, w=.07):
        for h in (.5, 1.0): tube('metal', [(a[0], a[1], a[2] + h), (b[0], b[1], b[2] + h)], .032, c, 7, .4)
        tube('metal', [(a[0], a[1], a[2] - .3), (a[0], a[1], a[2] + 1.0), (a[0], a[1], a[2] + 1.04)], [.036, .036, .012], c, 7, .4); tube('metal', [(a[0], a[1], a[2] - .02), (a[0], a[1], a[2] + .012)], .075, tuple(v * .6 for v in c), 8, .2)
for s, z in ((SB - 60, 5.9), (SB - 25, 6.1), (SB + 30, 6), (SB + 75, 6), (SB + 120, 6), (SB + 165, 6), (112, 6), (150, 6), (205, 6), (250, 6)):       # lampiony nad ulicą
    i = idx(s); w = HW[i] + .5; a, b = np.array(rog(i, -w, z)), np.array(rog(i, w, z)); p = [tuple(a + (b - a) * t - (0, 0, .9 * 4 * t * (1 - t))) for t in np.linspace(0, 1, 13)]; tube('metal', p, .012, (.05, .05, .05), 4, .2)
    for sd in (-w, w): x, y, zz = rog(i, sd); tube('metal', [(x, y, zz), (x, y, zz + z + .1)], .05, (.06, .06, .065), 7, .35)
    for k in (2, 4, 6, 8, 10): lantern(p[k][0], p[k][1], p[k][2] - .32, l=k in (2, 6, 10))
# ================= plaża: pawilon, plac wodny, wierzba; molo =================
exec(open(Path(__file__).parent / 'plaza.py').read())
px, py = 257, 224; z = g1(px, py) + .03; KW = ((1.75, 1.05, .12), (1.7, 1.6, 1.35), (1.7, .55, .12))      # mozaika placu wodnego: żółto-biało-pomarańczowe zygzaki
for k in range(12):
    for j in range(-2, 7):
        e = lambda i_, j_: (px - 6 + i_, min(max(py - 4 + j_ * 1.4 + 2 * abs((i_ / 2) % 2 - 1), py - 4), py + 4)); p = [e(k, j), e(k + 1, j), e(k + 1, j + 1), e(k, j + 1)]
        if p[2][1] - p[1][1] + p[3][1] - p[0][1] > .02: q('plaster', [k_ + (g1(*k_) + .035,) for k_ in p], (0, 0, 1), KW[j % 3], dens=.7)
for x, y, k_ in ((249, 218, .8), (266, 219, 2.4), (249.5, 229.5, -.8), (266, 230, -2.4), (277, 214, 2), (280, 240, -2), (262, 206, 1.5)):
    if not KOR.buffer(.6).contains(Point(x, y)): lampa_b(x, y, g1(x, y), k_, (1, .78, .5))
def klomb(x0, x1, y0, y1):
    """niski, zielono-żółty żywopłot w prostokącie, jak na placu przy plaży"""
    zz = g1((x0 + x1) / 2, (y0 + y1) / 2); [box('paving', *w_, zz - .3, zz + .12, (1.3, 1.3, 1.3), dens=.5) for w_ in ((x0, x1, y0 - .1, y0), (x0, x1, y1, y1 + .1), (x0 - .1, x0, y0, y1), (x1, x1 + .1, y0, y1))]
    box('grass', x0 + .1, x1 - .1, y0 + .1, y1 - .1, zz, zz + .34, (.42, .5, .25), 'd', dens=.4)
    for a in np.arange(x0 + .4, x1, .8):
        for b in np.arange(y0 + .4, y1, .8): listki(a - .4, a + .4, b - .4, b + .4, zz + .1, zz + R.uniform(.38, .55), [R.choice([(1.5, 1.25, .5), (1.2, 1.1, .45), (.55, .8, .4), (.5, .72, .38)])], 26, .13)
for w_ in ((266, 279, 211.2, 215), (252, 263, 212.5, 215.5)):      # przy molo nie ma klombu, jest chodnik
    if not KOR.intersects(sbox(w_[0], w_[2], w_[1], w_[3])): klomb(*w_)
    else: print('klomb na trasie', w_)
LISC_ = lambda x, y, z, r, o, c, wys=0: [q('grass', [(x, y, z), *[(x + r * math.cos(o + t), y + r * math.sin(o + t) * .94, z + wys * (.5 + .5 * math.sin(3 * t + o))) for t in tt]], (0, 0, 1), c, dens=.3) for tt in [[.22 + .8406 * k + d_ for d_ in (0, .4203, .8406)] for k in range(7)]]      # okrągły liść z wcięciem
def kwiat_(x, y, z, zolty=False):
    for n_, r, h, c in ((7, .075, .02, (1.5, 1.5, 1.4) if not zolty else (1.5, 1.15, .06)), (5, .045, .055, (1.6, 1.55, 1.45) if not zolty else (1.6, 1.25, .1))):
        for k in range(n_): a = 6.283 * k / n_ + h * 30; c_, s_ = math.cos(a), math.sin(a); q('plaster', [(x, y, z), (x + r * .6 * c_ + .018 * s_, y + r * .6 * s_ - .018 * c_, z + h * .8), (x + r * c_, y + r * s_, z + h * 1.4), (x + r * .6 * c_ - .018 * s_, y + r * .6 * s_ + .018 * c_, z + h * .8)], (0, 0, 1), c, dens=.2)
def grazele(x, y, rx, ry, n):
    """liście grążeli na wodzie"""
    for _ in range(n):
        t, r_ = R.uniform(0, 6.28), math.sqrt(R.random()); a, b, r = x + rx * r_ * math.cos(t), y + ry * r_ * math.sin(t), R.uniform(.12, .26)
        if tr.WODA.contains(Point(a, b)): o = R.uniform(0, 6); g_ = .75 + .1 * (o * 7 % 5); LISC_(a, b, .02 + .004 * (o % 3), r, o, (.72 * g_, 1.1 * g_, .42 * g_), .008); kwiat_(a + .05, b, .035, o > 3) if o * 13 % 1 < .06 else None
grazele(294, 213, 7, 6, 420); grazele(291, 252, 10, 9, 420)
for x0, y0, a in ((px - 1.5, py, .4), (px + 1.8, py + .4, .1)):       # białe łuki z natryskiem
    with ramka(x0, y0, z, a): tube('metal', [(1.5 * math.cos(t), 0, .9 + 1.6 * math.sin(t)) for t in np.linspace(0, math.pi, 13)], .16, (.95, .95, .95), 8, .5); [tube('metal', [(s * 1.5, 0, 0), (s * 1.5, 0, .25), (s * 1.5, 0, .3), (s * 1.5, 0, .95)], [.42, .22, .19, .19], cc, 9, .5) for s, cc in ((-1, (.95, .35, .03)), (1, (.9, .75, .05)))]; strip((-1.0, -.0, 2.05), (1.0, 0, 2.05), (.2, .7, 1), .8)
for x, y in ((284.2, 218), (284.4, 213.5), (284.6, 209)): maszt(x, y, g1(x, y), 7.5, FLAGI[int(y) % 5], .2)
def wierzba(x, y, h=11):
    z = g1(x, y); drzewo(x, y, z, h, 40)
    with ramka(x, y, z, 0):
        for k in range(70): a = k * 2.4; r = R.uniform(.12, .5) * h; t = h * R.uniform(.6, 1.0) - r * .35; tube('metal', [(r * .8 * math.cos(a), r * .8 * math.sin(a), t), (r * math.cos(a), r * math.sin(a), t - .6), (r * 1.04 * math.cos(a), r * 1.04 * math.sin(a), t - R.uniform(1.6, 3.6))], [.014, .01, .005], (.42, .3, .14), 3, .12); [kepa((r * 1.02 * math.cos(a), r * 1.02 * math.sin(a), t - dz_), .42, (math.cos(a), math.sin(a), 0), R.choice([(.13, .17, .05), (.16, .18, .045), (.10, .15, .045)]), 2, None, (0, 0, -1)) for dz_ in (.1, .9, 1.7, 2.5)]
        light((1.5, 0, .3), (-.1, 0, 1), .5, .5, (1, .62, .25), 420)
wierzba(262, 242); wierzba(272, 262, 9)
for x, y, a in ((271, 236.8, math.pi / 2), (276, 236.8, math.pi / 2), (270, 205, 0), (282.5, 206, math.pi)): lawka(x, y, g1(x, y), a)
MZ = float(H[-1])
def pomost(x0, x1, y0, y1, z, gr=.35, pale=True):
    for a in np.arange(x0, x1, 3):
        for b in np.arange(y0, y1, 3): a2, b2 = min(a + 3, x1), min(b + 3, y1); q('deck', [(a, b, z), (a2, b, z), (a2, b2, z), (a, b2, z)], (0, 0, 1), uv=[(b / 2, a / 2), (b / 2, a2 / 2), (b2 / 2, a2 / 2), (b2 / 2, a / 2)])
    box('plaster', x0, x1, y0, y1, z - gr, z - .02, (.55, .55, .55), 'u', dens=.4)
    if pale: [tube('plaster', [(a, b, -1.5), (a, b, z - gr)], .28, (.75, .75, .75), 8, .4) for a in np.arange(x0 + 1, x1, 4) for b in (y0 + .8, y1 - .8)]
exec(open(Path(__file__).parent / 'bulwar.py').read())
exec(open(Path(__file__).parent / 'farna.py').read())
R4 = random.Random(41); ile_ = 0
for s_ in np.arange(12, SBU - 10, 5.5):      # puszki, kubki, butelki i kartony przy krawężnikach
    i = idx(float(s_) + R4.uniform(-2, 2)); sd = R4.choice((-1, 1)); x, y, z = rog(i, sd * (HW[i] - R4.uniform(.12, .5)), .0); k = R4.randrange(4); a = R4.uniform(0, 6.28); d_ = (math.cos(a), math.sin(a)); ile_ += 1
    with czesc('smiec', (x, y, z), h=.07, w=.07):
        if k == 0: tube('metal', [(x - d_[0] * .06, y - d_[1] * .06, z + .033), (x - d_[0] * .055, y - d_[1] * .055, z + .033), (x + d_[0] * .055, y + d_[1] * .055, z + .033), (x + d_[0] * .06, y + d_[1] * .06, z + .033)], [.024, .032, .032, .024], R4.choice([(.8, .05, .05), (.1, .3, .8), (.7, .6, .1), (.6, .62, .64)]), 9, .2)
        elif k == 1: tube('plaster', [(x - d_[0] * .055, y - d_[1] * .055, z + .035), (x + d_[0] * .055, y + d_[1] * .055, z + .035)], [.028, .038], R4.choice([(1.4, 1.35, 1.25), (.5, .32, .2), (.1, .5, .25)]), 9, .2)
        elif k == 2: tube('metal', [(x - d_[0] * .11, y - d_[1] * .11, z + .036), (x + d_[0] * .03, y + d_[1] * .03, z + .036), (x + d_[0] * .07, y + d_[1] * .07, z + .036), (x + d_[0] * .12, y + d_[1] * .12, z + .036)], [.034, .034, .014, .013], (.05, .16, .06), 9, .2)
        else: q('plaster', [(x - .09, y - .06, z + .012), (x + .07, y - .08, z + .03), (x + .09, y + .06, z + .01), (x - .06, y + .08, z + .035)], (0, 0, 1), (1.3, 1.28, 1.2), dens=.4)
print('śmieci', ile_)
def lodz(x, y, a, c, t=None):
    OBIEKTY.append(dict(t=t or R2.choice(['lodka', 'lodkap']), p=[round(x, 3), round(y, 3), 0], a=round(a, 4), c=[round(v, 4) for v in c], sw=0)); lodz_bryla(x, y, a, c)
@zaslona
def lodz_bryla(x, y, a, c):
    with ramka(x, y, .02, a):
        pr = lambda t: (t, 1.15 * math.sqrt(max(0, 1 - max(0, (t - .2) / 2.9) ** 2)))
        ts = [-2.8, -1.5, -.2, 1, 2, 2.7, 3.08]
        for t0, t1 in zip(ts, ts[1:]):
            for s in (-1, 1): (a0, w0), (a1, w1) = pr(t0), pr(t1); q('metal', [(a0, s * w0 * .7, -.1), (a1, s * w1 * .7, -.1), (a1, s * w1, .45), (a0, s * w0, .45)], (0, s, 0), c, dens=.5); q('metal', [(a0, s * w0, .45), (a1, s * w1, .45), (a1, s * w1 * 1.02, .85), (a0, s * w0 * 1.02, .8)], (0, s, 0), (.92, .92, .92), dens=.5); q('metal', [(a0, 0, .78), (a1, 0, .85), (a1, s * w1, .85), (a0, s * w0, .8)], (0, 0, 1), (.85, .85, .85), dens=.4)
        box('metal', -2.82, -2.78, -1.1, 1.1, -.1, .8, (.92, .92, .92), dens=.4); box('metal', -.9, .7, -.75, .75, .8, 1.35, (.03, .04, .06), dens=.4); box('metal', -1.1, .5, -.85, .85, 1.35, 1.42, c, dens=.4); q('glow', [(3.0, -.05, .9), (3.0, .05, .9), (3.0, .05, 1), (3.0, -.05, 1)], (1, 0, 0), (.3, 1, .5, 1), dens=0)
exec(open(Path(__file__).parent / 'molo.py').read())
zaglowka(309.9, 212.5, 1.5)
for x, y, a, c in ((310.0, 204.4, 1.6, (.4, .03, .03)), (302.6, 206.5, -1.5, (.03, .06, .25)), (298, 171, .3, (.5, .5, .52)), (301, 157, 0, (.03, .06, .25))): lodz(x, y, a, c)
for l_ in LODZIE: lodz(*l_)
pomost(291, 303, 173.2, 174.6, .4, .2); pomost(293, 305, 154, 155.2, .4, .2)
for _ in range(420):     # trzciny
    s = R.uniform(SBU + 8, SM - 25); i = idx(s)
    if (s - SBU) // 38 % 3 == 1 and s < SM - 110: continue
    x, y, _z = rog(i, HW[i] + R.uniform(1.7, 6 if s < SM - 110 else 9))
    if any(d_.buffer(1).contains(Point(x, y)) for d_, _ in DECKI) or y > 204: continue
    if tr.WODA.distance(Point(x, y)) < 1.8: z = g1(x, y); [tube('metal', [(x + dx, y + dy, z - .2), (x + dx * 1.3 + .1, y + dy * 1.3, z + h)], [.012, .004], (.62, .48, .25), 3, .12) for dx, dy, h in [(R.uniform(-.5, .5), R.uniform(-.5, .5), R.uniform(1.2, 2.2)) for _ in range(9)]]
# ================= drzewa =================
KOLID = unary_union([RAB_.buffer(1), NAW_.buffer(1.6), sbox(262, 76, 310, 188), sbox(272, 184, 316, 246), RE_.buffer(6.5), sbox(188, 196, 246, 235)] + [b.buffer(2.2) for b in BUD if b.distance(OS) < 80] + [KOR.buffer(1.4), UL.buffer(1), tr.WODA.buffer(1), RYN, Polygon([(66, -85), (90, -85), (125, -88), (125, -112), (66, -115)]), LWO.buffer(7), sbox(-12, -146, 30, -120), sbox(244, 200, 300, 260)]); shapely.prepare(KOLID)
LAS = unary_union([Polygon(t['p']).buffer(0) for t in D['teren'] if t['k'] in ('forest', 'wood', 'scrub', 'park')]); shapely.prepare(LAS); dr = []
los = random.Random(5)
for _ in range(20000):
    i = los.randrange(N); t = los.choice((-1, 1)) * los.uniform(5, 46); x, y = P[i][0] + T[i][1] * t, P[i][1] - T[i][0] * t; pp = Point(x, y); las = LAS.contains(pp)
    if t > 0 and S[i] > SBU + 4 and S[i] < SM - 90 or KOLID.contains(pp) or S[i] < 40 and x < 62 or not las and los.random() < .93 or any((x - a) ** 2 + (y - b) ** 2 < (16 if las else 60) for a, b in dr): continue
    dr.append((x, y)); d = OS.distance(pp); z = g1(x, y)
    if len(dr) > 380: break
    if los.random() < (.35 if las else .3): swierk(x, y, z, los.uniform(5, 10))
    else: drzewo(x, y, z, los.uniform(7, 13) if las else los.uniform(5, 8), 24 if d < 14 else 13 if d < 28 else 8)
for x, y, h in ((80.9, -94.8, 15), (85.4, -110.8, 14), (88.6, -112.6, 13), (102, -116, 13), (110, -116, 12), (98, -83, 12), (79.6, -83.2, 9)): drzewo(x, y, g1(x, y), h, 44)
print('drzewa', len(dr), len(Q), flush=True)
# ================= woda, drugi brzeg, Narvil, wieżowce =================
WO = tr.WODA.buffer(3).union(sbox(330, -400, 470, 900)).intersection(sbox(150, -400, 470, 900))
nT = len(TER); ukladaj(WO, 'water', (1, 1, 1), 40, 0)
for e, *_ in TER[nT:]: q('water', [(p[0], p[1], 0) for p in e], (0, 0, 1), uv=[(0, 0)] * 4, dens=0)
zas = OBSZ.buffer(-3); cz = (.05, .055, .05, 0)      # ciemny teren dookoła, poza obszarem ze światłem
for a in range(-500, 330, 30):
    for b in range(-520, 620, 30):
        c = sbox(a, b, a + 30, b + 30)
        if zas.contains(c) or tr.WODA.contains(c): continue
        e = [(a, b), (a + 30, b), (a + 30, b + 30), (a, b + 30)]; h = g([k[0] for k in e], [k[1] for k in e]); q('tower', [k + (float(z) - .6,) for k, z in zip(e, h)], (0, 0, 1), cz, size=(1, 1), uv=[(0, 0)] * 4, dens=0)
brz = (.10, .09, .10, 0)
q('tower', [(470, -400, 0), (470, 900, 0), (482, 900, 1.8), (482, -400, 1.8)], (-1, 0, 1), brz, size=(1, 1), uv=[(0, 0)] * 4, dens=0); q('tower', [(482, -400, 1.8), (482, 900, 1.8), (900, 900, 2.5), (900, -400, 2.5)], (0, 0, 1), brz, size=(1, 1), uv=[(0, 0)] * 4, dens=0)
def narvil():
    """hotel Narvil: skośna siatka na szkle, zaokrąglony koniec, zielony dach, rdzawa ściana pokoi"""
    B = (1, .98, .94, .15); zl = 1.9; los = random.Random(3)
    with ramka(486, 236, zl, -math.pi / 2):       # x wzdłuż frontu, przodem (-y) do molo
        L = 74; hl, hr = 9.4, 5.6; r = 11; n = 9; front = [(-L / 2, 0), (L / 2, 0)] + [(L / 2 + r * math.sin(math.pi * k / n), r - r * math.cos(math.pi * k / n)) for k in range(1, n + 1)]; dl = [0]
        for a, b in zip(front, front[1:]): dl.append(dl[-1] + math.dist(a, b))
        def pf(d, o=0):
            k = min(max(np.searchsorted(dl, d) - 1, 0), len(front) - 2); a, b = front[k], front[k + 1]; t = (d - dl[k]) / (dl[k + 1] - dl[k]); nn = ((b[1] - a[1]) / math.dist(a, b), -(b[0] - a[0]) / math.dist(a, b)); return (a[0] + (b[0] - a[0]) * t + nn[0] * o, a[1] + (b[1] - a[1]) * t + nn[1] * o), nn
        hh = lambda d: hl + (hr - hl) * min(1, d / L); st = [L * k / 14 for k in range(15)] + dl[2:]
        for a, b in zip(st, st[1:]):
            (p, nn), (p2, _) = pf(a + .01), pf(b - .01); w = R.uniform(.5, 1.1); q('glow', [p + (.3,), p2 + (.3,), p2 + (hh(b) - .8,), p + (hh(a) - .8,)], nn + (0,), (1, .66 + .1 * w, .36, .085 * w), dens=0)
            (o1, _), (o2, _) = pf(a + .01, .3), pf(b - .01, .3); q('glow', [o1 + (hh(a) - .9,), o2 + (hh(b) - .9,), o2 + (hh(b),), o1 + (hh(a),)], nn + (0,), B, dens=0); q('glow', [o1 + (-.2,), o2 + (-.2,), o2 + (.35,), o1 + (.35,)], nn + (0,), B, dens=0)
            q('tower', [p + (hh(a),), p2 + (hh(b),), p2 + (hh(b) + 2.6 * b / L,), p + (hh(a) + 2.6 * a / L,)], nn + (0,), (.16, .30, .10, 0), size=(1, 1), dens=0)
        d = 0
        while d < dl[-1] - 3:
            for _ in (0, 1): e = min(max(d + los.choice((-1, 1)) * los.uniform(1.2, 5.5), .2), dl[-1] - .2); nk = 3 if max(d, e) > L else 1; [tube('glow', [pf(d + (e - d) * k / nk, .3)[0] + (.3 + (hh(d) - 1.1) * k / nk,), pf(d + (e - d) * (k + 1) / nk, .3)[0] + (.3 + (hh(d) - 1.1) * (k + 1) / nk,)], .2, B, 4, 0) for k in range(nk)]
            d += los.uniform(1.7, 2.9)
        (p, nn) = pf(.01); q('tower', [(-L / 2, 26, 0), (-L / 2, 0, 0), (-L / 2, 0, hl), (-L / 2, 26, hl)], (-1, 0, 0), (.5, .5, .5, 0), size=(1, 1), dens=0)
        # daszek wejścia i rdzawe skrzydło hotelowe
        for k in range(8): a, b = math.pi * k / 8, math.pi * (k + 1) / 8; q('glow', [(-L / 2 - 9 - 5 * math.sin(a), 3 - 5 * math.cos(a), 4.2), (-L / 2 - 9 - 5 * math.sin(b), 3 - 5 * math.cos(b), 4.2), (-L / 2 - 9 - 5 * math.sin(b), 3 - 5 * math.cos(b), 5.6), (-L / 2 - 9 - 5 * math.sin(a), 3 - 5 * math.cos(a), 5.6)], (-math.sin((a + b) / 2), -math.cos((a + b) / 2), 0), B, dens=0)
        q('glow', [(-L / 2 - 9, -2, 4.2), (-L / 2, -2, 4.2), (-L / 2, -2, 5.6), (-L / 2 - 9, -2, 5.6)], (0, -1, 0), B, dens=0); q('glow', [(-L / 2 - 12, 2, .1), (-L / 2, 2, .1), (-L / 2, 2, 4.2), (-L / 2 - 12, 2, 4.2)], (0, -1, 0), (1, .62, .3, .05), dens=0)
        x0, x1 = -L / 2 - 30, L / 2 - 4; q('tower', [(x0, 30, 0), (x1, 24, 0), (x1, 24, 14.5), (x0, 30, 15.5)], (0, -1, 0), (.95, .26, .10, 0), size=(1, 1), dens=0)
        for fl in (0, 1, 2):
            x = x0 + 2
            while x < x1 - 2:
                if los.random() < .75: y = 30 - 6 * (x - x0) / (x1 - x0) - .06; zz = 4.2 + fl * 3.6; q('glow', [(x, y, zz), (x + .8, y, zz), (x + .8, y, zz + 1.9), (x, y, zz + 1.9)], (0, -1, 0), los.choice([(1, .62, .28, .12), (1, .7, .4, .06), (.6, .8, 1, .08), (.2, .2, .3, .01)]), dens=0)
                x += los.choice((1.6, 2.4, 3.4))
        m_ = SIGNS[22]; w = 22; h = w / m_['asp']; u0, v0, u1, v1 = m_['uv']; q('sign', [(-w / 2 - 6, 23, 14.8), (w / 2 - 6, 23, 14.8), (w / 2 - 6, 23, 14.8 + h), (-w / 2 - 6, 23, 14.8 + h)], (0, -1, 0), (1, .1, 0), [(u0, v1), (u1, v1), (u1, v0), (u0, v0)], dens=0)
n0 = len(Q); narvil(); SK = 1.7      # na drugim brzegu, 180 m od molo: powiększony, żeby czytał się jak na zdjęciach
for i in range(n0, len(Q)): k = list(Q[i]); k[1] = [(486 + (p[0] - 486) * SK, 236 + (p[1] - 236) * SK, 1.9 + (p[2] - 1.9) * SK) for p in k[1]]; Q[i] = tuple(k)
def brzeg_las():
    """niski pas lasu i trzcin na drugim brzegu, jak na zdjęciach z plaży"""
    los = random.Random(8); st_ = R.getstate(); R.seed(8)
    for rz, (x0, dy) in enumerate(((492, 6.2), (503, 7.0))):
        for y in np.arange(-260, 640, dy):
            y += los.uniform(-2, 2); x = x0 + los.uniform(-4, 4); h = los.uniform(8, 13.5) * (1 + .22 * math.sin(y / 37)); hotel = 148 < y < 306
            if hotel: x = 548 + rz * 12 + los.uniform(-4, 4); h *= 1.5
            g_ = los.uniform(.7, 1.2); c = tuple(v * g_ for v in los.choice(((.085, .11, .05), (.075, .10, .045), (.11, .12, .045)))); igl = los.random() < .3; tube('tower', [(x, y, 1.5), (x, y, h * .6)], .28, (.05, .045, .05, 0), 4, 0)
            for k in range(6): t = k / 5; a = los.uniform(0, 6.28); w = (1.6 * (1 - t) + .15) if igl else 1.9 * math.sin(math.pi * (.18 + .7 * t)); kepa((x - .4 + w * .8 * math.cos(a), y + w * math.sin(a), h * (.3 + .62 * t)), h * (.17 if igl else .235), (-1, 0, .25), c, 2 if igl else 0, (-.8, 0, .6), (0, 0, 1) if igl else None)
    for y in np.arange(-200, 560, 2.6):      # trzciny przy wodzie
        if not 160 < y < 300: kepa((481 + los.uniform(-1, 1.5), y, 2.2), los.uniform(1.1, 1.7), (-1, 0, .1), (.17, .13, .06), 2, (-.7, 0, .7), (0, 0, 1))
    R.setstate(st_)
brzeg_las()
miasto(q, SIGNS)
ZEBRY = [SB - 12, SB + 8, SB - 105, 78, SN - 22]
ILE = {m: sum(k[0] == m for k in Q) for m in MATS}; print('quady', len(Q), 'światła', len(LIGHTS), ILE, flush=True)
exec(open(Path(__file__).parent / 'wypal.py').read())
