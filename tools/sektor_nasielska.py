# Nasielska od osiedla za „U Włada” do Słonecznej Polany: domy, wiadukt nad obwodnicą DK61 z nasypami, droga serwisowa i Błękitna. Nakładka między sektorem wlad i polana.
XG, YG = (-1420, -700), (130, 570)
SP5 = Point(-1256, 349); TRASA = LineString([(-684, 168), (-748, 189), (-851, 222), (-1038, 281), (-1223, 339), (-1302, 364), (-1386, 391), (-1435, 406)])
for r_ in D['dro']:      # obwodnica ma własny przekrój; kolej jest dopiero w planach
    if r_['k'] == 'primary': r_['k'] = 'ekspres'
D['dro'] = [r_ for r_ in D['dro'] if r_['k'] != 'unknown' and not (r_['k'] in ('footway', 'path') and LineString(r_['p']).distance(LineString([(-1300, 364), (-1040, 282)])) < 14)]
DKL = LineString([(-1470, 10), (-1412, 86), (-1370, 137), (-1350, 165), (-1329, 192), (-1298, 241), (-1276, 281), (-1261, 313), (-1252, 334), (-1243, 357), (-1229, 399), (-1222, 426), (-1212, 480), (-1200, 545), (-1190, 600), (-1180, 660)]); DKZ = LineString([(-1490, 14), (-1429, 86), (-1386, 141), (-1342, 197), (-1307, 250), (-1295, 272), (-1272, 321), (-1258, 356), (-1250, 378), (-1235, 423), (-1226, 459), (-1221, 488), (-1210, 553), (-1202, 600), (-1192, 660)])
NAS = LineString([(-1435, 406), (-1386, 391), (-1302, 364), (-1223, 339), (-1038, 281), (-1000, 269)]); PRZ = (158.0, 222.0)      # przęsło: od, do (metry osi NAS)
SRO = 189.5; ZD = 30.35; ZMO = ZD + 6.7      # poziom obwodnicy pod wiaduktem i jezdni na wiadukcie
def _wzd(l, X, Y): return shapely.line_locate_point(l, shapely.points(X, Y))
def _niw(X, Y):      # niweleta Nasielskiej: łagodny łuk nad obwodnicą
    t = _wzd(NAS, X, Y); d = np.abs(t - SRO); q_ = NAS.interpolate(0), NAS.interpolate(NAS.length); zt = np.interp(t, [20, 408], [31.3, 31.6]); k = np.clip((d - 22) / np.where(t < SRO, 145, 172), 0, 1); return zt + (ZMO - zt) * (1 - gladko(k))
def _pas(a, b, w): return shapely.ops.substring(NAS, a, b).buffer(w, cap_style='flat')
BOK = [LineString([(-1302, 364), (-1295, 382), (-1286, 402), (-1281, 410), (-1274, 418), (-1259, 436)]), LineString([(-1302, 364), (-1304, 360), (-1316, 345), (-1363, 286)])]
def _zjazd(l): return lambda X, Y: (lambda t, za: za + (ZMO - .75 - za) * (1 - gladko(np.clip((t - 6) / (l.length - 10), 0, 1))))(_wzd(l, X, Y), dem(X, Y))
_dk = lambda X, Y: ZD + np.clip((Y - 349) * .0085, -2.2, 2.0) + 0 * X
PLASKO += [(DKL.buffer(6.5).union(DKZ.buffer(6.5)), _dk, 16)] + [(l.buffer(4.6), _zjazd(l), 9) for l in BOK] + [(_pas(20, PRZ[0], 6.6), _niw, 12.5), (_pas(PRZ[1], 408, 6.6), _niw, 12.5)]
PLASKO += [(LineString([(-1060, 278), (-1219, 321), (-1229, 323), (-1237, 321), (-1242, 318), (-1247, 312), (-1248, 309), (-1258, 287)]).buffer(2.9), lambda X, Y: np.minimum(dem(X, Y), 31.2), 6.2)]      # droga serwisowa u stóp nasypu
BEZP = list(PLASKO); PLASKO += [(_pas(PRZ[0] - 1, PRZ[1] + 1, 6.9), _niw, 1.2)]      # przęsło liczy się tylko dla kół motoru; grunt pod nim zostaje nisko
SZWY = lambda X, Y, z, w: z + .035
def ZNAKI():
    exec((TU / 'sklepy_wspolne.py').read_text().split('# ==== CZESC 2')[0], globals()); znaki_ulic(['ul. Nasielska', 'ul. R. Traugutta', 'ul. Błękitna', 'ul. Modlińska'], [])
    im, d = _im(420, 200, (24, 74, 160)); d.rounded_rectangle([5, 5, 414, 194], 12, outline=(245, 245, 245), width=5); d.rounded_rectangle([24, 22, 110, 68], 8, fill=(200, 30, 30), outline=(245, 245, 245), width=3); d.text((40, 26), '61', font=_f(34), fill=(245, 245, 245)); d.text((132, 24), 'Pułtusk', font=_f(38), fill=(245, 245, 245)); d.text((132, 78), 'Łomża', font=_f(38), fill=(245, 245, 245)); d.text((24, 136), 'Legionowo', font=_f(38), fill=(245, 245, 245)); _wstaw('dk61', im)
# ==== SCENA
_pel = GZL; _P0 = PLASKO; PLASKO = BEZP; GZL = _wys(_X.ravel(), _Y.ravel()).reshape(_X.shape).tolist(); PLASKO = _P0      # wszystko rysowane stoi na gruncie bez przęsła
exec((TU / 'sklepy_wspolne.py').read_text().split('# ==== CZESC 2')[1]); los = random.Random(91)
_most = _pas(PRZ[0], PRZ[1], 7.2); DKJ = unary_union([DKL.buffer(5.4), DKZ.buffer(5.4)]).intersection(TER.buffer(4)); DKP = unary_union([DKL, DKZ]).buffer(9.5)
_u = ukladaj; _omij = _most.union(DKP)
def ukladaj(pol, mat, *a, **k):      # pas obwodnicy i miejsce pod przęsłem robię sam
    if pol.is_empty: return
    p = pol.difference(_most) if mat in ('asphalt', 'paving') else pol.difference(DKJ); return _u(p.difference(DKP) if mat in ('asphalt', 'paving') else p, mat, *a, **k)
_pa = pasek; pasek = lambda os, t0, t1, *a, **k: None if _most.contains(Point(os.pt((t0 + t1) / 2)[:2])) else _pa(os, t0, t1, *a, **k)
ulice(); print('teren', len(Q), flush=True)
# --- obwodnica: dwie jezdnie, pas zieleni, malowanie, bariery i siatka
_u(DKJ, 'asphalt', (1.18, 1.18, 1.22), 8, .6, .02)
for l_, wn in ((DKL, 1), (DKZ, -1)):
    O_ = Os(list(shapely.intersection(l_, sbox(-1700, 100, -900, 600)).segmentize(8).coords)); L_ = O_.L
    for t in np.arange(1, L_ - 9, 1.0):
        if not TER.contains(Point(O_.pt(t)[:2])): continue
        if t % 12 < 4: _pa(O_, t, t + 1, -.07, .07, dz=.035, k=2)
        for o in (-3.6, 3.6): _pa(O_, t, t + 1, o - .1, o + .1, dz=.035, k=2)
    for s in (-1, 1):      # stalowa bariera na słupkach
        for t in np.arange(2, L_ - 6, 4.0):
            p0, p1 = O_.pt(t, s * 6.1), O_.pt(t + 4, s * 6.1)
            if not (TER.contains(Point(p0[:2])) and TER.contains(Point(p1[:2]))): continue
            n_ = np.array((p1[1] - p0[1], p0[0] - p1[0])); n_ = n_ / np.linalg.norm(n_) * s; prf = [(0, .45), (.05, .51), (.05, .57), (0, .61), (.05, .66), (.05, .72), (0, .78)]
            for (d0, h0), (d1, h1) in zip(prf, prf[1:]): q('metal', [(p0[0] + n_[0] * d0, p0[1] + n_[1] * d0, p0[2] + h0), (p1[0] + n_[0] * d0, p1[1] + n_[1] * d0, p1[2] + h0), (p1[0] + n_[0] * d1, p1[1] + n_[1] * d1, p1[2] + h1), (p0[0] + n_[0] * d1, p0[1] + n_[1] * d1, p0[2] + h1)], (n_[0] * -1, n_[1] * -1, .1), (.72, .74, .75), dens=.25)
            tube('metal', [(p0[0] + n_[0] * .08, p0[1] + n_[1] * .08, p0[2] - .2), (p0[0] + n_[0] * .08, p0[1] + n_[1] * .08, p0[2] + .74)], .04, (.6, .62, .63), 5, .2)
for l_, s in ((DKL, -1), (DKZ, 1)):      # siatka wzdłuż pasa drogowego, z przerwą na wiadukt
    O_ = Os(list(l_.simplify(.3).coords))
    for t in np.arange(0, O_.L - 12, 12.0):
        a_, b_ = O_.pt(t, s * 13)[:2], O_.pt(t + 12, s * 13)[:2]
        if TER.buffer(-1).contains(LineString([a_, b_])) and LineString([a_, b_]).distance(NAS) > 15 and not JEZ.buffer(1).intersects(LineString([a_, b_])): siatka(a_, b_, 1.9, (.50, .53, .54), 3.0)
_u(_most.difference(DKJ), 'paving', (.80, .79, .77), 3, .5, .03, .05)      # umocnienie z płyt pod przęsłem
# --- wiadukt: płyta na trzech rzędach słupów, gzymsy, balustrady, przyczółki, malowanie jak na reszcie ulicy
ON = Os(list(NAS.coords)); zn = lambda t: float(_niw(np.array([NAS.interpolate(t).x]), np.array([NAS.interpolate(t).y]))[0]) + .035; BETW = (1.02, 1.0, .96)
def PM(t, o, h=0): x, y, _ = ON.pt(t, o); return x, y, zn(t) + h
def plaster_(p, n, c=BETW, d=.45, m='plaster'): q(m, p, n, c, dens=d)
for t in np.arange(PRZ[0], PRZ[1] - .1, 4.0):
    u = min(PRZ[1], t + 4)
    for o0, o1, m, c, h in ((-3.75, 3.75, 'asphalt', ASF_(), 0), (-6.6, -3.75, 'paving', (1.02, 1.0, .97), .14), (3.75, 6.6, 'paving', (1.02, 1.0, .97), .14)): plaster_([PM(t, o0, h), PM(t, o1, h), PM(u, o1, h), PM(u, o0, h)][::-1], (0, 0, 1), c, .9, m)
    for s in (-1, 1):
        plaster_([PM(t, s * 3.75, 0), PM(u, s * 3.75, 0), PM(u, s * 3.75, .14), PM(t, s * 3.75, .14)], (sin(ON.kat(t)) * s, -cos(ON.kat(t)) * s, 0), (.9, .9, .88)); nz = (-sin(ON.kat(t)) * s, cos(ON.kat(t)) * s, 0)
        plaster_([PM(t, s * 6.9, -.55), PM(u, s * 6.9, -.55), PM(u, s * 6.9, .30), PM(t, s * 6.9, .30)], nz); plaster_([PM(t, s * 6.6, .30), PM(u, s * 6.6, .30), PM(u, s * 6.9, .30), PM(t, s * 6.9, .30)], (0, 0, 1)); plaster_([PM(t, s * 6.6, .14), PM(u, s * 6.6, .14), PM(u, s * 6.6, .30), PM(t, s * 6.6, .30)], tuple(-v for v in nz))
        plaster_([PM(t, s * 5.2, -1.25), PM(u, s * 5.2, -1.25), PM(u, s * 6.9, -.55), PM(t, s * 6.9, -.55)], (nz[0] * .4, nz[1] * .4, -1), (.86, .85, .82))
    plaster_([PM(t, -5.2, -1.25), PM(t, 5.2, -1.25), PM(u, 5.2, -1.25), PM(u, -5.2, -1.25)], (0, 0, -1), (.8, .79, .77))
for t in np.arange(PRZ[0] - 14, PRZ[1] + 14, 2.0):      # balustrady: słupek co 2 m, pochwyt i szczeble; na dojazdach też
    for s in (-1, 1):
        o = s * 6.75; d_ = 0 if PRZ[0] <= t < PRZ[1] else 0; a_, b_ = PM(t, o, .28), PM(t + 2, o, .28); tube('metal', [a_, (a_[0], a_[1], a_[2] + 1.12)], .032, (.30, .42, .50), 6, .3)
        for h_, r_ in ((1.12, .034), (.16, .02)): tube('metal', [(*a_[:2], a_[2] + h_), (*b_[:2], b_[2] + h_)], r_, (.30, .42, .50), 6, .25)
        for k in range(1, 14): f_ = k / 14; x_, y_, z_ = (a_[i] + (b_[i] - a_[i]) * f_ for i in range(3)); v_ = .008; tx_, ty_ = cos(ON.kat(t)) * v_, sin(ON.kat(t)) * v_; [q('metal', [(x_ - tx_, y_ - ty_, z_ + .16), (x_ + tx_, y_ + ty_, z_ + .16), (x_ + tx_, y_ + ty_, z_ + 1.1), (x_ - tx_, y_ - ty_, z_ + 1.1)], (ty_ * w_, -tx_ * w_, 0), (.30, .42, .50), dens=.15) for w_ in (-1, 1)]
for t in (PRZ[0] + 1.0, PRZ[1] - 1.0):      # przyczółki
    x, y, _ = ON.pt(t); s = 1 if t < SRO else -1
    with ramka(x, y, zn(t), ON.kat(t)): box('plaster', -.9, .9, -6.4, 6.4, -7.4, -1.24, (.94, .92, .88), dens=.4); [box('plaster', -s * 6 if s > 0 else 0, 0 if s > 0 else -s * 6, w_ * 6.5 - .2, w_ * 6.5 + .2, -5.5, .1, (.94, .92, .88), dens=.4) for w_ in (-1, 1)]
for t in (SRO, SRO - 17.5, SRO + 17.5):      # słupy między jezdniami i przy skarpach
    x, y, _ = ON.pt(t)
    if DKJ.buffer(.9).contains(Point(x, y)): continue
    for o in (-3.6, 0, 3.6): px, py, _ = ON.pt(t, o); tube('plaster', [(px, py, G(px, py) - .5), (px, py, zn(t) - 1.7)], .48, BETW, 16, .6)
    with ramka(x, y, zn(t), ON.kat(t)): box('plaster', -.6, .6, -5.0, 5.0, -1.95, -1.24, BETW, dens=.5)
for t in np.arange(PRZ[0], PRZ[1] - 1, 1.0):
    for o, w in ((0, .06), (-3.42, .06), (3.42, .06)):
        if o == 0 and t % 6 >= 2: continue
        q('paving', [PM(t, o + w, .012), PM(t, o - w, .012), PM(t + 1, o - w, .012), PM(t + 1, o + w, .012)], (0, 0, 1), (1.9, 1.9, 1.85), uv=[(.30, .30), (.33, .30), (.33, .31), (.30, .31)], dens=.5)
for t, s in ((PRZ[0] + 4, 1), (SRO, -1), (PRZ[1] - 4, 1)):      # latarnie na gzymsie
    x, y, z_ = PM(t, s * 6.3, .14)
    with ramka(x, y, z_, ON.kat(t) + (-pi / 2 if s > 0 else pi / 2)): tube('metal', [(0, 0, 0), (0, 0, 7.4), (.12, 0, 7.8), (.42, 0, 8.05), (1.4, 0, 8.15)], [.08, .05, .04, .035, .03], (.62, .64, .65), 8, .3); box('metal', 1.3, 1.95, -.13, .13, 8.08, 8.19, (.42, .44, .45), dens=.4); q('glow', [(1.4, -.1, 8.07), (1.9, -.1, 8.07), (1.9, .1, 8.07), (1.4, .1, 8.07)], (0, 0, -1), (1, .74, .46, 1.5), dens=0); light((1.65, 0, 8.0), None, .18, .18, (1, .74, .46), 5200)
for t in (181.5, 197.5): x, y, _ = ON.pt(t); light((x, y, ZMO - 1.6), (0, 0, -1), .8, .3, (1, .9, .75), 260)
print('wiadukt', len(Q), flush=True)
HD = HD.union(DKP.intersection(TER)); _sw = CHOD; reszta(120, 300)
for t in np.arange(40, 400, 6.0):      # niskie krzewy i trawy na nasypach
    if PRZ[0] - 8 < t < PRZ[1] + 8: continue
    for s in (-1, 1):
        o = s * los.uniform(9.5, 15); x, y, z = ON.pt(t + los.uniform(-2, 2), o)
        if G(x, y) > float(dem([x], [y])[0]) + .8 and not JEZ.buffer(1).contains(Point(x, y)): krzak(x, y, los.uniform(.5, 1.1), los.uniform(.6, 1.4), [(.10, .13, .05), (.12, .12, .05), (.08, .11, .04)], 14)
for k, x, y, a in ((0, -1032, 287, 0), (1, -1034, 285, pi / 2), (2, -1246, 499, pi), (0, -1308, 372, 0), (3, -1310, 358, pi / 2)): znak(x, y, a, [(f'ul{k}', 1.05, .22)], 2.6)
znak(-1030, 270.5, .3, [('dk61', 1.7, .8)], 2.2)
GZL = _pel
# ================= dane dla gry =================
WODA = Polygon(); OBSZ = LAD.intersection(TER).difference(DKP.difference(_most.buffer(.1))); NAWY = [(CHOD, 2), (JEZ, 1), (PARK, 2), (_most, 2), (NAS.buffer(3.75), 1)]; KOR_ = PODJ = Polygon(); CZYSTE = unary_union([l.buffer(2.6) for k, n, l in GLOW])
SO = list(np.linspace(8, TRASA.length - 8, 22)); SZER = lambda s: 16; MAPA = [XG[0], YG[0], XG[1], YG[1]]; META = dict(miejsce=['Wiadukt', [-1180, 325.5, round(math.radians(287), 3)]])
NAPISY = [('Nasielska', -930, 262, -17, 12), ('Wiadukt', -1262, 375, 0, 10), ('Błękitna', -1330, 548, -17, 9), ('Traugutta', -985, 395, 68, 9)]
