# Marina Serock w budowie, dawny cmentarz żydowski, ulice Czeska, Cicha i północny koniec Retmańskiej, skarpa z lasem i gruntowa droga brzegiem Narwi. Nakładka na sektor zatoka (wytnij.py robi w nim miejsce).
XG, YG = (-126, 196), (980, 1424)
SP5 = Point(26, 1215); TRASA = LineString([(-124, 1160), (-80, 1150), (-49, 1146), (-36, 1156), (-33, 1174), (-22, 1185), (-9, 1189), (11, 1209), (27, 1240), (30, 1262), (28, 1286), (14, 1306), (10, 1340), (20, 1376), (48, 1398), (80, 1396), (100, 1356), (112, 1312), (115, 1277), (123, 1247), (134, 1095), (146, 1042), (156, 1022), (159, 1002), (164, 984)])
BLOKI = [[(-8, 1306), (8, 1306), (8, 1362), (-8, 1362)], [(44, 1292), (88, 1298), (86, 1313), (42, 1307)], [(42, 1330), (84, 1336), (82, 1351), (40, 1345)]]      # budynki osiedla w stanie surowym
def SZWY(X, Y, z, w): k = np.where(w | (X > -90), 0, 1); return z * (1 - k) + (dem(X, Y) + .035) * k      # na zachodzie styk z Pogodną, dalej wspólny teren z Zatoką
_pz = lambda P_: float(np.mean(dem(*np.array(P_).T))) + .1
PLASKO += [(Polygon(b), _pz(b), 9) for b in BLOKI]
def ZNAKI():
    im, d = _im(300, 380, (250, 206, 20)); d.rectangle([5, 5, 294, 374], outline=(20, 20, 20), width=6); _txt(d, 300, 24, 'TEREN BUDOWY', 34, (20, 20, 20)); d.polygon([(150, 84), (246, 250), (54, 250)], fill=(20, 20, 20)); d.polygon([(150, 112), (224, 240), (76, 240)], fill=(250, 206, 20)); d.rectangle([142, 150, 158, 206], fill=(20, 20, 20)); d.ellipse([140, 214, 160, 234], fill=(20, 20, 20)); _txt(d, 300, 276, 'WSTĘP', 34, (20, 20, 20)); _txt(d, 300, 318, 'WZBRONIONY', 34, (20, 20, 20)); _wstaw('teren', im)
    im, d = _im(520, 250, (244, 246, 246)); d.rectangle([0, 0, 520, 62], fill=(22, 78, 112)); _txt(d, 520, 10, 'MARINA SEROCK', 38); _txt(d, 520, 84, 'osiedle nad Narwią', 28, (30, 60, 80)); _txt(d, 520, 124, 'w budowie', 28, (30, 60, 80)); d.polygon([(40, 230), (150, 178), (260, 230)], fill=(120, 160, 180)); d.polygon([(240, 230), (360, 170), (480, 230)], fill=(70, 120, 150)); d.rectangle([0, 230, 520, 250], fill=(60, 130, 160)); _wstaw('marina', im)
    im, d = _im(420, 180, (74, 58, 44)); d.rectangle([7, 7, 412, 172], outline=(214, 196, 160), width=3); _txt(d, 420, 42, 'DAWNY CMENTARZ', 36, (232, 216, 182)); _txt(d, 420, 96, 'ŻYDOWSKI', 36, (232, 216, 182)); _wstaw('cmentarz', im)
    for n, t in (('uczeska', 'ul. Czeska'), ('uretman', 'ul. Retmańska'), ('ucicha', 'ul. Cicha'), ('umarina', 'Osiedle Marina')): im, d = _im(230, 52, (24, 62, 132)); d.rectangle([3, 3, 226, 48], outline=(240, 240, 240), width=2); _txt(d, 230, 10, t, 25); _wstaw(n, im)
    im, d = _im(200, 260, (240, 240, 238)); d.ellipse([20, 14, 180, 174], fill=(20, 70, 160)); d.pieslice([60, 44, 140, 124], 180, 360, fill=(245, 245, 245)); d.rounded_rectangle([50, 82, 150, 94], 5, fill=(245, 245, 245)); d.ellipse([70, 92, 130, 156], fill=(245, 245, 245)); _txt(d, 200, 184, 'NAKAZ', 24, (20, 20, 20)); _txt(d, 200, 216, 'KASKU', 24, (20, 20, 20)); _wstaw('kask', im); im, d = _im(150, 60, (240, 240, 236)); _txt(d, 150, 8, 'WC', 36, (20, 60, 130)); _wstaw('wc', im)
# ==== SCENA
exec((TU / 'wschod_wspolne.py').read_text()); los = random.Random(77)
CMEN = Polygon(next(q['p'] for q in D['inne'] if q['k'] == 'fence')); PLAC = Polygon([(-16, 1290), (92, 1286), (96, 1300), (92, 1360), (60, 1384), (-14, 1384), (-22, 1350)]).difference(CMEN.buffer(2)); BL = [Polygon(b) for b in BLOKI]; HD = unary_union([HD] + BL)
GR1 = LineString([(33, 1255), (30, 1272), (27, 1287), (14, 1306), (12, 1340), (20, 1376), (46, 1397), (74, 1427)]); GR2 = LineString([(58, 1500), (59, 1473), (74, 1427), (97, 1376), (113, 1315), (116, 1277), (124, 1247), (127, 1180), (135, 1095), (146, 1044)]); GR3 = LineString([(-51, 1267), (-54, 1300), (-46, 1352), (-20, 1392), (20, 1400), (46, 1397)]); GR4 = LineString([(-120, 1392), (-70, 1384), (-46, 1352)])
JEZ = unary_union([l.buffer(2.7) for l in droga_('Czeska', 'Retmańska', 'Cicha', 'Osiedle Marina', 'Spokojna', 'Zacisze')] + [LineString(r['p']).buffer(2.2) for r in D['dro'] if r['k'] == 'service' and not r['n'] and LineString(r['p']).length > 12]).intersection(TER.buffer(4)).difference(unary_union([RZEKA, HD, CMEN]))
CHOD = unary_union([LineString(r['p']).buffer(.9) for r in D['dro'] if r['k'] in ('footway', 'steps', 'cycleway') and LineString(r['p']).length > 3] + [l.parallel_offset(3.7, 'left').buffer(.8, cap_style='flat') for l in droga_('Czeska') if l.length > 60]).intersection(TER).difference(unary_union([JEZ.buffer(.05), HD, RZEKA, CMEN]))
KOL, PGR = nawierzchnie(JEZ, CHOD, [GR1, GR2, GR3, GR4]); BLOTO = nier(PLAC, .8, .5).difference(unary_union([JEZ, PGR, BL[0], BL[1], BL[2], CMEN.buffer(1)])); ukladaj(BLOTO, 'piach', PIA, 3, .9, .025, .1)
MOK = unary_union([nier(Point(x, y).buffer(r), .5, 1.4) for x, y, r in ((24, 1300, 3), (30, 1324, 3.4), (20, 1352, 2.6), (70, 1324, 3), (56, 1366, 3.2), (4, 1374, 2.6))]).intersection(BLOTO); ukladaj(MOK, 'piach', CIEM, 2, 1, .04, .06)
ZAJ = unary_union([JEZ, CHOD, PGR, BLOTO, HD, RZEKA]); trawa(LAD.intersection(TER).difference(ZAJ)); dno(sbox(60, 980, 196, 1424)); print('teren', len(Q), flush=True)
# ================= osiedle: gotowy blok i trzy w stanie surowym =================
WYP = [(1.32, 1.31, 1.27), (.34, .35, .37), (1.05, .66, .40)]; klocki.RAMA[0] = (.10, .105, .115)
def blok(P_, fl=3, H=2.95, z=None):
    """nowy blok: biały tynk, grafitowe wykusze, drewniane pasy, balkony ze szkłem i płaski dach"""
    z = max(g1(*p) for p in P_.exterior.coords) + .15 if z is None else z; top = fl * H; k = 0
    for a, b in krawedzie(P_, .5):
        w = math.dist(a, b)
        with na_krawedzi(a, b, z):
            cokol(w, 'plaster', (.5, .5, .5), 2.5)
            if w < 3.4: sciana(w, top, 'plaster', WYP[1]); continue
            n = max(1, round(w / 6.6)); s = w / n
            for i in range(n):
                y0, y1 = i * s, (i + 1) * s; t = WYP[2] if (i + k) % 3 == 1 else WYP[0]; bal = w > 9 and i % 2 == k % 2
                for f in range(fl):
                    m = (y0 + y1) / 2; ww = min(3.2, s - 1.4) if bal else min(1.7, s - 1.2); z0 = f * H; window(1, y0, y1, z0, z0 + H, m - ww / 2, m + ww / 2, z0 + (.12 if bal else .9), z0 + 2.45, 'deck' if t is WYP[2] else 'plaster', t, False, R.uniform(.3, .9) if R.random() < .55 else .02, 5 + R.randrange(3), R.choice([.95, .8, .7, .3]))
                    if bal and f:
                        box('plaster', SW - 1.5, SW, m - ww / 2 - .5, m + ww / 2 + .5, z0 - .16, z0 + .02, (.92, .92, .9), dens=.6); box('metal', SW - 1.5, SW - 1.45, m - ww / 2 - .5, m + ww / 2 + .5, z0 + 1.02, z0 + 1.08, WYP[1], dens=.4)
                        for yy in (m - ww / 2 - .5, m + ww / 2 + .45): box('metal', SW - 1.5, SW, yy, yy + .05, z0 + 1.02, z0 + 1.08, WYP[1], dens=.3)
                        for yy in np.arange(m - ww / 2 - .45, m + ww / 2 + .5, .14): box('metal', SW - 1.485, SW - 1.465, yy, yy + .022, z0 + .02, z0 + 1.02, WYP[1], 'udb', dens=.2)
            box('plaster', SW - .14, SW + .2, -.14, w + .14, top, top + .55, WYP[1], dens=.4); k += 1
    plyta(P_.buffer(-.1), z + top + .2, 'plaster', (.42, .42, .43), .3); c = P_.representative_point()
    for d in ((0, 0), (3, 2), (-4, 1)):
        if P_.buffer(-2).contains(Point(c.x + d[0], c.y + d[1])): box('metal', c.x + d[0] - .6, c.x + d[0] + .6, c.y + d[1] - .6, c.y + d[1] + .6, z + top + .2, z + top + 1.2, (.6, .62, .63), dens=.4)
    return z
for i, k in NR.items():
    b = BUD[k]; c = b.centroid
    if 700 < b.area < 1400 and -120 < c.x < 0 and 1200 < c.y < 1290: blok(b, 3 if c.x > -60 else 1, 2.95 if c.x > -60 else 5.2); DOMY_ZR.add(i)
def surowy(P4, fl, goto, stemple=True, cegly=1, ruszt=()):
    """szkielet żelbetowy: płyty, słupy, klatka, zbrojenie wystające z góry, stemple pod ostatnim stropem, ściany z pustaka na dole"""
    P_ = Polygon(P4); z = _pz(P4); H = 3.0; (ax, ay), (bx, by), _, (dx, dy) = P4; L, W = math.dist(P4[0], P4[1]), math.dist(P4[0], P4[3]); sw = L < W; an = math.atan2(by - ay, bx - ax)
    with ramka(ax, ay, z, an):
        nx, ny = max(2, round(L / 5.2)), max(2, round(W / 5.2)); X, Y = np.linspace(.3, L - .3, nx + 1), np.linspace(.3, W - .3, ny + 1); box('plaster', -.4, L + .4, -.4, W + .4, -1.6, .02, BETON, 'd', dens=.5)
        for f in range(fl):
            z0 = f * H; g_ = los.uniform(.94, 1.04); KB = tuple(v * g_ for v in BETON)
            for x in X:
                for y in Y: box('plaster', x - .16, x + .16, y - .16, y + .16, z0 + .02, z0 + H - .22, KB, 'ud', dens=.45)
            box('plaster', -.05, L + .05, -.05, W + .05, z0 + H - .22, z0 + H + .02, KB, dens=.6)
            sx = L * .5; box('plaster', sx - 1.4, sx + 1.4, W * .5 - 2.6, W * .5 + 2.6, z0 + .02, z0 + H - .22, KB, 'ud', dens=.5)      # trzon z klatką i windą
            if f < cegly:      # pustaki między słupami, z otworami okien
                for (P0, n_, s_) in ((lambda u: (u, .15), nx, X), (lambda u: (u, W - .15), nx, X), (lambda u: (.15, u), ny, Y), (lambda u: (L - .15, u), ny, Y)):
                    for u0, u1 in zip(s_, s_[1:]):
                        if los.random() < .22: continue
                        u0, u1 = u0 + .16, u1 - .16; m = (u0 + u1) / 2; hz = H - .22 if los.random() < .7 else los.uniform(.8, 2.2)
                        for a_, b_, h0, h1 in ((u0, m - .8, 0, hz), (m + .8, u1, 0, hz), (m - .8, m + .8, 0, min(.9, hz)), (m - .8, m + .8, 2.4, hz)):
                            if h1 - h0 < .1: continue
                            p, r = P0(a_), P0(b_); x0, x1 = sorted((p[0], r[0])); y0, y1 = sorted((p[1], r[1])); x1 += .12 * (x1 - x0 < .02); y1 += .12 * (y1 - y0 < .02); box('brick', x0 - .06, x1 + .06, y0 - .06, y1 + .06, z0 + h0 + .02, z0 + h1, (1.1, .78, .62), dens=.7)
            elif f == fl - 1 and stemple:
                for x in np.arange(.9, L - .5, 1.7):
                    for y in np.arange(.9, W - .5, 1.7): tube('metal', [(x, y, z0 + .02), (x, y, z0 + H - .24)], .035, (.75, .36, .06), 5, .25)
                for y in np.arange(.9, W - .5, 1.7): box('deck', .3, L - .3, y - .05, y + .05, z0 + H - .42, z0 + H - .23, (1.7, 1.25, .5), dens=.4)
            if f: 
                for zz in (.5, 1.05): [box('deck', -.06, L + .06, y - .02, y + .02, z0 + zz, z0 + zz + .13, (1.5, 1.1, .45), dens=.3) for y in (-.03, W + .03)]; [box('deck', x - .02, x + .02, -.06, W + .06, z0 + zz, z0 + zz + .13, (1.5, 1.1, .45), dens=.3) for x in (-.03, L + .03)]
        t = fl * H
        for x in X:
            for y in Y: [tube('metal', [(x + i, y + j, t), (x + i + .02, y + j, t + .9 + los.uniform(-.1, .1))], .014, STALR, 4, .2) for i in (-.1, .1) for j in (-.1, .1)]
        for k in range(6): u, v = los.uniform(1, L - 3), los.uniform(1, W - 2); box('deck', u, u + 1.8, v, v + 1.0, t + .02, t + .02 + los.uniform(.2, .8), los.choice([(1.7, 1.25, .5), (1.2, .85, .6), (.6, .6, .6)]), 'd', dens=.5)
        for s_ in ruszt:      # rusztowanie z siatką na ścianie s_ (0 = przód, 1 = tył)
            y0, y1 = (-1.5, -.45) if s_ == 0 else (W + .45, W + 1.5)
            for x in np.arange(0, L + .1, 2.57): [tube('metal', [(x, y, -.4), (x, y, t + 1)], .024, (.66, .68, .70), 5, .25) for y in (y0, y1)]
            for f in range(int(t / 2) + 1): zz = f * 2 + .1; box('deck', 0, L, y0 + .05, y1 - .05, zz, zz + .05, (1.0, .82, .55), dens=.4); [tube('metal', [(0, y, zz + h), (L, y, zz + h)], .02, (.9, .62, .08), 5, .25) for y in (y0 if s_ == 0 else y1,) for h in (.5, 1.0)]
            for x in np.arange(0, L - 2.5, 5.14): tube('metal', [(x, y0 if s_ == 0 else y1, 0), (x + 2.57, y0 if s_ == 0 else y1, 2)], .018, (.66, .68, .70), 4, .2)
        for f in range(fl): light((L * .22, W * .5, f * H + 2.5), None, .2, .2, (1, .86, .62), 420); tube('glow', [(L * .22, W * .5, f * H + 2.62), (L * .22, W * .5, f * H + 2.56), (L * .22, W * .5, f * H + 2.45)], [.04, .08, .02], (1, .88, .66, 1.6), 7, 0)
    return z
surowy(BLOKI[0], 3, 0, True, 1, (1,)); surowy(BLOKI[1], 2, 0, True, 0); surowy(BLOKI[2], 3, 0, False, 2, (0,)); print('budynki', len(Q), flush=True)
# ================= żuraw wieżowy =================
def zuraw(x, y, a, h=34, wys=38, prz=13):
    z = g1(x, y); Z_ = (1.75, 1.22, .08)
    with ramka(x, y, z, a):
        box('plaster', -2.2, 2.2, -2.2, 2.2, -.6, .5, BETON, 'd', dens=.5); [box('plaster', -1.9, 1.9, s * 1.5 - .5, s * 1.5 + .5, .5, 1.6, (.66, .66, .64), 'd', dens=.4) for s in (-1, 1)]; r = .85
        for i in (-r, r): [tube('metal', [(i, j, .4), (i, j, h)], .075, Z_, 5, .2) for j in (-r, r)]
        n = int(h / 1.9)
        for k in range(n):
            z0, z1 = .4 + (h - .4) * k / n, .4 + (h - .4) * (k + 1) / n; f = 1 if k % 2 else -1
            for P in (lambda u, zz: (u, -r, zz), lambda u, zz: (u, r, zz), lambda u, zz: (-r, u, zz), lambda u, zz: (r, u, zz)): tube('metal', [P(-r * f, z0), P(r * f, z1)], .035, Z_, 4, .15); tube('metal', [P(-r, z1), P(r, z1)], .035, Z_, 4, .15)
        box('metal', -1.2, 1.2, -1.2, 1.2, h, h + .8, (.3, .31, .33), dens=.4); box('metal', .5, 2.0, -2.3, -.9, h - .4, h + 1.6, (1.5, 1.5, 1.48), dens=.5); q('glass', [(2.01, -2.25, h + .2), (2.01, -.95, h + .2), (2.01, -.95, h + 1.5), (2.01, -2.25, h + 1.5)], (1, 0, 0), (.5, 5.5 / 16, .5), uv=[(0, 0), (1, 0), (1, 1), (0, 1)], dens=0)
        zt = h + .9; ap = h + 6.4; [tube('metal', [(i, j, h + .8), (0, 0, ap)], .06, Z_, 5, .2) for i in (-.7, .7) for j in (-.7, .7)]
        def ramie(x0, x1, hh, m):      # kratownica trójkątna
            d = (x1 - x0) / m; [tube('metal', [(x0, y_, zt), (x1, y_, zt)], .06, Z_, 5, .2) for y_ in (-.65, .65)]; tube('metal', [(x0, 0, zt + hh), (x1 - d * .5, 0, zt + hh)], .06, Z_, 5, .2)
            for k in range(m):
                a0, a1 = x0 + d * k, x0 + d * (k + 1); c_ = (a0 + a1) / 2; tube('metal', [(a0, -.65, zt), (a0, .65, zt)], .03, Z_, 4, .15)
                for y_ in (-.65, .65): tube('metal', [(a0, y_, zt), (c_, 0, zt + hh)], .032, Z_, 4, .15); tube('metal', [(c_, 0, zt + hh), (a1, y_, zt)], .032, Z_, 4, .15)
        ramie(1.0, wys, 1.15, 20); ramie(-prz, -1.0, .9, 6); [box('plaster', -prz + .2 + k * .75, -prz + .85 + k * .75, -.8, .8, zt - 1.9, zt + .3, BETON, dens=.4) for k in range(4)]
        for x1, zz in ((wys * .36, zt + 1.15), (wys * .74, zt + 1.15), (-prz + .6, zt + .9)): tube('metal', [(0, 0, ap), (x1, 0, zz)], .03, (.3, .3, .32), 4, .1)
        w = wys * .55; box('metal', w - .6, w + .6, -.6, .6, zt - .32, zt - .1, (.25, .25, .27), dens=.3); [tube('metal', [(w + s * .3, 0, zt - .3), (w + s * .12, 0, 15)], .016, (.12, .12, .13), 4, .05) for s in (-1, 1)]; box('metal', w - .25, w + .25, -.14, .14, 14.4, 15, (1.5, .9, .05), dens=.3); tube('metal', [(w, 0, 14.4), (w, 0, 14.0), (w + .16, 0, 13.8), (w + .1, 0, 13.6)], .04, (.2, .2, .22), 5, .2)
        for p in ((wys, 0, zt + .3), (0, 0, ap + .1), (-prz, 0, zt + .5)): tube('glow', [p, (p[0], 0, p[2] + .12), (p[0], 0, p[2] + .28)], [.05, .13, .04], (1, .06, .04, 1.8), 8, 0)
        for p in ((8, 0), (-3, 0)): light((p[0], 0, h - .4), (.2 if p[0] > 0 else -.5, 0, -1), .5, .5, (1, .95, .86), 9000); box('metal', p[0] - .3, p[0] + .3, -.3, .3, h - .1, h + .1, (.2, .2, .2), dens=.3); q('glow', [(p[0] - .25, -.25, h - .11), (p[0] + .25, -.25, h - .11), (p[0] + .25, .25, h - .11), (p[0] - .25, .25, h - .11)], (0, 0, -1), (1, .95, .86, 2), dens=0)
zuraw(30, 1337, -2.4)
# ================= plac budowy =================
def plotb(P_, przerwy=()):      # pełne panele z blachy trapezowej na betonowych stopach
    for a, b in zip(P_, P_[1:]):
        L = math.dist(a, b); n = max(1, round(L / 2.4)); f = lambda t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        for i in range(n):
            p0, p1 = f(i / n), f((i + 1) / n)
            if any(math.dist(((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2), g_[:2]) < g_[2] for g_ in przerwy): continue
            z0, z1 = g1(*p0), g1(*p1)
            with ramka(*p0, z0, math.atan2(p1[1] - p0[1], p1[0] - p0[0])):
                l = math.dist(p0, p1); s = z1 - z0; k = 8; kol = tuple(v * los.uniform(.93, 1.04) for v in (.42, .55, .60))
                for j in range(k): u, v = l * j / k, l * (j + 1) / k; y0, y1 = (-.02, .02) if j % 2 else (.02, -.02); [q('metal', [(u, y0 + d, .05 + s * u / l), (v, y1 + d, .05 + s * v / l), (v, y1 + d, 2.0 + s * v / l), (u, y0 + d, 2.0 + s * u / l)][::1 if d < 0 else -1], (0, -1 if d < 0 else 1, 0), kol, dens=.35) for d in (-.004, .004)]
                tube('metal', [(0, .03, -.1), (0, .03, 2.05)], .03, (.6, .6, .6), 5, .2); box('plaster', -.35, .35, -.12, .3, -.05, .13, BETON, dens=.3)
OBW = list(PLAC.simplify(.5).exterior.coords); plotb(OBW, [(27, 1288, 7.5), (18, 1384, 7), (-18, 1372, 6)])
for x, y, a, k in ((-13, 1296, 0, (1.28, 1.28, 1.24)), (-13, 1299.4, 0, (.07, .22, .46)), (6, 1293.4, 0, (.86, .40, .07))): kontener(x, y, a, k, okna=((-1.6, 1.4),), drzwi=.9)
toaleta(14, 1292.6, pi / 2); toaleta(15.6, 1292.6, pi / 2, (.06, .34, .18))
wal([(74, 1366), (80, 1360), (86, 1352)], 3.2, 2.4, PIA); wal([(58, 1378), (66, 1374), (72, 1370)], 2.8, 1.9, CIEM); wal([(-14, 1370), (-15, 1378), (-10, 1381)], 2.4, 1.6, (.9, .84, .72))
def pustaki(x, y, a, n=4, kol=(1.2, .76, .55)):
    paleta(x, y, a)
    with ramka(x, y, G(x, y), a): [box('brick', -.55, .55, -.4, .4, .13 + k * .25, .13 + k * .25 + .235, tuple(v * los.uniform(.92, 1.06) for v in kol), 'd', dens=.7) for k in range(n)]
for k in range(16): pustaki(15.5 + (k % 4) * 1.5, 1312 + (k // 4) * 1.35, .04 * (k % 3), los.choice([2, 4, 4, 3]), (1.2, .76, .55) if k < 9 else (1.3, 1.28, 1.2))
for k in range(5): paleta(24, 1356 + k * 1.3, 0); worki(24, 1356 + k * 1.3, 0)
def prety(x, y, a, L=7, n=11):
    with ramka(x, y, G(x, y), a): [box('deck', u - .06, u + .06, -.6, .6, 0, .12, (1.2, .9, .6), dens=.4) for u in (-L * .3, L * .3)]; [tube('metal', [(-L / 2 + los.uniform(-.1, .1), -.4 + i * .08, .14 + .02 * (i % 2)), (L / 2, -.4 + i * .08 + los.uniform(-.03, .03), .14 + .02 * (i % 2))], .014, STALR, 5, .25) for i in range(n)]
for k in range(4): prety(30 + 1.4 * k, 1364, pi / 2 + .03 * k)
for k in range(7): krag(66 + (k % 4) * 1.5, 1318.6 + (k // 4) * 1.5, G(66, 1319), .6, .55)
for k in range(3):      # płyty szalunkowe
    with ramka(62 + k * 3.2, 1325, G(62 + k * 3.2, 1325), 0): [box('deck', -1.3, 1.3, -.7, .7, .1 + i * .1, .18 + i * .1, (1.7, 1.25, .45), dens=.5) for i in range(9 - 2 * k)]
with ramka(35, 1300, G(35, 1300), .4):      # silos na zaprawę
    [tube('metal', [(i, j, 0), (i, j, 2.4)], .07, (.75, .77, .78), 6, .3) for i in (-.9, .9) for j in (-.9, .9)]; tube('metal', [(0, 0, 1.0), (0, 0, 2.3), (0, 0, 2.6), (0, 0, 6.4), (0, 0, 6.8)], [.2, 1.1, 1.2, 1.2, .3], (.86, .87, .86), 16, .5); [tube('metal', [(s * .9, -.9, .3), (-s * .9, -.9, 2.2)], .03, (.75, .77, .78), 5, .2) for s in (-1, 1)]
def tab(n, x, y, a, w, h, z0=1.0, kol=(.5, .5, .5)):
    with ramka(x, y, G(x, y), a): [box('metal', -.04, .04, s * w * .4 - .04, s * w * .4 + .04, -.2, z0 + h, kol, dens=.3) for s in (-1, 1)]; obraz(n, [(.05, -w / 2, z0), (.05, w / 2, z0), (.05, w / 2, z0 + h), (.05, -w / 2, z0 + h)], (1, 0, 0)); box('metal', .035, .045, -w / 2, w / 2, z0, z0 + h, (.4, .4, .42), 'r', dens=.3)
tab('marina', 20.5, 1284.5, -pi / 2, 4.2, 2.0, 1.3); tab('teren', 33.8, 1286, -pi / 2, .9, 1.15, 1.0); tab('kask', 35, 1286, -pi / 2, .7, .9, 1.2); tab('teren', 24, 1387, pi / 2, .9, 1.15, 1.0)
for x, y, a in ((20, 1290, pi / 2), (38, 1322, pi), (12, 1378, -pi / 2), (92, 1330, pi)): lampa(x, y, a, 9, (1, .95, .86), 5200, 1.2)
for x, y in ((23.5, 1284), (31.5, 1284), (22, 1286.6)): pacholek(x, y)
# ================= dawny cmentarz: ogrodzenie, tablica, kilka zachowanych macew pod drzewami. Tylko do oglądania. =================
CX = list(CMEN.exterior.coords); BRC = (36.2, 1252)
for a, b in zip(CX, CX[1:]):
    n = max(1, round(math.dist(a, b) / 2.5)); f = lambda t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
    for i in range(n):      # stal zamiast materiału „plot”, więc ogrodzenia nie da się przewrócić
        p0, p1 = f(i / n), f((i + 1) / n); z0, z1 = g1(*p0), g1(*p1); L = math.dist(p0, p1)
        with ramka(*p0, z0, math.atan2(p1[1] - p0[1], p1[0] - p0[0])):
            box('plaster', -.14, .14, -.14, .14, -.3, 1.62, (.92, .86, .74), dens=.5); box('plaster', -.18, .18, -.18, .18, 1.62, 1.70, (.7, .66, .58), dens=.4); s = (z1 - z0) / L; nq = 3
            for k in range(nq): u, v = L * k / nq, L * (k + 1) / nq; box('plaster', u, v, -.09, .09, s * u - .4, s * (u + v) / 2 + .32, (.86, .80, .68), 'd', dens=.45)
            for zz in (.5, 1.38): q('metal', [(.1, -.015, zz), (L - .1, -.015, zz + s * L), (L - .1, -.015, zz + .04 + s * L), (.1, -.015, zz + .04)], (0, -1, 0), (.05, .05, .055), dens=.2); q('metal', [(.1, .015, zz), (L - .1, .015, zz + s * L), (L - .1, .015, zz + .04 + s * L), (.1, .015, zz + .04)], (0, 1, 0), (.05, .05, .055), dens=.2)
            for u in np.arange(.25, L - .15, .16): u = float(u); box('metal', u - .009, u + .009, -.009, .009, .34 + s * u, 1.52 + s * u, (.05, .05, .055), 'ud', .15)
tab('cmentarz', 34.6, 1254.5, pi, 1.7, .74, 1.1, (.2, .15, .1)); light((33.4, 1254.5, G(34, 1254.5) + 2.6), (.6, 0, -1), .2, .2, (1, .86, .66), 160)
def macewa(x, y, a, h, w, typ, poch):
    """piaskowcowa płyta o łukowym zwieńczeniu, wyblakła i porośnięta mchem; bez napisów, bo te są nieczytelne"""
    k = los.uniform(.62, .95); kol = (1.0 * k, .93 * k, .80 * k); d = .10
    with ramka(x, y, G(x, y) - .12, a):
        n = 10; ob = [(-w / 2, 0), (w / 2, 0), (w / 2, h * .74)] + [((w / 2) * cos(t), h * .74 + (h * .26) * (sin(t) if typ else (1 if .8 < t < 2.3 else .55))) for t in np.linspace(0, pi, n)][1:-1] + [(-w / 2, h * .74)]; P = lambda u, v, s: (s * d / 2 + v * poch, u, v)
        for s in (-1, 1):
            for i in range(1, len(ob) - 1): q('plaster', [P(*ob[0], s), P(*ob[i], s), P(*ob[i + 1], s), P(*ob[i + 1], s)], (s, 0, 0), kol, dens=1)
        for i in range(len(ob)): u, v = ob[i], ob[(i + 1) % len(ob)]; q('plaster', [P(*u, -1), P(*v, -1), P(*v, 1), P(*u, 1)], (0, v[1] - u[1], u[0] - v[0]), tuple(.8 * c for c in kol), dens=.6)
        for z0, z1 in ((h * .16, h * .19), (h * .62, h * .66)): box('plaster', d / 2 + z0 * poch, d / 2 + z0 * poch + .018, -w * .40, w * .40, z0, z1, tuple(.88 * c for c in kol), 'l', dens=.6)
        kepa((0, 0, .1), .22, (0, 0, 1), (.08, .13, .05), 'zw', None, None, .3)
IN = CMEN.buffer(-4); n = 0
for r in range(5):
    for c in range(9):
        x, y = 52 + c * 5.0 + los.uniform(-.8, .8), 1204 + r * 7 + los.uniform(-.9, .9)
        if los.random() < .45 and IN.contains(Point(x, y)): macewa(x, y, pi + los.uniform(-.14, .14), los.uniform(.8, 1.5), los.uniform(.5, .72), los.random() < .7, los.uniform(-.12, .12)); n += 1
for _ in range(150):
    x, y = los.uniform(36, 111), los.uniform(1182, 1281)
    if IN.contains(Point(x, y)) and (los.random() < .35 or not (50 < x < 98 and 1200 < y < 1236)): (drzewo(x, y, g1(x, y), los.uniform(9, 14), 20) if los.random() < .75 else krzak(x, y, .8, .9, [(.06, .10, .035), (.08, .12, .04)], 14)) if _ < 95 else krzak(x, y, los.uniform(.3, .5), .35, [(.05, .11, .035), (.07, .13, .04)], 10)
print('plac i cmentarz', n, len(Q), flush=True)
# ================= domy, płoty, latarnie, pomosty, zieleń =================
domy(); BUDT = unary_union(BUD); PR = [LineString(q['p']) for q in D['inne'] if q['k'] == 'pier' and TER.contains(LineString(q['p']))]; WOLNE = TER.difference(unary_union([JEZ, PGR, HD, BLOTO, CMEN, RZEKA]).buffer(.3))
for l in droga_('Czeska', 'Retmańska', 'Cicha', 'Osiedle Marina'): l = l.intersection(TER.buffer(-3)); [(ploty_ulicy(k), lampy_ulicy(k)) for k in getattr(l, 'geoms', [l]) if k.geom_type == 'LineString' and k.length > 24]
POMP = unary_union([l.buffer(.8, cap_style='flat', join_style='mitre') for l in PR] + [LineString([l.coords[k], np.array(l.coords[k]) * 2 - np.array(l.coords[1 if k == 0 else -2])]).buffer(.8) for l in PR for k in (-1,) if False]) if PR else Polygon()
DOJ = []
for i, l in enumerate(PR):      # pomosty z mapy, dociągnięte do lądu
    c = [tuple(p) for p in l.coords]; konce = [c[0], c[-1]]; k = min(konce, key=lambda p: LAD.distance(Point(p))); lad = nearest_points(Point(k), LAD.buffer(-1.2))[1]; c = c if k == c[-1] else c[::-1]; c = c + [(lad.x, lad.y)] if math.dist(k, (lad.x, lad.y)) > .3 else c; pomost(c, 1.4 + .3 * (i % 2), .55, los.choice([(.95, .72, .52), (.70, .66, .60), (.82, .60, .42)]), 3.0, .02 * (i % 3)); DOJ.append(LineString(c).buffer(.75, join_style='mitre'))
POMP = unary_union(DOJ); wol = lambda x, y, r=1.5: RZEKA.contains(Point(x, y)) and RZEKA.boundary.distance(Point(x, y)) > r
for i, l in enumerate(PR):
    for s in (-1, 1):
        a, b = l.coords[0], l.coords[-1]; k = math.atan2(b[1] - a[1], b[0] - a[0]); m = l.interpolate(.35, True); x, y = m.x - s * 2.3 * sin(k), m.y + s * 2.3 * cos(k)
        if wol(x, y, 2) and POMP.distance(Point(x, y)) > 1.5 and los.random() < .8: OBI.append(dict(t=los.choice(['lodka', 'lodka', 'lodkap']), p=[round(x, 3), round(y, 3), .02], a=round(k + los.uniform(-.08, .08), 4), c=los.choice([[.05, .16, .30], [.42, .03, .03], [.70, .71, .70], [.20, .30, .12]])))
for n_, x, y, a in (('uczeska', -54, 1152.2, 0), ('umarina', -38, 1147, 0), ('uretman', 163, 1006, pi), ('ucicha', -50, 1021, 0)): znak(x, y, a, [(n_, 1.0, .24)], 2.3)
for x, y, a in ((-27, 1190, 1.9), (-44, 1205, 1.6), (-44.4, 1213, 1.55), (-46, 1228, 1.6), (26, 1229.1, 1.13), (66, 1143, 0), (-90, 1155.6, -.18)): zaparkuj(x, y, a)
for x, y, a in ((108, 1330, 0), (121, 1262, 0), (127, 1200, 0)): lawka(x, y, g1(x, y) + .03, a)
ZA = unary_union([JEZ, CHOD, PGR, BLOTO, HD, RZEKA, CMEN]).buffer(1.6); nl = las([Polygon(p).buffer(0) for p in D['las']] + [Polygon([(96, 1286), (112, 1282), (106, 1330), (92, 1370), (70, 1400), (60, 1395), (92, 1364)]).buffer(0), Polygon([(-30, 1300), (-20, 1296), (-24, 1360), (-14, 1390), (-34, 1380), (-42, 1350)]).buffer(0)], ZA, 62)
ogrody(110, ZA.buffer(.5), TER.buffer(-3)); nt = brzeg(sbox(90, 981, 195, 1423), 2.4, unary_union([POMP, Point(146, 1042).buffer(3)])); print('zieleń', nl, nt, len(Q), flush=True)
# ================= dane dla gry =================
WODA = RZEKA.difference(POMP); OBSZ = unary_union([LAD, POMP]).intersection(TER).difference(CMEN.buffer(.2)); BUD = BUD + BL; NAWY = [(CHOD, 2), (JEZ, 1), (PGR, 6), (BLOTO, 6), (POMP, 4)]; KOR_ = PODJ = Polygon(); CZYSTE = unary_union([TRASA.buffer(1.9), GR1.buffer(1.5), GR2.buffer(1.5), GR3.buffer(1.5), GR4.buffer(1.4), POMP])
SO = list(np.linspace(8, TRASA.length - 8, 22)); SZER = lambda s: 13; MAPA = [XG[0], YG[0], XG[1], YG[1]]; META = dict(miejsce=['Marina Serock', [-30, 1180, round(math.radians(40), 3)]])
NAPISY = [('Marina Serock', 30, 1330, 0, 12), ('Czeska', -90, 1160, -10, 10), ('Retmańska', 90, 1006, 0, 10), ('dawny cmentarz', 72, 1230, 0, 8)]
