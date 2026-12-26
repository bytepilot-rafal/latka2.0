"""Trasy trybów gry po prawdziwych ulicach: szuka przejazdu między punktami na siatce przeszkód i wysokości wyeksportowanej z gry, wygładza go i mierzy szerokość po obu stronach.
Zapisuje web/assets/trasy.json. Użycie: python tools/trasy.py <katalog z g_h.bin i g_m.bin> [podgląd.jpg]"""
import sys, json, heapq, math, numpy as np
from pathlib import Path
from scipy import ndimage as nd
D = Path(sys.argv[1]); A = Path(__file__).resolve().parent.parent / 'web/assets'; X0, Y0, K, W, H = -300, -330, .5, 1280, 1360
h = np.fromfile(D / 'g_h.bin', 'i2').reshape(H, W) / 100; r = np.fromfile(D / 'g_m.bin', 'u1').reshape(H, W); m = r & 7; st = (r & 8) > 0; naw = r >> 4; pl = np.fromfile(D / 'g_p.bin', 'u1').reshape(H, W) > 0      # płoty i żywopłoty: da się przejechać, ale trasa je omija
gx, gy = np.gradient(nd.gaussian_filter(h, .8), K); sp = np.hypot(gx, gy); zle = (m != 0) | st | pl | (sp > .75); odl = nd.distance_transform_edt(~zle) * K
zle[int((186.5 - Y0) / K):int((237 - Y0) / K), int((286 - X0) / K):int((309 - X0) / K)] &= ((m != 0) | st)[int((186.5 - Y0) / K):int((237 - Y0) / K), int((286 - X0) / K):int((309 - X0) / K)]; odl = nd.distance_transform_edt(~zle) * K      # molo: krawędź pokładu to nie zbocze
asf = naw == 1; odA = nd.distance_transform_edt(asf | (naw == 0)) * K; KOSZT = np.where(naw == 5, 2.2, np.where(naw == 6, 3., np.where(asf, 1 + .8 * np.clip(2.6 - odA, 0, 2.6) / 2.6, 1.45))); odA[~asf] = 0; odA = nd.gaussian_filter(odA, 1)      # jezdnia przed chodnikiem, najlepiej jej środkiem
TRASY = {
    'rynek': dict(nazwa='Pętla Serocka', petla=True, p=[(-20, 38.5), (39, 49.6), (110, 96), (150, 178), (181, 200), (187, 212), (232, 209), (277, 205), (285, 160), (281.5, 124), (276, 112), (264, 92), (263, 66), (235, -20), (222, -138), (203, -174), (172, -213), (160, -180), (156, -130), (62, -30), (0, -43), (-42, -51), (-49, -10), (-56, 32)]),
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
        o = (szukaj(a, b, 1.7) if a == (156, -130) else None) or szukaj(a, b) or szukaj(a, b, 1.1) or szukaj(a, b, .75)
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
    wyn[n] = dict(nazwa=T['nazwa'], petla=T['petla'], d=round(dl / len(p) if T['petla'] else dl / (len(p) - 1), 5), x=p[:, 0].round(2).tolist(), y=p[:, 1].round(2).tolist(), l=sz[:, 0].round(2).tolist(), r=sz[:, 1].round(2).tolist())
json.dump(wyn, open(A / 'trasy.json', 'w'), separators=(',', ':'))
if len(sys.argv) > 2:
    from PIL import Image, ImageDraw
    c = Image.fromarray(np.where(zle[..., None], [60, 30, 30], np.where((naw == 5)[..., None], [50, 80, 50], [120, 120, 120])).astype('u1')[::-1]); c.paste
    c = c.resize((W, H)); g = ImageDraw.Draw(c)
    for T in wyn.values():
        P = lambda x, y: ((x - X0) / K, H - (y - Y0) / K); q = [P(x, y) for x, y in zip(T['x'], T['y'])]; g.line(q + q[:1] * T['petla'], fill=(255, 230, 0), width=3)
        for k in range(0, len(q), 50): g.text(q[k], str(k * 2), fill=(255, 255, 255))
    c.save(sys.argv[2], quality=88)
