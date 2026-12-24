"""Drobny detal powierzchni: wysokości z map normalnych (do głębi kostki, cegły, dachówki) w kanale alfa *_n.webp oraz dwie kafelkowe mapy zbliżenia: kruszywo (asfalt) i ziarno (tynk, kamień, drewno).
Użycie: python tools/detal.py web/assets"""
import sys, numpy as np
from pathlib import Path
from PIL import Image
from scipy.ndimage import gaussian_filter, zoom
from scipy.spatial import cKDTree
O = Path(sys.argv[1])
def poisson(nx, ny):
    """okresowa powierzchnia o zadanych spadkach (y w górę obrazka)"""
    h, w = nx.shape; u = np.fft.fftfreq(w)[None] * 2 * np.pi; v = -np.fft.fftfreq(h)[:, None] * 2 * np.pi; X, Y = np.fft.fft2(nx), np.fft.fft2(ny); d = u * u + v * v; d[0, 0] = 1
    F = (-1j * u * X - 1j * v * Y) / d; F[0, 0] = 0; return np.fft.ifft2(F).real
for n in ('brick', 'cobble', 'paving', 'roof', 'deck'):
    p = O / f'{n}_n.webp'; a = np.asarray(Image.open(p).convert('RGB')); m = a[..., :2] / 255. * 2 - 1; m = m - m.mean((0, 1)); z = np.sqrt(np.clip(1 - (m ** 2).sum(-1), .04, 1)); H = poisson(-m[..., 0] / z, -m[..., 1] / z)
    H -= gaussian_filter(H, 90, mode='wrap'); lo, hi = np.percentile(H, (1.5, 97)); H = np.clip((H - lo) / (hi - lo), 0, 1); H = gaussian_filter(H, .8, mode='wrap')
    A = np.dstack([a, (128 + H * 127).round().astype('uint8')]); Image.fromarray(A, 'RGBA').save(p, quality=90, alpha_quality=92, method=6, exact=True); print(n, 'wys', H.mean().round(2), p.stat().st_size // 1024, 'kB')
N = 512; rg = np.random.default_rng(7)
def szum(s, seed): return gaussian_filter(np.random.default_rng(seed).normal(size=(N, N)), s, mode='wrap')
def norm(x): return (x - x.mean()) / x.std()
def kamyki(ile, r0, r1, seed):
    r = np.random.default_rng(seed); p = r.random((ile, 2)) * N; s = r.uniform(r0, r1, ile); Y, X = np.mgrid[:N, :N]; q = np.stack([X.ravel(), Y.ravel()], 1); q = (q + np.stack([szum(3, seed + 1).ravel(), szum(3, seed + 2).ravel()], 1) * 22) % N
    d, i = cKDTree(p, boxsize=N).query(q, k=2); h = np.clip((d[:, 1] - d[:, 0]) / (d[:, 1] + d[:, 0]) * 3.2, 0, 1) * s[i[:, 0]]; return h.reshape(N, N), r.random(ile)[i[:, 0]].reshape(N, N)
def zapisz(n, H, C, sila):
    gx = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) * sila; gy = -(np.roll(H, -1, 0) - np.roll(H, 1, 0)) * sila; l = np.sqrt(1 + gx * gx + gy * gy); a = np.dstack([-gx / l * .5 + .5, -gy / l * .5 + .5, .5 + np.clip(C - C.mean(), -.5, .5)]); Image.fromarray((a.clip(0, 1) * 255).round().astype('uint8')).save(O / n, quality=88, method=6); print(n, (O / n).stat().st_size // 1024, 'kB')
h1, c1 = kamyki(1500, .5, 1, 3); h2, c2 = kamyki(6500, .3, .8, 9); H = np.maximum(h1, h2 * .75) ** .7; H = gaussian_filter(H, .7, mode='wrap')
zapisz('kruszywo.webp', H, np.where(h1 > h2 * .75, c1, c2) * .42 + H * .45 + norm(szum(.6, 5)) * .03, 2.0)
g = norm(szum(1.1, 21)) * .5 + norm(szum(2.6, 22)) * .6 + norm(szum(7, 23)) * .5; dz = np.clip(norm(szum(3.2, 24)) - 1.75, 0, 1); ry = np.clip(1 - abs(norm(szum(26, 25)) + .25 * norm(szum(6, 26)) - .4) * 16, 0, 1)
zapisz('ziarno.webp', g * .16 - dz * .9 - ry * .35, g * .055 - dz * .35 - ry * .16 + norm(szum(40, 27)) * .03, 1.4)
