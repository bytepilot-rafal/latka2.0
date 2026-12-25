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
sys.path.insert(0, str(Path(__file__).parent)); import trojkaty
if (W / 'geo.npz').exists(): l = trojkaty.odbij(l, np.load(W / 'geo.npz'))
l = denoise(l)
if (W / 'geo.npz').exists(): l = trojkaty.wyrownaj(l, np.load(W / 'geo.npz'))
Image.fromarray(enc(l, R)).save(A / 'lightmap.webp', quality=92, method=6)
S, B = [], []
for k in range(len(list(W.glob('env*.npy')))):
    e = np.load(W / f'env{k}.npy'); S.append(np.minimum(e, 6)); w = np.cos((np.arange(256) + .5) / 256 * np.pi - np.pi / 2)[:, None, None]; e = np.minimum(e, 12)
    # rozmycie po kącie: poziomo z zawijaniem, w pionie z wagą
    b = np.stack([gaussian_filter((e * w)[..., c], (16, 26), mode=('nearest', 'wrap')) / gaussian_filter(np.broadcast_to(w[..., 0], (256, 512)).astype(float), (16, 26), mode=('nearest', 'wrap')) for c in range(3)], -1); B.append(b.reshape(64, 4, 128, 4, 3).mean((1, 3)))
Image.fromarray(enc(np.concatenate(S), 6)).save(A / 'env_s.webp', quality=92); Image.fromarray(enc(np.concatenate(B), 6)).save(A / 'env_b.webp', quality=95); json.dump(dict(range=R), open(A / 'bake.json', 'w'))
for f in ('lightmap', 'env_s', 'env_b'): print(f, (A / f'{f}.webp').stat().st_size // 1024, 'KB')
