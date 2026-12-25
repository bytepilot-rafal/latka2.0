"""Robi w gotowym sektorze miejsce na nakładkę (marina, retmanska, szkola, lotnisko…) bez ponownego wypalania: ściany leżące w prostokącie znikają, ściany na jego krawędzi są dzielone i przycinane, a maska przepuszcza grę do nakładki.
Użycie: python wytnij.py <web/assets> <sektor> <nakładka> x0 y0 x1 y1 [--droga "x,y,x,y…:szer"]… Drugi raz dla tej samej nakładki nic nie robi. Woda zostaje."""
import sys, json, zlib, base64, numpy as np, shapely
from pathlib import Path
from shapely.geometry import LineString
A, N, NAK = Path(sys.argv[1]), sys.argv[2], sys.argv[3]; X0, Y0, X1, Y1 = map(float, sys.argv[4:8]); MIA = N == 'miasto'; PI, PS = (A / 'street.json', A / 'street-mesh.json') if MIA else (A / f'{N}.json', A / f'{N}-siatka.json'); I = json.load(open(PI)); S = json.load(open(PS));      # miasto: tylko siatka, teren gry zostaje
raw = np.frombuffer(zlib.decompress(base64.b64decode(S[0])), 'u1')
JUZ = NAK in I.get('wyciete', [])
if JUZ and '--droga' not in sys.argv: print('już wycięte'); sys.exit()
t = I['teren']; nx, ny = t['nx'], t['ny']; gr = np.frombuffer(zlib.decompress(base64.b64decode(json.load(open(A / 'teren.json'))[0] if MIA else I['grunt'])), 'u1').copy(); n = nx * ny; H = (np.cumsum((gr[:n].astype(int) + (gr[n:2 * n].astype(int) << 8)).reshape(ny, nx), 1) & 65535) / 200 - 5
from scipy.ndimage import map_coordinates
wys = lambda x, y: map_coordinates(H, [(np.asarray(y) - t['y']) / 2, (np.asarray(x) - t['x']) / 2], order=1, mode='nearest')
def u16(a): lo = a.min(0); sk = np.maximum(a.max(0) - lo, 1e-6) / 65535; v = np.round((a - lo) / sk).astype('<u2'); d = np.diff(v, axis=0, prepend=np.zeros((1, v.shape[1]), '<u2')).astype('<u2'); b = d.T.copy().view('u1').reshape(v.shape[1], -1, 2); return [round(float(x), 7) for x in lo], [float('%.7g' % x) for x in sk], b.transpose(0, 2, 1).tobytes()
hdr, buf, off, ile, ZNIK = [], [], 0, [0, 0], set()
if JUZ: hdr, buf = I['parts'], [raw.tobytes()]
for p in [] if JUZ else I['parts']:
    m = p['quads'] * 4; k = p['off']; O = {}
    for nm, c in (('p', 3), ('u', 2), ('l', 2), ('r', 3)):
        a = np.empty((m, c))
        for j in range(c): d = raw[k:k + m].astype('u2') + (raw[k + m:k + 2 * m].astype('u2') << 8); a[:, j] = p[nm][0][j] + np.cumsum(d, dtype='u2').astype('u2') * p[nm][1][j]; k += 2 * m
        O[nm] = a.reshape(-1, 4, c)
    O['n'] = raw[k:k + 3 * m].reshape(3, m).astype('i1').T.astype(float).reshape(-1, 4, 3); k += 3 * m; O['c'] = raw[k:k + 4 * m].reshape(4, m).T.astype(float).reshape(-1, 4, 4)
    Q = O['p']; x, y = Q[..., 0], -Q[..., 2]; cx, cy = x.mean(1), y.mean(1); w = (cx > X0) & (cx < X1) & (cy > Y0) & (cy < Y1)
    if p.get('dyn') and p['dyn'][0][0] != 1:      # ruchome rzeczy miasta: znikają w całości, numeracja pozostałych się nie zmienia
        z_, D_, a = np.ones(len(Q), bool), [], 0
        for i_, c_ in p['dyn']:
            wsr = X0 < x[a:a + c_].mean() < X1 and Y0 < y[a:a + c_].mean() < Y1; z_[a:a + c_] = not wsr; a += c_
            if wsr: ZNIK.add(i_ - 2)
            else: D_.append([i_, c_])
        ile[0] += int((~z_).sum())
        if D_:
            h = dict(p, quads=int(z_.sum()), off=off, dyn=D_); b = b''
            for nm in 'pulr': lo, sk, by = u16(O[nm][z_].reshape(-1, O[nm].shape[-1])); h[nm] = [lo, sk]; b += by
            b += O['n'][z_].reshape(-1, 3).round().astype('i1').T.tobytes() + O['c'][z_].reshape(-1, 4).round().astype('u1').T.tobytes(); hdr.append(h); buf.append(b); off += len(b)
        continue
    if p['mat'] == 'water' or not ((x.max(1) > X0 + .02) & (x.min(1) < X1 - .02) & (y.max(1) > Y0 + .02) & (y.min(1) < Y1 - .02)).any(): 
        h = dict(p, off=off); s = sum(2 * m * c for c in (3, 2, 2, 3)) + 7 * m; hdr.append(h); buf.append(raw[p['off']:p['off'] + s].tobytes()); off += s; continue
    plas = np.ptp(Q[..., 1], 1) < .45 * np.maximum(np.ptp(x, 1), np.ptp(y, 1)); wsz = (x.min(1) >= X0 - .02) & (x.max(1) <= X1 + .02) & (y.min(1) >= Y0 - .02) & (y.max(1) <= Y1 + .02); styk = (x.max(1) > X0 + .02) & (x.min(1) < X1 - .02) & (y.max(1) > Y0 + .02) & (y.min(1) < Y1 - .02) & ~wsz & plas & (np.maximum(np.ptp(x, 1), np.ptp(y, 1)) > .6)
    zost = ~w & ~styk; ile[0] += int((~zost & ~styk).sum()); CZ = {nm: [O[nm][zost]] for nm in O}
    for i in np.where(styk)[0]:      # płaska ściana na krawędzi: siatka drobnych pól, te spoza prostokąta zostają i dochodzą dokładnie do linii
        r = int(np.clip(np.ceil(max(np.ptp(x[i]), np.ptp(y[i])) / 1.5), 2, 12)); U, V = np.meshgrid(np.linspace(0, 1, r + 1), np.linspace(0, 1, r + 1)); wg = np.where((U >= V)[..., None], np.stack([1 - U, U - V, V, 0 * U], -1), np.stack([1 - V, 0 * U, U, V - U], -1)); P = {nm: np.tensordot(wg, O[nm][i], 1) for nm in O}
        px, py = P['p'][..., 0].copy(), -P['p'][..., 2]; wew = (px > X0) & (px < X1) & (py > Y0) & (py < Y1); dd = np.stack([px - X0, X1 - px, py - Y0, Y1 - py], -1); kt = dd.argmin(-1); qx, qy = px.copy(), py.copy(); sn = wew
        for j, (os, v) in enumerate(((0, X0), (0, X1), (1, Y0), (1, Y1))): z = sn & (kt == j); (qx if os == 0 else qy)[z] = v
        g = lambda a: np.stack([a[:-1, :-1], a[:-1, 1:], a[1:, 1:], a[1:, :-1]], 2).reshape(r * r, 4, -1); ob = lambda a: g(a[..., None])[..., 0]; wn = ob(wew.astype(float)).all(1); K = ~wn; h0 = wys(px, py)
        if not MIA and p['mat'] in ('grass', 'asphalt', 'paving', 'piach', 'cobble'): P['p'][..., 1] = np.where(wew, wys(qx, qy) + (P['p'][..., 1] - h0), P['p'][..., 1])
        P['p'][..., 0], P['p'][..., 2] = qx, -qy
        for nm in O: CZ[nm].append(g(P[nm])[K])
        ile[1] += int(K.sum())
    CZ = {nm: np.concatenate(v).reshape(-1, O[nm].shape[-1]) for nm, v in CZ.items()}; c = len(CZ['p']) // 4
    for a0 in range(0, c, 16000):
        a1 = min(c, a0 + 16000); h = dict(mat=p['mat'], quads=a1 - a0, off=off); b = b''
        for nm in 'pulr': lo, sk, by = u16(CZ[nm][a0 * 4:a1 * 4]); h[nm] = [lo, sk]; b += by
        b += np.clip(CZ['n'][a0 * 4:a1 * 4], -127, 127).round().astype('i1').T.tobytes() + np.clip(CZ['c'][a0 * 4:a1 * 4], 0, 255).round().astype('u1').T.tobytes(); hdr.append(h); buf.append(b); off += len(b)
I['parts'] = hdr; W, L = 2 * (nx - 1), 2 * (ny - 1); M = gr[2 * n:2 * n + W * L].reshape(L, W); my, mx = np.mgrid[0:L, 0:W]; mx, my = mx + t['x'] + .5, my + t['y'] + .5; pr = (mx > X0) & (mx < X1) & (my > Y0) & (my < Y1); pr &= (M & 3) != 2; M[pr] = M[pr] & 0xF0 | 3
Z = gr[2 * n + W * L:]; B = np.unpackbits(Z, bitorder='little')[:W * L * 16].reshape(L * 4, W * 4); by, bx = np.mgrid[0:L * 4, 0:W * 4]; bx, by = bx / 4 + t['x'] + .125, by / 4 + t['y'] + .125
for k, a in enumerate(sys.argv):      # przejazd przez teren, który w tym sektorze był zamknięty
    if a == '--droga': q, s = sys.argv[k + 1].split(':'); q = [float(v) for v in q.split(',')]; l = LineString(list(zip(q[::2], q[1::2]))).buffer(float(s) / 2, cap_style='flat'); d = shapely.contains_xy(l, mx, my) & ((M & 3) == 3) & ~pr; M[d] = 1 << 4; B[shapely.contains_xy(l, bx, by)] = 0
gr[2 * n + W * L:] = np.packbits(B, axis=None, bitorder='little')[:len(Z)]
if 'lampy' in I: I['lampy'] = [l for l in I['lampy'] if not (X0 < l[0] < X1 and Y0 < -l[2] < Y1)]
if I.get('obiekty'): I['obiekty'] = [o for o in I['obiekty'] if not (X0 < o['p'][0] < X1 and Y0 < -o['p'][2] < Y1)]
if MIA:
    WN = lambda q_: X0 < q_[0] < X1 and Y0 < -q_[2] < Y1; I['zycie']['lampy'] = [l for l in I['zycie']['lampy'] if not WN(l)]; I['tkaniny'] = [l for l in I['tkaniny'] if not WN(l['p'])]; I['zycie']['obiekty'] = [o for o in I['zycie']['obiekty'] if not WN(o['p'])]
    for i_, o in enumerate(I['dyn']):      # wpis zostaje, żeby numery się zgadzały, ale leży poza zasięgiem gry
        if i_ in ZNIK or WN(o['a']) and WN(o.get('b') or o['a']):
            for k in ('a', 'b', 'sw'):
                if o.get(k): o[k] = [t['x'] + 1.5, -40, -(t['y'] + 1.5)]
if not MIA: I['grunt'] = base64.b64encode(zlib.compress(gr.tobytes(), 9)).decode()
I.setdefault('wyciete', []); JUZ or I['wyciete'].append(NAK); S[0] = base64.b64encode(zlib.compress(b''.join(buf), 9)).decode(); json.dump(S, open(PS, 'w')); json.dump(I, open(PI, 'w'), separators=(',', ':')); print(N, '-', NAK, 'usunięte ściany', ile[0], 'dodane na styku', ile[1])
