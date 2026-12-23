"""Molo z wejściem schodami i podjazdem, uchylne trapy, pływająca kładka i południowy pomost z drugim wyjazdem na brzeg; wyposażenie plaży (wykonywany przez serock.py). Układ ze zdjęcia satelitarnego, wygląd ze zdjęć."""
MZ = float(H[-1]); BIEL = (1.6, 1.6, 1.62); KOMP, BELKA, OCYNK, BETO = (2.0, 1.62, 1.42), (.85, .62, .52), (.50, .53, .56), (.62, .61, .58); CIEPL = (1, .74, .42)
WX0, WX1 = tr.WX; oy = lambda x: float(np.interp(x, P[-60:, 0], P[-60:, 1])); Y0 = oy(288); YN, YD, YS = Y0 + 2.85, Y0 - .6, Y0 - 2.85; Z0 = float(tr.HG[-40]); zr = lambda x: float(np.interp(x, [WX0, WX1], [Z0, MZ]))
xk = P[-1][0]; xp = P[idx(LEN - 6.2)][0]; XE = xk + 2; ye, yf = oy(xk) - 2.85, oy(xk) + 2.85
GX0, GX1 = 305.0, 308.0; PZ, SZ_ = .5, 1.6; GN, GS = (224.0, 218.0), (200.0, 194.0); SX0, SX1 = 288.0, 292.0; PSY = (191.0, 194.0); SR = g1(SX0 - .4, 192.5)
# --- powierzchnie do jazdy: (obrys, wysokość) ---
DECKI = [(sbox(WX0, Y0 - 3, xp + .5, Y0 + 3), lambda x, y: np.interp(x, [WX0, WX1], [Z0, MZ])), (sbox(xp, 224, XE, 242), lambda x, y: 0 * x + MZ), (sbox(GX0, GN[1], GX1, 224), lambda x, y: np.interp(y, [GN[1], GN[0]], [PZ, MZ])), (sbox(GX0, GS[0], GX1, GN[1]), lambda x, y: 0 * x + PZ),
         (sbox(GX0, GS[1], GX1, GS[0]), lambda x, y: np.interp(y, [GS[1], GS[0]], [SZ_, PZ])), (sbox(303, 188, 313, 194), lambda x, y: 0 * x + SZ_), (sbox(SX0, *[PSY[0]], 303, PSY[1]), lambda x, y: np.interp(x, [SX0, SX1], [SR, SZ_]))]
def porecz(p, z=None, krok=1.5):
    """biała barierka molo: słupki i trzy deski"""
    for a, b in zip(p, p[1:]):
        d = math.dist(a[:2], b[:2]); n = max(1, round(d / krok)); za, zb = (a[2], b[2]) if len(a) > 2 else (z, z)
        with na_krawedzi(a[:2], b[:2], 0):
            y = lambda t: d * (1 - t); zt = lambda t: za + (zb - za) * t
            for k in range(n + 1): t = k / n; box('plaster', SW - .05, SW + .05, y(t) - .05, y(t) + .05, zt(t) - .25, zt(t) + 1.05, BIEL, dens=.5)
            for h, w in ((.3, .13), (.65, .13), (1.05, .06)):
                for sx, n_ in ((-.07, -1), (-.03, 1)): q('plaster', [(SW + sx, 0, zb + h), (SW + sx, d, za + h), (SW + sx, d, za + h + w), (SW + sx, 0, zb + h + w)], (n_, 0, 0), BIEL, dens=.6)
                q('plaster', [(SW - (.09 if h > 1 else .07), 0, zb + h + w), (SW - (.09 if h > 1 else .07), d, za + h + w), (SW + (.09 if h > 1 else -.03), d, za + h + w), (SW + (.09 if h > 1 else -.03), 0, zb + h + w)], (0, 0, 1), BIEL, dens=.6)
def deskiy(x0, x1, y0, y1, f, sk=.145, c=KOMP, wz='x'):
    """pokład z desek kompozytowych; wz = kierunek, w którym biegną deski, f(u) = wysokość w poprzek desek"""
    u0, u1 = (y0, y1) if wz == 'x' else (x0, x1); n = max(1, round((u1 - u0) / sk)); w = (u1 - u0) / n
    for k in range(n):
        a, b = u0 + k * w, u0 + (k + 1) * w - .008; g_ = rnd_(.86, 1.14); v = [(x0, a, f(a)), (x1, a, f(a)), (x1, b, f(b)), (x0, b, f(b))] if wz == 'x' else [(a, y0, f(a)), (b, y0, f(b)), (b, y1, f(b)), (a, y1, f(a))]
        q('deck', v, (0, 0, 1), tuple(t * g_ for t in c), uv=[(p[1] / 2, p[0] / 2) if wz == 'x' else (p[0] / 2, p[1] / 2) for p in v], dens=.55)
rnd_ = lambda a, b: R.uniform(a, b)
def pomost(x0, x1, y0, y1, z, gr=.35, pale=True):
    for a in np.arange(x0, x1, 3):
        for b in np.arange(y0, y1, 3): a2, b2 = min(a + 3, x1), min(b + 3, y1); q('deck', [(a, b, z), (a2, b, z), (a2, b2, z), (a, b2, z)], (0, 0, 1), KOMP, uv=[(b / 2, a / 2), (b / 2, a2 / 2), (b2 / 2, a2 / 2), (b2 / 2, a / 2)])
    box('plaster', x0, x1, y0, y1, z - gr, z - .02, (.55, .55, .55), 'u', dens=.4)
    if pale: [tube('plaster', [(a, b, -1.5), (a, b, z - gr)], .28, (.75, .75, .75), 8, .4) for a in np.arange(x0 + 1, x1, 4) for b in (y0 + .8, y1 - .8)]
def podpora(x, y, z, dl=0, os_='y'):
    """betonowe słupy z oczepem"""
    a, b = (.3, dl / 2 + .35) if os_ == 'y' else (dl / 2 + .35, .3); box('plaster', x - a, x + a, y - b, y + b, z - .75, z - .32, BETO, dens=.5)
    for s in ((-1, 1) if dl else (0,)): u, v = (0, s * dl / 2) if os_ == 'y' else (s * dl / 2, 0); box('plaster', x + u - .25, x + u + .25, y + v - .25, y + v + .25, -1.4, z - .75, tuple(k * .85 for k in BETO), 'ud', dens=.5)
# ================= molo: schody, podjazd, pokład, głowica =================
n_ = 6; ds = (WX1 - WX0) / n_
for k in range(n_):
    a = WX0 + k * ds; z = Z0 + (MZ - Z0) * (k + .75) / n_; q('deck', [(a + .08, YD, z - .17), (a + .08, YN, z - .17), (a + .08, YN, z), (a + .08, YD, z)], (-1, 0, 0), tuple(v * .25 for v in KOMP), dens=.6)
    for j in range(4): e = a - .02 + j * (ds + .06) / 4; g_ = rnd_(.95, 1.2); box('deck', e, e + (ds + .06) / 4 - .012, YD, YN, z - .045, z, tuple(v * g_ * 1.15 for v in KOMP), dens=.6)
deskiy(WX0 - .25, WX1, YS, YD, lambda x: zr(x) + (.0 if x > WX0 else -.02), .16, KOMP, 'y')
for y in (YS, YN, YD): q('deck', [(WX0, y, Z0 - .5), (WX1, y, Z0 - .6), (WX1, y, MZ - .02), (WX0, y, Z0 - .01)], (0, 1 if y > Y0 else -1, 0), BELKA, dens=.5); q('deck', [(WX0, y, Z0 - .5), (WX1, y, Z0 - .6), (WX1, y, MZ - .02), (WX0, y, Z0 - .01)], (0, -1 if y > Y0 else 1, 0), BELKA, dens=.5)
i0 = int(np.nonzero(P[:, 0] < WX1)[0][-1]) + 1; yb = lambda k, s: rog(k, s * (HW[k] + .02)); iE = idx(LEN - 6.2)
porecz([(WX0 + .05, YN, Z0), (WX1, YN, MZ)]); porecz([(WX0 + .05, YS, Z0), (WX1, YS, MZ)]); porecz([(WX0 + .05, YD, Z0), (WX1 + .3, YD, MZ)])
L_, R_ = [[(WX1, (YS, 0, YN)[1 - s], MZ)] + [rog(k, s * (HW[k] + .02)) for k in list(range(i0 + 4, iE, 6)) + [iE]] for s in (-1, 1)]; porecz(L_); porecz(R_)
for a, b in zip(range(i0, N - 1, 6), list(range(i0 + 6, N - 1, 6)) + [N - 1]):
    for s in (-1, 1): q('deck', [rog(a, s * HW[a], -.01), rog(b, s * HW[b], -.01), rog(b, s * HW[b], -.34), rog(a, s * HW[a], -.34)], (0, 1 if s < 0 else -1, 0), BELKA, dens=.4)
for x in (290.4, 294.6, 298.8): podpora(x, oy(x), MZ, 4.2)
deskiy(xp, XE, 224, ye, lambda y: MZ, .29); deskiy(xp, XE, yf, 242, lambda y: MZ, .29); deskiy(xk, XE, ye, yf, lambda y: MZ, .29); box('plaster', xp, XE, 224, 242, MZ - .34, MZ - .02, tuple(v * .8 for v in BETO), 'u', dens=.4)
for y in (225.2, 230, 236, 240.8): podpora((xp + XE) / 2, y, MZ, 5.6, 'x')
porecz([(xp, ye - .05), (xp, 224), (GX0 - .1, 224)], MZ); porecz([(GX1 + .1, 224), (XE, 224), (XE, 242), (xp, 242), (xp, yf + .05)], MZ)
# ================= trapy, pływająca kładka, południowy pomost =================
def trap(yg, yd, zg):
    """uchylny trap: deski, stalowa rama, kratownicowe poręcze, kółko i blacha ryflowana na pływaku"""
    sg = 1 if yd > yg else -1; L = abs(yd - yg); f = lambda y: zg + (PZ - zg) * abs(y - yg) / L + .03; deskiy(GX0 + .12, GX1 - .12, *sorted((yg, yd)), f, .16, tuple(v * 1.1 for v in KOMP)); pt_ = lambda x, t, h: (x, yg + sg * L * t, zg + (PZ - zg) * t + h)
    for x in (GX0 + .08, GX1 - .08):
        tube('metal', [pt_(x, 0, -.08), pt_(x, 1, -.05)], .07, OCYNK, 6, .4); tube('metal', [pt_(x, .015, .0), pt_(x, .0, .85), pt_(x, .03, .98), pt_(x, .97, .98), pt_(x, 1.02, .88), pt_(x, 1.02, .5), pt_(x, .99, .42), pt_(x, .02, .42)], .035, OCYNK, 7, .4)
        z_ = [0, .14, .3, .46, .62, .78, .94]; [tube('metal', [pt_(x, a, 0 if k % 2 == 0 else .97), pt_(x, b, .97 if k % 2 == 0 else 0)], .028, OCYNK, 6, .35) for k, (a, b) in enumerate(zip(z_, z_[1:]))]; tube('metal', [(x - .05, yd, PZ + .08), (x + .05, yd, PZ + .08)], .085, (.03, .03, .03), 9, .4)
    box('metal', GX0 + .25, GX1 - .25, *sorted((yd - sg * .1, yd + sg * .9)), PZ + .005, PZ + .02, (.62, .64, .66), 'd', dens=.8)
_od = len(Q); trap(224.0, 218.0, MZ); trap(194.0, 200.0, SZ_)
A0, A1_ = 198.6, 219.4; deskiy(GX0, GX1, A0, A1_, lambda y: PZ, .145)
for x in (GX0, GX1): s = -1 if x == GX0 else 1; box('deck', *sorted((x, x + s * .14)), A0, A1_, PZ - .3, PZ + .03, BELKA, dens=.6); [tube('metal', [(x + s * .07, y - .16, PZ + .05), (x + s * .07, y - .1, PZ + .13), (x + s * .07, y + .1, PZ + .13), (x + s * .07, y + .16, PZ + .05)], .025, (.3, .31, .32), 5, .3) for y in (203, 208.5, 214)]
for y in (A0, A1_): box('deck', GX0, GX1, y - .07, y + .07, PZ - .3, PZ + .02, BELKA, dens=.5)
for y in np.arange(A0 + .3, A1_ - 2, 3.6): box('plaster', GX0 + .1, GX1 - .1, float(y), float(y) + 2.3, -.4, PZ - .06, (.95, .62, .42), 'ud', dens=.5)
for a in (211.5, 212.6, 213.7): [box('plaster', u, u + .98, a, a + 1.06, .02, PZ - .06, (1.35, 1.34, 1.28), 'd', dens=.6) for u in (301.7, 302.75, 303.8)]      # biały pływak z modułów
x, y = GX0 - .1, 216.4; tube('metal', [(x, y, PZ - .3), (x, y, PZ + 2.9)], .03, OCYNK, 6, .4); box('plaster', x - .3, x + .3, y - .025, y + .025, PZ + 2.2, PZ + 3.0, (1.6, 1.6, 1.55), dens=1)
for s in (-1, 1):
    with ramka(x, y + s * .026, PZ + 2.6, s * math.pi / 2): [box('plaster', 0, .004, *k, (1.4, .05, .04), 'l', dens=1) for k in ((-.3, .3, .34, .4), (-.3, .3, -.4, -.34), (-.3, -.25, -.4, .4), (.25, .3, -.4, .4))]; napis3d('P', .004, 0, .55, (.04, .04, .04), False)
for t in (-1, 1): tube('metal', [(304.6, 198.8, .3), (302.6, 196.6, -.05)] if t < 0 else [(308.3, 219, .3), (309.6, 222, -.05)], .03, (.22, .13, .09), 5, .3)
DYN.append(dict(t='most', od=_od, do=len(Q))); deskiy(SX0 - .2, SX1, *PSY, lambda x: float(np.interp(x, [SX0, SX1], [SR, SZ_])), .16, KOMP, 'y'); deskiy(SX1, 303, *PSY, lambda x: SZ_, .16, KOMP, 'y'); deskiy(303, 313, 188, 194, lambda x: SZ_, .16, KOMP, 'y'); box('plaster', 303, 313, 188, 194, SZ_ - .34, SZ_ - .02, tuple(v * .8 for v in BETO), 'u', dens=.4)
for y, s in ((PSY[0], -1), (PSY[1], 1)): q('deck', [(SX0, y, SR - .4), (SX1, y, SZ_ - .34), (SX1, y, SZ_ - .01), (SX0, y, SR - .01)], (0, s, 0), BELKA, dens=.5); q('deck', [(SX1, y, SZ_ - .34), (303, y, SZ_ - .34), (303, y, SZ_ - .01), (SX1, y, SZ_ - .01)], (0, s, 0), BELKA, dens=.5)
for x in (292.4, 296, 299.6): podpora(x, 192.5, SZ_, 1.8)
for x in (304.2, 308, 311.8): podpora(x, 191, SZ_, 4.4)
porecz([(SX0 + .1, PSY[1], SR), (SX1, PSY[1], SZ_), (303, PSY[1], SZ_), (GX0 - .1, 194, SZ_)]); porecz([(SX0 + .1, PSY[0], SR), (SX1, PSY[0], SZ_), (303, PSY[0], SZ_), (303, 188, SZ_), (313, 188, SZ_), (313, 194, SZ_), (GX1 + .1, 194, SZ_)])
# ================= światło, neony, banery =================
def biala_lampa(x, y, z, c=CIEPL, moc=900):
  with ramka(x, y, z), czesc('lampa', h=5.1, sw=(0, 0, 4.7)): x = y = z = 0; tube('metal', [(x, y, z), (x, y, z + .03), (x, y, z + .05), (x, y, z + .1), (x, y, z + 1.2), (x, y, z + 4.8)], [.17, .17, .11, .085, .08, .045], (.95, .95, .95), 9, .5); tube('metal', [(x, y, z + 4.93), (x, y, z + 4.96), (x, y, z + 5.03), (x, y, z + 5.08)], [.36, .40, .26, .04], (.95, .95, .95), 14, .4); tube('glow', [(x, y, z + 4.93), (x, y, z + 4.86), (x, y, z + 4.8)], [.3, .28, .06], c + (1.2,), 10, 0); light((x, y, z + 4.7), None, .2, .2, c, moc)
for x, y, z_ in ((305.2, 193.6, SZ_), (303.1, 191.0, SZ_), (295.5, 194.12, SZ_)): light((x, y, z_ + 3.2), (0, 0, -1), .5, .5, CIEPL, 260)      # odbite światło lamp na pomostach
for y in (227, 238): light((304.4, y, MZ + 4.6), (0, 0, -1), .8, .8, CIEPL, 420)
for y in (202, 208.5, 215): light((306.5, y, PZ + 3.4), (0, 0, -1), .6, .6, CIEPL, 200)
for x, y in ((WX1 + .5, YN + .2), (WX1 + .5, YS - .2)): biala_lampa(x, y, MZ)
for y in (oy(xk) - 3.1, oy(xk) + 3.1): biala_lampa(XE + .2, y, MZ)
biala_lampa(312.8, 188.3, SZ_, CIEPL, 700); biala_lampa(292.2, 194.25, SZ_, CIEPL, 700)
_od = len(Q)
for x, y, z in ((GX0 - .1, 203.4, PZ), (GX1 + .1, 209, PZ), (GX0 - .1, 215, PZ), (GX1 + .1, 217.6, PZ)): tube('metal', [(x, y, z - .2), (x, y, z + .62), (x, y, z + .64)], [.05, .05, .08], (.05, .05, .055), 8, .4); tube('glow', [(x, y, z + .64), (x, y, z + .76)], .06, CIEPL + (1.0,), 8, 0); tube('metal', [(x, y, z + .76), (x, y, z + .8)], [.09, .02], (.05, .05, .055), 8, .3); light((x, y, z + .72), None, .08, .08, CIEPL, 60)      # niskie lampki prowadzą po kładce
DYN.append(dict(t='most', od=_od, do=len(Q)))
for x, y, i_s, w, zz in ((XE - .2, 239.6, 0, 1.35, .5), (XE - .2, oy(xk), 16, 3.2, 1.9)):
    m_ = SIGNS[i_s]; h = w / m_['asp']; u0, v0, u1, v1 = m_['uv']
    for n_ in (-1, 1): a, b = (y + w / 2, y - w / 2) if n_ < 0 else (y - w / 2, y + w / 2); q('sign', [(x + n_ * .1, a, MZ + zz), (x + n_ * .1, b, MZ + zz), (x + n_ * .1, b, MZ + zz + h), (x + n_ * .1, a, MZ + zz + h)], (n_, 0, 0), (1, .2, 0), [(u0, v1), (u1, v1), (u1, v0), (u0, v0)], dens=0)
    light((x - .3, y, MZ + zz + h / 2), (-1, 0, -.2), w, h, SRGB(m_['avg']), w * h * 110)
    if i_s == 0: box('metal', x - .09, x + .09, y - w / 2 - .05, y + w / 2 + .05, MZ + zz - .05, MZ + zz + h + .05, (.1, .1, .11), 'lr', dens=.4)
    for s in (-.4, .4): box('metal', x - .05, x + .05, y + s * w - .05, y + s * w + .05, MZ, MZ + zz + .1, (.1, .1, .11), dens=.4)
def baner(xs, dl, linie_, kol, tlo=(1.55, 1.56, 1.6)):
    y = oy(xs) - 2.97
    with ramka(xs, y, MZ, -math.pi / 2):
        box('plaster', -.01, .015, -dl / 2, dl / 2, .18, 1.0, tlo, dens=1.2); [napis3d(t, .02, z_, h, kol, False) for t, z_, h in linie_]
        for s in (-1, 1): tube('metal', [(0, s * dl / 2, .95), (-.08, s * (dl / 2 + .12), 1.05)], .008, (.2, .2, .2), 4, .1)
baner(298.0, 4.8, [('Rejsy po Narwi', .78, .27), ('i Jeziorze Zegrzyńskim', .42, .27)], (.04, .13, .55)); baner(293.0, 3.6, [('Zapraszamy do Izby Pamięci', .82, .185), ('i Tradycji Rybackich w Serocku', .59, .185), ('ul. św. Wojciecha 1', .34, .17)], (.75, .10, .08))
for x, y, a in ((xp + .02, 227, math.pi), (296.5, PSY[1] + .08, math.pi / 2)):      # koła ratunkowe
    with ramka(x, y, MZ if y > 220 else SZ_, a): [tube('plaster', [(.06, .27 * math.cos(t), .72 + .27 * math.sin(t)) for t in np.linspace(k * math.pi / 2, (k + 1) * math.pi / 2, 5)], .06, (1.5, .16, .04) if k % 2 else (1.6, 1.6, 1.55), 7, .7) for k in range(4)]
# ================= plaża: palisada, betonowe ławki, kosze, maszty, siatkówka, boje, grążele =================
def palisada(p, h=.34):
    for a, b in odcinki(p, .24): z = g1(*a); g_ = rnd_(.85, 1.12); box('plaster', a[0] - .11, a[0] + .11, a[1] - .11, a[1] + .11, z - .5, z + h * .4 + rnd_(0, .015), tuple(v * g_ for v in (.95, .72, .6)), 'd', dens=.35)
palisada([(285.3, YN + .4), (276, 236.9), (264, 237.6), (250, 238.4)]); palisada([(285.4, YS - .4), (283.6, 226.5), (283.2, 219), (283.4, 211), (284.6, 204.5), (286.3, 198), (287.4, 194.6)])
def lawab(x, y, a, dl=2.0, c=(.85, .32, .26)):
    with ramka(x, y, g1(x, y), a): [box('plaster', -.25, .25, *sorted((s * (dl / 2 - .3), s * dl / 2)), -.1, .46, BETO, 'd', dens=.7) for s in (-1, 1)]; [box('deck', -.23 + k * .12, -.13 + k * .12, -dl / 2 + .05, dl / 2 - .05, .46, .5, tuple(v * 1.4 for v in c), dens=.6) for k in range(4)]
def koszb(x, y):
    z = g1(x, y)
    with czesc('kosz', (x, y - .24, z), (x, y + .24, z), .9, w=.5): [box('deck', x - .24 + k * .12, x - .14 + k * .12, y - .26, y + .26, z + .06, z + .85, (.8, .42, .3), dens=.4) for k in range(4)]; box('plaster', x - .28, x + .28, y - .22, y + .22, z, z + .88, (.75, .66, .55), 'd', dens=.5); box('metal', x - .2, x + .2, y - .16, y + .16, z + .88, z + .9, (.02, .02, .02), dens=.3)
for x, y, a in ((281.6, 236.0, math.pi / 2), (279.2, 236.1, math.pi / 2), (275.4, 236.3, math.pi / 2), (273.0, 236.4, math.pi / 2), (266, 236.8, math.pi / 2), (282.4, 217.5, 0), (282.4, 208, .1)): lawab(x, y, a)
for x, y in ((283.7, 236.0), (277.3, 236.2), (270.6, 236.6), (282.5, 220), (282.7, 205.6)): koszb(x, y)
def maszt(x, y, h, kol=None):
    z = g1(x, y); tube('plaster', [(x, y, z - .2), (x, y, z + .05), (x, y, z + h * .5), (x, y, z + h)], [.07, .065, .055, .035], (1.5, 1.5, 1.5), 9, .5); box('plaster', x - .3, x + .3, y - .3, y + .3, z - .2, z + .12, BETO, 'd', dens=.4)
    if kol:
        for k in range(6): u, v = k / 6, (k + 1) / 6; f = lambda t, b: (x + .05 + 1.05 * t, y + .12 * math.sin(t * 7) * t, z + h - .15 - .55 * t - b * (.75 - .1 * t)); [q('plaster', [f(u, 1), f(v, 1), f(v, 0), f(u, 0)], (0, s, 0), kol, dens=.7) for s in (-1, 1)]
for y, c in ((206.4, (1.5, 1.5, 1.5)), (210.6, (.04, .22, .9)), (214.8, (1.5, 1.5, 1.5))): maszt(284.5, y, 7.5, c); light((283.9, y, g1(283.9, y) + .15), (.12, 0, 1), .25, .1, (1, .92, .8), 90)
maszt(285.4, YN + 1.0, 6.4, (1.4, .05, .05))
for x, y in ((277, 247), (276, 262)):      # czerwone flagi ratowników
    z = g1(x, y); tube('metal', [(x, y, z), (x, y, z + 2.6), (x + .25, y, z + 3.3), (x + .7, y, z + 3.45)], .02, (.3, .3, .3), 5, .3)
    for s in (-1, 1): q('plaster', [(x + .02, y, z + .9), (x + .55, y, z + 1.2), (x + .72, y, z + 3.4), (x + .1, y, z + 3.0)], (0, s, 0), (1.2, .04, .08), dens=.8)
ZOL = (1.6, 1.05, .04)
for cx, cy, a in ((262, 251, .15),):      # siatkówka plażowa
    with ramka(cx, cy, g1(cx, cy), a):
        for s in (-1, 1): tube('metal', [(0, s * 4.6, -.2), (0, s * 4.6, 2.6)], .055, OCYNK, 7, .4); box('plaster', -.012, .012, *sorted((s * 4.1, s * 4.18)), 1.45, 2.4, ZOL, dens=.8); [tube('metal', [(0, s * 4.6, h), (0, s * 4.1, h)], .006, (.7, .7, .7), 3, .1) for h in (1.48, 2.38)]
        for h in (1.42, 2.36): box('plaster', -.012, .012, -4.18, 4.18, h, h + .07, ZOL, dens=.8)
        for u in np.arange(-4.1, 4.1, .2): tube('metal', [(0, float(u), 1.48), (0, float(u), 2.38)], .004, (.1, .1, .1), 3, .08)
        for h in np.arange(1.6, 2.35, .15): tube('metal', [(0, -4.1, float(h)), (0, 4.1, float(h))], .004, (.1, .1, .1), 3, .08)
        light((-2.2, 0, 3.5), (.4, 0, -1), .4, .4, CIEPL, 160)
def boje(p):
    for k, (a, b) in enumerate(odcinki(p, 1.15)): c = (1.4, .1, .06) if k % 4 == 0 else (1.5, 1.5, 1.45) if k % 4 == 2 else None; t = math.atan2(b[1] - a[1], b[0] - a[0]); r = .13 if k % 4 == 0 else .07; u = (math.cos(t) * .16, math.sin(t) * .16); c and tube('plaster', [(a[0] - u[0], a[1] - u[1], .05), (a[0] - u[0] * .9, a[1] - u[1] * .9, .05), (a[0] + u[0] * .9, a[1] + u[1] * .9, .05), (a[0] + u[0], a[1] + u[1], .05)], [.01, r, r, .01], c, 7, .6); tube('metal', [(*a, .02), (*b, .02)], .012, (.6, .58, .5), 3, .1)
boje([(285.5, 245.5), (300, 246), (314, 247), (315, 264), (314, 283), (283.5, 284)]); boje([(284.2, 250.5), (292.5, 250), (293.5, 261), (283.2, 262)])
def grazele(cx, cy, rx, ry, n):
    for _ in range(n):
        t, r = rnd_(0, 6.283), math.sqrt(rnd_(0, 1)); x, y = cx + rx * r * math.cos(t), cy + ry * r * math.sin(t)
        if not tr.WODA.buffer(-.6).contains(Point(x, y)) or any(d_.buffer(.35).contains(Point(x, y)) for d_, _ in DECKI[2:5]): continue
        s, a, z = rnd_(.13, .27), rnd_(0, 6.28), rnd_(.012, .03); e = [(x + s * math.cos(a + k * 1.0), y + s * .92 * math.sin(a + k * 1.0), z) for k in range(6)]; g_ = rnd_(.7, 1.25); c = tuple(v * g_ for v in R.choice([(.62, .85, .28), (.8, .9, .32), (.5, .72, .25)])); q('grass', [e[0], e[1], e[2], e[3]], (0, 0, 1), c, dens=.5); q('grass', [e[0], e[3], e[4], e[5]], (0, 0, 1), c, dens=.5)
        if R.random() < .1: tube('plaster', [(x, y, .03), (x, y, .08), (x, y, .11)], [.02, .05, .02], (1.6, 1.2, .1), 5, .3)
grazele(297.5, 209, 6.5, 8, 520); grazele(296, 226, 5, 3.4, 170); grazele(296, 241, 6, 3, 200); grazele(290, 287, 8, 6, 260); grazele(316, 200, 5, 9, 220)
for k in range(16): x, y = 293.4 + rnd_(-1.1, 1.1), 227.6 + rnd_(-.8, .8); [tube('metal', [(x + rnd_(-.3, .3), y + rnd_(-.3, .3), -.2), (x + rnd_(-.6, .6), y + rnd_(-.6, .6), rnd_(1.0, 1.9))], [.013, .004], (.35, .42, .16), 3, .12) for _ in range(6)]      # kępa sitowia przy molo
def rower(x, y, a, c=(.12, 1.0, .12)):
    """rower wodny"""
    with ramka(x, y, max(.02, g1(x, y)), a), czesc('rower', (-1.2, 0, 0), (1.3, 0, 0), 1.1, w=1.3):
        for s in (-1, 1): tube('plaster', [(-1.3, s * .5, .3), (-1.15, s * .5, .22), (1.0, s * .5, .22), (1.45, s * .5, .4)], [.05, .22, .22, .04], (1.4, 1.35, 1.2), 8, .6); box('plaster', -.75, -.2, *sorted((s * .1, s * .68)), .5, .62, c, dens=.7); q('plaster', [(-.75, s * .1, .6), (-.75, s * .68, .6), (-.98, s * .62, 1.12), (-.98, s * .16, 1.12)], (1, 0, .3), c, dens=.7); q('plaster', [(-.8, s * .1, .6), (-.8, s * .68, .6), (-1.03, s * .62, 1.12), (-1.03, s * .16, 1.12)], (-1, 0, -.3), c, dens=.7)
        box('plaster', -1.1, 1.05, -.62, .62, .38, .5, c, dens=.7); tube('plaster', [(1.0, 0, .45), (.8, 0, .85), (.55, 0, .88)], [.16, .1, .03], c, 6, .5)
rower(288.4, 214.5, .6); rower(287.9, 218.4, .9, (1.4, .6, .04)); rower(287.6, 222, .5, (.05, .4, 1.3))
def zaglowka(x, y, a):
    lodz(x, y, a, (.75, .76, .78), 'zagl'); maszt(x, y, a)
@zaslona
def maszt(x, y, a):
    with ramka(x, y, .02, a): tube('metal', [(.4, 0, .8), (.4, 0, 9.4)], [.06, .04], (.85, .86, .88), 7, .4); tube('plaster', [(.35, 0, 1.75), (-.6, 0, 1.85), (-2.6, 0, 1.8)], [.1, .15, .07], (1.3, 1.3, 1.28), 7, .5); [tube('metal', [(.4, 0, 9.3), k], .008, (.6, .6, .62), 3, .1) for k in ((3.0, 0, .85), (-2.75, 0, .85), (.2, 1.1, .85), (.2, -1.1, .85))]
topola = lambda x, y, h: drzewo(x, y, g1(x, y), h, 46)
topola(278.5, 270.5, 15); topola(266, 283, 13); topola(256, 278, 14); topola(251, 262, 12); topola(247.8, 288, 13)
for x, y in ((262, 268), (268, 270), (274.5, 272.5), (260, 274), (258, 280)):      # słupy piłkochwytu przy boisku
    z = g1(x, y); tube('metal', [(x, y, z - .2), (x, y, z + 4.6)], .05, (.02, .20, .12), 6, .4)
# --- drewniany bulwar za plażą: pokład z desek i ciemna balustrada ---
DB = LineString([(247.7, 238.5), (247.1, 246.1), (245.2, 257.6), (241.1, 269.4), (235.5, 282)]); CB = (.42, .25, .19)
for k in range(int(DB.length / .2)):
    a, b = rowno(DB, k * .2, 1.35)[:2], rowno(DB, k * .2, -1.35)[:2]; c_, d_ = rowno(DB, k * .2 + .185, -1.35)[:2], rowno(DB, k * .2 + .185, 1.35)[:2]; g_ = rnd_(.8, 1.2); q('deck', [(*p, g1(*p) + .09) for p in (a, b, c_, d_)], (0, 0, 1), tuple(v * g_ for v in (1.25, 1.12, 1.02)), dens=.45)
for s in (-1.4, 1.4):
    w = [rowno(DB, float(t), s)[:2] for t in np.arange(0, DB.length, 1.6)]
    for a, b in zip(w, w[1:]):
        za, zb = g1(*a), g1(*b); box('deck', a[0] - .06, a[0] + .06, a[1] - .06, a[1] + .06, za - .3, za + 1.12, CB, dens=.4); [tube('deck', [(*a, za + h), (*b, zb + h)], r, CB, 4, .4) for h, r in ((1.1, .07), (.3, .045))]
        for t in np.arange(.1, 1, .13): u = [a[k] + (b[k] - a[k]) * t for k in (0, 1)]; z = za + (zb - za) * t; tube('deck', [(*u, z + .3), (*u, z + 1.05)], .025, CB, 4, .2)
for t in (3, 19, 35): x, y, a = rowno(DB, t, 2.1); lampa_b(x, y, g1(x, y), a - math.pi / 2, CIEPL)
print('molo i plaża', len(Q), flush=True)
