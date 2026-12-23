"""Odszumia i koduje lightmapę oraz sondy odbić do webp. Użycie: python finish_bake.py <roboczy> <web/assets>"""
import sys, json, numpy as np
from pathlib import Path
from PIL import Image
from scipy.ndimage import gaussian_filter, median_filter
W, A = Path(sys.argv[1]), Path(sys.argv[2]); R = 6.0
enc = lambda x, r: (np.sqrt(np.clip(x / r, 0, 1)) * 255 + .5).astype('uint8')
l = np.load(W / 'lm.npy'); print('lm', l.shape, [round(float(np.percentile(l.max(-1), p)), 3) for p in (25, 50, 75, 95, 99)])
def denoise(x):
    import ctypes, glob, importlib.util
    for f in glob.glob(str(Path(importlib.util.find_spec('pyoidn').origin).parent / 'oidn/lib/libtbb.so.12.*')): ctypes.CDLL(f, mode=ctypes.RTLD_GLOBAL)
    import pyoidn; return np.asarray(pyoidn.denoise(np.ascontiguousarray(x.astype(np.float32)), **OPT))
OPT = dict(filter_type='RTLightmap')
l = denoise(l)
def wyrownaj(l, G, B_=5, sig=.5):
    """wspólne światło na stykach: każda powierzchnia dostaje łagodną poprawkę, żeby zgadzała się z sąsiadami w tej samej płaszczyźnie"""
    from scipy.spatial import cKDTree
    from scipy.ndimage import map_coordinates
    rc, co, n = G['rect'], G['co'].astype(float), G['n'].astype(float); a = np.linalg.norm(np.cross(co[:, 1] - co[:, 0], co[:, 3] - co[:, 0]), axis=1); ids = np.where((rc[:, 2] > 1) & (a > .12))[0]; pos, nor, val, own, siat = [], [], [], [], {}
    for i in ids:
        x, y, w, h = rc[i]; nx, ny = max(1, round(w / B_)), max(1, round(h / B_)); ex, ey = np.linspace(0, w, nx + 1).astype(int), np.linspace(0, h, ny + 1).astype(int); p = l[y:y + h, x:x + w]
        s = np.add.reduceat(np.add.reduceat(p, ey[:-1], 0), ex[:-1], 1) / (np.diff(ey)[:, None, None] * np.diff(ex)[None, :, None]); u, v = np.meshgrid((np.arange(nx) + .5) / nx, (np.arange(ny) + .5) / ny); u, v = u[..., None], v[..., None]
        siat[i] = (len(own) and own[-1][1], nx, ny); o = siat[i][0]; own.append((i, o + nx * ny)); pos.append(((co[i, 0] * (1 - u) + co[i, 1] * u) * (1 - v) + (co[i, 3] * (1 - u) + co[i, 2] * u) * v).reshape(-1, 3)); nor.append(np.repeat(n[i][None], nx * ny, 0)); val.append(s.reshape(-1, 3))
    pos, nor, val = map(np.concatenate, (pos, nor, val)); kto = np.repeat([i for i, _ in own], np.diff([0] + [o for _, o in own])); F = np.concatenate([pos, nor * 2], 1); d, j = cKDTree(F).query(F, k=40, distance_upper_bound=sig * 2.4, workers=-1); ok = np.isfinite(d); j = np.where(ok, j, 0); w = np.exp(-(d / sig) ** 2) * ok; w[~ok] = 0; sam = w * (kto[j] == kto[:, None])
    sr = lambda W_: (W_[..., None] * val[j]).sum(1) / W_.sum(1)[:, None]; k = np.clip((sr(w) + .002) / (sr(sam) + .002), .35, 2.8); print('wyrównanie: próbki', len(pos), 'mediana poprawki', round(float(np.median(np.abs(np.log(k)))), 3)); l = l.copy()
    for i in ids:
        o, nx, ny = siat[i]; x, y, w_, h_ = rc[i]; g = k[o:o + nx * ny].reshape(ny, nx, 3); yy, xx = np.meshgrid((np.arange(h_) + .5) / h_ * ny - .5, (np.arange(w_) + .5) / w_ * nx - .5, indexing='ij'); q = np.stack([map_coordinates(g[..., c], (yy, xx), order=1, mode='nearest') for c in range(3)], -1); l[y:y + h_, x:x + w_] *= q
        # powielony brzeg, żeby filtrowanie nie łapało czerni spoza wyspy
        l[y - 1, x:x + w_] = l[y, x:x + w_]; l[y + h_, x:x + w_] = l[y + h_ - 1, x:x + w_]; l[y - 1:y + h_ + 1, x - 1] = l[y - 1:y + h_ + 1, x]; l[y - 1:y + h_ + 1, x + w_] = l[y - 1:y + h_ + 1, x + w_ - 1]
    return l
if (W / 'geo.npz').exists(): l = wyrownaj(l, np.load(W / 'geo.npz'))
Image.fromarray(enc(l, R)).save(A / 'lightmap.webp', quality=92, method=6)
S, B = [], []
for k in range(len(list(W.glob('env*.npy')))):
    e = np.load(W / f'env{k}.npy'); S.append(np.minimum(e, 6)); w = np.cos((np.arange(256) + .5) / 256 * np.pi - np.pi / 2)[:, None, None]; e = np.minimum(e, 12)
    # rozmycie po kącie: poziomo z zawijaniem, w pionie z wagą
    b = np.stack([gaussian_filter((e * w)[..., c], (16, 26), mode=('nearest', 'wrap')) / gaussian_filter(np.broadcast_to(w[..., 0], (256, 512)).astype(float), (16, 26), mode=('nearest', 'wrap')) for c in range(3)], -1); B.append(b.reshape(64, 4, 128, 4, 3).mean((1, 3)))
Image.fromarray(enc(np.concatenate(S), 6)).save(A / 'env_s.webp', quality=92); Image.fromarray(enc(np.concatenate(B), 6)).save(A / 'env_b.webp', quality=95); json.dump(dict(range=R), open(A / 'bake.json', 'w'))
for f in ('lightmap', 'env_s', 'env_b'): print(f, (A / f'{f}.webp').stat().st_size // 1024, 'KB')
