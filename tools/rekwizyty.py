"""Rekwizyty trybów gry: brama startowa z ekranem LED, tablica zakrętu, bariera, pole turbo, skrzynka z bonusem, piłka tenisowa.
Użycie: python rekwizyty.py <fonty> <web/assets> <roboczy> [--preview]. Narzędzia pochodzą z rider.py i hydro.py; każdy węzeł to osobny przedmiot stojący w zerze."""
import sys
from pathlib import Path
_z = (Path(__file__).parent / 'rider.py').read_text(); _a, _b = _z.index('RED, BLK'), _z.index('# ---- AO do wierzchołków ----'); exec(_z[:_a])
LAK, BLK, CHR, GUN, ALU, CZ_ = (.60, .60, .62), (.02, .02, .022), (.8, .8, .82), (.16, .165, .18), (.42, .42, .44), (.05, .05, .055); CY, MA, HOT, BIA_ = (.05, .8, 1), (1, .08, .55), (1, .02, .03), (.9, .96, 1); PIV = {}
_h = (Path(__file__).parent / 'hydro.py').read_text(); exec(_h[_h.index('def plyta('):_h.index('# ================= silnik główny')])
fnt = bpy.data.fonts.load(str(next(FONTS.glob('SairaCondensed-Bold*')))); ORG = {}      # ORG: gdzie przedmiot stoi podczas wypalania cienia
def tekst(node, mat, s, m4, roz, col, gr=.002):
    c = bpy.data.curves.new('n', 'FONT'); c.body = s; c.font = fnt; c.size = roz; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.extrude = gr; n = bpy.data.objects.new('n', c); sc.collection.objects.link(n); me = bpy.data.meshes.new_from_object(n.evaluated_get(bpy.context.evaluated_depsgraph_get())); me.transform(m4); bpy.data.objects.remove(n); return obj(node, mat, me, col)
def krat(node, a, b, w, n, col=ALU, r=.024):
    """kratownica: cztery rury i ukośne pręty"""
    a, b = Vector(a), Vector(b); d = (b - a).normalized(); u = d.orthogonal().normalized(); v = d.cross(u); K_ = [(u * i + v * j) * w / 2 for i, j in ((1, 1), (1, -1), (-1, -1), (-1, 1))]
    for k in K_: cyl(node, 'chrome', col, tuple(a + k), tuple(b + k), r, 0, 10)
    for i in range(n):
        p, q = a.lerp(b, i / n), a.lerp(b, (i + 1) / n)
        for j in range(4): cyl(node, 'chrome', col, tuple(p + K_[j]), tuple(q + K_[(j + 1) % 4]), r * .5, 0, 6)
        for j in range(4): cyl(node, 'chrome', col, tuple(p + K_[j]), tuple(p + K_[(j + 1) % 4]), r * .5, 0, 6)
# ---- brama startowa: rozpiętość 10 m, prześwit 4,6 m ----
N_ = 'brama'; SZ = 5.0
for s in (-1, 1):
    krat(N_, (s * SZ, 0, .10), (s * SZ, 0, 5.55), .42, 11); cube(N_, 'chrome', CZ_, (s * SZ, 0, .06), (1.1, 1.3, .12), .02); cube(N_, 'rubber', BLK, (s * (SZ + .30), 0, .22), (.42, 1.0, .22), .03); [path(N_, 'chrome', GUN, [(s * SZ, y * .2, 1.6), (s * SZ, y * .62, .12)], .02, 2) for y in (-1, 1)]
    for y in (-1, 1): path(N_, 'glow', CY if s < 0 else MA, [(s * (SZ - .24), y * .24, .14), (s * (SZ - .24), y * .24, 4.9)], .016, 2)
    # głośniki i reflektory
    cube(N_, 'rubber', (.03,) * 3, (s * (SZ - .02), -.42, 3.5), (.42, .34, .72), .03); [cyl(N_, 'chrome', CZ_, (s * (SZ - .02), -.595, 3.5 + dz), (s * (SZ - .02), -.61, 3.5 + dz), r_, .004, 28) for dz, r_ in ((-.12, .16), (.20, .08))]
krat(N_, (-SZ, 0, 5.30), (SZ, 0, 5.30), .42, 20)
cube(N_, 'chrome', CZ_, (0, 0, 5.30), (7.7, .54, 1.30), .03); [cube(N_, 'chrome', (.012, .012, .016), (0, s * .271, 5.30), (7.5, .012, 1.12), .004) for s in (-1, 1)]
for s in (-1, 1):
    m = T_((0, s * .283, 5.40)) @ (Matrix.Rotation(math.pi, 4, 'Z') if s > 0 else Matrix.Identity(4)) @ Rx(math.pi / 2)
    tekst(N_, 'glow', 'GRAND PRIX SEROCKA', m, .92, MA); tekst(N_, 'glow', 'START' if s < 0 else 'META', m @ T_((-3.05, -.46, 0)), .30, CY); tekst(N_, 'glow', 'SEROCK', m @ T_((3.05, -.46, 0)), .30, CY)
    for i in range(24):
        for j in range(2):
            if (i + j) % 2 == 0: cube(N_, 'glow', BIA_, (-1.72 + i * .15, s * .279, 4.86 + j * .085), (.15, .004, .085), 0)
    path(N_, 'glow', CY, [(-3.82, s * .285, 4.67), (3.82, s * .285, 4.67)], .012, 2); path(N_, 'glow', CY, [(-3.82, s * .285, 5.93), (3.82, s * .285, 5.93)], .012, 2)
for i in range(7): x = -4.05 + i * 1.35; cyl(N_, 'chrome', BLK, (x, 0, 6.02), (x, -.22, 6.18), .10, .01, 20); cyl(N_, 'glow', (1, .95, .85), (x, -.222, 6.181), (x, -.226, 6.184), .082, 0, 20)
# ---- światła startu: pięć okrągłych lamp pod ekranem; świecą osobne węzły ----
for i in range(5): x = -.88 + i * .44; cyl(N_, 'chrome', BLK, (x, -.05, 4.42), (x, -.22, 4.42), .185, .01, 28); cyl(N_, 'chrome', GUN, (x, 0, 4.42), (x, 0, 4.68), .02, 0, 8); bm(f'lam{i}', 'glow', (1, 1, 1), lambda: O.primitive_uv_sphere_add(segments=24, ring_count=10, radius=.150, location=(x, -.21, 4.42), scale=(1, .28, 1))); PIV[f'lam{i}'] = (x, -.21, 4.42)
# ---- tablica zakrętu: strzałki w lewo; w prawo gra obraca ją o pół obrotu, bo jest dwustronna ----
N_ = 'tabl'; cube(N_, 'chrome', CZ_, (0, 0, 1.02), (2.10, .09, .74), .02); [cube(N_, 'chrome', (.012, .012, .016), (0, s * .047, 1.02), (2.02, .006, .66), .002) for s in (-1, 1)]
for s in (-1, 1):
    cyl(N_, 'chrome', ALU, (s * .78, 0, .05), (s * .78, 0, 1.36), .026, .003, 12); cube(N_, 'rubber', BLK, (s * .78, 0, .05), (.24, .62, .10), .02)
    for k in range(4):
        X = -.70 + k * .47; m = T_((X, s * .055, 1.02)) @ Rx(math.pi / 2); plyta(N_, 'glow', MA if k % 2 else CY, [(-.16, 0), (.05, -.27), (.19, -.27), (-.02, 0), (.19, .27), (.05, .27)], .004, m, 0)
# ---- bariera ----
N_ = 'bar'; pas_(N_, 'paint', LAK, [[(-w, y, z) for w, z in ((.27, .0), (.27, .16), (.13, .34), (.085, .78), (-.085, .78), (-.13, .34), (-.27, .16), (-.27, .0))] for y in (-.74, .74)], b=.022); [cube(N_, 'paint', (.03, .03, .035), (s * .115, y, .55), (.03, .30, .22), .008) for s in (-1, 1) for y in (-.36, .36)]; path(N_, 'glow', CY, [(0, -.70, .787), (0, .70, .787)], .020, 3); [cyl(N_, 'chrome', GUN, (0, y, .12), (0, y, .74), .03, .003, 12) for y in (-.765, .765)]
# ---- pole turbo: płyta z żebrami i strzałkami, wtopiona w jezdnię ----
N_ = 'pad'; cube(N_, 'chrome', CZ_, (0, 0, .012), (2.5, 3.4, .024), .010); [cube(N_, 'chrome', GUN, (s * 1.20, 0, .026), (.10, 3.36, .014), .004) for s in (-1, 1)]; [cube(N_, 'chrome', (.09, .09, .10), (0, -1.55 + k * .124, .026), (2.24, .03, .006), .001) for k in range(26)]
for k in range(4): plyta(N_, 'glow', (CY, MA)[k % 2], [(-.95, -.26), (0, .34), (.95, -.26), (.95, .02), (0, .62), (-.95, .02)], .006, T_((0, -1.25 + k * .74, .034)), 0)
[path(N_, 'glow', CY, [(s * 1.20, -1.62, .036), (s * 1.20, 1.62, .036)], .012, 2) for s in (-1, 1)]
# ---- skrzynka: chromowana ramka, w środku złota kość ----
N_ = 'skrz'; a = .40; E_ = [(x, y, z) for x in (-a, a) for y in (-a, a) for z in (-a, a)]
for p in E_:
    bm(N_, 'chrome', CHR, lambda: O.primitive_uv_sphere_add(segments=14, ring_count=8, radius=.052, location=p))
    for q in E_:
        if p < q and sum(abs(i - j) > .01 for i, j in zip(p, q)) == 1: cyl(N_, 'chrome', ANT, p, q, .026, 0, 12); cyl(N_, 'glow', CY, tuple(Vector(p) * .93), tuple(Vector(q) * .93), .010, 0, 8)
N_ = 'kosc'; ZL = (.95, .62, .12); cyl(N_, 'chrome', ZL, (-.17, 0, 0), (.17, 0, 0), .052, .004, 24)
for s in (-1, 1):
    for z in (-1, 1): bm(N_, 'chrome', ZL, lambda: O.primitive_uv_sphere_add(segments=24, ring_count=14, radius=.080, location=(s * .20, 0, z * .062)))
# ---- neonowy łuk nad trasą: dwie czarne nogi i sześciokątne sklepienie z rurkami światła po obu stronach ----
N_ = 'luk'; LP = [(-3.9, 0), (-4.35, 2.3), (-2.7, 4.35), (2.7, 4.35), (4.35, 2.3), (3.9, 0)]
for a_, b_ in zip(LP, LP[1:]):
    d = (Vector((b_[0], 0, b_[1])) - Vector((a_[0], 0, a_[1]))); L_ = d.length; ang = math.atan2(d.x, d.z); m = T_(((a_[0] + b_[0]) / 2, 0, (a_[1] + b_[1]) / 2)) @ Matrix.Rotation(ang, 4, 'Y'); n0 = len(WSZ); cube(N_, 'chrome', CZ_, (0, 0, 0), (.20, .34, L_ + .10), .035)
    for o in WSZ[n0:]: o.data.transform(m)
for y, k_, c in ((-.178, .95, CY), (.178, .95, CY), (-.178, 1.02, MA), (.178, 1.02, MA)): [path(N_, 'glow', c, [(p[0] * k_, y, max(.12, p[1] * k_)), (q[0] * k_, y, max(.12, q[1] * k_))], .022, 2) for p, q in zip(LP, LP[1:])]
[cube(N_, 'rubber', BLK, (s * 3.9, 0, .05), (.62, .95, .10), .02) for s in (-1, 1)]
# ---- pierścień do przelotu: dwanaście odcinków kratownicy, neon w środku i na zewnątrz, silniczki trzymające go w powietrzu ----
N_ = 'pier'; RP = 8.0; nP = 16
for i in range(nP):
    a = 2 * math.pi * (i + .5) / nP; L_ = 2 * RP * math.tan(math.pi / nP); m = T_((RP * math.cos(a), 0, RP * math.sin(a))) @ Matrix.Rotation(-a, 4, 'Y'); n0 = len(WSZ); cube(N_, 'chrome', CZ_ if i % 2 else (.10, .105, .12), (0, 0, 0), (.46, .74, L_ * .985), .06); cube(N_, 'chrome', GUN, (.25, 0, 0), (.10, .50, L_ * .60), .03)
    if i % 4 == 2: cube(N_, 'chrome', GUN, (.62, 0, 0), (.70, .30, .22), .05); cyl(N_, 'chrome', CZ_, (.96, -.42, 0), (.96, .42, 0), .20, .03, 20); cyl(N_, 'glow', CY, (.96, -.425, 0), (.96, -.43, 0), .15, 0, 20)
    for o in WSZ[n0:]: o.data.transform(m)
def obrecz(node, col, r, gr, p, n=64, stoi=False): bm(node, 'glow', col, lambda: O.primitive_torus_add(major_segments=n, minor_segments=6, major_radius=r, minor_radius=gr, location=p, rotation=(math.pi / 2 if stoi else 0, 0, 0)))
for y in (-.38, .38): obrecz(N_, CY, RP - .10, .055, (0, y, 0), stoi=True)
obrecz(N_, MA, RP - .245, .045, (0, 0, 0), stoi=True)
# ---- boja: pływak w pasy, maszt i świecące pierścienie ----
N_ = 'boja'
for k in range(4): cyl(N_, 'paint' if k % 2 else 'rubber', LAK if k % 2 else BLK, (0, 0, -.30 + k * .20), (0, 0, -.10 + k * .20), .62 - .05 * abs(k - 1), .05, 28)
cyl(N_, 'chrome', CZ_, (0, 0, .5), (0, 0, .62), .34, .03, 24); cyl(N_, 'chrome', ALU, (0, 0, .6), (0, 0, 3.0), .07, .01, 14); [cyl(N_, 'chrome', ALU, (.30 * math.cos(a), .30 * math.sin(a), .6), (0, 0, 1.5), .025, 0, 8) for a in (0, 2.094, 4.189)]
for z, r_ in ((.95, .30), (1.55, .26), (2.15, .22), (2.75, .18)): obrecz(N_, CY, r_, .035, (0, 0, z), 24); cyl(N_, 'chrome', GUN, (0, 0, z - .03), (0, 0, z + .03), r_ * .9, .01, 16)
bm(N_, 'glow', (1, .95, .85), lambda: O.primitive_uv_sphere_add(segments=20, ring_count=12, radius=.15, location=(0, 0, 3.12)))
# ---- bramy przemiany na wodzie: dwa pływaki i wysoki łuk; w pierwszej zaczyna się lot, druga kończy go na wodzie ----
for N_, na_, k1, k2 in (('wyb', 'LOT', CY, HOT), ('plusk', 'WODA', CY, CY)):
    SB = 9.0; [(cyl(N_, 'rubber', BLK, (s * SB, -2.4, .05), (s * SB, 2.4, .05), .55, .12, 24), cyl(N_, 'paint', LAK, (s * SB, -.9, .05), (s * SB, .9, .05), .575, .02, 24), krat(N_, (s * SB, 0, .5), (s * SB, 0, 7.2), .60, 11), [path(N_, 'glow', k1 if s < 0 else k2, [(s * (SB - .34), y * .34, .7), (s * (SB - .34), y * .34, 7.0)], .035, 3) for y in (-1, 1)]) for s in (-1, 1)]
    krat(N_, (-SB, 0, 7.3), (SB, 0, 7.3), .60, 28); cube(N_, 'chrome', CZ_, (0, 0, 7.6), (7.4, .72, 2.1), .05); [cube(N_, 'chrome', (.012, .012, .016), (0, s * .362, 7.6), (7.2, .012, 1.9), .004) for s in (-1, 1)]
    for s in (-1, 1):
        m = T_((0, s * .376, 7.62)) @ (Matrix.Rotation(math.pi, 4, 'Z') if s > 0 else Matrix.Identity(4)) @ Rx(math.pi / 2); tekst(N_, 'glow', na_, m, 1.9, k2)
        for k in (-1, 1):
            for j in range(3): plyta(N_, 'glow', (k1, k2)[j % 2], [(-.40, -.22), (0, .22), (.40, -.22), (.40, .04), (0, .48), (-.40, .04)] if na_ == 'LOT' else [(-.40, .22), (0, -.22), (.40, .22), (.40, -.04), (0, -.48), (-.40, -.04)], .006, m @ T_((k * 2.75, -.60 + j * .52, 0)), 0)
# ---- stopień świetlnej rampy: strzałka z energii, po której wznosi się pojazd ----
N_ = 'stop'; plyta(N_, 'glow', CY, [(-3.0, -.9), (0, .55), (3.0, -.9), (3.0, -.35), (0, 1.10), (-3.0, -.35)], .02, T_((0, 0, 0)), 0); [cube(N_, 'chrome', GUN, (s * 3.05, -.65, 0), (.16, .70, .10), .03) for s in (-1, 1)]
# ---- skrzydła rywali: wysuwają się nad wodą, gdy zaczyna się lot ----
N_ = 'sklot'
for s in (-1, 1):
    plyta(N_, 'paint', LAK, [(s * .22, .55), (s * 1.75, -.62), (s * 1.75, -.95), (s * .22, -.75)][::s], .05, T_((0, 0, .02)) @ Matrix.Rotation(-s * .10, 4, 'Y'), .008); path(N_, 'glow', CY, [(s * .24, .60, .03), (s * 1.79, -.60, .21), (s * 1.79, -.97, .21)], .028, 5)
    plyta(N_, 'chrome', GUN, [(-.62, 0), (-.95, 0), (-1.02, .46), (-.86, .46)], .03, T_((s * 1.74, 0, .20)) @ Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))), .006); cyl(N_, 'chrome', CZ_, (s * .62, .30, -.10), (s * .62, -.78, -.10), .125, .02, 24); cyl(N_, 'glow', HOT, (s * .62, -.782, -.10), (s * .62, -.79, -.10), .095, 0, 20)
# ---- piłka tenisowa ----
bm('pilka', 'cloth', (.52, .72, .06), lambda: O.primitive_uv_sphere_add(segments=36, ring_count=20, radius=.20)); T = np.linspace(0, 2 * math.pi, 49); path('pilka', 'cloth', (.8, .8, .74), [tuple(.2005 * np.array(v) / np.linalg.norm(v)) for v in ((math.cos(t) * 1.0 + .30 * math.cos(3 * t), math.sin(t) - .30 * math.sin(3 * t), 1.05 * math.sin(2 * t)) for t in T)], .008, 3)
for n in ('brama', 'tabl', 'bar', 'pad', 'skrz', 'kosc', 'pilka', 'luk', 'pier', 'boja', 'wyb', 'plusk', 'stop', 'sklot'): PIV[n] = (0, 0, 0)
# przedmioty rozstawione osobno na czas wypalania
K_ = dict(tabl=(9, 0, 0), bar=(12, 0, 0), pad=(16, 0, 0), skrz=(20, 0, 1), kosc=(22, 0, 1), pilka=(24, 0, .2), luk=(32, 0, 0), pier=(0, 24, 9.6), boja=(17, 22, .1), wyb=(-26, 10, .3), plusk=(-26, 26, .3), stop=(30, 16, .3), sklot=(38, 6, 1.2))
for o in WSZ:
    if o['node'] in K_: o.data.transform(T_(K_[o['node']]))
for n, p in K_.items(): PIV[n] = p
i0 = _z.index("PIV = dict(body", _b); i1 = _z.index('\n', i0); _e = (_z[_b:i0] + _z[i1:]).replace('rider-mesh.json', 'rekwizyty-mesh.json').replace('rider.json', 'rekwizyty.json').replace("f'rider{i}.png'", "f'rekw{i}.png'").replace('primitive_plane_add(size=8, location=(0, 0, -.005))', 'primitive_plane_add(size=90, location=(0, 0, -.005))')
_s = (Path(__file__).parent / 'skuter.py').read_text(); exec(_s[_s.index('def kadry('):_s.index('\n', _s.index('def kadry('))]); _e = kadry(_e, [((-3, -13, 1.8), 3.2, 30), ((11, -7, 2.5), (12, 0, .6), 35), ((17, -5, 2.6), (17.5, 0, .4), 35), ((30, -13, 2.2), (32, 0, 2.2), 45), ((8, 4, 7), (0, 24, 8), 38), ((14, 14, 2.2), (17, 22, 1.4), 30), ((-22, -14, 5), (-26, 10, 4), 38), ((41, 1.2, 3), (38, 6, 1.1), 34)]).replace('(.12, .14, .2, 1)', '(.05, .06, .09, 1)').replace('samples = 12', 'samples = 8')
exec(_e)
