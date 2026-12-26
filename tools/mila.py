"""Kotka Mila: bury dachowiec z bielą. Ten sam szkielet i zapis co latka4.py, w skali Łatki (gra zmniejsza ją do rozmiaru kota). Głowa, uszy, powieki, źrenice i ogon to osobne węzły.
Użycie: python mila.py <fonty> <web/assets> <roboczy> [--preview]   →   mila.json, mila-mesh.json. Przód: +Y, ziemia: z = 0."""
from pathlib import Path
_s = (Path(__file__).parent / 'rider.py').read_text(); _c = lambda a, b: _s[_s.index(a):_s.index(b)]
exec(_s[:_s.index('# ---- nadwozie')].replace('bevel_resolution = 3', 'bevel_resolution = 0')); exec(_c('def szum(', 'def spots('))
BIEL, BURY, CIEM, SZAR, ROZ, RUDY = map(np.array, ((.80, .775, .735), (.175, .112, .066), (.026, .020, .015), (.255, .200, .148), (.62, .27, .23), (.30, .135, .055)))
BARK, LOK, NAD, DLP = (.074, .235, .465), (.079, .190, .305), (.070, .207, .112), (.070, .205, .055)
BIO, KOL, SKO, DLT = (.078, -.335, .485), (.098, -.245, .318), (.080, -.425, .178), (.080, -.385, .055); SZY = (0, .385, .715); G0 = np.array([0, .47, .76])
mx = lambda c, k, a: c * (1 - a) + np.asarray(k) * a; st = lambda x, w=.02: np.clip(x / w + .5, 0, 1)[:, None]
def pregi(v, u, f, seed, w=.34):      # nieregularne, postrzępione pręgi wzdłuż współrzędnej u
    return np.clip((np.sin(u * f + 1.5 * szum(v, 16, seed) + .5 * szum(v, 50, seed + 1)) - w) * 2.2, 0, 1)[:, None]
def siersc(v, grz, pr, seed=3):      # bury z ziarnem (agouti), ciemniejszy na grzbiecie, z pręgami
    w = v * [1.5, .55, 1.2]; z = np.clip(.5 + .42 * szum(w, 260, seed) + .30 * szum(w, 520, seed + 2), 0, 1)[:, None]; k = np.clip(.5 + .55 * szum(w, 95, seed + 7), 0, 1)[:, None]; c = mx(BURY, SZAR, z * .85) * (1 + .20 * szum(v, 26, seed + 5))[:, None].clip(.65, 1.35); c = mx(c, CIEM, .44 * (1 - z) + .20 * k); c = mx(c, CIEM, np.clip(pr, 0, 1) * (.42 + .30 * (1 - z))); return mx(c, CIEM * 1.5, np.clip(grz, 0, 1)[:, None] * (.70 + .22 * (1 - z)))
def ctul(v):
    x, y, z = v.T; a = np.abs(x); n1, n2 = .012 * szum(v, 22, 41), .005 * szum(v, 90, 42); w = n1 + n2; c = siersc(v, (z - .615) / .055 * (a < .09) * .9 + .12, pregi(v, y + .25 * (z - .5), 78, 7)); c = mx(c, RUDY, .30 * st(.50 - z, .06) * st(-.02 - y, .3))
    b = st(.462 - .055 * np.clip((-.06 - y) / .12, 0, 1) + .16 * np.clip(y - .02, 0, .12) + w - z, .016)      # brzuch
    pt = st(z - .755 + .5 * (.40 - y) + w, .02); b = np.maximum(b, st(y + .45 * np.clip(.60 - z, -.05, .2) - .185 + w, .014) * st(.345 - .55 * np.clip(z - .66, 0, .1) + .5 * np.clip(.66 - z, 0, .3) + w + .06 - y, .014)); b = np.maximum(b, st(y - .28, .02) * (1 - pt))      # obroża z bieli, zamknięta na karku
    b = np.maximum(b, st(y - .24 + w, .02) * st(.655 + w - z, .014))      # pierś i gardło
    l = np.clip((-.13 - y) / .27, 0, 1); b = np.maximum(b, st(.050 - .036 * l + .7 * w - np.abs(x - .012 + .010 * np.sin(y * 21)), .010) * st(z - .58, .02) * st(-.165 + w - y, .012) * st(y + .435, .012))      # klin na zadzie
    b = np.minimum(b, 1 - st(.030 + w - np.hypot((y - .235 - .10 * (z - .58)) * 1.15, np.maximum(0, np.abs(z - .575) - .075)), .012) * st(-.035 - x, .01))      # ciemna smuga na lewej łopatce
    return mx(c, BIEL * (1 + .02 * szum(v, 60, 44))[:, None], b)
def cnoga(gora, dol, wewn, seed):      # biel od dołu do wysokości 'dol' i po wewnętrznej stronie
    def f(v): x, y, z = v.T; w = .012 * szum(v, 24, seed) + .005 * szum(v, 90, seed + 1); c = siersc(v, 0 * z + .10, pregi(v, z + .3 * y, 85, seed + 2)); return mx(c, BIEL * (1 + .02 * szum(v, 60, seed))[:, None], np.maximum(st(dol + w - z, .014), st(wewn - np.abs(x) + w, .012)))
    return f
def czlon(n, seg, k, kol, extra=None):
    p = np.concatenate([np.array([a, b]) for a, b, *_ in seg]); m = max(max(q[2:4]) for q in seg) + .03; lo = p.min(0) - m; h = .0064; G = grid(lo, p.max(0) + m, h); d = None
    for a, b, r1, r2, sq in seg: c_ = cone(G, a, b, r1, r2, sq); d = c_ if d is None else smin(d, c_, k)
    if extra: d = extra(G, d)
    mesh_sdf(n, 'fur', d, lo, h, kol, .55)
# ---------------- tułów ----------------
lo, h = (-.22, -.52, .30), .0082; P = grid(lo, (.22, .48, .88), h); S_ = P.copy(); S_[..., 0] = np.abs(S_[..., 0])
f = cone(S_, (0, .195, .515), (0, .02, .528), .126, .142, (.98, 1, 1.02)); f = smin(f, cone(S_, (0, .02, .525), (0, -.27, .548), .150, .142, (1.06, 1, .98)), .07); f = smin(f, cone(S_, (0, -.06, .448), (0, -.25, .452), .102, .092, (1.05, 1, .85)), .05)      # klatka, brzuch, fałd
f = smin(f, cone(S_, (0, .235, .575), (0, .330, .665), .116, .094), .07); f = smin(f, cone(S_, (0, .330, .665), (0, .400, .735), .088, .080), .05); f = smin(f, cone(S_, (0, .290, .510), (0, .25, .455), .074, .07), .05)      # szyja, pierś
f = smin(f, cone(S_, (.050, .205, .610), (.070, .245, .470), .062, .058, (.72, 1, 1)), .045); f = smin(f, cone(S_, (.052, -.290, .555), (.072, -.335, .470), .098, .084, (.8, 1, 1)), .05); f = smin(f, cone(S_, (0, -.36, .588), (0, -.425, .585), .062, .042), .04)
mesh_sdf('tulow', 'fur', f, lo, h, ctul, .7)
# ---------------- nogi: miękkie, zaokrąglone łapy z czterema palcami ----------------
def lapka(s, x, y, r):
    def f(G, d):
        d = smin(d, cone(G, (s * x, y - .022, .040), (s * x, y + .032, .036), r, r * .95, (1, 1, .82)), .022)
        for k, (dx, dy) in enumerate(((-.030, .040), (-.011, .057), (.011, .057), (.030, .040))): d = smin(d, cone(G, (s * x + dx, y + dy - .018, .034), (s * x + dx, y + dy, .025), .0185, .0170, (.9, 1, 1)), .007)
        return np.maximum(d, .004 - G[..., 2])
    return f
PIV = dict(tulow=(0, -.06, .56)); o = (1, 1, 1)
for s, L in ((-1, 'L'), (1, 'P')):
    m = lambda p: np.array(p) * [s, 1, 1]; a, b, c, d = map(m, (BARK, LOK, NAD, DLP)); K = cnoga(0, .9, .045, 60 + s)
    czlon('pu' + L, [(a, a * .35 + b * .65, .056, .041, (.8, 1, 1)), (a * .35 + b * .65, b, .041, .036, o)], .02, K); czlon('pl' + L, [(b, b * .4 + c * .6, .036, .029, o), (b * .4 + c * .6, c, .029, .028, o)], .015, K)
    czlon('ps' + L, [(c, d, .028, .030, o), ((s * .070, .16, .05), (s * .070, .27, .03), .001, .001, o)], .015, K, lapka(s, .070, .205, .040)); PIV.update({'pu' + L: a, 'pl' + L: b, 'ps' + L: c})
    a, b, c, d = map(m, (BIO, KOL, SKO, DLT)); K = cnoga(0, .300, .040, 70 + s); K2 = cnoga(0, .235, .070, 80 + s)
    czlon('tu' + L, [(a, a * .4 + b * .6, .088, .064, (.72, 1, 1)), (a * .4 + b * .6, b, .064, .046, (.9, 1, 1))], .03, K); czlon('tl' + L, [(b, b * .45 + c * .55, .045, .032, o), (b * .45 + c * .55, c, .031, .026, (.9, 1, 1))], .02, K2)
    czlon('ts' + L, [(c, (s * .080, -.392, .060), .027, .028, (.95, 1, 1)), ((s * .080, -.43, .05), (s * .080, -.32, .03), .001, .001, o)], .02, K2, lapka(s, .080, -.385, .038)); PIV.update({'tu' + L: a, 'tl' + L: b, 'ts' + L: c})
# ---------------- głowa: okrągła, krótki pyszczek, pełne policzki ----------------
OKO = np.array([.0485, .5530, .7690]); OD = np.array([.36, .92, .10]); OD = OD / np.linalg.norm(OD); lo, h = (-.15, .29, .60), .0040; P = grid(lo, (.15, .64, .91), h); S_ = P.copy(); S_[..., 0] = np.abs(S_[..., 0])
f = cone(S_, (0, .435, .770), (0, .495, .772), .100, .093, (1.06, 1, .95)); f = smin(f, cone(S_, (.050, .480, .738), (.040, .515, .728), .055, .044), .035); f = smin(f, cone(S_, (0, .39, .715), (0, .44, .75), .080, .088), .04)
f = smin(f, cone(S_, (0, .515, .790), (0, .588, .750), .034, .0165, (1.05, 1, 1)), .028); f = smin(f, cone(S_, (.018, .560, .724), (.0200, .588, .725), .032, .0240, (1, 1, .92)), .016); f = smin(f, cone(S_, (0, .545, .706), (0, .573, .703), .026, .0170, (1.1, 1, 1)), .014)
f = smin(f, cone(S_, (.030, .540, .802), (.062, .525, .795), .016, .014), .022); f = -smin(-f, cone(S_, OKO + OD * .012, OKO + OD * .030, .0205, .0235, (1, 1, .92)), .010); f = -smin(-f, cone(S_, (0, .606, .7215), (0, .598, .7120), .0022, .0022), .003); f = -smin(-f, cone(S_, (.004, .604, .7110), (.028, .588, .7045), .0018, .0014), .003); glowa = f
def cgl(v):
    x, y, z = v.T; a = np.abs(x); w = .0040 * szum(v, 60, 91) + .0018 * szum(v, 190, 92); q = np.zeros(len(v)); c = siersc(v, q + .05, q[:, None] + 0, 9); c = mx(c, RUDY * .9, .42 * st(z - .70, .1)); t = np.clip((z - .79) / .09, 0, 1)
    lin = lambda d, g, m: st(g + .6 * w - np.abs(d), .005) * m; cz = (y > .44)[:, None]      # „M” na czole i kreski biegnące ku karkowi
    for x0, x1, g in ((.012, .010, .0038), (.027, .030, .0046), (.044, .058, .0042)): c = mx(c, CIEM, .80 * lin(a - (x0 + (x1 - x0) * t), g, st(z - .797, .012)))
    c = mx(c, CIEM, .78 * lin(z - (.752 - .55 * (a - .070)), .0050, st(a - .068, .008) * st(.115 - a, .02))); c = mx(c, CIEM, .62 * lin(z - (.727 - .35 * (a - .075)), .0042, st(a - .074, .008))); c = mx(c, CIEM, .40 * pregi(v, np.hypot(a - .1, z - .77), 190, 95, .5) * st(a - .075, .02))
    s_ = np.stack([a, y, z], 1); r = np.linalg.norm((s_ - OKO) * [1, .8, 1.08], axis=1); c = mx(c, SZAR * 1.75, .55 * st(.040 + w - r, .012)); c = mx(c, CIEM, .95 * st(.0272 - r, .004)); c = mx(c, CIEM, .85 * lin((z - .7665) + .25 * (a - .068), .0034, st(a - .064, .004) * st(.086 - a, .008)))
    # biel: strzałka od czoła, rozszerza się między oczami w cały pyszczek, brodę i gardło
    ks = .0035 + .30 * np.clip(.832 - z, 0, .035) + 1.05 * np.clip(.786 - z, 0, .2); b = st(ks + w - a, .005) * st(.834 + 2 * w - z, .008) * st(y - .47, .03); b = np.maximum(b, st(.724 - .10 * (a - .05) + 1.4 * w - z, .007) * st(y - .455 + w, .012)); b = np.maximum(b, st(.690 + w - z, .01)); b = b * (1 - st(.0262 - r, .003)); c = mx(c, BIEL, b)
    c = mx(c, CIEM * 3, .30 * st(.0014 - np.abs((z - .7265) - .004 * np.sin(np.floor(a * 160) * 2.1)), .002) * st(np.sin(a * 900) - .55, .5) * st(a - .012, .004) * st(.034 - a, .004) * st(y - .575, .01))      # kropki wąsów
    pys = st(.0032 - np.abs(z - (.7115 - .23 * a)), .003) * st(.027 - a, .004) * st(y - .575, .008); pys = np.maximum(pys, st(.0024 - a, .002) * st(.727 - z, .004) * st(z - .710, .004) * st(y - .585, .008)); return mx(c, (.20, .075, .070), .85 * pys)
mesh_sdf('glowa', 'fur', f, lo, h, cgl, .55); PIV['glowa'] = SZY
def kul(n, mat, col, c, r_, sc_=(1, 1, 1), rot=(0, 0, 0), sg=22): bm(n, mat, col, lambda: O.primitive_uv_sphere_add(segments=sg, ring_count=sg // 2 + 2, radius=r_, location=tuple(map(float, c)), scale=sc_, rotation=rot))
lo, h = (-.03, .57, .72), .0016; Pn = grid(lo, (.03, .625, .77), h); Sn = Pn.copy(); Sn[..., 0] = np.abs(Sn[..., 0]); g_ = smin(cone(Sn, (0, .5985, .7485), (.0125, .5945, .7490), .0076, .0062), cone(Sn, (0, .6010, .7440), (0, .6005, .7345), .0074, .0038), .005); g_ = -smin(-g_, cone(Sn, (.0078, .6050, .7410), (.0125, .6000, .7430), .0024, .0016), .002)
mesh_sdf('glowa', 'leather', g_, lo, h, lambda v: mx(np.tile(ROZ * .92, (len(v), 1)), (.10, .035, .03), .8 * st(.0040 - np.linalg.norm((np.stack([np.abs(v[:, 0]), v[:, 1], v[:, 2]], 1) - [.0085, .6045, .7412]), axis=1), .003)), .25)      # różowy nosek
for s, L in ((-1, 'L'), (1, 'P')):
    e = OKO * [s, 1, 1]; d = Vector(OD * [s, 1, 1]); R3 = d.to_track_quat('Z', 'Y').to_euler(); e_ = Vector(e); kul('glowa', 'chrome', (.012, .009, .007), e, .0258)
    def tec(v, e=np.array(e), d=np.array(d)): q = v - e; q = q - (q @ d)[:, None] * d; r = np.linalg.norm(q, axis=1) / .0232; k = np.arctan2(q[:, 2], q[:, 0]); c = mx(np.tile(np.array([.46, .40, .085]), (len(v), 1)), (.20, .245, .070), st(r - .60, .5)); c = c * (.85 + .25 * np.sin(k * 23 + 2 * np.sin(k * 7)))[:, None]; return mx(c, (.02, .016, .010), st(r - .93, .10))
    bm('glowa', 'chrome', (1, 1, 1), lambda: O.primitive_uv_sphere_add(segments=28, ring_count=16, radius=.0236, location=tuple(e_ + d * .0042), scale=(1, 1, .98), rotation=R3)); ob = WSZ[-1]; vv = np.empty(len(ob.data.vertices) * 3, np.float32); ob.data.vertices.foreach_get('co', vv); vv = vv.reshape(-1, 3); ar = np.ones((len(vv), 4), np.float32); ar[:, :3] = tec(vv); ob.data.color_attributes['Col'].data.foreach_set('color', ar.ravel())
    kul('zr' + L, 'chrome', (.0025, .002, .002), e_ + d * .0164, .0154, (1, 1, .84), R3); PIV['zr' + L] = tuple(e_ + d * .0164)      # źrenica: zwęża się w słońcu
    kul('glowa', 'glow', (.55, .55, .55), e_ + d * .0276 + Vector((.0050, 0, .0068)), .0019, sg=8)
    def pow_(v, s=s): return mx(siersc(v, 0 * v[:, 0] + .1, 0 * v[:, :1], 11), CIEM, .5 * st(.004 - np.abs(v[:, 2] - .764), .006))
    lo, h = tuple(e - .036), .0034; Pp = grid(lo, tuple(e + .036), h); g_ = np.linalg.norm(Pp - e, axis=-1) - .0302; ro = (Pp - e); g_ = np.maximum(g_, .0262 - np.linalg.norm(ro, axis=-1)); g_ = np.maximum(g_, -(ro @ np.array([s * .20, -.62, .76])) + .0070); mesh_sdf('po' + L, 'cloth', g_, lo, h, pow_, .25); PIV['po' + L] = tuple(e)      # powieka górna: obraca się w dół
    # ucho: cienka, wygięta muszla z różowym wnętrzem i rudym brzegiem
    b0, t0 = np.array([s * .066, .438, .838]), np.array([s * .101, .440, .934]); lo, h = tuple(np.minimum(b0, t0) - .062), .0036; Pe = grid(lo, tuple(np.maximum(b0, t0) + .030), h); os_ = (t0 - b0) / np.linalg.norm(t0 - b0); u = (Pe - b0) @ os_ / np.linalg.norm(t0 - b0); r = Pe - b0; r = r - (r @ os_)[..., None] * os_; pr = np.array([s * .42, .90, 0.]); pr = pr - (pr @ os_) * os_; pr /= np.linalg.norm(pr); bok = np.cross(os_, pr); X, Y = r @ bok, r @ pr
    sz = (.0490 * np.clip(1 - u, 0, 1.3) ** .66) * (1 + .12 * np.sin(np.clip(u, 0, 1) * 3.1)); pow_z = Y + .020 - 8.5 * X ** 2 - .010 * u; g_ = np.maximum(np.abs(pow_z) - .0042, np.abs(X) - sz); g_ = np.maximum(g_, np.maximum(-u - .22, u - 1) * .12)
    def cucho(v, b0=b0, os_=os_, pr=pr, bok=bok, D=np.linalg.norm(t0 - b0)):
        q = v - b0; u = q @ os_ / D; r = q - (q @ os_)[:, None] * os_; X, Y = r @ bok, r @ pr; pz = Y + .020 - 8.5 * X ** 2 - .010 * u; c = siersc(v, .25 + .5 * np.clip(u, 0, 1), 0 * u[:, None], 13); sz = (.0490 * np.clip(1 - u, 0, 1.3) ** .66); k = st(pz - .0010, .003); w = mx(np.tile(np.array([.40, .215, .165]), (len(v), 1)), (.15, .075, .055), st(.16 - u, .4)); w = mx(w, (.40, .235, .125), st(np.abs(X) - sz * .80, .012)); return c * (1 - k) + w * k
    mesh_sdf('uc' + L, 'cloth', g_, lo, h, cucho, .7); PIV['uc' + L] = tuple(b0)
    for k in range(11): x0 = s * (.012 + .005 * k); y0 = .440 + .0; q = b0 + pr * .004 + bok * ((k - 5) * .0036 - .004); path('uc' + L, 'cloth', (.52, .42, .34), [tuple(q), tuple(q + os_ * .030 + pr * .010), tuple(q + os_ * (.045 + .006 * (k % 3)) + pr * .013 + bok * (k - 5) * .0015)], .00075, 3)      # włoski w uchu
    for k in range(6): z0, y0 = .7215 + .0045 * (k % 3), .588 - .0065 * (k // 2); p0 = np.array([s * (.026 + .002 * (k // 2)), y0, z0]); L_ = .135 - .012 * (k % 3); el = (-.10 + .10 * k) - .12; path('glowa', 'cloth', (.86, .86, .84), [tuple(p0), tuple(p0 + [s * L_ * .42, .012, L_ * .42 * el + .008]), tuple(p0 + [s * L_ * .78, .000, L_ * .78 * el + .004]), tuple(p0 + [s * L_, -.020, L_ * el - .010])], .00050, 5)      # wąsy
    for k in range(2): path('glowa', 'cloth', (.80, .80, .78), [(s * (.040 + .010 * k), .545, .806), (s * (.050 + .014 * k), .560, .835), (s * (.066 + .018 * k), .560, .858)], .00045, 4)
# ---------------- ogon: łańcuch ogniw, pręgi i czarny koniec ----------------
NO_, DL = 10, .068
for k in range(NO_):
    r0, r1 = (.0365 - .0013 * k), (.0365 - .0013 * (k + 1)) * (.72 if k == NO_ - 1 else 1); a = np.array([0, -.425 - DL * k, .590]); b = a + [0, -DL, 0]; lo, h = tuple(np.minimum(a, b) - .05), .0060; Po = grid(lo, tuple(np.maximum(a, b) + .05), h)
    def cog(v, k=k): u = (-.425 - v[:, 1]) / DL; c = siersc(v, .22 + .10 * (v[:, 2] > .60) + 0 * u, np.clip((np.sin(u * 4.6 + .3 * szum(v, 40, 5)) + .15) * 3.5, 0, 1)[:, None], 17); c = mx(c, CIEM, .55 * np.clip((np.sin(u * 4.6 + .3 * szum(v, 40, 5)) + .15) * 3.5, 0, 1)[:, None]); return mx(c, CIEM * .8, st(u - 7.6 + .15 * szum(v, 60, 6), .5))
    mesh_sdf(f'og{k}', 'fur', cone(Po, a, b, r0, r1), lo, h, cog, .35); PIV[f'og{k}'] = tuple(a)
PIV = {k: tuple(map(float, v)) for k, v in PIV.items()}
g3 = lambda p: [round(float(p[0]), 4), round(float(p[2]), 4), round(float(-p[1]), 4)]
KOSCI = dict(miednica=[0, .565, .165], klatka=[0, .565, -.115], szyja1=[0, .600, -.285], szyja2=[0, .660, -.340], lopL=[-.058, .635, -.180], lopP=[.058, .635, -.180], palpL=g3((-DLP[0], DLP[1], .044)), palpP=g3((*DLP[:2], .044)), paltL=g3((-DLT[0], DLT[1], .044)), paltP=g3((*DLT[:2], .044)))
_k = _c('# ---- AO do wierzchołków', "PIV = dict(body"); _e = _s[_s.index("blob = b''; hdr = []"):_s.index('# ---- podgląd')].replace('c[:, 3] = ao.reshape(-1, 4)[:, 0]', "c[:, 3] = np.maximum(ao.reshape(-1, 4)[:, 0], .66 if mat in ('fur', 'cloth') else .8)").replace('rider-mesh.json', 'mila-mesh.json').replace('rider.json', 'mila.json').replace("json.dump(dict(parts=hdr,", "json.dump(dict(kot=1, kosci=KOSCI, wagi=dict(n0=[.60, -.265], nd=[.115, -.115], lo=[.625, -.180], mi=[.02, .28], kl=[.0, -.21]), szyja=[SZY[0], SZY[2], -SZY[1]], ogon=[0, .590, .425], ogniwa=NO_, dl=DL, parts=hdr,")
import collections; _n = collections.Counter()
for o_ in WSZ: _n[o_['node'] + ' ' + o_['mat']] += len(o_.data.polygons)
print(_n.most_common(14))
exec(_k); exec(_e)
import json, base64, zlib; _q = A / 'mila-mesh.json'; _r = base64.b64decode(json.loads(_q.read_text())[0]); _q.write_text(json.dumps([base64.b64encode(zlib.compress(_r, 9)).decode()])); print('spakowane', _q.stat().st_size // 1024, 'KB')
if '--preview' in sys.argv:
    exec(_s[_s.index("    rough = dict("):_s.index("    for i, (p, cel, ob_)")].replace('\n    ', '\n')[4:])
    for i, (p, cel, ob_) in enumerate((((2.0, .9, .85), (0, 0, .45), 70), ((.25, 2.2, .95), (0, .3, .60), 110), ((-.55, 1.05, .95), (0, .50, .765), 85), ((-1.2, -1.5, 1.6), (0, -.05, .50), 75), ((0.0, 1.35, .78), (0, .50, .765), 100))): co.location = p; cu.lens = ob_; co.rotation_euler = (Vector(cel) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = str(WORK / f'mila_{i}.png'); bpy.ops.render.render(write_still=True)
