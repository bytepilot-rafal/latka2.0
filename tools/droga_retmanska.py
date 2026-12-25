"""Trawa Cichej Zatoki zachodzi na południe pod miasto i przykrywała kawałek jezdni i chodnika Retmańskiej (y 262-308). Ten krok zagęszcza ją w pasie drogi i kładzie pod asfalt.
Użycie: python tools/droga_retmanska.py web/assets. Drugi raz nic nie robi."""
import sys, json, zlib, base64, numpy as np
from pathlib import Path
A = Path(sys.argv[1]); SK = (('p', 3), ('u', 2), ('l', 2), ('r', 3)); Y0, Y1, XA, XB = 255, 308.6, 170, 200
def wcz(b, s): I = json.load(open(A / b)); S = json.load(open(A / s)); return I, S, np.frombuffer(zlib.decompress(base64.b64decode(S[0])), 'u1')
def czytaj(raw, p):
    m = p['quads'] * 4; k = p['off']; O = {}
    for nm, c in SK:
        a = np.empty((m, c))
        for j in range(c): d = raw[k:k + m].astype('u2') + (raw[k + m:k + 2 * m].astype('u2') << 8); a[:, j] = p[nm][0][j] + np.cumsum(d, dtype='u2').astype('u2') * p[nm][1][j]; k += 2 * m
        O[nm] = a.reshape(-1, 4, c)
    O['n'] = raw[k:k + 3 * m].reshape(3, m).astype('i1').T.astype(float).reshape(-1, 4, 3); k += 3 * m; O['c'] = raw[k:k + 4 * m].reshape(4, m).T.astype(float).reshape(-1, 4, 4); return O
def u16(a): lo = a.min(0); sk = np.maximum(a.max(0) - lo, 1e-6) / 65535; v = np.round((a - lo) / sk).astype('<u2'); d = np.diff(v, axis=0, prepend=np.zeros((1, v.shape[1]), '<u2')).astype('<u2'); b = d.T.copy().view('u1').reshape(v.shape[1], -1, 2); return [round(float(x), 7) for x in lo], [float('%.7g' % x) for x in sk], b.transpose(0, 2, 1).tobytes()
I, S, raw = wcz('zatoka.json', 'zatoka-siatka.json')
if 'retmanska_droga' in I['wyciete']: print('już zrobione'); sys.exit()
Im, _, rm = wcz('street.json', 'street-mesh.json'); pk = []
for p in Im['parts']:      # przebieg i wysokość jezdni miasta: chmura punktów na ścianach asfaltu i chodnika
    if p['mat'] not in ('asphalt', 'paving') or p.get('dyn'): continue
    P = czytaj(rm, p)['p']; s = (P[..., 0].min(1) > XA - 5) & (P[..., 0].max(1) < XB + 5) & (-P[..., 2].min(1) > Y0 - 9) & (-P[..., 2].max(1) < Y1 + 9) & (np.ptp(P[..., 1], 1) < 2)
    for q in P[s]:
        U, V = np.meshgrid(np.linspace(0, 1, 40), np.linspace(0, 1, 40)); w = np.where((U >= V)[..., None], np.stack([1 - U, U - V, V, 0 * U], -1), np.stack([1 - V, 0 * U, U, V - U], -1)); pk.append((w @ q).reshape(-1, 3))
pk = np.concatenate(pk); from scipy.spatial import cKDTree; T = cKDTree(np.stack([pk[:, 0], -pk[:, 2]], 1))
hdr, buf, off, ile = [], [], 0, 0
for p in I['parts']:
    m = p['quads'] * 4; s = 27 * m; O = czytaj(raw, p) if p['mat'] == 'grass' else None
    if O is not None: x, y = O['p'][..., 0], -O['p'][..., 2]; z = (x.max(1) > XA) & (x.min(1) < XB) & (y.max(1) > Y0) & (y.min(1) < Y1)
    if O is None or not z.any(): hdr.append(dict(p, off=off)); buf.append(raw[p['off']:p['off'] + s].tobytes()); off += s; continue
    CZ = {nm: [O[nm][~z]] for nm in O}
    for i in np.where(z)[0]:
        r = int(np.clip(np.ceil(max(np.ptp(x[i]), np.ptp(y[i])) / .8), 1, 40)); U, V = np.meshgrid(np.linspace(0, 1, r + 1), np.linspace(0, 1, r + 1)); wg = np.where((U >= V)[..., None], np.stack([1 - U, U - V, V, 0 * U], -1), np.stack([1 - V, 0 * U, U, V - U], -1)); P = {nm: np.tensordot(wg, O[nm][i], 1) for nm in O}
        d, k = T.query(np.stack([P['p'][..., 0], -P['p'][..., 2]], -1), k=6); hr = pk[k, 1].min(-1); d = d[..., 0]; cel = hr - .10 + np.maximum(0, d - .9) * .28; P['p'][..., 1] = np.minimum(P['p'][..., 1], cel)
        g = lambda a: np.stack([a[:-1, :-1], a[:-1, 1:], a[1:, 1:], a[1:, :-1]], 2).reshape(r * r, 4, -1)
        for nm in O: CZ[nm].append(g(P[nm]))
        ile += r * r
    CZ = {nm: np.concatenate(v).reshape(-1, O[nm].shape[-1]) for nm, v in CZ.items()}; c = len(CZ['p']) // 4
    for a0 in range(0, c, 16000):
        a1 = min(c, a0 + 16000); h = dict(mat=p['mat'], quads=a1 - a0, off=off); b = b''
        for nm in 'pulr': lo, sk, by = u16(CZ[nm][a0 * 4:a1 * 4]); h[nm] = [lo, sk]; b += by
        b += np.clip(CZ['n'][a0 * 4:a1 * 4], -127, 127).round().astype('i1').T.tobytes() + np.clip(CZ['c'][a0 * 4:a1 * 4], 0, 255).round().astype('u1').T.tobytes(); hdr.append(h); buf.append(b); off += len(b)
I['parts'] = hdr; I['wyciete'].append('retmanska_droga'); S[0] = base64.b64encode(zlib.compress(b''.join(buf), 9)).decode(); json.dump(S, open(A / 'zatoka-siatka.json', 'w')); json.dump(I, open(A / 'zatoka.json', 'w'), separators=(',', ':')); print('zagęszczone ściany', ile)
