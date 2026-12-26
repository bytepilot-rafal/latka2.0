"""Wyciąga drzewa z gotowych siatek miasta i sektorów: pień, wysokość, promień korony, gatunek i światło nocne zebrane z liści. Zapisuje web/assets/drzewa.json
(lista drzew oraz numery ścian starych pni, gałęzi i liści, które gra ma ukryć). Użycie: python tools/drzewa_dane.py web/assets [--podglad]"""
import sys, json, zlib, base64, numpy as np
from pathlib import Path
from scipy.spatial import cKDTree
A = Path(sys.argv[1])
I_parts = {}
TINT = np.array([(.20, .16, .13), (.16, .14, .13), (.26, .23, .2), (.2, .15, .1)]); LAS = [(.18, .15, .13), (.34, .18, .11)]      # LAS: uproszczone drzewa w głębi lasu, liściaste i sosny
def wczytaj(naz):
    m = naz == 'miasto'; I = json.load(open(A / ('street.json' if m else naz + '.json'))); raw = np.frombuffer(zlib.decompress(base64.b64decode(json.load(open(A / ('street-mesh.json' if m else naz + '-siatka.json')))[0])), 'u1'); W = []; I_parts[naz] = [p['quads'] for p in I['parts']]
    for ip, p in enumerate(I['parts']):
        if p['mat'] not in ('metal', 'lisc', 'grass') or p.get('dyn') or p.get('o'): continue
        n = p['quads'] * 4; k = p['off']; O = []
        for h, c in ((p['p'], 3), (p['u'], 2), (p['l'], 2), (p['r'], 3)):
            a = np.empty((n, c))
            for j in range(c): v = raw[k:k + n].astype('u2') + (raw[k + n:k + 2 * n].astype('u2') << 8); a[:, j] = h[0][j] + np.cumsum(v, dtype='u2').astype('u2') * h[1][j]; k += 2 * n
            O.append(a)
        nr = np.stack([raw[k + j * n:k + (j + 1) * n].astype('i1') for j in range(3)], -1) / 127; k += 3 * n; col = np.stack([raw[k + j * n:k + (j + 1) * n] for j in range(4)], -1) / 127.5; q = p['quads']
        W.append(dict(i=ip, mat=p['mat'], P=O[0].reshape(q, 4, 3), U=O[1].reshape(q, 4, 2), N=nr.reshape(q, 4, 3), C=col.reshape(q, 4, 4), R=O[3].reshape(q, 4, 3).mean(1)))
    return W
def wezly(P, w, r0, r1):
    """pierwszy odcinek pnia: 5-8 pionowych ścian o wspólnym dolnym pierścieniu -> środek, promień, długość"""
    Y = P[..., 1]; o = np.argsort(Y, 1); lo = np.take_along_axis(P, o[:, :2, None], 1); hi = np.take_along_axis(P, o[:, 2:, None], 1); dl = hi[..., 1].mean(1) - lo[..., 1].mean(1); pl = abs(lo[:, 0, 1] - lo[:, 1, 1]); W_ = np.linalg.norm(lo[:, 0] - lo[:, 1], axis=1)
    ok = np.where((pl < .02) & (dl > .5) & (W_ > .01))[0]; c = lo[ok].mean(1); T = cKDTree(c * (1, 4, 1)); uz = np.zeros(len(ok), bool); D = []
    for j in range(len(ok)):
        if uz[j]: continue
        b = np.array(T.query_ball_point(c[j] * (1, 4, 1), W_[ok[j]] * 2.4 + .02)); b = b[~uz[b]]
        if not 4 <= len(b) <= 12: continue
        R_ = lo[ok[b]].reshape(-1, 3); m = (R_.min(0) + R_.max(0)) / 2; r = np.linalg.norm((R_ - m)[:, [0, 2]], axis=1); uz[b] = True
        if r.std() > .12 * r.mean() + .004 or not r0 < r.mean() < r1: continue
        D.append((m[0], m[1], m[2], r.mean(), dl[ok[b]].mean()))
    return D
def jest(C, t): return (abs(C[:, 0, :3] * 127.5 - np.array(t) * 127.5) < .8).all(1)
if __name__ == '__main__':
    WY = {}
    for naz in ('miasto', 'pogodna', 'narvil', 'zatoka', 'odwiert', *[q for q in ('park', 'plaza', 'marina', 'retmanska', 'szkola', 'lotnisko', 'wlad', 'netto', 'warszawska', 'nasielska', 'polana', 'szwagier', 'nr9c') if (A / f'{q}-siatka.json').exists()]):
        W = wczytaj(naz); me = [w for w in W if w['mat'] == 'metal']; C = np.concatenate([w['C'] for w in me]); P = np.concatenate([w['P'] for w in me]); I_ = np.concatenate([np.stack([np.full(len(w['P']), w['i']), np.arange(len(w['P']))], 1) for w in me]); D = []
        for t in TINT[:3]:
            m = jest(C, t); L = wezly(P[m], None, .03, .7) if m.any() else []
            for x, y, z, r, d in L:
                h = r / (.0286 if naz == 'miasto' else .02835); 
                if abs(d - .3 * h - .4) < .16 * h * .3 + .12: D.append([x, y + .4, z, h, 0, 0])
        m = jest(C, TINT[3]); 
        for x, y, z, r, d in (wezly(P[m], None, .05, .3) if m.any() else []): D.append([x, y + .3, z, (d - .3) / .3 if d > 1 else 4, 1, 0])
        for k, t in enumerate(LAS):
            m = jest(C, t)
            for x, y, z, r, d in (wezly(P[m], None, .03, .7) if m.any() else []):
                h = (d - .3) / .8
                if abs(r / h - .02) < .0025: D.append([x, y + .3, z, h, k, 1])
        D = np.array(D); print(naz, 'liściaste', int((D[:, 4] == 0).sum()), 'świerki', int((D[:, 4] == 1).sum()), 'h', D[:, 3].min().round(1), np.median(D[:, 3]).round(1), D[:, 3].max().round(1), 'ścian barwy', [int(jest(C, t).sum()) for t in TINT]); li = [w for w in W if w['mat'] == 'lisc']; LP = np.concatenate([w['P'].mean(1) for w in li]); LU = np.concatenate([w['U'].mean(1) for w in li]); T = cKDTree(D[:, [0, 2]]); k = 3; dd, ii = T.query(LP[:, [0, 2]], k=min(3, len(D))); best = np.full(len(LP), -1); bd = np.full(len(LP), 9.)
        for q in range(dd.shape[1]):
            g = D[ii[:, q]]; v = (LP[:, 1] - g[:, 1]) / g[:, 3]; s = dd[:, q] / g[:, 3]; o = (v > .02) & (v < 1.25) & (s < np.where(g[:, 4] > .5, .36, .50)) & (s < bd); bd[o] = s[o]; best[o] = ii[o, q]
        cel = np.floor(LU[:, 0] * (3 if naz == 'miasto' else 4)) + (0 if naz == 'miasto' else 4 * np.floor(LU[:, 1] * 2)); li_t = D[np.maximum(best, 0), 4] > .5; dobre = (best >= 0) & (np.isin(cel, [2]) if naz == 'miasto' else np.isin(cel, [0, 1])) & li_t | (best >= 0) & (cel == (0 if naz == 'miasto' else 4)) & ~li_t
        ile = np.bincount(best[dobre], minlength=len(D)); zost = (ile >= np.where(D[:, 5] > .5, 5, 8)) & ((D[:, 0] < 455) if naz == 'miasto' else True); dobre &= zost[np.maximum(best, 0)]; LC = np.concatenate([w['C'].mean(1)[:, :3] for w in li]); LG = np.concatenate([w['R'] for w in li]); LI = np.concatenate([np.stack([np.full(len(w['P']), w['i']), np.arange(len(w['P']))], 1) for w in li]); los = np.random.default_rng(3); T_ = []; zak = {}
        PM = P.mean(1); d_, i_ = T.query(PM[:, [0, 2]], k=min(4, len(D))); pien = np.zeros(len(PM), bool); barwa = [jest(C, t) for t in TINT]; bl_ = [jest(C, t) for t in LAS]; lisB = barwa[0] | barwa[1] | barwa[2]
        for q in range(d_.shape[1]): g = D[i_[:, q]]; v = (PM[:, 1] - g[:, 1]) / g[:, 3]; pien |= zost[i_[:, q]] & (g[:, 5] > .5) & (d_[:, q] < .7) & np.where(g[:, 4] > .5, bl_[1], bl_[0]); pien |= zost[i_[:, q]] & (g[:, 5] < .5) & (v > -.12) & (v < 1.1) & np.where(g[:, 4] > .5, barwa[3] & (d_[:, q] < .35), lisB & (d_[:, q] < g[:, 3] * .52))
        for w in W:      # świerk miał też stożkowy rdzeń z trawy
            if w['mat'] != 'grass': continue
            c = w['P'].mean(1); d2, i2 = T.query(c[:, [0, 2]]); g = D[i2]; v = (c[:, 1] - g[:, 1]) / g[:, 3]; stro = abs(w['N'][:, 0, 1]) < .93; u = np.where(zost[i2] & (g[:, 4] > .5) & (d2 < g[:, 3] * .20) & (v > .02) & (v < 1.1) & stro)[0]
            if len(u): zak[w['i']] = u
        for part in np.unique(I_[pien, 0]): zak[int(part)] = np.concatenate([zak.get(int(part), np.empty(0, int)), I_[pien & (I_[:, 0] == part), 1]])
        for part in np.unique(LI[dobre, 0]): zak[int(part)] = LI[dobre & (LI[:, 0] == part), 1]
        for j in np.where(zost)[0]:
            x, y, z, h, t, las = D[j]; m = dobre & (best == j); c = LP[m] - LP[m].mean(0); lu = (LC[m] ** 2) @ (.3, .6, .1); c /= np.linalg.norm(c, axis=1, keepdims=True) + 1e-6; S6 = []
            for k, s_ in ((0, 1), (0, -1), (1, 1), (1, -1), (2, 1), (2, -1)): w_ = np.clip(c[:, k] * s_, 0, 1) ** 2 + 1e-4; S6.append(float((lu * w_).sum() / w_.sum()))
            if las: S6 = [v / 15 if np.mean(S6) > .08 else v for v in S6]      # liście w głębi lasu nie miały policzonego światła lamp
            u = los.random(); X, Yp = x, -z
            if las and t > .5: g = 9 if u < .85 else 8
            elif t > .5: g = 9 if u < {'miasto': .2, 'pogodna': .25, 'narvil': .55, 'odwiert': .35, 'nr9c': .95}.get(naz, .3) else 8
            elif naz == 'miasto' and abs(X) < 80 and -70 < Yp < 80 and h < 8.6: g = 0
            elif h < 6.3: g = 7 if u < .75 else 4
            else: r_ = {'miasto': (.24, .30, .10, .14, .10, .12) if X > 200 else (.30, .36, .14, .16, 0, .04), 'pogodna': (.22, .22, .16, .30, 0, .10), 'narvil': (.18, .16, .26, .30, 0, .10), 'zatoka': (.12, .08, .06, .22, .28, .24), 'odwiert': (.2, .1, .15, .3, .05, .2)}.get(naz, (.16, .10, .10, .26, .18, .20)); g = 1 + int(np.searchsorted(np.cumsum(r_), u * .9999))
            hn = h * (1.0 if t > .5 else 1.02); T_.append((lambda w: w + [1] if las else w)([round(x, 2), round(y, 2), round(z, 2), round(hn, 2), g, round(float(LG[m, 0].mean()), 1)] + [round(v, 3 if las else 4) for v in S6]))
        bity = {}
        for part, q in zak.items(): n = I_parts[naz][part]; b = np.zeros(n, 'u1'); b[q] = 1; bity[part] = base64.b64encode(zlib.compress(np.packbits(b, bitorder='little').tobytes(), 9)).decode()
        WY[naz] = dict(drzewa=T_, ukryj=bity); print('  zostaje', len(T_), 'gatunki', np.bincount([q[4] for q in T_], minlength=10), 'ukryte ściany', sum(len(q) for q in zak.values()), 'światło', np.percentile([np.mean(q[6:]) for q in T_], (5, 50, 95)).round(4))
    json.dump(WY, open(A / 'drzewa.json', 'w'), separators=(',', ':')); print((A / 'drzewa.json').stat().st_size // 1024, 'kB')
