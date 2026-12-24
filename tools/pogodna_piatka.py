"""Pogodna 5, poprawki gotowej siatki bez ponownego wypalania: studnia i koło od wozu według zdjęć stoją pod samym oknem, a rower i bagażnik auta przechodzą do ruchomych modeli (pogodna5.json, pogodna5-mesh.json). Auta w sektorze przestają być częścią ściany.
Użycie: python pogodna_piatka.py <web/assets> [--info]. Drugi raz nic nie robi; po nowym wypaleniu Pogodnej (i pogodna_wschod.py) trzeba puścić go jeszcze raz."""
import sys, json, zlib, base64, math, numpy as np
from pathlib import Path
A = Path(sys.argv[1]); INFO = '--info' in sys.argv; I = json.load(open(A / 'pogodna.json')); S = json.load(open(A / 'pogodna-siatka.json')); raw = np.frombuffer(zlib.decompress(base64.b64decode(S[0])), 'u1').copy()
if I.get('piatka') and not INFO: print('już poprawione'); sys.exit()
U5 = np.array((-333.9, 1248.2)); FX = np.array((-.3333, -.9428)); FY = np.array((-FX[1], FX[0]))
Z5 = I['obiekty'][0]['p'][1] - .03
def lok(P):
    """świat gry → u wzdłuż elewacji, t w głąb od lica, z nad progiem"""
    d = np.stack([P[..., 0], -P[..., 2]], -1) - U5; return np.stack([-(d @ FY), d @ FX, P[..., 1] - Z5], -1)
def swi(u, t, z): p = U5 + FX * t - FY * u; return (p[0], z + Z5, -p[1])
def kie(n): w = FX * n[1] - FY * n[0]; return (w[0], n[2], -w[1])
C = []
for p in I['parts']:
    n = p['quads'] * 4; k = p['off']; O = {}
    for nm, c in (('p', 3), ('u', 2), ('l', 2), ('r', 3)):
        a = np.empty((n, c))
        for j in range(c): d = raw[k:k + n].astype('u2') + (raw[k + n:k + 2 * n].astype('u2') << 8); a[:, j] = p[nm][0][j] + np.cumsum(d, dtype='u2').astype('u2') * p[nm][1][j]; k += 2 * n
        O[nm] = a
    O['n'] = raw[k:k + 3 * n].reshape(3, n).astype('i1').T.copy(); k += 3 * n; O['c'] = raw[k:k + 4 * n].reshape(4, n).T.copy(); C.append((p['mat'], O))
RUCH = dict(studnia=((1.15, 3.0), (-2.60, -1.02), (-.05, 1.70)), kolo=((2.55, 3.55), (-1.72, -1.38), (-.05, .92)), rower=((4.6, 6.45), (-.65, -.055), (-.02, 1.08)), relingi=((10.3, 12.1), (-2.2, -.5), (1.47, 1.66)))
ZOST = ('grass', 'cobble', 'paving', 'krzew', 'lisc', 'piach', 'water')
if INFO:
    for mat, O in C:
        Q = lok(O['p'].reshape(-1, 4, 3))
        for nm, b in RUCH.items():
            w = np.all([(Q[..., i] > b[i][0]) & (Q[..., i] < b[i][1]) for i in range(3)], 0).all(1)
            if w.any(): i = np.where(w)[0]; print(nm, mat, len(i), 'c', O['c'].reshape(-1, 4, 4)[i].mean((0, 1)).round(), 'r', O['r'].reshape(-1, 4, 3)[i[0], 0].round(2), 'z', Q[i][..., 2].min().round(2), Q[i][..., 2].max().round(2), 'u', O['u'].reshape(-1, 4, 2)[i[0]].round(2).tolist(), 'p', Q[i[0]].round(2).tolist())
        w = (abs(Q[..., 1]) < .12).all(1) & (Q[..., 0] > 0).all(1) & (Q[..., 0] < 5).all(1) & (Q[..., 2] < 1.2).all(1)
        if w.any(): print('ściana', mat, w.sum(), [(Q[i].min(0).round(2).tolist(), Q[i].max(0).round(2).tolist()) for i in np.where(w)[0][:6]])
        w = (Q[..., 1].min(1) < -1) & (Q[..., 1].max(1) > -2) & (Q[..., 0].min(1) < 2.1) & (Q[..., 0].max(1) > 2.1) & (Q[..., 2].max(1) < .1) & (Q[..., 2].min(1) > -.5)
        if w.any(): print('ziemia', mat, w.sum(), [(Q[i].min(0).round(2).tolist(), Q[i].max(0).round(2).tolist()) for i in np.where(w)[0][:4]])
    sys.exit()
# ---------- światło pożyczone ze ściany i ziemi w tym samym miejscu ----------
SC, TR = [], []
for mat, O in C:
    Q = lok(O['p'].reshape(-1, 4, 3)); L = O['l'].reshape(-1, 4, 2); r = O['r'].reshape(-1, 4, 3)
    if mat == 'plaster':
        for i in np.where((abs(Q[..., 1]) < .005).all(1) & (np.ptp(Q[..., 0], 1) > .5) & (Q[..., 0].min(1) > -.1) & (Q[..., 0].max(1) < 6.6) & (Q[..., 2].max(1) < 3.5))[0]: SC.append((Q[i], L[i], r[i, 0]))
    if mat == 'grass':
        for i in np.where((Q[..., 1].max(1) > -2.4) & (Q[..., 1].min(1) < .1) & (Q[..., 0].max(1) > .5) & (Q[..., 0].min(1) < 5) & (np.ptp(Q[..., 2], 1) < .1) & (Q[..., 1].min(1) > -5))[0]:
            for w in ((0, 1, 2), (0, 2, 3)): TR.append((Q[i][list(w)], L[i][list(w)]))
def lm_sciana(u, z):
    b = None
    for q_, l_, r in SC:
        lo, hi = q_.min(0), q_.max(0); uu, zz = np.clip(u, lo[0] + .02, hi[0] - .02), np.clip(z, max(lo[2], .27) + .01, hi[2] - .01); d = abs(uu - u) + abs(zz - z)
        if b is None or d < b[0]: M = np.c_[q_[:, 0], q_[:, 2], np.ones(4)]; K = np.linalg.lstsq(M, l_, rcond=None)[0]; b = (d, np.array([uu, zz, 1]) @ K)
    return b[1]
def lm_ziemia(u, t):
    b = None
    for q_, l_ in TR:
        M = np.c_[q_[:, :2], np.ones(3)]
        if abs(np.linalg.det(M)) < 1e-6: continue
        w = np.linalg.solve(M.T, [u, t, 1]); m = -min(0, w.min()); w = np.clip(w, .01, 1); w /= w.sum()
        if b is None or m < b[0]: b = (m, w @ l_)
    return b[1]
R_ = np.random.default_rng(5); NOWE = dict(plaster=[], metal=[])
def sciana(mat, P, n, col, osx, sk=.5, cien=1.):
    """czworokąt P w układzie domu; osx = kierunek słojów, cien = ile światła dochodzi"""
    # tynk rozciągnięty wzdłuż słojów wygląda jak surowe drewno
    P = np.array(P, float); n = np.array(n, float); n /= np.linalg.norm(n); m = P.mean(0); lm = lm_ziemia(m[0], min(m[1], -.35)) if n[2] > .5 else lm_sciana(m[0], m[2] + .05); a = np.cross(P[1] - P[0], P[2] - P[0])
    if a @ n < 0: P = P[::-1]
    o = np.array(osx, float); o /= np.linalg.norm(o); w = np.cross(n, o); w /= np.linalg.norm(w) + 1e-9; k = R_.uniform(0, 4, 2); uv = np.stack([P @ w * 1.9, P @ o * .13], 1) + k + (80, 4) if mat == 'plaster' else np.stack([P @ w, P @ o], 1) * sk + (165, 10); NOWE[mat].append((np.array([swi(*p) for p in P]), uv, np.repeat(lm[None], 4, 0) + (P[:, [0, 2]] - m[[0, 2]]) * 0, np.array(kie(n)), np.clip(np.array(col) * cien * 128, 0, 255)))
def klocek(o, ex, ey, ez, col, mat='plaster', cien=(1, 1, 1, 1, 1, .45), sl=0):
    """deska: narożnik środka o, półosie ex, ey, ez; słoje wzdłuż wybranej osi"""
    o, E = np.array(o, float), [np.array(v, float) for v in (ex, ey, ez)]; g = R_.uniform(.82, 1.16)
    for i in range(3):
        a, b = E[(i + 1) % 3], E[(i + 2) % 3]
        for s in (1, -1):
            n = E[i] * s; nn = n / np.linalg.norm(n); c = o + n; ci = 1. if nn[2] > .3 else .5 if nn[2] < -.3 else .92 if abs(nn[1]) > .5 else .78; ax = E[sl] if i != sl else a; sciana(mat, [c - a - b, c + a - b, c + a + b, c - a + b], n, [v * g for v in col], ax, cien=ci)
def walec(mat, pts, r, col, m=8, cien=1.):
    pts = [np.array(p, float) for p in pts]; r = r if isinstance(r, (list, tuple)) else [r] * len(pts); pier = []
    for i, p in enumerate(pts):
        d = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]; d /= np.linalg.norm(d) + 1e-9; h = np.array((0, 0, 1.)) if abs(d[2]) < .9 else np.array((1., 0, 0)); a = np.cross(d, h); a /= np.linalg.norm(a); b = np.cross(d, a); pier.append([p + r[i] * (a * math.cos(w) + b * math.sin(w)) for w in np.linspace(0, 2 * math.pi, m + 1)])
    for i in range(len(pts) - 1):
        for k in range(m): q_ = [pier[i][k], pier[i][k + 1], pier[i + 1][k + 1], pier[i + 1][k]]; c = np.mean(q_, 0) - (pts[i] + pts[i + 1]) / 2; sciana(mat, q_, c, col, pts[i + 1] - pts[i], cien=cien * (.72 + .28 * c[2] / (np.linalg.norm(c) + 1e-9)))
# ---------- studnia: dwuspadowy daszek z desek na zakład, szczyty z wyciętym rombem, zastrzały, wałek z korbą, skrzynia z bali ----------
DA, SZ, BA, WA = (.70, .235, .18), (.52, .15, .11), (.47, .17, .12), (.17, .11, .08); su, st, L2 = 2.20, -.47, .50; Zk, Ze, B2 = .885, .615, .40; ka = math.atan2(Zk - Ze, B2)
for s in (-1, 1):
    N = 5; dl = math.hypot(B2, Zk - Ze) / N
    for k in range(N):      # deski na zakład: każda wyżej leżąca zachodzi na niższą
        d = (k + .5) * dl; t = B2 * (1 - d / (N * dl)); z = Ze + (Zk - Ze) * d / (N * dl); e = np.array((0, s * math.cos(ka), -math.sin(ka))); n = np.array((0, s * math.sin(ka), math.cos(ka))); e2 = e * math.cos(.13) + n * math.sin(.13); n2 = n * math.cos(.13) - e * math.sin(.13)
        klocek((su + R_.uniform(-.006, .006), st + s * t, z + .012), (L2, 0, 0), e2 * (dl * .5 + .012), n2 * .010, DA)
klocek((su, st, Zk + .022), (L2 + .004, 0, 0), (0, .034, 0), (0, 0, .011), DA)      # listwa na kalenicy
for s in (-1, 1):      # szczyt: otwarty romb z krokwi i zastrzałów, przez środek biegnie słup
    u = su + s * (L2 - .085); W4 = (.024, 0, 0); zd = Ze - .205
    for w in (-1, 1):
        for a, b, g in (((w * (B2 - .035), Ze - .012), (0, Zk - .030), .032), ((w * (B2 - .055), Ze - .030), (0, zd), .034)):
            d = np.array((0, b[0] - a[0], b[1] - a[1])) / 2; n = np.cross((1, 0, 0), d); klocek((u, st + (a[0] + b[0]) / 2, (a[1] + b[1]) / 2), W4, n / np.linalg.norm(n) * g, d * 1.04, SZ, sl=2)
    klocek((u - s * .004, st, (.34 + Zk - .05) / 2), (.030, 0, 0), (0, .036, 0), (0, 0, (Zk - .05 - .34) / 2), SZ, sl=2)
walec('plaster', [(su - L2 - .02, st, .47), (su + L2 - .10, st, .47)], .050, WA, 12, .7)
for a in np.linspace(-.12, .12, 9): walec('metal', [(su + a, st + .058 * math.cos(w), .47 + .058 * math.sin(w)) for w in np.linspace(0, 2 * math.pi, 11)], .010, (.46, .38, .26), 4, .7)      # sznur
walec('metal', [(su + .02, st - .068, .47), (su + .02, st - .068, .36)], .007, (.46, .38, .26), 4)
walec('metal', [(su + L2 - .12, st, .47), (su + L2 + .02, st, .47), (su + L2 + .03, st - .10, .43), (su + L2 + .11, st - .10, .43)], .010, (.07, .07, .075), 6)
for k in range(4):      # skrzynia z półokrągłych bali na zrąb
    z = .045 + k * .085
    for s in (-1, 1): walec('plaster', [(su - .42, st + s * .30, z), (su + .42, st + s * .30, z)], .046, BA, 8); walec('plaster', [(su + s * .34, st - .38, z + .010), (su + s * .34, st + .38, z + .010)], .046, BA, 8)
    for s in (-1, 1):
        for w in (-1, 1): walec('plaster', [(su + s * .42, st + w * .30, z), (su + s * .421, st + w * .30, z)], [.046, .001], (.40, .24, .16), 8); walec('plaster', [(su + s * .34, st + w * .38, z + .010), (su + s * .34, st + w * .381, z + .010)], [.046, .001], (.40, .24, .16), 8)
sciana('plaster', [(su - .33, st - .28, .30), (su + .33, st - .28, .30), (su + .33, st + .28, .30), (su - .33, st + .28, .30)], (0, 0, 1), (.04, .032, .028), (1, 0, 0))
# ---------- koło od wozu: gruby drewniany wieniec z obręczą, dwanaście szprych, piasta; oparte o ścianę ----------
KO, ku, kt, kr = (.34, .20, .135), 2.99, -.30, .335; hy = np.array((0, math.sin(.20), math.cos(.20))); hx = np.array((math.cos(.10), math.sin(.10), 0)); hy = hy - hx * (hy @ hx); hy /= np.linalg.norm(hy); hn = np.cross(hx, hy); hn = -hn if hn[1] > 0 else hn; sr = np.array((ku, kt, .015 + kr * hy[2]))
pk = lambda a, r, d=0.: sr + hx * r * math.cos(a) + hy * r * math.sin(a) + hn * d; M = 36
for i in range(M):
    a, b = 2 * math.pi * i / M, 2 * math.pi * (i + 1) / M; c = (a + b) / 2; g = 1.12 if (i // 6) % 2 else .92; kol = [v * g for v in KO]; ra = hx * math.cos(c) + hy * math.sin(c); sl = -hx * math.sin(c) + hy * math.cos(c)
    for d in (-1, 1): sciana('plaster', [pk(a, kr - .062, d * .024), pk(b, kr - .062, d * .024), pk(b, kr - .010, d * .024), pk(a, kr - .010, d * .024)], hn * d, kol, sl, cien=1 if d > 0 else .5); sciana('metal', [pk(a, kr - .010, d * .021), pk(b, kr - .010, d * .021), pk(b, kr, d * .021), pk(a, kr, d * .021)], hn * d, (.16, .10, .08), sl)
    sciana('metal', [pk(a, kr, -.021), pk(b, kr, -.021), pk(b, kr, .021), pk(a, kr, .021)], ra, (.16, .10, .08), sl, cien=.55 + .45 * max(0, ra[2])); sciana('plaster', [pk(a, kr - .062, -.024), pk(b, kr - .062, -.024), pk(b, kr - .062, .024), pk(a, kr - .062, .024)], -ra, kol, sl, cien=.6)
for i in range(12): a = 2 * math.pi * (i + .5) / 12; walec('plaster', [pk(a, .045), pk(a, .13), pk(a, kr - .055)], [.017, .021, .015], KO, 6, .95)
walec('plaster', [sr - hn * .055, sr - hn * .03, sr + hn * .03, sr + hn * .075, sr + hn * .078], [.050, .066, .066, .046, .001], KO, 12); walec('metal', [sr + hn * .045, sr + hn * .060], .0585, (.16, .10, .08), 12); walec('metal', [sr + hn * .078, sr + hn * .082], [.022, .001], (.03, .025, .02), 8)
# ---------- wyjęcie starych części i zapis ----------
CEGL = None
for mat, O in C:      # cokół domu od ulicy: czerwona klinkierka zamiast brązowego tynku
    if mat != 'plaster': continue
    Q = lok(O['p'].reshape(-1, 4, 3)); w = (Q[..., 1].min(1) > -.05) & (Q[..., 1].max(1) < .01) & (Q[..., 2].max(1) < .26) & (Q[..., 0].min(1) > -.06) & (Q[..., 0].max(1) < 6.6) & (np.ptp(Q[..., 0], 1) > .3) & (O['c'].reshape(-1, 4, 4)[:, 0, 0] < 110); k4 = np.repeat(w, 4)
    if w.any(): N_ = {k: v[k4].copy() for k, v in O.items()}; P = lok(N_['p']); N_['u'] = np.stack([P[:, 0], P[:, 2] + P[:, 1]], 1) * .5 + (80, 4); N_['c'][:, :3] = (150, 78, 60); CEGL = N_ if CEGL is None else {k: np.r_[CEGL[k], N_[k]] for k in N_}; [O.__setitem__(k, v[~k4]) for k, v in list(O.items())]; print('cokół', w.sum())
if CEGL: C.append(('brick', CEGL))
hdr, buf, off, wyj = [], [], 0, {k: [] for k in RUCH}
def u16(a): lo = a.min(0); sk = np.maximum(a.max(0) - lo, 1e-6) / 65535; v = np.round((a - lo) / sk).astype('<u2'); d = np.diff(v, axis=0, prepend=np.zeros((1, v.shape[1]), '<u2')).astype('<u2'); b = d.T.copy().view('u1').reshape(v.shape[1], -1, 2); return [round(float(x), 7) for x in lo], [float('%.7g' % x) for x in sk], b.transpose(0, 2, 1).tobytes()
for mat, O in C:
    Q = lok(O['p'].reshape(-1, 4, 3)); prec = np.zeros(len(Q), bool)
    if mat not in ZOST:
        for nm, b in RUCH.items(): w = np.all([(Q[..., i] > b[i][0]) & (Q[..., i] < b[i][1]) for i in range(3)], 0).all(1) & ~prec; prec |= w; [wyj[nm].append((Q[i], O['c'].reshape(-1, 4, 4)[i], O['n'].reshape(-1, 4, 3)[i])) for i in np.where(w)[0]]
    ileq = int((~prec).sum()); k4 = np.repeat(~prec, 4); O = {k: v[k4] for k, v in O.items()}
    if NOWE.get(mat) and abs(lok(O['p'])[:, :2]).max(1).min() < 12 and ileq < 11000:
        W = NOWE.pop(mat); P = np.concatenate([w[0] for w in W]); n = len(P); r = [1427.8, 50, Z5]; O = dict(p=np.r_[O['p'], P], u=np.r_[O['u'], np.concatenate([w[1] for w in W])], l=np.r_[O['l'], np.concatenate([w[2] for w in W])], r=np.r_[O['r'], np.repeat([r], n, 0)], n=np.r_[O['n'], np.repeat(np.round(np.array([w[3] for w in W]) * 127).astype('i1'), 4, 0)], c=np.r_[O['c'], np.repeat(np.array([[*w[4], 128] for w in W]).round().astype('u1'), 4, 0)]); ileq += len(W); print('dołożone', mat, len(W))
    if not ileq: continue
    b = b''; h = dict(mat=mat, quads=ileq, off=off)
    for nm in 'pulr': lo, sk, by = u16(O[nm]); h[nm] = [lo, sk]; b += by
    b += O['n'].T.tobytes() + O['c'].T.tobytes(); hdr.append(h); buf.append(b); off += len(b)
assert not NOWE, list(NOWE); print({k: len(v) for k, v in wyj.items()}); I['parts'] = hdr
# drobna siatka zderzeń: znikają stara studnia, rower i bryły aut, wchodzi nowa studnia z kołem
t = I['teren']; nx, ny = t['nx'], t['ny']; W, L = 2 * (nx - 1), 2 * (ny - 1); gr = np.frombuffer(zlib.decompress(base64.b64decode(I['grunt'])), 'u1').copy(); o0 = 2 * nx * ny + W * L; Z = gr[o0:]; B = np.unpackbits(Z, bitorder='little')[:W * L * 16].reshape(L * 4, W * 4); M_ = gr[2 * nx * ny:o0].reshape(L, W); by, bx = np.mgrid[0:L * 4, 0:W * 4]; bx, by = bx / 4 + t['x'] + .125, by / 4 + t['y'] + .125
def pole(x0, y0, kat, l, w, v):
    c, s = math.cos(kat), math.sin(kat); a, b = (bx - x0) * c + (by - y0) * s, -(bx - x0) * s + (by - y0) * c; m = (abs(a) < l) & (abs(b) < w); B[m] = v; Y_, X_ = np.where(m); j, i = np.unique(np.stack([Y_ // 4, X_ // 4]), axis=1); print('  auto na polach', np.unique(M_[j, i] & 3, return_counts=True))
d = np.stack([bx, by], -1) - U5; lu, lt = -(d @ FY), d @ FX
for a in RUCH.values(): m = (lu > a[0][0] - .15) & (lu < a[0][1] + .15) & (lt > a[1][0] - .15) & (lt < min(a[1][1] + .1, -.16)); B[m & (a[2][1] < 1.6)] = 0
for o in I['obiekty']: pole(o['p'][0], -o['p'][2], o['a'], 2.55, 1.12, 0)
B[(lu > su - .52) & (lu < su + .52) & (lt > -.92) & (lt < .1)] = 1; B[(lu > ku - .34) & (lu < ku + .34) & (lt > -.42) & (lt < .1)] = 1
gr[o0:] = np.packbits(B, axis=None, bitorder='little')[:len(Z)]; I['grunt'] = base64.b64encode(zlib.compress(gr.tobytes(), 9)).decode()
# ---------- ruchome: rower i bagażnik auta jako modele ZY (x w bok, y w górę, −z w przód) ----------
MIN = 0; blob, parts = b'', []
def model(node, mat, P, N, K):
    global blob
    P = np.array(P, float).reshape(-1, 3); N = np.array(N, float).reshape(-1, 3); K = np.array(K).reshape(-1, 4).astype('u1'); idx = np.concatenate([np.array([0, 1, 2, 0, 2, 3]) + i for i in range(0, len(P), 4)]).astype('<u2'); lo = P.min(0); sk = float(np.ptp(P, 0).max()) / 65535; blob += b'\0' * (-len(blob) % 4); of = len(blob); blob += np.round((P - lo) / sk).astype('<u2').tobytes(); blob += b'\0' * (-len(blob) % 4); blob += np.round(N * 127).astype('i1').tobytes(); blob += b'\0' * (-len(blob) % 4); blob += K.tobytes() + idx.tobytes(); parts.append(dict(node=node, mat=mat, verts=len(P), offset=of, sk=sk, p0=[round(float(v), 5) for v in lo], idx=len(idx)))
from collections import defaultdict
def rura(G, mat, pts, r, col, m=6):
    pts = [np.array(p, float) for p in pts]; r = r if isinstance(r, (list, tuple)) else [r] * len(pts); pier = []
    for i, p in enumerate(pts):
        d = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]; d /= np.linalg.norm(d) + 1e-9; h = np.array((1., 0, 0)) if abs(d[0]) < .9 else np.array((0, 1., 0)); a = np.cross(d, h); a /= np.linalg.norm(a); b = np.cross(d, a); pier.append([(p + r[i] * (a * math.cos(w) + b * math.sin(w)), a * math.cos(w) + b * math.sin(w)) for w in np.linspace(0, 2 * math.pi, m + 1)])
    for i in range(len(pts) - 1):
        for k in range(m):
            q_ = [pier[i][k], pier[i][k + 1], pier[i + 1][k + 1], pier[i + 1][k]]; c = np.cross(q_[1][0] - q_[0][0], q_[2][0] - q_[0][0]) @ (q_[0][1] + q_[1][1]); q_ = q_ if c > 0 else q_[::-1]; G[mat][0] += [v[0] for v in q_]; G[mat][1] += [v[1] for v in q_]; G[mat][2] += [[*(min(255, math.sqrt(max(v, 0)) * 255) for v in col), 255]] * 4
G = defaultdict(lambda: [[], [], []]); R1, HB = .335, .5; rz, ch, ro = (.030, .030, .034), (.62, .62, .64), (.80, .16, .26); p2 = lambda z, y, x=0.: (x, y - HB, z)      # rower stoi prosto, środek na wysokości HB
OS, TY, KR = -.52, .52, .06      # przednia i tylna oś, korba
for z in (OS, TY):
    kl = [p2(z + R1 * math.cos(a), .345 + R1 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 25)]; rura(G, 'rubber', kl, .017, rz, 7); rura(G, 'chrome', [p2(z + (R1 - .021) * math.cos(a), .345 + (R1 - .021) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 25)], .008, ch, 4); rura(G, 'chrome', [p2(z, .345, -.045), p2(z, .345, .045)], .018, ch, 8)
    for i in range(20): a = i * 2 * math.pi / 20; rura(G, 'chrome', [p2(z, .345, .022 * (-1) ** i), p2(z + (R1 - .02) * math.cos(a), .345 + (R1 - .02) * math.sin(a))], .0018, ch, 3)
    rura(G, 'lakb', [p2(z + (R1 + .035) * math.cos(a), .345 + (R1 + .035) * math.sin(a)) for a in np.linspace(.15 if z < 0 else -.25, 2.5 if z < 0 else 2.9, 13)], .020, ro, 5)
GL, GD, SI = p2(-.36, .86), p2(-.33, .74), p2(.24, .80)
for a, b, r in ((GD, p2(KR, .30), .017), (p2(-.345, .80), p2(.17, .57), .015), (SI, p2(KR, .30), .015)): rura(G, 'lakb', [a, b], r, ro, 8)
for x in (-.045, .045): rura(G, 'lakb', [p2(TY, .345, x), p2(KR, .30, x * .5)], .009, ro, 5); rura(G, 'lakb', [p2(TY, .345, x), p2(.20, .70, x * .3)], .008, ro, 5); rura(G, 'chrome', [p2(OS, .345, x), p2(-.42, .60, x), GD], .010, ch, 6)
rura(G, 'lakb', [GD, GL], .021, ro, 8); rura(G, 'chrome', [GL, p2(-.375, .95), p2(-.40, .98)], .012, ch, 6); rura(G, 'chrome', [p2(-.24, 1.0, -.29), p2(-.38, 1.01, -.19), p2(-.41, .98, 0), p2(-.38, 1.01, .19), p2(-.24, 1.0, .29)], .011, ch, 6)
for s in (-1, 1): rura(G, 'rubber', [p2(-.24, 1.0, s * .29), p2(-.15, .995, s * .305)], .016, rz, 7); rura(G, 'chrome', [p2(KR, .30, s * .07), p2(KR + s * .10, .30 - s * .13, s * .075)], .010, ch, 5); rura(G, 'rubber', [p2(KR + s * .10, .30 - s * .13, s * .08), p2(KR + s * .10, .30 - s * .13, s * .17)], .022, rz, 4)
rura(G, 'chrome', [SI, p2(.265, .90)], .012, ch, 6); rura(G, 'leather', [p2(.05, .945), p2(.14, .945), p2(.27, .94), p2(.36, .945), p2(.37, .945)], [.012, .026, .065, .070, .01], (.03, .028, .028), 8); rura(G, 'chrome', [p2(KR, .30, -.05), p2(KR, .30, .05)], .024, ch, 8); rura(G, 'chrome', [p2(KR + .09 * math.cos(a), .30 + .09 * math.sin(a), .055) for a in np.linspace(0, 2 * math.pi, 17)], .006, ch, 4)
for y in (.39, .21): rura(G, 'rubber', [p2(KR, y, .055), p2(TY, .345 + (y - .30) * .35, .055)], .004, (.10, .09, .08), 4)
rura(G, 'chrome', [p2(TY - .10, .71), p2(TY + .20, .70)], .006, ch, 4); [rura(G, 'chrome', [p2(.25, .72, x), p2(TY + .20, .70, x)], .006, ch, 4) for x in (-.06, .06)]; [rura(G, 'chrome', [p2(TY, .345, x), p2(TY + .06, .70, x)], .005, ch, 4) for x in (-.06, .06)]; rura(G, 'paint', [p2(-.455, .86), p2(-.50, .86), p2(-.505, .86)], [.030, .036, .001], (.85, .85, .8), 8)
for m, (P, N, K) in G.items(): model('rower5', 'cloth' if m == 'paint' else m, P, N, K)
au = I['obiekty'][0]; ce = lok(np.array([au['p']]))[0]; G = defaultdict(lambda: [[], [], []])
for x in (-.40, .40): rura(G, 'rubber', [(-.66, 1.47, x), (-.64, 1.555, x), (.64, 1.555, x), (.66, 1.47, x)], .018, (.03, .03, .035), 6)
for x in (-.43, .43): rura(G, 'rubber', [(x, 1.575, -.66), (x, 1.590, -.60), (x, 1.590, .60), (x, 1.575, .66)], [.010, .022, .022, .010], (.03, .03, .035), 6)
for m, (P, N, K) in G.items(): model('i20_rel', m, P, N, K)
json.dump(dict(parts=parts, pivots=dict(rower5=[0, 0, 0], i20_rel=[0, 0, 0])), open(A / 'pogodna5.json', 'w'), separators=(',', ':')); json.dump([base64.b64encode(zlib.compress(blob, 9)).decode()], open(A / 'pogodna5-mesh.json', 'w'))
rp = swi(5.54, -.41, 0); I['rower'] = dict(p=[round(float(rp[0]), 3), round(Z5 + .0, 3), round(float(rp[2]), 3)], a=round(math.degrees(math.atan2(-kie((-1, 0, 0))[0], -kie((-1, 0, 0))[2])), 2), pochyl=-10.); print('rower', I['rower'], 'auto', ce.round(2)); I['piatka'] = 1
S[0] = base64.b64encode(zlib.compress(b''.join(buf), 9)).decode(); json.dump(S, open(A / 'pogodna-siatka.json', 'w')); json.dump(I, open(A / 'pogodna.json', 'w'), separators=(',', ':')); print('części', len(hdr), 'bajtów modelu', len(blob))
