"""Rekwizyty do zabawy w otwartym świecie: dron i belka straży, złota kość, boja, barka, rampy i pies. Użycie: python rekwizyty.py <fonty> <web/assets> <roboczy> [--preview] [--tylko=a,b]
Format i materiały te same co w modele.py. Przód: +Y, Z w górę. Szkło (szklo) z parametrem uSw świeci własnym kolorem."""
import sys
from pathlib import Path
_z = (Path(__file__).parent / 'rider.py').read_text(); _a, _b = _z.index('RED, BLK'), _z.index('# ---- AO do wierzchołków ----'); exec(_z[:_a])
import base64, zlib
TYL = next((a[8:].split(',') for a in sys.argv if a.startswith('--tylko=')), None); PIV = {}; TYPY = ['dron', 'belka', 'strazpas', 'kosc', 'boja', 'barka', 'rampa', 'rampa2', 'pies']; OX = {n: 20. * i for i, n in enumerate(TYPY)}
CZ_ = (.012, .012, .013); sin, cos, pi = math.sin, math.cos, math.pi
def h1(*p): v = sin(sum(a * b for a, b in zip(p, (127.1, 311.7, 74.7))) + 1.3) * 43758.5453; return v - math.floor(v)
def szum(P):      # gładki szum 3D dla tablicy punktów
    P = np.asarray(P, float); i = np.floor(P).astype(int); f = P - i; f = f * f * (3 - 2 * f); r = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): q = i + (a, b, c); v = np.sin(q @ (127.1, 311.7, 74.7)) * 43758.5453; v -= np.floor(v); r = r + v * np.where(a, f[..., 0], 1 - f[..., 0]) * np.where(b, f[..., 1], 1 - f[..., 1]) * np.where(c, f[..., 2], 1 - f[..., 2])
    return r
def cube(node, mat, col, c, s, b=.01, rot=(0, 0, 0)): return bm(node, mat, col, lambda: O.primitive_cube_add(size=1, location=c, scale=s, rotation=rot), b, 1 if b < .005 else 2)
def cyl(node, mat, col, a, b, r, bev=.004, n=20, r2=None):
    d = Vector(b) - Vector(a); return bm(node, mat, col, lambda: O.primitive_cone_add(vertices=n, radius1=r, radius2=r2 if r2 is not None else r, depth=d.length, location=(Vector(a) + Vector(b)) / 2, rotation=d.to_track_quat('Z', 'Y').to_euler()), bev, 1)
def siatka(node, mat, V, F, col):
    import bmesh; me = bpy.data.meshes.new(node); me.from_pydata([tuple(map(float, v)) for v in V], [], F); b = bmesh.new(); b.from_mesh(me)
    if all(len(e.link_faces) == 2 for e in b.edges): bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me)      # zamknięte bryły: ścianki zawsze na zewnątrz
    b.free(); return obj(node, mat, me, col)
def path(node, mat, col, pts, r, n=5):      # jak w rider.py, ale oszczędniej: grubość decyduje o liczbie boków
    cu = bpy.data.curves.new('c', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 1 if r < .012 else 2; cu.use_fill_caps = True; sp = cu.splines.new('NURBS'); sp.points.add(len(pts) - 1); sp.use_endpoint_u = True; sp.order_u = 3; sp.resolution_u = max(1, n // 2 + (r > .012))
    for p, q in zip(sp.points, pts): p.co = (*map(float, q), 1)
    o = bpy.data.objects.new('c', cu); sc.collection.objects.link(o); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); return obj(node, mat, me, col)
def wsp(me): v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); return v.reshape(-1, 3)
def maluj(o, fn):
    v = wsp(o.data); a = np.ones((len(v), 4), np.float32); a[:, :3] = np.clip(fn(v), 0, 1); o.data.color_attributes['Col'].data.foreach_set('color', a.ravel()); return o
def tocz(node, mat, col, pr, n=32, c=(0, 0, 0), os='Z'):      # bryła obrotowa z profilu (r, z)
    V, F = [], []
    for r, z in pr:
        for k in range(n): a = 2 * pi * k / n; p = (r * cos(a), r * sin(a), z); p = p if os == 'Z' else (p[2], p[0], p[1]) if os == 'X' else (p[1], p[2], p[0]); V.append(np.array(p) + c)
    for i in range(len(pr) - 1):
        for k in range(n): F.append((i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k))
    if pr[0][0] > 1e-4: F.append(tuple(range(n))[::-1])
    if pr[-1][0] > 1e-4: F.append(tuple((len(pr) - 1) * n + k for k in range(n)))
    return siatka(node, mat, V, F, col)
def belk(node, mat, a, b, w, h, fn, N=6, faz=.006, gora=(0, 0, 1)):
    """belka albo deska od a do b: sfazowany przekrój, N odcinków na długości, kolor liczony w punktach"""
    a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.linalg.norm(d); d /= L; s = np.cross(d, gora); s /= np.linalg.norm(s); u = np.cross(s, d); P = [(-w / 2 + faz, -h / 2), (w / 2 - faz, -h / 2), (w / 2, -h / 2 + faz), (w / 2, h / 2 - faz), (w / 2 - faz, h / 2), (-w / 2 + faz, h / 2), (-w / 2, h / 2 - faz), (-w / 2, -h / 2 + faz)]
    V = [a + d * L * i / N + s * p[0] + u * p[1] for i in range(N + 1) for p in P]; F = [(i * 8 + k, i * 8 + (k + 1) % 8, i * 8 + 8 + (k + 1) % 8, i * 8 + 8 + k) for i in range(N) for k in range(8)] + [tuple(range(8))[::-1], tuple(N * 8 + k for k in range(8))]; o = siatka(node, mat, V, F, (1, 1, 1)); return maluj(o, fn) if callable(fn) else maluj(o, lambda v: np.tile(fn, (len(v), 1)))
def drewno(kol, z=0):
    def f(v): q = szum(v * (9, 1.3, 9) + z * 7.3) * .5 + szum(v * (60, 3, 60) + z) * .5; m = szum(v * 1.7 + z * 3.1); return np.array(kol) * (.55 + .75 * q)[:, None] * (.75 + .5 * m)[:, None]
    return f
def farba(kol, rdza=.35, z=0, skala=6., rd=(.13, .045, .018)):      # lakier na stali: odpryski i zacieki
    def f(v): q = szum(v * skala + z) * .6 + szum(v * skala * 3.7 + z * 2) * .4; k = np.clip((q - (1 - rdza)) * 9, 0, 1)[:, None]; b = np.array(kol) * (.8 + .4 * szum(v * 2.1 + z))[:, None]; return b * (1 - k) + np.array(rd) * (.6 + .8 * szum(v * 30))[:, None] * k
    return f
def rob(n, fn, z=0.):
    """model budowany w swoim układzie; z podnosi go do wypalania cienia, oś obrotu zostaje w zerze"""
    if TYL and n not in TYL: return
    od = len(WSZ); PIV[n] = (0, 0, 0); fn(n)
    for o in WSZ[od:]: o.data.transform(Matrix.Translation((OX[n], 0, z)))
    for k in [k for k in PIV if k == n or k.startswith(n + '_')]: PIV[k] = (PIV[k][0] + OX[n], PIV[k][1], PIV[k][2] + z)
    t = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in WSZ[od:]); print(n, 'trójkąty', t, flush=True)
# ================= dron =================
def dron(n):
    W = .0135; h = .0036; lo = (-.13, -.19, -.075); G = grid(lo, (.13, .19, .09), h); X, Y, Z = np.abs(G[..., 0]), G[..., 1], G[..., 2]      # kadłub: skorupa z tworzywa, nosek zwężony, pokrywa baterii z tyłu
    def pud(x, y, z, a, b, c, q): d = np.stack([x - a + q, np.abs(y) - b + q, np.abs(z) - c + q], -1); return np.linalg.norm(np.maximum(d, 0), axis=-1) + np.minimum(d.max(-1), 0) - q
    f = pud(X + np.clip(Y, 0, 1) ** 1.6 * .62 + np.clip(-Y - .06, 0, 1) * .22 + np.clip(Z, 0, 1) * .30, Y + .004, Z + .002, .070, .150, .029, .018); f = smin(f, pud(X + np.clip(Z - .03, 0, 1) * .5, Y + .055, Z - .028, .042, .078, .020, .012), .008)
    for s in (-1, 1):
        for t in (-1, 1): f = smin(f, cone(G, (s * .040, t * .055, .004), (s * .102, t * .116, .011), .022, .0170, (1, 1, .8)), .012)
    f = -smin(-f, np.maximum(np.abs(Z - .0135) - .0011, .0 - (f + .0022)), .0008)
    def kd(v): c = np.full((len(v), 3), .60); c[(np.abs(v[:, 1] + .038) < .013) & (v[:, 2] > .0)] = (.02, .06, .30); c[(np.abs(v[:, 1] + .064) < .009) & (v[:, 2] > .0)] = (.80, .52, .02); c[v[:, 2] < -.020] = .03; return c
    mesh_sdf(n, 'leather', f.astype(np.float32), lo, h, kd, .095)
    cube(n, 'leather', (.02, .02, .022), (0, -.118, .036), (.060, .075, .034), .008); cube(n, 'szklo', (.05, .35, .10), (0, -.157, .040), (.030, .003, .004), 0); [cube(n, 'leather', CZ_, (x, -.02, .0565), (.004, .06, .003), .001) for x in (-.018, -.006, .006, .018)]
    tocz(n, 'leather', (.62, .62, .60), [(.021, .052), (.021, .060), (.017, .065), (0, .066)], 20, (0, .05, 0)); cyl(n, 'leather', CZ_, (0, .05, .045), (0, .05, .054), .010, .001, 12)
    for s in (-1, 1): path(n, 'leather', CZ_, [(s * .035, -.13, .03), (s * .042, -.16, .07), (s * .046, -.17, .105)], .0028, 4); [tocz(n, 'szklo', (.01, .012, .015), [(.0075, 0), (.006, .003), (0, .0035)], 12, (s * .021, .139 + (0 if s else 0), .010), 'Y')]
    i = 0
    for t in (1, -1):
        for s in (-1, 1):
            i += 1; m = np.array((s * .262, t * .262, .020)); a = np.array((s * .088, t * .100, .011)); cyl(n, 'leather', (.020, .021, .023), a, m - (0, 0, .006), .0122, .0, 14)      # ramię z rurki węglowej z obejmami
            for q in (.10, .86): p = a + (m - a) * q; d = (m - a) / np.linalg.norm(m - a); cyl(n, 'leather', (.05, .052, .056), p - d * .010, p + d * .010, .0160, .002, 14)
            path(n, 'rubber', (.12, .02, .02), [a + (0, 0, -.010), (a + m) / 2 + (0, 0, -.0175), m + (0, 0, -.022)], .0022, 5)
            tocz(n, 'leather', (.035, .036, .04), [(.012, -.026), (.021, -.024), (.024, -.018), (.024, -.004), (.021, .000)], 22, m); tocz(n, 'chrome', (.52, .54, .57), [(.0205, .0), (.0225, .002), (.0225, .014), (.019, .018), (.006, .019), (.006, .024)], 22, m); [cube(n, 'leather', CZ_, m + (.0226 * cos(k * pi / 5), .0226 * sin(k * pi / 5), .008), (.0016, .004, .010), 0, (0, 0, k * pi / 5)) for k in range(10)]
            # osłona śmigła: obręcz o profilu skrzydła i trzy cienkie wsporniki
            pr = [(.132, .010), (.1345, .004), (.139, .005), (.1415, .014), (.1410, .036), (.1385, .043), (.1350, .041), (.1330, .028), (.132, .010)]; N_ = 32; V = [(m[0] + r * cos(2 * pi * k / N_), m[1] + r * sin(2 * pi * k / N_), m[2] + z) for r, z in pr[:-1] for k in range(N_)]; K = len(pr) - 1; siatka(n, 'leather', V, [(j * N_ + k, j * N_ + (k + 1) % N_, (j + 1) % K * N_ + (k + 1) % N_, (j + 1) % K * N_ + k) for j in range(K) for k in range(N_)], [((.80, .52, .02) if (math.floor(k / N_ * 8) % 2 and 3 <= j <= 4) else (.026, .027, .030)) for j in range(K) for k in range(N_)])
            for k in range(3): g = math.atan2(-m[1], -m[0]) + (k - 1) * 2 * pi / 3; e = np.array((cos(g), sin(g), 0)); path(n, 'leather', (.026, .027, .030), [m + e * .020 + (0, 0, -.010), m + e * .08 + (0, 0, -.004), m + e * .134 + (0, 0, .010)], .0036, 4)
            nn = f'{n}_s{i}'; PIV[nn] = tuple(m + (0, 0, .026)); hb = m + (0, 0, .026); tocz(nn, 'chrome', (.5, .5, .52), [(.0085, -.003), (.0085, .004), (.006, .007), (0, .008)], 16, hb)      # trzy zwichrowane łopaty
            for b in range(3):
                g = b * 2 * pi / 3; V, F = [], []; M_ = 7
                for q in range(M_): r = .006 + .121 * q / (M_ - 1); c_ = .0105 + .0125 * sin(min(1, r / .06) * pi / 2) - .013 * (r / .127) ** 2.2; tw = math.radians(28 - 20 * r / .127) * s * t; [V.append((r, xx * c_, zz * c_)) for xx, zz in ((-.5, 0), (-.18, .085), (.22, .07), (.5, 0), (.18, -.035), (-.2, -.02))]; k0 = len(V) - 6; V[k0:] = [(x, y * cos(tw) - z * sin(tw), y * sin(tw) + z * cos(tw)) for x, y, z in V[k0:]]
                F = [(q * 6 + k, q * 6 + (k + 1) % 6, q * 6 + 6 + (k + 1) % 6, q * 6 + 6 + k) for q in range(M_ - 1) for k in range(6)] + [tuple(range(6))[::-1], tuple((M_ - 1) * 6 + k for k in range(6))]; V = [hb + (x * cos(g) - y * sin(g), x * sin(g) + y * cos(g), z) for x, y, z in V]; siatka(nn, 'leather', V, F, [(.80, .30, .02) if k // 6 >= M_ - 2 else (.03, .03, .033) for k in range(len(V))])
    # płozy
    for s in (-1, 1): path(n, 'leather', (.022, .023, .026), [(s * .150, -.155, -.150), (s * .150, .155, -.150)], .0075, 2); [path(n, 'leather', (.022, .023, .026), [(s * .055, t * .06, -.018), (s * .10, t * .075, -.055), (s * .150, t * .088, -.150)], .0065, 6) for t in (-1, 1)]; [cyl(n, 'rubber', (.02, .02, .022), (s * .150, t * .135 - .022, -.150), (s * .150, t * .135 + .022, -.150), .0115, .003, 12) for t in (-1, 1)]
    # błękitne lampy ostrzegawcze na bokach: osobne węzły, żeby migały na przemian
    for s, L_ in ((-1, 'L'), (1, 'P')): c = (s * .083, -.012, .026); tocz(n, 'leather', CZ_, [(.0215, -.012), (.0215, .0), (.019, .002)], 20, c); nn = f'{n}_sw{L_}'; PIV[nn] = c; tocz(nn, 'szklo', (.02, .16, .95), [(.0185, .001), (.0185, .012), (.0155, .018), (.009, .0215), (0, .0225)], 20, c)
    # kamera na gimbalu z reflektorem
    nn = f'{n}_kam'; c = np.array((0, .112, -.052)); PIV[nn] = tuple(c); cyl(n, 'rubber', CZ_, (0, .112, -.030), (0, .112, -.020), .020, .002, 18); path(n, 'leather', (.05, .052, .056), [(0, .112, -.024), (.036, .108, -.026), (.040, .108, -.052)], .0052, 6)
    cyl(nn, 'leather', (.05, .052, .056), c + (.024, 0, 0), c + (.041, 0, 0), .013, .002, 16); cube(nn, 'leather', (.035, .036, .04), c, (.050, .046, .044), .009); tocz(nn, 'leather', CZ_, [(.0175, .020), (.0175, .034), (.0155, .036), (.0145, .032)], 24, c, 'Y'); tocz(nn, 'szklo', (.008, .010, .022), [(.0145, .0315), (.010, .0345), (0, .0355)], 24, c, 'Y')
    c2 = c + (0, .0, -.034); tocz(nn, 'leather', (.035, .036, .04), [(.010, -.018), (.0145, -.012), (.0155, .012), (.0135, .013)], 20, c2, 'Y'); PIV[f'{n}_ref'] = tuple(c); tocz(f'{n}_ref', 'szklo', (.95, .92, .82), [(.0135, .0125), (.008, .0155), (0, .0160)], 20, c2, 'Y')
# ================= belka świetlna i oklejenie suv-a =================
def belka(n):
    pr = lambda w, z0, z1: [(-w / 2 * a, z) for a, z in ((1, z0), (1, (z0 + z1) / 2), (.93, z1 - .012), (.80, z1))]
    def segm(nn, mat, x0, x1, w, z0, z1, col, zeb=0, N=1):
        P = [(-w / 2, z0), (-w / 2, z0 + (z1 - z0) * .55), (-w / 2 + .010, z1 - .016), (-w / 2 + .028, z1 - .003), (0, z1), (w / 2 - .028, z1 - .003), (w / 2 - .010, z1 - .016), (w / 2, z0 + (z1 - z0) * .55), (w / 2, z0)]; V, C = [], []
        for i in range(N + 1):
            for y, z in P: r = 1 + (.0 if not zeb else .014 * (i % 2)); V.append((x0 + (x1 - x0) * i / N, y * r, z0 + (z - z0) * r)); C.append(np.array(col) * (1 if i % 2 or not zeb else .82))
        k = len(P); siatka(nn, mat, V, [(i * k + j, i * k + (j + 1) % k, i * k + k + (j + 1) % k, i * k + k + j) for i in range(N) for j in range(k)] + [tuple(range(k))[::-1], tuple(N * k + j for j in range(k))], C)
    cube(n, 'leather', (.022, .023, .025), (0, 0, .052), (1.16, .275, .022), .008); cube(n, 'chrome', (.42, .43, .45), (0, 0, .0645), (1.15, .262, .004), .001)
    segm(n, 'leather', -.115, .115, .268, .062, .128, (.025, .026, .028)); [cube(n, 'lakb', (.03, .03, .032), (-.088 + k * .0195, .134, .095), (.006, .006, .044), .001) for k in range(10)]; cube(n, 'lakb', (.012, .012, .012), (0, .1365, .095), (.21, .003, .052), .004)
    for s, L_ in ((-1, 'L'), (1, 'P')):
        nn = f'{n}_{L_}'; PIV[nn] = (0, 0, 0); x0, x1 = sorted((s * .118, s * .505)); segm(nn, 'szklo', x0, x1, .262, .066, .126, (.015, .10, .85), 1, 26)
        for k in range(5): x = s * (.155 + k * .076); cube(n, 'chrome', (.75, .76, .78), (x, 0, .094), (.050, .16, .036), .006)
        segm(n, 'szklo', *sorted((s * .508, s * .572)), .258, .066, .122, (.62, .64, .66)); cube(n, 'leather', (.022, .023, .025), (s * .582, 0, .085), (.018, .262, .062), .007)
        cube(n, 'leather', CZ_, (s * .47, 0, .024), (.055, .20, .042), .008); [cube(n, 'rubber', CZ_, (s * .47, y, .004), (.075, .06, .012), .004) for y in (-.08, .08)]; cube(n, 'chrome', (.45, .45, .47), (s * .505, 0, .008), (.010, .035, .055), .002)
    path(n, 'rubber', CZ_, [(.30, -.13, .050), (.31, -.17, .030), (.32, -.22, .006), (.32, -.30, .004)], .006, 6)
def strazpas(n):
    """naklejki rzutowane na karoserię suv-a, 3 mm nad lakierem"""
    I = json.load(open(A / 'modele.json')); raw = json.load(open(A / 'modele-mesh.json')); B = base64.b64decode(raw[0]); q = next(p for p in I['parts'] if p['node'] == 'suv' and p['mat'] == 'paint'); k = q['offset']; v = np.frombuffer(B, '<u2', q['verts'] * 3, k).reshape(-1, 3) * q['sk'] + q['p0']; k = (k + q['verts'] * 6 + 3) & ~3; k = (k + q['verts'] * 3 + 3) & ~3; k += q['verts'] * 4; t = np.frombuffer(B, '<u2', q['idx'], k).reshape(-1, 3)
    v = np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1); from mathutils.bvhtree import BVHTree; bv = BVHTree.FromPolygons([tuple(a) for a in v.tolist()], [tuple(a) for a in t.tolist()]); r = bv.ray_cast(Vector((.2, -.35, 3)), Vector((0, 0, -1))); print('dach suv w y=-.35:', r[0], flush=True)
    dx = Vector
    def rzut(p, kier, od):      # punkt płaski -> na blachę; gładzenie przez średnią z pięciu promieni
        P = []
        for a, b in ((0, 0), (.02, 0), (-.02, 0), (0, .02), (0, -.02)):
            o = {'x': (p[0] * 3, p[1] + a, p[2] + b), 'z': (p[0] + a, p[1] + b, 3), 'y': (p[0] + a, p[1] * 3, p[2] + b)}[kier]; d = {'x': (-np.sign(p[0]), 0, 0), 'z': (0, 0, -1), 'y': (0, -np.sign(p[1]), 0)}[kier]; h = bv.ray_cast(dx(o), dx(d))
            if h[0] is not None: P.append((h[0]['xyz'.index(kier)]))
            elif not (a or b): return None
        m = float(np.median(P)); m = float(np.mean([z for z in P if abs(z - m) < .02])); e = 1 if kier == 'z' else np.sign(p[0] if kier == 'x' else p[1]); w = list(p); w['xyz'.index(kier)] = m + e * od; return tuple(w)
    def pole(y0, y1, z0, z1, s, col, od=.0045):      # prostokąt na boku
        a, b = max(1, round((y1 - y0) / .05)), max(1, round((z1 - z0) / .035)); V = [rzut((s * 1., y0 + (y1 - y0) * i / a, z0 + (z1 - z0) * j / b), 'x', od) for i in range(a + 1) for j in range(b + 1)]
        if any(p is None or abs(p[0]) < .72 for p in V): return
        siatka(n, 'lakb', V, [(i * (b + 1) + j, (i + 1) * (b + 1) + j, (i + 1) * (b + 1) + j + 1, i * (b + 1) + j + 1)[::s] for i in range(a) for j in range(b)], col)
    ZO, NI = (.72, .50, .010), (.010, .055, .34); szw = (.84, -.16, -1.02); K = .132; y0 = -1.94; N_ = 28
    for s in (-1, 1):
        for i in range(N_):
            for r in range(2):
                a, b = y0 + i * K, y0 + (i + 1) * K; c = NI if (i + r) % 2 else ZO; w = [k for k in szw if a < k < b]
                if b > 1.76: continue
                for u0, u1 in ([(a, w[0] - .005), (w[0] + .005, b)] if w else [(a, b)]):
                    if u1 - u0 > .012: pole(u0, u1, .775 + r * .076, .775 + (r + 1) * .076, s, c)
    def napis(txt, wys, fn, kol, ciecia=.05, odst=1.06):
        cu = bpy.data.curves.new('t', 'FONT'); cu.body = txt; cu.font = bpy.data.fonts.load(str(FONTS / 'SairaCondensed-Bold.ttf')); cu.size = 1; cu.resolution_u = 4; cu.space_character = odst; o = bpy.data.objects.new('t', cu); sc.collection.objects.link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); v = wsp(me)
        cp = v[:, 1].max(); lo, hi = v.min(0), v.max(0); sk = wys / .70; import bmesh; b = bmesh.new(); b.from_mesh(me); b.transform(Matrix.Translation((-(lo[0] + hi[0]) / 2, 0, 0))); b.transform(Matrix.Scale(sk, 4)); W_ = (hi[0] - lo[0]) * sk
        for ax, a0, a1 in ((0, -W_ / 2, W_ / 2), (1, 0, wys * 1.25)):
            for c in np.arange(a0 + ciecia, a1, ciecia): bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(c, 0, 0) if ax == 0 else (0, c, 0), plane_no=(1, 0, 0) if ax == 0 else (0, 1, 0))
        b.to_mesh(me); b.free(); v = wsp(me); w = [fn(float(a), float(b_)) for a, b_, _ in v]; ok = [p is not None for p in w]; F = [tuple(p.vertices) for p in me.polygons if all(ok[i] for i in p.vertices)]; siatka(n, 'lakb', [p or (0, 0, 0) for p in w], F, kol); print('napis', txt, 'szerokość', round(W_, 2), 'gubione', ok.count(False), flush=True)
    for s in (-1, 1): napis('STRAŻ MIEJSKA', .20, lambda a, b, s=s: rzut((s * 1., -.16 + s * (a + .118), .515 + b), 'x', .0045), NI, .06)
    # maska: pas i napis czytany z przodu; klapa z tyłu
    napis('STRAŻ', .19, lambda a, b: rzut((-a, 1.66 - b, 0), 'z', .005), NI, .06, 1.12)
    for r in range(2):
        for i in range(12):
            x0, x1 = -.60 + i * .1, -.60 + (i + 1) * .1; z0 = .66 + r * .05; V = [rzut((x, -2., z), 'y', .005) for x in (x0, (x0 + x1) / 2, x1) for z in (z0, z0 + .05)]
            if all(V) and abs((x0 + x1) / 2) > .30: siatka(n, 'lakb', V, [(0, 2, 3, 1), (2, 4, 5, 3)], NI if (i + r) % 2 else ZO)
# ================= złota kość =================
def kosc(n):
    h = .0036; lo = (-.27, -.075, -.125); G = grid(lo, (.27, .075, .125), h); x, y, z = G[..., 0], G[..., 1], G[..., 2]
    f = cone(G, (-.17, 0, 0), (0, 0, .004), .047, .0335, (1, .88, 1)); f = smin(f, cone(G, (0, 0, .004), (.17, 0, 0), .0335, .047, (1, .88, 1)), .02)
    for s in (-1, 1):
        for t in (-1, 1): f = smin(f, cone(G, (s * .180, 0, t * .036), (s * .194, 0, t * .050), .044, .0465 if t > 0 else .043, (1, .86, 1)), .034)
        f = f + .002 * np.exp(-((np.abs(x) - .125) / .02) ** 2) * (z > 0)
    f += .0016 * (szum(G * 24) - .5) + .0009 * (szum(G * 70) - .5)
    for a, r, q, e, d in ((-.052, 1, .25, .9, 1), (-.030, 1, .10, .8, .8), (.012, 1, -.2, 1, 1), (.036, 1, -.35, .8, .7), (-.018, -1, .2, 1, 1), (.052, -1, -.1, .9, .8), (.078, 1, .15, .8, .6), (-.092, -1, .3, .7, .7)):      # ślady zębów: podłużne rowki
        c = np.array((a, 0, r * (.0385 + abs(a) * .05))); f = -smin(-f, cone(G, c + (-.004 * e, -.021, .0012 * r), c + (.010 * q + .004, .021, 0), .0082 * d, .0066 * d), .0025)
    def k(v): q = szum(v * 9) * .55 + szum(v * 38) * .45; zl = np.clip((.040 + np.abs(v[:, 0]) * .05 - np.hypot(v[:, 1], v[:, 2])) * 90, 0, 1) * (np.abs(v[:, 0]) < .11) * (np.abs(v[:, 2]) > .022); r_ = np.clip((q - .50) * 3.2 + zl * .5, 0, 1)[:, None]; b = np.array((.98, .62, .16)) * (1 - r_) + np.array((.72, .36, .065)) * r_; gl = np.clip((np.abs(v[:, 0]) - .11) / .1, 0, 1)[:, None] * .0; return b
    mesh_sdf(n, 'chrome', f.astype(np.float32), lo, h, k, .125)
# ================= boja =================
def boja(n):
    M_ = 40; R0 = .37; pr = [(.10, -.30), (.24, -.285), (.33, -.25), (.365, -.19), (.375, -.10), (.375, 0), (.374, .10), (.372, .22), (.371, .40), (.370, .60), (.369, .76), (.366, .90), (.352, 1.0), (.318, 1.075), (.255, 1.128), (.17, 1.158), (.08, 1.172), (.04, 1.175)]; zz = [p[1] for p in pr]; V = []
    gora = np.interp; zs = [pr[0][1]] + [z for a, b in zip(zz, zz[1:]) for z in ((a + b) / 2, b)]; zs = sorted(set(zs + [.352, .358, .652, .658])); n_z = len(zs)
    def pt(a, z):
        r = float(np.interp(z, zz, [p[0] for p in pr])); g = abs(sin(a * 4)); pas = math.exp(-((z - .505) / .055) ** 2) + math.exp(-((z + .035) / .03) ** 2) * .7; r *= 1 - .034 * (1 - g ** .45) * min(1, (1.18 - z) * 2 + .15); r -= .010 * pas - .0035 * (szum(np.array([[a * 3, z * 9, 1.]]))[0] - .5); mars = .0045 * sin(z * 95 + a * 3) * math.exp(-((g - .0) / .22) ** 2); return ((r + mars) * cos(a), (r + mars) * sin(a), z)
    P = [[pt(2 * pi * k / M_, z) for k in range(M_)] for z in zs]
    def brud(v, b): q = np.clip((.10 - v[:, 2]) / .22, 0, 1) * (.4 + .6 * szum(v * 14)); w = 1 - .30 * np.clip((szum(v * (5, 5, 1.2) + 4) - .62) * 5, 0, 1); return b * w[:, None] * (1 - q[:, None] * .75) + np.array((.03, .045, .018)) * q[:, None] * .75
    for lo_, hi_, mat, c in ((zs[0], .352, 'paint', (1, 1, 1)), (.352, .358, 'lakb', (.05, .05, .05)), (.358, .652, 'lakb', (.74, .74, .71)), (.652, .658, 'lakb', (.05, .05, .05)), (.658, zs[-1], 'paint', (1, 1, 1))):
        I = [i for i, z in enumerate(zs) if lo_ - 1e-6 <= z <= hi_ + 1e-6]; V = [p for i in I for p in P[i]]; siat = [(j * M_ + k, j * M_ + (k + 1) % M_, (j + 1) * M_ + (k + 1) % M_, (j + 1) * M_ + k) for j in range(len(I) - 1) for k in range(M_)]; maluj(siatka(n, mat, V, siat + ([tuple(range(M_))[::-1]] if lo_ == zs[0] else []), (1, 1, 1)), lambda v, c=c: brud(v, np.array(c)))
    for k in range(8):      # zgrzewy brytów
        a = k * pi / 4; path(n, 'lakb', (.80, .15, .02), [np.array(pt(a, z)) * (1.004, 1.004, 1) for z in (.0, .15, .34)], .0042, 4); path(n, 'lakb', (.80, .15, .02), [np.array(pt(a, z)) * (1.004, 1.004, 1) for z in (.67, .85, .99, 1.08, 1.14, 1.165)], .0042, 4)
    for z, w in ((.505, .040), (-.035, .034)):      # pasy z klamrą i uchwytami
        V = [np.array(pt(2 * pi * k / M_, z + dz)) * (rr, rr, 1) for dz, rr in ((-w / 2, 1.002), (-w / 2, 1.016), (w / 2, 1.016), (w / 2, 1.002)) for k in range(M_)]; siatka(n, 'tkan', V, [(j * M_ + k, j * M_ + (k + 1) % M_, (j + 1) * M_ + (k + 1) % M_, (j + 1) * M_ + k) for j in range(3) for k in range(M_)], (.02, .022, .026))
    for k in range(4):
        a = k * pi / 2 + pi / 8; e = np.array((cos(a), sin(a), 0)); s_ = np.array((-sin(a), cos(a), 0)); c = np.array(pt(a, .505)); cube(n, 'leather', (.03, .03, .034), c + e * .010, (.016, .075, .062), .004, (0, 0, a)); path(n, 'rubber', CZ_, [c + e * .016 + s_ * .055 + (0, 0, .0), c + e * .048 + s_ * .030, c + e * .052, c + e * .048 - s_ * .030, c + e * .016 - s_ * .055], .008, 4); torus(n, 'chrome', (.55, .55, .57), np.array(pt(a, -.035)) + e * .022 + (0, 0, -.03), .024, .0045, 'X', 20, 6)
    a = pi / 8; e = np.array((cos(a), sin(a), 0)); c = np.array(pt(a, .82)); tocz(n, 'leather', (.05, .05, .055), [(.030, -.004), (.030, .003), (.022, .006), (.020, .012), (0, .013)], 18, (0, 0, 0), 'X'); WSZ[-1].data.transform(Matrix.Translation(c) @ Matrix.Rotation(a, 4, 'Z'))
    # kotwiczenie pod wodą i lampa na szczycie
    path(n, 'rubber', (.05, .05, .055), [(0, 0, -.29), (.02, .01, -.42), (-.01, .02, -.60)], .011, 5); tocz(n, 'leather', (.022, .023, .025), [(.085, 1.160), (.085, 1.176), (.072, 1.186), (.058, 1.190)], 28); tocz(n, 'chrome', (.5, .5, .52), [(.060, 1.188), (.060, 1.198), (.052, 1.200)], 28); [cyl(n, 'leather', (.02, .02, .022), (.074 * cos(k * pi / 3), .074 * sin(k * pi / 3), 1.184), (.074 * cos(k * pi / 3), .074 * sin(k * pi / 3), 1.192), .006, 0, 6) for k in range(6)]
    PIV[f'{n}_lampa'] = (0, 0, 0); pr = [(.050, 1.199)] + [(.050 - .003 * (k % 2), 1.203 + k * .006) for k in range(9)] + [(.044, 1.262), (.030, 1.276), (.012, 1.283), (0, 1.284)]; tocz(f'{n}_lampa', 'szklo', (.95, .55, .06), pr, 28)
# ================= barka =================
def barka(n):
    L, B, H, D = 14., 5.5, .9, -.45; BU = farba((.045, .15, .25), .36, 9, 1.7)
    NX, NY = 26, 66; xs = np.linspace(-B / 2 + .05, B / 2 - .05, NX + 1); ys = np.linspace(-L / 2 + .05, L / 2 - .05, NY + 1); V = np.array([(x, y, H + .003 * sin(x * 5 + y * 2.3) * (abs(x) < 2.4)) for y in ys for x in xs])
    def pok(v): c = farba((.105, .120, .124), .40, 5, 2.6, (.115, .062, .036))(v); sp = np.minimum(np.abs((v[:, 1] + 7) % 2.32 - 1.16), 9); m = np.clip(1 - np.abs(sp - 1.16) / .14, 0, 1); k = np.clip(1 - np.abs(np.abs(v[:, 0]) - .8) / .35, 0, 1) * szum(v * (3, .5, 1)); c = c * (1 - .45 * m[:, None]) + np.array((.10, .04, .018)) * (.35 * m)[:, None]; return c * (1 - .4 * k[:, None]) + np.array((.19, .195, .19)) * (.35 * k)[:, None]
    maluj(siatka(n, 'lakb', V, [(j * (NX + 1) + i, j * (NX + 1) + i + 1, (j + 1) * (NX + 1) + i + 1, (j + 1) * (NX + 1) + i) for j in range(NY) for i in range(NX)], (1, 1, 1)), pok)
    # łezki blachy ryflowanej tylko tam, gdzie się chodzi: przy krawędziach
    V, F = [], []
    for y in np.arange(-L / 2 + .25, L / 2 - .2, .17):
        for x in (-2.55, -2.43, -2.31, 2.31, 2.43, 2.55): a = .7 if (round(y / .17) + round(x / .12)) % 2 else -.7; c, s = cos(a), sin(a); b = len(V); V += [(x + u * c - w * s, y + u * s + w * c, H + z) for u, w, z in ((-.035, 0, .001), (0, -.011, .001), (.035, 0, .001), (0, .011, .001), (0, 0, .008))]; F += [(b + i, b + (i + 1) % 4, b + 4) for i in range(4)]
    maluj(siatka(n, 'lakb', V, F, (1, 1, 1)), farba((.24, .26, .265), .4, 2))
    for y in np.arange(-L / 2 + 2.32, L / 2 - 1, 2.32): belk(n, 'lakb', (-B / 2 + .08, y, H + .001), (B / 2 - .08, y, H + .001), .022, .008, farba((.10, .085, .075), .5, y), 16, .003)      # spoiny
    # burty: dziób i rufa ścięte jak w pontonie, blachy lekko zapadnięte między wręgami
    zp = [(D, 1.35), (-.20, .80), (.10, .42), (.40, .16), (.70, .02), (H, 0)]
    for s in (-1, 1):
        V, F = [], []; ny = 37
        for z, c in zp:
            for k in range(ny): y = (-1 + 2 * k / (ny - 1)) * (L / 2 - c); wg = .012 * abs(sin((y + 7) * pi / .78)) * (abs(z - .3) < .6); V.append((s * (B / 2 - wg), y, z))
        F = [(j * ny + k, j * ny + k + 1, (j + 1) * ny + k + 1, (j + 1) * ny + k)[::s] for j in range(len(zp) - 1) for k in range(ny - 1)]; maluj(siatka(n, 'lakb', V, F, (1, 1, 1)), lambda v: np.where((v[:, 2] < .16)[:, None], farba((.26, .050, .030), .5, 1)(v) * (.45 + .4 * szum(v * 3))[:, None], BU(v)))
        V, F = [], []; nx = 9
        for z, c in zp: V += [(-B / 2 + B * k / (nx - 1), s * (L / 2 - c), z) for k in range(nx)]
        F = [(j * nx + k, j * nx + k + 1, (j + 1) * nx + k + 1, (j + 1) * nx + k)[::-s] for j in range(len(zp) - 1) for k in range(nx - 1)]; maluj(siatka(n, 'lakb', V, F, (1, 1, 1)), lambda v: np.where((v[:, 2] < .16)[:, None], farba((.26, .050, .030), .5, 1)(v) * .6, BU(v)))
        cyl(n, 'lakb', (.075, .055, .045), (s * B / 2, -L / 2 + .05, H - .045), (s * B / 2, L / 2 - .05, H - .045), .055, 0, 12); belk(n, 'rubber', (s * (B / 2 + .035), -L / 2 + .5, .52), (s * (B / 2 + .035), L / 2 - .5, .52), .10, .16, (.02, .02, .021), 1, .02); cyl(n, 'lakb', (.075, .055, .045), (-B / 2, s * L / 2, H - .045), (B / 2, s * L / 2, H - .045), .055, .0, 12); [cyl(n, 'rubber', (.022, .022, .024), (x, s * (L / 2 + .04), .30), (x, s * (L / 2 + .04), H - .06), .085, .02, 14) for x in (-2.2, -1.1, 0, 1.1, 2.2)]
        for y in (-5.0, -2.5, 0, 2.5, 5.0):      # opony na łańcuchach
            c = (s * (B / 2 + .17), y, .44); torus(n, 'rubber', (.040, .040, .042), c, .245, .098, M=20, m=8); [path(n, 'lakb', (.12, .06, .03), [(s * (B / 2 + .05), y + t * .20, H - .02), (s * (B / 2 + .14), y + t * .15, H - .11), (s * (B / 2 + .17), y + t * .05, .70)], .013, 4) for t in (-1, 1)]
        for t in (-1, 1):
            x, y = s * (B / 2 - .24), t * (L / 2 - 1.75); cube(n, 'lakb', (.035, .036, .038), (x, y, H + .012), (.26, .62, .024), .006)      # polery podwójne
            for u in (-.17, .17): tocz(n, 'lakb', (.030, .031, .033), [(.082, .02), (.072, .04), (.070, .25), (.088, .285), (.090, .30), (.078, .322), (0, .328)], 20, (x, y + u, H))
            for k in range(3): torus(n, 'tkan', (.42, .33, .20), (x + .004 * k, y + .17, H + .075 + k * .036), .088, .018, 'Z', 14, 5)
            path(n, 'tkan', (.30, .23, .14), [(x - s * .0, y + .255, H + .08), (x - s * .02, y + .40, H + .02), (x - s * .10, y + .62, H + .018), (x - s * .03, y + .80, H + .018)], .018, 7)
            # niskie poręcze w narożnikach
            P = [(s * (B / 2 - .10), t * (L / 2 - .98)), (s * (B / 2 - .10), t * (L / 2 - .12)), (s * (B / 2 - .62), t * (L / 2 - .12))]; ZL = farba((.75, .48, .03), .30, s + t * 3, 9)
            for q in P: maluj(cyl(n, 'lakb', (1, 1, 1), (*q, H), (*q, H + .84), .024, 0, 12), ZL); cyl(n, 'lakb', (.05, .05, .05), (*q, H), (*q, H + .012), .055, .003, 14)
            for z in (.44, .84): maluj(path(n, 'lakb', (1, 1, 1), [(*P[0], H + z), (P[1][0], P[1][1] - t * .10, H + z), (*P[1], H + z), (P[1][0] - s * .10, P[1][1], H + z), (*P[2], H + z)], .021, 5), ZL)
    for x, y in ((1.45, -4.2), (-1.45, 4.2)): tocz(n, 'lakb', (.05, .055, .058), [(.29, .004), (.29, .012), (.26, .014), (0, .014)], 36, (x, y, H)); torus(n, 'lakb', (.11, .07, .05), (x, y, H + .010), .30, .007, 'Z', 36, 5); cube(n, 'lakb', (.02, .02, .02), (x, y, H + .016), (.16, .03, .006), .002)
    p = (-(B / 2 - .10), L / 2 - .12); cyl(n, 'lakb', (.08, .085, .09), (*p, H + .8), (*p, H + 1.85), .022, 0, 12); path(n, 'lakb', (.08, .085, .09), [(*p, H + 1.83), (p[0], p[1], H + 1.95), (p[0] + .10, p[1] - .10, H + 1.96)], .016, 5); lp = (p[0] + .12, p[1] - .12, H + 1.90); tocz(n, 'lakb', (.04, .042, .045), [(.030, .075), (.052, .062), (.070, .030), (.072, .006), (.064, .004)][::-1] + [(0, .078)], 22, lp); PIV[f'{n}_lampa'] = (0, 0, 0); tocz(f'{n}_lampa', 'szklo', (1, .72, .36), [(.0, -.070), (.030, -.062), (.048, -.040), (.056, -.010), (.056, .008)], 22, lp); [path(n, 'chrome' if 0 else 'lakb', (.30, .30, .31), [(lp[0] + .060 * cos(a), lp[1] + .060 * sin(a), lp[2] + .004), (lp[0] + .066 * cos(a), lp[1] + .066 * sin(a), lp[2] - .045), (lp[0], lp[1], lp[2] - .080)], .003, 4) for a in (0, pi / 2, pi, 3 * pi / 2)]
# ================= rampy =================
def rampa_(n, DL, SZ, WY):
    a = math.atan2(WY, DL); ZL = farba((.60, .39, .02), .26, 2, 7); ST = farba((.16, .18, .20), .34, 6, 5); NZ = 26 if DL < 5 else 36; na = lambda y, d=0: (y - d * sin(a), (y + DL / 2) * WY / DL + d * cos(a)); up = (0, -sin(a), cos(a)); gr = .021
    # poszycie z ciemnej sklejki szalunkowej: arkusze ze szparami, starte koleiny i kratka
    arki = np.linspace(-DL / 2 + .10, DL / 2, 4 if DL < 5 else 6); NX = 11
    def skl(z):
        def f(v): x, y = v[:, 0], v[:, 1]; q = szum(v * (3, 5, 3) + z * 5); kr = .5 + .5 * szum(v * (40, 40, 9)); k = np.exp(-((np.abs(x) - .54) / .16) ** 2) + .7 * np.exp(-(x / .13) ** 2); b = np.array((.060, .044, .034)) * (.62 + .7 * q)[:, None]; st_ = np.clip(k * (.25 + 1.0 * szum(v * (6, 1.5, 6) + 2)) - .28, 0, .75)[:, None]; b = b * (1 - st_) + np.array((.170, .142, .112)) * (.7 + .5 * kr)[:, None] * st_; return b
        return f
    for i, (y0, y1) in enumerate(zip(arki, arki[1:])):
        for s in (-1, 1):
            x0, x1 = sorted((s * .003, s * SZ / 2)); ny = max(4, round((y1 - y0) / .15)); X = np.linspace(x0, x1, NX + 1); V = [(x, *na(y, gr)) for y in np.linspace(y0 + .003, y1 - .003, ny + 1) for x in X]; w = NX + 1; top = len(V); V += [(p[0], p[1] + gr * sin(a), p[2] - gr * cos(a)) for p in V]
            F = [(j * w + k, j * w + k + 1, (j + 1) * w + k + 1, (j + 1) * w + k) for j in range(ny) for k in range(NX)]; ob = [k for k in range(w)] + [j * w + NX for j in range(1, ny + 1)] + [ny * w + k for k in range(NX - 1, -1, -1)] + [j * w for j in range(ny - 1, 0, -1)]; F += [(p, p + top, q + top, q) for p, q in zip(ob, ob[1:] + ob[:1])] + [(0 + top, ny * w + top, ny * w + NX + top, NX + top)]; b = skl(i * 2 + s); maluj(siatka(n, 'lakb', V, F, (1, 1, 1)), lambda v, b=b: b(v))
            for y in np.linspace(y0 + .06, y1 - .06, 3): [tocz(n, 'chrome' if na(y)[1] < 1.15 else 'lakb', (.42, .43, .45), [(.009, 0), (.007, .0022), (0, .0025)], 5, (x, *na(y, gr))) for x in (x0 + .05, x1 - .05)]
    for s in (-1, 1):
        for k in range(int((DL - .3) / .16)):
            y0 = -DL / 2 + .16 + k * .16; V = [(s * (SZ / 2 - .004 - .14 * i / 3), *na(y0 + .16 * j / 3 + .05 * i / 3, gr + .0022)) for j in range(4) for i in range(4)]; c = (.72, .47, .02) if k % 2 else (.022, .022, .023)
            maluj(siatka(n, 'lakb', V, [(j * 4 + i, j * 4 + i + 1, j * 4 + i + 5, j * 4 + i + 4)[::-s] for j in range(3) for i in range(3)], (1, 1, 1)), lambda v, c=c: np.array(c) * (1 - .8 * np.clip(szum(v * (17, 11, 9)) * 3.2 - 1.9, 0, 1))[:, None] + np.array((.12, .10, .08)) * (.8 * np.clip(szum(v * (17, 11, 9)) * 3.2 - 1.9, 0, 1))[:, None])
    # stalowy najazd i ceownik na krawędzi wybicia
    V = [(x, *q) for q in (na(-DL / 2 - .06, 0) if 0 else (-DL / 2 - .10, .002), na(-DL / 2 + .02, gr + .003), na(-DL / 2 + .14, gr + .004), na(-DL / 2 + .14, gr - .002)) for x in np.linspace(-SZ / 2, SZ / 2, 13)]; maluj(siatka(n, 'lakb', V, [(j * 13 + k, j * 13 + k + 1, j * 13 + 14 + k, j * 13 + 13 + k) for j in range(3) for k in range(12)], (1, 1, 1)), farba((.20, .20, .205), .42, 4, 8))
    o = belk(n, 'lakb', (-SZ / 2 - .01, *na(DL / 2 - .015, -.028)), (SZ / 2 + .01, *na(DL / 2 - .015, -.028)), .05, .094, ZL, 12, .006, up)
    # rama: dwie podłużnice i środkowa, legary, słupki z zastrzałami, stopy
    for x in (-SZ / 2 + .04, 0, SZ / 2 - .04): belk(n, 'lakb', (x, *na(-DL / 2 + .16, -.040)), (x, *na(DL / 2 - .04, -.040)), .06, .08, ST, 4, .008); belk(n, 'lakb', (x, -DL / 2 + .30, .035), (x, DL / 2 - .02, .035), .06, .06, ST, 4, .008)
    for y in np.linspace(-DL / 2 + .7, DL / 2 - .12, NZ // 4): belk(n, 'tkan', (-SZ / 2 + .02, *na(y, -.115)), (SZ / 2 - .02, *na(y, -.115)), .055, .07, drewno((.27, .205, .145), y), 5, .005) if na(y)[1] > .30 else None
    sl = [y for y in np.linspace(-DL / 2 + 1.2, DL / 2 - .06, 4 if DL < 5 else 6)]
    for j, y in enumerate(sl):
        h = na(y)[1] - .10
        for x in (-SZ / 2 + .04, 0, SZ / 2 - .04): belk(n, 'lakb', (x, y, .05), (x, y, h), .06, .06, ST, 2, .008, (0, 1, 0)); cube(n, 'lakb', (.07, .06, .055), (x, y, .006), (.16, .16, .012), 0)
        if h > .55: belk(n, 'lakb', (-SZ / 2 + .06, y + .034, .10), (SZ / 2 - .06, y + .034, h - .05), .045, .008, ST, 3, .001, (0, 1, 0)); belk(n, 'lakb', (SZ / 2 - .06, y + .044, .10), (-SZ / 2 + .06, y + .044, h - .05), .045, .008, ST, 3, .001, (0, 1, 0))
    for (y0, y1) in zip(sl, sl[1:]):
        for s in (-1, 1): belk(n, 'lakb', (s * (SZ / 2 - .002), y0, .08), (s * (SZ / 2 - .002), y1, na(y1)[1] - .14), .05, .008, ST, 3, .001, (1, 0, 0))
    # ścianka od czoła z desek i pas ostrzegawczy
    nd = int((WY - .22) / .155)
    for k in range(nd): z = .10 + k * .155; belk(n, 'tkan', (-SZ / 2 + .03, DL / 2 + .004, z + .065), (SZ / 2 - .03 - .02 * (k % 2), DL / 2 + .004 + .003 * (k % 3), z + .065), .135, .022, drewno((.225, .175, .13), k + 20), 6, .003, (0, 1, 0)); [cyl(n, 'lakb', (.25, .25, .26), (x, DL / 2 + .012, z + .065 + t * .035), (x, DL / 2 + .021, z + .065 + t * .035), .007, 0, 6) for x in (-SZ / 2 + .07, 0, SZ / 2 - .07) for t in (-1, 1)]
    for k in range(int(SZ / .2)): x = -SZ / 2 + .1 + k * .2; belk(n, 'lakb', (x - .098, DL / 2 + .017, WY - .135), (x + .098, DL / 2 + .017, WY - .135), .13, .012, farba((.66, .43, .02) if k % 2 else (.70, .70, .67), .24, k, 9), 2, .001, (0, 1, 0))
# ================= pies =================
def pies(n):
    h = .0072; vx = np.array; H = {}
    kl = lambda G, sk: (szum(G * sk) - .5)
    def futro(G, f, am=.0032, kier=(26, 9, 16)): return f + am * .45 * (szum(G * vx(kier) * 3.6) - .5) + am * .75 * (szum(G * vx(kier) * 6.7 + 3) - .5)
    # umaszczenie: r = jasność, g = domieszka drugiego koloru, b = 0; osobne kolory (nos, oczy) są w innych materiałach
    def siersc(czesc):
        def f(v):
            x, y, z = v.T; q = szum(v * (30, 9, 18)) * .5 + szum(v * (75, 24, 45) + 5) * .5; m = np.zeros(len(v)); g = lambda d, w: np.clip(.5 - d / w, 0, 1); pl = (szum(v * 7 + 11) - .5) * .06
            if czesc == 'tulow': m = np.maximum(g(z - .325 + pl + np.clip(-y, 0, 1) * -.16, .035) * g(np.abs(x) - .062, .03), g(np.hypot(x * 1.0, (z - .40) * .9) - .058 + pl, .03) * (y > .10)); m = np.maximum(m, g(np.hypot(y - .24, (z - .47) * 1.0) - .055 + pl, .03) * (np.abs(x) < .075)); jas = 1 - .42 * g(.455 - z + pl * 1.5, .06) * (y < .22)
            elif czesc == 'glowa': m = np.maximum(g(np.abs(x) - .012 - np.clip(.585 - z, 0, 1) * .1 + pl * .15, .012) * (y > .33), g(.402 - y + (z - .575) * .25 + pl * .3, .018)); m = np.maximum(m, g(z - .532 + pl * .4, .022)); jas = 1 - .5 * g(.012 - np.abs(np.abs(x) - .040) * 1 + 0 * z, .02) * 0 - .35 * np.clip((np.abs(x) - .050) * 28, 0, 1) * (z > .585)
            elif czesc == 'ogon': m = g(np.hypot(y + .435, z - .615) - .055, .03); jas = 1 - .25 * g(.50 - z, .05)
            elif czesc == 'przod': m = g(z - .165 + pl, .03); jas = np.ones(len(v))
            else: m = g(z - .085 + pl, .025); jas = np.ones(len(v)) - .12 * (z > .30)
            return np.stack([np.clip((.72 + .50 * q) * jas, 0, 1), np.clip(m, 0, 1), 0 * q], 1)
        return f
    # tułów: klatka, grzbiet, podkasany brzuch, zad i szyja z kryzą
    lo = (-.17, -.40, .22); G = grid(lo, (.17, .38, .64), h); f = cone(G, (0, .155, .375), (0, -.02, .388), .114, .114, (.82, 1, 1.12)); f = smin(f, cone(G, (0, -.02, .412), (0, -.20, .430), .102, .088, (.86, 1, 1)), .06); f = smin(f, cone(G, (0, -.20, .425), (0, -.285, .405), .082, .066, (.98, 1, 1)), .04)
    f = smin(f, cone(G, (0, .215, .365), (0, .19, .32), .052, .045, (1, 1, 1.1)), .05); f = smin(f, cone(G, (0, .15, .425), (0, .235, .500), .094, .076, (.80, 1, 1)), .06); f = smin(f, cone(G, (0, .235, .500), (0, .262, .540), .074, .062, (.88, 1, 1)), .03); f = smin(f, cone(G, (0, .245, .44), (0, .255, .49), .044, .040), .04)
    for s in (-1, 1): f = smin(f, cone(G, (s * .050, .125, .450), (s * .070, .165, .335), .064, .060, (.70, 1, 1)), .05); f = smin(f, cone(G, (s * .050, -.235, .410), (s * .070, -.200, .345), .074, .072, (.72, 1, 1)), .05)
    f = smin(f, cone(G, (0, .07, .487), (0, -.17, .497), .014, .012), .035); f = smin(f, cone(G, (0, -.275, .435), (0, -.335, .462), .030, .022), .03); mesh_sdf(n, 'cloth', futro(G, f, .0045).astype(np.float32), lo, h, siersc('tulow'), .11)
    # obroża
    c0, d0 = vx((0, .220, .487)), vx((0, .72, .69)); d0 = d0 / np.linalg.norm(d0); e1 = vx((1., 0, 0)); e2 = np.cross(d0, e1); N_ = 40; from mathutils.bvhtree import BVHTree; me = WSZ[-1].data; bv = BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [tuple(q.vertices) for q in me.polygons]); P = []
    for k in range(N_): e = e1 * cos(k * 2 * pi / N_) + e2 * sin(k * 2 * pi / N_); P.append(max((bv.ray_cast(Vector(c0 + d0 * w + e * .2), Vector(-e))[3] or .12) * -1 + .2 for w in (-.010, 0, .010)))
    P = np.array(P); P = (np.roll(P, 1) + P * 2 + np.roll(P, -1)) / 4; V = [c0 + d0 * w + (e1 * cos(k * 2 * pi / N_) + e2 * sin(k * 2 * pi / N_)) * (P[k] + g) for w, g in ((-.011, -.002), (-.0105, .0035), (.0105, .0035), (.011, -.002)) for k in range(N_)]; siatka(n, 'leather', V, [(j * N_ + k, j * N_ + (k + 1) % N_, (j + 1) * N_ + (k + 1) % N_, (j + 1) * N_ + k) for j in range(3) for k in range(N_)], (.22, .035, .025)); p = c0 - e2 * (P[N_ // 4 if e2[2] < 0 else 3 * N_ // 4] + .006) if (c0 - e2 * (P[N_ // 4 if e2[2] < 0 else 3 * N_ // 4] + .006))[1] > c0[1] else c0 + e2 * (P[N_ // 4 if e2[2] < 0 else 3 * N_ // 4] + .006); cyl(n, 'chrome', (.62, .60, .52), p + (0, .003, -.020), p + (0, .007, -.0195), .0125, .001, 18); torus(n, 'chrome', (.55, .55, .56), p + (0, .003, -.004), .007, .0014, 'X', 14, 5)
    # głowa: czaszka, stop, kufa, policzki, żuchwa, fafle, oczodoły, uszy załamane w połowie
    g_ = f'{n}_glowa'; PIV[g_] = (0, .275, .555); h2 = .0040; lo = (-.115, .22, .455); G = grid(lo, (.115, .505, .715), h2); f = cone(G, (0, .315, .598), (0, .345, .598), .0585, .054, (1.0, 1, .95)); f = smin(f, cone(G, (0, .255, .545), (0, .30, .585), .056, .050, (.9, 1, 1)), .03); f = smin(f, cone(G, (0, .385, .578), (0, .446, .567), .036, .0265, (.92, 1, .88)), .022)
    f = smin(f, cone(G, (0, .37, .600), (0, .448, .5800), .0165, .0125), .014); f = smin(f, cone(G, (0, .350, .548), (0, .428, .5400), .0235, .0145, (1, 1, .8)), .014)
    for s in (-1, 1): f = smin(f, cone(G, (s * .036, .330, .570), (s * .030, .365, .562), .027, .020), .018); f = smin(f, cone(G, (s * .024, .372, .6125), (s * .036, .356, .6185), .0105, .010), .012); f = -smin(-f, cone(G, (s * .0290, .3895, .6000), (s * .0405, .3820, .5985), .0085, .0085), .008); f = smin(f, cone(G, (s * .0125, .440, .5560), (s * .0165, .405, .5530), .0125, .0140, (.8, 1, 1)), .010); f = smin(f, cone(G, (s * .036, .305, .637), (s * .050, .300, .652), .022, .016, (1, .6, 1)), .016)
    f = -smin(-f, np.maximum(np.abs(G[..., 2] - (.5475 + .012 * np.clip((.43 - G[..., 1]) / .08, -1, 1) ** 2 * -1)) - .0011, np.maximum(.378 - G[..., 1], .0085 - np.abs(G[..., 0]) * 1.0 - .0085 * (G[..., 1] > .44))), .0018) if 0 else -smin(-f, np.maximum(np.abs(G[..., 2] - .5445 - np.clip(.452 - G[..., 1], 0, 1) * -.02) - .0014, .384 - G[..., 1]), .003)
    fl = futro(G, f, .0020, (30, 14, 26)); mesh_sdf(g_, 'cloth', fl.astype(np.float32), lo, h2, siersc('glowa'), .12)
    for s in (-1, 1):
        # ucho: płat z grubością, nasada stoi, czubek opada do przodu
        U = [((.032, .306, .636), .000, .026), ((.040, .303, .654), .004, .0265), ((.048, .306, .669), .004, .025), ((.056, .317, .676), .003, .021), ((.062, .331, .671), .002, .016), ((.066, .341, .659), .000, .009), ((.068, .345, .651), 0, .003)]; V = []
        for i, (c, wk, sz) in enumerate(U):
            c = vx(c); d = vx(U[min(i + 1, 6)][0]) - vx(U[max(i - 1, 0)][0]); d /= np.linalg.norm(d); bk = vx((.86, -.50, .0)); bk = bk - d * (bk @ d); bk /= np.linalg.norm(bk); nr = np.cross(d, bk)
            for gx in (.0035, -.0035): [V.append((c + bk * u * sz + nr * (gx * (1 - .8 * abs(u)) + wk * (u * u - .4))) * vx((s, 1, 1))) for u in np.linspace(-1, 1, 7)]
        F = []
        for i in range(6):
            for k in range(6): a = i * 14 + k; F += [(a, a + 1, a + 15, a + 14), (a + 7, a + 21, a + 22, a + 8)]
            F += [(i * 14, i * 14 + 14, i * 14 + 21, i * 14 + 7), (i * 14 + 6, i * 14 + 13, i * 14 + 27, i * 14 + 20)]
        if s < 0: F = [q[::-1] for q in F]
        o = siatka(g_, 'cloth', V, F, (1, 1, 1)); w_ = o.modifiers if 0 else None; ob = bpy.data.objects.new('u', o.data); sc.collection.objects.link(ob); ob.modifiers.new('s', 'SUBSURF').levels = 1; me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(ob); WSZ.remove(o); bpy.data.objects.remove(o)
        import bmesh; b = bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free()
        while me.color_attributes: me.color_attributes.remove(me.color_attributes[0])
        maluj(obj(g_, 'cloth', me, (1, 1, 1)), lambda v: np.stack([.50 + .3 * szum(v * 60), 0 * v[:, 0], 0 * v[:, 0]], 1))
        # oko: gałka, tęczówka, źrenica, powieki
        c = vx((s * .0315, .3790, .5995)); od_ = vx((s * .52, .84, .10)); od_ /= np.linalg.norm(od_); bm(g_, 'lakb', (.16, .070, .022), lambda: O.primitive_uv_sphere_add(segments=14, ring_count=8, radius=.0098, location=c + od_ * .0012)); bm(g_, 'szklo', (.002, .002, .002), lambda: O.primitive_uv_sphere_add(segments=12, ring_count=6, radius=.0060, location=c + od_ * .0060)); b1 = np.cross(od_, (0, 0, 1)); b1 /= np.linalg.norm(b1); b2 = np.cross(b1, od_)
        for zn, ug in ((1, .0066), (-1, .0062)): path(g_, 'leather', (.018, .013, .011), [c + od_ * .0072 + b1 * .0092 * u * -1 + b2 * zn * ug * (1 - u * u) for u in (-1, -.5, 0, .5, 1)], .0021, 4)
    # nos z nozdrzami i wargi
    lo = (-.028, .435, .540); G = grid(lo, (.028, .492, .600), .0021); f = cone(G, (-.0065, .4685, .5760), (.0065, .4685, .5760), .0115, .0115, (1.05, .85, .95)); f = smin(f, cone(G, (0, .468, .567), (0, .464, .558), .0070, .0045), .006); f = np.maximum(f, .452 - G[..., 1])
    for s in (-1, 1): f = -smin(-f, cone(G, (s * .0068, .4815, .5755), (s * .0135, .4745, .5735), .0034, .0024), .002)
    f = -smin(-f, np.maximum(np.abs(G[..., 0]) - .0006, .474 - G[..., 1]), .0015); mesh_sdf(g_, 'leather', f.astype(np.float32), lo, .0021, (.014, .012, .012), .22); path(g_, 'leather', (.020, .012, .011), [(-.0245, .392, .5445), (-.0215, .425, .5445), (-.012, .452, .5450), (0, .4605, .5475), (.012, .452, .5450), (.0215, .425, .5445), (.0245, .392, .5445)], .0026, 6)
    for o in WSZ:
        if o['node'] == g_: o.data.transform(Matrix.Translation((0, .243, .537)) @ Matrix.Scale(1.13, 4) @ Matrix.Rotation(-.10, 4, 'X') @ Matrix.Translation((0, -.275, -.558)))
    PIV[g_] = (0, .243, .537)
    # ogon: sierp z dłuższym włosem od spodu
    o_ = f'{n}_ogon'; PIV[o_] = (0, -.315, .455); lo = (-.07, -.50, .40); G = grid(lo, (.07, -.26, .70), .0068); K_ = [((0, -.300, .448), .026), ((0, -.355, .478), .027), ((0, -.405, .522), .031), ((0, -.432, .572), .031), ((0, -.430, .618), .024), ((0, -.408, .652), .010)]; f = np.full(G.shape[:3], 9.)
    for (a, ra), (b, rb) in zip(K_, K_[1:]): f = smin(f, cone(G, a, b, ra, rb, (.80, 1, 1)), .012)
    mesh_sdf(o_, 'cloth', futro(G, f, .0085, (18, 14, 14)).astype(np.float32), lo, .0068, siersc('ogon'), .22)
    # łapy: łopatka–łokieć–nadgarstek oraz biodro–kolano–staw skokowy, stopy z palcami
    def lapa(G, x, y, r=.021):
        f = cone(G, (x, y - .008, .026), (x, y + .018, .021), .0215, .0205, (1.08, 1, .92))
        for t, (u, w) in enumerate(((-.0165, .026), (-.0060, .036), (.0060, .036), (.0165, .026))): f = smin(f, cone(G, (x + u * .8, y + .012, .0205), (x + u, y + w, .0125), .0100, .0092, (.95, 1, 1)), .0045)
        return f
    def pazury(nn, x, y): [path(nn, 'leather', (.025, .021, .018), [(x + u, y + w + .006, .0145), (x + u * 1.05, y + w + .0125, .0125), (x + u * 1.08, y + w + .0165, .0065)], .0026, 3) for u, w in ((-.0165, .026), (-.0060, .036), (.0060, .036), (.0165, .026))]
    for s, L_ in ((-1, 'L'), (1, 'P')):
        x = s * .074; hl = .0060; nn = f'{n}_uP{L_}'; PIV[nn] = (x, .155, .350); lo = (x - .075, .02, .185); G = grid(lo, (x + .075, .27, .43), hl); f = cone(G, (x - s * .010, .160, .350), (x + s * .002, .110, .275), .050, .036, (.62, 1, 1)); f = smin(f, cone(G, (x, .112, .285), (x, .092, .262), .029, .018), .015); f = smin(f, cone(G, (x + s * .004, .112, .270), (x, .120, .215), .0305, .0235, (.85, 1, 1)), .02); mesh_sdf(nn, 'cloth', futro(G, f, .0030).astype(np.float32), lo, hl, siersc('przod'), .14)
        nn = f'{n}_lP{L_}'; PIV[nn] = (x, .110, .265); lo = (x - .05, .045, -.004); G = grid(lo, (x + .05, .205, .32), .0052); f = cone(G, (x, .110, .272), (x, .124, .180), .0290, .0205, (.86, 1, 1)); f = smin(f, cone(G, (x, .124, .180), (x, .129, .092), .0200, .0165, (.92, 1, 1)), .012); f = smin(f, cone(G, (x, .130, .098), (x, .132, .090), .0195, .0190), .010); f = smin(f, cone(G, (x, .129, .088), (x, .142, .032), .0158, .0168), .012); f = smin(f, lapa(G, x, .150), .012); f = np.maximum(futro(G, f, .0022), .002 - G[..., 2]); mesh_sdf(nn, 'cloth', f.astype(np.float32), lo, .0052, siersc('przod'), .14); pazury(nn, x, .150)
        x = s * .071; nn = f'{n}_uT{L_}'; PIV[nn] = (x, -.225, .400); lo = (x - .085, -.36, .175); G = grid(lo, (x + .085, -.10, .49), hl); f = cone(G, (x - s * .012, -.230, .385), (x + s * .004, -.180, .285), .070, .043, (.60, 1, 1)); f = smin(f, cone(G, (x, -.265, .365), (x + s * .004, -.235, .285), .046, .034, (.62, 1, 1)), .03); f = smin(f, cone(G, (x + s * .006, -.172, .275), (x + s * .004, -.205, .228), .036, .029, (.76, 1, 1)), .02); mesh_sdf(nn, 'cloth', futro(G, f, .0034).astype(np.float32), lo, hl, siersc('tyl'), .14)
        nn = f'{n}_lT{L_}'; PIV[nn] = (x, -.180, .272); lo = (x - .055, -.355, -.004); G = grid(lo, (x + .055, -.12, .32), .0052); f = cone(G, (x + s * .005, -.182, .272), (x + s * .003, -.262, .180), .034, .0205, (.80, 1, 1)); f = smin(f, cone(G, (x, -.262, .180), (x, -.302, .138), .0200, .0135, (.85, 1, 1)), .014); f = smin(f, cone(G, (x, -.312, .142), (x, -.298, .120), .0125, .0150), .010); f = smin(f, cone(G, (x, -.296, .124), (x, -.276, .036), .0155, .0150, (.92, 1, 1)), .012); f = smin(f, lapa(G, x, -.258), .012); f = np.maximum(futro(G, f, .0022), .002 - G[..., 2]); mesh_sdf(nn, 'cloth', f.astype(np.float32), lo, .0052, siersc('tyl'), .14); pazury(nn, x, -.258)
rob('dron', dron, .6); rob('belka', belka, .3); rob('strazpas', strazpas); rob('kosc', kosc, .5); rob('boja', boja, .8); rob('barka', barka, .8); rob('rampa', lambda n: rampa_(n, 4., 2.4, 1.25)); rob('rampa2', lambda n: rampa_(n, 6., 3., 2.)); rob('pies', pies)
# lżejsze wersje do oglądania z daleka
import collections
_g = collections.OrderedDict(); [_g.setdefault((o['node'], o['mat']), []).append(o) for o in list(WSZ)]
for (nd, mt), os_ in _g.items():
    tn = nd.split('_')[0]
    if tn == 'strazpas' and 0: continue
    od = len(WSZ)
    for o in os_:
        nv = len(o.data.polygons); prog = 14 if tn in ('barka', 'rampa', 'rampa2') else 20
        if tn in ('barka', 'rampa', 'rampa2', 'boja') and max(o.data.vertices, key=lambda v: 0) and np.ptp(wsp(o.data), 0).max() < .06: continue      # śruby i drobiazgi znikają
        r_ = min(1, max(.16 if tn == 'pies' else .22, prog / nv)); c = o.copy(); c.data = o.data.copy(); sc.collection.objects.link(c); c.modifiers.new('d', 'DECIMATE').ratio = r_; me = bpy.data.meshes.new_from_object(c.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(c)
        if not len(me.polygons): continue
        me.transform(Matrix.Translation((0, 60, 0))); k = bpy.data.objects.new(o.name + '~', me); k['node'] = nd + '~'; k['mat'] = mt; WSZ.append(k); PIV[nd + '~'] = tuple(np.array(PIV[nd]) + (0, 60, 0))
i0 = _z.index("PIV = dict(body", _b); i1 = _z.index('\n', i0); _e = _z[_b:i0] + _z[i1:]; _e = _e.replace('primitive_plane_add(size=8, location=(0, 0, -.005))', 'primitive_plane_add(size=600, location=(0, 0, -.005))').replace('rider-mesh.json', 'rekwizyty-mesh.json').replace('rider.json', 'rekwizyty.json').replace("mat not in ('fur', 'cloth')", "mat not in ('fur', 'cloth', 'tkan')").replace("f'rider{i}.png'", "f'rek{i}.png'").replace("fur=(.75, 0, 0)", "lakb=(.3, 0, 1), tkan=(.9, 0, 0), szklo=(.05, 0, 1)").replace("for o in WSZ: sc.collection.objects.link(o)", "for o in WSZ: sc.collection.objects.link(o)\nbpy.context.view_layer.update()")
_p = _e.index('# ---- podgląd ----'); exec(_e[:_p])
