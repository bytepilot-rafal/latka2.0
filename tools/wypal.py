"""Wspólny koniec generatora (wykonywany przez serock.py): pakowanie lightmapy, eksport siatek, wypalanie, sondy odbić."""
# ================= pakowanie lightmapy =================
LW = LH = 3072 if '--maly' in sys.argv else 4096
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
# --- światło liści: liczone wprost z lamp (bez lightmapy), z cieniem domów w rzucie z góry ---
ile_l = np.where(mi == MATS.index('lisc'))[0]
if len(ile_l):
    from scipy.spatial import cKDTree
    PC, PNn = co[ile_l].mean(1).astype(float), nrm[ile_l].reshape(len(ile_l), -1, 3)[:, 0].astype(float); PNn /= np.linalg.norm(PNn, axis=1, keepdims=True); E_ = np.array((.10, .10, .155)) * (.75 + .25 * PNn[:, 2:]) + np.array((.10, .124, .18)) * np.clip(PNn @ (np.array((.8, -.25, .62)) / 1.043), 0, 1)[:, None]
    dachy = shapely.STRtree([b.buffer(-.4) for b in BUD]); dr_ = cKDTree(PC)
    for l in LIGHTS:
        p, d, sx, sy, c, pw = l[:6]; c = np.array(c[:3], float); p = np.array(p, float); mc = float(c.max()); c = c / mc; zas_ = 9 if pw < 300 else 30; k = np.array(dr_.query_ball_point(p, zas_), int)
        if not len(k): continue
        v = p - PC[k]; r2 = (v ** 2).sum(1) + .35; w = v / np.sqrt(r2)[:, None]
        if len(k): cieni = np.zeros(len(k), bool); a_, _ = dachy.query(shapely.linestrings(np.stack([PC[k, :2], np.broadcast_to(p[:2], (len(k), 2))], 1)), predicate='intersects'); cieni[a_] = True
        e = pw * .6 * (mc ** .35 if d is not None and len(l) == 6 else 1); f = e / (4 * math.pi ** 2 * r2) if d is None else e / (math.pi ** 2 * r2) * np.clip(-(w @ (np.array(d, float) / np.linalg.norm(d))), 0, 1)
        E_[k] += (f * (.32 + .68 * np.clip((w * PNn[k]).sum(1), 0, 1)) * np.where(cieni, .12, 1) * np.clip(1.15 - np.sqrt(r2) / zas_, 0, 1))[:, None] * c
    col_e = col.copy(); col_e[ile_l, :3] = np.sqrt(np.clip(col[ile_l, :3] * E_, 0, 4)); print('liście', len(ile_l), 'światło p50/p95', np.percentile(E_.max(1), (50, 95)).round(2), flush=True)
else: col_e = col
if ZASLONY:      # bryły zastępcze aut i łódek: cień na ziemi i obecność w odbiciach
    zm = bpy.data.meshes.new('zaslony'); zm.from_pydata([p for k in ZASLONY for p in k[1]], [], [tuple(range(i * 4, i * 4 + 4)) for i in range(len(ZASLONY))]); zc = zm.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); zc.data.foreach_set('color', np.repeat(np.array([(*[min(v, 1) for v in k[4][:3]], 1) if k[0] != 'glass' else (.02, .02, .03, 1) for k in ZASLONY], np.float32), 4, 0).reshape(-1)); zo = bpy.data.objects.new('zaslony', zm); sc.collection.objects.link(zo); zt = bpy.data.materials.new('zaslony'); zt.use_nodes = True; zb = zt.node_tree.nodes['Principled BSDF']; zv = zt.node_tree.nodes.new('ShaderNodeVertexColor'); zv.layer_name = 'Col'; zt.node_tree.links.new(zv.outputs[0], zb.inputs['Base Color']); zb.inputs['Roughness'].default_value = .25; zm.materials.append(zt)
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
    elif n == 'lisc':      # w wypalaniu liście tylko rzucają ażurowy cień i widać je w odbiciach
        tx = NW('ShaderNodeTexImage'); tx.image = bpy.data.images.load(str(A / 'lisc.webp')); mp = NW('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, -1, 1); mp.inputs['Location'].default_value = (0, 1, 0); L(uvn.outputs[0], mp.inputs[0]); L(mp.outputs[0], tx.inputs[0])
        df = NW('ShaderNodeBsdfDiffuse'); L(vc.outputs[0], df.inputs[0]); tr_ = NW('ShaderNodeBsdfTransparent'); ms = NW('ShaderNodeMixShader'); L(tx.outputs[1], ms.inputs[0]); L(tr_.outputs[0], ms.inputs[1]); L(df.outputs[0], ms.inputs[2]); L(ms.outputs[0], o.inputs[0])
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
IDD = np.zeros(nq, int)      # numer ruchomej części: 1 = kładka z trapami, dalej płoty, znaki i latarnie
OBJ_ = [d_ for d_ in DYN if d_['t'] != 'most']
_nr = {id(d_): k_ + 2 for k_, d_ in enumerate(OBJ_)}
for d_ in sorted(DYN, key=lambda d_: d_['od'] - d_['do']): IDD[d_['od']:d_['do']] = _nr.get(id(d_), 1)      # od najdłuższych: poręcze trapów nadpisują kładkę
KOM = 48; cel = np.floor(CEN[:, :2] / KOM).astype(int)
for i, n in enumerate(MATS):
    grupy = {}
    for k in np.where(mi == i)[0]: grupy.setdefault((0, 0) if n in ('tower', 'water') else ('m',) if IDD[k] == 1 else ('d', *(cel[OBJ_[IDD[k] - 2]['od']] // 2)) if IDD[k] else tuple(cel[k]), []).append(k)
    for c, k in grupy.items():
        k = np.array(k); k = k[np.argsort(IDD[k], kind='stable')] if IDD[k[0]] else k[np.lexsort((CEN[k, 0] // 6, CEN[k, 1] // 6))] if n not in ('tower',) else k
        for a in range(0, len(k), 16000):
            kk = k[a:a + 16000]; f = lambda A_: A_[kk].reshape(len(kk) * 4, -1).astype(float); PP = f(co)[:, [0, 2, 1]] * [1, 1, -1]; NN = f(nrm)[:, [0, 2, 1]] * [1, 1, -1]
            h = dict(mat=n, quads=len(kk), off=ile); b = b''
            if IDD[kk[0]]: u_, c_ = np.unique(IDD[kk], return_counts=True); h['dyn'] = [[int(p_), int(q_)] for p_, q_ in zip(u_, c_)]
            for nm, arr in (('p', PP), ('u', f(uv0) - np.floor(f(uv0).min(0)) if n in LIT else f(uv0)), ('l', f(uv1)), ('r', f(R3))): lo, sk, by = u16(arr); h[nm] = [lo, sk]; b += by
            b += (np.clip(NN, -1, 1) * 127).round().astype('i1').T.tobytes() + (np.clip(np.repeat(col_e[kk], 4, 0) / 2, 0, 1) * 255).round().astype('u1').T.tobytes(); hdr.append(h); buf.append(b); ile += len(b)
blob = b''.join(buf); pak = zlib.compress(blob, 9); json.dump([base64.b64encode(pak).decode()], open(A / 'street-mesh.json', 'w'))
i2 = np.arange(0, N, 2); trs = dict(d=float(S[2]), len=float(S[-1]), x=P[i2, 0].round(3).tolist(), y=H[i2].round(3).tolist(), z=(-P[i2, 1]).round(3).tolist(), k=K[i2].round(4).tolist(), hw=HW[i2].round(3).tolist(), sbu=float(SBU), sm=float(SM), molo=[WX0, WX1, round(YD, 2), round(YN, 2)])
BL = unary_union([b for b in BUD if b.area > 40])
def szer(s):
    """odległość do pierzei po obu stronach, do korekty perspektywy w odbiciach"""
    i = idx(s); r = []
    for z in (-1, 1): l = LineString([rog(i, 0)[:2], (P[i][0] + z * T[i][1] * 45, P[i][1] - z * T[i][0] * 45)]); d = l.intersection(BL); r.append(45 if d.is_empty else Point(rog(i, 0)[:2]).distance(d))
    return [round(max(5, v), 1) for v in r]
son = [dict(w=szer(s), s=round(s, 2), p=[round(v, 3) for v in (lambda q_: (q_[0], q_[2] + 1.6, -q_[1]))(tr.pt(s))]) for s in SO]
json.dump(dict(parts=hdr, trasa=trs, sondy=son, zebry=[round(v, 1) for v in ZEBRY]), open(A / 'street.json', 'w')); print('siatka', len(blob) // 1024, 'KB, po spakowaniu', len(pak) // 1024, 'KB, części', len(hdr), flush=True)
# --- teren do jazdy swobodnej: wysokości co 2 m i maska co 1 m (1 = dom, 2 = woda, 3 = poza mapą) ---
tx0, ty0, tx1, ty1 = [int(math.floor(v / 2) * 2) for v in OBSZ.bounds]; TX, TY = np.meshgrid(np.arange(tx0, tx1 + 1, 2.), np.arange(ty0, ty1 + 1, 2.))
th = np.concatenate([g(a, b) for a, b in zip(TX, TY)]).reshape(TX.shape)
for d_, f_ in [DECKI[k] for k in (0, 1, 5, 6, 3, 2, 4)]: m_ = shapely.contains_xy(d_.buffer(2.05, join_style='mitre'), TX, TY) & ((TX >= d_.bounds[0] - .01) | (d_.bounds[0] > 300)); th = np.where(m_, f_(TX, TY), th)
for d_, f_ in DECKI[::-1]: m_ = shapely.contains_xy(d_.buffer(.05), TX, TY); th = np.where(m_, f_(TX, TY), th)
POK = unary_union([d_ for d_, _ in DECKI]); BOK = POK.buffer(1.2, join_style='mitre').difference(POK).difference(sbox(280, 180, 287.6, 200)).difference(sbox(280, 220, 286.3, 245)); hw_ = 2 * (th.shape[1] - 1), 2 * (th.shape[0] - 1); MX, MY = np.meshgrid(np.arange(hw_[0]) + tx0 + .5, np.arange(hw_[1]) + ty0 + .5)
wj_ = lambda G_: shapely.contains_xy(G_, MX, MY); jez = unary_union([OS.buffer(1.2), KOR, POK]); ms_ = np.where(wj_(OBSZ.buffer(-4)), 0, 3); ms_ = np.where(wj_(tr.WODA.buffer(.5)) & ~wj_(jez), 2, ms_); ms_ = np.where(wj_(BOK), 2, ms_); POM_ = wj_(POK); ms_ = np.where(wj_(unary_union([b.buffer(.3) for b in BUD if b.distance(OS) < 80])) & ~wj_(OS.buffer(2)), 1, ms_).astype('u1')
v_ = np.round((np.maximum(th, -3) + 5) * 200).astype('<u2'); v_ = np.diff(v_, axis=1, prepend=np.zeros((len(v_), 1), '<u2')).astype('<u2'); v_ = np.frombuffer(v_.tobytes(), 'u1').reshape(-1, 2).T
# rodzaj nawierzchni w górnych bitach maski (1 asfalt, 2 płyty, 3 bruk, 4 deski, 5 trawa, 6 piasek): z tego liczy się przyczepność i drgania
from PIL import Image, ImageDraw
GR = np.array([MATS.index(n) for n in ('asphalt', 'paving', 'cobble', 'deck', 'grass', 'plaster')]); wz_ = nrm.reshape(nq, -1, 3)[:, 0, 2] > .8; kn = np.where(wz_ & np.isin(mi, GR))[0]; cz_ = co[kn].mean(1); gg = g(cz_[:, 0].astype(float), cz_[:, 1].astype(float)); kn = kn[(cz_[:, 2] > gg - .3) & (cz_[:, 2] < np.maximum(gg, .2) + 1.3)]; im_ = Image.new('L', hw_, 5); dr = ImageDraw.Draw(im_)
for k in kn[np.argsort(co[kn].mean(1)[:, 2])]:
    n_ = MATS[mi[k]]; wart = {'asphalt': 1, 'paving': 2, 'cobble': 3, 'deck': 4, 'grass': 5, 'plaster': 6 if col[k, 0] > 1.3 * col[k, 2] else 2}[n_]; dr.polygon([(float(p[0]) - tx0 - .5, float(p[1]) - ty0 - .5) for p in co[k]], fill=wart)
nw_ = np.array(im_); print('nawierzchnie', np.bincount(nw_.ravel())); ms_ = (ms_ | (nw_ << 4) | np.where(POM_, 8, 0)).astype('u1')      # 8 = pomost; jego barierki są osobnymi częściami i dają się wyłamać
# --- mapa zderzeń co 25 cm: wszystko, co stoi na wysokości od 28 cm do 1,2 m nad ziemią, prócz ruchomych części ---
from scipy.ndimage import map_coordinates, binary_dilation
zd_ = np.zeros((hw_[1] * 4, hw_[0] * 4), bool); kz = np.where((IDD == 0) & ~((mi == MATS.index('grass')) & shapely.contains_xy(tr.WODA.buffer(5), CEN[:, 0], CEN[:, 1])) & ~np.isin(mi, [MATS.index(n) for n in ('lisc', 'glow', 'sign', 'tower', 'water')]) & (co[..., 2].max(1) > -1) & (CEN[:, 0] > tx0) & (CEN[:, 0] < tx1) & (CEN[:, 1] > ty0) & (CEN[:, 1] < ty1))[0]
h_ = map_coordinates(th, [(CEN[kz, 1] - ty0) / 2, (CEN[kz, 0] - tx0) / 2], order=1); kz = kz[(co[kz, :, 2].min(1) < h_ + 2.2) & (co[kz, :, 2].max(1) > h_ - .6)]; dl_ = np.maximum(np.linalg.norm(co[kz, 1] - co[kz, 0], axis=1), np.linalg.norm(co[kz, 2] - co[kz, 3], axis=1)); wy_ = np.maximum(np.linalg.norm(co[kz, 3] - co[kz, 0], axis=1), np.linalg.norm(co[kz, 2] - co[kz, 1], axis=1))
for kl_ in sorted({(a_, b_) for a_ in (2, 4, 9, 24, 80) for b_ in (2, 4, 9, 24, 80)}):
    ka = lambda v_: np.array([2, 4, 9, 24, 80])[np.searchsorted([.2, .5, 1.3, 3.6], v_)]; w_ = kz[(ka(dl_) == kl_[0]) & (ka(wy_) == kl_[1])]
    for a_ in range(0, len(w_), 20000):
        c_ = co[w_[a_:a_ + 20000]]; u_, v2 = np.meshgrid(np.linspace(0, 1, kl_[0]), np.linspace(0, 1, kl_[1])); u_, v2 = u_.ravel()[None, :, None], v2.ravel()[None, :, None]; pk_ = ((c_[:, None, 0] * (1 - u_) + c_[:, None, 1] * u_) * (1 - v2) + (c_[:, None, 3] * (1 - u_) + c_[:, None, 2] * u_) * v2).reshape(-1, 3)
        pk_ = pk_[(pk_[:, 0] > tx0) & (pk_[:, 0] < tx0 + hw_[0] - .01) & (pk_[:, 1] > ty0) & (pk_[:, 1] < ty0 + hw_[1] - .01)]
        if not len(pk_): continue
        hg = map_coordinates(th, [(pk_[:, 1] - ty0) / 2, (pk_[:, 0] - tx0) / 2], order=1); m_ = (pk_[:, 2] > hg + .28) & (pk_[:, 2] < hg + 1.2); pk_, hg = pk_[m_], hg[m_]
        if not len(pk_): continue
        kl2, od_ = np.unique(np.floor(pk_[:, :2] * 2).astype(int), axis=0, return_inverse=True); hg2 = np.concatenate([g(k2[:, 0] / 2 + .25, k2[:, 1] / 2 + .25) for k2 in np.array_split(kl2, len(kl2) // 5000 + 1)])[od_.ravel()]; pk_ = pk_[(pk_[:, 2] > np.maximum(hg, hg2) + .28) & (pk_[:, 2] < hg + 1.2)]; zd_[((pk_[:, 1] - ty0) * 4).astype(int), ((pk_[:, 0] - tx0) * 4).astype(int)] = True
ZX, ZY_ = np.meshgrid(np.arange(hw_[0] * 4) / 4 + tx0 + .125, np.arange(hw_[1] * 4) / 4 + ty0 + .125); zd_ &= ~shapely.contains_xy(OS.buffer(.2), ZX, ZY_); zd_ &= ~shapely.contains_xy(POK.buffer(.3), ZX, ZY_); print('zderzenia: komórek', int(zd_.sum())); zb_ = np.packbits(zd_, axis=1, bitorder='little')
json.dump([base64.b64encode(zlib.compress(v_.tobytes() + ms_.tobytes() + zb_.tobytes(), 9)).decode()], open(A / 'teren.json', 'w')); S_J = json.load(open(A / 'street.json')); S_J['teren'] = dict(x=tx0, y=ty0, nx=th.shape[1], ny=th.shape[0]); gr_ = lambda p_: [round(float(p_[0]), 3), round(float(p_[2]), 3), round(-float(p_[1]), 3)]; S_J['dyn'] = [dict(t=d_['t'], a=gr_(d_['a']), b=gr_(d_['b']), h=round(d_['h'], 2), w=d_['w'], **(dict(sw=gr_(d_['sw'])) if 'sw' in d_ else {}), **{k_: d_[k_] for k_ in ('g', 'k', 'z', 'm') if d_.get(k_)}) for d_ in OBJ_]; S_J['tkaniny'] = TKANINY; S_J['fontanna'] = FONT; print('ruchome', len(OBJ_), 'tkaniny', len(TKANINY)); exec(open(Path(__file__).parent / 'zycie.py').read()); json.dump(S_J, open(A / 'street.json', 'w')); print('teren do jazdy', th.shape, (A / 'teren.json').stat().st_size // 1024, 'KB', np.bincount(ms_.ravel()))
if '--geom' in sys.argv:
    np.savez(WORK / 'geom.npz', co=co, mi=mi, idd=IDD, col=col); sys.exit()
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
