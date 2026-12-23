"""Mapka w rogu ekranu: prawdziwy układ ulic i domów (OSM), północ u góry, z trasą wyścigu i pomostami z terenu gry. Użycie: python mapka.py FONTY WYNIKI_WYPALENIA (tam trafia mapka.webp)"""
import sys, json, zlib, base64, math; from pathlib import Path; FN, OUT = map(Path, sys.argv[1:3]); sys.argv = sys.argv[:1]
from PIL import Image, ImageDraw, ImageFont
from trasa import *
X0, Y0, X1, Y1, M = -340, -470, 560, 520, 2; SS = 2; K = M * SS      # 2 px na metr
im = Image.new('RGB', ((X1 - X0) * K, (Y1 - Y0) * K), (37, 41, 44)); d = ImageDraw.Draw(im); px = lambda q: [((x - X0) * K, (Y1 - y) * K) for x, y in q]
for t in D['teren']:
    c = {'forest': (31, 58, 40), 'wood': (31, 58, 40), 'scrub': (34, 54, 40), 'park': (38, 64, 43), 'grass': (38, 58, 42), 'grassland': (38, 58, 42), 'beach': (112, 98, 66)}.get(t['k']); c and d.polygon(px(t['p']), fill=c)
for w in D['woda']: d.polygon(px(w), fill=(21, 54, 88))
sj = json.load(open(OUT / 'street.json'))['teren']; r_ = zlib.decompress(base64.b64decode(json.load(open(OUT / 'teren.json'))[0])); n = sj['nx'] * sj['ny']; mk = np.frombuffer(r_[2 * n:], 'u1').reshape(2 * (sj['ny'] - 1), -1)      # pomosty: przejezdne pola na wodzie
yy, xx = np.nonzero(mk == 0); wx, wy = xx + sj['x'], yy + sj['y']; na = shapely.contains_xy(WODA, wx + .5, wy + .5) & (wx > 286)
for x, y in zip(wx[na], wy[na]): d.rectangle([(x - X0) * K, (Y1 - y - 1) * K, (x + 1 - X0) * K, (Y1 - y) * K], fill=(196, 160, 112))
SZER = {'tertiary': 7, 'residential': 5.5, 'pedestrian': 5, 'service': 3.2, 'unknown': 3, 'cycleway': 2, 'footway': 1.4, 'path': 1.2, 'steps': 1.6}; KOL = {'footway': (104, 100, 96), 'path': (104, 100, 96), 'steps': (150, 120, 90), 'cycleway': (120, 84, 84)}
def linia(p, w, c):
    q = px(p); w = max(1, round(w * K)); d.line(q, fill=c, width=w, joint='curve'); r = w / 2
    for x, y in (q[0], q[-1]): d.ellipse([x - r, y - r, x + r, y + r], fill=c)
for r in sorted(D['drogi'], key=lambda r: SZER.get(r['k'], 0)): r['k'] in SZER and linia(r['p'], SZER[r['k']], KOL.get(r['k'], (126, 128, 134)))
for b in D['budynki']: d.polygon(px(b['p']), fill=(196, 186, 174), outline=(110, 100, 92))
linia([tuple(p) for p in P[::4]], 1.7, (255, 74, 110))
f = ImageFont.truetype(str(FN / 'SairaCondensed-Bold.ttf'), 9 * K // 2 * 2); zaj = []
def napis(s, x, y, a, c=(255, 255, 255)):
    w, h = f.getbbox(s)[2] + 16, f.size + 16; t = Image.new('L', (w, h)); ImageDraw.Draw(t).text((8, 2), s, font=f, fill=255); o = Image.new('L', (w, h)); ImageDraw.Draw(o).text((8, 2), s, font=f, fill=255, stroke_width=5, stroke_fill=255)
    X, Y = (x - X0) * K, (Y1 - y) * K; t, o = t.rotate(a, Image.BICUBIC, True), o.rotate(a, Image.BICUBIC, True); at = (int(X - t.width / 2), int(Y - t.height / 2)); im.paste((14, 16, 20), at, o); im.paste(c, at, t)
for r in sorted(D['drogi'], key=lambda r: -len(r['p'])):      # nazwy wzdłuż ulic, nie częściej niż co 150 m
    if not r['n'] or r['k'] not in SZER: continue
    p = gesto(r['p'], 2.)
    for i in range(12, len(p) - 12, 10):
        x, y = p[i]; g_ = p[i + 12 if i + 12 < len(p) else -1] - p[i - 12]
        if not (X0 + 40 < x < X1 - 40 and Y0 + 40 < y < Y1 - 40) or any(math.hypot(x - a, y - b) < (150 if s == r['n'] else 34) for a, b, s in zaj): continue
        a = math.degrees(math.atan2(g_[1], g_[0])); a = (a + 90) % 180 - 90; napis(r['n'].replace('świętego', 'św.').replace('Świętej', 'św.').replace('Bulwar Nadnarwiański', 'Bulwar Nadnarw.'), x, y, a); zaj.append((x, y, r['n']))
for s, x, y in (('Kościół', 104, -118), ('Ratusz', 28, 26), ('Plaża', 262, 262), ('Molo', 296, 246), ('Narew', 400, 60)): napis(s, x, y, 0, (255, 214, 120) if s != 'Narew' else (150, 200, 240))
im = im.resize((im.width // SS, im.height // SS), Image.LANCZOS); im.save(OUT / 'mapka.webp', quality=82, method=6); print('mapka', im.size, (OUT / 'mapka.webp').stat().st_size // 1024, 'KB', [X0, Y1, M])
