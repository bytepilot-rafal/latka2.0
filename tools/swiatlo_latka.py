"""Zdejmuje z wypalonego światła sektora cień po rzeczy, której już nie ma: prostokąt na ziemi dostaje światło przeniesione z jego brzegów.
Użycie: python swiatlo_latka.py <web/assets> <sektor> <materiał> x0 x1 y0 y1     Użyte: plaza paving 244.0 246.8 219.6 222.4 (czarna płyta przy brodziku)"""
import sys, json, zlib, base64, numpy as np
from pathlib import Path
from PIL import Image
A, N, MA = Path(sys.argv[1]), sys.argv[2], sys.argv[3]; X0, X1, Y0, Y1 = map(float, sys.argv[4:8]); I = json.load(open(A / f'{N}.json')); raw = np.frombuffer(zlib.decompress(base64.b64decode(json.load(open(A / f'{N}-siatka.json'))[0])), 'u1'); TR = []
for p in I['parts']:
    if p['mat'] != MA or p.get('dyn') or p.get('o'): continue
    m = p['quads'] * 4; k = p['off']; D = {}
    for nm, c in (('p', 3), ('u', 2), ('l', 2)):
        a = np.empty((m, c))
        for j in range(c): a[:, j] = p[nm][0][j] + np.cumsum(raw[k:k + m].astype('u2') + (raw[k + m:k + 2 * m].astype('u2') << 8), dtype='u2') * p[nm][1][j]; k += 2 * m
        D[nm] = a.reshape(-1, 4, c)
    P, L = D['p'], D['l']; ok = (P[:, :, 0].max(1) > X0 - 1) & (P[:, :, 0].min(1) < X1 + 1) & (-P[:, :, 2].min(1) > Y0 - 1) & (-P[:, :, 2].max(1) < Y1 + 1)
    for q, l in zip(P[ok], L[ok]):
        for t in ((0, 1, 2), (0, 2, 3)): TR.append((q[list(t)][:, [0, 2]] * (1, -1), l[list(t)]))
def bar(T, x, y): (a, b, c) = T; d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1]); return None if abs(d) < 1e-12 else (((x - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (y - a[1])) / d, ((b[0] - a[0]) * (y - a[1]) - (x - a[0]) * (b[1] - a[1])) / d)
for plik in (f'{N}-lm.webp', f'{N}-lm-d.webp'):
    im = np.asarray(Image.open(A / plik).convert('RGB')).astype(float).copy(); H, W = im.shape[:2]
    def probka(x, y):
        for T, l in TR:
            b = bar(T, x, y)
            if b and b[0] >= -1e-3 and b[1] >= -1e-3 and sum(b) <= 1.001: uv = l[0] + b[0] * (l[1] - l[0]) + b[1] * (l[2] - l[0]); i, j = int(uv[0] * W), int(uv[1] * H); return im[max(0, j - 1):j + 2, max(0, i - 1):i + 2].mean((0, 1))
        return None
    n = 24; gx, gy = np.linspace(X0, X1, n), np.linspace(Y0, Y1, n); kr = [[probka(X0, y) for y in gy], [probka(X1, y) for y in gy], [probka(x, Y0) for x in gx], [probka(x, Y1) for x in gx]]; kr = [np.array([v if v is not None else np.full(3, np.nan) for v in K]) for K in kr]; kr = [np.where(np.isnan(K), np.nanmean(np.concatenate(kr), 0), K) for K in kr]; ile = 0; sr = []
    kr = [np.stack([np.convolve(np.pad(K[:, j], 3, 'edge'), np.ones(7) / 7, 'valid') for j in range(3)], 1) for K in kr]; nowe = im.copy()
    for T, l in TR:
        px = l * (W, H); i0, j0 = np.floor(px.min(0)).astype(int) - 1; i1, j1 = np.ceil(px.max(0)).astype(int) + 2; X, Y = np.meshgrid(np.arange(i0, i1) + .5, np.arange(j0, j1) + .5); b = bar(px, X, Y)
        if b is None: continue
        w = (b[0] >= -.12) & (b[1] >= -.12) & (b[0] + b[1] <= 1.12); wx = T[0][0] + b[0] * (T[1][0] - T[0][0]) + b[1] * (T[2][0] - T[0][0]); wy = T[0][1] + b[0] * (T[1][1] - T[0][1]) + b[1] * (T[2][1] - T[0][1]); w &= (wx > X0) & (wx < X1) & (wy > Y0) & (wy < Y1) & (X > 0) & (Y > 0) & (X < W) & (Y < H)
        for j, i in zip(*np.where(w)):
            x, y = wx[j, i], wy[j, i]; u, v = (x - X0) / (X1 - X0), (y - Y0) / (Y1 - Y0); g = 1 / (np.array([u, 1 - u, v, 1 - v]) + .02); q = [kr[0][int(v * (n - 1) + .5)], kr[1][int(v * (n - 1) + .5)], kr[2][int(u * (n - 1) + .5)], kr[3][int(u * (n - 1) + .5)]]; sr.append(im[j0 + j, i0 + i].mean()); nowe[j0 + j, i0 + i] = sum(a * c for a, c in zip(g, q)) / g.sum(); ile += 1
    print(plik, 'pól', ile, 'było średnio', round(float(np.mean(sr)), 1), 'brzeg', [np.round(K.mean(), 1) for K in kr]); Image.fromarray(np.clip(nowe, 0, 255).astype('u1')).save(A / plik, quality=88, method=5); print((A / plik).stat().st_size // 1024, 'KB')
