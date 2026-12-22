"""Buduje ulicę, wypala światło w Cycles i zapisuje dane gry.
Użycie: python scene.py <web/assets> <folder roboczy> [--preview] [--spp N]
Układ: Blender (Z w górę), ulica wzdłuż +Y, jezdnia |x|<4.5, chodnik do 7.5."""
import sys, json, math, random, time, numpy as np, bpy
from pathlib import Path
from mathutils import Vector
A, WORK = Path(sys.argv[1]), Path(sys.argv[2]); PREVIEW = '--preview' in sys.argv
SPP = int(sys.argv[sys.argv.index('--spp') + 1]) if '--spp' in sys.argv else 192
R = random.Random(11); L0, L1 = -14, 124; RW, SW = 4.5, 7.5
MATS = ['asphalt', 'paving', 'plaster', 'brick', 'metal', 'glow', 'glass', 'sign', 'tower']
TILE = dict(asphalt=4, paving=2, plaster=4, brick=2, metal=2)
LIT = MATS[:5]
SIGNS = json.load(open(A / 'signs.json'))
Q = []       # (mat, pts[4], n, uv[4], col, size, dens)
LIGHTS = []  # (pos, dir, sx, sy, rgb, power)
def sub(a, b): return (a[0]-b[0], a[1]-b[1], a[2]-b[2])
def crs(a, b): return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
def dot(a, b): return sum(p*q for p, q in zip(a, b))
def ln(a): return math.sqrt(dot(a, a))
def q(mat, p, n=None, col=(1, 1, 1, 1), uv=None, size=(0, 0), dens=1.0, ns=None):
    p = [tuple(k) for k in p]; c = crs(sub(p[1], p[0]), sub(p[3], p[0]))
    if ln(c) < 1e-9: c = crs(sub(p[2], p[1]), sub(p[0], p[1])); c = tuple(-k for k in c) if ln(c) else (0, 0, 1)
    if n and dot(c, n) < 0:
        p = [p[1], p[0], p[3], p[2]]; uv = [uv[1], uv[0], uv[3], uv[2]] if uv else None; ns = [ns[1], ns[0], ns[3], ns[2]] if ns else None; c = tuple(-k for k in c)
    l = ln(c); c = tuple(k / l for k in c)
    if uv is None:
        t = TILE.get(mat, 1); a = max(range(3), key=lambda i: abs(c[i]))
        uv = [((k[1], k[2]) if a == 0 else (k[0], k[2]) if a == 1 else (k[0], k[1])) for k in p]; uv = [(u / t, v / t) for u, v in uv]
    Q.append((mat, p, ns or [c] * 4, uv, tuple(col) + ((1,) if len(col) == 3 else ()), size, dens))
def box(mat, x0, x1, y0, y1, z0, z1, col=(1, 1, 1), skip='', dens=1.0):
    if x0 > x1: x0, x1 = x1, x0
    f = {'l': ([(x0,y0,z0),(x0,y1,z0),(x0,y1,z1),(x0,y0,z1)], (-1,0,0)), 'r': ([(x1,y0,z0),(x1,y1,z0),(x1,y1,z1),(x1,y0,z1)], (1,0,0)),
         'f': ([(x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1)], (0,-1,0)), 'b': ([(x0,y1,z0),(x1,y1,z0),(x1,y1,z1),(x0,y1,z1)], (0,1,0)),
         'd': ([(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0)], (0,0,-1)), 'u': ([(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)], (0,0,1))}
    for k, (p, n) in f.items():
        if k not in skip: q(mat, p, n, col, dens=dens)
def tube(mat, pts, r, col=(1, 1, 1), n=7, dens=.5):
    rings = []
    for i, p in enumerate(pts):
        d = Vector(pts[min(i + 1, len(pts) - 1)]) - Vector(pts[max(i - 1, 0)]); d.normalize()
        a = d.orthogonal().normalized() if abs(d.z) > .9 else d.cross(Vector((0, 0, 1))).normalized(); b = d.cross(a)
        rr = r[i] if isinstance(r, (list, tuple)) else r
        rings.append([(tuple(Vector(p) + (a * math.cos(t) + b * math.sin(t)) * rr), tuple(a * math.cos(t) + b * math.sin(t))) for t in [2 * math.pi * k / n for k in range(n)]])
    for A_, B_ in zip(rings, rings[1:]):
        for k in range(n):
            j = (k + 1) % n; m = Vector(A_[k][1]) + Vector(A_[j][1])
            q(mat, [A_[k][0], A_[j][0], B_[j][0], B_[k][0]], m, col, dens=dens, ns=[A_[k][1], A_[j][1], B_[j][1], B_[k][1]])
def light(p, d, sx, sy, rgb, pw): LIGHTS.append((p, d, sx, sy, rgb, pw))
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
    m = [(a + b) / 2 for a, b in zip(p0, p1)]; L = ln(sub(p1, p0)); LIGHTS.append((m, d, L, .06, tuple(k ** 1.6 for k in rgb), 26 * L * pw, sub(p1, p0)))

SHOPH = 3.7; FH = 3.05
def window(s, y0, y1, z0, z1, wy0, wy1, wz0, wz1, mat, tint, shop=False, lit=1.0, room=0, warm=.5, dep=.24):
    X = s * SW; n = (-s, 0, 0)
    def w(a, b, c, d_, x=X, m=mat, t=tint, **k): q(m, [(x, a, c), (x, b, c), (x, b, d_), (x, a, d_)], n, t, **k)
    w(y0, wy0, z0, z1); w(wy1, y1, z0, z1); w(wy0, wy1, wz1, z1)
    if wz0 > z0 + .02: w(wy0, wy1, z0, wz0)
    XI = s * (SW + dep)
    q(mat, [(X, wy0, wz0), (XI, wy0, wz0), (XI, wy0, wz1), (X, wy0, wz1)], (0, 1, 0), tint, dens=.8); q(mat, [(X, wy1, wz0), (XI, wy1, wz0), (XI, wy1, wz1), (X, wy1, wz1)], (0, -1, 0), tint, dens=.8)
    q(mat, [(X, wy0, wz1), (XI, wy0, wz1), (XI, wy1, wz1), (X, wy1, wz1)], (0, 0, -1), tint, dens=.8); q(mat, [(X, wy0, wz0), (XI, wy0, wz0), (XI, wy1, wz0), (X, wy1, wz0)], (0, 0, 1), tint, dens=.8)
    W, H = wy1 - wy0, wz1 - wz0; xg = s * (SW + dep - .03)
    ya, yb = (wy1, wy0) if s < 0 else (wy0, wy1)
    q('glass', [(xg, wy0, wz0), (xg, wy1, wz0), (xg, wy1, wz1), (xg, wy0, wz1)], n, (lit, (room + .5) / 8, warm, 1 if shop else 0), [(0, 0), (W, 0), (W, H), (0, H)], (W, H), 0)
    fc = (.1, .1, .11) if shop else R.choice([(.55, .52, .46), (.16, .12, .09), (.3, .32, .33)]); f = .05 if not shop else .06; xo = s * (SW + dep - .1)
    for a, b, c, d_ in ((wy0, wy0 + f, wz0, wz1), (wy1 - f, wy1, wz0, wz1), (wy0, wy1, wz1 - f, wz1), (wy0, wy1, wz0, wz0 + f), ((wy0 + wy1) / 2 - f / 2, (wy0 + wy1) / 2 + f / 2, wz0, wz1)): box('metal', xo, xg, a, b, c, d_, fc, 'l' if s > 0 and False else '', dens=.45)
    if not shop:
        box(mat, s * (SW - .1), X, wy0 - .08, wy1 + .08, wz0 - .09, wz0, tuple(min(1, k * 1.15) for k in tint), dens=.6)
    elif lit > .25:
        c = (1, .62 + .2 * (1 - warm), .3 + .5 * (1 - warm)); light((s * (SW - .06), (wy0 + wy1) / 2, (wz0 + wz1) / 2), (-s, 0, -.35), W * .9, H * .85, c, W * H * 17 * lit)
HI = [8, 9, 10, 11, 12, 13, 14, 15]; VI = [1, 2, 3, 4, 5, 6, 7]; hk = vk = 0
NEON = [(0.05, .85, 1), (1, .08, .45), (.55, .12, 1), (1, .3, .05), (.1, 1, .55)]
def building(s, y0, y1, fl, mat, tint, first=False):
    global hk, vk
    W = y1 - y0; top = SHOPH + fl * FH; X = s * SW
    # parter: witryny
    n = max(2, round(W / 3.4)); b = W / n; doorbay = R.randrange(n)
    for i in range(n):
        a, c = y0 + i * b, y0 + (i + 1) * b
        if R.random() < .2 and n > 2:    # zamknięta roleta
            window(s, a, c, 0, SHOPH, a + .25, c - .25, .12, 2.75, mat, tint, True, 0, 0)
            for k in range(13): box('metal', s * (SW + .04), s * (SW + .1), a + .27, c - .27, .13 + k * .2, .13 + k * .2 + .17, R.choice([(.34, .4, .42)] * 5 + [(.4, .3, .22)]), 'lb' if s > 0 and False else '', dens=.6)
        else: window(s, a, c, 0, SHOPH, a + .25, c - .25, .12 if i == doorbay else .5, 2.75, mat, tint, True, R.uniform(.6, 1.25), R.randrange(5), R.random())
    sw = min(W * .62, 6.2); sign_h(s, (y0 + y1) / 2, 2.98, sw if sw / 3.37 < 1.5 else 4.6, HI[hk % 8]); hk += 1
    k = R.random()
    if k < .45: eave(s, y0 + .1, y1 - .1, 4.35 if sw / 3.37 > .7 else SHOPH, 1.25, R.choice([(.1, .22, .2), (.28, .07, .05), (.13, .14, .17)]))
    else: box(mat, s * (SW - .16), X, y0, y1, 4.55, 4.8, tuple(k * .9 for k in tint))
    # piętra
    m = max(2, round(W / 2.9)); b = W / m; style = R.random()
    for f in range(fl):
        z0 = SHOPH + f * FH; z1 = z0 + FH
        for i in range(m):
            a, c = y0 + i * b, y0 + (i + 1) * b; ww = min(1.5, b - .9); mid = (a + c) / 2; lo = z0 + (.95 if f else 1.35)
            on = R.random(); lit = 0.02 if on < .45 else R.uniform(.25, .9)
            window(s, a, c, z0, z1, mid - ww / 2, mid + ww / 2, lo, z0 + 2.55, mat, tint, False, lit, 5 + R.randrange(3), R.choice([.95, .8, .7, .1]))
            r_ = R.random()
            if r_ < .3: ac(s, mid + R.choice((-.1, .1)), lo - .78 if f else lo - .8)
            elif r_ < .48 and f:   # balkon
                d = .85; ya, yb = mid - ww / 2 - .3, mid + ww / 2 + .3; box('plaster', s * (SW - d), X, ya, yb, z0 + .1, z0 + .22, (.6, .6, .6), dens=.7)
                for zz in (z0 + .65, z0 + 1.1):
                    box('metal', s * (SW - d), s * (SW - d + .04), ya, yb, zz, zz + .04, (.12, .12, .12), dens=.3)
                    for yy in (ya, yb - .04): box('metal', s * (SW - d), X, yy, yy + .04, zz, zz + .04, (.12, .12, .12), dens=.3)
                g = ya
                while g < yb: box('metal', s * (SW - d + .01), s * (SW - d + .03), g, g + .02, z0 + .2, z0 + 1.1, (.12, .12, .12), 'ud', dens=.25); g += .16
                if R.random() < .6: # pranie
                    g = ya + .15
                    while g < yb - .4: hh = R.uniform(.4, .8); q('metal', [(s * (SW - d - .06), g, z0 + 2.1 - hh), (s * (SW - d - .06), g + .34, z0 + 2.1 - hh), (s * (SW - d - .06), g + .34, z0 + 2.1), (s * (SW - d - .06), g, z0 + 2.1)], (-s, 0, 0), R.choice([(.8, .8, .78), (.6, .15, .13), (.15, .25, .5), (.75, .6, .2)]), dens=.6); g += .42
                    tube('metal', [(s * (SW - d - .06), ya, z0 + 2.1), (s * (SW - d - .06), yb, z0 + 2.1)], .01, (.5, .5, .5), 4, .2)
        if f and R.random() < .5: box(mat, s * (SW - .07), X, y0, y1, z0 - .07, z0 + .07, tuple(k * .85 for k in tint), dens=.6)
    # boki, dach, gzyms
    XB = s * (SW + 9)
    for yy, nn in ((y0, -1), (y1, 1)): 
        zz = 0
        while zz < top + .6: z2 = min(zz + 4, top + .6); q(mat, [(X, yy, zz), (XB, yy, zz), (XB, yy, z2), (X, yy, z2)], (0, nn, 0), tint, dens=.35); zz = z2
    q('plaster', [(X, y0, top + .1), (XB, y0, top + .1), (XB, y1, top + .1), (X, y1, top + .1)], (0, 0, 1), (.3, .3, .3), dens=.15)
    box(mat, s * (SW - .22), s * (SW + .15), y0, y1, top - .1, top + .16, tuple(k * .9 for k in tint)); box(mat, X, s * (SW + .15), y0, y1, top + .16, top + .6, tint, dens=.5)
    if R.random() < .4: eave(s, y0, y1, top + .45, 1.0, (.1, .2, .19))
    if R.random() < .7: c = R.choice(NEON); strip((s * (SW - .27), y0 + .2, top - .2), (s * (SW - .27), y1 - .2, top - .2), c, .8, d=(-s, 0, -.6))
    if R.random() < .55: c = R.choice(NEON); strip((s * (SW - .06), y0 + .08, 5.2), (s * (SW - .06), y0 + .08, top - .5), c, .7, d=(-s, 0, 0))
    # rury, rynny, skrzynki, antena, zbiornik
    for yy in (y0 + .22, y1 - .3): tube('metal', [(s * (SW - .1), yy, .1), (s * (SW - .1), yy, top)], .055, R.choice([(.3, .3, .3), (.45, .3, .2)]), 6, .5)
    for _ in range(int(W / 4)):
        yy, zz = R.uniform(y0 + .8, y1 - .8), SHOPH + .25 + FH * R.randrange(fl) ; box('metal', s * (SW - .14), X, yy, yy + .35, zz, zz + .45, (.4, .42, .4), dens=.5)
        tube('metal', [(s * (SW - .03), yy + .1, zz), (s * (SW - .03), yy + .1, zz + .45 + FH)], .014, (.08, .08, .08), 4, .2)
    if R.random() < .6:
        cy = R.uniform(y0 + 2, y1 - 2); cx = s * (SW + 2.4); tube('metal', [(cx, cy, top + .9), (cx, cy, top + 2.7), (cx, cy, top + 3.1)], [.95, .95, .05], (.4, .3, .25), 12, .5)
    for _ in range(2): yy = R.uniform(y0 + .5, y1 - .5); hh = R.uniform(1.5, 4); tube('metal', [(s * (SW + .5), yy, top), (s * (SW + .5), yy, top + hh)], .02, (.2, .2, .2), 4, .2); box('metal', s * (SW + .1), s * (SW + .9), yy - .01, yy + .01, top + hh * .8, top + hh * .8 + .02, (.2, .2, .2), dens=.2)
    # szyldy pionowe
    for yy in ([y0 + .9] if W < 11 else [y0 + .9, (y0 + y1) / 2 + .4]):
        i = 0 if first else VI[vk % 7]; w = R.uniform(.95, 1.2); h = w / SIGNS[i]['asp']; z = 4.95
        if z + h > top + 1.5: w *= (top + 1.5 - z) / h
        sign_v(s, yy, z, w, i); vk += not first; first = False

TINTS = [(.95, .78, .55), (.62, .74, .72), (.85, .6, .5), (.7, .7, .72), (.9, .86, .72), (.5, .56, .66)]
for s in (-1, 1):
    y = L0; k = 0
    while y < L1 - 6:
        W = R.choice([8.5, 10, 11.5, 13]); W = min(W, L1 - y); W = W if L1 - y - W > 6 else L1 - y
        mat = ['plaster', 'brick', 'plaster', 'plaster', 'brick'][(k + (s > 0) * 2) % 5]
        building(s, y, y + W, R.choice([2, 3, 3, 4, 5]), mat, R.choice(TINTS) if mat == 'plaster' else R.choice([(1, 1, 1), (.75, .72, .75)]), first=(k == 3 and s > 0)); y += W; k += 1

# ---------- jezdnia, chodniki ----------
for i in range(int((L1 + 30 - L0) / 3)):
    y = L0 + i * 3
    for j in range(3): x = -RW + 3 * j; q('asphalt', [(x, y, 0), (x + 3, y, 0), (x + 3, y + 3, 0), (x, y + 3, 0)], (0, 0, 1), dens=1.0)
    for s in (-1, 1):
        if y < L1: q('paving', [(s * (RW + .18), y, .14), (s * SW, y, .14), (s * SW, y + 3, .14), (s * (RW + .18), y + 3, .14)], (0, 0, 1)); box('paving', s * RW, s * (RW + .18), y + .01, y + 2.99, -.02, .15, (.95, .95, .95), 'd', dens=.8)
        else: q('paving', [(s * RW, y, .01), (s * 24, y, .01), (s * 24, y + 3, .01), (s * RW, y + 3, .01)], (0, 0, 1), dens=.4)
for yy, xx in ((6, 1.2), (33, -1.4), (62, .8), (91, -.9)):
    n = 16; p = [(xx + .36 * math.cos(2 * math.pi * k / n), yy + .36 * math.sin(2 * math.pi * k / n), .006) for k in range(n)]
    for k in range(n // 2 - 1): q('metal', [p[k], p[k + 1], p[n - 2 - k], p[n - 1 - k]], (0, 0, 1), (.28, .27, .26))

# ---------- latarnie, lampiony, kable, stragany ----------
for i, y in enumerate(range(-4, 122, 14)):
    s = 1 if i % 2 else -1; x = s * (RW + .45); c = (.6, .85, 1) if i % 3 else (1, .55, .8)
    tube('metal', [(x, y, .1), (x, y, .5), (x, y, .55), (x, y, 5.6)], [.13, .12, .07, .055], (.1, .1, .11), 8); tube('metal', [(x, y, 5.6), (x - s * .5, y, 5.95), (x - s * 1.7, y, 6.05)], .045, (.1, .1, .11), 6)
    box('metal', x - s * 1.15, x - s * 2.15, y - .13, y + .13, 6.02, 6.12, (.1, .1, .11)); q('glow', [(x - s * 1.2, y - .1, 6.015), (x - s * 2.1, y - .1, 6.015), (x - s * 2.1, y + .1, 6.015), (x - s * 1.2, y + .1, 6.015)], (0, 0, -1), c + (1.0,), dens=0)
    light((x - s * 1.65, y, 5.98), (0, 0, -1), .9, .25, c, 260)
for i, y in enumerate((3, 21, 38, 57, 74, 95, 112)):
    P = [(x, y + .5 * math.sin(i), 6.4 - 1.0 * (1 - (x / SW) ** 2)) for x in np.linspace(-SW, SW, 13)]; tube('metal', P, .012, (.05, .05, .05), 4, .2)
    for k in (2, 4, 6, 8, 10): lantern(P[k][0], P[k][1], P[k][2] - .32, l=k in (2, 6, 10))
for i in range(26):
    y, y2 = R.uniform(L0 + 4, L1 - 6), 0; y2 = y + R.uniform(-5, 5); z = R.uniform(7, 11); sag = R.uniform(.5, 1.4)
    tube('metal', [(x, y + (y2 - y) * (x / SW * .5 + .5), z - sag * (1 - (x / SW) ** 2)) for x in np.linspace(-SW, SW, 9)], .016, (.04, .04, .04), 4, .15)
def crate(x, y, z, c=(.5, .33, .18), w=.5, d=.36, h=.28):
    box('metal', x, x + w, y, y + d, z, z + h, c, dens=.7)
for s, y in ((-1, 16), (1, 29), (-1, 45), (1, 52), (-1, 70), (1, 83), (-1, 99), (1, 107)):
    x0, x1 = s * (RW + .75), s * (SW - .75); xa, xb = min(x0, x1), max(x0, x1); c = R.choice([(.6, .1, .08), (.08, .3, .4), (.65, .45, .1)])
    for px in (xa, xb):
        for py in (y, y + 2.6): tube('metal', [(px, py, .14), (px, py, 2.5)], .025, (.5, .5, .5), 5, .4)
    zi, zo = 2.75, 2.3
    for k in range(6): q('metal', [(x1, y - .2 + k * .5, zi), (x1, y + .3 + k * .5, zi), (x0 - s * .4, y + .3 + k * .5, zo), (x0 - s * .4, y - .2 + k * .5, zo)], (-s * .3, 0, 1), c if k % 2 else (.8, .78, .7), dens=.8); q('metal', [(x1, y - .2 + k * .5, zi - .02), (x1, y + .3 + k * .5, zi - .02), (x0 - s * .4, y + .3 + k * .5, zo - .02), (x0 - s * .4, y - .2 + k * .5, zo - .02)], (0, 0, -1), c if k % 2 else (.8, .78, .7), dens=.8)
    box('metal', xa + .1, xb - .1, y + .1, y + 2.5, .75, .82, (.45, .32, .2)); box('metal', xa + .2, xb - .2, y + .2, y + 2.4, .14, .74, (.25, .2, .16), 'ud', dens=.6)
    for a in range(5):
        for b_ in range(3):
            cc = R.choice([(.8, .3, .05), (.75, .08, .06), (.2, .5, .1), (.85, .65, .1), (.4, .12, .35)]); bx, by = xa + .16 + b_ * .42, y + .16 + a * .46
            box('metal', bx, bx + .36, by, by + .4, .82, .92, (.42, .28, .15), 'd', dens=.5)
            for _ in range(5): px, py = bx + R.uniform(.07, .29), by + R.uniform(.07, .33); tube('metal', [(px, py, .9), (px, py, .94), (px, py, .985), (px, py, 1.0)], [.05, .062, .045, .01], cc, 6, .35)
    for a in (y + .7, y + 1.9): tube('glow', [(s * 6, a, 2.2), (s * 6, a, 2.12), (s * 6, a, 2.04)], [.03, .06, .02], (1, .7, .3, 1.6), 7, 0); light((s * 6, a, 1.98), None, .12, .12, (1, .62, .28), 42)
for s, y in ((1, 12), (-1, 36), (1, 66), (-1, 88), (1, 118)):
    x = s * (SW - .8); box('metal', x, s * SW, y, y + 1.05, .14, 2.05, R.choice([(.7, .08, .08), (.1, .3, .6)])); c = R.choice([(.6, .9, 1), (1, .85, .6)])
    q('glow', [(x - s * .01, y + .1, .75), (x - s * .01, y + .72, .75), (x - s * .01, y + .72, 1.9), (x - s * .01, y + .1, 1.9)], (-s, 0, 0), c + (.5,), dens=0); light((x - s * .1, y + .4, 1.3), (-s, 0, 0), .6, 1.1, c, 45)
    for a in range(5): 
        for b_ in range(5): zz = .8 + a * .22; yy = y + .14 + b_ * .115; box('metal', x - s * .05, x - s * .011, yy, yy + .075, zz, zz + .16, R.choice([(.8, .1, .1), (.1, .4, .7), (.8, .6, .1), (.1, .5, .2)]), dens=.3)
for _ in range(34):
    s = R.choice((-1, 1)); y = R.uniform(-6, 120); x = s * R.uniform(SW - .75, SW - .55); x = min(x, s * SW - .05) if s > 0 else x
    z = .14
    for _ in range(R.randint(1, 3)): crate(x - .25, y, z, R.choice([(.45, .3, .17), (.1, .25, .45), (.5, .5, .48), (.55, .12, .1)])); z += .29
for y in range(-8, 122, 7):
    for s in (-1, 1): tube('metal', [(s * (RW + .4), y + 3, .14), (s * (RW + .4), y + 3, .95), (s * (RW + .4), y + 3, 1.0)], [.05, .05, .02], (.12, .12, .13), 8, .5)

# ---------- kościół w Serocku (inspiracja: ceglana, masywna wieża i schodkowy szczyt) ----------
CY = 136; br = (.95, .9, .88)
def bwall(x0, x1, y, z0, z1, n=-1, d=.55): q('brick', [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], (0, n, 0), br, dens=d)
def bbox(x0, x1, y0, y1, z0, z1, d=.55):
    z = z0
    while z < z1 - .01: z2 = min(z + 4, z1); box('brick', x0, x1, y0, y1, z, z2, br, 'ud', dens=d); z = z2
    q('brick', [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], (0, 0, 1), br, dens=.3)
bbox(-8.5, 8.5, CY + 4, CY + 30, 0, 11)
for k in range(9): w = 8.5 - k * .95; bbox(-w, w, CY + 3.7, CY + 4.5, 11 + k * 1.05, 12.05 + k * 1.05)
for k in range(-4, 5):
    if abs(k) > 1: h = 11 + (8 - abs(k) * 1.8) * 1.05 ; box('plaster', k * 1.85 - .3, k * 1.85 + .3, CY + 3.62, CY + 3.75, 9.5, max(10.5, h), (1, .97, .9), dens=.5)
bbox(-3.9, 3.9, CY - 2, CY + 5, 0, 19); bbox(-4.2, 4.2, CY - 2.3, CY + 5.3, 18.6, 19.3)
for z in (6.2, 12.4): box('plaster', -4.05, 4.05, CY - 2.15, CY + 5, z, z + .35, (1, .97, .9), dens=.5)
for z, hh in ((7.4, 3.8), (13.6, 3.8)):
    for x in (-2.3, 0, 2.3): box('plaster', x - .62, x + .62, CY - 2.06, CY - 1.99, z, z + hh, (1, .97, .9), dens=.6); q('glow', [(x - .3, CY - 2.08, z + .4), (x + .3, CY - 2.08, z + .4), (x + .3, CY - 2.08, z + hh - .5), (x - .3, CY - 2.08, z + hh - .5)], (0, -1, 0), (1, .5, .16, .16), dens=0)
box('plaster', -1.6, 1.6, CY - 2.35, CY - 1.95, 0, 4.6, (1, .97, .9)); box('metal', -1.1, 1.1, CY - 2.4, CY - 2.3, 0, 3.6, (.22, .12, .07))
tw = [(-4.2, CY - 2.3), (4.2, CY - 2.3), (4.2, CY + 5.3), (-4.2, CY + 5.3)]; ap = (0, CY + 1.5, 25.5)
for k in range(4): a, b_ = tw[k], tw[(k + 1) % 4]; q('metal', [a + (19.3,), b_ + (19.3,), ap, ap], (a[0] + b_[0], (a[1] + b_[1]) / 2 - CY - 1.5, 3), (.14, .3, .26), dens=.4)
strip((0, CY + 1.5, 25.4), (0, CY + 1.5, 28.6), (1, .85, .55), 1, .07); strip((-.85, CY + 1.5, 27.6), (.85, CY + 1.5, 27.6), (1, .85, .55), 1, .07)
for x in (-7, -3, 3, 7): light((x, CY - 5, .4), (-x * .03, .55, 1), 1, .4, (1, .58, .24), 1500)
for x in (-6, 6): light((x, CY - 1, .4), (0, .5, 1), 1, .4, (.25, .5, 1), 900)
# ławki / drzewa placu: kamienice po bokach
for s in (-1, 1): box('plaster', s * 13, s * 26, L1 + 6, L1 + 28, 0, 13, (.7, .66, .6), dens=.25)

# ---------- miasto w tle ----------
for _ in range(110):
    s = R.choice((-1, 1)); y = R.uniform(-30, 250); x = s * R.uniform(20, 95); w, d = R.uniform(8, 18), R.uniform(8, 18); h = R.uniform(16, 42) + (R.random() < .35) * R.uniform(20, 55)
    if y > 120 and abs(x) < 24: continue
    box('tower', x - w / 2, x + w / 2, y - d / 2, y + d / 2, 0, h, (R.random(), R.random(), R.random()), 'd', dens=0)
for _ in range(26):
    y = R.uniform(185, 290); x = R.uniform(-70, 70); w = R.uniform(10, 20); h = R.uniform(30, 95); box('tower', x - w / 2, x + w / 2, y, y + w, 0, h, (R.random(), R.random(), R.random()), 'd', dens=0)

print('quady', len(Q), 'światła', len(LIGHTS))
# ================= pakowanie lightmapy =================
LW, LH = 4096, 2048
def pack(density):
    it = []
    for i, k in enumerate(Q):
        if k[0] in LIT:
            w, h = ln(sub(k[1][1], k[1][0])), ln(sub(k[1][3], k[1][0])); w = max(w, ln(sub(k[1][2], k[1][3])))
            it.append((max(2, round(h * density * k[6]) + 1), max(2, round(w * density * k[6]) + 1), i))
    out = {}; x = y = 1; rh = 0
    for h, w, i in sorted(it, key=lambda t: (-max(t[0], t[1]), t[2])):
        if w > LW - 4: w = LW - 4
        if x + w + 2 > LW: x = 1; y += rh + 2; rh = 0
        if y + h + 2 > LH: return None
        out[i] = (x, y, w, h); x += w + 2; rh = max(rh, h)
    return out
lo, hi = 2, 60
for _ in range(12):
    m = (lo + hi) / 2; r = pack(m)
    if r: lo, best = m, r
    else: hi = m
print('gęstość lightmapy px/m', round(lo, 1))
# ================= siatka w Blenderze =================
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
nq = len(Q); co = np.array([k[1] for k in Q], np.float32); nrm = np.array([k[2] for k in Q], np.float32); uv0 = np.array([k[3] for k in Q], np.float32)
col = np.array([k[4] for k in Q], np.float32); mi = np.array([MATS.index(k[0]) for k in Q]); uv1 = np.zeros((nq, 4, 2), np.float32)
for i, k in enumerate(Q):
    if i in best: x, y, w, h = best[i]; uv1[i] = [((x + .5) / LW, (y + .5) / LH), ((x + w - .5) / LW, (y + .5) / LH), ((x + w - .5) / LW, (y + h - .5) / LH), ((x + .5) / LW, (y + h - .5) / LH)]
    else: uv1[i] = k[5]
me = bpy.data.meshes.new('ulica'); me.from_pydata(co.reshape(-1, 3).tolist(), [], [tuple(range(i * 4, i * 4 + 4)) for i in range(nq)])
for n, u in (('uv0', uv0), ('lm', uv1)): l = me.uv_layers.new(name=n); l.data.foreach_set('uv', u.reshape(-1))
ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); ca.data.foreach_set('color', np.repeat(col, 4, 0).reshape(-1)); me.polygons.foreach_set('material_index', mi)
ob = bpy.data.objects.new('ulica', me); sc.collection.objects.link(ob); me.uv_layers.active = me.uv_layers['lm']
img = bpy.data.images.new('lm', LW, LH, float_buffer=True, alpha=False)
def nodes(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o = t.nodes.new('ShaderNodeOutputMaterial'); return m, t, o
for n in MATS:
    m, t, o = nodes(n); N, L = t.nodes.new, t.links.new; vc = N('ShaderNodeVertexColor'); vc.layer_name = 'Col'; uvn = N('ShaderNodeUVMap'); uvn.uv_map = 'uv0'
    if n in LIT:
        bs = N('ShaderNodeBsdfPrincipled'); tx = N('ShaderNodeTexImage'); tx.image = bpy.data.images.load(str(A / f'{n}_c.webp')); L(uvn.outputs[0], tx.inputs[0])
        mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; L(tx.outputs[0], mx.inputs[6]); L(vc.outputs[0], mx.inputs[7]); L(mx.outputs[2], bs.inputs['Base Color'])
        bs.inputs['Roughness'].default_value = .16 if n in ('asphalt', 'paving') else .55; L(bs.outputs[0], o.inputs[0]); lm = N('ShaderNodeTexImage'); lm.image = img; t.nodes.active = lm
    else:
        em = N('ShaderNodeEmission'); L(em.outputs[0], o.inputs[0])
        if n == 'sign': tx = N('ShaderNodeTexImage'); tx.image = bpy.data.images.load(str(A / 'signs.webp')); mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, -1, 1); mp.inputs['Location'].default_value = (0, 1, 0); L(uvn.outputs[0], mp.inputs[0]); L(mp.outputs[0], tx.inputs[0]); L(tx.outputs[0], em.inputs[0]); em.inputs[1].default_value = 5
        elif n == 'glow': mm = N('ShaderNodeMath'); mm.operation = 'MULTIPLY'; mm.inputs[1].default_value = 9; L(vc.outputs[1], mm.inputs[0]); L(vc.outputs[0], em.inputs[0]); L(mm.outputs[0], em.inputs[1])
        elif n == 'glass': sp = N('ShaderNodeSeparateColor'); L(vc.outputs[0], sp.inputs[0]); em.inputs[0].default_value = (1, .62, .33, 1); mm = N('ShaderNodeMath'); mm.operation = 'MULTIPLY'; mm.inputs[1].default_value = .9; L(sp.outputs[0], mm.inputs[0]); L(mm.outputs[0], em.inputs[1])
        else: em.inputs[0].default_value = (.03, .04, .09, 1); em.inputs[1].default_value = .4
        m.cycles.emission_sampling = 'NONE'
    me.materials.append(m)
for l in LIGHTS:
    p, d, sx, sy, c, pw = l[:6]
    if d is None: ld = bpy.data.lights.new('p', 'POINT'); ld.shadow_soft_size = sx
    else: ld = bpy.data.lights.new('a', 'AREA'); ld.shape = 'RECTANGLE'; ld.size = max(sx, .02); ld.size_y = max(sy, .02)
    ld.color = [k / max(c) for k in c]; ld.energy = pw * .6 * (max(c) ** .35 if d and len(l) == 6 else 1); o = bpy.data.objects.new('l', ld); o.location = p; sc.collection.objects.link(o)
    if d is not None:
        z = -Vector(d).normalized()
        if len(l) > 6: x = Vector(l[6]).normalized(); z = (z - x * z.dot(x)).normalized() if (z - x * z.dot(x)).length > .01 else x.orthogonal().normalized()
        else: up = Vector((0, 0, 1)) if abs(z.z) < .95 else Vector((0, 1, 0)); x = up.cross(z).normalized()
        y = z.cross(x); o.matrix_world = __import__('mathutils').Matrix([[x.x, y.x, z.x, p[0]], [x.y, y.y, z.y, p[1]], [x.z, y.z, z.z, p[2]], [0, 0, 0, 1]])
    o.visible_camera = False; o.visible_glossy = False
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.16, .2, .42, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .10
sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.device = 'CPU'; cy.max_bounces = 4; cy.diffuse_bounces = 3; cy.glossy_bounces = 2; cy.sample_clamp_indirect = 4; cy.use_light_tree = True; cy.caustics_reflective = False
sc.view_settings.view_transform = 'AgX'
def cam(y, x=0, z=2.3, look=(0, 60, 2.6), lens=26):
    c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); sc.collection.objects.link(o); o.location = (x, y, z); c.lens = lens; o.rotation_euler = (Vector(look) - o.location).to_track_quat('-Z', 'Y').to_euler(); sc.camera = o; return c
def render(path, w_, h_, s): sc.render.resolution_x, sc.render.resolution_y = w_, h_; cy.samples = s; cy.use_denoising = True; sc.render.filepath = str(path); t = time.time(); bpy.ops.render.render(write_still=True); print('render', path, round(time.time() - t), 's', flush=True)
if PREVIEW: cam(-6); render(WORK / 'prev.png', 960, 540, 48); cam(40, 1.5, 2, (-3, 70, 5)); render(WORK / 'prev2.png', 960, 540, 48); sys.exit()
# ================= eksport =================
ys = [0, 24, 48, 72, 96, 120]
hdr = []; blob = b''
for i, n in enumerate(MATS):
    k = np.where(mi == i)[0]
    P, NN, U0, U1, C = co[k].reshape(-1, 3), nrm[k].reshape(-1, 3), uv0[k].reshape(-1, 2), uv1[k].reshape(-1, 2), np.repeat(col[k], 4, 0)
    P = P[:, [0, 2, 1]] * [1, 1, -1]; NN = NN[:, [0, 2, 1]] * [1, 1, -1]         # do układu Y w górę
    parts = [P.astype('<f4'), U0.astype('<f4'), U1.astype('<f4'), (np.clip(NN, -1, 1) * 127).round().astype('i1'), (np.clip(C / 2, 0, 1) * 255).round().astype('u1')]
    hdr.append(dict(mat=n, quads=len(k), offset=len(blob))); blob += parts[0].tobytes() + parts[1].tobytes() + parts[2].tobytes() + parts[3].tobytes() + b'\0' * (-parts[3].nbytes % 4) + parts[4].tobytes()
json.dump([__import__('base64').b64encode(blob).decode()], open(A / 'street-mesh.json', 'w')); json.dump(dict(parts=hdr, env=ys, church=CY), open(A / 'street.json', 'w')); print('street.bin', len(blob) // 1024, 'KB', flush=True)
if '--geom' in sys.argv: sys.exit()
if '--unreal' in sys.argv:       # ta sama scena do porównania w Unrealu
    U = Path(sys.argv[sys.argv.index('--unreal') + 1]); U.mkdir(parents=True, exist_ok=True)
    me.attributes.active_color = me.color_attributes['Col']; me.color_attributes.render_color_index = me.color_attributes.active_color_index
    bpy.ops.mesh.primitive_cube_add(size=.1, location=(10, 20, 30)); mk = bpy.context.object; mk.name = mk.data.name = 'znacznik'; bpy.ops.object.transform_apply()
    for o, f in ((ob, 'ulica'), (mk, 'znacznik')):
        for k in sc.objects: k.select_set(k == o)
        bpy.ops.export_scene.gltf(filepath=str(U / f'{f}.glb'), use_selection=True, export_materials='PLACEHOLDER', export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_animations=False)
    json.dump([dict(p=list(l[0]), d=list(l[1]) if l[1] is not None else None, sx=l[2], sy=l[3], rgb=[k / max(l[4]) for k in l[4]], w=l[5] * .6 * (max(l[4]) ** .35 if l[1] is not None and len(l) == 6 else 1), axis=list(l[6]) if len(l) > 6 else None) for l in LIGHTS], open(U / 'swiatla.json', 'w'))
    print('unreal ok'); sys.exit()
# ================= wypalanie =================
for o in sc.objects: o.select_set(o == ob)
bpy.context.view_layer.objects.active = ob; cy.samples = SPP; sc.render.bake.margin = 2; t = time.time()
bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, margin=2, use_clear=True); print('bake', round(time.time() - t), 's', flush=True)
a = np.empty(LW * LH * 4, np.float32); img.pixels.foreach_get(a); a = a.reshape(LH, LW, 4)[..., :3]; np.save(WORK / 'lm.npy', a); print('lm p50/p95/p99/max', [round(float(np.percentile(a.max(-1), k)), 3) for k in (50, 95, 99, 100)])
# ================= sondy odbić =================
sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_depth = '16'
for k, y in enumerate(ys):
    c = cam(y, 0, 1.6, (0, y + 10, 1.6)); c.type = 'PANO'; c.panorama_type = 'EQUIRECTANGULAR'; render(WORK / f'env{k}.exr', 512, 256, 64)
    im = bpy.data.images.load(str(WORK / f'env{k}.exr')); e = np.empty(512 * 256 * 4, np.float32); im.pixels.foreach_get(e); np.save(WORK / f'env{k}.npy', e.reshape(256, 512, 4)[..., :3])
