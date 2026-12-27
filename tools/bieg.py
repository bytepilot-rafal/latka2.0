"""Przeszkody i bonusy trybu Serock Run: rzeczy do przeskoczenia, do prześlizgnięcia się pod spodem i do ominięcia, sieć hycla, magnes, tarcza, rakieta.
Użycie: python bieg.py <fonty> <web/assets> <roboczy> [--preview]. Pas ma 1,25 m; przód przedmiotu patrzy w stronę gracza (−Y)."""
import sys
from pathlib import Path
_r = (Path(__file__).parent / 'rekwizyty.py').read_text(); exec(_r[_r.index('_z = (Path'):_r.index('# ---- brama startowa')])
import random; random.seed(5)
CZE, BIE, ZOL, POM = (.72, .03, .03), (.86, .86, .84), (.85, .56, .03), (1, .42, .02); DR_, DR2, TEK = (.36, .21, .10), (.27, .15, .07), (.46, .32, .19); K_ = {}; PX = [0]
def nowy(n, w=2.2): global N_; N_ = n; PX[0] += w; K_[n] = (PX[0], 0, 0); PX[0] += w; PIV[n] = (0, 0, 0); return n
def pasy(node, x0, x1, y, z0, z1, a, b, n, gr=.006, mat='paint'):
    """ukośne pasy ostrzegawcze na desce"""
    h = z1 - z0; w = (x1 - x0) / n; m = T_((0, y, 0)) @ Rx(math.pi / 2)
    for k in range(-1, n + 1):
        P = [(x0 + k * w, z0), (x0 + k * w + w / 2, z0), (x0 + k * w + w / 2 + h * .6, z1), (x0 + k * w + h * .6, z1)]; P = [(min(max(p, x0), x1), q) for p, q in P]
        if P[1][0] - P[0][0] + P[2][0] - P[3][0] > .02:
            Q = [p for i, p in enumerate(P) if i == 0 or p != P[i - 1]]
            if len(Q) > 2: plyta(node, mat, b, Q, gr, m, 0)
def lampka(node, x, y, z, col=POM, r=.055): cyl(node, 'chrome', CZ_, (x, y, z - .05), (x, y, z), r * .8, .004, 16); bm(node, 'glow', col, lambda: O.primitive_uv_sphere_add(segments=16, ring_count=10, radius=r, location=(x, y, z + r * .7)))
# ================= do przeskoczenia =================
nowy('zapora')
for s in (-1, 1):
    for q in (-1, 1): cyl(N_, 'chrome', ALU, (s * .46, q * .20, .0), (s * .46, 0, .50), .016, .002, 10)
    cube(N_, 'rubber', BLK, (s * .46, 0, .025), (.10, .52, .05), .012)
for z0, z1 in ((.10, .25), (.32, .49)): cube(N_, 'cloth', BIE, (0, 0, (z0 + z1) / 2), (1.14, .035, z1 - z0), .006); [pasy(N_, -.565, .565, q * .019, z0 + .006, z1 - .006, BIE, CZE, 6, .003, 'cloth') for q in (-1, 1)]
[lampka(N_, s * .46, 0, .53) for s in (-1, 1)]
nowy('jablka')
for k, (x, y) in enumerate(((-.30, 0), (.30, .04))):
    for z in (.05, .16, .27):
        for q in (-1, 1): cube(N_, 'cloth', DR_ if (k + q) % 2 else DR2, (x, y + q * .20, z), (.54, .016, .085), .004); cube(N_, 'cloth', DR2 if (k + q) % 2 else DR_, (x + q * .27, y, z), (.016, .40, .085), .004)
    for a in (-1, 1):
        for b in (-1, 1): cube(N_, 'cloth', DR2, (x + a * .25, y + b * .18, .16), (.035, .035, .32), .004)
    for i in range(5):
        for j in range(4): c = [(.62, .03, .02), (.50, .30, .03), (.30, .42, .04)][(i * j + k) % 3] if k else (.62, .03, .02); X, Y = x - .20 + i * .10 + random.uniform(-.01, .01), y - .14 + j * .094; H = .30 + .06 * (1 - ((i - 2) / 2.4) ** 2) * (1 - ((j - 1.5) / 2) ** 2) + random.uniform(0, .015); bm(N_, 'paint', c, lambda: O.primitive_uv_sphere_add(segments=12, ring_count=8, radius=.052, location=(X, Y, H)))
nowy('sidla')      # mały robot patrolowy: niski, z czerwonym okiem i kogutem
cube(N_, 'paint', LAK, (0, 0, .19), (.96, .56, .20), .075); cube(N_, 'chrome', CZ_, (0, 0, .13), (1.02, .60, .07), .03); cube(N_, 'chrome', (.01, .01, .013), (0, -.275, .21), (.56, .03, .10), .012); cube(N_, 'glow', HOT, (0, -.292, .21), (.40, .006, .030), .002); [cyl(N_, 'rubber', BLK, (s * .44, q, .09), (s * .53, q, .09), .09, .02, 20) for s in (-1, 1) for q in (-.17, .17)]
lampka(N_, 0, .04, .34, HOT, .060); path(N_, 'glow', HOT, [(-.42, -.20, .295), (-.42, .20, .295)], .010, 2); path(N_, 'glow', HOT, [(.42, -.20, .295), (.42, .20, .295)], .010, 2); [cyl(N_, 'chrome', GUN, (s * .30, .18, .28), (s * .30, .18, .40), .006, 0, 6) for s in (-1, 1)]
nowy('szlaban', 3)      # ramię szlabanu w poprzek całej ulicy
cube(N_, 'paint', (.75, .75, .77), (-2.25, .02, .50), (.34, .36, 1.0), .03); cube(N_, 'chrome', CZ_, (-2.25, .02, 1.03), (.38, .40, .07), .02); lampka(N_, -2.25, .02, 1.13, HOT, .07); cube(N_, 'cloth', BIE, (.05, -.02, .42), (4.36, .05, .10), .012); [pasy(N_, -2.10, 2.20, -.02 + q * .0265, .376, .464, BIE, CZE, 12, .003, 'cloth') for q in (-1, 1)]; cyl(N_, 'chrome', GUN, (-2.25, -.17, .42), (-2.25, .02, .42), .09, .01, 20); [cyl(N_, 'chrome', ALU, (x, -.02, .02), (x, -.02, .39), .014, 0, 8) for x in (.72, 2.12)]; [lampka(N_, x, -.02, .48, HOT, .034) for x in (-1.4, -.45, .5, 1.45)]
# ================= do prześlizgnięcia się pod spodem =================
nowy('schyl')
for s in (-1, 1): cyl(N_, 'chrome', ALU, (s * .59, 0, .03), (s * .59, 0, 1.52), .028, .003, 12); cube(N_, 'rubber', BLK, (s * .59, 0, .04), (.16, .60, .08), .02)
cube(N_, 'chrome', CZ_, (0, 0, 1.17), (1.16, .12, .62), .02); cube(N_, 'cloth', ZOL, (0, 0, .815), (1.16, .10, .11), .01)
for q in (-1, 1): pasy(N_, -.57, .57, q * .052, .765, .865, ZOL, (.02, .02, .022), 7, .003, 'cloth')
for s in (-1, 1): m = T_((0, s * .064, 1.17)) @ (Matrix.Rotation(math.pi, 4, 'Z') if s > 0 else Matrix.Identity(4)) @ Rx(math.pi / 2); tekst(N_, 'glow', 'SCHYL SIĘ', m @ T_((0, .13, 0)), .24, POM); [plyta(N_, 'glow', POM, [(-.10, .08), (0, -.03), (.10, .08), (.10, .0), (0, -.11), (-.10, .0)], .004, m @ T_((x, -.13, 0)), 0) for x in (-.36, 0, .36)]
nowy('dron')      # dron hycla z rozpiętą siatką
bm(N_, 'paint', LAK, lambda: O.primitive_uv_sphere_add(segments=28, ring_count=16, radius=.19, location=(0, 0, 1.72))); cyl(N_, 'chrome', (.01, .01, .013), (0, -.150, 1.72), (0, -.196, 1.72), .085, .012, 24); cyl(N_, 'glow', HOT, (0, -.197, 1.72), (0, -.202, 1.72), .050, 0, 20); path(N_, 'glow', HOT, [(.193 * math.cos(t), .193 * math.sin(t), 1.72) for t in np.linspace(0, 2 * math.pi, 33)], .010, 2)
for a in (-1, 1):
    for b in (-1, 1): p = (a * .46, b * .24, 1.80); cyl(N_, 'chrome', GUN, (a * .12, b * .08, 1.76), p, .016, .002, 8); cyl(N_, 'chrome', CZ_, (p[0], p[1], 1.76), (p[0], p[1], 1.86), .038, .006, 14); cyl(N_, 'rubber', (.10, .10, .11), (p[0], p[1], 1.872), (p[0], p[1], 1.878), .155, 0, 28); path(N_, 'chrome', ALU, [(p[0] + .165 * math.cos(t), p[1] + .165 * math.sin(t), 1.86) for t in np.linspace(0, 2 * math.pi, 25)], .008, 2)
cyl(N_, 'chrome', ALU, (-.60, 0, 1.50), (.60, 0, 1.50), .016, .003, 10); cyl(N_, 'glow', HOT, (-.60, 0, .775), (.60, 0, .775), .014, 0, 10); [cyl(N_, 'chrome', GUN, (s * .30, 0, 1.50), (s * .12, 0, 1.60), .008, 0, 6) for s in (-1, 1)]
for k in range(11): x = -.60 + k * .12; cyl(N_, 'cloth', (.70, .72, .70), (x, 0, .78), (x, 0, 1.50), .0055, 0, 5)
for k in range(1, 7): z = .78 + k * .103; cyl(N_, 'cloth', (.70, .72, .70), (-.60, 0, z), (.60, 0, z), .0055, 0, 5)
nowy('pranie', 3)      # pranie na sznurze między dwoma słupkami
for s in (-1, 1): cyl(N_, 'cloth', DR2, (s * 2.15, 0, 0), (s * 2.15, 0, 1.86), .045, .006, 12); cyl(N_, 'cloth', DR2, (s * 2.15 - .22, 0, 1.76), (s * 2.15 + .22, 0, 1.76), .026, .004, 10)
zw = lambda x: 1.74 - .10 * (1 - (x / 2.15) ** 2); path(N_, 'cloth', (.8, .8, .78), [(x, 0, zw(x)) for x in np.linspace(-2.15, 2.15, 25)], .008, 2)
def szmata(x, w, dol, col, ks=None, fal=.035, gora=0):
    """tkanina z fałdami, opuszczona ze sznura"""
    m = bpy.data.meshes.new('t'); nu, nv = 13, 9; V, F = [], []
    for q in (0, 1):
        for j in range(nv):
            for i in range(nu): u, v = i / (nu - 1), j / (nv - 1); X = x + (u - .5) * w * (ks(v) if ks else 1); V.append((X, fal * (.4 + v) * math.sin(u * 9 + x * 5 + v * 1.4) + q * .010, zw(x) - .015 - gora - v * (zw(x) - gora - dol) + .012 * math.sin(u * 7) * v))
    for q in (0, 1):
        for j in range(nv - 1):
            for i in range(nu - 1): a = q * nu * nv + j * nu + i; f = (a, a + 1, a + nu + 1, a + nu); F.append(f if q else f[::-1])
    m.from_pydata(V, [], F); m.update(); [setattr(p, 'use_smooth', True) for p in m.polygons]; obj(N_, 'cloth', m, col); [cube(N_, 'cloth', (.62, .42, .20), (x + s * w * .40, 0, zw(x) - .01), (.018, .036, .075), .004) for s in (-1, 1)]
kosz = lambda v: 1.0 if v > .30 else 1.62; szmata(-1.52, .50, .80, (.78, .10, .10), kosz); szmata(-.80, .62, .82, (.85, .85, .82)); szmata(-.10, .48, .84, (.10, .28, .62), kosz); szmata(.62, .66, .80, (.90, .62, .10)); szmata(1.36, .50, .86, (.12, .45, .30), kosz); szmata(1.84, .22, 1.10, (.8, .8, .8))
nowy('rusztow', 3)      # rusztowanie nad całą szerokością
for s in (-1, 1):
    for q in (-.38, .38): cyl(N_, 'chrome', ALU, (s * 2.10, q, .04), (s * 2.10, q, 1.95), .026, .002, 12); cube(N_, 'chrome', GUN, (s * 2.10, q, .02), (.16, .16, .03), .006)
    cyl(N_, 'chrome', ALU, (s * 2.10, -.38, .30), (s * 2.10, .38, 1.55), .018, 0, 8); [cyl(N_, 'chrome', ALU, (s * 2.10, -.38, z), (s * 2.10, .38, z), .020, 0, 10) for z in (.9, 1.9)]
[cyl(N_, 'chrome', ALU, (-2.10, q, z), (2.10, q, z), .022, 0, 10) for q in (-.38, .38) for z in (.86, 1.40, 1.90)]
for k in range(4): cube(N_, 'cloth', (DR_, TEK)[k % 2], (0, -.29 + k * .19, .905), (4.24, .175, .040), .006)
for q in (-1, 1): cube(N_, 'cloth', ZOL, (0, q * .415, .84), (4.24, .022, .14), .004); pasy(N_, -2.11, 2.11, q * .427, .775, .905, ZOL, (.02, .02, .022), 22, .003, 'cloth')
cyl(N_, 'paint', (.10, .30, .60), (-.95, .05, .925), (-.95, .05, 1.20), .13, .012, 24); cyl(N_, 'paint', (.80, .80, .78), (-.60, -.08, .925), (-.60, -.08, 1.12), .10, .010, 24); cube(N_, 'cloth', (.62, .28, .18), (.85, .05, 1.00), (.52, .26, .14), .01); cube(N_, 'cloth', (.58, .25, .16), (.92, .05, 1.14), (.38, .24, .13), .01); [lampka(N_, x, -.42, .95, POM, .04) for x in (-1.9, 0, 1.9)]
# ================= do ominięcia =================
nowy('kontener')
cube(N_, 'paint', LAK, (0, 0, .66), (1.02, .86, .98), .05); cube(N_, 'paint', (.42, .42, .43), (0, -.02, 1.20), (1.10, .96, .10), .04); cube(N_, 'chrome', CZ_, (0, -.50, 1.18), (.96, .05, .05), .02); [cube(N_, 'paint', (.50, .50, .51), (x, -.435, .66), (.05, .03, .84), .012) for x in (-.36, -.12, .12, .36)]; [cyl(N_, 'rubber', BLK, (s * .42 - .04, q, .09), (s * .42 + .04, q, .09), .09, .015, 18) for s in (-1, 1) for q in (-.30, .30)]; [cube(N_, 'cloth', BIE, (s * .40, -.445, .28), (.16, .012, .10), .002) for s in (-1, 1)]; [cube(N_, 'cloth', CZE, (s * .40, -.452, .28), (.055, .012, .10), .002) for s in (-1, 1)]
nowy('paczki')
for k in range(3): cube(N_, 'cloth', DR2, (0, -.36 + k * .36, .045), (1.06, .10, .09), .004)
for k in range(6): cube(N_, 'cloth', DR_, (-.46 + k * .184, 0, .105), (.13, .88, .024), .003)
for x, y, z, a, b, h, r in ((-.27, -.18, .12, .50, .46, .40, .04), (.27, -.17, .12, .48, .44, .36, -.05), (-.25, .27, .12, .52, .36, .44, .02), (.28, .26, .12, .46, .38, .48, .05), (-.20, -.10, .53, .56, .48, .38, -.10), (.32, .02, .60, .38, .42, .32, .12), (.02, .02, .93, .44, .40, .32, .20)):
    m = T_((x, y, z + h / 2)) @ Matrix.Rotation(r, 4, 'Z'); cube(N_, 'cloth', tuple(c * random.uniform(.85, 1.1) for c in TEK), (x, y, z + h / 2), (a, b, h), .008, (0, 0, r)); m2 = m @ T_((0, 0, h / 2 + .002)); plyta(N_, 'cloth', (.72, .60, .40), [(-a / 2, -.03), (a / 2, -.03), (a / 2, .03), (-a / 2, .03)], .002, m2, 0); plyta(N_, 'cloth', BIE, [(-.07, -.05), (.07, -.05), (.07, .05), (-.07, .05)], .002, m @ T_((a * .22, -b / 2 - .002, h * .1)) @ Rx(math.pi / 2), 0)
nowy('stragan')
[cyl(N_, 'cloth', DR2, (s * .54, q, 0), (s * .54, q, 1.62 + (.18 if q > 0 else 0)), .030, .004, 10) for s in (-1, 1) for q in (-.42, .42)]; cube(N_, 'cloth', DR_, (0, 0, .70), (1.14, .92, .05), .01); [cube(N_, 'cloth', (DR_, DR2)[k % 2], (0, -.45, .10 + k * .125), (1.10, .03, .115), .005) for k in range(5)]
for k in range(8): m = T_((-.56 + k * .16, 0, 1.76)) @ Matrix.Rotation(.20, 4, 'X'); plyta(N_, 'cloth', (CZE, BIE)[k % 2], [(-.08, -.66), (.08, -.66), (.08, .54), (-.08, .54)], .02, m, .004); plyta(N_, 'cloth', (CZE, BIE)[k % 2], [(-.08, 0), (.08, 0), (.08, -.10), (0, -.16), (-.08, -.10)], .012, m @ T_((0, -.655, .01)) @ Rx(math.pi / 2 - .2), .002)
for k, c in enumerate(((.62, .04, .03), (.90, .42, .03), (.22, .45, .05), (.85, .70, .08))):
    x = -.40 + k * .267; cube(N_, 'cloth', TEK, (x, -.12, .77), (.24, .52, .09), .008)
    for i in range(3):
        for j in range(5): bm(N_, 'paint', c, lambda: O.primitive_uv_sphere_add(segments=10, ring_count=7, radius=.045, location=(x - .072 + i * .072, -.32 + j * .096, .835 + random.uniform(0, .02))))
path(N_, 'glow', (1, .62, .22), [(-.5 + k * .1, -.44, 1.50 - .05 * math.sin(k / 10 * math.pi)) for k in range(11)], .010, 2)
# ================= hycel: siatka na kiju i sieć na psa =================
nowy('siatka', 1.4)
cyl(N_, 'chrome', ALU, (0, 0, -.35), (0, 0, 1.10), .017, .002, 12); cyl(N_, 'rubber', BLK, (0, 0, -.36), (0, 0, .10), .023, .004, 12); r = .30; path(N_, 'chrome', ALU, [(0, r * math.sin(t), 1.40 - r * math.cos(t)) for t in np.linspace(0, 2 * math.pi, 33)], .014, 3); path(N_, 'glow', HOT, [(0, (r + .018) * math.sin(t), 1.40 - (r + .018) * math.cos(t)) for t in np.linspace(0, 2 * math.pi, 33)], .006, 2)
for k in range(10): t = k * math.pi / 5; path(N_, 'cloth', BIE, [(-.62 * (1 - (1 - u) ** 1.6), r * math.sin(t) * (1 - u) ** .7, 1.40 - .16 * u - r * math.cos(t) * (1 - u) ** .7) for u in np.linspace(0, 1, 7)], .004, 1)
for u in (.2, .42, .64, .84): path(N_, 'cloth', BIE, [(-.62 * (1 - (1 - u) ** 1.6), r * math.sin(t) * (1 - u) ** .7, 1.40 - .16 * u - r * math.cos(t) * (1 - u) ** .7) for t in np.linspace(0, 2 * math.pi, 21)], .004, 1)
nowy('siec', 1.6); R0, H0 = .92, 1.02
for k in range(16): t = k * math.pi / 8; path(N_, 'cloth', BIE, [(R0 * math.sin(a) ** .8 * math.cos(t), R0 * math.sin(a) ** .8 * math.sin(t), H0 * math.cos(a)) for a in np.linspace(.02, math.pi / 2, 10)], .007, 1)
for a in np.linspace(.22, math.pi / 2, 8): path(N_, 'cloth', BIE, [(R0 * math.sin(a) ** .8 * math.cos(t), R0 * math.sin(a) ** .8 * math.sin(t), H0 * math.cos(a)) for t in np.linspace(0, 2 * math.pi, 33)], .007, 1)
path(N_, 'glow', HOT, [(R0 * math.cos(t), R0 * math.sin(t), .03) for t in np.linspace(0, 2 * math.pi, 49)], .018, 3); [bm(N_, 'chrome', GUN, lambda: O.primitive_uv_sphere_add(segments=12, ring_count=8, radius=.05, location=(R0 * math.cos(t), R0 * math.sin(t), .05))) for t in np.linspace(0, 2 * math.pi, 9)[:8]]
# ================= bonusy =================
def obrecz2(col): path(N_, 'glow', col, [(.44 * math.cos(t), 0, .44 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 41)], .016, 3); path(N_, 'chrome', CHR, [(.48 * math.cos(t), 0, .48 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 41)], .018, 3)
nowy('magnes', 1.2); obrecz2(CY); U = [(.17 * math.cos(t), 0, -.06 + .17 * math.sin(t) * -1) for t in np.linspace(0, math.pi, 13)]; path(N_, 'paint', CZE, [(.17, 0, .10), *U, (-.17, 0, .10)], .062, 5); [cyl(N_, 'chrome', CHR, (s * .17, 0, .10), (s * .17, 0, .20), .064, .006, 18) for s in (-1, 1)]; [path(N_, 'glow', CY, [(s * .17, 0, .235), (s * .13, 0, .27), (s * .20, 0, .30)], .010, 2) for s in (-1, 1)]
nowy('tarczab', 1.2); obrecz2((.2, 1, .4)); SH = [(0, -.28), (.14, -.18), (.22, -.02), (.22, .18), (0, .25), (-.22, .18), (-.22, -.02), (-.14, -.18)]; plyta(N_, 'chrome', CHR, SH, .06, Rx(math.pi / 2), .015); [plyta(N_, 'paint', (.05, .45, .20), [(x * .80, y * .80) for x, y in SH], .07, Rx(math.pi / 2), .006)]; [plyta(N_, 'glow', (.2, 1, .4), [(-.035, -.12), (.035, -.12), (.035, .12), (-.035, .12)], .08, Rx(math.pi / 2) @ Matrix.Rotation(a, 4, 'Z'), 0) for a in (0, math.pi / 2)]
nowy('rakieta', 1.2); obrecz2(POM); cyl(N_, 'paint', BIE, (0, 0, -.16), (0, 0, .10), .085, .01, 24); bm(N_, 'paint', CZE, lambda: O.primitive_cone_add(vertices=24, radius1=.085, radius2=.008, depth=.17, location=(0, 0, .185))); cyl(N_, 'chrome', CY, (0, -.080, .02), (0, -.092, .02), .040, .004, 18); [plyta(N_, 'paint', CZE, [(.07, -.18), (.19, -.24), (.17, -.10), (.07, -.02)], .018, Matrix.Rotation(a, 4, 'Z') @ Rx(math.pi / 2), .004) for a in (0, 2.094, 4.189)]; cyl(N_, 'chrome', GUN, (0, 0, -.20), (0, 0, -.16), .06, .004, 20); bm(N_, 'glow', POM, lambda: O.primitive_cone_add(vertices=20, radius1=.008, radius2=.050, depth=.14, location=(0, 0, -.27)))
nowy('razy2', 1.2); obrecz2(MA); [tekst(N_, 'glow', '×2', T_((0, s * .022, 0)) @ (Matrix.Rotation(math.pi, 4, 'Z') if s > 0 else Matrix.Identity(4)) @ Rx(math.pi / 2), .52, (1, .75, .12)) for s in (-1, 1)]
for n in ('magnes', 'tarczab', 'rakieta', 'razy2', 'siatka'): K_[n] = (K_[n][0], 0, .9)
for o in WSZ: o.data.transform(T_(K_[o['node']]))
for n, p in K_.items(): PIV[n] = p
i0 = _z.index("PIV = dict(body", _b); i1 = _z.index('\n', i0); _e = (_z[_b:i0] + _z[i1:]).replace('rider-mesh.json', 'bieg-mesh.json').replace('rider.json', 'bieg.json').replace("f'rider{i}.png'", "f'bieg{i}.png'").replace('primitive_plane_add(size=8, location=(0, 0, -.005))', 'primitive_plane_add(size=160, location=(0, 0, -.005))')
_s = (Path(__file__).parent / 'skuter.py').read_text(); exec(_s[_s.index('def kadry('):_s.index('\n', _s.index('def kadry('))])
kd = lambda *n: ((np.mean([K_[q][0] for q in n]), -7.5, 2.2), (np.mean([K_[q][0] for q in n]), 0, .7), 38)
_e = kadry(_e, [kd('zapora', 'jablka', 'sidla'), kd('szlaban'), kd('schyl', 'dron'), kd('pranie'), kd('rusztow'), kd('kontener', 'paczki', 'stragan'), kd('siatka', 'siec'), ((np.mean([K_[q][0] for q in ('magnes', 'tarczab', 'rakieta', 'razy2')]), -7, .6), (np.mean([K_[q][0] for q in ('magnes', 'tarczab', 'rakieta', 'razy2')]), 0, 0), 60)]).replace('(.12, .14, .2, 1)', '(.10, .11, .15, 1)').replace('samples = 12', 'samples = 8')
exec(_e)
