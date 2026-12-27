"""Mapa nawierzchni (co metr) zgodna z tym, co naprawdę leży na wierzchu: pola opisane jako trawa albo piasek, na których leży kostka, asfalt, bruk albo deski, dostają właściwy numer.
Bez tego na kostce wyrasta trawa. Uruchamiać po przebudowie miasta albo sektorów, które na nie zachodzą. Użycie: python naw_popraw.py web/assets"""
import sys, json, zlib, base64, numpy as np
from pathlib import Path
kod = (Path(__file__).parent / 'trawa_brzeg.py').read_text(); exec(kod[:kod.index('WY = {}')])
SEKT = [q for q in ('park', 'plaza', 'marina', 'retmanska', 'wlad', 'netto', 'warszawska', 'nasielska') if (A / f'{q}-siatka.json').exists()]
s = json.load(open(A / 'street.json'))['teren']; X0, Z1 = s['x'], -s['y']; KR = 1 / 3; W, H = 2 * (s['nx'] - 1), 2 * (s['ny'] - 1); w3, h3 = W * 3, H * 3; ma = np.zeros((h3, w3), 'u1'); wy = np.full((h3, w3), -99., 'f4')
for naz in ('miasto', *SEKT):
    for mat, Q in czesci(naz):
        t = TW.get(mat, 5)
        for T in np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]]):
            u, v = (T[:, 0] - X0) / KR, (-T[:, 2] - s['y']) / KR; d = (u[1] - u[0]) * (v[2] - v[0]) - (u[2] - u[0]) * (v[1] - v[0])
            if abs(d) < 1e-6: continue
            i0, i1, j0, j1 = max(0, int(np.ceil(u.min() - .5))), min(w3, int(u.max() - .5) + 1), max(0, int(np.ceil(v.min() - .5))), min(h3, int(v.max() - .5) + 1)
            if i1 <= i0 or j1 <= j0: continue
            X, Y = np.meshgrid(np.arange(i0, i1) + .5, np.arange(j0, j1) + .5); b = ((X - u[0]) * (v[2] - v[0]) - (u[2] - u[0]) * (Y - v[0])) / d; c = ((u[1] - u[0]) * (Y - v[0]) - (X - u[0]) * (v[1] - v[0])) / d; w = (b >= -1e-4) & (c >= -1e-4) & (b + c <= 1.0001); h = T[0, 1] + b * (T[1, 1] - T[0, 1]) + c * (T[2, 1] - T[0, 1]); q = wy[j0:j1, i0:i1]; w &= h > q; q[w] = h[w]; ma[j0:j1, i0:i1][w] = t
B = ma.reshape(H, 3, W, 3).transpose(0, 2, 1, 3).reshape(H, W, 9); ile = np.stack([(B == k).sum(-1) for k in range(1, 5)], -1); typ = ile.argmax(-1) + 1; twardo = ile.sum(-1) >= 6
def popraw(plik, klucz, t):
    d = json.load(open(A / plik)); z = d[0] if klucz is None else d[klucz]; b = np.frombuffer(zlib.decompress(base64.b64decode(z)), 'u1').copy(); n = t['nx'] * t['ny']; w, l = 2 * (t['nx'] - 1), 2 * (t['ny'] - 1); M = b[2 * n:2 * n + w * l].reshape(l, w); di, dj = t['x'] - s['x'], t['y'] - s['y']; j, i = np.mgrid[0:l, 0:w]; J, I = j + dj, i + di; ok = (J >= 0) & (J < H) & (I >= 0) & (I < W); J, I = np.clip(J, 0, H - 1), np.clip(I, 0, W - 1)
    zle = ok & np.isin(M >> 4, (5, 6)) & twardo[J, I]; M[zle] = (typ[J, I][zle] << 4) | (M[zle] & 15); z = base64.b64encode(zlib.compress(b.tobytes(), 9)).decode()
    if klucz is None: d[0] = z
    else: d[klucz] = z
    json.dump(d, open(A / plik, 'w'), separators=(',', ':'), ensure_ascii=False); print(plik, 'poprawione pola', int(zle.sum()), 'z', int(np.isin(M >> 4, (5, 6)).sum()))
popraw('teren.json', None, s); popraw('plaza.json', 'grunt', json.load(open(A / 'plaza.json'))['teren'])
