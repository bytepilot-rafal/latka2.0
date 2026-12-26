"""Szczeliny w nawierzchni: szuka wąskich przerw, pod którymi nic nie ma (przy krawężnikach, między pasami pokładu molo), i zapisuje łaty w web/assets/laty.json.
Łata przejmuje materiał, światło i układ kostki od najbliższej nawierzchni i leży odrobinę niżej, więc wychodzi tylko w szczelinie. Uruchamiać z katalogu repo po każdej zmianie siatki miasta lub sektora: python tools/szczeliny.py"""
import json, zlib, base64, sys, numpy as np, shapely
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
from shapely.strtree import STRtree
A = 'web/assets/'; GRUNT = ('paving', 'grass', 'asphalt', 'cobble', 'deck', 'piach', 'plaster', 'brick', 'metal'); SKAD = ('paving', 'grass', 'asphalt', 'cobble', 'deck', 'piach'); PROMIEN = .32; TYLKO = [float(v) for v in sys.argv[1:5]]
def wczytaj(naz):
    m = naz == 'miasto'; I = json.load(open(A + ('street.json' if m else naz + '.json'))); raw = np.frombuffer(zlib.decompress(base64.b64decode(json.load(open(A + ('street-mesh.json' if m else naz + '-siatka.json')))[0])), 'u1')
    for p in I['parts']:
        if p.get('dyn') or p['mat'] not in GRUNT: continue
        n = p['quads'] * 4; k = p['off']; O = {}
        for nm, c in (('p', 3), ('u', 2), ('l', 2), ('r', 3)):
            a = np.empty((n, c))
            for j in range(c): d = raw[k:k + n].astype('u2') + (raw[k + n:k + 2 * n].astype('u2') << 8); a[:, j] = p[nm][0][j] + np.cumsum(d, dtype='u2').astype('u2') * p[nm][1][j]; k += 2 * n
            O[nm] = a.reshape(-1, 4, c)
        O['n'] = raw[k:k + 3 * n].reshape(3, n).astype('i1').T.astype(float).reshape(-1, 4, 3); k += 3 * n; O['c'] = raw[k:k + 4 * n].reshape(4, n).T.astype(float).reshape(-1, 4, 4); yield p['mat'], O
SEK = ['plaza', 'park', 'retmanska', 'marina', 'zatoka', 'narvil', 'wlad', 'netto', 'szkola', 'warszawska', 'nasielska']
TR, WYS, DAW = [], [], []      # wszystkie trójkąty patrzące w górę; dawcy z siatki miasta
for s in ['miasto'] + SEK:
    for mat, O in wczytaj(s):
        for t in ((0, 1, 2), (0, 2, 3)):
            P = O['p'][:, t]; nn = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); d = np.linalg.norm(nn, axis=1); ok = (d > 1e-5) & (nn[:, 1] > .5 * d)
            if TYLKO: ok &= (P[:, :, 0].max(1) > TYLKO[0]) & (P[:, :, 0].min(1) < TYLKO[2]) & (-P[:, :, 2].min(1) > TYLKO[1]) & (-P[:, :, 2].max(1) < TYLKO[3])
            P = P[ok]; X = np.stack([P[:, :, 0], -P[:, :, 2]], -1); TR += list(shapely.polygons(np.concatenate([X, X[:, :1]], 1))); WYS += list(((P[:, :, 1].min(1) > .3) & (mat != 'metal')) * (1 + (mat == 'deck')))
            if s == 'miasto' and mat in SKAD: g = np.where(ok)[0]; DAW += [(mat, *[O[k][i][list(t)] for k in ('p', 'u', 'l', 'r', 'n', 'c')]) for i in g if nn[i, 1] > .02 and O['p'][i, :, 1].min() > .3]
TR = shapely.make_valid(np.array(TR)); WYS = np.array(WYS); LB = shapely.bounds(TR); DRZ = STRtree(TR)
def domknij(Z, U): return Z.buffer(PROMIEN, join_style='mitre', mitre_limit=2).buffer(-PROMIEN, join_style='mitre', mitre_limit=2).difference(U)
def kafel(k):
    """szczeliny w jednym kwadracie; pokład liczony osobno, bo pod nim bywa piasek dna i dziura wyglądała na zakrytą"""
    i = DRZ.query(box(*k).buffer(3)); w = WYS[i]; W = []
    if not (w > 0).any(): return W
    U = shapely.union_all(TR[i], grid_size=.001); W.append(domknij(shapely.union_all(TR[i][w > 0], grid_size=.001), U))
    if (w == 2).any(): D = shapely.union_all(TR[i][w == 2], grid_size=.001); W.append(domknij(D, D))
    return [g for c in W for g in shapely.get_parts(c.intersection(box(*k))) if g.geom_type == 'Polygon' and g.area > .0008 and not g.buffer(-.0015).is_empty]
if __name__ == '__main__':
    from multiprocessing import Pool
    b = LB[WYS > 0]; X0, Y0, X1, Y1 = b[:, 0].min(), b[:, 1].min(), b[:, 2].max(), b[:, 3].max(); KAF = [(x, y, x + 40, y + 40) for x in np.arange(X0, X1, 40) for y in np.arange(Y0, Y1, 40)]
    with Pool(3) as pu: S = [g for w in pu.imap_unordered(kafel, KAF, chunksize=4) for g in w]
print('trójkąty', len(TR), 'dawcy', len(DAW), 'szczeliny', len(S), 'pole', round(sum(g.area for g in S), 1), flush=True)
DG = np.array([Polygon([(v[0], -v[2]) for v in d[1]]) for d in DAW]); T = STRtree(DG); wy = {}; pom = 0
def attr(d, x, y, dz, k):
    """własności trójkąta-dawcy w punkcie: układ kostki przedłużony, reszta z najbliższego miejsca"""
    P = d[1]; M = np.array([P[:, 0], -P[:, 2], np.ones(3)]); w = np.linalg.solve(M, [x, y, 1]); q = shapely.get_coordinates(shapely.shortest_line(Polygon([(v[0], -v[2]) for v in P]), shapely.Point(x, y)))[0]; b = np.clip(np.linalg.solve(M, [*q, 1]), 0, 1); b /= b.sum()
    return [x, b @ P[:, 1] - dz, -y], w @ d[2], b @ d[3], b @ d[4], b @ d[5], (b @ d[6]) * [k, k, k, 1]
for g in S:
    waska = g.buffer(-.03).is_empty; o = g.buffer(.07, join_style='mitre'); i = DRZ.query(o); i = i[WYS[i] == 2] if waska and (WYS[i] == 2).any() else i; g = o.intersection(shapely.union_all([g.buffer(.002), *TR[i]], grid_size=.001)).simplify(.004)      # zakład tylko pod sąsiednią nawierzchnią, nigdy poza jej brzeg
    if g.area > 30 or max(g.bounds[2] - g.bounds[0], g.bounds[3] - g.bounds[1]) > 3: b = g.bounds; KW = [box(x, y, x + 2, y + 2) for x in np.arange(b[0], b[2], 2) for y in np.arange(b[1], b[3], 2)]
    else: KW = [None]
    for k in KW:
        h = g if k is None else g.intersection(k)
        for f in shapely.get_parts(h):
            if f.geom_type != 'Polygon' or f.area < 1e-4: continue
            for t in shapely.constrained_delaunay_triangles(f).geoms:
                if t.area < 1e-5: continue
                c = t.centroid; i = T.query_nearest(c, max_distance=.8) if len(T) else []
                if not len(i): pom += 1; continue
                d = DAW[max(i, key=lambda j: DAW[j][1][:, 1].mean())]; fuga = d[0] == 'deck' and waska; V = [attr(d, x, y, .010 if fuga else .012, .4 if fuga else 1) for x, y in list(t.exterior.coords)[:3]]; e = wy.setdefault(d[0], [[] for _ in range(6)])
                if (V[1][0][0] - V[0][0][0]) * (-V[2][0][2] + V[0][0][2]) - (-V[1][0][2] + V[0][0][2]) * (V[2][0][0] - V[0][0][0]) < 0: V = V[::-1]
                for v in V: [e[j].extend(v[j]) for j in range(6)]
R = [3, 3, 4, 2, 0, 0]; json.dump({m: [[round(float(v), r) if r else round(float(v)) for v in a] for a, r in zip(e, R)] for m, e in wy.items()}, open(A + 'laty.json', 'w'), separators=(',', ':'))
print({m: len(e[0]) // 9 for m, e in wy.items()}, 'bez dawcy', pom)
if TYLKO: np.save(sys.argv[5], np.array([g.bounds for g in S]))
