"""Poprawki gotowego sektora Pogodna pod nowy ogród (ogrod5.py): znika altanka, stare drzewa i krzewy z działki, elewacja dostaje jasny kremowy tynk, okna białe firanki.
Użycie: python ogrod5_sektor.py <web/assets>. Drugi raz nic nie robi; po nowym wypaleniu Pogodnej puścić po pogodna_piatka.py."""
import sys, json, zlib, base64, numpy as np
from pathlib import Path
from PIL import Image, ImageFilter
A = Path(sys.argv[1]); I = json.load(open(A / 'pogodna.json')); S = json.load(open(A / 'pogodna-siatka.json')); raw = np.frombuffer(zlib.decompress(base64.b64decode(S[0])), 'u1').copy()
if I.get('ogrod'): print('już poprawione'); sys.exit()
U5 = np.array((-333.9, 1248.2)); FX = np.array((-.3333, -.9428)); FY = np.array((.9428, -.3333)); Z5 = 23.34
def lok(P): d = np.stack([P[..., 0], -P[..., 2]], -1) - U5; return np.stack([-(d @ FY), d @ FX, P[..., 1] - Z5], -1)
hdr, buf, off = [], [], 0; ZN = []
PNIE = [(-18, .6), (-13, 3.7), (-20.3, 6.9), (-14.8, 9.5), (-9.6, -1.0), (-6.2, 1.6), (4.0, 13.6), (9.2, 15.7), (15.2, 16.9)]
for p in I['parts']:
    n = p['quads'] * 4; k = p['off']; ile = n * (2 * 10 + 3 + 4); B = raw[k:k + ile].reshape(27, n).copy(); P = np.empty((n, 3)); UV = np.empty((n, 2))
    for T, nm, c, r0 in ((P, 'p', 3, 0), (UV, 'u', 2, 6)):
        for j in range(c): v = B[r0 + 2 * j].astype('u2') + (B[r0 + 2 * j + 1].astype('u2') << 8); T[:, j] = p[nm][0][j] + np.cumsum(v, dtype='u2').astype('u2') * p[nm][1][j]
    q = lok(P.reshape(-1, 4, 3)); c = q.mean(1); m = p['mat']; dz = (c[:, 0] > -22.5) & (c[:, 0] < 20.6) & (c[:, 1] > .1) & (c[:, 1] < 18.7) & ~((c[:, 0] > -1.4) & (c[:, 0] < 14.6) & (c[:, 1] < 8.9)); wy = np.zeros(len(c), bool)
    if m == 'lisc': d = np.min([np.hypot(c[:, 0] - a, c[:, 1] - b) for a, b in PNIE], 0); sw = np.min([np.hypot(c[:, 0] - a, c[:, 1] - b) for a, b in ((-11, 16), (-16, 18), (-20, 15))], 0); wy = (dz & (sw > 2.35)) | ((d < 2.6) & (sw > 2.35))
    if m == 'krzew': wy = dz
    if m == 'krzew':      # bez z wyjazdu przesunięty pod szczyt domu, żeby nie zasłaniał auta na podjeździe
        w = np.repeat((np.hypot(c[:, 0] + 12.2, c[:, 1] + 1.9) < 3.2) & (c[:, 0] < -9.6) & (c[:, 1] > -4.2) & ~((c[:, 0] > -10.6) & (c[:, 1] < -3.4)), 4)
        if w.any():
            for j, v in ((0, 3.9 * -FY[0]), (2, 3.9 * FY[1])):
                k_ = np.cumsum(B[2 * j].astype('u2') + (B[2 * j + 1].astype('u2') << 8), dtype='u2').astype(int); k_[w] += round(v / p['p'][1][j]); print('bez', w.sum(), k_.min(), k_.max()); assert k_.min() >= 0 and k_.max() < 65536; d = np.diff(k_, prepend=0).astype('u2'); B[2 * j], B[2 * j + 1] = d & 255, d >> 8
    if m == 'metal': wy = np.min([np.hypot(c[:, 0] - a, c[:, 1] - b) for a, b in PNIE], 0) < 2.4; wy &= (c[:, 2] < 5) & ~((c[:, 0] > -1.4) & (c[:, 0] < 14.6) & (c[:, 1] > -.5) & (c[:, 1] < 8.9)) & (c[:, 1] > -3); wy &= ~((np.hypot(c[:, 0] - 4.6, c[:, 1] - 15.2) < .3) | (np.hypot(c[:, 0] - 11.8, c[:, 1] - 14.4) < .3))
    alt = (c[:, 0] > 13.7) & (c[:, 0] < 18.4) & (c[:, 1] > 9.0) & (c[:, 1] < 12.8) & (c[:, 2] > -.3); wy |= alt & np.array(m in ('deck', 'metal', 'brick', 'roof', 'plaster'))
    if wy.any(): print(m, 'usunięte', wy.sum())
    col = B[23:27].reshape(4, -1, 4)
    if m == 'plaster':
        w = (c[:, 0] > -.3) & (c[:, 0] < 13.7) & (c[:, 1] > -.3) & (c[:, 1] < 9) & (col[0, :, 0] > 150) & (col[2, :, 0] > 80) & (col[2, :, 0] < 135); f = np.array((1.33, 1.46, 1.90))
        for j in range(3): col[j][w] = np.clip(col[j][w] * f[j], 0, 255).astype('u1')
    if m == 'obraz':
        w = (c[:, 0] > -.3) & (c[:, 0] < 13.7) & (c[:, 1] > -.3) & (c[:, 1] < 9); ZN += [(UV.reshape(-1, 4, 2)[i].min(0), UV.reshape(-1, 4, 2)[i].max(0)) for i in np.where(w)[0]]
    if m == 'grass':      # stary trawnik pod nowym: niżej, żeby nigdzie nie wystawał
        l1 = lok(P); w = (l1[:, 0] > -20.8) & (l1[:, 0] < 19) & (l1[:, 1] > 1.2) & (l1[:, 1] < 17.4) & (l1[:, 2] < .6)
        if w.any(): ks = np.cumsum(B[2].astype('u2') + (B[3].astype('u2') << 8), dtype='u2').astype(int); ks[w] = np.maximum(0, ks[w] - round(.14 / p['p'][1][1])); d = np.diff(ks, prepend=0).astype('u2'); B[2], B[3] = d & 255, d >> 8; print('trawnik niżej', w.sum())
    if not wy.any(): b = B.tobytes(); h = dict(p, off=off)
    else:
        k4 = np.repeat(~wy, 4); ks = [np.cumsum(B[2 * j].astype('u2') + (B[2 * j + 1].astype('u2') << 8), dtype='u2')[k4] for j in range(10)]; W = []
        for a in ks: d = np.diff(a, prepend=np.zeros(1, 'u2')).astype('u2'); W += [(d & 255).astype('u1'), (d >> 8).astype('u1')]
        b = np.concatenate([*W, *[B[20 + j][k4] for j in range(7)]]).tobytes(); h = dict(p, off=off, quads=int((~wy).sum()))
        if not h['quads']: continue
    hdr.append(h); buf.append(b); off += len(b)
# ---------- przeszkody po starych drzewach i altance ----------
t = I['teren']; nx, ny = t['nx'], t['ny']; W, L = 2 * (nx - 1), 2 * (ny - 1); gr = np.frombuffer(zlib.decompress(base64.b64decode(I['grunt'])), 'u1').copy(); o0 = 2 * nx * ny + W * L; Z = gr[o0:]; B = np.unpackbits(Z, bitorder='little')[:W * L * 16].reshape(L * 4, W * 4); by, bx = np.mgrid[0:L * 4, 0:W * 4]; d = np.stack([bx / 4 + t['x'] + .125, by / 4 + t['y'] + .125], -1) - U5; lu, lt = -(d @ FY), d @ FX
w = (lu > -22.5) & (lu < 20.6) & (lt > -.2) & (lt < 18.7) & ~((lu > -1.3) & (lu < 14.4) & (lt < 9.1)) & ~(np.hypot(lu + 11, lt - 16) < .7) & ~(np.hypot(lu - 4.6, lt - 15.2) < .3) & ~(np.hypot(lu - 11.8, lt - 14.4) < .3); print('bity', B[w].sum()); B[w] = 0; gr[o0:] = np.packbits(B, axis=None, bitorder='little')[:len(Z)]; I['grunt'] = base64.b64encode(zlib.compress(gr.tobytes(), 9)).decode()
# ---------- białe firanki: fałdy tiulu, koronka na dole, za nimi ciemny pokój ----------
im = np.asarray(Image.open(A / 'pogodna-znaki.webp').convert('RGBA')).astype(float).copy(); hh, ww = im.shape[:2]; rn = np.random.default_rng(4); R_ = {tuple(np.round(np.r_[a * (ww, hh), b * (ww, hh)]).astype(int)) for a, b in ZN}; print('firanki', R_)
for x0, y0, x1, y1 in R_:
    w, h = x1 - x0, y1 - y0; y, x = np.mgrid[0:h, 0:w] / np.array((h, w))[:, None, None]; f = x * w / 9.5; fa = .5 + .5 * np.sin(f + .9 * np.sin(f * .37 + y * 1.3) + .4 * np.sin(y * 5 + x * 9)); g = .60 + .34 * fa ** .8; g *= 1 - .10 * np.exp(-((y - .02) / .03) ** 2); lace = y > .56; k = x * w / 7.; r = y * h / 7.; wz = (np.sin(k * 1.57) ** 2 * np.sin(r * 1.57) ** 2 > .42) | (np.abs(np.sin((k + r) * .52)) > .93) | (np.abs(np.sin((k - r) * .52)) > .93); g = np.where(lace, g * np.where(wz, 1.02, .74), g); fest = .965 - .02 * np.abs(np.sin(x * w / 15.)); g = np.where(y > fest, .16, g); ob = np.clip(np.minimum(x, 1 - x) * w / 3, 0, 1); g = g * (.75 + .25 * ob)
    c = g[..., None] * np.array((.985, .965, .915)) * 235 * (1 + .03 * rn.standard_normal((h, w, 1))); im[y0:y1, x0:x1, :3] = np.clip(c, 0, 255)
Image.fromarray(im.astype('u1'), 'RGBA').save(A / 'pogodna-znaki.webp', quality=88, method=6, exact=True)
P5 = U5 + 2.9 * FX - (-12.75) * FY; I['obiekty'].append(dict(t='pacifica', p=[round(float(P5[0]), 3), Z5 - .085, round(float(-P5[1]), 3)], a=1.30, c=[.012, .012, .013]))      # czarny minivan na podjeździe, przodem do ulicy
I['parts'] = hdr; I['ogrod'] = 1; S[0] = base64.b64encode(zlib.compress(b''.join(buf), 9)).decode(); json.dump(S, open(A / 'pogodna-siatka.json', 'w')); json.dump(I, open(A / 'pogodna.json', 'w'), separators=(',', ':'))
