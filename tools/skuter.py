"""Lewitujący skuter: jeździ nim Mila (panel z łapą przed siodłem) i roboty (kierownica). Trzy pierścienie nośne z wiatrakami, szkło, neony, kocie uszy na owiewce.
Użycie: python skuter.py <fonty> <web/assets> <roboczy> [--lekki] [--preview]. Narzędzia do brył, wypalanie cienia i zapis pochodzą z rider.py i hydro.py. Przód: +Y, Z w górę."""
import sys
from pathlib import Path
_z = (Path(__file__).parent / 'rider.py').read_text(); _a, _b = _z.index('RED, BLK'), _z.index('# ---- AO do wierzchołków ----'); exec(_z[:_a])
LAK, BLK, CHR, GUN, ALU, CZ_ = (.60, .60, .62), (.02, .02, .022), (.8, .8, .82), (.16, .165, .18), (.42, .42, .44), (.05, .05, .055); CY, MA, HOT = (.05, .8, 1), (1, .08, .55), (1, .02, .03); PIV = {}
_h = (Path(__file__).parent / 'hydro.py').read_text(); exec(_h[_h.index('def plyta('):_h.index('# ================= silnik główny')])
exec(_h[_h.index('JY, JZ ='):_h.index('# rdzeń: komora')])
# ---- skorupa: owiewka z przodu, podest, zadupek; barwę lakieru nadaje gra ----
lo, h = (-.50, -1.0, .10), .0115; P = grid(lo, (.50, 1.02, 1.12), h); S_ = P.copy(); S_[..., 0] = np.abs(S_[..., 0])
f = cone(S_, (0, .60, .30), (0, .40, .84), .15, .115, (1.35, .60, 1))
f = smin(f, cone(S_, (0, .62, .42), (0, .92, .36), .13, .045, (1.25, 1, .62)), .09)
f = smin(f, cone(S_, (.10, .44, .80), (.17, .30, .96), .055, .018, (.62, 1, 1)), .05)      # kocie uszy
f = smin(f, cone(S_, (0, .50, .27), (0, -.20, .25), .12, .15, (1.55, 1, .42)), .08)
f = smin(f, cone(S_, (0, -.14, .36), (0, -.46, .50), .13, .165, (1.15, 1, .80)), .10)
f = smin(f, cone(S_, (0, -.46, .52), (0, -.92, .66), .155, .045, (1.15, 1, .62)), .09)
f = smin(f, cone(S_, (.14, -.40, .36), (.34, -.62, .30), .085, .05, (1, 1.4, .7)), .09)
f = -smin(-f, np.linalg.norm((S_ - np.array([0, -.30, .80])) * [.62, .62, 1], axis=-1) - .175, .035)      # siodło
def lak(v): c = np.tile(LAK, (len(v), 1)); x = np.abs(v[:, 0]); c[(v[:, 2] < .235)] = (.03, .03, .035); c[(x > .225) & (v[:, 1] < -.35)] = (.035, .035, .04); return c
mesh_sdf('kor', 'paint', f, lo, h, lak, .42)
from scipy.ndimage import map_coordinates
SD = lambda q: map_coordinates(f, ((np.atleast_2d(q) - np.array(lo)) / h).T, order=1, mode='nearest')
def na(p, cel, od=.0035):
    """punkt na skorupie: od p w stronę celu"""
    p, cel = np.array(p, float), np.array(cel, float); d = (cel - p) / np.linalg.norm(cel - p); T = np.arange(0, 1.1, .002); w = SD(p + d * T[:, None]) < 0; k = T[w.argmax()] if w.any() else 0; return tuple(p + d * (k - od))
def pasek(mat, col, pk, sz, od=.004):
    """wstęga leżąca na skorupie; pk: pary (skąd, dokąd) promieni"""
    L = [np.array(na(a, b, od)) for a, b in pk]; V, F = [], []
    for k, p in enumerate(L):
        t = L[min(k + 1, len(L) - 1)] - L[max(k - 1, 0)]; n = np.array(pk[k][0]) - np.array(pk[k][1]); b = np.cross(t, n); b /= np.linalg.norm(b) + 1e-9
        for q in (-1, -.33, .33, 1): e = p + b * sz * q; V.append(tuple(na(e + n / np.linalg.norm(n) * .2, e - n / np.linalg.norm(n) * .2, od)))
    for k in range(len(L) - 1):
        for j in range(3): F.append((k * 4 + j, k * 4 + j + 1, (k + 1) * 4 + j + 1, (k + 1) * 4 + j))
    me = bpy.data.meshes.new('ps'); me.from_pydata(V, [], F); me.update()
    if np.dot(np.array(me.polygons[0].normal), np.array(pk[0][0]) - np.array(pk[0][1])) < 0: me.flip_normals()
    return obj('kor', mat, me, col)
_pz = [((0, 1.3, z + .10), (0, .3, z)) for z in np.linspace(.36, .92, 26)]; pasek('paint', (.025, .025, .03), _pz, .034); [pasek('chrome', CHR, [((s * .044, a[1], a[2]), (s * .044, b[1], b[2])) for a, b in _pz], .0035, .005) for s in (-1, 1)]
f2 = cone(P, (0, -.16, .60), (0, -.42, .625), .135, .16, (1.05, 1, .34)); f2 = smin(f2, cone(P, (0, -.48, .65), (0, -.56, .76), .12, .10, (1.15, .36, .9)), .05); mesh_sdf('kor', 'leather', f2, lo, h, (.045, .04, .05), .4)
[path('kor', 'glow', CY, [(s * .150, -.10, .628), (s * .172, -.30, .640), (s * .150, -.50, .676)], .0045, 4) for s in (-1, 1)]
# reflektor: para kocich oczu i świetlny wąs
for s in (-1, 1):
    def oko(skala, mat, col, od):
        n_ = 14; g = lambda u, w: na((s * (.092 + .046 * u * skala), 1.35, .585 + (.026 * w * skala) + .012 * u), (s * (.092 + .046 * u * skala), .3, .545 + (.026 * w * skala) + .012 * u), od); V = [g(0, 0)] + [g(math.copysign(abs(math.cos(a)) ** 1.1, math.cos(a)), math.sin(a) * (1 - .55 * abs(math.cos(a)))) for a in (2 * math.pi * k / 28 for k in range(28))]; F = [(0, 1 + k, 1 + (k + 1) % 28)[::s] for k in range(28)]
        me = bpy.data.meshes.new('o'); me.from_pydata(V, [], F); me.update()
        if me.polygons[0].normal.y < 0: me.flip_normals()
        obj('kor', mat, me, col)
    oko(1.28, 'chrome', CZ_, .006); oko(1, 'glow', (.88, .97, 1), .010)
    for k in range(3): pasek('glow', CY, [((s * (.05 + .32 * t), 1.25 - .55 * t, .455 - .030 * k + .030 * t), (0, .62, .44 - .034 * k)) for t in np.linspace(.12, .80, 12)], .0034, .004)
    # boki: pas świetlny, płyty, śruby, wlot, podnóżek
    pasek('glow', MA, [((s * .6, y, z), (0, y, z)) for y, z in zip(np.linspace(.52, -.34, 26), np.interp(np.linspace(.52, -.34, 26), [-.34, -.15, .52], [.40, .285, .285]))], .0060); pasek('glow', CY, [((s * .6, y, z), (0, y, z)) for y, z in zip(np.linspace(-.36, -.84, 16), np.linspace(.56, .655, 16))], .0045)
    m = T_((s * .215, .10, .315)) @ Rz(math.pi / 2) @ Rx(math.pi / 2); plyta('kor', 'chrome', ANT, [(-.26, -.022), (.24, -.022), (.28, .020), (-.22, .024)], .014, m, .003); drobne('kor', T_((s * .17, .10, .318)), .035, .20, 12, .016)
    cube('kor', 'rubber', BLK, (s * .11, .16, .315), (.14, .40, .012), .003); [cube('kor', 'rubber', (.035,) * 3, (s * .11, .0 + k * .036, .323), (.125, .010, .008), .002) for k in range(9)]
    for k in range(5): cube('kor', 'chrome', TYT, (s * .205, -.255 - k * .030, .475 + k * .008), (.030, .010, .075), .002, (0, 0, s * .4))
    # wydech plazmowy pod zadupkiem
    tuleja('kor', 'chrome', TYT, -.66, -.93, .070, .060, .010, 28, .475, s * .105); obr('kor', 'chrome', MIE, -.74, .070, .007, .475, s * .105, 28); obr('kor', 'chrome', CHR, -.93, .057, .006, .475, s * .105, 28); obr('kor', 'glow', CY, -.90, .036, .007, .475, s * .105, 24)
    # wahacz tylnego pierścienia i przewody
    tlok('kor', (s * .17, -.36, .33), (s * .30, -.50, .20), .017); path('kor', 'rubber', BLK, [(s * .13, -.30, .28), (s * .22, -.36, .20), (s * .30, -.46, .19)], .009); path('kor', 'chrome', MIE, [(s * .15, -.62, .36), (s * .22, -.66, .30), (s * .30, -.62, .22)], .006)
path('kor', 'glow', HOT, [(-.11, -.905, .655), (0, -.945, .668), (.11, -.905, .655)], .008, 8); cube('kor', 'chrome', ANT, (0, -.90, .57), (.20, .014, .075), .004, (.25, 0, 0))
# ogon: antena z neonową kulką
path('kor', 'chrome', CHR, [(.06, -.84, .66), (.10, -.98, .90), (.07, -1.10, 1.16), (.10, -1.13, 1.30)], .0045, 8); bm('kor', 'glow', MA, lambda: O.primitive_uv_sphere_add(segments=14, ring_count=8, radius=.018, location=(.10, -1.13, 1.31)))
PIV['kor'] = (0, 0, 0)
# panel Mili: szkło z odciskiem kociej łapy, tuż przed siodłem
m = T_((0, .035, .575)) @ Rx(.50); plyta('pan', 'chrome', ANT, [(-.115, -.070), (.115, -.070), (.095, .080), (-.095, .080)], .022, m, .005); plyta('pan', 'chrome', (.02, .025, .04), [(-.102, -.060), (.102, -.060), (.084, .070), (-.084, .070)], .027, m, .002)
for s in (-1, 1):
    for x, y, r in ((0, -.018, .016), (-.020, .010, .0075), (-.007, .020, .0075), (.007, .020, .0075), (.020, .010, .0075)): cyl('pan', 'glow', MA if s < 0 else CY, tuple(m @ Vector((s * .046 + x, y, .012))), tuple(m @ Vector((s * .046 + x, y, .0155))), r, 0, 14)
    path('pan', 'chrome', GUN, [(s * .06, .06, .56), (s * .05, .16, .48), (s * .05, .30, .44)], .010)
PIV['pan'] = (0, .035, .575)
# kierownica
cyl('ster', 'chrome', GUN, (0, .47, .74), (0, .36, .96), .030, .004, 20); cube('ster', 'chrome', ANT, (0, .345, .965), (.15, .06, .035), .010, (.4, 0, 0)); plyta('ster', 'chrome', (.015, .02, .03), [(-.085, -.045), (.085, -.045), (.095, .050), (-.095, .050)], .012, T_((0, .350, 1.015)) @ Rx(1.05), .003)
[path('ster', 'glow', c_, [tuple(T_((0, .343, 1.015)) @ Rx(1.05) @ Vector((x, y, .009))) for x, y in p], .0025, 4) for c_, p in ((CY, ((-.065, -.02), (-.035, .02), (0, .03), (.035, .02), (.065, -.02))), (MA, ((-.05, -.03), (.02, -.03))))]
for s in (-1, 1): path('ster', 'chrome', CHR, [(s * .05, .35, .965), (s * .16, .34, .985), (s * .24, .27, .975), (s * .33, .22, .955)], .0125); path('ster', 'rubber', BLK, [(s * .235, .275, .976), (s * .33, .22, .955)], .021, 4); torus('ster', 'glow', CY, (s * .334, .218, .954), .020, .0035); path('ster', 'chrome', GUN, [(s * .21, .30, .98), (s * .26, .32, .955), (s * .33, .27, .935)], .006)
PIV['ster'] = (0, .47, .74)
# ---- pierścienie nośne ----
def nosny(L, c, R_):
    x, y, z = c; n = 56; V, F = [], []; prof = ((R_ + .012, .045), (R_ + .030, .018), (R_ + .022, -.030), (R_ - .004, -.052), (R_ - .022, -.034), (R_ - .014, .030))
    for r_, zz in prof: V += [(x + r_ * math.cos(2 * math.pi * k / n), y + r_ * math.sin(2 * math.pi * k / n), z + zz) for k in range(n)]
    for j in range(6):
        for k in range(n): F.append((j * n + k, j * n + (k + 1) % n, ((j + 1) % 6) * n + (k + 1) % n, ((j + 1) % 6) * n + k)[::-1])
    me = bpy.data.meshes.new('r'); me.from_pydata(V, [], F); obj('dy' + L, 'paint', me, LAK); [torus('dy' + L, 'glow', cc, (x, y, z + dz), r_, .0065, 'Z', 56, 6) for cc, dz, r_ in ((CY, -.055, R_ + .004), (MA, .046, R_ - .006))]; torus('dy' + L, 'chrome', ANT, (x, y, z - .01), R_ + .030, .009, 'Z', 56, 8)
    for k in range(4): a = k * math.pi / 2 + .785; cube('dy' + L, 'chrome', GUN, (x + math.cos(a) * R_ * .52, y + math.sin(a) * R_ * .52, z - .030), (R_ * .95, .016, .020), .003, (0, 0, a))
    for k in range(8): a = k * math.pi / 4 + .39; cube('dy' + L, 'chrome', (ALU, TYT)[k % 2], (x + math.cos(a) * (R_ + .032), y + math.sin(a) * (R_ + .032), z + .004), (.024, .060, .046), .005, (0, 0, a))
    cyl('dy' + L, 'chrome', ANT, (x, y, z - .05), (x, y, z + .02), .040, .005); torus('dy' + L, 'glow', CY, (x, y, z - .05), .028, .005, 'Z', 24, 6); PIV['dy' + L] = c
    bm('wi' + L, 'chrome', CHR, lambda: O.primitive_uv_sphere_add(segments=20, ring_count=10, radius=.034, location=(x, y, z + .028), scale=(1, 1, .7)))
    for k in range(9):
        a = 2 * math.pi * k / 9; V, F = [], []
        for j in range(6): t = j / 5; r = .03 + (R_ - .058) * t; u = a + .55 * t * t; b = .030 + .026 * t; sk = .75 - .35 * t; er, et = np.array([math.cos(u), math.sin(u), 0]), np.array([-math.sin(u), math.cos(u), 0]); p = np.array([x, y, z + .008]) + er * r; d = et * math.cos(sk) + np.array([0, 0, math.sin(sk)]); V += [tuple(p - d * b), tuple(p + d * b)]
        me = bpy.data.meshes.new('l'); me.from_pydata(V, [], [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(5)]); o = bpy.data.objects.new('l', me); sc.collection.objects.link(o); mo = o.modifiers.new('s', 'SOLIDIFY'); mo.thickness = .005; me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); obj('wi' + L, 'chrome', me, (.40, .42, .47))
    PIV['wi' + L] = (x, y, z)
nosny('F', (0, .70, .17), .225); nosny('L', (-.36, -.62, .17), .205); nosny('R', (.36, -.62, .17), .205)
[tlok('kor', (s * .10, .56, .36), (s * .215, .66, .20), .014) for s in (-1, 1)]

def odchudz(k):
    """lżejsza siatka: uproszczenie każdej części z osobna"""
    for i, o in enumerate(WSZ):
        if len(o.data.polygons) < 40: continue
        sc.collection.objects.link(o); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = k; me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); sc.collection.objects.unlink(o); o.modifiers.clear(); o.data = me
LEKKI = '--lekki' in sys.argv
if LEKKI: odchudz(.24)
i0 = _z.index("PIV = dict(body", _b); i1 = _z.index('\n', i0); _e = (_z[_b:i0] + _z[i1:]).replace('rider-mesh.json', 'skuter-mesh.json').replace('rider.json', 'skuter.json').replace("f'rider{i}.png'", "f'skuter{i}.png'")
def kadry(e, k): i = e.index('enumerate((((') + 10; return e[:i] + repr(tuple(k)) + e[e.index('): co.location', i):]
if LEKKI: _e = _e.replace('skuter-mesh.json', 'skuter-lekki-mesh.json').replace("'skuter.json'", "'skuter-lekki.json'").replace("f'skuter{i}", "f'skuterl{i}")
_e = kadry(_e, [((-1.5, -2.4, 1.5), .45, 50), ((1.9, 2.1, 1.2), .45, 50), ((.35, 2.2, .75), .5, 60), ((2.6, .1, .7), .5, 50)]).replace('(.12, .14, .2, 1)', '(.05, .06, .09, 1)').replace('samples = 12', 'samples = 8')
exec(_e)
