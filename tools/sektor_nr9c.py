# Parterowy dom przy Słonecznej Polanie 9c według zdjęć: biały tynk, grafitowa blacha na rąbek, elewacja z desek, okno narożne, taras w narożniku, garaż cofnięty pod dach, ogród i brama dwuskrzydłowa. Nakładka na sektor polana; miejsce robi nr9c_sektor.py.
# Układ domu i działki: a wzdłuż frontu od narożnika tarasu na wschód, b w głąb działki (od drogi na północ), z od podłogi parteru.
XG, YG = (-1798, -1706), (590, 660); O9 = np.array((-1744.175, 626.472)); EA, EB = np.array((.9505, -.3107)), np.array((.3107, .9505)); hx = lambda a, b: tuple(O9 + EA * a + EB * b); OKR = lambda *r: Polygon([hx(*p) for p in r]); PR = lambda a0, b0, a1, b1: OKR((a0, b0), (a1, b0), (a1, b1), (a0, b1)); KA = math.atan2(EA[1], EA[0])
ODZ = PR(-46, -26.5, 31.7, 19.15)      # poza tym czworokątem gra i siatka należą do sektora polana
W, G, ZF = 21.93, 11.5, 28.97; GA0, GB0, AE = 14.85, 4.5, 13.33; DZI = PR(-13, -5.5, 27.4, 16.0); BR0, BR1 = 15.0, 19.6      # brama wjazdowa
DOM = OKR((0, 0), (AE, 0), (AE, 5.4), (GA0, 5.4), (GA0, GB0), (W, GB0), (W, G), (0, G)); SP5 = Point(hx(9, 2)); TRASA = LineString([hx(*p) for p in ((31, -9.6), (17.4, -9.6), (17.4, -1.6), (9, -3.2), (-3.5, -3.2), (-5, 6), (-4, 13.8), (9, 13.8), (24.6, 13.6), (24.6, 2))])
_P = json.load(open(A / 'polana.json')); _t = _P['teren']; _gr = np.frombuffer(zlib.decompress(base64.b64decode(_P['grunt'])), 'u1'); _n = _t['nx'] * _t['ny']; _H = (np.cumsum((_gr[:_n].astype(int) + (_gr[_n:2 * _n].astype(int) << 8)).reshape(_t['ny'], _t['nx']), 1) & 65535) / 200 - 5
def SZWY(X, Y, z, w):      # na granicy ten sam teren co wokół, w środku wygładzony
    from scipy.ndimage import gaussian_filter
    X, Y = np.asarray(X, float), np.asarray(Y, float); c = [(Y - _t['y']) / 2, (X - _t['x']) / 2]; h = map_coordinates(_H, c, order=1, mode='nearest'); global _HS
    if '_HS' not in globals(): _HS = gaussian_filter(_H, 1.6)
    k = np.clip(shapely.distance(ODZ.exterior, shapely.points(X, Y)) / 3, 0, 1) * shapely.contains_xy(ODZ, X, Y); k = k * k * (3 - 2 * k); return h * (1 - k) + map_coordinates(_HS, c, order=3, mode='nearest') * k
PLASKO += [(PR(-1.4, -1.2, W + .4, G + .5), lambda X, Y: ZF - .44 - .012 * np.clip((np.asarray(X) - O9[0]) * EB[0] + (np.asarray(Y) - O9[1]) * EB[1], 0, G), 2.6)]
def jed(kol, a, b):
    """ten sam odcień, losowa jasność"""
    f = los.uniform(a, b); return tuple(v * f for v in kol)
def wezg(plik, *nazwy):
    """jak wez, ale sięga też do funkcji zdefiniowanych wewnątrz bloków with"""
    zost = set(nazwy)
    for n in ast.walk(ast.parse((TU / plik).read_text())):
        m = {n.name} if isinstance(n, (ast.FunctionDef, ast.ClassDef)) else {t.id for t in n.targets if isinstance(t, ast.Name)} if isinstance(n, ast.Assign) else set()
        if m & zost: exec(compile(ast.Module([n], []), plik, 'exec'), globals()); zost -= m
    assert not zost, zost
def ZNAKI():
    """arkusz: deski elewacji, podłoga, meble, dywan, obraz, brama garażowa, drzwi, tabliczka, sosnowa boazeria domku"""
    from scipy.ndimage import gaussian_filter as gf
    global lw; lw = np.random.default_rng(9); src = (TU / 'sektor_szwagier.py').read_text(); d_ = next(n for n in ast.walk(ast.parse(src)) if isinstance(n, ast.FunctionDef) and n.name == 'deski'); ns = dict(np=np, gf=gf, lw=lw, Image=Image); exec(compile(ast.Module([d_], []), 'deski', 'exec'), ns); deski = ns['deski']
    def elew(w, h, rz, c0, dl):
        """deski z wyraźnym słojem: jasne i ciemne pasma, sęki, cień w każdej szparze"""
        Y, X = np.mgrid[0:h, 0:w].astype(float); hr = h // rz; o = np.zeros((h, w, 3))
        for r in range(rz):
            y = Y[r * hr:(r + 1) * hr] - r * hr; x = X[r * hr:(r + 1) * hr] + r * 911; f = gf(lw.standard_normal((hr, w)), (3, 60)); f /= f.std(); s_ = y / hr * lw.uniform(5, 8) + f * .9 + .35 * np.sin(x / lw.uniform(90, 150) + r); sl = .5 + .5 * np.sin(s_ * 6.283); n_ = gf(lw.standard_normal((hr, w)), (.7, 9)); n_ /= n_.std(); g_ = .80 + .30 * sl ** 1.6 + .05 * n_ + lw.uniform(-.07, .07)
            for _ in range(int(lw.integers(0, 3))): kx, ky = lw.uniform(0, w), lw.uniform(.25, .75) * hr; d2 = ((x - r * 911 - kx) / 16) ** 2 + ((y - ky) / 7) ** 2; g_ *= 1 - .45 * np.exp(-d2)
            t = g_[..., None] * np.array(c0) * (1 + np.array((.04, 0, -.10)) * lw.uniform(-1, 1)); t[:2] *= .34; t[2:4] *= .75; t[-1:] *= 1.12; k = int(lw.integers(60, w - 60)); t[:, k:k + 2] *= .5; o[r * hr:(r + 1) * hr] = t
        return Image.fromarray((np.clip(o, 0, 1) * 255).astype('u1'))
    _wstaw('elew', elew(880, 440, 5, (.57, .345, .175), 400)); _wstaw('dab', deski(880, 440, 8, 420, (.62, .45, .28))); _wstaw('mebel', deski(330, 165, 1, 2000, (.80, .60, .34), 1)); _wstaw('blat', deski(330, 165, 4, 380, (.78, .58, .33), .8)); _wstaw('taras', deski(440, 220, 5, 2000, (.55, .36, .21), .5))
    g_ = np.asarray(deski(700, 350, 5, 4000, (.275, .172, .122), .35)).astype(float); k = np.ones((350, 1, 1)); hr = 70
    for r in range(5): k[r * hr:r * hr + 3] = .35; k[r * hr + 34:r * hr + 37] = .55; k[r * hr + 37:r * hr + 39] = 1.25
    _wstaw('gar9', Image.fromarray((g_ * k).clip(0, 255).astype('u1')))
    s = gf(lw.standard_normal((300, 420)), 1.2); s /= s.std(); k = np.clip(.50 + .05 * s, 0, 1); k[:, ::14] *= .93; _wstaw('dywan', Image.fromarray((k[..., None] * np.array((205, 200, 190))).astype('u1')))
    im, d = _im(200, 270, (236, 234, 228)); [d.ellipse(e, fill=c) for e, c in (((30, 40, 130, 140), (120, 150, 130)), ((80, 110, 175, 215), (190, 140, 80)), ((45, 165, 105, 235), (60, 80, 90)))]; _wstaw('grafika', im)
    # drzwi: orzech, pas szczotkowanej stali z wąską szybą, napis kredą
    o = np.asarray(deski(420, 210, 1, 2000, (.33, .18, .12), 1).transpose(Image.ROTATE_90)).astype(float); o = np.asarray(Image.fromarray(o.astype('u1')).resize((300, 640))).astype(float); st_ = 172 + 12 * gf(lw.standard_normal((640, 300)), (.4, 26)) / .06 * .06 + 10 * np.linspace(-1, 1, 640)[:, None]; o[:, 52:122] = np.stack([st_[:, 52:122] * .97, st_[:, 52:122], st_[:, 52:122] * 1.03], -1); o[:, 50:52] *= .4; o[:, 122:124] *= .4; o[95:560, 74:102] = np.array((26, 30, 34)); o[95:560, 72:74] *= .5; o[95:560, 102:104] *= 1.1
    im = Image.fromarray(o.clip(0, 255).astype('u1')); d = ImageDraw.Draw(im); d.text((150, 74), 'C+M+B', font=_f(27), fill=(214, 206, 196)); d.text((196, 106), '2026', font=_f(25), fill=(208, 200, 190)); _wstaw('drzwi9', im.resize((236, 504), Image.LANCZOS))
    im, d = _im(200, 260, (22, 34, 58)); _txt(d, 200, 22, 'ul. Słoneczna Polana', 16); _txt(d, 200, 58, '9c', 112); d.rectangle([0, 204, 199, 259], fill=(58, 146, 168)); _txt(d, 200, 218, 'SEROCK', 26); _wstaw('nr9c', im)
    im, d = _im(200, 60, (150, 152, 154)); [d.rectangle([x, 0, x + 2, 60], fill=(96, 98, 100)) for x in range(0, 200, 9)]; _wstaw('zaluzja', im)
# ==== SCENA
from math import sin, cos, pi
for m_ in ('tynk', 'szyba'): MATS.append(m_)
LIT.append('tynk'); TILE['tynk'] = 4; HOST = set(); los = random.Random(16)
GRAF, CZARNY, SOFIT, OSC, BIEL, BRA9, BRAZ9 = (.125, .140, .168), (.035, .036, .040), (.075, .080, .092), (1.22, 1.21, 1.17), (1.30, 1.29, 1.25), (.31, .165, .095), (.235, .122, .070); STAL = (.62, .63, .65); BEZ = (1.18, 1.06, .84)
OBJ, INNE, MEB, OTW, DOSW, DACHB = {}, {}, [], [], [], set(); PT = 30; TG = math.tan(math.radians(PT)); ZK = 2.70; GR = .42; ZS = 2.55
wez('sektor_szwagier.py', 'mebel', 'gietkie', 'bx', 'lico', 'oscieza', 'tafla', 'okno', 'dbx', 'podloga', 'pl', 'pokoj', 'balustrada', 'sucha'); wezg('sektor_szwagier.py', 'krzeslo', 'mb'); _okno = okno
class gietkie(gietkie):
    """rośliny, które same już są miękkie, zostają przy swojej podstawie"""
    def __exit__(s, *a):
        for i in range(s.n, len(Q)):
            if Q[i][0] != 'krzew': INNE[i] = dict(lisc='krzew', grass='ggrass', metal='gmetal', tynk='gmetal')[Q[i][0]]; PODST[i] = s.b
def okno(*a, **k):
    global GRAF; s = GRAF; GRAF = BRA9; _okno(*a, **k); GRAF = s
UK = lambda: ramka(*hx(0, 0), ZF, KA); sg = lambda b: ZK + TG * min(b, G - b); sz9 = lambda b: ZK + TG * min(b - 2.7, G - b)      # spód dachu: część główna i garażowa
FS = lambda b0: ((lambda s, z, o: (s, b0 - o, z)), (0, -1, 0)); FN = lambda b0: ((lambda s, z, o: (s, b0 + o, z)), (0, 1, 0)); FE = lambda a0: ((lambda s, z, o: (a0 + o, s, z)), (1, 0, 0)); FW = lambda a0: ((lambda s, z, o: (a0 - o, s, z)), (-1, 0, 0))
def kafle(n, F, nn, s0, s1, z0, z1, w=1.9, h=.95, o=0., col=(1, 1, 1), dens=1., pion=False):
    """płaszczyzna z desek z arkusza: pełne powtórzenia w poziomie i w pionie, bez rozciągania"""
    u0, v0, u1, v1 = ZN[n]; S_, Z_ = (s0, s1), (z0, z1); i = 0; a = s0
    while a < s1 - 1e-4:
        b = min(s1, a + w * (.55 if i == 0 else 1)); fu = (b - a) / w; pu = los.random() * (1 - fu); c = z0
        while c < z1 - 1e-4: d = min(z1, c + h); fv = (d - c) / h; T_ = [(pu, 0), (pu + fu, 0), (pu + fu, fv), (pu, fv)]; q('znak', [F(a, c, o), F(b, c, o), F(b, d, o), F(a, d, o)], nn, col, uv=[(u0 + (u1 - u0) * s, 1 - v1 + (v1 - v0) * t) for s, t in T_], dens=dens); c = d
        a = b; i += 1
def cokol(F, n, s0, s1, przerwy=()):
    for a, b in zip([s0, *[p[1] for p in przerwy]], [*[p[0] for p in przerwy], s1]):
        if b - a > .05: lico(F, n, b, lambda s: -.17, [], -1.0, 'plaster', (.62, .62, .60), -.02, .9, a); q('metal', [F(a, -.17, 0), F(b, -.17, 0), F(b, -.17, -.03), F(a, -.17, -.03)], (0, 0, -1), (.5, .5, .5), dens=.3)
OSL, OKN, OKE = (3.85, 6.70, -.02, 2.25), (11.45, AE, .90, 2.25), (0, 2.35, .90, 2.25); OTD = (.95, 4.75, -.02, 2.25); OWB = (6.75, 8.15, -.02, 2.25); GBR = (16.0, 20.5, -.40, 1.86); ONN = [(2.6, 3.3, 1.30, 2.05)]; ONM = [(s, s + .62, 1.35, 2.10) for s in (15.5, 17.0, 18.5)]; NIS = (8.7, 11.1); ONZ = [(8.78, 9.35, .10, 2.25), (10.45, 11.02, .10, 2.25)]
with UK():
    # ----- mury -----
    F, n = FS(0); lico(F, n, AE, lambda s: ZK + .02, [OSL, OKN], -.17, 'tynk', BIEL, dens=1.2, s_0=3.75); cokol(F, n, 3.13, AE)
    oscieza(F, *OSL, .19); oscieza(F, *OSL, GR, col=OSC, od=.27); oscieza(F, OKN[0], AE - .19, *OKN[2:], .19, bok='l'); oscieza(F, OKN[0], AE - GR, *OKN[2:], GR, col=OSC, bok='l', od=.27)
    F, n = FE(AE); lico(F, n, 7.1, lambda s: sg(s) + .02, [OKE, (2.55, 5.4, -1, 2.42), (5.4, 7.1, -1, 2.3)], -.17, 'tynk', BIEL, dens=1.2, zal=(5.75,)); cokol(F, n, 0, 2.55); lico(F, n, 2.80, lambda s: -.25, [], -1.0, 'plaster', (.62, .62, .60), -.02, .8, 2.55); oscieza(F, .19, OKE[1], *OKE[2:], .19, bok='p'); oscieza(F, GR, OKE[1], *OKE[2:], GR, col=OSC, bok='p', od=.27)
    F, n = FN(G); lico(F, n, W, lambda s: ZK + .02, [*ONN, *ONM, (*NIS, -.05, 2.42)], -.17, 'tynk', BIEL, dens=1.0); cokol(F, n, 0, W)
    for o in ONN + ONM: oscieza(F, *o, .19); oscieza(F, *o, GR, col=OSC, od=.27); okno(F, n, *o); bx(F, 'metal', o[0] - .04, o[1] + .04, o[2] - .04, o[2], -.19, .05, BRAZ9)
    F, n = FW(0); lico(F, n, G, lambda s: sg(s) + .02, [(.75, 5.05, -.1, 2.30), OWB], -.17, 'tynk', BIEL, dens=1.2, zal=(G / 2,)); cokol(F, n, 5.05, G); cokol(F, n, 0, .75); oscieza(F, *OWB, .19); oscieza(F, *OWB, GR, col=OSC, od=.27); okno(F, n, *OWB, 2, r=.07); bx(F, 'metal', OWB[0] - .03, OWB[1] + .03, -.07, -.02, -.19, .05, BRAZ9)
    # ----- okna od frontu: trzy wysokie tafle salonu, okno narożne w kuchni -----
    F, n = FS(0); okno(F, n, *OSL, 3, r=.075); bx(F, 'metal', OSL[0] - .04, OSL[1] + .04, -.10, -.02, -.19, .06, BRAZ9)
    okno(F, n, OKN[0], AE - .19, *OKN[2:], 2, r=.075); F2, n2 = FE(AE); okno(F2, n2, .19, OKE[1], *OKE[2:], 1, r=.075, skrz=False); box('metal', AE - .34, AE - .16, .16, .34, OKN[2], OKN[3], BRA9); box('metal', OKN[0] - .05, AE + .09, -.09, .19, OKN[2] - .06, OKN[2], BRAZ9); box('metal', AE - .19, AE + .09, .19, OKE[1] + .05, OKN[2] - .06, OKN[2], BRAZ9)
    box('metal', 8.36, 8.52, -.012, 0, .02, .18, (1.0, .85, .55), 'b', .6); [box('metal', 8.38, 8.50, -.016, -.012, z, z + .012, (.45, .38, .25), 'b', .3) for z in (.05, .08, .11, .14)]      # kratka wentylacyjna
    # ----- wnęka wejściowa w deskach -----
    DR = (3.45, 4.50, -.20, 2.05); u0, v0, u1, v1 = ZN['elew']; F, n = FE(AE - .02)
    for a, b, c, d in ((2.40, DR[0], -.25, 2.42), (DR[1], 5.4, -.25, 2.42), (DR[0], DR[1], DR[3], 2.42)): kafle('elew', F, n, a, b, c, d, dens=1.3)
    for s, m in ((DR[0], (0, 1, 0)), (DR[1], (0, -1, 0))): kafle('elew', (lambda s_, z, o, s=s: (AE - .02 - s_, s, z)), m, 0, .16, DR[2], DR[3])
    q('znak', [(AE - .02, DR[0], DR[3]), (AE - .02, DR[1], DR[3]), (AE - .18, DR[1], DR[3]), (AE - .18, DR[0], DR[3])], (0, 0, -1), uv=[(u0, 1 - v1), (u0 + .3 * (u1 - u0), 1 - v1), (u0 + .3 * (u1 - u0), 1 - v1 + .03), (u0, 1 - v1 + .03)])
    F, n = FE(AE - .16); obraz('drzwi9', [F(DR[0], DR[2], 0), F(DR[1], DR[2], 0), F(DR[1], DR[3], 0), F(DR[0], DR[3], 0)], n, dens=2.2); [bx(F, 'metal', DR[1] - .02, DR[1], z, z + .10, 0, .03, STAL) for z in (.05, .95, 1.65)]
    tube('metal', [F(DR[0] + .09, .80, 0), F(DR[0] + .09, .80, .05), F(DR[0] + .25, .80, .055)], .012, STAL, 7, .6); bx(F, 'metal', DR[0] + .055, DR[0] + .125, .62, .90, 0, .008, STAL); bx(F, 'metal', DR[0] + .055, DR[0] + .125, 1.18, 1.32, 0, .008, STAL)
    wc = F(DR[1] - .30, 1.10, .05); [kepa((wc[0] + .01, wc[1] + .145 * cos(a), wc[2] + .145 * sin(a)), .062, (1, .3 * cos(a), .3 * sin(a)), los.choice([(.05, .10, .05), (.07, .13, .06)]), 'sw', (1, 0, .3), (.1, -sin(a), cos(a)), .5) for a in np.arange(0, 6.28, .17)]      # wieniec
    for a, r, c in ((.4, .034, (.62, .04, .05)), (1.25, .028, (1.3, .95, .45)), (2.6, .026, (1.3, .95, .45)), (3.9, .036, (.36, .03, .06)), (4.6, .027, (.70, .04, .05)), (5.3, .030, (.34, .20, .11)), (5.8, .026, (.34, .20, .11))): x, y, z = wc[0] + .05, wc[1] + .14 * cos(a), wc[2] + .14 * sin(a); tube('metal', [(x, y, z - r), (x, y, z - r * .55), (x, y, z + r * .55), (x, y, z + r)], [r * .2, r * .86, r * .86, r * .2], c, 8, .6)
    F, n = FS(5.4); kafle('elew', F, n, AE - .02, GA0, -.25, 2.42, dens=1.3); q('metal', [(AE, 2.6, 2.40), (GA0 + .1, 2.6, 2.40), (GA0 + .1, 5.4, 2.40), (AE, 5.4, 2.40)], (0, 0, -1), CZARNY, dens=.8); [q('metal', [(AE, y, 2.398), (GA0 + .1, y, 2.398), (GA0 + .1, y + .012, 2.398), (AE, y + .012, 2.398)], (0, 0, -1), (.012, .012, .014), dens=.3) for y in np.arange(2.7, 5.4, .16)]
    box('tynk', AE + .62, AE + .86, 4.0, 4.24, 2.33, 2.40, (.9, .9, .9), 'u', .6); q('glow', [(AE + .64, 4.02, 2.327), (AE + .84, 4.02, 2.327), (AE + .84, 4.22, 2.327), (AE + .64, 4.22, 2.327)], (0, 0, -1), (1, .88, .70, 1.5), dens=0); light((AE + .74, 4.12, 2.27), (0, 0, -1), .2, .2, (1, .82, .58), 70)
    # posadzka wejścia, krawędź z pionowych kostek, jasny pas, gumowa wycieraczka
    box('paving', AE - .20, GA0 + .10, 2.72, 5.4, -.7, -.22, (.74, .73, .72), 'dfb', 1.2); nk = 14
    for i in range(nk): x = AE + .02 + (GA0 + .06 - AE) * i / nk; box('tynk', x, x + (GA0 + .06 - AE) / nk - .008, 2.60, 2.74, -.72, -.218 + los.uniform(-.003, .003), jed((.30, .30, .31), .85, 1.15), 'db', .9)
    q('tynk', [(AE + .02, 2.80, -.216), (GA0 - .32, 2.80, -.216), (GA0 - .32, 2.90, -.216), (AE + .02, 2.90, -.216)], (0, 0, 1), BEZ, dens=.8); box('metal', AE - .1, AE + 1.05, 1.85, 2.55, -.43, -.405, (.045, .045, .05), 'd', .8)
    # ----- garaż: słupy, belka, cofnięta ściana, brama w kolorze orzecha -----
    box('tynk', 14.55, 15.05, 2.70, 3.15, -.7, 2.30, BIEL, 'ud', 1.2); box('tynk', AE + .02, W, 2.70, 3.02, 2.20, 2.72, BIEL, 'u', 1.1); F, n = FS(2.70); obraz('nr9c', [F(14.62, 1.30, .012), F(14.98, 1.30, .012), F(14.98, 1.77, .012), F(14.62, 1.77, .012)], n, dens=1.6); bx(F, 'metal', 14.61, 14.99, 1.29, 1.78, 0, .011, CZARNY)
    F, n = FS(GB0); lico(F, n, W - .4, lambda s: 2.35, [GBR], -.7, 'tynk', BIEL, dens=1.1, s_0=GA0); q('tynk', [(GA0, GB0, -.4), (GA0, 5.4, -.4), (GA0, 5.4, 2.45), (GA0, GB0, 2.45)], (-1, 0, 0), BIEL, dens=1.); oscieza(F, *GBR, .42, bok='lp')
    F, n = FE(W); BOK = (3.20, 4.05, .02, 1.95); lico(F, n, G, lambda s: sz9(s) + .02, [BOK], -.17, 'tynk', BIEL, dens=1.1, s_0=2.70, zal=(7.1,)); cokol(F, n, 2.70, G); oscieza(F, *BOK, .40); F, n = FW(W - .40); lico(F, n, GB0, lambda s: 2.35, [BOK], -.7, 'tynk', BIEL, dens=1., s_0=2.70); q('tynk', [(W - .4, 2.70, -.7), (W, 2.70, -.7), (W, 2.70, 2.3), (W - .4, 2.70, 2.3)], (0, -1, 0), BIEL, dens=1.2)
    [q('metal', [(x0, 3.02, 2.35), (x1, 3.02, 2.35), (x1, GB0, 2.35), (x0, GB0, 2.35)], (0, 0, -1), SOFIT, dens=.8) for x0, x1 in ((GA0 + .1, 18.3), (18.3, W - .4))]
    box('tynk', GA0 + .02, W - .4, 3.0, GB0 + .5, -.75, -.40, (.80, .78, .72), 'd', 1.1)      # jaśniejsza posadzka przed bramą
    F, n = FS(GB0); box('metal', 18.15, 18.35, GB0 - .10, GB0, 2.08, 2.22, CZARNY, 'b', .6); q('glow', [(18.17, GB0 - .104, 2.10), (18.33, GB0 - .104, 2.10), (18.33, GB0 - .104, 2.19), (18.17, GB0 - .104, 2.19)], (0, -1, -.3), (1, .92, .76, 1.6), dens=0); light((18.25, GB0 - .2, 2.08), None, .06, .06, (1, .86, .64), 150)
    g0, g1_, _, gz = GBR; h_ = (gz + .04 + .40) / 5; u0, v0, u1, v1 = ZN['gar9']
    for i in range(5):
        with mebel(f'bramag.{i}', .5):
            a, b = -.40 + i * h_, -.40 + (i + 1) * h_; bx(F, 'metal', g0 - .04, g1_ + .04, a + .003, b - .003, -.49, -.431, BRAZ9, dens=.6); vv = 1 - v1 + (v1 - v0) * i / 5; vw = vv + (v1 - v0) / 5; m_ = (g0 + g1_) / 2
            for s0, s1, t0, t1 in ((g0 - .04, m_, 0, 1), (m_, g1_ + .04, 1, 0)): q('znak', [F(s0, a + .003, -.4295), F(s1, a + .003, -.4295), F(s1, b - .003, -.4295), F(s0, b - .003, -.4295)], n, uv=[(u0 + (u1 - u0) * s, 1 - 0 - (1 - v)) for s, v in ((t0, vv), (t1, vv), (t1, vw), (t0, vw))], dens=1.)
            bx(F, 'metal', g0 - .035, g1_ + .035, a + .006, b - .006, -.4915, -.489, (.60, .615, .63), dens=1.0)
            for s in (g0 + .25, (g0 + g1_) / 2, g1_ - .25): bx(F, 'metal', s - .03, s + .03, b - .06, b, -.500, -.489, (.55, .56, .58), dens=.4)
            if i == 0: bx(F, 'grass', g0 - .04, g1_ + .04, -.415, -.396, -.48, -.44, (.03, .03, .032), dens=.4)
            if i == 1: bx(F, 'metal', g0 + .16, g0 + .20, a + .12, a + .26, -.43, -.40, CZARNY, dens=.5)
    for s in (g0 - .075, g1_ + .05): bx(F, 'metal', s, s + .025, -.38, 1.84, -.50, -.425, STAL, dens=.5); tube('metal', [(s + .0125, GB0 + .46 + .30 * (1 - cos(t)), 1.84 + .30 * sin(t)) for t in np.linspace(0, pi / 2, 7)] + [(s + .0125, GB0 + 3.05, 2.14)], .018, STAL, 5, .5)
    box('metal', 18.23, 18.27, GB0 + .44, GB0 + 3.4, 2.22, 2.26, (.55, .56, .58), dens=.4); box('metal', 18.1, 18.4, GB0 + 3.35, GB0 + 3.85, 2.15, 2.32, (.10, .105, .115), dens=.6)
    # wnętrze garażu: pusty, regał z pudłami, świetlówki
    ga0, ga1, gb0, gb1 = 15.10, W - GR, GB0 + GR, G - GR; pokoj(ga0, ga1, gb0, gb1, -.38, 2.33, (.98, .98, .96), 'fb', .5, False); F, n = FN(G); lico(lambda s, z, o: (s, gb1, z), (0, -1, 0), ga1, lambda s: 2.33, ONM, -.38, 'tynk', OSC, 0, .5, ga0); lico(lambda s, z, o: (s, gb0, z), (0, 1, 0), ga1, lambda s: 2.33, [GBR], -.38, 'tynk', OSC, 0, .5, ga0); q('tynk', [(ga0, gb0, -.38), (ga1, gb0, -.38), (ga1, gb1, -.38), (ga0, gb1, -.38)], (0, 0, 1), (.46, .46, .46), dens=.6)
    [box('metal', ga0 + .02, ga0 + .42, 6.6, 10.6, z, z + .03, (.35, .36, .38), dens=.4) for z in (-.1, .45, 1.0, 1.55)]; [box('metal', ga0 + .05, ga0 + .38, 6.75 + k * .75, 7.3 + k * .75, z + .03, z + .32, los.choice([(.5, .36, .22), (.16, .24, .36), (.34, .35, .36), (.55, .53, .48)]), dens=.4) for z in (-.1, .45, 1.0) for k in range(5)]
    for a in (17.0, 19.8): box('metal', a - .06, a + .06, 7.2, 8.44, 2.27, 2.33, (.9, .9, .9), dens=.5); q('glow', [(a - .035, 7.22, 2.266), (a + .035, 7.22, 2.266), (a + .035, 8.42, 2.266), (a - .035, 8.42, 2.266)], (0, 0, -1), (.92, .96, 1, 1.7), dens=0); light((a, 7.8, 2.25), (0, 0, -1), .08, 1.2, (.92, .96, 1), 34)
    # ----- taras: deski na ścianach, czarny sufit, kule, przeszklone drzwi do salonu, dwa stopnie -----
    F, n = FS(5.4); kafle('elew', F, n, .02, 3.13, -.05, 2.62, dens=1.3); F, n = FW(3.13); [kafle('elew', F, n, a, b, c, d, dens=1.3) for a, b, c, d in ((0, OTD[0], -.05, 2.62), (OTD[1], 5.4, -.05, 2.62), (OTD[0], OTD[1], OTD[3], 2.62))]; F, n = FS(0); kafle('elew', F, n, 3.13, 3.76, -.17, ZK, o=.01, dens=1.3); F, n = FE(3.76); kafle('elew', F, n, -.012, 0, 0, 1)
    F, n = FW(3.13); oscieza(F, *OTD, .19, mat='metal', col=BRAZ9); oscieza(F, *OTD, GR, col=OSC, od=.27); okno(F, n, *OTD, 3, r=.08); F, n = FE(0); q('tynk', [(GR, 5.05, -.05), (GR, 5.4, -.05), (GR, 5.4, 2.62), (GR, 5.05, 2.62)], (1, 0, 0), BIEL, dens=.8)
    box('tynk', 0, .72, 0, .75, -.7, 2.32, BIEL, 'ud', 1.3); box('tynk', 0, 3.13, 0, .34, 2.30, 2.72, BIEL, 'u', 1.0); box('tynk', .005, GR, .34, 5.4, 2.30, 2.72, BIEL, 'ul', 1.0); q('tynk', [(GR, 5.05, -.05), (0, 5.05, -.05), (0, 5.05, 2.3), (GR, 5.05, 2.3)], (0, -1, 0), BIEL, dens=1.)
    q('metal', [(GR, .34, 2.60), (3.13, .34, 2.60), (3.13, 5.4, 2.60), (GR, 5.4, 2.60)], (0, 0, -1), CZARNY, dens=.8); [q('metal', [(GR, y, 2.598), (3.13, y, 2.598), (3.13, y + .012, 2.598), (GR, y + .012, 2.598)], (0, 0, -1), (.012, .012, .014), dens=.3) for y in np.arange(.5, 5.4, .16)]; box('metal', .06, .20, .75, 5.05, 2.18, 2.30, CZARNY, dens=.8); [box('metal', .10, .16, y, y + .05, -.02, 2.2, CZARNY, dens=.5) for y in (.76, 5.0)]
    for x, y in ((1.7, 3.35), (1.95, 1.75)): tube('metal', [(x, y, 2.6), (x, y, 2.2)], .006, CZARNY, 5, .3); tube('metal', [(x, y, 2.2), (x, y, 2.12)], [.03, .045], (.9, .62, .3), 8, .5); tube('glow', [(x, y, 2.13), (x, y, 2.09), (x, y, 1.99), (x, y, 1.92), (x, y, 1.90)], [.03, .085, .115, .075, .01], (1, .80, .52, .95), 14, 0); light((x, y, 1.98), None, .1, .1, (1, .78, .50), 62)
    KST = lambda: jed((.30, .30, .315), .82, 1.18); box('paving', .10, 3.13, .12, 5.4, -.7, -.035, (.62, .62, .64), 'dfl', 1.3); q('paving', [(-.02, .12, -.034), (.10, .12, -.034), (.10, 5.3, -.034), (-.02, 5.3, -.034)], (0, 0, 1), (.62, .62, .64), dens=.8)
    for d, z0, z1 in ((.0, -.62, -.03), (.36, -.7, -.21), (.72, -.75, -.36)):      # stopnie z kostek stawianych na sztorc, od południa i od zachodu
        x0, x1, y0, y1 = -.10 - d, 3.74 if d < .1 else 3.2 - d * .6, -.10 - d, 5.05
        for L0, L1, f in ((x0, x1, 0), (y0, y1, 1)):
            m = round((L1 - L0) / .115)
            for i in range(m): s0, s1 = L0 + (L1 - L0) * i / m, L0 + (L1 - L0) * (i + 1) / m - .007; box('tynk', *((s0, s1, y0, y0 + .15) if f == 0 else (x0, x0 + .15, s0, s1)), z0, z1 + los.uniform(-.003, .003), KST(), 'd', .8)
        if d > .1: q('paving', [(x0 + .14, y0 + .14, z1 - .004), (x1, y0 + .14, z1 - .004), (x1, y0 + .42, z1 - .004), (x0 + .14, y0 + .42, z1 - .004)], (0, 0, 1), (.66, .66, .68), dens=1.1); q('paving', [(x0 + .14, y0 + .42, z1 - .004), (x0 + .42, y0 + .42, z1 - .004), (x0 + .42, y1, z1 - .004), (x0 + .14, y1, z1 - .004)], (0, 0, 1), (.66, .66, .68), dens=1.1)
        else: [q('tynk', P_, (0, 0, 1), BEZ, dens=.8) for P_ in ([(x0 + .22, y0 + .22, z1 - .001), (3.7, y0 + .22, z1 - .001), (3.7, y0 + .31, z1 - .001), (x0 + .22, y0 + .31, z1 - .001)], [(x0 + .22, y0 + .31, z1 - .001), (x0 + .31, y0 + .31, z1 - .001), (x0 + .31, y1, z1 - .001), (x0 + .22, y1, z1 - .001)])] if False else None
    q('tynk', [(.80, .20, -.032), (3.0, .20, -.032), (3.0, .29, -.032), (.80, .29, -.032)], (0, 0, 1), BEZ, dens=.8); q('tynk', [(.20, .85, -.032), (.29, .85, -.032), (.29, 4.95, -.032), (.20, 4.95, -.032)], (0, 0, 1), BEZ, dens=.8)
    # meble tarasowe: owalny stół na skrzyżowanych nogach, narożna ława z listew, skrzynia, taboret, grill pod czarnym pokrowcem, lampa
    dt = lambda *a, **k: dbx('taras', *a, **k)
    with ramka(1.85, 2.5, -.03, .25), mebel('stolt', 1.2):
        P_ = [(.92 * cos(t), .52 * sin(t)) for t in np.linspace(0, 2 * pi, 21)[:-1]]; u0, v0, u1, v1 = ZN['taras']; T9 = lambda x, y: (u0 + (u1 - u0) * (.5 + x * .5), 1 - v0 - (v1 - v0) * (.5 + y * .85))
        for i in range(10): a, b = P_[i], P_[i + 1]; c, d = P_[-i - 1 if i else 0], P_[-i]; k = [P_[i], P_[i + 1], P_[(20 - i - 1) % 20], P_[(20 - i) % 20]]; q('znak', [(*p, .72) for p in k], (0, 0, 1), uv=[T9(*p) for p in k], dens=1.4)
        for a, b in zip(P_, P_[1:] + P_[:1]): q('znak', [(*a, .68), (*b, .68), (*b, .72), (*a, .72)], (a[0], a[1] * 2, 0), uv=[T9(0, 0), T9(.2, 0), T9(.2, .05), T9(0, .05)], dens=.7)
        for x in (-.55, .55): dt(x - .04, x + .04, -.34, .34, 0, .07); dt(x - .035, x + .035, -.32, .32, .61, .68); [tube('deck', [(x, s * .28, .07), (x, -s * .24, .61)], .032, (1.25, .62, .30), 5, .7) for s in (-1, 1)]
        dt(-.55, .55, -.03, .03, .30, .36)
    for id_, x, y, a, L in (('lawat', 2.0, 4.92, 0, 1.75), ('lawat2', .62, 4.0, pi / 2, 1.5)):
        with ramka(x, y, -.03, a), mebel(id_, .9):
            [dt(-L / 2, L / 2, -.26 + k * .13, -.15 + k * .13, .40, .43) for k in range(4)]; [dt(-L / 2, L / 2, .27, .30, .48 + k * .11, .57 + k * .11) for k in range(3)]; [dt(x_, x_ + .06, -.26, -.20, 0, .40) for x_ in (-L / 2, L / 2 - .06)]; [dt(x_, x_ + .06, .22, .30, 0, .82) for x_ in (-L / 2, L / 2 - .06)]; dt(-L / 2, L / 2, -.26, -.23, .30, .40)
    with ramka(.62, 2.65, -.03, 0), mebel('skrzynia', .8): [dt(-.30, .30, -.45, .45, z, z + .10) for z in (.02, .13, .24, .35)]; dt(-.32, .32, -.47, .47, .46, .49)
    with ramka(2.35, 1.35, -.03, .4), mebel('taboret', .35): dt(-.19, .19, -.19, .19, .42, .45); [dt(sx * .15 - .02, sx * .15 + .02, sy * .15 - .02, sy * .15 + .02, 0, .42) for sx in (-1, 1) for sy in (-1, 1)]
    with ramka(2.62, .82, -.03, .15), mebel('grillp', .9):
        pr = [(.0, .40, .30), (.25, .39, .29), (.70, .41, .31), (.88, .40, .30), (1.05, .30, .27), (1.16, .16, .20)]; m = 14; ob_ = lambda r, i: (r[1] * (1 + .06 * sin(i * 2.7 + r[0] * 5)) * cos(2 * pi * i / m), r[2] * (1 + .07 * cos(i * 3.1 + r[0] * 7)) * sin(2 * pi * i / m), r[0])
        for a, b in zip(pr, pr[1:]): [q('tynk', [ob_(a, i), ob_(a, i + 1), ob_(b, i + 1), ob_(b, i)], (cos(2 * pi * (i + .5) / m), sin(2 * pi * (i + .5) / m), .2), (.030, .031, .034), dens=.9) for i in range(m)]
        [q('tynk', [ob_(pr[-1], i), ob_(pr[-1], i + 1), ob_(pr[-1], i + 7), ob_(pr[-1], i + 7)], (0, 0, 1), (.032, .033, .036), dens=.8) for i in range(0, m, 1)]
    with ramka(2.85, 5.0, -.03, 0), mebel('lampat', .25): tube('metal', [(0, 0, 0), (0, 0, .02), (0, 0, .03)], [.14, .14, .015], CZARNY, 12, .5); tube('metal', [(0, 0, 0), (0, 0, 1.65)], .012, CZARNY, 6, .4); [tube('metal', [(0, 0, 1.6 - k * .2), (s * .14, -.10, 1.68 - k * .2), (s * .20, -.16, 1.60 - k * .2)], [.012, .05, .07], CZARNY, 8, .5) for k, s in ((0, -1), (1, 1))]
    # ----- ściana północna: wnęka z drewnianym filarem między wąskimi oknami, kran, uchwyt na wąż, grill węglowy -----
    F, n = FN(G - .30); lico(F, n, NIS[1], lambda s: 2.42, ONZ, -.05, 'tynk', BIEL, dens=1., s_0=NIS[0]); [q('tynk', [(s, G - .3, -.05), (s, G, -.05), (s, G, 2.42), (s, G - .3, 2.42)], (d, 0, 0), BIEL, dens=.8) for s, d in ((NIS[0], 1), (NIS[1], -1))]; q('tynk', [(NIS[0], G - .3, 2.42), (NIS[1], G - .3, 2.42), (NIS[1], G, 2.42), (NIS[0], G, 2.42)], (0, 0, -1), BIEL, dens=.6)
    for o in ONZ: oscieza(F, *o, .12, od=0); okno(F, n, *o, o=-.05, r=.05, sk=.045)
    F, n = FN(G + .02); kafle('elew', F, n, 9.42, 10.38, -.17, 2.42, dens=1.2); [kafle('elew', (lambda s_, z, o, x=x: (x, G + .02 - s_, z)), (d, 0, 0), 0, .32, -.17, 2.42) for x, d in ((9.42, -1), (10.38, 1))]; box('metal', NIS[0] - .02, NIS[1] + .02, G - .3, G + .05, -.10, -.05, BRAZ9)
    F, n = FN(G); tube('metal', [F(13.2, -.5, .05), F(13.2, .15, .05), F(13.2, .20, .12), F(13.2, .15, .15)], .014, (.55, .42, .2), 6, .5); bx(F, 'metal', 13.17, 13.23, .20, .24, .02, .10, (.6, .1, .08)); bx(F, 'metal', 13.05, 13.35, .62, .92, 0, .03, CZARNY); bx(F, 'metal', 13.08, 13.32, .66, .70, .03, .17, CZARNY); bx(F, 'metal', 13.08, 13.32, .86, .90, .03, .17, CZARNY); bx(F, 'metal', 13.1, 13.13, .66, .90, .15, .17, CZARNY)
    with ramka(4.9, G + .75, -.60, 0), mebel('grillw', .5):
        tube('metal', [(-.36, 0, .78), (-.30, 0, .78), (.30, 0, .78), (.36, 0, .78)], [.05, .25, .25, .05], CZARNY, 14, .8); box('metal', -.34, .34, -.27, .27, .74, .78, (.06, .06, .065), dens=.5); [tube('metal', [(sx * .28, sy * .20, 0), (sx * .28, sy * .20, .72)], .014, CZARNY, 5, .4) for sx in (-1, 1) for sy in (-1, 1)]; box('metal', -.30, .30, -.22, .22, .22, .235, CZARNY, dens=.4); [tube('metal', [(-.31, sy * .21, .08), (-.27, sy * .21, .08)], .08, (.05, .05, .055), 12, .4) for sy in (-1, 1)]; tube('metal', [(-.18, -.27, .86), (-.18, -.31, .86), (.18, -.31, .86), (.18, -.27, .86)], .01, STAL, 5, .3)
    # ================= dach: blacha na rąbek stojący =================
    OK_, OG, GD = .80, .70, .26; C_, S_N = cos(math.radians(PT)), sin(math.radians(PT)); DOL_G = 2.7 - OK_
    POL = [(-OG, AE + OG, -OK_, G / 2, lambda b: ZK + TG * b, -1), (-OG, AE + OG, G + OK_, G / 2, lambda b: ZK + TG * (G - b), 1), (AE + .02, W + OG, DOL_G, 7.1, lambda b: ZK + TG * (b - 2.7), -1), (AE, W + OG, G + OK_, 7.1, lambda b: ZK + TG * (G - b), 1)]
    for nr, (x0, x1, b0, b1, zf, s) in enumerate(POL):
        N0 = (0, s * S_N, C_); e = lambda x, t, h: (x, b0 + (b1 - b0) * t + N0[1] * h, zf(b0 + (b1 - b0) * t) + GD + C_ * h); k0 = len(Q); n_ = round((x1 - x0) / .53); wk = (x1 - x0) / n_
        if nr == 1: n_ = round((AE - x0) / wk)      # od strony garażu tylna połać jest wspólna
        for i in range(n_):
            a, b = x0 + i * wk, min(x0 + (i + 1) * wk, x1); f = los.uniform(.93, 1.07); kol = tuple(v * f for v in (.200, .212, .236))
            for t0, t1 in ((0, .5), (.5, 1)): q('metal', [e(a, t0, 0), e(b, t0, 0), e(b, t1, 0), e(a, t1, 0)], N0, kol, dens=.8)
            for d, nn in ((0, (-1, 0, 0)), (.022, (1, 0, 0))): q('metal', [e(a + d, 0, 0), e(a + d, 1, 0), e(a + d, 1, .032), e(a + d, 0, .032)], nn, tuple(v * .80 for v in kol), dens=.16)
            q('metal', [e(a, 0, .032), e(a + .022, 0, .032), e(a + .022, 1, .032), e(a, 1, .032)], N0, tuple(v * 1.25 for v in kol), dens=.16)
        DACHB |= set(range(k0, len(Q))); xk = x0 + n_ * wk if nr == 1 else x1
        [q('metal', [e(a, 0, -.03), e(b, 0, -.03), e(b, 1, -.03), e(a, 1, -.03)], (0, 0, -1), (.03, .033, .04), dens=.12) for a, b in zip(np.linspace(x0, xk, 5), np.linspace(x0, xk, 5)[1:])]
        # okap: podbitka z paneli, deska, rynna z hakami
        bz = b0 - s * OK_; m = 6
        for i in range(m):
            p0, p1 = b0 + (bz - b0) * i / m, b0 + (bz - b0) * (i + 1) / m; p2 = p1 + (b0 - bz) * .02
            for a, b in zip(np.linspace(x0, xk, 5), np.linspace(x0, xk, 5)[1:]): q('metal', [(a, p0, zf(p0)), (b, p0, zf(p0)), (b, p2, zf(p2)), (a, p2, zf(p2))], (0, 0, -1), SOFIT, dens=.7)
            q('metal', [(x0, p2, zf(p2) + .008), (xk, p2, zf(p2) + .008), (xk, p1, zf(p1) + .008), (x0, p1, zf(p1) + .008)], (0, 0, -1), (.012, .012, .014), dens=.2)
        [q('metal', [(a, b0, zf(b0) - .03), (b, b0, zf(b0) - .03), (b, b0, zf(b0) + GD), (a, b0, zf(b0) + GD)], (0, s, 0), GRAF, dens=.7) for a, b in zip(np.linspace(x0, xk, 4), np.linspace(x0, xk, 4)[1:])]; yr, zr = b0 + s * .085, zf(b0) + GD - .10; tube('metal', [(x, yr, zr) for x in np.linspace(x0 - .02, xk + .02, 6)], .075, CZARNY, 9, .7); [box('metal', x, x + .03, yr - .082, yr + .082, zr - .08, zr + .05, (.05, .052, .056), 'u', .3) for x in np.arange(x0 + .2, xk, .62)]
    zk = ZK + TG * G / 2 + GD; zg = ZK + TG * (7.1 - 2.7) + GD
    for x0, x1, y0, z0 in ((-OG, AE + OG, G / 2, zk), (AE + .02, W + OG, 7.1, zg)):      # gąsiory
        for a, b in zip(np.linspace(x0, x1, 5), np.linspace(x0, x1, 5)[1:]): [q('metal', [(a, y0 + s * .15, z0 - .15 * TG + .055), (b, y0 + s * .15, z0 - .15 * TG + .055), (b, y0, z0 + .062), (a, y0, z0 + .062)], (0, s * S_N, C_), (.21, .222, .247), dens=.7) for s in (-1, 1)]; DACHB |= {len(Q) - 1, len(Q) - 2}
    def wiatr(x, s, t0, t1, zf, ze):
        """szeroka wiatrownica z dwóch desek, z obróbką; podbitka szczytu wzdłuż krokwi"""
        m = max(1, round(abs(t1 - t0) / 2.4)); P9 = lambda i: t0 + (t1 - t0) * i / m
        for i in range(m):
            a, b = P9(i), P9(i + 1)
            for h0, h1, o, k in ((-.10, .12, 0, 1.), (.12, .34, .03, 1.12)): q('metal', [(x + s * o, a, zf(a) + h0), (x + s * o, b, zf(b) + h0), (x + s * o, b, zf(b) + h1), (x + s * o, a, zf(a) + h1)], (s, 0, 0), tuple(v * k for v in GRAF), dens=1.); q('metal', [(x + s * o, a, zf(a) + h0), (x + s * o, b, zf(b) + h0), (x - s * .05, b, zf(b) + h0), (x - s * .05, a, zf(a) + h0)], (0, 0, -1), tuple(v * .6 for v in GRAF), dens=.4)
            q('metal', [(x + s * .035, a, zf(a) + .34), (x + s * .035, b, zf(b) + .34), (x - s * .14, b, zf(b) + .34), (x - s * .14, a, zf(a) + .34)], (0, 0, 1), tuple(v * 1.15 for v in GRAF), dens=.6); q('metal', [(x - s * .14, a, zf(a) + .34), (x - s * .14, b, zf(b) + .34), (x - s * .14, b, zf(b) + .24), (x - s * .14, a, zf(a) + .24)], (-s, 0, 0), GRAF, dens=.3)
            for j in range(4):
                u, v = x - s * OG * j / 4, x - s * (OG * (j + 1) / 4 - .012); q('metal', [(u, a, zf(a)), (u, b, zf(b)), (v, b, zf(b)), (v, a, zf(a))], (0, 0, -1), SOFIT, dens=.7); q('metal', [(v, a, zf(a) + .008), (v, b, zf(b) + .008), (v - s * .012, b, zf(b) + .008), (v - s * .012, a, zf(a) + .008)], (0, 0, -1), (.012, .012, .014), dens=.2)
        for b in ze: box('metal', min(x, x - s * OG), max(x, x - s * OG), b - .11, b + .11, zf(b) - .30, zf(b) + .02, GRAF, 'u', .8)      # końce belek w obróbce
    wiatr(-OG, -1, -OK_, G / 2, POL[0][4], (.12, 2.95)); wiatr(-OG, -1, G + OK_, G / 2, POL[1][4], (G - .12, G - 2.95)); wiatr(AE + OG, 1, -OK_, G / 2, POL[0][4], (1.35,)); wiatr(AE + OG, 1, 7.1, G / 2, POL[1][4], ()); wiatr(W + OG, 1, DOL_G, 7.1, POL[2][4], (2.9,)); wiatr(W + OG, 1, G + OK_, 7.1, POL[3][4], (G - .12,))
    [q('metal', [(AE + .015, a, zf(a) + GD), (AE + .015, b, zf(b) + GD), (AE + .015, b, zf(b) + GD + .16), (AE + .015, a, zf(a) + GD + .16)], (1, 0, 0), GRAF, dens=.5) for zf in (POL[2][4],) for a, b in ((DOL_G, 2.4), (2.4, 4.8), (4.8, 7.1))]      # obróbka przy ścianie szczytowej
    for x, y, s, bz in ((10.75, -.06, -1, POL[0]), (.36, -.06, -1, POL[0]), (W - .2, 2.64, -1, POL[2]), (.28, G + .06, 1, POL[1]), (W - .28, G + .06, 1, POL[3])):      # rury spustowe z kolankami
        zr = bz[4](bz[2]) + GD - .10; yr = bz[2] + s * .085; tube('metal', [(x, yr, zr - .03), (x, yr, zr - .16), (x, yr + (y - yr) * .5, zr - .40), (x, y, zr - .66), (x, y, 1.2), (x, y, .1), (x, y, -.40), (x, y + s * .10, -.47)], .046, CZARNY, 9, .7); [tube('metal', [(x, y, zz), (x, y, zz + .06)], .055, (.055, .057, .062), 9, .4) for zz in (1.35, .2)]
    # trzy białe kominy z ciemną czapą, antena z talerzem, maszt, odpowietrzenie
    for x, y, zt, w, d, dz in ((10.9, 4.9, zk + .72, .62, .52, 0), (4.6, 5.0, zk + .55, .60, .50, 0), (16.4, 7.9, zg + .62, .48, .48, 1)):
        zb = (ZK + TG * min(y, G - y)) - .1; box('tynk', x - w / 2, x + w / 2, y - d / 2, y + d / 2, zb, zt, BIEL, 'd', 1.2); box('metal', x - w / 2 - .03, x + w / 2 + .03, y - d / 2 - .03, y + d / 2 + .03, zb + .1, zb + .1 + GD + .32, GRAF, 'd', .6); box('metal', x - w / 2 - .07, x + w / 2 + .07, y - d / 2 - .07, y + d / 2 + .07, zt, zt + .07, GRAF, dens=.8)
        [box('metal', x - .10, x + .10, y + s * d / 2 - .006, y + s * d / 2 + .006, zt - .30, zt - .10, CZARNY, dens=.4) for s in (-1, 1)]
        if dz: tube('metal', [(x, y, zt), (x, y, zt + .55)], .045, CZARNY, 8, .4); tube('metal', [(x, y, zt + .55), (x, y, zt + .66)], [.09, .03], CZARNY, 9, .4)
        else: box('metal', x - .13, x + .13, y - .13, y + .13, zt + .07, zt + .20, CZARNY, dens=.5)
    x, y, zt = 4.6, 5.0, zk + .55; tube('metal', [(x - .34, y - .1, zt - .5), (x - .34, y - .1, zt + 1.75)], .022, STAL, 6, .4); u = np.array((-.45, -.86, .24)); u = u / np.linalg.norm(u); c = np.array((x - .55, y - .42, zt - .05)); e1 = np.cross(u, (0, 0, 1)); e1 /= np.linalg.norm(e1); e2 = np.cross(e1, u); tube('metal', [(x - .34, y - .1, zt - .1), tuple(c - u * .06)], .02, STAL, 6, .3)
    for r0, r1, d0, d1 in ((.0, .22, 0, .02), (.22, .42, .02, .075)):
        for i in range(16):
            P_ = [tuple(c + e1 * (r * cos(t)) + e2 * (r * 1.08 * sin(t)) + u * d) for r, d, t in ((r0, d0, i), (r1, d1, i), (r1, d1, i + 1), (r0, d0, i + 1)) for t in (t * pi / 8,)]
            for s in (1, -1): q('metal', [tuple(np.array(p) + u * .004 * s) for p in P_], tuple(u * s), (.52, .53, .55), dens=.6)
    f_ = c + u * .42 + e2 * -.10; tube('metal', [tuple(c - e2 * .42 + u * .07), tuple(f_)], .012, STAL, 5, .3); tube('metal', [tuple(f_), tuple(f_ - u * .10)], .035, (1.2, .45, .08), 8, .5); mz = zt + 1.6; box('tynk', x - .47, x - .21, y - .13, y - .09, mz, mz + .26, (1.2, 1.2, 1.15), dens=.6); box('tynk', x - .42, x - .27, y - .13, y - .09, mz - .42, mz - .30, (1.1, 1.1, 1.05), dens=.5); tube('metal', [(6.6, 7.4, ZK + TG * 4.1 + GD), (6.6, 7.4, ZK + TG * 4.1 + GD + .45), (6.6, 7.4, ZK + TG * 4.1 + GD + .46), (6.6, 7.4, ZK + TG * 4.1 + GD + .55)], [.05, .05, .085, .02], CZARNY, 8, .5)
    k_ = [(x - .34, y - .1, zt + 1.2), (26.9, -6.4, 6.4)]; tube('metal', [tuple(np.array(k_[0]) * (1 - t) + np.array(k_[1]) * t - np.array((0, 0, 1.1 * 4 * t * (1 - t)))) for t in np.linspace(0, 1, 12)], .007, (.05, .05, .05), 3, .1)
    # świąteczne sople: przewód wzdłuż okapu, sznurki różnej długości z ciepłymi lampkami
    def sople(P9, n_, nn, gest=.115):
        L = math.dist(P9(0)[:2], P9(1)[:2]) if True else 0; m = round(L / gest)
        for i in range(m + 1):
            x, y, z = P9(i / m); dl = (.12, .34, .22, .46, .16, .28, .40)[i % 7]; e = (-nn[1], nn[0]); q('tynk', [(x - e[0] * .0025, y - e[1] * .0025, z - dl), (x + e[0] * .0025, y + e[1] * .0025, z - dl), (x + e[0] * .0025, y + e[1] * .0025, z), (x - e[0] * .0025, y - e[1] * .0025, z)], (*nn, 0), (.5, .5, .48), dens=0)
            for j in range(int(dl / .075) + 1): h = .0085; w_ = los.uniform(-.012, .012); q('glow', [(x + e[0] * (w_ - h) + nn[0] * .006, y + e[1] * (w_ - h) + nn[1] * .006, z - j * .075 - h), (x + e[0] * (w_ + h) + nn[0] * .006, y + e[1] * (w_ + h) + nn[1] * .006, z - j * .075 - h), (x + e[0] * (w_ + h) + nn[0] * .006, y + e[1] * (w_ + h) + nn[1] * .006, z - j * .075 + h), (x + e[0] * (w_ - h) + nn[0] * .006, y + e[1] * (w_ - h) + nn[1] * .006, z - j * .075 + h)], (*nn, 0), (1, .72, .36, 2.2), dens=0)
    ze_ = POL[0][4](-OK_) + .02; sople(lambda t: (-.6 + (AE + .55) * t, -OK_ + .03, ze_), 0, (0, -1)); sople(lambda t: (AE + .03, .1 + 2.6 * t, 2.62 + TG * (.1 + 2.6 * t) - .5 * sin(pi * t) * .6), 0, (1, 0)); sople(lambda t: (AE + .8 + (W - AE - .8) * t, DOL_G + .03, ze_), 0, (0, -1))
    [light((x, -OK_ - .1, ze_ - .2), None, .3, .3, (1, .72, .40), 11) for x in (1.2, 4.2, 7.2, 10.2, 12.8)]; [light((x, DOL_G - .1, ze_ - .2), None, .3, .3, (1, .72, .40), 11) for x in (15.5, 18.5, 21)]
    # ================= wnętrze: salon z jadalnią, kuchnia w narożniku, przedpokój, sypialnia =================
    i0, i1, j0, j1, h0, h1 = 3.13 + GR, AE - GR, GR, 5.95, 10.4, 3.35      # przedpokój: a od h0, b od h1
    podloga(i0, i1, j0, h1, 0); podloga(i0, h0, h1, j1, 0); [q('tynk', [(a, c, ZS), (b, c, ZS), (b, d, ZS), (a, d, ZS)], (0, 0, -1), OSC, dens=.7) for a, b, c, d in ((i0, h0, j0, h1), (h0, i1, j0, h1), (i0, h0, h1, j1))]
    lico(lambda s, z, o: (s, j0, z), (0, 1, 0), i1, lambda s: ZS, [OSL, (OKN[0], i1, *OKN[2:])], 0, 'tynk', OSC, 0, .8, i0); lico(lambda s, z, o: (i1, s, z), (-1, 0, 0), h1, lambda s: ZS, [(j0, *OKE[1:])], 0, 'tynk', OSC, 0, .8, j0); lico(lambda s, z, o: (i0, s, z), (1, 0, 0), j1, lambda s: ZS, [OTD], 0, 'tynk', OSC, 0, .8, j0); q('tynk', [(i0, j1, 0), (h0, j1, 0), (h0, j1, ZS), (i0, j1, ZS)], (0, -1, 0), OSC, dens=.9); q('tynk', [(h0, h1, 0), (h0, j1, 0), (h0, j1, ZS), (h0, h1, ZS)], (-1, 0, 0), OSC, dens=.8); q('tynk', [(h0, h1, 0), (i1, h1, 0), (i1, h1, ZS), (h0, h1, ZS)], (0, -1, 0), OSC, dens=.8)
    F, n = FW(h0); bx(F, 'metal', 4.1, 5.0, 0, 2.05, 0, .02, BRAZ9, dens=.8); [bx(F, 'metal', a, b, c, d, 0, .035, BRA9, dens=.6) for a, b, c, d in ((4.02, 4.1, 0, 2.13), (5.0, 5.08, 0, 2.13), (4.1, 5.0, 2.05, 2.13))]; tube('metal', [F(4.2, 1.0, .02), F(4.2, 1.0, .07), F(4.32, 1.0, .07)], .010, STAL, 6, .5)
    # firanki i zasłony w salonie, drewniane żaluzje w kuchni
    F, n = FS(0); fal = lambda a, b, z0, z1, kol, o=-.47: [q('tynk', [F(a + (b - a) * k / m, z0, o - .03 * (k % 2)), F(a + (b - a) * (k + 1) / m, z0, o - .03 * ((k + 1) % 2)), F(a + (b - a) * (k + 1) / m, z1, o - .03 * ((k + 1) % 2)), F(a + (b - a) * k / m, z1, o - .03 * (k % 2))], n, kol, dens=.6) for m in (max(2, round((b - a) / .06)),) for k in range(m)]
    fal(3.75, 4.55, .02, 2.42, (1.02, 1.12, 1.06)); fal(4.95, 5.55, .02, 2.42, (1.10, 1.16, 1.12)); fal(6.0, 6.85, .02, 2.42, (1.02, 1.12, 1.06)); bx(F, 'metal', 3.6, 7.0, 2.43, 2.46, -.50, -.46, STAL)
    for k in range(26): z = 1.02 + k * .047; dbx('mebel', OKN[0] + .05, AE - .46, GR + .015, GR + .050, z, z + .006, (1.05, .85, .6), 'lr', .35); dbx('mebel', AE - .50, AE - .465, GR + .02, OKE[1] - .04, z, z + .006, (1.05, .85, .6), 'fb', .35)
    [box('deck', AE - .505, AE - .46, y, y + .035, 1.0, 2.25, (1.3, .8, .45), dens=.4) for y in (.75, 1.35, 1.95)]
    # parapet kuchenny: śnieżynka, Mikołaj, storczyki, mała choinka, gwiazda
    zp = OKN[2] + .01; box('tynk', AE - .44, AE - .20, .20, OKE[1] - .03, zp - .03, zp, (1.35, 1.35, 1.32), dens=.8); box('tynk', OKN[0] + .03, AE - .44, .20, .44, zp - .03, zp, (1.35, 1.35, 1.32), dens=.8); sc_ = np.array((AE - .29, 1.12, zp + .30))
    for i in range(6):
        a = i * pi / 3; w_ = np.array((0, cos(a), sin(a))); v_ = np.array((0, -sin(a), cos(a))); tube('glow', [tuple(sc_), tuple(sc_ + w_ * .27)], .010, (.86, .95, 1, .62), 6, 0); [tube('glow', [tuple(sc_ + w_ * r), tuple(sc_ + w_ * (r + .07) + v_ * s * .07)], .009, (.86, .95, 1, .62), 5, 0) for r in (.10, .18) for s in (-1, 1)]
    x, y = AE - .30, 1.62; tube('tynk', [(x, y, zp), (x, y, zp + .04), (x, y, zp + .20), (x, y, zp + .30), (x, y, zp + .33)], [.085, .10, .085, .055, .04], (.62, .66, .66), 12, 1); tube('tynk', [(x, y, zp + .31), (x, y, zp + .36), (x, y, zp + .41)], [.045, .058, .05], (1.2, .95, .8), 10, .8); tube('tynk', [(x + .03, y, zp + .24), (x + .045, y, zp + .32), (x + .04, y, zp + .37)], [.02, .05, .035], (1.4, 1.4, 1.38), 8, .8); tube('tynk', [(x, y, zp + .40), (x, y, zp + .47), (x - .01, y + .04, zp + .54)], [.06, .04, .008], (.70, .74, .74), 10, .8)
    for y, k in ((2.05, 5), (.42, 4)):
        x = AE - .31; tube('tynk', [(x, y, zp), (x, y, zp + .12)], [.05, .065], (1.3, 1.3, 1.26), 10, .8); [kepa((x + .05 * cos(a), y + .05 * sin(a), zp + .14), .07, (cos(a), sin(a), .8), (.09, .15, .06), 1, None, (cos(a), sin(a), .5)) for a in np.arange(0, 6.28, .9)]; tube('metal', [(x, y, zp + .12), (x, y + .03, zp + .34), (x, y + .12, zp + .44)], .004, (.2, .3, .12), 4, .3); [tube('tynk', [(x + .012, y + .03 + j * .035, zp + .36 + j * .03), (x + .02, y + .03 + j * .035, zp + .36 + j * .03)], [.028, .004], (1.45, 1.4, 1.42), 6, .6) for j in range(k - 1)]
    sg_ = np.array((12.15, .30, zp + .22)); K5 = [(.11 * (1 if k % 2 == 0 else .45) * sin(k * pi / 5), .11 * (1 if k % 2 == 0 else .45) * cos(k * pi / 5)) for k in range(11)]; [tube('glow', [tuple(sg_ + np.array((a[0], 0, a[1]))), tuple(sg_ + np.array((b[0], 0, b[1])))], .008, (.86, .95, 1, .62), 5, 0) for a, b in zip(K5, K5[1:])]; [tube('glow', [tuple(sg_ + np.array((-.10, 0, -.02 - k * .05))), tuple(sg_ + np.array((-.24, 0, -.07 - k * .05))), tuple(sg_ + np.array((-.38, 0, -.16 - k * .04)))], .007, (.86, .95, 1, .62), 5, 0) for k in range(3)]
    # kuchnia: blaty pod oknem narożnym, wysoka zabudowa, zlew, piekarnik
    BS = (1.34, 1.34, 1.32); box('tynk', i1 - .60, i1, 1.02, h1 - .02, .08, .86, BS, 'd', .9); box('tynk', h0 - .4, i1, j0, 1.02, .08, .86, BS, 'd', .9); dbx('blat', i1 - .63, i1, 1.05, h1 - .02, .86, .895, dens=1.2); dbx('blat', h0 - .42, i1, j0, 1.05, .86, .895, dens=1.2); [box('metal', x - .003, x + .003, 1.02, 1.024, .1, .85, (.3, .3, .3), dens=.2) for x in (10.6, 11.2, 11.8)]; box('metal', 10.9, 11.4, .55, .92, .89, .90, (.03, .03, .032), dens=.6); tube('metal', [(11.15, .50, .89), (11.15, .50, 1.18), (11.15, .58, 1.24), (11.15, .70, 1.16)], .012, CZARNY, 7, .5)
    box('tynk', h0, i1 - .64, h1 - .62, h1 - .02, .08, 2.35, BS, 'db', .9); box('metal', h0 + .7, h0 + 1.24, h1 - .635, h1 - .62, .95, 1.52, (.02, .02, .022), 'b', .8); [box('metal', x - .003, x + .003, h1 - .624, h1 - .62, .1, 2.33, (.3, .3, .3), dens=.2) for x in (h0 + .64, h0 + 1.3)]
    # stół z krzesłami, narożna sofa, stolik, dywan, telewizor
    tx, ty = 8.75, 2.3; MS_ = mebel('stol', 1.5); MS_.__enter__(); dbx('blat', tx - .46, tx + .46, ty - .85, ty + .85, .722, .76, dens=1.6); [dbx('mebel', tx + sx * .41 - .035, tx + sx * .41 + .035, ty + sy * .79 - .035, ty + sy * .79 + .035, 0, .722) for sx in (-1, 1) for sy in (-1, 1)]; [dbx('mebel', tx + sx * .41 - .012, tx + sx * .41 + .012, ty - .77, ty + .77, .63, .722, dens=.8) for sx in (-1, 1)]; MS_.__exit__()
    MS_ = mebel('misa', .12); MS_.__enter__(); tube('tynk', [(tx, ty - .2, .765), (tx, ty - .2, .80), (tx, ty - .2, .85)], [.05, .11, .12], (1.2, 1.2, 1.15), 12, 1); MS_.__exit__(); k0 = len(Q)
    for x, y, a in ((tx + .64, ty - .42, pi), (tx + .62, ty + .42, pi + .08), (tx - .64, ty - .40, 0), (tx - .62, ty + .44, -.06)): krzeslo(x, y, a)
    u0, v0, u1, v1 = ZN['mebel']
    for i in range(k0, len(Q)):      # toczone szczebelki dostają próbkę drewna z arkusza
        if Q[i][0] == 'znak' and not all(u0 - 1e-3 <= w[0] <= u1 + 1e-3 and 1 - v1 - 1e-3 <= w[1] <= 1 - v0 + 1e-3 for w in Q[i][3]): k = list(Q[i]); k[3] = [(u0 + s * (u1 - u0), 1 - v0 - t * (v1 - v0)) for s, t in ((.3, .4), (.34, .4), (.34, .7), (.3, .7))]; Q[i] = tuple(k)
    box('metal', tx - .025, tx + .025, ty - .6, ty + .6, 1.72, 1.78, CZARNY, dens=.6); [tube('metal', [(tx, ty + s * .45, 1.78), (tx, ty + s * .45, ZS)], .004, CZARNY, 4, .3) for s in (-1, 1)]; q('glow', [(tx - .02, ty - .58, 1.718), (tx + .02, ty - .58, 1.718), (tx + .02, ty + .58, 1.718), (tx - .02, ty + .58, 1.718)], (0, 0, -1), (1, .84, .62, 1.7), dens=0); light((tx, ty, 1.68), (0, 0, -1), .06, 1.2, (1, .85, .66), 60)
    u0, v0, u1, v1 = ZN['dywan']; q('znak', [(4.5, 2.7, .012), (7.0, 2.7, .012), (7.0, 4.6, .012), (4.5, 4.6, .012)], (0, 0, 1), (.95, .95, .95), uv=[(u0, 1 - v0), (u1, 1 - v0), (u1, 1 - v1), (u0, 1 - v1)], dens=1.)
    SOF, SO2 = (.30, .31, .33), (.35, .36, .38)
    with mebel('sofa', 2.4): mb(4.3, 7.1, 4.95, 5.88, .10, .30, SOF); [mb(4.32 + k * .92, 4.32 + (k + 1) * .92 - .012, 4.92, 5.64, .30, .46, SO2, .05) for k in range(3)]; mb(4.3, 7.1, 5.64, 5.90, .28, .78, SOF, .06); mb(4.18, 4.32, 4.95, 5.88, .10, .60, SOF, .05); mb(7.08, 7.22, 4.95, 5.88, .10, .60, SOF, .05)
    for x, a, c in ((4.62, .1, (.85, .55, .18)), (5.4, -.08, (.62, .62, .60)), (6.75, .12, (.85, .83, .78))):
        with ramka(x, 5.58, .46, a): mb(-.22, .22, -.08, .08, 0, .40, c, .055)
    with mebel('stolik', .7): dbx('mebel', 5.2, 6.2, 3.35, 3.95, .34, .375, (.55, .38, .28), dens=1.1); [dbx('mebel', x - .02, x + .02, y - .02, y + .02, 0, .34, (.55, .38, .28), dens=.6) for x in (5.26, 6.14) for y in (3.41, 3.89)]
    obraz('grafika', [(8.6, j1 - .02, 1.15), (9.2, j1 - .02, 1.15), (9.2, j1 - .02, 1.95), (8.6, j1 - .02, 1.95)], (0, -1, 0)); dbx('mebel', 7.05, 8.45, j0 + .02, j0 + .40, .15, .48); box('metal', 7.15, 8.35, j0 + .02, j0 + .06, .80, 1.48, (.012, .012, .014), 'f', 1.0)
    CHX, CHY = 9.72, 5.2      # choinka: jodła, bombki, ciepłe lampki
    with ramka(CHX, CHY, 0, .3), mebel('choinka', .6):
        H_ = 2.12; tube('tynk', [(0, 0, 0), (0, 0, .22)], [.16, .20], (.55, .30, .14), 12, .8); tube('metal', [(0, 0, .2), (0, 0, 1.1), (0, 0, H_ * .97)], [.03, .02, .006], (.21, .16, .115), 6, .3); sr9 = lambda f: .62 * (1 - f) ** .85 + .07
        for k in range(16):
            f = k / 15; zz = .30 + (H_ - .42) * f; sr = sr9(f); m = max(4, round(2 * pi * sr / .24))
            for i in range(m):
                a = k * 1.1 + i * 2 * pi / m + los.uniform(-.15, .15); rr = sr * los.uniform(.82, 1.08); ca, sa = cos(a), sin(a); c = tuple(v * los.uniform(.75, 1.25) for v in (.030, .052, .028)); s_ = min(max(rr * .5, .10), .25); ns = (ca * .7, sa * .7, .6); kepa((ca * (rr - 1.8 * s_), sa * (rr - 1.8 * s_), zz + .05), s_, (ca * .45, sa * .4, 1), c, 'sw', ns, (ca, sa, -.22 + .5 * f), .25)
                if i % 2 == 0: kepa((ca * rr * .45, sa * rr * .45, zz + .04), s_ * .9, (ca, sa, .5), tuple(v * .7 for v in c), 'sw', ns, (ca * .5, sa * .5, -.3), .3)
        for t in ((1, 0, .1), (0, 1, .1)): kepa((0, 0, H_ * .92), .10, t, (.03, .05, .028), 'sw', (t[0] * .6, t[1] * .6, .8), (0, 0, 1), .1)
        for k in range(40): f = los.random() ** 1.3; a = k * 2.4; rr = sr9(f) * .98; x, y, z = rr * cos(a), rr * sin(a), .28 + (H_ - .5) * f; r = los.uniform(.024, .036); tube('metal', [(x, y, z - r), (x, y, z - r * .55), (x, y, z + r * .55), (x, y, z + r)], [r * .2, r * .86, r * .86, r * .2], los.choice([(.75, .05, .05), (1.5, 1.05, .45), (.75, .05, .05), (1.4, 1.38, 1.3)]), 7, .5)
        for k in range(110): f = (k + .5) / 110; a = k * .74; rr = sr9(f) * los.uniform(.86, 1.02); x, y, z = rr * cos(a), rr * sin(a), .30 + (H_ - .42) * f; e = .008; q('glow', [(x - e * sin(a), y + e * cos(a), z - e), (x + e * sin(a), y - e * cos(a), z - e), (x + e * sin(a), y - e * cos(a), z + e), (x - e * sin(a), y + e * cos(a), z + e)], (cos(a), sin(a), .2), (1, .74, .38, 2.0), dens=0)
        tube('metal', [(0, 0, H_ - .02), (0, 0, H_ + .06), (0, 0, H_ + .16)], [.012, .05, .004], (1.5, 1.05, .4), 5, .5); [light((.52 * cos(a), .52 * sin(a), .95), None, .12, .12, (1, .70, .36), 9) for a in (0, 2.1, 4.2)]
    for x, y, m in ((5.0, 1.8, 52), (5.8, 4.4, 40), (8.2, 4.5, 34), (11.4, 1.9, 60), (9.4, .9, 20)): q('glow', [(x + .055 * cos(t), y + .055 * sin(t), ZS - .004) for t in (.8, 2.37, 3.94, 5.51)], (0, 0, -1), (1, .86, .66, 1.6), dens=0); light((x, y, ZS - .05), (0, 0, -1), .35, .35, (1, .84, .65), m)
    # sypialnia od zachodu: łóżko, szafa, zasłony; pokój z wąskimi oknami od północy
    pokoj(GR, 4.6, 6.10, G - GR, 0, ZS, bez='lb', dn=.7); lico(lambda s, z, o: (GR, s, z), (1, 0, 0), G - GR, lambda s: ZS, [OWB], 0, 'tynk', OSC, 0, .7, 6.10); lico(lambda s, z, o: (s, G - GR, z), (0, -1, 0), 4.6, lambda s: ZS, ONN, 0, 'tynk', OSC, 0, .7, GR); dbx('mebel', 4.0, 4.58, 6.2, 8.6, 0, 2.3, dens=.8)
    with mebel('lozko', 2.0): dbx('mebel', 2.35, 4.45, 9.0, 10.8, .10, .34); mb(2.42, 4.40, 9.05, 10.75, .32, .52, (1.15, 1.13, 1.08), .06); mb(2.40, 3.75, 9.02, 10.78, .50, .56, (.42, .52, .60), .03); mb(3.9, 4.35, 9.15, 9.85, .52, .66, (1.3, 1.3, 1.26), .05); mb(3.9, 4.35, 9.95, 10.65, .52, .66, (1.3, 1.3, 1.26), .05)
    F, n = FW(0); [fal_ for fal_ in [[q('tynk', [F(a + (b - a) * k / 9, .02, -.47 - .03 * (k % 2)), F(a + (b - a) * (k + 1) / 9, .02, -.47 - .03 * ((k + 1) % 2)), F(a + (b - a) * (k + 1) / 9, 2.42, -.47 - .03 * ((k + 1) % 2)), F(a + (b - a) * k / 9, 2.42, -.47 - .03 * (k % 2))], n, (.62, .60, .56), dens=.6) for k in range(9)] for a, b in ((6.45, 6.95), (7.95, 8.45))]]; light((2.4, 8.2, ZS - .1), None, .15, .15, (1, .82, .60), 46); tube('glow', [(2.4, 8.2, ZS - .16), (2.4, 8.2, ZS - .10), (2.4, 8.2, ZS - .02)], [.05, .16, .16], (1, .86, .66, .9), 14, 0)
    pokoj(8.0, 11.9, 8.2, G - .72, 0, ZS, bez='b', dn=.5); lico(lambda s, z, o: (s, G - .72, z), (0, -1, 0), 11.9, lambda s: ZS, [(a, b, max(c, 0), d) for a, b, c, d in ONZ], 0, 'tynk', OSC, 0, .5, 8.0); [q('tynk', [(s, G - .72, 0), (s, G - .42, 0), (s, G - .42, 2.25), (s, G - .72, 2.25)], (d, 0, 0), OSC, dens=.4) for o in ONZ for s, d in ((o[0], 1), (o[1], -1))]; dbx('mebel', 8.3, 11.6, 8.25, 8.75, 0, 2.1, dens=.5); light((9.9, 9.4, ZS - .1), None, .1, .1, (1, .84, .65), 40)
for i, k in enumerate(Q):      # malowana stolarka i obróbki są gładkie; rysunek blachy zostaje tylko na dachu
    if k[0] == 'metal' and i not in DACHB and max(k[4][:3]) < .40: k = list(k); k[0] = 'tynk'; k[4] = tuple(v * .56 for v in k[4][:3]) + tuple(k[4][3:]); Q[i] = tuple(k)
print('dom', len(Q), flush=True)
exec((TU / 'sektor_nr9c_ogrod.py').read_text())
