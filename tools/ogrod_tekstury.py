"""Powierzchnie ogrodu przy Pogodnej 5: rgb i wysokość w kanale alfa, wszystkie bez widocznych szwów.
trawnik (render ździebeł, koniczyny i babki z góry), ziemia (render grudek), kamien (polny granit w zaprawie), kora, deski. Użycie: python ogrod_tekstury.py <web/assets> [nazwy]"""
import sys, math, tempfile, numpy as np
from pathlib import Path
from PIL import Image
from scipy import ndimage as nd
A = Path(sys.argv[1]); KT = sys.argv[2:] or ['kamien', 'kora', 'deski', 'ziemia', 'trawnik']
def szum(n, okt, z, zan=.5, ar=(1, 1)):
    """szum zawijany na brzegach, suma oktaw; okt: lista podziałów"""
    r = np.random.default_rng(z); s = np.zeros((n, n)); a = 1.; w = 0
    for k in okt:
        g = r.random((max(1, k * ar[0]), max(1, k * ar[1]))); y = np.arange(n) * g.shape[0] / n; x = np.arange(n) * g.shape[1] / n; s += a * nd.map_coordinates(g, np.meshgrid(y, x, indexing='ij'), order=3, mode='grid-wrap'); w += a; a *= zan
    return s / w
def zapis(nazwa, rgb, h, q=86):
    h = (h - h.min()) / (np.ptp(h) + 1e-9); im = np.concatenate([np.clip(rgb, 0, 1) ** (1 / 2.2) * 255, (h * 235 + 20)[..., None]], -1).round().astype('u1'); F = A / f'ogrod-{nazwa}.webp'; Image.fromarray(im, 'RGBA').save(F, quality=q, method=6, exact=True, alpha_quality=80); print(nazwa, F.stat().st_size // 1024, 'KB', rgb.mean((0, 1)).round(3))
def voronoi(n, P, met=(1, 1), znie=None):
    y, x = np.meshgrid(np.arange(n), np.arange(n), indexing='ij'); q = np.stack([y, x], -1) / n; q = q + (znie if znie is not None else 0); m = np.array(met); from scipy.spatial import cKDTree
    PP = np.concatenate([P + (i, j) for i in (-1, 0, 1) for j in (-1, 0, 1)]); t = cKDTree(PP * m); d, i = t.query(q.reshape(-1, 2) * m, k=3, workers=3); a, b = PP[i[:, 0]] * m, PP[i[:, 1]] * m; c = PP[i[:, 2]] * m; Q = q.reshape(-1, 2) * m; e = lambda b: ((a + b) / 2 - Q) @ np.eye(2); kr = lambda b: np.einsum('ij,ij->i', (a + b) / 2 - Q, (b - a) / (np.linalg.norm(b - a, axis=1, keepdims=True) + 1e-9))
    k1, k2 = kr(b), kr(c); s = .010; kk = -s * np.log(np.exp(-k1 / s) + np.exp(-k2 / s)); return (i[:, 0] % len(P)).reshape(n, n), kk.reshape(n, n)
if 'kamien' in KT:      # 1.6 m: nieregularne kamienie od pięści po bochen, szerokie jasne fugi
    n = 1024; r = np.random.default_rng(8); P = []; pr = 0
    while len(P) < 46 and pr < 60000:
        pr += 1; p = r.random(2); R = .062 + .085 * r.random() ** 2.2
        if all(np.linalg.norm((p - q + .5) % 1 - .5) > (R + S) for q, S in P): P.append((p, R))
    C = np.array([p for p, _ in P]); zn = np.stack([szum(n, [5, 11, 23], 1), szum(n, [5, 11, 23], 2)], -1) * .085 - .042; zn += np.stack([szum(n, [60, 120], 3), szum(n, [60, 120], 4)], -1) * .010 - .005; i, k = voronoi(n, C, znie=zn); m = len(C)
    PAL = np.array([(.150, .135, .130), (.105, .100, .105), (.235, .115, .095), (.265, .150, .120), (.200, .170, .150), (.300, .245, .185), (.175, .120, .110), (.130, .118, .112), (.215, .205, .195)]); wy = r.choice(len(PAL), m, p=[.17, .15, .13, .13, .12, .08, .10, .07, .05]); ko = PAL[wy] * r.uniform(.82, 1.2, (m, 1)); fu = .0075 + .007 * szum(n, [7, 15], 5); ka = np.clip((k - fu) / .010, 0, 1); zi = r.random((n, n)); zi = nd.gaussian_filter(zi, .8, mode='wrap'); zi = (zi - zi.mean()) / zi.std()
    pl = szum(n, [40, 90, 180], 6); cie = szum(n, [9, 20, 44], 7); sk = np.clip(zi, -2, 2); g = ko[i] * (1 + .26 * sk[..., None] + .55 * (cie - .5)[..., None] + .35 * (pl - .5)[..., None]); kw = (zi > 1.6)[..., None]; g = g * (1 - kw * .55) + np.array((.42, .36, .32)) * kw * .55; cz = (zi < -1.7)[..., None]; g = g * (1 - .6 * cz)
    kat = r.uniform(0, 6.28, m); po = r.uniform(.2, 1., m); y, x = np.meshgrid(np.arange(n) / n, np.arange(n) / n, indexing='ij'); dy, dx = (y - C[i, 0] + .5) % 1 - .5, (x - C[i, 1] + .5) % 1 - .5; plas = (np.cos(kat[i]) * dx + np.sin(kat[i]) * dy) * po[i] * 1.6; hk = .62 + .30 * np.clip((k - fu) / .045, 0, 1) ** .5 + plas + .16 * (pl - .5) + .16 * (cie - .5) + .015 * sk
    za = np.array((.335, .315, .285)) * (1 + .35 * (szum(n, [16, 40, 100, 200], 9) - .5) + .10 * sk)[..., None] * (.80 + .35 * np.clip(1 - k / .02, 0, 1))[..., None]; hz = .40 + .10 * szum(n, [30, 80, 200], 10) + .010 * sk; w = ka[..., None]; ao = 1 - .45 * np.exp(-((k - fu) / .007) ** 2)
    zapis('kamien', (za * (1 - w) + g * w) * ao[..., None], hz * (1 - ka) + hk * ka)
if 'kora' in KT:      # .7 m w poziomie, 1.4 m w pionie: popękane płytki
    n = 512; r = np.random.default_rng(3); C = r.random((330, 2)); zn = np.stack([szum(n, [8, 17, 40], 1), szum(n, [8, 17, 40], 2)], -1) * .07; i, k = voronoi(n, C, (.55, 2.0), zn); m = len(C); pl = szum(n, [20, 60, 130], 4, .7, (1, 2)); ka = np.clip((k - .0015) / .010, 0, 1); ko = np.array([(.150, .125, .100), (.115, .095, .078), (.185, .165, .140), (.130, .118, .092)])[r.integers(0, 4, m)] * r.uniform(.8, 1.2, (m, 1)); por = np.clip((szum(n, [4, 9, 30], 8) - .58) * 6, 0, 1)[..., None]
    g = ko[i] * (.65 + .7 * pl)[..., None]; g = g * (1 - .35 * por) + np.array((.14, .165, .085)) * .35 * por; zapis('kora', g * ka[..., None] + np.array((.050, .040, .032)) * (1 - ka[..., None]), ka * (.6 + .3 * r.random(m)[i]) + .25 * pl)
if 'deski' in KT:      # słoje wzdłuż v, sęki; jasność wokół .5, barwę daje wierzchołek
    n = 512; r = np.random.default_rng(6); x = np.arange(n) / n; zn = szum(n, [3, 6, 12], 1, .5, (1, 3)) * .16; y, X = np.meshgrid(x, x, indexing='ij'); s = np.zeros((n, n)); kn = np.zeros((n, n))
    for _ in range(7): cy, cx = r.random(2); d = np.hypot(((y - cy + .5) % 1 - .5) * .42, (X - cx + .5) % 1 - .5); zn += .045 * np.exp(-(d / .040) ** 2); kn = np.maximum(kn, np.exp(-(d / .013) ** 2))
    f = X + zn; s = .5 + .5 * np.sin(f * 2 * math.pi * 14 + 2 * np.sin(f * 2 * math.pi * 3)); wl = szum(n, [2, 4], 5, .8, (1, 90)); h = .55 + .20 * s * .6 + .55 * (wl - .5); g = (.42 + .20 * s + .75 * (wl - .5)) * (1 - .62 * kn) * (1 + .35 * (szum(n, [3, 7], 9, .5, (1, 4)) - .5)); zapis('deski', np.repeat(np.clip(g, .05, 1)[..., None], 3, -1) * np.array((1.03, 1., .95)), h)
if {'ziemia', 'trawnik'} & set(KT):
    import bpy
    def render(nazwa, v, f, k, tlo, px, w, h=None, probki=40):
        """kopie na brzegach dają bezszwowy kafel; wysokość z osobnego przebiegu"""
        v, k = np.array(v, 'f4'), np.array(k, 'f4'); f = np.array(f, 'i4'); F0 = v[f].mean(1); vv, ff, kk = [v], [f], [k]; b = len(v)
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                if not (i or j): continue
                q = F0[:, :2] + (i * w, j * w); m = (abs(q - w / 2) < w / 2 + .09).all(1); u, inv = np.unique(f[m], return_inverse=True); vv.append(v[u] + (i * w, j * w, 0)); kk.append(k[m]); ff.append(inv.reshape(-1, 4) + b); b += len(u)
        v, f, k = np.concatenate(vv), np.concatenate(ff), np.concatenate(kk); out = []
        for t in (0, 1):
            bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; me = bpy.data.meshes.new('m'); me.vertices.add(len(v)); me.vertices.foreach_set('co', v.ravel()); me.loops.add(len(f) * 4); me.loops.foreach_set('vertex_index', f.ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(len(f), dtype='i4') * 4); me.update(calc_edges=True); c = np.repeat(k, 4, 0) if not t else np.repeat(v[f.ravel()][:, 2:3] * 8 + .4, 3, 1); me.color_attributes.new('c', 'FLOAT_COLOR', 'CORNER').data.foreach_set('color', np.c_[c, np.ones(len(c))].astype('f4').ravel())
            m = bpy.data.materials.new('m'); m.use_nodes = True; T = m.node_tree; T.nodes.clear(); o = T.nodes.new('ShaderNodeOutputMaterial'); vc = T.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'c'
            if t: e = T.nodes.new('ShaderNodeEmission'); T.links.new(vc.outputs[0], e.inputs[0]); T.links.new(e.outputs[0], o.inputs[0])
            else: d = T.nodes.new('ShaderNodeBsdfDiffuse'); T.links.new(vc.outputs[0], d.inputs[0]); tr = T.nodes.new('ShaderNodeBsdfTranslucent'); T.links.new(vc.outputs[0], tr.inputs[0]); mx = T.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = .30 if nazwa == 'trawnik' else 0; T.links.new(d.outputs[0], mx.inputs[1]); T.links.new(tr.outputs[0], mx.inputs[2]); T.links.new(mx.outputs[0], o.inputs[0])
            me.materials.append(m); sc.collection.objects.link(bpy.data.objects.new('m', me)); W = bpy.data.worlds.new('w'); sc.world = W; W.use_nodes = True; W.node_tree.nodes['Background'].inputs[1].default_value = 0 if t else 1.; W.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1)
            cm = bpy.data.cameras.new('c'); cm.type = 'ORTHO'; cm.ortho_scale = w; co = bpy.data.objects.new('c', cm); co.location = (w / 2, w / 2, 3); sc.collection.objects.link(co); sc.camera = co; sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.device = 'CPU'; cy.samples = 4 if t else probki; cy.use_denoising = not t; cy.max_bounces = 3; sc.view_settings.view_transform = 'Raw'; sc.render.threads_mode = 'FIXED'; sc.render.threads = 3; sc.render.resolution_x = sc.render.resolution_y = px; sc.render.image_settings.file_format = 'OPEN_EXR'; F = tempfile.mktemp('.exr'); sc.render.filepath = F; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(F); a = np.empty(px * px * 4, 'f4'); im.pixels.foreach_get(a); out.append(a.reshape(px, px, 4)[::-1, :, :3])
        zapis(nazwa, out[0], out[1][..., 0], 84)
    def siatka(w, n, hf, kf): y, x = np.meshgrid(np.linspace(0, w, n + 1), np.linspace(0, w, n + 1), indexing='ij'); H = np.pad(hf, ((0, 1), (0, 1)), 'wrap'); i = np.arange(n * (n + 1)).reshape(n, n + 1)[:, :n].ravel(); return np.stack([x, y, H], -1).reshape(-1, 3).tolist(), np.stack([i, i + 1, i + n + 2, i + n + 1], -1).tolist(), kf.reshape(-1, 3).tolist()
    if 'ziemia' in KT:
        n = 640; w = 1.2; r = np.random.default_rng(4); g = szum(n, [12, 26, 60], 1, .7); b = szum(n, [40, 90, 200], 2, .8); h = .030 * g + .016 * np.maximum(b - .45, 0) * 3
        for _ in range(520): q = r.random(2) * n; R = 2 + 9 * r.random() ** 3; y, x = np.ogrid[-12:13, -12:13]; d = np.sqrt(np.maximum(0, 1 - (y * y + x * x) / R ** 2)) * R * w / n * .7; Y, X = (int(q[0]) + np.arange(-12, 13)) % n, (int(q[1]) + np.arange(-12, 13)) % n; h[np.ix_(Y, X)] = np.maximum(h[np.ix_(Y, X)], h[int(q[0]), int(q[1])] + d - .002) * (d > 0) + h[np.ix_(Y, X)] * (d <= 0)
        k = np.array((.235, .185, .135)) * (1 + .75 * (szum(n, [5, 12, 40, 120], 5) - .5))[..., None]; jp = np.clip((szum(n, [6, 14], 7) - .55) * 5, 0, 1)[..., None]; k = k * (1 - jp * .4) + np.array((.40, .345, .265)) * jp * .4; v, f, kk = siatka(w, n, h, k); render('ziemia', v, f, kk, None, 512, w)
    if 'trawnik' in KT:
        w = 1.8; r = np.random.default_rng(9); n = 160; hs = szum(n, [6, 15, 40], 1) * .02; ks = np.array((.19, .145, .095)) * (1 + .7 * (szum(n, [10, 40, 80], 2) - .5))[..., None]; v, f, k = siatka(w, n, hs, ks); ge = szum(256, [3, 7, 15], 3); su = szum(256, [4, 9], 4); T = lambda a, p: a[int(p[1] / w * 256) % 256, int(p[0] / w * 256) % 256]
        def zdz(p, a, L, sz, wys, c, z0=0.):
            d = np.array((math.cos(a), math.sin(a), 0)); b = np.array((-d[1], d[0], 0)) * sz; q0 = np.array((*p, .012 + z0)); q1 = q0 + d * L * .5 + (0, 0, wys); q2 = q0 + d * L + (0, 0, wys * r.uniform(.3, 1.)); i = len(v); v.extend([*map(tuple, (q0 - b, q0 + b, q1 + b, q1 - b, q2 + b * .25, q2 - b * .25))]); f.extend([[i, i + 1, i + 2, i + 3], [i + 3, i + 2, i + 4, i + 5]]); k.extend([c, c])
        for _ in range(34000):
            p = r.random(2) * w; g = T(ge, p)
            if r.random() > np.clip((g - .25) * 2.6, .10, 1): continue
            s = T(su, p) + r.normal(0, .10); c = np.array((.115, .215, .034)) if s < .56 else np.array((.27, .245, .085)) if s < .72 else np.array((.36, .30, .16)); c = c * r.uniform(.65, 1.3) * np.array((r.uniform(.85, 1.25), 1, 1)); zdz(p, r.uniform(0, 6.28), r.uniform(.018, .060), r.uniform(.0010, .0021), r.uniform(.006, .034), c)
        def listek(p, a, L, sz, z, c):
            d = np.array((math.cos(a), math.sin(a), 0)); b = np.array((-d[1], d[0], 0)); o = np.array((*p, z)); u = [(0, 0), (.35, .5), (.8, .42), (1, 0), (.8, -.42), (.35, -.5)]; i = len(v); v.extend([tuple(o + d * L * x + b * L * sz * y + (0, 0, .006 * x + .003 * abs(y))) for x, y in u]); f.extend([[i, i + 1, i + 2, i + 3], [i, i + 3, i + 4, i + 5]]); k.extend([c, c * .88])
        for _ in range(75):      # płaty koniczyny
            o = r.random(2) * w; R = r.uniform(.03, .11)
            for _ in range(int(R * 520)):
                p = (o + r.normal(0, R * .6, 2)) % w; a = r.uniform(0, 6.28); z = r.uniform(.02, .042); c = np.array((.095, .215, .045)) * r.uniform(.75, 1.25)
                for j in range(3): listek(p, a + j * 2.094, r.uniform(.009, .013), .95, z, c)
        for _ in range(30):      # rozety babki i mniszka
            p = r.random(2) * w; a = r.uniform(0, 6.28); m = r.integers(5, 9); L = r.uniform(.04, .075)
            for j in range(m): listek(p, a + j * 6.283 / m + r.normal(0, .15), L * r.uniform(.7, 1.1), r.uniform(.30, .5), .034, np.array((.105, .205, .040)) * r.uniform(.8, 1.2))
        render('trawnik', v, f, k, None, 1024, w)
