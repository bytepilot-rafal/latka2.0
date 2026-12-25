# Okolice plaży w Serocku po przebudowie: boisko, drewniane kładki i podest, plaża, plac z falami kostki, plac wodny, nowy plac zabaw, budynek z czerwonym dachem, parking. Według zdjęć i zdjęcia satelitarnego. Nakładka na miasto i sektor retmanska (wytnij.py).
XG, YG = (190, 284), (198, 366)
SP5 = Point(243, 262); TRASA = LineString([(208, 210.4), (244, 208.5), (257, 222), (249, 234), (245, 258), (240, 270), (235, 284), (238, 294), (247, 306), (239, 325), (230, 331.6), (194, 330.8)])
_r = json.load(open(A / 'retmanska.json')); _rt = _r['teren']; _rn = _rt['nx'] * _rt['ny']; _rb = np.frombuffer(zlib.decompress(base64.b64decode(_r['grunt'])), 'u1'); PLN = (np.cumsum((_rb[:_rn].astype(int) + (_rb[_rn:2 * _rn].astype(int) << 8)).reshape(_rt['ny'], _rt['nx']), 1) & 65535) / 200 - 5
def _baza(X, Y):      # dokładnie ten sam teren co w mieście i w sektorze retmanska
    X, Y = np.asarray(X, float), np.asarray(Y, float); a = map_coordinates(MIA, [(Y - _i['y']) / 2, (X - _i['x']) / 2], order=1, mode='nearest'); b = map_coordinates(PLN, [(Y - _rt['y']) / 2, (X - _rt['x']) / 2], order=1, mode='nearest'); return np.where(Y <= 308, a, b)
SZWY = lambda X, Y, z, w: _baza(X, Y)
KL = [LineString([(229.5, 331.8), (233, 331), (237, 327.6), (241, 321.5), (244, 315), (245.6, 310.5)]), LineString([(243.2, 303.5), (240.6, 300), (238.2, 295.5), (236.2, 290), (235.2, 285)]), LineString([(251, 308.2), (256, 303.8), (261.5, 299.6), (266.5, 296.2)]), LineString([(240.6, 322.2), (245, 326.4), (249, 331.6)])]      # kładki z poręczami
PODEST = shapely.affinity.rotate(sbox(242.4, 302.8, 251.6, 310), -38, 'centroid') if hasattr(shapely, 'affinity') else Polygon([(247.4, 300.6), (253, 305), (247, 312.4), (241.2, 308)])
BOISKO = Polygon([(260.3, 344.2), (244.2, 321.2), (254.1, 310.3), (273.3, 333.4)]); PZAB = Polygon([(211.5, 216.4), (230.4, 216.4), (230.4, 237), (211.5, 236.4)]); PWOD = Polygon([(234.6, 221), (236.2, 219.2), (242, 219.2), (243.8, 222), (243.8, 230.4), (242, 232.8), (236.2, 232.8), (234.6, 231)])
PLASKO += [(unary_union([l.buffer(2.3) for l in KL] + [PODEST.buffer(1)]), lambda X, Y: _baza(X, Y) + .45, 2.2), (PZAB, 3.95, 3.4), (sbox(234, 216, 246, 236), lambda X, Y: np.interp(X, [234, 246], [3.32, 2.86]), 3), (BOISKO, lambda X, Y: np.interp(X, [244, 273], [2.95, 1.75]), 3), (sbox(195, 222, 206, 236), 6.05, 1.5)]
def ZNAKI():
    im, d = _im(300, 200, (22, 60, 128)); d.rectangle([0, 0, 299, 38], fill=(238, 130, 30)); _txt(d, 300, 8, 'SEROCK', 24); d.rectangle([14, 50, 285, 186], fill=(214, 226, 200)); d.polygon([(196, 50), (285, 50), (285, 186), (222, 186), (206, 120)], fill=(120, 170, 210)); d.line([(40, 186), (70, 120), (60, 50)], fill=(255, 255, 255), width=6); d.line([(66, 110), (200, 116)], fill=(255, 255, 255), width=5); _wstaw('plan', im)
    im, d = _im(420, 90, (250, 248, 240)); _txt(d, 420, 22, 'Lody • Gofry • Kawa', 36, (150, 50, 40)); _wstaw('lody', im); im, d = _im(260, 170, (252, 252, 250)); d.rectangle([0, 0, 259, 30], fill=(40, 130, 120)); _txt(d, 260, 4, 'PLAC ZABAW', 19)
    for k in range(6): d.rectangle([14, 44 + k * 20, 14 + (220 - k * 23 % 60), 50 + k * 20], fill=(120, 130, 130))
    _wstaw('regul', im); im, d = _im(90, 190, (246, 248, 248)); d.rectangle([6, 6, 84, 60], fill=(40, 150, 140)); d.ellipse([34, 74, 54, 94], outline=(30, 30, 30), width=4); d.line([(44, 94), (44, 130), (30, 156)], fill=(30, 30, 30), width=5); d.line([(44, 130), (62, 150)], fill=(30, 30, 30), width=5); d.line([(22, 112), (66, 104)], fill=(30, 30, 30), width=5); _wstaw('silka', im)
    for n, t in (('wcm', 'M'), ('wcd', 'D')): im, d = _im(60, 60, (240, 130, 30)); _txt(d, 60, 8, t, 34); _wstaw(n, im)
    im, d = _im(70, 50, (30, 80, 170)); _txt(d, 70, 6, '2b', 30); _wstaw('nr2b', im); im, d = _im(240, 160, (236, 236, 228)); d.rectangle([3, 3, 236, 156], outline=(90, 60, 40), width=6)
    for k, c in enumerate(((250, 220, 120), (170, 210, 240), (240, 170, 150), (200, 230, 180))): d.rectangle([16 + k * 54, 20 + 12 * (k % 2), 60 + k * 54, 110 + 12 * (k % 2)], fill=c)
    _wstaw('gablota', im)
# ==== SCENA
TER = unary_union([sbox(194, 198, 276, 238), sbox(191.6, 238, 284, 308), sbox(194, 308, 284, 366)]); LAD = TER.buffer(1).difference(RZEKA); BLISKO = TER; OSIE = OSIE[:0] or OSIE
exec((TU / 'wschod_wspolne.py').read_text()); wez('sektor_marina.py', 'tab'); los = random.Random(83); BUDT = unary_union(BUD)
CZE, ZOL_, SZK, KREMK, ASZ = (1.18, .60, .47), (1.62, 1.12, .52), (.98, .94, .86), (1.3, 1.22, 1.08), (.86, .82, .74); PIAS = (1.50, 1.02, .58); BRD, KOMP, DUB = (.46, .31, .25), (1.75, .86, .64), (.36, .25, .19); GRF, OCY, CZA = (.09, .095, .105), (.62, .64, .67), (.03, .03, .033); BETO = (.80, .78, .74); LIM, ZOLT, NIE = (.62, 1.05, .07), (1.75, 1.08, .03), (.06, .30, 1.0)
def belka(mat, a, b, w, h, kol, dens=.4):
    """graniasta listwa między dwoma punktami: w = szerokość w poziomie, h = wysokość"""
    d = Vector(b) - Vector(a); s = Vector((-d.y, d.x, 0)); s = (s.normalized() if s.length > 1e-6 else Vector((1, 0, 0))) * w / 2; u = d.cross(s); u = (u.normalized() if u.length > 1e-9 else Vector((0, 0, 1))) * h / 2; A_, B_ = Vector(a), Vector(b); BLOK.append(len(Q))
    P = lambda V, i, j: tuple(V + s * i + u * j)
    for (i, j), (k, l) in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))): q(mat, [P(A_, i, j), P(B_, i, j), P(B_, k, l), P(A_, k, l)], tuple(s * (i + k) + u * (j + l)), kol, dens=dens)
    q(mat, [P(A_, -1, -1), P(A_, 1, -1), P(A_, 1, 1), P(A_, -1, 1)], tuple(-d), kol, dens=dens); q(mat, [P(B_, -1, -1), P(B_, 1, -1), P(B_, 1, 1), P(B_, -1, 1)], tuple(d), kol, dens=dens)
def kula(p, r, kol, n=7, mat='metal'): x, y, z = p; tube(mat, [(x, y, z + r * v) for v in (-.99, -.7, 0, .7, .99)], [r * .14, r * .71, r, r * .71, r * .14], kol, n, .25)
def Pz(l, s, o=0):      # punkt na osi l przesunięty w lewo o o
    a, b = l.interpolate(max(0, s - .25)), l.interpolate(min(l.length, s + .25)); L_ = math.hypot(b.x - a.x, b.y - a.y) or 1; p = l.interpolate(s); return p.x - (b.y - a.y) / L_ * o, p.y + (b.x - a.x) / L_ * o
gl2 = lambda l, r=2.4: LineString(gaussian_filter1d(np.array([l.interpolate(t).coords[0] for t in np.arange(0, l.length, .5)] + [l.coords[-1]]), r, axis=0, mode='nearest'))
from scipy.ndimage import gaussian_filter1d
KL = [gl2(l) for l in KL]; KLP = unary_union([l.buffer(1.32, cap_style='flat') for l in KL] + [PODEST])
# ================= nawierzchnie =================
SL = gl2(LineString([(236.6, 330.4), (245, 339), (258, 351.4), (264.5, 357.6), (270.5, 359), (276, 356), (278.3, 349.6), (275.6, 344), (271.4, 342), (268, 344.6), (268.2, 348.6), (271, 351)]), 2)
CZP = LineString([(190, 330.6), (212, 331.4), (230.2, 331.8)]).buffer(1.5, cap_style='flat'); ZOP = gl2(LineString([(235.2, 285.6), (236.4, 279), (240.6, 270), (244.6, 259), (246.8, 248), (247.6, 240), (248.4, 236)])); ZOS = ZOP.buffer(1.45, cap_style='flat')
CZS = LineString([(206, 239.8), (218, 239.2), (231, 237.8), (240, 236.2), (247, 234.6)]).buffer(1.25); SCH = sbox(195.2, 238.7, 206, 241); PARK = Polygon([(207, 199.4), (246, 199.4), (246, 214.9), (207, 214.9)]); CZPAS = Polygon([(194, 209.2), (206.5, 209.2), (246, 206.6), (246, 209.8), (207, 212.4), (194, 213)])
PLAC = unary_union([Polygon([(233.4, 214.9), (276, 211), (276, 238), (250.3, 238), (233.4, 238)]), sbox(246, 205, 276, 215)]); SCE = shapely.affinity.rotate(sbox(248.5, 213.4, 260, 218.4), -4, 'centroid'); PIAB = Polygon([(236.9, 285.2), (245, 289.4), (256.5, 302), (262, 298.4), (267.6, 295.4), (277.5, 304.6), (284, 306), (284, 238), (250.3, 238), (250, 247), (248.2, 257), (244, 267.5), (239.8, 277)]).difference(RZEKA.buffer(-1)); PIAG = Polygon([(279, 366), (276.5, 352), (279.6, 344), (277.6, 331), (278.4, 306), (284, 306), (284, 366)]).difference(RZEKA.buffer(-1))
PD = LineString([(241.3, 270), (252, 280), (262, 289.6), (270, 297.2), (277.6, 304.4)]); PDK = PD.buffer(1.0, cap_style='flat'); SHL = LineString([(277, 304), (276.4, 314), (275.6, 329.6)]); SHK = SHL.buffer(1.1, cap_style='flat'); ZWI = Polygon([(236.8, 292), (243.5, 289.6), (254, 301.5), (250.5, 303), (247, 300), (243.8, 302.4), (240.6, 298)]).difference(KLP.buffer(.2))
CHB = LineString([(191.6, 288.8), (212, 289.4), (228, 286.8), (234.4, 284.6)]).buffer(1.1, cap_style='flat'); BUDK = Polygon([(195.6, 223.6), (203.2, 223.6), (203.2, 232.2), (195.6, 232.2)]); BRUK = Polygon([(194, 213), (206.5, 212.4), (206.5, 223), (205.6, 235), (194, 235)]).difference(BUDK)
SLS = SL.buffer(.8); HDM = unary_union([b.buffer(.1) for k, b in enumerate(BUD) if D['bud'][k]['i'] not in (8, 10, 11)] + [BUDK]); ZWI = nier(ZWI, .3, .8)
twarde_ = unary_union([CZP, ZOS, CZS, SCH, PARK, CZPAS, PLAC, SCE, PIAB, PIAG, PDK, SHK, ZWI, CHB, BRUK, SLS, HDM, KLP, BOISKO, PZAB.buffer(.3), RZEKA])
U_ = lambda P_, *a, **k: ukladaj(P_.intersection(TER), *a, **k)
U_(CZP, 'paving', CZE, 3, .8, .045, .05, True); U_(ZOS.difference(PLAC), 'paving', ZOL_, 3, .8, .05, .05, True); U_(CZS.difference(unary_union([PLAC, PZAB])), 'paving', CZE, 3, .8, .05, .05, True); U_(CHB.difference(ZOS), 'piach', (1.05, .95, .8), 3, .7, .03, .08); U_(SLS.difference(KLP), 'paving', KREMK, 3, .7, .05, .04, True)
U_(PARK.difference(CZPAS), 'paving', ASZ, 3, .9, .03, .04); U_(CZPAS.difference(BRUK), 'paving', CZE, 3, .9, .032, .05); U_(BRUK, 'paving', (1.1, .72, .60), 3, .8, .035, .05)
X_ = np.linspace(230, 280, 60); fala = lambda y0, A_, f, w: Polygon([(x, y0 + A_ * math.sin(x / 7 + f)) for x in X_] + [(x, y0 + w + A_ * math.sin(x / 7 + f + .5)) for x in X_[::-1]]).buffer(0)
F1 = unary_union([fala(231.2, 1.5, 0, 9), fala(203, 1.2, 2.2, 4.4)]); F2 = unary_union([fala(227.2, 2.0, .4, 4.2), Polygon([(255, 208), (276, 206), (276, 229), (263, 228), (253.5, 220)]).buffer(2).buffer(-2)]).difference(F1); PL0 = PLAC.difference(unary_union([PWOD.buffer(.35), SCE])); szum_ = lambda P_, k: U_(P_, 'paving', k, 2.5, .9, .04, .06)
szum_(PL0.intersection(F1), SZK); szum_(PL0.intersection(F2), ZOL_); szum_(PL0.difference(F1.union(F2)), CZE); U_(ZWI.difference(KLP), 'piach', (.72, .68, .62), 2.5, .8, .04, .10)
U_(PIAB.difference(unary_union([PDK, ZOS])), 'piach', PIAS, 2.5, .9, .04, .05); U_(PIAG.difference(SHK), 'piach', PIAS, 3, .8, .04, .05); U_(PZAB, 'piach', (1.46, 1.06, .66), 2, 1, .04, .06)
U_(KLP.buffer(.03), 'piach', (.42, .35, .26), 2.5, .4, .015, .05); U_(BOISKO, 'plaster', (.20, .56, .30), 3, .8, .05, .02); _pt = lambda u, v: (BOISKO.exterior.coords[1][0] + (BOISKO.exterior.coords[0][0] - BOISKO.exterior.coords[1][0]) * u + (BOISKO.exterior.coords[2][0] - BOISKO.exterior.coords[1][0]) * v, BOISKO.exterior.coords[1][1] + (BOISKO.exterior.coords[0][1] - BOISKO.exterior.coords[1][1]) * u + (BOISKO.exterior.coords[2][1] - BOISKO.exterior.coords[1][1]) * v)
LIN = [LineString([_pt(u, v) for u, v in p]) for p in (((.05, .07), (.95, .07), (.95, .93), (.05, .93), (.05, .07)), ((.5, .07), (.5, .93)), ((.05, .33), (.26, .33), (.26, .67), (.05, .67)), ((.95, .33), (.74, .33), (.74, .67), (.95, .67)))] + [Point(*_pt(.5, .5)).buffer(1.8).exterior] + [LineString([(_pt(u0 + s * .24 * math.cos(t), .5 + .40 * math.sin(t))) for t in np.linspace(-pi / 2, pi / 2, 18)]) for u0, s in ((.07, 1), (.93, -1))]
U_(unary_union([l.buffer(.04) for l in LIN]), 'plaster', (1.55, 1.55, 1.5), 3, .5, .065)
# plac wodny: kolorowe płatki zbiegające się w odpływie, czerwone obrzeże
U_(PWOD.buffer(.35).difference(PWOD), 'plaster', (1.35, .07, .07), 3, .7, .07, 0, True); cw = (239.2, 226.2); n_ = 11
for k in range(n_):
    r_ = np.linspace(0, 12, 14); br_ = lambda j: [(cw[0] + r * math.cos(j * 2 * pi / n_ + .11 * r), cw[1] + r * math.sin(j * 2 * pi / n_ + .11 * r)) for r in r_]; U_(Polygon(br_(k) + br_(k + 1)[::-1]).buffer(0).intersection(PWOD), 'plaster', [(1.55, .98, .16), (.92, 1.10, 1.02), (1.35, 1.32, 1.12)][k % 3 if k < 9 else 1], 2.5, .8, .055)
U_(Point(*cw).buffer(.28), 'metal', (.3, .31, .32), 1, .5, .065)
TRA = LAD.intersection(TER).difference(twarde_); SUCHA = unary_union([Polygon([(191, 309.5), (229.5, 309.5), (234, 316), (232.6, 329.8), (191, 328.8)]), KLP.buffer(3.2)]).intersection(TRA); U_(SUCHA, 'grass', (1.18, 1.02, .55), 3, .8, .03, .1); U_(TRA.difference(SUCHA), 'grass', (.82, .86, .62), 4, .7, .03, .1); [U_(sbox(*b), 'grass', (.82, .86, .62), 1.5, .5, -.07, .1) for b in ((243.8, 299.4, 247.3, 302.4), (251.3, 300.8, 254.3, 302.9), (245.7, 292.4, 247.5, 294.2), (241.7, 289.4, 243.4, 290.7), (250.4, 297.6, 251.6, 298.9))]; U_(sbox(230, 224, 231, 227), 'piach', (.62, .55, .44), 1.5, .5, -.07, .1)
for a, b, c, d in ((277, 229.4, 278.3, 231.3), (278.2, 231.4, 279.6, 233.2), (279.4, 232.3, 281.4, 234.2), (281.2, 233.8, 282.7, 234.7), (282.5, 226.7, 283.5, 227.9), (283.1, 227.7, 284.8, 228.9)): q('piach', [(a, b, 1), (c, b, 1), (c, d, 1), (a, d, 1)], (0, 0, 1), (.62, .58, .52), dens=.9)      # szczeliny przy krawężniku wejścia na molo
print('teren', len(Q), flush=True)
# ================= kładki z desek =================
def deski(l, w, dz, kol=(1.0, .76, .61), kr=.165):
    n = int(l.length / kr)
    for k in range(n):
        a, b, c, d = Pz(l, k * kr, w), Pz(l, k * kr, -w), Pz(l, min(l.length, k * kr + kr - .014), -w), Pz(l, min(l.length, k * kr + kr - .014), w); g_ = los.uniform(.78, 1.15); q('deck', [(*p, G(*p) + dz) for p in (a, b, c, d)], (0, 0, 1), tuple(v * g_ for v in kol), dens=.8)
    for s in (w - .06, -w + .06):
        for k in range(int(l.length / 1.2)): a, b = Pz(l, k * 1.2, s), Pz(l, min(l.length, k * 1.2 + 1.2), s); belka('deck', (*a, G(*a) + dz - .11), (*b, G(*b) + dz - .11), .1, .18, DUB, .4)
def barierka(P_, h=1.08):
    """ciemna drewniana poręcz: słupki, dwie deski, szeroka deska na wierzchu i zastrzały na zewnątrz; ugina się przed motorem"""
    with ogrodz():
        for a, b in zip(P_, P_[1:]):
            L_ = math.dist(a, b); n = max(1, round(L_ / 1.4)); f = lambda t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t); nx, ny = (b[1] - a[1]) / L_, -(b[0] - a[0]) / L_
            for k in range(n):
                u, v = f(k / n), f((k + 1) / n); zu, zv = G(*u), G(*v)
                for zz, w, hh in ((.38, .035, .13), (.70, .035, .13), (h, .15, .045)): belka('deck', (*u, zu + zz), (*v, zv + zz), w, hh, BRD, .4)
                belka('deck', (*u, zu - .1), (*u, zu + h - .02), .1, .1, BRD, .4); belka('deck', (u[0] + nx * .42, u[1] + ny * .42, zu - .15), (*u, zu + .72), .06, .08, BRD, .3)
            belka('deck', (*b, G(*b) - .1), (*b, G(*b) + h - .02), .1, .1, BRD, .4)
for l in KL: deski(l, 1.3, .09)
x0, y0, x1, y1 = PODEST.bounds; ka = math.radians(-38); cu, su = math.cos(ka), math.sin(ka); pc = PODEST.centroid
for k in range(int(9.2 / .165)):
    u = -4.6 + k * .165; g_ = los.uniform(.78, 1.15); q('deck', [(pc.x + a * cu - b * su, pc.y + a * su + b * cu, G(pc.x + a * cu - b * su, pc.y + a * su + b * cu) + .10) for a, b in ((u, -3.6), (u + .151, -3.6), (u + .151, 3.6), (u, 3.6))], (0, 0, 1), tuple(v * g_ for v in (1.0, .76, .61)), dens=.8)
wolne_ = unary_union([l.buffer(1.42) for l in KL]); obr = list(PODEST.exterior.coords)
for a, b in zip(obr, obr[1:]):
    r_ = LineString([a, b]).difference(wolne_)
    for h in getattr(r_, 'geoms', [r_]):
        if not h.is_empty and h.length > .5: barierka(list(h.coords))
WCI = unary_union([PODEST.buffer(.15)] + [l.buffer(1.25) for l in KL])
for l in KL:
    for s in (1.42, -1.42):
        t = 0; ak = []
        while t <= l.length + .01:
            p = Pz(l, min(t, l.length), s); ok = not any(m is not l and m.buffer(1.3).contains(Point(p)) for m in KL) and not PODEST.buffer(.1).contains(Point(p))
            if ok: ak.append(p)
            if (not ok or t + 1.4 > l.length + .01) and len(ak) > 1: barierka(ak if s < 0 else ak[::-1]); ak = []
            t += 1.4
deski(PD, .95, .07, (1.05, .82, .64)); deski(SHL, 1.05, .09, (.95, .74, .60))
for y in (311.5, 319.5):      # drewniane podesty nad samą wodą
    for k in range(18): g_ = los.uniform(.8, 1.1); box('deck', 277.3 + k * .165, 277.45 + k * .165, y, y + 4.2, .5 + .55, .56 + .55, tuple(v * g_ for v in (.60, .46, .36)), dens=.6)
    [tube('deck', [(x, yy, -1.2), (x, yy, 1.05)], .08, DUB, 6, .3) for x in (278, 280) for yy in (y + .3, y + 3.9)]; barierka([(280.3, y), (280.3, y + 4.2)])
# palisada z okrąglaków na styku piasku i kostki
for l in (LineString([(250.4, 238.2), (264, 237.8), (276, 237.2)]), ZOP.parallel_offset(1.75, 'left')):
    for k in range(int(l.length / .22)):
        p = l.interpolate(k * .22)
        if TER.contains(p) and not PDK.buffer(.3).contains(p) and p.y > 236.4: z = G(p.x, p.y); h = .16 + los.uniform(0, .05); tube('deck', [(p.x, p.y, z - .2), (p.x, p.y, z + h), (p.x, p.y, z + h + .01)], [.1, .1, .02], (.62, .48, .38), 6, .25)
print('kładki', len(Q), flush=True)
# ================= ławki, kosze, lampy =================
def lawab(x, y, a, dl=2.0, op=False, c=(.80, .38, .27)):
    with ramka(x, y, G(x, y), a):
        for s in (-1, 1): box('plaster', -.25, .25, *sorted((s * (dl / 2 - .28), s * dl / 2)), -.1, .43, BETO, 'd', dens=.7)
        for k in range(4): box('deck', -.24 + k * .12, -.135 + k * .12, -dl / 2, dl / 2, .43, .475, c, dens=.5)
        if op:
            for k in range(3): box('deck', -.31, -.27, -dl / 2, dl / 2, .58 + k * .13, .69 + k * .13, c, dens=.5)
            for s in (-1, 1): box('metal', -.27, -.24, s * dl * .38 - .025, s * dl * .38 + .025, .3, .96, GRF, dens=.3)
def kubel(x, y, a, kol):
    with ramka(x, y, G(x, y), a): q0 = .29; tube('plaster', [(0, 0, .06), (0, 0, .08), (0, 0, .95), (0, 0, .96)], [.02, .30, .36, .36], kol, 4, .5); box('plaster', -.33, .33, -.33, .33, .95, 1.03, tuple(v * .85 for v in kol), dens=.5); box('plaster', -.40, -.33, -.24, .24, .97, 1.02, kol, dens=.3); [tube('metal', [(-.27, s * .27, .09), (-.27, s * .33, .09)], .09, CZA, 8, .2) for s in (-1, 1)]
def lampk(x, y, a, h=4.4):
    """latarnia pastorał z kremową kulą"""
    with ramka(x, y, G(x, y), a):
        t_ = np.linspace(0, pi, 9); tube('metal', [(0, 0, -.3), (0, 0, .5), (0, 0, .52), (0, 0, h - .5)] + [(.42 - .42 * math.cos(t), 0, h - .5 + .42 * math.sin(t)) for t in t_[1:]], [.08, .08, .055, .045] + [.032] * 8, GRF, 7, .3); tube('metal', [(.84, 0, h - .5), (.84, 0, h - .6)], [.05, .10], GRF, 8, .3); tube('glow', [(.84, 0, h - .78 + .2 * v) for v in (.95, .6, 0, -.6, -.95)], [.06, .16, .2, .16, .06], (1, .82, .56, 1.15), 10, 0); light((.84, 0, h - 1.02), None, .3, .3, (1, .79, .50), 1500)
for x, y, a in ((262.5, 236.6, pi / 2), (265, 236.5, pi / 2), (270.4, 236.1, pi / 2), (272.9, 236, pi / 2), (274.6, 225, pi), (274.6, 222.4, pi), (274.6, 214, pi), (247.4, 207, pi / 2)): lawab(x, y, a)
for t, s in ((3, -2.35), (11, -2.4), (22, -2.4), (31, -2.35), (43, -2.3)): p = Pz(ZOP, t, s); q_ = Pz(ZOP, t, 0); lawab(*p, math.atan2(q_[1] - p[1], q_[0] - p[0]), 1.9, True)
_pl = lambda a, b: (pc.x + a * cu - b * su, pc.y + a * su + b * cu)
for a, b, k in ((-2.4, -3.1, pi / 2), (1.6, -3.1, pi / 2), (3.9, 0, pi)): lawab(*_pl(a, b), k + ka, 1.9, True)
kubel(*_pl(-3.9, 2.9), ka, (.05, .10, .07)); [kubel(254.4 + k * .85, 237.15 - .03 * k, 1.54, c) for k, c in enumerate(((1.6, 1.15, .04), (.05, .28, .85), (.05, .34, .14)))]; kubel(246.6, 212.6, 0, (.05, .1, .07))
for x, y, a in ((232.6, 238.8, -.5), (250.2, 237.3, -1.2), (259.4, 237.35, -pi / 2), (267.7, 237.1, -pi / 2), (275.2, 236.8, -2.2), (262, 209, 1.6), (247.4, 204.6, 1), (228.6, 215.3, -1.6), (209, 215.4, -1.2), (207.4, 241.6, -.6), (194.6, 214.4, .5)): lampk(x, y, a)
for t, s in ((14, 2.3), (30, 2.3)): p = Pz(ZOP, t, s); lampk(*p, -2.2 if s > 0 else 1)
lampk(*_pl(-4.2, -3.2), .6); lampk(*_pl(4.2, 3.2), -2.4)
for l_, t, s in ((KL[0], 8, 1.95), (KL[0], 17, -1.95), (KL[1], 9, 1.95), (KL[1], 19, -1.95), (KL[2], 9, -1.95), (KL[3], 9, -1.95)): p = Pz(l_, t, s); q_ = Pz(l_, t, 0); lampk(*p, math.atan2(q_[1] - p[1], q_[0] - p[0]), 3.9)
lampk(232.4, 333.8, -1.4); lampk(210, 333.2, -1.5); lampk(268.6, 339.4, 2.6); lampk(275, 321, 3.0)
for y0 in (290.4, 298.6): pass
for x, y in ((242.4, 295.4), (247.4, 300.2 - 1.6)):      # metalowe stoły do ping-ponga
    with ramka(x, y, G(x, y), -.7): box('metal', -1.37, 1.37, -.76, .76, .73, .77, (.16, .34, .42), dens=.6); box('metal', -.01, .01, -.8, .8, .77, .91, OCY, dens=.3); [box('metal', u - .05, u + .05, -.5, .5, 0, .73, OCY, dens=.4) for u in (-.95, .95)]
# ================= plaża: siatkówka, leżanki, piramida linowa, topola =================
def siatkow(cx, cy, a):
    with ramka(cx, cy, G(cx, cy), a):
        for s in (-1, 1): tube('metal', [(0, s * 4.6, -.3), (0, s * 4.6, 2.5)], .055, OCY, 7, .4)
        for h in (1.45, 2.38): box('plaster', -.012, .012, -4.5, 4.5, h, h + .06, (1.6, 1.05, .06), dens=.6)
        for u in np.arange(-4.4, 4.5, .28): tube('metal', [(0, float(u), 1.5), (0, float(u), 2.4)], .004, CZA, 3, .05)
        for h in np.arange(1.65, 2.35, .16): tube('metal', [(0, -4.5, float(h)), (0, 4.5, float(h))], .004, CZA, 3, .05)
siatkow(251, 288.4, -.75); siatkow(266, 252, .15)
for y in (258, 262.5, 267, 271.5):
    with ramka(277.4, y, G(277.4, y), .1): [tube('metal', [(-.9, s * .32, .0), (-.85, s * .32, .32), (.45, s * .32, .32), (1.05, s * .32, .72)], .022, (1.5, 1.5, 1.5), 6, .3) for s in (-1, 1)]; [box('metal', -.8 + k * .16, -.68 + k * .16, -.32, .32, .33, .35, (1.5, 1.5, 1.5), dens=.3) for k in range(8)]; [belka('metal', (.5 + k * .14, -.32, .36 + k * .092), (.5 + k * .14, .32, .36 + k * .092), .1, .02, (1.5, 1.5, 1.5), .3) for k in range(4)]
def piramida(x, y, H_=4.5, r=3.1):
    with ramka(x, y, G(x, y), .2):
        ZLN = (.22, .30, .22); BOR = (.34, .05, .07); tube('metal', [(0, 0, -.3), (0, 0, H_)], .075, OCY, 9, .4); tube('metal', [(0, 0, H_ - .05), (0, 0, H_), (0, 0, H_ + .30), (0, 0, H_ + .42)], [.30, .30, .12, .02], (1.3, .06, .05), 12, .4)
        P_ = lambda k, t: (r * (1 - t) * math.cos(k * pi / 8), r * (1 - t) * math.sin(k * pi / 8), .12 + (H_ - .25) * t); N16 = range(16)
        for k in N16: tube('metal', [P_(k, 0), P_(k, .5), P_(k, .985)], .011, ZLN, 4, .1); tube('metal', [(r * math.cos(k * pi / 8), r * math.sin(k * pi / 8), -.2), P_(k, 0)], .02, OCY, 5, .1)
        for j in range(1, 10):
            for k in N16: tube('metal', [P_(k, j * .095), P_(k + 1, j * .095)], .010, BOR, 4, .1)
        for k in N16: tube('metal', [(0, 0, 1.55), (1.7 * math.cos(k * pi / 8), 1.7 * math.sin(k * pi / 8), 1.75)], .010, NIE, 4, .1)
        for j in range(1, 5): [tube('metal', [(.4 * j * math.cos(k * pi / 8), .4 * j * math.sin(k * pi / 8), 1.55 + .05 * j), (.4 * j * math.cos((k + 1) * pi / 8), .4 * j * math.sin((k + 1) * pi / 8), 1.55 + .05 * j)], .010, NIE, 4, .1) for k in N16]
        for k in (0, 4, 8, 12):
            for j in range(4): a, b = P_(k + .28, .05 + j * .07), P_(k + .72, .05 + j * .07); tube('metal', [a, b], .024, [(1.2, .06, .05), (1.6, 1.1, .04)][j % 2], 6, .2)
piramida(255.4, 243.2)
# ================= zieleń: rdzawe tawuły, trawy, olchy, topole, wierzba =================
RDZ = [(.62, .125, .085), (.50, .105, .08), (.72, .19, .10)]; ZLT = [(.42, .33, .15), (.36, .28, .13)]; nk = 0
def rzad(p, h=.75, r=.55, kol=RDZ, kr=.85, n=15, zyg=.25):
    global nk
    l = LineString(p)
    for k in range(int(l.length / kr) + 1): c = l.interpolate(k * kr); x, y = c.x + los.uniform(-zyg, zyg), c.y + los.uniform(-zyg, zyg); krzak(x, y, r * los.uniform(.85, 1.2), h * los.uniform(.8, 1.15), kol, n); nk += 1
for s, h in ((2.7, .8), (3.5, .65)):
    pp = [Pz(ZOP, t, s) for t in np.arange(1.5, ZOP.length - 7, 1)]; ak = []
    for p in pp:
        if PDK.buffer(1.0).contains(Point(p)) or los.random() < .02:
            if len(ak) > 1: rzad(ak, h)
            ak = []
        else: ak.append(p)
    rzad(ak, h) if len(ak) > 1 else None
rzad([Pz(ZOP, t, -3.4) for t in np.arange(2, ZOP.length - 9, 2)], .9, .6); rzad([(207.6, 217.6), (207.4, 224), (208, 230), (207.4, 236.4)], 1.0, .7); rzad([(209.6, 217.6), (209.8, 226), (209.6, 236)], .9, .65); rzad([(195.6, 220.6), (199, 219.6), (204.6, 218)], .75, .6); rzad([(212, 215.6), (221, 215.6)], .55, .4, RDZ, .8, 9); rzad([(208, 199.9), (227, 199.8), (245, 199.8)], 1.0, .6); rzad([(248, 199.4), (262, 199.6), (274, 200)], .8, .6); rzad([(262, 211.2), (268, 210.8), (273, 210.4)], .7, .55)
print('żywopłoty', nk, len(Q), flush=True)
for x, y, h in ((237.4, 322.6, 14), (240.2, 317.6, 15), (236.2, 314.4, 13), (233.6, 319.6, 14.5), (242.6, 330.2, 13.5), (246.6, 317.6, 12.5), (239.6, 309.6, 15), (235.4, 306.6, 13)): drzewo(x, y, G(x, y), h, 17)
for x, y, h in ((231.4, 291.5, 17), (240.8, 281.4 - 4, 16.5), (274, 312.4, 13), (270.2, 276 + 30, 11)): drzewo(x, y, G(x, y), h, 36)
for x, y, h in ((250.2, 211.2, 6.5), (253.6, 210.4, 8), (257.4, 211, 7), (263.6, 212.2, 6), (201, 335.4, 14), (206.6, 335.2, 12.5), (212.6, 336.4, 13.5), (218.8, 335.8, 11), (197, 343, 12), (225.4, 340, 10)): swierk(x, y, G(x, y), h)
drzewo(240.6, 241.8, G(240.6, 241.8), 9, 30); drzewo(207.6, 233.6 + 5, G(207.6, 238.6), 15, 40); drzewo(247.6, 203, G(247.6, 203), 8, 18); drzewo(266, 203.4, G(266, 203.4), 6, 14); drzewo(256.6, 202.8, G(256.6, 202.8), 6, 14)
SUCH = shapely.prepared.prep(SUCHA.buffer(-.5))
for _ in range(900):
    x, y = los.uniform(192, 250), los.uniform(284, 334)
    if SUCH.contains(Point(x, y)): krzak(x, y, los.uniform(.22, .4), los.uniform(.45, .95), ZLT, 6)
ZA = unary_union([twarde_.buffer(1.1), SUCHA, sbox(191, 335, 230, 345)]); nl = las([Polygon([(210, 333.6), (244, 341), (258, 356), (262, 366), (194, 366), (194, 334)]), Polygon([(206, 243), (238, 244), (240, 262), (231, 283), (212, 286), (200, 284), (208, 262)]), Polygon([(209, 292), (232, 292), (233, 306), (210, 307)])], ZA, 62, 60, .22)
for x, y in ((214, 266), (222, 249), (228, 256), (206, 272), (218, 278), (210, 301), (226, 299), (195.4, 285), (203, 288 - 3.4), (229, 270)): krzak(x, y, los.uniform(.9, 1.5), los.uniform(1.2, 2.1), [(.13, .10, .05), (.10, .11, .045)], 24)
print('drzewa', nl, len(Q), flush=True)
# ================= boisko: kosze, piłkochwyty, altana =================
def kosz_b(u, v, s):
    x, y = _pt(u, v); a_ = math.atan2(_pt(.5, .5)[1] - y, _pt(.5, .5)[0] - x)
    with ramka(x, y, G(x, y), a_):
        tube('metal', [(-.9, 0, -.3), (-.9, 0, 2.7), (-.5, 0, 3.15), (.1, 0, 3.25)], [.09, .09, .08, .06], OCY, 8, .4); box('plaster', .1, .14, -.9, .9, 2.85, 3.9, (1.6, 1.6, 1.58), dens=.9); [box('metal', .145, .15, *y_, *z_, (.05, .05, .055), dens=.4) for y_, z_ in (((-.9, .9), (2.85, 2.9)), ((-.9, .9), (3.85, 3.9)), ((-.9, -.85), (2.85, 3.9)), ((.85, .9), (2.85, 3.9)), ((-.3, .3), (3.05, 3.09)), ((-.3, .3), (3.45, 3.49)), ((-.3, -.26), (3.05, 3.49)), ((.26, .3), (3.05, 3.49)))]
        t_ = [2 * pi * k / 14 for k in range(15)]; tube('metal', [(.40 + .225 * math.cos(t), .225 * math.sin(t), 3.05) for t in t_], .012, (1.4, .25, .04), 5, .3); [tube('metal', [(.40 + .22 * math.cos(t), .22 * math.sin(t), 3.04), (.40 + .13 * math.cos(t + .3), .13 * math.sin(t + .3), 2.65)], .005, (1.4, 1.4, 1.4), 3, .05) for t in t_[:-1]]
kosz_b(.02, .5, 1); kosz_b(.98, .5, -1)
def pilko(a, b, h, d=4.0, ok=.42):
    """piłkochwyt: zielone słupy i rzadka siatka, przejezdna"""
    ZI = (.03, .24, .11)
    with ogrodz():
        L_ = math.dist(a, b); n = max(1, round(L_ / d)); f = lambda t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        for k in range(n + 1): x, y = f(k / n); z = G(x, y); tube('metal', [(x, y, z - .3), (x, y, z + h + .1)], .045, ZI, 7, .3)
        z0, z1 = G(*a), G(*b)
        for k in range(int(h / ok) + 1): tube('metal', [(*a, z0 + .1 + k * ok), (*b, z1 + .1 + k * ok)], .005, ZI, 3, .05)
        for k in range(int(L_ / ok) + 1): x, y = f(k * ok / L_); z = z0 + (z1 - z0) * k * ok / L_; tube('metal', [(x, y, z + .1), (x, y, z + h)], .005, ZI, 3, .05)
bo = shapely.affinity.scale(BOISKO, 1.07, 1.09); e_ = list(bo.exterior.coords); pilko(e_[1], e_[2], 5.2); [pilko(e_[2], (e_[2][0] + (e_[3][0] - e_[2][0]) * .3, e_[2][1] + (e_[3][1] - e_[2][1]) * .3), 5.2)]; pilko((e_[2][0] + (e_[3][0] - e_[2][0]) * .3, e_[2][1] + (e_[3][1] - e_[2][1]) * .3), e_[3], 3.0); pilko(e_[3], e_[0], 3.0)
for v in (.25, .55, .85): x, y = _pt(v, 1.18); lawab(x, y, math.atan2(_pt(v, .5)[1] - y, _pt(v, .5)[0] - x), 1.9, True)
def altana(x, y, r=2.4):
    z = G(x, y) + .05
    with ramka(x, y, z, .3):
        S_ = [(r * math.cos(k * pi / 3), r * math.sin(k * pi / 3)) for k in range(6)]
        for k in range(6):
            a, b = S_[k], S_[(k + 1) % 6]; box('deck', a[0] - .07, a[0] + .07, a[1] - .07, a[1] + .07, -.3, 2.25, BRD, dens=.5); belka('deck', (*a, 2.25), (*b, 2.25), .1, .16, BRD); A2, B2_ = [(v[0] * 1.22, v[1] * 1.22, 2.12) for v in (a, b)]; q('roof', [A2, B2_, (0, 0, 3.45), (0, 0, 3.45)], (a[0] + b[0], a[1] + b[1], 4), (.62, .34, .26), dens=.6); q('deck', [A2, B2_, (0, 0, 3.4), (0, 0, 3.4)], (-a[0], -a[1], -4), DUB, dens=.4)
            if k not in (2,): belka('deck', (*[v * .97 for v in a], .85), (*[v * .97 for v in b], .85), .05, .12, BRD); belka('deck', (*[v * .86 for v in a], .45), (*[v * .86 for v in b], .45), .36, .05, (.62, .43, .33)); belka('deck', (*[v * .97 for v in a], .3), (*[v * .97 for v in b], .3), .05, .12, BRD)
        q('deck', [(*S_[0], 0), (*S_[1], 0), (*S_[2], 0), (*S_[3], 0)], (0, 0, 1), (.62, .43, .33), dens=.6); q('deck', [(*S_[3], 0), (*S_[4], 0), (*S_[5], 0), (*S_[0], 0)], (0, 0, 1), (.62, .43, .33), dens=.6); light((0, 0, 2.1), None, .2, .2, (1, .78, .5), 420)
altana(272.6, 351.6); print('boisko', len(Q), flush=True)
# ================= plac zabaw: ławo-ściany z desek, schodki =================
GP = 3.95 + .04; GK = lambda y: G(233.6, y)
def lawosciana(y0, y1):
    """dwustronna ława z kompozytowych listew: od placu szeroka leżanka z oparciem, od piasku siedzisko"""
    zp = GK((y0 + y1) / 2) + .04; PR = [(234.0, zp), (234.0, zp + .45), (232.45, zp + .45), (232.12, zp + 1.38), (231.15, zp + 1.38), (230.85, GP + .46), (230.35, GP + .46), (230.35, GP - .1)]; ns = max(1, round((y1 - y0) / 2.4)); kr = .108
    for (xa, za), (xb, zb) in zip(PR, PR[1:]):
        L_ = math.hypot(xb - xa, zb - za); m = max(1, round(L_ / kr)); nx, nz = (zb - za) / L_, -(xb - xa) / L_; q('deck', [(xa - nx * .03, y0 + .02, za - nz * .03), (xa - nx * .03, y1 - .02, za - nz * .03), (xb - nx * .03, y1 - .02, zb - nz * .03), (xb - nx * .03, y0 + .02, zb - nz * .03)], (nx, 0, nz), (.05, .035, .03), dens=.3)
        for i in range(m):
            t0, t1 = i / m + .06 / m, (i + 1) / m - .06 / m
            for k in range(ns): a, b = y0 + (y1 - y0) * k / ns + .008, y0 + (y1 - y0) * (k + 1) / ns - .008; g_ = los.uniform(.86, 1.12); q('deck', [(xa + (xb - xa) * t0, a, za + (zb - za) * t0), (xa + (xb - xa) * t0, b, za + (zb - za) * t0), (xa + (xb - xa) * t1, b, za + (zb - za) * t1), (xa + (xb - xa) * t1, a, za + (zb - za) * t1)], (nx, 0, nz), tuple(v * g_ for v in KOMP), dens=.9)
    zd = min(zp, GP) - .3; prz = Polygon([(x, z) for x, z in PR] + [(230.35, zd), (234.0, zd)]).buffer(0)
    for y, s in ((y0, -1), (y1, 1)):      # boki z poziomych desek
        for k in range(20):
            za = zd + k * kr; c = prz.intersection(sbox(230, za + .007, 235, za + kr - .007))
            for h in getattr(c, 'geoms', [c]):
                if h.geom_type == 'Polygon' and h.area > .003: X0, _, X1, _ = h.bounds; u = [X0, X1]; g_ = los.uniform(.86, 1.12); q('deck', [(X0, y, za + .007), (X1, y, za + .007), (X1, y, za + kr - .007), (X0, y, za + kr - .007)], (0, s, 0), tuple(v * g_ for v in KOMP), dens=.9)
lawosciana(216.0, 224.4); lawosciana(226.7, 236.8)
for k in range(3): zz = GK(225.5) + .04 + (GP - GK(225.5)) * (k + 1) / 4; box('deck', 233.4 - k * .75, 233.5 - k * .75, 224.4, 226.7, zz - .22, zz + .02, KOMP, dens=.8); q('piach', [(233.4 - k * .75, 224.4, zz), (232.65 - k * .75, 224.4, zz), (232.65 - k * .75, 226.7, zz), (233.4 - k * .75, 226.7, zz)], (0, 0, 1), (1.46, 1.06, .66), dens=.9)
for k in range(9): box('deck', 232.6, 234.2, 237.0 + k * .165 - .1, 237.15 + k * .165 - .1, GK(237) + .06, GK(237) + .16, tuple(v * los.uniform(.86, 1.1) for v in KOMP), dens=.6)
# wieże z brązowych słupów z niebieskimi narożnikami
def wieza(x, y, a=0, w=1.9, H_=3.6, pom=1.4):
    with ramka(x, y, GP, a):
        h2 = w / 2
        for i in range(3):
            for j in range(3):
                if i == 1 and j == 1: continue
                u, v = -h2 + i * h2, -h2 + j * h2; box('deck', u - .06, u + .06, v - .06, v + .06, -.3, H_, DUB, dens=.5)
        for zz in (H_ - .06, pom, .35):
            for s in (-1, 1): belka('deck', (-h2, s * h2, zz), (h2, s * h2, zz), .08, .11, DUB); belka('deck', (s * h2, -h2, zz), (s * h2, h2, zz), .08, .11, DUB)
        for zz, d_ in ((0.02, 1), (H_ - .32, 1)):
            for s in (-1, 1):
                for r in (-1, 1): box('metal', s * h2 - .075, s * h2 + .075, r * h2 - .075, r * h2 + .075, zz, zz + .30, (.10, .42, 1.25), dens=.4)
        box('deck', -h2, h2, -h2, h2, pom + .02, pom + .08, (.5, .36, .28), dens=.5); q('plaster', [(-h2 - .1, -h2 - .1, H_ + .02), (h2 + .1, -h2 - .1, H_ + .02), (h2 + .1, h2 + .1, H_ + .10), (-h2 - .1, h2 + .1, H_ + .10)], (0, 0, 1), (1.25, 1.3, 1.3), dens=.5)
        for s, z0, z1, okn in ((1, pom + .1, pom + 1.1, True), (-1, .4, 1.3, False)):
            box('plaster', h2 * s - .02, h2 * s + .02, .06, h2 - .06, z0, z1, (.62, .64, .66), dens=.7); [box('plaster', h2 * s - .03, h2 * s + .03, .18 + (k % 2) * .3, .38 + (k % 2) * .3, z0 + .15 + (k // 2) * .4, z0 + .4 + (k // 2) * .4, (.10, .11, .12), dens=.5) for k in range(4)]
        for k in range(7): tube('metal', [(-h2, -h2 + .1 + k * .28, .4), (-h2, -h2 + .1 + k * .28, pom)], .009, CZA, 4, .1); kula((-h2, -h2 + .1 + k * .28, .55 + .13 * (k % 4)), .035, (.5, .52, .54), 6)
        for k in range(4): tube('metal', [(-h2, -h2 + .06, .5 + k * .24), (-h2, h2 - .06, .5 + k * .24)], .009, CZA, 4, .1)
        for k in range(5): tube('metal', [(.1, -h2 - .03, .3 + k * .27), (h2 - .1, -h2 - .03, .3 + k * .27)], .02, OCY, 6, .2)
wieza(222.6, 219.6); wieza(218.4, 219.6); box('deck', 219.35, 221.65, 219.1, 220.1, GP + 1.42, GP + 1.48, (.5, .36, .28), dens=.5); [belka('deck', (219.35, y, GP + zz), (221.65, y, GP + zz), .05, .09, DUB) for y in (219.1, 220.1) for zz in (1.75, 2.1)]
with ramka(218.4, 220.6, GP, pi / 2):      # zjeżdżalnia
    Z_ = [(0, 1.46), (.35, 1.42), (2.3, .42), (2.9, .28), (3.2, .27)]
    for (a, za), (b, zb) in zip(Z_, Z_[1:]): q('metal', [(a, -.27, za), (b, -.27, zb), (b, .27, zb), (a, .27, za)], (za - zb, 0, b - a), (.95, .97, 1.0), dens=.7); [belka('deck', (a, s * .3, za + .1), (b, s * .3, zb + .1), .05, .26, DUB) for s in (-1, 1)]
# dwa żółto-czarne sześciany stojące na narożu
from mathutils import Matrix
def szescian(x, y, a, b=1.3):
    M_ = Matrix.Rotation(a, 3, 'Z') @ Matrix.Rotation(math.atan(math.sqrt(2)), 3, Vector((1, -1, 0)).normalized()); c = Vector((x, y, GP + b * .5 * math.sqrt(3) + .18)); N_ = [Vector((i, j, k)) * b / 2 for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]; W_ = [c + M_ @ v for v in N_]
    for i in range(8):
        kula(tuple(W_[i]), .11, CZA, 8)
        for j in range(i + 1, 8):
            if abs((N_[i] - N_[j]).length - b) < .01: tube('metal', [tuple(W_[i]), tuple(W_[j])], .035, OCY, 7, .3)
    for ax in range(3):
        for s in (-1, 1):
            n = Vector([s if k == ax else 0 for k in range(3)]); e1 = Vector([1 if k == (ax + 1) % 3 else 0 for k in range(3)]); e2 = Vector([1 if k == (ax + 2) % 3 else 0 for k in range(3)]); wn = M_ @ n; g_ = wn.z > 0; f = c + wn * b * .49; E1, E2 = M_ @ e1 * b * .44, M_ @ e2 * b * .44; q('plaster', [tuple(f - E1 - E2), tuple(f + E1 - E2), tuple(f + E1 + E2), tuple(f - E1 + E2)], tuple(wn), ZOLT if g_ else (.05, .05, .055), dens=1)
            for k in range(7): u, v = los.uniform(-.75, .75), los.uniform(-.75, .75); p = f + E1 * u + E2 * v; tube('metal', [tuple(p), tuple(p + wn * .05), tuple(p + wn * .07)], [.055, .045, .01], [(.05, .22, .75), (1.7, .95, .03), (.05, .22, .75)][k % 3] if g_ else (1.2, .06, .05), 7, .3)
    for t in (a + .9, a + 3.6): d = Vector((math.cos(t), math.sin(t), 0)); r0 = c + d * .55; tube('metal', [tuple(r0 + Vector((0, 0, .25))), tuple(c + d * 1.25 + Vector((0, 0, .15))), tuple(c + d * 1.6 + Vector((0, 0, -.5))), (*(c + d * 1.7)[:2], GP - .1)], .04, OCY, 8, .3)
szescian(226.2, 224.0, .3); szescian(224.4, 226.4, 1.5)
def kopula(x, y, r=2.5, h=2.35):
    with ramka(x, y, GP, 0):
        P_ = lambda k, t: (r * math.cos(t) * math.cos(k * pi / 8), r * math.cos(t) * math.sin(k * pi / 8), h * math.sin(t)); T_ = np.linspace(0, pi / 2 * .97, 8)
        for k in range(8): tube('metal', [P_(2 * k, t) for t in T_], .05, (.24, .15, .11), 7, .3)
        for k in range(16):
            for i in range(3, 7):
                n = Vector(P_(k + .5, (T_[i] + T_[i + 1]) / 2)); q('plaster', [P_(k, T_[i]), P_(k + 1, T_[i]), P_(k + 1, T_[i + 1]), P_(k, T_[i + 1])], tuple(n), (.055, .056, .06), dens=.5); q('plaster', [P_(k, T_[i]), P_(k + 1, T_[i]), P_(k + 1, T_[i + 1]), P_(k, T_[i + 1])], tuple(-n), (.055, .056, .06), dens=.4)
            tube('metal', [tuple(Vector(P_(k, .62)) * 1.012), tuple(Vector(P_(k + .5, .95)) * 1.012), tuple(Vector(P_(k + 1, .62)) * 1.012)], .018, (1.5, 1.5, 1.5), 5, .2); tube('metal', [P_(k, .30), P_(k + 1, .30)], .03, (.24, .15, .11), 6, .2); kula(tuple(Vector(P_(k + .5, .8)) * 1.02), .05, (.6, .62, .64), 6)
        for k in range(12): a = k * pi / 6; X, Y = 1.5 * math.cos(a), 1.5 * math.sin(a); tube('metal', [(X, Y, h * .78), (X, Y, .5)], .014, CZA, 4, .1); tube('metal', [(X, Y, .5), (X, Y, .53)], [.14, .14], (.6, .62, .64), 9, .2)
kopula(215.2, 231.4)
def tor(x, y, a):
    with ramka(x, y, GP, a):
        P_ = [(2.5 * math.cos(k * pi / 7), 1.55 * math.sin(k * pi / 7)) for k in range(14)]
        for k, (u, v) in enumerate(P_):
            tube('metal', [(u, v, -.2), (u, v, 1.3)], .05, CZA, 8, .4); tube('metal', [(u, v, 1.3), (u, v, 1.33), (u, v, 1.35)], [.055, .055, .02], (.6, .62, .64), 8, .2); w = P_[(k + 1) % 14]
            if k % 3 != 2: tube('metal', [(u, v, 1.05), (*w, 1.05)], .02, (.95, .97, 1), 6, .3)
            if k % 2: tube('metal', [(u * .82, v * .82, .36), (u * .82, v * .82, .41)], [.17, .17], CZA, 10, .3); tube('metal', [(u, v, .38), (u * .82, v * .82, .38)], .02, CZA, 5, .1)
        for v in (-.55, .5): box('metal', -1.6, 1.6, v - .07, v + .07, 1.12, 1.26, LIM, dens=.6); [tube('metal', [(s * 1.5, v, -.2), (s * 1.5, v, 1.12)], .045, CZA, 7, .3) for s in (-1, 1)]
        for k in range(4): u = -1.0 + k * .66; [tube('metal', [(u, v, 1.12), (u, v, .42)], .008, CZA, 4, .1) for v in (-.55, .5)]; box('deck', u - .1, u + .1, -.55, .5, .38, .42, (.5, .36, .28), dens=.4)
tor(224.6, 232.4, .4)
with ramka(214.4, 224.4, GP, pi / 2):      # zestaw antracytowo-limonkowy
    for u in (-2.5, -.8, .9, 2.5):
        for v in (-.95, .95): box('metal', u - .05, u + .05, v - .05, v + .05, -.3, 2.2, (.07, .075, .085), dens=.4)
    for v in (-.95, .95): belka('metal', (-2.5, v, 2.15), (2.5, v, 2.15), .08, .1, LIM if v > 0 else (.07, .075, .085))
    [belka('metal', (u, -.95, 2.15), (u, .95, 2.15), .07, .08, (.07, .075, .085)) for u in (-2.5, -.8, .9, 2.5)]; box('plaster', -2.52, -2.48, -.85, .85, .2, 1.9, LIM, dens=.9); [box('plaster', -2.54, -2.46, -.6 + (k % 2) * .75, -.15 + (k % 2) * .75, .45 + (k // 2) * .7, .9 + (k // 2) * .7, (.06, .065, .07), dens=.6) for k in range(4)]
    for k in range(7): tube('metal', [(-.8 + .243 * k, .95, .2), (-.8 + .243 * k, .95, 2.1)], .009, CZA, 4, .1); tube('metal', [(-.8, .95, .3 + k * .27), (.9, .95, .3 + k * .27)], .009, CZA, 4, .1)
    for k in range(7): tube('metal', [(.9, -.9, .3 + k * .27), (.9, .9, .3 + k * .27)], .018, OCY, 6, .2)
    for k in range(5): tube('metal', [(1.2 + k * .28, -.95, 2.15), (1.2 + k * .28, .95, 2.15)], .02, OCY, 6, .2)
with ramka(220.6, 235, GP, 0):      # huśtawka łańcuchowa z bocianim gniazdem
    for s in (-1, 1): tube('metal', [(s * 1.6, -.8, -.1), (s * 1.45, 0, 2.2), (s * 1.6, .8, -.1)], .045, OCY, 7, .3)
    tube('metal', [(-1.45, 0, 2.2), (1.45, 0, 2.2)], .05, OCY, 7, .3); tube('metal', [(.5 * math.cos(k * pi / 6), .5 * math.sin(k * pi / 6), .5) for k in range(13)], .045, NIE, 7, .3); [tube('metal', [(s * .5, 0, .5), (s * .6, 0, 2.2)], .012, OCY, 4, .1) for s in (-1, 1)]; q('metal', [(-.42, -.42, .48), (.42, -.42, .48), (.42, .42, .48), (-.42, .42, .48)], (0, 0, 1), CZA, dens=.4)
with ramka(217, 227.4, GP, .6): tube('metal', [(0, 0, -.1), (0, 0, .35)], [.09, .09], OCY, 8, .3); box('metal', -.45, .45, -.05, .05, .35, .85, (1.3, .08, .06), dens=.5); box('metal', .3, .5, -.05, .05, .85, 1.1, (1.3, .08, .06), dens=.5); tube('metal', [(.25, -.25, .95), (.25, .25, .95)], .015, CZA, 6, .2)      # bujak
with ramka(227.6, 219.0, GP, 0): tube('metal', [(0, 0, 0), (0, 0, .12), (0, 0, .18)], [.9, .95, .9], (.35, .37, .4), 16, .4); tube('metal', [(0, 0, .15), (0, 0, .85)], .04, OCY, 7, .3); tube('metal', [(.38 * math.cos(k * pi / 6), .38 * math.sin(k * pi / 6), .85) for k in range(13)], .02, LIM, 6, .2)      # mała karuzela
for a, b in (((211.4, 216.2), (230.4, 216.2)), ((211.2, 216.6), (211.2, 236.6)), ((211.6, 237.1), (230.2, 237.4))):      # grafitowe ogrodzenie panelowe na niskim murku z desek
    n = round(math.dist(a, b) / 2.5)
    for k in range(n):
        if a[1] < 217 and k in (4,): continue
        u, v = [(a[0] + (b[0] - a[0]) * t / n, a[1] + (b[1] - a[1]) * t / n) for t in (k, k + 1)]
        with ogrodz():
            zu, zv = G(*u), G(*v); [belka('deck', (*u, zu + .08 + j * .13), (*v, zv + .08 + j * .13), .05, .115, KOMP, .4) for j in range(2)]; tube('metal', [(*u, zu - .2), (*u, zu + 1.35)], .03, GRF, 4, .3); [tube('metal', [(*u, zu + z), (*v, zv + z)], .008, GRF, 4, .1) for z in (.36, .8, 1.25)]
            for j in range(1, 25): t = j / 25; p = (u[0] + (v[0] - u[0]) * t, u[1] + (v[1] - u[1]) * t); zz = zu + (zv - zu) * t; tube('metal', [(*p, zz + .32), (*p, zz + 1.3)], .005, GRF, 3, .05)
tab('regul', 221.9, 215.6, -pi / 2, .9, .6, 1.1, GRF); print('plac zabaw', len(Q), flush=True)
# ================= plac wodny: łuki, słupki, grzybek =================
zw = lambda x, y: G(x, y) + .05
def dzwon(x, y, k1, k2, k3, h=1.05): z = zw(x, y); tube('plaster', [(x, y, z), (x, y, z + .06), (x, y, z + .30), (x, y, z + .36)], [.34, .33, .17, .15], k1, 14, .8); tube('plaster', [(x, y, z + .36), (x, y, z + h - .2)], .15, k2, 14, .8); tube('plaster', [(x, y, z + h - .2), (x, y, z + h - .05), (x, y, z + h)], [.16, .15, .11], k3, 14, .6)
BIW, FIO, POM = (1.55, 1.55, 1.53), (.30, .16, .62), (1.65, .50, .04)
for cx, cy, a, L_ in ((240.6, 230.4, .15, 2.2),):
    p, r = (cx - L_ / 2 * math.cos(a), cy - L_ / 2 * math.sin(a)), (cx + L_ / 2 * math.cos(a), cy + L_ / 2 * math.sin(a)); [dzwon(*v, POM, ZOLT, NIE) for v in (p, r)]; z = zw(cx, cy) + 1.0; tube('plaster', [(cx - L_ / 2 * math.cos(t) * math.cos(a), cy - L_ / 2 * math.cos(t) * math.sin(a), z + 1.35 * math.sin(t)) for t in np.linspace(0, pi, 17)], .105, BIW, 12, .8)
for x, y, a in ((236.6, 229.8, -.6), (237.4, 221.6, .8)):
    dzwon(x, y, ZOLT, FIO, (1.4, .5, .75)); z = zw(x, y) + 1.0; T_ = np.linspace(0, 2.0, 10); P_ = [(x + (1.0 - math.cos(t)) * .8 * math.cos(a), y + (1.0 - math.cos(t)) * .8 * math.sin(a), z + 1.5 * math.sin(t)) for t in T_]; tube('plaster', P_, [.10 - .003 * k for k in range(10)], BIW, 11, .8); kula(P_[-1], .12, FIO, 9, 'plaster')
x, y = 241.6, 224.2; z = zw(x, y); tube('plaster', [(x, y, z), (x, y, z + .75)], [.13, .10], POM, 12, .7); tube('plaster', [(x, y, z + .72), (x, y, z + .75), (x, y, z + .92), (x, y, z + 1.05)], [.40, .44, .30, .03], (.10, .75, .35), 16, .8); [kula((x + .33 * math.cos(k * 1.26), y + .33 * math.sin(k * 1.26), z + .86), .06, NIE, 6, 'plaster') for k in range(5)]
box('deck', 244.4, 246.4, 220, 222, G(245, 221) + .04, G(245, 221) + .16, (.22, .16, .13), dens=.7)
# ================= scena z cegły, budka, siłownia, tablica =================
zs = G(254, 216); c_ = list(SCE.exterior.coords); [q('brick', [(*a, zs - .4), (*b, zs - .4), (*b, zs + .46), (*a, zs + .46)], (b[1] - a[1], a[0] - b[0], 0), (1.15, .62, .5), dens=.9) for a, b in krawedzie(SCE)]
for h in [SCE.difference(SCE.buffer(-.4)), SCE.buffer(-.4)]:
    for t in shapely.constrained_delaunay_triangles(h).geoms: e = list(t.exterior.coords)[:3]; q('brick' if h.area < 14 else 'paving', [(*p, zs + (.47 if h.area < 14 else .40)) for p in e + [e[2]]], (0, 0, 1), (1.15, .62, .5) if h.area < 14 else (1.0, .62, .5), dens=.8)
with ramka(268.5, 208.4, G(268.5, 208.4), pi / 2):      # budka z lodami
    box('deck', -1.3, 1.3, -1.9, 1.9, .1, 2.5, (1.5, 1.3, 1.0), 'r', dens=.7); [box('deck', 1.3, 1.36, u0, u1, z0, z1, (1.5, 1.3, 1.0), dens=.6) for u0, u1, z0, z1 in ((-1.9, 1.9, .1, 1.0), (-1.9, 1.9, 2.2, 2.5), (-1.9, -1.5, 1.0, 2.2), (1.5, 1.9, 1.0, 2.2))]; q('glow', [(1.2, -1.5, 1.0), (1.2, 1.5, 1.0), (1.2, 1.5, 2.2), (1.2, -1.5, 2.2)], (1, 0, 0), (1, .74, .44, .30), dens=0); box('deck', 1.3, 1.75, -1.6, 1.6, .98, 1.03, (.8, .5, .35), dens=.5); box('metal', -1.6, 1.9, -2.2, 2.2, 2.5, 2.62, (.62, .16, .12), dens=.6); obraz('lody', [(1.38, -1.55, 2.66), (1.38, 1.55, 2.66), (1.38, 1.55, 3.25), (1.38, -1.55, 3.25)], (1, 0, 0)); box('deck', 1.3, 1.37, -1.6, 1.6, 2.62, 3.28, (.8, .5, .35), dens=.4); light((1.9, 0, 2.4), (.3, 0, -1), .3, 2, (1, .78, .5), 260)
def silka(x, y, a, k):
    ZIS = (.03, .30, .22); BEZ = (1.25, 1.12, .86)
    with ramka(x, y, G(x, y), a):
        for s in (-1, 1): tube('metal', [(0, s * .42, -.2), (0, s * .42, 2.05)], .055, ZIS, 8, .4)
        box('plaster', -.02, .02, -.34, .34, 1.05, 1.95, (1.45, 1.48, 1.45), dens=.7); obraz('silka', [(.03, -.3, 1.1), (.03, .3, 1.1), (.03, .3, 1.9), (.03, -.3, 1.9)], (1, 0, 0))
        for s in (-1, 1):
            tube('metal', [(s * .1, 0, .55), (s * .75, 0, .55), (s * .75, 0, 0)], .035, BEZ, 7, .3)
            if k % 2: box('plaster', s * .75 - .2, s * .75 + .2, -.2, .2, .55, .60, (1.2, .1, .07), dens=.4); tube('metal', [(s * .5, -.3, 1.25), (s * .45, -.3, .7), (s * .45, .3, .7), (s * .5, .3, 1.25)], .02, BEZ, 6, .2)
            else: [tube('metal', [(s * .7, r * .2, 1.4), (s * .7, r * .2, .25), (s * .95, r * .2, .2)], .025, BEZ, 6, .2) for r in (-1, 1)]; tube('metal', [(s * .7, -.35, 1.4), (s * .7, .35, 1.4)], .022, (1.2, .1, .07), 6, .2)
for k, (x, y, a) in enumerate(((235.6, 241.2, -1.3), (238.2, 243.8, -1.0), (243.2, 243.4, -1.5), (244.6, 239.6, -1.9))): silka(x, y, a, k)
tab('plan', 246.6, 238.4, -.9, 1.5, 1.0, 1.0, GRF); [tube('metal', [(x, y, G(x, y) - .1), (x, y, G(x, y) + .85), (x, y, G(x, y) + .87)], [.05, .05, .02], GRF, 8, .3) for x, y in ((246.4, 205.4), (246.4, 206.8 + 4.2), (246.4, 212.2), (246.4, 214))]
# ================= budynek 2b, parking, schody =================
_kod = (TU / 'plaza.py').read_text().split('\n'); _od = next(k for k, l in enumerate(_kod) if l.startswith('# --- pawilon z czerwonym dachem')); _do = next(k for k, l in enumerate(_kod) if l.startswith('sign_ = None')); BW = (1.75, 1.72, 1.65); exec('\n'.join(_kod[_od:_do])); zb = z
obraz('wcm', [(196.75, 223.46, zb + 1.35), (197.1, 223.46, zb + 1.35), (197.1, 223.46, zb + 1.7), (196.75, 223.46, zb + 1.7)], (0, -1, 0)); obraz('wcd', [(198.35, 223.46, zb + 1.35), (198.7, 223.46, zb + 1.35), (198.7, 223.46, zb + 1.7), (198.35, 223.46, zb + 1.7)], (0, -1, 0)); obraz('gablota', [(200.05, 223.46, zb + 1.0), (201.35, 223.46, zb + 1.0), (201.35, 223.46, zb + 1.95), (200.05, 223.46, zb + 1.95)], (0, -1, 0)); obraz('nr2b', [(195.52, 224.6, zb + 1.9), (195.52, 224.15, zb + 1.9), (195.52, 224.15, zb + 2.2), (195.52, 224.6, zb + 2.2)], (-1, 0, 0))
for k in range(1, 14): U_(sbox(208.4 + 2.6 * k, 199.8, 208.46 + 2.6 * k, 204.6), 'paving', (1.5, 1.48, 1.4), 3, .3, .045)
for x, y, a in ((217.6, 202.3, pi / 2), (233.2, 202.2, pi / 2)): zaparkuj(x, y, a)      # mało samochodów
with ramka(203.4, 204.4, G(203.4, 204.4), 0):      # drewniana wiata śmietnikowa z czerwonym dachem
    [box('deck', u - .06, u + .06, v - .06, v + .06, -.3, 2.2, DUB, dens=.4) for u in (-2.2, 2.2) for v in (-1.4, 1.4)]; [box('deck', -2.2, 2.2, -1.42, -1.38, .1 + k * .17, .24 + k * .17, (.45, .30, .23), dens=.4) for k in range(11)]; [box('deck', s * 2.2 - .02, s * 2.2 + .02, -1.4, 1.4, .1 + k * .17, .24 + k * .17, (.45, .30, .23), dens=.4) for k in range(11) for s in (-1, 1)]; polac((-2.5, -1.8, 2.15), (2.5, -1.8, 2.15), (2.5, 0, 2.95), (-2.5, 0, 2.95), (2.0, .92, .78), .6); polac((2.5, 1.8, 2.15), (-2.5, 1.8, 2.15), (-2.5, 0, 2.95), (2.5, 0, 2.95), (2.0, .92, .78), .6)
[kubel(202.2 + k * .85, 204, pi / 2, c) for k, c in enumerate(((1.6, 1.15, .04), (.05, .28, .85), (.05, .34, .14)))]
for k in range(12):      # schody terenowe do Retmańskiej
    x = 206 - k * .9; z = G(x - .45, 239.8); box('plaster', x - .9, x - .75, 238.8, 240.9, z - .3, z + .12, BETO, dens=.6); q('paving', [(x - .9, 238.8, z + .10), (x, 238.8, z + .10), (x, 240.9, z + .10), (x - .9, 240.9, z + .10)], (0, 0, 1), CZE, dens=.7)
tube('metal', [(195.4, 241.1, G(195.4, 241.1) + .95), (206, 241.1, G(206, 241.1) + .95)], .025, GRF, 6, .3); [tube('metal', [(x, 241.1, G(x, 241.1) - .1), (x, 241.1, G(x, 241.1) + .95)], .02, GRF, 6, .2) for x in np.linspace(195.4, 206, 6)]
# ================= domki i ogrody przy Retmańskiej =================
DOMY_ZR |= {11, 10, 8}; domy()
for a, b in (((192.6, 332.6), (229, 333.8)),):      # siatka na białych słupkach z betonową podmurówką, za nią świerki
    n = 15
    for k in range(n): u, v = [(a[0] + (b[0] - a[0]) * t / n, a[1] + (b[1] - a[1]) * t / n) for t in (k, k + 1)]; siatka(u, v, 1.5, (.55, .58, .56), 2.5, (1.3, 1.3, 1.28)); belka('plaster', (*u, G(*u) + .1), (*v, G(*v) + .1), .1, .3, BETO, .4)
for p, h, kol in (([(208, 242.4), (218, 241.8), (230, 240.6), (233.6, 240.4)], 1.4, GRF), ([(232.4, 262), (228, 272), (229.6, 283)], 1.4, (.1, .26, .16)), ([(210, 262), (222, 262.4), (232, 262)], 1.3, (.1, .26, .16)), ([(208, 243), (209.6, 262), (208, 286.4)], 1.4, (.3, .42, .32))):
    for a, b in zip(p, p[1:]):
        n = max(1, round(math.dist(a, b) / 5)); [siatka(*[(a[0] + (b[0] - a[0]) * t / n, a[1] + (b[1] - a[1]) * t / n) for t in (k, k + 1)], h, kol) for k in range(n)]
for k in range(9): panele((192.6, 243.5 + 2.6 * k), (192.6, 246.1 + 2.6 * k), 1.6, (.42, .20, .15))
for x0, y0, w_, h_ in ((212, 266, 5, 7), (220, 268, 4.5, 6), (213, 279, 6, 4)):      # grządki na działkach
    for k in range(int(h_ / 1.1)): U_(sbox(x0, y0 + k * 1.1, x0 + w_, y0 + k * 1.1 + .7), 'piach', (.42, .30, .22), 2, .8, .10, .1)
for x, y, h in ((216, 276, 4.5), (225, 279, 5), (218.5, 263.6, 4.2), (205, 262.6, 5), (199.6, 260.5, 5.5), (203.6, 284, 5), (227, 246.4, 4.6)): drzewo(x, y, G(x, y), h, 12)
with ramka(228.6, 252, G(228.6, 252), .2):      # zielony tunel foliowy
    T_ = np.linspace(0, pi, 9)
    for u0, u1 in ((-3, -1), (-1, 1), (1, 3)): [q('plaster', [(u0, 1.6 * math.cos(a), 2.1 * math.sin(a)), (u1, 1.6 * math.cos(a), 2.1 * math.sin(a)), (u1, 1.6 * math.cos(b), 2.1 * math.sin(b)), (u0, 1.6 * math.cos(b), 2.1 * math.sin(b))], (0, math.cos((a + b) / 2), math.sin((a + b) / 2)), (.62, .95, .82), dens=.5) for a, b in zip(T_, T_[1:])]
    for u in (-3, 3): [q('plaster', [(u, 1.6 * math.cos(a), 2.1 * math.sin(a)), (u, 1.6 * math.cos(b), 2.1 * math.sin(b)), (u, 0, 0), (u, 0, 0)], (u, 0, 0), (.58, .90, .78), dens=.4) for a, b in zip(T_, T_[1:])]
print('całość', len(Q), flush=True)
# ================= dane dla gry =================
WODA = RZEKA; OBSZ = LAD.intersection(TER); BUD = [b for k, b in enumerate(BUD) if D['bud'][k]['i'] not in (8, 10, 11)] + [BUDK]; NAWY = [(unary_union([PIAB, PIAG, PZAB, ZWI]), 6), (unary_union([CZP, ZOS, CZS, SLS, SCH, PLAC, PARK, CZPAS, BRUK, BOISKO]), 2), (unary_union([KLP, PDK, SHK]), 2)]; KOR_ = PODJ = Polygon()
CZYSTE = unary_union([KLP.buffer(-.15), PDK, SHK, ZOS.buffer(-.1), CZP, CZPAS, SCH.buffer(-.1), sbox(230, 224.6, 235, 226.5), PWOD.intersection(sbox(234, 225, 245, 227))])
SO = list(np.linspace(4, TRASA.length - 4, 22)); SZER = lambda s: 12; MAPA = [XG[0], YG[0], XG[1], YG[1]]; META = dict(miejsce=['Boisko', [205, 331.1, 1.571]]); NAPISY = [('Plaża', 262, 262, 0, 10), ('Boisko', 258, 327, 50, 8)]
