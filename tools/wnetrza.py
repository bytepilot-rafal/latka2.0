"""Wnętrza widoczne za szybami: dwanaście pokoi wyrenderowanych w Cycles do atlasu 4x3, z osobną mapą głębi (rooms_d.webp), dzięki której shader szyby pokazuje prawdziwą paralaksę. Użycie: python wnetrza.py <roboczy> <web/assets>
0 market, 1 bar, 2 kwiaciarnia, 3 apteka, 4 piekarnia, 5-7 mieszkania, 8 dyskont, 9 sklep całodobowy, 10 warzywa i wiejski sklep, 11 lombard"""
import sys, math, random, bpy
from pathlib import Path
from mathutils import Vector
from PIL import Image
WORK, A = Path(sys.argv[1]), Path(sys.argv[2]); WORK.mkdir(parents=True, exist_ok=True); R = random.Random(4); U = R.uniform; N = 640; CD = 4.5
W, H, D = 3.6, 3.6, 3.0          # szerokość, wysokość, głębokość; przód y = 0, tylna ściana y = D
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
    c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); sc.collection.objects.link(o); o.location = (W / 2, -CD, H / 2); o.rotation_euler = (math.pi / 2, 0, 0); c.angle = 2 * math.atan(W / 2 / CD); sc.camera = o; c.clip_start = CD
    sc.render.engine = 'CYCLES'; sc.render.threads_mode = 'FIXED'; sc.render.threads = 3; cy = sc.cycles; cy.samples = 40; cy.use_denoising = True; cy.max_bounces = 6; sc.render.resolution_x = sc.render.resolution_y = N; sc.view_settings.view_transform = 'Standard'; sc.world = bpy.data.worlds.new('w'); sc.render.filepath = str(WORK / f'pokoj{k}.png'); bpy.ops.render.render(write_still=True)
    m = bpy.data.materials.new('g'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); a, b, d, e, f = [t.nodes.new('ShaderNode' + n) for n in ('NewGeometry', 'SeparateXYZ', 'Math', 'Emission', 'OutputMaterial')]; d.operation = 'DIVIDE'; d.inputs[1].default_value = D; t.links.new(a.outputs['Position'], b.inputs[0]); t.links.new(b.outputs['Y'], d.inputs[0]); t.links.new(d.outputs[0], e.inputs['Color']); t.links.new(e.outputs[0], f.inputs['Surface'])
    for l in [l for l in sc.objects if l.type == 'LIGHT']: bpy.data.objects.remove(l)
    sc.view_layers[0].material_override = m; cy.samples = 1; cy.use_denoising = False; cy.max_bounces = 0; sc.view_settings.view_transform = 'Raw'; sc.render.resolution_x = sc.render.resolution_y = 320; sc.render.filepath = str(WORK / f'glebia{k}.png'); bpy.ops.render.render(write_still=True)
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
def bok(L, s, y0, y1, z0, z1, n, c, gl=.38, kol=OPAK, butelki=.3):
    """regał przy bocznej ścianie, frontem do środka; s = -1 lewa, 1 prawa"""
    box = L['box']; X = lambda a, b: (a, b) if s < 0 else (W - b, W - a); dz = (z1 - z0) / n
    for y in (y0 - .03, y1): box(*X(0, gl), y, y + .03, z0 - .1, z1 + .05, c)
    box(*X(0, .02), y0, y1, z0, z1, tuple(v * .8 for v in c))
    for i in range(n + 1): box(*X(0, gl), y0, y1, z0 + i * dz - .025, z0 + i * dz, c); box(*X(gl, gl + .012), y0, y1, z0 + i * dz - .04, z0 + i * dz + .01, (.8, .78, .6), .5)
    for i in range(n):
        y = y0 + .02
        while y < y1 - .06:
            cc, c2, w, h = R.choice(kol), R.choice(kol), U(.055, .14), U(.5, .92) * (dz - .05); b = R.random() < butelki
            for _ in range(R.randint(2, 4)):
                if y + w > y1: break
                z = z0 + i * dz
                if b: q = w * .42; xx = sum(X(gl - .16, gl - .02)) / 2; L['rot'](xx, y + w / 2, [(z, q), (z + h * .6, q), (z + h * .78, q * .4), (z + h, q * .38)], cc, .15); L['rot'](xx, y + w / 2, [(z + h * .2, q * 1.02), (z + h * .48, q * 1.02)], c2, .6)
                else: box(*X(.05, gl - .03), y + .003, y + w - .003, z, z + h, cc, .45); box(*X(gl - .03, gl - .028), y + w * .15, y + w * .85, z + h * .45, z + h * .8, c2, .5)
                y += w
            y += U(0, .03)
def lampy(L, ys=(.8, 1.9), x=(.9, 2.7), moc=62, c=(1, .95, .86), dl=.55):
    for a in x:
        for y in ys: L['box'](a - dl, a + dl, y, y + .1, H - .09, H - .04, (1, .97, .9), .5, 9); L["swiatlo"](a, y, H - .13, 2 * dl, .2, moc * .36, c)
def plytki(L, c1, c2, n=8, kr=.3):
    for i in range(int(W / kr)):
        for j in range(int(D / kr)): L['box'](i * kr + .004, (i + 1) * kr - .004, j * kr + .004, (j + 1) * kr - .004, 0, .002, tuple(v * U(.92, 1.06) for v in (c1 if (i + j) % 2 else c2)), .16)
def cennik(L, x, y, z, w, h, c, wier=4, pas=(.8, .06, .05)):
    """tablica z cenami: tło, pasek i jasne wiersze"""
    L['box'](x, x + w, y, y + .02, z, z + h, c, .4, .5); L['box'](x, x + w, y - .003, y, z + h * .78, z + h, pas, .4, 1.2)
    for i in range(wier): zz = z + h * (.66 - i * .62 / wier); L['box'](x + w * .07, x + w * U(.45, .6), y - .003, y, zz, zz + h * .05, (.1, .1, .1)); L['box'](x + w * .72, x + w * .92, y - .003, y, zz - .005, zz + h * .07, (.75, .05, .04), .5, .6)
def lodowka(L, x0, x1, y0, kol, nap=(.05, .3, .75)):
    box = L['box']; box(x0, x1, D - .06, D, 0, 2.3, (.1, .1, .11), .3); box(x0, x0 + .04, y0, D, 0, 2.3, (.1, .1, .11), .3); box(x1 - .04, x1, y0, D, 0, 2.3, (.1, .1, .11), .3); box(x0, x1, y0, D, 2.05, 2.38, nap, .3, 1.6); box(x0 + .05, x1 - .05, D - .08, D - .06, .1, 2.0, (.8, .9, 1), .4, .7); box(x0, x1, y0, D, 0, .12, (.1, .1, .11), .3); L['swiatlo']((x0 + x1) / 2, y0 + .12, 2.02, x1 - x0 - .1, .05, 14, (.9, .97, 1))
    for z in (.14, .52, .9, 1.28, 1.66): box(x0 + .04, x1 - .04, y0 + .08, D - .07, z - .018, z, (.8, .82, .84), .2); towar(L, x0 + .06, x1 - .06, y0 + .1, z, .34, .85, kol); towar(L, x0 + .06, x1 - .06, y0 + .32, z, .34, .85, kol)
    for x in [x0 + .02 + i * (x1 - x0 - .04) / 2 for i in range(3)]: box(x - .012, x + .012, y0 - .01, y0 + .01, .12, 2.05, (.6, .6, .62), .2, 0, 1)
NAP = [(.05, .3, .08), (.5, .04, .03), (.35, .2, .06), (.7, .72, .75), (.7, .35, .03), (.05, .15, .4), (.75, .6, .05)]
def skrzynia(L, x, y, z, w, d, h, kol, r=.045, n=34, dr=(.42, .28, .16)):
    """skrzynka z warzywami albo owocami"""
    box = L['box']
    for a in range(3): zz = z + a * h / 3; box(x, x + w, y - .008, y, zz + .01, zz + h / 3 - .01, dr, .7); box(x, x + .008, y, y + d, zz + .01, zz + h / 3 - .01, dr, .7); box(x + w - .008, x + w, y, y + d, zz + .01, zz + h / 3 - .01, dr, .7)
    box(x, x + w, y, y + d, z, z + h * .8, tuple(v * .5 for v in dr)); [L['kula'](x + U(r, w - r), y + U(r, d - r), z + h * .85 + U(0, r * .9), r * U(.8, 1.1), tuple(v * U(.75, 1.15) for v in R.choice(kol)), .45) for _ in range(n)]
WARZ = [([(.60, .06, .03)], .042), ([(.75, .30, .02)], .05), ([(.22, .42, .05)], .046), ([(.70, .58, .06)], .044), ([(.32, .20, .10)], .04), ([(.45, .03, .10)], .035), ([(.12, .30, .06)], .075), ([(.72, .66, .52)], .05), ([(.20, .05, .16)], .05)]
def market(L):
    L['sciany']((.70, .70, .68), (.46, .45, .42)); plytki(L, (.50, .49, .46), (.44, .43, .41)); box = L['box']; bi = (.72, .73, .74); bok(L, -1, .7, D - .05, .15, 2.3, 6, bi); regal(L, .55, 1.75, .15, 2.3, 6, bi); lodowka(L, 1.85, 3.0, D - .75, NAP, (.6, .03, .03)); bok(L, 1, .3, 1.9, .15, 2.1, 5, bi, .34)
    box(1.15, 2.35, 1.15, 1.6, 0, .12, (.2, .2, .21)); [(box(1.18, 2.32, 1.2, 1.56, z - .02, z, bi), towar(L, 1.2, 2.3, 1.2, z, .26, .25), towar(L, 1.2, 2.3, 1.36, z, .26, .25)) for z in (.14, .48, .82)]; box(1.16, 2.34, 1.37, 1.39, .1, 1.18, bi); cennik(L, 1.4, 1.2, 1.28, .7, .4, (.85, .8, .15), 2); [L['rot'](x, 1.38, [(1.1, .006), (1.3, .006)], (.5, .5, .5)) for x in (1.45, 2.05)]
    [cennik(L, x, 1.75, 2.72, .85, .42, (.80, .80, .78), 2, (.7, .04, .04)) for x in (.35, 2.3)]; [box(x + a, x + a + .008, 1.76, 1.768, 3.14, H, (.6, .6, .6)) for x in (.35, 2.3) for a in (.1, .75)]; lampy(L)
def dyskont(L):
    zo, cz = (.80, .56, .03), (.62, .03, .03); L['sciany']((.76, .75, .70), (.50, .49, .47)); plytki(L, (.54, .53, .51), (.50, .49, .47), kr=.45); box = L['box']; bi = (.70, .70, .69)
    box(0, W, D - .02, D, 2.55, 3.05, cz, .4, .5); box(0, W, D - .025, D - .02, 2.55, 2.62, zo, .4, 1.0); bok(L, -1, .35, D - .05, .15, 2.35, 6, bi, .42); regal(L, .6, 1.7, .15, 2.35, 6, bi); regal(L, 1.75, 2.85, .15, 2.35, 6, bi); bok(L, 1, .35, D - .05, .15, 2.35, 6, bi, .42)
    for x in (.8, 1.95):      # palety z towarem w kartonach
        box(x, x + .95, 1.0, 1.65, 0, .12, (.42, .30, .18), .8)
        for i in range(3):
            for j in range(3): c = R.choice([(.48, .33, .19), (.55, .40, .24), (.62, .48, .30)]); box(x + .01 + i * .315, x + .305 + i * .315, 1.0, 1.62, .13 + j * .24, .35 + j * .24, c, .8); box(x + .03 + i * .315, x + .285 + i * .315, .996, 1.0, .17 + j * .24, .31 + j * .24, R.choice(OPAK), .5)
        towar(L, x + .02, x + .93, 1.05, .86, .26, .2); cennik(L, x + .22, 1.02, 1.30, .5, .36, zo, 1, cz); box(x + .465, x + .475, 1.05, 1.06, .85, 1.3, (.4, .4, .4))
    for x in (.25, 1.35, 2.45): cennik(L, x, 1.9, 2.6, .9, .5, zo, 2, cz); [box(x + a, x + a + .008, 1.905, 1.913, 3.1, H, (.6, .6, .6)) for a in (.1, .8)]
    lampy(L, moc=70, c=(1, .97, .92), dl=.7)
def calodobowy(L):
    zi, cz = (.05, .32, .10), (.05, .055, .055); L['sciany']((.10, .14, .12), (.32, .31, .30), (.12, .13, .13)); plytki(L, (.34, .33, .32), (.30, .30, .29), kr=.45); box = L['box']; dr = (.44, .29, .16)
    lodowka(L, .06, 1.22, D - .72, NAP, zi); lodowka(L, 1.26, 2.02, D - .72, NAP, zi); bok(L, -1, .3, 2.1, .15, 2.0, 5, cz, .34); box(2.1, 3.5, D - .3, D - .02, .95, 1.0, dr); box(2.1, 3.55, D - .04, D - .02, 1.3, 2.7, (.07, .08, .08)); [(box(2.15, 3.5, D - .26, D - .03, z - .025, z, dr), towar(L, 2.18, 3.48, D - .24, z, .30, .75, [(.35, .16, .03), (.05, .2, .06), (.6, .55, .5), (.45, .05, .03), (.7, .5, .1)])) for z in (1.35, 1.75, 2.15)]
    box(2.05, 3.6, 1.15, 1.7, 0, .98, dr, .4); [box(x, x + .012, 1.146, 1.15, .06, .92, (.22, .14, .08)) for x in [2.1 + .12 * i for i in range(13)]]; box(2.0, 3.6, 1.08, 1.75, .98, 1.02, (.08, .08, .085), .15); box(2.05, 3.6, 1.14, 1.15, .02, .06, (.2, .9, .35), .5, 5)
    box(2.2, 2.75, 1.2, 1.55, 1.02, 1.32, (.55, .56, .58), .2, 0, 1); [L['rot'](2.26 + i * .085, 1.3, [(1.32, .022), (1.35, .024), (1.36, .01)], (.42, .16, .07), .4) for i in range(6)]; box(2.2, 2.75, 1.19, 1.2, 1.3, 1.55, (.65, .75, .75), .05); box(2.95, 3.3, 1.25, 1.55, 1.02, 1.52, (.05, .05, .055), .2); box(3.0, 3.25, 1.245, 1.25, 1.36, 1.46, (.2, .8, .9), .5, 2.5); [L['rot'](3.05 + .07 * i, 1.2, [(1.02, .025), (1.12, .032)], (.8, .8, .78), .4) for i in range(3)]
    for i, x in enumerate((2.1, 2.6, 3.1)): cennik(L, x, 1.6, 2.35, .46, .62, (.04, .05, .05), 4, zi); L['kula'](x + .23, 1.45, 1.98, .05, (1, .8, .5), .5, 20); L['rot'](x + .23, 1.45, [(2.0, .10), (2.12, .03), (H, .006)], (.04, .04, .04)); L['swiatlo'](x + .23, 1.45, 1.94, .15, .15, 16, (1, .78, .5))
    box(.62, 1.5, 1.05, 1.5, 0, .1, cz); [(box(.64, 1.48, 1.08, 1.47, z - .02, z, cz), towar(L, .66, 1.46, 1.1, z, .24, .1), towar(L, .66, 1.46, 1.27, z, .24, .1)) for z in (.12, .44, .76)]; lampy(L, (1.0,), moc=52, c=(.95, 1, .95))
def warzywniak(L):
    L['sciany']((.50, .44, .33), (.34, .23, .14)); box = L['box']; dr = (.38, .24, .13); [box(0, W, D - .012, D, z, z + .008, (.30, .25, .18)) for z in [.18 * i for i in range(20)]]; [box(x, x + .006, 0, D, 0, .003, (.2, .13, .08)) for x in [.15 * i for i in range(24)]]
    for i, (y, z) in enumerate(((.75, .28), (1.15, .56), (1.55, .84), (1.95, 1.12))):
        box(.15, 2.55, y, y + .42, z - .05, z, dr); [box(x, x + .05, y + .02, y + .07, 0, z - .05, dr) for x in (.2, 1.3, 2.45)]
        for j in range(5): kl, r = WARZ[(i * 4 + j * 2 + j // 3) % 9]; skrzynia(L, .18 + j * .475, y + .03, z, .45, .36, .15, kl, r, int(9 / (r * r) * .012) + 12); box(.30 + j * .475, .44 + j * .475, y + .015, y + .02, z + .10, z + .2, (.78, .76, .62), .6)
    regal(L, .2, 2.5, 1.62, 2.75, 3, dr, y=D - .3, butelki=.8, kol=[(.55, .10, .04), (.60, .35, .04), (.25, .35, .06), (.50, .42, .10), (.35, .04, .08)])
    box(2.7, 3.6, 1.5, 2.05, 0, .95, dr, .6); box(2.66, 3.6, 1.45, 2.1, .95, 1.0, (.30, .18, .09), .3); box(2.9, 3.2, 1.6, 1.85, 1.0, 1.08, (.6, .6, .6), .2, 0, 1); box(2.92, 3.18, 1.86, 1.9, 1.08, 1.42, (.05, .05, .055), .3); box(2.96, 3.14, 1.855, 1.86, 1.28, 1.36, (.15, .9, .35), .5, 3)
    [L['kula'](3.42 + U(-.03, .03), 2.6 + U(-.1, .1), 2.7 - k * .035, .038, (.75, .62, .45) if k % 2 else (.62, .50, .34), .6) for k in range(34)]; [L['rot'](2.85 + .12 * i, 2.75, [(1.9 - .3 * (i % 2), .025), (2.4, .03), (2.45, .01)], (.38, .12, .06), .4) for i in range(4)]
    for x in (.8, 1.9, 3.0): L['rot'](x, 1.3, [(2.45, .19), (2.52, .17), (2.62, .04), (H, .007)], (.10, .22, .14), .35); L['kula'](x, 1.3, 2.47, .06, (1, .75, .45), .5, 20); L['swiatlo'](x, 1.3, 2.4, .25, .25, 38, (1, .78, .52))
def lombard(L):
    L['sciany']((.20, .17, .14), (.16, .12, .10), (.10, .10, .10)); box = L['box']; dr = (.20, .11, .06); zl = (.85, .60, .20)
    box(.1, 3.5, .7, 1.25, 0, .55, dr, .3); box(.1, 3.5, .7, 1.25, .55, .58, (.05, .06, .15), .8); box(.1, 3.5, .72, .74, 1.02, 1.04, (1, .9, .7), .5, 10); box(.08, 3.52, .68, 1.27, 1.05, 1.08, (.35, .22, .10), .15); L['swiatlo'](1.8, .85, 1.02, 3.2, .08, 14, (1, .92, .8))
    for i in range(16): x = .25 + i * .21; L['rot'](x, .92, [(.58, .05), (.60, .05), (.70, .02), (.74, .035)], (.03, .03, .05), .9); L['rot'](x, .92, [(.66, .036), (.68, .04), (.70, .036)], zl if i % 3 else (.8, .8, .82), .15, 0, 1); L['kula'](x, .88, .70, .012, R.choice([(.8, .05, .08), (.1, .3, .8), (.1, .7, .3), (.9, .9, .95)]), .05, 1)
    for z in (1.25, 1.75, 2.3): box(.1, 3.5, D - .4, D, z - .03, z, dr, .4); box(.1, 3.5, D - .02, D - .01, z - .06, z - .035, (1, .8, .5), .5, 5)
    for x, c in ((.2, (.3, .5, .8)), (.95, (.6, .3, .2)), (1.7, (.2, .5, .3))): box(x, x + .62, D - .3, D - .25, 1.27, 1.66, (.02, .02, .02), .2); box(x + .02, x + .60, D - .304, D - .3, 1.29, 1.64, c, .3, 1.2); box(x + .1, x + U(.3, .5), D - .306, D - .304, 1.38, 1.5, tuple(min(1, v * 1.8) for v in c), .3, 1.6)
    for i in range(5): x = 2.55 + i * .19; L['rot'](x, D - .2, [(1.25, .055), (1.29, .06), (1.35, .03), (1.42, .05)], R.choice([(.7, .7, .72), zl]), .15, 0, 1)
    for x, c in ((.45, (.45, .16, .05)), (1.0, (.05, .05, .055)), (1.55, (.50, .32, .12))): L['rot'](x, D - .12, [(0, .001)], c); [L['kula'](x, D - .12, z, q, c, .2) for z, q in ((1.92, .13), (2.08, .10))]; box(x - .02, x + .02, D - .16, D - .12, 2.1, 2.62, (.25, .14, .07), .4); [box(x + a, x + a + .003, D - .165, D - .162, 1.9, 2.6, (.8, .8, .75), .2, 0, 1) for a in (-.012, 0, .012)]
    towar(L, 2.0, 3.45, D - .34, 1.76, .42, .1, [(.05, .05, .06), (.12, .12, .13), (.4, .4, .42), (.3, .2, .12)]); towar(L, .15, 3.45, D - .34, 2.31, .4, .2, [(.10, .10, .11), (.4, .28, .12), (.5, .5, .52), (.25, .05, .05)]); cennik(L, 1.2, D - .1, 2.85, 1.2, .5, (.75, .55, .05), 2, (.05, .05, .05))
    bok(L, 1, 1.5, D - .5, .2, 2.4, 5, dr, .3, [(.05, .05, .06), (.3, .3, .32), (.4, .28, .12), (.5, .5, .52)], .1); bok(L, -1, 1.5, D - .5, .2, 2.4, 5, dr, .3, [(.05, .05, .06), (.3, .3, .32), (.4, .28, .12), (.5, .5, .52)], .1); lampy(L, (1.1,), moc=46, c=(1, .86, .66), dl=.35)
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
P = [market, bar, kwiaciarnia, apteka, cukiernia, mieszkanie((.52, .42, .3), (.12, .2, .24), (.42, .14, .08), (1, .74, .46)), mieszkanie((.36, .42, .38), (.36, .3, .24), (.5, .42, .25), (1, .8, .55)), mieszkanie((.6, .5, .4), (.32, .07, .06), (.18, .22, .28), (1, .7, .42)), dyskont, calodobowy, warzywniak, lombard]
JASN = [.74, 1.2, .82, .70, 1, 1, 1, 1, .74, 1, 1, 1.1]      # wyrównanie jasności między sklepami
NP = len(P); co = [int(v) for v in sys.argv[3:] if int(v) >= 0] or ([] if sys.argv[3:] else range(NP))      # -1: tylko złóż atlas
for k in co: R.seed(40 + k); pokoj(k, P[k])
if all((WORK / f'glebia{k}.png').exists() for k in range(NP)):
    im = Image.new('RGB', (2560, 1920)); [im.paste(Image.open(WORK / f'pokoj{k}.png').convert('RGB').point(lambda v, g=JASN[k]: min(255, int(v * g))), (k % 4 * 640, k // 4 * 640)) for k in range(NP)]; im.save(A / 'rooms.webp', quality=80, method=6)
    gl = Image.new('L', (1280, 960)); [gl.paste(Image.open(WORK / f'glebia{k}.png').convert('RGB').getchannel('R'), (k % 4 * 320, k // 4 * 320)) for k in range(NP)]; gl.save(A / 'rooms_d.webp', lossless=True, method=6); print('rooms', *((A / n).stat().st_size // 1024 for n in ('rooms.webp', 'rooms_d.webp')), 'KB')
