# Dom obok Pogodnej 5 (na rogu Pogodnej i Wiosennej) według zdjęć: biały tynk, grafitowy dach i stolarka, taras, ogród, a za szybami prawdziwe wnętrze. Nakładka na sektor pogodna; miejsce robi szwagier_sektor.py.
# Układ działki: u na zachód wzdłuż ulicy od narożnika Pogodnej 5, d w stronę ulicy. Układ domu: a na zachód wzdłuż elewacji frontowej, b w głąb działki, z od podłogi parteru.
XG, YG = (-388, -346), (1230, 1274); U5 = np.array((-333.9, 1248.2)); FX = np.array((-.3333, -.9428)); FY = np.array((.9428, -.3333)); hx = lambda u, d: tuple(U5 - FY * u - FX * d); OKR = lambda *r: Polygon([hx(*p) for p in r])
ODZ = OKR((20.05, 4.15), (49.6, 4.15), (49.6, -17.2), (20.05, -17.2)).union(OKR((15.55, 3.45), (20.1, 3.45), (20.1, 4.15), (15.55, 4.15)))      # działka: poza nią gra i siatka należą do sektora pogodna
W, G, ZF = 15.0, 9.4, 23.74; U0, D0 = 24.4, -.25; dom_ = lambda a, b: hx(U0 + a, D0 - b); OD = lambda *r: Polygon([dom_(*p) for p in r]); REC = (7.4, 11.2, 1.5)
DOM = OD((0, 0), (W, 0), (W, G), (0, G)); SP5 = DOM.centroid; TRASA = LineString([hx(*p) for p in ((22, -10), (22.2, 0), (24, 4.5), (36, 5.2), (43, 1.5), (45, -5), (43, -11.6), (38, -12.2), (25, -12.4))])
_P = json.load(open(A / 'pogodna.json')); _t = _P['teren']; _gr = np.frombuffer(zlib.decompress(base64.b64decode(_P['grunt'])), 'u1'); _n = _t['nx'] * _t['ny']; _H = (np.cumsum((_gr[:_n].astype(int) + (_gr[_n:2 * _n].astype(int) << 8)).reshape(_t['ny'], _t['nx']), 1) & 65535) / 200 - 5
def SZWY(X, Y, z, w):      # na granicy ten sam teren co wokół, więc nie ma progu; w środku wygładzony, żeby niskie światło nie rysowało trójkątów na podjeździe
    from scipy.ndimage import gaussian_filter
    X, Y = np.asarray(X, float), np.asarray(Y, float); c = [(Y - _t['y']) / 2, (X - _t['x']) / 2]; h = map_coordinates(_H, c, order=1, mode='nearest'); global _HS
    if '_HS' not in globals(): _HS = gaussian_filter(_H, 1.6)
    k = np.clip(shapely.distance(ODZ.exterior, shapely.points(X, Y)) / 2.2, 0, 1) * shapely.contains_xy(ODZ, X, Y); k = k * k * (3 - 2 * k); return h * (1 - k) + map_coordinates(_HS, c, order=3, mode='nearest') * k
TAR = (W, W + 3.5, 3.1, 9.75); TARP = OD((TAR[0], TAR[2]), (TAR[1], TAR[2]), (TAR[1], TAR[3]), (TAR[0], TAR[3]))
PLASKO += [(DOM.buffer(.5), lambda X, Y: 23.47 + .014 * np.clip(-((np.asarray(X) - dom_(0, 0)[0]) * -FX[0] + (np.asarray(Y) - dom_(0, 0)[1]) * -FX[1]), 0, G), 2.3), (TARP, ZF - .09, .5)]
def ZNAKI():
    """arkusz: dębowa podłoga, dąb na meble, dywan, obraz"""
    from scipy.ndimage import gaussian_filter as gf
    lw = np.random.default_rng(5)
    def deski(w, h, rz, dl, c0, sp=.55):
        o = np.zeros((h, w, 3)); hr = h // rz
        for r in range(rz):
            x = -int(lw.integers(0, dl))
            while x < w:
                l = int(dl * lw.uniform(.75, 1.25)); n1 = gf(lw.standard_normal((hr, l)), (1.1, 70)); n1 /= n1.std(); n2 = gf(lw.standard_normal((hr, l)), (.6, 11)); n2 /= n2.std(); g_ = 1 + lw.uniform(-.09, .09) + .055 * n1 + .03 * n2; c = np.array(c0) * (1 + np.array((.03, 0, -.05)) * lw.uniform(-1, 1)); t = g_[..., None] * c; t[:1] *= sp; t[:, :1] *= sp; a, b = max(0, x), min(w, x + l)
                if b > a: o[r * hr:(r + 1) * hr, a:b] = t[:, a - x:b - x]
                x += l
        return Image.fromarray((np.clip(o, 0, 1) * 255).astype('u1'))
    _wstaw('dab', deski(1000, 480, 8, 420, (.74, .56, .33))); _wstaw('mebel', deski(440, 220, 1, 2000, (.80, .60, .34), 1)); _wstaw('blat', deski(440, 220, 4, 380, (.78, .58, .33), .8))
    s = gf(lw.standard_normal((300, 420)), 1.2); s /= s.std(); k = np.clip(.50 + .05 * s, 0, 1); k[:, ::14] *= .93; _wstaw('dywan', Image.fromarray((k[..., None] * np.array((235, 232, 226))).astype('u1')))
    im, d = _im(200, 270, (236, 234, 228)); [d.ellipse(e, fill=c) for e, c in (((30, 40, 130, 140), (196, 150, 104)), ((80, 110, 175, 215), (74, 96, 92)), ((45, 165, 105, 235), (214, 186, 140)))]; _wstaw('grafika', im)
    im, d = _im(200, 60, (150, 152, 154)); [d.rectangle([x, 0, x + 2, 60], fill=(96, 98, 100)) for x in range(0, 200, 9)]; _wstaw('zaluzja', im)
# ==== SCENA
from math import sin, cos, pi
for m_ in ('tynk', 'szyba'): MATS.append(m_)
LIT.append('tynk'); TILE['tynk'] = 4; HOST = set(); los = random.Random(12); DACH = (.125, .140, .1681); KD = math.atan2(-FY[1], -FY[0]); G_ = lambda x, y, d=0: g1(x, y) + d
BIEL, GRAF, CZARNY, SOFIT, OSC = (1.30, 1.29, 1.24), (.125, .140, .168), (.035, .036, .040), (.095, .106, .128), (1.22, 1.21, 1.17)
DOSW = []; UK = lambda: ramka(*dom_(0, 0), ZF, KD); PT = 40; TG = math.tan(math.radians(PT)); ZK = 4.25; sof = lambda b: ZK + TG * min(b, G - b)
SC = dict(N=(lambda s, z, o: (s, -o, z), (0, -1, 0), W), S=(lambda s, z, o: (s, G + o, z), (0, 1, 0), W), E=(lambda s, z, o: (-o, s, z), (-1, 0, 0), G), Z=(lambda s, z, o: (W + o, s, z), (1, 0, 0), G)); GR = .42
OBJ, INNE, MEB, OTW = {}, {}, [], []      # OBJ: czworokąt -> rzecz, którą gra rusza osobno; INNE: czworokąt -> materiał tylko w grze (światło wypala się po staremu); MEB, OTW: opis rzeczy i otworów okiennych
class mebel:
    """wszystko w środku to jedna ruchoma rzecz: masa względem motoru, kąt osi x w bieżącym układzie, z = całość złożona z kawałków, na które się łamie"""
    def __init__(s, id_, m, kat=0., z=None): s.a = (id_, m, kat, z)
    def __enter__(s): s.n = len(Q)
    def __exit__(s, *a):
        id_, m, kat, z = s.a; k = math.atan2(FR[4], FR[3]) + kat; c, d = cos(k), sin(k); P_ = np.array([p for i in range(s.n, len(Q)) for p in Q[i][1]]); OBJ.update({i: id_ for i in range(s.n, len(Q))}); U_ = np.stack([P_[:, 0] * c + P_[:, 1] * d, -P_[:, 0] * d + P_[:, 1] * c, P_[:, 2]], -1); lo, hi = U_.min(0), U_.max(0); s_ = (lo + hi) / 2
        MEB.append(dict(id=id_, m=m, a=round(math.degrees(k), 3), p=[round(float(v), 4) for v in (s_[0] * c - s_[1] * d, lo[2], -(s_[0] * d + s_[1] * c))], pol=[round(float(max(v, .004)), 4) for v in ((hi[0] - lo[0]) / 2, (hi[2] - lo[2]) / 2, (hi[1] - lo[1]) / 2)], **(dict(z=z) if z else {})))
class gietkie:
    """drzewo albo tuja, która kładzie się przed motorem: ugina się całe wokół podstawy (x, y)"""
    def __init__(s, x, y): s.b = (x, y, g1(x, y))
    def __enter__(s): s.n = len(Q)
    def __exit__(s, *a):
        for i in range(s.n, len(Q)): INNE[i] = dict(lisc='krzew', grass='ggrass', metal='gmetal')[Q[i][0]]; PODST[i] = s.b
def bx(F, mat, s0, s1, z0, z1, o0, o1, col, skip='', dens=.8): p, r = F(s0, z0, o0), F(s1, z1, o1); box(mat, min(p[0], r[0]), max(p[0], r[0]), min(p[1], r[1]), max(p[1], r[1]), z0, z1, col, skip, dens)
def lico(F, n, L, top, otw, z0, mat, col, o=0., dens=1., s_0=0., zal=()):
    """płaszczyzna ściany z otworami (s0, s1, z0, z1); top(s) = góra"""
    S_ = sorted({s_0, L, *zal, *[min(max(v, s_0), L) for k in otw for v in k[:2]]}); S_ = [s for a, b in zip(S_, S_[1:]) for s in np.linspace(a, b, max(1, round((b - a) / 2.6)) + 1)[:-1]] + [S_[-1]]
    for a, b in zip(S_, S_[1:]):
        if b - a < 1e-4: continue
        m = (a + b) / 2; z = z0
        for k in sorted([k for k in otw if k[0] < m < k[1]], key=lambda k: k[2]):
            if k[2] - z > 1e-3: q(mat, [F(a, z, o), F(b, z, o), F(b, k[2], o), F(a, k[2], o)], n, col, dens=dens)
            z = k[3]
        ta, tb = top(a), top(b); zz = min(ta, tb)
        if zz - z > 3.2: q(mat, [F(a, z, o), F(b, z, o), F(b, z + 2.4, o), F(a, z + 2.4, o)], n, col, dens=dens); z += 2.4
        if max(ta, tb) - z > 1e-3: q(mat, [F(a, z, o), F(b, z, o), F(b, tb, o), F(a, ta, o)], n, col, dens=dens)
def oscieza(F, s0, s1, z0, z1, gl, mat='tynk', col=BIEL, bok='lp', od=0.):
    c = F((s0 + s1) / 2, (z0 + z1) / 2, 0)
    for k, P_ in (('l', [(s0, z0), (s0, z1)]), ('p', [(s1, z0), (s1, z1)]), ('g', [(s0, z1), (s1, z1)]), ('d', [(s0, z0), (s1, z0)])):
        if k in 'lp' and k not in bok: continue
        (sa, za), (sb, zb) = P_; p = [F(sa, za, -od), F(sb, zb, -od), F(sb, zb, -gl), F(sa, za, -gl)]; m = np.mean(p, 0); q(mat, p, tuple((np.array(F((s0 + s1) / 2, (z0 + z1) / 2, -(gl + od) / 2)) - m)), col, dens=1.0)
def tafla(F, n, s0, s1, z0, z1, o): q('szyba', [F(s0, z0, o), F(s1, z0, o), F(s1, z1, o), F(s0, z1, o)], n, (1, 1, 1), [(0, 0), (1, 0), (1, 1), (0, 1)], dens=0)
def okno(F, n, s0, s1, z0, z1, pol=1, o=-.19, r=.065, sk=.055, skrz=True, klam=None):
    """grafitowa rama, słupki, skrzydła i przezroczysta tafla"""
    for a in ((s0, s0 + r), (s1 - r, s1)): bx(F, 'metal', *a, z0, z1, o - .08, o, GRAF)
    for z in ((z0, z0 + r), (z1 - r, z1)): bx(F, 'metal', s0 + r, s1 - r, *z, o - .08, o, GRAF)
    A_ = s0 + r; B_ = s1 - r; par = z0 < 2.6; nr = len(OTW); (p_, r_) = F(s0, 0, 0), F(s1, 0, 0); m_ = fp(F((s0 + s1) / 2, (z0 + z1) / 2, o - .03)); w_ = fn(n); par and OTW.append(dict(ab=[round(float(v), 3) for v in (*p_[:2], *r_[:2])], z=[z0, z1], n=[round(w_[0], 4), round(-w_[1], 4)], sz=[], ra=[]))
    for k in range(pol):
        a, b = A_ + (B_ - A_) * k / pol, A_ + (B_ - A_) * (k + 1) / pol; e = sk if skrz else 0; kat = math.atan2(F(1, 0, 0)[1] - F(0, 0, 0)[1], F(1, 0, 0)[0] - F(0, 0, 0)[0])
        if skrz:
            with mebel(f'r{nr}.{k}', .5, kat) if par else ramka(0, 0):
                for u in ((a, a + e), (b - e, b)): bx(F, 'metal', *u, z0 + r, z1 - r, o - .07, o + .015, GRAF)
                for z in ((z0 + r, z0 + r + e), (z1 - r - e, z1 - r)): bx(F, 'metal', a + e, b - e, *z, o - .07, o + .015, GRAF)
            par and OTW[-1]['ra'].append(f'r{nr}.{k}')
        if par:
            with mebel(f's{nr}.{k}', .2, kat): tafla(F, n, a + e, b - e, z0 + r + e, z1 - r - e, o - .03); OTW[-1]['sz'].append(f's{nr}.{k}')
        else: tafla(F, n, a + e, b - e, z0 + r + e, z1 - r - e, o - .03)
def balustrada(F, s0, s1, z, h=1.02):
    s0, s1 = s0 - .13, s1 + .13; o0, o1 = .075, .115
    for zz, g in ((z + .02, .035), (z + h - .13, .025), (z + h, .04)): bx(F, 'metal', s0, s1, zz, zz + g, o0, o1, GRAF, dens=.5)
    for s in (s0, s1 - .035): bx(F, 'metal', s, s + .035, z + .02, z + h, o0, o1, GRAF, dens=.5); [bx(F, 'metal', s + .005, s + .03, zz, zz + .03, 0, o0, GRAF, dens=.3) for zz in (z + .1, z + h - .1)]
    n = round((s1 - s0) / .115); [bx(F, 'metal', s0 + (s1 - s0) * k / n - .006, s0 + (s1 - s0) * k / n + .006, z + .05, z + h - .12, o0 + .012, o1 - .012, GRAF, 'ud', .4) for k in range(1, n)]
def dbx(n, x0, x1, y0, y1, z0, z1, col=(1, 1, 1), skip='', dens=1., m=1.6):
    """deska albo korpus z rysunkiem drewna z arkusza"""
    u0, v0, u1, v1 = ZN[n]; F_ = {'l': ([(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)], (-1, 0, 0)), 'r': ([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], (1, 0, 0)), 'f': ([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], (0, -1, 0)), 'b': ([(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], (0, 1, 0)), 'd': ([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], (0, 0, -1)), 'u': ([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], (0, 0, 1))}
    for k, (p, nn) in F_.items():
        if k in skip: continue
        L1, L2 = ln(sub(p[1], p[0])), ln(sub(p[3], p[0])); dl = L1 >= L2; fu, fv = min(1, max(L1, L2) / m), min(1, min(L1, L2) / (m / 2)); a, b = los.random() * (1 - fu), los.random() * (1 - fv); T_ = [(0, 0), (1, 0), (1, 1), (0, 1)] if dl else [(0, 0), (0, 1), (1, 1), (1, 0)]; q('znak', p, nn, col, uv=[(u0 + (u1 - u0) * (a + fu * s), 1 - (v0 + (v1 - v0) * (b + fv * t))) for s, t in T_], dens=dens)
def podloga(x0, x1, y0, y1, z, dens=.9):      # klepki biegną wzdłuż domu
    u0, v0, u1, v1 = ZN['dab']; n, m = max(1, math.ceil((x1 - x0) / 2.9)), max(1, math.ceil((y1 - y0) / 1.4))
    for i in range(n):
        for j in range(m): a, b, c, d = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n, y0 + (y1 - y0) * j / m, y0 + (y1 - y0) * (j + 1) / m; fu, fv = (b - a) / 2.9, (d - c) / 1.4; q('znak', [(a, c, z), (b, c, z), (b, d, z), (a, d, z)], (0, 0, 1), (.95, .95, .95), uv=[(u0 + (u1 - u0) * s * fu, 1 - (v0 + (v1 - v0) * t * fv)) for s, t in ((0, 0), (1, 0), (1, 1), (0, 1))], dens=dens)
def pl(mat, p, n, col, dens=.6): q(mat, p, n, col, dens=dens)
def pokoj(x0, x1, y0, y1, z0, z1, col=OSC, bez='', dn=.7, pod=True, dz_=None):
    """wewnętrzne powierzchnie pokoju; bez = pominięte ściany (l, r, f, b), sufit płaski"""
    for k, p, n in (('l', [(x0, y0), (x0, y1)], (1, 0, 0)), ('r', [(x1, y0), (x1, y1)], (-1, 0, 0)), ('f', [(x0, y0), (x1, y0)], (0, 1, 0)), ('b', [(x0, y1), (x1, y1)], (0, -1, 0))):
        if k not in bez: q('tynk', [(*p[0], z0), (*p[1], z0), (*p[1], z1), (*p[0], z1)], n, col, dens=dn)
    q('tynk', [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], (0, 0, -1), col, dens=dn); pod and podloga(x0, x1, y0, y1, z0)
# ================= otwory =================
OKG = (13.05, 2.3, .72, 2.28)      # okno narożne: od a = 13,05 do narożnika i 2,3 m szczytu
ON = [(1.05, 6.05, -.6, 2.08), (REC[0], REC[1], -.6, 2.55), (OKG[0], W, OKG[2], OKG[3])]; OS_ = [(W - 3.9, W - 1.3, .02, 2.30), (W - 8.0, W - 6.65, 1.02, 2.28), (1.85, 2.8, -.02, 2.12)]
OZ = [(0, OKG[1], OKG[2], OKG[3]), (3.75, 4.85, .0, 2.28), (5.75, G - .52, .0, 2.28), (2.15, 3.7, 3.02, 5.28), (5.35, 7.05, 3.02, 5.28)]; OE = [(5.35, 7.0, 3.02, 5.28), (2.15, 3.65, 3.02, 5.28), (3.2, 5.35, 1.28, 2.15)]
with UK():
    # ----- mury zewnętrzne, cokół, folia kubełkowa -----
    for k, O_, top, zal in (('N', ON, lambda s: ZK + .02, ()), ('S', OS_, lambda s: ZK + .02, ()), ('E', OE, lambda s: sof(s) + .02, (G / 2,)), ('Z', OZ, lambda s: sof(s) + .02, (G / 2,))):
        F, n, L = SC[k]; lico(F, n, L, top, O_, -.10, 'tynk', BIEL, dens=1.15, zal=zal)
        lico(F, n, L - .03, lambda s: -.10, [(s[0], s[1], -.6, -.10) for s in O_ if s[2] < -.5], -.6, 'tynk', (.98, .96, .90), -.03, .7, .03); q('metal', [F(0, -.10, 0), F(L, -.10, 0), F(L, -.10, -.03), F(0, -.10, -.03)], (0, 0, -1), (.5, .5, .5), dens=.3)
        for s0, s1, z0, z1 in O_:
            if k == 'N' and s0 == REC[0]: continue
            nar = (k == 'N' and s1 == W) or (k == 'Z' and s0 == 0); oscieza(F, max(s0, .19) if nar and k == 'Z' else s0, W - .19 if nar and k == 'N' else s1, z0, z1, .19, bok=('l' if k == 'N' else 'p') if nar else 'lp'); oscieza(F, max(s0, GR) if nar and k == 'Z' else s0, W - GR if nar and k == 'N' else s1, z0, z1, GR, col=OSC, bok=('l' if k == 'N' else 'p') if nar else 'lp', od=.27) if (k, z0) != ('N', -.6) else None
    F, n, L = SC['E']
    for i in range(12): bx(F, 'metal', G * i / 12, G * (i + 1) / 12, -.62, -.145 - .02 * sin(i * 2.2), -.03, .012, (.05, .052, .058), 'l', .5)
    for s in np.arange(.06, G, .10): bx(F, 'metal', s, s + .035, -.40, -.17, .012, .022, (.085, .088, .095), 'l', .3)
    for s, z in ((3.0, .42), (7.6, .30)): p = F(s, z, 0); tube('metal', [(0, s, z), (-.05, s, z), (-.10, s, z - .03)], .012, (.7, .68, .6), 5, .3); box('metal', -.13, -.05, s - .015, s + .015, z - .02, z + .03, (.62, .5, .2), dens=.3)
    # ----- okna i drzwi -----
    F, n, L = SC['S']; okno(F, n, *OS_[0], 1, r=.085, skrz=False); okno(F, n, *OS_[1], 2); bx(F, 'metal', OS_[1][0] - .04, OS_[1][1] + .04, .99, 1.02, -.19, .05, GRAF)
    s0, s1, z0, z1 = OS_[2]; bx(F, 'metal', s0, s1, z0, z1, -.30, -.19, GRAF); bx(F, 'metal', s0 + .10, s1 - .10, z0 + .06, z1 - .10, -.19, -.175, (.105, .118, .142)); tube('metal', [F(s1 - .16, 1.0, -.175), F(s1 - .16, 1.0, -.12), F(s1 - .28, 1.0, -.12)], .011, (.7, .7, .7), 6, .5); bx(F, 'tynk', s0 - .02, s1 + .02, z0 - .14, z0, -.2, .06, (.8, .8, .78))
    F, n, L = SC['Z']; okno(F, n, *OZ[1], 1, r=.08); okno(F, n, *OZ[2], 2, r=.085, sk=.075); bx(F, 'metal', 6.05, 6.09, .95, 1.17, -.175, -.13, CZARNY)
    for k in (1, 2): bx(F, 'tynk', OZ[k][0], OZ[k][1], -.10, .0, -.2, .015, (1.05, 1.03, .98))
    for k in (3, 4): okno(F, n, *OZ[k], 2); bx(F, 'metal', OZ[k][0] - .04, OZ[k][1] + .04, 2.98, 3.02, -.19, .06, GRAF); balustrada(F, OZ[k][0], OZ[k][1], 3.04)
    F, n, L = SC['E']
    for k in (0, 1): okno(F, n, *OE[k], 2); bx(F, 'metal', OE[k][0] - .04, OE[k][1] + .04, 2.98, 3.02, -.19, .06, GRAF); balustrada(F, OE[k][0], OE[k][1], 3.04)
    okno(F, n, *OE[2], 3); bx(F, 'metal', OE[2][0] - .05, OE[2][1] + .05, 1.24, 1.28, -.19, .06, GRAF)
    # okno narożne: stałe pole od ulicy, słupek w narożniku, dwa skrzydła od ogrodu; parapet w kształcie litery L i dwie białe doniczki
    a0, bk, z0, z1 = OKG; F, n, L = SC['N']; okno(F, n, a0, W - .19, z0, z1, 1, r=.075, skrz=False); F2, n2, _ = SC['Z']; okno(F2, n2, .19, bk, z0, z1, 2, r=.07); box('metal', W - .33, W - .17, .17, .33, z0, z1, GRAF)
    box('metal', a0 - .04, W + .07, -.07, .19, z0 - .035, z0, GRAF); box('metal', W - .19, W + .07, .19, bk + .04, z0 - .035, z0, GRAF)
    # wnęka wejściowa: boki, strop, tylna ściana z drzwiami i małym oknem, posadzka, schodki z bloczków
    r0, r1, rg = REC; q('tynk', [(r0, 0, -.6), (r0, rg, -.6), (r0, rg, 2.55), (r0, 0, 2.55)], (1, 0, 0), BIEL, dens=1.1); q('tynk', [(r1, 0, -.6), (r1, rg, -.6), (r1, rg, 2.55), (r1, 0, 2.55)], (-1, 0, 0), BIEL, dens=1.1); q('tynk', [(r0, 0, 2.55), (r1, 0, 2.55), (r1, rg, 2.55), (r0, rg, 2.55)], (0, 0, -1), BIEL, dens=1.1)
    FR_ = lambda s, z, o: (r0 + s, rg - o, z); OR = [(.55, 1.65, -.04, 2.12), (2.35, 3.15, .92, 1.82)]; lico(FR_, (0, -1, 0), r1 - r0, lambda s: 2.55, OR, -.6, 'tynk', BIEL, dens=1.15); [oscieza(FR_, *o, .16) for o in OR]; okno(FR_, (0, -1, 0), *OR[1], 1, o=-.16); bx(FR_, 'metal', OR[1][0] - .04, OR[1][1] + .04, .88, .92, -.16, .05, GRAF); oscieza(FR_, *OR[1], .36, col=OSC, od=.24)
    s0, s1, z0, z1 = OR[0]; bx(FR_, 'metal', s0, s1, z0, z1, -.28, -.14, GRAF); bx(FR_, 'metal', s0 + .07, s1 - .07, z0 + .03, z1 - .07, -.14, -.12, (.115, .128, .152)); [bx(FR_, 'metal', s0 + .07, s1 - .07, z, z + .008, -.121, -.117, (.05, .055, .065), dens=.3) for z in (.42, .88, 1.34, 1.78)]
    tube('metal', [FR_(s1 - .18, .55, -.12), FR_(s1 - .18, .55, -.06), FR_(s1 - .18, 1.55, -.06), FR_(s1 - .18, 1.55, -.12)], .014, (.72, .73, .74), 7, .6)
    box('paving', r0, r1, .35, rg, -.6, -.05, (.92, .91, .88), 'd', 1.0)
    for i, (x, y, dz) in enumerate(((.25, .0, -.17), (.72, .02, -.165), (1.19, -.01, -.17), (1.66, .015, -.172), (.45, -.32, -.30), (.95, -.34, -.295), (1.45, -.33, -.30))): box('tynk', r0 + x, r0 + x + .46, y, y + .345, -.7, dz + .02, (.80, .79, .76), 'd', .9)
    box('plot' if False else 'metal', r0 + .62, r0 + 1.5, .5, 1.05, -.05, -.03, (.05, .05, .052), 'd', .6); box('metal', r0 + 1.98, r0 + 2.10, rg - .03, rg, 1.25, 1.45, CZARNY, 'b', .5)
    for x in (3.55, r0 + 1.95, 12.15): box('metal', x - .05, x + .05, -.07 if x < r0 or x > r1 else rg - .07, 0 if x < r0 or x > r1 else rg, 2.32, 2.46, CZARNY, 'b', .5)      # kinkiety przy garażu i wejściu
    for x, y in ((3.55, -.07), (12.15, -.07), (r0 + 1.95, rg - .07)): q('glow', [(x - .04, y + .01, 2.318), (x + .04, y + .01, 2.318), (x + .04, y + .06, 2.318), (x - .04, y + .06, 2.318)], (0, 0, -1), (1, .80, .55, 1.3), dens=0); light((x, y - .06, 2.26), None, .05, .05, (1, .76, .48), 95)
    for F, n, s, z, m in ((SC['Z'][0], SC['Z'][1], 5.3, 2.05, 150), (SC['Z'][0], SC['Z'][1], 2.95, 2.05, 60), (SC['S'][0], SC['S'][1], W - 4.6, 2.05, 105), (SC['S'][0], SC['S'][1], 3.4, 2.15, 60)):      # kinkiety od ogrodu
        bx(F, 'metal', s - .05, s + .05, z, z + .15, 0, .08, CZARNY, dens=.5); q('glow', [F(s - .035, z - .002, .012), F(s + .035, z - .002, .012), F(s + .035, z - .002, .07), F(s - .035, z - .002, .07)], (0, 0, -1), (1, .80, .55, 1.3), dens=0); light(F(s, z - .06, .13), None, .05, .05, (1, .76, .48), m)
    # brama garażowa: pięć paneli w głębokim ościeżu
    F, n, L = SC['N']; g0, g1_, _, gz = ON[0]; bx(F, 'tynk', g0, g1_, -.7, -.22, -.42, -.02, (.72, .71, .68), 'd', .8); h_ = (gz + .22) / 5
    h_ = (gz + .04 + .22) / 5      # segmenty wiszą tuż za ścianą i zachodzą na nadproże: gra podnosi je po prowadnicach pod sufit (web/wnetrze.js)
    for i in range(5):
        with mebel(f'bramag.{i}', .5):
            a, b = -.22 + i * h_, -.22 + (i + 1) * h_; bx(F, 'metal', g0 - .04, g1_ + .04, a + .003, b - .003, -.49, -.43, (.120, .134, .160), dens=1.0); bx(F, 'metal', g0 - .04, g1_ + .04, a + h_ / 2 - .004, a + h_ / 2 + .004, -.4305, -.428, (.05, .056, .066), dens=.4)
            bx(F, 'metal', g0 - .035, g1_ + .035, a + .006, b - .006, -.4915, -.489, (.60, .615, .63), dens=1.0)      # od środka blacha jest jasna
            for s in (g0 + .25, (g0 + g1_) / 2, g1_ - .25): bx(F, 'metal', s - .03, s + .03, b - .06, b + .0, -.500, -.489, (.55, .56, .58), dens=.4)      # zawiasy od środka
            if i == 0: bx(F, 'grass', g0 - .04, g1_ + .04, -.235, -.216, -.48, -.44, (.03, .03, .032), dens=.4)      # gumowa uszczelka
    for s in (g0 - .075, g1_ + .05):      # prowadnice z łukiem, silnik i szyna pod sufitem
        bx(F, 'metal', s, s + .025, -.2, 2.02, -.50, -.425, (.62, .63, .65), dens=.5); tube('metal', [(s + .0125, .46 + .30 * (1 - cos(t)), 2.02 + .30 * sin(t)) for t in np.linspace(0, pi / 2, 7)] + [(s + .0125, 3.05, 2.32)], .018, (.62, .63, .65), 5, .5); [box('metal', s, s + .025, y - .015, y + .015, 2.33, 2.5, (.55, .56, .58), dens=.4) for y in (1.4, 2.95)]
    box('metal', 3.53, 3.57, .44, 3.4, 2.40, 2.44, (.55, .56, .58), dens=.4); box('metal', 3.40, 3.70, 3.35, 3.85, 2.33, 2.5, (.10, .105, .115), dens=.6)
    # ----- dach: ukryte połacie zbierają światło, na nich płaskie moduły blachodachówki -----
    OK_, OG = .88, .95; GD = .30; dw = lambda b: sof(b) + GD; hosty = {}; NH = 5
    for st in (0, 1):
        bb = (lambda t: -OK_ + (G / 2 + OK_) * t) if st == 0 else (lambda t: G + OK_ - (G / 2 + OK_) * t); N0 = (0, -sin(math.radians(PT)) if st == 0 else sin(math.radians(PT)), cos(math.radians(PT))); LS = (G / 2 + OK_) / cos(math.radians(PT))
        wz = lambda b, st=st: ZK + TG * (b if st == 0 else G - b) + GD
        for k in range(NH):
            a, b = -OG + (W + 2 * OG) * k / NH, -OG + (W + 2 * OG) * (k + 1) / NH; P_ = [(a, bb(0), wz(bb(0)) - .02), (b, bb(0), wz(bb(0)) - .02), (b, bb(1), wz(bb(1)) - .02), (a, bb(1), wz(bb(1)) - .02)]; i = len(Q); HOST.add(i); q('metal', P_, N0, GRAF, dens=1.0); hosty[st, k] = (i, math.dist(Q[i][1][0], fp(P_[0])) > .05)
        nr = 20; nk = 46; wk = (W + 2 * OG) / nk
        for r in range(nr):
            for c in range(nk):
                off = .30 * (c % 2) / nr * .5; t0, t1 = max(0, (r - off) / nr), min(1, (r + 1.06 - off) / nr); x0, x1 = -OG + c * wk, -OG + (c + 1) * wk - .004; kh = min(NH - 1, int((c + .5) / nk * NH)); hi, od = hosty[st, kh]; s0, s1 = [(x + OG) / (W + 2 * OG) * NH - kh for x in (x0, x1)]; s0, s1 = max(0, s0), min(1, s1)
                e = lambda x, t, h: (x, bb(t) + N0[1] * h, wz(bb(t)) + N0[2] * h); w = los.uniform(.90, 1.10); kk = tuple(v * w * 1.12 for v in DACH); H0, H1 = .040, .010
                for P_, ss, nn in (([e(x0, t0, H0), e(x1, t0, H0), e(x1, t1, H1), e(x0, t1, H1)], [(s0, t0), (s1, t0), (s1, t1), (s0, t1)], N0), ([e(x0, t0, -.01), e(x1, t0, -.01), e(x1, t0, H0), e(x0, t0, H0)], [(s0, t0), (s1, t0), (s1, t0), (s0, t0)], (0, N0[1] * 3, .3))):
                    c_ = crs(sub(P_[1], P_[0]), sub(P_[3], P_[0]))
                    if dot(c_, nn) < 0: P_, ss = P_[1::-1] + P_[:1:-1], ss[1::-1] + ss[:1:-1]
                    q('metal', P_, None, kk if nn is N0 else tuple(v * .62 for v in kk), dens=(1, hi, ss, od))
        P_ = [(-OG, bb(0), wz(bb(0)) - .02), (W + OG, bb(0), wz(bb(0)) - .02), (W + OG, bb(1), wz(bb(1)) - .02), (-OG, bb(1), wz(bb(1)) - .02)]; [q('metal', [(a, *P_[0][1:]), (b, *P_[0][1:]), (b, *P_[2][1:]), (a, *P_[2][1:])], N0, (.05, .055, .065), dens=.15) for a, b in ((-OG, 5), (5, 10), (10, W + OG))]; y = lambda t, st=st: t if st == 0 else G - t; pz = lambda t: ZK + TG * t + .035      # pełny spód pod modułami i nad podbitką: nigdzie nie prześwituje niebo
        for a, b, t0, t1 in ((-OG, 5, -OK_, 0), (5, 10, -OK_, 0), (10, W + OG, -OK_, 0), (-OG, 0, 0, G / 2), (W, W + OG, 0, G / 2)): q('metal', [(a, y(t0), pz(t0)), (b, y(t0), pz(t0)), (b, y(t1), pz(t1)), (a, y(t1), pz(t1))], (0, 0, -1), (.03, .033, .04), dens=.3)
        # podbitka z desek: przy okapie wzdłuż domu, na szczytach wzdłuż krokwi
        for i in range(6):
            t0, t1 = -OK_ + OK_ * i / 6, -OK_ + OK_ * (i + 1) / 6 - .012; y = lambda t, st=st: t if st == 0 else G - t; zz = lambda t: ZK + TG * t
            for a, b in ((-OG, 4), (4, 9), (9, W + OG)): q('metal', [(a, y(t0), zz(t0)), (b, y(t0), zz(t0)), (b, y(t1), zz(t1)), (a, y(t1), zz(t1))], (0, 0, -1), SOFIT, dens=.7); q('metal', [(a, y(t1), zz(t1) + .008), (b, y(t1), zz(t1) + .008), (b, y(t1 + .012), zz(t1 + .012) + .008), (a, y(t1 + .012), zz(t1 + .012) + .008)], (0, 0, -1), (.03, .033, .04), dens=.3)
        for x0, x1 in ((-OG, 0), (W, W + OG)):
            for i in range(7):
                a, b = x0 + OG * i / 7, x0 + OG * (i + 1) / 7 - .012; y = lambda t, st=st: t if st == 0 else G - t; zz = lambda t: ZK + TG * t
                for t0, t1 in ((0, 1.6), (1.6, 3.2), (3.2, G / 2)): q('metal', [(a, y(t0), zz(t0)), (b, y(t0), zz(t0)), (b, y(t1), zz(t1)), (a, y(t1), zz(t1))], (0, 0, -1), SOFIT, dens=.8)
                q('metal', [(b, y(0), zz(0) + .008), (b + .012, y(0), zz(0) + .008), (b + .012, y(G / 2), zz(G / 2) + .008), (b, y(G / 2), zz(G / 2) + .008)], (0, 0, -1), (.03, .033, .04), dens=.3)
        # wiatrownice z obróbką i wkrętami, deska okapowa
        y = lambda t, st=st: t if st == 0 else G - t
        for x, s in ((-OG, -1), (W + OG, 1)):
            for t0, t1 in ((-OK_, 1.0), (1.0, 2.9), (2.9, G / 2)):
                z = lambda t: ZK + TG * t; q('metal', [(x, y(t0), z(t0) - .03), (x, y(t1), z(t1) - .03), (x, y(t1), z(t1) + GD + .07), (x, y(t0), z(t0) + GD + .07)], (s, 0, 0), GRAF, dens=1.0); q('metal', [(x, y(t0), z(t0) + GD + .07), (x, y(t1), z(t1) + GD + .07), (x - s * .16, y(t1), z(t1) + GD + .07), (x - s * .16, y(t0), z(t0) + GD + .07)], (0, 0, 1), tuple(v * 1.15 for v in GRAF), dens=.7); q('metal', [(x - s * .16, y(t0), z(t0) + GD + .07), (x - s * .16, y(t1), z(t1) + GD + .07), (x - s * .16, y(t1), z(t1) + GD), (x - s * .16, y(t0), z(t0) + GD)], (-s, 0, 0), GRAF, dens=.4)
                q('metal', [(x + s * .012, y(t0), z(t0) + .13), (x + s * .012, y(t1), z(t1) + .13), (x + s * .012, y(t1), z(t1) + .145), (x + s * .012, y(t0), z(t0) + .145)], (s, 0, 0), (.06, .066, .08), dens=.4)
            for t in np.arange(-.7, G / 2, .42): zz = ZK + TG * t + .24; box('metal', min(x, x + s * .006), max(x, x + s * .006), y(t) - .012, y(t) + .012, zz - .012, zz + .012, (.34, .35, .37), dens=.3)
        q('metal', [(-OG, y(-OK_), ZK - TG * OK_ - .03), (W + OG, y(-OK_), ZK - TG * OK_ - .03), (W + OG, y(-OK_), ZK - TG * OK_ + GD), (-OG, y(-OK_), ZK - TG * OK_ + GD)], (0, -1 if st == 0 else 1, 0), GRAF, dens=.7)
        # rynna, uchwyty i rury spustowe z kolankami
        s = -1 if st == 0 else 1; yr = y(-OK_ - .085); zr = ZK - TG * OK_ + GD - .10; tube('metal', [(x, yr, zr) for x in np.linspace(-OG - .02, W + OG + .02, 6)], .075, CZARNY, 9, .7); [box('metal', x, x + .03, yr - .082, yr + .082, zr - .08, zr + .05, (.05, .052, .056), 'u', .3) for x in np.arange(-.6, W + .8, .9)]
        for x in ((.22, 12.05) if st == 0 else (.28, W - .28)):
            ys = y(-.06); tube('metal', [(x, yr, zr - .03), (x, yr, zr - .16), (x, yr + (ys - yr) * .5, zr - .52), (x, ys, zr - .86), (x, ys, 1.9), (x, ys, .2), (x, ys, -.30), (x, ys + s * .10, -.36)], .042, CZARNY, 8, .7); [tube('metal', [(x, ys, zz), (x, ys, zz + .06)], .050, (.055, .057, .062), 8, .4) for zz in (2.6, 1.2, .1)]
            tube('metal', [(x, ys + s * .08, -.34), (x, ys + s * .55, -.40)], .055, (.60, .61, .62) if st == 0 else CZARNY, 8, .6)
    zk = sof(G / 2) + GD
    for s in (-1, 1):      # gąsior w dwóch połaciach
        for a, b in ((-OG, 3), (3, 7.5), (7.5, 12), (12, W + OG)): q('metal', [(a, G / 2 + s * .17, zk - .17 * TG + .065), (b, G / 2 + s * .17, zk - .17 * TG + .065), (b, G / 2, zk + .075), (a, G / 2, zk + .075)], (0, s * .64, .77), tuple(v * 1.1 for v in GRAF), dens=.8); q('metal', [(a, G / 2 + s * .17, zk - .17 * TG - .02), (b, G / 2 + s * .17, zk - .17 * TG - .02), (b, G / 2 + s * .17, zk - .17 * TG + .065), (a, G / 2 + s * .17, zk - .17 * TG + .065)], (0, s, 0), tuple(v * .8 for v in GRAF), dens=.4)
    for x0, x1 in ((-.62, 0), (W, W + .62)):      # końce płatwi w obróbce
        for b in (.16, 2.62, G - 2.62, G - .16): zg = ZK + TG * min(b, G - b) + .02; box('metal', x0, x1, b - .10, b + .10, zg - .30 - .08, zg + .1, GRAF, 'u', .8)
    for F, n, L in (SC['E'], SC['Z']): p = F(G / 2, sof(G / 2) - .55, 0); tube('metal', [p, tuple(np.array(p) + np.array(n) * .02), tuple(np.array(p) + np.array(n) * .021)], [.085, .085, .01], (.06, .062, .068), 14, .6)
    # kominy w blasze z żaluzjami, odpowietrzenia, okna połaciowe
    for x, y, zt, w, d in ((10.4, 5.35, 9.45, .62, .82), (5.7, 6.0, 9.0, .62, .92)):
        z0 = sof(y) - .3; box('metal', x - w / 2, x + w / 2, y - d / 2, y + d / 2, z0, zt, (.23, .25, .29), 'd', 1.0); box('metal', x - w / 2 - .06, x + w / 2 + .06, y - d / 2 - .06, y + d / 2 + .06, zt, zt + .07, (.17, .185, .215), dens=.8)
        for s in (-1, 1): [box('metal', x + s * w / 2 - .004, x + s * w / 2 + .012, y + e - .10, y + e + .10, zt - .36 + .05 * k, zt - .335 + .05 * k, (.08, .088, .10), dens=.3) for k in range(5) for e in (-.2, .2)]; [box('metal', x - .11, x + .11, min(y + s * d / 2, y + s * (d / 2 + .012)), max(y + s * d / 2, y + s * (d / 2 + .012)), zt - .36 + .05 * k, zt - .335 + .05 * k, (.08, .088, .10), dens=.3) for k in range(5)]
        for s in (-1, 1): [box('metal', x + s * w / 2 - .002, x + s * w / 2 + .006, y + e - .006, y + e + .006, z0, zt, (.15, .163, .19), dens=.2) for e in (-.13, .13)]
        tube('metal', [(x, y, zt + .05), (x, y, zt + .22), (x, y, zt + .24), (x, y, zt + .32)], [.09, .09, .14, .02], (.05, .05, .055), 10, .5)
    for x, y in ((7.1, 4.1), (11.9, 4.2), (3.4, 5.3)): z0 = sof(y) + .2; tube('metal', [(x, y, z0), (x, y, z0 + .62), (x, y, z0 + .63), (x, y, z0 + .74), (x, y, z0 + .75)], [.055, .055, .085, .085, .01], GRAF, 9, .6)
    for x in (7.0, 10.7):
        t0, t1 = 1.45, 2.42; pk = lambda s, t, h: (x + s, t - sin(math.radians(PT)) * h, ZK + TG * t + GD + cos(math.radians(PT)) * h); N0 = (0, -sin(math.radians(PT)), cos(math.radians(PT)))
        for a, b, c, d in ((-.44, .44, t0 - .06, t0 + .03), (-.44, .44, t1 - .03, t1 + .06), (-.44, -.36, t0, t1), (.36, .44, t0, t1)): q('metal', [pk(a, c, .10), pk(b, c, .10), pk(b, d, .10), pk(a, d, .10)], N0, (.20, .215, .245), dens=.8); q('metal', [pk(a, c, .0), pk(b, c, .0), pk(b, c, .10), pk(a, c, .10)], (0, -1, 0), GRAF, dens=.5)
        q('glass', [pk(-.36, t0 + .03, .085), pk(.36, t0 + .03, .085), pk(.36, t1 - .03, .085), pk(-.36, t1 - .03, .085)], N0, (.12, 5.5 / 16, .85, 0), [(0, 0), (.72, 0), (.72, 1.2), (0, 1.2)], (.72, 1.2), 0)
        for s in (-.44, .44): q('metal', [pk(s, t0 - .06, 0), pk(s, t1 + .06, 0), pk(s, t1 + .06, .10), pk(s, t0 - .06, .10)], (1 if s > 0 else -1, 0, 0), GRAF, dens=.4)
    # ================= wnętrze parteru: salon, jadalnia i kuchnia w jednym, przedpokój, garaż =================
    i0, i1, j0, j1, ZS = 6.85, W - GR, GR, G - GR, 2.62; h0, h1, hj = 6.85, 11.35, 4.35      # bryła przedpokoju: a do h1, b do hj
    podloga(h1, i1, j0, j1, 0); podloga(h0, h1, hj, j1, 0); [q('tynk', [(a, c, ZS), (b, c, ZS), (b, d, ZS), (a, d, ZS)], (0, 0, -1), OSC, dens=.7) for a, b, c, d in ((h1, i1, j0, hj), (h1, i1, hj, j1), (h0, h1, hj, j1))]
    inn = lambda k, O_, s0, s1, zt=ZS, z0=0., dn=.8: lico(lambda s, z, o, F=SC[k][0]: F(s, z, o), tuple(-v for v in SC[k][1]), s1, lambda s: zt, [(max(p[0], s0), min(p[1], s1), max(p[2], z0), p[3]) for p in O_ if p[1] > s0 and p[0] < s1 and p[2] < zt and p[3] > z0], z0, 'tynk', OSC, -GR, dn, s0)
    inn('Z', OZ, j0, j1); inn('S', OS_, i0, i1); inn('N', ON[2:], h1, i1); q('tynk', [(i0, hj, 0), (i0, j1, 0), (i0, j1, ZS), (i0, hj, ZS)], (1, 0, 0), OSC, dens=.8)
    q('tynk', [(h1, j0, 0), (h1, hj, 0), (h1, hj, ZS), (h1, j0, ZS)], (1, 0, 0), OSC, dens=.8); FH = lambda s, z, o: (s, hj + o, z); lico(FH, (0, 1, 0), h1, lambda s: ZS, [(9.35, 10.25, 0, 2.08)], 0, 'tynk', OSC, 0, .8, h0)
    bx(FH, 'metal', 9.35, 10.25, 0, 2.08, -.10, -.05, (.07, .08, .11), 'b', .8); [bx(FH, 'metal', a, b, c, d, -.08, .012, (.055, .06, .075), dens=.6) for a, b, c, d in ((9.29, 9.35, 0, 2.14), (10.25, 10.31, 0, 2.14), (9.35, 10.25, 2.08, 2.14))]; tube('metal', [(9.45, hj - .05, 1.0), (9.45, hj + .02, 1.0), (9.57, hj + .02, 1.0)], .010, (.7, .7, .7), 6, .5)
    pokoj(h0 + .2, h1 - .2, rg + .36, hj - .2, 0, ZS, bez='f'); lico(lambda s, z, o: (r0 + s, rg + .36, z), (0, 1, 0), r1 - r0 - .02, lambda s: ZS, [(OR[1][0], OR[1][1], OR[1][2], OR[1][3])], 0, 'tynk', OSC, 0, .8); dbx('mebel', 9.6, 10.9, hj - .55, hj - .22, 0, 1.0, dens=.6); tube('grass', [(10.2, rg + .52, .92), (10.2, rg + .52, 1.02), (10.2, rg + .52, 1.05)], [.06, .075, .07], (1.3, 1.3, 1.25), 9, .6)
    [q('tynk', [(a, b, 0), (c, d, 0), (c, d, .08), (a, b, .08)], n, (1.4, 1.4, 1.38), dens=.6) for a, b, c, d, n in ((h1 + .012, j0 + .3, h1 + .012, hj, (1, 0, 0)), (h0, hj + .012, 9.29, hj + .012, (0, 1, 0)), (10.31, hj + .012, h1, hj + .012, (0, 1, 0)), (i1 - .012, 2.4, i1 - .012, 3.75, (-1, 0, 0)), (i1 - .012, 4.85, i1 - .012, 5.75, (-1, 0, 0)))]
    # garaż: jasny tynk, betonowa posadzka, regał i półki
    pokoj(GR, 6.65, GR, j1, -.2, 2.5, (.98, .98, .96), 'lf', .4, False); inn('E', OE, GR, j1, 2.5, -.2, .5); inn('N', ON[:1], GR, 6.65, 2.5, -.2, .5); q('tynk', [(GR, GR, -.2), (6.65, GR, -.2), (6.65, j1, -.2), (GR, j1, -.2)], (0, 0, 1), (.42, .42, .42), dens=.4); [box('metal', 6.2, 6.62, 3 + 0 * z, 6.5, z, z + .03, (.35, .36, .38), dens=.4) for z in (.3, .8, 1.3, 1.8)]; [box('metal', 6.25, 6.58, 3.2 + k * .62, 3.62 + k * .62, z + .03, z + .30, los.choice([(.5, .36, .22), (.16, .24, .36), (.34, .35, .36), (.55, .53, .48)]), dens=.4) for z in (.3, .8, 1.3) for k in range(5)]
    for a in (2.0, 4.9):      # świetlówki, opony na zimę i tablica z narzędziami
        for b in (3.95, 6.6): box('metal', a - .06, a + .06, b - .62, b + .62, 2.44, 2.5, (.9, .9, .9), dens=.5); q('glow', [(a - .035, b - .6, 2.436), (a + .035, b - .6, 2.436), (a + .035, b + .6, 2.436), (a - .035, b + .6, 2.436)], (0, 0, -1), (.92, .96, 1, 1.7), dens=0); light((a, b, 2.42), (0, 0, -1), .08, 1.2, (.92, .96, 1), 34)
    for k in range(4): z = -.2 + k * .215; tube('grass', [(.86, 8.5, z), (.86, 8.5, z + .02), (.86, 8.5, z + .10), (.86, 8.5, z + .19), (.86, 8.5, z + .21)], [.27, .315, .325, .315, .27], (.035, .035, .037), 20, .6); tube('metal', [(.86, 8.5, z + .195), (.86, 8.5, z + .205)], [.20, .02], (.42, .43, .45), 14, .5)
    box('deck', 2.1, 4.3, 8.945, 8.98, 1.0, 1.95, (.95, .78, .55), dens=.8); los_g = random.Random(7)
    for k in range(9): x = 2.28 + k * .225; h = .22 + los_g.random() * .28; box('metal', x - .012, x + .012, 8.92, 8.944, 1.8 - h, 1.8, (.45, .46, .48), dens=.4); box(('metal', 'grass')[k % 2], x - .02, x + .02, 8.915, 8.945, 1.8 - h - .11, 1.8 - h, ((.75, .05, .04), (.10, .10, .11), (.85, .55, .05))[k % 3], dens=.4)
    # stół z zielonym bieżnikiem i sześć krzeseł z toczonymi szczebelkami
    def krzeslo(x, y, a):
        with ramka(x, y, 0, a), mebel(f'krzeslo{len(MEB)}', .45):
            dbx('mebel', -.21, .21, -.205, .205, .435, .468, (1.05, 1.05, 1.0), dens=1.2)
            for sx in (-1, 1):
                for sy in (-1, 1): tube('znak', [(sx * .15, sy * .15, .44), (sx * .215, sy * .20, 0)], [.017, .012], (1, 1, 1), 5, .8)
            for k in range(7): yy = -.17 + k * .34 / 6; tube('znak', [(-.18, yy, .46), (-.265, yy * 1.12, .90)], .0075, (1, 1, 1), 4, .7)
            dbx('mebel', -.295, -.255, -.235, .235, .865, .925, (1.05, 1.05, 1.0), dens=1.2)
    n_ = len(Q); tx, ty = 12.45, 7.05; MS_ = mebel('stol', 1.5); MS_.__enter__(); dbx('blat', tx - .46, tx + .46, ty - .88, ty + .88, .722, .76, dens=1.6); [dbx('mebel', tx + sx * .41 - .035, tx + sx * .41 + .035, ty + sy * .82 - .035, ty + sy * .82 + .035, 0, .722, dens=1) for sx in (-1, 1) for sy in (-1, 1)]; [dbx('mebel', tx + sx * .41 - .012, tx + sx * .41 + .012, ty - .8, ty + .8, .63, .722, dens=.8) for sx in (-1, 1)]; [dbx('mebel', tx - .4, tx + .4, ty + sy * .82 - .012, ty + sy * .82 + .012, .63, .722, dens=.8) for sy in (-1, 1)]
    box('tynk', tx - .19, tx + .19, ty - .86, ty + .86, .76, .765, (.045, .13, .115), 'd', 1.2); MS_.__exit__(); MS_ = mebel('misa', .12); MS_.__enter__(); tube('tynk', [(tx, ty - .2, .765), (tx, ty - .2, .80), (tx, ty - .2, .85)], [.05, .075, .07], (1.2, 1.2, 1.15), 12, 1); MS_.__exit__(); MS_ = mebel('swieca', .08); MS_.__enter__(); tube('tynk', [(tx + .02, ty + .28, .765), (tx + .02, ty + .28, .90)], .035, (1.35, 1.32, 1.2), 10, 1); MS_.__exit__()
    for x, y, a in ((tx + .62, ty - .42, pi), (tx + .60, ty + .40, pi + .08), (tx - .62, ty - .40, 0), (tx - .60, ty + .44, -.06), (tx + .02, ty - 1.12, pi / 2), (tx - .03, ty + 1.14, -pi / 2)): krzeslo(x, y, a)
    u0, v0, u1, v1 = ZN['mebel']      # toczone nogi: próbka drewna z arkusza
    for i in range(n_, len(Q)):
        if Q[i][0] == 'znak' and max(max(abs(w[0]), abs(w[1])) for w in Q[i][3]) > 1 or Q[i][0] == 'znak' and len({round(v, 3) for w in Q[i][3] for v in w}) > 4 and not (min(w[0] for w in Q[i][3]) >= u0 - 1e-3): k = list(Q[i]); k[3] = [(u0 + .3 * (u1 - u0), 1 - v0 - .4 * (v1 - v0)), (u0 + .34 * (u1 - u0), 1 - v0 - .4 * (v1 - v0)), (u0 + .34 * (u1 - u0), 1 - v0 - .7 * (v1 - v0)), (u0 + .3 * (u1 - u0), 1 - v0 - .7 * (v1 - v0))]; Q[i] = tuple(k)
    box('metal', tx - .025, tx + .025, ty - .7, ty + .7, 1.72, 1.78, CZARNY, dens=.6); [tube('metal', [(tx, ty + s * .5, 1.78), (tx, ty + s * .5, ZS)], .004, CZARNY, 4, .3) for s in (-1, 1)]; q('glow', [(tx - .02, ty - .68, 1.718), (tx + .02, ty - .68, 1.718), (tx + .02, ty + .68, 1.718), (tx - .02, ty + .68, 1.718)], (0, 0, -1), (1, .84, .62, 1.7), dens=0); light((tx, ty, 1.68), (0, 0, -1), .06, 1.4, (1, .85, .66), 60)
    # wyspa z dębowym frontem, jasnym blatem i dwoma hokerami
    wx0, wx1 = 9.25, 9.95; dbx('blat', wx0, wx1, 5.55, 7.85, .08, .88, (1.0, 1.0, .98), 'd', 1.0, 3.2); box('metal', wx0 + .05, wx1 - .05, 5.6, 7.8, 0, .08, CZARNY, 'du', .4); box('tynk', wx0 - .03, wx1 + .30, 5.48, 7.92, .88, .925, (1.42, 1.42, 1.40), dens=1.3); tube('metal', [(9.45, 6.1, .925), (9.45, 6.1, 1.24), (9.52, 6.1, 1.28), (9.62, 6.1, 1.26), (9.64, 6.1, 1.20)], .013, CZARNY, 7, .6); tube('tynk', [(9.6, 7.3, .925), (9.6, 7.3, .99), (9.6, 7.3, 1.02)], [.10, .15, .155], (.95, .9, .8), 14, .9)
    for y, a in ((6.15, .15), (7.15, -.2)):
        with ramka(10.72, y, 0, a), mebel(f'hoker{len(MEB)}', .5):
            tube('metal', [(0, 0, 0), (0, 0, .015), (0, 0, .03)], [.21, .21, .03], CZARNY, 16, .6); tube('metal', [(0, 0, .02), (0, 0, .62)], .022, CZARNY, 8, .5); tube('metal', [(.13 * cos(t), .13 * sin(t), .28) for t in np.linspace(0, 2 * pi, 11)], .008, CZARNY, 5, .3)
            pr = [(-.20, .66, .20), (-.05, .635, .215), (.12, .65, .215), (.21, .74, .20), (.245, .88, .17), (.25, .985, .13)]; [(q('tynk', [(a_[0], -a_[2], a_[1]), (b_[0], -b_[2], b_[1]), (b_[0], b_[2], b_[1]), (a_[0], a_[2], a_[1])], nn, (1.32, 1.31, 1.27), dens=1.1)) for a_, b_ in zip(pr, pr[1:]) for nn in ((-(b_[1] - a_[1]), 0, b_[0] - a_[0]), (b_[1] - a_[1], 0, -(b_[0] - a_[0])))]
            [q('tynk', [(a_[0], s * a_[2], a_[1]), (b_[0], s * b_[2], b_[1]), (b_[0] - .02, s * (b_[2] + .035), b_[1] + .05), (a_[0] - .02, s * (a_[2] + .035), a_[1] + .05)], (0, nn * s, .3 * -nn), (1.25, 1.24, 1.2), dens=.8) for a_, b_ in zip(pr, pr[1:]) for s in (-1, 1) for nn in (-1, 1)]
    # zabudowa: wysokie szafki z piekarnikiem, blat pod oknem, zlew, lodówka
    box('tynk', i0, i0 + .62, 4.42, 8.30, .08, 2.45, (1.34, 1.34, 1.32), 'ld', .9); box('metal', i0, i0 + .58, 4.42, 8.30, 0, .08, CZARNY, 'lud', .3); [box('metal', i0 + .62, i0 + .624, y - .003, y + .003, .1, 2.43, (.3, .3, .3), 'l', .2) for y in (5.02, 5.62, 6.22, 6.82, 7.42)]; box('metal', i0 + .62, i0 + .635, 5.65, 6.19, .95, 1.52, (.02, .02, .022), 'l', .8); box('metal', i0 + .62, i0 + .635, 5.65, 6.19, 1.56, 1.98, (.02, .02, .022), 'l', .8); box('metal', i0 + .635, i0 + .66, 5.70, 6.14, 1.46, 1.475, (.6, .6, .6), dens=.3)
    box('tynk', i0 + .62, 9.35, j1 - .60, j1, .08, .88, (1.34, 1.34, 1.32), 'd', .9); box('metal', i0 + .62, 9.35, j1 - .56, j1, 0, .08, CZARNY, 'ud', .3); dbx('blat', i0 + .62, 9.38, j1 - .63, j1, .88, .92, dens=1.2); [box('metal', x - .003, x + .003, j1 - .604, j1 - .60, .1, .87, (.3, .3, .3), dens=.2) for x in (8.05, 8.65)]; box('metal', 7.55, 8.1, j1 - .48, j1 - .12, .915, .925, (.03, .03, .032), dens=.6); tube('metal', [(7.82, j1 - .10, .92), (7.82, j1 - .10, 1.22), (7.82, j1 - .16, 1.28), (7.82, j1 - .28, 1.27), (7.82, j1 - .30, 1.20)], .013, CZARNY, 7, .6)
    with ramka(8.75, j1 - .25, .92, 0):      # zioła na blacie
        tube('tynk', [(0, 0, 0), (0, 0, .13)], [.06, .075], (1.3, 1.3, 1.26), 10, .8); [kepa((.09 * cos(k * 2.4), .09 * sin(k * 2.4), .16 + .05 * (k % 4)), .09, (cos(k * 2.4), sin(k * 2.4), .5), (.10, .16, .06), 1, None, (cos(k * 2.4), sin(k * 2.4), 1.2)) for k in range(16)]
    # narożna sofa pod oknem, poduszki, stolik, dywan, telewizor na szafce
    SOF = (.50, .50, .49); u0, v0, u1, v1 = ZN['dywan']; q('znak', [(11.75, 1.55, .012), (14.0, 1.55, .012), (14.0, 3.25, .012), (11.75, 3.25, .012)], (0, 0, 1), (.95, .95, .95), uv=[(u0, 1 - v0), (u1, 1 - v0), (u1, 1 - v1), (u0, 1 - v1)], dens=1.0)
    mb = lambda x0, x1, y0, y1, z0, z1, c, r=.04: (box('tynk', x0 + r, x1 - r, y0, y1, z0 + r, z1 - r, c, 'lrud', .9), box('tynk', x0, x1, y0 + r, y1 - r, z0 + r, z1 - r, c, 'fbud', .9), box('tynk', x0 + r, x1 - r, y0 + r, y1 - r, z0, z1, c, 'lrfb', .9), [q('tynk', [(xa, y0 + r, z1 - r), (xa, y1 - r, z1 - r), (xb, y1 - r, z1), (xb, y0 + r, z1)], (s, 0, 1), c, dens=.7) for xa, xb, s in ((x0, x0 + r, -1), (x1, x1 - r, 1))], [q('tynk', [(x0 + r, ya, z1 - r), (x1 - r, ya, z1 - r), (x1 - r, yb, z1), (x0 + r, yb, z1)], (0, s, 1), c, dens=.7) for ya, yb, s in ((y0, y0 + r, -1), (y1, y1 - r, 1))], [q('tynk', [(xa, yb, z0 + r), (xb, ya, z0 + r), (xb, ya, z1 - r), (xa, yb, z1 - r)], (sx, sy, 0), c, dens=.5) for xa, xb, sx in ((x0, x0 + r, -1), (x1, x1 - r, 1)) for ya, yb, sy in ((y0, y0 + r, -1), (y1, y1 - r, 1))])
    mb(11.62, 14.50, .50, 1.42, .10, .30, SOF); mb(13.60, 14.50, 1.40, 2.35, .10, .30, SOF); [mb(11.64 + k * .98, 11.64 + (k + 1) * .98 - .012, .72, 1.44, .30, .46, (.56, .56, .55), .05) for k in range(2)]; mb(13.60, 14.48, .72, 2.33, .30, .46, (.56, .56, .55), .05); mb(11.62, 14.50, .46, .70, .28, .74, SOF, .06); mb(11.50, 11.64, .50, 1.42, .10, .60, SOF, .05)
    for x, y, a, c in ((12.0, .86, .1, (.62, .62, .60)), (12.75, .84, -.08, (.36, .37, .38)), (13.45, .86, .15, (.62, .62, .60)), (14.1, .95, .7, (.85, .83, .78))):
        with ramka(x, y, .46, a): mb(-.23, .23, -.08, .08, .0, .42, c, .055)
    MS_ = mebel('stolik', .7); MS_.__enter__(); dbx('mebel', 12.15, 13.15, 2.05, 2.65, .34, .375, (.40, .27, .20), dens=1.1); [dbx('mebel', x - .02, x + .02, y - .02, y + .02, 0, .34, (.40, .27, .20), dens=.6) for x in (12.21, 13.09) for y in (2.11, 2.59)]; dbx('mebel', 12.2, 13.1, 2.1, 2.6, .14, .16, (.40, .27, .20), dens=.6); MS_.__exit__(); MS_ = mebel('miska', .12); MS_.__enter__(); tube('tynk', [(12.5, 2.35, .375), (12.5, 2.35, .43), (12.5, 2.35, .45)], [.06, .11, .115], (.35, .42, .40), 12, .8); MS_.__exit__()
    dbx('mebel', h1 + .02, h1 + .42, 1.75, 3.75, .15, .48, dens=1.0); box('metal', h1 + .02, h1 + .06, 1.98, 3.42, .88, 1.70, (.012, .012, .014), 'l', 1.0); obraz('grafika', [(11.2, hj + .02, 1.25), (10.62, hj + .02, 1.25), (10.62, hj + .02, 2.02), (11.2, hj + .02, 2.02)], (0, 1, 0))
    # choinka przy wąskim oknie: jodła, bombki i ciepłe lampki
    CHX, CHY = 13.78, 4.02; n_ = len(Q)
    with ramka(CHX, CHY, 0, .3), mebel('choinka', .6):
        H_ = 2.28; tube('tynk', [(0, 0, 0), (0, 0, .22)], [.16, .20], (.55, .52, .46), 12, .8); tube('metal', [(0, 0, .2), (0, 0, 1.1), (0, 0, H_ * .97)], [.03, .02, .006], (.21, .16, .115), 6, .3)
        for k in range(17):
            f = k / 16; zz = .30 + (H_ - .42) * f; sr = .72 * (1 - f) ** .85 + .07; m = max(4, round(2 * pi * sr / .24))
            for i in range(m):
                a = k * 1.1 + i * 2 * pi / m + los.uniform(-.15, .15); rr = sr * los.uniform(.82, 1.08); ca, sa = cos(a), sin(a); c = tuple(v * los.uniform(.75, 1.25) for v in (.030, .052, .028)); s_ = min(max(rr * .5, .10), .26); ns = (ca * .7, sa * .7, .6); kepa((ca * (rr - 1.8 * s_), sa * (rr - 1.8 * s_), zz + .05), s_, (-ca * -.25 + ca * .2, sa * .4, 1), c, 'sw', ns, (ca, sa, -.22 + .5 * f), .25)
                if i % 2 == 0: kepa((ca * rr * .45, sa * rr * .45, zz + .04), s_ * .9, (ca, sa, .5), tuple(v * .7 for v in c), 'sw', ns, (ca * .5, sa * .5, -.3), .3)
        kepa((0, 0, H_ * .92), .10, (1, 0, .1), (.03, .05, .028), 'sw', (.6, 0, .8), (0, 0, 1), .1); kepa((0, 0, H_ * .92), .10, (0, 1, .1), (.03, .05, .028), 'sw', (0, .6, .8), (0, 0, 1), .1)
        for k in range(44):
            f = los.random() ** 1.3; a = k * 2.4; rr = (.72 * (1 - f) ** .85 + .07) * .98; x, y, z = rr * cos(a), rr * sin(a), .28 + (H_ - .5) * f; r = los.uniform(.024, .036); tube('metal', [(x, y, z - r), (x, y, z - r * .55), (x, y, z + r * .55), (x, y, z + r)], [r * .2, r * .86, r * .86, r * .2], los.choice([(1.5, 1.02, .38), (1.5, 1.05, .45), (1.4, 1.38, 1.3), (.75, .05, .05)]), 7, .5)
        for k in range(110): f = (k + .5) / 110; a = k * .74; rr = (.72 * (1 - f) ** .85 + .06) * los.uniform(.86, 1.02); x, y, z = rr * cos(a), rr * sin(a), .30 + (H_ - .42) * f; e = .008; q('glow', [(x - e * sin(a), y + e * cos(a), z - e), (x + e * sin(a), y - e * cos(a), z - e), (x + e * sin(a), y - e * cos(a), z + e), (x - e * sin(a), y + e * cos(a), z + e)], (cos(a), sin(a), .2), (1, .74, .38, 2.0), dens=0)
        tube('metal', [(0, 0, H_ - .02), (0, 0, H_ + .06), (0, 0, H_ + .16)], [.012, .05, .004], (1.5, 1.05, .4), 5, .5)
        for a in (0, 2.1, 4.2): light((.62 * cos(a), .62 * sin(a), .95), None, .12, .12, (1, .70, .36), 9)
    # światło w środku: oczka w suficie i ciepłe odbicie
    for x, y, m in ((12.3, 2.3, 60), (13.6, 5.6, 34), (10.6, 5.2, 48), (8.3, 6.6, 70), (9.0, 8.1, 34)): q('glow', [(x + .055 * cos(t), y + .055 * sin(t), ZS - .004) for t in (.8, 2.37, 3.94, 5.51)], (0, 0, -1), (1, .86, .66, 1.6), dens=0); light((x, y, ZS - .05), (0, 0, -1), .35, .35, (1, .84, .65), m)
    light((9.2, 3.1, ZS - .1), None, .1, .1, (1, .84, .65), 26); light((3.4, 5.2, 2.3), None, .1, .1, (.92, .95, 1), 14)
    # ================= pokoje na poddaszu: podłoga, skosy, firanki =================
    ZP = 3.0
    def poddasze(x0, x1, str_, O_, dzialki, moc):
        zs = 5.72; bz = (zs - ZK + .25) / TG; g_ = lambda b: min(zs, ZK - .25 + TG * min(b, G - b)); F, n, L = SC[str_]; y0 = GR
        for c0, c1 in dzialki:
            podloga(x0, x1, c0, c1, ZP, .6); pk = sorted({c0, c1, *[b for b in (bz, G - bz) if c0 < b < c1]})
            for a, b in zip(pk, pk[1:]): q('tynk', [(x0, a, g_(a)), (x1, a, g_(a)), (x1, b, g_(b)), (x0, b, g_(b))], (0, 0, -1), OSC, dens=.6)
            for y, s in ((c0, 1), (c1, -1)): q('tynk', [(x0, y, ZP), (x1, y, ZP), (x1, y, g_(y)), (x0, y, g_(y))], (0, s, 0), OSC, dens=.6)
            xw = x0 if str_ == 'Z' else x1; lico(lambda s, z, o: (xw, s, z), (1 if str_ == 'Z' else -1, 0, 0), c1, g_, [], ZP, 'tynk', OSC, 0, .6, c0, (bz, G - bz)); lico(F, tuple(-v for v in n), c1, g_, [(p[0], p[1], ZP, p[3]) for p in O_ if p[2] > 2.5 and p[0] > c0 and p[1] < c1], ZP, 'tynk', OSC, -GR, .6, c0, (bz, G - bz)); m = (c0 + c1) / 2; xm = (x0 + x1) / 2; light((xm, m, 5.45), None, .15, .15, (1, .84, .65), moc.pop(0)); tube('glow', [(xm, m, 5.44), (xm, m, 5.50), (xm, m, 5.58), (xm, m, 5.60)], [.04, .15, .15, .05], (1, .86, .66, .9), 12, 0)
            dbx('mebel', min(xw, xw + (.6 if str_ == 'Z' else -.6)), max(xw, xw + (.6 if str_ == 'Z' else -.6)), m - .9, m + .9, ZP, ZP + 2.0, (1.1, 1.1, 1.05), dens=.5)
        for s0, s1, z0, z1 in O_:
            if z0 < 2.5: continue
            pm = F((s0 + s1) / 2, (z0 + z1) / 2 + .05, -.36); light(pm, tuple(-v for v in n), s1 - s0 - .1, z1 - z0 - .2, (1, .84, .65), 13); DOSW.append([*fp(pm), 11, *[round(-v, 3) for v in fn(n)[:2]], s1 - s0 - .1, z1 - z0 - .2])      # tiul podświetlony na wylot
            for a, b in ((s0 - .12, s0 + (s1 - s0) * .34), (s1 - (s1 - s0) * .34, s1 + .12)):      # tiulowe firanki w fałdach
                nf = round((b - a) / .055)
                for k in range(nf): u0, u1 = a + (b - a) * k / nf, a + (b - a) * (k + 1) / nf; o0, o1 = (-.50 - .03 * (k % 2)), (-.50 - .03 * ((k + 1) % 2)); q('tynk', [F(u0, ZP + .03, o0), F(u1, ZP + .03, o1), F(u1, z1 + .05, o1), F(u0, z1 + .05, o0)], n, (1.42, 1.42, 1.40), dens=.5)
            bx(F, 'metal', s0 - .2, s1 + .2, z1 + .06, z1 + .08, -.53, -.51, (.6, .6, .62), dens=.3)
    poddasze(11.0, W - GR, 'Z', OZ, ((GR, 4.55), (4.65, G - GR)), [95, 125]); poddasze(GR, 4.4, 'E', OE, ((GR, 4.55), (4.65, G - GR)), [20, 100])
    # doniczki na zewnętrznym parapecie
    for y, h, kol in ((.72, .16, (.16, .13, .08)), (1.92, .62, (.05, .085, .035))):
        with ramka(W - .05, y, OKG[2], y): tube('tynk', [(0, 0, 0), (0, 0, .19), (0, 0, .195), (0, 0, .17)], [.062, .085, .085, .07], (1.42, 1.42, 1.38), 14, 1); [kepa((.035 * cos(k * 2.4), .035 * sin(k * 2.4), .18 + h * .55 * ((k + .5) / 26)), max(.05, h * .22), (cos(k * 2.4), sin(k * 2.4), .4), tuple(v * los.uniform(.8, 1.2) for v in kol), 'sw', (cos(k * 2.4) * .7, sin(k * 2.4) * .7, .6), (cos(k * 2.4) * .8, sin(k * 2.4) * .8, .9), .3) for k in range(26 if h > .3 else 12)]
    # ================= taras z desek, ława, paleta-stopień =================
    x0, x1, y0, y1 = TAR; nr = 24; wd = (x1 - x0) / nr; DES = (1.58, .70, .45); cz = [y0, y0 + 1.75, y0 + 3.45, y0 + 5.1, y1]
    for i in range(nr):
        for a, b in zip(cz, cz[1:]): k = los.uniform(.82, 1.16); box('deck', x0 + .03 + i * wd, x0 + .03 + (i + 1) * wd - .007, a + .004, b - .004, -.085, -.05 + los.uniform(-.002, .002), tuple(v * k for v in DES), 'd', 1.3)
    box('metal', x0 + .1, x1 - .02, y0 + .05, y1 - .05, -.40, -.09, (.07, .045, .035), 'd', .6); [box('deck', x1 - .04, x1 + .02, a, b, -.30, -.10, (.8, .36, .24), 'd', .9) for a, b in zip(cz, cz[1:])]
    with ramka(W + 1.15, 9.05, -.05, 0):
        DR_ = (.62, .36, .27); bd = lambda a, b, c, d, e, f, k=1.: box('metal', a, b, c, d, e, f, tuple(v * k * los.uniform(.9, 1.1) for v in DR_), dens=1.1)
        for j in range(4):
            with mebel(f'lawka.{j}', .12, 0., 'lawka'): [bd(-.85, .85, -.30 + k * .085, -.235 + k * .085, .40, .425) for k in (2 * j, 2 * j + 1)]
        for k in range(4):
            with mebel(f'lawka.{4 + k}', .1, 0., 'lawka'): bd(-.85, .85, .36 + k * .012, .385 + k * .012, .50 + k * .115, .58 + k * .115)
        for x in (-.92, .87):
          with mebel('lawka.8' if x < 0 else 'lawka.9', .4, 0., 'lawka'): bd(x, x + .06, -.36, -.30, 0, 1.0); bd(x, x + .06, .38, .44, 0, 1.0); bd(x, x + .06, -.36, .44, .95, 1.0); bd(x, x + .06, -.30, .38, .33, .40); bd(x, x + .06, -.30, .38, .62, .67)
        with mebel('lawka.10', .15, 0., 'lawka'): bd(-.92, .93, .40, .46, .97, 1.03)
        with mebel('lawka.11', .15, 0., 'lawka'): bd(-.86, .87, -.34, -.30, .32, .40)
    for k in range(6): box('metal', W - 2.35 + k * .165, W - 2.35 + k * .165 + .14, G + .12, G + .82, -.19, -.165, (.78, .52, .33), 'd', .9)
    [box('metal', W - 2.35 + .02, W - 2.35 + .95, y, y + .09, -.36, -.19, (.60, .40, .26), 'd', .5) for y in (G + .14, G + .42, G + .70)]
for i, k in enumerate(Q):      # malowana stolarka, obróbki i podbitka są gładkie: bez rysunku blachy, który został tylko na modułach dachu
    if k[0] == 'metal' and max(k[4][:3]) < .30 and not (isinstance(k[6], tuple)): k = list(k); k[0] = 'tynk'; k[4] = tuple(v * .56 for v in k[4][:3]) + tuple(k[4][3:]); Q[i] = tuple(k)
print('dom', len(Q), flush=True)
DOSW += [(*hx(u, d), 23.6 + z, m) for u, d, z, m in ((43.8, -4.5, 6.0, 330), (43.5, -11.5, 6.0, 260), (31.5, 4.2, 4.6, 70))] + [(*dom_(a, b), ZF + z, m) for a, b, z, m in ((12.6, 2.6, 2.1, 46), (12.6, 7.0, 2.1, 46), (9.0, 6.6, 2.2, 42), (9.2, 3.1, 2.1, 12), (12.6, 2.6, 5.0, 26), (12.6, 6.9, 5.0, 30), (2.4, 2.6, 5.0, 26), (2.4, 6.9, 5.0, 26), (2.0, 5.2, 2.2, 62), (4.9, 5.2, 2.2, 62))]
DOSW.append((*dom_(3.55, .62), ZF + .95, 60, round((dom_(0, 1)[0] - dom_(0, 0)[0]), 3), round((dom_(0, 1)[1] - dom_(0, 0)[1]), 3), 4.8, 2.1))      # dzień wpada przez podniesioną bramę
# ================= działka =================
KO = lambda u, d: dom_(u - U0, D0 - d); nier = lambda P_, a, k: Polygon([(x + a * sin(y * k + x * .7), y + a * cos(x * k * 1.1 + y * .5)) for x, y in P_.exterior.segmentize(.8).coords[:-1]]).buffer(0)
WJ = nier(OKR((24.6, -.1), (35.7, -.1), (36.2, 1.4), (36.0, 5.5), (22.0, 5.5), (22.8, 2.6)), .22, 1.3).intersection(ODZ); PLYT = [(a, b, D0 - .02 + .02, 1.55) for a, b in ((U0 + 1.75, U0 + 2.35), (U0 + 4.15, U0 + 4.75))]; PLYP = unary_union([OKR((a, -.3), (b, -.3), (b, dl), (a, dl)) for a, b, _, dl in PLYT])
PIAS = [nier(OKR((23.1, 1.0), (24.5, 1.0), (24.5, -10.0), (23.4, -9.7)), .18, 1.7), nier(OKR((26, -9.5), (38.4, -9.5), (38.2, -10.6), (26.5, -10.4)), .15, 1.9), nier(OKR((25.4, 1.9), (29.5, 2.3), (29.3, 2.9), (25.8, 2.7)), .2, 2)]; IGLY = nier(Point(hx(37.6, 1.6)).buffer(1.9), .25, 1.4).intersection(ODZ)
ZOLTA = unary_union([nier(Point(hx(u, d)).buffer(r), .3, 1.1) for u, d, r in ((22.2, 1.4, 1.5), (21.8, -4.5, 1.6), (22.6, -9, 1.3), (30.5, 1.6, .8), (34.4, .9, .9), (24.6, 3.3, .7), (47.2, -9, 2.2), (42, -13, 1.5), (31, -13, 2.0))]).intersection(ODZ)
POZ = unary_union([DOM.buffer(-.5), OD((.05, .05), (6.8, .05), (6.8, 9.15), (.05, 9.15))]); TW = unary_union([PLYP, POZ]); KOL = unary_union([LineString([KO(a, .9), KO(a + .1, 2.4), KO(a + sk, 5.6)]).buffer(.17) for a, sk in ((26.45, -2.2), (28.85, -2.0), (27.1, .9), (29.2, 1.1))]).intersection(ODZ).difference(unary_union([PLYP, POZ, PIAS[2]]))      # ślady kół
ukladaj(ODZ.difference(POZ), 'piach', (.62, .52, .42), 2.4, .3, -.012, .05); kawal = [(WJ.difference(unary_union([PLYP, POZ, PIAS[2], KOL])), 'piach', (1.10, 1.02, .90), 1.6, 1.2, .012, .0), (KOL.intersection(WJ), 'piach', (.86, .78, .68), 1.6, 1.2, .010, .0), (PIAS[2].intersection(WJ).difference(PLYP), 'grass', (1.25, 1.12, .62), 1.5, 1.0, .03, .03)]
SAND = unary_union(PIAS[:2]).intersection(ODZ).difference(unary_union([WJ, TW])); LISC_ = IGLY.difference(unary_union([WJ, TW])); ZO = ZOLTA.difference(unary_union([WJ, SAND, LISC_, TW])); TRAWN = ODZ.difference(unary_union([WJ, SAND, LISC_, ZO, TW]))
for P_, *r in kawal + [(SAND, 'piach', (.80, .70, .56), 1.6, 1.1, .012, .0), (LISC_, 'grass', (1.95, 1.02, .50), 1.5, 1.0, .035, .04), (ZO, 'grass', (1.30, 1.16, .60), 1.6, .9, .035, .03), (TRAWN, 'grass', (1.22, 1.36, .82), 2.0, .9, .035, .03)]: ukladaj(P_, *r)
for a, b, _, dl in PLYT:
    for k in range(3):
        d0, d1 = -.28 + k * .62, -.28 + (k + 1) * .62 - .03; c = [hx(a, d0), hx(b, d0), hx(b, d1), hx(a, d1)]; z = lambda p, k=k: ZF - .245 - (ZF - .245 - g1(*hx(a, 1.6)) - .03) * max(0, (-(np.array(p) - U5) @ FX - D0)) / 1.85; q('paving', [(*p, z(p)) for p in c], (0, 0, 1), (1.30, 1.28, 1.24), dens=1.3); [q('paving', [(*p, z(p) - .3), (*r, z(r) - .3), (*r, z(r)), (*p, z(p))], (p[0] + r[0] - 2 * np.mean([t[0] for t in c]), p[1] + r[1] - 2 * np.mean([t[1] for t in c]), 0), (.75, .74, .72), dens=.7) for p, r in zip(c, c[1:] + c[:1])]
for _ in range(900):      # opadłe liście i igły
    r_ = los.random(); u, d = (37.6 + los.gauss(0, 1.0), 1.5 + los.gauss(0, 1.0)) if r_ < .42 else (46.4 + los.gauss(0, 2.0), -1.6 + los.gauss(0, 2.0)) if r_ < .66 else (21.4 + los.gauss(0, 1.0), -2.5 + los.gauss(0, 2.6)) if r_ < .85 else (los.uniform(20.4, 49), los.uniform(-14, 3.6)); p = Point(hx(u, d))
    if not ODZ.contains(p) or DOM.buffer(.1).contains(p) or TARP.contains(p) or WJ.contains(p) and los.random() < .8: continue
    a = los.uniform(0, 6.28); s = los.uniform(.028, .062); x, y = p.x, p.y; z = g1(x, y) + .055; q('metal', [(x + s * cos(a + t), y + s * sin(a + t) * .8, z + los.uniform(-.008, .014)) for t in (0, 1.57, 3.14, 4.71)], (0, 0, 1), los.choice([(1.1, .48, .14), (.95, .40, .12), (.40, .22, .12), (.30, .18, .11), (.75, .52, .16)]) if r_ < .42 else los.choice([(.24, .15, .10), (.32, .20, .12), (.62, .38, .14), (.17, .11, .08)]), dens=.5)
def sucha(u, d, h, r0, n0=5, gleb=4, kol=(.23, .195, .165), igly=False, jabl=0, z_=None, ziarno=1, roz=.55):
    """bezlistne drzewo: pień i rozgałęziające się konary; igly = sosna z kępami igieł na końcach"""
    rn = random.Random(ziarno); x, y = hx(u, d); z0 = g1(x, y) - .15; KON = []
    def gal(p, k, l, r, g_):
        n = 3 if g_ > 1 else 2; pk = [p]; k = np.array(k, float)
        for i in range(n): k = k + np.array([rn.uniform(-.16, .16), rn.uniform(-.16, .16), rn.uniform(-.02, .14)]); k /= np.linalg.norm(k); pk.append(tuple(np.array(pk[-1]) + k * l / n))
        tube('metal', pk, [r * (1 - .45 * i / n) for i in range(n + 1)], tuple(v * rn.uniform(.85, 1.15) for v in kol), 8 if g_ == gleb else 5 if g_ > 1 else 3, .5 if g_ > 1 else .25)
        if g_ == 0: KON.append((pk[-1], k)); return
        m = n0 if g_ == gleb else rn.choice((2, 3, 3))
        for j in range(m):
            t = 1. if j == 0 else rn.uniform(.45, .98); i = min(n - 1, int(t * n)); f = t * n - i; q0 = np.array(pk[i]) * (1 - f) + np.array(pk[i + 1]) * f; a = rn.uniform(0, 6.28); b = np.cross(k, (cos(a), sin(a), .3)); b /= np.linalg.norm(b) + 1e-6; w = k * (1 - roz * .55) + b * roz * rn.uniform(.8, 1.35) + np.array((0, 0, .10)); w /= np.linalg.norm(w); gal(tuple(q0), w, l * rn.uniform(.60, .82), r * (.62 if j == 0 else .48), g_ - 1)
    gal((x, y, z0), (rn.uniform(-.06, .06), rn.uniform(-.06, .06), 1), h * .30, r0, gleb)
    if igly:
        for p, k in KON:
            for j in range(3): a = rn.uniform(0, 6.28); s = rn.uniform(.17, .30); kepa(tuple(np.array(p) + np.array((cos(a), sin(a), rn.uniform(-.3, .6))) * .12), s, (cos(a), sin(a), .4), tuple(v * rn.uniform(.8, 1.25) for v in (.045, .072, .042)), 'sw', (cos(a) * .6, sin(a) * .6, .7), (cos(a) * .7 + k[0] * .5, sin(a) * .7 + k[1] * .5, .35), .4)
    for p, k in rn.sample(KON, min(jabl, len(KON))): r = .036; x, y, z = p; tube('metal', [(x, y, z - 2 * r), (x, y, z - 1.5 * r), (x, y, z - .5 * r), (x, y, z)], [r * .3, r * .95, r * .95, r * .3], rn.choice([(.95, .42, .10), (.75, .30, .10), (.42, .16, .10)]), 7, .5)
    return KON
_sucha = sucha; GD_ = gietkie(*hx(46.6, -1.9))
def sucha(u, d, *a, **k):
    with gietkie(*hx(u, d)): _sucha(u, d, *a, **k)
sucha(46.6, -1.9, 7.0, .105, 5, 5, ziarno=4, roz=.62); sucha(21.5, .9, 4.6, .085, 4, 4, (.20, .165, .14), jabl=11, ziarno=7, roz=.8); sucha(21.3, -3.7, 4.8, .10, 4, 5, (.18, .15, .13), jabl=16, ziarno=9, roz=.85); sucha(22.3, -13.2, 6.2, .13, 6, 4, (.34, .21, .14), igly=True, ziarno=5, roz=.72)
GD_.__enter__(); x, y = hx(46.0, -1.35); z = g1(x, y) + 2.15; box('metal', x - .10, x + .10, y - .08, y + .08, z, z + .02, (.55, .36, .22), dens=.6); box('metal', x - .09, x - .075, y - .07, y + .07, z, z + .16, (.55, .36, .22), dens=.5); box('metal', x + .075, x + .09, y - .07, y + .07, z, z + .16, (.55, .36, .22), dens=.5); [q('metal', [(x + s * .13, y - .11, z + .14), (x + s * .13, y + .11, z + .14), (x, y + .11, z + .23), (x, y - .11, z + .23)], (s, 0, 1), (.42, .20, .13), dens=.6) for s in (-1, 1)]; tube('metal', [(x, y, z + .22), (x + .02, y, z + .75)], .004, (.3, .3, .3), 4, .2); GD_.__exit__()      # karmnik
for u, d, h in ((44.0, .55, 1.02), (43.3, -11.4, .34)):      # studzienki z karbowanej rury z czarną pokrywą
    x, y = hx(u, d); z = g1(x, y); n = round(h / .042); tube('metal', [(x, y, z - .05 + k * (h + .05) / n) for k in range(n + 1)], [.315 if k % 2 else .288 for k in range(n + 1)], (1.05, .36, .20), 22, .5); tube('metal', [(x, y, z + h), (x, y, z + h + .035), (x, y, z + h + .036), (x, y, z + h + .037)], [.325, .325, .30, .01], (.05, .052, .056), 22, .8); [box('metal', x - .22 + i * .085, x - .185 + i * .085, y - .2, y + .2, z + h + .036, z + h + .044, (.075, .078, .083), 'd', .3) for i in range(6)]
x, y = hx(22.7, -8.3); z = g1(x, y); tube('metal', [(x, y, z - .02), (x, y, z + .065), (x, y, z + .066)], [.36, .36, .01], (.075, .078, .085), 20, .8)
# tuje: gęsty rząd od ulicy i od zachodu, rozłożysta kępa przy podjeździe, drewniany panel w rogu
def rzadt(p, r, n, h, w):
    for k in range(n): t = k / (n - 1); u, d = p[0] + (r[0] - p[0]) * t, p[1] + (r[1] - p[1]) * t; x, y = hx(u + los.uniform(-.08, .08), d + los.uniform(-.1, .1)); tuja(x, y, h * los.uniform(.88, 1.08), w * los.uniform(.9, 1.1))
_tuja = tuja
def tuja(x, y, *a):
    with gietkie(x, y): _tuja(x, y, *a)
rzadt((40.5, 2.95), (48.9, 2.95), 13, 4.5, .62); rzadt((48.95, 1.6), (48.95, -13.6), 22, 4.7, .64)
for u, d, h, r in ((37.2, 2.75, 6.3, 1.05), (38.5, 2.35, 6.9, 1.15), (39.5, 2.9, 5.8, .85)): x, y = hx(u, d); tuja(x, y, h, r, g1(x, y) + .45); GT_ = gietkie(x, y); GT_.__enter__(); tube('metal', [(x, y, g1(x, y) - .1), (x + .04, y, g1(x, y) + 1.2)], [.10, .075], (.27, .175, .12), 7, .5); x2, y2 = hx(u + .22, d - .15); tube('metal', [(x2, y2, g1(x2, y2) - .1), (x2, y2, g1(x2, y2) + 1.2)], [.06, .05], (.27, .175, .12), 6, .5); GT_.__exit__()
with gietkie(*hx(47.6, 1.9)), ramka(*hx(47.6, 1.9), g1(*hx(47.6, 1.9)), KD + .5): [box('metal', -.8 + k * .13, -.8 + k * .13 + .122, 0, .025, .05, 1.85, tuple(v * los.uniform(.85, 1.15) for v in (.44, .19, .11)), 'd', .8) for k in range(12)]; [box('metal', -.8, .76, .025, .06, z, z + .08, (.34, .15, .09), dens=.4) for z in (.4, 1.4)]
# ogrodzenia: siatka od domu do kępy tuj, siatka z suchym pnączem i świerkami od południa, zielona mata przy sosnie, sztachety od ulicy przy granicy z numerem 5
RDZ = (.52, .13, .10); siatka(hx(36.5, -.15), hx(36.75, 3.3), 1.35, (.50, .47, .40), 1.7, RDZ); siatka(hx(20.2, -14.7), hx(49.4, -14.7), 1.5, (.36, .36, .35), 2.4, (.34, .24, .19)); siatka(hx(49.45, -14.7), hx(49.45, 3.9), 1.5, (.30, .40, .32), 2.6)
for a, b in ((20.3, 22.7), (22.7, 25.1)):
    p, r = hx(a, -14.62), hx(b, -14.62)
    INNE.update({len(Q): 'mata', len(Q) + 1: 'mata'})      # osłona z plecionki ma w grze własny materiał
    with ogrodz(): q('metal', [(*p, g1(*p) + .05), (*r, g1(*r) + .05), (*r, g1(*r) + 1.48), (*p, g1(*p) + 1.48)], tuple(-FX) + (0,), (.07, .22, .13), dens=.7); q('metal', [(*p, g1(*p) + .05), (*r, g1(*r) + .05), (*r, g1(*r) + 1.48), (*p, g1(*p) + 1.48)], tuple(FX) + (0,), (.07, .22, .13), dens=.7)
SUCHE = [(.17, .115, .075), (.21, .15, .10), (.13, .085, .06), (.25, .17, .10)]
for u in np.arange(26.0, 49.0, .16):
    x, y = hx(u + los.uniform(-.1, .1), -14.55 + los.uniform(-.12, .12)); z = g1(x, y); h = los.uniform(1.0, 1.95); dx = los.uniform(-.25, .25); tube('metal', [(x, y, z), (x + dx * .5, y + los.uniform(-.08, .08), z + h * .6), (x + dx, y + los.uniform(-.12, .12), z + h)], [.010, .008, .004], los.choice(SUCHE), 3, .25)
    if los.random() < .75: a = los.uniform(0, 6.28); r_ = los.uniform(.24, .42); kepa((x, y, z + los.uniform(.3, 1.5)), r_, (cos(a), sin(a), .2), los.choice(SUCHE), 'zw', (-FX[0] * .7, -FX[1] * .7, .6), (0, 0, 1), .3)
for u, h in ((29.5, 5.6), (32.6, 6.8), (35.4, 6.0), (38.2, 6.6), (41.6, 5.4), (45.2, 6.2)): x, y = hx(u, -16.1 + los.uniform(-.2, .2)); swierk(x, y, g1(x, y), h)
SZT = (.30, .19, .15); los5 = random.Random(21); wez('pogodna_ulica.py', 'sztacheta')
def sztachetki(p, r, h=1.50):
    L = math.dist(p, r); e = ((r[0] - p[0]) / L, (r[1] - p[1]) / L); n = (-e[1], e[0]); F = lambda a, z, o: (p[0] + e[0] * a - n[0] * o, p[1] + e[1] * a - n[1] * o, g1(p[0] + e[0] * a, p[1] + e[1] * a) + z); a = 0
    with ogrodz():
        while a < L - .06: k = los5.uniform(.8, 1.2); sztacheta(F, a, .105, .07, h + los5.uniform(-.012, .012), tuple(v * k for v in SZT)); a += .142
        m = max(1, round(L / 2.1))
        for i in range(m):
            for z in (.40, 1.16): a0, a1 = L * i / m, L * (i + 1) / m; P_ = [F(a0, z, .03), F(a1, z, .03), F(a1, z + .07, .03), F(a0, z + .07, .03)]; q('metal', P_, None, tuple(v * .8 for v in SZT), dens=.4); q('metal', [F(a0, z, .07), F(a1, z, .07), F(a1, z + .07, .07), F(a0, z + .07, .07)], None, tuple(v * .8 for v in SZT), dens=.4)
        for i in range(m + 1): x, y, z = F(L * i / m, 0, .10); tube('metal', [(x, y, z - .2), (x, y, z + h - .1)], .035, tuple(v * .8 for v in SZT), 6, .4)
sztachetki(hx(20.04, 3.93), hx(15.62, 3.93)); [krzak(*hx(u, 3.66), .3, h, [(.42, .72, .30), (.34, .60, .26)], 22, None, .09) for u, h in ((18.6, 1.55), (19.3, 1.3))]
x, y = hx(20.75, 3.55); z = g1(x, y)      # żółta skrzynka gazowa na szarym cokole i rdzawy słupek
with ramka(x, y, z, KD): box('tynk', -.27, .27, -.14, .14, -.2, .42, (.85, .84, .80), 'd', .9); box('metal', -.30, .30, -.17, .17, .42, 1.02, (1.55, 1.05, .06), dens=1.1); box('metal', -.02, .02, -.176, -.17, .47, .97, (1.1, .74, .05), dens=.4); box('metal', .10, .16, -.18, -.17, .68, .76, CZARNY, dens=.4)
x, y = hx(21.35, 3.75); tube('metal', [(x, y, g1(x, y) - .2), (x + .03, y, g1(x, y) + 1.45)], .032, (.62, .16, .10), 7, .5); x, y = hx(36.75, 3.4); tube('metal', [(x, y, g1(x, y) - .2), (x + .02, y + .01, g1(x, y) + 1.55)], .034, (.62, .16, .10), 7, .5)
for i in [i for i, k in enumerate(Q) if k[0] == 'metal' and k[4][:3] == (.2, .15, .1)]: pass
for x, y, z, c in ((-344.1, 1261.1, 29.8, (45.6, 33.7, 20.5)), (-353.3, 1266.0, 29.9, (45.6, 32.8, 19.1)), (-353.1, 1291.0, 29.9, (85.1, 68.1, 47.7))): LIGHTS.append(((x, y, z), None, .18, .18, tuple(v / max(c) for v in c), max(c) / .0152))      # latarnie z sąsiedniego sektora
print('działka', len(Q), {m: sum(k[0] == m for k in Q) for m in MATS if any(k[0] == m for k in Q)}, flush=True)
# ================= dane dla gry =================
BUD = [DOM.difference(OD((REC[0], -.3), (REC[1], -.3), (REC[1], REC[2] - .1), (REC[0], REC[2] - .1)))]; WODA = Polygon(); OBSZ = ODZ.buffer(1.5); NAWY = [(WJ.union(PLYP).buffer(1.2).difference(ODZ), 1), (TARP, 2), (WJ.union(PLYP), 1), (OD((REC[0], 0), (REC[1], 0), (REC[1], REC[2]), (REC[0], REC[2])), 2)]; KOR_ = Polygon(); CZYSTE = ODZ.difference(unary_union([Point(hx(20.75, 3.55)).buffer(.45), Point(hx(44.0, .55)).buffer(.5)]))      # stoi tylko skrzynka gazowa i wysoka studzienka: drzewa, tuje i płoty się uginają, a ściany domu liczy web/wnetrze.js
STREFY = [(OKR(*p), TRASA.project(Point(hx(*s)))) for p, s in ((((19.5, -.6), (39.7, -.6), (39.7, 5), (15, 5), (15, 3)), (30, 4.8)), (((39.7, 5), (50, 5), (50, -18), (39.7, -18)), (43.8, -3)))]; SO = list(np.linspace(1.5, TRASA.length - 1.5, 22)); SZER = lambda s: 9; MAPA = [XG[0], YG[0], XG[1], YG[1]]; _s = hx(20.8, 6.2); _c = hx(31.5, -1.5); META = dict(doswietl=[[round(float(v), 2) for v in k] for k in DOSW], miejsce=['Dom szwagra', [round(_s[0], 1), round(_s[1], 1), round(math.atan2(_c[0] - _s[0], _c[1] - _s[1]), 3)]], granica=[[round(x, 2), round(-y, 2)] for x, y in ODZ.exterior.coords[:-1]],
    wnetrze=dict(o=[round(float(v), 4) for v in dom_(0, 0)], ea=[round(float(a - b), 5) for a, b in zip(dom_(1, 0), dom_(0, 0))], eb=[round(float(a - b), 5) for a, b in zip(dom_(0, 1), dom_(0, 0))], zf=ZF, gr=GR, w=W, g=G, otwory=OTW, meble=MEB,      # ściany i ciężkie rzeczy: a0, a1, b0, b1
    mury=[[0, 1.01, 0, .5], [6.09, 6.85, 0, .5], [0, GR, 0, G], [6.65, 6.85, 0, G], [0, 6.85, G - GR, G], [6.85, 11.35, 1.5, 4.35], [6.85, 7.4, 0, 1.5], [11.2, 11.35, 0, 1.5], [11.35, W, 0, GR], [W - GR, W, 0, G], [6.85, W, G - GR, G]], garaz=dict(a=[ON[0][0], ON[0][1]], b=[GR, G - GR], a1=6.65, z=-.2, h=round((ON[0][3] + .26) / 5, 4), zt=2.02, r=.30, bt=.46, z0=-.22), graty=[[6.18, 6.65, 2.95, 6.55], [.42, 1.2, 8.15, 8.98], [11.35, 11.77, 1.75, 3.75], [11.5, 14.5, .42, 1.42], [13.6, 14.5, 1.4, 2.35], [6.85, 7.47, 4.42, 8.98], [6.85, 9.38, 8.4, 8.98], [9.22, 10.25, 5.48, 7.92]])); NAPISY = []
_m = dom_(4.55, 4.75); OBI.append(dict(t='mondeo', p=[round(_m[0], 3), round(_m[1], 3), round(ZF - .19, 3)], a=round(math.atan2(dom_(0, 0)[1] - dom_(0, 1)[1], dom_(0, 0)[0] - dom_(0, 1)[0]), 4), c=[.080, .083, .088]))      # przodem do bramy
