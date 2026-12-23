"""Pływający pas startowy na Narwi: stalowe pontony, pokład z oznaczeniami 36/18 i wybiciem jak na lotniskowcu, oprawy świateł, PAPI, rękaw.
Użycie: python pas.py <fonty> <web/assets> <roboczy>. Bryły, farby i zapis siatek pochodzą z rekwizyty.py. Północny koniec (wybicie) to +Y."""
import sys
from pathlib import Path
_r = (Path(__file__).parent / "rekwizyty.py").read_text(); exec(_r[:_r.index("# ================= dron")])
TYL = None; OX = {'pas': 0.}
L, B, H, D, WYB, DWYB = 78., 9., .9, -.5, 1.3, 9.      # długość, szerokość, wysokość pokładu, zanurzenie, wysokość i długość wybicia
def pokl(v):      # poszycie przeciwpoślizgowe: ciemne płaty, spoiny modułów, ślady opon, sól i rdza przy krawędziach
    x, y = v[:, 0], v[:, 1]; c = farba((.060, .066, .072), .30, 5, 1.9, (.060, .040, .028))(v) * (.72 + .5 * szum(v * (2.2, .35, 1)))[:, None]
    m = np.abs((y + L / 2) % 6.5 - 3.25); sp = np.clip(1 - np.abs(m - 3.25) / .16, 0, 1); sl = sum(np.clip(1 - np.abs(x - a + .25 * np.sin(y * .11 + a * 5)) / w, 0, 1) * s for a, w, s in ((-.55, .28, .75), (.55, .28, .75), (0, .17, .45), (-1.5, .22, .3), (1.7, .20, .28))) * szum(v * (4, .16, 1)) * np.clip(1.25 - np.abs(y + 14) / 33, 0, 1)
    kr = np.clip((np.abs(x) - B / 2 + .8) / .8, 0, 1) * szum(v * 2.3 + 4); c = c * (1 - .75 * np.clip(sl, 0, 1))[:, None]; c = c * (1 - .55 * sp)[:, None] + np.array((.075, .034, .016)) * (.5 * sp * szum(v * 3))[:, None]; return c * (1 - .5 * kr)[:, None] + np.array((.085, .055, .038)) * (.6 * kr)[:, None]
def farbaPas(kol, z=0):      # zużyta farba drogowa: przetarcia odsłaniają poszycie
    return lambda v: (lambda q: np.array(kol) * (.62 + .5 * szum(v * 1.3 + z))[:, None] * (1 - q)[:, None] + pokl(v) * q[:, None])(np.clip((szum(v * (5, 1.4, 1) + z) * .6 + szum(v * 17 + z) * .4 - .56) * 6, 0, .9))
BIEL, ZOLT = (.62, .63, .60), (.62, .39, .02)
def znak(x0, y0, x1, y1, kol, z=0, sk=0.):      # prostokąt farby na siatce co ok. 18 cm; sk pochyla (szewrony)
    x0, x1 = min(x0, x1), max(x0, x1); nx, ny = max(1, round(abs(x1 - x0) / .18)), max(1, round(abs(y1 - y0) / .18)); V = [(x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny + sk * (x0 + (x1 - x0) * i / nx), H + .006) for j in range(ny + 1) for i in range(nx + 1)]
    return maluj(siatka('pas', 'lakb', V, [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)], (1, 1, 1)), farbaPas(kol, z))
CYF = {'1': [(1, 0, 2, 5), (.2, 4, 1, 5)], '8': [(0, 0, .8, 5), (2.2, 0, 3, 5), (.8, 0, 2.2, .8), (.8, 2.1, 2.2, 2.9), (.8, 4.2, 2.2, 5)], '3': [(2.2, 0, 3, 5), (0, 0, 2.2, .8), (.6, 2.1, 2.2, 2.9), (0, 4.2, 2.2, 5)], '6': [(0, 0, .8, 5), (2.2, 0, 3, 2.9), (.8, 0, 2.2, .8), (.8, 2.1, 2.2, 2.9), (.8, 4.2, 3, 5)]}
def numer(t, yc, obr):
    for k, c in enumerate(t):
        for x0, y0, x1, y1 in CYF[c]:
            u = .62; X0, X1 = [(x * u - .93 + (k - .5) * 2.35) * obr for x in (x0, x1)]; Y0, Y1 = [yc + (y - 2.5) * u * obr for y in (y0, y1)]; znak(min(X0, X1), min(Y0, Y1), max(X0, X1), max(Y0, Y1), BIEL, k * 3 + yc)
def pas(n):
    NX, NY = 50, 390; xs, ys = np.linspace(-B / 2 + .06, B / 2 - .06, NX + 1), np.linspace(-L / 2 + .06, L / 2 - .06, NY + 1); V = np.array([(x, y, H + .0035 * sin(x * 4 + y * 1.7)) for y in ys for x in xs])
    maluj(siatka(n, 'lakb', V, [(j * (NX + 1) + i, j * (NX + 1) + i + 1, (j + 1) * (NX + 1) + i + 1, (j + 1) * (NX + 1) + i) for j in range(NY) for i in range(NX)], (1, 1, 1)), pokl)
    for x in (-3.55, -2.75, -1.95, -1.15, .57, 1.37, 2.17, 2.97): znak(x, -L / 2 + 1.0, x + .58, -L / 2 + 4.6, BIEL, x); znak(x, L / 2 - 4.6, x + .58, L / 2 - 1.6, BIEL, x + 9)      # progi
    numer('36', -L / 2 + 7.3, 1); numer('18', L / 2 - 7.6, -1)
    for y in np.arange(-L / 2 + 10.6, L / 2 - 11, 4.2): znak(-.13, y, .13, y + 2.4, BIEL, y)
    for s in (-1, 1): znak(s * (B / 2 - .42), -L / 2 + .5, s * (B / 2 - .24), L / 2 - .5, BIEL, s); [znak(s * 1.5, -L / 2 + 13.5 + k * 6, s * 2.1, -L / 2 + 16.3 + k * 6, BIEL, k + s) for k in (0,)]
    for s in (-1, 1):
        for k in range(5): znak(s * .05, L / 2 - 1.35 + .0 * k, s * (B / 2 - .5), L / 2 - 1.05, ZOLT, k) if k == 0 else None
    # moduły: burty pontonów z wręgami, szczeliny między nimi i sworznie łączące
    BU = farba((.050, .085, .115), .42, 9, 1.7); DN = farba((.20, .042, .026), .5, 1)
    zp = [(D, .55), (-.18, .30), (.12, .12), (.42, .03), (H - .02, 0)]
    for k in range(12):
        y0, y1 = -L / 2 + k * 6.5 + .05, -L / 2 + (k + 1) * 6.5 - .05
        for s in (-1, 1):
            m = 27; V = [(s * (B / 2 - c - .014 * abs(sin((y0 + (y1 - y0) * j / (m - 1)) * pi / .65)) * (abs(z - .35) < .5)), y0 + (y1 - y0) * j / (m - 1), z) for z, c in zp for j in range(m)]; F = [(a * m + j, a * m + j + 1, (a + 1) * m + j + 1, (a + 1) * m + j)[::s] for a in range(len(zp) - 1) for j in range(m - 1)]; maluj(siatka(n, 'lakb', V, F, (1, 1, 1)), lambda v: np.where((v[:, 2] < .15)[:, None], DN(v) * (.4 + .4 * szum(v * 3))[:, None], BU(v)))
            for y in (y0, y1): cube(n, 'lakb', (.045, .048, .050), (s * (B / 2 + .04), y + (.05 if y == y1 else -.05), .52), (.14, .10, .30), .015); 
            cyl(n, 'chrome', (.30, .30, .31), (s * (B / 2 + .07), y0 - .05, .34), (s * (B / 2 + .07), y0 - .05, .72), .035, .006, 12)
            belk(n, 'rubber', (s * (B / 2 + .05), y0 + .30, .56), (s * (B / 2 + .05), y1 - .30, .56), .12, .18, (.018, .018, .019), 4, .025); cyl(n, 'lakb', (.055, .045, .040), (s * B / 2, y0, H - .05), (s * B / 2, y1, H - .05), .055, 0, 12)
            for u in (.28, .72): y = y0 + (y1 - y0) * u; torus(n, 'rubber', (.035, .035, .037), (s * (B / 2 + .20), y, .40), .26, .105, M=20, m=8); [path(n, 'lakb', (.10, .055, .03), [(s * (B / 2 + .05), y + t * .20, H - .02), (s * (B / 2 + .16), y + t * .15, H - .12), (s * (B / 2 + .20), y + t * .05, .68)], .013, 4) for t in (-1, 1)]
        for e, y in ((-1, y0), (1, y1)): V = [(-(B / 2 - c) + 2 * (B / 2 - c) * i / 8, y, z) for z, c in zp for i in range(9)]; maluj(siatka(n, 'lakb', V, [(a * 9 + i, a * 9 + i + 1, (a + 1) * 9 + i + 1, (a + 1) * 9 + i)[::-e] for a in range(len(zp) - 1) for i in range(8)], (1, 1, 1)), lambda v: BU(v) * .7)
    for y, s in ((-L / 2, -1), (L / 2, 1)): belk(n, 'lakb', (-B / 2, y, H - .10), (B / 2, y, H - .10), .10, .20, farba((.55, .34, .02), .35, 3), 24, .02); [cube(n, 'lakb', (.02, .02, .02), (x, y + s * .053, H - .10), (.30, .006, .19), .001, (0, .5, 0)) for x in np.arange(-B / 2 + .5, B / 2 - .3, .75)]
    # oprawy świateł krawędziowych i progowych: kołnierz, kloszyk, przewód w peszlu
    for s in (-1, 1):
        for k in range(13): y = -L / 2 + 2 + k * 6; x = s * (B / 2 - .13); tocz(n, 'lakb', (.42, .30, .03), [(.085, 0), (.085, .018), (.055, .030), (.050, .075), (.058, .082)], 18, (x, y, H)); tocz(n, 'szklo', (.9, .88, .75), [(.050, .080), (.052, .115), (.036, .145), (0, .155)], 16, (x, y, H)); [cyl(n, 'chrome', (.4, .4, .4), (x + .068 * cos(a), y + .068 * sin(a), H + .016), (x + .068 * cos(a), y + .068 * sin(a), H + .026), .008, 0, 6) for a in (0, 2.1, 4.2)]
        path(n, 'rubber', (.02, .02, .021), [(s * (B / 2 - .05), -L / 2 + .5 + j * 3, H + .012 + .006 * (j % 2)) for j in range(26)], .016, 8)
        for t in (-1, 1):
            x, y = s * (B / 2 - .22), t * (L / 2 - 5.2); cube(n, 'lakb', (.035, .036, .038), (x, y, H + .012), (.26, .62, .024), .006); [tocz(n, 'lakb', (.030, .031, .033), [(.082, .02), (.072, .04), (.070, .20), (.088, .235), (.090, .25), (.078, .272), (0, .278)], 20, (x, y + u, H)) for u in (-.17, .17)]; [torus(n, 'tkan', (.42, .33, .20), (x, y + .17, H + .075 + k * .036), .088, .018, 'Z', 14, 5) for k in range(3)]
    # PAPI: cztery skrzynki po lewej stronie progu 36, każda z trzema soczewkami
    for k in range(4): x = -(B / 2 + .42 + 0 * k); y = -L / 2 + 9.0 + k * .85; cube(n, 'lakb', (.50, .32, .03), (x, y, H + .10), (.46, .56, .20), .02); cube(n, 'lakb', (.03, .03, .032), (x, y - .285, H + .10), (.38, .02, .14), .006); [tocz(n, 'szklo', (.95, .90, .85), [(.045, 0), (.038, .018), (0, .028)][::-1], 14, (x + u, y - .30, H + .10), 'Y') for u in (-.12, 0, .12)]; [cyl(n, 'chrome', (.3, .3, .3), (x + u, y + w, H - .06), (x + u, y + w, H + .02), .018, 0, 8) for u in (-.17, .17) for w in (-.2, .2)]
    cube(n, 'lakb', (.055, .06, .065), (-(B / 2 + .40), -L / 2 + 10.27, H - .075), (.72, 3.5, .05), .01); [belk(n, 'lakb', (-B / 2, y, .45), (-(B / 2 + .7), y, H - .10), .06, .06, (.05, .055, .06)) for y in (-L / 2 + 8.9, -L / 2 + 10.3, -L / 2 + 11.7)]
    # rękaw wiatrowy na kratowym maszcie na wsporniku za burtą
    px, py = B / 2 + .55, -L / 2 + 14.; cube(n, 'lakb', (.055, .06, .065), (px - .2, py, H - .06), (.9, .8, .06), .01); T3 = [(px + .13 * cos(a), py + .13 * sin(a)) for a in (0, 2.094, 4.189)]; ZM = lambda v: np.where((np.floor(v[:, 2] / .62) % 2 < 1)[:, None], farba((.62, .13, .03), .15, 2)(v), farba((.60, .60, .58), .15, 2)(v))
    for a in range(3):
        q, w = T3[a], T3[(a + 1) % 3]; V = 14; maluj(path(n, 'lakb', (1, 1, 1), [(q[0], q[1], H - .03 + 4.4 * j / V) for j in range(V + 1)], .020, 5), ZM)
        for j in range(12): z = H + .1 + j * .36; path(n, 'lakb', (.42, .42, .41), [(q[0], q[1], z), ((q[0] + w[0]) / 2, (q[1] + w[1]) / 2, z + .18), (w[0], w[1], z + .36)], .007, 3)
    R = [(px, py + .20 + .30 * k, H + 4.32 - .012 * k ** 2.0, .24 - .013 * k) for k in range(9)]; m = 20; V = [(x + r * cos(2 * pi * j / m) * (1 - .02 * k), y, z + r * sin(2 * pi * j / m) * (1 - .035 * k) + .010 * sin(j * 1.9 + k * 2.3)) for k, (x, y, z, r) in enumerate(R) for j in range(m)]; F = [(k * m + j, k * m + (j + 1) % m, (k + 1) * m + (j + 1) % m, (k + 1) * m + j) for k in range(8) for j in range(m)]; V2 = [tuple(v) for v in V]; F2 = [f[::-1] for f in F]
    for ff in (F, F2): maluj(siatka(n, 'tkan', V2, ff, (1, 1, 1)), lambda v: np.where((np.floor((v[:, 1] - py - .20) / .60 + 1e-3) % 2 < 1)[:, None], np.array((.70, .16, .02)), np.array((.66, .66, .62))) * (.75 + .3 * szum(v * 7))[:, None])
    torus(n, 'chrome', (.4, .4, .42), (px, py + .20, H + 4.32), .245, .012, 'Y', 24, 6); cyl(n, 'chrome', (.4, .4, .42), (px, py, H + 4.30), (px, py, H + 4.62), .016, .002, 10); path(n, 'chrome', (.4, .4, .42), [(px, py, H + 4.55), (px, py + .12, H + 4.56), (px, py + .20, H + 4.55)], .010, 4); tocz(n, 'szklo', (1, .10, .05), [(.05, 0), (.055, .05), (.035, .09), (0, .10)], 14, (px, py, H + 4.62))
    # wybicie na północnym końcu: pokład wznosi się łukiem, dno pontonów zostaje w wodzie
    for o in WSZ:
        v = wsp(o.data); s = np.clip((v[:, 1] - (L / 2 - DWYB)) / DWYB, 0, 1.02); v[:, 2] += WYB * s * s * np.clip((v[:, 2] - D) / (H - D), 0, 1); o.data.vertices.foreach_set('co', v.ravel()); o.data.update()
rob('pas', pas, .8)
_k = _r[_r.index('# lżejsze wersje do oglądania z daleka'):].replace("('barka', 'rampa', 'rampa2')", "('pas',)").replace("('barka', 'rampa', 'rampa2', 'boja')", "('pas',)").replace("'rekwizyty-mesh.json'", "'pas-mesh.json'").replace("'rekwizyty.json'", "'pas.json'").replace("(0, 60, 0)", "(0, 90, 0)"); exec(_k)
