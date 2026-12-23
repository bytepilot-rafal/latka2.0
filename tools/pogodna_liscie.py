"""Atlas zieleni sektora Pogodna, 4 x 2 pola po 512 px: 0-1 świerk, 2-3 tuja, 4 drobne liście klonu, 5 bluszcz, 6 rzadka śliwa, 7 krzew.
Użycie: python pogodna_liscie.py <web/assets>. W polach iglastych gałązka rośnie w prawo (+u)."""
import sys, math, random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
R = random.Random(11); K, Z = 512, 4
def pole(rys):
    im = Image.new('RGBA', (K * Z, K * Z), (0, 0, 0, 0)); d = ImageDraw.Draw(im); rys(d); return im.resize((K, K), Image.LANCZOS)
kl = lambda c, g: tuple(int(max(0, min(255, v * g))) for v in c) + (255,)
P = lambda *p: [(x * Z, y * Z) for x, y in p]
wsr = lambda x, y, m=6: m < x < K - m and m < y < K - m
KORA = (88, 70, 54)
def iglasta(d, x, y, a, L, j, igla=8.5):
    """pęd z igłami: lekko wygięty, igły krótkie i gęste"""
    n = max(2, int(L / 2.1)); da = R.uniform(-.25, .25) / n; pt = []
    for i in range(n):
        x += math.cos(a) * 2.1; y += math.sin(a) * 2.1; a += da
        if not wsr(x, y, 10): break
        pt.append((x, y, a))
    if len(pt) < 2: return
    d.line(P(*[(p[0], p[1]) for p in pt]), fill=kl(KORA, .5 + .5 * j), width=int(1.6 * Z))
    for i, (x, y, b) in enumerate(pt):
        l = igla * (1.05 - .45 * i / len(pt))
        for s in (-1, 1): c = b + s * R.uniform(.35, 1.05); g = j * R.uniform(.72, 1.18) * (.86 + .2 * i / len(pt)); d.line(P((x, y), (x + math.cos(c) * l, y + math.sin(c) * l)), fill=kl((150, 178, 146), g), width=int(1.35 * Z))
def swierk_a(d):
    for w, j in ((0, .55), (1, .80), (2, 1.05)):
        for k in range(15):
            t = (k + R.uniform(0, .9)) / 15; x = 14 + 400 * t; y = 256 + 26 * math.sin(t * 2.2) + R.uniform(-5, 5)
            for s in (-1, 1):
                L = 215 * (1 - t) ** .7 * R.uniform(.55, 1.08) + 34; a = s * R.uniform(.45, 1.05); iglasta(d, x, y, a, L, j)
                for q in range(int(L / 30)): u = R.uniform(.25, .95); iglasta(d, x + math.cos(a) * L * u, y + math.sin(a) * L * u, a + R.choice((-1, 1)) * R.uniform(.35, .8), R.uniform(20, 48), j * R.uniform(.85, 1.1))
    iglasta(d, 12, 256, .06, 480, 1.0)
def swierk_b(d):
    for j, n in ((.45, 60), (.7, 60), (.95, 52), (1.15, 26)):
        for _ in range(n):
            x, y = R.uniform(10, 370), 256 + R.gauss(0, 92); a = (y - 256) / 330 + R.gauss(0, .38); L = R.uniform(45, 120); iglasta(d, x, y, a, L, j)
            for q in range(2): u = R.uniform(.2, .8); iglasta(d, x + math.cos(a) * L * u, y + math.sin(a) * L * u, a + R.choice((-1, 1)) * R.uniform(.4, .8), L * .4, j)
def luska(d, x, y, a, L, st, j):
    """płaska gałązka tui: wachlarz zaokrąglonych łusek"""
    n = max(2, int(L / 5)); da = R.uniform(-.3, .3) / n; s = 1
    for i in range(n):
        x2, y2 = x + math.cos(a) * 5, y + math.sin(a) * 5; a += da
        if not wsr(x2, y2, 8): return
        r = (2.7 if st == 0 else 3.1) * (1.1 - .5 * i / n); g = j * R.uniform(.82, 1.16); d.line(P((x, y), (x2, y2)), fill=kl((150, 176, 118), g), width=int(r * 1.7 * Z)); d.ellipse([(x2 - r) * Z, (y2 - r) * Z, (x2 + r) * Z, (y2 + r) * Z], fill=kl((158, 184, 122), g * 1.06))
        if st and i % 2 == 0: s = -s; luska(d, x2, y2, a + s * R.uniform(.45, .7), L * .46 * (1.1 - .6 * i / n), st - 1, j * R.uniform(.9, 1.1))
        x, y = x2, y2
def tuja_p(ile, roz):
    def f(d):
        for j, n in ((.45, ile), (.68, ile), (.92, ile), (1.12, ile // 2)):
            for _ in range(n): y = 256 + R.gauss(0, roz); luska(d, R.uniform(8, 330), y, (y - 256) / 420 + R.gauss(0, .24), R.uniform(70, 170), 2, j)
    return f
def listek(d, x, y, a, L, w, c, g):
    ca, sa = math.cos(a), math.sin(a); f = lambda u, v: (x + ca * u * L - sa * v * w, y + sa * u * L + ca * v * w); t = [k / 6 for k in range(7)]; pr = lambda t: math.sin(math.pi * t ** .8) ** .9
    d.polygon(P(*[f(u, pr(u)) for u in t], f(0, 0)), fill=kl(c, g * 1.07)); d.polygon(P(*[f(u, -pr(u)) for u in t], f(0, 0)), fill=kl(c, g * .85)); d.line(P(f(0, 0), f(1, 0)), fill=kl(c, g * 1.25), width=max(1, int(w * .10 * Z)))
def klapowany(d, x, y, a, L, c, g):
    """liść bluszczu: pięć klap, jasne nerwy"""
    pk = [(-.45, .10), (-.5, .42), (.0, .30), (.10, .62), (.38, .24), (1, 0)]; f = lambda u, v: (x + (math.cos(a) * u - math.sin(a) * v) * L, y + (math.sin(a) * u + math.cos(a) * v) * L)
    for s, k in ((1, 1.07), (-1, .86)): d.polygon(P(f(-.32, 0), *[f(u, s * v) for u, v in pk]), fill=kl(c, g * k))
    for u, v in ((1, 0), (.10, .58), (.10, -.58), (-.45, .38), (-.45, -.38)): d.line(P(f(-.3, 0), f(u * .9, v * .9)), fill=kl(c, g * 1.30), width=int(.9 * Z))
barwa = lambda: (182 + R.uniform(-22, 22), 190 + R.uniform(-8, 8), 148 + R.uniform(-30, 26))
def galazki(d, n, r0, r1):
    ko = []
    for k in range(n):
        a = k * 2.4 + R.uniform(-.4, .4); r = R.uniform(r0, r1); m = (256 + math.cos(a + .25) * r * .5, 256 + math.sin(a + .25) * r * .5); e = (256 + math.cos(a) * r, 256 + math.sin(a) * r); d.line(P((256, 256), m, e), fill=kl(KORA, .8), width=int(2 * Z)); ko += [e, m, ((e[0] + m[0]) / 2 + R.uniform(-22, 22), (e[1] + m[1]) / 2 + R.uniform(-22, 22))]
    return ko
def klon_p(d):
    ko = galazki(d, 17, 110, 232)
    for i in range(2600):
        t = i / 2600; c = R.choice(ko); x, y = c[0] + R.gauss(0, 21), c[1] + R.gauss(0, 21)
        if wsr(x, y, 13): L = R.uniform(9.5, 14.5); klapowany(d, x, y, math.atan2(y - 256, x - 256) + R.uniform(-1.3, 1.3), L * .72, barwa(), .48 + .55 * t + R.uniform(-.12, .14))
def bluszcz_p(d):
    for i in range(900):
        t = i / 900; r = 236 * math.sqrt(R.random()); a = R.uniform(0, 6.283); x, y = 256 + r * math.cos(a) * 1.04, 256 + r * math.sin(a) * 1.04
        if wsr(x, y, 19): klapowany(d, x, y, 1.57 + R.gauss(0, .8), R.uniform(15, 23), barwa(), .50 + .62 * t + R.uniform(-.10, .12))
def sliwa_p(d):
    for k in range(9):
        a = k * .698 + R.uniform(-.2, .2); L = R.uniform(150, 235); x, y = 256., 256.; n = int(L / 6)
        for i in range(n):
            x2, y2 = x + math.cos(a) * 6, y + math.sin(a) * 6; a += R.uniform(-.09, .09); d.line(P((x, y), (x2, y2)), fill=kl(KORA, .7), width=int(2.2 * Z * (1.1 - .7 * i / n))); x, y = x2, y2
            if i > 5 and R.random() < .62 and wsr(x, y, 26): listek(d, x, y, a + R.choice((-1, 1)) * R.uniform(.3, 1.1), R.uniform(17, 25), R.uniform(4.5, 6.5), barwa(), R.uniform(.6, 1.1))
def krzew_p(d):
    ko = galazki(d, 15, 120, 226)
    for i in range(900):
        t = i / 900; c = R.choice(ko); x, y = c[0] + R.gauss(0, 27), c[1] + R.gauss(0, 27)
        if wsr(x, y, 20): L = R.uniform(12, 18); listek(d, x, y, math.atan2(y - 256, x - 256) + R.uniform(-1.2, 1.2), L, L * .30, barwa(), .48 + .55 * t + R.uniform(-.1, .12))
POLA = [swierk_a, swierk_b, tuja_p(17, 80), tuja_p(24, 105), klon_p, bluszcz_p, sliwa_p, krzew_p]; at = Image.new('RGBA', (K * 4, K * 2))
for k, f in enumerate(POLA): at.paste(pole(f), (k % 4 * K, k // 4 * K))
a = np.asarray(at).astype(np.float32); al = a[..., 3:] / 255; rgb = a[..., :3].copy(); tlo = (rgb * al).sum((0, 1)) / al.sum(); pelne = al > .5
for s in (48, 16, 4):      # barwa rozlana poza brzeg, żeby mipmapy nie dawały obwódek
    pm = np.asarray(Image.fromarray((a[..., :3] * pelne).clip(0, 255).astype('u1')).filter(ImageFilter.GaussianBlur(s))).astype(np.float32); mk = np.asarray(Image.fromarray((pelne[..., 0] * 255).astype('u1')).filter(ImageFilter.GaussianBlur(s))).astype(np.float32)[..., None] / 255; rgb = np.where(pelne, a[..., :3], np.where(mk > .05, pm / np.maximum(mk, .05), tlo if s == 48 else rgb))
print('zieleń: pokrycie', [round(float(al[k // 4 * K:(k // 4 + 1) * K, k % 4 * K:(k % 4 + 1) * K].mean()), 2) for k in range(8)], 'barwa', tlo.round())
F = Path(sys.argv[1]) / 'pogodna-liscie.webp'; Image.fromarray(np.concatenate([rgb.clip(0, 255), a[..., 3:]], -1).astype('u1'), 'RGBA').save(F, quality=80, method=6, exact=True); print(F.stat().st_size // 1024, 'KB')
