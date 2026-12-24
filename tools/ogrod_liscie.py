"""Rośliny renderowane z modelowanych liści (Cycles, z góry, przezroczyste tło).
1. assets/ogrod.webp, 4 x 4 pola po 512 px: rośliny z ogrodu przy Pogodnej 5 w prawdziwych barwach; pola kierunkowe rosną w prawo (+u).
2. assets/pogodna-liscie.webp, dolny rząd: klon, bluszcz, śliwa i krzew zamiast rysowanych gwiazdek z patyków.
Użycie: python ogrod_liscie.py <web/assets> [--pola 0,3,5] [--px 512]"""
import sys, math, random, tempfile, numpy as np, bpy
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
from mathutils import Vector, Matrix
A = Path(sys.argv[1]); arg = lambda n, d: sys.argv[sys.argv.index(n) + 1] if n in sys.argv else d
R = random.Random(5); T = Path(tempfile.mkdtemp()); K = 512
# ---------- blaszki liści: obrazek RGBA, ogonek po lewej, czubek po prawej ----------
Z = 3; N = 384
def szum(n, k, z):
    r = np.random.default_rng(z); a = np.asarray(Image.fromarray((r.random((k, k)) * 255).astype('u1')).resize((n, n), Image.BICUBIC)) / 255.; return a
def blaszka(nazwa, obrys, kol, nerwy, brzeg=None, jasny=1.32, zab=0, z=1):
    """obrys: punkty (u 0..1, v -.5...5); nerwy: odcinki [(p0, p1, grubość)]"""
    n = N * Z; im = Image.new('L', (n, n), 0); P = [(4 * Z + u * (n - 8 * Z), n / 2 + v * (n - 8 * Z)) for u, v in obrys]
    if zab:      # ząbkowany brzeg
        q = []; L = 0
        for a, b in zip(P, P[1:] + P[:1]):
            d = math.dist(a, b); m = max(1, round(d / (zab * Z)))
            for i in range(m): t = i / m; x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t; nx, ny = (b[1] - a[1]) / (d + 1e-6), -(b[0] - a[0]) / (d + 1e-6); q += [(x, y), (x + (b[0] - a[0]) / m * .7 + nx * zab * Z * .42, y + (b[1] - a[1]) / m * .7 + ny * zab * Z * .42)]
        P = q
    ImageDraw.Draw(im).polygon(P, fill=255); al = im.resize((N, N), Image.LANCZOS); w = Image.new('L', (n, n), 0); d = ImageDraw.Draw(w)
    for a, b, g in nerwy: d.line([(4 * Z + a[0] * (n - 8 * Z), n / 2 + a[1] * (n - 8 * Z)), (4 * Z + b[0] * (n - 8 * Z), n / 2 + b[1] * (n - 8 * Z))], fill=255, width=max(1, int(g * Z)))
    w = w.resize((N, N), Image.LANCZOS); ne = np.asarray(w.filter(ImageFilter.GaussianBlur(.7))) / 255.; ci = np.asarray(w.filter(ImageFilter.GaussianBlur(5))) / 255.
    a = np.asarray(al) / 255.; k = np.array(kol, float); c = k * (1 + .30 * (szum(N, 9, z) - .5) + .22 * (szum(N, 60, z + 1) - .5))[..., None] * (1 - .30 * np.clip(ci * 2 - ne, 0, 1))[..., None]; c = c * (1 - ne[..., None] * .75) + np.minimum(k * jasny + .035, 1) * ne[..., None] * .75
    if brzeg is not None: e = np.asarray(al.filter(ImageFilter.GaussianBlur(11))) / 255.; e = np.clip((.965 + .07 * (szum(N, 14, z + 5) - .5) - e) * 9, 0, 1)[..., None]; c = c * (1 - e) + np.array(brzeg) * e
    Image.fromarray(np.concatenate([np.clip(c, 0, 1) ** (1 / 2.2) * 255, a[..., None] * 255], -1).astype('u1'), 'RGBA').save(T / f'{nazwa}.png')
def owal(w, szp=.55, n=22, tyl=.8): g = [(i / n, w * (math.sin(math.pi * (i / n) ** szp) ** tyl)) for i in range(n + 1)]; return g + [(u, -v) for u, v in g[-2:0:-1]]
def boczne(w, k, kat=.42, gl=1.6, szp=.55): N_ = [((0, 0), (.985, 0), 3.4)]; [N_.append(((u, 0), (min(.97, u + kat * v), s * v), gl)) for i in range(k) for s in (-1, 1) for u in [(i + .6) / (k + .4) * .9 + (.02 if s > 0 else 0)] for v in [w * .92 * math.sin(math.pi * min(1, (u + .12)) ** szp) ** .8]]; return N_
def klapy(lista, wc=.30, n=7):      # liść dłoniasty: (kąt, długość) klap wokół nasady w (.22, 0)
    p = []; L = sorted(lista)
    for i, (a, l) in enumerate(L):
        a0 = (a + L[i - 1][0]) / 2 if i else a - .35; w = .5 * (l + (L[i - 1][1] if i else l)) * wc * 1.5; p.append((.22 + w * math.cos(a0), w * math.sin(a0))); p.append((.22 + l * .66 * math.cos(a - .17), l * .66 * math.sin(a - .17))); p.append((.22 + l * math.cos(a), l * math.sin(a))); p.append((.22 + l * .66 * math.cos(a + .17), l * .66 * math.sin(a + .17)))
    a = L[-1][0]; p.append((.22 + .2 * math.cos(a + .35), .2 * math.sin(a + .35))); p.append((.20, 0)); return p, [((.0, 0), (.22, 0), 3)] + [((.22, 0), (.22 + l * .95 * math.cos(a), l * .95 * math.sin(a)), 2.8) for a, l in L] + [((.22 + l * t * math.cos(a), l * t * math.sin(a)), (.22 + l * (t + .16) * math.cos(a + s * .30), l * (t + .16) * math.sin(a + s * .30)), 1.2) for a, l in L for t in (.3, .45, .6) for s in (-1, 1)]
CZ = lambda *a: tuple(v for v in a)
blaszka('orzech', owal(.21, .62), (.105, .205, .030), boczne(.21, 11)); blaszka('grusza', owal(.33, .5), (.075, .175, .028), boczne(.33, 8), zab=5); blaszka('wisnia', owal(.24, .7), (.055, .140, .026), boczne(.24, 9), zab=6)
blaszka('bez', [(u, v * (1 + .25 * (u < .25))) for u, v in owal(.36, .42)], (.085, .19, .040), boczne(.36, 7, szp=.42)); blaszka('bukszpan', owal(.30, .8), (.060, .150, .022), [((0, 0), (.95, 0), 5)], jasny=1.6); blaszka('hosta', owal(.33, .48), (.10, .215, .055), [((0, 0), (.97, 0), 3)] + [((.02, s * .02), (.5, s * .31 * f), 1.8) for f in (.25, .5, .75, .95) for s in (-1, 1)] + [((.5, s * .31 * f), (.96, s * .03), 1.8) for f in (.25, .5, .75, .95) for s in (-1, 1)], (.62, .60, .30))
p, w = klapy([(-2.2, .24), (-1.15, .42), (0, .74), (1.15, .42), (2.2, .24)]); blaszka('bluszcz', p, (.040, .110, .020), w, jasny=2.0); p, w = klapy([(-1.9, .30), (-.95, .52), (0, .74), (.95, .52), (1.9, .30)], .42); blaszka('winorosl', p, (.13, .245, .035), w, zab=9); p, w = klapy([(-1.5, .36), (-.75, .58), (0, .74), (.75, .58), (1.5, .36)], .22); blaszka('klon', p, (.105, .195, .035), w, zab=8)
p, w = klapy([(-1.6, .40), (-.95, .55), (-.32, .66), (.32, .66), (.95, .55), (1.6, .40)], .13); blaszka('klonj', p, (.15, .035, .028), w)
blaszka('sliwa', owal(.25, .7), (.085, .022, .026), boczne(.25, 7), zab=5); blaszka('krzew', owal(.25, .65), (.10, .205, .035), boczne(.25, 7)); blaszka('trusk', owal(.40, .85), (.080, .200, .030), boczne(.40, 6), zab=14); blaszka('wst', owal(.075, .35, tyl=.5), (.10, .205, .045), [((0, 0), (.98, 0), 4), ((.05, .03), (.9, .02), 2), ((.05, -.03), (.9, -.02), 2)]); blaszka('zdz', owal(.022, .3, tyl=.4), (.115, .205, .035), [((0, 0), (.98, 0), 3)], jasny=1.25); blaszka('zdz2', owal(.022, .3, tyl=.4), (.30, .265, .090), [((0, 0), (.98, 0), 3)], jasny=1.2)
for n, c in (('pbez', (.42, .27, .55)), ('pczer', (.62, .015, .022)), ('pzol', (.80, .50, .012)), ('pbia', (.80, .80, .74)), ('pfio', (.18, .030, .24)), ('proz', (.70, .16, .34)), ('pkre', (.80, .70, .34)), ('srebro', (.42, .47, .44))): blaszka(n, owal(.36, 1.1), c, [((0, 0), (.9, 0), 2)], jasny=.9)
blaszka('mlecz', [(.5 + .47 * math.cos(a / 40 * 6.283) * (1 if a % 2 else .82), .47 * math.sin(a / 40 * 6.283) * (1 if a % 2 else .82)) for a in range(40)], (.85, .50, .005), [((.5, 0), (.5 + .44 * math.cos(a), .44 * math.sin(a)), 1.5) for a in np.arange(0, 6.2, .4)], jasny=.8)
# ---------- budowa rośliny ----------
WASKIE = dict(zdz=.052, zdz2=.052, wst=.165, orzech=.44, wisnia=.52, sliwa=.54, krzew=.54)      # wąski liść: siatka tylko tam, gdzie blaszka
class Rosl:
    def __init__(s): s.v, s.f, s.u, s.m, s.c, s.nz = [], [], [], [], [], {}
    def mat(s, n): return s.nz.setdefault(n, len(s.nz))
    def lisc(s, n, p, a, g, L, sz=1., zw=.35, rynna=.18, sk=0., jas=1., nu=6, nv=4):
        """liść od nasady p w kierunku a (góra liścia g); zw: zwis na końcu, rynna: złożenie wzdłuż nerwu, sk: skręt"""
        a = Vector(a).normalized(); b = Vector(g).cross(a); b = b.normalized() if b.length > 1e-4 else a.orthogonal().normalized(); g = a.cross(b); b0 = len(s.v); p = Vector(p)
        for i in range(nu + 1):
            u = i / nu; x = L * u * (1 - .18 * zw * u); h = -zw * L * u * u * .6; t = sk * u; bb = b * math.cos(t) + g * math.sin(t); gg = g * math.cos(t) - b * math.sin(t)
            for j in range(nv + 1): v = (j / nv - .5) * WASKIE.get(n, 1); q = p + a * x + g * h + bb * (v * L * sz) + gg * (abs(v) * rynna * L * sz + .015 * L * math.sin(u * 17 + j * 2)); s.v.append(tuple(q)); 
        for i in range(nu):
            for j in range(nv): k = b0 + i * (nv + 1) + j; s.f.append((k, k + nv + 1, k + nv + 2, k + 1)); ws = WASKIE.get(n, 1); v0, v1 = .5 + (j / nv - .5) * ws, .5 + ((j + 1) / nv - .5) * ws; s.u += [(i / nu, v0), ((i + 1) / nu, v0), ((i + 1) / nu, v1), (i / nu, v1)]; s.m.append(s.mat(n)); s.c.append(jas)
    def pret(s, pts, r0, r1, kol='kora', m=5):
        P = [Vector(p) for p in pts]; b0 = len(s.v)
        for i, p in enumerate(P):
            d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); x = d.orthogonal().normalized(); y = d.cross(x); r = r0 + (r1 - r0) * i / (len(P) - 1)
            for k in range(m): t = k * 2 * math.pi / m; s.v.append(tuple(p + (x * math.cos(t) + y * math.sin(t)) * r))
        for i in range(len(P) - 1):
            for k in range(m): a, b = b0 + i * m + k, b0 + i * m + (k + 1) % m; s.f.append((a, b, b + m, a + m)); s.u += [(0, 0)] * 4; s.m.append(s.mat(kol)); s.c.append(R.uniform(.85, 1.1))
    def kwiat(s, n, p, g, r, k=5, war=1, srodek=None, otw=.5):
        """kwiat z płatków wokół osi g; otw: 0 kielich, 1 płasko"""
        g = Vector(g).normalized(); x = g.orthogonal().normalized(); y = g.cross(x)
        for w in range(war):
            for i in range(k): t = (i + .5 * w) * 2 * math.pi / k + R.uniform(-.12, .12); d = x * math.cos(t) + y * math.sin(t); o = otw * (1 - .30 * w); s.lisc(n, p, d * o + g * (1 - o) * 1.1, g, r * (1 - .12 * w), 1.05, .1 * otw, .35, 0, R.uniform(.85, 1.12), 4, 4)
        if srodek: s.kwiat(srodek, Vector(p) + g * r * .10, g, r * .30, 6, 1, None, .75)
KOLP = dict(kora=(.12, .085, .055), lod=(.12, .20, .045), pien=(.10, .08, .06))
def scena(r, plik, px, probki=48):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; me = bpy.data.meshes.new('r'); me.from_pydata(r.v, [], r.f); me.uv_layers.new(name='u').data.foreach_set('uv', np.array(r.u, 'f4').ravel()); c = np.repeat(np.array(r.c, 'f4'), 4); me.color_attributes.new('c', 'FLOAT_COLOR', 'CORNER').data.foreach_set('color', np.stack([c, c, c, c * 0 + 1], -1).ravel()); me.polygons.foreach_set('use_smooth', [True] * len(r.f)); me.polygons.foreach_set('material_index', r.m)
    for n in r.nz:
        m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); W, L = t.nodes.new, t.links.new; o = W('ShaderNodeOutputMaterial'); bs = W('ShaderNodeBsdfPrincipled'); bs.inputs['Roughness'].default_value = .42
        if n in KOLP: bs.inputs['Base Color'].default_value = (*KOLP[n], 1); L(bs.outputs[0], o.inputs[0])
        else:
            tx = W('ShaderNodeTexImage'); tx.image = bpy.data.images.load(str(T / f'{n}.png')); vc = W('ShaderNodeVertexColor'); vc.layer_name = 'c'; mx = W('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; L(tx.outputs[0], mx.inputs[6]); L(vc.outputs[0], mx.inputs[7]); L(mx.outputs[2], bs.inputs['Base Color']); tl = W('ShaderNodeBsdfTranslucent'); L(mx.outputs[2], tl.inputs[0]); m1 = W('ShaderNodeMixShader'); m1.inputs[0].default_value = .38; L(bs.outputs[0], m1.inputs[1]); L(tl.outputs[0], m1.inputs[2]); tr = W('ShaderNodeBsdfTransparent'); m2 = W('ShaderNodeMixShader'); L(tx.outputs[1], m2.inputs[0]); L(tr.outputs[0], m2.inputs[1]); L(m1.outputs[0], m2.inputs[2]); L(m2.outputs[0], o.inputs[0])
        me.materials.append(m)
    ob = bpy.data.objects.new('r', me); sc.collection.objects.link(ob); wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True; wd.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); wd.node_tree.nodes['Background'].inputs[1].default_value = .85
    s = bpy.data.lights.new('s', 'SUN'); s.energy = 1.6; s.angle = .5; so = bpy.data.objects.new('s', s); so.rotation_euler = (.35, -.25, 0); sc.collection.objects.link(so)
    c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = 2.0; co = bpy.data.objects.new('c', c); co.location = (0, 0, 9); sc.collection.objects.link(co); sc.camera = co
    sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.device = 'CPU'; cy.samples = probki; cy.use_denoising = True; cy.max_bounces = 5; cy.transparent_max_bounces = 64; sc.render.film_transparent = True; sc.view_settings.view_transform = 'Standard'; sc.render.threads_mode = 'FIXED'; sc.render.threads = 3; sc.render.resolution_x = sc.render.resolution_y = px; sc.render.image_settings.color_mode = 'RGBA'; sc.render.filepath = str(plik); bpy.ops.render.render(write_still=True)
# ---------- pola ----------
V = Vector; los = R.uniform
def zlozony(r, n, p, a, L, k=4, w=.42, sz=1.):      # liść pierzasty (orzech): listki parami na osi
    a = V(a).normalized(); g = V((los(-.4, .4), los(-.4, .4), 1)).normalized(); b = g.cross(a).normalized(); pt = [V(p) + a * L * t - g * L * .18 * t * t for t in np.linspace(0, 1, 5)]; r.pret(pt, .008, .004, 'lod', 4)
    for i in range(k):
        t = .28 + .62 * i / k; q = V(p) + a * L * t - g * L * .18 * t * t
        for s in (-1, 1): r.lisc(n, q, a * .55 + b * s, g, L * w * (.75 + .5 * t), sz, los(.2, .6), .22, los(-.3, .3), los(.75, 1.2))
    r.lisc(n, pt[-1], a, g, L * w * 1.35, sz, .4, .2, 0, los(.85, 1.2))
def kepa_l(liscie, L, ile, obl=5, sz=1., sp=.80, zlo=None, sciana=False, pat=7):
    """zwarta kępa: kilka zachodzących obłoków liści, z tyłu ciemniejsze, brzegi nierówne; bez patyków na wierzchu"""
    def f(r):
        ob = [(0, 0, .52 * sp)] + [(sp * .50 * math.cos(a), sp * .50 * math.sin(a), sp * los(.28, .44)) for a in [i * 2 * math.pi / obl + los(-.4, .4) for i in range(obl)]]
        if sciana: ob = [(0, 0, sp)]
        for i in range(ile):
            t = i / ile; X, Y, q = R.choice(ob); u = math.sqrt(R.random()); a = los(0, 6.283); x, y = X + q * u * math.cos(a), Y + q * u * math.sin(a); z = -.55 + .75 * t + .28 * math.sqrt(max(0, 1 - u * u)) - (0 if sciana else .35 * (x * x + y * y)); d = V((x * .9 + los(-.8, .8), y * .9 - (.7 if sciana else .35) + los(-.8, .8), los(-.55, .35))).normalized(); g = V((los(-.55, .55) + x * .5, los(-.55, .55) + y * .5 + .2, 1.)); l = L * los(.70, 1.2); n = R.choice(liscie); lim = .985 - l * .55
            if math.hypot(x + d.x * l * .5, y + d.y * l * .5) > lim: continue
            j = (.50 + .62 * t) * los(.80, 1.18)
            if zlo: zlozony(r, n, (x - d.x * l, y - d.y * l, z), d, l * 1.9, zlo)
            else: r.lisc(n, (x - d.x * l * .5, y - d.y * l * .5, z), d, g, l, sz, los(.1, .6), los(.08, .3), los(-.4, .4), j)
        for _ in range(0 if sciana else pat): a = los(0, 6.28); r.pret([(0, 0, -.35), (.35 * math.cos(a + .3), .35 * math.sin(a + .3), -.34), (.62 * math.cos(a), .62 * math.sin(a), -.50)], .014, .005)
    return f
def pierz(r_):      # 0: gałąź orzecha
    r_.pret([(-.98, 0, -.1), (-.3, .05, 0), (.15, -.03, .02), (.34, 0, 0)], .022, .008)
    for t in np.linspace(.10, 1, 13): x = -.98 + 1.28 * t; s = 1 if R.random() < .5 else -1; a = s * los(.35, 1.0) * (1.05 - .5 * t); zlozony(r_, 'orzech', (x, .03 * math.sin(x * 4), los(-.2, .15)), (math.cos(a), math.sin(a), los(-.2, .2)), los(.36, .50) * (1.15 - .25 * t), 3, .46)
def wiecha(r, p, a, L, w=.12):      # kwiatostan bzu
    a = V(a).normalized(); x = a.orthogonal().normalized(); y = a.cross(x)
    for i in range(int(230 * L / .5)): t = R.random() ** .8; rr = w * (1 - t) ** .65 * los(.75, 1.05) + .012; f = los(0, 6.283); d = x * math.cos(f) + y * math.sin(f); q = V(p) + a * L * t + d * rr; r.kwiat('pbez', q, d + a * .4 + V((0, 0, .3)), los(.022, .031), 4, 1, None, .9)
def bez(r):
    kepa_l(['bez'], .20, 130, 5, .95, .80)(r)
    for x, y, a in ((-.35, .15, 1.9), (.30, .22, 1.2), (.0, -.12, 1.6), (.48, -.30, .9), (-.48, -.36, 2.2), (.05, .50, 1.5)): wiecha(r, (x, y, .42), (math.cos(a), math.sin(a), .35), .40, .11)
def kepka(n, L, ile, w, rozp, sz=1., zw=.8, grub=False):
    """kępa długich liści rosnąca w +u, nasada przy lewym brzegu"""
    def f(r):
        for i in range(ile): a = R.gauss(0, rozp); l = L * los(.62, 1.05) * (1 - .25 * abs(a)); r.lisc(R.choice(n), (-.97 + .02 * R.random(), R.gauss(0, w), los(-.2, .2)), (math.cos(a), math.sin(a), los(-.1, .2)), (los(-.3, .3), los(-.8, .8), 1), l, sz, zw * los(.2, 1.1) * (1 if R.random() < .5 else -1), .3, los(-1.2, 1.2), los(.62, 1.15), 9, 2)
    return f
def hosta(r):
    for i in range(22): a = R.gauss(0, .75); l = los(.85, 1.35); r.pret([(-.95, 0, -.2), (-.95 + l * .5 * math.cos(a), l * .5 * math.sin(a), .1 + i * .01)], .014, .010, 'lod'); q = (-.95 + l * .45 * math.cos(a), l * .45 * math.sin(a), .1 + i * .014); r.lisc('hosta', q, (math.cos(a * 1.25), math.sin(a * 1.25), los(-.2, .1)), (0, los(-.4, .4), 1), los(.50, .66), .98, los(.2, .7), .22, los(-.3, .3), .7 + .02 * i)
def irys(r):
    kepka(['wst'], 1.5, 15, .10, .16, 1.0, .35)(r)
    for y, l, a in ((.05, 1.62, .06), (-.10, 1.42, -.16), (.18, 1.30, .20)):
        e = V((-.97 + l * math.cos(a), y + l * math.sin(a), .35)); r.pret([(-.97, y * .4, .2), e], .013, .010, 'lod'); r.kwiat('pkre', e, (1, 0, .1), .17, 3, 1, None, .25); r.kwiat('pbia', e, (1, 0, .35), .20, 3, 1, 'pzol', 1.15)
def tulipan(kol):
    def f(r):
        kepka(['wst'], .95, 15, .24, .42, 1.9, .7)(r)
        for i in range(7): y = -.52 + 1.04 * i / 6 + los(-.04, .04); l = los(1.15, 1.55); a = y * .30; e = V((-.97 + l, y + l * a * .3, .3)); r.pret([(-.97, y * .45, .1), (-.4, y * .8, .2), e], .014, .011, 'lod'); r.kwiat(kol[i % len(kol)], e, (1, a * .5, .15), .25, 5, 2, None, .28)
    return f
def truskawka(r):
    for i in range(46):
        q = math.sqrt(R.random()) * .66; a = los(0, 6.28); p = V((q * math.cos(a), q * math.sin(a), .1 + i * .006)); f = los(0, 6.28)
        for k in (-1, 0, 1): t = f + k * 1.25; r.lisc('trusk', p, (math.cos(t), math.sin(t), los(-.2, .2)), (los(-.3, .3), los(-.3, .3), 1), los(.17, .23), 1.0, .3, .28, 0, .62 + .011 * i)
    for i in range(6): a = los(0, 6.28); r.kwiat('pbia', (.6 * math.cos(a), .6 * math.sin(a), .5), (los(-.3, .3), los(-.3, .3), 1), .055, 5, 1, 'pzol', .95)
    for i in range(7): a = los(0, 6.28); q = los(.3, .8); [r.kwiat('pczer', (q * math.cos(a), q * math.sin(a), .42 + d * .015), (0, 0, 1), .045 - d * .006, 7, 1, None, .7) for d in range(3)]
def laka(r):
    kepka(['zdz', 'zdz', 'zdz2'], 1.15, 150, .50, .30, 1.7, .8)(r)
    for i in range(16): y = los(-.7, .7); l = los(.35, .95); e = V((-.97 + l, y + los(-.08, .08), .5)); r.pret([(-.97, y, .3), e], .008, .006, 'lod'); (r.lisc('mlecz', e - V((0, .055, 0)) + V((-.055, .055, 0)), (1, 0, .05), (0, 0, 1), .13, 1, 0, 0) if i % 3 == 0 else r.kwiat('pbia', e, (.5, 0, 1), .055, 11, 1, 'pzol', 1.))
def roze(kol, lisc='krzew', L=.15):
    def f(r):
        kepa_l([lisc], L, 210, 5, .8, .82)(r)
        for i in range(26): q = math.sqrt(R.random()) * .74; a = los(0, 6.28); r.kwiat(R.choice(kol), (q * math.cos(a), q * math.sin(a), .48), (math.cos(a) * q * .8, math.sin(a) * q * .8, 1), los(.075, .11), 6, 3, None, .85)
    return f
def bratki(r):
    kepa_l(['krzew'], .13, 150, 5, .9, .74)(r)
    for i in range(22): q = math.sqrt(R.random()) * .72; a = los(0, 6.28); p = V((q * math.cos(a), q * math.sin(a), .5)); [r.lisc(('pfio', 'pfio', 'pbia', 'pbia', 'pfio')[k], p, (math.cos(1.57 + (k - 0) * 1.257), math.sin(1.57 + k * 1.257), .15), (0, 0, 1), .10, 1.15, .1, .1, 0, los(.85, 1.1), 3, 3) for k in range(5)]; r.kwiat('pzol', p + V((0, 0, .02)), (0, 0, 1), .022, 5, 1, None, .9)
POLA = [pierz, kepa_l(['orzech'], .22, 95, 5, 1., .84, 3), kepa_l(['grusza'], .19, 330, 6, .95, .86), bez, kepa_l(['bukszpan'], .085, 2300, 8, .9, .90, None, False, 0), hosta, kepka(['wst', 'zdz'], 1.75, 105, .07, .50, .55, 1.4), irys, tulipan(['pczer', 'pczer', 'pzol', 'proz']), truskawka, kepa_l(['winorosl'], .30, 150, 5, .95, .84), laka, kepka(['zdz', 'zdz', 'zdz', 'zdz2'], 1.35, 230, .55, .22, 1.5, .8), roze(['pbia', 'pbia', 'pkre'], 'bez', .17), bratki, roze(['pczer', 'proz'], 'krzew', .15)]
STARE = {4: kepa_l(['klon'], .135, 620, 6, .95, .86), 5: kepa_l(['bluszcz'], .20, 520, 5, .95, .92, None, True), 6: kepa_l(['sliwa'], .15, 230, 6, .9, .82), 7: kepa_l(['krzew'], .14, 560, 7, .9, .88)}
def obwodka(a):      # barwa rozlana poza brzeg, żeby mipmapy nie dawały jasnych obwódek
    al = a[..., 3:] / 255; rgb = a[..., :3].copy(); pe = al > .5; tlo = (rgb * al).sum((0, 1)) / max(al.sum(), 1); rgb = np.where(al > .02, np.clip((rgb), 0, 255), tlo)
    for s in (40, 14, 4): bl = lambda q: np.asarray(Image.fromarray(q.clip(0, 255).astype('u1')).filter(ImageFilter.GaussianBlur(s))).astype(np.float32); pm = bl(a[..., :3] * pe); mk = bl(pe[..., 0] * 255.) / 255; ok = (mk > .02) & ~pe[..., 0]; rgb[ok] = pm[ok] / mk[ok][:, None]
    return np.concatenate([rgb.clip(0, 255), a[..., 3:]], -1).astype('u1')
if __name__ == '__main__':
    px = int(arg('--px', 512)); wyb = arg('--pola', ''); KAT = Path(arg('--kat', T)); KAT.mkdir(exist_ok=True, parents=True); lista = [f'o{k}' for k in range(16)] + [f's{k}' for k in STARE]
    if wyb: lista = wyb.split(',')
    if wyb == 'brak': lista = []
    for q in lista: R.seed(100 + int(q[1:])); r = Rosl(); (POLA if q[0] == 'o' else STARE)[int(q[1:])](r); scena(r, KAT / f'{q}.png', px); print(q, len(r.f), flush=True)
    if '--sklej' in sys.argv:
        wcz = lambda q: obwodka(np.asarray(Image.open(KAT / f'{q}.png').convert('RGBA').resize((K, K), Image.LANCZOS)).astype(np.float32)); at = np.zeros((4 * K, 4 * K, 4), 'u1')
        for k in range(16): at[k // 4 * K:(k // 4 + 1) * K, k % 4 * K:(k % 4 + 1) * K] = wcz(f'o{k}')
        Image.fromarray(at, 'RGBA').save(A / 'ogrod.webp', quality=84, method=6, exact=True); st = np.asarray(Image.open(A / 'pogodna-liscie.webp').convert('RGBA')).copy()
        for k in STARE:      # te pola barwi wierzchołek, więc zieleń jest rozjaśniona i prawie szara
            c = wcz(f's{k}').astype(np.float32); al = c[..., 3:] / 255; j = c[..., :3] @ np.array((.3, .55, .15)); sr = (j * al[..., 0]).sum() / al.sum(); g = np.clip(j / sr, 0, 1.9)[..., None] * 138; b = c[..., :3] / (j[..., None] + 1) ; t = np.array((1.02, 1.06, .84)) * (1 + .22 * (b / b[al[..., 0] > .5].mean(0) - 1)); st[K:2 * K, (k - 4) * K:(k - 3) * K] = np.concatenate([np.clip(g * t, 0, 255), c[..., 3:]], -1).astype('u1')
        Image.fromarray(st, 'RGBA').save(A / 'pogodna-liscie.webp', quality=84, method=6, exact=True); print('zapisane', (A / 'ogrod.webp').stat().st_size // 1024, 'KB', (A / 'pogodna-liscie.webp').stat().st_size // 1024, 'KB')
