"""Klocki do budowania miasta: czworokąty z obracanym układem, szyldy, okna, okapy, lampiony i elewacje.
Układ: Blender (Z w górę). Elewacje liczone są w układzie lokalnym: ściana w płaszczyźnie x = SW, wnętrze za nią, wzdłuż +y."""
import json, math, random, numpy as np, bpy
from mathutils import Vector
R = random.Random(11); RW, SW = 4.5, 7.5
MATS = ['asphalt', 'paving', 'plaster', 'brick', 'metal', 'grass', 'glow', 'glass', 'sign', 'tower', 'water', 'deck', 'roof', 'cobble', 'lisc']
TILE = dict(asphalt=4, paving=2, plaster=4, brick=2, metal=2, grass=3, deck=2, roof=2, cobble=3)
LIT = MATS[:6] + MATS[11:14]; SIGNS = []; DET = [True]      # DET: czy rysować ramy okien i drobiazgi
OBIEKTY, ZASLONY = [], []; R2 = random.Random(77)      # auta i łódki stawiane w grze jako osobne modele; w wypalaniu zastępują je proste bryły
def zaslona(fn):
    def w(*a, **k): o = len(Q); fn(*a, **k); ZASLONY.extend(Q[o:]); del Q[o:]
    return w
Q = []       # (mat, pts[4], n, uv[4], col, size, dens)
LIGHTS = []  # (pos, dir, sx, sy, rgb, power)
FR = [0, 0, 0, 1, 0]      # bieżący układ: przesunięcie i obrót
DYN = []      # ruchome części miasta: zakres czworokątów i dane do fizyki; most = kładka z trapami, plot i znak = do przewrócenia, lampa = gnie się i miga
BLOK = []     # początki brył: po nich płot rozpada się na słupek, poprzeczki i deski
GRU = [0]     # numer grupy: części jednego stojaka albo przęsła trzymają się nawzajem
def grupa(): GRU[0] += 1; return GRU[0]
TKANINY = []  # flagi rysowane w grze jako falująca tkanina
def tkanina(p, w, h, a, cols, typ=0, dl=None):
    """p: górny róg przy maszcie, w: długość, h: wysokość, a: kierunek od masztu, cols: kolory pasów, typ 0 = flaga, 1 = pionowa flaga plażowa, 2 = flaga na ukośnym drzewcu"""
    c, d = math.cos(a), math.sin(a); n = fn((c, d, 0)); q_ = fp(p); TKANINY.append(dict(p=[round(q_[0], 3), round(q_[2], 3), round(-q_[1], 3)], d=[round(n[0], 4), round(-n[1], 4)], w=w, h=h, c=[[round(min(1.6, k), 3) for k in e] for e in cols], t=typ))
class czesc:
    """with czesc('plot', a=początek, b=koniec, h=wysokość): czworokąty ze środka dostaną własne przekształcenie w grze.
    g = grupa, k = bit, który ta część daje, z = maska bitów, po których złamaniu spada"""
    def __init__(s, t, a=(0, 0, 0), b=None, h=1.0, sw=None, w=.1, g=0, k=0, z=0, m=0): s.v = t, a, b or a, h, sw, w; s.x = dict(g=g, k=k, z=z, m=m)
    def __enter__(s): s.o = len(Q)
    def __exit__(s, *_):
        t, a, b, h, sw, w = s.v
        if len(Q) <= s.o: return
        if t == 'plot' and podziel(s.o, fp(a), fp(b), h, w, s.x['m']): return
        DYN.append(dict(t=t, od=s.o, do=len(Q), a=fp(a), b=fp(b), h=h, w=w, **(dict(sw=fp(sw)) if sw else {}), **{k_: v_ for k_, v_ in s.x.items() if v_}))
def podziel(o, a, b, h, w, m):
    """przęsło płotu: osobno słupki, poprzeczki i kępki sztachet"""
    st = sorted({k for k in BLOK if k >= o and k < len(Q)} | {o}); a, b = np.array(a), np.array(b); d = b - a; d[2] = 0; L = float(np.linalg.norm(d))
    if len(st) < 2 or L < .3: return False
    d /= L; bl = []
    for i, e in zip(st, st[1:] + [len(Q)]): p = np.array([k for q_ in Q[i:e] for k in q_[1]]); t = (p - a) @ d; bl.append((i, e, float(t.min()), float(t.max()), float(p[:, 2].min()), float(p[:, 2].max()), p.mean(0)))
    dl = [k for k in bl if k[3] - k[2] > .55 * L]; kr = [k for k in bl if k[3] - k[2] <= .55 * L]; ko = []
    if len(dl) > 3: dl.sort(key=lambda k: k[4]); ko += [('r', [dl[int(j)] for j in x]) for x in np.array_split(np.arange(len(dl)), 2)]
    else: ko += [('r', [k]) for k in dl]
    if len(kr) > 4:
        sl = [k for k in kr if (k[2] + k[3]) / 2 < .12 or (k[2] + k[3]) / 2 > L - .12]; sz = sorted([k for k in kr if k not in sl], key=lambda k: k[2]); ko += [('s', sl)] if sl else []; ko += [('d', [sz[int(j)] for j in x]) for x in np.array_split(np.arange(len(sz)), 2) if len(x)]
    else:
        for e in (0, 1): sl = [k for k in kr if ((k[2] + k[3]) / 2 > L / 2) == bool(e)]; ko += [('s', sl)] if sl else []
    if len(ko) < 2: return False
    g = grupa(); stare = Q[o:]; nowe = []; nr = 0; bity = 0
    for r, lst in ko:
        if r == 'r': nr += 1; bity |= 1 << nr
    nr = 0; m0 = float(min(a[2], b[2]))
    for r, lst in ko:
        od = o + len(nowe)
        for i, e, *_ in lst: nowe += stare[i - o:e - o]
        t0, t1, z0, z1 = min(k[2] for k in lst), max(k[3] for k in lst), max(m0 - .02, min(k[4] for k in lst)), max(k[5] for k in lst); pt = lambda t: tuple(map(float, (a[0] + d[0] * t, a[1] + d[1] * t, z0)))
        if r == 's': t0 = t1 = (t0 + t1) / 2
        nr += r == 'r'; x = dict(k=1) if r == 's' else dict(k=1 << nr, z=1) if r == 'r' else dict(z=bity)
        DYN.append(dict(t='plot', od=od, do=o + len(nowe), a=pt(t0), b=pt(t1), h=max(.05, z1 - z0), w=min(w, .1), g=g, **x, **(dict(m=m) if m else {})))
    Q[o:] = nowe; BLOK[:] = [k for k in BLOK if k < o]; return True
class ramka:
    """with ramka(x, y, z, kąt): wszystko w środku powstaje w obróconym układzie"""
    def __init__(s, x, y, z=0, a=0): s.v = [x, y, z, math.cos(a), math.sin(a)]
    def __enter__(s): s.o = FR[:]; o = s.o; x, y, z, c, d = s.v; FR[:] = [o[0] + x * o[3] - y * o[4], o[1] + x * o[4] + y * o[3], o[2] + z, o[3] * c - o[4] * d, o[4] * c + o[3] * d]
    def __exit__(s, *a): FR[:] = s.o
def fp(p): return (FR[0] + p[0] * FR[3] - p[1] * FR[4], FR[1] + p[0] * FR[4] + p[1] * FR[3], FR[2] + p[2])
def fn(n): return (n[0] * FR[3] - n[1] * FR[4], n[0] * FR[4] + n[1] * FR[3], n[2])
def sub(a, b): return (a[0]-b[0], a[1]-b[1], a[2]-b[2])
def crs(a, b): return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
def dot(a, b): return sum(p*q for p, q in zip(a, b))
def ln(a): return math.sqrt(dot(a, a))
def q(mat, p, n=None, col=(1, 1, 1, 1), uv=None, size=(0, 0), dens=1.0, ns=None, sr=None):
    p = [tuple(k) for k in p]; c = crs(sub(p[1], p[0]), sub(p[3], p[0]))
    if ln(c) < 1e-9: c = crs(sub(p[2], p[1]), sub(p[0], p[1])); c = tuple(-k for k in c) if ln(c) else (0, 0, 1)
    if n and dot(c, n) < 0:
        p = [p[1], p[0], p[3], p[2]]; uv = [uv[1], uv[0], uv[3], uv[2]] if uv else None; ns = [ns[1], ns[0], ns[3], ns[2]] if ns else None; sr = [sr[1], sr[0], sr[3], sr[2]] if sr else None; c = tuple(-k for k in c)
    l = ln(c); c = tuple(k / l for k in c)
    if uv is None:
        t = TILE.get(mat, 1); a = max(range(3), key=lambda i: abs(c[i]))
        uv = [((k[1], k[2]) if a == 0 else (k[0], k[2]) if a == 1 else (k[0], k[1])) for k in p]; uv = [(u / t, v / t) for u, v in uv]
    Q.append((mat, [fp(k) for k in p], [fn(k) for k in (ns or [c] * 4)], uv, tuple(col) + ((1,) if len(col) == 3 else ()), size, dens, sr))
def box(mat, x0, x1, y0, y1, z0, z1, col=(1, 1, 1), skip='', dens=1.0):
    BLOK.append(len(Q))
    if x0 > x1: x0, x1 = x1, x0
    f = {'l': ([(x0,y0,z0),(x0,y1,z0),(x0,y1,z1),(x0,y0,z1)], (-1,0,0)), 'r': ([(x1,y0,z0),(x1,y1,z0),(x1,y1,z1),(x1,y0,z1)], (1,0,0)),
         'f': ([(x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1)], (0,-1,0)), 'b': ([(x0,y1,z0),(x1,y1,z0),(x1,y1,z1),(x0,y1,z1)], (0,1,0)),
         'd': ([(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0)], (0,0,-1)), 'u': ([(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)], (0,0,1))}
    for k, (p, n) in f.items():
        if k not in skip: q(mat, p, n, col, dens=dens)
def tube(mat, pts, r, col=(1, 1, 1), n=7, dens=.5):
    rings = []; BLOK.append(len(Q))
    for i, p in enumerate(pts):
        d = Vector(pts[min(i + 1, len(pts) - 1)]) - Vector(pts[max(i - 1, 0)]); d.normalize()
        a = d.orthogonal().normalized() if abs(d.z) > .9 else d.cross(Vector((0, 0, 1))).normalized(); b = d.cross(a)
        rr = r[i] if isinstance(r, (list, tuple)) else r
        rings.append([(tuple(Vector(p) + (a * math.cos(t) + b * math.sin(t)) * rr), tuple(a * math.cos(t) + b * math.sin(t))) for t in [2 * math.pi * k / n for k in range(n)]])
    for A_, B_ in zip(rings, rings[1:]):
        for k in range(n):
            j = (k + 1) % n; m = Vector(A_[k][1]) + Vector(A_[j][1])
            q(mat, [A_[k][0], A_[j][0], B_[j][0], B_[k][0]], m, col, dens=dens, ns=[A_[k][1], A_[j][1], B_[j][1], B_[k][1]])
def light(p, d, sx, sy, rgb, pw): LIGHTS.append((fp(p), d and fn(d), sx, sy, rgb, pw))
SRGB = lambda c: tuple(k ** 2.2 for k in c)

# ---------- szyldy ----------
def sign_h(s, yc, z, w, idx, d=.22):
    m = SIGNS[idx]; h = w / m['asp']; u0, v0, u1, v1 = m['uv']; x = s * (SW - d)
    ya, yb = (yc + w / 2, yc - w / 2) if s < 0 else (yc - w / 2, yc + w / 2)   # czytelne od ulicy
    ya, yb = (yb, ya)
    q('sign', [(x, ya, z), (x, yb, z), (x, yb, z + h), (x, ya, z + h)], (-s, 0, 0), (1, R.random(), 0), [(u0, v1), (u1, v1), (u1, v0), (u0, v0)], dens=0)
    box('metal', s * (SW - d + .015), s * SW, yc - w / 2 - .04, yc + w / 2 + .04, z - .04, z + h + .04, (.12, .12, .13), dens=.4)
    light((x - s * .12, yc, z + h / 2), (-s, 0, -.25), w * .95, h * .9, SRGB(m['avg']), w * h * 95)
def sign_v(s, y, z, w, idx, off=.35):
    m = SIGNS[idx]; h = w / m['asp']; u0, v0, u1, v1 = m['uv']; xa, xb = SW - off - w, SW - off
    for sg in (-1, 1):                              # -1: do nadjeżdżającego gracza
        yy = y + sg * .11; l, r_ = (min(s * xa, s * xb), max(s * xa, s * xb)); l, r_ = (l, r_) if sg < 0 else (r_, l)
        q('sign', [(l, yy, z), (r_, yy, z), (r_, yy, z + h), (l, yy, z + h)], (0, sg, 0), (1, R.random(), 0), [(u0, v1), (u1, v1), (u1, v0), (u0, v0)], dens=0)
        light((s * (xa + w / 2), yy + sg * .1, z + h / 2), (0, sg, -.15), w * .9, h * .95, SRGB(m['avg']), w * h * 85)
    box('metal', s * xa - .03 * s, s * xb + .03 * s, y - .1, y + .1, z - .03, z + h + .03, (.1, .1, .11), 'fb', dens=.4)
    for zz in (z + .3, z + h - .3): box('metal', s * xb, s * SW, y - .03, y + .03, zz - .03, zz + .03, (.15, .15, .15), dens=.3)

# ---------- detale ----------
def ac(s, y, z):
    c = R.choice([(.62, .62, .58), (.5, .5, .48), (.7, .68, .6)]); x0, x1 = s * (SW - .42), s * (SW - .04)
    box('metal', x0, x1, y - .42, y + .42, z, z + .58, c, dens=.8)
    n = 14
    for rr, dd, cc in ((.23, .012, (.05, .05, .05)), (.06, .02, (.3, .3, .3))):
        pts = [(x0 - s * dd, y - .1 + rr * math.cos(2 * math.pi * k / n), z + .29 + rr * math.sin(2 * math.pi * k / n)) for k in range(n)]
        for k in range(0, n // 2 - 1): q('metal', [pts[k], pts[k + 1], pts[n - 2 - k], pts[n - 1 - k]], (-s, 0, 0), cc, dens=.4)
    for yy in (y - .3, y + .3): box('metal', x0, s * SW, yy - .02, yy + .02, z - .05, z, (.2, .2, .2), dens=.3)
    tube('metal', [(s * (SW - .08), y + .4, z + .1), (s * (SW - .05), y + .52, z), (s * (SW - .05), y + .52, z - 1.1)], .025, (.6, .6, .58), 5)
def eave(s, y0, y1, z, out, col):
    """chiński okap: wygięty profil, podniesione końce, dachówki z rurek"""
    prof = [(0, .75), (.35, .42), (.7, .2), (1, .1)]; n = max(6, int((y1 - y0) / .55)); lift = lambda t: .45 * abs(2 * t - 1) ** 5
    P = lambda i, k: (s * (SW - prof[k][0] * out), y0 - .25 + (y1 - y0 + .5) * i / n, z + prof[k][1] + lift(i / n) * prof[k][0])
    for i in range(n):
        for k in range(3):
            q('metal', [P(i, k), P(i + 1, k), P(i + 1, k + 1), P(i, k + 1)], (-s * .4, 0, 1), col, dens=.8)
            q('metal', [tuple(a - (.07 if j == 2 else 0) for j, a in enumerate(p)) for p in (P(i, k), P(i + 1, k), P(i + 1, k + 1), P(i, k + 1))], (0, 0, -1), (.25, .1, .07), dens=.8)
        p, p2 = P(i, 3), P(i + 1, 3); q('metal', [p, p2, (p2[0], p2[1], p2[2] - .07), (p[0], p[1], p[2] - .07)], (-s, 0, 0), (.75, .5, .15), dens=.6)
    for i in range(n + 1): tube('metal', [tuple(np.array(P(i, k)) + (0, 0, .03)) for k in range(4)], .055, col, 5, .4)
def lantern(x, y, z, r=.24, l=True):
    prof = [(-1, .35), (-.8, .72), (-.4, .97), (0, 1), (.4, .97), (.8, .72), (1, .35)]
    tube('glow', [(x, y, z + a * r * .85) for a, _ in prof], [r * b for _, b in prof], (1, .13, .05, .55), 10, 0)
    for a in (-1, 1): box('metal', x - r * .33, x + r * .33, y - r * .33, y + r * .33, z + a * r * .85 - .02, z + a * r * .85 + .03, (.8, .55, .15), dens=.3)
    tube('glow', [(x, y, z - r), (x, y, z - r - .3)], .018, (.9, .3, .05, .12), 4, 0)
    if l: light((x, y, z - r - .1), None, .2, .2, (1, .16, .05), 26)
def strip(p0, p1, rgb, pw=1.0, r=.028, d=None):
    """neonowa rurka"""
    tube('glow', [p0, p1], r, rgb + (1,), 6, 0)
    m = [(a + b) / 2 for a, b in zip(p0, p1)]; L = ln(sub(p1, p0)); LIGHTS.append((fp(m), d and fn(d), L, .06, tuple(k ** 1.6 for k in rgb), 26 * L * pw, fn(sub(p1, p0))))

RAMA = [None]; SHOPH = 3.7; FH = 3.05
def window(s, y0, y1, z0, z1, wy0, wy1, wz0, wz1, mat, tint, shop=False, lit=1.0, room=0, warm=.5, dep=.31, moc=1):
    X = s * SW; n = (-s, 0, 0)
    def w(a, b, c, d_, x=X, m=mat, t=tint, **k): q(m, [(x, a, c), (x, b, c), (x, b, d_), (x, a, d_)], n, t, **k)
    w(y0, wy0, z0, z1); w(wy1, y1, z0, z1); w(wy0, wy1, wz1, z1)
    if wz0 > z0 + .02: w(wy0, wy1, z0, wz0)
    XI = s * (SW + dep)
    q(mat, [(X, wy0, wz0), (XI, wy0, wz0), (XI, wy0, wz1), (X, wy0, wz1)], (0, 1, 0), tint, dens=.8); q(mat, [(X, wy1, wz0), (XI, wy1, wz0), (XI, wy1, wz1), (X, wy1, wz1)], (0, -1, 0), tint, dens=.8)
    q(mat, [(X, wy0, wz1), (XI, wy0, wz1), (XI, wy1, wz1), (X, wy1, wz1)], (0, 0, -1), tint, dens=.8); q(mat, [(X, wy0, wz0), (XI, wy0, wz0), (XI, wy1, wz0), (X, wy1, wz0)], (0, 0, 1), tint, dens=.8)
    W, H = wy1 - wy0, wz1 - wz0; xg = s * (SW + dep - .03)
    ya, yb = (wy1, wy0) if s < 0 else (wy0, wy1)
    q('glass', [(xg, wy0, wz0), (xg, wy1, wz0), (xg, wy1, wz1), (xg, wy0, wz1)], n, (lit, (room + .5) / 16, warm, 1 if shop else 0), [(0, 0), (W, 0), (W, H), (0, H)], (W, H), 0)
    if not DET[0]: return
    fc = (.1, .1, .11) if shop else RAMA[0] or R.choice([(.55, .52, .46), (.16, .12, .09), (.3, .32, .33)]); f = .05 if not shop else .06; xo = s * (SW + dep - .1)
    for a, b, c, d_ in ((wy0, wy0 + f, wz0, wz1), (wy1 - f, wy1, wz0, wz1), (wy0, wy1, wz1 - f, wz1), (wy0, wy1, wz0, wz0 + f), ((wy0 + wy1) / 2 - f / 2, (wy0 + wy1) / 2 + f / 2, wz0, wz1)): box('metal', xo, xg, a, b, c, d_, fc, 'r', dens=.45)
    if not shop:
        box('metal', s * (SW - .17), s * (SW + dep - .1), wy0 - .1, wy1 + .1, wz0, wz0 + .018, (.34, .33, .32), dens=.3); box('metal', s * (SW - .175), s * (SW - .160), wy0 - .1, wy1 + .1, wz0 - .035, wz0 + .02, (.30, .29, .28), dens=.2)
        box(mat, s * (SW - .055), X, wy0 - .12, wy1 + .12, wz1 + .02, wz1 + .10, tuple(min(1.6, k * 1.08) for k in tint), 'r' if s > 0 else 'l', dens=.4)
        box(mat, s * (SW - .1), X, wy0 - .08, wy1 + .08, wz0 - .09, wz0, tuple(min(1, k * 1.15) for k in tint), dens=.6)
    elif lit > .25:
        c = (1, .62 + .2 * (1 - warm), .3 + .5 * (1 - warm)); light((s * (SW - .06), (wy0 + wy1) / 2, (wz0 + wz1) / 2), (-s, 0, -.35), W * .9, H * .85, c, W * H * 17 * lit * moc)
VI = [1, 2, 3, 4, 5, 6, 7]; NEON = [(0.05, .85, 1), (1, .08, .45), (.55, .12, 1), (1, .3, .05), (.1, 1, .55)]
TINTS = [(.95, .78, .55), (.62, .74, .72), (.85, .6, .5), (.7, .7, .72), (.9, .86, .72), (.5, .56, .66)]
def kabel(a, b, sag=.8, r=.014, n=8): tube('metal', [tuple(p + (q_ - p) * k / n for p, q_ in zip(a, b))[:2] + (a[2] + (b[2] - a[2]) * k / n - sag * 4 * (k / n) * (1 - k / n),) for k in range(n + 1)], r, (.04, .04, .04), 4, .15)
def balkon(y0, y1, z, d=.85, kol=(.12, .12, .12)):
    """płyta z kutą balustradą"""
    box('plaster', SW - d, SW, y0, y1, z + .1, z + .22, (.6, .6, .6), dens=.7)
    for zz in (z + .65, z + 1.1):
        box('metal', SW - d, SW - d + .04, y0, y1, zz, zz + .04, kol, dens=.3)
        for yy in (y0, y1 - .04): box('metal', SW - d, SW, yy, yy + .04, zz, zz + .04, kol, dens=.3)
    g = y0
    while g < y1: box('metal', SW - d + .01, SW - d + .03, g, g + .02, z + .2, z + 1.1, kol, 'udb', dens=.25); g += .2
def brama(a, c, h, mat, tint, w=2.5):
    """przejazd bramny: łuk z opaską i drewniane wrota w głębi"""
    m = (a + c) / 2; r = min(w, c - a - .5) / 2; zs = min(1.95, h - r - .35); n = 10; luk = [(m - r * math.cos(math.pi * k / n), zs + r * math.sin(math.pi * k / n)) for k in range(n + 1)]; X2 = SW + .6; W_ = lambda ya, yb, za, zb, x=SW: q(mat, [(x, ya, za), (x, yb, za), (x, yb, zb), (x, ya, zb)], (-1, 0, 0), tint)
    W_(a, m - r, 0, h); W_(m + r, c, 0, h); pr = [(m - r, 0)] + luk + [(m + r, 0)]
    for (y0, z0), (y1, z1) in zip(luk, luk[1:]): q(mat, [(SW, y0, z0), (SW, y1, z1), (SW, y1, h), (SW, y0, h)], (-1, 0, 0), tint)
    for (y0, z0), (y1, z1) in zip(pr, pr[1:]): q(mat, [(SW, y0, z0), (SW, y1, z1), (X2, y1, z1), (X2, y0, z0)], (0, m - (y0 + y1) / 2, zs * .5 - (z0 + z1) / 2), tint, dens=.6)
    dr = (.95, .55, .36)
    for (y0, z0), (y1, z1) in zip(luk, luk[1:]): q('deck', [(X2, y0, 0), (X2, y1, 0), (X2, y1, z1), (X2, y0, z0)], (-1, 0, 0), dr, dens=.6)
    for y in (m - r * .5, m - .03, m + r * .5): box('metal', X2 - .04, X2, y - .03, y + .03, 0, zs + r * .75, (.08, .06, .05), 'r', dens=.3)
    tube('plaster', [(SW - .02, y, z) for y, z in pr], .09, tuple(k * .8 for k in tint), 6, .5); light((SW + .3, m, zs + r - .25), (0, 0, -1), .2, .2, (1, .68, .38), 60)
def okna(W, z0, z1, mat, tint, b=2.9, lo=.95, hi=2.55, swieci=.55, detale=True, balkon=0):
    """jedno piętro z oknami na ścianie o szerokości W"""
    m = max(1, round(W / b)); b = W / m
    for i in range(m):
        a, c = i * b, (i + 1) * b; ww = min(1.5, b - .9); mid = (a + c) / 2; l = z0 + lo
        if ww < .5: q(mat, [(SW, a, z0), (SW, c, z0), (SW, c, z1), (SW, a, z1)], (-1, 0, 0), tint); continue
        window(1, a, c, z0, z1, mid - ww / 2, mid + ww / 2, l, z0 + hi, mat, tint, False, R.uniform(.25, .9) if R.random() < swieci else .02, 5 + R.randrange(3), R.choice([.95, .8, .7, .1]))
        r_ = R.random()
        if detale and r_ < .22: ac(1, mid, l - .78)
        elif r_ < .22 + balkon:
            d = .85; ya, yb = mid - ww / 2 - .3, mid + ww / 2 + .3; box('plaster', SW - d, SW, ya, yb, z0 + .1, z0 + .22, (.6, .6, .6), dens=.7)
            for zz in (z0 + .65, z0 + 1.1):
                box('metal', SW - d, SW - d + .04, ya, yb, zz, zz + .04, (.12, .12, .12), dens=.3)
                for yy in (ya, yb - .04): box('metal', SW - d, SW, yy, yy + .04, zz, zz + .04, (.12, .12, .12), dens=.3)
            g = ya
            while g < yb: box('metal', SW - d + .01, SW - d + .03, g, g + .02, z0 + .2, z0 + 1.1, (.12, .12, .12), 'udb', dens=.25); g += .2
def cokol(W, mat, tint, d=2.2): q(mat, [(SW, 0, -d), (SW, W, -d), (SW, W, 0), (SW, 0, 0)], (-1, 0, 0), tuple(k * .6 for k in tint), dens=.4)
def kamienica(W, fl, mat, tint, szyld=None, pion=(), neon=True, br=None, balk=None):
    """elewacja ze sklepami w parterze; szyld = numer neonu nad witryną, pion = numery szyldów pionowych"""
    top = SHOPH + fl * FH; pk = {17: 9, 18: 0, 19: 8, 20: 0, 21: 10, 14: 10, 8: 10, 9: 1, 13: 1, 10: 1, 11: 4, 12: 11, 15: 2}.get(szyld, R.randrange(1, 5)); n = max(1, round(W / 3.4)); b = W / n; cokol(W, mat, tint)
    for i in range(n):
        a, c = i * b, (i + 1) * b; m = min(.25, b * .12)
        if br and i == (n - 1 if br == 'L' else 0): brama(a, c, SHOPH, mat, tint); continue
        if R.random() < .16 and n > 2:
            window(1, a, c, 0, SHOPH, a + m, c - m, .12, 2.75, mat, tint, True, 0, 0)
            for k in range(13): box('metal', SW + .04, SW + .1, a + m + .02, c - m - .02, .13 + k * .2, .30 + k * .2, R.choice([(.34, .4, .42)] * 5 + [(.4, .3, .22)]), 'r', dens=.6)
        else: window(1, a, c, 0, SHOPH, a + m, c - m, .5 if i % 3 else .12, 2.75, mat, tint, True, R.uniform(.7, 1.1), pk, R.random())
    if szyld is not None and not fl: attyka(W, szyld)
    elif szyld is not None: sw = min(W * .7, 5.6, 1.35 * SIGNS[szyld]['asp']); sign_h(1, W / 2, 2.98, sw, szyld)
    if szyld is None and W > 6: eave(1, .1, W - .1, 4.35, 1.1, R.choice([(.1, .22, .2), (.28, .07, .05), (.13, .14, .17)]))
    else: box(mat, SW - .16, SW, 0, W, 4.45, 4.7, tuple(k * .9 for k in tint))
    for f in range(fl):
        z0 = SHOPH + f * FH; okna(W, z0, z0 + FH, mat, tint, lo=1.35 if not f else .95, balkon=.07 if balk is None else -1, detale=R.random() < .25 and balk is None)
        if f: box(mat, SW - .07, SW, 0, W, z0 - .07, z0 + .07, tuple(k * .85 for k in tint), dens=.6)
    for u, w_ in balk or (): balkon(max(.1, W * (1 - u) - w_ / 2), min(W - .1, W * (1 - u) + w_ / 2), SHOPH + .15)
    box(mat, SW - .22, SW + .15, 0, W, top - .1, top + .16, tuple(k * .9 for k in tint))
    for a_, b_, c_ in ((.10, -.42, -.30), (.17, -.30, -.18), (.27, -.18, -.06)): box(mat, SW - a_, SW, 0, W, top + b_, top + c_, tuple(k * .93 for k in tint), 'r', dens=.4)
    if W > 5: tube('metal', [(SW - .09, .2, top - .5), (SW - .09, .2, .35), (SW - .2, .2, .14)], .05, R2.choice([(.30, .20, .14), (.36, .37, .38)]), 6, .2)
    if neon and R.random() < .7: strip((SW - .27, .2, top - .2), (SW - .27, W - .2, top - .2), R.choice(NEON), .8, d=(-1, 0, -.6))
    if neon and R.random() < .5: strip((SW - .06, .08, 5.2), (SW - .06, .08, top - .5), R.choice(NEON), .7, d=(-1, 0, 0))
    tube('metal', [(SW - .1, W - .25, .1), (SW - .1, W - .25, top)], .055, R.choice([(.3, .3, .3), (.45, .3, .2)]), 6, .5)
    for k, i in enumerate(pion):
        w = R.uniform(.95, 1.15); z = 4.9; h = w / SIGNS[i]['asp']
        if z + h > top + 1.2: w *= (top + 1.2 - z) / h
        sign_v(1, .9 + k * (W / 2 - .4), z, w, i)
def attyka(W, idx, d=.74):
    """pas nad witrynami parterowego sklepu, wysunięty przed okap, z dużym szyldem pośrodku i dwustronnym semaforem przy ścianie"""
    m = SIGNS[idx]; z0, z1 = 3.0, 4.75; ZI, BI = (.02, .26, .07), (1.35, 1.38, 1.35); x = SW - d; h = 1.42; w = h * m['asp']; u0, v0, u1, v1 = m['uv']; yc = W / 2
    box('metal', x, SW + .25, .15, W - .15, z0, z1, ZI, 'r', dens=.5); box('plaster', x - .03, x, .15, W - .15, z0, z0 + .10, BI, 'r', dens=.4); box('plaster', x - .03, x, .15, W - .15, z1 - .10, z1, BI, 'r', dens=.4); box('metal', x - .05, SW + .3, .1, W - .1, z1, z1 + .05, (.3, .32, .31), dens=.3)
    zs = (z0 + z1) / 2 - h / 2; xs = x - .10; q('sign', [(xs, yc + w / 2, zs), (xs, yc - w / 2, zs), (xs, yc - w / 2, zs + h), (xs, yc + w / 2, zs + h)], (-1, 0, 0), (1, .5, 0), [(u0, v1), (u1, v1), (u1, v0), (u0, v0)], dens=0); box('metal', xs + .012, x, yc - w / 2 - .05, yc + w / 2 + .05, zs - .05, zs + h + .05, (.9, .92, .9), 'r', dens=.4); light((xs - .15, yc, zs + h / 2), (-1, 0, -.25), w * .95, h * .9, SRGB(m['avg']), w * h * 60)
    ws, hs = 1.9, 1.9 / m['asp']
    for ys in (1.2, W - 1.2):
        xa, xb, za = SW - d - .25 - ws, SW - d - .25, 3.75; box('metal', xa - .04, xb + .04, ys - .07, ys + .07, za - .04, za + hs + .04, (.86, .88, .86), dens=.4); tube('metal', [(xb, ys, za + hs - .08), (SW, ys, za + hs - .08)], .025, (.3, .3, .3), 6, .2); tube('metal', [(xb, ys, za + .08), (SW, ys, za + .08)], .025, (.3, .3, .3), 6, .2)
        for s, (l, r) in ((-1, (xa, xb)), (1, (xb, xa))): q('sign', [(l, ys + s * .075, za), (r, ys + s * .075, za), (r, ys + s * .075, za + hs), (l, ys + s * .075, za + hs)], (0, s, 0), (1, .5, 0), [(u0, v1), (u1, v1), (u1, v0), (u0, v0)], dens=0)
def detale(W, top, mat, tint, okap=.5):
    """drobiazgi na elewacji: rury spustowe z kolankiem, gzyms, cokół, skrzynki, kable, antena, numer domu"""
    rk = R2.choice([(.30, .20, .14), (.36, .37, .38), (.42, .40, .36)]); t9 = tuple(k * .92 for k in tint)
    if W > 4:
        for y in ((.16, W - .16) if W > 9 else (R2.choice((.16, W - .16)),)):
            tube('metal', [(SW - okap, y, top - .12), (SW - okap * .8, y, top - .28), (SW - .09, y, top - .62), (SW - .09, y, .35), (SW - .20, y, .14)], .048, rk, 6, .2)
            for z in np.arange(1.0, top - .8, 1.9): box('metal', SW - .15, SW, y - .06, y + .06, float(z), float(z) + .035, tuple(k * .7 for k in rk), 'r', dens=.15)
        box(mat, SW - .10, SW, 0, W, top - .34, top - .22, t9, 'r', dens=.35); box(mat, SW - .16, SW, 0, W, top - .22, top - .08, t9, 'r', dens=.35); box('plaster', SW - .045, SW, 0, W, -.6, .42, (.42, .41, .40), 'rd', dens=.35)
    if not DET[0] or W < 5: return
    y = R2.uniform(1, W - 1); box('metal', SW - .16, SW, y - .22, y + .22, .62, 1.22, R2.choice([(.62, .60, .52), (.55, .56, .57), (.75, .62, .10)]), 'r', dens=.3); tube('metal', [(SW - .05, y, -.2), (SW - .05, y, .64)], .02, (.5, .48, .4), 5, .15)
    z = top - .45; tube('metal', [(SW - .03, W * k / 8, z - .05 * (k % 2)) for k in range(9)], .011, (.03, .03, .03), 4, .1); tube('metal', [(SW - .03, y, z), (SW - .03, y, 1.2)], .010, (.03, .03, .03), 4, .1)
    if R2.random() < .4:
        y = R2.choice((.7, W - .7)); z = top - .95; n = 12; c = (SW - .42, y, z); tube('metal', [(SW, y, z - .22), (SW - .3, y, z - .22), (SW - .36, y, z)], .018, (.5, .5, .5), 5, .2); p = [(SW - .42 - .10 * math.cos(2 * math.pi * k / n) * .6, y + .33 * math.cos(2 * math.pi * k / n), z + .33 * math.sin(2 * math.pi * k / n)) for k in range(n)]
        for k in range(n // 2 - 1): q('metal', [p[k], p[k + 1], p[n - 2 - k], p[n - 1 - k]], (-1, 0, .2), (.72, .72, .70), dens=.4)
        tube('metal', [(SW - .40, y, z - .32), (SW - .74, y, z - .06)], .010, (.4, .4, .4), 4, .1); box('metal', SW - .80, SW - .72, y - .03, y + .03, z - .09, z - .02, (.25, .25, .25), dens=.2)
    y = W * .5 + .95; box('metal', SW - .02, SW, y - .15, y + .15, 1.72, 1.92, (.02, .07, .30), 'r', dens=.8); box('plaster', SW - .028, SW - .02, y - .05, y + .05, 1.76, 1.88, (1.5, 1.5, 1.5), 'r', dens=.8)
def dom(W, fl, mat, tint, swieci=.45, drzwi=False):
    """zwykły dom: okna, cokół, drzwi z lampą"""
    H = 2.9; cokol(W, mat, tint); detale(W, fl * H + (.7 if fl == 1 else .3), mat, tint)
    for f in range(fl): okna(W, f * H, (f + 1) * H, mat, tint, b=3.3, lo=.95, hi=2.35, swieci=swieci, detale=False, balkon=.12 if f else 0)
    if drzwi and W > 5:
        y = W * .5; box('metal', SW - .08, SW, y - .5, y + .5, 0, 2.1, R.choice([(.25, .12, .07), (.1, .14, .2), (.3, .3, .3)]), 'r', dens=.6); box('plaster', SW - .9, SW, y - .7, y + .7, -.4, 0, (.6, .6, .6), dens=.5)
        tube('glow', [(SW - .15, y + .75, 2.1), (SW - .15, y + .75, 2.2), (SW - .15, y + .75, 2.3)], [.04, .08, .04], (1, .65, .3, 1.2), 6, 0); light((SW - .35, y + .75, 2.15), None, .1, .1, (1, .65, .3), 40)
def sciana(W, h, mat, tint, z=-2): 
    zz = z
    while zz < h - .01: z2 = min(zz + 5, h); q(mat, [(SW, 0, zz), (SW, W, zz), (SW, W, z2), (SW, 0, z2)], (-1, 0, 0), tint, dens=.4); zz = z2
def na_krawedzi(a, b, z):
    """układ, w którym odcinek a→b (obrys przeciwnie do zegara) jest ścianą x = SW"""
    L = math.dist(a, b); tx, ty = (b[0] - a[0]) / L, (b[1] - a[1]) / L; X = (-ty, tx); return ramka(b[0] - SW * X[0], b[1] - SW * X[1], z, math.atan2(X[1], X[0]))
def drzewo(x, y, z, h=7, galezie=26, lampki=None, lis=None):
    """drzewo liściaste; lampki = kolor girlandy na pniu, lis = barwy liści"""
    lis = lis or (ZLOTE if R.random() < .16 else ZIEL); kl = R.choice(lis); rk = h * (.082 if galezie > 30 else .10 if galezie > 18 else .125); cz_ = h * .66; nk = 3 if galezie > 30 else 3 if galezie > 18 else 3
    c = R.choice([(.20, .16, .13), (.16, .14, .13), (.26, .23, .2)]); r = h * .022
    with ramka(x, y, z, R.uniform(0, 6)):
        top = (R.uniform(-.4, .4), R.uniform(-.4, .4), h * .72); tube('metal', [(0, 0, -.4), (0, 0, h * .3), top], [r * 1.3, r, r * .35], c, 6, .35)
        for i in range(galezie):
            t = R.uniform(.35, 1); a = i * 2.4 + R.uniform(-.4, .4); k = max(0, (t - .42) / .58); p = (top[0] * k, top[1] * k, h * .3 + (h * .42) * k); L = h * R.uniform(.2, .36) * (1.15 - .55 * k); u = R.uniform(.45, 1.0)
            m = (p[0] + math.cos(a) * L * .5, p[1] + math.sin(a) * L * .5, p[2] + L * u * .4); e = (p[0] + math.cos(a + .25) * L, p[1] + math.sin(a + .25) * L, p[2] + L * u); tube('metal', [p, m, e], [r * .42, r * .25, .012], c, 3, .12)
            for g in (-.7, .6): tube('metal', [m, (m[0] + math.cos(a + g) * L * .5, m[1] + math.sin(a + g) * L * .5, m[2] + L * u * .55)], [r * .2, .01], c, 3, .1)
            for j in range(nk):
                o_ = [e, (m[0] + math.cos(a - .7) * L * .5, m[1] + math.sin(a - .7) * L * .5, m[2] + L * u * .55), (m[0] + math.cos(a + .6) * L * .5, m[1] + math.sin(a + .6) * L * .5, m[2] + L * u * .55), m][j % 4]; b = Vector(o_) + Vector((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-.7, .9))) * rk * .55; w = b - Vector((0, 0, cz_)); cie = .62 + .5 * min(1, max(0, w.z / (h * .35) * .5 + .5)); kepa(tuple(b), rk * R.uniform(.8, 1.2), tuple(w), tuple(v * cie * (.8 if j == 3 else 1) for v in (kl if R.random() < .7 else R.choice(lis))))
        if lampki:
            n = 26; tube('glow', [((r * 1.25 + .02) * math.cos(j * .95), (r * 1.25 + .02) * math.sin(j * .95), .3 + j * h * .5 / n) for j in range(n)], .016, lampki + (.8,), 3, 0); light((.3, .3, 1.6), None, .3, .3, lampki, 26)
def swierk(x, y, z, h=6):
    """świerk: ciemny rdzeń i piętra opadających gałęzi"""
    with ramka(x, y, z, R.uniform(0, 6)):
        c = R.choice([(.42, .72, .36), (.36, .62, .42)]); tube('metal', [(0, 0, -.3), (0, 0, h * .3)], .09, (.2, .15, .1), 5, .3); n = 7
        for k in range(n):
            zz = h * (.10 + .125 * k); rr = h * (.25 - .031 * k); tube('grass', [(0, 0, zz - .02 * h), (0, 0, zz + h * .16)], [rr * .62, .03], tuple(v * .55 for v in c), 7, .25); m = 11 - k // 2
            for i in range(m):
                a = (i + .5 * (k % 2) + R.uniform(-.2, .2)) * 2 * math.pi / m; L = rr * R.uniform(.85, 1.2); w = L * .30; ca, sa = math.cos(a), math.sin(a); dz = -h * .035 * R.uniform(.6, 1.3); g = R.uniform(.8, 1.35); cc = tuple(v * g for v in c); r0 = rr * .25
                kepa((ca * r0, sa * r0, zz + h * .05), L * .56, (ca * .3, sa * .3, 1), tuple(v * .15 for v in cc), 2, tuple(Vector((ca * .7, sa * .7, .6)).normalized()), (ca, sa, -.28))
ZIEL = [(.095, .135, .046), (.115, .155, .052), (.078, .118, .05), (.13, .162, .05), (.10, .128, .04)]; ZLOTE = [(.30, .20, .035), (.24, .19, .04), (.33, .15, .03)]
def kepa(p, r, n, kol, typ=0, ns=None, e=None):
    """kępa liści: kwadrat z atlasu lisc.webp o połowie boku r; n = dokąd zwrócona, ns = normalna do światła, e = kierunek gałązki"""
    n = Vector(n).normalized(); m = (n + Vector((R.uniform(-.55, .55), R.uniform(-.55, .55), R.uniform(-.55, .55)))).normalized(); a = (Vector(e) - m * m.dot(Vector(e))).normalized() if e else m.orthogonal().normalized(); b = m.cross(a)
    if not e: t = R.uniform(0, 6.283); a, b = a * math.cos(t) + b * math.sin(t), b * math.cos(t) - a * math.sin(t)
    P_ = Vector(p); g = R.uniform(.78, 1.22); u0, u1 = (typ + .008) / 3, (typ + .992) / 3; s = tuple((n * .8 + m * .3 + Vector((0, 0, .15))).normalized()) if ns is None else ns
    if e: P_ = P_ + a * r
    q('lisc', [tuple(P_ - a * r - b * r), tuple(P_ + a * r - b * r), tuple(P_ + a * r + b * r), tuple(P_ - a * r + b * r)], tuple(m), tuple(k * g for k in kol), uv=[(u0, .008), (u1, .008), (u1, .992), (u0, .992)], dens=0, ns=[s] * 4)
def listki(x0, x1, y0, y1, z0, z1, kol, n, r=.13):
    """liście na powierzchni krzewu: kępy z atlasu, zwrócone na zewnątrz"""
    k = r * 2.7; s_ = [max(.05, (y1 - y0) * (z1 - z0)), max(.05, (y1 - y0) * (z1 - z0)), max(.05, (x1 - x0) * (z1 - z0)), max(.05, (x1 - x0) * (z1 - z0)), max(.05, (x1 - x0) * (y1 - y0)) * 1.3]
    for _ in range(max(4, round(min(n / 1.7, sum(s_) / (k * k) * 1.75)))):
        s = R.choices(range(5), s_)[0]; u, v = R.random(), R.random(); d = R.uniform(-.10, .02) - k * .12; p, m = [((x0 - d, y0 + (y1 - y0) * u, z0 + (z1 - z0) * v), (-1, 0, 0)), ((x1 + d, y0 + (y1 - y0) * u, z0 + (z1 - z0) * v), (1, 0, 0)), ((x0 + (x1 - x0) * u, y0 - d, z0 + (z1 - z0) * v), (0, -1, 0)), ((x0 + (x1 - x0) * u, y1 + d, z0 + (z1 - z0) * v), (0, 1, 0)), ((x0 + (x1 - x0) * u, y0 + (y1 - y0) * v, z1 + d), (0, 0, 1))][s]
        kepa(p, k * R.uniform(.8, 1.15), (m[0], m[1], m[2] + .25), tuple(min(.5, c * .125) for c in R.choice(kol)), 1)
def polac(a, b, c, d, col=(1, 1, 1), dens=.4):
    """połać dachu: a,b okap; c,d kalenica; dachówka biegnie od okapu w górę"""
    w = ln(sub(b, a)); u = tuple(k / w for k in sub(b, a)); f = lambda p: (dot(sub(p, a), u) / 2, ln(sub(sub(p, a), tuple(k * dot(sub(p, a), u) for k in u))) / 2)
    if len(col) == 4: q('metal', [a, b, c, d], (0, 0, 1), col[:3], dens=dens); return      # blacha i papa
    q('roof', [a, b, c, d], (0, 0, 1), tuple(1.45 * k for k in col), uv=[f(a), f(b), f(c), f(d)], dens=dens)
def dach(W, D, z, h, mat, tint, col=(1, 1, 1), wzdluz=True, o=.45, og=.3, kominy=1):
    """dach dwuspadowy nad obrysem W x D; wzdluz: kalenica równoległa do ulicy"""
    P = (lambda u, v, zz: (SW + v, u, zz)) if wzdluz else (lambda u, v, zz: (SW + u, v, zz)); L, B = (W, D) if wzdluz else (D, W); k = h / (B / 2); m = B / 2
    for s in (0, 1):
        e = -o if s == 0 else B + o; g = (lambda u, v, zz: P(u, v, zz))
        polac(P(-og, e, z - o * k), P(L + og, e, z - o * k), P(L + og, m, z + h), P(-og, m, z + h), col)
        q('metal', [P(-og, e, z - o * k), P(L + og, e, z - o * k), P(L + og, e, z - o * k - .16), P(-og, e, z - o * k - .16)], sub(P(0, e, 0), P(0, m, 0)), (.16, .1, .08), dens=.3)
        tube('metal', [P(-og, e + (-.06 if s == 0 else .06), z - o * k - .02), P(L + og, e + (-.06 if s == 0 else .06), z - o * k - .02)], .062, (.30, .20, .14) if col[0] > col[2] * 1.3 else (.36, .37, .38), 6, .22)
        q('plaster', [P(-og, e, z - o * k - .1), P(L + og, e, z - o * k - .1), P(L + og, 0 if s == 0 else B, z - .1), P(-og, 0 if s == 0 else B, z - .1)], (0, 0, -1), (.6, .55, .5), dens=.2)
    for u, n in ((0, -1), (L, 1)):
        q(mat, [P(u, 0, z), P(u, B, z), P(u, m, z + h), P(u, m, z + h)], sub(P(n, 0, 0), P(0, 0, 0)), tint, dens=.4)
        for v in (-o, B + o): q('metal', [P(u + n * og, v, z - o * k - .1), P(u + n * og, m, z + h - .1), P(u + n * og, m, z + h + .08), P(u + n * og, v, z - o * k + .08)], sub(P(n, 0, 0), P(0, 0, 0)), (.2, .11, .08), dens=.2)
    for _ in range(kominy):
        u = R.uniform(.2, .8) * L; v = m + R.choice((-1, 1)) * R.uniform(.3, .9); a, b = P(u - .35, v - .25, 0), P(u + .35, v + .25, 0); c = R.choice([(.9, .88, .82), (.62, .32, .24)])
        box('brick' if c[1] < .5 else 'plaster', min(a[0], b[0]), max(a[0], b[0]), min(a[1], b[1]), max(a[1], b[1]), z + h * .6, z + h + .75, (1, 1, 1) if c[1] < .5 else c, dens=.3); box('plaster', min(a[0], b[0]) - .08, max(a[0], b[0]) + .08, min(a[1], b[1]) - .08, max(a[1], b[1]) + .08, z + h + .75, z + h + .85, (.5, .5, .5), dens=.2)
def lukarna(y, z, k, w=1.5, col=(1, 1, 1), lit=.5, daszek=True):
    """okno w dachu z własnym daszkiem; z = okap, k = spadek połaci"""
    x0 = SW + .35; z0 = z + .35 * k; h = 1.45; g = .55 if daszek else .12; xb = SW + (h + g + .35 * k) / k + .05; a, b = y - w / 2, y + w / 2; tr = (.36, .13, .08)
    f = .16; q('glass', [(x0, a + f, z0 + .3), (x0, b - f, z0 + .3), (x0, b - f, z0 + h - .1), (x0, a + f, z0 + h - .1)], (-1, 0, 0), (lit, (5 + R.randrange(3) + .5) / 16, R.choice([.95, .8, .7]), 0), [(0, 0), (w - 2 * f, 0), (w - 2 * f, h - .4), (0, h - .4)], (w - 2 * f, h - .4), 0)
    for ya, yb, za, zb in ((a, a + f, 0, h), (b - f, b, 0, h), (a, b, 0, .3), (a, b, h - .1, h), (y - .03, y + .03, .3, h)): box('plaster', x0 - .05, x0 + .02, ya, yb, z0 + za, z0 + zb, (.85, .8, .7), 'r', dens=.35)
    for yy, n in ((a, -1), (b, 1)): q('metal', [(x0, yy, z0), (xb, yy, z0 + h), (xb, yy, z0 + h), (x0, yy, z0 + h)], (0, n, 0), tr, dens=.4)
    if daszek:
        q('metal', [(x0, a, z0 + h), (x0, b, z0 + h), (x0, y, z0 + h + g), (x0, y, z0 + h + g)], (-1, 0, 0), tr, dens=.5)
        for yy in (a - .15, b + .15): polac((x0 - .2, yy, z0 + h - .08), (xb, yy, z0 + h - .08), (xb, y, z0 + h + g), (x0 - .2, y, z0 + h + g), col)
    else: polac((x0 - .2, a - .1, z0 + h), (x0 - .2, b + .1, z0 + h), (xb + 1.2, b + .1, z0 + h + .5), (xb + 1.2, a - .1, z0 + h + .5), col)
def okno_dachowe(y, x, z, k):
    a = lambda dx, dy: (SW + x + dx, y + dy, z + (x + dx) * k + .07); q('metal', [a(-.5, -.5), a(-.5, .5), a(.6, .5), a(.6, -.5)], (-k, 0, 1), (.1, .1, .11), dens=.3); b = lambda dx, dy: (SW + x + dx, y + dy, z + (x + dx) * k + .085); q('glow', [b(-.4, -.4), b(-.4, .4), b(.5, .4), b(.5, -.4)], (-k, 0, 1), (.7, .8, 1, .012), dens=0)
LAKIERY = [(.03, .03, .035), (.55, .56, .58), (.75, .76, .78), (.35, .02, .02), (.03, .05, .12), (.12, .13, .14), (.05, .08, .05), (.45, .36, .2)]
def auto(x, y, z, a, col=None, kombi=None, swiatla=False):
    p = fp((x, y, z)); OBIEKTY.append(dict(t='kombi' if kombi and R2.random() < .7 else R2.choice(['hatch', 'suv', 'hatch', 'kombi']), p=[round(v, 3) for v in p], a=round(a + math.atan2(FR[4], FR[3]), 4), c=[round(v, 4) for v in (col or R2.choice(LAKIERY))], sw=int(swiatla))); auto_bryla(x, y, z, a, col, kombi, swiatla)
@zaslona
def auto_bryla(x, y, z, a, col=None, kombi=None, swiatla=False):
    """samochód osobowy z przekroju; przodem do +x układu"""
    col = tuple(1.6 * k for k in (col or R.choice(LAKIERY))); kombi = R.random() < .4 if kombi is None else kombi
    U1 = [(.62, .62)] * 4; ma = lambda p, n, c, ns=None, d=.35: q('metal', p, n, c, uv=U1, dens=d, ns=ns); hd = R.uniform(-.03, .06); LG = R.uniform(.94, 1.06)
    with ramka(x, y, z, a):
        # nadwozie: przekroje wzdłuż osi (x, spód, linia okien, połowa szerokości), gładkie normalne
        st = [(-2.12, .48, .80, .70), (-2.08, .34, .90, .80), (-1.85, .27, .97, .87), (-1.3, .22, .99, .90), (-.4, .20, .97, .91), (.5, .20, .95, .91), (1.05, .22, .92, .90), (1.55, .24, .84, .88), (1.9, .27, .74, .83), (2.08, .32, .66, .75), (2.14, .42, .58, .64)]; st = [(p[0] * LG, p[1], p[2] + hd * .5, p[3]) for p in st]
        prz = lambda s_: [(s_[3] * .93, s_[1]), (s_[3] * .99, s_[1] + (s_[2] - s_[1]) * .25), (s_[3], s_[1] + (s_[2] - s_[1]) * .55), (s_[3] * .975, s_[1] + (s_[2] - s_[1]) * .82), (s_[3] * .90, s_[2] - .02), (s_[3] * .72, s_[2] + .012), (0, s_[2] + .03)]
        def loft(stacje, col):
            G = [[Vector((s_[0], sd * p[0], p[1])) for p in prz(s_)] for s_ in stacje for sd in (1,)]; n_, m_ = len(G), len(G[0])
            def nor(i, k): u = G[min(i + 1, n_ - 1)][k] - G[max(i - 1, 0)][k]; v = G[i][min(k + 1, m_ - 1)] - G[i][max(k - 1, 0)]; w = v.cross(u); w = w if w.y * .8 + w.z * .6 > 0 else -w; return w.normalized() if k < m_ - 1 else Vector((w.x, 0, w.z)).normalized()
            NN = [[nor(i, k) for k in range(m_)] for i in range(n_)]
            for sd in (1, -1):
                f = lambda v: (v.x, v.y * sd, v.z)
                for i in range(n_ - 1):
                    for k in range(m_ - 1): ids = ((i, k), (i + 1, k), (i + 1, k + 1), (i, k + 1)); ns = [f(NN[a_][b_]) for a_, b_ in ids]; ma([f(G[a_][b_]) for a_, b_ in ids], tuple(sum(c_) for c_ in zip(*ns)), col, ns)
                for i, d in ((0, -1), (n_ - 1, 1)):
                    for k in range(0, m_ - 1): p = [f(G[i][k]), f(G[i][k + 1]), (G[i][0].x, 0, G[i][k + 1].z), (G[i][0].x, 0, G[i][k].z)]; ma(p, (d, 0, 0), col)
        loft(st, col)
        # kabina: szyby jako ciemne szkło z odbiciami, dach w kolorze nadwozia, słupki
        t = 1.44 + hd; bx = [(-1.62, .93), (-1.02, t)] if not kombi else [(-2.0, .95), (-1.72, t + .03)]; fx = [(.12, t), (1.02, .91)]; w0, w1 = .80, .60; szk = (.012, .1, .3, 0)
        def szyba(p, n): W_, H_ = ln(sub(p[1], p[0])), ln(sub(p[3], p[0])); q('glass', p, n, szk, [(0, 0), (W_, 0), (W_, H_), (0, H_)], (W_, H_), 0)
        A_, B_, C_, D_ = bx[0], bx[1], fx[0], fx[1]
        szyba([(D_[0], -w0 + .04, D_[1]), (D_[0], w0 - .04, D_[1]), (C_[0], w1, C_[1]), (C_[0], -w1, C_[1])], (.8, 0, .6)); szyba([(A_[0], -w0 + .04, A_[1]), (A_[0], w0 - .04, A_[1]), (B_[0], w1, B_[1]), (B_[0], -w1, B_[1])], (-.8, 0, .6))
        for s in (-1, 1):
            szyba([(A_[0], s * w0, A_[1]), (D_[0], s * w0, D_[1]), (C_[0], s * w1, C_[1]), (B_[0], s * w1, B_[1])], (0, s, .35)); m0, m1 = -.42, -.38
            for (xa, za), (xb, zb), r in ((A_, B_, .055), (D_, C_, .04), ((m0, .94), (m1, t), .035)): tube('metal', [(xa, s * (w0 + .0), za), (xb, s * (w1 + .01), zb)], r, col, 5, .25)
            tube('metal', [(B_[0], s * w1, B_[1] + .005), (C_[0], s * w1, C_[1] + .005)], .04, col, 6, .25)
            box('metal', .78, .92, s * .93 - .09, s * .93 + .09, .95, 1.07, col, dens=.3); tube('metal', [(-1.0, s * (w0 + .1), .80 + hd), (-.86, s * (w0 + .1), .80 + hd)], .013, (.3, .3, .3), 4, .2)
        xs = [B_[0], B_[0] * .5 + C_[0] * .5, C_[0]]; zs = [t, t + .05, t]
        for i in (0, 1):
            for ya, yb, na, nb in ((-w1, -.3, -.6, -.2), (-.3, .3, -.2, .2), (.3, w1, .2, .6)): e = lambda y_: .035 * (1 - (y_ / w1) ** 2); ma([(xs[i], ya, zs[i] + e(ya)), (xs[i + 1], ya, zs[i + 1] + e(ya)), (xs[i + 1], yb, zs[i + 1] + e(yb)), (xs[i], yb, zs[i] + e(yb))], (0, 0, 1), col, [(0, na, 1), (0, na, 1), (0, nb, 1), (0, nb, 1)])
        for sx in (-1.32 * LG, 1.34 * LG):
            for s in (-1, 1):
                wd = .885; ps = [(sx + .385 * math.cos(k * math.pi / 7), s * (wd + .028), .33 + .385 * math.sin(k * math.pi / 7)) for k in range(8)]      # nadkole
                for k in range(3): ma([ps[k], ps[k + 1], ps[6 - k], ps[7 - k]], (0, s, 0), (.012, .012, .013))
                ma([ps[0], ps[7], (ps[7][0] + .03, ps[7][1], .2), (ps[0][0] - .03, ps[0][1], .2)], (0, s, 0), (.012, .012, .013))
                tube('metal', [(sx, s * .72, .32), (sx, s * (wd + .035), .32), (sx, s * (wd + .055), .32), (sx, s * (wd + .056), .32)], [.32, .32, .295, .20], (.022, .022, .024), 14, .25); tube('metal', [(sx, s * (wd + .04), .32), (sx, s * (wd + .045), .32), (sx, s * (wd + .07), .32)], [.215, .2, .03], (.42, .43, .45), 10, .3)
        xb, xf = st[1][0] - .012, st[9][0]
        for s in (-1, 1):
            q('glow', [(xb - .02, s * .42, .70), (xb - .02, s * .70, .70), (xb + .04, s * .77, .86), (xb - .02, s * .42, .86)], (-1, 0, .1), (1, .05, .03, .5 if swiatla else .035), dens=0); q('glow', [(xf + .045, s * .36, .55), (xf - .02, s * .68, .56), (xf - .10, s * .69, .655), (xf - .02, s * .36, .645)], (1, 0, .4), (.9, .95, 1, .9 if swiatla else .035), dens=0)
        box('metal', xf + .035, xf + .062, -.34, .34, .42, .56, (.02, .02, .022), 'l', dens=.4); box('metal', st[0][0] - .02, st[0][0], -.72, .72, .34, .46, (.03, .03, .032), 'r', dens=.3)
        for xx, n_ in ((st[0][0] - .012, -1), (xf + .066, 1)): zz = .56 if n_ < 0 else .36; q('plaster', [(xx, -.26, zz), (xx, .26, zz), (xx, .26, zz + .11), (xx, -.26, zz + .11)], (n_, 0, 0), (1.5, 1.5, 1.45), dens=.4)
def lawka(x, y, z, a, c=(.32, .14, .09)):
    with ramka(x, y, z, a), czesc('lawka', (.22, -.9, 0), (.22, .9, 0), .9, w=.5):
        for k in range(3): box('deck', .05 + k * .15, .17 + k * .15, -.9, .9, .43, .47, (2.2, 1.2, .8), dens=.5)
        for k in range(2): box('deck', -.02, .02, -.9, .9, .6 + k * .16, .73 + k * .16, (2.2, 1.2, .8), dens=.5)
        for yy in (-.7, .7): box('plaster', 0, .46, yy - .16, yy + .16, 0, .42, (1.3, 1.3, 1.28), dens=.5); box('metal', -.05, -.01, yy - .03, yy + .03, .4, .92, (.05, .05, .055), dens=.3)
def slupek(x, y, z):
  with czesc('slupek', (x, y, z), h=.98): tube('metal', [(x, y, z), (x, y, z + .12), (x, y, z + .16), (x, y, z + .72), (x, y, z + .8), (x, y, z + .92), (x, y, z + .98)], [.11, .1, .06, .05, .08, .06, .01], (.04, .04, .045), 7, .35)
def zakretas(x, y, z, s=1, c=(.045, .045, .05), n=9): return [(x + s * (.55 - .55 * math.cos(t)), y, z + .6 * math.sin(t)) for t in [math.pi * k / (n - 1) for k in range(n)]]
def latarnia(x, y, z, a, h=5, ramiona=2, rgb=(1, .78, .5), moc=230, kwiaty=False):
    """żeliwna latarnia z rynku: trzon z profilem, zawijane ramiona, klosze"""
    c = (.045, .045, .05)
    with ramka(x, y, z, a), czesc('lampa', h=h + .5, sw=(1.1 if ramiona == 1 else 0, 0, h - .6)):
        tube('metal', [(0, 0, -.2), (0, 0, .15), (0, 0, .5), (0, 0, .62), (0, 0, .7), (0, 0, 1.3), (0, 0, 1.4), (0, 0, 1.5), (0, 0, h - .9), (0, 0, h + .35)], [.19, .19, .12, .16, .09, .08, .11, .06, .045, .03], c, 8, .4)
        for s in ((1, -1) if ramiona == 2 else (1,)):
            p = zakretas(0, 0, h - .1, s); tube('metal', p, .024, c, 5, .2); tube('metal', [(s * .1, 0, h - .7), (s * .3, 0, h - .45), (s * .38, 0, h - .1), (s * .22, 0, h + .05), (s * .14, 0, h - .1)], .014, c, 4, .15)
            X = s * 1.1; tube('metal', [(X, 0, h - .06), (X, 0, h - .16), (X, 0, h - .32), (X, 0, h - .36), (X, 0, h - .37)], [.05, .11, .15, .3, .27], c, 10, .3); tube('glow', [(X, 0, h - .37), (X, 0, h - .47), (X, 0, h - .6), (X, 0, h - .68)], [.13, .15, .10, .01], rgb + (1.3,), 8, 0); light((X, 0, h - .75), None, .16, .16, rgb, moc * 5)
        if kwiaty:
            for sx in (-1, 1): tube('metal', [(sx * .28, 0, 2.2), (sx * .28, 0, 2.42)], [.12, .2], (.1, .07, .05), 8, .3); listki(sx * .28 - .2, sx * .28 + .2, -.22, .22, 2.28, 2.62, [(2.8, .14, .3), (3, .4, .8), (.5, .9, .4), (.45, .8, .35)], 34, .1)
def klon(x, y, z, r=1.5, h=2.3, lampki=(1, .72, .4)):
    """kulisty klon z rynku zimą: gęsta kula gałązek i girlanda"""
    with ramka(x, y, z, R.uniform(0, 6)):
        c = (.24, .15, .12); tube('metal', [(0, 0, -.1), (0, 0, 1.2), (0, 0, h)], [.09, .07, .08], c, 6, .4)
        for i in range(34):
            t = i * 2.4; u = -.35 + 1.3 * i / 33; cu = math.sqrt(max(0, 1 - min(1, u) ** 2)); e = (r * cu * math.cos(t), r * cu * math.sin(t), h + .75 * r + r * .8 * min(u, 1)); m = tuple(p * .5 + q_ * .5 for p, q_ in zip((0, 0, h + .25), e)); tube('metal', [(0, 0, h - .1), (m[0] * 1.05, m[1] * 1.05, m[2] - .06), e], [.03, .017, .007], c, 3, .12)
            for g in (-.55, .5): f = (e[0] * math.cos(g) - e[1] * math.sin(g), e[0] * math.sin(g) + e[1] * math.cos(g), e[2] + R.uniform(-.2, .3)); tube('metal', [m, tuple(.35 * a_ + .65 * b_ for a_, b_ in zip(m, f))], [.012, .006], c, 3, .1)
            if lampki and i % 2: 
                for k in (.6, .85, 1): p = tuple(a_ + (b_ - a_) * k for a_, b_ in zip((0, 0, h), e)); tube('glow', [(p[0], p[1], p[2] - .03), (p[0], p[1], p[2] + .03)], .028, lampki + (1.2,), 4, 0)
        kl = [(.10, .175, .045), (.12, .19, .05), (.085, .15, .04)] if R.random() < .8 else ZLOTE
        for i in range(46): t = i * 2.4; u = -.55 + 1.5 * (i + .5) / 46; cu = math.sqrt(max(.02, 1 - min(1, u) ** 2)); w = (cu * math.cos(t), cu * math.sin(t), min(1, u)); kepa((r * .86 * w[0], r * .86 * w[1], h + .75 * r + r * .72 * w[2]), r * .36 * R.uniform(.85, 1.15), w, tuple(v * (.75 + .3 * u) for v in R.choice(kl)))
        if lampki: light((0, 0, h + r * .7), None, .7, .7, lampki, 130)
        tube('plaster', [(0, 0, -.05), (0, 0, .16)], .75, (.8, .8, .78), 14, .35); n = 14; p = [(.75 * math.cos(2 * math.pi * k / n), .75 * math.sin(2 * math.pi * k / n), .16) for k in range(n)]
        for k in range(n // 2 - 1): q('grass', [p[k], p[k + 1], p[n - 2 - k], p[n - 1 - k]], (0, 0, 1), dens=.3)
def zegar(y, z, r, x=None, jasno=.10):
    """tarcza zegara na ścianie x = SW: cyfry jako kreski, wskazówki"""
    x = SW - .06 if x is None else x; n = 20; p = [(x, y + r * math.cos(2 * math.pi * k / n), z + r * math.sin(2 * math.pi * k / n)) for k in range(n)]
    for k in range(n // 2 - 1): q('glow', [p[k], p[k + 1], p[n - 2 - k], p[n - 1 - k]], (-1, 0, 0), (1, .95, .82, jasno), dens=0)
    def kr(a, r0, r1, w, xx): d = (math.sin(a), math.cos(a)); e = (-d[1] * w, d[0] * w); q('metal', [(xx, y - d[0] * r0 + e[0], z + d[1] * r0 + e[1]), (xx, y - d[0] * r0 - e[0], z + d[1] * r0 - e[1]), (xx, y - d[0] * r1 - e[0], z + d[1] * r1 - e[1]), (xx, y - d[0] * r1 + e[0], z + d[1] * r1 + e[1])], (-1, 0, 0), (.02, .02, .025), dens=.3)
    for k in range(12): kr(k * math.pi / 6, r * .72, r * .92, r * (.045 if k % 3 else .07), x - .015)
    kr(math.radians(305), -.1 * r, r * .5, r * .05, x - .03); kr(math.radians(60), -.14 * r, r * .74, r * .035, x - .04)
    tube('plaster', [(x + .05, y + (r + .03) * math.cos(t), z + (r + .03) * math.sin(t)) for t in [2 * math.pi * k / 18 for k in range(19)]], r * .06, (1, .98, .92), 4, .3)
def rura(mat, x, y, z0, z1, r, col, n=14, dens=.45):
    z = z0
    while z < z1 - .01: z2 = min(z + 4, z1); L = 2 * math.pi * r; p = [(x + r * math.cos(2 * math.pi * k / n), y + r * math.sin(2 * math.pi * k / n)) for k in range(n + 1)]; m = [(math.cos(2 * math.pi * k / n), math.sin(2 * math.pi * k / n), 0) for k in range(n + 1)]; [q(mat, [p[k] + (z,), p[k + 1] + (z,), p[k + 1] + (z2,), p[k] + (z2,)], m[k], col, uv=[(L * k / n / 2, z / 2), (L * (k + 1) / n / 2, z / 2), (L * (k + 1) / n / 2, z2 / 2), (L * k / n / 2, z2 / 2)], dens=dens, ns=[m[k], m[k + 1], m[k + 1], m[k]]) for k in range(n)]; z = z2
