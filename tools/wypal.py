"""Wspólny koniec generatora (wykonywany przez serock.py): pakowanie lightmapy, eksport siatek, wypalanie, sondy odbić."""
# ================= pakowanie lightmapy =================
LW = LH = 2048 if '--maly' in sys.argv else 4096
CEN = np.array([np.mean(k[1], 0) for k in Q]); DT = shapely.distance(OS, shapely.points(CEN[:, 0], CEN[:, 1])); SKALA = np.clip(12 / (DT + 2), .22, 1)      # dalej od trasy mniej światła na metr
def pack(density):
    it = []
    for i, k in enumerate(Q):
        if k[0] in LIT:
            w, h = ln(sub(k[1][1], k[1][0])), ln(sub(k[1][3], k[1][0])); w = max(w, ln(sub(k[1][2], k[1][3])))
            it.append((max(2, round(h * density * k[6] * SKALA[i]) + 1), max(2, round(w * density * k[6] * SKALA[i]) + 1), i))
    out = {}; x = y = 1; rh = 0
    for h, w, i in sorted(it, key=lambda t: (-max(t[0], t[1]), t[2])):
        w, h = min(w, 1000), min(h, 1000)
        o = 1 if max(w, h) <= 3 else 2      # drobne gałązki ciaśniej
        if x + w + o > LW: x = 1; y += rh + 2 if rh > 3 else rh + 1; rh = 0
        if y + h + 2 > LH: return None
        out[i] = (x, y, w, h); x += w + o; rh = max(rh, h)
    return out
lo, hi = 2, 60
for _ in range(9):
    m = (lo + hi) / 2; r = pack(m)
    if r: lo, best = m, r
    else: hi = m
print('gęstość lightmapy px/m', round(lo, 1))
# ================= siatka w Blenderze =================
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
nq = len(Q); co = np.array([k[1] for k in Q], np.float32); nrm = np.array([k[2] for k in Q], np.float32); uv0 = np.array([k[3] for k in Q], np.float32)
col = np.array([k[4] for k in Q], np.float32); mi = np.array([MATS.index(k[0]) for k in Q]); uv1 = np.zeros((nq, 4, 2), np.float32)
for i, k in enumerate(Q):
    if i in best: x, y, w, h = best[i]; uv1[i] = [((x + .5) / LW, (y + .5) / LH), ((x + w - .5) / LW, (y + .5) / LH), ((x + w - .5) / LW, (y + h - .5) / LH), ((x + .5) / LW, (y + h - .5) / LH)]
    else: uv1[i] = k[5]
me = bpy.data.meshes.new('ulica'); me.from_pydata(co.reshape(-1, 3).tolist(), [], [tuple(range(i * 4, i * 4 + 4)) for i in range(nq)])
for n, u in (('uv0', uv0), ('lm', uv1)): l = me.uv_layers.new(name=n); l.data.foreach_set('uv', u.reshape(-1))
ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); ca.data.foreach_set('color', np.repeat(col, 4, 0).reshape(-1)); me.polygons.foreach_set('material_index', mi)
ob = bpy.data.objects.new('ulica', me); sc.collection.objects.link(ob); me.uv_layers.active = me.uv_layers['lm']
img = bpy.data.images.new('lm', LW, LH, float_buffer=True, alpha=False)
def nodes(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o = t.nodes.new('ShaderNodeOutputMaterial'); return m, t, o
for n in MATS:
    m, t, o = nodes(n); NW, L = t.nodes.new, t.links.new; vc = NW('ShaderNodeVertexColor'); vc.layer_name = 'Col'; uvn = NW('ShaderNodeUVMap'); uvn.uv_map = 'uv0'
    if n in LIT:
        bs = NW('ShaderNodeBsdfPrincipled'); tx = NW('ShaderNodeTexImage'); tx.image = bpy.data.images.load(str(A / f'{n}_c.webp')); L(uvn.outputs[0], tx.inputs[0])
        mx = NW('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; L(tx.outputs[0], mx.inputs[6]); L(vc.outputs[0], mx.inputs[7]); L(mx.outputs[2], bs.inputs['Base Color'])
        bs.inputs['Roughness'].default_value = .16 if n in ('asphalt', 'paving', 'deck', 'cobble') else .55; L(bs.outputs[0], o.inputs[0]); lm = NW('ShaderNodeTexImage'); lm.image = img; t.nodes.active = lm
    else:
        em = NW('ShaderNodeEmission'); L(em.outputs[0], o.inputs[0])
        if n == 'sign': tx = NW('ShaderNodeTexImage'); tx.image = bpy.data.images.load(str(A / 'signs.webp')); mp = NW('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, -1, 1); mp.inputs['Location'].default_value = (0, 1, 0); L(uvn.outputs[0], mp.inputs[0]); L(mp.outputs[0], tx.inputs[0]); L(tx.outputs[0], em.inputs[0]); em.inputs[1].default_value = 5
        elif n == 'glow': mm = NW('ShaderNodeMath'); mm.operation = 'MULTIPLY'; mm.inputs[1].default_value = 9; L(vc.outputs[1], mm.inputs[0]); L(vc.outputs[0], em.inputs[0]); L(mm.outputs[0], em.inputs[1])
        elif n == 'glass': sp = NW('ShaderNodeSeparateColor'); L(vc.outputs[0], sp.inputs[0]); em.inputs[0].default_value = (1, .62, .33, 1); mm = NW('ShaderNodeMath'); mm.operation = 'MULTIPLY'; mm.inputs[1].default_value = .9; L(sp.outputs[0], mm.inputs[0]); L(mm.outputs[0], em.inputs[1])
        else: em.inputs[0].default_value = (.03, .04, .09, 1); em.inputs[1].default_value = .4
        m.cycles.emission_sampling = 'NONE'
    me.materials.append(m)
for l in LIGHTS:
    p, d, sx, sy, c, pw = l[:6]
    if d is None: ld = bpy.data.lights.new('p', 'POINT'); ld.shadow_soft_size = sx
    else: ld = bpy.data.lights.new('a', 'AREA'); ld.shape = 'RECTANGLE'; ld.size = max(sx, .02); ld.size_y = max(sy, .02)
    ld.color = [k / max(c) for k in c]; ld.energy = pw * .6 * (max(c) ** .35 if d and len(l) == 6 else 1); o = bpy.data.objects.new('l', ld); o.location = p; sc.collection.objects.link(o)
    if d is not None:
        z = -Vector(d).normalized()
        if len(l) > 6: x = Vector(l[6]).normalized(); z = (z - x * z.dot(x)).normalized() if (z - x * z.dot(x)).length > .01 else x.orthogonal().normalized()
        else: up = Vector((0, 0, 1)) if abs(z.z) < .95 else Vector((0, 1, 0)); x = up.cross(z).normalized()
        y = z.cross(x); o.matrix_world = __import__('mathutils').Matrix([[x.x, y.x, z.x, p[0]], [x.y, y.y, z.y, p[1]], [x.z, y.z, z.z, p[2]], [0, 0, 0, 1]])
    o.visible_camera = False; o.visible_glossy = False
ks = bpy.data.lights.new('ksiezyc', 'SUN'); ks.energy = .75; ks.angle = .6; ks.color = (.55, .68, 1); ko = bpy.data.objects.new('ksiezyc', ks); ko.rotation_euler = (-Vector((.8, -.25, .62))).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(ko)      # blask zza chmur od strony rzeki: rysuje kształt skarpy
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.23, .22, .34, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .42
sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.device = 'CPU'; cy.max_bounces = 4; cy.diffuse_bounces = 3; cy.glossy_bounces = 2; cy.sample_clamp_indirect = 4; cy.use_light_tree = True; cy.caustics_reflective = False
sc.view_settings.view_transform = 'AgX'
def cam(y, x=0, z=2.3, look=(0, 60, 2.6), lens=26):
    c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); sc.collection.objects.link(o); o.location = (x, y, z); c.lens = lens; o.rotation_euler = (Vector(look) - o.location).to_track_quat('-Z', 'Y').to_euler(); sc.camera = o; return c
def render(path, w_, h_, s): sc.render.resolution_x, sc.render.resolution_y = w_, h_; cy.samples = s; cy.use_denoising = True; sc.render.filepath = str(path); t = time.time(); bpy.ops.render.render(write_still=True); print('render', path, round(time.time() - t), 's', flush=True)
np.savez(WORK / 'geo.npz', rect=np.array([(*best[i][:2], best[i][2], best[i][3]) if i in best else (0, 0, 0, 0) for i in range(nq)], np.int32), co=co, n=nrm.reshape(nq, -1, 3)[:, 0])
# ================= eksport =================
NP = 22; SO = [LEN * k / (NP - 1) for k in range(NP)]; SO[0], SO[-1] = 5, LEN - 4      # sondy odbić wzdłuż trasy
dx = shapely.points(co[..., 0].ravel(), co[..., 1].ravel()); _, ni = tr.TREE.query(co[..., :2].reshape(-1, 2)); sr = np.stack([S[ni], np.full(len(ni), 50.0)], -1).reshape(nq, 4, 2)
for i, k in enumerate(Q):
    if k[7]: sr[i] = k[7]
gz = np.empty(nq * 4); xyf = co[..., :2].reshape(-1, 2).astype(float)
for a in range(0, len(gz), 20000): gz[a:a + 20000] = g(xyf[a:a + 20000, 0], xyf[a:a + 20000, 1])
gz = np.where(np.isin(np.repeat(mi, 4), [MATS.index('tower'), MATS.index('water')]), 0, np.maximum(gz, 0)).reshape(nq, 4, 1); R3 = np.concatenate([sr, gz], -1)
hdr = []; buf = []; ile = 0
def u16(a):
    """kwantyzacja kanałów do 16 bitów, osobno każdy bajt i każda składowa, różnicowo: lepiej się pakuje"""
    lo = a.min(0); sk = np.maximum(a.max(0) - lo, 1e-6) / 65535; v = np.round((a - lo) / sk).astype('<u2'); d = np.diff(v, axis=0, prepend=np.zeros((1, v.shape[1]), '<u2')).astype('<u2'); b = d.T.copy().view('u1').reshape(v.shape[1], -1, 2); return [round(float(x), 7) for x in lo], [float('%.7g' % x) for x in sk], b.transpose(0, 2, 1).tobytes()
KOM = 48; cel = np.floor(CEN[:, :2] / KOM).astype(int)
for i, n in enumerate(MATS):
    grupy = {}
    for k in np.where(mi == i)[0]: grupy.setdefault((0, 0) if n in ('tower', 'water') else tuple(cel[k]), []).append(k)
    for c, k in grupy.items():
        k = np.array(k); k = k[np.lexsort((CEN[k, 0] // 6, CEN[k, 1] // 6))] if n not in ('tower',) else k
        for a in range(0, len(k), 16000):
            kk = k[a:a + 16000]; f = lambda A_: A_[kk].reshape(len(kk) * 4, -1).astype(float); PP = f(co)[:, [0, 2, 1]] * [1, 1, -1]; NN = f(nrm)[:, [0, 2, 1]] * [1, 1, -1]
            h = dict(mat=n, quads=len(kk), off=ile); b = b''
            for nm, arr in (('p', PP), ('u', f(uv0) - np.floor(f(uv0).min(0)) if n in LIT else f(uv0)), ('l', f(uv1)), ('r', f(R3))): lo, sk, by = u16(arr); h[nm] = [lo, sk]; b += by
            b += (np.clip(NN, -1, 1) * 127).round().astype('i1').T.tobytes() + (np.clip(np.repeat(col[kk], 4, 0) / 2, 0, 1) * 255).round().astype('u1').T.tobytes(); hdr.append(h); buf.append(b); ile += len(b)
blob = b''.join(buf); pak = zlib.compress(blob, 9); json.dump([base64.b64encode(pak).decode()], open(A / 'street-mesh.json', 'w'))
i2 = np.arange(0, N, 2); trs = dict(d=float(S[2]), len=float(S[-1]), x=P[i2, 0].round(3).tolist(), y=H[i2].round(3).tolist(), z=(-P[i2, 1]).round(3).tolist(), k=K[i2].round(4).tolist(), hw=HW[i2].round(3).tolist(), sbu=float(SBU), sm=float(SM))
BL = unary_union([b for b in BUD if b.area > 40])
def szer(s):
    """odległość do pierzei po obu stronach, do korekty perspektywy w odbiciach"""
    i = idx(s); r = []
    for z in (-1, 1): l = LineString([rog(i, 0)[:2], (P[i][0] + z * T[i][1] * 45, P[i][1] - z * T[i][0] * 45)]); d = l.intersection(BL); r.append(45 if d.is_empty else Point(rog(i, 0)[:2]).distance(d))
    return [round(max(5, v), 1) for v in r]
son = [dict(w=szer(s), s=round(s, 2), p=[round(v, 3) for v in (lambda q_: (q_[0], q_[2] + 1.6, -q_[1]))(tr.pt(s))]) for s in SO]
json.dump(dict(parts=hdr, trasa=trs, sondy=son, zebry=[round(v, 1) for v in ZEBRY]), open(A / 'street.json', 'w')); print('siatka', len(blob) // 1024, 'KB, po spakowaniu', len(pak) // 1024, 'KB, części', len(hdr), flush=True)
# --- teren do jazdy swobodnej: wysokości co 2 m i maska co 1 m (1 = dom, 2 = woda, 3 = poza mapą) ---
tx0, ty0, tx1, ty1 = [int(math.floor(v / 2) * 2) for v in OBSZ.bounds]; TX, TY = np.meshgrid(np.arange(tx0, tx1 + 1, 2.), np.arange(ty0, ty1 + 1, 2.)); GL = sbox(xp, 224, xk + 2, 242)
th = np.concatenate([g(a, b) for a, b in zip(TX, TY)]).reshape(TX.shape); th = np.where(shapely.contains_xy(GL.buffer(2), TX, TY), MZ, th); hw_ = 2 * (th.shape[1] - 1), 2 * (th.shape[0] - 1); MX, MY = np.meshgrid(np.arange(hw_[0]) + tx0 + .5, np.arange(hw_[1]) + ty0 + .5)
wj_ = lambda G_: shapely.contains_xy(G_, MX, MY); jez = unary_union([OS.buffer(1.2), KOR, GL.buffer(-.4)]); ms_ = np.where(wj_(OBSZ.buffer(-4)), 0, 3); ms_ = np.where(wj_(tr.WODA.buffer(.5)) & ~wj_(jez), 2, ms_); ms_ = np.where(wj_(unary_union([b.buffer(.3) for b in BUD if b.distance(OS) < 80])) & ~wj_(OS.buffer(2)), 1, ms_).astype('u1')
v_ = np.round((th + 5) * 200).astype('<u2'); v_ = np.diff(v_, axis=1, prepend=np.zeros((len(v_), 1), '<u2')).astype('<u2'); v_ = np.frombuffer(v_.tobytes(), 'u1').reshape(-1, 2).T
json.dump([base64.b64encode(zlib.compress(v_.tobytes() + ms_.tobytes(), 9)).decode()], open(A / 'teren.json', 'w')); S_J = json.load(open(A / 'street.json')); S_J['teren'] = dict(x=tx0, y=ty0, nx=th.shape[1], ny=th.shape[0]); json.dump(S_J, open(A / 'street.json', 'w')); print('teren do jazdy', th.shape, (A / 'teren.json').stat().st_size // 1024, 'KB', np.bincount(ms_.ravel()))
if '--geom' in sys.argv: sys.exit()
# ================= wypalanie =================
for o in sc.objects: o.select_set(o == ob)
bpy.context.view_layer.objects.active = ob; cy.samples = SPP; sc.render.bake.margin = 2; t = time.time()
bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, margin=2, use_clear=True); print('bake', round(time.time() - t), 's', flush=True)
a = np.empty(LW * LH * 4, np.float32); img.pixels.foreach_get(a); a = a.reshape(LH, LW, 4)[..., :3]; np.save(WORK / 'lm.npy', a); print('lm p50/p95/p99/max', [round(float(np.percentile(a.max(-1), k)), 3) for k in (50, 95, 99, 100)])
# ================= sondy odbić =================
sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_depth = '16'
for k, s_ in enumerate(SO):
    x, y, z = tr.pt(s_); c = cam(y, x, z + 1.6, (x, y + 10, z + 1.6)); c.type = 'PANO'; c.panorama_type = 'EQUIRECTANGULAR'; c.clip_end = 1500; render(WORK / f'env{k}.exr', 512, 256, 8 if '--maly' in sys.argv else 48)
    im = bpy.data.images.load(str(WORK / f'env{k}.exr')); e = np.empty(512 * 256 * 4, np.float32); im.pixels.foreach_get(e); np.save(WORK / f'env{k}.npy', e.reshape(256, 512, 4)[..., :3])
