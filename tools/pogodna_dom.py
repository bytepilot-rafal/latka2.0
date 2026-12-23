"""Pogodna 5: dom dziadków odtworzony ze zdjęć. Wykonywany przez pogodna.py.
u = metry wzdłuż elewacji od narożnika wschodniego na zachód, t = w głąb od lica (ujemne: w stronę ulicy), z = nad progiem."""
W5, G5 = 13.4, 8.7; TY = (1.62, 1.36, .90); BR5, WIN, BIEL = (.17, .10, .075), (.72, .12, .10), (2, 2, 1.95); PAR = (.80, .30, .20); PL5 = (.30, .19, .15)
UK5 = lambda: ramka(U5[0] - SW * FX[0], U5[1] - SW * FX[1], Z5, KAT5)
HOST = set()      # powierzchnie, które tylko zbierają światło dla drobnej geometrii leżącej na nich
P5 = lambda u, t, z: (SW + t, -u, z)
def B5(mat, u0, u1, t0, t1, z0, z1, col=(1, 1, 1), skip='', dens=1.0): box(mat, SW + min(t0, t1), SW + max(t0, t1), -max(u0, u1), -min(u0, u1), z0, z1, col, skip, dens)
def T5(mat, pts, r, col, n=7, dens=.5): tube(mat, [P5(*p) for p in pts], r, col, n, dens)
def mur(F, n, obr, otw=(), mat='plaster', tint=TY, dep=.2, dens=1.0, osc=None):
    """ściana z otworami: F(a, z, w głąb) → punkt, obr = wielokąt w układzie (a, z), otw = prostokąty (a0, a1, z0, z1)"""
    x0, y0, x1, y1 = obr.bounds; dz = lambda v: sorted({round(k, 4) for k in v}); X = dz([x0, x1] + [k for o in otw for k in o[:2]]); Y = dz([y0, y1] + [k for o in otw for k in o[2:4]] + [p[1] for p in obr.exterior.coords])
    for a, b in zip(X, X[1:]):
        for c, d in zip(Y, Y[1:]):
            if any(a > o[0] - .01 and b < o[1] + .01 and c > o[2] - .01 and d < o[3] + .01 for o in otw): continue
            h = obr.intersection(sbox(a, c, b, d))
            for h in getattr(h, 'geoms', [h]):
                if h.geom_type != 'Polygon' or h.area < .002: continue
                e = list(shapely.geometry.polygon.orient(h).exterior.coords)[:-1]; e = [p for k, p in enumerate(e) if abs((p[0] - e[k - 1][0]) * (e[(k + 1) % len(e)][1] - p[1]) - (p[1] - e[k - 1][1]) * (e[(k + 1) % len(e)][0] - p[0])) > 1e-5]
                for E in ([e] if len(e) == 4 else [[e[0], e[k], e[k + 1], e[k + 1]] for k in range(1, len(e) - 1)]): q(mat, [F(p[0], p[1], 0) for p in E], n, tint, dens=dens)
    for a, b, c, d, *_ in otw:
        m = F((a + b) / 2, (c + d) / 2, dep / 2)
        for (p, r) in (((a, c), (a, d)), ((b, c), (b, d)), ((a, d), (b, d)), ((a, c), (b, c))): P_ = [F(*p, 0), F(*r, 0), F(*r, dep), F(*p, dep)]; q(mat, P_, sub(m, [sum(k) / 4 for k in zip(*P_)]), osc or tint, dens=dens)
def okno5(F, n, a0, a1, z0, z1, dep, zasl, jasne=.9, rama=.07, slup=0, par=PAR, wyst=.07):
    """białe okno z firanką w głębi otworu i rudym parapetem"""
    def pl(a, b, c, d, w0, w1, mat='metal', col=BIEL, dens=.7):      # listwa: lico i boki
        q(mat, [F(a, c, w0), F(b, c, w0), F(b, d, w0), F(a, d, w0)], n, col, dens=dens); m = F((a + b) / 2, (c + d) / 2, w1)
        for (p, r) in (((a, c), (a, d)), ((b, c), (b, d)), ((a, d), (b, d)), ((a, c), (b, c))): P_ = [F(*p, w0), F(*r, w0), F(*r, w1), F(*p, w1)]; q(mat, P_, sub([sum(k) / 4 for k in zip(*P_)], m), col, dens=dens * .6)
    for a, b, c, d in ((a0, a0 + rama, z0, z1), (a1 - rama, a1, z0, z1), (a0 + rama, a1 - rama, z0, z0 + rama), (a0 + rama, a1 - rama, z1 - rama, z1)): pl(a, b, c, d, dep - .07, dep)
    s = rama + .035
    for k in range(slup): m = a0 + (a1 - a0) * (k + 1) / (slup + 1); pl(m - .045, m + .045, z0 + rama, z1 - rama, dep - .065, dep)
    A0, A1, Z0, Z1 = a0 + rama, a1 - rama, z0 + rama, z1 - rama; P_ = [F(A0, Z0, dep - .012), F(A1, Z0, dep - .012), F(A1, Z1, dep - .012), F(A0, Z1, dep - .012)]; lew = dot(crs(sub(P_[1], P_[0]), sub(P_[3], P_[0])), n) > 0; P_ = P_ if lew else [P_[1], P_[0], P_[3], P_[2]]; obraz(zasl, P_, n, 'obraz', (jasne, .5, 0))
    for a, b, c, d in ((A0, A0 + .035, Z0, Z1), (A1 - .035, A1, Z0, Z1), (A0, A1, Z0, Z0 + .035), (A0, A1, Z1 - .035, Z1)): pl(a, b, c, d, dep - .045, dep, col=(1.6, 1.6, 1.58), dens=.4)
    c = F((a0 + a1) / 2, (z0 + z1) / 2, dep - .10); LIGHTS.append((fp(c), fn(n), (a1 - a0) * .85, (z1 - z0) * .85, (1, .66, .36), (a1 - a0) * (z1 - z0) * 62 * jasne))
    if par: pl(a0 - .10, a1 + .10, z0 - .045, z0, -wyst, dep - .06, 'plaster', par, 1.0)
def kwiaty(u0, u1, t0, t1, z, h, kol, n, r=.055):
    """donica z pelargoniami: liście i drobne kwiaty"""
    listki(SW + t0, SW + t1, -u1, -u0, z, z + h * .75, [(.5, 1.0, .38), (.42, .85, .32)], n, .07)
    for _ in range(n): u, t, zz = R.uniform(u0, u1), R.uniform(t0 - .05, t1), z + h * R.uniform(.35, 1.1); kepa(P5(u, t, zz), r * R.uniform(.7, 1.2), (-1, 0, .6), kol, 1)
def krata(p0, p1, n, brzuch=.16, h=.98, kol=(.07, .065, .07), nn=(0, 0)):
    """kuta balustrada z wybrzuszonymi prętami; nn = kierunek na zewnątrz"""
    a, b = np.array(p0, float), np.array(p1, float); L = float(np.linalg.norm(b - a)); k = max(2, round(L / .125)); w = np.array((*nn, 0.))
    for zz, r in ((.10, .011), (h - .16, .011), (h, .021)): tube('metal', [tuple(a + (0, 0, zz)), tuple(b + (0, 0, zz))], r, kol, 5, .3)
    for i in range(k + 1):
        p = a + (b - a) * i / k; pr = [(0, .10), (.55, .16), (1, .30), (.86, .46), (.35, .64), (0, h - .16), (0, h)] if i % k else [(0, 0), (0, h)]; tube('metal', [tuple(p + w * brzuch * d + (0, 0, z)) for d, z in pr], .0075 if i % k else .016, kol, 4 if i % k else 6, .2)
        if i < k and i % 2 == 0: c = p + (b - a) * .5 / k; e = (b - a) / L; tube('metal', [tuple(c + w * brzuch * .55 + e * .045 * math.cos(t) + (0, 0, h - .30 + .045 * math.sin(t))) for t in np.linspace(0, 5.6, 8)], .006, kol, 3, .1)
zr = lambda t: 3.96 + .85 * (t if t <= G5 / 2 else G5 - t)      # wierzch połaci
OE, OW, OK = -.72, W5 + .88, .60      # wysunięcia dachu: wschód, zachód, okap
with UK5():
    # ---------- ściany parteru ----------
    lico = lambda t0: (lambda a, z, w: P5(a, t0 + w, z)); fr = (-1, 0, 0); O1, O2 = (1.21, 2.28, .90, 2.31), (3.73, 4.84, .90, 2.31)
    mur(lico(0), fr, sbox(0, 0, 6.54, 3.42), [O1, O2], dep=.20, osc=tuple(k * .96 for k in TY)); mur(lico(0), fr, sbox(6.54, 2.36, W5, 3.42), tint=TY)
    okno5(lico(0), fr, *O1, .20, 'firanka1'); okno5(lico(0), fr, *O2, .20, 'firanka2')
    B5('plaster', -.03, 6.56, -.035, 0, -.5, .24, (.62, .52, .40), 'rd'); B5('plaster', -.035, 0, -.03, G5 + .03, -.5, .24, (.62, .52, .40), 'd')
    B5('plaster', 1.34, 2.12, -.02, .13, .90, .905, (.4, .3, .2), dens=.3); B5('plaster', 1.45, 2.05, -.06, .10, .905, 1.03, (.42, .20, .13), dens=.8); kwiaty(1.42, 2.08, -.07, .11, 1.02, .36, (.42, .035, .06), 26); B5('metal', 3.90, 4.70, -.07, .09, .905, 1.04, (.06, .42, .16), dens=.8); kwiaty(3.94, 4.66, -.05, .08, 1.02, .13, (.45, .06, .04), 14, .04)
    # wnęka: ganek i wiata
    DR, OM, GA = (7.06, 8.06, .03, 2.08), (8.69, 9.19, 1.25, 2.05), (9.60, 12.08, .02, 2.08); GL = 1.4; zg = 2.72
    mur(lico(GL), fr, sbox(6.54, 0, 13.3, zg), [DR, OM, GA], dep=.14, osc=tuple(k * .96 for k in TY)); mur(lambda a, z, w: P5(6.54 + w * 0, a, z), (0, -1, 0), sbox(0, 0, GL, zg), tint=TY)
    q('plaster', [P5(6.54, 0, 2.36), P5(W5, 0, 2.36), P5(W5, .30, 2.36), P5(6.54, .30, 2.36)], (0, 0, -1), TY); q('plaster', [P5(6.54, .30, 2.36), P5(W5, .30, 2.36), P5(W5, .30, zg), P5(6.54, .30, zg)], (1, 0, 0), TY); q('plaster', [P5(6.54, .30, zg), P5(W5, .30, zg), P5(W5, GL, zg), P5(6.54, GL, zg)], (0, 0, -1), tuple(k * 1.05 for k in TY))
    obraz('drzwi', [P5(DR[0], GL + .06, DR[2]), P5(DR[1], GL + .06, DR[2]), P5(DR[1], GL + .06, DR[3]), P5(DR[0], GL + .06, DR[3])][::1], fr, 'znak', (1.35, 1.35, 1.32), 1.4)
    for a, b, c, d in ((DR[0] - .06, DR[0] + .02, 0, 2.13), (DR[1] - .02, DR[1] + .06, 0, 2.13), (DR[0] - .06, DR[1] + .06, 2.06, 2.13)): B5('metal', a, b, GL - .02, GL + .07, c, d, BIEL, 'r', .6)
    T5('metal', [(7.94, GL + .055, 1.04), (7.94, GL + .005, 1.04), (7.82, GL + .005, 1.035)], .011, (.9, .78, .4), 5, .3); B5('metal', 7.915, 7.965, GL + .045, GL + .06, .92, 1.16, (.9, .78, .4), 'r', .4); B5('metal', 7.92, 7.96, GL + .045, GL + .06, 1.32, 1.37, (.8, .7, .4), 'r', .3); B5('plaster', 7.0, 8.12, GL - .42, GL + .02, -.02, .035, (.75, .70, .62)); B5('deck', 7.14, 7.98, GL - .50, GL - .06, .03, .045, (1.6, 1.2, .8))
    okno5(lico(GL), fr, *OM, .14, 'firanka4', .55, .055)
    obraz('garaz', [P5(GA[0] + .02, GL + .12, GA[2]), P5(GA[1] - .02, GL + .12, GA[2]), P5(GA[1] - .02, GL + .12, GA[3]), P5(GA[0] + .02, GL + .12, GA[3])], fr, 'znak', (1.5, 1.5, 1.48), 1.0)
    for a, b in ((9.25, 9.82),): B5('plaster', a, b, 0, .42, 0, 2.36, TY, 'd')
    B5('plaster', 12.55, W5, 0, .42, 0, 2.36, TY, 'd'); B5('plaster', 9.21, 9.86, -.03, .45, 0, .18, (.62, .52, .40), 'd'); B5('plaster', 12.51, W5 + .03, -.03, .45, 0, .18, (.62, .52, .40), 'd')
    def latarenka(u, t, z):      # czarna kwadratowa latarenka pod stropem
        T5('metal', [(u, t, zg), (u, t, z + .26)], .008, (.04, .04, .04), 4, .2); B5('metal', u - .085, u + .085, t - .085, t + .085, z + .22, z + .25, (.05, .05, .05), dens=.4); B5('metal', u - .055, u + .055, t - .055, t + .055, z + .25, z + .28, (.05, .05, .05), dens=.3); B5('metal', u - .07, u + .07, t - .07, t + .07, z - .02, z, (.05, .05, .05), dens=.4)
        for a in (-1, 1):
            for b in (-1, 1): B5('metal', u + a * .072 - .008, u + a * .072 + .008, t + b * .072 - .008, t + b * .072 + .008, z, z + .22, (.05, .05, .05), 'ud', .2)
        box('glow', SW + t - .055, SW + t + .055, -u - .055, -u + .055, z + .01, z + .21, (1, .66, .34, .55), dens=0); light(P5(u, t, z + .10), None, .07, .07, (1, .66, .36), 300)
    latarenka(8.42, .95, 2.18); latarenka(11.2, .95, 2.18)
    for u in (3.45, 6.95):      # dwa kinkiety na ścianie ogrodowej
        B5('metal', u - .06, u + .06, G5 + .0, G5 + .10, 1.86, 2.02, (.05, .05, .05), dens=.3); B5('glow', u - .045, u + .045, G5 + .02, G5 + .12, 1.72, 1.86, (1, .74, .46, 1.0), dens=0); light(P5(u, G5 + .55, 1.80), None, .16, .16, (1, .74, .46), 170)
    for u, t in ((4.6, 15.2), (11.8, 14.4)):      # niskie lampki ogrodowe
        T5('metal', [(u, G5 + t - 8.7, -.1), (u, G5 + t - 8.7, .92)], .035, (.07, .07, .07), 6, .4); B5('glow', u - .06, u + .06, G5 + t - 8.76, G5 + t - 8.64, .92, 1.08, (1, .76, .48, .9), dens=0); B5('metal', u - .10, u + .10, G5 + t - 8.80, G5 + t - 8.60, 1.08, 1.11, (.07, .07, .07), dens=.4); light(P5(u, G5 + t - 8.7, 1.45), None, .16, .16, (1, .76, .48), 430)
    # tabliczka z numerem, rury spustowe, czujnik
    B5('metal', .51, .87, -.018, 0, 2.60, 2.90, (.5, .5, .5), 'r', .4); obraz('pog5', [P5(.51, -.02, 2.6), P5(.87, -.02, 2.6), P5(.87, -.02, 2.9), P5(.51, -.02, 2.9)], fr, 'znak', (1.25, 1.25, 1.25), 2.0); T5('metal', [(5.55, -.02, 3.28), (5.55, -.045, 3.28)], .035, (1.2, 1.2, 1.15), 8, .3)
    for u in (.17, W5 - .14):
        T5('metal', [(u - .05, -OK - .02, 3.36), (u - .03, -OK + .02, 3.24), (u, -.10, 2.98), (u, -.075, 2.86), (u, -.075, .28), (u, -.16, .12)], .047, BR5, 9, .5)
        for z in (.7, 1.6, 2.6): B5('metal', u - .06, u + .06, -.13, 0, z, z + .03, tuple(k * .7 for k in BR5), 'r', .2)
    # ---------- pozostałe ściany ----------
    sw = tuple(k * .97 for k in TY); top = 3.42; szcz = Polygon([(0, top), (G5, top), (G5, zr(G5) - .20), (G5 / 2, zr(G5 / 2) - .20), (0, zr(0) - .20)])
    WSCH, ZACH = (lambda a, z, w: P5(w, a, z)), (lambda a, z, w: P5(W5 - w, a, z)); BD = [(2.72, 3.77, 2.98, 5.02), (4.93, 5.98, 2.98, 5.02)]; AT = (4.10, 4.60, 5.78, 6.28); PZ = (5.4, 6.3, 1.0, 2.05); PE = (3.2, 4.4, .95, 2.2)
    mur(ZACH, (0, -1, 0), sbox(GL, 0, G5, top), [PZ, (BD[0][0], BD[0][1], 2.98, top), (BD[1][0], BD[1][1], 2.98, top)], tint=sw); mur(ZACH, (0, -1, 0), sbox(0, 2.36, GL, top), tint=sw); mur(ZACH, (0, -1, 0), szcz, [(BD[0][0], BD[0][1], top, 5.02), (BD[1][0], BD[1][1], top, 5.02), AT], tint=sw)
    q('plaster', [P5(12.62, GL + .01, 0), P5(W5, GL, 0), P5(W5, GL, zg), P5(12.62, GL, zg)], fr, TY); okno5(ZACH, (0, -1, 0), *PZ, .18, 'firanka4', .9)
    mur(WSCH, (0, 1, 0), sbox(0, 0, G5, top), [PE, (BD[0][0], BD[0][1], 2.98, top), (BD[1][0], BD[1][1], 2.98, top)], tint=sw); mur(WSCH, (0, 1, 0), szcz, [(BD[0][0], BD[0][1], top, 5.02), (BD[1][0], BD[1][1], top, 5.02), AT], tint=sw); okno5(WSCH, (0, 1, 0), *PE, .18, 'firanka1', .75)
    TYL = lambda a, z, w: P5(a, G5 - w, z); OT = [(1.4, 2.7, .95, 2.3), (4.2, 6.2, .1, 2.3), (8.2, 9.4, .95, 2.3)]; mur(TYL, (1, 0, 0), sbox(0, 0, W5, top), OT, tint=sw, dens=1.0)
    for k, o in enumerate(OT): okno5(TYL, (1, 0, 0), *o, .18, 'firanka3' if k == 1 else 'firanka1', (.8, 1.0, .12)[k], slup=k == 1)
    for F_, n_, s in ((ZACH, (0, -1, 0), 1), (WSCH, (0, 1, 0), -1)):
        ue = W5 if s > 0 else 0
        for k, o in enumerate(BD): okno5(F_, n_, *o, .18, 'firanka3', (.95, .6)[k] if s > 0 else (.10, .10)[k], .085, par=None)
        okno5(F_, n_, *AT, .14, 'firanka4', .25, .05, par=None)
        # balkon: płyta z wiśniowym brzegiem i brzuchata balustrada
        a, b, d = 2.05, 6.65, 1.12; e0, e1 = (ue, ue + d) if s > 0 else (-d, 0); B5('plaster', e0, e1, a, b, 2.74, 2.93, (1.15, 1.08, .95)); B5('metal', *((ue + d, ue + d + .03) if s > 0 else (-d - .03, -d)), a - .03, b + .03, 2.72, 2.95, WIN, dens=.5)
        for t in (a - .03, b): B5('metal', e0, e1, t, t + .03, 2.72, 2.95, WIN, dens=.5)
        uo = ue + s * (d - .05); krata(P5(uo, a + .04, 2.93), P5(uo, b - .04, 2.93), 0, nn=(0, -s)); krata(P5(ue + s * .02, a + .04, 2.93), P5(uo, a + .04, 2.93), 0, nn=(-1, 0)); krata(P5(ue + s * .02, b - .04, 2.93), P5(uo, b - .04, 2.93), 0, nn=(1, 0))
        T5('metal', [(ue, 4.35, 4.62), (ue + s * .10, 4.35, 4.66), (ue + s * .16, 4.35, 4.58)], .014, (.05, .05, .05), 5, .2); T5('glow', [(ue + s * .16, 4.35, 4.56), (ue + s * .16, 4.35, 4.46), (ue + s * .16, 4.35, 4.38)], [.05, .075, .03], (1, .68, .36, .55 if s > 0 else .04), 8, 0)
        if s > 0: light(P5(ue + .30, 4.35, 4.45), None, .08, .08, (1, .68, .38), 85)
        # rudy sufit wysuniętego dachu, płatwie, deski wiatrowe
        ug = OW if s > 0 else OE
        for t0, t1, z0, z1 in ((-OK, G5 / 2, zr(-OK), zr(G5 / 2)), (G5 / 2, G5 + OK, zr(G5 / 2), zr(-OK))):
            for k in range(6): h_ = lambda v: z0 + (z1 - z0) * (v - t0) / (t1 - t0); v0, v1 = t0 + (t1 - t0) * k / 6, t0 + (t1 - t0) * (k + 1) / 6 - .012; q('plaster', [P5(ue, v0, h_(v0) - .19), P5(ug, v0, h_(v0) - .19), P5(ug, v1, h_(v1) - .19), P5(ue, v1, h_(v1) - .19)], (0, 0, -1), (.62, .30, .20))
            q('metal', [P5(ug, t0, z0 - .24), P5(ug, t1, z1 - .24), P5(ug, t1, z1 + .03), P5(ug, t0, z0 + .03)], n_, WIN, dens=.8); q('metal', [P5(ug - s * .03, t0, z0 - .24), P5(ug - s * .03, t1, z1 - .24), P5(ug - s * .03, t1, z1), P5(ug - s * .03, t0, z0)], (0, s, 0), WIN, dens=.4); q('metal', [P5(ug, t0, z0 - .24), P5(ug, t1, z1 - .24), P5(ug - s * .03, t1, z1 - .24), P5(ug - s * .03, t0, z0 - .24)], (0, 0, -1), WIN, dens=.3)
            q('metal', [P5(ug + s * .012, t0, z0 + .03), P5(ug + s * .012, t1, z1 + .03), P5(ug - s * .13, t1, z1 + .055), P5(ug - s * .13, t0, z0 + .055)], (0, 0, 1), (.95, .26, .22), dens=.4)
        for t in (.12, 2.3, G5 / 2, 6.4, G5 - .12): B5('plaster', ue, ug - s * .05, t - .07, t + .07, zr(t) - .37, zr(t) - .20, (.55, .26, .17), dens=.6)
    for s, u0 in ((1, 11.9), (1, 12.2)): pass
    B5('metal', W5 + .50, W5 + .52, 3.0, 4.1, 3.05, 3.86, (.05, .07, .16), dens=.4); B5('metal', W5 + .50, W5 + .52, 4.2, 4.75, 3.2, 3.86, (.55, .56, .60), dens=.4); T5('metal', [(W5 + .51, 2.3, 3.88), (W5 + .51, 6.3, 3.88)], .006, (.7, .7, .7), 4, .2)      # pranie na balkonie
    # ---------- okap: podbitka, wiśniowa deska, rynna ----------
    for t0, t1, s in ((-OK, 0, -1), (G5, G5 + OK, 1)):
        for k in range(4): a, b = t0 + (t1 - t0) * k / 4, t0 + (t1 - t0) * (k + 1) / 4 - .008; q('plaster', [P5(OE, a, 3.25), P5(OW, a, 3.25), P5(OW, b, 3.25), P5(OE, b, 3.25)], (0, 0, -1), (.50, .24, .17), dens=.7)
        tt = -OK if s < 0 else G5 + OK; q('metal', [P5(OE, tt, 3.21), P5(OW, tt, 3.21), P5(OW, tt, 3.43), P5(OE, tt, 3.43)], (s, 0, 0), WIN, dens=.8); T5('metal', [(OE - .02, tt + s * .07, 3.385), (OW + .02, tt + s * .07, 3.365)], .072, BR5, 9, .4)
        for u in np.arange(OE + .3, OW, .85): B5('metal', float(u) - .012, float(u) + .012, tt, tt + s * .15, 3.29, 3.44, tuple(k * .75 for k in BR5), dens=.15)
    # ---------- blachodachówka: prawdziwa fala i stopnie ----------
    KO = math.sqrt(1 + .85 ** 2); FA, ST = .205, .35; tw = random.Random(5); fala5 = lambda f: .030 * (max(0, math.sin(2 * math.pi * f)) ** .8 if f < .5 else 0) + .004
    for s in (0, 1):
        F = (lambda t: t) if s == 0 else (lambda t: G5 - t); n0 = Vector((-.85, 0, 1) if s == 0 else (.85, 0, 1)).normalized(); w_ = lambda u, t, h: tuple(Vector(P5(u, F(t), zr(t))) + n0 * h); hosty = []; NH = 6
        for k in range(NH): a, b = OE + (OW - OE) * k / NH, OE + (OW - OE) * (k + 1) / NH; HOST.add(len(Q)); hosty.append(len(Q)); q('metal', [w_(a, -OK, -.012), w_(b, -OK, -.012), w_(b, G5 / 2, -.012), w_(a, G5 / 2, -.012)], tuple(n0), (.80, .44, .36), dens=1.0); HK = Q[-1][1][0]; odw = abs(HK[0] - fp(w_(a, -OK, 0))[0]) + abs(HK[1] - fp(w_(a, -OK, 0))[1]) > .3; hosty[-1] = (hosty[-1], odw)
        rz = round((G5 / 2 + OK) * KO / ST); pod = [0, .12, .25, .38, .5] if s == 0 else [0, .25, .5]
        for i in range(rz):
            t0, t1 = -OK + (G5 / 2 + OK) * i / rz, -OK + (G5 / 2 + OK) * (i + 1) / rz; nf = int((OW - OE) / FA)
            for j in range(nf):
                ua = OE + (OW - OE) * j / nf; wa = min(1, max(0, (ua - 3.2) / 3.4)); wa = wa * wa * (3 - 2 * wa) if s == 0 else .75; g_ = tw.uniform(.88, 1.12) * (1 - .10 * (i % 2)); c = tuple((x * (1 - wa) + y * wa) * g_ for x, y in zip((1.0, .66, .47), (.88, .40, .325))); fs = pod + [1.0]
                for f0, f1 in zip(fs, fs[1:]):
                    a, b = ua + f0 * FA, ua + f1 * FA; h0, h1 = fala5(f0), fala5(f1); dh = (h1 - h0) / (b - a); mid = [(dh_, 1) for dh_ in ((h0 - fala5(max(0, f0 - .12))) / .025 if f0 > 0 else .9, (fala5(min(.5, f1 + .12)) - h1) / .025 if f1 < .5 else -.9)] if f1 <= .5 else [(0, 1), (0, 1)]
                    ns = [tuple((n0 * 1 + Vector((0, m[0], 0)) + n0 * 0).normalized()) for m in mid]; kh = min(NH - 1, int((a - OE) / (OW - OE) * NH)); u0 = lambda u: min(1, max(0, (u - OE) / (OW - OE) * NH - kh)); v0 = lambda t: (t + OK) / (G5 / 2 + OK); hid, od = hosty[kh]; st4 = [(u0(a), v0(t0)), (u0(b), v0(t0)), (u0(b), v0(t1)), (u0(a), v0(t1))]
                    q('metal', [w_(a, t0, h0 + .022), w_(b, t0, h1 + .022), w_(b, t1, h1), w_(a, t1, h0)], tuple(n0), c, dens=('host', hid, st4, od), ns=[ns[0], ns[1], ns[1], ns[0]])
                    if s == 0: st5 = [st4[0], st4[1], st4[1], st4[0]]; q('metal', [w_(a, t0 - .004, h0 - .004), w_(b, t0 - .004, h1 - .004), w_(b, t0, h1 + .022), w_(a, t0, h0 + .022)], tuple(Vector((-1, 0, -.1)) if s == 0 else Vector((1, 0, -.1))), tuple(k * .55 for k in c), dens=('host', hid, st5, od))
    zk = zr(G5 / 2); T5('metal', [(u, G5 / 2, zk + .028 + .012 * (k % 2)) for k, u in enumerate(np.arange(OE, OW + .01, .19))], .085, (.78, .25, .22), 8, .3)
    # ---------- komin, wywiewka, okna dachowe ----------
    c0, c1, k0, k1 = 5.75, 6.72, 3.32, 4.08; KM = (1.35, 1.22, .92); B5('plaster', c0, c1, k0, k1, 6.5, 7.72, KM, 'd', 1.2); B5('metal', c0 - .04, c1 + .04, k0 - .05, k1 + .04, zr(k0) - .02, zr(k0) + .13, (.95, .24, .20), dens=.5); B5('plaster', c0 - .05, c1 + .05, k0 - .05, k1 + .05, 7.40, 7.47, KM, dens=.8); B5('plaster', c0 - .03, c1 + .03, k0 - .03, k1 + .03, 7.72, 7.95, tuple(k * .9 for k in KM), dens=.9); B5('metal', c0 - .08, c1 + .08, k0 - .08, k1 + .08, 7.95, 8.04, (.85, .20, .17), dens=.6)
    for k in range(3): u = c0 + .13 + k * .27; B5('metal', u, u + .17, k0 - .036, k0 - .028, 7.77, 7.91, (.012, .012, .014), dens=.4)
    T5('metal', [(5.42, 4.0, zr(4.0) - .05), (5.42, 4.0, zr(4.0) + .18), (5.42, 4.0, zr(4.0) + .20), (5.42, 4.0, zr(4.0) + .50)], [.12, .075, .06, .06], (.95, .24, .20), 10, .4); T5('metal', [(5.42, 4.0, zr(4.0) + .50), (5.42, 4.0, zr(4.0) + .53), (5.42, 4.0, zr(4.0) + .62), (5.42, 4.0, zr(4.0) + .67)], [.06, .11, .11, .02], (.95, .24, .20), 10, .4)
    def dachowe(u, w, t0, t1, otw):
        n0 = Vector((-.85, 0, 1)).normalized(); f = lambda uu, tt, h: tuple(Vector(P5(uu, tt, zr(tt))) + n0 * h); a, b = u - w / 2, u + w / 2; cz = (.13, .13, .14)
        for p, r, s_, e in ((a - .07, a + .05, t0 - .04, t1 + .04), (b - .05, b + .07, t0 - .04, t1 + .04), (a, b, t0 - .05, t0 + .04), (a, b, t1 - .04, t1 + .05)):
            for P_, nn in (([f(p, s_, .11), f(r, s_, .11), f(r, e, .11), f(p, e, .11)], n0), ([f(p, s_, 0), f(r, s_, 0), f(r, s_, .11), f(p, s_, .11)], Vector((-1, 0, 0))), ([f(p, s_, 0), f(p, e, 0), f(p, e, .11), f(p, s_, .11)], Vector((0, 1, 0))), ([f(r, s_, 0), f(r, e, 0), f(r, e, .11), f(r, s_, .11)], Vector((0, -1, 0)))): q('metal', P_, tuple(nn), cz, dens=.6)
        q('metal', [f(a - .22, t0 - .24, .045), f(b + .22, t0 - .24, .045), f(b + .22, t0 - .04, .06), f(a - .22, t0 - .04, .06)], tuple(n0), (.24, .20, .19), dens=.6)      # fartuch z ołowiu
        hh = lambda tt: .13 if not otw else .06 + .30 * (1 - (tt - t0) / (t1 - t0)) - .09 * (tt - t0) / (t1 - t0) * 0; rr = lambda uu, tt, d=0: f(uu, tt, hh(tt) + d)
        if otw: obraz('firanka4', [f(a + .05, t0 + .04, .05), f(b - .05, t0 + .04, .05), f(b - .05, t1 - .04, .05), f(a + .05, t1 - .04, .05)], tuple(n0), 'obraz', (.6, .5, 0))
        P_ = [rr(a + .04, t0 + .05), rr(b - .04, t0 + .05), rr(b - .04, t1 - .05), rr(a + .04, t1 - .05)]; W_g, H_g = w - .08, (t1 - t0 - .1) * KO; q('glass', P_, tuple(n0), (.30, (5.5) / 16, .85, 0), [(0, 0), (W_g, 0), (W_g, H_g), (0, H_g)], (W_g, H_g), 0) if False else obraz('firanka4', P_, tuple(n0), 'obraz', (.35, .5, 0)) if not otw else q('metal', P_, tuple(n0), (.05, .06, .075), dens=.8)
        for p, r, s_, e in ((a, a + .07, t0, t1), (b - .07, b, t0, t1), (a, b, t0, t0 + .06), (a, b, t1 - .06, t1)): q('metal', [rr(p, s_, .02), rr(r, s_, .02), rr(r, e, .02), rr(p, e, .02)], tuple(n0), (.5, .5, .5) if otw else (.16, .16, .17), dens=.5)
        if otw: q('metal', [f(a, t0, .11), f(b, t0, .11), rr(b, t0, .02), rr(a, t0, .02)], (-1, 0, 0), (.03, .03, .03), dens=.3)
    dachowe(5.18, .80, .72, 1.72, False); dachowe(7.42, .80, .78, 1.75, True)
    # ---------- ogródek od frontu ----------
    # studnia z gontowym daszkiem i koło od wozu
    DW, GO = (.42, .20, .13), (.55, .22, .15); su, st = 2.08, -1.75; B5('deck', su - .42, su + .42, st - .40, st + .40, 0, .62, (2, .95, .6), 'd')
    for k in range(4): B5('plaster', su - .45, su + .45, st - .43, st + .43, .02 + k * .16, .15 + k * .16, DW, 'ud', .6)
    for a in (-.42, .42): B5('plaster', su + a - .035, su + a + .035, st - .04, st + .04, .6, 1.42, DW, dens=.4)
    for s in (-1, 1):
        for k in range(5):      # gonty
            x0, x1 = .62 - k * .12, .62 - (k + 1) * .12 - .03; z0, z1 = 1.10 + k * .085, 1.10 + (k + 1) * .085 + .02
            for m in range(9): a = su - .78 + m * .173; q('plaster', [P5(a, st + s * x0, z0), P5(a + .165, st + s * x0, z0), P5(a + .165, st + s * max(0, x1), z1), P5(a, st + s * max(0, x1), z1)], (s, 0, 1.2), tuple(v * tw.uniform(.75, 1.2) for v in GO), dens=.8)
    T5('deck', [(su - .40, st, .98), (su + .40, st, .98)], .06, (2, 1.1, .7), 8, .4); T5('metal', [(su, st, .98), (su, st, .62)], .008, (.5, .4, .3), 4, .2); T5('metal', [(su + .42, st, .98), (su + .52, st, .98), (su + .52, st, 1.12)], .01, (.2, .2, .2), 4, .2)
    def kolo(u, t, z, r, kol=(.42, .24, .15), sz=10, kat=0.):
        T5('plaster', [(u + r * math.cos(a) * math.cos(kat), t + r * math.cos(a) * math.sin(kat), z + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 21)], .028, kol, 6, .4); [T5('plaster', [(u, t, z), (u + r * math.cos(a) * math.cos(kat), t + r * math.cos(a) * math.sin(kat), z + r * math.sin(a))], .016, kol, 4, .3) for a in np.arange(0, 2 * math.pi, 2 * math.pi / sz)]; T5('plaster', [(u - .05 * math.sin(kat), t - .05, z), (u, t + .05, z)], .06, kol, 8, .3)
    kolo(3.05, -1.55, .42, .42, kat=.12)
    # różowy rower oparty o ścianę
    ro, rz5 = (1.5, .34, .52), (.035, .035, .04); ut = lambda u, z: (u, -.32 - .10 * (1 - z), z)
    for u in (5.02, 6.06): T5('metal', [ut(u + .33 * math.cos(a), .34 + .33 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 19)], .016, rz5, 5, .2); [T5('metal', [ut(u, .34), ut(u + .32 * math.cos(a), .34 + .32 * math.sin(a))], .003, (.7, .7, .7), 3, .1) for a in np.arange(0, 6.28, .45)]
    for p in ([ut(5.02, .34), ut(5.20, .86)], [ut(5.18, .78), ut(5.62, .30)], [ut(5.62, .30), ut(5.78, .84)], [ut(6.06, .34), ut(5.62, .30)], [ut(6.06, .34), ut(5.76, .72)], [ut(5.19, .82), ut(5.66, .46)]): T5('metal', p, .016, ro, 6, .3)
    T5('metal', [ut(5.20, .86), ut(5.22, .98), ut(5.12, 1.02)], .013, (.7, .7, .7), 5, .2); T5('metal', [(5.12, -.62, 1.0), (5.10, -.36, 1.03), (5.12, -.08, 1.0)], .012, (.6, .6, .6), 5, .2); T5('metal', [ut(5.72, .87), ut(5.95, .90)], [.035, .075], rz5, 7, .3)
    # tuje, doniczki, kamienie rabaty
    for k in range(16): u = -7.5 + k * .74; B5('plaster', u, u + tw.uniform(.25, .5), -.62 - tw.uniform(0, .2), -.4, -.05, tw.uniform(.08, .18), (.7, .66, .58), dens=.5)
FLAGI = []      # skrzyżowane flagi na ukośnych drzewcach: tkanina faluje w grze
with UK5():
    for s in (-1, 1):
        o = (9.50 + (0 if s > 0 else -.02), -.02, 2.20); e = (o[0] + s * .62, -.72, 3.02); T5('metal', [o, e], .012, (.75, .6, .42), 5, .3); T5('metal', [e, (e[0] + s * .012, e[1] - .015, e[2] + .02)], [.018, .005], (.8, .7, .4), 5, .2)
        L = [e[k] - o[k] for k in range(3)]; a, b = [tuple(o[k] + L[k] * f for k in range(3)) for f in (.98, .40)]; FLAGI.append([[round(v, 3) for v in fp(P5(*p))] for p in (a, b)] + [s])
    # auto na podjeździe (rysowane modelem z miasta), relingi osobno
    p = fp(P5(11.15, -1.35, .03)); AUTO5 = dict(t='hatch', p=[round(v, 3) for v in p], a=round(KAT5, 4), c=[.55, .025, .02]); auto_bryla(SW - 1.35, -11.15, .03, 0, (.5, .03, .03), False)
    for t in (-1.75, -.95): T5('metal', [(10.52, t, 1.50), (10.50, t, 1.585), (11.80, t, 1.585), (11.78, t, 1.50)], .018, (.03, .03, .035), 5, .3)
    for u in (10.72, 11.58): T5('metal', [(u, -2.0, 1.60), (u, -.75, 1.60)], .016, (.03, .03, .035), 5, .3)
# światło okien i lampy na podjeździe widać na kostce; dodatkowe miękkie światło z ganku
