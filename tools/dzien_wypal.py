"""Dzienne światło dla gotowych siatek gry: lightmapa nieba i światła odbitego (bez samego słońca, które gra liczy na żywo) oraz sondy odbić.
Bierze siatki z web/assets, więc zgadza się z nimi co do piksela. Użycie: python dzien_wypal.py <miasto|pogodna|narvil|zatoka> <roboczy z niebo.npy> [--probki 48] [--lw 4096] [--sondy|--lm] [--od 0 --do 22]"""
import sys, json, zlib, base64, time, math, numpy as np, bpy
from pathlib import Path
from mathutils import Vector
arg = lambda n, d: type(d)(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d
NAZWA, W0 = sys.argv[1], Path(sys.argv[2]); A = Path(__file__).parent.parent / 'web/assets'; WORK = W0 / NAZWA; WORK.mkdir(exist_ok=True); LW = arg('--lw', 4096); SPP = arg('--probki', 48); miasto = NAZWA == 'miasto'
I = json.load(open(A / ('street.json' if miasto else f'{NAZWA}.json'))); raw = np.frombuffer(zlib.decompress(base64.b64decode(json.load(open(A / ('street-mesh.json' if miasto else f'{NAZWA}-siatka.json')))[0])), 'u1')
LIT = 'asphalt paving plaster brick metal grass roof deck cobble piach znak plot brama tynk'.split(); MATS = []; CO, UV, LM, COL, MI = [], [], [], [], []
for p in I['parts']:
    n = p['quads'] * 4; k = p['off']; O = []
    for h, c in ((p['p'], 3), (p['u'], 2), (p['l'], 2), (p['r'], 3)):
        a = np.empty((n, c))
        for j in range(c): v = raw[k:k + n].astype('u2') + (raw[k + n:k + 2 * n].astype('u2') << 8); a[:, j] = h[0][j] + np.cumsum(v, dtype='u2').astype('u2') * h[1][j]; k += 2 * n
        O.append(a)
    k += 3 * n; col = np.stack([raw[k + j * n:k + (j + 1) * n] for j in range(4)], -1) / 127.5
    if p['mat'] not in MATS: MATS.append(p['mat'])
    CO.append(O[0]); UV.append(O[1]); LM.append(O[2]); COL.append(col); MI.append(np.full(p['quads'], MATS.index(p['mat'])))
co, uv0, uv1, col, mi = map(np.concatenate, (CO, UV, LM, COL, MI)); co = np.stack([co[:, 0], -co[:, 2], co[:, 1]], -1); nq = len(mi); print(NAZWA, nq, 'ścian', flush=True)
lisc = np.isin(mi, [MATS.index(m) for m in ('lisc', 'krzew') if m in MATS]); cl = col.reshape(nq, 4, 4)
if lisc.any(): q = cl[lisc]; m = q[..., :3].max(-1, keepdims=True) + 1e-4; cl[lisc] = np.concatenate([(q[..., :3] / m) ** 2 * np.array((.62, .95, .55)) * .30, q[..., 3:]], -1)      # liście: nocne światło z wierzchołków zamienione na zieleń
col = cl.reshape(-1, 4)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; me = bpy.data.meshes.new('m'); me.vertices.add(nq * 4); me.vertices.foreach_set('co', co.astype('f4').ravel()); me.loops.add(nq * 4); me.loops.foreach_set('vertex_index', np.arange(nq * 4, dtype='i4')); me.polygons.add(nq); me.polygons.foreach_set('loop_start', np.arange(nq, dtype='i4') * 4); me.update(calc_edges=True)
for n, u in (('uv0', uv0), ('lm', uv1)): me.uv_layers.new(name=n).data.foreach_set('uv', u.astype('f4').ravel())
me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER').data.foreach_set('color', col.astype('f4').ravel()); me.polygons.foreach_set('material_index', mi.astype('i4')); ob = bpy.data.objects.new('m', me); sc.collection.objects.link(ob); me.uv_layers.active = me.uv_layers['lm']
img = bpy.data.images.new('lm', LW, LW, float_buffer=True, alpha=False); smieci = bpy.data.images.new('nic', 8, 8, float_buffer=True)
for n in MATS:
    m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); NW, L = t.nodes.new, t.links.new; o = NW('ShaderNodeOutputMaterial'); vc = NW('ShaderNodeVertexColor'); vc.layer_name = 'Col'; uvn = NW('ShaderNodeUVMap'); uvn.uv_map = 'uv0'
    def teks(f, odwr=False):
        tx = NW('ShaderNodeTexImage'); tx.image = bpy.data.images.load(str(A / f)); v = uvn.outputs[0]
        if odwr: mp = NW('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, -1, 1); mp.inputs['Location'].default_value = (0, 1, 0); L(v, mp.inputs[0]); v = mp.outputs[0]
        L(v, tx.inputs[0]); return tx
    if n in LIT:
        bs = NW('ShaderNodeBsdfPrincipled'); tx = teks(f'{NAZWA}-znaki.webp' if n == 'znak' else dict(piach='paving', plot='metal', brama='metal', tynk='plaster').get(n, n) + '_c.webp'); mx = NW('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; L(tx.outputs[0], mx.inputs[6]); L(vc.outputs[0], mx.inputs[7]); L(mx.outputs[2], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = .8; L(bs.outputs[0], o.inputs[0]); lm = NW('ShaderNodeTexImage'); lm.image = img; t.nodes.active = lm
    else:
        nic = NW('ShaderNodeTexImage'); nic.image = smieci
        if n in ('lisc', 'krzew'): tx = teks('lisc.webp' if miasto else 'pogodna-liscie.webp', True); df = NW('ShaderNodeBsdfDiffuse'); L(vc.outputs[0], df.inputs[0]); tp = NW('ShaderNodeBsdfTransparent'); ms = NW('ShaderNodeMixShader'); L(tx.outputs[1], ms.inputs[0]); L(tp.outputs[0], ms.inputs[1]); L(df.outputs[0], ms.inputs[2]); L(ms.outputs[0], o.inputs[0])
        elif n == 'szyba': tp = NW('ShaderNodeBsdfTransparent'); tp.inputs[0].default_value = (.90, .92, .91, 1); L(tp.outputs[0], o.inputs[0])
        elif n in ('glass', 'water'): bs = NW('ShaderNodeBsdfPrincipled'); bs.inputs['Base Color'].default_value = (.03, .05, .05, 1) if n == 'water' else (.02, .022, .025, 1); bs.inputs['Roughness'].default_value = .12 if n == 'water' else .04; L(bs.outputs[0], o.inputs[0])
        elif n in ('sign', 'obraz'): df = NW('ShaderNodeBsdfDiffuse'); L(teks('signs.webp' if n == 'sign' else f'{NAZWA}-znaki.webp', True).outputs[0], df.inputs[0]); L(df.outputs[0], o.inputs[0])
        else: df = NW('ShaderNodeBsdfDiffuse'); df.inputs[0].default_value = (.34, .32, .29, 1) if n == 'tower' else (.45, .45, .42, 1); L(df.outputs[0], o.inputs[0])
        t.nodes.active = nic
    me.materials.append(m)
SL = np.array((.55, -.55, .62)); SL /= np.linalg.norm(SL); ks = bpy.data.lights.new('s', 'SUN'); ks.energy = 2.75 * math.pi; ks.angle = .02; ks.color = (1, .925, .80); so = bpy.data.objects.new('s', ks); so.rotation_euler = (-Vector(SL)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(so)
for k, (x, y, z, moc, *r) in enumerate(I.get('doswietl', [])):
    li = bpy.data.lights.new(f'd{k}', 'AREA' if r else 'POINT'); li.energy = moc; li.color = (1, .95, .87) if moc < 60 else (.92, .96, 1)
    if r: li.shape = 'RECTANGLE'; li.size, li.size_y = r[2:]
    else: li.shadow_soft_size = .35 if moc < 60 else 2.5
    lo = bpy.data.objects.new(f'd{k}', li); lo.location = (x, y, z); lo.rotation_euler = Vector((r[0], r[1], 0)).to_track_quat('-Z', 'Y').to_euler() if r else (0, 0, 0); sc.collection.objects.link(lo)      # wnętrza za szybami
nb = np.load(W0 / 'niebo.npy'); H_, W_ = nb.shape[:2]; st = max(1, W_ // 2048); nb = nb[:H_ // st * st].reshape(H_ // st, st, W_ // st, st, 3).mean((1, 3)); h, w = nb.shape[:2]; pn = np.concatenate([np.broadcast_to(np.array((.20, .22, .15)) * .8, (h, w, 3)), nb]); ni = bpy.data.images.new('niebo', w, h * 2, float_buffer=True); ni.pixels.foreach_set(np.concatenate([pn, np.ones((h * 2, w, 1))], -1).astype('f4').ravel()); ni.update()
wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True; t = wd.node_tree; e = t.nodes.new('ShaderNodeTexEnvironment'); e.image = ni; t.links.new(e.outputs[0], t.nodes['Background'].inputs[0]); mp = t.nodes.new('ShaderNodeMapping'); tc = t.nodes.new('ShaderNodeTexCoord'); mp.inputs['Rotation'].default_value = (0, 0, -math.pi / 2); t.links.new(tc.outputs['Generated'], mp.inputs[0]); t.links.new(mp.outputs[0], e.inputs[0])      # środek obrazu nieba to północ, a u Blendera wschód
sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.device = 'CPU'; cy.max_bounces = 5; cy.diffuse_bounces = 4; cy.glossy_bounces = 2; cy.transparent_max_bounces = 24; cy.sample_clamp_indirect = 6; cy.caustics_reflective = False; sc.render.threads_mode = 'FIXED'; sc.render.threads = arg('--watki', 4)
if '--sondy' not in sys.argv:
    ob.select_set(True); bpy.context.view_layer.objects.active = ob; cy.samples = SPP; S_ = 0
    for nr, (f, slonce, sw) in enumerate((({'INDIRECT'}, True, 1), ({'DIRECT'}, False, 0))):
        so.hide_render = not slonce; t0 = time.time(); bpy.ops.object.bake(type='DIFFUSE', pass_filter=f, margin=3, use_clear=True); a = np.empty(LW * LW * 4, 'f4'); img.pixels.foreach_get(a); S_ = S_ + a.reshape(LW, LW, 4)[..., :3]; print('bake', nr, round(time.time() - t0), 's', flush=True)
    np.save(WORK / 'lm.npy', S_); print('lm p5/p50/p95/max', [round(float(np.percentile(S_[S_.max(-1) > 0].max(-1), k)), 3) for k in (5, 50, 95, 100)], flush=True)
if '--lm' not in sys.argv:
    sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_depth = '16'; so.hide_render = False; cy.samples = 32; cy.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = 512, 256; c = bpy.data.cameras.new('c'); c.type = 'PANO'; c.panorama_type = 'EQUIRECTANGULAR'; c.clip_end = 2500; o = bpy.data.objects.new('c', c); sc.collection.objects.link(o); sc.camera = o; o.rotation_euler = (math.pi / 2, 0, 0); sc.render.use_persistent_data = True
    for k, s in enumerate(I['sondy'][arg('--od', 0):arg('--do', 99)], arg('--od', 0)): x, y, z = s['p']; o.location = (x, -z, y); sc.render.filepath = str(WORK / f'env{k}.exr'); t0 = time.time(); bpy.ops.render.render(write_still=True); im = bpy.data.images.load(sc.render.filepath); e = np.empty(512 * 256 * 4, 'f4'); im.pixels.foreach_get(e); np.save(WORK / f'env{k}.npy', e.reshape(256, 512, 4)[..., :3]); print('sonda', k, round(time.time() - t0, 1), 's', flush=True)
