"""Ford Mondeo Mk5 kombi (2018), szare auto z garażu szwagra: osobny model z własnym atlasem masek. Użycie: python auto_mondeo.py <fonty> <web/assets> <roboczy>
Wymiary: 4,87 x 1,85 x 1,50 m, rozstaw osi 2,85 m. Przód: +Y, Z w górę. Budowa jak w auto_i20.py."""
import sys
from pathlib import Path
_m = (Path(__file__).parent / 'modele.py').read_text(); exec(_m[:_m.index('ATW, ATS, ATT = 1024')].replace("for n_, A_ in AUTA.items(): auto_model(n_, A_)", ''))
from scipy.ndimage import map_coordinates
N, TOP, KF, KR, RK = 'mondeo', 1.475, 1.485, -1.365, .335
OBRYS = [(-1.85, .225), (-2.20, .285), (-2.37, .35), (-2.415, .46), (-2.425, .62), (-2.395, .74), (-2.385, .90), (-2.350, 1.00), (-2.235, 1.13), (-2.02, 1.345), (-1.94, 1.392), (-1.55, 1.432), (-.95, 1.462), (-.35, 1.472), (.02, 1.450), (.34, 1.372), (.74, 1.200), (1.12, 1.022), (1.36, .985), (1.75, .930), (2.08, .862), (2.27, .795), (2.375, .70), (2.425, .57), (2.43, .44), (2.41, .33), (2.31, .245), (2.05, .215), (1.0, .205)]
p = gladka(OBRYS); prof = sorted(((a, b) for a, b in p if b > .66), key=lambda k: k[0]); py, pz = np.array(prof).T; dach = lambda a: np.interp(a, py, pz)
pas = lambda y: .945 + .030 * np.clip((1.0 - np.asarray(y, float)) / 1, -.2, 3.0)      # linia okien wznosi się ku tyłowi
def szer(y, z):
    """połowa szerokości: ostra linia boczna przez klamki, wypukłe błotniki, okna pochylone do środka"""
    P0 = pas(y); w = .912 - .055 * np.clip((.50 - z) / .30, 0, 1) ** 2 - .030 * np.clip((z - .62) / .34, 0, 1) ** 2
    zk = .800 + .030 * np.clip((1.6 - y) / 3.6, 0, 1); w = w + .014 * np.exp(-((z - zk) / .018) ** 2) * np.clip((1.95 - y) / .4, 0, 1) - .014 * np.exp(-((z - zk + .070) / .045) ** 2) * np.clip((1.7 - y) / .4, 0, 1) - .018 * np.exp(-((z - .40) / .055) ** 2) * np.clip(1.15 - np.abs(y - .05) / 1.0, 0, 1)
    w = np.where(z > P0, .872 - .270 * np.clip((z - P0) / (TOP - P0), 0, 1.2) ** 1.25, np.minimum(w, .872 + .5 * np.maximum(P0 - z, 0) ** .8))
    w = w * (1 - .20 * np.clip((y - 1.50) / .92, 0, 1) ** 2.2) * (1 - .12 * np.clip((-1.45 - y) / .97, 0, 1) ** 2.4)
    for k in (KF, KR): w = w + .022 * np.exp(-((np.hypot(y - k, z - RK) - .405) / .050) ** 2) * (z < P0 - .06)
    return w
h = .0175; lo = (-1.08, -2.50, .12); G = grid(lo, (1.08, 2.50, TOP + .07), h); x, y, z = G[..., 0], G[..., 1], G[..., 2]; S = sdf2(p, y[0], z[0]); ax = np.abs(x)
kor = .050 * (ax / .93) ** 2.4; ZZ = np.broadcast_to(np.arange(G.shape[2]) * h, z.shape) + np.where(z > .7, kor, 0); YY = np.broadcast_to(np.arange(G.shape[1])[None, :, None], z.shape); fr = (.150 * np.clip((ax - .30) / .66, 0, 1) ** 2.2 * (y > 1.4) - .100 * np.clip((ax - .32) / .64, 0, 1) ** 2.4 * (y < -1.5)) / h
S = map_coordinates(S, [np.clip(YY + fr, 0, G.shape[1] - 1), np.clip(ZZ / h, 0, G.shape[2] - 1)], order=1, mode='nearest'); f = -smin(-S, -(ax - szer(y, z)), .055)
f = f - .012 * np.exp(-((ax - .56 - .12 * np.clip((2.2 - y) / .9, 0, 1)) / .032) ** 2) * np.clip((y - 1.20) / .15, 0, 1) * np.clip((2.22 - y) / .35, 0, 1) * (z > .72)      # żebra maski
f = np.minimum(f, smin(f, cone(np.stack([ax, y, z], -1), (0, -2.090, 1.372), (.56, -2.050, 1.350), .026, .020), .07))      # spojler dachu
_f0 = f.copy()
def lico(X, Z, tyl=False):
    """położenie blachy przodu albo tyłu w punkcie (x, z)"""
    J = np.arange(G.shape[1])
    for _ in range(40):
        c = map_coordinates(_f0, [np.full(len(J), (X - lo[0]) / h), J, np.full(len(J), (Z - lo[2]) / h)], order=1); r = np.where(c < 0)[0]
        if len(r) > 60: break
        X *= .985
    j = r[0] if tyl else r[-1]; a, b = c[j], c[j - 1 if tyl else j + 1]; return lo[1] + (j + (-1 if tyl else 1) * a / (a - b)) * h
GR = lambda q: np.interp(q, [.400, .425, .60, .735, .755], [.34, .375, .530, .455, .43])      # obrys grilla: pół szerokości na wysokości z
glab = lambda d: 2.425 - .150 * np.clip((ax - .30) / .66, 0, 1) ** 2.2 - d
f = np.maximum(f, -np.maximum.reduce([ax - GR(z), .412 - z, z - .742, glab(.125) - y]))      # sześciokątny grill
f = np.maximum(f, -np.maximum.reduce([ax - (.46 + .4 * (z - .27)), .265 - z, z - .352, glab(.09) - y]))      # dolny wlot
f = np.maximum(f, -np.maximum.reduce([np.abs(ax - .715) - .085 - .30 * (z - .33), .310 - z, z - .455, glab(.075) - y]))      # boczne wloty
f = np.maximum(f, -np.maximum.reduce([ax - .30, .690 - z, z - .825, y + 2.365]))      # wnęka na tablicę w zderzaku
for k in (KF, KR): f = np.maximum(f, -np.maximum(np.hypot(y - k, z - RK) - .366, .64 - ax))
# maska po lekkiej stłuczce: odchylona na zawiasach przy szybie, wyżej z jednej strony, z załamaniem w poprzek i wgnieceniem na przedniej krawędzi
SM = lambda q: np.interp(q, [1.14, 1.60, 1.95, 2.16, 2.24], [.835, .810, .735, .555, .40]); OBM = np.maximum.reduce([ax - SM(y), 1.135 - y, y - 2.235]); X_ = np.asarray(x, float); t_ = np.clip((y - 1.15) / 1.08, 0, 1)
POD = t_ * (.050 + .030 * X_ / .7) + .030 * np.exp(-((y - 1.80 - .10 * X_) / .085) ** 2) * np.clip((SM(y) - ax) / .12, .25, 1) - .040 * np.exp(-((X_ - .26) / .20) ** 2 - ((y - 2.17) / .13) ** 2) + .012 * np.exp(-((X_ + .28) / .13) ** 2 - ((y - 2.10) / .16) ** 2)
IJ = np.indices(f.shape, dtype=np.float32); IJ[2] -= (POD / h).astype(np.float32); fm = map_coordinates(f, IJ, order=1, mode='nearest'); f = np.maximum(f, -np.maximum.reduce([OBM, -(f + .045), .66 - z])); f = np.minimum(f, np.maximum.reduce([fm, -(fm + .027), OBM + .010, .66 - z + POD])); del IJ, fm
def kol(v):
    c = np.ones((len(v), 3)); g_ = v[:, 2] < .235; q0 = map_coordinates(_f0, ((v - np.array(lo)) / h).T, order=1, mode='nearest'); g_ |= (q0 < -.016) & (np.abs(v[:, 0]) < SM(v[:, 1]) + .01) & (v[:, 1] > 1.12) & (v[:, 1] < 2.25) & (v[:, 2] > .62)
    for k in (KF, KR): g_ |= (np.hypot(v[:, 1] - k, v[:, 2] - RK) < .381) & (np.abs(v[:, 0]) < .862)
    c[g_] = .012; return c
mesh_sdf(N, 'paint', f.astype(np.float32), lo, h, kol, .080)
CZ, SR, CH = (.018, .018, .02), (.50, .51, .53), (.74, .75, .77)
for k in (KF, KR):      # koła 235/45 R18: dziesięć smukłych ramion parami, w środku tarcza
    for s in (-1, 1):
        torus(N, 'rubber', CZ, (s * .790, k, RK), .280, .054, M=44, m=10); cyl(N, 'rubber', CZ, (s * .715, k, RK), (s * .858, k, RK), .306, .02, 44); cyl(N, 'rubber', (.012, .012, .013), (s * .848, k, RK), (s * .8585, k, RK), .234, 0, 36); torus(N, 'chrome', SR, (s * .858, k, RK), .234, .013, M=44, m=8); cyl(N, 'chrome', (.16, .165, .17), (s * .848, k, RK), (s * .861, k, RK), .148, .004, 30); cyl(N, 'chrome', SR, (s * .835, k, RK), (s * .874, k, RK), .050, .010, 20); cyl(N, 'lakb', (.01, .03, .12), (s * .872, k, RK), (s * .878, k, RK), .030, .002, 16)
        for j in range(5):
            for d in (-.20, .20): a = j * 2 * math.pi / 5 + math.pi / 2 + d; cube(N, 'chrome', SR, (s * .866, k + .142 * math.cos(a), RK + .142 * math.sin(a)), (.018, .188, .022), .005, (a - d * .45, 0, 0))
            a = j * 2 * math.pi / 5 + .3; cyl(N, 'chrome', (.3, .3, .32), (s * .870, k + .036 * math.cos(a), RK + .036 * math.sin(a)), (s * .877, k + .036 * math.cos(a), RK + .036 * math.sin(a)), .005, 0, 8)
bok = lambda yy, zz: float(szer(np.array(float(yy)), np.array(float(zz))))
for s in (-1, 1):
    Y0 = .83; ZL = 1.045; g_ = grid((s * 1.0 - .19, Y0 - .15, ZL - .12), (s * 1.0 + .19, Y0 + .17, ZL + .14), .012); mesh_sdf(N, 'paint', smin(cone(g_, (s * .945, Y0, ZL), (s * 1.055, Y0 - .012, ZL + .006), .066, .056, (1, .78, 1)), cone(g_, (s * .93, Y0 + .03, ZL - .02), (s * 1.02, Y0 + .02, ZL - .02), .038, .03), .03), (s * 1.0 - .19, Y0 - .15, ZL - .12), .012, (1, 1, 1), .30)
    cube(N, 'leather', CZ, (s * .895, Y0 + .02, ZL - .065), (.12, .07, .035), .012, (0, s * .3, 0)); cube(N, 'chrome', (.30, .33, .36), (s * 1.000, Y0 - .062, ZL + .002), (.135, .006, .085), .003, (0, 0, s * .10)); cube(N, 'lakb', (.9, .35, .02), (s * 1.045, Y0 + .040, ZL + .004), (.075, .010, .012), .003)
    for yy in (.20, -.86): cube(N, 'paint', (1, 1, 1), (s * (bok(yy, .845) + .015), yy, .850), (.022, .200, .024), .009); cube(N, 'chrome', CH, (s * (bok(yy, .845) + .026), yy, .850), (.004, .185, .005), .002); cube(N, 'leather', (.01, .01, .01), (s * (bok(yy, .835) - .004), yy, .828), (.016, .11, .030), .008)
    # relingi na całej długości dachu i chromowana ramka okien
    rl = [(s * (.602 - .02 * abs(a + .7)), a, float(dach(a)) + .010) for a in np.linspace(-.02, -1.80, 10)]; path(N, 'chrome', SR, [(rl[0][0], .08, rl[0][2] - .040), *rl, (rl[-1][0], -1.89, rl[-1][2] - .045)], .012, 6)
    path(N, 'chrome', CH, [(s * (bok(a, float(pas(a)) + .016) + .001), a, float(pas(a)) + .016) for a in np.linspace(.90, -1.95, 18)], .0065, 5)
def owal(yy, zz, r, kier):      # niebieski owal z jasną obwódką
    ob = [(r * math.cos(i * math.pi / 16), r * .40 * math.sin(i * math.pi / 16)) for i in range(33)]
    for k in range(5): cube(N, 'lakb', (.010, .035, .16), (0, yy, zz + r * .30 * (k - 2) / 2.4), (2 * r * math.sqrt(max(.05, 1 - ((k - 2) / 2.9) ** 2)) * .97, .008, r * .20), 0)
    path(N, 'chrome', CH, [(a, yy + kier * .004, zz + b) for a, b in ob], r * .055, 6)
XS = lambda a, n=15: np.linspace(-a, a, n)
for zz in (.455, .500, .545, .590, .635, .680, .720):      # poziome listwy grilla
    a_ = float(GR(zz)) - .010; path(N, 'chrome', CH, [(a, lico(a, zz) - .018, zz) for a in XS(a_)], .0072, 6)
path(N, 'chrome', CH, [(s_ * float(GR(zz)), lico(float(GR(zz)), zz) + .001, zz) for s_, L_ in ((-1, (.412, .47, .53, .60, .67, .735, .745)), (1, (.745, .735, .67, .60, .53, .47, .412))) for zz in L_] + [(-float(GR(.412)), lico(.34, .412) + .001, .412)], .0095, 6)      # chromowana ramka
for zz in (.290, .325): path(N, 'leather', CZ, [(a, lico(a, zz) - .035, zz) for a in XS(.45)], .008, 5)
for s in (-1, 1):
    path(N, 'chrome', CH, [(s * a, lico(a, b) - .003, b) for a, b in ((.635, .460), (.810, .455), (.805, .395))], .0065, 5)      # halogeny w zderzaku
    yy, e_ = lico(.725, .385), .5 * (lico(.695, .385) - lico(.755, .385)) / .03; Pm = lambda d: (s * (.725 + e_ * d), yy + d, .385); cyl(N, 'chrome', (.55, .57, .6), Pm(-.06), Pm(-.020), .042, .003, 20); cyl(N, 'lakb', (.75, .78, .82), Pm(-.03), Pm(-.016), .033, .003, 20)
    for a, b in ((.660, .728), (.750, .742)):      # wąskie reflektory: dwie soczewki i świetlna listwa pod nimi
        yy, e_ = lico(a, b), .5 * (lico(a - .03, b) - lico(a + .03, b)) / .03; P_0 = lambda d: (s * (a + e_ * d), yy + d, b); cyl(N, 'chrome', (.50, .52, .55), P_0(-.03), P_0(.0025), .029, .002, 24); cyl(N, 'lakb', (.02, .022, .028), P_0(-.02), P_0(.005), .025, .003, 24); cyl(N, 'chrome', (.45, .52, .62), P_0(-.01), P_0(.0065), .013, .003, 16)
    path(N, 'lakb', (.92, .95, 1.0), [(s * a, lico(a, b) + .001, b) for a, b in ((.545, .690), (.62, .688), (.70, .697), (.785, .715))], .0050, 5)
owal(lico(0, .790) + .010, .790, .088, 1); owal(lico(0, .915, True) - .006, .915, .070, -1)
_ft = bpy.data.fonts.load(str(next(FONTS.glob('SairaCondensed-Bold*'))))
def litery(t, w, h_, M4, kl=(.012, .012, .012)):
    cu = bpy.data.curves.new('n', 'FONT'); cu.body = t; cu.font = _ft; cu.resolution_u = 4; cu.extrude = .0012; o = bpy.data.objects.new('n', cu); sc.collection.objects.link(o); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); v = np.array([q.co[:] for q in me.vertices]); a, b = v.min(0), v.max(0)
    me.transform(M4 @ Matrix.Diagonal((w / (b[0] - a[0]), h_ / (b[1] - a[1]), 1, 1)) @ Matrix.Translation((-(a[0] + b[0]) / 2, -(a[1] + b[1]) / 2, 0))); obj(N, 'lakb', me, kl)
def tablica(yy, zz, w, kier):      # tablica rejestracyjna z wymyślonym napisem, nie z prawdziwego auta
    cube(N, 'leather', (.92, .92, .89), (0, yy, zz), (w, .010, .112), .003); lw = kier * -1; cube(N, 'lakb', (.02, .06, .30), (-lw * (w / 2 - .022), yy + kier * .002, zz), (.040, .010, .106), 0)
    R4 = Matrix(((lw, 0, 0, 0), (0, 0, kier, 0), (0, 1, 0, 0), (0, 0, 0, 1))); poz = lambda x: Matrix.Translation((lw * x, yy + kier * .0056, zz)) @ R4
    litery('WL', .088, .078, poz(-.156)); litery('SWAGGER', .322, .080, poz(.080)); litery('PL', .022, .020, Matrix.Translation((0, kier * .002, -.034)) @ poz(-(w / 2 - .022)), (.75, .75, .72))
tablica(lico(0, .500) + .012, .500, .52, 1); tablica(-2.365 - .010, .755, .52, -1); cube(N, 'leather', CZ, (0, lico(0, .500) - .004, .500), (.54, .03, .125), .006)
litery('MONDEO', .30, .030, Matrix.Translation((-.47, lico(.47, .735, True) - .004, .735)) @ Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1))), CH)
wsp = lambda a, d: float(dach(a)) + d
for s, l in ((-.42, .66), (.24, .54)): path(N, 'rubber', CZ_, [(s, 1.085, wsp(1.085, .014)), (s + l * .45, 1.000, wsp(1.000, .010)), (s + l, .940, wsp(.940, -.010))], .009)
path(N, 'rubber', CZ_, [(0, -2.335, 1.045), (.12, -2.300, 1.085), (.40, -2.255, 1.120)], .008); cyl(N, 'rubber', CZ_, (0, -2.37, 1.020), (0, -2.30, 1.045), .026, .004, 12)
pl = grid((-.05, -1.90, 1.36), (.05, -1.62, 1.52), .010); mesh_sdf(N, 'paint', cone(pl, (0, -1.80, 1.444), (0, -1.70, 1.440), .024, .016, (.8, 1, 1)), (-.05, -1.90, 1.36), .010, (1, 1, 1), .5)      # płetwa anteny
for s in (-1, 1):      # chromowane końcówki wydechu w zderzaku i listwa między nimi
    path(N, 'chrome', CH, [(s * a, lico(a, b, True) - .003, b) for a, b in ((.52, .335), (.72, .340), (.71, .290), (.54, .287), (.52, .335))], .010, 5)
path(N, 'chrome', CH, [(a, lico(a, .400, True) - .001, .400) for a in XS(.62, 9)], .007, 5)
# --- maski: R szkło, G czerń i szczeliny, B lampy; układ jak w auto_i20.py ---
AW, AS, AT, K = 1024, 400, 440, 4; im = Image.new('RGB', (AW * K, (AS * 2 + AT) * K)); ch = list(im.split()); D = [ImageDraw.Draw(c) for c in ch]; M = AW * K / 4.8; HH = (AS * 2 + AT) * K; sz = 95
B_ = lambda q_: [((a + 2.4) * M, AS * K - b * M) for a, b in q_]; T_ = lambda q_: [((a + 2.4) * M, (AS + AT / 2) * K + b * M) for b, a in q_]; P_ = lambda q_, r=0: [((a + 1.15) * M + r * AW * K / 2, HH - b * M) for a, b in q_]; pts = lambda a, b, n=16: [float(v) for v in np.linspace(a, b, n)]
def gl2(q_, n=3): return [tuple(v) for v in gladka(q_, n)]
def szczel(q_, F_, g=9, w=sz): D[1].line(F_(q_), fill=w, width=g, joint='curve')
P1 = lambda a: float(pas(a)) + .030; gora = lambda a: min(float(dach(a)) - .082, 1.365)
okno = [(a, P1(a)) for a in pts(-1.86, .92)] + [(a, gora(a)) for a in pts(.88, -1.62, 50) if gora(a) > P1(a) + .012] + [(-1.76, 1.325), (-1.93, 1.215), (-2.05, 1.105), (-2.03, 1.070), (-1.94, P1(-1.9) + .002)]
szeroko = lambda q_, r: [tuple(v) for v in (np.array(q_) - np.mean(q_, 0)) * (1 + np.array(r) / np.ptp(np.array(q_), 0)) + np.mean(q_, 0)]
D[1].polygon(B_(szeroko(okno, (.05, .045))), fill=255); D[0].polygon(B_(okno), fill=255)
for a, w, sk in ((-.02, .105, .02), (-1.16, .085, .05), (.62, .028, -.02)): D[0].polygon(B_([(a - w / 2 + sk * .4, .90), (a + w / 2 + sk * .4, .90), (a + w / 2 - sk, 1.45), (a - w / 2 - sk, 1.45)]), fill=0)
d1 = [(1.075, P1(1.07) - .03), (1.105, .82), (1.095, .40), (1.05, .30), (-.030, .29), (-.055, .35), (-.040, P1(-.05) - .03)]; d2 = [(-.040, .35), (-.075, .29), (-.84, .295), (-.945, .42), (-1.01, .61), (-1.14, .74), (-1.185, .86), (-1.195, P1(-1.2) - .03)]
for q_ in (d1, d2): szczel(q_, B_)
szczel([(1.10, .955), (1.45, .925), (1.95, .840)], B_); szczel([(1.86, .38), (1.95, .50), (1.97, .66)], B_); szczel([(-1.80, .45), (-1.92, .60), (-1.98, .74)], B_)
D[1].rounded_rectangle([*B_([(-1.66, .930)])[0], *B_([(-1.47, .79)])[0]], 40, outline=sz, width=7)      # klapka wlewu
ciem = [(-2.2, .90), (-.07, .90), (-.07, 1.5), (-2.2, 1.5)]; m_ = Image.new('L', ch[0].size, 0); ImageDraw.Draw(m_).polygon(B_(okno), fill=255); c_ = Image.new('L', ch[0].size, 0); ImageDraw.Draw(c_).polygon(B_(ciem), fill=255); m_ = Image.composite(m_, c_, c_); m_ = Image.composite(ch[0], Image.new('L', ch[0].size, 0), m_).point(lambda v: 255 if v > 128 else 0); ch[0].paste(123, mask=m_); ch[1].paste(0, mask=m_)      # przyciemniane szyby z tyłu: gładka czerń bez podglądu wnętrza
D[1].polygon(B_([(KR + .43, .10), (KF - .43, .10), (KF - .43, .262), (KR + .43, .262)]), fill=235)
LB = [(2.42, .660), (2.20, .672), (1.98, .735), (1.84, .800), (1.93, .812), (2.42, .790)]; D[1].polygon(B_(LB), fill=255)      # reflektor zachodzi na błotnik
D[2].polygon(B_(gl2([(-2.42, .800), (-2.18, .812), (-2.00, .862), (-1.95, .905), (-2.05, .945), (-2.42, .955)], 2)), fill=255)
# góra
sw_ = lambda a: float(szer(np.array(a), np.array(float(dach(a))))) - .055; ob = [(-sw_(a), a) for a in pts(.30, 1.050)] + [(sw_(a), a) for a in pts(1.050, .30)]; D[1].polygon(T_(szeroko(ob, (.03, .035))), fill=255); D[0].polygon(T_(ob), fill=255)
D[1].rounded_rectangle([*T_([(-.005, -1.86)])[0], *T_([(.005, -1.84)])[0]], 4, fill=60)      # dach w kolorze nadwozia
for s in (-1, 1): szczel([(s * .840, 1.14), (s * .815, 1.60), (s * .74, 1.95), (s * .56, 2.16), (0, 2.24)], T_)
D[1].line(T_([(-.81, 1.090), (.81, 1.090)]), fill=170, width=34)
# przód: grill, wloty, lampy
ps = lambda q_: [(s * a, b) for a, b in q_]
D[1].polygon(P_([(-.34, .405), (.34, .405), (.375, .425), (.535, .60), (.462, .748), (-.462, .748), (-.535, .60), (-.375, .425)]), fill=250); D[1].polygon(P_([(-.45, .260), (.45, .260), (.50, .356), (-.50, .356)]), fill=245); D[1].rectangle([*P_([(-1, .240)])[0], *P_([(1, .1)])[0]], fill=235)
for s in (-1, 1):
    LF = ps([(.515, .668), (.500, .755), (.62, .782), (.80, .800), (.92, .800), (.90, .745), (.78, .695), (.64, .670)]); D[1].polygon(P_(szeroko(LF, (.012, .012))), fill=255); D[2].line(P_(ps([(.53, .690), (.66, .690), (.80, .718)])), fill=255, width=16); D[2].line(P_(ps([(.60, .772), (.88, .788)])), fill=255, width=9)
    nz = lambda q_: T_([(a, lico(a, b)) for a, b in q_]); D[1].polygon(nz(szeroko(LF, (.012, .012))), fill=255); D[2].line(nz(ps([(.53, .690), (.66, .690), (.80, .718)])), fill=255, width=16); D[2].line(nz(ps([(.60, .772), (.88, .788)])), fill=255, width=9)      # skos przodu bierze teksturę z góry
    D[1].polygon(P_(ps([(.640, .315), (.785, .320), (.820, .460), (.625, .458)])), fill=245)
# tył: szyba, klapa, poziome lampy, wnęka tablicy, czarny dół
ts = gl2([(-.700, 1.040), (-.565, 1.325), (.565, 1.325), (.700, 1.040), (.58, 1.018), (-.58, 1.018)], 2); D[1].polygon(P_(szeroko(ts, (.045, .040)), 1), fill=255); D[0].polygon(P_(ts, 1), fill=123); D[1].polygon(P_(ts, 1), fill=0); r1 = lambda q_: P_(q_, 1); szczel([(-.745, 1.05), (-.715, .95), (-.66, .80), (-.63, .645), (.63, .645), (.66, .80), (.715, .95), (.745, 1.05)], r1); szczel([(-.30, .69), (-.30, .825), (.30, .825), (.30, .69), (-.30, .69)], r1, 7, 80)
D[1].polygon(P_([(-1.05, .1), (-1.05, .30), (-.62, .37), (.62, .37), (1.05, .30), (1.05, .1)], 1), fill=235)
for s in (-1, 1):
    D[2].polygon(P_(ps([(.420, .845), (.440, .925), (.70, .955), (.95, .960), (.96, .800), (.78, .795), (.62, .825)]), 1), fill=255); D[1].line(P_(ps([(.435, .888), (.95, .895)]), 1), fill=150, width=7); D[1].line(P_(ps([(.690, .97), (.665, .78)]), 1), fill=sz, width=9); q0, q1 = P_(ps([(.62, .475)]), 1)[0], P_(ps([(.80, .455)]), 1)[0]; D[2].rounded_rectangle([min(q0[0], q1[0]), q0[1], max(q0[0], q1[0]), q1[1]], 8, fill=255)
at = Image.merge('RGB', ch).resize((AW * 2, HH * 2 // K), Image.LANCZOS); at.save(A / f'{N}.webp', quality=88, method=6); PIV[N] = (0, 0, 0)
_r = (Path(__file__).parent / 'rider.py').read_text(); _s = _r[_r.index('# ---- AO do wierzchołków'):_r.index('# ---- podgląd')].replace("PIV = dict(body", "_x = dict(body").replace("'rider-mesh.json'", "'mondeo-mesh.json'").replace("'rider.json'", "'mondeo.json'"); exec(_s)
import zlib, base64 as b64_; json.dump([b64_.b64encode(zlib.compress(blob, 9)).decode()], open(A / f'{N}-mesh.json', 'w'))
