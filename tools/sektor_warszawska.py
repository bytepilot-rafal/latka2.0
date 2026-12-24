# Południe Serocka: Warszawska od świateł do Rzemieślniczej, Biedronka z Rossmannem i Mrówką, 3 Maja, cmentarz św. Anny (z zewnątrz), pola i Dino. Nakładka: poza obszarem miasta.
XG, YG = (-870, -270), (-1000, -400)
SP5 = Point(-525, -665); TRASA = LineString([(-304, -399), (-345, -462), (-392, -537), (-436, -607), (-474, -667), (-520, -738), (-565, -798), (-610, -868), (-655, -943), (-688, -992)])
SZWY = lambda X, Y, z, w: z + .035
_pz = lambda P_: float(np.mean(dem(*np.array(P_).T))) + .1
def ZNAKI():
    exec((TU / 'sklepy_wspolne.py').read_text().split('# ==== CZESC 2')[0], globals()); znaki_ulic(['ul. Warszawska', 'ul. 3 Maja', 'ul. Szczygielskiego', 'ul. Wyzwolenia'], [('biedronka', 640, 200, (252, 252, 250), .9), ('dino', 640, 200, (252, 250, 244)), ('Rossmann', 520, 120, (196, 16, 28)), ('Mrówka', 460, 120, (240, 200, 20), .7, 'Mrówka', (30, 30, 30)), ('Serwis', 460, 100, (44, 60, 84)), ('Magazyn', 460, 100, (70, 74, 78)), ('Meble', 460, 100, (92, 60, 40))])
# ==== SCENA
exec((TU / 'sklepy_wspolne.py').read_text().split('# ==== CZESC 2')[1]); los = random.Random(82)
BIE, MRO, ROS, DIN = 129, 125, 126, 185; bB, bD = BUD[NR[BIE]], BUD[NR[DIN]]
PKB = unary_union([Polygon(q_['p']).buffer(0) for q_ in D['inne'] if q_['k'] == 'parking' and len(q_['p']) > 3] + [Polygon([(-546, -697), (-536, -652), (-512, -655), (-494, -662), (-499, -693), (-512, -700)])])
PKD = Polygon([(-715, -930), (-668, -905), (-655, -858), (-694, -872), (-712, -884)]); ulice([PKB, PKD]); print('teren', len(Q), flush=True)
pawilon(bB, -.3, 'biedronka', 5.4, 'biedronka', 5.6, 1.7); pawilon(BUD[NR[MRO]], -1.8, 'Mrówka', 5.0, 'inne', 4.6, 1.15); pawilon(BUD[NR[ROS]], -.3, 'Rossmann', 4.8, 'inne', 5.4, 1.2); pawilon(bD, -.45, 'dino', 5.2, 'dino', 4.8, 1.5, True, True); DOMY_ZR |= {BIE, MRO, ROS, DIN}
for i, n, f in ((6, 'Magazyn', 0), (123, 'Meble', -1.8), (124, 'Serwis', -1.5), (16, 'Magazyn', 0), (17, 'Serwis', 0)):
    if i in NR and i not in DOMY_ZR: pawilon(BUD[NR[i]], f, n, 5.4, 'inne', 4.4, .95); DOMY_ZR.add(i)
stanowiska(-508, -692, 1.86, 10, auta=.55); stanowiska(-541.5, -690, -1.28 + pi / 2 + pi, 0); stanowiska(-499.5, -689, 1.86 + pi / 2 - .3, 0); stanowiska(-538, -661.5, -1.28, 9, auta=.5); wozki(-535.5, -672, -1.28 + pi / 2 + pi / 2, (.9, .1, .06)); pylon(-489, -684, -.55, 'biedronka', 3.0, 1.1, 7)
stanowiska(-712, -917, 1.12, 0); stanowiska(-703, -881, -1.25, 11, auta=.4); stanowiska(-697, -917, .32 + .15, 8, auta=.4); wozki(-713, -900, 1.12, (.8, .1, .07)); pylon(-640, -862, -.6, 'dino', 3.0, 1.1, 7)
for x, y, a in ((-524, -676, 1.2), (-505, -672, 1.86), (-700, -897, 0), (-678, -880, pi)): lampa(x, y, a, 8.5, (1, .95, .86), 5000, 1.2)
reszta(110, 260); n = 0
# cmentarz św. Anny: tylko mur i drzewa widziane z ulicy
CM = unary_union([Polygon(t['p']).buffer(0) for t in D['ter'] if t['k'] == 'cemetery']).intersection(TER.buffer(-1)).difference(unary_union([JEZ, CHOD, HD]).buffer(1))
for P_ in getattr(CM, 'geoms', [CM]):
    if P_.geom_type != 'Polygon' or P_.area < 300: continue
    c = list(P_.simplify(1.2).exterior.coords)
    for a, b in zip(c, c[1:]):
        k = max(1, round(math.dist(a, b) / 6)); f = lambda t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t); [murek(f(i / k), f((i + 1) / k), 1.7, (.98, .90, .78)) for i in range(k)]
    for _ in range(int(P_.area / 170)):
        x, y = los.uniform(P_.bounds[0], P_.bounds[2]), los.uniform(P_.bounds[1], P_.bounds[3])
        if P_.buffer(-3).contains(Point(x, y)): drzewo(x, y, g1(x, y), los.uniform(9, 14), 18) if n % 3 else swierk(x, y, g1(x, y), los.uniform(8, 13)); n += 1
for k, x, y, a in ((0, -430, -606, 0), (2, -431, -611, pi / 2), (1, -480, -658, 0), (0, -485, -675, pi / 2)): znak(x, y, a, [(f'ul{k}', 1.05, .22)], 2.6)
print('cmentarz', n, len(Q), flush=True)
# ================= dane dla gry =================
WODA = Polygon(); OBSZ = LAD.intersection(TER).difference(CM.buffer(.2)); NAWY = [(CHOD, 2), (JEZ, 1), (PARK, 2)]; KOR_ = PODJ = Polygon(); CZYSTE = unary_union([l.buffer(2.6) for k, n, l in GLOW])
SO = list(np.linspace(8, TRASA.length - 8, 22)); SZER = lambda s: 16; MAPA = [XG[0], YG[0], XG[1], YG[1]]; META = dict(miejsce=['Biedronka', [-489, -677, round(math.radians(290), 3)]])
NAPISY = [('Warszawska', -590, -850, 57, 12), ('Biedronka', -560, -655, 0, 10), ('Dino', -735, -905, 0, 10), ('3 Maja', -590, -520, 40, 9)]
