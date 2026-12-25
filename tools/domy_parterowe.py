# Współczesne parterowe domy z obrysów (sektor_polana.py): dach dwuspadowy z blachy na rąbek albo kopertowy z płaskiej dachówki, garaż w bryle, podcienie, kominy, antena.
# Dach powstaje z płaszczyzn: w każdym miejscu widać tylko tę, która jest najwyżej, więc skrzydła przenikają się jak w prawdziwej więźbie i nic nie leży podwójnie.
GRAF, BRAZ, BIALY = (.085, .09, .10), (.30, .145, .07), (1.32, 1.32, 1.29)
def _skos(P_):
    c = list(P_.minimum_rotated_rectangle.exterior.coords); a, b = c[0], c[1]; d = c[2]; a_ = math.atan2(b[1] - a[1], b[0] - a[0]) if math.dist(a, b) > math.dist(b, d) else math.atan2(d[1] - b[1], d[0] - b[0]); return a_
def _siatka(P_, tol=.7):
    """prostokątny obrys na własnej siatce: współrzędne x, y i pełne kratki"""
    def gr(v):
        o = []
        for t in sorted(v):
            if o and t - o[-1][-1] < tol: o[-1].append(t)
            else: o.append([t])
        return [sum(k) / len(k) for k in o]
    c = list(P_.exterior.coords); X, Y = gr([p[0] for p in c]), gr([p[1] for p in c]); K = [[P_.intersection(sbox(X[i], Y[j], X[i + 1], Y[j + 1])).area > .5 * (X[i + 1] - X[i]) * (Y[j + 1] - Y[j]) for j in range(len(Y) - 1)] for i in range(len(X) - 1)]
    return X, Y, K
def _prostokaty(P_):
    X, Y, K = _siatka(P_, .3); n, m = len(K), len(K[0]); R_ = []
    for i0 in range(n):
        for i1 in range(i0 + 1, n + 1):
            for j0 in range(m):
                for j1 in range(j0 + 1, m + 1):
                    if all(K[i][j] for i in range(i0, i1) for j in range(j0, j1)): R_.append((X[i0], Y[j0], X[i1], Y[j1]))
    zaw = lambda a, b: b[0] <= a[0] + .01 and b[1] <= a[1] + .01 and b[2] >= a[2] - .01 and b[3] >= a[3] - .01
    return [r for r in R_ if not any(r != s and zaw(r, s) for s in R_)]
def _wieksze(pl, pj, zap=1e-4):
    """półpłaszczyzna, w której pj leży wyżej niż pl; None = nigdzie, True = wszędzie"""
    a, b, c = pj[0] - pl[0], pj[1] - pl[1], pj[2] - pl[2] - zap; l = math.hypot(a, b)
    if l < 1e-6: return True if c > 0 else None
    n = (a / l, b / l); o = (-n[0] * c / l, -n[1] * c / l); t = (-n[1], n[0]); W_ = 90; return Polygon([(o[0] + t[0] * W_, o[1] + t[1] * W_), (o[0] - t[0] * W_, o[1] - t[1] * W_), (o[0] - t[0] * W_ + n[0] * W_, o[1] - t[1] * W_ + n[1] * W_), (o[0] + t[0] * W_ + n[0] * W_, o[1] + t[1] * W_ + n[1] * W_)])
def otwor(mat, tint, w, H, y0, y1, zt, gl, rysuj):
    """drzwi albo brama w glifie: ościeża i nadproże, a w głębi to, co narysuje rysuj(x)"""
    X, XI = SW, SW + gl; q(mat, [(X, y0, 0), (XI, y0, 0), (XI, y0, zt), (X, y0, zt)], (0, 1, 0), tint, dens=.6); q(mat, [(X, y1, 0), (XI, y1, 0), (XI, y1, zt), (X, y1, zt)], (0, -1, 0), tint, dens=.6); q(mat, [(X, y0, zt), (XI, y0, zt), (XI, y1, zt), (X, y1, zt)], (0, 0, -1), tint, dens=.6); q('paving', [(X - .02, y0, .02), (XI, y0, .02), (XI, y1, .02), (X - .02, y1, .02)], (0, 0, 1), (.7, .7, .72), dens=.6); rysuj(XI)
def brama_gar(y0, y1, zt, kol):
    def r(x):
        n = 5; h = zt / n; m = 'deck' if kol[0] > 1.5 * kol[2] else 'metal'
        for i in range(n): box(m, x - .03, x + .02, y0, y1, i * h + .008, (i + 1) * h - .008, tuple(v * (4.2 if m == 'deck' else 1) for v in kol), 'r', dens=.6)
        q('metal', [(x - .005, y0, 0), (x - .005, y1, 0), (x - .005, y1, zt), (x - .005, y0, zt)], (-1, 0, 0), (.02, .02, .02), dens=.2)
    return r
def drzwi_dom(y0, y1, zt, kol):
    def r(x):
        d = tuple(v * 4.2 for v in kol) if kol[0] > 1.5 * kol[2] else kol; m = 'deck' if d is not kol else 'metal'; ys = y0 + (y1 - y0) * .72; box('metal', x - .05, x, y0, y1, zt - .07, zt, kol, 'r', dens=.4); box(m, x - .04, x, y0 + .05, ys, .03, zt - .07, d, 'r', dens=.8); [box(m, x - .055, x - .04, y0 + .15, ys - .1, .25 + i * .45, .27 + i * .45, tuple(v * .6 for v in d), 'r', dens=.3) for i in range(4)]
        q('glass', [(x - .02, ys + .05, .1), (x - .02, y1 - .05, .1), (x - .02, y1 - .05, zt - .08), (x - .02, ys + .05, zt - .08)], (-1, 0, 0), (.5, 3.5 / 16, .6), [(0, 0), (.3, 0), (.3, 2), (0, 2)], (.3, 2), 0); [box('metal', x - .05, x, a - .025, a + .025, 0, zt, kol, 'r', dens=.3) for a in (y0 + .025, ys + .025, y1 - .025)]; tube('metal', [(x - .09, ys - .12, .7), (x - .09, ys - .12, 1.5)], .014, (.6, .6, .62), 6, .3)
    return r
def dom_parter(P_, cel, dach_='rabek', kol=GRAF, tint=BIALY, stol=BRAZ, garaz=2, H=2.85, k_=None, os_=None, stan=0, los_=None):
    """zwraca dict: z podłogi, środek bramy garażowej i drzwi w świecie, kierunek frontu. stan=1: sam mur bez dachu (budowa)"""
    P_ = shapely.geometry.polygon.orient(P_); r_ = los_ or random.Random(int(P_.centroid.x * 7)); c = P_.centroid; a = _skos(P_); ca, sa = cos(a), sin(a); L_ = lambda p: ((p[0] - c.x) * ca + (p[1] - c.y) * sa, -(p[0] - c.x) * sa + (p[1] - c.y) * ca); W_ = lambda x, y: (c.x + x * ca - y * sa, c.y + x * sa + y * ca)
    X, Y, K = _siatka(shapely.transform(P_, lambda v: np.array([L_(p) for p in v]))); OB = unary_union([sbox(X[i], Y[j], X[i + 1], Y[j + 1]) for i in range(len(K)) for j in range(len(K[0])) if K[i][j]]); OB = max(getattr(OB, 'geoms', [OB]), key=lambda p: p.area); OB = shapely.geometry.polygon.orient(Polygon(OB.exterior).simplify(.01))
    DA = Polygon(OB.buffer(1.7, join_style='mitre').buffer(-1.7, join_style='mitre').exterior).simplify(.01) if not stan else OB; z = max(g1(*W_(*p)) for p in OB.exterior.coords) + .16; f = np.array(cel) - (c.x, c.y); f = f / np.linalg.norm(f); f = (f[0] * ca + f[1] * sa, -f[0] * sa + f[1] * ca); W = dict(z=z, a=a, f=f)
    kr = [(a_, b_) for a_, b_ in zip(OB.exterior.coords, OB.exterior.coords[1:])]; nn = lambda e: np.array((e[1][1] - e[0][1], e[0][0] - e[1][0])) / math.dist(*e); fr = [e for e in kr if nn(e) @ f > .75 and math.dist(*e) > 3.2]; ga = max(fr, key=lambda e: float((np.array(e[0]) + e[1]) @ f) / 2 + (2 if 3.6 < math.dist(*e) < 8.5 else 0)) if fr and garaz else None
    dr = max([e for e in kr if e is not ga and math.dist(*e) > 1.5], key=lambda e: 3 * float(nn(e) @ f) - (.12 * float(np.linalg.norm((np.array(e[0]) + e[1]) / 2 - (np.array(ga[0]) + ga[1]) / 2)) if ga else 0) + min(1, math.dist(*e) / 3)); klocki.RAMA[0] = stol if stol is not BRAZ else (.17, .085, .045); mt = 'plaster'
    for e in kr:
        A_, B_ = W_(*e[0]), W_(*e[1]); w = math.dist(A_, B_); n = float(nn(e) @ f); O_ = []      # otwory: (y0, y1, z0, z1, rodzaj); y rośnie od B do A
        if e is ga:
            gw = min(5.0 if garaz == 2 and w > 6.2 else 2.7, w - .8); m = w / 2 if w < gw + 3.2 else gw / 2 + .7; O_.append((m - gw / 2, m + gw / 2, 0, 2.25, 'g'))
            if w - m - gw / 2 > 2.2: O_.append((m + gw / 2 + .6, m + gw / 2 + 1.8, 0, 2.2, 'd') if dr is None else (m + gw / 2 + .7, min(w - .6, m + gw / 2 + 2.2), .9, 2.25, 'o'))
        elif e is dr:
            m = w / 2 if w < 4.4 else .28 * w; O_.append((m - .62, m + .62, 0, 2.2, 'd'))
            if w > 4.4: s_ = m + 1.5; O_ += [(y, y + 1.3, .9, 2.25, 'o') for y in np.arange(s_, w - 1.8, 3.1)]
        elif w > 2.2:
            k = max(1, int(w / 3.7)); s_ = w / k
            for i in range(k): m = (i + .5) * s_; ta = n < -.6 and s_ > 2.7; ww = 2.3 if ta and i % 2 == 0 else .7 if abs(n) < .5 and r_.random() < .35 else min(1.5, s_ - .9); O_.append((m - ww / 2, m + ww / 2, .06 if ta and i % 2 == 0 else 1.35 if ww < .8 else .9, 2.25 if ww > .8 else 2.1, 'o'))
        O_.sort()
        with na_krawedzi(A_, B_, z):
            q('plaster', [(SW - .015, 0, -1.4), (SW - .015, w, -1.4), (SW - .015, w, .02), (SW - .015, 0, .02)], (-1, 0, 0), (.33, .33, .34), dens=.5); y = 0
            for i, (y0, y1, z0, z1, ro) in enumerate(O_):
                yk = w if i == len(O_) - 1 else (y1 + O_[i + 1][0]) / 2
                if ro == 'o' and not stan: window(1, y, yk, 0, H, y0, y1, z0, z1, mt, tint, False, r_.choice([.02, .02, .35, .75]), r_.randrange(8), r_.choice([.5, .6, .8]), .24)
                else:
                    for a_, b_, c_, d_ in ((y, y0, 0, H), (y1, yk, 0, H), (y0, y1, z1, H), (y0, y1, 0, z0)): b_ - a_ > .01 and d_ - c_ > .01 and q(mt, [(SW, a_, c_), (SW, b_, c_), (SW, b_, d_), (SW, a_, d_)], (-1, 0, 0), tint, dens=.6)
                    if stan: [q(mt, [(SW, v, z0), (SW + .24, v, z0), (SW + .24, v, z1), (SW, v, z1)], (0, s_, 0), tint, dens=.5) for v, s_ in ((y0, 1), (y1, -1))]
                    elif ro == 'g': otwor(mt, tint, w, H, y0, y1, z1, .22, brama_gar(y0, y1, z1, stol)); W['garaz'] = fp((SW, (y0 + y1) / 2, 0)); W['gw'] = y1 - y0
                    else: otwor(mt, tint, w, H, y0, y1, z1, .3, drzwi_dom(y0, y1, z1, stol)); W['drzwi'] = fp((SW, (y0 + y1) / 2, 0)); box('metal', SW - .1, SW, y1 + .25, y1 + .37, 1.75, 2.0, (.1, .1, .11), dens=.3); q('glow', [(SW - .09, y1 + .26, 1.745), (SW - .01, y1 + .26, 1.745), (SW - .01, y1 + .36, 1.745), (SW - .09, y1 + .36, 1.745)], (0, 0, -1), (1, .78, .5, 1.4), dens=0); light((SW - .35, y1 + .3, 1.7), None, .1, .1, (1, .74, .46), 46)
                y = yk
            if not O_: q(mt, [(SW, 0, 0), (SW, w, 0), (SW, w, H), (SW, 0, H)], (-1, 0, 0), tint, dens=.5)
            if stan: q(mt, [(SW + .24, 0, 0), (SW + .24, w, 0), (SW + .24, w, H), (SW + .24, 0, H)], (1, 0, 0), tint, dens=.4); q('plaster', [(SW, 0, H), (SW + .24, 0, H), (SW + .24, w, H), (SW, w, H)], (0, 0, 1), (.7, .7, .7), dens=.3)
    klocki.RAMA[0] = None
    if stan: return W
    # --- dach
    o, og = .62, .55; kop = dach_ == 'koperta'; k = k_ or (.47 if kop else .55); PR = sorted([p for p in _prostokaty(DA) if min(p[2] - p[0], p[3] - p[1]) > 2.6], key=lambda p: -(p[2] - p[0]) * (p[3] - p[1])) or [tuple(DA.bounds)]; F_, SZ = [], []; g0_ = PR[0]; glx = (g0_[2] - g0_[0] > g0_[3] - g0_[1]) if os_ is None else os_ == 0
    if not kop:      # dwuspadowy: główna połać i skrzydła kończące się pod jej kalenicą
        nowe = [g0_]; pokr = sbox(*g0_)
        for p in PR[1:]:
            res = sbox(*p).difference(pokr)
            if res.area < 5: continue
            x0, y0, x1, y1 = res.bounds; gm = g0_
            if glx and (y0 >= gm[3] - .05 or y1 <= gm[1] + .05): m = (gm[1] + gm[3]) / 2; nowe.append((x0, m, x1, y1) if y0 >= gm[3] - .05 else (x0, y0, x1, m))
            elif not glx and (x0 >= gm[2] - .05 or x1 <= gm[0] + .05): m = (gm[0] + gm[2]) / 2; nowe.append((m, y0, x1, y1) if x0 >= gm[2] - .05 else (x0, y0, m, y1))
            else: nowe.append(tuple(res.bounds))
            pokr = pokr.union(sbox(*p))
        PR = nowe
    for nr, (x0, y0, x1, y1) in enumerate(PR):
        z0 = H + .02; wx = kop and None
        if kop:
            w, d = x1 - x0, y1 - y0; X0, Y0, X1, Y1 = x0 - o, y0 - o, x1 + o, y1 + o; h = (min(w, d) / 2 + o); mx, my = (X0 + X1) / 2, (Y0 + Y1) / 2; R0, R1 = ((X0 + h, my), (X1 - h, my)) if w >= d else ((mx, Y0 + h), (mx, Y1 - h))
            pS = (0, k, z0 - k * y0); pN = (0, -k, z0 + k * y1); pW = (k, 0, z0 - k * x0); pE = (-k, 0, z0 + k * x1)
            if w >= d: F_ += [(Polygon([(X0, Y0), (X1, Y0), R1, R0]), pS), (Polygon([(X1, Y1), (X0, Y1), R0, R1]), pN), (Polygon([(X0, Y1), (X0, Y0), R0]), pW), (Polygon([(X1, Y0), (X1, Y1), R1]), pE)]
            else: F_ += [(Polygon([(X0, Y0), (X1, Y0), R0]), pS), (Polygon([(X1, Y1), (X0, Y1), R1]), pN), (Polygon([(X0, Y1), (X0, Y0), R0, R1]), pW), (Polygon([(X1, Y0), (X1, Y1), R1, R0]), pE)]
        else:
            wz = glx if nr == 0 else not glx
            if wz: m = (y0 + y1) / 2; e0 = og if nr == 0 or x0 < g0_[0] - .1 else 0; e1 = og if nr == 0 or x1 > g0_[2] + .1 else 0; F_ += [(sbox(x0 - e0, y0 - o, x1 + e1, m), (0, k, z0 - k * y0)), (sbox(x0 - e0, m, x1 + e1, y1 + o), (0, -k, z0 + k * y1))]; SZ += [(x_, y0, x_, y1, s_, z0 + k * (y1 - y0) / 2) for x_, s_, e_ in ((x0, -1, e0), (x1, 1, e1)) if e_]
            else: m = (x0 + x1) / 2; e0 = og if nr == 0 or y0 < g0_[1] - .1 else 0; e1 = og if nr == 0 or y1 > g0_[3] + .1 else 0; F_ += [(sbox(x0 - o, y0 - e0, m, y1 + e1), (k, 0, z0 - k * x0)), (sbox(m, y0 - e0, x1 + o, y1 + e1), (-k, 0, z0 + k * x1))]; SZ += [(x0, y_, x1, y_, s_, z0 + k * (x1 - x0) / 2) for y_, s_, e_ in ((y0, -1, e0), (y1, 1, e1)) if e_]
    V = []
    for i, (g_, pl) in enumerate(F_):
        for j, (h_, pj) in enumerate(F_):
            if i == j or not g_.intersects(h_): continue
            pp = _wieksze(pl, pj, 1e-4 if j > i else -1e-4)
            if pp is None: continue
            g_ = g_.difference(h_ if pp is True else h_.intersection(pp))
        for p in getattr(g_, 'geoms', [g_]):
            if p.geom_type == 'Polygon' and p.area > .05: V.append((shapely.geometry.polygon.orient(p.buffer(0).simplify(.005)), pl))
    LX = lambda x, y, zz: (*W_(x, y), z + zz); NX = lambda n: (n[0] * ca - n[1] * sa, n[0] * sa + n[1] * ca, n[2]); ZZ = lambda pl, x, y: pl[0] * x + pl[1] * y + pl[2]; CAL = unary_union([p for p, _ in V]).buffer(.004)
    for p, pl in V:
        gd_ = (math.copysign(1, pl[0]), 0) if abs(pl[0]) > .01 else (0, math.copysign(1, pl[1])); tr = [list(p.exterior.coords)[:-1]] if len(p.exterior.coords) == 5 and not p.interiors and p.convex_hull.area - p.area < .01 else [list(t.exterior.coords)[:3] for t in shapely.constrained_delaunay_triangles(p).geoms]; sk = math.hypot(1, k); N_ = NX((-pl[0], -pl[1], 1))
        for e in tr:
            e = list(shapely.geometry.polygon.orient(Polygon(e)).exterior.coords)[:-1]; e = (e + [e[2]])[:4]; uv = [((x * gd_[1] - y * gd_[0]) / 2, (x * gd_[0] + y * gd_[1]) * sk / 2) for x, y in e]
            q('metal' if not kop else 'roof', [LX(x, y, ZZ(pl, x, y)) for x, y in e], N_, kol if not kop else kol, uv=uv, dens=.55)
        sp = p.difference(OB.buffer(-.02))      # podbitka
        for s_ in getattr(sp, 'geoms', [sp]):
            if s_.geom_type != 'Polygon' or s_.area < .03: continue
            for t in shapely.constrained_delaunay_triangles(s_).geoms: e = list(t.exterior.coords)[:3]; q('plaster', [LX(x, y, ZZ(pl, x, y) - .17) for x, y in (*e, e[2])], NX((pl[0], pl[1], -1)), (.62, .62, .62), dens=.3)
        if not kop or True:      # rąbki blachy; na dachówce poziome progi rzędów
            x0, y0, x1, y1 = p.bounds
            if not kop:
                for t in np.arange(.26, (y1 - y0 if gd_[0] else x1 - x0), .52):
                    l = LineString([(x0 - 1, y0 + t), (x1 + 1, y0 + t)]) if gd_[0] else LineString([(x0 + t, y0 - 1), (x0 + t, y1 + 1)]); l = l.intersection(p)
                    for s_ in getattr(l, 'geoms', [l]):
                        if s_.geom_type != 'LineString' or s_.length < .3: continue
                        (xa, ya), (xb, yb) = s_.coords[0], s_.coords[-1]; za, zb = ZZ(pl, xa, ya), ZZ(pl, xb, yb); u = (.013 * abs(gd_[1]), .013 * abs(gd_[0]))
                        for s in (-1, 1): q('metal', [LX(xa + u[0] * s, ya + u[1] * s, za), LX(xb + u[0] * s, yb + u[1] * s, zb), LX(xb, yb, zb + .04), LX(xa, ya, za + .04)], NX((abs(gd_[1]) * s, abs(gd_[0]) * s, .5)), tuple(v * 1.12 for v in kol), uv=[(.13, .13), (.14, .13), (.14, .14), (.13, .14)], dens=.12)
    for i in range(len(V)):      # kalenice, narożniki i kosze
        for j in range(i + 1, len(V)):
            l = V[i][0].buffer(.01).intersection(V[j][0].buffer(.01))
            for s_ in getattr(l, 'geoms', [l]):
                if s_.is_empty or s_.geom_type != 'Polygon': continue
                b_ = s_.minimum_rotated_rectangle
                if b_.geom_type != 'Polygon': continue
                c_ = list(b_.exterior.coords); m0, m1 = [((c_[u][0] + c_[u + 1][0]) / 2, (c_[u][1] + c_[u + 1][1]) / 2) for u in ((0, 2) if math.dist(c_[0], c_[1]) < math.dist(c_[1], c_[2]) else (1, 3))]
                if math.dist(m0, m1) < .4: continue
                pl, pj = V[i][1], V[j][1]
                if abs(pl[0] - pj[0]) + abs(pl[1] - pj[1]) < .01: continue
                tube('metal' if not kop else 'plaster', [LX(*m0, ZZ(pl, *m0) + .015), LX(*m1, ZZ(pl, *m1) + .015)], .055 if not kop else .085, tuple(v * 1.1 for v in GRAF) if not kop else tuple(v * w_ for v, w_ in zip(kol[:3], (.20, .062, .036))), 6, .2)
    for g_ in getattr(unary_union([p.buffer(.003) for p, _ in V]), 'geoms', [unary_union([p.buffer(.003) for p, _ in V])]):      # deska czołowa, rynny, rury spustowe
        e = list(g_.simplify(.02).exterior.coords)
        for (xa, ya), (xb, yb) in zip(e, e[1:]):
            if math.hypot(xb - xa, yb - ya) < .25: continue
            u = ((xb - xa), (yb - ya)); l = math.hypot(*u); no = (u[1] / l, -u[0] / l); zz = lambda x, y: max(ZZ(pl, x, y) for p, pl in V if p.buffer(.08).contains(Point(x, y))) if any(p.buffer(.08).contains(Point(x, y)) for p, pl in V) else z0; ia, ib = (xa + u[0] / l * .03 - no[0] * .03, ya + u[1] / l * .03 - no[1] * .03), (xb - u[0] / l * .03 - no[0] * .03, yb - u[1] / l * .03 - no[1] * .03); za, zb = zz(*ia), zz(*ib); mi_ = ((xa + xb) / 2 - no[0] * .03, (ya + yb) / 2 - no[1] * .03); zm = zz(*mi_)
            ts = sorted({round(max(0, min(1, ((x_ - xa) * u[0] + (y_ - ya) * u[1]) / l / l)), 3) for p, _ in V for x_, y_ in p.exterior.coords if LineString([(xa, ya), (xb, yb)]).distance(Point(x_, y_)) < .06}); ts = [0] + [t for t in ts if .02 < t < .98] + [1]      # załamania okapu dokładnie tam, gdzie spotykają się połacie
            od = [((xa + u[0] * t, ya + u[1] * t), za if t == 0 else zb if t == 1 else zz(xa + u[0] * t - no[0] * .03, ya + u[1] * t - no[1] * .03)) for t in ts] if len(ts) > 2 else [((xa, ya), za), ((mi_[0] + no[0] * .03, mi_[1] + no[1] * .03), zm), ((xb, yb), zb)] if abs(zm - (za + zb) / 2) > .08 else [((xa, ya), za), ((xb, yb), zb)]
            for (p0, h0), (p1, h1) in zip(od, od[1:]): q('metal', [LX(*p0, h0 - .20), LX(*p1, h1 - .20), LX(*p1, h1 + .02), LX(*p0, h0 + .02)], NX((*no, 0)), GRAF, dens=.3)
            if abs(za - zb) < .05 and l > 1.5 and len(od) == 2:
                tube('metal', [LX(xa + no[0] * .07, ya + no[1] * .07, za - .06), LX(xb + no[0] * .07, yb + no[1] * .07, zb - .06)], .065, GRAF, 7, .25)
    for x0, y0, x1, y1, s_, zt in SZ:      # ściany szczytowe pod dachem
        poz = x0 == x1; m = (x0, (y0 + y1) / 2) if poz else ((x0 + x1) / 2, y0); q(mt, [LX(x0, y0, H), LX(x1, y1, H), LX(*m, zt - .02), LX(*m, zt - .02)], NX((s_, 0, 0) if poz else (0, s_, 0)), tint, dens=.5)
        if min(abs(x1 - x0) + abs(y1 - y0), 99) > 8 and r_.random() < .6:      # małe okno poddasza
            d_ = (s_ * .02, 0) if poz else (0, s_ * .02); uu = (0, 1) if poz else (1, 0); C_ = [(m[0] + d_[0] + uu[0] * v, m[1] + d_[1] + uu[1] * v, h_) for v, h_ in ((-.45, H + .55), (.45, H + .55), (.45, H + 1.35), (-.45, H + 1.35))]; q('glass', [LX(*p) for p in C_], NX((s_, 0, 0) if poz else (0, s_, 0)), (.02, 4.5 / 16, .6), [(0, 0), (.9, 0), (.9, .8), (0, .8)], (.9, .8), 0); [tube('metal', [LX(C_[i][0], C_[i][1], C_[i][2]), LX(C_[(i + 1) % 4][0], C_[(i + 1) % 4][1], C_[(i + 1) % 4][2])], .03, GRAF, 4, .2) for i in range(4)]
    for p in list(OB.exterior.coords)[:-1]: pass
    for p in list(DA.exterior.coords)[:-1]:      # słupy podcieni
        if OB.distance(Point(p)) > .3: d_ = np.array(OB.centroid.coords[0]) - p; x, y = p[0] + math.copysign(.18, d_[0]), p[1] + math.copysign(.18, d_[1]); X_, Y_ = W_(x, y); ZASTAP = ramka(X_, Y_, z, a); ZASTAP.__enter__(); box('plaster', -.17, .17, -.17, .17, -.3, H, tint, dens=.5); ZASTAP.__exit__(None, None, None)
    rog = list(OB.exterior.coords)[:-1]
    for p in r_.sample(rog, min(3, len(rog))): d_ = np.array(p) - OB.centroid.coords[0]; x, y = p[0] + math.copysign(.10, d_[0]), p[1] - math.copysign(.12, d_[1]); tube('metal', [LX(x + math.copysign(o - .1, d_[0]), y, H - .36), LX(x, y, H - .62), LX(x, y, .1)], .042, GRAF, 6, .25) if not OB.buffer(.02).contains(Point(x, y)) else None
    glowny = max(V, key=lambda t: t[0].area); zmax = max(ZZ(pl, *q_) for p, pl in V for q_ in p.exterior.coords); punkty = [p for p in (glowny[0].representative_point(), Point(np.array(glowny[0].centroid.coords[0]) * .55 + np.array(DA.centroid.coords[0]) * .45)) if glowny[0].buffer(-.6).contains(p)]
    for n_, p in enumerate(punkty[:2] or [glowny[0].representative_point()]):      # kominy z czapą
        zt = ZZ(glowny[1], p.x, p.y); X_, Y_ = W_(p.x, p.y); b_ = .30 if n_ == 0 else .22; ck = BIALY if r_.random() < .7 else (.14, .145, .155)
        with ramka(X_, Y_, z, a): box('plaster', -b_, b_, -b_ * 1.3, b_ * 1.3, zt - .5, max(zmax + .45, zt + .8), ck, dens=.4); box('metal', -b_ - .06, b_ + .06, -b_ * 1.3 - .06, b_ * 1.3 + .06, max(zmax + .45, zt + .8), max(zmax + .45, zt + .8) + .07, GRAF, dens=.3); n_ == 0 and tube('metal', [(0, 0, zmax + .4), (0, 0, zmax + .95), (0, 0, zmax + .96), (0, 0, zmax + 1.1)], [.09, .09, .16, .02], (.5, .51, .52), 8, .2)
        if n_ == 0 and r_.random() < .55:      # antena na maszcie albo talerz
            with ramka(X_, Y_, z, a):
                if r_.random() < .6: t_ = zmax + 2.6; tube('metal', [(b_ + .05, 0, zt), (b_ + .05, 0, t_)], .018, (.55, .56, .57), 5, .2); tube('metal', [(b_ - .5, 0, t_ - .1), (b_ + .7, 0, t_ - .1)], .010, (.6, .6, .6), 4, .15); [tube('metal', [(b_ - .5 + i * .15, -.22 + i * .012, t_ - .1), (b_ - .5 + i * .15, .22 - i * .012, t_ - .1)], .006, (.6, .6, .6), 4, .1) for i in range(8)]
                else: tube('metal', [(b_ + .04, 0, zmax + .1), (b_ + .30, 0, zmax + .35), (b_ + .36, 0, zmax + .38), (b_ + .44, 0, zmax + .45)], [.02, .02, .05, .36], (.75, .75, .74), 14, .3)
    W.update(DA=shapely.transform(DA, lambda v: np.array([W_(*p) for p in v])), OB=shapely.transform(OB, lambda v: np.array([W_(*p) for p in v]))); return W
