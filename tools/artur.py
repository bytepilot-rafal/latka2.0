"""Wujek Artur na skuterze wodnym: kadłub, kokpit i kanapa skutera, osobno skręcająca kierownica oraz postać do skórowania. Użycie: python artur.py <fonty> <web/assets> <roboczy> [--preview]
Postać i zapis pochodzą z foil.py (ten sam szkielet), zmienia się twarz, fryzura, okulary, kamizelka i chwyt obu dłoni. Skuter: przód +Y, Z w górę, tafla wody w spoczynku: z = 0. Malowanie, szwy, maty i przeszycia rysuje shader w web/artur.js."""
import sys
from pathlib import Path
_f = (Path(__file__).parent / 'foil.py').read_text(); _i = _f.index('# ---- deska: szeroka rufa'); _j = _f.index('# ---- cień w zagłębieniach')
def zam(s, *p):
    for a, b in p: assert s.count(a) == 1, (s.count(a), a[:70]); s = s.replace(a, b)
    return s
_p = zam(_f[:_i], ("oko=5, swiatlo=6, mata=7, but=8, dlon=9)", "oko=5, swiatlo=6, mata=7, but=8, dlon=9, lakier=10, kanapa=11, ekran=12)"),
    ('KAMIZ, GUMA = (.235, .245, .135), (.05, .054, .046), (.018, .019, .021), (.020, .021, .024), (.235, .228, .178)', 'KAMIZ, GUMA = (.235, .245, .135), (.05, .054, .046), (.018, .019, .021), (.016, .022, .034), (.560, .070, .018)'),
    ('SKORA, WLOSY = (.60, .365, .275), (.155, .100, .062)', 'SKORA, WLOSY = (.56, .325, .235), (.090, .082, .076)'),
    ('.05); return f      # plecy, kaptury', '.05); f = smin(f, ell(Q, (0, .050, 1.075), (.150, .118, .125)), .07); return f      # trochę brzucha; plecy, kaptury'),
    ("v, t, n, B = dlon(0); cz_ = ", "v, t, n, B = dlon(1); cz_ = "),
    ("f = smax(f, -K((.0205, .0885, .0082)", "f = smin(f, E((.0430, .0330, -.0660), (.0230, .0300, .0290)), .026); f = smin(f, E((0, .0700, -.1010), (.0270, .0190, .0150)), .020); f = smax(f, -K((.0205, .0885, .0082)"))
_l = _p.split('\n'); _l = [l for l in _l if not l.startswith("prosta('cialo', cyl('cialo', 'rubber', (.03, .032, .036), hv(") and not l.startswith("prosta('cialo', path('cialo', 'rubber', (.05, .05, .055), [hv(") and not l.startswith("for s in (-1, 1): prosta('cialo', path('cialo', 'rubber', (.018, .022, .034)")]
assert len(_p.split('\n')) - len(_l) == 3; exec('\n'.join(_l))
# ---- okulary: jedna zakrzywiona szyba lustrzana, zauszniki i pasek ----
def plat(wez, siatka_, col, gr, **k):      # cienki płat z siatki punktów [i][j], zamknięty z obu stron
    S_ = np.array(siatka_, float); a, b = S_.shape[:2]; du = np.gradient(S_, axis=0); dv = np.gradient(S_, axis=1); N_ = np.cross(du, dv); N_ /= np.linalg.norm(N_, axis=2, keepdims=True) + 1e-9; V = np.concatenate([(S_ + N_ * gr / 2).reshape(-1, 3), (S_ - N_ * gr / 2).reshape(-1, 3)]); n = a * b; F = []
    for i in range(a - 1):
        for j in range(b - 1): q = [i * b + j, (i + 1) * b + j, (i + 1) * b + j + 1, i * b + j + 1]; F += [tuple(q), tuple(x + n for x in q[::-1])]
    br = [i * b for i in range(a)] + [(a - 1) * b + j for j in range(1, b)] + [i * b + b - 1 for i in range(a - 2, -1, -1)] + [j for j in range(b - 2, 0, -1)]
    for p, q in zip(br, br[1:] + br[:1]): F.append((p, p + n, q + n, q))
    me = bpy.data.meshes.new('p'); me.from_pydata([tuple(v) for v in V], [], F); return prosta(wez, obj(wez, 'paint', me, col), **k)
YO = lambda x: .1030 - 9.2 * x * x - 420 * abs(x) ** 4; ZO = lambda x: .0045 - .8 * x * x
def szyba(x, j): t = j / 6 * 2 - 1; hg = .0165 * (1 - (abs(x) / .078) ** 5) ** .5; hd = (.0205 - .012 * max(0, 1 - abs(x) / .014)) * (1 - max(0, abs(x) - .045) / .040) ; return HC + v3(x, YO(x) - .0030 * t * t, ZO(x) + (hg if t > 0 else hd) * t)
plat('cialo', [[szyba(x, j) for j in range(7)] for x in np.linspace(-.0715, .0715, 25)], (.62, .27, .05), .0016, r=.05, m=1, kosc='glowa')
prosta('cialo', path('cialo', 'rubber', (.012, .012, .014), [HC + v3(x, YO(x) + .0006, ZO(x) + .0165 * (1 - (abs(x) / .078) ** 5) ** .5 + .0008) for x in np.linspace(-.0725, .0725, 13)], .0022, 3), r=.3, kosc='glowa')
for s in (-1, 1):
    prosta('cialo', path('cialo', 'rubber', (.012, .012, .014), [HC + (s * .0720, YO(.072), .0040), HC + (s * .0815, .040, .0080), HC + (s * .0865, .008, .0100), HC + (s * .0865, -.022, .0080), HC + (s * .0800, -.045, -.0060)], .0034, 5), r=.35, kosc='glowa')
prosta('cialo', path('cialo', 'cloth', (.42, .05, .015), [HC + (-.0800, -.045, -.006), HC + (-.066, -.082, -.030), HC + (0, -.106, -.042), HC + (.066, -.082, -.030), HC + (.0800, -.045, -.006)], .0040, 6), r=.8, kosc='glowa')
# ==================== SKUTER ====================
ZOL, CZA, SZA, BIA, STAL = (.74, .47, .004), (.014, .015, .017), (.075, .080, .088), (.62, .63, .63), (.50, .51, .53); lerp = lambda x, a, b: np.interp(x, a, b)
def gl(x, a, b): f = np.interp(np.linspace(-1.8, 1.8, 721), a, b); f = gaussian_filter(np.pad(f, 60, mode='edge'), 9)[60:-60]; return np.interp(x, np.linspace(-1.8, 1.8, 721), f)
SW = lambda y: gl(y, [-1.66, -1.5, -1.0, -.3, .3, .7, 1.0, 1.25, 1.45, 1.6, 1.68, 1.8], [.50, .545, .572, .588, .580, .545, .478, .372, .250, .125, .045, .0])
SZR = lambda y: .215 + .0605 * np.maximum(np.asarray(y, float) + .4, 0) ** 2; KIL = lambda y: gl(y, [-1.66, .3, .8, 1.1, 1.35, 1.55, 1.68, 1.8], [-.25, -.25, -.205, -.10, .065, .255, .42, .55])
def spod(ax, y):      # dno: V 22 stopnie, dwa redany, ostra zmiana przy oble
    w, k, r = SW(y), KIL(y), SZR(y); s = np.clip((ax - .86 * w) / np.maximum(.14 * w, 1e-3), 0, 1); b = k + .40 * ax + (np.maximum(r - .045, k + .40 * w) - k - .40 * w) * s
    for x0 in (.24, .39): b = b - .016 * np.clip((ax - x0) / .035, 0, 1) * (ax < x0 + .036) * (ax < .84 * w)
    return b
SR = lambda y: gl(y, [0, .17, .27, .40, .55, .80, 1.1, 1.4, 1.62, 1.68], [.48, .52, .715, .800, .790, .710, .605, .525, .478, .470])
def poklad(ax, y):
    w, r = SW(y), SZR(y); u = ax / np.maximum(w, 1e-3); brz = r + .058 * np.clip(1 - ((ax - (w - .062)) / .062) ** 2, 0, 1) ** .5; brz = np.where(ax < w - .062, r + .058, brz)      # reling burty
    pod = .085 + .20 * st(.36, .74, y); studnia = st(w - .080, w - .118, ax) * st(-1.15, -1.09, y) * st(.80, .70, y); T = brz * (1 - studnia) + pod * studnia
    rufa = st(-1.10, -1.16, y); T = T * (1 - rufa) + rufa * (np.minimum(brz, r + .014) - .010 * st(-1.55, -1.66, y))
    tr = st(.262, .218, ax) * st(-1.17, -1.10, y) * st(.5, .3, y); T = np.maximum(T, (.50 + 0 * y) * tr + T * (1 - tr))      # cokół kanapy
    wc = gl(y, [-.2, .10, .30, .46, .60, .78, .95], [.17, .195, .235, .300, .420, .535, .60]); wc = np.where(y > .80, w, np.minimum(wc, w)); q = ax / np.maximum(wc, 1e-3); S = lerp(q, [0, .24, .42, .56, .80, .94, 1.0, 1.02], [1, .985, .87, .62, .43, .27, .04, -1.])
    pdst = np.where(y > .72, r, pod + .06); C = pdst + (SR(y) - pdst) * S; C = C + .030 * np.exp(-((q - .74) / .10) ** 2) * st(.62, .85, y) * st(1.52, 1.25, y); C = np.where((q < 1.0) & (y > .0), C, -1)      # maska z garbami bocznymi
    C = C - .030 * st(.105, .085, ax) * st(.50, .56, y) * st(.80, .74, y)      # wnęka zegarów
    return np.maximum(T, C)
h = .0100; lo = (-.66, -1.72, -.32); P_ = grid(lo, (.66, 1.76, .86), h); ax, y, z = np.abs(P_[..., 0]), P_[..., 1], P_[..., 2]; A2, Y2 = ax[..., 0], y[..., 0]
T2 = gaussian_filter(poklad(A2, Y2), .75); B2 = gaussian_filter(spod(A2, Y2), .6); sk_ = lambda F: np.sqrt(1 + np.minimum(sum(g * g for g in np.gradient(F, h)), 30)); W2 = SW(Y2)
f = np.maximum((z - T2[..., None]) / sk_(T2)[..., None], (B2[..., None] - z) / sk_(B2)[..., None]); f = smax(f, ((ax - W2[..., None]) * .8).astype(np.float32), .010); f = smax(f, -(y + 1.655) - .10 * (z - .1), .016)
f = smax(f, -ell(np.stack([ax, y, z], -1), (0, -1.66, -.105), (.150, .22, .115)), .012)      # tunel dyszy
v, t, n = siec(f, lo, h, 17000, None, 2); w_ = SW(v[:, 1]); a_ = np.abs(v[:, 0]); dno = v[:, 2] < SZR(v[:, 1]) - .012
kol = np.where((dno & (v[:, 2] < spod(a_, v[:, 1]) + .05) & (a_ < .87 * w_))[:, None], SZA, ZOL); czesc('deska', v, t, n, kol, 'lakier', .22, 0, 1, uv=np.stack([n[:, 2], a_ / np.maximum(w_, .02)], 1))
P2 = lambda o, **k: prosta('deska', o, **k)
# ---- kanapa: siodło kierowcy, stopień, miejsce pasażera ----
lo = (-.26, -1.10, .42); h = .0075; Q = grid(lo, (.26, .40, .80), h); ax, y, z = np.abs(Q[..., 0]), Q[..., 1], Q[..., 2]
ZS = lambda y: gl(y, [-1.05, -1.0, -.82, -.66, -.55, -.32, -.08, .12, .26, .34], [.60, .662, .674, .668, .612, .590, .604, .652, .722, .735]); WS = lambda y: gl(y, [-1.05, -.9, -.6, -.35, -.1, .12, .34], [.186, .202, .204, .196, .176, .152, .128])
Y1 = y[0, :, 0]; zs, ws = ZS(Y1)[None, :, None], WS(Y1)[None, :, None]; f = ((np.maximum(ax / ws, 0) ** 3.4 + np.maximum((z - .46) / (zs - .46), 0) ** 3.4) ** (1 / 3.4) - 1) * .125; f = smax(f, .478 - z, .008); f = smax(f, y - .315 - .35 * (z - .5), .02); f = smax(f, -(y + 1.035) - .25 * (z - .5), .026)
f += .0045 * np.exp(-((y + .575) / .010) ** 2) * (z > .5) + .003 * np.exp(-((ax - ws * .62) / .007) ** 2) * (z > .55)
v, t, n = siec(f, lo, h, 4200, None, 2); czesc('deska', v, t, n, (.030, .031, .034), 'kanapa', .55, uv=np.stack([n[:, 2], np.abs(v[:, 0]) / WS(v[:, 1])], 1))
P2(cube('deska', 'rubber', CZA, (0, -.36, .488), (.430, 1.30, .022), .008), r=.5)      # uszczelka pod kanapą
# ---- odbojnica dookoła, dziobowy zderzak ----
yy = np.concatenate([np.linspace(-1.62, 1.4, 24), [1.52, 1.60, 1.655]]); ob = [(SW(q) + .004, q, SZR(q) + .004) for q in yy]; ob = [(.30, -1.668, .205), (.44, -1.662, .206)] + ob
P2(path('deska', 'rubber', CZA, ob + [(0, 1.705, SZR(1.69) + .004)] + [(-a, b, c) for a, b, c in ob[::-1]] + [(.30, -1.668, .205)], .021, 3), r=.55)
P2(path('deska', 'rubber', (.62, .39, .004), [(a + .017, b, c + .004) for a, b, c in ob[4:-3]], .0065, 2), r=.35); P2(path('deska', 'rubber', (.62, .39, .004), [(-a - .017, b, c + .004) for a, b, c in ob[4:-3]], .0065, 2), r=.35)
# ---- napisy na burtach, tablica rejestracyjna łodzi ----
FN = {k: bpy.data.fonts.load(str(next(FONTS.glob(k + '*')))) for k in ('SairaCondensed-Bold', 'BebasNeue')}
def napis(tekst, m4, roz, col, font='BebasNeue', pochyl=.22, **k):
    c_ = bpy.data.curves.new('n', 'FONT'); c_.body = tekst; c_.font = FN[font]; c_.size = roz; c_.shear = pochyl; c_.align_x = 'CENTER'; c_.align_y = 'CENTER'; c_.extrude = .0015; c_.resolution_u = 3; n_ = bpy.data.objects.new('n', c_); sc.collection.objects.link(n_); m_ = bpy.data.meshes.new_from_object(n_.evaluated_get(bpy.context.evaluated_depsgraph_get())); m_.transform(m4); bpy.data.objects.remove(n_); return P2(obj('deska', 'chrome', m_, col), **k)
def burta(s, y0, t_, od=.011):      # układ na burcie między obłem a odbojnicą
    w = SW(y0); a = v3(.86 * w, y0, KIL(y0) + .344 * w); b = v3(w, y0, SZR(y0) - .045); g = v3((SW(y0 + .05) - SW(y0 - .05)) / .1, 1, 0); X_ = jed(g * (s, 1, 1)) * s; p = (a + (b - a) * t_) * (s, 1, 1); U_ = (b - a) * (s, 1, 1); U_ = jed(U_ - X_ * (U_ @ X_)); N_ = np.cross(X_, U_); p = p + N_ * od; return Matrix([[X_[i], U_[i], N_[i], p[i]] for i in range(3)] + [[0, 0, 0, 1]])
for s in (-1, 1): napis('ARTUR', burta(s, -.42, .58), .215, CZA, r=.25, l=1); napis('SEROCK', burta(s, .62, .50), .105, BIA, 'SairaCondensed-Bold', .15, r=.3, l=1)
# ---- maska: wloty, lusterka, owiewka, zegary ----
CT = lambda x, y: float(poklad(np.array([abs(x)]), np.array([y]))[0])
for s in (-1, 1):
    for k in range(3): yk = .93 + .085 * k; P2(cube('deska', 'rubber', (.010, .010, .011), (s * (.225 - .018 * k), yk, CT(.225 - .018 * k, yk) + .001), (.085, .028, .016), .004, (0, s * .55, s * .25)), r=.6)
    P2(path('deska', 'paint', CZA, [(s * .30, .70, CT(.30, .70) - .02), (s * .335, .70, CT(.30, .70) + .055), (s * .385, .70, CT(.30, .70) + .100)], .017, 5), r=.3); p = v3(s * .425, .715, CT(.30, .70) + .125)      # lusterka
    P2(bm('deska', 'paint', CZA, lambda: O.primitive_uv_sphere_add(segments=22, ring_count=12, radius=.075, location=tuple(p), scale=(1.18, .55, .74), rotation=(0, s * .10, s * -.12))), r=.25, l=1); P2(cube('deska', 'chrome', (.72, .76, .80), tuple(p - v3(0, .030, 0)), (.130, .010, .078), .004, (0, s * .10, s * -.12)), r=.03, m=1)
    P2(cube('deska', 'glow', (.70, .85, 1), (s * .265, 1.385, CT(.17, 1.385) - .035), (.085, .012, .010), .003, (0, s * .75, s * -.95)), rod='swiatlo')
plat('deska', [[(x, .600 + .10 * j - .9 * x * x, CT(0, .85) + .150 - .105 * j - .55 * x * x) for j in np.linspace(0, 1, 6)] for x in np.linspace(-.185, .185, 15)], (.012, .013, .016), .005, r=.06, l=1)      # przyciemniona owiewka
P2(cube('deska', 'rubber', (.012, .012, .013), (0, .625, .782), (.180, .150, .022), .008, (.42, 0, 0)), r=.4)
e_ = P2(cube('deska', 'paint', (.02, .06, .08), (0, .620, .796), (.150, .098, .006), .003, (.42, 0, 0)), rod='ekran', r=.08, l=1); q = e_['v'] - v3(0, .620, .796); e_['uv'] = np.stack([q[:, 0] / .15, (q[:, 1] * math.cos(.42) + q[:, 2] * math.sin(.42)) / .098], 1)
# ---- pokład rufowy: uchwyt, drabinka, zaczepy, korek, światło ----
P2(path('deska', 'rubber', CZA, [(-.150, -1.020, .560), (-.150, -1.105, .585), (0, -1.135, .592), (.150, -1.105, .585), (.150, -1.020, .560)], .016, 5), r=.45)
for s in (-1, 1): P2(cyl('deska', 'chrome', SZA, (s * .30, -1.36, .235), (s * .30, -1.36, .262), .034, .006, 20), r=.35, m=1); P2(cyl('deska', 'rubber', ZOL, (s * .30, -1.36, .262), (s * .30, -1.36, .267), .020, .002, 16), r=.4)
P2(path('deska', 'chrome', STAL, [(-.17, -1.690, .175), (-.17, -1.715, .02), (-.16, -1.715, -.05), (.16, -1.715, -.05), (.17, -1.715, .02), (.17, -1.690, .175)], .0125, 4), r=.22, m=1); P2(cube('deska', 'rubber', CZA, (0, -1.718, -.05), (.24, .035, .016), .006), r=.6)
P2(cube('deska', 'glow', (1, .02, .01), (0, -1.050, .470), (.20, .010, .012), .003), rod='swiatlo')
for s in (-1, 1): P2(cube('deska', 'rubber', CZA, (s * .505, -1.18, .010), (.060, .72, .070), .022, (0, s * .35, 0)), r=.5); P2(cyl('deska', 'chrome', STAL, (s * .47, -1.660, -.02), (s * .47, -1.672, -.02), .022, .003, 14), r=.3, m=1)      # ślizgi boczne, korki
# ---- dysza: pierścień pompy, wylot, kosz wsteczny, płyta ----
P2(cyl('deska', 'chrome', (.30, .31, .33), (0, -1.50, -.115), (0, -1.625, -.115), .098, .006, 26, .082), r=.35, m=1); P2(cyl('deska', 'chrome', SZA, (0, -1.60, -.115), (0, -1.735, -.112), .074, .008, 24, .056), r=.4, m=1); P2(cyl('deska', 'rubber', (.004, .004, .005), (0, -1.730, -.112), (0, -1.738, -.112), .046, 0, 20))
P2(path('deska', 'chrome', SZA, [(-.095, -1.62, -.05), (-.105, -1.72, -.012), (0, -1.765, .004), (.105, -1.72, -.012), (.095, -1.62, -.05)], .020, 5), r=.4, m=1); P2(cube('deska', 'chrome', (.26, .27, .28), (0, -1.55, -.232), (.26, .30, .016), .006), r=.4, m=1)
# ---- kolumna kierownicy; sama kierownica skręca wokół osi kolumny ----
KAT_, SX = .42, v3(0, .470, .800); OS = v3(0, -math.sin(KAT_), math.cos(KAT_)); FW = v3(0, math.cos(KAT_), math.sin(KAT_)); K_ = lambda x, f_, u: tuple(SX + v3(1, 0, 0) * x + FW * f_ + OS * u); P2(cyl('deska', 'rubber', CZA, K_(0, 0, -.07), K_(0, 0, .055), .078, .014, 24, .058), r=.5)
P3 = lambda o, **k: prosta('ster', o, **k); rt = (KAT_, 0, 0); P3(cube('ster', 'rubber', CZA, K_(0, .008, .115), (.150, .120, .085), .024, rt), r=.45); P3(cube('ster', 'paint', ZOL, K_(0, -.010, .160), (.085, .070, .010), .004, rt), r=.25, l=1); P3(cube('ster', 'rubber', SZA, K_(0, .062, .125), (.180, .030, .050), .012, rt), r=.5)
UCH = {}
for s in (-1, 1):
    a, b = v3(*K_(s * .205, -.020, .165)), v3(*K_(s * .345, -.075, .158)); UCH[s] = (a + b) / 2; d = jed(b - a); P3(path('ster', 'chrome', (.10, .10, .11), [K_(s * .04, .010, .12), K_(s * .12, .010, .150), tuple(a - d * .02), tuple(b)], .0112, 6), r=.3, m=1); P3(cyl('ster', 'rubber', (.022, .022, .024), a, b, .0165, .003, 20), r=.7); P3(cyl('ster', 'rubber', CZA, b, b + d * .012, .0205, .004, 18), r=.5)
    [P3(cyl('ster', 'rubber', CZA, a + (b - a) * q_ - d * .002, a + (b - a) * q_ + d * .002, .0178, .001, 16), r=.8) for q_ in np.linspace(.12, .9, 7)]; P3(cube('ster', 'rubber', CZA, tuple(a - d * .030 + OS * .004), (.048, .046, .040), .010, (KAT_, 0, s * -.35)), r=.45); P3(cube('ster', 'glow' if s > 0 else 'paint', (.9, .10, .04) if s > 0 else (.08, .40, .10), tuple(a - d * .030 + OS * .026 - FW * .006), (.016, .012, .006), .002, (KAT_, 0, 0)), r=.4)
    P3(path('ster', 'chrome', SZA, [tuple(a - d * .020 + FW * .024 - OS * .004), tuple(a + d * .02 + FW * .052 - OS * .010), tuple(b - d * .035 + FW * .048 - OS * .014)], .0062, 5), r=.35, m=1)
P3(path('ster', 'rubber', (.62, .05, .02), [K_(-.10, -.045, .150)] + [tuple(v3(*K_(-.13 - .012 * k, -.075 - .011 * k, .115 - .017 * k)) + v3(math.cos(k * 1.7), .3 * math.sin(k * 1.7), math.sin(k * 1.7)) * .012) for k in range(8)], .0032, 3), r=.5)      # zrywka: spiralna linka
_t = _f[_j:]; _t = zam(_t, ("OD = dict(cialo=v3(0, 0, 0), deska=v3(3, 0, 0))", "OD = dict(cialo=v3(0, 0, 0), deska=v3(4, 0, 0), ster=v3(4, 0, 0))"), ("for wez in ('cialo', 'deska'):", "for wez in ('cialo', 'deska', 'ster'):"), ("poklad=round(DK - .003, 4)", "skora=[e3(v) for v in B], uchwyt=e3(v3(*hv(0, .026, .090)) - NAD), ster=e3(SX), os=e3(OS), dlonie=[e3(UCH[s]) for s in (-1, 1)], siodlo=round(float(ZS(-.30)), 4)"))
_t = _t.replace("'foil-mesh.json'", "'artur-mesh.json'").replace("'foil.json'", "'artur.json'").replace("f'foil{i}.png'", "f'artur{i}.png'").replace("'foil.jpg'", "'artur.jpg'")
_t = zam(_t, ("((4.6, 2.0, 1.9), (3, 0, .45), 50)", "((7.0, 3.0, 1.7), (4, 0, .32), 50)"), ("((-.9, .75, 1.05), HL, 85), ((.55, .85, 1.0), HP, 85)", "((1.3, -3.4, 1.5), (4, 0, .32), 48), ((4, .05, 1.85), (4, .75, .75), 30)"), ("((.95, .10, 1.66), H_, 85)", "((8.6, .1, .7), (4, 0, .30), 48)"))
exec(_t)
