"""Wyjmuje z sektora plaza drewniane barierki kładek do osobnej części siatki (materiał bar), w której każda deska i każdy słupek ma swój przedział ścian.
Dzięki temu w grze (web/barierki.js) pękają pojedyncze belki, zamiast uginać się jak krzaki. Użycie: python barierki.py <web/assets>. Drugi raz nic nie robi; po ponownym wypaleniu plaży trzeba powtórzyć."""
import sys, json, zlib, base64, math, numpy as np
from pathlib import Path
A = Path(sys.argv[1]); PI, PS = A / 'plaza.json', A / 'plaza-siatka.json'; I = json.load(open(PI)); S = json.load(open(PS)); raw = np.frombuffer(zlib.decompress(base64.b64decode(S[0])), 'u1')
if any(p['mat'] == 'bar' for p in I['parts']): print('już wyjęte'); sys.exit()
KOL = (59, 40, 32)      # ciemna bejca barierek po wypaleniu; nic innego na plaży jej nie ma
def u16(a): lo = a.min(0); sk = np.maximum(a.max(0) - lo, 1e-6) / 65535; v = np.round((a - lo) / sk).astype('<u2'); d = np.diff(v, axis=0, prepend=np.zeros((1, v.shape[1]), '<u2')).astype('<u2'); b = d.T.copy().view('u1').reshape(v.shape[1], -1, 2); return [round(float(x), 7) for x in lo], [float('%.7g' % x) for x in sk], b.transpose(0, 2, 1).tobytes()
def czytaj(p):
    m = p['quads'] * 4; k = p['off']; O = {}
    for nm, c in (('p', 3), ('u', 2), ('l', 2), ('r', 3)):
        a = np.empty((m, c))
        for j in range(c): d = raw[k:k + m].astype('u2') + (raw[k + m:k + 2 * m].astype('u2') << 8); a[:, j] = p[nm][0][j] + np.cumsum(d, dtype='u2').astype('u2') * p[nm][1][j]; k += 2 * m
        O[nm] = a.reshape(-1, 4, c)
    O['n'] = raw[k:k + 3 * m].reshape(3, m).astype('i1').T.astype(float).reshape(-1, 4, 3); k += 3 * m; O['c'] = raw[k:k + 4 * m].reshape(4, m).T.astype(float).reshape(-1, 4, 4); return O
def zapisz(O, h):
    global off
    h.update(quads=len(O['p']), off=off); b = b''
    for nm in 'pulr': lo, sk, by = u16(O[nm].reshape(-1, O[nm].shape[-1])); h[nm] = [lo, sk]; b += by
    b += O['n'].reshape(-1, 3).round().astype('i1').T.tobytes() + O['c'].reshape(-1, 4).round().astype('u1').T.tobytes(); hdr.append(h); buf.append(b); off += len(b)
hdr, buf, off, DR = [], [], 0, []
for p in I['parts']:
    m = p['quads'] * 4
    if p['mat'] == 'plot':
        O = czytaj(p); d = np.abs(O['c'][:, 0, :3] - KOL).max(1) < 1.5; DR.append({k: v[d] for k, v in O.items()})
        if d.any():
            if (~d).any(): zapisz({k: v[~d] for k, v in O.items()}, {k: v for k, v in p.items() if k not in 'pulr'})
            continue
    s = 34 // 34 * (2 * m * 10 + 7 * m); hdr.append(dict(p, off=off)); buf.append(raw[p['off']:p['off'] + s].tobytes()); off += s
D = {k: np.concatenate([q[k] for q in DR]) for k in DR[0]}; P = D['p']; n = len(P); e1 = np.linalg.norm(P[:, 1] - P[:, 0], axis=1); e2 = np.linalg.norm(P[:, 2] - P[:, 1], axis=1); dl = np.maximum(e1, e2)
E = np.where((e1 > e2)[:, None, None], np.stack([(P[:, 0] + P[:, 3]) / 2, (P[:, 1] + P[:, 2]) / 2], 1), np.stack([(P[:, 0] + P[:, 1]) / 2, (P[:, 2] + P[:, 3]) / 2], 1)); B, nal = [], np.full(n, -1)      # końce długich ścian
for i in np.where(dl > .3)[0]:
    a, b = E[i]
    for j, g in enumerate(B):
        for u, v in ((a, b), (b, a)):
            if np.linalg.norm(g[0] - u) < .165 and np.linalg.norm(g[1] - v) < .165: g[2].append((i, u, v)); nal[i] = j; break
        if nal[i] >= 0: break
    else: nal[i] = len(B); B.append([a, b, [(i, a, b)]])
K = np.array([(np.mean([q[1] for q in g[2]], 0), np.mean([q[2] for q in g[2]], 0)) for g in B])
for i in np.where(nal < 0)[0]: c = P[i].mean(0); nal[i] = np.linalg.norm(K - c, axis=2).min(1).argmin()
kol = np.argsort(nal, kind='stable'); D = {k: v[kol] for k, v in D.items()}; nal = nal[kol]; bel = []
for j in range(len(B)):
    w = np.where(nal == j)[0]; a, b = K[j]; pion = abs(a[1] - b[1]) > .95 * math.dist(a, b); q = D['p'][w].reshape(-1, 3); o = (b - a) / math.dist(a, b); z = np.array((0, 1., 0)) if not pion else np.array((1., 0, 0)); z = z - o * (z @ o); z /= np.linalg.norm(z); x = np.cross(o, z); sz, wy = np.ptp(q @ x), np.ptp(q @ z); t = 1 if pion else 2 if abs(o[1]) > .4 else 0
    bel.append([int(w[0]), len(w), t, *[round(float(v), 3) for v in (*a, *b)], round(float(min(sz, .15)), 3), round(float(min(wy, .15)), 3)])
zapisz(D, dict(mat='bar', b=bel)); I['parts'] = hdr; S[0] = base64.b64encode(zlib.compress(b''.join(buf), 9)).decode(); json.dump(S, open(PS, 'w')); json.dump(I, open(PI, 'w'), separators=(',', ':'))
print('barierki', n, 'ścian', len(bel), 'belek; rodzaje', [sum(b[2] == t for b in bel) for t in (0, 1, 2)], 'ścian na belkę', sorted({b[1] for b in bel}))
