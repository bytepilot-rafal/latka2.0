# Lądowisko na polu kukurydzy przy Pogodnej 5: trawiasty pas 01/19 (430 m), rękaw, miejsce postoju Cessny z kotwami, blaszany hangarek i droga Pogodna przez pole. Nakładka na sektor pogodna i pole na północ od niego.
XG, YG = (-640, -346), (1300, 1770)
SP5 = Point(-384, 1322); TRASA = LineString([(-376, 1302), (-374, 1330), (-366, 1400), (-364, 1500), (-361, 1620), (-359, 1748), (-364, 1700), (-368, 1560), (-380, 1420), (-392, 1330)])
SZWY = lambda X, Y, z, w: dem(X, Y) + .035
PROGA, PROGB = (-367., 1311.), (-358.5, 1741.)      # oś pasa: próg południowy i północny
PASL = math.dist(PROGA, PROGB); PASU = ((PROGB[0] - PROGA[0]) / PASL, (PROGB[1] - PROGA[1]) / PASL); naP = lambda t, o: (PROGA[0] + PASU[0] * t + PASU[1] * o, PROGA[1] + PASU[1] * t - PASU[0] * o)      # t wzdłuż pasa, o w prawo
POSTOJ = sbox(-397, 1301, -376, 1334); _hz = float(dem(np.array([-389.]), np.array([1347.]))[0]) + .10; HANG = sbox(-396, 1340.5, -382, 1353.5); PLASKO += [(HANG.buffer(1), _hz, 6)]
def ZNAKI():
    im, d = _im(560, 150, (236, 238, 238)); d.rectangle([5, 5, 554, 144], outline=(20, 60, 120), width=6); _txt(d, 560, 22, 'LĄDOWISKO', 62, (20, 60, 120)); _txt(d, 560, 98, 'pas trawiasty 01 / 19', 28, (40, 40, 44)); _wstaw('ladowisko', im)
    im, d = _im(300, 240, (250, 206, 20)); d.rectangle([5, 5, 294, 234], outline=(20, 20, 20), width=6); _txt(d, 300, 26, 'UWAGA', 48, (20, 20, 20)); _txt(d, 300, 92, 'SAMOLOTY', 42, (20, 20, 20)); _txt(d, 300, 160, 'ZAKAZ WSTĘPU', 27, (20, 20, 20)); _txt(d, 300, 192, 'NA PAS', 27, (20, 20, 20)); _wstaw('samoloty', im)
    for n in ('01', '19'): im, d = _im(170, 170, (22, 24, 26)); _txt(d, 170, 22, n, 110, (246, 246, 240)); _wstaw('pas' + n, im)
# ==== SCENA
exec((TU / 'wschod_wspolne.py').read_text()); los = random.Random(41); BIEL = (1.35, 1.35, 1.3); POMA = (1.5, .42, .04)
JEZ = unary_union([l.buffer(2.3) for l in droga_('Pogodna', 'Romualda Traugutta')]).intersection(TER.buffer(4)); PAS_ = Polygon([naP(-9, -12), naP(PASL + 9, -12), naP(PASL + 9, 12), naP(-9, 12)]); POB = Polygon([naP(-11, -17), naP(PASL + 14, -17), naP(PASL + 14, 17), naP(-11, 17)])
WOLNE = unary_union([POB, POSTOJ.buffer(2.5), sbox(-401, 1300, -368, 1358)]).intersection(TER); POLE = Polygon([(-684, 1375), (-585, 1339), (-480, 1306), (-471, 1300), (-340, 1300), (-340, 1754), (-424, 1757), (-640, 1757), (-690, 1757)]).intersection(TER); KUK = POLE.difference(unary_union([WOLNE.buffer(.6), JEZ.buffer(2.2)])); KUK = max(getattr(KUK, 'geoms', [KUK]), key=lambda p: p.area)
KOL, PGR = nawierzchnie(JEZ, Polygon(), [LineString([(-389, 1301), (-388, 1322), (-388.6, 1340)])]); PLY = [sbox(-387.6 + i * 1.04, 1309 + j * 1.04, -386.6 + i * 1.04, 1310 + j * 1.04) for i in range(5) for j in range(8)]; PL = unary_union(PLY)
ukladaj(HANG.buffer(1.2, join_style='mitre'), 'paving', (.95, .95, .93), 3, .8, .0, .05); PGR = PGR.difference(HANG.buffer(1.2))
for p in PLY: x0, y0, x1, y1 = p.bounds; z = G(x0, y0) + .055; box('paving', x0, x1, y0, y1, z - .15, z + los.uniform(-.008, .008), tuple(v * los.uniform(.88, 1.08) for v in BETON), 'd', dens=.8)
ZAJ = unary_union([JEZ, PGR, PL, HANG.buffer(1.2)])
for t in np.arange(-9, PASL + 9, 9.):      # pas koszony na przemian: jaśniejsze i ciemniejsze pokosy wzdłuż osi
    for k in range(6): o = -12 + k * 4; j = 1.08 if k % 2 else .92; ukladaj(Polygon([naP(t, o), naP(min(t + 9, PASL + 9), o), naP(min(t + 9, PASL + 9), o + 4), naP(t, o + 4)]).intersection(TER), 'grass', (1.30 * j, 1.42 * j, .86 * j), 9, .9 if t < 70 else .4, .02, .03)
ukladaj(WOLNE.difference(unary_union([PAS_, ZAJ])), 'grass', (1.12, 1.12, .74), 6, .7, .03, .1); ukladaj(KUK.intersection(BLISKO), 'grass', (1.0, .78, .5), 10, .4, .02, .1); ukladaj(KUK.difference(BLISKO), 'grass', (1.0, .78, .5), 14, .2, .02, .1); trawa(TER.difference(unary_union([WOLNE, KUK, ZAJ]))); print('teren', len(Q), flush=True)
def mata(x, y, a, w, d, col, h=.05):      # biały znak na trawie
    with ramka(x, y, G(x, y), a): box('plaster', -w / 2, w / 2, -d / 2, d / 2, -.12, h, col, dens=.8)
an = math.atan2(PASU[1], PASU[0])
for s, t0 in ((1, 0), (-1, PASL)):      # progi: narożniki w kształcie L, cyfry i światła
    for o in (-11, 11):
        x, y = naP(t0, o); mata(x, y, an, .5, 3.2, BIEL) ; x, y = naP(t0 + s * 1.5, o + (-.0)); mata(x, y, an, 3.2, .5, BIEL)
    for k in range(7): o = -10.5 + k * 3.5; x, y = naP(t0 - s * 1.6, o); tube('metal', [(x, y, G(x, y) - .1), (x, y, G(x, y) + .22)], .04, (.2, .2, .2), 6, .3); box('glow', x - .05, x + .05, y - .05, y + .05, G(x, y) + .22, G(x, y) + .32, (.10, 1, .22, 2.2), dens=0); k % 3 == 0 and light((x, y, G(x, y) + .5), (0, 0, -1), .3, .3, (.12, 1, .25), 26)
for t, o, n, a in ((14, 14.6, 'pas01', an + pi), (PASL - 14, -14.6, 'pas19', an)):
    x, y = naP(t, o)
    with ramka(x, y, G(x, y), a): box('metal', -.05, 0, -.55, .55, .25, 1.35, (.1, .1, .11), dens=.5); obraz(n, [(.012, -.5, .3), (.012, .5, .3), (.012, .5, 1.3), (.012, -.5, 1.3)], (1, 0, 0)); [box('metal', -.05, 0, s * .4 - .03, s * .4 + .03, -.2, .3, STAL, dens=.3) for s in (-1, 1)]
    with ramka(x, y, G(x, y), a): light((1.6, 0, .5), (-1, 0, .25), .2, .2, (1, .95, .85), 22)
for i in range(int(PASL / 30) + 1):      # boczne światła i biało-pomarańczowe daszki co 30 m
    for o in (-12.6, 12.6):
        x, y = naP(i * PASL / int(PASL / 30), o); z = G(x, y); tube('metal', [(x, y, z - .1), (x, y, z + .24)], .03, (.16, .16, .17), 6, .3); box('glow', x - .05, x + .05, y - .05, y + .05, z + .24, z + .35, (1, .92, .72, 2.4), dens=0); light((x, y, z + .55), (0, 0, -1), .3, .3, (1, .86, .62), 34)
        if i % 2: x, y = naP(i * PASL / int(PASL / 30) + 3, o * 1.06); z = G(x, y); [q('plaster', [(x - .55, y + s * .38, z - .02), (x + .55, y + s * .38, z - .02), (x + .55, y, z + .42), (x - .55, y, z + .42)], (0, s * .75, .65), (BIEL, POMA)[(i // 2 + (s > 0)) % 2], dens=.7) for s in (-1, 1)]
# ================= rękaw =================
WX, WY = naP(74, -21); z = G(WX, WY); tube('metal', [(WX, WY, z - .3), (WX, WY, z + 6.6)], .06, BIEL, 10, .6)
[tube('metal', [(WX, WY, z + .5 + k * 1.2), (WX, WY, z + 1.1 + k * 1.2)], .064, POMA, 10, .6) for k in range(5)]; tube("metal", [(WX, WY, z + 6.35), (WX + .32, WY + .12, z + 6.35)], .025, STAL, 6, .3)
with ramka(WX + .3, WY + .1, z + 6.35, .35):
    R_ = lambda s, j: (s * 2.6, (.42 - .26 * s) * cos(j * pi / 6), -.62 * s ** 1.6 * 1.3 + (.42 - .26 * s) * sin(j * pi / 6))
    for k in range(5):
        for j in range(12): a, b = k / 5, (k + 1) / 5; P_ = [R_(a, j), R_(b, j), R_(b, j + 1), R_(a, j + 1)]; n = (.1, cos((j + .5) * pi / 6), sin((j + .5) * pi / 6)); q('plaster', P_, n, (POMA, BIEL)[k % 2], dens=.8); q('plaster', P_[::-1], tuple(-v for v in n), tuple(v * .8 for v in (POMA, BIEL)[k % 2]), dens=.3)
light((WX - .5, WY - 1.6, z + 3.2), (.35, .5, 1), .3, .3, (1, .94, .82), 260); mata(WX, WY, 0, 1.3, 1.3, BETON, .08)
for k in range(20): a = k * pi / 10; mata(WX + 4.2 * cos(a), WY + 4.2 * sin(a), a, .4, .9, BIEL, .06)      # krąg wokół rękawa
# ================= hangarek i miejsce postoju =================
BLA = (.50, .56, .60); CZE = (.42, .07, .05); hx, hy = -389., 1347.
def fala(w, h0, h1, col, mat='metal'):      # blacha trapezowa w układzie ściany (x na zewnątrz = -1)
    n = int(w / .5); [box(mat, SW - (.07 if i % 2 else .03), SW + .02, i * w / n, (i + 1) * w / n, h0, h1, tuple(v * (1 if i % 2 else .86) for v in col), 'ud', dens=.45) for i in range(n)]
for a, b in krawedzie(HANG, .5):
    w = math.dist(a, b); przod = abs(a[1] - 1340.5) < .1 and abs(b[1] - 1340.5) < .1; bok = abs(a[0] - b[0]) < .1
    with na_krawedzi(a, b, _hz):
        if przod: fala(1.2, 0, 4.2, BLA); [box('metal', SW - .1, SW + .02, w - 1.2 + i * .3, w - .9 + i * .3, 0, 4.2, BLA, 'ud', dens=.4) for i in range(4)]; box('metal', SW - .22, SW - .02, -.2, w + .2, 3.95, 4.25, CZE, dens=.5); [box('metal', SW - .20, SW - .13, m, m + 2.7, .08, 3.95, tuple(v * .9 for v in BLA), 'ud', dens=.5) for m in (.3, w - 3.0)]; obraz('ladowisko', [(SW - .24, w / 2 + 2.3, 4.36), (SW - .24, w / 2 - 2.3, 4.36), (SW - .24, w / 2 - 2.3, 5.59), (SW - .24, w / 2 + 2.3, 5.59)], (-1, 0, 0))
        else: fala(w, 0, 4.2, BLA)
        if not bok:      # szczyt
            for i in range(int(w / .5)): y0, y1 = i * .5, (i + 1) * .5; h = 1.9 * (1 - abs((y0 + .25) / w * 2 - 1)); box('metal', SW - (.07 if i % 2 else .03), SW + .02, y0, y1, 4.2, 4.2 + h, tuple(v * (1 if i % 2 else .86) for v in BLA), dens=.4)
for s in (-1, 1): q('metal', [(hx + s * 7.5, 1339.9, _hz + 4.06), (hx + s * 7.5, 1354.1, _hz + 4.06), (hx, 1354.1, _hz + 6.18), (hx, 1339.9, _hz + 6.18)], (s * .27, 0, .96), CZE, dens=.5); q('metal', [(hx + s * 7.5, 1339.9, _hz + 4.02), (hx + s * 7.5, 1354.1, _hz + 4.02), (hx, 1354.1, _hz + 6.12), (hx, 1339.9, _hz + 6.12)], (-s * .27, 0, -.96), (.3, .3, .32), dens=.3)
[tube('metal', [(hx - 6.9, y, _hz + 4.1), (hx, y, _hz + 6.0), (hx + 6.9, y, _hz + 4.1)], .06, (.6, .1, .06), 6, .3) for y in (1342, 1345, 1348, 1351)]; [box('metal', hx + s * 6.8 - .06, hx + s * 6.8 + .06, y - .06, y + .06, _hz, _hz + 4.2, (.6, .1, .06), dens=.3) for s in (-1, 1) for y in (1342, 1345, 1348, 1351)]
box('deck', hx - 6.4, hx - 5.6, 1345, 1351, _hz + .82, _hz + .90, (1.0, .78, .5), 'd', dens=.8); [box('deck', hx - 6.3, hx - 5.7, y, y + .08, _hz, _hz + .82, (.8, .6, .4), dens=.4) for y in (1345.2, 1348, 1350.7)]
for i, c in enumerate(((.10, .26, .60), (.62, .08, .05), (.10, .26, .60))): tube('metal', [(hx + 5.8, 1350.8 - i * .75, _hz), (hx + 5.8, 1350.8 - i * .75, _hz + .88)], .29, c, 14, .7)
[box('metal', hx - 6.68, hx - 6.6, 1345.4 + i * .5, 1345.6 + i * .5, _hz + 1.5, _hz + 1.5 + .2 + .08 * (i % 3), (.55, .56, .58), dens=.4) for i in range(9)]; [light((hx, y, _hz + 5.5), (0, 0, -1), 1.2, .2, (1, .94, .84), 420) for y in (1344, 1350)]; [box('glow', hx - .6, hx + .6, y - .06, y + .06, _hz + 5.62, _hz + 5.68, (1, .95, .85, 1.8), dens=0) for y in (1344, 1350)]; light((hx, 1339.2, _hz + 5.9), (0, -.6, -1), .6, .2, (1, .93, .8), 520)
for x, y in ((-390.4, 1318.4), (-379.6, 1318.4), (-385, 1323.6)):      # kotwy do wiązania samolotu
    z = G(x, y); mata(x, y, 0, .5, .5, BETON, .05); tube('metal', [(x + .07 * cos(a), y, z + .06 + .07 * sin(a)) for a in np.linspace(0, pi, 7)], .012, STAL, 5, .3)

with ramka(-397.6, 1330.0, G(-397.6, 1330), 0):      # ławka pilotów z widokiem na pas
    [box('deck', -.3 + i * .16, -.17 + i * .16, -1.1, 1.1, .43, .47, (1.05, .74, .42), dens=.8) for i in range(4)]; [box('deck', -.36, -.32, -1.1, 1.1, .62 + i * .17, .75 + i * .17, (1.05, .74, .42), dens=.8) for i in range(2)]; [box('metal', -.3, .3, s * .9 - .03, s * .9 + .03, 0, .43, (.12, .12, .13), dens=.3) for s in (-1, 1)]
lampa(-399, 1326, 0, 6.5, (1, .92, .78), 2600, 1.2); [pacholek(x, y) for x, y in ((-394.4, 1304), (-376.6, 1303.4), (-376.4, 1331), (-394.6, 1336))]
with ramka(-400.2, 1303, G(-400.2, 1303), -pi / 2): obraz('samoloty', [(.02, -.5, .9), (.02, .5, .9), (.02, .5, 1.7), (.02, -.5, 1.7)], (1, 0, 0)); box('metal', -.02, .01, -.5, .5, .9, 1.7, STAL, dens=.4); [box('metal', -.05, -.01, s * .4 - .03, s * .4 + .03, -.2, 1.75, STAL, dens=.3) for s in (-1, 1)]; light((1.5, 0, 2.6), (-1, 0, -.9), .2, .2, (1, .92, .8), 60)
zaparkuj(-393.6, 1336.4, .1, 'kombi', (.30, .31, .33))
# ================= zieleń: pas drzew od wschodu i północy, krzaki przy drodze =================
[las([p], unary_union([JEZ.buffer(3), WOLNE.buffer(1.5), HANG]), g_, 26, .25) for p, g_ in ((sbox(-350.5, 1440, -347, 1748), 26), (sbox(-640, 1759.5, -347, 1769), 34), (Polygon([(-640, 1301), (-484, 1301), (-560, 1326), (-582, 1332), (-640, 1352)]), 70))]
for i in range(70): x, y = -349.4 + los.uniform(-.6, 1.2), los.uniform(1302, 1752); krzak(x, y, los.uniform(.5, 1.0), los.uniform(.7, 1.5), [(.62, .80, .42), (.52, .70, .36), (.70, .78, .40)], 14, None, .20)
# ================= dane dla gry =================
klatki = lambda P_: [[round(x, 1), round(-y, 1)] for x, y in P_.simplify(.15).exterior.coords[:-1]]
OBSZ = TER; NAWY = [(JEZ, 1), (PL, 2), (HANG.buffer(1.2), 2)]; KOR_ = PODJ = Polygon(); WODA = Polygon(); CZYSTE = unary_union([PAS_, POSTOJ])
SO = list(np.linspace(10, 420, 14)); SZER = lambda s: 14; MAPA = [XG[0], YG[0], XG[1], YG[1]]
META = dict(miejsce=['Lotnisko', [-393, 1303.5, round(math.radians(20), 3)]], kukurydza=[klatki(KUK)], pas=[*PROGA, *PROGB, 24], postoj=dict(x=-385., y=round(g1(-385, 1315.5) + .02, 3), z=-1315.5, hd=round(math.radians(80), 4))); NAPISY = [('Lądowisko', -363, 1560, 89, 12), ('Pogodna', -545, 1326, -18, 10)]
