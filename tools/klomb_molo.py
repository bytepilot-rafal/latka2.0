"""Usuwa klomb przy molo (266–279 × 232,5–235): w rzeczywistości jest tam chodnik. Znika zieleń i murek, pod spodem zostaje bruk z jasnością sąsiednich płyt, a gra widzi tam zwykły chodnik. Użycie: python klomb_molo.py <web/assets>; drugi raz nic nie robi."""
import sys, json, zlib, base64, numpy as np
from pathlib import Path
A = Path(sys.argv[1]); I = json.load(open(A / 'street.json')); S = json.load(open(A / 'street-mesh.json')); G = json.load(open(A / 'teren.json')); raw = np.frombuffer(zlib.decompress(base64.b64decode(S[0])), 'u1').copy(); X0, X1, Y0, Y1 = 266, 279, 232.5, 235
if I.get('klomb_molo'): print('już zrobione'); sys.exit()
t = I['teren']; nx, ny = t['nx'], t['ny']; n = nx * ny; gr = np.frombuffer(zlib.decompress(base64.b64decode(G[0])), 'u1').copy(); H = (np.cumsum((gr[:n].astype(int) + (gr[n:2 * n].astype(int) << 8)).reshape(ny, nx), 1) & 65535) / 200 - 5
g = lambda x, y: H[int((y - t['y']) // 2), int((x - t['x']) // 2)]
hdr, buf, off, ile = [], [], 0, {}
for p in I['parts']:
    m = p['quads'] * 4; s = 27 * m; b = raw[p['off']:p['off'] + s]; P = np.empty((m, 3))
    for j in range(3): d = b[2 * m * j:2 * m * j + m].astype('u2') + (b[2 * m * j + m:2 * m * j + 2 * m].astype('u2') << 8); P[:, j] = p['p'][0][j] + np.cumsum(d, dtype='u2').astype('u2') * p['p'][1][j]
    Q = P.reshape(-1, 4, 3); x, y, h = Q[..., 0], -Q[..., 2], Q[..., 1]; w = (x.min(1) > X0 - .6) & (x.max(1) < X1 + .6) & (y.min(1) > Y0 - .6) & (y.max(1) < Y1 + .6) & (h.max(1) < 2.3)
    if p['mat'] == 'paving': w &= ((x.min(1) > X0 - .12) & (x.max(1) < X1 + .12) & (y.min(1) > Y0 - .12) & (y.max(1) < Y1 + .12)) & ((np.ptp(x, 1) < .11) | (np.ptp(y, 1) < .11) | (np.ptp(h, 1) > .3))
    elif p['mat'] not in ('grass', 'lisc'): w[:] = False
    if w.any():      # współrzędne są zapisane jako różnice, więc trzeba je złożyć na nowo
        ile[p['mat']] = ile.get(p['mat'], 0) + int(w.sum()); z = np.repeat(~w, 4); c = int(z.sum()); o = []
        for j in range(10): v = np.cumsum(b[2 * m * j:2 * m * j + m].astype('u2') + (b[2 * m * j + m:2 * m * j + 2 * m].astype('u2') << 8), dtype='u2')[z]; d = np.diff(v, prepend=np.zeros(1, 'u2')).astype('<u2'); o += [(d & 255).astype('u1'), (d >> 8).astype('u1')]
        o += [b[20 * m + m * j:20 * m + m * (j + 1)][z] for j in range(7)]; b = np.concatenate(o); p = dict(p, quads=c // 4)
        if not c: continue
    hdr.append(dict(p, off=off)); buf.append(b.tobytes()); off += len(b)
W, L = 2 * (nx - 1), 2 * (ny - 1); M = gr[2 * n:2 * n + W * L].reshape(L, W); a = M[232 - t['y']:236 - t['y'], 265 - t['x']:280 - t['x']]; k = (a >> 4) == 5; a[k] = a[k] & 15 | 2 << 4
Z = gr[2 * n + W * L:]; B = np.unpackbits(Z, bitorder='little'); C = B[:W * L * 16].reshape(L * 4, W * 4); f = lambda v, o: int((v - o) * 4); C[f(Y0 - .25, t['y']):f(Y1 + .25, t['y']), f(X0 - .25, t['x']):f(X1 + .25, t['x'])] = 0; gr[2 * n + W * L:] = np.packbits(B, bitorder='little')[:len(Z)]
G[0] = base64.b64encode(zlib.compress(gr.tobytes(), 9)).decode(); I['parts'] = hdr; I['klomb_molo'] = 1; S[0] = base64.b64encode(zlib.compress(b''.join(buf), 9)).decode()
json.dump(S, open(A / 'street-mesh.json', 'w')); json.dump(G, open(A / 'teren.json', 'w')); json.dump(I, open(A / 'street.json', 'w'), separators=(',', ':')); print('usunięte', ile, 'pola chodnika', int(k.sum()))
# bruk spod klombu był wypalony w jego cieniu: bierze światło z krawędzi, która leżała na słońcu
I = json.load(open(A / 'street.json')); raw = np.frombuffer(b''.join(buf), 'u1').copy()
for p in I['parts']:
    if p['mat'] != 'paving': continue
    m = p['quads'] * 4; o = p['off']; cz = lambda k0, c, h: np.stack([h[0][j] + np.cumsum(raw[o + 2 * m * (k0 + j):o + 2 * m * (k0 + j) + m].astype('u2') + (raw[o + 2 * m * (k0 + j) + m:o + 2 * m * (k0 + j + 1)].astype('u2') << 8), dtype='u2').astype('u2') * h[1][j] for j in range(c)], -1).reshape(-1, 4, c)
    Q = cz(0, 3, p['p']); x, y = Q[..., 0], -Q[..., 2]; w = np.where((x.min(1) > 264.5) & (x.max(1) < 280.5) & (y.min(1) > 231.5) & (y.max(1) < 235.5) & (np.ptp(x, 1) > 2) & (np.ptp(y, 1) > 2))[0]
    if not len(w): continue
    l = cz(5, 2, p['l'])
    for i in w:
        d = np.where(y[i] < 233)[0]
        for v in range(4):
            if v not in d: l[i, v] = l[i, d[np.abs(x[i, d] - x[i, v]).argmin()]]
    v = l.reshape(-1, 2); q = np.round((v - p['l'][0]) / p['l'][1]).clip(0, 65535).astype('<u2'); d = np.diff(q, axis=0, prepend=np.zeros((1, 2), '<u2')).astype('<u2')
    for j in range(2): raw[o + 2 * m * (5 + j):o + 2 * m * (5 + j) + m] = d[:, j] & 255; raw[o + 2 * m * (5 + j) + m:o + 2 * m * (6 + j)] = d[:, j] >> 8
    print('światło', len(w))
S[0] = base64.b64encode(zlib.compress(raw.tobytes(), 9)).decode(); json.dump(S, open(A / 'street-mesh.json', 'w'))
