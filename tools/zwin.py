"""Usuwa z gotowej siatki drobne rzeczy stojące na przejeździe: ich ściany zapadają się do punktu, więc liczba i kolejność ścian, wypalone światło i ruchome części zostają bez zmian.
Użycie: python zwin.py <web/assets> <miasto|sektor> x0 x1 y0 y1 h0 h1 [--zapisz]   (h: wysokość ścian nad ziemią w metrach)
Użyte: miasto 278.0 282.9 235.4 236.7 .03 .7 (dwie ławki w poprzek zjazdu na plażę)"""
import sys, json, zlib, base64, numpy as np
from pathlib import Path
A, N = Path(sys.argv[1]), sys.argv[2]; X0, X1, Y0, Y1, H0, H1 = map(float, sys.argv[3:9]); MIA = N == 'miasto'; PI, PS = (A / 'street.json', A / 'street-mesh.json') if MIA else (A / f'{N}.json', A / f'{N}-siatka.json'); I = json.load(open(PI)); S = json.load(open(PS))
raw = np.frombuffer(zlib.decompress(base64.b64decode(S[0])), 'u1').copy(); t = I['teren']; nx, ny = t['nx'], t['ny']; n = nx * ny; gr = np.frombuffer(zlib.decompress(base64.b64decode(json.load(open(A / 'teren.json'))[0] if MIA else I['grunt'])), 'u1'); H = (np.cumsum((gr[:n].astype(int) + (gr[n:2 * n].astype(int) << 8)).reshape(ny, nx), 1) & 65535) / 200 - 5
from scipy.ndimage import map_coordinates
G = lambda x, y: map_coordinates(H, [(y - t['y']) / 2, (x - t['x']) / 2], order=1, mode='nearest'); ile = {}
for p in I['parts']:
    m = p['quads'] * 4; V = np.empty((m, 3), 'u2'); k = p['off']
    for j in range(3): V[:, j] = np.cumsum(raw[k + 2 * m * j:k + 2 * m * j + m].astype('u2') + (raw[k + 2 * m * j + m:k + 2 * m * (j + 1)].astype('u2') << 8), dtype='u2')
    P = (np.array(p['p'][0]) + V * np.array(p['p'][1])).reshape(-1, 4, 3); x, h, y = P[..., 0], P[..., 1], -P[..., 2]; w = (x.min(1) > X0) & (x.max(1) < X1) & (y.min(1) > Y0) & (y.max(1) < Y1)
    if not w.any(): continue
    w[w] = ((h - G(x, y))[w].max(1) > H0) & ((h - G(x, y))[w].max(1) < H1)
    if not w.any(): continue
    ile[p.get('mat', '?')] = ile.get(p.get('mat', '?'), 0) + int(w.sum()); Q = V.reshape(-1, 4, 3); Q[w] = Q[w][:, :1]; D = np.diff(V, axis=0, prepend=np.zeros((1, 3), 'u2')).astype('u2')
    for j in range(3): raw[k + 2 * m * j:k + 2 * m * j + m] = D[:, j] & 255; raw[k + 2 * m * j + m:k + 2 * m * (j + 1)] = D[:, j] >> 8
print(N, ile)
if '--zapisz' in sys.argv: S[0] = base64.b64encode(zlib.compress(raw.tobytes(), 9)).decode(); json.dump(S, open(PS, 'w'), separators=(',', ':'))
