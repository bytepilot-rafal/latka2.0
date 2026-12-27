"""Trasy trybów gry po prawdziwych ulicach: szuka przejazdu między punktami na siatce przeszkód i wysokości wyeksportowanej z gry, wygładza go i mierzy szerokość po obu stronach.
Zapisuje web/assets/trasy.json. Użycie: python tools/trasy.py <katalog z g_h.bin i g_m.bin> [podgląd.jpg]"""
import sys, json, heapq, math, numpy as np
from pathlib import Path
from scipy import ndimage as nd
D = Path(sys.argv[1]); A = Path(__file__).resolve().parent.parent / 'web/assets'; X0, Y0, K, W, H = -300, -330, .5, 1280, 1360
h = np.fromfile(D / 'g_h.bin', 'i2').reshape(H, W) / 100; r = np.fromfile(D / 'g_m.bin', 'u1').reshape(H, W); m = r & 7; st = (r & 8) > 0; naw = r >> 4; pl = np.fromfile(D / 'g_p.bin', 'u1').reshape(H, W) > 0      # płoty i żywopłoty: da się przejechać, ale trasa je omija
OB = [o for o in json.load(open(D / 'g_o.json')) if o[0] not in ('lampion', 'smiec', 'owoc')]      # latarnie, słupki, ławki, znaki, kosze: stoją także w czasie wyścigu, więc trasa je omija
for t, xa, ya, xb, yb, ro in OB:
    n_ = max(1, int(math.hypot(xb - xa, yb - ya) / .25)); ro = max(.3, ro or .3)
    for q in range(n_ + 1):
        ox, oy = xa + (xb - xa) * q / n_, ya + (yb - ya) * q / n_
        for j in range(int((oy - ro - Y0) / K), int((oy + ro - Y0) / K) + 1):
            for i in range(int((ox - ro - X0) / K), int((ox + ro - X0) / K) + 1): 0 <= j < H and 0 <= i < W and st.__setitem__((j, i), True)
pl[int((-2 - Y0) / K):int((8 - Y0) / K), int((157 - X0) / K):int((167 - X0) / K)] = False      # tu trasa z rozpędu przebija się przez krzaki na skróty przez trawę
gx, gy = np.gradient(nd.gaussian_filter(h, .8), K); sp = np.hypot(gx, gy); zle = (m != 0) | st | pl | (sp > .75); odl = nd.distance_transform_edt(~zle) * K
zle[int((186.5 - Y0) / K):int((237 - Y0) / K), int((286 - X0) / K):int((309 - X0) / K)] &= ((m != 0) | st)[int((186.5 - Y0) / K):int((237 - Y0) / K), int((286 - X0) / K):int((309 - X0) / K)]; odl = nd.distance_transform_edt(~zle) * K      # molo: krawędź pokładu to nie zbocze
asf = naw == 1; odA = nd.distance_transform_edt(asf | (naw == 0)) * K; KOSZT = np.where(naw == 5, 2.2, np.where(naw == 6, 3., np.where(asf, 1 + .8 * np.clip(2.6 - odA, 0, 2.6) / 2.6, 1.45))); odA[~asf] = 0; odA = nd.gaussian_filter(odA, 1)      # jezdnia przed chodnikiem, najlepiej jej środkiem
TRASY = {
    'rynek': dict(nazwa='Pętla Serocka', petla=True, p=[(-20, 38.5), (39, 49.6), (110, 96), (150, 178), (181, 200), (187, 212), (232, 209), (277, 205), (285, 160), (283, 132), (282.3, 124.6), (277, 114), (264, 92), (263, 66), (235, -20), (222, -138), (203, -174), (172, -213), (160, -180), (160, -130), (162, -8), (154, 3.5), (128, -17), (111, -24), (72, -34), (56, -38.5), (0, -43), (-42, -51), (-49, -10), (-56, 32)]),
}
def ij(x, y): return int((y - Y0) / K), int((x - X0) / K)
def szukaj(a, b, lim=.9):
    s, e = ij(*a), ij(*b)
    def bl(q):
        if odl[q] >= lim: return q
        c = np.argwhere(odl[max(0, q[0] - 24):q[0] + 25, max(0, q[1] - 24):q[1] + 25] >= lim) - 24 + [min(q[0], 24) * 0, 0]
        k = c[np.hypot(c[:, 0], c[:, 1]).argmin()]; return q[0] + int(k[0]), q[1] + int(k[1])
    s, e = bl(s), bl(e); G = {s: 0}; P = {}; Q = [(0, s)]; Z = set()
    while Q:
        _, u = heapq.heappop(Q)
        if u in Z: continue
        Z.add(u)
        if u == e: break
        for dj, di in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1), (1, 2), (2, 1), (-1, 2), (-2, 1), (1, -2), (2, -1), (-1, -2), (-2, -1)):
            v = u[0] + dj, u[1] + di
            if not (0 <= v[0] < H and 0 <= v[1] < W) or odl[v] < lim: continue
            l = math.hypot(dj, di) * K; g = G[u] + l * KOSZT[v] * (1 + 2.4 * max(0, 3.4 - odl[v]) / 3.4) * (1 + 16 * max(0, abs(h[v] - h[u]) / l - .22))
            if g < G.get(v, 1e18): G[v] = g; P[v] = u; heapq.heappush(Q, (g + math.hypot(v[0] - e[0], v[1] - e[1]) * K, v))
    if e not in P: return None
    o = [e]
    while o[-1] != s: o.append(P[o[-1]])
    return [(X0 + (i + .5) * K, Y0 + (j + .5) * K) for j, i in o[::-1]]
def pr(T, p): i = np.clip((p[:, 1] - Y0) / K - .5, 0, H - 1.01); j = np.clip((p[:, 0] - X0) / K - .5, 0, W - 1.01); return nd.map_coordinates(T, [i, j], order=1)
def rowno(p, d, petla):
    q = np.vstack([p, p[:1]]) if petla else p; s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; n = round(s[-1] / d); t = np.linspace(0, s[-1], n + 1)[:n if petla else None]; return np.stack([np.interp(t, s, q[:, k]) for k in (0, 1)], 1), s[-1]
wyn = {}
for n, T in TRASY.items():
    P, L = [], T['p'] + ([T['p'][0]] if T['petla'] else [])
    for a, b in zip(L, L[1:]):
        o = (szukaj(a, b, 1.7) if a in ((154, 2), (111, -24)) else None) or szukaj(a, b) or szukaj(a, b, 1.1) or szukaj(a, b, .75)
        if not o: print(n, 'BRAK PRZEJAZDU', a, b); continue
        P += o[1:] if P else o
    p, dl = rowno(np.array(P, float), 1., T['petla']); md = 'wrap' if T['petla'] else 'nearest'
    for k in range(260):      # wygładzenie: ciągnie do średniej sąsiadów, odpycha od przeszkód
        q = p + .5 * (nd.uniform_filter1d(p, 9, axis=0, mode=md) - p); o = pr(odl, q); g = np.stack([pr(odl, q + [.5, 0]) - pr(odl, q - [.5, 0]), pr(odl, q + [0, .5]) - pr(odl, q - [0, .5])], 1); q += g * np.clip(2.9 - o, 0, 1)[:, None] * .30; a = pr(odA, q); ga = np.stack([pr(odA, q + [.5, 0]) - pr(odA, q - [.5, 0]), pr(odA, q + [0, .5]) - pr(odA, q - [0, .5])], 1); q += ga * ((a > .1) & (a < 2.6))[:, None] * .22; ok = pr(odl, q) > np.minimum(1.35, pr(odl, p)) - .02; p = np.where(ok[:, None], q, p)
        if k % 40 == 39: p, dl = rowno(p, 1., T['petla'])
    p, dl = rowno(p, 2., T['petla']); f = np.roll(p, -1, 0) - np.roll(p, 1, 0) if T['petla'] else np.gradient(p, axis=0); f /= np.hypot(*f.T)[:, None]; bok = np.stack([f[:, 1], -f[:, 0]], 1); sz = np.zeros((len(p), 2))
    for s, zn in ((0, -1), (1, 1)):      # wolne miejsce w lewo i w prawo
        zy = np.ones(len(p), bool)
        for d in np.arange(.25, 9.01, .25): w = pr(odl, p + bok * zn * d); zy &= w > .3; sz[zy, s] = d
    H_ = pr(h, p); hd = np.unwrap(np.arctan2(f[:, 0], f[:, 1])); kr = np.gradient(nd.gaussian_filter1d(hd, 2, mode='nearest')) / 2
    print(n, 'długość', round(dl), 'm, najwęziej', sz.sum(1).min(), 'min odstęp', pr(odl, p).min().round(2), 'spadek max', np.abs(np.diff(H_) / 2).max().round(2), 'krzywizna max', np.abs(kr).max().round(2)); z = sz.sum(1) < 3; print('  wąsko:', [tuple(np.round(q).astype(int)) for q in p[z][::4]][:14])
    sl = np.array([(o[1], o[2]) for o in OB if o[0] in ('lampa', 'slupek', 'znak', 'lawka', 'rz', 'szyld')]); dd = np.hypot(p[:, None, 0] - sl[None, :, 0], p[:, None, 1] - sl[None, :, 1]).min(0); print('  latarnie i słupki bliżej niż 1,8 m od środka:', [(*np.round(sl[k], 1).tolist(), round(float(dd[k]), 2)) for k in np.nonzero(dd < 1.8)[0]])
    wyn[n] = dict(nazwa=T['nazwa'], petla=T['petla'], d=round(dl / len(p) if T['petla'] else dl / (len(p) - 1), 5), x=p[:, 0].round(2).tolist(), y=p[:, 1].round(2).tolist(), l=sz[:, 0].round(2).tolist(), r=sz[:, 1].round(2).tolist())
# ---- Trzy żywioły: jeden przejazd złożony z ulic, wody i lotu; m: 0 ląd, 1 woda, 2 powietrze, h: wysokość lotu nad wodą ----
def gladka(P, krok=2.):
    P = np.array(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); o = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]; l = [max(np.linalg.norm(v), 1e-6) ** .5 for v in (b - a, c - b, d - c)]; t0, t1, t2, t3 = 0, l[0], l[0] + l[1], sum(l)
        for t in np.linspace(t1, t2, 40, endpoint=False): A1 = (t1 - t) / (t1 - t0) * a + (t - t0) / (t1 - t0) * b; A2 = (t2 - t) / (t2 - t1) * b + (t - t1) / (t2 - t1) * c; A3 = (t3 - t) / (t3 - t2) * c + (t - t2) / (t3 - t2) * d; B1 = (t2 - t) / (t2 - t0) * A1 + (t - t0) / (t2 - t0) * A2; B2 = (t3 - t) / (t3 - t1) * A2 + (t - t1) / (t3 - t1) * A3; o.append((t2 - t) / (t2 - t1) * B1 + (t - t1) / (t2 - t1) * B2)
    o.append(P[-1]); o = np.array(o); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(o[:, :2], axis=0), axis=1))]; n = max(1, round(s[-1] / krok)); return np.stack([np.interp(np.linspace(0, s[-1], n + 1), s, o[:, k]) for k in range(o.shape[1])], 1)
def zywioly():
    r = wyn['rynek']; R_ = np.stack([r['x'], r['y'], np.zeros(len(r['x'])), np.zeros(len(r['x'])), r['l'], r['r']], 1); n = len(R_); bl = lambda x, y, a=0, b=n: a + int(np.hypot(R_[a:b, 0] - x, R_[a:b, 1] - y).argmin())
    kr = lambda i: R_[np.arange(i[0], i[1]) % n]; i0 = 13 - 16; a = bl(238, 214.5); L1 = kr((i0, a)); l2 = gladka([L1[-1, :2], (247, 220.6), (258, 223.4), (272, 227.5), (279.5, 235), (280.5, 246), (283, 261)])[1:]; pl = np.c_[l2, np.zeros((len(l2), 2)), np.full((len(l2), 2), 4.)]
    w1 = [(283, 261), (300, 268), (335, 262), (372, 236), (392, 196), (376, 152), (346, 118), (338, 76), (356, 34), (372, -10), (388, -62), (410, -112)]
    A = [(410, -112, 0), (424, -140, 5), (446, -178, 16), (486, -222, 30), (545, -262, 42), (610, -282, 48), (660, -262, 45), (681, -205, 38), (683, -130, 32), (681, -50, 34), (668, 40, 46), (660, 105, 50), (676, 180, 38), (686, 270, 40), (674, 345, 54), (658, 405, 66), (674, 475, 76), (696, 560, 86), (724, 622, 92), (757, 622, 88), (780, 570, 74), (785, 490, 58), (783, 400, 44), (780, 310, 34), (784, 220, 30), (786, 130, 36), (782, 40, 48), (782, -50, 60), (784, -140, 72), (776, -230, 78), (744, -305, 70), (690, -345, 58), (620, -352, 44), (550, -338, 30), (480, -315, 17), (420, -292, 7), (370, -272, 0)]
    G_ = gladka(A)[1:]; w2 = [(370, -272), (330, -258), (285, -243), (240, -232), (206, -226), (188, -222)]; g2 = gladka(w2)[1:]; b = bl(160, -188); l3 = gladka([(188, -222), (178, -218.5), (170, -214), (163, -208), (160.2, -199), tuple(R_[b, :2])])[1:]; L3 = kr((b + 1, n + 13 + 24))
    k = lambda P, m, sz: np.c_[P[:, 0], P[:, 1], np.full(len(P), m), P[:, 2] if P.shape[1] > 2 else np.zeros(len(P)), np.full((len(P), 2), sz)]
    T = np.vstack([L1, pl, k(gladka(w1)[1:], 1, 8.), k(G_, 2, 16.), k(g2, 1, 8.), np.c_[l3, np.zeros((len(l3), 2)), np.full((len(l3), 2), 3.5)], L3]); p = T[:, :2]; s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; N = round(s[-1] / 2); t = np.linspace(0, s[-1], N + 1); q = lambda k: np.interp(t, s, T[:, k])
    m = T[np.clip(np.searchsorted(s, t - 1e-6), 0, len(T) - 1), 2].astype(int); x, y, h_ = q(0), q(1), q(3); x, y = (nd.gaussian_filter1d(v, 1.2, mode='nearest') for v in (x, y)); g = Path('/tmp/centrum_g.npy')
    if g.exists():      # odstęp od budynków na wysokości lotu
        C = np.load(g); w = m == 2; zl = 99.
        for X, Y, Z in zip(x[w], y[w], h_[w]):
            j, i = np.mgrid[-10:11, -10:11]; J, I = np.clip(int((Y + 280) / 2) + j, 0, 439), np.clip(int((X - 600) / 2) + i, 0, 169); ok = (C[J, I] > Z - 6) & (X > 600); d = np.hypot(i, j)[ok].min() * 2 if ok.any() else 99
            if d < 13: print('  blisko', round(X), round(Y), round(Z), d)
            zl = min(zl, d)
        print('  lot: najmniejszy odstęp', zl)
    print('zywioly', round(s[-1]), 'm, granice', [(int(i) * 2 + 2, int(m[i]), int(m[i + 1])) for i in np.nonzero(np.diff(m))[0]])
    wyn['zywioly'] = dict(nazwa='Trzy żywioły', petla=False, d=round(s[-1] / N, 5), start=32, meta=round(s[-1] - 48 - 0), x=x.round(2).tolist(), y=y.round(2).tolist(), l=q(4).round(2).tolist(), r=q(5).round(2).tolist(), h=h_.round(2).tolist(), m=m.tolist())
zywioly()
json.dump(wyn, open(A / 'trasy.json', 'w'), separators=(',', ':'))
if len(sys.argv) > 2:
    from PIL import Image, ImageDraw
    c = Image.fromarray(np.where(zle[..., None], [60, 30, 30], np.where((naw == 5)[..., None], [50, 80, 50], [120, 120, 120])).astype('u1')[::-1]); c.paste
    c = c.resize((W, H)); g = ImageDraw.Draw(c)
    for T in wyn.values():
        P = lambda x, y: ((x - X0) / K, H - (y - Y0) / K); q = [P(x, y) for x, y in zip(T['x'], T['y'])]; g.line(q + q[:1] * T['petla'], fill=(255, 230, 0), width=3)
        for k in range(0, len(q), 50): g.text(q[k], str(k * 2), fill=(255, 255, 255))
    c.save(sys.argv[2], quality=88)
