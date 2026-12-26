"""Dojazd do mostu przy Cichej Zatoce: ok. 35 m między drogą a mostem nie miało asfaltu ani trawy (jechało się po ciemnym podkładzie). Dokłada jezdnię i pobocza.
Użycie: python tools/zatoka_dojazd.py web/assets. Drugi raz nic nie robi."""
import sys, json, zlib, base64, re, numpy as np
from pathlib import Path
from scipy.spatial import cKDTree
A = Path(sys.argv[1]); zr = (Path(__file__).parent / 'droga_retmanska.py').read_text(); exec(re.search(r'^SK = .*?$|SK = \(.*?\)\);', zr, re.M).group(0)); exec(zr[zr.index('def wcz'):zr.index("I, S, raw")])
I, S, raw = wcz('zatoka.json', 'zatoka-siatka.json')
if 'dojazd_mostu' in I['wyciete']: print('już zrobione'); sys.exit()
T = I['teren']; gr = np.frombuffer(zlib.decompress(base64.b64decode(I['grunt'])), 'u1'); NX, NY = T['nx'], T['ny']; k_ = NX * NY
H = np.cumsum((gr[:k_].astype('u2') + (gr[k_:2 * k_].astype('u2') << 8)).reshape(NY, NX), 1, dtype='u2').astype('u2') / 200 - 5
def G(x, y): a, b = (x - T['x']) / 2, (y - T['y']) / 2; i, j = np.floor(a).astype(int), np.floor(b).astype(int); u, w = a - i, b - j; return (H[j, i] * (1 - u) + H[j, i + 1] * u) * (1 - w) + (H[j + 1, i] * (1 - u) + H[j + 1, i + 1] * u) * w
W = {m: [] for m in ('asphalt', 'grass')}; POW = []
for p in I['parts']:
    if p['mat'] not in ('asphalt', 'grass', 'paving') or p.get('o'): continue
    O = czytaj(raw, p); x, y = O['p'][..., 0], -O['p'][..., 2]; s = (x.max(1) > -10) & (x.min(1) < 90) & (y.max(1) > 2005) & (y.min(1) < 2085) & (O['n'][:, 0, 1] > 60)
    POW.append(O['p'][s]); p['mat'] in W and W[p['mat']].append({k: v[s] for k, v in O.items()})
W = {m: {k: np.concatenate([q[k] for q in v]) for k in v[0]} for m, v in W.items()}; POW = np.concatenate(POW)
def pokryte(X, Y):
    r = np.zeros(X.shape, bool)
    for q in POW:
        for t in ((0, 1, 2), (0, 2, 3)):
            a, b, c = [(q[i, 0], -q[i, 2]) for i in t]; w = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
            if abs(w) < 1e-6: continue
            u = ((X - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (Y - a[1])) / w; v = ((b[0] - a[0]) * (Y - a[1]) - (X - a[0]) * (b[1] - a[1])) / w; r |= (u > -.01) & (v > -.01) & (u + v < 1.01)
    return r
P0, P1 = np.array([20., 2041.]), np.array([57., 2050.]); L = np.linalg.norm(P1 - P0); d = (P1 - P0) / L; n = np.array([-d[1], d[0]])
SZ = lambda s: np.interp(s, [0, L], [3.0, 3.8])      # połowa jezdni: od drogi do szerokości mostu
NOWE = {'asphalt': [], 'grass': []}; ss = np.arange(-6, L + 6.01, 1.)
for s0, s1 in zip(ss, ss[1:]):
    for m, q in (('asphalt', np.linspace(-1, 1, 7)), ('grass', None)):
        pasy = list(zip(q, q[1:])) if m == 'asphalt' else [(a_, a_ + 1.) for a_ in np.arange(-12, 12)]
        for a_, b_ in pasy:
            if m == 'asphalt': of = [(s0, a_ * SZ(s0)), (s1, a_ * SZ(s1)), (s1, b_ * SZ(s1)), (s0, b_ * SZ(s0))]
            else:
                if max(abs(a_), abs(b_)) <= SZ(s0) - .3: continue
                of = [(s0, a_), (s1, a_), (s1, b_), (s0, b_)]
            Q = np.array([P0 + d * s + n * o for s, o in of]); U, V = np.meshgrid((.1, .5, .9), (.1, .5, .9)); f = np.stack([(1 - U) * (1 - V), U * (1 - V), U * V, (1 - U) * V], -1) @ Q
            if pokryte(f[..., 0], f[..., 1]).all(): continue
            NOWE[m].append(np.stack([Q[:, 0], G(Q[:, 0], Q[:, 1]) + (.012 if m == 'asphalt' else -.03), -Q[:, 1]], 1))
hdr = [dict(p) for p in I['parts']]; buf = [raw.tobytes()]; off = len(raw)
for m, q in NOWE.items():
    P = np.array(q); w = W[m]; c = w['p'].reshape(-1, 3); KT = cKDTree(c[:, [0, 2]]); u = w['u'].reshape(-1, 2); bl = KT.query([[40, -2045]], k=min(400, len(c)))[1][0]
    if P[:, :, 0].size and (P[0, 1, 0] - P[0, 0, 0]) * 1 != 0:
        N_ = np.cross(P[0, 1] - P[0, 0], P[0, 2] - P[0, 0]); P = P if N_[1] > 0 else P[:, ::-1]
    e = np.linalg.norm(w['p'][:, 1] - w['p'][:, 0], axis=1); g = np.linalg.norm(w['u'][:, 1] - w['u'][:, 0], axis=1); sk = float(np.median(g[e > .5] / e[e > .5])); print(m, len(P), 'skala wzoru', round(sk, 3)); X_ = np.array([[sk, 0], [0, -sk], [0, 0]])
    f = P.reshape(-1, 3); k = KT.query(f[:, [0, 2]])[1]; O = dict(p=f, u=np.c_[f[:, [0, 2]], np.ones(len(f))] @ X_, l=w['l'].reshape(-1, 2)[k], r=w['r'].reshape(-1, 3)[k]); h = dict(mat=m, quads=len(P), off=off); b = b''
    for nm in 'pulr': lo, sk, by = u16(O[nm]); h[nm] = [lo, sk]; b += by
    b += np.tile(np.array([[0, 127, 0]], 'i1'), (len(f), 1)).T.tobytes() + w['c'].reshape(-1, 4)[k].round().astype('u1').T.tobytes(); hdr.append(h); buf.append(b); off += len(b)
I['parts'] = hdr; I['wyciete'].append('dojazd_mostu'); S[0] = base64.b64encode(zlib.compress(b''.join(buf), 9)).decode(); json.dump(S, open(A / 'zatoka-siatka.json', 'w')); json.dump(I, open(A / 'zatoka.json', 'w'), separators=(',', ':'))
