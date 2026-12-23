"""Otoczenie: płot, bluszcz i ogród Pogodnej 5, sąsiedzi, Pogodna, Wiosenna, Wierzbica, Pułtuska. Wykonywany przez pogodna.py."""
SZT = (.30, .19, .15); CEG = (.95, .72, .62); STAL = (.62, .64, .65); los5 = random.Random(21)
def sztacheta(F, a, w, z0, z1, kol, gr=.022, luk=True):
    """deska z zaokrąglonym wierzchem; F(a, z, w głąb)"""
    n = sub(F(a, 0, 0), F(a, 0, 1)); r = w / 2; zt = z1 - r * .9; q('metal', [F(a, z0, 0), F(a + w, z0, 0), F(a + w, zt, 0), F(a, zt, 0)], n, kol, dens=.8); m = tuple(-k for k in n); q('metal', [F(a, z0, gr), F(a + w, z0, gr), F(a + w, zt, gr), F(a, zt, gr)], m, kol, dens=.5)
    for x, s in ((a, -1), (a + w, 1)): q('metal', [F(x, z0, 0), F(x, z0, gr), F(x, zt, gr), F(x, zt, 0)], sub(F(s, 0, 0), F(0, 0, 0)), kol, dens=.4)
    if luk:
        pr = [(0, 0), (.16, .55), (.5, .9), (.84, .55), (1, 0)]
        for d, nn in ((0, n), (gr, m)): q('metal', [F(a, zt, d), F(a + w, zt, d), F(a + w * .84, zt + r * .62, d), F(a + w * .16, zt + r * .62, d)], nn, kol, dens=.5); q('metal', [F(a + w * .16, zt + r * .62, d), F(a + w * .84, zt + r * .62, d), F(a + w * .6, z1, d), F(a + w * .4, z1, d)], nn, kol, dens=.5)
        P_ = [(0, zt), (.16, zt + r * .62), (.4, z1), (.6, z1), (.84, zt + r * .62), (1, zt)]
        for (u0, y0), (u1, y1) in zip(P_, P_[1:]): q('metal', [F(a + w * u0, y0, 0), F(a + w * u1, y1, 0), F(a + w * u1, y1, gr), F(a + w * u0, y0, gr)], (0, 0, 1), kol, dens=.3)
def plot5(u0, u1, t, z0=.16, z1=1.60, p=.142, w=.105, kol=SZT, zy=0, zawias=None):
    F = lambda a, z, d: P5(a, t + d, z + zy); u = u0
    with ogrodz(zawias):
        while u < u1 - w * .6: k = los5.uniform(.8, 1.2); sztacheta(F, u, w, z0, z1 + los5.uniform(-.012, .012), tuple(v * k for v in kol)); u += p
        for z in (.48, 1.24): B5('metal', u0, u1, t + .024, t + .075, z + zy, z + zy + .07, tuple(k * .8 for k in kol), dens=.4)
BLU = [(.42, .74, .30), (.34, .62, .26), (.52, .84, .34), (.62, .80, .40)]
def bluszcz(x0, x1, y0, y1, z0, z1, n=9999, r=.085, kol=BLU): listki(x0, x1, y0, y1, z0, z1, kol, n, r)
def szpaler(p0, p1, h, d=.75, r=.55, zm=.12, kol=None):
    n = max(1, round(math.dist(p0, p1) / d))
    for k in range(n + 1): t = k / n; tuja(p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t, h * R.uniform(1 - zm, 1 + zm), r * R.uniform(.9, 1.1), None, kol)
def krzak(x, y, r, h, kol, n=60, z=None, lr=.13, kw=None):
    z = g1(x, y) if z is None else z
    with ramka(x, y, z, R.uniform(0, 6)), miekki(x, y, .5):
        for i in range(7 if n > 40 else 3 if n > 15 else 1): a = i * 1.1; kepa((.25 * r * math.cos(a * 2), .25 * r * math.sin(a * 2), h * (.22 + .075 * i)), min(r * .72, h * .42), (math.cos(a), math.sin(a), .1), tuple(k * .042 for k in kol[0]), 0, None, None, .2)
        for i in range(n): u = -.25 + 1.2 * (i + .5) / n; cu = math.sqrt(max(.04, 1 - min(1, u) ** 2)); a = i * 2.4; w = (cu * math.cos(a), cu * math.sin(a), min(1, u)); f = R.uniform(.78, 1.05); kepa((r * w[0] * f, r * w[1] * f, h * .5 + h * .48 * w[2] * f), lr * 2.3 * R.uniform(.8, 1.2), w, tuple(k * .125 for k in R.choice(kol)), 1 if lr < .16 else 0)
        for i in range(kw[1] if kw else 0): u = R.uniform(-.1, 1); a = R.uniform(0, 6.28); cu = math.sqrt(max(.04, 1 - u * u)); [kepa((r * 1.02 * cu * math.cos(a), r * 1.02 * cu * math.sin(a), h * .5 + h * .5 * u + j * .075), .085 - j * .02, (cu * math.cos(a), cu * math.sin(a), .4), tuple(k * R.uniform(.8, 1.15) for k in kw[0]), 1) for j in range(3)]
def owocowe(x, y, h, kol=None, n=26): drzewo(x, y, g1(x, y), h, n, None, kol or ZIEL)
BEZ = (.34, .20, .36)
# ================= płot i rośliny Pogodnej 5 =================
TF = -3.90
with UK5():
    B5('brick', 4.55, 6.52, TF - .06, TF + .14, -.3, .15, CEG); plot5(4.55, 6.50, TF); plot5(6.92, 7.58, TF, .06)      # przęsło, furtka
    B5('brick', 3.80, 4.48, TF - .24, TF + .34, -.3, 1.30, (.40, .33, .28)); B5('plaster', 3.72, 4.56, TF - .32, TF + .42, 1.30, 1.38, (.95, .86, .74)); B5('metal', 3.90, 4.38, TF - .26, TF - .24, .55, 1.15, (.10, .095, .09), 'r', .8); T5('metal', [(4.30, TF - .27, .86), (4.33, TF - .27, .86)], .014, (.5, .5, .5), 5, .2)
    B5('metal', 6.53, 6.66, TF - .02, TF + .10, -.2, 1.62, SZT); B5('metal', 6.84, 6.90, TF, TF + .06, -.2, 1.64, (.08, .08, .085)); B5('metal', 7.60, 7.71, TF - .02, TF + .09, -.2, 1.68, (.10, .10, .11)); q('metal', [P5(7.59, TF - .03, 1.68), P5(7.72, TF - .03, 1.68), P5(7.72, TF + .10, 1.68), P5(7.59, TF + .10, 1.68)], (0, 0, 1), (.8, .8, .8), dens=.3)
    # szara skrzynka na listy z daszkiem
    B5('metal', 6.52, 6.80, TF - .20, TF - .06, 1.02, 1.42, (1.05, 1.04, 1.0), dens=1.2); q('metal', [P5(6.49, TF - .25, 1.41), P5(6.83, TF - .25, 1.41), P5(6.83, TF - .04, 1.52), P5(6.49, TF - .04, 1.52)], (-1, 0, 1.4), (1.15, 1.14, 1.1), dens=.8); B5('metal', 6.61, 6.71, TF - .206, TF - .20, 1.16, 1.27, (.55, .16, .10), 'r', .5); B5('metal', 6.56, 6.76, TF - .206, TF - .20, 1.345, 1.365, (.1, .1, .1), 'r', .3)
    # brama dwuskrzydłowa
    for a, b, zu, st in ((7.76, 9.66, 7.72, -1), (9.70, 11.60, 11.64, 1)):      # skrzydła na zawiasach: otwierają się same do środka podwórka
        ZAW_ = (*fp(P5(zu, TF + .05, 0))[:2], st); plot5(a, b, TF, .07, 1.60, zawias=ZAW_)
        with ogrodz(ZAW_): B5('metal', a, b, TF + .024, TF + .064, .13, .19, (.1, .1, .1), dens=.3)
    for u in (11.64,): B5('metal', u, u + .10, TF - .02, TF + .08, -.2, 1.68, (.10, .10, .11)); B5('metal', u - .01, u + .11, TF - .03, TF + .09, 1.68, 1.70, (.8, .8, .8), dens=.3)
    with ogrodz((*fp(P5(11.64, TF + .05, 0))[:2], 1)): B5('metal', 9.70, 9.80, TF - .035, TF - .005, .86, .98, (.45, .46, .47), dens=.4)
    B5('plaster', 11.80, 13.55, TF - .08, TF + .14, -.3, .16, (.75, .72, .66)); plot5(11.80, 13.50, TF)
    # wiata na śmietniki: kamienny słup, deski, daszek z blachodachówki
    B5('brick', 13.55, 13.98, TF - .10, TF + .34, -.3, 1.62, (.72, .62, .55)); B5('plaster', 13.55, 15.4, TF - .06, TF + .16, -.3, .10, (.75, .72, .66)); plot5(14.0, 15.35, TF, .12, 1.50); B5('metal', 15.35, 15.40, TF, TF + 1.5, .05, 1.55, SZT); B5('metal', 13.6, 13.65, TF + .3, TF + 1.5, .05, 1.55, SZT); B5('metal', 13.6, 15.4, TF + 1.45, TF + 1.5, .05, 1.70, SZT)
    kol = (1.0, .26, .23); u0, u1, ta, tb = 13.42, 15.55, TF - .22, TF + 1.62
    for i in range(5):
        a, b = ta + (tb - ta) * i / 5, ta + (tb - ta) * (i + 1) / 5; za, zb = 1.60 + .17 * (a - ta), 1.60 + .17 * (b - ta); nf = 11
        for j in range(nf):
            for f0, f1 in ((0, .12), (.12, .25), (.25, .38), (.38, .5), (.5, 1)): x0, x1 = u0 + (u1 - u0) * (j + f0) / nf, u0 + (u1 - u0) * (j + f1) / nf; h0, h1 = fala5(f0), fala5(f1); q('metal', [P5(x0, a, za + h0 + .02), P5(x1, a, za + h1 + .02), P5(x1, b, zb + h1), P5(x0, b, zb + h0)], (0, 0, 1), kol, dens=.7)
    B5('metal', u0, u1, ta - .02, ta, 1.46, 1.63, WIN, dens=.5); B5('metal', u1, u1 + .02, ta, tb, 1.5, 1.68, WIN, dens=.4)
    def sciana_b(a, b, t, h):      # ciemne wnętrze żywopłotu z bluszczu, też z liści
        for i in range(7):
            for j in range(4): kepa(P5(a + (b - a) * (i + .5) / 7, t + R.uniform(-.09, .09), .16 + (h - .42) * j / 3), .30, ((1 if i % 2 else -1), 0, 0), (.022, .038, .016), 0, None, None, .25)
    # bluszcz: gęsta ściana od słupka na wschód, łuk przy skrzynce
    for u in np.arange(-8.4, 3.75, 1.35):
        with miekki(): a = float(u); b = min(3.82, a + 1.37); h = 1.62 + .10 * math.sin(a * 1.7); sciana_b(a, b, TF + .05, h); bluszcz(SW + TF - .24, SW + TF + .34, -b, -a, .02, h, 170, .088)
    bluszcz(SW + TF - .12, SW + TF + .14, -7.00, -6.40, .05, 1.74, 90, .062); bluszcz(SW + TF - .12, SW + TF - .02, -6.5, -5.1, 1.16, 1.54, 44, .06); bluszcz(SW + TF - .10, SW + TF - .02, -6.35, -5.65, .02, 1.2, 60, .062); bluszcz(SW + TF - .10, SW + TF - .02, -7.0, -6.2, .02, .75, 40, .062); B5('grass', 3.70, 4.58, TF - .285, TF - .245, -.05, 1.27, (.42, .62, .30), 'b', .8); bluszcz(SW + TF - .36, SW + TF - .26, -4.66, -3.66, -.02, 1.40, 150, .075); bluszcz(SW + TF - .33, SW + TF - .22, -4.62, -3.72, .75, 1.46, 40, .07); bluszcz(SW + TF - .33, SW + TF - .22, -4.05, -3.66, .02, 1.0, 22, .085); bluszcz(SW + TF - .30, SW + TF + .4, -4.75, -4.4, .02, 1.5, 34, .08); bluszcz(SW + TF - .10, SW + TF - .02, -5.3, -4.6, .02, .75, 16, .075)
    # dalej na wschód: sztachety na ceglanym cokole, żółty krzew, druga furta
    B5('brick', -15.4, -8.5, TF - .05, TF + .14, -.35, .16, CEG); plot5(-15.4, -8.5, TF, .17, 1.52); [B5('metal', u, u + .12, TF - .03, TF + .09, -.2, 1.62, SZT) for u in (-15.5, -12.2, -8.6)]; B5('metal', -18.3, -18.16, TF - .02, TF + .1, -.2, 1.62, SZT); plot5(-18.1, -15.6, TF, .06, 1.50); B5('brick', -24.5, -18.4, TF - .05, TF + .14, -.35, .16, CEG); plot5(-24.5, -18.4, TF, .17, 1.48)
    # kamienna podmurówka, tuje i rdzawe słupki przy ogrodzie
    B5('plaster', 15.6, 20.6, TF - .10, TF + .08, -.3, .22, (.95, .93, .88))
    for u in (15.75, 17.4, 19.0): T5('metal', [(u, TF, 0), (u, TF, 1.35)], .035, (.75, .28, .16), 6, .4)
    T5('metal', [(17.4, TF, .3), (18.4, TF + .1, 1.35)], .022, (.75, .28, .16), 5, .3)
    for u, h, r in ((15.9, 2.55, .46), (16.75, 2.8, .48), (17.6, 2.65, .46), (18.45, 2.9, .50), (19.35, 3.0, .52)): x, y, _ = fp(P5(u, TF + .75, 0)); FR_ = FR[:]; FR[:] = [0, 0, 0, 1, 0]; tuja(x, y, h, r); FR[:] = FR_
    for z0, z1, c in ((-.2, .95, (.05, .05, .055)), (.95, 1.10, (1.3, .75, .10)), (1.10, 1.22, (.05, .05, .055))): T5('metal', [(20.55, TF + .05, z0), (20.55, TF + .05, z1)], .062, c, 8, .5)
    T5('metal', [(28.4, TF + .05, -.2), (28.4, TF + .05, 1.35)], .06, (.42, .10, .08), 8, .5)
    # altanka za domem: czerwony dach i kamienny kominek
    B5('deck', 14.2, 17.4, 9.6, 12.2, 0, 2.05, (2, 1.1, .75), 'd', .5); polac(P5(13.9, 9.2, 2.05), P5(17.7, 9.2, 2.05), P5(17.7, 12.6, 2.75), P5(13.9, 12.6, 2.75), (.75, .16, .14, 1)); B5('brick', 17.5, 18.1, 10.4, 11.0, 0, 3.3, (.75, .68, .6), 'd', .5)
def swiat(u, d): x, y = hx(u, d); return x, y      # u, d jak w układzie domu: d dodatnie w stronę ulicy
krzak(*swiat(-.55, 2.6), 1.15, 2.75, [(.55, .85, .36), (.48, .78, .32)], 90, None, .12, ((.30, .17, .31), 60)); krzak(*swiat(-9.4, 4.05), .95, 1.95, [(1.9, 1.75, .30), (1.7, 1.6, .25)], 110, None, .10); krzak(*swiat(-9.0, 4.55), .55, .9, [(1.9, 1.75, .30)], 40, None, .09)
SLI = [(.085, .040, .045), (.10, .045, .05), (.07, .035, .035)]; sliwa(*swiat(-3.7, 1.0), 4.4, 8); sliwa(*swiat(-5.6, 2.2), 3.5, 8); sliwa(*swiat(2.6, 2.3), 2.7, 6); owocowe(*swiat(-6.2, -1.5), 5.4); owocowe(*swiat(-9.5, 1.0), 5.0); owocowe(*swiat(-13, -4), 5.2); owocowe(*swiat(-18, 0), 4.8); owocowe(*swiat(-15, -10), 5.0); owocowe(*swiat(-21, -7), 5.5); krzak(*swiat(-12.4, 1.8), 1.7, 3.4, [(.34, .55, .30), (.28, .48, .26)], 120, None, .15)
for u, d, h in ((-11, -16, 9), (-16, -18, 11), (-20, -15, 8), (-24, -20, 10), (-6, -22, 8)): x, y = swiat(u, d); swierk(x, y, g1(x, y), h)
for k in range(9): krzak(*swiat(21.2 + k * .42, 3.5 - (k % 3) * .3), .26, .62, [(.55, .9, .42)], 12, None, .08, ((.75, .75, .72), 7) if k % 2 else None)      # irysy i hosty
for k in range(10): krzak(*swiat(20 + k * 1.7, -8.5 - (k % 2)), R.uniform(.8, 1.3), R.uniform(1.3, 2.4), [(.45, .75, .34), (.6, .8, .3), (.36, .6, .3)], 46)
szpaler(swiat(34.2, 2.5), swiat(33.0, -12), 3.4, .95, .6)
owocowe(*swiat(26, -13), 6); owocowe(*swiat(3, -14), 6); owocowe(*swiat(9, -16), 5.5); owocowe(*swiat(15, -17), 6); swierk(*swiat(29.5, -16), g1(*swiat(29.5, -16)), 7); szpaler(swiat(-2, -19), swiat(18, -20), 2.6, 1.0, .6)
# ================= druga strona ulicy naprzeciw =================
def siatka(p0, p1, h=1.5, kol=(.30, .42, .32), d=2.4, sl=None):
    """siatka ogrodzeniowa: słupki, drut i rzadkie ukośne oczka"""
    with ogrodz():
        L = math.dist(p0, p1); n = max(1, round(L / d)); f = lambda t: (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t)
        for k in range(n + 1): x, y = f(k / n); z = g1(x, y); tube('metal', [(x, y, z - .2), (x, y, z + h + .06)], .024, sl or kol, 6, .3)
        for k in range(n):
            a, b = f(k / n), f((k + 1) / n); za, zb = g1(*a), g1(*b)
            for z in (.06, h): tube('metal', [(*a, za + z), (*b, zb + z)], .006, kol, 3, .1)
            m = 14 if SP5.distance(Point(a)) < 45 else 6
            for i in range(-m // 2 + 1, m):
                for s in (1, -1):
                    t0, t1 = i / m, i / m + h / (L / n) * s; u0, u1 = max(0, min(1, t0)), max(0, min(1, t1))
                    if abs(u1 - u0) < .02: continue
                    v0, v1 = (u0 - t0) / (t1 - t0), (u1 - t0) / (t1 - t0); pp = lambda u, v: (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, za + (zb - za) * u + .06 + (h - .06) * v); A_, B_ = pp(u0, v0), pp(u1, v1); w = .004; q('metal', [(A_[0], A_[1], A_[2] - w), (B_[0], B_[1], B_[2] - w), (B_[0], B_[1], B_[2] + w), (A_[0], A_[1], A_[2] + w)], (0, -1, 0), kol, dens=.1); q('metal', [(A_[0], A_[1], A_[2] - w), (B_[0], B_[1], B_[2] - w), (B_[0], B_[1], B_[2] + w), (A_[0], A_[1], A_[2] + w)], (0, 1, 0), kol, dens=.1)
dp = lambda u: swiat(u, 6.55 + 2.75)      # linia ogrodzeń po północnej stronie
def spros(u, d, h):
    """rozłożysty świerk pospolity z gałęziami do ziemi"""
    x, y = swiat(u, d); swierk(x, y, g1(x, y), h); swierk(x + .3, y + .2, g1(x, y) + h * .03, h * .86)
siatka(dp(-14), dp(-1.6), 1.45); szpaler(swiat(-40, 10.3), swiat(-3.2, 10.2), 3.5, .82, .62); siatka(dp(-40), dp(-14), 1.45, (.5, .52, .52))
with UK5():      # brązowa brama z ceglanym słupkiem i skrzynką
    B5('brick', -1.6, -1.15, -9.55, -9.10, -.3, 1.75, CEG); B5('plaster', -1.67, -1.08, -9.62, -9.03, 1.75, 1.83, (.8, .78, .74)); B5('metal', -1.55, -1.2, -9.10, -9.06, 1.05, 1.38, (.32, .20, .14), dens=.6); B5('brick', 4.5, 4.95, -9.55, -9.10, -.3, 1.75, CEG); B5('plaster', 4.43, 5.02, -9.62, -9.03, 1.75, 1.83, (.8, .78, .74))
    for a, b in ((-1.1, 1.65), (1.7, 4.45)):
        for z in (.14, .92, 1.50): B5('metal', a, b, -9.36, -9.30, z, z + .05, (.34, .19, .13), dens=.4)
        for u in np.arange(a, b, .13): B5('metal', float(u), float(u) + .035, -9.35, -9.31, .14, 1.55, (.34, .19, .13), 'ud', .4)
ukladaj(Polygon([swiat(-1.0, 9.1), swiat(4.4, 9.1), swiat(5.4, 6.9), swiat(-2.0, 6.9)]).difference(JEZ), 'cobble', (.72, .68, .64), 1.6, 1, .05)
for u, d, h in ((6.6, 10.6, 9.5), (9.0, 11.2, 11), (11.6, 10.5, 10), (14.0, 11.0, 11.5), (7.8, 14, 12), (12.6, 14.5, 11), (5.2, 12.8, 9)): spros(u, d, h)
siatka(dp(5), dp(15.5), 1.45); szpaler(swiat(15.2, 10.2), swiat(18.6, 9.9), 3.6, .8, .6)
# brązowe panele z desek przy rogu Wiosennej
def panele(p0, p1, h=1.7, kol=(.40, .23, .15), w=.10, p=.125):
    with ogrodz():
        L = math.dist(p0, p1); ex = ((p1[0] - p0[0]) / L, (p1[1] - p0[1]) / L); n = (ex[1], -ex[0]); F = lambda a, z, d: (p0[0] + ex[0] * a - n[0] * d, p0[1] + ex[1] * a - n[1] * d, g1(p0[0] + ex[0] * a, p0[1] + ex[1] * a) + z); a = 0
        while a < L - w:
            k = a % 2.1 / 2.1; hh = h - .22 + .22 * math.sin(math.pi * k); sztacheta(F, a, w, .10, hh, tuple(v * los5.uniform(.85, 1.15) for v in kol), luk=False)
            if a % 2.1 < p: P_ = F(a, 0, .05); tube('metal', [(P_[0], P_[1], P_[2] - .2), (P_[0], P_[1], P_[2] + h)], .035, kol, 6, .3)
            a += p
siatka((-352.4, 1267.5), (-343.5, 1263.4), 1.45); panele((-343.8, 1263.9), (-352.2, 1267.9)); panele((-352.4, 1268.2), (-351.3, 1300)); siatka((-352.8, 1268.2), (-351.7, 1300), 1.4)
# ================= domy sąsiadów ze zdjęć =================
KL = (1.05, .74, .5)
dom_z_obrysu(1494, 'plaster', (1.25, 1.12, .9), KL, 1, 2, (-340, 1250), True, sp=.55); dom_z_obrysu(1491, 'plaster', (1.2, 1.1, .92), KL, 1, 0, (-356, 1275), True)
r_ = dom_z_obrysu(1368, 'plaster', (1.35, 1.35, 1.32), (.62, .42, .34), 2, 0, (-292, 1240), True, True, .36)      # biały siding
c, z, W, D_ = r_
for k in (0, 1, 3):
    a, e = c[k], c[(k + 1) % 4]; w = math.dist(a, e)
    with na_krawedzi(a, e, z): [q('metal', [(SW - .012, 0, zz), (SW - .012, w, zz), (SW - .002, w, zz + .012), (SW - .002, 0, zz + .012)], (-1, 0, -.6), (.75, .75, .74), dens=.12) for zz in np.arange(.2, 5.9, .2) if not (.9 < zz % 2.9 < 2.45)]
dom_z_obrysu(1358, 'plaster', (.95, 1.18, .82), (1.0, .42, .34), 1, 1, (-245, 1224), True, sp=.6); dom_z_obrysu(1356, 'plaster', (1.3, 1.12, .82), (.75, .18, .15, 1), 1, 0, (-284, 1237), True, False, .7); dom_z_obrysu(1359, 'plaster', (1.38, 1.38, 1.36), (.10, .105, .115, 1), 1, 0, (-248, 1225), True, sp=.7); dom_z_obrysu(1355, 'plaster', (.95, .92, .85), (.30, .28, .27, 1), 1, 0, (-272, 1233), False)
# Wierzbica 2: czarne stalowe ogrodzenie, kolumnowe tuje, wiata, falista brama
def pret(p0, p1, h=1.5, kol=(.05, .05, .055), d=.12):
    with ogrodz():
        L = math.dist(p0, p1); n = max(1, round(L / 2.4)); f = lambda t: (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t)
        for k in range(n):
            a, b = f(k / n), f((k + 1) / n); za, zb = g1(*a), g1(*b); an = math.atan2(b[1] - a[1], b[0] - a[0]); l = math.dist(a, b)
            with ramka(a[0], a[1], za, an):
                s = (zb - za) / l; box('metal', -.03, .03, -.03, .03, -.2, h + .08, kol, dens=.3)
                for z in (.12, h - .15): q('metal', [(0, -.012, z), (l, -.012, z + zb - za), (l, -.012, z + .04 + zb - za), (0, -.012, z + .04)], (0, -1, 0), kol, dens=.2); q('metal', [(0, .012, z), (l, .012, z + zb - za), (l, .012, z + .04 + zb - za), (0, .012, z + .04)], (0, 1, 0), kol, dens=.2)
                for x in np.arange(d, l, d): x = float(x); box('metal', x - .008, x + .008, -.008, .008, .06 + s * x, h + s * x, kol, 'ud', .15)
p_ = lambda t, o: POG.pt(t, o)[:2]; tW = POG.l.project(Point(-269, 1232)); tE = POG.l.project(Point(-314.4, 1249))
pret(p_(tW + 4, -4.1), p_(tE - 4, -4.1)); szpaler(p_(tW + 4.6, -5.1), p_(tE - 5, -5.1), 3.3, 1.55, .42, .15); [swierk(*p_(t, -7.2), g1(*p_(t, -7.2)), h) for t, h in ((tW + 10, 4.5), (tW + 22, 5.5), (tW + 32, 4.8), (tW + 38, 6.5))]
pret((-271.2, 1236.5), (-269.6, 1257.5)); szpaler((-272.2, 1238), (-270.6, 1256), 3.0, 1.4, .4)
x, y = p_(tE - 7, -8.6); z = g1(x, y); a_ = POG.kat(tE - 7)
with ramka(x, y, z, a_): [tube('metal', [(i, j, 0), (i, j, 2.35)], .05, (.05, .05, .055), 6, .4) for i in (-2.6, 2.6) for j in (-1.7, 1.7)]; box('metal', -2.9, 2.9, -2.0, 2.0, 2.35, 2.52, (1.7, 1.7, 1.68), dens=.6); light((0, 0, 2.2), (0, 0, -1), .3, .3, (1, .8, .55), 90)
for k in range(26):      # falista granatowa brama w linii ogrodzenia, na końcu prętów
    x, y = p_(tE - 3.85 + k * .15, -4.1); zz = g1(x, y); hh = 1.45 + .16 * math.sin(k * .45)
    with ogrodz(), ramka(x, y, zz, POG.kat(tE - 2)): box('metal', -.07, .07, -.02, .02, .06, hh, (.09, .13, .24), dens=.5)
obraz('nr2', [(-287.2, 1242.6, g1(-287, 1242.6) + 1.2), (-286.9, 1242.5, g1(-287, 1242.6) + 1.2), (-286.9, 1242.5, g1(-287, 1242.6) + 1.45), (-287.2, 1242.6, g1(-287, 1242.6) + 1.45)], (-.33, -.94, 0), 'znak', (1.2, 1.2, 1.2))
# 1358: siatka z zielonymi słupkami i matą, świerki i tablica przy Pułtuskiej
siatka(p_(18, -4.3), p_(tW - 4, -4.0), 1.5, (.30, .42, .32), 2.4, (.10, .30, .16)); a, b = p_(30, -4.42), p_(50, -4.2); L = math.dist(a, b)
with ogrodz():
    for k in range(8): t0, t1 = k / 8, (k + 1) / 8 - .004; A_, B_ = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for t in (t0, t1)]; za, zb = g1(*A_), g1(*B_); [q('deck', [(*A_, za + .08), (*B_, zb + .08), (*B_, zb + 1.46), (*A_, za + 1.46)], (s * .33, s * .94, 0), (2, 1.7, 1.1), uv=[(0, 0), (0, 2.4), (.7, 2.4), (.7, 0)], dens=.6) for s in (-1, 1)]
for t, o, h in ((13, -9, 10), (17, -8, 12), (22, -10, 11), (15, -14, 12), (26, -8.5, 9)): x, y = p_(t, o); swierk(x, y, g1(x, y), h)
# 1359: poziome czarne listwy na opasce z tłucznia, żywopłot, tablice
for k in range(14):
    a, b = p_(16 + k * 1.9, 4.6), p_(16 + k * 1.9 + 1.86, 4.6); za = g1(*a); an = math.atan2(b[1] - a[1], b[0] - a[0]); l = math.dist(a, b)
    with ogrodz(), ramka(a[0], a[1], za, an): box('plaster', 0, l, -.10, .10, -.4, .22, (.45, .45, .47), dens=.4); box('metal', -.04, .04, -.05, .05, 0, 1.62, (.05, .05, .055), dens=.4); [box('metal', .04, l, -.02, .02, .28 + i * .165, .40 + i * .165, (.075, .07, .07), dens=.35) for i in range(8)]
ukladaj(Polygon([p_(15, 2.6), p_(43, 2.6), p_(43, 4.5), p_(15, 4.5)]).difference(JEZ), 'cobble', (.95, .93, .9), 2.5, .8, .045); szpaler(p_(15.5, 5.5), p_(26, 5.5), 2.0, .6, .45); obraz('nr63', [(*p_(28.6, 4.50), g1(*p_(28, 4.5)) + 1.2), (*p_(28.1, 4.50), g1(*p_(28, 4.5)) + 1.2), (*p_(28.1, 4.50), g1(*p_(28, 4.5)) + 1.55), (*p_(28.6, 4.50), g1(*p_(28, 4.5)) + 1.55)][::-1], (.2, .98, 0), 'znak', (1.2, 1.2, 1.2))
for nn, y0 in (('tab1', 1205), ('tab2', 1208.6)):
    x = -215.6; z = g1(x, y0); obraz(nn, [(x + .06, y0, z + 1.1), (x + .06, y0 + 2.7, z + 1.1), (x + .06, y0 + 2.7, z + 2.9), (x + .06, y0, z + 2.9)], (1, 0, 0), 'znak', (1.1, 1.1, 1.1)); box('metal', x, x + .05, y0, y0 + 2.7, z + 1.1, z + 2.9, (.4, .4, .4), 'r', dens=.3); [tube('metal', [(x - .03, y0 + o, z - .2), (x - .03, y0 + o, z + 2.9)], .035, STAL, 6, .3) for o in (.3, 2.4)]
# 1356: mur z szarych bloczków z zieloną poręczą, tuje
for k in range(9):
    a, b = p_(47 + k * 2.4, 3.9), p_(49.4 + k * 2.4, 3.9)
    if BUD[NR[1356]].distance(Point(a)) < .4 or 63 < 47 + k * 2.4 < 67: continue
    an = math.atan2(b[1] - a[1], b[0] - a[0]); l = math.dist(a, b)
    with ramka(a[0], a[1], g1(*a), an): box('brick', 0, l, -.1, .1, -.4, 1.0, (.95, 1.35, 1.6), dens=.6); tube('metal', [(0, 0, 1.0), (0, 0, 1.32)], .022, (.10, .30, .16), 5, .3); tube('metal', [(0, 0, 1.30), (l, 0, 1.30)], .022, (.10, .30, .16), 5, .3)
szpaler(p_(70, 5.2), p_(86, 5.2), 2.8, .8, .5); szpaler(p_(88, 4.9), p_(98, 4.6), 2.2, 1.0, .55)
with ramka(0, 0, 0, 0): siatka(p_(70, 3.6), p_(tE + 0, 3.6), 1.4)
# ================= latarnie, słupy, znaki przy Pogodnej =================
for t, o in ((12, -4.2), (45, -3.6), (tW + 16, -3.55), (tE + 6, -3.5), (tE + 32, -3.5)): x, y = p_(t, o); lampa(x, y, POG.kat(t) + math.pi / 2, 6.6, (1, .74, .45), 3000, .7)
x, y = -352.6, 1266.4; z = g1(x, y); tube('plaster', [(x, y, z - .3), (x, y, z + 8.2)], [.15, .10], (.8, .78, .74), 8, .4); lampa(-352.6, 1266.9, math.radians(230), 6.8, (1, .72, .42), 3000, .9); lampa(-350.3, 1291, math.radians(180), 7.4, (1, .80, .56), 5600, 2.6); lampa(-348.6, 1338, math.radians(180), 7.2, (1, .74, .46), 4200, 2.4)      # za ogrodzeniem, żeby Cessna miała gdzie zawracać
SLU = [(-352.6, 1266.4), p_(tE + 2, -4.4), p_(tW + 2, -4.6), p_(30, -5.0), (-215.5, 1222)]
for x, y in SLU[1:]: z = g1(x, y); tube('plaster', [(x, y, z - .3), (x, y, z + 8.2)], [.15, .10], (.8, .78, .74), 8, .4)
for a, b in zip(SLU, SLU[1:]): [kabel((a[0] + o * .1, a[1] + o * .3, g1(*a) + 7.9), (b[0] + o * .1, b[1] + o * .3, g1(*b) + 7.9), .7) for o in (-1, 0, 1)]
kabel((*SLU[1], g1(*SLU[1]) + 7.7), (*swiat(6.2, -3.4), Z5 + 7.0), .35)
znak(-351.4, 1262.8 + 4.6, math.radians(-60), [('ul2', .85, .22), ('ul1', .85, .22)], 2.3); znak(*p_(tW - 3.2, -3.7), math.radians(-70), [('ul3', .85, .22), ('ul1', .85, .22)], 2.3); znak(-213.8, 1219.5, math.radians(-20), [('ul1', .85, .22), ('ul4', .85, .22)], 2.3); znak(-213.4, 1204, math.radians(-90), [('d1', .62, .66)], 2.0)
for k in range(12): x, y = p_(172 + k * 9, -3.4 - (k % 2) * .3); z = g1(x, y); tube('plaster', [(x, y, z - .3), (x + R.uniform(-.06, .06), y, z + R.uniform(1.0, 1.35))], .055, (.55, .46, .36), 6, .4)      # słupki na skraju pola
for k in range(7): x, y = p_(176 + k * 13, 4.6 + R.uniform(0, 3)); krzak(x, y, R.uniform(.8, 1.5), R.uniform(1.2, 2.6), [(.42, .68, .32), (.55, .72, .3)], 44)
for t, o, h in ((186, 9, 9), (205, 8, 7), (238, 10, 10)): x, y = p_(t, o); drzewo(x, y, g1(x, y), h, 24)
# ================= pozostałe domy, ogrody i ogrodzenia =================
for i, k in sorted(NR.items()):
    if i not in DOMY_ZR and BUD[k].area > 12: dom_z_obrysu(i)
WSZ = unary_union([b.buffer(1.0) for b in BUD]); ZAJ = unary_union([WSZ, TWAR.buffer(1.2), POLE.buffer(.5), Polygon([swiat(-26, 9.5), swiat(35, 9.5), swiat(35, -12), swiat(-26, -12)])]); prZ = shapely.prepared.prep(ZAJ); los6 = random.Random(41); ile = 0
wolne = lambda x, y, r: not prZ.intersects(Point(x, y).buffer(r))
for l, od, wz in ((SLO, 0, 4.0), (WIO, 38, 3.4)):      # ogrodzenia przy sąsiednich uliczkach
    for s in (-1, 1):
        t = od
        while t < l.L - 6:
            d = los6.uniform(9, 17); a, b = l.pt(t, s * wz)[:2], l.pt(min(l.L, t + d), s * wz)[:2]
            if not LineString([a, b]).intersects(unary_union([JEZ, POLE])) and not LineString([a, b]).intersects(unary_union(BUD)): (szpaler(a, b, 2.2, 1.0, .55) if los6.random() < .4 else pret(a, b, 1.35, (.10, .10, .11), .16) if los6.random() < .6 else siatka(a, b, 1.4))
            t += d + 1.2
xy = [(los6.uniform(-465, -218), los6.uniform(1125, 1420)) for _ in range(900)]
for x, y in xy:
    if ile < 120 and wolne(x, y, 1.6) and SP5.distance(Point(x, y)) < 190:
        ile += 1; r = los6.random(); z = g1(x, y); gal = 16 if SP5.distance(Point(x, y)) > 60 else 22
        if r < .42: drzewo(x, y, z, los6.uniform(4.5, 8), gal)
        elif r < .62: swierk(x, y, z, los6.uniform(5, 10))
        else: krzak(x, y, los6.uniform(.8, 1.4), los6.uniform(1.2, 2.4), [(.45, .75, .34), (.6, .8, .3)], 34)
        ZAJ_ = Point(x, y).buffer(2.2)
print('osiedle', len(Q), flush=True)
# ================= Pułtuska: aleja klonów, latarnie, rów, przystanek, ogrodzenia =================
KAM = (.85, .80, .74); t = 72; k = 0; ZJ = unary_union([BOCZNE, SER, SZUTER, WLOT, LIS.l.buffer(4)]).buffer(2.5); prJ = shapely.prepared.prep(ZJ); DB = unary_union(BUD).buffer(1.5)
while t < PUL.L - 150:
    for s, o in ((1, 9.6), (-1, 10.0)):
        x, y, z = PUL.pt(t + (3 if s < 0 else 0), s * o)
        if not prJ.contains(Point(x, y)) and not DB.contains(Point(x, y)) and (k + (s > 0)) % 5: drzewo(x, y, z, R.uniform(7.5, 10.5), 12, None, [(.12, .155, .05), (.10, .14, .045), (.15, .165, .045)])
    if k % 3 == 0:
        o = -5.1; x, y, z = PUL.pt(t + 5, o)
        if not prJ.contains(Point(x, y)): lampa(x, y, PUL.kat(t) + math.pi / 2, 8.2, (1, .70, .40) if k % 2 else (1, .76, .48), 5200, 1.5)
    t += 11.5; k += 1
for t in np.arange(40, LIS.L - 4, 30): x, y, z = LIS.pt(LIS.L - t, 5.9); lampa(x, y, LIS.kat(20) - math.pi / 2, 6.5, (1, .72, .42), 3400, .9)
for t in np.arange(78, PUL.L - 160, 6.0):      # rów z polnymi kamieniami przy przepustach
    t = float(t); p = Point(PUL.pt(t, 5.2)[:2])
    if prJ.contains(p):
        if not prJ.contains(Point(PUL.pt(t + 6, 5.2)[:2])) or not prJ.contains(Point(PUL.pt(t - 6, 5.2)[:2])):
            for _ in range(9): x, y, z = PUL.pt(t + R.uniform(-.7, .7), 5.2 + R.uniform(-.8, .8)); r = R.uniform(.10, .22); tube('plaster', [(x, y, z - .05), (x, y, z + r * .6), (x, y, z + r)], [r, r * .8, r * .2], tuple(v * R.uniform(.7, 1.1) for v in KAM), 6, .3)
for s, o in ((1, 13.6), (-1, 12.6)):      # ogrodzenia posesji
    t = 80
    while t < PUL.L - 160:
        d = R.uniform(14, 24); a, b = PUL.pt(t, s * o)[:2], PUL.pt(t + d, s * o)[:2]; l = LineString([a, b]); rr = R.random()
        if not l.intersects(ZJ) and not l.intersects(DB) and not (1000 < 0): (szpaler(a, b, 2.0, 1.25, .65) if rr < .3 else siatka(a, b, 1.4, d=3.2) if rr < .38 else pret(a, b, 1.35, (.16, .12, .10), .19) if rr < .72 else None)
        t += d + R.uniform(2, 9)
tz = ZEB[-1]      # przejście przy Pogodnej: sygnalizator na wygiętym wysięgniku i znak D-6
for s in (-1, 1):
    x, y, z = PUL.pt(tz + s * 2.9, s * -4.7); a = PUL.kat(tz) + (math.pi / 2 if s > 0 else -math.pi / 2)
    with ramka(x, y, z, a):
        tube('metal', [(0, 0, -.2), (0, 0, 4.2), (.25, 0, 5.1), (1.0, 0, 5.6), (2.9, 0, 5.75)], [.085, .07, .06, .05, .045], (1.1, .85, .12), 8, .4)
        for px, pz in ((2.6, 5.0), (.16, 2.6)): box('metal', px - .14, px + .14, -.13, .13, pz - .5, pz + .45, (.03, .03, .035), dens=.4); [tube('glow', [(px, sy * .135, pz + dzz), (px, sy * .15, pz + dzz)], [.09, .02], c + (m,), 10, 0) for sy in (-1, 1) for dzz, c, m in ((.28, (1, .1, .05), .03), (0, (1, .6, .08), .9), (-.30, (.1, 1, .5), .03))]
        for sy in (-1, 1): obraz('d6', [(-.33 if sy < 0 else .33, sy * .05, 3.0), (.33 if sy < 0 else -.33, sy * .05, 3.0), (.33 if sy < 0 else -.33, sy * .05, 3.66), (-.33 if sy < 0 else .33, sy * .05, 3.66)], (0, sy, 0), 'znak', (1.3, 1.3, 1.3))
        light((2.4, 0, 5.4), (0, 0, -1), .4, .4, (.9, .95, 1), 900)
def przystanek(t, s):
    x, y, z = PUL.pt(t, s * 6.6); a = PUL.kat(t) + (0 if s > 0 else math.pi)      # +y układu: od jezdni
    with ramka(x, y, z + .1, a):
        for u in (-2.0, 2.0): [box('metal', u - .04, u + .04, v - .04, v + .04, 0, 2.4, (.14, .15, .16), dens=.4) for v in (.6, 1.9)]
        box('metal', -2.35, 2.35, .3, 2.1, 2.4, 2.5, (.16, .17, .18), dens=.5); q('metal', [(-2, 1.92, .35), (2, 1.92, .35), (2, 1.92, 2.2), (-2, 1.92, 2.2)], (0, -1, 0), (.40, .45, .46), dens=.5); q('metal', [(-2, 1.94, .35), (2, 1.94, .35), (2, 1.94, 2.2), (-2, 1.94, 2.2)], (0, 1, 0), (.40, .45, .46), dens=.4); box('deck', -1.5, 1.5, 1.45, 1.85, .42, .48, (2, 1.4, 1.0), dens=.6); [box('metal', u - .04, u + .04, 1.5, 1.8, 0, .42, (.2, .2, .2), dens=.3) for u in (-1.2, 1.2)]
        obraz('rozk', [(1.0, 1.90, 1.3), (1.8, 1.90, 1.3), (1.8, 1.90, 1.8), (1.0, 1.90, 1.8)], (0, -1, 0), 'znak', (1.2, 1.2, 1.2)); box('glow', -1.2, 1.2, 1.1, 1.16, 2.37, 2.395, (1, .92, .78, .9), dens=0); light((0, 1.1, 2.33), (0, 0, -1), 2.2, .1, (1, .9, .74), 330)
        tube('metal', [(-3.2, 0, -.2), (-3.2, 0, 2.9)], .035, STAL, 6, .3); [obraz('bus', [(-3.2 - sy * .26, sy * .045, 2.3), (-3.2 + sy * .26, sy * .045, 2.3), (-3.2 + sy * .26, sy * .045, 2.82), (-3.2 - sy * .26, sy * .045, 2.82)][::-1], (0, sy, 0), 'znak', (1.3, 1.3, 1.3)) for sy in (-1, 1)]
przystanek(tP(1226), -1); przystanek(tP(1018), 1); przystanek(tP(214), -1); przystanek(tP(123), 1)
x, y, z = PUL.pt(tP(1201), 5.6); tube('metal', [(x, y, z), (x, y, z + .5), (x, y, z + .52), (x, y, z + .8), (x, y, z + .92)], [.09, .09, .13, .12, .03], (.85, .08, .05), 8, .5); tube('metal', [(x - .18, y, z + .62), (x + .18, y, z + .62)], .05, (.85, .08, .05), 7, .3)
for t in np.arange(120, PUL.L - 200, 170): x, y, z = PUL.pt(float(t), 4.6); znak(x, y, PUL.kat(t) - math.pi / 2, [('d1', .6, .64)], 2.0)
OBI = [AUTO5]
def zaparkuj(x, y, a, t=None, c=None): OBI.append(dict(t=t or R2.choice(['hatch', 'suv', 'kombi']), p=[round(x, 3), round(y, 3), round(g1(x, y) + .02, 3)], a=round(a, 4), c=[round(v, 4) for v in (c or R2.choice(LAKIERY))])); auto_bryla(x, y, g1(x, y) + .02, a, c, None, False)
zaparkuj(-291, 1246.5, 1.2, 'suv'); zaparkuj(-243, 1232, 2.8, 'kombi')
for t in (150, 330, 520, 760, 930):
    x, y, z = PUL.pt(t, 16.5)
    if not DB.contains(Point(x, y)): zaparkuj(x, y, PUL.kat(t) + R2.uniform(-.2, .2))
# las i drzewa po wschodniej stronie Pułtuskiej i na widnokręgu
los7 = random.Random(9)
for _ in range(260):
    t = los7.uniform(560, PUL.L - 40); s = -1 if los7.random() < .75 else 1; o = los7.uniform(17, 48); x, y, z = PUL.pt(t, s * o); p = Point(x, y)
    if DB.buffer(2).contains(p) or prJ.contains(p) or (s > 0 and y > 1110) or TWAR.buffer(2).contains(p): continue
    if los7.random() < .4: swierk(x, y, z, los7.uniform(8, 13))
    else: drzewo(x, y, z, los7.uniform(8, 13), 8)
