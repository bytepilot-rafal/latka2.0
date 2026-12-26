# Działka i otoczenie domu przy Słonecznej Polanie 9c (wykonywane przez sektor_nr9c.py): podjazd, rabaty, ogrodzenie, brama, drewniany domek, droga, sąsiedzi, brzeg lasu.
g9 = lambda a, b, d=0: g1(*hx(a, b)) + d; P9 = lambda a, b, h=0: (*hx(a, b), g9(a, b, h)); wez('sektor_polana.py', 'odl_osi')
nier = lambda P_, a, k: Polygon([(x + a * sin(y * k + x * .7), y + a * cos(x * k * 1.1 + y * .5)) for x, y in P_.exterior.segmentize(.8).coords[:-1]]).buffer(0)
OSD = LineString([hx(34, -9.55), hx(-8, -9.55)]); DROGI_G = [(OSD, 2.4)]
SZG = unary_union([nier(OSD.buffer(2.45, cap_style='flat'), .25, 1.0), Point(hx(-10, -9.2)).buffer(5.6)]).intersection(ODZ); DRO13 = OKR((-9, -5.5), (-14.5, -5.2), (-26.8, 4.4), (-27.4, 4.4), (-27.4, 11.2), (-24.6, 11.2)).difference(SZG)
PODJ = OKR((12.55, -5.45), (19.95, -5.45), (21.75, 1.9), (W + .05, 4.4), (GA0, 4.4), (GA0, 2.65), (AE - .02, 2.65), (AE - .02, .02), (12.55, .02)); WYJ = OKR((14.2, -7.6), (20.4, -7.6), (20.0, -5.45), (14.6, -5.45)).difference(SZG); OPAS = unary_union([PR(3.0, -.95, 12.6, .02), PR(-1.7, -1.75, 3.2, .4), PR(-1.7, -1.75, -.1, 5.4), PR(.1, G - .02, W, G + .62), PR(W - .02, 2.7, W + .42, G + .62)])
WEJ = PR(20.9, -5.4, 20.95, -5.35); RAB = [PR(3.6, -2.75, 12.4, -.95), PR(-12.8, -5.3, 12.4, -3.95), PR(-12.8, -3.95, -10.9, 13.5), PR(-1.5, 5.5, -.02, 12.6), PR(-.1, G + .6, 1.8, 12.6)]; RABU = unary_union([nier(r, .10, 1.6) for r in RAB]).difference(unary_union([PODJ, OPAS, DOM])).intersection(DZI)
KRZ1 = Point(hx(-5.2, 1.4)); LISCP = nier(KRZ1.buffer(1.9), .3, 1.3)      # krzew z suchymi liśćmi na trawniku
TWA = unary_union([PODJ, WYJ, OPAS, DOM, RABU]); ZOL = unary_union([nier(Point(hx(a, b)).buffer(r), .35, 1.1) for a, b, r in ((8, -3.4, 1.0), (-3, -2.6, 1.5), (-7.5, 6.5, 2.0), (-4.5, 10, 1.4), (24.5, -1.5, 1.6), (25.2, 5, 1.2), (24, 9.5, 1.5), (12, 14, 1.3), (-8.5, -2, 1.2))]).intersection(DZI).difference(unary_union([TWA, LISCP])); TRW = DZI.difference(unary_union([TWA, ZOL, LISCP]))
SUCHA = unary_union([nier(PR(-24, 13.5, -13.6, 18.6), .5, 1.1), nier(PR(-12.8, 16.3, 2.0, 18.7), .3, 1.2)]).intersection(ODZ); WOK = ODZ.difference(unary_union([DZI, SZG, DRO13, WYJ, SUCHA])); LASG = WOK.intersection(PR(-46, -26.5, 31.7, -13.2)); WOK = WOK.difference(LASG)
ukladaj(ODZ.difference(DOM.buffer(-.3)), 'grass', (.5, .5, .4), 4, .15, -.05, .05)
for P_, *r in ((SZG, 'piach', (1.12, .96, .86), 3, 1.0, .035), (DRO13, 'paving', (.70, .70, .73), 2, .8, .03, .04), (WOK, 'grass', (.86, .98, .70), 3, .7, .0, .08), (LASG, 'grass', (1.25, .92, .60), 3, .7, .0, .10), (SUCHA, 'grass', (1.30, .98, .62), 2, .8, .02, .08), (TRW, 'grass', (1.24, 1.50, .64), 2, 1.1, .015, .03), (ZOL, 'grass', (1.34, 1.50, .62), 2, 1.1, .015, .03), (LISCP.difference(TWA), 'grass', (1.26, 1.32, .60), 1.5, 1.1, .02, .05), (RABU, 'piach', (.36, .235, .185), 1.6, 1.1, .035, .06), (unary_union([PODJ, WYJ]), 'paving', (.60, .59, .60), 2, 1.6, .035, .05), (OPAS.difference(unary_union([PODJ, DOM])), 'paving', (.62, .61, .62), 1.5, 1.2, .03, .05)): ukladaj(P_.intersection(ODZ), *r)
def linia(p, r, w=.10, dz=.045, kol=BEZ, mat='tynk', h=0.):
    """pas kostek albo obrzeże wzdłuż odcinka"""
    L = math.dist(p, r); m = max(1, round(L / 1.2)); n = (-(r[1] - p[1]) / L * w / 2, (r[0] - p[0]) / L * w / 2)
    for i in range(m):
        a, b = [(p[0] + (r[0] - p[0]) * t, p[1] + (r[1] - p[1]) * t) for t in (i / m, (i + 1) / m)]; c = [(a[0] - n[0], a[1] - n[1]), (b[0] - n[0], b[1] - n[1]), (b[0] + n[0], b[1] + n[1]), (a[0] + n[0], a[1] + n[1])]; q(mat, [(*hx(*t), g9(*t) + dz + h) for t in c], (0, 0, 1), jed(kol, .94, 1.06), dens=.9)
        if h: [q(mat, [(*hx(*t), g9(*t) - .05) for t in (c[k], c[k + 1])] + [(*hx(*t), g9(*t) + dz + h) for t in (c[k + 1], c[k])], (*(EB * (c[k][1] - (a[1] + b[1]) / 2) + EA * (c[k][0] - (a[0] + b[0]) / 2)), 0), kol, dens=.4) for k in (0, 2)]
for p, r in (((12.72, -5.4), (12.72, -.1)), ((19.78, -5.4), (21.58, 1.9)), ((21.58, 1.9), (21.85, 4.3)), ((3.2, -.80), (12.6, -.80)), ((-1.55, -1.6), (3.0, -1.6)), ((3.0, -1.6), (3.2, -.80)), ((-1.55, -1.6), (-1.55, 5.3)), ((1.9, G + .5), (W, G + .5))): linia(p, r)
OBRZ = (.05, .052, .056)
for p, r in (((3.6, -2.78), (12.4, -2.78)), ((-10.9, -3.92), (12.4, -3.92)), ((-10.87, -3.9), (-10.87, 13.5)), ((-1.55, 5.6), (-1.55, 12.65)), ((-1.55, 12.65), (1.8, 12.65)), ((3.58, -2.78), (3.58, -1.0))): linia(p, r, .06, .0, OBRZ, 'tynk', .075)
for a, b, r in ((16.4, -2.3, .33), (6.0, 14.6, .28)):      # studzienki z jasnym pierścieniem
    x, y = hx(a, b); z = g1(x, y) + .042
    for r0, r1, c, dz in ((r, r + .13, (.95, .90, .80), 0), (0, r, (.16, .165, .17), .004)): [q('tynk', [(x + ra * cos(t), y + ra * sin(t), z + dz) for ra, t in ((r0, k * pi / 10), (r1, k * pi / 10), (r1, (k + 1) * pi / 10), (r0, (k + 1) * pi / 10))], (0, 0, 1), c, dens=.7) for k in range(20)]
# ================= ogrodzenie od drogi, brama do środka, furtka =================
PLOTK = (.115, .125, .145)
def krata(p, r, h=1.42, dol=0, krok=.118, z0=.18):
    """przęsło z pionowych prętów: co drugi krótki, trzy poziome profile; dol = wysokość pełnej blachy"""
    L = math.dist(p, r); a = math.atan2(r[1] - p[1], r[0] - p[0]); za, zb = g9(*p), g9(*r); x, y = hx(*p)
    with ramka(x, y, 0, KA + a):
        zz = lambda s: za + (zb - za) * s / L
        for z in (z0 + .06, z0 + .50, h - .22): [q('metal', [(0, s * .013, za + z), (L, s * .013, zb + z), (L, s * .013, zb + z + .035), (0, s * .013, za + z + .035)], (0, s, 0), PLOTK, dens=.3) for s in (-1, 1)]; q('metal', [(0, -.013, za + z + .035), (L, -.013, zb + z + .035), (L, .013, zb + z + .035), (0, .013, za + z + .035)], (0, 0, 1), PLOTK, dens=.2)
        m = max(2, round(L / krok))
        for i in range(1, m): s = L * i / m; box('metal', s - .010, s + .010, -.010, .010, zz(s) + z0, zz(s) + (h if i % 2 else z0 + .72), PLOTK, 'd', .16)
        if dol: [q('metal', [(.03, s * .006, za + z0 + .06), (L - .03, s * .006, zb + z0 + .06), (L - .03, s * .006, zb + dol), (.03, s * .006, za + dol)], (0, s, 0), PLOTK, dens=.5) for s in (-1, 1)]
def slupek(a, b, h=1.55, w=.045):
    with ramka(*P9(a, b), KA): box('metal', -w, w, -w, w, -.3, h, PLOTK, dens=.5); box('metal', -w - .008, w + .008, -w - .008, w + .008, h, h + .015, PLOTK, dens=.3)
def murek(p, r, h=.17, w=.07, kol=(.80, .76, .68)):
    L = math.dist(p, r); m = max(1, round(L / 2.4)); a = math.atan2(r[1] - p[1], r[0] - p[0])
    for i in range(m): c = [p[k] + (r[k] - p[k]) * (i + .5) / m for k in (0, 1)]; ramka_ = ramka(*P9(*c), KA + a); ramka_.__enter__(); box('plaster', -L / m / 2, L / m / 2, -w, w, -.35, h, jed(kol, .95, 1.05), 'd', .7); ramka_.__exit__()
FB = -5.5
for a0, a1 in ((-13, 11.0), (12.05, BR0), (BR1, 27.4)):
    murek((a0, FB), (a1, FB)); m = max(1, round((a1 - a0) / 2.42))
    with ogrodz():
        for i in range(m): krata((a0 + (a1 - a0) * i / m, FB), (a0 + (a1 - a0) * (i + 1) / m, FB))
        for i in range(m + 1): slupek(a0 + (a1 - a0) * i / m, FB)
with ogrodz(): krata((11.05, FB), (12.0, FB), z0=.06)
for a, h, w in ((BR0, 1.62, .06), (BR1, 1.62, .06)): slupek(a, FB, h, w)
with ramka(*P9(BR0, FB), KA): tube('metal', [(0, 0, 1.63), (0, 0, 1.68)], .05, CZARNY, 10, .4); tube('glow', [(0, 0, 1.68), (0, 0, 1.77), (0, 0, 1.80)], [.045, .045, .01], (1, .42, .05, .8), 10, 0)
with ramka(*P9(13.4, FB - .03), KA): box('metal', -.19, .19, -.16, .0, .95, 1.24, CZARNY, dens=.8); box('metal', -.15, .15, -.166, -.16, 1.15, 1.175, (.11, .11, .12), dens=.4)      # skrzynka na listy
ZW = [(*hx(BR0 + .06, FB), 1), (*hx(BR1 - .06, FB), -1)]; BM = (BR0 + BR1) / 2      # skrzydła: zawias i kierunek obrotu do środka działki
for (x, y, s), p, r, dol in ((ZW[0], (BR0 + .08, FB), (BM - .03, FB), .62), (ZW[1], (BM + .03, FB), (BR1 - .08, FB), 0)):
    with ogrodz((x, y, s)):
        krata(p, r, 1.45, dol, z0=.10); [slupek(a, FB, 1.47, .026) for a in (p[0] + .02, r[0] - .02)]
        with ramka(*P9(*(p if s > 0 else r)), KA): box('metal', *((.35, 1.35) if s > 0 else (-1.35, -.35)), .05, .13, .40, .50, CZARNY, dens=.5)      # siłownik
# siatka na betonowej podmurówce: wschód, północ (z osłoną), zachód (ciemna osłona)
MATC = (.055, .058, .065)
def oslona(p, r, h=1.5):
    L = math.dist(p, r); m = max(1, round(L / 2.4))
    for i in range(m):
        a, b = [(p[0] + (r[0] - p[0]) * t, p[1] + (r[1] - p[1]) * t) for t in (i / m, (i + 1) / m)]; n = EA * (-(b[1] - a[1])) + EB * (b[0] - a[0])
        with ogrodz(): k = los.uniform(.9, 1.1); [q('metal', [P9(*a, .20), P9(*b, .20), P9(*b, h), P9(*a, h)], (*(n * s), 0), tuple(v * k for v in MATC), dens=.7) for s in (-1, 1)]; slupek(*a, h + .06, .028)
murek((27.4, FB), (27.4, 16)); siatka(hx(27.4, FB), hx(27.4, 16), 1.5, (.20, .21, .23), 2.5); murek((27.4, 16), (-13, 16)); oslona((27.4, 16), (15.5, 16)); siatka(hx(15.5, 16), hx(-13, 16), 1.5, (.20, .21, .23), 2.5); murek((-13, 16), (-13, FB)); oslona((-13, 14.5), (-13, -4.4), 1.55); siatka(hx(-13, 16), hx(-13, 14.5), 1.5, (.20, .21, .23), 2.5)
with ramka(*P9(-12.2, -4.75), KA): box('plaster', -.34, .34, -.17, .17, -.3, .10, (.6, .6, .6), dens=.4); box('tynk', -.33, .33, -.16, .16, .10, 1.42, (1.22, 1.23, 1.22), dens=.9); box('tynk', -.36, .36, -.19, .19, 1.42, 1.47, (1.1, 1.1, 1.1), dens=.5); box('metal', -.004, .004, -.166, -.16, .14, 1.38, (.3, .3, .3), dens=.2); box('tynk', .62, 1.12, -.14, .14, -.2, .22, (.8, .8, .77), 'd', .5); box('tynk', .60, 1.14, -.16, .16, .22, .88, (1.35, 1.10, .28), dens=.9); box('metal', .86, .875, -.166, -.16, .26, .84, (.8, .62, .1), dens=.3)      # szafka elektryczna i gazowa
x, y, z = P9(26.9, -6.4); tube('metal', [(x, y, z - .3), (x, y, ZF + 6.6)], .055, STAL, 10, .5); tube('metal', [(x, y, ZF + 6.6), (x, y, ZF + 6.64)], [.06, .01], STAL, 10, .3)      # stalowy słupek z przewodem
# ================= drewniany domek w rogu =================
DB_ = (.52, .27, .20)
with ramka(*P9(25.4, 14.0), KA), ramka(0, 0, .02):
    box('paving', -1.75, 1.75, -1.7, 1.45, -.3, .0, (.8, .8, .78), 'd', .9); u0, v0, u1, v1 = ZN['elew']; KD_ = (.30, .27, .30)
    for F, n, a, b in ((*FS(-1.2), -1.5, 1.5), (*FN(1.2), -1.5, 1.5), (*FE(1.5), -1.2, 1.2), (*FW(-1.5), -1.2, 1.2)):
        kafle('elew', F, n, a, b, 0, 1.95, col=KD_, dens=.9)
        for s in (a, b): bx(F, 'metal', s - .05, s + .05, 0, 1.95, -.03, .03, DB_, dens=.5)
    for y, n in ((-1.5, -1), (1.5, 1)): [q('tynk', [(x, -1.2, 1.95), (x, 1.2, 1.95), (x, 0, 2.38), (x, 0, 2.38)], (n, 0, 0), (.20, .10, .075), dens=.7) for x in (y,)]
    for s in (-1, 1): q('plaster', [(-1.68, s * 1.42, 1.88), (1.68, s * 1.42, 1.88), (1.68, 0, 2.42), (-1.68, 0, 2.42)], (0, s * .35, 1), (.20, .205, .215), dens=1.); q('metal', [(-1.68, s * 1.42, 1.86), (1.68, s * 1.42, 1.86), (1.68, 0, 2.40), (-1.68, 0, 2.40)], (0, 0, -1), (.2, .1, .07), dens=.3); q('metal', [(-1.7, s * 1.43, 1.80), (1.7, s * 1.43, 1.80), (1.7, s * 1.43, 1.92), (-1.7, s * 1.43, 1.92)], (0, s, 0), DB_, dens=.5); [q('metal', [(x, s * 1.43, 1.80), (x, 0, 2.34), (x, 0, 2.46), (x, s * 1.43, 1.92)], (x, 0, 0), DB_, dens=.5) for x in (-1.7, 1.7)]
    F, n = FS(-1.2); [bx(F, 'metal', a, b, c, d, 0, .035, DB_, dens=.6) for a, b, c, d in ((-.78, .78, 1.72, 1.80), (-.78, -.70, .05, 1.72), (.70, .78, .05, 1.72), (-.03, .03, .05, 1.72), (-.70, -.03, .08, .16), (.03, .70, .08, .16), (-.70, -.03, .78, .86), (.03, .70, .78, .86))]
    for s in (-.365, .365): q('glass', [F(s, 1.02, .036), F(s + .15, 1.24, .036), F(s, 1.46, .036), F(s - .15, 1.24, .036)], n, (.05, 3.5 / 16, .6), [(0, 0), (.2, 0), (.2, .2), (0, .2)], (.2, .2), 0); [tube('metal', [F(s + a, 1.24 + b, .04), F(s + c, 1.24 + d, .04)], .016, DB_, 4, .4) for a, b, c, d in ((0, -.22, .15, 0), (.15, 0, 0, .22), (0, .22, -.15, 0), (-.15, 0, 0, -.22))]
    F, n = FN(1.2); q('glass', [F(-1.1, 1.05, .01), F(-.35, 1.05, .01), F(-.35, 1.55, .01), F(-1.1, 1.55, .01)], n, (.05, 3.5 / 16, .6), [(0, 0), (.7, 0), (.7, .5), (0, .5)], (.7, .5), 0); [bx(F, 'metal', a, b, c, d, 0, .03, DB_, dens=.4) for a, b, c, d in ((-1.15, -.3, 1.0, 1.05), (-1.15, -.3, 1.55, 1.6), (-1.15, -1.1, 1.05, 1.55), (-.35, -.3, 1.05, 1.55))]
# ================= rośliny =================
def hortensja(a, b, h=.95, n=9, z0=0., kol=(.33, .165, .075)):      # czwarta liczba koloru 2.6: zeschnięte
    """zimowa hortensja: cienkie łodygi i zeschnięte rude kwiatostany"""
    x, y = hx(a, b); z = g1(x, y)
    with gietkie(x, y):
        for i in range(n):
            t = i * 2.4; r = h * .42 * math.sqrt((i + .4) / n); p = (x + r * cos(t), y + r * sin(t), z + h * los.uniform(.72, 1.05) * (1 - .25 * (i / n))); tube('metal', [(x + .04 * cos(t), y + .04 * sin(t), z), (x + r * .45 * cos(t), y + r * .45 * sin(t), z + (p[2] - z) * .55), p], [.010, .007, .004], (.24, .16, .11), 4, .3); f = los.uniform(.75, 1.25); s = los.uniform(.075, .115) * (h ** .3)
            for w in ((1, 0, .4), (-.5, .87, .4), (-.5, -.87, .4), (0, 0, 1), (.4, .3, -.6)): kepa((p[0] + w[0] * s * .45, p[1] + w[1] * s * .45, p[2] + w[2] * s * .45), s, w, (*(v * f * los.uniform(.8, 1.2) for v in kol), 2.6), 'zw', (w[0] * .7, w[1] * .7, .6), None, .5)
def zielony(a, b, r, h, kol, n=34):
    krzak(*hx(a, b), r, h, kol, n, None, .12)
def badyle(a, b, h=.5, n=14, kol=(.22, .12, .07)):
    x, y = hx(a, b); z = g1(x, y)
    with gietkie(x, y): [tube('metal', [(x + .1 * cos(t), y + .1 * sin(t), z), (x + r * cos(t), y + r * sin(t), z + h * los.uniform(.6, 1.05))], [.007, .003], jed(kol, .7, 1.35), 3, .25) for t, r in [(k * 2.4, h * los.uniform(.2, .55)) for k in range(n)]]
def trawsko(a, b, h=1.5, n=26, kol=(.42, .33, .20), piora=True):
    x, y = hx(a, b); z = g1(x, y)
    with gietkie(x, y):
        for k in range(n): t = k * 2.4; r = h * los.uniform(.18, .42); H9 = h * los.uniform(.75, 1.05); tube('metal', [(x + .08 * cos(t), y + .08 * sin(t), z), (x + r * .4 * cos(t), y + r * .4 * sin(t), z + H9 * .72), (x + r * cos(t), y + r * sin(t), z + H9 * (.94 if piora else .80))], [.007, .005, .003], jed(kol, .8, 1.2), 3, .25); piora and k % 3 == 0 and kepa((x + r * cos(t), y + r * sin(t), z + H9 * .98), .11, (cos(t), sin(t), .3), (.40, .32, .24, 2.6), 'zw', (0, 0, 1), (cos(t) * .3, sin(t) * .3, 1), .3)
ROD = [(.55, .95, .32), (.45, .80, .28)]
for a, b, h, n in ((11.2, -1.75, 1.45, 13), (9.0, -1.95, .75, 8), (7.8, -1.6, 1.25, 12), (4.4, -1.85, 1.15, 13), (3.9, -2.4, .8, 8), (12.0, -2.35, .55, 5)): hortensja(a, b, h, n)
for a, b, h in ((10.2, -1.7, .55), (9.6, -2.3, .45), (8.4, -2.35, .5), (6.9, -2.2, .55), (5.4, -2.3, .45), (6.0, -1.5, .4)): badyle(a, b, h, 16)
_sucha = sucha
def sucha(a, b, *r, **k):
    with gietkie(*hx(a, b)): _sucha(a, b, *r, **k)
zielony(12.15, -1.75, .42, .62, ROD, 44); sucha(5.9, -1.9, 1.7, .020, 5, 3, (.30, .20, .15), ziarno=3, roz=.7)
with ramka(*P9(11.95, -.55), KA), mebel('donica', .4): tube('tynk', [(0, 0, 0), (0, 0, .70)], [.15, .20], (1.30, 1.02, .66), 18, 1.2); tube('metal', [(0, 0, .70), (0, 0, .71), (0, 0, .64), (0, 0, .63)], [.20, .185, .17, .01], (.04, .04, .043), 18, .6)
for i, a in enumerate(np.arange(-12.2, 12.0, .95)):      # rabata pod ogrodzeniem: hortensje, lawenda, dereń
    b = -4.7 + los.uniform(-.25, .25); k = i % 4
    if k in (0, 2): hortensja(a, b, los.uniform(.55, .85), 6)
    elif k == 1: zielony(a, b, .22, .32, [(.42, .52, .42), (.36, .46, .36)], 16)
    else: badyle(a, b, los.uniform(.5, .9), 18, (.42, .07, .05) if i % 8 == 3 else (.22, .13, .08))
    if los.random() < .5: badyle(a + .45, b - .3, .3, 10)
for i, b in enumerate(np.arange(-3.0, 13.2, 1.15)):      # rabata pod zachodnią osłoną: młode drzewka, hortensje, trawy
    a = -11.95 + los.uniform(-.2, .2); hortensja(a + .35, b, los.uniform(.5, .8), 6)
    if i % 3 == 1: sucha(a - .3, b + .4, los.uniform(3.2, 4.4), .035, 4, 3, (.26, .22, .19), ziarno=20 + i, roz=.6)
    if i % 4 == 2: trawsko(a - .2, b + .5, 1.5, 18)
sucha(-1.0, 9.6, 3.6, .045, 5, 4, (.34, .17, .12), ziarno=31, roz=.75); [zielony(a, b, r, h, ROD if h < .5 else [(.38, .34, .22), (.30, .32, .18)], 26) for a, b, r, h in ((-.8, 8.6, .35, .45), (-.8, 10.9, .4, .5), (.6, G + .95, .35, .4), (1.3, G + .9, .32, .4))]; badyle(-.75, 7.7, .8, 20); badyle(-.75, 6.3, .7, 18)
for a, b in ((-.7, 6.0), (-.7, 8.0)):      # drewniane kratki pod pnącza
    with gietkie(*hx(a, b)), ramka(*P9(a, b), KA + pi / 2): [box('metal', x, x + .02, -.01, .01, 0, 1.1, (.42, .30, .2), dens=.3) for x in (-.3, -.1, .1, .3)]; [box('metal', -.32, .34, -.012, .0, z, z + .02, (.42, .30, .2), dens=.3) for z in (.3, .6, .9)]
sucha(-5.2, 1.4, 2.6, .035, 6, 4, (.24, .17, .12), ziarno=8, roz=.62); x, y = hx(-5.2, 1.4)
with gietkie(x, y): [kepa((x + .75 * r * cos(t), y + .75 * r * sin(t), g1(x, y) + h), .055, (cos(t), sin(t), .3), (.30, .16, .07, 2.6), 'kl', (0, 0, 1), None, .8) for t, r, h in [(k * 2.4, los.uniform(.3, 1), los.uniform(.9, 2.3)) for k in range(46)]]
sucha(-6.3, 10.6, 4.6, .045, 4, 4, (.30, .26, .22), ziarno=12, roz=.5); x, y, z = P9(-6.05, 10.6); tube('metal', [(x, y, z - .1), (x, y, z + 1.3)], .025, (.5, .36, .22), 6, .4)
for _ in range(620):      # opadłe liście
    r_ = los.random(); a, b = (-5.2 + los.gauss(0, 1.3), 1.4 + los.gauss(0, 1.3)) if r_ < .5 else (los.uniform(-12, 27), los.uniform(-5.2, 15.6)); p = Point(hx(a, b))
    if DOM.buffer(.3).contains(p) or OPAS.contains(p) or not DZI.contains(p) or PODJ.contains(p) and los.random() < .8: continue
    t0 = los.uniform(0, 6.28); s = los.uniform(.028, .055); x, y = p.x, p.y; z = g1(x, y) + .05; q('metal', [(x + s * cos(t0 + t), y + s * sin(t0 + t) * .8, z + los.uniform(-.008, .014)) for t in (0, 1.57, 3.14, 4.71)], (0, 0, 1), los.choice([(.42, .22, .10), (.36, .19, .09), (.52, .30, .13), (.28, .16, .09)]), dens=.5)
_tuja = tuja
def tuja(x, y, *a):
    with gietkie(x, y): _tuja(x, y, *a)
for i, a in enumerate(np.arange(4, 27.5, .82)): tuja(*hx(a + los.uniform(-.06, .06), 17.35), los.uniform(2.3, 3.0), .46)      # tuje sąsiada z północy
for b in np.arange(-4.6, 9.5, .85): tuja(*hx(28.55, b), los.uniform(1.7, 2.3), .42)
[trawsko(28.5 + los.uniform(-.3, .5), b, 2.3, 34, (.50, .42, .27)) for b in (10.2, 11.0, 11.9, 12.7, 13.6)]
SUCHE = [(.17, .115, .075, 2.6), (.21, .15, .10, 2.6), (.13, .085, .06, 2.6), (.25, .17, .10, 2.6)]      # czwarta liczba: znak dla gry, że to zeschnięte (LISF, dzien.js)
for _ in range(300):      # zeschnięte zarośla za płotem od północnego zachodu
    a, b = (los.uniform(-23, -13.8), los.uniform(13.6, 18.6)) if los.random() < .5 else (los.uniform(-12.8, 3), los.uniform(16.4, 18.6)); x, y = hx(a, b); z = g1(x, y); h = los.uniform(.7, 1.6); d = los.uniform(-.25, .25); tube('metal', [(x, y, z), (x + d, y + los.uniform(-.2, .2), z + h)], [.009, .004], los.choice(SUCHE), 3, .25); t = los.uniform(0, 6.28); kepa((x, y, z + h * .6), los.uniform(.28, .46), (cos(t), sin(t), .2), los.choice(SUCHE), 'zw', (0, 0, 1), (0, 0, 1), .3)
with ramka(*P9(3.4, 13.6), .3), mebel('pilka', .06): r = .11; tube('tynk', [(0, 0, r * (1 - cos(t))) for t in np.linspace(0, pi, 8)], [max(.004, r * sin(t)) for t in np.linspace(0, pi, 8)], (1.25, 1.25, 1.22), 12, 1.); [tube('tynk', [(r * .97 * cos(t) * c, r * .97 * sin(t) * c, r + r * .97 * s_), (r * 1.02 * cos(t) * c, r * 1.02 * sin(t) * c, r + r * 1.02 * s_)], [.032, .004], (.06, .06, .065), 5, .4) for t, c, s_ in ((0, .9, .4), (1.26, .9, .4), (2.5, .9, .4), (3.8, .9, .4), (5.0, .9, .4), (.6, .9, -.4), (1.9, .9, -.4), (3.1, .9, -.4), (4.4, .9, -.4), (5.6, .9, -.4))]
for id_, a, b, c in (('kosz', 22.35, 2.2, (.30, .155, .10)), ('kosz2', 22.95, 2.3, (.05, .16, .07))):      # pojemniki na kółkach
    with ramka(*P9(a, b, .04), KA + .1), mebel(id_, .45): [q('tynk', [(sx * w0, sy * d0, .06), (tx_ * w0, ty_ * d0, .06), (tx_ * w1, ty_ * d1, .98), (sx * w1, sy * d1, .98)], nn, tuple(v * .75 for v in c), dens=.9) for w0, d0, w1, d1 in ((.21, .24, .27, .33),) for sx, sy, tx_, ty_, nn in ((-1, -1, 1, -1, (0, -1, 0)), (1, 1, -1, 1, (0, 1, 0)), (1, -1, 1, 1, (1, 0, 0)), (-1, 1, -1, -1, (-1, 0, 0)))]; box('tynk', -.29, .29, -.36, .37, .98, 1.05, tuple(v * .85 for v in c), dens=.8); [tube('metal', [(sx * .22, .27, .09), (sx * .28, .27, .09)], .09, (.04, .04, .043), 12, .4) for sx in (-1, 1)]; tube('metal', [(-.2, .42, 1.0), (.2, .42, 1.0)], .014, CZARNY, 6, .3)
# ================= sąsiad od zachodu: piętrowy dom z kopertowymi dachami =================
def okn2(F, n, s0, s1, z0, z1, m=1, jas=.5):
    bx(F, 'metal', s0 - .05, s1 + .05, z0 - .05, z1 + .05, -.02, .02, BRAZ9, dens=.5); [q('glass', [F(a, z0 + .03, .024), F(b, z0 + .03, .024), F(b, z1 - .03, .024), F(a, z1 - .03, .024)], n, (jas, 3.5 / 16, .6), [(0, 0), (b - a, 0), (b - a, z1 - z0), (0, z1 - z0)], (b - a, z1 - z0), 0) for a, b in [(s0 + (s1 - s0) * k / m + .04, s0 + (s1 - s0) * (k + 1) / m - .04) for k in range(m)]]
def koperta(x0, x1, y0, y1, z, o=.8, tg=.42):
    x0, x1, y0, y1 = x0 - o, x1 + o, y0 - o, y1 + o; r = min(x1 - x0, y1 - y0) / 2; h = r * tg; k_ = (x0 + r, y0 + r, z + h), (x1 - r, y1 - r, z + h); c = tuple(v * 1.05 for v in (.17, .18, .20)); A_, B_ = k_; i0 = len(Q)
    dl = x1 - x0 >= y1 - y0; P_ = [[(x0, y0, z), (x1, y0, z), (B_[0], y0 + r, z + h) if dl else A_, A_], [(x1, y1, z), (x0, y1, z), (A_[0], y1 - r, z + h) if dl else B_, B_], [(x0, y1, z), (x0, y0, z), A_, (x0 + r, y1 - r, z + h)], [(x1, y0, z), (x1, y1, z), B_, (x1 - r, y0 + r, z + h)]]
    for p, nn in zip(P_, ((0, -tg, 1), (0, tg, 1), (-tg, 0, 1), (tg, 0, 1))):
        q('metal', p, nn, c, dens=.7); m = round(math.dist(p[0], p[1]) / .6)      # rąbki tylko tam, gdzie nie wychodzą poza trójkąt
        for i in range(1, m): t = i / m; b = [p[0][k] + (p[1][k] - p[0][k]) * t for k in (0, 1)]; dd = min(t, 1 - t) * math.dist(p[0], p[1]); d_ = min(dd, r); u = np.array((0, 1) if nn[1] < 0 else (0, -1) if nn[1] > 0 else (1, 0) if nn[0] < 0 else (-1, 0)); e = (b[0] + u[0] * d_, b[1] + u[1] * d_); w = np.array((u[1], -u[0])) * .015; q('metal', [(b[0] - w[0], b[1] - w[1], z + .03), (b[0] + w[0], b[1] + w[1], z + .03), (e[0] + w[0], e[1] + w[1], z + d_ * tg + .03), (e[0] - w[0], e[1] - w[1], z + d_ * tg + .03)], nn, tuple(v * 1.2 for v in c), dens=.12)
    global DACHB; DACHB |= set(range(i0, len(Q))); q('tynk', [(x0, y0, z - .02), (x1, y0, z - .02), (x1, y1, z - .02), (x0, y1, z - .02)], (0, 0, -1), (.06, .062, .07), dens=.3); [box('tynk', *b, z - .14, z + .03, (.05, .052, .058), 'ud', .5) for b in ((x0 - .02, x1 + .02, y0 - .02, y0 + .03), (x0 - .02, x1 + .02, y1 - .03, y1 + .02), (x0 - .02, x0 + .03, y0, y1), (x1 - .03, x1 + .02, y0, y1))]
SA = [(-36.1, -27.4, 2.9, 12.2, 3.1), (-43.7, -36.1, -3.0, 11.2, 5.9), (-46 + .9, -43.7, 1.4, 8.3, 3.0)]; z13 = max(g9(a, b) for a in (-44, -36, -28) for b in (-3, 11)) + .15
with ramka(*hx(0, 0), z13, KA):
    for x0, x1, y0, y1, h in SA:
        for F, n, a, b in ((*FS(y0), x0, x1), (*FN(y1), x0, x1), (*FE(x1), y0, y1), (*FW(x0), y0, y1)): lico(F, n, b, lambda s: h, [], -.8, 'tynk', BIEL, dens=.6, s_0=a)
        koperta(x0, x1, y0, y1, h)
    F, n = FE(-27.4); bx(F, 'metal', 4.6, 9.6, -.12, 2.15, -.02, .03, BRAZ9, dens=.7); [bx(F, 'metal', 4.6, 9.6, z, z + .015, .03, .034, (.12, .06, .03), dens=.3) for z in (.33, .78, 1.23, 1.68)]; okn2(F, n, 10.4, 11.4, .9, 2.1, 1, .3)
    F, n = FE(-36.1); okn2(F, n, -2.6, .2, 3.9, 5.1, 3, .8); okn2(F, n, -2.4, -.2, .2, 2.3, 2, .6); okn2(F, n, 5, 7, 4.6, 5.3, 2, .2); F, n = FS(-3.0); okn2(F, n, -38.6, -36.4, 3.9, 5.1, 2, .8); okn2(F, n, -42.6, -39.6, .1, 2.3, 3, .5); okn2(F, n, -42.4, -40.6, 3.9, 5.1, 2, .1); F, n = FS(2.9); okn2(F, n, -34.8, -32.8, .9, 2.2, 2, .4); okn2(F, n, -31.4, -30.4, -.05, 2.15, 1, .3)
    box('tynk', -36.3, -34.9, -3.2, .5, 3.0, 3.2, BIEL, dens=.5); box('tynk', -40.6, -40.0, 5.0, 5.6, 7.4, 9.6, BIEL, 'd', .6); box('metal', -40.7, -39.9, 4.9, 5.7, 9.6, 9.68, GRAF, dens=.4); light((-26.6, 7.1, 2.5), None, .1, .1, (1, .80, .55), 60)
    ze2 = 3.1 - .12; [q('glow', [(x, y - .009, z_ - .009), (x, y + .009, z_ - .009), (x, y + .009, z_ + .009), (x, y - .009, z_ + .009)], (1, 0, 0), (1, .72, .36, 2.0), dens=0) for i, y in enumerate(np.arange(2.2, 12.9, .16)) for x in (-26.55,) for j in range(1 + i % 3) for z_ in (ze2 - j * .10,)]
# ================= kremowy domek letniskowy po drugiej stronie drogi =================
z14 = max(g9(a, b) for a in (-2.8, 8.4) for b in (-24.2, -20.4)) + .35; KREM9 = (1.30, 1.18, .92)
with ramka(*hx(2.8, -22.3), z14, KA):
    X, Y = 5.6, 1.95
    for F, n, L in ((*FS(-Y), X), (*FN(Y), X), (*FE(X), Y), (*FW(-X), Y)): lico(F, n, L, lambda s: 2.45, [], -.05, 'tynk', KREM9, dens=.7, s_0=-L); [bx(F, 'tynk', -L, L, z, z + .008, 0, .004, tuple(v * .8 for v in KREM9), dens=.2) for z in np.arange(.2, 2.4, .2)]; bx(F, 'tynk', -L, L, -.6, -.05, -.12, -.10, (.25, .24, .22), dens=.4)
    for s in (-1, 1): q('metal', [(-X - .25, s * (Y + .25), 2.36), (X + .25, s * (Y + .25), 2.36), (X + .25, 0, 2.98), (-X - .25, 0, 2.98)], (0, s * .3, 1), (1.05, .50, .26), dens=.9); DACHB.add(len(Q) - 1); [q('metal', [(x, s * (Y + .25), 2.375), (x + .03, s * (Y + .25), 2.375), (x + .03, 0, 2.995), (x, 0, 2.995)], (0, s * .3, 1), (.80, .36, .19), dens=.1) for x in np.arange(-X - .2, X + .2, .25)]; q('tynk', [(s * X, -Y, 2.42), (s * X, Y, 2.42), (s * X, 0, 2.94), (s * X, 0, 2.94)], (s, 0, 0), KREM9, dens=.6); box('tynk', -X - .27, X + .27, min(s * (Y + .23), s * (Y + .28)), max(s * (Y + .23), s * (Y + .28)), 2.26, 2.40, (1.25, 1.1, .85), dens=.4)
    F, n = FN(Y); okn2(F, n, -4.6, -3.6, .95, 1.85, 1, .1); okn2(F, n, -2.2, -1.4, .95, 1.85, 1, .05); okn2(F, n, 1.6, 3.4, .85, 1.95, 2, .15); okn2(F, n, 4.1, 4.9, .95, 1.85, 1, .05)
siatka(hx(-6, -13.0), hx(26, -13.0), 1.35, (.30, .32, .33), 2.6); [slupek(a, -13, 1.4, .03) for a in ()]
# ================= brzeg lasu: brzozy, sosny, dęby z rdzawymi liśćmi =================
BRZ, SOS, DEB = (.80, .79, .75), (.42, .24, .15), (.24, .20, .17); PNIE = []
def sosna(a, b, h):
    """sosna; gra podmienia ją na dokładny model z drzewa-mesh (tools/drzewa_dane.py)"""
    x, y = hx(a, b); swierk(x, y, g1(x, y), h)
def drzewko(a, b, rodz, z):
    PNIE.append((a, b)); r = random.Random(z)
    if rodz == 'b': _sucha(a, b, r.uniform(9, 13), .085, 5, 4, BRZ, ziarno=z, roz=.42)
    elif rodz == 's': sosna(a, b, r.uniform(11, 15))
    else:
        _sucha(a, b, r.uniform(5, 8), .10, 5, 4, DEB, ziarno=z, roz=.6); x, y = hx(a, b); [kepa((x + r1 * cos(t), y + r1 * sin(t), g1(x, y) + h), .30, (cos(t), sin(t), .4), los.choice([(.17, .075, .035, 2.6), (.21, .10, .045, 2.6), (.13, .065, .035, 2.6)]), 'kl', (cos(t) * .5, sin(t) * .5, .7), None, .8) for t, r1, h in [(k * 2.4, los.uniform(.4, 2.0), los.uniform(2, 5.6)) for k in range(60)]]
for z, (a, b, t) in enumerate(((-9.5, -17.6, 's'), (-6.2, -22.5, 'b'), (-14, -21, 's'), (-17.5, -17.5, 'b'), (-21, -23, 'b'), (-25, -18.5, 's'), (-29, -22.5, 'd'), (-33, -18, 'b'), (-38, -23, 's'), (-41.5, -17.5, 'b'), (-28, -14.8, 'b'), (11.6, -18.4, 'd'), (10.8, -23.8, 's'), (14.8, -21, 'b'), (17.2, -17.2, 'b'), (19.4, -23, 's'), (22, -18.6, 'b'), (24.4, -22.4, 'b'), (26.8, -17.4, 's'), (29.3, -21.5, 'b'), (-.8, -17.2, 'd'), (5.6, -26, 's'), (-19.5, 15.2, 'b'), (-16.2, 17.6, 'b'), (-23.6, 17.4, 'b'), (-38, -10.5, 's'), (-43.5, -8, 'b'), (-22, -12.3, 'b'), (-40, 16.2, 's'), (-33.5, 16.4, 'b'))): drzewko(a, b, t, 40 + z)
for i in range(15): a = -44 + i * 5.2 + los.uniform(-1.5, 1.5); b = los.uniform(-26, -24.7); PNIE.append((a, b)); sosna(a, b, los.uniform(12, 16))      # zwarta ściana lasu
for _ in range(70):
    a, b = los.uniform(-45, 31), los.uniform(-26, -14.2)
    if abs(a - 2.8) < 7 and b < -19: continue
    x, y = hx(a, b); t = los.uniform(0, 6.28); r = los.uniform(.3, .6); kepa((x, y, g1(x, y) + r * .7), r, (cos(t), sin(t), .2), los.choice(SUCHE), 'zw', (0, 0, 1), (0, 0, 1), .3)
print('działka', len(Q), {m: sum(k[0] == m for k in Q) for m in MATS if any(k[0] == m for k in Q)}, flush=True)
x, y = hx(39.0, -11.7); LIGHTS.append(((x, y, 35.1), None, .18, .18, (1, .82, .57), 2000))      # latarnia z sąsiedniego sektora
# ================= dane dla gry =================
DOSW += [(*hx(a, b), ZF + z, m) for a, b, z, m in ((5.2, 2.2, 2.1, 60), (8.6, 2.2, 2.1, 46), (11.6, 2.0, 2.2, 40), (7.0, 4.6, 2.2, 40), (2.4, 8.4, 2.1, 46), (9.9, 9.4, 2.1, 30), (17.4, 7.8, 2.1, 62), (19.8, 7.8, 2.1, 62))] + [(*hx(a, b), ZF + z, m) for a, b, z, m in ((1.6, -1.8, 1.8, 40), (17.5, 1.2, 1.7, 40))]
BUD = [DOM.difference(PR(-.3, -.3, 3.2, 5.45)), *[PR(x0, y0, x1, y1) for x0, x1, y0, y1, h in SA], PR(-2.9, -24.3, 8.5, -20.3)]; WODA = Polygon(); OBSZ = ODZ.buffer(1.5); NAWY = [(unary_union([PODJ, WYJ, OPAS.buffer(.35), DRO13, PR(0, 0, 3.2, 5.4), PR(AE, 2.6, GA0, 5.4)]), 2), (SZG, 1)]; KOR_ = Polygon(); CZYSTE = unary_union([DZI.buffer(.4), SZG, WYJ, DRO13, PR(-24, 13.2, 31.6, 19.1), PR(27, -5.6, 31.6, 16.2)]).difference(unary_union([PR(23.8, 12.7, 27.0, 15.3), PR(-12.6, -5.1, -11.0, -4.5), Point(hx(26.9, -6.4)).buffer(.25), *[Point(hx(a, b)).buffer(.35) for a, b in PNIE]]))
STREFY = [(PR(*r), TRASA.project(Point(hx(*s)))) for r, s in (((10, -8, 28, 5.4), (17.4, -1.6)), ((3, -6, 10, 5.9), (8, -3.2)), ((-13, -6, 3, 5.4), (-3.5, -3.0)), ((-13, 5.4, 4.7, 16), (-5, 8)), ((4.7, 5.9, 22, 16), (10, 13.8)), ((22, 5.4, 28, 16), (24.6, 11)))]; SO = list(np.linspace(1.5, TRASA.length - 1.5, 22)); SZER = lambda s: 9; MAPA = [XG[0], YG[0], XG[1], YG[1]]
_s, _c = hx(17.6, -7.0), hx(13, 1.5); r4 = lambda v: [round(float(k), 4) for k in v]; META = dict(doswietl=[[round(float(v), 2) for v in k] for k in DOSW], miejsce=['Dom szwagra 9C', [round(_s[0], 1), round(_s[1], 1), round(math.atan2(_c[0] - _s[0], _c[1] - _s[1]), 3)]], granica=[[round(x, 2), round(-y, 2)] for x, y in ODZ.exterior.coords[:-1]], skrzydla=dict(a=r4(ZW[0][:2]), b=r4(ZW[1][:2])),
    wnetrze=dict(o=r4(hx(0, 0)), ea=r4(EA), eb=r4(EB), zf=ZF, gr=GR, w=W, g=G, trawnik=[-13, 27.4, -5.5, 16], otwory=OTW, meble=MEB, garaz=dict(a=[GBR[0], GBR[1]], b=[GB0 + GR, G - GR], a0=15.10, a1=W - GR, f=GB0, z=-.38, h=round((GBR[3] + .44) / 5, 4), zt=1.84, r=.30, bt=.46, z0=-.40),
        # ściany i słupy: a0, a1, b0, b1; pokoje do jazdy; podłogi: prostokąt, wysokość, długość najazdu z zewnątrz
        mury=[[0, .72, 0, .75], [0, GR, 5.05, G], [0, 3.13, 5.4, 6.10], [3.13, 3.80, 0, GR], [3.13, 3.13 + GR, 0, 5.95], [3.75, AE, 0, GR], [AE - GR, AE, 0, 5.4], [AE, GA0, 5.4, 5.6], [h0, AE, h1, 11.1], [3.13, h0, 5.95, 6.10], [4.6, 13.0, 6.1, 6.3], [4.6, 5.0, 6.1, G], [5, 15.1, 6.1, G], [0, W, G - GR, G], [14.55, 15.05, 2.7, 3.15], [GA0, GBR[0], GB0, GB0 + GR], [GBR[1], W, GB0, GB0 + GR], [GA0, 15.10, GB0, G], [W - GR, W, 2.7, 3.2], [W - GR, W, 4.05, G]], graty=[[15.10, 15.55, 6.6, 10.6], [i1 - .63, i1, j0, h1], [h0 - .42, i1, j0, 1.05], [h0, i1, h1 - .64, h1], [7.05, 8.45, j0, .82], [4.0, 4.6, 6.2, 8.6]],
        pokoje=[[3.4, AE, 0, 5.95], [0, 4.6, 6.1, G]], podl=[[3.13, AE, 0, 6.0, 0, 0], [0, 4.6, 6.1, G, 0, 0], [.0, 3.13, .0, 5.4, -.035, 1.05], [3.95, 6.6, .0, .4, 0, 1.1], [0, .4, 6.85, 8.05, 0, 1.1], [AE, GA0, 2.6, 5.4, -.22, .55]])); NAPISY = []
