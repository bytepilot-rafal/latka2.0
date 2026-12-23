"""Dane dla ruchomej części miasta (wykonywane przez wypal.py): lampy do oświetlenia modeli, auta i łódki, trasy przechodniów, stojące postacie, włazy z parą."""
wys = lambda x, y: float(th[min(th.shape[0] - 1, max(0, round((y - ty0) / 2))), min(th.shape[1] - 1, max(0, round((x - tx0) / 2)))])
lam = []
for l in LIGHTS:
    p, d, sx, sy, c, pw = l[:6]; mc = max(c); e = pw * .6 * (mc ** .35 if d is not None and len(l) == 6 else 1) * (1 if d is None else 3)
    if e < 55 or OS.distance(Point(p[0], p[1])) > 45: continue
    lam.append([round(p[0], 1), round(p[2], 1), round(-p[1], 1), *[round(e * v / mc / 39.5, 2) for v in c[:3]]])
PRZ = np.array([(*k[1][0][:2], *k[1][2][:2], min(v[2] for v in k[1]), max(v[2] for v in k[1])) for k in Q + ZASLONY]); PSR = (PRZ[:, :2] + PRZ[:, 2:4]) / 2; PRR = np.hypot(*(PRZ[:, :2] - PRZ[:, 2:4]).T) / 2
from scipy.spatial import cKDTree as _K
male = PRR < 2.5; PT_ = _K(PSR[male]); PM_ = PRZ[male]; PMR = PRR[male]
def wolne_dla(x, y, z, r=.42):      # czy w tym miejscu człowiek nie stanie w meblu, słupie ani murze
    if any(b.distance(Point(x, y)) < .45 for b in BUD): return False
    for k in PT_.query_ball_point((x, y), 2.5 + r):
        if PM_[k, 5] < z + .32 or PM_[k, 4] > z + 1.9: continue
        a, b = PM_[k, :2], PM_[k, 2:4]; e = b - a; t = np.clip(np.dot((x, y) - a, e) / max(np.dot(e, e), 1e-9), 0, 1)
        if np.hypot(*(a + e * t - (x, y))) < r: return False
    return True
spac = []
for sd in (-1, 1):
    seg = []
    for i in range(idx(14), idx(SBU - 14), 4):
        x, y, z = rog(i, sd * (HW[i] + CH[i] * .62 + .1), .13); ok = CH[i] > .95 and not UL.buffer(.4).contains(Point(x, y)) and wolne_dla(x, y, z, .30)
        if ok: seg.append([round(x, 2), round(z, 2), round(-y, 2)])
        if not ok or len(seg) * 4 * tr.DS > 46 if hasattr(tr, 'DS') else not ok or len(seg) > 45:
            if len(seg) > 9: spac.append(seg)
            seg = []
stoi = []; R3_ = random.Random(5)
for pole, ile_ in ((RYN.difference(OS.buffer(4.2)), 9), (KOR.buffer(3).difference(OS.buffer(3)), 0)):
    x0_, y0_, x1_, y1_ = pole.bounds; pr_ = 0
    while ile_ and pr_ < 4000:
        pr_ += 1; x, y = R3_.uniform(x0_, x1_), R3_.uniform(y0_, y1_)
        if not pole.contains(Point(x, y)) or any(math.hypot(x - s_[0], y + s_[2]) < 2.2 for s_ in stoi): continue
        z = wys(x, y)
        if wolne_dla(x, y, z, .6): stoi.append([round(x, 2), round(z, 2), round(-y, 2), round(R3_.uniform(0, 6.28), 2)]); ile_ -= 1
S_J['zycie'] = dict(lampy=lam, obiekty=OBIEKTY, spacery=spac, stoi=stoi, studzienki=[[round(a, 2), round(-b, 2), round(wys(a, b), 2)] for a, b in STUDZ]); print('lampy', len(lam), 'obiekty', len(OBIEKTY), 'spacery', [len(s_) for s_ in spac], 'stoi', len(stoi))
