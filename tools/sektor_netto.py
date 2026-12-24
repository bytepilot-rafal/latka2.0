# Zachodnia część miasta: Kościuszki od Rynku do Pułtuskiej, Pułtuska ze światłami, Netto z parkingiem, Pepco, komisariat, Dom Handlowy Wodnik i Żabka w bloku przy Pułtuskiej. Nakładka obok miasta (wytnij.py usuwa stąd jego makiety).
XG, YG = (-430, -126), (-400, 4)
SP5 = Point(-300, -245); TRASA = LineString([(-128, -59), (-190, -63), (-243, -66), (-246, -140), (-248, -210), (-251, -262), (-262, -323), (-284, -367), (-303, -397)])
def SZWY(X, Y, z, w):      # na wschodzie miasto, na północy Pogodna: ten sam wzór co w pogodna.py
    k = np.clip((-130 - X) / 60, 0, 1); k = k * k * (3 - 2 * k); m = np.interp(Y, _i['y'] + 2 * np.arange(_i['ny']), MIA[:, 0]); return m * (1 - k) + z * k + .035 * np.clip((-130 - X) / 6, 0, 1)
_pz = lambda P_: float(np.mean(dem(*np.array(P_).T))) + .1
def ZNAKI():
    exec((TU / 'sklepy_wspolne.py').read_text().split('# ==== CZESC 2')[0], globals()); znaki_ulic(['ul. T. Kościuszki', 'ul. Pułtuska', 'ul. Zakroczymska', 'ul. Warszawska'], [('netto', 640, 170, (26, 26, 26)), ('zabka', 640, 170, (12, 82, 38)), ('Pepco', 460, 130, (20, 60, 150)), ('Policja', 460, 100, (24, 44, 110)), ('Wodnik', 460, 100, (30, 90, 130)), ('pepco2', 200, 130, (226, 30, 44), .5, '-30%')])
# ==== SCENA
exec((TU / 'sklepy_wspolne.py').read_text().split('# ==== CZESC 2')[1]); los = random.Random(81)
NETTO, PEP, KOM, WOD = NR[194], NR[311], NR[312], NR[333]; ZAB = next(i for i, k in NR.items() if D['bud'][k]['k'] == 'apartments' and BUD[k].distance(Point(-272, -66)) < 6)
PKN = Polygon([(-340, -290), (-281, -292), (-278, -258), (-285, -256), (-322, -255), (-324, -236), (-335.5, -235), (-335.6, -258), (-341, -262)]); PK2 = [Polygon(q_['p']).buffer(0) for q_ in D['inne'] if q_['k'] == 'parking' and len(q_['p']) > 3]; ulice([PKN] + PK2 + [Polygon([(-268, -100), (-262, -100), (-262, -34), (-268, -34)]), Polygon([(-232, -108), (-206, -108), (-206, -104), (-226, -103), (-226, -74), (-232, -74)])]); print('teren', len(Q), flush=True)
pawilon(BUD[NETTO], 0, 'netto', 5.2, 'netto', 6.6, 1.75); pawilon(BUD[PEP], pi, 'Pepco', 4.8, 'inne', 5.0, 1.4); pawilon(BUD[KOM], 0, 'Policja', 6.2, 'inne', 4.4, .95, False); pawilon(BUD[WOD], pi, 'Wodnik', 6.6, 'wlad', 5.2, 1.1, False); DOMY_ZR |= {194, 311, 312, 333}
for x, y, a, n in ((-337.0, -290.5, pi / 2, 19), (-327.5, -273.6, pi / 2, 15), (-282, -258, -pi / 2, 0)): stanowiska(x + n * 2.6 if a > 0 else x, y, a, n, auta=.42) if n else None
wozki(-333.5, -248, pi / 2, (.95, .75, .05)); pylon(-262, -254, 0, 'netto', 3.0, 1.0, 6.5); [lampa(x, y, a, 8, (1, .95, .86), 4800, 1.2) for x, y, a in ((-322, -276, pi / 2), (-300, -276, pi / 2), (-338, -262, 0))]
# Żabka w parterze bloku: zielony pas, szklane drzwi i logo od strony Pułtuskiej
b = BUD[NR[ZAB]]; WYP[:] = [(1.28, 1.20, 1.0), (.55, .55, .55), (1.1, .8, .55)]; zb = blok(b, 4, 2.85); DOMY_ZR.add(ZAB); e = max(krawedzie(b, .5), key=lambda e: math.dist(*e) * max(0, (e[1][1] - e[0][1]) / math.dist(*e)) ** 3); w = math.dist(*e)
with na_krawedzi(e[0], e[1], zb):
    L0 = min(11, w - 1); s = L0 / 4; ZI = (.06, .42, .14)
    with ramka(-.32, 0, 0, 0):
        for i in range(4): window(1, .5 + i * s, .5 + (i + 1) * s, 0, 2.75, .62 + i * s, .38 + (i + 1) * s, .08, 2.6, 'metal', ZI, True, 1.0, 5 + i % 3, .97)
        box('metal', SW - .25, SW + .35, .3, L0 + .7, 2.75, 3.85, ZI, dens=.6); obraz('zabka', [(SW - .27, L0 / 2 + 2.6, 2.82), (SW - .27, L0 / 2 - 1.6, 2.82), (SW - .27, L0 / 2 - 1.6, 3.8), (SW - .27, L0 / 2 + 2.6, 3.8)], (-1, 0, 0)); [light((SW - 1.1, y, 2.7), (.2, 0, -1), 1.4, .2, (.9, 1, .85), 420) for y in (2.5, 6, 9.5)]
stanowiska(-268, -98, 0, 0); reszta(100, 170)
[zaparkuj(x, y, a) for x, y, a in ((-265, -90, pi / 2), (-265, -78, pi / 2), (-265, -44, pi / 2), (-300, -205, 0), (-251.5, -40, pi / 2), (-251.5, -20, pi / 2), (-229, -88, pi / 2))]
for k, x, y, a in ((0, -238, -60.6, pi / 2), (1, -238.6, -72, 0), (2, -300, -335, 0), (3, -276, -362, 0)): znak(x, y, a, [(f'ul{k}', 1.05, .22)], 2.6)
# ================= dane dla gry =================
WODA = Polygon(); OBSZ = LAD.intersection(TER); NAWY = [(CHOD, 2), (JEZ, 1), (PARK, 2)]; KOR_ = PODJ = Polygon(); CZYSTE = unary_union([l.buffer(2.6) for k, n, l in GLOW])
SO = list(np.linspace(8, TRASA.length - 8, 20)); SZER = lambda s: 16; MAPA = [XG[0], YG[0], XG[1], YG[1]]; META = dict(miejsce=['Netto', [-272, -257.5, round(math.radians(270), 3)]])
NAPISY = [('Kościuszki', -186, -62, 0, 10), ('Pułtuska', -247, -150, 88, 11), ('Netto', -330, -262, 0, 10), ('Zakroczymska', -372, -346, 0, 9)]
