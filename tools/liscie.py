"""Atlas kęp liści z przezroczystością: 0 liście drzewa, 1 drobne liście krzewu, 2 gałązka iglasta. Użycie: python liscie.py <web/assets>"""
import sys, math, random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
R = random.Random(4); K = 768; Z = 4; W = K * Z
def lisc(d, c, x, y, a, L, w, g, zab=0):
    """jeden liść: dwie połówki o różnej jasności, nerw główny i boczne"""
    n = 9; ca, sa = math.cos(a), math.sin(a); f = lambda u, v: ((x + ca * u * L - sa * v * w) * Z, (y + sa * u * L + ca * v * w) * Z)
    pr = lambda t: math.sin(math.pi * t ** .8) ** .9 * (1 + zab * (.22 if int(t * 13) % 2 else -.1)); t = [k / n for k in range(n + 1)]; col = lambda k: tuple(int(max(0, min(255, v * k))) for v in c) + (255,)
    d.polygon([f(u, pr(u)) for u in t] + [f(1, 0), f(0, 0)], fill=col(g * 1.08)); d.polygon([f(u, -pr(u)) for u in t] + [f(1, 0), f(0, 0)], fill=col(g * .84)); d.line([f(-.18, 0), f(1, 0)], fill=col(g * 1.32), width=max(2, int(w * .09 * Z)))
    for u in (.25, .42, .58, .73): [d.line([f(u, 0), f(u + .14, s * pr(u) * .8)], fill=col(g * 1.18), width=max(1, int(w * .045 * Z))) for s in (-1, 1)]
def komorka(typ):
    im = Image.new('RGBA', (W, W), (0, 0, 0, 0)); d = ImageDraw.Draw(im); m = K / 2; BR = (92, 70, 52, 255)
    if typ < 2:
        n, L0, zas = ((760, 25, .44), (620, 24, .44))[typ]
        for k in range(19): a = k * .331 + R.uniform(-.2, .2); r = K * R.uniform(.25, .43); d.line([(m * Z, m * Z), ((m + r * .5 * math.cos(a + .15)) * Z, (m + r * .5 * math.sin(a + .15)) * Z), ((m + r * math.cos(a)) * Z, (m + r * math.sin(a)) * Z)], fill=BR, width=3 * Z // 2)
        for k in range(n):
            t = k / n; r = K * zas * math.sqrt(R.random()) * (1.02 - .15 * t); a = (int(R.uniform(0, 19)) * .331 + R.gauss(0, .10)) if R.random() < .7 else R.uniform(0, 6.283); L = L0 * R.uniform(.7, 1.15) * (1 - .1 * t); x, y = m + r * math.cos(a), m + r * math.sin(a); kier = a + R.uniform(-1.0, 1.0); g = .55 + .5 * t + R.uniform(-.1, .12); h = R.uniform(-1, 1)
            x, y = [min(max(v, L * .75), K - L * .75) for v in (x, y)]; lisc(d, (186 + 22 * h, 192 + 6 * h, 150 - 30 * h), x - math.cos(kier) * L * .4, y - math.sin(kier) * L * .4, kier, L, L * (.36 if typ == 0 else .30), g, 1 if typ == 0 else 0)
    else:
        def gal(x, y, a, L, r):
            x2, y2 = x + math.cos(a) * L, y + math.sin(a) * L; d.line([(x * Z, y * Z), (x2 * Z, y2 * Z)], fill=BR, width=max(2, int(r * Z)))
            for k in range(int(L / 2.6)):
                t = k * 2.6 / L; px, py = x + (x2 - x) * t, y + (y2 - y) * t; l = 17 * (1.05 - .6 * t)
                for s in (-1, 1): b = a + s * R.uniform(.5, .95); g = R.uniform(.55, 1.12); d.line([(px * Z, py * Z), ((px + math.cos(b) * l) * Z, (py + math.sin(b) * l) * Z)], fill=(int(172 * g), int(196 * g), int(160 * g), 255), width=int(1.7 * Z))
        gal(16, m, 0, K - 50, 5)
        for k in range(17):
            t = k / 17; x = 30 + (K - 110) * t; L = K * .43 * (1 - t) ** .75 * R.uniform(.85, 1.08) + 22
            for s in (-1, 1): L_ = min(L, (m - 22) / math.sin(.85)); gal(x, m, s * R.uniform(.72, .95), L_, 3)
    return im.resize((K, K), Image.LANCZOS)
at = Image.new('RGBA', (K * 3, K))
for k in range(3): at.paste(komorka(k), (k * K, 0))
a = np.asarray(at).astype(np.float32); al = a[..., 3:] / 255; tlo = (a[..., :3] * al).sum((0, 1)) / al.sum(); rgb = a[..., :3]
for s in (4, 16, 48):      # rozlanie barwy poza brzeg liścia, żeby mipmapy nie dawały ciemnych obwódek
    pm = Image.fromarray((rgb * (al > .5)).clip(0, 255).astype('u1')).filter(ImageFilter.GaussianBlur(s)); mk = Image.fromarray(((al[..., 0] > .5) * 255).astype('u1')).filter(ImageFilter.GaussianBlur(s)); w = np.asarray(mk).astype(np.float32)[..., None] / 255; k = np.where(w > .03, np.asarray(pm) / np.maximum(w, .03), tlo); rgb = np.where(al > .5, a[..., :3], k) if s == 4 else rgb
print('pokrycie', [round(float(al[:, k * K:(k + 1) * K].mean()), 2) for k in range(3)], 'barwa', tlo.round())
Image.fromarray(np.concatenate([rgb.clip(0, 255), a[..., 3:]], -1).astype('u1'), 'RGBA').save(Path(sys.argv[1]) / 'lisc.webp', quality=86, method=6, exact=True)
