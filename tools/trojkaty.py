"""Trójkąty w lightmapie: wyspa jest prostokątem, a trójkąt (czworokąt z dwoma ostatnimi rogami w jednym punkcie) zajmuje tylko pół.
Pusta, czarna połowa wciekała przy odszumianiu i wyrównywaniu do środka, więc dostaje lustrzane odbicie tej zapełnionej."""
import numpy as np
def ktore(G): co = G['co'].astype(float); return (np.linalg.norm(co[:, 2] - co[:, 3], axis=1) < 1e-4) & (G['rect'][:, 2] > 1)
def odbij(l, G, brzeg=0):      # brzeg: ile tekseli przy przekątnej jest już przybrudzonych czernią (po odszumieniu)
    l = np.array(l)
    for x, y, w, h in G['rect'][ktore(G)]:
        j, i = np.meshgrid(np.arange(w), np.arange(h)); u, v = (j + .5) / w, (i + .5) / h; p = l[y:y + h, x:x + w]; b = min(brzeg / min(w, h), .25)
        m = v > u - .5 / max(w, h) - b; su, sv = np.clip(np.maximum(u, v) + b * .5, 0, 1), np.clip(np.minimum(u, v) - b * .5, 0, 1); ii, jj = np.clip((sv * h).astype(int), 0, h - 1), np.clip((su * w).astype(int), 0, w - 1); o = p[ii, jj]      # (u,v) -> (v,u): po przekątnej bez szwu
        z = m if brzeg else m & ((v > u) | (p.max(-1) <= 0)) & (o.max(-1) > 0); p[z] = o[z]
    return l
def wyrownaj(l, G, B_=5, sig=.5):
    """wspólne światło na stykach: każda powierzchnia dostaje łagodną poprawkę, żeby zgadzała się z sąsiadami w tej samej płaszczyźnie"""
    from scipy.spatial import cKDTree
    from scipy.ndimage import map_coordinates
    rc, co, n = G['rect'], G['co'].astype(float), G['n'].astype(float); a = np.linalg.norm(np.cross(co[:, 1] - co[:, 0], co[:, 3] - co[:, 0]), axis=1); ids = np.where((rc[:, 2] > 1) & (a > .12))[0]; pos, nor, val, own, siat = [], [], [], [], {}; troj = ktore(G)
    for i in ids:
        x, y, w, h = rc[i]; nx, ny = max(1, round(w / B_)), max(1, round(h / B_)); ex, ey = np.linspace(0, w, nx + 1).astype(int), np.linspace(0, h, ny + 1).astype(int); p = l[y:y + h, x:x + w]
        s = np.add.reduceat(np.add.reduceat(p, ey[:-1], 0), ex[:-1], 1) / (np.diff(ey)[:, None, None] * np.diff(ex)[None, :, None]); u, v = np.meshgrid((np.arange(nx) + .5) / nx, (np.arange(ny) + .5) / ny); u, v = u[..., None], v[..., None]
        if troj[i]: u, v = np.maximum(u, v), np.minimum(u, v)      # odbita połowa leży tam, gdzie jej wzór
        siat[i] = (len(own) and own[-1][1], nx, ny); o = siat[i][0]; own.append((i, o + nx * ny)); pos.append((co[i, 0] + (co[i, 1] - co[i, 0]) * u + (co[i, 2] - co[i, 1]) * v if troj[i] else (co[i, 0] * (1 - u) + co[i, 1] * u) * (1 - v) + (co[i, 3] * (1 - u) + co[i, 2] * u) * v).reshape(-1, 3)); nor.append(np.repeat(n[i][None], nx * ny, 0)); val.append(s.reshape(-1, 3))
    pos, nor, val = map(np.concatenate, (pos, nor, val)); kto = np.repeat([i for i, _ in own], np.diff([0] + [o for _, o in own])); F = np.concatenate([pos, nor * 2], 1); d, j = cKDTree(F).query(F, k=40, distance_upper_bound=sig * 2.4, workers=-1); ok = np.isfinite(d); j = np.where(ok, j, 0); w = np.exp(-(d / sig) ** 2) * ok; w[~ok] = 0; sam = w * (kto[j] == kto[:, None])
    sr = lambda W_: (W_[..., None] * val[j]).sum(1) / W_.sum(1)[:, None]; k = np.clip((sr(w) + .002) / (sr(sam) + .002), .35, 2.8); print('wyrównanie: próbki', len(pos), 'mediana poprawki', round(float(np.median(np.abs(np.log(k)))), 3)); l = l.copy()
    for i in ids:
        o, nx, ny = siat[i]; x, y, w_, h_ = rc[i]; g = k[o:o + nx * ny].reshape(ny, nx, 3); yy, xx = np.meshgrid((np.arange(h_) + .5) / h_ * ny - .5, (np.arange(w_) + .5) / w_ * nx - .5, indexing='ij'); q = np.stack([map_coordinates(g[..., c], (yy, xx), order=1, mode='nearest') for c in range(3)], -1); l[y:y + h_, x:x + w_] *= q
        # powielony brzeg, żeby filtrowanie nie łapało czerni spoza wyspy
        l[y - 1, x:x + w_] = l[y, x:x + w_]; l[y + h_, x:x + w_] = l[y + h_ - 1, x:x + w_]; l[y - 1:y + h_ + 1, x - 1] = l[y - 1:y + h_ + 1, x]; l[y - 1:y + h_ + 1, x + w_] = l[y - 1:y + h_ + 1, x + w_ - 1]
    return l
