"""Części, którymi motor zmienia się w pojazd wodny: pływaki z segmentów, dziób, ramiona kół, turbiny w kołach, dysza z płatkami, stateczniki, płyty i zębatki. Użycie: python hydro.py <fonty> <web/assets> <roboczy> [--preview]
Każda część leży tu w pozycji rozłożonej, a jej punkt obrotu (PIV) to zawias; składaniem zajmuje się web/hydro.js. Narzędzia do brył, wypalanie cienia i zapis pochodzą z rider.py. Przód: +Y, Z w górę."""
import sys
from pathlib import Path
_z = (Path(__file__).parent / 'rider.py').read_text(); _a, _b = _z.index('RED, BLK'), _z.index('# ---- AO do wierzchołków ----'); exec(_z[:_a])
RED, BLK, CHR, GUN, ALU, CZ_ = (.55, .012, .02), (.02, .02, .022), (.8, .8, .82), (.16, .165, .18), (.42, .42, .44), (.05, .05, .055); CY = (.05, .8, 1); PIV = {}
def plyta(node, mat, col, obrys_, gr, m4, b=.006):
    """gruba płyta o zadanym obrysie (x, y), ustawiona macierzą"""
    n = len(obrys_); V = [(x, y, z) for z in (-gr / 2, gr / 2) for x, y in obrys_]; F = [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]
    me = bpy.data.meshes.new('p'); me.from_pydata(V, [], F); o = bpy.data.objects.new('p', me); sc.collection.objects.link(o); m = o.modifiers.new('b', 'BEVEL'); m.width = b; m.segments = 2; m.limit_method = 'ANGLE'
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); me.transform(m4); return obj(node, mat, me, col)
T_, Rx, Ry, Rz = Matrix.Translation, *[(lambda a, k=k: Matrix.Rotation(a, 4, k)) for k in 'XYZ']
def sruby(node, pkt, d, r=.006):
    for p in pkt: p = Vector(p); cyl(node, 'chrome', CHR, tuple(p), tuple(p + Vector(d) * .006), r, 0, 6)
# ---- pływaki: po trzy segmenty na stronę, ze stępką, panelami i świetlną listwą ----
def segment(node, s, y0, y1, w0, w1, dz0, dz1, dol0, dol1, n=9):
    """odcinek pływaka: przekrój sześciokątny z kantem, zwężany między końcami"""
    xs = .43; V, F = [], []; m = 8
    for k in range(n + 1):
        t = k / n; y = y0 + (y1 - y0) * t; e = t * t * (3 - 2 * t); w = w0 + (w1 - w0) * e; g = dz0 + (dz1 - dz0) * e; d = dol0 + (dol1 - dol0) * e; V += [(s * xs + s * a * w, y, b) for a, b in ((-.6, g), (.45, g), (.92, g - .035), (1, (g + d) / 2 + .02), (.62, d + .035), (0, d), (-.62, d + .035), (-1, (g + d) / 2))]
    for k in range(n):
        for j in range(m): a, b, c, d = k * m + j, k * m + (j + 1) % m, (k + 1) * m + (j + 1) % m, (k + 1) * m + j; F.append((a, b, c, d) if s < 0 else (d, c, b, a))
    F += [tuple(range(m))[::s], tuple(range(n * m, n * m + m))[::-s]]; me = bpy.data.meshes.new('s'); me.from_pydata(V, [], F); obj(node, 'paint', me, [RED if (i % m) in (0, 1, 2, 3) else (.035, .035, .04) for i in range(len(V))])
    ym = (y0 + y1) / 2; L = abs(y1 - y0); g = (dz0 + dz1) / 2; w = (w0 + w1) / 2
    for j in range(max(2, int(L / .12))): y = y0 + (j + .5) * (y1 - y0) / max(2, int(L / .12)); t = (y - y0) / (y1 - y0); gg = dz0 + (dz1 - dz0) * t * t * (3 - 2 * t); ww = w0 + (w1 - w0) * t * t * (3 - 2 * t); cube(node, 'chrome', GUN, (s * (xs - .02 * ww), y, gg + .006), (ww * .8, .075, .014), .004); cube(node, 'rubber', BLK, (s * (xs - .02 * ww), y, gg + .014), (ww * .5, .05, .006), .002); sruby(node, [(s * (xs + a * ww * .33), y + b * .028, gg + .012) for a in (-1, 1) for b in (-1, 1)], (0, 0, 1), .005)
    path(node, 'glow', CY, [(s * (xs + w0 * 1.0 + .004), y0 + (y1 - y0) * .06, (dz0 + dol0) / 2 + .02), (s * (xs + w * 1.0 + .004), ym, g * .5 + (dol0 + dol1) / 4 + .02), (s * (xs + w1 * 1.0 + .004), y0 + (y1 - y0) * .94, (dz1 + dol1) / 2 + .02)], .006, 4)
    for y in (y0, y1): cube(node, 'chrome', ALU, (s * xs, y, .02), (min(w0, w1) * 1.1, .022, .09), .006)
for s, L in ((-1, 'L'), (1, 'R')):
    segment(f'pls{L}', s, -.42, .30, .155, .150, .17, .17, -.17, -.17); segment(f'plp{L}', s, .315, 1.12, .150, .028, .17, .20, -.17, .06, 13); segment(f'plt{L}', s, -.435, -.98, .155, .135, .17, .15, -.17, -.10)
    PIV[f'pls{L}'] = (s * .20, -.06, .22); PIV[f'plp{L}'] = (s * .43, .31, .02); PIV[f'plt{L}'] = (s * .43, -.43, .02)
    # wahacze łączące pływak z ramą, z siłownikami
    for y in (-.26, .16): cube(f'wah{L}', 'chrome', GUN, (s * .27, y, .24), (.30, .05, .04), .010, (0, s * .16, 0)); cyl(f'wah{L}', 'chrome', CHR, (s * .14, y + .045, .30), (s * .40, y + .045, .19), .010); cyl(f'wah{L}', 'chrome', ALU, (s * .14, y + .045, .30), (s * .28, y + .045, .242), .017, .003); [cyl(f'wah{L}', 'chrome', CHR, (s * x_, y - .035, z_), (s * x_, y + .065, z_), .022, .004) for x_, z_ in ((.13, .30), (.41, .19))]
    path(f'wah{L}', 'rubber', BLK, [(s * .13, .02, .31), (s * .22, .05, .36), (s * .32, .02, .28), (s * .40, .04, .20)], .008); PIV[f'wah{L}'] = (s * .13, -.05, .30)
    # ramiona kół: rura zewnętrzna i wysuwana
    cyl(f'raz{L}', 'chrome', GUN, (s * .16, -.62, .36), (s * .46, -.62, .33), .046, .006, 24); [cyl(f'raz{L}', 'chrome', ALU, (s * (.22 + k * .055), -.62, .354 - k * .0055), (s * (.235 + k * .055), -.62, .3525 - k * .0055), .054, .003, 24) for k in range(4)]; cube(f'raz{L}', 'chrome', (.55, .06, .04), (s * .33, -.555, .345), (.16, .03, .05), .008); PIV[f'raz{L}'] = (s * .16, -.62, .36)
    cyl(f'raw{L}', 'chrome', CHR, (s * .30, -.62, .345), (s * .86, -.62, .30), .032, .004, 24); cyl(f'raw{L}', 'chrome', GUN, (s * .70, -.62, .24), (s * .70, -.62, .38), .055, .008, 24); path(f'raw{L}', 'rubber', BLK, [(s * .4, -.58, .36), (s * .55, -.56, .40), (s * .70, -.58, .36)], .009); path(f'raw{L}', 'glow', CY, [(s * .36, -.655, .335), (s * .66, -.65, .315)], .005, 3); PIV[f'raw{L}'] = (s * .16, -.62, .36)
    # błotnik turbiny: trzy wachlarzowo rozkładane płaty nad kołem
    for j, a0 in enumerate((-.75, .05, .85)):
        pt = [(r * math.cos(a), r * math.sin(a)) for r, A_ in ((.43, np.linspace(a0 - .36, a0 + .36, 7)), (.25, np.linspace(a0 + .36, a0 - .36, 7))) for a in A_]; plyta(f'wa{j}{L}', 'paint', RED, pt, .012, T_((s * .86, -.62, .45 + .012 * j)) @ (Rz(0) if s > 0 else Rz(math.pi) @ Matrix.Diagonal((1, -1, 1, 1))) @ Ry(.10)); pt = [(r * math.cos(a), r * math.sin(a)) for r, A_ in ((.405, np.linspace(a0 - .27, a0 + .27, 6)), (.30, np.linspace(a0 + .27, a0 - .27, 6))) for a in A_]; plyta(f'wa{j}{L}', 'chrome', GUN, pt, .008, T_((s * .86, -.62, .456 + .012 * j)) @ (Rz(0) if s > 0 else Rz(math.pi) @ Matrix.Diagonal((1, -1, 1, 1))) @ Ry(.10), .002); PIV[f'wa{j}{L}'] = (s * .70, -.62, .42)
    # stateczniki z tyłu
    pt = [(-.02, 0), (-.30, .02), (-.44, .40), (-.30, .42), (-.10, .16)]; plyta(f'sta{L}', 'paint', RED, pt, .022, T_((s * .30, -.74, .62)) @ Ry(s * .30) @ Rz(math.pi / 2) @ Rx(math.pi / 2)); plyta(f'sta{L}', 'chrome', GUN, [(-.10, .04), (-.26, .06), (-.36, .34), (-.30, .35), (-.12, .15)], .030, T_((s * .30, -.74, .62)) @ Ry(s * .30) @ Rz(math.pi / 2) @ Rx(math.pi / 2), .003); path(f'sta{L}', 'glow', (1, .02, .03), [tuple((T_((s * .30, -.74, .62)) @ Ry(s * .30) @ Rz(math.pi / 2) @ Rx(math.pi / 2)) @ Vector(p)) for p in ((-.305, .03, 0), (-.375, .22, 0), (-.445, .40, 0))], .007, 3); cyl(f'sta{L}', 'chrome', ALU, (s * .29, -.72, .62), (s * .29, -1.02, .62), .020, .004); PIV[f'sta{L}'] = (s * .29, -.86, .62)
    # dziób: dwie połowy ostrza z grzebieniem i reflektorem
    V = [(0, 1.02, .30), (s * .30, .74, .27), (s * .40, .52, .23), (s * .10, .50, .36), (0, 1.52, .13), (s * .16, 1.10, .11), (s * .36, .70, .06), (0, .60, -.05), (0, 1.18, -.02)]; F = [(0, 4, 5, 1), (1, 5, 6, 2), (0, 1, 2, 3), (4, 8, 5), (5, 8, 7, 6)]
    me = bpy.data.meshes.new('d'); me.from_pydata([(x * 1.0, y, z) for x, y, z in V], [], [f if s > 0 else f[::-1] for f in F]); o = bpy.data.objects.new('d', me); sc.collection.objects.link(o); m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = .02; m = o.modifiers.new('b', 'BEVEL'); m.width = .008; m.segments = 2; me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); obj(f'dzi{L}', 'paint', me, RED)
    path(f'dzi{L}', 'chrome', CHR, [(s * .012, 1.50, .15), (s * .17, 1.10, .125), (s * .37, .72, .075)], .012); path(f'dzi{L}', 'glow', (.9, .95, 1), [(s * .10, 1.20, .175), (s * .19, 1.02, .20), (s * .28, .84, .215)], .012, 4); [cube(f'dzi{L}', 'chrome', GUN, (s * (.10 + .045 * k), 1.0 - .10 * k, .305 - .012 * k), (.10, .035, .02), .005, (-.25, s * .15, -s * .7)) for k in range(4)]; PIV[f'dzi{L}'] = (s * .16, .50, .26)
    # płyty osłonowe na bokach silnika, obracane i dosuwane
    for j, (y, z, a) in enumerate(((.30, .52, .25), (.04, .50, 0), (-.24, .50, -.18))): plyta(f'osl{j}{L}', 'paint' if j != 1 else 'chrome', RED if j != 1 else GUN, [(-.13, -.09), (.10, -.10), (.135, .0), (.09, .10), (-.12, .085)], .016, T_((s * (.30 + .015 * (j % 2)), y, z)) @ Rx(0) @ Rz(math.pi / 2) @ Ry(s * .22) @ Rx(math.pi / 2) @ Rz(a)); sruby(f'osl{j}{L}', [(s * (.312 + .015 * (j % 2)), y + a_, z + b_) for a_, b_ in ((-.08, -.05), (.07, .05), (.06, -.05))], (s, 0, 0), .007); PIV[f'osl{j}{L}'] = (s * .22, y, z + .10)
    # zębatki przy zawiasach
    for j, (x_, y_, z_, r_) in enumerate(((.115, -.05, .30, .062), (.12, .20, .34, .045), (.12, -.62, .43, .058))):
        cyl(f'ze{j}{L}', 'chrome', (.62, .5, .3), (s * x_, y_, z_), (s * (x_ + .022), y_, z_), r_, .003, 28); cyl(f'ze{j}{L}', 'chrome', GUN, (s * (x_ - .004), y_, z_), (s * (x_ + .03), y_, z_), r_ * .4, .003, 16); nz = int(r_ * 260)
        for k in range(nz): a = 2 * math.pi * k / nz; cube(f'ze{j}{L}', 'chrome', (.62, .5, .3), (s * (x_ + .011), y_ + math.cos(a) * r_, z_ + math.sin(a) * r_), (.020, .010, .014), .001, (a - math.pi / 2, 0, 0))
        PIV[f'ze{j}{L}'] = (s * x_, y_, z_)
# ---- dno: cztery zachodzące na siebie łuski ----
for j in range(4): y = .42 - j * .30; plyta(f'dno{j}', 'chrome', GUN if j % 2 else (.10, .105, .115), [(-.33, -.17), (.33, -.17), (.33, .10), (.20, .17), (-.20, .17), (-.33, .10)], .018, T_((0, y, .02 + .010 * (j % 2)))); [plyta(f'dno{j}', 'chrome', ALU, [(-.012, -.14), (.012, -.14), (.012, .14), (-.012, .14)], .03, T_((x_, y, .006))) for x_ in (-.2, 0, .2)]; PIV[f'dno{j}'] = (0, y - .17, .05)
# ---- dysza główna: korpus, wirnik i osiem płatków ----
DY, DZ = -.99, .40; cyl('dysza', 'chrome', GUN, (0, -.70, DZ), (0, DY, DZ), .165, .012, 40); [torus('dysza', 'chrome', ALU if k % 2 else CHR, (0, 0, 0), .168, .010, 'Z', 44, 8).data.transform(T_((0, -.76 - k * .055, DZ)) @ Rx(math.pi / 2)) for k in range(4)]; torus('dysza', 'glow', CY, (0, 0, 0), .135, .012, 'Z', 40, 8).data.transform(T_((0, DY - .008, DZ)) @ Rx(math.pi / 2)); PIV['dysza'] = (0, -.62, DZ)
for k in range(6): a = k * math.pi / 3; path('dysza', 'chrome', CHR if k % 2 else (.6, .3, .15), [(.17 * math.cos(a), -.72, DZ + .17 * math.sin(a)), (.20 * math.cos(a + .1), -.82, DZ + .20 * math.sin(a + .1)), (.172 * math.cos(a + .2), -.94, DZ + .172 * math.sin(a + .2))], .009, 5)
for k in range(8):
    a = k * math.pi / 4; m4 = T_((0, DY, DZ)) @ Ry(-a) @ T_((0, 0, .155)) @ Rx(math.pi - .10); plyta(f'plat{k}', 'chrome', (.30, .27, .25), [(-.058, 0), (.058, 0), (.044, .17), (-.044, .17)], .012, m4); plyta(f'plat{k}', 'chrome', CHR, [(-.012, .01), (.012, .01), (.008, .15), (-.008, .15)], .022, m4, .002); PIV[f'plat{k}'] = tuple(m4 @ Vector((0, 0, 0)))
# ---- turbiny w kołach: oś X, osobno dla przedniego i tylnych (węzły obracają się razem z kołem) ----
def turbina(node, c, R_, w):
    x, y, z = c; bm(node, 'chrome', CHR, lambda: O.primitive_uv_sphere_add(segments=24, ring_count=12, radius=R_ * .26, location=c, scale=(1.5, 1, 1))); torus(node, 'glow', CY, c, R_ * .30, .008, 'X', 32, 6)
    for k in range(13):
        a = 2 * math.pi * k / 13; V, F = [], []
        for j in range(6): t = j / 5; r = R_ * (.24 + .74 * t); sk = .95 - .45 * t; b = .052 + .035 * t; u = a + .35 * t; er, et = np.array([0, math.cos(u), math.sin(u)]), np.array([0, -math.sin(u), math.cos(u)]); p = np.array(c) + er * r; d = np.array([math.cos(sk), 0, 0]) * 1.0 + et * math.sin(sk); V += [tuple(p - d * b), tuple(p + d * b)]
        F = [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(5)]; me = bpy.data.meshes.new('l'); me.from_pydata(V, [], F); o = bpy.data.objects.new('l', me); sc.collection.objects.link(o); m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = .007; me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); obj(node, 'chrome', me, (.50, .52, .56))
    PIV[node] = c
def pierscien(node, c, R_, h):
    """dysza pod poziomym kołem: oś X w stronę wylotu"""
    x, y, z = c; [torus(node, 'chrome', cl, (x + dx, y, z), R_ * k, g_, 'X', 48, 8) for dx, k, g_, cl in ((.0, 1, .016, GUN), (h * .5, .94, .012, ALU), (h, .86, .014, CHR))]; torus(node, 'glow', CY, (x + h + .004, y, z), R_ * .76, .013, 'X', 44, 8); torus(node, 'glow', CY, (x + h * .6, y, z), R_ * .55, .008, 'X', 40, 6)
    for k in range(12): a = k * math.pi / 6; cyl(node, 'chrome', ALU, (x, y + math.cos(a) * R_, z + math.sin(a) * R_), (x + h, y + math.cos(a) * R_ * .86, z + math.sin(a) * R_ * .86), .009, 0, 8)
    for k in range(4): a = k * math.pi / 2; cube(node, 'chrome', GUN, (x + h * .55, y + math.cos(a) * R_ * .5, z + math.sin(a) * R_ * .5), (.012, .02, R_ * .8), .003, (a - math.pi / 2, 0, 0))
    PIV[node] = c
for n_, x_, r_ in (('turF', 6, .225), ('turT', 8, .245)): turbina(n_, (x_, 0, 1), r_, .1)
for n_, x_, r_ in (('pieF', 10, .285), ('pieT', 12, .30)): pierscien(n_, (x_, 0, 1), r_, .09)
i0 = _z.index("PIV = dict(body", _b); i1 = _z.index('\n', i0); _e = _z[_b:i0] + _z[i1:]; _e = _e.replace('primitive_plane_add(size=8, location=(0, 0, -.005))', 'primitive_plane_add(size=60, location=(0, 0, -.45))').replace('rider-mesh.json', 'hydro-mesh.json').replace('rider.json', 'hydro.json').replace("f'rider{i}.png'", "f'hydro{i}.png'")
exec(_e)
