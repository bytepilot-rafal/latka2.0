"""Łatka na czterech łapach: tułów, trzyczłonowe nogi ze stawami i ta sama sierść co w rider.py. Głowa, ogon i chusta zostają z motoru (rider-mesh.json).
Użycie: python latka4.py <fonty> <web/assets> <roboczy> [--preview]   →   latka4.json, latka4-mesh.json. Przód: +Y, ziemia: z = 0."""
from pathlib import Path
_s = (Path(__file__).parent / 'rider.py').read_text(); _c = lambda a, b: _s[_s.index(a):_s.index(b)]
exec(_s[:_s.index('# ---- nadwozie')]); exec(_c('WHITE, SP, NOS', 'def lapa(p)')); WZ_ = ['']
exec(_c('def psia_lapa', 'for s in (-1, 1): psia_lapa').replace("'dog'", 'WZ_[0]'))
# --- tułów: głęboka klatka, podkasany brzuch, umięśniony zad, szyja podniesiona do przodu ---
BARK, LOK, NAD = (.098, .175, .485), (.104, .135, .315), (.100, .150, .110)      # staw barkowy, łokieć, nadgarstek
BIO, KOL, SKO = (.092, -.300, .520), (.116, -.215, .330), (.104, -.385, .180)      # biodro, kolano, staw skokowy
SZY = (0, .345, .845)      # tu siada głowa
lo, h = (-.26, -.56, .28), .0088; P = grid(lo, (.26, .56, .98), h); S_ = P.copy(); S_[..., 0] = np.abs(S_[..., 0])
f = cone(S_, (0, .150, .535), (0, -.02, .560), .158, .140, (.90, 1, 1.06)); f = smin(f, cone(S_, (0, -.02, .575), (0, -.27, .590), .122, .118, (1, 1, .98)), .06); f = smin(f, cone(S_, (0, .16, .470), (0, .05, .470), .092, .095, (.9, 1, 1)), .05)
f = smin(f, cone(S_, (0, .205, .625), (0, .300, .760), .128, .100), .07); f = smin(f, cone(S_, (0, .300, .760), (0, .352, .880), .100, .088), .05)      # szyja
f = smin(f, cone(S_, (.070, .150, .640), (.092, .195, .490), .070, .066, (.72, 1, 1)), .045); f = smin(f, cone(S_, (.060, -.255, .600), (.082, -.300, .500), .098, .088, (.8, 1, 1)), .05); f = smin(f, cone(S_, (0, -.33, .640), (0, -.415, .628), .062, .046), .04)      # łopatki, uda, nasada ogona
mesh_sdf('tulow', 'fur', f, lo, h, spots(lambda p: .005 if p[1] > .27 else .012 if p[1] > .12 else .026, lambda p: .030 if p[1] > .12 else .026, 8, 1800), .8)
pas = lambda pl, w, lim: np.maximum(np.maximum(f - .008, -(f + .006)), np.maximum(np.abs(pl) - w, lim))
mesh_sdf('tulow', 'leather', np.minimum(pas(P[..., 1] - .045 + (P[..., 2] - .55) * .12, .017, P[..., 2] - 9), pas((P[..., 1] - .225) * .80 - (P[..., 2] - .62) * .60, .015, np.maximum(.40 - P[..., 2], P[..., 2] - .80))), lo, h, (.012, .012, .014), .3)
kc = np.array([0, .325, .800]); ax = np.array([0, .40, .917]); rr = P - kc; al = rr @ ax; ra = np.linalg.norm(rr - al[..., None] * ax, axis=-1); an = np.arctan2(P[..., 0], P[..., 1] - .32)
mesh_sdf('tulow', 'cloth', np.sqrt((ra - .100) ** 2 + (al * .55) ** 2) - .025 - .005 * np.sin(an * 5 + al * 90) - .003 * np.sin(an * 11), lo, h, (.62, .02, .025), .5)
# --- nogi: każdy człon osobno, na końcach kuliste stawy, żeby przy zginaniu nie było szpar ---
rz = lambda p: .024
def czlon(n, seg, k, seed):
    p = np.concatenate([np.array([a, b]) for a, b, *_ in seg]); m = max(max(s_[2:4]) for s_ in seg) + .03; lo = p.min(0) - m; h = .0072; G = grid(lo, p.max(0) + m, h); d = None
    for a, b, r1, r2, sq in seg: c_ = cone(G, a, b, r1, r2, sq); d = c_ if d is None else smin(d, c_, k)
    mesh_sdf(n, 'fur', d, lo, h, spots(rz, lambda p: .017 if p[2] > .3 else .012, seed, 500), .8)
PIV = dict(tulow=(0, -.06, .56))
for s, L in ((-1, 'L'), (1, 'P')):
    m = lambda p: np.array(p) * [s, 1, 1]; o = (1, 1, 1); a, b, c = map(m, (BARK, LOK, NAD))
    czlon('pu' + L, [(a, a * .35 + b * .65, .064, .047, (.8, 1, 1)), (a * .35 + b * .65, b, .047, .041, o)], .02, 31 + s); czlon('pl' + L, [(b, b * .4 + c * .6, .040, .029, o), (b * .4 + c * .6, c, .029, .030, o)], .015, 41 + s)
    WZ_[0] = 'ps' + L; psia_lapa(s, (.100, .172, .050), (.06, 1, 0), (.100, .150, .110), 0)
    PIV.update({'pu' + L: a, 'pl' + L: b, 'ps' + L: c}); a, b, c = map(m, (BIO, KOL, SKO))
    czlon('tu' + L, [(a, a * .4 + b * .6, .094, .066, (.72, 1, 1)), (a * .4 + b * .6, b, .066, .050, (.9, 1, 1))], .03, 51 + s); czlon('tl' + L, [(b, b * .45 + c * .55, .049, .034, o), (b * .45 + c * .55, c, .032, .027, (.9, 1, 1))], .02, 61 + s)
    WZ_[0] = 'ts' + L; d = m((.104, -.355, .062)); czlon('ts' + L, [(c, d, .029, .028, (.95, 1, 1))], .02, 71 + s); psia_lapa(s, (.104, -.325, .050), (.04, 1, 0), (.104, -.352, .085), 0); PIV.update({'tu' + L: a, 'tl' + L: b, 'ts' + L: c})
PIV = {k: tuple(map(float, v)) for k, v in PIV.items()}
_k = _c('# ---- AO do wierzchołków', "PIV = dict(body"); _e = _s[_s.index("blob = b''; hdr = []"):_s.index('# ---- podgląd')].replace('c[:, 3] = ao.reshape(-1, 4)[:, 0]', "c[:, 3] = np.maximum(ao.reshape(-1, 4)[:, 0], .62 if mat == 'fur' else 0)").replace('rider-mesh.json', 'latka4-mesh.json').replace('rider.json', 'latka4.json').replace("json.dump(dict(parts=hdr,", "json.dump(dict(szyja=[SZY[0], SZY[2], -SZY[1]], ogon=[0, .640, .405], parts=hdr,")
exec(_k); exec(_e)
if '--preview' in sys.argv:
    exec(_s[_s.index("    rough = dict("):_s.index("    for i, (p, cel, ob_)")].replace('\n    ', '\n')[4:])
    for i, (p, cel, ob_) in enumerate((((2.2, .15, .75), (0, 0, .45), 75), ((1.5, 1.9, .9), (0, 0, .45), 75), ((-1.3, -1.9, 1.0), (0, 0, .45), 75))): co.location = p; cu.lens = ob_; co.rotation_euler = (Vector(cel) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = str(WORK / f'latka4_{i}.png'); bpy.ops.render.render(write_still=True)
