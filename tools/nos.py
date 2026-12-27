"""Rzeczy trybu Nocny Nos: osiem zgub, cztery znaleziska z fałszywych tropów i kopczyk ziemi.
Użycie: python nos.py <fonty> <web/assets> <roboczy> [--preview]. Przedmioty stoją w zerze, przód patrzy w −Y; są trochę większe niż naprawdę, żeby było je widać w pysku."""
import sys
from pathlib import Path
_q = (Path(__file__).parent / 'bieg.py').read_text(); _k = (Path(__file__).parent / 'kurier.py').read_text(); _r = (Path(__file__).parent / 'rekwizyty.py').read_text(); exec(_r[_r.index('_z = (Path'):_r.index('# ---- brama startowa')])
import random; random.seed(23)
exec(_q[_q.index('CZE, BIE'):_q.index('def pasy(')]); RZ_ = lambda a: Matrix.Rotation(a, 4, 'Z'); exec(_k[_k.index('def lapka('):_k.index("nowy('pizza')")])
def kula(c, r, col, mat='cloth', s=(1, 1, 1), n=28): return bm(N_, mat, col, lambda: O.primitive_uv_sphere_add(segments=n, ring_count=n * 2 // 3, radius=r, location=c, scale=s))
def krag_(r, n=32, x=0, y=0): return [(x + r * math.cos(t), y + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]
ZLO, SRE, SKO, KRE = (.80, .52, .14), (.74, .75, .78), (.20, .085, .035), (.80, .72, .56)
# ================= zguby =================
nowy('klucze')
torus(N_, 'chrome', SRE, (0, 0, .012), .036, .0028, 'Z', 40, 8)
for a, col, L in ((.35, ZLO, .070), (1.25, SRE, .078), (2.2, ZLO, .064)):
    m = RZ_(a) @ T_((.050, 0, .010 + a * .004)); plyta(N_, 'chrome', col, krag_(.022, 28, .010), .005, m, .0012); cyl(N_, 'cloth', (.02, .02, .02), tuple(m @ Vector((.000, 0, -.0032))), tuple(m @ Vector((.000, 0, .0032))), .006, 0, 14)
    plyta(N_, 'chrome', col, [(.028, -.006), (.030 + L, -.006), (.036 + L, 0), (.030 + L, .007), (.022 + L, .007), (.018 + L, .013), (.011 + L, .008), (.005 + L, .014), (L - .003, .008), (.028, .007)], .0042, m, .0008)
m = RZ_(-1.6) @ T_((.066, 0, .011)); plyta(N_, 'leather', (.62, .03, .05), krag_(.030, 40), .009, m, .003); lapka(m @ T_((0, 0, .005)) @ RZ_(math.pi / 2), .026, BIE, .0012); torus(N_, 'chrome', SRE, tuple(m @ Vector((-.030, 0, 0))), .008, .0016, 'Z', 18, 6)
nowy('mis')
MI, MJ = (.46, .27, .12), (.74, .56, .36)
kula((0, .004, .100), .078, MI, s=(1, .90, 1.08)); kula((0, -.048, .098), .050, MJ, s=(.95, .55, 1.05)); kula((0, -.006, .228), .070, MI, s=(1.06, .94, .96)); kula((0, -.064, .212), .034, MJ, s=(1.1, .85, .80)); kula((0, -.092, .222), .0115, (.03, .02, .018), 'leather', (1.25, .8, .8))
path(N_, 'cloth', (.05, .03, .02), [(-.016, -.088, .200), (-.007, -.093, .197), (0, -.093, .206), (.007, -.093, .197), (.016, -.088, .200)], .0016, 6)
for s in (-1, 1):
    kula((s * .056, .004, .284), .027, MI, s=(1, .55, 1)); kula((s * .056, -.010, .283), .018, MJ, s=(1, .45, 1)); kula((s * .026, -.063, .243), .0095, (.012, .010, .010), 'paint'); kula((s * .0235, -.0715, .2465), .0026, (.9, .9, .9), 'paint')
    kula((s * .086, -.028, .128), .029, MI, s=(1.55, .95, .95)); kula((s * .118, -.046, .108), .024, MI); kula((s * .052, -.076, .034), .037, MI, s=(.92, 1.5, .92)); kula((s * .054, -.128, .038), .032, MJ, s=(.92, .40, 1.0))
    bm(N_, 'cloth', (.62, .03, .05), lambda: O.primitive_uv_sphere_add(segments=20, ring_count=12, radius=.024, location=(s * .026, -.072, .166), scale=(1.15, .42, .72), rotation=(0, s * .35, 0)))
kula((0, -.080, .166), .010, (.70, .05, .07)); torus(N_, 'cloth', (.62, .03, .05), (0, -.004, .170), .052, .0075, 'Z', 36, 8); path(N_, 'cloth', (.20, .11, .05), [(0, -.0755, .150), (.0015, -.0815, .125), (0, -.0820, .095), (0, -.0750, .060)], .0011, 6)
nowy('portfel')
for z, d in ((.006, 0), (.0165, .003)): cube(N_, 'leather', SKO, (0, d, z), (.120, .098, .0095), .004)
cube(N_, 'leather', (.10, .045, .02), (0, .0515, .0115), (.120, .008, .019), .004); [cube(N_, 'cloth', (.58, .38, .20), (x, y, .0216), sz, 0) for x, y, sz in [(-.052 + i * .0104, q * .044, (.0058, .0011, .0008)) for i in range(11) for q in (-1, 1)] + [(q * .055, -.036 + i * .0104, (.0011, .0058, .0008)) for i in range(8) for q in (-1, 1)]]
cube(N_, 'cloth', (.42, .56, .46), (.006, -.012, .0113), (.106, .094, .0016), 0, (0, 0, .05)); cube(N_, 'paint', (.03, .16, .42), (-.012, -.008, .0128), (.085, .094, .0012), .0004, (0, 0, -.03)); lapka(T_((.030, -.018, .0214)), .016, (.42, .24, .12), .0008, 'leather')
nowy('telefon')
cube(N_, 'paint', (.012, .013, .016), (0, 0, .0062), (.082, .168, .0115), .0052); cube(N_, 'glow', (.10, .42, .95), (0, .002, .01215), (.072, .148, .0006), 0); cube(N_, 'glow', (.95, .95, .95), (0, .040, .0127), (.044, .013, .0005), 0); cube(N_, 'glow', (.95, .30, .55), (0, .002, .0127), (.056, .030, .0005), 0)
[cube(N_, 'glow', (.95, .85, .35) if (i + j) % 2 else (.35, .95, .55), (-.021 + i * .014, -.032 - j * .016, .0127), (.0095, .0095, .0005), 0) for i in range(4) for j in range(2)]; cube(N_, 'chrome', GUN, (.0415, .028, .0062), (.0018, .024, .0045), .0006)
nowy('okulary')
for s in (-1, 1):
    m = T_((s * .036, 0, .030)) @ Rx(math.pi / 2); o = torus(N_, 'paint', (.16, .05, .015), (0, 0, 0), .0285, .0042, 'Z', 44, 10); o.data.transform(m); plyta(N_, 'chrome', (.24, .30, .36), krag_(.027, 36), .0016, m, 0)
    path(N_, 'paint', (.16, .05, .015), [(s * .066, 0, .038), (s * .073, .012, .038), (s * .073, .080, .036), (s * .070, .118, .028), (s * .067, .136, .010)], .0032, 8); cube(N_, 'chrome', ZLO, (s * .068, .002, .038), (.009, .007, .008), .001)
path(N_, 'paint', (.16, .05, .015), [(-.0095, 0, .036), (-.005, -.001, .041), (.005, -.001, .041), (.0095, 0, .036)], .0034, 6)
nowy('kapelusz')
FIL = (.30, .17, .085); PR_ = [(.000, .128), (.034, .126), (.060, .130), (.078, .124), (.086, .108), (.089, .060), (.093, .020), (.100, .012), (.128, .010), (.156, .015), (.168, .022), (.170, .019), (.156, .009), (.126, .003), (.098, .003), (.086, .008)]
def obrot(P, col, mat='cloth', n=56, sx=1., wgn=0.):
    V = [(r * math.cos(t) * sx * (1 - wgn * max(0, h - .09) * abs(math.sin(t)) * 6), r * math.sin(t) * 1.12, h - (.020 * math.exp(-(r * math.cos(t) / .026) ** 2) if wgn and r < .07 else 0) + (.010 * math.cos(2 * t) if wgn and r > .11 else 0)) for r, h in P for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    F = [((i + 1) * n + k, (i + 1) * n + (k + 1) % n, i * n + (k + 1) % n, i * n + k) for i in range(len(P) - 1) for k in range(n)]; me = bpy.data.meshes.new('o'); me.from_pydata(V, [], F); me.update()
    def fn(): ob = bpy.data.objects.new('o', me); bpy.context.collection.objects.link(ob); bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
    return bm(N_, mat, col, fn)
obrot(PR_, FIL, wgn=1.); obrot([(.0905, .046), (.0925, .046), (.0950, .020), (.0930, .018)], (.42, .05, .06)); cube(N_, 'cloth', (.42, .05, .06), (.092, 0, .034), (.008, .034, .026), .003); path(N_, 'cloth', (.70, .66, .58), [(.096, .004, .036), (.103, .022, .070), (.100, .050, .112)], .0024, 6)
nowy('aparat')
cube(N_, 'leather', (.028, .028, .030), (0, 0, .043), (.148, .044, .062), .008); cube(N_, 'chrome', SRE, (0, 0, .083), (.148, .044, .024), .006); cube(N_, 'chrome', SRE, (0, -.002, .101), (.048, .040, .022), .006); cube(N_, 'glow', (.75, .85, 1), (0, -.0225, .102), (.022, .001, .010), 0)
for r, a, b, c in ((.034, -.018, -.034, CZ_), (.031, -.034, -.052, GUN), (.029, -.052, -.062, CZ_)): cyl(N_, 'chrome', c, (0, a, .047), (0, b, .047), r, .0015, 40)
torus_ = torus(N_, 'chrome', SRE, (0, 0, 0), .0285, .0014, 'Z', 40, 6); torus_.data.transform(T_((0, -.062, .047)) @ Rx(math.pi / 2)); bm(N_, 'paint', (.03, .015, .07), lambda: O.primitive_uv_sphere_add(segments=28, ring_count=14, radius=.024, location=(0, -.056, .047), scale=(1, .42, 1)))
for x, r, h in ((-.050, .013, .010), (.045, .012, .008), (.062, .005, .010)): cyl(N_, 'chrome', SRE, (x, 0, .094), (x, 0, .096 + h), r, .001, 26)
path(N_, 'leather', SKO, [(-.074, 0, .086), (-.100, .02, .070), (-.110, .07, .012), (-.040, .115, .006), (.050, .110, .006), (.112, .06, .012), (.100, .015, .070), (.074, 0, .086)], .0048, 12); lapka(T_((-.053, -.0226, .045)) @ Rx(math.pi / 2), .012, ZLO, .0008, 'chrome')
nowy('obraczka')
VEL = (.13, .012, .10); cube(N_, 'cloth', VEL, (0, 0, .020), (.074, .070, .040), .008); cube(N_, 'cloth', (.86, .82, .78), (0, -.001, .0395), (.060, .056, .006), .003); cube(N_, 'cloth', VEL, (0, .046, .072), (.074, .030, .066), .008, (-.32, 0, 0)); cube(N_, 'cloth', (.86, .82, .78), (0, .030, .070), (.058, .006, .050), .002, (-.32, 0, 0))
o = torus(N_, 'chrome', (.95, .62, .16), (0, 0, 0), .0165, .0026, 'Z', 48, 12); o.data.transform(T_((0, -.002, .055)) @ Rx(math.pi / 2)); bm(N_, 'chrome', (.92, .96, 1), lambda: O.primitive_ico_sphere_add(subdivisions=1, radius=.0085, location=(0, -.002, .0790))); bm(N_, 'glow', (.80, .92, 1), lambda: O.primitive_ico_sphere_add(subdivisions=1, radius=.0050, location=(0, -.0065, .0800))); cyl(N_, 'chrome', (.95, .62, .16), (0, -.002, .070), (0, -.002, .0765), .0035, 0, 12, .0065)
# ================= znaleziska z fałszywych tropów =================
nowy('kielbasa')
KB = (.42, .10, .045); P_ = [(.085 * math.cos(t), .085 * math.sin(t), .021 + .003 * math.sin(3 * t)) for t in np.linspace(.35, 5.93, 22)]; path(N_, 'paint', KB, P_, .0195, 5)
for i in (0, -1): kula(P_[i], .0190, KB, 'paint'); d = Vector(P_[i]) - Vector(P_[1 if i == 0 else -2]); d.normalize(); cyl(N_, 'cloth', (.62, .42, .28), tuple(Vector(P_[i]) + d * .014), tuple(Vector(P_[i]) + d * .034), .006, .001, 10, .009)
path(N_, 'cloth', (.86, .82, .74), [(P_[0][0] + .024, P_[0][1] + .010, .022), (.115, .012, .040), (.118, -.010, .036), (P_[-1][0] + .024, P_[-1][1] - .010, .022)], .0020, 8)
nowy('but')
BU, POD = (.155, .080, .038), (.045, .035, .030); S_B = [(-.045, -.150), (-.020, -.168), (.022, -.166), (.046, -.140), (.050, -.090), (.040, -.020), (.042, .060), (.030, .104), (0, .116), (-.030, .104), (-.040, .060), (-.036, -.020), (-.048, -.090)]
plyta(N_, 'rubber', POD, S_B, .022, T_((0, 0, .011)), .003); cube(N_, 'rubber', POD, (0, .078, .012), (.074, .070, .024), .008); kula((0, -.098, .045), .046, BU, 'leather', (1.0, 1.45, .80)); kula((0, -.010, .062), .044, BU, 'leather', (.92, 1.9, 1.0)); kula((0, .066, .062), .044, BU, 'leather', (.92, 1.05, 1.05))
cyl(N_, 'leather', BU, (0, .056, .060), (0, .064, .188), .044, .004, 28, .050); torus(N_, 'leather', (.24, .14, .07), (0, .064, .190), .049, .006, 'Z', 32, 8); cyl(N_, 'cloth', (.02, .015, .012), (0, .064, .186), (0, .064, .1915), .044, 0, 28)
for i in range(5): z = .082 + i * .020; y = -.040 + i * .012 + (.018 if i > 2 else 0); path(N_, 'cloth', (.62, .55, .42), [(-.026, y + .016, z), (0, y - .002, z + .010), (.026, y + .016, z + .002)], .0026, 6)
path(N_, 'cloth', (.62, .55, .42), [(.02, .020, .165), (.055, .000, .13), (.070, -.02, .06), (.075, -.05, .006), (.10, -.09, .004)], .0024, 8); cube(N_, 'cloth', (.36, .30, .14), (-.030, -.105, .066), (.030, .034, .004), .001, (.2, -.6, .2))
nowy('kosc')
path(N_, 'cloth', KRE, [(-.075, 0, .022), (-.03, .002, .020), (.03, -.002, .020), (.075, 0, .022)], .0150, 6); [kula((s * .086, q * .0165, .022), .0200, KRE, s=(1.05, 1, .95)) for s in (-1, 1) for q in (-1, 1)]
nowy('kaczka')
ZK = (.92, .60, .03); kula((0, .012, .045), .056, ZK, 'paint', (.92, 1.22, .82)); kula((0, -.036, .112), .039, ZK, 'paint'); bm(N_, 'paint', ZK, lambda: O.primitive_cone_add(vertices=28, radius1=.034, radius2=.006, depth=.055, location=(0, .080, .068), rotation=(-1.0, 0, 0))); kula((0, -.078, .104), .017, (.86, .22, .02), 'paint', (1.15, 1.15, .42))
for s in (-1, 1): kula((s * .046, .018, .056), .030, (.84, .52, .02), 'paint', (.42, 1.25, .80)); kula((s * .0175, -.0665, .125), .0068, (.012, .012, .014), 'paint'); kula((s * .0170, -.0725, .1275), .0020, (.95, .95, .95), 'paint')
# ================= kopczyk świeżej ziemi =================
nowy('kopczyk')
def fk():
    O.primitive_uv_sphere_add(segments=56, ring_count=30, radius=1); ob = bpy.context.object
    for v in ob.data.vertices:
        a = math.atan2(v.co.y, v.co.x); r = math.hypot(v.co.x, v.co.y); sz = .10 * math.sin(a * 3 + 1) + .06 * math.sin(a * 7) + .04 * math.sin(a * 13 + r * 5); v.co.z = max(-.05, v.co.z) * (.15 + .025 * math.sin(v.co.x * 11) * math.cos(v.co.y * 9)) + (random.uniform(-.011, .011) + .010 * math.sin(v.co.x * 47 + v.co.y * 31) * math.sin(v.co.y * 53)) * (1 if v.co.z > .01 else .2); v.co.x *= .36 * (1 + sz); v.co.y *= .34 * (1 + sz)
bm(N_, 'cloth', (.15, .088, .048), fk)
for i in range(120):
    a, r = random.uniform(0, 6.28), .40 * math.sqrt(random.random()) + .04; z = max(0, .15 * (1 - (r / .36) ** 2)); g = random.uniform(.008, .030); bm(N_, 'cloth', random.choice([(.17, .10, .055), (.11, .068, .040), (.21, .14, .08), (.24, .20, .15)]), lambda: O.primitive_ico_sphere_add(subdivisions=1, radius=g, location=(r * math.cos(a), r * math.sin(a), z + g * .3), rotation=(a, r * 9, 0), scale=(1, .8, .75)))
for i in range(14): a = random.uniform(0, 6.28); r = random.uniform(.16, .36); path(N_, 'cloth', random.choice([(.13, .20, .04), (.32, .22, .07)]), [(r * math.cos(a), r * math.sin(a), .03), ((r + .03) * math.cos(a), (r + .03) * math.sin(a), .10), ((r + .08) * math.cos(a + .2), (r + .08) * math.sin(a + .2), .12)], .0022, 4)
_f = _q[_q.index('for o in WSZ: o.data.transform'):].replace("'bieg-mesh.json'", "'nos-mesh.json'").replace("'bieg.json'", "'nos.json'").replace("f'bieg{i}.png'", "f'nos{i}.png'")
_i = _f.index('_e = kadry('); _f = _f[:_i] + "_e = kadry(_e, [((K_[q][0] + d * .45, -d, d * .75 + z), (K_[q][0], 0, z), 30) for q, d, z in (('klucze', .42, .01), ('mis', .9, .14), ('portfel', .45, .01), ('telefon', .5, .01), ('okulary', .5, .03), ('kapelusz', .9, .06), ('aparat', .6, .05), ('obraczka', .42, .04), ('kielbasa', .6, .02), ('but', .75, .08), ('kosc', .5, .02), ('kaczka', .6, .07), ('kopczyk', 1.6, .05))])\n" + _f[_f.index('\n', _i) + 1:]
exec(_f)
