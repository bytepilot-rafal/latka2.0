# Szkoła podstawowa ze żłobkiem przy Pułtuskiej, na północ od odwiertu: długi biały budynek z płaskim dachem, mural z kwiatem, drewniany podcień ze schodami, dziedziniec o piętro niżej, parkingi, sosnowy las. Według zdjęć wykonanych po zakończeniu budowy. Nakładka na sektor zatoka.
XG, YG = (-188, -60), (1480, 1642)
SP5 = Point(-140, 1590); TRASA = LineString([(-187, 1619), (-174, 1618.5), (-165, 1613), (-161.5, 1602), (-161.5, 1550), (-161.5, 1512)])
ZF, ZL, HP = 14.3, 10.4, 3.9      # posadzka parteru od zachodu, dziedziniec od północy, wysokość kondygnacji
GLOW = Polygon([(-141, 1540), (-117, 1540), (-117, 1562), (-105, 1562), (-105, 1589), (-84, 1589), (-84, 1610), (-127, 1610), (-127, 1601), (-141, 1601)]); POLU = Polygon([(-138.5, 1502), (-117, 1502), (-117, 1540), (-138.5, 1540)]); PRZE = Polygon([(-84, 1589), (-70, 1589), (-70, 1610), (-84, 1610)])
SZWY = lambda X, Y, z, w: z      # środek Zatoki: ten sam teren
_plac = lambda X, Y: np.interp(Y, [1545, 1553, 1579, 1596, 1603], [14.25, 14.15, 13.28, 12.85, 12.72])
DZIED = Polygon([(-135.6, 1601), (-127, 1601), (-127, 1610), (-70, 1610), (-70, 1623.5), (-119, 1623.5), (-124, 1613.5), (-135.6, 1609)])
PLASKO += [(Polygon([(-150, 1500), (-138, 1500), (-138, 1545), (-150, 1545)]), 14.27, 10), (Polygon([(-157.6, 1545), (-140, 1545), (-140, 1608), (-157.6, 1608)]), _plac, 5), (Polygon([(-117, 1500), (-100, 1500), (-100, 1562), (-70, 1575), (-70, 1589), (-117, 1589)]), 13.4, 9), (DZIED, ZL, 6), (Point(-137.5, 1616).buffer(4), 12.85, 6), (sbox(-141, 1601, -135.6, 1606.5), lambda X, Y: np.interp(X, [-141, -136.4], [12.6, 10.25]), .6)]
def ZNAKI():
    TU_, CZ = (46, 176, 150), (20, 22, 24)
    im, d = _im(1000, 150, TU_); _txt(d, 640, 44, 'szkoła podstawowa', 52, CZ); _wstaw('pas', im); im, d = _im(60, 60, TU_); _wstaw('turkus', im); im, d = _im(60, 60, (74, 152, 208)); _wstaw('nieb', im); im, d = _im(60, 60, (226, 40, 52)); _wstaw('czer', im); im, d = _im(60, 60, (240, 108, 140)); _wstaw('roz', im)
    rn = np.random.default_rng(4); sz = Image.fromarray((238 + rn.normal(0, 3.2, (128, 128, 1)) * np.ones(3)).clip(0, 255).astype('u1')); _wstaw('gladki', sz)      # czysty, świeży tynk
    im, d = _im(300, 90, TU_); _txt(d, 300, 16, 'żłobek', 48, CZ); _wstaw('zlobek', im)
    from scipy.ndimage import gaussian_filter as gf
    def deski(w, h, rz, dl, c0, sp=.6):      # klepki parkietu albo lity blat
        o = np.zeros((h, w, 3)); hr = h // rz
        for r in range(rz):
            x = -int(rn.integers(0, dl))
            while x < w:
                l = int(dl * rn.uniform(.8, 1.2)); n1 = gf(rn.standard_normal((hr, l)), (1.1, 50)); n1 /= n1.std(); t = (1 + rn.uniform(-.08, .08) + .05 * n1)[..., None] * np.array(c0); t[:1] *= sp; t[:, :1] *= sp; a, b = max(0, x), min(w, x + l)
                if b > a: o[r * hr:(r + 1) * hr, a:b] = t[:, a - x:b - x]
                x += l
        return Image.fromarray((np.clip(o, 0, 1) * 255).astype('u1'))
    _wstaw('parkiet', deski(384, 384, 16, 130, (.78, .57, .33))); _wstaw('buk', deski(200, 100, 1, 900, (.82, .66, .44), 1))
    n1 = rn.random((320, 320)); la = np.full((320, 320, 3), .74); la[n1 < .16] = (.60, .59, .57); la[n1 > .90] = (.86, .85, .82); la[(n1 > .48) & (n1 < .52)] = (.52, .44, .38); la = gf(la, (.7, .7, 0)); la[::80] *= .80; la[:, ::80] *= .80; _wstaw('lastryko', Image.fromarray((la * 255).astype('u1')))
    su = np.full((160, 160, 3), .90) * (1 - .10 * (gf(rn.random((160, 160)), .6) > .56))[..., None]; su[::40] *= .72; su[:, ::40] *= .72; _wstaw('sufit', Image.fromarray((su.clip(0, 1) * 255).astype('u1')))
    im, d = _im(620, 200, (28, 74, 56)); a = np.asarray(im, float); a *= (1 + .10 * gf(rn.standard_normal((200, 620)), (4, 26))[..., None] * 6).clip(.86, 1.2); im = Image.fromarray(a.clip(0, 255).astype('u1')); d = ImageDraw.Draw(im); KR = (226, 230, 222)
    d.text((26, 18), 'Temat: Pies na motorze', font=_f(34), fill=KR); d.line([(26, 62), (400, 62)], fill=KR, width=2); d.text((26, 78), 'v = s : t', font=_f(30), fill=KR); d.text((26, 120), '2 łapy + 2 łapy = 4 łapy', font=_f(26), fill=(244, 222, 130)); d.ellipse([486, 70, 566, 140], outline=KR, width=3); d.ellipse([500, 92, 512, 106], fill=KR); d.ellipse([538, 92, 550, 106], fill=KR); d.ellipse([518, 110, 534, 121], fill=KR); d.arc([506, 104, 546, 134], 20, 160, fill=KR, width=3); d.line([(490, 82), (466, 112), (486, 122)], fill=KR, width=3); d.line([(562, 82), (586, 112), (566, 122)], fill=KR, width=3); _wstaw('tablica', im)
    for k, (t, u, c) in enumerate((('Plan', 'lekcji', (250, 236, 170)), ('Dzień', 'sportu', (170, 214, 240)), ('Czytamy', 'razem', (246, 190, 180)), ('Zdrowe', 'śniadanie', (190, 226, 176)))):
        im, d = _im(120, 160, c); _txt(d, 120, 12, t, 24, CZ); _txt(d, 120, 40, u, 20, CZ); [d.rectangle([14, 76 + 14 * j, 14 + int(rn.integers(50, 92)), 80 + 14 * j], fill=(90, 90, 96)) for j in range(5)] if k % 2 == 0 else [d.ellipse([20 + 26 * j, 84 + 12 * (j % 2), 44 + 26 * j, 108 + 12 * (j % 2)], fill=[(230, 80, 60), (60, 140, 210), (90, 180, 90)][j]) for j in range(3)]; _wstaw(f'plakat{k}', im)
    im, d = _im(420, 90, TU_); _txt(d, 420, 18, 'Witamy w szkole', 40, (250, 250, 248)); _wstaw('witamy', im)
    im, d = _im(150, 110, (246, 246, 244)); d.rectangle([3, 3, 146, 106], outline=(30, 30, 34), width=3); d.rectangle([48, 40, 102, 82], outline=(214, 40, 40), width=4); _wstaw('kosz', im)
    im, d = _im(96, 96, (248, 248, 246)); d.ellipse([2, 2, 93, 93], outline=(30, 30, 30), width=4); [d.line([(48 + 36 * math.sin(k * pi6), 48 - 36 * math.cos(k * pi6)), (48 + 42 * math.sin(k * pi6), 48 - 42 * math.cos(k * pi6))], fill=(30, 30, 30), width=3) for pi6 in (math.pi / 6,) for k in range(12)]; d.line([(48, 48), (48, 18)], fill=(20, 20, 20), width=3); d.line([(48, 48), (26, 58)], fill=(20, 20, 20), width=4); _wstaw('zegar', im)
    def faldy(im): a = np.asarray(im, float); x = np.arange(a.shape[1]) / a.shape[1]; return Image.fromarray((a * (.93 + .07 * np.sin(x * 11 + .8))[None, :, None]).clip(0, 255).astype('u1'))
    im, d = _im(240, 760, (104, 98, 116)); B = (240, 240, 244)
    d.line([(88, 150), (88, 214), (120, 246), (152, 214), (152, 150), (136, 160), (120, 148), (104, 160), (88, 150)], fill=B, width=5); d.ellipse([110, 168, 130, 190], outline=B, width=4); d.line([(104, 226), (108, 196), (132, 196), (136, 226)], fill=B, width=4); _txt(d, 240, 262, 'Serock', 56, B); _txt(d, 240, 332, 'MIASTO I GMINA', 21, B); _txt(d, 240, 690, 'Na szlaku możliwości', 17, B)
    for k, c in enumerate(((240, 200, 60), (230, 60, 60), (70, 160, 220), (90, 180, 90), (240, 240, 240))): d.ellipse([62 + k * 26, 724, 74 + k * 26, 736], fill=c)
    _wstaw('fserock', faldy(im)); im, d = _im(240, 760, (240, 240, 242)); d.rectangle([120, 0, 240, 760], fill=(212, 24, 48)); _wstaw('fpolska', faldy(im)); im, d = _im(240, 760, (44, 62, 166))
    for k in range(12):
        a = k * math.pi / 6; x, y = 120 + 74 * math.sin(a), 380 - 74 * math.cos(a); d.polygon([(x + (14 if j % 2 == 0 else 5.6) * math.sin(j * math.pi / 5), y - (14 if j % 2 == 0 else 5.6) * math.cos(j * math.pi / 5)) for j in range(10)], fill=(250, 214, 30))
    _wstaw('fue', faldy(im)); im, d = _im(200, 200, (30, 92, 178)); d.rectangle([6, 6, 193, 193], outline=(245, 245, 245), width=6); _txt(d, 200, 30, 'P', 130); _wstaw('parking', im)
# ==== SCENA
MATS.append('szyba')
exec((TU / 'wschod_wspolne.py').read_text()); los = random.Random(79); OBJ, INNE, MEB, OTW, DOSW = {}, {}, [], [], []; wez('sektor_szwagier.py', 'mebel'); wez('sektor_marina.py', 'tab'); PS = unary_union([GLOW, POLU, PRZE]); HD = unary_union([b.buffer(.1) for b in BUD] + [PS]); PODC = sbox(-141.2, 1549, -138.5, 1579.5)
TY, GRF, STL, AK, DK = (1.33, 1.29, 1.17), (.10, .105, .115), (1.0, 1.02, 1.05), (.62, .64, .66), (.95, .60, .36)      # tynk, grafit, stal, aluminium, drewno
# ================= nawierzchnie =================
DR1 = LineString([(-195, 1619.5), (-174, 1618.8), (-167.5, 1616), (-162.8, 1609), (-161.5, 1600), (-161.5, 1509)]); DR2 = LineString([(-195, 1638), (-160, 1637.6), (-84, 1636.6)])
JEZ = unary_union([DR1.buffer(2.75, cap_style='flat'), DR2.buffer(2.75, cap_style='flat'), Point(-161.5, 1509).buffer(5.5), sbox(-84.5, 1626, -78, 1639.35), LineString([(-196, 1619.5), (-190, 1619.3)]).buffer(4.2, cap_style='flat')]); DOJ = JEZ.difference(TER); JEZ = JEZ.intersection(TER)
PARK = unary_union([sbox(-137, 1629.4, -86, 1634.4), sbox(-169.4, 1520, -164.3, 1590)]).difference(JEZ); NIEB = sbox(-91, 1629.4, -84.5, 1634.4)
JASN = unary_union([Polygon([(-158.7, 1545), (-141, 1545), (-141, 1601), (-135.6, 1601), (-135.6, 1606.4), (-142, 1608.6), (-151, 1609.5), (-157, 1611.5), (-159.5, 1606)]), Polygon([(-145.5, 1502), (-138.5, 1502), (-138.5, 1545), (-145.5, 1545)]), DZIED, sbox(-139, 1627, -84.5, 1629.2), LineString([(-157, 1610), (-147, 1614), (-139.5, 1624.5), (-138, 1628)]).buffer(1.1), LineString([(-186, 1634), (-176, 1626.8), (-166.5, 1620)]).buffer(1.5, cap_style='flat'), sbox(-86, 1623, -78, 1629)])
CHOD = unary_union([LineString(r['p']).buffer(.9) for r in D['dro'] if r['k'] in ('footway', 'cycleway', 'path') and LineString(r['p']).length > 3]).intersection(TER).difference(JEZ.buffer(.05)); JASN = JASN.difference(unary_union([JEZ.buffer(.06), PARK, NIEB, HD.difference(PODC), CHOD])); ZLO = Polygon([(-74, 1624), (-61, 1624), (-61, 1634), (-74, 1634)]).difference(JEZ)
ukladaj(JEZ.union(DOJ), 'paving', (.70, .69, .66), 4, .8, .025, 0, True); ukladaj(PARK.difference(NIEB), 'paving', (.30, .31, .335), 4, .8, .03, 0, True); ukladaj(NIEB, 'paving', (.16, .34, .92), 3, .8, .03); ukladaj(JASN, 'paving', (1.42, 1.38, 1.27), 3.5, .8, .05, .025, True); ukladaj(CHOD, 'paving', (1.25, .74, .62), 5, .6, .1, 0, True); ukladaj(ZLO, 'plaster', (.20, .45, .95), 4, .5, .04)
for k in range(1, 21): x = -137 + 2.5 * k; ukladaj(sbox(x - .05, 1629.6, x + .05, 1634.3), 'plaster', (1.2, 1.2, 1.2), 3, .3, .04)
for k in range(1, 28): y = 1520 + 2.5 * k; ukladaj(sbox(-169.3, y - .05, -164.4, y + .05), 'plaster', (1.2, 1.2, 1.2), 3, .3, .04)
KORA = [Point(x, y).buffer(r) for x, y, r in ((-152.5, 1566, 2.6), (-152.8, 1552, 2.0), (-143.8, 1531, 1.6), (-144, 1514, 1.6))] + [LineString([(-149, 1611.8), (-142.5, 1609.8), (-137, 1608.6)]).buffer(1.1), LineString([(-146, 1617.5), (-140.5, 1625.5)]).buffer(.8)]; KOR = unary_union(KORA).difference(HD); ukladaj(KOR, 'piach', (.46, .27, .20), 2, 1, .08, .14)
trawa(LAD.intersection(TER).difference(unary_union([JEZ, PARK, NIEB, JASN.difference(KOR), CHOD, KOR, HD, ZLO, RZEKA]))); print('teren', len(Q), flush=True)
_q0 = q
def q(mat, p, n=None, col=(1, 1, 1, 1), uv=None, *a, **k):
    if mat != 'tynk': return _q0(mat, p, n, col, uv, *a, **k)
    u0, v0, u1, v1 = ZN['gladki']; return _q0('znak', p, n, (col[0] * .60, col[1] * .595, col[2] * .60), [(u0, 1 - v1), (u1, 1 - v1), (u1, 1 - v0), (u0, 1 - v0)], *a, **k)
# ================= elewacje: a→b przeciwnie do zegara, t liczone od lewej, patrząc z zewnątrz =================
OX, OY = -141, 1545      # początek układu wnętrza: a = na północ, b = w głąb budynku (na wschód)
def wab(x, y0, y1): a, b = fp((x, y0, 0)), fp((x, y1, 0)); return [round(float(v), 3) for v in (a[1] - OY, a[0] - OX, b[1] - OY, b[0] - OX)]
def szk_(x, y0, y1, z0, z1, s=-1): q('szyba', [(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)], (s, 0, 0), (1, 1, 1), [(0, 0), (1, 0), (1, 1), (0, 1)], dens=0)
def otwor(x, y0, y1, z0, z1): w_ = fn((-1, 0, 0)); OTW.append(dict(ab=wab(x, y0, y1), z=[z0, z1], n=[round(w_[0], 4), round(-w_[1], 4)], sz=[], ra=[])); return len(OTW) - 1
def tafla_(x, y0, y1, z0, z1, s=-1, otw=None):
    nr = otwor(*otw); kat = math.atan2(fn((0, 1, 0))[1], fn((0, 1, 0))[0]) - math.atan2(FR[4], FR[3])
    with mebel(f's{nr}.0', .2, kat): szk_(x, y0, y1, z0, z1, s)
    OTW[nr]['sz'].append(f's{nr}.0')
def okno_p(y0, y1, z0, z1, n, rodz):
    """prawdziwe okno do wnętrza: -1 parter (tafle pękają), -2 wysoko, -3 dwuskrzydłowe drzwi, przez które da się przejechać"""
    XI = SW + .30; [q('tynk', p, nn, TY, dens=.7) for p, nn in (([(SW, y0, z0), (XI, y0, z0), (XI, y0, z1), (SW, y0, z1)], (0, 1, 0)), ([(SW, y1, z0), (XI, y1, z0), (XI, y1, z1), (SW, y1, z1)], (0, -1, 0)), ([(SW, y0, z1), (XI, y0, z1), (XI, y1, z1), (SW, y1, z1)], (0, 0, -1)), ([(SW, y0, z0), (XI, y0, z0), (XI, y1, z0), (SW, y1, z0)], (0, 0, 1)))]
    x, f, W = SW + .21, .055, y1 - y0; kat = pi / 2; nr = otwor(SW, y0, y1, z0, z1) if rodz != -2 else None
    for a, b, c, d in ((y0, y1, z1 - f, z1), *(((y0, y1, z0, z0 + f),) if rodz != -3 else ()), (y0, y0 + f, z0, z1), (y1 - f, y1, z0, z1)): box('metal', x - .03, x + .03, a, b, c, d, AK, dens=.45)
    for k in range(1, n):
        y = y0 + W * k / n
        if rodz == -3:
            with mebel(f'r{nr}.{k}', .5, kat): box('metal', x - .03, x + .03, y - .05, y + .05, z0 + .02, z1 - f, AK, dens=.45)
            OTW[nr]['ra'].append(f'r{nr}.{k}')
        else: box('metal', x - .03, x + .03, y - f / 2, y + f / 2, z0, z1, AK, dens=.45)
    for k in range(n):
        a, b = y0 + W * k / n + .03, y0 + W * (k + 1) / n - .03
        if rodz == -2: szk_(x, a, b, z0 + .04, z1 - .04)
        else:
            with mebel(f's{nr}.{k}', .2, kat): szk_(x, a, b, z0 + .04, z1 - .04)
            OTW[nr]['sz'].append(f's{nr}.{k}')
    if rodz != -3: box('metal', SW - .06, SW + .02, y0 - .04, y1 + .04, z0 - .03, z0 + .015, (1.0, 1.0, .98), dens=.35)
def okno(y0, y1, z0, z1, n, lit=.02, dep=.24, warm=.75, para=True, room=6):
    if lit < 0: return okno_p(y0, y1, z0, z1, n, lit)
    XI = SW + dep; [q('tynk', p, nn, TY, dens=.7) for p, nn in (([(SW, y0, z0), (XI, y0, z0), (XI, y0, z1), (SW, y0, z1)], (0, 1, 0)), ([(SW, y1, z0), (XI, y1, z0), (XI, y1, z1), (SW, y1, z1)], (0, -1, 0)), ([(SW, y0, z1), (XI, y0, z1), (XI, y1, z1), (SW, y1, z1)], (0, 0, -1)), ([(SW, y0, z0), (XI, y0, z0), (XI, y1, z0), (SW, y1, z0)], (0, 0, 1)))]
    W, H = y1 - y0, z1 - z0; x = XI - .03; q('glass', [(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)], (-1, 0, 0), (lit, (room + .5) / 16, warm, 0), [(0, 0), (W, 0), (W, H), (0, H)], (W, H), 0); f = .055
    for a, b, c, d in ((y0, y1, z1 - f, z1), (y0, y1, z0, z0 + f), *((y0 + (W - f) * k / n, y0 + (W - f) * k / n + f, z0, z1) for k in range(n + 1))): box('metal', x - .06, x, a, b, c, d, AK, 'r', dens=.45)
    if para: box('metal', SW - .06, XI - .06, y0 - .04, y1 + .04, z0 - .03, z0 + .015, (1.0, 1.0, .98), dens=.35)
def pas(w, zb, zt, okna, col=TY, bez=()):
    """pas ściany z otworami; okna = (t0, t1, z0, z1, ile skrzydeł, światło); bez = przedziały t bez ściany"""
    ok = sorted(okna); gr = [0] + [(a[1] + b[0]) / 2 for a, b in zip(ok, ok[1:])] + [w] if ok else [0, w]
    def M(t0, t1, z0, z1):
        if t1 - t0 < .01 or z1 - z0 < .01: return
        T = np.linspace(t0, t1, math.ceil((t1 - t0) / 5) + 1); [q('tynk', [(SW, w - v, z0), (SW, w - u, z0), (SW, w - u, z1), (SW, w - v, z1)], (-1, 0, 0), col, dens=.55) for u, v in zip(T, T[1:])]
    if not ok: return M(0, w, zb, zt)
    for (t0, t1, z0, z1, n, l), u, v in zip(ok, gr, gr[1:]): M(u, t0, zb, zt); M(t1, v, zb, zt); M(t0, t1, zb, z0); M(t0, t1, z1, zt); okno(w - t1, w - t0, z0, z1, n, l)
def wien(a, b, z, col=(.55, .56, .58)):
    w = math.dist(a, b)
    with na_krawedzi(a, b, z): box('plaster', SW, SW + .3, 0, w, 0, .02, TY, 'l', dens=.4); box('metal', SW - .05, SW + .34, -.05, w + .05, .02, .07, col, dens=.35)
def cok(w, zb, zt): box('plaster', SW - .015, SW + .02, 0, w, zb, zt, (.98, .82, .76), 'r', dens=.5)
def kinkiet(y, z): box('metal', SW - .13, SW, y - .16, y + .16, z, z + .10, AK, dens=.4); q('glow', [(SW - .12, y - .12, z - .003), (SW - .02, y - .12, z - .003), (SW - .02, y + .12, z - .003), (SW - .12, y + .12, z - .003)], (0, 0, -1), (1, .86, .66, 1.4), dens=0); light((SW - .16, y, z - .08), (-.35, 0, -1), .1, .1, (1, .82, .58), 130)
def rura(p, r=.022): tube('metal', p, r, STL, 7, .4)
gora = 2 * HP
def okna_rzad(w, zb, h, co=4.6, sz=3.0, n=3, mar=1.2, lp=.12): k = max(1, int((w - 2 * mar) / co)); s = (w - 2 * mar) / k; return [(mar + s * (i + .5) - sz / 2, mar + s * (i + .5) + sz / 2, zb, zb + h, n, .5 if los.random() < lp else .015) for i in range(k)]
# ---- zachód, część północna: 61 m, podcień z drewnem
a, b = (-141, 1601), (-141, 1540); w = 61
with na_krawedzi(a, b, ZF):
    pas(w, HP - .55, gora, [(14.2, 16.0, 4.85, 7.05, 2, .02), (19.8, 24.6, 4.85, 7.05, 4, .02), (28.0, 33.4, 4.85, 7.05, 5, .45), (37.2, 40.4, 4.85, 7.05, 4, .02), (43.4, 46.6, 4.85, 7.05, 4, .02), (49.2, 52.0, 4.85, 7.05, 4, .02), (54.6, 57.4, 4.85, 7.05, 4, .35)])
    pas(21.5, -3.2, HP - .55, []) if False else None
    for t0, t1, ok in ((0, 21.5, [(12.6, 18.6, .85, 2.95, 4, .02)]), (52, 61, [(53.4, 54.6, .85, 2.8, 1, .02), (57.0, 60.0, .85, 2.8, 3, .02)])):      # parter poza podcieniem
        ok = sorted(ok); gr = [t0] + [(u[1] + v[0]) / 2 for u, v in zip(ok, ok[1:])] + [t1]
        for (s0, s1, z0, z1, n, l), u, v in zip(ok, gr, gr[1:]):
            for c, d, e, f in ((u, s0, -3.2, HP - .55), (s1, v, -3.2, HP - .55), (s0, s1, -3.2, z0), (s0, s1, z1, HP - .55)):
                m = max(1, math.ceil((d - c) / 5)); [q('tynk', [(SW, w - c - (d - c) * (j + 1) / m, e), (SW, w - c - (d - c) * j / m, e), (SW, w - c - (d - c) * j / m, f), (SW, w - c - (d - c) * (j + 1) / m, f)], (-1, 0, 0), TY, dens=.55) for j in range(m)] if d - c > .01 else None
            okno(w - s1, w - s0, z0, z1, n, l)
    for k in range(12): s0, s1 = 21.5 * k / 12, 21.5 * (k + 1) / 12; zt = max(-1.15, _plac(0, 1601 - (s0 + s1) / 2) + .38 - ZF); box('plaster', SW - .015, SW + .02, w - s1, w - s0, -2.6, zt, (.98, .82, .76), 'r', dens=.5)
    box('plaster', SW - .015, SW + .02, 0, 9, -1.5, .16, (.98, .82, .76), 'r', dens=.5)
    Y0, Y1, GL = w - 52, w - 21.5, SW + 2.6; hs_ = HP - .55      # podcień: y od 9 do 39,5
    q('deck', [(SW, Y0, hs_), (SW, Y1, hs_), (GL, Y1, hs_), (GL, Y0, hs_)], (0, 0, -1), DK, dens=.7); box('deck', SW - .02, SW + .02, Y0, Y1, hs_ - .02, hs_ + .36, DK, 'r', dens=.5); q('tynk', [(SW, Y1, 0), (GL, Y1, 0), (GL, Y1, hs_), (SW, Y1, hs_)], (0, -1, 0), TY, dens=.6); q('deck', [(SW, Y0, 0), (GL, Y0, 0), (GL, Y0, hs_), (SW, Y0, hs_)], (0, 1, 0), DK, dens=.6)
    YD = w - 43      # drewno na prawo od witryny
    for c, d, e, f in ((Y0, Y0 + 1.4, 0, hs_), (Y0 + 2.7, Y0 + 5.9, 0, hs_), (Y0 + 7.2, YD, 0, hs_), (Y0 + 1.4, Y0 + 2.7, 0, .75), (Y0 + 1.4, Y0 + 2.7, 2.9, hs_), (Y0 + 5.9, Y0 + 7.2, 0, .75), (Y0 + 5.9, Y0 + 7.2, 2.9, hs_)): q('deck', [(GL, c, e), (GL, d, e), (GL, d, f), (GL, c, f)], (-1, 0, 0), DK, dens=.6)
    for y in np.arange(Y0, YD, .14):      # lamele
        if not any(u - .02 < y < u + 1.3 for u in (Y0 + 1.4, Y0 + 5.9)): box('deck', GL - .045, GL, y, y + .06, .02, hs_, tuple(v * los.uniform(.82, 1.15) for v in DK), 'rdu', dens=.35)
    for u in (Y0 + 1.4, Y0 + 5.9): W = 1.3; tafla_(GL + .02, u + .06, u + W - .06, .76, 2.86, -1, otw=(GL, u, u + W, .75, 2.9)); [box('metal', GL - .06, GL + .06, c, d, e, f, AK, dens=.4) for c, d, e, f in ((u, u + W, .7, .76), (u, u + W, 2.86, 2.93), (u, u + .06, .75, 2.9), (u + W - .06, u + W, .75, 2.9), (u + W / 2 - .03, u + W / 2 + .03, .75, 2.9))]
    n = 17; s = (Y1 - YD) / n; dz = {4, 5, 9, 10}
    PRZ = [(0, 2), (2, 4), (4, 6), (6, 9), (9, 11), (11, 13), (13, 15), (15, 17)]      # pola szklenia: każde pęka osobno i jest dość szerokie na motor
    OTW0 = len(OTW)
    for u, v in PRZ:
        u0, v0 = YD + u * s, YD + v * s; OTW.append(dict(ab=wab(GL - .2, u0, v0), z=[0, hs_], n=[-1, 0], sz=[], ra=[])); nr = len(OTW) - 1; dol = .09 if (u in (4, 9)) else .03
        for k in range(u, v):
            with mebel(f's{nr}.{k}', .2, pi / 2): szk_(GL - .03, YD + k * s + .04, YD + (k + 1) * s - .04, .05, hs_ - .1, -1)
            OTW[-1]['sz'].append(f's{nr}.{k}')
        for k in range(u + 1, v):
            with mebel(f'r{nr}.{k}', .4, pi / 2): box('metal', GL - .09, GL, YD + k * s - .03, YD + k * s + .03, .02, hs_ - .1, GRF, dens=.45)
            OTW[-1]['ra'].append(f'r{nr}.{k}')
    for k in sorted({v for p in PRZ for v in p}): y = YD + k * s; box('metal', GL - .09, GL, y - .03, y + .03, 0, hs_, GRF if k % 17 else AK, dens=.45)
    box('metal', GL - .09, GL, YD, Y1, hs_ - .1, hs_, GRF, dens=.4); box('metal', GL - .09, GL, YD, Y1, 0, .012, GRF, 'rd', dens=.4)
    for k0 in (4, 9):      # dwuskrzydłowe drzwi
        y = YD + k0 * s; nr = next(i for i, p in enumerate(PRZ) if p[0] == k0) + OTW0; OTW[nr]['ra'] += [f'r{nr}.d{j}' for j in range(3)]
        with mebel(f'r{nr}.d2', .6, pi / 2): box('metal', GL - .13, GL - .02, y - .05, y + 2 * s + .05, 2.35, 2.5, STL, dens=.4)
        for j in range(2):
          with mebel(f'r{nr}.d{j}', .8, pi / 2): u = y + j * s; [box('metal', GL - .13, GL - .02, c, d, e, f, STL, dens=.4) for c, d, e, f in ((u, u + .09, 0, 2.35), (u + s - .09, u + s, 0, 2.35), (u, u + s, 0, .22), (u, u + s, 2.24, 2.35), (u, u + s, 1.0, 1.07))]; rura([(GL - .17, y + s + (-.12 if j == 0 else .12), .8), (GL - .17, y + s + (-.12 if j == 0 else .12), 1.6)], .016)
    for y in np.arange(Y0 + 2.5, Y1, 4.2): box('metal', SW + 1.2, SW + 1.44, y - .12, y + .12, hs_ - .06, hs_ - .01, (1.2, 1.2, 1.2), dens=.3); q('glow', [(SW + 1.23, y - .09, hs_ - .065), (SW + 1.41, y - .09, hs_ - .065), (SW + 1.41, y + .09, hs_ - .065), (SW + 1.23, y + .09, hs_ - .065)], (0, 0, -1), (1, .9, .74, 1.8), dens=0); light((SW + 1.32, y, hs_ - .1), None, .15, .15, (1, .86, .66), 520)
    for t in (17.8, 26.3, 35.2, 41.9, 47.9, 53.3): kinkiet(w - t, 5.6)
    for t in (11, 56): kinkiet(w - t, 3.0)
# stopnie z ciemnego granitu: wzdłuż podcienia i za północny narożnik
GRA_ = (.58, .575, .58)
for k in range(8):
    e = .36 * k; z = ZF - .146 * k; box('plaster', -142.4 - e, -138.45, 1548.6, 1579.5 + e, z - .146 if k < 7 else z - .6, z, tuple(v * (.96 + .05 * (k % 2)) for v in GRA_), 'dr', dens=.9); [box('plaster', -142.4 - e - .004, -142.4 - e + .03, 1548.6, 1579.5 + e, z - .03, z + .002, (.27, .27, .28), 'dr', dens=.4)]
for y in (1579.0, 1575.4, 1571.8, 1568.2, 1564.6, 1561):
    zd = ZF - .146 * 7; rura([(-142.5, y, ZF), (-142.5, y, ZF + .95), (-145.1, y, zd + .95), (-145.1, y, zd - .1)]); rura([(-142.5, y, ZF + .5), (-145.1, y, zd + .5)], .014)
rura([(-141.1, 1582.4, ZF - .35 + .5), (-141.1, 1580.2, ZF + .9)]); rura([(-141.12, 1599.6, 13.6), (-141.12, 1594, 13.95)])
exec((TU / 'sektor_szkola_srodek.py').read_text())
# ---- zachód, część południowa i przylegające ściany
with na_krawedzi((-138.5, 1540), (-138.5, 1502), ZF): pas(38, HP - .3, gora - .5, okna_rzad(38, 4.75, 2.1, 5.2, 3.1, 4)); pas(38, -1.6, HP - .3, [(2, 3.3, .85, 2.8, 1, .02), (6, 7.3, .85, 2.8, 1, .02), (10, 14, .85, 2.8, 4, .02), (17, 21, .85, 2.8, 4, .4), (24.5, 25.8, .85, 2.8, 1, .02), (28, 32, .85, 2.8, 4, .02), (34.5, 35.8, .85, 2.8, 1, .02)]); cok(38, -1.5, .16); [kinkiet(38 - t, 5.6) for t in (5.2, 15.8, 26.6)]
with na_krawedzi((-141, 1540), (-138.5, 1540), ZF): pas(2.5, -1.6, gora, [])
with na_krawedzi((-138.5, 1502), (-117, 1502), ZF): pas(21.5, HP - .3, gora - .5, okna_rzad(21.5, 4.75, 2.1, 5, 3, 4)); pas(21.5, -1.8, HP - .3, okna_rzad(21.5, .85, 2.0, 5, 3, 4)); cok(21.5, -1.7, .16)
with na_krawedzi((-117, 1502), (-117, 1540), ZF): pas(38, HP - .3, gora - .5, okna_rzad(38, 4.75, 2.1, 5, 3.4, 4)); pas(38, -2.6, HP - .3, okna_rzad(38, .5, 2.4, 5, 3.4, 4)); cok(38, -2.5, .1)
with na_krawedzi((-117, 1540), (-117, 1562), ZF): pas(22, HP - .3, gora, okna_rzad(22, 4.75, 2.1, 5, 3.4, 4)); pas(22, -2.6, HP - .3, [(*o[:5], -1 if i > 1 else o[5]) for i, o in enumerate(okna_rzad(22, .5, 2.4, 5, 3.4, 4))]); cok(22, -2.5, .1)
with na_krawedzi((-117, 1562), (-105, 1562), ZF): pas(12, HP - .3, gora, [(1.5, 10.5, 4.6, 6.9, 6, -2)]); pas(12, -2.6, HP - .3, []); cok(12, -2.5, .1)
with na_krawedzi((-105, 1562), (-105, 1589), ZF): pas(27, HP - .3, gora, [(1.5, 25.5, 4.6, 6.9, 16, -2)]); pas(27, -2.6, HP - .3, [(15.2, 17.8, 0, 2.6, 2, -3)]); [box('plaster', SW - .015, SW + .02, u, v, -2.5, .1, (.98, .82, .76), 'r', dens=.5) for u, v in ((0, 9.2), (11.8, 27))]
with na_krawedzi((-105, 1589), (-84, 1589), ZF): pas(21, HP - .3, gora, okna_rzad(21, 4.75, 2.1, 5, 3.4, 4)); pas(21, -2.6, HP - .3, okna_rzad(21, .5, 2.4, 5, 3.4, 4)); cok(21, -2.5, .1)
with na_krawedzi((-84, 1589), (-70, 1589), ZL): pas(14, 3.3, 7.6, okna_rzad(14, 4.6, 2, 3.4, 1.2, 1)); pas(14, .3, 3.3, []);
with na_krawedzi((-70, 1589), (-70, 1610), ZL): pas(21, 3.4, 7.6, okna_rzad(21, 4.6, 2, 3.4, 1.2, 1)); pas(21, -1, 3.4, okna_rzad(21, .9, 1.9, 3.4, 1.2, 1)); cok(21, -.9, .25)
with na_krawedzi((-84, 1610), (-84, 1589), ZL): pas(21, 7.5, 3 * HP, [])
# ---- północ: trzy kondygnacje od strony dziedzińca; s liczone od zachodniego narożnika
S = lambda w, *ok: [(w - s1, w - s0, z0, z1, n, l) for s0, s1, z0, z1, n, l in ok]
with na_krawedzi((-84, 1610), (-127, 1610), ZL):
    w = 43; kw = [(27.0, 27.9, z, z + .75, 1, .3) for z in (9.6,)]
    pas(w, 7.8, 3 * HP, S(w, (3.4, 8.2, 8.75, 10.95, 4, .02), (10.8, 12.0, 8.75, 10.95, 1, .02), (15.2, 19.4, 8.75, 10.95, 4, .5), (22.0, 23.0, 8.75, 10.95, 1, .02), (24.4, 25.4, 8.75, 10.95, 1, .02), (27.4, 28.3, 9.7, 10.5, 1, .3), (31, 35, 8.75, 10.95, 4, .02), (37.5, 41.5, 8.75, 10.95, 4, .02)))
    pas(w, 3.6, 7.8, S(w, (2.6, 3.7, 4.75, 6.9, 1, .02), (4.9, 6.0, 4.75, 6.9, 1, .02), (7.2, 8.3, 4.75, 6.9, 1, .4), (9.5, 10.6, 4.75, 6.9, 1, .02), (11.8, 12.9, 4.75, 6.9, 1, .02), (15.6, 18.8, 4.75, 6.9, 3, .02), (21.0, 24.2, 4.75, 6.9, 3, .02), (27.4, 28.3, 5.8, 6.6, 1, .3), (31, 34.4, 4.75, 6.9, 3, .02), (37.5, 41, 4.75, 6.9, 3, .02)))
    pas(w, -1, 3.6, S(w, (2.2, 3.3, .75, 2.8, 1, .02), (4.6, 6.6, .02, 2.7, 1, .01), (8.6, 9.7, .75, 2.8, 1, .02), (10.9, 12.0, .75, 2.8, 1, .4), (15.2, 17.6, .02, 2.5, 2, .5), (20.6, 21.7, .75, 2.8, 1, .02), (23, 24.1, .75, 2.8, 1, .02), (30.5, 31.6, .75, 2.8, 1, .02), (33, 34.1, .75, 2.8, 1, .02), (36, 37.1, .75, 2.8, 1, .02), (39, 40.1, .75, 2.8, 1, .02))); cok(w, -.9, .3)
    q('metal', [(SW + .1, 4.6, .02), (SW + .1, 6.6, .02), (SW + .1, 6.6, 2.7), (SW + .1, 4.6, 2.7)], (-1, 0, 0), (.16, .17, .19), dens=.5)
    for s in (13.9, 20, 29.6): kinkiet(s, 7.6)
    for s in (7.6, 22.4): kinkiet(s, 3.3)
    # wejście do żłobka: malowany portal
    P_ = lambda n, y0, y1, z0, z1, x=SW - .45, d=.6: obraz(n, [(x, y1, z0), (x, y0, z0), (x, y0, z1), (x, y1, z1)], (-1, 0, 0), dens=d)
    P_('turkus', 14.9, 15.2, 0, 3.7); P_('turkus', 17.6, 19.4, 0, 3.7); P_('zlobek', 15.2, 17.6, 2.55, 3.27); P_('turkus', 15.2, 17.6, 3.27, 3.7); P_('czer', 13.2, 14.9, 0, 3.7); [P_('roz', 14.55 + .1 * math.sin(k * 1.4), 14.9, 3.7 * k / 8, 3.7 * (k + 1) / 8, SW - .46) for k in range(8)]; P_('nieb', 19.4, 19.75, 0, 3.7)
    for n, y, nn in (('czer', 13.2, -1), ('nieb', 19.75, 1), ('turkus', 15.2, 1), ('turkus', 17.6, -1)): h_ = 3.7 if y in (13.2, 19.75) else 2.55; obraz(n, [(SW - .45, y, 0), (SW, y, 0), (SW, y, h_), (SW - .45, y, h_)], (0, nn, 0), dens=.5)
    box('plaster', SW - .45, SW, 13.2, 19.75, 3.7, 3.74, (.5, .5, .52), dens=.4); obraz('turkus', [(SW - .45, 17.6, 2.55), (SW - .45, 15.2, 2.55), (SW, 15.2, 2.55), (SW, 17.6, 2.55)], (0, 0, -1), dens=.5); light((SW - .3, 16.4, 2.5), None, .8, .2, (1, .88, .7), 420)
    box('metal', SW - 1.7, SW - .8, 10.9, 13.0, .02, 2.0, (.55, .06, .08), dens=.5)      # czerwona szafa z listew
    for k in range(13): box('metal', SW - 1.74, SW - 1.7, 10.86, 13.04, .08 + k * .15, .19 + k * .15, (1.25, .16, .20) if k % 3 else (1.3, .42, .52), dens=.4); box('metal', SW - 1.7, SW - .8, 13.0, 13.04, .08 + k * .15, .19 + k * .15, (1.25, .16, .20), dens=.3)
with na_krawedzi((-70, 1610), (-84, 1610), ZL): pas(14, 3.5, 7.6, okna_rzad(14, 4.6, 2, 2.3, 1.1, 1)); pas(14, -1, 3.5, okna_rzad(14, .8, 2, 2.3, 1.1, 1, 1.2, .3)); cok(14, -.9, .3)
# ---- ściana z muralem i wnęka dolnego wejścia
def tekst(t, h, x, y):
    from matplotlib.textpath import TextPath; from matplotlib.font_manager import FontProperties
    P_ = Polygon()
    for v in TextPath((0, 0), t, h, prop=FontProperties(family='DejaVu Sans', weight='bold')).to_polygons(): P_ = P_.symmetric_difference(Polygon(v).buffer(0)) if len(v) > 3 else P_
    return shapely.affinity.translate(P_.simplify(h * .01), x, y)
import shapely.affinity
def mural():
    """kwiat-tarcza na łodydze z ołówka: rozłączne plamy koloru, u = metry od lewej, v = metry od dołu"""
    ROZ, CZE, BIE, CZA, ZIL, ZI2, NIE = (1.42, .42, .62), (1.30, .13, .17), (1.42, 1.4, 1.34), (.04, .04, .045), (.16, .92, .72), (.10, .62, .50), (.22, .62, 1.05); L = []
    ko = lambda u, v, r: Point(u, v).buffer(r, 20); cx, dol, r = 3.2, 4.35, 2.35
    tar = unary_union([sbox(cx - r, dol, cx + r, dol + 2.1), ko(cx, dol, r).intersection(sbox(0, 0, 9, dol))] + [ko(cx - r + r * 2 * (k + .5) / 7, dol + 2.1, r / 7) for k in range(7)])
    L.append((tekst('S', .82, cx + .58, dol - .22), BIE)); L.append((tekst('P', .82, cx + 1.22, dol - .22), CZA)); L.append((ko(cx + 2.0, dol - .12, .10), BIE))
    kr = lambda r0, r1: ko(cx, dol - 2.0, r1).difference(ko(cx, dol - 2.0, r0)).intersection(tar)
    L += [(kr(0, .42), ROZ), (kr(.42, .85), CZE), (kr(.85, 1.3), ROZ), (kr(1.3, 1.75), CZE)]
    fala = unary_union([ko(cx + .22 + .43 * k, dol + 1.05, .24) for k in range(5)] + [sbox(cx, dol - 3, cx + r, dol + 1.05)]); L.append((fala.intersection(tar), CZE))
    L.append((ko(cx + .25, dol + 1.35, .95).intersection(sbox(0, dol + 1.0, 9, 9)).difference(fala), BIE))
    for k in range(11): L.append((sbox(cx - r + .215 * k, dol - 3, cx - r + .215 * k + .105, dol + .95 + .12 * math.sin(k * 1.7)).intersection(tar), CZE))
    L.append((tar, ROZ))
    for k in range(4): L.append((sbox(cx - .44 + k * .22, .95, cx - .22 + k * .22, 2.02), ZIL if k % 2 == 0 else BIE))
    gr = Polygon([(cx - .44, .95), (cx + .44, .95), (cx, .05)]); L += [(gr.intersection(sbox(0, 0, 9, .36)), CZA), (gr, ROZ)]
    li = ko(cx + 1.35, .55, .95).intersection(ko(cx + 1.35, 1.75, .95)); li = shapely.affinity.scale(li, 1.05, 1.25); L += [(li.intersection(sbox(0, 0, 9, 1.15)), NIE), (li, ZI2)]
    L.append((unary_union([sbox(cx - 2.5 + .34 * k, 0 + .30 * k, cx - 2.5 + .34 * k + .42, .30 * k + .42) for k in range(6)] + [Polygon([(cx - 2.5, 0), (cx - 2.1, 0), (cx - .45, 1.55), (cx - .45, 1.95)])]).difference(sbox(cx - .5, 0, 9, 3)), CZA)); zaj = Polygon()
    for P_, c in L:
        P_ = P_.difference(zaj).simplify(.012); zaj = zaj.union(P_).buffer(0)
        for g_ in getattr(P_, 'geoms', [P_]):
            if g_.geom_type != 'Polygon' or g_.area < .002: continue
            for t in shapely.constrained_delaunay_triangles(g_).geoms: e = list(t.exterior.coords)[:3]; e.append(e[2]); q('tynk', [(SW - .02, 9 - u, 4.25 + v) for u, v in e], (-1, 0, 0), c, dens=.35)
WN = 3.0      # głębokość wnęki pod pasem
with na_krawedzi((-127, 1610), (-127, 1601), ZL):
    w = 9; pas(w, 4.2, 3 * HP, []); mural(); q('tynk', [(SW, 9, -1), (SW, 8, -1), (SW, 8, 2.95), (SW, 9, 2.95)], (-1, 0, 0), TY, dens=.5); q('tynk', [(SW, 9, 2.95), (SW, 8, 2.95), (SW, 8, 4.2), (SW, 9, 4.2)], (-1, 0, 0), TY, dens=.5)
    X = SW - .25; obraz('pas', [(X, 8.0, 2.95), (X, 0, 2.95), (X, 0, 4.2), (X, 8.0, 4.2)], (-1, 0, 0), dens=.8); q('tynk', [(X, 0, 2.95), (X, 8, 2.95), (SW + WN, 8, 2.95), (SW + WN, 0, 2.95)], (0, 0, -1), (1.0, 1.0, .98), dens=.6); obraz('turkus', [(SW, 8, 2.95), (X, 8, 2.95), (X, 8, 4.2), (SW, 8, 4.2)], (0, 1, 0), dens=.4); box('metal', X, SW, 0, 8, 4.2, 4.23, (.5, .5, .52), dens=.3)
    q('tynk', [(SW + WN, -3, -1), (SW + WN, 8, -1), (SW + WN, 8, 2.95), (SW + WN, -3, 2.95)], (-1, 0, 0), TY, dens=.6); q('tynk', [(SW, 8, -1), (SW + WN, 8, -1), (SW + WN, 8, 2.95), (SW, 8, 2.95)], (0, -1, 0), TY, dens=.6); box('metal', SW + WN - .9, SW + WN - .1, 6.6, 7.6, .02, 1.25, (.12, .13, .15), dens=.5)
    for y in (1.6, 4.2, 6.6): light((SW + 1.4, y, 2.85), None, .2, .2, (1, .88, .7), 420); q('glow', [(SW + 1.3, y - .1, 2.94), (SW + 1.5, y - .1, 2.94), (SW + 1.5, y + .1, 2.94), (SW + 1.3, y + .1, 2.94)], (0, 0, -1), (1, .9, .74, 1.8), dens=0)
with na_krawedzi((-127, 1601), (-141, 1601), ZL):
    w = 14; pas(w, 7.8, ZF - ZL + gora, [(1.4, 4.8, 8.75, 10.95, 3, .02), (6.2, 8.2, 8.75, 10.95, 2, .02)]); pas(w, 4.2, 7.8, [(1.4, 4.8, 4.85, 7.0, 3, .4), (6.2, 8.2, 4.85, 7.0, 2, .02)])
    for c, d, e, f in ((0, 5.2, -.5, 4.2), (5.2, 5.9, -.5, 4.2)): q('tynk', [(SW, c, e), (SW, d, e), (SW, d, f), (SW, c, f)], (-1, 0, 0), TY, dens=.55)
    X = SW - .25; obraz('turkus', [(X, 14.25, 2.95), (X, 6.6, 2.95), (X, 6.6, 4.2), (X, 14.25, 4.2)], (-1, 0, 0), dens=.6); obraz('nieb', [(X, 6.6, -.4), (X, 5.9, -.4), (X, 5.9, 4.2), (X, 6.6, 4.2)], (-1, 0, 0), dens=.5); obraz('turkus', [(X, 7.6, -.2), (X, 6.6, -.2), (X, 6.6, 2.95), (X, 7.6, 2.95)], (-1, 0, 0), dens=.5); obraz('nieb', [(SW, 5.9, -.4), (X, 5.9, -.4), (X, 5.9, 4.2), (SW, 5.9, 4.2)], (0, -1, 0), dens=.3); obraz('turkus', [(X, 7.6, -.2), (SW + WN, 7.6, -.2), (SW + WN, 7.6, 2.95), (X, 7.6, 2.95)], (0, 1, 0), dens=.4); box('metal', X, SW, 5.9, 14.2, 4.2, 4.23, (.5, .5, .52), dens=.3)
    q('tynk', [(X, 7.6, 2.95), (X, 17, 2.95), (SW + WN, 17, 2.95), (SW + WN, 7.6, 2.95)], (0, 0, -1), (1.0, 1.0, .98), dens=.6); W = 9.4; q('glass', [(SW + WN, 7.6, 0), (SW + WN, 17, 0), (SW + WN, 17, 2.95), (SW + WN, 7.6, 2.95)], (-1, 0, 0), (.55, 5.5 / 16, .8, 0), [(0, 0), (W, 0), (W, 2.95), (0, 2.95)], (W, 2.95), 0)
    for k in range(9): y = 7.6 + W * k / 8; box('metal', SW + WN - .08, SW + WN, y - .04, y + .04, 0, 2.95, STL if k in (2, 3, 4) else AK, 'r', dens=.4)
    box('metal', SW + WN - .08, SW + WN, 7.6, 17, 2.2, 2.3, AK, 'r', dens=.4); light((SW + 1.2, 10.5, 2.85), None, .2, .2, (1, .88, .7), 520); q('glass', [(SW - 1.8, 8.2, 2.75), (SW - .3, 8.2, 2.6), (SW - .3, 12.6, 2.6), (SW - 1.8, 12.6, 2.75)], (0, 0, 1), (.02, 6.5 / 16, .5, 0), [(0, 0), (1, 0), (1, 1), (0, 1)], (0, 0), 0); [rura([(SW - 1.7, y, 2.75), (SW - .25, y, 3.9)], .014) for y in (8.4, 9.8, 11.2, 12.4)]
    for y in (1.2,): kinkiet(y, 7.6)
# stopnie z górnego placu na dziedziniec
for k in range(15): x = -140.8 + k * .31; z = 12.72 - k * .157; box('plaster', x, x + .33, 1601.05, 1604.6, z - .5, z, (1.05, 1.03, .98), 'd', dens=.8)
for y in (1601.3, 1604.5): rura([(-140.8, y, 12.6), (-140.8, y, 13.65), (-136.3, y, 11.4), (-135.7, y, 11.4), (-135.7, y, 10.4)]); rura([(-140.8, y, 13.2), (-136.3, y, 10.95)], .014)
for x0, x1 in ((-140.8, -138.5), (-138.5, -136.2)): z = 12.72 - (x0 + 140.8) / .31 * .157; box('plaster', x0, x1, 1604.6, 1604.85, 9.8, z + .12, (1.1, 1.08, 1.02), dens=.6)
# ================= dachy, attyki, wentylacja =================
for P_, z in ((GLOW, ZF + gora), (POLU, ZF + gora - .5), (PRZE, ZL + 7.6)):
    plyta(P_.buffer(-.28), z - .32, 'plaster', (.52, .52, .53), .3); [wien(a, b, z) for a, b in krawedzie(P_, .3)]
    for a, b in krawedzie(P_, .3):
        with na_krawedzi(a, b, z): q('tynk', [(SW + .3, 0, -.32), (SW + .3, math.dist(a, b), -.32), (SW + .3, math.dist(a, b), .02), (SW + .3, 0, .02)], (1, 0, 0), TY, dens=.2)
ZD = ZF + gora - .3; SRE = (.92, .94, .97)
def zaluzje(x0, x1, y0, y1, z, h):
    for k in range(int(h / .16)): zz = z + .1 + k * .16; box('metal', x0, x1, y0, y0 + .05, zz, zz + .11, (.62, .63, .65), dens=.3); box('metal', x0, x1, y1 - .05, y1, zz, zz + .11, (.62, .63, .65), dens=.3); box('metal', x0, x0 + .05, y0, y1, zz, zz + .11, (.62, .63, .65), dens=.3); box('metal', x1 - .05, x1, y0, y1, zz, zz + .11, (.62, .63, .65), dens=.3)
    box('metal', x0 + .1, x1 - .1, y0 + .1, y1 - .1, z, z + h * .8, (.12, .12, .13), 'd', dens=.2)
def wywiew(x, y, z, r=.55): tube('metal', [(x, y, z), (x, y, z + .7), (x, y, z + .72), (x, y, z + 1.0), (x, y, z + 1.02), (x, y, z + 1.35), (x, y, z + 1.36)], [r * .55, r * .55, r * .8, r * 1.15, r * 1.15, r * .7, .02], SRE, 6, .4)
zaluzje(-125, -112, 1591.5, 1600, ZD, 2.3); zaluzje(-110, -104.5, 1592, 1599, ZD, 2.0)
for x0, x1, y0, y1, h in ((-103, -92, 1593.5, 1595.6, 1.3), (-96, -94, 1595.6, 1604, 1.3), (-103, -101, 1595.6, 1606, 1.1), (-92.5, -88, 1600, 1603, 1.7), (-132, -128, 1560, 1562.4, 1.5), (-128, -121, 1545, 1547, 1.1)):
    box('metal', x0, x1, y0, y1, ZD + .35, ZD + .35 + h, SRE, dens=.4); [box('metal', u - .03, u + .03, y0 - .03, y1 + .03, ZD + .33, ZD + .38 + h, (.75, .77, .8), dens=.2) for u in np.arange(x0 + .9, x1, 1.2)]; [tube('metal', [(u, v, ZD), (u, v, ZD + .4)], .04, AK, 4, .1) for u in (x0 + .3, x1 - .3) for v in (y0 + .2, y1 - .2)]
for x, y in ((-122, 1603), (-117, 1602.5), (-109, 1602), (-99.5, 1599), (-90, 1606), (-130, 1575), (-124, 1555), (-127, 1520)): wywiew(x, y, ZD - (.5 if y < 1540 else 0), los.uniform(.5, .75))
tube('metal', [(-87, 1593, ZD), (-87, 1593, ZD + 3.6)], .16, SRE, 8, .4); [tube('metal', [(x, y, ZD), (x, y, ZD + 4.5)], .02, AK, 4, .1) for x, y in ((-126, 1609), (-106, 1609), (-140, 1600), (-140, 1570), (-140, 1542))]
box('metal', -139.5, -138.6, 1573, 1574.6, ZD + .4, ZD + 1.3, (1.1, 1.1, 1.1), dens=.4)
for x, y in ((-84, 1609.7), (-70.3, 1609.7), (-70.3, 1589.3)): pass
pret_ = lambda a, b, z: (rura([(*a, z + 1.0), (*b, z + 1.0)], .02), rura([(*a, z + .55), (*b, z + .55)], .012), [rura([(a[0] + (b[0] - a[0]) * k / 7, a[1] + (b[1] - a[1]) * k / 7, z - .1), (a[0] + (b[0] - a[0]) * k / 7, a[1] + (b[1] - a[1]) * k / 7, z + 1)], .016) for k in range(8)]); pret_((-83.6, 1609.8), (-70.2, 1609.8), ZL + 7.6); pret_((-70.2, 1609.8), (-70.2, 1589.3), ZL + 7.6); print('budynek', len(Q), flush=True)
# ================= maszty z banerami, lampy, mała architektura =================
for k, (n, y) in enumerate((('fserock', 1597.2), ('fpolska', 1594.0), ('fue', 1590.8))):
    x = -148.2; z = G(x, y); tube('metal', [(x, y, z - .2), (x, y, z + .06), (x, y, z + .07), (x, y, z + 8.6)], [.12, .12, .055, .035], GRF, 8, .4); tube('metal', [(x, y, z + 8.2), (x, y - 1.72, z + 8.2)], .015, GRF, 5, .2); u0, v0, u1, v1 = ZN[n]
    for i in range(8):      # baner: osiem łamanych pasów, z obu stron
        f0, f1 = i / 8, (i + 1) / 8; dx = lambda f: .16 * f * math.sin(f * 7 + k); P_ = [(x + dx(f0), y - .06 - 1.62 * f0, z + 3.05 - .12 * f0), (x + dx(f1), y - .06 - 1.62 * f1, z + 3.05 - .12 * f1), (x + dx(f1) * .3, y - .06 - 1.62 * f1, z + 8.16), (x + dx(f0) * .3, y - .06 - 1.62 * f0, z + 8.16)]
        for s in (-1, 1): g0, g1_ = (f0, f1) if s < 0 else (1 - f0, 1 - f1); U = lambda f: u0 + (u1 - u0) * f; q('znak', [(p[0] + s * .006, *p[1:]) for p in P_], (s, 0, 0), (1, 1, 1), uv=[(U(g0), 1 - v1), (U(g1_), 1 - v1), (U(g1_), 1 - v0), (U(g0), 1 - v0)], dens=.5)
def lampap(x, y, h=4.6):
    z = G(x, y); tube('metal', [(x, y, z - .3), (x, y, z + h - .5), (x, y, z + h - .48), (x, y, z + h - .1), (x, y, z + h - .09)], [.06, .05, .07, .07, .02], GRF, 8, .4); [tube('metal', [(x + .06 * cos(a), y + .06 * sin(a), z + h - .45), (x + .30 * cos(a), y + .30 * sin(a), z + h)], .014, GRF, 4, .2) for a in (.5, 2.07, 3.64, 5.21)]
    tube('metal', [(x, y, z + h), (x, y, z + h + .05), (x, y, z + h + .06), (x, y, z + h + .10)], [.36, .36, .30, .02], GRF, 12, .3); q('glow', [(x - .2, y - .2, z + h - .01), (x + .2, y - .2, z + h - .01), (x + .2, y + .2, z + h - .01), (x - .2, y + .2, z + h - .01)], (0, 0, -1), (1, .88, .68, 1.7), dens=0); light((x, y, z + h - .06), None, .3, .3, (1, .84, .6), 1500)
for x, y in ((-153, 1604), (-153.5, 1588), (-153.5, 1572), (-153.5, 1557), (-148, 1541), (-147, 1524), (-147, 1508), (-139, 1613), (-128, 1620.5), (-112, 1625), (-96, 1625), (-148.5, 1619)): lampap(x, y)
for x, y, a in ((-172, 1622.5, -pi / 2), (-165.2, 1594, 0), (-170, 1562, 0), (-170, 1534, 0), (-168, 1507, .6), (-150, 1641.2, -pi / 2), (-118, 1640.6, -pi / 2), (-88, 1640, -pi / 2), (-177, 1641.3, -pi / 2)): lampa(x, y, a, 8.5, (1, .93, .82), 5200, 1.1)
for y in np.arange(1548, 1606, 2.6): x = -158.2; z = G(x, y); tube('metal', [(x, y, z - .1), (x, y, z + .95), (x, y, z + .96)], [.05, .05, .02], (.13, .14, .16), 8, .4)
def kosz_(x, y, a=0):
    with ramka(x, y, G(x, y), a):
        box('metal', -.24, .24, -.24, .24, .04, .1, GRF, dens=.4); box('metal', -.2, .2, -.2, .2, .1, .86, (.08, .08, .09), dens=.4)
        for i in range(4):
            for s in (-1, 1): u = -.2 + i * .105; box('deck', u, u + .085, s * .225 - .015, s * .225 + .015, .12, .86, (1.5, .75, .36), dens=.4); box('deck', s * .225 - .015, s * .225 + .015, u, u + .085, .12, .86, (1.5, .75, .36), dens=.4)
        [box('metal', u - .02, u + .02, v - .02, v + .02, .1, 1.12, GRF, dens=.3) for u in (-.22, .22) for v in (-.22, .22)]; box('metal', -.25, .25, -.25, .25, 1.1, 1.14, GRF, dens=.4)
for x, y in ((-166, 1622), (-149.5, 1586), (-149.5, 1560), (-124, 1622), (-104, 1624.5)): kosz_(x, y)
for x in (-122, -118.8, -115.6): lawka(x, 1624.6, G(x, 1624.6), -pi / 2)
for y in (1590, 1547): lawka(-150.6, y, G(-150.6, y), 0)
with ramka(-134.5, 1624.9, G(-134.5, 1624.9), 0):      # osłona śmietnika z grafitowych listew
    box('metal', -2.6, 2.6, -1.1, 1.1, .05, 2.1, (.05, .05, .055), dens=.4); [box('metal', -2.66, 2.66, -1.16, 1.16, .12 + k * .2, .27 + k * .2, (.24, .26, .29), 'd', dens=.45) for k in range(10)]; box('metal', -2.8, 2.8, -1.3, 1.3, 2.1, 2.2, (.2, .21, .23), dens=.5)
with ramka(-149, 1505, G(-149, 1505), pi / 2):      # wiata rowerowa
    [tube('metal', [(u, v, -.2), (u, v, 2.5)], .05, GRF, 6, .3) for u in (-4, 0, 4) for v in (-1.1, 1.1)]; box('metal', -4.4, 4.4, -1.5, 1.5, 2.5, 2.62, GRF, dens=.6); [rura([(u, -.7, 0), (u, -.7, .8), (u, .1, .8), (u, .1, 0)], .025) for u in np.arange(-3.6, 3.9, .9)]
# plac zabaw żłobka
with ramka(-67.5, 1629, G(-67.5, 1629), .3):
    NI, PO, ZO = (.12, .34, 1.1), (1.5, .55, .08), (1.4, 1.05, .12); [box('metal', u - .05, u + .05, v - .05, v + .05, 0, 2.3, NI, dens=.4) for u in (-1, .4) for v in (-.7, .7)]; box('deck', -1, .4, -.7, .7, 1.0, 1.08, (1.3, .8, .5), dens=.5); [box('metal', -1, .4, s * .7 - .02, s * .7 + .02, 1.15, 1.7, PO, dens=.4) for s in (-1, 1)]; q('metal', [(-1.2, -.9, 2.3), (.6, -.9, 2.3), (.6, 0, 2.9), (-1.2, 0, 2.9)], (0, -1, 1), PO, dens=.4); q('metal', [(-1.2, .9, 2.3), (.6, .9, 2.3), (.6, 0, 2.9), (-1.2, 0, 2.9)], (0, 1, 1), PO, dens=.4)
    q('metal', [(.4, -.35, 1.05), (2.5, -.35, .2), (2.5, .35, .2), (.4, .35, 1.05)], (.4, 0, 1), ZO, dens=.5); [q('metal', [(.4, s * .35, 1.05), (2.5, s * .35, .2), (2.5, s * .35, .4), (.4, s * .35, 1.25)], (0, s, 0), NI, dens=.4) for s in (-1, 1)]
for k in range(6): panele((-76 + 2.6 * k, 1635), (-73.4 + 2.6 * k, 1635), 1.2, (.09, .09, .1))
for k in range(4): pret((-75.5, 1624.2 + 2.7 * k), (-75.5, 1626.9 + 2.7 * k), 1.2, (.08, .08, .09))
for x, y, a in ((-133.4, 1631.9, pi / 2), (-125.9, 1631.8, pi / 2), (-103.4, 1632, -pi / 2), (-166.9, 1566.3, 0), (-166.9, 1553.7, pi)): zaparkuj(x, y, a)
tab('parking', -139.8, 1631.5, pi, .6, .6, 2.0)
# ================= zieleń: stare drzewa na trawniku, młode przy palikach, trawy, sosny =================
def mlode(x, y):
    z = G(x, y); drzewo(x, y, z, 3.8, 9); [tube('deck', [(x + .55 * cos(a), y + .55 * sin(a), z - .2), (x + .5 * cos(a), y + .5 * sin(a), z + 1.55)], .035, (1.2, .9, .6), 6, .3) for a in (.5, 2.6, 4.7)]; [tube('deck', [(x + .5 * cos(a), y + .5 * sin(a), z + 1.5), (x + .5 * cos(a + 2.1), y + .5 * sin(a + 2.1), z + 1.5)], .025, (1.2, .9, .6), 5, .2) for a in (.5, 2.6, 4.7)]
for x, y in ((-141.5, 1614.5), (-143.5, 1621), (-126.5, 1617.5), (-150, 1615.5), (-170.5, 1597), (-126.5, 1626.2), (-108, 1626.2), (-92, 1626.2)): mlode(x, y)
SLO = [(.30, .24, .12), (.24, .19, .10), (.34, .27, .13)]; ZA = unary_union([JEZ, PARK, NIEB, JASN, CHOD, HD, ZLO]).buffer(.9)
for P_ in KORA[-2:] + KORA[:2]:
    x0, y0, x1, y1 = P_.bounds
    for _ in range(int(P_.area * 1.5)):
        x, y = los.uniform(x0, x1), los.uniform(y0, y1)
        if P_.contains(Point(x, y)): krzak(x, y, .32, los.uniform(.4, .65), SLO, 9)
STARE = [(-176, 1631.5), (-168, 1628.2), (-158.5, 1626), (-151.5, 1631), (-172, 1611.5), (-178, 1604), (-175, 1592), (-179, 1583), (-174.5, 1574), (-179.5, 1562), (-175.5, 1549), (-180, 1537), (-176, 1524), (-179, 1512), (-173, 1500), (-180, 1491), (-152.5, 1566), (-152.8, 1552), (-143.8, 1531), (-144, 1514), (-165, 1492), (-152, 1493)]
for k, (x, y) in enumerate(STARE): drzewo(x, y, G(x, y), los.uniform(9, 13), 22) if k not in (4, 9, 20) else swierk(x, y, G(x, y), los.uniform(7, 10))
for x, y in ((-181, 1628), (-172.5, 1602), (-181, 1575), (-172.6, 1583), (-181, 1549), (-172.5, 1541), (-181.5, 1520), (-172.5, 1516), (-155, 1499), (-160, 1624.5)): krzak(x, y, los.uniform(.8, 1.3), los.uniform(1.1, 1.8), [(.13, .08, .05), (.16, .09, .055), (.11, .09, .04)], 22)
BUDT = unary_union(BUD); POMP = Polygon(); nl = las([Polygon([(-99, 1481), (-61, 1481), (-61, 1621), (-68, 1621), (-68, 1587), (-82, 1586), (-99, 1560)]), Polygon([(-187, 1481), (-100, 1481), (-100, 1498), (-150, 1498), (-172, 1488), (-187, 1492)]), Polygon([(-116, 1481), (-99, 1481), (-99, 1540), (-108, 1540)])], ZA, 26, 24, .88)
SZK_L = [siatka((x0, y0), (x1, y1), 1.5, (.10, .11, .12)) for (x0, y0), (x1, y1) in ((( -101 + .0, 1500 + 5.8 * k), (-101, 1505.8 + 5.8 * k)) for k in range(11))]; print('zieleń', nl, len(Q), flush=True)
# ================= dane dla gry =================
WODA = RZEKA; OBSZ = LAD.intersection(TER); NAWY = [(CHOD, 2), (JASN, 2), (JEZ, 2), (PARK.union(NIEB), 2), (KOR, 6)]; BUD = BUD + [PS.difference(PODC)]; KOR_ = PODJ = Polygon(); CZYSTE = unary_union([DR1.buffer(2.6), DR2.buffer(2.6), CHOD.buffer(-.3)]).intersection(TER)
SO = list(np.linspace(6, TRASA.length - 6, 16)); SZER = lambda s: 13; MAPA = [XG[0], YG[0], XG[1], YG[1]]; META = dict(doswietl=[[round(float(v), 2) for v in k] for k in DOSW], wnetrze=WNETRZE, miejsce=['Szkoła', [-168, 1615.5, round(math.radians(118), 3)]])
NAPISY = [('Szkoła', -128, 1572, 10, 12)]
