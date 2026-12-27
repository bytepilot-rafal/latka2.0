"""Pierścienie nad Narwią: most wantowy (przęsło, pylon z wantami, filar, przyczółek, latarnia), pneumatyczne słupy jak na wyścigach samolotów,
brama mety, pierścień z obracającym się wirnikiem i świetlne znaki. Użycie: python pierscienie.py <fonty> <web/assets> <roboczy> [--preview]
Oś mostu to +Y; zero przęsła i pylonu leży na wysokości jezdni."""
import sys
from pathlib import Path
_q = (Path(__file__).parent / 'bieg.py').read_text(); _r = (Path(__file__).parent / 'rekwizyty.py').read_text(); exec(_r[_r.index('_z = (Path'):_r.index('# ---- brama startowa')])
exec(_q[_q.index('CZE, BIE'):_q.index('def pasy(')]); RZ_ = lambda a: Matrix.Rotation(a, 4, 'Z')
BET, BET2, STL, ASF, LIN = (.40, .39, .37), (.30, .295, .285), (.62, .64, .66), (.040, .041, .045), (.62, .62, .60)
def pyt(col, V, mat='cloth', node=None):
    """czworokąty z listy narożników"""
    me = bpy.data.meshes.new('p'); me.from_pydata([p for q in V for p in q], [], [tuple(range(i * 4, i * 4 + 4)) for i in range(len(V))]); return obj(node or N_, mat, me, col)
def belka(col, prof, y0, y1, mat='cloth'):
    """profil [x, z] ciągnięty wzdłuż Y, bez denek"""
    n = len(prof); return pyt(col, [[(*prof[i][:1], y0, prof[i][1]), (prof[i][0], y1, prof[i][1]), (prof[(i + 1) % n][0], y1, prof[(i + 1) % n][1]), (prof[(i + 1) % n][0], y0, prof[(i + 1) % n][1])] for i in range(n)], mat)
def postaw_(n, w, z): nowy(n, w); K_[n] = (K_[n][0], 0, z)
def lina(a, b, r, col=STL, mat='chrome', k=6):
    d = (Vector(b) - Vector(a)).normalized(); u = d.orthogonal().normalized(); v = d.cross(u); R = [u * math.cos(t) * r + v * math.sin(t) * r for t in np.linspace(0, 2 * math.pi, k, endpoint=False)]; me = bpy.data.meshes.new('l'); me.from_pydata([tuple(Vector(p) + q) for p in (a, b) for q in R], [], [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)]); return obj(N_, mat, me, col)
SZJ, KR = 4.0, 7.4      # połowa jezdni i połowa całego pomostu
# ================= przęsło: 10 m pomostu =================
postaw_('przeslo', 12, 4)
XS = [-SZJ, -3.86, -3.70, -.09, .09, 3.70, 3.86, SZJ]
for i in range(7):
    a, b = XS[i], XS[i + 1]; c = LIN if i in (1, 5) else ASF
    if i == 3: [pyt(k, [[(a, y0, 0), (b, y0, 0), (b, y1, 0), (a, y1, 0)]]) for y0, y1, k in ((-5, -2.5, ASF), (-2.5, 2.5, LIN), (2.5, 5, ASF))]
    else: pyt(c, [[(a, y, 0), (b, y, 0), (b, y + 2.5, 0), (a, y + 2.5, 0)] for y in np.arange(-5, 5, 2.5)])
for s in (-1, 1):
    f = lambda *p: [(s * x, z) for x, z in p][::s]
    belka(BET, f((SZJ, -.3), (SZJ, .16), (KR, .19), (KR, -.55), (KR - .5, -.62)), -5, 5); belka((.52, .20, .12), f((4.35, .175), (4.35, .186), (5.75, .198), (5.75, .18)), -5, 5)      # chodnik i czerwony pas dla rowerów
    belka(STL, f((KR + .02, .12), (KR + .02, -.62), (KR + .12, -.60), (KR + .12, .10)), -5, 5, 'chrome')
    for y in np.arange(-5, 5, 1.25): cube(N_, 'chrome', GUN, (s * (KR - .12), y + .6, .74), (.05, .07, 1.12), 0); [cube(N_, 'chrome', STL, (s * (KR - .12), y + .6 + k * .2, .72), (.016, .016, .96), 0) for k in (-2, -1, 1, 2, 3)]
    cube(N_, 'chrome', STL, (s * (KR - .12), 0, 1.32), (.10, 10, .06), 0); cube(N_, 'chrome', GUN, (s * (KR - .12), 0, .30), (.05, 10, .04), 0)
    cube(N_, 'chrome', GUN, (s * (SZJ + .14), 0, .62), (.09, 10, .26), 0); [cube(N_, 'chrome', GUN, (s * (SZJ + .20), y, .40), (.07, .10, .60), 0) for y in (-3.75, -1.25, 1.25, 3.75)]      # bariera energochłonna
    cube(N_, 'glow', CY if s < 0 else MA, (s * (KR + .16), 0, -.24), (.07, 10, .16), 0); cube(N_, 'glow', (.34, .25, .15), (s * (KR - .12), 0, 1.275), (.05, 10, .03), 0)
belka(STL, [(-KR + .5, -.60), (-3.6, -1.75), (3.6, -1.75), (KR - .5, -.60)][::-1], -5, 5, 'chrome'); [cube(N_, 'chrome', GUN, (0, y, -1.2), (KR * 2 - 2.6, .16, 1.05), 0) for y in (-5, 0)]
cube(N_, 'glow', (.05, .55, .70), (0, 0, -1.765), (.10, 10, .02), 0)
# ================= pylon: odwrócone Y, belka pod pomostem, wanty w dwóch płaszczyznach =================
postaw_('pylon', 60, 22); HP, ZL = 56, 31
def noga(a, b, wa, wb, col=BET):
    a, b = Vector(a), Vector(b); q = lambda c, w: [c + Vector((x * w[0] / 2, y * w[1] / 2, 0)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; n = 8; P = [q(a.lerp(b, i / n), tuple(wa[k] + (wb[k] - wa[k]) * i / n for k in (0, 1))) for i in range(n + 1)]; V = [[tuple(P[i][k]), tuple(P[i][(k + 1) % 4]), tuple(P[i + 1][(k + 1) % 4]), tuple(P[i + 1][k])] for i in range(n) for k in range(4)]; return pyt(col, V)
for s in (-1, 1):
    noga((s * 7.6, 0, -18), (s * 9.6, 0, -1), (3.0, 4.2), (2.2, 3.2)); noga((s * 9.6, 0, -1), (s * 1.1, 0, ZL), (2.2, 3.2), (1.9, 2.8))
    for y in (-1, 1): lina((s * 9.2, y * 1.62, 1.2), (s * 1.15, y * 1.46, ZL - 1), .08, CY, 'glow', 5)
    cube(N_, 'cloth', BET2, (s * 9.6, 0, -.9), (2.7, 3.7, .7), .1)
noga((0, 0, ZL - 1.4), (0, 0, HP), (3.6, 2.8), (2.0, 1.9)); cube(N_, 'cloth', BET, (0, 0, -2.75), (18.4, 2.6, 1.9), .12); cube(N_, 'chrome', GUN, (0, 0, HP + .35), (2.3, 2.2, .7), .08)
for x in (-1, 1): lina((x * 1.02, 0, ZL + 2), (x * 1.02, 0, HP - .5), .07, CY, 'glow', 5)
lina((0, 0, HP + .6), (0, 0, HP + 7), .09, STL); [bm(N_, 'glow', HOT, lambda: O.primitive_uv_sphere_add(segments=14, ring_count=8, radius=.34, location=(0, 0, z))) for z in (HP + 1.0, HP + 7)]
for k in range(9):
    z = ZL + 3.2 + k * 2.55; Y_ = 15 + k * 10
    for s in (-1, 1):
        for y in (-1, 1): lina((s * .75, y * 1.0, z), (s * (KR - .35), y * Y_, .35), .085, (.80, .82, .84)); cyl(N_, 'chrome', GUN, (s * (KR - .35), y * Y_, .1), tuple(Vector((s * (KR - .35), y * Y_, .1)).lerp(Vector((s * .75, y, z)), .045)), .17, 0, 10)
# stopa w wodzie z odbojami
_e8 = [(5.6 * math.cos(t) * (1 + .0 * abs(math.sin(t))) + math.copysign(5.4, math.cos(t)), 4.6 * math.sin(t)) for t in np.linspace(.01, 2 * math.pi + .01, 36, endpoint=False)]
plyta(N_, 'cloth', BET2, _e8, 3.4, T_((0, 0, -18.9)), .15); plyta(N_, 'rubber', BLK, [(x * 1.015, y * 1.03) for x, y in _e8], .55, T_((0, 0, -16.6)), .05)
for s, c in ((-1, HOT), (1, (.03, 1, .18))): cyl(N_, 'chrome', GUN, (s * 10, 0, -15.6), (s * 10, 0, -14.2), .07, 0, 8); bm(N_, 'glow', c, lambda: O.primitive_uv_sphere_add(segments=14, ring_count=8, radius=.24, location=(s * 10, 0, -14.0)))
# ================= filar estakady =================
postaw_('filar', 14, 26)
for s in (-1, 1): cyl(N_, 'cloth', BET, (s * 3.3, 0, -24), (s * 3.3, 0, -3.0), .78, 0, 22)
noga((0, 0, -3.3), (0, 0, -1.78), (7.6, 1.7), (9.4, 1.9)); pyt(BET, [[(-4.7, -.95, -1.78), (4.7, -.95, -1.78), (4.7, .95, -1.78), (-4.7, .95, -1.78)]])
# ================= przyczółek: mury oporowe i nasyp na końcu =================
postaw_('przyczolek', 16, 12)
cube(N_, 'cloth', BET, (0, 1.0, -5.9), (15.2, 1.4, 10.6), .08); [cube(N_, 'cloth', BET, (s * 7.35, -7, -5.35), (.5, 16, 11.4), .06) for s in (-1, 1)]; pyt(ASF, [[(-4, -15, -.02), (4, -15, -.02), (4, .4, -.02), (-4, .4, -.02)]]); [pyt((.075, .10, .035), [[(a, -15, .02), (b, -15, .02), (b, .4, .10), (a, .4, .10)]]) for a, b in ((-7.1, -4), (4, 7.1))]
# ================= latarnia mostowa =================
nowy('latarnia', 5); m_ = [(0, 0, 0), (0, 0, 5.2), (-.10, 0, 7.4), (-.9, 0, 8.1), (-2.4, 0, 8.25)]; path(N_, 'chrome', GUN, m_, .075, 6); cyl(N_, 'chrome', GUN, (0, 0, 0), (0, 0, .7), .14, .01, 14); cube(N_, 'chrome', CZ_, (-2.7, 0, 8.24), (1.1, .30, .10), .03); cube(N_, 'glow', (1, .80, .52), (-2.72, 0, 8.185), (.92, .22, .02), 0)
# ================= pneumatyczny słup: osiem szwów, pasy, pływak z linami =================
nowy('slup', 9); HS = 21.
def pow(z0, z1, col, n=48, pas=1):
    k = max(2, int((z1 - z0) / .55)); G_ = []
    for i in range(k + 1):
        z = z0 + (z1 - z0) * i / k; r = (1.95 - 1.45 * (z / HS) ** .92) * (1 - .06 * math.exp(-((z % 2.6) / .10) ** 2)); G_.append([(r * (1 - .055 * abs(math.cos(4 * t)) ** 14) * math.cos(t), r * (1 - .055 * abs(math.cos(4 * t)) ** 14) * math.sin(t), z) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)])
    me = bpy.data.meshes.new('s'); me.from_pydata([p for g in G_ for p in g], [], [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(k) for j in range(n)]); return obj(N_, 'cloth', me, col)
PA = [0, 2.6, 7.8, 10.4, 13.0, 15.6, HS]; KO = [BIE, (.62, .035, .03), BIE, (.62, .035, .03), BIE, (.62, .035, .03)]
for a, b, c in zip(PA, PA[1:], KO): pow(a, b, c)
bm(N_, 'cloth', (.62, .035, .03), lambda: O.primitive_uv_sphere_add(segments=32, ring_count=14, radius=.50, location=(0, 0, HS), scale=(1, 1, .7))); cyl(N_, 'chrome', GUN, (0, 0, HS + .3), (0, 0, HS + .75), .06, 0, 8); bm(N_, 'glow', CY, lambda: O.primitive_uv_sphere_add(segments=16, ring_count=10, radius=.24, location=(0, 0, HS + .9)))
torus(N_, 'rubber', (.03, .03, .035), (0, 0, .05), 2.35, .42, 'Z', 48, 14); torus(N_, 'glow', CY, (0, 0, .46), 2.35, .045, 'Z', 48, 6); [lina((2.4 * math.cos(a), 2.4 * math.sin(a), .40), (1.72 * math.cos(a), 1.72 * math.sin(a), 3.0), .03, BIE, 'cloth', 5) for a in np.linspace(.2, 6.483, 8, endpoint=False)]
# ================= brama mety: baner między słupami =================
nowy('meta', 20); SM = 13.
def zagiel(z0, z1, dy, col): n = 26; g = lambda i: -SM + 2 * SM * i / n; zw = lambda x: -.75 * (1 - (x / SM) ** 2); return pyt(col, [[(g(i), dy, z0 + zw(g(i))), (g(i + 1), dy, z0 + zw(g(i + 1))), (g(i + 1), dy, z1 + zw(g(i + 1))), (g(i), dy, z1 + zw(g(i)))][::1 if dy < 0 else -1] for i in range(n)])
for dy in (-.03, .03): zagiel(16.2, 19.4, dy, (.045, .045, .06))
for i in range(52):
    for j in range(2):
        for k, z in ((0, 15.4), (1, 19.4)): x = -SM + .25 + i * .5; zagz = -.75 * (1 - (x / SM) ** 2); pyt(BIE if (i + j) % 2 else BLK, [[(x - .25, -.032 * s, z + j * .4 + zagz), (x + .25, -.032 * s, z + j * .4 + zagz), (x + .25, -.032 * s, z + .4 + j * .4 + zagz), (x - .25, -.032 * s, z + .4 + j * .4 + zagz)][::s] for s in (-1, 1)])
for s in (-1, 1):
    m = T_((0, s * .05, 17.05)) @ (Matrix.Rotation(math.pi, 4, 'Z') if s > 0 else Matrix.Identity(4)) @ Rx(math.pi / 2); tekst(N_, 'glow', 'META', m, 3.3, CY); [tekst(N_, 'glow', '›››' if k < 0 else '‹‹‹', m @ T_((k * 7.6, .35, 0)), 3.0, MA) for k in (-1, 1)]
    lina((s * SM, 0, 15.6), (s * SM, 0, 20.1), .06, BIE, 'cloth')
# ================= pierścień do przelotu: obręcz z ośmiu paneli i osobny wirnik =================
postaw_('obrecz', 11, 11); RP = 8.0; nP = 48
def luk(node, mat, col, r0, r1, y0, y1, a0, a1, n):
    T = np.linspace(a0, a1, n + 1); P = [[(r * math.cos(t), y, r * math.sin(t)) for r, y in ((r0, y0), (r1, y0 * .55), (r1, y1 * .55), (r0, y1))] for t in T]; V = [[P[i][k], P[i][(k + 1) % 4], P[i + 1][(k + 1) % 4], P[i + 1][k]] for i in range(n) for k in range(4)] + [P[0][::-1], P[-1]]; return pyt(col, V, mat, node)
for i in range(8):
    a = i * math.pi / 4; luk(N_, 'paint', LAK, RP + .16, RP + 1.25, -.85, .85, a + .035, a + math.pi / 4 - .035, 9); luk(N_, 'chrome', CZ_, RP + .12, RP + .95, -.62, .62, a - .036, a + .036, 2)
    m = T_(((RP + 1.27) * math.cos(a + .39), 0, (RP + 1.27) * math.sin(a + .39))) @ Matrix.Rotation(-(a + .39), 4, 'Y')
    if i % 2:
        n0 = len(WSZ); cube(N_, 'chrome', GUN, (.45, 0, 0), (.9, .34, .26), .05); cyl(N_, 'chrome', CZ_, (1.15, -.62, 0), (1.15, .55, 0), .30, .05, 24, .24); cyl(N_, 'glow', CY, (1.15, .56, 0), (1.15, .57, 0), .19, 0, 20); torus(N_, 'chrome', ALU, (0, 0, 0), .30, .035, 'Z', 28, 8); WSZ[-1].data.transform(T_((1.15, -.62, 0)) @ Rx(math.pi / 2))
        for o in WSZ[n0:]: o.data.transform(m)
def obrecz(col, r, gr, y, n=72, node=None): bm(node or N_, 'glow', col, lambda: O.primitive_torus_add(major_segments=n, minor_segments=6, major_radius=r, minor_radius=gr, location=(0, y, 0), rotation=(math.pi / 2, 0, 0)))
for y in (-.72, 0, .72): obrecz(CY, RP + .08, .17, y)
postaw_('wirnik', 10, 11)      # obraca się w środku: dwanaście świetlnych klinów pokazujących do środka
for i in range(12):
    m = Matrix.Rotation(-i * math.pi / 6, 4, 'Y') @ T_((RP - .42, 0, 0)) @ Rx(math.pi / 2); plyta(N_, 'glow', MA, [(-.75, 0), (.30, -1.05), (.30, -.50), (-.18, 0), (.30, .50), (.30, 1.05)], .08, m, 0)
# ================= znaki ze światła =================
postaw_('zbeczka', 6, 4)      # beczka: dwie strzałki w kółko
for q in (0, math.pi):
    T = np.linspace(q + .35, q + 2.75, 22); r0, r1 = 1.75, 2.15; pyt(CY, [[(r0 * math.cos(a), 0, r0 * math.sin(a)), (r1 * math.cos(a), 0, r1 * math.sin(a)), (r1 * math.cos(b), 0, r1 * math.sin(b)), (r0 * math.cos(b), 0, r0 * math.sin(b))] for a, b in zip(T, T[1:])], 'glow'); a = q + 2.75; c = Vector((math.cos(a), 0, math.sin(a))); d = Vector((-math.sin(a), 0, math.cos(a))); pyt(CY, [[tuple(c * 1.35), tuple(c * 2.55), tuple(c * 1.95 + d * .95), tuple(c * 1.95 + d * .95)]], 'glow')
postaw_('zdop', 6, 4)      # dopalacz: trzy strzałki do przodu
for i in range(3): plyta(N_, 'glow', CY, [(-1.3, -.5), (0, .55), (1.3, -.5), (1.3, .05), (0, 1.10), (-1.3, .05)], .05, T_((0, 0, -1.2 + i * 1.15)) @ Rx(math.pi / 2), 0)
# ================= strzałka prowadząca =================
nowy('kompas', 3); plyta(N_, 'glow', CY, [(0, .62), (.40, -.30), (0, -.10), (-.40, -.30)], .03, T_((0, 0, .5)), 0); plyta(N_, 'chrome', GUN, [(0, .74), (.50, -.42), (0, -.20), (-.50, -.42)], .05, T_((0, 0, .46)), .012); K_['kompas'] = (K_['kompas'][0], 0, .5)
_f = _q[_q.index('for o in WSZ: o.data.transform'):].replace("'bieg-mesh.json'", "'pierscienie-mesh.json'").replace("'bieg.json'", "'pierscienie.json'").replace("f'bieg{i}.png'", "f'pierscienie{i}.png'").replace('size=160', 'size=600')
_i = _f.index('_e = kadry('); _f = _f[:_i] + "_e = kadry(_e, [((K_[q][0] + d * .45, -d, K_[q][2] + d * .35), (K_[q][0], 0, K_[q][2] + z), 40) for q, d, z in (('przeslo', 17, 0), ('pylon', 95, 15), ('filar', 40, -9), ('slup', 34, 10), ('meta', 44, 12), ('obrecz', 26, 0))])\n" + _f[_f.index('\n', _i) + 1:]
exec(_f.replace('exec(_e)', "exec(_e.replace('distance = .5', 'distance = 1.4').replace('samples = 48', 'samples = 24'))"))
