"""Hyundai i20 (PB po zmianach z 2012 roku), auto spod Pogodnej 5: osobny model z własnym atlasem masek. Użycie: python auto_i20.py <fonty> <web/assets> <roboczy> [--preview]
Wymiary: 3,995 x 1,71 x 1,49 m, rozstaw osi 2,525 m. Przód: +Y, Z w górę. Bryły, wypalanie cienia i zapis pochodzą z modele.py i rider.py."""
import sys
from pathlib import Path
_m = (Path(__file__).parent / 'modele.py').read_text(); exec(_m[:_m.index('ATW, ATS, ATT = 1024')].replace("for n_, A_ in AUTA.items(): auto_model(n_, A_)", ''))
from scipy.ndimage import map_coordinates, gaussian_filter
N, TOP, KF, KR, RK = 'i20', 1.49, 1.205, -1.32, .302
OBRYS = [(-1.86, .235), (-1.965, .33), (-1.995, .50), (-1.985, .66), (-1.935, .74), (-1.925, .90), (-1.885, 1.01), (-1.665, 1.375), (-1.60, 1.425), (-1.30, 1.468), (-.75, 1.49), (-.15, 1.478), (.22, 1.42), (.62, 1.225), (1.06, .985), (1.32, .935), (1.62, .870), (1.83, .790), (1.950, .690), (1.995, .55), (1.997, .42), (1.985, .30), (1.88, .215)]
p = gladka(OBRYS); prof = sorted(((a, b) for a, b in p if b > .55), key=lambda k: k[0]); py, pz = np.array(prof).T; dach = lambda a: np.interp(a, py, pz)
pas = lambda y: .945 + .055 * np.clip((.85 - np.asarray(y, float)) / 1, -.2, 2.3)      # linia okien wznosi się do tyłu
def szer(y, z):
    """połowa szerokości nadwozia: boki lekko wypukłe, okna pochylone do środka, przetłoczenie od klamki do lampy"""
    P0 = pas(y); w = .848 - .055 * np.clip((.50 - z) / .32, 0, 1) ** 2 - .020 * np.clip((z - .62) / .35, 0, 1) ** 2
    zk = .775 + .085 * np.clip((.9 - y) / 2.6, 0, 1); w = w + .010 * np.exp(-((z - zk) / .022) ** 2) * np.clip((1.25 - y) / .4, 0, 1) - .009 * np.exp(-((z - zk + .055) / .035) ** 2) * np.clip((1.2 - y) / .4, 0, 1) - .012 * np.exp(-((z - .40) / .05) ** 2) * np.clip(1 - np.abs(y + .05) / 1.0, 0, 1)
    w = np.where(z > P0, .826 - .225 * np.clip((z - P0) / (TOP - P0), 0, 1.2) ** 1.2, np.minimum(w, .826 + .5 * np.maximum(P0 - z, 0) ** .8))
    w = w * (1 - .20 * np.clip((y - 1.20) / .80, 0, 1) ** 2.2) * (1 - .13 * np.clip((-1.15 - y) / .85, 0, 1) ** 2.4)
    for k in (KF, KR): w = w + .021 * np.exp(-((np.hypot(y - k, z - RK) - .372) / .045) ** 2) * (z < P0 - .12)
    return w
od = 0; h = .0165; lo = (-.96, -2.06, .10); G = grid(lo, (.96, 2.06, TOP + .07), h); x, y, z = G[..., 0], G[..., 1], G[..., 2]; S = sdf2(p, y[0], z[0]); ax = np.abs(x)
kor = .050 * (ax / .82) ** 2.4; ZZ = np.broadcast_to(np.arange(G.shape[2]) * h, z.shape) + np.where(z > .55, kor, 0); YY = np.broadcast_to(np.arange(G.shape[1])[None, :, None], z.shape); fr = (.115 * np.clip((ax - .22) / .62, 0, 1) ** 2.1 * (y > 1.1) - .075 * np.clip((ax - .25) / .60, 0, 1) ** 2.2 * (y < -1.1)) / h
S = map_coordinates(S, [np.clip(YY + fr, 0, G.shape[1] - 1), np.clip(ZZ / h, 0, G.shape[2] - 1)], order=1, mode='nearest'); f = -smin(-S, -(ax - szer(y, z)), .060)
f = f - .011 * np.exp(-((ax - .50 - .10 * np.clip((1.9 - y) / .8, 0, 1)) / .035) ** 2) * np.clip((y - 1.02) / .15, 0, 1) * (z > .72)      # przetłoczenia maski
f = np.minimum(f, smin(f, cone(np.stack([ax, y, z], -1), (0, -1.645, 1.432), (.50, -1.63, 1.418), .024, .020), .03))      # spojler nad szybą
for a, b, zz0, zz1, gl_ in ((0, .50, .285, .485, .045), (0, .33, .655, .700, .020)): f = np.maximum(f, -np.maximum.reduce([ax - (b - .22 * np.clip((.40 - z) / .12, 0, 1) if zz0 < .5 else b), zz0 - z, z - zz1, 1.985 - gl_ - .11 * np.clip((ax - .22) / .62, 0, 1) ** 2.1 - y]))      # wloty: duży sześciokąt i wąska szczelina ze znaczkiem
f = np.maximum(f, -np.maximum.reduce([ax - .29, .755 - z, z - .905, y + 1.915]))      # wnęka na tablicę w klapie
for k in (KF, KR): f = np.maximum(f, -np.maximum(np.hypot(y - k, z - RK) - .350, .585 - ax))
def kol(v):
    c = np.ones((len(v), 3)); g_ = v[:, 2] < .20
    for k in (KF, KR): g_ |= (np.hypot(v[:, 1] - k, v[:, 2] - RK) < .362) & (np.abs(v[:, 0]) < .80)
    c[g_] = .012; return c
mesh_sdf(N, 'paint', f.astype(np.float32), lo, h, kol, .085)
CZ, SR = (.018, .018, .02), (.46, .47, .49)
for k in (KF, KR):      # koła 185/60 R15 z kołpakami o siedmiu podwójnych ramionach
    for s in (-1, 1):
        torus(N, 'rubber', CZ, (s * .745, k, RK), .232, .070, M=36, m=10); cyl(N, 'rubber', (.014, .014, .015), (s * .66, k, RK), (s * .765, k, RK), .19, 0, 24); torus(N, 'chrome', SR, (s * .798, k, RK), .186, .013, M=36, m=8); cyl(N, 'chrome', SR, (s * .755, k, RK), (s * .806, k, RK), .048, .010, 18); cyl(N, 'chrome', (.25, .26, .28), (s * .804, k, RK), (s * .808, k, RK), .024, .002, 14)
        for j in range(7):
            for d in (-.115, .115): a = j * 2 * math.pi / 7 + .2 + d; cube(N, 'chrome', SR, (s * .792, k + .114 * math.cos(a), RK + .114 * math.sin(a)), (.016, .150, .024), .005, (a - d * .55, 0, 0))
for s in (-1, 1):      # lusterka: lakierowana obudowa, czarna stopka i szkło
    Y0 = .80; g_ = grid((s * .95 - .17, Y0 - .13, .93), (s * .95 + .17, Y0 + .15, 1.16), .011); mesh_sdf(N, 'paint', smin(cone(g_, (s * .905, Y0, 1.035), (s * 1.0, Y0 - .012, 1.040), .062, .052, (1, .80, 1)), cone(g_, (s * .90, Y0 + .03, 1.02), (s * .98, Y0 + .02, 1.02), .04, .03), .03), (s * .95 - .17, Y0 - .13, .93), .011, (1, 1, 1), .30)
    cube(N, 'leather', CZ, (s * .845, Y0 + .02, .985), (.11, .07, .035), .012, (0, s * .3, 0)); cube(N, 'chrome', (.30, .33, .36), (s * .955, Y0 - .062, 1.037), (.115, .006, .080), .003, (0, 0, s * .10))
    for yy in (-.095, -.965): cube(N, 'leather', CZ, (s * (float(szer(np.array(yy), np.array(.835))) + .013), yy, .835 + (.012 if yy < -.5 else 0)), (.024, .185, .024), .009); cube(N, 'leather', (.01, .01, .01), (s * (float(szer(np.array(yy), np.array(.825))) - .004), yy, .815 + (.012 if yy < -.5 else 0)), (.016, .11, .030), .007)
    path(N, 'leather', CZ, [(s * .640, .20, 1.418), (s * .640, -.4, 1.452), (s * .632, -1.1, 1.440), (s * .600, -1.55, 1.402)], .006)      # listwy dachu
    cyl(N, 'chrome', (.8, .8, .82), (s * .600, 1.80 - .02, .375), (s * .600, 1.90, .375), .040, .004, 18)
SKOS = math.radians(18)
def znaczek(yy, zz, w, zn):      # pochylone H w owalu
    n = 26; path(N, 'chrome', (.72, .73, .75), [(w * math.cos(i * 2 * math.pi / n), yy, zz + w * .56 * math.sin(i * 2 * math.pi / n)) for i in range(n + 1)], .0055, 2)
    for s in (-1, 1): path(N, 'chrome', (.72, .73, .75), [(zn * (s * .40 * w - .16 * w), yy, zz - .42 * w), (zn * (s * .34 * w), yy, zz), (zn * (s * .40 * w + .16 * w), yy, zz + .42 * w)], .0065, 4)
    path(N, 'chrome', (.72, .73, .75), [(-.36 * w, yy, zz - .05 * w), (0, yy, zz), (.36 * w, yy, zz + .05 * w)], .0055, 4)
znaczek(1.972, .698, .066, 1); znaczek(-1.950, .958, .058, -1)
for zz in (.325, .365, .405, .445): cube(N, 'leather', CZ, (0, 1.948, zz), (.80 - .42 * max(0, .40 - zz) / .12 * .5, .012, .010), .003)      # żebra wlotu
cube(N, 'chrome', (.55, .56, .58), (0, 1.945, .668), (.56, .010, .010), .004)
_ft = bpy.data.fonts.load(str(next(FONTS.glob('SairaCondensed-Bold*'))))
def litery(t, w, h_, M4, kl=(.012, .012, .012)):      # wytłoczone litery o zadanej szerokości i wysokości
    cu = bpy.data.curves.new('n', 'FONT'); cu.body = t; cu.font = _ft; cu.resolution_u = 4; cu.extrude = .0012; o = bpy.data.objects.new('n', cu); sc.collection.objects.link(o); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); v = np.array([q.co[:] for q in me.vertices]); a, b = v.min(0), v.max(0)
    me.transform(M4 @ Matrix.Diagonal((w / (b[0] - a[0]), h_ / (b[1] - a[1]), 1, 1)) @ Matrix.Translation((-(a[0] + b[0]) / 2, -(a[1] + b[1]) / 2, 0))); obj(N, 'lakb', me, kl)
def tablica(yy, zz, w, kier):      # polska tablica: niebieski pasek z PL i napis WL LESŁAW
    cube(N, 'lakb', (.78, .78, .75), (0, yy, zz), (w, .010, .112), .003); lw = kier * -1; cube(N, 'lakb', (.02, .06, .30), (-lw * (w / 2 - .022), yy + kier * .002, zz), (.040, .010, .106), 0)
    R4 = Matrix(((lw, 0, 0, 0), (0, 0, kier, 0), (0, 1, 0, 0), (0, 0, 0, 1))); poz = lambda x: Matrix.Translation((lw * x, yy + kier * .0056, zz)) @ R4
    litery('WL', .105, .076, poz(-.142)); litery('LESŁAW', .285, .082, poz(.094)); litery('PL', .022, .020, Matrix.Translation((0, kier * .002, -.034)) @ poz(-(w / 2 - .022)), (.75, .75, .72))
tablica(2.000, .525, .52, 1); tablica(-1.938, .832, .52, -1)
wsp = lambda a, d: float(dach(a)) + d
for s, l in ((-.36, .56), (.20, .46)): path(N, 'rubber', CZ_, [(s, 1.045, wsp(1.045, .014)), (s + l * .45, .975, wsp(.975, .008)), (s + l, .925, wsp(.925, -.012))], .008)
path(N, 'rubber', CZ_, [(0, -1.915, 1.02), (.10, -1.890, 1.055), (.34, -1.862, 1.075)], .007); cyl(N, 'rubber', CZ_, (0, -1.93, 1.012), (0, -1.88, 1.022), .022, .004, 12)
path(N, 'rubber', CZ_, [(0, -1.36, 1.462), (0, -1.40, 1.485), (0, -1.68, 1.70)], .0045); cyl(N, 'chrome', (.35, .35, .36), (.42, -1.93, .265), (.42, -2.0, .26), .026, 0, 12)
# --- maski: R szkło, G czerń i szczeliny, B lampy; bok, góra, przód, tył w jednej kolumnie ---
AW, AS, AT, K = 1024, 400, 440, 4; im = Image.new('RGB', (AW * K, (AS * 2 + AT) * K)); ch = list(im.split()); D = [ImageDraw.Draw(c) for c in ch]; M = AW * K / 4.8; HH = (AS * 2 + AT) * K; sz = 95
B_ = lambda q_: [((a + 2.4) * M, AS * K - b * M) for a, b in q_]; T_ = lambda q_: [((a + 2.4) * M, (AS + AT / 2) * K + b * M) for b, a in q_]; P_ = lambda q_, r=0: [((a + 1.15) * M + r * AW * K / 2, HH - b * M) for a, b in q_]; pts = lambda a, b, n=16: [float(v) for v in np.linspace(a, b, n)]
def gl2(q_, n=3): return [tuple(v) for v in gladka(q_, n)]
def szczel(q_, F_, g=9, w=sz): D[1].line(F_(q_), fill=w, width=g, joint='curve')
P1 = lambda a: float(pas(a)) + .030; gora = lambda a: min(float(dach(a)) - .080, 1.388)
okno = [(a, P1(a)) for a in pts(-1.02, .84)] + [(a, gora(a)) for a in pts(.78, -.92, 40) if gora(a) > P1(a) + .012] + [(-1.06, 1.372), (-1.17, 1.300), (-1.222, 1.205), (-1.185, 1.120), (-1.10, P1(-1.1) + .004)]
szeroko = lambda q_, r: [tuple(v) for v in (np.array(q_) - np.mean(q_, 0)) * (1 + np.array(r) / np.ptp(np.array(q_), 0)) + np.mean(q_, 0)]
D[1].polygon(B_(szeroko(okno, (.05, .045))), fill=255); D[0].polygon(B_(okno), fill=255)
for a, w, sk in ((-.185, .105, .02), (-.905, .030, .09), (.60, .028, -.02)): D[0].polygon(B_([(a - w / 2 + sk * .4, .90), (a + w / 2 + sk * .4, .90), (a + w / 2 - sk, 1.45), (a - w / 2 - sk, 1.45)]), fill=0)
d1 = [(.800, P1(.8) - .03), (.850, .80), (.845, .42), (.800, .315), (-.19, .300), (-.215, .36), (-.205, P1(-.2) - .03)]; d2 = [(-.205, .36), (-.24, .300), (-.80, .305), (-.885, .40), (-.930, .56), (-1.02, .70), (-1.16, .82), (-1.245, .98), (-1.265, 1.16), (-1.235, 1.29), (-1.13, 1.385)]
for q_ in (d1, d2): szczel(q_, B_)
szczel([(1.50, .36), (1.585, .50), (1.60, .62)], B_); szczel([(1.02, .955), (1.35, .90), (1.52, .862)], B_); szczel([(-1.66, .40), (-1.72, .66), (-1.735, .77)], B_); szczel([(-1.72, 1.045), (-1.80, 1.09), (-1.66, 1.345)], B_, 7)
D[1].rounded_rectangle([*B_([(-1.40, .88)])[0], *B_([(-1.22, .74)])[0]], 40, outline=sz, width=7)      # klapka wlewu
D[1].polygon(B_([(KR + .36, .10), (KF - .36, .10), (KF - .36, .262), (KR + .36, .262)]), fill=235)
D[2].polygon(B_(gl2([(1.99, .680), (1.80, .690), (1.62, .765), (1.47, .860), (1.43, .915), (1.58, .900), (1.78, .850), (1.99, .800)], 2)), fill=255); D[2].ellipse([*B_([(.925, .800)])[0], *B_([(.995, .768)])[0]], fill=255)      # reflektor sięga daleko w błotnik, kierunkowskaz boczny
D[2].polygon(B_(gl2([(-1.99, .775), (-1.80, .800), (-1.68, .865), (-1.66, .93), (-1.74, 1.03), (-1.99, 1.03)], 2)), fill=255)
# góra: szyba, szew maski, listwy dachu, szew klapy
sw_ = lambda a: float(szer(np.array(a), np.array(float(dach(a))))) - .045; ob = [(-sw_(a), a) for a in pts(.235, 1.015)] + [(sw_(a), a) for a in pts(1.015, .235)]; D[1].polygon(T_(szeroko(ob, (.03, .035))), fill=255); D[0].polygon(T_(ob), fill=255)
for s in (-1, 1): szczel([(s * .775, 1.09), (s * .745, 1.35), (s * .690, 1.62), (s * .50, 1.845), (0, 1.915)], T_)
D[1].line(T_([(-.76, 1.055), (.76, 1.055)]), fill=170, width=34); szczel([(-.56, -1.575), (.56, -1.575)], T_)
for s in (-1, 1):
    LG = gl2([(s * .41, 2.0), (s * .425, 1.915), (s * .60, 1.800), (s * .755, 1.600), (s * .800, 1.455), (s * .92, 1.44), (s * .92, 2.0)], 2); D[2].polygon(T_(LG), fill=255); D[1].line(T_(LG), fill=sz, width=8)
D[1].polygon(T_([(-.36, 1.945), (.36, 1.945), (.36, 2.05), (-.36, 2.05)]), fill=245)
# przód: wąska szczelina ze znaczkiem, wielki sześciokątny wlot, lampy, halogeny w czarnych wnękach
D[1].polygon(P_(gl2([(-.35, .648), (.35, .648), (.37, .712), (.30, .745), (-.30, .745), (-.37, .712)], 2)), fill=245); D[1].polygon(P_([(-.30, .275), (.30, .275), (.51, .400), (.47, .490), (-.47, .490), (-.51, .400)]), fill=245); D[1].rectangle([*P_([(-1, .245)])[0], *P_([(1, .1)])[0]], fill=235)
for s in (-1, 1):
    D[2].polygon(P_(gl2([(s * .405, .665), (s * .425, .775), (s * .60, .840), (s * .86, .900), (s * .88, .72), (s * .72, .650), (s * .55, .632)], 2)), fill=255); D[1].line(P_(gl2([(s * .405, .665), (s * .425, .775), (s * .60, .840), (s * .86, .900), (s * .88, .72), (s * .72, .650), (s * .55, .632)], 2)), fill=sz, width=8)
    D[1].polygon(P_(gl2([(s * .535, .335), (s * .565, .435), (s * .74, .455), (s * .72, .350)], 2)), fill=245)
# tył: szyba z zaokrąglonymi rogami, klapa, wysokie lampy, wnęka tablicy, odblaski i czarny dół zderzaka
ts = gl2([(-.625, 1.055), (-.50, 1.372), (.50, 1.372), (.625, 1.055), (.50, 1.035), (-.50, 1.035)], 2); D[1].polygon(P_(szeroko(ts, (.045, .040)), 1), fill=255); D[0].polygon(P_(ts, 1), fill=255); szczel([(-.655, 1.06), (-.60, .92), (-.545, .76), (-.50, .725), (.50, .725), (.545, .76), (.60, .92), (.655, 1.06)], lambda q_: P_(q_, 1)); szczel([(-.29, .755), (-.29, .905), (.29, .905), (.29, .755), (-.29, .755)], lambda q_: P_(q_, 1), 7, 80)
D[1].polygon(P_([(-.95, .1), (-.95, .30), (-.60, .345), (.60, .345), (.95, .30), (.95, .1)], 1), fill=235)
for s in (-1, 1): D[2].polygon(P_(gl2([(s * .575, .800), (s * .600, .930), (s * .665, 1.035), (s * .90, 1.05), (s * .90, .765), (s * .70, .770)], 2), 1), fill=255); D[2].rounded_rectangle([min(P_([(s * .58, .43)], 1)[0][0], P_([(s * .72, .43)], 1)[0][0]), P_([(0, .435)], 1)[0][1], max(P_([(s * .58, .43)], 1)[0][0], P_([(s * .72, .43)], 1)[0][0]), P_([(0, .405)], 1)[0][1]], 8, fill=255)
at = Image.merge('RGB', ch).resize((AW * 2, HH * 2 // K), Image.LANCZOS); at.save(A / 'i20.webp', quality=88, method=6); PIV[N] = (0, 0, 0)
_r = (Path(__file__).parent / 'rider.py').read_text(); _s = _r[_r.index('# ---- AO do wierzchołków'):_r.index('# ---- podgląd')].replace("PIV = dict(body", "_x = dict(body").replace("'rider-mesh.json'", "'i20-mesh.json'").replace("'rider.json'", "'i20.json'"); exec(_s)
import zlib, base64 as b64_; json.dump([b64_.b64encode(zlib.compress(blob, 9)).decode()], open(A / 'i20-mesh.json', 'w'))
