"""Trasa przejazdu po prawdziwych ulicach Serocka: Kościelna, rynek, Brukowa, Niska, Bulwar Nadnarwiański, plaża, molo. Oś co 0,5 m, wysokości, szerokości, kierunek."""
import json, math, numpy as np
from pathlib import Path
from scipy.ndimage import gaussian_filter, gaussian_filter1d, map_coordinates
from scipy.spatial import cKDTree
import shapely
from shapely.geometry import Polygon
D = json.load(open(Path(__file__).parent / 'mapa.json')); W_ = D['wys']; WZ = np.array(W_['z'])
def dem(x, y): return map_coordinates(WZ, [(np.asarray(y, float) - W_['y0']) / W_['d'], (np.asarray(x, float) - W_['x0']) / W_['d']], order=1, mode='nearest')
WODA = shapely.union_all([Polygon(p) for p in D['woda']]); LAD = shapely.boundary(WODA)
PKT = [(70.8, -112), (64.4, -76), (58.8, -46), (56.4, -36), (50, -34.4), (20, -40), (-30, -48.7), (-41.5, -50.6), (-44.3, -31.5), (-53.1, 16), (-56.4, 32.4), (-41.6, 34.6), (5, 43.3), (39, 49.6), (74.2, 66.2), (90.2, 73.9), (96.4, 78.6), (100.8, 84.4), (105.9, 92.8), (112.8, 106.8), (115.7, 113), (140.6, 166.2), (144.9, 175.5), (154.3, 183.2), (165.4, 189), (177.5, 195.6), (183.4, 190.8), (182, 171.2),
       (181, 161), (179, 139), (177, 113), (173, 70), (167, 47), (165, 33), (166, 11), (167, -4), (163.5, -19), (159.3, -41), (158, -54), (159, -85), (160, -120), (160, -158), (159.5, -192), (160, -206), (164, -214), (173, -215.5), (179.2, -211), (182.7, -200), (191, -190), (212.8, -160.2), (220, -144), (222.9, -134), (230.9, -39), (234.9, -15), (246, 9.8), (283.4, 88.2), (290.2, 105), (292.2, 112.5), (290.6, 121.5), (286.4, 133), (285.8, 158), (286.8, 178), (284, 190), (279.5, 200), (278.8, 211), (278.6, 224), (279.5, 232.2), (290, 232.6), (306.5, 233.2)]
def gesto(p, d=.5):
    p = np.array(p, float); l = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; s = np.linspace(0, l[-1], int(l[-1] / d) + 1); return np.stack([np.interp(s, l, p[:, k]) for k in (0, 1)], 1)
p = gesto(PKT)
for _ in range(2): q = gaussian_filter1d(p, 6.5, axis=0, mode='nearest'); q[0], q[-1] = p[0], p[-1]; p = gesto(q)
P = p; N = len(P); S = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; LEN = S[-1]
T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); K = gaussian_filter1d(np.gradient(np.unwrap(np.arctan2(T[:, 1], T[:, 0]))) / .5, 3)   # + w lewo
WZG = gaussian_filter(WZ, .6)
def dem(x, y):
    """Copernicus ma oczko 30 m i rozmywa skarpę; zdjęcia i drugi pomiar (SRTM) pokazują płaskie centrum, strome zbocze i płaski brzeg, więc profil jest wyostrzony, z różną siłą wzdłuż rzeki"""
    x, y = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(y, float)); h = map_coordinates(WZG, [(y - W_['y0']) / W_['d'], (x - W_['x0']) / W_['d']], order=3, mode='nearest')
    t = np.clip((h - 4.5) / 23, 0, 1); a = np.clip(.72 + .26 * np.sin(y / 41 + .6) + .16 * np.sin(y / 17 + x / 60), .3, 1) * np.interp(y, [40, 110], [1, .55])
    t = t + a * (t ** 3 * (t * (t * 6 - 15) + 10) - t); return np.where(h < 4.5, h / 1.5, np.where(h > 27.5, 27.5 + (h - 27.5) * .45, 3 + t * 24.5))
i_ = lambda x, y: float(S[np.argmin(np.hypot(P[:, 0] - x, P[:, 1] - y))]); SBU = i_(177.5, -213)
H = dem(*P.T); k_ = np.interp(S, [SBU - 150, SBU + 4], [0, 1]); H = H * (1 - k_) + np.interp(S, [LEN - 150, LEN - 95], [1.4, 1.05]) * k_; H = gaussian_filter1d(H, 26, mode='nearest')
HG = gaussian_filter1d(H, 5, mode='nearest'); WX = (286.0, 290.0); H = HG + (S > LEN - 40) * gaussian_filter1d(.85 * np.interp(P[:, 0], WX, [0, 1]), .8, mode='nearest')      # HG = grunt; molo wznosi się nad wodę schodami i podjazdem
KON = lambda s, *kv: np.interp(s, [k for k, _ in kv], [v for _, v in kv])
SB, SN, SP, SM = i_(39, 49.6), i_(177, 195), i_(182, 171), i_(282, 232.3)       # początki: Brukowa, zakręt w Niską, Niska na południe, molo
HW = gaussian_filter1d(KON(S, (0, 3.4), (45, 3.7), (SB, 3.7), (SB + 25, 3.4), (SN, 3.2), (SP, 3.1), (SBU - 14, 3.0), (SBU + 4, 2.25), (SM - 70, 2.25), (SM - 45, 2.8), (SM - 6, 2.8), (SM + 4, 2.85), (LEN, 2.85)), 8)      # połowa jezdni
CH = gaussian_filter1d(KON(S, (0, 2.0), (SB, 2.2), (SB + 20, 1.7), (SN, 1.2), (SBU - 8, 1.1), (SBU + 3, .25), (LEN, .25)), 6)      # chodnik
_R = 1 / np.maximum(np.abs(K), 1e-3)
def bok(i, t):
    """odsunięcie w prawo z ograniczeniem po wewnętrznej stronie łuku"""
    return np.sign(t) * min(abs(t), .9 * _R[i]) if K[i] * t < 0 else t
TREE = cKDTree(P)
def blisko(x, y):
    """najbliższy punkt trasy: droga, odchylenie w prawo, indeks"""
    d, i = TREE.query([x, y]); t = T[i]; e = (x - P[i][0], y - P[i][1]); return S[i] + e[0] * t[0] + e[1] * t[1], e[0] * t[1] - e[1] * t[0], i, d
def pt(s, t=0, dz=0):
    k = np.clip(s / .5, 0, N - 1) * (LEN / .5 / (N - 1)) ** -1; f = lambda a: np.interp(s, S, a); x, y, tx, ty = f(P[:, 0]), f(P[:, 1]), f(T[:, 0]), f(T[:, 1]); return (float(x + ty * t), float(y - tx * t), float(f(H) + dz))
if __name__ == '__main__':
    print('długość', round(LEN), 'najciaśniej R', round(1 / np.abs(K).max(), 1), 'wys', H[0].round(1), H[-1].round(1), 'maks spadek %', round(np.abs(np.gradient(H, S)).max() * 100, 1)); print('odcinki', [round(v) for v in (SB, SN, SP, SBU, SM)])
    for b in D['budynki']:
        g = Polygon(b['p']); d = shapely.distance(g, shapely.points(P)); i = d.argmin()
        if d[i] < 6: print(round(d[i], 1), 's', round(S[i]), 'hw', HW[i].round(1), b['n'], [round(v) for v in g.centroid.coords[0]], round(g.area))
    print('wys co 40 m', [(int(s), round(float(np.interp(s, S, H)), 1)) for s in range(0, int(LEN), 40)])
