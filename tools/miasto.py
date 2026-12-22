"""Drugi plan: wieżowce za ulicą, w trzech planach (bliski, średni, daleki).
Wszystko poza szyldami idzie jednym materiałem `tower`, bez lightmapy, więc zmiana miasta nie wymaga wypalania światła.
Własny generator losowy: ulica i jej światło zostają takie same.
Kamera patrzy zawsze w głąb ulicy (+Y) z wysokości oczu, dlatego powstają tylko ściany od frontu i od strony ulicy, bez dachów.

Dane dla shadera TOWER: alfa koloru = rodzaj (RODZ), uv0 = metry na ścianie, uv1 = wymiary ściany,
  elewacja: r = ziarno, g = styl okien (STYL), b = ile okien świeci;  goła ściana: rgb = kolor;  neon: rgb = kolor;  lampa: r = faza migania."""
import math, random
RODZ = dict(gola=0, neon=.5, fasada=1, lampa=1.5)
STYL = dict(blok=.1, biuro=.3, szklo=.5, klatka=.7, balkon=.9)      # shader: floor(g * 5)
NEON = [(.05, .7, 1), (1, .06, .35), (.5, .1, 1), (1, .32, .05), (.1, .95, .5)]
BETON = [(.20, .19, .21), (.16, .17, .21), (.22, .17, .15), (.14, .17, .18)]

def miasto(q, SIGNS):
    R = random.Random(77); U = R.uniform
    # ---------- klocki ----------
    def sciana(a, b, z0, z1, n, col, k):
        w, h = math.dist(a, b), z1 - z0
        q('tower', [(*a, z0), (*b, z0), (*b, z1), (*a, z1)], n, tuple(col) + (RODZ[k],), [(0, 0), (w, 0), (w, h), (0, h)], (w, h), 0)
    def bryla(x0, x1, y0, y1, z0, z1, col, k='gola', spod=False):
        sciana((x0, y0), (x1, y0), z0, z1, (0, -1, 0), col, k)
        if x0 > 0: sciana((x0, y0), (x0, y1), z0, z1, (-1, 0, 0), col, k)
        elif x1 < 0: sciana((x1, y0), (x1, y1), z0, z1, (1, 0, 0), col, k)
        if spod: q('tower', [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], (0, 0, -1), tuple(col[:3] if k == 'gola' else (.1, .1, .11)) + (0,), size=(1, 1), dens=0)
    def fasada(styl, gesto): return (R.random(), STYL[styl], gesto)
    def srodek(x, y, w, d): return x - w / 2, x + w / 2, y - d / 2, y + d / 2
    def lampa(x, y, z, r=.28): bryla(x - r, x + r, y - r, y + r, z, z + 2 * r, (R.random(), 0, 0), 'lampa')
    def maszt(x, y, z, h, r=.09, poprzeczki=0, swiatlo=False):
        bryla(x - r, x + r, y - r, y + r, z, z + h, (.10, .10, .12))
        for i in range(poprzeczki): zz = z + h * (.55 + .13 * i); b = U(.5, 1.1); bryla(x - b, x + b, y - .04, y + .04, zz, zz + .08, (.10, .10, .12))
        if swiatlo: lampa(x, y, z + h, .24)
    def zbiornik(x, y, z):
        r = U(1.1, 1.6); h = U(2, 2.8); c = R.choice([(.20, .14, .11), (.15, .16, .18)])
        for sx in (-.75, .75): bryla(x + sx * r - .08, x + sx * r + .08, y - .08, y + .08, z, z + 1.3, (.1, .1, .11))
        p = [(x + r * math.cos(a), y + r * math.sin(a)) for a in [math.pi * k / 4 for k in range(9)]]
        for a, b in zip(p, p[1:]):
            m = ((a[0] + b[0]) / 2 - x, (a[1] + b[1]) / 2 - y, 0)
            if m[1] > .3 * r: continue
            sciana(a, b, z + 1.3, z + 1.3 + h, m, c, 'gola'); q('tower', [(*a, z + 1.3 + h), (*b, z + 1.3 + h), (x, y, z + 2.1 + h), (x, y, z + 2.1 + h)], (m[0], m[1], 1), c + (0,), size=(1, 1), dens=0)
    def szyld(x, y, z, w, i):
        """neon na dachu, na stelażu, przodem do jadących"""
        h = w / SIGNS[i]['asp']; u0, v0, u1, v1 = SIGNS[i]['uv']
        for sx in (-.4, 0, .4): bryla(x + sx * w - .09, x + sx * w + .09, y + .15, y + .3, z, z + 1.0 + h, (.1, .1, .11))
        q('sign', [(x - w / 2, y, z + .9), (x + w / 2, y, z + .9), (x + w / 2, y, z + .9 + h), (x - w / 2, y, z + .9 + h)], (0, -1, 0), (1, U(0, .8), 0), [(u0, v1), (u1, v1), (u1, v0), (u0, v0)], dens=0)
    def dach(b, z, bogaty=True):
        """attyka, maszynownia windy, klimatyzacja, zbiornik, anteny"""
        x0, x1, y0, y1 = b; w = x1 - x0; c = R.choice(BETON)
        bryla(x0 - .15, x1 + .15, y0 - .15, y1 + .15, z, z + .9, c, spod=True)
        if not bogaty: return
        mw = w * U(.25, .45); mx = U(x0 + .5, x1 - mw - .5); mh = U(2.6, 5); bryla(mx, mx + mw, y0 + 2, y0 + 6, z, z + mh, c)
        if R.random() < .5: bryla(mx + mw * .2, mx + mw * .6, y0 + 2.4, y0 + 4, z + mh, z + mh + U(1.2, 2.4), R.choice(BETON))
        for _ in range(R.randint(1, 3)): a = U(x0 + .4, x1 - 2.2); bryla(a, a + U(1, 1.8), y0 + .8, y0 + 2, z + .9, z + U(1.7, 2.5), (.24, .24, .25))
        if R.random() < .55: zbiornik(U(x0 + 1.8, x1 - 1.8), y0 + 1.9, z + .5)
        for _ in range(R.randint(1, 4)): maszt(U(x0 + .4, x1 - .4), y0 + U(.4, 3), z + .5, U(2.5, 7), .06, R.randint(0, 3))
    def obrys(b, z0, z1, c, r=.13):
        """neonowe krawędzie od strony ulicy"""
        x0, x1, y0, y1 = b
        for x in (x0, x1): bryla(x - r, x + r, y0 - r, y0 + r, z0, z1, c, 'neon')
    def opaska(b, z, c, r=.13, o=.2): x0, x1, y0, y1 = b; bryla(x0 - o, x1 + o, y0 - o, y1 + o, z, z + 2 * r, c, 'neon')
    # ---------- rodzaje budynków: (x, y, szerokość, głębokość, wysokość) ----------
    def blok(x, y, w, d, h):
        """blok z wielkiej płyty: piony balkonów i nadbudówki"""
        b = srodek(x, y, w, d); f = fasada('blok', U(.3, .5)); bryla(*b, 0, h, f, 'fasada'); n = R.choice((2, 2, 3)); fb = (f[0], STYL['balkon'], f[2])
        for i in range(n):
            c = b[0] + w * (i + .5) / n; bryla(c - 1.5, c + 1.5, b[2] - 1.2, b[2], 9, h - U(0, 1) * 3, fb, 'fasada')
        xi = b[0] if x > 0 else b[1]; s = -1 if x > 0 else 1
        for i in range(2): c = b[2] + d * (i + .5) / 2; bryla(*sorted((xi, xi + s * 1.2)), c - 1.4, c + 1.4, 9, h, fb, 'fasada')
        dach(b, h)
    def klatka(x, y, w, d, h):
        """dobudowywane piętra: przesunięte pudła, blaszane budki na dachu"""
        z = 0; ww, xx, yy = w, x, y
        while z < h - 2:
            dz = min(R.choice((5.6, 8.4, 11.2)) if z > 14 else 16.8, h - z); b = srodek(xx, yy, ww, d); bryla(*b, z, z + dz, fasada('klatka', U(.35, .6)), 'fasada', spod=z > 0)
            if R.random() < .5: bryla(b[0] - .4, b[1] + .4, b[2] - .7, b[2], z + dz - .25, z + dz, (.17, .13, .12), spod=True)
            for _ in range(3): a = U(b[0], b[1] - 1); zz = z + U(1, max(1.1, dz - 1)); bryla(a, a + .9, b[2] - .5, b[2], zz, zz + .6, (.26, .26, .26), spod=True)
            z += dz; ww = max(w * .5, ww + U(-2.4, 1.2)); xx = x + U(-1.2, 1.2); yy = y + U(-.8, .8)
        b = (b[0], b[1], b[2], b[3])
        for _ in range(R.randint(2, 3)): bw = U(2, 3.6); a = U(b[0], b[1] - bw); bryla(a, a + bw, b[2] + U(.2, 1.5), b[2] + 4, z, z + U(2.2, 3.4), fasada('klatka', .5), 'fasada')
        dach(b, z)
    def schodki(x, y, w, d, h, neon=None):
        """wieżowiec z uskokami i iglicą"""
        n = R.choice((3, 4, 4, 5)); st = R.choice(('biuro', 'szklo', 'biuro')); f = fasada(st, U(.25, .5)); z = 0; dx = U(-.6, .6)
        for i in range(n):
            k = 1 - .78 * (i / n) ** 1.25; dz = h * (.52 if i == 0 else .48 / (n - 1)); b = srodek(x + dx * w * .12 * i, y, w * k, d * k); bryla(*b, z, z + dz, f, 'fasada')
            bryla(b[0] - .3, b[1] + .3, b[2] - .3, b[3] + .3, z + dz - .5, z + dz + .5, R.choice(BETON), spod=True)
            if neon and i: opaska(b, z + dz + .5, neon, .16, .3)
            z += dz
        if neon: obrys(srodek(x, y, w, d), h * .12, h * .52 - .5, neon, .16)
        cx = (b[0] + b[1]) / 2; maszt(cx, b[2] + 1, z, h * .10, .35); maszt(cx, b[2] + 1, z + h * .10, h * .12, .14, 0, True)
    def skos(x, y, w, d, h, neon=None):
        """szklana wieża ze ściętym szczytem i żebrami"""
        b = x0, x1, y0, y1 = srodek(x, y, w, d); f = fasada('szklo', U(.25, .45)); bryla(*b, 0, h, f, 'fasada'); a = w * U(.5, 1.0); c = R.choice(BETON); lewo = R.random() < .5
        zl, zr = (h + a, h + .6) if lewo else (h + .6, h + a); W = (x1 - x0)
        q('tower', [(x0, y0, h), (x1, y0, h), (x1, y0, zr), (x0, y0, zl)], (0, -1, 0), f + (RODZ['fasada'],), [(0, 0), (W, 0), (W, zr - h), (0, zl - h)], (W, a), 0)
        xi, zi = (x0, zl) if x > 0 else (x1, zr); sciana((xi, y0), (xi, y1), h, zi, (-1 if x > 0 else 1, 0, 0), f, 'fasada')
        for t in (0, .33, .66, 1): xx = x0 + W * t; bryla(xx - .22, xx + .22, y0 - .5, y0, 0, zl + (zr - zl) * t + .4, c)
        if neon: q('tower', [(x0, y0 - .55, zl), (x1, y0 - .55, zr), (x1, y0 - .55, zr + .45), (x0, y0 - .55, zl + .45)], (0, -1, 0), neon + (RODZ['neon'],), size=(1, 1), dens=0); obrys((x0, x1, y0 - .4, y1), h * .3, h, neon, .12)
        lampa(x0 if lewo else x1, y0 + .5, max(zl, zr) + .5, .3)
    def blizniaki(x, y, w, d, h, neon=None):
        """dwie wieże spięte łącznikami"""
        k = w * .40; f = fasada('biuro', U(.3, .5)); h2 = h * U(.8, .92)
        for sx, hh in ((-1, h), (1, h2)):
            b = srodek(x + sx * w * .30, y, k, d * .7); bryla(*b, 0, hh, f, 'fasada'); dach(b, hh, False); bryla(b[0] + 1, b[1] - 1, b[2] + 1, b[3], hh + .9, hh + 4, fasada('szklo', .7), 'fasada'); maszt((b[0] + b[1]) / 2, b[2] + 2, hh + 4, U(5, 9), .12, 1, True)
        for t in (.62, .84):
            bryla(x - w * .12, x + w * .12, y - d * .2, y + d * .2, h * t, h * t + 4, fasada('szklo', .95), 'fasada', spod=True)
            if neon: bryla(x - w * .12, x + w * .12, y - d * .2 - .1, y, h * t - .3, h * t, neon, 'neon')
    def osmiokat(x, y, w, d, h, neon=None):
        """wieża na planie ośmiokąta z koroną"""
        def pas(r, z0, z1, col, k):
            p = [(x + r * math.cos(a), y + r * math.sin(a)) for a in [math.pi * (2 * j + 1) / 8 for j in range(9)]]
            for a, b in zip(p, p[1:]):
                n = ((a[0] + b[0]) / 2 - x, (a[1] + b[1]) / 2 - y, 0)
                if n[1] < .5 * r and not (abs(n[1]) < .1 * r and n[0] * x > 0): sciana(a, b, z0, z1, n, col, k)
        r = w * .54; f = fasada('szklo', U(.3, .5)); pas(r, 0, h * .8, f, 'fasada'); pas(r * 1.06, h * .8, h * .8 + 1.2, R.choice(BETON), 'gola'); pas(r * .82, h * .8, h, f, 'fasada'); pas(r * .9, h, h + 1.4, R.choice(BETON), 'gola')
        if neon: pas(r * 1.08, h * .8 + 1.2, h * .8 + 1.6, neon, 'neon'); pas(r * .92, h + 1.4, h + 1.8, neon, 'neon')
        pas(r * .4, h, h + 5, (.15, .15, .18), 'gola'); maszt(x, y, h + 5, h * .13, .16, 2, True)
    def pagoda(x, y, w, d, h, neon=None):
        """wieżowiec zwieńczony piętrowym chińskim dachem"""
        b = srodek(x, y, w, d); f = fasada('blok', U(.35, .5)); H = h * .78; bryla(*b, 0, H, f, 'fasada'); z = H; k = 1.0; c = R.choice([(.10, .20, .18), (.24, .08, .07)]); neon = neon or NEON[3]
        for i in range(3):
            x0, x1, y0, y1 = srodek(x, y, w * k, d * k); o = 1.7 * k; t = 1.5 * k; xm = [x0 - o, x0 - o * .2, x1 + o * .2, x1 + o]
            for a in range(3):          # połać z podniesionymi rogami
                za, zb = z + (.9 * k if a == 0 else 0), z + (.9 * k if a == 2 else 0); u = lambda v: min(max(v, x0 + w * k * .12), x1 - w * k * .12)
                q('tower', [(xm[a], y0 - o, za), (xm[a + 1], y0 - o, zb), (u(xm[a + 1]), y0 + 1, z + t + .8), (u(xm[a]), y0 + 1, z + t + .8)], (0, -1, 1), c + (0,), size=(1, 1), dens=0)
                q('tower', [(xm[a], y0 - o - .05, za - .3), (xm[a + 1], y0 - o - .05, zb - .3), (xm[a + 1], y0 - o - .05, zb), (xm[a], y0 - o - .05, za)], (0, -1, 0), neon + (RODZ['neon'],), size=(1, 1), dens=0)
            q('tower', [(x0 - o, y0 - o, z - .3), (x1 + o, y0 - o, z - .3), (x1, y0, z - .8), (x0, y0, z - .8)], (0, -1, -1), (.2, .1, .08, 0), size=(1, 1), dens=0)
            xi, xo = (x0, x0 - o) if x > 0 else (x1, x1 + o); q('tower', [(xo, y0 - o, z + .9 * k), (xo, y1 + o, z + .9 * k), (xi, y1, z + t + .8), (xi, y0, z + t + .8)], (-1 if x > 0 else 1, 0, 1), c + (0,), size=(1, 1), dens=0)
            k *= .72; dz = (h - H) / 3; bryla(*srodek(x, y, w * k, d * k), z, z + dz + 1, (f[0], STYL['szklo'], .85), 'fasada'); z += dz
        maszt(x, y - d * .1, z + 1, h * .09, .2, 0, True)
    def budowa(x, y, w, d, h):
        """niedokończony szkielet i żuraw"""
        x0, x1, y0, y1 = srodek(x, y, w, d); H = h * .8; bryla(x0, x1, y0, y1, 0, H * .7, fasada('biuro', .12), 'fasada'); z = H * .7; c = (.17, .16, .17)
        while z < H: 
            bryla(x0, x1, y0, y1, z, z + .4, c, spod=True)
            for t in (0, .33, .66, 1): xx = x0 + (w - .5) * t; bryla(xx, xx + .5, y0, y0 + .5, z + .4, z + 3.6, c)
            if R.random() < .6: a = U(x0 + 1, x1 - 2); bryla(a, a + .5, y0 + 1, y0 + 1.2, z + 2.6, z + 2.9, (1, .75, .4), 'neon')
            z += 3.6
        kx, ky = x + w * .2, y0 - 1.5; zolty = (.34, .22, .05); m = h * 1.12; bryla(kx - .22, kx + .22, ky, ky + .3, 0, m, zolty); s = -1 if x > 0 else 1; L = w * 1.5
        zz = H
        bryla(*sorted((kx - s * L * .35, kx + s * L)), ky, ky + .3, m, m + .35, zolty); bryla(kx - .18, kx + .18, ky, ky + .3, m, m + 5, zolty); bryla(*sorted((kx - s * L * .35, kx - s * L * .2)), ky - .3, ky + .6, m - 2, m, (.2, .2, .2))
        for e, zc in ((kx + s * L * .75, m + .3), (kx - s * L * .33, m + .3)): q('tower', [(kx, ky, m + 4.8), (e, ky, zc), (e, ky, zc + .14), (kx, ky, m + 5)], (0, -1, 0), zolty + (0,), size=(1, 1), dens=0)
        hx = kx + s * L * .6; bryla(hx - .05, hx + .05, ky, ky + .1, m - 9, m, (.1, .1, .1)); lampa(kx + s * L, ky, m + .3, .28); lampa(kx, ky, m + 5, .3)
    def wieza_tv(x, y, h):
        """daleki punkt orientacyjny: iglica z gondolą"""
        c = (.17, .17, .2); bryla(x - 1.8, x + 1.8, y, y + 3, 0, h * .55, c); bryla(x - 1, x + 1, y, y + 2, h * .55, h * .82, c); maszt(x, y, h * .82, h * .18, .35, 0, True)
        for z, r, dz in ((h * .5, 5.5, 1.5), (h * .5 + 1.5, 7, 3.2), (h * .5 + 4.7, 5, 1.5), (h * .74, 3, 2.2)): bryla(x - r, x + r, y - r, y + r, z, z + dz, fasada('szklo', .95) if dz > 2 else c, 'fasada' if dz > 2 else 'gola', spod=True)
        bryla(x - 7.2, x + 7.2, y - 7.2, y, h * .5 + 1.2, h * .5 + 1.6, NEON[0], 'neon')
    # ---------- rozmieszczenie ----------
    # dachy kamienic zasłaniają wszystko poniżej ok. 25 m przy x = 20 i ok. 55 m przy x = 45, stąd wysokości planów
    barwa = lambda p: R.choice(NEON) if R.random() < p else None
    HI = [k for k in range(len(SIGNS)) if SIGNS[k]['asp'] > 1.5]; hs = 0
    for s in (-1, 1):
        # plan bliski: bloki i dobudówki, z przerwami na niebo
        y = 2 if s < 0 else 12; k = 0 if s < 0 else 1
        while y < 122:
            w, d = U(10, 14), U(11, 15); h = [44, 62, 38, 70, 50, 56][k % 6] + U(-3, 4); x = s * (17.5 + w / 2 + U(0, 3))
            [klatka, blok, blok, klatka, pagoda, klatka, blok][k % 7](x, y + d / 2, w, d, h)
            if h < 60: szyld(x, y + .3, h + 1.2, U(7, 9), HI[(hs * 3 + 1) % len(HI)]); hs += 1
            y += d + U(5, 13); k += 1
        # plac przy kościele: niżej, żeby wieża kościoła rządziła
        for i, y in enumerate((160, 186)): x = s * (31 + 5 * i); h = (40, 54)[i] + s * 5; (klatka if (s > 0) == (i > 0) else blok)(x, y, 13, 12, h); szyld(x, y - 6.2, h + 1.2, 10, HI[(5 + i * 2 + s) % len(HI)])
        # plan średni: wieżowce
        y = 20 if s < 0 else 4; k = 0 if s < 0 else 3
        while y < 205:
            w, d = U(14, 19), U(14, 19); h = U(80, 125) - max(0, y - 110) * .35; x = s * (33 + w / 2 + U(0, 9))
            [schodki, osmiokat, budowa, skos, blizniaki, pagoda, skos, schodki][k % 8](x, y + d / 2, w, d, h, *(() if k % 8 == 2 else (barwa(.8),))); y += d + U(9, 18); k += 1
    # plan daleki: sylwetki we mgle, niżej na osi kościoła
    for i in range(22):
        x = -150 + 300 * (i + U(.1, .9)) / 22; y = U(215, 330); h = min(U(55, 130), 30 + abs(x) * 1.6 + U(0, 14)); R.choice([schodki, skos, blizniaki, osmiokat, schodki])(x, y, U(13, 20), 14, h, barwa(.4))
    wieza_tv(-24, 335, 165)
    # wielkie neony na wieżach po bokach kościoła
    for x, y, z, w, i in ((-27, 206, 20, 7.5, 2), (30, 208, 26, 9, 7), (-50, 208, 38, 9, 1), (49, 206, 16, 10, 4)):
        h = w / SIGNS[i]['asp']; u0, v0, u1, v1 = SIGNS[i]['uv']; bryla(x - 7, x + 7, y, y + 12, 0, z + h + 7, fasada('biuro', .35), 'fasada'); dach((x - 7, x + 7, y, y + 12), z + h + 7)
        q('sign', [(x - w / 2, y - .4, z), (x + w / 2, y - .4, z), (x + w / 2, y - .4, z + h), (x - w / 2, y - .4, z + h)], (0, -1, 0), (1, U(0, .8), 0), [(u0, v1), (u1, v1), (u1, v0), (u0, v0)], dens=0)
