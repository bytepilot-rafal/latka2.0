"""Robi w Pogodnej miejsce na dom obok (nakładka szwagier): wszystko z działki znika, a ziemia jest przycinana dokładnie po granicy (wielokąt, nie prostokąt jak w wytnij.py).
Użycie: python szwagier_sektor.py <web/assets> [--spis] [--dom <nakładka> <sektor>], domyślnie szwagier w sektorze pogodna. Drugi raz nic nie robi; po nowym wypaleniu Pogodnej puścić ponownie, po ogrod5_sektor.py."""
import sys, json, zlib, base64, numpy as np, shapely
from pathlib import Path
A = Path(sys.argv[1]); DOM, BAZA = sys.argv[sys.argv.index('--dom') + 1:][:2] if '--dom' in sys.argv else ('szwagier', 'pogodna'); SZW = DOM == 'szwagier'; PI, PS = A / f'{BAZA}.json', A / f'{BAZA}-siatka.json'; I = json.load(open(PI)); S = json.load(open(PS)); raw = np.frombuffer(zlib.decompress(base64.b64decode(S[0])), 'u1'); SPIS = '--spis' in sys.argv
if DOM in I.get('wyciete', []) and not SPIS: print('już wycięte'); sys.exit()
P_ = shapely.Polygon([(x, -z) for x, z in json.load(open(A / f'{DOM}.json'))['granica']]); PB = P_.buffer(.02); shapely.prepare(PB); shapely.prepare(P_)
U5 = np.array((-333.9, 1248.2)); FX = np.array((-.3333, -.9428)); FY = np.array((.9428, -.3333)); lok = lambda x, y: (-((x - U5[0]) * FY[0] + (y - U5[1]) * FY[1]), -((x - U5[0]) * FX[0] + (y - U5[1]) * FX[1]))
ZIE = ('grass', 'asphalt', 'paving', 'piach', 'cobble', 'deck')
def u16(a): lo = a.min(0); sk = np.maximum(a.max(0) - lo, 1e-6) / 65535; v = np.round((a - lo) / sk).astype('<u2'); d = np.diff(v, axis=0, prepend=np.zeros((1, v.shape[1]), '<u2')).astype('<u2'); b = d.T.copy().view('u1').reshape(v.shape[1], -1, 2); return [round(float(x), 7) for x in lo], [float('%.7g' % x) for x in sk], b.transpose(0, 2, 1).tobytes()
def czytaj(p):
    m = p['quads'] * 4; k = p['off']; O = {}
    for nm, c in (('p', 3), ('u', 2), ('l', 2), ('r', 3)):
        a = np.empty((m, c))
        for j in range(c): d = raw[k:k + m].astype('u2') + (raw[k + m:k + 2 * m].astype('u2') << 8); a[:, j] = p[nm][0][j] + np.cumsum(d, dtype='u2').astype('u2') * p[nm][1][j]; k += 2 * m
        O[nm] = a.reshape(-1, 4, c)
    O['n'] = raw[k:k + 3 * m].reshape(3, m).astype('i1').T.astype(float).reshape(-1, 4, 3); k += 3 * m; O['c'] = raw[k:k + 4 * m].reshape(4, m).T.astype(float).reshape(-1, 4, 4); return O
DZ = [czytaj(p) for p in I['parts']]
for p, O in zip(I['parts'], DZ):
    Q = O['p']; x, y, z = Q[..., 0].mean(1), -Q[..., 2].mean(1), Q[..., 1]; w = shapely.contains_xy(P_.buffer(3), x, y)
    if SPIS and w.any(): u, d = lok(x[w], y[w]); print(p['mat'], int(w.sum()), 'u', np.percentile(u, (0, 10, 50, 90, 100)).round(1), 'd', np.percentile(d, (0, 10, 50, 90, 100)).round(1), 'z', z[w].min().round(1), z[w].max().round(1))
    if SPIS: u, d = lok(x, y); k = (u > 14.9) & (u < 21) & (d > 2.4) & (d < 5.2) & (p['mat'] not in ZIE); [print('   przy furtce', p['mat'], int(((np.floor(u[k]) == a) & (np.floor(d[k]) == b)).sum()), (a, b)) for a in range(14, 21) for b in range(2, 6) if ((np.floor(u[k]) == a) & (np.floor(d[k]) == b)).any()]
if SPIS: sys.exit()
hdr, buf, off, ile = [], [], 0, [0, 0]
def zapisz(mat, CZ):
    global off
    c = len(CZ['p']) // 4
    for a0 in range(0, c, 16000):
        a1 = min(c, a0 + 16000); h = dict(mat=mat, quads=a1 - a0, off=off); b = b''
        for nm in 'pulr': lo, sk, by = u16(CZ[nm][a0 * 4:a1 * 4]); h[nm] = [lo, sk]; b += by
        b += np.clip(CZ['n'][a0 * 4:a1 * 4], -127, 127).round().astype('i1').T.tobytes() + np.clip(CZ['c'][a0 * 4:a1 * 4], 0, 255).round().astype('u1').T.tobytes(); hdr.append(h); buf.append(b); off += len(b)
for p, O in zip(I['parts'], DZ):
    Q = O['p']; x, y = Q[..., 0], -Q[..., 2]; cx, cy = x.mean(1), y.mean(1); u, d = lok(cx, cy); w = shapely.contains_xy(PB, cx, cy)
    if SZW and p['mat'] in ('lisc', 'krzew', 'metal', 'brick', 'plaster', 'plot', 'cobble', 'paving'): w |= (u > 15.56) & (u < 20.8) & (d > (2.3 if p['mat'] in ('lisc', 'krzew', 'metal') else 3.0)) & (d < 5.1) & (Q[..., 1].min(1) > 23.0)      # stary cokół ze słupkami i tujami przy narożniku numeru 5
    if SZW and p['mat'] in ('lisc', 'krzew', 'metal'): w |= (u > 20.05) & (u < 51.2) & (d > -17.6) & (d < 4.9)      # gałęzie wystające z działki
    st = np.zeros(len(Q), bool)
    if p['mat'] in ZIE:
        po = shapely.polygons(np.stack([x, y], -1)); ok = abs(O['n'][..., 1].mean(1)) > 85; st = ok & shapely.intersects(po, P_) & ~shapely.covered_by(po, PB); w = np.where(ok, shapely.covered_by(po, PB), w)
    if not (w | st).any(): s = 27 * len(Q) * 4; hdr.append(dict(p, off=off)); buf.append(raw[p['off']:p['off'] + s].tobytes()); off += s; continue
    ile[0] += int(w.sum()); CZ = {nm: [O[nm][~(w | st)].reshape(-1, O[nm].shape[-1])] for nm in O}
    for i in np.where(st)[0]:
        for T in ((0, 1, 2), (0, 2, 3)):
            tr = np.stack([x[i][list(T)], y[i][list(T)]], -1); a, b, c = tr; D = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
            if abs(D) < 1e-5: continue
            R = shapely.Polygon(tr).difference(P_)
            if R.area < 1e-4: continue
            for g in shapely.get_parts(shapely.constrained_delaunay_triangles(R)):
                if g.area < 1e-5: continue
                k = np.array(g.exterior.coords)[:3]
                if ((k[1] - k[0])[0] * (k[2] - k[0])[1] - (k[1] - k[0])[1] * (k[2] - k[0])[0]) * D < 0: k = k[::-1]
                k = k[[0, 1, 2, 2]]; s = ((k[:, 0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (k[:, 1] - a[1])) / D; t = ((b[0] - a[0]) * (k[:, 1] - a[1]) - (k[:, 0] - a[0]) * (b[1] - a[1])) / D; wg = np.stack([1 - s - t, s, t], -1); ile[1] += 1
                for nm in O: CZ[nm].append(wg @ O[nm][i][list(T)])
    zapisz(p['mat'], {nm: np.concatenate(v) for nm, v in CZ.items()})
I['parts'] = hdr; t = I['teren']; nx, ny = t['nx'], t['ny']; n = nx * ny; W, L = 2 * (nx - 1), 2 * (ny - 1); gr = np.frombuffer(zlib.decompress(base64.b64decode(I['grunt'])), 'u1').copy(); M = gr[2 * n:2 * n + W * L].reshape(L, W); my, mx = np.mgrid[0:L, 0:W]; pr = shapely.contains_xy(P_, mx + t['x'] + .5, my + t['y'] + .5); M[pr] = M[pr] & 0xF0; pr &= shapely.contains_xy(P_.buffer(-1), mx + t['x'] + .5, my + t['y'] + .5); M[pr] |= 3      # pola przecięte granicą zostają wolne: inaczej robi się z nich niewidzialna ściana na ulicy
Z = gr[2 * n + W * L:]; B = np.unpackbits(Z, bitorder='little')[:W * L * 16].reshape(L * 4, W * 4); by, bx = np.mgrid[0:L * 4, 0:W * 4]; X, Y = bx / 4 + t['x'] + .125, by / 4 + t['y'] + .125; u, d = lok(X, Y); w = shapely.contains_xy(P_, X, Y) | SZW & (u > 15.6) & (u < 20.8) & (d > 2.3) & (d < 5.1); print('zderzenia', int(B[w].sum())); B[w] = 0; gr[2 * n + W * L:] = np.packbits(B, axis=None, bitorder='little')[:len(Z)]
wew = lambda q: P_.contains(shapely.Point(q[0], -q[2])); I['lampy'] = [l for l in I['lampy'] if not wew(l)]; I['obiekty'] = [o for o in I['obiekty'] if not wew(o['p'])]
I['grunt'] = base64.b64encode(zlib.compress(gr.tobytes(), 9)).decode(); I.setdefault('wyciete', []).append(DOM); S[0] = base64.b64encode(zlib.compress(b''.join(buf), 9)).decode(); json.dump(S, open(PS, 'w')); json.dump(I, open(PI, 'w'), separators=(',', ':')); print('usunięte ściany', ile[0], 'dodane na granicy', ile[1])
