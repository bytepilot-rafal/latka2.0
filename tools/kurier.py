"""Rzeczy trybu Kurier Łatka: pizza, paczka, kwiaty, tort, burgery, zakupy, torba termiczna na motor, strzałka kierunku i pierścień odbioru.
Użycie: python kurier.py <fonty> <web/assets> <roboczy> [--preview]. Przedmioty stoją w zerze, przód patrzy w −Y; strzałka wskazuje +Y."""
import sys
from pathlib import Path
_q = (Path(__file__).parent / 'bieg.py').read_text(); _r = (Path(__file__).parent / 'rekwizyty.py').read_text(); exec(_r[_r.index('_z = (Path'):_r.index('# ---- brama startowa')])
import random; random.seed(11)
exec(_q[_q.index('CZE, BIE'):_q.index('def pasy(')]); I_ = Matrix.Identity(4); RZ_ = lambda a: Matrix.Rotation(a, 4, 'Z')
def pudlo(c, s, col, tas=None):
    """karton z taśmą i widocznym łączeniem klap"""
    cube(N_, 'cloth', col, c, s, .008); x, y, z = c; a, b, h = s; top = z + h / 2
    if tas: cube(N_, 'paint', tas, (x, y, top + .0006), (.052, b + .003, .0012), 0); [cube(N_, 'paint', tas, (x, y + q * (b / 2 + .0006), top - .04), (.052, .0012, .08), 0) for q in (-1, 1)]
    cube(N_, 'cloth', tuple(v * .35 for v in col), (x, y, top - .0002), (.003, b * .98, .0012), 0)
def lapka(m, r, col, gr=.002, mat='paint'):
    """odcisk łapy"""
    plyta(N_, mat, col, [(r * .52 * math.cos(t) * (1 + .12 * math.cos(3 * t)), -r * .30 + r * .42 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 28, endpoint=False)], gr, m, 0)
    for a, d in ((-.92, .66), (-.32, .86), (.32, .86), (.92, .66)): plyta(N_, mat, col, [(r * d * math.sin(a) + r * .17 * math.cos(t), r * d * math.cos(a) - r * .05 + r * .23 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 18, endpoint=False)], gr, m, 0)
nowy('pizza')
for k, z in enumerate((.026, .080)):
    cube(N_, 'cloth', (.80, .76, .68), (0, 0, z), (.40, .40, .046), .004, (0, 0, .05 * k)); cube(N_, 'cloth', (.34, .24, .14), (0, -.2005, z - .004), (.36, .002, .003), 0, (0, 0, 0))
    for q in (0, 1): cube(N_, 'cloth', CZE, (0, (q * 2 - 1) * .2008, z + .006), (.34, .0015, .016), 0)
m = T_((0, 0, .1035)) @ RZ_(.05); tekst(N_, 'cloth', 'PIZZA', m @ T_((0, -.115, 0)), .115, CZE, .0008); C_ = [(.105 * math.cos(t), .045 + .105 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 40, endpoint=False)]; plyta(N_, 'cloth', (.70, .34, .08), C_, .0016, m, 0); plyta(N_, 'cloth', (.86, .56, .12), [(x * .88, .045 + (y - .045) * .88) for x, y in C_], .0022, m, 0)
for a, d in ((.4, .05), (1.7, .06), (2.9, .045), (4.1, .062), (5.3, .055), (0, 0)): plyta(N_, 'cloth', (.52, .05, .03), [(d * math.cos(a) + .018 * math.cos(t), .045 + d * math.sin(a) + .018 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 14, endpoint=False)], .0032, m, 0)
nowy('paczka')
pudlo((0, 0, .15), (.42, .32, .30), TEK, (.42, .30, .16)); plyta(N_, 'cloth', BIE, [(-.075, -.05), (.075, -.05), (.075, .05), (-.075, .05)], .001, T_((.115, 0, .3015)) @ RZ_(.04), 0)
[cube(N_, 'cloth', (.03, .03, .03), (.055 + i * .0085, -.02, .3024), ((.004, .0065, .003)[i % 3], .034, .0008), 0) for i in range(13)]; lapka(T_((-.02, -.1605, .13)) @ Rx(math.pi / 2), .075, (.10, .07, .05), .0008, 'cloth')
nowy('kwiaty')
bm(N_, 'cloth', (.80, .66, .50), lambda: O.primitive_cone_add(vertices=28, radius1=.028, radius2=.150, depth=.30, location=(0, 0, .15), end_fill_type='NOTHING')); torus(N_, 'cloth', (.70, .06, .20), (0, 0, .10), .072, .010, 'Z', 28, 8)
for i in range(26):
    a, r = i * 2.4, .150 * math.sqrt((i + .5) / 26); x, y, z = r * math.cos(a), r * math.sin(a), .355 - r * r * 2.4 + random.uniform(-.01, .014); col = [(.80, .05, .10), (.88, .50, .62), (.88, .84, .78), (.90, .55, .06), (.46, .16, .62)][i % 5]
    bm(N_, 'cloth', col, lambda: O.primitive_uv_sphere_add(segments=12, ring_count=8, radius=.026, location=(x, y, z), scale=(1, 1, .8)))
    for k in range(6): t = k * math.pi / 3 + i; bm(N_, 'cloth', tuple(c * .9 for c in col), lambda: O.primitive_uv_sphere_add(segments=8, ring_count=5, radius=.021, location=(x + .024 * math.cos(t), y + .024 * math.sin(t), z - .008), scale=(1, 1, .5)))
for i in range(16): a = i * 2.4 + .6; r = .10 + .06 * (i % 3) / 2; cyl(N_, 'cloth', (.10, .28, .08), (r * .7 * math.cos(a), r * .7 * math.sin(a), .25), (r * 1.25 * math.cos(a), r * 1.25 * math.sin(a), .345 + .02 * (i % 2)), .013, 0, 6, .002)
nowy('tort')
cube(N_, 'cloth', (.86, .52, .62), (0, 0, .125), (.34, .34, .25), .010); cube(N_, 'cloth', (.90, .62, .70), (0, 0, .245), (.352, .352, .040), .008)
for q in (0, 1): cube(N_, 'paint', BIE, (0, 0, .134), ((.036, .358, .268) if q else (.358, .036, .268)), .003)
for a in range(6): t = a * math.pi / 3; path(N_, 'paint', BIE, [(.085 * u * math.cos(t) + .02 * math.sin(u * 3.1) * -math.sin(t), .085 * u * math.sin(t) + .02 * math.sin(u * 3.1) * math.cos(t), .272 + .055 * math.sin(u * 3.1)) for u in np.linspace(0, 1, 9)], .009, 3)
plyta(N_, 'cloth', BIE, [(-.10, -.035), (.10, -.035), (.10, .035), (-.10, .035)], .001, T_((0, -.1805, .075)) @ Rx(math.pi / 2), 0); tekst(N_, 'cloth', 'TORT', T_((0, -.1822, .075)) @ Rx(math.pi / 2), .062, (.62, .10, .26), .0006)
nowy('burger')
cube(N_, 'cloth', (.44, .29, .15), (0, 0, .15), (.25, .16, .30), .005); [cube(N_, 'cloth', (.40, .26, .13), (0, q * .079, .312), (.245, .003, .05), 0, (q * -.10, 0, 0)) for q in (-1, 1)]
for q in (0, 1):
    m = RZ_(q * math.pi) @ T_((0, -.0812, 0)) @ Rx(math.pi / 2); tekst(N_, 'cloth', 'SEROCK', m @ T_((0, .085, 0)), .052, (.05, .035, .025), .0006); tekst(N_, 'cloth', 'BURGER', m @ T_((0, .045, 0)), .052, (.05, .035, .025), .0006)
    plyta(N_, 'cloth', (.86, .48, .10), [(.055 * math.cos(t), .195 + .040 * math.sin(t)) for t in np.linspace(0, math.pi, 18)], .0012, m, 0); plyta(N_, 'cloth', (.20, .46, .10), [(-.058, .178), (.058, .178), (.058, .188), (-.058, .188)], .0012, m, 0); plyta(N_, 'cloth', (.20, .09, .05), [(-.054, .164), (.054, .164), (.054, .176), (-.054, .176)], .0012, m, 0); plyta(N_, 'cloth', (.86, .48, .10), [(-.052, .146), (.052, .146), (.055, .162), (-.055, .162)], .0012, m, 0)
for i in range(9): cube(N_, 'cloth', (.86, .62, .16), (-.08 + i * .02, .01 * (i % 3 - 1), .315 + .012 * (i % 4)), (.011, .011, .11), .002, (.12 * (i % 3 - 1), .10 * (i - 4) / 4, 0))
nowy('zakupy')
cube(N_, 'cloth', (.50, .36, .21), (0, 0, .17), (.30, .19, .34), .005); lapka(T_((0, -.0962, .17)) @ Rx(math.pi / 2), .085, (.10, .30, .12), .0008, 'cloth')
for x, y, r in ((-.08, .02, .12), (-.02, -.02, -.10)): path(N_, 'cloth', (.62, .36, .12), [(x + r * u * .5, y, .22 + u * .34) for u in np.linspace(0, 1, 9)], .030, 4)
for k in range(5): path(N_, 'cloth', (.14, .42, .10), [(.075 + .03 * math.cos(k) * u, .03 + .05 * math.sin(k * 1.4) * u * u, .28 + .22 * u) for u in np.linspace(0, 1, 7)], .010, 2)
[bm(N_, 'paint', c, lambda: O.primitive_uv_sphere_add(segments=16, ring_count=10, radius=.040, location=p)) for p, c in (((.04, -.045, .355), (.66, .04, .03)), ((.10, -.05, .350), (.66, .04, .03)), ((.115, .03, .345), (.86, .42, .03)))]
nowy('torba')      # torba termiczna kuriera, stoi z tyłu motoru
CZR, SZ = (.55, .015, .03), (.80, .82, .84); cube(N_, 'cloth', CZR, (0, 0, .22), (.46, .40, .44), .030); cube(N_, 'cloth', (.42, .012, .025), (0, 0, .432), (.475, .415, .045), .016); path(N_, 'cloth', BLK, [(.232 * math.cos(t) if abs(math.cos(t)) < .98 else .232 * np.sign(math.cos(t)), 0, .1) for t in (0, .01)], .002, 1)
for z in (.085, .355): cube(N_, 'chrome', SZ, (0, 0, z), (.466, .406, .030), .004)
for q in (0, 1): m = RZ_(q * math.pi) @ T_((0, -.2025, 0)) @ Rx(math.pi / 2); lapka(m @ T_((0, .245, 0)), .075, BIE, .003, 'cloth'); tekst(N_, 'cloth', 'KURIER ŁATKA', m @ T_((0, .135, 0)), .072, BIE, .0015)
for q in (-1, 1): m = RZ_(q * math.pi / 2) @ T_((0, -.2325, 0)) @ Rx(math.pi / 2); lapka(m @ T_((0, .215, 0)), .095, BIE, .003, 'cloth')
path(N_, 'cloth', BLK, [(-.10, 0, .455), (-.07, 0, .495), (.07, 0, .495), (.10, 0, .455)], .013, 3); [cyl(N_, 'glow', CY, a, b, .007, 0, 8) for a, b in (((-.232, -.202, .02), (.232, -.202, .02)), ((-.232, -.202, .02), (-.232, .202, .02)), ((.232, -.202, .02), (.232, .202, .02)))]
nowy('strzalka', 1.6)      # gruba strzałka: chromowana oprawa i świecący środek
ST_ = [(0, .62), (.40, .10), (.17, .10), (.17, -.46), (-.17, -.46), (-.17, .10), (-.40, .10)]; SB_ = [(0, .52), (.27, .165), (.11, .165), (.11, -.40), (-.11, -.40), (-.11, .165), (-.27, .165)]
plyta(N_, 'chrome', GUN, ST_, .10, T_((0, 0, -.05)), .025); [plyta(N_, 'glow', CY, SB_, .012, T_((0, 0, z)), 0) for z in (-.060, .048)]; [cyl(N_, 'glow', CY, (a[0] * 1.03, a[1] * 1.03, 0), (b[0] * 1.03, b[1] * 1.03, 0), .016, 0, 8) for a, b in zip(ST_, ST_[1:] + ST_[:1])]
nowy('krag', 7); R_ = 4.0      # pierścień odbioru na ziemi: dwie obręcze i znaki do środka
for r, g in ((R_, .035), (R_ - .30, .012)): path(N_, 'glow', CY, [(r * math.cos(t), r * math.sin(t), .05) for t in np.linspace(0, 2 * math.pi, 97)], g, 3)
for k in range(12): m = RZ_(k * math.pi / 6) @ T_((0, R_ - .85, .045)); plyta(N_, 'glow', CY, [(0, -.26), (.24, .06), (.24, .20), (0, -.12), (-.24, .20), (-.24, .06)], .010, m, 0)
nowy('kula', 1.2); bm(N_, 'glow', CY, lambda: O.primitive_uv_sphere_add(segments=20, ring_count=12, radius=.10, location=(0, 0, 0))); torus(N_, 'chrome', CHR, (0, 0, 0), .125, .012, 'Z', 36, 8)
for n in ('kula', 'strzalka'): K_[n] = (K_[n][0], 0, .9)
_f = _q[_q.index('for o in WSZ: o.data.transform'):].replace("'bieg-mesh.json'", "'kurier-mesh.json'").replace("'bieg.json'", "'kurier.json'").replace("f'bieg{i}.png'", "f'kurier{i}.png'")
_i = _f.index('_e = kadry('); _f = _f[:_i] + "_e = kadry(_e, [((np.mean([K_[q][0] for q in n]), -y, y * .55), (np.mean([K_[q][0] for q in n]), 0, z), 34) for n, y, z in ((('pizza',), 1.3, .05), (('paczka',), 1.4, .15), (('kwiaty',), 1.4, .2), (('tort',), 1.3, .15), (('burger',), 1.3, .17), (('zakupy',), 1.6, .25), (('torba',), 1.9, .2), (('strzalka',), 2.8, .9), (('krag',), 13, 0))])\n" + _f[_f.index('\n', _i) + 1:]
exec(_f)
