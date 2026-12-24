"""Mieszkańcy ze szkieletem: ciała, twarze, włosy i ubrania z danych MakeHuman (CC0, paczka npm ara3d-data 1.4.0).
Każda osoba to jedna siatka w trzech poziomach szczegółu z wagami kości i jeden atlas (kolor + wypukłości).
Użycie: python ludzie.py <ara3d-data/package/assets> <web/assets> <roboczy> [numery osób po przecinku]
Z każdej osoby powstaje roboczy/lu<k>.npz i atlasy; złożenie wszystkich: ludzie.py ... sklej
"""
import sys, os, json, gzip, struct, zlib, base64
import numpy as np
from PIL import Image, ImageFilter
A, WY, ROB = sys.argv[1:4]
CO = sys.argv[4] if len(sys.argv) > 4 else ''
TY = dict(Uint32Array='<u4', Float32Array='<f4', Uint8Array='u1', Uint16Array='<u2')
def pack(p):
    b = gzip.decompress(open(f'{A}/{p}.pack', 'rb').read()); n = struct.unpack('<I', b[4:8])[0]; h = json.loads(b[8:8 + n]); o = (8 + n + 3) & ~3
    return h['meta'], {a['name']: np.frombuffer(b, TY[a['type']], a['length'], o + a['offset']) for a in h['arrays']}
# ---- osoby: płeć, wiek 0..1 (0 młody, 1 stary), mięśnie, waga, wzrost (-1..1), rysy, strój, buty, włosy, barwa włosów, skóra, oczy, brwi ----
W = 'macrodetails/'
OSOBY = [
  dict(n='lu1', p='male', w=.10, m=.35, t=0, h=-.05, rysy={'head/head-oval': .5, 'nose/nose-hump-incr': .4, 'chin/chin-width-incr': .3}, u='male_casualsuit04', b='shoes01', wl='short02', kw=(.30, .20, .13), sk='young_caucasian_male', o='brown', br='eyebrow001'),
  dict(n='lu2', p='female', w=.06, m=.1, t=-.2, h=.05, rysy={'head/head-oval': .6, 'mouth/mouth-upperlip-volume-incr': .4}, u='female_casualsuit02', b='shoes02', wl='ponytail01', kw=(.52, .36, .20), sk='young_caucasian_female', o='green', br='eyebrow010'),
  dict(n='lu3', p='male', w=.50, m=0, t=.55, h=0, rysy={'head/head-round': .6, 'nose/nose-volume-incr': .5, 'head/head-fat-incr': .4}, u='male_casualsuit05', b='shoes01', wl='short04', kw=(.20, .15, .11), sk='middleage_caucasian_male', o='grey', br='eyebrow006'),
  dict(n='lu4', p='female', w=.42, m=0, t=.25, h=-.1, rysy={'head/head-round': .3, 'nose/nose-scale-horiz-incr': .25}, u='female_casualsuit01', b='shoes02', wl='toigo_inverted_bob', kw=(.30, .17, .10), sk='middleage_caucasian_female', o='blue', br='eyebrow002'),
  dict(n='lu5', p='male', w=.88, m=-.3, t=.15, h=-.1, rysy={'nose/nose-hump-incr': .7, 'head/head-rectangular': .4}, u='male_casualsuit03', b='shoes01', wl='short01', kw=(.66, .64, .61), sk='old_caucasian_male', o='lightblue', br='eyebrow006'),
  dict(n='lu6', p='female', w=.86, m=-.3, t=.45, h=-.12, rysy={'head/head-round': .5, 'nose/nose-point-down': .4}, u='female_elegantsuit01', b='shoes02', wl='rehmanpolanski_hair_bun_brown', kw=(.74, .72, .69), sk='old_caucasian_female', o='brownlight', br='eyebrow002'),
  dict(n='lu7', p='male', w=.30, m=.1, t=.1, h=-.05, rysy={'head/head-rectangular': .5, 'chin/chin-prominent-incr': .4, 'nose/nose-scale-vert-incr': .3}, u='male_casualsuit01', b='shoes01', wl='culturalibre_hair_02', kw=(.13, .09, .065), sk='young_caucasian_male2', o='darkbrown', br='eyebrow006'),
  dict(n='lu8', p='male', w=.40, m=.5, t=.25, h=0, rysy={'head/head-square': .6, 'nose/nose-volume-incr': .3}, u='male_worksuit01', b='shoes03', wl='short04', kw=(.27, .18, .11), sk='middleage_caucasian_male', o='brown', br='eyebrow001', kask=True),
]
# ---- kości gry; strona L to lewa ręka postaci ----
KO = ['mied', 'brzuch', 'klatka', 'szyja', 'glowa'] + [k + s for s in 'LP' for k in ('bark', 'ramie', 'przed', 'dlon', 'pal1', 'pal2', 'kciuk', 'udo', 'lydka', 'stopa', 'palce')]
KI = {k: i for i, k in enumerate(KO)}
def kosc(n):
    s = 'L' if n.endswith('.L') else 'P' if n.endswith('.R') else ''; q = n[:-2] if s else n
    if q in ('root', 'pelvis', 'spine05'): return KI['mied']
    if q in ('spine04', 'spine03'): return KI['brzuch']
    if q in ('spine02', 'spine01', 'breast'): return KI['klatka']
    if q.startswith('neck'): return KI['szyja']
    for a, b in (('clavicle', 'bark'), ('shoulder', 'bark'), ('upperarm', 'ramie'), ('lowerarm', 'przed'), ('wrist', 'dlon'), ('metacarpal', 'dlon'), ('finger1', 'kciuk'), ('upperleg', 'udo'), ('lowerleg', 'lydka'), ('foot', 'stopa'), ('toe', 'palce')):
        if q.startswith(a): return KI[b + s]
    if q.startswith('finger'): return KI[('pal1' if q.endswith('-1') else 'pal2') + s]
    return KI['glowa'] if q not in ('pelvis',) else 0
def scianki(a): s = a['faceSizes']; o = np.r_[0, np.cumsum(s)]; return [(a['faceVerts'][o[i]:o[i + 1]].tolist(), a['faceUVs'][o[i]:o[i + 1]].tolist()) for i in range(len(s))]
def grupy(F, n):
    p = list(range(n))
    def f(x):
        while p[x] != x: p[x] = p[p[x]]; x = p[x]
        return x
    for q in F:
        r = f(q[0])
        for v in q[1:]: p[f(v)] = r
    return np.array([f(i) for i in range(n)])
def obraz(n, tryb='RGB'):
    for r in ('jpg', 'png'):
        if os.path.exists(f'{A}/textures/{n}.{r}'): return np.asarray(Image.open(f'{A}/textures/{n}.{r}').convert(tryb), np.float32) / 255
    return None
lum = lambda c: c @ np.array([.3, .59, .11], np.float32)
def rozmyj(x, r): return np.asarray(Image.fromarray((np.clip(x, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)), np.float32) / 255

def osoba(k):
    O = OSOBY[k]; mb, ab = pack('base'); mt, at = pack('targets'); P0 = ab['positions'].reshape(-1, 3).astype(np.float64); T = mt['targets']
    def cel(n):
        o, l, s = T[n]; i = np.cumsum(at['idx'][o:o + l].astype(np.int64)); q = lambda c: np.cumsum(at[c + 'lo'][o:o + l].astype(np.int64) + (at[c + 'hi'][o:o + l].astype(np.int64) << 8)).astype(np.uint16).view(np.int16)
        d = np.zeros_like(P0); v = np.stack([q(c) for c in 'xyz'], 1) * s; d[i] = v; return d
    w1, w2 = (1 - O['w'], O['w']); g = O['p']; P = P0.copy()
    mi = [('average', 1 - abs(O['m'])), ('maxmuscle' if O['m'] > 0 else 'minmuscle', abs(O['m']))]; wa = [('average', 1 - abs(O['t'])), ('maxweight' if O['t'] > 0 else 'minweight', abs(O['t']))]
    for wi, x in (('young', w1), ('old', w2)):
        P += x * cel(f'{W}caucasian-{g}-{wi}')
        for a, y in mi:
            for b, z in wa:
                a_, b_ = ('averagemuscle' if a == 'average' else a), ('averageweight' if b == 'average' else b); c = x * y * z
                if c < 1e-3: continue
                P += c * cel(f'{W}universal-{g}-{wi}-{a_}-{b_}')
                if O['h']: P += c * abs(O['h']) * cel(f'{W}height/{g}-{wi}-{a_}-{b_}-{"max" if O["h"] > 0 else "min"}height')
    for n, x in O['rysy'].items(): P += x * cel(n)
    P += .34 * cel('expression/units/caucasian/mouth-corner-puller')
    P1 = P + cel('expression/units/caucasian/eye-left-closure') + cel('expression/units/caucasian/eye-right-closure')
    # wagi kości ciała
    B = [kosc(b['name']) for b in mb['bones']]; WG = np.zeros((len(P), len(KO)), np.float32); wo = ab['wOff']
    vi = np.repeat(np.arange(len(P)), np.diff(wo)); np.add.at(WG, (vi, np.array(B)[ab['wBone']]), ab['wVal'])
    J = lambda n: P[mb['joints'][n + '____head']].mean(0); JT = lambda n: P[mb['joints'][n + '____tail']].mean(0)
    czesci, usun = [], np.zeros(len(P), bool)
    def dodaj(plik, rodz, tx, nm=None, ile=1.):
        m, a = pack('proxies/' + plik); r = a['refs'].reshape(-1, 3); w = a['weights'].reshape(-1, 3).astype(np.float64); f = []
        for Q in (P, P1):
            o = a['offsets'].reshape(-1, 3).astype(np.float64).copy()
            for c, (i, j, d) in enumerate(m['scale']): o[:, c] *= abs(P[i, c] - P[j, c]) / d
            f.append((Q[r] * w[..., None]).sum(1) + o)
        if 'deleteVerts' in a and len(a['deleteVerts']): usun[a['deleteVerts']] = True
        q = np.maximum(w, 0); G = (WG[r] * (q / np.maximum(q.sum(1, keepdims=True), 1e-6))[..., None]).sum(1)
        czesci.append(dict(V=f[0], D=f[1] - f[0], F=scianki(a), U=a['uvs'].reshape(-1, 2).copy(), G=G, rodz=rodz, tx=tx, nm=nm, ile=ile, mat=m.get('material', {})))
        return czesci[-1]
    ub = 'outfit_' + O['u']; cu = dodaj(ub, 1, obraz(ub), obraz(ub + '_normal'), .62)
    if O['b']: dodaj('shoes_' + O['b'], 4, obraz('outfit_' + O['b']), obraz('outfit_' + O['b'] + '_normal'), .34)
    wn = 'hair_' + O['wl']; hx = obraz(wn, 'RGBA'); kd = np.array(O['kw'], np.float32); L = lum(hx[..., :3]); sr = (L * hx[..., 3]).sum() / max(hx[..., 3].sum(), 1); hx = np.dstack([np.clip(kd * (L / sr)[..., None] ** .85, 0, 1), hx[..., 3]]); 
    dodaj(wn, 2, hx, None, .42)
    bx = obraz('eyebrows_' + O['br'], 'RGBA'); L = lum(bx[..., :3]); bx = np.dstack([np.broadcast_to(kd * .62, bx.shape[:2] + (3,)), bx[..., 3]]); dodaj('eyebrows_' + O['br'], 5, bx, None, .42)
    rz = obraz('eyelashes_eyelashes01', 'RGBA'); dodaj('eyelashes_eyelashes01', 5, np.dstack([np.full(rz.shape[:2] + (3,), .03, np.float32), rz[..., 3]]), None, .5)
    ok = obraz('eyes_' + O['o'], 'RGBA'); L = lum(ok[..., :3])[..., None]; ok = np.dstack([np.clip((ok[..., :3] * .68 + L * .32) * 1.16, 0, 1), ok[..., 3]]); q = dodaj('eyes_high-poly', 3, ok, None, .22); q['F'] = [f for f in q['F'] if not (q['U'][f[1][0], 0] > .87 and q['U'][f[1][0], 1] < .13)]      # przezroczysta rogówka zostaje połyskiem w shaderze
    # koszulka: bez znaków i nadruków, jasna dzianina barwiona dopiero w grze
    F = cu['F']; gr = grupy([f[0] for f in F], len(cu['V'])); V = cu['V']; gora = np.zeros(len(V), bool)
    for q in np.unique(gr):
        s = gr == q; y0, y1 = V[s][:, 1].min(), V[s][:, 1].max()
        if O['u'] == 'male_worksuit01': gora[s] = y1 < 6.05 or s.sum() < 60 or y0 < -5
        elif O['u'] == 'male_casualsuit01': pass
        else: gora[s] = y1 > 3
    pas = O['u'] in ('male_casualsuit03', 'male_casualsuit05', 'female_elegantsuit01'); H = cu['tx'].shape[0]; mk = np.zeros((H, H), np.float32)
    from PIL import ImageDraw
    if O['u'] == 'male_casualsuit01':      # bluza i spodnie w jednej siatce: bluzę poznajemy po barwie płótna i położeniu
        cy = np.array([V[f[0]][:, 1].mean() for f in F]); wy_ = grupy([f[1] for f in F], len(cu['U'])); wp = np.array([wy_[f[1][0]] for f in F]); sr_ = {q: cy[wp == q].mean() for q in np.unique(wp)}; wyb = [f for f, q in zip(F, wp) if sr_[q] > 1.6]
    else: wyb = [f for f in F if gora[f[0][0]]]
    im = Image.new('L', (H, H)); d = ImageDraw.Draw(im)
    for f in wyb: d.polygon([(float(cu['U'][u, 0]) * H, (1 - float(cu['U'][u, 1])) * H) for u in f[1]], fill=255, outline=255)
    mk = np.asarray(im.filter(ImageFilter.MaxFilter(9)), np.float32) / 255; t = cu['tx']; L = lum(t); gen = np.random.default_rng(k)
    N = cu['nm']; N = N if N is not None else np.dstack([np.full((H, H), .5, np.float32)] * 2 + [np.ones((H, H), np.float32)])
    if N.shape[0] != H: N = np.asarray(Image.fromarray((N * 255).astype(np.uint8)).resize((H, H), 3), np.float32) / 255
    fald = np.gradient(rozmyj(N[..., 0], 3), axis=1) - np.gradient(rozmyj(N[..., 1], 3), axis=0); fald = np.clip(1 - fald * 9, .62, 1.18)
    if pas and O['u'] != 'male_casualsuit05': n_ = np.clip((L - .05) / .42, 0, 1); kosz = (.30 + .62 * n_) * (.8 + .2 * fald)
    elif O['u'] == 'male_casualsuit05': kosz = np.clip(L / .30, 0, 1) * .62 + .12
    elif O['u'] == 'male_worksuit01': kosz = np.clip(.42 + 1.0 * (L - np.median(L[mk > .5])) + .33, .1, 1)
    elif O['u'] == 'male_casualsuit01': kosz = np.clip(.70 * (L / np.median(L[mk > .5])) ** .8, .1, 1)
    else: kosz = .74 * fald * (.97 + .06 * rozmyj(gen.random((H, H), np.float32), 1)); r_, b_ = t[..., 0], t[..., 2]; lam = ((r_ > b_ * 1.3) | (L < .72 * np.median(L[mk > .5]))) & (mk > .5); im = Image.fromarray((lam * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)); lam = np.asarray(im) > 128; from scipy import ndimage; lb, nn = ndimage.label(lam); wn_ = ndimage.binary_erosion(mk > .5, iterations=26); wew = np.unique(lb[wn_ & (lb > 0)]); br_ = np.unique(lb[~wn_ & (lb > 0)]); zl = np.isin(lb, np.setdiff1d(br_, [q for q in wew if (wn_ & (lb == q)).sum() > .6 * (lb == q).sum()])) & lam; kosz = kosz * (1 - .28 * rozmyj(zl.astype(np.float32), 1.5))
    cu['tx'] = t * (1 - mk[..., None]) + np.clip(kosz, 0, 1)[..., None] * mk[..., None]; cu['nm'] = N; cu['mk'] = mk
    # ciało: tylko to, co widać spod ubrania
    s = ab['faceVerts'].reshape(-1, 4); u = ab['faceUVs'].reshape(-1, 4); Fc = []
    for f, q in zip(s, u):
        if usun[f].all(): continue
        f, q = f.tolist(), q.tolist(); 
        if f[2] == f[3] or f[0] == f[3]: f, q = f[:3], q[:3]
        Fc.append((f, q))
    czesci.insert(0, dict(V=P, D=P1 - P, F=Fc, U=ab['uvs'].reshape(-1, 2).copy(), G=WG, rodz=0, tx=obraz('skin_' + O['sk']), nm=None, ile=.72, mat={}))
    if O.get('kask'):      # kask ochronny na głowie
        gx = P[:13380][(P[:13380, 1] > J('head')[1] + .75)]; c = (gx.min(0) + gx.max(0)) / 2; r = (gx.max(0) - gx.min(0)) / 2; c[1] = J('head')[1] + .88; Vk, Fk, Uk = [], [], []; M_, R_ = 28, 9
        for j in range(R_ + 1):
            for i in range(M_):
                a = i / M_ * 2 * np.pi; f = j / R_ * np.pi / 2; z = 1 if j < R_ else 1.16 + .24 * max(0, np.sin(a)) ** 2
                Vk.append((c[0] + (r[0] + .24) * np.cos(a) * np.sin(f) * z, c[1] + (gx[:, 1].max() - c[1] + .34) * np.cos(f) ** .8 + (0 if j < R_ else -.03) + .05 * (abs(np.cos(a)) < .16) * (j < R_ - 1), c[2] + (r[2] + .24) * np.sin(a) * np.sin(f) * z)); Uk.append((.5, .5))
        for j in range(R_):
            for i in range(M_): q = [j * M_ + i, j * M_ + (i + 1) % M_, (j + 1) * M_ + (i + 1) % M_, (j + 1) * M_ + i]; Fk.append((q, q))
        Gk = np.zeros((len(Vk), len(KO)), np.float32); Gk[:, KI['glowa']] = 1; czesci.append(dict(V=np.array(Vk), D=np.zeros((len(Vk), 3)), F=Fk, U=np.array(Uk, np.float32), G=Gk, rodz=6, tx=np.ones((64, 64, 3), np.float32) * .86, nm=None, ile=.1, mat={}))
        czesci = [q for q in czesci if q['rodz'] != 2 or True]
    # ---- atlas: płaty map z każdej części układane półkami ----
    AW, AH = 2048, 1024; plat = []
    for ci, q in enumerate(czesci):
        H = q['tx'].shape[0]; gu = grupy([f[1] for f in q['F']], len(q['U'])); uz = np.unique(np.concatenate([f[1] for f in q['F']])); R = {}
        for r in np.unique(gu[uz]): s = uz[gu[uz] == r]; R[r] = [*q['U'][s].min(0), *q['U'][s].max(0), {int(r)}]
        L_ = list(R.values()); zm = True
        if q['rodz'] in (2, 5, 3): L_ = [[min(x[0] for x in L_), min(x[1] for x in L_), max(x[2] for x in L_), max(x[3] for x in L_), set().union(*[x[4] for x in L_])]]
        while zm:
            zm = False
            for i in range(len(L_)):
                for j in range(i):
                    a, b = L_[i], L_[j]; ix = min(a[2], b[2]) - max(a[0], b[0]); iy = min(a[3], b[3]) - max(a[1], b[1])
                    if ix > 0 and iy > 0 and ix * iy > .5 * min((a[2] - a[0]) * (a[3] - a[1]), (b[2] - b[0]) * (b[3] - b[1])): L_[j] = [min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3]), a[4] | b[4]]; L_.pop(i); zm = True; break
                if zm: break
        for x in L_: plat.append(dict(c=ci, r=x[:4], g=x[4], H=H, ile=q['ile']))
        q['gu'] = gu
    def uloz(sk):
        for p in plat: z = sk * p['ile'] * p['H']; p['w'] = max(4, int((p['r'][2] - p['r'][0]) * z)) + 6; p['h'] = max(4, int((p['r'][3] - p['r'][1]) * z)) + 6
        linia = np.zeros(AW, int)
        for p in sorted(plat, key=lambda p: -p['h']):
            if p['w'] >= AW: return False
            b = None; m = np.lib.stride_tricks.sliding_window_view(linia, p['w']).max(1); x = int(np.argmin(m)); y = int(m[x])
            if y + p['h'] > AH: return False
            p['x'], p['y'] = x, y; linia[x:x + p['w']] = y + p['h']
        return True
    lo, hi = .1, 1.6
    for _ in range(12):
        s = (lo + hi) / 2
        if uloz(s): lo = s
        else: hi = s
    uloz(lo); K = np.zeros((AH, AW, 4), np.uint8); NN = np.zeros((AH, AW, 3), np.uint8); NN[:] = (128, 128, 0)
    for p in plat:
        q = czesci[p['c']]; H = p['H']; tw, th = p['w'], p['h']; z = [(p['r'][2] - p['r'][0]) / (tw - 6), (p['r'][3] - p['r'][1]) / (th - 6)]
        bx_ = ((p['r'][0] - 3 * z[0]) * H, (1 - p['r'][3] - 3 * z[1]) * H, (p['r'][2] + 3 * z[0]) * H, (1 - p['r'][1] + 3 * z[1]) * H)
        def wyt(a, nk):
            i = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)); h_ = i.size[0]; f = h_ / H; return np.asarray(i.transform((tw, th), Image.EXTENT, tuple(v * f for v in bx_), Image.BICUBIC) if (bx_[2] - bx_[0]) < tw * 1.3 else i.resize((tw, th), Image.LANCZOS, box=tuple(np.clip([v * f for v in bx_], 0, h_))))
        t = q['tx']; al = t.shape[2] == 4 and q['rodz'] in (2, 5)
        if al: a = t[..., 3]; c = t[..., :3]; m_ = (c * a[..., None]).sum((0, 1)) / max(a.sum(), 1); a3 = a[..., None]; t = np.dstack([c * a3 + m_ * (1 - a3), a])
        else: t = np.dstack([t[..., :3], np.ones(t.shape[:2], np.float32)])
        K[p['y']:p['y'] + th, p['x']:p['x'] + tw] = wyt(t, 4)
        if q.get('nm') is not None: a = q['nm'][..., :2]; m_ = np.asarray(q['mk'] if 'mk' in q else np.zeros(a.shape[:2], np.float32)); NN[p['y']:p['y'] + th, p['x']:p['x'] + tw] = wyt(np.dstack([a, m_]), 3)
        elif q['rodz'] == 0:      # skóra: drobna wypukłość z samej barwy (pory, zmarszczki, linie dłoni)
            l = lum(q['tx']); l = l - rozmyj(l, 7); gy, gx = np.gradient(l); NN[p['y']:p['y'] + th, p['x']:p['x'] + tw] = wyt(np.dstack([np.clip(.5 - gx * 3.0, 0, 1), np.clip(.5 + gy * 3.0, 0, 1), np.zeros_like(l)]), 3)
        for g_ in p['g']: q.setdefault('mapa', {})[g_] = p
    Image.fromarray(K).save(f'{ROB}/{O["n"]}_k.png'); Image.fromarray(NN).save(f'{ROB}/{O["n"]}_n.png')
    # ---- jedna siatka: wierzchołek = (część, punkt, uv) ----
    ym = min(q['V'][np.unique(np.concatenate([f[0] for f in q['F']]))][:, 1].min() for q in czesci if q['rodz'] in (1, 4, 0)); VX, VD, VU, VG, VR, FA = [], [], [], [], [], []; mapa = {}
    for ci, q in enumerate(czesci):
        for f, u in q['F']:
            t = []
            for v, w in zip(f, u):
                kl = (ci, v, w)
                if kl not in mapa:
                    p = q['mapa'][int(q['gu'][w])]; mapa[kl] = len(VX); x = q['V'][v]; VX.append((-x[0] / 10, (x[1] - ym) / 10, -x[2] / 10)); d_ = q['D'][v]; VD.append((-d_[0] / 10, d_[1] / 10, -d_[2] / 10)); VG.append(q['G'][v]); VR.append(q['rodz'])
                    uu = q['U'][w]; VU.append(((p['x'] + 3 + (uu[0] - p['r'][0]) / max(p['r'][2] - p['r'][0], 1e-6) * (p['w'] - 6)) / AW, (p['y'] + 3 + (p['r'][3] - uu[1]) / max(p['r'][3] - p['r'][1], 1e-6) * (p['h'] - 6)) / AH))
                t.append(mapa[kl])
            for i in range(1, len(t) - 1): FA.append((t[0], t[i], t[i + 1]))
    st = lambda n: (lambda x: [-x[0] / 10, (x[1] - ym) / 10, -x[2] / 10])(J(n)); stT = lambda n: (lambda x: [-x[0] / 10, (x[1] - ym) / 10, -x[2] / 10])(JT(n))
    ST = {'mied': st('pelvis.L'), 'brzuch': st('spine04'), 'klatka': st('spine02'), 'szyja': st('neck01'), 'glowa': st('head')}; ST['mied'][0] = 0
    for s, r in (('L', 'L'), ('P', 'R')):
        for a, b in (('bark', 'clavicle'), ('ramie', 'upperarm01'), ('przed', 'lowerarm01'), ('dlon', 'wrist'), ('pal1', 'finger3-1'), ('pal2', 'finger3-2'), ('kciuk', 'finger1-1'), ('udo', 'upperleg01'), ('lydka', 'lowerleg01'), ('stopa', 'foot'), ('palce', 'toe3-1')): ST[a + s] = st(f'{b}.{r}')
        ST['konP' + s] = stT(f'finger3-3.{r}'); ST['malyP' + s] = st(f'finger5-1.{r}'); ST['wskP' + s] = st(f'finger2-1.{r}')
    np.savez(f'{ROB}/{O["n"]}.npz', X=np.array(VX, np.float32), D=np.array(VD, np.float32), U=np.array(VU, np.float32), G=np.array(VG, np.float32), R=np.array(VR, np.uint8), F=np.array(FA, np.int32), ST=json.dumps(ST))
    print(O['n'], 'wierzch.', len(VX), 'trójkątów', len(FA), 'skala atlasu', round(lo, 2), 'wzrost', round(max(v[1] for v in VX), 2), {k: np.round(v, 2).tolist() for k, v in ST.items() if k[-1] != 'P'})

def poziomy(k):
    """uproszczone siatki z zachowanymi szwami mapy, normalne, zacienienie zakamarków i cztery najmocniejsze kości"""
    import bpy; from mathutils import Vector; from mathutils.bvhtree import BVHTree; from scipy.spatial import cKDTree
    n = OSOBY[k]['n']; d = np.load(f'{ROB}/{n}.npz'); X, D, U, G, R, F = (d[q] for q in 'XDUGRF'); ST = json.loads(str(d['ST']))
    _, ix, od = np.unique(np.c_[np.round(X * 5000), R], axis=0, return_index=True, return_inverse=True); od = od.ravel(); X0, R0, D0, G0 = X[ix], R[ix], D[ix], G[ix]; F0 = od[F]; ok = (F0[:, 0] != F0[:, 1]) & (F0[:, 1] != F0[:, 2]) & (F0[:, 0] != F0[:, 2]); F0, FU = F0[ok], F[ok]
    drz = BVHTree.FromPolygons(X0.tolist(), F0[R0[F0[:, 0]] != 5].tolist()); kd = [(cKDTree(X0[R0 == r]), np.where(R0 == r)[0]) if (R0 == r).any() else None for r in range(7)]; gen = np.random.default_rng(1); kier = gen.normal(size=(28, 3)); kier /= np.linalg.norm(kier, axis=1)[:, None]; srG = np.array(ST['glowa']) + (0, .09, -.02)
    W_ = []
    for l, cel_ in enumerate((15000, 4200, 1000)):
        Xs, Fs, Us, Rs = [], [], [], []; b = 0
        waga = {0: 1., 1: .85, 2: .62, 3: .22, 4: .5, 5: .55, 6: 1.}; il = {r: (R0[F0[:, 0]] == r).sum() for r in range(7)}; sm = sum(il[r] * waga[r] for r in il); wsp = min(1., cel_ / sm)
        for r in range(7):
            s = R0[F0[:, 0]] == r
            if not s.any() or (l == 2 and r in (3, 5)): continue
            uz, inv = np.unique(F0[s], return_inverse=True); f = inv.reshape(-1, 3); me = bpy.data.meshes.new('m'); me.from_pydata(X0[uz].tolist(), [], f.tolist()); uv = me.uv_layers.new(); uv.data.foreach_set('uv', U[FU[s].ravel()].astype(np.float32).ravel()); o = bpy.data.objects.new('o', me); bpy.context.scene.collection.objects.link(o); w = min(1., wsp * waga[r]) if l else min(1., wsp * waga[r] * 1.1)
            if w < .98: q = o.modifiers.new('d', 'DECIMATE'); q.ratio = w
            ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = ev.to_mesh(); m.calc_loop_triangles(); V = np.zeros(len(m.vertices) * 3, np.float32); m.vertices.foreach_get('co', V); V = V.reshape(-1, 3); L = np.zeros(len(m.loop_triangles) * 3, np.int32); m.loop_triangles.foreach_get('loops', L); lv = np.zeros(len(m.loops), np.int32); m.loops.foreach_get('vertex_index', lv); u = np.zeros(len(m.loops) * 2, np.float32); m.uv_layers[0].data.foreach_get('uv', u); u = u.reshape(-1, 2); ev.to_mesh_clear(); bpy.data.objects.remove(o)
            Xs.append(V); Fs.append(np.stack([lv[L] + b, L], 1).reshape(-1, 3, 2)); Us.append((u, L)); Rs.append(np.full(len(V), r)); b += len(V)
        V = np.concatenate(Xs); RR = np.concatenate(Rs); T = np.concatenate([f[..., 0] for f in Fs]); UU = np.concatenate([u[L] for u, L in Us]).reshape(-1, 3, 2)
        fn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); N = np.zeros_like(V)
        for c in range(3): np.add.at(N, T[:, c], fn)
        N /= np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]; h = RR == 2; z = V[h] - srG; z /= np.linalg.norm(z, axis=1)[:, None]; g = N[h]; g *= np.where((g * z).sum(1) < 0, -1, 1)[:, None]; N[h] = g * .45 + z * .55; N /= np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]
        AO = np.ones(len(V))
        for i in range(len(V)):
            q = Vector((V[i] + N[i] * .004).tolist()); s = t = 0
            for a in kier:
                c = float(a @ N[i])
                if c < .05: continue
                t += c; e = drz.ray_cast(q, Vector(a.tolist()), .22)[3]; s += c * (1 if e is None else min(1, e / .22) ** .7)
            AO[i] = s / max(t, 1e-6)
        DD, GG = np.zeros_like(V), np.zeros((len(V), len(KO)))
        for r in range(7):
            s = RR == r
            if s.any(): j = kd[r][1][kd[r][0].query(V[s])[1]]; DD[s] = D0[j]; GG[s] = G0[j]
        kl = np.c_[T.ravel(), np.round(UU.reshape(-1, 2) * 16000)].astype(np.int64); _, ix, inv = np.unique(kl, axis=0, return_index=True, return_inverse=True); vi = T.ravel()[ix]; u = UU.reshape(-1, 2)[ix]; I = inv.ravel().reshape(-1, 3)
        # kolejność według trójkątów: lepsza kompresja i pamięć podręczna karty
        kol = np.full(len(ix), -1); pier = np.unique(I.ravel(), return_index=True); ko = pier[0][np.argsort(pier[1])]; kol[ko] = np.arange(len(ko)); I = kol[I]; vi, u = vi[ko], u[ko]
        g4 = np.argsort(-GG[vi], 1)[:, :4]; w4 = np.take_along_axis(GG[vi], g4, 1); w4 = w4 / np.maximum(w4.sum(1, keepdims=True), 1e-6); w4 = np.round(w4 * 255).astype(int); w4[:, 0] += 255 - w4.sum(1); W_.append(dict(V=V[vi], N=N[vi], U=u, R=RR[vi], AO=AO[vi], D=DD[vi], B=g4, W=w4, I=I)); print(n, 'poziom', l, len(vi), 'wierzch.', len(I), 'tr.', flush=True)
    np.savez(f'{ROB}/{n}_p.npz', **{f'{q}{l}': w[q] for l, w in enumerate(W_) for q in w})
def sklej():
    buf, opis = [], []; b = 0
    for O in OSOBY:
        d = np.load(f'{ROB}/{O["n"]}_p.npz'); ST = json.loads(str(np.load(f'{ROB}/{O["n"]}.npz')['ST'])); P = np.concatenate([d[f'V{l}'] for l in range(3)]); p0 = P.min(0); sk = (P.max(0) - p0).max() / 65535; L = []
        for l in range(3):
            q = lambda c: d[f'{c}{l}']; v = np.round((q('V') - p0) / sk).astype(np.int64); dv = np.diff(v, axis=0, prepend=0) & 0xffff; du = np.diff(np.round(np.clip(q('U'), 0, 1) * 65535).astype(np.int64), axis=0, prepend=0) & 0xffff; i = q('I').astype(np.int64).ravel(); di = np.diff(i, prepend=0) & 0xffff; n8 = np.clip(np.round(q('N') * 127), -127, 127).astype(np.int8); d8 = np.clip(np.round(q('D') / .02 * 127), -127, 127).astype(np.int8); ro = q('R').astype(np.uint8) * 32 + np.clip(q('AO') * 31, 0, 31).astype(np.uint8)
            cz = [x for a in (dv, du) for c in range(a.shape[1]) for x in ((a[:, c] & 255).astype(np.uint8), (a[:, c] >> 8).astype(np.uint8))] + [(di & 255).astype(np.uint8), (di >> 8).astype(np.uint8)] + [n8[:, c].view(np.uint8) for c in range(3)] + [ro] + [q('B')[:, c].astype(np.uint8) for c in range(4)] + [q('W')[:, c].astype(np.uint8) for c in range(4)] + ([d8[:, c].view(np.uint8) for c in range(3)] if l == 0 else [])
            x = np.concatenate(cz); L.append(dict(o=b, n=len(v), i=len(i))); buf.append(x); b += len(x)
        opis.append(dict(n=O['n'], p0=[round(float(x), 5) for x in p0], sk=float(sk), l=L, st={a: [round(x, 4) for x in c] for a, c in ST.items()}))
        Image.open(f'{ROB}/{O["n"]}_k.png').save(f'{WY}/{O["n"]}_k.webp', quality=86, alpha_quality=80, method=6); Image.open(f'{ROB}/{O["n"]}_n.png').save(f'{WY}/{O["n"]}_n.webp', quality=82, method=6)
    json.dump([base64.b64encode(zlib.compress(np.concatenate(buf).tobytes(), 9)).decode()], open(f'{WY}/ludzie-mesh.json', 'w')); json.dump(dict(kosci=KO, osoby=opis), open(f'{WY}/ludzie.json', 'w'), separators=(',', ':')); print('ludzie-mesh.json', os.path.getsize(f'{WY}/ludzie-mesh.json') // 1024, 'kB;', sum(os.path.getsize(f'{WY}/{O["n"]}_{q}.webp') for O in OSOBY for q in 'kn') // 1024, 'kB tekstur')
if CO == 'sklej': sklej()
elif __name__ == '__main__':
    for k in ([int(x) - 1 for x in CO.split(',')] if CO else range(len(OSOBY))): osoba(k); poziomy(k)
