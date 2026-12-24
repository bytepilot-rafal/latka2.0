"""Generuje kafelkowalne materiały i atlas neonów. Użycie: python textures.py <folder z fontami> <folder wyjściowy>"""
import sys, json, numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
FONTS, OUT = Path(sys.argv[1]), Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
N = 1024
rng = np.random.default_rng(7)
def fbm(beta, lo=1, hi=512, seed=0, ax=(1, 1)):
    r = np.random.default_rng(seed)
    fx, fy = np.meshgrid(np.fft.fftfreq(N) * N * ax[0], np.fft.fftfreq(N) * N * ax[1])
    f = np.hypot(fx, fy); f[0, 0] = 1
    a = np.where((f >= lo) & (f <= hi), f ** (-beta), 0); a[0, 0] = 0
    n = np.real(np.fft.ifft2(np.fft.fft2(r.standard_normal((N, N))) * a))
    n = (n - n.mean()) / n.std()
    return n
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def voro(count, seed, warp=0.0):
    r = np.random.default_rng(seed); p = r.random((count, 2)) * N
    y, x = np.mgrid[0:N, 0:N].astype(float)
    if warp: x = x + fbm(1.6, 2, 60, seed + 1) * warp; y = y + fbm(1.6, 2, 60, seed + 2) * warp
    d, i = cKDTree(p, boxsize=N).query(np.stack([x % N, y % N], -1).reshape(-1, 2), k=2)
    return d[:, 0].reshape(N, N), (d[:, 1] - d[:, 0]).reshape(N, N), i[:, 0].reshape(N, N)
def save(name, col, h, rough, strength):
    """h w pikselach wysokości; normal xy w RG, szorstkość w B"""
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * .5 * strength; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * .5 * strength
    l = np.sqrt(dx * dx + dy * dy + 1)
    n = np.stack([-dx / l * .5 + .5, dy / l * .5 + .5, np.clip(rough, 0, 1)], -1)
    Image.fromarray((np.clip(col, 0, 1) * 255).astype('uint8')).save(OUT / f'{name}_c.webp', quality=86)
    Image.fromarray((np.clip(n, 0, 1) * 255).astype('uint8')).save(OUT / f'{name}_n.webp', quality=90)
def tint(v, rgb): return v[..., None] * np.array(rgb)

# asfalt (kafel 4 m): kruszywo, pęknięcia, łaty; wysokość do kałuż w osobnym pliku
d, e, i = voro(26000, 1); g = np.random.default_rng(3).random(26000)[i]
stone = ss(0, 2.2, e); big = fbm(1.7, 1, 20, 11); fine = fbm(.4, 40, 512, 12)
_, ce, _ = voro(16, 5, 26); crack = 1 - ss(0, 3.2, ce); crack *= ss(-.3, .5, fbm(1.5, 1, 8, 9))
v = .10 + .075 * g * stone + .016 * big + .012 * fine; v *= 1 - .75 * crack
save('asphalt', tint(v, (1, .98, .95)), stone * (0.6 + g) * .9 - crack * 4 + fine * .15, .72 + .1 * g - .1 * big, .55)
pud = fbm(2.0, 1, 24, 21) + .12 * fbm(1.0, 20, 200, 22)
Image.fromarray((np.clip(pud * .2 + .5, 0, 1) * 255).astype('uint8')).save(OUT / 'puddle.webp', quality=90)

# tynk / beton (kafel 4 m) z zaciekami
big, mid, fine = fbm(1.8, 1, 16, 31), fbm(1.2, 8, 120, 32), fbm(.5, 60, 512, 33)
streak = fbm(1.1, 2, 300, 34, ax=(1, 14)); _, ce, _ = voro(22, 35, 40); crack = (1 - ss(0, 2, ce)) * ss(.1, .9, fbm(1.5, 1, 8, 36))
v = .50 + .012 * big + .012 * mid + .022 * fine - .022 * np.clip(streak - .4, 0, 3); v *= 1 - .22 * crack      # odnowiony tynk: ziarno, lekkie zacieki, włosowate pęknięcia
save('plaster', tint(v, (1, .985, .96)), fine * .9 + mid * .35 - crack * 1.6, .80 - .06 * np.clip(streak, 0, 2) + .05 * mid, .5)

# cegła (kafel 2 m, 8 x 28 rzędów)
R, C = 28, 8; y, x = np.mgrid[0:N, 0:N].astype(float); wob = fbm(1.2, 4, 80, 41) * 1.3
yy = (y + wob) % N / N * R; row = np.floor(yy).astype(int) % R; xx = ((x + wob) % N / N * C + .5 * (row % 2)) % C; col = np.floor(xx).astype(int) % C
fx, fy = xx % 1, yy % 1; ex = np.minimum(fx, 1 - fx) * N / C; ey = np.minimum(fy, 1 - fy) * N / R
b = ss(1.6, 4.2, np.minimum(ex, ey) + .6 * fbm(.8, 20, 300, 42)); r = np.random.default_rng(43).random((R, C, 3))[row, col]
fine = fbm(.6, 30, 512, 44); soot = fbm(1.7, 1, 12, 45)
br = np.stack([.52 + .14 * r[..., 0], .285 + .10 * r[..., 0] + .03 * r[..., 1], .21 + .07 * r[..., 0] + .03 * r[..., 1]], -1) * (1 + .07 * fine - .06 * soot)[..., None]
br = np.where((r[..., 2] > .88)[..., None], br * .72, br); mo = tint(.56 + .03 * fine - .03 * soot, (1, .96, .88))
save('brick', br * b[..., None] + mo * (1 - b[..., None]), b * (3.4 + r[..., 1] * 1.6) + fine * .5, .8 - .1 * b + .05 * fine, .5)

# kostka brukowa 10 x 20 cm (kafel 2 m), fazowane krawędzie, piasek w spoinach
R, C = 20, 10; wob = fbm(1.2, 3, 60, 51) * .7; yy = (y + wob) % N / N * R; row = np.floor(yy).astype(int) % R; xx = ((x + wob) % N / N * C + .5 * (row % 2)) % C; col = np.floor(xx).astype(int) % C; fx, fy = xx % 1, yy % 1
e = np.minimum(np.minimum(fx, 1 - fx) * N / C, np.minimum(fy, 1 - fy) * N / R); b, f = ss(.6, 2.4, e), ss(1.5, 7.5, e); r = np.random.default_rng(53).random((R, C, 3))[row, col]; fine, mid = fbm(.4, 40, 512, 54), fbm(1.4, 2, 60, 55)
v = (.40 + .09 * r[..., 0] + .03 * fine + .02 * mid) * (.42 + .58 * b) * (.88 + .12 * f)
save('paving', tint(v, (1, .985, .95)), f * 5 + b * 2 + fine * .4 + ((fx - .5) * (r[..., 1] - .5) * 2 + (fy - .5) * (r[..., 2] - .5)) * 5 * b, .64 + .08 * mid - .1 * r[..., 2], .5)

# blacha malowana (kafel 2 m): delikatne pionowe przetłoczenia, rdza, zadrapania
rib = ss(.0, .16, x % 128 / 128) * (1 - ss(.5, .66, x % 128 / 128)); big = fbm(1.7, 1, 24, 61); fine = fbm(.6, 30, 512, 62)
run = fbm(1.0, 2, 260, 63, ax=(1, 10)); rust = .55 * ss(2.6, 3.2, big + .5 * run); v = .5 + .02 * big + .015 * fine - .04 * np.clip(run, 0, 3)
c = tint(v, (1, 1, 1)); c = c * (1 - rust[..., None]) + np.stack([.27 + .05 * fine, .125 + .03 * fine, .06 + .01 * fine], -1) * rust[..., None]
save('metal', c, rib * 9 + rust * fine * .9, .36 + .42 * rust + .05 * big, .5)

# trawa (kafel 3 m): zimowa, zdeptana, z liśćmi
fine, mid, big = fbm(.15, 90, 512, 71, ax=(1, .35)), fbm(1.0, 6, 120, 72), fbm(1.8, 1, 10, 73); lisc = ss(1.7, 2.0, fbm(.5, 25, 90, 74))
v = np.clip(.37 + .08 * fine + .05 * mid, .08, .8); c = tint(v, (.68, .72, .42)) * (1 - .25 * ss(.3, 1.4, big))[..., None]; c = c * (1 - lisc[..., None]) + np.stack([.34 + .05 * fine, .20 + .03 * fine, .09 + 0 * fine], -1) * lisc[..., None]
save('grass', c, fine * 2.2 + mid * 3 + lisc * 2, .72 + .05 * mid, .5)

# dachówka (kafel 2 m, 9 fal x 6 rzędów): zakładka na dole każdego rzędu, każda sztuka w innym odcieniu
R, C = 6, 9; xx, yy = x / N * C, y / N * R; cx, cy = np.floor(xx).astype(int) % C, np.floor(yy).astype(int) % R; fx, fy = xx % 1, yy % 1; r = np.random.default_rng(76).random((R, C, 3))[cy, cx]
fala = np.sin(np.pi * np.clip(fx / .72, 0, 1)) ** .8 - .35 * np.sin(np.pi * np.clip((fx - .72) / .28, 0, 1)); fine, big = fbm(.6, 30, 512, 77), fbm(1.7, 1, 12, 78); mech = ss(1.0, 1.9, big + .6 * fbm(1.2, 8, 120, 79))
c = np.stack([.40 + .15 * r[..., 0], .15 + .06 * r[..., 0] + .02 * r[..., 1], .085 + .035 * r[..., 1]], -1) * (1 + .09 * fine - .08 * big)[..., None] * (.35 + .65 * ss(0, .07, fy))[..., None] * (.7 + .3 * np.clip(fala, 0, 1))[..., None]
_save = save; save = lambda n, c, *a: _save(n, (lambda l: (l + (c - l) * .66) * 1.04)((c @ np.array([.3, .59, .11]))[..., None]), *a)      # prawdziwa dachówka jest ceglasta, nie jaskrawoczerwona
save('roof', c * (1 - mech * .5)[..., None] + tint(mech * .10, (.9, 1, .6)), fala * 13 + fy * 13 + r[..., 2] * 3 + fine * .4, .62 + .12 * mech + .05 * fine, .42)
save = _save

# bruk z polnych kamieni (kafel 3 m)
G = 24; pr = np.random.default_rng(81); q = np.stack(np.meshgrid(np.arange(G), np.arange(G)), -1).reshape(-1, 2) + .5; q[:, 0] += .5 * (q[:, 1].astype(int) % 2); q = (q + pr.uniform(-.23, .23, q.shape)) / G * N % N; wy, wx = np.mgrid[0:N, 0:N].astype(float); wx, wy = wx + fbm(1.6, 4, 60, 85) * 2.5, wy + fbm(1.6, 4, 60, 86) * 2.5
d, i = cKDTree(q, boxsize=N).query(np.stack([wx % N, wy % N], -1).reshape(-1, 2), k=2); e = (d[:, 1] - d[:, 0]).reshape(N, N); d = d[:, 0].reshape(N, N); r = pr.random((len(q), 3))[i[:, 0].reshape(N, N)]; ro = 15 + 5 * r[..., 0]; kop = np.minimum(np.clip(e / 13, 0, 1), np.clip((ro + 7 - d) / 11, 0, 1)); b = ss(.06, .32, kop); fine, big = fbm(.6, 30, 512, 83), fbm(1.6, 1, 14, 84)
v = .40 + .17 * r[..., 1] + .03 * fine; c = v[..., None] * (np.array((1, .93, .82)) * (1 - r[..., 2:3]) + np.array((.97, .95, .95)) * r[..., 2:3]); c = c * (.72 + .28 * kop)[..., None]; pi = tint(.24 + .03 * fine + .02 * big, (1, .88, .70))
save('cobble', c * b[..., None] + pi * (1 - b[..., None]), np.sqrt(kop) * 15 * (.8 + .4 * r[..., 0]) + fine * .4, .7 - .15 * b, .42)

# deski kompozytowe molo (kafel 2 m, 14 desek w poprzek)
yy = y / N * 14; k = np.floor(yy).astype(int) % 14; fy = yy % 1; r = np.random.default_rng(86).random((14, 3))[k]; ry = .5 + .5 * np.cos(2 * np.pi * fy * 7); sz = ss(0, .05, np.minimum(fy, 1 - fy)); fine, sloj = fbm(.6, 30, 512, 87), fbm(1.1, 2, 300, 88, ax=(10, 1))
v = (.20 + .05 * r[..., 0] + .018 * sloj + .01 * fine) * (.75 + .25 * ry) * (.12 + .88 * sz); save('deck', tint(v, (1, .76, .66)), ry * 2.2 + sz * 9 + fine * .3, .5 + .08 * sloj, .5)

# ---- atlas neonów ----
S = 2048; atlas = np.zeros((S, S, 3), np.float32); meta = []
def font(n, s, w=None):
    f = ImageFont.truetype(str(next(FONTS.glob(n + '*'))), s)
    if w:
        try: f.set_variation_by_axes([w])
        except Exception: pass
    return f
def hexc(h): return np.array([int(h[k:k + 2], 16) / 255 for k in (0, 2, 4)])
cur = [0, 0, 0]
def place(w, h):
    if cur[0] + w > S: cur[0] = 0; cur[1] += cur[2] + 4; cur[2] = 0
    p = (cur[0], cur[1]); cur[0] += w + 4; cur[2] = max(cur[2], h); assert cur[1] + h <= S, 'atlas pełny'
    return p
def mask(w, h, fn):
    m = Image.new('L', (w * 2, h * 2), 0); fn(ImageDraw.Draw(m)); return np.asarray(m.resize((w, h), Image.LANCZOS), np.float32) / 255
def ctext(d, cx, cy, t, f, **k): d.text((cx * 2, cy * 2), t, font=f, fill=255, anchor='mm', **k)
def add(kind, w, h, img):
    x0, y0 = place(w, h); atlas[y0:y0 + h, x0:x0 + w] = np.clip(img, 0, 1)
    meta.append(dict(kind=kind, uv=[x0 / S, y0 / S, (x0 + w) / S, (y0 + h) / S], asp=w / h, avg=[float(q) for q in np.clip(img, 0, 1).mean((0, 1))]))
def neon(m, c, bg=(.012, .012, .016)):
    """rurka: jasny rdzeń, kolorowa krawędź i poświata"""
    c = hexc(c); core = gaussian_filter(m, 1.0); gl = gaussian_filter(m, 9) * .55 + gaussian_filter(m, 26) * .5
    hot = np.clip(core * 1.25 - .28, 0, 1) ** 1.5
    return np.array(bg) + core[..., None] * c * .85 + gl[..., None] * c * .5 + hot[..., None] * (1 - c) * .5
def box(m, bg, fg, w, h):
    """kaseton podświetlany od środka"""
    yy, xx = np.mgrid[0:h, 0:w]; e = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy)); fall = .62 + .38 * ss(0, 40, e)
    fr = ss(5, 7, e); tube = 1 + .1 * np.cos(yy / h * np.pi * 6)
    im = (hexc(bg) * (1 - m[..., None]) + hexc(fg) * m[..., None]) * (fall * tube)[..., None]
    return im * fr[..., None] + .02
def vertical(zh, pl, c, c2, style):
    w, h = 224, 96 + 190 * len(zh) + (84 if pl else 0)
    def f(d):
        for k, ch in enumerate(zh): ctext(d, w / 2, 48 + 95 + 190 * k, ch, font('NotoSansSC' if style == 'box' else 'ZCOOL', 320, 800))
    def p(d):
        if pl: ctext(d, w / 2, h - 66, pl, font('Saira', 124 if len(pl) < 7 else 96))
        if style != 'box': d.rounded_rectangle((20, 20, w * 2 - 20, h * 2 - 20), 34, outline=255, width=9)
    a, b_ = mask(w, h, f), mask(w, h, p)
    if style == 'box': im = box(np.maximum(a, b_), c, c2, w, h)
    else: im = neon(a, c) + neon(b_, c2, (0, 0, 0))
    add('v', w, h, im)
def horizontal(t, sub, c, c2, style, fn='Tilt', size=230, jasn=1):
    w, h = 640, 190
    def f(d):
        ft = font(fn, size)
        while ft.getlength(t) > (w - 70) * 2: ft = font(fn, int(ft.size * .92))
        ctext(d, w / 2, 76, t, ft)
    def p(d): ctext(d, w / 2, 153, sub, font('NotoSansSC', 72, 700))
    a, b_ = mask(w, h, f), mask(w, h, p)
    if style == 'box': im = box(np.maximum(a, b_), c, c2, w, h)
    else: im = neon(a, c) + neon(b_, c2, (0, 0, 0))
    add('h', w, h, im * jasn)
vertical('塞罗茨克', 'SEROCK', 'ff2a4d', '35e0ff', 'neon')
vertical('饺子', 'PIEROGI', 'ffb03a', 'ff3a2a', 'neon')
vertical('大酒店', 'HOTEL', '35d6ff', 'ff3ab0', 'neon')
vertical('面馆', 'ROSÓŁ', 'c81414', 'ffe9b0', 'box')
vertical('药', 'APTEKA', '0fae5a', 'eafff0', 'box')
vertical('花狗', 'ŁATKA', 'ffffff', 'ff2f6a', 'neon')
vertical('茶', 'HERBATA', 'f2ead0', '8a1010', 'box')
vertical('电子', 'NAPRAWA', '1b4be0', 'e8f4ff', 'box')
horizontal('RYNEK', '塞罗茨克 市场', 'ff3a5c', '3adfff', 'neon')
horizontal('Bar Narew', '纳雷夫 酒吧', '38c8ff', 'ff9a3a', 'neon')
horizontal('PIEROGARNIA', '手工 饺子', 'ffe2a0', 'a01010', 'box', 'Bebas', 260)
horizontal('Zapiekanki', '夜市 小吃', 'ff8a2a', 'ffe04a', 'neon')
horizontal('LOMBARD', '典当 24H', 'e8c21a', '141414', 'box', 'Bebas', 260)
horizontal('Pod Psem', '狗 旅馆', 'ff4ad0', '6affc8', 'neon')
horizontal('WARZYWA', '新鲜 蔬菜', '0d8f48', 'f4ffe8', 'box', 'Bebas', 260)
horizontal('Kwiaty', '鲜花', 'ff5a9a', '7dff8a', 'neon')
# duży hologram: łapa
def paw(d):
    d.ellipse((190, 250, 450, 470), fill=255)
    for a, b_, q, s in ((95, 150, 205, 300), (215, 60, 325, 225), (335, 60, 445, 225), (440, 150, 550, 300)): d.ellipse((a, b_, q, s), fill=255)
m = mask(320, 270, paw); ed = np.clip(gaussian_filter(m, 2) - gaussian_filter(m, 7), 0, 1) * 4 + m * .16
add('paw', 320, 270, neon(np.clip(ed, 0, 1), '4ad8ff'))
# sklepy: kaseton z logo z pliku (folder tools/loga), a gdy go brak, własny napis; dopisane na końcu, żeby nie zmieniać numerów wcześniejszych szyldów
def sklep(plik, tlo, wys=.62, jasn=.62):
    """logo na kasetonie; przyciemnione, bo shader mocno rozświetla szyldy i napis zlewałby się z tłem"""
    w, h = 640, 190; L = Image.open(Path(__file__).parent / 'loga' / plik).convert('RGBA'); L = L.crop(L.getbbox()); k = min(h * wys / L.height, (w - 80) / L.width); L = L.resize((round(L.width * k), round(L.height * k)), Image.LANCZOS)
    im = Image.new('RGBA', (w, h), '#' + tlo); im.alpha_composite(L, ((w - L.width) // 2, (h - L.height) // 2)); im = np.asarray(im, np.float32)[..., :3] / 255
    yy, xx = np.mgrid[0:h, 0:w]; e = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy)); add('h', w, h, im * ((.8 + .2 * ss(0, 40, e)) * ss(5, 7, e))[..., None] * jasn + .02)
sklep('zabka.png', 'ffffff') if (Path(__file__).parent / 'loga/zabka.png').exists() else horizontal('Żabka', '小青蛙 24H', '7dff3a', 'eaffd0', 'neon', 'Tilt', 205)
# Dino, Biedronka, Netto i „U Włada” stoją w prawdziwych miejscach (sektor_netto.py, sektor_warszawska.py, sektor_wlad.py); w ich dawnych lokalach w centrum są zwykłe sklepiki
horizontal('KSIĘGARNIA', '书店', '8a1a14', 'ffe9c8', 'box', 'Bebas', 250, .8)
horizontal('PIEKARNIA', '面包房', 'e6c48a', '5a2a10', 'box', 'Bebas', 260, .8)
horizontal('Cukiernia', '甜品店', 'ff7ab0', 'ffe9a0', 'neon', 'Tilt', 230)
horizontal('Kawiarnia', '咖啡馆', 'ffa24a', '5affc0', 'neon', 'Tilt', 230)
horizontal('NARVIL', '纳维尔 酒店', '5fd0ff', 'ffffff', 'neon')
Image.fromarray((np.clip(atlas, 0, 1) * 255).astype('uint8')).save(OUT / 'signs.webp', quality=90)
json.dump(meta, open(OUT / 'signs.json', 'w'))

print('ok', len(meta), sum(f.stat().st_size for f in OUT.iterdir()) // 1024, 'KB')
