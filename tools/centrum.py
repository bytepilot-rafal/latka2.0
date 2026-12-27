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
LISC = (9, 9)      # wymiar ściany jako znacznik: shader poznaje po nim liście
def ustaw(F):
    f = lambda n: F[n]; BIEL, ZLO = f('BIEL_N'), f('ZLO')
    with ramka(600, 230, 0, -math.pi / 2):
        for n, x, y, s in (('pkin', 30, 120, .74), ('zlota44', 128, 96, .72), ('intercontinental', 176, 130, .70), ('varso', -92, 128, .70), ('marriott', -168, 96, .72), ('spire', 258, 128, .72), ('skyliner', 338, 150, .70), ('unit', 392, 120, .70), ('rondo1', -246, 120, .70), ('q22', -306, 140, .72), ('trade_tower', 452, 140, .72)): f(n)(x, y, s)
    with ramka(805, 230, 0, -math.pi / 2):      # drugi szpaler za aleją
        ROD = ['biurowiec', 'oxford', 'skos', 'biurowiec', 'blizniaki', 'biurowiec', 'osmiokat', 'oxford']; k = 0; x = -480
        while x < 470:
            w, d = U(20, 30), U(16, 22); h = U(48, 118) * (1.12 if k % 3 == 0 else .9); f(ROD[k % 8])(x + w / 2, d / 2, w, d, h, LOS.choice((BIEL, ZLO, (.2, .6, 1), None))); x += w + U(9, 24); k += 1
        x = -500
        while x < 480: w, d = U(24, 40), U(16, 24); f(LOS.choice(('biurowiec', 'blok', 'oxford')))(x + w / 2, 58 + d / 2, w, d, U(40, 88)); x += w + U(14, 34)
    with ramka(600, 230, 0, -math.pi / 2):      # niska zabudowa przy bulwarze
        x = -340; k = 0
        while x < 470:
            w, d = U(20, 34), 13
            if not (-22 < x + w / 2 < 82) and not any(abs(x + w / 2 - p) < w / 2 + 9 for p in (-207, -35, 97, 200, 314, 422)): f('blok' if k % 2 else 'biurowiec')(x + w / 2, 51, w, d, U(20, 40))
            x += w + U(8, 22); k += 1
miasto(q, SIGNS, ustaw)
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
P[..., 2] = np.maximum(P[..., 2], 0); print('czworokąty', n, 'zasięg', P.reshape(-1, 3).min(0).round(), P.reshape(-1, 3).max(0).round())
# siatka wysokości co 2 m: najwyższa ściana albo dach w kratce, w metrach co pół
X0, Y0, W, H, K = 600, -280, 170, 440, 2; g = np.zeros((H, W)); 
for p, c in zip(P, C):
    if .4 < c[3] < .6 or c[3] > 1.4: continue
    a, b = p.min(0), p.max(0)
    if b[2] < 9: continue
    if min(b[0] - a[0], b[1] - a[1]) < .5 and max(b[0] - a[0], b[1] - a[1]) < 1.2: continue      # maszty
    i0, i1, j0, j1 = int((a[0] - X0) / K), int((b[0] - X0) / K), int((a[1] - Y0) / K), int((b[1] - Y0) / K); s = g[max(j0, 0):j1 + 1, max(i0, 0):i1 + 1]; np.maximum(s, b[2] if (b[2] - a[2]) > .5 or b[2] - a[2] < .01 else 0, out=s) if s.size else None
D0 = P.reshape(-1, 3).min(0); SK = 1 / 45; col = np.repeat(C, 4, 0); col[:, :3] = np.clip(col[:, :3], 0, 1.99)
bin_ = b''.join([np.round((P.reshape(-1, 3) - D0) / SK).astype('<u2').tobytes(), np.round(N * 127).astype('i1').tobytes(), np.clip(np.round(col * 128), 0, 255).astype('u1').tobytes(), (np.clip(np.round((UV - UV.min(0)) / SK), 0, 65535)).astype('<u2').tobytes(), np.round(SZ / SK).astype('<u2').tobytes(), np.round(np.minimum(g, 127) * 2).astype('u1').tobytes()])
print('uv', UV.min(0), UV.max(0), 'wys max', g.max(), 'bin', len(bin_)); s = base64.b64encode(zlib.compress(bin_, 9)).decode(); print('plik', len(s)); np.save('/tmp/centrum_g.npy', g)
(A / 'centrum.json').write_text(json.dumps(dict(n=n, p0=[round(float(v), 3) for v in D0], sk=SK, siatka=[X0, Y0, W, H, K], b=s), separators=(',', ':')))
