# Cicha Zatoka: tawerna i przystań pod mostem na Narwi, droga z Pogodnej ulicą Pułtuską przez rondo. Bryły z obrysów mapy, wygląd ze zdjęć: pomarańczowe dachy, pomosty z rzędami motorówek.
XG, YG = (-260, 300), (308, 2172)
SP5 = Point(84, 2000); TRASA = LineString([(-203, 1424), (-198, 1576), (-193, 1628), (-190, 1711), (-185, 1879), (-180, 1933), (-171, 1951), (-158, 1968), (-143, 1984), (-115, 2002), (-73, 2017), (-10, 2034), (57, 2050), (62, 2038), (62, 1988), (56, 1965), (55, 1930)])
MOST = LineString([(20, 2041), (57, 2050), (110, 2064), (180, 2082), (260, 2102), (380, 2131), (470, 2153)]); DWOR = Polygon([(36, 1922), (98, 1908), (98, 2000), (112, 2012), (190, 2000), (192, 2038), (130, 2041), (122, 2038), (52, 2040), (52, 2004), (28, 2002), (28, 1984), (36, 1980)])
h_dwor = lambda x, y: np.interp(x, [55, 90, 98.5], [3.0, 1.75, 1.25]); most_z = lambda x, y: np.interp(x, [-10, 57, 120, 180, 262, 500], [4.2, 3.7, 5.4, 7.4, 9.0, 9.0])
def SZWY(X, Y, z, w):      # styk z miastem na y = 308 i z Pogodną na y = 1424
    m = miasto_z(X, _i['ny'] - 1); k = gladko((390 - Y) / 82) * np.where((X < _i['x']) | (X > 330), 0, 1); z = z * (1 - k) + m * k; k = gladko((1500 - Y) / 60) * np.where(w | (X > -90), 0, 1); return z * (1 - k) + (dem(X, Y) + .035) * k
RND = Point(-190, 1953)
PLASKO += [(DWOR.buffer(1), h_dwor, 9), (RND.buffer(24), 7.2, 16), (MOST.buffer(6.4, cap_style='flat'), most_z, 7), (LineString([(57, 2050), (62, 2038)]).buffer(5), lambda x, y: np.interp(y, [2038, 2050], [3.0, 3.7]), 5)]
def ZNAKI():
    im, d = _im(440, 90, (52, 28, 16)); _txt(d, 440, 16, 'CICHA ZATOKA', 46, (255, 214, 120)); _wstaw('zatoka', im); im, d = _im(300, 70, (24, 60, 96)); _txt(d, 300, 12, 'PRZYSTAŃ', 38); _wstaw('przyst', im)
    im, d = _im(260, 90, (232, 232, 228)); d.rectangle([4, 4, 255, 85], outline=(190, 30, 24), width=6); _txt(d, 260, 24, 'MOST ZAMKNIĘTY', 24, (30, 30, 30)); _wstaw('zamk', im)
# ==== SCENA
from math import sin, cos, pi
los = random.Random(9); BI, GRAF_, DR = (1.4, 1.4, 1.36), (.16, .17, .18), (1.1, .62, .40); MOSTP = MOST.buffer(5.6, cap_style='flat'); HD = unary_union([b.buffer(.1) for b in BUD])
STAW = Polygon([(68, 1942), (74, 1936), (83, 1938), (85.5, 1950), (84, 1966), (79, 1978), (71, 1979), (67, 1966), (66.5, 1952)]).buffer(1.5).buffer(-.6)
KOLO = RND.buffer(17).difference(RND.buffer(9.5)); JEZ = unary_union([dr('residential', 'tertiary', 'unclassified', 'service', 'track', 'primary'), TRASA.buffer(3), KOLO]).difference(unary_union([RZEKA.difference(MOSTP), DWOR, HD, RND.buffer(9.5), MOSTP])); MOSTJ = MOST.buffer(3.8, cap_style='flat'); JEZ = JEZ.difference(MOSTP)
CZERWP = Polygon([(54, 2024), (90, 2024), (90, 2039.4), (54, 2039.8)]).difference(HD); JASNY = Polygon([(48, 1931), (62, 1929), (67, 1966), (66, 1986), (50, 1986)]).difference(unary_union([HD, STAW])); NAB = LineString([(98.6, 1909), (98.6, 1999)]).buffer(2.6).intersection(DWOR); BET = DWOR.intersection(sbox(84, 1988, 200, 2045)).difference(unary_union([HD, CZERWP, NAB])); TRAWA_ = DWOR.difference(unary_union([HD, CZERWP, JASNY, NAB, BET, STAW])); SLIP = Polygon([(93, 1993), (104, 1993), (104, 1999.5), (93, 1999.5)])
CHOD = unary_union([TRASA.intersection(sbox(-260, 1424, -170, 1935)).parallel_offset(5.2, s).buffer(1, cap_style='flat') for s in ('left', 'right')] + [dr('footway', 'cycleway', 'path')]).difference(unary_union([JEZ.buffer(.05), DWOR, HD, RZEKA, MOSTP, KOLO]))
twr = unary_union([JEZ, DWOR, CHOD, MOSTP, RND.buffer(9.5)]); L1, L2 = LAD.intersection(TER).intersection(BLISKO), LAD.difference(BLISKO).difference(sbox(-900, 0, -126, 1424))
ukladaj(JEZ.intersection(BLISKO), 'asphalt', (1.35, 1.35, 1.38), 5, 1.0); ukladaj(JEZ.difference(BLISKO).intersection(TER).difference(sbox(-900, 0, -126, 1424)), 'asphalt', (1.4, 1.38, 1.35), 8, .5); ukladaj(CHOD.intersection(TER).difference(sbox(-900, 0, -126, 1424)), 'paving', (1.25, .74, .62), 5, .6, .1, 0, True)
ukladaj(CZERWP, 'paving', (1.3, .62, .5), 2.5, 1.2, .02, .05); ukladaj(JASNY, 'paving', (1.25, 1.2, 1.1), 2.5, 1.2, .02, .04); ukladaj(BET, 'plaster', (.36, .36, .37), 3, 1.0, .01, .07); ukladaj(NAB, 'plaster', (.85, .84, .80), 2.4, 1.1, .05, .05); ukladaj(TRAWA_, 'grass', (.9, 1.0, .72), 3, .9, .03, .1)
ukladaj(STAW.buffer(.3), 'piach', (.5, .46, .38), 3, .7, -.6); ukladaj(RND.buffer(9.5), 'grass', (.9, 1.05, .7), 3, .8, .15, .08, True); ukladaj(L1.difference(twr), 'grass', ZIE, 6, .7, .03, .1); ukladaj(L2.difference(twr), 'grass', (.62, .68, .50), 18, .3, .02, .12)
ukladaj(RZEKA.intersection(sbox(-100, 300, 480, 2200)).intersection(RZEKA.boundary.buffer(22)).difference(MOSTP.buffer(1)), 'piach', (.7, .64, .52), 9, .3)
exec('def woda' + (TU / 'sektor_narvil.py').read_text().split('def woda')[1].split('WODA_G =')[0]); exec('def krawedzie' + (TU / 'sektor_narvil.py').read_text().split('def krawedzie')[1].split('los = random')[0])
woda(RZEKA.buffer(1.2).intersection(sbox(-100, 900, 470, 2172)).union(RZEKA.buffer(1.2).intersection(sbox(-100, 308, 150, 900))), 0, 60); STZ = float(h_dwor(75, 0)); woda(STAW.buffer(.2), STZ - .22, 12); print('teren', len(Q), flush=True)
# ================= most: płyta na słupach, barierki, zapora =================
Ms = Os(list(MOST.coords)); s0 = Ms.l.project(Point(98, 2061)); s1 = Ms.L - 1
for a, b in zip(np.linspace(s0 - 46, s1, 40), np.linspace(s0 - 46, s1, 40)[1:]):
    P = lambda t, o, z=0: (*Ms.pt(t, o)[:2], g1(*Ms.pt(t, 0)[:2]) + z)
    q('asphalt', [P(a, -3.8), P(b, -3.8), P(b, 3.8), P(a, 3.8)], (0, 0, 1), (1.3, 1.3, 1.34), dens=.8)
    for s in (-1, 1):
        q('paving', [P(a, s * 3.8, .16), P(b, s * 3.8, .16), P(b, s * 5.4, .16), P(a, s * 5.4, .16)], (0, 0, 1), (1, 1, 1), dens=.6); q('plaster', [P(a, s * 3.8, 0), P(b, s * 3.8, 0), P(b, s * 3.8, .16), P(a, s * 3.8, .16)], (0, -s, 0), (.9, .9, .88), dens=.4); q('plaster', [P(a, s * 5.4, -1.5), P(b, s * 5.4, -1.5), P(b, s * 5.4, .22), P(a, s * 5.4, .22)], (0, s, 0), (.8, .8, .78), dens=.4)
        for z in (.55, .85, 1.18): tube('metal', [P(a, s * 5.25, z), P(b, s * 5.25, z)], .035 if z > 1 else .022, (.35, .5, .62), 5, .3)
        for t in np.linspace(a, b, 6)[:-1]: x, y, z = P(t, s * 5.25); box('metal', x - .035, x + .035, y - .035, y + .035, z + .1, z + 1.18, (.35, .5, .62), 'du', dens=.25)
    if a > s0: q('plaster', [P(a, -5.4, -1.5), P(b, -5.4, -1.5), P(b, 5.4, -1.5), P(a, 5.4, -1.5)], (0, 0, -1), (.6, .6, .6), dens=.3)
    pasek(Ms, a + 1, min(b, a + 5), -.06, .06)
for t in np.arange(s0 + 16, s1, 38):
    with ramka(*Ms.pt(t)[:2], 0, Ms.kat(t)): zt = float(most_z(Ms.pt(t)[0], 0)) - 1.5; [tube('plaster', [(0, o, -4), (0, o, zt - .7)], .75, (.72, .72, .70), 12, .4) for o in (-3, 3)]; box('plaster', -.95, .95, -4.6, 4.6, zt - .8, zt, (.75, .75, .73), dens=.4)
for t in np.arange(s0 - 40, s1, 34): x, y, _ = Ms.pt(t, 4.9); lampa(x, y, Ms.kat(t) - pi / 2, 8.5, (1, .74, .45), 4200, 1.6)
tz = Ms.l.project(Point(432, 2144))
with ramka(*Ms.pt(tz)[:2], float(most_z(430, 0)), Ms.kat(tz)):      # koniec mapy: most zamknięty
    for o in np.arange(-4.6, 5, 1.55): box('plaster', -.28, .28, o - .7, o + .7, 0, .95, (1.6, .25, .12) if round(o * 2) % 2 else (1.6, 1.6, 1.55), 'd', dens=.5)
    obraz('zamk', [(-.3, 1.3, 1.1), (-.3, -1.3, 1.1), (-.3, -1.3, 2.0), (-.3, 1.3, 2.0)], (-1, 0, 0)); [tube('metal', [(-.25, o, 0), (-.25, o, 2.0)], .03, (.4, .4, .4), 5, .3) for o in (-1.2, 1.2)]
    for o in (-3, 3): tube('glow', [(-.1, o, .95), (-.1, o, 1.05), (-.1, o, 1.18)], [.09, .11, .04], (1, .35, .05, 1.6), 8, 0); light((-.8, o, 1.2), None, .15, .15, (1, .4, .08), 90)
print('most', len(Q), flush=True)
# ================= tawerna i sąsiednie domy =================
CZERD = (1.55, 1.15, .62); KOPR = (1.4, 1.0, .55); OKN = (.30, .15, .08); klocki.RAMA[0] = OKN
def kopertowy(c, z, h, col, o=.6):
    """dach czterospadowy nad prostokątem c (naroża przeciwnie do zegara)"""
    L, B = math.dist(c[0], c[1]), math.dist(c[1], c[2])
    if L < B: c = c[1:] + c[:1]; L, B = B, L
    u = ((c[1][0] - c[0][0]) / L, (c[1][1] - c[0][1]) / L); v = ((c[2][0] - c[1][0]) / B, (c[2][1] - c[1][1]) / B); P = lambda a, b, zz: (c[0][0] + u[0] * a + v[0] * b, c[0][1] + u[1] * a + v[1] * b, zz); k = h / (B / 2); zo = z - o * k; m = B / 2; A_, B_, C_, D_ = P(-o, -o, zo), P(L + o, -o, zo), P(L + o, B + o, zo), P(-o, B + o, zo); r0, r1 = P(m, m, z + h), P(L - m, m, z + h)
    polac(A_, B_, r1, r0, col); polac(C_, D_, r0, r1, col); polac(B_, C_, r1, r1, col); polac(D_, A_, r0, r0, col)
    for a, b in ((A_, B_), (B_, C_), (C_, D_), (D_, A_)): q('metal', [a, b, (*b[:2], b[2] - .2), (*a[:2], a[2] - .2)], (b[1] - a[1], a[0] - b[0], 0), (.22, .12, .08), dens=.3)
    q('plaster', [P(-o, -o, zo - .12), P(L + o, -o, zo - .12), P(L + o, B + o, zo - .12), P(-o, B + o, zo - .12)], (0, 0, -1), (.7, .5, .36), dens=.3); tube('roof', [r0, r1], .12, tuple(1.3 * v_ for v_ in col[:3]), 6, .3)
def dom_k(i, fl, h, mat='plaster', tint=(1.3, 1.12, .82), col=CZERD, sw=.7, sklep=()):
    b = BUD[NR[i]]; c = prostokat(b, (98, b.centroid.y)); z = g1(b.centroid.x, b.centroid.y) + .12; H = 3.0; DOMY_ZR.add(i)
    for k in range(4):
        a, e = c[k], c[(k + 1) % 4]; w = math.dist(a, e)
        with na_krawedzi(a, e, z):
            cokol(w, mat, tint, 1.4)
            for f in range(fl): okna(w, f * H, (f + 1) * H, mat, tint, b=2.7, lo=.75, hi=2.45, swieci=sw, detale=False, balkon=.2 if f else -.3)
            box('brick', SW - .06, SW, 0, w, -.6, .55, (1, .9, .85), 'r', dens=.4)
    kopertowy(c, z + fl * H + .05, h, col); return c, z
c, z = dom_k(1852, 2, 3.6, sw=.85)      # tawerna
with na_krawedzi(c[0], c[1], z):
    w = math.dist(c[0], c[1]); box('deck', SW - 4.6, SW - .02, -.8, w + .8, -.5, .14, DR, 'd', dens=.8); polac((SW - 4.8, -1, 2.75), (SW - 4.8, w + 1, 2.75), (SW, w + 1, 3.35), (SW, -1, 3.35), KOPR + (1,)); q('deck', [(SW - 4.8, -1, 2.68), (SW - 4.8, w + 1, 2.68), (SW, w + 1, 3.28), (SW, -1, 3.28)], (0, 0, -1), (1.0, .55, .34), dens=.5)
    for y in np.linspace(-.7, w + .7, 7): box('deck', SW - 4.6, SW - 4.44, y - .08, y + .08, .1, 2.75, DR, 'du', dens=.5)
    for y in np.arange(.6, w, 2.6):
        light((SW - 2.6, y + .6, 2.5), None, .15, .15, (1, .66, .34), 150); tube('glow', [(SW - 2.6, y + .6, 2.55), (SW - 2.6, y + .6, 2.47), (SW - 2.6, y + .6, 2.38)], [.05, .09, .03], (1, .7, .4, 1.5), 8, 0); box('deck', SW - 3.3, SW - 2.0, y, y + .8, .82, .88, DR, dens=.6); [box('deck', SW - 3.3, SW - 2.0, y + d_ - .14, y + d_ + .14, .50, .55, DR, dens=.5) for d_ in (-.42, 1.22)]; box('deck', SW - 2.75, SW - 2.55, y + .3, y + .5, .12, .82, OKN, 'du', dens=.4); [box('deck', x - .05, x + .05, y + d_ - .1, y + d_ + .1, .12, .5, OKN, 'du', dens=.3) for x in (SW - 3.1, SW - 2.2) for d_ in (-.42, 1.22)]
    for a, b in zip(np.linspace(-.6, w + .6, 15), np.linspace(-.6, w + .6, 15)[1:]): kabel((SW - 4.7, a, 2.6), (SW - 4.7, b, 2.6), .14, .008, 4); tube('glow', [(SW - 4.7, (a + b) / 2, 2.48), (SW - 4.7, (a + b) / 2, 2.40), (SW - 4.7, (a + b) / 2, 2.36)], [.02, .045, .01], (1, .74, .4, 1.4), 6, 0)
    obraz('zatoka', [(SW - 4.86, w * .78, 2.9), (SW - 4.86, w * .22, 2.9), (SW - 4.86, w * .22, 3.7), (SW - 4.86, w * .78, 3.7)], (-1, 0, 0), 'obraz'); light((SW - 5.6, w / 2, 3.0), None, .2, .2, (1, .75, .45), 160)
kn = max(range(4), key=lambda k: (c[k][1] + c[(k + 1) % 4][1])); w = math.dist(c[kn], c[(kn + 1) % 4])
with na_krawedzi(c[kn], c[(kn + 1) % 4], z):      # szyld od strony podwórza
    box('deck', SW - .16, SW - .02, w / 2 - 3.3, w / 2 + 3.3, 2.62, 3.98, OKN, 'r', dens=.6); obraz('zatoka', [(SW - .17, w / 2 + 3.15, 2.7), (SW - .17, w / 2 - 3.15, 2.7), (SW - .17, w / 2 - 3.15, 3.9), (SW - .17, w / 2 + 3.15, 3.9)], (-1, 0, 0), 'obraz')
    for y in (w / 2 - 2, w / 2, w / 2 + 2): light((SW - .8, y, 4.2), (.5, 0, -1), .15, .15, (1, .75, .45), 90)
dom_k(1849, 1, 3.4); dom_k(1847, 1, 3.0); b_ = BUD[NR[1850]]; dom_k(1850, 1, 1.4)
for i, col, dk, h in ((1835, (.30, .48, .72), (.62, .64, .66, 1), 5.2), (1834, (.34, .50, .70), (.60, .62, .64, 1), 4.8)):      # hale: niebieskie ściany z blachy, blaszany dach
    b = BUD[NR[i]]; c = prostokat(b, (b.centroid.x, 1990)); DOMY_ZR.add(i); z = min(g1(*p) for p in c)
    for k in range(4):
        a, e = c[k], c[(k + 1) % 4]; w = math.dist(a, e)
        with na_krawedzi(a, e, z):
            sciana(w, h, 'metal', col); [box('metal', SW - .04, SW, u - .03, u + .03, 0, h, tuple(.82 * v for v in col), 'rud', dens=.2) for u in np.arange(.6, w, 1.2)]
            if k == 0:
                for u in np.arange(6, w - 4, 12): box('metal', SW - .1, SW, u - 2, u + 2, 0, 3.8, (.8, .82, .84), 'r', dens=.5); light((SW - .9, u, 4.5), (-.3, 0, -1), .3, .2, (1, .86, .62), 420); box('metal', SW - .7, SW, u - .1, u + .1, 4.45, 4.55, (.2, .2, .2), dens=.3); q('glow', [(SW - .7, u - .2, 4.43), (SW - .3, u - .2, 4.43), (SW - .3, u + .2, 4.43), (SW - .7, u + .2, 4.43)], (0, 0, -1), (1, .88, .66, 1.6), dens=0)
    W, D_ = math.dist(c[0], c[1]), math.dist(c[1], c[2])
    with na_krawedzi(c[0], c[1], z): dach(W, D_, h, 1.6, 'metal', col, dk, True, .4, .3, 0)
print('tawerna', len(Q), flush=True)
KIO = max((k for k, b in enumerate(BUD) if b.distance(Point(110, 2007)) < 6), key=lambda k: BUD[k].area, default=None)
if KIO is not None:      # biały kiosk przystani
    c = prostokat(BUD[KIO], (100, 2000)); z = g1(110, 2006); DOMY_ZR.add(D['bud'][KIO]['i'])
    for k in range(4):
        a, e = c[k], c[(k + 1) % 4]; w = math.dist(a, e)
        with na_krawedzi(a, e, z): sciana(w, 3.0, 'plaster', BI); (box('metal', SW - .05, SW, w * .2, w * .8, 1.0, 2.3, (1.0, .86, .55), 'r', dens=.5), light((SW - .4, w / 2, 1.8), (-1, 0, -.2), w * .5, 1, (1, .8, .5), 160), obraz('przyst', [(SW - .06, w * .8, 2.4), (SW - .06, w * .2, 2.4), (SW - .06, w * .2, 2.95), (SW - .06, w * .8, 2.95)], (-1, 0, 0), 'obraz')) if k < 2 else None
    with na_krawedzi(c[0], c[1], z): box('plaster', SW - .5, SW + math.dist(c[1], c[2]) + .5, -.5, math.dist(c[0], c[1]) + .5, 3.0, 3.25, BI, dens=.4)
# ================= pomosty i łodzie =================
POM = [([(99.6, 1964), (128.7, 1968.1), (127.5, 1977.1)], 2.2), ([(100, 1943.6), (130.2, 1941.9)], 2.2), ([(99.6, 1912.7), (129.2, 1908.8)], 2.2), ([(98.1, 1981.6), (111.6, 1983.1)], 1.8), ([(97, 1989.7), (112.1, 1991.1)], 1.8)]; POMP = unary_union([LineString(p).buffer(w / 2, cap_style='flat', join_style='mitre') for p, w in POM]); ZP = .55
for p, w in POM:
    for a, b in zip(p, p[1:]):
        L = math.dist(a, b)
        with ramka(*a, 0, math.atan2(b[1] - a[1], b[0] - a[0])):
            for k in range(int(L / .16)): u = k * .16; g_ = los.uniform(.82, 1.15); q('deck', [(u, -w / 2, ZP), (u + .15, -w / 2, ZP), (u + .15, w / 2, ZP), (u, w / 2, ZP)], (0, 0, 1), tuple(g_ * v for v in (.95, .72, .52)), uv=[(-w / 4, u / 2), (-w / 4, u / 2 + .07), (w / 4, u / 2 + .07), (w / 4, u / 2)], dens=.5)
            for s in (-1, 1): q('deck', [(0, s * w / 2, ZP - .25), (L, s * w / 2, ZP - .25), (L, s * w / 2, ZP), (0, s * w / 2, ZP)], (0, s, 0), (.6, .42, .3), dens=.4)
            for u in np.arange(1.5, L, 3.6): [tube('metal', [(u, s * (w / 2 + .1), -2.5), (u, s * (w / 2 + .1), ZP + .75)], .085, (.62, .64, .66), 8, .3) for s in (-1, 1)]
            for u in np.arange(3, L, 9): box('metal', u - .08, u + .08, w / 2 - .25, w / 2 - .09, ZP, ZP + .95, (.75, .78, .8), 'd', dens=.4); tube('glow', [(u, w / 2 - .17, ZP + .95), (u, w / 2 - .17, ZP + 1.05), (u, w / 2 - .17, ZP + 1.1)], [.07, .07, .02], (1, .82, .55, 1.4), 8, 0); light((u, 0, ZP + 1.3), None, .15, .15, (1, .8, .52), 260)
KOLL = [(.75, .76, .78), (.03, .08, .22), (.42, .03, .03), (.70, .71, .70), (.05, .16, .30), (.06, .06, .07)]; PLAN = [(.03, .07, .22), (.05, .12, .30), (.10, .11, .13), (.24, .03, .04)]
@zaslona
def kadl(x, y, a):
    with ramka(x, y, .02, a): box('plaster', -2.7, 2.6, -1.0, 1.0, .1, .95, (.8, .8, .8), dens=.3)
def lodz(x, y, a, t=None, c=None): t = t or los.choice(['lodka', 'lodkap', 'lodkap']); OBI.append(dict(t=t, p=[round(x, 3), round(y, 3), .02], a=round(a, 4), c=[round(v, 4) for v in (c or los.choice(PLAN if t == 'lodkap' else KOLL))])); kadl(x, y, a)
wol = lambda x, y, r=1.5: RZEKA.contains(Point(x, y)) and RZEKA.boundary.distance(Point(x, y)) > r
for p, w in POM[:3]:      # dziobem do pomostu, po obu stronach
    a, b = p[0], p[1]; L = math.dist(a, b); k = math.atan2(b[1] - a[1], b[0] - a[0])
    for u in np.arange(5, L - .5, 3.05):
        for s in (-1, 1):
            if los.random() < .84: o = s * (w / 2 + 3.4); x, y = a[0] + u * cos(k) - o * sin(k), a[1] + u * sin(k) + o * cos(k); lodz(x, y, k - s * pi / 2 + los.uniform(-.06, .06)) if wol(x, y, 1) else None
for y in np.arange(1917, 1980, 3.3):      # rząd przy nabrzeżu
    if POMP.distance(Point(103.6, y)) > 3.6 and los.random() < .8 and all(math.dist((103.8, y), o['p'][:2]) > 4.2 for o in OBI): lodz(103.8, y, pi + los.uniform(-.05, .05))
for x, y in ((118, 1986.5), (150, 2001.5), (165, 2002), (178, 2001)): lodz(x, y, los.choice([0, pi]) + los.uniform(-.1, .1), 'zagl' if x > 160 else None)
BOOM = [(229.8, 2037.7), (229.2, 1997.5), (190.1, 1998.5)]      # żółty falochron
for a, b in zip(BOOM, BOOM[1:]):
    n = int(math.dist(a, b) / 1.5)
    for k in range(n): t0, t1 = k / n + .004, (k + 1) / n - .006; P = lambda t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, .08); tube('plaster', [P(t0), P(t0 + .004), P(t1 - .004), P(t1)], [.05, .27, .27, .05], (1.8, 1.25, .08), 8, .4)
q('plaster', [(93, 1993, g1(93, 1996) + .03), (104, 1993, -.6), (104, 1999.5, -.6), (93, 1999.5, g1(93, 1996) + .03)], (0, 0, 1), (.7, .7, .68), dens=.7)      # pochylnia
nb = [(100.9, y) for y in np.arange(1909, 1992, 2)]
for a, b in zip(nb, nb[1:]): z = g1(*a) + .05; q('plaster', [(*a, -1.5), (*b, -1.5), (*b, z), (*a, z)], (1, 0, 0), (.62, .62, .6), dens=.5); box('plaster', 100.5, 101.0, a[1], b[1], z - .1, z + .12, (.9, .9, .87), 'd', dens=.5)
for y in np.arange(1911, 1992, 7): slupek_z = g1(100.2, y) + .05; tube('metal', [(100.2, y, slupek_z), (100.2, y, slupek_z + .3), (100.2, y, slupek_z + .32), (100.2, y, slupek_z + .42)], [.1, .1, .17, .15], (.04, .04, .045), 9, .3)
print('przystań', len(Q), flush=True)
# ================= staw z liliami, ogród, lampy, auta =================
for p in STAW.exterior.segmentize(.9).coords:
    for _ in range(3): X, Y = p[0] + los.uniform(-.5, .5), p[1] + los.uniform(-.5, .5); s = los.uniform(.1, .28); tube('plaster', [(X, Y, STZ - .4), (X, Y, STZ - .12 + s * .4), (X, Y, STZ - .06 + s)], [s, s * .88, s * .45], (lambda j: (j, j * .97, j * .9))(los.uniform(.35, .7)), 7, .4)
for k in range(260):
    x, y = los.uniform(66, 86), los.uniform(1935, 1981)
    if not STAW.buffer(-.7).contains(Point(x, y)) or sin(x * .6) + cos(y * .45) < 0: continue
    r = los.uniform(.13, .27); a0 = los.uniform(0, 6.28); pk = [(x + r * cos(a0 + t), y + r * sin(a0 + t), STZ - .20) for t in np.linspace(.2, 6.08, 9)]; [q('grass', [(x, y, STZ - .20), pk[j], pk[j + 1], (x, y, STZ - .20)], (0, 0, 1), (.42, .72, .22), dens=.3) for j in range(8)]
    if k % 5 == 0: tube('plaster', [(x, y, STZ - .19), (x, y, STZ - .10), (x, y, STZ - .05)], [.03, .09, .01], (1.9, 1.2, 1.4), 6, .3)
def latb(x, y, moc=1100, h=3.6):      # ogrodowa latarnia z kloszem
    z = g1(x, y); tube('metal', [(x, y, z - .2), (x, y, z + .5), (x, y, z + .55), (x, y, z + h)], [.09, .09, .05, .04], (.04, .05, .05), 8, .4); tube('glow', [(x, y, z + h), (x, y, z + h + .08), (x, y, z + h + .28), (x, y, z + h + .44)], [.05, .17, .19, .03], (1, .78, .5, 1.3), 10, 0); light((x, y, z + h + .6), None, .2, .2, (1, .76, .48), moc)
for p in ((64.5, 1945), (64.5, 1962), (66, 1984), (87.5, 1945), (88, 1962), (88, 1978), (95.2, 1920), (95.2, 1936), (95.2, 1953), (95.2, 1970), (95.2, 1986), (92, 2006), (92, 2020), (70, 2027), (86, 2036), (58, 2027), (124, 2016), (146, 2012), (170, 2008), (128, 2034), (52, 1944), (52, 1966)): latb(*p) if not HD.buffer(.6).contains(Point(p)) else None
T_ = Os(list(TRASA.coords)); t = 20; sr = T_.l.project(Point(-180, 1925)); sm = T_.l.project(Point(-130, 1993))
while t < sr: x, y, _ = T_.pt(t, 6.6); lampa(x, y, T_.kat(t) - pi / 2, 8, (1, .72, .42), 3900, 1.5); t += 42
for a in np.arange(.4, 6.3, 1.57): lampa(-190 + 19.5 * cos(a), 1953 + 19.5 * sin(a), a + pi, 8.5, (1, .78, .5), 4600, 1.6)
for t in np.arange(sm, T_.l.project(Point(40, 2046)), 36): x, y, _ = T_.pt(t, 7.2); lampa(x, y, T_.kat(t) - pi / 2, 8, (1, .72, .42), 3900, 1.5)
for y in np.arange(1934, 1964, 2.9):
    if los.random() < .62: zaparkuj(52 + (y - 1934) * .13, y, .1 + pi * (los.random() < .5))
for x in (57, 60.2, 72, 75, 84): zaparkuj(x, 2028.5, pi / 2)
for k in range(9): x, y = 136 + k * 5.6, 2026 + 4 * (k % 2); lodz_l = dict(t='lodkap' if k % 3 else 'lodka', p=[x, y, g1(x, y) + .55], a=round(1.4 + .1 * (k % 3), 3), c=list(los.choice(PLAN))); (box('deck', x - .15, x + .15, y - .9, y + .9, g1(x, y), g1(x, y) + .45, DR, 'd', dens=.4), box('metal', x - .9, x + .9, y - 1.4, y - 1.2, g1(x, y), g1(x, y) + .5, (.3, .3, .32), 'd', dens=.4))
for p, a in (((95, 1927), 0), ((95, 1945), 0), ((95, 1962), 0), ((88.5, 1955), pi), ((88.5, 1970), pi)): lawka(*p, g1(*p) + .04, a)
for x, y in ((63.5, 1939), (63.2, 1952), (64, 1972), (89.5, 1935), (90, 1950), (90.5, 1984), (44, 2010), (46, 2030), (50, 2003)): (tuja(x, y, los.uniform(3.2, 5), .6) if los.random() < .5 else drzewo(x, y, g1(x, y), los.uniform(5, 8), 22)) if not HD.buffer(1).contains(Point(x, y)) else None
for t in np.linspace(0, 2 * pi, 40): krzak(-190 + 7.6 * cos(t), 1953 + 7.6 * sin(t), .5, .6, [(.24, .05, .10), (.10, .13, .05), (.30, .16, .04)], 8)
for k in range(5): drzewo(-190 + 3.4 * cos(k * 1.26), 1953 + 3.4 * sin(k * 1.26), g1(-190, 1953), los.uniform(5, 7), 20)
siatka((52, 2042.5), (57.6, 2041.6)); siatka((66.5, 2041), (92, 2041.8)); siatka((92, 2041.8), (122, 2042.6))
print('ogród', len(Q), flush=True)
for i, k in NR.items():
    if i in DOMY_ZR or BUD[k].area < 14 or (BUD[k].centroid.x < -126 and BUD[k].centroid.y < 1424): continue
    dom_z_obrysu(i) if BUD[k].area < 900 else dom_z_obrysu(i, 'plaster', BIA, (.35, .35, .36, 1), 2)
print('domy', len(Q), flush=True)
zaj = unary_union([JEZ, DWOR, CHOD, HD, RZEKA, MOSTP, KOLO]).buffer(1.8); zp = shapely.prepared.prep(zaj); N_ = 0; exec('def daleki' + (TU / 'sektor_narvil.py').read_text().split('def daleki')[1].split("for p in D['las']")[0])
for p in D['las']:
    P_ = Polygon(p).buffer(0).intersection(TER.buffer(30)).difference(RZEKA).difference(sbox(-900, 0, -122, 1424))
    if P_.is_empty: continue
    for _ in range(int((P_.bounds[2] - P_.bounds[0]) * (P_.bounds[3] - P_.bounds[1]) / 80)):
        x, y = los.uniform(P_.bounds[0], P_.bounds[2]), los.uniform(P_.bounds[1], P_.bounds[3]); q_ = Point(x, y)
        if not P_.contains(q_) or zp.contains(q_): continue
        d = min(TRASA.distance(q_), SP5.distance(q_) * .7); N_ += 1; drzewo(x, y, g1(x, y), los.uniform(7, 13), 18) if d < 26 else daleki(x, y, los.uniform(9, 17), los.random() < .3)
br_ = RZEKA.boundary
for s in np.arange(0, br_.length, 9):      # wierzby, olchy i trzciny wzdłuż brzegu między miastem a zatoką
    p = br_.interpolate(s + los.uniform(-3, 3)); x, y = p.x + los.uniform(-14, -4), p.y + los.uniform(-3, 3)
    if not (320 < y < 1900) or p.x > 300 or zp.contains(Point(x, y)) or not TER.contains(Point(x, y)): continue
    if los.random() < .5: daleki(x, y, los.uniform(6, 12), False); N_ += 1
    for _ in range(5):
        X, Y = p.x + los.uniform(-1.6, 1.2), p.y + los.uniform(-4, 4); a = los.uniform(0, 6.28); kepa((X, Y, max(0, g1(X, Y)) + .55), los.uniform(.6, .9), (cos(a), sin(a), .2), (.14, .16, .07), 'zw', (0, 0, 1), (0, 0, 1), .25)
print('drzewa', N_, len(Q), flush=True)
# ================= dane dla gry =================
WODA = RZEKA.difference(MOSTP).difference(POMP.buffer(.1)); OBSZ = unary_union([LAD, MOSTP, POMP]).intersection(TER.buffer(-.5).union(sbox(290, 2060, 432, 2172))).intersection(sbox(XG[0] + 4, YG[0] - 1, 500, YG[1] - 4)).difference(Ms.l.interpolate(tz).buffer(.1))
NAWY = [(CHOD, 2), (POMP, 4), (MOSTP, 1), (JEZ, 1), (CZERWP, 2), (JASNY, 2), (BET, 2), (NAB, 2), (STAW, 6)]; KOR_ = PODJ = Polygon(); CZYSTE = unary_union([TRASA.buffer(2.6), MOSTJ, POMP])
SO = [6 + (sr - 10) * k / 7 for k in range(8)] + list(np.linspace(sr + 6, TRASA.length - 6, 14)); SZER = lambda s: 14; NAB_ = 1.25
MAPA = [XG[0], YG[0], XG[1], YG[1]]; META = dict(miejsce=['Cicha Zatoka', [61, 2034, round(math.radians(178), 3)]]); NAPISY = [('Cicha Zatoka', 66, 2004, 0, 12), ('Pułtuska', -212, 1680, 90, 12), ('Rondo', -190, 1953, 0, 10), ('Most', 210, 2106, 14, 12), ('Narew', 200, 1880, 60, 18), ('Narew', 250, 900, 80, 18)]
