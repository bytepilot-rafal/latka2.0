# Wnętrze szkoły, do którego da się wjechać: hol, korytarz, świetlica, klasa i sala gimnastyczna z wyjściem na tył. Wykonywane przez exec z sektor_szkola.py (układ świata: x na wschód, y na północ).
# Plan w metrach dla gry (WNETRZE): a = y - 1545, b = x + 141. Te same liczby stoją w ścianach niżej, więc po zmianie pokoju trzeba poprawić oba miejsca.
BI, LAM, SZA, TUR = (1.40, 1.38, 1.31), (.30, .98, .88), (.62, .64, .66), (.17, .70, .60); HS, HG = HP - .55, 7.25; SAL = (-116.7, -105.3, 1562.3, 1588.7)
def plyt(n, x0, x1, y0, y1, z, t, up=1, col=(1, 1, 1), dens=.8):
    """posadzka albo sufit z całych płyt arkusza"""
    u0, v0, u1, v1 = ZN[n]; nx, ny = math.ceil((x1 - x0) / t - 1e-6), math.ceil((y1 - y0) / t - 1e-6)
    for i in range(nx):
        for j in range(ny): a, c = x0 + i * t, y0 + j * t; b, d = min(x1, a + t), min(y1, c + t); fu, fv = (b - a) / t, (d - c) / t; q('znak', [(a, c, z), (b, c, z), (b, d, z), (a, d, z)], (0, 0, up), col, uv=[(u0 + (u1 - u0) * fu * s, 1 - v1 + (v1 - v0) * fv * r) for s, r in ((0, 0), (1, 0), (1, 1), (0, 1))], dens=dens)
def mur_(x0, y0, x1, y1, n, z0=0., z1=HS, col=BI, otw=(), lam=None, dens=.6):
    """ściana wewnętrzna wzdłuż osi; otw = (od, do, dół, góra) po bieżącej współrzędnej; lam = barwa lamperii do 1,3 m"""
    pion = abs(x1 - x0) < 1e-6; s0, s1 = (y0, y1) if pion else (x0, x1); S_ = sorted({s0, s1, *[v for o in otw for v in o[:2]]}); S_ = [v for a, b in zip(S_, S_[1:]) for v in np.linspace(a, b, max(1, math.ceil((b - a) / 3.2)) + 1)[:-1]] + [s1]; P_ = lambda s, z: (x0, s, ZF + z) if pion else (s, y0, ZF + z)
    for a, b in zip(S_, S_[1:]):
        m = (a + b) / 2; z = z0; luki = []
        for o in sorted([o for o in otw if o[0] < m < o[1]], key=lambda o: o[2]): luki.append((z, o[2])); z = o[3]
        for c, d in luki + [(z, z1)]:
            for e, f, k in (((c, min(d, 1.3), lam), (max(c, 1.3), d, col)) if lam else ((c, d, col),)):
                if f - e > .005: q('tynk', [P_(a, e), P_(b, e), P_(b, f), P_(a, f)], (*n, 0), k, dens=dens)
def cokolik(x0, y0, x1, y1, n):
    a, b = min(x0, x1, x0 + n[0] * .015), max(x0, x1, x0 + n[0] * .015); c, d = min(y0, y1, y0 + n[1] * .015), max(y0, y1, y0 + n[1] * .015); box('metal', a, b, c, d, ZF, ZF + .09, (.34, .36, .38), 'd', dens=.35)
def grub(x0, x1, y0, y1, z0, z1, col=BI, skip=''):      # boki przejść i słupy
    for k, p, n in (('l', [(x0, y0), (x0, y1)], (-1, 0, 0)), ('r', [(x1, y0), (x1, y1)], (1, 0, 0)), ('f', [(x0, y0), (x1, y0)], (0, -1, 0)), ('b', [(x0, y1), (x1, y1)], (0, 1, 0))):
        if k not in skip: q('tynk', [(*p[0], ZF + z0), (*p[1], ZF + z0), (*p[1], ZF + z1), (*p[0], ZF + z1)], n, col, dens=.7)
def panel_(x, y, z, l=1.2, w=.3, moc=300, wz=True):
    a, b = (w / 2, l / 2) if wz else (l / 2, w / 2); z += ZF; box('metal', x - a - .02, x + a + .02, y - b - .02, y + b + .02, z - .05, z, (1.2, 1.2, 1.2), 'u', dens=.3); q('glow', [(x - a, y - b, z - .053), (x + a, y - b, z - .053), (x + a, y + b, z - .053), (x - a, y + b, z - .053)], (0, 0, -1), (1, .96, .88, 1.25), dens=0); light((x, y, z - .10), None, a * 1.6, b * 1.6, (1, .94, .84), moc * .27)
def obr(n, x, y, z, w, h, nn, col=(1, 1, 1), rama=None, dens=.8):
    """obrazek na ścianie: (x, y) środek, nn = normalna"""
    tx, ty = -nn[1], nn[0]; u0, v0, u1, v1 = ZN[n]; P_ = [(x + tx * s * w / 2, y + ty * s * w / 2, ZF + z + t * h / 2) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; q('znak', P_, (*nn, 0), col, uv=[(u0, 1 - v1), (u1, 1 - v1), (u1, 1 - v0), (u0, 1 - v0)], dens=dens)
    if rama:
        for s0, s1, t0, t1 in ((-w / 2 - .04, w / 2 + .04, h / 2, h / 2 + .04), (-w / 2 - .04, w / 2 + .04, -h / 2 - .04, -h / 2), (-w / 2 - .04, -w / 2, -h / 2, h / 2), (w / 2, w / 2 + .04, -h / 2, h / 2)):
            X_ = sorted((x + tx * s0 - nn[0] * .01, x + tx * s1 + nn[0] * .025)); Y_ = sorted((y + ty * s0 - nn[1] * .01, y + ty * s1 + nn[1] * .025)); box('metal', X_[0], X_[1], Y_[0], Y_[1], ZF + z + t0, ZF + z + t1, rama, dens=.35)
def drew(x0, x1, y0, y1, z0, z1, col=(1, 1, 1), skip='', dens=.9, m=2.0):
    """deska z rysunkiem buka z arkusza"""
    u0, v0, u1, v1 = ZN['buk']
    for k, p, nn in (('l', [(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)], (-1, 0, 0)), ('r', [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], (1, 0, 0)), ('f', [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], (0, -1, 0)), ('b', [(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], (0, 1, 0)), ('d', [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], (0, 0, -1)), ('u', [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], (0, 0, 1))):
        if k in skip: continue
        L1, L2 = ln(sub(p[1], p[0])), ln(sub(p[3], p[0])); fu, fv = min(1, max(L1, L2) / m), min(1, min(L1, L2) / (m / 2)); a, b = los.random() * (1 - fu), los.random() * (1 - fv); T_ = [(0, 0), (1, 0), (1, 1), (0, 1)] if L1 >= L2 else [(0, 0), (0, 1), (1, 1), (1, 0)]; q('znak', p, nn, col, uv=[(u0 + (u1 - u0) * (a + fu * s), 1 - (v0 + (v1 - v0) * (b + fv * t))) for s, t in T_], dens=dens)
nr_ = iter(range(999)); rurka = lambda p, r=.013, c=(.30, .32, .34): tube('metal', p, r, c, 5, .35)
def krzeslo_(x, y, a, c, h=.44):
    with ramka(x, y, ZF, a), mebel(f'krzeslo{next(nr_)}', .32):
        box('metal', -.19, .19, -.20, .19, h, h + .025, c, dens=.7); q('metal', [(-.18, .20, h + .16), (.18, .20, h + .16), (.17, .25, h + .42), (-.17, .25, h + .42)], (0, -1, .2), c, dens=.7); q('metal', [(.18, .215, h + .16), (-.18, .215, h + .16), (-.17, .265, h + .42), (.17, .265, h + .42)], (0, 1, -.1), c, dens=.7)
        for s in (-.17, .17): rurka([(s, -.18, 0), (s, -.18, h)]); rurka([(s, .19, 0), (s, .19, h), (s * .98, .245, h + .40)])
def stol_(x, y, a, w=1.2, g=.5, h=.74, id_='stol', c=(1, 1, 1), m=.7):
    with ramka(x, y, ZF, a), mebel(f'{id_}{next(nr_)}', m):
        drew(-w / 2, w / 2, -g / 2, g / 2, h - .028, h, c); [rurka([(sx * (w / 2 - .05), sy * (g / 2 - .05), 0), (sx * (w / 2 - .05), sy * (g / 2 - .05), h - .03)], .017) for sx in (-1, 1) for sy in (-1, 1)]; [box('metal', sx * (w / 2 - .05) - .012, sx * (w / 2 - .05) + .012, -g / 2 + .05, g / 2 - .05, h - .07, h - .03, (.30, .32, .34), dens=.3) for sx in (-1, 1)]
def kula(x, y, z, r, c, id_, m=.18):
    with ramka(x, y, ZF + z - r, 0), mebel(f'{id_}{next(nr_)}', m): T_ = np.linspace(0, pi, 8); tube('metal', [(0, 0, r - r * cos(t) + 1e-4 * i) for i, t in enumerate(T_)], [max(.004, r * sin(t)) for t in T_], c, 12, .6)
def doniczka(x, y, h=1.5):
    with ramka(x, y, ZF, los.uniform(0, 6)), mebel(f'kwiat{next(nr_)}', .6):
        tube('metal', [(0, 0, 0), (0, 0, .01), (0, 0, .42), (0, 0, .43)], [.15, .16, .22, .20], (.95, .95, .93), 12, .5); tube('metal', [(0, 0, .38), (0, 0, .39)], [.20, .01], (.10, .07, .05), 10, .3)
        for k in range(15): t = k * 2.39996; r_ = .10 + .26 * los.random(); kepa((r_ * cos(t), r_ * sin(t), .55 + (h - .6) * k / 15), .30, (cos(t), sin(t), .7), (.05, .13, .045), 'kl', None, None, .6)
KOLK = [(.95, .22, .10), (.10, .42, .85), (.16, .62, .22), (.98, .66, .08)]
# ---------------- powłoka: hol i korytarz jako jedna przestrzeń ze słupami
H0, H1, K1, HY0, HY1, KY0 = -138.33, -128.0, -124.4, 1558.1, 1579.4, 1545.3; DK_, DS_, DW_ = (1554.9, 1557.3), (1571.6, 1574.8), (-134.6, -131.4)      # przejścia: klasa, sala, świetlica
plyt('lastryko', -138.42, K1, HY0, HY1, ZF + .004, 2.0, col=(.95, .95, .95)); plyt('lastryko', H1, K1, KY0, HY0, ZF + .004, 2.0, col=(.95, .95, .95)); plyt('sufit', H0 - .07, K1, HY0, HY1, ZF + HS - .02, 2.4, -1); plyt('sufit', H1, K1, KY0, HY0, ZF + HS - .02, 2.4, -1)
mur_(H0, HY1, K1, HY1, (0, -1), lam=LAM); mur_(H0, HY0, H1, HY0, (0, 1), otw=[(*DW_, 0, 2.5)], lam=LAM); mur_(H1, KY0, H1, HY0, (1, 0), lam=LAM); mur_(H1, KY0, K1, KY0, (0, 1), lam=LAM); mur_(K1, KY0, K1, HY1, (-1, 0), otw=[(*DK_, 0, 2.3), (*DS_, 0, 2.8)], lam=LAM)
for y in (1563.2, 1568.6, 1574.0): grub(H1 - .2, H1 + .2, y - .2, y + .2, 0, HS, (.30, 1.0, .88))
for p in ((H0, HY1, K1, HY1, (0, -1)), (H0, HY0, DW_[0], HY0, (0, 1)), (DW_[1], HY0, H1, HY0, (0, 1)), (H1, KY0, H1, HY0, (1, 0)), (K1, KY0, K1, DK_[0], (-1, 0)), (K1, DK_[1], K1, DS_[0], (-1, 0)), (K1, DS_[1], K1, HY1, (-1, 0))): cokolik(*p)
for x in (-136.0, -131.6): [panel_(x, y, HS - .02, 1.5, .5, 330) for y in (1560.6, 1565.4, 1570.4, 1575.6)]
for y in (1547.6, 1552.2, 1557, 1562, 1567, 1572, 1577): panel_(-126.2, y, HS - .02, 1.2, .3, 230)
DOSW += [(x, y, ZF + 2.3, 58) for x in (-135.5, -130.5) for y in (1561.5, 1568.5, 1576)] + [(-126.2, y, ZF + 2.4, 50) for y in (1548, 1554, 1564, 1576)]
# hol: portiernia, tablica powitalna, ławki, rośliny, zegar
drew(-137.4, -133.6, 1577.9, 1578.5, ZF, ZF + 1.05); drew(-137.45, -133.55, 1577.8, 1578.55, ZF + 1.05, ZF + 1.10, (.8, .8, .8)); box('metal', -137.4, -133.6, 1577.885, 1577.9, ZF + .25, ZF + .80, TUR, dens=.5); obr('witamy', -135.5, HY1 - .012, 2.2, 3.6, .77, (0, -1)); obr('zegar', -130.2, HY1 - .012, 2.45, .46, .46, (0, -1))
for k, (x, y, a) in enumerate(((-129.0, 1560.4, pi / 2), (-129.0, 1565.9, pi / 2), (-132.6, 1571.4, 0), (-129.0, 1576.4, pi / 2))):
    with ramka(x, y, ZF, a), mebel(f'lawka{k}', .9): [drew(-.9, .9, -.19 + .135 * j, -.075 + .135 * j, .42, .455) for j in range(3)]; [box('metal', s * .68 - .02, s * .68 + .02, -.18, .18, 0, .42, (.28, .30, .32), dens=.4) for s in (-1, 1)]
for x, y in ((-137.4, 1558.9), (-128.9, 1558.8), (-137.6, 1577.0), (-128.8, 1578.7)): doniczka(x, y, los.uniform(1.4, 1.8))
for x, y in ((-133.0, 1578.8), (-125.0, 1553.9)):
    with ramka(x, y, ZF, 0), mebel(f'kosz{next(nr_)}', .25): tube('metal', [(0, 0, 0), (0, 0, .01), (0, 0, .62), (0, 0, .63)], [.12, .14, .17, .15], (.20, .42, .66), 10, .4)
for k, (x, n) in enumerate(((-137.2, 0), (-136.0, 1), (-130.6, 2), (-129.4, 3))): obr(f'plakat{n}', x, HY0 + .012, 1.75, .62, .83, (0, 1), rama=(.75, .77, .8))
# korytarz: szafki uczniów w dwóch pasach, plakaty nad nimi
def szafki(y0, y1):
    x = K1 - .42; box('metal', x, K1 - .005, y0, y1, ZF, ZF + 1.82, (.52, .54, .56), 'rd', dens=.5); n = round((y1 - y0) / .32)
    for k in range(n):
        a, b = y0 + (y1 - y0) * k / n + .012, y0 + (y1 - y0) * (k + 1) / n - .012; c = KOLK[(k // 3) % 4]
        for z in (.08, .95): box('metal', x - .016, x, a, b, ZF + z, ZF + z + .83, tuple(v * los.uniform(.92, 1.08) for v in c), 'r', dens=.5); [box('metal', x - .019, x - .016, a + .06, b - .06, ZF + z + .66 + .035 * j, ZF + z + .672 + .035 * j, (.04, .04, .05), 'r', dens=.2) for j in range(3)]; box('metal', x - .032, x - .016, b - .06, b - .035, ZF + z + .36, ZF + z + .46, (.85, .86, .88), 'r', dens=.2)
szafki(1545.9, 1554.3); szafki(1558.0, 1571.0)
for k, y in enumerate((1547.4, 1550.4, 1553.2, 1559.6, 1563, 1566.4, 1569.8)): obr(f'plakat{k % 4}', K1 - .012, y, 2.42, .60, .80, (-1, 0), rama=(.75, .77, .8))
for y in (1547.5, 1551.2, 1555): obr(f'plakat{int(y) % 4}', H1 + .012, y, 1.8, .62, .83, (1, 0), rama=(.75, .77, .8))
# ---------------- świetlica: niskie stoliki i kolorowe krzesła
S0, S1, SY0, SY1 = -138.12, -128.25, KY0, 1557.85; OW = [(1550.4, 1551.7, .75, 2.9), (1554.9, 1556.2, .75, 2.9)]
plyt('parkiet', S0, S1, SY0, SY1, ZF + .004, 1.9, col=(1.05, 1.0, .92)); plyt('sufit', S0, S1, SY0, SY1, ZF + HS - .02, 2.4, -1); mur_(S0, SY0, S0, SY1, (1, 0), otw=OW, col=(1.36, 1.26, .92)); mur_(S1, SY0, S1, SY1, (-1, 0), col=(1.36, 1.26, .92)); mur_(S0, SY0, S1, SY0, (0, 1), col=(1.36, 1.26, .92)); mur_(S0, SY1, S1, SY1, (0, -1), otw=[(*DW_, 0, 2.5)], col=(1.36, 1.26, .92))
for y0, y1, z0, z1 in OW: grub(-138.34, S0, y0, y1, z0, z1, skip='lrfb') if False else [q('tynk', p, n, BI, dens=.6) for p, n in (([(-138.36, y0, ZF + z0), (S0, y0, ZF + z0), (S0, y0, ZF + z1), (-138.36, y0, ZF + z1)], (0, 1, 0)), ([(-138.36, y1, ZF + z0), (S0, y1, ZF + z0), (S0, y1, ZF + z1), (-138.36, y1, ZF + z1)], (0, -1, 0)), ([(-138.36, y0, ZF + z0), (S0, y0, ZF + z0), (S0, y1, ZF + z0), (-138.36, y1, ZF + z0)], (0, 0, 1)), ([(-138.36, y0, ZF + z1), (S0, y0, ZF + z1), (S0, y1, ZF + z1), (-138.36, y1, ZF + z1)], (0, 0, -1)))]
for x in DW_: q('tynk', [(x, SY1, ZF), (x, HY0, ZF), (x, HY0, ZF + 2.5), (x, SY1, ZF + 2.5)], (1 if x == DW_[0] else -1, 0, 0), BI, dens=.6)
q('tynk', [(DW_[0], SY1, ZF + 2.5), (DW_[1], SY1, ZF + 2.5), (DW_[1], HY0, ZF + 2.5), (DW_[0], HY0, ZF + 2.5)], (0, 0, -1), BI, dens=.6); q('metal', [(DW_[0], SY1, ZF + .006), (DW_[1], SY1, ZF + .006), (DW_[1], HY0, ZF + .006), (DW_[0], HY0, ZF + .006)], (0, 0, 1), (.4, .42, .44), dens=.4)
for x, y in ((-136, 1548), (-130.6, 1548), (-133.2, 1551.6), (-136, 1555), (-130.4, 1555)): panel_(x, y, HS - .02, 1.2, .5, 240); DOSW.append((x, y, ZF + 2.3, 40))
for i, (x, y) in enumerate(((-135.9, 1548.6), (-130.9, 1548.3), (-135.8, 1553.6), (-130.6, 1553.2))):
    a = los.uniform(-.15, .15); stol_(x, y, a, 1.2, .8, .60, c=(1.1, 1.05, 1)); [krzeslo_(x + dx, y + dy, a + b, KOLK[(i + k) % 4], .34) for k, (dx, dy, b) in enumerate(((-.3, .72, 0), (.35, .74, .1), (-.3, -.74, pi), (.32, -.72, pi - .1)))]
drew(-138.1, -137.7, 1546, 1549.6, ZF, ZF + 1.2, skip='ld'); [box('metal', -137.705, -137.69, 1546.05 + .6 * k, 1546.55 + .6 * k, ZF + .08 + .37 * j, ZF + .40 + .37 * j, KOLK[(k + j) % 4], 'l', dens=.4) for k in range(6) for j in range(3)]
for k in range(3): obr(f'plakat{k}', S1 - .012, 1548 + 3 * k, 1.75, .62, .83, (-1, 0), rama=(.75, .77, .8))
for k, c in enumerate(KOLK[:3]): kula(-133.4 + .7 * k, 1546.3 + .3 * k, .17, .17, c, 'pilka', .1)
# ---------------- klasa
C0, C1, CY0, CY1 = -124.15, -117.3, 1551.2, 1561.7; OK_ = [(1551.75, 1555.15, .5, 2.9), (1556.65, 1560.05, .5, 2.9)]; KL = (1.38, 1.36, 1.22)
plyt('parkiet', C0, C1, CY0, CY1, ZF + .004, 1.9, col=(.98, .90, .80)); plyt('sufit', C0, C1, CY0, CY1, ZF + HS - .02, 2.4, -1); mur_(C0, CY0, C0, CY1, (1, 0), otw=[(*DK_, 0, 2.3)], col=KL); mur_(C1, CY0, C1, CY1, (-1, 0), otw=OK_, col=KL); mur_(C0, CY0, C1, CY0, (0, 1), col=KL); mur_(C0, CY1, C1, CY1, (0, -1), col=KL)
for y in DK_: q('tynk', [(K1, y, ZF), (C0, y, ZF), (C0, y, ZF + 2.3), (K1, y, ZF + 2.3)], (0, 1 if y == DK_[0] else -1, 0), BI, dens=.6)
q('tynk', [(K1, DK_[0], ZF + 2.3), (C0, DK_[0], ZF + 2.3), (C0, DK_[1], ZF + 2.3), (K1, DK_[1], ZF + 2.3)], (0, 0, -1), BI, dens=.6); q('metal', [(K1, DK_[0], ZF + .006), (C0, DK_[0], ZF + .006), (C0, DK_[1], ZF + .006), (K1, DK_[1], ZF + .006)], (0, 0, 1), (.4, .42, .44), dens=.4)
obr('tablica', -120.7, CY1 - .03, 1.62, 3.9, 1.26, (0, -1), rama=(.72, .55, .36), dens=1.4); box('metal', -122.6, -118.8, CY1 - .10, CY1, ZF + .92, ZF + .95, (.7, .72, .74), dens=.3); obr('zegar', -118.0, CY1 - .012, 2.6, .36, .36, (0, -1))
for x in (-122.4, -119.2): [panel_(x, y, HS - .02, 1.4, .3, 250) for y in (1553.4, 1556.6, 1559.8)]
DOSW += [(-120.8, 1554, ZF + 2.4, 45), (-120.8, 1559, ZF + 2.4, 45)]
stol_(-119.4, 1560.3, 0, 1.5, .7, .76, 'biurko', m=1.1); krzeslo_(-119.4, 1560.95, .1, (.12, .13, .15)); kula(-119.0, 1560.3, .94, .15, (.08, .34, .62), 'globus', .15)
for i, y in enumerate((1557.9, 1556.0, 1554.1, 1552.6)):
    for j, x in enumerate((-122.6, -120.6, -118.6) if i != 1 else (-120.6, -118.6)): stol_(x, y, los.uniform(-.04, .04)); [krzeslo_(x + s, y - .52, pi + los.uniform(-.12, .12), KOLK[1] if (i + j) % 2 else KOLK[2]) for s in ((-.28, .28) if i < 3 else ())]
for k in range(3): obr(f'plakat{k + 1}', -122.8 + 2.0 * k, CY0 + .012, 1.75, .66, .88, (0, 1), rama=(.75, .77, .8))
# ---------------- przejście i sala gimnastyczna
for y, n in ((DS_[0], 1), (DS_[1], -1)): mur_(K1, y, SAL[0], y, (0, n), z1=2.8, lam=LAM)
plyt('lastryko', K1, SAL[0], *DS_, ZF + .004, 1.6, col=(.95, .95, .95)); plyt('sufit', K1, SAL[0], *DS_, ZF + 2.8, 1.6, -1); [panel_(x, 1573.2, 2.8, 1.2, .3, 200, False) for x in (-122.6, -119)]; DOSW.append((-120.6, 1573.2, ZF + 2.2, 40))
GX0, GX1, GY0, GY1 = SAL; OG = [(1563.5, 1587.5, 4.6, 6.9), (1577.2, 1579.8, 0, 2.6)]; GS_ = (1.34, 1.31, 1.20); GD = (.98, .62, .24)
plyt('parkiet', GX0, GX1, GY0, GY1, ZF + .004, 2.4, col=(1.02, .96, .88), dens=1.0); mur_(GX0, GY0, GX0, GY1, (1, 0), z1=HG, otw=[(*DS_, 0, 2.8)], col=GS_, lam=GD); mur_(GX1, GY0, GX1, GY1, (-1, 0), z1=HG, otw=OG, col=GS_, lam=GD); mur_(GX0, GY0, GX1, GY0, (0, 1), z1=HG, otw=[(-115.5, -106.5, 4.6, 6.9)], col=GS_, lam=GD); mur_(GX0, GY1, GX1, GY1, (0, -1), z1=HG, col=GS_, lam=GD)
q('tynk', [(GX0, GY0, ZF + HG), (GX1, GY0, ZF + HG), (GX1, (GY0 + GY1) / 2, ZF + HG), (GX0, (GY0 + GY1) / 2, ZF + HG)], (0, 0, -1), (1.1, 1.1, 1.08), dens=.5); q('tynk', [(GX0, (GY0 + GY1) / 2, ZF + HG), (GX1, (GY0 + GY1) / 2, ZF + HG), (GX1, GY1, ZF + HG), (GX0, GY1, ZF + HG)], (0, 0, -1), (1.1, 1.1, 1.08), dens=.5)
for y in np.arange(GY0 + 2.2, GY1 - 1, 4.4): box('metal', GX0, GX1, y - .09, y + .09, ZF + HG - .42, ZF + HG, (.72, .74, .76), 'ulr', dens=.4)
for x in (-114, -108): [panel_(x, y, HG - .5, 1.6, .5, 900) for y in (1566.7, 1571.1, 1575.5, 1579.9, 1584.3)]
DOSW += [(-111, y, ZF + 4.6, 190) for y in (1567, 1575.5, 1584)]
def lin(x0, x1, y0, y1, c): q('metal', [(x0, y0, ZF + .010), (x1, y0, ZF + .010), (x1, y1, ZF + .010), (x0, y1, ZF + .010)], (0, 0, 1), c, dens=.35)
def koło(cx, cy, r, c, a0=0, a1=2 * pi, g=.05): T_ = np.linspace(a0, a1, max(8, int((a1 - a0) * 5))); [q('metal', [(cx + (r - g) * cos(a), cy + (r - g) * sin(a), ZF + .010), (cx + r * cos(a), cy + r * sin(a), ZF + .010), (cx + r * cos(b), cy + r * sin(b), ZF + .010), (cx + (r - g) * cos(b), cy + (r - g) * sin(b), ZF + .010)], (0, 0, 1), c, dens=.3) for a, b in zip(T_, T_[1:])]
CB, CN = (1.3, 1.3, 1.26), (.10, .30, .85); BX0, BX1, BY0, BY1, MY = GX0 + .8, GX1 - .8, GY0 + .9, GY1 - .9, (GY0 + GY1) / 2
for x in (BX0, BX1): lin(x - .025, x + .025, BY0, BY1, CB)
for y in (BY0, MY, BY1): lin(BX0, BX1, y - .025, y + .025, CB)
koło(-111, MY, 1.8, CB)
for y, s in ((BY0, 1), (BY1, -1)): [lin(-111 + k * 1.8 - .025, -111 + k * 1.8 + .025, min(y, y + s * 5.2), max(y, y + s * 5.2), CN) for k in (-1, 1)]; lin(-112.8, -109.2, y + s * 5.2 - .025, y + s * 5.2 + .025, CN); koło(-111, y + s * 5.2, 1.8, CN, 0 if s > 0 else pi, pi if s > 0 else 2 * pi)
for y, s in ((GY0, 1), (GY1, -1)):      # kosze
    a, b = sorted((y + s * .92, y + s * .96)); box('metal', -111.9, -110.1, a, b, ZF + 2.92, ZF + 3.98, (1.25, 1.25, 1.24), dens=.6); obr('kosz', -111, y + s * .966, 3.45, 1.78, 1.05, (0, s)); [rurka([(-111 + k * .5, y, ZF + 3.7), (-111 + k * .5, y + s * .92, ZF + 3.4)], .035) for k in (-1, 1)]; [rurka([(-111 + k * .5, y, ZF + 3.0), (-111 + k * .5, y + s * .92, ZF + 3.2)], .03) for k in (-1, 1)]
    T_ = np.linspace(0, 2 * pi, 15); cy = y + s * 1.34; rurka([(-111 + .23 * cos(t), cy + .23 * sin(t), ZF + 3.05) for t in T_], .012, (1.2, .30, .06)); rurka([(-111, y + s * .96, ZF + 3.05), (-111, cy - s * .23, ZF + 3.05)], .018, (1.2, .30, .06))
    for t in T_[:-1:1]: rurka([(-111 + .23 * cos(t), cy + .23 * sin(t), ZF + 3.04), (-111 + .14 * cos(t + .4), cy + .14 * sin(t + .4), ZF + 2.62)], .005, (1.2, 1.2, 1.2))
for y0 in (1563.2, 1564.2, 1565.2, 1566.2, 1567.2, 1568.2):      # drabinki
    [drew(GX0, GX0 + .14, y0 + d - .02, y0 + d + .02, ZF + .02, ZF + 2.6, (.95, .85, .7), 'l') for d in (0, .96)]; [rurka([(GX0 + .10, y0, ZF + .18 + .17 * k), (GX0 + .10, y0 + .96, ZF + .18 + .17 * k)], .018, (.92, .66, .38)) for k in range(14)]
for k, (x, y, a) in enumerate(((-106.0, 1566.5, pi / 2), (-106.0, 1570.6, pi / 2), (-106.0, 1583.5, pi / 2), (-116.0, 1578.5, pi / 2), (-116.0, 1582.5, pi / 2))):
    with ramka(x, y, ZF, a), mebel(f'lawkag{k}', 1.0): drew(-1.4, 1.4, -.13, .13, .28, .32); [drew(s * 1.1 - .03, s * 1.1 + .03, -.17, .17, 0, .28) for s in (-1, 1)]; drew(-1.1, 1.1, -.02, .02, .06, .14)
for k in range(4):      # skrzynia gimnastyczna z poziomów, każdy spada osobno
    with ramka(-108.2, 1585.9, ZF, .12), mebel(f'skrzynia{k}', .7): w = .42 - .03 * k; z = .24 * k; drew(-.75 + .02 * k, .75 - .02 * k, -w, w, z, z + .235); k == 3 and box('metal', -.70, .70, -.34, .34, z + .235, z + .30, (.52, .30, .16), dens=.6)
for k in range(3):
    with ramka(-114.2 + .06 * k, 1586.6 - .05 * k, ZF, .06 * k), mebel(f'materac{k}', .9): box('metal', -1.0, 1.0, -.6, .6, .13 * k, .13 * k + .125, KOLK[(k + 1) % 4], dens=.6)
for x, y, c in ((-113.2, 1567.2, (1.05, .38, .08)), (-108.6, 1569.8, (1.05, .38, .08)), (-112.2, 1581.8, (1.2, 1.2, 1.15)), (-107.6, 1575.1, (1.05, .38, .08)), (-114.8, 1574.9, (.98, .75, .10))): kula(x, y, .125, .12, c, 'pilka', .12)
for x, y in ((-112.6, 1573.4), (-112.6, 1576.0), (-109.4, 1573.4), (-109.4, 1576.0)):
    with ramka(x, y, ZF, .1), mebel(f'pacholek{next(nr_)}', .1): box('metal', -.13, .13, -.13, .13, 0, .025, (1.1, .30, .05), dens=.4); tube('metal', [(0, 0, .02), (0, 0, .18), (0, 0, .30), (0, 0, .42)], [.095, .062, .040, .02], (1.2, .32, .05), 8, .4)
SKOK = (-111, 1579.2, 1583.0, 2.6, 1.15)      # odskocznia na środku sali: x, początek, koniec, szerokość, wysokość (web/podjazdy.js)
(xs, ya, yb, w_, hh) = SKOK; ns_ = 8; prof = lambda t: hh * t * t * (1.6 - .6 * t)
for k in range(ns_):
    a, b = k / ns_, (k + 1) / ns_; Y_ = lambda t: ya + (yb - ya) * t; u0, v0, u1, v1 = ZN['buk']; q('znak', [(xs - w_ / 2, Y_(a), ZF + prof(a) + .008), (xs + w_ / 2, Y_(a), ZF + prof(a) + .008), (xs + w_ / 2, Y_(b), ZF + prof(b) + .008), (xs - w_ / 2, Y_(b), ZF + prof(b) + .008)], (0, prof(a) - prof(b), Y_(b) - Y_(a)), (1.05, .98, .9), uv=[(u0 + (u1 - u0) * s, 1 - v1 + (v1 - v0) * t) for s, t in ((0, .1), (1, .1), (1, .9), (0, .9))], dens=.9)
    for s in (-1, 1): q('metal', [(xs + s * w_ / 2, Y_(a), ZF), (xs + s * w_ / 2, Y_(b), ZF), (xs + s * w_ / 2, Y_(b), ZF + prof(b)), (xs + s * w_ / 2, Y_(a), ZF + prof(a))], (s, 0, 0), KOLK[1], dens=.5)
q('metal', [(xs - w_ / 2, yb, ZF), (xs + w_ / 2, yb, ZF), (xs + w_ / 2, yb, ZF + hh), (xs - w_ / 2, yb, ZF + hh)], (0, 1, 0), KOLK[1], dens=.5); [lin(xs + k * .9 - .06, xs + k * .9 + .06, ya - 2.6, ya - .3, KOLK[3]) for k in (-1, 0, 1)]
gz_ = G(-102, 1578.5); PJ_ = [(-105.02, ZF), (-104.7, ZF), (-101.4, gz_ - .02)]      # wyjście na tyły: betonowy podjazd zamiast progu
for (xa, za), (xb, zb) in zip(PJ_, PJ_[1:]): q('plaster', [(xa, 1576.9, za), (xb, 1576.9, zb), (xb, 1580.1, zb), (xa, 1580.1, za)], (za - zb, 0, xb - xa), (.92, .91, .88), dens=.8); [q('plaster', [(xa, y, 12.6), (xb, y, 12.6), (xb, y, zb), (xa, y, za)], (0, s, 0), (.80, .79, .77), dens=.5) for y, s in ((1576.9, -1), (1580.1, 1))]
DOSW[:] = [(x, y, z, moc * 1.45 if moc < 41 else min(59, moc * 1.3) if moc < 60 else moc * 1.4) for x, y, z, moc in DOSW]
# ================= plan dla gry =================
_m = lambda x0, x1, y0, y1: [round(v, 3) for v in (y0 - OY, y1 - OY, x0 - OX, x1 - OX)]
WNETRZE = dict(o=[OX, OY], ea=[0, 1], eb=[1, 0], zf=ZF, gr=.3, w=44.0, g=36.0, otwory=OTW, meble=MEB, garaz=None, zas=4.6, trawnik=None,
    obrys=[_m(-138.4, -117, 1545, 1579.6), _m(-117, -105, 1562, 1589), _m(-145.6, -138.4, 1548.2, 1582.6), _m(-105, -101.2, 1577.3, 1579.7), _m(-142.8, -135.3, 1601.5, 1604.15)],
    mury=[_m(-138.6, -138.15, 1545, 1558), _m(-139, -117, 1544.9, 1545.3), _m(-138.4, DW_[0], 1557.85, 1558.1), _m(DW_[1], -128, 1557.85, 1558.1), _m(-128.25, -128, 1545, 1558.1), *[_m(-128.2, -127.8, y - .2, y + .2) for y in (1563.2, 1568.6, 1574.0)],
        _m(K1, C0, 1545, DK_[0]), _m(K1, C0, DK_[1], DS_[0]), _m(K1, C0, DS_[1], 1579.6), _m(K1, -117, 1551, CY0), _m(K1, -117, CY1, 1562.2), _m(-117.3, -116.6, 1545, 1562.2), _m(K1, GX0, DS_[0] - .3, DS_[0]), _m(K1, GX0, DS_[1], DS_[1] + .3), _m(-117, GX0, 1562, DS_[0]), _m(-117, GX0, DS_[1], 1589.4), _m(-117, -104.6, 1561.6, GY0), _m(-117, -104.6, GY1, 1589.4), _m(GX1, -104.6, 1562, 1577.2), _m(GX1, -104.6, 1579.8, 1589.4), _m(-138.6, K1, HY1, 1580),
        _m(-141.05, -138.3, 1579.45, 1582.7), _m(-141.05, -138.3, 1548, 1549)],
    niskie=[_m(-145.15, -142.45, y - .05, y + .05) for y in (1579.0, 1575.4, 1571.8, 1568.2, 1564.6, 1561)],      # poręcze schodów: w locie da się nad nimi przelecieć
    graty=[_m(-137.45, -133.55, 1577.8, 1578.55), _m(K1 - .44, K1, 1545.9, 1554.3), _m(K1 - .44, K1, 1558.0, 1571.0), _m(-138.1, -137.7, 1546, 1549.6)],
    pokoje=[_m(-138.2, -117.3, 1545.3, 1579.4), _m(-117.3, -105.3, 1562.3, 1588.7)], pulap=[[*_m(-117, -105, 1562, 1589), HG - .45], [*_m(-139, -117, 1545, 1580), HS]],
    podl=[[*_m(-138.5, -117, 1545, 1579.6), 0, 0], [*_m(-117, -104.9, 1562, 1589), 0, 0], [*_m(-105, -104.7, 1576.9, 1580.1), 0, 3.3], [*_m(-142.4, -138.4, 1548.6, 1579.5), 0, 4.2, .146 / .36]])
print('wnętrze', len(Q), 'rzeczy', len(MEB), 'otwory', len(OTW), flush=True)
