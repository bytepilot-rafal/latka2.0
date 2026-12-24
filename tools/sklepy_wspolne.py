# Wspólne dla sektorów ze sklepami (sektor_netto.py, sektor_warszawska.py, sektor_wlad.py): szyldy z logami, ulice z malowaniem, przejścia, przystanki z zatoczkami, parkingi, pawilony i bloki. Część 1 idzie do ZNAKI(), część 2 po „# ==== SCENA”.
def _logo(n, w, h, tlo, zap=.72, tekst=None, kol=None):
    im, d = _im(w, h, tlo); f_ = TU / 'loga' / f'{n}.png'
    if f_.exists(): from PIL import Image as _I; L_ = _I.open(f_).convert('RGBA'); L_ = L_.crop(L_.getbbox()); k = min(w * .9 / L_.width, h * zap / L_.height); L_ = L_.resize((round(L_.width * k), round(L_.height * k)), _I.LANCZOS); im.paste(L_, ((w - L_.width) // 2, (h - L_.height) // 2), L_)
    else: _txt(d, w, h * .14, tekst or n, int(h * .58), kol or (245, 245, 245))
    _wstaw(n, im)
def znaki_ulic(nazwy, sklepy):
    for a in sklepy: _logo(*a)
    N_ = (24, 74, 160); im, d = _im(160, 160, N_); d.polygon([(80, 16), (144, 140), (16, 140)], fill=(245, 245, 245)); d.ellipse([76, 46, 92, 62], fill=(10, 10, 10)); [d.line(l, fill=(10, 10, 10), width=7) for l in ([(84, 62), (80, 94)], [(80, 94), (66, 124)], [(80, 94), (98, 122)], [(83, 70), (102, 84)], [(83, 70), (66, 86)])]; [d.line([(40 + k * 18, 138), (46 + k * 18, 126)], fill=(10, 10, 10), width=6) for k in range(5)]; _wstaw('d6', im)
    im, d = _im(160, 160, N_); d.rounded_rectangle([26, 40, 134, 118], 10, fill=(245, 245, 245)); [d.rectangle([34 + k * 24, 50, 52 + k * 24, 74], fill=N_) for k in range(4)]; [d.ellipse([x, 106, x + 24, 130], fill=(245, 245, 245), outline=N_, width=4) for x in (40, 96)]; _wstaw('bus', im)
    im, d = _im(160, 160, N_); _txt(d, 160, 8, 'P', 120); _wstaw('park', im); im, d = _im(150, 150, (245, 245, 245)); d.rectangle([6, 6, 143, 143], outline=(30, 30, 30), width=2); d.rectangle([22, 22, 127, 127], fill=(250, 196, 20)); _wstaw('d1', im)
    im, d = _im(260, 160, (214, 206, 180)); [d.text((14, 14 + k * 20), 'rozkład jazdy  ' + '  '.join(f'{5 + k * 2 + j}:{(k * 17 + j * 23) % 60:02d}' for j in range(4)), font=_f(9), fill=(40, 40, 40)) for k in range(7)]; _wstaw('rozk', im)
    im, d = _im(300, 420, (250, 208, 24)); _txt(d, 300, 26, 'PROMOCJA', 42, (170, 20, 20)); d.ellipse([70, 110, 230, 270], fill=(200, 60, 30)); d.ellipse([120, 90, 150, 130], fill=(60, 130, 40)); _txt(d, 300, 300, 'świeże co dzień', 30, (120, 20, 20)); _wstaw('plakat', im)
    for k, t in enumerate(nazwy): im, d = _im(260, 52, (24, 62, 132)); d.rectangle([3, 3, 256, 48], outline=(240, 240, 240), width=2); _txt(d, 260, 11, t, 23); _wstaw(f'ul{k}', im)
# ==== CZESC 2
exec((TU / 'wschod_wspolne.py').read_text()); wez('pogodna.py', 'pasek'); wez('sektor_marina.py', 'blok', 'WYP', 'tab'); TOP = {'primary': 3.75, 'secondary': 3.75, 'tertiary': 3.75, 'residential': 2.8, 'unclassified': 2.6, 'living_street': 2.4, 'service': 2.3}; klocki.RAMA[0] = (.10, .105, .115)
DROG = [(r['k'], r['n'], LineString(r['p'])) for r in D['dro'] if r['k'] in TOP and LineString(r['p']).length > 9]; GLOW = [(k, n, l) for k, n, l in DROG if k in ('primary', 'secondary', 'tertiary')]
def ulice(parkingi=(), brukowane=(), okno=None):
    """jezdnie, zatoki, chodniki, parkingi, trawa i całe malowanie; zwraca JEZ, CHOD, PARK, zatoczki"""
    global JEZ, CHOD, PARK, PRZY
    okno = okno or TER; PRZY = []
    for q_ in D['inne']:      # przystanki z mapy
        if q_['k'] != 'bus_stop' or not TER.buffer(-14).contains(Point(q_['p'][0])): continue
        p = Point(q_['p'][0]); k, n, l = min(GLOW, key=lambda t: t[2].distance(p)); O_ = Os(l.coords); t = l.project(p); x, y, _ = O_.pt(t); a = O_.kat(t); s = 1 if -sin(a) * (p.x - x) + cos(a) * (p.y - y) > 0 else -1; PRZY.append((O_, t, s))
    ZAT = [Polygon([O_.pt(min(O_.L - .5, max(.5, t + u)), s * o)[:2] for u, o in ((-19, 3.4), (-11, 6.5), (10, 6.5), (18, 3.4))]).buffer(0) for O_, t, s in PRZY]
    PARK = unary_union([Polygon(p) if not hasattr(p, 'buffer') else p for p in parkingi] or [Polygon()]).intersection(TER).difference(HD); JEZ = unary_union([l.buffer(TOP[k], join_style='round') for k, n, l in DROG] + ZAT).intersection(TER.buffer(4)).difference(HD); PARK = PARK.difference(JEZ)
    CHOD = unary_union([LineString(r['p']).buffer(1.0) for r in D['dro'] if r['k'] in ('footway', 'steps', 'cycleway', 'pedestrian', 'path') and LineString(r['p']).length > 3] + [l.parallel_offset(s * 5.0, 'left').buffer(1.05, cap_style='flat') for k, n, l in GLOW if l.length > 14 for s in (-1, 1)] + [l.parallel_offset(s * 3.9, 'left').buffer(.85, cap_style='flat') for k, n, l in DROG if k == 'residential' and l.length > 30 for s in (-1, 1)] + [z.buffer(2.2) for z in ZAT]).intersection(TER).difference(unary_union([JEZ.buffer(.05), PARK, HD]))
    nawierzchnie(JEZ, CHOD, []); ukladaj(PARK, 'paving', (.86, .87, .90), 4, .8, .03, .03); trawa(LAD.intersection(TER).difference(unary_union([JEZ, CHOD, PARK, HD]))); KON = [Point(c) for k, n, l in DROG for c in (l.coords[0], l.coords[-1])]; przy = lambda p, l_, r: any(p.distance(c) < r for c in KON if l_.distance(c) < 1 and c.distance(Point(l_.coords[0])) > 1 and c.distance(Point(l_.coords[-1])) > 1)
    for k, n, l in GLOW:      # oś przerywana i krawędzie
        O_ = Os(l.simplify(.2).coords); t = 1.
        while t < O_.L - 3:
            p = Point(O_.pt(t + 1.5)[:2])
            if TER.buffer(-1).contains(p):
                if not przy(p, l, 9): pasek(O_, t, t + 2.2, -.06, .06) if t % 6 < 2 else None
                if not przy(p, l, 11) and t % 2 < 1: [pasek(O_, t, t + 1, s * 3.42 - .06, s * 3.42 + .06) for s in (-1, 1) if not any(o_[1] * 0 == 0 and math.dist(o_[0].pt(o_[1])[:2], (p.x, p.y)) < 20 for o_ in PRZY)]
            t += 1
    for q_ in D['inne']:      # przejścia dla pieszych
        if q_['k'] != 'crossing': continue
        p = Point(q_['p'][0]); w = [t for t in DROG if t[0] != 'service' and t[2].distance(p) < 2.5]
        if not w or not TER.buffer(-5).contains(p): continue
        k, n, l = min(w, key=lambda t: t[2].distance(p)); O_ = Os(l.coords); t = min(max(l.project(p), 2.6), O_.L - 2.6); h = TOP[k]
        for o in np.arange(-h + .35, h - .4, 1.0): pasek(O_, t - 2, t + 2, float(o), float(o) + .5, k=2)
        if h > 3:
            for s in (-1, 1): x, y, z = O_.pt(max(.5, t - s * 2.9), s * (h + .9)); znak(x, y, O_.kat(t) + (pi if s > 0 else 0), [('d6', .66, .66)], 2.4)
def przystanek(O_, t, s):
    x, y, z = O_.pt(t, s * 8.2); a = O_.kat(t) + (0 if s > 0 else pi); SZ_ = (.40, .45, .46)
    with ramka(x, y, z + .09, a):
        for u in (-2.0, 2.0): [box('metal', u - .04, u + .04, v - .04, v + .04, 0, 2.4, (.14, .15, .16), dens=.4) for v in (.3, 1.6)]
        box('metal', -2.35, 2.35, 0, 1.8, 2.4, 2.5, (.16, .17, .18), dens=.5); [q('metal', [(-2, v, .35), (2, v, .35), (2, v, 2.2), (-2, v, 2.2)], (0, w_, 0), SZ_, dens=.5) for v, w_ in ((1.62, -1), (1.64, 1))]; [box('metal', u - .012, u + .012, .7, 1.6, .35, 2.2, SZ_, dens=.4) for u in (-2, 2)]; box('deck', -1.5, 1.5, 1.15, 1.55, .42, .48, (2, 1.4, 1.0), dens=.6); [box('metal', u - .04, u + .04, 1.2, 1.5, 0, .42, (.2, .2, .2), dens=.3) for u in (-1.2, 1.2)]
        obraz('rozk', [(1.0, 1.60, 1.3), (1.8, 1.60, 1.3), (1.8, 1.60, 1.8), (1.0, 1.60, 1.8)], (0, -1, 0), 'znak', (1.2, 1.2, 1.2)); box('glow', -1.2, 1.2, .8, .86, 2.37, 2.395, (1, .92, .78, .9), dens=0); light((0, .8, 2.33), (0, 0, -1), 2.2, .1, (1, .9, .74), 330); tube('metal', [(2.7, .4, 0), (2.7, .4, .8), (2.7, .4, .84)], [.17, .19, .05], (.12, .3, .16), 10, .4)
        tube('metal', [(-3.2, -.4, -.2), (-3.2, -.4, 2.9)], .035, (.62, .64, .65), 6, .3); [obraz('bus', [(-3.2 - sy * .26, -.4 + sy * .045, 2.3), (-3.2 + sy * .26, -.4 + sy * .045, 2.3), (-3.2 + sy * .26, -.4 + sy * .045, 2.82), (-3.2 - sy * .26, -.4 + sy * .045, 2.82)][::-1], (0, sy, 0), 'znak', (1.3, 1.3, 1.3)) for sy in (-1, 1)]
def sygnaly():
    for q_ in D['inne']:
        if q_['k'] != 'traffic_signals' or not TER.buffer(-6).contains(Point(q_['p'][0])): continue
        p = Point(q_['p'][0]); k, n, l = min(GLOW, key=lambda t: t[2].distance(p)); O_ = Os(l.coords); t = l.project(p); s = 1 if l.project(p) < l.length / 2 else -1; x, y, z = O_.pt(t, -s * 4.9)
        with ramka(x, y, z, O_.kat(t) + (pi / 2 if s < 0 else -pi / 2)):
            tube('metal', [(0, 0, -.2), (0, 0, 4.2), (.25, 0, 5.1), (1.0, 0, 5.6), (3.4, 0, 5.75)], [.085, .07, .06, .05, .045], (.55, .57, .58), 8, .4)
            for px, pz in ((3.1, 5.0), (.16, 2.6)): box('metal', px - .14, px + .14, -.13, .13, pz - .5, pz + .45, (.03, .03, .035), dens=.4); [tube('glow', [(px, sy * .135, pz + dz_), (px, sy * .15, pz + dz_)], [.09, .02], c + (m,), 10, 0) for sy in (-1, 1) for dz_, c, m in ((.28, (1, .1, .05), .03), (0, (1, .6, .08), .9), (-.30, (.1, 1, .5), .03))]
SCI = {'netto': ((1.18, 1.17, 1.12), (.16, .165, .175)), 'biedronka': ((1.30, 1.24, 1.06), (1.0, .10, .06)), 'dino': ((1.30, 1.27, 1.18), (.80, .10, .07)), 'zabka': ((1.25, 1.25, 1.2), (.10, .42, .16)), 'wlad': ((1.22, 1.08, .82), (.42, .16, .10)), 'inne': ((1.15, 1.14, 1.10), (.40, .42, .44))}
def pawilon(P_, front, n, H=4.6, styl='inne', lw=5.2, lh=1.5, plakaty=True, szczyt=False):
    """sklep wielkopowierzchniowy: przeszklony front od strony kierunku front, pas z logo, daszek, agregaty na dachu"""
    TY, PAS_ = SCI[styl]; z = max(g1(*p) for p in P_.exterior.coords) + .12; kr = list(krawedzie(P_, .4)); f = np.array((cos(front), sin(front))); nr_ = lambda a, b: np.array((b[1] - a[1], a[0] - b[0])) / math.dist(a, b); GL = max(kr, key=lambda e: math.dist(*e) * max(0, float(nr_(*e) @ f)) ** 3)
    for a, b in kr:
        w = math.dist(a, b); fr = float(nr_(a, b) @ f) > .75 and w > 4
        with na_krawedzi(a, b, z):
            cokol(w, 'plaster', (.45, .45, .45), 2.4)
            if fr:
                s = w / max(1, round(w / 3.3))
                for i in range(round(w / s)): window(1, i * s, (i + 1) * s, 0, H - 1.7, i * s + .12, (i + 1) * s - .12, .08, H - 1.85, 'metal', (.18, .185, .19), True, 1.0, 5 + i % 3, .97)
                box('metal', SW - .28, SW + .1, -.1, w + .1, H - 1.7, H + .5, PAS_, dens=.6); box('metal', SW - 1.9, SW - .2, 0, w, H - 1.82, H - 1.70, (.5, .5, .52), dens=.5)
                for i in range(max(1, int(w / 5))): y = (i + .5) * w / max(1, int(w / 5)); q('glow', [(SW - 1.0, y - .5, H - 1.83), (SW - .9, y - .5, H - 1.83), (SW - .9, y + .5, H - 1.83), (SW - 1.0, y + .5, H - 1.83)], (0, 0, -1), (1, .97, .9, 1.7), dens=0); light((SW - 1, y, H - 1.9), (0, 0, -1), 1.2, .2, (1, .95, .86), 520)
                if (a, b) == GL:
                    m = w / 2; o = min(lw, w - 1) / 2; zz = H - 1.62 + (.0 if not szczyt else .9)
                    if szczyt: 
                        for k in range(8): u0, u1 = m - o - 1.4 + (2 * o + 2.8) * k / 8, m - o - 1.4 + (2 * o + 2.8) * (k + 1) / 8; h_ = lambda u: H + 2.3 - abs(u - m) / (o + 1.4) * 1.7; q('plaster', [(SW - .34, u1, H - 1.7), (SW - .34, u0, H - 1.7), (SW - .34, u0, h_(u0)), (SW - .34, u1, h_(u1))], (-1, 0, 0), TY, dens=.6); q('roof', [(SW - .5, u1, h_(u1) + .04), (SW - .5, u0, h_(u0) + .04), (SW + 2.6, u0, h_(u0) + .04), (SW + 2.6, u1, h_(u1) + .04)], (0, 0, 1), (.9, .42, .32), dens=.6)
                    obraz(n, [(SW - .40, m + o, zz), (SW - .40, m - o, zz), (SW - .40, m - o, zz + lh), (SW - .40, m + o, zz + lh)], (-1, 0, 0)); [light((SW - 2.4, m + u, zz + lh + .9), (.85, 0, -.6), .9, .3, (1, .95, .88), 150) for u in (-o * .55, o * .55)]
            else:
                sciana(w, H, 'plaster', TY, 0); box('metal', SW - .06, SW + .1, -.05, w + .05, H - .7, H + .5, PAS_, dens=.5)
                if w > 9:
                    m = w * .3; box('metal', SW - .05, SW + .02, m - .5, m + .5, 0, 2.1, (.5, .52, .54), 'r', dens=.6); box('metal', SW - .12, SW, m - .16, m + .16, 2.3, 2.42, (.2, .2, .2), dens=.3); q('glow', [(SW - .11, m - .14, 2.29), (SW - .02, m - .14, 2.29), (SW - .02, m + .14, 2.29), (SW - .11, m + .14, 2.29)], (0, 0, -1), (1, .9, .7, 1.2), dens=0); light((SW - .5, m, 2.3), (0, 0, -1), .3, .1, (1, .88, .68), 90)
                    if plakaty and w > 18: [(box('metal', SW - .05, SW, y - .85, y + .85, 1.0, 3.1, (.3, .3, .32), 'r', dens=.4), obraz('plakat', [(SW - .06, y + .78, 1.08), (SW - .06, y - .78, 1.08), (SW - .06, y - .78, 3.02), (SW - .06, y + .78, 3.02)], (-1, 0, 0), 'znak', (1.2, 1.2, 1.2), 1.0)) for y in (w * .55, w * .78)]
    plyta(P_.buffer(-.1), z + H + .1, 'plaster', (.40, .40, .41), .4); c = P_.representative_point(); r_ = random.Random(int(c.x))
    for _ in range(max(2, int(P_.area / 220))):
        x, y = c.x + r_.uniform(-14, 14), c.y + r_.uniform(-12, 12)
        if P_.buffer(-2.5).contains(Point(x, y)):
            with ramka(x, y, z + H + .1, 0): box('metal', -1.1, 1.1, -.6, .6, .15, 1.35, (.72, .74, .75), dens=.5); tube('metal', [(-.5, 0, 1.35), (-.5, 0, 1.5)], .38, (.2, .2, .21), 14, .4); tube('metal', [(.5, 0, 1.35), (.5, 0, 1.5)], .38, (.2, .2, .21), 14, .4)
    return z
def stanowiska(x, y, a, n, sz=2.6, gl=5.0, auta=.5, dwa=False):
    """rząd miejsc: linie i auta; a = kierunek, w którym stoją"""
    c, s = cos(a), sin(a); F_ = lambda u, v: (x + c * v - s * u, y + s * v + c * u)
    for i in range(n + 1): u = i * sz; P_ = [F_(u - .06, 0), F_(u + .06, 0), F_(u + .06, gl), F_(u - .06, gl)]; [q('paving', [(px, py, g1(px, py) + .055) for px, py in (P_ if True else P_)], (0, 0, 1), (1.9, 1.9, 1.85), uv=[(.30, .30), (.33, .30), (.33, .31), (.30, .31)], dens=.8)]
    for i in range(n):
        if los.random() < auta: X, Y = F_((i + .5) * sz, gl / 2 + los.uniform(-.2, .2)); zaparkuj(X, Y, a + pi * (los.random() < .4)) if len([o for o in OBI if o['t'] in ('hatch', 'suv', 'kombi')]) < 34 and all(math.dist((X, Y), o['p'][:2]) > 2.3 for o in OBI) else None
def wozki(x, y, a, kol=(.80, .10, .07)):
    """wiata z wózkami sklepowymi"""
    with ramka(x, y, G(x, y) + .04, a):
        for u in (-2.2, 2.2): [tube('metal', [(u, v, 0), (u, v, 2.2)], .035, (.6, .62, .63), 6, .3) for v in (-1, 1)]
        q('metal', [(-2.4, -1.15, 2.2), (2.4, -1.15, 2.2), (2.4, 1.15, 2.35), (-2.4, 1.15, 2.35)], (0, 0, 1), (.45, .50, .52), dens=.5); q('metal', [(-2.4, -1.15, 2.19), (2.4, -1.15, 2.19), (2.4, 1.15, 2.34), (-2.4, 1.15, 2.34)][::-1], (0, 0, -1), (.45, .50, .52), dens=.4)
        for r in (-.5, .5):
            for k in range(8):
                u = -1.6 + k * .36; M_ = (.70, .72, .74)
                for v in (-.24, .24): tube('metal', [(u - .3, r + v, .12), (u - .3, r + v, .55), (u - .42, r + v, .98)], .012, M_, 4, .15)
                for h in (.55, .72, .9): tube('metal', [(u - .35, r - .24, h), (u + .4, r - .2, h + .04), (u + .4, r + .2, h + .04), (u - .35, r + .24, h)], .009, M_, 4, .15)
                tube('metal', [(u - .44, r - .25, 1.0), (u - .44, r + .25, 1.0)], .018, kol, 5, .2)
def pylon(x, y, a, n, w=2.2, h=1.3, H=6.0, kol=(.22, .23, .24)):
    with ramka(x, y, G(x, y), a):
        [box('metal', -.08, .08, s * w * .32 - .08, s * w * .32 + .08, -.2, H - h, kol, dens=.4) for s in (-1, 1)]; box('metal', -.18, .18, -w / 2 - .06, w / 2 + .06, H - h - .06, H + .06, kol, dens=.5)
        for s in (-1, 1): obraz(n, [(s * .19, -s * w / 2, H - h), (s * .19, s * w / 2, H - h), (s * .19, s * w / 2, H), (s * .19, -s * w / 2, H)], (s, 0, 0)); light((s * 1.0, 0, H - h / 2), (-s, 0, 0), .4, .4, (1, .95, .88), 60)
def bloki(pomin=()):
    """bloki mieszkalne z mapy: 3–5 kondygnacji, każdy w innym kolorze"""
    for i, k in NR.items():
        b = BUD[k]; r_ = random.Random(i)
        if D['bud'][k]['k'] != 'apartments' or i in pomin or i in DOMY_ZR or b.area < 250 or not TER.contains(b.centroid): continue
        WYP[:] = r_.choice([[(1.30, 1.22, 1.02), (.62, .60, .56), (1.12, .78, .52)], [(1.28, 1.27, 1.24), (.50, .54, .58), (.72, .84, .92)], [(1.26, 1.14, .90), (.70, .62, .52), (1.20, .92, .60)], [(1.18, 1.22, 1.14), (.52, .56, .52), (.80, .98, .78)]]); blok(b, int(D['bud'][k].get('f') or r_.choice([3, 4, 4])), 2.85); DOMY_ZR.add(i)
def dom_uslugowy(i, front, n, H=6.4, styl='wlad', lw=4.6, lh=1.1): pawilon(BUD[NR[i]], front, n, H, styl, lw, lh, False); DOMY_ZR.add(i)
def lampy_glowne(co=34, off=6.6):
    for k, n, l in GLOW:
        if l.length < 20: continue
        O_ = Os(l.coords); j = 0
        for t in np.arange(9, O_.L - 4, co):
            s = 1 if j % 2 else -1; j += 1; x, y, _ = O_.pt(float(t), s * off)
            if TER.buffer(-1).contains(Point(x, y)) and not HD.buffer(.8).contains(Point(x, y)) and not JEZ.contains(Point(x, y)): lampa(x, y, O_.kat(t) + (-pi / 2 if s > 0 else pi / 2), 8.2, (1, .74, .46), 5000, 1.5)
def aleja(co=13, off=8.6, h=(5, 9)):
    zp = shapely.prepared.prep(unary_union([JEZ, CHOD, PARK, HD.buffer(1.8)]).buffer(.8)); n = 0
    for k, na, l in GLOW:
        O_ = Os(l.coords)
        for t in np.arange(5, O_.L - 3, co):
            for s in (-1, 1): x, y, z = O_.pt(float(t) + los.uniform(-2, 2) if 3 < t < O_.L - 5 else float(t), s * (off + los.uniform(-.4, .8))); n += 0 if zp.contains(Point(x, y)) or not TER.buffer(-2).contains(Point(x, y)) else (drzewo(x, y, z, los.uniform(*h), 16), 1)[1]
    return n
def auta_przy_domach(n=20):
    for _ in range(n * 6):
        b = los.choice(BUD); c = b.centroid
        if not TER.buffer(-4).contains(c) or b.area < 50 or len([o for o in OBI if o['t'] in ('hatch', 'suv', 'kombi')]) > 40: continue
        l = min((k[2] for k in DROG if k[0] != 'service'), key=lambda k: k.distance(c)); d = l.distance(c); p = l.interpolate(l.project(c))
        if not 10 < d < 26: continue
        u = ((c.x - p.x) / d, (c.y - p.y) / d); X, Y = p.x + u[0] * 9 - u[1] * 6, p.y + u[1] * 9 + u[0] * 6; P_ = Point(X, Y).buffer(2.4)
        if not HD.intersects(P_) and not JEZ.buffer(.4).intersects(P_) and not CHOD.intersects(Point(X, Y).buffer(1.2)) and all(math.dist((X, Y), o['p'][:2]) > 6 for o in OBI): zaparkuj(X, Y, math.atan2(u[1], u[0]) + pi * (los.random() < .5)); n -= 1
        if n <= 0: return
def reszta(nl=90, ogr=200):
    """wspólne zakończenie: domy, płoty, latarnie, drzewa"""
    global BUDT, WOLNE, POMP
    sygnaly(); [przystanek(*p) for p in PRZY]; bloki(); domy(); BUDT = unary_union(BUD); POMP = Polygon(); WOLNE = TER.difference(unary_union([JEZ, CHOD, PARK, HD]).buffer(.25)); lampy_glowne()
    for k, n, l in DROG:
        l = l.intersection(TER.buffer(-3)); [(ploty_ulicy(e, 5.2 if k == 'residential' else 6.6 if k != 'service' else 3.0), lampy_ulicy(e, 5.3, 42) if k == 'residential' else None) for e in getattr(l, 'geoms', [l]) if e.geom_type == 'LineString' and e.length > (26 if k != 'service' else 60)]
    ZA = unary_union([JEZ, CHOD, PARK, HD]).buffer(1.5); a = aleja(); b = las([Polygon(p).buffer(0) for p in D['las']], ZA, nl, 26, .3); ogrody(ogr, ZA.buffer(.4), TER.buffer(-3)); auta_przy_domach(); print('zieleń', a, b, len(Q), flush=True)
