"""Ostatni krok po pogodna_koniec.py dla Narvilu i Zatoki, bez ponownego wypalania: szyldy na wolnym miejscu arkusza, wnętrza bez regałów sklepowych, nieregularne głazy przy stawach.
Użycie: python sektor_popraw.py <katalog z wynikiem sektor.py> <web/assets> <narvil|zatoka>"""
import sys, json, zlib, base64, numpy as np, shapely
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
Z, A, N = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]; D = json.load(open(Z / f'{N}.json')); raw = np.frombuffer(zlib.decompress(base64.b64decode(json.load(open(Z / f'{N}-siatka.json'))[0])), 'u1').copy()
ark = Image.open(Z / f'{N}-znaki.webp').convert('RGB'); F = lambda r: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', r)
def szyld(w, h, tlo, t, r, kol, ramka=None):
    im = Image.new('RGB', (w, h), tlo); d = ImageDraw.Draw(im); b = d.textbbox((0, 0), t, font=F(r)); d.text(((w - b[2] - b[0]) / 2, (h - b[3] - b[1]) / 2), t, font=F(r), fill=kol)
    if ramka: d.rectangle([4, 4, w - 5, h - 5], outline=ramka, width=5)
    return im
SZ = {'narvil': [((440, 120), szyld(440, 120, (96, 40, 18), 'NARVIL', 78, (255, 246, 226)))], 'zatoka': [((440, 90), szyld(440, 90, (52, 28, 16), 'CICHA ZATOKA', 46, (255, 214, 120))), ((300, 70), szyld(300, 70, (24, 60, 96), 'PRZYSTAŃ', 38, (245, 245, 245))), ((260, 90), szyld(260, 90, (232, 232, 228), 'MOST ZAMKNIĘTY', 22, (30, 30, 30), (190, 30, 24)))]}[N]
y = 560; MIEJ = []      # dół arkusza: tablice przy Pogodnej, tu nieużywane
def dek(o, n): b = raw[o:o + 2 * n].reshape(2, n); return np.cumsum(b[0].astype(int) + (b[1].astype(int) << 8)) & 65535
def kod(o, n, v): d = np.diff(v, prepend=0) & 65535; raw[o:o + n] = d & 255; raw[o + n:o + 2 * n] = d >> 8
def wez(p, k, o, c): n = p['quads'] * 4; h = p[k]; return np.stack([h[0][j] + dek(p['off'] + o + 2 * n * j, n) * h[1][j] for j in range(c)], 1)
def daj(p, k, o, P):
    n = len(P); lo, hi = P.min(0), P.max(0); p[k] = [[float(f'{v:.9g}') for v in lo], [float(f'{v:.7g}') for v in np.maximum((hi - lo) / 65535, 1e-9)]]
    for j in range(P.shape[1]): kod(p['off'] + o + 2 * n * j, n, np.clip(np.rint((P[:, j] - p[k][0][j]) / p[k][1][j]), 0, 65535).astype(int))
uz = np.zeros((1024, 1024), bool); ob = [p for p in D['parts'] if p['mat'] in ('obraz', 'znak')]
for p in ob:      # zajęte miejsca arkusza
    U = wez(p, 'u', 6 * p['quads'] * 4, 2).reshape(-1, 4, 2)
    for q in U:
        a, b = q.min(0) * 1024, q.max(0) * 1024
        if b[1] < 1024: uz[int(a[1]) - 5:int(b[1]) + 6, int(a[0]) - 5:int(b[0]) + 6] = True
def wolne(w, h):
    for y in range(0, 1024 - h, 8):
        for x in range(0, 1024 - w, 8):
            if not uz[y:y + h, x:x + w].any(): uz[y:y + h, x:x + w] = True; return x, y
    raise SystemExit('brak miejsca na arkuszu')
gdzie = {r: (*wolne(r[0] + 8, r[1] + 8), im) for r, im in SZ}
for (w, h), (x, y_, im) in gdzie.items(): ark.paste(im.resize((w + 8, h + 8)), (x, y_)); ark.paste(im, (x + 4, y_ + 4))
m = r = g = 0
for p in ob:
    o = 6 * p['quads'] * 4; U = wez(p, 'u', o, 2).reshape(-1, 4, 2); zm = False
    for q in U:
        if q[:, 1].max() * 1024 < 1025: continue
        w, h = np.ptp(q, 0) * 1024; k = min(gdzie, key=lambda s: abs(s[0] - w) + abs(s[1] - h)); x, y_, _ = gdzie[k]; a = q.min(0); q[:] = (q - a) / np.maximum(np.ptp(q, 0), 1e-9) * [(k[0] - 1) / 1024, (k[1] - 1) / 1024] + [(x + 4.5) / 1024, (y_ + 4.5) / 1024]; m += 1; zm = True
    if zm: daj(p, 'u', o, U.reshape(-1, 2))
ST = shapely.Polygon({'narvil': [(-489.4, -1691.6), (-474, -1694), (-466, -1703), (-468, -1713), (-478.2, -1718.5), (-490, -1720), (-497.9, -1715.6), (-500, -1704)], 'zatoka': [(68, 1942), (74, 1936), (83, 1938), (85.5, 1950), (84, 1966), (79, 1978), (71, 1979), (67, 1966), (66.5, 1952)]}[N]).buffer(2.4).buffer(-.8).exterior
szum = lambda P, s: np.sin(P @ np.array([12.99, 78.23, 37.72]) * 3.1 + s) ** 2 * 2 - 1
for p in D['parts']:
    n = p['quads'] * 4
    if p['mat'] == 'obraz' and N == 'narvil':      # tablica przy wjeździe twarzą do nadjeżdżających
        P = wez(p, 'p', 0, 3); k = np.hypot(P[:, 0] + 396.5, P[:, 2] - 1654) < 4; P[k, 0] = -793 - P[k, 0]; P[k, 2] = 3308 - P[k, 2]; daj(p, 'p', 0, P)
        for j in (0, 2): b = raw[p['off'] + 20 * n + j * n:p['off'] + 20 * n + (j + 1) * n]; b[k] = (-b[k].astype('i1')).astype('u1')
    if p['mat'] == 'glass':      # kolor szyby: zielony kanał = pokój; 8 to sklep, 5 i 7 to salon
        o = p['off'] + 20 * n + 3 * n + n; G = raw[o:o + n].astype(float) / 128 * 16; s = (np.floor(G) >= 8) & (np.floor(G) <= 11)
        if N == 'narvil' and s.any(): raw[o:o + n][s] = round(5.5 / 16 * 128); g += s.sum() // 4
    if p['mat'] == 'plaster':
        P = wez(p, 'p', 0, 3); Q = P.reshape(-1, 4, 3); c = Q.mean(1); k = (np.ptp(Q, 1).max(1) < .75) & (shapely.distance(ST, shapely.points(c[:, 0], -c[:, 2])) < 1.5)
        if N == 'narvil': k |= (np.hypot(c[:, 0] + 497, c[:, 2] - 1700) < 3.6) & (np.ptp(Q, 1).max(1) < 1.4)
        if k.any(): R = np.round(Q[k], 2); Q[k] += np.stack([szum(R, s) for s in (0, 2.1, 4.4)], -1) * [.10, .07, .10]; daj(p, 'p', 0, Q.reshape(-1, 3)); r += k.sum()
print(N, 'szyldy', m, 'szyby', g, 'głazy', r); assert m
json.dump([base64.b64encode(zlib.compress(raw.tobytes(), 9)).decode()], open(A / f'{N}-siatka.json', 'w')); json.dump(D, open(A / f'{N}.json', 'w'), separators=(',', ':')); ark.save(A / f'{N}-znaki.webp', quality=90, method=6)
