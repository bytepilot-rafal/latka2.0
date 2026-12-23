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
peel = ss(1.05, 1.2, big + .45 * mid)
v = .46 + .035 * big + .03 * mid + .022 * fine - .06 * np.clip(streak, 0, 3); v *= 1 - .5 * crack; v = v * (1 - .38 * peel)
c = tint(v, (1, .97, .92)); c[..., 0] += .02 * peel
save('plaster', c, fine * .5 + mid * .8 - peel * 3 - crack * 3, .78 - .12 * np.clip(streak, 0, 2) + .06 * mid, .5)

# cegła (kafel 2 m, 8 x 28 rzędów)
R, C = 28, 8; y, x = np.mgrid[0:N, 0:N].astype(float); wob = fbm(1.2, 4, 80, 41) * 1.3
yy = (y + wob) % N / N * R; row = np.floor(yy).astype(int) % R; xx = ((x + wob) % N / N * C + .5 * (row % 2)) % C; col = np.floor(xx).astype(int) % C
fx, fy = xx % 1, yy % 1; ex = np.minimum(fx, 1 - fx) * N / C; ey = np.minimum(fy, 1 - fy) * N / R
b = ss(1.6, 4.2, np.minimum(ex, ey) + .6 * fbm(.8, 20, 300, 42)); r = np.random.default_rng(43).random((R, C, 3))[row, col]
fine = fbm(.6, 30, 512, 44); soot = fbm(1.7, 1, 12, 45)
br = np.stack([.33 + .15 * r[..., 0], .135 + .07 * r[..., 0] + .02 * r[..., 1], .09 + .045 * r[..., 1]], -1) * (1 + .11 * fine - .1 * soot)[..., None]
br = np.where((r[..., 2] > .9)[..., None], br * .5, br); mo = tint(.30 + .03 * fine - .02 * soot, (1, .95, .88))
save('brick', br * b[..., None] + mo * (1 - b[..., None]), b * (3.4 + r[..., 1] * 1.6) + fine * .5, .8 - .1 * b + .05 * fine, .5)

# płyty chodnikowe (kafel 2 m, 4x4)
wob = fbm(1.2, 3, 60, 51) * .8; xx, yy = (x + wob) % N / 256, (y + wob) % N / 256
cx, cy = np.floor(xx).astype(int) % 4, np.floor(yy).astype(int) % 4; fx, fy = xx % 1, yy % 1
b = ss(1.5, 5, np.minimum(np.minimum(fx, 1 - fx), np.minimum(fy, 1 - fy)) * 256); r = np.random.default_rng(53).random((4, 4, 3))[cy, cx]
fine, mid = fbm(.4, 40, 512, 54), fbm(1.4, 2, 60, 55)
v = (.27 + .07 * r[..., 0] + .022 * fine + .02 * mid) * (.3 + .7 * b)
save('paving', tint(v, (1, .98, .94)), b * 5 + fine * .35 + ((fx - .5) * (r[..., 1] - .5) + (fy - .5) * (r[..., 2] - .5)) * 9 * b, .66 + .1 * mid - .1 * r[..., 2], .5)

# blacha malowana (kafel 2 m): delikatne pionowe przetłoczenia, rdza, zadrapania
rib = ss(.0, .16, x % 128 / 128) * (1 - ss(.5, .66, x % 128 / 128)); big = fbm(1.7, 1, 24, 61); fine = fbm(.6, 30, 512, 62)
run = fbm(1.0, 2, 260, 63, ax=(1, 10)); rust = ss(1.15, 1.7, big + .5 * run); v = .5 + .02 * big + .015 * fine - .04 * np.clip(run, 0, 3)
c = tint(v, (1, 1, 1)); c = c * (1 - rust[..., None]) + np.stack([.27 + .05 * fine, .125 + .03 * fine, .06 + .01 * fine], -1) * rust[..., None]
save('metal', c, rib * 9 + rust * fine * .9, .36 + .42 * rust + .05 * big, .5)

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
def horizontal(t, sub, c, c2, style, fn='Tilt', size=230):
    w, h = 640, 190
    def f(d):
        ft = font(fn, size)
        while ft.getlength(t) > (w - 70) * 2: ft = font(fn, int(ft.size * .92))
        ctext(d, w / 2, 76, t, ft)
    def p(d): ctext(d, w / 2, 153, sub, font('NotoSansSC', 72, 700))
    a, b_ = mask(w, h, f), mask(w, h, p)
    if style == 'box': im = box(np.maximum(a, b_), c, c2, w, h)
    else: im = neon(a, c) + neon(b_, c2, (0, 0, 0))
    add('h', w, h, im)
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
for plik, tlo, napis in (('zabka.png', 'ffffff', ('Żabka', '小青蛙 24H', '7dff3a', 'eaffd0', 'neon', 'Tilt', 205)), ('dino.png', 'ffffff', ('DINO', '恐龙 市场', 'd01818', 'fff2dc', 'box', 'Bebas', 280)),
                         ('biedronka.png', 'ffffff', ('Biedronka', '瓢虫 超市', 'ffd21a', 'c01010', 'box', 'Tilt', 230)), ('netto.png', '1a1a1a', ('NETTO', '超市', 'ffd000', 'ffffff', 'neon', 'Bebas', 280))):
    sklep(plik, tlo) if (Path(__file__).parent / 'loga' / plik).exists() else horizontal(*napis)
horizontal('U Włada', '弗瓦德 小店', 'ffa24a', '5affc0', 'neon', 'Tilt', 250)
Image.fromarray((np.clip(atlas, 0, 1) * 255).astype('uint8')).save(OUT / 'signs.webp', quality=90)
json.dump(meta, open(OUT / 'signs.json', 'w'))

# ---- wnętrza za szybami (tylna ściana pokoju / sklepu), 4x2 ----
W = 512; im = Image.new('RGB', (W * 4, W * 2)); r = np.random.default_rng(99)
for k in range(8):
    t = Image.new('RGB', (W, W), tuple(int(q) for q in (r.integers(120, 170), r.integers(105, 140), r.integers(85, 120)))); d = ImageDraw.Draw(t)
    if k < 5:   # sklep: regały z towarem
        for sh in range(5):
            y1 = 120 + sh * 78; x0 = 8
            while x0 < W - 14:
                w = int(r.integers(9, 34)); hh = int(r.integers(26, 62)); base = np.array([[205, 60, 40], [230, 180, 60], [60, 120, 170], [70, 140, 80], [225, 215, 195], [150, 70, 130]][r.integers(6)]) * r.uniform(.55, 1)
                d.rectangle((x0, y1 - hh, x0 + w, y1), fill=tuple(int(q) for q in base)); d.rectangle((x0 + 2, y1 - hh * .6, x0 + w - 2, y1 - hh * .3), fill=tuple(int(q * .5 + 110) for q in base)); x0 += w + int(r.integers(1, 7))
            d.rectangle((0, y1, W, y1 + 7), fill=(60, 44, 34))
        d.rectangle((60, 20, W - 60, 40), fill=(255, 250, 235))
    else:       # mieszkanie: zasłony, szafa, lampa
        d.rectangle((60, 210, 210, W), fill=(74, 52, 38)); d.rectangle((66, 216, 134, 420), fill=(92, 66, 48)); d.rectangle((138, 216, 204, 420), fill=(92, 66, 48))
        d.rectangle((280, 130, 420, 230), fill=(48, 62, 80)); d.rectangle((290, 140, 410, 220), fill=(120, 138, 150)); d.rectangle((250, 370, 470, W), fill=(110, 48, 44)); d.ellipse((330, 60, 372, 100), fill=(255, 240, 200))
    im.paste(t.filter(ImageFilter.GaussianBlur(1.6)), (W * (k % 4), W * (k // 4)))
im.resize((1024, 512), Image.LANCZOS).save(OUT / 'rooms.webp', quality=84)
print('ok', len(meta), sum(f.stat().st_size for f in OUT.iterdir()) // 1024, 'KB')
