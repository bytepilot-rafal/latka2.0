"""Odszumia i koduje dzienną lightmapę i sondy. Użycie: python dzien_koniec.py <miasto|sektor> <roboczy> [geo.npz z nocnego wypału]"""
import sys, numpy as np, ctypes, glob, importlib.util
from pathlib import Path
from PIL import Image
from scipy.ndimage import gaussian_filter
N, W = sys.argv[1], Path(sys.argv[2]) / sys.argv[1]; A = Path(__file__).parent.parent / 'web/assets'; enc = lambda x, r: (np.sqrt(np.clip(x / r, 0, 1)) * 255 + .5).astype('uint8'); f1, f2, f3 = ('lightmap-d', 'env_s-d', 'env_b-d') if N == 'miasto' else (f'{N}-lm-d', f'{N}-os-d', f'{N}-ob-d')
def surowa():
    l = np.load(W / 'lm.npy'); g = [a for a in sys.argv[3:] if a.endswith('.npz')]
    if g: sys.path.insert(0, str(Path(__file__).parent)); import trojkaty; l = trojkaty.odbij(l, np.load(g[0]))
    return l
if (W / 'lm.npy').exists() and '--sondy' not in sys.argv:
    for f in glob.glob(str(Path(importlib.util.find_spec('pyoidn').origin).parent / 'oidn/lib/libtbb.so.12.*')): ctypes.CDLL(f, mode=ctypes.RTLD_GLOBAL)
    import pyoidn; l = np.asarray(pyoidn.denoise(np.ascontiguousarray(surowa().astype('f4')), filter_type='RTLightmap')); Image.fromarray(enc(l, 2.5)).save(A / f'{f1}.webp', quality=84, method=5); print(f1, (A / f'{f1}.webp').stat().st_size // 1024, 'KB')
S, B = [], []; w = np.cos((np.arange(256) + .5) / 256 * np.pi - np.pi / 2)[:, None, None]
for k in range(len(list(W.glob('env*.npy')))):
    e = np.minimum(np.load(W / f'env{k}.npy'), 6); S.append(e); B.append(np.stack([gaussian_filter((e * w)[..., c], (16, 26), mode=('nearest', 'wrap')) / gaussian_filter(np.broadcast_to(w[..., 0], (256, 512)).astype(float), (16, 26), mode=('nearest', 'wrap')) for c in range(3)], -1).reshape(64, 4, 128, 4, 3).mean((1, 3)))
if S: Image.fromarray(enc(np.concatenate(S), 6)).save(A / f'{f2}.webp', quality=88); Image.fromarray(enc(np.concatenate(B), 6)).save(A / f'{f3}.webp', quality=95); print(f2, (A / f'{f2}.webp').stat().st_size // 1024, 'KB')
