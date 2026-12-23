"""Modele stawiane w mieście jako osobne obiekty: auta, łódki, przechodnie i przedmioty do przewrócenia. Użycie: python modele.py <fonty> <web/assets> <roboczy> [--preview]
Bryły, wypalanie cienia w zagłębieniach i zapis pochodzą z rider.py. Przód: +Y, Z w górę. Szyby, lampy i szczeliny aut są w atlasie masek auta.webp (R szkło, G czerń, B lampy).
Materiały: paint i cloth przyjmują kolor egzemplarza, lakb i tkan mają kolor własny."""
import sys
from pathlib import Path
_z = (Path(__file__).parent / 'rider.py').read_text(); _a, _b = _z.index('RED, BLK'), _z.index('# ---- AO do wierzchołków ----'); exec(_z[:_a])
from PIL import Image, ImageDraw
PIV = {}; TYPY = ['hatch', 'kombi', 'suv', 'lodka', 'lodkap', 'zagl', 'pan', 'pani', 'kaptur', 'pacholek', 'kosz', 'karton', 'skrzynka', 'pilka', 'potykacz', 'krzeslo', 'stolik', 'donica', 'kubel', 'zapora', 'paleta', 'gazety']; OX = {n: 12. * i for i, n in enumerate(TYPY)}
def przesun(od, dx):      # gotowe części typu na własne miejsce, żeby cień w zagłębieniach liczył się osobno
    for o in WSZ[od:]: o.data.transform(Matrix.Translation((dx, 0, 0)))
def siatka(node, mat, V, F, col): me = bpy.data.meshes.new(node); me.from_pydata([tuple(map(float, v)) for v in V], [], F); return obj(node, mat, me, col)
CZ_ = (.012, .012, .013)
# ================= auta =================
AUTA = dict(      # obrys z boku (y, z), linia okien, koła, okna boczne, seria drzwi
    hatch=dict(o=[(-1.90, .24), (-2.0, .40), (-2.02, .62), (-1.96, .84), (-1.86, .98), (-1.60, 1.36), (-1.34, 1.455), (-.7, 1.49), (-.1, 1.465), (.30, 1.36), (1.02, .955), (1.45, .87), (1.80, .77), (1.98, .64), (2.04, .48), (2.02, .32), (1.90, .22)], pas=.93, k=(-1.24, 1.30), dw=(.86, -.16, -1.02), tyl=(-1.86, -1.36), szyba=(.28, 1.0)),
    kombi=dict(o=[(-2.16, .25), (-2.27, .42), (-2.29, .64), (-2.24, .90), (-2.16, 1.02), (-1.98, 1.36), (-1.78, 1.455), (-.9, 1.50), (-.1, 1.475), (.32, 1.365), (1.06, .96), (1.5, .88), (1.92, .78), (2.12, .65), (2.19, .48), (2.16, .32), (2.02, .22)], pas=.93, k=(-1.32, 1.40), dw=(.90, -.14, -1.04), tyl=(-2.2, -1.76), szyba=(.30, 1.04)),
    suv=dict(o=[(-2.02, .34), (-2.12, .5), (-2.14, .75), (-2.09, 1.02), (-2.0, 1.14), (-1.80, 1.54), (-1.55, 1.63), (-.8, 1.67), (-.1, 1.645), (.32, 1.53), (.98, 1.10), (1.45, 1.04), (1.86, .95), (2.05, .80), (2.11, .60), (2.08, .42), (1.94, .30)], pas=1.07, k=(-1.28, 1.34), dw=(.84, -.16, -1.02), tyl=(-2.05, -1.55), szyba=(.30, .95)))
def gladka(p, n=3):
    p = np.array(p, float)
    for _ in range(n): q_ = np.roll(p, -1, 0); p = np.stack([p * .75 + q_ * .25, p * .25 + q_ * .75], 1).reshape(-1, 2)
    return p
def sdf2(p, Y, Z):
    X = np.stack([Y, Z], -1); d = np.full(Y.shape, 9.); wn = np.zeros(Y.shape, bool)
    for a, b in zip(p, np.roll(p, -1, 0)):
        e = b - a; w = X - a; t = np.clip((w @ e) / max(e @ e, 1e-12), 0, 1); d = np.minimum(d, np.linalg.norm(w - t[..., None] * e, axis=-1)); c = ((a[1] > Z) != (b[1] > Z)) & (Y < (b[0] - a[0]) * (Z - a[1]) / (b[1] - a[1] + 1e-12) + a[0]); wn ^= c
    return np.where(wn, -d, d)
def polszer(A_, y, z):
    pas, top = A_['pas'], max(k[1] for k in A_['o']); y1, y0 = max(k[0] for k in A_['o']), min(k[0] for k in A_['o']); w = .885 - .05 * np.clip((.5 - z) / .3, 0, 1) ** 2 - .012 * np.exp(-((z - pas + .17) / .03) ** 2)
    w = np.where(z > pas, .845 - .255 * np.clip((z - pas) / (top - pas), 0, 1.2) ** 1.25, np.minimum(w, .845 + .6 * (pas - z) ** .8)); w = w * (1 - .16 * np.clip((y - y1 + .75) / .75, 0, 1) ** 2.4) * (1 - .12 * np.clip((y0 + .8 - y) / .8, 0, 1) ** 2.6)
    for k in A_['k']: w = w + .02 * np.exp(-((np.hypot(y - k, z - .32) - .385) / .05) ** 2) * (z < pas - .1)
    return w
ATW, ATS, ATT = 1024, 400, 440; ATLAS = []
def auto_model(node, A_):
    od = len(WSZ); h = .021; y1, y0, top = max(k[0] for k in A_['o']) + .06, min(k[0] for k in A_['o']) - .06, max(k[1] for k in A_['o']); lo = (-.99, y0, .10); G = grid(lo, (.99, y1, top + .08), h); x, y, z = G[..., 0], G[..., 1], G[..., 2]; p = gladka(A_['o'])
    S = sdf2(p, y[0] , z[0]); from scipy.ndimage import map_coordinates; kor = .055 * (np.abs(x) / .85) ** 2.4; ZZ = np.broadcast_to(np.arange(G.shape[2]) * h, z.shape) + np.where(z > .55, kor, 0) ; YY = np.broadcast_to(np.arange(G.shape[1])[None, :, None], z.shape); fr = .07 * np.clip((np.abs(x) - .2) / .65, 0, 1) ** 2 * np.sign(y) / h * (np.abs(y) > 1.2)
    S = map_coordinates(S, [np.clip(YY + fr, 0, G.shape[1] - 1), np.clip(ZZ / h, 0, G.shape[2] - 1)], order=1, mode='nearest'); f = -smin(-S, -(np.abs(x) - polszer(A_, y, z)), .075)
    for k in A_['k']: f = np.maximum(f, -np.maximum(np.hypot(y - k, z - .32) - .372, .60 - np.abs(x)))
    def kol(v):
        c = np.ones((len(v), 3)); g_ = np.zeros(len(v), bool)
        for k in A_['k']: g_ |= (np.hypot(v[:, 1] - k, v[:, 2] - .32) < .402) & (np.abs(v[:, 0]) < .825)
        c[g_ | (v[:, 2] < .20)] = .012; return c
    mesh_sdf(node, 'paint', f.astype(np.float32), lo, h, kol, .075)
    for k in A_['k']:
        for s in (-1, 1):
            c = (s * .752, k, .32); torus(node, 'rubber', (.018, .018, .02), c, .245, .076, M=30, m=8); cyl(node, 'rubber', (.02, .02, .022), (s * .68, k, .32), (s * .752, k, .32), .20, 0, 20); torus(node, 'chrome', (.42, .43, .45), (s * .809, k, .32), .188, .012, M=28, m=6); cyl(node, 'chrome', (.42, .43, .45), (s * .75, k, .32), (s * .812, k, .32), .05, .008, 14)
            for j in range(5): a = j * 2 * math.pi / 5 + .3; cube(node, 'chrome', (.40, .41, .43), (s * .792, k + .115 * math.cos(a), .32 + .115 * math.sin(a)), (.022, .165, .042), .006, (a, 0, 0))
    for s in (-1, 1): m_ = grid((s * .97 - .16, A_['szyba'][1] - .33, A_['pas'] - .04), (s * .97 + .16, A_['szyba'][1] - .05, A_['pas'] + .2), .014); mesh_sdf(node, 'leather', cone(m_, (s * .925, A_['szyba'][1] - .20, A_['pas'] + .075), (s * 1.0, A_['szyba'][1] - .205, A_['pas'] + .08), .062, .056, (1, .72, 1)), (s * .97 - .16, A_['szyba'][1] - .33, A_['pas'] - .04), .014, (.02, .02, .022), .35)
    for yy, z_ in ((y1 - .066, .40), (y0 + .062, .62 if node != 'suv' else .82)): cube(node, 'lakb', (.75, .75, .72), (0, yy, z_), (.52, .012, .11), .003); [cube(node, 'lakb', (.02, .02, .02), (-.20 + j * .058 + (.03 if j > 1 else 0), yy + (.007 if yy > 0 else -.007), z_), (.030, .004, .062), 0) for j in range(7)]
    for s, t in ((-.28, -.1), (.28, .3)): path(node, 'rubber', CZ_, [(s, A_['szyba'][1] + .015, np.interp(A_['szyba'][1], *np.array(A_['o'][9:13]).T) + .02), (s + .22, A_['szyba'][1] - .05, np.interp(A_['szyba'][1] - .05, *np.array(A_['o'][9:13]).T) + .012), (s + .5, A_['szyba'][1] - .10, np.interp(A_['szyba'][1] - .10, *np.array(A_['o'][9:13]).T) - .002)], .008)
    ym_, zt_ = A_['tyl'][1], top
    path(node, 'rubber', CZ_, [(0, ym_ + .06, zt_ - .01), (0, ym_ - .16, zt_ + .20)], .006); cyl(node, 'chrome', (.35, .35, .36), (-.48, y0 + .10, .25), (-.48, y0 + .03, .245), .033, .0, 12); cube(node, 'chrome', (.5, .5, .52), (0, y1 - .068, A_['pas'] - .235 if node != 'suv' else A_['pas'] - .22), (.085, .012, .055), .004)
    for s in (-1, 1):
        for yy in (A_['dw'][1] + .16, A_['dw'][2] + .16): cube(node, 'paint', (1, 1, 1), (s * (float(polszer(A_, np.array(yy), np.array(A_['pas'] - .09))) + .012), yy, A_['pas'] - .09), (.022, .17, .024), .008)
    # --- maski: bok, góra, przód, tył ---
    im = Image.new('RGB', (ATW * 2, (ATS * 2 + ATT) * 2)); ch = list(im.split()); D = [ImageDraw.Draw(c) for c in ch]; M = ATW * 2 / 4.8; pas = A_['pas']
    B_ = lambda q_: [((a + 2.4) * M, ATS * 2 - b * M) for a, b in q_]; T_ = lambda q_: [((a + 2.4) * M, ATS * 2 + ATT + b * M) for b, a in q_]; P_ = lambda q_, r=0: [((a + 1.15) * M + r * ATW, (ATS * 2 + ATT) * 2 - b * M) for a, b in q_]
    prof = sorted(((a, b) for a, b in p if b > .5), key=lambda k: k[0]); py, pz = np.array(prof).T; dach_ = lambda a: float(np.interp(a, py, pz)); o = A_['o']; t0, t1 = A_['tyl']; s0, s1 = A_['szyba']; pts = lambda a, b, n=14: [float(v) for v in np.linspace(a, b, n)]; g0 = pas + .035
    gora = lambda a: min(dach_(a) - .085, top - .10); gr_ = [a for a in pts(t0 + .16, s1 - .06, 60) if gora(a) > g0 + .01]; ob = [(gr_[0] - .03, g0)] + [(a, gora(a)) for a in gr_] + [(gr_[-1] + .05, g0)]; D[1].polygon(B_([(a, b) for a, b in ob]), fill=255); D[0].polygon(B_(ob), fill=255); D[1].line(B_(ob + ob[:1]), fill=255, width=9)
    for yy, sz in ((A_['dw'][1], .075), (A_['dw'][2] - .02, .05)): D[0].polygon(B_([(yy - sz / 2, g0 - .02), (yy + sz / 2, g0 - .02), (yy + sz / 2 - .02, top), (yy - sz / 2 - .02, top)]), fill=0)
    d1, d2, d3 = A_['dw']; dol = .31 if node != 'suv' else .40; sz = 90
    for a, b in ((d1, d2), (d2, d3)): D[1].line(B_([(b, pas + .02), (b, dol + .03), (b + .03, dol), (a - .02, dol), (a, dol + .04), (a + (.05 if a == d1 else 0), pas - .02)]), fill=sz, width=5, joint='curve'); D[1].rounded_rectangle([*B_([(b + .07, pas - .075)])[0], *B_([(b + .25, pas - .108)])[0]], 6, fill=150)
    D[1].line(B_([(d3 + .0, pas + .02), (t0 + .22, pas + .01)]), fill=60, width=4); D[1].line(B_([(y0 + .08, .56 if node != 'suv' else .7), (A_['k'][0] - .39, .5)]), fill=sz, width=5); D[1].line(B_([(y1 - .12, .56), (A_['k'][1] + .39, .5)]), fill=sz, width=5); D[1].line(B_([(s1 + .02, pas - .015), (y1 - .3, dach_(y1 - .3) - .05)]), fill=sz, width=5)
    D[1].polygon(B_([(A_['k'][0] + .37, .10), (A_['k'][1] - .37, .10), (A_['k'][1] - .37, .285 if node != 'suv' else .42), (A_['k'][0] + .37, .285 if node != 'suv' else .42)]), fill=235); cx, cy = B_([(A_['k'][0] + .02, .80 if node != 'suv' else .94)])[0]; D[1].ellipse([cx - 30, cy - 30, cx + 30, cy + 30], outline=sz, width=4)
    if node == 'suv': [D[1].arc([*B_([(k - .43, .75)])[0], *B_([(k + .43, -.11)])[0]], 180, 360, fill=235, width=26) for k in A_['k']]
    zl = dach_(y1 - .2) - .10; D[2].polygon(B_([(y1 - .10, zl - .13), (y1 - .15, zl), (y1 - .42, zl + .035), (y1 - .30, zl - .09)]), fill=255); tz = pas - .03; D[2].polygon(B_([(y0 + .0, tz - .24), (y0 + .24, tz - .20), (y0 + .30, tz), (y0, tz)]), fill=255)
    # góra: szyba przednia, relingi, linia maski
    sw_ = lambda a: float(polszer(A_, np.array(a), np.array(dach_(a)))) - .055; ob = [(-sw_(a), a) for a in pts(s0 + .03, s1 - .02)] + [(sw_(a), a) for a in pts(s1 - .02, s0 + .03)]; D[1].polygon(T_(ob), fill=255); D[0].polygon(T_(ob), fill=255); D[1].line(T_(ob + ob[:1]), fill=255, width=12); D[1].line(T_([(-.72, y1 - .16), (-.80, s1 + .1)]), fill=sz, width=5); D[1].line(T_([(.72, y1 - .16), (.80, s1 + .1)]), fill=sz, width=5); D[1].line(T_([(-.80, s1 + .06), (.80, s1 + .06)]), fill=160, width=14)
    for s in (-1, 1): D[1].line(T_([(s * .50, t1 + .05), (s * .50, s0 - .05)]), fill=130 if node == 'hatch' else 255, width=6 if node == 'hatch' else 16)
    # przód
    for s in (-1, 1): D[2].polygon(P_([(s * .40, zl - .10), (s * .46, zl - .015), (s * .86, zl + .03), (s * .90, zl - .13), (s * .60, zl - .145)]), fill=255); D[2].ellipse([*P_([(s * .64 - .055, .40)])[0], *P_([(s * .64 + .055, .29)])[0]], fill=120)
    D[1].rounded_rectangle([*P_([(-.38, zl - .02)])[0], *P_([(.38, zl - .125)])[0]], 14, fill=240); D[1].rounded_rectangle([*P_([(-.52, .33)])[0], *P_([(.52, .20)])[0]], 14, fill=240); D[1].line(P_([(-.8, zl + .06), (.8, zl + .06)]), fill=sz, width=5); D[1].rectangle([*P_([(-1, .245)])[0], *P_([(1, .1)])[0]], fill=235)
    # tył
    zd, zg = pas + .05, dach_(t1) - .075; wz = lambda b: .845 - .255 * max(0, (b - pas) / (top - pas)) ** 1.25 - .09; ob = [(-wz(zd), zd), (-wz(zg), zg), (wz(zg), zg), (wz(zd), zd)]; D[1].polygon(P_(ob, 1), fill=255); D[0].polygon(P_(ob, 1), fill=255); D[1].line(P_(ob + ob[:1], 1), fill=255, width=12, joint='curve'); D[1].line(P_([(-.70, zd - .04), (-.66, .50), (.66, .50), (.70, zd - .04)], 1), fill=sz, width=5, joint='curve'); D[1].rectangle([*P_([(-1, .33)], 1)[0], *P_([(1, .1)], 1)[0]], fill=235)
    for s in (-1, 1): D[2].polygon(P_([(s * .52, tz - .19), (s * .52, tz - .01), (s * .95, tz), (s * .95, tz - .24)], 1), fill=255)
    ATLAS.append(Image.merge('RGB', ch).resize((ATW, ATS * 2 + ATT), Image.LANCZOS)); PIV[node] = (OX[node], 0, 0); przesun(od, OX[node])
for n_, A_ in AUTA.items(): auto_model(n_, A_)
at = Image.new('RGB', (ATW * 3, ATS * 2 + ATT)); [at.paste(a, (k * ATW, 0)) for k, a in enumerate(ATLAS)]; at.save(A / 'auta.webp', quality=88, method=6); print('maski aut', at.size, (A / 'auta.webp').stat().st_size // 1024, 'KB', flush=True)
# ================= łódki =================
def kadlub(node, L, B, H, dziob=.62, pokl=.18, podl=.22, cz=CZ_):
    """burty z przekrojów: stępka, obło, burta, falszburta; za dziobówką otwarty kokpit"""
    t = np.r_[np.linspace(0, dziob, 9), dziob + .001, np.linspace(dziob + .05, 1, 11)]; bw = B * np.where(t < .3, .93 + .07 * t / .3, (1 - np.clip((t - .3) / .7, 0, 1) ** 2.7) ** .75); bw = np.maximum(bw, .03); zk = -.24 + .62 * np.clip((t - .62) / .38, 0, 1) ** 2.2; zo = .02 + .34 * t ** 3; zs = H + .20 * t ** 2; y = -L / 2 + L * t + .22 * np.clip((t - .85) / .15, 0, 1)
    R_ = []
    for s in (1, -1): R_ += [[(0, y[i] - .12 * t[i], zk[i]), (s * bw[i] * .5, y[i] - .08 * t[i], (zk[i] + zo[i]) / 2), (s * bw[i] * .86, y[i] - .05 * t[i], zo[i]), (s * bw[i] * .96, y[i], (zo[i] + zs[i]) / 2), (s * bw[i], y[i], zs[i])] for i in range(len(t))],
    for s, r in zip((1, -1), R_): V = [p for k in r for p in k]; F = [(i * 5 + j, i * 5 + j + 1, i * 5 + j + 6, i * 5 + j + 5)[::s] for i in range(len(t) - 1) for j in range(4)]; siatka(node, 'paint', V, F, [(1, 1, 1) if (j % 5) > 1 else (.25, .25, .25) for j in range(len(V))]); path(node, 'rubber', (.55, .56, .58) if s else CZ_, [(s * (bw[i] + .012), y[i], zs[i] - .05) for i in range(0, len(t), 2)], .022, 3)
    tr_ = [R_[0][0][k] for k in range(5)] + [R_[1][0][k] for k in range(4, 0, -1)]; siatka(node, 'lakb', tr_, [tuple(range(9))], (.62, .62, .60))
    n = 9; V, F = [], []      # kokpit
    for i in range(n): b = bw[i]; V += [(b, y[i], zs[i]), (b - .13, y[i], zs[i] + .015), (b - .17, y[i], podl), (0, y[i], podl), (-b + .17, y[i], podl), (-b + .13, y[i], zs[i] + .015), (-b, y[i], zs[i])]
    F = [(i * 7 + j, i * 7 + 7 + j, i * 7 + 8 + j, i * 7 + j + 1) for i in range(n - 1) for j in range(6)]; siatka(node, 'lakb', V, [f[::-1] for f in F], [((.62, .62, .60), (.62, .62, .60), (.42, .42, .41), (.34, .33, .31), (.42, .42, .41), (.62, .62, .60), (.62, .62, .60))[k % 7] for k in range(len(V))])
    V, F = [], []
    for i in range(n, len(t)): b = bw[i]; g_ = pokl * min(1, 2.2 * (1 - t[i]) + .1); V += [(b, y[i], zs[i]), (b * .8, y[i], zs[i] + g_ * .55), (0, y[i], zs[i] + g_), (-b * .8, y[i], zs[i] + g_ * .55), (-b, y[i], zs[i])]
    m = len(t) - n; F = [(i * 5 + j, i * 5 + 5 + j, i * 5 + 6 + j, i * 5 + j + 1) for i in range(m - 1) for j in range(4)]; siatka(node, 'lakb', V, [f[::-1] for f in F], (.64, .64, .62)); b = bw[n]; siatka(node, 'lakb', [(b, y[n], zs[n]), (-b, y[n], zs[n]), (-b + .17, y[n], podl), (b - .17, y[n], podl)], [(0, 1, 2, 3)], (.5, .5, .49)); siatka(node, 'lakb', [(b - .17, y[0] + .02, podl), (-b + .17, y[0] + .02, podl), (-b + .13, y[0] + .02, H - .06), (b - .13, y[0] + .02, H - .06)], [(0, 1, 2, 3)], (.5, .5, .49))
    for s in (-1, 1): cyl(node, 'chrome', (.6, .6, .62), (s * (bw[3] - .06), y[3], zs[3]), (s * (bw[3] - .06), y[3], zs[3] + .06), .018, 0, 8); [bm(node, 'lakb', (.62, .62, .60), lambda k=k: O.primitive_uv_sphere_add(segments=10, ring_count=8, radius=.085, location=(s * (bw[k] + .09), y[k], zs[k] - .30), scale=(1, 1, 2.3))) for k in (2, 6)]; path(node, 'chrome', (.6, .6, .62), [(s * bw[-8] * .9, y[-8], zs[-8] + .05), (s * bw[-6] * .95, y[-6], zs[-6] + .28), (s * bw[-3] * .9, y[-3], zs[-3] + .30), (0, y[-1] - .12, zs[-1] + .30)], .014, 4)
    return t, bw, zs, y
def silnik(node, y, z): cube(node, 'leather', (.02, .021, .024), (0, y - .20, z + .20), (.30, .42, .36), .07); cube(node, 'leather', (.03, .03, .033), (0, y - .20, z - .25), (.12, .22, .62), .03); cube(node, 'lakb', (.5, .5, .5), (0, y - .20, z + .23), (.31, .30, .04), .01)
def motorowka(node, plandeka):
    od = len(WSZ); t, bw, zs, y = kadlub(node, 5.4, 1.0, .66); silnik(node, y[0], .60)
    if plandeka:      # granatowa plandeka naciągnięta na kokpit
        V, F = [], []
        for i in range(0, 13): b = bw[i] + .03; g_ = .52 * math.sin(math.pi * min(1, max(0, (i + 1.5) / 14))) ** .7; V += [(s * b * math.sin(a), y[i], zs[i] - .10 + (g_ + .10) * max(0, math.cos(a)) ** .8 + (0 if abs(a) < 1.5 else -.05)) for s, a in ((1, k) for k in np.linspace(-math.pi / 2, math.pi / 2, 9))]
        F = [(i * 9 + j, i * 9 + j + 1, i * 9 + j + 10, i * 9 + j + 9)[::-1] for i in range(12) for j in range(8)]; siatka(node, 'cloth', V, F, (1, 1, 1))
    else:
        yk = y[8]; zb = zs[8] + .12; g_ = [(-.86, yk - .55, zb - .08), (-.72, yk + .05, zb - .02), (0, yk + .26, zb + .03), (.72, yk + .05, zb - .02), (.86, yk - .55, zb - .08)]; h_ = [(a * .88, b - .22, c + .34) for a, b, c in g_]; siatka(node, 'szklo', g_ + h_, [(k, k + 1, k + 6, k + 5) for k in range(4)], (.02, .025, .03)); path(node, 'chrome', (.55, .55, .57), h_, .012); [path(node, 'chrome', (.55, .55, .57), [a, b], .01) for a, b in zip(g_, h_)]
        for s in (-1, 1): cube(node, 'leather', (.45, .43, .38), (s * .42, yk - .95, .42), (.46, .46, .20), .05); cube(node, 'leather', (.45, .43, .38), (s * .42, yk - 1.18, .70), (.46, .12, .48), .05)
        cube(node, 'leather', (.45, .43, .38), (0, y[0] + .42, .44), (1.5, .48, .24), .05); torus(node, 'leather', CZ_, (.42, yk - .52, .84), .15, .014, 'Z', 20, 6); cube(node, 'lakb', (.45, .45, .44), (.42, yk - .30, .62), (.60, .34, .50), .05)
    PIV[node] = (OX[node], 0, 0); przesun(od, OX[node])
motorowka('lodka', False); motorowka('lodkap', True)
od = len(WSZ); t, bw, zs, y = kadlub('zagl', 6.6, 1.12, .72, .45, .30, .30); siatka('zagl', 'lakb', [(-.62, y[8] + .1, .9), (.62, y[8] + .1, .9), (.40, y[14], .98), (-.40, y[14], .98), (-.55, y[8] + .15, 1.24), (.55, y[8] + .15, 1.24), (.30, y[14] - .35, 1.16), (-.30, y[14] - .35, 1.16)], [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], (.64, .64, .62))
for s in (-1, 1): cube('zagl', 'szklo', (.02, .025, .03), (s * .555, y[10] - .1, 1.09), (.02, .85, .13), .004, (0, 0, s * .10))
ym = y[11]; cyl('zagl', 'chrome', (.55, .56, .58), (0, ym, 1.1), (0, ym, 8.6), .05, 0, 10, .035); cyl('zagl', 'chrome', (.55, .56, .58), (0, ym, 1.75), (0, y[0] + .7, 1.85), .035, 0, 8); path('zagl', 'cloth', (1, 1, 1), [(0, ym - .05, 1.98), (0, ym - .9, 1.99), (0, ym - 2.2, 1.95), (0, y[0] + .75, 1.92)], .115)
for a, b in (((0, ym, 8.5), (0, y[-1] - .1, zs[-1] + .06)), ((0, ym, 8.5), (0, y[0] + .1, .8)), ((0, ym, 8.4), (bw[9], ym - .15, .8)), ((0, ym, 8.4), (-bw[9], ym - .15, .8))): path('zagl', 'chrome', (.4, .4, .42), [a, b], .007)
cube('zagl', 'lakb', (.62, .62, .6), (0, y[0] - .06, .30), (.05, .34, .95), .015); PIV['zagl'] = (OX['zagl'], 0, 0); przesun(od, OX['zagl'])
# ================= przechodnie =================
SKORA = (.52, .29, .20)
def czlowiek(n, plaszcz, spodnie, buty, parasol, wl, wys=1.0, dlugi=.55, kaptur=False, biodra=1.0):
    od = len(WSZ); h = .013; HB = .93; KB = .50; bx = .095
    lo = (-.42, -.34, dlugi - .06); G = grid(lo, (.42, .52, 1.62), h); f = cone(G, (0, .0, 1.02), (0, .01, 1.30), .165 * biodra, .185, (1.12, .74, 1)); f = smin(smin(f, cone(G, (0, .01, 1.30), (0, 0, 1.43), .185, .10, (1.05, .72, 1)), .06), cone(G, (-.145, -.005, 1.385), (.145, -.005, 1.385), .068, .068), .07); f = smin(f, cone(G, (0, 0, dlugi), (0, 0, 1.02), .215 if dlugi < .75 else .19, .165 * biodra, (1.06, .86, 1)), .05); f = np.maximum(f, dlugi - G[..., 2])
    def reka(s, lok, dl): return smin(cone(G, (s * .182, -.005, 1.375), lok, .066, .055), cone(G, lok, dl, .058, .043), .02)
    if parasol: DP = (.17, .235, 1.20); f = smin(f, reka(1, (.265, -.02, 1.14), DP), .03)
    else: DP = (.23, .10, .94); f = smin(f, reka(1, (.285, -.06, 1.14), DP), .03)
    DL = (-.24, .07, .90) if not kaptur else (-.23, .10, .94); f = smin(f, reka(-1, (-.29, -.05, 1.15), DL), .03)
    kol = smin(cone(G, (0, -.01, 1.46), (0, -.01, 1.50), .085, .078), np.full(f.shape, 9.), .01); f = smin(f, kol, .03)
    def cp(v): c = np.ones((len(v), 3)); pas_ = np.abs(v[:, 2] - 1.05) < .018; c[pas_ & (dlugi < .75) & (np.hypot(v[:, 0], v[:, 1]) < .25)] = .55; return c
    mesh_sdf(n, 'cloth', f.astype(np.float32), lo, h, cp, .22)
    for D_, s in ((DP, 1), (DL, -1)):
        if parasol or not kaptur: g_ = grid(tuple(np.array(D_) - .09), tuple(np.array(D_) + .10), .01); mesh_sdf(n, 'leather', cone(g_, D_, np.array(D_) + ((-.01, .035, .015) if s > 0 else (.005, .02, -.06)), .034, .032, (.8, 1, 1)), tuple(np.array(D_) - .09), .01, SKORA if parasol else CZ_, .4)
    # głowa: czaszka, żuchwa, łuki brwiowe, oczodoły, nos, usta, uszy, włosy albo kaptur
    hg = .0056; kob = n == 'pani'; lo = (-.17, -.19, 1.44); G = grid(lo, (.17, .19, 1.86), hg); f = cone(G, (0, -.012, 1.685), (0, .002, 1.680), .092, .088, (.86, 1.02, 1.08)); f = smin(f, cone(G, (0, .022, 1.625), (0, .042, 1.582), .058, .034 if kob else .040, (1, 1, 1)), .035); f = smin(f, cone(G, (0, -.01, 1.48), (0, -.01, 1.60), .050 if kob else .056, .052), .025)
    f = smin(f, cone(G, (0, .078, 1.562), (0, .078, 1.566), .013, .013, (1.3, 1, 1)), .02); f = smin(f, cone(G, (0, .086, 1.672), (0, .108, 1.634), .0075, .0115, (.9, 1, 1)), .010)
    for s in (-1, 1):
        f = smin(f, cone(G, (s * .083, -.005, 1.660), (s * .086, -.012, 1.632), .015, .010, (.5, 1, 1)), .008); f = smin(f, cone(G, (s * .010, .098, 1.629), (s * .010, .094, 1.629), .0078, .007), .005); f = smin(f, cone(G, (s * .052, .058, 1.632), (s * .040, .068, 1.622), .017, .014), .022)
        f = smin(f, cone(G, (s * .014, .084, 1.685), (s * .046, .070, 1.686), .0085 if not kob else .006, .007), .010); f = -smin(-f, cone(G, (s * .024, .100, 1.662), (s * .042, .094, 1.661), .0125, .0125, (1, 1, .85)), .008)
    f = smin(f, cone(G, (-.017, .083, 1.6005), (.017, .083, 1.6005), .0062, .0062), .004); f = smin(f, cone(G, (-.014, .083, 1.592), (.014, .083, 1.592), .0072, .0072), .004); f = -smin(-f, cone(G, (-.024, .093, 1.5963), (.024, .093, 1.5963), .0022, .0022), .002)
    def cg(v):
        c = np.tile(SKORA, (len(v), 1)).astype(float); fr = v[:, 1] > .05; ax = np.abs(v[:, 0]); mx = lambda c, k, a: c * (1 - a[:, None]) + np.array(k) * a[:, None]; st = lambda d, w: np.clip(.5 - d / w, 0, 1)
        c = mx(c, (.60, .27, .20), .45 * st(np.hypot(ax - .050, v[:, 2] - 1.622) - .020, .03) * fr); c = mx(c, (.56, .25, .19), .5 * st(np.hypot(v[:, 0], (v[:, 2] - 1.632) * 1.1) - .013, .012) * fr); c = mx(c, (.34, .19, .14), .55 * st(np.hypot((ax - .033) * .8, (v[:, 2] - 1.660) * 1.4) - .017, .010) * fr)
        bz = v[:, 2] - (1.687 + .10 * (ax - .02) - 2.2 * (ax - .034) ** 2); c = mx(c, wl, .9 * st(np.abs(bz) - (.0030 if kob else .0045), .003) * (np.abs(ax - .034) < .021) * fr); c = mx(c, (.50, .13, .13) if kob else (.42, .19, .16), .85 * st(np.hypot(v[:, 0] * .42, v[:, 2] - 1.5965) - .0095, .004) * fr); c = mx(c, (.10, .04, .04), .8 * st(np.abs(v[:, 2] - 1.5963) - .0010, .002) * (ax < .022) * fr)
        if not kob: c = mx(c, np.array(SKORA) * .72, .55 * st(np.hypot(ax * .8, (v[:, 2] - 1.585) * .9) - .045, .03) * fr * (np.hypot(v[:, 0] * .5, v[:, 2] - 1.5965) > .010))
        return c
    mesh_sdf(n, 'leather', f.astype(np.float32), lo, hg, cg, .55)
    for s in (-1, 1): [bm(n, 'lakb', k_, lambda p_=p_, r_=r_, q_=q_: O.primitive_uv_sphere_add(segments=12, ring_count=8, radius=r_, location=p_, scale=q_)) for k_, p_, r_, q_ in (((.62, .58, .54), (s * .0325, .0735, 1.6612), .0128, (1, 1, .82)), ((.07, .045, .03), (s * .0320, .0815, 1.6612), .0062, (1, .85, 1)))]; cube(n, 'leather', tuple(np.array(SKORA) * .8), (s * .0325, .0800, 1.6695), (.026, .011, .0055), .002, (.25, 0, -s * .12))
    if kaptur: g_ = np.maximum(cone(G, (0, -.02, 1.52), (0, -.015, 1.70), .125, .118, (.95, 1.05, 1.05)), -cone(G, (0, .10, 1.60), (0, .11, 1.68), .082, .085, (.85, 1, 1))); mesh_sdf(n, 'cloth', np.maximum(g_, 1.47 - G[..., 2]).astype(np.float32), lo, hg, (.9, .9, .9), .35)
    else:
        g_ = cone(G, (0, -.018, 1.70), (0, -.012, 1.695), .099, .098, (.90, 1.02, 1.06)); dl_ = 1.50 if n == 'pani' else 1.64
        if n == 'pani': g_ = smin(g_, cone(G, (0, -.06, 1.66), (0, -.075, 1.53), .088, .06, (1.05, .7, 1)), .03)
        ciec = np.where(G[..., 1] > .035, 1.722 - G[..., 2], dl_ - G[..., 2]); g_ = g_ + .0035 * np.sin(np.arctan2(G[..., 0], G[..., 1] + .02) * 34 + G[..., 2] * 60) * np.clip((.06 - G[..., 1]) / .1, .3, 1); mesh_sdf(n, 'tkan', np.maximum(g_, ciec).astype(np.float32), lo, hg, wl, .35)
    for s, L_ in ((-1, 'L'), (1, 'P')):
        lo = (s * bx - .13, -.15, KB - .10); G = grid(lo, (s * bx + .13, .15, HB + .08), .012); mesh_sdf(f'{n}_u{L_}', 'tkan', cone(G, (s * bx, 0, HB - .02), (s * bx, .005, KB), .088, .060).astype(np.float32), lo, .012, spodnie, .3); PIV[f'{n}_u{L_}'] = (OX[n] + s * bx, 0, HB)
        lo = (s * bx - .11, -.16, -.02); G = grid(lo, (s * bx + .11, .25, KB + .10), .011); f = smin(cone(G, (s * bx, .005, KB), (s * bx, -.02, .12), .061, .046), cone(G, (s * bx, -.015, .055), (s * bx, .13, .04), .05, .038, (.85, 1, 1)), .02); f = np.maximum(f, .004 - G[..., 2]); mesh_sdf(f'{n}_l{L_}', 'tkan', f.astype(np.float32), lo, .011, lambda v: np.where((v[:, 2] < (.11 if n != 'pani' else .30))[:, None], buty, spodnie), .3); PIV[f'{n}_l{L_}'] = (OX[n] + s * bx, .005, KB)
    if parasol:
        cx, cy, zt = .10, .16, 2.16; K, M_ = 8, 5; V, F = [(cx, cy, zt)], []
        for m in range(1, M_ + 1):
            for k in range(K * 2): r = .60 * m / M_; a = k * math.pi / K; w_ = 1 - (.05 * (m / M_) if k % 2 else 0); V.append((cx + r * w_ * math.cos(a), cy + r * w_ * math.sin(a), zt - .27 * (m / M_) ** 1.9 + (.012 * m / M_ if k % 2 else 0)))
        n2 = K * 2; F = [(0, 1 + k, 1 + (k + 1) % n2) for k in range(n2)] + [(1 + (m - 1) * n2 + k, 1 + m * n2 + k, 1 + m * n2 + (k + 1) % n2, 1 + (m - 1) * n2 + (k + 1) % n2) for m in range(1, M_) for k in range(n2)]; siatka(n, 'paint', V, F, (1, 1, 1))
        cyl(n, 'chrome', (.4, .4, .42), (DP[0] - .01, DP[1] + .03, DP[2] - .06), (cx, cy, zt + .05), .007, 0, 6); [path(n, 'chrome', (.3, .3, .32), [(cx, cy, zt - .22), (cx + .30 * math.cos(k * math.pi / 4), cy + .30 * math.sin(k * math.pi / 4), zt - .085)], .003) for k in range(8)]; cyl(n, 'leather', (.1, .05, .02), (DP[0] - .005, DP[1] + .04, DP[2] - .12), (DP[0] - .01, DP[1] + .03, DP[2] + .02), .014, 0, 8)
    PIV[n] = (OX[n], 0, 0); przesun(od, OX[n])
czlowiek('pan', 0, (.03, .032, .04), (.03, .018, .012), True, (.05, .03, .02), dlugi=.56); czlowiek('pani', 0, (.035, .035, .045), (.05, .02, .012), True, (.16, .08, .035), dlugi=.70, biodra=1.08); czlowiek('kaptur', 0, (.05, .06, .09), (.45, .45, .44), False, (.04, .03, .02), dlugi=.84, kaptur=True)
# ================= przedmioty do przewrócenia =================
def maly(n, fn, z0=0): od = len(WSZ); fn(n); PIV[n] = (OX[n], 0, z0); przesun(od, OX[n])
def pacholek(n):
    cube(n, 'rubber', (.02, .02, .022), (0, 0, .02), (.38, .38, .04), .01); r = lambda z: .135 - .115 * z / .70
    for a, b, c in ((.04, .26, (.85, .13, .015)), (.26, .40, (.78, .78, .76)), (.40, .52, (.85, .13, .015)), (.52, .62, (.78, .78, .76)), (.62, .71, (.85, .13, .015))): cyl(n, 'lakb', c, (0, 0, a), (0, 0, b), r(a), 0, 20, r(b))
def kosz(n): cyl(n, 'lakb', (.05, .10, .06), (0, 0, .0), (0, 0, .78), .20, .01, 18, .245); torus(n, 'lakb', (.04, .08, .05), (0, 0, .78), .245, .018, 'Z', 24, 6); cyl(n, 'rubber', (.01, .01, .01), (0, 0, .74), (0, 0, .772), .225, 0, 18)
def karton(n): cube(n, 'tkan', (.36, .22, .11), (0, 0, .17), (.46, .36, .34), .004); cube(n, 'lakb', (.42, .30, .17), (0, 0, .3415), (.055, .362, .003), 0); [cube(n, 'tkan', (.15, .09, .05), (s * .2315, 0, .2), (.003, .16, .08), 0) for s in (-1, 1)]
def skrzynka(n):
    c = (.04, .12, .38); cube(n, 'lakb', c, (0, 0, .012), (.40, .30, .024), .004)
    for s in (-1, 1):
        for z_ in (.06, .15, .24): cube(n, 'lakb', c, (s * .195, 0, z_), (.014, .30, .06), .003); cube(n, 'lakb', c, (0, s * .145, z_), (.40, .014, .06), .003)
        for t in (-1, 1): cube(n, 'lakb', c, (s * .19, t * .14, .135), (.03, .03, .27), .004)
def pilka(n):
    bm(n, 'lakb', (1, 1, 1), lambda: O.primitive_uv_sphere_add(segments=24, ring_count=14, radius=.19, location=(0, 0, .19))); me = WSZ[-1].data; v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); a = np.floor((np.arctan2(v[:, 1], v[:, 0]) + math.pi) / (2 * math.pi) * 5.999).astype(int) % 6; c = np.ones((len(v), 4), np.float32); c[:, :3] = np.array([(.75, .75, .73), (.70, .03, .03), (.75, .75, .73), (.03, .12, .5), (.75, .75, .73), (.75, .45, .02)])[a]; me.color_attributes['Col'].data.foreach_set('color', c.ravel())
def potykacz(n):
    """składana tablica przed sklepem: dwie płyty oparte o siebie"""
    for s in (-1, 1):
        cube(n, 'lakb', (.10, .06, .035), (0, s * .14, .44), (.56, .025, .90), .006, (s * .30, 0, 0)); cube(n, 'lakb', (.022, .026, .024), (0, s * .152, .46), (.48, .022, .74), .002, (s * .30, 0, 0))
        for k, (w, c) in enumerate(((.34, (.75, .55, .08)), (.40, (.7, .7, .68)), (.30, (.7, .7, .68)), (.36, (.7, .7, .68)), (.22, (.75, .10, .06)))): z = .72 - k * .12; cube(n, 'lakb', c, ((-1) ** k * .02, s * (.152 + .0125 - (z - .46) * .309), z), (w, .004, .035 if k else .055), 0, (s * .30, 0, 0))
    for x in (-.24, .24): cyl(n, 'chrome', (.4, .4, .42), (x, -.12, .5), (x, .12, .5), .006, 0, 6)
def krzeslo(n):
    M_ = (.03, .032, .035); dr = (.30, .16, .07)
    for s in (-1, 1): path(n, 'chrome', M_, [(s * .20, .20, 0), (s * .20, .19, .45), (s * .20, -.18, .46), (s * .20, -.25, .86)], .013); path(n, 'chrome', M_, [(s * .20, -.24, 0), (s * .20, -.19, .45)], .013)
    for k in range(6): cube(n, 'lakb', dr, (0, .17 - k * .068, .475), (.42, .056, .018), .004)
    for k in range(3): cube(n, 'lakb', dr, (0, -.215 - k * .012, .62 + k * .09), (.42, .016, .062), .004, (.13, 0, 0))
def stolik(n):
    cyl(n, 'chrome', (.03, .032, .035), (0, 0, 0), (0, 0, .025), .24, .006, 28); cyl(n, 'chrome', (.03, .032, .035), (0, 0, .02), (0, 0, .71), .032, 0, 16); cyl(n, 'lakb', (.28, .15, .07), (0, 0, .71), (0, 0, .74), .36, .006, 40); torus(n, 'chrome', (.4, .4, .42), (0, 0, .725), .362, .010, 'Z', 40, 6); cyl(n, 'lakb', (.55, .05, .03), (.12, .08, .74), (.12, .08, .80), .032, 0, 14); cube(n, 'lakb', (.6, .6, .58), (-.1, -.02, .743), (.14, .20, .004), 0, (0, 0, .4))
def donica(n):
    cube(n, 'lakb', (.10, .105, .11), (0, 0, .21), (.42, .42, .42), .012); cube(n, 'lakb', (.02, .015, .01), (0, 0, .418), (.36, .36, .01), 0); rr = np.random.default_rng(5)
    for _ in range(46): a, q_, z_ = rr.uniform(0, 6.28), rr.uniform(0, .17), rr.uniform(.44, .86); q_ *= 1.25 - abs(z_ - .62) * 1.6; c = (.035, .085, .025) if rr.random() < .75 else (.40, .05, .10); bm(n, 'tkan', tuple(v * rr.uniform(.6, 1.4) for v in c), lambda: O.primitive_ico_sphere_add(subdivisions=1, radius=float(rr.uniform(.035, .07)), location=(float(q_ * math.cos(a)), float(q_ * math.sin(a)), float(z_)), scale=(1, 1, .7)))
def kubel(n):
    """pojemnik na odpady na dwóch kółkach; korpus w kolorze egzemplarza"""
    V = [(-.24, -.24, .06), (.24, -.24, .06), (.24, .22, .06), (-.24, .22, .06), (-.29, -.30, .98), (.29, -.30, .98), (.29, .29, .98), (-.29, .29, .98)]; me = bpy.data.meshes.new('k'); me.from_pydata(V, [], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]); o = bpy.data.objects.new('k', me); sc.collection.objects.link(o); m = o.modifiers.new('b', 'BEVEL'); m.width = .035; m.segments = 3; me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); obj(n, 'paint', me, (1, 1, 1))
    cube(n, 'paint', (1, 1, 1), (0, .01, 1.005), (.60, .63, .045), .02, (.05, 0, 0)); cyl(n, 'lakb', (.02, .02, .02), (-.24, -.36, .98), (.24, -.36, .98), .016, 0, 10); [cube(n, 'lakb', (.02, .02, .02), (s * .22, -.32, .98), (.03, .10, .03), .004) for s in (-1, 1)]; [cyl(n, 'rubber', (.015, .015, .016), (s * .26, -.24, .10), (s * .31, -.24, .10), .10, .01, 22) for s in (-1, 1)]; cube(n, 'lakb', (.7, .7, .68), (0, .268, .62), (.20, .006, .14), .001, (-.075, 0, 0))
def zapora(n):
    for s in (-1, 1): cube(n, 'rubber', (.02, .02, .022), (s * .55, 0, .03), (.12, .50, .06), .01); cube(n, 'lakb', (.6, .6, .58), (s * .55, 0, .52), (.05, .04, .95), .006)
    for z_ in (.55, .88): [cube(n, 'lakb', (.75, .03, .02) if k % 2 else (.78, .78, .76), (-.6 + .1 + k * .2, .025, z_), (.2, .02, .16), 0) for k in range(7)]
    for s in (-1, 1): cyl(n, 'lakb', (.75, .40, .02), (s * .55, 0, 1.0), (s * .55, 0, 1.10), .055, .01, 18)
def paleta(n):
    dr = (.30, .19, .10); [cube(n, 'lakb', dr, (0, -.35 + k * .14, .135), (1.0, .10, .02), .003) for k in range(6)]; [cube(n, 'lakb', dr, (a, b, .07), (.10, .10, .10), .003) for a in (-.45, 0, .45) for b in (-.33, 0, .33)]; [cube(n, 'lakb', dr, (0, b, .012), (1.0, .10, .02), .003) for b in (-.33, 0, .33)]; [cube(n, 'tkan', (.36, .22, .11), (a, b, .27 + c), (.44, .34, .24), .004) for a, b, c in ((-.24, -.18, 0), (.24, -.18, 0), (-.24, .18, 0), (.23, .17, 0), (-.1, 0, .245), (.32, .02, .245))]
def gazety(n):
    cube(n, 'paint', (1, 1, 1), (0, 0, .55), (.48, .40, .80), .02); [cyl(n, 'chrome', (.3, .3, .32), (a * .19, b * .15, 0), (a * .19, b * .15, .2), .018, 0, 8) for a in (-1, 1) for b in (-1, 1)]; cube(n, 'lakb', (.02, .025, .03), (0, .20, .66), (.38, .012, .40), .004); cube(n, 'lakb', (.7, .7, .66), (0, .208, .64), (.30, .006, .30), 0); cube(n, 'lakb', (.55, .04, .03), (0, .212, .75), (.28, .004, .06), 0); [cube(n, 'lakb', (.12, .12, .12), (0, .212, .69 - k * .035), (.26 - .05 * (k % 3), .004, .012), 0) for k in range(5)]; cube(n, 'chrome', (.5, .5, .52), (0, .21, .885), (.30, .012, .03), .003)
for n_, f_, z_ in (('potykacz', potykacz, .44), ('krzeslo', krzeslo, .43), ('stolik', stolik, .37), ('donica', donica, .43), ('kubel', kubel, .51), ('zapora', zapora, .55), ('paleta', paleta, .32), ('gazety', gazety, .48)): maly(n_, f_, z_)
maly('pacholek', pacholek, .20); maly('kosz', kosz, .39); maly('karton', karton, .17); maly('skrzynka', skrzynka, .135); maly('pilka', pilka, .19)
# lżejsze wersje do oglądania z daleka: ten sam węzeł z tyldą, przesunięty na wypalanie cienia
for o in list(WSZ):
    if o['node'].split('_')[0] in ('pacholek', 'kosz', 'karton', 'skrzynka', 'pilka', 'potykacz', 'krzeslo', 'stolik', 'donica', 'kubel', 'zapora', 'paleta', 'gazety'): continue
    nv = len(o.data.vertices); r_ = min(1, max(.30 if o['mat'] in ('rubber', 'chrome') else .10, 26 / nv)) if o['mat'] != 'szklo' else 1; c = o.copy(); c.data = o.data.copy(); sc.collection.objects.link(c); d_ = c.modifiers.new('d', 'DECIMATE'); d_.ratio = r_; me = bpy.data.meshes.new_from_object(c.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(c)
    if not len(me.polygons): continue
    me.transform(Matrix.Translation((0, 60, 0))); k = bpy.data.objects.new(o.name + '~', me); k['node'] = o['node'] + '~'; k['mat'] = o['mat']; WSZ.append(k); PIV[o['node'] + '~'] = tuple(np.array(PIV[o['node']]) + (0, 60, 0))
# ================= cień w zagłębieniach i zapis =================
i0 = _z.index("PIV = dict(body", _b); i1 = _z.index('\n', i0); _e = _z[_b:i0] + _z[i1:]; _e = _e.replace('primitive_plane_add(size=8, location=(0, 0, -.005))', 'primitive_plane_add(size=600, location=(0, 0, -.005))').replace('rider-mesh.json', 'modele-mesh.json').replace('rider.json', 'modele.json').replace("mat not in ('fur', 'cloth')", "mat not in ('fur', 'cloth', 'tkan')").replace("f'rider{i}.png'", "f'model{i}.png'").replace("fur=(.75, 0, 0)", "lakb=(.3, 0, 1), tkan=(.9, 0, 0), szklo=(.05, 0, 1)").replace("for o in WSZ: sc.collection.objects.link(o)", "for o in WSZ: sc.collection.objects.link(o)\nbpy.context.view_layer.update()")
wid = [((x + 2.8, 3.6, 1.7), (x, 0, .7), 38) for x in (0, 12, 24)] + [((x - 3, -3.6, 1.7), (x, 0, .7), 38) for x in (0,)] + [((x + 3.5, 3.5, 2.4), (x, 0, .6), 34) for x in (36, 48)] + [((x + 1.6, 2.6, 1.6), (x, 0, 1.1), 42) for x in (72, 84, 96)] + [((108 + 24, 24, 9), (108 + 24, 0, .3), 18)] + [((x + 1.6, 2.2, 1.5), (x, 0, .5), 40) for x in range(168, 264, 12)]
j0 = _e.index('enumerate((((-1.6'); j1 = _e.index('): co.location = p', j0); _e = _e[:j0] + 'enumerate(wid)' + _e[j1 + 1:]; _e = _e.replace("(((-3, -3, 3), 200, (1, .5, .7)), ((3, -1, 3), 200, (.5, .8, 1)), ((0, 4, 3), 150, (1, .8, .6)))", "tuple(((x_ + a_, b_, 3.5), 260, c_) for x_ in range(0, 264, 12) for a_, b_, c_ in ((-3, -3, (1, .8, .7)), (3.5, 3, (.8, .9, 1))))").replace("(Vector((0, 0, .9)) - Vector(p))", "(Vector((round(p[0] / 12) * 12, 0, .9)) - Vector(p))")
exec(_e)
