# Park im. Polskich Żołnierzy Łączności między Pułtuską a Wolskiego i ulica Wolskiego z liceum aż do centrum. Według zdjęć, zdjęcia satelitarnego i mapy OSM. Nakładka na sektory pogodna i miasto (wytnij.py).
XG, YG = (-224, -44), (92, 232)
SP5 = Point(-165, 195); _wol = max((r['p'] for r in D['dro'] if 'Wolskiego' in r['n']), key=len); WOL = LineString(_wol); TRASA = LineString([(-223, 181.8), (-196, 183), (-184, 188), (-176, 204.8), (-150, 205.2), (-137.4, 202.3), (-134.8, 195.5), (-94.3, 196.6), (-88.4, 197)] + [p for p in _wol[::-1] if 96 < p[1] < 196])
_r = json.load(open(A / 'pogodna.json')); _rt = _r['teren']; _rn = _rt['nx'] * _rt['ny']; _rb = np.frombuffer(zlib.decompress(base64.b64decode(_r['grunt'])), 'u1'); PLN = (np.cumsum((_rb[:_rn].astype(int) + (_rb[_rn:2 * _rn].astype(int) << 8)).reshape(_rt['ny'], _rt['nx']), 1) & 65535) / 200 - 5
def _baza(X, Y):      # ten sam teren co w Pogodnej i w mieście, z łagodnym przejściem na ich styku
    X, Y = np.asarray(X, float), np.asarray(Y, float); a = map_coordinates(MIA, [(Y - _i['y']) / 2, (X - _i['x']) / 2], order=1, mode='nearest'); b = map_coordinates(PLN, [(Y - _rt['y']) / 2, (X - _rt['x']) / 2], order=1, mode='nearest'); k = gladko((X + 140) / 12); return b * (1 - k) + a * k
SZWY = lambda X, Y, z, w: _baza(X, Y)
PLASKO += [(sbox(-208, 180, -100, 208), lambda X, Y: _baza(X, Y) + .24, 7), (sbox(-184, 184, -168, 205), 31.95, 5)]
def ZNAKI():
    im, d = _im(420, 90, (18, 36, 74)); d.rectangle([0, 74, 419, 89], fill=(40, 190, 190)); _txt(d, 420, 4, 'im. Polskich Żołnierzy', 30); _txt(d, 420, 36, 'Łączności', 30); _wstaw('lacz', im)
    im, d = _im(420, 210, (196, 200, 204)); rr = random.Random(4)
    for k in range(46):
        x, y, c = rr.randrange(420), rr.randrange(210), rr.choice([(210, 40, 90), (40, 130, 200), (30, 160, 90), (240, 190, 40), (30, 30, 40), (150, 60, 180), (250, 250, 250)]); r = rr.randrange(12, 44)
        if k % 3: d.arc([x - r, y - r, x + r, y + r], rr.randrange(360), rr.randrange(360) + 200, fill=c, width=rr.randrange(4, 11))
        else: d.polygon([(x, y - r), (x + r * .5, y - r * .2), (x + r, y + r * .3), (x + r * .1, y + r * .4), (x - r * .5, y + r), (x - r * .6, y)], fill=c)
    _wstaw('graf', im); im, d = _im(420, 60, (244, 240, 228)); d.rectangle([3, 3, 416, 56], outline=(120, 30, 40), width=3); _txt(d, 420, 12, 'LICEUM OGÓLNOKSZTAŁCĄCE', 25, (120, 30, 40)); _wstaw('lic', im)
    im, d = _im(90, 90, (28, 82, 168)); _txt(d, 90, 4, 'P', 66); _wstaw('pP', im); im, d = _im(200, 40, (24, 60, 130)); _txt(d, 200, 6, 'ul. Wolskiego', 23); _wstaw('ulw', im)
# ==== SCENA
TER = unary_union([sbox(-223, 172, -96, 214), sbox(-106, 110, -44, 232)]); LAD = TER.buffer(1); BLISKO = TER
exec((TU / 'wschod_wspolne.py').read_text()); wez('sektor_marina.py', 'tab'); wez('sektor_plaza.py', 'GRF', 'KOMP', 'belka', 'kula', 'BETO'); los = random.Random(47); BUDT = unary_union(BUD); CZA = (.03, .03, .033); OCY = (.62, .64, .67)
KOS, OBR, SZA_, ASFS = (1.22, .74, .47), (1.62, 1.02, .56), (.98, .95, .90), (.92, .92, .95); U_ = lambda P_, *a, **k: ukladaj(P_.intersection(TER), *a, **k)
# ================= obrysy =================
def owal(x0, x1, cy, r, n=14): return Polygon([(x1 - r + r * math.cos(t), cy + r * math.sin(t)) for t in np.linspace(-pi / 2, pi / 2, n)] + [(x0, cy + r), (x0, cy - r)])
PET = owal(-184, -133.2, 194.7, 12.2); SRO = owal(-166.6, -138.6, 194.7, 7.3).buffer(1).buffer(-1); PLA = Point(-176.4, 194.7).buffer(7.6); OKR = Point(-177.6, 194.7).buffer(10.2)
ALN = sbox(-200, 202.2, -141, 207); ALS = sbox(-200, 182.4, -143, 187.2); ALZ = sbox(-196.8, 182.4, -193.2, 207); ALP = sbox(-196, 192.9, -183, 196.5); ALE = LineString([(-136, 195.5), (-94.3, 196.6), (-90.2, 197.4)]).buffer(2.1, cap_style='flat'); CHP = LineString([(-223, 197.4), (-218.8, 198.9), (-196, 199.4)]).buffer(1.1, cap_style='flat')
WJZ = LineString([(-223, 181.9), (-209, 182.4), (-200, 182.9)]).buffer(2.8, cap_style='flat'); PAZ = sbox(-215.4, 183.6, -200.6, 198.2); PAW = sbox(-129.4, 200.2, -96.4, 209.6); SKA = sbox(-128.6, 185.6, -110.4, 193.2)
ALEJE = unary_union([PET.difference(SRO), PLA, OKR, ALN, ALS, ALZ, ALP, ALE]).difference(SRO.difference(PLA)); KLO = [Polygon([(-192.4, 197.4), (-187.2, 197.4), (-184.6, 201.4), (-192.4, 201.4)]), Polygon([(-192.4, 192), (-187.2, 192), (-184.6, 188), (-192.4, 188)])]
luk = lambda a0, a1, r0=7.7, r1=9.6: Polygon([(-176.4 + r0 * math.cos(t), 194.7 + r0 * math.sin(t)) for t in np.linspace(a0, a1, 12)] + [(-176.4 + r1 * math.cos(t), 194.7 + r1 * math.sin(t)) for t in np.linspace(a1, a0, 12)])
LUK = [luk(1.95, 2.85), luk(-2.85, -1.95)]; TRW = unary_union([sbox(-168.4, 187.4, -160, 190.4), sbox(-168.4, 199, -160, 202)]).difference(PLA.buffer(1.6)).difference(SRO); ZIEL_ = unary_union(KLO + LUK); ALEJE = ALEJE.difference(ZIEL_)
RON = Point(-85.4, 222.2); JEZ = unary_union([WOL.buffer(3.05, cap_style='flat'), RON.buffer(7.6), LineString([(-83, 226), (-77, 235)]).buffer(3), LineString([(-89, 208.2), (-94.3, 207.8), (-97, 207.6)]).buffer(2.4)]).difference(RON.buffer(3.4)); CHW = WOL.buffer(4.6, cap_style='flat').union(RON.buffer(9.6)).difference(JEZ).difference(RON.buffer(4)); CHW = CHW.difference(sbox(-100, 205.2, -90, 210.4))
HDM = unary_union([b.buffer(.1) for b in BUD]); twarde_ = unary_union([ALEJE, WJZ, PAZ, PAW, SKA, CHP, JEZ, CHW, HDM, RON.buffer(3.4)])
# ================= nawierzchnie =================
OBK = ALEJE.difference(ALEJE.buffer(-.46)); U_(ALEJE.buffer(-.46), 'paving', KOS, 3, .9, .05, .11); U_(OBK, 'paving', OBR, 3, .7, .052, .09, True)
U_(WJZ.union(LineString([(-223, 181.9), (-200, 182.9)]).buffer(2.8)).difference(ALEJE), 'asphalt', ASF_(), 4, .9, .03); U_(PAZ.difference(unary_union([WJZ, ALEJE])), 'paving', SZA_, 3, .8, .035, .05); U_(CHP.difference(unary_union([ALEJE, PAZ])), 'paving', (1.18, .62, .5), 3, .8, .05, .05, True); U_(PAW.difference(JEZ), 'paving', (1.02, .78, .66), 3, .9, .035, .08); U_(SKA, 'asphalt', ASFS, 3, .9, .045)
U_(JEZ, 'asphalt', ASF_(), 4, 1.0, .03); U_(CHW.difference(unary_union([ALE, PAW, HDM])), 'paving', (1.18, .64, .52), 3, .8, .10, .06, True); U_(RON.buffer(3.4), 'cobble', (1, .98, .94), 2, .8, .14, .05, True)
RAB = nier(sbox(-164.6, 190.2, -145.4, 199.4).buffer(1.2), .4, .9).intersection(SRO.buffer(-.9)); U_(RAB, 'piach', (.24, .15, .11), 2, .9, .07, .18); [U_(k, 'piach', (.52, .44, .26), 2, .8, .05, .15) for k in KLO]; LIS = ALE.buffer(1.9).difference(ALE).intersection(sbox(-131, 190, -95, 204)); U_(LIS.difference(unary_union([PAW, SKA, JEZ, CHW])), 'piach', (.92, .42, .20), 2, .9, .05, .22)
TRA = LAD.intersection(TER).difference(unary_union([twarde_, RAB, LIS, *KLO])); U_(TRA, 'grass', (.95, .92, .58), 4, .7, .03, .1)
for x0, y0, x1, y1 in [(-215.2, 185 + 2.6 * k, -210.6, 185.06 + 2.6 * k) for k in range(6)] + [(-205.4, 185 + 2.6 * k, -200.8, 185.06 + 2.6 * k) for k in range(6)] + [(-128.6 + 2.6 * k, 200.4, -128.54 + 2.6 * k, 204.8) for k in range(13)]: U_(sbox(x0, y0, x1, y1), 'paving', (1.6, 1.58, 1.5), 3, .3, .05)
U_(sbox(-125.9, 200.5, -120.9, 204.7).difference(sbox(-123.5, 200, -123.4, 205)), 'paving', (.10, .28, .75), 3, .5, .043)
for y in np.arange(114, 200, 6.5):      # linia przerywana na Wolskiego
    s = WOL.project(Point(-85, float(y))); p, r = WOL.interpolate(s), WOL.interpolate(s + 3); U_(LineString([p, r]).buffer(.06, cap_style='flat'), 'paving', (1.7, 1.68, 1.6), 3, .3, .042)
pz_ = WOL.project(Point(-88.4, 198.6)); c_ = WOL.interpolate(pz_)
for k in range(-2, 3): U_(sbox(c_.x - .25 + k * 1.05, c_.y - 1.9, c_.x + .25 + k * 1.05, c_.y + 1.9), 'paving', (1.7, 1.68, 1.6), 3, .4, .043)
print('teren', len(Q), flush=True)
# ================= meble parku =================
def lawap(x, y, a, op=True, dl=1.9):
    """parkowa ławka: brązowe listwy na czarnych żeliwnych nogach"""
    c = (.42, .20, .12)
    with ramka(x, y, G(x, y) + .04, a):
        for s in (-1, 1):
            u = s * (dl / 2 - .16); tube('metal', [(-.24, u, .02), (-.16, u, .22), (-.22, u, .42), (.22, u, .42), (.15, u, .22), (.25, u, .02)], .026, CZA, 6, .3)
            if op: tube('metal', [(-.2, u, .42), (-.28, u, .62), (-.37, u, .92)], .022, CZA, 6, .2); tube('metal', [(-.27, u, .60), (.0, u, .66), (.2, u, .60), (.2, u, .42)], .018, CZA, 5, .2)
        for k in range(5): box('deck', -.23 + k * .094, -.155 + k * .094, -dl / 2, dl / 2, .43, .465, c, dens=.5)
        if op: [belka('deck', (-.27 - k * .035, -dl / 2, .58 + k * .11), (-.27 - k * .035, dl / 2, .58 + k * .11), .03, .08, c, .4) for k in range(4)]
def koszp(x, y):
    with ramka(x, y, G(x, y) + .04, 0): tube('metal', [(0, 0, .28), (0, 0, .30), (0, 0, .92), (0, 0, .93)], [.05, .20, .22, .02], (.10, .11, .12), 12, .4); tube('metal', [(.27, 0, -.1), (.27, 0, 1.12)], .03, (.08, .09, .10), 7, .3); kula((.27, 0, 1.17), .055, (.08, .09, .10)); tube('metal', [(.05, 0, .7), (.27, 0, .7)], .015, CZA, 4, .1)
def lampp(x, y, a, h=4.9):
    """szara żeliwna latarnia: łukowy wysięgnik i biała gruszka pod ciemnym daszkiem"""
    k = (.17, .20, .21)
    with ramka(x, y, G(x, y), a):
        tube('metal', [(0, 0, -.2), (0, 0, .06), (0, 0, .35), (0, 0, .62), (0, 0, .9), (0, 0, 2.2), (0, 0, h - .55)], [.17, .17, .12, .13, .07, .055, .045], k, 10, .4); [tube('metal', [(0, 0, z - .05), (0, 0, z), (0, 0, z + .05)], [.05, .085, .05], k, 9, .2) for z in (.95, 2.3, h - .75)]
        tube('metal', [(0, 0, h - .55)] + [(.36 - .36 * math.cos(t), 0, h - .55 + .42 * math.sin(t)) for t in np.linspace(.2, pi, 9)], .026, k, 6, .3); tube('metal', [(0, 0, h - .95), (.16, 0, h - .72), (.3, 0, h - .3)], .013, k, 5, .1); tube('metal', [(0, 0, h - .55), (0, 0, h - .28), (0, 0, h - .2)], [.035, .02, .004], k, 6, .2)
        tube('metal', [(.72, 0, h - .53), (.72, 0, h - .60), (.72, 0, h - .72), (.72, 0, h - .76)], [.04, .10, .25, .26], k, 14, .3); tube('glow', [(.72, 0, h - v) for v in (.75, .82, .95, 1.08, 1.14)], [.19, .20, .17, .10, .02], (1, .84, .62, .9), 12, 0); light((.72, 0, h - 1.22), None, .3, .3, (1, .78, .52), 1500)
def slupek(x, y, h=.62, sw=False):
    z = G(x, y); tube('metal', [(x, y, z - .1), (x, y, z + h - .14), (x, y, z + h - .13)], [.055, .05, .09], CZA, 9, .3); tube('metal', [(x, y, z + h - .02), (x, y, z + h), (x, y, z + h + .05)], [.10, .10, .02], CZA, 9, .3); tube('glow' if sw else 'metal', [(x, y, z + h - .13), (x, y, z + h - .02)], .06, (1, .8, .5, .8) if sw else CZA, 8, 0 if sw else .2)
for x in (-190, -171.5, -157.5, -144): lampp(x, 208.2, -pi / 2)
for x in (-190, -163, -147): lampp(x, 181.4, pi / 2)
for x, y, a in ((-132.2, 201.6, -2.4), (-131.4, 188, 2.2), (-117, 199.2, -pi / 2), (-101.6, 199.4, -pi / 2), (-199.2, 191, 0), (-108, 192.9, pi / 2)): lampp(x, y, a)
for x in (-178, -168, -154, -146): U_(sbox(x - 1.3, 206.9, x + 1.3, 208.5), 'paving', KOS, 2, .6, .045, .1); lawap(x, 208, -pi / 2)
for x in (-190, -170, -158, -149): U_(sbox(x - 1.3, 180.9, x + 1.3, 182.5), 'paving', KOS, 2, .6, .045, .1); lawap(x, 181.5, pi / 2)
for t in (.62, .2, -.2, -.62, 1.35, -1.35): lawap(-176.4 + 6.7 * math.cos(t), 194.7 + 6.7 * math.sin(t), t + pi, False)
lawap(-194.6, 203.2 - 1.6, 0, False); lawap(-194.6, 187.8, 0, False); [koszp(x, y) for x, y in ((-175.6, 207.6), (-151.4, 207.6), (-187.4, 181.8), (-155.6, 181.8), (-169.6, 200.6), (-134, 200.8), (-199.6, 200.4), (-97.4, 199.2))]
for k in range(5): a = -.9 + .45 * k; slupek(-153 + 11.5 * math.cos(a) - 1.4, 194.7 + 6.3 * math.sin(a), .62, True)
for x, y in ((-165.8, 199.4), (-165.8, 190), (-158, 201), (-158, 188.4), (-148, 201), (-148, 188.4)): slupek(x, y, .62, True)
for y in (194.6, 196.4, 198.2): slupek(-93.6, y, .95)
with ramka(-168.5, 194.7, G(-168.5, 194.7), 0):      # kamień pamiątkowy i tablica z nazwą parku
    box('plaster', -.28, .28, -.6, .6, -.1, .62, (.62, .63, .64), dens=.9); belka('metal', (-.31, -.48, .40), (-.31, .48, .40), .05, .36, (.02, .02, .022), .8); [tube('glow' if s else 'metal', [(-.55, s * .22, .02), (-.55, s * .22, .2)], .045, (1, .35, .12, .7) if s else CZA, 7, 0) for s in (-1, 0, 1)]; box('plaster', -.95, .5, -1.0, 1.0, -.05, .025, (1.3, 1.3, 1.26), dens=.5)
    for s in (-1, 1): tube('metal', [(1.0, s * 1.3, -.2), (1.0, s * 1.3, 2.3)], .045, CZA, 8, .3); kula((1.0, s * 1.3, 2.37), .08, CZA)
    box('metal', .97, 1.03, -1.25, 1.25, 1.62, 2.18, (.02, .04, .09), dens=.4); obraz('lacz', [(.96, 1.24, 1.63), (.96, -1.24, 1.63), (.96, -1.24, 2.17), (.96, 1.24, 2.17)], (-1, 0, 0)); obraz('lacz', [(1.04, -1.24, 1.63), (1.04, 1.24, 1.63), (1.04, 1.24, 2.17), (1.04, -1.24, 2.17)], (1, 0, 0))
# fontanna ze świateł: białe pręty na trzech poziomach i drobne lampki
with ramka(-176.4, 194.7, G(-176.4, 194.7) + .05, 0):
    BIW = (1.6, 1.6, 1.58); okrag = lambda r, z, n=28: [(r * math.cos(2 * pi * k / n), r * math.sin(2 * pi * k / n), z) for k in range(n + 1)]
    for r, z in ((2.5, .06), (2.35, .55), (1.1, 1.5), (1.65, 1.95), (.55, 2.5), (.62, 3.2), (.6, 3.9)): tube('metal', okrag(r, z), .022, BIW, 5, .3)
    P1 = [(2.5, .05), (2.42, .55), (1.9, 1.0), (1.15, 1.35), (1.1, 1.5)]; P2 = [(1.1, 1.5), (1.6, 1.62), (1.65, 1.95), (1.3, 2.25), (.6, 2.45), (.55, 2.5)]; P3 = [(.55, 2.5), (.62, 3.2), (.6, 3.9), (.38, 4.15), (0, 4.25)]
    for n, PR in ((20, P1), (16, P2), (10, P3)):
        for k in range(n):
            t = 2 * pi * k / n; pp = [(r * math.cos(t), r * math.sin(t), z) for r, z in PR]; tube('metal', pp, .014, BIW, 4, .2)
            for a, b in zip(pp, pp[1:]):
                for u in (.25, .75): c = tuple(a[i] + (b[i] - a[i]) * u for i in range(3)); tube('glow', [(c[0], c[1], c[2] - .035), c, (c[0], c[1], c[2] + .035)], [.004, .028, .004], (1, .90, .68, 1.5), 4, 0)
    light((0, 0, 1.2), None, .8, .8, (1, .84, .6), 1300); light((0, 0, 3.0), None, .3, .3, (1, .84, .6), 500)
print('meble', len(Q), flush=True)
# ================= zieleń =================
CISY = [(.055, .085, .035), (.045, .075, .03)]; RUD = [(.40, .17, .09), (.32, .13, .08), (.46, .22, .11)]; CZW = [(.42, .07, .06), (.34, .055, .06), (.30, .09, .06)]; HOR = [(.28, .15, .08), (.23, .12, .07)]; MSK = [(.62, .43, .17), (.70, .50, .22), (.52, .36, .15)]
def zyw(p, h, r, kol, kr=.8, n=26):
    l = LineString(p); [krzak(*l.interpolate(t).coords[0], r * los.uniform(.9, 1.15), h * los.uniform(.92, 1.08), kol, n) for t in np.arange(0, l.length + .01, kr)]
for s in (1, -1):
    for r in (8.1, 8.75, 9.3): zyw([(-176.4 + r * math.cos(s * t), 194.7 + r * math.sin(s * t)) for t in np.linspace(1.98, 2.82, 9)], .9, .62, CISY, .75)
def parasol(x, y, h=3.7, R0=2.2):
    """drzewko szczepione: omszały pień i gęsta płaska korona jak parasol"""
    with ramka(x, y, G(x, y), los.uniform(0, 6)):
        tube('metal', [(0, 0, -.2), (.03, 0, .9), (0, .03, h - 1.25)], [.11, .085, .08], (.20, .22, .11), 8, .5); KR = (.17, .12, .09)
        for k in range(13): t = k * 2.39996; r_ = R0 * los.uniform(.7, .98); tube('metal', [(0, .03, h - 1.3), (r_ * .5 * math.cos(t), r_ * .5 * math.sin(t), h - .72), (r_ * math.cos(t), r_ * math.sin(t), h - .75 - .25 * los.random())], [.05, .03, .008], KR, 4, .2)
        for k in range(150):
            u = math.sqrt((k + .5) / 150); t = k * 2.39996; r_ = R0 * u * los.uniform(.93, 1.05); z = h - .5 * u * u - .10 * los.random(); f = .72 + .4 * los.random(); kepa((r_ * math.cos(t), r_ * math.sin(t), z), los.uniform(.32, .46), (u * math.cos(t), u * math.sin(t), 1.1 - .5 * u), tuple(v * f for v in los.choice([(.075, .060, .026), (.065, .070, .028), (.085, .052, .028)])), 'kl', None, None, .7)
        for k in range(46): t = k * 2.39996; r_ = R0 * los.uniform(.35, 1.0); kepa((r_ * math.cos(t), r_ * math.sin(t), h - .85 - .22 * (r_ / R0)), .36, (math.cos(t), math.sin(t), -.5), (.035, .028, .014), 'kl', None, None, .7)
for x, y in ((-190.8, 199.8), (-187.6, 199.6), (-190.6, 189.6), (-187.4, 189.8), (-189.2, 198.2), (-189.4, 191.2)): parasol(x, y, los.uniform(3.5, 3.9), los.uniform(1.75, 2.1))
def miskant(x, y, h=1.9):
    """kępa złotego miskanta z jasnymi wiechami"""
    z = G(x, y)
    with ramka(x, y, z, los.uniform(0, 6)):
        for k in range(26):
            t = k * 2.39996; r_ = .62 * math.sqrt((k + .5) / 26); f = los.uniform(.75, 1.1); kepa((r_ * math.cos(t), r_ * math.sin(t), h * (.40 + .1 * los.random())), h * .46, (math.cos(t), math.sin(t), .22), tuple(v * .33 * f for v in los.choice(MSK)), 'zw', None, (0, 0, 1), .3)
        for k in range(16): t = k * 2.39996; r_ = .85 * math.sqrt((k + .5) / 16); kepa((r_ * math.cos(t), r_ * math.sin(t), h * los.uniform(.82, 1.0)), .26, (math.cos(t), math.sin(t), .5), (.30, .215, .105), 'zw', None, (0, 0, 1), .4)
for k in range(17):      # rabata: trawy w dwóch pasach, niżej suche hortensje
    x = -163.6 + k * 1.12
    for y in ((197.2, 192.4) if abs(x + 154.6) > 1.7 else (198.0, 191.6)): miskant(x + los.uniform(-.25, .25), y + los.uniform(-.35, .35), los.uniform(1.6, 2.1))
for k in range(19):
    for y in (199.4, 190.1): krzak(-164.2 + k * 1.05, y + los.uniform(-.25, .25), .52, los.uniform(.6, .85), HOR, 20)
drzewo(-154.6, 194.8, G(-154.6, 194.8), 8.2, 44, None, [(.17, .055, .022), (.145, .045, .02), (.19, .075, .028)]); krzak(-166.2, 194.7, .28, 1.5, CISY, 18)
zyw([(-191, 180.2), (-174, 180.2)], 1.1, .7, RUD, .9, 20); zyw([(-198.4, 185), (-198.4, 198)], 1.2, .75, RUD, .9, 20); zyw([(-132.6, 191.6), (-130.4, 187.4), (-131, 184)], 1.3, .9, CZW, .95, 24); zyw([(-132.4, 198.6), (-131.4, 201.8), (-133, 205.8)], 1.3, .9, RUD, .95, 24); zyw([(-216.4, 184.6), (-216.4, 197.6)], .8, .6, CISY, .85, 18)
for x in np.arange(-128.4, -96, 5.2):      # graby po obu stronach alejki
    for y in (199.0, 193.6 if x < -110 else 193.4): y_ = y + (x + 115) * .025; drzewo(x, y_, G(x, y_), los.uniform(7.6, 9.4), 18, None, [(.085, .115, .035), (.10, .12, .036), (.12, .105, .03)])
for x, y, h in ((-198.6, 209.6, 10), (-202.8, 208.6, 11.5), (-205.6, 211.6, 10.5), (-199.8, 212.6, 12), (-162, 178.6, 8), (-138.4, 179.4, 9.5), (-126, 178.6, 8.5), (-206, 178.4, 9), (-151, 177.6, 7.5)): swierk(x, y, G(x, y), h)
for x, y, h in ((-190, 212, 12), (-183.5, 211.4, 13), (-174, 212.4, 12), (-163, 212.4, 11), (-140, 211.8, 11), (-133.6, 210.8, 10), (-218.8, 190, 11), (-219.6, 208, 12), (-212, 178.6, 9), (-196, 178.2, 9), (-181, 177.4, 10), (-169, 177, 8), (-144, 177.8, 8), (-134.6, 184.6, 9), (-108.4, 188, 10), (-104, 184, 8), (-99, 189.6, 9), (-118, 180.6, 10), (-111, 178, 9), (-128, 174.6, 10), (-116, 174.6, 9), (-200, 175, 11), (-188, 174.6, 12), (-165, 174.4, 10), (-155, 174, 11)): drzewo(x, y, G(x, y), h, 24)
zyw([(-208, 176.2), (-150, 176)], 2.2, 1.0, CISY, 1.5, 30); zyw([(-162, 211.4), (-134, 211.4)], 1.5, .8, CISY, 1.1, 22)
for x in np.arange(-131, -108, 1.5): tuja(float(x), 183.2 - .2, los.uniform(2.4, 3.1), .55)
print('zieleń', len(Q), flush=True)
# ================= płoty, skatepark, parkingi =================
for x in np.arange(-197, -99, 2.6): panele_ = siatka((float(x), 210.2), (float(x) + 2.6, 210.2), 1.6, (.10, .34, .24), 2.6)
for x in np.arange(-196, -132, 3.0): panele((float(x), 178.9 if x < -160 else 179.0), (float(x) + 3.0, 178.9 if x + 3 < -160 else 179.0), 1.7, (.52, .27, .13))
def rampa(x, y, a, w=3.6, h=1.75, r=2.3):
    """quarter: łuk ze sklejki, boki w kolorowych wzorach, podest z poręczą"""
    z = G(x, y) + .05
    with ramka(x, y, z, a):
        L_ = [(r * math.sin(t), r - r * math.cos(t)) for t in np.linspace(0, math.acos(1 - h / r), 11)]; X1 = L_[-1][0]
        for (xa, za), (xb, zb) in zip(L_, L_[1:]): q('deck', [(xa, -w / 2, za + .01), (xa, w / 2, za + .01), (xb, w / 2, zb + .01), (xb, -w / 2, zb + .01)], (za - zb, 0, xb - xa), (.95, .86, .74), dens=.9)
        for s in (-1, 1):
            for (xa, za), (xb, zb) in zip(L_, L_[1:]): u = lambda v, t: (v / (X1 + 1.2), t / 1.9); obraz('graf', [(xa, s * w / 2, 0), (xb, s * w / 2, 0), (xb, s * w / 2, zb), (xa, s * w / 2, za)], (0, s, 0))
            obraz('graf', [(X1, s * w / 2, 0), (X1 + 1.2, s * w / 2, 0), (X1 + 1.2, s * w / 2, h), (X1, s * w / 2, h)], (0, s, 0))
        obraz('graf', [(X1 + 1.2, w / 2, 0), (X1 + 1.2, -w / 2, 0), (X1 + 1.2, -w / 2, h), (X1 + 1.2, w / 2, h)], (1, 0, 0)); box('deck', X1, X1 + 1.2, -w / 2, w / 2, h - .04, h, (.8, .7, .6), dens=.6); tube('metal', [(X1, -w / 2, h + .01), (X1, w / 2, h + .01)], .03, OCY, 7, .3); [tube('metal', [(X1 + 1.15, -w / 2, h + k), (X1 + 1.15, w / 2, h + k)], .025, OCY, 6, .3) for k in (.5, 1.0)]; [tube('metal', [(X1 + 1.15, v, h), (X1 + 1.15, v, h + 1)], .025, OCY, 6, .3) for v in (-w / 2, 0, w / 2)]
rampa(-114.6, 189.4, 0); rampa(-124.6, 189.4, pi, 3.0, 1.3, 2.0); z = G(-119.6, 187.4) + .05; tube('metal', [(-121.9, 187.3, z), (-121.9, 187.3, z + .32), (-117.4, 187.3, z + .32), (-117.4, 187.3, z)], .03, OCY, 8, .5)
with ramka(-119.6, 191.4, G(-119.6, 191.4) + .05, 0): [q('deck', p, n, (.95, .86, .74), dens=.8) for p, n in (([(-1.9, -1, 0), (-.6, -1, .5), (-.6, 1, .5), (-1.9, 1, 0)], (-.4, 0, 1)), ([(-.6, -1, .5), (.6, -1, .5), (.6, 1, .5), (-.6, 1, .5)], (0, 0, 1)), ([(.6, -1, .5), (1.9, -1, 0), (1.9, 1, 0), (.6, 1, .5)], (.4, 0, 1)))]; [obraz('graf', [(-1.9, s, 0), (1.9, s, 0), (.6, s, .5), (-.6, s, .5)], (0, s, 0)) for s in (-1, 1)]
for x, y, a in ((-212.9, 188.9, 0), (-203, 194.1, pi), (-114.2, 202.6, pi / 2), (-106.4, 202.6, pi / 2)): zaparkuj(x, y, a)      # mało samochodów
tab('pP', -216.2, 183.4, pi, .55, .55, 1.9, GRF); tab('pP', -97.2, 205, 0, .55, .55, 1.9, GRF); tab('ulw', -92.6, 203.6, 0, 1.1, .24, 2.3, GRF)
# ================= liceum przy Wolskiego: dwie kondygnacje, falista attyka, bordowe gzymsy =================
LOSO, BEZS, BOR, PIL = (1.42, .80, .60), (1.12, 1.02, .88), (.36, .09, .08), (1.28, 1.16, 1.0); LIC = unary_union([BUD[NR[i]].buffer(.35) for i in (3, 4, 5)]).buffer(-.35).simplify(.5); LIC = shapely.geometry.polygon.orient(LIC if LIC.geom_type == 'Polygon' else max(LIC.geoms, key=lambda v: v.area), 1); DOMY_ZR |= {3, 4, 5}; ZL = max(G(*p) for p in LIC.exterior.coords) + .1; e_ = list(LIC.exterior.coords)
for b, a in zip(e_, e_[1:]):
    w = math.dist(a, b)
    if w < .4: continue
    front = a[0] < -72 and b[0] < -72 and w > 6
    with na_krawedzi(b, a, ZL):
        klocki.RAMA[0] = (1.5, 1.5, 1.5); sciana(w, .5, 'plaster', (.62, .40, .32), -1.0)
        for f, kol in ((0, LOSO), (1, BEZS)):
            if w > 4: okna(w, .5 + f * 3.45, .5 + (f + 1) * 3.45, 'plaster', kol, b=3.1, lo=.85, hi=2.75, swieci=.22, detale=front)
            else: sciana(w, .5 + (f + 1) * 3.45, 'plaster', kol, .5 + f * 3.45)
        for z0, h_, d_ in ((3.86, .20, .13), (7.34, .24, .20), (.42, .12, .07)): box('plaster', SW - d_, SW, -d_, w + d_, z0, z0 + h_, BOR, 'r', dens=.6)
        nb = max(1, round(w / 3.1))
        for k in range(nb + 1): y = min(max(w * k / nb, .2), w - .2); box('plaster', SW - .09, SW, y - .19, y + .19, .54, 7.34, PIL, 'r', dens=.5)
        at = lambda t: 8.05 + (.42 * abs(math.sin(pi * t / max(6.2, w / max(1, round(w / 6.2))))) if w > 6 else 0); n = max(1, round(w / .55))
        for k in range(n): t0, t1 = w * k / n, w * (k + 1) / n; [q('plaster', [(SW + o, t0, 7.4), (SW + o, t1, 7.4), (SW + o, t1, at(t1)), (SW + o, t0, at(t0))], (s, 0, 0), BEZS, dens=.6) for o, s in ((0, -1), (.28, 1))]; q('metal', [(SW - .05, t0, at(t0) + .02), (SW + .33, t0, at(t0) + .02), (SW + .33, t1, at(t1) + .02), (SW - .05, t1, at(t1) + .02)], (0, 0, 1), BOR, dens=.4); q('metal', [(SW - .05, t0, at(t0) - .07), (SW - .05, t1, at(t1) - .07), (SW - .05, t1, at(t1) + .02), (SW - .05, t0, at(t0) + .02)], (-1, 0, 0), BOR, dens=.3)
        if front:
            m = w / 2; q('plaster', [(SW - .06, m - 2.6, 7.6), (SW - .06, m + 2.6, 7.6), (SW - .06, m, 10.2), (SW - .06, m, 10.2)], (-1, 0, 0), BEZS, dens=.8); q('plaster', [(SW + .3, m - 2.6, 7.6), (SW + .3, m + 2.6, 7.6), (SW + .3, m, 10.2), (SW + .3, m, 10.2)], (1, 0, 0), BEZS, dens=.8)
            for s in (-1, 1): belka('plaster', (SW + .1, m + s * 2.75, 7.55), (SW + .1, m, 10.3), .5, .14, BOR, .5)
            tube('plaster', [(SW - .12, m, 8.75), (SW - .05, m, 8.75)], .55, PIL, 20, .6); tube('plaster', [(SW - .14, m, 8.75), (SW - .12, m, 8.75)], .42, BOR, 20, .6)
            for k in range(2): y = w * (.18 + .55 * k); box('metal', SW - .36, SW - .02, y - .42, y + .42, 4.3, 4.9, (1.3, 1.3, 1.28), dens=.5); tube('metal', [(SW - .37, y - .1, 4.6), (SW - .36, y - .1, 4.6)], .24, (.25, .25, .26), 14, .3)
klocki.RAMA[0] = None
for t in shapely.constrained_delaunay_triangles(LIC.buffer(-.1)).geoms: e = list(t.exterior.coords)[:3]; q('roof', [(*p, ZL + 7.55) for p in e + [e[2]]], (0, 0, 1), (.34, .34, .35), dens=.4)
dz = min(zip(e_, e_[1:]), key=lambda v: LineString(v).distance(Point(-77.2, 157)) - (.5 if math.dist(*v) > 6 else 0)); mx, my = (dz[0][0] + dz[1][0]) / 2, (dz[0][1] + dz[1][1]) / 2; zd = ZL
with na_krawedzi(dz[1], dz[0], ZL): w = math.dist(*dz); box('deck', SW - .10, SW - .02, w / 2 - 1.0, w / 2 + 1.0, .05, 2.6, (.30, .13, .09), 'r', dens=.6); box('plaster', SW - 1.4, SW, w / 2 - 1.8, w / 2 + 1.8, -.6, .05, BETO, dens=.6); box('metal', SW - 1.3, SW, w / 2 - 1.5, w / 2 + 1.5, 2.9, 3.0, (.2, .1, .08), dens=.4); obraz('lic', [(SW - .12, w / 2 - 2.0, 3.1), (SW - .12, w / 2 + 2.0, 3.1), (SW - .12, w / 2 + 2.0, 3.7), (SW - .12, w / 2 - 2.0, 3.7)], (-1, 0, 0)); light((SW - .7, w / 2, 2.8), None, .2, .2, (1, .8, .55), 300)
PLOT = WOL.parallel_offset(5.15, 'right' if WOL.parallel_offset(5, 'right').centroid.x > WOL.centroid.x else 'left'); PLOZ = WOL.parallel_offset(5.15, 'left' if WOL.parallel_offset(5, 'right').centroid.x > WOL.centroid.x else 'right')
def wzdluz(l, y0, y1, dl=2.6): p = [l.interpolate(t).coords[0] for t in np.arange(0, l.length, .25)]; p = sorted([v for v in p if y0 < v[1] < y1], key=lambda v: v[1]); k = max(1, int(dl / .25)); return p[::k]
for a, b in zip(*(lambda v: (v, v[1:]))(wzdluz(PLOT, 141, 188))):
    if 154.4 < (a[1] + b[1]) / 2 < 159: continue
    pret(a, b, 1.35, (.16, .07, .05)); belka('brick', (*a, G(*a) + .15), (*b, G(*b) + .15), .28, .55, (1.05, .62, .5), .6)
for a, b in zip(*(lambda v: (v, v[1:]))(wzdluz(PLOT, 111, 139))): siatka(a, b, 1.4) if (a[1] + b[1]) / 2 < 124 or (a[1] + b[1]) / 2 > 129 else None
for y0, y1, f in ((111, 126, 'p'), (133, 152, 's'), (156, 180, 'k')):
    for a, b in zip(*(lambda v: (v, v[1:]))(wzdluz(PLOZ, y0, y1))): panele(a, b, 1.5, (.40, .23, .15)) if f == 'p' else siatka(a, b, 1.5) if f == 's' else pret(a, b, 1.5)
zyw([tuple(v) for v in wzdluz(PLOZ.parallel_offset(.0, 'left') if False else PLOZ, 157, 179)], 1.7, .5, CISY, 1.3, 20) if False else None
dom_z_obrysu(6, 'plaster', (.72, .72, .72), (.13, .13, .14, 1), 3, sp=.5); dom_z_obrysu(18, 'plaster', (1.5, 1.5, 1.47), (.12, .12, .13, 1), 2, sp=.4); DOMY_ZR |= {14, 15, 16, 17, 19, 20, 21, 12, 13}; domy()
BUDT = unary_union(BUD); ZA = unary_union([twarde_.buffer(1.6), BUDT.buffer(1.8), PLOT.buffer(1.2), PLOZ.buffer(1.2)]); ogrody(34, ZA, sbox(-105, 111, -46, 192)); [lampp(*l_, a) for l_, a in ((WOL.interpolate(WOL.project(Point(-80, y))).coords[0], 0) for y in ())]
OW = Os(list(WOL.simplify(.3).coords))
for y in (118, 146, 174, 206): t = WOL.project(Point(-84, y)); x, y_, _ = OW.pt(t, 4.2 if OW.pt(t, 4.2)[0] < OW.pt(t, 0)[0] else -4.2); lampa(x, y_, math.atan2(OW.pt(t, 0)[1] - y_, OW.pt(t, 0)[0] - x), 7, (1, .74, .45), 3400, 1.3)
for x, y, h in ((-62, 170, 11), (-54, 172, 12), (-60, 190, 13), (-54, 200, 13), (-66, 206, 12), (-58, 214, 13), (-70, 215, 11), (-52, 224, 12), (-64, 226, 12), (-100, 226, 12), (-96.6, 217.6 + 8, 10), (-104, 205.6 + 6.5, 9), (-74, 205, 10), (-50, 182, 10), (-50, 142, 11), (-60, 142, 10), (-54, 116, 9)): drzewo(x, y, G(x, y), h, 20)
drzewo(-103.4, 192.4, G(-103.4, 192.4), 8.5, 34); krzak(-85.4, 222.2, 1.3, .8, RUD, 40); [krzak(-85.4 + 2 * math.cos(t), 222.2 + 2 * math.sin(t), .6, .6, CISY, 18) for t in np.arange(0, 6.2, .7)]
for k in range(4):      # wylot Zdrojowej: zapora robót drogowych
    x, y = -80.6 + k * 1.45, 230.6 + k * .75
    with ramka(x, y, G(x, y), math.atan2(.75, 1.45)): box('metal', -.68, .68, -.02, .02, .78, 1.02, (1.5, 1.5, 1.48), dens=.5); [box('metal', -.66 + j * .34, -.50 + j * .34, -.026, .026, .785, 1.015, (1.3, .05, .04), dens=.4) for j in range(4)]; [box('metal', s * .6 - .03, s * .6 + .03, -.2, .2, 0, .8, (.3, .3, .3), dens=.3) for s in (-1, 1)]
print('całość', len(Q), flush=True)
# ================= dane dla gry =================
WODA = RZEKA; ulica_ = unary_union([JEZ, CHW]); OBSZ = unary_union([sbox(-223, 179.2, -131.4, 209.8), sbox(-133, 184, -93, 209.8), sbox(-133, 183.8, -108, 190), WOL.buffer(5.0, cap_style='flat'), RON.buffer(9.6), sbox(-223, 172, -198, 180), LineString([(-83, 226), (-80, 230)]).buffer(3), sbox(-85, 92, -68, 112), Polygon([(-84, 152), (-74, 154), (-74, 161), (-85, 160)])])
OBSZ = OBSZ.intersection(TER.union(sbox(-106, 92, -44, 112))); NAWY = [(unary_union([ALEJE, PAZ, PAW, CHP, CHW, RON.buffer(3.4)]), 2), (unary_union([JEZ, WJZ, SKA]), 1)]; KOR_ = PODJ = Polygon(); BUD = [b for k, b in enumerate(BUD) if D['bud'][k]['i'] in (1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12, 13)]
CZYSTE = unary_union([ALEJE.buffer(-.8).difference(Point(-176.4, 194.7).buffer(2.9)).difference(PLA.boundary.buffer(1.5)), JEZ, PAZ, WJZ])
SO = list(np.linspace(6, TRASA.length - 6, 18)); SZER = lambda s: 14; MAPA = [XG[0], YG[0], XG[1], YG[1]]; META = dict(miejsce=['Park', [-187, 204.6, 1.571]]); NAPISY = [('Park', -156, 194, 0, 11), ('Liceum', -66, 170, 0, 8), ('ul. Wolskiego', -93, 140, 82, 8)]
