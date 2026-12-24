# Brzeg na wschód od Pułtuskiej: ulica Retmańska z domami i ogrodami, stanica wędkarska PZW, pomosty z mapy, trzciny, koniec plaży miejskiej, Zdrojowa i skarpa. Nakładka na sektor zatoka (wytnij.py robi w nim miejsce).
XG, YG = (-126, 290), (308, 980)
SP5 = Point(222, 684); TRASA = LineString([(184, 311), (180, 441), (182, 497), (171, 612), (164, 684), (160, 728), (166, 767), (186, 819), (190, 843), (169, 904), (160, 977)])
STAN = Polygon([(206, 664), (236, 662), (236, 702), (206, 704)])      # działka stanicy
def SZWY(X, Y, z, w):      # jak w sektorze zatoka: styk z miastem na y = 308 i z Pogodną na x = -126
    m = miasto_z(X, _i['ny'] - 1); k = gladko((390 - Y) / 82) * np.where((X < _i['x']) | (X > 330), 0, 1); z = z * (1 - k) + m * k; k = np.where(w | (X > -90), 0, 1); return z * (1 - k) + (dem(X, Y) + .035) * k
PLASKO += [(sbox(208, 684, 224, 698), float(np.mean(dem(np.array([208., 224.]), np.array([684., 698.])))) + .1, 8)]
def ZNAKI():
    im, d = _im(440, 120, (28, 84, 52)); d.rectangle([6, 6, 433, 113], outline=(236, 240, 226), width=3); _txt(d, 440, 14, 'STANICA PZW', 48, (240, 244, 230)); _txt(d, 440, 74, 'wędkarze zapraszają', 22, (240, 244, 230)); _wstaw('pzw', im)
    im, d = _im(260, 170, (240, 240, 236)); d.rectangle([4, 4, 255, 165], outline=(28, 84, 52), width=6); _txt(d, 260, 20, 'ŁOWISKO', 32, (28, 84, 52)); _txt(d, 260, 66, 'Sum, sandacz, szczupak:', 18, (30, 30, 30)); _txt(d, 260, 92, 'sprawdź okres ochronny', 18, (30, 30, 30)); _txt(d, 260, 126, 'Zabierz śmieci ze sobą', 18, (30, 30, 30)); _wstaw('lowisko', im)
    for n, t in (('uretman', 'ul. Retmańska'), ('uzdroj', 'ul. Zdrojowa')): im, d = _im(230, 52, (24, 62, 132)); d.rectangle([3, 3, 226, 48], outline=(240, 240, 240), width=2); _txt(d, 230, 10, t, 25); _wstaw(n, im)
    im, d = _im(150, 60, (240, 240, 236)); _txt(d, 150, 8, 'WC', 36, (20, 60, 130)); _wstaw('wc', im)
# ==== SCENA
exec((TU / 'wschod_wspolne.py').read_text()); los = random.Random(78)
PLA = unary_union([Polygon(t['p']).buffer(0) for t in D['ter'] if t['k'] == 'beach']).intersection(TER).difference(RZEKA.buffer(-.5)); BOIS = [Polygon(t['p']).buffer(0) for t in D['ter'] if t['k'] == 'pitch' and Polygon(t['p']).centroid.x > 200 and Polygon(t['p']).centroid.y > 308]
nazw = droga_('Retmańska', 'Zdrojowa', 'Cicha', 'Spokojna', 'Zacisze'); JEZ = unary_union([l.buffer(2.7) for l in nazw] + [LineString(r['p']).buffer(2.1) for r in D['dro'] if r['k'] in ('service', 'residential') and not r['n'] and LineString(r['p']).length > 12]).intersection(TER.buffer(4)).difference(unary_union([RZEKA, HD]))
CHOD = unary_union([LineString(r['p']).buffer(.9) for r in D['dro'] if r['k'] in ('footway', 'steps', 'cycleway') and LineString(r['p']).length > 3]).intersection(TER).difference(unary_union([JEZ.buffer(.05), HD, RZEKA, PLA]))
GR1 = LineString([(163, 690), (186, 688), (207, 682), (228, 680)]); GR2 = LineString([(182, 505), (214, 512), (240, 521)]); GR3 = LineString([(159, 742), (190, 750), (224, 755)]); GR4 = LineString([(188, 838), (212, 836), (232, 836)]); GR5 = LineString([(178, 884), (205, 886), (222, 882)]); DR_ = [GR1, GR2, GR3, GR4, GR5]
KOL, PGR = nawierzchnie(JEZ, CHOD, DR_); PGR = PGR.difference(PLA); ZWIR = nier(STAN.buffer(-1), .6, .7).difference(unary_union([PGR, HD, JEZ])); ukladaj(ZWIR, 'piach', (1.0, .95, .86), 2.5, .9, .03, .1); ukladaj(PLA, 'piach', (1.42, 1.26, 1.0), 4, .7, .04, .06)
BO = unary_union(BOIS) if BOIS else Polygon(); ukladaj(BO, 'grass', (.8, 1.1, .6), 4, .7, .06, .05)
for b in BOIS:
    r_ = b.minimum_rotated_rectangle.buffer(-.6); [ukladaj(LineString([a, c]).buffer(.05), 'paving', (1.9, 1.9, 1.85), 4, .5, .075) for a, c in krawedzie(r_)]
ZAJ = unary_union([JEZ, CHOD, PGR, ZWIR, PLA, HD, RZEKA, BO]); trawa(LAD.intersection(TER).difference(ZAJ)); dno(sbox(130, 308, 290, 980)); print('teren', len(Q), flush=True)
# ================= stanica wędkarska =================
def tab(n, x, y, a, w, h, z0=1.0, kol=(.45, .3, .2)):
    with ramka(x, y, G(x, y), a): [box('deck', -.05, .05, s * w * .42 - .05, s * w * .42 + .05, -.2, z0 + h + .1, kol, dens=.3) for s in (-1, 1)]; obraz(n, [(.065, -w / 2, z0), (.065, w / 2, z0), (.065, w / 2, z0 + h), (.065, -w / 2, z0 + h)], (1, 0, 0)); box('deck', .03, .06, -w / 2 - .04, w / 2 + .04, z0 - .04, z0 + h + .04, kol, 'r', dens=.3)
def chata(x, y, a, L=12, W=6.4):
    """drewniany domek wędkarzy: bale, weranda, zielony dach"""
    z = G(x, y) + .25; B_ = (.95, .62, .40)
    with ramka(x, y, z, a):
        P4 = [(-L / 2, -W / 2), (L / 2, -W / 2), (L / 2, W / 2), (-L / 2, W / 2)]; box('plaster', -L / 2 - .1, L / 2 + .1, -W / 2 - 2.6, W / 2 + .1, -1.2, 0, (.6, .6, .58), 'd', dens=.5); box('deck', -L / 2, L / 2, -W / 2 - 2.5, -W / 2, -.02, .04, (.9, .66, .46), 'd', dens=.8)
        for k in range(4):
            p, e = P4[k], P4[(k + 1) % 4]; w = math.dist(p, e)
            with na_krawedzi(p, e, 0):
                okna(w, 0, 2.7, 'deck', B_, b=3, lo=.95, hi=2.1, swieci=.9, detale=False)
                for zz in np.arange(.16, 2.6, .24): q('deck', [(SW - .05, 0, zz), (SW - .05, w, zz), (SW, w, zz + .1), (SW, 0, zz + .1)], (-1, 0, .5), tuple(.85 * v for v in B_), dens=.2) if not .85 < zz < 2.15 else None
                if k == 0: box('deck', SW - .07, SW, w / 2 - .5, w / 2 + .5, 0, 2.1, (.28, .17, .10), 'r', dens=.6); obraz('pzw', [(SW - .08, w / 2 + 2.0, 2.2), (SW - .08, w / 2 - 2.0, 2.2), (SW - .08, w / 2 - 2.0, 3.25), (SW - .08, w / 2 + 2.0, 3.25)], (-1, 0, 0), 'obraz'); light((SW - .8, w / 2, 3.4), (.4, 0, -1), .2, .2, (1, .8, .55), 120)
        with na_krawedzi(P4[0], P4[1], 0): dach(L, W, 2.7, 1.9, 'deck', B_, (.34, .52, .36, 1), True, .5, .5, 1)
        polac((-L / 2 - .4, -W / 2 - 2.7, 2.25), (L / 2 + .4, -W / 2 - 2.7, 2.25), (L / 2 + .4, -W / 2, 2.95), (-L / 2 - .4, -W / 2, 2.95), (.34, .52, .36, 1)); [box('deck', u - .07, u + .07, -W / 2 - 2.5, -W / 2 - 2.36, 0, 2.3, (.8, .55, .36), 'ud', dens=.5) for u in np.linspace(-L / 2, L / 2, 5)]
        for u in (-3.6, 3.6): light((u, -W / 2 - 1.2, 2.1), None, .15, .15, (1, .72, .42), 200); tube('glow', [(u, -W / 2 - 1.2, 2.3), (u, -W / 2 - 1.2, 2.2), (u, -W / 2 - 1.2, 2.08)], [.04, .1, .03], (1, .76, .46, 1.5), 8, 0)
        for u in (-4.2, 3.2): box('deck', u, u + 1.6, -W / 2 - 1.7, -W / 2 - .95, .72, .78, (.85, .6, .4), dens=.6); [box('deck', u, u + 1.6, -W / 2 - v - .15, -W / 2 - v + .15, .42, .47, (.85, .6, .4), dens=.5) for v in (.6, 2.05)]
chata(216, 691, pi / 2)
def krypa(x, y, a, kol):      # łódka wędkarska dnem do góry na kozłach
    with ramka(x, y, G(x, y), a):
        n = 9; X = np.linspace(-2.1, 2.1, n); S_ = [(.62 * (1 - max(0, (u - .4) / 1.75) ** 2.2), .40 - .10 * max(0, (u - .6) / 1.5) ** 2) for u in X]
        for i in range(n - 1):
            (w0, h0), (w1, h1) = S_[i], S_[i + 1]; w0, w1 = max(.03, w0), max(.03, w1); A_ = [(X[i], -w0, .45), (X[i], -w0 * .72, .45 + h0), (X[i], 0, .5 + h0), (X[i], w0 * .72, .45 + h0), (X[i], w0, .45)]; B_ = [(X[i + 1], -w1, .45), (X[i + 1], -w1 * .72, .45 + h1), (X[i + 1], 0, .5 + h1), (X[i + 1], w1 * .72, .45 + h1), (X[i + 1], w1, .45)]
            for j, nn in enumerate(((0, -1, .3), (0, -.2, 1), (0, .2, 1), (0, 1, .3))): q('deck', [A_[j], B_[j], B_[j + 1], A_[j + 1]], nn, kol, dens=.6)
        q('deck', [(X[0], -.62, .45), (X[0], .62, .45), (X[0], .45, .85), (X[0], -.45, .85)], (-1, 0, 0), tuple(.8 * v for v in kol), dens=.6)
        for u in (-1.2, 1.1): box('deck', u - .06, u + .06, -.8, .8, .34, .45, (.6, .45, .32), dens=.4); [box('deck', u - .05, u + .05, s * .7 - .05, s * .7 + .05, 0, .36, (.6, .45, .32), dens=.3) for s in (-1, 1)]
for k, c in enumerate([(.35, .75, .45), (.9, .85, .75), (.35, .5, .8), (.8, .35, .25), (.55, .6, .55)]): krypa(209.5 + k * 2.1, 668.5, pi / 2 + .05 * (k % 2), c)
tab('pzw', 204.5, 684.5, pi, 2.2, .6, 1.2); tab('lowisko', 230, 684.5, 0, 1.3, .85, 1.0)
for x, y, a in ((226, 672, .6), (228, 676, -.4), (222, 670.5, 1.8)): lawka(x, y, G(x, y) + .02, a)
for k in range(12): t = k * .5236; tube('plaster', [(224 + .75 * cos(t), 674 + .75 * sin(t), G(224, 674) - .05), (224 + .75 * cos(t), 674 + .75 * sin(t), G(224, 674) + .12), (224 + .75 * cos(t), 674 + .75 * sin(t), G(224, 674) + .24)], [.17, .17, .06], (.5, .5, .48), 7, .4)      # palenisko
for k in range(5): t = k * 1.256; tube('deck', [(224 + .5 * cos(t), 674 + .5 * sin(t), G(224, 674) + .04), (224, 674, G(224, 674) + .42)], .05, (.22, .16, .12), 6, .4)
with ramka(212, 677, G(212, 677), 0):      # stojak z siecią
    [tube('deck', [(u, 0, -.2), (u, 0, 2.0)], .05, (.6, .45, .32), 6, .3) for u in (-2, 2)]; tube('deck', [(-2.1, 0, 1.95), (2.1, 0, 1.95)], .04, (.6, .45, .32), 6, .3)
    for k in range(21): u = -1.95 + k * .195; tube('metal', [(u, 0, 1.93), (u + .05 * sin(k), .05, .35 + .15 * sin(k * .7))], .006, (.35, .5, .42), 3, .05)
    for k in range(9): z_ = 1.8 - k * .18; tube('metal', [(-1.95, 0, z_), (0, .03, z_ - .12), (1.95, 0, z_)], .005, (.35, .5, .42), 3, .05)
toaleta(209, 700.5, 0, (.06, .34, .18)); lampa(205, 676, 0, 6, (1, .78, .5), 3200, 1.0); print('stanica', len(Q), flush=True)
# ================= domy, płoty, latarnie =================
domy(); BUDT = unary_union(BUD); PR = [LineString(q['p']) for q in D['inne'] if q['k'] == 'pier' and TER.contains(LineString(q['p'])) and LineString(q['p']).centroid.y > 330]; WOLNE = TER.difference(unary_union([JEZ, PGR, HD, ZWIR, PLA, RZEKA, STAN, BO]).buffer(.3))
for l in nazw + [LineString(r['p']) for r in D['dro'] if r['k'] == 'service' and not r['n'] and LineString(r['p']).length > 45]: l = l.intersection(TER.buffer(-3)); [(ploty_ulicy(k, 3.7 if k.length > 170 else 3.0), lampy_ulicy(k)) for k in getattr(l, 'geoms', [l]) if k.geom_type == 'LineString' and k.length > 24]
for a, b in zip(list(STAN.exterior.coords)[:-1], list(STAN.exterior.coords)[1:]):
    if a[0] == b[0] == 236 or max(a[0], b[0]) == min(a[0], b[0]) == 206: continue
    n = 6; [siatka((a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n), (a[0] + (b[0] - a[0]) * (i + 1) / n, a[1] + (b[1] - a[1]) * (i + 1) / n), 1.5) for i in range(n)]
# ================= pomosty i łodzie =================
DOJ = []
for i, l in enumerate(PR):
    c = [tuple(p) for p in l.coords]; k = min((c[0], c[-1]), key=lambda p: LAD.distance(Point(p))); lad = nearest_points(Point(k), LAD.buffer(-1.2))[1]; c = c if k == c[-1] else c[::-1]; glowa = l.length < 9 and any(o is not l and o.distance(l) < .3 for o in PR)
    if not glowa and math.dist(k, (lad.x, lad.y)) > .3: c = c + [(lad.x, lad.y)]
    pomost(c, 1.9 if glowa else 1.4 + .3 * (i % 2), .55, los.choice([(.95, .72, .52), (.70, .66, .60), (.82, .60, .42)]), 3.0, .0 if l.length > 20 else .03 * (i % 3)); DOJ.append(LineString(c).buffer(.95 if glowa else .75, join_style='mitre'))
POMP = unary_union(DOJ) if DOJ else Polygon(); wol = lambda x, y, r=1.5: RZEKA.contains(Point(x, y)) and RZEKA.boundary.distance(Point(x, y)) > r
for l in PR:
    if l.length < 9: continue
    a, b = l.coords[0], l.coords[-1]; k = math.atan2(b[1] - a[1], b[0] - a[0])
    for t in np.arange(.2, .9, 4.6 / l.length):
        for s in (-1, 1):
            m = l.interpolate(t, True); x, y = m.x - s * 2.4 * sin(k), m.y + s * 2.4 * cos(k)
            if wol(x, y, 2.2) and POMP.distance(Point(x, y)) > 1.4 and all(math.dist((x, y), o['p'][:2]) > 5.2 for o in OBI) and los.random() < .62: OBI.append(dict(t=los.choice(['lodka', 'lodka', 'lodkap', 'zagl'] if l.length > 25 else ['lodka', 'lodka', 'lodkap']), p=[round(x, 3), round(y, 3), .02], a=round(k + los.uniform(-.08, .08), 4), c=los.choice([[.05, .16, .30], [.42, .03, .03], [.70, .71, .70], [.20, .30, .12]])))
print('pomosty', len(PR), len(OBI), len(Q), flush=True)
for n_, x, y, a in (('uretman', 176, 446, 0), ('uzdroj', 172, 437, pi / 2), ('uretman', 156, 733, 0)): znak(x, y, a, [(n_, 1.0, .24)], 2.3)
for _ in range(60):      # auta przy domach
    b = los.choice(BUD); c = b.centroid; l = min((k for k in nazw), key=lambda k: k.distance(c)); d = l.distance(c)
    if not 9 < d < 26 or not TER.buffer(-4).contains(c) or b.area < 50 or len([o for o in OBI if o['t'] in ('hatch', 'suv', 'kombi')]) > 16: continue
    p = l.interpolate(l.project(c)); u = ((c.x - p.x) / d, (c.y - p.y) / d); r0 = c.distance(b.exterior); X, Y = p.x + u[0] * 6.6 - u[1] * 5, p.y + u[1] * 6.6 + u[0] * 5; P_ = Point(X, Y).buffer(2.3)
    if not HD.intersects(P_) and not JEZ.intersects(Point(X, Y).buffer(1.6)) and not RZEKA.intersects(P_) and all(math.dist((X, Y), o['p'][:2]) > 6 for o in OBI): zaparkuj(X, Y, math.atan2(u[1], u[0]) + pi * (los.random() < .5))
# ================= zieleń =================
ZA = unary_union([JEZ, CHOD, PGR, ZWIR, PLA, HD, RZEKA, STAN, BO]).buffer(1.6); LA = [Polygon(p).buffer(0) for p in D['las']]; nl = las(LA, ZA, 80, 24, .2); ogrody(330, ZA.buffer(.4), TER.buffer(-3)); nt = brzeg(sbox(150, 309, 290, 979), 2.6, unary_union([POMP, PLA.buffer(2), sbox(236, 664, 244, 672)]))
for s in np.arange(0, 700, 13):      # wierzby i olchy przy samej wodzie
    br_ = RZEKA.boundary.intersection(sbox(150, 330, 290, 970)); p = br_.interpolate(s + los.uniform(-4, 4)); x, y = p.x - los.uniform(3, 8), p.y
    if s < br_.length and not ZA.contains(Point(x, y)) and los.random() < .6: drzewo(x, y, g1(x, y), los.uniform(6, 11), 18)
print('zieleń', nl, nt, len(Q), flush=True)
# ================= dane dla gry =================
WODA = RZEKA.difference(POMP); OBSZ = unary_union([LAD, POMP]).intersection(TER); NAWY = [(CHOD, 2), (PLA, 6), (JEZ, 1), (PGR, 6), (ZWIR, 6), (POMP, 4)]; KOR_ = PODJ = Polygon(); CZYSTE = unary_union([TRASA.buffer(2.0), POMP] + [l.buffer(1.5) for l in DR_])
SO = list(np.linspace(8, TRASA.length - 8, 22)); SZER = lambda s: 12; MAPA = [XG[0], YG[0], XG[1], YG[1]]; META = dict(miejsce=['Stanica PZW', [172, 687, round(math.radians(95), 3)]])
NAPISY = [('Retmańska', 176, 580, 82, 11), ('Stanica PZW', 222, 690, 0, 10), ('Zdrojowa', 60, 440, 8, 10)]
