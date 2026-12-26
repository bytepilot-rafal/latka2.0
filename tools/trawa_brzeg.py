"""Brzegi trawników: punkty co 30 cm tam, gdzie trawa styka się z jezdnią, chodnikiem albo brukiem. Na nich gra sadzi kępy, chwasty i pas ziemi z piaskiem.
Zapisuje web/assets/brzegi.json. Użycie: python tools/trawa_brzeg.py web/assets"""
import sys, json, zlib, base64, numpy as np
from pathlib import Path
A = Path(sys.argv[1]); K = .25; TW = {'asphalt': 1, 'paving': 2, 'cobble': 3, 'deck': 4}
def czesci(naz):
    m = naz == 'miasto'; I = json.load(open(A / ('street.json' if m else naz + '.json'))); raw = np.frombuffer(zlib.decompress(base64.b64decode(json.load(open(A / ('street-mesh.json' if m else naz + '-siatka.json')))[0])), 'u1')
    for p in I['parts']:
        if p['mat'] not in ('grass', *TW) or p.get('dyn'): continue
        n = p['quads'] * 4; k = p['off']; P = np.empty((n, 3)); N = np.empty((n, 3))
        for j in range(3): v = raw[k:k + n].astype('u2') + (raw[k + n:k + 2 * n].astype('u2') << 8); P[:, j] = p['p'][0][j] + np.cumsum(v, dtype='u2') * p['p'][1][j]; k += 2 * n
        k += 2 * n * 7
        for j in range(3): N[:, j] = raw[k:k + n].astype('i1') / 127; k += n
        P = P.reshape(-1, 4, 3); ok = N.reshape(-1, 4, 3)[:, :, 1].mean(1) > .6; yield p['mat'], P[ok]
WY = {}
for naz in ('miasto', 'pogodna', 'narvil', 'zatoka', 'odwiert', *[q for q in ('park', 'plaza', 'marina', 'retmanska', 'szkola', 'lotnisko', 'wlad', 'netto', 'warszawska', 'nasielska', 'polana', 'szwagier', 'nr9c') if (A / f'{q}-siatka.json').exists()]):
    C = list(czesci(naz)); al = np.concatenate([q.reshape(-1, 3) for _, q in C]); x0, z0 = al[:, 0].min() - 2, al[:, 2].min() - 2; W, H = int((al[:, 0].max() - x0) / K) + 9, int((al[:, 2].max() - z0) / K) + 9; ma = np.zeros((H, W), 'u1'); wy = np.full((H, W), -99., 'f4')
    for mat, Q in C:      # najwyższa płaska powierzchnia w każdym polu 25 cm
        t = TW.get(mat, 5)
        for T in np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]]):
            u, v = (T[:, 0] - x0) / K, (T[:, 2] - z0) / K; d = (u[1] - u[0]) * (v[2] - v[0]) - (u[2] - u[0]) * (v[1] - v[0])
            if abs(d) < 1e-6: continue
            i0, i1, j0, j1 = int(np.ceil(u.min() - .5)), int(u.max() - .5) + 1, int(np.ceil(v.min() - .5)), int(v.max() - .5) + 1
            if i1 <= i0 or j1 <= j0: continue
            X, Y = np.meshgrid(np.arange(i0, i1) + .5, np.arange(j0, j1) + .5); b = ((X - u[0]) * (v[2] - v[0]) - (u[2] - u[0]) * (Y - v[0])) / d; c = ((u[1] - u[0]) * (Y - v[0]) - (X - u[0]) * (v[1] - v[0])) / d; w = (b >= -1e-4) & (c >= -1e-4) & (b + c <= 1.0001); h = T[0, 1] + b * (T[1, 1] - T[0, 1]) + c * (T[2, 1] - T[0, 1]); s = wy[j0:j1, i0:i1]; w &= h > s; s[w] = h[w]; ma[j0:j1, i0:i1][w] = t
    G = np.concatenate([q for m, q in C if m == 'grass']); E = np.concatenate([np.stack([G[:, a], G[:, (a + 1) % 4]], 1) for a in range(4)]); L = np.linalg.norm(E[:, 1] - E[:, 0], axis=1); E, L = E[L > .05], L[L > .05]; n = np.maximum(1, np.round(L / .3).astype(int)); id_ = np.repeat(np.arange(len(E)), n); t = (np.arange(len(id_)) - np.repeat(np.cumsum(n) - n, n) + .5) / n[id_]
    P = E[id_, 0] + (E[id_, 1] - E[id_, 0]) * t[:, None]; d = (E[id_, 1] - E[id_, 0]) / L[id_, None]; nx, nz = -d[:, 2], d[:, 0]; pr = lambda o: (lambda i, j: (ma[j, i], wy[j, i]))(np.clip(((P[:, 0] + nx * o - x0) / K).astype(int), 0, W - 1), np.clip(((P[:, 2] + nz * o - z0) / K).astype(int), 0, H - 1))
    a, ha = pr(.22); b, hb = pr(-.22); tw = lambda q: (q > 0) & (q < 5); s = np.where((b == 5) & tw(a), 1, np.where((a == 5) & tw(b), -1, 0)); ht = np.where(s > 0, ha, hb); hg = np.where(s > 0, hb, ha); rod = np.where(s > 0, a, b); ok = (s != 0) & (abs(ht - P[:, 1]) < .35) & (abs(hg - P[:, 1]) < .12)
    if not ok.any(): print(naz, 'bez brzegów'); continue
    P, ang, ht, rod = P[ok], np.arctan2(nz * s, nx * s)[ok], ht[ok], rod[ok]; kl = np.unique(np.round(P[:, [0, 2]] / .16).astype(int), axis=0, return_index=True)[1]; P, ang, ht, rod = P[kl], ang[kl], ht[kl], rod[kl]
    o = np.lexsort((P[:, 2], np.floor(P[:, 0] / 8), )); o = np.lexsort((P[:, 0], np.floor(P[:, 2] / 8), np.floor(P[:, 0] / 8))); P, ang, ht, rod = P[o], ang[o], ht[o], rod[o]; m0 = P.min(0); q = np.round((P - m0) * 50).astype('<u2'); dq = np.diff(q, axis=0, prepend=0).astype('<u2'); B = b''.join([(dq[:, j] & 255).astype('u1').tobytes() + (dq[:, j] >> 8).astype('u1').tobytes() for j in range(3)] + [np.round(ang / 2 / np.pi * 256).astype(int).astype('u1').tobytes(), np.clip(np.round((ht - P[:, 1]) * 200) + 128, 0, 255).astype('u1').tobytes(), rod.astype('u1').tobytes()])
    WY[naz] = dict(n=len(P), m0=[round(float(v), 3) for v in m0], b=base64.b64encode(zlib.compress(B, 9)).decode()); dh = ht - P[:, 1]; print(naz, len(P), 'rodzaj', np.bincount(rod, minlength=5), 'różnica wysokości', np.percentile(dh, (5, 25, 50, 75, 95)).round(3), 'równo z nawierzchnią', round(float((abs(dh) < .05).mean()), 2))
json.dump(WY, open(A / 'brzegi.json', 'w'), separators=(',', ':')); print((A / 'brzegi.json').stat().st_size // 1024, 'kB')
