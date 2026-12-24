# Duża wiertnica: 22-kołowe podwozie podniesione na podnośnikach i stalowych podporach, podwiertnia ze schodami, wieża 46 m. Wykonywane przez odwiert_model.py.
# Układ: otwór w (0, MY), przód ciężarówki +Y. Wysokości ciężarówki liczone od spodu kół, LIFT = o ile stoi nad ziemią.
MY, MZ, LIFT, EXT = -5.15, 46., 2.75, 7.35; FL = LIFT + HB + .42; yc = MY + 1.35; CZE, BIA = (.62, .035, .02), (.78, .78, .76); BLK = (.30, .31, .32)
def grupa(fn, M):
    od = len(WSZ); fn()
    for o in WSZ[od:]: o.data.transform(M)
def rm(n, kol, a, b, r, k=8, d=.45, z=0, rdza=.18, mat='paint'): return maluj(gest(rur(n, mat, (1, 1, 1), a, b, r, k), d), brud(kol, rdza, z or a[2] * 1.7 + a[0]))
def barierka(n, pts, kol=ZOL, h=1.10, st=1.5):
    """barierka z dwoma poprzeczkami i bortnicą wzdłuż łamanej"""
    for a, b in zip(pts, pts[1:]):
        a, b = np.array(a, float), np.array(b, float); m = max(1, round(np.linalg.norm(b - a) / st))
        for i in range(m + 1): p = a + (b - a) * i / m; rur(n, 'paint', kol, p, p + (0, 0, h), .021, 8)
    for zz in (h * .5, h): [rur(n, 'paint', kol, np.array(a) + (0, 0, zz), np.array(b) + (0, 0, zz), .020, 8) for a, b in zip(pts, pts[1:])]
    for a, b in zip(pts, pts[1:]): belk(n, 'paint', np.array(a, float) + (0, 0, .075), np.array(b, float) + (0, 0, .075), .012, .14, brud(kol, .15, a[0]), 3, .002)
def schody(n, a, b, w, kol=ZOL):
    """schody z krat między a (dół) i b (góra); w = wektor szerokości"""
    a, b, w = (np.array(q, float) for q in (a, b, w)); m = round((b[2] - a[2]) / .215); d = (b - a); d[2] = 0; d /= np.linalg.norm(d)
    for s in (-.5, .5): belk(n, 'paint', a + w * s, b + w * s, .05, .20, brud(kol, .2, s), 8, .006)
    for i in range(1, m): p = a + (b - a) * i / m; belk(n, 'chrome', p - w * .47, p + w * .47, .24, .035, (.30, .30, .29), 1, .004); belk(n, 'chrome', p - w * .47 + d * -.11 + (0, 0, .004), p + w * .47 + d * -.11 + (0, 0, .004), .025, .04, (.62, .50, .10), 1, .003)
    for s in (-.5, .5):
        for zz in (.55, 1.02): rur(n, 'paint', kol, a + w * s + (0, 0, zz), b + w * s + (0, 0, zz), .020, 8)
        for i in range(0, m + 1, 4): p = a + (b - a) * i / m + w * s; rur(n, 'paint', kol, p, p + (0, 0, 1.02), .020, 8)
def dwuteownik(n, a, b, h, w, kol, gora=(0, 0, 1), mat='lakb'):
    a, b = np.array(a, float), np.array(b, float); g = np.array(gora, float); f = brud(kol, .28, a[0] + a[1], .6); t = h * .09
    for s in (-1, 1): belk(n, mat, a + g * s * (h / 2 - t / 2), b + g * s * (h / 2 - t / 2), w, t, f, 6, .003, gora)
    belk(n, mat, a, b, w * .09, h - t * 2, f, 6, .002, gora)
def kozio(n, y, top, rx=.95, dy=.34):
    """stalowa podpora: płyta betonowa, cztery słupy, stężenia, głowica z podkładkami drewnianymi pod ramą"""
    for s in (-1, 1): belk(n, 'cloth', (s * rx, y - .75, .09), (s * rx, y + .75, .09), .95, .18, lambda v: np.array((.44, .43, .40)) * (.72 + .45 * szum(v * 6))[:, None], 6, .02); pud(n, 'lakb', STAL, (s * rx, y, .20), (.52, 1.05, .04), .004, rdza=.4)
    zg = top - .30
    for s in (-1, 1):
        for t in (-1, 1): dwuteownik(n, (s * rx, y + t * dy, .22), (s * rx, y + t * dy, zg), .17, .17, (.10, .24, .50), (0, 1, 0))
        rm(n, (.10, .24, .50), (s * rx, y - dy, .45), (s * rx, y + dy, zg - .25), .028, mat='lakb'); rm(n, (.10, .24, .50), (s * rx, y + dy, .45), (s * rx, y - dy, zg - .25), .028, mat='lakb')
    for t in (-1, 1): rm(n, (.10, .24, .50), (-rx, y + t * dy, .4), (rx, y + t * dy, zg - .15), .034, mat='lakb'); rm(n, (.10, .24, .50), (rx, y + t * dy, .4), (-rx, y + t * dy, zg - .15), .034, mat='lakb'); dwuteownik(n, (-rx - .25, y + t * .16, zg + .10), (rx + .25, y + t * .16, zg + .10), .20, .15, (.10, .24, .50))
    for s in (-1, 1): [belk(n, 'tkan', (s * .42 - .22, y + d, zg + .255), (s * .42 + .22, y + d, zg + .255), .17, .10, drewno((.30, .19, .10), y + d + s), 3, .008) for d in (-.19, 0, .19)]; naklejka(n, (s * (rx + .09), y, 1.45), s, 0, .16)
def podwozie(n):
    """22 koła: trzy osie kierowane z przodu, cztery osie bliźniacze z tyłu"""
    for s in (-1, 1): dwuteownik(n, (s * .43, -4.55, .88), (s * .43, 12.25, .88), .30, .13, GRAF); [sruby(n, [(s * .505, y, z_) for z_ in (.80, .96)], 'X', .013) for y in np.arange(-4.2, 12., .55)]
    for y in np.arange(-4.4, 12.3, 1.18): pud(n, 'lakb', GRAF, (0, y, .86), (.80, .10, .20), .008, rdza=.25, d=.4)
    PRZ, TYL_ = [K1 + EXT, K1 + EXT - 1.45, K1 + EXT - 2.90], [1.30, -.14, -1.58, -3.02]
    for y in PRZ:
        for s in (-1, 1): kolo(n, s * 1.03, y, s=s); rur(n, 'lakb', GRAF, (s * .3, y, .5), (s * .95, y, .52), .065); rur(n, 'chrome', (.5, .5, .52), (s * .30, y - .30, .62), (s * .82, y - .22, .50), .022, 8)
        belk(n, 'lakb', (-.8, y, .46), (.8, y, .46), .13, .15, GRAF, 2)
    for y in TYL_:
        for s in (-1, 1): kolo(n, s * 1.05, y, s=s); kolo(n, s * .73, y, bl=True); cyl(n, 'lakb', (.10, .10, .11), (s * .50, y - .28, .60), (s * .50, y - .08, .60), .085, .012, 16)
        rur(n, 'lakb', GRAF, (-.7, y, .52), (.7, y, .52), .09, 14); bm(n, 'lakb', GRAF, lambda y=y: O.primitive_uv_sphere_add(segments=18, ring_count=12, radius=.25, location=(0, y, .52))); rur(n, 'lakb', STAL, (0, y + .22, .56), (0, y + 1.24, .58), .055, 12)
    for y in PRZ[1:] + TYL_:      # resory piórowe i błotniki
        for s in (-1, 1):
            for k in range(5): path(n, 'lakb', (.05, .045, .04), [(s * .43, y - .60 + k * .09, .70 - k * .012), (s * .43, y, .60 - k * .017), (s * .43, y + .60 - k * .09, .70 - k * .012)], .016, 4)
            c, w0, w1 = (1.03, .84, 1.22) if y in PRZ else (0, .56, 1.24); A = np.linspace(.16, pi - .16, 11); siatka(n, 'lakb', [(s * x, y + .67 * cos(a), .52 + .655 * sin(a)) for a in A for x in (w0, w1)], [((i * 2, i * 2 + 1, i * 2 + 3, i * 2 + 2) if s > 0 else (i * 2, i * 2 + 2, i * 2 + 3, i * 2 + 1)) for i in range(10)], (.045, .045, .048)); path(n, 'rubber', CZ, [(s * w1, y + .67 * cos(a), .52 + .655 * sin(a)) for a in A], .014)
    for s in (-1, 1): cube(n, 'rubber', (.02, .02, .021), (s * .90, -3.78, .52), (.62, .02, .62), .004); cube(n, 'lakb', (.75, .74, .70), (s * .90, -3.792, .42), (.34, .004, .10), .001)      # chlapacze
    rur(n, 'lakb', STAL, (0, 1.4, .60), (0, 9.4, .74), .06, 14); [cyl(n, 'chrome', (.3, .29, .28), (0, y, .62 + (y - 1.4) * .0175), (0, y + .16, .62 + (y - 1.4) * .0175), .10, .01, 14) for y in (3.4, 5.6, 7.6)]
    # między osiami: zbiorniki paliwa, powietrza, skrzynie narzędziowe, akumulatory
    for s, y0 in ((-1, 6.55), (1, 6.55)):
        tocz(n, 'chrome', (.46, .47, .48), [(.0, -.80), (.29, -.80), (.31, -.77), (.31, .77), (.29, .80), (.0, .80)], 28, (s * .98, y0, .70), 'Y'); [cyl(n, 'lakb', GRAF, (s * .98, y0 + d - .03, .70), (s * .98, y0 + d + .03, .70), .318, 0, 28) for d in (-.5, .0, .5)]; rur(n, 'lakb', CZ, (s * .98, y0 + .62, .98), (s * .98, y0 + .62, 1.04), .06, 14)
    for s, y0, l_ in ((-1, 5.0, 1.25), (1, 5.0, 1.25), (-1, 3.62, 1.1), (1, 3.62, 1.1), (1, 2.55, .7), (-1, 2.55, .7)):
        pud(n, 'lakb', STAL if y0 > 3 else GRAF, (s * .98, y0, .70), (.52, l_, .56), .018, d=.22); cube(n, 'lakb', (.05, .05, .05), (s * 1.243, y0, .70), (.004, l_ * .92, .50), 0); pud(n, 'lakb', STAL if y0 > 3 else GRAF, (s * 1.246, y0, .70), (.012, l_ * .90, .47), .004, d=.25); [cube(n, 'chrome', CHR, (s * 1.258, y0 + d * l_ * .3, .88), (.016, .11, .035), .005) for d in (-1, 1)]; [cyl(n, 'chrome', (.3, .3, .3), (s * 1.25, y0 + d * l_ * .36, .455), (s * 1.25, y0 + d * l_ * .36 + .08, .455), .012, 0, 6) for d in (-1, 1)]
    naklejka(n, (1.2545, 2.55, .62), 1, 0, .17); naklejka(n, (-1.2545, 2.55, .62), -1, 0, .17)
    for i in range(4): cyl(n, 'lakb', (.12, .12, .13), (-.12 + .08 * (i % 2), 3.0 + i * 1.05, .62), (-.12 + .08 * (i % 2), 3.75 + i * 1.05, .62), .11, .02, 16)
    for k in range(5): waz(n, [(.22 + k * .035, 11.4, .92), (.20 + k * .03, 8, .98 - .02 * k), (.24 + k * .03, 4, .95), (.2 + k * .03, -.5, 1.0 - .02 * k), (.25 + k * .03, -4.2, .94)], .010 + .003 * (k % 2), k=4, okucia=False)
    # pokład i jego krawędź
    pud(n, 'lakb', STAL, (0, 2.80, HB - .045), (2.50, 14.6, .09), .01, rdza=.32, d=.24); [pud(n, 'lakb', GRAF, (s * 1.23, 2.80, HB - .10), (.07, 14.6, .20), .01, rdza=.3, d=.4) for s in (-1, 1)]
    for s in (-1, 1):
        for i, y_ in enumerate(np.arange(-4.2, 10., .62)): cube(n, 'lakb', (.62, .02, .015) if i % 2 else (.80, .80, .78), (s * 1.268, y_, HB - .10), (.004, .30, .055), 0)
        [cube(n, 'szklo', (.75, .30, .02), (s * 1.272, y_, HB - .17), (.014, .10, .04), .004) for y_ in np.arange(-3.9, 10, 2.3)]
        barierka(n, [(s * 1.20, -2.6, HB), (s * 1.20, 3.35, HB)], h=1.0) if s < 0 else None
        for y0 in (3.42, 9.25):      # drabinki na pokład
            for d in (-.2, .2): rur(n, 'chrome', (.45, .45, .46), (s * 1.30, y0 + d, .35), (s * 1.30, y0 + d, HB + .02), .016, 8)
            for k in range(3): rur(n, 'chrome', (.45, .45, .46), (s * 1.30, y0 - .2, .42 + k * .26), (s * 1.30, y0 + .2, .42 + k * .26), .014, 8)
def wyciag(n):
    """wyciąg wiertniczy: bęben z liną, hamulce tarczowe, osłony, silniki; koła zapasowe i podpora masztu za kabiną"""
    y, z = 2.35, HB + .78; cyl(n, 'lakb', GRAF, (-.72, y, z), (.72, y, z), .30, 0, 32)
    for i in range(37): torus(n, 'chrome', (.27, .26, .24) if i % 2 else (.22, .21, .19), (-.66 + i * .0367, y, z), .33 + .016 * (i % 2), .018, M=36, m=6)
    for s in (-1, 1): cyl(n, 'paint', ZOL, (s * .74, y, z), (s * .78, y, z), .56, .008, 40); cyl(n, 'chrome', (.40, .39, .37), (s * .84, y, z), (s * .87, y, z), .60, .004, 48); pud(n, 'paint', (.62, .04, .02), (s * .855, y + .50, z + .20), (.16, .24, .30), .02); pud(n, 'lakb', ZOL, (s * .97, y, HB + .42), (.10, 1.05, .84), .015); cyl(n, 'chrome', (.3, .3, .3), (s * .9, y, z), (s * 1.08, y, z), .12, .01, 20); sruby(n, [(s * 1.03, y + .36 * cos(a), HB + .45 + .32 * sin(a)) for a in np.arange(0, 6.2, .785)], 'X', .016)
    cyl(n, 'lakb', (.05, .16, .34), (.15, y + .92, HB + .42), (.95, y + .92, HB + .42), .27, .03, 26); [cyl(n, 'lakb', (.05, .16, .34), (.2 + i * .07, y + .92, HB + .42), (.215 + i * .07, y + .92, HB + .42), .295, 0, 26) for i in range(10)]; pud(n, 'lakb', (.05, .16, .34), (-.35, y + .92, HB + .40), (.72, .56, .62), .05); pud(n, 'paint', ZOL, (-.98, y + .5, HB + .62), (.09, 1.35, .85), .03)
    A = np.linspace(-.2, pi + .15, 13); siatka(n, 'paint', [(x_, y + .68 * cos(a), z + .68 * sin(a)) for a in A for x_ in (-.70, .70)], [(i * 2, i * 2 + 2, i * 2 + 3, i * 2 + 1) for i in range(5, 12)], ZOL)
    path(n + '_maszt', 'chrome', (.24, .23, .22), [(.1, y - .30, LIFT + z + .15), (.1, -1.6, LIFT + 9.), (.1, yc + .9, MZ - 1.2), (.1, yc + .55, MZ + .2)], .014)
    for s in (-1, 1): rm(n, ZOL, (s * .55, 9.75, HB), (s * .55, 9.75, 3.42), .06, 10); rm(n, ZOL, (s * .55, 9.2, HB), (s * .55, 9.75, 2.5), .04)
    belk(n, 'paint', (-.95, 9.75, 3.46), (.95, 9.75, 3.46), .16, .14, brud(ZOL, .2), 4); [pud(n, 'rubber', CZ, (s * .75, 9.75, 3.60), (.22, .20, .14), .03, rdza=0) for s in (-1, 1)]
    for s in (-1, 1): grupa(lambda: kolo(n, 0, 0, s=1), Matrix.Translation((s * .62, 9.12, HB + .20)) @ Matrix.Rotation(pi / 2, 4, 'Y') @ Matrix.Translation((0, 0, -.52))) if s > 0 else None
    pud(n, 'lakb', (.36, .37, .38), (-.72, 9.15, HB + .45), (.8, .5, .85), .02, rdza=.08); naklejka(n, (-1.1225, 9.15, HB + .45), -1, 1, .14)
def podnosniki(n):
    """własne podnośniki: belki wysuwane, siłowniki i stosy podkładów, na których stoją"""
    for y in (9.55, 4.32, -4.02):
        for s in (-1, 1):
            x = s * 1.98; zt = LIFT + .98; pud(n, 'lakb', STAL, (s * 1.35, y, zt), (1.1, .24, .26), .015, rdza=.2); pud(n, 'lakb', ZOL, (s * 1.86, y, zt), (.30, .20, .21), .01); [cube(n, 'lakb', CZ, (s * (1.76 + i * .08), y - .101, zt), (.03, .004, .21), 0, (0, .5, 0)) for i in range(3)]
            rur(n, 'lakb', BLK, (x, y, LIFT + .20), (x, y, LIFT + 1.72), .125, 22); cyl(n, 'lakb', BLK, (x, y, LIFT + 1.70), (x, y, LIFT + 1.78), .145, .012, 22); cyl(n, 'chrome', (.4, .4, .4), (x, y, LIFT + .14), (x, y, LIFT + .22), .14, .01, 22); zp_ = 1.92; rur(n, 'chrome', (.78, .79, .80), (x, y, zp_ + .14), (x, y, LIFT + .2), .085, 20); cyl(n, 'paint', ZOL, (x, y, zp_), (x, y, zp_ + .06), .32, .01, 28); cyl(n, 'paint', ZOL, (x, y, zp_ + .06), (x, y, zp_ + .20), .20, .02, 24, .10)
            for d in (-.05, .05): waz(n, [(x - s * .1, y + d, LIFT + 1.5), (x - s * .32, y + d, LIFT + 1.45), (x - s * .75, y + d, LIFT + 1.12)], .013)
            k = 0; z = .10
            while z < zp_ - .02:      # klatka z krawędziaków na przemian
                for d in (-.36, -.12, .12, .36) if k else np.linspace(-.42, .42, 5):
                    a, b = ((x + d, y - .52, z), (x + d, y + .52, z)) if k % 2 else ((x - .52, y + d, z), (x + .52, y + d, z)); b_ = h1(x, y, z + d) * .05 - .025; belk(n, 'tkan', np.array(a) + ((0, b_, 0) if k % 2 else (b_, 0, 0)), np.array(b) + ((0, b_, 0) if k % 2 else (b_, 0, 0)), .19, .178, drewno([(.30, .19, .10), (.25, .17, .10), (.34, .23, .13)][int(h1(d, z, x) * 3) % 3], z + d * 3 + y), 3, .012)
                k += 1; z += .182
            belk(n, 'lakb', (x - .5, y, zp_ - .02), (x + .5, y, zp_ - .02), .9, .035, brud(STAL, .4), 4, .003)
def podwiertnia(n):
    """pomost wiertniczy na wysokości pokładu: konstrukcja, głowica przeciwerupcyjna, stół, schody, pochylnia, kabina wiertacza"""
    X, Y0, Y1 = 3.05, MY - 3.35, MY + .42; c1 = (.10, .24, .50)
    for s in (-1, 1):
        for y in (Y0 + .15, Y1 - .15):
            belk(n, 'cloth', (s * (X - .15) - .55, y, .08), (s * (X - .15) + .55, y, .08), 1.0, .16, lambda v: np.array((.44, .43, .40)) * (.72 + .45 * szum(v * 6))[:, None], 6, .02); dwuteownik(n, (s * (X - .15), y, .16), (s * (X - .15), y, FL - .34), .24, .24, c1, (1, 0, 0)); pud(n, 'lakb', STAL, (s * (X - .15), y, .19), (.42, .42, .04), .004); naklejka(n, (s * (X - .02), y, 1.5), s, 0, .17)
        rm(n, c1, (s * (X - .15), Y0 + .15, .4), (s * (X - .15), Y1 - .15, FL - .6), .05, 10, mat='lakb'); rm(n, c1, (s * (X - .15), Y1 - .15, .4), (s * (X - .15), Y0 + .15, FL - .6), .05, 10, mat='lakb'); rm(n, c1, (s * (X - .15), Y0 + .15, 2.1), (s * (X - .15), Y1 - .15, 2.1), .04, 10, mat='lakb')
        dwuteownik(n, (s * (X - .15), Y0, FL - .20), (s * (X - .15), Y1, FL - .20), .30, .18, c1); dwuteownik(n, (s * .62, Y0, FL - .20), (s * .62, Y1, FL - .20), .30, .18, c1)
    for y in (Y0 + .1, MY - .55, MY + .30): dwuteownik(n, (-X, y, FL - .20), (X, y, FL - .20), .28, .16, c1)
    for x0, x1, y0, y1 in ((-X, -.42, Y0, Y1), (.42, X, Y0, Y1), (-.42, .42, Y0, MY - .42), (-.42, .42, MY + .40, Y1)):      # blacha ryflowana z łezkami
        o = pud(n, 'lakb', (.20, .205, .21), ((x0 + x1) / 2, (y0 + y1) / 2, FL - .025), (x1 - x0, y1 - y0, .05), .004, rdza=.35, dol=FL + .2, d=.16)
        for i, xx in enumerate(np.arange(x0 + .08, x1 - .05, .17)):
            for j, yy in enumerate(np.arange(y0 + .08, y1 - .05, .17)):
                if (i + j) % 2 == 0: cube(n, 'chrome', (.26, .26, .26), (xx, yy, FL + .002), (.075, .018, .008), 0, (0, 0, .78 if i % 2 else -.78))
    for s in (-1, 1): cube(n, 'lakb', ZOL, (s * .75, MY, FL + .003), (.05, 1.6, .004), 0); cube(n, 'lakb', ZOL, (0, MY + s * .8, FL + .003), (1.5, .05, .004), 0)
    pud(n, 'lakb', (.42, .03, .02), (0, MY, FL + .02), (.98, .92, .16), .02, rdza=.2); tocz(n, 'chrome', (.24, .23, .22), [(.09, 0), (.36, 0), (.37, .03), (.37, .08), (.30, .11), (.09, .11)], 36, (0, MY, FL + .09)); [cube(n, 'chrome', (.34, .33, .31), (.17 * cos(a), MY + .17 * sin(a), FL + .25), (.09, .10, .14), .012, (0, .25, a)) for a in (0, 2.1, 4.2)]; [path(n, 'chrome', (.4, .4, .4), [(.17 * cos(a), MY + .17 * sin(a), FL + .30), (.24 * cos(a), MY + .24 * sin(a), FL + .55), (.30 * cos(a + .3), MY + .30 * sin(a + .3), FL + .55), (.20 * cos(a + .5), MY + .20 * sin(a + .5), FL + .32)], .012) for a in (0, 2.1, 4.2)]
    # głowica przeciwerupcyjna pod pomostem
    tocz(n, 'lakb', (.52, .04, .025), [(.12, -.55), (.21, -.55), (.21, .30), (.36, .32), (.36, .42), (.24, .44), (.24, .62), (.36, .64), (.36, .74), (.27, .76), (.27, .90), (.42, 1.0), (.47, 1.25), (.47, 1.62), (.40, 1.80), (.28, 1.86), (.28, 1.96), (.36, 1.98), (.36, 2.08), (.24, 2.10), (.24, 2.24), (.36, 2.26), (.36, 2.36), (.30, 2.38), (.30, 3.05), (.42, 3.08), (.42, 3.62), (.12, 3.62)], 34, (0, MY, .25))
    for z in (.62, .94, 2.28, 2.56): [cyl(n, 'chrome', (.32, .31, .30), (.315 * cos(a), MY + .315 * sin(a), z - .09), (.315 * cos(a), MY + .315 * sin(a), z + .09), .020, 0, 6) for a in np.arange(0, 6.28, .5236)]
    for z in (1.18,): pud(n, 'lakb', (.52, .04, .025), (0, MY, z), (1.75, .52, .40), .05, rdza=.12); [cyl(n, 'chrome', (.5, .5, .5), (s * .88, MY, z), (s * 1.12, MY, z), .15, .012, 22) for s in (-1, 1)]; [sruby(n, [(s * .885, MY + .20 * cos(a), z + .15 * sin(a)) for a in np.arange(.4, 6.2, .785)], 'X', .018) for s in (-1, 1)]
    rur(n, 'lakb', (.20, .30, .55), (.28, MY, 2.80), (2.2, MY - .3, 2.62), .11, 18); path(n, 'lakb', (.20, .30, .55), [(2.15, MY - .3, 2.63), (3.6, MY - .5, 2.45), (4.6, MY - .55, 1.4), (4.9, MY - .5, .25)], .11, 8)      # rura płuczki do zbiorników
    for i, k in enumerate(((.5, .03, .02), CZ, (.05, .12, .3), CZ)): waz(n, [(-.95 + i * .04, MY - .28, 1.18 + .05 * i), (-1.5, MY - .6 - .1 * i, .7), (-2.1, MY - .9 - .12 * i, .14), (-3.4, MY - 1.1 - .1 * i, .12), (-4.6, MY - .6 - .12 * i, .12)], .022, k)
    pud(n, 'lakb', (.50, .04, .025), (-5.1, MY - .8, .62), (.85, 1.5, .9), .02, rdza=.1); [cyl(n, 'lakb', ZOL, (-5.1 + d, MY - 1.35 + i * .28, 1.07), (-5.1 + d, MY - 1.35 + i * .28, 1.95), .105, .05, 16) for i in range(5) for d in (-.16, .16)]; pud(n, 'lakb', STAL, (-5.1, MY - .8, .10), (1.1, 1.8, .16), .01)      # akumulatory ciśnienia
    # barierki, schody, pochylnia
    ys0, ys1 = MY - 1.75, MY - .85; barierka(n, [(-X, ys0, FL), (-X, Y0, FL), (-.75, Y0, FL)]); barierka(n, [(.75, Y0, FL), (X, Y0, FL)]); barierka(n, [(-X, Y1, FL), (-X, ys1, FL)]); barierka(n, [(X, MY - .9, FL), (X, Y1, FL)]); [barierka(n, [(s * X, Y1, FL), (s * 1.35, Y1, FL)]) for s in (-1, 1)]
    schody(n, (-X - 4.15, (ys0 + ys1) / 2, .02), (-X, (ys0 + ys1) / 2, FL), (0, ys1 - ys0, 0)); belk(n, 'cloth', (-X - 4.6, (ys0 + ys1) / 2, .04), (-X - 3.6, (ys0 + ys1) / 2, .04), 1.2, .10, (.42, .41, .38), 2, .02)
    a, b = np.array((0, Y0 - 4.6, .30)), np.array((0, Y0, FL)); belk(n, 'lakb', a, b, 1.35, .05, brud((.24, .25, .26), .35), 10, .004)
    for s in (-1, 1): belk(n, 'paint', a + (s * .69, 0, .06), b + (s * .69, 0, .06), .07, .22, brud(ZOL, .25, s), 8, .006); rm(n, ZOL, (s * .55, Y0 - 2.3, .05), (s * .55, Y0 - 2.3, 2.2), .05, 10)
    d = (b - a) / np.linalg.norm(b - a); [rur(n, 'chrome', (.20, .185, .17), a + d * .3 + (x, 0, .10), a + d * 5.6 + (x, 0, .10), .062, 14) for x in (-.16, .02)]; [cyl(n, 'chrome', (.32, .31, .29), a + d * 5.45 + (x, 0, .10), a + d * 5.75 + (x, 0, .10), .078, .006, 14) for x in (-.16, .02)]
    # kabina wiertacza obok pomostu
    kx0, kx1, ky0, ky1, zk = X + .04, X + 1.72, MY - 3.3, MY - .95, FL - .10
    for x in (kx1 - .1,): [dwuteownik(n, (x, y, .05), (x, y, zk), .16, .16, c1, (1, 0, 0)) for y in (ky0 + .12, ky1 - .12)]
    BB = (.66, .67, .66); pud(n, 'lakb', GRAF, ((kx0 + kx1) / 2, (ky0 + ky1) / 2, zk + .05), (kx1 - kx0, ky1 - ky0, .12), .01); pud(n, 'paint', BB, ((kx0 + kx1) / 2, (ky0 + ky1) / 2, zk + 2.42), (kx1 - kx0 + .24, ky1 - ky0 + .24, .10), .03, dol=0, d=.3)
    pud(n, 'paint', BB, (kx1 - .03, (ky0 + ky1) / 2, zk + 1.24), (.06, ky1 - ky0, 2.28), .01, dol=0); [pud(n, 'paint', BB, ((kx0 + kx1) / 2, y, zk + 1.24), (kx1 - kx0, .06, 2.28), .01, dol=0) for y in (ky0 + .03, ky1 - .03)]; pud(n, 'paint', BB, (kx0 + .03, (ky0 + ky1) / 2, zk + .55), (.06, ky1 - ky0, .95), .01, dol=0); pud(n, 'paint', BB, (kx0 + .03, (ky0 + ky1) / 2, zk + 2.24), (.06, ky1 - ky0, .32), .01, dol=0)
    for i in range(12): cube(n, 'paint', tuple(v * .82 for v in BB), (kx1 + .012, ky0 + .15 + i * .188, zk + 1.24), (.022, .05, 2.2), .004)
    siatka(n, 'szklo', [(kx0 + .03, ky0 + .06, zk + 1.02), (kx0 + .03, ky1 - .06, zk + 1.02), (kx0 + .03, ky1 - .06, zk + 2.10), (kx0 + .03, ky0 + .06, zk + 2.10)], [(3, 2, 1, 0)], (.02, .026, .03)); [rur(n, 'lakb', CZ, (kx0 + .02, y, zk + 1.0), (kx0 + .02, y, zk + 2.1), .022, 6) for y in np.linspace(ky0 + .06, ky1 - .06, 4)]; siatka(n, 'szklo', [(kx0 + .35, ky1 + .004, zk + 1.05), (kx1 - .35, ky1 + .004, zk + 1.05), (kx1 - .35, ky1 + .004, zk + 1.95), (kx0 + .35, ky1 + .004, zk + 1.95)], [(1, 0, 3, 2)], (.02, .026, .03))
    napis(n, 'WPR 8K42', 1.3, .24, Matrix.Translation((kx1 + .03, (ky0 + ky1) / 2, zk + 1.6)) @ bok(1), (.05, .12, .32)); naklejka(n, (kx1 + .03, ky0 + .5, zk + .9), 1, 0, .22); naklejka(n, (kx1 + .03, ky0 + .9, zk + .9), 1, 1, .20)
    # osprzęt na pomoście: pulpit, klucz automatyczny na ramieniu, wciągarka, skrzynie, stojak na narzędzia
    pud(n, 'lakb', (.36, .37, .38), (-1.95, MY - .35, FL + .52), (.95, .42, 1.04), .03, rdza=.08); pud(n, 'lakb', (.28, .29, .30), (-1.95, MY - .47, FL + 1.10), (.98, .46, .06), .01, (.45, 0, 0), rdza=0)
    for i in range(9): x = -2.33 + i * .095; cyl(n, 'chrome', CHR, (x, MY - .56, FL + 1.06), (x, MY - .62, FL + 1.24), .007, 0, 6); bm(n, 'lakb', (.45, .02, .01) if i in (0, 4, 8) else CZ, lambda x=x: O.primitive_uv_sphere_add(segments=10, ring_count=7, radius=.021, location=(x, MY - .625, FL + 1.255)))
    for i in range(5): p = np.array((-2.30 + i * .175, MY - .40, FL + 1.20)); d_ = np.array((0, -.45, .9)); cyl(n, 'chrome', CHR, p - d_ * .03, p + d_ * .012, .062, .004, 20); cyl(n, 'lakb', (.74, .74, .72), p + d_ * .012, p + d_ * .016, .052, 0, 20); cube(n, 'lakb', (.5, .02, .01), p + d_ * .02, (.034, .004, .006), 0, (-.45, i * .7, 0))
    rur(n, 'paint', ZOL, (1.55, MY + .1, FL), (1.55, MY + .1, FL + 1.35), .10, 18); belk(n, 'paint', (1.55, MY + .1, FL + 1.05), (.75, MY - .02, FL + 1.05), .16, .20, brud(ZOL, .15), 4); belk(n, 'paint', (1.55, MY + .1, FL + .7), (.75, MY - .02, FL + .7), .12, .12, brud(ZOL, .15), 4); pud(n, 'paint', (.62, .04, .02), (.60, MY, FL + .88), (.42, .62, .52), .05); [pud(n, 'chrome', (.3, .3, .3), (.36, MY + s * .20, FL + .88 + dz), (.30, .13, .15), .03) for s in (-1, 1) for dz in (-.14, .14)]; waz(n, [(1.5, MY + .15, FL + 1.3), (1.1, MY + .2, FL + 1.5), (.7, MY + .15, FL + 1.1)], .018)
    cyl(n, 'paint', (.10, .30, .14), (-2.55, MY - 2.6, FL + .45), (-1.95, MY - 2.6, FL + .45), .17, .01, 24); [cyl(n, 'paint', (.10, .30, .14), (x, MY - 2.6, FL + .45), (x + .03, MY - 2.6, FL + .45), .28, .005, 28) for x in (-2.55, -1.98)]; pud(n, 'lakb', GRAF, (-2.25, MY - 2.6, FL + .14), (.8, .5, .28), .01); pud(n, 'paint', (.52, .04, .025), (2.25, MY - .15, FL + .28), (.95, .5, .56), .02); pud(n, 'lakb', (.24, .25, .26), (-1.5, MY - 2.95, FL + .30), (.7, .42, .6), .015)
    for i in range(4): cyl(n, 'chrome', (.33, .32, .30), (1.0 + i * .20, MY - 2.75, FL), (1.0 + i * .20, MY - 2.75, FL + .55 + .1 * (i % 2)), .07, .01, 16)
    for k, (x, y) in enumerate(((2.6, MY - 2.7), (2.75, MY - 2.35))): cyl(n, 'lakb', ((.05, .05, .055), (.55, .30, .02))[k], (x, y, FL), (x, y, FL + .30), .14, .008, 18, .16)
def maszt(n):
    m = n + '_maszt'; W2, D2 = .85, .75; z0 = LIFT + HB; ZP = 24.6
    def sekcja(z0, z1, W, D, r, rb, h, bialo):
        k = max(1, round((z1 - z0) / h)); h = (z1 - z0) / k
        for i in range(k):
            a, b = z0 + i * h, z0 + (i + 1) * h; kol = (CZE if (i // 2) % 2 else BIA) if bialo else ZOL
            for s in (-1, 1):
                for t in (-1, 1): belk(m, 'paint', (s * W, yc + t * D, a), (s * W, yc + t * D, b), r, r, brud(kol, .16, i + s), 3, .008, (0, 1, 0))
                rm(m, kol, (s * W, yc - D, a), (s * W, yc + D, a), rb, 8); rm(m, kol, (s * W, yc - D, a), (s * W, yc + D, b), rb * .85, 7); rm(m, kol, (s * W, yc + D, a), (s * W, yc - D, b), rb * .85, 7)
                for t in (-1, 1): cube(m, 'paint', kol, (s * (W + r / 2 + .004), yc + t * (D - .09), a), (.010, .26, .22), .002)
            rm(m, kol, (-W, yc + D, a), (W, yc + D, a), rb, 8); rm(m, kol, (-W, yc + D, a), (W, yc + D, b), rb * .85, 7); rm(m, kol, (W, yc + D, a), (-W, yc + D, b), rb * .85, 7)
    sekcja(z0, ZP, W2, D2, .17, .042, 2.05, False); sekcja(ZP - 1.4, MZ, W2 - .16, D2 - .14, .13, .034, 1.75, True)
    for s in (-1, 1): pud(m, 'paint', ZOL, (s * W2, yc, ZP), (.26, 1.75, .30), .02); [cyl(m, 'chrome', (.5, .5, .5), (s * (W2 - .22), yc + t * D2, ZP - .3), (s * (W2 + .16), yc + t * D2, ZP - .3), .05, .006, 14) for t in (-1, 1)]; rur(m, 'chrome', (.34, .33, .31), (s * .60, MY + .62, z0 + .3), (s * .60, MY + .62, MZ - 1.0), .042, 12); [belk(m, 'paint', (s * .60, MY + .62, z), (s * (W2 if z < ZP else W2 - .16), yc - .6, z), .05, .08, ZOL if z < ZP else BIA, 1) for z in np.arange(z0 + 1.5, MZ - 1, 3.1)]
    # stopy masztu, siłowniki stawiania, zastrzały
    pud(n, 'lakb', STAL, (0, yc + .1, z0 + .08), (2.35, 2.1, .18), .012, rdza=.25)
    for s in (-1, 1): cyl(n, 'chrome', (.4, .4, .4), (s * (W2 - .2), yc + D2, z0 + .34), (s * (W2 + .24), yc + D2, z0 + .34), .10, .01, 20); a, b = np.array((s * .98, -.35, z0 + .25)), np.array((s * .93, yc + D2 + .02, z0 + 8.6)); d = (b - a) / np.linalg.norm(b - a); L = np.linalg.norm(b - a); rur(n, 'lakb', STAL, a, a + d * L * .40, .15, 22); rur(n, 'chrome', (.74, .75, .76), a + d * L * .40, a + d * L * .72, .115, 20); rur(n, 'chrome', (.78, .79, .80), a + d * L * .72, b, .085, 18); [cyl(n, 'lakb', GRAF, a + d * L * t - d * .06, a + d * L * t + d * .03, r, .008, 20) for t, r in ((.40, .165), (.72, .13))]; pud(n, 'lakb', GRAF, a - (0, 0, .12), (.30, .42, .28), .02)
    # korona: krążki, podest, wysięgnik, światło
    pud(m, 'paint', CZE, (0, yc - .15, MZ + .10), (1.75, 2.0, .22), .02); [cyl(m, 'chrome', (.25, .25, .25), (x - .035, yc - .72, MZ + .62), (x + .035, yc - .72, MZ + .62), .46, .01, 36) for x in (-.36, -.18, 0, .18, .36)]; cyl(m, 'chrome', (.25, .25, .25), (.065, yc + .45, MZ + .62), (.135, yc + .45, MZ + .62), .46, .01, 36); [pud(m, 'paint', CZE, (x, yc - .35, MZ + .42), (.05, 1.7, .52), .01) for x in (-.55, .55)]; cyl(m, 'chrome', (.4, .4, .4), (-.62, yc - .72, MZ + .62), (.62, yc - .72, MZ + .62), .06, 0, 14)
    for x0, x1, y0, y1 in ((-1.45, -.9, yc - 1.2, yc + 1.2), (.9, 1.45, yc - 1.2, yc + 1.2)): pud(m, 'chrome', (.30, .30, .29), ((x0 + x1) / 2, (y0 + y1) / 2, MZ + .02), (x1 - x0, y1 - y0, .05), .004); 
    barierka(m, [(-1.45, yc - 1.2, MZ + .04), (-1.45, yc + 1.2, MZ + .04), (1.45, yc + 1.2, MZ + .04), (1.45, yc - 1.2, MZ + .04)], CZE); rm(m, CZE, (-.5, yc + .7, MZ), (-.5, yc + .7, MZ + 2.5), .05, 10); rm(m, CZE, (-.5, yc + .7, MZ + 2.4), (-.1, yc - 1.1, MZ + 2.7), .04, 10); rur(m, 'lakb', CZE, (.5, yc + .7, MZ), (.5, yc + .7, MZ + 2.1), .022, 8)
    # pomost wieżowy z grzebieniami i pasami rur
    zm = 28.9
    for s in (-1, 1): belk(m, 'paint', (s * .72, yc - .3, zm), (s * .95, MY - 2.5, zm), .10, .14, brud(ZOL, .2, s), 5); rm(m, ZOL, (s * .70, yc - .6, zm + 3.2), (s * .95, MY - 2.4, zm + .06), .032); pud(m, 'chrome', (.30, .30, .29), (s * 1.42, MY - 1.1, zm + .05), (.75, 3.0, .04), .004); belk(m, 'paint', (s * 1.8, yc - .5, zm), (s * 1.8, MY - 2.6, zm), .08, .12, brud(ZOL, .2, s), 4)
    pud(m, 'chrome', (.30, .30, .29), (0, MY - 2.75, zm + .05), (3.7, .60, .04), .004); barierka(m, [(-1.8, yc - .5, zm + .07), (-1.8, MY - 3.05, zm + .07), (1.8, MY - 3.05, zm + .07), (1.8, yc - .5, zm + .07)])
    for i in range(6): belk(m, 'paint', (.62, MY - .75 - i * .24, zm + .10), (1.75, MY - .75 - i * .24, zm + .10), .035, .06, ZOL, 1)
    for i in range(5):
        for j in range(4): x, y = 1.10 + j * .17, MY - 1.02 - i * .20; dx = .15; rur(m, 'chrome', (.22 - .02 * (j % 2), .20 - .02 * (j % 2), .18), (x + dx, y - .30, FL + .06), (x - .1, MY - .87 - i * .24, zm + 1.5), .058, 10); [cyl(m, 'chrome', (.34, .33, .31), np.array((x + dx, y - .30, FL)) + (np.array((x - .1, MY - .87 - i * .24, zm + 1.5)) - (x + dx, y - .30, FL)) * t, np.array((x + dx, y - .30, FL)) + (np.array((x - .1, MY - .87 - i * .24, zm + 1.5)) - (x + dx, y - .30, FL)) * (t + .012), .074, .004, 10) for t in (.0, .35, .70)]
    # drabina z koszem, przewody, rura stojakowa
    xl, yl = W2 + .30, yc + .35
    for d in (-.2, .2): rur(m, 'lakb', (.46, .47, .48), (xl, yl + d, z0 + .4), (xl, yl + d, MZ + .1), .020, 6)
    for z in np.arange(z0 + .6, MZ, .33): rur(m, 'lakb', (.46, .47, .48), (xl, yl - .2, z), (xl, yl + .2, z), .012, 5)
    A = np.linspace(-pi / 2, pi / 2, 6)
    for z in np.arange(z0 + 2.6, MZ, 1.1): path(m, 'lakb', (.50, .36, .05), [(xl + .62 * cos(a), yl + .34 * sin(a), z) for a in A], .012, 3)
    for a in A[1:-1]: rur(m, 'lakb', (.50, .36, .05), (xl + .62 * cos(a), yl + .34 * sin(a), z0 + 2.6), (xl + .62 * cos(a), yl + .34 * sin(a), MZ - .4), .010, 4)
    for z in np.arange(z0 + 2, MZ, 4.1): rur(m, 'lakb', (.46, .47, .48), (xl, yl, z), (W2 - .16, yl, z), .018, 6)
    rur(m, 'lakb', (.20, .30, .55), (-W2 - .14, yc - .35, z0 + .3), (-W2 - .14, yc - .35, 21.9), .055, 14); [cyl(m, 'chrome', (.4, .4, .4), (-W2 - .14, yc - .35, z), (-W2 - .14, yc - .35, z + .10), .075, .006, 12) for z in (7., 12., 17., 21.4)]; path(m, 'lakb', (.20, .30, .55), [(-W2 - .14, yc - .35, 21.85), (-W2 - .14, yc - .35, 22.3), (-W2 - .16, yc - .5, 22.45), (-W2 - .16, yc - .62, 22.1)], .055, 8); pud(m, 'lakb', GRAF, (-W2 - .22, yc - .55, 22.0), (.40, .24, .16), .01)
    for i in range(4): waz(m, [(-W2 - .13, yc + .0 + .07 * i, z0 + .6), (-W2 - .14, yc + .0 + .07 * i, 13.), (-W2 - .14, yc - .2 + .05 * i, 21.9)], .020, k=3)
    # liny odciągowe do kotew
    l_ = n + '_lin'
    for x, y, zz in ((-12.5, 9.5, MZ), (12.5, 9.5, MZ), (-11.5, -17.5, MZ), (11.5, -17.5, MZ), (-8.8, 5.0, ZP), (8.8, 5.0, ZP)): p0 = np.array((.8 * (1 if x > 0 else -1), yc + (.8 if y > yc else -.8), zz)); p = np.array((x, y, .30)); rur(l_, 'chrome', (.30, .30, .30), p0, p, .013, 5); d = (p - p0) / np.linalg.norm(p - p0); cyl(l_, 'chrome', (.5, .5, .48), p - d * .95, p - d * .40, .034, .004, 10); belk(l_, 'cloth', (x - .5, y, .10), (x + .5, y, .10), 1.0, .5, (.42, .41, .38), 2, .03); [cube(l_, 'lakb', (.7, .02, .01) if i % 2 else (.85, .85, .82), p - d * (1.3 + i * .26), (.085, .014, .065), .002, (0, 0, i * .7)) for i in range(8)]
    # lampy: na maszcie, pod pomostem wieżowym, na pokładzie i pod podwiertnią
    g = n + '_lam'; LA = [((s * (W2 + .05), yc - D2 - .12, z), (-s * .25, -.45, -1)) for s in (-1, 1) for z in (8.4, 14.5, 21., zm - .3)] + [((s * .8, yc - .9, 38.), (-s * .2, -.4, -1)) for s in (-1, 1)] + [((s * (W2 + .05), yc + D2 + .12, 9.4), (s * .3, 1, -.75)) for s in (-1, 1)] + [((s * 2.5, MY - 2.9, FL - .42), (-s * .5, .5, -1)) for s in (-1, 1)] + [((s * 1.0, 3.7, LIFT + 2.76), (0, -1, -.6)) for s in (-1, 1)]
    for p, d in LA: d = np.array(d, float); d /= np.linalg.norm(d); p = np.array(p, float); cyl(m, 'leather', CZ, p - d * .07, p + d * .035, .13, .012, 18); cyl(g, 'szklo', (.95, .97, 1.), p + d * .036, p + d * .043, .112, 0, 18)
    for x, y, z in ((.5, yc + .7, MZ + 2.1), (-W2 - .15, yc + D2 + .1, ZP + .2), (W2 + .15, yc + D2 + .1, ZP + .2)): cyl(g, 'szklo', (1., .03, .01), (x, y, z), (x, y, z + .20), .075, .015, 14)
def napedgorny(n):
    """wielokrążek, hak i napęd górny z elewatorem; rysowane na wysokości 6 m"""
    g, zg = n + '_glow', 6.; pud(g, 'paint', ZOL, (0, MY + .06, zg + .35), (.86, .62, 1.05), .05, rdza=.12); pud(g, 'lakb', GRAF, (0, MY + .52, zg + .35), (1.32, .16, 1.5), .02); [pud(g, 'lakb', GRAF, (s * .60, MY + .62, zg + z), (.20, .20, .24), .02) for s in (-1, 1) for z in (-.3, 1.0)]
    for s in (-1, 1): cyl(g, 'lakb', GRAF, (s * .25, MY + .03, zg + .86), (s * .25, MY + .03, zg + 1.55), .17, .02, 24); [cyl(g, 'lakb', GRAF, (s * .25, MY + .03, zg + .95 + i * .07), (s * .25, MY + .03, zg + .97 + i * .07), .19, 0, 24) for i in range(8)]; cyl(g, 'chrome', (.3, .3, .3), (s * .25, MY + .03, zg + 1.55), (s * .25, MY + .03, zg + 1.62), .10, .01, 16); [waz(g, [(s * .25 + d, MY - .02, zg + 1.5), (s * .42 + d, MY - .12, zg + 1.95), (-.62 + d * .5, MY + .42, zg + 1.75 + .08 * s), (-.95, MY + .62 + d, zg + .95)], .026) for d in (-.06, .06)]
    cyl(g, 'chrome', (.22, .21, .20), (0, MY, zg - .18), (0, MY, zg - .55), .15, .015, 24); path(g, 'chrome', (.30, .29, .28), [(0, MY, zg + .8), (0, MY, zg + 1.7), (-.12, MY + .05, zg + 1.95), (-.5, MY + .25, zg + 1.9), (-.8, MY + .4, zg + 1.5)], .055); sruby(g, [(s * .36, MY - .255, zg + z) for s in (-1, 1) for z in (-.05, .35, .75)], 'Y', .024); napis(g, 'STOP', .30, .12, Matrix.Translation((0, MY - .2525, zg + .55)) @ kon(-1), (.6, .02, .01)); naklejka(g, (.434, MY + .05, zg + .3), 1, 0, .24)
    for s in (-1, 1): rur(g, 'chrome', (.35, .34, .33), (s * .30, MY, zg - .05), (s * .22, MY, zg - 1.55), .035, 10); rur(g, 'chrome', (.45, .45, .45), (s * .38, MY - .05, zg + 1.3), (s * .20, MY - .05, zg + 2.45), .045, 10)
    cyl(g, 'chrome', (.33, .32, .31), (-.24, MY, zg - 1.62), (.24, MY, zg - 1.62), .06, .01, 14); tocz(g, 'chrome', (.36, .05, .03), [(.075, -.10), (.17, -.10), (.18, 0), (.17, .10), (.075, .10)], 22, (0, MY, zg - 1.60))
    pud(g, 'paint', (.62, .035, .02), (0, MY - .05, zg + 3.05), (1.10, .16, 1.25), .05); [cyl(g, 'chrome', (.25, .25, .25), (x - .035, MY - .05, zg + 3.25), (x + .035, MY - .05, zg + 3.25), .44, .01, 34) for x in (-.36, -.18, 0, .18, .36)]; [pud(g, 'paint', (.62, .035, .02), (s * .52, MY - .05, zg + 3.05), (.07, .95, 1.1), .04) for s in (-1, 1)]; [pud(g, 'lakb', CZ if i % 2 else ZOL, (0, MY - .05 - .485, zg + 2.62 + i * .13), (1.05, .012, .12), 0) for i in range(6)]
    hd = n + '_hd'      # osiem pasm liny między koroną a wielokrążkiem, długość 1 m, skalowana w grze
    for x in (-.36, -.18, .0, .18, .36): [rur(hd, 'chrome', (.26, .25, .24), (x, MY - .05 + s * .42, 0), (x, MY - .05 + s * .42, -1), .014, 5) for s in (-1, 1)]
    z_ = n + '_zer'; rur(z_, 'chrome', (.24, .225, .21), (0, MY, zg - .5), (0, MY, zg - 35.), .063, 16)
    for k in range(11): zz = zg - .95 - 3.05 * k; cyl(z_, 'chrome', (.33, .32, .30), (0, MY, zz + .2), (0, MY, zz - .2), .083, .008, 16); [cube(z_, 'chrome', (.10, .095, .09), (.078 * cos(a), MY + .078 * sin(a), zz - .02), (.022, .06, .09), 0, (0, 0, a)) for a in (0, pi)]
    for i in range(6): x = -.98 - .062 * i; r_ = (.026, .032, .022, .044, .022, .028)[i]; k_ = CZ if i != 3 else (.03, .05, .12); ya, yb = yc - .62, MY + .62 - .75; ym, r1 = (ya + yb) / 2, (ya - yb) / 2; rur(n + '_ha', 'rubber', k_, (x, ya, 0), (x, ya, -1), r_, 9); rur(n + '_hb', 'rubber', k_, (x, yb, 0), (x, yb, -1), r_, 9); path(n + '_hc', 'rubber', k_, [(x, ym + r1 * cos(a), r1 * 1.3 * sin(a)) for a in np.linspace(0, -pi, 9)], r_, 6)
    pud(g, 'lakb', GRAF, (-1.12, MY - .13, zg + .95), (.50, .22, .16), .01); belk(g, 'lakb', (-.45, MY + .1, zg + .95), (-1.0, MY - .08, zg + .95), .12, .10, GRAF, 1)
def wiert(n):
    def ile(t, a=[0]):
        k = 0
        for o in WSZ: o.data.calc_loop_triangles(); k += len(o.data.loop_triangles)
        print('  ', t, k - a[0], flush=True); a[0] = k
    T_ = Matrix.Translation; grupa(lambda: kabina(n), T_((0, EXT, LIFT))); grupa(lambda: agregat(n), T_((0, 3.55, LIFT))); grupa(lambda: agregat(n), T_((0, 6.16, LIFT))); grupa(lambda: zaplecze(n), T_((0, .75, LIFT))); ile('kabina, agregaty'); od = len(WSZ); podwozie(n); ile('podwozie'); wyciag(n); ile('wyciąg')
    for o in WSZ[od:]:
        if o['node'] == n: o.data.transform(T_((0, 0, LIFT)))
    p = n + '_pod'
    for y in (12.05, 7.62, 3.10, -4.40): kozio(p, y, LIFT + .72)
    ile('kozły'); podnosniki(p); ile('podnośniki'); podwiertnia(p); ile('podwiertnia'); maszt(n); ile('maszt'); napedgorny(n); ile('napęd')
    for k in ('_pod', '_maszt', '_lin', '_lam', '_ha', '_hb', '_hc'): PIV[n + k] = (0, 0, 0)
    PIV[n + '_glow'] = PIV[n + '_zer'] = (0, MY, 6.); PIV[n + '_hd'] = (0, 0, MZ + .3)
