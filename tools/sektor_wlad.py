# Nasielska od Pułtuskiej do Domu Handlowego „U Włada”: bloki, garaże, straż pożarna, dom kultury, sklep nocny i osiedle domków. Nakładka na sektor pogodna i teren na zachód od niego.
XG, YG = (-700, -250), (34, 214)
SP5 = Point(-625, 138); TRASA = LineString([(-251, 44), (-300, 57), (-347, 70), (-382, 78), (-407, 80), (-480, 104), (-560, 129), (-580, 134), (-630, 151), (-684, 168)])
SZWY = lambda X, Y, z, w: z + .035
def ZNAKI():
    exec((TU / 'sklepy_wspolne.py').read_text().split('# ==== CZESC 2')[0], globals()); znaki_ulic(['ul. Nasielska', 'ul. Polna', 'ul. Zaokopowa', 'ul. Ogrodowa'], [('wlad', 640, 130, (118, 28, 20), .7, 'D.H. „U WŁADA”', (252, 226, 150)), ('nocny', 460, 110, (24, 24, 44), .7, 'Sklep Nocny', (250, 210, 90)), ('osp', 520, 100, (170, 20, 20), .7, 'STRAŻ POŻARNA'), ('kultura', 640, 100, (240, 238, 228), .7, 'Centrum Kultury', (60, 40, 90))])
# ==== SCENA
exec((TU / 'sklepy_wspolne.py').read_text().split('# ==== CZESC 2')[1]); los = random.Random(83)
WLA = NR[30]; PKW = Polygon([(-659, 107), (-640, 100.5), (-620, 99), (-601, 134), (-632, 142), (-637, 124), (-633, 121), (-638.6, 105)]); PKK = Polygon([(-268, 98), (-255, 98), (-255, 126), (-267, 126)]); ulice([PKW, PKK] + [Polygon(q_['p']).buffer(0) for q_ in D['inne'] if q_['k'] == 'parking' and len(q_['p']) > 3]); print('teren', len(Q), flush=True)
pawilon(BUD[WLA], .1, 'wlad', 6.6, 'wlad', 7.0, 1.3); pawilon(BUD[NR[172]], pi * .97, 'nocny', 4.2, 'inne', 3.6, .9, False); pawilon(BUD[NR[314]], 0, 'kultura', 7.4, 'inne', 6.0, .95, False); DOMY_ZR |= {30, 172, 314}
# straż: trzy czerwone bramy
b = BUD[NR[201]]; z = max(g1(*p) for p in b.exterior.coords) + .1; DOMY_ZR.add(201)
for a, c in krawedzie(b, .4):
    w = math.dist(a, c); fr = (a[0] - c[0]) / w < -.75
    with na_krawedzi(a, c, z):
        cokol(w, 'plaster', (.5, .5, .5), 2); sciana(w, 6.2, 'plaster', (1.28, 1.26, 1.2), 0); box('metal', SW - .06, SW + .1, -.05, w + .05, 5.6, 6.6, (.55, .05, .05), dens=.5)
        if fr and w > 8:
            k = max(1, int(w / 5)); s = w / k
            for i in range(k): m = (i + .5) * s; box('metal', SW - .06, SW + .02, m - 1.9, m + 1.9, 0, 3.8, (.75, .06, .05), 'r', dens=.7); [box('metal', SW - .08, SW - .05, m - 1.9, m + 1.9, .1 + j * .62, .14 + j * .62, (.45, .03, .03), dens=.4) for j in range(6)]; q('glass', [(SW - .07, m + 1.6, 2.1), (SW - .07, m - 1.6, 2.1), (SW - .07, m - 1.6, 2.6), (SW - .07, m + 1.6, 2.6)], (-1, 0, 0), (1.1, 5.5 / 16, .8), uv=[(0, 0), (1, 0), (1, 1), (0, 1)], dens=0)
            obraz('osp', [(SW - .07, w / 2 + 2.6, 4.3), (SW - .07, w / 2 - 2.6, 4.3), (SW - .07, w / 2 - 2.6, 5.3), (SW - .07, w / 2 + 2.6, 5.3)], (-1, 0, 0)); light((SW - 1.4, w / 2, 5.4), (.6, 0, -1), 3, .2, (1, .92, .8), 420)
plyta(b.buffer(-.1), z + 6.2, 'plaster', (.42, .42, .43), .3); stanowiska(-636, 105, -.32 + .1, 0); stanowiska(-622, 101.5, .1, 9, auta=.5) if False else None
stanowiska(-611, 107, 1.05 + pi / 2 - .1, 0); [zaparkuj(x, y, a) for x, y, a in ((-625, 106, 1.3), (-628.2, 106.8, 1.3), (-618.4, 105, 1.3), (-612, 120, 2.7), (-614, 125.6, 2.7), (-262, 104, 0), (-262, 110, pi), (-262, 119, 0))]
lampa(-617, 112, pi / 2, 8, (1, .95, .86), 4600, 1.2); pylon(-604, 139.5, .28 + pi / 2, 'wlad', 3.2, .8, 5.2); reszta(110, 210)
for k, x, y, a in ((0, -374, 72, 0), (2, -378, 70, pi / 2), (0, -585, 141, 0), (3, -575, 126, pi / 2)): znak(x, y, a, [(f'ul{k}', 1.05, .22)], 2.6)
# ================= dane dla gry =================
WODA = Polygon(); OBSZ = LAD.intersection(TER); NAWY = [(CHOD, 2), (JEZ, 1), (PARK, 2)]; KOR_ = PODJ = Polygon(); CZYSTE = unary_union([l.buffer(2.6) for k, n, l in GLOW])
SO = list(np.linspace(8, TRASA.length - 8, 18)); SZER = lambda s: 15; MAPA = [XG[0], YG[0], XG[1], YG[1]]; META = dict(miejsce=['U Włada', [-596, 141, round(math.radians(248), 3)]])
NAPISY = [('Nasielska', -470, 101, -17, 11), ('U Włada', -648, 122, 0, 10)]
