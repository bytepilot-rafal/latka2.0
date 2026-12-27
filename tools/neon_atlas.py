"""Atlas świecących szyldów (web/assets/neon-szyldy.webp): 12 pionowych neonów z wymyślonymi, ogólnymi słowami i 4 plansze ekranów. R: rurka, G: poświata, B: numer barwy rurki.
Użycie: python neon_atlas.py <fonty> <web/assets>"""
import sys, math, numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
F, A = Path(sys.argv[1]), Path(sys.argv[2]); K = 2; W, H = 2048, 1024; SW, SH = 128, 512      # szyld 128×512 w gotowym atlasie, 16 w rzędzie
f = lambda n, s: ImageFont.truetype(str(F / n), int(s * K)); NEO, SAI, BEB, CJK = 'TiltNeon.ttf', 'SairaCondensed-Bold.ttf', 'BebasNeue-Regular.ttf', 'ZCOOLKuaiLe-Regular.ttf'
warst = np.zeros((H, W, 3), np.float32)
def rysuj(x, y, w, h, fn):
    im = [Image.new('L', (w * K, h * K)) for _ in range(2)]; fn([ImageDraw.Draw(i) for i in im], w * K, h * K); L = [np.asarray(i.resize((w, h), Image.LANCZOS), np.float32) / 255 for i in im]; rur = np.maximum(*L); bl = lambda r: np.asarray(Image.fromarray((rur * 255).astype('u1')).filter(ImageFilter.GaussianBlur(r)), np.float32) / 255
    warst[y:y + h, x:x + w, 0] = rur; warst[y:y + h, x:x + w, 1] = np.clip(bl(5) * .9 + bl(14) * 1.0, 0, 1); b2 = [np.asarray(Image.fromarray((v * 255).astype('u1')).filter(ImageFilter.GaussianBlur(9)), np.float32) + 1e-3 for v in L]; warst[y:y + h, x:x + w, 2] = b2[1] / (b2[0] + b2[1])
def ramka(d, w, h, m=9, g=3): d.rounded_rectangle((m * K, m * K, w - m * K, h - m * K), 16 * K, outline=255, width=g * K)
def pion(slowo, ik=None, font=NEO, ob=True):
    def fn(D, w, h):
        a, b = D; ob and ramka(b, w, h); y0, y1 = 26 * K, h - 26 * K
        if ik: ik(b, w / 2, y0 + 44 * K, 34 * K); y0 += 100 * K
        n = len(slowo); q = (y1 - y0) / n; s = min(q / K * 1.02, 92); ft = f(font, s)
        for i, c in enumerate(slowo): a.text((w / 2, y0 + q * (i + .5)), c, 255, ft, anchor='mm')
    return fn
def lapa(d, x, y, r): d.ellipse((x - r * .55, y - r * .1, x + r * .55, y + r * .8), fill=255); [d.ellipse((x + dx * r - r * .2, y + dy * r - r * .27, x + dx * r + r * .2, y + dy * r + r * .27), fill=255) for dx, dy in ((-.72, -.18), (-.27, -.62), (.27, -.62), (.72, -.18))]
def filiz(d, x, y, r): d.arc((x - r * .8, y - r * .5, x + r * .5, y + r * .8), 0, 180, 255, 4 * K); d.line((x - r * .8, y + r * .12, x + r * .5, y + r * .12), 255, 4 * K); d.arc((x + r * .3, y, x + r * .9, y + r * .55), -90, 90, 255, 4 * K); [d.line([(x + dx * r + math.sin(t * 1.3) * 3 * K, y - r * .1 - t * r * .14) for t in range(6)], 255, 3 * K) for dx in (-.45, -.1)]
def kwiat(d, x, y, r): [d.ellipse((x + math.cos(a) * r * .5 - r * .3, y + math.sin(a) * r * .5 - r * .3, x + math.cos(a) * r * .5 + r * .3, y + math.sin(a) * r * .5 + r * .3), outline=255, width=3 * K) for a in np.arange(5) * 2 * math.pi / 5]; d.ellipse((x - r * .16, y - r * .16, x + r * .16, y + r * .16), fill=255)
def nuta(d, x, y, r): d.ellipse((x - r * .6, y + r * .3, x - r * .1, y + r * .7), fill=255); d.line((x - r * .12, y + r * .5, x - r * .12, y - r * .7), 255, 4 * K); d.line((x - r * .12, y - r * .7, x + r * .5, y - r * .4, x + r * .5, y - r * .05), 255, 4 * K)
def ksiezyc(d, x, y, r): P = [(x + r * .8 * math.cos(a), y + r * .8 * math.sin(a)) for a in np.linspace(.6, 5.7, 40)]; Q = [(x + r * .32 + r * .62 * math.cos(a), y + r * .62 * math.sin(a)) for a in np.linspace(5.2, 1.08, 30)]; d.line(P + Q + P[:1], 255, 4 * K, joint='curve')
def romb(d, x, y, r): [d.polygon([(x, y - q), (x + q * .7, y), (x, y + q), (x - q * .7, y)], outline=255, width=3 * K) for q in (r, r * .6)]
SZ = [pion('KAWA', filiz), pion('RAMEN'), pion('KINO', romb), pion('KWIATY', kwiat), pion('BAR', nuta), pion('LODY', romb), pion('NOCNY', ksiezyc), pion('PIZZA'), pion('ŁAPA', lapa), pion('KSIĄŻKI'), pion('HERBATA'), pion('MUZYKA', nuta)]
for i, fn in enumerate(SZ): rysuj(i * SW, 0, SW, SH, fn)
# plansze ekranów 512×256: łapa z falą, miasto nad wodą, gwiazdy i księżyc, wielkie litery
def pl1(D, w, h): a, b = D; lapa(a, w * .24, h * .46, h * .26); b.text((w * .64, h * .40), 'SEROCK', 255, f(BEB, 88), anchor='mm'); a.text((w * .64, h * .70), 'NOCĄ', 255, f(NEO, 46), anchor='mm')
def pl2(D, w, h):
    a, b = D; r = np.random.default_rng(4); x = 0
    while x < w: q, t = r.integers(18, 46) * K, r.integers(50, 170) * K; b.rectangle((x, h * .78 - t, x + q, h * .78), outline=255, width=2 * K); [a.rectangle((x + i * 9 * K + 6 * K, h * .78 - j * 12 * K - 10 * K, x + i * 9 * K + 10 * K, h * .78 - j * 12 * K - 5 * K), fill=int(255 * (r.random() < .5))) for i in range(int(q / 9 / K)) for j in range(int(t / 12 / K))]; x += q + 5 * K
    [b.line([(t, h * (.84 + .05 * j) + math.sin(t / 22 / K + j) * 3 * K) for t in range(0, w, 6)], 255, 2 * K) for j in range(3)]
def pl3(D, w, h): a, b = D; [a.arc((w / 2 - q * K, h * .56 - q * K, w / 2 + q * K, h * .56 + q * K), 180, 360, 255, 5 * K) for q in range(24, 120, 16)]; b.line((w * .1, h * .60, w * .9, h * .60), 255, 4 * K); b.text((w / 2, h * .80), 'ZACHÓD NAD NARWIĄ', 255, f(SAI, 34), anchor='mm')
def pl4(D, w, h): a, b = D; a.text((w / 2, h * .40), 'DZIŚ', 255, f(BEB, 120), anchor='mm'); b.text((w / 2, h * .78), 'GRAMY DO RANA', 255, f(NEO, 40), anchor='mm')
for i, fn in enumerate((pl1, pl2, pl3, pl4)): rysuj(i * 512, 512, 512, 256, fn)
im = Image.fromarray((np.clip(warst, 0, 1) * 255).astype('u1')).crop((0, 0, 2048, 768)); im.save(A / 'neon-szyldy.webp', quality=88, method=6); print((A / 'neon-szyldy.webp').stat().st_size // 1024, 'KB'); im.save(sys.argv[3]) if len(sys.argv) > 3 else 0
