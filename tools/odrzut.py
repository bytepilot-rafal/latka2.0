"""Trzecia postać pojazdu: odrzutowiec. Teleskopowy nos z sondą, kanardy, otwarty kokpit wokół motoru, skrzydła składane w trzech segmentach z klapami i lotkami, stateczniki V,
dwie gondole silników (wentylatorami stają się tylne koła), środkowy silnik rakietowy, brzuch z płytkami termicznymi, hamulce aerodynamiczne i podwozie.
Użycie: python odrzut.py <fonty> <web/assets> <roboczy> [--preview]; zmienna AO_PROBKI ustawia dokładność wypalania cienia.
Każda część leży tu w pozycji rozłożonej, jej punkt obrotu (PIV) to zawias; składaniem zajmuje się web/odrzut.js. Narzędzia do brył, wypalanie i zapis pochodzą z rider.py i hydro.py.
Przód: +Y, Z w górę. Buduje się tylko prawą stronę (węzły z literą R w nazwie), lewa powstaje jako odbicie."""
import sys, os
from pathlib import Path
_z = (Path(__file__).parent / 'rider.py').read_text(); _a, _b = _z.index('RED, BLK'), _z.index('# ---- AO do wierzchołków ----'); exec(_z[:_a])
_h = (Path(__file__).parent / 'hydro.py').read_text(); exec(_h[_h.index('RED, BLK, CHR'):_h.index('# ================= silnik główny')])
from scipy.interpolate import PchipInterpolator as Pch
WEG, CER, BRZ, FIO, GRA = (.030, .032, .038), (.80, .79, .76), (.44, .27, .15), (.17, .19, .34), (.10, .105, .12); OSIE, ROD = {}, {}; rr = np.random.default_rng(11); pi = math.pi
ZB = {}      # zbiorniki: drobne siatki tej samej części i materiału trafiają do wspólnych obiektów
def dod(node, mat, V, F, C):
    V = np.asarray(V, float).reshape(-1, 3); C = np.asarray(C, float); C = np.tile(C, (len(V), 1)) if C.ndim == 1 else C; ZB.setdefault((node, mat), []).append((V, F, C))
def zlej():
    for (node, mat), L in ZB.items():
        VV, FF, CC, n = [], [], [], 0
        def wyrzut():
            me = bpy.data.meshes.new('z'); me.from_pydata(np.concatenate(VV).tolist(), [], FF); obj(node, mat, me, np.concatenate(CC))
        for V, F, C in L:
            if len(FF) + len(F) > 3900 and FF: wyrzut(); VV, FF, CC, n = [], [], [], 0
            VV.append(V); CC.append(C); FF += [tuple(i + n for i in f) for f in F]; n += len(V)
        if FF: wyrzut()
    ZB.clear()
odcien = lambda c, a=.86, b=1.12: tuple(np.array(c) * rr.uniform(a, b)); unit = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
def normy(f, U, V, na):
    """normalne powierzchni f(u, v), zwrócone w stronę na(p)"""
    e = 2e-3; d = lambda a, b: f(np.clip(U + a, *ZAK), V + b) - f(np.clip(U - a, *ZAK), V - b); n = unit(np.cross(d(e, 0), d(0, e))); p = f(U, V); s = np.sign((n * na(p)).sum(-1).mean()) or 1; return p, n * s, s
ZAK = (-9, 9)
def siatk(U, V): return np.meshgrid(U, V, indexing='ij')
def czw(a, b, s, o=0): q = [(o + i * b + j, o + (i + 1) * b + j, o + (i + 1) * b + j + 1, o + i * b + j + 1) for i in range(a - 1) for j in range(b - 1)]; return q if s > 0 else [t[::-1] for t in q]
def panel(node, mat, col, f, u0, u1, v0, v1, na, nu=2, nv=2, gr=.005, gap=.0026, faz=.0045, brud=.62):
    """płyta poszycia na powierzchni f: odstęp od sąsiadek, sfazowany brzeg i ciemniejsza krawędź, żeby było widać łączenia blach"""
    u0, u1, v0, v1 = min(u0, u1), max(u0, u1), min(v0, v1), max(v0, v1); um, vm = (u0 + u1) / 2, (v0 + v1) / 2; q = lambda a, b: f(np.array([a]), np.array([b]))[0]; Lu = np.linalg.norm(q(u1, vm) - q(um, vm)) + np.linalg.norm(q(um, vm) - q(u0, vm)); Lv = np.linalg.norm(q(um, v1) - q(um, vm)) + np.linalg.norm(q(um, vm) - q(um, v0))
    if min(Lu, Lv) < .003: return
    a, b = (u1 - u0) / Lu, (v1 - v0) / Lv; g, h = min(gap, Lu * .12), min(gap, Lv * .12); k, l = min(faz, Lu * .15), min(faz, Lv * .15)
    U = np.r_[u0 + g * a, np.linspace(u0 + (g + k) * a, u1 - (g + k) * a, nu + 1), u1 - g * a]; V = np.r_[v0 + h * b, np.linspace(v0 + (h + l) * b, v1 - (h + l) * b, nv + 1), v1 - h * b]; UU, VV = siatk(U, V); p, n, s = normy(f, UU, VV, na)
    o = np.full(UU.shape, gr); o[[0, -1]] = -.002; o[:, [0, -1]] = -.002; P = (p + n * o[..., None]).reshape(-1, 3); c = np.array(col(P) if callable(col) else np.tile(col, (len(P), 1)), float); c = c * np.where(o.reshape(-1, 1) < 0, brud, 1); dod(node, mat, P, czw(len(U), len(V), s), c)
def panele(node, f, ue, ve, kol, na, nu=2, nv=2, dziel=.0, **k):
    """pole płyt: kol(i, j) zwraca (materiał, kolor) albo None; część płyt dzieli się losowo na mniejsze"""
    for i in range(len(ue) - 1):
        for j in range(len(ve) - 1):
            r = kol(i, j)
            if r is None: continue
            m, c = r; u0, u1, v0, v1 = ue[i], ue[i + 1], ve[j], ve[j + 1]; od = lambda: c if callable(c) else odcien(c, .95, 1.05) if m == 'paint' else odcien(c, .85, 1.15)
            if rr.random() < dziel:
                t = rr.uniform(.35, .65)
                if rr.random() < .5: panel(node, m, od(), f, u0, u0 + (u1 - u0) * t, v0, v1, na, max(1, nu // 2), nv, **k); panel(node, m, od(), f, u0 + (u1 - u0) * t, u1, v0, v1, na, max(1, nu // 2), nv, **k)
                else: panel(node, m, od(), f, u0, u1, v0, v0 + (v1 - v0) * t, na, nu, max(1, nv // 2), **k); panel(node, m, od(), f, u0, u1, v0 + (v1 - v0) * t, v1, na, nu, max(1, nv // 2), **k)
            else: panel(node, m, od(), f, u0, u1, v0, v1, na, nu, nv, **k)
def skorupa(node, mat, col, f, u0, u1, v0, v1, na, nu=6, nv=6, gr=.02, kw=None, mw=None):
    """płat o grubości gr pod płytami: z zewnątrz ciemne podłoże, od środka wykładzina"""
    UU, VV = siatk(np.linspace(u0, u1, nu + 1), np.linspace(v0, v1, nv + 1)); p, n, s = normy(f, UU, VV, na); a, b = nu + 1, nv + 1; m = a * b; A, B = p.reshape(-1, 3), (p - n * gr).reshape(-1, 3); dod(node, mat, A, czw(a, b, s), col); dod(node, mw or mat, B, czw(a, b, -s), kw or col)
    br = [i * b for i in range(a)] + [(a - 1) * b + j for j in range(1, b)] + [i * b + b - 1 for i in range(a - 2, -1, -1)] + [j for j in range(b - 2, 0, -1)]; N_ = len(br); F = [(k, k + N_, (k + 1) % N_ + N_, (k + 1) % N_) for k in range(N_)]; dod(node, mat, np.r_[A[br], B[br]], F if s > 0 else [t[::-1] for t in F], col)
def tok(node, mat, col, petla, c=(0, 0), n=40, th=None, zeb=None, os_=None):
    """bryła obrotowa o osi Y z zamkniętej pętli (y, promień); col: jeden kolor albo lista na punkty pętli"""
    P = np.array(petla, float); x, y = P[:, 0], P[:, 1]
    if (x * np.roll(y, -1) - np.roll(x, -1) * y).sum() < 0: P = P[::-1]; col = col[::-1] if isinstance(col, list) else col
    m = len(P); T = np.arange(n) * 2 * pi / n; V = np.array([(c[0] + r * math.cos(t) * (1 if zeb is None else zeb(t)), yy, c[1] + r * math.sin(t) * (1 if zeb is None else zeb(t))) for yy, r in P for t in T]); F = [(j * n + k, j * n + (k + 1) % n, ((j + 1) % m) * n + (k + 1) % n, ((j + 1) % m) * n + k) for j in range(m) for k in range(n)]
    dod(node, mat, V, F, np.repeat(np.array(col, float), n, 0) if isinstance(col, list) else col)
rura_ = lambda y0, y1, r0, r1, g: [(y0, r0), (y1, r1), (y1, r1 - g), (y0, r0 - g)]
def pier(node, mat, col, y, R_, r, c=(0, 0), n=40, m=6): tok(node, mat, col, [(y + r * math.cos(a), R_ + r * math.sin(a)) for a in np.arange(m) * 2 * pi / m], c, n)
def przewod(node, mat, col, pts, r, n=7, k=5):
    """gładki przewód przez punkty"""
    P = np.array(pts, float); Q = []; E = np.r_[[2 * P[0] - P[1]], P, [2 * P[-1] - P[-2]]]
    for i in range(1, len(E) - 2):
        for t in np.linspace(0, 1, k, endpoint=False): a, b, c, d = E[i - 1:i + 3]; Q.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    Q = np.array(Q + [P[-1]]); T = unit(np.gradient(Q, axis=0)); up = np.array([0, 0, 1.]) if abs(T[0][2]) < .9 else np.array([1., 0, 0]); a = unit(np.cross(T[0], up)); V = []
    for q, t in zip(Q, T): a = unit(a - t * (a @ t)); b = np.cross(t, a); V += [q + r * (a * math.cos(u) + b * math.sin(u)) for u in np.arange(n) * 2 * pi / n]
    m = len(Q); F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m - 1) for i in range(n)] + [tuple(range(n))[::-1], tuple(range((m - 1) * n, m * n))]; dod(node, mat, V, F, col)
def walec(node, mat, col, a, b, r, n=14, r2=None, faz=.12):
    """walec ze sfazowanymi krawędziami między punktami a i b"""
    a, b = np.array(a, float), np.array(b, float); t = unit(b - a); up = np.array([0, 0, 1.]) if abs(t[2]) < .9 else np.array([1., 0, 0]); u = unit(np.cross(t, up)); w = np.cross(t, u); r2 = r if r2 is None else r2; f = min(r, r2) * faz; L = np.linalg.norm(b - a); f = min(f, L * .3); V = []
    for d, q in ((0, r - f), (f, r), (L - f, r2), (L, r2 - f)): V += [a + t * d + q * (u * math.cos(k) + w * math.sin(k)) for k in np.arange(n) * 2 * pi / n]
    dod(node, mat, V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(3) for i in range(n)] + [tuple(range(n))[::-1], tuple(range(3 * n, 4 * n))], col)
def klocek(node, mat, col, m4, a, b, h, sc_=.8):
    """klocek o ściętych bokach stojący na płaszczyźnie z = 0 macierzy m4"""
    f = min(a, b, h * 2) * (1 - sc_) * .5; Z = [(-a / 2, -b / 2, 0), (a / 2, -b / 2, 0), (a / 2, b / 2, 0), (-a / 2, b / 2, 0)]; V = Z + [(x, y, h - f) for x, y, _ in Z] + [(x - math.copysign(f, x), y - math.copysign(f, y), h) for x, y, _ in Z]; dod(node, mat, [tuple(m4 @ Vector(v)) for v in V], [(k + j * 4, (k + 1) % 4 + j * 4, (k + 1) % 4 + 4 + j * 4, k + 4 + j * 4) for j in (0, 1) for k in range(4)] + [(8, 9, 10, 11), (3, 2, 1, 0)], col)
def rama(p, n, t):
    """macierz: z wzdłuż normalnej n, y wzdłuż t"""
    n = Vector(n).normalized(); t = Vector(t); t = (t - n * t.dot(n)).normalized(); x = t.cross(n); return Matrix(((x[0], t[0], n[0], p[0]), (x[1], t[1], n[1], p[1]), (x[2], t[2], n[2], p[2]), (0, 0, 0, 1)))
def naf(f, u, v, na, t=(0, 1, 0), od=.004): p, n, _ = normy(f, np.array([u]), np.array([v]), na); return rama(p[0] + n[0] * od, n[0], t)
def nity(node, f, pkt, na, r=.0055, col=ALU, od=.005):
    for u, v in pkt:
        m = naf(f, u, v, na, od=od); V = [tuple(m @ Vector((r * math.cos(k), r * math.sin(k), 0))) for k in np.arange(6) * pi / 3] + [tuple(m @ Vector((0, 0, r * .55)))]; dod(node, 'chrome', V, [(k, (k + 1) % 6, 6) for k in range(6)], col)
def maszyna(node, m4, w, h, n, wys=.014):
    """gęste drobne klocki i rurki na płaszczyźnie macierzy"""
    for _ in range(n): a, b = rr.uniform(.014, .07), rr.uniform(.012, .05); klocek(node, 'chrome', odcien((GRA, ALU, WEG, TYT, GUN, BRZ)[rr.integers(6)]), m4 @ T_((rr.uniform(-w, w), rr.uniform(-h, h), 0)), a, b, wys * rr.uniform(.5, 1.7))
def silownik(node, a, b, r=.016):
    a, b = np.array(a, float), np.array(b, float); m = a + (b - a) * .55; walec(node, 'chrome', WEG, a, m, r); walec(node, 'chrome', CHR, a, b, r * .55, 10); walec(node, 'chrome', ALU, a + (b - a) * .50, a + (b - a) * .56, r * 1.2); walec(node, 'chrome', BRZ, a + (b - a) * .04, a + (b - a) * .09, r * 1.15)
    for p in (a, b): walec(node, 'chrome', TYT, p - [r * 1.4, 0, 0], p + [r * 1.4, 0, 0], r * 1.1, 10)
SZA = (.20, .21, .23)      # szary lakier spodów
def wreg(node, f, u0, u1, v0, v1, na, nu=3, nv=3, gr=.03):
    """wewnętrzna strona płata: wytłoczki wręg i świecąca uszczelka, widoczne, gdy klapa jest otwarta"""
    fi = lambda u, v: (lambda r: r[0] - r[1] * gr)(normy(f, *np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float)), na)); ni = lambda p: -na(p); d, e = (u1 - u0) * .06, (v1 - v0) * .06; panele(node, fi, np.linspace(u0 + d, u1 - d, nu + 1), np.linspace(v0 + e, v1 - e, nv + 1), lambda i, j: ('chrome', (ALU, TYT)[(i + j) % 2]), ni, 1, 2, gr=.012, gap=.014, faz=.008)
    for q in (v0 + e * .5, v1 - e * .5): panel(node, 'glow', CY, fi, u0 + d, u1 - d, q - e * .16, q + e * .16, ni, 5, 1, gr=.006, gap=0, brud=1)
czer = lambda *_: ('paint', RED); st_ = lambda t: t * t * (3 - 2 * t)
# ================= kształt kadłuba: przekroje wzdłuż osi, ostra krawędź boczna =================
_y = [-2.2, -1.2, -.7, -.3, .2, .66, 1.3, 1.9, 2.6, 3.25]; _t = lambda *k: Pch(_y, k)
kW, kT, kC, kB = _t(.44, .52, .56, .57, .56, .53, .43, .315, .175, .035), _t(.66, .80, .86, .80, .70, .785, .75, .635, .485, .375), _t(.34, .36, .36, .34, .32, .32, .32, .33, .34, .335), _t(.06, -.17, -.22, -.22, -.20, -.16, -.06, .06, .20, .295); kX, kZ = _t(.7, .7, .7, .7, .7, .75, .95, 1, 1, 1), _t(.8, .8, .8, .8, .8, .85, 1.15, 1.3, 1.3, 1.1)
def kad(y, q):
    """punkt poszycia prawej strony: q 0 grzbiet, .5 krawędź boczna, 1 stępka; ujemne q daje lewą stronę"""
    y, q = np.broadcast_arrays(np.asarray(y, float), np.asarray(q, float)); y = np.clip(y, -2.2, 3.25); s = np.where(q < 0, -1, 1); a = np.abs(q); g = a <= .5; t = np.where(g, a, 1 - a) * pi; S, C = np.clip(np.sin(t), 0, 1), np.clip(np.cos(t), 0, 1); x = kW(y) * S ** kX(y); z = np.where(g, kC(y) + (kT(y) - kC(y)) * C ** kZ(y), kC(y) - (kC(y) - kB(y)) * C ** np.where(g, 1, 1.15)); return np.stack([s * x, y, z], -1)
naK = lambda p: p - np.stack([p[..., 0] * 0, p[..., 1], p[..., 0] * 0 + .33], -1)
def pas(node, f, u0, u1, v0, v1, na, col=CY, sz=.012, nu=6, wys=.004):
    """pasek neonu leżący na powierzchni, w ciemnej oprawie"""
    panel(node, 'chrome', WEG, f, u0, u1, v0, v1, na, nu, 1, gr=wys, gap=0, faz=.004); vm = (v0 + v1) / 2; d = (v1 - v0) * .22; panel(node, 'glow', col, f, u0 + (u1 - u0) * .01, u1 - (u1 - u0) * .01, vm - d, vm + d, na, nu, 1, gr=wys + .004, gap=0, faz=.002, brud=1)
# --- nos: trzy człony wysuwane jeden z drugiego, sonda ---
def nosek(node, y0, y1, ny, dlg, bial):
    qe = [0, .085, .22, .37, .47]; ye = np.linspace(y0, y1, ny + 1)
    skorupa(node, 'chrome', WEG, kad, y0, y1, -.4999, 0, naK, 8, 8, .018); skorupa(node, 'chrome', WEG, kad, y0, y1, 0, .4999, naK, 8, 8, .018); skorupa(node, 'chrome', WEG, kad, y0, y1, .5001, 1, naK, 8, 6, .018); skorupa(node, 'chrome', WEG, kad, y0, y1, -1, -.5001, naK, 8, 6, .018)
    for s in (-1, 1):
        def K(i, j): return ('chrome', WEG) if j == 0 else ('paint', CER if bial(i, j) else RED)
        fs = (lambda y, q, s=s: kad(y, np.asarray(q) * s) * [1, 1, 1]); fs = (lambda y, q, s=s: kad(y, np.abs(q)) * [s, 1, 1]); panele(node, fs, ye, qe, K, naK, 3, 3, dziel=.12); panele(node, fs, ye, [.53, .68, .84, 1], lambda i, j: ('paint', SZA) if j else ('paint', RED), naK, 2, 2, dziel=.1); pas(node, fs, y0 + .012, y1 - .012, .474, .526, naK, nu=8, wys=.007)
        nity(node, fs, [(y, q) for y in ye[:-1] + .028 for q in (.10, .185, .215, .325)] + [(y, q) for y in ye[1:] - .028 for q in (.10, .185, .215, .325)], naK, od=.007)
    for y in (y0 + .006, y1 - .006): panel(node, 'chrome', ALU, lambda a, b: kad(a, b), y - .012, y + .012, -.999, .999, naK, 1, 36, gr=.011, gap=0) if dlg else None
nosek('nosA', 1.34, 1.96, 2, 1, lambda i, j: j == 3); nosek('nosB', 1.94, 2.62, 2, 1, lambda i, j: j == 3); nosek('nosC', 2.60, 3.25, 1, 0, lambda i, j: 0)
PIV.update(nosA=(0, 1.34, .33), nosB=(0, 1.94, .33), nosC=(0, 2.60, .33), son=(0, 3.20, .335)); ROD.update(nosB='nosA', nosC='nosB', son='nosC')
tok('son', 'chrome', [TYT, TYT, ALU, CHR, CHR, TYT], [(3.20, .001), (3.20, .047), (3.36, .026), (3.38, .013), (3.78, .009), (3.80, .001)], (0, .335), 14); tok('son', 'chrome', BRZ, rura_(3.52, 3.44, .016, .020, .012), (0, .335), 12); tok('son', 'glow', CY, rura_(3.372, 3.356, .028, .031, .01), (0, .335), 14); [walec('son', 'chrome', ALU, (0, 3.60, .335), (dx, 3.68, .335 + dz), .004, 6) for dx, dz in ((.05, 0), (-.05, 0), (0, .05), (0, -.05))]
bm('nosA', 'chrome', (.03, .10, .13), lambda: O.primitive_uv_sphere_add(segments=22, ring_count=12, radius=.062, location=(0, 1.80, .665))); tok('nosA', 'chrome', TYT, rura_(1.87, 1.73, .070, .078, .02), (0, .62), 20)
for s in (-1, 1):      # reflektory w szczelinach nosa, wloty chłodzenia, sondy boczne
    fs = lambda y, q, s=s: kad(y, np.abs(q)) * [s, 1, 1]; panel('nosA', 'chrome', WEG, fs, 1.40, 1.93, .375, .445, naK, 6, 2, gr=.012, gap=0); [panel('nosA', 'glow', (.9, .95, 1), fs, y, y + .125, .392, .430, naK, 2, 1, gr=.017, gap=0, brud=1) for y in (1.44, 1.60, 1.76)]
    for k in range(5): m = naf(fs, 2.02 + k * .05, .27, naK, od=.006); klocek('nosB', 'chrome', WEG, m, .085, .022, .012)
    przewod('nosB', 'chrome', ALU, [kad(2.45, .36) * [s, 1, 1], kad(2.47, .36) * [s, 1, 1] + [s * .05, .01, .01], kad(2.47, .36) * [s, 1, 1] + [s * .055, .10, .01]], .006)
def napis(node, tekst, f, na, y0, q0, wys, kier, mat='paint', col=CER, od=.0125):
    """litery wypukłe na powierzchni; kier: +1 czytane w stronę nosa (prawa burta), -1 lewa"""
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = tekst; cu.font = bpy.data.fonts.load(str(FONTS / 'truetype/liberation/LiberationSans-BoldItalic.ttf')); cu.size = 1; cu.resolution_u = 3; cu.space_character = 1.12; o = bpy.data.objects.new('t', cu); sc.collection.objects.link(o); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    b = __import__('bmesh').new(); b.from_mesh(me); __import__('bmesh').ops.triangulate(b, faces=b.faces); V = np.array([v.co[:2] for v in b.verts]); F = [tuple(v.index for v in t.verts) for t in b.faces]; b.free(); V[:, 0] -= (V[:, 0].min() + V[:, 0].max()) / 2; w = wys / .70; u = y0 + kier * V[:, 0] * w; dq = wys * 1.4; e = np.linalg.norm(f(np.array([y0]), np.array([q0 + .01]))[0] - f(np.array([y0]), np.array([q0]))[0]) / .01; q = q0 - (V[:, 1] - .35) * w / e
    p, n, _ = normy(f, u, q, na); P = p + n * od; t = P[F[0][1]] - P[F[0][0]], P[F[0][2]] - P[F[0][0]]; F = F if np.cross(*t) @ n[F[0][0]] > 0 else [x[::-1] for x in F]; dod(node, mat, P, F, col)
# --- kokpit: burty z wykładziną, podłoga, osłona przed kierownicą ---
def qot(y, xo=.44): return np.arcsin(np.clip(xo / kW(y), 0, 1) ** (1 / kX(y))) / pi
bur = lambda y, v: kad(y, qot(y) + (.5 - qot(y)) * np.asarray(v))
for n_, y0, y1, ny in (('burR0', .26, .82, 2), ('burR1', -.30, .26, 2)):
    skorupa(n_, 'chrome', WEG, bur, y0, y1, 0, .999, naK, 8, 5, .030, GRA); panele(n_, bur, np.linspace(y0, y1, ny + 1), [0, .16, .62, .93], lambda i, j: ('paint', RED) if j == 1 else ('chrome', WEG) if j == 0 else ('chrome', TYT), naK, 4, 2); pas(n_, bur, y0 + .01, y1 - .01, .935, 1.0, naK, wys=.007)
    ys = np.linspace(y0, y1, 6); kr = [bur(y, 0.) + np.array([-.012, 0, .008]) for y in ys]; przewod(n_, 'rubber', BLK, kr, .021, 9, 3); przewod(n_, 'glow', CY, [p + np.array([-.026, 0, -.026]) for p in kr], .005, 5, 3); [walec(n_, 'chrome', ALU, p - [0, .012, 0], p + [0, .012, 0], .026, 12) for p in (kr[0] + [0, .02, 0], kr[-1] - [0, .02, 0])]
    nity(n_, bur, [(y, v) for y in np.linspace(y0 + .03, y1 - .03, 9) for v in (.20, .585)], naK, od=.007)
    for k in range(6): y = y0 + .05 + k * (y1 - y0 - .10) / 5; p = bur(y, .55); klocek(n_, 'chrome', odcien((GUN, TYT, ALU)[k % 3]), rama(p - [.034, 0, 0], (-1, 0, .3), (0, 1, 0)), .16, .05, .022)
    przewod(n_, 'chrome', BRZ, [bur(y, .30) - [.045, 0, 0] for y in np.linspace(y0, y1, 5)], .010, 6, 3); przewod(n_, 'rubber', BLK, [bur(y, .40) - [.050, 0, .02 * (k % 2)] for k, y in enumerate(np.linspace(y0, y1, 5))], .012, 6, 3)
    PIV[n_] = tuple(kad((y0 + y1) / 2, .5))
for n_, y0, y1 in (('podR0', .24, .80), ('podR1', -.28, .24)):      # podłoga z kratownicy
    for k in range(int((y1 - y0) / .035)): klocek(n_, 'chrome', odcien(GRA), T_((.31, y0 + .02 + k * .035, .195)), .42, .020, .016)
    [klocek(n_, 'chrome', TYT, T_((x, (y0 + y1) / 2, .188)), .022, y1 - y0, .034) for x in (.13, .31, .50)]; klocek(n_, 'chrome', WEG, T_((.31, (y0 + y1) / 2, .165)), .46, y1 - y0, .02); klocek(n_, 'glow', CY, T_((.425, (y0 + y1) / 2, .213)), .010, (y1 - y0) * .86, .006); PIV[n_] = (.52, (y0 + y1) / 2, .19)
# pokrywa przed kierownicą: dwie połowy zamykane jak drzwi luku nad przednim kołem
pok = lambda y, q: kad(y, q); skorupa('dekR', 'chrome', WEG, kad, .82, 1.345, .0, .4995, naK, 6, 8, .025, GRA); wreg('dekR', kad, .82, 1.345, .0, .48, naK, 2, 3, .025)
panele('dekR', kad, [.82, 1.08, 1.345], [0, .10, .23, .37, .47], lambda i, j: ('chrome', WEG) if j == 0 else ('paint', CER) if j == 3 else ('paint', RED), naK, 3, 3, dziel=.1); pas('dekR', kad, .83, 1.335, .474, .526, naK, wys=.007); nity('dekR', kad, [(y, q) for y in (.845, 1.055, 1.105, 1.32) for q in (.12, .21, .25, .35)], naK, od=.007); PIV['dekR'] = tuple(kad(1.08, .5))
przewod('dekR', 'rubber', BLK, [kad(.822, q) + [0, -.004, .008] for q in np.linspace(.0, .33, 7)], .019, 8, 3); [klocek('dekR', 'chrome', (WEG, GUN)[k % 2], naf(kad, .90 + k * .045, .16, naK, od=.008), .11, .024, .016) for k in range(4)]
# --- brzuch: żebra tytanowe, a między nimi płytki osłony termicznej ---
for j, (y0, y1) in enumerate(((.52, 1.345), (-.38, .52), (-1.28, -.38), (-2.16, -1.28))):
    n_ = f'brz{j}'; skorupa(n_, 'chrome', WEG, kad, y0, y1, .5, .9999, naK, 5, 7, .022, GRA); skorupa(n_, 'chrome', WEG, kad, y0, y1, -.9999, -.5, naK, 5, 7, .022, GRA)
    for s in (-1, 1):
        fs = lambda y, q, s=s: kad(y, np.abs(q)) * [s, 1, 1]; panele(n_, fs, np.linspace(y0, y1, 7), [.60, .68, .76, .84, .92, 1.0], lambda i, k: ('chrome', odcien(WEG if (i + k) % 5 else GRA, .7, 1.6)), naK, 1, 1, gr=.007, gap=.003, faz=.004); panele(n_, fs, np.linspace(y0, y1, 3), [.527, .60], lambda i, k: ('paint', RED) if j != 1 or i else ('paint', CER), naK, 4, 1)
        if j in (0, 1) or 1: pas(n_, fs, y0 + .015, y1 - .015, .5005, .527, naK, wys=.006) if j < 2 else None
    for y in np.linspace(y0 + .02, y1 - .02, 4): panel(n_, 'chrome', TYT, lambda a, b: kad(a, np.where(np.asarray(b) > 1, np.asarray(b) - 2, b)), y - .016, y + .016, .53, 1.47, naK, 1, 22, gr=.020, gap=0, faz=.006)
    klocek(n_, 'chrome', ALU, rama((0, (y0 + y1) / 2, float(kB((y0 + y1) / 2)) - .004), (0, 0, -1), (0, 1, 0)), .05, (y1 - y0) * .96, .030); [klocek(n_, 'glow', CY, rama((s * .12, (y0 + y1) / 2, float(kad((y0 + y1) / 2, .945)[2]) - .010), (s * .25, 0, -1), (0, 1, 0)), .018, (y1 - y0) * .80, .010) for s in (-1, 1)]; PIV[n_] = (0, (y0 + y1) / 2, float(kB((y0 + y1) / 2)))
# ================= gondole: tylne koło staje się pierwszym wentylatorem =================
CX, CZ = .90, .36; _R = Pch([-2.05, -1.75, -1.25, -.7, -.2, .16], [.338, .372, .402, .410, .400, .372]); _m = Pch([-2.05, -1.6, -1.0, .16], [1, .92, .82, .80])
def gon(y, th):
    y, th = np.broadcast_arrays(np.asarray(y, float), np.asarray(th, float)); c, s = np.cos(th), np.sin(th); y_ = np.clip(y, -2.05, .16); R_, m = _R(y_), _m(y_); return np.stack([CX + R_ * np.sign(c) * np.abs(c) ** m, y + .13 * s * st_(np.clip((y + .30) / .46, 0, 1)), CZ + R_ * np.sign(s) * np.abs(s) ** m], -1)
naG = lambda p: p - np.stack([p[..., 0] * 0 + CX, p[..., 1], p[..., 0] * 0 + CZ], -1); cg = (CX, CZ)
def pierG(node, mat, col, prof, n=44):
    """pierścień o przekroju gondoli: prof to zamknięta pętla (y, mnożnik promienia)"""
    P = np.array(prof, float); x, y = P[:, 0], P[:, 1]
    if (x * np.roll(y, -1) - np.roll(x, -1) * y).sum() < 0: P = P[::-1]; col = col[::-1] if isinstance(col, list) else col
    T = np.arange(n) * 2 * pi / n; V = []; m = len(P)
    for a, k in P: q = gon(a, T); V.append((q - [CX, 0, CZ]) * [k, 1, k] + [CX, 0, CZ])
    dod(node, mat, np.concatenate(V), [(j * n + k, j * n + (k + 1) % n, ((j + 1) % m) * n + (k + 1) % n, ((j + 1) % m) * n + k) for j in range(m) for k in range(n)], np.repeat(np.array(col, float), n, 0) if isinstance(col, list) else col)
# wlot: gruba warga, kanał i łopatki kierujące
pierG('wloR', 'chrome', [CER, CHR, CHR, CHR, TYT, GRA, WEG, WEG, WEG], [(.02, 1.012), (.13, 1.005), (.175, .975), (.185, .945), (.165, .905), (.06, .875), (-.10, .86), (-.17, .87), (-.17, 1.0)], 52); pierG('wloR', 'paint', RED, [(.025, 1.012), (-.165, 1.012), (-.165, .99), (.025, .99)], 52); pierG('wloR', 'glow', CY, [(.045, 1.019), (.025, 1.019), (.025, .99), (.045, .99)], 52); pierG('wloR', 'glow', CY, [(-.02, .872), (-.034, .862), (-.034, .90), (-.02, .90)], 44)
nity('wloR', gon, [(-.13, t) for t in np.arange(16) * pi / 8 + .1], naG, .007, od=.006); PIV['wloR'] = (CX, -.17, CZ)
for k in range(8): a = k * pi / 4 + .39; p = gon(-.10, a); m = rama(p + (np.array([CX, p[1], CZ]) - p) * -.02, naG(p), (0, 1, 0)); klocek('wloR', 'chrome', (GUN, WEG)[k % 2], m, .085, .10, .012)
# stożek i drugi stopień wentylatora obracają się razem z kołem
tok('stoR', 'chrome', [CHR, CHR, TYT, WEG, WEG], [(.115, .001), (.06, .040), (-.02, .078), (-.12, .098), (-.12, .001)], cg, 28); [klocek('stoR', 'glow', CY, rama((CX + .062 * math.cos(a), .012, CZ + .062 * math.sin(a)), (math.cos(a), .9, math.sin(a)), (0, 1, 0)), .010, .055, .010) for a in (0, 2.09, 4.19)]; PIV['stoR'] = (CX, -.05, CZ)
def lopatki(node, y, r0, r1, n, col, sk0=.55, sk1=1.15, b0=.05, b1=.065, kr=.35, gr=.007):
    for k in range(n):
        a = 2 * pi * k / n; A_, B_ = [], []
        for j in range(5):
            t = j / 4; r = r0 + (r1 - r0) * t; sk = sk0 + (sk1 - sk0) * t; b = b0 + (b1 - b0) * t; u = a + kr * t * t; er, et = np.array([math.cos(u), 0, math.sin(u)]), np.array([-math.sin(u), 0, math.cos(u)]); p = np.array([CX, y, CZ]) + er * r; d = np.array([0, math.cos(sk), 0]) + et * math.sin(sk); nn = unit(np.cross(d, er)); A_.append([p - d * b, p + nn * b * .16, p + d * b]); B_.append([p - d * b - nn * gr * .3, p + nn * (b * .16 - gr), p + d * b - nn * gr * .3])
        A_, B_ = np.array(A_), np.array(B_); V = np.r_[A_.reshape(-1, 3), B_.reshape(-1, 3)]; F = czw(5, 3, 1) + czw(5, 3, -1, 15) + [(j * 3 + 2, j * 3 + 17, j * 3 + 20, j * 3 + 5) for j in range(4)] + [(j * 3 + 3, j * 3 + 18, j * 3 + 15, j * 3) for j in range(4)]; t0 = V[list(F[0])]; s = np.cross(t0[1] - t0[0], t0[2] - t0[0]) @ (V[F[0][0]] - V[F[0][0] + 15]); dod(node, 'chrome', V, F if s > 0 else [f[::-1] for f in F], odcien(col, .9, 1.1))
lopatki('wirR', -.43, .08, .335, 22, (.44, .46, .52)); tok('wirR', 'chrome', TYT, [(-.36, .001), (-.36, .095), (-.50, .10), (-.50, .001)], cg, 20); pier('wirR', 'glow', CY, -.372, .115, .006, cg, 30, 5); PIV['wirR'] = (CX, -.43, CZ)
# rdzeń: sprężarka, komora, rury; widać go podczas przemiany, a potem w szczelinach między osłonami
tok('rdzR', 'chrome', [GUN, GUN, TYT, TYT, BRZ, BRZ, TYT, GRA], [(-.52, .30), (-.80, .33), (-.95, .30), (-1.20, .31), (-1.45, .33), (-1.75, .315), (-1.98, .30), (-1.98, .20)] + [], cg, 36); [pier('rdzR', 'chrome', (ALU, CHR, BRZ)[k % 3], -.62 - k * .16, .335 - .012 * (k % 2), .014, cg, 30, 5) for k in range(8)]
for k in range(12):
    a = k * pi / 6; pz = lambda y, r, d: (CX + r * math.cos(a + d), y, CZ + r * math.sin(a + d)); przewod('rdzR', 'chrome', (BRZ, CHR, WEG, ALU)[k % 4], [pz(-.55, .335, 0), pz(-.80, .362, .10), pz(-1.15, .365, .26), pz(-1.5, .358, .30), pz(-1.85, .325, .36)], .013 if k % 2 else .019, 5, 2)
    if k % 2: klocek('rdzR', 'chrome', (GRA, TYT, ALU)[k % 3], rama(pz(-1.0, .335, .2), (math.cos(a + .2), 0, math.sin(a + .2)), (0, 1, 0)), .11, .20, .04)
PIV['rdzR'] = (CX, -1.1, CZ)
# cztery klapy osłony gondoli
for k in range(4):
    n_ = f'oslR{k}'; t0, t1 = pi / 4 + k * pi / 2 - pi / 2 + .008, pi / 4 + k * pi / 2 - .008; skorupa(n_, 'chrome', WEG, gon, -1.22, -.17, t0, t1, naG, 6, 8,   .022, GRA); wreg(n_, gon, -1.20, -.19, t0, t1, naG, 3, 2, .022); te = np.linspace(t0, t1, 4)
    panele(n_, gon, [-.17, -.36, -.62, -.90, -1.22], te, (lambda i, j: ('paint', RED) if k in (0, 1) and i != 3 or k == 2 and i == 0 else ('chrome', TYT) if i == 3 else ('paint', SZA)), naG, 3, 3, dziel=.15); nity(n_, gon, [(y, t) for y in (-.20, -.385, -.645, -.925, -1.19) for t in np.linspace(t0 + .06, t1 - .06, 6)], naG, od=.007)
    pas(n_, gon, -1.195, -1.170, t0 + .03, t1 - .03, naG, nu=1) if 0 else None; m = naf(gon, -.76, (t0 + t1) / 2, naG, od=.008); [klocek(n_, 'chrome', WEG, naf(gon, -1.0 - .034 * i, (t0 + t1) / 2, naG, od=.007), .20, .020, .014) for i in range(5)]; PIV[n_] = tuple(gon(-.70, t0 if k in (0, 3) else t1) if k in (0, 3) else gon(-.70, t1))
pierG('gorR', 'glow', CY, [(-1.235, 1.0), (-1.255, 1.0), (-1.255, .93), (-1.235, .93)], 44)
# część gorąca: tytan opalony od temperatury
def zar(P): t = np.clip((-1.25 - P[:, 1]) / .75, 0, 1)[:, None]; a, b, c, d = map(np.array, (TYT, BRZ, FIO, WEG)); return np.where(t < .4, a + (b - a) * t / .4, np.where(t < .75, b + (c - b) * (t - .4) / .35, c + (d - c) * (t - .75) / .25)) * (1 + .16 * np.sin(P[:, :1] * 91 + P[:, 2:] * 57))
skorupa('gorR', 'chrome', WEG, gon, -2.0, -1.27, 0, 2 * pi, naG, 4, 28, .02); panele('gorR', gon, [-1.27, -1.45, -1.62, -1.80, -2.0], np.arange(17) * pi / 8, lambda i, j: ('chrome', zar), naG, 2, 1); [pier('gorR', 'chrome', TYT, y, r, .011, cg, 40, 6) for y, r in ((-2.0, .343), (-2.045, .336))]; tok('gorR', 'chrome', WEG, rura_(-1.95, -2.06, .335, .328, .03), cg, 40)
for k in range(8): m = naf(gon, -1.535, k * pi / 4 + .2, naG, od=.007); klocek('gorR', 'chrome', (WEG, GUN)[k % 2], m, .10, .11, .016)
for a in (.5, 1.1, 2.0, 2.6): przewod('gorR', 'chrome', BRZ, [gon(y, a + d) + unit(naG(gon(y, a + d))) * .020 for y, d in ((-1.28, 0), (-1.45, .03), (-1.7, -.02), (-1.97, 0))], .011, 6, 4)
PIV['gorR'] = (CX, -1.27, CZ)
# dopalacz w dyszy
tok('dopR', 'chrome', BRZ, rura_(-1.80, -2.02, .13, .07, .02), cg, 24); pier('dopR', 'glow', CY, -1.93, .215, .012, cg, 36, 6); pier('dopR', 'glow', CY, -1.89, .125, .009, cg, 28, 6); [klocek('dopR', 'chrome', ALU, rama((CX + .19 * math.cos(a), -1.90, CZ + .19 * math.sin(a)), (0, -1, 0), (math.cos(a), 0, math.sin(a))), .014, .22, .05) for a in np.arange(8) * pi / 4]; tok('dopR', 'chrome', WEG, [(-1.80, .001), (-1.80, .30), (-1.77, .30), (-1.77, .001)], cg, 28); PIV['dopR'] = (CX, -1.9, CZ)
# ruchoma dysza: czternaście płatków
for k in range(14):
    n_ = f'dyR{k}'; a = k * pi / 7; d = pi / 14 * .97; W_ = lambda y, r, u: (CX + r * math.cos(a + u), y, CZ + r * math.sin(a + u)); pr = []
    for y, r in ((-2.03, .334), (-2.20, .332), (-2.36, .306), (-2.52, .268)): pr.append([W_(y, r, u) for u in (-d, -d * .5, 0, d * .5, d)] + [W_(y, r - .014, u) for u in (d, 0, -d)])
    m = 8; V = [p for q in pr for p in q]; F = [tuple(range(m)), tuple(range(3 * m, 4 * m))[::-1]] + [(j * m + i, (j + 1) * m + i, (j + 1) * m + (i + 1) % m, j * m + (i + 1) % m) for j in range(3) for i in range(m)]; V = np.array(V); F_ = np.array(V[list(F[4])]); s = np.cross(F_[1] - F_[0], F_[2] - F_[0]) @ naG(F_.mean(0)); C = np.array([[(TYT, BRZ, FIO, WEG)[j] if i < 5 else (BRZ, BRZ, CER, CER)[j] for i in range(m)] for j in range(4)]).reshape(-1, 3) * rr.uniform(.85, 1.1)
    dod(n_, 'chrome', V, F if s > 0 else [f[::-1] for f in F], C); er = (math.cos(a), 0, math.sin(a)); klocek(n_, 'chrome', (ALU, TYT)[k % 2], rama(W_(-2.13, .333, 0), er, (0, 1, 0)), .034, .19, .016); klocek(n_, 'chrome', WEG, rama(W_(-2.36, .305, 0), (er[0], -.2, er[2]), (0, 1, 0)), .024, .22, .012); klocek(n_, 'glow', CY, rama(W_(-2.44, .273, 0), (-er[0], .2, -er[2]), (0, 1, 0)), .010, .12, .004); PIV[n_] = W_(-2.03, .334, 0)
# ================= pokład za siodłem, grzbiet, hamulce =================
_d = Pch([-2.2, -1.5, -1.0, -.5, -.28], [.70, .82, .868, .865, .81])
def dek(y, x):
    y, x = np.broadcast_arrays(np.asarray(y, float), np.asarray(x, float)); y_ = np.clip(y, -2.2, -.28); yg = np.clip(y_, -2.05, .16); R_, m = _R(yg), _m(yg); c = np.clip((1.04 - CX) / R_, 0, 1) ** (1 / m); kr = CZ + R_ * np.sqrt(1 - c * c) ** m - .010; t = st_(np.clip((np.abs(x) - .52) / .52, 0, 1)); return np.stack([x, y, _d(y_) * (1 - t) + kr * t], -1)
naZ = lambda p: np.zeros_like(p) + [0, 0, 1]
skorupa('dtyR', 'chrome', WEG, dek, -1.16, -.52, .0, 1.04, naZ, 7, 12, .03, GRA); wreg('dtyR', dek, -1.16, -.52, 0, 1.0, naZ, 2, 4); skorupa('dtyR', 'chrome', WEG, dek, -.52, -.28, .34, 1.04, naZ, 3, 9, .03, GRA); xk = [.0, .22, .50, .76, 1.04]
panele('dtyR', dek, [-1.16, -.84, -.52], xk, lambda i, j: ('chrome', GRA) if j == 0 else ('paint', CER) if j == 2 else ('paint', RED), naZ, 3, 3, dziel=.08); panele('dtyR', dek, [-.52, -.28], [.34, .50, .76, 1.04], lambda i, j: ('chrome', WEG) if j == 0 else ('paint', CER) if j == 1 else ('paint', RED), naZ, 3, 3); nity('dtyR', dek, [(y, x) for y in (-1.13, -.87, -.81, -.55, -.49, -.31) for x in np.linspace(.40, 1.0, 8)], naZ, od=.007)
panel('dtyR', 'chrome', GRA, lambda z, x: np.stack([x, x * 0 - .30, z], -1), .17, .76, .30, .60, lambda p: np.zeros_like(p) + [0, 1, 0], 1, 1, gr=.0); m = rama((.45, -.292, .50), (0, 1, 0), (0, 0, 1)); maszyna('dtyR', m, .11, .20, 16, .02); przewod('dtyR', 'rubber', BLK, [dek(-.278, x) + [0, 0, -.004] for x in np.linspace(.34, 1.03, 7)], .019, 8, 3); przewod('dtyR', 'glow', CY, [dek(-.268, x) + [0, 0, -.034] for x in np.linspace(.36, 1.0, 7)], .006, 5, 3); przewod('dtyR', 'rubber', BLK, [dek(y, .335) for y in np.linspace(-.28, -.53, 4)], .017, 8, 3); PIV['dtyR'] = (1.02, -.7, .74)
skorupa('dtzR', 'chrome', WEG, dek, -2.16, -1.16, .0, 1.02, naZ, 8, 12, .03, GRA); wreg('dtzR', dek, -2.14, -1.18, 0, 1.0, naZ, 3, 4); panele('dtzR', dek, [-2.16, -1.95, -1.42, -1.16], xk, lambda i, j: None if j == 0 or (j == 1 and i == 1) else ('chrome', TYT) if i == 0 else ('paint', CER) if j == 2 else ('paint', RED), naZ, 3, 3, dziel=.08); nity('dtzR', dek, [(y, x) for y in (-2.12, -1.98, -1.92, -1.45, -1.39, -1.19) for x in np.linspace(.26, .98, 10)], naZ, od=.007); PIV['dtzR'] = (1.0, -1.6, .72)
for k in range(9): klocek('dtzR', 'chrome', (WEG, GUN)[k % 2], naf(dek, -1.50 - .048 * k, .63, naZ, od=.008), .19, .026, .016)
m = naf(dek, -1.68, .36, naZ, od=-.002); maszyna('dtzR', m, .11, .20, 22, .010)
# hamulec aerodynamiczny: podziurawiona płyta na siłowniku
ham = lambda y, x: dek(y, x) + [0, 0, .020]; skorupa('hamR', 'chrome', WEG, ham, -1.93, -1.44, .235, .485, naZ, 5, 4, .012, RED); panele('hamR', ham, np.linspace(-1.93, -1.44, 5), [.235, .36, .485], lambda i, j: ('paint', RED), naZ, 1, 1, gr=.005); [tok('hamR', 'chrome', WEG, [(0, .013), (.004, .017), (.004, .001), (0, .001)], n=12) for _ in ()]
for y in np.linspace(-1.87, -1.50, 5):
    for x in (.285, .36, .435): p = ham(y, x); walec('hamR', 'chrome', WEG, p + [0, 0, .002], p + [0, 0, .010], .012, 8)
silownik('hamR', (.36, -1.52, .775), (.36, -1.80, .775), .013); PIV['hamR'] = (.36, -1.44, float(ham(-1.44, .36)[2]))
# grzbiet: kręgosłup z chłodnicami
_gw, _gh = Pch([-2.2, -1.6, -1.02, -.74], [.13, .19, .225, .17]), Pch([-2.2, -1.6, -1.02, -.74], [.075, .115, .115, .070])
grz = lambda y, t: np.stack(np.broadcast_arrays(_gw(np.clip(y, -2.2, -.74)) * np.cos(t), y, dek(y, 0)[..., 2] - .01 + _gh(np.clip(y, -2.2, -.74)) * np.abs(np.sin(t)) ** .8), -1); naS = lambda p: p - np.stack([p[..., 0] * 0, p[..., 1], p[..., 0] * 0 + .70], -1)
for n_, y0, y1, ny in (('grb0', -1.62, -.74, 3), ('grb1', -2.20, -1.60, 0)):
    skorupa(n_, 'chrome', WEG, grz, y0, y1, 0, pi, naS, 6, 14, .02, GRA)
    if ny: panele(n_, grz, np.linspace(y0, y1, ny + 1), [0, .75, 1.35, pi - 1.35, pi - .75, pi], lambda i, j: ('chrome', WEG) if j == 2 else ('paint', RED), naS, 3, 3); nity(n_, grz, [(y, t) for y in np.linspace(y0 + .03, y1 - .03, 7) for t in (.70, .80, pi - .7, pi - .8)], naS, od=.007)
    else:
        for y in np.arange(y0 + .03, y1, .042): panel(n_, 'chrome', (TYT, GRA, BRZ)[int(rr.integers(3))], grz, y - .009, y + .009, .12, pi - .12, naS, 1, 12, gr=.022, gap=0, faz=.004)
    [pas(n_, grz, y0 + .01, y1 - .01, *t, naS, nu=4, wys=.026 if not ny else .009) for t in ((pi / 2 - .10, pi / 2 + .10),)]; PIV[n_] = (0, (y0 + y1) / 2, .84)
panel('grb0', 'chrome', WEG, lambda z, x: np.stack([x, x * 0 - .738, z], -1), .85, .915, -.13, .13, lambda p: np.zeros_like(p) + [0, 1, 0], 1, 1, gr=0); [klocek('grb0', 'glow', CY, rama((x, -.735, .893), (0, 1, 0), (0, 0, 1)), .018, .035, .006) for x in (-.09, -.045, .045, .09)]
# ================= rufa i silnik rakietowy =================
RX, RZ_ = 0, .43
for s in (-1, 1): maszyna('ogo', rama((s * .38, -2.165, .46), (0, -1, 0), (0, 0, 1)), .10, .17, 26, .034); maszyna('ogo', rama((s * .15, -2.165, .13), (0, -1, 0), (0, 0, 1)), .11, .04, 9, .022)
ob = [tuple(kad(-2.17, q)[[0, 2]]) for q in np.linspace(.5, 1, 9)]; ob = [(.50, .66), (.52, .50)] + ob; ob += [(-x, zz) for x, zz in ob[::-1][1:]]; n = len(ob); V = [(x, y, zz) for y in (-2.165, -2.10) for x, zz in ob]; F = [tuple(range(n)), tuple(range(n, 2 * n))[::-1]] + [(k, n + k, n + (k + 1) % n, (k + 1) % n) for k in range(n)]; a_ = np.array(V)[:3]; F = F if np.cross(a_[1] - a_[0], a_[2] - a_[0])[1] < 0 else [f[::-1] for f in F]; dod('ogo', 'chrome', V, F, WEG); c0 = (RX, RZ_); [pier('ogo', 'chrome', c_, -2.18 - .02 * k, .30 - .03 * k, .022, c0, 44, 8) for k, c_ in enumerate((TYT, BRZ, WEG))]; pier('ogo', 'glow', CY, -2.205, .335, .008, c0, 44, 6); [klocek('ogo', 'chrome', ALU, rama((.30 * math.cos(a), -2.19, RZ_ + .30 * math.sin(a)), (0, -1, 0), (math.cos(a), 0, math.sin(a))), .03, .05, .022) for a in np.arange(12) * pi / 6]
for s in (-1, 1): przewod('ogo', 'chrome', BRZ, [(s * .48, -2.17, .60), (s * .47, -2.25, .58), (s * .40, -2.27, .50), (s * .28, -2.22, .47)], .016, 7, 5); przewod('ogo', 'rubber', BLK, [(s * .46, -2.17, .22), (s * .42, -2.26, .20), (s * .30, -2.25, .27), (s * .22, -2.20, .33)], .014, 7, 5); klocek('ogo', 'glow', (1, .02, .03), rama((s * .42, -2.205, .665), (0, -1, 0), (0, 0, 1)), .20, .018, .012)
PIV['ogo'] = (0, -2.13, .38)
tok('rak0', 'chrome', [TYT, TYT, BRZ, BRZ, TYT, TYT], [(-1.95, .001), (-1.95, .15), (-2.10, .17), (-2.22, .13), (-2.32, .085), (-2.32, .001)], c0, 30); [przewod('rak0', 'chrome', (CHR, BRZ)[k % 2], [(.17 * math.cos(a), -2.02, RZ_ + .17 * math.sin(a)), (.215 * math.cos(a + .2), -2.16, RZ_ + .215 * math.sin(a + .2)), (.17 * math.cos(a + .3), -2.34, RZ_ + .17 * math.sin(a + .3))], .013, 6, 3) for k, a in enumerate(np.arange(8) * pi / 4)]; PIV['rak0'] = (0, -2.05, RZ_)
dz = lambda t: .085 + (.285 - .085) * t ** .62; T = np.linspace(0, 1, 11); wew = [(-2.32 - .62 * t, dz(t) - .010) for t in T]; zew = [(-2.32 - .62 * t, dz(t) + .006) for t in T]; tok('rak1', 'chrome', [tuple(zar(np.array([[0, -1.27 - .7 * t, 0]]))[0]) for t in T], zew + [(-2.94, .27), (-2.32, .07)] if 0 else zew + [(-2.945, .283)], c0, 60, zeb=lambda t: 1 + .018 * (1 if int(round(t / (2 * pi) * 60)) % 2 else -1)) if 0 else None
tok('rak1', 'chrome', [np.array(zar(np.array([[0, -1.30 - .62 * t, .1]]))[0]).tolist() for t in T] + [list(CER)] * 2 + [(np.array(BRZ) * (.5 + .9 * t)).tolist() for t in T[::-1]], zew + [(-2.952, .289), (-2.952, .277)] + wew[::-1], c0, 60, zeb=lambda t: 1 + .016 * (1 if int(round(t / (2 * pi) * 60)) % 2 else -1)); [pier('rak1', 'chrome', (TYT, ALU)[k % 2], -2.32 - .62 * t, dz(t) + .012, .010, c0, 40, 6) for k, t in enumerate((.12, .30, .50, .70, .88))]; pier('rak1', 'glow', (1, .45, .12), -2.40, .105, .010, c0, 28, 6); pier('rak1', 'glow', CY, -2.948, .292, .006, c0, 48, 5)
[silownik('rak1', (.30 * math.cos(a), -2.24, RZ_ + .30 * math.sin(a)), (dz(.55) * 1.05 * math.cos(a), -2.66, RZ_ + dz(.55) * 1.05 * math.sin(a)), .013) for a in (.6, pi - .6, -.6, pi + .6)]; PIV['rak1'] = (0, -2.28, RZ_)
# ================= skrzydła =================
prof_ = lambda v: 10 * (.2969 * np.sqrt(v) - .126 * v - .3516 * v ** 2 + .2843 * v ** 3 - .1015 * v ** 4) * .5 + .012
def plat(node, L0, L1, T0, T1, g0, g1, v0, v1, ue, ve, kol, dziel=.2, nu=2, nit=1, spod=None):
    """odcinek płata o profilu lotniczym: ciemny rdzeń i blachy z obu stron; v od krawędzi natarcia do spływu"""
    L0, L1, T0, T1 = (np.array(p, float) for p in (L0, L1, T0, T1)); n = unit(np.cross(T0 - L0, L1 - L0)); n = n if n[2] > 0 or abs(n[2]) < 1e-6 and n[0] > 0 else -n
    def S(sg): return lambda u, v: (lambda u, v: (L0 + (L1 - L0) * u + (T0 + (T1 - T0) * u - L0 - (L1 - L0) * u) * v) + sg * n * ((g0 + (g1 - g0) * u) * prof_(v)))(np.asarray(u, float)[..., None], np.clip(np.asarray(v, float), 0, 1)[..., None])
    nv = np.r_[v0, v0 + (v1 - v0) * np.array([.02, .06, .14, .30, .5, .75, 1])] if v0 == 0 else np.linspace(v0, v1, 4); R0 = [np.r_[S(1)(np.full(len(nv), u), nv), S(-1)(np.full(len(nv), u), nv)[::-1]] for u in (0, .5, 1)]; m = 2 * len(nv); F = [(j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i) for j in range(2) for i in range(m)] + [tuple(range(m))[::-1], tuple(range(2 * m, 3 * m))]; V = np.concatenate(R0); q = V[list(F[1])]; s = np.cross(q[1] - q[0], q[2] - q[0]) @ (q.mean(0) - V.mean(0)) if v0 == 0 else np.cross(q[1] - q[0], q[2] - q[0]) @ n; dod(node, 'chrome', V, F if s > 0 else [f[::-1] for f in F], WEG)
    for sg in (1, -1):
        na = lambda p, sg=sg: np.zeros_like(p) + n * sg; panele(node, S(sg), ue, ve, kol if sg > 0 else spod or (lambda i, j: ('chrome', TYT) if j == 0 else ('paint', SZA) if (i + j) % 3 else ('paint', RED)), na, nu, 2, dziel=dziel, gr=.004, gap=.0035, faz=.005)
        if nit and (sg > 0 or spod): nity(node, S(sg), [(u + d, v) for u in ue for d in (-.03, .03) if 0 < u + d < 1 for v in np.linspace(max(ve[0], .05), ve[-1] - .03, 8)] + [(u, v + d) for v in ve[1:-1] for d in (-.018, .018) for u in np.linspace(.08, .92, 7)], na, .0045, od=.0045)
    return S, n
A0, A1, B1, C1 = (1.26, .02, .43), (1.86, -.64, .49), (2.44, -1.27, .52), (2.84, -1.76, .66); D0, D1, E1, G1 = (1.26, -1.74, .43), (1.86, -1.83, .49), (2.44, -1.95, .52), (2.84, -2.10, .66); H = .75
bk = lambda a, b, u: tuple(np.array(a) + (np.array(b) - np.array(a)) * u)
SA, nA = plat('skAR', A0, A1, D0, D1, .17, .10, 0, H, [0, .38, .74, 1], [.035, .15, .45, H], lambda i, j: ('chrome', TYT) if j == 0 else ('paint', CER) if i == 2 else ('paint', RED), .06); SB, nB = plat('skBR', A1, B1, D1, E1, .095, .060, 0, H, [0, .5, 1], [.035, .15, .42, H], lambda i, j: ('chrome', TYT) if j == 0 else ('paint', RED), .06); SC, nC = plat('skCR', B1, C1, E1, G1, .058, .024, 0, 1, [0, .5, 1], [.04, .20, .60, .96], lambda i, j: ('chrome', TYT) if j == 0 else ('paint', CER if i else RED), .1)
naA = lambda p: np.zeros_like(p) + nA; naB = lambda p: np.zeros_like(p) + nB; naC = lambda p: np.zeros_like(p) + nC
kl = lambda n_, S, a, b, u0, u1, g: plat(n_, S(0)(u0, H + .012), S(0)(u1, H + .012), S(0)(u0, 1.), S(0)(u1, 1.), g, g * .72, .0, 1, np.linspace(0, 1, a), [.12, .95], b, .0, 3, 0)
kl('klaR', SA, 4, lambda i, j: ('paint', RED), .03, .97, .070); kl('lotR', SB, 3, lambda i, j: ('chrome', WEG) if j else ('paint', RED), .04, .96, .046)
for n_, S, na, u0, u1 in (('skAR', SA, naA, .02, .98), ('skBR', SB, naB, .02, .98)):      # neon za krawędzią natarcia i przy zawiasie
    f = S(1); pas(n_, lambda a, b, f=f: f(a, b), u0, u1, .118, .142, na, wys=.007); pas(n_, lambda a, b, f=f: f(a, b), u0, u1, H - .022, H - .002, na, wys=.007)
for n_, S, na, us in (('skAR', SA, naA, (.22, .78)), ('skBR', SB, naB, (.5,))):      # gondolki siłowników klap
    for u in us:
        a, b, c = (S(-1)(u, v) for v in (.40, H, 1.)); d = b + (c - b) * .30; V = []; Lz = unit(d - a); w = np.cross(Lz, na(np.zeros(3))); nn = na(np.zeros(3)); nT = 9
        for t in np.linspace(0, 1, nT): r = .036 * math.sin(pi * t ** .75) ** .7 + .001; q = a + (d - a) * t - nn * .010; V += [q + r * (w * math.cos(k) * .75 + nn * math.sin(k) * 1.2) for k in np.arange(10) * pi / 5]
        F = [(j * 10 + i, j * 10 + (i + 1) % 10, (j + 1) * 10 + (i + 1) % 10, (j + 1) * 10 + i) for j in range(nT - 1) for i in range(10)]; V = np.array(V); q = V[list(F[42])]; s = np.cross(q[1] - q[0], q[2] - q[0]) @ (q.mean(0) - V[40:50].mean(0)); dod(n_, 'paint', V, F if s > 0 else [x[::-1] for x in F], RED)
for n_, a, b, r in (('skAR', A1, D1, .050), ('skBR', B1, E1, .032)):      # zawiasy między segmentami
    for t in np.linspace(.10, .92, 9): p, q = np.array(bk(a, b, t)), np.array(bk(a, b, t + .055)); th = prof_(np.array(t)) * (.10 if r > .04 else .06) + .012; walec(n_, 'chrome', (GUN, TYT, WEG)[int(t * 20) % 3], p, q, max(.012, th * .86), 12)
walec('skAR', 'chrome', GUN, (1.28, -.30, .43), (1.28, -1.50, .43), .078, 18); [walec('skAR', 'chrome', (ALU, BRZ)[k % 2], (1.28, -.34 - k * .19, .43), (1.28, -.39 - k * .19, .43), .088, 18) for k in range(7)]
m = rama(SA(1)(.17, .44) + nA * .003, nA, (0, 1, 0)); [klocek('skAR', 'chrome', WEG, m @ T_((0, -.10 + .034 * k, 0)), .13, .018, .010) for k in range(6)]; m = rama(SB(1)(.25, .30) + nB * .003, nB, (0, 1, 0)); [klocek('skBR', 'chrome', GUN, m @ T_((.03 * k - .03, 0, 0)), .014, .16, .007) for k in range(3)]
PIV.update(skAR=(1.26, -.9, .43), skBR=bk(A1, D1, .5), skCR=bk(B1, E1, .5)); ROD.update(skBR='skAR', skCR='skBR', klaR='skAR', lotR='skBR')
for n_, S, a, b in (('klaR', SA, .03, .97), ('lotR', SB, .04, .96)): p, q = S(0)(a, H + .02), S(0)(b, H + .02); PIV[n_] = tuple((p + q) / 2); OSIE[n_] = tuple(unit(q - p))
# końcówki: skierowana w górę płetwa i światła pozycyjne
walec('skCR', 'chrome', WEG, bk(C1, G1, -.10), bk(C1, G1, 1.12), .020, 12); przewod('skCR', 'glow', CY, [SC(1)(.04, v) + nC * .004 for v in (.10, .5, .92)], .005, 5, 3); walec('lamR', 'glow', (.16, 1, .28), bk(C1, G1, -.16), bk(C1, G1, .10), .0225, 12, .024); walec('lamR', 'glow', (.95, .97, 1), bk(C1, G1, 1.06), bk(C1, G1, 1.16), .0205, 10); PIV['lamR'] = bk(C1, G1, .5); ROD['lamR'] = 'skCR'
# ================= stateczniki V i kanardy =================
SL0, ST0, SL1, ST1 = (.99, -1.12, .71), (.99, -2.06, .69), (1.43, -1.86, 1.64), (1.43, -2.30, 1.62); HV = .68; pat = {(0, 1): CER, (2, 2): CER, (2, 1): CER}
SV, nV = plat('staR', SL0, SL1, ST0, ST1, .085, .036, 0, HV, [0, .34, .68, 1], [.04, .16, .42, HV], lambda i, j: ('chrome', TYT) if j == 0 else ('paint', CER if i == 2 else RED), .15, spod=lambda i, j: ('chrome', TYT) if j == 0 else ('paint', CER if i == 2 else RED)); kl_ = lambda: plat('steR', SV(0)(.04, HV + .012), SV(0)(.95, HV + .012), SV(0)(.04, 1.), SV(0)(.95, 1.), .040, .020, 0, 1, [0, .5, 1], [.12, .55, .95], lambda i, j: ('chrome', WEG) if i else ('paint', RED), .1, 2, 0, spod=lambda i, j: ('chrome', WEG) if i else ('paint', RED)); kl_(); p, q = SV(0)(.04, HV + .02), SV(0)(.95, HV + .02); PIV['steR'] = tuple((p + q) / 2); OSIE['steR'] = tuple(unit(q - p)); ROD['steR'] = 'staR'
for sg in (1, -1):
    f = SV(sg); na = lambda p, sg=sg: np.zeros_like(p) + nV * sg; pas('staR', lambda a, b: f(a, b), .03, .97, .135, .165, na, wys=.007)
    for _ in range(26):      # dalmatyńskie łaty na białych końcówkach
        u, v = rr.uniform(.71, .97), rr.uniform(.19, .64); r = rr.uniform(.010, .026); p, n, _s = normy(f, np.array([u]), np.array([v]), na); M_ = rama(p[0] + n[0] * .0062, n[0], (0, 0, 1)); fi = rr.uniform(0, 6); V = [tuple(M_ @ Vector((r * (1 + .22 * math.sin(3 * a + fi)) * math.cos(a), r * (1 + .22 * math.sin(2 * a + fi)) * math.sin(a), 0))) for a in np.arange(11) * 2 * pi / 11]; dod('staR', 'paint', V, [tuple(range(11))], BLK)
    P0, n0, _s = normy(f, np.array([.40]), np.array([.40]), na); M_ = rama(P0[0] + n0[0] * .0065, n0[0], (.44, -.30, .90))      # łapa
    for cx, cy, a, b in ((0, -.022, .040, .031), (-.047, .024, .015, .021), (-.017, .046, .015, .022), (.017, .046, .015, .022), (.047, .024, .015, .021)): dod('staR', 'paint', [tuple(M_ @ Vector((1.7 * (cx + a * math.cos(t)), 1.7 * (cy + b * math.sin(t)), 0))) for t in np.arange(14) * pi / 7], [tuple(range(14))], CER)
klocek('staR', 'chrome', WEG, rama((.985, -1.60, .705), (0, 0, 1), (0, 1, .03)), .15, 1.02, .055); nity('staR', dek, [], naZ); [walec('staR', 'chrome', ALU, (.985, y, .745), (.985, y - .06, .745), .048, 14) for y in (-1.25, -1.55, -1.85)]; walec('staR', 'chrome', WEG, SV(0)(1.012, -.05), SV(0)(1.012, 1.04), .017, 10); walec('staR', 'glow', (1, .02, .03), SV(0)(1.012, .98), SV(0)(1.012, 1.12), .0185, 10); PIV['staR'] = (.985, -1.6, .72)
kd = [(.34, 1.86, .365), (1.10, 1.42, .40), (.34, 1.38, .365), (1.10, 1.18, .40)]; SK, nK = plat('kanR', *kd[:2], kd[2], kd[3], .060, .022, 0, 1, [0, .5, 1], [.05, .22, .58, .95], lambda i, j: ('chrome', TYT) if j == 0 else ('chrome', WEG) if (i, j) == (0, 1) else ('paint', CER) if (i, j) == (1, 2) else ('paint', RED), .1); pas('kanR', lambda a, b: SK(1)(a, b), .06, .98, .195, .235, lambda p: np.zeros_like(p) + nK, wys=.007); walec('kanR', 'chrome', ALU, (.30, 1.58, .368), (.44, 1.58, .372), .045, 16); PIV['kanR'] = (.36, 1.58, .368)
# ================= owiewka przed Łatką =================
def owi(u, v): u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float)); a = u * 1.25; x = .35 * (1 - .20 * v) * np.sin(a) / math.sin(1.25); y0 = 1.31 - .24 * (1 - np.cos(a)); q = np.arcsin(np.clip(np.abs(x) / kW(y0), 0, 1) ** (1 / kX(y0))) / pi; z0 = kad(y0, q)[..., 2] - .012; return np.stack([x, y0 - .50 * v * (.55 + .45 * v), z0 + (.60 - .10 * u * u) * v * (1 - .08 * v)], -1)
naW = lambda p: p - np.stack([p[..., 0] * 0, p[..., 1] * 0 + .80, p[..., 0] * 0 + .80], -1); UU, VV = siatk(np.linspace(-.99, .99, 19), np.linspace(.03, .985, 11)); p, n, s = normy(owi, UU, VV, naW); dod('szy', 'chrome', p.reshape(-1, 3), czw(19, 11, s), (.02, .05, .06)); PIV['szy'] = PIV['owi'] = (0, 1.24, .74); ROD['szy'] = 'owi'
gz = lambda pts, r, mat='chrome', c=WEG, n=8: przewod('owi', mat, c, pts, r, n, 3); gz([owi(u, .0) + [0, .004, .010] for u in np.linspace(-1, 1, 13)], .017); gz([owi(u, 1.) for u in np.linspace(-1, 1, 13)], .010); gz([owi(u, 1.) + [0, .010, .006] for u in np.linspace(-.93, .93, 13)], .0045, 'glow', CY, 5); [gz([owi(s * 1., v) for v in np.linspace(0, 1, 6)], .013) for s in (-1, 1)]; [gz([owi(s * .46, v) + [0, .002, 0] for v in np.linspace(0, 1, 6)], .007) for s in (-1, 1)]
for u in np.linspace(-.9, .9, 9): p = owi(u, .02); klocek('owi', 'chrome', ALU, rama(p + [0, .018, -.004], (0, .5, 1), (1, 0, 0)), .022, .03, .012)
# ================= podwozie do stania na pasie =================
def kolko(node, c, r, w):
    x, y, z = c; prof = [(-w / 2, r * .62), (-w / 2, r * .90), (-w * .34, r), (w * .34, r), (w / 2, r * .90), (w / 2, r * .62)]; V = [(x + a, y + q * math.cos(t), z + q * math.sin(t)) for a, q in prof for t in np.arange(26) * 2 * pi / 26]; F = [(j * 26 + k, (j + 1) * 26 + k, (j + 1) * 26 + (k + 1) % 26, j * 26 + (k + 1) % 26) for j in range(5) for k in range(26)]; q = np.array(V)[list(F[54])]; s = np.cross(q[1] - q[0], q[2] - q[0]) @ (q.mean(0) - np.array(c)); dod(node, 'rubber', V, F if s > 0 else [f[::-1] for f in F], BLK); walec(node, 'chrome', ALU, (x - w * .46, y, z), (x + w * .46, y, z), r * .66, 20); walec(node, 'chrome', WEG, (x - w * .56, y, z), (x + w * .56, y, z), r * .30, 14); [pier_x(node, x + d * w * .47, y, z, r * .50) for d in (-1, 1)]
def pier_x(node, x, y, z, r): V = [(x + .004 * math.cos(b), y + (r + .004 * math.sin(b)) * math.cos(t), z + (r + .004 * math.sin(b)) * math.sin(t)) for t in np.arange(20) * pi / 10 for b in np.arange(5) * 2 * pi / 5]; F = [(i * 5 + j, ((i + 1) % 20) * 5 + j, ((i + 1) % 20) * 5 + (j + 1) % 5, i * 5 + (j + 1) % 5) for i in range(20) for j in range(5)]; q = np.array(V)[list(F[0])]; s = np.cross(q[1] - q[0], q[2] - q[0]) @ (q.mean(0) - np.array([x, y + r, z])); dod(node, 'glow', V, F if s > 0 else [f[::-1] for f in F], CY)
ZP = -.60      # poziom pasa pod wysuniętym podwoziem
for n_, x, y, zg, r in (('podF', 0, 1.42, .0, .125), ('nogR', .90, -.95, -.02, .150)):
    walec(n_, 'chrome', WEG, (x, y, zg + .06), (x, y - .05, ZP + r + .22), .040, 18); walec(n_, 'chrome', CHR, (x, y - .04, ZP + r + .26), (x, y - .07, ZP + r + .02), .026, 16); [walec(n_, 'chrome', c_, (x, y - .05 * t - .0, zg + .06 - t * .30), (x, y - .05 * t, zg + .02 - t * .30), .047, 18) for t, c_ in ((.1, ALU), (.8, BRZ))]; walec(n_, 'chrome', TYT, (x - .10, y - .07, ZP + r), (x + .10, y - .07, ZP + r), .022, 12); [kolko(n_, (x + s * .075, y - .07, ZP + r), r, .070) for s in (-1, 1)]
    silownik(n_, (x, y - .34, zg + .05), (x, y - .055, ZP + r + .24), .018); przewod(n_, 'rubber', BLK, [(x + .045, y, zg), (x + .055, y - .02, zg - .15), (x + .04, y - .05, ZP + r + .08)], .008, 6, 4); walec(n_, 'glow', (.9, .95, 1), (x, y + .045, zg - .16), (x, y + .062, zg - .16), .034, 14); walec(n_, 'chrome', WEG, (x, y - .0, zg - .16), (x, y + .05, zg - .16), .040, 14)
    for s in (-1, 1): m4 = rama((x + s * .13, y - .02, zg - .10), (s, 0, .10), (0, 1, 0)); klocek(n_, 'chrome', WEG, m4, .26, .30, .012); klocek(n_, 'paint', RED, m4 @ T_((0, 0, .010)), .22, .26, .008)
    PIV[n_] = (x, y, zg + .04)
# ================= odbicie na lewą stronę, wypalanie, zapis =================
zlej()
for o in [o for o in WSZ if 'R' in o['node']]:
    me = o.data; n = len(me.vertices); v = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3) * [-1, 1, 1]; c = np.empty(n * 4, np.float32); me.color_attributes['Col'].data.foreach_get('color', c); c = c.reshape(-1, 4)[:, :3]
    if o['node'] == 'lamR': c = np.where((c[:, 1:2] > .9) & (c[:, :1] < .5), np.array([[1, .02, .03]]), c)
    me2 = bpy.data.meshes.new('l'); me2.from_pydata(v.tolist(), [], [tuple(p.vertices)[::-1] for p in me.polygons]); obj(o['node'].replace('R', 'L'), o['mat'], me2, c)
napis('burR0', 'ŁATKA', bur, naK, .56, .39, .115, 1); napis('burL0', 'ŁATKA', lambda y, v: bur(y, v) * [-1, 1, 1], naK, .56, .39, .115, -1); zlej()
for n_ in [n for n in PIV if 'R' in n]: PIV[n_.replace('R', 'L')] = (-PIV[n_][0], *PIV[n_][1:])
for n_ in [n for n in OSIE]: OSIE[n_.replace('R', 'L')] = (OSIE[n_][0], -OSIE[n_][1], -OSIE[n_][2])
for n_ in [n for n in ROD if 'R' in n]: ROD[n_.replace('R', 'L')] = ROD[n_].replace('R', 'L')
i0 = _z.index("PIV = dict(body", _b); i1 = _z.index('\n', i0); _e = _z[_b:i0] + _z[i1:]; _e = _e.replace('primitive_plane_add(size=8, location=(0, 0, -.005))', 'primitive_plane_add(size=60, location=(0, 0, -3))').replace('cycles.samples = 48', "cycles.samples = int(os.environ.get('AO_PROBKI', 48))").replace('rider-mesh.json', 'odrzut-mesh.json').replace('rider.json', 'odrzut.json').replace("f'rider{i}.png'", "f'odrzut{i}.png'")
_e = _e.replace("for k, v in PIV.items()})", "for k, v in PIV.items()}, osie={k: [float(v[0]), float(v[2]), -float(v[1])] for k, v in OSIE.items()}, rodzic=ROD)").replace('k: [v[0], v[2], -v[1]]', 'k: [float(v[0]), float(v[2]), -float(v[1])]')
_e = _e.replace('b64encode(blob)', "b64encode(__import__('zlib').compress(blob, 9))")      # plik spakowany (deflate), rozpakowuje go wczytajOdrzut() w web/odrzut.js
exec(_e)
