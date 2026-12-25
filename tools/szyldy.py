"""Prawdziwe szyldy sklepów w centrum zamiast dawnych neonów: rysuje arkusz signs.webp i przepina na niego tablice w gotowej siatce miasta, bez wypalania. Według zdjęć pierzei i mapy.
Użycie: python szyldy.py <web/assets>. Bez numerów telefonów i nazwisk. Można puszczać wielokrotnie: liczy się położenie tablicy, nie jej stary napis."""
import sys, json, zlib, base64, random, numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
A = Path(sys.argv[1]); N = 2048; im = Image.open(A / 'signs.webp').convert('RGB'); st = im.copy(); F_ = '/usr/share/fonts/truetype/'
import subprocess
plik = lambda n: subprocess.run(['fc-match', '-f', '%{file}', n], capture_output=True, text=True).stdout
CZ, BL, KU = plik('Inter:weight=210'), plik('Inter:weight=180'), plik('Liberation Serif:bold:italic')
def napis(im, t, x, y, h, kol, f=CZ, sk=1., sr=True, poch=0):
    """napis o wysokości h; sk = zwężenie w poziomie, x = środek albo lewy brzeg"""
    ft = ImageFont.truetype(f, int(h * 2)); b = ft.getbbox(t); m = Image.new('L', (b[2] - b[0] + 8, b[3] - b[1] + 8)); ImageDraw.Draw(m).text((4 - b[0], 4 - b[1]), t, font=ft, fill=255); m = m.resize((max(1, int(m.width / 2 * sk)), max(1, m.height // 2)), 3)
    if poch: m = m.transform((m.width + int(m.height * poch), m.height), Image.AFFINE, (1, poch, -m.height * poch, 0, 1, 0), 3)
    im.paste(Image.new('RGB', m.size, kol), (int(x - (m.width / 2 if sr else 0)), int(y - m.height / 2)), m); return m.width
W, H = 640, 190
def tabl(tlo, ram=None): t = Image.new('RGB', (W, H), tlo); d = ImageDraw.Draw(t); d.rectangle([0, 0, W - 1, H - 1], outline=ram or tuple(int(v * .6) for v in tlo), width=5); return t, d
S_ = {}
t, d = tabl((38, 37, 37)); napis(t, 'Sweet Home', W / 2, 34, 28, (225, 220, 210), KU); napis(t, 'BAGIETKA', W / 2, 100, 88, (240, 238, 232), CZ, .62); napis(t, 'pieczywo  ·  pączki  ·  kanapki  ·  kawa', W / 2, 166, 22, (190, 180, 165), BL); S_['bagietka'] = t
t, d = tabl((116, 114, 104)); d.rectangle([14, 26, 306, 164], fill=(206, 206, 204)); d.polygon([(34, 52), (150, 52), (140, 98), (24, 98)], fill=(196, 62, 34)); napis(t, 'ATUT', 88, 75, 36, (245, 245, 240), CZ, .95, poch=.2); napis(t, 'CENTRUM', 226, 62, 24, (196, 62, 34), BL); napis(t, 'UBEZPIECZEŃ', 226, 92, 20, (196, 62, 34), BL); napis(t, 'komunikacyjne · majątkowe · na życie', 160, 136, 14, (70, 70, 70), BL)
for y in range(18, 172): k = (y - 18) / 154; d.line([(330, y), (626, y)], fill=(int(30 + 70 * k), int(110 + 60 * k), int(205 + 20 * k)))
[d.ellipse([x - r, y - r, x + r, y + r], outline=(20, 60, 140), width=2) for x, y, r in ((350, 150, 8), (372, 138, 5), (600, 44, 9), (580, 30, 5), (560, 150, 6), (612, 130, 5), (480, 156, 9), (430, 32, 6))]; napis(t, 'RYNEK TLENU', 478, 95, 42, (245, 250, 255), CZ, .84, poch=.2); S_['tlen'] = t
t, d = tabl((150, 40, 26)); napis(t, 'BANK SPÓŁDZIELCZY', W / 2, 78, 60, (28, 150, 92), CZ, .80); napis(t, 'bankomat 24h', W / 2, 148, 28, (235, 225, 215), BL); S_['bank'] = t
t, d = tabl((186, 180, 168)); napis(t, 'Cafe Filiżanka', 156, 95, 50, (170, 24, 34), KU, .86); d.rectangle([318, 12, 628, 178], fill=(190, 192, 196)); d.rectangle([318, 142, 628, 178], fill=(228, 228, 228)); napis(t, 'CUKIERNIA', 473, 58, 62, (206, 30, 104), CZ, .72); napis(t, 'kawiarnia · lodziarnia · tortownia', 473, 116, 17, (110, 60, 90), BL); napis(t, 'Sweet Home', 473, 160, 24, (30, 30, 30), KU); S_['cukiernia'] = t
t, d = tabl((20, 24, 24)); d.line([(40, 150), (90, 40)], fill=(220, 220, 215), width=4); [d.ellipse([70 + 26 * np.cos(a) - 13, 62 + 26 * np.sin(a) - 13, 70 + 26 * np.cos(a) + 13, 62 + 26 * np.sin(a) + 13], outline=(220, 220, 215), width=3) for a in np.arange(0, 6.2, 1.05)]; napis(t, 'Nails Studio', 360, 78, 74, (235, 235, 230), KU, .95); napis(t, 'manicure · pedicure · stylizacja paznokci', 360, 148, 20, (190, 190, 185), BL); S_['nails'] = t
def prosty(n, tlo, t1, k1, t2='', k2=None, h=72, sk=.85, f=CZ): t, d = tabl(tlo); napis(t, t1, W / 2, 76 if t2 else 95, h, k1, f, sk); napis(t, t2, W / 2, 148, 26, k2 or k1, BL) if t2 else None; S_[n] = t
prosty('fam', (58, 34, 26), 'Fam Fara', (236, 206, 150), 'restauracja', None, 84, 1, KU); prosty('czarna', (30, 26, 24), 'Mała Czarna', (226, 200, 160), 'i nie tylko', None, 76, 1, KU); prosty('paz', (150, 52, 26), 'BISTRO LA PAZ', (246, 214, 120), 'kuchnia domowa · obiady', None, 68, .82); prosty('gsm', (24, 62, 140), 'SEROCK GSM', (240, 244, 250), 'serwis telefonów · akcesoria', (250, 200, 60), 74, .86)
prosty('sakura', (26, 26, 30), 'SAKURA SUSHI', (238, 150, 170), 'sushi · ramen', (225, 225, 225), 66, .86); prosty('burger', (190, 120, 24), 'SEROCK BURGER', (36, 24, 18), 'burgery · frytki · zapiekanki', None, 66, .82); prosty('apteka', (222, 226, 222), 'APTEKA', (20, 128, 70), 'leki · zioła · kosmetyki', None, 92, .95); prosty('wodnik', (24, 78, 118), 'WODNIK', (236, 240, 244), 'Dom Handlowy', (170, 214, 236), 92, .9); prosty('kultura', (112, 30, 48), 'CENTRUM KULTURY', (244, 232, 210), 'i Czytelnictwa', None, 60, .82); prosty('kwiaty', (34, 84, 48), 'Kwiaciarnia', (246, 214, 224), 'bukiety · wieńce · doniczkowe', None, 84, 1, KU)
prosty('zapiek', (166, 70, 24), 'ZAPIEKANKI', (252, 228, 160), 'frytki · gofry', None, 78, .85); prosty('warzywa', (32, 104, 44), 'WARZYWA', (248, 244, 220), 'i owoce', (250, 210, 70), 88, .9); prosty('pierogi', (214, 200, 170), 'PIEROGARNIA', (150, 32, 30), 'ręcznie lepione', None, 74, .85)
z = Image.open(Path(__file__).parent / 'loga/zabka.png').convert('RGBA'); t, d = tabl((12, 92, 54)); a = z.split()[3] if np.asarray(z.split()[3]).min() < 128 else Image.fromarray((255 - np.asarray(z.convert('L'))).clip(0, 255).astype('u1')); a = a.crop(a.getbbox()); k = min(300 / a.width, 130 / a.height); a = a.resize((int(a.width * k), int(a.height * k)), 3); t.paste(Image.new('RGB', a.size, (112, 226, 40)), (int(W * .5 - a.width / 2), 95 - a.height // 2), a); napis(t, '6-23/7', 88, 95, 34, (240, 246, 240), BL); napis(t, 'żabka', 556, 74, 26, (240, 246, 240), BL); napis(t, 'café', 556, 112, 40, (240, 246, 240), BL); S_['zabka'] = t
POZ = dict(bagietka=(0, .461), tlen=(.3145, .461), pierogi=(.629, .461), zapiek=(0, .5557), bank=(.3145, .5557), cukiernia=(.629, .5557), warzywa=(0, .6504), nails=(.3145, .6504), zabka=(0, .7842), fam=(.3145, .7842), czarna=(.629, .7842), paz=(0, .8789), gsm=(.3145, .8789), sakura=(.557, 0), burger=(.557, .0938), apteka=(.557, .1876), wodnik=(.557, .2814), kultura=(.557, .3672), kwiaty=(.2235, .3672))
im.paste((0, 0, 0), (int(.1113 * N), 0, N, int(.4595 * N))); UV = {}
for n, (u, v) in POZ.items(): x, y = round(u * N) + 2, round(v * N) + 1; im.paste((0, 0, 0), (x - 2, y - 1, x + W + 2, y + H)); im.paste(S_[n], (x, y)); UV[n] = ((x + 1) / N, (y + 1) / N, (x + W - 1) / N, (y + H - 1) / N)
def pion(n, x, w, h, tlo, lit, kol, dol): t = Image.new('RGB', (w, h), tlo); d = ImageDraw.Draw(t); d.rectangle([0, 0, w - 1, h - 1], outline=kol, width=6); [napis(t, c, w / 2, 40 + (h - 110) * (i + .5) / len(lit), min(110, (h - 120) / len(lit) * .8), kol, CZ, .9) for i, c in enumerate(lit)]; napis(t, dol, w / 2, h - 40, 26, kol, BL, .9); im.paste(t, (x, 1)); UV[n] = ((x + 1) / N, 2 / N, (x + w - 1) / N, h / N)
pion('kawa', 230, 222, 556, (52, 32, 24), 'KAWA', (240, 214, 170), 'i ciasto'); pion('nocleg', 458, 222, 746, (22, 34, 66), 'HOTEL', (232, 236, 244), 'noclegi'); pion('kuchnia', 686, 222, 556, (120, 26, 26), 'BAR', (250, 226, 170), 'kuchnia polska')
t = Image.new('RGB', (222, 368), (232, 240, 234)); d = ImageDraw.Draw(t); d.rectangle([0, 0, 221, 367], outline=(16, 120, 66), width=7); d.rectangle([84, 40, 138, 220], fill=(16, 140, 76)); d.rectangle([22, 103, 200, 157], fill=(16, 140, 76)); napis(t, 'APTEKA', 111, 300, 40, (16, 120, 66), CZ, .95); im.paste(t, (912, 1)); UV['krzyz'] = (913 / N, 2 / N, 1133 / N, 368 / N)
# ================= która tablica co pokazuje: (x, y, nazwa); None = tablica znika =================
DOM = [(-60, -3, 'bagietka'), (-62, 8, 'tlen'), (-64, 20, 'bank'), (-28, 45, 'cukiernia'), (-16, 47, 'sakura'), (-3, 49, 'kwiaty'), (14, 52, 'burger'), (-53, 41, 'kultura'), (54, 25, 'wodnik'), (58, -7, 'fam'), (34, -45, 'apteka'), (22, -47, 'gsm'), (8, -49, 'czarna'), (-5, -51, 'nails'), (-54, -42, 'paz'), (-58, -19, 'warzywa'), (-56, -33, 'pierogi'), (-35, 16, 'warzywa'), (-34, 12, 'zapiek'), (-34, 7, 'pierogi'), (-29, -19, 'warzywa'), (-28, -24, 'kwiaty'), (-27, -29, 'zapiek'), (-45, -56, 'zabka'), (-35, -56, 'zabka'), (-25, -53, 'zabka'), (691, 687, 'burger'), (638, 558, 'gsm'), (638, 409, 'kwiaty'), (644, 350, 'pierogi'), (645, 6, 'czarna'), (-314, 244, 'wodnik'), (-77, 242, 'kultura'), (44, -43, None),
       (-11, 47, 'kawa'), (59, -17, 'kuchnia'), (4, 50, 'kuchnia'), (-45, 42, 'nocleg'), (3, -49, 'nocleg'), (30, -45, 'krzyz'), (-62, 13, None), (-58, -10, 'kawa'), (-56, -29, None), (-60, 3, None)]
P_, M_ = A / 'street.json', A / 'street-mesh.json'; I, J = json.load(open(P_)), json.load(open(M_)); raw = np.frombuffer(zlib.decompress(base64.b64decode(J[0])), 'u1').copy(); ile = {}
def czyt(k, m, lo, sk): a = np.empty((m, len(lo)), 'u2'); [a.__setitem__((slice(None), j), np.cumsum(raw[k + 2 * m * j:k + 2 * m * j + m].astype('u2') + (raw[k + 2 * m * j + m:k + 2 * m * j + 2 * m].astype('u2') << 8), dtype='u2')) for j in range(len(lo))]; return a
def pisz(k, m, a):
    for j in range(a.shape[1]): d = np.diff(a[:, j].astype('i8'), prepend=0) % 65536; raw[k + 2 * m * j:k + 2 * m * j + m] = d & 255; raw[k + 2 * m * j + m:k + 2 * m * j + 2 * m] = d >> 8
for p in I['parts']:
    m = p['quads'] * 4; k = p['off']
    if p['mat'] == 'sign':
        a = czyt(k, m, *p['p']); X = np.array(p['p'][0]) + a * np.array(p['p'][1]); ku = k + 6 * m; u = np.array(p['u'][0]) + czyt(ku, m, *p['u']) * np.array(p['u'][1]); zm = False
        for i in range(0, m, 4):
            c = X[i:i + 4].mean(0); w = min(DOM, key=lambda d: (d[0] - c[0]) ** 2 + (d[1] + c[2]) ** 2)
            if (w[0] - c[0]) ** 2 + (w[1] + c[2]) ** 2 > 9: continue
            zm = True; ile[w[2]] = ile.get(w[2], 0) + 1
            if w[2] is None: a[i:i + 4] = a[i]; continue
            q = u[i:i + 4]; lo, hi = q.min(0), q.max(0); r = UV[w[2]]; u[i:i + 4] = np.array(r[:2]) + (q - lo) / np.maximum(hi - lo, 1e-6) * (np.array(r[2:]) - r[:2])
        if zm: pisz(k, m, a); p['u'] = [[0, 0], [1 / 65535, 1 / 65535]]; pisz(ku, m, np.round(np.clip(u, 0, 1) * 65535).astype('u2'))
    if p['mat'] == 'plaster':      # dwie kamienice z pierzei zachodniej: oliwkowy i czerwony parter, kremowe piętra
        lo, sk = p['p']
        if lo[0] > -60 or lo[0] + sk[0] * 65535 < -80 or -lo[2] < 1 or -(lo[2] + sk[2] * 65535) > 28: continue
        X = (np.array(lo) + czyt(k, m, *p['p']) * np.array(sk)).reshape(-1, 4, 3).mean(1).repeat(4, 0); kc = k + 2 * m * 9 + 3 * m; c = raw[kc:kc + 4 * m].reshape(4, m).astype(float); s = c[:3].sum(0) / 3; b_ = -X[:, 2]; y0 = 14.4 + (X[:, 0] + 63) * -.0
        for w, dol, gora in (((X[:, 0] < -60.5) & (X[:, 0] > -79) & (b_ > 1.8) & (b_ < y0) & (c[2] > c[0] + 8), (150, 147, 130), (232, 224, 196)), ((X[:, 0] < -60.5) & (X[:, 0] > -79) & (b_ >= y0) & (b_ < 27.4) & (c[0] > c[2] + 25) & (s > 90), (176, 52, 32), (238, 230, 210))):
            if not w.any(): continue
            f = (s / np.median(s[w])).clip(.4, 1.25)
            for j in range(3): c[j] = np.where(w, np.where(X[:, 1] < 35.25, dol[j], gora[j]) * f, c[j])
            ile['ściany'] = ile.get('ściany', 0) + int(w.sum()) // 4
        raw[kc:kc + 4 * m] = c.clip(0, 255).astype('u1').reshape(-1)
t = Image.new('RGB', (W, H), (14, 18, 26)); napis(t, 'NARVIL', W / 2, 80, 92, (236, 214, 160), CZ, .95); napis(t, 'hotel · spa', W / 2, 154, 26, (220, 220, 215), BL); im.paste(t, (round(.629 * N) + 2, round(.8789 * N) + 1))
t = Image.new('RGB', (222, 938), (18, 44, 84)); d = ImageDraw.Draw(t); d.rectangle([0, 0, 221, 937], outline=(240, 240, 236), width=6); [napis(t, c, 111, 84 + i * 128, 104, (244, 244, 240), CZ, .9) for i, c in enumerate('SEROCK')]; napis(t, 'nad Narwią', 111, 868, 32, (250, 200, 80), BL); im.paste(t, (1, 1))
im.save(A / 'signs.webp', quality=92, method=6); J[0] = base64.b64encode(zlib.compress(raw.tobytes(), 9)).decode(); json.dump(J, open(M_, 'w')); json.dump(I, open(P_, 'w'), separators=(',', ':')); print(ile); im.save('/tmp/szy.png') if '--podglad' in sys.argv else None
