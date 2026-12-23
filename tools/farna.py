"""Okolice kościoła: ul. św. Wojciecha z izbą pamięci i muralem, plac przed kościołem, Farna z zieloną kamienicą (wykonywany przez serock.py). Wygląd odtworzony ze zdjęć ulicy."""
DESKA, OKB, DACHG = (.52, .41, .37), (.27, .075, .035), (.105, .098, .098, 1)
rnd = lambda *k: R.uniform(*k)
wo = lambda s, o: rowno(LWO, s, o)[:2]      # LWO biegnie od kościoła na zachód; o > 0 = strona północna
def ciag(o, s0, s1, krok=4): n = max(1, round((s1 - s0) / krok)); return [wo(s0 + (s1 - s0) * k / n, o) for k in range(n + 1)]
def deski(x, y0, y1, z0, z1, pion=False, sk=.17, c=DESKA, n=(-1, 0, 0)):
    """ściana z osobnych desek z cieniem w spoinach, w układzie ściany"""
    if pion:
        k = max(1, round((y1 - y0) / sk)); w = (y1 - y0) / k
        for j in range(k): a = y0 + j * w; g_ = rnd(.8, 1.2); box('deck', x - .022 - .012 * (j % 2), x, a + .008, a + w - .008, z0, z1, tuple(v * g_ for v in c), 'r', dens=.5)
    else:
        k = max(1, round((z1 - z0) / sk)); w = (z1 - z0) / k
        for j in range(k): a = z0 + j * w; g_ = rnd(.8, 1.2); q('deck', [(x - .035, y0, a), (x - .035, y1, a), (x - .008, y1, a + w), (x - .008, y0, a + w)], n, tuple(v * g_ for v in c), uv=[(0, y0 / 2), (0, y1 / 2), (w / 2, y1 / 2), (w / 2, y0 / 2)], dens=.5); q('deck', [(x - .035, y0, a), (x - .035, y1, a), (x, y1, a), (x, y0, a)], (0, 0, -1), tuple(v * .5 for v in c), dens=.3)
def okno_br(y, z0, z1, w=1.05, lit=.5, col=OKB):
    """skrzynkowe okno w czerwonobrązowej ramie, sześć szybek"""
    a, b = y - w / 2, y + w / 2; q('glass', [(SW - .03, a, z0), (SW - .03, b, z0), (SW - .03, b, z1), (SW - .03, a, z1)], (-1, 0, 0), (lit, 5.5 / 16, .85, 0), [(0, 0), (w, 0), (w, z1 - z0), (0, z1 - z0)], (w, z1 - z0), 0)
    for u0, u1, v0, v1, d in ((a - .15, a, z0 - .15, z1 + .2, .10), (b, b + .15, z0 - .15, z1 + .2, .10), (a, b, z0 - .15, z0, .10), (a, b, z1, z1 + .2, .10), (y - .05, y + .05, z0, z1, .07), (a, a + .05, z0, z1, .06), (b - .05, b, z0, z1, .06), (a, b, z0, z0 + .06, .06), (a, b, z1 - .06, z1, .06)): box('deck', SW - d, SW - .02, u0, u1, v0, v1, tuple(v * 1.6 for v in col), 'r', dens=.6)
    for t in (.36, .68): box('deck', SW - .055, SW - .03, a, b, z0 + (z1 - z0) * t - .015, z0 + (z1 - z0) * t + .015, tuple(v * 1.6 for v in col), 'r', dens=.4)
def plansza(x, w, z0, h, tyt, col=(1.5, 1.45, 1.3), obraz=(.5, .55, .6), s=1):
    """tablica wystawy: tytuł, zdjęcie krajobrazu, wiersze tekstu (treść umowna)"""
    pl_ = lambda a, b, c, d, k, e=0: box('plaster', *sorted((s * (x + .012), s * (x + .014 + e * .002))), a, b, c, d, k, 'ud', dens=1.2); box('plaster', *sorted((s * (x - .01), s * (x + .012))), -w / 2, w / 2, z0, z0 + h, col, dens=1)
    pl_(-w * .42, w * .42, z0 + h * .42, z0 + h * .8, obraz, 1); pl_(-w * .42, w * .42, z0 + h * .42, z0 + h * .55, tuple(v * .55 for v in obraz), 2); [pl_(-w * .42 + k * w * .12, -w * .42 + k * w * .12 + w * rnd(.05, .1), z0 + h * .55, z0 + h * rnd(.6, .72), tuple(v * .4 for v in obraz), 2) for k in range(7)]
    for k in range(int(h / .13 * .3)): pl_(-w * .42, w * rnd(.2, .42), z0 + h * .36 - k * .1, z0 + h * .36 - k * .1 + .035, (.35, .33, .3), 1)
    if tyt: napis3d(tyt, s * (x + .02), z0 + h * .9, min(.14, w * 1.55 / len(tyt)), (.2, .18, .17), False) if s > 0 else None
def stojak(x, y, a, w, h, tyt, col=(1.4, 1.35, 1.2), z0=.75):
    with ramka(x, y, g1(x, y), a):
        for t in (-1, 1): tube('metal', [(0, t * (w / 2 + .03), 0), (0, t * (w / 2 + .03), z0 + h + .05)], .03, (.42, .44, .46), 7, .4); box('plaster', -.3, .3, t * w / 2 - .16, t * w / 2 + .16, -.3, .12, (.85, .83, .78), dens=.5)
        plansza(0, w, z0, h, tyt, col, (rnd(.35, .8), rnd(.4, .6), rnd(.35, .8)))
        box('metal', -.02, .02, -w / 2, w / 2, z0 + h, z0 + h + .04, (.42, .44, .46), dens=.3)
    light((x + math.cos(a) * .9, y + math.sin(a) * .9, g1(x, y) + .1), (-math.cos(a) * .7, -math.sin(a) * .7, 1), .5, .1, (1, .86, .66), 22)
# ================= ul. św. Wojciecha: krawężniki, wąskie chodniki, włazy =================
JW = 2.6; LAC_ = unary_union([Point(70.5, -110).buffer(9.5), KOR.buffer(.2)])
def krw(o, s0, s1):
    for a, b in odcinki(ciag(o, s0, s1, 1.5), 1.5):
        if not LAC_.contains(Point(a)) and not LAC_.contains(Point(b)): krawnik([a, b], 5, w=.13 * (1 if o > 0 else -1), h=.1)
krw(JW, 8, 104); krw(-JW, 8, 104)
for s, o in ((15, .4), (33, -1), (52, .7), (74, -.4)): wlaz(*wo(s, o))
# ================= izba pamięci: czarny drewniany dom z gankiem =================
c = prostokat(139, (16, -120)); zz = max(g1(*k) for k in c[:2]) + .12; W, D_ = math.dist(c[0], c[1]), math.dist(c[1], c[2]); T_ = 3.0; m = W * .5
with na_krawedzi(c[0], c[1], zz):
    box('plaster', SW - .02, SW + D_ + .02, -.02, W + .02, -2.4, .12, (.6, .58, .55), 'ud', dens=.4); okn = [(m - 5.9, 0), (m - 3.3, 0), (m + 3.3, 0), (m + 5.9, 0)]
    # fronton: deskowanie poziome, cokół pionowy, okna; ściany szczytowe tak samo
    deski(SW, 0, m - .55, 1.0, T_, False); deski(SW, m + .55, W, 1.0, T_, False); deski(SW, m - .55, m + .55, 2.35, T_, False); deski(SW - .03, 0, m - .55, .05, 1.0, True); deski(SW - .03, m + .55, W, .05, 1.0, True); box('deck', SW - .1, SW, 0, W, .98, 1.05, DESKA, 'r', dens=.4)
    for y, _ in okn: okno_br(y, 1.12, 2.5, lit=.55 if y < m else .3)
    for y in (0, W): box('deck', SW - .12, SW + .02, y - .12, y + .12, 0, T_, tuple(v * 1.15 for v in DESKA), dens=.5); tube('metal', [(SW - .5, y, T_ - .15), (SW - .16, y, T_ - .5), (SW - .16, y, .1)], .05, (.2, .21, .23), 7, .4)
    box('deck', SW - .02, SW + .06, m - .5, m + .5, .1, 2.3, tuple(v * 1.7 for v in OKB), 'r', dens=.8); [box('deck', SW - .05, SW - .02, m + a, m + a + .34, b, b + .5, tuple(v * 1.35 for v in OKB), 'r', dens=.7) for a in (-.4, .06) for b in (.25, .9, 1.55)]; [box('deck', SW - .1, SW, m + s * .6 - .1, m + s * .6 + .1, .05, 2.6, tuple(v * 1.7 for v in OKB), 'r', dens=.6) for s in (-1, 1)]; q('glow', [(SW - .03, m - .45, 2.34), (SW - .03, m + .45, 2.34), (SW - .03, m + .45, 2.58), (SW - .03, m - .45, 2.58)], (-1, 0, 0), (1, .7, .35, .05), dens=0)
    # dach naczółkowy z gontu, kalenica wzdłuż ulicy
    o, og, hk = .75, .6, 3.5; ym = D_ / 2; k_ = hk / ym; zd = lambda v: T_ + hk - abs(v - ym) * k_; vn_ = 1.35; n_ = 13
    def gont(a, b, c_, d):
        polac(a, b, c_, d, (.30, .275, .27), .45)
    for s in (0, 1):
        v0 = -o if s == 0 else D_ + o; v1 = ym - vn_ if s == 0 else ym + vn_; gont((SW + v0, -og, zd(v0)), (SW + v0, W + og, zd(v0)), (SW + v1, W + og, zd(v1)), (SW + v1, -og, zd(v1))); gont((SW + v1, -og, zd(v1)), (SW + v1, W + og, zd(v1)), (SW + ym, W + og - 1.5, zd(ym)), (SW + ym, -og + 1.5, zd(ym)))
        tube('metal', [(SW + v0, -og, zd(v0) - .04), (SW + v0, W + og, zd(v0) - .04)], .075, (.2, .21, .23), 7, .4); q('deck', [(SW + v0, -og, zd(v0) - .05), (SW + v0, W + og, zd(v0) - .05), (SW + (0 if s == 0 else D_), W + og, T_), (SW + (0 if s == 0 else D_), -og, T_)], (0, 0, -1), DESKA, dens=.3)
    for y, n in ((-og, -1), (W + og, 1)): q('deck', [(SW + ym - vn_, y, zd(ym - vn_)), (SW + ym + vn_, y, zd(ym + vn_)), (SW + ym, y - n * 1.5, zd(ym)), (SW + ym, y - n * 1.5, zd(ym))], (0, n, .8), tuple(v * 2 for v in DACHG[:3]), dens=.5)
    for u in np.arange(1, W, 1.6): tube('metal', [(SW - .1, u, zd(-.1) + .1), (SW - .2, u, zd(-.2) + .22)], .015, (.1, .1, .1), 4, .2)
    box('plaster', SW + ym - .4, SW + ym + .4, m - 3.4, m - 2.6, T_ + hk - .7, T_ + hk + .75, (1.1, 1.08, 1.0), dens=.6); box('plaster', SW + ym - .48, SW + ym + .48, m - 3.48, m - 2.52, T_ + hk + .75, T_ + hk + .85, (.7, .7, .7), dens=.4); tube('metal', [(SW + ym, m - 2.2, T_ + hk), (SW + ym, m - 2.2, T_ + hk + 2.4)], .02, (.3, .3, .3), 4, .2)
    # ganek
    gx = SW - 1.75; g0, g1_ = m - 1.45, m + 1.45; box('cobble', gx - .35, SW, g0 - .5, g1_ + .5, -.6, .06, (.95, .95, 1), dens=.8)
    for y in (g0, m - .62, m + .62, g1_): box('deck', gx, gx + .15, y - .075, y + .075, .06, 2.65, tuple(v * 1.2 for v in DESKA), dens=.5)
    for a, b in ((g0, m - .62), (m + .62, g1_)): deski(gx + .1, a + .07, b - .07, .1, 1.0, True); box('deck', gx - .02, gx + .17, a, b, 1.0, 1.08, DESKA, dens=.4); box('deck', gx, gx + .13, a, b, 2.1, 2.2, DESKA, dens=.4)
    for y, n in ((g0, -1), (g1_, 1)): box('deck', gx + .1, SW, y - .03, y + .03, .1, 1.0, DESKA, dens=.5); box('deck', gx + .1, SW, y - .05, y + .05, 1.0, 1.08, DESKA, dens=.4)
    zg_t = 4.35; box('deck', gx - .02, SW, g0 - .1, g1_ + .1, 2.62, 2.72, DESKA, dens=.4); n = 17
    for j in range(n): a, b = g0 - .1 + (2.9 + .2) * j / n, g0 - .1 + 3.1 * (j + 1) / n; hh = lambda y: 2.72 + (zg_t - 2.72) * (1 - abs(y - m) / 1.6); g_ = rnd(.85, 1.2); q('deck', [(gx - .03 - .012 * (j % 2), a, 2.55), (gx - .03 - .012 * (j % 2), b - .01, 2.55), (gx - .03 - .012 * (j % 2), b - .01, hh(b)), (gx - .03 - .012 * (j % 2), a, hh(a))], (-1, 0, 0), tuple(v * g_ for v in DESKA), dens=.6)
    for s in (-1, 1): e = m + s * 1.95; z_ = 2.72 - .35; gont((gx - .4, e, z_), (SW + 1.2, e, z_), (SW + 1.2, m, zg_t + .12), (gx - .4, m, zg_t + .12)); box('deck', gx - .42, gx - .36, *sorted((e, m)), z_ - .1, z_ - .09, DESKA, dens=.2); tube('deck', [(gx - .4, e, z_ - .05), (gx - .4, m, zg_t + .04)], .09, DESKA, 4, .5); tube('metal', [(gx - .5, e, z_ - .02), (SW, e, z_ - .02)], .06, (.3, .31, .33), 6, .4)
    box('metal', gx - .16, gx - .04, m + .4, m + .62, 2.95, 3.35, (.75, .75, .75), dens=.5); light((gx + .9, m, 2.5), (0, 0, -1), .3, .3, (1, .74, .42), 75); lantern(gx + .9, m, 2.35, .12, False)
    # tablice, skrzynka gazowa, numer, motor pod plandeką
    for a, b, z0, z1, k in ((m - 1.95, m - 1.45 + .02, 1.75, 2.1, (1.5, .1, .07)), (W * .08 - .3, W * .08 + .3, 1.75, 2.15, (.03, .07, .32)), (m - 1.0, m - .72, 1.2, 1.7, (1.5, 1.5, 1.5)), (m + .72, m + 1.05, 1.5, 1.75, (.4, .7, 1.3)), (m + .74, m + 1.02, 1.15, 1.4, (1.5, 1.5, 1.5))): box('plaster', SW - .06, SW - .035, a, b, z0, z1, k, 'r', dens=1)
    with ramka(SW - .063, W * .08, 0, math.pi): napis3d('1', .002, 1.97, .3, (1.7, 1.7, 1.7), False)
    with ramka(SW - .063, m - 1.7, 0, math.pi): napis3d('Izba Pamięci', .002, 1.96, .07, (1.7, 1.7, 1.7), False); napis3d('i Tradycji Rybackich', .002, 1.86, .05, (1.7, 1.7, 1.7), False)
    box('metal', SW - .34, SW - .06, m - 2.65, m - 2.05, .45, 1.15, (.85, .52, .02), dens=.8); tube('metal', [(SW - .2, m - 2.35, 0), (SW - .2, m - 2.35, .45)], .04, (.8, .8, .8), 6, .3)
    with ramka(SW - .36, m - 2.35, 0, math.pi): napis3d('GAZ', -.015, .85, .15, (.05, .05, .05), False)
    pr = [(-1.05, .16, .55), (-.75, .34, .95), (-.35, .4, 1.02), (.1, .38, .92), (.45, .42, 1.2), (.7, .4, 1.28), (.95, .22, .8), (1.15, .12, .45)]
    for a, b in zip(pr, pr[1:]):
        for s in (-1, 1): y_ = W * .23; f = lambda p, t: (SW - 1.05 + s * p[1] * (1 - .75 * t), y_ + p[0], .06 + p[2] * t); [q('metal', [f(a, t0), f(b, t0), f(b, t1), f(a, t1)], (s, 0, .4), (.022, .024, .032), uv=[(.62, .62)] * 4, dens=.6) for t0, t1 in ((0, .45), (.45, .8), (.8, 1.0))]; q('metal', [(SW - 1.05 + s * a[1] * .25, y_ + a[0], .06 + a[2]), (SW - 1.05 + s * b[1] * .25, y_ + b[0], .06 + b[2]), (SW - 1.05, y_ + b[0], .1 + b[2]), (SW - 1.05, y_ + a[0], .1 + a[2])], (0, 0, 1), (.022, .024, .032), uv=[(.62, .62)] * 4, dens=.6)
        tube('metal', [(SW - 1.06, W * .23 + a[0], .11 + a[2]), (SW - 1.06, W * .23 + b[0], .11 + b[2])], .012, (.75, .2, .05), 4, .2)
    light((SW - 2.2, m + 4, .15), (.8, 0, 1), 1.2, .1, (1, .72, .42), 60); light((SW - 2.2, m - 4.4, .15), (.8, 0, 1), 1.2, .1, (1, .72, .42), 60)
for k in (1, 3):      # szczyty domu
    a_, b_ = c[k], c[(k + 1) % 4]
    with na_krawedzi(a_, b_, zz):
        w = math.dist(a_, b_); deski(SW, 0, w, 1.0, T_, False); deski(SW - .03, 0, w, .05, 1.0, True); [okno_br(w * t, 1.12, 2.5, .95, .4) for t in (.28, .74)]; n = 34
        for j in range(n): y0_, y1_ = w * j / n, w * (j + 1) / n; hh = lambda y: min(T_ + 3.5 - abs(y - w / 2) * 7 / w, T_ + 3.5 - 1.35 * 7 / w); g_ = rnd(.8, 1.2); q('deck', [(SW - .05 - .012 * (j % 2), y0_ + .006, T_ - .1), (SW - .05 - .012 * (j % 2), y1_ - .006, T_ - .1), (SW - .05 - .012 * (j % 2), y1_ - .006, hh(y1_)), (SW - .05 - .012 * (j % 2), y0_ + .006, hh(y0_))], (-1, 0, 0), tuple(v * g_ for v in DESKA), dens=.4)
with na_krawedzi(c[2], c[3], zz): sciana(math.dist(c[2], c[3]), T_, 'deck', DESKA)
# ================= dom z muralem i plac z wystawą =================
MU = BUD[140]; x0, y0, x1, y1 = -10.65, -143.2, -5.72, -130.3; zz = g1(-5.7, -133) - .05; PIAS = (1.6, 1.42, .98); hw_, hz_ = 4.7, 3.5
with na_krawedzi((x1, y0), (x1, y1), zz):      # ściana wschodnia; y od północy (0) na południe
    W = y1 - y0
    for a in np.arange(0, W, 3.25): box('plaster', SW - .005, SW + .3, float(a), float(min(a + 3.24, W)), -1.5, hw_, PIAS, 'r', dens=.9)
    for a in (3.0, 7.6): box('plaster', SW - .02, SW + .9, a, a + 1.5, hw_ - .1, hw_ + .95, PIAS, dens=.7); box('plaster', SW - .1, SW + .98, a - .08, a + 1.58, hw_ + .95, hw_ + 1.07, (.7, .66, .6), dens=.4); tube('metal', [(SW + .4, a + .5, hw_ + 1.05), (SW + .4, a + .5, hw_ + 1.7)], .1, (.4, .42, .44), 8, .4)
    box('metal', SW - .08, SW + .3, -.1, W + .1, hw_, hw_ + .07, (.2, .19, .18), dens=.4); NB_ = (.42, .72, 1.45); xf = SW - .012
    def pociag(p, w, c_=NB_):
        for a, b in zip(p, p[1:]): L = math.dist(a, b) + 1e-6; nx_, ny_ = -(b[1] - a[1]) / L * w / 2, (b[0] - a[0]) / L * w / 2; q('plaster', [(xf - .004, a[0] - nx_, a[1] - ny_), (xf - .004, b[0] - nx_, b[1] - ny_), (xf - .004, b[0] + nx_, b[1] + ny_), (xf - .004, a[0] + nx_, a[1] + ny_)], (-1, 0, 0), c_, dens=.8)
    for k in range(9): f0 = rnd(0, 6); pociag([(u, 3.55 + .06 * k - .035 * (u - 6) + .16 * math.sin(u * 1.1 + k * .35) + .05 * math.sin(u * 3 + f0)) for u in np.linspace(3.4 + rnd(0, 2), 12.4 - rnd(0, 1.5), 22)], rnd(.025, .06))      # rzeka błękitną kreską
    for k in range(7): pociag([(2.8 - .12 * k + 1.3 * math.sin(t * 1.9) + .1 * math.sin(t * 9 + k), 3.7 - 3.2 * t) for t in np.linspace(0, 1, 16)], rnd(.02, .05))
    def bryla(y, z, w, h):
        q('plaster', [(xf, y - w / 2, z), (xf, y + w / 2, z), (xf, y + w / 2 * .92, z + h), (xf, y - w / 2 * .92, z + h)], (-1, 0, 0), (1.3, .98, .5), dens=1); q('plaster', [(xf - .003, y - w / 2 - .28, z + .12), (xf - .003, y - w / 2, z), (xf - .003, y - w / 2 * .92, z + h), (xf - .003, y - w / 2 - .2, z + h - .06)], (-1, 0, 0), (.9, .64, .3), dens=1); [pociag([(y - w * .3, z + h * t), (y + w * .3 * rnd(.5, 1), z + h * t)], .02, (.75, .55, .3)) for t in (.3, .5, .7)]
    bryla(3.35, 2.75, 2.4, 1.35); [bryla(*k) for k in ((4.6, 1.75, 1.0, .85), (7.4, 1.8, 1.1, .7), (2.6, .9, .8, .95), (5.7, .85, 1.1, .75), (8.4, .55, .9, .7), (10.6, 1.4, 1.2, .7))]
    with ramka(xf - .008, 3.35, 0, math.pi): napis3d('rodowód', .002, 3.42, .62, (.3, .55, 1.4), False)
    box('metal', SW - .35, SW, .25, .95, 0, .95, (.35, .36, .37), dens=.6)
    for a in (2.2, 6.2, 10.2): light((SW - 1.6, a, .1), (.75, 0, 1), .8, .12, (1, .85, .6), 85)
for a, b, h0, h1 in (((x1, y1), (x0, y1), hw_, hz_), ((x0, y0), (x1, y0), hz_, hw_)):      # ściany boczne pod spadek dachu
    q('plaster', [(a[0], a[1], zz - 1.5), (b[0], b[1], zz - 1.5), (b[0], b[1], zz + h1), (a[0], a[1], zz + h0)], (0, 1 if a[1] == y1 else -1, 0), (1.25, 1.12, .85), dens=.7)
q('plaster', [(x0, y1, zz - 1.5), (x0, y0, zz - 1.5), (x0, y0, zz + hz_), (x0, y1, zz + hz_)], (-1, 0, 0), (1.2, 1.1, .85), dens=.4); q('metal', [(x1, y0 - .15, zz + hw_ - .02), (x1, y1 + .15, zz + hw_ - .02), (x0 - .3, y1 + .15, zz + hz_), (x0 - .3, y0 - .15, zz + hz_)], (-.2, 0, 1), (.2, .19, .19), dens=.4)
with na_krawedzi((x1, y1), (x0, y1), zz): okno_br(3.2, 1.3, 2.9, 1.0, .5, (.12, .06, .04)); okno_br(3.2, 3.2, 3.75, .55, .1, (.12, .06, .04)); box('metal', SW - .03, SW, 0, 4.9, 3.0, 3.1, (.5, .48, .4), dens=.3)
for x, y, a, w, h, t in ((-1.2, -129.2, .5, 1.25, 1.5, 'POWSTANIE STYCZNIOWE'), (1.4, -129.0, .5, 1.25, 1.5, 'SEROK 1417'), (-3.2, -131.6, .35, .95, 1.55, 'NAREW I BUG'), (-.6, -132.0, .35, .95, 1.55, 'RYBACY'), (4.6, -130.6, .7, 1.15, 1.5, 'NASZE MIASTO')): stojak(x, y, a, w, h, t.replace('SEROK', 'SEROCK'), R.choice([(1.45, 1.42, 1.35), (1.1, .92, .6), (1.0, .85, .55)]))
for x, y, w, d in ((-2.4, -134.6, 3.2, .9), (3.0, -134.0, 3.0, .8)): z_ = g1(x, y); box('cobble', x - w / 2, x + w / 2, y - d / 2, y + d / 2, z_ - .4, z_ + .42, (.85, .82, .8), dens=.7); box('deck', x - w / 2 - .04, x + w / 2 + .04, y - d / 2, y + d / 2, z_ + .42, z_ + .48, (.7, .4, .3), dens=.6)      # kamienne ławy
box('plaster', -5.2, -4.6, -130.4, -129.8, g1(-5, -130), g1(-5, -130) + .75, (.8, .78, .72), 'd', dens=.5)
rabata(PLG((-5, -136), (7.6, -135.4), (7.6, -138.6), (-5, -139)), lambda x, y: KRZ_Z if y > -137.4 else KRZ_G, .95, (.45, .6), (.55, .95)); rabata(PLG((2.4, -131.4), (7.8, -131), (7.8, -133), (2.4, -133)), lambda x, y: KRZ_Z, .9); rabata(PLG((5.6, -128.8), (8.4, -128.6), (8.4, -130.4), (5.6, -130.4)).buffer(.3), lambda x, y: KRZ_G, .8, (.4, .55), (.5, .8))
rabata(PLG((18.4, -128.9), (24.4, -128.3), (24.4, -127.2), (18.4, -127.6)).buffer(.25), lambda x, y: KRZ_G, .8, (.45, .6), (.7, 1.0)); rabata(PLG((25, -128.6), (34, -126.9), (40, -125.2), (40, -128.6), (34, -131), (25, -133)), lambda x, y: R.choice([KRZ_G, KRZ_G, BORD, KRZ_B]), 1.05, (.5, .75), (.6, 1.2))
z_ = g1(25.2, -127.5); box('plaster', 24.9, 25.4, -127.9, -127.4, z_, z_ + .75, (.75, .68, .6), 'd', dens=.5)
# ================= północna strona: żywopłoty, białe filary z kutą bramą, szafki =================
def filary(p, brama=(), krok=3.1):
    """mur z białych filarów z daszkami, cokołem w szarym tynku i kutym przęsłem"""
    KU = (.045, .055, .055); w = wzdluz(p, krok)
    for x, y in w: z_ = g1(x, y); box('plaster', x - .26, x + .26, y - .26, y + .26, z_ - .5, z_ + 1.95, (1.65, 1.62, 1.55), 'd', dens=.8); box('plaster', x - .28, x + .28, y - .28, y + .28, z_ - .5, z_ + .5, (.75, .73, .7), 'd', dens=.6); box('metal', x - .36, x + .36, y - .36, y + .36, z_ + 1.95, z_ + 2.05, (.11, .11, .12), dens=.5)
    for n, (a, b) in enumerate(zip(w, w[1:])):
        L = math.dist(a, b); z_ = (g1(*a) + g1(*b)) / 2; br_ = n in brama; hs = .5 if not br_ else .08
        with ramka(*a, z_, math.atan2(b[1] - a[1], b[0] - a[0])):
            if not br_: box('plaster', .2, L - .2, -.13, .13, -.6, .5, (.72, .7, .67), 'd', dens=.6); box('plaster', .2, L - .2, -.18, .18, .5, .56, (.8, .38, .3), dens=.5)
            h_ = lambda t: 1.45 + .32 * math.sin(math.pi * t); n_ = int(L / .15)
            for k in range(2, n_ - 1): u = k * L / n_; h = h_(u / L); box('metal', u - .009, u + .009, -.009, .009, hs + .08, h + .1, KU, 'd', dens=.2); q('metal', [(u - .02, 0, h + .1), (u + .02, 0, h + .1), (u, 0, h + .24), (u, 0, h + .24)], (0, 1, 0), KU, dens=.2)
            for off in (0, -.14): tube('metal', [(L * t, 0, h_(t) + off) for t in np.linspace(.07, .93, 9)], .016, KU, 5, .3)
            tube('metal', [(L * .07, 0, hs + .12), (L * .93, 0, hs + .12)], .016, KU, 5, .3)
            if br_: tube('metal', [(L / 2 + .3 * math.cos(t), 0, .95 + .3 * math.sin(t)) for t in np.linspace(0, 6.283, 17)], .014, KU, 4, .2); tube('metal', [(L / 2 + .17 * math.cos(t), 0, .95 + .17 * math.sin(t)) for t in np.linspace(0, 6.283, 13)], .012, KU, 4, .2); box('metal', L / 2 - .03, L / 2 + .03, -.03, .03, .05, 1.8, KU, dens=.3)
murek = lambda p: ogrodzenie(p, 'prety', .32, .3, 3, (.05, .05, .05))
zywoplot(ciag(4.4, 11, 34), 1.7, 3.3, CIEM, 34); murek(ciag(3.35, 11, 34)); ogrodzenie(ciag(3.5, 36.5, 45), 'prety', 1.6, .35, col=(.05, .055, .06), brama=(1,)); zywoplot(ciag(4.6, 36.5, 45), 1.0, 1.9, CIEM, 34)
for k, s in enumerate((34.7, 35.5)):
    x, y, a = rowno(LWO, s, 3.55)
    with ramka(x, y, g1(x, y), a - math.pi / 2): box('metal', -.2, .2, -.38, .38, 0, 1.55 - .1 * k, (.85, .87, .86), 'd', dens=.8); [box('metal', -.215, -.2, u, u + .33, .25, 1.4 - .1 * k, (.95, .97, .95), 'r', dens=.8) for u in (-.36, .02)]; box('plaster', -.225, -.215, -.2, .2, .95, 1.12, (.05, .2, 1.1), 'r', dens=1)
filary(ciag(3.6, 45.6, 71), (0, 5)); zywoplot(ciag(5.6, 49, 60), 1.2, 1.5, CIEM, 30); zywoplot(ciag(4.6, 72, 102), 1.8, 3.0, CIEM, 34); murek(ciag(3.4, 72, 102))
for s, o, h, f in ((47, 7, 9, 's'), (52, 6.6, 7, 'd'), (58, 7.4, 8, 'd'), (64, 6.2, 10, 'd'), (69, 7.5, 12, 's'), (38, 6.6, 7, 's'), (76, 8, 11, 'd'), (86, 8, 9, 's'), (20, 8, 9, 'd')):
    x, y = wo(s, o)
    if min(b.distance(Point(x, y)) for b in BUD) > 1.5: swierk(x, y, g1(x, y), h) if f == 's' else drzewo(x, y, g1(x, y), h, 34)
# ================= południowa strona: tablice na płotku, hortensje, drogowskaz, stara gablota, brama =================
p = ciag(-5.0, 20, 37.5)
for n, (a, b) in enumerate(odcinki(p, 1.9)):
    L = math.dist(a, b); z_ = min(g1(*a), g1(*b))
    with ramka(*a, z_, math.atan2(b[1] - a[1], b[0] - a[0]) + math.pi / 2):
        tube('metal', [(0, 0, -.3), (0, 0, 1.15), (0, 0, 1.2), (0, 0, 1.28)], [.05, .05, .07, .02], (.05, .055, .07), 8, .5)
        for h in (.25, 1.05): tube('metal', [(0, 0, h), (0, -L, h)], .02, (.05, .055, .07), 5, .3)
        with ramka(.035, -L / 2, 0, 0 if False else 0): plansza(.02, L - .22, .3, .8, None, (1.55, 1.55, 1.5), (rnd(.35, .7), rnd(.4, .6), rnd(.4, .7)), -1); plansza(.02, L - .22, .3, .8, None, (1.55, 1.55, 1.5), (rnd(.35, .7), rnd(.4, .6), rnd(.4, .7)), 1)
def hortensja(x, y, r):
    krzak(x, y, r, r * 1.5, KRZ_G, 40); z_ = g1(x, y)
    for k in range(int(26 * r)): t = rnd(.25, 1); a = k * 2.4; u = math.sqrt(max(0, 1 - (t * .95) ** 2)); s = rnd(.07, .12); X, Y, Z_ = x + r * u * math.cos(a), y + r * u * math.sin(a), z_ + r * 1.45 * t; tube('plaster', [(X, Y, Z_ - s), (X, Y, Z_ - s * .3), (X, Y, Z_ + s * .5), (X, Y, Z_ + s)], [s * .3, s, s * .8, .01], tuple(v * rnd(.85, 1.1) for v in (1.55, 1.6, 1.2)), 6, .7)
for s, o, r in ((12.4, -6.0, .8), (13.9, -5.7, .95), (15.4, -5.9, .8), (16.9, -5.5, .95), (18.4, -5.4, .8)): hortensja(*wo(s, o), r)
ogrodzenie(ciag(-6.9, 9.5, 19.5), 'prety', 1.15, 0, col=(.05, .055, .07)); rabata(Polygon(ciag(-7.2, 9, 20) + ciag(-9.5, 9, 20)[::-1]), lambda x, y: R.choice([KRZ_G, BORD]), 1.1, (.6, .9), (.9, 1.7))
x, y = 65.6, -118.4; z_ = g1(x, y); tube('metal', [(x, y, z_ - .2), (x, y, z_ + 3.0)], .045, (.06, .06, .07), 8, .4)
for k, a in enumerate((.35, .45, 3.3, 3.4)):
    with ramka(x, y, z_ + 2.1 + .2 * k, a): box('metal', .05, .85, -.012, .012, 0, .17, (.03, .10, .5), dens=.8); [box('plaster', .12, .7, *sorted((s * .013, s * .015)), .05, .11, (1.5, 1.5, 1.5), dens=.8) for s in (-1, 1)]
x, y = 68.8, -119.6; z_ = g1(x, y)
with ramka(x, y, z_, 1.35):
    for t in (-1.1, 1.1): tube('metal', [(0, t, -.2), (0, t, 2.75)], .035, (.32, .13, .09), 5, .4)
    for h in (1.35, 2.72): tube('metal', [(0, -1.1, h), (0, 1.1, h)], .035, (.32, .13, .09), 5, .4)
    box('metal', -.01, .01, -1.07, 1.07, 1.38, 2.69, (.34, .38, .37), dens=.6)
zywoplot([(66.4, -121.4), (71.6, -121.0)], 1.2, 1.6, CIEM, 34); ogrodzenie([(72.4, -120.8), (77.6, -119.8)], 'sztachety', 1.55, 0, 2.6, (.07, .045, .05)); zywoplot([(78.4, -119.4), (83.4, -118.8), (87.5, -121.2)], 1.3, 1.9, CIEM, 34)
# ================= plac przed kościołem: mur z filarami, brama, kiosk z dachówką, dzwonnica, krzyż, figury =================
def filar(x, y, h=1.75):
    z_ = g1(x, y); box('brick', x - .33, x + .33, y - .33, y + .33, z_ - .5, z_ + h, (1.15, .95, .85), 'd', dens=.9); box('plaster', x - .4, x + .4, y - .4, y + .4, z_ + h, z_ + h + .07, (1.05, 1.08, 1.12), dens=.5); e = [(x - .4, y - .4), (x + .4, y - .4), (x + .4, y + .4), (x - .4, y + .4)]; [q('plaster', [(*e[k], z_ + h + .07), (*e[(k + 1) % 4], z_ + h + .07), (x, y, z_ + h + .32), (x, y, z_ + h + .32)], ((e[k][0] + e[(k + 1) % 4][0]) / 2 - x, (e[k][1] + e[(k + 1) % 4][1]) / 2 - y, 1), (1.05, 1.08, 1.12), dens=.6) for k in range(4)]
def murb(a, b, h=1.05):
    L = math.dist(a, b)
    with na_krawedzi(a, b, (g1(*a) + g1(*b)) / 2):
        n = max(1, round(L / 2.2)); [box('plaster', SW - .14, SW + .14, L * k / n, L * (k + 1) / n, -.5, h, tuple(v * rnd(.92, 1.05) for v in (1.45, 1.44, 1.38)), 'd', dens=.8) for k in range(n)]; box('plaster', SW - .16, SW + .16, 0, L, -.5, .16, (.7, .68, .65), 'd', dens=.4); box('plaster', SW - .25, SW + .25, 0, L, h, h + .09, (.95, .97, 1.0), dens=.6)
def brama_k(a, b, h=1.5, dwa=True):
    """kuta brama z grotami, opadająca ku środkowi"""
    KU = (.03, .03, .033); L = math.dist(a, b); f = lambda t: h - (.38 * math.sin(math.pi * t) if dwa else .0)
    with ramka(*a, (g1(*a) + g1(*b)) / 2 + .06, math.atan2(b[1] - a[1], b[0] - a[0])):
        n = int(L / .115)
        for k in range(1, n): t = k / n; box('metal', L * t - .009, L * t + .009, -.009, .009, .05, f(t), KU, 'd', dens=.25); q('metal', [(L * t - .025, 0, f(t)), (L * t + .025, 0, f(t)), (L * t, 0, f(t) + .15), (L * t, 0, f(t) + .15)], (0, 1, 0), KU, dens=.2)
        for z0 in (.1, .42): tube('metal', [(0, 0, z0), (L, 0, z0)], .018, KU, 5, .3)
        tube('metal', [(L * t, 0, f(t) - .12) for t in np.linspace(0, 1, 13)], .018, KU, 5, .3)
        if dwa:
            for s in (-1, 1): tube('metal', [(L / 2 + s * (L / 2 - .05) * (1 - u), 0, .5 + .62 * math.sin(u * 1.57)) for u in np.linspace(0, 1, 8)], .014, KU, 4, .2)
            tube('metal', [(L / 2, 0, .02), (L / 2, 0, 2.0)], .03, KU, 6, .3); tube('metal', [(L / 2 - .22, 0, 1.72), (L / 2 + .22, 0, 1.72)], .022, KU, 5, .3); box('plaster', L * .3, L * .3 + .3, -.02, -.015, .95, 1.07, (1.6, 1.6, 1.6), dens=.8)
gm = LineString([(74.6, -86.2), (75.05, -91.4), (76.6, -99.3), (78.4, -108.6), (79.2, -112.2)]); pg = lambda y: (float(np.interp(-y, [86.2, 91.4, 99.3, 108.6, 112.2], [74.6, 75.05, 76.6, 78.4, 79.2])), y)
FI = [-84.2, -86.6, -92.0, -95.3, -96.5, -100.4, -101.8, -106.4, -112.2]
for y in FI: filar(*pg(y))
for a, b in ((-84.5, -86.3), (-92.3, -95.0), (-102.1, -106.1), (-106.7, -111.9)): murb(pg(a), pg(b))
brama_k(pg(-96.8), pg(-100.1), 1.6); brama_k(pg(-95.6), pg(-96.2), 1.5, False); brama_k(pg(-100.7), pg(-101.5), 1.5, False); ty = [(79.2, -112.2), (85.6, -115.0), (92, -118.0), (98.4, -120.9)]
for a, b in zip(ty, ty[1:]): filar(*b, 1.2); murb(a, b, .75)
KX, KY = 75.2, -89.4; z_ = g1(KX, KY); CEG = (1.0, .85, .78)
with ramka(KX, KY, z_, .18):
    box('brick', -1.25, 1.25, -1.25, 1.25, -.5, 2.3, CEG, 'ud', dens=1); box('plaster', -1.33, 1.33, -1.33, 1.33, -.5, .22, (.9, .85, .8), 'd', dens=.5)
    box('metal', -1.29, -1.25, -.55, .45, .75, 1.95, (.17, .025, .02), 'r', dens=.8); box('plaster', -1.3, -1.25, .55, 1.1, 1.3, 1.95, (1.4, 1.4, 1.35), 'r', dens=.8); box('plaster', -.6, .6, 1.25, 1.3, 1.25, 1.9, (1.45, 1.45, 1.4), dens=.9); [box('plaster', -.55, rnd(.2, .55), 1.3, 1.304, 1.3 + k * .065, 1.33 + k * .065, (.3, .3, .3), 'd', dens=.8) for k in range(8)]
    pz = [(1.95, 2.18), (1.35, 2.62), (.85, 3.15), (.45, 3.8), (.16, 4.5)]
    for (r0, h0), (r1, h1) in zip(pz, pz[1:]):
        for k in range(4): a, b = k * math.pi / 2 + math.pi / 4, (k + 1) * math.pi / 2 + math.pi / 4; s2 = math.sqrt(2); f = lambda r, t, h: (r * s2 * math.cos(t), r * s2 * math.sin(t), h); polac(f(r0, a, h0), f(r0, b, h0), f(r1, b, h1), f(r1, a, h1), (1.05, .85, .78), .9); tube('roof', [f(r0, a, h0 + .03), f(r1, a, h1 + .03)], .075, (1.3, .95, .85), 6, .5)
    q('deck', [(-1.95, -1.95, 2.16), (1.95, -1.95, 2.16), (1.95, 1.95, 2.16), (-1.95, 1.95, 2.16)], (0, 0, -1), (.5, .35, .28), dens=.5); tube('metal', [(0, 0, 4.4), (0, 0, 5.1)], .02, (.05, .05, .05), 5, .2); tube('metal', [(0, -.16, 4.9), (0, .16, 4.9)], .02, (.05, .05, .05), 5, .2)
    light((-1.55, 0, 2.1), (.35, 0, -1), .2, .8, (1, .76, .45), 40); light((0, 1.6, 2.1), (0, -.35, -1), .8, .2, (1, .76, .45), 40)
x, y = 74.2, -92.6; z_ = g1(x, y)      # gablota z ogłoszeniami na słupku
with ramka(x, y, z_, math.pi + .15):
    tube('metal', [(0, 0, -.1), (0, 0, .9), (0, 0, .95), (0, 0, 1.1)], [.06, .045, .07, .04], (.03, .03, .035), 8, .4); box('metal', -.06, .06, -.32, .32, 1.1, 1.95, (.03, .03, .035), dens=.6); box('plaster', .061, .066, -.24, .24, 1.2, 1.78, (1.5, 1.5, 1.45), 'l', dens=1); q('metal', [(0, -.4, 1.95), (0, .4, 1.95), (0, 0, 2.25), (0, 0, 2.25)], (1, 0, 0), (.03, .03, .035), dens=.5); tube('metal', [(0, 0, 2.2), (0, 0, 2.4)], [.03, .01], (.03, .03, .035), 5, .2)
def figura(x, y, h, coko):
    """biała figura na cokole: szata, ramiona, głowa"""
    z_ = g1(x, y); B_ = (1.55, 1.53, 1.45); box('brick', x - .42, x + .42, y - .42, y + .42, z_ - .3, z_ + coko, (1, .85, .8), 'd', dens=.7); box('plaster', x - .5, x + .5, y - .5, y + .5, z_ + coko, z_ + coko + .1, (1.1, 1.1, 1.05), dens=.5); z0 = z_ + coko + .1
    tube('plaster', [(x, y, z0 + h * t) for t in (0, .12, .35, .55, .7, .8, .84)], [h * r for r in (.17, .155, .12, .115, .125, .10, .045)], B_, 10, .9); tube('plaster', [(x, y, z0 + h * t) for t in (.82, .87, .93, .985, 1.0)], [h * r for r in (.04, .062, .068, .045, .01)], B_, 9, .9); [tube('plaster', [(x - .0, y + s * h * .12, z0 + h * .75), (x - h * .07, y + s * h * .12, z0 + h * .6), (x - h * .14, y + s * h * .03, z0 + h * .63)], [h * .045, h * .04, h * .025], B_, 7, .8) for s in (-1, 1)]
figura(80.2, -89.2, 1.75, 1.0); figura(80.6, -91.8, .95, .6); ogrodzenie([(78.6, -87.6), (78.4, -93.2), (82.4, -93.2)], 'prety', .7, 0, 1.6, (.04, .04, .04)); light((78.6, -89.6, g1(78.6, -89.6) + .2), (.6, .1, 1), .4, .1, (1, .9, .75), 60)
x, y = 80.6, -105.4; z_ = g1(x, y); box('deck', x - .13, x + .13, y - .13, y + .13, z_ - .3, z_ + 5.6, (.38, .27, .24), dens=.6); box('deck', x - .11, x + .11, y - 1.25, y + 1.25, z_ + 4.1, z_ + 4.35, (.38, .27, .24), dens=.6)      # drewniany krzyż
x, y = 82.6, -109.0; z_ = g1(x, y); DZ_ = (.8, .36, .28)
with ramka(x, y, z_, .25):
    for a in (-1, 1): [tube('deck', [(a * .75, s * .75, -.2), (a * .55, s * .5, 2.9)], .07, DZ_, 6, .4) for s in (-1, 1)]; tube('deck', [(a * .6, -.6, 1.9), (a * .6, .6, 1.9)], .05, DZ_, 5, .3); polac((a * 1.0, -1.1, 2.75), (a * 1.0, 1.1, 2.75), (0, 1.1, 3.5), (0, -1.1, 3.5), (1, .8, .75), .8)
    tube('deck', [(0, -.6, 2.85), (0, .6, 2.85)], .07, DZ_, 6, .4); tube('metal', [(0, 0, t) for t in (2.8, 2.72, 2.45, 2.15, 1.98, 1.95)], [.05, .2, .27, .33, .45, .4], (.62, .60, .52), 14, .7)
for x, y, r in ((84.4, -111.4, .7), (81.0, -110.2, .5), (86, -112.6, .6)): krzak(x, y, r, r * 1.4, KRZ_Z)
zi = [(3, .35, .7), (2.2, .2, .5), (.5, .9, .4)]
def donica(x, y):
    """drewniana donica z rozplenicą i różowymi kwiatami"""
    z_ = g1(x, y); box('deck', x - .34, x + .34, y - .34, y + .34, z_, z_ + .6, (.75, .3, .2), 'd', dens=.8); box('deck', x - .38, x + .38, y - .38, y + .38, z_ + .54, z_ + .62, (.85, .36, .25), dens=.6); listki(x - .3, x + .3, y - .3, y + .3, z_ + .62, z_ + .85, zi, 60, .1)
    for k in range(34): a = k * 2.4; l = rnd(.35, .75); tube('metal', [(x, y, z_ + .6), (x + l * .4 * math.cos(a), y + l * .4 * math.sin(a), z_ + .7 + l * .8), (x + l * math.cos(a), y + l * math.sin(a), z_ + .75 + l * .75)], [.012, .009, .003], (.17, .08, .10), 3, .15)
for y in (-103.4, -107.4): x_, _ = pg(y); donica(x_ - 1.1, y)
znak(pg(-94.4)[0] - 1.1, -94.4, math.pi - .2, 'A', 2.3)
x, y = 76.9, -110.6; slup(x, y, 7.8, None, True); SK_ = SLUPY[-1]; skrzynka(*SK_[:2], SK_[2] - 2.2, math.pi)
# ================= Farna: kuliste klony w kratach, stojaki, tablica, auta, linia parkingu =================
def fr(s, o, dz=.13): return rog(idx(s), o, dz)
def pas_f(s0, s1, o, w=.22): p = [fr(a, b, .012) for a, b in ((s0, o - w / 2), (s0, o + w / 2), (s1, o + w / 2), (s1, o - w / 2))]; q('plaster', p, (0, 0, 1), BW, dens=.7)
for s in np.arange(17, 66, 2.1): pas_f(float(s), float(s) + 1.0, -(HW[idx(float(s))] - 1.35))
for s in (31, 38, 45, 52, 59, 66):
    i = idx(s); x, y, z_ = fr(s, HW[i] + 1.15); klon(x, y, z_, 1.3, 2.35, None); tube('metal', [(x, y, z_ + .165), (x, y, z_ + .185)], [.72, .7], (.04, .04, .045), 16, .4)
    for t in range(10): a = t * .628; tube('metal', [(x + .2 * math.cos(a), y + .2 * math.sin(a), z_ + .15), (x + .2 * math.cos(a), y + .2 * math.sin(a), z_ + 1.35), (x + .27 * math.cos(a), y + .27 * math.sin(a), z_ + 1.5)], .009, (.04, .04, .045), 4, .2)
    for h in (.4, .9, 1.34): tube('metal', [(x + .2 * math.cos(t * .5236), y + .2 * math.sin(t * .5236), z_ + h) for t in range(13)], .009, (.04, .04, .045), 4, .2)
for s in (48.6, 55.4):      # stojaki na rowery
    i = idx(s); a, b = fr(s - 1.2, HW[i] + .8), fr(s + 1.2, HW[i] + .8)
    for p in (a, b): tube('metal', [(*p[:2], p[2]), (*p[:2], p[2] + .8), (*p[:2], p[2] + .9)], [.05, .04, .06], (.04, .04, .045), 7, .4)
    tube('metal', [(*a[:2], a[2] + .68), (*b[:2], b[2] + .68)], .022, (.04, .04, .045), 6, .3); al = math.atan2(b[1] - a[1], b[0] - a[0])
    for t in (.2, .5, .8): c_ = [a[k] + (b[k] - a[k]) * t for k in (0, 1)]; [tube('metal', [(c_[0] + (.3 * math.cos(u) + e * .09) * math.cos(al + .9), c_[1] + (.3 * math.cos(u) + e * .09) * math.sin(al + .9), a[2] + .34 + .3 * math.sin(u)) for u in np.linspace(0, 6.283, 13)], .01, (.04, .04, .045), 4, .2) for e in (-.5, .5)]
for s in (42, 62.8): x, y, z_ = fr(s, HW[idx(s)] + 1.1); a = math.atan2(T[idx(s)][1], T[idx(s)][0]); tablica(x, y, a + .35)
for s, c_ in ((15.5, (.55, .56, .57)), (23.5, (.03, .035, .05)), (29.3, (.42, .02, .025)), (35.4, (.05, .055, .065)), (50.5, (.04, .10, .24))): i = idx(s); x, y, z_ = fr(s, -(HW[i] + .55), .06); auto(x, y, z_, math.atan2(T[i][1], T[i][0]) + math.pi * (s > 20) + rnd(-.03, .03), c_, kombi=True)
i = idx(67.5); x, y, z_ = fr(67.5, HW[i] + .6); zakazwj(x, y, math.atan2(-T[i][1], -T[i][0]) + math.pi)
zywoplot([(62.6, -108.6), (61.4, -101.5), (60.4, -95.2)], 1.5, 3.0, CIEM, 34); ogrodzenie([(63.9, -106.6), (62.4, -97.8), (61.6, -93.0)], 'prety', 1.35, .15, col=(.045, .05, .05), brama=(1,)); tuja(61.6, -94.2, 2.8); tuja(60.6, -93.4, 3.1); tuja(59.4, -93.2, 2.6)
# ================= zielona kamienica: podcienia z łukami i białymi balustradami od Farnej, poczta na rogu =================
OLIW, OLIC = (.78, .92, .40), (.12, .24, .13); BIEL_ = (1.6, 1.62, 1.6)
def kratka(y0, y1, z0, z1, x, lit=.4, nx=3, nz=3):
    q('glass', [(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)], (-1, 0, 0), (lit, 1.5 / 16, .6, 0), [(0, 0), (y1 - y0, 0), (y1 - y0, z1 - z0), (0, z1 - z0)], (y1 - y0, z1 - z0), 0); e = .035
    for k in range(nx + 1): u = y0 + (y1 - y0) * k / nx; box('plaster', x - .05, x - .005, u - e, u + e, z0, z1, BIEL_, 'r', dens=.5)
    for k in range(nz + 1): u = z0 + (z1 - z0) * k / nz; box('plaster', x - .045, x - .005, y0, y1, u - e, u + e, BIEL_, 'r', dens=.5)
c = [(56.7, -72.2), (52.6, -47.1), (42.6, -48.7), (46.7, -73.8)]; W, D_ = math.dist(c[0], c[1]), 10.1; zz = float(np.mean([g1(*c[0]), g1(*c[1])])) + .13; H1, H2 = 3.75, 6.75; np_ = 6; B_ = W / np_
with na_krawedzi(c[0], c[1], zz):
    gl = 2.1; xi = SW + gl; box('plaster', SW, xi, 0, W, -1.5, .55, OLIC, 'ud', dens=.8); q('paving', [(SW, 0, .55), (xi, 0, .55), (xi, W, .55), (SW, W, .55)], (0, 0, 1), CZK, dens=.8); q('plaster', [(SW, 0, H1 - .15), (xi, 0, H1 - .15), (xi, W, H1 - .15), (SW, W, H1 - .15)], (0, 0, -1), (1.2, 1.3, .9), dens=.6)
    for k in range(np_):
        y0_, y1_ = k * B_, (k + 1) * B_; m = (y0_ + y1_) / 2; r = B_ / 2 - .55; a, b = m - r, m + r; zl = 2.35; pr_ = k == 3
        [q('plaster', [(SW, *s_, .55), (SW, s_[1], .55), (SW, s_[1], H1), (SW, s_[0], H1)] if False else [(SW, s_[0], .5), (SW, s_[1], .5), (SW, s_[1], H1), (SW, s_[0], H1)], (-1, 0, 0), OLIW, dens=.8) for s_ in ((y0_, a), (b, y1_))]; n = 10; hr = .95 if not pr_ else .02; f = lambda t: (m - r * math.cos(math.pi * t), zl + (.35 if pr_ else 0) + hr * math.sin(math.pi * t))
        for j in range(n): u, v = f(j / n), f((j + 1) / n); q('plaster', [(SW, *u), (SW, *v), (SW, v[0], H1), (SW, u[0], H1)], (-1, 0, 0), OLIW, dens=.8); q('plaster', [(SW, *u), (SW, *v), (SW + .4, *v), (SW + .4, *u)], (0, 0, -1), tuple(v_ * .9 for v_ in OLIW), dens=.7)
        for y, n__ in ((a, 1), (b, -1)): q('plaster', [(SW, y, .55), (SW + .4, y, .55), (SW + .4, y, zl + (.35 if pr_ else 0)), (SW, y, zl + (.35 if pr_ else 0))], (0, n__, 0), OLIW, dens=.7); box('plaster', SW + .4, SW + .42, *sorted((y, y - n__ * .55)), .55, H1, OLIW, 'l', dens=.4)
        for h in (.72, .9, 1.08, 1.26, 1.45): tube('metal', [(SW + .12, a, h), (SW + .12, b, h)], .028 if h > 1.4 else .018, (.92, .93, .92), 6, .4)
        for u in np.linspace(a + .05, b - .05, 4): tube('metal', [(SW + .12, float(u), .55), (SW + .12, float(u), 1.45)], .025, (.92, .93, .92), 6, .4)
        box('plaster', SW - .06, SW + .05, a - .05, b + .05, .5, .56, (1.2, 1.05, .85), dens=.5)
        kratka(m - 1.25, m + 1.25, .95 if k % 2 else .6, 3.0, xi - .02, (.9, .35, .75, .5, .15, .6)[k], 3, 4 if k % 2 == 0 else 3); [q('plaster', [(xi, *s_, .5)[:2] + (.5,), (xi, s_[1], .5), (xi, s_[1], H1), (xi, s_[0], H1)], (-1, 0, 0), OLIW, dens=.6) for s_ in ((y0_, m - 1.25), (m + 1.25, y1_))]; q('plaster', [(xi, m - 1.25, 3.0), (xi, m + 1.25, 3.0), (xi, m + 1.25, H1), (xi, m - 1.25, H1)], (-1, 0, 0), OLIW, dens=.6); q('plaster', [(xi, m - 1.25, .5), (xi, m + 1.25, .5), (xi, m + 1.25, .95 if k % 2 else .6), (xi, m - 1.25, .95 if k % 2 else .6)], (-1, 0, 0), OLIC, dens=.6)
        box('glow', SW + 1.0, SW + 1.25, m - .3, m + .3, H1 - .2, H1 - .16, (1, .88, .66, .9), 'u', dens=0); light((SW + 1.1, m, H1 - .25), (0, 0, -1), .25, .6, (1, .84, .6), 95)
        for yy in (m - 1.0, m + 1.0): window(1, yy - 1.0 - (.21 if yy < m else 0) if False else (y0_ if yy < m else m), m if yy < m else y1_, H1, H2, yy - .55, yy + .55, H1 + .85, H1 + 2.4, 'plaster', OLIW, False, R.choice([.05, .5, .8, .6]), 5 + R.randrange(3), .8, .16); [box('plaster', SW + .03, SW + .07, yy - .5, yy + .5, H1 + .85 + t - .025, H1 + .85 + t + .025, BIEL_, 'r', dens=.4) for t in (.52, 1.04)]
        tube('metal', [(SW - .05, y0_ + .02, H2), (SW - .05, y0_ + .02, .1)], .05, (.62, .64, .64), 7, .4) if k % 2 == 0 else None
    for za, o, h in ((H1 - .12, .12, .1), (H1 - .02, .22, .1), (H1 + .08, .1, .08), (H2 - .3, .14, .14), (H2 - .16, .28, .16)): box('plaster', SW - o, SW, -.05, W + .05, za, za + h, tuple(v * .86 for v in OLIW), 'r', dens=.6)
    szczyty(W, D_, H2, 'plaster', OLIW); [box('plaster', SW - .01, SW + D_, *sorted((y, y + s * .02)), -.5, .5, OLIC, dens=.4) for y, s in ((0, -1), (W, 1))]; dach(W, D_, H2, 3.9, 'plaster', OLIW, WI, True, .45, .25, 2); [lukarna(W * (t + .5) / 5, H2, 3.9 / (D_ / 2), 1.7, WI, R.choice([.05, .5, .8]), t % 2 == 0) for t in range(5)]
cp = [(48.3, -42.6), (39.4, -44)]; W = math.dist(*cp); zz = float(np.mean([g1(*k) for k in cp])) + .13      # szyld poczty nad wejściem od rynku
with na_krawedzi(*cp, zz):
    y = W - 3.6; box('metal', SW - .5, SW - .2, y - 2.6, y + 2.6, 2.95, 3.95, (.02, .045, .30), dens=1)
    with ramka(SW - .51, y, 0, math.pi):
        napis3d('Poczta', .002, 3.45, .5, (1.75, 1.75, 1.7), False) if False else None
    for t, u in (('Poczta', 1.45), ('Polska', -1.45)):
        with ramka(SW - .51, y + u, 0, math.pi): napis3d(t, .003, 3.43, .56, (1, .97, .88), False, .22)
    ZO_ = (1.0, .62, .04); tube('metal', [(SW - .53, y + .24 * math.cos(t), 3.42 + .2 * math.sin(t)) for t in np.linspace(0, 6.283, 15)], .035, ZO_, 5, .5); tube('metal', [(SW - .53, y - .1, 3.6), (SW - .53, y - .42, 3.7)], [.03, .12], ZO_, 7, .5); tube('metal', [(SW - .53, y + .1, 3.6), (SW - .53, y + .36, 3.72)], .025, ZO_, 5, .5)
    light((SW - 1.1, y, 4.15), (.6, 0, -1), 4, .1, (1, .95, .85), 70); box('metal', SW - .75, SW - .25, y - 2.3, y - 1.75, .05, 1.15, (.75, .03, .025), dens=.8); box('metal', SW - .77, SW - .75, y - 2.2, y - 1.85, .85, .92, (.02, .02, .02), dens=.5)
# ================= przewody i latarnie =================
SW_ = [slup(*wo(s, o)[:2], 8.4, None, d) for s, o, d in ((14, -4.6, True), (44.5, -4.4, True), (76.6, -3.5, False))]; linie(SK_, SW_[0], 4); linie(SW_[0], SW_[1], 4); linie(SW_[1], SW_[2], 4)
for s, o, a in ((9.2, 3.2, 1), (40.5, -4.3, -1), (68.5, -5.0, -1), (88, -3.6, -1), (26, -4.4, -1)):
    x, y, k = rowno(LWO, s, o); k = k + math.pi / 2 * (1 if o > 0 else -1); latarnia(x, y, g1(x, y), k, 5.4, 1, (1, .76, .46), 760, True); light((x, y, g1(x, y) + 4.6), (0, 0, -1), .4, .4, (1, .76, .46), 420)
for x, y, k in ((-39.6, -112, 0), (-46.9, -96, math.pi), (-43.8, -80, 0), (-51.2, -64, math.pi)): latarnia(x, y, g1(x, y), k + math.pi, 5.4, 1, (1, .76, .46), 760, False)      # zachodnia część św. Wojciecha w stronę rynku
for x, y, h in ((28, -141, 17), (33.5, -135.5, 15), (21, -145, 15), (40.5, -131, 13), (12, -147, 14), (0, -143, 13), (46.5, -128, 12), (52, -127, 11), (-16, -134, 12), (-24, -133, 13)):
    if min(b.distance(Point(x, y)) for b in BUD) > 1: drzewo(x, y, g1(x, y), h, 46)
for x, y, h in ((-3, -142, 10), (-14, -132.6, 9)): swierk(x, y, g1(x, y), h)
print('okolice kościoła', len(Q), flush=True)
