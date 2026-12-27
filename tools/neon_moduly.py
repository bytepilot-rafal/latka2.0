"""Moduły techniczne na elewacje i dachy (web/neon.js stawia je jako instancje): klimatyzator, kanał z kablami, skrzynka, czerpnia, antena, talerz, panel słoneczny.
Użycie: python neon_moduly.py <fonty> <web/assets> <roboczy> [--preview]. Moduł ścienny: ściana w y = 0, wystaje w −Y, środek w zerze; dachowy stoi na z = 0."""
import sys
from pathlib import Path
_r = (Path(__file__).parent / 'rekwizyty.py').read_text(); exec(_r[_r.index('_z = (Path'):_r.index('# ---- brama startowa')])
import random; random.seed(3)
BIA, SZA, CIE = (.62, .63, .64), (.20, .21, .23), (.055, .058, .066); K_ = {}; PX = [0]; CYJ, MAG, ZIE, CZR = (.02, .75, 1), (1, .05, .55), (.05, 1, .35), (1, .03, .02)
def nowy(n, w=2.): global N_; N_ = n; PX[0] += w; K_[n] = (PX[0], 0, 0); PX[0] += w; PIV[n] = (0, 0, 0); return n
def sruby(P, y, c=SZA): [cyl(N_, 'chrome', c, (x, y, z), (x, y - .006, z), .008, .001, 6) for x, z in P]
nowy('klima')
cube(N_, 'cloth', BIA, (0, -.25, 0), (.86, .32, .60), .030); cube(N_, 'cloth', (.50, .51, .53), (.335, -.415, 0), (.15, .014, .54), .006)
cyl(N_, 'cloth', CIE, (-.10, -.405, 0), (-.10, -.413, 0), .245, .002, 40)
for r in (.06, .105, .15, .195, .24): bm(N_, 'chrome', SZA, lambda: O.primitive_torus_add(major_radius=r, minor_radius=.0045, major_segments=36, minor_segments=6, location=(-.10, -.428, 0), rotation=(math.pi / 2, 0, 0)))
for k in range(3): a = k * math.pi * 2 / 3 + .3; cube(N_, 'cloth', (.12, .125, .13), (-.10 + .12 * math.cos(a), -.418, .12 * math.sin(a)), (.20, .006, .085), .003, (0, -a, 0))
for k in range(4): a = k * math.pi / 2 + .785; cyl(N_, 'chrome', SZA, (-.10, -.43, 0), (-.10 + .25 * math.cos(a), -.428, .25 * math.sin(a)), .004, .001, 6)
[cube(N_, 'rubber', CIE, (.335, -.424, -.20 + k * .05), (.11, .006, .012), .002) for k in range(9)]; cube(N_, 'glow', ZIE, (.375, -.4235, .245), (.018, .006, .010), .001)
for s in (-1, 1): cube(N_, 'chrome', SZA, (s * .28, -.22, -.325), (.04, .44, .04), .004); cube(N_, 'chrome', SZA, (s * .28, -.012, -.22), (.04, .024, .25), .004)
for q in (0, 1): cyl(N_, 'rubber', CIE if q else BIA, (.44, -.20 - q * .05, -.12), (.47, -.03 - q * .02, -.40), .013, .002, 10)
nowy('kanal')
cube(N_, 'chrome', SZA, (0, -.012, 0), (.24, .024, 2.5), .004); [cube(N_, 'chrome', (.30, .31, .33), (s * .115, -.045, 0), (.012, .09, 2.5), .003) for s in (-1, 1)]
for k, (x, c, r) in enumerate(((-.075, CIE, .020), (-.03, (.30, .04, .03), .013), (.005, CIE, .016), (.04, (.05, .10, .28), .012), (.078, CIE, .021))): cyl(N_, 'rubber', c, (x, -.045, -1.24), (x, -.045, 1.24), r, .001, 12)
for z in (-1.05, -.42, .22, .86): cube(N_, 'chrome', (.34, .35, .37), (0, -.078, z), (.252, .012, .045), .004); sruby([(-.10, z), (.10, z)], -.084)
cube(N_, 'glow', CYJ, (.0, -.086, .54), (.16, .006, .012), .002)
nowy('skrzynka')
cube(N_, 'paint', (.10, .11, .125), (0, -.11, 0), (.52, .22, .70), .018); cube(N_, 'paint', (.13, .14, .16), (0, -.226, .0), (.46, .014, .64), .008); cube(N_, 'chrome', SZA, (.17, -.240, .0), (.022, .018, .11), .005)
[cube(N_, 'rubber', CIE, (-.06, -.2345, -.20 + k * .032), (.24, .005, .010), .001) for k in range(6)]; cube(N_, 'glow', MAG, (-.10, -.2345, .22), (.14, .005, .014), .002); [cube(N_, 'glow', c, (.10 + k * .035, -.2345, .22), (.014, .005, .014), .002) for k, c in enumerate((ZIE, (1, .4, .02)))]
sruby([(s * .20, q * .29) for s in (-1, 1) for q in (-1, 1)], -.234); [cyl(N_, 'chrome', SZA, (x, -.09, .34), (x, -.03, .52), .022, .003, 12) for x in (-.14, .02)]
nowy('czerpnia')
cube(N_, 'chrome', (.26, .27, .29), (0, -.05, 0), (.70, .10, .50), .010); cube(N_, 'rubber', CIE, (0, -.098, 0), (.62, .012, .42), .003); [cube(N_, 'chrome', (.33, .34, .36), (0, -.112, -.175 + k * .050), (.62, .040, .006), .001, (.62, 0, 0)) for k in range(8)]; sruby([(s * .33, q * .23) for s in (-1, 1) for q in (-1, 1)], -.10)
nowy('antena', 3)
cyl(N_, 'chrome', SZA, (0, 0, -.5), (0, 0, 2.6), .028, .002, 12); [cyl(N_, 'chrome', (.4, .41, .43), (-.42 + .02 * k, 0, z), (.42 - .02 * k, 0, z), .010, .001, 8) for k, z in enumerate((1.5, 1.72, 1.94, 2.14))]; cyl(N_, 'chrome', SZA, (0, -.45, 1.35), (0, .45, 1.35), .012, .001, 8); [cube(N_, 'cloth', BIA, (.10 * s, 0, .95), (.09, .06, .46), .012) for s in (-1, 1)]
bm(N_, 'glow', CZR, lambda: O.primitive_uv_sphere_add(segments=14, ring_count=8, radius=.045, location=(0, 0, 2.64))); [cyl(N_, 'chrome', SZA, (0, 0, 1.25), (.5 * math.cos(a), .5 * math.sin(a), -.2), .005, .001, 6) for a in (.5, 2.6, 4.7)]
nowy('talerz', 3)
cyl(N_, 'chrome', SZA, (0, 0, -.5), (0, 0, .62), .026, .002, 12)
for r0, z0 in ((.42, 0), (.30, .018), (.16, .032)): bm(N_, 'cloth', BIA, lambda: O.primitive_cylinder_add(vertices=40, radius=r0, depth=.022, location=(0, -.12 + z0, .74), rotation=(math.pi / 2 - .25, 0, 0)))
cyl(N_, 'chrome', SZA, (0, -.12, .50), (0, -.52, .82), .010, .001, 8); cyl(N_, 'cloth', BIA, (0, -.50, .80), (0, -.58, .85), .032, .004, 14)
nowy('panel', 3)      # leży na połaci: x wzdłuż kalenicy, y w górę połaci
for i in (-1, 1):
    for j in (-1, 1):
        cube(N_, 'chrome', (.42, .43, .45), (i * .53, j * .85, .07), (1.02, 1.66, .034), .004); cube(N_, 'leather', (.008, .014, .040), (i * .53, j * .85, .0885), (.97, 1.61, .004), .001)
        [cube(N_, 'chrome', (.16, .18, .23), (i * .53 - .485 + k * .194, j * .85, .0912), (.004, 1.60, .001), .0002) for k in range(1, 5)]; [cube(N_, 'chrome', (.16, .18, .23), (i * .53, j * .85 - .805 + k * .201, .0912), (.97, .004, .001), .0002) for k in range(1, 8)]
[cube(N_, 'chrome', SZA, (0, y, .035), (2.2, .04, .04), .004) for y in (-1.3, -.4, .4, 1.3)]
for o in WSZ: o.data.transform(T_(K_[o['node']]))
for n, p in K_.items(): PIV[n] = p
i0 = _z.index("PIV = dict(body", _b); i1 = _z.index('\n', i0); _e = (_z[_b:i0] + _z[i1:]).replace('rider-mesh.json', 'neon-moduly-mesh.json').replace('rider.json', 'neon-moduly.json').replace("f'rider{i}.png'", "f'neon{i}.png'").replace('primitive_plane_add(size=8, location=(0, 0, -.005))', 'primitive_plane_add(size=160, location=(0, 0, -2.005))')
_s = (Path(__file__).parent / 'skuter.py').read_text(); exec(_s[_s.index('def kadry('):_s.index('\n', _s.index('def kadry('))])
kd = lambda n, d, z=0, w=0: ((K_[n][0] + w, -d, z + .5), (K_[n][0], 0, z), 50)
_e = kadry(_e, [kd('klima', 2, 0, .8), kd('kanal', 3.2, 0, .9), kd('skrzynka', 1.8, 0, .6), kd('czerpnia', 1.8, 0, .6), kd('antena', 6, 1.2, 1), kd('talerz', 3, .5, 1), ((K_['panel'][0] + 1.5, -4, 3), (K_['panel'][0], 0, 0), 50)]).replace('(.12, .14, .2, 1)', '(.22, .24, .30, 1)').replace('samples = 12', 'samples = 8')
exec(_e)
