"""Koniec generatora sektora Pogodna (wykonywany przez pogodna.py): lightmapa, eksport siatek i terenu, wypalanie, sondy odbić.
Wariant wypal.py: osobna lightmapa, gęstość zależna od odległości od domu nr 5, dachówki biorą światło z ukrytej połaci (HOST)."""
LW = LH = arg('--lw', 4096); _g = globals(); NAZWA = _g.get('NAZWA', 'pogodna')      # nowe sektory (sektor.py) ustawiają NAZWA, WODA, OBSZ, NAWY, SO, MAPA i META przed tym plikiem
CEN = np.array([np.mean(k[1], 0) for k in Q]); GOSC = np.array([isinstance(k[6], tuple) for k in Q]); _c = shapely.points(CEN[:, 0], CEN[:, 1]); DT = shapely.distance(SP5, _c); D2 = shapely.distance(TRASA, _c); SKALA = np.clip(14 / (DT + 2.5), .10, 1.25) * np.clip(16 / (D2 + 6), .25, 1); SKALA[np.array([i in HOST for i in range(len(Q))])] = .8
def pack(density):
    it = []
    for i, k in enumerate(Q):
        if k[0] in LIT and not GOSC[i]:
            w, h = ln(sub(k[1][1], k[1][0])), ln(sub(k[1][3], k[1][0])); w = max(w, ln(sub(k[1][2], k[1][3]))); f = density * k[6] * SKALA[i]; it.append((max(2, round(h * f) + 1), max(2, round(w * f) + 1), i))
    out = {}; x = y = 1; rh = 0
    for h, w, i in sorted(it, key=lambda t: (-max(t[0], t[1]), t[2])):
        w, h = min(w, 1000), min(h, 1000); o = 1 if max(w, h) <= 3 else 2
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
    elif not GOSC[i]: uv1[i] = k[5]
for i in np.where(GOSC)[0]:      # dachówka czyta światło z połaci, na której leży
    _, h_, st, od = Q[i][6]; x, y, w, h = best[h_]; uv1[i] = [((x + .5 + (w - 1) * ((1 - s_) if od else s_)) / LW, (y + .5 + (h - 1) * t_) / LH) for s_, t_ in st]
WB = ~GOSC; nb = int(WB.sum()); me = bpy.data.meshes.new('ulica'); me.from_pydata(co[WB].reshape(-1, 3).tolist(), [], [tuple(range(i * 4, i * 4 + 4)) for i in range(nb)])
for n, u in (('uv0', uv0), ('lm', uv1)): l = me.uv_layers.new(name=n); l.data.foreach_set('uv', u[WB].reshape(-1))
# --- światło liści: liczone wprost z lamp (bez lightmapy), z cieniem domów w rzucie z góry ---
ile_l = np.where(np.isin(mi, [MATS.index('lisc'), MATS.index('krzew')]))[0]
if len(ile_l):
    from scipy.spatial import cKDTree
    PC, PNn = co[ile_l].mean(1).astype(float), nrm[ile_l].reshape(len(ile_l), -1, 3)[:, 0].astype(float); PNn /= np.linalg.norm(PNn, axis=1, keepdims=True); E_ = np.array((.10, .10, .155)) * (.75 + .25 * PNn[:, 2:]) + np.array((.10, .124, .18)) * np.clip(PNn @ (np.array((.8, -.25, .62)) / 1.043), 0, 1)[:, None]
    dachy = shapely.STRtree([b_.buffer(-.4) for b_ in BUD]); dr_ = cKDTree(PC)
    for l in LIGHTS:
        p, d, sx, sy, c, pw = l[:6]; c = np.array(c[:3], float); p = np.array(p, float); mc = float(c.max()); c = c / mc; zas_ = 9 if pw < 300 else 30; k = np.array(dr_.query_ball_point(p, zas_), int)
        if not len(k): continue
        v = p - PC[k]; r2 = (v ** 2).sum(1) + .35; w = v / np.sqrt(r2)[:, None]
        if len(k): cieni = np.zeros(len(k), bool); a_, _ = dachy.query(shapely.linestrings(np.stack([PC[k, :2], np.broadcast_to(p[:2], (len(k), 2))], 1)), predicate='intersects'); cieni[a_] = True
        e = pw * .6 * (mc ** .35 if d is not None and len(l) == 6 else 1); f = e / (4 * math.pi ** 2 * r2) if d is None else e / (math.pi ** 2 * r2) * np.clip(-(w @ (np.array(d, float) / np.linalg.norm(d))), 0, 1)
        E_[k] += (f * (.32 + .68 * np.clip((w * PNn[k]).sum(1), 0, 1)) * np.where(cieni, .12, 1) * np.clip(1.15 - np.sqrt(r2) / zas_, 0, 1))[:, None] * c
    m_ = E_.max(1, keepdims=True); E_ = E_ / (1 + m_ / 2.2)      # liście tuż przy latarni nie mogą świecić
    col_e = col.copy(); col_e[ile_l, :3] = np.sqrt(np.clip(col[ile_l, :3] * E_, 0, 4)); print('liście', len(ile_l), 'światło p50/p95', np.percentile(E_.max(1), (50, 95)).round(2), flush=True)
else: col_e = col
if ZASLONY:      # bryły zastępcze aut i łódek: cień na ziemi i obecność w odbiciach
    zm = bpy.data.meshes.new('zaslony'); zm.from_pydata([p for k in ZASLONY for p in k[1]], [], [tuple(range(i * 4, i * 4 + 4)) for i in range(len(ZASLONY))]); zc = zm.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); zc.data.foreach_set('color', np.repeat(np.array([(*[min(v, 1) for v in k[4][:3]], 1) if k[0] != 'glass' else (.02, .02, .03, 1) for k in ZASLONY], np.float32), 4, 0).reshape(-1)); zo = bpy.data.objects.new('zaslony', zm); sc.collection.objects.link(zo); zt = bpy.data.materials.new('zaslony'); zt.use_nodes = True; zb = zt.node_tree.nodes['Principled BSDF']; zv = zt.node_tree.nodes.new('ShaderNodeVertexColor'); zv.layer_name = 'Col'; zt.node_tree.links.new(zv.outputs[0], zb.inputs['Base Color']); zb.inputs['Roughness'].default_value = .25; zm.materials.append(zt)
ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); ca.data.foreach_set('color', np.repeat(col[WB], 4, 0).reshape(-1)); me.polygons.foreach_set('material_index', mi[WB])
ob = bpy.data.objects.new('ulica', me); sc.collection.objects.link(ob); me.uv_layers.active = me.uv_layers['lm']
img = bpy.data.images.new('lm', LW, LH, float_buffer=True, alpha=False)
def nodes(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o = t.nodes.new('ShaderNodeOutputMaterial'); return m, t, o
for n in MATS:
    m, t, o = nodes(n); NW, L = t.nodes.new, t.links.new; vc = NW('ShaderNodeVertexColor'); vc.layer_name = 'Col'; uvn = NW('ShaderNodeUVMap'); uvn.uv_map = 'uv0'
    if n in LIT:
        bs = NW('ShaderNodeBsdfPrincipled'); tx = NW('ShaderNodeTexImage'); tx.image = bpy.data.images.load(str(WORK / 'znak_c.png' if n == 'znak' else A / f'{dict(piach="paving", plot="metal", brama="metal", tynk="plaster").get(n, n)}_c.webp')); L(uvn.outputs[0], tx.inputs[0])
        mx = NW('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; L(tx.outputs[0], mx.inputs[6]); L(vc.outputs[0], mx.inputs[7]); L(mx.outputs[2], bs.inputs['Base Color'])
        bs.inputs['Roughness'].default_value = .16 if n in ('asphalt', 'paving', 'deck', 'cobble') else .55; L(bs.outputs[0], o.inputs[0]); lm = NW('ShaderNodeTexImage'); lm.image = img; t.nodes.active = lm
    elif n in ('lisc', 'krzew'):      # w wypalaniu liście tylko rzucają ażurowy cień i widać je w odbiciach
        tx = NW('ShaderNodeTexImage'); tx.image = bpy.data.images.load(str(A / 'pogodna-liscie.webp')); mp = NW('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, -1, 1); mp.inputs['Location'].default_value = (0, 1, 0); L(uvn.outputs[0], mp.inputs[0]); L(mp.outputs[0], tx.inputs[0])
        df = NW('ShaderNodeBsdfDiffuse'); L(vc.outputs[0], df.inputs[0]); tr_ = NW('ShaderNodeBsdfTransparent'); ms = NW('ShaderNodeMixShader'); L(tx.outputs[1], ms.inputs[0]); L(tr_.outputs[0], ms.inputs[1]); L(df.outputs[0], ms.inputs[2]); L(ms.outputs[0], o.inputs[0])
    elif n == 'szyba': tr_ = NW('ShaderNodeBsdfTransparent'); tr_.inputs[0].default_value = (.90, .92, .91, 1); L(tr_.outputs[0], o.inputs[0])      # przezroczysta tafla: światło przechodzi na obie strony
    else:
        em = NW('ShaderNodeEmission'); L(em.outputs[0], o.inputs[0])
        if n in ('sign', 'obraz'): tx = NW('ShaderNodeTexImage'); tx.image = bpy.data.images.load(str(WORK / 'znak_c.png')); mp = NW('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, -1, 1); mp.inputs['Location'].default_value = (0, 1, 0); L(uvn.outputs[0], mp.inputs[0]); L(mp.outputs[0], tx.inputs[0]); L(tx.outputs[0], em.inputs[0]); em.inputs[1].default_value = 1.4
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
dl_ = TRASA.length; SO = _g.get('SO') or [5, 110, 230, 350, 470, 590, 720, 850, 980, 1100, 1210, 1290, 1318, 1345, 1370, 1395, 1415, 1435, 1452, 1470, 1500, dl_ - 5]; SO = [min(s, dl_ - 5 - (21 - k) * .5) for k, s in enumerate(SO)]
_, ni = None, shapely.line_locate_point(TRASA, shapely.points(co[..., 0].ravel(), co[..., 1].ravel())); R3 = np.stack([ni, np.full(nq * 4, 50.), g(co[..., 0].ravel(), co[..., 1].ravel())], -1).reshape(nq, 4, 3); R3[mi == MATS.index('plot'), :, :2] = co[mi == MATS.index('plot')][..., :2]; R3[list(PODST)] = np.array(list(PODST.values()))[:, None]; hdr, buf, ile = [], [], 0
if 'STREFY' in _g:      # cała strefa bierze odbicia z tej samej sondy: rzut na trasę przeskakiwał między sąsiednimi kawałkami gruntu
    gie_ = (mi == MATS.index('plot')) | np.isin(np.arange(nq), list(PODST))      # rośliny i płoty trzymają tu podstawę, wokół której się uginają
    for P_, s_ in _g['STREFY']: R3[shapely.contains_xy(P_, CEN[:, 0], CEN[:, 1]) & ~gie_, :, 0] = s_
if 'odl_osi' in _g: I_ = mi == MATS.index('piach'); R3[I_, :, 1] = _g['odl_osi'](co[I_][..., :2].astype(float))
def u16(a):
    lo = a.min(0); sk = np.maximum(a.max(0) - lo, 1e-6) / 65535; v = np.round((a - lo) / sk).astype('<u2'); d = np.diff(v, axis=0, prepend=np.zeros((1, v.shape[1]), '<u2')).astype('<u2'); b = d.T.copy().view('u1').reshape(v.shape[1], -1, 2); return [round(float(x), 7) for x in lo], [float('%.7g' % x) for x in sk], b.transpose(0, 2, 1).tobytes()
KOM = 60; cel = np.floor(CEN[:, :2] / KOM).astype(int); WYD = np.array([i not in HOST for i in range(nq)])
_ob, _in = _g.get('OBJ', {}), _g.get('INNE', {}); NAZ = np.array([_in.get(i) or MATS[mi[i]] for i in range(nq)])      # rzeczy ruszane osobno mają własne części, a rośliny uginane inny materiał
for n in [*MATS, *sorted(set(NAZ) - set(MATS))]:
    grupy = {}
    for k in np.where((NAZ == n) & WYD)[0]: grupy.setdefault((_ob.get(k, ''), *(tuple(cel[k]) if k not in _ob else ())), []).append(k)
    for c, k in grupy.items():
        k = np.array(k); k = k[np.lexsort((CEN[k, 0] // 4, CEN[k, 1] // 4))]
        for a in range(0, len(k), 16000):
            kk = k[a:a + 16000]; f = lambda A_: A_[kk].reshape(len(kk) * 4, -1).astype(float); PP = f(co)[:, [0, 2, 1]] * [1, 1, -1]; NN = f(nrm)[:, [0, 2, 1]] * [1, 1, -1]; h = dict(mat=n, quads=len(kk), off=ile, **(dict(o=c[0]) if c[0] else {})); b = b''
            for nm, arr in (('p', PP), ('u', f(uv0) - (np.floor(f(uv0).min(0)) if n in LIT and n != 'znak' else 0)), ('l', f(uv1)), ('r', f(R3))): lo, sk, by = u16(arr); h[nm] = [lo, sk]; b += by
            b += (np.clip(NN, -1, 1) * 127).round().astype('i1').T.tobytes() + (np.clip(np.repeat(col_e[kk], 4, 0) / 2, 0, 1) * 255).round().astype('u1').T.tobytes(); hdr.append(h); buf.append(b); ile += len(b)
blob = b''.join(buf); pak = zlib.compress(blob, 9); json.dump([base64.b64encode(pak).decode()], open(A / f'{NAZWA}-siatka.json', 'w')); print('siatka', nq, len(blob) // 1024, 'KB, po spakowaniu', len(pak) // 1024, 'KB, części', len(hdr), flush=True)
def sonda_(s):
    a, b = TRASA.interpolate(max(0, s - 1)), TRASA.interpolate(min(dl_, s + 1)); d = math.hypot(b.x - a.x, b.y - a.y); c = TRASA.interpolate(s); w = _g['SZER'](s) if 'SZER' in _g else 13 if s < 1290 else 9; return dict(s=round(s, 2), p=[round(c.x, 3), round(g1(c.x, c.y) + 1.6, 3), round(-c.y, 3)], f=[round((b.x - a.x) / d, 4), round((a.y - b.y) / d, 4)], w=[w, w])
# --- teren: wysokości co 2 m, maska co 1 m, zderzenia co 25 cm (układ jak w teren.json) ---
tx0, tx1, ty0, ty1 = *XG, *YG; TX, TY = np.meshgrid(np.arange(tx0, tx1 + 1, 2.), np.arange(ty0, ty1 + 1, 2.)); th = g(TX.ravel(), TY.ravel()).reshape(TX.shape); hw_ = 2 * (th.shape[1] - 1), 2 * (th.shape[0] - 1); MX, MY = np.meshgrid(np.arange(hw_[0]) + tx0 + .5, np.arange(hw_[1]) + ty0 + .5); wj_ = lambda G_: shapely.contains_xy(G_, MX, MY)
if 'OBSZ' not in _g: OBSZ = unary_union([PUL.l.intersection(sbox(-300, 18, 0, 1150)).buffer(20), LIS.l.buffer(13), sbox(-455, 1130, -185, 1410)]).intersection(sbox(-476, 18, -131, 1420)).union(sbox(-132, 25.5, -119, 37.5))
ms_ = np.where(wj_(OBSZ), 0, 3); ms_ = np.where(wj_(WODA), 2, ms_) if 'WODA' in _g else ms_; ms_ = np.where(wj_(unary_union([b_.buffer(.2) for b_ in BUD])), 1, ms_); ms_ = np.where(wj_(KOR_), 0, ms_).astype('u1'); v_ = np.round((th + 5) * 200).astype('<u2'); v_ = np.diff(v_, axis=1, prepend=np.zeros((len(v_), 1), '<u2')).astype('<u2'); v_ = np.frombuffer(v_.tobytes(), 'u1').reshape(-1, 2).T
nw_ = np.full(MX.shape, 5, 'u1'); NAWY = _g.get('NAWY') or [(KOLE.buffer(.2), 6), (SER, 2), (CHO, 2), (PODJ.union(KOR_), 2), (SZUTER, 1), (WLOT, 2), (BOCZNE.union(UTW), 1)]
for G_, k_ in NAWY: nw_[wj_(G_)] = k_
ms_ = ms_ | (nw_ << 4)
zd_ = np.zeros((hw_[1] * 4, hw_[0] * 4), bool); kz = np.where(WYD & ~np.isin(mi, [MATS.index(n) for n in ('lisc', 'krzew', 'glow', 'sign', 'tower', 'water', 'obraz', 'plot', 'brama')]) & (CEN[:, 0] > tx0) & (CEN[:, 0] < tx1) & (CEN[:, 1] > ty0) & (CEN[:, 1] < ty1))[0]; h_ = g(CEN[kz, 0], CEN[kz, 1]); kz = kz[(co[kz, :, 2].min(1) < h_ + 1.5) & (co[kz, :, 2].max(1) > h_ + .2)]
for a_ in range(0, len(kz), 4000):
    c_ = co[kz[a_:a_ + 4000]]; m = int(np.clip(np.ceil(max(np.linalg.norm(c_[:, 1] - c_[:, 0], axis=1).max(), np.linalg.norm(c_[:, 3] - c_[:, 0], axis=1).max()) / .2), 2, 60)); u_, v2 = np.meshgrid(np.linspace(0, 1, m), np.linspace(0, 1, m)); u_, v2 = u_.ravel()[None, :, None], v2.ravel()[None, :, None]
    for c2 in np.array_split(c_, max(1, len(c_) * m * m // 3000000 + 1)):
        pk_ = ((c2[:, None, 0] * (1 - u_) + c2[:, None, 1] * u_) * (1 - v2) + (c2[:, None, 3] * (1 - u_) + c2[:, None, 2] * u_) * v2).reshape(-1, 3); pk_ = pk_[(pk_[:, 0] > tx0) & (pk_[:, 0] < tx1 - .01) & (pk_[:, 1] > ty0) & (pk_[:, 1] < ty1 - .01)]; hg = g(pk_[:, 0], pk_[:, 1]); pk_ = pk_[(pk_[:, 2] > hg + .28) & (pk_[:, 2] < hg + 1.2)]; zd_[((pk_[:, 1] - ty0) * 4).astype(int), ((pk_[:, 0] - tx0) * 4).astype(int)] = True
ZX, ZY_ = np.meshgrid(np.arange(hw_[0] * 4) / 4 + tx0 + .125, np.arange(hw_[1] * 4) / 4 + ty0 + .125); zd_ &= ~shapely.contains_xy(_g['CZYSTE'] if 'CZYSTE' in _g else unary_union([UTW, SZUTER.buffer(-.3)]), ZX, ZY_); zb_ = np.packbits(zd_, axis=1, bitorder='little'); pt_ = zlib.compress(v_.tobytes() + ms_.tobytes() + zb_.tobytes(), 9); print('zderzenia', int(zd_.sum()), 'teren', len(pt_) // 1024, 'KB')
gr_ = lambda p_: [round(float(p_[0]), 3), round(float(p_[2]), 3), round(-float(p_[1]), 3)]; obw = lambda p_: [[round(x, 1), round(-y, 1)] for x, y in p_.exterior.coords[:-1]]
MAPA = _g.get('MAPA') or [-480, -20, -120, 1440]
if 'META' not in _g: sx_, sy_ = SAM['x'], SAM['y']; META = dict(kukurydza=[obw(p_) for p_ in getattr(KUK, 'geoms', [KUK]) if p_.area > 50], samolot=dict(x=sx_, y=round(g1(sx_, sy_) + .02, 3), z=-sy_, hd=round(SAM['hd'], 4)), miejsce=['Pogodna', [-324.5, 1252.2, round(math.radians(-72), 3)]], dom=[round(U5[0], 2), round(Z5, 3), round(-U5[1], 2)])
json.dump(dict(parts=hdr, teren=dict(x=tx0, y=ty0, nx=th.shape[1], ny=th.shape[0]), grunt=base64.b64encode(pt_).decode(), sondy=[sonda_(s) for s in SO], trasa=[[round(x, 2), round(-y, 2)] for x, y in TRASA.coords], flagi=[[gr_(a), gr_(b), s] for a, b, s in FLAGI], obiekty=[dict(o, p=gr_(o['p'])) for o in OBI], lampy=[[*gr_(l[0]), *[round(float(k) * l[5] * .0152, 2) for k in l[4][:3]]] for l in LIGHTS if l[5] >= 250], **META, mapka=MAPA), open(A / f'{NAZWA}.json', 'w'), separators=(',', ':')); print('json', (A / f'{NAZWA}.json').stat().st_size // 1024, 'KB')
if '--mapka' in sys.argv or '--geom' not in sys.argv: exec(open(Path(__file__).parent / ('pogodna_mapka.py' if NAZWA == 'pogodna' else 'sektor_mapka.py')).read())
if '--podglad' in sys.argv:      # szybkie obrazki z podanych miejsc: --podglad "x,y,h,lx,ly,lh,ogniskowa;..."
    sc.render.threads_mode = 'FIXED'; sc.render.threads = arg('--watki', 2); sc.view_settings.exposure = 1.6
    for k, v in enumerate(arg('--podglad', '').split(';')): x, y, h, lx, ly, lh, f_ = map(float, v.split(',')); cam(y, x, g1(x, y) + h, (lx, ly, g1(lx, ly) + lh), f_); render(WORK / f'pod{k}.png', 640, 360, 20)
if '--geom' in sys.argv: np.savez(WORK / 'geom.npz', co=co, mi=mi, wyd=WYD, col=col, n=nrm, uv=uv0); sys.exit()
# ================= wypalanie =================
import gc; Q.clear(); globals().update({k: None for k in ('co', 'CEN', 'kz', 'blob', 'pak', 'buf', 'b', 'ZX', 'ZY_', 'zd_', 'hdr') if k in globals()}); gc.collect()      # geometria siedzi już w Blenderze
sc.render.threads_mode = 'FIXED'; sc.render.threads = arg('--watki', 2)
for o in sc.objects: o.select_set(o == ob)
bpy.context.view_layer.objects.active = ob; cy.samples = SPP; sc.render.bake.margin = 2; t = time.time(); bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, margin=2, use_clear=True); print('bake', round(time.time() - t), 's', flush=True)
a = np.empty(LW * LH * 4, np.float32); img.pixels.foreach_get(a); a = a.reshape(LH, LW, 4)[..., :3]; np.save(WORK / 'lm.npy', a); print('lm p50/p95/p99/max', [round(float(np.percentile(a.max(-1), k)), 3) for k in (50, 95, 99, 100)], flush=True)
if '--bezsond' in sys.argv: sys.exit()
sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_depth = '16'
for k, s_ in enumerate(SO):
    c_ = TRASA.interpolate(s_); x, y, z = c_.x, c_.y, g1(c_.x, c_.y); c = cam(y, x, z + 1.6, (x, y + 10, z + 1.6)); c.type = 'PANO'; c.panorama_type = 'EQUIRECTANGULAR'; c.clip_end = 1500; render(WORK / f'env{k}.exr', 512, 256, 24)
    im = bpy.data.images.load(str(WORK / f'env{k}.exr')); e = np.empty(512 * 256 * 4, np.float32); im.pixels.foreach_get(e); np.save(WORK / f'env{k}.npy', e.reshape(256, 512, 4)[..., :3])
