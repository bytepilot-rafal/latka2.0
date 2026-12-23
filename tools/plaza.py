"""Wjazd na plażę: skrzyżowanie Brukowej, Niskiej i Retmańskiej (wykonywany przez serock.py). Wygląd odtworzony ze zdjęć ulicy."""
BW, CZK = (1.75, 1.72, 1.65), (1.5, .62, .5)
RET = LineString([p for r in D['drogi'] if r['n'] == 'Retmańska' for p in r['p'] if p[1] < 290]); WJ = LineString([(190.6, 211.2), (206.3, 211.0), (211.2, 208.0), (238.2, 206.9), (246, 206.7)])
def rowno(l, s, o=0):
    """punkt na linii l w odległości s, odsunięty o metrów w prawo, i kierunek"""
    a, b = l.interpolate(s), l.interpolate(min(s + .5, l.length)); a = l.interpolate(s - .5) if a.distance(b) < .1 else a; k = a.distance(b); dx, dy = (b.x - a.x) / k, (b.y - a.y) / k; c = l.interpolate(s); return c.x + dy * o, c.y - dx * o, math.atan2(dy, dx)
wolne_pl = lambda x, y, r=.3: not KOR.buffer(r).contains(Point(x, y)) and not any(b.distance(Point(x, y)) < r for b in BUD if b.distance(Point(x, y)) < 9)
def farba(p, col=BW):
    """znak poziomy na jezdni; długie pasy dzielone, żeby leżały na terenie"""
    q('plaster', [(a, b, g1(a, b) + .018) for a, b in p], (0, 0, 1), col, dens=.6)
def pas(l, s0, s1, o, w=.14, przerwa=0, kreska=1.0):
    s = s0
    while s < s1 - .2:
        e = min(s + kreska, s1); a, b = rowno(l, s, o - w / 2), rowno(l, s, o + w / 2); c, d = rowno(l, e, o + w / 2), rowno(l, e, o - w / 2); farba([a[:2], b[:2], c[:2], d[:2]]); s = e + przerwa
# --- krawężniki ulic bez chodnika wymodelowanego przy trasie ---
def kraweznik(l, o, s0, s1, omin=None):
    s = s0
    while s < s1 - .1:
        e = min(s + 1.5, s1); a, b = rowno(l, s, o), rowno(l, e, o); m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); s = e
        if not wolne_pl(*m, .1) or omin is not None and omin.contains(Point(m)): continue
        z0, z1 = g1(*a[:2]), g1(*b[:2]); s_ = 1 if o > 0 else -1; c, d = rowno(l, e, o + s_ * .15), rowno(l, s - (e - s + 1.5) * 0, o + s_ * .15); d = rowno(l, e - math.dist(a[:2], b[:2]), o + s_ * .15); G = (.86, .85, .82)
        q('plaster', [(a[0], a[1], z0 - .05), (b[0], b[1], z1 - .05), (b[0], b[1], z1 + .11), (a[0], a[1], z0 + .11)], (-(math.sin(a[2])) * s_, math.cos(a[2]) * s_, 0), G, dens=.7); q('plaster', [(a[0], a[1], z0 + .11), (b[0], b[1], z1 + .11), (c[0], c[1], z1 + .11), (d[0], d[1], z0 + .11)], (0, 0, 1), G, dens=.7)
wj_w = WJ.buffer(3.4, cap_style='flat').union(Point(190.6, 211.2).buffer(4.5)); L_R = RET.length
kraweznik(RET, 3.05, 6, L_R - 2, wj_w); kraweznik(RET, -3.05, 8, L_R - 2); kraweznik(WJ, 2.6, 5.5, 44); kraweznik(WJ, -2.6, 5.5, 44)
# --- znaki poziome ---
for s in np.arange(4, 34, 3.2): pas(RET, s, s + 1.3, 0, .16)
for s in np.arange(48, L_R - 3, 6): pas(RET, s, s + 2, 0, .12)
for k in range(6): x, y, a = rowno(RET, 41, -2.5 + k); u = (math.cos(a), math.sin(a)); w = (u[1] * .25, -u[0] * .25); farba([(x - u[0] * 1.5 - w[0], y - u[1] * 1.5 - w[1]), (x + u[0] * 1.5 - w[0], y + u[1] * 1.5 - w[1]), (x + u[0] * 1.5 + w[0], y + u[1] * 1.5 + w[1]), (x - u[0] * 1.5 + w[0], y - u[1] * 1.5 + w[1])])      # przejście przy pawilonie
for s_, s0, s1 in ((-1, 14, 27), (1, 22, 33)):       # powierzchnie wyłączone: zwężający się trójkąt z ukośnymi pasami
    f = lambda s: 2.85 - 1.9 * (s - s0) / (s1 - s0); pas(RET, s0, s1, s_ * 2.85, .13); n_ = int((s1 - s0) / .75)
    for k in range(n_):
        s = s0 + .4 + k * .75; a, b, c, d = rowno(RET, s, s_ * 2.8), rowno(RET, s + .32, s_ * 2.8), rowno(RET, s + 1.02, s_ * f(s)), rowno(RET, s + .7, s_ * f(s)); farba([a[:2], b[:2], c[:2], d[:2]])
    for k in range(6): t0, t1 = [s0 + (s1 - s0) * j / 6 for j in (k, k + 1)]; a, b, c, d = rowno(RET, t0, s_ * f(t0)), rowno(RET, t0, s_ * (f(t0) - .16)), rowno(RET, t1, s_ * (f(t1) - .16)), rowno(RET, t1, s_ * f(t1)); farba([a[:2], b[:2], c[:2], d[:2]])
for k in range(7): x, y = 181.0 + k * .72, 187.6 + k * .12; farba([(x, y), (x + .5, y + .08), (x + .25, y - .62), (x + .25, y - .62)]) if False else None
def wlaz(x, y): p = [(a, b, g1(a, b) + .03) for a, b in [(x + .33 * math.cos(k * math.pi / 5), y + .33 * math.sin(k * math.pi / 5)) for k in range(10)]]; [q('metal', [p[0], p[k], p[k + 1], p[k + 2]] if k + 2 < 10 else [p[0], p[8], p[9], p[9]], (0, 0, 1), (.16, .15, .14), dens=.6) for k in (1, 3, 5, 7)]
wlaz(188.2, 206); wlaz(196, 210.4); wlaz(186.2, 216)
# --- pawilon z czerwonym dachem: przebieralnie, gablota, podcień na słupie ---
x0, x1, y0, y1 = 195.6, 203.2, 223.6, 232.2; z = max(g1(195.6, 223.6), g1(203.2, 223.6), g1(199, 227)) + .08; ZL, BR = (1.55, 1.3, .82), (.10, .06, .05)
box('plaster', x0, x1, y0, y1, z - 2, z + 2.7, ZL, 'ud', dens=.9); box('plaster', x0 - .02, x1 + .02, y0 - .02, y1 + .02, z - 2, z + .25, (.8, .68, .5), 'ud', dens=.5)
for x, w in ((196.5, .95), (198.1, .95), (202.2, .9)): box('metal', x, x + w, y0 - .05, y0 + .02, z + .02, z + 2.1, BR, 'b', dens=.7); box('metal', x + .08, x + w - .08, y0 - .07, y0 - .05, z + 2.14, z + 2.4, (.3, .35, .4), dens=.4)
for x in (196.8, 198.4): box('plaster', x, x + .34, y0 - .07, y0 - .05, z + 1.4, z + 1.65, (1.8, .75, .15), dens=1)
box('metal', 200.0, 201.4, y0 - .10, y0, z + .95, z + 2.0, (.12, .10, .09), dens=.6); box('plaster', 200.07, 201.33, y0 - .115, y0 - .10, z + 1.02, z + 1.93, (1.5, 1.6, 1.7), dens=1); [box('plaster', 200.12 + (k % 4) * .3, 200.36 + (k % 4) * .3, y0 - .125, y0 - .115, z + 1.1 + (k // 4) * .42, z + 1.43 + (k // 4) * .42, c, dens=1) for k, c in enumerate([(.3, .6, 1.2), (1.4, 1.2, .3), (.4, .9, .5), (1.6, 1.6, 1.5), (1.4, .5, .3), (.3, .8, 1.3), (1.6, 1.5, 1.4), (.5, .7, 1.2)])]
for y in (225.2, 229.0):        # okna od ulicy
    box('plaster', x0 - .06, x0, y - .08, y + 1.38, z + .92, z + 2.28, BW, 'r', dens=.7); q('glow', [(x0 - .07, y + 1.3, z + 1), (x0 - .07, y, z + 1), (x0 - .07, y, z + 2.2), (x0 - .07, y + 1.3, z + 2.2)], (-1, 0, 0), (1, .72, .4, .06), dens=0); box('plaster', x0 - .08, x0, y + .62, y + .68, z + 1, z + 2.2, BW, dens=.4)
ks = (x1 + 2.0, y0 - .7); tube('plaster', [(*ks, z - .5), (*ks, z + 2.72)], .17, ZL, 14, .8); box('metal', x0 - .7, x1 + 2.6, y0 - 1.3, y1 + .8, z + 2.62, z + 2.78, (.16, .06, .05), 'u', dens=.5)
e = [(x0 - .9, y0 - 1.5, z + 2.74), (x1 + 2.8, y0 - 1.5, z + 2.74), (x1 + 2.8, y1 + 1, z + 2.74), (x0 - .9, y1 + 1, z + 2.74)]; k0, k1 = (199.8, 227.0, z + 5.3), (200.8, 228.6, z + 5.3); RO = (2.0, .92, .78); mm = (200.3, 227.8, z + 5.35)
for k in range(4): polac(e[k], e[(k + 1) % 4], mm, mm, RO, .7)
box('brick', 199.2, 200.5, 228.2, 229.1, z + 3.8, z + 6.0, (1.1, .75, .7), dens=.7); box('plaster', 199.1, 200.6, 228.1, 229.2, z + 6.0, z + 6.1, (.8, .8, .8), dens=.4)
for x, y in ((x0 - .02, y0 - .04), (x0 - .04, y1)): tube('metal', [(x, y, z), (x, y, z + 2.4), (x - .5, y - .6, z + 2.7)], .05, (.14, .07, .05), 6, .4)
light((199.2, y0 - .9, z + 2.5), (0, .25, -1), .5, .2, (1, .82, .58), 70); light((202.6, y0 - .9, z + 2.5), (0, .25, -1), .5, .2, (1, .82, .58), 70); light((x0 - .7, 227.5, z + 2.5), (.2, 0, -1), .2, .6, (1, .82, .58), 45)
sign_ = None
# --- żywopłoty: niski żółtozielony, wysoki ciemny, bordowy krzew ---
ZOLT, CIEM, BORD = [(1.5, 1.25, .45), (1.25, 1.1, .42), (.9, .95, .4)], [(.75, 1.05, .5), (.62, .9, .45), (.9, 1.1, .55)], [(.55, .2, .22), (.45, .17, .2), (.7, .3, .28)]
def zywoplot(p, w, h, kol, n=30):
    for a, b in zip(p, p[1:]):
        d = math.dist(a, b); m = max(1, round(d / 2.4))
        for k in range(m):
            t0, t1 = k / m, (k + 1) / m; u, v = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for t in (t0, t1)]; zz = min(g1(*u), g1(*v)); hh = h * R.uniform(.92, 1.08)
            if not wolne_pl((u[0] + v[0]) / 2, (u[1] + v[1]) / 2, w / 2 + .2): continue
            with ramka(*u, zz, math.atan2(v[1] - u[1], v[0] - u[0])): L = math.dist(u, v); box('grass', -.1, L + .1, -w / 2 + .12, w / 2 - .12, -.5, hh - .11, tuple(c * .4 for c in kol[0]), 'd', dens=.4); listki(-.1, L + .1, -w / 2, w / 2, .05, hh, kol, 9999, .115)
kr = [rowno(RET, s, 6.1)[:2] for s in (21, 26, 31, 36)]; zywoplot([(204.6, 217.6), (199, 217.3), (195.2, 217.9)] + kr[1:], 1.6, .55, ZOLT); zywoplot([(206.5, 218.6), (213.5, 217.0)], 1.2, .95, CIEM); zywoplot([(208, 214.4), (214.5, 213.2)], 1.1, .95, CIEM)
zywoplot([(196.5, 206.6), (201, 206.4), (206.5, 206)], 1.5, 1.15, CIEM, 34); zywoplot([(195.4, 205.4), (195.0, 201.2), (192.3, 197.6)], 1.5, 1.1, CIEM, 34); zywoplot([(196.2, 207.4), (198, 207.2)], 1.5, 1.35, BORD, 44); zywoplot([(198, 203.6), (204, 203.2)], 1.8, .8, CIEM, 30)
for w_ in ((216, 218, 213.4, 214.6), (221, 236, 212.9, 214.3), (239, 244, 212.6, 214)): zywoplot([(w_[0], (w_[2] + w_[3]) / 2), (w_[1], (w_[2] + w_[3]) / 2)], 1.2, .5, ZOLT)
# --- parking: auta przodem do żywopłotu, wiata, zieleń ---
for k, x in enumerate((217.5, 220.4, 223.2, 226.1, 231.0)): farba([(x - 1.42, 205.3), (x - 1.34, 205.3), (x - 1.34, 200.6), (x - 1.42, 200.6)]); auto(x, 202.7, g1(x, 202.7) + .02, -math.pi / 2, [(.02, .02, .03), (.25, .28, .33), (.6, .6, .58), (.03, .06, .14), (.05, .05, .06)][k])
zz = g1(210, 199.5); [box('metal', a, a + .12, b, b + .12, zz - .4, zz + 2.2, (.2, .1, .07), dens=.4) for a in (206.6, 210, 213.3) for b in (197.4, 201.2)]; box('metal', 206.6, 213.4, 197.4, 197.5, zz, zz + 2.1, (.24, .13, .09), dens=.5); q('metal', [(206.2, 196.9, zz + 2.2), (213.9, 196.9, zz + 2.2), (213.9, 201.9, zz + 2.5), (206.2, 201.9, zz + 2.5)], (0, 0, 1), (.5, .07, .05), dens=.6); box('metal', 206.2, 213.9, 201.8, 201.95, zz + 2.32, zz + 2.52, (.42, .06, .05), dens=.4)
def tuja(x, y, h):
    zz = g1(x, y); pr = [(.0, .10), (.12, .125), (.4, .13), (.7, .10), (.9, .05), (1, .008)]; tube('grass', [(x, y, zz - .2 + h * a) for a, _ in pr], [h * b * .74 for _, b in pr], (.10, .16, .08), 9, .4)
    for _ in range(int(h * 58 + 30)): a, t = R.uniform(0, 6.28), R.uniform(0, 1) ** 1.25 * .95; r = np.interp(t, [k[0] for k in pr], [k[1] for k in pr]) * h; c, s = math.cos(a), math.sin(a); g_ = R.uniform(.7, 1.3); kepa((x + c * r * .72, y + s * r * .72, zz + h * t - .1), .13 + .020 * h, (c, s, .2), (.075 * g_, .125 * g_, .04 * g_), 2, (c * .95, s * .95, .3), (c * .35, s * .35, 1))
tuja(214.8, 199.0, 8.5); tuja(227.5, 199.6, 4.6); tuja(229, 199.8, 5.2)
# --- plac zabaw: piasek, niski płotek, czerwona rama z natryskiem, zjeżdżalnia ---
def plotek(p, h=.75, c=(.16, .09, .07)):
    for a, b in zip(p, p[1:]):
        n = max(1, round(math.dist(a, b) / 2)); P_ = [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n + 1)]; P_ = [(*k, g1(*k)) for k in P_]
        for k, (u, v) in enumerate(zip(P_, P_[1:])):
            with czesc('plot', u, v, h):
                for t in (h * .5, h): tube('metal', [(u[0], u[1], u[2] + t), (v[0], v[1], v[2] + t)], .028, c, 5, .3)
                for w in ((u, v) if k == n - 1 else (u,)): tube('metal', [(w[0], w[1], w[2] - .2), (w[0], w[1], w[2] + h + .05)], .035, c, 5, .3)
plotek([(214, 216), (243, 215.6), (243, 230.5), (212, 231), (211, 219.5)])
zz = g1(235, 220); POM = (.95, .13, .03); [tube('metal', [(235 + s * 1.3, 220, zz - .2), (235 + s * 1.3, 220, zz + 2.0), (235 + s * 1.0, 220, zz + 2.4), (235, 220, zz + 2.5)], .09, POM, 9, .5) for s in (-1, 1)]
zz = g1(218, 224); [tube('metal', [(a, b, zz - .2), (a, b, zz + 2.6)], .05, (.05, .2, .6), 6, .4) for a in (217, 218.2) for b in (223.4, 224.6)]; box('metal', 217, 218.2, 223.4, 224.6, zz + 1.2, zz + 1.28, (.6, .5, .3), dens=.5); polac((216.8, 223.2, zz + 2.6), (218.4, 223.2, zz + 2.6), (218.4, 224, zz + 3.2), (216.8, 224, zz + 3.2), (.03, .16, .6, 1)); polac((218.4, 224.8, zz + 2.6), (216.8, 224.8, zz + 2.6), (216.8, 224, zz + 3.2), (218.4, 224, zz + 3.2), (.03, .16, .6, 1))
q('metal', [(218.2, 223.7, zz + 1.25), (221, 223.7, zz + .2), (221, 224.3, zz + .2), (218.2, 224.3, zz + 1.25)], (.4, 0, 1), (.8, .08, .04), dens=.6)
drzewo(209, 219.6, g1(209, 219.6), 15, 46); drzewo(214.5, 233.5, g1(214.5, 233.5), 10, 28); swierk(193.6, 246, g1(193.6, 246), 13)
# --- lampy z kulą nad wjazdem i promenadą placu ---
for x, y, k in ((214.6, 211.6, -1.2), (229.5, 210.4, -1.57), (215.0, 204.2, 1.4), (239, 211, -1.57), (207.5, 217.4, .4)): lampa_b(x, y, g1(x, y), k, (1, .78, .46))
light((190, 197, g1(190, 197) + 7), (0, 0, -1), 1, 1, (.75, .82, 1), 260); light((184, 212, g1(184, 212) + 7), (0, 0, -1), 1, 1, (.75, .82, 1), 260)      # łuna z miasta między latarniami
# --- słupy, przewody, tablica, znaki ---
BET = (.8, .78, .72); DRE = (.55, .43, .33); SLUPY = []
def slup(x, y, h=8.6, ramie=None, dre=False, podpora=None):
    """słup energetyczny z izolatorami; ramie = kąt wysięgnika lampy, podpora = przesunięcie drugiej nogi"""
    zz = g1(x, y); c = DRE if dre else BET; tube('plaster', [(x, y, zz - .4), (x, y, zz + h)], [.15, .10], c, 7, .5)
    if podpora: tube('plaster', [(x + podpora[0], y + podpora[1], zz - .4), (x + podpora[0] * .06, y + podpora[1] * .06, zz + h - .4)], [.14, .10], c, 7, .5)
    if ramie is not None: cx, cy = math.cos(ramie), math.sin(ramie); tube('metal', [(x, y, zz + h - .6), (x + cx * .3, y + cy * .3, zz + h + .3), (x + cx * 1.6, y + cy * 1.6, zz + h + .5)], .035, (.4, .42, .44), 6, .3); box('metal', x + cx * 1.9 - .28, x + cx * 1.9 + .28, y + cy * 1.9 - .16, y + cy * 1.9 + .16, zz + h + .44, zz + h + .56, (.35, .36, .38), dens=.4); box('glow', x + cx * 1.9 - .2, x + cx * 1.9 + .2, y + cy * 1.9 - .1, y + cy * 1.9 + .1, zz + h + .41, zz + h + .44, (1, .72, .4, 1.3), 'ulrfb', dens=0); light((x + cx * 1.9, y + cy * 1.9, zz + h + .3), (0, 0, -1), .4, .2, (1, .76, .46), 900)
    SLUPY.append((x, y, zz + h)); return x, y, zz + h
def linie(a, b, n=4, sag=.55):
    d = math.atan2(b[1] - a[1], b[0] - a[0]); u = (-math.sin(d), math.cos(d))
    for k in range(n): o = (k - (n - 1) / 2) * .32; h = -.15 - .28 * (k % 2); kabel((a[0] + u[0] * o, a[1] + u[1] * o, a[2] + h), (b[0] + u[0] * o, b[1] + u[1] * o, b[2] + h), sag, .013, 9)
def skrzynka(x, y, z0, a):
    with ramka(x, y, z0, a):
        for t, r in ((0, .30), (-1.25, .24)): tube('metal', [(.2 * 1, r * math.cos(k * math.pi / 8), t + r * math.sin(k * math.pi / 8)) for k in range(17)], .05, (.02, .02, .022), 5, .4)
        box('plaster', .1, .32, -.45, -.2, .1, .55, (1.1, 1.1, 1.1), dens=.5); tube('plaster', [(.2, 0, .75), (.2, 0, .9), (.2, 0, 1.05)], [.09, .09, .05], (1.6, 1.6, 1.6), 8, .5)
A1 = slup(*rowno(RET, 4.5, 4.5)[:2], 9.2, 2.6, True, (1.9, -1.2)); B1 = slup(*rowno(RET, 13, 4.7)[:2], 8.4, 2.4); skrzynka(B1[0], B1[1], B1[2] - 1.6, 2.4)
C_ = [slup(*rowno(RET, s, o)[:2], 8.6, a) for s, o, a in ((38, 5.4, 3.1), (66, 4.7, 3.1), (86, 4.7, None))]; D1 = slup(172.6, 183.3, 8.6, None, True) if wolne_pl(172.6, 183.3) else None
for a, b in [(A1, B1), (B1, C_[0]), (C_[0], C_[1]), (C_[1], C_[2])]: linie(a, b)
NI = [slup(x, y, 8.6, 0.1 if k % 2 else None, True) for k, (x, y) in enumerate(((187.4, 178), (185.6, 148), (183.4, 120))) if wolne_pl(x, y, .2)]
for a, b in zip([A1] + NI, NI): linie(a, b)
BR_ = [slup(*rog(idx(s), 1 * (HW[idx(s)] + CH[idx(s)] + .4))[:2], 8.6, None, True) for s in (522, 488, 452)]
for a, b in zip([A1] + BR_, BR_): linie(a, b, 5)
for b in ((198, 193, 6.0), (195.6, 226, 3.4), (204, 187, 6)): kabel((A1[0], A1[1], A1[2] - .4), (b[0], b[1], g1(b[0], b[1]) + b[2]), .5, .014, 9)
def tablica(x, y, a):
    """czarna tablica z planem miasta"""
    with ramka(x, y, g1(x, y), a):
        for s in (-1, 1): tube('metal', [(0, s * .95, -.2), (0, s * .95, .25), (0, s * .95, .3), (0, s * .95, 2.5), (0, s * .95, 2.62)], [.075, .06, .045, .045, .02], (.03, .03, .035), 8, .5)
        box('metal', -.05, .05, -.92, .92, .95, 2.35, (.03, .03, .035), dens=.6)
        n = 10; p = [(-.9 + 1.8 * k / n, 2.35 + .22 + .16 * math.sin(math.pi * k / n)) for k in range(n + 1)]; [q('metal', [(s * .05, u[0], 2.35), (s * .05, v[0], 2.35), (s * .05, *v), (s * .05, *u)], (s, 0, 0), (.03, .03, .035), dens=.6) for s in (-1, 1) for u, v in zip(p, p[1:])]
        for s in (-1, 1):
            pl_ = lambda a0, a1, b0, b1, c, k=0: box('plaster', *sorted((s * .055, s * (.058 + k * .002))), a0, a1, b0, b1, c, 'ud' if True else '', dens=1.2)
            pl_(-.86, .86, 1.0, 2.32, (1.75, 1.75, 1.7)); pl_(-.86, .3, 2.2, 2.3, (.2, .75, 1.6), 1); pl_(-.86, .86, 1.52, 2.17, (.35, .55, .3), 1); pl_(-.86, .86, 1.98, 2.17, (.35, .7, 1.1), 2); pl_(.05, .82, 1.05, 1.46, (1.7, 1.35, .15), 1); pl_(.15, .72, 1.12, 1.38, (.9, 1.2, 1.5), 2)
            for _ in range(46): u, v = R.uniform(-.8, .75), R.uniform(1.55, 1.92); pl_(u, u + R.uniform(.04, .09), v, v + R.uniform(.025, .05), R.choice([(1.5, .45, .3), (1.6, 1.5, 1.4), (1.3, .35, .25), (.3, .5, .25)]), 3)
            for k in range(6): pl_(-.8, -.8 + R.uniform(.5, .78), 1.42 - k * .065, 1.44 - k * .065, (.5, .5, .5), 1)
            pl_(-.06, .06, 2.56, 2.68, (.2, .6, 1.5), 1)
        napis3d('Miasto i Gmina Serock', .06, 2.44, .165, (1.7, 1.7, 1.65))
    light((x + math.cos(a) * .8, y + math.sin(a) * .8, g1(x, y) + 2.9), (-math.cos(a) * .7, -math.sin(a) * .7, -1), .8, .1, (1, .9, .75), 28)
def napis3d(t, x, z_, h, col, dwa=True, sw=None):
    """płaski napis z krzywych, w układzie lokalnym: na płaszczyźnie x, wzdłuż y"""
    c_ = bpy.data.curves.new('n', 'FONT'); c_.body = t; c_.size = h; c_.align_x = 'CENTER'; c_.align_y = 'CENTER'; c_.resolution_u = 1; o_ = bpy.data.objects.new('n', c_); bpy.context.scene.collection.objects.link(o_); m_ = bpy.data.meshes.new_from_object(o_.evaluated_get(bpy.context.evaluated_depsgraph_get())); m_.calc_loop_triangles()
    for s in ((-1, 1) if dwa else (1,)):
        for tr_ in m_.loop_triangles: p = [m_.vertices[k].co for k in tr_.vertices]; q('glow' if sw else 'plaster', [(s * x, s * p[k].x, z_ + p[k].y) for k in (0, 1, 2, 2)], (s, 0, 0), (*col, sw) if sw else col, dens=0 if sw else 9)
    bpy.data.objects.remove(o_)
x, y, a = rowno(RET, 9.2, 5.3); tablica(x, y, a + math.pi / 2)
def znak(x, y, a, rodz, h=2.5):
    """znak drogowy przodem w kierunku a"""
    with ramka(x, y, g1(x, y), a), czesc('znak', (0, -.12, 0), (0, .12, 0), h + .3):
        tube('metal', [(-.04, 0, -.2), (-.04, 0, h + .3)], .03, (.55, .56, .58), 7, .4); N_ = (1.7, 1.7, 1.65); pl_ = lambda p, c, k=0: q('plaster', [(.012 + .004 * k, *u) for u in p], (1, 0, 0), c, dens=2)
        if rodz in 'PA':
            box('metal', -.012, .01, -.31, .31, h - .31, h + .31, (.5, .5, .52), dens=.5); pl_([(-.3, h - .3), (.3, h - .3), (.3, h + .3), (-.3, h + .3)], (.05, .28, 1.0)); r_ = lambda a0, a1, b0, b1: pl_([(a0, h + b0), (a1, h + b0), (a1, h + b1), (a0, h + b1)], N_, 1)
            if rodz == 'P': r_(-.13, -.05, -.2, .2); r_(-.05, .1, .13, .2); r_(-.05, .1, -.03, .04); r_(.06, .13, .0, .17)
            else: r_(-.05, .05, -.22, .05); pl_([(-.17, h + .03), (.17, h + .03), (0, h + .24), (0, h + .24)], N_, 1)
        if rodz == 'T': pl_([(0, h - .32), (.37, h + .3), (-.37, h + .3), (-.37, h + .3)], (1.5, .1, .06)); pl_([(0, h - .2), (.26, h + .23), (-.26, h + .23), (-.26, h + .23)], (1.7, 1.6, 1.2), 1); box('metal', -.012, .008, -.3, .3, h + .2, h + .3, (.5, .5, .52), dens=.4)
        if rodz == 'Z':
            for k in range(12): t0, t1 = k * math.pi / 6, (k + 1) * math.pi / 6; pl_([(0, h), (.3 * math.cos(t0), h + .3 * math.sin(t0)), (.3 * math.cos(t1), h + .3 * math.sin(t1)), (0, h)], (1.5, .1, .06)); pl_([(0, h), (.23 * math.cos(t0), h + .23 * math.sin(t0)), (.23 * math.cos(t1), h + .23 * math.sin(t1)), (0, h)], (.05, .28, 1.0), 1)
            pl_([(-.19, h + .14), (-.14, h + .19), (.19, h - .14), (.14, h - .19)], (1.5, .1, .06), 2)
znak(196.9, 209.0 - 1.4, math.pi, 'P'); znak(194.6, 216.0, -1.9, 'A'); x, y, a = rowno(RET, 34, 4.8); znak(x, y, a - math.pi, 'P'); x, y, a = rowno(RET, 30, -4.9); znak(x, y, a - math.pi, 'Z'); znak(186.9, 187.0, math.pi / 2 * .9, 'T') if wolne_pl(186.9, 187) else None
# --- zachodnia strona Retmańskiej: zielone słupki z siatką, zarośla; słupki przy chodniku ---
p = [rowno(RET, s, -5.6)[:2] for s in np.arange(8, 58, 2.6)]
for a, b in zip(p, p[1:]):
    if not wolne_pl(*a, .3) or not wolne_pl(*b, .3): continue
    za, zb = g1(*a), g1(*b); _c = czesc('plot', (*a, za), (*b, zb), 1.65, w=.09); _c.__enter__(); tube('metal', [(*a, za - .3), (*a, za + 1.65)], .045, (.02, .16, .10), 6, .4)
    for t in (.1, .85, 1.5): tube('metal', [(*a, za + t), (*b, zb + t)], .012, (.05, .2, .13), 3, .2)
    for k in range(13): t = k / 13; u = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, za + (zb - za) * t); v = (u[0] + (b[0] - a[0]) * .3, u[1] + (b[1] - a[1]) * .3); tube('metal', [(*u[:2], u[2] + .1), (*v, u[2] + 1.5)], .006, (.1, .28, .2), 3, .1); tube('metal', [(*v, u[2] + .1), (*u[:2], u[2] + 1.5)], .006, (.1, .28, .2), 3, .1)
    _c.__exit__()
    if R.random() < .7: x, y = a[0] - R.uniform(.6, 2.2), a[1] + R.uniform(-1, 1); h = R.uniform(.7, 1.9); listki(x - .5, x + .5, y - .5, y + .5, g1(x, y), g1(x, y) + h, [(.7, .75, .35), (.95, .8, .4), (.5, .62, .3)], int(50 * h), .13)
for s in np.arange(1, 9, 1.7): x, y = 188.5 + s * .1, 197.2 - s * 1.5; slupek(x, y, g1(x, y)) if wolne_pl(x, y, .2) else None
for s, c in ((47, (.02, .02, .03)), (54, (.4, .42, .45)), (61, (.3, .02, .02)), (69, (.55, .55, .55))): x, y, a = rowno(RET, s, 2.0); auto(x, y, g1(x, y) + .02, a, c)
print('plaża: wjazd', len(Q), flush=True)
