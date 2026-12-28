"""Spływ Narwią: ponton z silnikiem, kamizelka Łatki skrojona na jej tułów, kaczuszki z mamą, łabędź, sum olbrzym z ruchomych członów, skały, kłoda, powalona wierzba,
tama bobrów, boje bramek i szlaku, wianki, grążele, meta oraz rzeczy do zbierania. Użycie: python splyw.py <fonty> <web/assets> <roboczy> [--preview]
Przód każdego przedmiotu to +Y, zero leży na lustrze wody."""
import base64, json, random, sys
from pathlib import Path
_q = (Path(__file__).parent / 'bieg.py').read_text(); _r = (Path(__file__).parent / 'rekwizyty.py').read_text(); _z0 = (Path(__file__).parent / 'rider.py').read_text(); exec(_r[_r.index('_z = (Path'):_r.index('# ---- brama startowa')])
exec(_q[_q.index('CZE, BIE'):_q.index('def pasy(')]); exec(_q[_q.index('def lampka('):_q.index('\n', _q.index('def lampka('))]); exec(_z0[_z0.index('def szum('):_z0.index('def ostro(')]); random.seed(11)
GUM, GUM2, ZOL2, POMK, DRW, KOR, LISC = (.62, .035, .025), (.030, .030, .034), (.88, .60, .05), (.95, .22, .02), (.30, .20, .11), (.13, .095, .065), (.055, .15, .030)
le = lambda P, c, r: (np.linalg.norm((P - np.array(c, np.float32)) / np.array(r, np.float32), axis=-1) - 1) * min(r)      # elipsoida
def sdf(mat, f_, lo, hi, h, col, ratio=.5): P = grid(lo, hi, h); return mesh_sdf(N_, mat, f_(P), lo, h, col, ratio)
def rura(col, pts, r, mat='rubber', n=6, zamk=False, seg=14):
    """rura przez punkty z własnym promieniem w każdym; równe pierścienie, gładkie dno i końce"""
    Q = [Vector(p) for p in pts]; m = len(Q); r = r if hasattr(r, '__len__') else [r] * m; V, F = [], []; u = None
    for i in range(m):
        d = ((Q[(i + 1) % m] - Q[i - 1]) if zamk else (Q[min(i + 1, m - 1)] - Q[max(i - 1, 0)])).normalized(); u = (d.orthogonal() if u is None else u - d * u.dot(d)).normalized(); v = d.cross(u); V += [tuple(Q[i] + (u * math.cos(t) + v * math.sin(t)) * r[i]) for t in np.linspace(0, 2 * math.pi, seg, endpoint=False)]
    for i in range(m if zamk else m - 1):
        for k in range(seg): F.append((i * seg + k, i * seg + (k + 1) % seg, ((i + 1) % m) * seg + (k + 1) % seg, ((i + 1) % m) * seg + k))
    if not zamk: F += [tuple(range(seg))[::-1], tuple((m - 1) * seg + k for k in range(seg))]
    me = bpy.data.meshes.new('r'); me.from_pydata(V, [], F); return obj(N_, mat, me, col(np.array(V)) if callable(col) else col)
def lis(col, V, F, mat='cloth'): me = bpy.data.meshes.new('l'); me.from_pydata([tuple(v) for v in V], [], F); return obj(N_, mat, me, col(np.array(V, float)) if callable(col) else col)
# ================= ponton: obła burta w kształcie U z podniesionym dziobem, dmuchana podłoga, ławka, uchwyty, silnik elektryczny =================
nowy('ponton', 3); BU, RB = 1.02, .275
zd = lambda y: .235 + .30 * max(0, (y - .55) / 1.2) ** 2      # dziób zadarty jak w prawdziwym pontonie górskim
obw = [(-BU * .80, -1.62), (-BU * .82, -1.30), (-BU * .82, -.6), (-BU * .82, .2), (-BU * .80, .75), (-BU * .70, 1.18), (-BU * .46, 1.50), (0, 1.62), (BU * .46, 1.50), (BU * .70, 1.18), (BU * .80, .75), (BU * .82, .2), (BU * .82, -.6), (BU * .82, -1.30), (BU * .80, -1.62)]
def gladz(P, n=6):
    O_ = [];
    for i in range(len(P) - 1):
        a, b, c, d = [np.array(P[min(max(j, 0), len(P) - 1)], float) for j in (i - 1, i, i + 1, i + 2)]
        for k in range(n): t = k / n; O_.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return O_ + [np.array(P[-1], float)]
ob3 = [(x, y, zd(y)) for x, y in gladz(obw)]; nb = len(ob3); prom = [RB * (min(1, .42 + .58 * min(i, nb - 1 - i) / 5) if min(i, nb - 1 - i) < 5 else 1) for i in range(nb)]
def kolB(v):
    c = np.tile(GUM, (len(v), 1)); s = (np.abs(v[:, 2] - np.array([zd(y) for y in v[:, 1]])) < .06) & (np.abs(v[:, 0]) > BU * .82 + .1); c[s] = GUM2; c[v[:, 1] < -1.50] = GUM2; return c
rura(kolB, ob3, prom, 'paint', seg=28)
for y in (-1.15, -.45, .25, .85):      # taśmy zgrzewów i pasy
    for s in (-1, 1): X = s * (BU * .82 if y < .6 else BU * .785); rura(ZOL2 if y in (-.45, .85) else (.42, .02, .018), [(X + (RB + .004) * math.cos(t), y, zd(y) + (RB + .004) * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 26, endpoint=False)], .012, 'rubber', zamk=True, seg=6)
_lin = [(x * (1 + RB * .93 / math.hypot(x, max(y, 0) * .8 + .01) * 1), y + (.24 if y > 1.35 else .16 if y > 1.1 else 0) * 1, z + .10 + (.035 if k % 6 < 3 else -.02)) for k, (x, y, z) in enumerate(ob3) if y > -1.35]; path(N_, 'cloth', (.86, .84, .78), _lin, .013, 3)      # lina asekuracyjna w koło burty
for k, (x, y, z) in enumerate(_lin): 
    if k % 6 == 1: cyl(N_, 'chrome', ALU, (x * .985, y, z - .03), (x * 1.02, y, z + .03), .028, .004, 10)
sdf('rubber', lambda P: np.maximum(np.maximum(np.abs(P[..., 2] - .13 - .30 * np.clip((P[..., 1] - .55) / 1.2, 0, 2) ** 2 * .8) - .050 - .016 * np.cos(P[..., 0] * 2 * math.pi / .19), np.abs(P[..., 0]) - .66), np.maximum(P[..., 1] - 1.30, -1.50 - P[..., 1])), (-.75, -1.6, -.05), (.76, 1.4, .60), .03, lambda v: np.where((np.abs(v[:, 0]) < .05)[:, None], ZOL2, (.105, .11, .12)), .45)
rura((.50, .03, .022), [(x, -.72, .30) for x in np.linspace(-.66, .66, 9)], [.10, .15, .165, .17, .17, .17, .165, .15, .10], 'paint', seg=20); cube(N_, 'cloth', GUM2, (0, -.72, .462), (.62, .24, .016), .006)      # ławka
cube(N_, 'rubber', GUM2, (0, -1.44, .30), (1.25, .07, .46), .02); cube(N_, 'cloth', DRW, (0, -1.485, .34), (.52, .04, .40), .008)      # pawęż
for s in (-1, 1): cyl(N_, 'chrome', ALU, (s * .70, .55, .16), (s * .70, .55, .16 + .001), .05); path(N_, 'rubber', GUM2, [(s * BU * .82, .55, .50), (s * BU * .82, .62, .575), (s * BU * .82, .78, .575), (s * BU * .82, .85, .50)], .020, 4)
path(N_, 'rubber', GUM2, [(-.13, 1.58, .86), (-.10, 1.66, .93), (.10, 1.66, .93), (.13, 1.58, .86)], .020, 4)
cyl(N_, 'chrome', CZ_, (0, -1.60, .60), (0, -1.60, .78), .10, .03, 24, .085); cube(N_, 'paint', (.80, .81, .83), (0, -1.60, .82), (.20, .32, .13), .045); cube(N_, 'glow', CY, (0, -1.768, .83), (.12, .006, .03), 0); cyl(N_, 'chrome', GUN, (0, -1.60, .62), (0, -1.64, -.30), .035, .004, 14); cyl(N_, 'chrome', CZ_, (0, -1.46, -.30), (0, -1.82, -.30), .062, .02, 18); cube(N_, 'chrome', CZ_, (0, -1.60, .56), (.13, .16, .10), .012)
path(N_, 'chrome', CZ_, [(0, -1.46, .80), (0, -1.25, .82), (.02, -1.08, .80)], .018, 4); cyl(N_, 'rubber', BLK, (.02, -1.10, .80), (.02, -.96, .80), .026, .006, 14)
[cube(N_, 'chrome', ALU, (.075 * math.cos(a), -1.84, -.30 + .075 * math.sin(a)), (.12, .012, .045), .003, (0, -a, 0)) for a in (0, 2.094, 4.189)]
for s in (-1, 1): rura(CY if s < 0 else MA, [(s * BU * .82 + s * (RB + .012) * .985, y, zd(y) - .115) for y in np.linspace(-1.35, .62, 16)], .013, 'glow', seg=6)      # listwa LED tuż nad wodą
rura(CY, [(x * 1.165, y + .10 + .13 * max(0, y - 1.1), z - .115) for x, y, z in ob3 if y > .66 and x < 0] , .013, 'glow', seg=6); rura(MA, [(x * 1.165, y + .10 + .13 * max(0, y - 1.1), z - .115) for x, y, z in ob3 if y > .66 and x > 0], .013, 'glow', seg=6)
cyl(N_, 'rubber', GUM2, (0, 1.72, .83), (0, 1.80, .83), .075, .012, 20); bm(N_, 'glow', (.9, .85, .7), lambda: O.primitive_cylinder_add(vertices=20, radius=.058, depth=.012, location=(0, 1.806, .83), rotation=(math.pi / 2, 0, 0)))      # reflektor na dziobie
for q in (-1, 1): tekst(N_, 'cloth', 'ŁATKA', T_((q * (BU * .82 + RB + .004), -.10, .275)) @ Matrix.Rotation(q * math.pi / 2, 4, 'Z') @ Rx(math.pi / 2), .20, BIE)
# ================= kamizelka: powłoka tułowia Łatki odsunięta o 2 cm; zero w stawie klatki =================
nowy('kamizelka', 1); _I = json.loads((A / 'latka4.json').read_text()); _M = json.loads((A / 'latka4-mesh.json').read_text()); _B = base64.b64decode(''.join(_M))
_p = next(p for p in _I['parts'] if p['node'] == 'tulow' and p['mat'] == 'fur'); _n = _p['verts']; _k = _p['offset']; _v = np.frombuffer(_B, np.uint16, _n * 3, _k).reshape(-1, 3) * _p['sk'] + np.array(_p['p0']); _k = (_k + _n * 6 + 3) & ~3; _nr = np.frombuffer(_B, np.int8, _n * 3, _k).reshape(-1, 3) / 127.; _k = (_k + _n * 3 + 3) & ~3; _k += _n * 4; _t = np.frombuffer(_B, np.uint16, _p['idx'], _k).reshape(-1, 3); _v = _v + np.array(_I['pivots']['tulow'])
print('tułów', _v.min(0).round(3), _v.max(0).round(3), flush=True)
class Kam: Z = np.linspace(-.235, .155, 27); A = np.linspace(0, 2 * math.pi, 44, endpoint=False)      # przekroje tułowia: promień w każdym kącie, wygładzony; przód psa = −Z
def przekroj(z):
    w = _v[np.abs(_v[:, 2] - z) < .018]; a = np.arctan2(w[:, 0], w[:, 1] - .575); r = np.hypot(w[:, 0], w[:, 1] - .575); return np.minimum(np.array([r[np.abs(np.angle(np.exp(1j * (a - t)))) < .16].max(initial=.10) for t in Kam.A]), .22)
Kam.C = np.array([przekroj(z) for z in Kam.Z])
for _ in range(3): Kam.C = (Kam.C + np.roll(Kam.C, 1, 1) + np.roll(Kam.C, -1, 1)) / 3; Kam.C[1:-1] = (Kam.C[1:-1] + Kam.C[:-2] + Kam.C[2:]) / 3
J = (0, .575, -.065)
# kapok dla psa: pomarańczowe panele z pianki, grafitowy grzbiet z uchwytem, wycięcia na łapy, taśmy ze sprzączkami i odblask
_na, _nz = 156, 104; _ka = np.linspace(-math.pi, math.pi, _na, endpoint=False); _kz = np.linspace(-.235, .155, _nz)
from scipy.ndimage import map_coordinates
_R = map_coordinates(Kam.C, np.meshgrid((_kz + .235) / .39 * 26, np.mod(_ka, 2 * math.pi) / (2 * math.pi) * 44, indexing='ij'), order=1, mode='grid-wrap'); _R[_kz > .14] = _R[np.argmax(_kz > .14) - 1]
_a, _zk = np.abs(_ka)[None].repeat(_nz, 0), _kz[:, None].repeat(_na, 1); _c = np.cos(_a); _g = lambda x, w: np.exp(-(x / w) ** 2)
_prz, _tyl = -.212 + .030 * np.clip(-_c, 0, 1), np.interp(_a, [0, 1.0, 1.9, 2.5, math.pi], [.142, .125, .070, .015, .0]); _otw = np.hypot((_a - 2.12) * .125, (_zk + .118) * .92) - .058      # otwory na przednie łapy
_d = np.minimum(np.minimum(_zk - _prz, _tyl - _zk), _otw); _TAS = (-.052, .052); _tas = np.min([np.abs(_zk - q) for q in _TAS], axis=0); _bok = (_a > .36) & (_a < 1.78)
_gr = np.where(_bok, .036, .014) * np.sqrt(1 - (1 - np.clip(_d / .030, 0, 1)) ** 2); _gr -= np.where(_bok, 1, 0) * .019 * np.maximum.reduce([_g(_a - .98, .055), _g(_a - .36, .06), _g(_a - 1.78, .06), _g(_tas, .013) * .75]) * np.clip(_d / .02, 0, 1)
_gr = np.where(_d < 0, np.maximum(-.022, _d * 1.2), _gr); _rk = _R + .012 + _gr
_K = np.where(_bok[..., None], np.array(POMK), np.array((.028, .030, .036))); _K = np.where((np.abs(_a - 1.42) < .050)[..., None] & _bok[..., None], (.86, .88, .90), _K); _K = np.where((_tas < .0125)[..., None], (.020, .021, .025), _K); _K = np.where((_d < .011)[..., None], (.016, .017, .020), _K)
for q, w, rq in [(.755, .0, .0145), (.630, -.0215, .0070), (.590, .0, .0074), (.630, .0215, .0070)]: _K = np.where((np.hypot((_a - q) * .155, (_zk - w) * (1 if rq < .01 else .80)) < rq)[..., None], (.95, .94, .90), _K)      # biała łapka na boku
_V = np.stack([_rk * np.sin(_ka)[None] - J[0], -(_zk - J[2]), _rk * np.cos(_ka)[None] + .575 - J[1]], -1).reshape(-1, 3); _F = [(i * _na + j, i * _na + (j + 1) % _na, (i + 1) * _na + (j + 1) % _na, (i + 1) * _na + j) for i in range(_nz - 1) for j in range(_na) if max(_d[i, j], _d[i + 1, j], _d[i, (j + 1) % _na], _d[i + 1, (j + 1) % _na]) > -.018]
_kol = _K.reshape(-1, 3); print('kamizelka', len(_V), len(_F), flush=True); _me = bpy.data.meshes.new('kam'); _me.from_pydata([tuple(v) for v in _V], [], [f[::-1] for f in _F]); obj(N_, 'cloth', _me, _kol)
# panel na piersi, dopasowany do przodu tułowia, zapinany na środku
_nx, _ny = 45, 27; _hx, _hy = np.linspace(-.125, .125, _nx), np.linspace(.455, .640, _ny); _prz_v = _v[(_v[:, 2] < -.05)]; _H = np.array([[_prz_v[np.hypot(_prz_v[:, 0] - x, _prz_v[:, 1] - y) < .022][:, 2].min(initial=.0) for x in _hx] for y in _hy])
_H[_H > -.06] = -.12; from scipy.ndimage import gaussian_filter
_H = gaussian_filter(_H, 1.6); _X, _Y = np.meshgrid(_hx, _hy); _e = np.minimum(.123 - np.abs(_X), .060 - .020 * (np.abs(_X) / .12) ** 2 - np.abs(_Y - .552 - .45 * _X ** 2 / .12)); _t = np.where(_e < 0, _e * 1.2, .028 * np.sqrt(1 - (1 - np.clip(_e / .024, 0, 1)) ** 2) - .014 * _g(np.abs(_X) - .052, .006) * np.clip(_e / .02, 0, 1)); _Zp = _H - .012 - _t
_Kp = np.where((_e < .010)[..., None] | (np.abs(_Y - .552) < .0115)[..., None], (.018, .019, .022), np.array(POMK)); lis(lambda v: _Kp.reshape(-1, 3), np.stack([_X - J[0], -(_Zp - J[2]), _Y - J[1]], -1).reshape(-1, 3), [(i * _nx + j, i * _nx + j + 1, (i + 1) * _nx + j + 1, (i + 1) * _nx + j)[::-1] for i in range(_ny - 1) for j in range(_nx - 1) if max(_e[i, j], _e[i + 1, j + 1], _e[i, j + 1], _e[i + 1, j]) > -.012])
_i0 = _ny // 2; cube(N_, 'rubber', (.012, .012, .014), (0, -(_Zp[_i0, _nx // 2] - J[2]) + .004, .552 - J[1]), (.052, .016, .034), .005); cube(N_, 'chrome', ALU, (0, -(_Zp[_i0, _nx // 2] - J[2]) + .013, .552 - J[1]), (.030, .003, .010), .001)
def _pk(a, z, od): i, j = int(np.argmin(np.abs(_kz - z))), int(np.argmin(np.abs(np.angle(np.exp(1j * (_ka - a)))))); r = _rk[i, j] + od; return (r * math.sin(a), -(z - J[2]), r * math.cos(a) + .575 - J[1])
for q in (-1, 1):      # szerokie taśmy łączą panel z bokami
    for dy, an in ((.022, 1.12), (-.024, 1.52)):
        jx = int(np.argmin(np.abs(_hx - q * .108))); jy = int(np.argmin(np.abs(_hy - .552 - dy))); p0 = np.array((_hx[jx], -(_Zp[jy, jx] - J[2]) - .004, _hy[jy] - J[1])); p1 = np.array(_pk(q * an, -.170, .004)); pm = (p0 + p1) / 2 + np.array((q * .022, .016, 0)); rura((.018, .019, .022), [tuple(p0), tuple(p0 * .3 + pm * .7), tuple(pm * .7 + p1 * .3), tuple(p1)], .0095, 'cloth', seg=8)
rura((.020, .021, .025), [_pk(a, -.206 + .012 * abs(a) / 1.9, .004) for a in np.linspace(-1.95, 1.95, 27)], .0125, 'cloth', seg=10)      # miękki kołnierz
for z in _TAS:
    rura((.020, .021, .025), [_pk(a, z, .001) for a in np.linspace(.30, 1.72, 13)], .0052, 'cloth', seg=6); rura((.020, .021, .025), [_pk(-a, z, .001) for a in np.linspace(.30, 1.72, 13)], .0052, 'cloth', seg=6)
    for q in (-1, 1):
        p = _pk(q * 1.60, z, .008); cube(N_, 'rubber', (.012, .012, .014), p, (.016, .034, .044), .005, (0, q * .05, 0)); cube(N_, 'chrome', ALU, (p[0] + q * .008, p[1], p[2]), (.004, .010, .026), .001)
for x in (-.017, .017): path(N_, 'cloth', (.020, .021, .025), [(x, *_pk(0, -.085, 0)[1:]), (x * .8, _pk(0, -.060, 0)[1], _pk(0, -.060, .042)[2]), (x * .8, _pk(0, .040, 0)[1], _pk(0, .040, .042)[2]), (x, *_pk(0, .066, 0)[1:])], .0075, 6)      # uchwyt do wyciągania z wody
rura(tuple(POMK), [(0, _pk(0, z, 0)[1], _pk(0, -.010, .044)[2]) for z in np.linspace(-.048, .028, 6)], .017, 'cloth', seg=12)
bm(N_, 'chrome', CZ_, lambda: O.primitive_torus_add(major_segments=18, minor_segments=8, major_radius=.013, minor_radius=.0028, location=_pk(0, .092, .010), rotation=(0, math.pi / 2, 0)))
bm(N_, 'glow', (.15, 1, .35), lambda: O.primitive_uv_sphere_add(segments=12, ring_count=8, radius=.010, location=_pk(0, .118, .006)))
# ================= ptaki =================
def ptak(cialo, glowa, k, kolC, kolG, dziob, szyja, sk=1, skrz=None, dz=1.):
    """tułów, szyja i głowa z jednej gładkiej bryły; k: skala"""
    def f_(P):
        P = P / k; X = P.copy(); X[..., 0] = np.abs(X[..., 0]); f = le(P, (0, -.01, .055), cialo); f = smin(f, cone(P, (0, -cialo[1] * .72, .07), (0, -cialo[1] * 1.18, .115), .045, .010, (1.3, 1, .6)), .05)
        f = smin(f, np.minimum.reduce([cone(P, a[:3], b[:3], a[3], b[3]) for a, b in zip(szyja, szyja[1:])]), .035)
        f = smin(f, le(P, glowa[:3], (glowa[3] * .92, glowa[3] * 1.12, glowa[3])), .02); f = smin(f, le(X, (cialo[0] * .82, -.035, .085), (.030, cialo[1] * .82, cialo[2] * .62)), .012); return f * k
    hz = (glowa[2] + glowa[3]) * k + .03; hy = max(glowa[1] + glowa[3], cialo[1]) * k + .04; sdf('cloth', f_, (-cialo[0] * k * 1.25 - .04, -cialo[1] * 1.3 * k - .04, -.10 * k), (cialo[0] * k * 1.25 + .04, hy, hz), .0085 * max(1, k * .62), lambda v: kolC(v / k), .42)
    gx, gy, gz, gr_ = [q * k for q in glowa]; sdf('leather', lambda P: np.minimum(le(P, (gx, gy + gr_ * (.9 + .45 * dz), gz - gr_ * .18 * dz), (gr_ * .42 * dz ** .4, gr_ * .72 * dz, gr_ * .20 * dz ** .7)), 9), (-gr_ * 1.3, gy, gz - gr_ * 1.4), (gr_ * 1.3, gy + gr_ * 2.6 * dz, gz + gr_), .0042 * max(1, k * .7), dziob, .6)
    for s in (-1, 1): bm(N_, 'rubber', (.012, .010, .008), lambda: O.primitive_uv_sphere_add(segments=12, ring_count=8, radius=gr_ * .17, location=(s * gr_ * .80, gy + gr_ * .46, gz + gr_ * .26)))
PUCH, PUCH2 = np.array((.93, .66, .10)), np.array((.34, .20, .065)); nowy('kaczatko', 1)
kaczK = lambda v: np.where((szum(v, 26, 2) > .9)[:, None] | ((v[:, 2] > .115) & (v[:, 1] < .02) & (np.abs(v[:, 0]) < .045))[:, None], PUCH2, PUCH) * (1 + .10 * szum(v, 90, 3))[:, None]
ptak((.078, .112, .066), (0, .100, .175, .050), 1.25, kaczK, None, (.80, .30, .05), [(0, .055, .085, .050), (0, .092, .150, .036)])
nowy('kaczka', 1); BRA, BRC = np.array((.30, .20, .12)), np.array((.12, .075, .045))
def kaczD(v): c = np.where((szum(v * [1, .7, 1], 105, 5) > .1)[:, None], BRA, BRC); g = (v[:, 2] > .14) & (v[:, 1] > .04); c[g] = BRA * 1.15; c[(np.abs(v[:, 0]) > .071) & (np.abs(v[:, 1] + .075) < .011) & (v[:, 2] > .05) & (v[:, 2] < .10)] = (.03, .05, .22); return c
ptak((.082, .150, .072), (0, .150, .215, .040), 1.9, kaczD, None, (.62, .30, .06), [(0, .085, .085, .046), (0, .128, .165, .028)])
nowy('labedz', 2); LAB = np.array((.90, .90, .88))
def labK(v): c = np.tile(LAB, (len(v), 1)) * (1 - .10 * np.clip(szum(v * [1, .5, 1], 50, 8), 0, 1))[:, None]; g = (v[:, 1] > .185) & (v[:, 2] > .30); c[g & (np.abs(v[:, 0]) < .016) & (v[:, 1] > .243)] = (.02, .02, .02); return c
def splajn(Q, n=7): Q = np.array(Q, float); Q = np.vstack([2 * Q[0] - Q[1], Q, 2 * Q[-1] - Q[-2]]); return [tuple(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3)) for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]) for u in np.linspace(0, 1, n, endpoint=False)] + [tuple(Q[-2])]
ptak((.095, .170, .082), (0, .222, .372, .028), 3.6, labK, None, (.88, .27, .03), splajn([(0, .080, .070, .050), (0, .150, .125, .034), (0, .172, .190, .024), (0, .146, .270, .0195), (0, .150, .345, .0185), (0, .190, .384, .019), (0, .218, .374, .021)]), dz=1.75)
nowy('labedzL', 2)      # w locie szyja wyciągnięta do przodu, nogi schowane pod ogonem
def labL(v): c = np.tile(LAB, (len(v), 1)) * (1 - .10 * np.clip(szum(v * [1, .5, 1], 50, 8), 0, 1))[:, None]; c[(v[:, 1] > .452) & (np.abs(v[:, 0]) < .016)] = (.02, .02, .02); return c
ptak((.090, .180, .074), (0, .432, .128, .027), 3.6, labL, None, (.88, .27, .03), splajn([(0, .080, .065, .050), (0, .165, .085, .034), (0, .250, .098, .023), (0, .340, .112, .019), (0, .425, .126, .021)]), dz=1.75)
for s, n in ((-1, 'skrzL'), (1, 'skrzP')):      # rozłożone skrzydło; zero w barku
    nowy(n, 1.4); V, F, C = [], [], []; nu = 15
    for w in (0, 1):
        for i in range(nu):
            u = i / (nu - 1); L_ = .46 * (1 - .55 * u ** 2.2) + (.05 * math.sin(u * 40) * u)
            for j in range(7): q = j / 6; V.append((s * (u * 1.12), .10 + .10 * math.sin(u * 2.4) - q * L_, .05 * math.sin(math.pi * min(1, u * 1.1)) + .035 * (1 - q) * math.sin(q * 3) * 2 + (.012 if w else -.012) * (1 - q * .7)))
    for w in (0, 1):
        for i in range(nu - 1):
            for j in range(6): a = w * nu * 7 + i * 7 + j; f = (a, a + 7, a + 8, a + 1); F.append(f if (w == 1) == (s < 0) else f[::-1])
    lis(LAB, V, F)
# ================= sum olbrzym: łeb, cztery człony tułowia i ogon; zero każdego członu leży w przednim stawie =================
SUM, BRZ = np.array((.060, .066, .050)), np.array((.42, .39, .30)); SR = [.50, .54, .47, .36, .24, .13]; SD = [0, .95, 1.75, 2.50, 3.15, 3.70]      # promień i położenie stawów (w głąb ciała, −Y)
def sumK(v): m = szum(v * [1, .7, 1], 9, 4) * .5 + szum(v, 24, 6) * .3; c = SUM * (1 + .55 * m)[:, None]; b = np.clip((-v[:, 2] - .10) / .16, 0, 1)[:, None]; return np.clip(c * (1 - b) + BRZ * (1 + .25 * m)[:, None] * b, .01, 1)
nowy('sumG', 2)
def _g_(P):
    X = P.copy(); X[..., 0] = np.abs(X[..., 0]); f = smin(le(P, (0, .10, .0), (.56, .72, .34)), le(P, (0, -.28, .03), (.52, .60, .46)), .20); f = smin(f, le(P, (0, .62, -.02), (.50, .30, .20)), .16)
    pas = np.maximum(np.abs(P[..., 2] + .055 + .06 * np.cos(P[..., 0] * 3)) - .040, .34 - P[..., 1]); f = -smin(-f, pas, .03); f = smin(f, cone(X, (0, .78, .028), (.44, .48, -.02), .045, .045), .03)      # paszcza z mięsistą wargą
    return smin(f, le(X, (.40, .42, .20), (.085, .085, .080)), .05)
sdf('leather', _g_, (-.68, -.95, -.55), (.68, 1.05, .58), .034, sumK, .45)
for s in (-1, 1):
    bm(N_, 'glow', (.95, .75, .10), lambda: O.primitive_uv_sphere_add(segments=14, ring_count=10, radius=.052, location=(s * .435, .45, .235))); bm(N_, 'rubber', (.005, .005, .005), lambda: O.primitive_uv_sphere_add(segments=12, ring_count=8, radius=.030, location=(s * .463, .465, .245)))
    rura(tuple(SUM * 1.6), [(s * .42, .66, .06), (s * .72, .95, .22), (s * 1.02, .85, .20), (s * 1.30, .40, .02), (s * 1.42, -.15, -.10)], [.038, .032, .025, .017, .006], 'leather', seg=8)      # długie wąsy
    rura(tuple(BRZ), [(s * .18, .68, -.18), (s * .22, .82, -.36), (s * .27, .74, -.50)], [.022, .016, .005], 'leather', seg=7)
    V = [(s * .50, -.38, -.12), (s * 1.02, -.58, -.24), (s * 1.10, -.86, -.27), (s * .82, -.98, -.24), (s * .50, -.72, -.14)]; lis(tuple(SUM * 1.3), V + [(x, y, z - .03) for x, y, z in V], [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5)] + [(k, k + 5, (k + 1) % 5 + 5, (k + 1) % 5) for k in range(5)], 'leather')
for i in range(1, 6):
    nowy(f'sum{i}', 2); L_ = (SD[i + 1] if i < 5 else 4.5) - SD[i]; r0, r1 = SR[i], SR[i + 1] if i < 5 else .03
    m = 9; P_ = [(0, .10 - (L_ + .16) * k / m, 0) for k in range(m + 1)]; R_ = [r0 + (r1 - r0) * k / m for k in range(m + 1)]; o = rura(sumK, P_, R_, 'leather', seg=22); me = o.data; vv = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', vv); vv = vv.reshape(-1, 3); vv[:, 0] *= .86 - .22 * (i / 5); vv[:, 2] *= .98; me.vertices.foreach_set('co', vv.ravel())
    pl = [(0, .05, -r0 * .9), (0, -L_, -r1 * .9), (0, -L_ - .05, -r1 * .9 - .17), (0, 0, -r0 * .9 - .19)] if i > 1 else [(0, -.25, r0 * .9), (0, -.42, r0 + .26), (0, -.58, r0 + .20), (0, -.52, r0 * .82)]
    lis(tuple(SUM * 1.4), [(x + d, y, z) for d in (-.012, .012) for x, y, z in pl], [(0, 1, 2, 3), (7, 6, 5, 4)] + [(k, k + 4, (k + 1) % 4 + 4, (k + 1) % 4) for k in range(4)], 'leather')
    if i == 5: O5 = [(0, -.45, 0), (0, -.72, .30), (0, -1.02, .27), (0, -1.12, 0), (0, -1.02, -.27), (0, -.72, -.30)]; lis(tuple(SUM * 1.5), [(d, y, z) for d in (-.014, .014) for _, y, z in O5], [tuple(range(6)), tuple(range(11, 5, -1))] + [(k, k + 6, (k + 1) % 6 + 6, (k + 1) % 6) for k in range(6)], 'leather')
# szczupak wyskakujący z wody
RYB1, RYB2, PLET = np.array((.42, .25, .045)), np.array((.86, .68, .32)), np.array((.62, .13, .035))
def rybK(v):
    y, z = v[:, 1], v[:, 2]; g = np.clip((z + .035) / .12, 0, 1)[:, None]; w = np.floor(z / .021); u = (y / .026 + (w % 2) * .5) % 1 - .5; l = (z / .021) % 1 - .5; br = np.clip((np.hypot(u, l * .8) - .28) * 5, 0, 1) * (y < .215); c = RYB2 * (1 - g) + RYB1 * (.42 + .58 * (1 - g)) * g      # złota łuska, ciemny grzbiet, jasny brzuch
    c = c * (1 - .50 * br)[:, None]; sk = (np.abs(np.hypot((y - .245) * 1.0, z * .75) - .062) < .006) & (y < .245); c = np.where(sk[:, None], c * .35, c); return np.where(((y > .375) & (z < .0) & (z > -.022))[:, None], (.10, .035, .025), c)
def ryb_(P): f = smin(le(P, (0, .05, -.004), (.066, .30, .125)), le(P, (0, .27, -.010), (.056, .13, .078)), .05); return smin(f, cone(P, (0, -.10, .0), (0, -.36, .004), .070, .024, (.62, 1, 1.05)), .06)
def pletwa(pts, gr=.0045, col=PLET): n = len(pts); lis(lambda v: np.where((np.sin(v[:, 1] * 190 + v[:, 2] * 60) > .3)[:, None], col, col * .55), [(x + d, y, z) for d in (-gr, gr) for x, y, z in pts], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(k, k + n, (k + 1) % n + n, (k + 1) % n) for k in range(n)], 'leather')
nowy('ryba', 1); sdf('leather', lambda P: np.maximum(ryb_(P), -.075 - P[..., 1]), (-.10, -.10, -.17), (.10, .43, .16), .0078, rybK, .7)
pletwa([(0, .13, .105), (0, .10, .205), (0, .045, .215), (0, -.02, .178), (0, -.09, .150), (0, -.085, .09)], col=PLET * .6); [pletwa([(s * .048, .16, -.075), (s * .085, .10, -.145), (s * .088, .05, -.150), (s * .052, .10, -.085)]) for s in (-1, 1)]; [pletwa([(s * .030, -.01, -.108), (s * .060, -.055, -.180), (s * .055, -.09, -.170), (s * .030, -.05, -.105)]) for s in (-1, 1)]
for s in (-1, 1): bm(N_, 'chrome', (.85, .62, .12), lambda: O.primitive_uv_sphere_add(segments=14, ring_count=10, radius=.0175, location=(s * .043, .312, .022))); bm(N_, 'rubber', (.004, .004, .004), lambda: O.primitive_uv_sphere_add(segments=12, ring_count=8, radius=.0105, location=(s * .0555, .315, .023)))
nowy('rybaO', 1); sdf('leather', lambda P: np.maximum(ryb_(P + np.array([0, -.03, 0], np.float32)), P[..., 1] - .045), (-.10, -.42, -.17), (.10, .08, .16), .0078, lambda v: rybK(v + np.array([0, -.03, 0])), .7)      # ogon ze stawem w połowie ciała
pletwa([(0, -.30, .022), (0, -.40, .105), (0, -.52, .175), (0, -.485, .075), (0, -.445, .004), (0, -.485, -.070), (0, -.52, -.165), (0, -.40, -.095), (0, -.30, -.018)]); pletwa([(0, -.10, -.090), (0, -.17, -.160), (0, -.21, -.150), (0, -.20, -.060)])
nowy('galaz', 2); _rg = random.Random(5); rura(KOR, [(0, -.75, 0), (.04, -.3, .03), (-.02, .2, .02), (.05, .70, .05)], [.050, .045, .034, .014], 'leather', seg=8)      # gałąź z liśćmi krążąca w wirze
for y, s in ((-.25, 1), (.10, -1), (.38, 1)): rura(KOR, [(0, y, .02), (s * .22, y + .16, .10), (s * .42, y + .36, .06)], [.022, .016, .006], 'leather', seg=6); [lis(LISC, [(s * (.12 + k * .06), y + .06 + k * .06, .10), (s * (.12 + k * .06) + .085, y + .14 + k * .06, .15 - .02 * k), (s * (.17 + k * .06), y + .30 + k * .06, .10), (s * (.12 + k * .06) - .075, y + .16 + k * .06, .07)], [(0, 1, 2, 3), (3, 2, 1, 0)], 'cloth') for k in range(5)]
# ================= skały: mokry granit z porostem i ciemnym pasem przy wodzie =================
def skala(n, r, seed, sc_):
    nowy(n, max(r) + 1.2)
    def f_(P):
        f = le(P, (0, 0, sc_), r) + .11 * min(r) * szum(P.reshape(-1, 3), 1.9 / min(r), seed).reshape(P.shape[:-1]) + .10 * min(r) * szum(P.reshape(-1, 3), 4.6 / min(r), seed + 1).reshape(P.shape[:-1]) + .10 * min(r) * np.clip(1 - np.abs(szum(P.reshape(-1, 3), 2.4, seed + 11).reshape(P.shape[:-1])) / .16, 0, 1); rr = np.random.default_rng(seed + 5)
        for _ in range(15): d = rr.normal(size=3); d[2] = abs(d[2]) * .8; d /= np.linalg.norm(d); f = np.maximum(f, (P @ d.astype(np.float32)) - (np.abs(d) @ np.array(r)) * rr.uniform(.58, .88) - d[2] * sc_)      # ścięte lica
        return f
    def k_(v): m = szum(v, 5, seed + 2) * .5 + szum(v, 19, seed + 3) * .5; r_ = np.abs(szum(v, 2.4, seed + 11)); c = np.array((.175, .165, .15)) * (1 + .75 * m)[:, None] * (.42 + .58 * np.clip(r_ / .16, 0, 1))[:, None]; c = np.where((szum(v, 3.2, seed + 9) + v[:, 2] * .5 > 1.35)[:, None], np.array((.12, .14, .045)) * (1 + .3 * m)[:, None], c); w = np.clip((.62 - v[:, 2]) / .34, 0, 1)[:, None]; return c * (1 - w) + np.array((.026, .029, .022)) * w
    sdf('leather', f_, tuple(-q * 1.25 for q in r[:2]) + (-.7,), tuple(q * 1.25 for q in r[:2]) + (r[2] * 1.3 + sc_,), min(r) * .050, k_, .34)
skala('skala1', (1.35, 1.10, 1.15), 3, .05); skala('skala2', (.95, 1.25, .75), 21, .02); skala('skala3', (2.1, 1.6, 1.75), 44, .15)
# ================= drewno: kłoda, wierzba, tama =================
def pien(a, b, r0, r1, seed, n=14, kr=.0, sek=True):
    rr = random.Random(seed); a, b = Vector(a), Vector(b); L_ = (b - a).length; pt = [a.lerp(b, i / n) + Vector((rr.uniform(-1, 1), rr.uniform(-1, 1), rr.uniform(-1, 1))) * r0 * .16 + Vector((0, 0, kr * math.sin(math.pi * i / n))) for i in range(n + 1)]; R_ = [r0 + (r1 - r0) * i / n + rr.uniform(-.05, .05) * r0 for i in range(n + 1)]
    o = rura(lambda v: np.clip(np.array(KOR) * (1.25 + .55 * szum(v * [1, 1, 1], 14 / r0 * .16, seed) + .35 * szum(v, 40, seed + 1))[:, None], .015, .6), pt, R_, 'leather', seg=16); me = o.data; vv = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', vv); vv = vv.reshape(-1, 3); ax = np.array((b - a).normalized()); q = (vv - np.array(a)); q -= (q @ ax)[:, None] * ax; ln = np.linalg.norm(q, axis=1, keepdims=True) + 1e-6; vv += q / ln * r0 * .09 * np.sin(np.arctan2(q @ np.array(Vector(ax).orthogonal().normalized()), q @ np.array(Vector(ax).cross(Vector(ax).orthogonal().normalized()))) * 9 + seed)[:, None]; me.vertices.foreach_set('co', vv.astype(np.float32).ravel())
    if sek:
        for p, d, r_ in ((pt[0], pt[0] - pt[1], R_[0]), (pt[-1], pt[-1] - pt[-2], R_[-1])): d = d.normalized(); [cyl(N_, 'cloth', c, tuple(p - d * .02), tuple(p + d * h_), r_ * q_, 0, 16) for q_, h_, c in ((.90, .012, (.50, .36, .20)), (.66, .016, (.42, .29, .15)), (.40, .020, (.52, .38, .21)), (.16, .024, (.34, .22, .12)))]
    return pt, R_
nowy('kloda', 3.4); pien((-2.6, 0, .06), (2.6, .05, .10), .34, .27, 5); [pien((x, y, .28), (x + dx, y + dy, .28 + dz), .075, .035, i + 9, 4) for i, (x, y, dx, dy, dz) in enumerate(((-1.2, .05, -.35, .15, .55), (.7, -.05, .30, -.30, .42), (1.7, .05, .12, .42, .30)))]; bm(N_, 'cloth', (.10, .19, .035), lambda: O.primitive_uv_sphere_add(segments=16, ring_count=8, radius=.34, location=(-.35, .02, .235)))
WSZ[-1].data.transform(T_((-.35, .02, .30)) @ Matrix.Diagonal((1.7, .75, .35, 1)) @ T_((.35, -.02, -.235)))
nowy('wierzba', 9)      # pień leży od brzegu (−X) nad wodą; pod koroną da się przepłynąć schylonym
pien((-7.5, 0, .42), (6.6, .5, -.38), .52, .24, 7, 20, .35); GAL = [((-1, .1, 1.6), (.6, 2.6, 2.7)), ((1.6, .2, 1.9), (3.2, -2.3, 2.9)), ((3.2, .3, 2.0), (5.2, 2.4, 3.0)), ((4.6, .4, 2.0), (7.2, -1.3, 2.7)), ((6.2, .5, 1.95), (8.6, 1.3, 2.4)), ((0, .1, 1.8), (.4, -.9, 3.5)), ((2.6, .2, 2.0), (3.4, .9, 3.7))]
GAL = [((a[0], a[1], .02 - a[0] * .057), (b[0], b[1], b[2] - 1.35)) for a, b in GAL]
for i, (a, b) in enumerate(GAL): pien(a, b, .13, .05, 30 + i, 6, .2, False)
_V, _F, _C = [], [], []; rr = random.Random(4)
for a, b in GAL + [((3, .3, .5), (6.6, .5, .6))]:
    for _ in range(46):
        q = Vector(a).lerp(Vector(b), rr.uniform(.35, 1.05)) + Vector((rr.uniform(-.5, .5), rr.uniform(-.5, .5), rr.uniform(-.1, .35))); L_ = max(.3, min(q.z - .02, rr.uniform(.8, 2.1))); dx, dy = rr.uniform(-.3, .3), rr.uniform(-.3, .3); u = rr.uniform(0, 6.28); n = max(3, int(L_ / .13))
        for k in range(n):      # zwisająca witka z wąskimi listkami
            t = k / n; c = q + Vector((dx * t, dy * t, -L_ * t)); w = u + k * 2.4; d = Vector((math.cos(w), math.sin(w), -.9)).normalized(); s = Vector((-math.sin(w), math.cos(w), 0)) * .042; l = .27; i0 = len(_V); _V += [c - s, c + s, c + d * l * .55 + s * .9, c + d * l, c + d * l * .55 - s * .9]; _F.append((i0, i0 + 1, i0 + 2, i0 + 3, i0 + 4)); g = rr.uniform(.7, 1.35); _C += [(LISC[0] * g * 1.9, LISC[1] * g * 1.6, LISC[2] * g * 1.3)] * 5
lis(np.array(_C), _V, _F)
nowy('tama', 9)      # odcinek 12 m: gałęzie i błoto, w środku zjazd z desek nad tamą
rr = random.Random(9); sdf('leather', lambda P: smin(cone(P, (-6.2, .2, -.12), (-1.9, 0, .10), .42, .55, (1, 1.5, 1)), np.minimum(cone(P, (1.9, 0, .10), (6.2, .2, -.12), .55, .42, (1, 1.5, 1)), cone(P, (-2.2, .5, -.25), (2.2, .5, -.25), .5, .5, (1, 1.6, 1))), .1) + .05 * szum(P.reshape(-1, 3), 5, 2).reshape(P.shape[:-1]), (-7, -1.4, -.5), (7, 1.8, .95), .09, lambda v: np.array((.115, .085, .058)) * (1 + .35 * szum(v, 12, 7))[:, None], .4)
for i in range(120):
    x = rr.uniform(-6.6, 6.6); 
    if abs(x) < 1.8: continue
    a = rr.uniform(0, 3.14); L_ = rr.uniform(.8, 2.4); p = Vector((x, rr.uniform(-.75, .85), rr.uniform(.05, .72 - abs(x) * .035))); d = Vector((math.cos(a), math.sin(a) * .8, rr.uniform(-.25, .32))).normalized() * L_ / 2; c = rr.choice(((.16, .11, .07), (.24, .17, .10), (.42, .32, .20), (.12, .085, .06))); cyl(N_, 'leather', c, tuple(p - d), tuple(p + d), rr.uniform(.022, .06), 0, 7)
for k in range(8): x = -1.55 + k * .443; cube(N_, 'cloth', tuple(np.array(DR_) * rr.uniform(.8, 1.25)), (x, -.95, .36), (.425, 3.3, .05), .008, (.30, 0, 0))      # deski najazdu
for s in (-1, 1): pien((s * 1.75, -2.3, -.35), (s * 1.75, .9, .82), .12, .10, 60 + s, 6); lampka(N_, s * 1.75, .95, 1.02, POM, .07)
for y, z in ((-1.9, .02), (.3, .70)): pien((-1.9, y, z), (1.9, y, z), .08, .08, int(y * 10) + 80, 5)
nowy('zeremie', 5); sdf('leather', lambda P: le(P, (0, 0, -.2), (2.6, 2.3, 1.75)) + .10 * szum(P.reshape(-1, 3), 3, 12).reshape(P.shape[:-1]), (-3, -2.8, -.3), (3, 2.8, 1.8), .10, lambda v: np.array((.115, .085, .058)) * (1 + .35 * szum(v, 9, 7))[:, None], .4)
for i in range(150): a = rr.uniform(0, 6.283); h_ = rr.uniform(.05, .95); r = math.sqrt(1 - h_ ** 2); p = Vector((2.6 * r * math.cos(a), 2.3 * r * math.sin(a), 1.75 * h_ - .16)); d = Vector((-math.sin(a) + rr.uniform(-.8, .8), math.cos(a) + rr.uniform(-.8, .8), rr.uniform(-.5, .5))).normalized() * rr.uniform(.5, 1.3); cyl(N_, 'leather', rr.choice(((.16, .11, .07), (.24, .17, .10), (.44, .34, .21))), tuple(p - d), tuple(p + d), rr.uniform(.02, .055), 0, 7)
nowy('bobr', 1); BOB = np.array((.155, .085, .042)); sdf('cloth', lambda P: smin(smin(le(P, (0, -.05, .10), (.17, .30, .17)), le(P, (0, .28, .18), (.115, .15, .115)), .08), np.minimum(le(P, (.085, .22, .275), (.028, .016, .030)), le(P, (-.085, .22, .275), (.028, .016, .030))), .012), (-.25, -.42, -.12), (.25, .50, .36), .016, lambda v: BOB * (1 + .25 * szum(v * [1, .4, 1], 60, 3))[:, None], .5)
sdf('rubber', lambda P: np.minimum(le(P, (0, -.52, .02), (.095, .24, .018)), le(P, (0, .425, .20), (.035, .022, .024))), (-.12, -.8, -.03), (.12, .48, .26), .0085, (.035, .030, .028), .5); cube(N_, 'cloth', (.85, .60, .22), (0, .425, .145), (.036, .012, .04), .004)
for s in (-1, 1): bm(N_, 'rubber', (.008, .008, .008), lambda: O.primitive_uv_sphere_add(segments=10, ring_count=8, radius=.016, location=(s * .082, .345, .225)))
# ================= boje =================
def boja(n, kol, sw):
    nowy(n, 1.2); prf = [(.0, -.22), (.30, -.20), (.44, -.05), (.46, .10), (.40, .22), (.20, .34), (.13, .42), (.10, 1.55), (.0, 1.58)]; seg = 28; V = [(r * math.cos(t), r * math.sin(t), z) for r, z in prf for t in np.linspace(0, 2 * math.pi, seg, endpoint=False)]; F = [(i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k) for i in range(len(prf) - 1) for k in range(seg)]
    v = np.array(V); c = np.tile(kol, (len(v), 1)); c[(v[:, 2] > .55) & (v[:, 2] < 1.4)] = kol; c[v[:, 2] > 1.2] = BIE; lis(c, V, F, 'paint'); torus(N_, 'rubber', GUM2, (0, 0, .04), .465, .035, 'Z', 36, 10); torus(N_, 'glow', sw, (0, 0, .27), .33, .020, 'Z', 40, 8); torus(N_, 'glow', sw, (0, 0, 1.18), .125, .016, 'Z', 28, 8); bm(N_, 'glow', sw, lambda: O.primitive_uv_sphere_add(segments=18, ring_count=12, radius=.115, location=(0, 0, 1.68)))
    for a in range(4): t = a * math.pi / 2; path(N_, 'chrome', ALU, [(.13 * math.cos(t), .13 * math.sin(t), 1.54), (.17 * math.cos(t), .17 * math.sin(t), 1.68), (.05 * math.cos(t), .05 * math.sin(t), 1.84)], .008, 3)
boja('bojaL', (.03, .42, .10), CY); boja('bojaP', (.66, .03, .03), MA)
nowy('wianek', 1); rr = random.Random(2)      # wianek ze świeczką, jak w noc świętojańską
for i in range(46): a = i / 46 * 6.283 + rr.uniform(-.05, .05); r = .27 + rr.uniform(-.035, .035); d = a + 1.57 + rr.uniform(-.7, .7); l = .13; p = Vector((r * math.cos(a), r * math.sin(a), .03 + rr.uniform(0, .03))); q = Vector((math.cos(d), math.sin(d), rr.uniform(.1, .7))).normalized(); s = Vector((-math.sin(d), math.cos(d), 0)) * .026; lis(tuple(np.array(LISC) * rr.uniform(.8, 1.7)), [p, p + q * l * .5 + s, p + q * l, p + q * l * .5 - s], [(0, 1, 2, 3)])
for i in range(17):
    a = i / 17 * 6.283; r = .27; c = [(.88, .10, .12), (.92, .92, .88), (.14, .22, .75), (.95, .72, .08)][i % 4]; p = Vector((r * math.cos(a), r * math.sin(a), .085))
    for k in range(7): t = k / 7 * 6.283; d = Vector((math.cos(t), math.sin(t), .35)); s = Vector((-math.sin(t), math.cos(t), 0)) * .016; lis(c, [p, p + d * .03 + s, p + d * .055, p + d * .03 - s], [(0, 1, 2, 3)])
    bm(N_, 'cloth', (.85, .60, .08), lambda: O.primitive_uv_sphere_add(segments=8, ring_count=6, radius=.013, location=tuple(p + Vector((0, 0, .012)))))
cyl(N_, 'cloth', (.24, .16, .09), (0, 0, .0), (0, 0, .035), .215, .006, 20); cyl(N_, 'cloth', (.90, .86, .74), (0, 0, .035), (0, 0, .17), .045, .008, 16); bm(N_, 'glow', (1, .50, .12), lambda: O.primitive_uv_sphere_add(segments=12, ring_count=10, radius=.030, location=(0, 0, .225))); WSZ[-1].data.transform(T_((0, 0, .225)) @ Matrix.Diagonal((.75, .75, 1.9, 1)) @ T_((0, 0, -.225)))
nowy('grazel', 2.4); rr = random.Random(6)      # płat grążeli: liście na wodzie i żółte kwiaty
for i in range(34):
    r = 1.7 * math.sqrt(rr.random()); a = rr.uniform(0, 6.283); c = Vector((r * math.cos(a), r * math.sin(a), .012 + rr.uniform(0, .022))); R0 = rr.uniform(.15, .27); u = rr.uniform(0, 6.283); n = 15; V = [c] + [c + Vector((math.cos(u + .22 + t * 5.84) * R0, math.sin(u + .22 + t * 5.84) * R0 * 1.12, .012 * math.sin(t * 19 + i))) for t in np.linspace(0, 1, n)]; g = rr.uniform(.75, 1.4); lis(np.array([(LISC[0] * g * .8, LISC[1] * g * 1.1, LISC[2] * g)] + [(LISC[0] * g * 1.25, LISC[1] * g * .9, LISC[2] * g * .9)] * n), V, [(0, k + 1, k + 2) for k in range(n - 1)], 'leather')
for i in range(6):
    r = 1.4 * math.sqrt(rr.random()); a = rr.uniform(0, 6.283); c = Vector((r * math.cos(a), r * math.sin(a), .10)); cyl(N_, 'cloth', LISC, (c.x, c.y, 0), tuple(c), .012, 0, 6)
    for k in range(5): t = k / 5 * 6.283; bm(N_, 'cloth', (.95, .66, .02), lambda: O.primitive_uv_sphere_add(segments=10, ring_count=6, radius=.032, location=(c.x + .028 * math.cos(t), c.y + .028 * math.sin(t), c.z + .015)))
# ================= rzeczy do zbierania i meta =================
nowy('lata', 1)      # łatka do dziurawej komory: gumowy krążek z krzyżem
cyl(N_, 'rubber', (.70, .05, .04), (0, -.035, 0), (0, .035, 0), .30, .02, 36); [cube(N_, 'glow', (.25, 1, .40), (0, q * .040, 0), s_, .004) for q in (-1, 1) for s_ in ((.34, .012, .10), (.10, .012, .34))]; obw_ = [(.35 * math.cos(t), 0, .35 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 40, endpoint=False)]; rura((.25, 1, .40), obw_, .018, 'glow', zamk=True, seg=6)
nowy('butla', 1); cyl(N_, 'paint', (.06, .30, .75), (0, 0, -.24), (0, 0, .18), .115, .05, 26); cyl(N_, 'chrome', ALU, (0, 0, .18), (0, 0, .27), .035, .006, 14); cyl(N_, 'chrome', GUN, (-.07, 0, .29), (.07, 0, .29), .024, .006, 12); torus(N_, 'glow', CY, (0, 0, .02), .118, .012, 'Z', 32, 6); torus(N_, 'glow', CY, (0, 0, -.12), .118, .012, 'Z', 32, 6)
nowy('strzalka', 2)      # prąd: trzy strzałki na wodzie, kto na nie wpłynie, ten przyspiesza
for i in range(3): plyta(N_, 'glow', CY, [(-1.15, -.45), (0, .45), (1.15, -.45), (1.15, .02), (0, .92), (-1.15, .02)], .03, T_((0, -1.3 + i * 1.25, .06)), 0)
nowy('meta', 8); HM, WM = 5.6, 7.2
luk = [(WM * math.cos(t), 0, .15 + HM * math.sin(t) ** .72) for t in np.linspace(0, math.pi, 41)]; rura(lambda v: np.where((np.floor(np.arctan2(v[:, 2], v[:, 0]) / math.pi * 22).astype(int) % 2 == 0)[:, None], GUM, BIE), luk, .55, 'paint', seg=22)
for s in (-1, 1): [rura(GUM2, [(s * WM + q, y, .12) for y in np.linspace(-1.5, 1.5, 7)], [.26, .34, .36, .36, .36, .34, .26], 'rubber', seg=16) for q in (-.5, .5)]
for q in (-1, 1): cube(N_, 'cloth', GUM2, (0, q * .58, HM + .05), (5.4, .05, 1.15), .02); tekst(N_, 'glow', 'META', T_((0, q * .612, HM + .05)) @ Matrix.Rotation(math.pi if q > 0 else 0, 4, 'Z') @ Rx(math.pi / 2), 1.05, POM)
rura(CY, [(x * .905, 0, .15 + (z - .15) * .885) for x, _, z in luk], .03, 'glow', seg=6)
for n in K_: K_[n] = (K_[n][0], 0, 4)      # z dala od podłoża, na którym liczy się cień w zakamarkach
_f = _q[_q.index('for o in WSZ: o.data.transform'):].replace("'bieg-mesh.json'", "'splyw-mesh.json'").replace("'bieg.json'", "'splyw.json'").replace("f'bieg{i}.png'", "f'splyw{i}.png'")
_i = _f.index('_e = kadry('); KAD = [('ponton', 6.5, .3), ('kamizelka', 1.6, 0), ('kaczatko', 1.2, .1), ('labedz', 5, .6), ('sumG', 6, 0), ('skala1', 7, .5), ('wierzba', 24, 1.5), ('tama', 20, .4), ('zeremie', 11, .6), ('bojaL', 5, .8), ('wianek', 1.8, .1), ('grazel', 7, 0), ('meta', 24, 3), ('kloda', 9, .3), ('kaczka', 2.2, .2), ('ryba', 1.5, 0), ('rybaO', 1.5, 0), ('galaz', 3, 0), ('bobr', 2.4, .1), ('lata', 2.2, 0)]
_f = _f[:_i] + "_e = kadry(_e, [((K_[q][0] + d * .55, -d * .75, d * .38 + z + 4), (K_[q][0], 0, z + 4), 40) for q, d, z in KAD])\n" + _f[_f.index('\n', _i) + 1:]
exec(_f.replace('exec(_e)', "exec(_e.replace('samples = 48', 'samples = 24'))"))
# witki wierzby: wypalone zacienienie robi z gęstych listków czerń, więc dostają światło z góry jak korona drzewa
_d = json.load(open(f'{A}/splyw.json')); _m = json.load(open(f'{A}/splyw-mesh.json')); _b = bytearray(base64.b64decode(_m[0]))
for p in _d['parts']:
    if p['node'] == 'wierzba' and p['mat'] == 'cloth':
        n = p['verts']; k = (p['offset'] + n * 6 + 3) & ~3; nr = np.frombuffer(_b, np.int8, n * 3, k).reshape(-1, 3).astype(float); nr[:, 1] = np.abs(nr[:, 1]) * .5 + 90; nr *= 126 / np.linalg.norm(nr, axis=1)[:, None]; _b[k:k + n * 3] = nr.astype(np.int8).tobytes(); k = (k + n * 3 + 3) & ~3; c = np.frombuffer(_b, np.uint8, n * 4, k).reshape(-1, 4).copy(); print('listki', c.mean(0)); c[:, 3] = np.maximum(c[:, 3], 215); _b[k:k + n * 4] = c.tobytes()
_m[0] = base64.b64encode(bytes(_b)).decode(); json.dump(_m, open(f'{A}/splyw-mesh.json', 'w'))
# ptaki, grążele i boje szlaku dla zwykłej mapy: ten sam model, osobny, mały plik
_h, _o = [], bytearray()
for p in _d['parts']:
    if p['node'] not in ('labedz', 'labedzL', 'skrzL', 'skrzP', 'kaczka', 'kaczatko', 'grazel', 'bojaL', 'bojaP'): continue
    k = p['offset']; e = (((k + p['verts'] * 6 + 3) & ~3) + p['verts'] * 3 + 3 & ~3) + p['verts'] * 4 + p['idx'] * 2
    while len(_o) % 4: _o.append(0)
    _h.append({**p, 'offset': len(_o)}); _o += _b[k:e]
json.dump(dict(parts=_h, pivots={k: v for k, v in _d['pivots'].items() if any(q['node'] == k for q in _h)}), open(f'{A}/narew.json', 'w')); json.dump([base64.b64encode(bytes(_o)).decode()], open(f'{A}/narew-mesh.json', 'w')); print('narew', len(_o) // 1024, 'KB')
