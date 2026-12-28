"""Duchy z Narwi: mgiełka, flisak, topielica i Retman (sam kształt; przezroczystość i ruch szat liczy shader w web/duch.js), żerdź, widmowa tratwa z szałasem,
lampion na pieńku. Sum widmo i wianek pochodzą z modeli Spływu. Użycie: python duchy.py <fonty> <web/assets> <roboczy> [--preview]
Przód to +Y, zero leży na ziemi. Kolor postaci to rysunek jasności, a czysta biel oznacza świecące oczy."""
from pathlib import Path
_y = (Path(__file__).parent / 'splyw.py').read_text(); exec(_y[_y.index('import base64'):_y.index('# ================= ponton')]); random.seed(5)
def gladz(P, n=6):
    O_ = [];
    for i in range(len(P) - 1):
        a, b, c, d = [np.array(P[min(max(j, 0), len(P) - 1)], float) for j in (i - 1, i, i + 1, i + 2)]
        for k in range(n): t = k / n; O_.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return O_ + [np.array(P[-1], float)]
A_ = lambda P: np.arctan2(P[..., 0], P[..., 1])
def szata(P, prof, fal, n, faza=0., sy=.80, y0=0.):
    """suknia albo płaszcz: promień zależy od wysokości, fałdy rosną ku dołowi, dolny brzeg jest postrzępiony"""
    z = P[..., 2]; r = np.interp(z, [a for a, _ in prof], [b for _, b in prof]); th = A_(P - np.array((0, y0, 0), np.float32)); k = np.clip((prof[-1][0] - z) / prof[-1][0], 0, 1)
    f = 1 + fal * k * (np.sin(th * n + faza + 1.3 * np.sin(z * 3.1)) + .5 * np.sin(th * (2 * n - 1) + 2 + z * 4)); d = np.hypot(P[..., 0], (P[..., 1] - y0) / sy) - r * f; dol = .10 + .11 * np.sin(th * 5 + 1) + .08 * np.sin(th * 11 + 2); return np.maximum(np.maximum(d * .8, dol - z), z - prof[-1][0])
def twarz(P, f, z, sk=1., stara=0.):
    """rysy: oczodoły, łuk brwi, nos, policzki, broda i usta"""
    s = sk; X = np.abs(P[..., 0]); Q = np.stack([X, P[..., 1], P[..., 2]], -1)
    f = smin(f, cone(P, (0, .112 * s, z + .020 * s), (0, .148 * s, z - .035 * s), .014 * s, .021 * s), .020 * s)      # nos
    f = smin(f, cone(Q, (.012 * s, .118 * s, z + .040 * s), (.066 * s, .094 * s, z + (.040 - .012 * stara) * s), .013 * s, .010 * s), .018 * s)      # brwi
    f = smin(f, le(Q, (.056 * s, .088 * s, z - .040 * s), (.026 * s, .024 * s, .020 * s)), .03 * s)      # kości policzkowe
    f = -smin(-f, le(Q, (.041 * s, .128 * s, z + .008 * s), (.030 * s, .034 * s, .024 * s)), .010 * s); return f
def czlowiek(n, prof, fal, nf, h, col, glowa=1., nakr=None, stara=0., szyja=.055, w=2):
    """tors w szacie, głowa z twarzą i dodatki; h to wysokość środka głowy"""
    nowy(n, w); s = glowa
    def f(P):
        a = szata(P, prof, fal, nf); a = smin(a, le(P, (0, 0, h - .30), (prof[-2][1] * 1.02, .125, .14)), .09); a = smin(a, cone(P, (0, .0, h - .22), (0, .015, h - .08), szyja * s, szyja * .9 * s), .05)
        g = smin(le(P, (0, 0, h + .02 * s), (.098 * s, .118 * s, .118 * s)), le(P, (0, .030 * s, h - .070 * s), (.066 * s, .078 * s, .070 * s)), .05 * s); g = twarz(P, g, h, s, stara); a = smin(a, g, .022)
        return nakr(P, a) if nakr else a
    sdf('cloth', f, (-.62, -.60, -.02), (.62, .62, h + .52), .0175, col, .5)
    for q in (-1, 1): bm(N_, 'cloth', (1, 1, 1), lambda: O.primitive_uv_sphere_add(segments=12, ring_count=8, radius=.0125 * s, location=(q * .041 * s, .103 * s, h + .008 * s)))
def ciemno(h, s, baz, usta=(.024, .018)):
    """jasność skóry i szat; oczodoły i usta ciemne"""
    def k(v):
        c = np.tile(baz(v), (1, 1)) if not callable(baz) else baz(v); X = np.abs(v[:, 0]); o = np.exp(-(((X - .041 * s) / (.026 * s)) ** 2 + ((v[:, 2] - h - .008 * s) / (.021 * s)) ** 2) * 1.1) * (v[:, 1] > .03); u = np.exp(-((X / (usta[0] * s)) ** 2 + ((v[:, 2] - h + .072 * s) / (usta[1] * s)) ** 2)) * (v[:, 1] > .03); return np.clip(c * (1 - .93 * np.maximum(o, u * .92))[:, None], .012, .93)
    return k
def rekaw(n, L, r0, r1, dlon=1., w=.8):
    """ręka z szerokim rękawem, zero w barku, zwisa w dół i lekko do przodu; dłoń z palcami"""
    nowy(n, w)
    def f(P):
        z = P[..., 2]; k = np.clip(-z / L, 0, 1); y = -.05 * k + .02; th = np.arctan2(P[..., 0], P[..., 1] - y); r = r0 + (r1 - r0) * k ** 1.6; a = np.maximum(np.maximum((np.hypot(P[..., 0], P[..., 1] - y) - r * (1 + .11 * k * np.sin(th * 6 + z * 9))) * .8, -z - L * (1 + .05 * np.sin(th * 5))), z - .02); a = smin(a, le(P, (0, 0, 0), (r0 * 1.12, r0 * 1.12, r0 * 1.12)), .04)
        d = le(P, (0, .02, -L - .075), (.030 * dlon, .017 * dlon, .046 * dlon)); a = np.minimum(a, cone(P, (0, .0, -L + .05), (0, .016, -L - .05), .026, .022))
        for q in range(4): x = (q - 1.5) * .0145 * dlon; d = smin(d, cone(P, (x, .022, -L - .105 * dlon), (x * 1.35, .05 + .006 * abs(q - 1.5), -L - .172 * dlon + .010 * abs(q - 1.3)), .0085 * dlon, .0062 * dlon), .006)
        d = smin(d, cone(P, (.024 * dlon, .02, -L - .06), (.050 * dlon, .046, -L - .105 * dlon), .009 * dlon, .007 * dlon), .008); return smin(a, d, .012)
    sdf('cloth', f, (-.24, -.24, -L - .24), (.24, .24, .12), .0125, lambda v: np.where((v[:, 2] < -L * .985)[:, None], (.72, .72, .72), (.50, .50, .50)) * (.86 + .24 * szum(v, 30, 3))[:, None], .5)
# ================= mgiełka: mały duszek o wielkich oczach, z zawiniętym czubkiem =================
nowy('mgielka', 1.6)
def _m(P):
    z = P[..., 2]; a = szata(P, [(0, .10), (.20, .185), (.45, .215), (.70, .205), (.84, .19), (.90, .17)], .17, 6, .5, .88); a = smin(a, le(P, (0, 0, .86), (.205, .195, .200)), .09); a = smin(a, cone(P, (0, -.04, 1.02), (.02, -.13, 1.16), .072, .036), .06); a = smin(a, cone(P, (.02, -.13, 1.16), (.05, -.23, 1.15), .036, .012), .03)
    Q = np.stack([np.abs(P[..., 0]), P[..., 1], z], -1); a = -smin(-a, le(Q, (.074, .205, .90), (.050, .058, .066)), .012); a = smin(a, le(Q, (.118, .140, .815), (.036, .030, .026)), .03); return -smin(-a, le(P, (0, .205, .775), (.036, .050, .044)), .010)
def _mk(v): X = np.abs(v[:, 0]); o = np.exp(-(((X - .074) / .050) ** 2 + ((v[:, 2] - .90) / .064) ** 2) ** 2 * .9) * (v[:, 1] > .08); u = np.exp(-((X / .036) ** 2 + ((v[:, 2] - .775) / .044) ** 2) ** 2) * (v[:, 1] > .08); return np.clip(.60 * (.9 + .2 * szum(v, 14, 2)) * (1 - .95 * np.maximum(o, u)), .012, .93)[:, None] * np.ones((1, 3))
sdf('cloth', _m, (-.34, -.42, -.02), (.34, .32, 1.26), .0145, _mk, .5)
for q in (-1, 1): bm(N_, 'cloth', (1, 1, 1), lambda: O.primitive_uv_sphere_add(segments=14, ring_count=10, radius=.021, location=(q * .070, .158, .905)))
nowy('mgR', .8); sdf('cloth', lambda P: smin(cone(P, (0, 0, 0), (0, .05, -.17), .055, .040), le(P, (0, .062, -.20), (.046, .040, .044)), .04), (-.12, -.1, -.30), (.12, .16, .1), .0125, lambda v: np.full((len(v), 3), .60), .5)
# ================= flisak: kapelusz z szerokim rondem, broda, sukmana z pasem =================
jed1 = lambda c: (lambda v: np.clip(c * (.80 + .42 * szum(v * [1, 1, .5], 30, 3)), .02, .93)[:, None] * np.ones((1, 3)))
def pasma(pts_, r, c, n=6):
    """kosmyki: każdy to zwężająca się rurka przez kilka punktów, wygładzona"""
    for k, pts in enumerate(pts_): Q = gladz(pts, 3); m = len(Q); rura(tuple([min(.86, c * (.70 + .60 * ((k * 37 % 11) / 10)))] * 3), [tuple(q) for q in Q], [r * (1 - .80 * (a / (m - 1)) ** 1.8) for a in range(m)], 'cloth', seg=n)
def broda(h, s, dl, sz):
    """gęsta broda z pasm i wąsy; zaczyna się na żuchwie, zwęża ku dołowi"""
    sdf('cloth', lambda P: le(P, (0, .072 * s, h - .070 * s - dl * .36), (sz * .92, .052 * s, dl * .52)), (-.2, -.05, h - dl - .2), (.2, .25, h), .012, jed1(.50), .5); L = []
    for w in range(3):
        for k in range(15):
            u = (k - 7) / 7 + .04 * w; x = .074 * s * u; y = .062 * s + .058 * s * math.sqrt(max(0, 1 - .80 * u * u)) + .006 * w; z = h - (.064 - .050 * abs(u) ** 1.6) * s; l = dl * (1 - .50 * abs(u) ** 1.5) * (.82 + .09 * w + .12 * ((k * 5 + w * 3) % 7) / 7)
            L.append([(x, y, z), (x * .5 + sz * u * .55, y + .030, z - l * .30), (sz * u * .74, y + .026 + .008 * math.sin(k * 2.1), z - l * .65), (sz * u * .30 + .012 * math.sin(k * 3.3 + w), y + .012, z - l)])
    pasma(L, .0155 * s, .74); pasma([[(q * .006 * s, .134 * s, h - (.050 + .006 * w) * s), (q * .040 * s, .134 * s, h - (.062 + .010 * w) * s), (q * .078 * s, .112 * s, h - (.090 + .016 * w) * s), (q * .100 * s, .094 * s, h - (.082 + .030 * w) * s)] for q in (-1, 1) for w in range(3)], .0125 * s, .86)
    pasma([[(q * .100 * s, (.02 - .03 * k) * s, h + .06 * s), (q * .116 * s, (.01 - .035 * k) * s, h - .03 * s), (q * .118 * s, (-.005 - .035 * k) * s, h - .14 * s)] for q in (-1, 1) for k in range(4)], .018 * s, .66)      # włosy spod kapelusza
def kapelusz(z0, R_, wys, r, pior=0):
    def rondo(P): x, y, z = P[..., 0], P[..., 1], P[..., 2]; ro = z0 + .050 * (x / R_) ** 2 - .035 * (y / R_) + .010 * np.sin(np.arctan2(x, y) * 3); return smin(np.maximum(np.abs(z - ro) - .012, np.hypot(x, y) - R_ * (1 + .025 * np.sin(np.arctan2(x, y) * 4 + 1))) * .8, np.maximum(np.hypot(x, y * .94) - (r - .16 * r * np.clip((z - z0) / wys, 0, 1)), np.maximum(z - z0 - wys + .05 * np.exp(-(x / .035) ** 2), z0 - z)) * .9, .022)
    sdf('cloth', rondo, (-R_ - .06, -R_ - .06, z0 - .09), (R_ + .06, R_ + .06, z0 + wys + .05), .013, jed1(.24), .5); rura((.78, .78, .78), [((r * .985) * math.sin(a), (r * .985) / .94 * math.cos(a), z0 + .030) for a in np.linspace(0, 2 * math.pi, 30, endpoint=False)], .013, 'cloth', zamk=True, seg=8)
    for k in range(pior):      # pióra zatknięte za taśmę
        a = 1.15 + k * .22; B = np.array((r * math.sin(a), r * math.cos(a) * .9, z0 + .02)); D_ = np.array((.16 + .05 * k, -.16 - .05 * k, .30 - .03 * k)); pt = [B + D_ * t + np.array((0, -.10 * t * t, -.05 * t * t)) for t in np.linspace(0, 1, 9)]; sz = [.004, .020, .034, .040, .041, .037, .029, .017, .003]; e = np.array((.35, .55, .75)); V = [tuple(p + e * w * q) for p, w in zip(pt, sz) for q in (-1, 0, 1)]
        lis(lambda v, k=k: (np.where(np.sin(np.linalg.norm(v - B, axis=1) * 95) > .2, .90, .42) * (.9 - .15 * k))[:, None] * np.ones((1, 3)), V, [f_ for m in range(8) for q in (0, 1) for f_ in ((m * 3 + q, m * 3 + q + 1, m * 3 + q + 4, m * 3 + q + 3), (m * 3 + q + 3, m * 3 + q + 4, m * 3 + q + 1, m * 3 + q))]); rura((.92, .92, .92), [tuple(p) for p in pt], .0032, 'cloth', seg=5)
def sukmana(h):
    def k(v): c = .44 * (.84 + .34 * szum(v * [1, 1, .4], 26, 3)); c[v[:, 2] > h - .17] = .74; return c[:, None] * np.ones((1, 3))
    return k
def dodatki(prof, pas, gz, guz):
    """kołnierz, pas z węzłem i guziki jako osobne części, żeby brzegi były czyste"""
    ob = lambda z, d: [((np.interp(z, [a for a, _ in prof], [b for _, b in prof]) + d) * math.sin(a), (np.interp(z, [a_ for a_, _ in prof], [b for _, b in prof]) + d) * .80 * math.cos(a), z) for a in np.linspace(0, 2 * math.pi, 36, endpoint=False)]
    for dz, c in ((-.018, .22), (.012, .22)): rura((c, c, c), [(x, y, z + dz) for x, y, z in ob(pas, .012)], .020, 'cloth', zamk=True, seg=8)
    rura((.30, .30, .30), [(x * 1.02, y * 1.05 + .01, gz + .030 * (y < 0)) for x, y, z in ob(gz, .0)], .030, 'cloth', zamk=True, seg=10); yp = .80 * (np.interp(pas, [a for a, _ in prof], [b for _, b in prof]) + .03)
    pasma([[(.03, yp, pas), (.05 + .02 * q, yp + .035, pas - .12), (.055 + .03 * q, yp + .055, pas - .30 - .05 * q)] for q in (0, 1)], .022, .24)
    for q in range(guz): z = pas + .10 + q * .080; bm(N_, 'cloth', (.88, .88, .88), lambda: O.primitive_uv_sphere_add(segments=10, ring_count=6, radius=.016, location=(.045, .80 * np.interp(z, [a for a, _ in prof], [b for _, b in prof]) * .985, z)))
FLP = [(0, .33), (.35, .29), (.80, .235), (.98, .205), (1.20, .215), (1.36, .20), (1.44, .10)]; czlowiek('flisak', FLP, .13, 6, 1.60, ciemno(1.60, 1.12, sukmana(1.60), (.001, .001)), 1.12, None, 1)
broda(1.60, 1.12, .25, .085); kapelusz(1.680, .285, .125, .128); dodatki(FLP, .97, 1.43, 4)
rekaw('flR', .50, .072, .115)
nowy('zerdz', .8); rura(lambda v: np.clip(.5 + .3 * szum(v * [1, 1, .2], 22, 4), .1, .9)[:, None] * np.ones((1, 3)), [(.006 * math.sin(k * 1.7), .006 * math.cos(k * 2.3), -1.25 + k * .29) for k in range(12)], [.021] * 12, 'cloth', seg=10); rura((.75, .75, .75), [(0, 0, 1.92), (0, .0, 2.04), (0, .05, 2.12), (0, .11, 2.10), (0, .125, 2.03)], [.024, .020, .016, .012, .004], 'cloth', seg=10); rura((.75, .75, .75), [(0, 0, 1.98), (0, -.005, 2.10), (0, -.01, 2.22)], [.020, .016, .003], 'cloth', seg=10)
# ================= topielica: długie włosy, wianek z grążeli, suknia do ziemi =================
def _pk(v): c = .60 * (.86 + .28 * szum(v * [1, 1, .35], 22, 3)); c[v[:, 2] > 1.50 - .235] = .82; return c[:, None] * np.ones((1, 3))
PAP = [(0, .40), (.30, .31), (.70, .205), (.93, .140), (1.02, .135), (1.17, .165), (1.27, .155), (1.34, .08)]; czlowiek('panna', PAP, .16, 7, 1.50, ciemno(1.50, 1.0, _pk, (.020, .010)), 1.0, None, 0, .042)
sdf('cloth', lambda P: np.maximum(le(P, (0, -.012, 1.532), (.112, .130, .116)), -(P[..., 2] - 1.500 - P[..., 1] * .62)), (-.15, -.17, 1.38), (.15, .15, 1.68), .011, jed1(.26), .6); W_ = []
for w in range(2):
    for k in range(38):
        q = -1 if k % 2 else 1; f = math.radians(62 + 118 * (k // 2) / 18.5 + 3 * w); S_, C_ = q * math.sin(f), math.cos(f); r_ = 1 + .05 * w; l = .62 + .30 * ((k * 7 + w * 5) % 9) / 9 + .12 * (C_ < -.3); fal = .020 * math.sin(k * 2.3 + w)
        W_.append([(q * .012, .075 * C_ - .01, 1.642), (.088 * S_, .108 * C_ - .006, 1.606), (.119 * S_ * r_, .130 * C_ * r_ - .008, 1.505), (.128 * S_ * r_ + fal * .4, .140 * C_ - .012, 1.385), (.165 * S_ * r_ + fal, .165 * C_ + (.055 if C_ > .1 else -.03), 1.25), (.175 * S_ - fal, .185 * C_ + (.060 if C_ > .1 else -.05), 1.25 - l * .5), (.150 * S_ + fal * 2, .20 * C_ + (.05 if C_ > .1 else -.07), 1.25 - l)])
pasma(W_, .0165, .34)
rura((.30, .30, .30), [(.124 * math.sin(a), .136 * math.cos(a) - .010, 1.598 - .13 * math.cos(a) * .3) for a in np.linspace(0, 2 * math.pi, 30, endpoint=False)], [.015 + .004 * math.sin(k * 2.1) for k in range(30)], 'cloth', zamk=True, seg=8)
for k in range(11):      # białe grążele w wianku
    a = k * 2 * math.pi / 11; c = (.134 * math.sin(a), .147 * math.cos(a) - .010, 1.606 - .13 * math.cos(a) * .3); bm(N_, 'cloth', (.92, .92, .92), lambda: O.primitive_ico_sphere_add(subdivisions=1, radius=.026 if k % 2 else .020, location=c))
rekaw('paR', .49, .050, .125, .88)
# ================= Retman: starszy flisacki, z kapeluszem z piórami i brodą do pasa =================
REP = [(0, .40), (.35, .345), (.80, .275), (.98, .240), (1.20, .245), (1.38, .225), (1.47, .11)]; czlowiek('retman', REP, .12, 8, 1.63, ciemno(1.63, 1.18, sukmana(1.63), (.001, .001)), 1.18, None, 1, w=2.4)
broda(1.63, 1.18, .50, .115); kapelusz(1.716, .345, .165, .138, 3); dodatki(REP, .95, 1.46, 5)
rekaw('reR', .52, .085, .150, 1.15)
# ================= widmowa tratwa: pnie związane wiciami, szałas ze słomy, wiosło sterowe =================
nowy('tratwa', 7); 
def pnie(v): return (.40 * (.62 + .75 * szum(v * [1, .12, 1], 15, 4)))[:, None] * np.ones((1, 3))
for k in range(11): x = (k - 5) * .47; q = random.uniform(-.35, .35); rura(pnie, [(x + .03 * math.sin(k + j), -4.4 + q + j * .98, .03 * math.cos(k * 2 + j)) for j in range(10)], [.235 - .006 * j + random.uniform(-.008, .008) for j in range(10)], 'cloth', seg=12)
for y in (-3.6, -1.2, 1.2, 3.6): rura((.52, .52, .52), [(x, y, .24 + .02 * math.sin(x * 7)) for x in np.linspace(-2.6, 2.6, 14)], .075, 'cloth', seg=8)
def sloma(v): return (.62 * (.45 + .8 * szum(v * [1, 9, .5], 14, 4)))[:, None] * np.ones((1, 3))
sdf('cloth', lambda P: np.maximum(np.maximum((np.abs(P[..., 0]) * .86 + P[..., 2] * .62 - 1.42 + .035 * np.sin(P[..., 1] * 46 + np.sin(P[..., 2] * 7)) + .03 * np.sin(P[..., 2] * 17)) * .8, -(np.abs(P[..., 0]) * .86 + P[..., 2] * .62 - 1.24)), np.maximum(np.abs(P[..., 1] + 2.2) - 1.25 - .04 * np.sin(P[..., 0] * 40), .25 - P[..., 2])), (-1.6, -3.6, .2), (1.6, -.8, 2.5), .045, sloma, .5)
for s in (-1, 1): rura((.55, .55, .55), [(s * .7, 3.0, .3), (s * .7, 3.0, .95)], .07, 'cloth', seg=8); rura(pnie, [(s * .7 - s * .0, 1.2, 1.45), (s * .75, 3.0, .98), (s * .9, 6.4, .02)], [.05, .06, .045], 'cloth', seg=8); cube(N_, 'cloth', (.5, .5, .5), (s * .92, 6.7, -.05), (.30, 1.1, .05), .015, (-.27, 0, 0))
rura((.5, .5, .5), [(0, -.4, .25), (0, -.4, 3.1)], .055, 'cloth', seg=8); cube(N_, 'cloth', (.86, .86, .86), (0, .02, 3.05), (.05, .9, .05), .01)
# ================= pochodnia widma i lampion na pieńku =================
nowy('pien', 1.4); sdf('leather', lambda P: np.maximum(np.maximum((np.hypot(P[..., 0], P[..., 1]) - .205 - .07 * np.clip(.16 - P[..., 2], 0, 1) * (1 + 1.8 * np.sin(A_(P) * 5 + 1)) - .007 * np.sin(A_(P) * 23 + 2 * np.sin(P[..., 2] * 11))) * .85, P[..., 2] - .44 - .012 * np.sin(A_(P) * 3)), -.12 - P[..., 2]), (-.36, -.36, -.12), (.36, .36, .52), .017, lambda v: np.where((v[:, 2] > .43)[:, None], np.array((.42, .28, .15)) * (.62 + .5 * (np.sin(np.hypot(v[:, 0], v[:, 1]) * 210) * .5 + .5))[:, None], np.array((.16, .11, .075)) * (.6 + .9 * szum(v * [1, 1, .3], 26, 4))[:, None]), .5)
nowy('lampion', 1.2); ZEL = (.035, .036, .040)
for z, r in ((.012, .125), (.300, .118)): cyl(N_, 'chrome', ZEL, (0, 0, z - .012), (0, 0, z + .012), r, .005, 8)
cyl(N_, 'chrome', ZEL, (0, 0, .312), (0, 0, .385), .110, .004, 8, .040); cyl(N_, 'chrome', ZEL, (0, 0, .385), (0, 0, .410), .044, .004, 12); torus(N_, 'chrome', ZEL, (0, 0, .455), .048, .0055)
for k in range(8): a = (k + .5) * math.pi / 4; rura(ZEL, [(.110 * math.cos(a), .110 * math.sin(a), .02), (.106 * math.cos(a), .106 * math.sin(a), .30)], .0065, 'chrome', seg=6)
cyl(N_, 'cloth', (.88, .80, .62), (0, 0, .024), (0, 0, .125), .046, .006, 18); rura((1, .46, .10), [(0, 0, .128), (0, 0, .150), (.002, 0, .178), (.001, .002, .214), (0, 0, .246)], [.007, .021, .024, .012, .002], 'glow', seg=12)
nowy('szklo', 1.2); rura((1, .42, .09), [(0, 0, .026), (0, 0, .30)], [.106, .102], 'glow', seg=8)
for n in K_: K_[n] = (K_[n][0], 0, 4)
_f = _q[_q.index('for o in WSZ: o.data.transform'):].replace("'bieg-mesh.json'", "'duchy-mesh.json'").replace("'bieg.json'", "'duchy.json'").replace("f'bieg{i}.png'", "f'duchy{i}.png'")
_i = _f.index('_e = kadry('); KAD = [('mgielka', 2.6, .6), ('flisak', 3.8, 1.0), ('flisak', 1.35, 1.55), ('panna', 3.8, .95), ('panna', 1.35, 1.42), ('retman', 4.2, 1.0), ('retman', 1.5, 1.5), ('tratwa', 13, .6), ('lampion', 1.1, .2), ('pien', 1.6, .2), ('flR', 1.4, -.35), ('zerdz', 5, .5)]
_f = _f[:_i] + "_e = kadry(_e, [((K_[q][0] + d * .42, d * .85, d * .14 + z + 4), (K_[q][0], 0, z + 4), 40) for q, d, z in KAD])\n" + _f[_f.index('\n', _i) + 1:]
exec(_f.replace('exec(_e)', "exec(_e.replace('samples = 48', 'samples = 20'))"))
# sum widmo i wianek: gotowe siatki ze Spływu, dopisane na końcu pliku
_a, _b = json.load(open(f'{A}/duchy.json')), bytearray(base64.b64decode(json.load(open(f'{A}/duchy-mesh.json'))[0])); _c, _d = json.load(open(f'{A}/splyw.json')), base64.b64decode(json.load(open(f'{A}/splyw-mesh.json'))[0])
for p in _c['parts']:
    if p['node'] not in ('sumG', 'sum1', 'sum2', 'sum3', 'sum4', 'sum5', 'wianek'): continue
    k = p['offset']; e = (((k + p['verts'] * 6 + 3) & ~3) + p['verts'] * 3 + 3 & ~3) + p['verts'] * 4 + p['idx'] * 2
    while len(_b) % 4: _b.append(0)
    _a['parts'].append({**p, 'offset': len(_b)}); _b += _d[k:e]; _a['pivots'][p['node']] = _c['pivots'].get(p['node'], [0, 0, 0])
json.dump(_a, open(f'{A}/duchy.json', 'w')); json.dump([base64.b64encode(bytes(_b)).decode()], open(f'{A}/duchy-mesh.json', 'w')); print('duchy', len(_b) // 1024, 'KB', {p['node'] + '/' + p['mat']: p['verts'] for p in _a['parts']})
