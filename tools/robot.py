"""Robot: rywal w wyścigu, hycel z siatką w Serock Run i przeciwnik w Nocy Robotów. Zgrabny, dwunożny, jedno świecące oko-wizjer, odsłonięte siłowniki.
Użycie: python robot.py <fonty> <web/assets> <roboczy> [--lekki] [--preview]. Narzędzia pochodzą z rider.py, hydro.py i skuter.py. Przód: +Y, Z w górę, wzrost 1,72 m; każda część ma oś obrotu w stawie."""
import sys
from pathlib import Path
_z = (Path(__file__).parent / 'rider.py').read_text(); _a, _b = _z.index('RED, BLK'), _z.index('# ---- AO do wierzchołków ----'); exec(_z[:_a])
LAK, BLK, CHR, GUN, ALU, CZ_ = (.60, .60, .62), (.02, .02, .022), (.8, .8, .82), (.16, .165, .18), (.42, .42, .44), (.05, .05, .055); CY, MA, HOT = (.05, .8, 1), (1, .08, .55), (1, .02, .03); PIV = {}
_h = (Path(__file__).parent / 'hydro.py').read_text(); exec(_h[_h.index('def plyta('):_h.index('# ================= silnik główny')]); exec(_h[_h.index('JY, JZ ='):_h.index('# rdzeń: komora')])
OKO = (1, .25, .02)
def skor(node, mat, fn, lo, hi, h, col, k=.4): P = grid(lo, hi, h); S_ = P.copy(); S_[..., 0] = np.abs(S_[..., 0]); mesh_sdf(node, mat, fn(P, S_), lo, h, col, k)
# ---- miednica i tułów ----
skor('mied', 'paint', lambda P, S: smin(cone(S, (0, .0, .93), (0, .0, .99), .085, .10, (1.25, .85, 1)), cone(S, (.06, 0, .90), (.12, .01, .95), .05, .055), .04), (-.24, -.16, .78), (.24, .16, 1.12), .010, LAK)
cyl('mied', 'chrome', ANT, (-.155, 0, .90), (.155, 0, .90), .040, .006); cube('mied', 'chrome', GUN, (0, .075, .95), (.07, .03, .05), .008); PIV['mied'] = (0, 0, .96)
for k in range(5): cyl('tul', 'chrome', (GUN, ALU)[k % 2], (0, -.01, 1.02 + k * .026), (0, -.01, 1.04 + k * .026), .062 - .004 * abs(k - 2), .005, 24)
def tul(P, S):
    f = cone(S, (0, .0, 1.20), (0, .0, 1.36), .105, .125, (1.35, .80, 1)); f = smin(f, cone(S, (.06, .02, 1.33), (.155, .0, 1.38), .085, .060), .05); f = smin(f, cone(S, (.05, .05, 1.28), (.06, .055, 1.35), .055, .065), .04)
    return -smin(-f, np.linalg.norm(P - np.array([0, .155, 1.30]), axis=-1) - .062, .012)
skor('tul', 'paint', tul, (-.30, -.17, 1.06), (.30, .20, 1.50), .0095, LAK)
torus('tul', 'chrome', CHR, (0, 0, 0), .050, .008, 'Z', 40, 8).data.transform(T_((0, .108, 1.30)) @ Rx(math.pi / 2)); torus('tul', 'glow', OKO, (0, 0, 0), .034, .008, 'Z', 36, 6).data.transform(T_((0, .108, 1.30)) @ Rx(math.pi / 2)); bm('tul', 'glow', (1, .55, .2), lambda: O.primitive_uv_sphere_add(segments=16, ring_count=8, radius=.014, location=(0, .108, 1.30)))
for s in (-1, 1):
    path('tul', 'glow', OKO, [(s * .070, .112, 1.40), (s * .130, .092, 1.375), (s * .165, .062, 1.33)], .004, 5); tlok('tul', (s * .075, .03, 1.03), (s * .115, .02, 1.17), .012); path('tul', 'rubber', BLK, [(s * .05, -.07, .99), (s * .085, -.11, 1.10), (s * .06, -.10, 1.22)], .009)
# plecak: akumulator z żebrami, dwie rurki neonu, antena
cube('tul', 'chrome', ANT, (0, -.135, 1.30), (.21, .09, .23), .020); [cube('tul', 'chrome', (GUN, ALU)[k % 2], (0, -.183, 1.215 + k * .028), (.17, .012, .012), .002) for k in range(7)]; [cyl('tul', 'glow', OKO, (s * .088, -.186, 1.21), (s * .088, -.186, 1.39), .006, 0, 10) for s in (-1, 1)]; cyl('tul', 'chrome', CHR, (.08, -.13, 1.41), (.08, -.15, 1.66), .0035, 0, 8); bm('tul', 'glow', HOT, lambda: O.primitive_uv_sphere_add(segments=12, ring_count=8, radius=.010, location=(.08, -.151, 1.665)))
PIV['tul'] = (0, -.01, 1.02)
# ---- głowa: hełm z wizjerem na całą szerokość ----
for k in range(3): cyl('glo', 'chrome', (GUN, ALU)[k % 2], (0, 0, 1.435 + k * .022), (0, 0, 1.452 + k * .022), .044, .004, 20)
def glo(P, S):
    f = cone(S, (0, -.005, 1.60), (0, .012, 1.565), .098, .088, (.92, 1.05, .95)); f = smin(f, cone(S, (.045, .055, 1.53), (.02, .070, 1.52), .035, .03), .035); return -smin(-f, np.maximum(np.abs(P[..., 2] - 1.587) - .027, .030 - P[..., 1]) * 1.0 + np.where(P[..., 1] < .02, 9, 0) - np.clip(.092 - np.linalg.norm((P - np.array([0, 0, 1.587])) * [.92, .95, .6], axis=-1), -9, 0) * 0 + np.where(np.linalg.norm((P - np.array([0, 0, 1.587])) * [1.0, .92, .3], axis=-1) < .088, 9, 0), .005)
skor('glo', 'paint', glo, (-.15, -.15, 1.46), (.15, .16, 1.74), .0065, LAK, .45)
A_ = np.linspace(-1.12, 1.12, 27)
for mat, col, r_, w_ in (('chrome', (.015, .015, .02), .0965, .024), ('glow', OKO, .0985, .0045)):
    V = [(r_ * math.sin(a) * .985, r_ * math.cos(a) * 1.03, 1.587 + w_ * q) for a in A_ for q in (-1, 1)]; me = bpy.data.meshes.new('w'); me.from_pydata(V, [], [(2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1)[::-1] for k in range(26)]); me.update()
    if me.polygons[13].normal.y < 0: me.flip_normals()
    obj('glo', mat, me, col)
bm('glo', 'glow', (1, .75, .4), lambda: O.primitive_uv_sphere_add(segments=16, ring_count=8, radius=.015, location=(0, .096, 1.587), scale=(1.5, .5, 1)))
for s in (-1, 1): cyl('glo', 'chrome', ANT, (s * .080, -.005, 1.585), (s * .112, -.005, 1.585), .034, .006, 24); torus('glo', 'glow', OKO, (s * .113, -.005, 1.585), .020, .0035); [cyl('glo', 'chrome', ALU, (s * (.03 + .014 * k), .083, 1.512), (s * (.03 + .014 * k), .098, 1.516), .004, 0, 8) for k in range(3)]
pas_('glo', 'chrome', ANT, [[(-.012, y, z0), (.012, y, z0), (.005, y, z1), (-.005, y, z1)] for y, z0, z1 in ((.085, 1.655, 1.668), (.03, 1.685, 1.712), (-.05, 1.68, 1.722), (-.115, 1.62, 1.665), (-.125, 1.55, 1.575))], b=.003, s=-1); path('glo', 'glow', OKO, [(0, .07, 1.678), (0, .02, 1.718), (0, -.05, 1.727), (0, -.112, 1.675)], .0032, 6); PIV['glo'] = (0, 0, 1.44)
# ---- kończyny ----
def staw(node, c, r, w): x, y, z = c; cyl(node, 'chrome', ANT, (x - w, y, z), (x + w, y, z), r, .006, 28); cyl(node, 'chrome', CHR, (x - w - .004, y, z), (x + w + .004, y, z), r * .55, .003, 20); torus(node, 'glow', OKO, (x + math.copysign(w + .002, x), y, z), r * .74, .0028, 'X', 28, 6)
def czlon(node, a, b, r0, r1, sq=(1, 1, 1), od=.05):
    a, b = np.array(a, float), np.array(b, float); d = (b - a) / np.linalg.norm(b - a); a1, b1 = a + d * od, b - d * od; lo = np.minimum(a1, b1) - max(r0, r1) - .02; hi = np.maximum(a1, b1) + max(r0, r1) + .02
    P = grid(lo, hi, .0085); f = cone(P, a1, b1, r0, r1, sq); mesh_sdf(node, 'paint', f, lo, .0085, LAK, .4); cyl(node, 'chrome', GUN, tuple(a), tuple(b), min(r0, r1) * .52, .003, 16)
for s, L in ((-1, 'L'), (1, 'R')):
    X = lambda x: s * x
    # ramię, przedramię, dłoń
    A0, A1, A2 = (X(.215), 0, 1.375), (X(.235), -.005, 1.10), (X(.240), .010, .845)
    staw('ra' + L, A0, .050, .036); czlon('ra' + L, A0, A1, .040, .034); plyta('ra' + L, 'paint', LAK, [(-.055, -.05), (.055, -.05), (.040, .055), (-.040, .055)], .024, T_((X(.262), 0, 1.385)) @ Rz(math.pi / 2) @ Rx(math.pi / 2), .010); tlok('ra' + L, (X(.225), .045, 1.31), (X(.235), .036, 1.14), .008); PIV['ra' + L] = A0
    staw('pr' + L, A1, .036, .030); czlon('pr' + L, A1, A2, .038, .028, od=.045); path('pr' + L, 'glow', OKO, [(X(.270), .004, 1.04), (X(.269), .006, .92)], .0035, 2); path('pr' + L, 'rubber', BLK, [(X(.235), -.03, 1.13), (X(.236), -.052, 1.06), (X(.236), -.036, .98)], .006); PIV['pr' + L] = A1
    cube('dl' + L, 'chrome', ANT, (X(.240), .012, .800), (.030, .066, .070), .010); cyl('dl' + L, 'chrome', CHR, (X(.24), .01, .85), (X(.24), .01, .832), .020, .003, 16)
    for k in range(4): y = -.016 + .019 * k; [cyl('dl' + L, 'chrome', (GUN, ALU)[j % 2], (X(.240 - .006 * j * j), y, .770 - .026 * j), (X(.240 - .006 * (j + 1) ** 2), y, .747 - .026 * j), .0075, .002, 10) for j in range(3)]
    [cyl('dl' + L, 'chrome', (GUN, ALU)[j % 2], (X(.232 - .012 * j), .044 + .008 * j, .800 - .022 * j), (X(.222 - .012 * j), .050 + .008 * j, .780 - .022 * j), .008, .002, 10) for j in range(2)]; PIV['dl' + L] = A2
    # udo, goleń, stopa
    B0, B1, B2 = (X(.100), 0, .90), (X(.105), .012, .49), (X(.105), -.012, .095)
    staw('ud' + L, B0, .056, .044); czlon('ud' + L, B0, B1, .064, .046, od=.06); tlok('ud' + L, (X(.10), -.062, .80), (X(.105), -.050, .56), .011); path('ud' + L, 'glow', OKO, [(X(.166), .0, .78), (X(.156), .01, .62)], .0035, 2); PIV['ud' + L] = B0
    staw('go' + L, B1, .046, .040); czlon('go' + L, B1, B2, .054, .034, (1, 1.15, 1), od=.06); plyta('go' + L, 'paint', LAK, [(-.042, -.05), (.042, -.05), (.030, .055), (-.030, .055)], .020, T_((X(.105), .066, .495)) @ Rx(math.pi / 2), .010); tlok('go' + L, (X(.105), -.055, .42), (X(.105), -.050, .16), .010); PIV['go' + L] = B1
    staw('st' + L, B2, .034, .034); pas_('st' + L, 'paint', LAK, [[(X(.105) - w, y, z0), (X(.105) + w, y, z0), (X(.105) + w * .85, y, z1), (X(.105) - w * .85, y, z1)] for y, w, z0, z1 in ((-.075, .034, .014, .060), (.02, .046, .014, .085), (.115, .050, .014, .050), (.165, .036, .018, .032))], b=.010, s=-1); cube('st' + L, 'rubber', BLK, (X(.105), .04, .008), (.088, .225, .016), .005); path('st' + L, 'glow', OKO, [(X(.105) + s * .046, -.05, .022), (X(.105) + s * .055, .06, .022), (X(.105) + s * .046, .14, .022)], .0035, 4); PIV['st' + L] = B2
# ---- chwytak hycla: teleskopowa tyczka z neonową pętlą; pokazuje go tylko gra, która go potrzebuje ----
cyl('tyk', 'chrome', ANT, (0, -.55, 0), (0, .35, 0), .017, .003, 16); cyl('tyk', 'chrome', CHR, (0, .33, 0), (0, 1.05, 0), .011, .002, 14); [cyl('tyk', 'rubber', BLK, (0, y, 0), (0, y + .15, 0), .021, .003, 14) for y in (-.48, .02)]; cyl('tyk', 'chrome', (.62, .5, .3), (0, 1.03, 0), (0, 1.08, 0), .020, .003, 16); torus('tyk', 'glow', OKO, (0, 1.30, 0), .225, .010, 'Z', 56, 8); torus('tyk', 'chrome', ANT, (0, 1.30, 0), .240, .008, 'Z', 56, 8); [cube('tyk', 'chrome', GUN, (math.sin(a) * .238, 1.30 + math.cos(a) * .238, 0), (.03, .022, .030), .004, (0, 0, -a)) for a in np.arange(6) * math.pi / 3]
for q in np.linspace(-.17, .17, 6): w_ = math.sqrt(.222 ** 2 - q * q); path('tyk', 'glow', OKO, [(-w_, 1.30 + q, 0), (0, 1.30 + q, -.05), (w_, 1.30 + q, 0)], .0022, 5); path('tyk', 'glow', OKO, [(q, 1.30 - w_, 0), (q, 1.30, -.05), (q, 1.30 + w_, 0)], .0022, 5)
PIV['tyk'] = (0, 0, 0)
_s = (Path(__file__).parent / 'skuter.py').read_text(); exec(_s[_s.index('def odchudz('):_s.index('i0 = _z.index(')])
i0 = _z.index("PIV = dict(body", _b); i1 = _z.index('\n', i0); nz = 'robot-lekki' if LEKKI else 'robot'; _e = (_z[_b:i0] + _z[i1:]).replace('rider-mesh.json', nz + '-mesh.json').replace('rider.json', nz + '.json').replace("f'rider{i}.png'", f"f'{nz}{{i}}.png'")
exec(_s[_s.index('def kadry('):_s.index('\n', _s.index('def kadry('))]); _e = kadry(_e, [((-1.3, 3.0, 1.5), .9, 50), ((1.5, -3.0, 1.6), .9, 50), ((.35, 1.7, 1.65), 1.42, 70), ((2.9, .4, 1.1), .85, 50)]).replace('(.12, .14, .2, 1)', '(.05, .06, .09, 1)').replace('samples = 12', 'samples = 8')
exec(_e)
