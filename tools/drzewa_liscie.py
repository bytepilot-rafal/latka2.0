"""Atlas gałązek drzew web/assets/drzewa.webp (4 x 2 pola po 512 px): klon, lipa, dąb, brzoza | wierzba, topola, świerk, sosna. Gałązka rośnie w prawo, nasada przy lewym brzegu.
Użycie: python drzewa_liscie.py <web/assets> --kat <robocze> [--pole k] [--sklej]"""
import sys, re
from pathlib import Path
src = (Path(__file__).parent / 'ogrod_liscie.py').read_text(); exec(compile(src[:src.index("if __name__ == '__main__'")], 'ogrod_liscie.py', 'exec'))
blaszka('lipa', owal(.40, .46), (.085, .175, .030), boczne(.40, 7, szp=.42), zab=7); blaszka('brzoza', owal(.34, .50), (.10, .20, .032), boczne(.34, 7), zab=11); blaszka('wierzba', owal(.085, .7, tyl=.7), (.105, .180, .055), [((0, 0), (.98, 0), 4)]); blaszka('topola', owal(.42, .52), (.080, .165, .034), boczne(.42, 6), zab=8)
D_ = [(0, .03), (.10, .10), (.17, .22), (.24, .10), (.31, .14), (.40, .32), (.48, .15), (.55, .17), (.64, .33), (.71, .17), (.77, .15), (.85, .20), (.93, .10), (.985, .0)]; blaszka('dab', D_ + [(u, -v) for u, v in D_[-2::-1]], (.070, .150, .026), [((0, 0), (.96, 0), 3.4)] + [((u - .12, 0), (u, s * v * .9), 2) for u, v in ((.17, .22), (.40, .32), (.64, .33), (.85, .20)) for s in (-1, 1)])
blaszka('igla', owal(.030, .4, tyl=.3), (.060, .120, .040), [((0, 0), (.98, 0), 2)], jasny=1.5); WASKIE.update(igla=.09, wierzba=.20, brzoza=.74, lipa=.86, topola=.9, dab=.74)
def galaz(n, L, boki, roz, gest_, zw=.35, sz=1., kat=.75, gora=0., cz=.88):
    """gałąź z bocznymi gałązkami; liście naprzemiennie z obu stron i na końcach, dolne ciemniejsze"""
    def f(r):
        os = lambda t: V((-.99 + (cz + .99 - L * .55) * t, .05 * math.sin(t * 3.4 + .4), .10 * t)); r.pret([os(t) for t in np.linspace(0, 1, 9)], .024, .006); P = []
        G = [(os, 1., 0, .10)]
        for k in range(boki):
            t0 = .10 + .80 * (k + .5) / boki; s = 1 if k % 2 else -1; a = s * kat * los(.75, 1.15); l = roz * math.sin(math.pi * min(1, .22 + .70 * t0)) ** .8 * los(.8, 1.12); p0 = os(t0); d = V((math.cos(a), math.sin(a), los(-.12, .22)))
            if abs(p0.y + d.y * l) > .97 - L * .5: l = (.97 - L * .5 - abs(p0.y)) / abs(d.y)
            g = (lambda p0, d, l, s: lambda t: p0 + d * l * t + V((.10 * l * t * t, -s * .10 * l * t * t, -.10 * t * t)))(p0, d, l, s); r.pret([g(t) for t in np.linspace(0, 1, 5)], .011, .004); G.append((g, l, a, .06))
        for g, l, a, t1 in G:
            m = max(3, int(l * gest_)); 
            for i in range(m):
                t = t1 + (1 - t1) * (i + los(.2, .8)) / m; p = g(min(1, t)); w = g(min(1, t + .03)) - g(max(0, t - .03)); w.normalize(); s = 1 if i % 2 else -1; b = V((-w.y, w.x, 0)); q = i == m - 1; d = w * (1. if q else los(.35, .8)) + b * s * (0 if q else los(.6, 1.1)) + V((0, 0, los(-.35, .25))); P.append((p + V((0, 0, los(-.10, .12))), d, los(.72, 1.12) * L * (1 if l < .9 else .95)))
        P.sort(key=lambda q: q[0].z)
        for i, (p, d, l) in enumerate(P):
            if p.x + d.normalized().x * l > .99 or abs(p.y + d.normalized().y * l) > .99: l *= .6
            t = i / len(P); r.lisc(n, p, d, (los(-.5, .5), los(-.5, .5), 1), l, sz, zw * los(.4, 1.4), los(.08, .28), los(-.5, .5), (.55 + .55 * t) * los(.82, 1.16))
    return f
def igly(L, boki, roz, gest_, pek):
    def f(r):
        os = lambda t: V((-.99 + 1.80 * t, .03 * math.sin(t * 4), .05)); r.pret([os(t) for t in np.linspace(0, 1, 7)], .020, .006); G = [(os, 1.8)]
        for k in range(boki):
            t0 = .06 + .86 * (k + .5) / boki; s = 1 if k % 2 else -1; a = s * los(.62, .95); l = roz * (1.05 - .85 * t0) * los(.85, 1.1); p0 = os(t0); d = V((math.cos(a), math.sin(a), los(-.08, .08))); l = min(l, .90 / abs(d.y), (.93 - p0.x) / d.x); g = (lambda p0, d, l: lambda t: p0 + d * l * t)(p0, d, l); r.pret([g(0), g(.5), g(1)], .010, .004); G.append((g, l))
            if roz > .5 and not pek:
                for j in range(int(l * 9)): t = .2 + .75 * j / max(1, l * 9); q0 = g(t); s2 = 1 if j % 2 else -1; b = a + s2 * .7; e = V((math.cos(b), math.sin(b), los(-.1, .1))); l2 = l * .34 * (1.1 - t) + .04; h = (lambda q0, e, l2: lambda t: q0 + e * l2 * t)(q0, e, l2); r.pret([h(0), h(1)], .005, .003); G.append((h, l2))
        for g, l in G:
            w = (g(1) - g(0)).normalized(); b = V((-w.y, w.x, 0)); m = int(l * gest_)
            for i in range(m):
                t = 1 - (1 - i / m) * (.42 if pek else 1); p = g(t); f_ = los(0, 6.283); d = w * los(.5, .95) + (b * math.cos(f_) + V((0, 0, 1)) * math.sin(f_)) * los(.6, 1.); r.lisc('igla', p, d, (0, los(-.3, .3), 1), L * los(.75, 1.1), 1.35, .15, .1, 0, los(.6, 1.25), 2, 1)
    return f
NAZ = ['klon', 'lipa', 'dab', 'brzoza', 'wierzba', 'topola', 'swierk', 'sosna']
POLA_D = [galaz('klon', .30, 13, .74, 14, .5, 1.05), galaz('lipa', .25, 11, .72, 11, .55, 1.05), galaz('dab', .27, 11, .70, 12, .3, 1.05), galaz('brzoza', .155, 15, .74, 17, .5, 1., .6), galaz('wierzba', .27, 15, .66, 20, .6, 1.25, .5), galaz('topola', .20, 12, .74, 13, .5, 1.0, .65), igly(.085, 19, .84, 120, False), igly(.24, 9, .62, 150, True)]
if __name__ == '__main__':
    KAT = Path(arg('--kat', '.')); KAT.mkdir(exist_ok=True, parents=True)
    if '--pole' in sys.argv:
        for k in map(int, arg('--pole', '0').split(',')): R.seed(300 + k); r = Rosl(); POLA_D[k](r); scena(r, KAT / f'd{k}.png', 640, 40); print(NAZ[k], len(r.f), flush=True)
    if '--sklej' in sys.argv:
        at = np.zeros((2 * K, 4 * K, 4), 'u1')
        for k in range(8): c = obwodka(np.asarray(Image.open(KAT / f'd{k}.png').convert('RGBA').resize((K, K), Image.LANCZOS)).astype(np.float32)); c[:2, :, 3] = c[-2:, :, 3] = 0; c[:, -2:, 3] = 0; at[k // 4 * K:(k // 4 + 1) * K, k % 4 * K:(k % 4 + 1) * K] = c; print(NAZ[k], 'pokrycie', round(float((c[..., 3] > 110).mean()), 2))
        Image.fromarray(at, 'RGBA').save(A / 'drzewa.webp', quality=86, method=6, exact=True); print((A / 'drzewa.webp').stat().st_size // 1024, 'kB')
