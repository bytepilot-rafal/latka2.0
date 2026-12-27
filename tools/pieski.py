"""Rywalki Łatki na skuterach: Funia (mała, krępa kundelka, czarna podpalana: stojące uszy, siwy pysk, rude brwi, białe przednie łapki, puszysty ogon) i Aqua (nieduża, cała czarna suczka owczarka niemieckiego).
Siedzą jak Mila z mila_skuter.py i mają te same stawy; głowy, uszy, sylwetki, łapy i ogony są ulepione osobno.
Użycie: python pieski.py <fonty> <web/assets> <roboczy> funia|aqua [--preview]   →   <pies>.json, <pies>-mesh.json"""
from pathlib import Path
import sys
KTO = 'aqua' if 'aqua' in sys.argv else 'funia'; FUN = KTO == 'funia'; sys.argv = [a for a in sys.argv if a != KTO]
_t = Path(__file__).parent; _m = (_t / 'mila.py').read_text(); _q = (_t / 'mila_skuter.py').read_text()
exec(_m[:_m.index('# ---------------- tułów')]); exec(_q[_q.index('def pieszczota('):_q.index('BAR, LAM, LAP')]); PIV = {}
o = (1, 1, 1); wsp = lambda *a: np.array(a, float)
TAN, SAD, KREM, SIW = map(np.array, ((.390, .185, .070), (.016, .012, .0115), (.74, .67, .57), (.42, .40, .385)))      # Funia: podpalanie, czerń z brązowym połyskiem, biel łapek, siwizna
CZA, CZB, BRZ = map(np.array, ((.0120, .0110, .0118), (.040, .036, .038), (.060, .036, .021)))                               # Aqua
def ziarno(v, seed): w = v * [1.5, .55, 1.2]; return np.clip(.5 + .42 * szum(w, 260, seed) + .30 * szum(w, 520, seed + 2), 0, 1)[:, None], np.clip(.5 + .55 * szum(w, 80, seed + 7), 0, 1)[:, None]
def futro(v, grz, jas, seed=3, tan=0):
    """grz: przyciemnienie grzbietu, jas: jasne partie (pierś, pysk, skarpetki); Aqua jest wszędzie czarna, tylko pod światło widać brąz"""
    z, k = ziarno(v, seed); jas, grz = np.clip(jas, 0, 1).reshape(-1, 1), np.clip(grz, 0, 1).reshape(-1, 1)
    if FUN: tan = np.clip(tan + np.zeros(len(v)), 0, 1).reshape(-1, 1); c = mx(SAD * .8, SAD * [2.2, 2.05, 2.0], z * .65 * (.4 + .6 * k) * (1 - .4 * grz)); c = mx(c, TAN * (.72 + .55 * z), np.clip(tan * (.80 + .45 * z), 0, 1)); return mx(c, KREM * (.86 + .18 * z), jas)
    return mx(mx(CZA, CZB, z * .75 * (.5 + .5 * k)), BRZ, .30 * jas * (.4 + .6 * z))
# ---------------- tułów ----------------
SIO, KAR = wsp(0, -.300, .700), (wsp(0, -.110, 1.030) if FUN else wsp(0, -.050, 1.165)); OS = (KAR - SIO) / np.linalg.norm(KAR - SIO); FR = np.array([0, OS[2], -OS[1]]); DLU = np.linalg.norm(KAR - SIO)
T = lambda u, w, x=0.: tuple(SIO + OS * u + FR * w + [x, 0, 0]); lo, h = (-.29, -.62, .46), .0080; P = grid(lo, (.29, .22, 1.32), h); S_ = P.copy(); S_[..., 0] = np.abs(S_[..., 0])
if FUN:      # beczułka: szeroki brzuch wylewa się na siedzenie, krótka szyja z fałdą
    f = cone(S_, T(.045, .020), T(.17, .030), .196, .192, (1.12, 1, 1)); f = smin(f, cone(S_, T(.17, .024), T(.285, .010), .180, .140, (1.08, 1, 1)), .07); f = smin(f, cone(S_, T(.270, .012), T(.375, .012), .160, .122, (1.06, 1, 1)), .06)
    f = smin(f, cone(S_, T(.055, .115), T(.150, .110), .118, .105, (1.2, 1, 1)), .06); f = smin(f, cone(S_, T(.250, .062), T(.315, .058), .088, .078), .05); f = smin(f, cone(S_, T(-.02, .02, .10), T(-.02, .10, .120), .110, .098, (.9, 1, 1)), .05); f = smin(f, cone(S_, T(-.03, -.13), T(.01, -.185), .066, .046), .05)
else:        # owczarek: smukły tułów, głęboka pierś, długa szyja z gęstą kryzą, opadający zad
    f = cone(S_, T(.02, -.005), T(.17, .000), .138, .134, (1.0, 1, 1)); f = smin(f, cone(S_, T(.18, .004), T(.36, .006), .134, .124, (.98, 1, 1.02)), .07); f = smin(f, cone(S_, T(.36, .000), T(.500, .014), .136, .118), .07); f = smin(f, cone(S_, T(.33, .070), T(.45, .060), .094, .086, (1.1, 1, 1)), .05)
    f = smin(f, cone(S_, T(.27, .055), T(.40, .058), .078, .070), .05); f = smin(f, cone(S_, T(.395, -.014, .060), T(.315, .022, .074), .062, .052, (.8, 1, 1)), .045); f = smin(f, cone(S_, T(-.02, .01, .075), T(-.03, .09, .092), .100, .086, (.85, 1, 1)), .05); f = smin(f, cone(S_, T(-.04, -.10), T(-.02, -.155), .066, .050), .05)
def ctul(v):
    q = v - SIO; u, w_, a = q @ OS, q @ FR, np.abs(v[:, 0]); w = .012 * szum(v, 22, 41) + .006 * szum(v, 90, 42)
    if FUN: return futro(v, (-w_ - .06) / .10, st(w_ - .082 + w * 1.6 - .42 * a, .012)[:, 0] * st(u - .150 + w, .03)[:, 0] * st(.325 - u + w * 1.4 - .5 * a, .02)[:, 0], 3, np.maximum(.6 * st(w_ - .10 + w, .04)[:, 0] * st(.06 - u, .08)[:, 0], .15 * st(u - .215 + w * 2, .06)[:, 0] * np.clip(.35 + .9 * szum(v, 46, 47), 0, 1)))      # biały śliniak, brązowawa kryza
    j = st(w_ - .075 + w - .35 * np.clip(a - .06, 0, .3), .03) * st(u - .06, .12); return futro(v, (-w_ - .06) / .10, j)
mesh_sdf('tulow', 'fur', f, lo, h, ctul, .7); PIV.update(mied=(0, -.30, .70), tulow=tuple(SIO)); tors = f
# obroża z zawieszką: po niej z daleka widać, kto jedzie
uo = DLU - (.055 if FUN else .070); from scipy import ndimage as nd_; lk, hk = (-.22, -.30, .84), .0036; Pk = grid(lk, (.22, .20, 1.22), hk); tk = nd_.map_coordinates(tors, [(Pk[..., k] - lo[k]) / h for k in range(3)], order=3, mode='nearest'); pl = (Pk - SIO) @ OS - uo - .10 * ((Pk - SIO) @ FR); g_ = np.maximum(np.maximum(tk - .015, -(tk - .001)), np.abs(pl) - (.013 if FUN else .015)); mesh_sdf('tulow', 'cloth', g_, lk, hk, (.95, .33, .02) if FUN else (.01, .50, .58), .18)
for w_ in np.arange(.05, .35, .001):
    q_ = SIO + OS * (uo + .10 * w_) + FR * w_; i = tuple(np.round((q_ - np.array(lo)) / h).astype(int))
    if tors[i] > .017: break
zaw = q_ - [0, 0, .020]; bm('tulow', 'chrome', (.80, .56, .16) if FUN else (.72, .74, .78), lambda: O.primitive_cylinder_add(vertices=28, radius=.019, depth=.0045, location=tuple(zaw), rotation=(math.pi / 2 - .25, 0, 0)), .0012)
# ---------------- łapy ----------------
def cz(n, seg, k, kol, extra=None): czlon(n, seg, k, kol, extra)
def knoga(z0, seed, tyl=False):
    if not FUN: return lambda v: futro(v, 0 * v[:, 2] + .08, st(z0 + .014 * szum(v, 24, seed) - v[:, 2], .03), seed)
    # białe skarpetki z rudą obwódką; z tyłu rude aż po stopę, a jasne same palce
    def k(v): w = .014 * szum(v, 24, seed) + .005 * szum(v, 110, seed + 1); d = z0 + w - v[:, 2]; return futro(v, 0 * d, st(d - (.075 if tyl else 0), .020) * (.22 if tyl else 1), seed, (st(d + (.075 if tyl else .038 + .03 * np.sin(np.arctan2(v[:, 1] - v[:, 1].mean(), v[:, 0] - v[:, 0].mean()) * 1.0)), .020))[:, 0])
    return k
if FUN: BAR, LAM, LAP, BIOD, UDO, GOL, G1, G2, RL = wsp(.118, -.115, .955), .150, .135, wsp(.130, -.215, .735), .165, .135, 1.12, 1.10, .043
else: BAR, LAM, LAP, BIOD, UDO, GOL, G1, G2, RL = wsp(.100, -.090, 1.055), .240, .235, wsp(.092, -.265, .715), .300, .285, .98, .98, .044
for s, L in ((-1, 'L'), (1, 'R')):
    a = BAR * [s, 1, 1]; b = a - [0, 0, LAM]; c = b - [0, 0, LAP]; K = knoga(c[2] + (.075 if FUN else .10), 60 + s)
    czlon('ra' + L, [(a, a * .4 + b * .6, .062 * G1, .047 * G1, (.9, 1, 1)), (a * .4 + b * .6, b, .047 * G1, .040 * G1, o)], .02, K); czlon('pr' + L, [(b, b * .5 + c * .5, .040 * G1, .033 * G1, o), (b * .5 + c * .5, c, .033 * G1, .032 * G1, o)], .015, K)
    czlon('dl' + L, [(c, c + [0, .004, -.012], .033 * G1, .034 * G1, o), (c + [-.06, -.05, -.05], c + [.06, .10, .02], .001, .001, o)], .015, knoga(9, 62 + s), pieszczota(s, c[0], c[1], c[2] - .012, RL, .034)); PIV.update({'ra' + L: a, 'pr' + L: b, 'dl' + L: c})
    for dx, dy in ((-.030, .030), (-.011, .046), (.011, .046), (.030, .030)): p_ = c + [dx, .034 + dy, -.024]; cyl('dl' + L, 'leather', (.055, .040, .034) if FUN else (.03, .027, .027), p_ + [0, .008, .002], p_ + [0, .022, -.006], .0052, .001, 8, .0022)
    a = BIOD * [s, 1, 1]; b = a - [0, 0, UDO]; c = b - [0, 0, GOL]; K = knoga(c[2] + (.05 if FUN else .10), 70 + s, True)
    czlon('ud' + L, [(a, a * .5 + b * .5, .104 * G2, .080 * G2, (.80, 1, 1)), (a * .5 + b * .5, b, .080 * G2, .053 * G2, (.9, 1, 1))], .03, K); czlon('go' + L, [(b, b * .5 + c * .5, .053 * G2, .038 * G2, o), (b * .5 + c * .5, c, .038 * G2, .032 * G2, o)], .02, K)
    czlon('st' + L, [(c, c + [0, .01, -.02], .033 * G2, .037 * G2, o), (c + [-.06, -.05, -.07], c + [.06, .17, .02], .001, .001, o)], .02, knoga(9, 72 + s, True), pieszczota(s, c[0], c[1], c[2] - .022, RL, .062 if FUN else .085)); PIV.update({'ud' + L: a, 'go' + L: b, 'st' + L: c})
    y0 = .062 if FUN else .085
    for dx, dy in ((-.030, .030), (-.011, .046), (.011, .046), (.030, .030)): p_ = c + [dx, y0 + dy, -.036]; cyl('st' + L, 'leather', (.055, .040, .034) if FUN else (.03, .027, .027), p_ + [0, .008, .002], p_ + [0, .024, -.006], .0055, .001, 8, .0024)
# ---------------- głowa: układ jak w rider.py (kark na 0, .05, 1.48), potem przesunięta na szyję ----------------
SZ = wsp(0, .05, 1.48); n0 = len(WSZ); lo, h = (-.21, -.09, 1.40), .0040; P = grid(lo, (.21, .47, 1.84), h); S_ = P.copy(); S_[..., 0] = np.abs(S_[..., 0])
if FUN:      # lisia główka: szerokie czoło, wąski, zgrabny pyszczek
    f = cone(S_, (0, .04, 1.47), (0, .07, 1.60), .098, .100); f = smin(f, cone(S_, (0, .055, 1.660), (0, .125, 1.662), .118, .108, (1.05, 1.02, .94)), .04); f = smin(f, cone(S_, (.032, .130, 1.700), (.028, .095, 1.716), .060, .062), .05)
    f = smin(f, cone(S_, (.066, .100, 1.612), (.048, .180, 1.600), .060, .044), .045); f = smin(f, cone(S_, (0, .15, 1.624), (0, .292, 1.602), .069, .047, (1.0, 1, .88)), .038); f = smin(f, cone(S_, (.024, .220, 1.584), (.020, .300, 1.580), .034, .029), .018); zu = cone(S_, (0, .12, 1.552), (0, .276, 1.516), .054, .028, (1, 1, .66)); NO = wsp(0, .338, 1.618)
    OD = wsp(.33, .94, .07); OKO0, RO_, GL = (.030, .09, 1.678), .0225, .0165
else:        # klin owczarka: płaska czaszka, długa zwężająca się kufa, mocna żuchwa
    f = cone(S_, (0, .02, 1.47), (0, .05, 1.60), .116, .108); f = smin(f, cone(S_, (0, .045, 1.660), (0, .122, 1.662), .118, .108, (1.04, 1.03, .92)), .04); f = smin(f, cone(S_, (.034, .132, 1.704), (.030, .06, 1.714), .056, .060), .045); f = smin(f, cone(S_, (.082, .050, 1.620), (.076, .020, 1.540), .060, .058, (.9, 1, 1)), .05)
    f = smin(f, cone(S_, (.066, .092, 1.612), (.048, .185, 1.604), .062, .047), .045); f = smin(f, cone(S_, (0, .15, 1.628), (0, .322, 1.606), .073, .052, (.98, 1, .90)), .036); f = smin(f, cone(S_, (.026, .225, 1.588), (.021, .325, 1.582), .037, .031), .018); zu = cone(S_, (0, .11, 1.554), (0, .300, 1.517), .058, .030, (1, 1, .66)); NO = wsp(0, .372, 1.626)
    OD = wsp(.37, .92, .08); OKO0, RO_, GL = (.030, .09, 1.682), .0212, .0155
OD = OD / np.linalg.norm(OD); cza_ = f; f = smin(f, zu, .004)
def na_skorze(skad, kier, g):
    for t in np.arange(0, .3, .0008):
        q_ = np.array(skad) + np.array(kier) * t; i = tuple(np.round((q_ - np.array(lo)) / h).astype(int))
        if g[i] > 0: return q_
OKO = na_skorze(OKO0, OD, cza_) - OD * GL; f = smin(f, np.linalg.norm((S_ - OKO - [0, -.002, .012]) * [.9, 1, 1], axis=-1) - RO_ * 1.16, .014); f = -smin(-f, np.linalg.norm(S_ - OKO, axis=-1) - RO_, .006)      # wał nad okiem i oczodół
if not FUN: f = -smin(-f, cone(S_, (0, .235, 1.735), (0, .160, 1.768), .008, .014), .03)      # bruzda czołowa
Mg, Md = (1.549, .30) if FUN else (1.550, .24)
def cgl(v):
    s_ = v * [1, 1, 1]; s_[:, 0] = np.abs(s_[:, 0]); x, y, z = s_.T; w = .005 * szum(v, 60, 91) + .002 * szum(v, 190, 92); r = np.linalg.norm(s_ - OKO, axis=1); n_ = np.linalg.norm((s_ - NO) * [1, 1, 1.1], axis=1)
    if FUN:
        # siwy pyszczek i broda, rude policzki przy pysku i dwie rude kropki nad oczami, dalej sama czerń
        si = np.maximum(.55 * st(.046 + w * 1.5 - n_, .025)[:, 0] * st(NO[2] - .004 - z, .012)[:, 0], (st(1.572 + w * 1.6 - z, .020) * st(y - .16, .06))[:, 0]); po = (st(1.596 + w * 2 - z, .02) * st(y - .10, .04) * st(.215 - y, .04))[:, 0]
        br = st(.0085 - np.linalg.norm((s_ - OKO - [-.008, .0, .034]) * [.75, .5, 1.15], axis=1) + w * .5, .010)[:, 0]; pol = np.maximum((st(.034 + w * 1.5 - np.linalg.norm((s_ - [.078, .118, 1.602]) * [.35, 1, .85], axis=1), .014))[:, 0], .9 * (st(.010 + w - np.linalg.norm((s_ - OKO - [.030, -.028, -.020]) * [.5, .8, 1], axis=1), .009))[:, 0]) * st(x - .034, .012)[:, 0]
        zi, _ = ziarno(v, 31); c = futro(v, .5 + 0 * z, 0 * z, 9, np.maximum(np.maximum(br * .38, po * .25), pol * .95)); c = mx(c, KREM * [.92, .78, .55], .42 * pol[:, None] * zi); c = mx(c, SIW * (.62 + .75 * zi), (si[:, None] * (.62 + .5 * zi)).clip(0, .95)); c = mx(c, KREM * .95, st(1.548 + w - z, .02) * st(y - .15, .04) * .7); c = mx(c, SAD * .5, .85 * st(RO_ + .008 + w * .5 - r, .008)); c = mx(c, SAD, .5 * st(.040 + w - n_, .02) * st(z - NO[2] - .004, .01))
    else:
        c = futro(v, 0 * x, st(.075 + w - n_, .05) * .7, 9); c = mx(c, CZA * .8, .8 * st(RO_ + .006 - r, .008))
    gora, dol = Mg + .10 * np.maximum(0, .22 - y), Mg - Md * (y - .13); p_ = st(gora + .003 - z, .006) * st(z - dol - .010, .006) * st(y - .165, .02) * st(.070 - x, .01); return mx(c, (.13, .038, .038), p_)
mesh_sdf('glowa', 'fur', f, lo, h, cgl, .62); PIV['glowa'] = tuple(SZ)
def kul(n, mat, col, c, r_, sc_=(1, 1, 1), rot=(0, 0, 0), sg=20): bm(n, mat, col, lambda: O.primitive_uv_sphere_add(segments=sg, ring_count=sg // 2 + 2, radius=r_, location=tuple(map(float, c)), scale=sc_, rotation=rot))
# nos z nozdrzami jako jedna bryła
ln, hn = NO - [.05, .05, .045], .0022; Pn = grid(ln, NO + [.05, .035, .04], hn); Sn = Pn.copy(); Sn[..., 0] = np.abs(Sn[..., 0]); kn = .92 if FUN else .90; q_ = (Sn - NO) / kn
g_ = smin(cone(q_, (0, -.006, .004), (.015, -.010, .003), .0205, .0165, (1, 1, .86)), cone(q_, (0, -.004, -.004), (0, -.006, -.022), .0125, .0065), .010); g_ = -smin(-g_, cone(q_, (.0135, .013, -.001), (.024, .004, .001), .0050, .0030, (1, 1, .8)), .003); g_ = -smin(-g_, cone(q_, (0, .016, .002), (0, .012, -.022), .0016, .0016), .003)
mesh_sdf('glowa', 'leather', g_ * kn, ln, hn, (.020, .014, .013) if FUN else (.011, .010, .011), .35)
for s, L in ((-1, 'L'), (1, 'R')):
    e = OKO * [s, 1, 1]; dv = OD * [s, 1, 1]; d = Vector(dv); e_ = Vector(e); R3 = d.to_track_quat('Z', 'Y').to_euler(); k = RO_ / .0215; kul('glowa', 'chrome', (.010, .006, .005), e, .0208 * k)
    def tec(v, e=e, d=dv): q = v - e; q = q - (q @ d)[:, None] * d; r = np.linalg.norm(q, axis=1) / (.0176 * k); fi = np.arctan2(q[:, 2], q[:, 0]); c = np.tile(wsp(.115, .042, .018) if FUN else wsp(.36, .165, .040), (len(v), 1)) * (.85 + .25 * np.sin(fi * 23 + 2 * np.sin(fi * 7)))[:, None]; return mx(c, (.012, .008, .006), st(r - .90, .12))
    bm('glowa', 'chrome', (1, 1, 1), lambda: O.primitive_uv_sphere_add(segments=26, ring_count=14, radius=.0184 * k, location=tuple(e_ + d * .0042 * k), scale=(1, 1, .98), rotation=R3)); ob = WSZ[-1]; vv = np.empty(len(ob.data.vertices) * 3, np.float32); ob.data.vertices.foreach_get('co', vv); vv = vv.reshape(-1, 3); ar = np.ones((len(vv), 4), np.float32); ar[:, :3] = tec(vv); ob.data.color_attributes['Col'].data.foreach_set('color', ar.ravel())
    zr = e_ + d * .0125 * k; kul('zr' + L, 'chrome', (.0025, .002, .002), zr, .0120 * k, (1, 1, .84), R3); PIV['zr' + L] = tuple(zr); kul('glowa', 'glow', (.5, .5, .5), e_ + d * .0218 * k + Vector((.0050, 0, .0062)), .0018, sg=8)
    # powieka obraca się w dół przy mrugnięciu
    lp, hp = tuple(e - .030), .0030; Pp = grid(lp, tuple(e + .030), hp); ro = Pp - e; rn = np.linalg.norm(ro, axis=-1); g_ = np.maximum(np.maximum(rn - .0245 * k, .0208 * k - rn), -(ro @ np.array([s * .24, -.62, .75])) + (.0050 if FUN else .0030)); mesh_sdf('po' + L, 'cloth', g_, lp, hp, lambda v: futro(v, 0 * v[:, 0], 0 * v[:, 0], 11), .3); PIV['po' + L] = tuple(e)
    # stojące ucho: wygięta muszla; u owczarka wysoka, u Funi szersza, niższa i rozchylona na boki
    b0, t0 = (wsp(s * .082, .040, 1.722), wsp(s * .204, .056, 1.815)) if FUN else (wsp(s * .070, .040, 1.738), wsp(s * .106, .052, 1.888)); le, he = tuple(np.minimum(b0, t0) - .062), .0036; Pe = grid(le, tuple(np.maximum(b0, t0) + ([.034, .110, .034] if FUN else .034)), he); DU = np.linalg.norm(t0 - b0); os_ = (t0 - b0) / DU; pr = wsp(s * (.20 if FUN else .34), .94, 0); pr = pr - (pr @ os_) * os_; pr /= np.linalg.norm(pr); bok = np.cross(os_, pr)
    def pole(p): r = p - b0; u = r @ os_ / DU; r = r - (r @ os_)[..., None] * os_; X, Y = r @ bok, r @ pr; return u, X, Y + .022 - 7.5 * X ** 2 - .014 * u - (.30 if s > 0 else .14) * np.maximum(0, u - .45) ** 2 * (1 if FUN else 0), .0610 * np.clip(1 - u, 0, 1.25) ** (.44 if FUN else .62) * (1.04 if FUN else 1) * (1 + .16 * np.sin(np.clip(u, 0, 1) * 3.1))
    u, X, pz, sz = pole(Pe); g_ = np.maximum(np.maximum(np.abs(pz) - (.0046 + (.004 * np.clip(u, 0, 1) if FUN else 0)), np.abs(X) - sz), np.maximum(-u - .20, u - 1) * .14)
    def cu_(v): u, X, pz, sz = pole(v); c = futro(v, 0 * u, 0 * u, 13); k_ = st(pz - .0012, .003); w = mx(np.tile(wsp(.230, .140, .095) if FUN else wsp(.075, .050, .044), (len(v), 1)), (.028, .020, .019), st(.25 - u, .4)); w = mx(w, CZB, st(np.abs(X) - sz * .72, .014)); return c * (1 - k_) + w * k_
    mesh_sdf('uc' + L, 'cloth', g_, le, he, cu_, .7); PIV['uc' + L] = tuple(b0)
    for i in range(9): q = b0 + pr * .004 + bok * ((i - 4) * .0044); path('uc' + L, 'cloth', (.16, .145, .135) if FUN else (.05, .045, .046), [tuple(q), tuple(q + os_ * .034 + pr * .011), tuple(q + os_ * (.052 + .008 * (i % 3)) + pr * .015 + bok * (i - 4) * .0016)], .0009, 3)
    for i in range(5): z0, y0 = NO[2] - .034 - .007 * (i % 3), NO[1] - .040 - .012 * (i // 2); p0 = wsp(s * (.036 + .003 * (i // 2)), y0, z0); L_ = .070 - .006 * (i % 3); el = -.25 + .12 * i; path('glowa', 'cloth', (.30, .26, .22) if FUN else (.05, .05, .052), [tuple(p0), tuple(p0 + [s * L_ * .5, .008, L_ * .5 * el + .004]), tuple(p0 + [s * L_, -.012, L_ * el - .006])], .00048, 4)
# język wystaje z uśmiechniętego pyska
yk = NO[1] - .040; lj, hj = (-.045, .13, 1.44), .0050; Pj = grid(lj, (.045, yk + .06, 1.60), hj); fj = smin(cone(Pj, (0, .17, Mg + .004 - .30 * .04), (0, yk - .004, Mg - Md * (yk - .13) + .012), .027, .026, (1, 1, .34)), cone(Pj, (0, yk - .004, Mg - Md * (yk - .13) + .006), (0, yk + .016, Mg - Md * (yk - .13) - (.034 if FUN else .022)), .025, .019, (1, .40, 1)), .012); mesh_sdf('glowa', 'cloth', fj, lj, hj, (.66, .17, .19), .6)
SG = 1.0 if FUN else .98; dG = KAR + [0, .012, .012]
for w in WSZ[n0:]: w.data.transform(Matrix.Translation(Vector(dG)) @ Matrix.Scale(SG, 4) @ Matrix.Translation(Vector(-SZ)))
for n in list(PIV):
    if n == 'glowa' or n[:2] in ('zr', 'po', 'uc'): PIV[n] = tuple((np.array(PIV[n]) - SZ) * SG + dG)
# ---------------- ogon ----------------
NO_ = 10; DL = .050 if FUN else .058; p0 = wsp(0, -.470, .760) if FUN else wsp(0, -.415, .705); GR = (lambda u: .034 + .058 * np.sin(np.clip(u * 1.04, 0, 1) * math.pi) ** .8 * (1 - .15 * u) - .012 * u) if FUN else (lambda u: .034 + .044 * np.sin(np.clip(u * 1.06, 0, 1) * math.pi) ** .8 * (1 - .30 * u) - .016 * u)
for k in range(NO_):
    a = p0 + [0, -DL * k, 0]; b = a + [0, -DL, 0]; r0, r1 = GR(k / NO_), GR((k + 1) / NO_); m_ = max(r0, r1) + .014; le, he = tuple(b - m_), .0056; Po = grid(le, tuple(a + m_), he); mesh_sdf(f'og{k}', 'fur', cone(Po, a, b, r0, r1), le, he, lambda v, k=k: mx(futro(v, 0 * v[:, 0], 0 * v[:, 0], 17), np.array([.50, .48, .46]), .80 * st(p0[2] - .022 - v[:, 2] + .012 * szum(v, 60, 19), .022) * np.clip(ziarno(v, 23)[0] * 1.3 - .1, 0, 1) * min(1, max(0, (k - 2) / 4))), .4); PIV[f'og{k}'] = tuple(a)
PIV = {k: tuple(map(float, v)) for k, v in PIV.items()}
_k = _c('# ---- AO do wierzchołków', "PIV = dict(body"); _e = _s[_s.index("blob = b''; hdr = []"):_s.index('# ---- podgląd')].replace('c[:, 3] = ao.reshape(-1, 4)[:, 0]', "c[:, 3] = np.maximum(ao.reshape(-1, 4)[:, 0], .60 if mat in ('fur', 'cloth') else .8)").replace('rider-mesh.json', KTO + '-mesh.json').replace('rider.json', KTO + '.json')
exec(_k); exec(_e)
if '--preview' in sys.argv:
    exec(_s[_s.index("    rough = dict("):_s.index("    for i, (p, cel, ob_)")].replace('\n    ', '\n')[4:]); hh = float(dG[2] + .15)
    for i, (p, cel, ob_) in enumerate((((2.1, .9, 1.3), (0, -.1, .85), 60), ((.55, 1.55, hh + .1), (0, .05, hh), 95), ((1.5, .1, hh + .05), (0, .08, hh), 95), ((-1.3, -1.8, 1.5), (0, -.2, .85), 60))): co.location = p; cu.lens = ob_; co.rotation_euler = (Vector(cel) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = str(WORK / f'{KTO}_{i}.png'); bpy.ops.render.render(write_still=True)
