"""Czarny minivan Chrysler Pacifica (2018) na podjeździe Pogodnej 5: osobny model z własnym atlasem masek. Użycie: python auto_pacifica.py <fonty> <web/assets> <roboczy>
Wymiary: 5,18 x 2,02 x 1,78 m, rozstaw osi 3,09 m. Przód: +Y, Z w górę. Budowa jak w auto_i20.py; maski boku i dachu są ściśnięte wzdłuż auta o DL (uniform uDl)."""
import sys
from pathlib import Path
_m = (Path(__file__).parent / 'modele.py').read_text(); exec(_m[:_m.index('ATW, ATS, ATT = 1024')].replace("for n_, A_ in AUTA.items(): auto_model(n_, A_)", ''))
from scipy.ndimage import map_coordinates
N, TOP, KF, KR, RK, DL = 'pacifica', 1.755, 1.60, -1.49, .358, 1.10
OBRYS = [(-1.95, .25), (-2.36, .31), (-2.52, .40), (-2.565, .55), (-2.555, .74), (-2.525, .92), (-2.505, 1.08), (-2.45, 1.24), (-2.31, 1.54), (-2.24, 1.655), (-1.95, 1.712), (-1.3, 1.748), (-.55, 1.755), (.10, 1.725), (.52, 1.640), (.98, 1.445), (1.36, 1.240), (1.58, 1.120), (1.72, 1.085), (2.02, 1.015), (2.30, .920), (2.48, .815), (2.565, .690), (2.585, .54), (2.56, .38), (2.46, .285), (2.15, .245), (1.0, .235)]
p = gladka(OBRYS); prof = sorted(((a, b) for a, b in p if b > .8), key=lambda k: k[0]); py, pz = np.array(prof).T; dach = lambda a: np.interp(a, py, pz)
pas = lambda y: 1.035 + .040 * np.clip((1.4 - np.asarray(y, float)) / 3.6, 0, 1.1)
def szer(y, z):
    """połowa szerokości: wysokie boki, linia przez klamki, wklęsły dół drzwi, okna pochylone do środka"""
    P0 = pas(y); w = .985 - .075 * np.clip((.55 - z) / .32, 0, 1) ** 2 - .030 * np.clip((z - .72) / .34, 0, 1) ** 2
    zk = .880 + .035 * np.clip((1.5 - y) / 3.4, 0, 1); w = w + .010 * np.exp(-((z - zk) / .022) ** 2) * np.clip((2.0 - y) / .5, 0, 1) - .011 * np.exp(-((z - zk + .08) / .05) ** 2) * np.clip((1.8 - y) / .4, 0, 1) - .018 * np.exp(-((z - .45) / .075) ** 2) * np.clip(1.25 - np.abs(y - .05) / 1.05, 0, 1)
    w = np.where(z > P0, .952 - .200 * np.clip((z - P0) / (TOP - P0), 0, 1.2) ** 1.35, np.minimum(w, .952 + .5 * np.maximum(P0 - z, 0) ** .8))
    w = w * (1 - .22 * np.clip((y - 1.55) / 1.03, 0, 1) ** 2.2) * (1 - .10 * np.clip((-1.75 - y) / .82, 0, 1) ** 2.4)
    for k in (KF, KR): w = w + .020 * np.exp(-((np.hypot(y - k, z - RK) - .432) / .050) ** 2) * (z < P0 - .06)
    return w
h = .021; lo = (-1.12, -2.66, .10); G = grid(lo, (1.12, 2.68, TOP + .08), h); x, y, z = G[..., 0], G[..., 1], G[..., 2]; S = sdf2(p, y[0], z[0]); ax = np.abs(x)
kor = .042 * (ax / .93) ** 2.6; ZZ = np.broadcast_to(np.arange(G.shape[2]) * h, z.shape) + np.where(z > .7, kor, 0); YY = np.broadcast_to(np.arange(G.shape[1])[None, :, None], z.shape); fr = (.235 * np.clip((ax - .22) / .74, 0, 1) ** 2.1 * (y > 1.4) - .085 * np.clip((ax - .40) / .58, 0, 1) ** 2.6 * (y < -1.6)) / h
S = map_coordinates(S, [np.clip(YY + fr, 0, G.shape[1] - 1), np.clip(ZZ / h, 0, G.shape[2] - 1)], order=1, mode='nearest'); f = -smin(-S, -(ax - szer(y, z)), .055)
f = f - .010 * np.exp(-((ax - .50 - .16 * np.clip((2.4 - y) / .9, 0, 1)) / .035) ** 2) * np.clip((y - 1.55) / .15, 0, 1) * np.clip((2.42 - y) / .3, 0, 1) * (z > .8)
f = np.minimum(f, smin(f, cone(np.stack([ax, y, z], -1), (0, -2.330, 1.660), (.66, -2.290, 1.632), .034, .028), .07))
_f0 = f.copy()
def lico(X, Z, tyl=False):
    """położenie blachy przodu albo tyłu w punkcie (x, z)"""
    J = np.arange(G.shape[1])
    for _ in range(40):
        c = map_coordinates(_f0, [np.full(len(J), (X - lo[0]) / h), J, np.full(len(J), (Z - lo[2]) / h)], order=1); r = np.where(c < 0)[0]
        if len(r) > 60: break
        X *= .985
    j = r[0] if tyl else r[-1]; a, b = c[j], c[j - 1 if tyl else j + 1]; return lo[1] + (j + (-1 if tyl else 1) * a / (a - b)) * h
glab = lambda d: 2.585 - .235 * np.clip((ax - .22) / .74, 0, 1) ** 2.1 - d
f = np.maximum(f, -np.maximum.reduce([ax - (.70 - .55 * np.clip(.60 - z, 0, 1)), .385 - z, z - .610, glab(.085) - y]))      # szeroki dolny wlot
f = np.maximum(f, -np.maximum.reduce([ax - .30, .880 - z, z - 1.010, y + 2.500]))      # wnęka tablicy w klapie
for k in (KF, KR): f = np.maximum(f, -np.maximum(np.hypot(y - k, z - RK) - .398, .70 - ax))
def kol(v):
    c = np.ones((len(v), 3)); g_ = v[:, 2] < .275
    for k in (KF, KR): g_ |= (np.hypot(v[:, 1] - k, v[:, 2] - RK) < .415) & (np.abs(v[:, 0]) < .925)
    c[g_] = .012; return c
mesh_sdf(N, 'paint', f.astype(np.float32), lo, h, kol, .11)
CZ, SR, CH = (.018, .018, .02), (.86, .87, .90), (.74, .75, .77)
for k in (KF, KR):      # koła 18 cali: pięć podwójnych ramion
    for s in (-1, 1):
        torus(N, 'rubber', CZ, (s * .855, k, RK), .300, .058, M=30, m=8); cyl(N, 'rubber', CZ, (s * .775, k, RK), (s * .925, k, RK), .330, .02, 32); cyl(N, 'rubber', (.012, .012, .013), (s * .915, k, RK), (s * .9255, k, RK), .245, 0, 28); torus(N, 'chrome', SR, (s * .925, k, RK), .245, .012, M=30, m=5); cyl(N, 'chrome', (.16, .165, .17), (s * .915, k, RK), (s * .928, k, RK), .165, .004, 30); cyl(N, 'chrome', SR, (s * .900, k, RK), (s * .942, k, RK), .056, .010, 20); cyl(N, 'chrome', (.10, .10, .11), (s * .940, k, RK), (s * .925, k, RK), .034, .002, 16)
        for j in range(5):
            for d in (-.17, .17): a = j * 2 * math.pi / 5 + math.pi / 2 + d; cube(N, 'chrome', SR, (s * .934, k + .148 * math.cos(a), RK + .148 * math.sin(a)), (.020, .196, .030), .006, (a - d * .62, 0, 0))
            a = j * 2 * math.pi / 5 + .3; cyl(N, 'chrome', (.3, .3, .32), (s * .938, k + .040 * math.cos(a), RK + .040 * math.sin(a)), (s * .946, k + .040 * math.cos(a), RK + .040 * math.sin(a)), .006, 0, 8)
bok = lambda yy, zz: float(szer(np.array(float(yy)), np.array(float(zz)))); GORA = lambda a: min(float(dach(a)) - .100, 1.585)
for s in (-1, 1):
    Y0 = 1.10; g_ = grid((s * 1.07 - .19, Y0 - .15, 1.02), (s * 1.07 + .19, Y0 + .17, 1.29), .014); mesh_sdf(N, 'paint', smin(cone(g_, (s * 1.02, Y0, 1.145), (s * 1.13, Y0 - .012, 1.152), .076, .064, (1, .78, 1)), cone(g_, (s * 1.0, Y0 + .03, 1.13), (s * 1.09, Y0 + .02, 1.13), .045, .035), .03), (s * 1.07 - .19, Y0 - .15, 1.02), .014, (1, 1, 1), .35)
    cube(N, 'leather', CZ, (s * .975, Y0 + .02, 1.080), (.12, .08, .04), .013, (0, s * .3, 0)); cube(N, 'chrome', (.30, .33, .36), (s * 1.075, Y0 - .070, 1.148), (.145, .006, .100), .003, (0, 0, s * .10))
    for yy in (.20, -.02): cube(N, 'chrome', CH, (s * (bok(yy, .935) + .020), yy, .940), (.022, .185, .026), .010); cube(N, 'leather', (.01, .01, .01), (s * (bok(yy, .925) - .004), yy, .918), (.016, .11, .032), .008)
    rl = [(s * .700, a, float(dach(a)) + .006) for a in np.linspace(.0, -2.05, 9)]; path(N, 'leather', CZ, rl, .014, 6)      # relingi
    # chrom biegnie nad szybami, opada za ostatnią i zawija się pod nią
    L_ = [(a, GORA(a) + .016) for a in np.linspace(.62, -1.92, 14)] + [(-2.08, 1.555), (-2.19, 1.44), (-2.25, 1.27), (-2.20, 1.155), (-2.05, 1.112), (-1.75, 1.100)]; path(N, 'chrome', CH, [(s * (bok(a, b) + .002), a, b) for a, b in L_], .0095, 5)
    path(N, 'chrome', CH, [(s * (bok(a, .345) + .004), a, .345) for a in np.linspace(1.12, -1.02, 10)], .008, 4)
    path(N, 'leather', CZ, [(s * (bok(a, 1.008) + .001), a, 1.008) for a in np.linspace(-1.16, -2.28, 7)], .009, 4)      # szyna drzwi przesuwnych
XS = lambda a, n=13: np.linspace(-a, a, n)
# przód: wąski grill między reflektorami w chromowanych skrzydłach, niżej szeroka siatka
for zz, a_, r_ in ((.838, .80, .011), (.742, .74, .010)): path(N, 'chrome', CH, [(a, lico(a, zz + .030 * abs(a / a_) ** 2) + .001, zz + .030 * abs(a / a_) ** 2) for a in XS(a_, 21)], r_, 5)
for zz in (.768, .792, .815): path(N, 'chrome', (.35, .36, .38), [(a, lico(a, zz) - .001, zz) for a in XS(.42)], .0055, 4)
path(N, 'chrome', CH, [(.115 * math.cos(t), lico(0, .795) + .012, .795 + .028 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 17)], .006, 5); cube(N, 'lakb', (.02, .05, .16), (0, lico(0, .795) + .006, .795), (.10, .012, .030), .006)
for s in (-1, 1): path(N, 'chrome', CH, [(s * a, lico(a, .795 + b) + .008, .795 + b) for a, b in ((.115, .010), (.17, .013), (.225, .004), (.17, -.003), (.115, -.010))], .0045, 5)      # skrzydełka znaku
for zz in np.arange(.405, .60, .032): path(N, 'leather', (.03, .03, .032), [(a, lico(a, zz) - .040, zz) for a in XS(.62 - .5 * (.60 - zz))], .0065, 4)
for a in np.arange(-.56, .57, .07): path(N, 'leather', (.03, .03, .032), [(a, lico(a, zz) - .042, zz) for zz in (.40, .50, .595)], .005, 4)
path(N, 'chrome', CH, [(a, lico(a, .625) + .001, .625) for a in XS(.72)], .008, 5)
for s in (-1, 1):
    for a, b in ((.565, .800), (.690, .815)):
        yy, e_ = lico(a, b), .5 * (lico(a - .03, b) - lico(a + .03, b)) / .03; P_0 = lambda d: (s * (a + e_ * d), yy + d, b); cyl(N, 'chrome', (.50, .52, .55), P_0(-.03), P_0(.0025), .036, .002, 20); cyl(N, 'lakb', (.02, .022, .028), P_0(-.02), P_0(.005), .030, .003, 20); cyl(N, 'chrome', (.45, .52, .62), P_0(-.01), P_0(.0065), .015, .003, 14)
    path(N, 'chrome', CH, [(s * a, lico(a, b) + .002, b) for a, b in ((.80, .56), (.74, .50), (.76, .44), (.83, .47), (.80, .56))], .006, 4)      # światła przeciwmgłowe
_ft = bpy.data.fonts.load(str(next(FONTS.glob('SairaCondensed-Bold*'))))
def litery(t, w, h_, M4, kl=(.012, .012, .012)):      # wytłoczone litery o zadanej szerokości i wysokości
    cu = bpy.data.curves.new('n', 'FONT'); cu.body = t; cu.font = _ft; cu.resolution_u = 4; cu.extrude = .0012; o = bpy.data.objects.new('n', cu); sc.collection.objects.link(o); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); v = np.array([q.co[:] for q in me.vertices]); a, b = v.min(0), v.max(0)
    me.transform(M4 @ Matrix.Diagonal((w / (b[0] - a[0]), h_ / (b[1] - a[1]), 1, 1)) @ Matrix.Translation((-(a[0] + b[0]) / 2, -(a[1] + b[1]) / 2, 0))); obj(N, 'lakb', me, kl)
def tablica(yy, zz, w, kier):      # neutralna tablica, nie z żadnego zdjęcia
    cube(N, 'leather', (.92, .92, .89), (0, yy, zz), (w, .010, .112), .003); lw = kier * -1; cube(N, 'lakb', (.02, .06, .30), (-lw * (w / 2 - .022), yy + kier * .002, zz), (.040, .010, .106), 0)
    R4 = Matrix(((lw, 0, 0, 0), (0, 0, kier, 0), (0, 1, 0, 0), (0, 0, 0, 1))); poz = lambda x: Matrix.Translation((lw * x, yy + kier * .0056, zz)) @ R4
    litery('WN', .082, .074, poz(-.166)); litery('WARSZAFKA', .350, .072, poz(.072)); litery('PL', .022, .020, Matrix.Translation((0, kier * .002, -.034)) @ poz(-(w / 2 - .022)), (.75, .75, .72))
tablica(lico(0, .505) + .004, .505, .52, 1); tablica(-2.500 - .008, .945, .52, -1)
Rt = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1))); litery('PACIFICA', .30, .032, Matrix.Translation((-.50, lico(.50, .800, True) - .005, .800)) @ Matrix.Rotation(-math.atan((lico(.65, .800, True) - lico(.35, .800, True)) / .30), 4, 'Z') @ Rt, CH)
path(N, 'chrome', CH, [(a, lico(a, 1.040, True) - .002, 1.040) for a in XS(.62)], .012, 5); wsp = lambda a, d: float(dach(a)) + d
for s, l in ((-.55, .74), (.62, -.60)): path(N, 'rubber', CZ_, [(s, 1.47, wsp(1.47, .016)), (s + l * .45, 1.36, wsp(1.36, .012)), (s + l, 1.30, wsp(1.30, -.010))], .009)
path(N, 'rubber', CZ_, [(0, -2.485, 1.185), (.12, -2.462, 1.235), (.40, -2.425, 1.270)], .008); cyl(N, 'rubber', CZ_, (0, -2.52, 1.175), (0, -2.45, 1.19), .026, .004, 12)
path(N, 'chrome', CH, [(a, lico(a, .400, True) - .001, .400) for a in XS(.72, 9)], .007, 4)
# --- maski: R szkło, G czerń i szczeliny, B lampy ---
AW, AS, AT, K = 1024, 400, 440, 4; im = Image.new('RGB', (AW * K, (AS * 2 + AT) * K)); ch = list(im.split()); D = [ImageDraw.Draw(c) for c in ch]; M = AW * K / 4.8; HH = (AS * 2 + AT) * K; sz = 95
B_ = lambda q_: [((a / DL + 2.4) * M, AS * K - b * M) for a, b in q_]; T_ = lambda q_: [((a / DL + 2.4) * M, (AS + AT / 2) * K + b * M) for b, a in q_]; P_ = lambda q_, r=0: [((a + 1.15) * M + r * AW * K / 2, HH - b * M) for a, b in q_]; pts = lambda a, b, n=16: [float(v) for v in np.linspace(a, b, n)]
def gl2(q_, n=3): return [tuple(v) for v in gladka(q_, n)]
def szczel(q_, F_, g=9, w=sz): D[1].line(F_(q_), fill=w, width=g, joint='curve')
P1 = lambda a: float(pas(a)) + .030
okno = [(a, P1(a)) for a in pts(-2.02, 1.36)] + [(a, GORA(a)) for a in pts(1.30, -1.90, 60) if GORA(a) > P1(a) + .012] + [(-2.06, 1.53), (-2.17, 1.42), (-2.225, 1.27), (-2.18, 1.165)]
szeroko = lambda q_, r: [tuple(v) for v in (np.array(q_) - np.mean(q_, 0)) * (1 + np.array(r) / np.ptp(np.array(q_), 0)) + np.mean(q_, 0)]
D[1].polygon(B_(szeroko(okno, (.05, .045))), fill=255); D[0].polygon(B_(okno), fill=255)
for a, w, sk in ((.02, .115, .02), (-1.13, .10, .02), (1.00, .035, -.03)): D[0].polygon(B_([(a - w / 2 + sk * .4, 1.0), (a + w / 2 + sk * .4, 1.0), (a + w / 2 - sk, 1.66), (a - w / 2 - sk, 1.66)]), fill=0)
for q_ in ([(1.20, P1(1.2) - .03), (1.235, .85), (1.20, .42), (1.14, .355), (.04, .350), (.02, .42), (.02, P1(0) - .03)], [(.02, .42), (0, .350), (-.93, .355), (-1.02, .46), (-1.06, .68), (-1.15, .82), (-1.17, P1(-1.1) - .03)]): szczel(q_, B_)
szczel([(1.22, 1.055), (1.62, 1.045), (2.15, .930)], B_); szczel([(2.06, .40), (2.12, .56), (2.14, .73)], B_); szczel([(-1.93, .42), (-2.08, .62), (-2.12, .86), (-2.30, .90)], B_); D[1].rounded_rectangle([*B_([(-1.80, .985)])[0], *B_([(-1.58, .845)])[0]], 40, outline=sz, width=7)
ciem = [(-2.4, 1.0), (.02, 1.0), (.02, 1.70), (-2.4, 1.70)]; m_ = Image.new('L', ch[0].size, 0); ImageDraw.Draw(m_).polygon(B_(okno), fill=255); c_ = Image.new('L', ch[0].size, 0); ImageDraw.Draw(c_).polygon(B_(ciem), fill=255); m_ = Image.composite(m_, c_, c_); m_ = Image.composite(ch[0], Image.new('L', ch[0].size, 0), m_).point(lambda v: 255 if v > 128 else 0); ch[0].paste(123, mask=m_); ch[1].paste(0, mask=m_)      # przyciemniane szyby z tyłu
LB = [(2.62, .725), (2.36, .755), (2.13, .835), (2.02, .905), (2.12, .925), (2.40, .885), (2.62, .850)]; D[1].polygon(B_(LB), fill=255); D[2].polygon(B_(LB), fill=255); D[1].polygon(B_(LB), fill=0)
D[2].polygon(B_(gl2([(-2.62, .930), (-2.34, .945), (-2.20, .990), (-2.24, 1.060), (-2.36, 1.110), (-2.62, 1.120)], 2)), fill=255)
sw_ = lambda a: float(szer(np.array(a), np.array(float(dach(a))))) - .055; ob = [(-sw_(a), a) for a in pts(.40, 1.45)] + [(sw_(a), a) for a in pts(1.45, .40)]; D[1].polygon(T_(szeroko(ob, (.03, .035))), fill=255); D[0].polygon(T_(ob), fill=255)
for s in (-1, 1): szczel([(s * .890, 1.55), (s * .850, 1.95), (s * .74, 2.22), (s * .50, 2.38), (0, 2.43)], T_)
D[1].line(T_([(-.86, 1.53), (.86, 1.53)]), fill=170, width=44)
ps = lambda q_: [(s * a, b) for a, b in q_]
D[1].polygon(P_([(-.47, .748), (.47, .748), (.49, .835), (-.49, .835)]), fill=250); D[1].polygon(P_([(-.55, .378), (.55, .378), (.70, .612), (-.70, .612)]), fill=245); D[1].rectangle([*P_([(-1, .300)])[0], *P_([(1, .1)])[0]], fill=235)
for s in (-1, 1):
    LF = ps([(.475, .752), (.490, .840), (.72, .862), (.99, .905), (.99, .840), (.90, .790), (.72, .758)]); D[1].polygon(P_(szeroko(LF, (.012, .012))), fill=255); D[2].polygon(P_(LF), fill=255); D[1].polygon(P_(LF), fill=0); D[1].polygon(P_(ps([(.735, .435), (.840, .455), (.815, .580), (.725, .505)])), fill=245)
ts = gl2([(-.80, 1.150), (-.70, 1.590), (.70, 1.590), (.80, 1.150), (.66, 1.110), (-.66, 1.110)], 2); D[1].polygon(P_(szeroko(ts, (.045, .040)), 1), fill=255); D[0].polygon(P_(ts, 1), fill=123); D[1].polygon(P_(ts, 1), fill=0); r1 = lambda q_: P_(q_, 1); szczel([(-.86, 1.16), (-.80, .92), (-.78, .66), (-.70, .60), (.70, .60), (.78, .66), (.80, .92), (.86, 1.16)], r1); szczel([(-.30, .875), (-.30, 1.015), (.30, 1.015), (.30, .875), (-.30, .875)], r1, 7, 80)
D[1].polygon(P_([(-1.05, .1), (-1.05, .36), (-.62, .39), (.62, .39), (1.05, .36), (1.05, .1)], 1), fill=235)
for s in (-1, 1):
    D[2].polygon(P_(ps([(.560, .985), (.600, 1.050), (.80, 1.105), (1.00, 1.115), (1.00, .930), (.86, .925), (.80, .980)]), 1), fill=255); D[1].line(P_(ps([(.60, 1.018), (1.00, 1.025)]), 1), fill=150, width=7); q0, q1 = P_(ps([(.70, .500)]), 1)[0], P_(ps([(.90, .475)]), 1)[0]; D[2].rounded_rectangle([min(q0[0], q1[0]), q0[1], max(q0[0], q1[0]), q1[1]], 8, fill=255)
at = Image.merge('RGB', ch).resize((AW * 3 // 2, HH * 3 // 2 // K), Image.LANCZOS); at.save(A / f'{N}.webp', quality=86, method=6); PIV[N] = (0, 0, 0)
_r = (Path(__file__).parent / 'rider.py').read_text(); _s = _r[_r.index('# ---- AO do wierzchołków'):_r.index('# ---- podgląd')].replace("PIV = dict(body", "_x = dict(body").replace("'rider-mesh.json'", "'pacifica-mesh.json'").replace("'rider.json'", "'pacifica.json'"); exec(_s)
import zlib, base64 as b64_; json.dump([b64_.b64encode(zlib.compress(blob, 9)).decode()], open(A / f'{N}-mesh.json', 'w'))
