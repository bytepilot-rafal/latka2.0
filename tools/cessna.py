"""Cessna 172S SP-TAM: płatowiec, malowanie, kokpit, światła. Użycie: python cessna.py <fonty> <web/assets> <roboczy> [--preview [nr,nr…]]
Narzędzia do brył pochodzą z rider.py. Przód: +Y, Z w górę, koła stoją na z = 0, lewe skrzydło: -X.
Miejsce na kadłubie podaje s: metry od czubka kołpaka do tyłu (y = S0 - s). Blachy są dzielone wzdłuż granic malowania, okien i liter,
więc krawędzie zostają ostre z każdej odległości. Kolor wierzchołka: rgb (pierwiastek), a = 32 * rodzaj + cień (0..31)."""
import sys
from pathlib import Path
_z = (Path(__file__).parent / 'rider.py').read_text(); exec(_z[:_z.index('RED, BLK')])
import shapely, zlib, base64
from shapely.geometry import Polygon, LineString, box as pudlo, MultiPoint
from shapely.ops import unary_union
from shapely.affinity import scale as skal, translate as przes, rotate as obr
from scipy.interpolate import PchipInterpolator, RegularGridInterpolator, LinearNDInterpolator
from mathutils.geometry import delaunay_2d_cdt
S0, SK = 2.55, 74.76; RODZ = dict(lakier=0, metal=1, guma=2, skora=3, tkanina=4, plastik=5, alu=6, swieci=7)
BIEL, GRANAT, GRAFIT, CZERW, ZLOTO, CZARN = (.76, .765, .75), (.014, .022, .075), (.068, .078, .078), (.62, .028, .016), (.40, .205, .030), (.016, .017, .019)
SZARY, ALU, STAL, GUMA = (.30, .31, .32), (.62, .63, .65), (.40, .40, .42), (.018, .018, .019); PIV, OSIE, WN = {}, {}, [0]
_obj = obj
def obj(node, mat, me, color=None): o = _obj(node, mat, me, color); o['wn'] = WN[0]; return o
def px(x, y): return (x - 11) / SK, (257 - y) / SK      # punkt ze zdjęcia z boku
def Pt(x, s, z): return (x, S0 - s, z)
def siatka(node, mat, V, T, C, N=None):
    """gotowe trójkąty; z podanymi normalnymi strona trójkąta dopasowuje się do nich"""
    V, T = np.asarray(V, float).reshape(-1, 3), np.asarray(T, int).reshape(-1, 3)
    if N is not None: N = np.asarray(N, float).reshape(-1, 3); f = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); zle = (f * N[T].sum(1)).sum(1) < 0; T = T.copy(); T[zle] = T[zle][:, ::-1]
    me = bpy.data.meshes.new(node); me.from_pydata(V.tolist(), [], T.tolist()); o = obj(node, mat, me, C)
    if N is not None: me.attributes.new('N', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', N.astype(np.float32).ravel()); o['N'] = 1
    return o
def pasy(node, mat, prof, col, zam=True, konce=False):
    """łączy kolejne przekroje o tej samej liczbie punktów"""
    P_ = np.array(prof, float); a, b = P_.shape[:2]; T = []
    for i in range(a - 1):
        for j in range(b if zam else b - 1): k = (j + 1) % b; T += [(i * b + j, i * b + k, i * b + b + k), (i * b + j, i * b + b + k, i * b + b + j)]
    V = P_.reshape(-1, 3)
    if konce: V = np.concatenate([V, [P_[0].mean(0), P_[-1].mean(0)]]); T += [(a * b, (j + 1) % b, j) for j in range(b)] + [(a * b + 1, (a - 1) * b + j, (a - 1) * b + (j + 1) % b) for j in range(b)]
    c = V.mean(0); T = np.array(T); f = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); m = V[T].mean(1); osi = P_.mean(1); bl = osi[np.argmin(np.linalg.norm(m[:, None] - osi[None], axis=-1), 1)]
    if zam and (f * (m - bl)).sum() < 0: T = T[:, ::-1]
    C = np.repeat(np.asarray(col, float).reshape(-1, 3), b, 0) if np.ndim(col) == 2 else None
    if C is not None and konce: C = np.concatenate([C, C[:1], C[-1:]])
    return siatka(node, mat, V, T, C if C is not None else col)
def toczone(node, mat, col, c, os_, prof, n=32, faza=0.):
    """bryła obrotowa: prof = (wzdłuż osi, promień)"""
    os_ = np.array(os_, float); os_ /= np.linalg.norm(os_); u = np.cross(os_, (0, 0, 1) if abs(os_[2]) < .9 else (1, 0, 0)); u /= np.linalg.norm(u); w = np.cross(os_, u); a = np.arange(n) * 2 * math.pi / n + faza
    return pasy(node, mat, [[np.array(c) + os_ * h + (u * math.cos(t) + w * math.sin(t)) * r for t in a] for h, r in prof], col)
def cyl(node, mat, col, a, b, r, bev=0, n=14, r2=None):
    """walec z fazą, oszczędny w trójkątach"""
    d = float(np.linalg.norm(np.array(b, float) - np.array(a, float))); q = r if r2 is None else r2; e = min(bev, d * .4); return toczone(node, mat, col, a, np.array(b, float) - np.array(a, float), [(0, 0), (0, r - e)] + ([(e, r), (d - e, q)] if e else []) + [(d, q - e), (d, 0)], n)
def cube(node, mat, col, c, s, b=.01, rot=(0, 0, 0)): return bm(node, mat, col, lambda: O.primitive_cube_add(size=1, location=c, scale=s, rotation=rot), b, 1 if b < .012 else 2)
def oplyw(node, mat, col, A, B, prof, fwd=(0, 1, 0), n=14):
    """opływowy pręt od A do B; prof = (ułamek, cięciwa, grubość)"""
    A, B = np.array(A, float), np.array(B, float); d = (B - A) / np.linalg.norm(B - A); f = np.array(fwd, float); f -= d * (f @ d); f /= np.linalg.norm(f); g = np.cross(d, f); R = []
    for t, c, h in prof: p = A + (B - A) * t; R.append([p + f * c * (.5 * math.cos(a) + .06 * math.cos(2 * a)) + g * h * .5 * math.sin(a) * (1 + .22 * math.cos(a)) for a in np.arange(n) * 2 * math.pi / n])
    return pasy(node, mat, R, col, konce=True)
# ================= podział blach: triangulacja z wtopionymi granicami =================
def podzial(dom, pts, war=(), krok=.08, hmin=.016, dod=()):
    """war: poligony, których brzegi stają się krawędziami siatki; zwraca punkty, trójkąty i numer ostatniej warstwy (-1 tło)"""
    L = [shapely.segmentize(l, krok) for l in [dom.boundary] + [w.boundary for w in war] + list(dod)]; U = shapely.set_precision(unary_union(L), 2e-5); U = U.intersection(dom.buffer(4e-5)); idx, V, E = {}, [], []
    def nr(p): k = (round(p[0], 5), round(p[1], 5)); return idx.setdefault(k, len(idx))
    for g in getattr(U, 'geoms', [U]):
        if g.geom_type != 'LineString': continue
        k = [nr(p) for p in g.coords]; E += [(a, b) for a, b in zip(k, k[1:]) if a != b]
    V = list(idx); pts = np.asarray(pts, float); shapely.prepare(dom); q = shapely.points(pts); ok = shapely.contains(dom, q) & (shapely.distance(q, U) > hmin); V = [Vector(p) for p in V + [tuple(p) for p in pts[ok]]]
    v, _, f, *_ = delaunay_2d_cdt(V, list(set(E)), [], 0, 1e-6); v = np.array([tuple(p) for p in v]); T = np.array([(t[0], t[i], t[i + 1]) for t in f for i in range(1, len(t) - 1)]); m = v[T].mean(1); ok = shapely.contains_xy(dom, m[:, 0], m[:, 1]); T, m = T[ok], m[ok]; kl = np.full(len(T), -1)
    for i, w in enumerate(war): kl[shapely.contains_xy(w, m[:, 0], m[:, 1])] = i
    return v, T, kl
def wytnij(v, T): u, i = np.unique(T, return_inverse=True); return u, i.reshape(-1, 3)
def zaokr(P, r, n=5):
    """wielokąt z zaokrąglonymi narożnikami"""
    P = [np.array(p, float) for p in P]; R = []; r = r if isinstance(r, (list, tuple)) else [r] * len(P)
    for i, p in enumerate(P):
        a, b = P[i - 1] - p, P[(i + 1) % len(P)] - p; la, lb = np.linalg.norm(a), np.linalg.norm(b); k = min(r[i], la * .48, lb * .48); a, b = p + a / la * k, p + b / lb * k; R += [tuple((1 - t) ** 2 * a + 2 * t * (1 - t) * p + t * t * b) for t in np.linspace(0, 1, n)]
    return Polygon(R).buffer(0)
_ft = bpy.data.fonts.load('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')
def napis(t, w, h):
    """obrys liter w pudełku w × h, lewy dolny róg w zerze"""
    cu = bpy.data.curves.new('n', 'FONT'); cu.body = t; cu.font = _ft; cu.resolution_u = 4; o = bpy.data.objects.new('n', cu); sc.collection.objects.link(o); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    V = np.array([v.co[:2] for v in me.vertices]); g = unary_union([Polygon(V[list(p.vertices)]).buffer(1e-5) for p in me.polygons]); a, b, c, d = g.bounds; return skal(przes(g, -a, -b), w / (c - a), h / (d - b), origin=(0, 0)).simplify(h * .004)
# ---- szczegóły w jednej siatce nakładanej na blachę: nity, linie podziału, karby; r, g = miejsce w kwadracie, b = rodzaj ----
DET = {}; RD = dict(nit=0, linia=.25, karb=.5, wkret=1.)
def czworokat(node, V, N, rodz): D = DET.setdefault(node, [[], [], []]); D[0] += [tuple(v) for v in V]; D[1] += [tuple(n) for n in N]; D[2] += [(a, b, RD[rodz]) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]
def norm(v): v = np.asarray(v, float); return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
def kratka(p, n): t = np.cross(n, (0, 0, 1) if abs(n[2]) < .9 else (1, 0, 0)); t = norm(t); return t, np.cross(n, t)
def nity(node, P_, N_, co=.055, r=.0042, rodz='nit'):
    P_, N_ = np.asarray(P_, float), norm(N_); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P_, axis=0), axis=1))]); n = max(2, int(d[-1] / co / 1.22)); u = (np.arange(n) + .5) * d[-1] / n; R = np.stack([np.interp(u, d, P_[:, k]) for k in range(3)], 1); M = norm(np.stack([np.interp(u, d, N_[:, k]) for k in range(3)], 1))
    for p, m in zip(R, M): a, b = kratka(p, m); q = p + m * .0009; czworokat(node, [q - a * r - b * r, q + a * r - b * r, q + a * r + b * r, q - a * r + b * r], [m] * 4, rodz)
def rysa(node, P_, N_, w=.0045, rodz='linia'):
    P_, N_ = np.asarray(P_, float), norm(N_); t = norm(np.gradient(P_, axis=0)); b = norm(np.cross(N_, t)) * w / 2; q = P_ + N_ * .0007
    for i in range(len(P_) - 1): czworokat(node, [q[i] - b[i], q[i] + b[i], q[i + 1] + b[i + 1], q[i + 1] - b[i + 1]], [N_[i], N_[i], N_[i + 1], N_[i + 1]], rodz)
# ================= płat: NACA 2412, od połowy rozpiętości zwężany =================
ZW, WZN = 1.822, math.tan(math.radians(1.73)); KL, LO = .735, .765; XK, XP, XL, XT = .57, 2.605, 5.02, 5.27
def profil(f, g=.12, m=.02):
    f = np.clip(f, 0, 1); yt = 5 * g * (.2969 * np.sqrt(f) - .1260 * f - .3516 * f ** 2 + .2843 * f ** 3 - .1036 * f ** 4); yc = np.where(f < .4, m / .16 * (.8 * f - f * f), m / .36 * (.2 + .8 * f - f * f)); return yc, yt
def platR(x):
    t = np.clip((x - 2.6) / (XT - 2.6), 0, 1.09); le, c = 2.02 + .20 * t, 1.63 - .51 * t; q = np.clip((x - XT) / (5.5 - XT), 0, 1); k = np.sqrt(np.maximum(1 - q ** 2.2, 4e-4)); return le + (1 - k) * .50, c - (1 - k) * .50 + (1 - k) * .03, k, math.radians(1) * (3.0 - 3.2 * t)
def skrz(x, c):
    """punkt płata (prawe skrzydło): x wzdłuż rozpiętości, c = ±pierwiastek z ułamka cięciwy (+ góra); zwraca x, s, z"""
    x, c = np.broadcast_arrays(np.asarray(x, float), np.asarray(c, float)); f = c * c; le, ch, k, al = platR(x); yc, yt = profil(f); h = np.where(c >= 0, 1, -1) * yt * k + yc * k; z = ZW + np.maximum(x - .5, 0) * WZN + h * ch - f * ch * np.sin(al) + (1 - k) * .035; return np.stack([x, le + f * ch * np.cos(al), z], -1)
def normP(F, a, b, da, db): u, v = F(a + da, b) - F(a - da, b), F(a, b + db) - F(a, b - db); return norm(np.cross(u, v))
def naSwiat(q, st): q = np.asarray(q, float); return np.stack([q[..., 0] * st, S0 - q[..., 1], q[..., 2]], -1)
def dach(s): return skrz(np.full(np.shape(s), .45), np.sqrt(np.clip((np.asarray(s) - 2.02) / 1.63, 0, 1)))[..., 2]
# ================= kadłub: przekroje superelips zmierzone na zdjęciu z boku =================
sg = np.unique(np.concatenate([.43 + .22 * np.linspace(0, 1, 90) ** 2.2, np.arange(.65, 7.42, .006)]))
g_ = np.array([(43, 172), (44.5, 177), (46.3, 181.5), (50, 191), (55, 197), (60, 201.3), (70, 207.5), (80, 212), (90, 215), (100, 217), (120, 219), (150, 221), (200, 221), (230, 219.7), (260, 217.5), (300, 213.6), (340, 210), (400, 204.7), (450, 201), (500, 197.2), (560, 193), (570, 192)]); zb = PchipInterpolator(*np.array([px(*p) for p in g_]).T)(sg)
def zt_(s):
    a = np.array([px(*p) for p in ((43, 155.5), (44, 154), (46, 152.6), (50, 151.2), (60, 149.4), (80, 147.3), (100, 145.9), (120, 144.6), (125.2, 144.2))]); f1 = PchipInterpolator(a[:, 0], a[:, 1])
    f2 = PchipInterpolator((1.525, 1.62, 1.75, 1.88, 2.0, 2.10, 2.17), (1.508, 1.592, 1.701, 1.795, 1.868, float(dach(2.10)) + .008, float(dach(2.17)) + .008)); f4 = PchipInterpolator((3.60, 3.68, 3.76, 3.90, 4.05, 4.21, 4.30, 4.45, 4.7, 5.2, 5.7, 6.1, 6.54, 7.08, 7.35, 7.5), (float(dach(3.60)) + .008, 1.722, 1.682, 1.600, 1.508, 1.420, 1.392, 1.366, 1.345, 1.318, 1.290, 1.268, 1.245, 1.185, 1.135, 1.11))
    return np.where(s < 1.525, f1(np.minimum(s, 1.527)), np.where(s < 2.16, f2(np.clip(s, 1.525, 2.17)), np.where(s < 3.61, dach(s) + .008, f4(np.clip(s, 3.6, 7.5)))))
zt = zt_(sg)
_t = np.array([(.43, .150, 1.257, 2.1, 2.1, 0), (.436, .225, 1.25, 2.1, 2.2, 0), (.45, .300, 1.24, 2.2, 2.3, 0), (.48, .362, 1.22, 2.3, 2.5, 0), (.53, .405, 1.20, 2.4, 2.6, 0), (.62, .438, 1.17, 2.5, 2.8, 0), (.80, .462, 1.14, 2.7, 2.9, 0), (1.2, .490, 1.10, 3.1, 2.9, 0), (1.45, .505, 1.09, 3.4, 2.8, 0), (1.7, .520, 1.08, 3.7, 3.0, .03), (2.05, .535, 1.08, 3.9, 4.5, .055), (2.3, .545, 1.08, 4, 9, .07), (3.3, .535, 1.08, 4, 9, .08), (3.62, .505, 1.08, 3.8, 6, .09), (3.80, .485, 1.07, 3.7, 3.7, .09), (4.0, .458, 1.07, 3.5, 3.1, .08), (4.25, .428, 1.06, 3.4, 2.8, .03), (4.7, .372, 1.06, 3.3, 2.8, 0), (5.5, .268, 1.05, 3.1, 2.7, 0), (6.5, .145, 1.045, 2.8, 2.6, 0), (7.1, .076, 1.03, 2.5, 2.5, 0), (7.42, .042, 1.01, 2.3, 2.3, 0)])
wT, zwT, nbT, ntT, taT = [PchipInterpolator(_t[:, 0], _t[:, k])(sg) for k in range(1, 6)]; NV = 48; vg = np.linspace(0, 1, 2 * NV + 1); TAB = np.zeros((len(sg), 2 * NV + 1, 2)); _g = np.geomspace(1e-8, .5, 160); PSI = np.concatenate([[0], _g, np.linspace(.51, 1.06, 60), math.pi / 2 - _g[::-1], [math.pi / 2]])
for i in range(len(sg)):
    for d, n, h in ((0, nbT[i], zb[i] - zwT[i]), (1, ntT[i], zt[i] - zwT[i])):
        x, z = np.clip(np.cos(PSI), 0, 1) ** (2 / n), np.sin(PSI) ** (2 / n); x = x * wT[i] * (1 - d * taT[i] * z); z = zwT[i] + h * z; x[-1] = 0; l = np.concatenate([[0], np.cumsum(np.hypot(np.diff(x), np.diff(z)))]); u = np.linspace(0, l[-1], NV + 1); q = np.stack([np.interp(u, l, x), np.interp(u, l, z)], 1)
        if d: TAB[i, NV:] = q
        else: TAB[i, :NV + 1] = q[::-1]
_ti = RegularGridInterpolator((sg, vg), TAB, bounds_error=False, fill_value=None); LV = 1.7      # LV: przeliczenie parametru obwodu na metry
def kad(s, t): s, t = np.broadcast_arrays(np.asarray(s, float), np.asarray(t, float)); q = _ti(np.stack([np.clip(s, sg[0], sg[-1]), np.clip(t / LV, 0, 1)], -1)).reshape(s.shape + (2,)); return np.stack([q[..., 0], s, q[..., 1]], -1)
def kadN(s, t): return normP(kad, s, t, np.where(np.asarray(s) < .52, .0015, .006), .02)
# czoło nosa mieści się w paru cm parametru s, więc do podziału na trójkąty s rozciąga się do długości łuku blachy
_u = np.concatenate([[0], np.cumsum(np.where(sg[1:] < .72, np.maximum(np.hypot(np.diff(sg), np.linalg.norm(np.diff(TAB, axis=0), axis=2).mean(1)), np.diff(sg)), np.diff(sg)))]); _u += sg[-1] - _u[-1]
def naU(g): return shapely.transform(g, lambda c: np.stack([np.interp(c[:, 0], sg, _u), c[:, 1]], 1))
def naT(s, z):      # wysokość z -> parametr obwodu
    i = int(np.clip(np.searchsorted(sg, s) - 1, 0, len(sg) - 2)); w = (s - sg[i]) / (sg[i + 1] - sg[i]); r = TAB[i, :, 1] * (1 - w) + TAB[i + 1, :, 1] * w; return float(np.interp(z, r, vg)) * LV
def bok(P, gest=.03):
    """wielokąt z widoku z boku (s, z) na blachę; z = 9 oznacza oś kadłuba u góry, -9 u dołu"""
    P = P if isinstance(P, shapely.Geometry) else Polygon(P); f = lambda c: np.array([(s, naT(s, z)) for s, z in np.asarray(c)[:, :2]]); return shapely.transform(shapely.segmentize(P, gest), f).buffer(0)
G = lambda *p: [px(*q) for q in p]
PASY = [(G((127, 188.9), (160, 185.4), (200, 180.4), (240, 175.4), (290, 171.4), (330, 170), (355.5, 169.3), (349, 180.2), (330, 180.2), (290, 180.4), (240, 182.2), (200, 184.6), (160, 187.4)), GRANAT), (G((104, 194.4), (160, 190.8), (200, 188.8), (240, 186.8), (279.5, 185.2), (276, 191.8), (240, 192.2), (200, 192.6), (160, 193.3)), GRAFIT), (G((148, 198.6), (200, 197.9), (249, 197), (246, 203), (200, 201), (165, 199.3)), CZERW), (G((183, 179.2), (210, 174.4), (249.5, 169.8), (247.8, 172.6), (210, 177.0)), ZLOTO)]
DRZWI = zaokr([(2.19, 1.70), (3.04, 1.695), (3.055, 1.60), (3.045, 1.25), (3.02, .98), (2.92, .75), (2.76, .655), (2.07, .655), (2.13, 1.2)], [.03, .03, .05, .2, .2, .2, .1, .04, .2]); OKNO_D = zaokr([(2.272, 1.672), (2.985, 1.628), (3.022, 1.58), (2.998, 1.302), (2.225, 1.348)], [.05, .05, .05, .06, .06]); OKNO_T = zaokr([(3.112, 1.606), (3.60, 1.574), (3.715, 1.52), (3.86, 1.335), (3.80, 1.284), (3.105, 1.284)], [.045, .10, .10, .06, .06, .06])
SZ_P = bok([(1.525, 9), (1.527, 1.499), (1.545, 1.480), (1.58, 1.452), (1.63, 1.424), (1.725, 1.390), (1.86, 1.360), (1.98, 1.350), (2.025, 1.368), (2.065, 1.44), (2.10, 1.55), (2.14, 1.70), (2.145, 1.80), (2.13, 9)]); SZ_T = bok([(3.735, 9), (3.742, 1.675), (3.765, 1.60), (3.83, 1.50), (3.93, 1.405), (4.00, 1.375), (4.08, 1.383), (4.15, 1.40), (4.205, 9)]).difference(pudlo(3, LV - .055, 5, 9))
KUFER = zaokr([(3.69, 1.218), (4.055, 1.196), (4.075, .675), (3.705, .655)], .04)
# wloty z przodu: rzut czołowy (x, z) na powierzchnię nosa
_s, _v = np.meshgrid(sg[sg < .80], np.linspace(0, 1, 160) * LV, indexing='ij'); _p = kad(_s, _v).reshape(-1, 3); _rz = LinearNDInterpolator(_p[:, [0, 2]], np.stack([_s.ravel(), _v.ravel()], 1))
def czolo(P): return shapely.transform(shapely.segmentize(P, .02), lambda c: np.stack([_rz(np.maximum(c[:, 0], .004), c[:, 1])[:, 0], np.where(c[:, 0] < .003, -.05, _rz(np.maximum(c[:, 0], .004), c[:, 1])[:, 1])], 1)).buffer(0)
WLOT = czolo(zaokr([(.182, 1.352), (.300, 1.348), (.352, 1.29), (.350, 1.20), (.300, 1.155), (.200, 1.150), (.172, 1.20), (.172, 1.30)], .04)); FILTR = czolo(Polygon([(0, .900), (.115, .900), (.115, .792), (0, .792)]))
stS = np.concatenate([np.interp(np.arange(_u[0] + .02, np.interp(.70, sg, _u), .032), _u, sg), [.73, .81], np.arange(.90, 1.5, .1), np.arange(1.55, 2.2, .055), np.arange(2.25, 3.7, .12), np.arange(3.74, 4.3, .07), np.arange(4.4, 7.3, .17)]); stT = np.linspace(0, 1, 21) * LV; siatS = np.array([(s, t) for s in stS for t in stT])
DOM = pudlo(.43, 0, 7.36, LV); wys = lambda g, d: g.buffer(-d)
def tekstK(st):      # znaki czyta się z obu stron od lewej
    g = napis('SP-TAM', 1.465, .243); g = obr(g, -.7 if st < 0 else .7, origin=(0, 0)); s0, z0 = px(371, 187.7)
    return przes(g, s0, z0) if st < 0 else shapely.transform(g, lambda c: np.stack([s0 + 1.465 - c[:, 0], z0 - .018 + c[:, 1]], 1))
WAR_DRZ = {}
def kadlub(st):
    pas = [(bok(p), c) for p, c in PASY]; oz = bok(tekstK(st)); zt_ = [(bok(OKNO_D), 'R'), (bok(wys(OKNO_D, .012)), 'S'), (bok(OKNO_T), 'R'), (bok(wys(OKNO_T, .011)), 'S'), (SZ_P, 'R'), (wys(SZ_P, .014).union(SZ_P.intersection(pudlo(1.53, LV - .05, 2.125, 9))), 'S'), (SZ_T, 'R'), (wys(SZ_T, .012), 'S')]
    war = pas + [(oz, ZLOTO), (WLOT, 'D'), (FILTR, 'D'), (bok([(1.24, -9), (1.24, .56), (1.37, .55), (1.37, -9)]), CZARN)] + zt_; drz = bok(DRZWI); dr = [drz]
    zak = unary_union([w.boundary for w, _ in war] + [drz.boundary]); qs = shapely.points(siatS); pk = siatS[shapely.distance(shapely.transform(qs, lambda c: np.stack([np.interp(c[:, 0], sg, _u), c[:, 1]], 1)), naU(zak)) > np.where(siatS[:, 0] < .70, .016, .07)]
    v, T, kl = podzial(naU(shapely.segmentize(DOM, .02)), np.stack([np.interp(pk[:, 0], sg, _u), pk[:, 1]], 1), [naU(w) for w, _ in war], .07, dod=[naU(drz.boundary)]); v = np.stack([np.interp(v[:, 0], _u, sg), v[:, 1]], 1); m = v[T].mean(1); wd = shapely.contains_xy(drz, m[:, 0], m[:, 1]); P_, N_ = kad(v[:, 0], v[:, 1]), kadN(v[:, 0], v[:, 1]); W, Nw = naSwiat(P_, st), N_ * (st, -1, 1); L = 'L' if st < 0 else 'P'
    kol = [BIEL if k < 0 else war[k][1] for k in kl]; gr = {}
    for i, c in enumerate(kol): gr.setdefault((wd[i], c), []).append(i)
    for (d, c), ii in gr.items():
        if c == 'D': continue
        u, t = wytnij(v, T[ii]); node = 'drzwi' + L if d else 'kadlub'
        if c == 'S': siatka(node, 'szyba', W[u] - Nw[u] * .004, t, (.5, .5, .5), Nw[u])
        else: siatka(node, 'guma' if c == 'R' else 'lakier', W[u], t, (.03, .031, .033) if c == 'R' else c, Nw[u])
    # wnętrze: ta sama siatka cofnięta o grubość ściany, tapicerka pod parapetem i jasna podsufitka
    WN[0] = 1; ok = [bok(OKNO_D), bok(OKNO_T), SZ_P, SZ_T]; v, T, kl = podzial(pudlo(1.50, 0, 4.20, LV), [(s, t) for s in np.concatenate([np.arange(1.6, 2.4, .10), np.arange(2.6, 3.6, .24), np.arange(3.66, 4.2, .10)]) for t in np.linspace(0, 1, 15) * LV], ok, .10, .03, [drz.boundary]); m = v[T].mean(1); wd = shapely.contains_xy(drz, m[:, 0], m[:, 1]); wew = kl < 0; W, Nw = naSwiat(kad(v[:, 0], v[:, 1]), st), kadN(v[:, 0], v[:, 1]) * (st, -1, 1)
    for d in (False, True):
        ii = np.nonzero(wew & (wd == d))[0]; u, t = wytnij(v, T[ii]); q = W[u] - Nw[u] * .028; s_ = v[u, 0]; suf = np.interp(s_, (2.10, 2.17, 2.32, 3.6, 3.72), (1.868, 1.82, 1.712, 1.712, 1.70)) + .012 * (1 - (q[:, 0] / .47) ** 2); q[:, 2] = np.minimum(q[:, 2], np.where((s_ > 2.09) & (s_ < 3.73), suf, 9)); c = np.where((q[:, 2] > 1.30)[:, None], (.36, .345, .315), np.where((q[:, 2] > 1.10)[:, None], (.235, .222, .20), (.115, .112, .11))); c = np.where((s_ < 1.84)[:, None], (.02, .02, .021), c); siatka('drzwi' + L if d else 'kadlub', 'tkanina', q, t, c, -Nw[u])
    for g, node, c in ((SZ_P, 'kadlub', (.05, .05, .052)), (SZ_T, 'kadlub', (.30, .29, .27)), (bok(OKNO_T), 'kadlub', (.30, .29, .27)), (bok(OKNO_D), 'drzwi' + L, (.30, .29, .27))):
        for g1 in getattr(g, 'geoms', [g]):
            k = np.array(shapely.segmentize(g1, .06).exterior.coords)[:-1]; k = k[k[:, 1] < LV - 1e-3] if g is not SZ_P else k; a, n = naSwiat(kad(k[:, 0], k[:, 1]), st), kadN(k[:, 0], k[:, 1]) * (st, -1, 1); pasy(node, 'plastik', [a - n * .006, a - n * .030], c, zam=g is not SZ_P); WSZ[-1]['obie'] = 1
    WN[0] = 0
    # wloty: tunel i ciemne wnętrze z żebrami cylindrów
    for g, gl in ((WLOT, .17), (FILTR, .035)):
        k = np.array(shapely.segmentize(g, .02).exterior.coords)[:-1]; k = k if g is WLOT else k[k[:, 1] > .002]; a = naSwiat(kad(k[:, 0], k[:, 1]), st); n = kadN(k[:, 0], k[:, 1]) * (st, -1, 1); c = a.mean(0); b = a + (0, -gl, 0); b = b + (c + (0, -gl, 0) - b) * .06; pasy('kadlub', 'plastik', [a, b], (.05, .05, .052) if g is WLOT else (.30, .30, .30), zam=g is WLOT); WSZ[-1]['obie'] = 1
        if g is WLOT: zamk = np.concatenate([a, a[:1]]); path('kadlub', 'lakier', BIEL, [tuple(p) for p in zamk[::3]] + [tuple(a[0])], .007, 2)
    if st < 0: p0 = kad(.60, naT(.60, .845)); s1 = float(p0[1]) + .05; cube('kadlub', 'tkanina', (.10, .075, .05), Pt(0, s1, .845), (.215, .01, .105), 0); [cube('kadlub', 'alu', (.24, .24, .24), Pt(x, s1 - .008, .845), (.004, .006, .10), 0) for x in np.linspace(-.09, .09, 8)]; [cube('kadlub', 'alu', (.24, .24, .24), Pt(0, s1 - .008, z), (.20, .006, .004), 0) for z in (.815, .845, .875)]
    c = Pt(st * .258, .62, 1.245); cube('kadlub', 'plastik', (.02, .02, .021), c, (.19, .01, .19), 0); [cube('kadlub', 'alu', (.085, .085, .09), Pt(st * .262, .565, 1.17 + .024 * k), (.17, .06, .007), 0) for k in range(8)]
    # linie podziału i nity
    lin = lambda Q, w=.0045, node='kadlub', r='linia': rysa(node, naSwiat(kad(*np.array(Q).T), st), kadN(*np.array(Q).T) * (st, -1, 1), w, r); nit = lambda Q, co=.06, r=.0042, k='nit': nity('kadlub', naSwiat(kad(*np.array(Q).T), st), kadN(*np.array(Q).T) * (st, -1, 1), co, r, k)
    brz = lambda g, k=.05: np.array(shapely.segmentize(g, k).exterior.coords); pion = lambda s, a=0, b=1, n=26: [(s, t * LV) for t in np.linspace(a, b, n)]; poz = lambda s0, s1, z0, z1, n=26: [(s, naT(s, z0 + (z1 - z0) * (s - s0) / (s1 - s0))) for s in np.linspace(s0, s1, n)]
    lin(brz(drz), .007); lin(brz(bok(DRZWI.buffer(-.012))), .003, 'drzwi' + L); lin(brz(bok(OKNO_D.buffer(.016))), .004, 'drzwi' + L); nit(brz(bok(OKNO_T.buffer(.022))), .05)
    if st < 0: lin(brz(bok(KUFER)), .006); nit(brz(bok(KUFER.buffer(.02))), .05)
    lin(pion(1.335, 0, .62) + [(1.375, .66 * LV), (1.39, .70 * LV), (1.39, .78 * LV), (1.39, LV)], .007); lin(pion(.60), .004); lin(poz(.47, 1.375, 1.215, 1.165), .006); nit(poz(.62, 1.34, 1.218, 1.180), .14, .0075, 'wkret'); nit(pion(1.35, .05, .60), .13, .0075, 'wkret'); nit(pion(1.375, .70, .98), .13, .0075, 'wkret')
    lin(brz(bok(zaokr([(1.18, 1.40), (1.31, 1.395), (1.31, 1.27), (1.18, 1.275)], .02))), .004)      # klapka oleju
    for s in (3.62, 4.33, 4.95, 5.55, 6.12, 6.62): lin(pion(s, .02, .93 if s > 4 else .60), .0035); nit(pion(s + .014, .04, .92 if s > 4 else .58), .06); nit(pion(s - .014, .04, .92 if s > 4 else .58), .06)
    for z0, z1, a, b in ((1.245, 1.165, 4.1, 7.2), (.83, .90, 4.1, 6.6), (1.30, 1.21, 4.25, 6.5)): nit(poz(a, b, z0, z1), .045)
    for z0, z1, a, b in ((.60, .60, 1.45, 3.6), (1.28, 1.255, 1.42, 2.08), (1.235, 1.235, 3.08, 3.68), (.86, .84, 3.08, 3.68), (.86, .86, 1.42, 2.06)): nit(poz(a, b, z0, z1), .05)
    nit(pion(1.43, .1, .66), .05); nit(pion(2.03, .06, .62), .05); nit(brz(SZ_P.buffer(.018).intersection(DOM)), .06); nit(poz(3.95, 4.24, 1.345, 1.385), .05)
    q = [(6.41 + .066 * math.cos(a), naT(6.41 + .066 * math.cos(a), 1.085 + .066 * math.sin(a))) for a in np.linspace(0, 2 * math.pi, 25)]; lin(q, .0035); nit(q[2::8] + q[2:3], .19, .006, 'wkret')      # okrągła pokrywa rewizyjna
    for s, w_, c in ((6.485, .115, SZARY), (6.725, .062, CZARN)): p = naSwiat(kad(s, naT(s, px(0, 185.2)[1])), st); n = kadN(np.array([s]), np.array([naT(s, .96)]))[0] * (st, -1, 1); a = norm(np.cross((0, 0, 1), n)); siatka('kadlub', 'alu', [p + n * .0015 + a * i * w_ / 2 + np.array((0, 0, j * .024)) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2), (0, 2, 3)], c, [n] * 4)
    return v, T
for st in (-1, 1): kadlub(st)
for st in (-1, 1): PIV['drzwi' + ('L' if st < 0 else 'P')] = Pt(st * .535, 2.11, 1.15); a = norm(naSwiat(kad(2.19, naT(2.19, 1.68)), st) - naSwiat(kad(2.075, naT(2.075, .68)), st)); OSIE['drzwi' + ('L' if st < 0 else 'P')] = tuple(a)
PIV['kadlub'] = (0, 0, 0)
k = np.array([naSwiat(kad(.4301, t), s_) for s_, ts in ((1, np.linspace(0, LV, 24)), (-1, np.linspace(LV, 0, 24)[1:-1])) for t in ts]); siatka('kadlub', 'plastik', np.concatenate([k, [k.mean(0)]]), [(i, (i + 1) % len(k), len(k)) for i in range(len(k))], BIEL, [(0, 1, 0)] * (len(k) + 1))
k = np.array([naSwiat(kad(7.358, t), s_) for s_, ts in ((1, np.linspace(0, LV, 12)), (-1, np.linspace(LV, 0, 12)[1:-1])) for t in ts]); siatka('kadlub', 'plastik', np.concatenate([k, [k.mean(0)]]), [(i, (i + 1) % len(k), len(k)) for i in range(len(k))], (.04, .04, .042), [(0, -1, 0)] * (len(k) + 1))
# listwa pośrodku tylnej szyby, klamki, zawiasy, stopnie, wlew statyczny
k = np.linspace(3.70, 4.25, 12); [siatka('kadlub', 'lakier', [Pt(x, s, float(kad(s, LV)[2]) + .004 - .006 * (abs(x) > .02)) for s in k for x in (-.03, -.02, .02, .03)], [t for i in range(11) for j in range(3) for t in ((i * 4 + j, i * 4 + j + 1, i * 4 + j + 5), (i * 4 + j, i * 4 + j + 5, i * 4 + j + 4))], BIEL, [(0, .5, .85)] * 48)]; nity('kadlub', [Pt(0, s, float(kad(s, LV)[2]) + .004) for s in k], [(0, -.5, .85)] * 12, .09, .007, 'wkret')
for st in (-1, 1):
    L = 'L' if st < 0 else 'P'
    def naB(s, z, d=0.): t = naT(s, z); return naSwiat(kad(s, t), st) + kadN(np.array([s]), np.array([t]))[0] * (st, -1, 1) * d
    cube('drzwi' + L, 'metal', (.55, .55, .56), naB(2.86, 1.215, .004), (.012, .13, .030), .004); cube('drzwi' + L, 'metal', (.62, .62, .63), naB(2.87, 1.217, .013), (.010, .085, .018), .004); cyl('drzwi' + L, 'metal', STAL, naB(2.76, 1.215, 0), naB(2.76, 1.215, .006), .010, .001, 14)
    for z, s in ((1.27, 2.115), (.80, 2.075)): cyl('kadlub', 'lakier', BIEL, naB(s, z, .006) + (0, .055, 0), naB(s, z, .006) - (0, .055, 0), .007, .001, 8); cube('kadlub', 'lakier', BIEL, naB(s, z, .003), (.008, .10, .026), .002)
    if st < 0: cyl('kadlub', 'metal', STAL, naB(3.98, 1.02, 0), naB(3.98, 1.02, .004), .011, .001, 14); cyl('kadlub', 'plastik', CZARN, naB(3.93, .89, 0), naB(3.93, .89, .003), .009, 0, 12); cyl('kadlub', 'plastik', CZARN, naB(3.97, .89, 0), naB(3.97, .89, .003), .012, .002, 12)
    cube('kadlub', 'alu', (.45, .45, .46), naB(1.70, .685, .002), (.008, .15, .030), .003)
# ================= skrzydła =================
def dz(x): return np.maximum(np.asarray(x) - .5, 0) * WZN
CD = 1.15; cs = np.array([0, .035, .075, .12, .175, .24, .31, .39, .48, .58, .68, .78, .86, .93, 1.]); xsG = np.concatenate([[.36, .45, .52], np.arange(.7, 5.2, .30), XT + .23 * np.array([0, .25, .45, .62, .76, .87, .95, 1])]); siatP = np.array([(x, s_ * c * CD) for x in xsG for c in cs for s_ in (-1, 1)])
skrC = lambda x, t: skrz(x, np.asarray(t) / CD)
def skrzN(x, t): return normP(skrC, x, t, .01, .012)
LAMPA = (2.80, 3.12, .215)
def skrzydlo(st):
    ck, cl = math.sqrt(KL) * CD, math.sqrt(LO) * CD; dom = pudlo(.36, -CD, 5.5, CD); L = 'L' if st < 0 else 'P'
    for c0, a, b in ((ck, XK, XP), (cl, XP, XL)): dom = dom.difference(pudlo(a, c0, b, 9)).difference(pudlo(a, -9, b, -c0))
    dom = dom.difference(pudlo(0, -.36 * CD, .43, .30 * CD)); war = []      # noska nie widać przez przednią szybę
    if st < 0:
        g = napis('SP-TAM', 2.56, .43); war = [(shapely.transform(shapely.segmentize(g, .12), lambda c: np.stack([2.60 + c[:, 0], -CD * np.sqrt((.60 * 1.4 - c[:, 1]) / platR(2.60 + c[:, 0])[1])], 1)).buffer(0), CZARN), (pudlo(LAMPA[0], -LAMPA[2] * CD, LAMPA[1], LAMPA[2] * CD), 'S')]
    v, T, kl = podzial(dom, siatP, [w for w, _ in war], .30, dod=[LineString([(.36, 0), (5.5, 0)])]); P_ = naSwiat(skrC(v[:, 0], v[:, 1]), st); N_ = skrzN(v[:, 0], v[:, 1]) * (st, -1, 1); node = 'kadlub'
    for k in range(-1, len(war)):
        ii = kl == k
        if ii.any(): u, t = wytnij(v, T[ii]); c = BIEL if k < 0 else war[k][1]; siatka(node, 'szyba' if c == 'S' else 'lakier', P_[u], t, (.5, .5, .5) if c == 'S' else c, N_[u])
    # ściany w szczelinach klap i lotek
    for c0, a, b in ((ck, XK, XP), (cl, XP, XL)): X = np.linspace(a, b, 9); pasy(node, 'lakier', [naSwiat(skrC(X, c0 * w), st) + (0, wc, 0) for w, wc in ((1, 0), (.3, .02), (-.3, .02), (-1, 0))], (.20, .20, .20), zam=False); WSZ[-1]['obie'] = 1
    for x0, c0 in ((XK, ck), (XL, cl), (XP, ck)): f = np.linspace(c0, CD, 7); pasy(node, 'lakier', [naSwiat(skrC(np.full(7, x0), f), st), naSwiat(skrC(np.full(7, x0), -f), st)], BIEL, zam=False); WSZ[-1]['obie'] = 1
    for x0, c0, c1 in ((.36, .30, 1), (.43, 0, .37)): f = np.linspace(c0, c1, 9) * CD; pasy(node, 'lakier', [naSwiat(skrC(np.full(9, x0), f), st), naSwiat(skrC(np.full(9, x0), -f), st)], (.5, .5, .49), zam=False); WSZ[-1]['obie'] = 1      # żebra przy kadłubie
    # karbowane klapy i lotki
    def ster(node, a, b, f0, n, luz=.003, h=.0036):
        xk = []; d = (b - a - .06) / n
        for i in range(n): m = a + .03 + d * (i + .5); xk += [(m - .020, 0), (m - .007, 1), (m + .007, 1), (m + .020, 0)]
        xk = [(a + luz, 0)] + xk + [(b - luz, 0)]; R = []; ff = np.array([.012, .05, .15, .93, 1]);
        for x, g in xk:
            le, ch, _, _ = platR(np.array(x)); f = f0 + (1 - f0) * ff; up, lo = skrz(np.full(5, x), np.sqrt(f)), skrz(np.full(5, x), -np.sqrt(f)); k = h * g * np.array([0, 0, 1, .8, 0]); up[:, 2] += k; lo[:, 2] -= k; sr = (up[0] + lo[0]) / 2; gr = (up[0, 2] - lo[0, 2]) / 2; up[0, 2], lo[0, 2] = sr[2] + gr * .62, sr[2] - gr * .62; no = sr - (0, .010, 0); lo[-1, 2] = up[-1, 2] - .003; R.append(naSwiat(np.concatenate([[no], up, lo[::-1]]), st))
        pasy(node, 'lakier', R, BIEL, konce=True); p, q = [naSwiat((skrz(x, math.sqrt(f0 + .02)) * .35 + skrz(x, -math.sqrt(f0 + .02)) * .65), st) for x in (a, b)]; PIV[node] = tuple(p); OSIE[node] = tuple(norm(q - p) * st)
    ster('klapa' + L, XK, XP, KL, 21); ster('lotka' + L, XP, XL, LO, 24)
    ln = lambda Q, w=.004: rysa(node, naSwiat(skrC(*np.array(Q).T), st), skrzN(*np.array(Q).T) * (st, -1, 1), w); nt = lambda Q, co=.05, r=.0040: nity(node, naSwiat(skrC(*np.array(Q).T), st), skrzN(*np.array(Q).T) * (st, -1, 1), co, r)
    for sg_ in (1, -1):
        for f in (.27, .70): nt([(x, sg_ * CD * math.sqrt(f)) for x in np.linspace(.6, 5.2, 30)], .055)
        for x in (.60, 1.55, 2.60, 3.55, 4.45, 5.23): ln([(x, sg_ * CD * c) for c in np.linspace(.10, .83, 16)], .0035)
        for x in (1.08, 1.58, 2.06, 2.63, 3.10, 3.58, 4.02, 4.48, 4.88): nt([(x, sg_ * CD * c) for c in np.linspace(.22, .82, 14)], .075)
    ln([(XT, t) for t in np.linspace(-CD, CD, 50)], .005)
    # korek paliwa, odpowietrznik, przejście ze światłami na końcówce
    p, n = naSwiat(skrC(1.35, CD * .50), st), (skrzN(np.array([1.35]), np.array([CD * .50])) * (st, -1, 1))[0]; cyl(node, 'metal', STAL, p - n * .004, p + n * .006, .042, .003, 24); cube(node, 'metal', (.75, .75, .76), p + n * .008, (.05, .010, .008), .002)
    p = naSwiat(skrz(5.40, .10), st) + (0, .012, .004); toczone(node, 'swieci', (1, .02, .015) if st < 0 else (.02, 1, .25), p - np.array((0, .03, 0)), (0, 1, 0), [(-.01, .018), (.012, .020), (.032, .013), (.040, 0)], 12); WSZ[-1]['kan'] = 4; cube(node, 'lakier', BIEL, p - np.array((0, .055, 0)), (.045, .06, .036), .012)
    p = p + np.array((-st * .075, .012, .000)); toczone(node, 'swieci', (1, 1, 1), p - np.array((0, .03, 0)), (0, 1, 0), [(-.01, .016), (.012, .018), (.028, .010), (.034, 0)], 12); WSZ[-1]['kan'] = 2; cube(node, 'lakier', BIEL, p - np.array((0, .055, 0)), (.040, .05, .034), .010)
    # zastrzał z owiewkami i cięgno przy nasadzie
    A_, B_ = Pt(st * .515, 2.035, .635), naSwiat(skrz(2.62, -math.sqrt(.20)), st); oplyw(node, 'lakier', BIEL, A_, B_ + (0, 0, .015), [(0, .24, .12), (.018, .21, .105), (.045, .155, .066), (.075, .125, .052), (.5, .122, .050), (.93, .122, .050), (.96, .14, .056), (.985, .20, .085), (1, .26, .12)])
for st in (-1, 1): skrzydlo(st)
# światła lądowania i kołowania w lewym nosku, pod przezroczystą osłoną
x0, x1 = LAMPA[:2]; r_ = [naSwiat(skrz(x, c), -1) for x in (x0, x1) for c in (LAMPA[2], -LAMPA[2])]; siatka('kadlub', 'plastik', [r_[0], r_[1], r_[3], r_[2]], [(0, 1, 2), (0, 2, 3)], (.10, .10, .105), [(0, 1, 0)] * 4)
for x in (x0 + .001, x1 - .001): c_ = np.linspace(-LAMPA[2], LAMPA[2], 9); q = naSwiat(skrz(np.full(9, x), c_), -1); siatka('kadlub', 'lakier', np.concatenate([q, [r_[0] * .5 + r_[1] * .5 if x < x0 + .01 else r_[2] * .5 + r_[3] * .5]]), [(i, i + 1, 9) for i in range(8)], (.45, .45, .45)); WSZ[-1]['obie'] = 1
SWL = []
for x in (2.88, 3.04): p = (naSwiat(skrz(x, .16), -1) + naSwiat(skrz(x, -.16), -1)) / 2 + (0, .010, -.002); toczone('kadlub', 'metal', (.85, .85, .86), p - np.array((0, .05, 0)), (0, 1, -.08), [(0, .012), (.012, .035), (.030, .052), (.040, .056), (.042, .058), (.036, .060)], 24); toczone('kadlub', 'swieci', (1, .93, .80), p - np.array((0, .05, 0)), (0, 1, -.08), [(.034, .053), (.037, .035), (.038, 0)], 24); WSZ[-1]['kan'] = 3; SWL.append(p)
# rurka Pitota i czujnik przeciągnięcia, odciąg pod skrzydłem
p = naSwiat(skrz(2.18, -math.sqrt(.12)), -1); oplyw('kadlub', 'lakier', BIEL, p + (0, 0, .01), p + (0, .02, -.085), [(0, .07, .024), (1, .05, .018)]); cyl('kadlub', 'metal', ALU, p + (0, -.02, -.090), p + (0, .16, -.086), .010, .003, 14); cyl('kadlub', 'plastik', CZARN, p + (0, .158, -.086), p + (0, .162, -.086), .006, 0, 10)
for st in (-1, 1): p = naSwiat(skrz(2.72, -math.sqrt(.26)), st); torus('kadlub', 'metal', STAL, tuple(p - (0, 0, .012)), .016, .004, 'X', 14, 6); p = naSwiat(skrz(2.50, -math.sqrt(.34)), st); path('kadlub', 'alu', SZARY, [tuple(p), tuple(p - (0, .0, .05)), tuple(p - (0, .06, .065))], .005, 4) if st < 0 else None
p = naSwiat(skrz(.95, -.05), -1); cube('kadlub', 'plastik', CZARN, p, (.045, .008, .012), .002)
# anteny na dachu, pod kadłubem i na stateczniku
for x, s, dx in ((-.50, 2.86, 0), (.42, 2.98, 0)): z = float(dach(s)); oplyw('kadlub', 'lakier', BIEL, Pt(x, s, z - .004), Pt(x, s + .035, z + .055), [(0, .11, .045), (.12, .085, .032), (1, .050, .020)]); oplyw('kadlub', 'lakier', BIEL, Pt(x, s + .034, z + .052), Pt(x, s + .095, z + .125), [(0, .050, .020), (1, .026, .013)]); cyl('kadlub', 'lakier', (.6, .6, .59), Pt(x, s + .092, z + .121), Pt(x, s + .285, z + .325), .0042, 0, 6, .0026)
toczone('kadlub', 'lakier', BIEL, Pt(0, 2.62, float(dach(2.62)) + .006), (0, 0, 1), [(0, .055), (.012, .052), (.018, .040), (.020, 0)], 20); oplyw('kadlub', 'lakier', BIEL, Pt(0, 3.55, .53), Pt(0, 3.60, .43), [(0, .09, .016), (1, .065, .010)]); oplyw('kadlub', 'plastik', (.33, .17, .035), Pt(0, 4.62, .665), Pt(0, 4.64, .585), [(0, .30, .10), (.6, .28, .085), (1, .20, .05)]); cyl('kadlub', 'alu', CZARN, Pt(.0, 4.42, 1.36), Pt(0, 4.58, 1.60), .0022, 0, 5)
# ================= ogon =================
KS = G((330, 153.5), (345, 150.2), (400, 145.5), (450, 142), (478, 140.2), (492, 139), (503, 136.6), (511, 133), (518, 127.8), (524, 121.6), (545, 99.5), (560, 83.6), (568, 75.2), (573, 69.6), (577, 65.6), (581, 63.4), (585, 63.2), (598.5, 66.2)); ZAW0, ZAW1 = np.array(px(554.5, 174.5)), np.array(px(598.5, 66.2))
kraw = LineString(KS); DS = Polygon(KS + [tuple(ZAW0), (6.9, 1.12), (4.35, 1.28)]).buffer(0); czubS = LineString(KS)
def grubS(s, z):
    d = shapely.distance(shapely.points(s, z), czubS); T_ = np.interp(s, (4.3, 5.9, 6.8), (.016, .030, .056)) * np.interp(z, (1.45, 2.58), (1, .62)); q = np.clip(d / .26, 0, 1); hz = np.clip(((ZAW0[0] + (z - ZAW0[1]) * (ZAW1[0] - ZAW0[0]) / (ZAW1[1] - ZAW0[1])) - s) / .75, 0, 1); return T_ * np.sqrt(1 - (1 - q) ** 2) * (.62 + .38 * np.minimum(hz * 1.6, 1)) + .0008
def tafla(node, dom, h, war, pts, st, krok=.10, dod=(), mat='lakier'):
    """symetryczna powierzchnia pionowa: obrys (s, z) i połowa grubości"""
    v, T, kl = podzial(dom, pts, [w for w, _ in war], krok, .012, dod); P_ = np.stack([h(v[:, 0], v[:, 1]) * st, S0 - v[:, 0], v[:, 1]], 1); e = .006; gs, gz = (h(v[:, 0] + e, v[:, 1]) - h(v[:, 0] - e, v[:, 1])) / (2 * e), (h(v[:, 0], v[:, 1] + e) - h(v[:, 0], v[:, 1] - e)) / (2 * e); N_ = norm(np.stack([np.full(len(v), st), gs, -gz], 1))
    for k in range(-1, len(war)):
        ii = kl == k
        if ii.any(): u, t = wytnij(v, T[ii]); siatka(node, mat, P_[u], t, BIEL if k < 0 else war[k][1], N_[u])
PS = [(Polygon(G((476, 155.6), (530, 150.1), (592, 144.6), (589, 150), (540, 152.6), (500, 155))), GRANAT), (Polygon(G((458, 158.6), (500, 156), (544.5, 155.2), (541.5, 158), (500, 158.5))), GRAFIT), (Polygon(G((504, 149.8), (534.5, 147.3), (532.5, 149.2))), ZLOTO)]
ps = np.array([(s, z) for s in np.arange(4.4, 7.9, .11) for z in np.arange(1.1, 2.62, .11)]); hR = lambda z: float(grubS(np.array([ZAW0[0] + (z - ZAW0[1]) * (ZAW1[0] - ZAW0[0]) / (ZAW1[1] - ZAW0[1]) - .004]), np.array([z]))[0])
_zz = np.linspace(.9, 2.62, 30); _hh = np.array([max(hR(min(max(z, 1.12), 2.52)), .008) for z in _zz]); SK_ = 1
DR = Polygon([tuple(ZAW1 + (.010, 0)), px(627, 68.3), px(630.5, 69.5), px(630, 72), px(626.5, 74.5), px(594.5, 163), px(596, 181), px(593.5, 185.5), px(588, 187.5), px(556, 177.5), tuple(ZAW0 + (.012, 0))]).buffer(0); TE = LineString([px(630.5, 69.5), px(626.5, 74.5), px(594.5, 163), px(596, 181), px(593.5, 185.5), px(588, 187.5)]); GORA = LineString([tuple(ZAW1), px(630.5, 69.5)])
def grubR(s, z): sz = ZAW0[0] + (z - ZAW0[1]) * (ZAW1[0] - ZAW0[0]) / (ZAW1[1] - ZAW0[1]); d = shapely.distance(shapely.points(s, z), TE); g = shapely.distance(shapely.points(s, z), GORA); return np.interp(z, _zz, _hh) * np.clip(d / (d + np.maximum(s - sz, 0) + 1e-6), 0, 1) * np.sqrt(np.clip(1 - (1 - np.clip(g / .03, 0, 1)) ** 2, .02, 1)) + .0012
for st in (-1, 1):
    tafla('kadlub', DS, grubS, PS, ps, st, dod=[czubS.parallel_offset(d, 'right') for d in (.008, .03, .08, .16)]); tafla('ster', DR, grubR, PS, ps, st, dod=[GORA.parallel_offset(.012, 'right')])
    nn = lambda Q: [(st, 0, 0)] * len(Q); w3 = lambda Q, h: [(st * float(h(np.array([s]), np.array([z]))[0]), S0 - s, z) for s, z in Q]; od = lambda a, b, n=14: [tuple(np.array(a) + (np.array(b) - np.array(a)) * t) for t in np.linspace(0, 1, n)]
    for Q in (od(px(500, 159), px(500, 140)), od(px(566.5, 78.5), px(592, 81)), od(px(501, 160), px(551, 172))): rysa('kadlub', w3(Q, grubS), nn(Q), .0035); nity('kadlub', w3([(s, z + .016) for s, z in Q], grubS), nn(Q), .06)
    for k in range(4): a, b = ZAW0 + (ZAW1 - ZAW0) * (.18 + .2 * k), None; Q = od(a - (.02, 0), a - (.62 - .05 * k, .02)); nity('kadlub', w3(Q, grubS), nn(Q), .06)
    Q = od(ZAW0 - (.33, -.05), ZAW1 - (.23, .06), 24); nity('kadlub', w3(Q, grubS), nn(Q), .055); Q = od(px(597, 79), px(624.5, 81)); rysa('ster', w3(Q, grubR), nn(Q), .0035)
    for t in np.linspace(.06, .84, 12): a = ZAW0 + (ZAW1 - ZAW0) * t; sT = np.interp(a[1], (px(0, 163)[1], px(0, 74.5)[1]), (px(594.5, 0)[0], px(626.5, 0)[0])); Q = od(a + (.045, 0), (sT - .035, a[1]), 6); rysa('ster', w3(Q, grubR), nn(Q), .016, 'karb')
rh = [ZAW0 + (ZAW1 - ZAW0) * t + (.010, 0) for t in np.linspace(0, .985, 14)]; pasy('ster', 'lakier', [[(-float(grubR(np.array([p[0]]), np.array([p[1]]))[0]), S0 - p[0], p[1]), (0, S0 - p[0] + .008, p[1]), (float(grubR(np.array([p[0]]), np.array([p[1]]))[0]), S0 - p[0], p[1])] for p in rh], BIEL, zam=False); WSZ[-1]['obie'] = 1
PIV['ster'] = Pt(0, *ZAW0); OSIE['ster'] = tuple(norm((0, -(ZAW1 - ZAW0)[0], (ZAW1 - ZAW0)[1])))
# światła: beacon na szczycie, białe na sterze; anteny VOR i odprowadzacze ładunków
sb, zb_ = px(588.5, 63.8); cyl('kadlub', 'plastik', CZARN, Pt(0, sb, zb_ - .02), Pt(0, sb, zb_ + .010), .036, .003, 18); toczone('kadlub', 'swieci', (1, .015, .01), Pt(0, sb, zb_ + .010), (0, 0, 1), [(0, .030), (.045, .029), (.066, .022), (.077, .010), (.080, 0)], 18); WSZ[-1]['kan'] = 1; SBE = Pt(0, sb, zb_ + .05)
STY = Pt(0, *px(595.8, 160.5)); toczone('ster', 'swieci', (1, 1, 1), np.array(STY), (0, -1, 0), [(-.006, .015), (.014, .015), (.026, .008), (.030, 0)], 12); WSZ[-1]['kan'] = 4; cube('ster', 'lakier', BIEL, np.array(STY) + (0, .022, 0), (.034, .05, .036), .010)
for st in (-1, 1): p = Pt(st * .02, *px(592, 72)); cyl('kadlub', 'alu', (.55, .55, .55), np.array(p) + (st * .012, 0, 0), np.array(p) + (st * .40, -.34, .004), .0042, 0, 6, .0028); cube('kadlub', 'lakier', BIEL, np.array(p) + (st * .008, 0, 0), (.03, .075, .022), .008)
for q in ((627, 80), (607, 126)): p = np.array(Pt(0, *px(*q))); path('ster', 'plastik', CZARN, [tuple(p), tuple(p + (0, -.10, -.012))], .0016, 2)
# statecznik poziomy i ster wysokości z rogami i klapką trymera
HZ, XH, FH = 1.055, 1.50, .665
def poz(x, c): x, c = np.broadcast_arrays(np.asarray(x, float), np.asarray(c, float)); f = c * c; k = np.clip((x - 1.62) / .11, 0, 1); k = np.sqrt(np.maximum(1 - k ** 2.2, .003)); le = 6.545 + .135 * x + (1 - k) * .16; te = 7.735 - .055 * x - (1 - k) * .04; _, yt = profil(f, .095, 0); return np.stack([x, le + f * (te - le), HZ + np.sign(c) * yt * (te - le) * k], -1)
def pozN(x, c): return normP(poz, x, c, .01, .01)
def pow_(node, st, X, C_): x, c = np.meshgrid(X, C_, indexing='ij'); a, b = x.shape; i = np.arange(a * b).reshape(a, b); q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4); siatka(node, 'lakier', naSwiat(poz(x.ravel(), c.ravel()), st), np.concatenate([q[:, :3], q[:, [0, 2, 3]]]), BIEL, pozN(x.ravel(), c.ravel()) * (st, -1, 1))
cH = math.sqrt(FH); CC = np.concatenate([-np.array([1, .86, .70, .54, .40, .28, .18, .10, .04]) * cH, [0], np.array([.04, .10, .18, .28, .40, .54, .70, .86, 1]) * cH])
for st in (-1, 1):
    pow_('kadlub', st, np.linspace(.02, XH, 7), CC); X = np.linspace(.05, XH, 5); pasy('kadlub', 'lakier', [naSwiat(poz(X, cH), st), naSwiat(poz(X, -cH), st)], (.18, .18, .18), zam=False); WSZ[-1]['obie'] = 1; q = naSwiat(poz(np.full(19, XH), CC), st); pasy('kadlub', 'lakier', [q[:10], q[:8:-1]], BIEL, zam=False); WSZ[-1]['obie'] = 1
    xr = 1.62 + .11 * np.array([0, .35, .6, .8, .92, 1]); pow_('wysokosc', st, np.concatenate([[XH + .006], xr]), np.concatenate([-np.sqrt([1, .9, .8]), CC, np.sqrt([.8, .9, 1])])); q = naSwiat(poz(np.full(19, XH + .006), CC), st); pasy('wysokosc', 'lakier', [q[:10], q[:8:-1]], BIEL, zam=False); WSZ[-1]['obie'] = 1
    a, b, n = .10, XH + .006, 14; xk = [(a, 0)]; d = (b - a - .05) / n
    for i in range(n): m = a + .025 + d * (i + .5); xk += [(m - .018, 0), (m - .006, 1), (m + .006, 1), (m + .018, 0)]
    xk += [(b, 0)]; R = []
    for x, g in xk:
        f = FH + (1 - FH) * np.array([.02, .05, .12, .80, .94, 1]); up, lo = poz(np.full(6, x), np.sqrt(f)), poz(np.full(6, x), -np.sqrt(f)); k = .0032 * g * np.array([0, 0, 1, 1, 0, 0]); up[:, 2] += k; lo[:, 2] -= k; no = (up[0] + lo[0]) / 2 - (0, .010, 0); up[0, 2] -= .004; lo[0, 2] += .004; R.append(naSwiat(np.concatenate([[no], up, lo[::-1]]), st))
    pasy('wysokosc', 'lakier', R, BIEL, konce=True)
    for sgn in (1, -1): Q = [(x, sgn * .53) for x in np.linspace(.2, XH, 14)]; nity('kadlub', naSwiat(poz(*np.array(Q).T), st), pozN(*np.array(Q).T) * (st, -1, 1), .05)
    if st > 0: Q = np.array([(x, .94) for x in np.linspace(.30, 1.05, 10)]); rysa('wysokosc', naSwiat(poz(*Q.T), st) + (0, 0, .001), pozN(*Q.T) * (st, -1, 1), .006)
cyl('wysokosc', 'alu', SZARY, tuple(naSwiat(poz(.12, 0), -1) * (1, 0, 1) + np.array((0, S0 - 7.345, 0))), tuple(naSwiat(poz(.12, 0), 1) * (1, 0, 1) + np.array((0, S0 - 7.345, 0))), .016, 0, 10); PIV['wysokosc'] = Pt(0, 7.345, HZ); OSIE['wysokosc'] = (1, 0, 0)
# ================= podwozie =================
XKO, RKO, SKO = 1.265, .213, 2.80; RPR, SPR = .172, 1.085
def kolo(node, c, R, w, rf, hamulec=0):
    """koło: opona z rowkami, felga, śruby; hamulec: strona tarczy"""
    a = np.array([(-.5, .60), (-.62, .68), (-.86, .78), (-.98, .875), (-.90, .950), (-.72, .985), (-.46, .998), (-.44, .980), (-.40, .980), (-.38, 1.), (-.03, 1.), (-.01, .982), (.01, .982), (.03, 1.)]); a = np.concatenate([a, [(-x, r) for x, r in a[::-1] if x < -.03]]); toczone(node, 'guma', GUMA, c, (1, 0, 0), [(x * w / 2, r * R) for x, r in a], 28)
    for s in (-1, 1):
        toczone(node, 'lakier', (.60, .60, .59), c, (s, 0, 0), [(w * .30, rf * 1.10), (w * .33, rf * 1.12), (w * .335, rf * 1.02), (w * .22, rf * .92), (w * .20, rf * .60), (w * .26, rf * .46), (w * .30, rf * .34), (w * .30, .02)], 30); toczone(node, 'metal', STAL, c, (s, 0, 0), [(w * .29, rf * .30), (w * .42, rf * .27), (w * .44, rf * .20), (w * .44, 0)], 18)
        for k in range(6): t = k * math.pi / 3; q = np.array(c) + (s * w * .20, math.cos(t) * rf * .74, math.sin(t) * rf * .74); cyl(node, 'metal', STAL, q, q + (s * .010, 0, 0), .007, 0, 6)
    if hamulec: toczone(node, 'metal', (.34, .33, .33), np.array(c) + (hamulec * w * .5, 0, 0), (hamulec, 0, 0), [(0, rf * .5), (0, rf * 1.15), (.009, rf * 1.15), (.009, rf * .5)], 30)
    PIV[node] = tuple(c); OSIE[node] = (1, 0, 0)
for st in (-1, 1):
    L = 'L' if st < 0 else 'P'; c = np.array(Pt(st * XKO, SKO, RKO)); kolo('kolo' + L, c, RKO, .150, .082, -st); A_ = np.array(Pt(st * .40, 2.86, .575)); B_ = c + (-st * .115, 0, .028)
    oplyw('kadlub', 'lakier', BIEL, A_, B_, [(0, .36, .16), (.10, .31, .13), (.16, .22, .090), (.22, .165, .062), (.30, .145, .048), (.70, .118, .040), (.92, .10, .038), (1, .085, .036)]); cyl('kadlub', 'metal', STAL, B_ - (st * .02, 0, .02), c, .019, .002, 14); cyl('kadlub', 'alu', SZARY, B_ - (st * .015, 0, .03), B_ + (st * .012, 0, -.03), .048, .006, 18)
    cube('kadlub', 'alu', (.20, .20, .21), c + (-st * .092, -.075, .02), (.05, .055, .085), .008); d_ = (B_ - A_); path('kadlub', 'guma', CZARN, [tuple(A_ + d_ * t + (0, -.055 + .02 * (1 - t), .022)) for t in (.25, .5, .75, .95)] + [tuple(c + (-st * .095, -.08, .05))], .0045, 5)
    p = A_ + d_ * .50; cube('kadlub', 'plastik', (.03, .03, .032), p + (st * .015, -.085, .022), (.075, .085, .008), .003, (0, st * .30, 0)); cube('kadlub', 'alu', SZARY, p + (0, -.055, .010), (.03, .06, .012), .003)
c = np.array(Pt(0, SPR, RPR)); kolo('koloN', c, RPR, .128, .066); N_ = 'golen'; g0 = np.array(Pt(0, SPR + .105, .57)); g1 = np.array(Pt(0, SPR + .025, .355)); PIV[N_] = tuple(g0); OSIE[N_] = tuple(norm(g0 - g1))
cyl(N_, 'lakier', BIEL, g0 + (g0 - g1) * .1, g0 + (g1 - g0) * .55, .034, .003, 20); cyl(N_, 'metal', (.82, .82, .84), g0 + (g1 - g0) * .5, g1, .023, .001, 18); cyl(N_, 'lakier', BIEL, g1 + (0, 0, .012), g1 - (0, 0, .03), .036, .005, 20); cube(N_, 'lakier', BIEL, g1 - (0, .0, .008), (.19, .055, .035), .012)
for s in (-1, 1): oplyw(N_, 'lakier', BIEL, g1 + (s * .086, 0, 0), c + (s * .086, 0, -.012), [(0, .055, .022), (.8, .044, .018), (1, .05, .02)]); cyl(N_, 'metal', STAL, c + (s * .06, 0, 0), c + (s * .106, 0, 0), .012, .002, 12)
m = g0 + (g1 - g0) * .5; k_ = m + (0, -.115, -.035)      # nożyce i tłumik
for s in (-1, 1): path(N_, 'lakier', (.62, .62, .61), [tuple(g0 + (g1 - g0) * .30 + (s * .022, -.02, 0)), tuple(k_ + (s * .008, 0, 0))], .008, 3); path(N_, 'lakier', (.62, .62, .61), [tuple(g1 + (s * .022, -.02, .0)), tuple(k_ + (s * .008, 0, 0))], .008, 3)
cyl(N_, 'metal', STAL, k_ - (.02, 0, 0), k_ + (.02, 0, 0), .008, 0, 8); cyl(N_, 'alu', (.12, .12, .13), g0 + (g1 - g0) * .24 + (.02, -.045, 0), g0 + (g1 - g0) * .24 + (.16, -.045, .01), .013, .002, 10); torus(N_, 'alu', SZARY, tuple(g0 + (g1 - g0) * .24), .036, .007, 'Z', 18, 6)
# wydech, odpowietrzniki silnika
r0, r1 = np.array(Pt(.135, .88, .66)), np.array(Pt(.150, .845, .515)); toczone('kadlub', 'metal', (.10, .085, .075), r0, r1 - r0, [(0, .024), (.150, .0245), (.150, .0215), (.05, .020), (.05, 0)], 20); path('kadlub', 'alu', SZARY, [Pt(-.06, 1.20, .56), Pt(-.06, 1.25, .485)], .008, 3); path('kadlub', 'alu', SZARY, [Pt(-.12, 1.36, .56), Pt(-.12, 1.40, .49)], .005, 3)
# ================= śmigło =================
CS = np.array(Pt(0, 0, 1.262)); SB, KAT = .408, math.radians(18); PIV['smiglo'] = tuple(CS - (0, SB - .06, 0)); OSIE['smiglo'] = (0, 1, 0)
toczone('smiglo', 'lakier', BIEL, CS, (0, -1, 0), [(.0, .0), (.004, .010), (.02, .024), (.06, .046), (.12, .071), (.19, .094), (.26, .112), (.32, .124), (.365, .131), (SB, .134)], 40); toczone('smiglo', 'metal', STAL, CS, (0, -1, 0), [(SB, .134), (SB + .003, .137), (SB + .009, .137), (SB + .010, .05)], 40)
for sg_ in (1, -1):
    R = []; col = []
    for r in (.055, .10, .15, .20, .28, .38, .50, .62, .74, .83, .831, .89, .93, .955, .965):
        q = r / .965; ch = np.interp(r, (.05, .10, .16, .28, .45, .65, .85, .93, .955, .965), (.075, .085, .115, .148, .152, .138, .112, .092, .062, .025)); gr = np.interp(r, (.05, .12, .2, .4, .7, .965), (.066, .050, .030, .018, .011, .005)); be = math.atan(.215 / max(r, .12)) ; er = np.array((math.sin(KAT), 0, math.cos(KAT))) * sg_; et = np.array((math.cos(KAT), 0, -math.sin(KAT))) * sg_; ax = np.array((0, 1., 0)); u = et * math.cos(be) + ax * math.sin(be) * 1; n = ax * math.cos(be) - et * math.sin(be); u = -u
        R.append([CS - (0, SB - .06, 0) + er * r + u * ch * (.5 * math.cos(a) + .04 * math.cos(2 * a)) + n * gr * (.5 * math.sin(a) + (.25 if math.sin(a) > 0 else 0) * math.sin(a)) for a in np.arange(16) * math.pi / 8]); col.append((.62, .62, .60) if r > .8305 else CZARN)
    pasy('smiglo', 'alu', R, col, konce=True)
MIEJSCA = dict(beacon=SBE, ogon=STY, konL=tuple(naSwiat(skrz(5.40, .10), -1)), konP=tuple(naSwiat(skrz(5.40, .10), 1)), lad=tuple(np.mean(SWL, 0)))
# ================= atlas przyrządów: tarcze bez wskazówek (te rysuje shader), radia, opisy =================
from PIL import Image, ImageDraw, ImageFont, ImageFilter
AT = Image.new('RGBA', (2048, 1024), (9, 9, 10, 40)); SS = 4; FNT = '/usr/share/fonts/truetype/'; _fc = {}
def fnt(h, k=0): return _fc.setdefault((int(h * SS), k), ImageFont.truetype(FNT + ('liberation/LiberationSans-Bold.ttf', 'dejavu/DejaVuSansMono-Bold.ttf', 'liberation/LiberationSans-Bold.ttf')[k], int(h * SS)))
BI, BU, ZI, ZO, CE, NI, PO = (236, 234, 224), (150, 150, 146), (40, 190, 70), (240, 200, 40), (230, 40, 30), (70, 150, 230), (255, 120, 24)
class Pole:
    """prostokąt atlasu rysowany w czterokrotnym powiększeniu; współrzędne w pikselach atlasu, kąty od góry zgodnie z zegarem"""
    def __init__(s, x, y, w, h, tlo=(12, 12, 13), em=40): s.q = (x, y, w, h); s.i = Image.new('RGB', (w * SS, h * SS), tlo); s.a = Image.new('L', (w * SS, h * SS), em); s.d, s.e = ImageDraw.Draw(s.i), ImageDraw.Draw(s.a); s.c = (w / 2, h / 2); s.R = h / 2
    def p(s, a, r, c=None): c = c or s.c; a = math.radians(a); return ((c[0] + math.sin(a) * r * s.R) * SS, (c[1] - math.cos(a) * r * s.R) * SS)
    def kr(s, a, r0, r1, w=1.6, k=BI, c=None): s.d.line([s.p(a, r0, c), s.p(a, r1, c)], fill=k, width=int(w * SS))
    def tx(s, x, y, t, h, k=BI, f=0, em=None, kot='mm'): s.d.text((x * SS, y * SS), t, fill=k, font=fnt(h, f), anchor=kot); em is not None and s.e.text((x * SS, y * SS), t, fill=em, font=fnt(h, f), anchor=kot)
    def ta(s, a, r, t, h, k=BI, c=None): p = s.p(a, r, c); s.tx(p[0] / SS, p[1] / SS, t, h, k)
    def luk(s, a, b, r, w, k, c=None): c = c or s.c; q = r * s.R; s.d.arc([(c[0] - q) * SS, (c[1] - q) * SS, (c[0] + q) * SS, (c[1] + q) * SS], a - 90, b - 90, fill=k, width=int(w * SS))
    def pr(s, x0, y0, x1, y1, k, o=None, r=2, em=None, w=1): s.d.rounded_rectangle([x0 * SS, y0 * SS, x1 * SS, y1 * SS], r * SS, fill=k, outline=o, width=int(w * SS)); em is not None and s.e.rounded_rectangle([x0 * SS, y0 * SS, x1 * SS, y1 * SS], r * SS, fill=em)
    def ko(s, x, y, r, k, o=None, w=1): s.d.ellipse([(x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS], fill=k, outline=o, width=int(w * SS))
    def rot(s, a, r, t, h, k=BI): im = Image.new('L', (60 * SS, 60 * SS), 0); ImageDraw.Draw(im).text((30 * SS, 30 * SS), t, fill=255, font=fnt(h), anchor='mm'); im = im.rotate(-a, Image.BICUBIC); p = s.p(a, r); s.i.paste(k, (int(p[0] - 30 * SS), int(p[1] - 30 * SS)), im)
    def zapisz(s): x, y, w, h = s.q; i = s.i.resize((w, h), Image.LANCZOS); i.putalpha(s.a.resize((w, h), Image.LANCZOS)); AT.paste(i, (x, y))
KOM = {}
def zeg(n, **k): i = len([1 for q in KOM.values() if q[1] < 480]); q = Pole(i % 8 * 240, i // 8 * 240, 240, 240, **k); KOM[n] = q.q; return q
def pole(n, x, y, w, h, **k): q = Pole(x, y, w, h, **k); KOM[n] = q.q; return q
AV = lambda v: float(np.interp(v, (0, 40, 60, 80, 100, 120, 140, 160, 180, 200), (0, 32, 74, 122, 167, 207, 242, 272, 298, 322)))
q = zeg('asi'); q.luk(AV(40), AV(85), .74, 5, BI); q.luk(AV(48), AV(129), .83, 6, ZI); q.luk(AV(129), AV(163), .83, 6, ZO); [q.kr(AV(v), .70 if v % 20 == 0 else .77, .92, 2.4 if v % 20 == 0 else 1.5) for v in range(40, 201, 5 if 0 else 10)]; [q.kr(AV(v), .84, .92, 1.1) for v in range(45, 200, 10)]; [q.ta(AV(v), .54, str(v), 25) for v in range(40, 201, 20)]; q.kr(AV(163), .66, .95, 4, CE); q.tx(120, 82, 'AIRSPEED', 13); q.tx(120, 158, 'KNOTS', 14); q.zapisz()
q = zeg('ai', em=60)      # karta horyzontu; środek nieruchomy dorysowuje nakładka
q.d.rectangle([0, 0, 960, 480], fill=(38, 112, 196)); q.d.rectangle([0, 480, 960, 960], fill=(98, 58, 26)); q.d.line([(0, 480), (960, 480)], fill=BI, width=11)
for k in (5, 10, 15, 20): w = 34 if k % 10 == 0 else 17; [(q.d.line([((120 - w) * SS, (120 + s * k * 3.4) * SS), ((120 + w) * SS, (120 + s * k * 3.4) * SS)], fill=BI, width=7), k % 10 == 0 and [q.tx(120 + t * (w + 11), 120 + s * k * 3.4, str(k), 13) for t in (-1, 1)]) for s in (-1, 1)]
[q.d.line([(480 + t * 30, 480 + 20), (480 + t * 480, 480 + 330)], fill=(150, 100, 60), width=4) for t in (-1, -.55, .55, 1)]; q.zapisz()
q = zeg('alt'); [q.kr(k * 7.2, .80 if k % 5 == 0 else .86, .94, 2.8 if k % 5 == 0 else 1.5) for k in range(50)]; [q.ta(k * 36, .64, str(k), 31) for k in range(10)]; q.tx(120, 78, 'ALT', 14); q.tx(120, 94, '100 FEET', 10); q.pr(158, 109, 198, 131, (4, 4, 4), BU, 1); q.tx(178, 120, '29.92', 15); q.pr(70, 146, 96, 158, (150, 150, 146), None, 1); [q.d.line([((68 + k * 6) * SS, 160 * SS), ((74 + k * 6) * SS, 144 * SS)], fill=(10, 10, 10), width=9) for k in range(6)]; q.zapisz()
q = zeg('tc'); [q.kr(a, .74, .93, 6) for a in (90, 270)]; [q.kr(a, .74, .93, 6) for a in (110, 250)]; q.tx(28, 186, 'L', 22); q.tx(212, 186, 'R', 22); q.tx(120, 208, '2 MIN.', 16); q.tx(120, 50, 'D.C.', 13); q.tx(120, 65, 'ELEC.', 13); q.tx(120, 226, 'TURN COORDINATOR', 9); q.d.rounded_rectangle([62 * SS, 156 * SS, 178 * SS, 184 * SS], 14 * SS, fill=(196, 200, 176)); [q.d.line([(x * SS, 156 * SS), (x * SS, 184 * SS)], fill=(10, 10, 10), width=8) for x in (106, 134)]; q.tx(120, 142, 'NO PITCH INFORMATION', 8); q.zapisz()
q = zeg('dg'); [q.kr(k * 5, .78 if k % 2 == 0 else .84, .92, 2.4 if k % 2 == 0 else 1.6) for k in range(72)]; [q.rot(k * 30, .62, ('N', '3', '6', 'E', '12', '15', 'S', '21', '24', 'W', '30', '33')[k], 30) for k in range(12)]; q.zapisz()
AW = lambda v: 270 + math.copysign(float(np.interp(abs(v), (0, 5, 10, 15, 20), (0, 38, 82, 126, 172))), v)
q = zeg('vsi'); [q.kr(AW(v), .74 if v % 5 == 0 else .82, .92, 2.8 if v % 5 == 0 else 1.5) for v in range(-20, 21)]; [q.ta(AW(v), .57, str(abs(v)), 26) for v in (-15, -10, -5, 0, 5, 10, 15)]; q.ta(90, .56, '20', 26); q.tx(150, 96, 'VERTICAL SPEED', 11); q.tx(150, 146, '100 FT PER MIN', 11); q.tx(76, 74, 'UP', 12); q.tx(76, 170, 'DN', 12); q.zapisz()
for n, k in (('vor1', 6), ('vor2', 24)):
    q = zeg(n); [q.kr(a * 5 - k * 10, .82 if a % 2 == 0 else .87, .95, 1.8) for a in range(72)]; [q.rot(a * 30 - k * 10, .70, ('N', '3', '6', 'E', '12', '15', 'S', '21', '24', 'W', '30', '33')[a], 20) for a in range(12)]; q.ko(120, 120, 68, (20, 20, 22), BU, .8); [q.ko(120 + s * x, 120, 2.2, BI) for s in (-1, 1) for x in (12, 24, 36, 48, 60)]; [q.ko(120, 120 + s * x, 2.2, BI) for s in (-1, 1) for x in (12, 24, 36, 48)]; q.ko(120, 120, 5, None, BI, 1.6); q.d.polygon([(480, 40), (456, 4), (504, 4)], fill=ZO); q.d.polygon([(148 * SS, 92 * SS), (160 * SS, 92 * SS), (154 * SS, 80 * SS)], fill=BI); q.tx(154, 101, 'TO', 10); q.tx(120, 228, 'NAV ' + n[-1], 10); q.zapisz()
AT_ = lambda v: -125 + v / 35 * 250
q = zeg('rpm'); q.luk(AT_(21), AT_(27), .84, 9, ZI); [q.kr(AT_(v), .74 if v % 5 == 0 else .82, .93, 3 if v % 5 == 0 else 1.6) for v in range(36)]; [q.ta(AT_(v), .57, str(v), 27) for v in range(0, 36, 5)]; q.kr(AT_(27), .70, .96, 5, CE); q.tx(120, 92, 'RPM', 17); q.tx(120, 106, 'x100', 12); q.pr(82, 164, 158, 186, (4, 4, 4), BU, 1); q.tx(120, 175, '3 8 1 7 2', 17, f=1); q.tx(120, 200, 'HOURS', 11); q.zapisz()
q = zeg('zegar', em=30); q.pr(34, 40, 206, 116, (92, 104, 84), (30, 30, 30), 4, 150); q.tx(120, 78, '4°C', 50, (12, 16, 12)); q.pr(34, 126, 206, 202, (92, 104, 84), (30, 30, 30), 4, 150); q.tx(120, 164, '21:47', 52, (12, 16, 12)); q.tx(120, 26, 'O.A.T.', 13); q.tx(120, 215, 'LT', 12); q.zapisz()
def dwa(n, L, P_, t, gl=(-35, 35), gp=(-35, 35), rl=None, rp=None):
    """zegar podwójny: lewa wskazówka patrzy w lewo, prawa w prawo; kąt od poziomu, w górę dodatni"""
    q = zeg(n)
    for s, S_, g, r, cx in ((-1, L, gl, rl, 108), (1, P_, gp, rp, 132)):
        c = (cx, 120); f = lambda a: 90 - a if s > 0 else 270 + a
        a, b = sorted((f(g[0]), f(g[1]))); q.luk(a, b, .80, 7, ZI, c); [q.kr(f(a), .72, .86, 2, BI, c) for a in np.linspace(-48, 48, 9)]; [q.ta(f(a), .56, v, 19, BI, c) for a, v in S_]; r is not None and q.kr(f(r), .66, .9, 5, CE, c)
    q.d.line([(480, 150), (480, 700)], fill=BU, width=3); q.tx(120, 212, t[2], 13); q.tx(70, 200, t[0], 12); q.tx(170, 200, t[1], 12); q.tx(120, 30, t[3], 13); q.zapisz()
dwa('paliwo', ((-48, '0'), (-22, '10'), (4, '20'), (48, 'F')), ((-48, '0'), (-22, '10'), (4, '20'), (48, 'F')), ('LEFT', 'RIGHT', 'GAL', 'FUEL QTY'), (-46, 48), (-46, 48), -48, -48); dwa('egt', ((-48, '12'), (0, '14'), (48, '16')), ((-48, '0'), (0, '10'), (48, '20')), ('EGT', 'GPH', '', 'EGT  FUEL FLOW'), (-20, 30), (-48, 12))
dwa('olej', ((-48, '75'), (0, '160'), (48, '245')), ((-48, '0'), (0, '60'), (48, '115')), ('°F', 'PSI', 'OIL', 'TEMP  PRESS'), (-35, 48), (-8, 24), 48, 48); dwa('amp', ((-48, '3'), (0, '5'), (48, '7')), ((-48, '-60'), (0, '0'), (48, '60')), ('IN HG', 'AMP', '', 'VAC  AMMETER'), (-10, 14), (-2, 2))
# nakładki: w kanale alfa zapisane jest krycie
q = zeg('nak_ai', em=0); q.luk(-62, 62, .90, 22, (24, 24, 26)); q.e.arc([12 * SS, 12 * SS, 228 * SS, 228 * SS], 0, 360, fill=255, width=22 * SS); q.d.arc([12 * SS, 12 * SS, 228 * SS, 228 * SS], 0, 360, fill=(20, 20, 22), width=22 * SS); [q.kr(a, .74, .90 if a % 30 else .95, 2.6) for a in (-60, -30, -20, -10, 0, 10, 20, 30, 60)]
for s in (-1, 1): P9 = [(120 + s * 66, 117), (120 + s * 22, 117), (120 + s * 12, 128), (120 + s * 12, 134), (120 + s * 25, 123), (120 + s * 66, 123)]; q.d.polygon([(x * SS, y * SS) for x, y in P9], fill=PO); q.e.polygon([(x * SS, y * SS) for x, y in P9], fill=255)
q.ko(120, 120, 3.4, PO); q.e.ellipse([116.6 * SS, 116.6 * SS, 123.4 * SS, 123.4 * SS], fill=255); P9 = [(120, 36), (113, 49), (127, 49)]; q.d.polygon([(x * SS, y * SS) for x, y in P9], fill=PO); q.e.polygon([(x * SS, y * SS) for x, y in P9], fill=255); q.zapisz()
q = zeg('nak_sam', tlo=BI, em=0)      # sylwetki: u góry samolot busoli, u dołu samolot zakrętomierza
for d in (q.e,): d.rounded_rectangle([116 * SS, 22 * SS, 124 * SS, 106 * SS], 16, fill=255); d.polygon([(x * SS, y * SS) for x, y in ((120, 50), (76, 74), (76, 82), (120, 70), (164, 82), (164, 74))], fill=255); d.polygon([(x * SS, y * SS) for x, y in ((120, 92), (102, 102), (102, 108), (120, 102), (138, 108), (138, 102))], fill=255); d.rounded_rectangle([34 * SS, 177 * SS, 206 * SS, 183 * SS], 12, fill=255); d.ellipse([110 * SS, 170 * SS, 130 * SS, 190 * SS], fill=255); d.rectangle([117 * SS, 158 * SS, 123 * SS, 172 * SS], fill=255); d.rectangle([104 * SS, 162 * SS, 136 * SS, 166 * SS], fill=255)
q.zapisz()
# stos radiowy
RA = (17, 17, 18)
def guz(q, x, y, w, h, t, k=BI): q.pr(x, y, x + w, y + h, (32, 32, 34), (60, 60, 62), 2); q.tx(x + w / 2, y + h / 2, t, 11, k)
def gal(q, x, y, r=15): q.ko(x, y, r, (26, 26, 28), (70, 70, 72), 1.5); q.ko(x, y, r * .55, (40, 40, 42), (90, 90, 92), 1); q.kr(0, 0, .1, 2, BI, (x, y - r * .2))
q = pole('kma', 0, 480, 512, 104, tlo=RA); gal(q, 34, 52, 20); gal(q, 478, 52, 20); [guz(q, 76 + (k % 6) * 60, 18 + 40 * (k // 6), 52, 28, t, (90, 230, 110) if k in (0, 6) else BI) for k, t in enumerate(('COM1', 'COM2', 'COM3', 'NAV1', 'NAV2', 'ADF', 'MIC1', 'MIC2', 'TEL', 'DME', 'MKR', 'SPKR'))]; [q.pr(442, 12 + k * 28, 458, 32 + k * 28, c, None, 3, 40) for k, c in enumerate(((30, 60, 150), (150, 100, 20), (150, 150, 150)))]; q.zapisz()
q = pole('gps', 0, 584, 512, 164, tlo=RA); q.pr(70, 12, 398, 132, (6, 14, 40), (70, 70, 72), 4, 255); X0, Y0 = 170, 72; q.d.line([(X0 + 60) * SS, 128 * SS, (X0 + 74) * SS, 80 * SS, (X0 + 150) * SS, 20 * SS], fill=(230, 60, 220), width=9); W9 = [(140, 118), (180, 104), (206, 88), (240, 84), (262, 62), (300, 50), (330, 30), (396, 22)]; q.d.line([(x * SS, y * SS) for x, y in W9], fill=(60, 130, 255), width=16); [(q.ko(x, y, 3.5, None, (90, 240, 240), 1.4), q.tx(x + 8, y - 8, t, 12, (240, 240, 240), kot='lm')) for x, y, t in ((244, 80, 'EPMO'), (322, 100, 'EPBC'), (300, 38, 'SEROCK'))]; q.d.polygon([(v[0] * SS, v[1] * SS) for v in ((238, 92), (231, 110), (238, 106), (245, 110))], fill=(255, 255, 255)); [q.tx(76, 24 + 22 * k, t, 14, c, 1, None, 'lm') for k, (t, c) in enumerate((('DIS 12.4', (90, 240, 110)), ('GS  0kt', (90, 240, 110)), ('BRG 014°', (240, 240, 90)), ('ETE --:-', (240, 240, 90)), ('ENR-LEG', (120, 220, 240))))]; q.tx(104, 145, 'KLN 94', 12); [guz(q, 150 + k * 48, 137, 42, 20, t) for k, t in enumerate(('MSG', 'OBS', 'ALT', 'NRST', 'D→'))]; [guz(q, 10, 16 + k * 28, 48, 22, t) for k, t in enumerate(('PROC', 'MENU', 'CLR', 'ENT'))]; gal(q, 456, 100, 34); q.ko(456, 26, 10, (60, 20, 20), BU); q.zapisz()
def kx(n, x, y, a):
    q = pole(n, x, y, 512, 160, tlo=RA); q.pr(14, 14, 498, 82, (22, 6, 3), (60, 60, 62), 4, 120); [(q.tx(18 + 60 + 121 * k, 50, t, 29, PO, 1, 255)) for k, t in enumerate(a)]; [q.tx(78 + 121 * k, 24, t, 11, BI) for k, t in enumerate(('COMM', 'STBY', 'NAV', 'STBY'))]; [gal(q, x_, 124, 24) for x_ in (120, 418)]; [gal(q, x_, 124, 13) for x_ in (34, 306)]; guz(q, 176, 112, 40, 24, '<->'); guz(q, 334, 112, 40, 24, '<->'); q.tx(258, 124, 'KX 155A', 11, BU); q.zapisz()
kx('kx1', 0, 748, ('118.32', '121.50', '113.45', '110.30')); kx('kx2', 512, 752, ('130.55', '127.95', '114.90', '117.10'))
q = pole('kt', 512, 480, 512, 136, tlo=RA); q.pr(90, 14, 408, 66, (22, 6, 3), (60, 60, 62), 4, 120); q.tx(110, 40, 'FL003', 34, PO, 1, 255, 'lm'); q.tx(252, 40, 'ALT', 16, PO, 1, 255); q.tx(388, 40, '7000', 38, PO, 1, 255, 'rm'); gal(q, 456, 66, 28); [guz(q, 34 + k * 46, 86, 40, 30, t) for k, t in enumerate(('0', '1', '2', '3', '4', '5', '6', '7'))]; guz(q, 16, 26, 56, 30, 'IDENT'); q.tx(456, 116, 'OFF SBY ON ALT', 9); q.zapisz()
q = pole('kap', 512, 616, 512, 136, tlo=RA); q.pr(70, 12, 420, 76, (56, 66, 48), (60, 60, 62), 4, 190); q.tx(96, 34, 'ROL', 26, (12, 14, 10), 1, None, 'lm'); q.tx(186, 34, 'VS', 26, (12, 14, 10), 1, None, 'lm'); q.tx(404, 34, '2000', 28, (12, 14, 10), 1, None, 'rm'); q.tx(96, 62, 'ALT ARM', 15, (12, 14, 10), 1, None, 'lm'); [guz(q, 70 + k * 51, 92, 45, 28, t) for k, t in enumerate(('AP', 'HDG', 'NAV', 'APR', 'REV', 'ALT', 'DN'))]; guz(q, 434, 14, 34, 50, 'UP'); gal(q, 474, 100, 26); guz(q, 14, 40, 44, 40, 'BARO'); q.zapisz()
q = pole('ann', 1024, 480, 384, 64, tlo=(8, 8, 9)); [q.pr(6 + k * 75, 8, 76 + k * 75, 56, (14, 10, 8), (44, 44, 46), 2) for k in range(5)]; [q.tx(41 + k * 75, y, t, 13, c, 0, e) for k, y, t, c, e in ((0, 22, 'L LOW FUEL', (70, 50, 14), 30), (0, 42, 'R LOW FUEL', (70, 50, 14), 30), (1, 32, 'OIL PRESS', (255, 40, 24), 255), (2, 32, 'L VAC R', (255, 170, 30), 255), (3, 32, 'VOLTS', (255, 40, 24), 255), (4, 32, 'PITCH TRIM', (70, 18, 12), 30))]; q.zapisz()
q = pole('przel', 1024, 544, 640, 64); [q.tx(40 + k * 80, 18, t, 17) for k, t in enumerate(('FUEL', 'BCN', 'LAND', 'TAXI', 'NAV', 'STROBE', 'PITOT', 'AVN'))]; [q.tx(40 + k * 80, 40, t, 14, BU) for k, t in enumerate(('PUMP', 'LT', 'LT', 'LT', 'LT', 'LT', 'HEAT', 'BUS 1'))]; q.zapisz()
q = pole('bezp', 1024, 608, 640, 96); [q.tx(32 + (k % 10) * 64, 13 + 48 * (k // 10), t, 13) for k, t in enumerate('FUEL_BCN_LAND_TAXI_NAV_STROBE_PITOT_FLAP_INST_WARN_RADIO_RADIO_NAV1_NAV2_XPDR_GPS_AUTO_TURN_CAB LT_ALT'.split('_'))]; q.zapisz()
q = pole('klapy', 1024, 704, 96, 224); [(q.tx(34, 26 + 56 * k, t, 22), q.tx(70, 26 + 56 * k, v, 12, BU)) for k, (t, v) in enumerate((('UP', ''), ('10°', '110'), ('20°', '85'), ('FULL', '85')))]; q.zapisz()
q = pole('gazy', 1120, 704, 384, 64); [q.tx(x, 20, t, 17) for x, t in ((80, 'THROTTLE'), (210, 'MIXTURE'), (330, 'FLAPS'))]; [q.tx(x, 44, t, 12, BU) for x, t in ((80, 'PUSH OPEN'), (210, 'PUSH RICH'))]; q.zapisz()
q = pole('znak', 1120, 768, 256, 64, tlo=(20, 20, 22)); q.tx(128, 33, 'SP-TAM', 50, BI, 2); q.zapisz()
q = pole('busola', 1376, 768, 384, 64, tlo=(7, 7, 8), em=150); [q.d.line([((12 + k * 15) * SS, 64 * SS), ((12 + k * 15) * SS, (64 - (20 if k % 2 == 0 else 12)) * SS)], fill=BI, width=8) for k in range(25)]; [q.tx(12 + k * 90, 24, t, 34) for k, t in enumerate(('33', 'N', '3', '6', 'E'))]; q.zapisz()
q = pole('stac', 1664, 544, 128, 128); [q.ta(a, .82, t, 17) for a, t in ((-90, 'OFF'), (-45, 'R'), (0, 'L'), (45, 'BOTH'), (95, 'START'))]; q.zapisz()
q = pole('motog', 1184, 832, 256, 96, tlo=(16, 16, 17)); q.pr(20, 14, 236, 56, (4, 4, 4), BU, 3); q.tx(128, 36, '0 4 2 9 6', 34, BI, 1); q.tx(128, 76, 'HOBBS   HOURS', 16); q.zapisz()
q = pole('tabl', 1440, 832, 320, 128, tlo=(150, 150, 146)); [q.tx(160, 16 + 19 * k, t, 13, (14, 14, 15)) for k, t in enumerate(('OPERATIONAL LIMITS', 'NORMAL CATEGORY  MAX 1157 kg', 'VA 105 KIAS   VNO 129   VNE 163', 'SPINS PROHIBITED WITH FLAPS', 'FLIGHT INTO ICING PROHIBITED', 'DAY-NIGHT-VFR-IFR'))]; q.zapisz()
q = pole('zawor', 1792, 480, 192, 192, tlo=(120, 24, 18)); [q.ta(a, .76, t, 26) for a, t in ((-90, 'L'), (0, 'BOTH'), (90, 'R'))]; q.tx(96, 170, 'FUEL SELECTOR', 14); q.ko(96, 96, 46, (20, 20, 21), BI, 2); q.zapisz()
q = pole('trym', 1120, 832, 64, 128); [q.tx(32, 20 + 40 * k, t, 13) for k, t in enumerate(('NOSE DN', 'T/O', 'NOSE UP'))]; q.zapisz()
AT.save(A / 'cessna-kokpit.webp', quality=92, method=6, exact=True)
# ================= kokpit =================
WN[0] = 1; W = 'wnetrze'; PIV[W] = (0, 0, 0); SP_ = 1.84; TAB_C, CZA, SKO_, SKO2, PLA, WYK = (.170, .174, .186), (.055, .055, .058), (.225, .198, .165), (.205, .182, .155), (.26, .245, .22), (.10, .102, .108)
def ekran(node, n, x, s, z, w, h, nor=(0, -1, 0), obr_=0):
    X_, Y_, w_, h_ = KOM[n]; n_ = norm(nor); r = norm(np.cross(n_, (0, 0, 1)) if abs(n_[2]) < .95 else (1, 0, 0)) * -1; u = np.cross(n_, r); u = u * (1 if u[2] > 0 or abs(n_[2]) > .95 else -1); c = np.array(Pt(x, s, z)); a = math.radians(obr_); r, u = r * math.cos(a) + u * math.sin(a), u * math.cos(a) - r * math.sin(a)
    siatka(node, 'zegar', [c + r * i * w / 2 + u * j * h / 2 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2), (0, 2, 3)], np.array([((X_ + w_ * i) / 8 / 255, (Y_ + h_ * j) / 4 / 255, 0) for i, j in ((0, 1), (1, 1), (1, 0), (0, 0))]), [n_] * 4)
def wal(node, mat, col, x, s, z, r, h, bev=.002, n=18, r2=None): cyl(node, mat, col, Pt(x, s, z), Pt(x, s + h, z), r, bev, n, r2)      # walec wystający z tablicy w stronę załogi
luk_ = lambda x: 1.452 - .105 * np.abs(np.asarray(x) / .48) ** 3
X = np.linspace(-.482, .482, 25); pasy(W, 'plastik', [[Pt(x, SP_, .985) for x in X], [Pt(x, SP_, float(luk_(x)) - .008) for x in X]], TAB_C, zam=False)
WSZ[-1]['obie'] = 1; kx_ = lambda s, z: float(np.interp(z, TAB[int(np.searchsorted(sg, s)), :, 1], TAB[int(np.searchsorted(sg, s)), :, 0])) - .034
R = [[Pt(x, SP_ + .035, float(luk_(x)) - .030) for x in X], [Pt(x, SP_ + .046, float(luk_(x)) - .016) for x in X], [Pt(x, SP_ + .036, float(luk_(x)) + .001) for x in X]] + [[Pt(x / .482 * min(.482, kx_(s, float(luk_(.46)) + d)), s, float(luk_(x)) + d) for x in X] for s, d in ((1.80, .004), (1.72, .010), (1.64, .014), (1.56, .016))]; pasy(W, 'tkanina', R, CZA, zam=False); WSZ[-1]['obie'] = 1
# podpanel z przełącznikami, półka pod stosem, schowek
cube(W, 'plastik', WYK, Pt(-.155, SP_ + .008, 1.030), (.60, .028, .092), .008); cube(W, 'plastik', WYK, Pt(.315, SP_ + .006, 1.055), (.31, .022, .135), .008); cube(W, 'plastik', (.045, .046, .05), Pt(.325, SP_ + .018, 1.058), (.24, .006, .105), .004); cyl(W, 'metal', STAL, Pt(.325, SP_ + .018, 1.098), Pt(.325, SP_ + .028, 1.098), .009, .002, 14)
cube(W, 'plastik', (.022, .022, .024), Pt(.095, SP_ + .004, 1.270), (.176, .018, .296), .004)
def zegar(n, x, z, R=.0405):
    ekran(W, n, x, SP_ + .004, z, 2 * R, 2 * R); toczone(W, 'plastik', (.020, .020, .022), Pt(x, SP_, z), (0, -1, 0), [(.0, R * 1.13), (.009, R * 1.12), (.011, R * 1.06), (.0045, R * .985)], 28)
    if R > .035: [cyl(W, 'metal', (.10, .10, .11), Pt(x + a * R * .98, SP_, z + b * R * .98), Pt(x + a * R * .98, SP_ + .004, z + b * R * .98), .0045, .001, 8) for a in (-1, 1) for b in (-1, 1)]
XK_ = (-.330, -.238, -.146); ZK_ = (1.350, 1.258)
for n, x, z in zip(('asi', 'ai', 'alt', 'tc', 'dg', 'vsi'), XK_ * 2, (ZK_[0],) * 3 + (ZK_[1],) * 3): zegar(n, x, z)
zegar('vor1', -.054, ZK_[0]); zegar('vor2', -.054, ZK_[1]); zegar('rpm', -.105, 1.158, .042); [zegar(n, x, z, .0285) for n, x, z in (('zegar', -.424, 1.332), ('paliwo', -.424, 1.264), ('egt', -.424, 1.196), ('olej', -.424, 1.128), ('amp', -.354, 1.150))]
for n, dx, dz in (('ai', .030, -.034), ('alt', -.030, -.034), ('dg', -.031, -.034), ('dg', .031, -.034), ('vor1', -.031, -.034), ('vor2', -.031, -.034)): i = ('asi', 'ai', 'alt', 'tc', 'dg', 'vsi').index(n) if n[0] != 'v' else 0; x, z = (XK_[i % 3], ZK_[i // 3]) if n[0] != 'v' else (-.054, ZK_[int(n[-1]) - 1]); wal(W, 'plastik', CZA, x + dx, SP_ + .004, z + dz, .0065, .016, .0015, 12)
z = 1.412
for n, h in (('kma', .033), ('gps', .052), ('kx1', .050), ('kx2', .050), ('kt', .043), ('kap', .043)):
    zc = z - h / 2; cube(W, 'plastik', (.018, .018, .020), Pt(.095, SP_ + .012, zc), (.163, .010, h - .0015), .001); ekran(W, n, .095, SP_ + .0175, zc, .1605, h - .003); X_, Y_, w_, h_ = KOM[n]
    for gx, gy, r in dict(kma=((34, 52, 20), (478, 52, 20)), gps=((456, 100, 34),), kx1=((120, 124, 24), (418, 124, 24), (34, 124, 13), (306, 124, 13)), kt=((456, 66, 28),), kap=((474, 100, 26),)).get('kx1' if n == 'kx2' else n): gx = .095 + (gx / 512 - .5) * .1605; gz = zc + (.5 - gy / h_) * (h - .003); r_ = r / 512 * .1605; wal(W, 'plastik', (.030, .030, .032), gx, SP_ + .017, gz, r_, .012, .001, 14); wal(W, 'plastik', (.05, .05, .052), gx, SP_ + .029, gz, r_ * .58, .009, .001, 12)
    z -= h
ekran(W, 'ann', -.238, SP_ + .002, 1.411, .150, .024); ekran(W, 'znak', .300, SP_ + .002, 1.355, .090, .0225); ekran(W, 'tabl', .300, SP_ + .002, 1.300, .125, .050); ekran(W, 'motog', .300, SP_ + .002, 1.215, .064, .024)
[(torus(W, 'plastik', (.03, .03, .032), (0, 0, 0), .036, .006, 'Z', 22, 6), WSZ[-1].data.transform(Matrix.Translation(Pt(x, SP_ + .004, 1.225 if x > 0 else 1.062)) @ Matrix.Rotation(math.pi / 2, 4, 'X')), wal(W, 'plastik', (.012, .012, .013), x, SP_, 1.225 if x > 0 else 1.062, .034, .005, 0, 18), [cube(W, 'plastik', (.04, .04, .042), Pt(x, SP_ + .008, (1.225 if x > 0 else 1.062) + d), (.062, .006, .004), 0) for d in (-.018, -.006, .006, .018)]) for x in (.435,)]
# stacyjka, przełącznik główny, klawisze, bezpieczniki, gaz, mieszanka, klapy
sf = SP_ + .0235; ekran(W, 'stac', -.420, sf, 1.036, .046, .046); wal(W, 'metal', (.62, .60, .55), -.420, sf, 1.034, .0115, .010, .002, 18); cube(W, 'metal', (.60, .58, .50), Pt(-.420, sf + .022, 1.034), (.005, .028, .022), .002); torus(W, 'metal', STAL, Pt(-.420, sf + .040, 1.020), .010, .0012, 'X', 14, 5)
[cube(W, 'plastik', (.46, .025, .02), Pt(-.375 + k * .013, sf + .003, 1.036), (.0115, .012, .032), .002, (.18 if k else -.0, 0, 0)) for k in (0, 1)]; ekran(W, 'przel', -.250, sf, 1.060, .208, .0208); [cube(W, 'plastik', (.62, .62, .60) if k < 7 else (.46, .025, .02), Pt(-.341 + k * .026, sf + .003, 1.028), (.013, .012, .028), .002, (.20 if k in (1, 2, 4, 5, 7) else -.20, 0, 0)) for k in range(8)]
ekran(W, 'bezp', -.066, sf, 1.030, .150, .058 * .39 * 2); [wal(W, 'plastik', (.02, .02, .021), -.066 + ((k % 10) * 64 + 32 - 320) / 640 * .150, sf, 1.0215 + (1 - k // 10) * .0225 - .001, .0045, .006, .001, 8) for k in range(20)]
def ciegno(n, x, kol, r, dl, ksz): PIV[n] = Pt(x, sf, 1.030); OSIE[n] = (0, -1, 0); cyl(n, 'metal', ALU, Pt(x, sf - .01, 1.030), Pt(x, sf + dl, 1.030), .0055, 0, 10); toczone(n, 'plastik', kol, Pt(x, sf + dl, 1.030), (0, -1, 0), ksz, 20)
ciegno('gaz', .052, CZA, 0, .062, [(-.004, .008), (0, .017), (.008, .021), (.022, .021), (.030, .017), (.032, 0)]); ciegno('mieszanka', .106, (.50, .02, .018), 0, .022, [(-.004, .008), (0, .016), (.004, .021), (.009, .0185), (.014, .021), (.019, .0185), (.024, .018), (.027, 0)]); [wal(W, 'metal', STAL, x, sf - .002, 1.030, .012, .006, .001, 14) for x in (.052, .106)]; cube(W, 'plastik', WYK, Pt(.10, SP_ + .008, 1.030), (.13, .028, .092), .008); ekran(W, 'gazy', .110, sf, 1.064, .144, .024)
cube(W, 'plastik', (.01, .01, .011), Pt(.155, sf - .001, 1.028), (.006, .004, .060), 0); ekran(W, 'klapy', .1765, SP_ + .0235, 1.030, .026, .0607); PIV['dzwigniaKlap'] = Pt(.155, sf - .02, 1.028); OSIE['dzwigniaKlap'] = (1, 0, 0); cube('dzwigniaKlap', 'metal', STAL, Pt(.155, sf + .008, 1.050), (.003, .030, .006), 0); cube('dzwigniaKlap', 'plastik', (.75, .75, .73), Pt(.155, sf + .026, 1.050), (.020, .008, .014), .003)
[(wal(W, 'metal', ALU, x, sf - .008, z, .003, .02, 0, 8), wal(W, 'plastik', k, x, sf + .012, z, .0095, .012, .002, 14)) for x, z, k in ((.205, .985, (.5, .03, .02)), (.240, .985, (.05, .12, .4)), (-.448, .985, CZA))]
# wolanty: rogi z uchwytami, tuleja i wał
for n, x in (('wolantL', -.238), ('wolantP', .238)):
    s0 = SP_ + .235; z0 = 1.135; PIV[n] = Pt(x, SP_, z0); OSIE[n] = (0, 1, 0); q = lambda dx, dz, ds=0.: Pt(x + dx, s0 + ds, z0 + dz); cyl(n, 'metal', (.34, .34, .35), Pt(x, SP_ - .06, z0), Pt(x, s0, z0), .0125, 0, 16); toczone(W, 'plastik', CZA, Pt(x, SP_ - .002, z0), (0, -1, 0), [(0, .030), (.010, .028), (.018, .018), (.018, .0125)], 18)
    cube(n, 'plastik', CZA, q(0, 0, .005), (.105, .036, .052), .014); cube(n, 'plastik', (.032, .032, .035), q(0, 0, .024), (.062, .006, .034), .004)
    for d in (-1, 1): path(n, 'plastik', CZA, [q(d * .045, -.004), q(d * .10, -.012), q(d * .142, -.004), q(d * .156, .035), q(d * .150, .085), q(d * .136, .118)], .0150, 4); toczone(n, 'plastik', CZA, q(d * .1365, .116), (d * -.3, 0, 1), [(0, .015), (.010, .017), (.018, .013), (.021, 0)], 12); cube(n, 'plastik', (.5, .03, .02) if d < 0 else (.10, .10, .11), q(d * .146, .100, .015), (.010, .008, .014), .002)
# pedały, podłoga, gródź, pylon z trymerem i zaworem paliwa
for x in (-.32, -.18, .16, .30):
    n = W; cube(n, 'alu', (.16, .16, .17), Pt(x, 1.60, .745), (.080, .012, .125), .004, (.35, 0, 0)); [cube(n, 'alu', (.30, .30, .31), Pt(x, 1.609 + k * .0085, .710 + k * .023), (.070, .006, .005), 0, (.35, 0, 0)) for k in range(4)]; cyl(n, 'alu', (.20, .20, .21), Pt(x, 1.60, .70), Pt(x, 1.56, .60), .009, 0, 8)
fl = lambda s0, s1, z, c, n=7: pasy(W, 'tkanina', [[Pt(-(kx_(s, z) + .010), s, z), Pt(kx_(s, z) + .010, s, z)] for s in np.linspace(s0, s1, n)], c, zam=False)
fl(1.50, 3.72, .605, (.105, .100, .096)); WSZ[-1]['obie'] = 1; fl(3.72, 4.16, .74, (.105, .100, .096)); WSZ[-1]['obie'] = 1
for x in (-1, 1): cube(W, 'tkanina', (.105, .100, .096), Pt(x * (min(kx_(2.58, .625), kx_(3.02, .625)) - .085), 2.80, .665), (.17, .44, .08), .015)      # osłony nasad goleni
def grodz(s, z0, z1, c, n=9): pasy(W, 'tkanina', [[Pt(-(kx_(s, z) + .010), s, z), Pt(kx_(s, z) + .010, s, z)] for z in np.linspace(z0, z1, n)], c, zam=False); WSZ[-1]['obie'] = 1
grodz(1.52, .56, 1.44, (.085, .084, .086)); grodz(3.72, .60, .745, (.07, .068, .066), 3); grodz(4.14, .72, 1.375, (.20, .19, .17)); pasy(W, 'tkanina', [[Pt(-(kx_(s, z) + .01), s, z), Pt(kx_(s, z) + .01, s, z)] for s, z in ((3.93, 1.345), (4.02, 1.355), (4.15, 1.375), (4.20, 1.40))], (.20, .19, .17), zam=False); WSZ[-1]['obie'] = 1
cube(W, 'plastik', PLA, Pt(0, 1.90, .80), (.135, .13, .40), .018); cube(W, 'plastik', PLA, Pt(0, 2.06, .635), (.17, .24, .07), .018); toczone(W, 'plastik', CZA, Pt(-.012, 1.935, .86), (1, 0, 0), [(0, .068), (.002, .074), (.022, .074), (.024, .068)], 30); ekran(W, 'trym', .040, 1.968, .86, .030, .060); ekran(W, 'zawor', 0, 2.09, .6712, .12, .12, (0, 0, 1)); toczone(W, 'plastik', (.55, .03, .02), Pt(0, 2.09, .670), (0, 0, 1), [(0, .026), (.012, .024), (.014, 0)], 18); cube(W, 'plastik', (.55, .03, .02), Pt(0, 2.09, .690), (.012, .075, .014), .003)
# busola pod szybą, osłony przeciwsłoneczne, lampka i konsola na podsufitce
bus = (0, 1.905, 1.640); cube(W, 'plastik', CZA, Pt(*bus), (.074, .058, .062), .014); ekran(W, 'busola', 0, bus[1] + .0302, bus[2] + .004, .056, .026); path(W, 'metal', STAL, [Pt(0, 1.905, 1.665), Pt(0, 1.93, 1.75), Pt(0, 1.965, 1.835)], .004, 3)
for x in (-.25, .25): cube(W, 'plastik', (.06, .065, .06), Pt(x, 2.235, 1.700), (.30, .13, .006), .002, (.10, 0, 0)); cyl(W, 'metal', STAL, Pt(x - .15, 2.17, 1.712), Pt(x + .15, 2.17, 1.712), .004, 0, 8)
cube(W, 'plastik', (.34, .325, .29), Pt(0, 2.52, 1.712), (.15, .34, .020), .008); toczone(W, 'swieci', (1, .74, .42), Pt(0, 2.60, 1.703), (0, 0, -1), [(0, .030), (.006, .028), (.010, .016), (.011, 0)], 18); WSZ[-1]['kan'] = 5; [toczone(W, 'plastik', CZA, Pt(x, 2.44, 1.703), (0, 0, -1), [(0, .012), (.012, .010), (.012, 0)], 10) for x in (-.03, .03)]
# fotele: miękka bryła z boczkami, zagłówek, szyny, pasy
def fotel(x0, s0, z0, tyl):
    """x0, s0: środek siedziska; z0: podłoga"""
    h = .019; lo = (-.27, -.42, -.10); G_ = grid(lo, (.27, .30, .78), h); aX = np.abs(G_[..., 0]); Yy, Zz = G_[..., 1], G_[..., 2]; pud = lambda a, b, c, r: np.linalg.norm(np.maximum(np.stack([a, b, c], -1), 0), axis=-1) + np.minimum(np.maximum(a, np.maximum(b, c)), 0) - r
    f = pud(aX - .205, np.abs(Yy - .02) - .215, np.abs(Zz) - .035, .030); f = smin(f, pud(np.abs(aX - .195) - .012, np.abs(Yy - .02) - .19, np.abs(Zz - .045) - .012, .024), .03); k_ = .20 if not tyl else .14; ob = Yy + .215 + (Zz - .05) * k_; w = .200 - .055 * np.clip((Zz - .30) / .3, 0, 1); f = smin(f, pud(aX - w, np.abs(ob) - .022, np.abs(Zz - .31) - .27, .028), .02); f = smin(f, pud(np.abs(aX - w + .012) - .010, np.abs(ob - .035) - .012, np.abs(Zz - .30) - .20, .020), .03); f = smin(f, pud(aX - .100, np.abs(ob + .002) - .016, np.abs(Zz - .665) - .040, .026), .012)
    rowek = np.minimum(np.abs(aX - .055), np.abs(aX - .0)); f = f + .004 * np.exp(-(rowek / .012) ** 2)
    def kol(v): ax = np.abs(v[:, 0]); return np.where(((ax > .165) | (v[:, 1] + .215 + (v[:, 2] - .05) * k_ < -.018))[:, None], SKO2, SKO_)
    mesh_sdf(W, 'skora', f, lo, h, kol, .135); c = Vector(Pt(x0, s0, z0 + .325)); WSZ[-1].data.transform(Matrix.Translation(c)); at = lambda a, b, d: tuple(c + Vector((a, b, d)))
    back = lambda a, d: at(a, -.215 - (d - .05) * k_ + .064, d)
    tasma = lambda P9, sz: (pasy(W, 'tkanina', [[np.array(p) + np.array(b) * sz, np.array(p) - np.array(b) * sz] for p, b in P9], (.045, .045, .048), zam=False), WSZ[-1].__setitem__('obie', 1))
    sn = -1 if x0 < 0 else 1; ukos = norm(np.array((.35 * sn * -1, 0, -.9))); b_ = norm(np.cross(ukos, (0, 1, 0))); T9 = [(back(sn * (.155 - .27 * t), .50 - .42 * t), b_) for t in np.linspace(0, 1, 6)]; tasma([(tuple(np.array(back(sn * .175, .56)) + (0, -.07, .0)), b_)] + T9, .023)
    tasma([(at(a, -.085 - .05 * (abs(a) / .24) ** 2, .083 - .02 * (abs(a) > .20)), (0, 1, 0)) for a in np.linspace(-.235, .235, 7)], .023); cube(W, 'metal', (.60, .60, .62), at(-sn * .06, -.085, .092), (.055, .050, .014), .004); cube(W, 'plastik', (.5, .03, .02), at(-sn * .060, -.085, .100), (.022, .018, .004), .001); [cyl(W, 'metal', STAL, back(a, .57), back(a, .63), .006, 0, 8) for a in (-.05, .05)]
    if tyl: cube(W, 'tkanina', SKO2, Pt(x0, s0 - .01, z0 + .13), (.40, .36, .26), .02)
    else: [(cube(W, 'alu', (.25, .25, .26), Pt(x0 + d * .17, s0 + .01, z0 + .014), (.022, .62, .022), .003), [cyl(W, 'alu', (.12, .12, .13), Pt(x0 + d * .17, s0 + e, z0 + .02), Pt(x0 + d * .16, s0 + e * .8, z0 + .28), .012, 0, 8) for e in (-.17, .17)]) for d in (-1, 1)]; cube(W, 'plastik', CZA, Pt(x0, s0, z0 + .24), (.34, .36, .05), .01)
for x in (-.235, .235): fotel(x, 2.53, .605, 0)
for x in (-.215, .215): fotel(x, 3.36, .605, 1)
# drzwi od środka: podłokietnik, kieszeń na mapy, klamka, korbka zamka, słupki
for st in (-1, 1):
    n = 'drzwi' + ('L' if st < 0 else 'P'); xs = lambda s, z: st * (kx_(s, z) - .002); cube(n, 'skora', SKO2, Pt(xs(2.62, 1.12) - st * .022, 2.62, 1.12), (.050, .40, .045), .014); cube(n, 'plastik', PLA, Pt(xs(2.55, .86) - st * .010, 2.55, .86), (.030, .46, .16), .010); cube(n, 'plastik', (.06, .058, .056), Pt(xs(2.55, .935) - st * .012, 2.55, .940), (.022, .43, .004), 0)
    cube(n, 'plastik', PLA, Pt(xs(2.86, 1.19) - st * .006, 2.86, 1.19), (.018, .12, .045), .006); cube(n, 'metal', (.62, .62, .63), Pt(xs(2.84, 1.19) - st * .020, 2.84, 1.19), (.012, .105, .016), .004); path(n, 'skora', CZA, [Pt(xs(2.35, 1.24) - st * .004, 2.35, 1.24), Pt(xs(2.45, 1.225) - st * .035, 2.45, 1.225), Pt(xs(2.55, 1.24) - st * .004, 2.55, 1.24)], .009, 4)
WN[0] = 0; MIEJSCA.update(lampka=Pt(0, 2.60, 1.66), tablica=Pt(-.15, SP_ + .10, 1.40), oko=Pt(-.238, 2.42, 1.50))
# ================= cień w zagłębieniach i zapis =================
for n, (V, N, C) in DET.items():
    k = np.arange(len(V)).reshape(-1, 4); o = siatka(n, 'detal', V, np.concatenate([k[:, :3], k[:, [0, 2, 3]]]), np.array(C), N)
def dane(o):
    """wierzchołki, normalne, kolory i trójkąty części; bez własnych normalnych ostre krawędzie rozdziela się jak w rider.py"""
    me = o.data; me.calc_loop_triangles(); n = len(me.vertices); p = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', p); t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', t); c = np.empty(n * 4, np.float32); me.color_attributes['Col'].data.foreach_get('color', c); p, t, c = p.reshape(-1, 3), t.reshape(-1, 3), c.reshape(-1, 4)[:, :3].copy()
    if 'N' in o: N_ = np.empty(n * 3, np.float32); me.attributes['N'].data.foreach_get('vector', N_); N_ = N_.reshape(-1, 3)
    else:
        fn = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]); N_ = np.zeros_like(p); [np.add.at(N_, t[:, k], fn) for k in range(3)]; N_ /= np.linalg.norm(N_, axis=1, keepdims=True) + 1e-12; u = fn / (np.linalg.norm(fn, axis=1, keepdims=True) + 1e-12); L = t.reshape(-1); ln = N_[L]; un = np.repeat(u, 3, 0); ln = np.where(((ln * un).sum(1) < .78)[:, None], un, ln); p, c = p[L], c[L]
        _, fi, inv = np.unique(np.concatenate([p.round(5), ln.round(2), c.round(3)], 1), axis=0, return_index=True, return_inverse=True); p, c, N_ = p[fi], c[fi], ln[fi]; t = inv.reshape(-1)[np.arange(len(L))].reshape(-1, 3)
    t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]
    if 'obie' in o: k = len(p); p, c, N_ = np.concatenate([p, p]), np.concatenate([c, c]), np.concatenate([N_, -N_]); t = np.concatenate([t, t[:, ::-1] + k])
    return p, N_, c, t
CZ = [(o, *dane(o)) for o in WSZ]; 
if '--ile' in sys.argv:
    W_ = {}
    for o, p, n, c, t in CZ: k = (o['node'], o['mat'], o['wn']); W_[k] = W_.get(k, 0) + len(t)
    print(sorted(((v, k) for k, v in W_.items()), reverse=True)[:40]); print(sorted(((len(q[4]), q[0].name) for q in CZ), reverse=True)[:30])
drobne = lambda q: not q[0]['wn'] and q[0]['node'] in ('kadlub', 'drzwiL', 'drzwiP') and np.linalg.norm(np.ptp(q[1], axis=0)) < .26      # okucia i anteny nie brudzą cieniem dużych blach
LITE = [i for i, q in enumerate(CZ) if q[0]['mat'] not in ('szyba', 'detal', 'zegar', 'swieci') and not drobne(q)]; AO = {i: np.full(len(q[1]), .85) for i, q in enumerate(CZ) if drobne(q)}
if '--szybko' not in sys.argv:
    VS, TS, b = [], [], 0
    for i in LITE: VS.append(CZ[i][1] + CZ[i][2] * 1e-4); TS.append(CZ[i][4] + b); b += len(CZ[i][1])
    V_, T_ = np.concatenate(VS).astype(np.float32), np.concatenate(TS).astype(np.int32); jm = bpy.data.meshes.new('razem'); jm.vertices.add(len(V_)); jm.vertices.foreach_set('co', V_.ravel()); jm.loops.add(T_.size); jm.loops.foreach_set('vertex_index', T_.ravel()); jm.polygons.add(len(T_)); jm.polygons.foreach_set('loop_start', np.arange(0, T_.size, 3, dtype=np.int32)); jm.update(calc_edges=True); jm.polygons.foreach_set('use_smooth', [True] * len(T_))
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 48; sc.render.threads_mode = 'FIXED'; sc.render.threads = 2; sc.world = bpy.data.worlds.new('w'); sc.world.light_settings.distance = .6; O.primitive_plane_add(size=30, location=(0, 0, 0)); gr = bpy.context.object; gr.data.materials.append(bpy.data.materials.new('g'))
    jo = bpy.data.objects.new('razem', jm); sc.collection.objects.link(jo); jm.materials.append(bpy.data.materials.new('j')); jm.color_attributes.new('AO', 'FLOAT_COLOR', 'POINT'); jm.color_attributes.active_color = jm.color_attributes['AO']; gr.select_set(False); jo.select_set(True); bpy.context.view_layer.objects.active = jo; sc.render.bake.target = 'VERTEX_COLORS'; print('do wypalenia', len(V_), len(T_), flush=True)
    for wn, zas in ((0, .6), (1, .16)):      # w zamkniętej kabinie cień musi sięgać krócej, inaczej wszystko byłoby czarne
        sc.world.light_settings.distance = zas; bpy.ops.object.bake(type='AO', target='VERTEX_COLORS'); a = np.empty(len(V_) * 4, np.float32); jm.color_attributes['AO'].data.foreach_get('color', a); a = a.reshape(-1, 4)[:, 0]; b = 0
        for i in LITE: AO.update({i: a[b:b + len(CZ[i][1])].copy()} if CZ[i][0]['wn'] == wn else {}); b += len(CZ[i][1])
    bpy.data.objects.remove(jo); bpy.data.objects.remove(gr)
gru = {}; blob = b''; hdr = []; tri = {}
for i, q in enumerate(CZ):
    o = q[0]; m = o['mat']; g = m if m in ('szyba', 'detal', 'zegar') else 'wnetrze' if o['wn'] else 'blacha'
    for L in gru.setdefault((o['node'], g), [[]]), : L.append([i]) if sum(len(CZ[k][1]) for k in L[-1]) + len(q[1]) > 65000 else L[-1].append(i)
for (node, g), LL in gru.items():
    for L in LL:
        P_, N_, C_, T_ = [], [], [], []; b = 0
        for i in L:
            o, p, n, c, t = CZ[i]; k = np.zeros((len(p), 4)); m = o['mat']
            if g in ('detal', 'zegar'): k[:, :3] = c * 255; k[:, 3] = 255
            else: k[:, :3] = np.sqrt(np.clip(c, 0, 1)) * 255; k[:, 3] = 255 if g == 'szyba' else RODZ[m] * 32 + (o['kan'] if 'kan' in o else np.clip(np.maximum(AO.get(i, np.ones(len(p))), .12 if o['wn'] else .62 if m == 'lakier' and o['node'][:4] not in ('kolo', 'gole') else .2) * 31, 0, 31).round())
            P_.append(p); N_.append(n); C_.append(k); T_.append(t + b); b += len(p)
        p, n, c, t = map(np.concatenate, (P_, N_, C_, T_)); p = (p - PIV[node])[:, [0, 2, 1]] * [1, 1, -1]; n = n[:, [0, 2, 1]] * [1, 1, -1]; assert len(p) < 65536; p0 = p.min(0); sk = float((p - p0).max()) / 65535; pad = lambda q: q + b'\0' * (-len(q) % 4)
        hdr.append(dict(node=node, mat=g, verts=len(p), idx=t.size, offset=len(blob), p0=[float(x) for x in p0], sk=sk)); tri[g] = tri.get(g, 0) + len(t); blob += pad(((p - p0) / sk).round().astype('<u2').tobytes()) + pad((n * 127).round().clip(-127, 127).astype('i1').tobytes()) + c.round().astype('u1').tobytes() + pad(t.astype('<u2').tobytes())
sw = lambda v: [round(float(v[0]), 5), round(float(v[2]), 5), round(float(-v[1]), 5)]
json.dump([base64.b64encode(zlib.compress(blob, 9)).decode()], open(A / 'cessna-mesh.json', 'w')); json.dump(dict(parts=hdr, pivots={k: sw(v) for k, v in PIV.items()}, osie={k: sw(v) for k, v in OSIE.items()}, miejsca={k: sw(v) for k, v in MIEJSCA.items()}), open(A / 'cessna.json', 'w')); print('trójkąty', tri, sum(tri.values()), 'części', len(hdr), (A / 'cessna-mesh.json').stat().st_size // 1024, 'KB')
# ================= podgląd dzienny =================
if '--preview' in sys.argv:
    k = sys.argv.index('--preview'); KT = sys.argv[k + 1].split(',') if len(sys.argv) > k + 1 else None
    RG = dict(lakier=(.22, 0, 1), metal=(.22, 1, 0), guma=(.7, 0, 0), skora=(.45, 0, 0), tkanina=(.9, 0, 0), plastik=(.5, 0, 0), alu=(.4, .5, 0), swieci=(.3, 0, 0), szyba=(.03, 0, 0), detal=(.4, 0, 0), zegar=(.3, 0, 0)); MT = {}
    for n, (r, me_, ct) in RG.items():
        m = MT[n] = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; v = nt.nodes.new('ShaderNodeVertexColor'); v.layer_name = 'Kol'; nt.links.new(v.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value, b.inputs['Metallic'].default_value, b.inputs['Coat Weight'].default_value = r, me_, ct
        if n == 'swieci': nt.links.new(v.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .6
        if n == 'szyba': b.inputs['Alpha'].default_value = .22
        if n == 'zegar':
            sp, cb, im = nt.nodes.new('ShaderNodeSeparateColor'), nt.nodes.new('ShaderNodeCombineXYZ'), nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(str(A / 'cessna-kokpit.webp')); nt.links.new(v.outputs[0], sp.inputs[0]); nt.links.new(cb.outputs[0], im.inputs[0]); nt.links.new(im.outputs[0], b.inputs['Base Color']); nt.links.new(im.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .35
            for a in (0, 1): z_ = nt.nodes.new('ShaderNodeMath'); z_.operation = 'MULTIPLY_ADD'; z_.inputs[1].default_value, z_.inputs[2].default_value = ((255 / 256, 0) if a == 0 else (-255 / 256, 1)); nt.links.new(sp.outputs[a], z_.inputs[0]); nt.links.new(z_.outputs[0], cb.inputs[a])
        if n == 'detal':
            sp, mu = nt.nodes.new('ShaderNodeSeparateColor'), nt.nodes.new('ShaderNodeMath'); mu.operation = 'LESS_THAN'; mu.inputs[1].default_value = .6; nt.links.new(v.outputs[0], sp.inputs[0]); nt.links.new(sp.outputs[2], mu.inputs[0]); mm = nt.nodes.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'; mm.inputs[1].default_value = .4; nt.links.new(mu.outputs[0], mm.inputs[0]); nt.links.new(mm.outputs[0], b.inputs['Alpha']); nt.links.remove(b.inputs['Base Color'].links[0]); b.inputs['Base Color'].default_value = (.08, .08, .08, 1)
    for o, p, n, c, t in CZ:
        me = bpy.data.meshes.new('p'); me.from_pydata(p.tolist(), [], t.tolist()); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.normals_split_custom_set_from_vertices(n.tolist()) if len(me.vertices) == len(n) else None; a = np.ones((len(p), 4), np.float32); a[:, :3] = c; me.color_attributes.new('Kol', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', a.ravel()); me.materials.append(MT[o['mat']]); sc.collection.objects.link(bpy.data.objects.new('p', me))
    m = bpy.data.materials.new('tr'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.10, .13, .06, 1); O.primitive_plane_add(size=300, location=(0, 0, 0)); bpy.context.object.data.materials.append(m)
    sc.world = bpy.data.worlds.new('niebo'); sc.world.use_nodes = True; sc.world.node_tree.nodes['Background'].inputs[0].default_value = (.62, .72, .86, 1); l = bpy.data.lights.new('l', 'SUN'); l.energy = 2.6; l.angle = .05; ol = bpy.data.objects.new('l', l); ol.rotation_euler = (math.radians(38), math.radians(-32), 0); sc.collection.objects.link(ol)
    cu = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cu); sc.collection.objects.link(co); sc.camera = co; cu.clip_start = .02; cu.clip_end = 400; sc.render.engine = 'CYCLES'; sc.cycles.samples = 12; sc.cycles.use_denoising = True; sc.render.threads_mode = 'FIXED'; sc.render.threads = 3; sc.view_settings.view_transform = 'AgX'; sc.render.resolution_x, sc.render.resolution_y = 1120, 630; lw = bpy.data.lights.new('w', 'POINT'); lw.shadow_soft_size = .15; olw = bpy.data.objects.new('w', lw); olw.location = (0, S0 - 2.45, 1.62); sc.collection.objects.link(olw)
    KAM = {'bok': ((-62, S0 - 4.13, 1.96), (0, S0 - 4.13, 1.65), 246, 0), 'c1': ((-15.5, 13.5, 3.0), (-.35, -1.1, 1.35), 74, 0), 'c4': ((-2.55, -5.2, 2.15), (-.35, 1.5, 1.18), 27, 0), 'c2': ((-7.2, 5.6, 1.5), (-.6, -.6, 1.35), 30, 0), 'c3': ((9, 11, 2.0), (.3, -.2, 1.3), 48, 0), 'przod': ((0, 24, 1.4), (0, 0, 1.4), 74, 0), 'gora': ((0, -1.6, 30), (0, -1.601, 0), 82, 0), 'spod': ((-2.6, 4.2, .35), (-2.9, .2, 1.75), 26, 0), 'nos': ((-2.0, 4.2, 1.5), (0, 2.0, 1.1), 40, 0), 'ogon': ((-4.2, -7.2, 1.9), (0, -4.4, 1.6), 45, 0), 'kolo': ((-3.6, 1.6, .7), (-1.1, -.2, .5), 50, 0),
           'kok': ((-.22, -.22, 1.52), (-.05, .72, 1.22), 20, 0), 'kok2': ((-.238, .10, 1.42), (-.238, .72, 1.27), 24, 0), 'kok3': ((.10, .12, 1.36), (.12, .72, 1.20), 24, 0), 'tyl': ((-.05, .35, 1.50), (.05, -1.0, 1.05), 18, 0), 'przez': ((-1.9, .5, 1.75), (.1, .2, 1.25), 38, 0), 'okno': ((-1.5, 2.6, 1.9), (0, .2, 1.3), 38, 0), 'pedaly': ((-.25, -.05, 1.05), (-.05, 1.1, .75), 20, 0)}
    for n in KT or KAM: p, c, f, _ = KAM[n]; lw.energy = 6 if n in ('kok', 'kok2', 'kok3', 'tyl', 'pedaly', 'okno', 'przez') else 0; co.location = p; cu.lens = f; co.rotation_euler = (Vector(c) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = str(WORK / f'cessna_{n}.png'); bpy.ops.render.render(write_still=True)
