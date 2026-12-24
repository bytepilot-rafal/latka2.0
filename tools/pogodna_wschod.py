"""Poprawka gotowej siatki Pogodnej bez ponownego wypalania: usuwa sztuczną górę na wschód od Pułtuskiej (wysokość brała się tam z krawędzi miasta) i wycina prostokąt, w którym stoi budowa odwiertu (sektor_odwiert.py).
Użycie: python pogodna_wschod.py <web/assets>. Drugi raz nic nie robi; po nowym wypaleniu Pogodnej trzeba puścić go jeszcze raz."""
import sys, json, zlib, base64, numpy as np
from pathlib import Path
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree
A = Path(sys.argv[1]); I = json.load(open(A / 'pogodna.json')); S = json.load(open(A / 'pogodna-siatka.json')); raw = np.frombuffer(zlib.decompress(base64.b64decode(S[0])), 'u1').copy(); X0, X1, Y0, Y1 = -190, -126, 1260, 1380
if I.get('wschod'): print('już poprawione'); sys.exit()
W_ = json.load(open(Path(__file__).parent / 'pogodna.json'))['dem']; WZ = np.array(W_['z']).reshape(W_['ny'], W_['nx']); t_ = json.load(open(A / 'street.json'))['teren']; n_ = t_['nx'] * t_['ny']; v = np.frombuffer(zlib.decompress(base64.b64decode(json.load(open(A / 'teren.json'))[0]))[:2 * n_], 'u1').reshape(2, -1); MIA = (np.cumsum((v[0].astype(int) + (v[1].astype(int) << 8)).reshape(t_['ny'], t_['nx']), 1) & 65535)[:, 0] / 200 - 5; YM = t_['y'] + 2 * (t_['ny'] - 1)
gl = lambda k: np.clip(k, 0, 1) ** 2 * (3 - 2 * np.clip(k, 0, 1))
def delta(x, y):
    """o ile obniżyć teren: stara mieszanka z wysokością miasta minus prawdziwa rzeźba; przy krawędzi miasta przejście na 82 m, jak w sektorze Zatoki"""
    x, y = np.asarray(x, float), np.asarray(y, float); z = map_coordinates(WZ, [(y - W_['y']) / W_['d'], (x - W_['x']) / W_['d']], order=1, mode='nearest') - 5.9 + .035; w = np.clip((-130 - x) / 20, 0, 1); k = gl((-130 - x) / 60); return np.where(y > YM, (z - MIA[-1]) * (1 - w) * (1 - k) * (1 - gl((YM + 82 - y) / 82)), 0)
C = []; pnie = []
for p in I['parts']:
    n = p['quads'] * 4; k = p['off']; O = {}
    for nm, c in (('p', 3), ('u', 2), ('l', 2), ('r', 3)):
        a = np.empty((n, c))
        for j in range(c): d = raw[k:k + n].astype('u2') + (raw[k + n:k + 2 * n].astype('u2') << 8); a[:, j] = p[nm][0][j] + np.cumsum(d, dtype='u2').astype('u2') * p[nm][1][j]; k += 2 * n
        O[nm] = a
    O['n'] = raw[k:k + 3 * n].reshape(3, n).astype('i1').T.copy(); k += 3 * n; O['c'] = raw[k:k + 4 * n].reshape(4, n).T.copy(); C.append((p['mat'], O))
    if p['mat'] in ('metal', 'grass'):      # pnie drzew: pionowe wąskie ściany przy ziemi; świerki mają też rdzeń z materiału grass
        Q = O['p'].reshape(-1, 4, 3); m = Q.mean(1); r = np.ptp(Q, 1); ok = (r[:, 1] > .5) & (np.hypot(r[:, 0], r[:, 2]) < 1.2) & (m[:, 0] > -200) & (m[:, 2] < -300); pnie.append(m[ok][:, [0, 2]])
P_ = np.concatenate(pnie); T = cKDTree(P_); ile = [0, 0]; hdr, buf, off = [], [], 0
def u16(a): lo = a.min(0); sk = np.maximum(a.max(0) - lo, 1e-6) / 65535; v = np.round((a - lo) / sk).astype('<u2'); d = np.diff(v, axis=0, prepend=np.zeros((1, v.shape[1]), '<u2')).astype('<u2'); b = d.T.copy().view('u1').reshape(v.shape[1], -1, 2); return [round(float(x), 7) for x in lo], [float('%.7g' % x) for x in sk], b.transpose(0, 2, 1).tobytes()
for mat, O in C:
    Q = O['p'].reshape(-1, 4, 3); m = Q.mean(1); x, y = m[:, 0].copy(), -m[:, 2].copy(); kx, ky = np.stack([Q[..., 0], -Q[..., 2]]); ziem = np.zeros(len(Q), bool)
    if mat in ('lisc', 'krzew', 'metal') or mat == 'grass':
        d, i = T.query(m[:, [0, 2]]); drz = (d < (4.2 if mat == 'lisc' else 3.2 if mat == 'metal' else 1.5)) & (x > -200) & (y > 300) & (np.ptp(Q, 1).max(1) < 9); ziem = (mat == 'grass') & ~((np.ptp(Q[..., 1], 1) > .6) & (np.ptp(Q, 1).max(1) < 9)); drz &= ~ziem; x[drz], y[drz] = P_[i[drz], 0], -P_[i[drz], 1]
    if ziem.any(): kx_, ky_ = kx.copy(), ky.copy()
    else: kx_, ky_ = np.repeat(x[:, None], 4, 1), np.repeat(y[:, None], 4, 1)
    if ziem.any(): kx_[~ziem], ky_[~ziem] = x[~ziem, None], y[~ziem, None]
    D = delta(kx_, ky_); wsch = ziem & (kx.min(1) >= -130.5) & (ky.min(1) > YM); D[wsch] -= .7 * np.clip((kx[wsch] + 130) / 20, 0, 1) if wsch.any() else 0      # za krawędzią leży teren Zatoki
    ile[0] += int((np.abs(D).max(1) > .01).sum()); Q[..., 1] += D; O['r'].reshape(-1, 4, 3)[..., 1:] += np.stack([0 * D, D], -1) if mat in ('krzew', 'plot') else 0
    if ziem.any():
        z = ziem & (np.abs(D).max(1) > .01); u, w = Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0]; N = np.cross(u, w); N *= np.sign(N[:, 1:2]) + (N[:, 1:2] == 0); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9; O['n'].reshape(-1, 4, 3)[z] = np.round(N[z] * 127).astype('i1')[:, None]
    out = (x > X0) & (x < X1) & (y > Y0) & (y < Y1); ile[1] += int(out.sum()); k4 = np.repeat(~out, 4)
    if not k4.any(): continue
    b = b''; h = dict(mat=mat, quads=int(k4.sum() // 4), off=off)
    for nm in 'pulr': lo, sk, by = u16(O[nm][k4]); h[nm] = [lo, sk]; b += by
    b += O['n'][k4].T.tobytes() + O['c'][k4].T.tobytes(); hdr.append(h); buf.append(b); off += len(b)
I['parts'] = hdr; t = I['teren']; nx, ny = t['nx'], t['ny']; gr = np.frombuffer(zlib.decompress(base64.b64decode(I['grunt'])), 'u1').copy(); n = nx * ny
v = gr[:n].astype(int) + (gr[n:2 * n].astype(int) << 8); H = (np.cumsum(v.reshape(ny, nx), 1) & 65535) / 200 - 5; X, Y = np.meshgrid(t['x'] + 2. * np.arange(nx), t['y'] + 2. * np.arange(ny)); H = H + delta(X, Y); v = np.round((H + 5) * 200).astype(int); d = np.diff(v, axis=1, prepend=0) & 65535; gr[:n] = (d & 255).ravel(); gr[n:2 * n] = (d >> 8).ravel()
W, L = 2 * (nx - 1), 2 * (ny - 1); M = gr[2 * n:2 * n + W * L].reshape(L, W); my, mx = np.mgrid[0:L, 0:W]; mx, my = mx + t['x'] + .5, my + t['y'] + .5; pr = (mx > X0) & (mx < X1) & (my > Y0) & (my < Y1); M[pr] = M[pr] & 0xF0 | 3; M[(mx > -199) & (mx < X0) & (np.abs(my - 1292) < 3.4)] = 4 << 4      # do wczytania budowy ściana; wjazd z podkładów przez trawnik
Z = gr[2 * n + W * L:]; B = np.unpackbits(Z, bitorder='little')[:W * L * 16].reshape(L * 4, W * 4); by, bx = np.mgrid[0:L * 4, 0:W * 4]; bx, by = bx / 4 + t['x'] + .125, by / 4 + t['y'] + .125; B[(bx > -199) & (bx < X0) & (np.abs(by - 1292) < 3.4)] = 0; gr[2 * n + W * L:] = np.packbits(B, axis=None, bitorder='little')[:len(Z)]
I['grunt'] = base64.b64encode(zlib.compress(gr.tobytes(), 9)).decode(); I['wschod'] = 1; S[0] = base64.b64encode(zlib.compress(b''.join(buf), 9)).decode(); json.dump(S, open(A / 'pogodna-siatka.json', 'w')); json.dump(I, open(A / 'pogodna.json', 'w'), separators=(',', ':')); print('przesunięte', ile[0], 'usunięte', ile[1], 'części', len(hdr))
