# Narvil: hotel w lesie nad Narwią i droga do niego z miasta ulicą Rybaki. Bryły z obrysów mapy, wygląd ze zdjęć: rdzawa stal, białe zastrzały na szkle, trawa na dachu.
XG, YG = (-600, 200), (-1960, -290); HZ = 23.6
SP5 = Point(-424, -1727); TRASA = LineString([(170, -290), (131, -417), (121, -445), (92, -549), (89, -592), (84, -643), (52, -782), (-15, -953), (-78, -1336), (-138, -1476), (-139, -1489), (-170, -1542), (-179, -1566), (-189, -1612), (-194, -1627), (-220, -1617), (-226, -1612), (-231, -1604), (-255, -1619), (-267, -1623), (-277, -1623), (-308, -1613), (-373, -1591), (-388, -1586), (-404, -1639), (-414, -1665), (-425, -1700), (-436, -1722)])
def SZWY(X, Y, z, w):      # styk z miastem na y = -290
    m = miasto_z(X, 0); k = gladko((Y + 350) / 60) * np.where(X < _i['x'], 0, 1); return z * (1 - k) + m * k
_h = lambda *n: unary_union([BUD[NR[i]] for i in n]); HOTEL = _h(181, 186, 183, 184, 178, 25, 27); STAW = Polygon([(-489.4, -1691.6), (-474, -1694), (-466, -1703), (-468, -1713), (-478.2, -1718.5), (-490, -1720), (-497.9, -1715.6), (-500, -1704)]).buffer(2.5).buffer(-1)
TEREN_H = HOTEL.convex_hull.union(sbox(-505, -1762, -395, -1690)).buffer(9); PARK = Polygon([(-476.6, -1867.6), (-492.2, -1825.7), (-553.1, -1807.9), (-563.6, -1843.3)])
PLASKO += [(TEREN_H, HZ, 26), (BUD[NR[193]].buffer(1.5), HZ, 9), (PARK.buffer(2), HZ + .2, 18), (LineString([(-404, -1639), (-414, -1665), (-425, -1700)]).buffer(6), lambda x, y: np.interp(y, [-1700, -1639], [HZ, 24.6]), 10), (STAW, HZ - .75, 2.6)]
def ZNAKI(): im, d = _im(440, 120, (96, 40, 18)); _txt(d, 440, 14, 'NARVIL', 78, (255, 246, 226)); _wstaw('narvil', im)
# ==== SCENA
from math import sin, cos, pi
KORT, KORC, BIEL_, CIEM_, CZERW = (.74, .33, .17), (.46, .20, .11), (1.5, 1.5, 1.46), (.07, .075, .08), (.62, .10, .08)
JEZ = unary_union([dr('residential', 'tertiary', 'living_street', 'unclassified', 'service', 'track'), TRASA.buffer(2.7)]).difference(RZEKA); HD = unary_union([b.buffer(.1) for b in BUD]); RONDO = Point(-424, -1727).buffer(13.5); PLACK = Polygon([(-436, -1706), (-412, -1712), (-402, -1728), (-407, -1739), (-420, -1746), (-434, -1739), (-447, -1733), (-446, -1716)]).union(RONDO).difference(HD); KLOMB = shapely.affinity.scale(Point(-424, -1727).buffer(1), 6.2, 4.4)
KOSTKA = PLACK.union(LineString([(-414, -1665), (-425, -1700), (-428, -1712)]).buffer(3)).difference(KLOMB); ASF = JEZ.difference(unary_union([KOSTKA, KLOMB, HD])).union(PARK.difference(HD)); CHOD = TRASA.intersection(sbox(-240, -1650, 400, -290)).parallel_offset(4.6, 'left').buffer(.8, cap_style='flat').union(dr('footway', 'path')).difference(unary_union([ASF.buffer(.05), KOSTKA, HD, RZEKA, KLOMB]))
TARAS = unary_union([STAW.buffer(3.4).difference(STAW).intersection(sbox(-520, -1722, -486, -1684)), LineString([(-345, -1800), (-341, -1815), (-343, -1832)]).buffer(3.2), LineString([(-352, -1768), (-350, -1780), (-352, -1790)]).buffer(3)]).difference(unary_union([ASF, HD])); DZIED = Polygon([(-419.2, -1823.1), (-469.7, -1807.0), (-458.8, -1772.6), (-407.4, -1788.9)]).buffer(.2)
L1, L2 = LAD.intersection(TER).intersection(BLISKO), LAD.difference(BLISKO); tw = unary_union([ASF, KOSTKA, CHOD, TARAS, KLOMB, STAW])
ukladaj(ASF.intersection(BLISKO), 'asphalt', (1.35, 1.35, 1.38), 5, 1.0); ukladaj(ASF.difference(BLISKO).intersection(TER), 'asphalt', (1.4, 1.38, 1.35), 7, .5); ukladaj(KOSTKA, 'cobble', (1.25, 1.18, 1.08), 3, 1.2, .01, .05); ukladaj(CHOD, 'paving', (1.1, 1.05, 1.0), 4, .7, .08, 0, True); ukladaj(TARAS, 'deck', (.95, .34, .26), 2.4, 1.1, .16, .06, True); ukladaj(KLOMB, 'grass', (.5, .42, .30), 2, 1, .25, 0, True)
ukladaj(STAW.buffer(.3), 'piach', (.55, .5, .42), 2.5, .8); ukladaj(L1.difference(tw), 'grass', ZIE, 6, .7, .03, .1); ukladaj(L2.difference(tw), 'grass', (.62, .68, .50), 16, .3, .02, .12); ukladaj(RZEKA.intersection(sbox(-260, -2000, 480, -290)).intersection(RZEKA.boundary.buffer(26)), 'piach', (.7, .64, .52), 9, .3)
def woda(P_, z, d=30, kol=(1, 1, 1)):
    x0, y0, x1, y1 = P_.bounds
    for gx in np.arange(math.floor(x0 / d) * d, x1, d):
        for gy in np.arange(math.floor(y0 / d) * d, y1, d):
            c = P_.intersection(sbox(gx, gy, gx + d, gy + d))
            for h in getattr(c, 'geoms', [c]):
                if h.geom_type != 'Polygon' or h.area < .05: continue
                e = list(shapely.geometry.polygon.orient(h).exterior.coords)[:-1]
                for e in ([e] if len(e) == 4 and h.convex_hull.area - h.area < .01 else [list(t.exterior.coords)[:3] for t in shapely.constrained_delaunay_triangles(h).geoms]): e = (e + [e[2]])[:4]; q('water', [(*p[:2], z) for p in e], (0, 0, 1), kol, dens=0)
WODA_G = RZEKA.buffer(1.2).intersection(sbox(-300, -2100, 470, -290)); woda(WODA_G, 0, 60); woda(STAW.buffer(.6), HZ - .28, 12)
print('teren', len(Q), flush=True)
# ================= hotel =================
def krawedzie(P_, tol=.35):
    P_ = shapely.geometry.polygon.orient(P_.simplify(tol))
    for r_ in (P_.exterior, *P_.interiors): c = list(r_.coords); yield from ((a, b) for a, b in zip(c, c[1:]) if math.dist(a, b) > .15)
def plyta(P_, z, mat, col, dn=.35, gora=True, d=9):
    x0, y0, x1, y1 = P_.bounds
    for gx in np.arange(math.floor(x0 / d) * d, x1, d):
        for gy in np.arange(math.floor(y0 / d) * d, y1, d):
            c = P_.intersection(sbox(gx, gy, gx + d, gy + d))
            for h in getattr(c, 'geoms', [c]):
                if h.geom_type != 'Polygon' or h.area < .02: continue
                for t in shapely.constrained_delaunay_triangles(shapely.geometry.polygon.orient(h.simplify(.03))).geoms: e = list(t.exterior.coords)[:3]; q(mat, [(*p[:2], z(*p[:2]) if callable(z) else z) for p in e + [e[2]]], (0, 0, 1 if gora else -1), col, dens=dn)
def pas(P_, z0, z1, mat, col, dn=.5, gora=False, dol=False):
    for a, b in krawedzie(P_, .05): q(mat, [(*a, z0), (*b, z0), (*b, z1), (*a, z1)], (b[1] - a[1], a[0] - b[0], 0), col, dens=dn)
    if gora: plyta(P_, z1, mat, col, dn)
    if dol: plyta(P_, z0, mat, col, dn, False)
def szyba(u0, u1, z0, z1, lit, pok=5, cie=.7, sklep=0, x=SW): q('glass', [(x, u0, z0), (x, u1, z0), (x, u1, z1), (x, u0, z1)], (-1, 0, 0), (lit, (pok + .5) / 16, cie, sklep), [(0, 0), (u1 - u0, 0), (u1 - u0, z1 - z0), (0, z1 - z0)], (u1 - u0, z1 - z0), 0)
los = random.Random(5); swieci = lambda p=.42: los.uniform(.3, .9) if los.random() < p else .02
def e_kort(w, z0, fl):      # rdzawa blacha, małe kwadratowe okna, pionowe felce
    H = 3.25; DET[0] = False
    if w < 1.8: q('metal', [(SW, 0, z0 - 1), (SW, w, z0 - 1), (SW, w, z0 + fl * H + .6), (SW, 0, z0 + fl * H + .6)], (-1, 0, 0), KORT, dens=.4); return
    m = max(1, round(w / 2.7)); b = w / m
    for f in range(fl):
        for i in range(m):
            c = (i + .5) * b; r = .5 if (i * 7 + f * 3) % 5 else .72; zz = z0 + f * H; k = los.uniform(.82, 1.12); window(1, i * b, i * b + b, zz, zz + H, c - r, c + r, zz + 1.0, zz + 1.0 + 2 * r, 'metal', tuple(v * k for v in KORT), False, swieci(), 5 + los.randrange(3), los.choice([.95, .8, .7]), dep=.18)
            box('metal', SW - .035, SW, i * b - .012, i * b + .012, zz, zz + H, KORC, 'rud', dens=.25)
    q('metal', [(SW, 0, z0 - 1), (SW, w, z0 - 1), (SW, w, z0), (SW, 0, z0)], (-1, 0, 0), KORC, dens=.3); box('metal', SW - .12, SW + .3, 0, w, z0 + fl * H, z0 + fl * H + .6, KORC, 'd', dens=.35)
def e_biala(w, z0, fl):      # dziedziniec: białe ramy, szkło od podłogi, ciemnoczerwone płyciny
    H = 3.25; m = max(1, round(w / 3.4)); b = w / m; q('plaster', [(SW + .3, 0, z0 - 1), (SW + .3, w, z0 - 1), (SW + .3, w, z0 + .1), (SW + .3, 0, z0 + .1)], (-1, 0, 0), BIEL_, dens=.4)
    if w < 1.8: q('plaster', [(SW, 0, z0), (SW, w, z0), (SW, w, z0 + fl * H + .5), (SW, 0, z0 + fl * H + .5)], (-1, 0, 0), BIEL_, dens=.4); return
    for f in range(fl):
        zz = z0 + f * H; box('plaster', SW, SW + .3, 0, w, zz - .16, zz + .16, BIEL_, 'r', dens=.4)
        for i in range(m):
            u = i * b; k = u + b * (.30 if (i + f) % 2 else .70); a, c, d, e = (u, k, k, u + b) if (i + f) % 2 else (k, u + b, u, k); q('metal', [(SW + .24, a, zz + .16), (SW + .24, c, zz + .16), (SW + .24, c, zz + H - .16), (SW + .24, a, zz + H - .16)], (-1, 0, 0), CZERW, dens=.5); szyba(d, e, zz + .16, zz + H - .16, swieci(.5), 5 + los.randrange(3), los.choice([.95, .8]), 0, SW + .26); box('metal', SW + .1, SW + .13, d, e, zz + .2, zz + 1.05, (.5, .52, .54), 'r', dens=.3) if f and los.random() < .5 else None
    for i in range(m + 1): u = min(max(i * b, .1), w - .1); box('plaster', SW, SW + .3, u - .1, u + .1, z0, z0 + fl * H, BIEL_, 'rud', dens=.4)
    box('plaster', SW - .1, SW + .3, 0, w, z0 + fl * H - .16, z0 + fl * H + .55, BIEL_, 'd', dens=.4)
def wentylacja(P_, z, n):
    x0, y0, x1, y1 = P_.bounds; k = 0
    while n and k < 400:
        k += 1; x, y = los.uniform(x0, x1), los.uniform(y0, y1)
        if not P_.buffer(-2.6).contains(Point(x, y)): continue
        n -= 1
        with ramka(x, y, z, los.choice([.31, .31 + pi / 2])): box('metal', -1.6, 1.6, -.7, .7, .3, 1.7, (.95, .97, 1.0), 'd', dens=.4); tube('metal', [(1.6, 0, 1.0), (2.8, 0, 1.0), (3.2, 0, .8), (3.3, 0, -.1)], .3, (1.0, 1.02, 1.05), 8, .3); [tube('metal', [(-1.1 + i * 1.1, 0, 1.7), (-1.1 + i * 1.1, 0, 2.2)], .28, (.8, .82, .85), 8, .3) for i in range(3)]
P1 = BUD[NR[181]]; inne = lambda i, m, r=1.4: any(BUD[NR[k]].distance(m) < r for k in (181, 186, 183, 184, 178, 25, 27) if k != i)
for i, fl in ((181, 4), (25, 3), (27, 3), (178, 1)):
    P_ = BUD[NR[i]]; fl_ = fl
    for a, b in krawedzie(P_, .5):
        w = math.dist(a, b); m = Point((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); n = ((b[1] - a[1]) / w, (a[0] - b[0]) / w); przed = Point(m.x + n[0] * 1.2, m.y + n[1] * 1.2)
        with na_krawedzi(a, b, HZ):
            if inne(i, przed, .4) and fl < 3: sciana(w, fl * 3.25 + .5, 'metal', KORT)
            elif DZIED.contains(przed): e_biala(w, 0, fl_)
            elif n[1] < -.6 and w > 9 or n[0] > .8 and w > 12: e_biala(w, 0, fl_)
            else: e_kort(w, 0, fl_)
    zt = HZ + fl * 3.25 + .3; plyta(P_, zt, 'metal', (.33, .33, .34), .25); wentylacja(P_, zt, {181: 13, 25: 2, 27: 1}.get(i, 0))
DET[0] = True; print('hotel', len(Q), flush=True)
# --- hala: szklane ściany pod siatką białych zastrzałów, biały pas, pnącza i trawiasty dach opadający na zachód ---
P2 = BUD[NR[186]]; HH = lambda x, y=0: HZ + float(np.interp(x, [-506, -470, -425, -400], [4.3, 5.6, 7.2, 7.6]))
obw = [(a, b) for a, b in krawedzie(P2, .25)]; nr_ = 0
for a, b in obw:
    w = math.dist(a, b); m = Point((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); n = ((b[1] - a[1]) / w, (a[0] - b[0]) / w); prz = Point(m.x + n[0] * 1.5, m.y + n[1] * 1.5); za, zb = HH(*a) - HZ, HH(*b) - HZ; ods = not inne(186, prz, .5)
    with na_krawedzi(a, b, HZ):      # y = 0 przy b
        if not ods: q('metal', [(SW, 0, -1), (SW, w, -1), (SW, w, za), (SW, 0, zb)], (-1, 0, 0), KORT, dens=.4); continue
        q('plaster', [(SW, 0, -1), (SW, w, -1), (SW, w, .25), (SW, 0, .25)], (-1, 0, 0), (.5, .5, .5), dens=.4); k_ = max(1, round(w / 3)); f = lambda y: zb + (za - zb) * y / w
        for i in range(k_): u0, u1 = i * w / k_, (i + 1) * w / k_; t = min(f(u0), f(u1)) - 1.15; szyba(u0, u1, .25, t, los.uniform(.75, 1.0), los.choice([1, 5, 7, 1]), .95, 1, SW + .32); q('metal', [(SW + .33, u0, t - .02), (SW + .33, u1, t - .02), (SW + .33, u1, f(u1) - 1.0), (SW + .33, u0, f(u0) - 1.0)], (-1, 0, 0), CIEM_, dens=.3); light((SW - .1, (u0 + u1) / 2, t * .5), (-1, 0, -.3), w / k_ * .9, t * .7, (1, .70, .40), 46 * w / k_)
        k_ = max(1, round(w / 1.55)); d = w / k_
        for i in range(k_):      # zastrzały: nierówne trójkąty i romby
            s = los.uniform(-.28, .28) * d; u0, u1 = i * d, (i + 1) * d; tz = lambda u: f(u) - 1.0
            pr = [((u0, .2), (u0 + d * .5 + s, tz(u0 + d * .5))), ((u0 + d * .5 + s, tz(u0 + d * .5)), (u1, .2))] if (i + nr_) % 3 else [((u0, .2), (u1, tz(u1) * .62)), ((u1, tz(u1) * .62), (u0 + d * .3, tz(u0)))]
            for (ya, zz0), (yb, zz1) in pr: tube('metal', [(SW + .08, min(max(ya, 0), w), zz0), (SW + .08, min(max(yb, 0), w), zz1)], .085, (1.75, 1.75, 1.72), 4, .35)
        nr_ += 1; q('plaster', [(SW - .25, 0, zb - 1.05), (SW - .25, w, za - 1.05), (SW - .25, w, za - .25), (SW - .25, 0, zb - .25)], (-1, 0, 0), BIEL_, dens=.6); q('plaster', [(SW - .25, 0, zb - 1.05), (SW + .33, 0, zb - 1.05), (SW + .33, w, za - 1.05), (SW - .25, w, za - 1.05)], (0, 0, -1), BIEL_, dens=.4); q('plaster', [(SW - .25, 0, zb - .25), (SW + .6, 0, zb - .25), (SW + .6, w, za - .25), (SW - .25, w, za - .25)], (0, 0, 1), BIEL_, dens=.3)
        for i in range(max(2, round(w * 1.9))):      # pnącza schodzące z dachu na biały pas
            u = los.uniform(0, w); c = los.choice([(.07, .11, .04), (.09, .12, .04), (.20, .05, .04), (.12, .13, .05)]); kepa((SW - .22 + los.uniform(0, .3), u, f(u) - los.uniform(-.25, .55)), los.uniform(.28, .52), (-1, 0, .35), c, 1)
P2w = P2.buffer(-.45); plyta(P2w, lambda x, y: HH(x, y) - .06, 'grass', (.72, .74, .42), .5, True, 5)
for _ in range(900):
    x, y = los.uniform(-506, -391), los.uniform(-1767, -1726)
    if P2w.contains(Point(x, y)): a = los.uniform(0, 6.28); kepa((x, y, HH(x, y) + .1), los.uniform(.22, .42), (cos(a), sin(a), .15), los.choice([(.13, .15, .055), (.17, .16, .07), (.10, .13, .05)]), 1, (0, 0, 1), (0, 0, 1), .3)
print('hala', len(Q), flush=True)
# --- wejście: biały zaokrąglony daszek nad wysokim szkłem ---
WX, WY = -415.8, -1742.6
def krag_(r, n=40, x=WX, y=WY): return [(x + r * cos(2 * pi * k / n), y + r * sin(2 * pi * k / n)) for k in range(n)]
with ramka(WX, WY, HZ, 0):
    pr = [(6.3, 4.3), (7.6, 4.38), (8.05, 4.75), (8.1, 5.4), (7.8, 6.2), (7.2, 6.75), (6.2, 6.95), (0, 7.05)]; n = 40
    for (r0, z0), (r1, z1) in zip(pr, pr[1:]):
        for k in range(n):
            a, b = 2 * pi * k / n, 2 * pi * (k + 1) / n; m = (a + b) / 2; nn = ((z1 - z0), (r0 - r1)); f = lambda a: tuple(Vector((nn[0] * cos(a), nn[0] * sin(a), nn[1])).normalized()); q('plaster', [(r0 * cos(a), r0 * sin(a), z0), (r0 * cos(b), r0 * sin(b), z0), (r1 * cos(b), r1 * sin(b), z1), (r1 * cos(a), r1 * sin(a), z1)], f(m), (1.6, 1.6, 1.56), dens=.7, ns=[f(a), f(b), f(b), f(a)])
    for k in range(n): a, b = 2 * pi * k / n, 2 * pi * (k + 1) / n; q('plaster', [(0, 0, 4.3), (6.3 * cos(a), 6.3 * sin(a), 4.3), (6.3 * cos(b), 6.3 * sin(b), 4.3), (0, 0, 4.3)], (0, 0, -1), (1.5, 1.45, 1.35), dens=.5)
    for r, m in ((5.6, 14), (3.0, 7)):
        for k in range(m): a = 2 * pi * (k + .5) / m; x, y = r * cos(a), r * sin(a); q('glow', [(x - .11, y - .11, 4.285), (x + .11, y - .11, 4.285), (x + .11, y + .11, 4.285), (x - .11, y + .11, 4.285)], (0, 0, -1), (1, .86, .62, 1.6), dens=0); light((x, y, 4.2), (0, 0, -1), .2, .2, (1, .82, .58), 85)
    for k in range(9): a = 2 * pi * (k + .5) / 9; tube('metal', [(6.7 * cos(a), 6.7 * sin(a), 0), (6.7 * cos(a), 6.7 * sin(a), 4.35)], .11, (1.5, 1.5, 1.46), 8, .4)
kr = krag_(4.9, 18)
for k, (a, b) in enumerate(zip(kr, kr[1:] + kr[:1])):
    w = math.dist(a, b); m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    if P2.contains(Point(m)): continue
    with na_krawedzi(a, b, HZ): szyba(.05, w - .05, .02, 4.3, 1.0, 5 + 2 * (k % 2), .95, 1); [box('metal', SW - .05, SW + .03, y - .035, y + .035, 0, 4.3, (.6, .62, .64), 'rud', dens=.35) for y in (0, w / 2, w)]; box('metal', SW - .05, SW + .03, 0, w, 2.35, 2.45, (.6, .62, .64), 'r', dens=.35); [tube('metal', [(SW - .12, w / 2 + s * .12, .85), (SW - .12, w / 2 + s * .12, 1.55)], .02, (1.2, 1.2, 1.2), 5, .3) for s in (-1, 1)]; light((SW - .1, w / 2, 1.9), (-1, 0, -.35), w * .9, 3, (1, .72, .42), 150)
# --- dwa skrzydła z zaokrąglonym końcem: grube białe stropy, ciemne szkło, barierki ---
for i, fl in ((183, 3), (184, 2)):
    P_ = BUD[NR[i]]; WL = P_.buffer(1.35).difference(_h(181, 186).buffer(.3)); WL = max(getattr(WL, 'geoms', [WL]), key=lambda g_: g_.area); H = 3.2
    for f in range(fl + 1): z = HZ + f * H; pas(WL, z - (.42 if f else 1.0), z + .02, 'plaster', (1.55, 1.55, 1.52), .6, True, f > 0)
    for a, b in krawedzie(P_, .3):
        w = math.dist(a, b); m = Point((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        if _h(181, 186).distance(m) < .6: continue
        k_ = max(1, round(w / 1.9))
        for f in range(fl):
            with na_krawedzi(a, b, HZ + f * H):
                for j in range(k_): u0, u1 = j * w / k_, (j + 1) * w / k_; szyba(u0, u1, .03, H - .42, swieci(.45) if f else los.uniform(.5, .95), 5 + los.randrange(4), los.choice([.95, .85, .7]), 0 if f else 1); box('metal', SW - .06, SW, u0 - .03, u0 + .03, .02, H - .42, (.09, .09, .10), 'rud', dens=.3)
    ring = list(WL.exterior.segmentize(2.4).coords)
    for f in range(1, fl):
        z = HZ + f * H
        for a, b in zip(ring, ring[1:]):
            if math.dist(a, b) > .3: tube('metal', [(*a, z + 1.05), (*b, z + 1.05)], .028, (1.1, 1.12, 1.14), 5, .3); q('metal', [(*a, z + .12), (*b, z + .12), (*b, z + .16), (*a, z + .16)], (b[1] - a[1], a[0] - b[0], 0), (1, 1.02, 1.04), dens=.2); tube('metal', [(*a, z), (*a, z + 1.05)], .022, (1.1, 1.12, 1.14), 4, .25); tube('metal', [(*a, z + .6), (*b, z + .6)], .012, (.8, .9, .95), 3, .2)
    for p in ring[::2]: tube('metal', [(*p, HZ), (*p, HZ + fl * H - .4)], .09, KORT, 7, .35)
    wentylacja(P_, HZ + fl * H, 3)
# --- drewniana pergola w łuku przed skrzydłem od strony rzeki ---
PERG = [(-341 + 9 * cos(t), -1816 + 15 * sin(t)) for t in np.linspace(-1.1, 1.1, 12)]; ORA = (1.7, .78, .34)
for k, (x, y) in enumerate(PERG):
    z = g1(x, y); a = math.atan2(y + 1816, x + 341)
    with ramka(x, y, z, a):
        for s in (-1.3, 1.3): box('deck', s - .08, s + .08, -.08, .08, -.3, 2.85, ORA, 'd', dens=.5)
        box('deck', -1.8, 1.8, -.06, .06, 2.72, 2.95, ORA, dens=.5)
    if k:
        x0, y0 = PERG[k - 1]; z0 = g1(x0, y0); a0 = math.atan2(y0 + 1816, x0 + 341)
        for s in np.arange(-1.6, 1.7, .4): tube('deck', [(x0 + s * cos(a0), y0 + s * sin(a0), z0 + 3.0), (x + s * cos(a), y + s * sin(a), z + 3.0)], .045, ORA, 4, .4)
        if k % 2: light(((x + x0) / 2, (y + y0) / 2, (z + z0) / 2 + 2.6), None, .12, .12, (1, .7, .4), 110)
print('skrzydła', len(Q), flush=True)
# --- garaż z rozchodnikiem na dachu ---
PG = BUD[NR[193]]; DOMY_ZR |= {181, 186, 183, 184, 178, 25, 27, 193}
DOMY_ZR |= {i for i, k in NR.items() if BUD[k].distance(Point(-415.8, -1742.6)) < 6 or BUD[k].distance(Point(-404, -1661)) < 5}
for f in range(2): z = HZ + 3 * f; pas(PG.buffer(.2), z + 2.4, z + 3.2, 'plaster', (.95, .95, .93), .4, f == 1, False)
for a, b in krawedzie(PG, .4):
    w = math.dist(a, b)
    with na_krawedzi(a, b, HZ):
        for f in range(2):
            z = 3 * f; q('metal', [(SW + 1.2, 0, z - .8 * (f == 0)), (SW + 1.2, w, z - .8 * (f == 0)), (SW + 1.2, w, z + 2.4), (SW + 1.2, 0, z + 2.4)], (-1, 0, 0), (.06, .06, .065), dens=.2); [box('metal', SW - .03, SW, 0, w, z + .25 + k * .30, z + .37 + k * .30, KORC, 'r', dens=.25) for k in range(7)]; [box('plaster', SW, SW + .3, max(0, u - .15), min(w, u + .15), z - .5, z + 2.4, (.8, .8, .78), 'ud', dens=.3) for u in np.arange(0, w + .1, 7.5)]
c0 = PG.minimum_rotated_rectangle; ang = math.atan2(-1684.3 + 1704.6, -370.4 + 306.6); plyta(PG.buffer(-.4), HZ + 6.24, 'grass', (1.15, .62, .30), .4, True, 6)
for t in range(-40, 44, 11): x, y = -350 + t * cos(ang), -1700 + t * sin(ang); L_ = LineString([(x - 30 * sin(-ang), y - 30 * cos(ang)), (x + 30 * sin(-ang), y + 30 * cos(ang))]).buffer(.35, cap_style='flat').intersection(PG.buffer(-.5)); plyta(L_, HZ + 6.29, 'plaster', BIEL_, .3) if not L_.is_empty else None
# --- budka przy wjeździe i podniesiony szlaban ---
with ramka(-409.2, -1664, g1(-409.2, -1664), 1.25):
    box('plaster', -1.5, 1.5, -1.2, 1.2, -.3, .8, BIEL_, 'u', dens=.6); box('plaster', -1.75, 1.75, -1.45, 1.45, 2.5, 2.85, (.3, .3, .32), dens=.4)
    for x0, x1, y0, y1, n in ((-1.45, 1.45, -1.18, -1.18, (0, -1, 0)), (-1.45, 1.45, 1.18, 1.18, (0, 1, 0)), (-1.48, -1.48, -1.15, 1.15, (-1, 0, 0)), (1.48, 1.48, -1.15, 1.15, (1, 0, 0))): w = max(x1 - x0, y1 - y0); q('glass', [(x0, y0, .8), (x1, y1, .8), (x1, y1, 2.5), (x0, y0, 2.5)], n, (.95, 8.5 / 16, .8, 1), [(0, 0), (w, 0), (w, 1.7), (0, 1.7)], (w, 1.7), 0)
    light((0, 0, 2.3), None, .3, .3, (1, .85, .6), 160)
with ramka(-411.3, -1666.5, g1(-411.3, -1666.5), 2.8):
    box('metal', -.18, .18, -.18, .18, -.2, 1.05, (.9, .55, .08), 'd', dens=.5)
    for k in range(8): t0, t1 = k * .55, (k + 1) * .55; c_ = 1.32; tube('metal', [(t0 * cos(c_), 0, .95 + t0 * sin(c_)), (t1 * cos(c_), 0, .95 + t1 * sin(c_))], .045, (1.6, .1, .08) if k % 2 else (1.6, 1.6, 1.6), 6, .3)
# --- klomb, staw, światła ogrodu ---
for k in range(150): a, r = los.uniform(0, 6.28), math.sqrt(los.random()); x, y = -424 + 5.7 * r * cos(a), -1727 + 3.9 * r * sin(a); krzak(x, y, .34, .45 + .3 * (1 - r), los.choice([[(.28, .07, .34), (.34, .10, .40)], [(.24, .05, .30)], [(.08, .12, .05)]]), 7, g1(x, y) + .22) if k % 2 else None
ob_ = list(KLOMB.exterior.segmentize(.9).coords)
for a, b in zip(ob_, ob_[1:]): tube('plaster', [(*a, g1(*a) + .2), (*b, g1(*b) + .2)], .17, (1.0, .98, .92), 6, .5)
def kula(x, y, r=.24):
    z = g1(x, y); tube('glow', [(x, y, z + .02 + r * (1 - cos(t))) for t in np.linspace(0, pi, 7)], [max(.01, r * sin(t)) for t in np.linspace(0, pi, 7)], (1, .86, .62, .9), 10, 0); light((x, y, z + r * 2 + .2), None, .2, .2, (1, .82, .55), 70)
def lza(x, y, h=1.9):      # świecąca kropla na trawniku
    z = g1(x, y); tube('glow', [(x, y, z + h * t) for t in (0, .08, .25, .45, .7, .9, 1)], [h * v for v in (.10, .19, .24, .19, .09, .03, .005)], (1, .80, .55, .55), 12, 0); light((x + .7, y, z + 1), None, .3, .3, (1, .75, .45), 140); light((x - .7, y, z + 1), None, .3, .3, (1, .75, .45), 140)
def lampa_k(x, y, a, h=4.2):      # rdzawy słup z płaską głową
    with ramka(x, y, g1(x, y), a): box('metal', -.07, .07, -.07, .07, -.3, h, KORT, 'd', dens=.4); box('metal', -.1, .85, -.13, .13, h, h + .10, KORC, dens=.4); q('glow', [(.2, -.09, h - .005), (.8, -.09, h - .005), (.8, .09, h - .005), (.2, .09, h - .005)], (0, 0, -1), (1, .82, .56, 1.5), dens=0); light((.5, 0, h - .06), None, .15, .15, (1, .78, .50), 1500)
for p in ((-446, -1702), (-455, -1711), (-440, -1743), (-452, -1722), (-463, -1722), (-505, -1722), (-470, -1690), (-401, -1722), (-404, -1713)): kula(*p)
for p in ((-456, -1697), (-448, -1689), (-460, -1682), (-396, -1733)): lza(*p)
rs = list(STAW.exterior.segmentize(1.0).coords)
for k, p in enumerate(rs):
    x, y = p[:2]; m = (STAW.centroid.x, STAW.centroid.y); o_ = lambda t: (x + (m[0] - x) * t, y + (m[1] - y) * t)
    for _ in range(3): X, Y = o_(los.uniform(-.06, .03)); s = los.uniform(.10, .30); tube('plaster', [(X, Y, HZ - .5), (X, Y, HZ - .30 + s * .5), (X, Y, HZ - .25 + s)], [s, s * .88, s * .45], (lambda j: (j, j * .97, j * .9))(los.uniform(.35, .7)), 7, .4)
    if k % 3 == 0 and y < -1700:
        for _ in range(16): X, Y = o_(los.uniform(.03, .16)); X += los.uniform(-.4, .4); Y += los.uniform(-.4, .4); h = los.uniform(.9, 1.7); a = los.uniform(0, 6.28); q('lisc', [(X - .05, Y, HZ - .4), (X + .05, Y, HZ - .4), (X + .02 + .3 * cos(a), Y + .3 * sin(a), HZ - .4 + h), (X - .02 + .3 * cos(a), Y + .3 * sin(a), HZ - .4 + h)], None, (.16, .19, .08), uv=[(.06, .2), (.07, .2), (.07, .3), (.06, .3)], dens=0, ns=[(0, 0, 1)] * 4)
for k in range(130):      # grzybienie: okrągłe liście na wodzie, co kilka żółty kwiat
    x, y = los.uniform(-498, -468), los.uniform(-1718, -1693)
    if not STAW.buffer(-1.2).contains(Point(x, y)) or sin(x * .5) + cos(y * .6) < .1: continue
    r = los.uniform(.13, .27); a0 = los.uniform(0, 6.28); pk = [(x + r * cos(a0 + t), y + r * sin(a0 + t), HZ - .262) for t in np.linspace(.2, 6.08, 9)]; [q('grass', [(x, y, HZ - .262), pk[j], pk[j + 1], (x, y, HZ - .262)], (0, 0, 1), (.42, .72, .22), dens=.3) for j in range(8)]
    if k % 6 == 0: tube('plaster', [(x, y, HZ - .25), (x, y, HZ - .17), (x, y, HZ - .13)], [.03, .07, .01], (1.9, 1.35, .15), 6, .3)
with ramka(-497, -1700, HZ - .3, 0):      # mały wodospad z głazów
    for k in range(26): a, r = los.uniform(0, 6.28), los.uniform(.2, 2.2); s = los.uniform(.3, .75); zz = max(0, 1.5 - r * .6); tube('plaster', [(r * cos(a), r * sin(a), zz - s * .7), (r * cos(a), r * sin(a), zz), (r * cos(a), r * sin(a), zz + s * .55)], [s, s * .92, s * .5], (lambda j: (j, j * .97, j * .92))(los.uniform(.35, .65)), 8, .5)
    for k in range(5): q('glow', [(1.0 + k * .35, -.35, 1.35 - k * .3), (1.0 + k * .35, .35, 1.35 - k * .3), (1.25 + k * .35, .4, 1.02 - k * .3), (1.25 + k * .35, -.4, 1.02 - k * .3)], (1, 0, .6), (.7, .85, 1, .05), dens=0)
    light((3, 0, .8), None, .2, .2, (.6, .8, 1), 90)
for p, a in (((-487, -1723.5), 1.5), ((-481, -1723), 1.6), ((-502, -1712), .1), ((-502, -1706), 0), ((-434, -1708), -1.8), ((-403.5, -1735), 2.4)): lawka(*p, g1(*p) + .16 * TARAS.contains(Point(p)), a)
print('ogród', len(Q), flush=True)
# --- lampy ---
T_ = Os(list(TRASA.coords)); s0 = T_.l.project(Point(-404, -1639)); t = 24
while t < s0: x, y, _ = T_.pt(t, 6.0); lampa(x, y, T_.kat(t) - pi / 2); t += 44
for t in np.arange(s0 + 4, T_.L - 26, 17): [lampa_k(*T_.pt(t + 6 * (s > 0), s * 4.6)[:2], T_.kat(t) - s * pi / 2) for s in (1, -1)]
for p, a in (((-444, -1741), .6), ((-406, -1727), 2.8), ((-470, -1727), 1.4), ((-506, -1735), 0), ((-503, -1780), 0), ((-494, -1822), .3), ((-520, -1822), -1.9), ((-545, -1818), -1.9), ((-528, -1850), 1.3), ((-502, -1858), 1.3), ((-332, -1752), 2.6), ((-334, -1790), 3.1), ((-329, -1828), 3.1), ((-376, -1733), -1.7), ((-352, -1743), -1.6)): lampa_k(*p, a, 4.6)
# --- auta gości ---
kP = math.atan2(-1807.9 + 1825.7, -553.1 + 492.2)
for rz, s in ((4.2, -1), (17.5, 1), (22.8, -1), (33.5, 1)):
    for k in range(20):
        x, y = -495.5 + (k * 2.75 + 3) * cos(kP) + rz * sin(kP), -1826.5 + (k * 2.75 + 3) * sin(kP) - rz * cos(kP)
        if PARK.buffer(-1.5).contains(Point(x, y)):
            if los.random() < .42: zaparkuj(x, y, kP + s * pi / 2)
            q('paving', [(x + 1.37 * cos(kP) + v * sin(kP) + u * cos(kP), y + 1.37 * sin(kP) - v * cos(kP) + u * sin(kP), g1(x, y) + .03) for u, v in ((-.05, -2.4), (.05, -2.4), (.05, 2.4), (-.05, 2.4))], (0, 0, 1), (1.7, 1.7, 1.65), dens=.5)
for x, y, a in ((-437.5, -1712.5, 1.9), (-411, -1718, 2.2), (-444.5, -1722.5, 1.3), (-327.5, -1764, 1.4), (-326.5, -1772, 1.5)): zaparkuj(x, y, a)
# --- domy przy Rybakach i dalej ---
for i, k in NR.items():
    if i in DOMY_ZR or BUD[k].area < 14: continue
    dom_z_obrysu(i) if BUD[k].area < 900 else dom_z_obrysu(i, 'plaster', BIA, (.35, .35, .36, 1), 2)
print('domy', len(Q), flush=True)
# --- las i zieleń ---
zaj = unary_union([ASF, KOSTKA, CHOD, TARAS, HD, STAW, RZEKA, KLOMB]).buffer(1.6); zp = shapely.prepared.prep(zaj); N_ = 0
def daleki(x, y, h, sosna):      # drzewo w głębi lasu: pień i kilkanaście dużych kęp
    z = g1(x, y); c = los.choice([(.040, .055, .032), (.045, .060, .030)] if sosna else [(.085, .115, .045), (.10, .13, .05), (.075, .10, .045)]); tube('metal', [(x, y, z - .3), (x, y, z + h * .8)], [h * .02, h * .010], (.34, .18, .11) if sosna else (.18, .15, .13), 5, .3)
    for k in range(15): a = k * 2.4; t = los.uniform(.58, 1) if sosna else los.uniform(.32, 1); r = h * (.17 if sosna else .24) * (1.15 - .8 * abs(t - .62)) * los.uniform(.4, 1); kepa((x + r * cos(a), y + r * sin(a), z + h * t), h * los.uniform(.085, .13), (cos(a), sin(a), .5), tuple(v * (.55 + .6 * t) for v in c), 'zw' if sosna else 'kl', None, None, .7)
for p in D['las']:
    P_ = Polygon(p).buffer(0).intersection(TER.buffer(30)).difference(RZEKA)
    for x, y in [(x, y) for x in np.arange(P_.bounds[0], P_.bounds[2], 1) for y in [0]] and [(los.uniform(P_.bounds[0], P_.bounds[2]), los.uniform(P_.bounds[1], P_.bounds[3])) for _ in range(int((P_.bounds[2] - P_.bounds[0]) * (P_.bounds[3] - P_.bounds[1]) / 85))]:
        q_ = Point(x, y)
        if not P_.contains(q_) or zp.contains(q_): continue
        d = min(TRASA.distance(q_), SP5.distance(q_) * .6); N_ += 1
        if d < 26: swierk(x, y, g1(x, y), los.uniform(6, 12)) if los.random() < .35 else drzewo(x, y, g1(x, y), los.uniform(8, 14), 18)
        elif d < 130 or los.random() < .45: daleki(x, y, los.uniform(11, 19), los.random() < .6)
for t in np.arange(60, s0, 19):
    for s in (1, -1):
        x, y, z = T_.pt(t + los.uniform(-6, 6), s * los.uniform(8, 15))
        if los.random() < .55 and not zp.contains(Point(x, y)) and BUD and min(b.distance(Point(x, y)) for b in BUD) > 3: drzewo(x, y, z, los.uniform(5, 10), 18); N_ += 1
for x, y in ((-448, -1698), (-462, -1690), (-440, -1692), (-398, -1716), (-391, -1722), (-515, -1700), (-512, -1716), (-436, -1800), (-446, -1788), (-430, -1812), (-321, -1790), (-318, -1812), (-322, -1838)): swierk(x, y, g1(x, y), los.uniform(9, 14)) if los.random() < .5 else drzewo(x, y, g1(x, y), los.uniform(8, 12), 24)
for t in np.arange(0, 62, 1.7): x, y = -481 + t * .92, -1721.5 - t * .16; krzak(x, y, .5, .6, [(.09, .13, .05), (.12, .14, .06)], 9) if not zp.contains(Point(x, y)) else None
print('drzewa', N_, len(Q), flush=True)
with ramka(-396.5, -1654, g1(-396.5, -1654), 1.27):      # tablica przy wjeździe
    box('metal', -.12, .12, -2.2, 2.2, 0, 1.7, KORT, 'd', dens=.7)
    obraz('narvil', [(-.13, 1.9, .4), (-.13, -1.9, .4), (-.13, -1.9, 1.45), (-.13, 1.9, 1.45)], (-1, 0, 0), 'obraz')
    light((-1.4, 0, .5), None, .2, .2, (1, .8, .55), 120)
# ================= dane dla gry =================
WODA = RZEKA; OBSZ = LAD.intersection(sbox(XG[0] + 6, YG[0] + 6, XG[1], YG[1] + .5)); NAWY = [(CHOD, 2), (TARAS, 4), (ASF, 1), (KOSTKA, 3), (STAW, 6)]; KOR_ = Polygon(); PODJ = Polygon(); CZYSTE = unary_union([TRASA.buffer(2.4), KOSTKA.buffer(-1)])
SO = [6 + (TRASA.length - 330) * k / 9 for k in range(10)] + [TRASA.length - 300 + k * 26 for k in range(12)]; SZER = lambda s: 14
MAPA = [XG[0], YG[0], XG[1], YG[1]]; META = dict(miejsce=['Hotel Narvil', [-431, -1704, round(math.radians(188), 3)]]); NAPISY = [('Hotel Narvil', -440, -1785, 0, 13), ('Rybaki', 60, -760, 75, 12), ('Rybaki', -45, -1150, 81, 12), ('Rybaki', 112, -500, 72, 12), ('Czesława Miłosza', -300, -1628, 0, 10), ('Narew', 60, -1250, 80, 18), ('Narew', 160, -600, 75, 18)]
