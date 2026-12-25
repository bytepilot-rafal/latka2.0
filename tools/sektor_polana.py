# Słoneczna Polana: osiedle parterowych domów w lesie sosnowym za obwodnicą. Słoneczna Polana, Bajkowa, Grzybowa, Współczesna i Nasielska od wiaduktu po las; piaszczyste drogi, ogrodzenia, ogrody. Obrysy z mapy, styl z Bajkowej.
XG, YG = (-2150, -1420), (330, 900)
SP5 = Point(-1590, 636); TRASA = LineString([(-1410, 398), (-1435, 406), (-1526, 435), (-1627, 464), (-1611, 512), (-1596, 568), (-1584, 608), (-1576, 633), (-1640, 653), (-1765, 696), (-1806, 718), (-1852, 733), (-2007, 785), (-2071, 802)])
SZWY = lambda X, Y, z, w: z + .035
_wsp = [(-2117, 617), (-2099, 697), (-2074, 802), (-2058, 842), (-2021, 975)]; GRUNT = {'Bajkowa', 'Słoneczna Polana', 'Błękitna'}
D['dro'] = [r_ for r_ in D['dro'] if r_['k'] != 'unknown' and not (r_['n'] is None and r_['k'] == 'track' and r_['p'][0][1] < 500)]
for r_ in D['dro']:
    if r_['n'] in GRUNT or r_['n'] is None and r_['k'] == 'service' and r_['p'][0][1] > 500: r_['k'] = 'gruntowa'
DROGI_G = [(LineString(r_['p']), 2.7 if r_['n'] in GRUNT else 2.2) for r_ in D['dro'] if r_['k'] == 'gruntowa'] + [(LineString(_wsp), 2.3)]; LESNE = [LineString(r_['p']) for r_ in D['dro'] if r_['k'] == 'track' or r_['n'] == 'Jagody']
def ZNAKI():
    exec((TU / 'sklepy_wspolne.py').read_text().split('# ==== CZESC 2')[0], globals()); znaki_ulic(['ul. Bajkowa', 'ul. Słoneczna Polana', 'ul. Grzybowa', 'ul. Współczesna', 'ul. Błękitna', 'ul. Nasielska', 'ul. Podleśna'], [])
    im, d = _im(620, 200, (58, 36, 22)); d.rounded_rectangle([8, 8, 611, 191], 18, outline=(214, 186, 130), width=6); _txt(d, 620, 34, 'Słoneczna Polana', 62, (244, 226, 180)); _txt(d, 620, 124, 'Serock', 36, (214, 186, 130)); _wstaw('polana', im)
    im, d = _im(120, 150, (236, 200, 30)); d.polygon([(60, 18), (104, 100), (16, 100)], outline=(20, 20, 20), width=5); d.line([(64, 40), (52, 66), (66, 66), (56, 90)], fill=(20, 20, 20), width=5); _txt(d, 120, 112, 'NIE DOTYKAĆ', 15, (20, 20, 20)); _wstaw('prad', im)
    im, d = _im(120, 120, (240, 240, 240)); _txt(d, 120, 24, 'WC', 56, (20, 50, 120)); _wstaw('wc', im)
    for n in range(1, 10): im, d = _im(110, 80, (24, 62, 132)); d.rectangle([3, 3, 106, 76], outline=(240, 240, 240), width=2); _txt(d, 110, 12, str(n), 46); _wstaw(f'nr{n}', im)
# ==== SCENA
exec((TU / 'sklepy_wspolne.py').read_text().split('# ==== CZESC 2')[1]); exec((TU / 'domy_parterowe.py').read_text()); los = random.Random(57); wez('sektor_odwiert.py', 'GRF')
CZARNE, ANTR, MATA_S, MATA_C = (.022, .023, .026), (.060, .064, .072), (.36, .33, .28), (.10, .105, .115); GRAT, CZEDA, POMD, BRDA = (.36, 1.14, 2.0), (1.05, .58, .48), (1.45, 1.0, .80), (.80, .95, .95); KOSTKA = (.70, .70, .73)
obr = lambda x, y, *r: Polygon([(x + u * .9563 - v * .2924 * -1, y + u * -.2924 + v * .9563) for u, v in r])      # obrys w osi Bajkowej: u na wschód wzdłuż ulicy, v na północ
DOD = dict(A=obr(-2056, 781, (-8, -4), (8, -4), (8, 5), (2, 5), (2, 7), (-3, 7), (-3, 5), (-8, 5)), B=obr(-2028, 765, (-5, -9), (5, -9), (5, 3), (8, 3), (8, 9), (-3, 9), (-3, 3), (-5, 3)), C=obr(-2000, 757, (-4.5, -10), (4.5, -10), (4.5, 10), (-1.5, 10), (-1.5, 3), (-4.5, 3)), D=obr(-1992, 795, (-9, -5), (9, -5), (9, 5), (0, 5), (0, 7), (-6, 7), (-6, 5), (-9, 5)), E=obr(-1938, 777, (-8, -7), (-1, -7), (-1, -4), (8, -4), (8, 6), (-8, 6)), F=obr(-1950, 742, (-9, -7), (9, -7), (9, 3), (3, 3), (3, 8), (-4, 8), (-4, 3), (-9, 3)), G=obr(-1922, 735, (-8, -6), (8, -6), (8, 4), (0, 4), (0, 7), (-6, 7), (-6, 4), (-8, 4)))
BU = {b_['i']: Polygon(b_['p']).buffer(0) for b_ in D['bud']}; POMIJ = {7, 15, 24, 35, 36, 37, 38, 40, 31, 32, 45, 46, 43}; BUD = [BUD[NR[i]] for i in BU if i not in POMIJ] + list(DOD.values()); NR = {i: k for k, i in enumerate([i for i in BU if i not in POMIJ] + list(DOD))}; HD = unary_union([b.buffer(.1) for b in BUD])
_tr, TR_ = trawa, []; trawa = TR_.append; ulice(); trawa = _tr      # trawę kładę dopiero, gdy wiadomo, gdzie są drogi i podjazdy
from shapely.ops import linemerge
_lm = lambda n: (lambda l: l if l.geom_type == 'LineString' else max(l.geoms, key=lambda t: t.length))(linemerge([LineString(r_['p']) for r_ in D['dro'] if r_['n'] == n])); zE = lambda l: l if l.coords[0][0] > l.coords[-1][0] else LineString(list(l.coords)[::-1]); zS = lambda l: l if l.coords[0][1] < l.coords[-1][1] else LineString(list(l.coords)[::-1])
BAJ = Os(list(zE(_lm('Bajkowa')).simplify(.4).coords)); SLP = Os(list(zS(_lm('Słoneczna Polana')).simplify(.4).coords)); WEW = Os([(-1596, 568), (-1755, 620)]); BLE = Os(list(zE(_lm('Błękitna')).simplify(.4).coords)); print('osie', round(BAJ.L), round(SLP.L), BAJ.l.coords[0], SLP.l.coords[0])
# ================= działki: dom, ulica, strona (1 = po lewej osi), głębokość, dach, barwa dachu, ściany, stolarka, garaż, ogrodzenie frontu, przegrody
LINIA = 4.7
def rzad(os, s, gl, lista, linia=LINIA, maxsz=17, brzegi=None):
    t = {i: os.l.project(BUD[NR[i]].centroid) for i, *_ in lista}; U = sorted(lista, key=lambda k: t[k[0]]); o = []
    for j, k in enumerate(U):
        t0 = (t[U[j - 1][0]] + t[k[0]]) / 2 if j and t[k[0]] - t[U[j - 1][0]] < 2 * maxsz else t[k[0]] - (brzegi[0] if brzegi and j == 0 else 13); t1 = (t[U[j + 1][0]] + t[k[0]]) / 2 if j < len(U) - 1 and t[U[j + 1][0]] - t[k[0]] < 2 * maxsz else t[k[0]] + (brzegi[1] if brzegi and j == len(U) - 1 else 13); o.append(dict(id=k[0], os=os, s=s, t0=max(.5, t0), t1=min(os.L - .3, t1), gl=gl, li=linia, st=k[1:], wsp=j > 0 and t[k[0]] - t[U[j - 1][0]] < 2 * maxsz))
    return o
DZ = []; r = 'rabek'; h = 'koperta'
DZ += rzad(BAJ, -1, 42, [(39, r, GRAF, BIALY, BRAZ, 1, 'pret', MATA_S), (23, r, GRAF, BIALY, GRAF, 1, 'lamele', MATA_C), (22, h, GRAT, BIALY, GRAF, 1, 'pret', MATA_C), (5, h, GRAT, BIALY, GRAF, 1, 'panel', None), (6, r, GRAF, BIALY, BRAZ, 1, 'lamele', MATA_C), (8, r, (.12, .125, .135), BIALY, GRAF, 1, 'panel', None), (12, h, GRAT, (1.25, 1.2, 1.1), BRAZ, 1, 'pret', None)], brzegi=(14.8, 14))
DZ += rzad(BAJ, 1, 35.5, [(34, r, GRAF, BIALY, BRAZ, 1, 'pret', MATA_C), (25, h, GRAT, BIALY, GRAF, 1, 'pret', MATA_C), (20, r, GRAF, BIALY, GRAF, 1, 'lamele', MATA_C), (21, h, GRAT, BIALY, BRAZ, 1, 'pret', None), (18, r, GRAF, BIALY, BRAZ, 1, 'panel', MATA_C), (17, h, GRAT, BIALY, GRAF, 1, 'lamele', None)], brzegi=(15, 13))
DZ += rzad(WEW, -1, 28, [(26, r, GRAF, BIALY, BRAZ, 1, 'panel', MATA_C), (27, r, GRAF, BIALY, GRAF, 1, 'lamele', MATA_C), (19, h, GRAT, BIALY, BRAZ, 1, 'pret', None), (16, r, GRAF, BIALY, GRAF, 1, 'panel', MATA_C)], 4.0, 24, (15, 18))
DZ += rzad(BAJ, -1, 36, [(10, h, BRDA, (1.22, 1.12, .95), BRAZ, 1, 'panel', None), (11, h, GRAT, BIALY, GRAF, 1, 'lamele', None), (3, r, GRAF, BIALY, GRAF, 1, 'panel', MATA_C), (2, h, GRAT, BIALY, BRAZ, 1, 'pret', None), ('E', r, GRAF, BIALY, GRAF, 1, 'panel', None), ('D', h, GRAT, (1.2, 1.18, 1.1), BRAZ, 2, 'panel', None)])
DZ += rzad(BAJ, 1, 36, [(0, h, GRAT, BIALY, GRAF, 1, 'panel', None), (1, h, POMD, (1.28, 1.18, .95), BRAZ, 1, 'pret', None), ('G', h, CZEDA, (1.28, 1.2, 1.0), BRAZ, 1, 'pret', None), ('F', h, (.52, 1.25, 2.0), BIALY, GRAF, 1, 'panel', None), ('C', r, GRAF, BIALY, GRAF, 1, 'panel', None), ('B', r, GRAF, BIALY, BRAZ, 1, 'panel', None), ('A', h, GRAT, BIALY, GRAF, 1, 'siatka', None)])
DZ += rzad(SLP, 1, 40, [(29, r, GRAF, BIALY, BRAZ, 2, 'pret', MATA_C)], 4.6, 17, (13.5, 14.5)); DZ += rzad(SLP, 1, 38, [(42, r, GRAF, BIALY, GRAF, 1, 'panel', None), (41, h, GRAT, BIALY, BRAZ, 1, 'panel', None)], 4.8, 20, (15, 15))
for d in DZ: o_ = d['os']; f = lambda t, o: o_.pt(min(max(t, .2), o_.L - .2), d['s'] * o)[:2]; n = max(2, int((d['t1'] - d['t0']) / 6)); d['P'] = Polygon([f(d['t0'] + (d['t1'] - d['t0']) * i / n, d['li']) for i in range(n + 1)] + [f(d['t1'] - (d['t1'] - d['t0']) * i / n, d['gl'] + d['li']) for i in range(n + 1)]).buffer(0)
_rog = unary_union([SLP.l.buffer(LINIA), *[l.buffer(3.9) for l, w in DROGI_G]]); zaj = Polygon()
for d in DZ: P_ = d['P'].difference(_rog).difference(zaj); P_ = max(getattr(P_, 'geoms', [P_]), key=lambda p: p.area); d['P'] = P_.simplify(.25); zaj = zaj.union(d['P'].buffer(.02))
POLA = unary_union([d['P'] for d in DZ])
# ================= nawierzchnie: piaszczyste drogi z koleinami, podjazdy, trawniki
SZG = unary_union([nier(l.buffer(w).intersection(TER.buffer(6)), .35, 1.0) if l.buffer(w).intersection(TER.buffer(6)).geom_type == 'Polygon' else l.buffer(w) for l, w in DROGI_G] + [SLP.l.interpolate(SLP.l.project(Point(-1576, 633))).buffer(5.6), Point(-1584, 607).buffer(4.5), Point(-1597, 568).buffer(4.2), Point(-2074, 802).buffer(4.6), Point(-1757, 621).buffer(6)]).difference(JEZ.buffer(-.4)).difference(HD); KOLG = unary_union([l.parallel_offset(o, 'left').buffer(.34) for l, w in DROGI_G for o in (-1.35, -.1, 1.25)]).intersection(SZG)
LES_ = unary_union([nier(l.intersection(TER.buffer(4)).buffer(1.3), .3, 1.1) for l in LESNE if l.intersection(TER.buffer(4)).geom_type == 'LineString' and l.intersection(TER).length > 5]).difference(unary_union([SZG, JEZ])); JAS, UBI = (.80, .73, .62), (.70, .64, .55)
DOMY = {}; HOUSE = []
for d in DZ:      # domy
    b = BUD[NR[d['id']]]; da, kol, sc_, st, ga, pl_, pr_ = d['st']; c = b.centroid; cel = d['os'].l.interpolate(d['os'].l.project(c)).coords[0]; g_ = _skos(b); f_ = np.array(cel) - (c.x, c.y); W = dom_parter(b, cel, da, kol, sc_, st, ga); DOMY[d['id']] = W; d['W'] = W; DOMY_ZR.add(d['id'])
print('domy', len(Q), flush=True); BUD = [DOMY[i]['OB'] if i in DOMY else BUD[NR[i]] for i in NR]; HD = unary_union([b.buffer(.1) for b in BUD]); POD = []
for d in DZ:      # podjazd od bramy garażowej do ulicy, chodnik do drzwi, taras
    W, os, s = d['W'], d['os'], d['s']; g_ = W.get('garaz') or W.get('drzwi') or b.centroid.coords[0]; t = min(max(os.l.project(Point(g_[:2])), d['t0'] + 3), d['t1'] - 3); d['tb'] = t; w = W.get('gw', 2.7) / 2 + .35; a = d['os'].pt(t, s * d['li']); dl = math.dist(a[:2], g_[:2]); u = ((g_[0] - a[0]) / dl, (g_[1] - a[1]) / dl); n = (-u[1], u[0])
    P_ = Polygon([(a[0] - n[0] * 2.3 - u[0] * 2.4, a[1] - n[1] * 2.3 - u[1] * 2.4), (a[0] + n[0] * 2.3 - u[0] * 2.4, a[1] + n[1] * 2.3 - u[1] * 2.4), (g_[0] + n[0] * w, g_[1] + n[1] * w), (g_[0] - n[0] * w, g_[1] - n[1] * w)]).buffer(.4, join_style='mitre'); POD.append(P_)
    if 'drzwi' in W: POD.append(LineString([W['drzwi'][:2], (g_[0] - u[0] * 1.6, g_[1] - u[1] * 1.6)]).buffer(.8, cap_style='square'))
    POD.append(W['DA'].buffer(.55, join_style='mitre')); d['u'] = u
PODJ = unary_union(POD).difference(unary_union([SZG, HD, JEZ])); TRW = POLA.difference(unary_union([PODJ, HD]))
def odl_osi(xy):
    """dla punktów piaszczystej drogi: 100 + odległość od osi ze znakiem (koleiny rysuje materiał w grze); każdy czworokąt trzyma się jednej drogi"""
    P_ = shapely.points(xy.mean(1)); D_ = np.stack([shapely.distance(l, P_) - w for l, w in DROGI_G]); k = D_.argmin(0); o = np.full(xy.shape[:2], 50.)
    for j, (l, w) in enumerate(DROGI_G):
        I = np.where((k == j) & (D_[j] < 1.2))[0]
        if not len(I): continue
        p = xy[I].reshape(-1, 2); t = shapely.line_locate_point(l, shapely.points(p)); A_, B_ = [shapely.get_coordinates(shapely.line_interpolate_point(l, np.clip(t + e, 0, l.length))) for e in (-.6, .6)]; u = B_ - A_; u /= np.maximum(1e-6, np.hypot(*u.T))[:, None]; m = (A_ + B_) / 2; o[I] = (100 + np.clip(u[:, 0] * (p[:, 1] - m[:, 1]) - u[:, 1] * (p[:, 0] - m[:, 0]), -9, 9)).reshape(-1, 4)
    return o
_u = ukladaj; _u(SZG.simplify(.09).intersection(TER.buffer(4)), 'piach', JAS, 3, 1.0, .035); _u(LES_, 'piach', (.68, .59, .46), 2.5, .8, .035); _u(PODJ, 'paving', KOSTKA, 2, 1.0, .06, .04, True); _u(TRW.intersection(BLISKO), 'grass', (.80, 1.08, .62), 4, .8, .05, .06); print('teren', len(Q), flush=True); LAKI = TR_[0].difference(unary_union([SZG.buffer(-.12), LES_.buffer(-.1), PODJ, TRW.intersection(BLISKO), HD])).buffer(-.16, join_style='mitre').buffer(.16, join_style='mitre'); trawa(LAKI)
# ================= ogrodzenia
def pas_(p0, p1, kol, h0, h1, d=0, dens=.35, m='metal'):
    za, zb = g1(*p0), g1(*p1); L = math.dist(p0, p1); n = ((p1[1] - p0[1]) / L, (p0[0] - p1[0]) / L)
    for s in (-1, 1): e = s * (d + .004); q(m, [(p0[0] + n[0] * e, p0[1] + n[1] * e, za + h0), (p1[0] + n[0] * e, p1[1] + n[1] * e, zb + h0), (p1[0] + n[0] * e, p1[1] + n[1] * e, zb + h1), (p0[0] + n[0] * e, p0[1] + n[1] * e, za + h1)], (n[0] * s, n[1] * s, 0), kol, dens=dens)
def slup(p, h, r=.035, kol=ANTR): z = g1(*p); tube('metal', [(*p, z - .2), (*p, z + h), (*p, z + h + .02)], [r, r, .004], kol, 4, .25)
def plot_(p0, p1, rodz, h=1.5, mata=None):
    L = math.dist(p0, p1)
    if L < .4: return
    if rodz == 'siatka': return siatka(p0, p1, h, (.40, .43, .44))
    n = max(1, round(L / 2.5)); f = lambda t: (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t)
    for i in range(n + 1): slup(f(i / n), h + .06, .04 if rodz != 'lamele' else .05, CZARNE if rodz == 'pret' else ANTR)
    for i in range(n):
        a, b = f(i / n), f((i + 1) / n); pas_(a, b, (.86, .85, .82), -.25, .16, .04, .4, 'plaster'); an = math.atan2(b[1] - a[1], b[0] - a[0]); l = L / n
        if rodz == 'pret': _pret(a, b, h)
        elif rodz == 'lamele': [pas_(a, b, ANTR, .24 + j * .152, .36 + j * .152, .012, .25) for j in range(int((h - .2) / .152))]
        elif mata: pas_(a, b, tuple(v * los.uniform(.92, 1.08) for v in mata), .18, h, .008, .5)
        else:      # panel z drutu 3D: poziome i pionowe pręty
            [pas_(a, b, ANTR, z_, z_ + .008, .004, .1) for z_ in np.arange(.22, h + .01, .2)]
            for j in range(1, int(l / .14)): t = j * .14 / l; x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t; z = g1(x, y); c_, s_ = cos(an) * .0035, sin(an) * .0035; [q('metal', [(x - c_, y - s_, z + .2), (x + c_, y + s_, z + .2), (x + c_, y + s_, z + h), (x - c_, y - s_, z + h)], (-s_ * w_, c_ * w_, 0), ANTR, dens=.06) for w_ in (-1, 1)]
def _pret(a, b, h, dz=0.):
    """czarne przęsło z prętów: co drugi wyższy, dwa płaskowniki"""
    [pas_(a, b, CZARNE, z_ + dz, z_ + .035 + dz, .010, .2) for z_ in (.28, .62, h - .32)]; L = math.dist(a, b); an = math.atan2(b[1] - a[1], b[0] - a[0]); n = int(L / .125)
    for j in range(1, n):
        t = j / n; x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t; z = g1(x, y) + dz
        with ramka(x, y, z, an): box('metal', -.011, .011, -.011, .011, .2, h - (.16 if j % 2 else 0), CZARNE, 'du', dens=.12)
def brama_(d, otw):
    """brama przesuwna z pomarańczową lampą, furtka, skrzynka na listy i numer"""
    os, s, t, li = d['os'], d['s'], d['tb'], d['li']; ro = d['st'][5]; F = lambda u, o=0: os.pt(min(max(t + u, .3), os.L - .3), s * (li + o))[:2]; p0, p1, p2 = F(-2.3), F(2.3), F(3.5); h = 1.5; k = CZARNE if ro == 'pret' else ANTR; g0, g1_ = (F(-6.4, .22), F(-1.9, .22)) if otw else (F(-2.3, .16), F(2.4, .16))
    for p, w in ((p0, .07), (p1, .07), (p2, .05)):
        with ramka(*p, g1(*p), os.kat(t)): box('metal', -w, w, -w, w, -.2, h + .15, k, dens=.4)
    if ro == 'pret': _pret(g0, g1_, h)
    else: [pas_(g0, g1_, k, .14 + j * .152, .26 + j * .152, .014, .25) for j in range(int((h - .1) / .152))]
    pas_(g0, g1_, k, .06, .14, .03, .3); _pret(p1, p2, h - .05) if ro == 'pret' else [pas_(p1, p2, k, .14 + j * .152, .26 + j * .152, .012, .2) for j in range(9)]
    with ramka(*p1, g1(*p1), os.kat(t)): tube('glow', [(0, 0, h + .16), (0, 0, h + .24), (0, 0, h + .27)], [.045, .045, .01], (1, .42, .05, .9), 8, 0); box('metal', .10, .42, -.05 - .16, .05 - .1, .95, 1.30, (.05, .052, .058), dens=.4)
    d['wol'] = (t - 2.5, t + 3.6)
nrB = 0
for d in DZ:
    os, s, li = d['os'], d['s'], d['li']; ro, ma = d['st'][5], d['st'][6]; brama_(d, los.random() < .4); a0, a1 = d['wol']; fr = Polygon([os.pt(max(.3, d['t0'] - .4), s * (li - .6))[:2], os.pt(min(os.L - .3, d['t1'] + .4), s * (li - .6))[:2], os.pt(min(os.L - .3, d['t1'] + .4), s * (li + .6))[:2], os.pt(max(.3, d['t0'] - .4), s * (li + .6))[:2]]); c = list(d['P'].exterior.coords)
    for p, q_ in zip(c, c[1:]):
        m = Point((p[0] + q_[0]) / 2, (p[1] + q_[1]) / 2); fro = abs(m.distance(os.l) - li) < .8 and d['t0'] - .5 < os.l.project(m) < d['t1'] + .5; ulica = m.distance(_rog) < .9
        if fro:
            tp, tq = os.l.project(Point(p)), os.l.project(Point(q_)); lo, hi = min(tp, tq), max(tp, tq)
            for u, v in ((lo, min(hi, a0)), (max(lo, a1), hi)):
                if v - u > .5: plot_(os.pt(u, s * li)[:2], os.pt(v, s * li)[:2], ro, 1.45)
        else:
            if any(e is not d and e['P'].distance(m) < .6 and e.get('gotowy') for e in DZ): continue      # wspólna granica stoi już u sąsiada
            plot_(p, q_, 'pret' if ulica and ro == 'pret' and not ma else 'panel', 1.55, ma if ma else (MATA_C if ulica else None))
    d['gotowy'] = True; ta = os.pt((d['t0'] + a0) / 2, s * (li - .05))
    P0 = d['P'].buffer(-1.1); zak = PODJ.buffer(.35).union(HD.buffer(1.0))      # ogród: tuje, hortensje, krzewy, drzewka
    st_ = los.choice(['tuje', 'tuje', 'mix', 'mix', 'hort']) if d['id'] not in (34, 25, 29) else {34: 'tuje', 25: 'mix', 29: 'hort'}[d['id']]
    for u in np.arange(d['t0'] + 1.3, d['t1'] - 1.1, .95 if st_ == 'tuje' else 1.5):
        if a0 - .7 < u < a1 + .7: continue
        x, y = os.pt(float(u), s * (li + 1.1 + los.uniform(-.1, .25)))[:2]
        if zak.contains(Point(x, y)) or not d['P'].contains(Point(x, y)): continue
        if st_ == 'tuje': tuja(x, y, los.uniform(1.7, 2.9), .42)
        elif st_ == 'hort' or los.random() < .3: krzak(x, y, .55, .95, [(.09, .13, .045), (.11, .15, .05)], 40, kw=(los.choice([(.62, .55, .50), (.66, .42, .42), (.60, .60, .48)]), 16))
        elif los.random() < .75: krzak(x, y, los.uniform(.4, .8), los.uniform(.7, 1.6), los.choice([[(.08, .12, .04), (.10, .14, .05)], [(.20, .20, .05), (.16, .17, .05)], [(.11, .045, .05), (.09, .04, .04)]]), 34)
        else: tuja(x, y, los.uniform(1.5, 3.2), .45)
    for _ in range(26):
        x, y = los.uniform(P0.bounds[0], P0.bounds[2]), los.uniform(P0.bounds[1], P0.bounds[3]); p = Point(x, y)
        if not P0.contains(p) or zak.buffer(1.4).contains(p): continue
        r_ = los.random(); drzewo(x, y, g1(x, y), los.uniform(2.8, 5.4), 12) if r_ < .13 else tuja(x, y, los.uniform(1.8, 3.6), .5) if r_ < .26 else krzak(x, y, los.uniform(.35, .7), los.uniform(.5, 1.1), [(.08, .12, .04), (.12, .13, .05)], 20) if r_ < .42 else None
print('ogrodzenia', len(Q), flush=True)
def smietnik(x, y, a):
    """wiata na kosze z brązowych listew"""
    with ramka(x, y, g1(x, y), a):
        br = (1.45, .95, .70); [box('deck', u - .05, u + .05, v - .05, v + .05, -.1, 1.55, br, dens=.3) for u in (-1.2, 1.2) for v in (-.5, .5)]
        for i in range(10): z = .12 + i * .145; [box('deck', -1.2, 1.2, v - .012, v + .012, z, z + .11, br, dens=.4) for v in (-.52, .52)]; [box('deck', u - .012, u + .012, -.5, .5, z, z + .11, br, dens=.3) for u in (-1.22, 1.22)]
        box('metal', -1.35, 1.35, -.68, .68, 1.56, 1.61, GRAF, dens=.4)
def szafka(x, y, a, h=1.25, w=.62):
    with ramka(x, y, g1(x, y), a): box('plaster', -w / 2 - .03, w / 2 + .03, -.17, .17, -.2, .12, (.6, .6, .6), dens=.3); box('plaster', -w / 2, w / 2, -.15, .15, .12, h, (1.12, 1.13, 1.12), dens=.5); box('plaster', -w / 2 - .03, w / 2 + .03, -.18, .18, h, h + .05, (1.0, 1.0, 1.0), dens=.3); q('metal', [(-.004, -.156, .15), (.004, -.156, .15), (.004, -.156, h - .03), (-.004, -.156, h - .03)], (0, -1, 0), (.3, .3, .3), dens=.1); obraz('prad', [(-.1, -.153, .75), (.02, -.153, .75), (.02, -.153, .9), (-.1, -.153, .9)], (0, -1, 0))
for k_, d in enumerate(DZ):
    os, s, li = d['os'], d['s'], d['li']; a = os.kat(d['tb']) + (0 if s < 0 else pi); t = d['wol'][0] - 1.7
    if k_ % 3 == 0 and t > d['t0'] + 1.4: x, y, _ = os.pt(t, s * (li + .85)); smietnik(x, y, os.kat(t))
    if k_ % 2 == 1: x, y, _ = os.pt(d['t0'] + .5 if d['t0'] > 1 else d['t0'] + 2, s * (li - .35)); szafka(x, y, os.kat(d['t0'] + 1) + (pi if s < 0 else 0))
    if d['os'] is BAJ and k_ < 9: x, y, z = os.pt(d['wol'][1] + .55, s * (li - .06)); t_ = os.kat(d['tb']) + (pi / 2 if s < 0 else -pi / 2); ramka_ = ramka(x, y, z, t_); ramka_.__enter__(); obraz(f'nr{k_ + 1}', [(.03, -.14, 1.1), (.03, .14, 1.1), (.03, .14, 1.3), (.03, -.14, 1.3)], (1, 0, 0)); ramka_.__exit__(None, None, None)
# ================= róg Bajkowej i Słonecznej Polany: słup ze stacją transformatorową, linia, latarnie, tabliczki, hydrant
tR = SLP.l.project(Point(-1576, 633)); szary = (.78, .77, .74)
def slup_en(x, y, a, h=9.6, trafo=False):
    z = g1(x, y)
    with ramka(x, y, z, a):
        tube('plaster', [(0, 0, -.4), (0, 0, h)], [.19, .115], szary, 10, .4); zp = h - .35
        box('metal', -.05, .05, -.95, .95, zp, zp + .09, (.42, .44, .45), dens=.3)
        for v in (-.85, 0, .85): tube('plaster', [(0, v, zp + .09), (0, v, zp + .16), (0, v, zp + .22), (0, v, zp + .30), (0, v, zp + .36)], [.03, .075, .05, .075, .03], (.30, .15, .10), 8, .2)
        if trafo:
            box('metal', .30, 1.02, -.46, .46, 5.6, 6.6, (.46, .49, .49), dens=.5); [box('metal', .32 + i * .11, .34 + i * .11, s_ * .46, s_ * .60, 5.72, 6.45, (.40, .43, .43), dens=.2) for i in range(6) for s_ in (-1, 1)]; [tube('plaster', [(.66, v, 6.6), (.66, v, 6.72), (.66, v, 6.80), (.66, v, 6.95)], [.05, .08, .05, .03], (.32, .16, .10), 8, .2) for v in (-.28, 0, .28)]
            for v in (-.4, .4): tube('metal', [(0, v, 5.55), (1.1, v, 5.55)], .045, (.45, .47, .48), 6, .3); tube('metal', [(.05, v * .5, 4.6), (1.0, v, 5.5)], .03, (.45, .47, .48), 6, .2)
            box('metal', -.95, -.1, -.6, .6, 5.35, 5.40, (.50, .52, .53), dens=.4)      # podest z barierką
            for p, q_ in (((-.95, -.6), (-.95, .6)), ((-.95, .6), (-.1, .6)), ((-.95, -.6), (-.1, -.6))): [tube('metal', [(*p, zz), (*q_, zz)], .018, (.55, .57, .58), 5, .2) for zz in (5.9, 6.4)]; tube('metal', [(*p, 5.38), (*p, 6.4)], .02, (.55, .57, .58), 5, .2)
            for v in (-.55, 0, .55): tube('metal', [(-.05, v, 7.9), (.5, v, 7.7)], .02, (.45, .47, .48), 5, .15); tube('plaster', [(.5, v, 7.5), (.5, v, 7.62), (.5, v, 7.78), (.5, v, 7.95)], [.02, .055, .055, .02], (.30, .15, .10), 7, .2); tube('metal', [(.5, v, 7.5), (.6, v * .5, 7.1), (.66, v * .5, 6.95)], .008, (.05, .05, .05), 4, .1); tube('metal', [(.5, v, 7.95), (.2, v * 1.3, 8.9), (0, v * 1.5, zp + .34)], .008, (.05, .05, .05), 4, .1)
            box('metal', .16, .42, -.22, .22, 1.1, 1.75, (.62, .64, .64), dens=.4); tube('metal', [(.21, .08, 1.75), (.19, .08, 5.4)], .025, (.12, .12, .12), 5, .15); obraz('prad', [(.425, -.09, 1.35), (.425, .09, 1.35), (.425, .09, 1.6), (.425, -.09, 1.6)], (1, 0, 0)); obraz('prad', [(.17, -.09, 2.4), (.17, .09, 2.4), (.17, .09, 2.65), (.17, -.09, 2.65)], (1, 0, 0))
    return [fp_ for fp_ in [(x - sin(a) * v, y + cos(a) * v, z + h - .35 + .36) for v in (-.85, 0, .85)]]
ST = []; O_S = 5.3
for t in [tR - 6.6 - 42 * k for k in (3, 2, 1, 0)] + [tR + 40, tR + 82, tR + 124, tR + 166, tR + 208]:
    if 4 < t < SLP.L - 2:
        x, y, _ = SLP.pt(t, O_S if abs(t - tR) < 60 else O_S)
        if TER.contains(Point(x, y)): ST.append(slup_en(x, y, SLP.kat(t) + pi / 2 + pi / 2 * 0 - pi / 2, 10.4 if abs(t - tR + 6.6) < 1 else 9.4, abs(t - tR + 6.6) < 1))
for A_, B_ in zip(ST, ST[1:]): [kabel(p, r_, .55, .011, 7) for p, r_ in zip(A_, B_)]
for t in np.arange(16, SLP.L - 10, 38):
    x, y, _ = SLP.pt(float(t), -4.4)
    if TER.contains(Point(x, y)) and not SZG.contains(Point(x, y)): lampa(x, y, SLP.kat(float(t)) + pi / 2, 7.4, (1, .80, .56), 3300, 1.3)
for t in np.arange(34, BAJ.L - 8, 46): x, y, _ = BAJ.pt(float(t), -4.1); lampa(x, y, BAJ.kat(float(t)) + pi / 2, 6.4, (1, .82, .60), 2300, 1.0) if not any(d['os'] is BAJ and d['s'] < 0 and d['wol'][0] - .4 < t < d['wol'][1] + .4 for d in DZ) else None
for t in np.arange(20, WEW.L, 50): x, y, _ = WEW.pt(float(t), 3.4); lampa(x, y, WEW.kat(float(t)) - pi / 2, 6.0, (1, .82, .60), 2000, 1.0)
x, y, _ = BAJ.pt(6.5, -4.35); znak(x, y, SLP.kat(tR) - pi / 2 + .3, [('ul0', 1.0, .21)], 2.75, (.20, .21, .23)); znak(x + .05, y + .02, BAJ.kat(5) + pi / 2, [('ul1', 1.0, .21)], 2.5, (.20, .21, .23)); x, y, _ = BAJ.pt(8.5, 4.3); hy = (.03, .12, .55); z = g1(x, y); tube('metal', [(x, y, z), (x, y, z + .75), (x, y, z + .78), (x, y, z + .9)], [.09, .09, .11, .05], hy, 10, .4); [tube('metal', [(x, y, z + .55), (x + .2 * s_, y, z + .55)], .055, hy, 8, .3) for s_ in (-1, 1)]
with ramka(*SLP.pt(7, -6.4)[:2], g1(*SLP.pt(7, -6.4)[:2]), -1.9): [box('deck', -.07, .07, s_ * 1.25 - .07, s_ * 1.25 + .07, -.3, 2.05, (1.6, 1.1, .8), dens=.4) for s_ in (-1, 1)]; box('deck', -.03, .03, -1.18, 1.18, 1.05, 1.85, (1.3, .9, .65), dens=.5); obraz('polana', [(.04, -1.12, 1.1), (.04, 1.12, 1.1), (.04, 1.12, 1.8), (.04, -1.12, 1.8)], (1, 0, 0)); light((1.5, 0, 2.6), (-1, 0, -.75), .3, .2, (1, .9, .75), 90)
for i, x, y, a in ((2, -1556, 708, -.9), (3, -2068, 794, .4), (0, -2066, 797, -.8), (4, -1580, 602, 2.6), (5, -1621, 470.5, 1.2), (6, -1521, 428, 1.3)): znak(x, y, a, [(f'ul{i}', 1.05, .22)], 2.6, (.20, .21, .23))
# ================= budowy przy Współczesnej
PUS = (.95, .93, .88); nowy = obr(-2052, 706, (-7, -6), (7, -6), (7, 6), (1, 6), (1, 4), (-7, 4)); W = dom_parter(nowy, (-2098, 700), tint=(.95, .92, .86), stan=1, garaz=1); BUD.append(nowy); PLB = [Polygon([(-2088, 700), (-2066, 694), (-2038, 696), (-2036, 716), (-2060, 722), (-2084, 730)]), Polygon([(-2070, 807), (-2064, 832), (-2030, 824), (-2016, 800), (-2030, 797)])]
for P_ in PLB: _u(nier(P_, .5, 1.6).difference(unary_union([SZG, HD, nowy])), 'piach', (.77, .66, .49), 2.5, .8, .06)
with ramka(-2046.7, 819.2, g1(-2046.7, 819.2), -.297):      # fundamenty z bloczków
    for x0, x1, y0, y1 in ((-9, 9, -7, -6.6), (-9, 9, 6.6, 7), (-9, -8.6, -7, 7), (8.6, 9, -7, 7), (1, 1.4, -7, 7), (1, 9, 0, .4), (4.6, 5, .4, 7)): box('plaster', x0, x1, y0, y1, -.4, .62, (.72, .72, .71), dens=.5)
    for i in range(3): box('plaster', 11 + i * 1.3, 12.1 + i * 1.3, -4, -3, 0, .95, (.78, .77, .74), dens=.5)
paleta(-2058, 716, .4); worki(-2060, 713.5, 1.1, 5); toaleta(-2071, 716, -.3); toaleta(-2030, 813, -.3); kontener(-2024, 806, -.3, (.62, .44, .40), 6.06, 2.44, 2.6, ((-1.4, 1.1),), 1.4)
# ================= pozostałe domy: Nasielska, Błękitna, Podleśna
for i, k_ in list(NR.items()):
    if i in DOMY or k_ >= len(BUD): continue
    b = BUD[k_]; r_ = random.Random(int(b.centroid.x) * 3 + 1)
    if not TER.buffer(-2).contains(b.centroid) or b.area < 12: DOMY_ZR.add(i); continue
    if b.area < 70 and i != 13: continue
    if i == 13: st = ('rabek', GRAF, BIALY, GRAF, 1); cel = (-1757, 621)
    elif b.centroid.y > 520: st = r_.choice([('koperta', GRAT, BIALY, GRAF, 1), ('rabek', GRAF, BIALY, BRAZ, 1)]); cel = BLE.l.interpolate(BLE.l.project(b.centroid)).coords[0]
    else: st = (r_.choice(['koperta', 'koperta', 'rabek']),); st += (r_.choice([CZEDA, POMD, POMD, GRAT, BRDA]) if st[0] == 'koperta' else GRAF, r_.choice([BIALY, (1.28, 1.18, .95), (1.2, 1.05, .78), (1.18, 1.15, 1.02)]), r_.choice([BRAZ, BRAZ, GRAF]), 1); l = min((t[2] for t in DROG if t[0] != 'service'), key=lambda t: t.distance(b)); cel = l.interpolate(l.project(b.centroid)).coords[0]
    try: DOMY[i] = dom_parter(b, cel, *st, H=2.85 if r_.random() < .6 or b.centroid.y > 520 else 3.5, k_=None if st[0] == 'koperta' else r_.choice([.55, .8])); DOMY_ZR.add(i)
    except Exception as e: print('dom', i, repr(e)[:80])
print('wszystkie domy', len(DOMY), len(Q), flush=True)
BUDT = unary_union(BUD); HD = unary_union([b.buffer(.1) for b in BUD]); POMP = Polygon(); domy(); WOLNE = TER.difference(unary_union([JEZ, CHOD, PARK, HD, SZG, POLA.buffer(1), LES_]).buffer(.25)); lampy_glowne(40)
for l, o_ in [(l, 6.6) for k, n, l in DROG if n == 'Nasielska'] + [(l, 5.2) for k, n, l in DROG if n == 'Podleśna'] + [(BLE.l, 4.8)]: l = l.intersection(TER.buffer(-3)); [ploty_ulicy(e, o_) for e in getattr(l, 'geoms', [l]) if e.geom_type == 'LineString' and e.length > 20]
W = DOMY[13]; _u(LineString([W['garaz'][:2] if 'garaz' in W else W['drzwi'][:2], (-1757, 621)]).buffer(2.2).difference(unary_union([SZG, HD])), 'paving', KOSTKA, 2, .8, .06, .04, True)
x, y = DOMY[29]['garaz'][:2]; d = next(d for d in DZ if d['id'] == 29); zaparkuj(x - d['u'][0] * 4.2, y - d['u'][1] * 4.2, math.atan2(-d['u'][1], -d['u'][0]), 'kombi', [.62, .64, .67])      # srebrne auto na podjeździe pod nr 9
for i, c_ in ((22, [.05, .055, .06]), (6, [.35, .36, .38]), (27, [.02, .05, .14]), (11, [.7, .7, .7]), ('F', [.30, .03, .03])): d = next(d for d in DZ if d['id'] == i); W = d['W']; g_ = W.get('garaz') or W['drzwi']; zaparkuj(g_[0] - d['u'][0] * 3.6, g_[1] - d['u'][1] * 3.6, math.atan2(-d['u'][1], -d['u'][0]), None, c_)
# trampolina i huśtawka w dwóch ogrodach
for i in (17, 25):
    d = next(d for d in DZ if d['id'] == i); m = np.array(d['P'].centroid.coords[0]); far = max(d['P'].exterior.coords, key=lambda p: Point(p).distance(d['os'].l)); x, y = m * .35 + np.array(far) * .65
    if HD.buffer(2.4).contains(Point(x, y)): continue
    z = g1(x, y); tube('metal', [(x, y, z + .78), (x, y, z + .80), (x, y, z + .801)], [1.75, 1.75, .01], (.02, .02, .025), 24, .4); [tube('metal', [(x + 1.85 * cos(b_), y + 1.85 * sin(b_), z), (x + 1.85 * cos(b_), y + 1.85 * sin(b_), z + 2.5)], .025, (.10, .30, .16), 5, .2) for b_ in np.arange(0, 6.28, 1.047)]; tube('metal', [(x + 1.85 * cos(b_), y + 1.85 * sin(b_), z + .8) for b_ in np.linspace(0, 6.2832, 25)], .06, (.05, .22, .42), 6, .3)
# ================= las i pobocza
LAS = [Polygon(p).buffer(0).difference(POLA.buffer(2)) for p in D['las']]; LAS += [sbox(-1560, 640, -1425, 705).difference(SZG.buffer(6)).intersection(TER)] if unary_union(LAS).intersection(sbox(-1540, 645, -1440, 700)).area < 2000 else []
ZA = unary_union([JEZ, CHOD, PARK, HD.buffer(2.5), POLA, SZG.buffer(1.4), LES_.buffer(.6), *PLB, *[Point(p[0][0], p[0][1]).buffer(1.6) for p in ST]]).buffer(1.2); kr_ = unary_union([TRASA, WEW.l, SLP.l]).buffer(66); las([p.intersection(kr_) for p in LAS], ZA, 62, 22, .85); n1 = len(Q); las([p.difference(kr_).intersection(unary_union([TRASA, SLP.l]).buffer(120)) for p in LAS], ZA, 105, 22, .82); las([p.difference(unary_union([TRASA, SLP.l]).buffer(120)) for p in LAS], ZA, 260, 22, .82); print('las', n1, len(Q), flush=True)
ogrody(46, ZA.buffer(.4), TER.buffer(-3).intersection(sbox(-1640, 330, -1420, 600)))
SUCHE = [(.34, .235, .12), (.38, .275, .145), (.29, .21, .105), (.24, .19, .08)]; ZIELS = [(.12, .16, .05), (.15, .18, .06)]; zp = shapely.prepared.prep(unary_union([SZG.buffer(.15), PODJ.buffer(.5), HD, JEZ, CHOD, POLA.buffer(-.4)])); n2 = 0
for (l, w), g_ in zip(DROGI_G, [1.] * 9):      # wysokie, zeschnięte chwasty wzdłuż piaszczystych dróg
    for t in np.arange(0, l.length, .55):
        p = l.interpolate(t)
        if not TER.buffer(-1).contains(p): continue
        blis = min(p.distance(SP5), 400); d_ = 1 if blis < 130 else .5
        for s in (-1, 1):
            if los.random() > d_ * (.62 + .38 * sin(t * .21 + s)): continue
            q_ = l.interpolate(min(l.length, t + .3)); L_ = max(1e-3, p.distance(q_)); o = s * (w + los.uniform(.5, 2.0)); x, y = p.x - (q_.y - p.y) / L_ * o, p.y + (q_.x - p.x) / L_ * o
            if zp.contains(Point(x, y)): continue
            a = los.uniform(0, 6.28); r_ = los.uniform(.26, .55); kepa((x, y, g1(x, y) + r_ * .72), r_, (cos(a), sin(a), .2), los.choice(SUCHE if los.random() < .68 else ZIELS), 'zw', (0, 0, 1), (0, 0, 1), .25); n2 += 1
x0, y0, _ = BAJ.pt(7, -6)      # gęsty zeschnięty kąt przy numerze 2
for _ in range(210): x, y = x0 + los.uniform(-9, 9), y0 + los.uniform(-5, 11); p = Point(x, y); zp.contains(p) or POLA.contains(p) or kepa((x, y, g1(x, y) + .3), los.uniform(.3, .55), (cos(x * 7), sin(x * 7), .2), los.choice(SUCHE), 'zw', (0, 0, 1), (0, 0, 1), .3)
print('zieleń', n2, len(Q), flush=True)
# ================= dane dla gry =================
WODA = Polygon(); OBSZ = LAD.intersection(TER); NAWY = [(CHOD, 2), (JEZ, 1), (PARK, 2), (PODJ, 2), (SZG, 1), (LES_, 1)]; KOR_ = Polygon(); CZYSTE = unary_union([l.buffer(2.6) for k, n, l in GLOW] + [l.buffer(w - .5) for l, w in DROGI_G])
SO = list(np.linspace(8, TRASA.length - 8, 22)); SZER = lambda s: 12; MAPA = [XG[0], YG[0], XG[1], YG[1]]; _s = SLP.pt(tR - 26, 0); META = dict(miejsce=['Słoneczna Polana', [round(_s[0], 1), round(_s[1], 1), round(pi / 2 - SLP.kat(tR - 26), 3)]])
NAPISY = [('Słoneczna Polana', -1545, 690, 73, 11), ('Bajkowa', -1700, 678, -18, 10), ('Bajkowa', -1960, 773, -18, 10), ('Nasielska', -1780, 508, -17, 11), ('Grzybowa', -1790, 795, -17, 9), ('Współczesna', -2095, 730, 76, 9), ('Błękitna', -1470, 582, -17, 9)]
