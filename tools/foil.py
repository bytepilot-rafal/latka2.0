"""Pływający na e-foilu w tle Narwi: deska z masztem i skrzydłami, postać w piance i kamizelce. Użycie: python foil.py <fonty> <web/assets> <roboczy> [--preview]
Narzędzia do brył, wypalanie cienia i zapis siatki pochodzą z rider.py. Przód: +Y, Z w górę, tafla wody: z = 0."""
import sys
from pathlib import Path
_z = (Path(__file__).parent / 'rider.py').read_text(); _a, _b = _z.index('RED, BLK'), _z.index('# ---- AO do wierzchołków ----'); exec(_z[:_a])
OLIWK, PAD, WEGL, PIANKA, KAMIZ = (.17, .18, .105), (.035, .036, .036), (.02, .021, .024), (.017, .018, .020), (.115, .115, .088); SKORA, WLOSY = (.46, .25, .175), (.16, .105, .065); DK = .60
# ---- deska: obły kadłub, zwężony dziób, lekko podgięty ----
def obrys(y, w=.36, l=.88): t = np.clip((y + .02) / l, -1, 1); return w * np.where(t > 0, (1 - np.abs(t) ** 2.3) ** .5, (1 - np.abs(t) ** 5) ** .42)
lo, h = (-.42, -.95, DK - .22), .011; P_ = grid(lo, (.42, .95, DK + .12), h); x, y, z = P_[..., 0], P_[..., 1], P_[..., 2]; lift = .075 * np.clip((y - .25) / .65, 0, 1) ** 2; w = obrys(y); u = np.abs(x) / np.maximum(w, 1e-3)
gr_ = .062 * np.clip(1.02 - np.clip(u, 0, 1) ** 4, .02, 1) ** .5; f = np.maximum(np.abs(z - (DK - .062) - lift) - gr_, np.abs(x) - w) * .8; f = np.where(np.abs(y + .02) > .879, .05, f)
mesh_sdf('deska', 'paint', f, lo, h, lambda v: np.where(((v[:, 2] < DK - .085))[:, None], (.05, .052, .05), OLIWK), .2)
yy = np.linspace(-.82, .56, 30); pw = [float(min(obrys(t) - .055, .30, max(.05, .30 - max(0, t - .36) * .85))) for t in yy]; zt = lambda t: DK + .006 + .075 * max(0, (t - .25) / .65) ** 2
V, F = [], []
for t, b in zip(yy, pw): V += [(-b, t, zt(t) - .004), (-b + .008, t, zt(t) + .007), (b - .008, t, zt(t) + .007), (b, t, zt(t) - .004)]
for k in range(len(yy) - 1): F += [(k * 4 + j, k * 4 + j + 1, k * 4 + j + 5, k * 4 + j + 4) for j in range(3)]
me = bpy.data.meshes.new('pad'); me.from_pydata(V, [], [tuple(reversed(q_)) for q_ in F]); obj('deska', 'leather', me, PAD)
for t in np.arange(-.78, .5, .05): b = float(np.interp(t, yy, pw)) - .015; cube('deska', 'leather', (.055, .056, .055), (0, float(t), zt(t) + .008), (2 * b, .006, .004), 0)      # ryfle maty
for s in (-1, 1): path('deska', 'rubber', (.03, .03, .03), [(s * .275, .05, zt(0)), (s * .285, .09, zt(.1) + .045), (s * .285, .27, zt(.27) + .045), (s * .275, .32, zt(.32))], .016); cyl('deska', 'chrome', (.6, .6, .62), (s * .10, -.62, DK + .008), (s * .10, -.62, DK + .018), .032, .003, 18)
cube('deska', 'rubber', (.05, .05, .05), (0, .055, zt(.05) + .01), (.44, .012, .006), .002); cube('deska', 'glow', (1, .42, .05), (.0, -.70, DK + .018), (.045, .014, .008), .002)
# ---- maszt, kadłub z silnikiem, skrzydła ----
ym = -.46; cube('deska', 'paint', WEGL, (0, ym, DK - .12 - .36), (.017, .125, .76), .008); cube('deska', 'paint', WEGL, (0, ym, DK - .135), (.10, .22, .02), .008); cyl('deska', 'paint', WEGL, (0, ym - .30, -.27), (0, ym + .42, -.27), .032, .01, 18); cyl('deska', 'paint', WEGL, (0, ym - .16, -.22), (0, ym + .10, -.22), .045, .015, 18)
for y0, sp, c0, w_ in ((ym + .36, .52, .15, -.05), (ym - .28, .24, .085, .02)):
    V, F = [], []; n = 12
    for k in range(-n, n + 1): t = k / n; c_ = c0 * math.sqrt(max(.03, 1 - t * t)); yc = y0 - .09 * t * t; V += [(t * sp, yc + c_ / 2, -.27 + w_ * t * t), (t * sp, yc, -.27 + w_ * t * t + .011), (t * sp, yc - c_ / 2, -.27 + w_ * t * t), (t * sp, yc, -.27 + w_ * t * t - .006)]
    for k in range(2 * n): F += [(k * 4 + j, k * 4 + (j + 1) % 4, k * 4 + 4 + (j + 1) % 4, k * 4 + 4 + j) for j in range(4)]
    me = bpy.data.meshes.new('skrz'); me.from_pydata(V, [], F); obj('deska', 'paint', me, WEGL)
# ---- postać: ugięte kolana, lewa noga z przodu, tors skręcony w stronę jazdy ----
B0 = DK + .018; ST = ((-.03, .27), (.03, -.42)); HIP = np.array((-.01, -.12, B0 + .72)); KOL = ((.13, .25, B0 + .45), (.22, -.27, B0 + .43)); BK = (np.array((-.045, .095, 0)), np.array((.045, -.095, 0)))
lo, h = (-.62, -.85, B0 - .02), .0125; P_ = grid(lo, (.72, .75, B0 + 1.62), h); f = None
def dod(*a, k=.035, sq=(1, 1, 1)):
    global f
    d = cone(P_, *a, sq); f = d if f is None else smin(f, d, k)
for (sx, sy), kn, bi in zip(ST, KOL, BK):      # nogi i buty
    kost = np.array((sx, sy, B0 + .10)); kn = np.array(kn); m = (kost + kn) / 2 + np.array((-.035, 0, .02)); dod(HIP + bi, (HIP + bi + kn) / 2, .105, .088); dod((HIP + bi + kn) / 2, kn, .088, .064); dod(kn, m, .062, .062); dod(m, kost, .060, .044); dod(kost, (sx + .02, sy, B0 + .045), .046, .05); dod((sx - .035, sy - .01, B0 + .038), (sx + .185, sy + .06, B0 + .030), .042, .034, k=.03)
CHEST = np.array((.075, .01, B0 + 1.08)); BARK = np.array((.10, .06, B0 + 1.26)); os_ = np.array((-.60, .80, 0)) * .195      # oś barków
dod(HIP + (0, 0, -.02), HIP + (0, .02, .13), .135, .125, sq=(1, 1.12, 1)); dod(HIP + (0, .02, .13), CHEST, .125, .155, sq=(.95, 1.1, 1)); dod(CHEST, BARK - (0, 0, .06), .155, .13, sq=(1, 1.15, 1)); dod(BARK - os_ * .7, BARK + os_ * .7, .075, .075, k=.07); dod(BARK, BARK + (.01, .02, .10), .068, .058, k=.05)
RL, RP = BARK + os_, BARK - os_; LL, LP = RL + (-.10, .17, -.22), RP + (.16, -.10, -.24); DL, DP = LL + (.02, .22, -.02), LP + (.02, .22, -.06)      # lewa ręka wyciągnięta dla równowagi, prawa z pilotem
for a, b, c in ((RL, LL, DL), (RP, LP, DP)): dod(a, (a + b) / 2, .068, .058); dod((a + b) / 2, b, .058, .045); dod(b, (b + c) / 2, .047, .043); dod((b + c) / 2, c, .043, .030)
mesh_sdf('postac', 'rubber', f, lo, h, PIANKA, .26)
# kamizelka asekuracyjna: grubsza skorupa na torsie, z zamkiem i przeszyciami
f = cone(P_, HIP + (0, .01, .12), CHEST, .150, .180, (.95, 1.1, 1)); f = smin(f, cone(P_, CHEST, BARK - (0, 0, .05), .180, .150, (1, 1.16, 1)), .04); f = smin(f, cone(P_, BARK - os_ * .55, BARK + os_ * .55, .092, .092), .06)
f = np.maximum(f, -(np.linalg.norm((P_ - (BARK + (.0, .01, .12))) * (1, 1, .8), axis=-1) - .10))
for a, d_ in ((RL, 1), (RP, -1)): f = np.maximum(f, -(np.linalg.norm((P_ - (a + os_ * .22 * d_ * 1.0 - (0, 0, .03))), axis=-1) - .115))
f = np.maximum(f, HIP[2] + .13 - P_[..., 2]); prz = np.array((.80, .60, 0)); prz /= np.linalg.norm(prz)
def ckam(v):
    d = v - CHEST; bok_ = d @ (os_ / np.linalg.norm(os_)); c = np.tile(KAMIZ, (len(v), 1)); fr = d @ prz > 0; c[(np.abs(d[:, 2] + .10) < .006)] = (.10, .10, .085); return c
mesh_sdf('postac', 'cloth', f, lo, h, ckam, .32)
def napow(z_, b, od=.6):      # punkt na przodzie kamizelki: wysokość i odsunięcie w bok od zamka
    p0 = CHEST + np.array((0, 0, z_)) + os_ / np.linalg.norm(os_) * b; t = np.linspace(0, .4, 200); q_ = p0 + prz * t[:, None]; ij = np.round((q_ - np.array(lo)) / h).astype(int); w_ = f[ij[:, 0], ij[:, 1], ij[:, 2]]; return tuple(q_[int(np.argmax(w_ > 0))] + prz * .002)
path('postac', 'rubber', (.02, .02, .02), [napow(t, 0) for t in np.linspace(-.2, .15, 9)], .011); path('postac', 'rubber', (.02, .02, .02), [napow(t, .075) for t in np.linspace(-.06, .06, 5)], .007)
# dłonie, pilot, zegarek
for D_, a in ((DL, (-.01, .08, -.01)), (DP, (.0, .07, .015))): lo2 = tuple(D_ - .13); G = grid(lo2, tuple(D_ + .15), .009); g_ = cone(G, D_, D_ + np.array(a) * .7, .030, .036, (1, 1, .75)); [None for _ in ()]; 
g2 = lambda D_, a, pal: mesh_sdf('postac', 'rubber', pal, tuple(D_ - .13), .009, SKORA, .6)
for D_, a, zac in ((DL, np.array((-.01, .08, -.01)), 0), (DP, np.array((.0, .07, .015)), 1)):
    G = grid(tuple(D_ - .13), tuple(D_ + .15), .009); g_ = cone(G, D_, D_ + a * .7, .028, .034, (1, 1, .75))
    for k in range(4): s_ = np.array((.75, .1, .1)) * (k - 1.5) * .021; b_ = D_ + a * .9 + s_; e_ = b_ + (a * .85 if not zac else np.array((0, .035, -.035))); g_ = smin(g_, cone(G, b_, e_, .0105, .0085), .012)
    g_ = smin(g_, cone(G, D_ + a * .4 + (.03, 0, 0), D_ + a * .9 + (.052, 0, .012), .012, .0095), .015); g2(D_, a, g_)
cyl('postac', 'rubber', (.03, .03, .035), DP + (.0, .065, -.055), DP + (.0, .075, .075), .019, .008, 14); cube('postac', 'glow', (.1, .9, .35), DP + (0, .055, .078), (.010, .006, .004), .001)
nd = (DL - LL) / np.linalg.norm(DL - LL); cyl('postac', 'rubber', (.05, .12, .28), DL - nd * .055, DL - nd * .03, .037, .003, 20); cube('postac', 'chrome', (.1, .12, .16), DL - nd * .043 + (0, .0, .038), (.036, .036, .012), .004)
# ---- głowa: krótko strzyżone jasnobrązowe włosy, lekki zarost, słuchawki ----
HC = BARK + (.02, .055, .245); lo, h = tuple(HC - (.13, .15, .19)), .0058; G = grid(lo, tuple(HC + (.13, .15, .17)), h); L = G - HC; X = L * 1.0; aX = X.copy(); aX[..., 0] = np.abs(aX[..., 0]); c3 = lambda a, b, ra, rb, sq=(1, 1, 1): cone(aX, a, b, ra, rb, sq)
g_ = c3((0, -.018, .045), (0, .008, .04), .090, .086, (.88, 1.0, 1.02)); g_ = smin(g_, c3((0, .036, -.02), (0, .038, -.07), .066, .052, (1.0, .92, 1)), .035); g_ = smin(g_, c3((.045, .0, -.045), (.022, .055, -.092), .026, .024), .03); g_ = smin(g_, c3((0, .072, -.092), (0, .074, -.094), .024, .024), .02)
g_ = smin(g_, c3((0, -.01, -.06), (0, -.025, -.17), .058, .062), .03); g_ = smin(g_, c3((0, .092, .012), (0, .112, -.022), .010, .016), .012); g_ = smin(g_, c3((.012, .098, -.026), (.012, .097, -.027), .009, .009), .008); g_ = smin(g_, c3((.012, .088, .032), (.048, .072, .034), .011, .010), .014)
g_ = -smin(-g_, c3((.031, .098, .012), (.034, .098, .012), .0135, .0135), .012); g_ = smin(g_, c3((.031, .076, .011), (.031, .077, .011), .0125, .0125), .003); g_ = smin(g_, c3((0, .096, -.052), (.022, .086, -.052), .0062, .004), .006); g_ = smin(g_, c3((0, .094, -.064), (.016, .087, -.063), .0072, .005), .006); g_ = smin(g_, c3((.080, -.012, .018), (.084, -.018, -.02), .015, .010, (.5, 1, 1)), .008)
def cglowa(v):
    p = v - HC; ax = np.abs(p[:, 0]); c = np.tile(SKORA, (len(v), 1)).astype(float); n_ = np.sin(p @ (310, 270, 190)) * .5 + np.sin(p @ (-170, 330, 260)) * .5
    lin = .062 + .02 * np.clip((p[:, 1] - .03) / .06, 0, 1) - .02 * (ax > .05); wl = (p[:, 2] > np.where(p[:, 1] > .035, lin + .012, np.where(p[:, 1] > .0, .035, -.055))) & (ax + p[:, 2] * 0 < .2) & ~((ax > .078) & (p[:, 2] < .035)); wl &= ~((p[:, 1] < .0) & (p[:, 2] < -.055)); g_ = np.clip((p[:, 2] + .03) / .11, 0, 1)[:, None]
    c = np.where(wl[:, None], np.array(SKORA) * .42 * (1 - g_) + np.array(WLOSY) * g_ * (1 + .25 * n_[:, None]), c); br = (p[:, 2] < -.038) & (p[:, 1] > -.005) & (p[:, 2] > -.13); us = (np.abs(p[:, 2] + .058) < .011) & (ax < .024) & (p[:, 1] > .08); c = np.where((br & ~us)[:, None], np.array(SKORA) * (.78, .72, .70) * (1 + .10 * n_[:, None]), c); c[us] = (.50, .20, .165)
    oko = (np.hypot(ax - .031, (p[:, 2] - .011) * 1.5) < .0125) & (p[:, 1] > .078); c[oko] = (.55, .53, .50); zr = (np.hypot(ax - .031, p[:, 2] - .011) < .0056) & (p[:, 1] > .078); c[zr] = (.05, .07, .09); bw = (np.abs(p[:, 2] - .0365 + ax * .06) < .0050) & (ax > .013) & (ax < .054) & (p[:, 1] > .06); c[bw] = np.array(WLOSY) * .8; return c
mesh_sdf('glowa', 'rubber', g_, lo, h, cglowa, .42)
for s in (-1, 1): cube('glowa', 'rubber', (.02, .03, .07), HC + (s * .096, -.02, .012), (.013, .016, .045), .005)
# ---- cień w zagłębieniach i zapis ----
_e = _z[_b:].replace("PIV = dict(body=(0, 0, 0), dog=(0, -.25, .85), tail=(0, -.37, .97), head=(0, .05, 1.48), scarf=(0, -.06, 1.475), fork=(0, .66, .95), wheelF=(0, .98, .32), wheelL=(-.54, -.6, .34), wheelR=(.54, -.6, .34))", "PIV = dict(deska=(0, 0, 0), postac=(0, -.05, .62), glowa=tuple(float(v) for v in BARK + (0, .02, .12)))").replace('rider-mesh.json', 'foil-mesh.json').replace('rider.json', 'foil.json')
_e = _e.replace("(((-1.6, -3.4, 2.0), .9, 50), ((2.7, 2.6, 1.7), .9, 50), ((.9, 1.9, 1.75), 1.5, 90), ((-1.7, .5, 1.75), 1.5, 90), ((1.15, 1.35, 1.75), (.36, .5, 1.15), 130), ((1.5, .95, .85), (.3, .22, .42), 130))", "(((3.4, 2.6, 1.7), 1.15, 40), ((-3.4, 1.2, 1.9), 1.15, 40), ((.75, 1.6, 2.4), (.05, .1, 2.15), 85), ((2.6, .3, 3.0), (0, 0, .6), 45))").replace("f'rider{i}.png'", "f'foil{i}.png'")
exec(_e)
