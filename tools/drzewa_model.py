"""Modele drzew: pień z konarami i gałęziami oraz karty z gałązkami z atlasu drzewa.webp, każdy gatunek w trzech poziomach szczegółu. Jednostka = wysokość drzewa.
Zapisuje web/assets/drzewa-mesh.json. Użycie: python tools/drzewa_model.py web/assets"""
import sys, json, zlib, base64, math, numpy as np
from pathlib import Path
A = Path(sys.argv[1]); G = 2.39996
def nrm(v): v = np.asarray(v, float); return v / (np.linalg.norm(v) + 1e-9)
class D:
    def __init__(s, z): s.r = np.random.default_rng(z); s.rury, s.karty = [], []
    def u(s, a, b): return s.r.uniform(a, b)
    def galaz(s, p, d, L, r0, r1, zg, n=5, los=.10, poz=1):
        """gałąź: od p w kierunku d, zg: ugięcie do góry (+) albo zwis (-); zwraca punkty"""
        P = [np.array(p, float)]; d = nrm(d)
        for i in range(n): d = nrm(d + np.array((0, zg / n, 0)) + s.r.normal(size=3) * los / n ** .5); P.append(P[-1] + d * L / n)
        s.rury.append((np.array(P), np.linspace(r0, r1, n + 1), poz)); return np.array(P)
    def karta(s, p, d, L, w=1., zw=.25, g=None): s.karty.append((np.array(p, float), nrm(d), L, w, zw, nrm(g if g is not None else s.r.normal(size=3) * .55 + np.array((0, 1, 0)))))
    def konar(s, p, d, L, r, zg, kL, n2, l2, zw, co=.30):
        P = s.galaz(p, d, L, r, r * .22, zg, 6); at = lambda t: (lambda q, i: P[i] + (P[i + 1] - P[i]) * (q - i))(min(t * 6, 5.999), int(min(t * 6, 5.999)))
        for k in range(n2):
            t = co + (1 - co) * (k + s.u(.2, .8)) / n2; q = at(t); w = nrm(at(min(1, t + .05)) - at(max(0, t - .05))); b = nrm(np.cross(w, (0, 1, 0)) + 1e-6); a = (1 if k % 2 else -1) * s.u(.7, 1.15); f = s.u(-.7, .7); e = nrm(w * math.cos(a) + b * math.sin(a) + np.array((0, 1, 0)) * f * .55); l = l2 * L * (1.15 - .75 * t) * s.u(.75, 1.2)
            Q = s.galaz(q, e, l, r * .30, r * .06, zg * .8, 3, .12, 2)
            for j, tt in enumerate((.35, .68, 1.)): i = min(2, int(tt * 3 - 1e-6)); q2 = Q[i] + (Q[i + 1] - Q[i]) * (tt * 3 - i); v = nrm(Q[i + 1] - Q[i]); x = nrm(np.cross(v, (0, 1, 0)) + 1e-6) * (s.u(.35, .95) * (1 if (j + k) % 2 else -1) if tt < 1 else s.u(-.2, .2)); s.karta(q2 - v * kL * .10, v + x + np.array((0, s.u(-.35, .35), 0)), kL * s.u(.8, 1.15), 1, zw)
        v = nrm(P[-1] - P[-2])
        for f in (-.5, .45): s.karta(P[-1] - v * kL * .15, v + s.r.normal(size=3) * .35, kL * s.u(.85, 1.1), 1, zw)
def lisciaste(z, r=.024, kor=.30, n1=22, obw=lambda t: .3, el=(.35, 1.2), zg=.35, kL=.15, n2=7, l2=.42, zw=.25, top=.80, wyg=.02, rdz=30, co=.3):
    s = D(z); P = [np.array((0, -.05, 0.))]
    for i in range(1, 9): P.append(np.array((wyg * math.sin(i * 1.1 + z) * min(1, i / 3), top * i / 8, wyg * math.cos(i * .9 + z) * min(1, i / 3))))
    P = np.array(P); t_ = np.linspace(0, 1, 9); R_ = r * (1 - .86 * t_ ** .9); R_[0] *= 1.45; s.rury.append((P, R_, 0)); at = lambda y: np.array([np.interp(y, P[:, 1], P[:, k]) for k in range(3)])
    for k in range(n1):
        t = (k + s.u(.1, .9)) / n1; y = kor + (top - kor) * t ** 1.05; a = k * G + s.u(-.35, .35); e = el[0] + (el[1] - el[0]) * t + s.u(-.12, .12); L = obw(t) * s.u(.84, 1.12); s.konar(at(y), (math.cos(a) * math.cos(e), math.sin(e), math.sin(a) * math.cos(e)), L, r * (.52 - .30 * t), zg, kL, n2, l2, zw, co)
    C = np.array([c[0] for c in s.karty]); m = C.mean(0); q = C.std(0)
    for k in range(rdz): d = nrm(s.r.normal(size=3)); s.karta(m + d * q * s.u(.3, 1.), d + s.r.normal(size=3) * .5, kL * 1.05, 1, zw)
    return s
def wierzba(z):
    s = lisciaste(z, .034, .26, 17, lambda t: .34 - .10 * t, (.45, 1.25), -.15, .15, 6, .42, .9, .74, .03, 16)
    K = [p for P, r, l in s.rury if l == 2 for p in (P[1], P[2], P[3])]
    for p in K:      # długie witki zwisające
        L = min(s.u(.16, .40), p[1] - .13)
        if L < .1: continue
        d = nrm((p[0] * .5 + s.u(-.1, .1), -1.25, p[2] * .5 + s.u(-.1, .1))); n = max(1, int(L / .115))
        for i in range(n): s.karta(p + d * L * i / n, d + s.r.normal(size=3) * .09, .165, .62, .25, (p[0] + .01, .1, p[2]))
    return s
def swierk(z):
    s = D(z); s.rury.append((np.array([(0, -.04, 0), (.002, .3, 0), (0, .65, .002), (0, .985, 0)]), np.array((.019, .013, .008, .0015)), 0)); N = 25
    for i in range(N):
        y = .075 + .90 * (i / (N - 1)) ** .92; R_ = (.215 * (1 - y) ** .82 + .012) * s.u(.92, 1.08); m = max(4, round(9 - 4 * y))
        for j in range(m):
            a = j * 2 * math.pi / m + i * .9 + s.u(-.2, .2); L = R_ * s.u(.80, 1.14); e = -.30 + .85 * y + s.u(-.08, .08); d = np.array((math.cos(a) * math.cos(e), math.sin(e), math.sin(a) * math.cos(e))); P = s.galaz((0, y, 0), d, L, .0042 * (1.2 - y), .001, .32, 3, .04, 1); n = max(1, int(round(L / .062)))
            for q in range(n): t = q / n; i_ = min(2, int(t * 3)); p = P[i_] + (P[i_ + 1] - P[i_]) * (t * 3 - i_); s.karta(p, nrm(P[-1] - P[0]) + np.array((-math.sin(a), 0, math.cos(a))) * s.u(-.28, .28), min(L * .95, .135) * s.u(.9, 1.1) + .012, 1.1, .38, (s.u(-.25, .25), 1, s.u(-.25, .25)))
    for k in range(5): s.karta((0, .93, 0), (math.cos(k * 1.26) * .22, 1, math.sin(k * 1.26) * .22), .075, .7, 0, (math.cos(k * 1.26 + 1.5), 0, math.sin(k * 1.26 + 1.5)))
    return s
def sosna(z): return lisciaste(z, .019, .52, 17, lambda t: .235 * (1 - .55 * abs(t - .35)), (.05, .95), .45, .115, 7, .46, .05, .95, .025, 14, .38)
kula = lambda R_: lambda t: R_ * math.sqrt(max(.12, 1 - (1.35 * (t - .42)) ** 2))
GAT = [      # nazwa, pole atlasu, kora (0 zwykła, 1 brzoza, 2 sosna, 3 gładka), model
    ('kula', 0, 3, lambda: lisciaste(11, .022, .44, 15, lambda t: .235 * math.sqrt(max(.2, 1 - (1.2 * (t - .45)) ** 2)), (.05, 1.45), .15, .135, 12, .55, .2, .72, .008, 90, .30)), ('klon', 0, 0, lambda: lisciaste(12, .025, .28, 24, kula(.33), (.30, 1.30), .30, .150, 8, .40, .22, .80, .02, 50)), ('lipa', 1, 0, lambda: lisciaste(13, .027, .24, 24, lambda t: kula(.33)(t) * (1 - .30 * t), (.20, 1.25), .25, .145, 8, .40, .30, .86, .015, 55)),
    ('dab', 2, 0, lambda: lisciaste(14, .034, .26, 20, kula(.40), (.12, 1.10), .55, .150, 9, .44, .20, .72, .045, 50)), ('brzoza', 3, 1, lambda: lisciaste(15, .017, .26, 25, lambda t: .25 * (1 - .70 * t ** 1.4), (.65, 1.25), -.75, .135, 7, .42, .75, .92, .02, 20)), ('wierzba', 4, 0, lambda: wierzba(16)), ('topola', 5, 0, lambda: lisciaste(17, .023, .22, 27, lambda t: .23 * (1 - .55 * t ** 1.8), (.55, 1.35), .35, .130, 7, .42, .20, .90, .018, 40)),
    ('owoc', 5, 3, lambda: lisciaste(18, .030, .24, 18, kula(.36), (.35, 1.15), .10, .165, 7, .46, .30, .70, .05, 34)), ('swierk', 6, 0, lambda: swierk(19)), ('sosna', 7, 2, lambda: sosna(20))]
POM = [.15, .82]      # używana część pola atlasu w pionie
def siatka(s, pole, lod):
    V, N, U, C, I = [], [], [], [], []; ile = [1, .30, .085][lod]; po = [1, 1.72, 3.0][lod]; KP = np.array([c[0] + c[1] * c[2] * .5 for c in s.karty]); sr = KP.mean(0); sr[1] = np.percentile(KP[:, 1], 40); osie = np.percentile(abs(KP - sr), 92, axis=0) + 1e-3; osie[[0, 2]] = osie[[0, 2]].mean(); rng = np.random.default_rng(5)
    for P, r, l in s.rury:
        if l > [2, 1, 0][lod] or (lod == 1 and l == 1 and r[0] < .004): continue
        m = [[9, 5, 3], [5, 3, 0], [3, 0, 0]][lod][l] if lod < 2 else 4
        if m == 0: continue
        k = [1, 2, 4][lod] if l == 0 else [1, 3, 3][lod]; J = sorted(set(list(range(0, len(P), k)) + [len(P) - 1])); P, r = P[J], r[J]; b = len(V); L = 0
        for i, p in enumerate(P):
            d = nrm(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]); x = nrm(np.cross(d, (.3, .1, 1))); y = np.cross(d, x); L += np.linalg.norm(p - P[i - 1]) if i else 0; q = np.linalg.norm((p - sr) / osie)
            for j in range(m + 1): t = j / m * 2 * math.pi; n = x * math.cos(t) + y * math.sin(t); V.append(p + n * r[i]); N.append(n); U.append((j / m * (1 if l else 2), L * 2.4)); C.append((min(1, .30 + .62 * max(0, q - .25) if p[1] > sr[1] - osie[1] * 1.1 else .85), (l + i / len(P)) / 4 if l else 0, .5, 0))
        for i in range(len(P) - 1):
            for j in range(m): a = b + i * (m + 1) + j; I += [a, a + m + 1, a + 1, a + 1, a + m + 1, a + m + 2]
    wyb = np.arange(len(s.karty)) if lod == 0 else np.sort(rng.permutation(len(s.karty))[:max(24, int(len(s.karty) * ile))]); u0, v0 = (pole % 4) / 4, (pole // 4) / 2
    for k in wyb:
        p, d, L, w, zw, g = s.karty[k]; L2 = L * po; c = p + d * L * .5; p = c - d * L2 * .5; b_ = nrm(np.cross(g, d) + 1e-6); g = np.cross(d, b_); sz = L2 * w * (POM[1] - POM[0]) * .5; n0 = nrm((c - sr) / osie); kr = nrm(n0 * .80 + g * (.30 if g @ n0 > 0 else -.30) + np.array((0, .18, 0))); q = np.linalg.norm((c - sr) / osie); ao = np.clip(.24 + .78 * np.clip((q - .22) / .72, 0, 1) ** 1.2, 0, 1) * (.80 + .20 * np.clip((c[1] - sr[1]) / osie[1] * .5 + .5, 0, 1)); b = len(V); hu = rng.random(); se = 2 if lod == 0 else 1
        for i in range(se + 1):
            t = i / se; o = p + d * L2 * t - np.array((0, 1, 0)) * zw * L2 * t * t * .45
            for j in (-1, 1): V.append(o + b_ * sz * j); N.append(nrm(kr + b_ * j * .22)); U.append((u0 + (.004 + .992 * t) / 4, v0 + (POM[0] + (POM[1] - POM[0]) * (j * .5 + .5)) / 2)); C.append((ao, .75 + .25 * t, hu, 1))
        for i in range(se): a = b + i * 2; I += [a, a + 1, a + 2, a + 2, a + 1, a + 3]
    return np.array(V), np.array(N), np.array(U), np.array(C), np.array(I)
INFO, BIN, off = [], [], 0
for nz, pole, kora, f in GAT:
    s = f(); mx = max(c[0][1] + max(0, c[1][1]) * c[2] for c in s.karty); L_ = []
    for lod in range(3):
        V, N, U, C, I = siatka(s, pole, lod); V = V / np.array((1, mx, 1)); q = [(V * 16000).round().clip(-32767, 32767).astype('<i2'), (N * 127).round().astype('i1'), (U.clip(0, 7.9) * 8000).round().astype('<u2'), (C * 255).round().astype('u1'), I.astype('<u2')]; assert len(V) < 65535; n = len(V)
        raw = b''.join([np.diff(q[0], axis=0, prepend=0).astype('<i2').T.copy().view('u1').reshape(3, -1, 2).transpose(0, 2, 1).tobytes(), q[1].T.tobytes(), q[2].T.copy().view('u1').reshape(2, -1, 2).transpose(0, 2, 1).tobytes(), q[3].T.tobytes(), np.diff(q[4].astype(int), prepend=0).astype('<i2').view('u1').reshape(-1, 2).T.tobytes()]); L_.append(dict(o=off, n=n, i=len(I))); BIN.append(raw); off += len(raw)
    r = np.percentile(np.hypot(*np.array([c[0] for c in s.karty])[:, [0, 2]].T), 95); INFO.append(dict(n=nz, kora=kora, r=round(float(r) + .06, 3), lod=L_)); print(nz, 'kart', len(s.karty), 'trójkąty', [l['i'] // 3 for l in L_], 'promień', INFO[-1]['r'])
json.dump([INFO, base64.b64encode(zlib.compress(b''.join(BIN), 9)).decode()], open(A / 'drzewa-mesh.json', 'w')); print((A / 'drzewa-mesh.json').stat().st_size // 1024, 'kB')
