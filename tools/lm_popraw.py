"""Naprawia trójkąty w już zakodowanej nocnej lightmapie sektora, gdy nie ma surowego wypału (patrz trojkaty.py).
Użycie: python lm_popraw.py <lm.webp> <sektor.json i sektor-siatka.json z chwili wypału> <wynik.webp>"""
import sys, json, zlib, base64, numpy as np
from PIL import Image
import trojkaty
WE, J, SI, WY = sys.argv[1:5]; R = 6.0; l = (np.asarray(Image.open(WE).convert('RGB')).astype('f4') / 255) ** 2 * R; H = l.shape[0]
I = json.load(open(J)); raw = [np.frombuffer(zlib.decompress(base64.b64decode(s)), 'u1') for s in json.load(open(SI))]; raw = np.concatenate(raw); rect, co, n = [], [], []
for p in I['parts']:
    if 'l' not in p: continue
    m, k = p['quads'] * 4, p['off']; O = {}
    for nm, c in (('p', 3), ('u', 2), ('l', 2)):
        a = np.empty((m, c))
        for j in range(c): d = raw[k:k + m].astype('u2') + (raw[k + m:k + 2 * m].astype('u2') << 8); a[:, j] = p[nm][0][j] + np.cumsum(d, dtype='u2') * p[nm][1][j]; k += 2 * m
        O[nm] = a.reshape(-1, 4, c)
    q, P = O['l'] * H, O['p']; lo, hi = q.min(1), q.max(1); wz = np.stack([lo, np.stack([hi[:, 0], lo[:, 1]], 1), hi, np.stack([lo[:, 0], hi[:, 1]], 1)], 1); ok = np.abs(q - wz).max((1, 2)) < .45
    x, y = np.round(lo - .5).astype(int).T; w, h = np.round(hi - lo).astype(int).T + 1; ok &= (w > 1) & (h > 1) & (x > 0) & (y > 0) & (x + w < H) & (y + h < H)
    N = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); N /= np.linalg.norm(N, axis=1)[:, None] + 1e-9; rect.append(np.where(ok[:, None], np.stack([x, y, w, h], 1), 0)); co.append(P); n.append(N)
G = dict(rect=np.concatenate(rect), co=np.concatenate(co), n=np.concatenate(n)); T = trojkaty.ktore(G); print('wyspy', (G['rect'][:, 2] > 1).sum(), 'trójkąty', T.sum())
if __name__ == '__main__':
    l = trojkaty.odbij(l, G, 2.5); l = trojkaty.wyrownaj(l, G); Image.fromarray((np.sqrt(np.clip(l / R, 0, 1)) * 255 + .5).astype('uint8')).save(WY, quality=92, method=6)
