"""Trójkołowiec i Łatka (umaszczenie według zdjęć prawdziwej Łatki). Użycie: python rider.py <fonty> <web/assets> <roboczy>
Przód pojazdu: +Y, Z w górę. Węzły mają własne osie obrotu."""
import sys, json, math, numpy as np, bpy
from pathlib import Path
from mathutils import Vector, Matrix
from skimage.measure import marching_cubes
FONTS, A, WORK = map(Path, sys.argv[1:4]); rng = np.random.default_rng(4)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
WSZ = []      # gotowe części; do sceny trafiają na końcu, bo każda operacja w pełnej scenie trwa coraz dłużej
MATS = ['paint', 'chrome', 'rubber', 'leather', 'fur', 'cloth', 'glow']; NODES = {}
def obj(node, mat, me, color=None):
    """color: krotka albo tablica na wierzchołki"""
    o = bpy.data.objects.new(f'{node}_{mat}', me); WSZ.append(o); o['node'] = node; o['mat'] = mat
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
path('body', 'glow', HOT, [(-.12, -.945, .81), (0, -.95, .812), (.12, -.945, .81)], .014)
# silnik V2: karter, żebrowane cylindry, głowice, pokrywy ze śrubami, filtr powietrza, kolektory
ALU, CZ_ = (.42, .42, .44), (.05, .05, .055)
cyl('body', 'chrome', GUN, (-.15, .05, .40), (.15, .05, .40), .135, .012, 32); cube('body', 'chrome', GUN, (0, -.13, .40), (.26, .24, .20), .03); cube('body', 'chrome', CZ_, (0, .03, .285), (.24, .34, .05), .015)
for s in (-1, 1):
    cyl('body', 'chrome', ALU, (s * .15, .05, .40), (s * .178, .05, .40), .112, .01, 36); cyl('body', 'chrome', CHR, (s * .178, .05, .40), (s * .19, .05, .40), .062, .006, 28); cyl('body', 'chrome', ALU, (s * .13, -.14, .41), (s * .168, -.14, .41), .075, .008, 28)
    for k in range(8): a = k * math.pi / 4 + .2; cyl('body', 'chrome', CHR, (s * .178, .05 + .096 * math.cos(a), .40 + .096 * math.sin(a)), (s * .185, .05 + .096 * math.cos(a), .40 + .096 * math.sin(a)), .008, 0, 6)
    for k in range(5): a = k * 1.257; cyl('body', 'chrome', CHR, (s * .168, -.14 + .06 * math.cos(a), .41 + .06 * math.sin(a)), (s * .174, -.14 + .06 * math.cos(a), .41 + .06 * math.sin(a)), .006, 0, 6)
    d = Vector((0, s * math.sin(.5), math.cos(.5))); o = Vector((0, .05, .42)); pk = lambda t: tuple(o + d * t)
    cyl('body', 'chrome', CZ_, pk(.09), pk(.27), .072, 0, 28)
    for k in range(9): cyl('body', 'chrome', ALU if k % 2 else (.3, .3, .32), pk(.105 + k * .018), pk(.112 + k * .018), .100 - .001 * k, .002, 28)
    cyl('body', 'chrome', ALU, pk(.27), pk(.315), .092, .01, 28); cyl('body', 'chrome', CHR, pk(.315), pk(.34), .075, .012, 28)
    for x_ in (-1, 1):
        path('body', 'chrome', CHR, [(x_ * .06, .05 + s * .02, .47), (x_ * .072, .05 + s * .09, .58), (x_ * .07, .05 + s * .145, .70)], .007)      # laski popychaczy
        a_ = pk(.29); path('body', 'chrome', (.7, .62, .52), [(x_ * .08, a_[1] + s * .03, a_[2]), (x_ * .16, a_[1] + s * .07, a_[2] - .01), (x_ * .23, a_[1] + s * .05, .5), (x_ * .25, .02 if s > 0 else -.12, .34), (x_ * .285, -.2, .265)], .024); torus('body', 'chrome', CHR, (x_ * .1, a_[1] + s * .04, a_[2]), .027, .006, 'X', 16, 6)
cyl('body', 'chrome', CZ_, (.10, .05, .60), (.18, .05, .60), .05, 0); cyl('body', 'chrome', CHR, (.18, .05, .60), (.235, .05, .60), .078, .014, 36); torus('body', 'rubber', BLK, (.215, .05, .60), .079, .005, 'X', 36, 6); cyl('body', 'chrome', HOT, (.235, .05, .60), (.238, .05, .60), .03, 0, 24)
cyl('body', 'chrome', CHR, (-.10, .05, .60), (-.19, .05, .60), .062, .02, 30); torus('body', 'chrome', GUN, (-.19, .05, .60), .04, .006, 'X', 28, 6)
# chłodnica oleju z żeberkami między rurami ramy
cube('body', 'chrome', CZ_, (0, .47, .56), (.24, .045, .26), .01, (.32, 0, 0))
for k in range(11): cube('body', 'chrome', ALU, (0, .497 + (k - 5) * .0066, .565 + (k - 5) * .021), (.225, .008, .006), 0, (.32, 0, 0))
for s in (-1, 1): path('body', 'rubber', BLK, [(s * .1, .45, .45), (s * .12, .36, .4), (s * .1, .17, .36)], .011)
# napęd: łańcuch, zębatki, most tylny, amortyzatory ze sprężynami, stelaże błotników
for y_, z_, r_ in ((-.14, .41, .048), (-.6, .34, .095)):
    cyl('body', 'chrome', ALU, (-.186, y_, z_), (-.178, y_, z_), r_, 0, 28)
    for k in range(int(r_ * 260)): a = 2 * math.pi * k / int(r_ * 260); cube('body', 'chrome', ALU, (-.182, y_ + math.cos(a) * r_, z_ + math.sin(a) * r_), (.008, .012, .012), 0, (a, 0, 0))
for a, b in (((-.182, -.14, .461), (-.182, -.6, .438)), ((-.182, -.14, .359), (-.182, -.6, .242))):
    for k in range(26): p_ = Vector(a).lerp(Vector(b), (k + .5) / 26); cube('body', 'chrome', (.36, .33, .28) if k % 2 else (.2, .19, .18), tuple(p_), (.016 if k % 2 else .011, .015, .013), .002)
bm('body', 'chrome', GUN, lambda: O.primitive_uv_sphere_add(segments=24, ring_count=14, radius=.088, location=(0, -.6, .34))); torus('body', 'chrome', ALU, (0, -.6, .34), .09, .010, 'X', 28, 8)
for s in (-1, 1):
    A_, B_ = Vector((s * .235, -.36, .66)), Vector((s * .30, -.57, .37)); d = (B_ - A_).normalized(); u = d.orthogonal().normalized(); w_ = d.cross(u); cyl('body', 'chrome', CHR, tuple(A_), tuple(B_), .012); cyl('body', 'chrome', GUN, tuple(A_.lerp(B_, .5)), tuple(B_), .022); n_ = 72
    path('body', 'paint', RED, [tuple(A_.lerp(B_, .08 + .72 * k / n_) + (u * math.cos(k * .7) + w_ * math.sin(k * .7)) * .034) for k in range(n_ + 1)], .0062, 2)
    for t_ in (.07, .81): p_ = A_.lerp(B_, t_); cyl('body', 'chrome', CHR, tuple(p_), tuple(p_ + d * .012), .042, .003)
    cyl('body', 'chrome', GUN, (s * .3, -.6, .34), (s * .425, -.6, .34), .05, .006); cube('body', 'chrome', (.55, .06, .04), (s * .405, -.475, .40), (.05, .07, .10), .012, (.5, 0, 0)); path('body', 'rubber', BLK, [(s * .40, -.46, .44), (s * .33, -.38, .52), (s * .16, -.3, .56)], .006)
    cube('body', 'chrome', CHR, (s * .245, -.945, .742), (.098, .016, .042), .006, (0, 0, -s * .10)); cube('body', 'glow', (.62, .66, .68), (s * .245, -.954, .742), (.084, .008, .030), .004, (0, 0, -s * .10))      # światło wsteczne
    path('body', 'chrome', CHR, [(s * .36, -.93, .64), (s * .40, -.90, .70), (s * .45, -.83, .73)], .009); cube('body', 'glow', (.75, .05, .02), (s * .50, -.862, .705), (.055, .008, .022), .003, (0, 0, -s * .45)); cube('body', 'chrome', CHR, (s * .50, -.857, .705), (.066, .008, .032), .003, (0, 0, -s * .45))
    torus('body', 'chrome', CHR, (s * .247, -1.018, .367), .046, .006, 'Z', 24, 8) if 0 else cyl('body', 'chrome', CHR, (s * .2485, -1.005, .365), (s * .247, -1.022, .369), .055, .003, 28)
    cyl('body', 'rubber', (.004,) * 3, (s * .247, -1.0225, .369), (s * .2469, -1.0235, .3692), .043, 0, 24)
    for k in range(7): cube('body', 'chrome', (.12, .11, .1), (s * (.283 - .001 * k), -.36 - k * .034, .322 + k * .0035), (.03, .02, .006), .002)      # osłona termiczna
    path('body', 'chrome', CHR, [(s * .10, -.52, .845), (s * .12, -.66, .885), (s * .10, -.84, .875), (0, -.88, .868)], .008)      # bagażnik
    cyl('body', 'chrome', CHR, (s * .06, -.52, .84), (s * .06, -.85, .872), .005, 0, 8)
    for x_ in (-.12, .12): cyl('body', 'chrome', CHR, (x_, -.99, .635), (x_, -.996, .635), .007, 0, 6)
# zbiornik: korek, listwa, znak
cyl('body', 'chrome', CHR, (0, .40, .95), (0, .40, .985), .042, .006, 32); cyl('body', 'chrome', GUN, (0, .40, .985), (0, .40, .989), .026, .002, 24)
cube('body', 'chrome', (.8, .8, .78), (0, -.985, .60), (.33, .012, .11), .008); cube('body', 'chrome', BLK, (0, -.94, .66), (.1, .06, .1), .01)
fnt = bpy.data.fonts.load(str(next(FONTS.glob('SairaCondensed-Bold*'))))
cu = bpy.data.curves.new('t', 'FONT'); cu.body = 'WL ŁATKA'; cu.font = fnt; cu.size = .105; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = .001; to = bpy.data.objects.new('t', cu); sc.collection.objects.link(to); to.matrix_world = Matrix.Translation((0, -.993, .60)) @ Matrix.Rotation(math.pi / 2, 4, 'X')
def napis(node, tekst, m4, roz, col):
    c_ = bpy.data.curves.new('n', 'FONT'); c_.body = tekst; c_.font = fnt; c_.size = roz; c_.align_x = 'CENTER'; c_.align_y = 'CENTER'; c_.extrude = .002; n_ = bpy.data.objects.new('n', c_); sc.collection.objects.link(n_); n_.matrix_world = m4; dg = bpy.context.evaluated_depsgraph_get(); m_ = bpy.data.meshes.new_from_object(n_.evaluated_get(dg)); m_.transform(m4); bpy.data.objects.remove(n_); obj(node, 'chrome', m_, col)
for s in (-1, 1): napis('body', 'ŁATKA', Matrix.Translation((s * .1235, .31, .868)) @ Matrix.Rotation(s * math.pi / 2, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X'), .062, CHR)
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
for s in (-1, 1):       # mieszki, klamki, manetki, linki, kierunkowskazy, zaciski
    for k in range(8): p_ = Vector((s * .115, .842, .597)).lerp(Vector((s * .115, .905, .465)), k / 7); d = Vector((0, .063, -.132)).normalized() * .009; cyl('fork', 'rubber', BLK, tuple(p_ - d), tuple(p_ + d), .033 if k % 2 else .027, .002, 18)
    path('fork', 'chrome', CHR, [(s * .285, .565, 1.128), (s * .33, .60, 1.125), (s * .43, .545, 1.105)], .0065); cube('fork', 'chrome', GUN, (s * .285, .55, 1.13), (.035, .05, .035), .006); cyl('fork', 'chrome', CZ_, (s * .30, .535, 1.125), (s * .315, .523, 1.122), .027, .003); cyl('fork', 'chrome', CHR, (s * .43, .435, 1.11), (s * .442, .427, 1.108), .023, .003)
    for k in range(6): p_ = Vector((s * .325, .513, 1.121)).lerp(Vector((s * .42, .443, 1.111)), k / 5); d = Vector((s * .12, -.09, -.013)).normalized() * .003; cyl('fork', 'rubber', BLK, tuple(p_ - d), tuple(p_ + d), .0245, .001, 16)
    path('fork', 'rubber', BLK, [(s * .28, .56, 1.12), (s * .18, .70, 1.07), (s * .1, .76, .93), (s * .09, .74, .8)], .0055); path('fork', 'rubber', BLK, [(s * .27, .55, 1.115), (s * .13, .72, 1.03), (s * .06, .70, .86)], .0045); path('fork', 'rubber', BLK, [(s * .09, .74, .8), (s * .15, .86, .62), (s * .13, .90, .42)], .0055)
    cyl('fork', 'chrome', GUN, (s * .115, .72, .90), (s * .20, .73, .90), .008, 0, 10); bm('fork', 'chrome', GUN, lambda: O.primitive_uv_sphere_add(segments=16, ring_count=10, radius=.03, location=(s * .215, .73, .90))); cyl('fork', 'glow', (.8, .30, .02), (s * .215, .752, .90), (s * .215, .761, .90), .022, .002, 18)
    cube('fork', 'chrome', (.55, .06, .04), (s * .088, .865, .365), (.036, .055, .10), .01, (-.35, 0, 0)); cyl('fork', 'chrome', CHR, (s * .125, .98, .32), (s * .14, .98, .32), .024, .003, 6); path('fork', 'chrome', CHR, [(s * .10, 1.17, .64), (s * .118, 1.08, .47), (s * .118, .98, .325)], .006); cube('fork', 'chrome', GUN, (s * .118, .80, .97), (.02, .10, .05), .006)
    cyl('fork', 'chrome', (.6, .65, .72), (s * .41, .531, 1.31), (s * .41, .528, 1.31), .05, 0, 24)
bm('fork', 'chrome', CHR, lambda: O.primitive_torus_add(major_radius=.106, minor_radius=.011, major_segments=40, minor_segments=8, location=(0, .885, .97), rotation=(math.pi / 2, 0, 0)))
for x_ in (-.05, .05): bm('fork', 'chrome', CHR, lambda: O.primitive_torus_add(major_radius=.036, minor_radius=.005, major_segments=28, minor_segments=6, location=(x_, .652, 1.079), rotation=(.7 - 0, 0, 0)))
lo3 = (-.2, .5, .28); P3 = grid(lo3, (.2, 1.42, .82), .011); r3 = np.linalg.norm((P3 - np.array([0, .98, .32])) * [0, 1, 1], axis=-1)
f3 = np.maximum(np.maximum(np.abs(r3 - .385) - .012, np.abs(P3[..., 0]) - .10 + (r3 - .37) * .5), -(P3[..., 2] - .42 - np.maximum(0, P3[..., 1] - 1.0) * .9)); mesh_sdf('fork', 'paint', f3, lo3, .011, RED, .5)
# ---- koła ----
def wheel(node, c, r, w):
    x, y, z = c; prof = [(-.5, .74), (-.5, .86), (-.42, .95), (-.2, 1), (0, 1.01), (.2, 1), (.42, .95), (.5, .86), (.5, .74)]; n = 56; V, F = [], []
    for k in range(n):
        a = 2 * math.pi * k / n
        for (u, q) in prof: V.append((x + u * w, y + math.cos(a) * r * q, z + math.sin(a) * r * q))
    m = len(prof)
    for k in range(n):
        for j in range(m - 1): p, q_ = k * m + j, ((k + 1) % n) * m + j; F.append((p, p + 1, q_ + 1, q_))
    me = bpy.data.meshes.new('w'); me.from_pydata(V, [], F); obj(node, 'rubber', me, (.018, .018, .02))
    for k in range(n):                                  # bieżnik
        a = 2 * math.pi * (k + .5) / n; s = 1 if k % 2 else -1; K_ = lambda u, q, sx, sy, sk: cube(node, 'rubber', (.024,) * 3, (x + u * w, y + math.cos(a) * r * q, z + math.sin(a) * r * q), (w * sx, r * sy, .02), 0, (a - math.pi / 2, 0, sk))
        K_(s * .13, 1.0, .24, .062, s * .45); K_(-s * .34, .975, .17, .075, 0)
        if k % 2: [K_(u, .90, .05, .05, 0) for u in (-.485, .485)]
    for s in (-1, 1): torus(node, 'chrome', CHR, (x + s * w * .46, y, z), r * .74, .012, M=44, m=8); torus(node, 'glow', CY, (x + s * w * .5, y, z), r * .67, .006, M=44, m=6)
    for q in (.80, .90): [torus(node, 'rubber', (.02,) * 3, (x + s * w * .497 - s * (q - .8) * w * .3, y, z), r * q, .003, M=56, m=5) for s in (-1, 1)]
    for s in ((-1, 1) if x == 0 else (-1 if x > 0 else 1,)):       # tarcza hamulcowa z otworami
        X_ = x + s * w * (.40 if x == 0 else .30); torus(node, 'chrome', (.55, .55, .57), (X_, y, z), r * .47, r * .055, M=44, m=4).data.transform(Matrix.Translation((X_, 0, 0)) @ Matrix.Diagonal((.13, 1, 1, 1)) @ Matrix.Translation((-X_, 0, 0)))
        for k in range(18): a = k * .349; cyl(node, 'rubber', (.01,) * 3, (X_ - .0035, y + math.cos(a) * r * .47, z + math.sin(a) * r * .47), (X_ + .0035, y + math.cos(a) * r * .47, z + math.sin(a) * r * .47), .006, 0, 8)
    for k in range(6): a = k * math.pi / 3; [cyl(node, 'chrome', CHR, (x + s * w * .45, y + math.cos(a) * .034, z + math.sin(a) * .034), (x + s * (w * .45 + .008), y + math.cos(a) * .034, z + math.sin(a) * .034), .007, 0, 6) for s in (-1, 1)]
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
# ogon: jedna gładka krzywa o płynnie malejącej grubości, bez zgrubień na łączeniach
_t = np.linspace(0, 1, 49)[:, None]; _k = [np.array(k_, float) for k_ in ((0, -.33, .955), (0, -.62, .93), (0, -.80, 1.10), (0, -.785, 1.40))]; OGON = (1 - _t) ** 3 * _k[0] + 3 * (1 - _t) ** 2 * _t * _k[1] + 3 * (1 - _t) * _t ** 2 * _k[2] + _t ** 3 * _k[3]; RO = .043 * (1 - _t[:, 0]) ** .8 + .0115 + .006 * np.sin(math.pi * _t[:, 0])
lo, h = (-.09, -.92, .84), .0058; P = grid(lo, (.09, -.28, 1.45), h); f = np.full(P.shape[:3], 9., np.float32)
for a, b_, r1, r2 in zip(OGON, OGON[1:], RO, RO[1:]): f = np.minimum(f, cone(P, a, b_, r1, r2))
mesh_sdf('tail', 'fur', f, lo, h, spots(lambda p: .035, lambda p: .013 if p[2] < 1.15 else .008, 3), .45)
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
for o in WSZ: sc.collection.objects.link(o)
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 48; sc.world = bpy.data.worlds.new('w'); sc.world.light_settings.distance = .5
for o in sc.objects: o.data.materials.clear(); m = bpy.data.materials.new('m'); o.data.materials.append(m)
O.primitive_plane_add(size=8, location=(0, 0, -.005)); gr = bpy.context.object; gr.data.materials.append(bpy.data.materials.new('g'))
sc.render.bake.target = 'VERTEX_COLORS'; obs = [o for o in sc.objects if 'node' in o]
# wszystkie części jako jedna siatka: wypalanie setek osobnych obiektów trwało kilkanaście razy dłużej
VS, TS, OF = [], [], [0]
for o in obs:
    me = o.data; me.calc_loop_triangles(); v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', t)
    mw = np.array(o.matrix_basis); v = v.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3]; VS.append(v); TS.append(t.reshape(-1, 3) + OF[-1]); OF.append(OF[-1] + len(v)); o.hide_render = True; o.hide_set(True); o.select_set(False)
V_, T_ = np.concatenate(VS), np.concatenate(TS); jm = bpy.data.meshes.new('razem'); jm.vertices.add(len(V_)); jm.vertices.foreach_set('co', V_.ravel()); jm.loops.add(T_.size); jm.loops.foreach_set('vertex_index', T_.ravel()); jm.polygons.add(len(T_)); jm.polygons.foreach_set('loop_start', np.arange(0, T_.size, 3, dtype=np.int32)); jm.update(calc_edges=True)
jo = bpy.data.objects.new('razem', jm); sc.collection.objects.link(jo); jm.materials.append(bpy.data.materials.new('j')); jm.color_attributes.new('AO', 'FLOAT_COLOR', 'POINT'); jm.color_attributes.active_color = jm.color_attributes['AO']; jo.select_set(True); print('do wypalenia', len(V_), len(T_), flush=True)
gr.select_set(False); bpy.context.view_layer.objects.active = jo; bpy.ops.object.bake(type='AO', target='VERTEX_COLORS')
ao_ = np.empty(len(V_) * 4, np.float32); jm.color_attributes['AO'].data.foreach_get('color', ao_); ao_ = ao_.reshape(-1, 4)
for o, a, b in zip(obs, OF, OF[1:]): o.data.color_attributes.new('AO', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', ao_[a:b].ravel()); o.hide_render = False; o.hide_set(False)
bpy.data.objects.remove(jo); print('AO gotowe', flush=True)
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
