# Budowa odwiertu geotermalnego na wschód od Pułtuskiej, na wysokości Pogodnej: plac z drewnianych podkładów, obieg płuczki, zaplecze, ogrodzenie i maszty oświetleniowe. Wiertnica, koparka i ludzie: odwiert_model.py.
XG, YG = (-200, -126), (1212, 1380)      # nakładka na sektor pogodna (wytnij.py): plac przy samej Pułtuskiej, dalej na północ i wschód las
# Całość rysowana jest w starym układzie placu (brama od zachodu), a do gry trafia obrócona o 180° i przesunięta: świat = (KX - x, KY - y). Dzięki temu ciężarówka i brama stoją od strony ulicy.
KX, KY = -345., 2570.
_T = lambda P_: shapely.transform(P_, lambda c: np.array([KX, KY]) - c)
SP5 = Point(-190, 1246); TRASA = LineString([(-199.5, 1271.4), (-190, 1271.4), (-185, 1268), (-184, 1256), (-184.5, 1240), (-184.5, 1226), (-193, 1224), (-197.5, 1230), (-197.6, 1250), (-198, 1284), (-180, 1287), (-160, 1300), (-150, 1330), (-170, 1360), (-190, 1366)])
OTW = (-154., 1326.); PLAC = sbox(-174.6, 1291.5, -145.6, 1348.6)
W_ODW = [((-158.8, 1331.6), (-149.2, 1331.6), (-149.2, 1309.6), (-158.8, 1309.6))]; PADW = Polygon(W_ODW[0]); STW = sbox(-155.35, 1325.62, -152.65, 1329.2); DOL = Polygon([(-171.2, 1333.2), (-163.6, 1332.6), (-163.0, 1339.4), (-166, 1340.8), (-171.0, 1340.2)])
SZWY = lambda X, Y, z, w: dem(X, Y) + .035
_zp = float(dem(np.array([KX + 154.]), np.array([KY - 1320.]))[0]) + .035
PLASKO += [(_T(PADW.buffer(1.5)), _zp, 9), (_T(PADW), _zp + .10, 1.8), (_T(sbox(-175.6, 1291.4, -170.5, 1311)), _zp + .12, 5)]
def ZNAKI():
    ark.paste((128, 128, 128), (0, 0, ARK, ARK)); _p[:] = [0, 0, 0]; F_ = _f      # arkusz tylko dla tego sektora
    lw = np.random.default_rng(4); W_, H_ = 1008, 264; b_ = np.zeros((H_, W_, 3)); from scipy.ndimage import gaussian_filter as gf      # szare, przemoczone kantówki: słój, pęknięcia, sęki, błoto
    for r in range(6):
        h = H_ // 6; n1 = gf(lw.standard_normal((h, W_)), (1.0, 60)); n1 /= n1.std(); n2 = gf(lw.standard_normal((h, W_)), (.5, 14)); n2 /= n2.std(); n3 = gf(lw.standard_normal((h, W_)), (7, 40)); n3 /= n3.std(); g = 1 + .13 * n1 + .09 * n2 + .10 * n3; c = np.array(((126, 103, 78), (112, 94, 74), (134, 108, 80), (106, 92, 76), (120, 97, 72), (116, 100, 82))[r]) / 255.; o = c[None, None] * g[..., None]; pek = np.clip((-n1 - 1.55) * 2, 0, 1)[..., None]; o *= 1 - .7 * pek
        for _ in range(5): sx, sy = lw.integers(30, W_ - 30), lw.integers(8, h - 8); yy, xx = np.mgrid[0:h, 0:W_]; d2 = ((xx - sx) / 9) ** 2 + ((yy - sy) / 5) ** 2; o *= (1 - .55 * np.exp(-d2) - .12 * np.exp(-(np.sqrt(d2) - 2) ** 2 * 3))[..., None]
        bl = np.clip(gf(lw.standard_normal((h, W_)), (6, 16)) * 26 - .35, 0, 1)[..., None] * .6; o = o * (1 - bl) + np.array((.50, .42, .31)) * bl * g[..., None]; b_[r * h:(r + 1) * h] = o
    _wstaw('belki', Image.fromarray((np.clip(b_, 0, 1) * 255).astype('uint8'))); im, d = _im(460, 330, (250, 206, 20)); d.rectangle([6, 6, 453, 323], outline=(20, 20, 20), width=5); _txt(d, 460, 18, 'TABLICA INFORMACYJNA', 27, (20, 20, 20)); d.line([(20, 60), (440, 60)], fill=(20, 20, 20), width=3); _txt(d, 460, 72, 'BUDOWA ODWIERTU', 34, (20, 20, 20)); _txt(d, 460, 112, 'GEOTERMALNEGO', 34, (20, 20, 20)); _txt(d, 460, 158, 'Serock, rejon ul. Pułtuskiej', 21, (20, 20, 20))
    for k, t in enumerate(('Inwestor:', 'Wykonawca robót:', 'Kierownik budowy:', 'Telefony alarmowe:  112   998   999')): d.text((24, 200 + k * 28), t, font=F_(16), fill=(20, 20, 20)); k < 3 and d.line([(210, 218 + k * 28), (434, 218 + k * 28)], fill=(60, 55, 30), width=2)
    _wstaw('tablica', im)
    im, d = _im(230, 300, (240, 240, 238)); d.rectangle([4, 4, 225, 295], outline=(20, 20, 20), width=3); d.ellipse([55, 20, 175, 140], fill=(250, 250, 250), outline=(200, 20, 20), width=16); d.ellipse([105, 42, 125, 62], fill=(15, 15, 15)); d.rounded_rectangle([102, 64, 128, 100], 6, fill=(15, 15, 15)); d.rectangle([104, 98, 113, 126], fill=(15, 15, 15)); d.rectangle([117, 98, 126, 126], fill=(15, 15, 15)); d.line([(75, 40), (155, 120)], fill=(200, 20, 20), width=14); _txt(d, 230, 154, 'TEREN', 34, (20, 20, 20)); _txt(d, 230, 192, 'BUDOWY', 34, (20, 20, 20)); _txt(d, 230, 240, 'WSTĘP WZBRONIONY', 17, (200, 20, 20)); _wstaw('wstep', im)
    im, d = _im(200, 260, (240, 240, 238)); d.ellipse([20, 14, 180, 174], fill=NIEB); d.pieslice([60, 44, 140, 124], 180, 360, fill=(245, 245, 245)); d.rounded_rectangle([50, 82, 150, 94], 5, fill=(245, 245, 245)); d.ellipse([70, 92, 130, 156], fill=(245, 245, 245)); _txt(d, 200, 186, 'NAKAZ NOSZENIA', 18, (20, 20, 20)); _txt(d, 200, 212, 'KASKU', 30, (20, 20, 20)); _wstaw('kask', im)
    im, d = _im(200, 230, (250, 206, 20)); d.polygon([(100, 14), (182, 156), (18, 156)], fill=(20, 20, 20)); d.polygon([(100, 40), (160, 145), (40, 145)], fill=(250, 206, 20)); d.polygon([(106, 62), (84, 108), (100, 108), (92, 138), (120, 94), (102, 94), (116, 62)], fill=(20, 20, 20)); _txt(d, 200, 166, 'NIE DOTYKAĆ', 21, (20, 20, 20)); _txt(d, 200, 192, 'URZĄDZENIE ELEKTRYCZNE', 12, (20, 20, 20)); _wstaw('prad', im)
    im, d = _im(200, 230, (250, 206, 20)); d.polygon([(100, 14), (182, 156), (18, 156)], fill=(20, 20, 20)); d.polygon([(100, 40), (160, 145), (40, 145)], fill=(250, 206, 20)); d.rectangle([93, 74, 107, 116], fill=(20, 20, 20)); d.ellipse([92, 122, 108, 138], fill=(20, 20, 20)); _txt(d, 200, 166, 'GŁĘBOKI', 22, (20, 20, 20)); _txt(d, 200, 192, 'WYKOP', 24, (20, 20, 20)); _wstaw('wykop', im)
    im, d = _im(260, 60, (30, 70, 40)); _txt(d, 260, 10, 'BIURO BUDOWY', 27); _wstaw('biuro', im); im, d = _im(200, 60, (200, 30, 24)); _txt(d, 200, 10, 'OLEJ NAPĘDOWY', 20); _wstaw('olej', im); im, d = _im(150, 60, (240, 240, 236)); _txt(d, 150, 8, 'WC', 36, (30, 80, 150)); _wstaw('wc', im)
    im, d = _im(96, 32, (238, 238, 234)); [d.polygon([(k * 32, 0), (k * 32 + 16, 0), (k * 32 + 8, 32), (k * 32 - 8, 32)], fill=(205, 24, 20)) for k in range(4)]; _wstaw('tasma', im)
    im, d = _im(200, 260, (118, 122, 60)); los_ = random.Random(2); [d.line([(x, 0), (x + los_.randint(-3, 3), 260)], fill=(los_.randint(95, 125), los_.randint(98, 128), los_.randint(46, 66))) for x in range(0, 200, 3)]; _wstaw('plachta', im)
# ==== SCENA
from math import sin, cos, pi
_g1, _TER = g1, TER; FR[:] = [KX, KY, 0, -1, 0]; TER = _T(TER)      # od tego miejsca wszystko w układzie placu
def g1(x, y): return _g1(KX - x, KY - y)
los = random.Random(31); G = lambda x, y, d=0: g1(x, y) + d; DEBY = [(.52, .47, .41), (.46, .42, .37), (.60, .54, .47), (.42, .39, .35)]
DR = lambda: (lambda k, u: tuple(v * (.80 + .38 * u[0]) * (1 + e * (u[1] - .5)) for v, e in zip(k, (.10, 0, -.12))))(los.choice(DEBY), [los.random() for _ in range(3)]); PIA = (1.16, 1.02, .81); CIEM = (.74, .61, .45); BLO = (.52, .42, .32); ZOLT, STA, GRF, BIA_, NIE = (1.55, .88, .05), (.62, .64, .66), (.16, .165, .175), (1.5, 1.5, 1.46), (.10, .24, .62)
# ================= grunt: piasek, koleiny, trawa =================
nier = lambda P_, a, k: Polygon([(x + a * sin(y * k + x * .7), y + a * cos(x * k * 1.1 + y * .5)) for x, y in P_.exterior.segmentize(1.2).coords[:-1]]).buffer(0)
DROGA = LineString([(-144.5, 1298.6), (-160, 1298.8)]).buffer(2.7, cap_style='flat'); PIASEK = nier(PLAC.buffer(1.6, join_style='round'), .7, .8).union(nier(DROGA.buffer(.9), .35, 1.1)); PIASEK = PIASEK.intersection(TER); TWARDE = unary_union([PADW, DOL])
WIL = unary_union([Polygon([(x + r * los.uniform(.5, 1.1) * cos(a), y + r * los.uniform(.5, 1.1) * sin(a)) for a in np.arange(0, 6.28, .6)]).buffer(.25) for x, y, r in [(-168, 1330, 3.2), (-160, 1336, 2.4), (-157, 1304, 2.2), (-147, 1312, 1.8), (-165, 1300, 2.6), (-150, 1341, 2.6), (-141, 1318, 1.7), (-162, 1318, 1.5), (-146, 1330, 1.4)]]).intersection(PLAC).difference(TWARDE)
KOL = unary_union([l_.parallel_offset(o, 'left').buffer(.26) for l_ in (LineString([(-145, 1298.4), (-156, 1298.8), (-160.4, 1303), (-160.4, 1346)]), LineString([(-145, 1299), (-158, 1300.4), (-168, 1304), (-169.6, 1322)])) for o in (-.95, .95)]).intersection(PLAC).difference(TWARDE)
ukladaj(PIASEK.difference(TWARDE), 'piach', CIEM, 4, .25, -.09); SUCHY = PIASEK.difference(unary_union([TWARDE, WIL, KOL])); ukladaj(SUCHY, 'piach', PIA, 2, 1.0, .02, .07); ukladaj(WIL.difference(KOL), 'piach', CIEM, 2, 1.0, .02, .08); ukladaj(PADW.buffer(.1).difference(STW), 'piach', BLO, 2.4, .6, -.13, .06); ukladaj(KOL, 'piach', (1.02, .88, .68), 2, 1.1, -.015, .10)
RES = TER.difference(PIASEK); BLT = RES.intersection(PLAC.buffer(5)); ukladaj(BLT, 'grass', (1.02, .96, .66), 2.5, .8, .03, .12); ukladaj(RES.difference(BLT), 'grass', ZIE, 10, .6, .04, .1)
def wal(L_, w, h, kol, n=9, k=1.0):
    """nieregularny wał albo hałda piasku wzdłuż łamanej L_"""
    L_ = LineString(L_); m = max(3, int(L_.length / .55)); R_ = []
    for i in range(m + 1):
        t = i / m; c = L_.interpolate(t, True); a, b = L_.interpolate(max(0, t - .02), True), L_.interpolate(min(1, t + .02), True); d = math.hypot(b.x - a.x, b.y - a.y) or 1; nx, ny = -(b.y - a.y) / d, (b.x - a.x) / d; e = min(1, 4 * t * k + .02, 4 * (1 - t) * k + .02) ** .7
        R_.append([(c.x + nx * u * w * (.5 + .5 * e) + .12 * sin(i * 1.7 + j), c.y + ny * u * w * (.5 + .5 * e) + .12 * cos(i * 2.1 + j), G(c.x + nx * u * w, c.y + ny * u * w) - .06 + h * e * max(0, 1 - abs(u) ** 1.35) * (.85 + .22 * sin(i * .9 + j * 2.1) + .12 * sin(i * 2.3 - j))) for j, u in enumerate(np.linspace(-1, 1, n))])
    A_ = np.array(R_); N_ = np.cross(np.gradient(A_, axis=0), np.gradient(A_, axis=1)); N_ /= np.linalg.norm(N_, axis=-1, keepdims=True) + 1e-9; N_ *= np.sign(N_[..., 2:]) + (N_[..., 2:] == 0)
    for i in range(m):
        for j in range(n - 1): v = los.uniform(.92, 1.08); q('piach', [R_[i][j], R_[i + 1][j], R_[i + 1][j + 1], R_[i][j + 1]], (0, 0, 1), tuple(k_ * v for k_ in kol), dens=1.0, ns=[tuple(N_[a, b]) for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))])
wal([(-156.4, 1346.8), (-152.5, 1347.2), (-148.4, 1346.6)], 2.6, 2.1, PIA); wal([(-172.6, 1343.8), (-169.6, 1345.6), (-166.4, 1346.6)], 2.4, 1.6, CIEM); wal([(-172.6, 1331), (-172.4, 1342), (-164, 1342.2), (-162.4, 1338)], 1.0, .62, CIEM)
HALD = unary_union([LineString([(-156.4, 1346.8), (-152.5, 1347.2), (-148.4, 1346.6)]).buffer(1.7), LineString([(-172.6, 1343.8), (-169.6, 1345.6), (-166.4, 1346.6)]).buffer(1.5)])
# ================= podkłady drewniane =================
def deska(x0, x1, y0, y1, z0, z1, kol, mat='deck', os='x', dn=1.1):
    """gruba belka z losowym słojem; os = kierunek włókien"""
    u0, v0, u1, v1 = ZN['belki']; L = (x1 - x0) if os == 'x' else (y1 - y0); fu = min(1, max(.02, L / 5.0)); a0 = los.random() * (1 - fu); rz = los.randrange(6); kk = tuple(c * 1.6 for c in kol)
    def f(P_, n):
        dl = [(p[0] - x0 if os == 'x' else p[1] - y0) / L for p in P_]; w = [(p[2] - z0) / max(.2, z1 - z0) if abs(n[2]) < .5 else ((p[1] - y0) if os == 'x' else (p[0] - x0)) / .2 for p in P_]; r = (rz + (abs(n[2]) < .5)) % 6; m = max(1, max(w)); q('znak', P_, n, kk, uv=[(u0 + (u1 - u0) * (a0 + t * fu), 1 - (v0 + (v1 - v0) * (r + .06 + .88 * b / m) / 6)) for t, b in zip(dl, w)], dens=dn)
    def cz(P_, n): e = .05; q('znak', P_, n, tuple(c * 1.15 for c in kk), uv=[(u0 + (u1 - u0) * (a0 * .9 + e * a), 1 - (v0 + (v1 - v0) * (rz + .1 + .8 * b) / 6)) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))], dens=dn)
    f([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], (0, 0, 1))
    for y, s in ((y0, -1), (y1, 1)): (f if os == 'x' else cz)([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], (0, s, 0))
    for x, s in ((x0, -1), (x1, 1)): (f if os == 'y' else cz)([(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)], (s, 0, 0))
def mata(x, y, a, dl=5.0, sz=1.0, n=5, wys=.14, zz=None):
    """mata drogowa: n kantówek skręconych śrubami"""
    z = G(x, y) if zz is None else zz; k = DR(); w = sz / n
    with ramka(x, y, z, a + los.uniform(-.012, .012)):
        for i in range(n): o = los.uniform(-.05, .05); deska(-dl / 2 + o, dl / 2 + o, -sz / 2 + i * w + .006, -sz / 2 + (i + 1) * w - .006, -.05, wys + los.uniform(-.008, .008), tuple(v * los.uniform(.84, 1.12) for v in k))
        for u in (-dl / 2 + .35, 0, dl / 2 - .35): box('metal', u - .035, u + .035, -sz / 2 + .03, sz / 2 - .03, wys + .004, wys + .012, (.30, .22, .17), 'd', dens=.3)
for i in range(22):      # pokład pod wiertnicą: maty w poprzek, z wycięciem na wykop
    y = 1310.1 + i * 1.0
    if 1325.3 < y < 1329.3: mata(-157.1, y, 0, 3.3, .98, 5, .14, _zp - .02); mata(-150.9, y, 0, 3.3, .98, 5, .14, _zp - .02)
    else: mata(-154 + los.uniform(-.12, .12), y, 0, 9.4 + los.uniform(-.2, .2), .98, 5, .14, _zp - .02)
for i in range(13): mata(-145.9 - i * 1.06, 1298.6 + los.uniform(-.1, .1), pi / 2, 4.8, 1.0, 5, .06)      # droga dojazdowa
for i in range(12): mata(-160.9 + los.uniform(-.1, .1), 1300.2 + i * 1.05, 0, 4.2, 1.0, 5, .03)
for i in range(9): mata(-166.2, 1312 + i * 1.06, 0, 4.4, 1.0, 5, .035) if i not in (7,) else None
for x, y, a in ((-147.6, 1334.8, .5), (-161.5, 1331.4, 1.2), (-163.2, 1309.2, 1.35)): mata(x, y, a, 3.4, .8, 4, .035)
# ================= wykop przy otworze: rura okładzinowa, betonowy krąg, szalunek =================
ox, oy = OTW; zd = _zp - 1.25
q('piach', [(-155.35, 1325.62, zd), (-152.65, 1325.62, zd), (-152.65, 1329.2, zd), (-155.35, 1329.2, zd)], (0, 0, 1), BLO, dens=1.4)
for a, b, n in (((-155.35, 1325.62), (-155.35, 1329.2), (1, 0)), ((-152.65, 1325.62), (-152.65, 1329.2), (-1, 0)), ((-155.35, 1325.62), (-152.65, 1325.62), (0, 1)), ((-155.35, 1329.2), (-152.65, 1329.2), (0, -1))):
    L = math.dist(a, b); ex = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
    for j in range(6): z0 = zd + j * .225; k = DR(); deska(min(a[0], b[0]) - (.04 if n[0] else 0), max(a[0], b[0]) + (.04 if n[0] else 0), min(a[1], b[1]) - (.04 if n[1] else 0), max(a[1], b[1]) + (.04 if n[1] else 0), z0 + .006, z0 + .219, k, os='y' if n[0] else 'x')
    for t in np.arange(.15, L, 1.25): x, y = a[0] + ex[0] * t + n[0] * .06, a[1] + ex[1] * t + n[1] * .06; deska(x - .06, x + .06, y - .06, y + .06, zd, _zp + .22, DR(), dn=.8)
rura('metal', ox, oy, zd - .2, zd + .62, .23, (.36, .30, .26), 20, 1.0); [q('metal', [(ox + r0 * cos(a), oy + r0 * sin(a), zd + .62), (ox + r1 * cos(a), oy + r1 * sin(a), zd + .62), (ox + r1 * cos(a + pi / 12), oy + r1 * sin(a + pi / 12), zd + .62), (ox + r0 * cos(a + pi / 12), oy + r0 * sin(a + pi / 12), zd + .62)], (0, 0, 1), (.42, .36, .32), dens=.6) for a in np.arange(0, 2 * pi - .01, pi / 12) for r0, r1 in ((.09, .32),)]; [tube('metal', [(ox + .28 * cos(a), oy + .28 * sin(a), zd + .60), (ox + .28 * cos(a), oy + .28 * sin(a), zd + .67)], .022, (.55, .55, .56), 6, .3) for a in np.arange(0, 6.2, pi / 4)]
tube('metal', [(ox, oy + .2, zd + .35), (ox, oy + .9, zd + .35), (ox, oy + 1.4, zd + .8), (ox - .2, oy + 2.4, _zp + .30), (ox - 1.5, oy + 3.9, _zp + .22)], .085, (.22, .32, .60), 12, .6)      # rura wyrzutowa urobku
def krag(x, y, z, r, h, d=.10, kol=(1.05, 1.03, .98), n=24):
    """krąg betonowy: ściana zewnętrzna, wewnętrzna i wieniec"""
    for k in range(n):
        a, b = 2 * pi * k / n, 2 * pi * (k + 1) / n; P = lambda R_, t, zz: (x + R_ * cos(t), y + R_ * sin(t), zz); N = lambda t, s=1: (s * cos(t), s * sin(t), 0); m = (a + b) / 2
        q('plaster', [P(r, a, z), P(r, b, z), P(r, b, z + h), P(r, a, z + h)], N(m), kol, dens=.9, ns=[N(a), N(b), N(b), N(a)]); q('plaster', [P(r - d, a, z), P(r - d, b, z), P(r - d, b, z + h), P(r - d, a, z + h)], N(m, -1), kol, dens=.9, ns=[N(a, -1), N(b, -1), N(b, -1), N(a, -1)]); q('plaster', [P(r - d, a, z + h), P(r, a, z + h), P(r, b, z + h), P(r - d, b, z + h)], (0, 0, 1), kol, dens=.9)
def tarcza(mat, x, y, z, r, kol, n=20, dens=.8):
    for k in range(0, n, 2): a, b, c = [2 * pi * (k + j) / n for j in range(3)]; q(mat, [(x, y, z), (x + r * cos(a), y + r * sin(a), z), (x + r * cos(b), y + r * sin(b), z), (x + r * cos(c), y + r * sin(c), z)], (0, 0, 1), kol, dens=dens)
krag(-157.6, 1334.0, G(-157.6, 1334), .82, .95); tarcza('asphalt', -157.6, 1334.0, G(-157.6, 1334) + .70, .73, (1.5, 1.15, .78)); krag(-147.0, 1337.2, G(-147, 1337.2), .62, .5); krag(-147.0, 1337.2, G(-147, 1337.2) + .51, .62, .5); krag(-147.4, 1339.0, G(-147.4, 1339), .62, .5)
def wiadro(x, y, kol, z=None):
    z = G(x, y) if z is None else z; tube('plaster', [(x, y, z), (x, y, z + .02), (x, y, z + .30), (x, y, z + .32)], [.115, .12, .155, .16], kol, 12, .5); tarcza('plaster', x, y, z + .24, .14, (.30, .23, .16), 10, .4); tube('metal', [(x + .155 * cos(a), y + .155 * sin(a) * .35, z + .31 + .15 * sin(a)) for a in np.linspace(0, pi, 7)], .004, (.6, .6, .6), 4, .2)
for x, y, k in ((-156.3, 1333.2, (.05, .05, .055)), (-156.1, 1334.0, (.9, .45, .05)), (-158.9, 1333.3, (.05, .05, .055)), (-151.8, 1330.4, (.05, .05, .055)), (-146.0, 1336.0, (.9, .9, .88))): wiadro(x, y, k)
# ================= płuczka: dół z folią, zbiorniki, sito, pompy =================
c_ = DOL.centroid; Zd = min(G(x, y) for x, y in DOL.exterior.coords); BR = list(shapely.geometry.polygon.orient(DOL).exterior.segmentize(.8).coords)[:-1]; nb_ = len(BR)
for i in range(nb_):
    a, b = BR[i], BR[(i + 1) % nb_]; f = lambda p, k, dz: (c_.x + (p[0] - c_.x) * k, c_.y + (p[1] - c_.y) * k, (G(*p) if dz is None else Zd + dz)); m = ((c_.x - a[0]), (c_.y - a[1]), 3.2); l_ = ln(m); w1, w2 = [1 + .03 * sin(j * 2.3) for j in (i, i + 1)]; FO = tuple(v * los.uniform(.7, 1.3) for v in (.055, .058, .065))
    P0 = [(c_.x + (p[0] - c_.x) * (1.10 * w), c_.y + (p[1] - c_.y) * (1.10 * w), G(*p) + .03) for p, w in ((a, w1), (b, w2))]; P1 = [(p[0], p[1], G(*p) + .10 + .03 * sin(j * 1.9)) for j, p in ((i, a), (i + 1, b))]; P2 = [f(a, .80, -.85), f(b, .80, -.85)]
    q('metal', [P0[0], P0[1], P1[1], P1[0]], (0, 0, 1), FO, dens=.8); q('metal', [P1[0], P1[1], P2[1], P2[0]], (m[0] / l_, m[1] / l_, .8), FO, dens=1.0)
LU = Polygon([(c_.x + (x - c_.x) * .87, c_.y + (y - c_.y) * .87) for x, y in BR]); 
for e in shapely.constrained_delaunay_triangles(LU.segmentize(1.6)).geoms: e = list(e.exterior.coords)[:3]; e = e + [e[2]]; q('asphalt', [(x, y, Zd - .52) for x, y in e], (0, 0, 1), (1.55, 1.18, .78), dens=1.0)
def zbiornik(x, y, a, L, W, H, kol, plyn=True, zebra=True):
    """stalowy zbiornik osadowy z żebrami, przegrodami i płuczką"""
    with ramka(x, y, G(x, y), a):
        for s in (-1, 1): box('metal', -L / 2 - .1, L / 2 + .1, s * W * .36 - .08, s * W * .36 + .08, 0, .18, GRF, dens=.4)
        box('metal', -L / 2, L / 2, -W / 2, W / 2, .18, H, kol, 'u', dens=.9); t = .06; [q('metal', P_, n, tuple(v * .5 for v in kol), dens=.7) for P_, n in (([(-L / 2 + t, W / 2 - t, .3), (L / 2 - t, W / 2 - t, .3), (L / 2 - t, W / 2 - t, H), (-L / 2 + t, W / 2 - t, H)], (0, -1, 0)), ([(-L / 2 + t, -W / 2 + t, .3), (L / 2 - t, -W / 2 + t, .3), (L / 2 - t, -W / 2 + t, H), (-L / 2 + t, -W / 2 + t, H)], (0, 1, 0)), ([(-L / 2 + t, -W / 2, .3), (-L / 2 + t, W / 2, .3), (-L / 2 + t, W / 2, H), (-L / 2 + t, -W / 2, H)], (1, 0, 0)), ([(L / 2 - t, -W / 2, .3), (L / 2 - t, W / 2, .3), (L / 2 - t, W / 2, H), (L / 2 - t, -W / 2, H)], (-1, 0, 0)))]
        for s in (-1, 1): box('metal', -L / 2 - .03, L / 2 + .03, s * W / 2 - .05, s * W / 2 + .05, H, H + .07, kol, dens=.5); box('metal', s * L / 2 - .05, s * L / 2 + .05, -W / 2, W / 2, H, H + .07, kol, dens=.5)
        if zebra: [box('metal', u - .035, u + .035, s * W / 2 - (.07 if s < 0 else 0), s * W / 2 + (.07 if s > 0 else 0), .18, H, tuple(v * .92 for v in kol), 'du', dens=.5) for u in np.arange(-L / 2 + .3, L / 2, .62) for s in (-1, 1)]
        for u in (-L / 6, L / 6): box('metal', u - .02, u + .02, -W / 2 + t, W / 2 - t, .6, H - .06, tuple(v * .6 for v in kol), 'd', dens=.5)
        if plyn: [q('asphalt', [(u, -W / 2 + t, H - z_), (u + L / 3 - .03, -W / 2 + t, H - z_), (u + L / 3 - .03, W / 2 - t, H - z_), (u, W / 2 - t, H - z_)], (0, 0, 1), k_, dens=1.0) for u, z_, k_ in ((-L / 2 + .02, .22, (1.6, 1.22, .82)), (-L / 6 + .02, .27, (1.45, 1.12, .78)), (L / 6 + .02, .33, (1.3, 1.02, .74)))]
        [box('metal', s * (L / 2 + .005) - .005, s * (L / 2 + .005) + .005, -.10, .10, .32, .52, STA, dens=.3) for s in (-1, 1)]
zbiornik(-164.6, 1326.2, pi / 2, 6.2, 2.2, 1.65, (.10, .28, .50)); zbiornik(-168.4, 1326.0, pi / 2, 6.2, 2.2, 1.65, (.12, .30, .22))
with ramka(-164.6, 1328.0, G(-164.6, 1328) + 1.72, pi / 2):      # sito wibracyjne nad pierwszym zbiornikiem
    [box('metal', u - .05, u + .05, s * .95 - .05, s * .95 + .05, 0, .35, ZOLT, dens=.5) for u in (-.8, .8) for s in (-1, 1)]; [box('metal', -.95, .95, s * .85 - .04, s * .85 + .04, .30, .72, ZOLT, dens=.7) for s in (-1, 1)]; q('metal', [(-1.05, -.8, .42), (1.0, -.8, .62), (1.0, .8, .62), (-1.05, .8, .42)], (0, 0, 1), (.55, .46, .36), dens=1.0); [tube('metal', [(u, -.8, .53 + u * .1), (u, .8, .53 + u * .1)], .02, (.4, .36, .32), 5, .3) for u in np.arange(-.9, 1.0, .3)]; tube('metal', [(0, -.5, .95), (0, .5, .95)], .14, (.10, .24, .50), 12, .5); [box('metal', -.06, .06, s * .55 - .04, s * .55 + .04, .55, .95, ZOLT, dens=.4) for s in (-1, 1)]; box('metal', .95, 1.35, -.8, .8, .2, .75, ZOLT, 'u', dens=.6)
for x, y in ((-166.5, 1323.2),):      # schodki i pomost między zbiornikami
    with ramka(-166.5, 1326, G(-166.5, 1326), pi / 2):
        for i in range(24): box('metal', -2.9 + i * .245, -2.9 + i * .245 + .20, -.72, .72, 1.62, 1.66, (.62, .60, .56), dens=.5)
        for u in (-2.9, -1, 1, 2.9): [box('metal', u - .035, u + .035, s * .70 - .035, s * .70 + .035, 0, 1.62, ZOLT, 'd', dens=.4) for s in (-1, 1)]
        for i in range(5): box('metal', -3.15 - i * .24, -2.93 - i * .24, -.5, .5, 1.32 - i * .30, 1.36 - i * .30, (.62, .60, .56), dens=.5)
        for s in (-1, 1): tube('metal', [(-4.25, s * .52, 0), (-2.95, s * .52, 1.62)], .035, ZOLT, 6, .4); tube('metal', [(-4.2, s * .54, .0), (-4.2, s * .54, .95), (-2.95, s * .54, 2.6), (-2.95, s * .54, 1.62)], .02, ZOLT, 6, .3)
def pompa(x, y, a, kol):
    with ramka(x, y, G(x, y), a): box('metal', -.85, .85, -.38, .38, .08, .18, GRF, dens=.5); [box('deck', u - .08, u + .08, -.5, .5, 0, .08, DR(), dens=.5) for u in (-.6, .6)]; tube('metal', [(-.72, 0, .48), (-.70, 0, .48), (.05, 0, .48), (.07, 0, .48)], [.10, .26, .26, .1], kol, 16, .8); [box('metal', -.60 + i * .085, -.585 + i * .085, -.285, .285, .23, .75, tuple(v * .8 for v in kol), dens=.3) for i in range(7)]; tube('metal', [(.07, 0, .48), (.30, 0, .48)], .10, STA, 10, .4); tube('metal', [(.28, 0, .48), (.30, 0, .48), (.55, 0, .48), (.57, 0, .48)], [.1, .33, .33, .1], (.10, .24, .50), 18, .8); tube('metal', [(.42, 0, .75), (.42, 0, 1.05)], .09, (.10, .24, .50), 12, .5); box('metal', -.50, -.18, -.10, .10, .74, .92, STA, dens=.5); [box('metal', u - .04, u + .04, -.25, .25, .18, .32, GRF, dens=.3) for u in (-.55, -.15, .42)]
pompa(-161.7, 1328.6, .15, (.62, .10, .05)); pompa(-162.6, 1336.0, 2.4, (.10, .24, .50))
def waz(P_, r=.05, kol=(.05, .05, .055), n=9, hh=None):
    """wąż po ziemi: gładka krzywa przez punkty (x, y[, wysokość nad gruntem])"""
    P_ = [(p[0], p[1], p[2] if len(p) > 2 else r * .9) for p in P_]; o = []
    for i in range(len(P_) - 1):
        a, b, c, d = [np.array(P_[min(max(j, 0), len(P_) - 1)], float) for j in (i - 1, i, i + 1, i + 2)]; m = max(2, int(np.linalg.norm(c - b) / .38))
        for k in range(m): t = k / m; o.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    o.append(np.array(P_[-1], float)); tube('metal' if r > .03 else 'plaster', [(x, y, (_zp + .13 if PADW.contains(Point(x, y)) else G(x, y)) + max(h, r * .8)) for x, y, h in o], r, kol, n if r > .03 else 5, .5 if r > .03 else .25)
SZ_ = (.07, .13, .36); waz([(-155.42, 1329.84, .09), (-156.2, 1330.5, .16), (-157.2, 1331.2, .5), (-160, 1331.5), (-163.2, 1330.2, .6), (-164.4, 1329.1, 2.2), (-164.6, 1328.8, 2.3)], .085, (.22, .32, .60), 12)
waz([(-161.3, 1328.7, 1.05), (-160.4, 1328.5, .8), (-159.2, 1326.6), (-158.6, 1322), (-157.8, 1319), (-156.4, 1318.4, .9)], .055); waz([(-162.2, 1328.5, .45), (-163.0, 1328.2, .5), (-163.6, 1327.6, .9)], .07, (.05, .05, .055), 10); waz([(-162.9, 1336.3, .5), (-164.2, 1336.4, .3), (-165.6, 1336.6, .02)], .07); waz([(-162.3, 1335.7, 1.0), (-161.4, 1334.2, .3), (-162.0, 1331.0), (-164.0, 1330.2, .4), (-165.2, 1329.6, 1.85)], .05, SZ_)
waz([(-147.5, 1305.0), (-149.5, 1307.0), (-148.6, 1311), (-149.2, 1317), (-150.8, 1320.6), (-152.6, 1321.4, .9)], .022, (1.1, .32, .02)); waz([(-147.4, 1304.6), (-151, 1305.4), (-157, 1306), (-162.8, 1312), (-163.2, 1322), (-162.2, 1327.8, .3)], .020, (1.1, .32, .02)); waz([(-147.0, 1305.4), (-146.1, 1312), (-146.0, 1324), (-147, 1333), (-155, 1337.4), (-161, 1337), (-162.6, 1336.4, .3)], .018, (.05, .05, .055)); waz([(-172.6, 1324), (-171, 1329.6), (-165, 1331.6), (-158, 1330.4), (-155.6, 1329.4)], .024, (.10, .30, .62))
for x, y, r0, k in ((-148.4, 1329.8, .42, (.05, .05, .055)), (-161.6, 1305.4, .36, (.10, .30, .62)), (-147.8, 1308.6, .30, (1.1, .32, .02))): [waz([(x + (r0 + j * .055) * cos(a), y + (r0 + j * .055) * sin(a), .03 + .02 * (j % 2) + (.14 if PADW.contains(Point(x, y)) else 0)) for a in np.linspace(0, 6.4, 12)], .026, k) for j in range(4)]      # zwinięte węże
# ================= rury: żerdzie, okładzinowe, filtrowe =================
def stos(x, y, a, L, r, uk, kol, n=10, muf=True, h0=.16):
    with ramka(x, y, G(x, y), a):
        for u in (-L * .34, L * .34): deska(u - .08, u + .08, -uk[0] * r - .25, uk[0] * r + .25, 0, h0, DR(), os='y')
        for j, m in enumerate(uk):
            for i in range(m):
                o, z = (i - (m - 1) / 2) * 2 * r * 1.02, h0 + r + j * r * 1.74; d = los.uniform(-.12, .12); k = tuple(v * los.uniform(.82, 1.15) for v in kol); tube('metal', [(-L / 2 + d, o, z), (0, o, z), (L / 2 + d, o, z)], r, k, n, .6)
                for s in (-1, 1): X = s * L / 2 + d; muf and tube('metal', [(X - s * .02, o, z), (X - s * .30, o, z)], r * 1.22, tuple(v * 1.2 for v in k), n, .4); [q('metal', [(X, o + R_[0] * cos(t), z + R_[0] * sin(t)), (X, o + R_[1] * cos(t), z + R_[1] * sin(t)), (X, o + R_[1] * cos(t + 2 * pi / n), z + R_[1] * sin(t + 2 * pi / n)), (X, o + R_[0] * cos(t + 2 * pi / n), z + R_[0] * sin(t + 2 * pi / n))], (s, 0, 0), kk, dens=.4) for t in np.arange(0, 6.28, 2 * pi / n) for R_, kk in (((r * .72, r * (1.22 if muf else 1)), k), ((0.001, r * .72), (.02, .02, .02)))]
        for u in (-L * .36, L * .36): w = uk[0] * r + .09; [box('metal', u - .04, u + .04, s * w - .04, s * w + .04, 0, h0 + r * (1.9 * len(uk)) + .1, ZOLT, 'd', dens=.4) for s in (-1, 1)]
stos(-147.0, 1319.0, pi / 2, 6.0, .062, (9, 8, 7, 5), (.36, .31, .28)); stos(-173.4, 1318.4, pi / 2, 6.2, .165, (5, 4, 3), (.50, .33, .24), 14, False); stos(-171.0, 1318.2, pi / 2, 6.0, .11, (6, 5, 4, 3), (.12, .30, .78), 12, False)
with ramka(-147.9, 1322.2, _zp + .12, .35): [tube('metal', [(u_, .0 + k * .34, .11), (u_ + .3, k * .34, .11), (u_ + .34, k * .34, .11), (u_ + .5, k * .34, .11)], [.10, .125, .06, .05], (.42, .38, .33), 10, .5) for k, u_ in enumerate((0, .1, -.05))]      # koronki wiertnicze
# ================= kontenery =================
def kontener(x, y, a, kol, L=6.06, W=2.44, H=2.6, okna=(), drzwi=None, dz=.18, z=None, dach_=True, napis=None, otw=False):
    """kontener z blachy trapezowej; front patrzy w -y układu lokalnego. okna: środki i szerokości, drzwi: środek"""
    z = min(G(x + dx, y + dy) for dx in (-2, 2) for dy in (-2, 2)) if z is None else z
    with ramka(x, y, z, a):
        if dz: [box('plaster', u - .2, u + .2, s * (W / 2 - .25) - .2, s * (W / 2 - .25) + .2, -.2, dz, (.85, .85, .82), dens=.4) for u in (-L / 2 + .3, 0, L / 2 - .3) for s in (-1, 1)]
        z0, z1 = dz, dz + H; ra = tuple(v * .55 for v in kol); [box('metal', -L / 2, L / 2, -W / 2, W / 2, zz, zz + .16, ra, 'u' if zz == z0 else 'd', dens=.5) for zz in (z0, z1 - .16)]; [box('metal', s * L / 2 - (.12 if s > 0 else 0), s * L / 2 + (.12 if s < 0 else 0), t * W / 2 - (.12 if t > 0 else 0), t * W / 2 + (.12 if t < 0 else 0), z0, z1, ra, 'du', dens=.5) for s in (-1, 1) for t in (-1, 1)]
        def zeb(P, n, l0, l1, luki):
            u = l0; p = .28
            while u < l1 - .02:
                e = min(u + p, l1); mid = (u + e) / 2; ov = [(b0, b1) for c, w, b0, b1 in luki if abs(mid - c) < w / 2]; seg = [(z0 + .16, z1 - .16)] if not ov else [(z0 + .16, ov[0][0]), (ov[0][1], z1 - .16)]
                for b0, b1 in seg:
                    if b1 - b0 < .03: continue
                    for t0, t1, d0, d1 in ((0, .35, 0, 0), (.35, .5, 0, .03), (.5, .85, .03, .03), (.85, 1, .03, 0)): U0, U1 = u + (e - u) * t0, u + (e - u) * t1; q('metal', [P(U0, b0, d0), P(U1, b0, d1), P(U1, b1, d1), P(U0, b1, d0)], n, kol if d0 + d1 > .05 or d0 + d1 == 0 else tuple(v * .8 for v in kol), dens=.75)
                u = e
        lf = [(c, w, z0 + .95, z0 + 2.05) for c, w in okna] + ([(drzwi, .98, z0 + .16, z0 + 2.22)] if drzwi is not None else []); lf = [(-L / 2 + .12 + (round((c + L / 2 - .12) / .28 - k_ / 2) + k_ / 2) * .28, k_ * .28, b0, b1) for c, w, b0, b1 in lf for k_ in (max(3, round(w / .28)),)]      # krawędzie otworów równo z żebrami blachy
        zeb(lambda u, h, d: (u, -W / 2 + .05 - d, h), (0, -1, 0), -L / 2 + .12, L / 2 - .12, [(-9, 0, 0, 0)] if otw else lf) if not otw else None; zeb(lambda u, h, d: (u, W / 2 - .05 + d, h), (0, 1, 0), -L / 2 + .12, L / 2 - .12, []); [zeb(lambda u, h, d, s=s: (s * (L / 2 - .05 + d), u, h), (s, 0, 0), -W / 2 + .12, W / 2 - .12, []) for s in (-1, 1)]
        q('metal', [(-L / 2, -W / 2, z1), (L / 2, -W / 2, z1), (L / 2, W / 2, z1), (-L / 2, W / 2, z1)], (0, 0, 1), tuple(v * .8 for v in kol), dens=.5)
        for i, (c, w, b0, b1) in enumerate(lf):
            y0 = -W / 2 + .05
            if b1 - b0 < 1.3:      # okno z ramą i światłem w środku
                q('glass', [(c - w / 2 + .06, y0 + .02, b0 + .06), (c + w / 2 - .06, y0 + .02, b0 + .06), (c + w / 2 - .06, y0 + .02, b1 - .06), (c - w / 2 + .06, y0 + .02, b1 - .06)], (0, -1, 0), (1.25, 5.5 / 16, .5), uv=[(0, 0), (1, 0), (1, 1), (0, 1)], dens=0)
                for x0, x1, h0, h1 in ((c - w / 2, c + w / 2, b0, b0 + .07), (c - w / 2, c + w / 2, b1 - .07, b1), (c - w / 2, c - w / 2 + .07, b0, b1), (c + w / 2 - .07, c + w / 2, b0, b1), (c - .025, c + .025, b0, b1)): box('plaster', x0, x1, y0 - .035, y0 + .03, h0, h1, BIA_, dens=.5)
                light((c, y0 - .5, (b0 + b1) / 2), (0, -1, -.25), w, 1.0, (1, .80, .52), 130)
            else:
                box('metal', c - w / 2, c + w / 2, y0 - .02, y0 + .02, b0, b1, (1.1, 1.1, 1.08), 'b', dens=.8); box('metal', c + w / 2 - .20, c + w / 2 - .08, y0 - .07, y0 - .02, b0 + 1.0, b0 + 1.04, GRF, dens=.3); [box('metal', c - w / 2 - .15, c + w / 2 + .15, y0 - .35 - j * .3, y0 - .05 - j * .3, z0 + .02 - j * .16 - .04, z0 + .02 - j * .16, STA, dens=.5) for j in range(2 if dz < .5 else 1)]
                box('metal', c - .16, c + .16, y0 - .10, y0 - .02, b1 + .10, b1 + .22, GRF, dens=.3); q('glow', [(c - .13, y0 - .102, b1 + .12), (c + .13, y0 - .102, b1 + .12), (c + .13, y0 - .102, b1 + .20), (c - .13, y0 - .102, b1 + .20)], (0, -1, 0), (1, .86, .62, 1.3), dens=0); light((c, y0 - .35, b1 + .10), None, .1, .1, (1, .84, .60), 170)
        if napis: n_, c, w, h = napis; obraz(n_, [(c - w / 2, -W / 2 - .01, z0 + 2.24), (c + w / 2, -W / 2 - .01, z0 + 2.24), (c + w / 2, -W / 2 - .01, z0 + 2.24 + h), (c - w / 2, -W / 2 - .01, z0 + 2.24 + h)], (0, -1, 0))
        if otw:      # otwarty warsztat: półki, narzędzia, skrzydła drzwi
            box('deck', -L / 2 + .1, L / 2 - .1, -W / 2 + .05, W / 2 - .1, z0 + .1, z0 + .18, (.6, .5, .4), 'd', dens=.7); q('metal', [(-L / 2 + .1, W / 2 - .08, z0 + .16), (L / 2 - .1, W / 2 - .08, z0 + .16), (L / 2 - .1, W / 2 - .08, z1 - .1), (-L / 2 + .1, W / 2 - .08, z1 - .1)], (0, -1, 0), tuple(v * .8 for v in kol), dens=.6); [q('metal', [(s * (L / 2 - .08), -W / 2 + .1, z0 + .16), (s * (L / 2 - .08), W / 2 - .1, z0 + .16), (s * (L / 2 - .08), W / 2 - .1, z1 - .1), (s * (L / 2 - .08), -W / 2 + .1, z1 - .1)], (-s, 0, 0), tuple(v * .8 for v in kol), dens=.6) for s in (-1, 1)]; q('metal', [(-L / 2 + .1, -W / 2 + .1, z1 - .17), (L / 2 - .1, -W / 2 + .1, z1 - .17), (L / 2 - .1, W / 2 - .1, z1 - .17), (-L / 2 + .1, W / 2 - .1, z1 - .17)], (0, 0, -1), (1, 1, 1), dens=.5)
            for h_ in (.85, 1.45, 2.0):
                box('deck', -L / 2 + .15, L / 2 - .15, W / 2 - .60, W / 2 - .12, z0 + h_, z0 + h_ + .035, (.75, .62, .46), dens=.6); u = -L / 2 + .3
                while u < L / 2 - .6: w = los.uniform(.14, .5); h = los.uniform(.10, .38); box('plaster', u, u + w, W / 2 - .52, W / 2 - .20, z0 + h_ + .035, z0 + h_ + .035 + h, los.choice([(.9, .1, .05), (.1, .25, .6), (.75, .55, .35), (.2, .2, .21), (1.2, .75, .05), (.8, .8, .78)]), 'd', dens=.5); u += w + los.uniform(.05, .3)
            for s in (-1, 1): X = s * (L / 2); box('metal', X - .03, X + .03, -W / 2 - 1.45, -W / 2 + .02, z0 + .05, z1 - .05, kol, dens=.6)
            box('plaster', -.6, .6, -.05, .05, z1 - .24, z1 - .18, BIA_, dens=.3); q('glow', [(-.55, -.04, z1 - .245), (.55, -.04, z1 - .245), (.55, .04, z1 - .245), (-.55, .04, z1 - .245)], (0, 0, -1), (.95, 1, 1, 1.6), dens=0); light((0, -.1, z1 - .35), (0, -.3, -1), 1.1, .2, (.92, .97, 1), 420); box('deck', -1.9, -.3, -.55, .15, z0 + .95, z0 + 1.02, (.62, .48, .34), dens=.8); [box('metal', u - .03, u + .03, v - .03, v + .03, z0 + .18, z0 + .95, STA, dens=.3) for u in (-1.8, -.4) for v in (-.45, .05)]
B1, SZA_, NB = (1.28, 1.28, 1.24), (.52, .55, .58), (.07, .22, .46); X0 = -173.5
kontener(X0, 1307.5, pi / 2, B1, okna=((-1.7, 1.4), (1.9, 1.1)), drzwi=.2, napis=('biuro', -1.75, 1.35, .31)); kontener(X0, 1301.1, pi / 2, B1, okna=((1.6, 1.4),), drzwi=-1.4); kontener(X0, 1301.1, pi / 2, NB, okna=((-1.6, 1.4), (.2, 1.4)), drzwi=1.9, dz=0, z=min(G(X0, 1299), G(X0, 1304)) + 2.78); kontener(X0 - .1, 1294.7, pi / 2, NB, otw=True)
with ramka(X0, 1301.1, min(G(X0, 1299), G(X0, 1304)), pi / 2):      # galeria i schody na piętro
    for i in range(24): box('metal', -3.0 + i * .25, -3.0 + i * .25 + .21, -2.25, -1.24, 2.70, 2.74, (.6, .6, .6), dens=.5)
    [tube('metal', [(u, -2.2, 0), (u, -2.2, 3.85)], .035, STA, 6, .3) for u in (-3, -1, 1, 3)]; [tube('metal', [(-3, -2.2, h), (3, -2.2, h)], .024, ZOLT, 6, .3) for h in (3.3, 3.85)]
    for i in range(11): box('metal', 3.05 + i * .27, 3.05 + i * .27 + .25, -2.2, -1.3, 2.46 - i * .245, 2.50 - i * .245, (.6, .6, .6), dens=.5)
    for v in (-2.22, -1.28): tube('metal', [(3.0, v, 2.70), (6.0, v, .0)], .045, STA, 6, .3); tube('metal', [(3.0, v, 3.7), (6.0, v, 1.0), (6.0, v, 0)], .022, ZOLT, 6, .3)
kontener(-165.6, 1292.9, pi, (.86, .40, .07), L=6.06, H=2.6)      # magazyn przy bramie
# ================= agregat, paliwo, rozdzielnia, maszty świetlne =================
def agregat(x, y, a, kol):
    with ramka(x, y, G(x, y), a):
        [deska(u - .1, u + .1, -.75, .75, 0, .14, DR(), os='y') for u in (-1.3, 1.3)]; box('metal', -1.75, 1.75, -.62, .62, .14, .34, GRF, dens=.6); box('metal', -1.7, 1.7, -.58, .58, .34, 1.85, kol, 'd', dens=1.1); [box('metal', u - .012, u + .012, s * .58 - .006, s * .58 + .006, .4, 1.78, tuple(v * .35 for v in kol), dens=.3) for u in (-.85, .0, .85) for s in (-1, 1)]
        for s in (-1, 1): [box('metal', u, u + .55, s * .585 - .02, s * .585 + .02, .95 + j * .07, .985 + j * .07, (.05, .05, .055), dens=.3) for u in (-1.5, .98) for j in range(9)]; box('metal', .2, .5, s * .585 - .012, s * .585 + .012, 1.0, 1.4, (.06, .06, .065), dens=.4); box('metal', -.5, -.42, s * .60 - .02, s * .60 + .02, 1.0, 1.15, STA, dens=.3)
        obraz('prad', [(-.32, -.592, 1.05), (-.02, -.592, 1.05), (-.02, -.592, 1.40), (-.32, -.592, 1.40)], (0, -1, 0)); obraz('prad', [(-.02, .592, 1.05), (-.32, .592, 1.05), (-.32, .592, 1.40), (-.02, .592, 1.40)], (0, 1, 0)); tube('metal', [(1.2, 0, 1.85), (1.2, 0, 2.25), (1.25, 0, 2.38), (1.42, 0, 2.45)], .06, (.36, .30, .26), 10, .4); box('metal', -.12, .12, -.05, .05, 1.85, 1.95, STA, dens=.3)
agregat(-165.6, 1307.6, pi / 2 + .04, (.95, .07, .04)); agregat(-147.3, 1312.8, pi / 2, ZOLT)
with ramka(-165.8, 1303.0, G(-165.8, 1303), pi / 2):      # zbiornik paliwa w wannie
    box('metal', -1.35, 1.35, -.85, .85, .02, .45, (.55, .57, .60), 'u', dens=.7); q('metal', [(-1.3, -.8, .1), (1.3, -.8, .1), (1.3, .8, .1), (-1.3, .8, .1)], (0, 0, 1), (.25, .25, .25), dens=.5); tube('metal', [(-1.12, 0, 1.0), (-1.05, 0, 1.0), (1.05, 0, 1.0), (1.12, 0, 1.0)], [.35, .62, .62, .35], BIA_, 22, 1.0); [q('metal', [(s * 1.12, .35 * cos(t), 1 + .35 * sin(t)), (s * 1.12, .35 * cos(t + .7854), 1 + .35 * sin(t + .7854)), (s * 1.12, .35 * cos(t + 1.5708), 1 + .35 * sin(t + 1.5708)), (s * 1.12, 0, 1)], (s, 0, 0), BIA_, dens=.5) for s in (-1, 1) for t in np.arange(0, 6.2, pi / 2)]; [box('metal', u - .06, u + .06, -.55, .55, .1, .55, GRF, dens=.4) for u in (-.75, .75)]; obraz('olej', [(-.5, -.625, .93), (.5, -.625, .93), (.5, -.60, 1.20), (-.5, -.60, 1.20)], (0, -1, 0)); tube('metal', [(.3, 0, 1.6), (.3, 0, 1.78)], .12, GRF, 10, .4)
with ramka(-146.5, 1306.0, G(-146.5, 1306), pi / 2): box('metal', -.45, .45, -.2, .2, .35, 1.55, (1.2, .62, .04), dens=1.0); [box('metal', u - .03, u + .03, -.18, .18, 0, .35, GRF, dens=.4) for u in (-.4, .4)]; box('metal', -.50, .50, -.26, .24, 1.55, 1.60, (1.0, .5, .03), dens=.5); obraz('prad', [(-.16, -.205, 1.05), (.16, -.205, 1.05), (.16, -.205, 1.42), (-.16, -.205, 1.42)], (0, -1, 0)); [box('plaster', u - .05, u + .05, -.26, -.20, .55, .70, k, dens=.3) for u, k in ((-.3, (.9, .1, .05)), (-.12, (.9, .1, .05)), (.08, (.1, .3, .8)), (.28, (.1, .3, .8)))]
def maszt(x, y, a, h=7.2, moc=2300, c=(.95, .98, 1)):
    """przewoźny maszt oświetleniowy: przyczepka z agregatem, teleskop i cztery naświetlacze; a = kierunek świecenia"""
    with ramka(x, y, G(x, y), a):
        box('metal', -1.0, 1.0, -.55, .55, .42, .50, GRF, dens=.5); box('metal', -.85, .55, -.50, .50, .50, 1.35, ZOLT, 'd', dens=.9); [box('metal', -.7 + j * .10, -.66 + j * .10, s * .505 - .01, s * .505 + .01, .7, 1.2, GRF, dens=.3) for j in range(7) for s in (-1, 1)]; [tube('plaster', [(-.2, s * .56, .31), (-.2, s * .58, .31), (-.2, s * .74, .31), (-.2, s * .76, .31)], [.16, .31, .31, .16], (.05, .05, .055), 16, .5) for s in (-1, 1)]; tube('metal', [(-1.0, 0, .46), (-2.0, 0, .46)], .04, STA, 6, .3); tube('metal', [(-1.9, 0, 0), (-1.9, 0, .6)], .035, STA, 6, .3)
        for u, v in ((.9, 1.15), (.9, -1.15), (-.9, 1.15), (-.9, -1.15)): tube('metal', [(u, math.copysign(.5, v), .46), (u, v, .44)], .03, STA, 6, .3); tube('metal', [(u, v, .5), (u, v, .03)], .025, STA, 6, .3); box('metal', u - .12, u + .12, v - .12, v + .12, 0, .03, STA, dens=.3)
        for z0, z1, r in ((.5, 2.9, .075), (2.7, 5.1, .058), (4.9, h, .042)): tube('metal', [(.78, 0, z0), (.78, 0, z1)], r, STA, 10, .4)
        box('metal', .72, .84, -1.05, 1.05, h - .04, h + .04, STA, dens=.4)
        for v, zz in ((-.82, 0), (-.28, 0), (.28, 0), (.82, 0)):
            d = (.80, .22 * v, -.62); n_ = ln(d); d = tuple(k / n_ for k in d); u_ = (0, 1, 0); w_ = crs(d, u_); C = (.93, v, h - .08); P = lambda s, t, o: tuple(C[k] + u_[k] * s * .21 + w_[k] * t * .16 + d[k] * o for k in range(3)); q('glow', [P(-1, -1, .05), P(1, -1, .05), P(1, 1, .05), P(-1, 1, .05)], d, (*c, 2.2), dens=0)
            for A_ in (((-1.1, -1.1), (1.1, -1.1)), ((1.1, -1.1), (1.1, 1.1)), ((1.1, 1.1), (-1.1, 1.1)), ((-1.1, 1.1), (-1.1, -1.1))): q('metal', [P(*A_[0], -.06), P(*A_[1], -.06), P(*A_[1], .055), P(*A_[0], .055)], tuple(u_[k] * (A_[0][0] + A_[1][0]) + w_[k] * (A_[0][1] + A_[1][1]) for k in range(3)), GRF, dens=.4)
            q('metal', [P(-1.1, -1.1, -.06), P(1.1, -1.1, -.06), P(1.1, 1.1, -.06), P(-1.1, 1.1, -.06)], tuple(-k for k in d), GRF, dens=.4)
        light((1.15, 0, h - .15), (.80, 0, -.62), .4, 1.9, c, moc * 1.9)
MASZ = [(-174.0, 1312.6, .18), (-146.8, 1332.4, pi - .25), (-162.4, 1347.4, -1.15), (-150.6, 1292.6, 1.7)]
for x, y, a in MASZ: maszt(x, y, a, moc=1700 if y > 1340 or y < 1305 else 2300)
light((-154, 1328.7, _zp + 9.3), (0, -.18, -1), .5, .5, (.95, .98, 1), 1500); light((-154, 1315.5, _zp + 8.2), (0, .15, -1), .8, .3, (.95, .98, 1), 500); light((-154.4, 1326.9, _zp + .5), None, .12, .12, (1, .93, .80), 60)
# ================= drobiazgi =================
def paleta(x, y, a, z=None):
    with ramka(x, y, G(x, y) if z is None else z, a):
        k = DR(); [deska(-.6, .6, v - .05, v + .05, 0, .10, k) for v in (-.35, 0, .35)]; [deska(-.60 + i * .2, -.60 + i * .2 + .145, -.4, .4, .10, .125, tuple(v * los.uniform(.9, 1.2) for v in k), os='y') for i in range(6)]
def worki(x, y, a, n=5, kol=(1.1, 1.06, .95)):
    paleta(x, y, a)
    with ramka(x, y, G(x, y) + .125, a):
        for j in range(n):
            for i, v in ((0, -.2), (1, -.2), (0, .2), (1, .2)):
                u = -.29 + i * .58; z = j * .115; d = los.uniform(-.02, .02); k = tuple(c * los.uniform(.92, 1.05) for c in kol); X0_, X1_, Y0_, Y1_ = u - .28 + d, u + .28 + d, v - .19, v + .19; e = .05
                q('plaster', [(X0_ + e, Y0_ + e, z + .115), (X1_ - e, Y0_ + e, z + .115), (X1_ - e, Y1_ - e, z + .115), (X0_ + e, Y1_ - e, z + .115)], (0, 0, 1), k, dens=.8)
                for P_, n_ in (([(X0_, Y0_, z + .055), (X1_, Y0_, z + .055), (X1_ - e, Y0_ + e, z + .115), (X0_ + e, Y0_ + e, z + .115)], (0, -.8, .5)), ([(X0_, Y1_, z + .055), (X1_, Y1_, z + .055), (X1_ - e, Y1_ - e, z + .115), (X0_ + e, Y1_ - e, z + .115)], (0, .8, .5)), ([(X0_, Y0_, z + .055), (X0_, Y1_, z + .055), (X0_ + e, Y1_ - e, z + .115), (X0_ + e, Y0_ + e, z + .115)], (-.8, 0, .5)), ([(X1_, Y0_, z + .055), (X1_, Y1_, z + .055), (X1_ - e, Y1_ - e, z + .115), (X1_ - e, Y0_ + e, z + .115)], (.8, 0, .5))): q('plaster', P_, n_, k, dens=.6); q('plaster', [(*P_[0][:2], z), (*P_[1][:2], z), P_[1], P_[0]], n_, tuple(c * .8 for c in k), dens=.5)
def ibc(x, y, a, poz=.6, kol=(1.35, 1.36, 1.34)):
    """zbiornik tysiąclitrowy w klatce na palecie"""
    paleta(x, y, a)
    with ramka(x, y, G(x, y) + .13, a):
        box('plaster', -.56, .56, -.46, .46, .02, poz, tuple(v * .72 for v in kol), 'du', dens=.8); box('plaster', -.56, .56, -.46, .46, poz, 1.0, kol, 'd', dens=.8); tube('plaster', [(0, 0, 1.0), (0, 0, 1.06)], .11, (.7, .05, .04), 12, .4); tarcza('plaster', 0, 0, 1.06, .11, (.7, .05, .04), 12, .4)
        for z in (.04, .26, .5, .74, .98): tube('metal', [(-.60, -.50, z), (.60, -.50, z), (.60, .50, z), (-.60, .50, z), (-.60, -.50, z)], .011, STA, 5, .3)
        for u in np.linspace(-.6, .6, 6): [tube('metal', [(u, v, .02), (u, v, 1.0)], .010, STA, 5, .3) for v in (-.5, .5)]
        for v in np.linspace(-.3, .3, 4): [tube('metal', [(u, v, .02), (u, v, 1.0)], .010, STA, 5, .3) for u in (-.6, .6)]
        tube('plaster', [(-.58, 0, .10), (-.70, 0, .10)], .04, (.7, .05, .04), 8, .3)
def beczka(x, y, kol, z=None):
    z = G(x, y) if z is None else z; tube('metal', [(x, y, z), (x, y, z + .29), (x, y, z + .30), (x, y, z + .32), (x, y, z + .58), (x, y, z + .60), (x, y, z + .62), (x, y, z + .88)], [.29, .29, .305, .29, .29, .305, .29, .29], kol, 16, .6); tarcza('metal', x, y, z + .865, .28, tuple(v * .85 for v in kol), 16, .5)
for x, y, a in ((-173.6, 1323.6, .05), (-173.5, 1325.1, -.04), (-173.7, 1326.6, .02), (-172.4, 1325.4, .1)): ibc(x, y, a, los.uniform(.3, .85))
worki(-149.0, 1343.2, .1, 6); worki(-150.6, 1343.4, .0, 6); worki(-152.2, 1343.1, -.06, 3); worki(-150.2, 1345.0, .04, 5, (.95, .80, .60)); [paleta(-147.2, 1344.6, .2, G(-147.2, 1344.6) + j * .13) for j in range(5)]; paleta(-157.4, 1339.2, .7); paleta(-161.4, 1296.0, .3)
for x, y, k in ((-167.6, 1310.6, (.10, .24, .62)), (-168.2, 1310.9, (.10, .24, .62)), (-167.8, 1311.3, (.75, .10, .05)), (-174.0, 1314.3, (.10, .30, .22)), (-173.4, 1314.4, (.75, .10, .05))): beczka(x, y, k)
def skrzynia(x, y, a, L, W, H, kol, z=None):
    with ramka(x, y, G(x, y) if z is None else z, a): box('metal', -L / 2, L / 2, -W / 2, W / 2, .02, H, kol, 'd', dens=.8); box('metal', -L / 2 - .012, L / 2 + .012, -W / 2 - .012, W / 2 + .012, H, H + .04, tuple(v * .8 for v in kol), dens=.6); [box('metal', u - .04, u + .04, -W / 2 - .03, -W / 2, H - .10, H + .02, STA, dens=.2) for u in (-L * .3, L * .3)]
skrzynia(-150.2, 1331.0, .1, 1.1, .5, .5, (.75, .06, .03), _zp + .13); skrzynia(-151.6, 1331.0, -.1, .6, .32, .28, (.05, .22, .5), _zp + .13); skrzynia(-158.2, 1312.0, 1.5, 1.3, .55, .55, GRF, _zp + .13); skrzynia(-170.4, 1292.4, .0, 1.2, .5, .6, (.4, .42, .44))
with ramka(-158.0, 1329.6, _zp + .13, .1):      # stół z imadłem do żerdzi
    box('metal', -.7, .7, -.35, .35, .80, .85, (.4, .34, .3), dens=.7); [box('metal', u - .035, u + .035, v - .035, v + .035, 0, .8, GRF, 'd', dens=.4) for u in (-.62, .62) for v in (-.28, .28)]; box('metal', .2, .48, -.12, .12, .85, 1.05, (.10, .24, .5), dens=.5); box('metal', -.5, -.2, -.1, .1, .85, .95, (.8, .1, .05), dens=.4); tube('metal', [(-.1, -.3, .87), (-.05, .3, .87)], .02, STA, 6, .3)
# deski, kantówki i folia
for i in range(9): x, y = -163.4 + (i % 3) * .24, 1306.4; deska(x, x + .22, 1304.4 + los.uniform(-.1, .1), 1308.2 + los.uniform(-.1, .1), G(x, y) + .03 + (i // 3) * .11, G(x, y) + .13 + (i // 3) * .11, DR(), os='y')
[mata(-168.9 + los.uniform(-.05, .05), 1315.0, pi / 2, 4.6, 1.0, 5, .12, G(-168.9, 1315) + .02 + j * .135) for j in range(4)]
def toaleta(x, y, a, kol=(.05, .22, .55)):
    with ramka(x, y, G(x, y), a):
        box('metal', -.6, .6, -.6, .6, 0, .14, GRF, dens=.5); box('plaster', -.55, .55, -.55, .55, .14, 2.10, kol, 'ud', dens=.9); [box('plaster', u - .03, u + .03, s * .55 - .03, s * .55 + .03, .14, 2.1, tuple(v * 1.5 for v in kol), 'ud', dens=.4) for u in (-.52, -.26, .26, .52) for s in (1,)]; box('plaster', -.40, .40, -.58, -.55, .2, 2.0, (1.1, 1.12, 1.12), 'b', dens=.8); obraz('wc', [(-.2, -.585, 1.5), (.2, -.585, 1.5), (.2, -.585, 1.66), (-.2, -.585, 1.66)], (0, -1, 0)); box('metal', .27, .33, -.61, -.58, 1.0, 1.12, GRF, dens=.3)
        q('plaster', [(-.6, -.6, 2.10), (0, -.6, 2.32), (0, .6, 2.32), (-.6, .6, 2.10)], (-.3, 0, 1), BIA_, dens=.7); q('plaster', [(.6, -.6, 2.10), (0, -.6, 2.32), (0, .6, 2.32), (.6, .6, 2.10)], (.3, 0, 1), BIA_, dens=.7); [q('plaster', [(-.6, s * .6, 2.1), (.6, s * .6, 2.1), (0, s * .6, 2.32), (0, s * .6, 2.32)], (0, s, 0), BIA_, dens=.5) for s in (-1, 1)]; tube('plaster', [(.4, .4, 1.9), (.4, .4, 2.75)], .05, GRF, 8, .3)
toaleta(-160.4, 1292.7, pi); toaleta(-158.7, 1292.7, pi)
def pacholek(x, y, z=None): z = G(x, y) if z is None else z; box('plaster', x - .19, x + .19, y - .19, y + .19, z, z + .035, (.05, .05, .055), 'd', dens=.4); [tube('plaster', [(x, y, z + a), (x, y, z + b)], [.135 - a * .15, .135 - b * .15], k, 12, .5) for a, b, k in ((.035, .30, (1.7, .28, .03)), (.30, .44, (1.6, 1.6, 1.6)), (.44, .56, (1.7, .28, .03)), (.56, .64, (1.6, 1.6, 1.6)), (.64, .72, (1.7, .28, .03)))]
for p in ((-146.4, 1294.9), (-146.4, 1302.4), (-163.4, 1301.4), (-158, 1307.6), (-150.2, 1307.8), (-148.6, 1320)): pacholek(*p)
def tasma(P_, h=.95):
    """słupki z taśmą ostrzegawczą, lekko zwisającą"""
    for p in P_: z = _zp + .13 if PADW.contains(Point(p[:2])) else G(*p); tube('metal', [(*p, z - .1), (*p, z + h + .1)], .018, (1.5, .3, .04), 6, .3); tube('plaster', [(*p, z), (*p, z + .06)], [.16, .13], (.05, .05, .055), 10, .3)
    for a, b in zip(P_, P_[1:]):
        L = math.dist(a, b); m = max(2, int(L / .5)); u0, v0, u1, v1 = ZN['tasma']; n = ((b[1] - a[1]) / L, (a[0] - b[0]) / L, 0); f = lambda t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t); zz = [(_zp + .13 if PADW.contains(Point(p)) else G(*p)) for p in (a, b)]; Z = lambda t: zz[0] + (zz[1] - zz[0]) * t + h - .16 * L / 3 * 4 * t * (1 - t)
        for k in range(m): t0, t1 = k / m, (k + 1) / m; [q('znak', [(*f(t0), Z(t0) - .04), (*f(t1), Z(t1) - .04), (*f(t1), Z(t1) + .04), (*f(t0), Z(t0) + .04)], tuple(s * v for v in n), (1.1, 1.1, 1.1), uv=[(u0, 1 - v1), (u1, 1 - v1), (u1, 1 - v0), (u0, 1 - v0)] if s > 0 else [(u1, 1 - v1), (u0, 1 - v1), (u0, 1 - v0), (u1, 1 - v0)], dens=.4) for s in (-1, 1)]
tasma([(-162.7, 1331.7), (-162.0, 1335.0), (-161.9, 1340.2), (-165.6, 1342.6), (-169.6, 1342.9), (-172.4, 1341.2), (-172.4, 1336.5), (-172.3, 1332.0), (-168, 1331.4)])
znak(-161.4, 1338.6, .2, [('wykop', .62, .72)], 1.0); znak(-158.9, 1332.9, -1.2, [('wykop', .5, .58)], .9)
# ================= ogrodzenie tymczasowe i brama =================
def panel(p0, p1, h=2.0, plachta=False):
    """przęsło ogrodzenia tymczasowego: rama z rur, pręty, betonowe stopy; kładzie się przed motorem"""
    L = math.dist(p0, p1); an = math.atan2(p1[1] - p0[1], p1[0] - p0[0]); z0, z1 = G(*p0), G(*p1); s = (z1 - z0) / L; zz = lambda u: z0 + s * u; OC = (.72, .74, .75)
    with ogrodz(), ramka(p0[0], p0[1], 0, an):
        for u in (.04, L - .04): tube('metal', [(u, 0, zz(u) + .05), (u, 0, zz(u) + h)], .021, OC, 6, .3)
        for h_ in (.18, h): tube('metal', [(.04, 0, zz(0) + h_), (L - .04, 0, zz(L) + h_)], .021, OC, 6, .3)
        for h_ in np.linspace(.42, h - .24, 7): tube('metal', [(.04, 0, zz(0) + h_), (L - .04, 0, zz(L) + h_)], .0045, OC, 3, .12)
        for u in np.arange(.16, L - .06, .115): u = float(u); w = .0032; [q('metal', [(u - w, o, zz(u) + .18), (u + w, o, zz(u) + .18), (u + w, o, zz(u) + h), (u - w, o, zz(u) + h)], (0, n, 0), OC, dens=.10) for n, o in ((-1, -.003), (1, .003))]
        if plachta: [q('metal', [(u, n * .012, zz(u) + .25), (u + L / 4, n * .012, zz(u + L / 4) + .25), (u + L / 4, n * .012, zz(u + L / 4) + h - .05), (u, n * .012, zz(u) + h - .05)], (0, n, 0), tuple(v * los.uniform(.9, 1.1) for v in (.12, .26, .16)), dens=.7) for u in np.linspace(0, L * .75, 4) for n in (-1, 1)]
    with ramka(p0[0], p0[1], z0, an): box('plaster', -.12, .12, -.36, .36, -.02, .13, (.92, .90, .86), 'd', dens=.5)
Rg = [(-145.3, 1302.9), (-145.3, 1349), (-175.1, 1349), (-175.1, 1291), (-145.3, 1291), (-145.3, 1294.4)]; np_ = 0
for a, b in zip(Rg, Rg[1:]):
    L = math.dist(a, b); m = round(L / 3.45)
    for k in range(m): f = lambda t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t); panel(f(k / m + .0), f((k + 1) / m), plachta=a[0] == b[0] == -175.1 and k % 5 < 3); np_ += 1
for p, a in (((-145.45, 1294.4), -2.95), ((-145.45, 1302.9), 2.95)):      # otwarta brama: dwa skrzydła
    panel(p, (p[0] + 4.1 * cos(a), p[1] + 4.1 * sin(a)))
def tablice(x, y, a, lista, nogi=True):
    """tablica na dwóch słupkach; a = kierunek lica"""
    with ramka(x, y, G(x, y), a):
        o = 0
        for n_, w, h_, z_ in lista:
            obraz(n_, [(.035, o, z_), (.035, o + w, z_), (.035, o + w, z_ + h_), (.035, o, z_ + h_)], (1, 0, 0)); box('metal', .0, .03, o, o + w, z_, z_ + h_, STA, dens=.4); [box('deck', -.08, 0, u - .04, u + .04, -.3, z_ + h_ + .05, DR(), 'd', dens=.5) for u in (o + .15, o + w - .15)] if nogi else None; o += w + .25
tablice(-145.2, 1303.4, 0, [('tablica', 1.75, 1.25, .95), ('wstep', .62, .81, 1.3), ('kask', .62, .81, 1.3)], False); light((-143.4, 1305, G(-145, 1305) + 3.0), (-.8, 0, -.45), .3, .3, (1, .9, .72), 420); light((-145.5, 1294.6, G(-146, 1294) + 4.4), (.55, .45, -.75), .3, .3, (.95, .98, 1), 900); light((-145.5, 1302.7, G(-146, 1303) + 4.4), (.5, -.35, -.75), .3, .3, (.95, .98, 1), 700)
for y_, a_ in ((1294.4, .54), (1302.9, -.54)):      # naświetlacze na słupach bramy
    with ramka(-145.35, y_, G(-145.4, y_), a_): tube('metal', [(0, 0, 0), (0, 0, 4.55)], .045, STA, 8, .4); box('metal', .02, .16, -.17, .17, 4.36, 4.60, GRF, dens=.4); q('glow', [(.17, -.15, 4.38), (.13, -.15, 4.36), (.13, .15, 4.36), (.17, .15, 4.38)], (.3, 0, -1), (.95, .98, 1, 1.7), dens=0); q('glow', [(.162, -.15, 4.38), (.162, .15, 4.38), (.162, .15, 4.58), (.162, -.15, 4.58)], (1, 0, 0), (.95, .98, 1, 1.7), dens=0)
[tablice(x, y, a, [('wstep', .56, .73, 1.05)], False) for x, y, a in ((-145.2, 1322, 0), (-145.2, 1341, 0), (-160, 1290.9, -pi / 2), (-175.2, 1330, pi))]
# ================= drzewa i zarośla dookoła =================
las = random.Random(77); D_L = unary_union([PLAC.buffer(3.4), DROGA.buffer(3.6)]); PN = []
for _ in range(3000):
    x, y = las.uniform(-217.5, -146.8), las.uniform(1191.5, 1356.5); p = Point(x, y)
    if D_L.contains(p) or any(math.dist((x, y), k) < 3.5 for k in PN) or len(PN) > 135: continue
    PN.append((x, y)); r = las.random()
    if r < .46: swierk(x, y, G(x, y), las.uniform(6.5, 11.5))
    else: drzewo(x, y, G(x, y), las.uniform(6.5, 10.5), 18)
for _ in range(130):
    x, y = las.uniform(-217.4, -147), las.uniform(1192, 1356); p = Point(x, y)
    if D_L.buffer(-1.2).contains(p): continue
    krzak(x, y, las.uniform(.5, .95), las.uniform(.7, 1.4), [(.62, .80, .42), (.52, .70, .36), (.70, .78, .40)], 14, None, .20)
print('plac', len(Q), 'przęsła', np_, 'drzewa', len(PN), flush=True)
# ================= wiertnica, koparka, auta i ludzie: w grze osobne modele, tu tylko cień =================
@zaslona
def cienie():
    z = _zp + .13
    with ramka(ox, oy, z, pi):      # przód wiertnicy na południe
        box('metal', -1.2, 1.2, 8.05, 10.2, .7, 3.0, (.75, .75, .75), dens=.3); box('metal', -1.2, 1.2, -.6, 8.0, .95, 1.12, GRF, dens=.3); box('metal', -1.13, 1.13, 5.3, 7.8, 1.12, 2.8, (.7, .4, .03), dens=.3); box('metal', -.9, 1.1, 4.3, 5.2, 1.1, 2.1, GRF, dens=.3); [box('metal', s * 1.05 - .15, s * 1.05 + .15, y - .5, y + .5, 0, 1, (.02, .02, .02), dens=.3) for s in (-1, 1) for y in (8.87, 3.4, 2.05)]; [box('metal', s * .37 - .05, s * .37 + .05, .52 + t * .3 - .05, .52 + t * .3 + .05, 1, 13.1, (.7, .4, .03), dens=.3) for s in (-1, 1) for t in (-1, 1)]; [box('metal', s * 1.47 - .1, s * 1.47 + .1, y - .1, y + .1, 0, 1.7, STA, dens=.3) for s in (-1, 1) for y in (7.93, 1.17)]; box('metal', -1, 1, -1.5, -.4, .97, 1.0, GRF, dens=.3)
cienie()
def model(t, x, y, z, a): OBI.append(dict(t=t, p=[round(x, 3), round(y, 3), round(z, 3)], a=round(a, 4), c=[1, 1, 1]))
WZ_ = lambda x, y, a, dx, dy: (x + dx * cos(a) - dy * sin(a), y + dx * sin(a) + dy * cos(a)); wx, wy = WZ_(ox, oy, pi, 0, 5.15); model('wiert', wx, wy, _zp + .12, -pi / 2)      # przód modelu w stronę południa
model('koparka', -160.6, 1342.6, G(-160.6, 1342.6), .55)
zaparkuj(-164.8, 1297.0, .06, 'suv', (.12, .13, .14)); zaparkuj(-153.2, 1293.2, .04, 'touareg', (.010, .012, .018)); OBI[:] = [dict(o, p=[round(KX - o['p'][0], 3), round(KY - o['p'][1], 3), o['p'][2]], a=round(o['a'] + pi, 4)) for o in OBI]
# ================= jazda =================
OBSZ = _TER.difference(_T(unary_union([STW.buffer(.35), DOL.buffer(-.4), HALD])))
NAWY = [(_T(PIASEK), 1), (_T(unary_union([PADW, DROGA, sbox(-163.2, 1300, -158.6, 1312)])), 4)]; KOR_ = PODJ = Polygon(); CZYSTE = _T(LineString([(-145, 1298.6), (-156, 1298.8), (-160.4, 1302), (-160.4, 1307)])).buffer(1.6)
FR[:] = [0, 0, 0, 1, 0]; g1, TER = _g1, _TER; SO = list(np.linspace(6, TRASA.length - 26, 22)); SZER = lambda s: 12; WODA = Polygon(); ZAL = __import__('json').loads((TU / 'odwiert_zaloga.json').read_text())
for o in ZAL:      # załoga zapisana w układzie placu
    o['a'] = round(o['a'] + pi, 4)
    if 'p' in o: o['p'] = [round(KX - o['p'][0], 2), round(KY - o['p'][1], 2)]
    if 'trasa' in o: o['trasa'] = [[round(KX - v[0], 2), round(KY - v[1], 2), *v[2:]] for v in o['trasa']]
MAPA = [XG[0], YG[0], XG[1], YG[1]]; META = dict(miejsce=['Odwiert', [-205.6, 1271.4, round(pi / 2, 3)]], odwiert=dict(x=KX - ox, y=round(_zp, 3), z=-(KY - oy), obrot=1, zaloga=ZAL)); NAPISY = [('Odwiert', -186, 1250, 0, 9)]
