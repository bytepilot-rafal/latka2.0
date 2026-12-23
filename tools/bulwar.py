"""Wjazd na bulwar: Wąska, zakręt Piaskowej z rabatami, bar i ogródek nad wodą (wykonywany przez serock.py). Wygląd odtworzony ze zdjęć ulicy."""
KRZ_Z, KRZ_G, KRZ_B, KRZ_O = [(1.55, 1.3, .38), (1.3, 1.15, .36), (1.0, 1.0, .34)], [(.55, .8, .32), (.42, .65, .28), (.7, .9, .36)], [(.85, .5, .3), (.7, .42, .28), (.6, .6, .3)], [(1.5, .7, .3), (1.25, .55, .28), (1.1, .8, .35)]
PLG = lambda *p: Polygon(p)
CZA, STAL, GRAF, RUD = (.035, .037, .042), (.42, .44, .46), (.085, .095, .115), (.62, .17, .075)
LP, LW = LineString(PIASK), LineString(WASKA)
czysto = lambda x, y, r=.1: not KOR.buffer(r).contains(Point(x, y)) and not NAW_.buffer(r).contains(Point(x, y)) and tr.WODA.distance(Point(x, y)) > .4
def krzak(x, y, r, h, kol, n=30):
    """niski, kulisty krzew z rabaty"""
    zz = g1(x, y); c = tuple(v * .38 for v in kol[1]); tube('grass', [(x, y, zz - .1), (x, y, zz + h * .45), (x, y, zz + h * .85)], [r * .62, r * .66, r * .2], c, 6, .4)
    for i_ in range(max(6, n // 4)):
        a, t = i_ * 2.4 + R.uniform(-.3, .3), (i_ + .5) / max(6, n // 4); u = math.sqrt(1 - (t * .97) ** 2); kepa((x + r * .78 * u * math.cos(a), y + r * .78 * u * math.sin(a), zz + .08 + h * .8 * t), max(.17, r * .62) * R.uniform(.85, 1.15), (u * math.cos(a), u * math.sin(a), t + .3), tuple(v * .125 for v in R.choice(kol)), 1)
def rabata(pol, kol, d=1.05, r=(.36, .5), h=(.38, .6)):
    """krzewy w rzędach na korze; kol(x, y) wybiera barwę albo None"""
    x0, y0, x1, y1 = pol.bounds; pol = pol.buffer(-.4); n = 0
    for i_, a in enumerate(np.arange(x0, x1, d * .95)):
        for b in np.arange(y0 + (i_ % 2) * d / 2, y1, d):
            x, y = a + R.uniform(-.1, .1), b + R.uniform(-.1, .1)
            if not pol.contains(Point(x, y)) or not czysto(x, y, .35): continue
            k = kol(x, y)
            if k: krzak(x, y, R.uniform(*r), R.uniform(*h), k); n += 1
    return n
def wzdluz(p, krok):
    """punkty co krok wzdłuż łamanej"""
    l = LineString(p); n = max(1, round(l.length / krok)); return [l.interpolate(l.length * k / n).coords[0] for k in range(n + 1)]
def odcinki(p, krok): w = wzdluz(p, krok); return [(a, b) for a, b in zip(w, w[1:]) if math.dist(a, b) > .3]
def ogrodzenie(p, rodz, h=1.7, mur=.35, krok=2.4, col=None, brama=()):
    """ogrodzenia ze zdjęć: deski, sztachety, żaluzja z blachy, pręty"""
    for n, (a, b) in enumerate(odcinki(p, krok)):
        if not czysto((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, .1): continue
        L = math.dist(a, b); zz = min(g1(*a), g1(*b)); zz = zz + abs(g1(*a) - g1(*b)) * .5; m = 0 if n in brama else mur
        with ramka(*a, zz, math.atan2(b[1] - a[1], b[0] - a[0])):
            if m: box('plaster', 0, L, -.11, .11, -1, m, (.95, .92, .86), 'd', dens=.6)
            with czesc('plot', (0, 0, m), (L, 0, m), h - m):
                if rodz == 'deski':
                    box('deck', -.06, .06, -.06, .06, -.3, h, tuple(1.1 * v for v in col), 'd', dens=.4)
                    for t in (m + .3, h - .35): box('deck', 0, L, .02, .06, t, t + .09, col, 'lr', dens=.4)
                    k_ = int(L / .155)
                    for k in range(k_):
                        u = (k + .5) * L / k_; hh = h + R.uniform(-.015, .015); c = tuple(v * R.uniform(.8, 1.2) for v in col); box('deck', u - .066, u + .066, -.012, .014, m + .06, hh - .06, c, 'lrud', dens=.55)
                        for s in (-1, 1): q('deck', [(u - .066, s * .013, hh - .06), (u + .066, s * .013, hh - .06), (u + .04, s * .013, hh), (u - .04, s * .013, hh)], (0, s, 0), c, dens=.4)
                elif rodz == 'zaluzja':
                    box('metal', -.05, .05, -.05, .05, -.3, h + .06, col, 'd', dens=.5); ns_ = int((h - m) / .135)
                    for k in range(ns_): t = m + .05 + k * .135; box('metal', .05, L - .05, -.015, .015, t, t + .112, col, 'lrd', dens=.5)
                else:
                    g_ = rodz == 'sztachety'; box('metal', -.05, .05, -.05, .05, -.3, h + .1, col, 'd', dens=.4); box('metal', -.075, .075, -.075, .075, h + .1, h + .14, col, dens=.3); s_ = .115 if g_ else .125; w = .03 if g_ else .012
                    for t in (m + .15, h - .25): box('metal', 0, L, .012, .045, t, t + .045, col, 'lr', dens=.4)
                    for k in range(1, int(L / s_)): u = k * s_; box('metal', u - w, u + w, -.012, .012, m + .06, h - .02, col, 'lrd' if g_ else 'd', dens=.2); q('metal', [(u - w, 0, h - .02), (u + w, 0, h - .02), (u, 0, h + .07), (u, 0, h + .07)], (0, 1, 0), col, dens=.2)
def pacholki(p, krok=2.5, lanc=True):
    """czarne słupki ze szczeliną, spięte cienkim łańcuchem"""
    w = [k for k in wzdluz(p, krok) if czysto(*k, .05)]
    for (x, y), n_ in zip(w, w[1:] + [None]):
        zz = g1(x, y); a = R.uniform(-.2, .2)
        with czesc('slupek', (x, y, zz), h=.8):
          with ramka(x, y, zz, a): [box('metal', s * .05 - .014, s * .05 + .014, -.04, .04, -.1, .72, CZA, 'd', dens=.5) for s in (-1, 1)]; box('metal', -.066, .066, -.045, .045, .72, .8, CZA, dens=.5); box('metal', -.04, .04, -.03, .03, .1, .5, CZA, 'ud', dens=.3)
          if lanc and n_ and math.dist((x, y), n_) < krok * 1.5: kabel((x, y, zz + .62), (*n_, g1(*n_) + .62), .16, .009, 7)
def krawnik(p, krok=1.2, w=.13, h=.12):
    for a, b in odcinki(p, krok):
        if not czysto((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, -.05) and KOR.contains(Point((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)): continue
        L = math.dist(a, b); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); n_ = (-d[1], d[0]); za, zb = g1(*a), g1(*b); G = tuple(v * R.uniform(.92, 1.05) for v in (.88, .87, .83)); e = lambda p_, o, z_: (p_[0] + n_[0] * o, p_[1] + n_[1] * o, z_)
        for o, s in ((0, -1), (w, 1)): q('plaster', [e(a, o, za - .1), e(b, o, zb - .1), e(b, o, zb + h), e(a, o, za + h)], (s * n_[0], s * n_[1], 0), G, dens=.6)
        q('plaster', [e(a, 0, za + h), e(b, 0, zb + h), e(b, w, zb + h), e(a, w, za + h)], (0, 0, 1), G, dens=.6)
rown = lambda l, o: list(l.offset_curve(o).coords)      # o > 0: w lewo od kierunku
def latarka(x, y, a, h=6.2, moc=430):
    """zwykła ocynkowana latarnia z płaską oprawą"""
    zz = g1(x, y); c, s = math.cos(a), math.sin(a); tube('metal', [(x, y, zz - .2), (x, y, zz + 1.2), (x, y, zz + 1.25), (x, y, zz + h)], [.085, .085, .06, .045], STAL, 8, .4); tube('metal', [(x, y, zz + h - .03), (x + c * .7, y + s * .7, zz + h + .05)], .03, STAL, 6, .3)
    with ramka(x + c * .7, y + s * .7, zz + h, a): box('metal', 0, .6, -.13, .13, .02, .1, (.5, .52, .54), dens=.4); box('glow', .08, .54, -.1, .1, -.005, .02, (1, .78, .5, 1.3), 'u', dens=0); light((.3, 0, -.05), (0, 0, -1), .4, .2, (1, .78, .5), moc)
# --- krawężniki ---
wl = 2.72; W_L = rown(LW, wl); L_L, L_P = rown(LP, wl), rown(LP, -wl); ciecie = NAW_.buffer(-.12)
def kr(l, dziury=()):
    g_ = LineString(l).difference(ciecie).difference(KOR); g_ = g_.difference(unary_union(dziury)) if dziury else g_
    for c in getattr(g_, 'geoms', [g_]):
        if c.length > .6: krawnik(list(c.coords))
kr(W_L); kr(rown(LW, -wl)); kr(L_L); kr(L_P, [LACZ_.buffer(.3)])
for x, y in ((269.5, 101), (267, 95.6), (286.8, 152), (278, 117.4)): wlaz(x, y)
# --- rabata między jezdnią a bulwarem ---
KLB = [(270.9, 101.2), (274.6, 108), (280.6, 113.6), (273.2, 95.6), (288.2, 101)]; OSP = LineString(P[idx(S[-1]) - 420:])
def kolor(x, y):
    dj, dp = LP.distance(Point(x, y)) - 2.7, OS.distance(Point(x, y)) - 2.4
    if any(math.dist((x, y), k) < .75 for k in KLB + [(285.0, 113.6), (286.6, 123.2), (287.6, 120.6)]) or R.random() < .05: return None
    return KRZ_Z if dj < 4.2 and y < 118 else KRZ_G if dj < 8 and y < 116 else KRZ_B if dp < 3 else KRZ_Z if y < 121 else KRZ_G
n = rabata(RAB_, kolor)
for k, (x, y) in enumerate(KLB):
    zz = g1(x, y); klon(x, y, zz, 1.45 + .1 * (k % 3), 2.2, None)
    for t in range(4): a = t * math.pi / 2 + .4; tube('metal', [(x + .34 * math.cos(a), y + .34 * math.sin(a), zz - .1), (x + .34 * math.cos(a), y + .34 * math.sin(a), zz + 1.3)], .013, CZA, 4, .2)
    for h in (.45, .85, 1.28): tube('metal', [(x + .34 * math.cos(t * math.pi / 6), y + .34 * math.sin(t * math.pi / 6), zz + h) for t in range(13)], .011, CZA, 4, .2)
pacholki(rown(LineString([k for k in L_P]), -.35)[1:]); print('krzewy rabaty', n, len(Q), flush=True)
# --- łącznik z pasów czerwonej i szarej kostki: słupki przy jezdni; żółty krzew i drogowskaz przy bulwarze ---
for x, y in ((269.4, 96.9), (268.7, 92.6)): pacholki([(x, y), (x + .02, y + .5)], 5, False)
rabata(PLG((270, 91.6), (281, 87.6), (281.5, 85.4), (276, 86.4), (270, 90)), lambda x, y: KRZ_Z if x < 275 else KRZ_O); znak(270.6, 97.9, math.pi, 'A')
# --- siłownia w bluszczu: ściany z bordowych donic betonowych ---
def donice(p, h=2.15):
    for a, b in odcinki(p, 3.2):
        L = math.dist(a, b); zz = min(g1(*a), g1(*b))
        with ramka(*a, zz, math.atan2(b[1] - a[1], b[0] - a[0])):
            box('plaster', 0, L, -.12, .12, -.4, h - .06, (.16, .07, .07), 'd', dens=.4)
            for w in range(int(h / .27)):
                for k in range(int(L / .62) + 1):
                    u = k * .62 + (w % 2) * .31 - .15
                    if u + .5 <= L + .3 and (R.random() < .55 or w < 1): c = tuple(v * R.uniform(.75, 1.2) for v in (.62, .26, .24)); [q('plaster', [(max(u, 0), s * .2, w * .27), (u + .5, s * .2, w * .27), (u + .54, s * .28, w * .27 + .25), (max(u - .04, 0), s * .28, w * .27 + .25)], (0, s, -.2), c, dens=.5) for s in (-1, 1)]
            LI = [(.42, .72, .26), (.32, .56, .22), (.6, .85, .32), (.75, .6, .28)]; k_ = int(L * 75)
            for _ in range(k_):
                u = R.uniform(-.1, L + .1); t = max(R.random(), R.random() * .9) if math.sin(u * 2.1 + a[0]) > -.2 else R.uniform(.72, 1.05); s = R.choice((-1, 1)); y_ = s * R.uniform(.28, .4) if t < .97 else R.uniform(-.3, .3); r_ = R.uniform(.09, .16); w = R.uniform(0, 6.28); c = tuple(v * R.uniform(.7, 1.2) for v in R.choice(LI)); e, f = (math.cos(w) * r_, math.sin(w) * r_), (-math.sin(w) * r_ * .8, math.cos(w) * r_ * .8); hz = t * h
                if t < .97: q('grass', [(u + e[0], y_, hz + e[1]), (u + f[0], y_ + s * .05, hz + f[1]), (u - e[0], y_, hz - e[1]), (u - f[0], y_ + s * .05, hz - f[1])], (R.uniform(-.4, .4), s, R.uniform(0, .6)), c, dens=.4)
                else: q('grass', [(u + e[0], y_ + e[1], h + .05), (u + f[0], y_ + f[1], h + .1), (u - e[0], y_ - e[1], h + .05), (u - f[0], y_ - f[1], h + .1)], (0, 0, 1), c, dens=.4)
donice([(267.4, 87.6), (267.2, 80.6), (273.6, 78.6)]); donice([(273.6, 78.6), (275.6, 85.0), (269.6, 88.8), (269.0, 88.9)])
zz = g1(268.2, 88.3); a = math.atan2(1.3, 1.6)
with ramka(267.4, 87.7, zz, a):
    for u in (0, 1.0, 1.95): tube('metal', [(u, 0, -.1), (u, 0, 2.0)], .035, STAL, 6, .4)
    for t in (.15, 1.0, 1.95): tube('metal', [(1.0, 0, t), (1.95, 0, t)], .02, STAL, 5, .3)
    for k in range(1, 12): tube('metal', [(1.0 + k * .08, 0, .15), (1.0 + k * .08, 0, 1.95)], .005, STAL, 3, .1)
    box('metal', 1.12, 1.82, -.03, -.015, 1.35, 1.7, (.75, .06, .04), dens=.6); box('metal', 1.12, 1.82, .015, .03, 1.35, 1.7, (.75, .06, .04), dens=.6)
for x, y in ((270.2, 84.6), (271.8, 81.6)):       # przyrządy
    zz = g1(x, y); NB = (.03, .16, .6); tube('metal', [(x, y, zz - .1), (x, y, zz + 1.7)], .07, NB, 8, .4); tube('metal', [(x - .5, y, zz + 1.5), (x + .5, y, zz + 1.5)], .03, NB, 6, .3); tube('metal', [(x, y, zz + .35), (x + .7, y + .2, zz + .4)], .04, NB, 6, .3); box('metal', x + .5, x + .85, y + .05, y + .35, zz + .4, zz + .45, (.05, .05, .05), dens=.3)
lampa_b(276.8, 87.2, g1(276.8, 87.2), 2.7, (1, .78, .5))
# żółte krzewy między drogą gruntową a szpalerem klonów
rabata(ZWI_.buffer(4.6, cap_style='flat').difference(ZWI_.buffer(2.9)).intersection(sbox(262, 50, 290, 80)), lambda x, y: KRZ_Z, .95)
# --- narożnik Wąskiej: płot z czerwonobrązowych desek, lustro, zakaz wjazdu, świerki po drugiej stronie ---
ogrodzenie([(222, 105.6), (243, 102.2), (259, 99.4), (263.4, 99.6), (266.4, 106.2), (267.4, 109.6)], 'deski', 1.75, .3, col=(1.55, .5, .28), brama=(3, 4))
for p in wzdluz([(224, 104.4), (258, 98.6)], 1.7): krzak(p[0], p[1], .38, .5, KRZ_G)
rabata(PLG((263.9, 98.6), (264.9, 99.2), (268, 106), (269.2, 110.4), (268.2, 110.6), (267, 106.2)).buffer(.35), lambda x, y: KRZ_Z, .8)
x, y = 263.6, 98.4; zz = g1(x, y); tube('metal', [(x, y, zz - .2), (x, y, zz + 3)], .035, STAL, 7, .4)
with ramka(x, y, zz + 2.6, -.5): tube('metal', [(.05, 0, 0), (.09, 0, 0), (.13, 0, 0)], [.42, .42, .3], (.75, .78, .8), 16, .5)
def zakazwj(x, y, a, h=2.4):
    with ramka(x, y, g1(x, y), a):
        tube('metal', [(-.04, 0, -.2), (-.04, 0, h + .3)], .03, STAL, 7, .4); tube('metal', [(-.02, 0, h), (-.005, 0, h), (.012, 0, h)], [.005, .31, .31], (.5, .5, .52), 16, .4)
        for k in range(16): t0, t1 = k * math.pi / 8, (k + 1) * math.pi / 8; q('plaster', [(.014, 0, h), (.014, .3 * math.cos(t0), h + .3 * math.sin(t0)), (.014, .3 * math.cos(t1), h + .3 * math.sin(t1)), (.014, 0, h)], (1, 0, 0), (1.5, .08, .05), dens=2)
        q('plaster', [(.018, -.23, h - .055), (.018, .23, h - .055), (.018, .23, h + .055), (.018, -.23, h + .055)], (1, 0, 0), (1.7, 1.7, 1.65), dens=2)
zakazwj(264.6, 99.0, .9); zakazwj(281.7, 154.8, math.pi)
for x, y, h in ((218, 97.4, 11), (227, 95.4, 13), (241, 91.2, 12), (249, 90.6, 14), (256.6, 87.6, 12)): swierk(x, y, g1(x, y), h) if not any(b.distance(Point(x, y)) < 2 for b in BUD) else None
ogrodzenie([(216, 98.6), (238, 93.6), (257.5, 88.6)], 'prety', 1.3, 0, col=(.09, .06, .05))
for _ in range(60):
    t = R.random(); x, y = 212 + 48 * t, 99.4 - 8.6 * t + R.uniform(-1.4, .9); h = R.uniform(.25, .7)
    if czysto(x, y, .5): listki(x - .5, x + .5, y - .4, y + .4, g1(x, y), g1(x, y) + h, [(.7, .85, .35), (.95, .9, .45), (.5, .7, .3)], 22, .14)
latarka(257, 91.2, 1.6); latarka(232.5, 95.8, 1.4); latarka(208, 100.4, 1.4); latarka(268.9, 109.0, -.6); latarka(281.6, 124.4, -.4); latarka(282.5, 142.6, 0); latarka(279.6, 156.9, 1.5)
# --- numer 7: brązowa brama, ogród; dalej miejsca postojowe z ażurowych płyt ---
BRA = (.13, .065, .045); ogrodzenie([(267.6, 110.4), (266.2, 115.4), (262.6, 120.8)], 'prety', 1.75, .4, col=BRA, brama=(0, 1))
with ramka(267.7, 110.6, g1(267.7, 110.6), .3): box('metal', 0, .02, -.24, .24, 1.2, 1.58, (.02, .07, .5), dens=.8); napis3d('7', .032, 1.36, .26, (1.7, 1.7, 1.7), False); napis3d('ul. NISKA', .032, 1.53, .06, (1.7, 1.7, 1.7), False)
for x, y, h in ((262.5, 114, 7), (264, 117.4, 6)): swierk(x, y, g1(x, y), h) if not any(b.distance(Point(x, y)) < 1.4 for b in BUD) else None
ogrodzenie([(262.6, 121.2), (270, 121.6), (277.4, 121.4)], 'zaluzja', 1.75, .55, 2.5, GRAF)
for x, y, a, c in ((270.4, 117.7, 1.25, (.03, .05, .12)), (274.6, 119.0, 1.25, (.5, .5, .5))): auto(x, y, g1(x, y) + .02, a, c)
# --- stare topole i brzozy, wierzby nad wodą ---
def topola(x, y, h, pochyl=(0, 0)):
    zz = g1(x, y); c = (.34, .27, .2); sx, sy = pochyl; tube('metal', [(x, y, zz - .4), (x + sx * .2, y + sy * .2, zz + .5), (x + sx * .6, y + sy * .6, zz + h * .22), (x + sx, y + sy, zz + h * .42)], [.62, .42, .36, .24], c, 11, .7)
    for k in range(9): a = k * .7; r = .40; tube('metal', [(x + r * math.cos(a) * 1.25, y + r * math.sin(a) * 1.25, zz), (x + sx * .6 + r * .9 * math.cos(a + .2), y + sy * .6 + r * .9 * math.sin(a + .2), zz + h * .22)], .055, tuple(v * R.uniform(.6, 1.1) for v in c), 4, .3)      # bruzdy kory
    drzewo(x + sx * .8, y + sy * .8, zz + h * .27, h * .8, 48)
topola(285.0, 113.6, 15); topola(279.6, 122.2, 15, (-.9, -1.4)); topola(293.6, 131.6, 13, (-1.2, .8)); topola(297.2, 122.4, 11, (.5, .8))
def brzoza(x, y, h):
    zz = g1(x, y); s = R.uniform(-.5, .5), R.uniform(-.5, .5); f = lambda t: (x + s[0] * t * t, y + s[1] * t * t, zz + h * t); tube('plaster', [f(t) for t in (-.03, .05, .25, .5, .75)], [.17, .13, .11, .08, .04], (1.25, 1.22, 1.12), 8, .7)
    for _ in range(26): t = R.uniform(.02, .55); a = R.uniform(0, 6.28); r = .128 - .1 * t; p = f(t); w = R.uniform(.25, .6); tube('metal', [(p[0] + r * math.cos(a + u), p[1] + r * math.sin(a + u), p[2]) for u in (-w, 0, w)], R.uniform(.012, .03), (.05, .045, .04), 4, .2)
    for k in range(34):
        t = R.uniform(.38, .98); p = f(min(t, .8)); a = k * 2.4; r = h * R.uniform(.1, .2) * (1.25 - t); z_ = zz + h * t; [kepa((p[0] + r * f_ * math.cos(a), p[1] + r * f_ * math.sin(a), z_ - dz_), h * .062, (math.cos(a), math.sin(a), .2), R.choice([(.13, .19, .05), (.22, .20, .045), (.16, .20, .05)]), 1) for f_, dz_ in ((1.0, -.3), (1.5, .5), (1.58, 1.3))]; tube('metal', [p, (p[0] + r * math.cos(a), p[1] + r * math.sin(a), z_ + r * .5), (p[0] + r * 1.5 * math.cos(a), p[1] + r * 1.5 * math.sin(a), z_ - .4), (p[0] + r * 1.6 * math.cos(a), p[1] + r * 1.6 * math.sin(a), z_ - R.uniform(1.2, 2.4))], [.028, .016, .009, .004], (.24, .15, .12), 3, .15)
for x, y, h in ((286.6, 123.2, 9), (287.6, 120.6, 8), (294.6, 121.4, 9), (295.6, 118.6, 8), (292.6, 145.2, 10), (293.2, 147.2, 9)): brzoza(x, y, h)
wierzba(293.4, 164.5, 12)
# --- plac z czerwonej kostki przy bulwarze: stoły, ławki, kosze, zimozielone krzewy przy barierce ---
def stolik(x, y, a):
    with ramka(x, y, g1(x, y), a): B_ = (1.0, .97, .9); box('plaster', -.22, .22, -.22, .22, -.1, .68, B_, 'd', dens=.5); box('plaster', -.45, .45, -.45, .45, .68, .76, B_, dens=.6); [box('plaster', *sorted((s * .72, s * 1.05)), -.2, .2, -.1, .44, B_, 'd', dens=.4) for s in (-1, 1)]
stolik(287.0, 108.6, .3); stolik(286.2, 105.6, .5); lawka(285.4, 99.4, g1(285.4, 99.4), .4 + math.pi); lawka(286.6, 102.6, g1(286.6, 102.6), .4 + math.pi)
for x, y in ((288.0, 106.3), (285.0, 97.4)): zz = g1(x, y); box('deck', x - .22, x + .22, y - .22, y + .22, zz, zz + .8, (1.3, .9, .6), 'd', dens=.5); box('metal', x - .25, x + .25, y - .25, y + .25, zz + .8, zz + .86, CZA, dens=.4)
for x, y in ((290.4, 118.4), (289.2, 119.3)):
    if czysto(x, y, .7): krzak(x, y, .8, 1.3, KRZ_G, 90)
# --- bar: podest, żaluzjowy płot, baner, białe namioty, kontener ---
ogrodzenie([(280.6, 126.0), (280.8, 128.2)], 'zaluzja', 1.95, 0, 2.2, GRAF); ogrodzenie([(281.0, 130.8), (281.1, 141.8)], 'zaluzja', 1.95, .5, 2.7, GRAF)
zz = g1(281, 129.5)
for y in (126.0, 130.8, 134.0): tube('metal', [(280.9, y, zz - .2), (280.9, y, zz + 3.5)], .055, GRAF, 7, .4)
with ramka(280.95, 129.9, zz + 2.25, 0):
    box('plaster', -.03, .03, -4.1, 4.1, 0, 1.25, (.16, .3, .62), dens=1.2)
    for _ in range(70): u, v = R.uniform(-4, 3.6), R.uniform(.05, 1.15); box('plaster', .031, .034, u, u + R.uniform(.2, .6), v, v + .025, R.choice([(.3, .5, .85), (.1, .2, .45), (.5, .7, .95)]), 'lud', dens=1)
    def owal(cy, cz_, ry, rz, c, x_):
        p = [(x_, cy + ry * math.cos(k * math.pi / 8), cz_ + rz * math.sin(k * math.pi / 8)) for k in range(16)]; [q('plaster', [p[k], p[k + 1], p[14 - k], p[15 - k]], (1, 0, 0), c, dens=1.6) for k in range(7)]
    owal(2.75, .62, 1.25, .56, (1.5, .95, .25), .036); owal(2.75, .62, 1.15, .5, (.5, .75, .2), .039); [owal(2.4 + k * .42, .62 + .08 * (-1) ** k, .3, .36, c, .042 + k * .002) for k, c in enumerate(((1.5, .75, .35), (1.65, 1.2, .7), (1.4, .55, .25)))]; owal(-3.35, .55, .62, .45, (1.2, .3, .12), .036); owal(-3.35, .55, .45, .3, (1.6, .7, .2), .039)
    napis3d('BAR', .05, .86, .62, (1.75, 1.35, .1), False); napis3d('„u Masełka"', .05, .36, .56, (1.7, .5, .1), False)
    for y in (-2.5, 0, 2.5): tube('metal', [(.0, y, 1.25), (.5, y, 1.6)], .015, CZA, 5, .2); box('glow', .42, .56, y - .12, y + .12, 1.56, 1.6, (1, .9, .72, 1.4), 'u', dens=0); light((.55, y, 1.55), (-.45, 0, -1), .3, .08, (1, .9, .72), 70)
def namiot(x0, x1, y0, y1, h=2.2, hk=3.1):
    """biały pawilon ogrodowy, podświetlony od środka"""
    zz = max(g1(x0, y0), g1(x1, y1)); ym = (y0 + y1) / 2; B_ = (1.5, 1.5, 1.46)
    for s, y in ((-1, y0), (1, y1)): polac((x0, y, zz + h), (x1, y, zz + h), (x1, ym, zz + hk), (x0, ym, zz + hk), (.85, .85, .83, 1), .7); [box('plaster', x0 + k * .5, x0 + k * .5 + .46, y - .012, y + .012, zz + h - .28, zz + h, B_, 'd', dens=.4) for k in range(int((x1 - x0) / .5))]
    for x, n_ in ((x0, -1), (x1, 1)): q('plaster', [(x, y0, zz + h), (x, y1, zz + h), (x, ym, zz + hk), (x, ym, zz + hk)], (n_, 0, 0), B_, dens=.6)
    for x in np.linspace(x0, x1, 4): [tube('metal', [(x, y, zz - .1), (x, y, zz + h)], .03, (.8, .8, .8), 6, .3) for y in (y0, y1)]
    q('plaster', [(x0, y1, zz), (x1, y1, zz), (x1, y1, zz + h), (x0, y1, zz + h)], (0, 1, 0), B_, dens=.5); light(((x0 + x1) / 2, ym, zz + h - .1), None, .5, .2, (1, .8, .5), 170)
    for x in np.arange(x0 + 1, x1 - .4, 2.2): stolik(float(x), ym, 0)
namiot(271, 280.2, 134.6, 139.4); lampion_y = [(280.7, y) for y in np.arange(134.4, 141.4, 1.4)]
for (x, y), n_ in zip(lampion_y, lampion_y[1:]): kabel((x, y, g1(x, y) + 2.35), (*n_, g1(*n_) + 2.35), .12, .008, 5); tube('glow', [(x, y, g1(x, y) + 2.27), (x, y, g1(x, y) + 2.2), (x, y, g1(x, y) + 2.16)], [.035, .04, .01], (1, .75, .4, 1.6), 6, 0)
light((280.4, 137.5, g1(280.4, 137.5) + 2.1), None, 1.2, .2, (1, .75, .42), 90); light((280.3, 128.5, zz + 2.1), (0, 0, -1), .5, .5, (1, .82, .55), 90)
auto(282.35, 147.2, g1(282.35, 147.2) + .02, math.pi / 2, (.09, .1, .12)) if not KOR.buffer(-.2).intersects(sbox(281.5, 145, 283.25, 149.5)) else None
for k, x in enumerate((281.7,)): zz = g1(x, 126.4); box('deck', x - .25, x + .2, 126.2, 126.65, zz + .42, zz + .46, (1.5, 1.05, .6), dens=.4); box('deck', x - .28, x - .24, 126.2, 126.65, zz + .46, zz + .95, (1.5, 1.05, .6), dens=.4); [tube('metal', [(a, b, zz), (a, b, zz + .43)], .015, (.05, .12, .11), 4, .2) for a in (x - .25, x + .2) for b in (126.2, 126.65)]
# --- ogródek nad wodą: płotek, parasole, stoły ---
OGR = [(299.4, 130.2), (305.0, 129.0), (305.9, 126.0), (303.6, 121.4), (299.6, 118.8), (298.0, 119.2)]; zg_ = g1(301, 125)
q('deck', [(298.4, 119.8, zg_ + .05), (303.2, 121.8, zg_ + .05), (304.6, 128.4, zg_ + .05), (299.4, 129.6, zg_ + .05)], (0, 0, 1), (1.1, 1, .9)); q('deck', [(304.6, 128.4, zg_ + .05), (299.4, 129.6, zg_ + .05), (299.4, 129.6, zg_ - 1), (304.6, 128.4, zg_ - 1)], (0, 1, 0), (.7, .6, .5)); q('deck', [(303.2, 121.8, zg_ + .05), (304.6, 128.4, zg_ + .05), (304.6, 128.4, zg_ - 1), (303.2, 121.8, zg_ - 1)], (1, 0, 0), (.7, .6, .5)); q('deck', [(298.4, 119.8, zg_ + .05), (303.2, 121.8, zg_ + .05), (303.2, 121.8, zg_ - 1), (298.4, 119.8, zg_ - 1)], (0, -1, 0), (.7, .6, .5)); q('deck', [(298.4, 119.8, zg_ + .05), (299.4, 129.6, zg_ + .05), (299.4, 129.6, zg_ - 1), (298.4, 119.8, zg_ - 1)], (-1, 0, 0), (.7, .6, .5))
for a, b in zip([(299.5, 129.5), (304.5, 128.3), (303.1, 121.9)], [(304.5, 128.3), (303.1, 121.9), (298.5, 119.9)]):
    L = math.dist(a, b)
    with ramka(*a, zg_ + .05, math.atan2(b[1] - a[1], b[0] - a[0])):
        for t in (.25, .75): box('deck', 0, L, .01, .05, t, t + .07, (.9, .45, .3), 'lr', dens=.4)
        for k in range(int(L / .15)): u = k * .15; h = .98 + .07 * math.sin(u * 2.6); c = tuple(v * R.uniform(.75, 1.2) for v in RUD); box('deck', u, u + .1, -.012, .012, .06, h, tuple(2 * v for v in c), 'dlr', dens=.35)
def parasol(x, y, c):
    zz = zg_ + .05; tube('metal', [(x, y, zz), (x, y, zz + 2.75)], .03, (.7, .7, .7), 6, .3); n_ = 8; r = 1.75; p = [(x + r * math.cos(k * math.pi / 4), y + r * math.sin(k * math.pi / 4)) for k in range(n_)]
    for k in range(n_): a, b = p[k], p[(k + 1) % n_]; m = math.pi / 4 * (k + .5); q('plaster', [(*a, zz + 2.2), (*b, zz + 2.2), (x, y, zz + 2.72), (x, y, zz + 2.72)], (math.cos(m) * .3, math.sin(m) * .3, 1), c, dens=.8); q('plaster', [(*a, zz + 2.2), (*b, zz + 2.2), (x, y, zz + 2.7), (x, y, zz + 2.7)], (0, 0, -1), c, dens=.6); q('plaster', [(*a, zz + 2.0), (*b, zz + 2.0), (*b, zz + 2.2), (*a, zz + 2.2)], (math.cos(m), math.sin(m), 0), tuple(v * 1.2 for v in c), dens=.8)
    light((x + .25, y, zz + 2.1), (0, 0, -1), .2, .2, (1, .76, .42), 45); box('deck', x - .55, x + .55, y - .4, y + .4, zz + .7, zz + .74, (1.3, .9, .6), dens=.6)
    for s in (-1, 1): box('metal', x - .03 + s * .4, x + .03 + s * .4, y - .3, y + .3, zz, zz + .7, CZA, 'ud', dens=.2); [box('deck', x + s * .3 - .2, x + s * .3 + .2, *sorted((y + t * .6, y + t * .95)), zz + .42, zz + .46, (.8, .5, .35), dens=.4) for t in (-1, 1)]; [box('deck', x + s * .3 - .2, x + s * .3 + .2, *sorted((y + t * .95, y + t * .99)), zz + .5, zz + .9, (.8, .5, .35), dens=.4) for t in (-1, 1)]
for x, y, c in ((300.6, 122.4, (1.2, .09, .1)), (302.2, 125.3, (.85, .05, .09)), (301.2, 127.9, (1.5, .2, .06))): parasol(x, y, c)
stolik(296.6, 128.2, .4); pacholki([(295.2, 129.6), (298.6, 130.2)], 1.7, False)
# --- nabrzeże: rzędy żółtych krzewów, łodzie na trawie i przy pomostach ---
def kolor2(x, y): return None if math.dist((x, y), (293.6, 131.6)) < 1.2 or math.dist((x, y), (294.6, 121.4)) < .7 or math.dist((x, y), (295.6, 118.6)) < .7 or int((x * .8 + y * .5) / 1.05) % 5 == 4 else KRZ_Z if OS.distance(Point(x, y)) < 5.6 else KRZ_G
rabata(PLG((291.5, 123), (296.4, 117), (297, 124), (296, 129), (290, 131.5), (288, 130)), kolor2, .95); rabata(PLG((288.9, 135.4), (290.6, 135.4), (290.6, 142.6), (288.9, 142.6)), lambda x, y: KRZ_Z, .8); rabata(PLG((288.9, 145.4), (290.4, 145.4), (290.4, 150.6), (288.9, 150.6)), lambda x, y: KRZ_Z, .8)
pacholki([(288.95, 135), (288.95, 152)], 2.6)
def lodka(x, y, a, c, dnem=False, L=4.2):
    """wiosłówka na brzegu; dnem = odwrócona, pod plandeką"""
    zz = g1(x, y)
    with ramka(x, y, zz + .02, a):
        ts = np.linspace(-1, 1, 9); w = [(.72 if t < 0 else .72) * math.sqrt(max(0, 1 - (max(t, -.35) if t > 0 else t * .75) ** 2)) + .02 for t in ts]
        for i_ in range(8):
            (t0, t1), (w0, w1) = ts[i_:i_ + 2] * L / 2, w[i_:i_ + 2]
            for s in (-1, 1):
                if dnem: q('metal', [(t0, s * w0, 0), (t1, s * w1, 0), (t1, s * w1 * .55, .42), (t0, s * w0 * .55, .42)], (0, s, .5), c, dens=.6); q('metal', [(t0, s * w0 * .55, .42), (t1, s * w1 * .55, .42), (t1, 0, .55), (t0, 0, .55)], (0, s * .2, 1), c, dens=.6)
                else:
                    for n_ in (1, -1): q('metal', [(t0, s * w0 * .6, 0), (t1, s * w1 * .6, .02), (t1, s * w1, .5), (t0, s * w0, .5)], (0, s * n_, -.3 * n_), c if n_ > 0 else tuple(v * .6 for v in c), dens=.5)
                    q('deck', [(t0, 0, .06), (t1, 0, .06), (t1, s * w1 * .6, .06), (t0, s * w0 * .6, .06)], (0, 0, 1), (.7, .65, .6), dens=.5)
        if not dnem: [box('deck', t, t + .22, -.6, .6, .3, .34, (.9, .8, .7), dens=.4) for t in (-1.1, .1, 1.0)]
lodka(293.0, 141.6, .25, (.12, .2, .16)); lodka(292.6, 155.2, .5, (.03, .22, .13), True); lodka(293.2, 157.8, .7, (.10, .13, .09), True); lodka(294.6, 150.4, .1, (.1, .3, .6))
pomost(295.5, 305.5, 136.9, 138.2, .42, .2); LODZIE.append((301.0, 140.4, .05, (.02, .14, .1))); LODZIE.append((300.4, 146.6, .1, (.5, .5, .52))); LODZIE.append((299.6, 151.6, .15, (.02, .08, .4)))
for x, y in ((282.6, 164.2), (289.6, 163.8)): zz = g1(x, y); ZK = (1.3, .8, .06); tube('metal', [(x, y - .22, zz - .1), (x, y - .22, zz + .5), (x, y + .22, zz + .5), (x, y + .22, zz - .1)], .04, ZK, 6, .5)
zz = g1(289.7, 161); tube('metal', [(289.7, 160.65, zz - .1), (289.7, 160.65, zz + .55), (289.7, 160.8, zz + .72), (289.7, 161.1, zz + .72), (289.7, 161.25, zz + .55), (289.7, 161.25, zz - .1)], .03, (.8, .06, .03), 6, .5)
# --- Piaskowa: garaż z zieloną falistą blachą, płot z prętów na murku, żywopłot, brązowe sztachety i ogród na rogu ---
c = prostokat(202, (268, 160)); zz = max(g1(*k) for k in c); W, D_ = math.dist(c[0], c[1]), math.dist(c[1], c[2])
with na_krawedzi(c[0], c[1], zz):
    sciana(W, 2.3, 'plaster', (.95, .95, .92)); szczyty(W, D_, 2.3, 'plaster', (.95, .95, .92)); ZF = (.2, .26, .1)
    n = int((W + .8) / .15)
    for k in range(n):
        u0, u1 = -.4 + (W + .8) * k / n, -.4 + (W + .8) * (k + 1) / n; h0, h1 = (.05, 0) if k % 2 else (0, .05); c_ = tuple(v * R.uniform(.85, 1.15) for v in ZF)
        for a, b, za, zb in ((SW - .5, SW + D_ / 2, 2.28, 2.95), (SW + D_ + .4, SW + D_ / 2, 2.28, 2.95)): q('metal', [(a, u0, za + h0), (a, u1, za + h1), (b, u1, zb + h1), (b, u0, zb + h0)], (-.2 if a < b else .2, .5 if k % 2 == 0 else -.5, 1), c_, dens=.4)
    for y in (0, W): q('plaster', [(SW, y, 2.3), (SW + D_, y, 2.3), (SW + D_ / 2, y, 2.95), (SW + D_ / 2, y, 2.95)], (0, 1 if y else -1, 0), (.95, .95, .92), dens=.4)
    tube('metal', [(SW - .56, -.4, 2.2), (SW - .56, W + .4, 2.24)], .06, (.36, .05, .05), 7, .4); tube('metal', [(SW - .56, .05, 2.2), (SW - .1, .05, 1.9), (SW - .1, .05, .1)], .045, (.36, .05, .05), 6, .4)
CZZ = (.02, .055, .045); ogrodzenie([(271.8, 157.0), (280.4, 156.2), (281.2, 154.4), (281.2, 142.2)], 'prety', 1.6, .3, col=CZZ)
zywoplot([(272.4, 156.0), (279.9, 155.2), (280.3, 153.8), (280.3, 142.8)], .8, 1.75, CIEM, 34); rabata(PLG((281.5, 149.6), (283.1, 149.6), (283.1, 155.4), (281.5, 156.6)).buffer(.2), lambda x, y: KRZ_Z if y > 152 else KRZ_O, .75)
ogrodzenie([(244, 164.6), (262, 163.8), (280.4, 162.3)], 'sztachety', 1.55, .35, col=BRA); ogrodzenie([(281.2, 163.0), (281.6, 186)], 'sztachety', 1.75, .35, col=(.19, .09, .06), brama=(3, 4))
tuja(280.2, 164.2, 2.4); tuja(279.0, 176.5, 2.6); tuja(278.9, 178, 2.7); tuja(269, 183.4, 3.2)
for _ in range(26): x, y = R.uniform(262, 280), R.uniform(164.8, 168.4); krzak(x, y, R.uniform(.3, .6), R.uniform(.4, .9), R.choice([KRZ_Z, KRZ_G, BORD, KRZ_O]))
zz = g1(268, 177)          # drewniana huśtawka
for s in (-1, 1): [tube('deck', [(268 + s * 1.2, 177 + t * .7, zz - .1), (268 + s * 1.1, 177, zz + 2.1)], .06, (1, .6, .4), 6, .4) for t in (-1, 1)]; tube('metal', [(268 + s * .7, 177, zz + 2.1), (268 + s * .7, 177, zz + .5)], .012, CZA, 4, .2)
tube('deck', [(266.6, 177, zz + 2.12), (269.4, 177, zz + 2.12)], .07, (1, .6, .4), 7, .4); box('deck', 267.25, 268.75, 176.75, 177.25, zz + .48, zz + .53, (1, .6, .4), dens=.5); box('deck', 267.25, 268.75, 177.22, 177.27, zz + .53, zz + 1.0, (1, .6, .4), dens=.5)
s0_ = slup(266.5, 170.5, 7.5, -.8, True); s1_ = slup(236, 169.6, 8, None, True); linie(s1_, s0_, 3)
x, y = 280.9, 161.2; znak(x, y, -math.pi / 2, 'A', 3.0); znak(x, y, -math.pi / 2, 'Z', 2.1)
print('wjazd na bulwar', len(Q), flush=True)
