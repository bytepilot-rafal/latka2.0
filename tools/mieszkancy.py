"""Rzeczy mieszkańców i furgonetka dostawcza (sami ludzie: ludzie.py). Użycie: python mieszkancy.py <fonty> <web/assets> <roboczy> [--preview] [--szybko]
Przód: +Y."""
import sys
from pathlib import Path
_o = (Path(__file__).parent / 'odwiert_model.py').read_text(); _h = _o[_o.index('import sys'):_o.index('def kolo(')]; exec(_h[:_h.index('OX = dict(')] + _h[_h.index('ZOL, STAL'):])
_m = (Path(__file__).parent / 'modele.py').read_text(); exec(_m[_m.index('def gladka('):_m.index('def polszer(')])
OX = dict(parasol=0., torba=20., wedka=24., konewka=28., grabie=32., wozek=36., recznik=40., parasolp=44., dostaw=52.); PIV = {}
# ================= rzeczy (początek układu w miejscu chwytu) =================
def torba(n):      # papierowa torba z zakupami: pieczywo, por, butelka
    gl_ = [[(-.13, -.075), (.13, -.075), (.13, .075), (-.13, .075)]]; V = [(x * k, y * k, z + .006 * math.sin(i * 7 + z * 30)) for z, k in ((-.40, .93), (-.30, 1.0), (-.20, 1.02), (-.115, 1.03)) for i, (x, y) in enumerate([(-.13, -.075), (0, -.078), (.13, -.075), (.13, .075), (0, .078), (-.13, .075)])]; F = [(a * 6 + i, a * 6 + (i + 1) % 6, a * 6 + 6 + (i + 1) % 6, a * 6 + 6 + i) for a in range(3) for i in range(6)] + [tuple(range(5, -1, -1))]; o = siatka(n, 'tkan', V, F, (.50, .34, .19))
    for y in (-.072, .072): path(n, 'tkan', (.44, .30, .17), [(-.055, y, -.12), (-.050, y * .6, -.03), (0, 0, .0), (.050, y * .6, -.03), (.055, y, -.12)], .0045, 5)
    path(n, 'tkan', (.62, .35, .12), [(-.07, .02, -.30), (-.05, .02, -.12), (-.02, .01, -.02)], .032, 9); path(n, 'tkan', (.22, .42, .10), [(.06, -.02, -.3), (.07, -.02, -.10), (.10, -.03, .02)], .018, 7); cyl(n, 'lakb', (.03, .16, .06), (.03, .035, -.3), (.03, .035, -.10), .034, .01, 14); cyl(n, 'lakb', (.03, .16, .06), (.03, .035, -.10), (.03, .035, -.03), .013, .003, 10)
def wedka(n): path(n, 'lakb', (.03, .03, .035), [(0, 0, 0), (0, 1.0, .42), (0, 2.0, .80), (0, 2.75, 1.0)], .0075, 5); cyl(n, 'tkan', (.45, .28, .14), (0, -.32, -.135), (0, .10, .042), .014, .003, 10); cyl(n, 'chrome', (.5, .5, .52), (-.03, .12, .0), (.03, .12, .0), .030, .004, 14); path(n, 'chrome', (.4, .4, .42), [(.03, .12, 0), (.06, .13, -.02), (.06, .13, -.05)], .004, 5)      # żyłkę do wody rysuje gra
def konewka(n): cyl(n, 'lakb', (.05, .22, .13), (0, .02, -.36), (0, .02, -.13), .095, .012, 22, .088); path(n, 'lakb', (.05, .22, .13), [(0, .10, -.33), (0, .22, -.22), (0, .34, -.06)], .015, 8); cyl(n, 'lakb', (.05, .22, .13), (0, .33, -.075), (0, .37, -.03), .018, .003, 14, .040); path(n, 'lakb', (.05, .22, .13), [(0, .09, -.14), (0, .06, -.02), (0, -.02, 0), (0, -.09, -.06), (0, -.075, -.24)], .010, 7)
def grabie(n):
    path(n, 'tkan', (.42, .27, .13), [(0, -.55, .62), (0, 0, 0), (0, .62, -.70)], .013, 8); cube(n, 'chrome', (.10, .16, .10), (0, .63, -.705), (.36, .022, .022), .004)
    for x in np.linspace(-.17, .17, 12): path(n, 'chrome', (.12, .17, .11), [(x, .63, -.71), (x * 1.02, .665, -.75), (x * 1.02, .655, -.80)], .0042, 4)
def wozek(n):      # wózek magazynowy ze skrzynkami, kółka na ziemi, uchwyt na wysokości 1,1 m; początek układu przy kółkach
    for s in (-1, 1): path(n, 'chrome', (.05, .16, .36), [(s * .19, 0, .13), (s * .19, 0, 1.02), (s * .15, -.05, 1.12), (0, -.06, 1.14)], .014, 8); cyl(n, 'rubber', CZ, (s * .215, -.05, .12), (s * .265, -.05, .12), .118, .02, 20); cyl(n, 'chrome', (.55, .56, .58), (s * .21, -.05, .12), (s * .27, -.05, .12), .05, .004, 12)
    for z in (.30, .60, .90): cyl(n, 'chrome', (.05, .16, .36), (-.19, 0, z), (.19, 0, z), .010, 0, 8)
    cube(n, 'chrome', (.30, .31, .33), (0, .18, .045), (.40, .34, .012), .003); gen = np.random.default_rng(5)
    for k in range(3):
        z, kl = .055 + k * .29, ((.02, .16, .07), (.32, .035, .03), (.02, .16, .07))[k]; y = .19
        for a, b in (((-.19, 0), (.012, .29)), ((.19, 0), (.012, .29)), ((0, -.145), (.38, .012)), ((0, .145), (.38, .012))):
            for zz in (.03, .11, .19, .26): cube(n, 'lakb', kl, (a[0], y + a[1], z + zz), (b[0], b[1], .035), .003)
        cube(n, 'lakb', kl, (0, y, z + .01), (.38, .29, .012), .002)
        for i in range(4):
            for j in range(3): x_, y_ = -.135 + i * .09, y - .09 + j * .09; kr = ((.85, .84, .80), (.56, .10, .05), (.60, .42, .05))[k]; cyl(n, 'lakb', kr, (x_, y_, z + .02), (x_, y_, z + .215 + .02 * gen.random()), .034, .008, 10); cyl(n, 'lakb', (.05, .22, .50) if k != 1 else (.8, .8, .78), (x_, y_, z + .215), (x_, y_, z + .255), .015, .003, 8)
def recznik(n):
    V, F, nx_, ny_ = [], [], 13, 25; gen = lambda x, y: .012 + .010 * math.sin(x * 9 + 2 * math.sin(y * 4)) * math.cos(y * 5 + x * 3) + .006
    for j in range(ny_): V += [((i / (nx_ - 1) - .5) * .86, (j / (ny_ - 1) - .5) * 1.78, gen(i * .1, j * .1)) for i in range(nx_)]
    F = [(j * nx_ + i, j * nx_ + i + 1, (j + 1) * nx_ + i + 1, (j + 1) * nx_ + i) for j in range(ny_ - 1) for i in range(nx_ - 1)]; o = siatka(n, 'cloth', V, F, (1, 1, 1)); maluj(o, lambda v: np.where((np.sin(v[:, 1] * 24) > .1)[:, None], (.9, .9, .88), (.42, .42, .42)))
def parasolp(n):
    cyl(n, 'chrome', (.72, .73, .74), (0, 0, 0), (0, 0, 2.05), .017, 0, 10); V, F, m_, r_ = [(0, 0, 2.12)], [], 16, 4
    for j in range(1, r_ + 1):
        for i in range(m_): a = i * 2 * math.pi / m_; q = j / r_; V.append((1.05 * q * math.cos(a), 1.05 * q * math.sin(a), 2.12 - .36 * q ** 1.7 - (.035 * q if i % 2 else 0)))
    F = [(0, 1 + i, 1 + (i + 1) % m_) for i in range(m_)] + [(1 + (j - 1) * m_ + i, 1 + j * m_ + i, 1 + j * m_ + (i + 1) % m_, 1 + (j - 1) * m_ + (i + 1) % m_) for j in range(1, r_) for i in range(m_)]; o = siatka(n, 'cloth', V, F, (1, 1, 1)); o.data.attributes.new('ps', 'FLOAT', 'POINT'); maluj(o, lambda v: np.where((np.floor((np.arctan2(v[:, 1], v[:, 0]) + 9.6) / (math.pi / 4)).astype(int) % 2 == 0)[:, None], (.92, .92, .90), (.40, .40, .40)))
    for i in range(8): a = i * 2 * math.pi / 8; path(n, 'chrome', (.5, .5, .52), [(0, 0, 2.09), (.5 * math.cos(a), .5 * math.sin(a), 1.99), (1.03 * math.cos(a), 1.03 * math.sin(a), 1.755)], .005, 4)
def dostaw(n):
    """furgonetka 5,6 x 2,05 x 2,5 m bez znaku firmy, ładownia otwarta z tyłu, skrzydła drzwi jako osobne węzły"""
    TOP, KF, KR, RK = 2.46, 1.83, -1.62, .32; p = gladka([(-2.72, .42), (-2.76, .80), (-2.75, 1.6), (-2.68, 2.30), (-2.52, 2.44), (-1.5, 2.475), (.2, 2.47), (.95, 2.40), (1.30, 2.22), (1.72, 1.72), (2.02, 1.38), (2.20, 1.26), (2.55, 1.12), (2.74, .92), (2.80, .70), (2.80, .42), (2.66, .28), (1.5, .24), (-1.0, .24), (-2.55, .30)])
    h = .026; lo = (-1.12, -2.92, .12); G = grid(lo, (1.12, 2.96, 2.60), h); x, y, z = G[..., 0], G[..., 1], G[..., 2]; ax = np.abs(x); S = sdf2(p, y[0], z[0])
    def szer(y, z): w = 1.012 - .055 * np.clip((.60 - z) / .34, 0, 1) ** 2 - .105 * np.clip((z - 1.22) / 1.24, 0, 1) ** 1.5; w = w - .012 * np.exp(-((z - .98) / .05) ** 2) * (y < 1.5) - .010 * np.exp(-((z - .56) / .035) ** 2); w = w * (1 - .20 * np.clip((y - 1.75) / 1.05, 0, 1) ** 2.1); return w + sum(.024 * np.exp(-((np.hypot(y - k, z - RK) - .425) / .055) ** 2) * (z < 1.0) for k in (KF, KR))
    fr = (.26 * np.clip((ax - .25) / .75, 0, 1) ** 2.2 * (y > 1.0)) / h; YY = np.broadcast_to(np.arange(G.shape[1])[None, :, None], z.shape); ZZ = np.broadcast_to(np.arange(G.shape[2]) * 1., z.shape); from scipy.ndimage import map_coordinates
    S = map_coordinates(S, [np.clip(YY + fr, 0, G.shape[1] - 1), ZZ], order=1, mode='nearest'); f = -smin(-S, -(ax - szer(y, z)), .085); f0 = f.copy(); f = np.maximum(f, -np.maximum.reduce([ax - .845, y - .62, .66 - z, z - 2.28, -3. - y]))      # ładownia
    for k in (KF, KR): f = np.maximum(f, -np.maximum(np.hypot(y - k, z - RK) - .392, .70 - ax))
    f = np.maximum(f, -np.maximum.reduce([ax - .56, .60 - z, z - .80, 2.72 - .25 * (ax / .9) ** 2 - y]))
    def kl(v): c = np.ones((len(v), 3)) * .96; g_ = v[:, 2] < .30; w = (np.abs(v[:, 0]) < .86) & (v[:, 1] < .64) & (v[:, 1] > -2.70) & (v[:, 2] > .64) & (v[:, 2] < 2.30); c[w] = (.42, .40, .37); c[w & (v[:, 2] < .69)] = (.20, .13, .075); g_ |= np.minimum(np.hypot(v[:, 1] - KF, v[:, 2] - RK), np.hypot(v[:, 1] - KR, v[:, 2] - RK)) < .40; c[g_ & ~w] = .012; return c
    mesh_sdf(n, 'paint', f.astype(np.float32), lo, h, kl, .20)
    def lico(X, Z):
        J = np.arange(G.shape[1]); c = map_coordinates(f0, [np.full(len(J), (X - lo[0]) / h), J, np.full(len(J), (Z - lo[2]) / h)], order=1); j = np.where(c < 0)[0][-1]; return lo[1] + (j + c[j] / (c[j] - c[j + 1])) * h
    def lata(P, mat='lakb', kol=(.012, .014, .017), d=.004, bokiem=0, m=7):
        """płat na blasze: P to cztery rogi (y,z) na boku albo (x,z) z przodu"""
        P = np.array(P, float); V = []
        for j in range(m):
            for i in range(m):
                u, w = i / (m - 1), j / (m - 1); a, b = (P[0] * (1 - u) + P[1] * u) * (1 - w) + (P[3] * (1 - u) + P[2] * u) * w
                V.append((bokiem * (float(szer(np.array(a), np.array(b))) + d), a, b) if bokiem else (a, lico(a, b) + d, b))
        F = [(j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i) for j in range(m - 1) for i in range(m - 1)]; fl = bokiem < 0 or not bokiem; siatka(n, mat, V, [t[::-1] for t in F] if fl else F, kol)
    lata([(-.80, 1.40), (.80, 1.40), (.74, 2.12), (-.74, 2.12)], m=15)      # przednia szyba
    for s in (-1, 1):
        lata([(.66, 1.32), (1.62, 1.32), (1.28, 1.98), (.72, 2.02)], bokiem=s, m=11); lata([(1.66, 1.32), (1.88, 1.32), (1.72, 1.52), (1.68, 1.56)], bokiem=s, m=4)      # szyby drzwi
        lata([(-2.66, .50), (KR - .44, .50), (KR - .44, .62), (-2.66, .62)], 'leather', (.028, .028, .03), .012, s, 4); lata([(KR + .44, .50), (KF - .44, .50), (KF - .44, .62), (KR + .44, .62)], 'leather', (.028, .028, .03), .012, s, 8)      # listwy
        for q_ in ([(.56, .36), (.56, 2.12)], [(1.60, 1.22), (1.60, .80)], [(-.62, .66), (-.62, 2.14)]): path(n, 'leather', (.02, .02, .022), [(s * (float(szer(np.array(a), np.array(b))) + .001), a, b) for a, b in [tuple(np.array(q_[0]) * (1 - t) + np.array(q_[1]) * t) for t in np.linspace(0, 1, 7)]], .0045, 4)
        path(n, 'leather', (.025, .025, .027), [(s * (float(szer(np.array(a), np.array(1.18))) + .003), a, 1.18) for a in np.linspace(-.60, -2.6, 6)], .010, 5)
        for a in (.70, -.52): cube(n, 'leather', (.03, .03, .032), (s * (float(szer(np.array(a), np.array(1.10))) + .012), a, 1.10), (.026, .15, .035), .008)
        lata([(s * .52, .93), (s * .86, .90), (s * .90, 1.12), (s * .60, 1.17)] if s > 0 else [(-.86, .90), (-.52, .93), (-.60, 1.17), (-.90, 1.12)], 'szklo', (.62, .64, .66), .006, 0, 6)      # reflektory
        cube(n, 'leather', (.03, .03, .032), (s * 1.135, 1.42, 1.40), (.17, .09, .24), .03, (0, 0, s * .12)); cube(n, 'chrome', (.30, .34, .38), (s * 1.137, 1.372, 1.40), (.13, .006, .19), .004, (0, 0, s * .12)); cube(n, 'leather', (.03, .03, .032), (s * 1.02, 1.44, 1.32), (.12, .05, .05), .012)
        cube(n, 'szklo', (.60, .030, .02), (s * .955, -2.742, 1.20), (.095, .035, .42), .008); cube(n, 'szklo', (.62, .28, .03), (s * .955, -2.745, 1.33), (.085, .035, .10), .006)      # lampy tylne
        for k in (KF, KR): torus(n, 'rubber', CZ, (s * .885, k, RK), .252, .066, M=30, m=8); cyl(n, 'rubber', CZ, (s * .80, k, RK), (s * .945, k, RK), .300, .02, 30); cyl(n, 'chrome', (.52, .53, .54), (s * .93, k, RK), (s * .950, k, RK), .200, .012, 26); cyl(n, 'chrome', (.30, .31, .32), (s * .945, k, RK), (s * .962, k, RK), .070, .006, 16); [cyl(n, 'rubber', CZ, (s * .945, k + .145 * math.cos(a), RK + .145 * math.sin(a)), (s * .9525, k + .145 * math.cos(a), RK + .145 * math.sin(a)), .026, 0, 10) for a in np.arange(8) * math.pi / 4]
    lata([(-.92, .38), (.92, .38), (.90, .58), (-.90, .58)], 'leather', (.030, .030, .032), .014, 0, 9); lata([(-.50, .86), (.50, .86), (.48, 1.02), (-.48, 1.02)], 'leather', (.022, .022, .024), .008, 0, 7); cube(n, 'leather', (.03, .03, .032), (0, -2.80, .46), (1.86, .13, .20), .03)
    for z_ in (.90, .945, .99): path(n, 'chrome', (.30, .31, .33), [(a, lico(a, z_) + .012, z_) for a in np.linspace(-.46, .46, 7)], .006, 4)
    for s in (-1, 1): path(n, 'leather', CZ, [(s * .06, lico(.06, 1.36) + .012, 1.36), (s * .42, lico(.42, 1.42) + .014, 1.42), (s * .62, lico(.62, 1.46) + .012, 1.46)], .008, 4)
    cube(n, 'lakb', (.80, .80, .78), (0, lico(0, .50) + .025, .50), (.52, .012, .112), .003); od_ = [('tkan', (.50, .36, .21), (-.52, .10, .90), (.50, .60, .46)), ('tkan', (.46, .33, .19), (-.52, .14, 1.33), (.46, .52, .38)), ('tkan', (.52, .38, .23), (.50, .20, .86), (.52, .48, .40)), ('lakb', (.03, .18, .09), (.48, -.60, .82), (.40, .30, .28)), ('lakb', (.03, .18, .09), (.48, -.60, 1.12), (.40, .30, .28)), ('lakb', (.32, .04, .03), (-.50, -.70, .82), (.40, .30, .28)), ('tkan', (.48, .34, .20), (.02, .25, .92), (.44, .42, .50))]
    for m_, k_, c_, s_ in od_: cube(n, m_, k_, c_, s_, .012)
    for s, L_ in ((-1, 'L'), (1, 'P')):      # skrzydła drzwi, zawias na krawędzi nadwozia
        nn = f'{n}_d{L_}'; PIV[nn] = (s * .895, -2.735, 0); w = .885; c = -s * w / 2 + s * .895; cube(nn, 'paint', (.96, .96, .96), (c, -2.745, 1.46), (w, .055, 1.62), .020); cube(nn, 'lakb', (.012, .014, .017), (c, -2.776, 1.82), (w * .70, .008, .52), .004); cube(nn, 'leather', (.14, .14, .145), (c, -2.712, 1.40), (w * .84, .012, 1.40), .01); cube(nn, 'leather', (.03, .03, .032), (-s * w * .86 + s * .895, -2.785, 1.24), (.05, .028, .18), .008)
        for z_ in (.86, 1.45, 2.06): cube(nn, 'leather', (.03, .03, .032), (s * .905, -2.752, z_), (.045, .06, .09), .008)
def parasol(n):    # parasol w dłoni: rączka u dołu, osiem brytów ze zwisem między drutami
    cyl(n, 'chrome', (.55, .56, .58), (0, 0, .05), (0, 0, .94), .0055, 0, 8); path(n, 'tkan', (.16, .085, .04), [(0, 0, .07), (0, 0, -.05), (0, .012, -.085), (0, .040, -.095), (0, .058, -.075)], .0105, 9); V, F, M8, R5 = [(0, 0, .90)], [], 32, 8
    for j in range(1, R5 + 1):
        for i in range(M8): a, q = i * 2 * math.pi / M8, j / R5; k = abs(math.cos(4 * a)) ** .6; r = .56 * q * (1 - .055 * (1 - k) * q); V.append((r * math.cos(a), r * math.sin(a), .90 - .215 * q ** 2 - .022 * (1 - k) * q))
    F = [(0, 1 + i, 1 + (i + 1) % M8) for i in range(M8)] + [(1 + (j - 1) * M8 + i, 1 + j * M8 + i, 1 + j * M8 + (i + 1) % M8, 1 + (j - 1) * M8 + (i + 1) % M8) for j in range(1, R5) for i in range(M8)]; o = siatka(n, 'cloth', V, F, (.92, .92, .92)); cyl(n, 'chrome', (.5, .5, .52), (0, 0, .89), (0, 0, .955), .006, .002, 8)
    for i in range(8): a = i * math.pi / 4; path(n, 'chrome', (.45, .46, .48), [(.004 * math.cos(a), .004 * math.sin(a), .885), (.28 * math.cos(a), .28 * math.sin(a), .838), (.555 * math.cos(a), .555 * math.sin(a), .682)], .0022, 4); path(n, 'chrome', (.45, .46, .48), [(.006 * math.cos(a), .006 * math.sin(a), .60), (.28 * math.cos(a), .28 * math.sin(a), .834)], .0020, 4)
rob('parasol', parasol, 2.); rob('torba', torba, .6); rob('wedka', wedka, 1.2); rob('konewka', konewka, .6); rob('grabie', grabie, 1.0); rob('wozek', wozek); rob('recznik', recznik); rob('parasolp', parasolp); rob('dostaw', dostaw)
_t = _o[_o.index('# lżejsze wersje do cieni'):].replace('odwiert-mesh.json', 'mieszkancy-mesh.json').replace('odwiert-model.json', 'mieszkancy.json').replace("'odw{i}.png'", "'mie{i}.png'")
_a, _b2 = _t.index('W_ = ['), _t.index('\n', _t.index('W_ = [')); _t = _t[:_a] + "W_ = [((8, 7.0, 1.5), (8, 0, .92), 30, 1500, 520), ((0, 1.15, 1.66), (0, 0, 1.60), 50, 420, 460), ((4, 1.15, 1.66), (4, 0, 1.60), 50, 420, 460), ((8.3, 1.1, 1.66), (8, 0, 1.62), 50, 420, 460), ((12.5, 1.05, 1.66), (12, 0, 1.60), 50, 420, 460), ((16, 1.15, 1.66), (16, 0, 1.60), 50, 420, 460), ((56.5, 6.5, 2.2), (52, .2, 1.1), 34, 800, 520), ((48.0, -7., 2.4), (52, -.6, 1.1), 34, 800, 520), ((32, 9, 3), (32, 0, .8), 28, 1300, 480)]" + _t[_b2:]
exec(_t)
