"""Centrum Warszawy na drugim brzegu Narwi w wersji do latania: te same wieżowce, które widać z miasteczka, ale ze wszystkimi ścianami i dachami,
do tego drugi szpaler za aleją, zabudowa przy bulwarze, drzewa i latarnie. Ulice rysuje shader (web/centrum.js), tu jest tylko geometria i siatka wysokości do zderzeń.
Użycie: python tools/centrum.py web/assets"""
import sys, json, math, zlib, base64, random, numpy as np
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import klocki; from klocki import ramka
from miasto import miasto, STYL, NEON
A = Path(sys.argv[1]); info = json.loads((A / 'street.json').read_text()); U = random.Random(11).uniform; LOS = random.Random(23); Z0 = 2.6
klocki.Q.clear()
SIGNS = [dict(uv=(0, 0, 1, 1), asp=3.)] * 16      # szyldy zostają w starym drugim planie
def q(mat, *a, **k):
    if mat == 'tower': klocki.q(mat, *a, **k)
# znacznik elewacji w kanale A: 96 + barwa neonu * 8 + rodzaj ekranu * 2 + (1, gdy ściana jest płaska i ma krawędzie); shader web/szklo.js to rozkodowuje
BUD = []
def bud(fn, *a, ak=0, led=0, **k): i = len(klocki.Q); fn(*a, **k); BUD.append((i, len(klocki.Q), ak, led))
LISC = (9, 9)      # wymiar ściany jako znacznik: shader poznaje po nim liście
def ustaw(F):
    f = lambda n: F[n]; BIEL, ZLO = f('BIEL_N'), f('ZLO')
    with ramka(600, 230, 0, -math.pi / 2):
        AK = dict(pkin=(2, 0), zlota44=(0, 0), intercontinental=(4, 0), varso=(1, 1), marriott=(3, 0), spire=(0, 2), skyliner=(1, 0), unit=(5, 3), rondo1=(5, 1), q22=(0, 0), trade_tower=(2, 2))
        for n, x, y, s in (('pkin', 30, 120, .74), ('zlota44', 128, 96, .72), ('intercontinental', 176, 130, .70), ('varso', -92, 128, .70), ('marriott', -168, 96, .72), ('spire', 258, 128, .72), ('skyliner', 338, 150, .70), ('unit', 392, 120, .70), ('rondo1', -246, 120, .70), ('q22', -306, 140, .72), ('trade_tower', 452, 140, .72)): bud(f(n), x, y, s, ak=AK[n][0], led=AK[n][1])
    with ramka(805, 230, 0, -math.pi / 2):      # drugi szpaler za aleją
        ROD = ['biurowiec', 'oxford', 'skos', 'biurowiec', 'blizniaki', 'biurowiec', 'osmiokat', 'oxford']; k = 0; x = -480
        while x < 470:
            w, d = U(20, 30), U(16, 22); h = U(48, 118) * (1.32 if k % 3 == 0 else .95); bud(f(ROD[k % 8]), x + w / 2, d / 2, w, d, h, LOS.choice((BIEL, (1, .06, .5), (.05, .7, 1), None)), ak=k * 5 % 6, led=(0, 1, 0, 2, 0, 3)[k % 6]); x += w + U(9, 24); k += 1
        x = -500
        while x < 480: w, d = U(24, 40), U(16, 24); bud(f(LOS.choice(('biurowiec', 'blok', 'oxford'))), x + w / 2, 58 + d / 2, w, d, U(40, 88), ak=LOS.randrange(6), led=LOS.choice((0, 0, 1, 2))); x += w + U(14, 34)
    with ramka(600, 230, 0, -math.pi / 2):      # niska zabudowa przy bulwarze
        x = -340; k = 0
        while x < 470:
            w, d = U(20, 34), 13
            if not (-22 < x + w / 2 < 82) and not any(abs(x + w / 2 - p) < w / 2 + 9 for p in (-207, -35, 97, 200, 314, 422)): bud(f('blok' if k % 2 else 'biurowiec'), x + w / 2, 51, w, d, U(20, 40), ak=k % 6)
            x += w + U(8, 22); k += 1
# trzeci szpaler: najwyższe wieże w tle, śmielsze kształty, których w prawdziwej Warszawie jeszcze nie ma
def wieze(F):
    loft, prost, elipsa, zaokr, bryla, srodek, opaska, maszt, lampa = (F[k] for k in ('loft', 'prost', 'elipsa', 'zaokr', 'bryla', 'srodek', 'opaska', 'maszt', 'lampa')); SZ = lambda g=.5, r=.5: (r, STYL['szklo'], g)
    def obr(P, x, y, a): c, s_ = math.cos(a), math.sin(a); return [(x + (p[0] - x) * c - (p[1] - y) * s_, y + (p[0] - x) * s_ + (p[1] - y) * c) for p in P]
    def neon(P, z, h=.7, c=(1, .1, .55)): loft([(p[0] * 1, p[1]) for p in P], z, P, z + h, c, 'neon')
    def skret(x, y, w, h, a, c, r=.5):      # wieża skręcona wokół osi
        n = 22; R_ = lambda k: obr(zaokr(x, y, w * (1 - .22 * k / n), w * (1 - .22 * k / n), w * .2, 3), x, y, a * (k / n) ** 1.2)
        for k in range(n): loft(R_(k), h * k / n, R_(k + 1), h * (k + 1) / n, SZ(.5, r), W0=6)
        for k in range(1, n + 1, 3): neon(obr(zaokr(x, y, w * (1 - .22 * k / n) + .5, w * (1 - .22 * k / n) + .5, w * .2, 3), x, y, a * (k / n) ** 1.2), h * k / n, .55, c)
        maszt(x, y, h, 26, .5, 0, True)
    def iglica(x, y, w, h, c, r=.5):      # kryształ zwężany stopniami, każdy stopień z pierścieniem światła
        P = lambda q: elipsa(x, y, w / 2 * q, w / 2 * q, 8); Z = (0, .34, .58, .76, .9, 1); K = (1, .92, .78, .60, .40, .06)
        for i in range(5): loft(P(K[i]), h * Z[i], P(K[i] * .96 if i < 4 else K[5]), h * Z[i + 1], SZ(.5, r), W0=6); neon(P(K[i] * .96 + .03 if i < 4 else .08), h * Z[i + 1] - .3, .9, c)
        maszt(x, y, h, 34, .4, 0, True)
    def brama(x, y, w, h, c, r=.5):      # dwie wieże spięte mostami
        for sx in (-1, 1): b = srodek(x + sx * w * .72, y, w * .62, w * .8); bryla(*b, 0, h * (1 if sx > 0 else .9), SZ(.5, r), 'fasada'); opaska(b, h * (1 if sx > 0 else .9) - .5, c, .3)
        for q_ in (.38, .66): b = srodek(x, y, w * .9, w * .36); bryla(*b, h * q_, h * q_ + 8, SZ(.8, r), 'fasada', spod=True); opaska(b, h * q_ - .3, c, .25)
        maszt(x + w * .72, y, h, 22, .4, 0, True)
    def plyta(x, y, w, d, h, c, r=.5):      # smukła płyta ze ściętym dachem i pionem światła
        P = prost(x, y, w, d); loft(P, 0, P, h, SZ(.5, r)); loft(P, h, P, [h + 4, h + 22, h + 22, h + 4], SZ(.25, r)); bryla(x - .5, x + .5, y - d / 2 - .5, y - d / 2 + .1, 0, h + 12, c, 'neon'); maszt(x + w * .3, y, h + 18, 20, .3, 0, True)
    R1, B1, F1, P1 = (1, .06, .45), (.05, .7, 1), (.5, .1, 1), (1, .32, .05)
    with ramka(918, 230, 0, -math.pi / 2):
        for i, (fn, x, w, h, c, e) in enumerate(((plyta, -455, 34, 150, B1, 16), (iglica, -385, 34, 176, R1, 0), (brama, -310, 30, 158, B1, 0), (skret, -232, 34, 205, R1, 1.5), (plyta, -165, 30, 168, F1, 15), (iglica, -98, 38, 236, B1, 0), (skret, 62, 38, 226, F1, -1.7), (plyta, 128, 32, 172, R1, 16), (brama, 205, 32, 186, P1, 0), (iglica, 285, 34, 198, F1, 0), (skret, 356, 32, 176, B1, 1.3), (plyta, 420, 32, 150, R1, 16))):
            r = (.35, .5, .62, .72)[i % 4]; ak = {R1: 1, B1: 0, F1: 2, P1: 5}[c]
            if fn is plyta: bud(fn, x, 4, w, e, h, c, r, ak=ak, led=1 + i % 3)
            elif fn is skret: bud(fn, x, 4, w, h, e, c, r, ak=ak)
            else: bud(fn, x, 4, w, h, c, r, ak=ak)
def calosc(F): ustaw(F); wieze(F)
miasto(q, SIGNS, calosc)
# drzewa: kule liści na pniu, przy alejach i na placu przed Pałacem; latarnie jako małe świecące kule na słupach
def kula(x, y, z, r, c):
    n = 6
    for j, (a0, a1) in enumerate(((-.9, -.1), (-.1, .75), (.75, 1.5))):
        for i in range(n):
            p = lambda a, i_: (x + r * math.cos(a) * math.cos(i_ * 2 * math.pi / n + j * .3), y + r * math.cos(a) * math.sin(i_ * 2 * math.pi / n + j * .3), z + r * .95 * math.sin(a)); v = [p(a0, i), p(a0, i + 1), p(a1, i + 1), p(a1, i)]; m = [sum(t[k] for t in v) / 4 - (x, y, z)[k] for k in range(3)]; g = U(.8, 1.2); klocki.q('tower', v, m, tuple(t * g for t in c) + (0,), size=LISC, uv=[(0, 0)] * 4, dens=0, ns=[tuple((t[k] - (x, y, z)[k]) / r for k in range(3)) for t in v])
def drzewo(x, y): h = U(5, 8); r = U(2.2, 3.4); klocki.box('tower', x - .2, x + .2, y - .2, y + .2, Z0, Z0 + h - 1, (.09, .07, .05, 0), skip='ud', dens=0); kula(x, y, Z0 + h, r, LOS.choice(((.07, .13, .035), (.09, .14, .04), (.16, .13, .03), (.06, .11, .04))))
def latarnia(x, y): klocki.box('tower', x - .1, x + .1, y - .1, y + .1, Z0, Z0 + 8.4, (.10, .10, .12, 0), skip='ud', dens=0); klocki.box('tower', x - .35, x + .35, y - .35, y + .35, Z0 + 8.2, Z0 + 8.6, (1, .74, .42, .5), dens=0)
for y in np.arange(-260, 600, 17.):
    for x in (622, 672, 692, 764.5, 801.5):
        if abs((y - 200)) < 45 and x in (672, 692): continue
        drzewo(x + U(-.6, .6), y + U(-3, 3))
    for x in (668, 696, 768, 798): latarnia(x, y + 8)
for _ in range(70): x, y = U(676, 700), U(160, 240); drzewo(x, y)
Q = klocki.Q; n = len(Q); P = np.array([k[1] for k in Q], float).reshape(-1, 4, 3); N = np.array([k[2] for k in Q], float).reshape(-1, 3); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); UV = np.array([k[3] for k in Q], float).reshape(-1, 2); C = np.array([k[4] for k in Q], float); SZ = np.array([k[5] for k in Q], float)
UV[np.repeat(np.abs(C[:, 3] - 1) > .01, 4)] = 0; assert UV.min() >= 0
# barwy neonów, ekrany i reklamy przypisane budynkom
A8 = np.zeros(n, int); EKR = []; RL = random.Random(5); ost = []
for i0, i1, ak, led in BUD:
    for i in range(i0, i1):
        if abs(C[i, 3] - 1) > .01: continue
        w, h = SZ[i]; pl = UV[i * 4 + 0, 0] == 0 and abs(UV[i * 4 + 1, 0] - w) < .02 and w > 7; A8[i] = 96 + ak * 8 + (led if pl and w > 12 and h > 38 else 0) * 2 + int(pl)
        z0, z1 = P[i, :, 2].min(), P[i, :, 2].max(); nx, ny = N[i, :2]; c = P[i].mean(0)
        if pl and w > 14 and z1 - z0 > 30 and RL.random() < .8:      # pionowe szyldy przy narożniku i ekrany poziome
            t = (-ny, nx); duzy = RL.random() < .4 and not led; bw, bh = (min(w * .86, 26), round(min(w * .86, 26) * .5, 1)) if duzy else (6.5, 26); pz = z0 + min(z1 - z0 - bh * .5 - 3, RL.uniform(24, 60)); u = 0 if duzy else RL.choice((-1, 1)) * (w / 2 - 4)
            if duzy or not led: p = (c[0] + nx * .9 + t[0] * u, c[1] + ny * .9 + t[1] * u); (EKR.append([round(p[0], 2), round(p[1], 2), round(pz, 2), round(nx, 3), round(ny, 3), round(bw, 1), bh, 1 if duzy else 0]), ost.append((p[0], p[1], pz))) if all(math.dist(p, o[:2]) + abs(pz - o[2]) > 26 for o in ost) else None
print('reklamy', len(EKR), 'budynki', len(BUD))
P[..., 2] = np.maximum(P[..., 2], 0); print('czworokąty', n, 'zasięg', P.reshape(-1, 3).min(0).round(), P.reshape(-1, 3).max(0).round())
# siatka wysokości co 2 m: najwyższa ściana albo dach w kratce, w metrach co pół
X0, Y0, W, H, K = 600, -280, 180, 440, 2; g = np.zeros((H, W)); 
for p, c in zip(P, C):
    if .4 < c[3] < .6 or c[3] > 1.4: continue
    a, b = p.min(0), p.max(0)
    if b[2] < 9: continue
    if min(b[0] - a[0], b[1] - a[1]) < .5 and max(b[0] - a[0], b[1] - a[1]) < 1.2: continue      # maszty
    i0, i1, j0, j1 = int((a[0] - X0) / K), int((b[0] - X0) / K), int((a[1] - Y0) / K), int((b[1] - Y0) / K); s = g[max(j0, 0):j1 + 1, max(i0, 0):i1 + 1]; np.maximum(s, b[2] if (b[2] - a[2]) > .5 or b[2] - a[2] < .01 else 0, out=s) if s.size else None
D0 = P.reshape(-1, 3).min(0); SK = 1 / 45; col = np.repeat(C, 4, 0); col[:, :3] = np.clip(col[:, :3], 0, 1.99)
c8 = np.clip(np.round(col * 128), 0, 255).astype('u1'); A8 = np.repeat(A8, 4); c8[A8 > 0, 3] = A8[A8 > 0]
bin_ = b''.join([np.round((P.reshape(-1, 3) - D0) / SK).astype('<u2').tobytes(), np.round(N * 127).astype('i1').tobytes(), c8.tobytes(), (np.clip(np.round((UV - UV.min(0)) / SK), 0, 65535)).astype('<u2').tobytes(), np.round(SZ / SK).astype('<u2').tobytes(), np.round(np.minimum(g, 283) * .9).astype('u1').tobytes()])
print('uv', UV.min(0), UV.max(0), 'wys max', g.max(), 'bin', len(bin_)); s = base64.b64encode(zlib.compress(bin_, 9)).decode(); print('plik', len(s)); np.save('/tmp/centrum_g.npy', g)
(A / 'centrum.json').write_text(json.dumps(dict(n=n, p0=[round(float(v), 3) for v in D0], sk=SK, siatka=[X0, Y0, W, H, K], ekr=EKR, b=s), separators=(',', ':')))
