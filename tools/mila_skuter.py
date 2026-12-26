"""Kotka Mila na skuterze: siedząca wersja modelu z mila.py. Głowa, uszy, powieki, źrenice i ogon są te same, tułów i łapy ulepione od nowa pod jazdę: siad na kanapie, przednie łapy na kierownicy, tylne na podestach.
Użycie: python mila_skuter.py <fonty> <web/assets> <roboczy> [--preview]   →   mila-skuter.json, mila-skuter-mesh.json. Układ skutera: przód +Y, ziemia z = 0. Łapy w spoczynku zwisają pionowo, grę obchodzi tylko długość członów."""
from pathlib import Path
_m = (Path(__file__).parent / 'mila.py').read_text(); _z = lambda a, b: _m[_m.index(a):_m.index(b)]
exec(_m[:_m.index('# ---------------- tułów')])
exec(_z('def lapka(', 'PIV = dict(')); PIV = {}
o = (1, 1, 1); SIO, KAR = np.array([0, -.300, .700]), np.array([0, -.065, 1.120]); OS = (KAR - SIO) / np.linalg.norm(KAR - SIO); FR = np.array([0, OS[2], -OS[1]])
# ---------------- tułów: siedzący kot, pełny brzuch, biały śliniak ----------------
def ctul2(v):
    q = v - SIO; u, w_, a = q @ OS, q @ FR, np.abs(v[:, 0]); w = .012 * szum(v, 22, 41) + .005 * szum(v, 90, 42); c = siersc(v, (-w_ - .085) / .05 * (a < .09) * .9 + .12, pregi(v, u + .22 * w_, 70, 7)); c = mx(c, RUDY, .28 * st(w_ - .02, .08))
    b = st(w_ - .028 + w - .55 * np.clip(a - .055, 0, .2), .016) * st(.42 - u + w, .03); b = np.maximum(b, st(w_ + .015 + w, .02) * st(u - .33, .03) * st(.115 - a + w, .02)); b = np.maximum(b, st(u - .425 + w, .02)); return mx(c, BIEL * (1 + .02 * szum(v, 60, 44))[:, None], b)
lo, h = (-.23, -.56, .50), .0078; P = grid(lo, (.23, .16, 1.26), h); S_ = P.copy(); S_[..., 0] = np.abs(S_[..., 0]); T = lambda u, w, x=0.: tuple(SIO + OS * u + FR * w + [x, 0, 0])
f = cone(S_, T(.02, .000), T(.17, .012), .150, .148, (1.02, 1, 1)); f = smin(f, cone(S_, T(.17, .012), T(.33, .004), .140, .112, (1.02, 1, 1)), .07); f = smin(f, cone(S_, T(.33, .004), T(.455, .012), .106, .084), .06)
f = smin(f, cone(S_, T(.30, .045), T(.38, .045), .066, .056), .05); f = smin(f, cone(S_, T(.365, -.012, .055), T(.300, .02, .070), .058, .050, (.8, 1, 1)), .045); f = smin(f, cone(S_, T(-.02, .01, .075), T(-.03, .09, .090), .096, .084, (.85, 1, 1)), .05); f = smin(f, cone(S_, T(-.04, -.10), T(-.01, -.155), .060, .044), .05)
mesh_sdf('tulow', 'fur', f, lo, h, ctul2, .7); PIV.update(mied=(0, -.30, .70), tulow=tuple(SIO))
# ---------------- łapy ----------------
def cz(n, seg, k, kol, extra=None): czlon(n, seg, k, kol, extra)
def knoga(z0, ku, seed):      # bury z pręgami, biel od z0 w dół
    def f(v): w = .012 * szum(v, 24, seed) + .005 * szum(v, 90, seed + 1); c = siersc(v, 0 * v[:, 2] + .10, pregi(v, v[:, 2], 80, seed + 2)); return mx(c, BIEL * (1 + .02 * szum(v, 60, seed))[:, None], st(z0 + w - v[:, 2], .014))
    return f
def pieszczota(s, x, y, z, r, dl):      # miękka łapa z czterema palcami, palce w przód; z = środek łapy
    def f(G, d):
        d = smin(d, cone(G, (x, y - .02, z), (x, y + dl, z - .006), r * .92, r, (1, 1, .84)), .022)
        for dx, dy in ((-.030, .030), (-.011, .046), (.011, .046), (.030, .030)): d = smin(d, cone(G, (x + dx, y + dl + dy - .020, z - .008), (x + dx, y + dl + dy, z - .015), .0190, .0172, (.9, 1, 1)), .007)
        return d
    return f
BAR, LAM, LAP = np.array([.098, -.098, 1.045]), .225, .215; BIOD, UDO, GOL = np.array([.092, -.265, .715]), .290, .275
for s, L in ((-1, 'L'), (1, 'R')):
    a = BAR * [s, 1, 1]; b = a - [0, 0, LAM]; c = b - [0, 0, LAP]; K = knoga(a[2] - LAM - .06, 0, 60 + s)
    czlon('ra' + L, [(a, a * .4 + b * .6, .058, .043, (.9, 1, 1)), (a * .4 + b * .6, b, .043, .037, o)], .02, K); czlon('pr' + L, [(b, b * .5 + c * .5, .037, .031, o), (b * .5 + c * .5, c, .031, .030, o)], .015, K)
    czlon('dl' + L, [(c, c + [0, .004, -.012], .031, .032, o), (c + [-.06, -.05, -.05], c + [.06, .10, .02], .001, .001, o)], .015, knoga(9, 0, 62 + s), pieszczota(s, c[0], c[1], c[2] - .012, .040, .030)); PIV.update({'ra' + L: a, 'pr' + L: b, 'dl' + L: c})
    a = BIOD * [s, 1, 1]; b = a - [0, 0, UDO]; c = b - [0, 0, GOL]; K = knoga(a[2] - UDO - .16, 0, 70 + s)
    czlon('ud' + L, [(a, a * .5 + b * .5, .100, .076, (.80, 1, 1)), (a * .5 + b * .5, b, .076, .050, (.9, 1, 1))], .03, K); czlon('go' + L, [(b, b * .5 + c * .5, .050, .036, o), (b * .5 + c * .5, c, .036, .029, o)], .02, K)
    czlon('st' + L, [(c, c + [0, .01, -.02], .030, .034, o), (c + [-.06, -.05, -.07], c + [.06, .17, .02], .001, .001, o)], .02, knoga(9, 0, 72 + s), pieszczota(s, c[0], c[1], c[2] - .022, .040, .085)); PIV.update({'ud' + L: a, 'go' + L: b, 'st' + L: c})
# ---------------- głowa i ogon z oryginału, przesunięte na nowe miejsce ----------------
n0 = len(WSZ); exec(_z('# ---------------- głowa: okrągła', 'PIV = {k: tuple(map(float')); dG, dO = KAR + [0, .010, .020] - np.array(SZY), np.array([0, -.418, .712]) - [0, -.425, .590]; RN = {'zrP': 'zrR', 'poP': 'poR', 'ucP': 'ucR'}
for w in WSZ[n0:]: n = w['node']; d = dO if n.startswith('og') else dG; w.data.transform(Matrix.Translation(Vector([float(q) for q in d]))); w['node'] = RN.get(n, n)
for n in list(PIV):
    if n == 'glowa' or n[:2] in ('zr', 'po', 'uc', 'og'): PIV[RN.get(n, n)] = tuple(np.array(PIV.pop(n)) + (dO if n[:2] == 'og' else dG))
PIV = {k: tuple(map(float, v)) for k, v in PIV.items()}
_k = _c('# ---- AO do wierzchołków', "PIV = dict(body"); _e = _s[_s.index("blob = b''; hdr = []"):_s.index('# ---- podgląd')].replace('c[:, 3] = ao.reshape(-1, 4)[:, 0]', "c[:, 3] = np.maximum(ao.reshape(-1, 4)[:, 0], .60 if mat in ('fur', 'cloth') else .8)").replace('rider-mesh.json', 'mila-skuter-mesh.json').replace('rider.json', 'mila-skuter.json')
exec(_k); exec(_e)
if '--preview' in sys.argv:
    exec(_s[_s.index("    rough = dict("):_s.index("    for i, (p, cel, ob_)")].replace('\n    ', '\n')[4:])
    for i, (p, cel, ob_) in enumerate((((2.0, .9, 1.3), (0, -.1, .85), 60), ((.35, 2.4, 1.1), (0, .0, .85), 70), ((-1.3, -1.8, 1.5), (0, -.2, .85), 60))): co.location = p; cu.lens = ob_; co.rotation_euler = (Vector(cel) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = str(WORK / f'ms_{i}.png'); bpy.ops.render.render(write_still=True)
