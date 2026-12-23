"""Wnętrza widoczne za szybami: osiem małych pokoi wyrenderowanych w Cycles do atlasu 4x2. Użycie: python wnetrza.py <roboczy> <web/assets>
0 spożywczy, 1 bar, 2 kwiaciarnia, 3 apteka, 4 cukiernia, 5-7 mieszkania"""
import sys, math, random, bpy
from pathlib import Path
from mathutils import Vector
from PIL import Image
WORK, A = Path(sys.argv[1]), Path(sys.argv[2]); WORK.mkdir(parents=True, exist_ok=True); R = random.Random(4); U = R.uniform; N = 640
W, H, D = 3.6, 3.6, 2.4          # szerokość, wysokość, głębokość; przód y = 0, tylna ściana y = D
def pokoj(k, buduj):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; mm = {}
    def mat(c, r=.5, e=0, me=0):
        key = (tuple(round(v, 3) for v in c), r, e, me)
        if key not in mm:
            m = bpy.data.materials.new('m'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r; b.inputs['Metallic'].default_value = me
            if e: b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = e
            mm[key] = m
        return mm[key]
    geo = {}
    def siatka(v, f, m): g = geo.setdefault(m, ([], [])); o = len(g[0]); g[0].extend(v); g[1].extend(tuple(o + i for i in t) for t in f)
    def box(x0, x1, y0, y1, z0, z1, c, r=.5, e=0, me=0): siatka([(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], mat(c, r, e, me))
    def rot(x, y, pr, c, r=.4, e=0, me=0, n=16):
        """bryła obrotowa z profilu [(z, promień)]"""
        siatka([(x + q * math.cos(2 * math.pi * i / n), y + q * math.sin(2 * math.pi * i / n), z) for z, q in pr for i in range(n)] + [(x, y, pr[0][0]), (x, y, pr[-1][0])], [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(pr) - 1) for i in range(n)] + [(len(pr) * n, (i + 1) % n, i) for i in range(n)] + [(len(pr) * n + 1, (len(pr) - 1) * n + i, (len(pr) - 1) * n + (i + 1) % n) for i in range(n)], mat(c, r, e, me))
    def kula(x, y, z, q, c, r=.6, e=0): rot(x, y, [(z - q * math.cos(t), max(q * math.sin(t), .001)) for t in [math.pi * i / 8 for i in range(9)]], c, r, e, n=12)
    def swiatlo(x, y, z, w, d, p, c=(1, .9, .78)): l = bpy.data.lights.new('l', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y, l.energy, l.color = w, d, p, c; o = bpy.data.objects.new('l', l); o.location = (x, y, z); sc.collection.objects.link(o)
    def sciany(c, podloga, sufit=(.8, .78, .74)): box(0, W, D, D + .1, 0, H, c, .8); box(-.1, 0, 0, D, 0, H, c, .8); box(W, W + .1, 0, D, 0, H, c, .8); box(0, W, 0, D, -.1, 0, podloga, .35); box(0, W, 0, D, H, H + .1, sufit, .9); box(0, W, D - .02, D, 0, .1, tuple(v * .6 for v in c))
    buduj(dict(locals()))
    for m, (v, f) in geo.items(): me = bpy.data.meshes.new('g'); me.from_pydata(v, [], f); me.materials.append(m); o = bpy.data.objects.new('g', me); sc.collection.objects.link(o)
    c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); sc.collection.objects.link(o); o.location = (W / 2, -8, 1.75); o.rotation_euler = (math.pi / 2, 0, 0); c.angle = 2 * math.atan(W / 2 / 8.9); c.shift_y = .014; sc.camera = o; c.clip_start = 8.0
    sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.samples = 24; cy.use_denoising = True; cy.max_bounces = 5; sc.render.resolution_x = sc.render.resolution_y = N; sc.view_settings.view_transform = 'Standard'; sc.world = bpy.data.worlds.new('w'); sc.render.filepath = str(WORK / f'pokoj{k}.png'); bpy.ops.render.render(write_still=True)
OPAK = [(.55, .03, .03), (.8, .62, .1), (.04, .16, .42), (.75, .74, .7), (.05, .28, .08), (.7, .28, .04), (.35, .2, .12), (.55, .5, .42), (.12, .12, .14), (.62, .12, .2), (.25, .5, .6), (.85, .83, .78)]
def towar(L, x0, x1, y, z, hmax, butelki=.3, kol=OPAK):
    """rząd produktów: po kilka jednakowych sztuk obok siebie, jak na prawdziwej półce"""
    x = x0
    while x < x1 - .05:
        c, w, h = R.choice(kol), U(.055, .14), U(.45, .92) * hmax; b = R.random() < butelki; c2 = R.choice(kol)
        for _ in range(R.randint(2, 5)):
            if x + w > x1: return
            if b: q = w * .42; L['rot'](x + w / 2, y + .08, [(z, q), (z + h * .6, q), (z + h * .78, q * .4), (z + h, q * .38)], c, .15); L['rot'](x + w / 2, y + .08, [(z + h * .2, q * 1.02), (z + h * .48, q * 1.02)], c2, .6)
            else: L['box'](x + .003, x + w - .003, y, y + .2, z, z + h, c, .45); L['box'](x + w * .15, x + w * .85, y - .002, y, z + h * .45, z + h * .8, c2, .5)
            x += w
        x += U(0, .03)
def regal(L, x0, x1, z0, z1, n, c, y=D - .42, **k):
    box = L['box']; dz = (z1 - z0) / n; box(x0 - .03, x0, y, D, z0 - .1, z1 + .05, c); box(x1, x1 + .03, y, D, z0 - .1, z1 + .05, c); box(x0, x1, D - .03, D, z0, z1, tuple(v * .8 for v in c))
    for i in range(n + 1): box(x0, x1, y, D, z0 + i * dz - .025, z0 + i * dz, c); box(x0, x1, y - .012, y, z0 + i * dz - .04, z0 + i * dz + .01, (.8, .78, .6), .5)
    for i in range(n): towar(L, x0 + .02, x1 - .02, y + .06, z0 + i * dz, dz - .05, **k)
def spozywczy(L):
    L['sciany']((.7, .68, .62), (.42, .4, .37)); regal(L, .05, 1.25, .15, 2.35, 6, (.7, .7, .7)); regal(L, 1.3, 2.4, .15, 2.35, 6, (.7, .7, .7)); box = L['box']
    box(2.5, 3.55, D - .7, D, 0, 2.45, (.12, .12, .13), .3); box(2.56, 3.49, D - .72, D - .7, .15, 2.2, (.75, .85, .95), .4, .9)      # chłodziarka
    for z in (.2, .6, 1.0, 1.4, 1.8): box(2.56, 3.49, D - 1.02, D - .72, z - .02, z, (.8, .8, .8)); towar(L, 2.58, 3.47, D - .98, z, .33, .85, [(.05, .3, .08), (.5, .04, .03), (.35, .2, .06), (.7, .72, .75), (.7, .35, .03), (.05, .15, .4)])
    box(.5, 1.5, .5, .9, 0, .85, (.35, .24, .15)); [L['kula'](U(.56, 1.44), U(.55, .85), .9 + U(0, .06), U(.035, .05), R.choice([(.6, .08, .04), (.75, .35, .03), (.3, .5, .06), (.8, .65, .08)])) for _ in range(90)]
    for x in (.9, 2.7): box(x - .6, x + .6, 1, 1.12, H - .1, H - .05, (1, .97, .9), .5, 9); L['swiatlo'](x, 1.0, H - .15, 1.2, .2, 75, (1, .95, .86))
def bar(L):
    L['sciany']((.10, .13, .12), (.16, .10, .06), (.08, .08, .08)); box = L['box']; dr = (.24, .115, .05)
    box(.1, 3.5, D - .05, D, 1.0, 2.6, (.3, .14, .08), .7); [box(.1, 3.5, D - .3, D - .05, z, z + .035, dr, .3) for z in (1.35, 1.8, 2.25)]
    for z in (1.385, 1.835, 2.285): towar(L, .15, 3.45, D - .27, z, .36, 1, [(.05, .2, .06), (.35, .16, .03), (.55, .3, .05), (.7, .7, .65), (.04, .08, .03), (.45, .05, .03), (.5, .45, .3)]); box(.1, 3.5, D - .06, D - .05, z - .03, z + .005, (1, .55, .2), .5, 4)
    box(.0, 3.6, 1.15, 1.6, 0, 1.05, dr, .4); box(-.05, 3.65, 1.05, 1.65, 1.05, 1.11, (.32, .17, .08), .15); [box(x, x + .03, 1.13, 1.15, .1, 1.0, (.12, .06, .03)) for x in [.3 * i for i in range(12)]]
    for x in (.5, 1.2, 1.9, 2.6, 3.2): L['rot'](x, .8, [(.72, .17), (.78, .18), (.8, .16)], (.45, .05, .04), .4); L['rot'](x, .8, [(0, .16), (.02, .16), (.03, .025), (.72, .025)], (.5, .5, .5), .2, 0, 1)
    for x in (.7, 1.8, 2.9): L['rot'](x, 1.3, [(2.35, .16), (2.55, .05), (3.6, .008)], (.03, .03, .03), .3); L['kula'](x, 1.3, 2.34, .07, (1, .6, .28), .5, 22); L['swiatlo'](x, 1.3, 2.25, .15, .15, 26, (1, .62, .32))
    for x in (2.2, 2.35): L['rot'](x, 1.35, [(1.11, .05), (1.4, .05), (1.42, .09)], (.75, .6, .25), .15, 0, 1)
    box(.25, .95, D - .08, D - .06, 2.72, 3.25, (.02, .02, .02)); [box(.32, U(.6, .88), D - .085, D - .08, 3.12 - i * .085, 3.135 - i * .085, (.8, .8, .75)) for i in range(5)]
def kwiaciarnia(L):
    L['sciany']((.52, .60, .50), (.45, .42, .38)); box = L['box']
    for i, (y, z) in enumerate(((1.0, .35), (1.45, .8), (1.9, 1.3), (2.2, 1.85))):
        box(.15, 3.45, y, y + .4, z - .04, z, (.5, .36, .22)); 
        for x in [.35 + .36 * j for j in range(9)]:
            if R.random() < .1: continue
            c = R.choice([(.75, .03, .06), (.85, .25, .45), (.85, .7, .1), (.85, .82, .78), (.45, .12, .5), (.9, .35, .05)]); h = U(.16, .24); L['rot'](x, y + .2, [(z, .08), (z + h, .11)], R.choice([(.3, .31, .32), (.6, .58, .52), (.4, .2, .12)]), .4)
            for _ in range(22): t, q = U(0, 6.28), U(0, .17); L['kula'](x + q * math.cos(t), y + .2 + q * math.sin(t), z + h + .24 - q * .7 + U(-.03, .03), U(.025, .042), tuple(v * U(.7, 1.1) for v in c), .7)
            for _ in range(16): t, q = U(0, 6.28), U(.05, .2); L['kula'](x + q * math.cos(t), y + .2 + q * math.sin(t), z + h + U(.02, .14), U(.02, .045), (.06, .2 * U(.6, 1.3), .05), .7)
    for x in (.5, 1.5, 2.4, 3.1):
        for _ in range(60): t, q = U(0, 6.28), U(0, .2); L['kula'](x + q * math.cos(t), 1.6 + q * math.sin(t), 3.05 - q * 1.5 + U(-.25, .1), U(.02, .045), (.07, .24 * U(.6, 1.2), .06), .7)
    for x in (.9, 2.7): L['swiatlo'](x, .9, H - .1, .6, .3, 90, (1, .88, .72)); box(x - .3, x + .3, .8, .95, H - .06, H - .03, (1, .9, .75), .5, 8)
def apteka(L):
    L['sciany']((.75, .77, .76), (.55, .56, .56)); box = L['box']; bi = (.78, .8, .8)
    for x in (.08, .95, 1.82, 2.69): regal(L, x, x + .8, 1.05, 2.6, 5, bi, butelki=.35, kol=[(.75, .76, .78), (.1, .35, .6), (.1, .5, .3), (.8, .5, .1), (.7, .72, .75), (.6, .08, .1), (.55, .75, .8)]); [box(x + .01, x + .79, D - .46, D - .42, .1 + i * .3, .38 + i * .3, bi, .3) for i in range(3)]; [box(x + .32, x + .48, D - .475, D - .46, .27 + i * .3, .285 + i * .3, (.4, .4, .4), .3, 0, 1) for i in range(3)]
    box(.6, 3.0, .7, 1.2, 0, .95, bi, .3); box(.55, 3.05, .65, 1.25, .95, 1.0, (.25, .5, .38), .2); box(1.4, 1.75, .85, .9, 1.02, 1.3, (.03, .03, .04), .2); box(1.5, 2.1, D - .5, D - .46, 2.95, 3.12, (.05, .9, .3), .5, 3); box(1.71, 1.89, D - .5, D - .46, 2.75, 3.33, (.05, .9, .3), .5, 3)
    for x in (.9, 2.7): box(x - .55, x + .55, .9, 1.25, H - .06, H - .03, (.93, .97, 1), .5, 8); L['swiatlo'](x, 1.0, H - .1, 1.1, .35, 85, (.93, .97, 1))
def cukiernia(L):
    L['sciany']((.62, .42, .34), (.30, .2, .13)); box = L['box']; dr = (.4, .24, .12); [box(.15, 3.45, D - .35, D, z, z + .04, dr, .4) for z in (1.35, 1.8, 2.25)]
    for z in (1.39, 1.84):
        x = .25
        while x < 3.3: w = U(.16, .3); L['rot'](x + w / 2, D - .18, [(z, w * .4), (z + .05, w * .5), (z + .12, w * .38), (z + .15, w * .1)], (.5 * U(.7, 1.1), .25, .08), .7); x += w + .03
    towar(L, .2, 3.4, D - .3, 2.29, .3, .7, [(.7, .45, .15), (.55, .12, .08), (.8, .75, .65), (.3, .15, .08)])
    box(.2, 3.4, .8, 1.35, 0, .55, (.72, .66, .58), .3); box(.2, 3.4, .8, 1.35, 1.22, 1.26, (.7, .7, .7), .15); box(.2, 3.4, 1.3, 1.33, .55, 1.22, (.8, .7, .6), .4); box(.2, 3.4, .84, .87, 1.18, 1.21, (1, .85, .6), .5, 9); L['swiatlo'](1.8, .95, 1.17, 3, .1, 12, (1, .85, .62))
    for z in (.57, .9):
        if z > .8: box(.22, 3.38, .85, 1.3, z - .02, z, (.7, .75, .75), .1)
        x = .35
        while x < 3.25: q = U(.09, .15); c = R.choice([(.75, .72, .66), (.22, .09, .04), (.7, .15, .2), (.8, .6, .2), (.6, .4, .25)]); L['rot'](x + q, 1.05, [(z, q), (z + .1, q), (z + .11, q * .9)], c, .5); [L['kula'](x + q + q * .75 * math.cos(t), 1.05 + q * .75 * math.sin(t), z + .125, .02, R.choice([(.7, .03, .05), (.85, .8, .75)])) for t in [i * .785 for i in range(8)]]; x += 2 * q + .05
    for x in (.8, 1.8, 2.8): L['rot'](x, 1.1, [(2.5, .2), (2.62, .17), (2.72, .04), (3.6, .008)], (.8, .74, .62), .4); L['kula'](x, 1.1, 2.52, .07, (1, .75, .45), .5, 18); L['swiatlo'](x, 1.1, 2.42, .25, .25, 30, (1, .76, .5))
def mieszkanie(sc_, sofa, dywan, cieplo):
    def f(L):
        L['sciany'](sc_, (.28, .17, .09)); box = L['box']; k = L['kula']; x0 = U(.9, 1.3)
        box(x0, x0 + 1.9, 1.5, 2.3, .12, .45, sofa, .9); box(x0, x0 + 1.9, 2.05, 2.35, .45, .95, sofa, .9); [box(a, a + .22, 1.45, 2.3, .12, .65, sofa, .9) for a in (x0 - .1, x0 + 1.78)]; [box(x0 + .3 + i * .75, x0 + .7 + i * .75, 1.9, 2.05, .47, .8, dywan, .9) for i in (0, 1)]
        box(.5, 3.2, .5, 1.4, 0, .015, dywan, .95); box(1.3, 2.4, .7, 1.2, .36, .4, (.3, .17, .08), .3); [box(a, a + .05, b, b + .05, 0, .36, (.2, .11, .05)) for a in (1.33, 2.32) for b in (.73, 1.12)]
        for a, b, w, h in ((x0 + .3, 1.55, .5, .7), (x0 + 1.0, 1.7, .65, .45)): box(a - .03, a + w + .03, D - .04, D, b - .03, b + h + .03, (.12, .08, .05), .4); box(a, a + w, D - .05, D - .04, b, b + h, (.6, .58, .5)); [box(a + U(.03, w * .6), a + w * U(.65, .95), D - .055, D - .05, b + U(.03, h * .6), b + h * U(.65, .95), R.choice(OPAK), .7) for _ in range(3)]
        regal(L, .08, .72, .5, 2.3, 5, (.34, .2, .1), butelki=.05, kol=[(.35, .06, .05), (.07, .12, .25), (.5, .42, .3), (.08, .2, .12), (.2, .13, .08), (.6, .56, .48)])
        xl = 3.25; L['rot'](xl, 1.9, [(0, .15), (.03, .15), (.04, .015), (1.55, .015)], (.05, .05, .05), .3); L['rot'](xl, 1.9, [(1.5, .22), (1.85, .15)], cieplo, .8, 4.5); L['swiatlo'](xl - .1, 1.6, 1.9, .3, .3, 32, cieplo); L['swiatlo'](1.8, 1.1, H - .3, .5, .5, 55, cieplo); L['rot'](1.8, 1.1, [(2.9, .24), (3.05, .22), (3.15, .05), (3.6, .01)], (.9, .8, .62), .7, 1.6)
        L['rot'](.95, 1.2, [(0, .12), (.28, .15)], (.6, .55, .5), .5); [k(.95 + U(-.22, .22), 1.2 + U(-.2, .2), U(.4, 1.25), U(.03, .07), (.05, .16 * U(.6, 1.3), .04), .6) for _ in range(90)]
    return f
P = [spozywczy, bar, kwiaciarnia, apteka, cukiernia, mieszkanie((.52, .42, .3), (.12, .2, .24), (.42, .14, .08), (1, .74, .46)), mieszkanie((.36, .42, .38), (.36, .3, .24), (.5, .42, .25), (1, .8, .55)), mieszkanie((.6, .5, .4), (.32, .07, .06), (.18, .22, .28), (1, .7, .42))]
JASN = [.74, 1.2, .82, .70, 1, 1, 1, 1]      # wyrównanie jasności między sklepami
co = [int(v) for v in sys.argv[3:] if int(v) >= 0] or ([] if sys.argv[3:] else range(8))      # -1: tylko złóż atlas
for k in co: pokoj(k, P[k])
if all((WORK / f'pokoj{k}.png').exists() for k in range(8)):
    im = Image.new('RGB', (2048, 1024)); [im.paste(Image.open(WORK / f'pokoj{k}.png').convert('RGB').resize((512, 512), Image.LANCZOS).point(lambda v, g=JASN[k]: min(255, int(v * g))), (k % 4 * 512, k // 4 * 512)) for k in range(8)]; im.save(A / 'rooms.webp', quality=84, method=6); print('rooms', (A / 'rooms.webp').stat().st_size // 1024, 'KB')
