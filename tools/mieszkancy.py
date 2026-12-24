"""Mieszkańcy w letnich ubraniach, ich rzeczy i furgonetka dostawcza. Użycie: python mieszkancy.py <fonty> <web/assets> <roboczy> [--preview] [--szybko]
Kościec jak u robotników z odwiert_model.py (biodra .93, kolana .50, barki 1.375), więc pozy liczy ta sama funkcja postawa() z web/odwiert.js. Przód: +Y."""
import sys
from pathlib import Path
_o = (Path(__file__).parent / 'odwiert_model.py').read_text(); _h = _o[_o.index('import sys'):_o.index('def kolo(')]; exec(_h[:_h.index('OX = dict(')] + _h[_h.index('ZOL, STAL'):])
_m = (Path(__file__).parent / 'modele.py').read_text(); exec(_m[_m.index('def gladka('):_m.index('def polszer(')])
OX = dict(mes1=0, mes2=4., mes3=8., mes4=12., mes5=16., torba=20., wedka=24., konewka=28., grabie=32., wozek=36., recznik=40., parasolp=44., dostaw=52.); PIV = {}
WLOSY = dict(ciemne=(.045, .028, .018), braz=(.13, .065, .032), blond=(.42, .27, .12), siwe=(.42, .41, .39), rude=(.26, .085, .03))
mx = lambda c, k, a: c * (1 - a[:, None]) + np.array(k) * a[:, None]
st = lambda d, w: np.clip(.5 - d / w, 0, 1)
def czlek(n, kob=False, gora=(.8, .8, .8), dol='jeans', kdol=(.07, .11, .20), rekaw='krotki', wlosy='braz', fryz='krotkie', czapka=None, buty=(.75, .75, .74), broda=0, skora=(.56, .33, .235), fartuch=None, wzor=None, brzuch=0):
    h = .0115; bar = .172 if kob else .189; sk = np.array(skora); poch = .02; A3 = lambda *p: np.array(p, float)
    fald = lambda G, k=.0024: k * np.sin(G[..., 2] * 52 + 5 * np.sin(G[..., 0] * 12) + G[..., 1] * 24)
    # ---- tułów w koszulce, luźny dół, dekolt ----
    lo = (-.36, -.30, .80); G = grid(lo, (.36, .34, 1.56), h); bi, br, sz = A3(0, 0, 1.0), A3(0, poch * .7, 1.30), A3(0, poch * .6, 1.45)
    if kob: f = cone(G, bi, A3(0, 0, 1.12), .142, .118, (1.12, .82, 1)); f = smin(f, cone(G, A3(0, 0, 1.12), br, .118, .134, (1.10, .84, 1)), .05); f = smin(f, np.minimum(*[cone(G, A3(s * .062, .070, 1.262), A3(s * .058, .055, 1.29), .064, .058) for s in (-1, 1)]), .035); f = smin(f, cone(G, A3(0, 0, .90), bi, .166, .146, (1.12, .92, 1)), .05)
    else: f = cone(G, bi, br, .138 + brzuch * .02, .162, (1.14, .80, 1)); f = smin(f, cone(G, A3(0, 0, .90), bi, .146, .140 + brzuch * .02, (1.12, .92, 1)), .05); f = smin(f, cone(G, A3(0, .035 + brzuch * .06, 1.06), A3(0, .03 + brzuch * .05, 1.12), .10 + brzuch * .03, .10 + brzuch * .02), .05) if brzuch else smin(f, cone(G, A3(-.07, .045, 1.30), A3(.07, .045, 1.30), .085, .085), .05)
    f = smin(f, cone(G, A3(-bar + .045, poch * .5, 1.392), A3(bar - .045, poch * .5, 1.392), .062, .062), .055); f = smin(f, cone(G, br, sz, .128, .062, (1.05, .75, 1)), .05)
    for s in (-1, 1): f = smin(f, cone(G, A3(s * bar, .010, 1.376), A3(s * (bar + .008), .008, 1.345), .060 if kob else .068, .058 if kob else .066), .03)
    f = f + fald(G) * np.clip(1.5 - G[..., 2], .2, 1); dk = 1.452 if not kob else 1.405; f = np.maximum(f, -np.maximum(cone(G, A3(0, .05, dk + .03), A3(0, -.03, dk + .09), .070, .080, (1.15, 1, .9)), -G[..., 2] + 1.36)); f = np.maximum(f, .905 - G[..., 2])
    if rekaw == 'brak': f = np.maximum(f, -np.minimum(*[cone(G, A3(s * (bar + .035), .01, 1.40), A3(s * (bar + .04), .01, 1.33), .062, .058) for s in (-1, 1)]))
    def cb(v):
        c = np.tile(gora, (len(v), 1)).astype(float)
        if wzor == 'paski': c[np.sin(v[:, 2] * 125) > .15] = (.035, .05, .12)
        if wzor == 'kwiaty': q = szum(v * 34); c[q > .64] = (.84, .62, .60); c[q < .32] = (.44, .56, .50)
        if wzor == 'krata': c = c * np.where(np.sin(v[:, 0] * 78) > .35, .62, 1)[:, None] * np.where(np.sin(v[:, 2] * 78) > .35, .62, 1)[:, None]
        if fartuch is not None: fr = (v[:, 1] > .03) & (np.abs(v[:, 0]) < np.where(v[:, 2] > 1.12, .095, .15)) & (v[:, 2] < 1.36); c[fr] = fartuch
        return c * (.80 + .34 * szum(v * 13))[:, None]
    mesh_sdf(n, 'cloth', f.astype(np.float32), lo, h, cb, .42)
    if dol == 'suknia':      # rozkloszowany dół w jednym kawałku, wisi od talii, nogi chodzą pod nim
        lo = (-.36, -.36, .50); G = grid(lo, (.36, .36, 1.02), .0125); an = np.arctan2(G[..., 0], G[..., 1]); f = cone(G, (0, 0, 1.02), (0, .004, .50), .118, .262, (1.10, .96, 1)) + .010 * np.sin(an * 11 + 1.5 * np.sin(an * 3)) * np.clip((.95 - G[..., 2]) * 2.6, 0, 1); f = np.maximum(f, .585 + .006 * np.sin(an * 11) - G[..., 2]); mesh_sdf(n, 'cloth', f.astype(np.float32), lo, .0125, lambda v: cb(v) * np.where(v[:, 2] < .588 + .006 * np.sin(np.arctan2(v[:, 0], v[:, 1]) * 11), .12, 1)[:, None], .40)
    # miednica pod spodem i szyja z dekoltem
    kd = lambda v: np.tile(kdol, (len(v), 1)) * (.62 + .55 * szum(v * 15) + .10 * np.sin(v[:, 2] * 40 + v[:, 0] * 30))[:, None]; mat_d = 'rubber' if dol != 'suknia' else 'cloth'; kD = kd if dol != 'suknia' else cb
    lo = (-.24, -.22, .74); G = grid(lo, (.24, .22, 1.0), .013); f = cone(G, A3(-.06, 0, .905), A3(.06, 0, .905), .134 if kob else .124, .134 if kob else .124, (1.05, .96, .92)); mesh_sdf(n, mat_d, np.maximum(f, G[..., 2] - .965).astype(np.float32), lo, .013, kD, .30)
    lo = (-.17, -.15, 1.30); G = grid(lo, (.17, .17, 1.60), .010); f = smin(cone(G, A3(0, -.004, 1.42), A3(0, .012, 1.56), .050 if not kob else .043, .048 if not kob else .041), cone(G, A3(-.08, .008, 1.385), A3(.08, .008, 1.385), .052, .052, (1, .95, 1)), .05); mesh_sdf(n, 'leather', f.astype(np.float32), lo, .010, lambda v: np.tile(sk, (len(v), 1)) * (.90 + .16 * szum(v * 30))[:, None], .30)
    # ---- ręce ----
    for s, L_ in ((-1, 'L'), (1, 'P')):
        ba, lc, na = A3(s * (bar + .012), .012, 1.375), A3(s * (bar + .040), .006, 1.09), A3(s * (bar + .050), .020, .845); g = .86 if kob else 1.
        a0 = tuple(np.minimum(ba, lc) - .10); G = grid(a0, tuple(np.maximum(ba, lc) + .10), .0105); f = cone(G, ba, lc, .050 * g, .039 * g); f = smin(f, cone(G, ba * .55 + lc * .45 + (0, .012, 0), ba * .35 + lc * .65 + (0, .010, 0), .040 * g, .034 * g), .03)
        skc = lambda v: np.tile(sk, (len(v), 1)) * (.88 + .20 * szum(v * 26))[:, None]
        mesh_sdf(f'{n}_r{L_}', 'leather', f.astype(np.float32), a0, .0105, skc, .24); PIV[f'{n}_r{L_}'] = tuple(ba)
        if rekaw != 'brak': kr = 1.215 if rekaw == 'krotki' else 1.05; f = cone(G, ba, lc, .064 * g, .058 * g if rekaw == 'krotki' else .050 * g) + fald(G, .0022); f = np.maximum(f, kr - G[..., 2]); mesh_sdf(f'{n}_r{L_}', 'cloth', f.astype(np.float32), a0, .0105, cb, .30)
        a0 = tuple(np.minimum(lc, na) - .09); G = grid(a0, tuple(np.maximum(lc, na) + .09), .0100); f = cone(G, lc, na, .039 * g, .0245 * g, (1, .92, 1)); f = smin(f, cone(G, lc + (0, .006, -.04), lc + (0, .010, -.09), .041 * g, .036 * g), .02); mesh_sdf(f'{n}_p{L_}', 'leather', np.maximum(f, .853 - G[..., 2]).astype(np.float32), a0, .0100, skc, .26); PIV[f'{n}_p{L_}'] = tuple(lc)
        if rekaw == 'dlugi': mesh_sdf(f'{n}_p{L_}', 'cloth', np.maximum(cone(G, lc, na, .052 * g, .040 * g) + fald(G, .0024), .965 - G[..., 2]).astype(np.float32), a0, .0100, cb, .30)
        d = na; hq = .0062; g_ = grid(tuple(d - (.07, .075, .155)), tuple(d + (.07, .085, .06)), hq); fh = cone(g_, d + (0, -.002, .025), d + (0, 0, -.052), .0255 * g, .0375 * g, (.62, 1, 1)); fh = smin(fh, cone(g_, d + (0, .004, -.035), d + (0, .002, -.062), .036 * g, .036 * g, (.52, 1, 1)), .012)
        for k, u in enumerate((-.0265, -.0095, .0080, .0255)):      # palce lekko zgięte, każdy z dwóch członów
            dl = (.056, .068, .072, .062)[k] * g; a_, b_, c_ = d + (0, u * g, -.066), d + (-s * .012, u * 1.04 * g, -.066 - dl * .55), d + (-s * .030, u * 1.02 * g, -.066 - dl); fh = np.minimum(fh, smin(cone(g_, a_, b_, .0095 * g, .0086 * g), cone(g_, b_, c_, .0084 * g, .0068 * g), .004)) if k else smin(fh, smin(cone(g_, a_, b_, .0088 * g, .0080 * g), cone(g_, b_, c_, .0078 * g, .0062 * g), .004), .003)
        fh = smin(fh, smin(cone(g_, d + (0, .026 * g, -.018), d + (-s * .012, .050 * g, -.048), .0140 * g, .0110 * g), cone(g_, d + (-s * .012, .050 * g, -.048), d + (-s * .022, .055 * g, -.078), .0105 * g, .0080 * g), .004), .010)
        mesh_sdf(f'{n}_p{L_}', 'leather', fh.astype(np.float32), tuple(d - (.07, .075, .155)), hq, lambda v: np.tile(sk * (1.02, .96, .95), (len(v), 1)) * (.88 + .20 * szum(v * 40))[:, None], .42)
    # ---- głowa ----
    od = len(WSZ); hg = .0050; lo = (-.14, -.16, 1.46); G = grid(lo, (.14, .16, 1.83), hg); q = .96 if kob else 1.; f = cone(G, (0, -.012, 1.685), (0, .002, 1.680), .092, .088, (.86, 1.02, 1.08)); f = smin(f, cone(G, (0, .020, 1.625), (0, .038 if kob else .043, 1.584), .056 * q, .034 if kob else .041), .035); f = smin(f, cone(G, (0, -.01, 1.48), (0, -.01, 1.60), .040 if kob else .049, .041 if kob else .048), .025)
    f = smin(f, cone(G, (0, .072, 1.563), (0, .073, 1.566), .011 if kob else .014, .011 if kob else .014, (1.3, 1, 1)), .02); f = smin(f, cone(G, (0, .084, 1.674), (0, .102 if kob else .107, 1.636), .0060 if kob else .0075, .0090 if kob else .0112, (.9, 1, 1)), .010)      # broda, nos
    for s in (-1, 1):
        f = smin(f, cone(G, (s * .081, -.005, 1.662), (s * .084, -.014, 1.632), .015, .010, (.42, 1, 1)), .006); f = -smin(-f, cone(G, (s * .090, -.004, 1.656), (s * .090, -.008, 1.642), .0060, .0045), .004); f = smin(f, cone(G, (s * .0095, .094, 1.631), (s * .0095, .090, 1.631), .0070, .006), .005)
        f = smin(f, cone(G, (s * .014, .082, 1.686), (s * .046, .068, 1.688), .0062 if kob else .0085, .0052 if kob else .007), .010); f = -smin(-f, cone(G, (s * .024, .100, 1.662), (s * .042, .094, 1.661), .0125, .0125, (1, 1, .85)), .008); f = -smin(-f, cone(G, (s * .0062, .100, 1.6245), (s * .0062, .097, 1.628), .0026, .0024), .0016)
    for s in (-1, 1): f = smin(f, cone(G, (s * .046, .046, 1.632), (s * .026, .058, 1.588), .0245, .0215), .030)      # pełniejsze policzki, bez zapadniętych dołków
    lu = 1.05 if kob else 1.; f = smin(f, cone(G, (-.018, .0775, 1.6012), (.018, .0775, 1.6012), .0046 * lu, .0046 * lu, (1, 1.3, 1)), .006); f = smin(f, cone(G, (-.015, .0770, 1.5920), (.015, .0770, 1.5920), .0054 * lu, .0054 * lu, (1, 1.3, 1)), .006)
    kw = np.array(WLOSY[wlosy])
    def cg(v):
        c = np.tile(sk, (len(v), 1)).astype(float) * (.94 + .10 * szum(v * 60))[:, None]; fr = v[:, 1] > .045; ax = np.abs(v[:, 0]); c = mx(c, sk * (1.06, .80, .74), .50 * st(np.hypot(ax - .048, v[:, 2] - 1.624) - .020, .03) * fr); c = mx(c, sk * (1.05, .78, .72), .5 * st(np.hypot(ax, v[:, 2] - 1.634) - .012, .012) * (v[:, 1] > .088))
        c = mx(c, (.52, .17, .16) if kob else sk * (.82, .56, .52), (.72 if kob else .55) * st(np.hypot(v[:, 0] * .30, (v[:, 2] - 1.5965) * (1. if kob else 1.35)) - .0072, .004) * fr); c = mx(c, (.26, .09, .08), .7 * st(np.abs(v[:, 2] - 1.5968 - .25 * np.maximum(np.abs(v[:, 0]) - .012, 0)) - .0007, .0030) * (np.abs(v[:, 0]) < .0235) * fr); c = mx(c, kw * .7, .85 * st(np.abs(v[:, 2] - 1.6888 - .16 * (ax - .015) + 9 * np.maximum(ax - .034, 0) ** 2) - (.0030 if kob else .0045), .003) * (np.abs(ax - .034) < .021) * fr)
        if broda: c = mx(c, kw * (.9 if broda > 1 else 1.4) + sk * (.0 if broda > 1 else .25), (.92 if broda > 1 else .5) * np.maximum(st(np.hypot(ax * .75, (v[:, 2] - 1.574) * .85) - .040, .02), st(np.hypot(ax * .55, (v[:, 2] - 1.6095) * 1.6) - .0125, .008)) * (v[:, 1] > .0) * (np.hypot(v[:, 0] * .5, v[:, 2] - 1.5965) > .0085))
        return c
    mesh_sdf(n, 'leather', f.astype(np.float32), lo, hg, cg, .42)
    for s in (-1, 1):
        for k_, p_, r_, q_ in (((.66, .63, .60), (s * .0325, .0722, 1.6612), .0124, (1, 1, .82)), ((.10, .062, .035) if wlosy != 'blond' else (.10, .16, .20), (s * .0322, .0794, 1.6610), .0066, (1, .85, 1)), ((.006, .006, .007), (s * .0321, .0828, 1.6610), .0032, (1, .8, 1))): bm(n, 'lakb', k_, lambda p_=p_, r_=r_, q_=q_: O.primitive_uv_sphere_add(segments=14, ring_count=9, radius=r_, location=p_, scale=q_))
        # powieki: skorupka na gałce ze szparą w kształcie migdała i ciemną linią rzęs
        e0 = np.array((s * .0325, .0722, 1.6612)); a0 = tuple(e0 - (.0185, .010, .0165)); G = grid(a0, tuple(e0 + (.0185, .019, .0165)), .0019); dx = (G[..., 0] - e0[0]) * s; o_ = .0050 * np.clip(1 - np.abs(dx / .0138) ** 2.2, -1, 1); sr = e0[2] - .0004 + .05 * dx; sz_ = np.abs(G[..., 2] - sr) - o_; r3 = np.sqrt((G[..., 0] - e0[0]) ** 2 + (G[..., 1] - e0[1]) ** 2 + ((G[..., 2] - e0[2]) / .86) ** 2)
        f = np.maximum(np.maximum(r3 - .0146, .0118 - r3), -sz_); lash = lambda v, s=s, e0=e0: mx(np.tile(sk * (.96, .90, .87), (len(v), 1)).astype(float), (.022, .015, .012), (.95 if kob else .75) * st(np.abs(np.abs(v[:, 2] - e0[2] + .0004 - .05 * (v[:, 0] - e0[0]) * s) - .0050 * np.clip(1 - np.abs((v[:, 0] - e0[0]) / .0138) ** 2.2, 0, 1)) - (.0008 if kob else .0003), .0022) * (v[:, 2] > e0[2]))
        mesh_sdf(n, 'leather', f.astype(np.float32), a0, .0019, lash, .55)
    # ---- włosy: pasma w głębi siatki, nie na kolorze ----
    if fryz != 'lysy':
        hw = .0060; lo = (-.20, -.24, 1.36); G = grid(lo, (.20, .20, 1.86), hw); X, Y, Z = G[..., 0], G[..., 1], G[..., 2]; an = np.arctan2(X, -Y + .02); pas_ = .0011 * np.sin(an * 46 + Z * 22) + .0011 * np.sin(an * 91 - Z * 60 + 2 * np.sin(Z * 40)); gr = .012 if fryz == 'krotkie' else .015
        f = cone(G, (0, -.016, 1.692), (0, -.004, 1.690), .092 + gr, .088 + gr, (.88, 1.03, 1.10)); lin = 1.738 - .45 * np.clip(np.abs(X) - .035, 0, 1) - .10 * np.clip(.07 - np.abs(X), 0, .07); tw = np.minimum(Y - .012 + .22 * (Z < 1.70) * 0, lin - Z); f = np.maximum(f, tw)      # czoło i twarz odkryte
        if fryz == 'krotkie': f = np.maximum(f, 1.575 + .10 * np.clip(Y + .08, 0, .2) * 3.2 - Z); f = np.maximum(f, -np.minimum.reduce([cone(G, (s * .084, -.004, 1.662), (s * .086, -.012, 1.628), .021, .018, (1.4, 1, 1)) for s in (-1, 1)])); f = f if czapka else smin(f, cone(G, (-.034, .030, 1.782), (.040, .034, 1.780), .024, .022), .030)
        elif not czapka: f = smin(f, np.minimum(*[cone(G, (s * .020, .060, 1.765), (s * .072, .020, 1.70), .017, .013) for s in (-1, 1)]), .015); f = np.maximum(f, 1.60 - Z)
        if czapka: f = np.maximum(f, Z - 1.722)
        if fryz == 'dlugie': f = smin(f, np.minimum.reduce([cone(G, (0, -.070, 1.68), (0, -.088, 1.44), .078, .062, (1.22, .58, 1))] + [cone(G, (s * .076, -.012, 1.68), (s * .088, -.024, 1.45), .024, .016) for s in (-1, 1)]), .02)
        if fryz == 'kucyk': f = smin(f, smin(cone(G, (0, -.115, 1.735), (0, -.160, 1.69), .026, .030), cone(G, (0, -.160, 1.69), (0, -.135, 1.50), .030, .013), .02), .012)
        if fryz == 'kok': f = smin(f, cone(G, (0, -.080, 1.785), (0, -.095, 1.795), .042, .040), .012)
        mesh_sdf(n, 'rubber', (f + pas_).astype(np.float32), lo, hw, lambda v: np.tile(kw, (len(v), 1)) * (.62 + .85 * szum(v * np.array((95, 95, 14))))[:, None], .30)
    if czapka == 'daszek': G = grid((-.13, -.15, 1.68), (.13, .22, 1.83), .006); f = np.maximum(cone(G, (0, -.014, 1.70), (0, -.004, 1.702), .110, .106, (.90, 1.04, 1.06)), 1.706 - G[..., 2]); f = np.minimum(f, np.maximum(np.abs(G[..., 2] - 1.712 + .9 * np.maximum(G[..., 1] - .09, 0) ** 1.4 + 2.2 * G[..., 0] ** 2) - .0035, np.maximum(np.hypot(G[..., 0] / .92, G[..., 1] - .085) - .088, .03 - G[..., 1]))); mesh_sdf(n, 'tkan', f.astype(np.float32), (-.13, -.15, 1.68), .006, lambda v: np.tile(czk, (len(v), 1)) * (.85 + .25 * szum(v * 40))[:, None], .3)
    if czapka in ('rybacka', 'slomkowa'):
        sl = czapka == 'slomkowa'; R_ = .225 if sl else .165; G = grid((-.25, -.26, 1.66), (.25, .26, 1.85), .0068); dd = np.hypot(G[..., 0], G[..., 1] + .010); f = np.maximum(cone(G, (0, -.012, 1.715), (0, -.008, 1.735), .110, .098, (.92, 1.05, .95)), 1.705 - G[..., 2]); f = np.maximum(f, G[..., 2] - 1.822); f = np.minimum(f, np.maximum(np.abs(G[..., 2] - 1.708 + (.10 if sl else .42) * np.maximum(dd - .105, 0) + (.010 * np.sin(np.arctan2(G[..., 0], G[..., 1]) * 3) if sl else 0)) - .0042, dd - R_))
        mesh_sdf(n, 'tkan', f.astype(np.float32), (-.25, -.26, 1.66), .0068, (lambda v: np.where((np.abs(v[:, 2] - 1.722) < .013)[:, None] & (np.hypot(v[:, 0], v[:, 1] + .01) < .122)[:, None], (.45, .08, .07), (.68, .50, .26)) * (.74 + .32 * (np.sin(np.arctan2(v[:, 0], v[:, 1]) * 90) * np.sin(np.hypot(v[:, 0], v[:, 1]) * 700 + v[:, 2] * 700) > 0))[:, None]) if sl else (lambda v: np.tile((.16, .17, .10), (len(v), 1)) * (.8 + .35 * szum(v * 30))[:, None]), .34)
    PIV[n + '_glowa'] = (0, .0, 1.468)
    for o in WSZ[od:]: o['node'] = n + '_glowa'; o.data.transform(Matrix.Translation((0, .002, 1.468)) @ Matrix.Scale(1.045, 4) @ Matrix.Translation((0, 0, -1.505)))
    # ---- nogi ----
    for s, L_ in ((-1, 'L'), (1, 'P')):
        b, ko, sp = A3(s * .092, 0, .93), A3(s * .100, .012, .50), A3(s * .106, -.012, .09); g = .94 if kob else 1.; skl = lambda v: np.tile(sk * (.97, .93, .90), (len(v), 1)) * (.86 + .22 * szum(v * 22))[:, None]; a0 = tuple(np.minimum(b, ko) - .16); G = grid(a0, tuple(np.maximum(b, ko) + .15), .0125)
        if dol == 'jeans': mesh_sdf(f'{n}_u{L_}', 'rubber', (cone(G, b, ko, .096 * g, .066 * g) + fald(G, .003)).astype(np.float32), a0, .0125, kd, .24)
        else:
            f = smin(cone(G, b, ko, .086 * g, .053 * g), cone(G, ko + (0, .012, .02), ko + (0, .012, -.01), .049 * g, .049 * g), .02); mesh_sdf(f'{n}_u{L_}', 'leather', f.astype(np.float32), a0, .0125, skl, .22)
            if dol == 'krotkie': mesh_sdf(f'{n}_u{L_}', 'rubber', np.maximum(cone(G, b, ko, .101 * g, .092 * g) + fald(G, .003), (.60 if not kob else .70) - G[..., 2]).astype(np.float32), a0, .0125, kd, .28)
        PIV[f'{n}_u{L_}'] = tuple(b); a0 = tuple(np.minimum(ko, sp) - .12); G = grid(a0, tuple(np.maximum(ko, sp) + .11), .0115)
        if dol == 'jeans': mesh_sdf(f'{n}_l{L_}', 'rubber', np.maximum(cone(G, ko, sp, .066 * g, .056 * g) + fald(G, .0034), .075 - G[..., 2]).astype(np.float32), a0, .0115, kd, .28)
        else: f = cone(G, ko, sp, .050 * g, .033 * g); f = smin(f, cone(G, ko + (0, -.022, -.09), ko + (0, -.020, -.15), .047 * g, .043 * g), .03); mesh_sdf(f'{n}_l{L_}', 'leather', np.maximum(f, .05 - G[..., 2]).astype(np.float32), a0, .0115, skl, .26)
        PIV[f'{n}_l{L_}'] = tuple(ko); a0 = tuple(sp - (.08, .11, .10)); G = grid(a0, tuple(sp + (.08, .22, .07)), .0078); f = smin(cone(G, sp + (0, -.012, .012), sp + (0, -.022, -.036), .043 * g, .042 * g), cone(G, sp + (0, -.02, -.050), sp + (0, .125, -.056), .041 * g, .036 * g, (.98, 1, .86)), .035); pd = np.maximum(cone(G, sp + (0, -.024, -.070), sp + (0, .132, -.070), .047 * g, .043 * g), np.abs(G[..., 2] - .016) - .013)
        mesh_sdf(f'{n}_l{L_}', 'leather', np.maximum(np.minimum(f, pd), .001 - G[..., 2]).astype(np.float32), a0, .0078, lambda v: np.where((v[:, 2] < .029)[:, None], (.62, .61, .58), np.where(((np.abs(np.sin(v[:, 1] * 230)) > .72) & (v[:, 2] > .062) & (v[:, 1] > .03) & (v[:, 1] < .085))[:, None], (.80, .80, .78), buty)) * (.78 + .30 * szum(v * 40))[:, None], .30)
czk = (.05, .09, .22)
rob('mes1', lambda n: czlek(n, gora=(.86, .86, .86), kdol=(.075, .11, .19), wlosy='ciemne', broda=1))
rob('mes2', lambda n: czlek(n, True, gora=(.80, .80, .80), dol='suknia', wlosy='blond', fryz='dlugie', wzor='kwiaty', buty=(.62, .45, .30), skora=(.62, .39, .29)))
rob('mes3', lambda n: czlek(n, gora=(.62, .62, .60), kdol=(.16, .15, .095), rekaw='dlugi', wlosy='siwe', czapka='rybacka', broda=2, wzor='krata', buty=(.10, .11, .08), brzuch=1, skora=(.54, .31, .22)))
rob('mes4', lambda n: czlek(n, True, gora=(.88, .88, .88), dol='krotkie', kdol=(.20, .27, .38), rekaw='brak', wlosy='braz', fryz='kucyk', czapka=None, buty=(.80, .78, .76), skora=(.58, .355, .255)))
rob('mes5', lambda n: czlek(n, gora=(.88, .88, .88), dol='krotkie', kdol=(.17, .155, .12), wlosy='rude', broda=2, buty=(.09, .10, .12), czapka='daszek', skora=(.60, .37, .27)))
# ================= rzeczy (początek układu w miejscu chwytu) =================
def torba(n):      # papierowa torba z zakupami: pieczywo, por, butelka
    gl_ = [[(-.13, -.075), (.13, -.075), (.13, .075), (-.13, .075)]]; V = [(x * k, y * k, z + .006 * math.sin(i * 7 + z * 30)) for z, k in ((-.40, .93), (-.30, 1.0), (-.20, 1.02), (-.115, 1.03)) for i, (x, y) in enumerate([(-.13, -.075), (0, -.078), (.13, -.075), (.13, .075), (0, .078), (-.13, .075)])]; F = [(a * 6 + i, a * 6 + (i + 1) % 6, a * 6 + 6 + (i + 1) % 6, a * 6 + 6 + i) for a in range(3) for i in range(6)] + [tuple(range(5, -1, -1))]; o = siatka(n, 'tkan', V, F, (.50, .34, .19))
    for y in (-.072, .072): path(n, 'tkan', (.44, .30, .17), [(-.055, y, -.12), (-.050, y * .6, -.03), (0, 0, .0), (.050, y * .6, -.03), (.055, y, -.12)], .0045, 5)
    path(n, 'tkan', (.62, .35, .12), [(-.07, .02, -.30), (-.05, .02, -.12), (-.02, .01, -.02)], .032, 9); path(n, 'tkan', (.22, .42, .10), [(.06, -.02, -.3), (.07, -.02, -.10), (.10, -.03, .02)], .018, 7); cyl(n, 'lakb', (.03, .16, .06), (.03, .035, -.3), (.03, .035, -.10), .034, .01, 14); cyl(n, 'lakb', (.03, .16, .06), (.03, .035, -.10), (.03, .035, -.03), .013, .003, 10)
def wedka(n): path(n, 'lakb', (.03, .03, .035), [(0, 0, 0), (0, 1.0, .42), (0, 2.0, .80), (0, 2.75, 1.0)], .0075, 5); cyl(n, 'tkan', (.45, .28, .14), (0, -.32, -.135), (0, .10, .042), .014, .003, 10); cyl(n, 'chrome', (.5, .5, .52), (-.03, .12, .0), (.03, .12, .0), .030, .004, 14); path(n, 'chrome', (.4, .4, .42), [(.03, .12, 0), (.06, .13, -.02), (.06, .13, -.05)], .004, 5)      # żyłkę do wody rysuje gra
def konewka(n): cyl(n, 'lakb', (.05, .22, .13), (0, .02, -.36), (0, .02, -.13), .095, .012, 22, .088); path(n, 'lakb', (.05, .22, .13), [(0, .10, -.33), (0, .22, -.22), (0, .34, -.06)], .015, 8); cyl(n, 'lakb', (.05, .22, .13), (0, .33, -.075), (0, .37, -.03), .018, .003, 14, .040); path(n, 'lakb', (.05, .22, .13), [(0, .09, -.14), (0, .06, -.02), (0, -.02, 0), (0, -.09, -.06), (0, -.075, -.24)], .010, 7)
def grabie(n):
    path(n, 'tkan', (.42, .27, .13), [(0, -.55, .62), (0, 0, 0), (0, .62, -.70)], .013, 8); cube(n, 'chrome', (.10, .16, .10), (0, .63, -.705), (.36, .022, .022), .004)
    for x in np.linspace(-.17, .17, 12): path(n, 'chrome', (.12, .17, .11), [(x, .63, -.71), (x * 1.02, .665, -.75), (x * 1.02, .655, -.80)], .0042, 4)
def wozek(n):      # wózek magazynowy ze skrzynkami, kółka na ziemi, uchwyt na wysokości 1,1 m; początek układu przy kółkach
    for s in (-1, 1): path(n, 'chrome', (.05, .16, .36), [(s * .19, 0, .13), (s * .19, 0, 1.02), (s * .15, -.05, 1.12), (0, -.06, 1.14)], .014, 8); cyl(n, 'rubber', CZ, (s * .215, -.05, .12), (s * .265, -.05, .12), .118, .02, 20); cyl(n, 'chrome', (.55, .56, .58), (s * .21, -.05, .12), (s * .27, -.05, .12), .05, .004, 12)
    for z in (.30, .60, .90): cyl(n, 'chrome', (.05, .16, .36), (-.19, 0, z), (.19, 0, z), .010, 0, 8)
    cube(n, 'chrome', (.30, .31, .33), (0, .18, .045), (.40, .34, .012), .003); gen = np.random.default_rng(5)
    for k in range(3):
        z, kl = .055 + k * .29, ((.02, .16, .07), (.32, .035, .03), (.02, .16, .07))[k]; y = .19
        for a, b in (((-.19, 0), (.012, .29)), ((.19, 0), (.012, .29)), ((0, -.145), (.38, .012)), ((0, .145), (.38, .012))):
            for zz in (.03, .11, .19, .26): cube(n, 'lakb', kl, (a[0], y + a[1], z + zz), (b[0], b[1], .035), .003)
        cube(n, 'lakb', kl, (0, y, z + .01), (.38, .29, .012), .002)
        for i in range(4):
            for j in range(3): x_, y_ = -.135 + i * .09, y - .09 + j * .09; kr = ((.85, .84, .80), (.56, .10, .05), (.60, .42, .05))[k]; cyl(n, 'lakb', kr, (x_, y_, z + .02), (x_, y_, z + .215 + .02 * gen.random()), .034, .008, 10); cyl(n, 'lakb', (.05, .22, .50) if k != 1 else (.8, .8, .78), (x_, y_, z + .215), (x_, y_, z + .255), .015, .003, 8)
def recznik(n):
    V, F, nx_, ny_ = [], [], 13, 25; gen = lambda x, y: .012 + .010 * math.sin(x * 9 + 2 * math.sin(y * 4)) * math.cos(y * 5 + x * 3) + .006
    for j in range(ny_): V += [((i / (nx_ - 1) - .5) * .86, (j / (ny_ - 1) - .5) * 1.78, gen(i * .1, j * .1)) for i in range(nx_)]
    F = [(j * nx_ + i, j * nx_ + i + 1, (j + 1) * nx_ + i + 1, (j + 1) * nx_ + i) for j in range(ny_ - 1) for i in range(nx_ - 1)]; o = siatka(n, 'cloth', V, F, (1, 1, 1)); maluj(o, lambda v: np.where((np.sin(v[:, 1] * 24) > .1)[:, None], (.9, .9, .88), (.42, .42, .42)))
def parasolp(n):
    cyl(n, 'chrome', (.72, .73, .74), (0, 0, 0), (0, 0, 2.05), .017, 0, 10); V, F, m_, r_ = [(0, 0, 2.12)], [], 16, 4
    for j in range(1, r_ + 1):
        for i in range(m_): a = i * 2 * math.pi / m_; q = j / r_; V.append((1.05 * q * math.cos(a), 1.05 * q * math.sin(a), 2.12 - .36 * q ** 1.7 - (.035 * q if i % 2 else 0)))
    F = [(0, 1 + i, 1 + (i + 1) % m_) for i in range(m_)] + [(1 + (j - 1) * m_ + i, 1 + j * m_ + i, 1 + j * m_ + (i + 1) % m_, 1 + (j - 1) * m_ + (i + 1) % m_) for j in range(1, r_) for i in range(m_)]; o = siatka(n, 'cloth', V, F, (1, 1, 1)); o.data.attributes.new('ps', 'FLOAT', 'POINT'); maluj(o, lambda v: np.where((np.floor((np.arctan2(v[:, 1], v[:, 0]) + 9.6) / (math.pi / 4)).astype(int) % 2 == 0)[:, None], (.92, .92, .90), (.40, .40, .40)))
    for i in range(8): a = i * 2 * math.pi / 8; path(n, 'chrome', (.5, .5, .52), [(0, 0, 2.09), (.5 * math.cos(a), .5 * math.sin(a), 1.99), (1.03 * math.cos(a), 1.03 * math.sin(a), 1.755)], .005, 4)
def dostaw(n):
    """furgonetka 5,6 x 2,05 x 2,5 m bez znaku firmy, ładownia otwarta z tyłu, skrzydła drzwi jako osobne węzły"""
    TOP, KF, KR, RK = 2.46, 1.83, -1.62, .32; p = gladka([(-2.72, .42), (-2.76, .80), (-2.75, 1.6), (-2.68, 2.30), (-2.52, 2.44), (-1.5, 2.475), (.2, 2.47), (.95, 2.40), (1.30, 2.22), (1.72, 1.72), (2.02, 1.38), (2.20, 1.26), (2.55, 1.12), (2.74, .92), (2.80, .70), (2.80, .42), (2.66, .28), (1.5, .24), (-1.0, .24), (-2.55, .30)])
    h = .026; lo = (-1.12, -2.92, .12); G = grid(lo, (1.12, 2.96, 2.60), h); x, y, z = G[..., 0], G[..., 1], G[..., 2]; ax = np.abs(x); S = sdf2(p, y[0], z[0])
    def szer(y, z): w = 1.012 - .055 * np.clip((.60 - z) / .34, 0, 1) ** 2 - .105 * np.clip((z - 1.22) / 1.24, 0, 1) ** 1.5; w = w - .012 * np.exp(-((z - .98) / .05) ** 2) * (y < 1.5) - .010 * np.exp(-((z - .56) / .035) ** 2); w = w * (1 - .20 * np.clip((y - 1.75) / 1.05, 0, 1) ** 2.1); return w + sum(.024 * np.exp(-((np.hypot(y - k, z - RK) - .425) / .055) ** 2) * (z < 1.0) for k in (KF, KR))
    fr = (.26 * np.clip((ax - .25) / .75, 0, 1) ** 2.2 * (y > 1.0)) / h; YY = np.broadcast_to(np.arange(G.shape[1])[None, :, None], z.shape); ZZ = np.broadcast_to(np.arange(G.shape[2]) * 1., z.shape); from scipy.ndimage import map_coordinates
    S = map_coordinates(S, [np.clip(YY + fr, 0, G.shape[1] - 1), ZZ], order=1, mode='nearest'); f = -smin(-S, -(ax - szer(y, z)), .085); f0 = f.copy(); f = np.maximum(f, -np.maximum.reduce([ax - .845, y - .62, .66 - z, z - 2.28, -3. - y]))      # ładownia
    for k in (KF, KR): f = np.maximum(f, -np.maximum(np.hypot(y - k, z - RK) - .392, .70 - ax))
    f = np.maximum(f, -np.maximum.reduce([ax - .56, .60 - z, z - .80, 2.72 - .25 * (ax / .9) ** 2 - y]))
    def kl(v): c = np.ones((len(v), 3)) * .96; g_ = v[:, 2] < .30; w = (np.abs(v[:, 0]) < .86) & (v[:, 1] < .64) & (v[:, 1] > -2.70) & (v[:, 2] > .64) & (v[:, 2] < 2.30); c[w] = (.42, .40, .37); c[w & (v[:, 2] < .69)] = (.20, .13, .075); g_ |= np.minimum(np.hypot(v[:, 1] - KF, v[:, 2] - RK), np.hypot(v[:, 1] - KR, v[:, 2] - RK)) < .40; c[g_ & ~w] = .012; return c
    mesh_sdf(n, 'paint', f.astype(np.float32), lo, h, kl, .20)
    def lico(X, Z):
        J = np.arange(G.shape[1]); c = map_coordinates(f0, [np.full(len(J), (X - lo[0]) / h), J, np.full(len(J), (Z - lo[2]) / h)], order=1); j = np.where(c < 0)[0][-1]; return lo[1] + (j + c[j] / (c[j] - c[j + 1])) * h
    def lata(P, mat='lakb', kol=(.012, .014, .017), d=.004, bokiem=0, m=7):
        """płat na blasze: P to cztery rogi (y,z) na boku albo (x,z) z przodu"""
        P = np.array(P, float); V = []
        for j in range(m):
            for i in range(m):
                u, w = i / (m - 1), j / (m - 1); a, b = (P[0] * (1 - u) + P[1] * u) * (1 - w) + (P[3] * (1 - u) + P[2] * u) * w
                V.append((bokiem * (float(szer(np.array(a), np.array(b))) + d), a, b) if bokiem else (a, lico(a, b) + d, b))
        F = [(j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i) for j in range(m - 1) for i in range(m - 1)]; fl = bokiem < 0 or not bokiem; siatka(n, mat, V, [t[::-1] for t in F] if fl else F, kol)
    lata([(-.80, 1.40), (.80, 1.40), (.74, 2.12), (-.74, 2.12)], m=15)      # przednia szyba
    for s in (-1, 1):
        lata([(.66, 1.32), (1.62, 1.32), (1.28, 1.98), (.72, 2.02)], bokiem=s, m=11); lata([(1.66, 1.32), (1.88, 1.32), (1.72, 1.52), (1.68, 1.56)], bokiem=s, m=4)      # szyby drzwi
        lata([(-2.66, .50), (KR - .44, .50), (KR - .44, .62), (-2.66, .62)], 'leather', (.028, .028, .03), .012, s, 4); lata([(KR + .44, .50), (KF - .44, .50), (KF - .44, .62), (KR + .44, .62)], 'leather', (.028, .028, .03), .012, s, 8)      # listwy
        for q_ in ([(.56, .36), (.56, 2.12)], [(1.60, 1.22), (1.60, .80)], [(-.62, .66), (-.62, 2.14)]): path(n, 'leather', (.02, .02, .022), [(s * (float(szer(np.array(a), np.array(b))) + .001), a, b) for a, b in [tuple(np.array(q_[0]) * (1 - t) + np.array(q_[1]) * t) for t in np.linspace(0, 1, 7)]], .0045, 4)
        path(n, 'leather', (.025, .025, .027), [(s * (float(szer(np.array(a), np.array(1.18))) + .003), a, 1.18) for a in np.linspace(-.60, -2.6, 6)], .010, 5)
        for a in (.70, -.52): cube(n, 'leather', (.03, .03, .032), (s * (float(szer(np.array(a), np.array(1.10))) + .012), a, 1.10), (.026, .15, .035), .008)
        lata([(s * .52, .93), (s * .86, .90), (s * .90, 1.12), (s * .60, 1.17)] if s > 0 else [(-.86, .90), (-.52, .93), (-.60, 1.17), (-.90, 1.12)], 'szklo', (.62, .64, .66), .006, 0, 6)      # reflektory
        cube(n, 'leather', (.03, .03, .032), (s * 1.135, 1.42, 1.40), (.17, .09, .24), .03, (0, 0, s * .12)); cube(n, 'chrome', (.30, .34, .38), (s * 1.137, 1.372, 1.40), (.13, .006, .19), .004, (0, 0, s * .12)); cube(n, 'leather', (.03, .03, .032), (s * 1.02, 1.44, 1.32), (.12, .05, .05), .012)
        cube(n, 'szklo', (.60, .030, .02), (s * .955, -2.742, 1.20), (.095, .035, .42), .008); cube(n, 'szklo', (.62, .28, .03), (s * .955, -2.745, 1.33), (.085, .035, .10), .006)      # lampy tylne
        for k in (KF, KR): torus(n, 'rubber', CZ, (s * .885, k, RK), .252, .066, M=30, m=8); cyl(n, 'rubber', CZ, (s * .80, k, RK), (s * .945, k, RK), .300, .02, 30); cyl(n, 'chrome', (.52, .53, .54), (s * .93, k, RK), (s * .950, k, RK), .200, .012, 26); cyl(n, 'chrome', (.30, .31, .32), (s * .945, k, RK), (s * .962, k, RK), .070, .006, 16); [cyl(n, 'rubber', CZ, (s * .945, k + .145 * math.cos(a), RK + .145 * math.sin(a)), (s * .9525, k + .145 * math.cos(a), RK + .145 * math.sin(a)), .026, 0, 10) for a in np.arange(8) * math.pi / 4]
    lata([(-.92, .38), (.92, .38), (.90, .58), (-.90, .58)], 'leather', (.030, .030, .032), .014, 0, 9); lata([(-.50, .86), (.50, .86), (.48, 1.02), (-.48, 1.02)], 'leather', (.022, .022, .024), .008, 0, 7); cube(n, 'leather', (.03, .03, .032), (0, -2.80, .46), (1.86, .13, .20), .03)
    for z_ in (.90, .945, .99): path(n, 'chrome', (.30, .31, .33), [(a, lico(a, z_) + .012, z_) for a in np.linspace(-.46, .46, 7)], .006, 4)
    for s in (-1, 1): path(n, 'leather', CZ, [(s * .06, lico(.06, 1.36) + .012, 1.36), (s * .42, lico(.42, 1.42) + .014, 1.42), (s * .62, lico(.62, 1.46) + .012, 1.46)], .008, 4)
    cube(n, 'lakb', (.80, .80, .78), (0, lico(0, .50) + .025, .50), (.52, .012, .112), .003); od_ = [('tkan', (.50, .36, .21), (-.52, .10, .90), (.50, .60, .46)), ('tkan', (.46, .33, .19), (-.52, .14, 1.33), (.46, .52, .38)), ('tkan', (.52, .38, .23), (.50, .20, .86), (.52, .48, .40)), ('lakb', (.03, .18, .09), (.48, -.60, .82), (.40, .30, .28)), ('lakb', (.03, .18, .09), (.48, -.60, 1.12), (.40, .30, .28)), ('lakb', (.32, .04, .03), (-.50, -.70, .82), (.40, .30, .28)), ('tkan', (.48, .34, .20), (.02, .25, .92), (.44, .42, .50))]
    for m_, k_, c_, s_ in od_: cube(n, m_, k_, c_, s_, .012)
    for s, L_ in ((-1, 'L'), (1, 'P')):      # skrzydła drzwi, zawias na krawędzi nadwozia
        nn = f'{n}_d{L_}'; PIV[nn] = (s * .895, -2.735, 0); w = .885; c = -s * w / 2 + s * .895; cube(nn, 'paint', (.96, .96, .96), (c, -2.745, 1.46), (w, .055, 1.62), .020); cube(nn, 'lakb', (.012, .014, .017), (c, -2.776, 1.82), (w * .70, .008, .52), .004); cube(nn, 'leather', (.14, .14, .145), (c, -2.712, 1.40), (w * .84, .012, 1.40), .01); cube(nn, 'leather', (.03, .03, .032), (-s * w * .86 + s * .895, -2.785, 1.24), (.05, .028, .18), .008)
        for z_ in (.86, 1.45, 2.06): cube(nn, 'leather', (.03, .03, .032), (s * .905, -2.752, z_), (.045, .06, .09), .008)
rob('torba', torba, .6); rob('wedka', wedka, 1.2); rob('konewka', konewka, .6); rob('grabie', grabie, 1.0); rob('wozek', wozek); rob('recznik', recznik); rob('parasolp', parasolp); rob('dostaw', dostaw)
_t = _o[_o.index('# lżejsze wersje do cieni'):].replace('odwiert-mesh.json', 'mieszkancy-mesh.json').replace('odwiert-model.json', 'mieszkancy.json').replace("'odw{i}.png'", "'mie{i}.png'")
_a, _b2 = _t.index('W_ = ['), _t.index('\n', _t.index('W_ = [')); _t = _t[:_a] + "W_ = [((8, 7.0, 1.5), (8, 0, .92), 30, 1500, 520), ((0, 1.15, 1.66), (0, 0, 1.60), 50, 420, 460), ((4, 1.15, 1.66), (4, 0, 1.60), 50, 420, 460), ((8.3, 1.1, 1.66), (8, 0, 1.62), 50, 420, 460), ((12.5, 1.05, 1.66), (12, 0, 1.60), 50, 420, 460), ((16, 1.15, 1.66), (16, 0, 1.60), 50, 420, 460), ((56.5, 6.5, 2.2), (52, .2, 1.1), 34, 800, 520), ((48.0, -7., 2.4), (52, -.6, 1.1), 34, 800, 520), ((32, 9, 3), (32, 0, .8), 28, 1300, 480)]" + _t[_b2:]
exec(_t)
