"""Części, którymi motor zmienia się w pojazd wodny: wysuwany spod ogona silnik odrzutowy z klapami i pierścieniami, silniki boczne, teleskopowe pływaki, skrzydła, kadłub, pancerz, dziób z reaktorem, ramiona i osłony turbin w kołach. Użycie: python hydro.py <fonty> <web/assets> <roboczy> [--preview]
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

TYT, ANT, BIA, MIE = (.30, .31, .34), (.045, .048, .055), (.72, .73, .74), (.62, .34, .15); rr = np.random.default_rng(7)
def bryla(node, mat, col, V, F, b=.008, m4=None):
    """wypukła bryła z wierzchołków i ścian, ze ściętymi krawędziami"""
    me = bpy.data.meshes.new('b'); me.from_pydata([tuple(v) for v in V], [], F); o = bpy.data.objects.new('b', me); sc.collection.objects.link(o); m = o.modifiers.new('b', 'BEVEL'); m.width = b; m.segments = 2; m.limit_method = 'ANGLE'
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    if m4 is not None: me.transform(m4)
    return obj(node, mat, me, col)
def pas_(node, mat, col, prz, m4=None, b=.006, s=1):
    """bryła z kolejnych przekrojów (listy punktów o tej samej długości)"""
    m = len(prz[0]); V = [p for k in prz for p in k]; F = [tuple(range(m))[::-s], tuple(range((len(prz) - 1) * m, len(prz) * m))[::s]]
    for k in range(len(prz) - 1):
        for j in range(m): q_ = (k * m + j, k * m + (j + 1) % m, (k + 1) * m + (j + 1) % m, (k + 1) * m + j); F.append(q_ if s > 0 else q_[::-1])
    return bryla(node, mat, col, V, F, b, m4)
def drobne(node, m4, w, h, n, wys=.012, kol=(GUN, ALU, CZ_, TYT)):
    """drobne klocki, rowki i śruby na płycie, żeby powierzchnia wyglądała na maszynę"""
    for _ in range(n):
        x, y, a, b = rr.uniform(-w, w), rr.uniform(-h, h), rr.uniform(.012, .05), rr.uniform(.012, .05); z = wys * rr.uniform(.4, 1.3); o = cube(node, 'chrome', kol[rr.integers(len(kol))], (x, y, z / 2), (a, b, z), .002); o.data.transform(m4)
def tlok(node, a, b, r=.018):
    """siłownik: gruby cylinder, chromowane tłoczysko, sworznie i przewód"""
    a, b = Vector(a), Vector(b); m = a.lerp(b, .55); cyl(node, 'chrome', ANT, tuple(a), tuple(m), r, .004); cyl(node, 'chrome', CHR, tuple(a), tuple(b), r * .55, .002, 16); [cyl(node, 'chrome', ALU, tuple(a.lerp(b, t)), tuple(a.lerp(b, t + .04)), r * 1.18, .002) for t in (.02, .26, .51)]
    for p in (a, b): cyl(node, 'chrome', TYT, tuple(p + Vector((-r * 1.3, 0, 0))), tuple(p + Vector((r * 1.3, 0, 0))), r * 1.05, .003, 14)
# ================= silnik główny: wysuwa się spod ogona, unosi na wysięgnikach i rozciąga jak teleskop =================
JY, JZ = -1.02, .62; Mj = lambda y, z=JZ: T_((0, y, z)) @ Rx(math.pi / 2)      # lokalne Z patrzy do tyłu (-Y)
def tuleja(node, mat, col, y0, y1, r0, r1, gr=.02, n=48, z=JZ, x=0):
    """pusta rura o osi Y: na zewnątrz i w środku"""
    V, F = [], []
    for r_, y in ((r0, y0), (r1, y1), (r1 - gr, y1), (r0 - gr, y0)): V += [(x + r_ * math.cos(2 * math.pi * k / n), y, z + r_ * math.sin(2 * math.pi * k / n)) for k in range(n)]
    for j in range(4):
        for k in range(n): F.append((j * n + k, j * n + (k + 1) % n, ((j + 1) % 4) * n + (k + 1) % n, ((j + 1) % 4) * n + k))
    me = bpy.data.meshes.new('t'); me.from_pydata(V, [], F); return obj(node, mat, me, col)
obr = lambda node, mat, col, y, R_, r_, z=JZ, x=0, M=48: torus(node, mat, col, (0, 0, 0), R_, r_, 'Z', M, 8).data.transform(T_((x, y, z)) @ Rx(math.pi / 2))
# rdzeń: komora spalania z rurami i cewkami
tuleja('jetA', 'chrome', TYT, JY - .28, JY - .74, .235, .235, .03); [obr('jetA', 'chrome', (ALU, CHR, MIE)[k % 3], JY - .32 - k * .062, .240, .012) for k in range(7)]
for k in range(12):
    a = k * math.pi / 6; c, s_ = math.cos(a), math.sin(a); path('jetA', 'chrome', (MIE, CHR, ANT)[k % 3], [(.245 * c, JY - .28, JZ + .245 * s_), (.282 * math.cos(a + .10), JY - .42, JZ + .282 * math.sin(a + .10)), (.282 * math.cos(a + .22), JY - .58, JZ + .282 * math.sin(a + .22)), (.245 * math.cos(a + .30), JY - .74, JZ + .245 * math.sin(a + .30))], .011 if k % 2 else .016, 6)
    if k % 3 == 0: cube('jetA', 'chrome', ANT, (.268 * c, JY - .50, JZ + .268 * s_), (.07, .16, .05), .008, (0, -a, 0)); cube('jetA', 'glow', CY, (.300 * c, JY - .50, JZ + .300 * s_), (.006, .10, .012), .001, (0, -a, 0))
PIV['jetA'] = (0, JY - .5, JZ)
# wlot z wentylatorem
tuleja('jetB', 'paint', RED, JY + .06, JY - .30, .335, .315, .045, 56); obr('jetB', 'chrome', CHR, JY + .062, .314, .026, M=56); obr('jetB', 'chrome', ANT, JY - .12, .334, .010, M=56); obr('jetB', 'glow', CY, JY + .02, .286, .007, M=48)
for k in range(8): a = k * math.pi / 4 + .39; c, s_ = math.cos(a), math.sin(a); cube('jetB', 'chrome', (GUN, BIA)[k % 2], (.334 * c, JY - .13, JZ + .334 * s_), (.022, .20, .10), .006, (0, -a, 0)); sruby('jetB', [(.344 * c, JY - .06, JZ + .344 * s_), (.344 * c, JY - .20, JZ + .344 * s_)], (c, 0, s_), .008)
for k in range(5): a = k * 1.2566 + .3; c, s_ = math.cos(a), math.sin(a); cube('jetB', 'chrome', TYT, (.19 * c, JY - .23, JZ + .19 * s_), (.24, .10, .014), .004, (0, -a, 0))
PIV['jetB'] = (0, JY - .12, JZ)
bm('fan', 'chrome', CHR, lambda: O.primitive_uv_sphere_add(segments=28, ring_count=14, radius=.085, location=(0, JY - .06, JZ), scale=(1, 1.7, 1)))
for k in range(18):
    a = 2 * math.pi * k / 18; V, F = [], []
    for j in range(7): t = j / 6; r = .07 + .212 * t; sk = .55 + .62 * t; b = .046 + .014 * t; u = a + .42 * t * t; er, et = np.array([math.cos(u), 0, math.sin(u)]), np.array([-math.sin(u), 0, math.cos(u)]); p = np.array([0, JY - .09, JZ]) + er * r; d = np.array([0, math.cos(sk), 0]) + et * math.sin(sk); V += [tuple(p - d * b), tuple(p + d * b)]
    me = bpy.data.meshes.new('l'); me.from_pydata(V, [], [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(6)]); o = bpy.data.objects.new('l', me); sc.collection.objects.link(o); m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = .006; me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); obj('fan', 'chrome', me, (.46, .48, .53))
for k in range(3): cube('fan', 'glow', CY, (.05 * math.cos(k * 2.09), JY + .04, JZ + .05 * math.sin(k * 2.09)), (.05, .006, .008), 0, (0, -k * 2.09, 0))
PIV['fan'] = (0, JY - .09, JZ)
# dysza z dopalaczem i dwunastoma płatkami
tuleja('jetC', 'chrome', GUN, JY - .72, JY - .98, .268, .285, .03); [obr('jetC', 'chrome', CHR if k % 2 else ANT, JY - .76 - k * .05, .276 + .003 * k, .010) for k in range(5)]; obr('jetC', 'glow', CY, JY - .955, .225, .014); obr('jetC', 'glow', CY, JY - .88, .15, .010); tuleja('jetC', 'chrome', MIE, JY - .80, JY - .93, .12, .06, .02, 28)
for k in range(6): a = k * math.pi / 3; cube('jetC', 'chrome', ALU, (.17 * math.cos(a), JY - .88, JZ + .17 * math.sin(a)), (.17, .05, .012), .003, (0, -a, 0))
PIV['jetC'] = (0, JY - .72, JZ)
for k in range(12):
    a = k * math.pi / 6; m4 = T_((0, JY - .975, JZ)) @ Ry(-a) @ T_((0, 0, .272)) @ Rx(math.pi - .10); pt = [(-.070, 0), (.070, 0), (.056, .20), (.0, .235), (-.056, .20)]; plyta(f'plat{k}', 'chrome', (.27, .25, .24), pt, .012, m4); plyta(f'plat{k}', 'chrome', MIE if k % 2 else CHR, [(-.016, .015), (.016, .015), (.010, .19), (-.010, .19)], .024, m4, .002); plyta(f'plat{k}', 'glow', CY, [(-.044, .02), (-.038, .02), (-.030, .18), (-.036, .18)], .015, m4, .0005); PIV[f'plat{k}'] = tuple(m4 @ Vector((0, 0, 0)))
# pierścienie przyspieszające za dyszą
for j, (y_, R_) in enumerate(((-1.24, .345), (-1.40, .295), (-1.54, .245))):
    n_ = f'aku{j}'; obr(n_, 'chrome', ANT, JY + y_, R_, .020); obr(n_, 'glow', CY, JY + y_, R_ - .022, .007)
    for k in range(6 - j): a = k * 2 * math.pi / (6 - j) + j * .4; cube(n_, 'chrome', (BIA, RED, GUN)[j], (R_ * math.cos(a), JY + y_, JZ + R_ * math.sin(a)), (.055, .075, .085 - .012 * j), .010, (0, -a, 0))
    PIV[n_] = (0, JY + y_, JZ)
for k in range(3): a = k * 2.0944 + math.pi / 2; c, s_ = math.cos(a), math.sin(a); cyl(f'szy{k}', 'chrome', CHR, (.318 * c, JY - .60, JZ + .318 * s_), (.318 * c, JY - 1.52, JZ + .318 * s_), .010, .002, 12); cyl(f'szy{k}', 'chrome', ANT, (.318 * c, JY - .60, JZ + .318 * s_), (.318 * c, JY - .98, JZ + .318 * s_), .019, .003, 14); PIV[f'szy{k}'] = (.318 * c, JY - .60, JZ + .318 * s_)
# cztery klapy osłony silnika
for k in range(4):
    a0 = k * math.pi / 2 + math.pi / 4; n = 10; pr = []
    for y, R_ in ((JY - .29, .335), (JY - .36, .350), (JY - .60, .342), (JY - .73, .302)): A_ = np.linspace(a0 - .66, a0 + .66, n); pr.append([(R_ * math.cos(u), y, JZ + R_ * math.sin(u)) for u in A_] + [((R_ - .018) * math.cos(u), y, JZ + (R_ - .018) * math.sin(u)) for u in A_[::-1]])
    pas_(f'mas{k}', 'paint', RED if k in (0, 1) else BIA, pr, b=.004); c, s_ = math.cos(a0), math.sin(a0); m4 = T_((.350 * c, JY - .47, JZ + .350 * s_)) @ Ry(math.pi / 2 - a0) ; drobne(f'mas{k}', m4, .13, .08, 9); cube(f'mas{k}', 'glow', CY if k > 1 else (1, .02, .03), (.352 * c, JY - .66, JZ + .352 * s_), (.008, .012, .20), .001, (0, -a0, 0)); PIV[f'mas{k}'] = (.31 * math.cos(a0), JY - .30, JZ + .31 * math.sin(a0))
for s, L in ((-1, 'L'), (1, 'R')):
    X = lambda x: s * x
    # wysięgnik silnika
    pas_(f'bom{L}', 'chrome', ANT, [[(X(.20) - .03, y, z - w), (X(.20) + .03 + X(d), y, z - w), (X(.20) + .03 + X(d), y, z + w), (X(.20) - .03, y, z + w)] for y, z, w, d in ((-.42, .50, .055, 0), (-.80, .60, .070, .09), (-1.22, .62, .050, .13))], b=.010); cube(f'bom{L}', 'paint', RED, (X(.285), -.82, .605), (.03, .34, .07), .010, (.14, 0, X(-.20))); [cyl(f'bom{L}', 'chrome', ALU, (X(.16), y, z), (X(.33), y, z), .040, .006, 24) for y, z in ((-.44, .505), (-1.16, .62))]; drobne(f'bom{L}', T_((X(.262), -.70, .60)) @ Ry(s * math.pi / 2), .04, .14, 7); PIV[f'bom{L}'] = (X(.20), -.44, .505)
    tlok(f'tlo{L}', (X(.24), -.52, .34), (X(.31), -1.12, .52), .024); PIV[f'tlo{L}'] = (X(.24), -.52, .34)
    # ramiona tylnych kół
    cyl(f'raz{L}', 'chrome', GUN, (X(.16), -.62, .36), (X(.50), -.62, .33), .052, .006, 28); [cyl(f'raz{L}', 'chrome', ALU if k % 2 else MIE, (X(.21 + k * .05), -.62, .355 - k * .0045), (X(.228 + k * .05), -.62, .3535 - k * .0045), .061, .003, 28) for k in range(6)]; cube(f'raz{L}', 'paint', RED, (X(.34), -.545, .345), (.22, .03, .07), .010); PIV[f'raz{L}'] = (X(.16), -.62, .36)
    cyl(f'raw{L}', 'chrome', CHR, (X(.30), -.62, .345), (X(.94), -.62, .30), .034, .004, 28); cyl(f'raw{L}', 'chrome', GUN, (X(.76), -.62, .22), (X(.76), -.62, .39), .062, .010, 28); path(f'raw{L}', 'rubber', BLK, [(X(.4), -.57, .36), (X(.55), -.54, .41), (X(.74), -.56, .37)], .010); path(f'raw{L}', 'rubber', BLK, [(X(.4), -.67, .36), (X(.55), -.71, .39), (X(.74), -.68, .35)], .008); path(f'raw{L}', 'glow', CY, [(X(.40), -.658, .335), (X(.72), -.655, .312)], .006, 3); PIV[f'raw{L}'] = (X(.16), -.62, .36)
    tlok(f'tlr{L}', (X(.22), -.40, .30), (X(.74), -.56, .30), .020); PIV[f'tlr{L}'] = (X(.22), -.40, .30)
    # osłona turbiny w kole: sześć segmentów zamykających się w pierścień
    for j in range(6):
        a0 = j * math.pi / 3 + .52; A_ = np.linspace(a0 - .47, a0 + .47, 8); cx, cy, cz = X(.96), -.62, .30; pr = [[(cx + X(R_ * math.cos(u)), cy + R_ * math.sin(u), cz + z) for R_, z in ((.455, -.11), (.500, -.03), (.490, .085), (.440, .12), (.418, .06), (.420, -.09))] for u in A_]; pas_(f'wa{j}{L}', 'paint' if j % 2 == 0 else 'chrome', (RED, ANT, BIA, ANT, RED, ANT)[j], pr, b=.006, s=-s); c, s_ = X(math.cos(a0)), math.sin(a0)
        path(f'wa{j}{L}', 'glow', CY, [(cx + X(.503 * math.cos(u)), cy + .503 * math.sin(u), cz - .012) for u in A_[1:-1]], .006, 3); cube(f'wa{j}{L}', 'chrome', GUN, (cx + c * .478, cy + s_ * .478, cz + .10), (.07, .14, .035), .008, (0, 0, math.atan2(s_, c))); sruby(f'wa{j}{L}', [(cx + X(.462 * math.cos(u)), cy + .462 * math.sin(u), cz + .112) for u in (A_[1], A_[-2])], (0, 0, 1), .009); PIV[f'wa{j}{L}'] = (cx + c * .47, cy + s_ * .47, cz)
    # pływaki: cztery odcinki wysuwane jeden z drugiego
    od = ((-.10, .34, .150, .150, .15, .15, -.20, -.20), (.33, .74, .142, .112, .15, .165, -.20, -.15), (.73, 1.10, .108, .064, .165, .185, -.15, -.02), (1.09, 1.46, .060, .010, .185, .20, -.02, .13))
    for j, (y0, y1, w0, w1, g0, g1_, d0, d1) in enumerate(od):
        n_ = f'pl{j}{L}'; xs = .56 - .05 * j; pr = []
        for t in np.linspace(0, 1, 6): w, g, d, y = w0 + (w1 - w0) * t, g0 + (g1_ - g0) * t, d0 + (d1 - d0) * t, y0 + (y1 - y0) * t; x_ = xs - .05 * t; pr.append([(X(x_ + a * w), y, b) for a, b in ((-.70, g), (.50, g), (.95, g - .04), (1, (g + d) / 2 + .02), (.60, d + .04), (0, d), (-.65, d + .04), (-1, (g + d) / 2))])
        pas_(n_, 'paint', (RED, BIA, RED, RED)[j], pr, b=.007, s=-s); ym = (y0 + y1) / 2; xm = xs - .025; gm = (g0 + g1_) / 2; wm = (w0 + w1) / 2; cube(n_, 'chrome', ANT, (X(xm - .01), ym, gm + .008), (wm * 1.05, (y1 - y0) * .74, .022), .006); drobne(n_, T_((X(xm - .01), ym, gm + .018)), wm * .42, (y1 - y0) * .30, 10 - 2 * j, .018)
        path(n_, 'glow', CY, [(X(xs + w0 * 1.0 + .004), y0 + .02, (g0 + d0) / 2 + .02), (X(xm + wm * 1.0 + .004), ym, gm * .5 + (d0 + d1) / 4 + .02), (X(xs - .05 + w1 * 1.0 + .004), y1 - .02, (g1_ + d1) / 2 + .02)], .007, 4)
        for y in (y0 + .015, y1 - .015): cube(n_, 'chrome', ALU, (X(xs - .05 * (y - y0) / (y1 - y0)), y, .0 + .03 * j), (max(.03, (w0 if y < ym else w1) * 1.7), .022, .16 - .025 * j), .006)
        PIV[n_] = (X(xs), y0, 0.0)
    for y, z in ((-.02, .24), (.26, .26)): cube(f'wah{L}', 'chrome', TYT, (X(.36), y, z - .04), (.36, .055, .05), .012, (0, s * .30, 0)); tlok(f'wah{L}', (X(.16), y + .05, .36), (X(.52), y + .05, .15), .018); [cyl(f'wah{L}', 'chrome', CHR, (X(x_), y - .04, z_), (X(x_), y + .10, z_), .028, .005) for x_, z_ in ((.17, z + .02), (.54, .15))]
    PIV[f'wah{L}'] = (X(.16), .1, .30)
    # skrzydło: część wewnętrzna, wysuwana końcówka i winglet
    m4 = T_((X(.50), -.05, .20)) @ Ry(s * .10); sk = lambda *p: [(X(x), y) for x, y in p][::s]
    plyta(f'skA{L}', 'paint', RED, sk((0, .16), (.42, -.06), (.46, -.26), (.0, -.12)), .036, m4, .010); plyta(f'skA{L}', 'chrome', ANT, sk((.05, .10), (.36, -.06), (.39, -.20), (.05, -.08)), .050, m4, .004); drobne(f'skA{L}', m4 @ T_((X(.20), -.03, .024)), .12, .05, 9, .010); PIV[f'skA{L}'] = (X(.50), -.05, .20)
    m5 = T_((X(.84), -.10, .165)) @ Ry(s * .10); plyta(f'skB{L}', 'chrome', TYT, sk((0, .08), (.40, -.18), (.44, -.34), (.02, -.20)), .022, m5, .006); plyta(f'skB{L}', 'paint', BIA, sk((.10, .00), (.38, -.18), (.41, -.28), (.12, -.17)), .030, m5, .004); path(f'skB{L}', 'glow', CY, [tuple(m5 @ Vector((X(x), y, .0))) for x, y in ((.02, .078), (.21, -.045), (.40, -.170))], .008, 3); PIV[f'skB{L}'] = (X(.84), -.10, .165)
    m6 = T_((X(1.255), -.36, .115)) @ Ry(s * -1.15); plyta(f'skC{L}', 'paint', RED, sk((0, .08), (.20, -.06), (.24, -.18), (.0, -.08)), .024, m6, .006); path(f'skC{L}', 'glow', (1, .02, .03) if s < 0 else (.05, 1, .3), [tuple(m6 @ Vector((X(x), y, 0))) for x, y in ((.21, -.065), (.245, -.175))], .009, 2); PIV[f'skC{L}'] = (X(1.255), -.36, .115)
    # silniki boczne: wyjeżdżają spod ramy i obracają się do tyłu
    XJ, ZJ = X(.52), .34; tuleja(f'mjA{L}', 'chrome', ANT, -1.10, -1.52, .135, .125, .02, 36, ZJ, XJ); obr(f'mjA{L}', 'chrome', CHR, -1.10, .127, .014, ZJ, XJ, 36); [obr(f'mjA{L}', 'chrome', MIE if k % 2 else ALU, -1.20 - k * .07, .137, .008, ZJ, XJ, 36) for k in range(4)]; bm(f'mjA{L}', 'chrome', CHR, lambda: O.primitive_uv_sphere_add(segments=20, ring_count=10, radius=.05, location=(XJ, -1.13, ZJ), scale=(1, 1.9, 1))); [cube(f'mjA{L}', 'chrome', TYT, (XJ + .075 * math.cos(k * .785), -1.15, ZJ + .075 * math.sin(k * .785)), (.10, .06, .008), .002, (.5, -k * .785, 0)) for k in range(8)]
    cube(f'mjA{L}', 'paint', RED, (XJ, -1.28, ZJ + .145), (.12, .32, .03), .010); tlok(f'mjA{L}', (X(.30), -1.02, .44), (XJ, -1.30, ZJ + .12), .018); PIV[f'mjA{L}'] = (X(.32), -.98, .40)
    tuleja(f'mjB{L}', 'chrome', GUN, -1.50, -1.72, .118, .092, .018, 36, ZJ, XJ); obr(f'mjB{L}', 'glow', CY, -1.70, .075, .010, ZJ, XJ, 32); [cube(f'mjB{L}', 'chrome', CHR, (XJ + .115 * math.cos(k * 1.047), -1.60, ZJ + .115 * math.sin(k * 1.047)), (.014, .16, .03), .003, (0, -k * 1.047, 0)) for k in range(6)]; PIV[f'mjB{L}'] = (XJ, -1.50, ZJ)
    # stateczniki tylne
    m7 = T_((X(.34), -1.05, .92)) @ Ry(s * .48) @ Rz(math.pi / 2) @ Rx(math.pi / 2); pt = [(.06, 0), (-.34, .02), (-.58, .50), (-.42, .53), (-.12, .20)]; plyta(f'sta{L}', 'paint', RED, pt, .026, m7, .008); plyta(f'sta{L}', 'chrome', ANT, [(-.02, .05), (-.29, .06), (-.46, .40), (-.38, .42), (-.12, .17)], .036, m7, .004); plyta(f'sta{L}', 'paint', BIA, [(-.40, .36), (-.51, .36), (-.565, .47), (-.44, .48)], .032, m7, .003); path(f'sta{L}', 'glow', (1, .02, .03), [tuple(m7 @ Vector(p)) for p in ((-.345, .03, 0), (-.465, .27, 0), (-.585, .50, 0))], .010, 3); cyl(f'sta{L}', 'chrome', ALU, (X(.33), -1.02, .92), (X(.33), -1.38, .92), .026, .005); PIV[f'sta{L}'] = (X(.33), -1.20, .92)
    # przednie płetwy
    m8 = T_((X(.34), 1.02, .30)) @ Ry(s * -.16); plyta(f'kan{L}', 'paint', RED, sk((0, .12), (.34, -.16), (.36, -.25), (.0, -.10)), .024, m8, .007); plyta(f'kan{L}', 'chrome', GUN, sk((.04, .06), (.28, -.13), (.29, -.18), (.04, -.06)), .034, m8, .003); path(f'kan{L}', 'glow', CY, [tuple(m8 @ Vector((X(x), y, 0))) for x, y in ((.03, .098), (.33, -.150))], .006, 2); PIV[f'kan{L}'] = (X(.34), 1.0, .30)
    # dziób: boczne połowy i szczęki
    V = [(0, 1.06, .40), (.30, .78, .33), (.40, .56, .27), (.12, .52, .44), (0, 1.62, .16), (.15, 1.18, .13), (.36, .74, .08), (.05, .58, -.06), (0, 1.24, -.04)]; F = [(0, 4, 5, 1), (1, 5, 6, 2), (0, 1, 2, 3), (4, 8, 5), (5, 8, 7, 6)]
    me = bpy.data.meshes.new('d'); me.from_pydata([(X(x), y, z) for x, y, z in V], [], [f if s > 0 else f[::-1] for f in F]); o = bpy.data.objects.new('d', me); sc.collection.objects.link(o); m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = .022; m = o.modifiers.new('b', 'BEVEL'); m.width = .008; m.segments = 2; me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); obj(f'dzi{L}', 'paint', me, RED)
    path(f'dzi{L}', 'chrome', CHR, [(X(.012), 1.60, .18), (X(.16), 1.18, .15), (X(.37), .76, .095)], .014); path(f'dzi{L}', 'glow', (.9, .95, 1), [(X(.09), 1.30, .205), (X(.18), 1.08, .245), (X(.29), .86, .265)], .015, 4); [cube(f'dzi{L}', 'chrome', (ANT, BIA)[k % 2], (X(.09 + .042 * k), 1.08 - .10 * k, .385 - .013 * k), (.12, .045, .026), .006, (-.28, s * .15, -s * .7)) for k in range(5)]; PIV[f'dzi{L}'] = (X(.16), .52, .30)
    pas_(f'szc{L}', 'chrome', ANT, [[(X(.02 + a), y, z) for a, z in ((0, z0), (w, z0 + .03), (w + .03, z0 + .10), (0, z0 + .06))] for y, z0, w in ((.70, -.13, .30), (1.02, -.10, .20), (1.34, .0, .05))], b=.008, s=s); path(f'szc{L}', 'glow', CY, [(X(.35), .72, -.04), (X(.245), 1.02, -.01), (X(.10), 1.32, .07)], .007, 3); PIV[f'szc{L}'] = (X(.14), .72, -.06)
    # pancerz boczny: pięć płyt przekładanych z pozycji na pozycję
    for j, (y, z, a, w, h, cc) in enumerate(((.42, .60, .30, .15, .10, RED), (.16, .58, .05, .15, .12, ANT), (-.10, .56, -.10, .14, .11, RED), (.30, .36, .1, .16, .08, BIA), (-.02, .34, -.05, .15, .08, TYT))):
        m9 = T_((X(.33 + .02 * (j % 2)), y, z)) @ Rz(math.pi / 2) @ Ry(0) @ Rx(math.pi / 2) @ Rz(a); m9 = m9 if s > 0 else Matrix.Diagonal((-1, 1, 1, 1)) @ T_((.33 + .02 * (j % 2), y, z)) @ Rz(math.pi / 2) @ Rx(math.pi / 2) @ Rz(a)
        ob = [(-w, -h * .7), (-w * .7, -h), (w * .8, -h), (w * 1.05, -h * .1), (w * .75, h), (-w * .75, h), (-w * 1.05, h * .3)]; plyta(f'pan{j}{L}', 'paint' if cc in (RED, BIA) else 'chrome', cc, ob if s > 0 else ob, .018, m9, .005); plyta(f'pan{j}{L}', 'chrome', GUN, [(x * .62, yy * .60) for x, yy in ob], .030, m9, .003); drobne(f'pan{j}{L}', m9 @ T_((0, 0, .014)), w * .42, h * .38, 5, .010); plyta(f'pan{j}{L}', 'glow', CY, [(-w * .7, -h * .86), (w * .7, -h * .86), (w * .7, -h * .78), (-w * .7, -h * .78)], .021, m9, .0005); PIV[f'pan{j}{L}'] = (X(.24), y, z)
    # zębatki, cewki i kolumny przy zawiasach
    for j, (x_, y_, z_, r_) in enumerate(((.115, -.05, .30, .070), (.12, .20, .34, .050), (.12, -.62, .43, .064), (.20, -.30, .24, .045))):
        cyl(f'ze{j}{L}', 'chrome', (.62, .5, .3), (X(x_), y_, z_), (X(x_ + .024), y_, z_), r_, .003, 28); cyl(f'ze{j}{L}', 'chrome', GUN, (X(x_ - .004), y_, z_), (X(x_ + .034), y_, z_), r_ * .4, .003, 16); nz = int(r_ * 260)
        for k in range(nz): a = 2 * math.pi * k / nz; cube(f'ze{j}{L}', 'chrome', (.62, .5, .3), (X(x_ + .012), y_ + math.cos(a) * r_, z_ + math.sin(a) * r_), (.022, .010, .014), .001, (a - math.pi / 2, 0, 0))
        PIV[f'ze{j}{L}'] = (X(x_), y_, z_)
    cyl(f'cew{L}', 'chrome', ANT, (X(.27), .46, .18), (X(.27), .84, .20), .030, .004, 20); [torus(f'cew{L}', 'chrome' if k % 2 else 'glow', MIE if k % 2 else CY, (0, 0, 0), .044 if k % 2 else .036, .009, 'Z', 28, 8).data.transform(T_((X(.27), .50 + k * .036, .182 + k * .002)) @ Rx(math.pi / 2)) for k in range(9)]; PIV[f'cew{L}'] = (X(.27), .46, .18)
    # tarcze przed łapami
    m9 = T_((X(.30), .74, .74)) @ Rz(-s * .55) @ Rx(-.55); plyta(f'tar{L}', 'paint', RED, sk((-.10, -.14), (.11, -.12), (.15, .05), (.06, .17), (-.10, .12)), .020, m9, .006); plyta(f'tar{L}', 'chrome', ANT, sk((-.06, -.10), (.07, -.09), (.10, .03), (.04, .11), (-.06, .08)), .030, m9, .003); plyta(f'tar{L}', 'glow', CY, sk((-.085, .085), (.05, .145), (.052, .155), (-.085, .095)), .026, m9, .0005); PIV[f'tar{L}'] = (X(.24), .62, .62)
# ================= kadłub: trzy odcinki dna wyjeżdżające spod ramy =================
for j, (y0, y1, w0, w1, k0, k1) in enumerate(((.14, .86, .30, .16, -.24, -.12), (-.42, .16, .32, .30, -.25, -.24), (-1.00, -.40, .27, .32, -.16, -.25))):
    pr = [[(-w, y, .06), (-w, y, -.05), (-w * .55, y, (kz - .05) * .62), (0, y, kz), (w * .55, y, (kz - .05) * .62), (w, y, -.05), (w, y, .06)] for y, w, kz in ((y0, w0, k0) if j != 0 else (y0, .30, k0), ((y0 + y1) / 2, (w0 + w1) / 2 + .01, (k0 + k1) / 2 - .01), (y1, w1, k1))]
    pas_(f'kad{j}', 'chrome', (TYT, ANT, TYT)[j], pr, b=.010, s=-1); [cube(f'kad{j}', 'paint', RED, (x_, (y0 + y1) / 2, .0), (.016, (y1 - y0) * .8, .06), .005) for x_ in (-(w0 + w1) / 2 - .010, (w0 + w1) / 2 + .010)]; [path(f'kad{j}', 'glow', CY, [(x_ * (w0 + .012), y0 + .06, -.045), (x_ * (w1 + .012), y1 - .06, -.045)], .006, 2) for x_ in (-1, 1)]
    for t in (.2, .5, .8): y = y0 + (y1 - y0) * t; w = w0 + (w1 - w0) * t; cube(f'kad{j}', 'chrome', ALU, (0, y, .066), (w * 1.7, .05, .022), .006)
    PIV[f'kad{j}'] = (0, (y0 + y1) / 2, 0)
# reaktor na dziobie i przesłona z sześciu płytek
cyl('rea', 'chrome', ANT, (0, .86, .36), (0, .90, .50), .125, .010, 40); torus('rea', 'chrome', CHR, (0, 0, 0), .118, .014, 'Z', 40, 8).data.transform(T_((0, .90, .50)) @ Rx(-.28)); torus('rea', 'glow', CY, (0, 0, 0), .080, .013, 'Z', 40, 8).data.transform(T_((0, .905, .51)) @ Rx(-.28)); bm('rea', 'glow', (.5, .95, 1), lambda: O.primitive_uv_sphere_add(segments=20, ring_count=10, radius=.040, location=(0, .905, .515))); PIV['rea'] = (0, .88, .40)
for k in range(6): a = k * math.pi / 3; m4 = T_((0, .912, .522)) @ Rx(-.28) @ Rz(a) @ T_((.118, 0, 0)); plyta(f'iri{k}', 'chrome', GUN if k % 2 else TYT, [(.012, -.062), (.012, .062), (-.108, .004), (-.06, -.036)], .010, m4, .002); PIV[f'iri{k}'] = tuple(m4 @ Vector((0, 0, 0)))
# owiewka: rama z trzech łuków, wyrasta z dziobu
for j, (y_, z_, w_, h_) in enumerate(((.86, .52, .26, .22), (.80, .60, .29, .27), (.74, .68, .31, .31))): path(f'wiz{j}', 'chrome', ANT, [(-w_, y_ - .10, z_ - .04), (-w_ * .86, y_ - .02, z_ + h_ * .55), (0, y_ + .02, z_ + h_), (w_ * .86, y_ - .02, z_ + h_ * .55), (w_, y_ - .10, z_ - .04)], .012, 12); path(f'wiz{j}', 'glow', CY, [(-w_ * .93, y_ - .055, z_ + .06), (-w_ * .80, y_ - .01, z_ + h_ * .58), (0, y_ + .032, z_ + h_ + .012), (w_ * .80, y_ - .01, z_ + h_ * .58), (w_ * .93, y_ - .055, z_ + .06)], .0045, 12); PIV[f'wiz{j}'] = (0, y_ - .10, z_ - .04)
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
