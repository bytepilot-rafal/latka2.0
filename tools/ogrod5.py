"""Ogród przy Pogodnej 5 według zdjęć: osobna siatka z własnymi materiałami (web/ogrod.js), cienie w zakamarkach policzone w wierzchołkach.
Układ domu: u wzdłuż elewacji (0 = wschodni szczyt), t w głąb działki od lica od ulicy, z nad progiem.
Użycie: python ogrod5.py <web/assets> [--szybko]      najpierw ogrod_tekstury.py i ogrod_liscie.py --sklej"""
import sys, math, json, zlib, base64, random, numpy as np
from pathlib import Path
from PIL import Image
from shapely.geometry import Polygon, Point, box, LineString
from shapely import affinity
A = Path(sys.argv[1]); SZ = '--szybko' in sys.argv; R = random.Random(12); los = R.uniform; V = lambda *a: np.array(a, float); PI = math.pi; sin, cos = math.sin, math.cos
I = json.load(open(A / 'pogodna.json')); U5 = np.array((-333.9, 1248.2)); FX = np.array((-.3333, -.9428)); FY = np.array((.9428, -.3333)); Z5 = 23.34
te = I['teren']; nx, ny = te['nx'], te['ny']; gr = np.frombuffer(zlib.decompress(base64.b64decode(I['grunt'])), 'u1'); H = np.array([np.cumsum(gr[j * nx:(j + 1) * nx].astype('u2') + (gr[nx * ny + j * nx:nx * ny + (j + 1) * nx].astype('u2') << 8), dtype='u2') for j in range(ny)]).astype('u2') / 200. - 5
def xy(u, t): return U5[0] + FX[0] * t - FY[0] * u, U5[1] + FX[1] * t - FY[1] * u
def g(u, t):
    x, y = xy(u, t); a, b = (x - te['x']) / 2, (y - te['y']) / 2; i, j = int(a), int(b); p, q = a - i, b - j; return float((H[j, i] * (1 - p) + H[j, i + 1] * p) * (1 - q) + (H[j + 1, i] * (1 - p) + H[j + 1, i + 1] * p) * q) - Z5
print('teren', [(p, round(g(*p), 2)) for p in ((4, 9), (4, 12), (-3.4, 8), (-5.6, 12), (-12, 4), (-17, 7), (17, 10), (20, 3), (20, 14), (8, 15), (-20, 13))])
WYS = {k: np.asarray(Image.open(A / f'ogrod-{k}.webp'))[..., 3] / 255. for k in ('kamien', 'kora')}
def hs(k, u, v): a = WYS[k]; n = a.shape[0]; return a[int(v * n) % n, int(u * n) % n]
M = {}; BRYLY = []      # materiał -> czworokąty; BRYLY: twarde miejsca (wielokąt u,t)
def nrm(a): return a / (np.linalg.norm(a) + 1e-12)
def Q(mat, P, n=None, uv=None, col=(1, 1, 1), ext=(.1, .04), piv=None, ao=None):
    P = np.array(P, float)
    if n is None: n = np.cross(P[2] - P[0], P[3] - P[1]) if len(P) == 4 else np.cross(P[1] - P[0], P[2] - P[0])
    n = np.array(n, float); n = np.repeat(nrm(n)[None], len(P), 0) if n.ndim == 1 else n
    if len(P) == 3: P = P[[0, 1, 2, 2]]; n = n[[0, 1, 2, 2]]; uv = None if uv is None else np.array(uv)[[0, 1, 2, 2]]
    if np.cross(P[1] - P[0], P[2] - P[0]) @ n.mean(0) < 0: P = P[::-1]; n = n[::-1]; uv = None if uv is None else np.array(uv)[::-1]
    c = np.array(col, float); c = np.repeat(c[None], 4, 0) if c.ndim == 1 else c; M.setdefault(mat, []).append((P, n, np.zeros((4, 2)) if uv is None else np.array(uv, float), c, ext, piv, ao))
SK = dict(kamien=1.6, kora=.62, farba=1.0, deski=1.0, ziemia=1.2, trawnik=1.8, gladki=1., plot=1.)
def sciana(mat, poly, o, ex, ey, krok=.055, wyp=0., col=(1, 1, 1), ext=(.12, .04), prz=(0, 0), barwa=None, sk=1.):
    """płaska ściana w kształcie wielokąta (współrzędne wzdłuż ex, ey) z wypukłością z tekstury; przy krawędziach wypukłość maleje"""
    o, ex, ey = np.array(o, float), nrm(np.array(ex, float)), nrm(np.array(ey, float)); n = np.cross(ex, ey); x0, y0, x1, y1 = poly.bounds; s = SK[mat] / sk; br = poly.boundary
    kx, ky = (krok, krok) if np.isscalar(krok) else krok; ax = np.arange(math.floor(x0 / kx), math.ceil(x1 / kx)); ay = np.arange(math.floor(y0 / ky), math.ceil(y1 / ky)); ce = {}
    def pt(a, b):
        k = (round(a, 4), round(b, 4))
        if k not in ce: uv = ((a + prz[0]) / s, (b + prz[1]) / s); h = 0 if not wyp else (hs(mat, *uv) - .45) * wyp * min(1, br.distance(Point(a, b)) / .03); c = np.array(col, float) if barwa is None else np.array(col) * np.array(barwa(a, b)); ce[k] = (o + ex * a + ey * b + n * h, uv, c)
        return ce[k]
    for i in ax:
        for j in ay:
            c = box(i * kx, j * ky, (i + 1) * kx, (j + 1) * ky)
            if poly.contains(c): L = [[(i * kx, j * ky), ((i + 1) * kx, j * ky), ((i + 1) * kx, (j + 1) * ky), (i * kx, (j + 1) * ky)]]
            else:
                w = c.intersection(poly); L = []
                for e in getattr(w, 'geoms', [w]):
                    if e.geom_type != 'Polygon' or e.area < 1e-7: continue
                    r = list(e.exterior.coords)[:-1]; r = r[::-1] if e.exterior.is_ccw is False else r; L += [[r[0], r[k], r[min(k + 1, len(r) - 1)], r[min(k + 2, len(r) - 1)]] for k in range(1, len(r) - 1, 2)]
            for r in L:
                p = [pt(*v) for v in r]; r3 = len({tuple(v[1]) for v in p}) < 4; p = p[:3] if r3 else p; Q(mat, [v[0] for v in p], n, [v[1] for v in p], [v[2] for v in p] if not r3 else [p[0][2], p[1][2], p[2][2], p[2][2]], ext)
def wstega(mat, pts, o, ex, ey, gl, krok=.055, wyp=0., col=(1, 1, 1), ext=(.12, .04), zamk=False, strona=1, sk=1.):
    """bok bryły: łamana (ex, ey) wyciągnięta w głąb (przeciw normalnej) o gl"""
    o, ex, ey = np.array(o, float), nrm(np.array(ex, float)), nrm(np.array(ey, float)); n = np.cross(ex, ey); P = [np.array(p, float) for p in pts]; P = P + [P[0]] if zamk else P; d = 0; s = SK[mat] / sk; m = max(1, round(gl / krok))
    ki = [(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]) for i in range(len(P))]; N = [nrm(np.array((k[1], -k[0]))) * strona for k in ki]
    for a, b in zip(range(len(P) - 1), range(1, len(P))):
        L = np.linalg.norm(P[b] - P[a]); kk = max(1, round(L / krok)); ost = L > .25
        for i in range(kk):
            q0, q1 = P[a] + (P[b] - P[a]) * i / kk, P[a] + (P[b] - P[a]) * (i + 1) / kk; np_ = nrm(np.array((P[b] - P[a])[[1, 0]]) * (1, -1)) * strona; n0, n1 = (np_, np_) if ost else (N[a], N[b])
            for j in range(m):
                z0, z1 = gl * j / m, gl * (j + 1) / m; R4 = []
                for q, l, nn, z in ((q0, d + L * i / kk, n0, z0), (q1, d + L * (i + 1) / kk, n1, z0), (q1, d + L * (i + 1) / kk, n1, z1), (q0, d + L * i / kk, n0, z1)):
                    uv = (l / s, z / s); w = (hs(mat, *uv) - .45) * wyp * min(1, z / .05, (gl - z) / .05 + .001) if wyp else 0; v3 = ex * nn[0] + ey * nn[1]; R4.append((o + ex * q[0] + ey * q[1] - n * z + v3 * w, v3, uv))
                Q(mat, [r[0] for r in R4], np.array([r[1] for r in R4]), [r[2] for r in R4], col, ext)
        d += L
def klocek(mat, c, ex, ey, ez, col, ext=(.15, .04), sl=0, faza=0., bez=(), piv=None, sk=1.):
    """prostopadłościan: półosie ex, ey, ez; słoje (v tekstury) wzdłuż osi sl; faza: ścięte krawędzie"""
    c, E = np.array(c, float), [np.array(v, float) for v in (ex, ey, ez)]; g_ = los(.88, 1.12); pr = (los(0, 5), los(0, 5)); D = [np.linalg.norm(e) for e in E]; f = [min(.45, faza / d) if faza else 0 for d in D]
    for i in range(3):
        a, b = (i + 1) % 3, (i + 2) % 3; a, b = (b, a) if a == sl else (a, b)
        for s in (1, -1):
            if (i, s) in bez: continue
            K = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; P = [c + E[i] * s + E[a] * x * (1 - f[a]) + E[b] * y * (1 - f[b]) for x, y in K]; Q(mat, P, E[i] * s, [(x * D[a] * sk + pr[0], y * D[b] * sk + pr[1]) for x, y in K], np.array(col) * g_, ext, piv)
    if faza:
        for i in range(3):      # fazy wzdłuż osi i
            a, b = (i + 1) % 3, (i + 2) % 3
            for x in (1, -1):
                for y in (1, -1):
                    p = lambda e, w: c + E[i] * e * (1 - f[i]) + (E[a] * x * (1 - f[a]) + E[b] * y if w else E[a] * x + E[b] * y * (1 - f[b])); Q(mat, [p(-1, 0), p(1, 0), p(1, 1), p(-1, 1)], E[a] / D[a] * x + E[b] / D[b] * y, [(pr[0], pr[1] - D[i]), (pr[0], pr[1] + D[i]), (pr[0] + .02, pr[1] + D[i]), (pr[0] + .02, pr[1] - D[i])], np.array(col) * g_ * 1.05, ext, piv)
def rura(mat, pts, r, col=(1, 1, 1), m=8, ext=(.3, .04), kon=False, sk=1., piv=None, bar=None):
    pts = [np.array(p, float) for p in pts]; r = list(r) if hasattr(r, '__len__') else [r] * len(pts); C = []; d = 0; h = None; ob = max(1, round(2 * PI * max(r) / SK.get(mat, 1) * sk)) if max(r) > .06 else 2 * PI * max(r) / SK.get(mat, 1) * sk
    for i, p in enumerate(pts):
        k = nrm(pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]); h = (V(0, 0, 1) if abs(k[2]) < .9 else V(1, 0, 0)) if h is None else h; a = nrm(h - k * (h @ k)); h = a; b = np.cross(k, a); d += np.linalg.norm(p - pts[i - 1]) if i else 0; C.append([(p + r[i] * (a * cos(w) + b * sin(w)), a * cos(w) + b * sin(w), (ob * j / m, d / SK.get(mat, 1) * sk)) for j, w in enumerate(np.linspace(0, 2 * PI, m + 1))])
    for i in range(len(pts) - 1):
        for j in range(m): q = [C[i][j], C[i][j + 1], C[i + 1][j + 1], C[i + 1][j]]; Q(mat, [v[0] for v in q], np.array([v[1] for v in q]), [v[2] for v in q], np.array(col) * (bar(pts[i][2]) if bar else 1), ext, piv)
    if kon:
        for i, s in ((0, -1), (len(pts) - 1, 1)): k = nrm(pts[1] - pts[0]) if i == 0 else nrm(pts[-1] - pts[-2]); [Q(mat, [pts[i], C[i][j][0], C[i][j + 1][0]], k * s, [(0, 0), (.02, 0), (.02, .02)], np.array(col) * (kon if not isinstance(kon, bool) else 1), ext, piv) for j in range(m)]
def kula(mat, c, r, col, sq=(1, 1, 1), szum=.12, n=(8, 5), ext=(.12, .04), sk=1., dol=-.35, z=0):
    """nieregularny kamień albo kępka: kula z zaburzeniami"""
    f = [(los(-2.2, 2.2), los(-2.2, 2.2), los(-2.2, 2.2), los(0, 6), los(.4, 1)) for _ in range(5)]; c = np.array(c, float); o = (los(0, 3), los(0, 3)); al = los(0, PI)
    def p(a, b): d = V(cos(b) * cos(a), cos(b) * sin(a), sin(b)); w = 1 + szum * sum(e * sin(d @ V(x, y, zz) * 1.6 + q) for x, y, zz, q, e in f) * .6; q = d * w * r * np.array(sq); q = V(q[0] * cos(al) - q[1] * sin(al), q[0] * sin(al) + q[1] * cos(al), q[2]); return c + q
    N1, N2 = n; B = np.linspace(dol * PI / 2, PI / 2, N2 + 1); S = {}
    def w(i, j):
        k = (i % N1, j)
        if k not in S: a, b = 2 * PI * i / N1, B[j]; e = .05; x = p(a, b); S[k] = (x, nrm(np.cross(p(a + e, b) - p(a - e, b), p(a, b + e) - p(a, b - e))) if j < N2 else V(0, 0, 1))
        return S[k]
    for i in range(N1):
        for j in range(N2): q = [w(i, j), w(i + 1, j), w(i + 1, j + 1), w(i, j + 1)]; Q(mat, [v[0] for v in q], np.array([v[1] for v in q]), [((i + a) / N1 * 6.28 * r * sk / SK[mat] + o[0], B[j + b] * r * sk / SK[mat] + o[1]) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))], col, ext)
def karta(k, p, os_, bok, L, W, col=(1, 1, 1), piv=None, n=None, ao=(1, 1), mat='krzew', kier=True, przy=(0, 1)):
    """płaszczyzna z rośliną: kier = rośnie od p wzdłuż os_, inaczej p jest środkiem kępy"""
    p, a, b = np.array(p, float), nrm(np.array(os_, float)), nrm(np.array(bok, float)); c, w = k % 4, k // 4; e = .004; x0, x1 = (c + e + przy[0] * .25 * 0) / 4, (c + 1 - e) / 4; y0, y1 = (w + e) / 4, (w + 1 - e) / 4
    p0 = p if kier else p - a * L / 2; P = [p0 - b * W / 2, p0 + a * L - b * W / 2, p0 + a * L + b * W / 2, p0 + b * W / 2]; nn = n if n is not None else np.cross(a, b); uv = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; c0 = np.array(col, float); Q(mat, P, nn, uv, c0, (.0, .04), piv if piv is not None else p, [ao[0], ao[1], ao[1], ao[0]])
def roslina(k, u, t, h, w=None, ile=3, col=(1, 1, 1), poch=.25, ao=(.35, 1), z=None, zm=.15):
    """kępka z kart kierunkowych rosnących do góry"""
    z = g(u, t) if z is None else z; w = w or h; a0 = los(0, PI)
    for i in range(ile): a = a0 + PI * i / ile + los(-.2, .2); b = V(cos(a), sin(a), 0); d = V(-sin(a), cos(a), 0) * los(-poch, poch); s = los(1 - zm, 1 + zm); cc = np.array(col) * los(.85, 1.15); karta(k, (u, t, z - .02), V(0, 0, 1) + d, b, h * s, w * s, cc, V(u, t, z), nrm(V(d[0], d[1], .9)), ao)
def kopula(k, u, t, r, h, ile, sz, col=(1, 1, 1), z=None, plask=.75, dol=.25, ao0=.45):
    """krzew: karty z kępami liści na powierzchni i w środku bryły"""
    z = g(u, t) if z is None else z; pv = V(u, t, z)
    for i in range(ile):
        a = i * 2.39996 + los(-.3, .3); f = (i + .5) / ile; y = -dol + (1 + dol) * f; q = math.sqrt(max(0, 1 - y * y)); d = V(q * cos(a), q * sin(a), y); s = los(.62, 1.0); p = V(u, t, z + h * .5) + d * V(r, r, h * .5) * s; p[2] = max(p[2], z + sz * .22); n = nrm(d + V(0, 0, .35) + V(los(-.3, .3), los(-.3, .3), los(-.2, .2))); o = nrm(np.cross(n, V(los(-1, 1), los(-1, 1), .3))); b = np.cross(n, o); S = sz * los(.8, 1.2); j = (.55 + .45 * s) * (.78 + .30 * (p[2] - z) / h); karta(k, p, o, b, S, S, np.array(col) * los(.88, 1.14), pv, nrm(d + V(0, 0, .25)), [min(1, max(ao0, j))] * 2, kier=False)
# ================= grunt =================
DOM = box(-.06, -.05, 13.46, 8.76); TARAS = box(1.0, 8.70, 7.8, 11.78); DZ = Polygon([(-21.8, -3.3), (-1.2, -3.0), (-.9, .2), (-.06, .3), (-.06, 8.74), (13.46, 8.74), (13.46, .4), (14.2, -1.0), (19.85, -3.4), (19.95, 18.7), (-1.2, 18.4), (-1.6, 18.5), (-14.6, 18.5), (-21.8, 14.4)])
slad = lambda s: V(-17.0 + 4.7 * (3 * s ** 2 - 2 * s ** 3), -3.4 + 9.6 * s); SL = [slad(s) for s in np.linspace(0, 1, 30)]; LS = [LineString([p + (d, 0) for p in SL]) for d in (-.82, .82)]; LM = LineString(SL)
GRZ = Polygon([(-19.3, 4.4), (-15.7, 4.2), (-15.6, 11.0), (-19.2, 11.1)]); GRZ2 = Polygon([(-21.2, 11.2), (-15.4, 11.1), (-15.2, 13.9), (-21.3, 14.0)]); TUL = Polygon([(-14.7, 7.4), (-13.0, 6.9), (-12.2, 8.6), (-12.5, 11.4), (-14.4, 11.6)]); WYS_ = Polygon([(-.2, 13.0), (1.6, 11.95), (4.0, 12.4), (5.0, 13.5), (4.2, 14.9), (1.8, 15.5), (0, 14.7)]); RAB = Polygon([(8.0, 8.7), (13.5, 8.7), (13.6, 9.6), (11, 9.9), (8.1, 9.6)]); RAZ = Polygon([(18.9, -3.4), (20, -3.4), (20, 8.0), (19.1, 8.0), (18.7, 3)]); OCZ = affinity.scale(Point(-3.4, 8.0).buffer(1, 24), 1.05, .78); PIA = affinity.rotate(box(-6.75, 11.35, -4.65, 13.45), 8, 'center'); PIEC = box(15.85, 8.95, 18.0, 13.3)
GL = [(GRZ, .28), (GRZ2, .5), (TUL, .3), (WYS_, .35), (RAB, .3), (RAZ, .35), (OCZ.buffer(.32), .2), (PIA.buffer(.10), .22), (PIEC.buffer(.25), .5), (box(17.8, 8.6, 20, 14.4), .5)]
def fun(x, y, s=0): return .5 + .25 * (sin(x * 1.7 + s) * cos(y * 1.3 - s) + sin(x * .63 - y * .8 + 2 * s)) 
def ubyte(u, t):
    p = Point(u, t); w = 0
    for l in LS: w = max(w, .92 * math.exp(-(l.distance(p) / .24) ** 2) * (.72 + .5 * fun(u * 3, t * 2.2, 3)))
    w = max(w, .30 * math.exp(-(LM.distance(p) / 1.0) ** 2))
    for q, m in GL: d = q.boundary.distance(p) * (-1 if q.contains(p) else 1); w = max(w, min(1, max(0, .62 - d / m)))
    w = max(w, .75 * math.exp(-(abs(t - 12.1) / .5) ** 2) * (1 < u < 8) * fun(u * 2, t, 1), .6 * math.exp(-((u - 15.1) ** 2 + (t - 10.6) ** 2) / .9) * fun(u * 3, t * 3, 5) * 1.3); w = max(w, .55 * max(0, fun(u * .55, t * .7, 9) - .70) * 2.2 * fun(u * 2.7, t * 2.9, 4)); return min(1, w)
def grunt_():
    k = .5; dz = DZ.difference(DOM).difference(TARAS.buffer(-.03)).difference(OCZ.buffer(-.12)); br = DZ.boundary; ce = {}
    def pt(u, t):
        q = (round(u, 3), round(t, 3))
        if q not in ce: p = Point(u, t); w = ubyte(u, t); ce[q] = (V(u, t, g(u, t) + .035 - .03 * w * (LM.distance(p) < 1.3)), w, min(1, br.distance(p) / .9), .92 + .2 * (fun(u * .3, t * .35, 7) - .5))
        return ce[q]
    x0, y0, x1, y1 = dz.bounds; gest = [l.buffer(.7) for l in LS] + [q.boundary.buffer(.45) for q, _ in GL]; from shapely.ops import unary_union; from shapely.prepared import prep; ge = prep(unary_union(gest)); dp = prep(dz)
    for i in range(math.floor(x0 / k), math.ceil(x1 / k)):
        for j in range(math.floor(y0 / k), math.ceil(y1 / k)):
            c = box(i * k, j * k, i * k + k, j * k + k)
            if not dp.intersects(c): continue
            m = 3 if ge.intersects(c) and not SZ else 1
            for a in range(m):
                for b in range(m):
                    c = box(i * k + a * k / m, j * k + b * k / m, i * k + (a + 1) * k / m, j * k + (b + 1) * k / m); w = c if dp.contains(c) else c.intersection(dz)
                    for e in getattr(w, 'geoms', [w]):
                        if e.geom_type != 'Polygon' or e.area < 1e-6: continue
                        r = list(e.exterior.coords)[:-1]; r = [r[1], r[2], r[3], r[0]] if len(r) == 4 else r
                        for z in range(1, len(r) - 1, 2):
                            p = [pt(*r[v]) for v in (0, z, min(z + 1, len(r) - 1), min(z + 2, len(r) - 1))]; M.setdefault('grunt', []).append((np.array([v[0] for v in p])[::1], np.repeat(V(0, 0, 1)[None], 4, 0), np.array([v[0][:2] / 1.8 for v in p]), np.array([[v[3]] * 3 for v in p]), np.array([[v[1], v[2]] for v in p]), None, None))
grunt_(); print('grunt', len(M['grunt']))
# ================= taras i stolik =================
zt = max(g(4.4, 9), g(4.4, 11.6), g(1.2, 11.6), g(7.6, 11.6)) + .05; print('taras z', round(zt, 2)); T0 = .42
for i in range(16):
    for j in range(7): u, t = 1.05 + T0 * (i + .5), 8.76 + T0 * (j + .5); b = los(.90, 1.10); klocek('ziemia', (u, t, zt - .02 + los(-.002, .002)), (T0 / 2 - .004, 0, 0), (0, T0 / 2 - .004, 0), (0, 0, .02), np.array((1.42, 1.72, 2.12)) * .84 * b, (.22, .05), faza=.004, bez=((2, -1),), sk=.55)
Q('gladki', [(1.0, 8.7, zt - .012), (7.8, 8.7, zt - .012), (7.8, 11.74, zt - .012), (1.0, 11.74, zt - .012)], (0, 0, 1), None, (.12, .115, .105))
for a, b, c, d in ((1.0, 11.735, 7.82, 11.79), (.96, 8.72, 1.01, 11.79), (7.81, 8.72, 7.86, 11.79)): klocek('ziemia', ((a + c) / 2, (b + d) / 2, zt - .13), ((c - a) / 2, 0, 0), (0, (d - b) / 2, 0), (0, 0, .135), (1.25, 1.5, 1.85), (.15, .04), faza=.006, sk=.5)
def stol(u, t, z, r, h, blat, noga):
    n = 28; K = [(r * cos(2 * PI * i / n), r * sin(2 * PI * i / n)) for i in range(n + 1)]
    for i in range(n): a, b = K[i], K[i + 1]; Q('gladki', [(u, t, z + h), (u + a[0], t + a[1], z + h), (u + b[0], t + b[1], z + h)], (0, 0, 1), [(0, 0), a, b], blat, (.55, .05))
    rura('gladki', [(u + a * 1.004, t + b * 1.004, z + h - .008) for a, b in K], .013, noga, 6, (.5, .06))
    for i in range(3): a = 2 * PI * i / 3 + .4; rura('gladki', [(u + .72 * r * cos(a), t + .72 * r * sin(a), z + h - .01), (u + .30 * r * cos(a), t + .30 * r * sin(a), z + h * .5), (u + .78 * r * cos(a), t + .78 * r * sin(a), z + .01)], .011, noga, 6, (.5, .06))
    rura('gladki', [(u + .30 * r * cos(a), t + .30 * r * sin(a), z + h * .5) for a in np.linspace(0, 2 * PI, 13)], .007, noga, 5, (.5, .06)); BRYLY.append(Point(u, t).buffer(r * .8))
def krzeslo(u, t, z, a, col=(.035, .27, .17)):
    """metalowe krzesło ogrodowe z półokrągłym oparciem z prętów"""
    f, b = V(cos(a), sin(a), 0), V(-sin(a), cos(a), 0); o = V(u, t, z); up = V(0, 0, 1); e = (.45, .05); P = lambda x, y, h: o + f * x + b * y + up * h
    for y in np.linspace(-.20, .20, 9): klocek('gladki', P(.01, y, .43), f * .205, b * .017, up * .005, col, e)
    rura('gladki', [P(.205 * cos(w) * (1.05), .235 * sin(w), .427) for w in np.linspace(0, 2 * PI, 17)], .011, col, 6, e)
    for x, y in ((.20, .19), (.20, -.19), (-.18, .19), (-.18, -.19)): rura('gladki', [P(x, y, .43), P(x * 1.2, y * 1.12, 0)], .011, col, 6, e)
    W = np.linspace(PI * .5 - .35, PI * 1.5 + .35, 15); rura('gladki', [P(-.02 + .255 * cos(w), .265 * sin(w), .74 - .10 * max(0, cos(w) + .15)) for w in W], .014, col, 6, e); rura('gladki', [P(-.02 + .25 * cos(w), .262 * sin(w), .56) for w in W], .008, col, 5, e)
    for w in W[1:-1]: rura('gladki', [P(-.01 + .215 * cos(w), .225 * sin(w), .43), P(-.02 + .255 * cos(w), .265 * sin(w), .735 - .10 * max(0, cos(w) + .15))], .006, col, 4, e)
    for s in (W[0], W[-1]): rura('gladki', [P(-.02 + .255 * cos(s), .265 * sin(s), .74), P(.19, .20 * (1 if sin(s) > 0 else -1), .43)], .012, col, 5, e)
    BRYLY.append(Point(u, t).buffer(.24))
stol(2.75, 10.15, zt, .36, .71, (.60, .60, .57), (.10, .10, .105)); krzeslo(2.75 - .62, 10.2, zt, 0.05); krzeslo(2.95, 10.15 + .64, zt, -1.75)
rura('ziemia', [(2.80, 10.10, zt + .71), (2.80, 10.10, zt + .72), (2.80, 10.10, zt + .80), (2.80, 10.10, zt + .815), (2.80, 10.10, zt + .80)], [.045, .055, .072, .076, .066], (2.6, 1.25, .75), 14, (.2, .04)); kopula(14, 2.80, 10.10, .11, .16, 7, .17, z=zt + .79)
def donica(u, t, z, r, h, k, hr, w, col=(2.5, 1.2, .72), kop=False):
    rura('ziemia', [(u, t, z), (u, t, z + .01), (u, t, z + h * .86), (u, t, z + h * .87), (u, t, z + h), (u, t, z + h - .02)], [r * .62, r * .72, r * .93, r, r * 1.03, r * .88], col, 18, (.2, .04)); Q('ziemia', [(u - r * .7, t - r * .7, z + h * .9), (u + r * .7, t - r * .7, z + h * .9), (u + r * .7, t + r * .7, z + h * .9), (u - r * .7, t + r * .7, z + h * .9)], (0, 0, 1), [(0, 0), (.2, 0), (.2, .2), (0, .2)], (.35, .33, .3)); (kopula(k, u, t, w, hr, 12, w * 1.35, z=z + h * .85) if kop else roslina(k, u, t, hr, w, 4, z=z + h * .88)); BRYLY.append(Point(u, t).buffer(r))
donica(7.35, 9.15, zt, .19, .33, 15, .42, .26, kop=True); donica(7.45, 9.75, zt, .15, .26, 14, .28, .20, kop=True); donica(1.4, 9.1, zt, .20, .36, 6, .75, .8)
# ================= oczko wodne z fontanną =================
cu, ct = -3.4, 8.0; zw = min(g(cu + a, ct + b) for a in (-1, 0, 1) for b in (-.8, 0, .8)) + .05; N = 32; el = lambda a, k, d=0: (cu + 1.05 * k * cos(a) * (1 + .07 * sin(3 * a + 1)), ct + .78 * k * sin(a) * (1 + .06 * cos(2 * a)))
for i in range(N):
    a, b = 2 * PI * i / N, 2 * PI * (i + 1) / N
    for (k0, z0), (k1, z1) in zip(((1.30, -.16), (1.10, .06), (1.0, .02), (.93, -.14), (.72, -.30)), ((1.10, .06), (1.0, .02), (.93, -.14), (.72, -.30), (0, -.36))): P = [(*el(a, k0), zw + z0), (*el(b, k0), zw + z0), (*el(b, k1), zw + z1), (*el(a, k1), zw + z1)]; Q('ziemia', P if k1 else P[:3], V(-cos(a), -sin(a), 1.6), [(p[0] * .8, p[1] * .8) for p in (P if k1 else P[:3])], (.30, .34, .27) if z1 < -.1 else (.8, .8, .76), (.3, .04))
    Q('woda', [(cu, ct, zw), (*el(a, .985), zw), (*el(b, .985), zw)], (0, 0, 1), [(0, 0), (cos(a), sin(a)), (cos(b), sin(b))])
KAM = [(.62, .56, .55), (.92, .56, .46), (.50, .50, .55), (1.0, .82, .66), (.70, .62, .60), (.80, .50, .44), (.55, .58, .60)]
def glaz(u, t, r, z=None, wt=.3, col=None, n=(9, 5)): z = g(u, t) if z is None else z; c = col or R.choice(KAM); kula('kamyk', (u, t, z + r * .10), r, np.array(c) * los(.85, 1.15), (1, los(.68, .95), los(.52, .75)), .16, n, (.18, .04), 1.)
SK['kamyk'] = .5
for i in range(27): a = 2 * PI * i / 27 + los(-.05, .05); p = el(a, los(1.08, 1.16)); glaz(*p, los(.09, .165), zw + .05)
for i in range(17): a = los(0, 6.28); p = el(a, los(1.27, 1.42)); glaz(*p, los(.05, .10))
FU, FT = cu - .18, ct - .14; rura('ziemia', [(FU, FT, zw - .30), (FU, FT, zw + .03), (FU, FT, zw + .05), (FU, FT, zw + .16), (FU, FT, zw + .18), (FU, FT, zw + .165)], [.10, .085, .060, .055, .15, .125], (1.6, 1.85, 2.1), 18, (.35, .05)); rura('gladki', [(FU, FT, zw + .16), (FU, FT, zw + .215)], .010, (.45, .33, .16), 8, (.6, .3)); rura('ziemia', [(FU, FT, zw - .3), (FU, FT, zw - .02), (FU, FT, zw + .01)], [.24, .22, .02], (1.0, 1.1, 1.15), 14)
FON = dict(p=[FU, FT, zw + .215], w=zw)
for k in range(9):      # liście grzybieni
    a = los(1.0, 4.4); q = los(.35, .78); p = el(a, q); r = los(.065, .11); o = los(0, 6.28); K = [(p[0] + r * cos(o + x), p[1] + r * sin(o + x), zw + .006 + .002 * k) for x in np.linspace(.22, 6.06, 13)]; [Q('gladki', [(*p, zw + .005 + .002 * k), K[i], K[i + 1]], (0, 0, 1), None, (.045, .12, .025), (.45, .04)) for i in range(12)]
for a, k, h, w, n in ((2.2, 7, .85, .5, 3), (2.75, 7, .75, .45, 3), (3.4, 6, .55, .8, 4), (1.2, 5, .42, .62, 5), (.4, 5, .36, .55, 5), (4.6, 6, .42, .65, 4), (5.4, 5, .38, .55, 5), (1.75, 12, .4, .4, 4), (3.9, 14, .25, .3, 3)): p = el(a, 1.42); roslina(k, *p, h, w, n, poch=.55 if k == 5 else .3)
BRYLY.append(OCZ.buffer(.10))
# ================= piaskownica =================
ZI = (.030, .19, .038); a8 = math.radians(8); pe, pf = V(cos(a8), sin(a8), 0), V(-sin(a8), cos(a8), 0); pc = V(-5.70, 12.40, 0); zp = min(g(-6.8, 11.3), g(-4.6, 11.3), g(-6.8, 13.5), g(-4.6, 13.5)) - .02; ps = lambda x, y, z: V(pc[0], pc[1], zp + z) + pe * x + pf * y; up = V(0, 0, 1); zd = (.28, .045)
for s in (-1, 1):
    for z in (.085, .245): klocek('farba', ps(0, s * 1.0, z), pe * 1.03, pf * .014, up * .076, ZI, zd, 0, .004); klocek('farba', ps(s * 1.0, 0, z), pf * .985, pe * .014, up * .076, ZI, zd, 0, .004)
    if s < 0: klocek('farba', ps(0, s * .95, .335), pe * 1.05, pf * .085, up * .013, np.array(ZI) * 1.15, zd, 0, .004)
    klocek('farba', ps(s * .95, -.02, .334), pf * .90, pe * .085, up * .013, np.array(ZI) * 1.15, zd, 0, .004)
for y, z in ((.80, .40), (.96, .405)): klocek('farba', ps(0, y, z), pe * 1.05, pf * .073, up * .014, np.array(ZI) * 1.2, zd, 0, .005)      # siedzisko z dwóch desek
os_ = nrm(pf * .24 + up); on = np.cross(pe, os_)
for h in (.17, .36): klocek('farba', ps(0, 1.06, .42) + os_ * h, pe * 1.05, os_ * .082, on * .013, np.array(ZI) * 1.15, zd, 0, .005)
for x in (-.92, 0, .92): klocek('farba', ps(x, 1.09, .10) + os_ * .39, os_ * .42, pe * .035, on * .018, ZI, zd, 0, .004)
SKI = 22; f_ = lambda x, y: .15 + .10 * math.exp(-((x + .25) ** 2 + (y - .1) ** 2) / .16) + .05 * math.exp(-((x - .5) ** 2 + (y + .45) ** 2) / .05) - .05 * math.exp(-((x - .35) ** 2 + (y - .3) ** 2) / .06) + .015 * sin(x * 9 + y * 5) + .011 * sin(x * 17 - y * 13) + .008 * sin(y * 23 + x * 3)
for i in range(SKI):
    for j in range(SKI): X = [(-1 + 2 * a / SKI, -1 + 2 * b / SKI) for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]; Q('ziemia', [ps(x * .985, y * .985, f_(x, y)) for x, y in X], np.array([nrm(pe * -(f_(x + .02, y) - f_(x - .02, y)) / .04 + pf * -(f_(x, y + .02) - f_(x, y - .02)) / .04 + up) for x, y in X]), [(x * .7, y * .7) for x, y in X], (2.15, 2.2, 2.25), (.05, .04))
def wiadro(x, y, c, r=.075, h=.13, ob=(.62, .02, .02), wal=None):
    b = ps(x, y, f_(x, y) - .01); k = nrm(up + pe * (wal[0] if wal else .04) + pf * (wal[1] if wal else .06)); b = b + up * (r * .9 if wal else 0); rura('gladki', [b, b + k * .002, b + k * h, b + k * (h + .008), b + k * h, b + k * .02], [.001, r * .72, r, r * 1.09, r * .94, r * .66], c, 18, (.5, .05)); a = nrm(np.cross(k, pe)); e = np.cross(k, a); rura('gladki', [b + k * h + a * r * 1.05 * cos(w) + (k * .8 + e * .6) * r * 1.0 * sin(w) for w in np.linspace(0, PI, 11)], .0045, ob, 5, (.5, .05))
def lopatka(x, y, a, c, h=.0):
    d = pe * cos(a) + pf * sin(a); e = np.cross(up, d); b = ps(x, y, f_(x, y) + .02); d = nrm(d + up * .25); rura('gladki', [b, b + d * .16], .009, c, 8, (.5, .05)); rura('gladki', [b + d * .16 + e * .028 * cos(w) + d * .028 * (1 + sin(w)) for w in np.linspace(0, 2 * PI, 11)], .007, c, 6, (.5, .05)); klocek('gladki', b - d * .045, d * .05, e * .036, np.cross(d, e) * .004, c, (.5, .05), faza=.003)
wiadro(.45, -.40, (.80, .50, .012)); wiadro(.10, -.62, (.62, .02, .018), ob=(.8, .5, .01), wal=(1.8, .4)); wiadro(-.55, .25, (.03, .25, .55), .065, .11, (.8, .8, .8)); lopatka(.62, -.12, 2.4, (.05, .42, .10)); lopatka(-.15, -.35, .6, (.02, .20, .60)); lopatka(.30, .30, 3.6, (.62, .02, .02))
for k in range(4): x, y = .62 + .13 * (k % 2), .42 + .14 * (k // 2); kula('ziemia', ps(x, y, f_(x, y) + .015), .048, (1.9, 1.95, 2.0), (1, 1, .8), .05, (10, 5), (.05, .04))      # babki z piasku
BRYLY.append(PIA)
# ================= piec z polnego kamienia =================
PU, PT = 16.0, 10.35; zo = max(g(PU, PT + s) for s in (-1, 0, 1, 2.6)) - .02; ex, ey, no = V(0, -1, 0), V(0, 0, 1), V(-1, 0, 0); pk = lambda s, d, z: V(PU + d, PT - s, zo + z); KK = .05 if not SZ else .10; KW = dict(krok=KK, wyp=.055)
luk = lambda x0, x1, z0, zs, zt_, n=14: [(x0, z0), (x0, zs)] + [((x0 + x1) / 2 - (x1 - x0) / 2 * cos(a), zs + (zt_ - zs) * sin(a)) for a in np.linspace(0, PI, n)][1:-1] + [(x1, zs), (x1, z0)]
def bryla(ob, d, gl, otwory=(), tyl=False, col=(1, 1, 1), wst=True, prz=(0, 0)):
    p = Polygon(ob)
    for o in otwory: p = p.difference(Polygon(o))
    sciana('kamien', p, pk(0, d, 0), ex, ey, col=col, prz=prz, **KW); i0 = next((i for i, (a, b) in enumerate(zip(ob, ob[1:])) if a[1] <= -.09 and b[1] <= -.09), None)
    if wst: wstega('kamien', ob if i0 is None else ob, pk(0, d, 0), ex, ey, gl, col=col, strona=-1, **KW)
nis = luk(-.86, .42, -.1, .22, .70); BA = [(-1.18, -.1), (-1.18, .90), (1.18, .90), (1.18, -.1)]; bryla(BA, 0, 2.0, [nis])
def wneka(ob, d, gl, col, mat='kamien', tyl=(.10, .09, .085)): wstega(mat, ob, pk(0, d, 0), ex, ey, gl, .09, 0, col, strona=1); sciana('gladki', Polygon(ob), pk(0, d + gl, 0), ex, ey, .25, 0, tyl)
wneka(nis, 0, .85, (.55, .50, .47))
# blat: płaskie kamienie w zaprawie, z wierzchu osmolone, z przodu jasna krawędź
osm = lambda a, b: np.array((1, 1, 1)) * (.55 + .45 * min(1, abs(a) / .95) ** 1.5 + .12 * fun(a * 6, b * 6)); sciana('kamien', box(-1.22, -.47, 1.22, .05), pk(0, 0, .985), ex, (-1, 0, 0), .05, .03, (.92, .86, .82), barwa=osm, prz=(.3, .7)); sciana('kamien', box(-1.22, .895, 1.22, .985), pk(0, -.05, 0), ex, ey, .045, .02, (1.35, 1.3, 1.25), prz=(.2, .33)); [sciana('kamien', box(-.05, .895, .47, .985), pk(s * 1.22, 0, 0), (s * -1 * -1, 0, 0) if s > 0 else (-1, 0, 0), ey, .045, .02, (1.2, 1.15, 1.1)) for s in (1,)]; Q('kamien', [pk(-1.22, -.05, .895), pk(1.22, -.05, .895), pk(1.22, 0, .895), pk(-1.22, 0, .895)], (0, 0, -1), None, (.5, .5, .5)); sciana('kamien', box(-.47, .895, .05, .985), pk(-1.22, 0, 0), (-1, 0, 0), ey, .045, .02, (1.2, 1.15, 1.1))
ot = luk(-.52, .52, .99, 1.38, 1.90, 20); rn = random.Random(3); ram = [(-1.02, .95), (-1.02, 1.30), (-1.03, 1.62), (-1.02, 1.93), (-.94, 2.07), (-.90, 2.10), (-.80, 2.27), (-.74, 2.30), (-.62, 2.46), (-.54, 2.49), (-.42, 2.61), (-.42, 2.64), (.42, 2.64), (.42, 2.61), (.54, 2.49), (.62, 2.46), (.74, 2.30), (.80, 2.27), (.90, 2.10), (.94, 2.07), (1.02, 1.93), (1.03, 1.62), (1.02, 1.30), (1.02, .95)]
ob = [];      # obrys z drobnymi nierównościami, jak kamienie na krawędzi
for a, b in zip(ram, ram[1:]): n = max(1, round(math.dist(a, b) / .09)); ob += [(a[0] + (b[0] - a[0]) * i / n + rn.uniform(-.012, .012), a[1] + (b[1] - a[1]) * i / n + rn.uniform(-.010, .010)) for i in range(n)]
ob.append(ram[-1]); bryla(ob, .45, 1.35, [ot], prz=(.55, .15)); KO = [(-.40, 2.4), (-.41, 3.3), (-.39, 4.55), (.39, 4.55), (.41, 3.3), (.40, 2.4)]; bryla(KO, .62, .72, prz=(1.1, .4)); sciana('kamien', Polygon([(-x, z) for x, z in KO]), pk(0, 1.34, 0), -ex, ey, **KW); sciana('kamien', Polygon([(-x, z) for x, z in ob]), pk(0, 1.80, 0), -ex, ey, krok=.12); klocek('ziemia', pk(0, .98, 4.59), ex * .47, V(.43, 0, 0), ey * .045, (1.7, 2.0, 2.3), faza=.01); sciana('gladki', box(-.25, -.2, .25, .2), pk(0, .98, 4.637), ex, (-1, 0, 0), .5, 0, (.008, .008, .008))
# palenisko: osmolony tunel, żeliwna rama, ruszt, węgle
wstega('kamien', ot, pk(0, .45, 0), ex, ey, 1.0, .10, 0, (.14, .125, .115), strona=1); sciana('kamien', Polygon(ot), pk(0, 1.44, 0), ex, ey, .12, 0, (.13, .12, .11)); Q('kamien', [pk(-.52, .43, 1.0), pk(.52, .43, 1.0), pk(.52, 1.45, 1.0), pk(-.52, 1.45, 1.0)], (0, 0, 1), [(0, 0), (.6, 0), (.6, .6), (0, .6)], (.22, .20, .19)); ZE = (.030, .031, .034); ez = (.42, .10)
o2 = luk(-.535, .535, .99, 1.38, 1.915, 24); rura('gladki', [pk(a, .425, b) for a, b in o2], .024, ZE, 6, ez); rura('gladki', [pk(-.535, .425, 1.0), pk(.535, .425, 1.0)], .018, ZE, 6, ez)
for z, m_, d0, d1, r in ((1.10, 13, .52, 1.12, .009), (1.34, 24, .50, 1.18, .0055)):
    for s in np.linspace(-.44, .44, m_): rura('gladki', [pk(s, d0, z), pk(s, d1, z)], r, ZE, 5, ez)
    for d in (d0, d1): rura('gladki', [pk(-.47, d, z), pk(.47, d, z)], r * 1.5, ZE, 5, ez)
for i in range(84): s, d = los(-.40, .40), los(.56, 1.08); kula('gladki', pk(s, d, 1.135 + .05 * R.random() + .05 * math.exp(-(s * s + (d - .8) ** 2) / .05)), los(.030, .055), np.array((.022, .021, .021)) * los(.6, 1.6), (1, .85, .75), .22, (6, 4), (.25, .05), dol=-.9)
ZAR = [pk(los(-.30, .30), los(.62, 1.0), 1.17).tolist() for _ in range(26)]; [Q('zar', [np.array(p) + V(0, x * r, y * r) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], (-1, 0, 0), [(-1, -1), (1, -1), (1, 1), (-1, 1)], (los(.6, 1), .2, 0)) for p in ZAR for r in [los(.03, .06)]]
for s, d, h, w in ((-.24, .74, .30, .22), (-.10, .82, .36, .26), (.04, .72, .26, .20), (.16, .86, .34, .24), (.27, .76, .24, .18), (-.02, .95, .40, .30)):
    for a in (0, 1.2): b = V(sin(a), cos(a), 0) * w / 2; p = pk(s, d, 1.14); Q('ogien', [p - b, p + b, p + b + ey * h, p - b + ey * h], (-1, 0, 0), [(0, 0), (1, 0), (1, 1), (0, 1)], (los(0, 1), 1, 1))
def drzwi(st, kat):
    """skrzydło łukowych drzwi z żeliwa: gładka płyta, gruba ramka, zawias"""
    h = pk(st * .555, .40, 0); d = nrm(ex * -st * cos(kat) + no * sin(kat)); nn = np.cross(d, ey); L = [(0, .985), (0, 1.93)] ; W = .53; L = [(.0, .99), (W, .99)] + [(W * (1 - cos(a)) if 0 else W * sin(a) , 1.38 + .53 * cos(a)) for a in []]; pr = [(0, .99), (W, .99), (W, 1.91)] + [(W - W * sin(a), 1.38 + .53 * cos(a)) for a in np.linspace(0, PI / 2, 12)[1:]]; po = Polygon(pr)
    for s in (1, -1): sciana('gladki', Polygon([(x if s > 0 else -x, y) for x, y in pr]), h + nn * .008 * s, d * s, ey, .3, 0, ZE, ez); wn = po.buffer(-.055); rura('gladki', [h + d * x + ey * y + nn * .011 * s for x, y in wn.exterior.coords], .0075, np.array(ZE) * 1.25, 5, ez)
    rura('gladki', [h + d * x + ey * y for x, y in pr + [pr[0]]], .017, ZE, 6, ez); [rura('gladki', [h + ey * z - ey * .04, h + ey * z + ey * .04], .022, ZE, 8, ez, True) for z in (1.10, 1.36)]; rura('gladki', [h + d * .46 + ey * 1.42 - nn * st * .01, h + d * .46 + ey * 1.42 - nn * st * .055, h + d * .40 + ey * 1.42 - nn * st * .06], .009, ZE, 6, ez)
drzwi(-1, 2.05); drzwi(1, 1.72)
# polana w niszy
for i in range(26):
    s, z = los(-.72, .28), .05 + .13 * (i // 6) + los(-.02, .02); r = los(.045, .080)
    if z > .22 + .40 * math.sqrt(max(0, 1 - ((s + .22) / .64) ** 2)): continue
    b = pk(s, los(.08, .22), z); e = b + V(.5, los(-.08, .08), los(-.03, .03)); rura('kora', [b, e], r, (1.5, 1.35, 1.2) if i % 3 else (2.2, 1.9, 1.6), 7, (.08, .04)); k = V(-1, 0, 0); m = 7; [Q('deski', [b, b + r * V(0, cos(w), sin(w)), b + r * V(0, cos(w + 2 * PI / m), sin(w + 2 * PI / m))], k, [(0, 0), (.05, 0), (.05, .05)], (1.15, .82, .50), (.08, .04)) for w in np.arange(m) * 2 * PI / m]
klocek('deski', pk(-.30, .16, .58), V(0, .30, .06), V(.18, 0, 0), V(0, -.012, .055), (1.0, .74, .46), sl=0, faza=.004)
# boczna ławka z płytą i mała nisza
ni2 = luk(-2.02, -1.42, -.1, .28, .52, 12); LA = [(-3.05, -.1), (-3.05, .72), (-1.15, .72), (-1.15, -.1)]; bryla(LA, .50, 1.0, [ni2], prz=(.9, .8)); wneka(ni2, .50, .6, (.42, .38, .36)); sciana('kamien', box(-3.05, -1.5, -1.0, -.5), pk(0, 0, .72), ex, (-1, 0, 0), .05, .03, (1.0, .95, .92), prz=(.6, .2)); bryla([(-3.08, .70), (-3.08, 1.08), (-2.60, 1.08), (-2.60, .70)], 1.0, .52, prz=(.1, .5)); sciana('kamien', box(-3.08, -1.52, -2.60, -1.0), pk(0, 0, 1.08), ex, (-1, 0, 0), .05, .03); klocek('ziemia', pk(-2.28, .92, .742), ex * .36, V(.27, 0, 0), ey * .017, (2.5, 3.1, 3.9), (.5, .05), faza=.004, sk=.4); klocek('gladki', pk(-2.52, .485, .42), ex * .11, V(.012, 0, 0), ey * .13, (.09, .055, .04), (.2, .06), faza=.004)
rura('kora', [pk(-1.72, .12, .0), pk(-1.72, .12, .30)], .155, (1.35, 1.2, 1.05), 12, (.08, .04)); [Q('deski', [pk(-1.72, .12, .302), pk(-1.72 + .155 * cos(w), .12 + .155 * sin(w), .302), pk(-1.72 + .155 * cos(w + .5236), .12 + .155 * sin(w + .5236), .302)], (0, 0, 1), [(0, 0), (.08 * cos(w), .08 * sin(w)), (.08 * cos(w + .52), .08 * sin(w + .52))], (.95, .76, .55), (.08, .04)) for w in np.arange(12) * .5236]      # pniak
def parawan(s, d, kat, sz=.36, h=.60):
    """kuty parawan kominkowy oparty o piec"""
    a = ex * cos(kat) + no * sin(kat) * .3; a = nrm(a); u_ = nrm(ey - no * -.28 * -1); o = pk(s, d, .02); K = (.050, .050, .055); L = [(-sz, 0), (-sz, h * .82)] + [(-sz * cos(w), h * .82 + .16 * sin(w)) for w in np.linspace(0, PI, 12)][1:-1] + [(sz, h * .82), (sz, 0)]; p = lambda x, y, z=0: o + a * x + u_ * y + np.cross(a, u_) * z
    sciana('gladki', Polygon(L), o, a, u_, .3, 0, (.030, .030, .032), (.15, .06)); rura('gladki', [p(*q, .004) for q in L + [L[0]]], .010, K, 6, ez)
    for sg in (-1, 1): rura('gladki', [p(sg * (.05 + .13 * (1 - q) * cos(q * 11)) + sg * .08, h * .80 + .10 * (1 - q) * sin(q * 11) + .02, .012) for q in np.linspace(0, .85, 26)], .0055, K, 5, ez); rura('gladki', [p(sg * x, -.03 if x > sz - .02 else 0, .0) for x in (sz, sz + .001)], .012, K, 5, ez)
    for q in np.arange(0, 5) * 1.2566: rura('gladki', [p(.035 * cos(q), h * .90 + .035 * sin(q), .014), p(.004, h * .90, .014)], [.004, .012], K, 5, ez)
parawan(-.62, -.16, .10); parawan(-.02, -.24, -.12, .40, .56)
# wąż ogrodowy, wiaderko, polano na blacie
W_ = [pk(-1.05, .30, .74), pk(-1.25, .15, .70), pk(-1.55, -.10, .52), pk(-2.0, -.55, .26), pk(-2.5, -1.1, .09), pk(-2.95, -1.9, .035), pk(-2.6, -2.9, .035), pk(-1.6, -3.3, .035), pk(-.8, -2.7, .035), pk(-1.2, -1.9, .035), pk(-2.2, -2.1, .035), pk(-2.5, -3.2, .035), pk(-1.4, -4.4, .035), pk(1.2, -5.0, .035)]; from scipy.interpolate import CubicSpline; cs = CubicSpline(np.arange(len(W_)), np.array(W_)); T_ = np.linspace(0, len(W_) - 1, 96); WP = cs(T_)
for p in WP[45:]: p[2] = g(p[0], p[1]) + .05
rura('gladki', WP, .0125, (.018, .29, .16), 7, (.5, .05)); rura('ziemia', [pk(-1.15, .02, 0), pk(-1.15, .02, .005), pk(-1.15, .02, .22), pk(-1.15, .02, .225), pk(-1.15, .02, .20)], [.08, .085, .105, .110, .095], (3.2, 3.9, 4.9), 16, (.4, .05)); rura('kora', [pk(.62, .10, 1.03), pk(1.05, .22, 1.05)], .030, (2.2, 1.6, 1.0), 7)
OGN = pk(0, .80, 1.24).tolist(); KOM = pk(0, .98, 4.7).tolist(); BRYLY.append(box(PU - .05, PT - 1.2, PU + 2.0, PT + 1.2)); BRYLY.append(box(PU + .5, PT + 1.1, PU + 1.5, PT + 3.08)); BRYLY.append(Point(PU + .12, PT + 1.72).buffer(.17)); BRYLY.append(box(PU - .3, PT - .4, PU, PT + 1.0))
# ================= ogrodzenia =================
def sztachety(u0, t0, u1, t1, h=1.62, col=(.115, .066, .044), sz=.052, p=.128):
    """ciemne sztachety z zaokrąglonymi czubkami, od tyłu żerdzie i słupki; każda kładzie się przed motorem"""
    L = math.dist((u0, t0), (u1, t1)); d = V((u1 - u0) / L, (t1 - t0) / L, 0); n = V(-d[1], d[0], 0); m = int(L / p); W = [(-1, 0), (-.8, .035), (-.45, .055), (0, .062), (.45, .055), (.8, .035), (1, 0)]
    for i in range(m):
        c = V(u0, t0, 0) + d * (i + .5) * p; z = g(c[0], c[1]); c[2] = z; pv = c.copy(); k = np.array(col) * los(.78, 1.22) * (1 + .12 * sin(i * 1.7)); hh = h + los(-.018, .018); y = los(0, 5); tl = los(-.006, .006)
        for s in (1, -1):
            o = n * .011 * s; F = lambda x, zz: c + d * (x * sz + tl * zz) + o + up * zz; Q('plot', [F(-1, .06), F(1, .06), F(1, hh), F(-1, hh)], n * s, [(y - sz, 0), (y + sz, 0), (y + sz, hh), (y - sz, hh)], k, (.12, .04), pv, [.55, .55, 1, 1])
            for a in range(0, 6, 2): Q('plot', [F(0, hh), F(W[a][0], hh + W[a][1]), F(W[a + 1][0], hh + W[a + 1][1]), F(W[a + 2][0], hh + W[a + 2][1])], n * s, [(y, hh), (y + W[a][0] * sz, hh + W[a][1]), (y + W[a + 1][0] * sz, hh + W[a + 1][1]), (y + W[a + 2][0] * sz, hh + W[a + 2][1])], k, (.12, .04), pv)
        for s in (1, -1): Q('plot', [c + d * s * sz + n * .011 + up * .06, c + d * s * sz - n * .011 + up * .06, c + d * s * sz - n * .011 + up * hh, c + d * s * sz + n * .011 + up * hh], d * s, [(y, 0), (y + .02, 0), (y + .02, hh), (y, hh)], k * .9, (.12, .04), pv)
        Q('plot', [c - d * sz * .8 - n * .011 + up * (hh + .035), c + d * sz * .8 - n * .011 + up * (hh + .035), c + d * sz * .8 + n * .011 + up * (hh + .035), c - d * sz * .8 + n * .011 + up * (hh + .035)], up, [(y, 0), (y + .1, 0), (y + .1, .02), (y, .02)], k * 1.2, (.12, .04), pv)
    for i in range(int(L / 1.92) + 1):
        a = min(L, i * 1.92); c = V(u0, t0, 0) + d * a - n * .06; z = g(c[0], c[1]); pv = V(c[0], c[1], z); klocek('plot', pv + up * .74, up * .82, d * .035, n * .035, np.array(col) * .9, (.12, .04), 0, .004, piv=pv)
        if a < L - .1:
            b = min(L, a + 1.92); m2 = V(u0, t0, 0) + d * (a + b) / 2 - n * .033; z = g(m2[0], m2[1]); [klocek('plot', V(m2[0], m2[1], z + zz), d * (b - a) / 2, up * .033, n * .018, np.array(col) * .85, (.12, .04), 0, piv=V(m2[0], m2[1], z)) for zz in (.34, 1.24)]
def siatka(u0, t0, u1, t1, h=1.45, kol=(.10, .13, .11)):
    L = math.dist((u0, t0), (u1, t1)); d = V((u1 - u0) / L, (t1 - t0) / L, 0); n = V(-d[1], d[0], 0); m = max(1, round(L / 2.4))
    for i in range(m + 1): c = V(u0, t0, 0) + d * L * i / m; z = g(c[0], c[1]); pv = V(c[0], c[1], z); rura('plot', [pv - up * .1, pv + up * (h + .07)], .021, kol, 8, (.35, .1), piv=pv)
    for i in range(m):
        a, b = V(u0, t0, 0) + d * L * i / m, V(u0, t0, 0) + d * L * (i + 1) / m; a[2], b[2] = g(a[0], a[1]), g(b[0], b[1]); pv = (a + b) / 2; Q('siatka', [a + up * .04, b + up * .04, b + up * h, a + up * h], n, [(0, 0), (L / m, 0), (L / m, h), (0, h)], np.array(kol) * 2, (.3, .1), pv); [rura('plot', [a + up * z, b + up * z], .0035, np.array(kol) * 1.6, 3, (.4, .1), piv=pv) for z in (.05, h * .5, h)]
sztachety(19.98, -3.3, 19.98, 14.3); sztachety(17.3, 14.45, 19.98, 14.35); siatka(19.98, 14.3, 19.95, 18.6); siatka(-9.6, 14.75, -2.0, 14.65); sztachety(-21.75, 14.25, -15.3, 14.55); siatka(-21.8, -3.0, -21.8, 14.2)
# ================= grządki =================
gz = lambda u, t: g(u, t) + .05; P0 = [(-19.15, 4.6), (-15.85, 4.4), (-15.75, 10.8), (-19.05, 10.9)]; GW, GH = 30, 58; fa = lambda a, b: .020 * sin(a * 21 + 3 * sin(b * 9)) * sin(b * 33 + a * 4) + .013 * sin(a * 47 + b * 11) + .035 * abs(sin(a * PI * 4)) ** 2
def gp(a, b): p = [(P0[0][i] * (1 - a) + P0[1][i] * a) * (1 - b) + (P0[3][i] * (1 - a) + P0[2][i] * a) * b for i in (0, 1)]; return V(p[0], p[1], gz(*p) + fa(a, b) * min(1, 12 * min(a, b, 1 - a, 1 - b)))
for i in range(GW):
    for j in range(GH):
        X = [(i / GW, j / GH), ((i + 1) / GW, j / GH), ((i + 1) / GW, (j + 1) / GH), (i / GW, (j + 1) / GH)]; P = [gp(*x) for x in X]; nn = [nrm(np.cross(gp(min(1, a + .01), b) - gp(max(0, a - .01), b), gp(a, min(1, b + .008)) - gp(a, max(0, b - .008)))) for a, b in X]; nn = [v if v[2] > 0 else -v for v in nn]; br = False; Q('ziemia', P, np.array(nn), [(p[0] * .9, p[1] * .9) for p in P], (.95, .95, .9) if br else (.115, .125, .155), (.28 if not br else .05, .04))
for r in range(8):      # rządki truskawek
    for k in range(17):
        a, b = (r + .5) / 8 + los(-.02, .02), (k + .5) / 17 + los(-.018, .018)
        if R.random() < .08: continue
        p = gp(a, b); s = los(.42, .60); c = np.array((1, 1, 1)) * los(.85, 1.2); pv = p.copy(); karta(9, p + up * (.09 + .02 * s), V(cos(r + k), sin(r + k), los(-.12, .12)), V(-sin(r + k), cos(r + k), los(-.12, .12)), s, s, c, pv, (0, 0, 1), (.95, .95), kier=False)
        for q in range(2): w = los(0, 6.28); d = V(cos(w), sin(w), 0); karta(9, p + d * .06 + up * .07, nrm(d + up * .75), V(-sin(w), cos(w), 0), s * .8, s * .8, c * .9, pv, nrm(d + up), (.6, 1), kier=False)
wl = [V(-19.28 + .10 * sin(b * 5.1) + .05 * sin(b * 13), b, 0) for b in np.linspace(4.0, 11.4, 90)]      # biała włóknina zwinięta wzdłuż brzegu
for a, b in zip(wl, wl[1:]):
    pr = lambda p, k: p + V((k - 2) * .055 + .02 * sin(p[1] * 17 + k), 0, g(p[0], p[1]) + .045 + (.018, .070, .045 + .035 * sin(p[1] * 11), .085, .015)[k] + .016 * sin(p[1] * 29 + 2 * k))
    for k in range(4): Q('gladki', [pr(a, k), pr(b, k), pr(b, k + 1), pr(a, k + 1)], np.cross(pr(b, k) - pr(a, k), pr(a, k + 1) - pr(a, k)) * -1, None, (.62, .63, .61), (.08, .04))
c = V(-15.62, 7.6, gz(-15.62, 7.6) + .02); klocek('deski', c, V(.05, 2.3, g(-15.6, 9.9) - g(-15.6, 7.6)), V(.075, 0, 0), V(0, 0, .022), (.62, .52, .42), sl=0, faza=.008)
for _ in range(24): u, t = R.choice(((-19.7 + los(-.15, .25), los(4.2, 11)), (los(-19.4, -15.4), 4.1 + los(-.2, .15)))); klocek('ziemia', (u, t, gz(u, t) + .01), V(cos(q := los(0, 6)), sin(q), 0) * los(.05, .11), V(-sin(q), cos(q), 0) * los(.04, .06), V(0, 0, .032), np.array((2.6, 1.15, .78)) * los(.7, 1.2), faza=.006)
for u, t in ((-15.95, 4.05), (-16.35, 4.0), (-15.55, 4.45), (-15.3, 5.0)): roslina(7, u, t, .92, .60, 3)
def sadzonka(u, t, h, k=2):
    z = g(u, t); P = [V(u + .03 * sin(3 * x), t + .02 * cos(4 * x), z + h * x) for x in np.linspace(0, 1, 7)]; rura('kora', P, [.017, .016, .014, .012, .010, .007, .004], (1, .85, .7), 6); rura('deski', [V(u + .10, t, z - .1), V(u + .10, t, z + h * .75)], .014, (.7, .55, .4), 5); [karta(k, P[i] + V(cos(a), sin(a), .5) * .14, V(cos(a), sin(a), .5), V(-sin(a), cos(a), .2), .36, .36, np.array((1, 1, 1)) * los(.9, 1.2), V(u, t, z), nrm(V(cos(a), sin(a), 1)), (.9, 1), kier=False) for i in (2, 3, 4, 5, 6) for a in (i * 2.4 + .3, i * 2.4 + 2.4, i * 2.4 + 4.4)]
for u, t, h in ((-20.4, 12.0, 1.7), (-18.9, 13.1, 1.5), (-17.4, 12.1, 1.8), (-16.1, 13.2, 1.45)): sadzonka(u, t, h)
# inspekt: skrzynia z desek pod folią, worek, chaszcze przy płocie
zi = g(-20, 13.2); bo = lambda x, y, z: V(-20.2 + x, 13.35 + y, zi + z)
for x0, y0, x1, y1 in ((-.85, -.45, .85, -.45), (.85, -.45, .85, .45), (.85, .45, -.85, .45), (-.85, .45, -.85, -.45)):
    d = nrm(V(x1 - x0, y1 - y0, 0)); n_ = V(d[1], -d[0], 0); L = math.dist((x0, y0), (x1, y1)); m = round(L / .1); [Q('gladki', [bo(x0, y0, z0) + d * L * i / m + n_ * (o0 + .012 * sin(i * 2.1 + z0 * 9)), bo(x0, y0, z0) + d * L * (i + 1) / m + n_ * (o0 + .012 * sin(i * 2.1 + 2.1 + z0 * 9)), bo(x0, y0, z1) + d * L * (i + 1) / m + n_ * (o1 + .010 * sin(i * 2.9 + 2.9)), bo(x0, y0, z1) + d * L * i / m + n_ * (o1 + .010 * sin(i * 2.9))], n_ + V(.25 * sin(i * 2.1), .25 * cos(i * 2.1), .1), None, np.array((.55, .60, .43)) * (1 + .1 * sin(i * 3.3)), (.4, .05)) for i in range(m) for z0, z1, o0, o1 in ((0, .24, .05, .02), (.24, .46, .02, .03), (.46, .47, .03, -.03), (.47, .2, -.03, -.05))]
kula('gladki', (-18.5, 12.55, g(-18.5, 12.55) + .10), .30, (.030, .024, .028), (1.2, .85, .72), .20, (16, 9), (.45, .05), dol=-.4)
for u, t, r, h in ((-21.1, 9.5, .6, 1.3), (-21.0, 7.6, .65, 1.5), (-21.2, 5.4, .55, 1.2), (-20.9, 2.5, .7, 1.6), (-21.0, .2, .75, 1.7), (-14.7, 13.7, .6, 1.35), (-19.4, 13.95, .5, 1.3), (-17.7, 14.0, .5, 1.25)): kopula(R.choice((10, 2, 2)), u, t, r, h, 26, .62)
# ================= rabaty =================
def drobne(poly, k, szt, h, w, **a):
    x0, y0, x1, y1 = poly.bounds; n = 0
    while n < szt:
        u, t = los(x0, x1), los(y0, y1)
        if poly.contains(Point(u, t)): roslina(k, u, t, h * los(.8, 1.2), w * los(.8, 1.2), **a); n += 1
def murek(poly, co=.27, r=(.07, .14), od=0, do=1, ob=.05): b = poly.buffer(ob).exterior; n = int(b.length / co); [glaz(p.x + los(-.05, .05), p.y + los(-.05, .05), los(*r)) for i in range(n) if od <= i / n < do and R.random() < .82 for p in [b.interpolate(i * co + los(-.05, .05))]]
murek(TUL); drobne(TUL.buffer(-.25), 8, 13, .46, .52, ile=2, poch=.12); drobne(TUL.buffer(-.2), 14, 6, .20, .34, ile=3); drobne(TUL, 12, 10, .28, .36, ile=2); kopula(4, -11.0, 7.9, .55, .82, 34, .46)
murek(WYS_, .24, (.06, .16)); roslina(6, 2.6, 13.3, .95, 1.5, 6, poch=.6); roslina(6, 1.3, 12.9, .85, 1.35, 6, poch=.6); roslina(6, 2.0, 14.5, .8, 1.2, 5, poch=.6); roslina(7, 3.45, 13.2, 1.05, .6, 4); kopula(4, 4.35, 13.35, .62, .98, 54, .46)
for u, t in ((.3, 13.5), (.6, 14.3), (.9, 12.7), (1.9, 12.4), (2.9, 14.9), (3.7, 14.5), (.1, 14.1)): roslina(5, u, t, .42, .70, 5, poch=.8, col=(1.05, 1.05, .9) if R.random() < .5 else (1.2, 1.15, .7))
for u, t in ((.5, 13.0), (1.2, 13.6)): kopula(5, u, t, .22, .3, 10, .28, (3.2, 2.7, 4.2))      # starzec o srebrnych liściach
drobne(WYS_, 11, 9, .25, .42, ile=2); drobne(WYS_, 15, 0, .3, .3); [kopula(15, u, t, .22, .30, 10, .34) for u, t in ((3.2, 14.0), (2.4, 12.5))]
drobne(RAB.buffer(-.15), 5, 9, .40, .66, ile=5, poch=.8); [kopula(k, u, 9.15, .28, .45, 14, .40) for u, k in ((8.6, 15), (10.0, 13), (12.9, 15))]; murek(RAB, .26, (.06, .12), .0, 1)
def pienna(u, t, h, k, r): z = g(u, t); rura('kora', [(u, t, z), (u + .015, t, z + h * .5), (u, t + .01, z + h)], [.018, .014, .013], (1, .9, .7), 6); rura('deski', [(u + .05, t, z), (u + .05, t, z + h)], .012, (.5, .4, .3), 5); kopula(k, u, t, r, r * 1.7, 20, r * 1.5, z=z + h - r * .6, dol=.9, ao0=.6)
pienna(9.3, 9.35, 1.15, 13, .34); pienna(11.4, 9.35, 1.2, 13, .36); pienna(12.3, 12.6, 1.25, 4, .38)
for u, t, k, r, h in ((19.3, -2.2, 15, .5, 1.1), (19.3, -.6, 2, .6, 1.4), (19.35, 1.2, 13, .5, 1.1), (19.3, 4.7, 3, .7, 1.7), (19.35, 6.5, 2, .55, 1.3)): kopula(k, u, t, r, h, 30, .60 if k != 3 else .7)
drobne(RAZ, 5, 7, .38, .6, ile=4, poch=.8); drobne(RAZ, 8, 5, .4, .45, ile=2); murek(Polygon([(18.9, -3.0), (19.05, -3.0), (18.75, 3), (19.1, 7.8), (18.95, 7.8), (18.6, 3)]), .3, (.06, .13))
# trzmielina i krzewy za piaskownicą, winorośl przy piecu
for u, h in ((-8.9, 1.25), (-7.9, 1.5), (-6.9, 1.35), (-5.9, 1.55), (-4.9, 1.4), (-3.9, 1.25), (-2.9, 1.0)): kopula(4, u, 14.25 + los(-.1, .15), .62, h, 34, .62, (2.0, 1.55, .75) if R.random() < .6 else (1.35, 1.25, .8))
for i in range(62): a = i / 62; t = 13.2 + los(-.5, 1.1); u = los(17.2, 19.9) if i % 2 else 19.7 + los(-.25, .1); t = los(11.6, 14.3) if not i % 2 else 14.2 + los(-.2, .2); z = g(u, t) + .35 + 1.75 * R.random() ** .8; d = V(-1, -.4, .3) if not i % 2 else V(los(-.3, .3), -1, .3); n_ = nrm(d + V(los(-.4, .4), los(-.4, .4), los(0, .5))); o = nrm(np.cross(n_, V(los(-1, 1), los(-1, 1), .2))); karta(10, (u, t, z), o, np.cross(n_, o), .74, .74, np.array((1, 1, 1)) * los(.55, .85), V(u, t, g(u, t)), nrm(d), (.8, 1), kier=False)
for i in range(15): s = 1.05 + .15 * R.random(); z = 1.2 + 1.7 * R.random(); d = los(.45, 1.7); p = pk(s, d, z); n_ = nrm(V(-.3, -1, .4)); o = nrm(np.cross(n_, V(los(-1, 1), .1, los(-1, 1)))); karta(10, p, o, np.cross(n_, o), .60, .60, np.array((1, 1, 1)) * los(.6, .85), p, n_, (.85, 1), kier=False)
rura('kora', [pk(1.25, .9, 0), pk(1.2, .95, .8), pk(1.12, .8, 1.6), pk(1.05, .6, 2.3), pk(.85, .4, 2.75)], [.025, .02, .016, .012, .006], (1, .8, .6), 6)
# ================= drzewa =================
def galaz(p, d, L, r0, r1, kr=.12, wzn=0., n=7):
    P = [np.array(p, float)]; d = nrm(np.array(d, float))
    for i in range(n): d = nrm(d + V(los(-kr, kr), los(-kr, kr), los(-kr, kr) + wzn / n)); P.append(P[-1] + d * L / n)
    return P, list(np.linspace(r0, r1, n + 1)), d
def drzewo(u, t, pien, kor, ile, sz, k, kk=None, col=(1, 1, 1), kora=(1, 1, 1), konary=6, kart=1, cien=.42, gal=1.):
    """pien: punkty pnia względem ziemi z promieniami; kor: środek i półosie korony; liście: karty na powierzchni i we wnętrzu brył wokół konarów"""
    z = g(u, t); b = V(u, t, z); P = [b + V(*p[:3]) for p in pien]; rr = [p[3] for p in pien]; cs = CubicSpline(np.arange(len(P)), np.array(P)); T_ = np.linspace(0, len(P) - 1, len(P) * 3); rura('kora', cs(T_), np.interp(T_, np.arange(len(P)), rr), kora, 12 if rr[0] > .09 else 8, (.08, .04)); C = b + V(*kor[0]); O = V(*kor[1]); top = P[-1]; KON = []
    for i in range(konary):
        a = i * 2.4 + los(-.3, .3); e = los(-.15, .9); cel = C + O * V(cos(a) * cos(e), sin(a) * cos(e), sin(e)) * .86; s = min(1, .55 + .45 * i / konary); st = cs((len(P) - 1) * los(.72, 1.0)); m = (st + cel) / 2 + V(los(-.2, .2), los(-.2, .2), -.10 * np.linalg.norm(cel - st)); B = [st, st * .55 + m * .45 + V(0, 0, .03), m, m * .45 + cel * .55, cel]; q = CubicSpline(np.arange(5), np.array(B)); X = q(np.linspace(0, 4, 8)); r0 = rr[-1] * los(.55, .8); rura('kora', X, np.linspace(r0, .012, 8), kora, 6, (.08, .04)); KON.append(X)
        for j in range(int(4 * gal)): p = X[2 + int(j * 5 / (4 * gal))]; d = nrm(V(los(-1, 1), los(-1, 1), los(-.2, .8))); X2, r2, _ = galaz(p, d, los(.5, 1.0) * O.mean() * .42, r0 * .32, .005, .2, .2, 4); rura('kora', X2, r2, kora, 3, (.08, .04)); KON.append(np.array(X2))
    pkt = np.concatenate([x[len(x) // 3:] for x in KON]); m = 0
    ile = int(ile * 1.9); sz *= .72
    while m < ile:
        if m % 3: p = pkt[R.randrange(len(pkt))] + V(R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, .8)) * sz * .36
        else: a = los(0, 6.28); y = los(-.55, 1); q = math.sqrt(1 - y * y); p = C + O * V(q * cos(a), q * sin(a), y) * los(.80, 1.0)
        w = (p - C) / O; l = np.linalg.norm(w)
        if l > 1.08 or p[2] < z + .9: continue
        m += 1; n_ = nrm(w / O * O.mean() + V(0, 0, .30) + V(los(-.45, .45), los(-.45, .45), los(-.2, .45))); o = nrm(np.cross(n_, V(los(-1, 1), los(-1, 1), los(-.4, .4)))); ao = np.clip(cien + (1 - cien) * l ** 1.6 * (.72 + .28 * w[2]) + .06, cien, 1); S = sz * los(.78, 1.2); c = np.array(col) * los(.86, 1.16) * (1, los(.95, 1.05), los(.8, 1.1)); karta(k if kk is None or m % 4 else kk, p, o if kk is None or m % 4 else nrm(w + V(0, 0, -.1)), np.cross(n_, o) if kk is None or m % 4 else nrm(np.cross(n_, w + V(.01, 0, 0))), S, S * (1 if kk is None or m % 4 else .8), c, V(u, t, z), nrm(w + V(0, 0, .22)), (ao * .92, ao), 'korona', kk is not None and m % 4 == 0)
    BRYLY.append(Point(u, t).buffer(max(.12, rr[0] * 1.1)))
F_ = .45 if SZ else 1.
drzewo(8.4, 15.4, [(0, 0, -.1, .24), (-.10, 0, .5, .185), (-.38, -.05, 1.15, .16), (-.62, -.1, 1.75, .14)], ((-1.0, -.3, 4.3), (3.2, 2.9, 2.3)), int(330 * F_), 1.35, 1, 0, (1.02, 1.05, .95), (.95, .9, .85), 9)      # orzech
stol(5.75, 14.7, g(5.75, 14.7) + .03, .50, .70, (.66, .66, .64), (.12, .12, .125)); [krzeslo(5.75 + .82 * cos(a), 14.7 + .82 * sin(a), g(5.75, 14.7) + .03, a + PI + o) for a, o in ((.35, .1), (1.75, -.2), (3.3, .25), (4.75, 0))]
drzewo(-.6, 17.3, [(0, 0, -.1, .15), (.05, 0, .7, .13), (.1, .05, 1.5, .11)], ((.1, 0, 3.7), (2.1, 1.9, 2.0)), int(170 * F_), 1.2, 2, None, (.82, .88, .85), (.8, .65, .6), 7)      # czereśnia
drzewo(-9.6, 10.6, [(0, 0, -.1, .19), (.06, -.02, .45, .165), (-.10, .04, 1.0, .15), (.05, 0, 1.55, .12)], ((0, 0, 3.0), (1.9, 1.8, 1.55)), int(165 * F_), 1.0, 2, None, (1.1, 1.05, .9), (1.25, 1.2, 1.15), 7)      # grusza
drzewo(-13.7, 9.6, [(0, 0, -.1, .085), (.10, .05, .35, .075), (-.05, -.06, .75, .070), (.10, .06, 1.15, .062), (-.02, 0, 1.6, .05)], ((0, 0, 2.5), (1.35, 1.35, 1.05)), int(95 * F_), .85, 3 if False else 2, None, (1.35, 1.25, .8), (.75, .6, .5), 6)      # krzew o skręconym pniu
drzewo(-19.3, .9, [(0, 0, -.1, .14), (.05, 0, .8, .12), (0, .05, 1.5, .10)], ((0, 0, 3.3), (1.9, 1.9, 1.7)), int(130 * F_), 1.15, 2, None, (1, 1, .9), (1, .9, .85), 6)
drzewo(-7.4, 1.6, [(0, 0, -.1, .15), (.05, 0, .8, .13), (.12, .05, 1.6, .11)], ((0, 0, 3.6), (2.0, 1.9, 1.8)), int(150 * F_), 1.15, 2, None, (.9, 1, .9), (.9, .8, .75), 7)
drzewo(14.6, 16.6, [(0, 0, -.1, .15), (-.05, 0, .8, .13), (0, .05, 1.6, .11)], ((0, 0, 3.6), (2.0, 1.9, 1.8)), int(150 * F_), 1.15, 2, None, (1.05, 1, .8), (.9, .85, .8), 7)
for du, dt, h in ((0, 0, 3.4), (.22, .10, 3.0), (-.18, .12, 3.2), (.05, -.16, 2.8)): X = [V(-7.0 + du * (1 + 2.6 * x), 15.4 + dt * (1 + 2.6 * x), g(-7, 15.4) + h * x) for x in np.linspace(0, 1, 7)]; rura('kora', X, np.linspace(.055, .02, 7), (2.3, 2.1, 1.75), 8, (.1, .04))      # wielopniowe drzewo o jasnej korze
drzewo(-7.0, 15.4, [(0, 0, -.1, .05), (0, 0, 1.4, .05), (.03, 0, 2.4, .04)], ((0, 0, 3.7), (1.9, 1.5, 1.4)), int(115 * F_), 1.0, 2, None, (1.25, 1.15, .75), (2.3, 2.1, 1.75), 6); BRYLY.append(Point(-7, 15.4).buffer(.3))
# płacząca, szczepiona parasolka z przesuszonymi liśćmi
u, t = 1.55, 14.15; z = g(u, t); rura('kora', [(u, t, z - .1), (u + .04, t, z + .7), (u - .02, t, z + 1.35)], [.075, .06, .065], (.9, .7, .6), 9); rura('deski', [(u + .16, t, z), (u + .03, t, z + 1.3)], .018, (.6, .38, .26), 6)
for i in range(34): a = i * 2.4; r_ = los(.45, .85); X = [V(u, t, z + 1.35), V(u + .5 * r_ * cos(a), t + .5 * r_ * sin(a), z + 1.62), V(u + r_ * cos(a), t + r_ * sin(a), z + 1.45), V(u + r_ * 1.12 * cos(a), t + r_ * 1.12 * sin(a), z + 1.12)]; rura('kora', CubicSpline(np.arange(4), np.array(X))(np.linspace(0, 3, 8)), np.linspace(.012, .003, 8), (1, .75, .6), 4); karta(2, X[2] + V(0, 0, .02), V(cos(a), sin(a), -.6), V(-sin(a), cos(a), 0), .50, .42, np.array((2.3, 1.05, 1.2)) * los(.7, 1.1), V(u, t, z), nrm(V(cos(a), sin(a), .8)), (.8, 1), 'korona', False); karta(2, (X[1] + X[2]) / 2 + V(0, 0, .03), V(cos(a), sin(a), .1), V(-sin(a), cos(a), 0), .46, .46, np.array((2.1, 1.0, 1.2)) * los(.7, 1.1), V(u, t, z), nrm(V(cos(a) * .4, sin(a) * .4, 1)), (.9, 1), 'korona', False)
BRYLY.append(Point(u, t).buffer(.12))
# ================= trawa przy rzeczach i kwiaty w trawniku =================
zak = [DOM, TARAS.buffer(.05), OCZ.buffer(.25), PIA.buffer(.03), GRZ.buffer(.1), PIEC, TUL, WYS_.buffer(-.1), RAB]; from shapely.ops import unary_union; from shapely.prepared import prep; ZK = prep(unary_union(zak)); DP = prep(DZ.buffer(-.3))
def tr(u, t, k=12, h=.22, w=.3, n=2):
    if DP.contains(Point(u, t)) and not ZK.contains(Point(u, t)): roslina(k, u, t, h * los(.7, 1.25), w * los(.8, 1.2), n, col=(.72, .80, .62) if k == 12 else (.95, .95, .95), poch=.35, ao=(.5, 1))
for L_, co in ((PIA.exterior, .20), (TARAS.exterior, .30), (OCZ.buffer(.5).exterior, .30), (PIEC.exterior, .16), (LineString([(19.75, -3), (19.75, 14)]), .28), (LineString([(-21.4, -2.5), (-21.4, 14)]), .5), (LineString([(-21, 13.9), (-15.5, 14.2)]), .3), (GRZ.exterior, .33), (WYS_.buffer(.2).exterior, .35), (TUL.buffer(.2).exterior, .3), (LineString([(-.25, .5), (-.25, 8.6)]), .28), (LineString([(13.7, .5), (13.7, 8.4)]), .28)):
    for i in range(int(L_.length / co)): p = L_.interpolate(i * co + los(0, co)); tr(p.x + los(-.1, .1), p.y + los(-.1, .1), h=.26)
n = 0
while n < int(250 * F_):
    u, t = los(-21, 19.5), los(-2.5, 18)
    if ubyte(u, t) < .35: tr(u, t, 11 if fun(u * .5, t * .6, 11) > .5 else 12, .20, .34, 2); n += 1
# ================= cienie w zakamarkach i zapis =================
import bpy
from mathutils.bvhtree import BVHTree
from mathutils import Vector
tv, tf = [], []
def dod(P): b = len(tv); tv.extend(map(tuple, P)); tf.append((b, b + 1, b + 2)); (tf.append((b, b + 2, b + 3)) if len(P) > 3 else 0)
for m, L in M.items():
    if m in ('krzew', 'korona', 'siatka', 'woda', 'ogien', 'zar'): continue
    for q in L: dod(q[0])
for P in ([(0, 0, -1), (13.4, 0, -1), (13.4, 0, 3), (0, 0, 3)], [(0, 8.7, -1), (13.4, 8.7, -1), (13.4, 8.7, 3), (0, 8.7, 3)], [(0, 0, -1), (0, 8.7, -1), (0, 8.7, 6), (0, 0, 6)], [(13.4, 0, -1), (13.4, 8.7, -1), (13.4, 8.7, 6), (13.4, 0, 6)]): dod(P)
for u in range(-23, 22, 2):
    for t in range(-5, 20, 2): dod([(a, b, g(a, b) - .02) for a, b in ((u, t), (u + 2, t), (u + 2, t + 2), (u, t + 2))])
bv = BVHTree.FromPolygons(tv, tf); NR = 12 if SZ else 28; KR = []
for i in range(NR): a = i * 2.39996; r = math.sqrt((i + .5) / NR); KR.append(V(r * cos(a), r * sin(a), math.sqrt(1 - r * r)))
def ao(p, n, zas=1.6):
    x = nrm(np.cross(n, V(.3, .5, .8))); y = np.cross(n, x); o = Vector(p + n * .012); s = 0
    for k in KR: d = x * k[0] + y * k[1] + n * k[2]; h = bv.ray_cast(o, Vector(d), zas)[3]; s += 1 if h is None else (h / zas) ** .7 * .9
    return .06 + .94 * s / NR
ce = {}; KL = {}
for m, L in M.items():      # podział na kawałki, które gra pokazuje osobno
    for q in L: c = q[0].mean(0); st = 'a' if c[0] > 9.5 else 'b' if c[0] > -8.4 else 'c'; KL.setdefault((m, st), []).append(q)
blob = b''; parts = []; suma = 0
for (m, st), L in KL.items():
    n = len(L) * 4; P = np.concatenate([q[0] for q in L]); N_ = np.concatenate([q[1] for q in L]); UV = np.concatenate([q[2] for q in L]); C = np.concatenate([q[3] for q in L]); E = np.concatenate([np.repeat(np.array(q[4], float)[None], 4, 0) if np.ndim(q[4]) == 1 else q[4] for q in L]); piv = np.concatenate([np.repeat((q[5] if q[5] is not None else q[0][0])[None], 4, 0) for q in L]); N_ = N_ / np.maximum(np.linalg.norm(N_, axis=1, keepdims=True), 1e-9)
    if m in ('krzew', 'korona', 'plot', 'siatka', 'woda', 'ogien', 'zar'): AO = np.concatenate([np.array(q[6]) if q[6] is not None else np.ones(4) for q in L])
    else:
        AO = np.empty(n)
        for i in range(n):
            k = (*np.round(P[i], 2), *np.round(N_[i], 1))
            if k not in ce: ce[k] = ao(P[i], N_[i])
            AO[i] = ce[k]
    G = lambda u, t: np.stack([U5[0] + FX[0] * t - FY[0] * u, U5[1] + FX[1] * t - FY[1] * u], -1); a = G(P[:, 0], P[:, 1]); W = np.stack([a[:, 0], P[:, 2] + Z5, -a[:, 1]], 1); a = G(piv[:, 0], piv[:, 1]); Wp = np.stack([a[:, 0], a[:, 1], piv[:, 2] + Z5], 1); wn = np.outer(N_[:, 1], FX) - np.outer(N_[:, 0], FY); NN = np.stack([wn[:, 0], N_[:, 2], -wn[:, 1]], 1)
    if m not in ('grunt', 'woda', 'ogien', 'zar', 'krzew', 'korona', 'siatka'): UV = UV - np.repeat(np.floor(UV.reshape(-1, 4, 2).min(1)), 4, 0)
    col = np.clip(np.sqrt(np.maximum(C, 0)) * 128, 0, 255); K = np.c_[np.round((W - W.min(0)) / 6e-4), np.round(NN * 127), np.round(UV * 4096), np.round(E * 255), np.round((Wp - W.min(0)[[0, 2, 1]] * (1, -1, 1)) * 500), np.round(col), np.round(AO * 128)].astype('i8'); _, i0, inv = np.unique(K, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); o = np.argsort(np.argsort(i0)); i0 = np.sort(i0); inv = o[inv]; nv = len(i0); q4 = inv.reshape(-1, 4); T1 = q4[:, [0, 1, 2]]; T2 = q4[:, [0, 2, 3]]; idx = np.concatenate([T1, T2], 1).reshape(-1, 3); idx = idx[(idx[:, 0] != idx[:, 1]) & (idx[:, 1] != idx[:, 2]) & (idx[:, 0] != idx[:, 2])]; h = dict(mat=m, k=st, n=nv, t=len(idx), o=len(blob)); suma += len(idx)
    for nm, a in (('p', W), ('u', UV), ('b', Wp)):
        a = a[i0]; lo = a.min(0); sk = np.maximum(np.ptp(a, 0), 1e-6) / 65535; h[nm] = [[round(float(v), 5) for v in lo], [float('%.6g' % v) for v in sk]]; v = np.round((a - lo) / sk).astype('<u2'); d = np.diff(v, axis=0, prepend=np.zeros((1, v.shape[1]), '<u2')).astype('<u2'); blob += d.T.copy().view('u1').reshape(v.shape[1], -1, 2).transpose(0, 2, 1).tobytes()
    blob += np.round(NN[i0] * 127).astype('i1').T.tobytes() + np.round(np.clip(E[i0], 0, 1) * 255).astype('u1').T.tobytes() + np.c_[col[i0], np.clip(AO[i0] * 128, 0, 255)].round().astype('u1').T.tobytes(); d = np.diff(idx.ravel().astype('i4'), prepend=0).astype('<i4'); blob += d.view('u1').reshape(-1, 4).T.tobytes(); parts.append(h); print(m, st, 'wierzchołki', nv, 'trójkąty', len(idx))
sw = lambda p: [round(float(xy(p[0], p[1])[0]), 3), round(p[2] + Z5, 3), round(-float(xy(p[0], p[1])[1]), 3)]
info = dict(parts=parts, ogien=sw(OGN), komin=sw(KOM), fontanna=sw(FON['p']), woda=round(FON['w'] + Z5, 3), bryly=[[[round(float(v), 2) for v in xy(*p)] for p in b.simplify(.02).exterior.coords[:-1]] for b in BRYLY], obrys=[[round(float(v), 2) for v in xy(*p)] for p in DZ.exterior.coords[:-1]], gole=[[[round(float(v), 2) for v in xy(*p)] for p in q.simplify(.03).exterior.coords[:-1]] for q in [TARAS, OCZ.buffer(.3), PIA.buffer(.05), GRZ, GRZ2, TUL, WYS_, RAB, PIEC.buffer(.1), LS[0].buffer(.35), LS[1].buffer(.35)]])
json.dump(info, open(A / 'ogrod5.json', 'w'), separators=(',', ':')); json.dump([base64.b64encode(zlib.compress(blob, 9)).decode()], open(A / 'ogrod5-mesh.json', 'w')); print('trójkątów', suma, 'plik', (A / 'ogrod5-mesh.json').stat().st_size // 1024, 'KB')
