"""Trójkołowiec i Łatka (umaszczenie według zdjęć prawdziwej Łatki). Użycie: python rider.py <fonty> <web/assets> <roboczy>
Przód pojazdu: +Y, Z w górę. Węzły mają własne osie obrotu."""
import sys, json, math, numpy as np, bpy
from pathlib import Path
from mathutils import Vector, Matrix
from skimage.measure import marching_cubes
FONTS, A, WORK = map(Path, sys.argv[1:4]); rng = np.random.default_rng(4)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
MATS = ['paint', 'chrome', 'rubber', 'leather', 'fur', 'cloth', 'glow']; NODES = {}
def obj(node, mat, me, color=None):
    """color: krotka albo tablica na wierzchołki"""
    o = bpy.data.objects.new(f'{node}_{mat}', me); sc.collection.objects.link(o); o['node'] = node; o['mat'] = mat
    c = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); n = len(me.vertices); arr = np.ones((n, 4), np.float32); arr[:, :3] = color if color is not None else 1
    c.data.foreach_set('color', arr.reshape(-1)); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); return o
def bm(node, mat, col, fn, bevel=0, seg=3, sub=0):
    fn(); o = bpy.context.object; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    if bevel: m = o.modifiers.new('b', 'BEVEL'); m.width = bevel; m.segments = seg; m.limit_method = 'ANGLE'; m.harden_normals = False
    if sub: o.modifiers.new('s', 'SUBSURF').levels = sub
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); return obj(node, mat, me, col)
O = bpy.ops.mesh
def cube(node, mat, col, c, s, b=.01, rot=(0, 0, 0)): return bm(node, mat, col, lambda: O.primitive_cube_add(size=1, location=c, scale=s, rotation=rot), b)
def cyl(node, mat, col, a, b, r, bev=.004, n=20, r2=None):
    d = Vector(b) - Vector(a); return bm(node, mat, col, lambda: O.primitive_cone_add(vertices=n, radius1=r, radius2=r2 if r2 is not None else r, depth=d.length, location=(Vector(a) + Vector(b)) / 2, rotation=d.to_track_quat('Z', 'Y').to_euler()), bev, 2)
def torus(node, mat, col, c, R, r, axis='X', M=40, m=12): return bm(node, mat, col, lambda: O.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=M, minor_segments=m, location=c, rotation=(0, math.pi / 2, 0) if axis == 'X' else (0, 0, 0)))
def path(node, mat, col, pts, r, n=10):
    cu = bpy.data.curves.new('c', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 3; cu.use_fill_caps = True; sp = cu.splines.new('NURBS'); sp.points.add(len(pts) - 1); sp.use_endpoint_u = True; sp.order_u = 3; sp.resolution_u = n
    for p, q in zip(sp.points, pts): p.co = (*q, 1)
    o = bpy.data.objects.new('c', cu); sc.collection.objects.link(o); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); return obj(node, mat, me, col)
# ---- SDF ----
def grid(lo, hi, h):
    ax = [np.arange(a, b, h) for a, b in zip(lo, hi)]; return np.stack(np.meshgrid(*ax, indexing='ij'), -1).astype(np.float32)
def cone(P, a, b, ra, rb, sq=(1, 1, 1)):
    a, b = np.array(a, np.float32), np.array(b, np.float32); sq = np.array(sq, np.float32); p, d = (P - a) / sq, (b - a) / sq
    t = np.clip((p @ d) / max(d @ d, 1e-9), 0, 1); return np.linalg.norm(p - t[..., None] * d, axis=-1) - (ra + (rb - ra) * t)
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def mesh_sdf(node, mat, f, lo, h, color, ratio=.5):
    v, t, _, _ = marching_cubes(f, 0, spacing=(h, h, h)); v = v + np.array(lo); me = bpy.data.meshes.new(node); me.from_pydata(v.tolist(), [], t.tolist())
    o = bpy.data.objects.new('t', me); sc.collection.objects.link(o); s = o.modifiers.new('s', 'SMOOTH'); s.iterations = 4; s.factor = .5
    if ratio < 1: d = o.modifiers.new('d', 'DECIMATE'); d.ratio = ratio
    me2 = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); vv = np.empty(len(me2.vertices) * 3, np.float32); me2.vertices.foreach_get('co', vv); vv = vv.reshape(-1, 3)
    return obj(node, mat, me2, color(vv) if callable(color) else color)

RED, BLK, CHR, GUN = (.55, .012, .02), (.02, .02, .022), (.8, .8, .82), (.16, .165, .18)
CY, HOT = (.05, .8, 1), (1, .02, .03)
# ---- nadwozie: gładka, lakierowana skorupa ----
lo, h = (-.62, -1.05, .22), .011; P = grid(lo, (.62, .95, 1.2), h)
S_ = P.copy(); S_[..., 0] = np.abs(S_[..., 0])
f = cone(S_, (0, .5, .88), (0, .12, .84), .10, .15, (1, 1, .85))                       # zbiornik
f = smin(f, cone(S_, (0, .1, .74), (0, -.35, .62), .13, .16, (1, 1, .7)), .1)           # rama
f = smin(f, cone(S_, (0, -.5, .72), (0, -.82, .80), .19, .10, (1.25, 1, .6)), .12)      # zadupek
f = smin(f, cone(S_, (.36, -.42, .66), (.5, -.80, .74), .10, .05, (1.35, 1.3, .62)), .13)  # błotniki
f = smin(f, cone(S_, (.40, -.60, .72), (.60, -.60, .70), .07, .06, (1, 3.2, .55)), .08)
f = smin(f, cone(S_, (.17, .35, .55), (.2, -.2, .45), .05, .07, (.8, 1, 1.3)), .09)      # owiewki boczne
f = -smin(-f, np.linalg.norm((S_ - np.array([.54, -.6, .34])) * [.0, 1, 1], axis=-1) - .395 + np.where(S_[..., 0] < .37, 9, 0), .02)
f = -smin(-f, np.linalg.norm((S_ - np.array([0, -.14, 1.02])) * [.5, .8, 1], axis=-1) - .20, .04)   # siedzisko
def cbody(v): c = np.tile(RED, (len(v), 1)); st = np.abs(v[:, 0]) < .035; c[st] = (.75, .75, .72); c[np.abs(np.abs(v[:, 0]) - .05) < .006] = (.75, .75, .72); return c
mesh_sdf('body', 'paint', f, lo, h, cbody, .45)
f2 = cone(P, (0, .02, .84), (0, -.40, .80), .13, .15, (1.15, 1, .42)); f2 = smin(f2, cone(P, (0, -.44, .84), (0, -.50, .98), .14, .13, (1.15, .4, 1)), .07); mesh_sdf('body', 'leather', f2, lo, h, (.035, .03, .03), .35)
# rama, napęd, wydechy
for s in (-1, 1):
    path('body', 'chrome', CHR, [(s * .10, .62, .86), (s * .15, .45, .5), (s * .16, .1, .32), (s * .2, -.3, .32), (s * .3, -.6, .34)], .018)
    path('body', 'chrome', (.7, .66, .6), [(s * .1, .1, .42), (s * .24, .1, .34), (s * .29, -.2, .26), (s * .27, -.7, .3), (s * .25, -.98, .36)], .036); cyl('body', 'chrome', (.7, .66, .6), (s * .255, -.86, .333), (s * .247, -1.02, .368), .05, .006); cyl('body', 'rubber', (.004,) * 3, (s * .247, -1.015, .367), (s * .2468, -1.024, .369), .042, 0)
    cube('body', 'chrome', GUN, (s * .3, .2, .37), (.17, .06, .02), .006)
    path('body', 'glow', CY + (0,) if 0 else CY, [(s * .22, .42, .4), (s * .25, 0, .27), (s * .27, -.36, .27)], .009)
    path('body', 'glow', HOT, [(s * .12, -.945, .81), (s * .3, -.93, .79), (s * .47, -.88, .755), (s * .57, -.80, .72)], .014)
    cyl('body', 'chrome', GUN, (s * .1, -.6, .34), (s * .42, -.6, .34), .035)
    path('body', 'chrome', GUN, [(s * .12, -.3, .5), (s * .35, -.55, .52)], .02)
    for k in range(9): torus('body', 'chrome', HOT if 0 else (.6, .5, .1), (s * .2, -.42 - k * .012, .5 - k * .014), .034, .006, 'Z', 14, 5)
path('body', 'glow', HOT, [(-.12, -.945, .81), (0, -.95, .812), (.12, -.945, .81)], .014)
cube('body', 'chrome', GUN, (0, .02, .44), (.27, .5, .22), .03); 
for k in range(8): cube('body', 'chrome', (.3, .3, .32), (0, .23 - k * .06, .44), (.30, .018, .2), .004)
cube('body', 'chrome', (.8, .8, .78), (0, -.985, .60), (.33, .012, .11), .008); cube('body', 'chrome', BLK, (0, -.94, .66), (.1, .06, .1), .01)
fnt = bpy.data.fonts.load(str(next(FONTS.glob('SairaCondensed-Bold*'))))
cu = bpy.data.curves.new('t', 'FONT'); cu.body = 'WL ŁATKA'; cu.font = fnt; cu.size = .105; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = .001; to = bpy.data.objects.new('t', cu); sc.collection.objects.link(to); to.matrix_world = Matrix.Translation((0, -.993, .60)) @ Matrix.Rotation(math.pi / 2, 4, 'X')
me = bpy.data.meshes.new_from_object(to.evaluated_get(bpy.context.evaluated_depsgraph_get())); me.transform(to.matrix_world); bpy.data.objects.remove(to); obj('body', 'rubber', me, (.01, .01, .015))
# ---- widelec i kierownica (skręca) ----
H = (0, .66, .92)
for s in (-1, 1):
    cyl('fork', 'chrome', CHR, (s * .115, .98, .32), (s * .115, .82, .64), .021); cyl('fork', 'chrome', GUN, (s * .115, .84, .60), (s * .115, .67, .95), .029)
    path('fork', 'chrome', CHR, [(0, .64, 1.0), (s * .14, .62, 1.06), (s * .27, .56, 1.13), (s * .42, .44, 1.11)], .014); cyl('fork', 'rubber', BLK, (s * .31, .525, 1.123), (s * .43, .435, 1.11), .021, .005)
    path('fork', 'chrome', GUN, [(s * .3, .54, 1.13), (s * .36, .56, 1.24), (s * .40, .55, 1.29)], .007); bm('fork', 'chrome', GUN, lambda: O.primitive_uv_sphere_add(segments=20, ring_count=12, radius=.062, location=(s * .41, .55, 1.31), scale=(1.15, .3, .75)))
cube('fork', 'chrome', GUN, (0, .68, .95), (.3, .07, .035), .012, (-.45, 0, 0)); cube('fork', 'chrome', GUN, (0, .75, .80), (.28, .06, .03), .012, (-.45, 0, 0))
bm('fork', 'chrome', GUN, lambda: O.primitive_uv_sphere_add(segments=28, ring_count=16, radius=.125, location=(0, .80, .97), scale=(1, .8, 1))); cyl('fork', 'glow', (.9, .95, 1), (0, .885, .97), (0, .905, .97), .095, .004, 28)
cube('fork', 'rubber', BLK, (0, .66, 1.075), (.17, .02, .09), .012, (.7, 0, 0)); cube('fork', 'glow', (.05, .5, .8), (0, .648, 1.083), (.14, .004, .064), .001, (.7, 0, 0))
lo3 = (-.2, .5, .28); P3 = grid(lo3, (.2, 1.42, .82), .011); r3 = np.linalg.norm((P3 - np.array([0, .98, .32])) * [0, 1, 1], axis=-1)
f3 = np.maximum(np.maximum(np.abs(r3 - .385) - .012, np.abs(P3[..., 0]) - .10 + (r3 - .37) * .5), -(P3[..., 2] - .42 - np.maximum(0, P3[..., 1] - 1.0) * .9)); mesh_sdf('fork', 'paint', f3, lo3, .011, RED, .5)
# ---- koła ----
def wheel(node, c, r, w):
    x, y, z = c; prof = [(-.5, .74), (-.5, .86), (-.42, .95), (-.2, 1), (0, 1.01), (.2, 1), (.42, .95), (.5, .86), (.5, .74)]; n = 48; V, F = [], []
    for k in range(n):
        a = 2 * math.pi * k / n
        for (u, q) in prof: V.append((x + u * w, y + math.cos(a) * r * q, z + math.sin(a) * r * q))
    m = len(prof)
    for k in range(n):
        for j in range(m - 1): p, q_ = k * m + j, ((k + 1) % n) * m + j; F.append((p, p + 1, q_ + 1, q_))
    me = bpy.data.meshes.new('w'); me.from_pydata(V, [], F); obj(node, 'rubber', me, (.018, .018, .02))
    for k in range(n):                                  # bieżnik
        a = 2 * math.pi * (k + .5) / n; s = 1 if k % 2 else -1; cube(node, 'rubber', (.022,) * 3, (x + s * w * .2, y + math.cos(a) * r * 1.0, z + math.sin(a) * r * 1.0), (w * .42, r * .075, .018), 0, (a - math.pi / 2, 0, 0))
    for s in (-1, 1): torus(node, 'chrome', CHR, (x + s * w * .46, y, z), r * .74, .012, M=44, m=8); torus(node, 'glow', CY, (x + s * w * .5, y, z), r * .67, .006, M=44, m=6)
    for k in range(5):
        a = 2 * math.pi * k / 5
        for da in (-.16, .16): cyl(node, 'chrome', (.5, .5, .53), (x, y + math.cos(a) * .04, z + math.sin(a) * .04), (x, y + math.cos(a + da) * r * .73, z + math.sin(a + da) * r * .73), .014, 0, 8)
    cyl(node, 'chrome', GUN, (x - w * .45, y, z), (x + w * .45, y, z), .05); bm(node, 'chrome', (.35, .35, .37), lambda: O.primitive_cylinder_add(radius=r * .74, depth=w * .5, vertices=44, end_fill_type='NOTHING', location=c, rotation=(0, math.pi / 2, 0)))
wheel('wheelF', (0, .98, .32), .32, .15); wheel('wheelL', (-.54, -.6, .34), .34, .23); wheel('wheelR', (.54, -.6, .34), .34, .23)
# ---- Łatka ----
# dalmatynka czekoladowa: brązowe łaty i nos, bursztynowe oczy, ciemne uszy z białymi cętkami, plamy wokół oczu, biała strzałka na czole
WHITE, SP, NOS = np.array([.78, .76, .72]), np.array([.070, .029, .018]), np.array([.27, .108, .082])
def szum(v, f, seed=0):
    r = np.random.default_rng(seed); s = 0
    for _ in range(6): d = r.normal(size=3); s = s + np.sin(v @ (d / np.linalg.norm(d)) * f * r.uniform(.6, 1.5) + r.uniform(0, 6.3))
    return s / 3.5
def ostro(x, w=.007): return np.clip(x / w + .5, 0, 1)[:, None]
def spots(gest, rad, seed, n=900):
    """gest(p): odstęp między łatami, rad(p): największy promień; dzięki temu szyja jest gęsta, a boki rzadkie"""
    def f(v):
        r = np.random.default_rng(seed); c = np.tile(WHITE, (len(v), 1)); keep = []
        for p in v[r.choice(len(v), min(n, len(v)), replace=False)]:
            R_ = rad(p) * r.uniform(.45, 1)
            if R_ > 0 and all(np.linalg.norm(p - k) > R_ + q_ + gest(p) for k, q_ in keep): keep.append((p, R_))
        wob = .0035 * szum(v, 130, seed)
        for p, R_ in keep: a = ostro(R_ + wob - np.linalg.norm((v - p) * r.uniform(.72, 1.25, 3), axis=1)); c = c * (1 - a) + SP * r.uniform(.8, 1.25) * a
        return c
    return f
def lapa(p): return p[2] < .84 or p[1] > .22
sp_body = spots(lambda p: .024 if lapa(p) else .005 if p[2] > 1.2 else .014 if p[2] > 1.05 else .028, lambda p: .014 if lapa(p) else .030 if p[2] > 1.08 else .025, 8, 1600)
lo, h = (-.42, -.72, .36), .0092; P = grid(lo, (.42, .62, 1.52), h); S_ = P.copy(); S_[..., 0] = np.abs(S_[..., 0])
f = cone(S_, (0, -.27, .98), (0, -.16, 1.20), .165, .15, (1, .95, 1)); f = smin(f, cone(S_, (0, -.10, 1.24), (0, -.02, 1.34), .165, .125, (.95, 1.12, 1)), .09); f = smin(f, cone(S_, (0, 0, 1.36), (0, .06, 1.50), .105, .088), .07)
f = smin(f, cone(S_, (.10, .0, 1.30), (.19, .17, 1.17), .075, .05), .06); f = smin(f, cone(S_, (.19, .17, 1.17), (.345, .485, 1.155), .048, .034), .03)   # przednie łapy
f = smin(f, cone(S_, (.13, -.26, .95), (.235, .10, .86), .13, .078, (.8, 1, 1)), .06); f = smin(f, cone(S_, (.235, .10, .86), (.285, .02, .56), .064, .036), .035); f = smin(f, cone(S_, (.285, .02, .56), (.30, .20, .42), .036, .036), .03)  # tylne łapy
mesh_sdf('dog', 'fur', f, lo, h, sp_body, 1)
# szelki: pas za łopatkami i pas od piersi do karku, przylegające do ciała
def pas(pl, w, lim): return np.maximum(np.maximum(f - .008, -(f + .006)), np.maximum(np.abs(pl) - w, lim))
sz = np.minimum(pas((P[..., 2] - 1.16) * .92 + (P[..., 1] + .14) * .38, .017, P[..., 1] - .10), pas((P[..., 2] - 1.265) * .62 - (P[..., 1] + .06) * .78, .015, np.maximum(1.10 - P[..., 2], P[..., 1] - .16)))
mesh_sdf('dog', 'leather', sz, lo, h, (.012, .012, .014), .3)
# łapy: śródstopie, cztery zaokrąglone palce, pazury i poduszki; osobna, gęstsza siatka, żeby było widać rowki między palcami
def psia_lapa(s, c, przod, nad, opad):
    """c: środek łapy, przod: kierunek palców, nad: skąd schodzi kończyna, opad: jak mocno palce zawijają się w dół (na manetce)"""
    m = np.array([s, 1, 1]); c = np.array(c) * m; F_ = Vector(np.array(przod) * m).normalized(); B_ = F_.cross(Vector((0, 0, 1))).normalized(); G_ = B_.cross(F_); F_, B_, G_ = map(np.array, (F_, B_, G_))
    at = lambda b, f_, g: c + B_ * b + F_ * f_ + G_ * g
    lo, h = c - .115, .0042; P = grid(lo, c + .115, h)
    d = smin(cone(P, np.array(nad) * m, at(0, -.022, .004), .036, .034), cone(P, at(-.014, .0, .002), at(.014, .0, .002), .031, .031), .02)
    pal = None; paz = []
    for b, L in ((-.0375, .030), (-.0130, .043), (.0130, .043), (.0375, .030)):
        k, t, e = at(b * .92, .004, .004), at(b, L, .004 - opad * .35), at(b * 1.02, L + .013, -.010 - opad)
        q_ = smin(cone(P, k, t, .0165, .0168), cone(P, t, e, .0165, .0135), .008); pal = q_ if pal is None else smin(pal, q_, .0022); z = (e - t) / np.linalg.norm(e - t); paz.append((e + z * .006 + G_ * .003, e + z * .0155 - G_ * .002))
    d = smin(d, pal, .011)
    def kolor(v):
        w = v - c; f_, g = w @ F_, w @ G_; a = spots(lambda p: .020, lambda p: .011 if (p - c) @ F_ < .02 else .006, 21 + (s > 0) + int(opad * 1000), 300)(v)
        k = ostro(-.017 - opad * np.clip(f_ / .05, 0, 1.2) - g, .008); return a * (1 - k) + np.array([.20, .09, .075]) * k      # poduszki
    mesh_sdf('dog', 'fur', d, lo, h, kolor, .6)
    for a, b in paz: cyl('dog', 'leather', (.24, .15, .11), a, b, .0060, .001, 8, .0036)
for s in (-1, 1): psia_lapa(s, (.366, .482, 1.166), (.55, .84, 0), (.335, .455, 1.158), .020); psia_lapa(s, (.302, .222, .409), (.10, 1, 0), (.299, .185, .435), 0)
lo, h = (-.12, -.95, .84), .008; P = grid(lo, (.12, -.33, 1.42), h); f = cone(P, (0, -.37, .97), (0, -.53, 1.0), .036, .028)
for a, b_, r1, r2 in (((0, -.53, 1.0), (0, -.68, 1.12), .028, .021), ((0, -.68, 1.12), (0, -.74, 1.26), .021, .014), ((0, -.74, 1.26), (0, -.71, 1.36), .014, .008)): f = smin(f, cone(P, a, b_, r1, r2), .02)
mesh_sdf('tail', 'fur', f, lo, h, spots(lambda p: .03, lambda p: .013 if p[2] < 1.10 else 0, 3), .5)
# -- głowa: młody pies, więc szerokie czoło, krótki pełny pysk, duże okrągłe oczy i uśmiech --
lo, h = (-.26, -.14, 1.38), .0046; P = grid(lo, (.26, .44, 1.86), h); S_ = P.copy(); S_[..., 0] = np.abs(S_[..., 0])
f = cone(S_, (0, .06, 1.48), (0, .08, 1.60), .080, .092); f = smin(f, cone(S_, (0, .055, 1.665), (0, .135, 1.668), .118, .108, (1, 1.05, .94)), .04)
f = smin(f, cone(S_, (.030, .135, 1.712), (.026, .10, 1.725), .062, .062), .05)                       # wysokie, zaokrąglone czoło
f = smin(f, cone(S_, (.058, .12, 1.625), (.044, .20, 1.612), .056, .046), .04)                        # policzki
f = smin(f, cone(S_, (0, .17, 1.634), (0, .322, 1.612), .074, .061, (.96, 1, .88)), .045)             # kufa
f = smin(f, cone(S_, (.027, .235, 1.592), (.025, .330, 1.586), .036, .034), .018)                     # fafle
czaszka = f
f = smin(f, cone(S_, (0, .13, 1.556), (0, .298, 1.510), .056, .032, (1, 1, .66)), .004)               # żuchwa: otwarty, uśmiechnięty pysk
OD = Vector((.33, .94, .06)).normalized(); od = np.array(OD)
def na_skorze(skad, kier, g=czaszka):
    """punkt, w którym promień z wnętrza głowy przecina skórę"""
    for t in np.arange(0, .3, .001):
        q_ = np.array(skad) + np.array(kier) * t; i = tuple(np.round((q_ - np.array(lo)) / h).astype(int))
        if g[i] > 0: return q_
OKO = na_skorze((.029, .10, 1.690), od) - od * .0165
f = -smin(-f, np.linalg.norm(S_ - OKO, axis=-1) - .0215, .006)                                         # oczodoły
# ucho: szeroki płat odchodzący od czubka głowy w bok i do tyłu, z zagięciem u góry; liczony we własnym, obróconym układzie
EU = np.array([.72, -.69, 0]); EN = np.array([.69, .72, 0]); E0 = np.array([.100, .052, 0]); EP = np.stack([(S_ - E0) @ EU, (S_ - E0) @ EN - .10 * np.maximum(0, 1.68 - S_[..., 2]), S_[..., 2]], -1).astype(np.float32)
ear = cone(EP, (-.012, -.018, 1.752), (.036, -.006, 1.738), .030, .034, (1, .9, .62)); ear = smin(ear, cone(EP, (.036, 0, 1.722), (.046, .004, 1.660), .036, .056, (1, .26, 1)), .022); ear = smin(ear, cone(EP, (.046, .004, 1.660), (.040, .010, 1.578), .056, .027, (1, .26, 1)), .02)
glowa = f; f = smin(f, ear, .008); NOSEK = np.array([0, .36, 1.63])
probka = lambda g, v: g[tuple(np.clip(np.round((v - np.array(lo)) / h).astype(int), 0, np.array(g.shape) - 1).T)]
def chead(v):
    r = np.random.default_rng(23); s_ = v * [1, 1, 1]; s_[:, 0] = np.abs(s_[:, 0]); mix = lambda c, k, a: c * (1 - a) + k * a; c = np.tile(WHITE, (len(v), 1)); keep = []
    # łaty: wydłużone w stronę nosa, drobniejsze na kufie, rzadkie na czubku głowy
    for p in v[r.choice(len(v), 2600, replace=False)]:
        kufa = p[1] > .235; R_ = .0035 + .0065 * r.random() ** 1.6 if kufa else .0040 + .0125 * r.random() ** 1.8; gap = r.uniform(.006, .014) if kufa else r.uniform(.016, .030) if p[2] > 1.70 or p[1] < .06 else r.uniform(.008, .024)
        if (abs(p[0]) > .011 or p[2] < 1.66) and all(np.linalg.norm(p - k) > R_ + q_ + gap for k, q_ in keep): keep.append((p, R_))
    wob = .0011 * szum(v, 210, 5) + .0009 * szum(v, 420, 6)
    for p, R_ in keep:
        ax = p - NOSEK; ax = ax / np.linalg.norm(ax); d = v - p; al = d @ ax; dist = np.sqrt(np.maximum((d * d).sum(1) - al * al, 0) + (al / r.uniform(1.25, 1.9)) ** 2); c = mix(c, SP * r.uniform(.85, 1.5), ostro(R_ + wob * (1 + R_ * 110) - dist, .0032))
    # plamy wokół oczu, schodzące na policzek, i łatka nad brwią
    for q_, sk, R_ in (((.005, 0, -.006), (.98, .7, .78), .0385), ((.008, 0, -.036), (1.1, .7, .95), .0250), ((-.018, 0, .044), (1.25, .6, .66), .0155), ((.012, 0, .036), (1.0, .6, 1.1), .0170)):
        c = mix(c, SP * 1.05, ostro(R_ + .0050 * szum(v, 95, 1) + wob * 1.5 - np.linalg.norm((s_ - OKO - q_) * sk, axis=1), .004))
    # szaro-brązowe nakrapianie przy nosie i na wargach
    dn = np.linalg.norm((s_ - [0, .352, 1.610]) * [1, 1, 1.05], axis=1); m = ostro(.074 + .010 * szum(v, 90, 3) - dn, .050); c = mix(c, np.array([.115, .062, .044]) * (1 + .45 * szum(v, 520, 9))[:, None].clip(.4, 1.8), m * .86)
    e = ostro(probka(glowa, v) - .0035, .003) * ostro(.006 - probka(ear, v), .003); c = mix(c, SP * (1.1 + .25 * szum(v, 60, 12))[:, None], e)
    zyg = ostro(.055 - np.abs(szum(v, 58, 31) + .25 * szum(v, 190, 32)), .05) * ostro(szum(v, 30, 33) - .45, .4); c = mix(c, WHITE * .9, e * zyg)          # jasne „błyskawice” na uszach
    gora, dol = 1.560 + .10 * np.maximum(0, .22 - v[:, 1]), 1.560 - .30 * (v[:, 1] - .13)
    pysk = ostro(gora + .004 - v[:, 2], .006) * ostro(v[:, 2] - dol - .011, .006) * ostro(v[:, 1] - .165, .02) * (s_[:, 0] < .075)[:, None]; return mix(c, np.array([.16, .045, .045]), pysk)
mesh_sdf('head', 'fur', f, lo, h, chead, 1)
def kula(mat, col, c, r_, sc_, rot=(0, 0, 0)): bm('head', mat, col, lambda: O.primitive_uv_sphere_add(segments=20, ring_count=12, radius=r_, location=c, scale=sc_, rotation=rot))
def ring(mat, col, c, R_, r_, d): bm('head', mat, col, lambda: O.primitive_torus_add(major_radius=R_, minor_radius=r_, major_segments=24, minor_segments=8, location=c, rotation=Vector(d).to_track_quat('Z', 'Y').to_euler()))
kula('leather', NOS, (0, .368, 1.637), .036, (1.10, .62, .74)); kula('leather', NOS, (0, .372, 1.618), .020, (.80, .70, .90))                     # szeroki nos i rynienka pod nim
for s in (-1, 1):
    kula('leather', NOS, (s * .022, .372, 1.630), .019, (1, .75, .88)); kula('rubber', (.018, .007, .006), (s * .0165, .3872, 1.629), .0075, (1.25, .55, .75), (0, s * .5, 0))
    d = Vector((s * OD.x, OD.y, OD.z)); e = Vector((s * OKO[0], OKO[1], OKO[2])); R3 = d.to_track_quat('Z', 'Y').to_euler()
    kula('leather', (.018, .008, .006), e, .0212, (1, 1, 1)); kula('leather', (.70, .37, .105), e + d * .0060, .0176, (1, 1, .95), R3)           # ciemna gałka, bursztynowa tęczówka
    kula('leather', (.003, .002, .002), e + d * .0140, .0127, (1, 1, .85), R3); kula('glow', (.34, .34, .34), e + d * .0220 + Vector((.0050, 0, .0066)), .0021, (1, 1, 1))   # źrenica i błysk
    kula('leather', SP * .7, e + Vector((0, -.0050, .0070)), .0222, (1.05, 1, .84), (.3, 0, -s * .3))                                             # powieka
lj, hj = (-.05, .15, 1.44), .0055; Pj = grid(lj, (.05, .39, 1.60), hj); fj = smin(cone(Pj, (0, .19, 1.562), (0, .315, 1.537), .030, .031, (1, 1, .34)), cone(Pj, (0, .315, 1.531), (0, .338, 1.500), .030, .024, (1, .42, 1)), .012); mesh_sdf('head', 'cloth', fj, lj, hj, (.70, .19, .21), .6)   # język
# gogle na czole, pasek dopasowany do czaszki
pas_ = np.maximum(np.maximum(czaszka - .005, -(czaszka + .005)), np.abs(P[..., 2] - 1.776 - .22 * (P[..., 1] - .1)) - .0085); mesh_sdf('head', 'leather', pas_, lo, h, (.03, .025, .022), .4)
for s in (-1, 1):
    d = Vector((s * .20, .40, .90)).normalized(); e = Vector(na_skorze((.040, .04, 1.70), (.05, .30, .95))); e.x *= s; e = e + d * .006
    ring('chrome', (.6, .45, .2), e, .031, .0075, d); cyl('head', 'glow', (.02, .35, .45), e - d * .006, e + d * .003, .028, 0, 20)
# -- chusta --
lo, h = (-.2, -.16, 1.36), .008; P = grid(lo, (.2, .26, 1.6), h); rr = np.linalg.norm((P - np.array([0, .05, 0])) * [1, 1, 0], axis=-1); zz = P[..., 2] - 1.475 + .12 * (P[..., 1] - .05); an = np.arctan2(P[..., 1], P[..., 0])
f = np.sqrt((rr - .098) ** 2 + (zz * .55) ** 2) - .026 - .005 * np.sin(an * 5 + zz * 90) - .003 * np.sin(an * 11); mesh_sdf('dog', 'cloth', f, lo, h, (.62, .02, .025), .5)
V, F = [], []; n = 16                                   # powiewające końce chusty
for e in (-1, 1):
    b0 = len(V)
    for i in range(n + 1):
        t = i / n; w = .035 + .045 * t; 
        for u in (-1, 0, 1): V.append((e * (.02 + .05 * t) + u * w * .8, -.075 - .42 * t, 1.475 + .03 * u * u + .035 * math.sin(t * 7 + e) - .05 * t + e * .012 * u))
    for i in range(n):
        for u in (0, 1): a = b0 + i * 3 + u; F.append((a, a + 1, a + 4, a + 3))
me = bpy.data.meshes.new('sc'); me.from_pydata(V, [], F); obj('scarf', 'cloth', me, (.62, .02, .025))

# ---- AO do wierzchołków ----
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 48; sc.world = bpy.data.worlds.new('w'); sc.world.light_settings.distance = .5
for o in sc.objects: o.data.materials.clear(); m = bpy.data.materials.new('m'); o.data.materials.append(m)
O.primitive_plane_add(size=8, location=(0, 0, -.005)); gr = bpy.context.object; gr.data.materials.append(bpy.data.materials.new('g'))
sc.render.bake.target = 'VERTEX_COLORS'; obs = [o for o in sc.objects if 'node' in o]
for o in obs: a = o.data.color_attributes.new('AO', 'FLOAT_COLOR', 'POINT'); o.data.color_attributes.active_color = a; o.select_set(True)
gr.select_set(False); bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.bake(type='AO', target='VERTEX_COLORS')
PIV = dict(body=(0, 0, 0), dog=(0, -.25, .85), tail=(0, -.37, .97), head=(0, .05, 1.48), scarf=(0, -.06, 1.475), fork=(0, .66, .95), wheelF=(0, .98, .32), wheelL=(-.54, -.6, .34), wheelR=(.54, -.6, .34))
blob = b''; hdr = []; tri = 0; groups = {}
for o in obs: groups.setdefault((o['node'], o['mat']), []).append(o)
for (node, mat), os_ in groups.items():
    PS, NS, CS, IS = [], [], [], []; base = 0
    for o in os_:
        me = o.data; me.calc_loop_triangles(); n = len(me.vertices); p = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', p); sharp = mat not in ('fur', 'cloth') and len(me.polygons) < 4000
        t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', t); c = np.empty(n * 4, np.float32); me.color_attributes['Col'].data.foreach_get('color', c); ao = np.empty(n * 4, np.float32); me.color_attributes['AO'].data.foreach_get('color', ao)
        p = p.reshape(-1, 3); c = c.reshape(-1, 4).copy(); c[:, 3] = ao.reshape(-1, 4)[:, 0]; t = t.reshape(-1, 3); fn = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])
        N_ = np.zeros_like(p)
        for k in range(3): np.add.at(N_, t[:, k], fn)
        N_ /= np.linalg.norm(N_, axis=1, keepdims=True) + 1e-12
        if sharp:      # twarde krawędzie: rozdziel narożniki, gdy ścianka odbiega od średniej
            u = fn / (np.linalg.norm(fn, axis=1, keepdims=True) + 1e-12); L = t.reshape(-1); ln = N_[L]; un = np.repeat(u, 3, 0); hard = (ln * un).sum(1) < .75; ln = np.where(hard[:, None], un, ln); p, c, N_ = p[L], c[L], ln; t = np.arange(len(L)).reshape(-1, 3)
            key = np.concatenate([p.round(5), ln.round(2), c.round(3)], 1); _, fi, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); p, c, N_ = p[fi], c[fi], N_[fi]; t = inv.reshape(-1)[t]
        PS.append(p); NS.append(N_); CS.append(c); IS.append(t + base); base += len(p)
    p, nn, c, t = map(np.concatenate, (PS, NS, CS, IS)); p = (p - PIV[node])[:, [0, 2, 1]] * [1, 1, -1]; nn = nn[:, [0, 2, 1]] * [1, 1, -1]; c = np.clip(c, 0, 1); c[:, :3] = np.sqrt(c[:, :3])
    hdr.append(dict(node=node, mat=mat, verts=len(p), idx=t.size, offset=len(blob))); tri += len(t); b = (nn * 127).round().astype('i1').tobytes()
    # pozycje 16 bitów w pudełku części, indeksy 16 bitów
    pad = lambda q: q + b'\0' * (-len(q) % 4); assert len(p) < 65536; p0 = p.min(0); sk = float((p - p0).max()) / 65535; hdr[-1].update(p0=[float(q) for q in p0], sk=sk)
    blob += pad(((p - p0) / sk).round().astype('<u2').tobytes()) + pad(b) + (c * 255).round().astype('u1').tobytes() + pad(t.astype('<u2').tobytes())
json.dump([__import__('base64').b64encode(blob).decode()], open(A / 'rider-mesh.json', 'w')); json.dump(dict(parts=hdr, pivots={k: [v[0], v[2], -v[1]] for k, v in PIV.items()}), open(A / 'rider.json', 'w')); print('trójkąty', tri, len(blob) // 1024, 'KB')
# ---- podgląd ----
if '--preview' in sys.argv:
    rough = dict(paint=(.18, 0, 1), chrome=(.2, 1, 0), rubber=(.7, 0, 0), leather=(.45, 0, 0), fur=(.75, 0, 0), cloth=(.9, 0, 0), glow=(1, 0, 0))
    for o in obs:
        m = o.data.materials[0]; m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; v = m.node_tree.nodes.new('ShaderNodeVertexColor'); v.layer_name = 'Col'; m.node_tree.links.new(v.outputs[0], b.inputs['Base Color']); r = rough[o['mat']]; b.inputs['Roughness'].default_value, b.inputs['Metallic'].default_value, b.inputs['Coat Weight'].default_value = r
        if o['mat'] == 'glow': m.node_tree.links.new(v.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 5
    sc.world.use_nodes = True; sc.world.node_tree.nodes['Background'].inputs[0].default_value = (.12, .14, .2, 1)
    for p, e, c in (((-3, -3, 3), 200, (1, .5, .7)), ((3, -1, 3), 200, (.5, .8, 1)), ((0, 4, 3), 150, (1, .8, .6))): l = bpy.data.lights.new('l', 'AREA'); l.energy = e; l.size = 1.5; l.color = c; o = bpy.data.objects.new('l', l); o.location = p; o.rotation_euler = (Vector((0, 0, .9)) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o)
    cu = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cu); sc.collection.objects.link(co); sc.camera = co; cu.lens = 50; sc.render.resolution_x = 640; sc.render.resolution_y = 640; sc.cycles.samples = 12; sc.cycles.use_denoising = True
    for i, (p, cel, ob_) in enumerate((((-1.6, -3.4, 2.0), .9, 50), ((2.7, 2.6, 1.7), .9, 50), ((.9, 1.9, 1.75), 1.5, 90), ((-1.7, .5, 1.75), 1.5, 90), ((1.15, 1.35, 1.75), (.36, .5, 1.15), 130), ((1.5, .95, .85), (.3, .22, .42), 130))): co.location = p; cu.lens = ob_; co.rotation_euler = (Vector(cel if isinstance(cel, tuple) else (0, 0, cel)) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = str(WORK / f'rider{i}.png'); bpy.ops.render.render(write_still=True)
