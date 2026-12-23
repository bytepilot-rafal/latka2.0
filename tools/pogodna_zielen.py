"""Zieleń sektora Pogodna: własny atlas (pogodna_liscie.py), świerki, tuje, klony i śliwa. Wykonywany przez pogodna.py przed domem i ulicą."""
if not (A / 'pogodna-liscie.webp').exists(): __import__('subprocess').run([sys.executable, str(Path(__file__).parent / 'pogodna_liscie.py'), str(A)], check=True)
POLE_ = {0: 5, 1: 7, 2: 0, 'sw': 0, 'zw': 1, 'tu': 2, 'tv': 3, 'kl': 4, 'sl': 6}      # dawne typy kęp i nowe pola atlasu
MIEK, PODST = [None], {}      # MIEK: (x, y, ile) środek uginanego krzewu i ułamek odległości podstawy od środka; PODST: czworokąt -> podstawa kępy
class miekki:
    def __init__(s, x=0, y=0, k=1.): s.m = (x, y, k)
    def __enter__(s): s.p = MIEK[0]; MIEK[0] = s.m
    def __exit__(s, *a): MIEK[0] = s.p
def kepa(p, r, n, kol, typ=0, ns=None, e=None, roz=.55):
    """kępa liści jak w klocki.py, ale z atlasu 4 x 2; e = kierunek gałązki"""
    n = Vector(n).normalized(); m = (n + Vector((R.uniform(-roz, roz), R.uniform(-roz, roz), R.uniform(-roz, roz)))).normalized(); a = (Vector(e) - m * m.dot(Vector(e))).normalized() if e else m.orthogonal().normalized(); b = m.cross(a)
    if not e: t = R.uniform(0, 6.283); a, b = a * math.cos(t) + b * math.sin(t), b * math.cos(t) - a * math.sin(t)
    if R.random() < .5: b = -b
    P_ = Vector(p); g = R.uniform(.78, 1.22); k = POLE_[typ]; u0, u1 = (k % 4 + .006) / 4, (k % 4 + .994) / 4; v0, v1 = (k // 4 + .006) / 2, (k // 4 + .994) / 2; s = tuple((n * .8 + m * .3 + Vector((0, 0, .15))).normalized()) if ns is None else ns
    if e: P_ = P_ + a * r * .92
    if MIEK[0]: X, Y, k_ = MIEK[0]; W_ = fp(tuple(P_)); bx, by = X + (W_[0] - X) * k_, Y + (W_[1] - Y) * k_; PODST[len(Q)] = (bx, by, g1(bx, by))
    q('krzew' if MIEK[0] else 'lisc', [tuple(P_ - a * r - b * r), tuple(P_ + a * r - b * r), tuple(P_ + a * r + b * r), tuple(P_ - a * r + b * r)], tuple(m), tuple(k * g for k in kol), uv=[(u0, v0), (u1, v0), (u1, v1), (u0, v1)], dens=0, ns=[s] * 4)
klocki.kepa = kepa
class ogrodz:
    """ogrodzenie, które kładzie się przed motorem jak krzaki: części dostają materiał plot (podstawa pod każdym wierzchołkiem) albo brama (zawias x, y i strona)"""
    def __init__(s, zawias=None): s.z = zawias
    def __enter__(s): s.n = len(Q)
    def __exit__(s, *a):
        for i in range(s.n, len(Q)):
            if Q[i][0] not in ('metal', 'deck'): continue
            Q[i] = ('brama' if s.z else 'plot', *Q[i][1:])
            if s.z: PODST[i] = s.z
WJAZD = Point(-213, 1215); odl5 = lambda x, y: min(SP5.distance(Point(x, y)), WJAZD.distance(Point(x, y)) + 12)
sza = lambda a, z, f: .5 + .25 * math.sin(a * 2 + z * 2.1 + f) + .25 * math.sin(a * 3 - z * 3.7 + f * 2.3)      # nierówny obrys korony
def swierk(x, y, z, h=6):
    """świerk: piętra opadających gałęzi z atlasu drobnych igieł, nierówny obrys, ciemny środek"""
    bl = odl5(x, y) < 52; f0 = R.uniform(0, 6)
    with ramka(x, y, z, R.uniform(0, 6)):
        c = R.choice([(.036, .050, .031), (.032, .045, .033), (.042, .054, .030)]); tube('metal', [(0, 0, -.3), (0, 0, h * .55)], [.10, .05], (.2, .15, .1), 5, .25); tube('grass', [(0, 0, h * v) for v in (.10, .22, .60, .90)], [h * v for v in (.05, .075, .045, .012)], (.16, .24, .15), 5, .25)
        n = round(h * 1.45 + 3) if bl else round(h * .62 + 3); z0 = .05
        for k in range(n):
            f = (k + .5 * R.random()) / n; zz = h * (z0 + (.98 - z0) * f); sr = h * .235 * (1 - f) ** .80 + .14; m = max(3, round(2 * math.pi * sr * .78 / (.62 if bl else 1.15))); fz = R.uniform(0, 6.28)
            for i in range(m):
                a = fz + (i + R.uniform(-.3, .3)) * 2 * math.pi / m; rr = sr * (.66 + .62 * sza(a, zz, f0)) * R.uniform(.88, 1.10); ca, sa = math.cos(a), math.sin(a); s_ = min(max(rr * .46, .20), .62 if bl else .95); op = -.42 + .75 * f; g = R.uniform(.72, 1.25); ns = tuple(Vector((ca * .75, sa * .75, .5)).normalized())
                kepa((ca * (rr - 1.8 * s_), sa * (rr - 1.8 * s_), zz + .1 * s_), s_, (-ca * op * .8 + ca * .25, -sa * op * .8 + sa * .25, 1), tuple(v * g for v in c), 'sw', ns, (ca, sa, op), .30)
                if R.random() < (.8 if bl else .5): b = a + R.uniform(-.3, .3); cb, sb = math.cos(b), math.sin(b); s2 = s_ * R.uniform(.75, 1.0); kepa((cb * rr * .62, sb * rr * .62, zz + s2 * .5), s2, (cb, sb, .35), tuple(v * g * .72 for v in c), 'zw', ns, (cb * .55, sb * .55, -.85), .45)      # zwisające gałązki zasłaniają pień
        kepa((0, 0, h * .90), h * .045 + .08, (1, 0, .1), c, 'sw', (.6, 0, .8), (0, 0, 1), .1); kepa((0, 0, h * .90), h * .045 + .08, (0, 1, .1), c, 'sw', (0, .6, .8), (0, 0, 1), .1)
def tuja(x, y, h, r, z=None, kol=None):
    """kolumnowa tuja: gęste płaskie łuski ułożone pionowo, lekko nierówna kolumna"""
    z = g1(x, y) if z is None else z; d_ = odl5(x, y); bb, bl = d_ < 19, d_ < 52; f0 = R.uniform(0, 6)
    sr_ = ramka(x, y, z, R.uniform(0, 6)); mk_ = h <= 3.02
    with sr_, (miekki(x, y, .35) if mk_ else ramka(0, 0)):
        pr = lambda v: r * (min(1, .74 + v * 2) if v < .13 else max(0, 1 - ((v - .13) / .87) ** 1.7) ** .75 + .03)
        if not mk_: tube('grass', [(0, 0, h * v) for v in (.02, .15, .5, .8)], [pr(v) * .55 for v in (.02, .15, .5, .8)], (.20, .30, .14), 6, .25)
        c = R.choice([(.054, .072, .032), (.048, .066, .034), (.060, .076, .032)]); m = int(h * r * (165 if bb else 84 if bl else 17)); s0 = .145 if bb else .205 if bl else .42
        if mk_:      # zamiast twardego rdzenia ciemne kępy w środku
            for i in range(6 if bl else 3): v = (i + .3) / (6 if bl else 3); a = i * 1.57; kepa((0, 0, h * v * .85), max(r * .8, h * .09), (math.cos(a), math.sin(a), 0), tuple(k * .4 for k in c), 'tv', (math.cos(a), math.sin(a), .2), (0, 0, 1), .1)
        for i in range(m):
            v = 1 - (1 - (i + .5) / m) ** .85; a = i * 2.39996 + R.uniform(-.25, .25); d = pr(v) * (.62 + .30 * sza(a, h * v, f0)) * R.uniform(.88, 1.08); ca, sa = math.cos(a), math.sin(a); s = s0 * R.uniform(.75, 1.2) * (1.05 - .3 * v); g = .62 + .5 * sza(a, h * v, f0) * R.uniform(.8, 1.2)
            kepa((ca * d, sa * d, h * v * .97 - s * .6), s, (ca, sa, .12), tuple(k * g for k in c), 'tu' if i % 2 else 'tv', tuple(Vector((ca, sa, .30)).normalized()), (ca * .22 + R.uniform(-.18, .18), sa * .22 + R.uniform(-.18, .18), 1), .35)
def drzewo(x, y, z, h=7, galezie=26, lampki=None, lis=None):
    """drzewo liściaste: korona z kilku nierównych, zachodzących na siebie obłoków drobnych liści"""
    lis = lis or (ZLOTE if R.random() < .16 else ZIEL); kl_ = R.choice(lis); c = R.choice([(.20, .16, .13), (.16, .14, .13), (.26, .23, .2)]); r = h * .021; f0 = R.uniform(0, 6)
    with ramka(x, y, z, R.uniform(0, 6)):
        ox, oy = R.uniform(-.05, .05) * h, R.uniform(-.05, .05) * h; tube('metal', [(0, 0, -.4), (ox * .3, oy * .3, h * .30), (ox, oy, h * .72)], [r * 1.35, r, r * .35], c, 6, .35); nl = 5 + galezie // 6; ob = [(ox, oy, h * .80, h * R.uniform(.15, .19))]
        for i in range(nl): t = (i + R.uniform(.1, .9)) / nl; a = i * 2.39996 + R.uniform(-.5, .5); D_ = h * (.29 - .20 * t) * R.uniform(.7, 1.25); ob.append((ox + D_ * math.cos(a), oy + D_ * math.sin(a), h * (.42 + .42 * t) * R.uniform(.95, 1.05), h * R.uniform(.09, .16)))
        for X, Y, Z_, q_ in ob[1:]: zp = h * R.uniform(.26, .30) + (Z_ - h * .4) * .55; k = zp / (h * .72); p0 = (ox * k, oy * k, zp); m = ((p0[0] + X) / 2, (p0[1] + Y) / 2, (zp + Z_) / 2 - h * .02); tube('metal', [p0, m, (X, Y, Z_)], [r * .45, r * .28, .012], c, 3, .12)
        ile = max(4, round((galezie * 2.6 + 26) / len(ob)))
        for X, Y, Z_, q_ in ob:
            for i in range(ile):
                u = 1 - 1.75 * (i + .5) / ile; a = i * 2.39996 + f0; cu = math.sqrt(max(0, 1 - u * u)); d = Vector((cu * math.cos(a), cu * math.sin(a), u * .82)); w = q_ * R.uniform(.45, 1.15); p = Vector((X, Y, Z_)) + d * w; o_ = p - Vector((ox, oy, h * .62)); wn = min(1, o_.length / (h * .34)); cie = (.42 + .62 * wn) * (.70 + .42 * min(1, max(0, (p.z / h - .38) / .5))); nn = (d * .55 + o_.normalized() * .55 + Vector((R.uniform(-.35, .35), R.uniform(-.35, .35), .1))).normalized()
                kepa(tuple(p), q_ * R.uniform(.62, .95), tuple(d), tuple(v * cie for v in (kl_ if R.random() < .75 else R.choice(lis))), 'kl', tuple(nn), None, .8)
def sliwa(x, y, h, n=9, kol=((.085, .040, .045), (.10, .045, .05), (.07, .035, .035))):
    """śliwa czerwonolistna: widać gałęzie i to, co za nimi"""
    with ramka(x, y, g1(x, y), R.uniform(0, 6)):
        K_ = (.17, .13, .12); tube('metal', [(0, 0, -.3), (.03, .05, h * .22), (.0, .08, h * .42)], [.055, .045, .03], K_, 6, .35)
        for i in range(n):
            a = i * 2.39996 + R.uniform(-.3, .3); L = h * R.uniform(.34, .52); zp = h * (.18 + .24 * i / n); u = R.uniform(1.1, 2.0); p = Vector((0, .05, zp)); k = Vector((math.cos(a), math.sin(a), u)).normalized(); m = p + k * L * .5; e = p + k * L + Vector((0, 0, -.05 * L)); tube('metal', [tuple(p), tuple(m), tuple(e)], [.022, .015, .006], K_, 4, .2)
            for t, s in ((.45, .15), (.72, .17), (1.0, .15)): b = p + k * L * t; kepa(tuple(b + Vector((R.uniform(-.1, .1), R.uniform(-.1, .1), 0))), h * s * R.uniform(.8, 1.15), (k.x, k.y, .4), R.choice(kol), 'sl', None, None, .9)
