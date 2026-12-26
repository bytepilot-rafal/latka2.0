"""Pływające po Zalewie: kajaki, łódka wiosłowa, ponton motorowy, skuter wodny, żaglówka pod żaglami i siedzący człowiek z ruchomymi rękami. Użycie: python wodniacy.py <fonty> <web/assets> <roboczy> [--preview]
Korzysta z brył i zapisu z modele.py. Przód: +Y, Z w górę, linia wody z = 0. Ręce to osobne kości ułożone wzdłuż -Z od barku i od łokcia; gra prowadzi je do dłoni na wiośle albo kierownicy."""
import sys
from pathlib import Path
_p = Path(__file__).parent; _s = (_p / 'modele.py').read_text(); __file__ = str(_p / 'modele.py')
exec(_s[:_s.index('# ================= auta')]); exec(_s[_s.index('# ================= łódki'):_s.index("motorowka('lodka', False)")])
TYPY = ['kajak', 'kajak2', 'wiosl', 'rib', 'skuter', 'zaglp', 'wod', 'wkaj', 'wwio']; OX = {n: 12. * i for i, n in enumerate(TYPY)}; SKORA = (.52, .29, .20); DR = (.34, .19, .09)
def koniec(n, od, **piv): PIV[n] = (OX[n], 0, 0); [PIV.__setitem__(f'{n}_{k}', (OX[n] + v[0], v[1], v[2])) for k, v in piv.items()]; przesun(od, OX[n])
def pierscienie(node, mat, R, kol, konce=True):
    m = len(R[0]); V = [p for r in R for p in r]; F = [(i * m + j, i * m + (j + 1) % m, i * m + m + (j + 1) % m, i * m + m + j) for i in range(len(R) - 1) for j in range(m)]
    f0 = [np.array(V[i], float) for i in F[m // 4]]; nn = np.cross(f0[1] - f0[0], f0[3] - f0[0]); F = F if nn @ (np.mean(f0, 0) - np.mean(np.array(R[:2], float), (0, 1))) > 0 else [q[::-1] for q in F]
    if konce: F += [tuple(range(m))[::-1], tuple(range((len(R) - 1) * m, len(R) * m))]
    siatka(node, mat, V, F, kol)
# ---- kajaki: smukły kadłub, wklęsły pokład, kokpit z fartuchem, linki i luki ----
def kajak(node, L, B, kok):
    od = len(WSZ); R = []; K = []
    for i in range(33):
        u = -1 + i / 16; w = max(.012, B * (1 - abs(u) ** 2.3) ** .85); pd = .19 + .13 * abs(u) ** 3 + (.05 * u ** 4 if u > 0 else 0); dn = -.09 + .27 * abs(u) ** 6
        R.append([(w * math.cos(a), u * L / 2, pd + (.055 * (1 - abs(u) ** 2)) * math.sin(a) ** 1.3 if math.sin(a) >= 0 else pd - (pd - dn) * abs(math.sin(a)) ** .62) for a in (k * math.pi / 9 for k in range(18))]); K += [(1, 1, 1) if 0 <= k <= 9 else ((.86, .86, .84) if k in (10, 17) else (.70, .70, .68)) for k in range(18)]
    pierscienie(node, 'paint', R, K)
    for y in kok:
        V = [(.245 * math.sin(a), y + .40 * math.cos(a) * (1.06 if math.cos(a) > 0 else .92), .255 + .02 * math.cos(a)) for a in (k * math.pi / 12 for k in range(25))]; path(node, 'rubber', (.02, .02, .022), V, .016, 6)
        r = [[(rx * math.sin(a), y - .03 + ry * math.cos(a), z) for a in (k * math.pi / 10 for k in range(20))] for rx, ry, z in ((.245, .40, .265), (.215, .33, .285), (.175, .20, .36), (.170, .150, .47))]; pierscienie(node, 'cloth', r, (.045, .045, .05), False)
    for y in (L * .33, -L * .34): bm(node, 'rubber', (.03, .03, .033), lambda: O.primitive_cylinder_add(vertices=24, radius=.115, depth=.03, location=(0, y, .245 + .02), scale=(1, 1.35, 1)))
    for s in (-1, 1): path(node, 'rubber', (.05, .05, .055), [(s * .15, L * .20, .247), (s * .12, L * .28, .25), (-s * .12, L * .36, .25), (0, L * .46, .30)], .006, 3)
    path(node, 'rubber', (.65, .1, .05), [(0, L * .47, .33), (0, L * .488, .36), (0, L * .497, .33)], .008, 3); path(node, 'rubber', (.65, .1, .05), [(0, -L * .47, .31), (0, -L * .488, .34), (0, -L * .497, .31)], .008, 3); koniec(node, od)
kajak('kajak', 4.5, .30, (-.12,)); kajak('kajak2', 5.4, .35, (.72, -.86))
def goly(*a):      # sam kadłub, bez relingu, odbijaczy i listwy
    global bm, path, cyl; z = bm, path, cyl; bm = path = cyl = lambda *q, **w: None; r = kadlub(*a); bm, path, cyl = z; return r
# ---- łódka wiosłowa: ławki, wręgi, dulki ----
od = len(WSZ); t, bw, zs, y = goly('wiosl', 3.9, .74, .44, .86, .05, .10)
for yy, q in ((.42, .66), (-1.45, .66)): cube('wiosl', 'tkan', DR, (0, yy, .30), (q * 2, .24, .035), .008); cube('wiosl', 'tkan', DR, (0, yy, .20), (.05, .16, .18), .004)
for s in (-1, 1): path('wiosl', 'tkan', DR, [(s * (bw[i] + .008), y[i], zs[i] - .02) for i in range(0, len(t), 2)], .024, 5)
for k in range(5): cube('wiosl', 'tkan', (.28, .16, .08), ((k - 2) * .17, -.45, .125), (.14, 1.9, .018), .003)
for s in (-1, 1): cyl('wiosl', 'chrome', (.5, .5, .52), (s * .72, .02, .42), (s * .72, .02, .56), .012, 0, 8); torus('wiosl', 'chrome', (.5, .5, .52), (s * .72, .02, .58), .035, .009, 'X', 14, 5)
koniec('wiosl', od)
# ---- ponton motorowy ----
od = len(WSZ); t, bw, zs, y = goly('rib', 4.4, .72, .20, .995, .02, .16); tub = [(-.93, -2.55, .33), (-.95, -1.6, .33), (-.95, -.2, .35), (-.93, .8, .38), (-.80, 1.6, .44), (-.50, 2.25, .52), (0, 2.55, .57), (.50, 2.25, .52), (.80, 1.6, .44), (.93, .8, .38), (.95, -.2, .35), (.95, -1.6, .33), (.93, -2.55, .33)]
path('rib', 'paint', (.42, .43, .45), tub, .235, 16); [bm('rib', 'rubber', (.03, .03, .033), lambda s=s: O.primitive_cone_add(vertices=16, radius1=.235, radius2=.10, depth=.34, location=(s * .93, -2.71, .33), rotation=(math.pi / 2, 0, 0))) for s in (-1, 1)]
path('rib', 'rubber', (.03, .03, .033), [(p[0] * 1.245, p[1] + (.23 if p[1] > 2.4 else .10 if p[1] > 1.5 else 0), p[2]) for p in tub], .03, 6); path('rib', 'cloth', (.06, .06, .065), [(p[0] * 1.02, p[1], p[2] + .236) for p in tub[1:-1]], .012, 4)
cube('rib', 'lakb', (.60, .60, .58), (0, .52, .52), (.62, .42, .72), .05); cube('rib', 'lakb', (.05, .05, .055), (0, .33, .86), (.54, .10, .16), .02, (.5, 0, 0)); siatka('rib', 'szklo', [(-.30, .66, .88), (.30, .66, .88), (.26, .50, 1.22), (-.26, .50, 1.22)], [(0, 1, 2, 3)], (.02, .025, .03)); path('rib', 'chrome', (.6, .6, .62), [(-.31, .66, .86), (-.27, .49, 1.24), (.27, .49, 1.24), (.31, .66, .86)], .014, 6)
torus('rib', 'leather', CZ_, (0, .20, .92), .16, .015, 'Y', 22, 6); cyl('rib', 'chrome', (.4, .4, .42), (0, .20, .92), (0, .36, .88), .02, 0, 8); cube('rib', 'leather', (.05, .052, .06), (0, -.45, .42), (.52, .80, .50), .06); cube('rib', 'leather', (.05, .052, .06), (0, -.88, .80), (.50, .10, .34), .04)
for s in (-1, 1): path('rib', 'chrome', (.6, .6, .62), [(s * .62, -2.2, .40), (s * .58, -2.15, 1.45), (s * .35, -2.12, 1.62), (0, -2.12, 1.64)], .024, 8)
silnik('rib', -2.42, .52); koniec('rib', od)
# ---- skuter wodny ----
od = len(WSZ); R, K = [], []
for i in range(25):
    u = -1 + i / 12; yy = u * 1.55; w = .56 * (1 - max(0, (u - .1) / .9) ** 2.4) ** .7 + .01; gz = .30 + .16 * max(0, u) ** 1.5; dz = -.14 + .34 * max(0, u) ** 3; R.append([(w * .55, yy, gz + .04), (w * .92, yy, gz + .02), (w, yy, gz - .05), (w * .96, yy, gz - .12), (w * .62, yy, dz * .5 + .02), (0, yy, dz), (-w * .62, yy, dz * .5 + .02), (-w * .96, yy, gz - .12), (-w, yy, gz - .05), (-w * .92, yy, gz + .02), (-w * .55, yy, gz + .04), (0, yy, gz + .05)]); K += [(1, 1, 1)] * 2 + [(.05, .05, .055)] * 2 + [(.7, .7, .7)] * 5 + [(.05, .05, .055)] + [(1, 1, 1)] * 2
pierscienie('skuter', 'paint', R, K); R = []
for u in np.linspace(0, 1, 13): yy = .05 + 1.38 * u; w = .30 * (1 - max(0, u - .35) ** 1.6 * 1.7); z = .34 + .50 * math.sin(min(1, u * 2.6 + .25) * math.pi / 2) * (1 - max(0, u - .30) ** 1.5 * 1.35); R.append([(w * math.cos(a), yy, .30 + (z - .30) * max(0, math.sin(a)) ** .7) for a in (k * math.pi / 10 for k in range(11))])
pierscienie('skuter', 'paint', R, [(1, 1, 1) if 2 < k % 11 < 8 else (.09, .09, .10) for k in range(13 * 11)]); R = []
for u in np.linspace(0, 1, 12): yy = -1.18 + 1.28 * u; w = .19 - .03 * math.sin(u * math.pi); z = .70 - .06 * math.sin(u * math.pi * 1.2) + (.10 * max(0, .35 - u)); R.append([(w * (1.12 if math.sin(a) < .3 else 1) * math.cos(a), yy, .32 + (z - .32) * max(0, math.sin(a)) ** .45) for a in (k * math.pi / 10 for k in range(11))])
pierscienie('skuter', 'leather', R, (.035, .036, .042)); path('skuter', 'chrome', (.12, .12, .13), [(-.36, .20, .98), (-.20, .30, .99), (0, .34, .93), (.20, .30, .99), (.36, .20, .98)], .017, 8); [cyl('skuter', 'rubber', CZ_, (s * .24, .272, .985), (s * .38, .185, .98), .023, .004, 10) for s in (-1, 1)]
cube('skuter', 'leather', CZ_, (0, .36, .90), (.18, .16, .12), .03); siatka('skuter', 'szklo', [(-.20, .62, .80), (.20, .62, .80), (.15, .46, .98), (-.15, .46, .98)], [(0, 1, 2, 3)], (.02, .025, .03)); [cube('skuter', 'leather', (.05, .05, .055), (s * .36, -.45, .335), (.20, 1.5, .02), .006) for s in (-1, 1)]; koniec('skuter', od)
# ---- żaglówka pod żaglami; żagle są osobnym węzłem, żeby przeszły na drugą burtę ----
od = len(WSZ); t, bw, zs, y = goly('zaglp', 5.2, .92, .50, .62, .16, .16); [path('zaglp', 'rubber', (.10, .11, .13), [(s * (bw[i] + .006), y[i], zs[i] - .02) for i in range(0, len(t), 2)], .018, 4) for s in (-1, 1)]; cyl('zaglp', 'chrome', (.60, .61, .63), (0, .75, .5), (0, .75, 7.2), .042, 0, 10, .028)
for a, b in (((0, .75, 6.6), (0, y[-1] - .08, zs[-1] + .03)), ((0, .75, 6.7), (.86, .35, .55)), ((0, .75, 6.7), (-.86, .35, .55))): path('zaglp', 'chrome', (.4, .4, .42), [a, b], .006, 4)
cube('zaglp', 'lakb', (.62, .62, .6), (0, y[0] - .06, .18), (.04, .30, .85), .012); path('zaglp', 'tkan', DR, [(0, y[0] - .02, .62), (.05, y[0] + .9, .72)], .016, 6)
def zagiel(rog_a, rog_b, gora, brzuch, liny, wyc=0., kol=(.86, .86, .83)):
    n, m = 14, 10; V, F, C = [], [], []; a, b, g = map(lambda q: np.array(q, float), (rog_a, rog_b, gora))
    for i in range(n + 1):
        h = i / n; L_ = a + (g - a) * h; P_ = b + (g - b) * h + np.array([0, -wyc * math.sin(math.pi * h), 0])
        for j in range(m + 1): u = j / m; p = L_ + (P_ - L_) * u; k = brzuch * (1 - h * .75) * (4 * u * (1 - u)) * (1 + .5 * (1 - 2 * u)) * (.35 + .65 * min(1, h * 5)); p = p + np.array([k + .35 * h * u * brzuch, 0, 0]); V.append(p); C.append(tuple(np.array(kol) * (.90 if any(abs(h - q) < .5 / n for q in liny) else 1)))
    siatka('zaglp_zag', 'leather', V, [(i * (m + 1) + j, i * (m + 1) + j + 1, (i + 1) * (m + 1) + j + 1, (i + 1) * (m + 1) + j) for i in range(n) for j in range(m)], C)
BO = (.72, -1.55, 1.12); zagiel((.03, .72, 1.15), BO, (.03, .74, 7.0), .30, (.25, .45, .65, .83), .28); zagiel((.0, 2.52, .80), (.60, .42, .95), (.02, .95, 5.7), .24, (.4, .7)); cyl('zaglp_zag', 'chrome', (.55, .56, .58), (0, .74, 1.10), (BO[0], BO[1] - .05, BO[2] - .04), .03, 0, 8); path('zaglp_zag', 'cloth', (.10, .12, .3), [(.45, -.8, 1.08), (.12, -1.1, .55)], .008, 4)
koniec('zaglp', od, zag=(0, .75, 0))
# ================= siedzący człowiek w kamizelce; środek układu: siedzenie =================
od = len(WSZ); n = 'wod'; h = .013; lo = (-.34, -.28, -.12); G = grid(lo, (.34, .30, .66), h); f = cone(G, (0, 0, .03), (0, -.01, .30), .150, .150, (1.12, .82, 1)); f = smin(f, cone(G, (0, -.01, .30), (0, .0, .46), .165, .100, (1.10, .72, 1)), .06); f = smin(f, cone(G, (-.150, .0, .425), (.150, .0, .425), .066, .066), .06); f = smin(f, cone(G, (0, -.01, .48), (0, 0, .50), .062, .055), .03); mesh_sdf('wod_tulow', 'tkan', f.astype(np.float32), lo, h, (.085, .095, .13), .22)
f = cone(G, (0, .0, .10), (0, -.005, .36), .168, .172, (1.10, .84, 1)); f = np.maximum(f, .07 - G[..., 2]); f = np.maximum(f, G[..., 2] - .455 + .9 * np.maximum(0, .10 - np.abs(G[..., 0]))); f = np.maximum(f, -cone(G, (-.24, 0, .40), (.24, 0, .40), .085, .085)) if False else f
f = np.maximum(f, np.abs(G[..., 0]) - .172); mesh_sdf('wod_tulow', 'cloth', (f - .012).astype(np.float32), lo, h, lambda v: np.where(((np.abs(v[:, 2] - .17) < .016) | (np.abs(v[:, 2] - .29) < .016))[:, None], (.10, .10, .11), np.where((np.abs(v[:, 0]) < .008)[:, None] & (v[:, 1] > 0)[:, None], (.05, .05, .055), (1, 1, 1))), .30)
hg = .0062; dz = .405 - 1.42; lo = (-.17, -.19, 1.44); G = grid(lo, (.17, .22, 1.86), hg); f = cone(G, (0, -.012, 1.685), (0, .002, 1.680), .092, .088, (.86, 1.02, 1.08)); f = smin(f, cone(G, (0, .022, 1.625), (0, .042, 1.582), .058, .038), .035); f = smin(f, cone(G, (0, -.01, 1.46), (0, -.01, 1.60), .055, .052), .025); f = smin(f, cone(G, (0, .086, 1.672), (0, .108, 1.634), .0075, .0115, (.9, 1, 1)), .010)
for s in (-1, 1): f = smin(f, cone(G, (s * .083, -.005, 1.660), (s * .086, -.012, 1.632), .015, .010, (.5, 1, 1)), .008); f = smin(f, cone(G, (s * .014, .084, 1.685), (s * .046, .070, 1.686), .0085, .007), .010); f = -smin(-f, cone(G, (s * .024, .100, 1.662), (s * .042, .094, 1.661), .0125, .0125, (1, 1, .85)), .008)
f = smin(f, cone(G, (-.017, .083, 1.598), (.017, .083, 1.598), .0068, .0068), .004); lo2 = (lo[0], lo[1], lo[2] + dz)
def cg(v): c = np.tile(SKORA, (len(v), 1)).astype(float); u = np.hypot(v[:, 0] * .42, v[:, 2] - dz - 1.5965) < .0095; c[u & (v[:, 1] > .05)] = (.42, .19, .16); return c
mesh_sdf('wod_tulow', 'leather', f.astype(np.float32), lo2, hg, cg, .45); g_ = cone(G, (0, -.018, 1.70), (0, -.012, 1.695), .099, .098, (.90, 1.02, 1.06)); mesh_sdf('wod_tulow', 'tkan', np.maximum(g_, np.where(G[..., 1] > .035, 1.73 - G[..., 2], 1.63 - G[..., 2])).astype(np.float32), lo2, hg, (.10, .06, .035), .3)
for s in (-1, 1): [bm('wod_tulow', 'lakb', k_, lambda: O.primitive_uv_sphere_add(segments=10, ring_count=6, radius=r_, location=(p_[0], p_[1], p_[2] + dz))) for k_, p_, r_ in (((.62, .58, .54), (s * .0325, .0735, 1.6612), .0125), ((.05, .035, .025), (s * .0322, .0818, 1.6612), .0058))]
# czapka z daszkiem: kolor kamizelki przyciemniony
g_ = np.maximum(cone(G, (0, -.012, 1.705), (0, -.008, 1.705), .106, .105, (.92, 1.02, 1.04)), 1.722 - G[..., 2]); g_ = np.minimum(g_, np.maximum(cone(G, (0, .07, 1.722), (0, .150, 1.712), .085, .060, (1, 1, .10)), .02 - G[..., 1])); mesh_sdf('wod_tulow', 'cloth', g_.astype(np.float32), lo2, hg, (.55, .55, .55), .3)
for s in (-1, 1):      # nogi: na siedzeniu, kolana w górę, stopy oparte
    lo = (s * .12 - .17, -.16, -.40); G = grid(lo, (s * .12 + .17, .86, .30), .014); f = cone(G, (s * .085, .0, .035), (s * .12, .41, .13), .088, .064); f = smin(f, cone(G, (s * .12, .41, .13), (s * .11, .58, -.24), .062, .045), .03); mesh_sdf('wod_nogi', 'tkan', f.astype(np.float32), lo, .014, (.055, .075, .14), .22); mesh_sdf('wod_nogi', 'tkan', np.maximum(cone(G, (s * .11, .58, -.285), (s * .115, .74, -.30), .050, .040, (.9, 1, 1)), -.335 - G[..., 2]).astype(np.float32), lo, .014, (.55, .55, .54), .25)
    N = 'l' if s < 0 else 'p'; bx = s * 1.0      # kości rąk leżą obok, na osi -Z
    lo = (bx - .09, -.09, -.34); G = grid(lo, (bx + .09, .09, .09), .012); mesh_sdf(f'wod_{N}g', 'tkan', cone(G, (bx, 0, 0), (bx, 0, -.27), .062, .047).astype(np.float32), lo, .012, (.085, .095, .13), .25)
    lo = (bx - .08, -.09, -1.42); G = grid(lo, (bx + .08, .09, -.93), .0105); mesh_sdf(f'wod_{N}d', 'tkan', cone(G, (bx, 0, -1), (bx, 0, -1.21), .046, .034).astype(np.float32), lo, .0105, (.085, .095, .13), .25); mesh_sdf(f'wod_{N}d', 'leather', smin(cone(G, (bx, 0, -1.20), (bx, .004, -1.275), .028, .036, (1, .8, 1)), cone(G, (bx, .02, -1.25), (bx, .036, -1.30), .018, .014), .015).astype(np.float32), lo, .0105, SKORA, .4)
koniec('wod', od, tulow=(0, 0, 0), nogi=(0, 0, 0), lg=(-1, 0, 0), pg=(1, 0, 0), ld=(-1, 0, -1), pd=(1, 0, -1))
# ---- wiosła: kajakowe ma środek w połowie drążka, zwykłe w dulce ----
od = len(WSZ); cyl('wkaj', 'lakb', (.03, .03, .035), (-.72, 0, 0), (.72, 0, 0), .0145, 0, 10)
for s in (-1, 1): V = [(s * (.70 + .46 * u), .012 * math.sin(3.14 * u), z * (.022 + .078 * math.sin(min(1, u * 1.5 + .05) * 1.57) * (1 - max(0, u - .82) * 3))) for u in np.linspace(0, 1, 10) for z in (-1, 0, 1)]; siatka('wkaj', 'cloth', V, [(i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3) for i in range(9) for j in range(2)], (1, 1, 1))
koniec('wkaj', od); od = len(WSZ); cyl('wwio', 'tkan', DR, (-.62, 0, 0), (1.30, 0, 0), .021, 0, 10); cyl('wwio', 'rubber', CZ_, (-.05, 0, 0), (.09, 0, 0), .030, .003, 10); V = [(1.28 + .52 * u, 0, z * (.025 + .055 * min(1, u * 2.4))) for u in np.linspace(0, 1, 6) for z in (-1, 0, 1)]; siatka('wwio', 'tkan', V, [(i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3) for i in range(5) for j in range(2)], (.62, .60, .55)); koniec('wwio', od)
_t = _s[_s.index('# ================= cień w zagłębieniach'):].replace("'modele-mesh.json'", "'wodniacy-mesh.json'").replace("'modele.json'", "'wodniacy.json'").replace("f'model{i}.png'", "f'wodn{i}.png'").replace('for x_ in range(0, 264, 12)', 'for x_ in range(0, 108, 12)')
i0 = _t.index('wid = ['); i1 = _t.index('\n', i0); _t = _t[:i0] + 'wid = [((x + 3.2, 4.2, 2.3), (x, 0, .3), 40) for x in (0, 12, 24, 36, 48)] + [((66, 10, 4), (60, 0, 3), 45), ((73.2, 1.9, .9), (72, 0, .3), 42), ((73.2, .9, .9), (72, 0, .5), 26), ((72.0, 3.4, .4), (72, 0, -.3), 40)]' + _t[i1:]
exec(_t)
import json, base64, zlib; _q = A / 'wodniacy-mesh.json'; _r = base64.b64decode(json.loads(_q.read_text())[0]); _q.write_text(json.dumps([base64.b64encode(zlib.compress(_r, 9)).decode()])); print('spakowane', _q.stat().st_size // 1024, 'KB')
