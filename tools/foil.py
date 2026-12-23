"""Pływający na e-foilu: deska z masztem i skrzydłami oraz postać w piance i kamizelce do skórowania na GPU. Użycie: python foil.py <fonty> <web/assets> <roboczy> [--preview]
Narzędzia do brył pochodzą z rider.py. Postać stoi w pozie spoczynkowej (kolana i łokcie lekko ugięte) przodem do +Y, Z w górę, podeszwy: z = 0; deska osobno, tafla wody: z = 0.
Wierzchołek: położenie, normalna, kolor + cień, materiał (szorstkość, metal, lakier, rodzaj), uv szwów, 4 kości i 4 wagi. Rysunek szwów, zamków, zarostu i włosów robi shader w web/foil.js."""
import sys
from pathlib import Path
_z = (Path(__file__).parent / 'rider.py').read_text(); exec(_z[:_z.index('RED, BLK')])
from scipy.ndimage import map_coordinates, gaussian_filter
OLIWK, SPOD, WEGL, PIANKA, KAMIZ, GUMA = (.235, .245, .135), (.05, .054, .046), (.018, .019, .021), (.020, .021, .024), (.235, .228, .178), (.014, .014, .015); SKORA, WLOSY = (.60, .365, .275), (.155, .100, .062); DK = .60
ROD = dict(zwykly=0, pianka=1, kamizelka=2, skora=3, glowa=4, oko=5, swiatlo=6, mata=7, but=8, dlon=9)
v3 = lambda *a: np.array(a, float); jed = lambda a: np.asarray(a, float) / np.linalg.norm(a); st = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
# ---- szkielet w pozie spoczynkowej; prawa strona = +X ----
UDO, GOL, RAM, PRZ = .435, .425, .295, .262; dU, dG, dR, dF = jed((.09, .36, -.93)), jed((.05, -.36, -.93)), jed((.62, .02, -.78)), jed((.36, .50, -.79))
BIO, BRK, OBJ = v3(.095, 0, .895), v3(.185, -.012, 1.405), v3(.035, 0, 1.41); KOL = BIO + UDO * dU; KOS = KOL + GOL * dG; LOK = BRK + RAM * dR; NAD = LOK + PRZ * dF; STP = jed((.13, 1, 0)); HC = v3(0, .036, 1.640)
KO = ['miednica', 'tulow', 'klatka', 'szyja', 'glowa'] + [n + s for s in 'LP' for n in ('bark', 'ramie', 'przedramie', 'dlon', 'udo', 'golen', 'stopa')]; NR = {n: i for i, n in enumerate(KO)}
ROZ = dict(tulow='miednica', klatka='tulow', szyja='klatka', glowa='szyja'); STAW = dict(miednica=(0, 0, .945), tulow=(0, -.005, 1.045), klatka=(0, -.012, 1.20), szyja=(0, -.022, 1.465), glowa=(0, .002, 1.555))
for s, z_ in (('L', -1), ('P', 1)):
    for n, p, r in (('bark', OBJ, 'klatka'), ('ramie', BRK, 'bark' + s), ('przedramie', LOK, 'ramie' + s), ('dlon', NAD, 'przedramie' + s), ('udo', BIO, 'miednica'), ('golen', KOL, 'udo' + s), ('stopa', KOS, 'golen' + s)): STAW[n + s] = tuple(p * (z_, 1, 1)); ROZ[n + s] = r
def odc(p, a, b): d = b - a; t = np.clip((p - a) @ d / (d @ d), 0, 1); return np.linalg.norm(p - a - t[:, None] * d, axis=1)
def wagi(p, reka=1):      # wyłącznie funkcja położenia: pianka i kamizelka zginają się jednakowo, więc nic nie przebija
    p = np.asarray(p, float); W = np.zeros((len(p), len(KO))); q = p * (1, 1, 1); q[:, 0] = np.abs(p[:, 0]); L = p[:, 0] < 0; z = p[:, 2]
    a, b, c, d = st(.985, 1.105, z), st(1.125, 1.275, z), st(1.435, 1.505, z), st(1.515, 1.575, z)
    for n, w in (('miednica', 1 - a), ('tulow', a * (1 - b)), ('klatka', b * (1 - c)), ('szyja', c * (1 - d)), ('glowa', d)): W[:, NR[n]] = w
    bk = st(.045, .155, q[:, 0]) * st(1.23, 1.39, z) * (1 - st(1.46, 1.50, z)); al = (q - BRK) @ jed(dR + (.75, 0, .1)); rk = reka * st(-.065, .065, al) * np.maximum(1 - st(.075, .118, odc(q, BRK, LOK)), st(.24, .27, q[:, 0]))
    lk = st(-.05, .05, (q - LOK) @ jed(dR + dF)); nd = st(-.028, .022, (q - NAD) @ dF); lk = np.where(rk > .5 * reka, lk, 0); ng = st(-.05, .095, (q - BIO) @ jed(dU + (0, 0, -.3))) * (1 - rk); kl = st(-.06, .06, (q - KOL) @ jed(dU + dG)); ks = st(-.035, .035, (q - KOS) @ jed((0, .5, -.86)))
    W *= (1 - np.maximum(ng, 0))[:, None]
    for s, m in (('L', L), ('P', ~L)):
        k = m.astype(float); u = st(-.02, .02, p[:, 0] * (1 if s == 'P' else -1)); B = NR['bark' + s]; g_ = bk * k; W *= (1 - g_)[:, None]; W[:, B] += g_ * (1 - ng); g_ = rk * k; W *= (1 - g_)[:, None]
        for n, w in (('ramie', 1 - lk), ('przedramie', lk * (1 - nd)), ('dlon', lk * nd)): W[:, NR[n + s]] += g_ * w
        for n, w in (('udo', 1 - kl), ('golen', kl * (1 - ks)), ('stopa', kl * ks)): W[:, NR[n + s]] += ng * u * w
    W /= W.sum(1, keepdims=True); return W
def szwy(p):      # u: odsunięcie w przód od osi kończyny (szew boczny biegnie po u = 0), v: droga wzdłuż ręki od 0, wzdłuż nogi od -.6 w dół, tułów -.3
    q = np.array(p, float); q[:, 0] = np.abs(q[:, 0]); W = wagi(p); r = lambda n: W[:, NR[n + 'L']] + W[:, NR[n + 'P']]; n_ = lambda d: jed(v3(0, 1, 0) - d * d[1]); U = np.zeros(len(p)); V = np.zeros(len(p)); R = W[:, :5].sum(1) + r('bark'); U += R * q[:, 1]; V += R * -.3
    for n, a, d, s, z_ in (('ramie', BRK, dR, 0, 1), ('przedramie', LOK, dF, RAM, 1), ('dlon', LOK, dF, RAM, 1), ('udo', BIO, dU, -.6, -1), ('golen', KOL, dG, -.6 - UDO, -1), ('stopa', KOL, dG, -.6 - UDO, -1)): w = r(n); U += w * ((q - a) @ n_(d)); V += w * (s + z_ * ((q - a) @ d))
    return np.stack([U, V], 1)
# ---- bryły ----
CZ = []
def czesc(wez, v, t, n, kol, rod='zwykly', r=.6, m=0, l=0, uv=None, w=None):
    k = np.empty((len(v), 3)); k[:] = kol; mt = np.empty((len(v), 4)); mt[:] = (r, m, l, ROD[rod] * 20 / 255); W = np.zeros((len(v), len(KO))) if w is None else w; CZ.append(dict(wez=wez, v=np.asarray(v, float), t=np.asarray(t, int), n=n, kol=k, mt=mt, uv=np.zeros((len(v), 2)) if uv is None else uv, w=W)); return CZ[-1]
def ell(P, c, r): r = np.array(r, np.float32); q = (P - np.array(c, np.float32)) / r; a = np.linalg.norm(q, axis=-1); b = np.linalg.norm(q / r, axis=-1) + 1e-9; return a * (a - 1) / b
def smax(a, b, k): return -smin(-a, -b, k)
def siec(f, lo, h, cel, ukryj=None, gl=3):
    """siatka z pola: ukryte trójkąty wypadają przed upraszczaniem, normalne z gradientu pola, więc drobny relief przeżywa uproszczenie"""
    f = np.asarray(f, np.float32); lo = np.array(lo, float); v, t, _, _ = marching_cubes(f, 0, spacing=(h, h, h)); v = v + lo
    if ukryj is not None: u = ukryj(v); t = t[~u[t].all(1)]; k, inv = np.unique(t, return_inverse=True); v = v[k]; t = inv.reshape(-1, 3)
    me = bpy.data.meshes.new('t'); me.from_pydata(v.tolist(), [], t.tolist()); o = bpy.data.objects.new('t', me); sc.collection.objects.link(o); s = o.modifiers.new('s', 'SMOOTH'); s.iterations = gl; s.factor = .5; d = o.modifiers.new('d', 'DECIMATE'); d.ratio = min(1, cel / len(t))
    m2 = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); v, t = tabl(m2); g = np.gradient(gaussian_filter(f, .8)); q = ((v - lo) / h).T; n = np.stack([map_coordinates(a, q, order=1, mode='nearest') for a in g], 1); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    fn = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])
    if (fn * n[t[:, 0]]).sum() < 0: t = t[:, ::-1]
    return v, t, n
def tabl(me): me.calc_loop_triangles(); v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', t); return v.reshape(-1, 3).astype(float), t.reshape(-1, 3)
def prosta(wez, o, rod='zwykly', r=.6, m=0, l=0, kosc=None, ostre=.75):      # bryła z narzędzi rider.py jako część, twarde krawędzie rozdzielone
    v, t = tabl(o.data); c = np.empty(len(v) * 4, np.float32); o.data.color_attributes['Col'].data.foreach_get('color', c); c = c.reshape(-1, 4)[:, :3]; fn = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); N_ = np.zeros_like(v)
    for k in range(3): np.add.at(N_, t[:, k], fn)
    N_ /= np.linalg.norm(N_, axis=1, keepdims=True) + 1e-12; u = fn / (np.linalg.norm(fn, axis=1, keepdims=True) + 1e-12); L = t.reshape(-1); ln = N_[L]; un = np.repeat(u, 3, 0); ln = np.where(((ln * un).sum(1) < ostre)[:, None], un, ln); key = np.concatenate([v[L].round(5), ln.round(2)], 1); _, fi, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    w = None
    if kosc: w = np.zeros((len(fi), len(KO))); w[:, NR[kosc]] = 1
    WSZ.clear(); return czesc(wez, v[L][fi], inv.reshape(-1, 3), ln[fi], c[L][fi], rod, r, m, l, None, w)
def szum(P, s, ziarno=0): return (np.sin(P @ np.array((s, .63 * s, -.4 * s)) + ziarno) + np.sin(P @ np.array((-.55 * s, s * .9, .5 * s)) + 1.7 * ziarno) + np.sin(P @ np.array((.35 * s, -.5 * s, 1.1 * s)) + 2.3)) / 3
def lustrz(P): q = P.copy(); q[..., 0] = np.abs(q[..., 0]); return q
# ---- tułów, nogi i ręce w piance (pole symetryczne) ----
lo, h = (-.62, -.24, .05), .0072; P_ = grid(lo, (.62, .36, 1.56), h); X = lustrz(P_); PE = X.reshape(-1, 3)
def tors(Q):
    c = lambda *a, sq=(1, 1, 1): cone(Q, *a, sq)
    f = ell(Q, (0, -.005, .925), (.168, .122, .125)); f = smin(f, c((0, .008, .98), (0, .002, 1.12), .118, .122, sq=(1.26, 1, 1)), .06); f = smin(f, ell(Q, (0, .004, 1.255), (.178, .138, .185)), .06); f = smin(f, ell(Q, (.075, .068, 1.292), (.092, .062, .070)), .05)      # brzuch, żebra, klatka piersiowa
    f = smin(f, ell(Q, (.092, -.060, 1.30), (.088, .068, .130)), .05); f = smin(f, c((.02, -.022, 1.475), (.150, -.018, 1.418), .050, .046), .06); f = smin(f, ell(Q, (.078, -.072, .885), (.088, .078, .098)), .05); return f      # plecy, kaptury, pośladki
TOR = tors(X); f = TOR; c = lambda *a, sq=(1, 1, 1): cone(X, *a, sq); e_ = lambda t, a, d: tuple(a + t * d)
g_ = c((0, -.024, 1.44), (0, .004, 1.60), .0815, .0785); f = smin(f, g_, .035)      # szyja w kołnierzu
n1 = lambda d: jed(v3(0, 1, 0) - d * d[1]); FU, FG, FR, FF = map(n1, (dU, dG, dR, dF)); M = UDO
g_ = c(BIO + (.004, -.004, .0), BIO + dU * .20, .098, .086); g_ = smin(g_, c(BIO + dU * .20, KOL - dU * .02, .086, .060), .03); g_ = smin(g_, c(BIO + dU * .10 + FU * .030, KOL - dU * .09 + FU * .018, .066, .050), .03); g_ = smin(g_, c(BIO + dU * .14 - FU * .030, KOL - dU * .06 - FU * .012, .060, .046), .03); g_ = smin(g_, ell(X, KOL + FU * .012 + (0, .008, 0), (.050, .050, .056)), .025)
g_ = smin(g_, c(KOL, KOL + dG * .13, .055, .055), .03); g_ = smin(g_, c(KOL + dG * .06 - FG * .020 + (.006, 0, 0), KOL + dG * .20 - FG * .016, .050, .046), .03); g_ = smin(g_, c(KOL + dG * .13, KOS, .053, .040), .03); NOG = g_; f = smin(f, g_, .045)
g_ = ell(X, BRK + (.006, -.002, -.018), (.070, .068, .078)); g_ = smin(g_, c(BRK, BRK + dR * .16, .058, .055), .03); g_ = smin(g_, c(BRK + dR * .10 + FR * .014, BRK + dR * .21 + FR * .012, .044, .042), .03); g_ = smin(g_, c(BRK + dR * .10 - FR * .016, BRK + dR * .20 - FR * .010, .044, .040), .03); g_ = smin(g_, c(BRK + dR * .16, LOK, .053, .043), .03)
g_ = smin(g_, c(LOK, LOK + dF * .09, .043, .047), .025); g_ = smin(g_, c(LOK + dF * .09, NAD + dF * .012, .047, .0315), .03); f = smin(f, g_, .040)
_uv = szwy(P_.reshape(-1, 3)[np.abs(f.ravel()) < .03]); m = np.abs(f) < .03; U, V = _uv[:, 0], _uv[:, 1]; q = P_[m]; fal = np.zeros(len(q)); az = np.sin(q @ np.array((31., 17, 9)) + 2) * 1.4      # fałdy: zagięcia, pachy, pas
for v0, sz, am in ((RAM, .075, .0040), (.03, .05, .0022), (.50, .055, .0026), (-.6 - UDO, .10, .0044), (-.66, .06, .0030), (-1.40, .06, .0026)): fal += am * np.exp(-((V - v0) / sz) ** 2) * np.sin(V * 2 * np.pi / .030 + az + U * 22)
fal += .0030 * np.exp(-((q[:, 2] - 1.0) / .05) ** 2) * (V > -.45) * (V < -.2) * np.sin(q[:, 2] * 210 + az); f[m] += fal * .62
mank = np.where(X[..., 0] > .30, (X - NAD) @ dF.astype(np.float32), -1); f = smax(f, mank - .006, .006); f = smax(f, (X - np.array((0, -.004, 1.538), np.float32)) @ jed((0, .12, 1)).astype(np.float32), .008)
BODY = f; pole = lambda F, lo, h: (lambda v: map_coordinates(F, ((np.asarray(v) - np.array(lo)) / h).T, order=1, mode='nearest'))
# ---- kamizelka: grubsza skorupa na torsie, panele z pianki, wycięcia obszyte lamówką ----
def wyc(p):      # < 0 wewnątrz kamizelki; odległość do brzegu
    q = np.array(p, float); q[..., 0] = np.abs(q[..., 0]); x, y, z = q[..., 0], q[..., 1], q[..., 2]; r = q - v3(.19, -.012, 1.392); ax = jed((1, 0, -.12)); t = r @ ax; pa = .104 - np.linalg.norm((r - t[..., None] * ax) * (1, 1.05, .92), axis=-1); pa = np.minimum(pa, x - .134)
    sz = .088 - np.hypot(x * .96, (y + .022)); v_ = np.where(y > 0, (.030 + np.maximum(z - 1.285, 0) * .30 - x) * .95, -1); v_ = np.where(z > 1.285, v_, -(np.hypot(np.maximum(x - .030, 0), 1.285 - z) + .0) - .0); v_ = np.where(y > .02, v_, -1); return np.maximum(np.maximum(pa, np.where(z > 1.33, sz, -1)), np.maximum(v_, .952 - z - .012 * (y < 0)))
x, y, z = X[..., 0], X[..., 1], X[..., 2]; row = lambda d, s: np.exp(-(d / s) ** 2)
gr = .024 - .009 * np.maximum(np.maximum(row(z - 1.045, .010), row(z - 1.165, .010) * (np.abs(y) > .0)), np.where(y > 0, np.maximum(row(x - .118 - (z - 1.1) * .10, .009), row(x, .016)), np.maximum(row(x - .070, .009), 0)))
WY = wyc(P_); f = smax(TOR - gr, WY, .014); kv, kt, kn = siec(f, lo, h, 4700, lambda v, b=pole(BODY, lo, h): b(v) < -.010); czesc('cialo', kv, kt, kn, KAMIZ, 'kamizelka', .86, uv=np.stack([-wyc(kv), kv[:, 2]], 1), w=wagi(kv, .3)); KAMP = pole(f, lo, h)
bt = lambda v: (np.array(v)[:, 2] < .16)
v, t, n = siec(BODY, lo, h, 11600, lambda v: (KAMP(v) < -.014) | (v[:, 2] < .15)); czesc('cialo', v, t, n, PIANKA, 'pianka', .60, uv=szwy(v), w=wagi(v))
# suwaki przy zamkach kamizelki
def napow(x, z, o=.0): y = np.linspace(.05, .24, 300); f_ = KAMP(np.stack([y * 0 + x, y, y * 0 + z], 1)); return (x, float(y[np.argmax(f_ > 0)]) + o, z)
for x_, z_ in ((0, 1.262), (.062, 1.200)): p = v3(*napow(x_, z_, .003)); prosta('cialo', cube('cialo', 'chrome', (.10, .10, .10), p, (.010, .006, .014), .002), r=.35, m=1, kosc='klatka'); prosta('cialo', path('cialo', 'rubber', (.03, .03, .03), [p + (0, .004, -.004), p + (.002, .006, -.022), p + (0, .004, -.040)], .0026, 4), kosc='klatka')
# ---- buty neoprenowe ----
fw, bk_ = STP, jed((1, -.13, 0)); lo, h = tuple(KOS + (-.085, -.12, -.105)), .0050; G = grid(lo, tuple(KOS + (.115, .25, .13)), h); L = np.stack([(G - KOS) @ bk_, (G - KOS) @ fw, G[..., 2] - KOS[2]], -1).astype(np.float32); s_ = np.array(dG @ np.stack([bk_, fw, v3(0, 0, 1)], 1)); K = lambda a, b, ra, rb, sq=(1, 1, 1): cone(L, a, b, ra, rb, sq)
f = K((0, 0, 0), tuple(-s_ * .115), .049, .0555); f = smin(f, ell(L, (0, -.036, -.052), (.036, .046, .046)), .03); f = smin(f, K((0, .010, -.026), (.002, .118, -.060), .044, .031, (1.12, 1, 1)), .035); f = smin(f, ell(L, (.004, .125, -.064), (.050, .060, .034)), .025); f = smin(f, ell(L, (-.004, .165, -.068), (.042, .042, .027)), .02)
f += .0016 * np.sin(L[..., 2] * 260 + 3 * L[..., 0] * 20) * np.exp(-((L[..., 2] + .0) / .03) ** 2); pod = ell(L * np.array((1, 1, 1), np.float32), (.002, .058, -.085), (.056, .150, .030)); f = smin(f, np.maximum(pod, L[..., 2] + .070), .004); f = smax(f, -L[..., 2] - .093, .004); f = smax(f, L[..., 2] - .100, .008)
bv, bt, bn = siec(f, lo, h, 1300)
for s, z_ in (('L', -1), ('P', 1)):
    v = bv * (z_, 1, 1); c_ = np.where((bv[:, 2] < .027)[:, None], GUMA, v3(.026, .027, .030)); w = wagi(v); czesc('cialo', v, bt if z_ > 0 else bt[:, ::-1], bn * (z_, 1, 1), c_, 'but', .66, uv=szwy(v), w=w)
# ---- dłonie: układ własny u = palce, k = kciuk, w = wnętrze ----
def dlon(chwyt):
    a = NAD; u = dF; k = jed(v3(0, 1, .10) - u * (v3(0, 1, .10) @ u)); w = np.cross(u, k); w = w if w[0] < 0 else -w; B = np.stack([k, w, u]); ln = .135 if chwyt else .215; hh = .0030; G = grid((-.072, -.050, -.045), (.085, .085, ln), hh); C = lambda a, b, ra, rb, sq=(1, 1, 1): cone(G, a, b, ra, rb, sq)      # osie siatki: k, w, u
    f = C((0, 0, -.030), (0, .001, .012), .0275, .0265, (1.10, .84, 1)); f = smin(f, C((-.022, .001, .022), (-.027, .002, .078), .0150, .0125), .02); f = smin(f, C((.020, .001, .022), (.026, .000, .084), .0155, .0128), .02); f = smin(f, C((0, .000, .02), (0, -.001, .086), .0165, .0130, (1.2, 1, 1)), .02); f = smin(f, ell(G, (.026, .012, .038), (.017, .016, .032)), .014); f = smin(f, ell(G, (-.026, .010, .038), (.012, .013, .030)), .014)
    PAL = ((.0305, .041, .024, .021, .0093, .16), (.0105, .046, .028, .022, .0096, .04), (-.0100, .042, .026, .021, .0092, -.06), (-.0290, .033, .020, .018, .0080, -.18)); ug = ((1.05, 1.35, .85),) * 4 if chwyt else ((.16, .26, .16), (.24, .34, .22), (.34, .44, .28), (.42, .50, .32))
    for (x0, l1, l2, l3, r, roz_), (g1, g2, g3) in zip(PAL, ug):
        p = np.array((x0, 0, .084 - .30 * max(0, -x0) - .10 * abs(x0))); kat = 0; roz_ = roz_ * (.25 if chwyt else 1); f = smin(f, ell(G, p + (0, -.004, 0), (r * 1.05, r * 1.02, r * 1.15)), .008)
        for l_, g_, r0, r1 in ((l1, g1, r, r * .94), (l2, g2, r * .96, r * .88), (l3, g3, r * .90, r * .76)): kat += g_; d = np.array((math.sin(roz_), math.sin(kat) * math.cos(roz_), math.cos(kat) * math.cos(roz_))); e = p + d * l_; f = smin(f, C(p, e, r0, r1), .0035); p = e
    if chwyt: kc = ((.034, .012, .026), (.052, .030, .050), (.046, .050, .072), (.030, .056, .088))
    else: kc = ((.030, .010, .022), (.052, .021, .052), (.064, .027, .084), (.070, .030, .110))
    for i, (a_, b_) in enumerate(zip(kc, kc[1:])): f = smin(f, C(a_, b_, (.0145, .0112, .0100)[i], (.0112, .0102, .0082)[i]), .008)
    v, t, n = siec(f, (-.072, -.050, -.045), hh, 2300, lambda v: v[:, 2] < -.026, 2); return v @ B + a, t if np.linalg.det(B) > 0 else t[:, ::-1], n @ B, B
def kdl(v): return np.array(SKORA) * (1 + .05 * szum(v, 90)[:, None]) * (.98, .96, .96)
v, t, n, B = dlon(0); cz_ = lambda v, t, n, z_: czesc('cialo', v * (z_, 1, 1), t if z_ > 0 else t[:, ::-1], n * (z_, 1, 1), kdl(v), 'dlon', .55, w=wagi(v * (z_, 1, 1))); cz_(v, t, n, -1)
v, t, n, B = dlon(1); cz_(v, t, n, 1); hv = lambda k, w, u: tuple(np.array((k, w, u)) @ B + NAD)      # pilot: uchwyt w garści, głowica z ekranem nad kciukiem, spust pod palcem wskazującym
prosta('cialo', cyl('cialo', 'rubber', (.03, .032, .036), hv(-.052, .026, .090), hv(.050, .024, .092), .0165, .006, 18), r=.5, kosc='dlonP'); prosta('cialo', cyl('cialo', 'rubber', (.022, .023, .026), hv(.046, .022, .094), hv(.074, .014, .094), .0200, .008, 20, .0235), r=.4, kosc='dlonP'); prosta('cialo', cyl('cialo', 'glow', (.10, .85, .55), hv(.0735, .014, .094), hv(.0752, .0135, .094), .0125, 0, 14), 'swiatlo', kosc='dlonP')
prosta('cialo', path('cialo', 'rubber', (.05, .05, .055), [hv(-.050, .026, .090), hv(-.066, .024, .060), hv(-.050, .020, .010), hv(-.030, .018, -.012)], .0024, 6), kosc='dlonP')
zg = lambda t, r_=0: tuple((NAD + dF * t) * (-1, 1, 1)); prosta('cialo', cyl('cialo', 'rubber', (.05, .10, .24), zg(-.040), zg(-.016), .0365, .003, 24), r=.55, kosc='przedramieL'); o_ = jed(v3(1, 0, .3) - dF * (v3(1, 0, .3) @ dF)); pz = (NAD - dF * .028 + o_ * .036) * (-1, 1, 1); prosta('cialo', cyl('cialo', 'chrome', (.10, .11, .13), pz - o_ * (-1, 1, 1) * .004, pz + o_ * (-1, 1, 1) * .006, .020, .003, 20), r=.25, m=1, kosc='przedramieL'); prosta('cialo', cyl('cialo', 'paint', (.008, .010, .014), pz + o_ * (-1, 1, 1) * .006, pz + o_ * (-1, 1, 1) * .0068, .0165, 0, 20), r=.12, kosc='przedramieL')
# ---- głowa ----
lo, h = (-.096, -.128, -.165), .00165; G = grid(lo, (.096, .134, .134), h); X = lustrz(G); K = lambda a, b, ra, rb, sq=(1, 1, 1): cone(X, a, b, ra, rb, sq); E = lambda c, r: ell(X, c, r); x, y, z = X[..., 0], X[..., 1], X[..., 2]
f = E((0, -.017, .034), (.0765, .0975, .081)); f = smin(f, E((0, .022, -.026), (.0650, .0670, .078)), .030); f = smin(f, K((.0560, -.004, -.044), (.0260, .066, -.090), .0190, .0160), .026); f = smin(f, E((0, .0765, -.0935), (.0235, .0165, .0150)), .018); f = smin(f, K((0, -.030, -.06), (0, -.050, -.20), .0615, .065), .030)      # czaszka, twarz, żuchwa, broda, kark
f = smin(f, E((.0445, .0560, -.0240), (.0220, .0230, .0190)), .020); f = smin(f, E((.0330, .0640, -.0480), (.0240, .0220, .0240)), .018); f = smin(f, K((.013, .0815, .0185), (.044, .0660, .0200), .0100, .0095), .016); f = smax(f, -E((.0330, .0970, .0000), (.0185, .0135, .0100)), .012)      # kości policzkowe, łuk brwiowy, oczodół
f = smin(f, K((0, .0850, .010), (0, .1015, -.0270), .0074, .0090), .010); f = smin(f, E((0, .1050, -.0310), (.0108, .0105, .0092)), .008); f = smin(f, E((.0122, .0975, -.0350), (.0070, .0100, .0076)), .006); f = smax(f, -E((.0062, .1020, -.0435), (.0030, .0045, .0032)), .003)      # nos
OKO = (.0315, .0725, .0000); q = X - np.array(OKO, np.float32); f = smin(f, np.linalg.norm(q, axis=-1) - .0139, .0050); xs = q[..., 0]; zs = q[..., 2] - .06 * xs - .0002; alm = np.abs(zs + .0002) - np.where(zs > 0, .0037, .0037) * np.clip(1 - (np.abs(xs) / .0142) ** 2.2, -1, 1); f = smax(f, -np.maximum(alm * .85, .0735 - y), .0012)
f = smax(f, -K((.0205, .0885, .0082), (.0315, .0895, .0102), .0009, .0011), .0022); f = smax(f, -K((.0315, .0895, .0102), (.0435, .0800, .0080), .0011, .0008), .0022); f = smax(f, -K((.0230, .0880, -.0110), (.0400, .0830, -.0120), .0010, .0010), .006)      # fałda powieki i pod okiem
zu = lambda x: -.0615 + 6.2 * x * x; yu = lambda x: .0955 - 11.5 * x * x; XS = np.linspace(0, .0262, 7)      # usta w lekkim uśmiechu
f = smin(f, E((0, .0760, -.0560), (.0300, .0205, .0270)), .014)
for a_, b_ in zip(XS, XS[1:]): k = 1 - (a_ / .028) ** 2; k2 = 1 - (b_ / .028) ** 2; f = smin(f, K((a_, yu(a_) - .0002, zu(a_) + .0036 * k + .0006), (b_, yu(b_) - .0002, zu(b_) + .0036 * k2 + .0006), .0014 + .0024 * k, .0014 + .0024 * k2), .0035); f = smin(f, K((a_, yu(a_) - .0008, zu(a_) - .0048 * k - .0004), (b_, yu(b_) - .0008, zu(b_) - .0048 * k2 - .0004), .0014 + .0034 * k, .0014 + .0034 * k2), .0035)
for a_, b_ in zip(XS, XS[1:]): f = smax(f, -K((a_, yu(a_) + .0040, zu(a_)), (b_, yu(b_) + .0036, zu(b_)), .0016, .0014), .0022)
f = smax(f, -E((.0285, .0885, -.0560), (.0016, .0028, .0024)), .007); f = smax(f, -K((.0165, .1000, -.0400), (.0325, .0850, -.0560), .0008, .0012), .012); f = smax(f, -K((0, .1000, -.0440), (0, .0995, -.0530), .0012, .0016), .006); f = smax(f, -E((0, .0960, -.0765), (.0170, .0050, .0035)), .010)
e_ = E((.0795, -.0110, -.0040), (.0075, .0190, .0310)); e_ = smin(e_, K((.0800, -.0290, .0160), (.0860, -.0270, .0040), .0050, .0045), .008); e_ = smin(e_, K((.0845, -.0280, .0040), (.0820, -.0140, -.0300), .0042, .0052), .006); e_ = smin(e_, K((.0800, .0020, .0140), (.0850, -.0140, .0255), .0036, .0045), .006); e_ = smin(e_, K((.0850, -.0140, .0255), (.0865, -.0280, .0120), .0045, .0045), .006); e_ = smax(e_, -E((.0880, -.0100, -.0010), (.0065, .0100, .0150)), .004); f = smin(f, e_, .006)      # uszy
def wlos(q):      # 0..1: gdzie rosną włosy; boki wygolone, linia nad czołem z lekkimi zakolami
    x, y, z = np.abs(q[..., 0]), q[..., 1], q[..., 2]; lin = .0660 + .010 * np.clip((x - .018) / .03, 0, 1) - .0130 * np.clip((x - .046) / .02, 0, 1); a = np.where(y > .030, z - lin - .10 * (y - .06), z - np.interp(y, [-.10, -.045, -.022, -.004, .012, .030], [-.075, -.060, .034, .032, -.004, .046])); return st(-.003, .005, a)
zi = gaussian_filter(rng.standard_normal(f.shape).astype(np.float32), (1.3, 3.2, 2.0)); zi /= zi.std(); wl = wlos(X); gora = st(.045, .085, z); f = f - wl * (.0008 + .0052 * gora * (1 + .15 * np.clip(zi, -2, 2)))
v, t, n = siec(f, lo, h, 9000, lambda v: v[:, 2] < -.140, 2); p = np.abs(v[:, 0]); c_ = np.array(SKORA) * np.ones((len(v), 1)); w_ = wlos(v)[:, None]; g_ = st(.0, .075, v[:, 2])[:, None]; c_ = c_ * (1 - w_) + w_ * (np.array(SKORA) * .52 * (1 - g_) + np.array(WLOSY) * g_); us = (v[:, 1] > .078) & (p < .027) & (np.abs(v[:, 2] - zu(p) + .001) < .0075 * (1 - (p / .029) ** 2)); c_[us] = np.array(SKORA) * (.86, .60, .60)
czesc('cialo', v + HC, t, n, c_, 'glowa', .52, uv=np.stack([wlos(v), v[:, 2]], 1), w=wagi(v + HC))
for s in (-1, 1):      # gałki oczne: siatka biegunem do przodu, tęczówkę rysuje shader z uv
    V, U, F = [], [], []; a_, b_ = 9, 18
    for i in range(a_ + 1):
        for j in range(b_): q = i / a_ * 1.35; w_ = j / b_ * 2 * np.pi; d = v3(np.sin(q) * np.cos(w_), np.cos(q), np.sin(q) * np.sin(w_)); V.append(d); U.append(d[[0, 2]] * .0122)
    for i in range(a_):
        for j in range(b_): k = i * b_ + j; l_ = i * b_ + (j + 1) % b_; F += [(k, k + b_, l_), (l_, k + b_, l_ + b_)]
    V = np.array(V); czesc('cialo', V * .0122 + HC + v3(OKO[0] * s, OKO[1], OKO[2]), F, V, (.62, .59, .56), 'oko', .08, uv=np.array(U), w=wagi(V * .0122 + HC + v3(OKO[0] * s, OKO[1], OKO[2]))); d_ = CZ[-1]; f_ = d_['t']; fn = np.cross(V[f_[:, 1]] - V[f_[:, 0]], V[f_[:, 2]] - V[f_[:, 0]]); d_['t'] = f_ if (fn * V[f_[:, 0]]).sum() > 0 else f_[:, ::-1]
for s in (-1, 1): prosta('cialo', path('cialo', 'rubber', (.018, .022, .034), [HC + (s * .0865, .002, -.004), HC + (s * .0905, -.004, .018), HC + (s * .0885, -.020, .034), HC + (s * .0850, -.034, .024), HC + (s * .0820, -.038, .006)], .0042, 5), r=.45, kosc='glowa'); prosta('cialo', cube('cialo', 'rubber', (.018, .022, .034), HC + (s * .0880, .001, -.010), (.011, .017, .024), .005), r=.4, kosc='glowa')
# ---- deska: szeroka rufa, zwężony obły dziób, gruby oliwkowy kadłub ----
YT = np.linspace(-.86, .90, 60); SZ = np.interp(YT, [-.86, -.85, -.82, -.76, -.62, -.40, -.10, .20, .45, .65, .78, .85, .885, .90], [.12, .20, .262, .305, .338, .352, .355, .335, .292, .236, .180, .128, .075, .03]); obrys = lambda y: np.interp(y, YT, SZ); unos = lambda y: .085 * np.clip((y - .22) / .68, 0, 1) ** 2 + .012 * np.clip((-.6 - y) / .26, 0, 1) ** 2
lo, h = (-.40, -.91, DK - .20), .0115; P_ = grid(lo, (.40, .95, DK + .13), h); x, y, z = P_[..., 0], P_[..., 1], P_[..., 2]; w = obrys(y); u = np.clip(np.abs(x) / np.maximum(w, 1e-3), 0, 1.5); gr_ = .064 * np.clip(1 - np.clip(u, 0, 1) ** 5, .0, 1) ** .5 * np.clip((.905 - y) / .10, .0, 1) ** .35 * np.clip((y + .87) / .05, 0, 1) ** .35
f = np.maximum(np.abs(z - (DK - .064) - unos(y) + .010 * (np.clip(1 - u, 0, 1) * (z > DK - .05))) - gr_, (np.abs(x) - w) * .85) * .85; f = gaussian_filter(np.where((y > .90) | (y < -.862), np.maximum(f, .02), f), .7); v, t, n = siec(f, lo, h, 3300)
b_ = v[:, 2] - unos(v[:, 1]) - (DK - .064); czesc('deska', v, t, n, np.where((b_ < -.030)[:, None], SPOD, OLIWK), 'mata', .38, uv=np.stack([obrys(v[:, 1]), b_], 1))      # matę rysuje shader: uv = półszerokość kadłuba i wysokość nad osią
zt = lambda t: DK - .004 + unos(t); P2 = lambda o, **k: prosta('deska', o, **k)
for s in (-1, 1):      # listwy uchwytów po bokach, porty ładowania z ringiem
    P2(path('deska', 'rubber', (.022, .022, .023), [(s * .292, .20, zt(.2) + .004), (s * .300, .15, zt(.15) + .030), (s * .306, .02, zt(0) + .034), (s * .306, -.10, zt(-.1) + .030), (s * .302, -.17, zt(-.17) + .004)], .013, 4), r=.55); y_ = -.60; P2(cyl('deska', 'chrome', (.55, .55, .57), (s * .115, y_, DK - .012), (s * .115, y_, DK + .005), .034, 0, 24), r=.3, m=1); P2(cyl('deska', 'rubber', (.015, .015, .016), (s * .115, y_, DK + .004), (s * .115, y_, DK + .0075), .024, 0, 20)); P2(cube('deska', 'chrome', (.5, .5, .52), (s * .115, y_, DK + .009), (.030, .007, .004), 0), r=.3, m=1)
P2(path('deska', 'rubber', (.05, .05, .052), [(-.296, .05, zt(0) + .020), (-.15, .035, zt(0) + .010), (0, .03, zt(0) + .008), (.15, .035, zt(0) + .010), (.296, .05, zt(0) + .020)], .0055, 3)); [P2(cube('deska', 'chrome', (.55, .55, .57), (s * .10, .034, zt(0) + .012), (.030, .013, .006), .002), r=.3, m=1) for s in (-1, 1)]; P2(cube('deska', 'glow', (1, .42, .05), (0, -.715, DK + .004), (.040, .012, .006), .002), rod='swiatlo')
# ---- maszt, silnik ze śrubą, skrzydła ----
ym = -.40
def profil(a, b, ca, cb, g, col=WEGL, n=10):      # płat między punktami a i b, cięciwa wzdłuż y
    sh = [(.5 * math.cos(q), .5 * math.sin(q) * g * (1.25 - .5 * (1 - math.cos(q)))) for q in np.linspace(0, 2 * np.pi, 14, endpoint=False)]; V, F = [], []; a, b = v3(*a), v3(*b); d = b - a; nr = jed(np.cross(d, (0, 1, 0))); m_ = len(sh)
    for i in range(n + 1): t = i / n; c_ = ca + (cb - ca) * t; V += [tuple(a + d * t + v3(0, 1, 0) * q[0] * c_ + nr * q[1] * c_) for q in sh]
    for i in range(n): F += [(i * m_ + j, i * m_ + (j + 1) % m_, (i + 1) * m_ + (j + 1) % m_, (i + 1) * m_ + j) for j in range(m_)]
    F += [tuple(range(m_))[::-1], tuple(range(n * m_, n * m_ + m_))]; me = bpy.data.meshes.new('p'); me.from_pydata(V, [], F); return obj('deska', 'paint', me, col)
P2(profil((0, ym, DK - .115), (0, ym, -.26), .150, .125, .15, n=3), r=.35); P2(cube('deska', 'paint', WEGL, (0, ym, DK - .132), (.11, .23, .022), .008), r=.4); P2(cyl('deska', 'paint', WEGL, (0, ym - .34, -.27), (0, ym + .44, -.27), .021, .010, 14), r=.35); P2(cyl('deska', 'paint', (.05, .052, .055), (0, ym - .20, -.225), (0, ym + .10, -.225), .041, .016, 18), r=.3, m=1)
for k in range(3): a = k * 2.094; P2(cube('deska', 'paint', (.10, .10, .11), (.034 * math.sin(a), ym - .222, -.225 + .034 * math.cos(a)), (.026, .006, .058), .002, (0, a, .5)), r=.4)
for y0, sp, c0, opad, cof in ((ym + .37, .50, .165, -.07, .12), (ym - .30, .23, .080, .035, .03)):
    n_ = 11; V, F = [], []; pr = [(.5, 0), (.34, .055), (.0, .085), (-.3, .045), (-.5, 0), (-.3, -.012), (0, -.025), (.34, -.028)]
    for k in range(-n_, n_ + 1): t = k / n_; c_ = c0 * math.sqrt(max(.02, 1 - abs(t) ** 2.4)); V += [(t * sp, y0 - cof * t * t + a * c_, -.27 + opad * t * t + b * c_) for a, b in pr]
    for k in range(2 * n_): F += [(k * 8 + j, k * 8 + (j + 1) % 8, k * 8 + 8 + (j + 1) % 8, k * 8 + 8 + j) for j in range(8)]
    F += [tuple(range(8)), tuple(range(2 * n_ * 8, 2 * n_ * 8 + 8))[::-1]]; me = bpy.data.meshes.new('s'); me.from_pydata(V, [], F); bpy_ = me; me.update(); P2(obj('deska', 'paint', me, WEGL), r=.35)
# ---- cień w zagłębieniach: deska odsunięta, żeby nie ciemniła postaci ----
OD = dict(cialo=v3(0, 0, 0), deska=v3(3, 0, 0)); VS = [d['v'] + OD[d['wez']] for d in CZ]; OF = np.cumsum([0] + [len(v) for v in VS]); V_ = np.concatenate(VS); T_ = np.concatenate([d['t'] + o for d, o in zip(CZ, OF)])
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 64; sc.render.threads_mode = 'FIXED'; sc.render.threads = 2; sc.world = bpy.data.worlds.new('w'); sc.world.light_settings.distance = .35
def lacz(nazwa, V, T): m = bpy.data.meshes.new(nazwa); m.from_pydata(V.tolist(), [], T.tolist()); o = bpy.data.objects.new(nazwa, m); sc.collection.objects.link(o); m.materials.append(bpy.data.materials.new(nazwa)); m.polygons.foreach_set('use_smooth', [True] * len(m.polygons)); return o
jo = lacz('razem', V_, T_); jm = jo.data; jm.color_attributes.new('AO', 'FLOAT_COLOR', 'POINT'); jm.color_attributes.active_color = jm.color_attributes['AO']; sc.render.bake.target = 'VERTEX_COLORS'; jo.select_set(True); bpy.context.view_layer.objects.active = jo; bpy.ops.object.bake(type='AO', target='VERTEX_COLORS')
ao_ = np.empty(len(V_) * 4, np.float32); jm.color_attributes['AO'].data.foreach_get('color', ao_); ao_ = ao_.reshape(-1, 4)[:, 0]; print('AO gotowe', flush=True)
# ---- zapis: dwie siatki (ciało, deska), wszystko w wierzchołkach, więc po jednym wywołaniu rysowania ----
blob = b''; hdr = []; pad = lambda q: q + b'\0' * (-len(q) % 4); os_ = lambda a: a[:, [0, 2, 1]] * [1, 1, -1]
for wez in ('cialo', 'deska'):
    I = [i for i, d in enumerate(CZ) if d['wez'] == wez]; b_ = np.cumsum([0] + [len(CZ[i]['v']) for i in I]); g = lambda k: np.concatenate([CZ[i][k] for i in I]); p, n, kol, mt, uv, W = map(g, ('v', 'n', 'kol', 'mt', 'uv', 'w')); t = np.concatenate([CZ[i]['t'] + o for i, o in zip(I, b_)]); ao = np.concatenate([ao_[OF[i]:OF[i + 1]] for i in I]); p, n = os_(p), os_(n)
    assert len(p) < 65536; p0 = p.min(0); sk = float((p - p0).max()) / 65535; hdr.append(dict(node=wez, verts=len(p), idx=int(t.size), offset=len(blob), p0=[float(q) for q in p0], sk=sk, uvs=2 / 32767)); c = np.concatenate([np.sqrt(np.clip(kol, 0, 1)), np.clip(ao, 0, 1)[:, None]], 1)
    blob += pad(((p - p0) / sk).round().astype('<u2').tobytes()) + pad((n * 127).round().astype('i1').tobytes()) + (c * 255).round().astype('u1').tobytes() + (np.clip(mt, 0, 1) * 255).round().astype('u1').tobytes() + (np.clip(uv / 2, -1, 1) * 32767).round().astype('<i2').tobytes()
    if wez == 'cialo': k = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, k, 1); w /= w.sum(1, keepdims=True); q = (w * 255).round().astype(int); q[:, 0] += 255 - q.sum(1); blob += k.astype('u1').tobytes() + q.astype('u1').tobytes()
    blob += pad(t.astype('<u2').tobytes()); print(wez, len(p), 'wierzchołków', len(t), 'trójkątów')
e3 = lambda v: [round(float(v[0]), 5), round(float(v[2]), 5), round(-float(v[1]), 5)]
json.dump([__import__('base64').b64encode(blob).decode()], open(A / 'foil-mesh.json', 'w')); json.dump(dict(parts=hdr, kosci=[dict(n=n, r=NR.get(ROZ.get(n), -1), p=e3(STAW[n])) for n in KO], glowa=e3(HC), poklad=round(DK - .003, 4)), open(A / 'foil.json', 'w')); print('trójkąty', len(T_), (A / 'foil-mesh.json').stat().st_size // 1024, 'KB'); [print(i, d['wez'], len(d['t']), end='; ') for i, d in enumerate(CZ) if len(d['t']) > 250]; print()
# ---- podgląd w pozie spoczynkowej ----
if '--preview' in sys.argv:
    a = jm.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); k = np.concatenate([d['kol'] for d in CZ]); a.data.foreach_set('color', np.concatenate([k, np.ones((len(k), 1))], 1).astype(np.float32).ravel()); m = jm.materials[0]; m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; vc = m.node_tree.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'Col'; m.node_tree.links.new(vc.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .6
    jm.normals_split_custom_set_from_vertices(np.concatenate([d['n'] for d in CZ]).tolist())
    sc.world.use_nodes = True; sc.world.node_tree.nodes['Background'].inputs[0].default_value = (.35, .38, .45, 1); sun = bpy.data.lights.new('l', 'SUN'); sun.energy = 2.6; sun.angle = .3; so = bpy.data.objects.new('l', sun); so.rotation_euler = (.75, .2, 2.6); sc.collection.objects.link(so); cu = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cu); sc.collection.objects.link(co); sc.camera = co; sc.render.resolution_x = sc.render.resolution_y = 560; sc.cycles.samples = 16; sc.cycles.use_denoising = True; H_ = tuple(HC + (0, .02, -.01)); HL = tuple(NAD * (-1, 1, 1) + (-.03, .05, -.07)); HP = tuple(NAD + (.03, .05, -.07))
    for i, (p, cel, ob_) in enumerate((((1.6, 4.0, 1.5), (0, 0, .92), 62), ((-3.4, -2.4, 1.4), (0, 0, .92), 62), ((.0, .95, 1.66), H_, 85), ((.62, .62, 1.72), H_, 85), ((.95, .10, 1.66), H_, 85), ((-.9, .75, 1.05), HL, 85), ((.55, .85, 1.0), HP, 85), ((.3, 1.6, 1.3), (0, 0, 1.2), 62), ((4.6, 2.0, 1.9), (3, 0, .45), 50))): co.location = p; cu.lens = ob_; co.rotation_euler = (Vector(cel) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = str(WORK / f'foil{i}.png'); bpy.ops.render.render(write_still=True)
    try: from PIL import Image; S_ = Image.new('RGB', (1680, 1680)); [S_.paste(Image.open(WORK / f'foil{i}.png').convert('RGB'), (i % 3 * 560, i // 3 * 560)) for i in range(9)]; S_.save(WORK / 'foil.jpg', quality=90)
    except ImportError: pass
