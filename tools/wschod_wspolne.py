# Wspólne klocki dla sektorów nad Narwią (sektor_marina.py, sektor_retmanska.py, sektor_szkola.py): domy z płotami wzdłuż ulic, pomosty, trzciny, las, drogi gruntowe. Wykonywane przez exec po „# ==== SCENA”.
from math import sin, cos, pi
exec((TU / 'sektor_narvil.py').read_text().split('def woda')[1].join(['def woda', '']).split('WODA_G =')[0]); exec('def krawedzie' + (TU / 'sektor_narvil.py').read_text().split('def krawedzie')[1].split('los = random')[0]); exec('def daleki' + (TU / 'sektor_narvil.py').read_text().split('def daleki')[1].split("for p in D['las']")[0])
wez('sektor_odwiert.py', 'BIA_', 'DEBY', 'DR', 'wal', 'nier', 'worki', 'toaleta', 'krag', 'pacholek', 'kontener', 'WZ_')
wez('pogodna_ulica.py', 'sztacheta', 'los5', 'SZT', 'STAL')
G = lambda x, y, d=0: g1(x, y) + d; PIA, CIEM = (1.16, 1.02, .81), (.74, .61, .45); HD = unary_union([b.buffer(.1) for b in BUD]); BETON = (.74, .73, .71); STALR = (.36, .20, .12)
ASF_ = lambda jasny=1: (1.35 * jasny, 1.35 * jasny, 1.38 * jasny); KOLP = [(.40, .23, .15), (.30, .32, .34), (.62, .60, .55), (.24, .30, .22)]
droga_ = lambda *n: [LineString(r['p']) for r in D['dro'] if r['n'] in n and LineString(r['p']).length > 3]
def nawierzchnie(jez, chod, grunt_, reszta=None):
    """jezdnie, chodniki, drogi gruntowe z koleinami i trawa; zwraca pole trawy"""
    ukladaj(jez.intersection(BLISKO), 'asphalt', ASF_(), 5, 1.0); ukladaj(jez.difference(BLISKO).intersection(TER), 'asphalt', ASF_(), 8, .5); ukladaj(chod, 'paving', (1.05, 1.0, .95), 4, .7, .09, .04, True)
    kol = unary_union([l.parallel_offset(o, 'left').buffer(.27) for l in grunt_ for o in (-.85, .85) if l.length > 4]).difference(unary_union([jez, HD])); pas_ = nier(unary_union([l.buffer(1.75) for l in grunt_]).simplify(.1), .28, .9) if grunt_ and unary_union([l.buffer(1.75) for l in grunt_]).geom_type == 'Polygon' else unary_union([nier(p, .28, .9) for l in grunt_ for p in [l.buffer(1.75)]]); pas_ = pas_.difference(unary_union([jez, HD])).intersection(LAD)
    ukladaj(kol.intersection(pas_), 'piach', CIEM, 2.5, .9, .005, .08); ukladaj(pas_.difference(kol), 'piach', PIA, 2.5, .9, .03, .07); return kol, pas_
def trawa(pole):
    b = pole.intersection(BLISKO); f = pole.difference(BLISKO); ukladaj(b, 'grass', ZIE, 6, .7, .03, .1) if b.area > .1 else None; ukladaj(f, 'grass', (.66, .74, .54), 10, .35, .03, .12) if f.area > .1 else None
def dno(okno): ukladaj(RZEKA.intersection(okno).intersection(RZEKA.boundary.buffer(22)), 'piach', (.7, .64, .52), 8, .3)
def ploty_ulicy(l, off=3.7, rodz=None, od=0, do=None, bramy=17):
    """płoty posesji wzdłuż ulicy: co działkę inny (siatka, sztachety, pręty, mur), z przerwą na wjazd"""
    O_ = Os(list(l.simplify(.3).coords)); do = do or O_.L
    for s in (-1, 1):
        t = od + 1
        while t < do - 2:
            r_ = random.Random(int(t * 7 + s * 131 + l.bounds[0])); dl = r_.uniform(.8, 1.25) * bramy; k = rodz if rodz is not None else r_.choice([0, 0, 1, 1, 2, 3, 4]); a, b = t, min(do - 1, t + dl); t = b
            pm = O_.pt((a + b) / 2, s * (off + 11))[:2]
            if BUDT.distance(Point(pm)) > 13 or k == 4: continue
            br = a + (b - a) * r_.uniform(.25, .6); kol = r_.choice(KOLP)
            for c, d in ((a, br), (br + 4.2, b)):
                if d - c < 1.2: continue
                n = max(1, int((d - c) / 5.5))
                for i in range(n):
                    p0, p1 = O_.pt(c + (d - c) * i / n, s * off)[:2], O_.pt(c + (d - c) * (i + 1) / n, s * off)[:2]
                    if math.dist(p0, p1) < .6 or not WOLNE.contains(LineString([p0, p1])): continue
                    if k == 0: siatka(p0, p1, 1.45)
                    elif k == 1: panele(p0, p1, 1.45, kol)
                    elif k == 2: pret(p0, p1, 1.4)
                    else: murek(p0, p1, 1.25, r_.choice([(1.15, 1.08, .95), (1.2, 1.2, 1.18), (1, .8, .7)]))
                    if r_.random() < .33 and k != 3: szpaler(O_.pt(c + (d - c) * i / n, s * (off + .8))[:2], O_.pt(c + (d - c) * (i + 1) / n, s * (off + .8))[:2], r_.uniform(1.4, 2.4), .8, .45)
def murek(a, b, h=1.2, tint=(1.15, 1.08, .95), mat='plaster'):
    L = math.dist(a, b); z0, z1 = g1(*a), g1(*b); an = math.atan2(b[1] - a[1], b[0] - a[0])
    with ramka(*a, 0, an):
        n = max(1, round(L / 3))
        for i in range(n): u, v = L * i / n, L * (i + 1) / n; z = z0 + (z1 - z0) * (i + .5) / n; box(mat, u, v, -.12, .12, z - .5, z + h, tint, 'du', dens=.5); box('roof', u - .02, v + .02, -.18, .18, z + h, z + h + .06, (.8, .5, .4), 'd', dens=.4)
def pomost(p, w=1.5, z=.55, kol=(.95, .72, .52), co=3.2, stary=0.):
    """drewniany pomost na palach; stary: ile desek brakuje"""
    for a, b in zip(p, p[1:]):
        L = math.dist(a, b); r_ = random.Random(int(a[0] * 10))
        with ramka(*a, 0, math.atan2(b[1] - a[1], b[0] - a[0])):
            for k in range(int(L / .16)):
                u = k * .16
                if r_.random() < stary: continue
                g_ = r_.uniform(.78, 1.12); q('deck', [(u, -w / 2, z), (u + .15, -w / 2, z), (u + .15, w / 2, z), (u, w / 2, z)], (0, 0, 1), tuple(g_ * v for v in kol), uv=[(-w / 4, u / 2), (-w / 4, u / 2 + .07), (w / 4, u / 2 + .07), (w / 4, u / 2)], dens=.5)
            for s in (-1, 1): q('deck', [(0, s * w / 2, z - .2), (L, s * w / 2, z - .2), (L, s * w / 2, z), (0, s * w / 2, z)], (0, s, 0), tuple(.62 * v for v in kol), dens=.4)
            for u in np.arange(.5, L + .1, co): [tube('deck', [(u, s * (w / 2 + .07), -2.2), (u, s * (w / 2 + .07), z + r_.uniform(.1, .5))], .075, tuple(.6 * v for v in kol), 7, .3) for s in (-1, 1)]
def brzeg(okno, krok=2.2, bez=None):
    """trzcina i olchy wzdłuż wody"""
    n = 0; bez = bez or Polygon()
    for l in getattr(RZEKA.boundary.intersection(okno), 'geoms', [RZEKA.boundary.intersection(okno)]):
        for s in np.arange(0, l.length, krok):
            p = l.interpolate(s)
            if bez.buffer(2.2).contains(p) or sin(p.y * .045) + .6 * sin(p.y * .13 + 1) < -.75: continue
            for _ in range(5):
                X, Y = p.x + los.uniform(-1.2, 2.2), p.y + los.uniform(-1.4, 1.4); a = los.uniform(0, 6.28)
                if not HD.contains(Point(X, Y)): kepa((X, Y, max(-.1, g1(X, Y)) + los.uniform(.5, .95)), los.uniform(.6, 1.05), (cos(a), sin(a), .2), los.choice([(.14, .16, .07), (.18, .17, .08), (.10, .14, .05)]), 'zw', (0, 0, 1), (0, 0, 1), .25); n += 1
    return n
def las(pola, zaj, gest=75, bl=30, sosna=.25):
    zp = shapely.prepared.prep(zaj); n = 0
    for P_ in pola:
        P_ = P_.intersection(TER.buffer(-1.5)).difference(RZEKA.buffer(2))
        for P1 in getattr(P_, 'geoms', [P_]):
            if P1.geom_type != 'Polygon' or P1.is_empty: continue
            x0, y0, x1, y1 = P1.bounds
            for _ in range(int((x1 - x0) * (y1 - y0) / gest)):
                x, y = los.uniform(x0, x1), los.uniform(y0, y1); q_ = Point(x, y)
                if not P1.contains(q_) or zp.contains(q_): continue
                n += 1; so = los.random() < sosna; h = los.uniform(9, 17)
                if TRASA.distance(q_) < bl: swierk(x, y, g1(x, y), h * .75) if so and los.random() < .4 else drzewo(x, y, g1(x, y), h * .8, 16)
                else: daleki(x, y, h, so)
                if los.random() < .22 and TRASA.distance(q_) < bl: krzak(x + 1.4, y + .8, los.uniform(.5, .9), los.uniform(.6, 1.2), [(.07, .10, .035), (.09, .13, .045)], 14)
    return n
def domy(pomin=()):
    for i, k in NR.items():
        b = BUD[k]
        if i in DOMY_ZR or i in pomin or b.area < 12 or not TER.contains(b.centroid): continue
        dom_z_obrysu(i) if b.area < 700 else dom_z_obrysu(i, 'plaster', BIA, (.35, .35, .36, 1), 2)
def lampy_ulicy(l, off=4.2, co=38, h=7, od=8, moc=3600):
    O_ = Os(list(l.simplify(.3).coords))
    for t in np.arange(od, O_.L - 3, co):
        x, y, _ = O_.pt(t, off)
        if not HD.buffer(.7).contains(Point(x, y)) and TER.contains(Point(x, y)): lampa(x, y, O_.kat(t) - pi / 2, h, (1, .74, .45), moc, 1.3)
def ogrody(n, zaj, okno):
    """drzewa owocowe i krzewy w ogrodach przy domach"""
    zp = shapely.prepared.prep(zaj); k = 0
    for _ in range(n * 6):
        b = los.choice(BUD); x, y = b.centroid.x + los.uniform(-19, 19), b.centroid.y + los.uniform(-19, 19); q_ = Point(x, y)
        if k >= n or not okno.contains(q_) or zp.contains(q_): continue
        k += 1; r_ = los.random()
        if r_ < .5: drzewo(x, y, g1(x, y), los.uniform(3.6, 7.5), 13)
        elif r_ < .62: swierk(x, y, g1(x, y), los.uniform(5, 10))
        elif r_ < .78: tuja(x, y, los.uniform(2.2, 4.2), .55)
        else: krzak(x, y, los.uniform(.5, .9), los.uniform(.7, 1.3), [(.08, .12, .04), (.10, .14, .05), (.12, .11, .05)], 16)
def paleta(x, y, a, z=None):
    with ramka(x, y, G(x, y) if z is None else z, a):
        k = tuple(1.7 * v for v in DR()); [box('deck', -.6, .6, v - .05, v + .05, 0, .10, k, dens=.4) for v in (-.35, 0, .35)]; [box('deck', -.60 + i * .2, -.60 + i * .2 + .145, -.4, .4, .10, .125, k, dens=.5) for i in range(6)]
_uk = ukladaj
def ukladaj(pol, *a, **k): return None if pol.is_empty or pol.area < .05 else _uk(pol, *a, **k)
