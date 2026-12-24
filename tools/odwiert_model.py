"""Wiertnica na ciężarówce, minikoparka i robotnicy na budowę odwiertu geotermalnego. Użycie: python odwiert_model.py <fonty> <web/assets> <roboczy> [--preview]
Bryły i zapis z rekwizyty.py i rider.py. Przód pojazdów: +Y, Z w górę. Węzły ruchome: wiert_glow (głowica), wiert_zer (żerdź), wiert_ha/hb/hc (pętla węży), wiert_lam (lampy, szkło świecące)."""
import sys
from pathlib import Path
_r = (Path(__file__).parent / 'rekwizyty.py').read_text(); exec(_r[:_r.index("# ================= dron")]); import bmesh
OX = dict(wiert=0, koparka=30., rob1=40., rob2=44., rob3=48.); PIV = {}
ZOL, STAL, GRAF, CZ, BIEL, CHR = (.72, .40, .015), (.23, .24, .25), (.055, .058, .062), (.014, .014, .015), (.74, .75, .75), (.55, .56, .57)
def gest(o, d=.16):
    """zagęszcza siatkę, żeby brud i odpryski miały gdzie się pojawić"""
    b = bmesh.new(); b.from_mesh(o.data)
    for _ in range(7):
        e = [e for e in b.edges if e.calc_length() > d * 1.5]
        if not e: break
        bmesh.ops.subdivide_edges(b, edges=e, cuts=1, use_grid_fill=True)
    b.to_mesh(o.data); b.free(); o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); a = np.ones((len(o.data.vertices), 4), np.float32); o.data.color_attributes['Col'].data.foreach_set('color', a.ravel()); return o
def brud(kol, rdza=.16, z=0, dol=1.0, ile=.55):
    """lakier z kurzem i błotem od dołu, zaciekami i odpryskami"""
    f = farba(kol, rdza, z, 5.)
    def g(v): c = f(v); k = np.clip((dol - v[:, 2]) / .9 + .55 * szum(v * 4.1 + z) - .08, 0, 1) * ile + .26 * np.clip(szum(v * (7, 7, 1.1) + z) * 2 - 1, 0, 1); k = np.clip(k, 0, .85)[:, None]; return c * (1 - k) + np.array((.20, .15, .095)) * (.7 + .5 * szum(v * 9))[:, None] * k
    return g
def pud(n, mat, kol, c, s, b=.012, rot=(0, 0, 0), rdza=.14, dol=1.0, d=.17, z=0): return maluj(gest(cube(n, mat, (1, 1, 1), c, s, b, rot), d), brud(kol, rdza, z or c[1] * 3.1 + c[2], dol))
def rur(n, mat, kol, a, b, r, k=12, bev=0): return cyl(n, mat, kol, a, b, r, bev, k)
def sruby(n, pts, os='Y', r=.011):
    for p in pts: d = dict(X=(.012, 0, 0), Y=(0, .012, 0), Z=(0, 0, .012))[os]; cyl(n, 'chrome', (.20, .20, .21), np.array(p) - d, np.array(p) + d, r, 0, 6)
_ft = bpy.data.fonts.load(str(next(FONTS.glob('SairaCondensed-Bold*'))))
def napis(n, t, w, h_, M4, kl=CZ):
    cu = bpy.data.curves.new('n', 'FONT'); cu.body = t; cu.font = _ft; cu.resolution_u = 3; cu.extrude = .0012; o = bpy.data.objects.new('n', cu); sc.collection.objects.link(o); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); v = np.array([q.co[:] for q in me.vertices]); a, b = v.min(0), v.max(0)
    me.transform(M4 @ Matrix.Diagonal((w / (b[0] - a[0]), h_ / (b[1] - a[1]), 1, 1)) @ Matrix.Translation((-(a[0] + b[0]) / 2, -(a[1] + b[1]) / 2, 0))); obj(n, 'lakb', me, kl)
bok = lambda s: Matrix(((0, 0, s, 0), (s, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))      # napis na boku: s = 1 prawy, -1 lewy
kon = lambda s: Matrix(((-s, 0, 0, 0), (0, 0, s, 0), (0, 1, 0, 0), (0, 0, 0, 1)))      # na końcu: s = 1 przód, -1 tył
def naklejka(n, p, s, typ=0, w=.13):
    """trójkąt ostrzegawczy albo znak nakazu na boku s"""
    x, y, z = p
    if typ == 0: siatka(n, 'lakb', [(x, y - w / 2, z), (x, y + w / 2, z), (x, y, z + w * .87)], [(0, 1, 2) if s > 0 else (0, 2, 1)], (.85, .55, .01)); cube(n, 'lakb', CZ, (x + s * .002, y, z + w * .36), (.002, .014, w * .34), 0); cube(n, 'lakb', CZ, (x + s * .002, y, z + w * .12), (.002, .014, .014), 0)
    else: cyl(n, 'lakb', (.02, .10, .42), (x, y, z + w / 2), (x + s * .003, y, z + w / 2), w / 2, 0, 18); cube(n, 'lakb', (.8, .8, .8), (x + s * .004, y, z + w * .5), (.002, w * .34, w * .4), 0)
def kolo(n, x, y, R=.52, bl=False, s=1):
    """koło ciężarówki 22,5 cala z bieżnikiem; s = strona, bl = bliźniak cofnięty"""
    torus(n, 'rubber', CZ, (x, y, R), R - .135, .135, M=40, m=10); cyl(n, 'rubber', (.017, .016, .015), (x - .13, y, R), (x + .13, y, R), R - .012, .035, 40)
    for k in range(40): a = k * 2 * pi / 40; cube(n, 'rubber', (.055, .045, .035) if k % 3 else CZ, (x + (.055 if k % 2 else -.055), y + (R - .004) * cos(a), R + (R - .004) * sin(a)), (.10, .030, .022), 0, (a - pi / 2, 0, 0))
    if bl: return
    tocz(n, 'chrome', (.36, .35, .33), [(.285, s * .10), (.29, s * .135), (.265, s * .135), (.255, s * .02), (.17, s * -.02 + s * .03), (.15, s * .10), (.10, s * .17), (.0, s * .175)][::s], 28, (x, y, R), 'X')
    for k in range(10): a = k * 2 * pi / 10; cyl(n, 'chrome', (.42, .41, .39), (x + s * .01, y + .205 * cos(a), R + .205 * sin(a)), (x + s * .055, y + .205 * cos(a), R + .205 * sin(a)), .016, 0, 6); cyl(n, 'rubber', (.01, .01, .01), (x + s * .012, y + .232 * cos(a + .31), R + .232 * sin(a + .31)), (x + s * .024, y + .232 * cos(a + .31), R + .232 * sin(a + .31)), .024, 0, 10)
def waz(n, pts, r=.022, kol=CZ, k=9, okucia=True):
    path(n, 'rubber', kol, pts, r, k)
    if okucia:
        for a, b in ((pts[0], pts[1]), (pts[-1], pts[-2])): d = (np.array(b, float) - a); d /= np.linalg.norm(d); cyl(n, 'chrome', (.45, .42, .34), np.array(a) - d * .01, np.array(a) + d * .07, r * 1.35, 0, 8)
# ================= wiertnica =================
K1 = 3.72; HB = 1.12      # przednia oś i wysokość pokładu w układzie ciężarówki stojącej na kołach
def kabina(n):
    # --- kabina: skorupa z oknami na wylot, lewe drzwi otwarte ---
    h = .024; Y0, Y1 = 2.92, 5.02; lo = (-1.34, Y0 - .1, .62); G = grid(lo, (1.34, Y1 + .22, 3.12), h); x, y, z = G[..., 0], G[..., 1], G[..., 2]; ax = np.abs(x)
    ce = np.array((0, (Y0 + Y1) / 2, 1.88)); hs = lambda g_, zz: np.stack([1.215 - g_ - .05 * np.clip((zz - 2.0) / 1.1, 0, 1) ** 2, 0 * zz + (Y1 - Y0) / 2 - g_, 0 * zz + 1.14 - g_], -1)
    def rb(g_, r): yy = y + .16 * np.clip((z - 1.95) / 1.1, 0, 1) ** 1.6 * (y > ce[1]); q = np.abs(np.stack([x, yy, z], -1) - ce) - hs(g_, z) + r; return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - r
    f = rb(0, .14); f = np.maximum(f, -np.maximum(rb(.055, .10), 1.18 - z)); r2 = lambda a, b, a0, a1, b0, b1, r: np.linalg.norm(np.maximum(np.stack([np.abs(a - (a0 + a1) / 2) - (a1 - a0) / 2 + r, np.abs(b - (b0 + b1) / 2) - (b1 - b0) / 2 + r], -1), 0), axis=-1) - r
    f = np.maximum(f, -np.maximum(r2(x, z, -1.03, 1.03, 1.98, 2.74, .10), 4.5 - y)); okb = r2(y, z, 3.72, 4.74, 1.96, 2.66, .09); f = np.maximum(f, -np.maximum(okb, .9 - ax)); f = np.maximum(f, -np.maximum(r2(x, z, -.55, .55, 2.05, 2.6, .08), y - 3.3))
    f = np.maximum(f, -np.maximum(np.hypot(y - K1, z - .52) - .66, .55 - ax)); drz = r2(y, z, 3.60, 4.82, 1.12, 2.80, .08); f = np.maximum(f, -np.maximum(drz, x + .95))      # otwór drzwi z lewej
    f = np.maximum(f, -np.maximum(np.abs(drz) - .010, 1.175 - x)); f = np.maximum(f, -np.maximum(r2(x, z, -.80, .80, 1.24, 1.62, .06), Y1 - .05 - y))      # szczelina prawych drzwi, atrapa
    def kk(v): c = brud(BIEL, .05, 2., 1.35, .5)(v); w = (np.abs(v[:, 0]) < 1.13) & (v[:, 1] > Y0 + .08) & (v[:, 1] < Y1 - .10) & (v[:, 2] > 1.10) & (v[:, 2] < 2.93); c[w] = (.10, .105, .115); return c
    mesh_sdf(n, 'paint', f.astype(np.float32), lo, h, kk, .16)
    siatka(n, 'szklo', [(-1.05, 4.955, 1.96), (1.05, 4.955, 1.96), (1.02, 4.845, 2.76), (-1.02, 4.845, 2.76)], [(1, 0, 3, 2)], (.010, .013, .014)); siatka(n, 'szklo', [(1.185, 3.70, 1.94), (1.185, 4.76, 1.94), (1.150, 4.76, 2.68), (1.150, 3.70, 2.68)], [(0, 1, 2, 3)], (.010, .013, .014)); siatka(n, 'szklo', [(-.57, 2.945, 2.03), (.57, 2.945, 2.03), (.57, 2.945, 2.62), (-.57, 2.945, 2.62)], [(0, 1, 2, 3)], (.010, .013, .014))
    for zz in np.linspace(1.29, 1.57, 6): cube(n, 'leather', CZ, (0, Y1 - .035, zz), (1.56, .03, .026), .006)
    napis(n, 'WPR 8K42', .40, .075, Matrix.Translation((0, Y1 + .097, .86)) @ kon(1)); cube(n, 'lakb', (.78, .78, .75), (0, Y1 + .088, .86), (.52, .010, .112), .003); cube(n, 'lakb', (.02, .06, .30), (.24, Y1 + .091, .86), (.036, .01, .104), 0)
    pud(n, 'lakb', (.16, .165, .17), (0, Y1 - .02, .86), (2.40, .20, .36), .05, d=.25); pud(n, 'lakb', CZ, (0, Y1 - .10, .60), (2.2, .10, .14), .02)
    for s in (-1, 1):
        cube(n, 'lakb', CZ, (s * .93, Y1 + .078, .90), (.40, .02, .20), .03); [cyl(n, 'chrome', (.75, .76, .78), (s * x_, Y1 + .07, .90), (s * x_, Y1 + .094, .90), .068, .01, 20) for x_ in (.85, 1.02)]; cube(n, 'szklo', (.7, .25, .02), (s * 1.17, Y1 + .06, .90), (.06, .05, .12), .012)
        path(n, 'leather', CZ, [(s * 1.20, 4.80, 2.72), (s * 1.42, 4.98, 2.72), (s * 1.44, 5.0, 2.4), (s * 1.42, 4.98, 1.95), (s * 1.20, 4.86, 1.93)], .013); cube(n, 'leather', CZ, (s * 1.45, 4.985, 2.42), (.21, .07, .40), .03, (0, 0, s * .15)); cube(n, 'chrome', (.32, .35, .38), (s * 1.45, 4.945, 2.42), (.17, .006, .35), .01, (0, 0, s * .15)); cube(n, 'leather', CZ, (s * 1.45, 4.985, 2.08), (.20, .07, .18), .03, (0, 0, s * .15))
        for z_ in (.62, .92): pud(n, 'lakb', (.12, .12, .125), (s * 1.13, 4.62 if z_ < .8 else 4.60, z_), (.16, .44, .05), .01)
    path(n, 'leather', CZ, [(-.98, 4.90, 1.99), (-.6, 4.945, 2.05), (-.02, 4.93, 2.12)], .009); path(n, 'leather', CZ, [(.02, 4.92, 1.99), (.4, 4.945, 2.05), (.98, 4.91, 2.12)], .009); pud(n, 'leather', CZ, (0, 4.83, 2.88), (2.1, .30, .035), .012, (.12, 0, 0), rdza=0)      # wycieraczki, daszek
    for s in (-1, 1):      # belka świateł na dachu z pomarańczowym kogutem
        cyl(n, 'szklo', (.95, .30, .01), (s * .85, 4.1, 3.02), (s * .85, 4.1, 3.16), .065, .015, 18); cyl(n, 'leather', CZ, (s * .85, 4.1, 2.98), (s * .85, 4.1, 3.03), .075, .005, 18)
    pud(n, 'leather', (.05, .05, .055), (0, 4.62, 1.72), (2.05, .42, .46), .07, rdza=0, d=.3)      # deska
    for s in (-.58, .58): cube(n, 'cloth', (.10, .11, .13), (s, 3.72, 1.62), (.52, .52, .16), .05); cube(n, 'cloth', (.10, .11, .13), (s, 3.44, 2.02), (.50, .15, .72), .06, (-.12, 0, 0)); cube(n, 'cloth', (.09, .10, .12), (s, 3.38, 2.46), (.28, .11, .18), .04); cube(n, 'leather', CZ, (s, 3.68, 1.36), (.40, .40, .36), .03)
    bm(n, 'leather', CZ, lambda: O.primitive_torus_add(major_radius=.22, minor_radius=.016, major_segments=28, minor_segments=8, location=(-.58, 4.20, 1.95), rotation=(-.55, 0, 0))); cyl(n, 'leather', CZ, (-.58, 4.21, 1.94), (-.58, 4.42, 1.75), .03); cube(n, 'leather', CZ, (-.58, 4.20, 1.95), (.36, .05, .06), .02, (-.55, 0, 0))
    c_, s_ = cos(1.05), sin(1.05); D = lambda a, t, z_: (-1.185 - a * s_ - t * c_, 4.80 - a * c_ + t * s_, z_)      # drzwi na zawiasie z przodu
    dl, tt = 1.17, .026; V = [];
    pr = [(0, 1.14), (dl, 1.14), (dl, 2.60), (dl - .10, 2.76), (.12, 2.76), (0, 2.45)]; ok_ = [(.09, 1.97), (dl - .09, 1.97), (dl - .09, 2.55), (dl - .15, 2.66), (.18, 2.66), (.09, 2.42)]
    for t in (-tt, tt): V += [D(a, t, z_) for a, z_ in pr] + [D(a, t, z_) for a, z_ in ok_]
    F = [];
    for i in range(6): j = (i + 1) % 6; F += [(i, j, 6 + j, 6 + i), (12 + i, 18 + i, 18 + j, 12 + j), (i, 12 + i, 12 + j, j), (6 + i, 6 + j, 18 + j, 18 + i)]
    maluj(gest(siatka(n, 'paint', V, F, (1, 1, 1)), .14), brud(BIEL, .05, 5., 1.4, .5)); siatka(n, 'szklo', [D(a, 0, z_) for a, z_ in ok_], [tuple(range(6))], (.02, .025, .027)); q_ = D(dl * .5, tt + .02, 1.55); cube(n, 'leather', (.07, .072, .08), q_, (.95, .05, .52), .02, (0, 0, math.atan2(c_, s_))); q_ = D(dl - .16, -tt - .012, 1.84); cube(n, 'leather', CZ, q_, (.17, .02, .05), .008, (0, 0, math.atan2(c_, s_)))
    # listwy, szczeliny i stopnie kabiny
    for a, b in (((3.60, 1.14), (3.60, 2.72)), ((4.82, 1.14), (4.82, 2.45)), ((3.60, 1.14), (4.82, 1.14)), ((3.68, 2.80), (4.62, 2.80))): path(n, 'leather', CZ, [(1.217 - .05 * max(0, z_ - 2.0) ** 2 / 1.2, y_, z_) for y_, z_ in (a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), b)], .005, 4)
    cube(n, 'leather', CZ, (1.222, 3.78, 1.84), (.022, .17, .05), .008); cube(n, 'leather', (.03, .03, .032), (0, Y1 + .004, 1.80), (2.02, .03, .16), .014); cube(n, 'leather', (.03, .03, .032), (0, Y1 + .004, 1.14), (2.10, .03, .07), .012)
    for s in (-1, 1): path(n, 'leather', (.025, .025, .026), [(s * 1.222, K1 + .69 * cos(a), .52 + .69 * sin(a)) for a in np.linspace(.42, pi - .42, 12)], .022); cube(n, 'szklo', (.75, .30, .02), (s * 1.225, 4.90, 1.55), (.02, .10, .06), .008); [cube(n, 'chrome', (.45, .45, .45), (s * .55 + d, Y1 + .02, 1.80), (.10, .01, .012), 0) for d in (-.2, 0, .2)]
    path(n, 'leather', CZ, [(-1.10, 3.05, 2.4), (-1.10, 2.98, 2.85), (-1.10, 2.82, 3.02), (-1.10, 2.76, 3.5)], .055); path(n, 'chrome', (.4, .4, .42), [(1.0, 3.3, 3.0), (1.02, 3.25, 3.9)], .005)
def agregat(n):
    # obudowa silnika i sprężarki
    a0, a1, zt = .15, 2.62, 2.78; pud(n, 'paint', ZOL, (0, (a0 + a1) / 2, (HB + zt) / 2 + .02), (2.26, a1 - a0, zt - HB - .04), .045, rdza=.10, dol=1.55, d=.13)
    for s in (-1, 1):
        for y_ in (.62, 1.38, 2.14):
            for dy in (-.36, .36): cube(n, 'lakb', (.05, .03, .01), (s * 1.131, y_ + dy, 1.95), (.004, .010, 1.36), 0)
            for z_ in (1.27, 2.63): cube(n, 'lakb', (.05, .03, .01), (s * 1.131, y_, z_), (.004, .72, .010), 0)
            cube(n, 'chrome', CHR, (s * 1.145, y_ + .27, 1.95), (.03, .035, .13), .008); [cube(n, 'chrome', (.3, .3, .31), (s * 1.137, y_ - .34, z_), (.018, .05, .08), .004) for z_ in (1.45, 2.45)]
        for i in range(13): cube(n, 'leather', (.02, .02, .021), (s * 1.136, 2.14, 1.66 + i * .066), (.022, .52, .034), .004, (0, s * .5, 0))      # żaluzje chłodnicy
        for i in range(6): cube(n, 'leather', (.02, .02, .021), (s * 1.136, .62, 2.20 + i * .06), (.022, .50, .030), .004, (0, s * .5, 0))
        for k, (y_, z_, t) in enumerate(((1.20, 2.35, 0), (1.38, 2.35, 1), (1.56, 2.35, 0), (.62, 1.95, 0), (.80, 1.42, 1))): naklejka(n, (s * 1.1325, y_, z_), s, t, .14)
        cube(n, 'lakb', (.75, .75, .73), (s * 1.133, 1.38, 1.62), (.003, .40, .13), 0); napis(n, 'UWAGA! CZĘŚCI WIRUJĄCE', .37, .042, Matrix.Translation((s * 1.1352, 1.38, 1.645)) @ bok(s), (.55, .02, .01)); napis(n, 'NIE ZBLIŻAĆ SIĘ PODCZAS PRACY', .37, .030, Matrix.Translation((s * 1.1352, 1.38, 1.59)) @ bok(s))
    pud(n, 'leather', (.02, .02, .021), (0, 1.75, zt + .035), (1.5, 1.15, .05), .012, rdza=0); [cube(n, 'leather', (.035, .035, .036), (0, 1.24 + i * .085, zt + .066), (1.46, .022, .02), 0) for i in range(13)]
    cyl(n, 'chrome', (.26, .22, .19), (.86, .50, zt), (.86, .50, zt + .62), .062, 0, 18); path(n, 'chrome', (.26, .22, .19), [(.86, .50, zt + .55), (.86, .50, zt + .74), (.86, .42, zt + .86), (.86, .28, zt + .92)], .060); cyl(n, 'chrome', (.33, .33, .33), (.86, .50, zt + .06), (.86, .50, zt + .46), .092, .004, 18); cyl(n, 'lakb', CZ, (-.55, .55, zt), (-.55, .55, zt + .26), .15, .02, 20); cyl(n, 'lakb', CZ, (-.55, .55, zt + .26), (-.55, .55, zt + .33), .19, .02, 20)
    [path(n, 'chrome', (.4, .4, .42), [(s * .9, 1.0, zt), (s * .9, 1.0, zt + .07), (s * .9, 1.25, zt + .07), (s * .9, 1.25, zt)], .012) for s in (-1, 1)]
def zaplecze(n):
    # zbiornik oleju, pompa płuczkowa, zwijadło, skrzynki rozdzielcze
    pud(n, 'lakb', STAL, (.72, -.42, HB + .52), (.85, .85, 1.04), .03, rdza=.15); cyl(n, 'chrome', CHR, (.72, -.42, HB + 1.03), (.72, -.42, HB + 1.10), .07, .01, 16); cyl(n, 'szklo', (.30, .17, .02), (1.147, -.42, HB + .55), (1.152, -.42, HB + .55), .035, 0, 14); naklejka(n, (1.148, -.18, HB + .7), 1, 0, .12)
    pud(n, 'lakb', (.03, .10, .24), (-.62, -.50, HB + .30), (.62, .95, .42), .05, rdza=.2); [cyl(n, 'lakb', (.03, .10, .24), (-.62 + d, -.95, HB + .32), (-.62 + d, -1.25, HB + .32), .10, .02, 18) for d in (-.17, .17)]; [cyl(n, 'chrome', (.3, .3, .3), (-.62 + d, -1.24, HB + .32), (-.62 + d, -1.29, HB + .32), .125, .005, 18) for d in (-.17, .17)]; tocz(n, 'lakb', (.03, .10, .24), [(0, 0), (.10, 0), (.13, .08), (.13, .26), (.08, .36), (0, .38)], 18, (-.62, -.62, HB + .5))
    cyl(n, 'lakb', GRAF, (-.42, -1.95, HB + .42), (.42, -1.95, HB + .42), .13, 0, 24); [cyl(n, 'lakb', ZOL, (s * .44 - .02, -1.95, HB + .42), (s * .44 + .02, -1.95, HB + .42), .34, .006, 32) for s in (-1, 1)]; [torus(n, 'chrome', (.26, .25, .23), (-.38 + i * .026, -1.95, HB + .42), .15 + .022 * (1 + (i % 2)) * .5, .0125, M=28, m=6) for i in range(30)]; [pud(n, 'lakb', ZOL, (s * .55, -1.95, HB + .22), (.07, .42, .44), .01) for s in (-1, 1)]; cyl(n, 'lakb', GRAF, (.58, -1.95, HB + .42), (.90, -1.95, HB + .42), .15, .02, 20)      # wciągarka z liną
    for i, (x_, z_) in enumerate(((.95, .62), (.95, 1.02))): pud(n, 'lakb', (.36, .37, .38), (x_, -1.45, HB + z_ - .2), (.42, .62, .38), .015, rdza=.05); cube(n, 'chrome', CHR, (x_ + .215, -1.30, HB + z_ - .2), (.012, .03, .09), .004); naklejka(n, (x_ + .2125, -1.55, HB + z_ - .24), 1, i, .10)
    # magazyn żerdzi: dwa rzędy na prawym boku pokładu
    for j in range(2):
        for i in range(5): x_, z_ = .70 + i * .118, HB + .16 + j * .125; rur(n, 'chrome', (.17, .155, .14), (x_ if i < 5 else 0, -2.0 - .0, z_ - (0 if x_ < 1.2 else 0)), (x_, -4.75, z_), .047, 14); cyl(n, 'chrome', (.30, .29, .27), (x_, -4.62, z_), (x_, -4.78, z_), .058, .004, 14); cyl(n, 'chrome', (.30, .29, .27), (x_, -2.02, z_), (x_, -2.16, z_), .058, .004, 14)
    for y_ in (-2.5, -4.25): pud(n, 'lakb', ZOL, (.93, y_, HB + .06), (.70, .09, .07), .008); [pud(n, 'lakb', ZOL, (x_, y_, HB + .26), (.05, .07, .42), .008) for x_ in (.60, 1.235)]
exec((Path(__file__).parent / 'odwiert_wieza.py').read_text())
# ================= minikoparka =================
def koparka(n):
    PO = (.74, .20, .01)
    for s in (-1, 1):      # gąsienice
        pr = [(-.95, .36), (-1.12, .22), (-.95, .06), (.95, .06), (1.12, .22), (.95, .36)]; pud(n, 'lakb', GRAF, (s * .78, 0, .21), (.24, 1.9, .16), .03, rdza=.3, dol=.8)
        L_ = []; 
        for a, b in zip(pr, pr[1:] + pr[:1]): m = max(1, round(math.dist(a, b) / .095)); L_ += [(a[0] + (b[0] - a[0]) * i / m, a[1] + (b[1] - a[1]) * i / m, math.atan2(b[1] - a[1], b[0] - a[0])) for i in range(m)]
        for y, z, a in L_: cube(n, 'rubber', (.05, .043, .035) if los_(y, z) > .5 else (.025, .023, .022), (s * .80, y, z), (.36, .075, .045), .006, (a, 0, 0))
        for y in (-.9, .9): cyl(n, 'lakb', STAL, (s * .68, y, .21), (s * .92, y, .21), .15, .01, 20)
        for y in (-.5, -.17, .17, .5): cyl(n, 'lakb', STAL, (s * .70, y, .13), (s * .90, y, .13), .075, .006, 14)
    pud(n, 'lakb', GRAF, (0, 0, .34), (1.3, 1.1, .2), .03, rdza=.2); cyl(n, 'lakb', GRAF, (0, 0, .42), (0, 0, .56), .42, .01, 28); pud(n, 'lakb', PO, (0, 1.42, .30), (1.94, .08, .36), .02, (-.15, 0, 0), rdza=.4); [pud(n, 'lakb', PO, (s * .45, 1.05, .30), (.10, .75, .10), .01, rdza=.3) for s in (-1, 1)]
    N = n + '_g'; PIV[N] = (0, 0, .5); pud(N, 'lakb', GRAF, (0, -.12, .63), (1.62, 1.75, .14), .03, rdza=.1)      # nadwozie obrotowe
    h = .028; lo = (-.95, -1.25, .62); G = grid(lo, (.95, .2, 1.45), h); q = np.abs(G - (0, -.62, 1.0)) - (.80, .48, .32); f = np.linalg.norm(np.maximum(q + .14, 0), axis=-1) + np.minimum((q + .14).max(-1), 0) - .14; mesh_sdf(N, 'paint', np.maximum(f, np.hypot(G[..., 0], G[..., 1] + .1) - 1.10).astype(np.float32), lo, h, brud(PO, .08, 3, 1.0), .25)
    [cube(N, 'leather', CZ, (0, -1.105 + abs(i - 3) * .004, .86 + i * .05), (.70, .03, .022), .004) for i in range(7)]; cyl(N, 'chrome', (.25, .22, .2), (.55, -.75, 1.28), (.55, -.75, 1.55), .035, 0, 12)
    for x_ in (-.78, .06):
        for y_, d in ((.55, 0), (-.28, 0)): path(N, 'leather', CZ, [(x_, y_, .72), (x_, y_ * .97, 1.6), (x_, y_ * .9, 2.32)], .034)
    pud(N, 'paint', PO, (-.36, .12, 2.36), (.98, 1.02, .07), .03, rdza=.05); cube(N, 'leather', CZ, (-.36, .1, 1.18), (.46, .46, .14), .05); cube(N, 'leather', CZ, (-.36, -.12, 1.52), (.44, .12, .60), .05, (-.1, 0, 0)); cube(N, 'leather', CZ, (-.36, .08, .95), (.40, .40, .34), .02); [cyl(N, 'chrome', CHR, (-.36 + s * .20, .40, .72), (-.36 + s * .20, .36, 1.42), .012, 0, 8) for s in (-1, 1)]
    siatka(N, 'szklo', [(-.76, .55, .80), (.04, .55, .80), (.04, .50, 2.30), (-.76, .50, 2.30)], [(1, 0, 3, 2)], (.02, .025, .028)); siatka(N, 'szklo', [(-.79, -.26, 1.0), (-.79, .53, 1.0), (-.79, .48, 2.30), (-.79, -.24, 2.30)], [(1, 0, 3, 2)], (.02, .025, .028)); siatka(N, 'szklo', [(.07, -.26, 1.3), (.07, .53, 1.3), (.07, .48, 2.30), (.07, -.24, 2.30)], [(0, 1, 2, 3)], (.02, .025, .028))
    x_ = .34; B = [(.62, .88), (1.25, 2.15), (2.35, 2.55)]      # wysięgnik z załamaniem, ramię, łyżka
    NW, NR, NL = n + '_w', n + '_r', n + '_l'; PIV[NW], PIV[NR], PIV[NL] = (x_, .62, .88), (x_, 2.35, 2.55), (x_, 2.95, 1.30)
    def belka_(a, b, w, h_, kol, z, N=NW): return maluj(gest(belk(N, 'paint', (x_, *a), (x_, *b), w, h_, (1, 1, 1), 3, .012), .16), brud(kol, .12, z))
    belka_(B[0], B[1], .20, .30, PO, 1); belka_(B[1], B[2], .20, .26, PO, 2); belka_((2.25, 2.72), (2.95, 1.30), .16, .22, PO, 3, NR); [cyl(q, 'chrome', CHR, (x_ - .13, *p), (x_ + .13, *p), .045, .005, 14) for q, p in ((NW, B[0]), (NW, B[2]), (NR, (2.95, 1.30)), (NW, (1.25, 2.18)))]
    for i, (a, c) in enumerate((((.85, .74), (1.36, 1.92)), ((1.30, 2.44), (2.18, 2.84)), ((2.42, 2.62), (2.88, 1.62)))):      # siłowniki: cylinder i tłoczysko osobno, gra ustawia je między sworzniami
        L = math.dist(a, c); rur(f'{n}_s{i}', 'lakb', GRAF, (x_, *a), (x_, a[0], a[1] + L * .56), .055, 14); rur(f'{n}_t{i}', 'chrome', (.72, .73, .74), (x_, *c), (x_, c[0], c[1] - L * .58), .030, 12); PIV[f'{n}_s{i}'] = (x_, *a); PIV[f'{n}_t{i}'] = (x_, *c)
    sz = .30; K_ = [(2.95 + .02, 1.34), (3.12, 1.10), (3.10, .82), (2.88, .66), (2.62, .70), (2.48, .86)]; V = [(x_ + s * sz, *p) for s in (-1, 1) for p in K_]; siatka(NL, 'lakb', V, [(i, i + 1, i + 7, i + 6) for i in range(5)] + [(0, 5, 4, 3, 2, 1), (6, 7, 8, 9, 10, 11)], (.10, .085, .065)); [cube(NL, 'chrome', (.32, .31, .29), (x_ - sz + .05 + i * .125, 2.45, .87), (.05, .13, .03), .004, (-.7, 0, 0)) for i in range(5)]
    [waz(NW, [(x_ + d, .60, 1.15), (x_ + d, 1.0, 2.2), (x_ + d, 1.6, 2.62), (x_ + d, 2.2, 2.80)], .011, okucia=False) for d in (-.12, .12)]; naklejka(N, (.803, -.62, 1.05), 1, 0, .14); naklejka(N, (-.803, -.62, 1.05), -1, 0, .14)
los_ = lambda a, b: h1(a * 3.1, b * 5.7, .3)
# ================= robotnicy =================
SKORA = (.55, .33, .23)
def tnij(c, z=(), x=()):
    """dokłada krawędzie dokładnie na brzegach pasów odblaskowych i maluje jeszcze raz: bez ząbków"""
    o = WSZ[-1]; b = bmesh.new(); b.from_mesh(o.data)
    for os, ws in ((2, z), (0, x)):
        for w in ws:
            for e in (-.0007, .0007): p, n_ = [0, 0, 0], [0, 0, 0]; p[os] = w + e; n_[os] = 1; bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=p, plane_no=n_, dist=1e-5)
    b.to_mesh(o.data); b.free(); o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); v = wsp(o.data); k = np.ones((len(v), 4), np.float32); k[:, :3] = c(v); o.data.color_attributes['Col'].data.foreach_set('color', k.ravel())
def robotnik(n, helm, bluza, spodnie, kam, poza):
    """postać z pól odległości, stoi swobodnie; ruch daje gra (web/odwiert.js). poza zmienia tylko dodatki; kam = kolor kamizelki albo None"""
    ku = False; dz = 0; h = .0125; T = np.array((0, 0, dz)); A3 = lambda *p: np.array(p, float) + T; poch = .03
    lo = (-.46, -.36, .78 + dz); G = grid(lo, (.46, .66, 1.56 + dz), h); bi, br, sz = A3(0, 0, .98), A3(0, poch * .75, 1.32), A3(0, poch, 1.47)
    f = cone(G, bi, br, .158, .182, (1.14, .80, 1)); f = smin(f, cone(G, A3(-.158, poch * .9, 1.392), A3(.158, poch * .9, 1.392), .076, .076), .06); f = smin(f, cone(G, A3(-.055, -.01, .93), A3(.055, -.01, .93), .150, .150, (1.08, .95, 1)), .05); f = smin(f, cone(G, br, sz, .150, .070, (1.05, .75, 1)), .05)
    f = smin(f, smin(cone(G, A3(-.195, .02, 1.375), A3(-.19, .02, 1.36), .078, .076), cone(G, A3(.195, .02, 1.375), A3(.19, .02, 1.36), .078, .076), .01), .03)
    f = smin(f, cone(G, A3(0, poch * .95, 1.44), A3(0, poch * 1.02, 1.495), .078, .070), .02); f = f + .0028 * np.sin(G[..., 2] * 58 + 5 * np.sin(G[..., 0] * 11) + G[..., 1] * 26) * np.clip(1.4 + dz - G[..., 2], .2, 1)      # fałdy
    def cb(v):
        c = np.tile(bluza, (len(v), 1)).astype(float); zz = v[:, 2] - dz; tl = (np.abs(v[:, 0]) < .205 - .10 * np.clip((zz - 1.36) / .1, 0, 1)) & (np.hypot(v[:, 0] / 1.2, (v[:, 1] - poch * np.clip((zz - 1) / .4, 0, 1)) / .95) < .20)
        if kam is not None:
            tl &= zz > .965; c[tl] = kam; od = tl & ((np.abs(zz - 1.10) < .024) | (np.abs(zz - 1.24) < .024) | ((np.abs(np.abs(v[:, 0]) - .105) < .022) & (zz > 1.24))); c[od] = (.78, .80, .80)
        else: c[(np.abs(zz - 1.30) < .02) | (np.abs(np.hypot(v[:, 0], 0) - .30) < .018) & (zz < 1.25)] = (.62, .64, .64)
        return c * (.75 + .45 * szum(v * 14))[:, None]
    mesh_sdf(n, 'cloth', f.astype(np.float32), lo, h, cb, .34); tnij(cb, [dz + k for k in ((.965, 1.076, 1.124, 1.216, 1.264) if kam is not None else (1.28, 1.32))], (-.127, -.083, .083, .127) if kam is not None else (-.318, -.282, .282, .318))
    for s, L_ in ((-1, 'L'), (1, 'P')):      # ręce wiszą wzdłuż ciała: ramię obraca się w barku, przedramię w łokciu
        ba, lo_, na = np.array((s * .205, .02, 1.375)), np.array((s * .235, .01, 1.09)), np.array((s * .245, .02, .845)); fa = lambda G: .0028 * np.sin(G[..., 2] * 66 + 5 * np.sin(G[..., 0] * 13) + G[..., 1] * 26)
        def cr(v, s=s): c = np.tile(bluza, (len(v), 1)).astype(float); o = (np.abs(v[:, 2] - .985) < .018); c[o] = (.66, .68, .68); return c * (.75 + .45 * szum(v * 14))[:, None]
        a0 = tuple(np.minimum(ba, lo_) - .11); G = grid(a0, tuple(np.maximum(ba, lo_) + .11), .0115); mesh_sdf(f'{n}_r{L_}', 'cloth', (cone(G, ba, lo_, .076, .062) + fa(G)).astype(np.float32), a0, .0115, cr, .26); PIV[f'{n}_r{L_}'] = tuple(ba)
        a0 = tuple(np.minimum(lo_, na) - .10); G = grid(a0, tuple(np.maximum(lo_, na) + .10), .0115); mesh_sdf(f'{n}_p{L_}', 'cloth', np.maximum(cone(G, lo_, na, .061, .049) + fa(G), .855 - G[..., 2]).astype(np.float32), a0, .0115, cr, .30); tnij(cr, [.967, 1.003]); PIV[f'{n}_p{L_}'] = tuple(lo_)
        d = na; g_ = grid(tuple(d - .16), tuple(d + .08), .0085); fh = cone(g_, d + (0, 0, .025), d - (0, 0, .055), .043, .040, (.75, 1, 1))
        for u in (-.030, -.010, .010, .030): fh = smin(fh, cone(g_, d + (0, u, -.075), d + (-s * .030, u * .95, -.115), .0130, .0115), .010)
        mesh_sdf(f'{n}_p{L_}', 'leather', smin(fh, cone(g_, d + (0, .032, -.02), d + (-s * .02, .058, -.068), .015, .012), .012).astype(np.float32), tuple(d - .16), .0085, (.42, .30, .12) if poza != 1 else (.06, .06, .065), .22)
    # głowa: jak u przechodniów, pochylona ku pracy, w kasku
    od = len(WSZ); hg = .0056; lo = (-.17, -.19, 1.44); G = grid(lo, (.17, .19, 1.86), hg); f = cone(G, (0, -.012, 1.685), (0, .002, 1.680), .092, .088, (.86, 1.02, 1.08)); f = smin(f, cone(G, (0, .022, 1.625), (0, .042, 1.582), .058, .040), .035); f = smin(f, cone(G, (0, -.01, 1.48), (0, -.01, 1.60), .056, .052), .025); f = smin(f, cone(G, (0, .078, 1.562), (0, .078, 1.566), .013, .013, (1.3, 1, 1)), .02); f = smin(f, cone(G, (0, .086, 1.672), (0, .108, 1.634), .0075, .0115, (.9, 1, 1)), .010)
    for s in (-1, 1): f = smin(f, cone(G, (s * .083, -.005, 1.660), (s * .086, -.012, 1.632), .015, .010, (.5, 1, 1)), .008); f = smin(f, cone(G, (s * .010, .098, 1.629), (s * .010, .094, 1.629), .0078, .007), .005); f = smin(f, cone(G, (s * .052, .058, 1.632), (s * .040, .068, 1.622), .017, .014), .022); f = smin(f, cone(G, (s * .014, .084, 1.685), (s * .046, .070, 1.686), .0085, .007), .010); f = -smin(-f, cone(G, (s * .024, .100, 1.662), (s * .042, .094, 1.661), .0125, .0125, (1, 1, .85)), .008)
    f = smin(f, cone(G, (-.017, .083, 1.6005), (.017, .083, 1.6005), .0062, .0062), .004); f = smin(f, cone(G, (-.014, .083, 1.592), (.014, .083, 1.592), .0072, .0072), .004); f = -smin(-f, cone(G, (-.024, .093, 1.5963), (.024, .093, 1.5963), .0022, .0022), .002)
    def cg(v):
        c = np.tile(SKORA, (len(v), 1)).astype(float); fr = v[:, 1] > .05; ax = np.abs(v[:, 0]); st = lambda d, w: np.clip(.5 - d / w, 0, 1); mx = lambda c, k, a: c * (1 - a[:, None]) + np.array(k) * a[:, None]; c = mx(c, (.60, .27, .20), .45 * st(np.hypot(ax - .050, v[:, 2] - 1.622) - .020, .03) * fr); c = mx(c, (.42, .19, .16), .85 * st(np.hypot(v[:, 0] * .42, v[:, 2] - 1.5965) - .0095, .004) * fr); c = mx(c, (.05, .035, .025), .85 * st(np.abs(v[:, 2] - 1.688) - .0045, .003) * (np.abs(ax - .034) < .021) * fr); c = mx(c, np.array(SKORA) * (.50 if poza == 1 else .74), .6 * st(np.hypot(ax * .8, (v[:, 2] - 1.585) * .9) - .045, .03) * fr * (np.hypot(v[:, 0] * .5, v[:, 2] - 1.5965) > .010)); w = (v[:, 2] > 1.625) & (v[:, 1] < .015) & (ax > .05) | (v[:, 1] < -.05) & (v[:, 2] > 1.60); c[w & (np.abs(ax - .087) > .010)] = (.06, .04, .03); return c
    mesh_sdf(n, 'leather', f.astype(np.float32), lo, hg, cg, .30)
    for s in (-1, 1): [bm(n, 'lakb', k_, lambda p_=p_, r_=r_, q_=q_: O.primitive_uv_sphere_add(segments=12, ring_count=8, radius=r_, location=p_, scale=q_)) for k_, p_, r_, q_ in (((.62, .58, .54), (s * .0325, .0735, 1.6612), .0128, (1, 1, .82)), ((.07, .045, .03), (s * .0320, .0815, 1.6612), .0062, (1, .85, 1)))]; cube(n, 'leather', tuple(np.array(SKORA) * .8), (s * .0325, .0800, 1.6695), (.026, .011, .0055), .002, (.25, 0, -s * .12))
    G = grid((-.19, -.21, 1.66), (.19, .24, 1.87), .0065); f = cone(G, (0, -.008, 1.722), (0, -.006, 1.730), .118, .116, (.92, 1.08, .98)); f = smin(f, cone(G, (0, -.10, 1.806), (0, .07, 1.812), .024, .022, (1.4, 1, 1)), .010); f = np.maximum(f, 1.702 - G[..., 2]); da = np.hypot(G[..., 0] / .92, (G[..., 1] + .01) / 1.08); rond = np.maximum(np.abs(G[..., 2] - 1.708 + .10 * np.maximum(G[..., 1] - .1, 0)) - .0055, np.maximum(da - .133, -9) if 0 else np.minimum(da - .131, np.maximum(np.hypot(G[..., 0] / .80, G[..., 1] - .055) - .125, .02 - G[..., 1]))); f = np.minimum(f, rond); mesh_sdf(n, 'lakb', np.maximum(f, -cone(G, (0, -.008, 1.700), (0, -.006, 1.722), .108, .106, (.92, 1.08, .95))).astype(np.float32), (-.19, -.21, 1.66), .0065, lambda v: np.tile(helm, (len(v), 1)) * (.86 + .2 * szum(v * 23))[:, None], .24)
    path(n, 'leather', CZ, [(-.088, .0, 1.70), (-.078, .03, 1.60), (0, .055, 1.553), (.078, .03, 1.60), (.088, 0, 1.70)], .0028, 5); [cyl(n, 'lakb', (.62, .30, .02) if poza else CZ, (s * .098, -.004, 1.655), (s * .118, -.004, 1.655), .034, .008, 16) for s in (-1, 1)] if poza != 2 else None
    M_ = Matrix.Translation((0, .03, 0)); PIV[n + '_glowa'] = (0, .03, 1.50)
    for o in WSZ[od:]: o.data.transform(M_); o['node'] = n + '_glowa'
    # nogi: spodnie robocze i trzewiki z podeszwą, zginają się w biodrze i kolanie
    for s, L_ in ((-1, 'L'), (1, 'P')):
        b, ko, st = np.array((s * .095, 0, .93)), np.array((s * .108, .015, .50)), np.array((s * .115, -.01, .09)); fa = lambda G: .0035 * np.sin(G[..., 2] * 64 + G[..., 0] * 30 + s) * np.clip((.60 - G[..., 2]) * 3, .15, 1)
        cn = lambda v: (np.where((np.abs(v[:, 2] - .30) < .022)[:, None], (.66, .68, .68), spodnie)) * (.55 + .5 * szum(v * 11) + .15 * np.clip(v[:, 2] * 2, 0, 1))[:, None] + np.array((.05, .037, .022)) * np.clip(1 - v[:, 2] / .35, 0, 1)[:, None]
        lo = tuple(np.minimum(b, ko) - .15); G = grid(lo, tuple(np.maximum(b, ko) + .13), .0125); mesh_sdf(f'{n}_u{L_}', 'cloth', (cone(G, b, ko, .108, .080) + fa(G)).astype(np.float32), lo, .0125, cn, .22); PIV[f'{n}_u{L_}'] = tuple(b)
        lo = tuple(np.minimum(ko, st) - .13); G = grid(lo, tuple(np.maximum(ko, st) + .12), .0125); mesh_sdf(f'{n}_l{L_}', 'cloth', np.maximum(cone(G, ko, st, .080, .070) + fa(G), .10 - G[..., 2]).astype(np.float32), lo, .0125, cn, .26); tnij(cn, [.278, .322]); PIV[f'{n}_l{L_}'] = tuple(ko)
        lo = tuple(st - (.09, .12, .10)); G = grid(lo, tuple(st + (.09, .24, .08)), .009); f = smin(cone(G, st + (0, -.01, .04), st + (0, -.02, -.03), .056, .054), cone(G, st + (0, -.02, -.045), st + (0, .135, -.050), .050, .046, (.92, 1, .9)), .03); f = np.minimum(f, np.maximum(cone(G, st + (0, -.02, -.07), st + (0, .14, -.07), .056, .054), np.abs(G[..., 2] - st[2] + .078) - .012)); mesh_sdf(f'{n}_l{L_}', 'leather', np.maximum(f, .001 - G[..., 2]).astype(np.float32), lo, .009, lambda v: np.where((v[:, 2] < .024)[:, None], (.02, .018, .016), (.16, .09, .04)) * (.7 + .5 * szum(v * 40))[:, None], .22)
    if kam is None: cube(n, 'leather', CZ, (.19, .02, .98 + dz), (.05, .07, .13), .012); cyl(n, 'leather', CZ, (.20, .02, 1.04 + dz), (.20, .02, 1.17 + dz), .005, 0, 6)      # radiotelefon
rob('wiert', wiert)
_st = {}
for o in WSZ: o.data.calc_loop_triangles(); k = (o['node'], o['mat']); _st[k] = _st.get(k, 0) + len(o.data.loop_triangles)
print(sorted(((v, *k) for k, v in _st.items()), reverse=True)[:16], flush=True)
rob('koparka', koparka)
rob('rob1', lambda n: robotnik(n, (.80, .80, .78), (.035, .07, .20), (.035, .07, .20), None, 0)); rob('rob2', lambda n: robotnik(n, (.80, .48, .01), (.05, .05, .055), (.16, .165, .17), (.80, .72, .02), 1)); rob('rob3', lambda n: robotnik(n, (.80, .80, .78), (.10, .11, .12), (.05, .06, .08), (.85, .22, .01), 2))
# lżejsze wersje do cieni i z daleka
for o in list(WSZ):
    nd, mt = o['node'], o['mat']; tn = nd.split('_')[0]
    if np.ptp(wsp(o.data), 0).max() < .11 or nd.endswith(('_lin', '_lam')) : continue
    c = o.copy(); c.data = o.data.copy(); sc.collection.objects.link(c); c.modifiers.new('d', 'DECIMATE').ratio = min(1, max(.10 if len(o.data.polygons) > 600 else .28, 12 / len(o.data.polygons))); me = bpy.data.meshes.new_from_object(c.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(c)
    if len(me.polygons): me.transform(Matrix.Translation((0, 60, 0))); k = bpy.data.objects.new(o.name + '~', me); k['node'] = nd + '~'; k['mat'] = mt; WSZ.append(k); PIV[nd + '~'] = tuple(np.array(PIV[nd]) + (0, 60, 0))
i0 = _z.index("PIV = dict(body", _b); i1 = _z.index('\n', i0); _e = _z[_b:i0] + _z[i1:]; _e = _e.replace('primitive_plane_add(size=8, location=(0, 0, -.005))', 'primitive_plane_add(size=600, location=(0, 0, -.005))').replace('rider-mesh.json', 'odwiert-mesh.json').replace('rider.json', 'odwiert-model.json').replace("mat not in ('fur', 'cloth')", "mat not in ('fur', 'cloth', 'tkan')").replace("f'rider{i}.png'", "f'odw{i}.png'").replace("fur=(.75, 0, 0)", "lakb=(.3, 0, 1), tkan=(.9, 0, 0), szklo=(.05, 0, 1)").replace('distance = .5', 'distance = .8').replace('samples = 48', 'samples = 24')
_e = _e.replace("ao_ = ao_.reshape(-1, 4)", '''ao_ = ao_.reshape(-1, 4)
E_ = np.concatenate([T_[:, [0, 1]], T_[:, [1, 2]], T_[:, [2, 0]]]); E_ = np.concatenate([E_, E_[:, ::-1]])      # wierzchołki schowane pod uchwytem albo naklejką są czarne i plamią całą ściankę
for _ in range(4): x = ao_[:, 0]; x2 = x[E_[:, 1]]; w = (x2 > .3).astype('f4'); s_, c_ = np.bincount(E_[:, 0], x2 * w, len(x)), np.bincount(E_[:, 0], w, len(x)); m_ = s_ / np.maximum(c_, 1); z = (x < .42) & (c_ >= 2) & (m_ > .42); ao_[z, :3] = (m_[z] * .92)[:, None]
'''); assert 'plamią' in _e
_e = _e.replace("groups.setdefault((o['node'], o['mat']), []).append(o)", "o.data.calc_loop_triangles(); LK_[o['node'], o['mat']] = q_ = LK_.get((o['node'], o['mat']), 0) + min(3 * len(o.data.loop_triangles), 4 * len(o.data.vertices)); groups.setdefault((o['node'], o['mat'], q_ // 58000), []).append(o)").replace("for (node, mat), os_ in groups.items()", "for (node, mat, _), os_ in groups.items()").replace("blob = b''; hdr = []", "LK_ = {}; blob = b''; hdr = []"); assert 'LK_[' in _e and '(node, mat, _)' in _e      # części powyżej 65 tysięcy wierzchołków idą w kawałkach
if '--szybko' in sys.argv: _e = _e.replace("bpy.ops.object.bake(type='AO', target='VERTEX_COLORS')", "jm.color_attributes['AO'].data.foreach_set('color', np.ones(len(V_) * 4, np.float32))")
_p = _e.index('# ---- podgląd ----'); exec(_e[:_p]); json.dump([base64.b64encode(zlib.compress(blob, 9)).decode()], open(A / 'odwiert-mesh.json', 'w')); print('plik', (A / 'odwiert-mesh.json').stat().st_size // 1024, 'KB')
if '--preview' in sys.argv:
    sc.world.use_nodes = True; sc.world.node_tree.nodes['Background'].inputs[0].default_value = (.55, .68, .9, 1); sc.world.node_tree.nodes['Background'].inputs[1].default_value = .7; s_ = bpy.data.lights.new('s', 'SUN'); s_.energy = 3.2; s_.angle = .02; so = bpy.data.objects.new('s', s_); so.rotation_euler = (.75, .35, 0); sc.collection.objects.link(so)
    rough = dict(paint=(.35, 0, .6), chrome=(.35, 1, 0), rubber=(.7, 0, 0), leather=(.45, 0, 0), cloth=(.9, 0, 0), lakb=(.4, 0, .3), tkan=(.9, 0, 0), szklo=(.05, 0, 1))
    for o in obs:
        m = o.data.materials[0]; m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; v = m.node_tree.nodes.new('ShaderNodeVertexColor'); v.layer_name = 'Col'; m.node_tree.links.new(v.outputs[0], b.inputs['Base Color']); r = rough[o['mat']]; b.inputs['Roughness'].default_value, b.inputs['Metallic'].default_value, b.inputs['Coat Weight'].default_value = r
    cu = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cu); sc.collection.objects.link(co); sc.camera = co; sc.cycles.samples = 10; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'AgX'
    W_ = [((-34, -40, 9), (0, 0, 23), 30, 620, 900), ((-13, 17, 5.0), (0, 5.5, 3.3), 30, 960, 600), ((-11, -16, 6.5), (0, -4.5, 3.6), 32, 960, 600), ((13, -3, 4.5), (0, .5, 3.0), 30, 960, 600), ((25.5, 5.5, 2.4), (30, .9, 1.2), 38, 600, 420), ((42.5, 5.5, 1.7), (44, 0, .95), 24, 760, 480), ((-4.5, -10.5, 6.6), (0, -5.2, 5.2), 24, 960, 600)]
    for i, (p, c, f_, w_, h_) in enumerate(W_): co.location = p; cu.lens = f_; co.rotation_euler = (Vector(c) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); sc.render.resolution_x, sc.render.resolution_y = w_, h_; sc.render.filepath = str(WORK / f'odw{i}.png'); bpy.ops.render.render(write_still=True)
