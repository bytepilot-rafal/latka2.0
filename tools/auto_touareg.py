"""Volkswagen Touareg III (2018), ciemne auto z placu odwiertu: osobny model z własnym atlasem masek. Użycie: python auto_touareg.py <fonty> <web/assets> <roboczy>
Wymiary: 4,87 x 1,98 x 1,71 m, rozstaw osi 2,90 m. Przód: +Y, Z w górę. Budowa jak w auto_i20.py."""
import sys
from pathlib import Path
_m = (Path(__file__).parent / 'modele.py').read_text(); exec(_m[:_m.index('ATW, ATS, ATT = 1024')].replace("for n_, A_ in AUTA.items(): auto_model(n_, A_)", ''))
from scipy.ndimage import map_coordinates
N, TOP, KF, KR, RK = 'touareg', 1.70, 1.505, -1.395, .384
OBRYS = [(-1.90, .30), (-2.20, .345), (-2.36, .40), (-2.415, .52), (-2.425, .70), (-2.375, .82), (-2.355, 1.00), (-2.325, 1.12), (-2.255, 1.20), (-2.03, 1.545), (-1.97, 1.605), (-1.60, 1.655), (-1.0, 1.692), (-.42, 1.700), (-.04, 1.672), (.26, 1.590), (.63, 1.395), (.97, 1.205), (1.25, 1.170), (1.70, 1.130), (2.05, 1.085), (2.28, 1.025), (2.375, .92), (2.415, .72), (2.42, .52), (2.40, .40), (2.30, .325), (2.05, .295), (1.0, .285)]
p = gladka(OBRYS); prof = sorted(((a, b) for a, b in p if b > .8), key=lambda k: k[0]); py, pz = np.array(prof).T; dach = lambda a: np.interp(a, py, pz)
pas = lambda y: 1.105 + .022 * np.clip((1.0 - np.asarray(y, float)) / 1, -.2, 2.6)      # prawie pozioma linia okien
def szer(y, z):
    """połowa szerokości: ostra linia boczna przez klamki, wypukłe błotniki, okna pochylone do środka"""
    P0 = pas(y); w = .955 - .060 * np.clip((.58 - z) / .32, 0, 1) ** 2 - .026 * np.clip((z - .74) / .36, 0, 1) ** 2
    zk = .945 + .012 * np.clip((1.2 - y) / 3, 0, 1); w = w + .012 * np.exp(-((z - zk) / .020) ** 2) * np.clip((1.9 - y) / .4, 0, 1) - .012 * np.exp(-((z - zk + .070) / .045) ** 2) * np.clip((1.7 - y) / .4, 0, 1) - .016 * np.exp(-((z - .50) / .06) ** 2) * np.clip(1.15 - np.abs(y - .05) / 1.0, 0, 1)
    w = np.where(z > P0, .925 - .255 * np.clip((z - P0) / (TOP - P0), 0, 1.2) ** 1.25, np.minimum(w, .925 + .5 * np.maximum(P0 - z, 0) ** .8))
    w = w * (1 - .17 * np.clip((y - 1.55) / .87, 0, 1) ** 2.4) * (1 - .12 * np.clip((-1.45 - y) / .97, 0, 1) ** 2.4)
    for k in (KF, KR): w = w + .030 * np.exp(-((np.hypot(y - k, z - RK) - .462) / .055) ** 2) * (z < P0 - .06)
    return w
h = .0175; lo = (-1.08, -2.50, .12); G = grid(lo, (1.08, 2.50, TOP + .07), h); x, y, z = G[..., 0], G[..., 1], G[..., 2]; S = sdf2(p, y[0], z[0]); ax = np.abs(x)
kor = .050 * (ax / .93) ** 2.4; ZZ = np.broadcast_to(np.arange(G.shape[2]) * h, z.shape) + np.where(z > .7, kor, 0); YY = np.broadcast_to(np.arange(G.shape[1])[None, :, None], z.shape); fr = (.150 * np.clip((ax - .30) / .66, 0, 1) ** 2.2 * (y > 1.4) - .100 * np.clip((ax - .32) / .64, 0, 1) ** 2.4 * (y < -1.5)) / h
S = map_coordinates(S, [np.clip(YY + fr, 0, G.shape[1] - 1), np.clip(ZZ / h, 0, G.shape[2] - 1)], order=1, mode='nearest'); f = -smin(-S, -(ax - szer(y, z)), .055)
f = f - .012 * np.exp(-((ax - .56 - .12 * np.clip((2.2 - y) / .9, 0, 1)) / .032) ** 2) * np.clip((y - 1.20) / .15, 0, 1) * np.clip((2.22 - y) / .35, 0, 1) * (z > .9)      # żebra maski
f = np.minimum(f, smin(f, cone(np.stack([ax, y, z], -1), (0, -2.070, 1.594), (.60, -2.035, 1.570), .030, .024), .07))      # spojler dachu
_f0 = f.copy()
def lico(X, Z, tyl=False):
    """położenie blachy przodu albo tyłu w punkcie (x, z)"""
    J = np.arange(G.shape[1])
    for _ in range(40):
        c = map_coordinates(_f0, [np.full(len(J), (X - lo[0]) / h), J, np.full(len(J), (Z - lo[2]) / h)], order=1); r = np.where(c < 0)[0]
        if len(r) > 60: break
        X *= .985
    j = r[0] if tyl else r[-1]; a, b = c[j], c[j - 1 if tyl else j + 1]; return lo[1] + (j + (-1 if tyl else 1) * a / (a - b)) * h
GR = lambda q: np.interp(q, [.72, .78, 1.01, 1.04], [.545, .60, .635, .60])      # obrys grilla: pół szerokości na wysokości z
glab = lambda d: 2.415 - .150 * np.clip((ax - .30) / .66, 0, 1) ** 2.2 - d
f = np.maximum(f, -np.maximum.reduce([ax - GR(z), .735 - z, z - 1.005, glab(.105) - y]))      # wielki grill
f = np.maximum(f, -np.maximum.reduce([ax - (.50 + .5 * (z - .36)), .355 - z, z - .475, glab(.09) - y]))      # dolny wlot
f = np.maximum(f, -np.maximum.reduce([np.abs(ax - .765) - .105 - .25 * (z - .40), .385 - z, z - .600, glab(.075) - y]))      # boczne wloty
f = np.maximum(f, -np.maximum.reduce([ax - .30, .560 - z, z - .700, y + 2.402]))      # wnęka na tablicę w zderzaku
for k in (KF, KR): f = np.maximum(f, -np.maximum(np.hypot(y - k, z - RK) - .420, .66 - ax))
def kol(v):
    c = np.ones((len(v), 3)); g_ = v[:, 2] < .315
    for k in (KF, KR): g_ |= (np.hypot(v[:, 1] - k, v[:, 2] - RK) < .436) & (np.abs(v[:, 0]) < .905)
    c[g_] = .012; return c
mesh_sdf(N, 'paint', f.astype(np.float32), lo, h, kol, .080)
CZ, SR, CH = (.018, .018, .02), (.50, .51, .53), (.74, .75, .77)
for k in (KF, KR):      # koła 285/45 R20: pięć podwójnych ramion, w środku tarcza
    for s in (-1, 1):
        torus(N, 'rubber', CZ, (s * .835, k, RK), .322, .062, M=44, m=10); cyl(N, 'rubber', CZ, (s * .755, k, RK), (s * .905, k, RK), .354, .02, 44); cyl(N, 'rubber', (.012, .012, .013), (s * .895, k, RK), (s * .9055, k, RK), .262, 0, 36); torus(N, 'chrome', SR, (s * .905, k, RK), .262, .014, M=44, m=8); cyl(N, 'chrome', (.16, .165, .17), (s * .895, k, RK), (s * .908, k, RK), .165, .004, 30); cyl(N, 'chrome', SR, (s * .880, k, RK), (s * .922, k, RK), .056, .010, 20); cyl(N, 'chrome', (.10, .10, .11), (s * .920, k, RK), (s * .925, k, RK), .034, .002, 16)
        for j in range(5):
            for d in (-.17, .17): a = j * 2 * math.pi / 5 + math.pi / 2 + d; cube(N, 'chrome', SR, (s * .914, k + .158 * math.cos(a), RK + .158 * math.sin(a)), (.020, .212, .030), .006, (a - d * .62, 0, 0))
            a = j * 2 * math.pi / 5 + .3; cyl(N, 'chrome', (.3, .3, .32), (s * .918, k + .040 * math.cos(a), RK + .040 * math.sin(a)), (s * .926, k + .040 * math.cos(a), RK + .040 * math.sin(a)), .006, 0, 8)
bok = lambda yy, zz: float(szer(np.array(float(yy)), np.array(float(zz))))
for s in (-1, 1):
    Y0 = .80; g_ = grid((s * 1.05 - .19, Y0 - .15, 1.09), (s * 1.05 + .19, Y0 + .17, 1.36), .012); mesh_sdf(N, 'paint', smin(cone(g_, (s * 1.005, Y0, 1.215), (s * 1.115, Y0 - .012, 1.222), .076, .066, (1, .78, 1)), cone(g_, (s * 1.0, Y0 + .03, 1.20), (s * 1.08, Y0 + .02, 1.20), .045, .035), .03), (s * 1.05 - .19, Y0 - .15, 1.09), .012, (1, 1, 1), .30)
    cube(N, 'leather', CZ, (s * .955, Y0 + .02, 1.150), (.12, .08, .04), .013, (0, s * .3, 0)); cube(N, 'chrome', (.30, .33, .36), (s * 1.060, Y0 - .070, 1.218), (.145, .006, .100), .003, (0, 0, s * .10)); cube(N, 'chrome', CH, (s * 1.075, Y0 + .012, 1.158), (.15, .085, .007), .003)
    for yy in (.13, -.93): cube(N, 'paint', (1, 1, 1), (s * (bok(yy, .985) + .016), yy, .990), (.024, .215, .026), .010); cube(N, 'chrome', CH, (s * (bok(yy, .985) + .028), yy, .990), (.004, .20, .006), .002); cube(N, 'leather', (.01, .01, .01), (s * (bok(yy, .975) - .004), yy, .968), (.016, .12, .034), .008)
    # reling na dachu, chromowana ramka okien i listwa nad progiem
    rl = [(s * (.655 - .02 * abs(a + .55)), a, float(dach(a)) + .012) for a in np.linspace(-.02, -1.72, 9)]; path(N, 'chrome', SR, [(rl[0][0], .06, rl[0][2] - .045), *rl, (rl[-1][0], -1.80, rl[-1][2] - .05)], .013, 6)
    path(N, 'chrome', CH, [(s * (bok(a, float(pas(a)) + .018) + .001), a, float(pas(a)) + .018) for a in np.linspace(.84, -1.74, 16)], .0075, 5)
    path(N, 'chrome', CH, [(s * (bok(a, .445) + .006), a, .445) for a in np.linspace(1.02, -.90, 12)], .010, 5)
def vw(yy, zz, r, kier):      # okrągły znak: pierścień, V nad W
    cyl(N, 'lakb', (.010, .011, .014), (0, yy - kier * .012, zz), (0, yy, zz), r * .97, .002, 30); n = 32; path(N, 'chrome', CH, [(r * math.cos(i * 2 * math.pi / n), yy + kier * .002, zz + r * math.sin(i * 2 * math.pi / n)) for i in range(n + 1)], r * .085, 6); q = lambda P: [(a * r, yy + kier * .004, zz + b * r) for a, b in P]
    for A_, B_ in (((-.36, .88), (-.02, .12)), ((.36, .88), (.02, .12)), ((-.02, .12), (.02, .12)), ((-.86, .40), (-.42, -.82)), ((.86, .40), (.42, -.82)), ((-.42, -.82), (-.02, -.10)), ((.42, -.82), (.02, -.10)), ((-.02, -.10), (.02, -.10))): path(N, 'chrome', CH, q([A_, B_]), r * .078, 5)
XS = lambda a, n=15: np.linspace(-a, a, n)
for zz in (.764, .816, .868, .920, .972):      # poziome listwy grilla
    a_ = float(GR(zz)) - .012; path(N, 'chrome', CH, [(a, lico(a, zz) - .016, zz) for a in XS(a_)], .0095, 6)
for zz, r_ in ((1.010, .010), (.728, .010)): path(N, 'chrome', CH, [(a, lico(a, zz) + .000, zz) for a in XS(float(GR(zz)) + (.21 if zz > .9 else .05), 21)], r_, 6)
for zz in (.385, .415, .445): path(N, 'leather', CZ, [(a, lico(a, zz) - .035, zz) for a in XS(.50)], .008, 5)
path(N, 'chrome', CH, [(a, lico(a, .365) + .002, .365) for a in XS(.62)], .009, 5)
for s in (-1, 1):
    path(N, 'chrome', CH, [(s * a, lico(a, b) - .004, b) for a, b in ((.895, .600), (.875, .50), (.855, .400), (.67, .385))], .008, 5)
    for zz in (.45, .52): path(N, 'leather', CZ, [(s * a, lico(a, zz) - .030, zz) for a in np.linspace(.67, .87, 5)], .008, 5)
    # reflektory: czarne wnętrze, dwa moduły soczewek i świetlna litera L
    for a, b in ((.735, .908), (.830, .912)):
        yy, e_ = lico(a, b), .5 * (lico(a - .03, b) - lico(a + .03, b)) / .03; P_0 = lambda d: (s * (a + e_ * d), yy + d, b); cyl(N, 'chrome', (.50, .52, .55), P_0(-.03), P_0(.0025), .034, .002, 24); cyl(N, 'lakb', (.02, .022, .028), P_0(-.02), P_0(.005), .029, .003, 24); cyl(N, 'chrome', (.45, .52, .62), P_0(-.01), P_0(.0065), .015, .003, 16)
    path(N, 'lakb', (.92, .95, 1.0), [(s * a, lico(a, b) + .001, b) for a, b in ((.660, .945), (.660, .852), (.75, .846), (.85, .852))], .0055, 5)
vw(lico(0, .872) + .012, .872, .100, 1); vw(lico(0, 1.045, True) - .006, 1.045, .070, -1)
_ft = bpy.data.fonts.load(str(next(FONTS.glob('SairaCondensed-Bold*'))))
def litery(t, w, h_, M4, kl=(.012, .012, .012)):      # wytłoczone litery o zadanej szerokości i wysokości
    cu = bpy.data.curves.new('n', 'FONT'); cu.body = t; cu.font = _ft; cu.resolution_u = 4; cu.extrude = .0012; o = bpy.data.objects.new('n', cu); sc.collection.objects.link(o); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); v = np.array([q.co[:] for q in me.vertices]); a, b = v.min(0), v.max(0)
    me.transform(M4 @ Matrix.Diagonal((w / (b[0] - a[0]), h_ / (b[1] - a[1]), 1, 1)) @ Matrix.Translation((-(a[0] + b[0]) / 2, -(a[1] + b[1]) / 2, 0))); obj(N, 'lakb', me, kl)
def tablica(yy, zz, w, kier):      # polska tablica: niebieski pasek z PL i napis WL ARTUR
    cube(N, 'leather', (.92, .92, .89), (0, yy, zz), (w, .010, .112), .003); lw = kier * -1; cube(N, 'lakb', (.02, .06, .30), (-lw * (w / 2 - .022), yy + kier * .002, zz), (.040, .010, .106), 0)
    R4 = Matrix(((lw, 0, 0, 0), (0, 0, kier, 0), (0, 1, 0, 0), (0, 0, 0, 1))); poz = lambda x: Matrix.Translation((lw * x, yy + kier * .0056, zz)) @ R4
    litery('WL', .105, .076, poz(-.142)); litery('ARTUR', .270, .080, poz(.090)); litery('PL', .022, .020, Matrix.Translation((0, kier * .002, -.034)) @ poz(-(w / 2 - .022)), (.75, .75, .72))
tablica(lico(0, .555) + .010, .555, .52, 1); tablica(-2.402 - .010, .628, .52, -1); cube(N, 'leather', CZ, (0, lico(0, .555) - .004, .555), (.56, .03, .14), .006)
litery('TOUAREG', .40, .036, Matrix.Translation((0, lico(0, .905, True) - .004, .905)) @ Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1))), CH)
wsp = lambda a, d: float(dach(a)) + d
for s, l in ((-.42, .66), (.24, .54)): path(N, 'rubber', CZ_, [(s, 1.035, wsp(1.035, .016)), (s + l * .45, .945, wsp(.945, .010)), (s + l, .885, wsp(.885, -.012))], .009)
path(N, 'rubber', CZ_, [(0, -2.300, 1.205), (.12, -2.262, 1.245), (.42, -2.215, 1.275)], .008); cyl(N, 'rubber', CZ_, (0, -2.33, 1.185), (0, -2.26, 1.20), .026, .004, 12)
pl = grid((-.05, -1.90, 1.58), (.05, -1.62, 1.74), .010); mesh_sdf(N, 'paint', cone(pl, (0, -1.80, 1.672), (0, -1.70, 1.660), .024, .016, (.8, 1, 1)), (-.05, -1.90, 1.58), .010, (1, 1, 1), .5)      # płetwa anteny
for s in (-1, 1):      # chromowane końcówki wydechu w zderzaku i listwa między nimi
    path(N, 'chrome', CH, [(s * a, lico(a, b, True) - .003, b) for a, b in ((.50, .485), (.78, .490), (.77, .425), (.53, .420), (.50, .485))], .010, 5)
path(N, 'chrome', CH, [(a, lico(a, .488, True) - .001, .488) for a in XS(.49, 9)], .007, 5)
# --- maski: R szkło, G czerń i szczeliny, B lampy; układ jak w auto_i20.py ---
AW, AS, AT, K = 1024, 400, 440, 4; im = Image.new('RGB', (AW * K, (AS * 2 + AT) * K)); ch = list(im.split()); D = [ImageDraw.Draw(c) for c in ch]; M = AW * K / 4.8; HH = (AS * 2 + AT) * K; sz = 95
B_ = lambda q_: [((a + 2.4) * M, AS * K - b * M) for a, b in q_]; T_ = lambda q_: [((a + 2.4) * M, (AS + AT / 2) * K + b * M) for b, a in q_]; P_ = lambda q_, r=0: [((a + 1.15) * M + r * AW * K / 2, HH - b * M) for a, b in q_]; pts = lambda a, b, n=16: [float(v) for v in np.linspace(a, b, n)]
def gl2(q_, n=3): return [tuple(v) for v in gladka(q_, n)]
def szczel(q_, F_, g=9, w=sz): D[1].line(F_(q_), fill=w, width=g, joint='curve')
P1 = lambda a: float(pas(a)) + .034; gora = lambda a: min(float(dach(a)) - .095, 1.560)
okno = [(a, P1(a)) for a in pts(-1.62, .84)] + [(a, gora(a)) for a in pts(.80, -1.50, 50) if gora(a) > P1(a) + .012] + [(-1.62, 1.515), (-1.76, 1.40), (-1.835, 1.27), (-1.80, 1.205), (-1.72, P1(-1.7) + .002)]
szeroko = lambda q_, r: [tuple(v) for v in (np.array(q_) - np.mean(q_, 0)) * (1 + np.array(r) / np.ptp(np.array(q_), 0)) + np.mean(q_, 0)]
D[1].polygon(B_(szeroko(okno, (.05, .045))), fill=255); D[0].polygon(B_(okno), fill=255)
for a, w, sk in ((-.055, .110, .02), (-1.215, .095, .05), (.58, .030, -.02)): D[0].polygon(B_([(a - w / 2 + sk * .4, 1.05), (a + w / 2 + sk * .4, 1.05), (a + w / 2 - sk, 1.65), (a - w / 2 - sk, 1.65)]), fill=0)
d1 = [(1.035, P1(1.03) - .03), (1.075, .95), (1.070, .50), (1.03, .40), (-.065, .39), (-.09, .45), (-.075, P1(-.08) - .03)]; d2 = [(-.075, .45), (-.11, .39), (-.86, .395), (-.955, .52), (-1.02, .72), (-1.17, .86), (-1.225, .98), (-1.235, P1(-1.2) - .03)]
for q_ in (d1, d2): szczel(q_, B_)
szczel([(1.06, 1.125), (1.45, 1.10), (1.95, 1.035)], B_); szczel([(1.93, .48), (2.02, .62), (2.03, .79)], B_); szczel([(-1.86, .55), (-1.98, .72), (-2.02, .90)], B_)
D[1].rounded_rectangle([*B_([(-1.68, 1.075)])[0], *B_([(-1.47, .93)])[0]], 40, outline=sz, width=7)      # klapka wlewu
ciem = [(-2.2, 1.06), (-.10, 1.06), (-.10, 1.66), (-2.2, 1.66)]; m_ = Image.new('L', ch[0].size, 0); ImageDraw.Draw(m_).polygon(B_(okno), fill=255); c_ = Image.new('L', ch[0].size, 0); ImageDraw.Draw(c_).polygon(B_(ciem), fill=255); m_ = Image.composite(m_, c_, c_); m_ = Image.composite(ch[0], Image.new('L', ch[0].size, 0), m_).point(lambda v: 255 if v > 128 else 0); ch[0].paste(123, mask=m_); ch[1].paste(0, mask=m_)      # przyciemniane szyby z tyłu: gładka czerń bez podglądu wnętrza
D[1].polygon(B_([(KR + .43, .10), (KF - .43, .10), (KF - .43, .350), (KR + .43, .350)]), fill=235)
LB = [(2.40, .835), (2.20, .855), (2.00, .930), (1.91, .985), (1.98, 1.000), (2.40, .990)]; D[1].polygon(B_(LB), fill=255)      # reflektor zachodzi na błotnik
D[2].polygon(B_(gl2([(-2.40, .925), (-2.16, .940), (-2.00, 1.000), (-1.96, 1.055), (-2.05, 1.085), (-2.40, 1.085)], 2)), fill=255)
# góra
sw_ = lambda a: float(szer(np.array(a), np.array(float(dach(a))))) - .055; ob = [(-sw_(a), a) for a in pts(.22, 1.005)] + [(sw_(a), a) for a in pts(1.005, .22)]; D[1].polygon(T_(szeroko(ob, (.03, .035))), fill=255); D[0].polygon(T_(ob), fill=255)
D[0].rounded_rectangle([*T_([(-.44, -1.10)])[0], *T_([(.44, .06)])[0]], 40, fill=255); D[1].rounded_rectangle([*T_([(-.46, -1.12)])[0], *T_([(.46, .08)])[0]], 44, fill=255)      # panoramiczny dach
for s in (-1, 1): szczel([(s * .885, 1.10), (s * .860, 1.60), (s * .80, 1.95), (s * .66, 2.17), (0, 2.23)], T_)
D[1].line(T_([(-.86, 1.045), (.86, 1.045)]), fill=170, width=34)
# przód: grill, wloty, lampy
ps = lambda q_: [(s * a, b) for a, b in q_]
D[1].polygon(P_([(-.545, .722), (.545, .722), (.61, .78), (.645, 1.02), (-.645, 1.02), (-.61, .78)]), fill=250); D[1].polygon(P_([(-.49, .345), (.49, .345), (.565, .485), (-.565, .485)]), fill=245); D[1].rectangle([*P_([(-1, .325)])[0], *P_([(1, .1)])[0]], fill=235)
for s in (-1, 1):
    LF = ps([(.640, .820), (.645, .985), (.72, .995), (.97, .985), (.98, .93), (.94, .855), (.80, .825)]); D[1].polygon(P_(szeroko(LF, (.012, .012))), fill=255); D[2].line(P_(ps([(.660, .965), (.660, .850), (.78, .850)])), fill=255, width=16); D[2].line(P_(ps([(.70, .975), (.95, .968)])), fill=255, width=9)
    D[1].polygon(P_(ps([(.660, .380), (.860, .390), (.900, .605), (.625, .600)])), fill=245)
# tył: szyba, klapa, poziome lampy, wnęka tablicy, czarny dół
ts = gl2([(-.72, 1.205), (-.60, 1.545), (.60, 1.545), (.72, 1.205), (.60, 1.185), (-.60, 1.185)], 2); D[1].polygon(P_(szeroko(ts, (.045, .040)), 1), fill=255); D[0].polygon(P_(ts, 1), fill=123); D[1].polygon(P_(ts, 1), fill=0); r1 = lambda q_: P_(q_, 1); szczel([(-.78, 1.21), (-.755, 1.10), (-.70, .92), (-.66, .80), (.66, .80), (.70, .92), (.755, 1.10), (.78, 1.21)], r1); szczel([(-.30, .56), (-.30, .70), (.30, .70), (.30, .56), (-.30, .56)], r1, 7, 80)
D[1].polygon(P_([(-1.05, .1), (-1.05, .46), (-.62, .52), (.62, .52), (1.05, .46), (1.05, .1)], 1), fill=235)
for s in (-1, 1):
    D[2].polygon(P_(ps([(.440, 1.000), (.470, 1.075), (.96, 1.090), (.98, .920), (.80, .915), (.72, .960)]), 1), fill=255); D[1].line(P_(ps([(.455, 1.040), (.95, 1.040)]), 1), fill=150, width=7); D[1].line(P_(ps([(.735, 1.10), (.715, .90)]), 1), fill=sz, width=9); q0, q1 = P_(ps([(.66, .575)]), 1)[0], P_(ps([(.88, .553)]), 1)[0]; D[2].rounded_rectangle([min(q0[0], q1[0]), q0[1], max(q0[0], q1[0]), q1[1]], 8, fill=255)
at = Image.merge('RGB', ch).resize((AW * 2, HH * 2 // K), Image.LANCZOS); at.save(A / f'{N}.webp', quality=88, method=6); PIV[N] = (0, 0, 0)
_r = (Path(__file__).parent / 'rider.py').read_text(); _s = _r[_r.index('# ---- AO do wierzchołków'):_r.index('# ---- podgląd')].replace("PIV = dict(body", "_x = dict(body").replace("'rider-mesh.json'", "'touareg-mesh.json'").replace("'rider.json'", "'touareg.json'"); exec(_s)
import zlib, base64 as b64_; json.dump([b64_.b64encode(zlib.compress(blob, 9)).decode()], open(A / f'{N}-mesh.json', 'w'))
