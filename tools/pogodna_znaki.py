"""Arkusz własnych obrazków sektora: tabliczki, znaki, drzwi, firanki. Wykonywany przez pogodna.py; daje ZN = {nazwa: (u0, v0, u1, v1)}."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ARK = 1024 if globals().get('NAZWA', 'pogodna') in ('pogodna', 'narvil', 'zatoka', 'odwiert') else 2048; ark = Image.new('RGB', (ARK, ARK), (128, 128, 128)); ZN = {}; _p = [0, 0, 0]
def _f(r):
    for s in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'):
        if Path(s).exists(): return ImageFont.truetype(s, r)
    return ImageFont.load_default(r)
def _wstaw(n, im):
    """układa obrazki rzędami, z powielonym brzegiem przeciw przeciekom w mipmapach"""
    w, h = im.size
    if _p[0] + w + 8 > ARK: _p[0] = 0; _p[1] += _p[2] + 8; _p[2] = 0
    x, y = _p[0] + 4, _p[1] + 4; ark.paste(im.resize((w + 8, h + 8)), (x - 4, y - 4)); ark.paste(im, (x, y)); _p[0] += w + 8; _p[2] = max(_p[2], h); ZN[n] = ((x + .5) / ARK, (y + .5) / ARK, (x + w - .5) / ARK, (y + h - .5) / ARK)
def _im(w, h, c): im = Image.new('RGB', (w, h), c); return im, ImageDraw.Draw(im)
def _txt(d, w, y, t, r, c=(245, 245, 245)): f = _f(r); b = d.textbbox((0, 0), t, font=f); d.text(((w - b[2] + b[0]) / 2 - b[0], y), t, font=f, fill=c)
# szyby: światło pokoju zza firanki
def _firanka(w, h, koronka=0, kw=0, dol=0):
    X, Y = np.meshgrid(np.arange(w) / w, np.arange(h) / h); fa = .5 + .5 * np.sin(X * 78 + 1.4 * np.sin(Y * 2.6 + X * 5)) * .6 + .2 * np.sin(X * 173 + 2 * Y); l = .52 + .30 * fa; l *= .72 + .38 * np.exp(-((X - .52) ** 2 / .16 + (Y - .30) ** 2 / .22)); l *= 1 - .25 * Y
    if koronka:      # dolny panel z gęstej koronki
        k = Y > koronka; wz = (np.sin(X * 95) * np.sin((Y - koronka) * h / w * 95) > .15) * 1. + (np.sin(X * 31 + 1) * np.sin((Y - koronka) * h / w * 31) > .45) * .8; l = np.where(k, .62 + .16 * wz, l); fe = koronka - .012 * np.abs(np.sin(X * 38)); l = np.where(np.abs(Y - fe) < .008, .95, l)
    if kw:      # cień doniczki z kwiatami na parapecie
        los = np.random.default_rng(5)
        for _ in range(60): cx, cy, r = los.normal(.36, .13), los.uniform(.66, .97), los.uniform(.015, .04); l = np.where((X - cx) ** 2 + ((Y - cy) * h / w) ** 2 < r * r, l * .55, l)
    c = np.stack([l * 255 * 1.0, l * 255 * .80, l * 255 * .53], -1) * .86; return Image.fromarray(c.clip(0, 255).astype('u1'))
_wstaw('firanka1', _firanka(208, 272, 0, 1)); _wstaw('firanka2', _firanka(208, 272, .52)); _wstaw('firanka3', _firanka(168, 400)); _wstaw('firanka4', _firanka(128, 160).point(lambda v: int(v * .55)))
# białe drzwi wejściowe z wytłoczonym łukiem i owalem
im, d = _im(200, 400, (226, 226, 222)); cie, jas = (168, 170, 172), (246, 246, 244)
def _ramka(p, r): d.rounded_rectangle(p, r, outline=cie, width=4); d.rounded_rectangle([p[0] + 4, p[1] + 4, p[2] - 4, p[3] - 4], r, outline=jas, width=3)
d.rectangle([0, 0, 199, 399], outline=(190, 190, 188), width=3); d.line([(40, 250), (40, 74)], fill=cie, width=4); d.arc([40, 30, 160, 118], 180, 360, fill=cie, width=4); d.line([(160, 74), (160, 250)], fill=cie, width=4); d.arc([46, 36, 154, 112], 180, 360, fill=jas, width=3); d.line([(45, 74), (45, 246)], fill=jas, width=3); d.line([(154, 74), (154, 246)], fill=jas, width=3)
d.line([(40, 250), (62, 250)], fill=cie, width=4); d.line([(138, 250), (160, 250)], fill=cie, width=4); d.ellipse([56, 206, 144, 282], outline=cie, width=5); d.ellipse([62, 212, 138, 276], outline=jas, width=3); _ramka([40, 292, 160, 376], 10); d.rectangle([82, 176, 118, 184], fill=(205, 205, 200)); d.ellipse([95, 92, 105, 102], fill=(60, 60, 60)); im = im.filter(ImageFilter.GaussianBlur(.8)); d = ImageDraw.Draw(im)
_wstaw('drzwi', im)
im, d = _im(248, 205, (225, 226, 224))      # brama garażowa w poziome żebra
for k in range(16): y = k * 12.8; d.rectangle([0, y, 247, y + 2], fill=(150, 152, 153)); d.rectangle([0, y + 3, 247, y + 5], fill=(244, 244, 242)); d.rectangle([0, y + 10, 247, y + 12], fill=(204, 205, 204))
_wstaw('garaz', im)
NIEB = (16, 52, 150); im, d = _im(180, 150, NIEB); d.rectangle([4, 4, 175, 145], outline=(235, 235, 235), width=3); _txt(d, 180, 12, 'ul. Pogodna', 21); _txt(d, 180, 38, '5', 88); _wstaw('pog5', im)
im, d = _im(120, 100, NIEB); d.rectangle([3, 3, 116, 96], outline=(235, 235, 235), width=2); _txt(d, 120, 12, '2', 64); _wstaw('nr2', im)
im, d = _im(120, 100, (235, 235, 232)); _txt(d, 120, 14, '63', 60, (30, 32, 36)); _wstaw('nr63', im)
for n, t in (('ul1', 'Pogodna'), ('ul2', 'Wiosenna'), ('ul3', 'Wierzbica'), ('ul4', 'Pułtuska'), ('ul5', 'Słoneczna')): im, d = _im(300, 70, NIEB); d.rectangle([3, 3, 296, 66], outline=(235, 235, 235), width=2); _txt(d, 300, 12, t, 38); _wstaw(n, im)
im, d = _im(160, 160, NIEB); d.polygon([(80, 16), (144, 140), (16, 140)], fill=(245, 245, 245)); d.ellipse([76, 46, 92, 62], fill=(10, 10, 10)); d.line([(84, 62), (80, 94)], fill=(10, 10, 10), width=9); d.line([(80, 94), (66, 124)], fill=(10, 10, 10), width=7); d.line([(80, 94), (98, 122)], fill=(10, 10, 10), width=7); d.line([(83, 70), (102, 84)], fill=(10, 10, 10), width=5); d.line([(83, 70), (66, 86)], fill=(10, 10, 10), width=5); [d.line([(40 + k * 18, 138), (46 + k * 18, 126)], fill=(10, 10, 10), width=6) for k in range(5)]; _wstaw('d6', im)
im, d = _im(150, 150, (245, 245, 245)); d.rectangle([6, 6, 143, 143], outline=(30, 30, 30), width=2); d.rectangle([22, 22, 127, 127], fill=(250, 196, 20)); _wstaw('d1', im)
im, d = _im(160, 160, NIEB); d.rounded_rectangle([26, 40, 134, 118], 10, fill=(245, 245, 245)); [d.rectangle([34 + k * 24, 50, 52 + k * 24, 74], fill=NIEB) for k in range(4)]; [d.ellipse([x, 106, x + 24, 130], fill=(245, 245, 245), outline=NIEB, width=4) for x in (40, 96)]; _wstaw('bus', im)
im, d = _im(320, 220, (232, 230, 220)); d.rectangle([0, 0, 319, 60], fill=(38, 92, 60)); _txt(d, 320, 12, 'OGRODY · DREWNO', 28); [d.rectangle([20, 80 + k * 26, 300 - k * 37 % 90, 92 + k * 26], fill=(120, 124, 118)) for k in range(5)]; _wstaw('tab1', im)
im, d = _im(320, 220, (240, 238, 232)); d.rectangle([0, 150, 319, 219], fill=(170, 60, 40)); d.polygon([(40, 140), (160, 40), (280, 140)], fill=(90, 96, 104)); _txt(d, 320, 164, 'DOMY I DACHY', 32); _wstaw('tab2', im)
im, d = _im(260, 160, (214, 206, 180)); [d.text((14, 14 + k * 20), 'rozkład jazdy  ' + '  '.join(f'{5 + k * 2 + j}:{(k * 17 + j * 23) % 60:02d}' for j in range(4)), font=_f(9), fill=(40, 40, 40)) for k in range(7)]; _wstaw('rozk', im)
ark.save(WORK / 'znak_c.png'); ark.save(A / 'pogodna-znaki.webp', quality=90, method=6)
