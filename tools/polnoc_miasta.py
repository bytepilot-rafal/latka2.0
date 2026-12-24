"""Pas między centrum a sektorem retmanska (y 260–308): wyrzuca duże płyty tła, które zakrywały jezdnię, i kładzie w ich miejscu trawę dopasowaną do terenu gry. Użycie: python polnoc_miasta.py <web/assets>; drugi raz nic nie robi."""
import sys, json, zlib, base64, numpy as np
from pathlib import Path
from scipy.ndimage import map_coordinates
A = Path(sys.argv[1]); I = json.load(open(A / 'street.json')); S = json.load(open(A / 'street-mesh.json')); raw = np.frombuffer(zlib.decompress(base64.b64decode(S[0])), 'u1'); X0, X1, Y0, Y1 = 130, 250, 260, 308
if I.get('polnoc'): print('już zrobione'); sys.exit()
t = I['teren']; nx, ny = t['nx'], t['ny']; g = np.frombuffer(zlib.decompress(base64.b64decode(json.load(open(A / 'teren.json'))[0])), 'u1'); n = nx * ny; H = (np.cumsum((g[:n].astype(int) + (g[n:2 * n].astype(int) << 8)).reshape(ny, nx), 1) & 65535) / 200 - 5
wys = lambda x, y: map_coordinates(H, [(np.asarray(y, float) - t['y']) / 2, (np.asarray(x, float) - t['x']) / 2], order=1, mode='nearest')
def czytaj(p):
    m = p['quads'] * 4; k = p['off']; O = {}
    for nm, c in (('p', 3), ('u', 2), ('l', 2), ('r', 3)):
        a = np.empty((m, c))
        for j in range(c): d = raw[k:k + m].astype('u2') + (raw[k + m:k + 2 * m].astype('u2') << 8); a[:, j] = p[nm][0][j] + np.cumsum(d, dtype='u2').astype('u2') * p[nm][1][j]; k += 2 * m
        O[nm] = a
    O['n'] = raw[k:k + 3 * m].reshape(3, m).astype('i1').T.astype(float); k += 3 * m; O['c'] = raw[k:k + 4 * m].reshape(4, m).T.astype(float); return O
def u16(a): lo = a.min(0); sk = np.maximum(a.max(0) - lo, 1e-6) / 65535; v = np.round((a - lo) / sk).astype('<u2'); d = np.diff(v, axis=0, prepend=np.zeros((1, v.shape[1]), '<u2')).astype('<u2'); b = d.T.copy().view('u1').reshape(v.shape[1], -1, 2); return [round(float(x), 7) for x in lo], [float('%.7g' % x) for x in sk], b.transpose(0, 2, 1).tobytes()
hdr, buf, off, wzor, stare = [], [], 0, None, []
def dodaj(mat, O):
    global off
    h = dict(mat=mat, quads=len(O['p']) // 4, off=off); b = b''
    for nm in 'pulr': lo, sk, by = u16(O[nm]); h[nm] = [lo, sk]; b += by
    b += np.clip(O['n'], -127, 127).round().astype('i1').T.tobytes() + np.clip(O['c'], 0, 255).round().astype('u1').T.tobytes(); hdr.append(h); buf.append(b); off += len(b)
for p in I['parts']:
    s = p['quads'] * 4 * 27
    if p['mat'] in ('tower', 'grass'):
        O = czytaj(p); c = O['p'].reshape(-1, 4, 3).mean(1); x, y = c[:, 0], -c[:, 2]
        if p['mat'] == 'grass' and wzor is None:
            d = np.hypot(x - 176, y - 256); i = d.argmin()
            if d[i] < 6: wzor = {nm: O[nm].reshape(len(c), 4, -1)[i] for nm in O}
        Q = O['p'].reshape(-1, 4, 3); w = (p['mat'] == 'tower') & (x > X0) & (x < X1) & (y > Y0) & (y < 321) & (np.ptp(Q[..., 1], 1) < 14) & (np.ptp(Q[..., 0], 1) > 20) & (np.ptp(Q[..., 2], 1) > 20)
        if np.any(w):
            stare.append(Q[w]); O = {nm: O[nm].reshape(len(c), 4, -1)[~w].reshape(-1, O[nm].shape[1]) for nm in O}
            if len(O['p']): dodaj(p['mat'], O)
            continue
    hdr.append(dict(p, off=off)); buf.append(raw[p['off']:p['off'] + s].tobytes()); off += s
stare = np.concatenate(stare); print('płyty', len(stare), stare[..., 0].min(), stare[..., 0].max()); X0, X1 = int(stare[..., 0].min()), int(stare[..., 0].max())
from scipy.interpolate import LinearNDInterpolator
P = stare.reshape(-1, 3); _, i = np.unique(P[:, [0, 2]].round(1), axis=0, return_index=True); T = LinearNDInterpolator(np.stack([P[i, 0], -P[i, 2]], -1), P[i, 1])
gx, gy = np.arange(X0, X1 + 1, 4.), np.append(np.arange(Y0, Y1 + 1, 4.), [314., 321.]); GX, GY = np.meshgrid(gx, gy); k = np.clip(np.minimum(GX - X0, X1 - GX) / 14, 0, 1); k = k * k * (3 - 2 * k); tl = T(GX, GY); hz = wys(GX, GY) - .10 - .32 * np.clip((13 - np.abs(GX - 184)) / 5, 0, 1); hz = hz - np.where(GY > 309, .8, 0); Z = np.where(np.isnan(tl), hz, hz * k + tl * (1 - k)); dzy, dzx = np.gradient(Z, gy, gx); l = np.sqrt(dzx ** 2 + dzy ** 2 + 1); NN = np.stack([-dzx / l, 1 / l, dzy / l], -1) * 127
kw = lambda a: np.stack([a[:-1, :-1], a[:-1, 1:], a[1:, 1:], a[1:, :-1]], 2).reshape(-1, a.shape[-1]); po = kw(np.stack([GX, Z, -GY], -1)); m = len(po); rep = lambda nm: np.tile(wzor[nm].mean(0), (m, 1)); skala = np.ptp(wzor['u'][:, 0]) / max(np.ptp(wzor['p'][:, 0]), .1); rn = np.random.default_rng(3).uniform(.85, 1.1, (m // 4, 1)).repeat(4, 0)
c = rep('c'); c[:, :3] *= rn; dodaj('grass', dict(p=po, u=(po[:, [0, 2]] * [1, -1] - [X0, Y0]) * (skala if .02 < skala < 1 else .333), l=rep('l'), r=rep('r'), n=kw(NN), c=c))
I['parts'] = hdr; I['polnoc'] = 1; S[0] = base64.b64encode(zlib.compress(b''.join(buf), 9)).decode(); json.dump(S, open(A / 'street-mesh.json', 'w')); json.dump(I, open(A / 'street.json', 'w'), separators=(',', ':')); print('trawa', m // 4, 'wzór', wzor['p'][0].round(1), 'skala', skala, wzor['u'].round(2).tolist())
