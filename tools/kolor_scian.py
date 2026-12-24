"""Zmienia kolor ścian w gotowej siatce miasta bez ponownego wypalania. Użycie: python kolor_scian.py <web/assets>
Reguły: (materiał, x0, y0, x1, y1, stary kolor, nowy kolor); drugi raz nic nie robi, bo starego koloru już nie ma."""
import sys, json, zlib, base64, numpy as np
from pathlib import Path
A = Path(sys.argv[1]); I = json.load(open(A / 'street.json')); S = json.load(open(A / 'street-mesh.json')); raw = np.frombuffer(zlib.decompress(base64.b64decode(S[0])), 'u1').copy()
REG = [('plaster', 18, -26, 46, 20, (217, 207, 185), (250, 247, 238)), ('plaster', 18, -26, 46, 20, (207, 204, 194), (252, 250, 244))]      # ratusz: biały tynk jak na zdjęciach
# kamienice i domy w centrum: jasne, ciepłe tynki ze zdjęć zamiast burych
REG += [('plaster', -999, -999, 999, 999, a, b) for a, b in (((191, 168, 128), (229, 213, 178)), ((115, 101, 76), (181, 166, 137)), ((198, 191, 178), (236, 232, 222)), ((119, 115, 107), (186, 182, 173)), ((204, 159, 79), (233, 198, 128)), ((122, 96, 47), (184, 154, 98)), ((191, 108, 92), (214, 146, 122)), ((115, 65, 55), (166, 112, 94)), ((134, 172, 121), (184, 206, 164)), ((172, 153, 121), (214, 199, 170)))]
n = 0
for p in I['parts']:
    if p['mat'] not in {r[0] for r in REG}: continue
    m = p['quads'] * 4; k = p['off']; P = np.empty((m, 3))
    for j in range(3): d = raw[k:k + m].astype('u2') + (raw[k + m:k + 2 * m].astype('u2') << 8); P[:, j] = p['p'][0][j] + np.cumsum(d, dtype='u2').astype('u2') * p['p'][1][j]; k += 2 * m
    k += 2 * m * 7 + 3 * m; c = raw[k:k + 4 * m].reshape(4, m); q = P.reshape(-1, 4, 3).mean(1).repeat(4, 0)
    for mt, x0, y0, x1, y1, a, b in REG:
        if mt != p['mat']: continue
        w = (q[:, 0] > x0) & (q[:, 0] < x1) & (-q[:, 2] > y0) & (-q[:, 2] < y1) & (np.abs(c[:3].T.astype(int) - a).max(1) <= 1)
        for j in range(3): c[j, w] = b[j]
        n += int(w.sum()) // 4
    raw[k:k + 4 * m] = c.reshape(-1)
S[0] = base64.b64encode(zlib.compress(raw.tobytes(), 9)).decode(); json.dump(S, open(A / 'street-mesh.json', 'w')); print('zmienione ściany', n)
