"""Nocne światło żywopłotów wypalonego sektora: miękkie minimum, żeby poza zasięgiem lamp nie były czarnymi plamami. Powtórne uruchomienie nic nie zmienia.
python tools/swiatlo_krzewow.py web/assets park"""
import base64, json, sys, zlib, numpy as np
from pathlib import Path
A, N = Path(sys.argv[1]), sys.argv[2]; I = json.load(open(A / f'{N}.json')); f = A / f'{N}-siatka.json'; J = json.load(open(f))
if I.get('krzewySw'): sys.exit('już podniesione')
raw = bytearray(zlib.decompress(base64.b64decode(J[0]))); MIN = np.array([.0095, .0115, .0072])
for p in I['parts']:
    if p['mat'] != 'krzew' or p.get('dyn') or p.get('o'): continue
    n = p['quads'] * 4; k = p['off'] + 23 * n
    for j in range(3):
        c = (np.frombuffer(raw, 'u1', n, k + j * n) / 127.5) ** 2; c = np.sqrt(np.sqrt(c * c + MIN[j] ** 2)); raw[k + j * n:k + (j + 1) * n] = np.clip(c * 127.5 + .5, 0, 255).astype('u1').tobytes()
J[0] = base64.b64encode(zlib.compress(bytes(raw), 9)).decode(); json.dump(J, open(f, 'w')); I['krzewySw'] = 1; json.dump(I, open(A / f'{N}.json', 'w'), separators=(',', ':'), ensure_ascii=False); print(N, 'gotowe')
