"""Światła i moduły na elewacjach: z gotowej siatki miasta wyciąga ściany domów, okna i krawędzie dachów, a potem rozstawia listwy LED, szyldy, ekrany, klimatyzatory, kanały, anteny i panele słoneczne.
Użycie: python neon.py <web/assets> [--plan <plik.png>]   →   neon.json (web/neon.js rysuje z niego instancje). Uruchamiać po zmianie domów w siatce miasta lub sektora.
Pola: l listwy [x,y,z,x2,y2,z2,kąt normalnej,barwa,rodzaj], s szyldy [x,y,z,kąt,szer,wys,numer,barwa,rodzaj], e ekrany [x,y,z,kąt,szer,wys,rodzaj], m moduły {nazwa: [x,y,z,kąt,skala]}, b domy [x,y,promień,barwa]"""
import json, zlib, base64, sys, math, random, numpy as np
from collections import defaultdict
from pathlib import Path
from shapely.geometry import Polygon, box, Point, LineString
from shapely.ops import unary_union
from shapely.strtree import STRtree
A = Path(sys.argv[1]); MIEJSCA = ('miasto', 'plaza', 'netto', 'warszawska', 'nasielska', 'retmanska', 'wlad', 'marina', 'narvil'); random.seed(7)
def czyt(N):
    I = json.load(open(A / ('street.json' if N == 'miasto' else f'{N}.json'))); raw = np.frombuffer(zlib.decompress(base64.b64decode(json.load(open(A / ('street-mesh.json' if N == 'miasto' else f'{N}-siatka.json')))[0])), 'u1')
    for p in I['parts']:
        if p.get('dyn') or p['mat'] not in ('plaster', 'brick', 'glass', 'roof', 'sign'): continue
        m = p['quads'] * 4; k = p['off']; D = {}
        for nm, c in (('p', 3), ('u', 2), ('l', 2), ('r', 3)):
            a = np.empty((m, c))
            for j in range(c): a[:, j] = p[nm][0][j] + np.cumsum(raw[k:k + m].astype('u2') + (raw[k + m:k + 2 * m].astype('u2') << 8), dtype='u2').astype('u2') * p[nm][1][j]; k += 2 * m
            D[nm] = a.reshape(-1, 4, c)
        n = raw[k:k + 3 * m].reshape(3, m).astype('i1').T.astype(float).reshape(-1, 4, 3) / 127; k += 3 * m; c = raw[k:k + 4 * m].reshape(4, m).T.reshape(-1, 4, 4); yield p['mat'], np.stack([D['p'][..., 0], -D['p'][..., 2], D['p'][..., 1]], -1), np.stack([n[..., 0], -n[..., 2], n[..., 1]], -1), D['r'], c
SC, OK, DA, ZN = defaultdict(list), [], [], []
for N in MIEJSCA:
    for mat, P, n, r, c in czyt(N):
        for i in range(len(P)):
            nz = n[i, 0, 2]
            if mat == 'roof':
                if nz > .3: DA.append((P[i], n[i, 0]))
                continue
            if abs(nz) > .15: continue
            a = math.atan2(n[i, 0, 1], n[i, 0, 0]); u = np.array([math.cos(a), math.sin(a)]); d = P[i, :, :2].mean(0) @ u
            if mat == 'sign': ZN.append(P[i].mean(0)); continue
            t = np.array([-u[1], u[0]]); q = Polygon([(p[:2] @ t, p[2]) for p in P[i]]).buffer(0)
            if q.area < .02: continue
            if mat == 'glass':
                if q.area > .25: OK.append((round(math.degrees(a)), d, q, P[i, :, :2].mean(0)))
                continue
            SC[(N, round(math.degrees(a)) % 360, round(d / .06), tuple(int(v) // 6 for v in c[i, 0, :3]), mat)].append((q, r[i, 0, 2], a, d))
DK = np.array([p.mean(0) for p, _ in DA]); ZN = np.array(ZN); drogi = json.load(open(A / 'ruch.json')) if (A / 'ruch.json').exists() else None
okna = defaultdict(list)
for a, d, q, s in OK: okna[a % 360].append((d, q, s))
M_ = json.load(open(Path(__file__).parent / 'mapa.json')); KOSC = unary_union([Polygon(b['p']).buffer(1.5) for b in M_['budynki'] if any(w in (b['k'] + ' ' + b['n']).lower() for w in ('church', 'kośc', 'chapel', 'cemet'))] or [Point(1e6, 0)])
E_ = []      # elewacje: płaszczyzna, obrys, okna
for (N, ka, _, kol, mat), L in SC.items():
    a, d = L[0][2], L[0][3]; u = np.array([math.cos(a), math.sin(a)]); t = np.array([-u[1], u[0]]); W = unary_union([q.buffer(.03) for q, *_ in L])
    for g in getattr(W, 'geoms', [W]):
        x0, z0, x1, z1 = g.bounds
        if x1 - x0 < 1.6 or z1 - z0 < 2.3 or g.area < 5: continue
        zg = float(np.median([q[1] for q in L])); s = d * u + (x0 + x1) / 2 * t
        if KOSC.contains(Point(s)): continue
        O = [q for da in (-1, 0, 1) for dd, q, _ in okna[(ka + da) % 360] if -.45 < dd - d < .12 and q.intersects(box(x0, z0, x1, z1))]; E_.append(dict(N=N, a=a, d=d, u=u, t=t, g=g, b=(x0, z0, x1, z1), zg=zg, O=O, kol=kol, mat=mat, s=s))
tr = STRtree([Point(e['s']) for e in E_]); print('elewacje', len(E_), 'z oknami', sum(1 for e in E_ if e['O']))
# ---- domy: elewacje tej samej barwy stykające się narożnikami ----
rod = list(range(len(E_)))
def kor(i):
    while rod[i] != i: rod[i] = rod[rod[i]]; i = rod[i]
    return i
KON = [np.array([e['d'] * e['u'] + e['b'][0] * e['t'], e['d'] * e['u'] + e['b'][2] * e['t']]) for e in E_]
kt = STRtree([Point(p) for k in KON for p in k])
for i, k in enumerate(KON):
    for p in k:
        for j in kt.query(Point(p).buffer(.9)): j = int(j) // 2; (E_[i]['kol'] == E_[j]['kol'] and E_[i]['N'] == E_[j]['N']) and rod.__setitem__(kor(i), kor(j))
D_ = defaultdict(list)
for i, e in enumerate(E_): D_[kor(i)].append(e)
D_ = [L for L in D_.values() if any(e['O'] for e in L) and sum(e['g'].area for e in L) > 30]; print('domy', len(D_))
# ---- ulice: odległość elewacji od jezdni ----
G = json.load(open(A / 'street.json'))['teren']; T_ = np.frombuffer(zlib.decompress(base64.b64decode(json.load(open(A / 'teren.json'))[0])), 'u1'); n_ = G['nx'] * G['ny']; WW, LL = 2 * (G['nx'] - 1), 2 * (G['ny'] - 1); NAW = (T_[2 * n_:2 * n_ + WW * LL].reshape(LL, WW) >> 4); MAS = T_[2 * n_:2 * n_ + WW * LL].reshape(LL, WW) & 3
def naw(x, y): i, j = int(x - G['x']), int(y - G['y']); return int(NAW[j, i]) if 0 <= i < WW and 0 <= j < LL else -1
def jezdnia(e, D=14):      # ile metrów od elewacji do asfaltu, licząc prosto przed siebie
    for k in range(1, D):
        p = e['s'] + e['u'] * k
        if naw(*p) == 1: return k
    return 99
l, s_, ek, m, b_ = [], [], [], defaultdict(list), []; R = lambda v: round(float(v), 2)
def pkt(e, t, z, wys): p = (e['d'] + wys) * e['u'] + t * e['t']; return R(p[0]), R(p[1]), R(z)
def listwa(e, t0, z0, t1, z1, kol, rodz, wys=.05): l.append([*pkt(e, t0, z0, wys), *pkt(e, t1, z1, wys), round(e['a'], 3), kol, rodz])
SZY = []
for L in D_:
    c = np.mean([e['s'] for e in L], 0); zg = min(e['zg'] for e in L); top = max(e['b'][3] for e in L); h_ = int(abs(c[0] * 13.7 + c[1] * 7.1)) % 97; kol = [0, 1, 0, 2, 1, 3, 0, 4][h_ % 8]; kol2 = [1, 0, 2, 0, 3, 1, 5, 0][h_ % 8]; prom = max(float(np.hypot(*(e['s'] - c))) for e in L) + 4; b_.append([R(c[0]), R(c[1]), R(zg), R(prom), kol]); styl = h_ % 5; blisko = min(jezdnia(e) for e in L)
    for e in L:
        x0, z0, x1, z1 = e['b']; zg_ = max(e['zg'], z0); W = x1 - x0; g = e['g'].simplify(.05); jz = jezdnia(e); X = list(g.exterior.coords); ccw = g.exterior.is_ccw; O = e['O']
        # górna krawędź ściany, także skośna pod szczytem dachu
        for (ax, az), (bx, bz) in zip(X, X[1:]):
            if not ccw: ax, az, bx, bz = bx, bz, ax, az
            dl = math.hypot(bx - ax, bz - az)
            if dl < 1.1 or bx - ax > -.35 * dl or min(az, bz) < zg_ + 2.25: continue      # idziemy przeciwnie do zegara, więc góra biegnie w lewo
            if any(abs(q.bounds[1] - (az + bz) / 2) < .1 and min(ax, bx) - .1 < q.centroid.x < max(ax, bx) + .1 for q in O): continue      # to parapet, nie dach
            k = .10 / dl; listwa(e, ax + (bx - ax) * k, az - .16, bx + (ax - bx) * k, bz - .16, kol, 0)
        # narożniki
        if styl in (0, 3) and z1 - zg_ > 3.2:
            for t in (x0 + .07, x1 - .07):
                zz = [z for z in (z1 - .2,) if g.contains(Point(t, z - .05))]; zt = zz[0] if zz else None
                if zt is None:
                    kr = g.intersection(LineString([(t, z0), (t, z1)])); zt = kr.bounds[3] - .2 if not kr.is_empty else None
                if zt and zt - zg_ > 2.6: listwa(e, t, zg_ + .25, t, zt, kol2, 1)
        # pas światła między piętrami i nad oknami
        if O and W > 4 and styl in (1, 2, 4):
            gz = sorted(set(round(q.bounds[3] * 5) / 5 for q in O)); gz = [z for i, z in enumerate(gz) if not i or z - gz[i - 1] > 1.2]
            for z in gz[:-1] if len(gz) > 1 else gz:
                zp = z + .32; kr = g.buffer(-.12).intersection(LineString([(x0, zp), (x1, zp)])); cz = [q for q in getattr(kr, 'geoms', [kr]) if q.length > 1.5 and q.geom_type == 'LineString']
                for q in cz:
                    if not any(o.intersects(q) for o in O): (ax, _), (bx, _) = q.coords[0], q.coords[-1]; listwa(e, ax, zp, bx, zp, kol2, 2)
        # ramy wokół okien
        if styl == 2 or styl == 0 and jz < 14:
            for q in O:
                a0, h0, a1, h1 = q.bounds
                if a1 - a0 > 3.2 or h1 - h0 < .7: continue
                a0 -= .10; a1 += .10; h0 -= .06; h1 += .10; [listwa(e, *v, kol2, 3, .03) for v in ((a0, h0, a0, h1), (a1, h1, a1, h0), (a1, h1, a0, h1))]
        # moduły techniczne: pod oknami piętra, między oknami, przy ziemi od podwórza
        wol = lambda t, z, w, h: g.contains(box(t - w / 2, z - h / 2, t + w / 2, z + h / 2)) and not any(o.buffer(.1).intersects(box(t - w / 2, z - h / 2, t + w / 2, z + h / 2)) for o in O)
        zaj = []
        def stan(naz, t, z, w, h, sk=1.):
            if not wol(t, z, w, h) or any(abs(t - q[0]) < (w + q[2]) / 2 + .06 and abs(z - q[1]) < (h + q[3]) / 2 + .06 for q in zaj): return False
            zaj.append((t, z, w, h)); m[naz].append([*pkt(e, t, z, 0), round(e['a'], 3), R(sk)]); return True
        for o in O:
            a0, h0, a1, h1 = o.bounds
            if h0 > zg_ + 2.6 and random.random() < .42: stan('klima', (a0 + a1) / 2 + random.uniform(-.2, .2), h0 - .48, .95, .66)
        for _ in range(int(W / 3.2)):
            t = random.uniform(x0 + .5, x1 - .5); r_ = random.random()
            if r_ < .45:
                if z1 - zg_ > 4: stan('kanal', t, zg_ + 2.0 + 1.2, .30, 2.6)
            elif r_ < .75: stan('skrzynka', t, zg_ + 1.35, .6, .8)
            else: stan('czerpnia', t, min(z1 - .8, zg_ + 2.9), .75, .55)
        # szyld wystający prostopadle z elewacji albo ekran
        if jz < 13 and W > 4.5 and z1 - zg_ > 3.4:
            wz = lambda p, r: len(ZN) and np.min(np.hypot(ZN[:, 0] - p[0], ZN[:, 1] - p[1])) < r
            for _ in range(14):
                t = random.uniform(x0 + .4, x1 - .4); h = min(random.choice((1.5, 1.9, 2.4)), z1 - zg_ - 2.75)
                if h < 1.1: break
                z = min(zg_ + 2.75 + h / 2, z1 - h / 2 - .1); p = pkt(e, t, z, 0)
                if wz(p, 3.4) or any(math.hypot(p[0] - q[0], p[1] - q[1]) < 11 for q in SZY) or any(o.intersects(box(t - .10, z - h / 2, t + .10, z + h / 2)) for o in O): continue
                SZY.append(p); s_.append([*p, round(e['a'], 3), R(h * .32 if h > 1.7 else .62), R(h), len(s_) % 12, random.choice((0, 1, 2, 3, 5)), 0]); break
            if W > 6 and z1 - zg_ > 5 and len(ek) < 40:
                for _ in range(20):
                    w, h = random.choice(((2.4, 1.35), (3.2, 1.8), (1.5, 2.4))); t = random.uniform(x0 + w / 2 + .3, x1 - w / 2 - .3); z = random.uniform(zg_ + 3.0 + h / 2, max(zg_ + 3.01 + h / 2, z1 - h / 2 - .35)); p = pkt(e, t, z, 0)
                    if z + h / 2 < z1 - .25 and wol(t, z, w + .3, h + .3) and not wz(p, 2.6) and not any(math.hypot(p[0] - q[0], p[1] - q[1]) < 30 for q in ek): ek.append([*p, round(e['a'], 3), w, h, len(ek) % 5]); break
# ---- dachy: anteny na kalenicach, panele słoneczne na połaciach od południa ----
if len(DK):
    for x, y, zg, pr, k in b_:
        w = np.where(np.hypot(DK[:, 0] - x, DK[:, 1] - y) < pr)[0]
        if not len(w): continue
        q = max(w, key=lambda i: DA[i][0][:, 2].max()); v = DA[q][0]; v = v[v[:, 2].argmax()]
        if random.random() < .5: m[random.choice(('antena', 'antena', 'talerz'))].append([R(v[0]), R(v[1]), R(v[2]), R(random.uniform(0, 6.28)), R(random.uniform(.85, 1.25))])
        for i in w:
            P, n = DA[i]; ar = .5 * np.linalg.norm(np.cross(P[2] - P[0], P[3] - P[1]))
            if ar < 7 or n[2] > .97 or n[1] > .2 or random.random() < .55: continue
            c = P.mean(0); a = math.atan2(n[1], n[0]); m['panel'].append([R(c[0] + n[0] * .04), R(c[1] + n[1] * .04), R(c[2] + n[2] * .04), round(a, 3), 1., round(math.asin(n[2]), 3)])
s_[:] = [q for q in s_ if all(math.hypot(q[0] - w[0], q[1] - w[1]) > w[4] / 2 + 1.1 for w in ek)]      # szyld nie zasłania ekranu
nar, l2 = [], []
for q in l:      # na styku dwóch domów zostaje jedna listwa narożna
    if q[8] == 1:
        if any(abs(q[0] - w[0]) + abs(q[1] - w[1]) < .55 for w in nar): continue
        nar.append(q)
    l2.append(q)
l[:] = l2
print('listwy', len(l), 'szyldy', len(s_), 'ekrany', len(ek), {k: len(v) for k, v in m.items()}); json.dump(dict(l=l, s=s_, e=ek, m=m, b=b_), open(A / 'neon.json', 'w'), separators=(',', ':')); print((A / 'neon.json').stat().st_size // 1024, 'KB')
if '--plan' in sys.argv:
    from PIL import Image, ImageDraw
    X0, Y0, K = -300, -420, 2.2; im = Image.new('RGB', (1500, 1700), (12, 12, 18)); dr = ImageDraw.Draw(im); BAR = [(40, 220, 255), (255, 50, 190), (255, 150, 30), (150, 80, 255), (60, 255, 140), (255, 60, 60)]; f = lambda x, y: ((x - X0) * K, 1700 - (y - Y0) * K)
    for q in l: dr.line([f(q[0], q[1]), f(q[3], q[4])], BAR[q[7]], 2)
    for q in s_: x, y = f(q[0], q[1]); dr.ellipse((x - 3, y - 3, x + 3, y + 3), (255, 255, 0))
    for q in ek: x, y = f(q[0], q[1]); dr.rectangle((x - 4, y - 4, x + 4, y + 4), (255, 255, 255))
    im.save(sys.argv[sys.argv.index('--plan') + 1])
