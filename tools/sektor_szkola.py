# Budowa szkoły przy Pułtuskiej, na północ od odwiertu, przed rondem: dwukondygnacyjny budynek z obrysu mapy w stanie surowym i w ociepleniu, stalowa hala sportowa w montażu, żuraw, zaplecze i pawilon handlowy. Nakładka na sektor zatoka.
XG, YG = (-172, 60), (1812, 1918)
SP5 = Point(-40, 1852); TRASA = LineString([(-171, 1872), (-150, 1871), (-128, 1866), (-118, 1848), (-90, 1838), (-60, 1838), (-30, 1846), (4, 1858), (8, 1838), (-20, 1828), (-70, 1826), (-120, 1834)])
SZK = [[20.4, 1893.1], [-60.7, 1877.5], [-58.3, 1865.5], [-46.5, 1867.8], [-46.1, 1865.6], [-38.3, 1867.1], [-38.7, 1869.3], [.4, 1876.8], [.7, 1875.1], [8.6, 1876.7], [8.3, 1878.3], [22.6, 1881.0], [20.5, 1840.4], [32.6, 1839.7], [33.3, 1851.7], [35.0, 1851.6], [35.5, 1859.6], [33.8, 1859.7], [35.0, 1883.6], [34.2, 1887.9], [31.2, 1887.3], [30.2, 1891.9]]; HALA = [(-110, 1848), (-74, 1855), (-78.5, 1877), (-114.5, 1870)]
SZWY = lambda X, Y, z, w: z      # środek Zatoki: ten sam teren
_pz = lambda P_: float(np.mean(dem(*np.array(P_).T))) + .1
PLASKO += [(Polygon(SZK), _pz(SZK), 9), (Polygon(HALA), _pz(HALA), 8)]
def ZNAKI():
    im, d = _im(300, 380, (250, 206, 20)); d.rectangle([5, 5, 294, 374], outline=(20, 20, 20), width=6); _txt(d, 300, 24, 'TEREN BUDOWY', 34, (20, 20, 20)); d.polygon([(150, 84), (246, 250), (54, 250)], fill=(20, 20, 20)); d.polygon([(150, 112), (224, 240), (76, 240)], fill=(250, 206, 20)); d.rectangle([142, 150, 158, 206], fill=(20, 20, 20)); d.ellipse([140, 214, 160, 234], fill=(20, 20, 20)); _txt(d, 300, 276, 'WSTĘP', 34, (20, 20, 20)); _txt(d, 300, 318, 'WZBRONIONY', 34, (20, 20, 20)); _wstaw('teren', im)
    im, d = _im(560, 300, (246, 247, 247)); d.rectangle([0, 0, 560, 70], fill=(178, 40, 44)); _txt(d, 560, 14, 'BUDOWA SZKOŁY', 40); _txt(d, 560, 82, 'w Serocku', 30, (50, 50, 50)); d.rectangle([60, 190, 500, 262], fill=(222, 226, 228)); d.rectangle([330, 150, 500, 262], fill=(190, 116, 70)); [d.rectangle([80 + k * 40, 206, 104 + k * 40, 240], fill=(90, 130, 160)) for k in range(6)]; [d.rectangle([344 + k * 38, 168 + j * 44, 370 + k * 38, 194 + j * 44], fill=(90, 130, 160)) for k in range(4) for j in range(2)]; d.rectangle([0, 262, 560, 300], fill=(120, 160, 80)); _wstaw('szkola', im)
    im, d = _im(200, 260, (240, 240, 238)); d.ellipse([20, 14, 180, 174], fill=(20, 70, 160)); d.pieslice([60, 44, 140, 124], 180, 360, fill=(245, 245, 245)); d.rounded_rectangle([50, 82, 150, 94], 5, fill=(245, 245, 245)); d.ellipse([70, 92, 130, 156], fill=(245, 245, 245)); _txt(d, 200, 184, 'NAKAZ', 24, (20, 20, 20)); _txt(d, 200, 216, 'KASKU', 24, (20, 20, 20)); _wstaw('kask', im)
    im, d = _im(150, 60, (240, 240, 236)); _txt(d, 150, 8, 'WC', 36, (20, 60, 130)); _wstaw('wc', im); im, d = _im(420, 90, (150, 26, 30)); _txt(d, 420, 18, 'MEBLE  •  AGD', 46); _wstaw('sklep', im)
# ==== SCENA
exec((TU / 'wschod_wspolne.py').read_text()); los = random.Random(79); wez('sektor_marina.py', 'zuraw', 'plotb', 'pustaki', 'prety', 'tab'); PS, PH = Polygon(SZK), Polygon(HALA); HD = unary_union([b.buffer(.1) for b in BUD] + [PS, PH])
PLAC = Polygon([(-164, 1850), (-39, 1823), (-3, 1826), (33, 1819), (43, 1896), (30, 1898), (2, 1896), (-75, 1880), (-116, 1880), (-140, 1886), (-164, 1886)]).intersection(TER.buffer(-1)); PAW = next(b for b in BUD if 380 < b.area < 480)
JEZ = unary_union([LineString(r['p']).buffer(2.3) for r in D['dro'] if r['k'] == 'service' and LineString(r['p']).length > 12]).union(Polygon([(-168, 1887), (-168, 1917.9), (-140, 1917.9), (-140, 1905), (-152, 1903), (-152, 1888)])).intersection(TER.buffer(4)).difference(HD.union(sbox(-165, 1874, -100, 1886)))
CHOD = unary_union([LineString(r['p']).buffer(.9) for r in D['dro'] if r['k'] in ('footway', 'steps', 'cycleway', 'path') and LineString(r['p']).length > 3] + [PAW.buffer(1.8).difference(PAW)]).intersection(TER).difference(JEZ.buffer(.05)).difference(HD); JEZ = JEZ.difference(CHOD)
GR1 = LineString([(-173, 1874), (-160, 1873), (-140, 1871), (-124, 1862), (-117, 1846), (-92, 1837), (-60, 1838), (-30, 1848), (6, 1862)]); GR2 = LineString([(-92, 1837), (-40, 1829), (0, 1832), (12, 1846), (10, 1866)]); KOL, PGR = nawierzchnie(JEZ, CHOD, [GR1, GR2])
BLOTO = nier(PLAC, .8, .5).difference(unary_union([JEZ, CHOD, PGR, HD, RZEKA])); ukladaj(BLOTO, 'piach', PIA, 3, .9, .025, .1)
MOK = unary_union([nier(Point(x, y).buffer(r), .5, 1.4) for x, y, r in ((-128, 1852, 3), (-66, 1846, 3.6), (-20, 1838, 3), (2, 1846, 2.6), (-146, 1862, 2.8), (-52, 1828, 2.4), (14, 1828, 2.5))]).intersection(BLOTO); ukladaj(MOK, 'piach', CIEM, 2, 1, .04, .06)
trawa(LAD.intersection(TER).difference(unary_union([JEZ, CHOD, PGR, BLOTO, HD, RZEKA]))); print('teren', len(Q), flush=True)
# ================= szkoła: żelbet i silikat, część już ocieplona, okna wstawione na parterze =================
SIL, STY, GRAF = (1.24, 1.23, 1.19), (1.34, 1.36, 1.40), (.62, .64, .68); klocki.RAMA[0] = (.10, .105, .115); H = 3.7
def szkola():
    z = _pz(SZK) + .05; kr = list(krawedzie(PS, .5)); nr_ = 0
    for a, b in kr:
        w = math.dist(a, b); nr_ += 1; stan = 2 if (a[0] + b[0]) / 2 < -24 else 1 if (a[0] + b[0]) / 2 < 22 else 0      # od zachodu gotowe ocieplenie, od wschodu goły mur
        with na_krawedzi(a, b, z):
            box('plaster', SW - .02, SW + .3, 0, w, -1.3, .05, (.42, .43, .45), dens=.5)
            if w < 3.2: box('plaster', SW, SW + .24, 0, w, .05, 2 * H, SIL, dens=.5); continue
            n = max(1, round(w / 4.1)); s = w / n
            for f in range(2):
                for i in range(n):
                    y0, y1 = i * s, (i + 1) * s; ww = min(2.6, s - 1.2); m = (y0 + y1) / 2; b0, b1 = f * H + .95, f * H + 3.0; t = STY if stan == 2 and f == 0 else GRAF if stan == 2 else SIL
                    if stan == 2 or stan == 1 and f == 0: window(1, y0, y1, f * H + .05, (f + 1) * H, m - ww / 2, m + ww / 2, b0, b1, 'plaster', t, False, .35 if (i + f) % 4 == 0 else .01, 6, .9)
                    else:      # goły otwór, w środku ciemno albo robocza lampa
                        for ya, yb, za, zb in ((y0, m - ww / 2, f * H + .05, (f + 1) * H), (m + ww / 2, y1, f * H + .05, (f + 1) * H), (m - ww / 2, m + ww / 2, f * H + .05, b0), (m - ww / 2, m + ww / 2, b1, (f + 1) * H)): box('brick' if False else 'plaster', SW, SW + .26, ya, yb, za, zb, SIL, dens=.6)
                        box('plaster', SW - .02, SW + .03, m - ww / 2 - .3, m + ww / 2 + .3, b1, b1 + .24, BETON, 'l', dens=.4)
                    if stan < 2:      # spoiny bloczków silikatowych
                        for k in range(1, 15):
                            zz = f * H + .05 + k * .245
                            for ya, yb in (((y0, y1),) if zz < b0 or zz > b1 else ((y0, m - ww / 2), (m + ww / 2, y1))): q('plaster', [(SW - .004, ya, zz), (SW - .004, yb, zz), (SW - .004, yb, zz + .014), (SW - .004, ya, zz + .014)], (-1, 0, 0), (.72, .71, .68), dens=.2)
                    elif f == 0:      # płyty styropianu z kołkami
                        for k in range(1, 7):
                            zz = k * .5 + .05
                            for ya, yb in (((y0, y1),) if zz < b0 or zz > b1 else ((y0, m - ww / 2), (m + ww / 2, y1))): q('plaster', [(SW - .004, ya, zz), (SW - .004, yb, zz), (SW - .004, yb, zz + .012), (SW - .004, ya, zz + .012)], (-1, 0, 0), (.85, .87, .9), dens=.2)
                box('plaster', SW - .03, SW + .3, 0, w, (f + 1) * H - .28, (f + 1) * H, BETON if stan < 2 else (GRAF if f else STY), 'l', dens=.4)
            box('plaster', SW - .05, SW + .25, 0, w, 2 * H, 2 * H + .7, SIL if stan < 2 else GRAF, dens=.4)
            if w > 20 and stan == 1 or w > 30 and stan == 0:      # rusztowanie
                t = 2 * H + 1; L0 = min(w, 34)
                for y in np.arange(0, L0 + .1, 2.57): [tube('metal', [(SW - x, y, -.3), (SW - x, y, t + 1)], .024, (.66, .68, .70), 5, .25) for x in (.35, 1.4)]
                for f in range(4): zz = f * 2 + .15; box('deck', SW - 1.36, SW - .38, 0, L0, zz, zz + .05, (1.0, .82, .55), dens=.4); [tube('metal', [(SW - 1.4, 0, zz + h), (SW - 1.4, L0, zz + h)], .02, (.9, .62, .08), 5, .25) for h in (.5, 1.0)]
                for y in np.arange(0, L0 - 2.5, 5.14): [tube('metal', [(SW - 1.42, y, 2 * f), (SW - 1.42, y + 2.57, 2 * f + 2)], .018, (.66, .68, .70), 4, .2) for f in range(4)]
    plyta(PS.buffer(-.1), z + 2 * H + .1, 'plaster', (.60, .60, .59), .3); plyta(PS.buffer(-.3), z + .03, 'plaster', BETON, .35); plyta(PS.buffer(-.3), z + H, 'plaster', BETON, .3)
    for x, y in ((-40, 1873), (-10, 1880), (27, 1866), (27, 1880), (12, 1887)): [light((x, y, z + f * H + 3), None, .2, .2, (1, .86, .62), 480) for f in (0, 1)]
    for k in range(9): x, y = los.uniform(-50, 28), 0; p_ = PS.buffer(-2.5).intersection(LineString([(x, 1830), (x, 1900)])).centroid; box('deck', p_.x - .8, p_.x + .8, p_.y - .5, p_.y + .5, z + 2 * H + .12, z + 2 * H + los.uniform(.3, 1.0), los.choice([(1.7, 1.25, .5), (1.2, .85, .6), STY]), 'd', dens=.5) if not p_.is_empty else None
szkola()
# ================= hala sportowa: stalowe ramy, płatwie, część ścian z płyt =================
def hala():
    z = _pz(HALA); a, b, c, d = HALA; L, W = math.dist(a, b), math.dist(a, d); CZ = (.42, .12, .09); HS = 8.2; HK = 9.6
    with ramka(*a, z, math.atan2(b[1] - a[1], b[0] - a[0])):
        box('plaster', -.3, L + .3, -.3, W + .3, -1.4, .06, BETON, 'd', dens=.6); n = 7
        def dw(p, r, w=.26, h=.34):      # dwuteownik po linii
            tube('metal', [p, r], h * .5, CZ, 4, .35)
        for i in range(n):
            x = i * L / (n - 1); x = min(max(x, .2), L - .2)
            for y in (.2, W - .2): box('metal', x - .15, x + .15, y - .02, y + .02, .06, HS, CZ, 'ud', dens=.4); [box('metal', x - .15, x + .15, y + s * .17 - .015, y + s * .17 + .015, .06, HS, CZ, 'ud', dens=.4) for s in (-1, 1)]; box('metal', x - .3, x + .3, y - .3, y + .3, .06, .1, (.5, .5, .52), 'd', dens=.3)
            if i == n - 1: continue
            for s in (0, 1):      # kratowy dźwigar
                ya, yb = (.2, W / 2) if s == 0 else (W - .2, W / 2); m = 7; g_ = lambda k: (x, ya + (yb - ya) * k / m, HS + (HK - HS) * k / m); l_ = lambda k: (x, ya + (yb - ya) * k / m, HS - .75 + .35 * k / m); tube('metal', [g_(0), g_(m)], .075, CZ, 4, .3); tube('metal', [l_(0), l_(m)], .06, CZ, 4, .3)
                for k in range(m): tube('metal', [g_(k), l_(k + .5)], .03, CZ, 4, .2); tube('metal', [l_(k + .5), g_(k + 1)], .03, CZ, 4, .2)
        for k in range(9): y = .2 + (W - .4) * k / 8; h = HS + (HK - HS) * (1 - abs(2 * k / 8 - 1)); tube('metal', [(0, y, h + .1), (L * (n - 2) / (n - 1), y, h + .1)], .05, (.66, .68, .70), 4, .25)
        for (x0, x1) in ((0, 1), (3, 4)): 
            for y in (.2, W - .2): u, v = x0 * L / (n - 1), x1 * L / (n - 1); tube('metal', [(u, y, .3), (v, y, HS - .3)], .02, CZ, 4, .2); tube('metal', [(v, y, .3), (u, y, HS - .3)], .02, CZ, 4, .2)
        for i in range(3):      # płyty warstwowe na trzech pierwszych polach od tyłu i na szczycie
            for k in range(6): u, v = i * L / (n - 1), (i + 1) * L / (n - 1); t = tuple(v_ * los.uniform(.97, 1.03) for v_ in (1.12, 1.14, 1.16)); box('metal', u + .02, v - .02, W + .02, W + .14, .1 + k * 1.3, 1.38 + k * 1.3, t, dens=.45)
        for k in range(5): [box('metal', -.16, -.04, W * j / 4 + .02, W * (j + 1) / 4 - .02, .1 + k * 1.3, 1.38 + k * 1.3, (1.12, 1.14, 1.16), dens=.45) for j in range(4) if not (j < 2 and k > 2)]
        for x in (L * .25, L * .6): light((x, W / 2, HS - 1), None, .3, .3, (1, .95, .86), 1500); box('metal', x - .25, x + .25, W / 2 - .15, W / 2 + .15, HS - .75, HS - .6, (.3, .3, .3), dens=.3); q('glow', [(x - .22, W / 2 - .13, HS - .76), (x + .22, W / 2 - .13, HS - .76), (x + .22, W / 2 + .13, HS - .76), (x - .22, W / 2 + .13, HS - .76)], (0, 0, -1), (1, .95, .86, 2), dens=0)
hala(); zuraw(-20, 1858, .35, 30, 44); print('budynki', len(Q), flush=True)
# ================= pawilon handlowy przy Pułtuskiej =================
z = max(g1(*p) for p in PAW.exterior.coords) + .1
for a, b in krawedzie(PAW, .5):
    w = math.dist(a, b)
    with na_krawedzi(a, b, z):
        cokol(w, 'plaster', (.4, .4, .4), 2)
        if a[0] < -160 and b[0] < -160:
            for i in range(5): s = w / 5; window(1, i * s, (i + 1) * s, 0, 4.2, i * s + .3, (i + 1) * s - .3, .3, 3.1, 'plaster', (1.2, 1.18, 1.12), False, .8, 6, .95)
            obraz('sklep', [(SW - .05, w / 2 + 3.4, 3.25), (SW - .05, w / 2 - 3.4, 3.25), (SW - .05, w / 2 - 3.4, 4.0), (SW - .05, w / 2 + 3.4, 4.0)], (-1, 0, 0)); light((SW - 1.2, w / 2, 4.1), (.6, 0, -1), 4, .2, (1, .9, .75), 380)
        else: sciana(w, 4.2, 'plaster', (1.2, 1.18, 1.12), 0)
        box('metal', SW - .1, SW + .2, -.1, w + .1, 4.2, 4.6, (.45, .10, .10), dens=.4)
plyta(PAW.buffer(-.1), z + 4.35, 'plaster', (.42, .42, .43), .3); DOMY_ZR |= {i for i, k in NR.items() if BUD[k] is PAW}; domy([5])
for x, y, a in ((-150, 1908.6, pi / 2), (-146.4, 1908.4, pi / 2), (-136, 1908.8, -pi / 2)): zaparkuj(x, y, a) if not HD.buffer(1.4).contains(Point(x, y)) else None
# ================= zaplecze =================
plotb(list(PLAC.simplify(.5).exterior.coords), [(-164, 1873, 6.5), (43, 1880, 1)]); kontener(-150, 1880, 0, (1.28, 1.28, 1.24), okna=((-1.7, 1.4), (1.9, 1.1)), drzwi=.2); kontener(-143.4, 1880, 0, (1.28, 1.28, 1.24), okna=((1.6, 1.4),), drzwi=-1.4); kontener(-136.8, 1880, 0, (.07, .22, .46), okna=((1.6, 1.4),), drzwi=-1.2); kontener(-128, 1876, -.3, (.86, .40, .07))
toaleta(-157, 1880, 0); toaleta(-158.6, 1880, 0, (.06, .34, .18)); wal([(-60, 1829), (-48, 1826), (-36, 1826)], 3.0, 2.3, PIA); wal([(16, 1829), (26, 1826), (33, 1830)], 3.2, 2.5, (.9, .84, .72)); wal([(-150, 1855), (-140, 1852)], 2.6, 1.7, CIEM)
for k in range(14): pustaki(-28 + (k % 7) * 1.5, 1862.5 + (k // 7) * 1.35, .03 * (k % 3), los.choice([2, 4, 4, 3]), (1.3, 1.28, 1.2))
for k in range(8): paleta(-88 + 1.45 * k, 1843.2, 0); [box('plaster', -88 + 1.45 * k - .55, -88 + 1.45 * k + .55, 1842.8, 1843.6, G(-88 + 1.45 * k, 1843.2) + .13 + j * .3, G(-88 + 1.45 * k, 1843.2) + .41 + j * .3, (STY if k % 3 else (1.05, .62, .5)), 'd', dens=.6) for j in range(4 + k % 3)]
for k in range(4): prety(-104 + 1.5 * k, 1842, pi / 2 + .03 * k)
for k in range(8): krag(-130 + (k % 4) * 1.5, 1842 + (k // 4) * 1.5, G(-130, 1842), .6, .55)
for k in range(5): paleta(-6 + k * 1.4, 1868.5, 0); worki(-6 + k * 1.4, 1868.5, 0)
def betoniarka(x, y, a):
    """samochód z obracaną gruszką: kabina, rama, koła, bęben ze spiralą, lej i drabinka"""
    BI, CZE, GU = (1.45, 1.45, 1.42), (.75, .08, .06), (.05, .05, .055)
    with ramka(x, y, G(x, y), a):
        box('metal', -4.2, 4.0, -.45, .45, .82, 1.08, (.12, .12, .13), dens=.4)
        for u in (3.0, -1.6, -2.95):
            for s in (-1, 1): n = 18; [q('metal', [(u + .52 * cos(t0), s * 1.22, .52 + .52 * sin(t0)), (u + .52 * cos(t1), s * 1.22, .52 + .52 * sin(t1)), (u + .52 * cos(t1), s * .9, .52 + .52 * sin(t1)), (u + .52 * cos(t0), s * .9, .52 + .52 * sin(t0))], (cos(t0), 0, sin(t0)), GU, dens=.4) for t0, t1 in ((k * 2 * pi / n, (k + 1) * 2 * pi / n) for k in range(n))]; [q('metal', [(u, s * 1.2, .52), (u + r * cos(t0), s * 1.225, .52 + r * sin(t0)), (u + r * cos(t1), s * 1.225, .52 + r * sin(t1)), (u + r * cos(t1), s * 1.225, .52 + r * sin(t1))], (0, s, 0), c_, dens=.3) for r, c_ in ((.52, GU),) for t0, t1 in ((k * 2 * pi / n, (k + 1) * 2 * pi / n) for k in range(n))]; [q('metal', [(u, s * 1.19, .52), (u + .3 * cos(t0), s * 1.235, .52 + .3 * sin(t0)), (u + .3 * cos(t1), s * 1.235, .52 + .3 * sin(t1)), (u + .3 * cos(t1), s * 1.235, .52 + .3 * sin(t1))], (0, s, 0), (.6, .62, .64), dens=.4) for t0, t1 in ((k * 2 * pi / n, (k + 1) * 2 * pi / n) for k in range(n))]
        box('metal', 2.35, 4.25, -1.22, 1.22, .75, 1.75, BI, dens=.7); box('metal', 2.35, 4.05, -1.18, 1.18, 1.75, 3.0, BI, dens=.7); box('metal', 4.2, 4.36, -1.24, 1.24, .45, .95, (.14, .14, .15), dens=.5); q('glass', [(4.06, -1.05, 1.85), (4.06, 1.05, 1.85), (4.06, 1.05, 2.75), (4.06, -1.05, 2.75)], (1, 0, 0), (.6, 5.5 / 16, .5), uv=[(0, 0), (1, 0), (1, 1), (0, 1)], dens=0)
        for s in (-1, 1): q('glass', [(2.75, s * 1.19, 1.85), (3.85, s * 1.19, 1.85), (3.85, s * 1.19, 2.7), (2.75, s * 1.19, 2.7)], (0, s, 0), (.6, 5.5 / 16, .5), uv=[(0, 0), (1, 0), (1, 1), (0, 1)], dens=0); box('metal', 4.0, 4.15, s * 1.5 - .1, s * 1.5 + .1, 1.9, 2.5, GU, dens=.4); box('metal', 4.36, 4.38, s * .9 - .2, s * .9 + .2, .62, .82, (1.5, 1.5, 1.4), dens=.4); box('metal', -4.24, -4.2, s * 1.0 - .15, s * 1.0 + .15, .8, .92, (1.2, .05, .04), dens=.4)
        n = 20; pr_ = [(1.9, .55), (1.3, .95), (.2, 1.2), (-1.4, 1.2), (-2.9, .85), (-3.7, .5)]; fx = lambda u, r, t: (u + .18 * r * sin(t), r * cos(t), 2.32 - (u - 1.9) * .15 + r * sin(t))
        for (u0, r0), (u1, r1) in zip(pr_, pr_[1:]):
            for k in range(n): t0, t1 = k * 2 * pi / n, (k + 1) * 2 * pi / n; pas_ = int((u0 + u1) * 1.3 + k * .3) % 3 == 0; q('metal', [fx(u0, r0, t0), fx(u0, r0, t1), fx(u1, r1, t1), fx(u1, r1, t0)], (0, cos(t0), sin(t0)), CZE if pas_ else BI, dens=.7)
        for s in (-1, 1): tube('metal', [(-3.3, s * .6, 1.05), (-3.6, s * .5, 2.9), (-3.9, s * .3, 3.5)], .05, (.2, .2, .22), 6, .3)
        q('metal', [(-3.7, -.5, 3.5), (-4.4, -.5, 3.9), (-4.4, .5, 3.9), (-3.7, .5, 3.5)], (.5, 0, .8), CZE, dens=.4); q('metal', [(-4.0, -.25, 2.5), (-5.0, -.2, 1.5), (-5.0, .2, 1.5), (-4.0, .25, 2.5)], (-.6, 0, .8), (.6, .6, .6), dens=.5)
betoniarka(-62, 1845.5, .45); [zaparkuj(x, y, a) for x, y, a in ((-153, 1874.8, 0), (-146, 1875, 0), (-122, 1871.5, 1.2))]
tab('szkola', -169.5, 1866, pi, 4.4, 2.3, 1.4); tab('teren', -166.5, 1879.4, pi, .9, 1.15, 1.0); tab('kask', -166.5, 1880.6, pi, .7, .9, 1.2)
for x, y, a in ((-160, 1866, 0), (-112, 1836, pi / 2), (-50, 1836, pi / 2), (12, 1836, 2), (-66, 1882, -pi / 2)): lampa(x, y, a, 9, (1, .95, .86), 5200, 1.2)
for x, y in ((-164.5, 1868), (-164.5, 1878), (-160, 1877)): pacholek(x, y)
# ================= zieleń =================
BUDT = unary_union(BUD); POMP = Polygon(); ZA = unary_union([JEZ, CHOD, PGR, BLOTO, HD, RZEKA]).buffer(1.6); nl = las([Polygon([(-126, 1812), (-60, 1812), (-4, 1812), (-4, 1822), (-40, 1819), (-126, 1838)]), Polygon([(44, 1812), (59, 1812), (59, 1917), (49, 1917), (48, 1890), (42, 1840)]), Polygon([(-112, 1888), (0, 1902), (-6, 1917), (-112, 1917)])], ZA, 70, 26, .2)
for x in np.arange(-168, -130, 7): drzewo(float(x), 1842 + (x + 168) * -.2, g1(x, 1842), los.uniform(5, 7), 14) if not ZA.contains(Point(x, 1842 + (x + 168) * -.2)) else None
print('zieleń', nl, len(Q), flush=True)
# ================= dane dla gry =================
WODA = RZEKA; OBSZ = LAD.intersection(TER); NAWY = [(CHOD, 2), (JEZ, 1), (PGR, 6), (BLOTO, 6)]; BUD = BUD + [PS]; KOR_ = PODJ = Polygon(); CZYSTE = unary_union([GR1.buffer(1.6), GR2.buffer(1.5)])
SO = list(np.linspace(8, TRASA.length - 8, 16)); SZER = lambda s: 13; MAPA = [XG[0], YG[0], XG[1], YG[1]]; META = dict(miejsce=['Budowa szkoły', [-164, 1873.4, round(math.radians(92), 3)]])
NAPISY = [('Budowa szkoły', -40, 1850, 10, 12)]
