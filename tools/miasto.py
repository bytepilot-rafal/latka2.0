"""Drugi plan: wieżowce za ulicą, w trzech planach (bliski, średni, daleki).
Wszystko poza szyldami idzie jednym materiałem `tower`, bez lightmapy, więc zmiana miasta nie wymaga wypalania światła.
Własny generator losowy: ulica i jej światło zostają takie same.
Każda grupa ma własny układ i patrzy frontem (-Y) na miasteczko, dlatego powstają tylko ściany widoczne z dołu, bez dachów.

Dane dla shadera TOWER: alfa koloru = rodzaj (RODZ), uv0 = metry na ścianie, uv1 = wymiary ściany,
  elewacja: r = ziarno, g = styl okien (STYL), b = ile okien świeci;  goła ściana: rgb = kolor;  neon: rgb = kolor;  lampa: r = faza migania."""
import math, random
from klocki import ramka
RODZ = dict(gola=0, neon=.5, fasada=1, lampa=1.5)
STYL = dict(blok=.1, biuro=.3, szklo=.5, klatka=.7, balkon=.9, kamien=1.1)      # shader: floor(g * 5)
NEON = [(.05, .7, 1), (1, .06, .35), (.5, .1, 1), (1, .32, .05), (.1, .95, .5)]
BETON = [(.20, .19, .21), (.16, .17, .21), (.22, .17, .15), (.14, .17, .18)]

def miasto(q, SIGNS, pelne=None):
    """pelne: funkcja ustawiająca budynki dla tools/centrum.py; wtedy powstają wszystkie ściany i dachy, bo między wieżowcami się lata"""
    R = random.Random(77 if pelne is None else 4); U = R.uniform
    # ---------- klocki ----------
    def sciana(a, b, z0, z1, n, col, k):
        w, h = math.dist(a, b), z1 - z0
        q('tower', [(*a, z0), (*b, z0), (*b, z1), (*a, z1)], n, tuple(col) + (RODZ[k],), [(0, 0), (w, 0), (w, h), (0, h)], (w, h), 0)
    def bryla(x0, x1, y0, y1, z0, z1, col, k='gola', spod=False):
        sciana((x0, y0), (x1, y0), z0, z1, (0, -1, 0), col, k)
        if pelne:
            sciana((x0, y0), (x0, y1), z0, z1, (-1, 0, 0), col, k); sciana((x1, y0), (x1, y1), z0, z1, (1, 0, 0), col, k); sciana((x0, y1), (x1, y1), z0, z1, (0, 1, 0), col, k)
            if (x1 - x0) * (y1 - y0) > .25: q('tower', [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], (0, 0, 1), (tuple(col) + (RODZ[k],)) if k in ('neon', 'lampa') else (.13, .13, .14, 0), size=(1, 1), uv=[(0, 0)] * 4, dens=0)
        elif x0 > 0: sciana((x0, y0), (x0, y1), z0, z1, (-1, 0, 0), col, k)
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
            if m[1] > .3 * r and not pelne: continue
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
    # ---------- wieżowce Warszawy: proporcje i sylwetki prawdziwych budynków, skala s ----------
    def loft(P0, z0, P1, z1, col, k='fasada', W0=None):
        """pas ścian między dwoma wielokątami (przeciwnie do zegara); z1 może być listą wysokości narożników. Rysuje tylko ściany zwrócone ku patrzącemu"""
        n = len(P0); Z = z1 if isinstance(z1, (list, tuple)) else [z1] * n; Z0 = z0 if isinstance(z0, (list, tuple)) else [z0] * n; ob = 0
        for i in range(n):
            j = (i + 1) % n; a, b, c, d = P0[i], P0[j], P1[j], P1[i]; nx, ny = b[1] - a[1], a[0] - b[0]; w = math.hypot(nx, ny); w2 = math.dist(c, d)
            if max(w, w2) < .05: continue
            if w < .05: nx, ny = c[1] - d[1], d[0] - c[0]
            l = math.hypot(nx, ny); nx, ny = nx / l, ny / l; mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2; u0, ob = ob, ob + max(w, w2)
            if not pelne and nx * (0 - mx) + ny * (-60 - my) <= -.02 * math.hypot(mx, my): continue
            q('tower', [(*a, Z0[i]), (*b, Z0[j]), (*c, Z[j]), (*d, Z[i])], (nx, ny, 0), tuple(col) + (RODZ[k],), [(u0, Z0[i]), (ob, Z0[j]), (ob, Z[j]), (u0, Z[i])] if k == 'fasada' else [(0, 0)] * 4, (W0 or max(w, w2), max(Z[i], Z[j]) - min(Z0)) if k == 'fasada' else (1, 1), 0)
        if pelne and k == 'fasada' and not isinstance(z1, (list, tuple)):      # dach
            for i in range(1, n - 1, 2): q('tower', [(*P1[0], z1), (*P1[i], z1), (*P1[i + 1], z1), (*P1[min(i + 2, n - 1)], z1)], (0, 0, 1), (.12, .13, .15, 0), size=(1, 1), uv=[(0, 0)] * 4, dens=0)
    prost = lambda x, y, w, d: [(x - w / 2, y - d / 2), (x + w / 2, y - d / 2), (x + w / 2, y + d / 2), (x - w / 2, y + d / 2)]
    elipsa = lambda x, y, a, b, n=20: [(x + a * math.cos(2 * math.pi * i / n), y + b * math.sin(2 * math.pi * i / n)) for i in range(n)]
    def zaokr(x, y, w, d, r, n=4):
        return [(x + sx * (w / 2 - r) + r * math.cos(t0 + math.pi / 2 * k / n), y + sy * (d / 2 - r) + r * math.sin(t0 + math.pi / 2 * k / n)) for sx, sy, t0 in ((-1, -1, math.pi), (1, -1, 1.5 * math.pi), (1, 1, 0), (-1, 1, .5 * math.pi)) for k in range(n + 1)]
    KAM, BIEL_N, ZLO = (.62, .54, .44), (.85, .9, 1), (1, .62, .25)
    def pkin(x, y, s):
        """Pałac Kultury i Nauki: szeroki cokół, narożne pawilony, trzon z uskokami, zegary, attyki i iglica"""
        f = lambda g=.45: (.3, STYL['kamien'], g); b = lambda w, d, z0, z1, dx=0, dy=0, g=.45: loft(prost(x + dx * s, y + dy * s, w * s, d * s), z0 * s, prost(x + dx * s, y + dy * s, w * s, d * s), z1 * s, f(g)); gz = lambda w, d, z, h, dx=0, dy=0: loft(prost(x + dx * s, y + dy * s, w * s, d * s), z * s, prost(x + dx * s, y + dy * s, w * s, d * s), (z + h) * s, KAM, 'gola')
        def attyka(w, d, z, h=3.4, n=5, dx=0, dy=0):
            gz(w + 1.2, d + 1.2, z, 1.3, dx, dy)
            for k in range(n):
                for sx, sy, kr in [(-w / 2 + w * (k + .5) / n, -d / 2, 1)]: xx, yy = x + (dx + sx) * s, y + (dy + sy) * s; bryla(xx - .7 * s, xx + .7 * s, yy - .5 * s, yy + .5 * s, (z + 1.3) * s, (z + 1.3 + h * (.6 if k % 2 else 1)) * s, KAM)
        b(150, 60, 0, 26, 0, 10, .3); attyka(150, 60, 26, 2.6, 25, 0, 10)
        for sx in (-1, 1):
            b(30, 34, 0, 42, sx * 58, -8, .35); attyka(30, 34, 42, 4, 7, sx * 58, -8); b(18, 20, 42, 54, sx * 58, -8, .3); attyka(18, 20, 54, 3, 5, sx * 58, -8); b(9, 10, 54, 60, sx * 58, -8, .3)
            b(16, 40, 0, 74, sx * 28, 4, .45); attyka(16, 40, 74, 4, 4, sx * 28, 4); b(10, 24, 74, 84, sx * 25, 4, .3); attyka(10, 24, 84, 3, 3, sx * 25, 4)
        b(44, 42, 0, 118, 0, 0, .5); attyka(44, 42, 118, 5, 9); b(38, 36, 118, 146, 0, 0, .5); attyka(38, 36, 146, 5.5, 7)
        for sx in (-1, 1): b(6, 6, 118, 130, sx * 20.5, -18.5, .2); loft(prost(x + sx * 20.5 * s, y - 18.5 * s, 6 * s, 6 * s), 130 * s, prost(x + sx * 20.5 * s, y - 18.5 * s, .3, .3), 141 * s, KAM, 'gola')
        b(28, 26, 146, 162, 0, 0, .35); attyka(28, 26, 162, 4, 7)
        for xx, yy, nn, t in ((x, y - 13.2 * s, (0, -1, 0), (1, 0)), (x - (14.2 if x > 0 else -14.2) * s, y, (-1 if x > 0 else 1, 0, 0), (0, 1))):      # tarcze zegarów
            for r_, c_, k_, o_ in ((5.6, (.9, .8, .55), 'neon', .02), (4.7, (.10, .10, .12), 'gola', .12)):
                p = [(xx + t[0] * r_ * s * math.cos(a) + nn[0] * o_, yy + t[1] * r_ * s * math.cos(a) + nn[1] * o_, (154 + r_ * math.sin(a)) * s) for a in [math.pi * k / 8 for k in range(17)]]
                for k in range(0, 16, 2): q('tower', [(xx + nn[0] * o_, yy + nn[1] * o_, 154 * s), p[k], p[k + 1], p[k + 2]], nn, tuple(c_) + (RODZ[k_],), size=(1, 1), dens=0)
            for a, l_ in ((1.1, 4.2), (2.5, 3.0)): e = (math.cos(a) * l_, math.sin(a) * l_); q('tower', [(xx + nn[0] * .2 - t[0] * .3 * s, yy + nn[1] * .2 - t[1] * .3 * s, 154 * s), (xx + nn[0] * .2 + t[0] * .3 * s, yy + nn[1] * .2 + t[1] * .3 * s, 154 * s), (xx + nn[0] * .2 + t[0] * (e[0] + .2) * s, yy + nn[1] * .2 + t[1] * (e[0] + .2) * s, (154 + e[1]) * s), (xx + nn[0] * .2 + t[0] * (e[0] - .2) * s, yy + nn[1] * .2 + t[1] * (e[0] - .2) * s, (154 + e[1]) * s)], nn, (1, .9, .7, RODZ['neon']), size=(1, 1), dens=0)
        b(19, 18, 162, 172, 0, 0, .3); attyka(19, 18, 172, 3, 5); o1, o2 = elipsa(x, y, 7 * s, 7 * s, 8), elipsa(x, y, 5.4 * s, 5.4 * s, 8); loft(o1, 172 * s, o1, 181 * s, f(.6)); loft(elipsa(x, y, 7.8 * s, 7.8 * s, 8), 181 * s, elipsa(x, y, 7.8 * s, 7.8 * s, 8), 182.4 * s, KAM, 'gola'); loft(o2, 182.4 * s, elipsa(x, y, 3.2 * s, 3.2 * s, 8), 192 * s, KAM, 'gola'); loft(elipsa(x, y, 2.4 * s, 2.4 * s, 8), 192 * s, elipsa(x, y, .35 * s, .35 * s, 8), 230 * s, (.75, .66, .5), 'gola'); lampa(x, y, 230 * s, .5); opaska(srodek(x, y, 44 * s, 42 * s), 118.4 * s, (.55, .3, 1), .35 * s, .9 * s); opaska(srodek(x, y, 38 * s, 36 * s), 146.4 * s, (.55, .3, 1), .35 * s, .9 * s); opaska(srodek(x, y, 28 * s, 26 * s), 162.4 * s, (.55, .3, 1), .3 * s, .9 * s)
    def spire(x, y, s):
        """Warsaw Spire: eliptyczna wieża zwężona w pasie, szklane skrzydła wyższe od dachu, dwa niższe biurowce obok"""
        f = (.52, STYL['szklo'], .52); n = 11; E = [elipsa(x, y, 25 * s * (1 - .16 * math.sin(math.pi * min(1, t * 1.06)) + .05 * t), 15 * s * (1 - .10 * math.sin(math.pi * t)), 24) for t in [k / n for k in range(n + 1)]]
        for k in range(n): loft(E[k], 180 * s * k / n, E[k + 1], 180 * s * (k + 1) / n, f, W0=6 * s)
        T_ = E[-1]; Z = [(180 + 40 * max(0, abs(math.cos(2 * math.pi * i / 24)) - .25) ** 1.3) * s for i in range(24)]; G = [(x + (p[0] - x) * 1.05, p[1]) for p in T_]; loft(T_, 180 * s, G, Z, (.5, STYL['szklo'], .22))
        for i in range(24):
            j = (i + 1) % 24
            if T_[i][1] < y + 1: a, b = G[i], G[j]; q('tower', [(a[0], a[1] - .2, Z[i]), (b[0], b[1] - .2, Z[j]), (b[0], b[1] - .2, Z[j] + .9 * s), (a[0], a[1] - .2, Z[i] + .9 * s)], (0, -1, 0), (.8, .9, 1, RODZ['neon']), size=(1, 1), dens=0)
        for sx in (-1, 1): bryla(x + sx * 9 * s - .25, x + sx * 9 * s + .25, y - 15.4 * s, y - 14 * s, 20 * s, 178 * s, (.5, .6, .8), 'neon') if False else None; bryla(*srodek(x + sx * 52 * s, y + 4 * s, 30 * s, 22 * s), 0, 55 * s, (.6, STYL['biuro'], .55), 'fasada')
        maszt(x + 21 * s, y, 212 * s, 8 * s, .12, 0, True); maszt(x - 21 * s, y, 212 * s, 8 * s, .12, 0, True)
    def varso(x, y, s):
        """Varso Tower: smukła szklana wieża z kratownicą, przeszklonym szczytem i osiemdziesięciometrową iglicą"""
        f = (.58, STYL['szklo'], .5); w, d = 42 * s, 28 * s; bryla(*srodek(x + 46 * s, y, 44 * s, 26 * s), 0, 82 * s, (.62, STYL['biuro'], .5), 'fasada'); bryla(*srodek(x - 42 * s, y, 34 * s, 26 * s), 0, 74 * s, (.64, STYL['biuro'], .45), 'fasada'); P = prost(x, y, w, d); loft(P, 0, P, 200 * s, f); P2 = prost(x - 5 * s, y, w - 10 * s, d - 3 * s); loft(P2, 200 * s, P2, [226 * s, 214 * s, 214 * s, 226 * s], (.58, STYL['szklo'], .85)); opaska(srodek(x, y, w, d), 200 * s, BIEL_N, .25, .1)
        for k in range(9):      # stężenia na elewacji
            z0, z1 = 20 * k * s + 10 * s, 20 * (k + 1) * s + 10 * s; a, b = (x - w / 2, x + w / 2)[::1 if k % 2 else -1]; q('tower', [(a, y - d / 2 - .3, z0), (a, y - d / 2 - .3, z0 + 1.2 * s), (b, y - d / 2 - .3, z1 + 1.2 * s), (b, y - d / 2 - .3, z1)], (0, -1, 0), (.42, .44, .48, 0), size=(1, 1), dens=0)
        loft(elipsa(x - 12 * s, y - 4 * s, 1.7 * s, 1.7 * s, 6), 200 * s, elipsa(x - 12 * s, y - 4 * s, .3, .3, 6), 310 * s, (.7, .74, .8), 'gola'); lampa(x - 12 * s, y - 4 * s, 310 * s, .5); lampa(x - 12 * s, y - 6 * s, 262 * s, .4)
    def zlota44(x, y, s):
        """Złota 44, żagiel Daniela Libeskinda: jedna krawędź wygina się łukiem ku szczytowi, bryłę tną ukośne załamania"""
        f, g = (.56, STYL['balkon'] if False else STYL['szklo'], .42), (.66, STYL['szklo'], .3); n = 14; W, D = 42 * s, 26 * s; prawa = lambda t: x + W / 2 - W * .86 * t ** 2.6; lewa = lambda t: x - W / 2 + W * .05 * t; przod = lambda t: y - D / 2 + D * .35 * t ** 2
        for k in range(n):
            t0, t1 = k / n, (k + 1) / n; z0, z1 = 192 * s * t0, 192 * s * t1; m0, m1 = lewa(t0) + (prawa(t0) - lewa(t0)) * .42, lewa(t1) + (prawa(t1) - lewa(t1)) * .42
            A0, A1 = [(lewa(t0), przod(t0)), (m0, przod(t0) - 3.4 * s), (m0, y + D / 2), (lewa(t0), y + D / 2)], [(lewa(t1), przod(t1)), (m1, przod(t1) - 3.4 * s), (m1, y + D / 2), (lewa(t1), y + D / 2)]; loft(A0, z0, A1, z1, f, W0=9 * s)
            B0, B1 = [(m0, przod(t0) - 3.4 * s), (prawa(t0), przod(t0) + 5 * s), (prawa(t0), y + D / 2), (m0, y + D / 2)], [(m1, przod(t1) - 3.4 * s), (prawa(t1), przod(t1) + 5 * s), (prawa(t1), y + D / 2), (m1, y + D / 2)]; loft(B0, z0, B1, z1, g, W0=9 * s)
            q('tower', [(prawa(t0) - .5 * s, przod(t0) + 4.7 * s, z0), (prawa(t0) + .5 * s, przod(t0) + 4.7 * s, z0), (prawa(t1) + .5 * s, przod(t1) + 4.7 * s, z1), (prawa(t1) - .5 * s, przod(t1) + 4.7 * s, z1)], (0, -1, 0), (.75, .85, 1, RODZ['neon']), size=(1, 1), dens=0); q('tower', [(m0 - .4 * s, przod(t0) - 3.7 * s, z0), (m0 + .4 * s, przod(t0) - 3.7 * s, z0), (m1 + .4 * s, przod(t1) - 3.7 * s, z1), (m1 - .4 * s, przod(t1) - 3.7 * s, z1)], (0, -1, 0), (.5, .53, .58, 0), size=(1, 1), dens=0)
        bryla(*srodek(x, y - 6 * s, 56 * s, 34 * s), 0, 26 * s, (.6, STYL['biuro'], .6), 'fasada'); lampa(lewa(1) + 2 * s, y, 193 * s, .45)
    def q22(x, y, s):
        """Q22: kryształ ze ściętymi narożnikami, coraz węższy ku górze"""
        f = (.57, STYL['szklo'], .5); w, d = 36 * s, 34 * s; K = lambda c0, c1: [(x - w / 2 + c0, y - d / 2), (x + w / 2 - c1, y - d / 2), (x + w / 2, y - d / 2 + c1 * .9), (x + w / 2, y + d / 2), (x - w / 2, y + d / 2), (x - w / 2, y - d / 2 + c0 * .9)]
        for a, b, z0, z1 in ((K(.1, .1), K(.1, 9 * s), 0, 60 * s), (K(.1, 9 * s), K(13 * s, 9 * s), 60 * s, 118 * s), (K(13 * s, 9 * s), K(15 * s, 17 * s), 118 * s, 155 * s)): loft(a, z0, b, z1, f, W0=18 * s)
        opaska(srodek(x, y, w * .3, d * .9), 155 * s, BIEL_N, .3, 0); maszt(x + 5 * s, y, 155 * s, 40 * s, .3, 0, True)
    def rondo1(x, y, s):
        """Rondo 1: prostopadłościan z wklęsłym narożnikiem i wysuniętą szklaną krawędzią"""
        f = (.55, STYL['biuro'], .55); bryla(*srodek(x - 6 * s, y, 44 * s, 26 * s), 0, 159 * s, f, 'fasada'); P = [(x + 14 * s, y - 15 * s), (x + 20 * s, y - 17 * s), (x + 26 * s, y - 14 * s), (x + 27 * s, y - 4 * s), (x + 27 * s, y + 10 * s), (x + 14 * s, y + 10 * s)]; loft(P, 0, P, 172 * s, (.53, STYL['szklo'], .62)); opaska(srodek(x - 6 * s, y, 44 * s, 26 * s), 159 * s, BIEL_N, .25, .1); maszt(x + 20 * s, y, 172 * s, 22 * s, .25, 1, True)
    def skyliner(x, y, s):
        """Skyliner: zaokrąglone narożniki, pionowe żebra i przeszklona korona"""
        P = zaokr(x, y, 42 * s, 30 * s, 9 * s); loft(P, 0, P, 178 * s, (.6, STYL['szklo'], .5), W0=5 * s); P2 = zaokr(x, y, 38 * s, 26 * s, 8 * s); loft(P2, 178 * s, P2, 186 * s, (.6, STYL['szklo'], 1.0), W0=5 * s); loft(P, 186 * s, P, 195 * s, (.5, STYL['szklo'], .25), W0=5 * s)
        for i in range(0, len(P)):
            p = P[i]
            if p[1] < y + 2: bryla(p[0] - .3, p[0] + .3, p[1] - .5, p[1] + .2, 0, 195 * s, (.4, .42, .46))
        opaska(srodek(x, y, 24 * s, 30 * s), 195 * s, (.6, .85, 1), .25, 0); lampa(x, y - 14 * s, 196 * s, .4)
    def trade_tower(x, y, s):
        """Warsaw Trade Tower: walec wtopiony w prostopadłościan, u góry maszt"""
        P = elipsa(x - 9 * s, y - 2 * s, 15 * s, 15 * s, 20); loft(P, 0, P, 172 * s, (.54, STYL['szklo'], .5), W0=5 * s); bryla(*srodek(x + 10 * s, y + 3 * s, 26 * s, 26 * s), 0, 158 * s, (.7, STYL['biuro'], .55), 'fasada'); P2 = elipsa(x - 9 * s, y - 2 * s, 11 * s, 11 * s, 14); loft(P2, 172 * s, P2, 184 * s, (.54, STYL['szklo'], .95), W0=5 * s); loft(elipsa(x - 9 * s, y - 2 * s, 15.4 * s, 15.4 * s, 20), 172 * s, elipsa(x - 9 * s, y - 2 * s, 15.4 * s, 15.4 * s, 20), 173 * s, (.2, .6, 1), 'neon'); maszt(x - 9 * s, y - 2 * s, 184 * s, 26 * s, .35, 2, True)
    def marriott(x, y, s):
        """hotel Marriott (Centrum LIM): ciemna płyta na szerokim cokole, napis i anteny na dachu"""
        bryla(*srodek(x, y - 4 * s, 80 * s, 40 * s), 0, 22 * s, (.6, STYL['biuro'], .6), 'fasada'); bryla(*srodek(x, y, 62 * s, 24 * s), 22 * s, 138 * s, (.45, STYL['biuro'], .42), 'fasada'); bryla(*srodek(x, y, 63 * s, 25 * s), 138 * s, 143 * s, (.10, .10, .12)); bryla(x - 13 * s, x + 13 * s, y - 12.8 * s, y - 12.5 * s, 139 * s, 142 * s, (1, .05, .05), 'neon'); [maszt(x + k * 9 * s, y, 143 * s, (18 + 9 * (k == 0)) * s, .22, 2, k == 0) for k in (-1, 0, 1)]
    def intercontinental(x, y, s):
        """InterContinental: wieża z wyciętym dołem, oparta na jednej wysokiej nodze"""
        w, d = 40 * s, 30 * s; f = (.65, STYL['blok'], .5); bryla(x - w / 2, x + w / 2, y - d / 2, y + d / 2, 66 * s, 164 * s, f, 'fasada', spod=True); bryla(x + w * .02, x + w / 2, y - d * .1, y + d / 2, 0, 66 * s, f, 'fasada'); bryla(x - w / 2, x - w / 2 + 4.5 * s, y - d / 2, y - d / 2 + 5 * s, 0, 66 * s, (.42, .36, .30)); bryla(*srodek(x, y, w * .7, d * .8), 164 * s, 170 * s, (.6, STYL['szklo'], .95), 'fasada'); opaska(srodek(x, y, w, d), 164 * s, (1, .7, .35), .25, .1)
    def unit(x, y, s):
        """Warsaw Unit: szklany prostopadłościan z falującą elewacją i pionowym światłem"""
        P = [(x - 21 * s, y - 14 * s), (x - 4 * s, y - 15.5 * s), (x + 21 * s, y - 13 * s), (x + 21 * s, y + 14 * s), (x - 21 * s, y + 14 * s)]; loft(P, 0, P, 180 * s, (.62, STYL['szklo'], .5)); loft(P, 180 * s, P, [186 * s, 180.5 * s, 188 * s, 188 * s, 186 * s], (.62, STYL['szklo'], .2)); bryla(x - 4.4 * s, x - 3.6 * s, y - 16 * s, y - 15.3 * s, 0, 181 * s, (.7, .85, 1), 'neon'); maszt(x + 12 * s, y, 188 * s, 14 * s, .3, 0, True)
    def biurowiec(x, y, w, d, h, neon=None):
        b = srodek(x, y, w, d); bryla(*b, 0, h, fasada(R.choice(('biuro', 'szklo')), U(.35, .6)), 'fasada'); dach(b, h); opaska(b, h - .4, neon, .16) if neon else None
    def oxford(x, y, w, d, h, neon=None):
        """bliźniacze biurowce ze Wschodniej Ściany i ronda Dmowskiego: ciemna siatka okien na cokole"""
        bryla(*srodek(x, y - 2, w * 1.5, d * 1.2), 0, h * .14, fasada('biuro', .6), 'fasada'); b = srodek(x, y, w, d); bryla(*b, 0, h, (.44, STYL['biuro'], U(.4, .55)), 'fasada'); bryla(b[0] - .4, b[1] + .4, b[2] - .4, b[3], h, h + 3, (.12, .12, .13)); maszt(x, y, h + 3, U(8, 14), .2, 2, True)
    if pelne: return pelne(dict(locals()))
    # ---------- rozmieszczenie ----------
    HI = [k for k in range(16) if SIGNS[k]['asp'] > 1.5]; hs = 0
    def pas(x0, x1, y0, y1, h0, h1, krok, szyldy=.3, omin=()):
        """rząd zwykłej zabudowy: bloki z wielkiej płyty i biurowce, przodem do -y; omin = przedziały x zajęte przez znane wieżowce"""
        nonlocal hs
        x = x0; k = R.randrange(6); ROD = [blok, biurowiec, blok, oxford, skos, blok]
        while x < x1:
            f = ROD[k % 6]; w, d = (U(22, 34), 13) if f is blok else (U(15, 21), U(13, 17)); h = U(h0, h1) * (.55 if f is blok else 1); y = U(y0, y1)
            if not any(a - w / 2 - 3 < x + w / 2 < b + w / 2 + 3 for a, b in omin):
                f(x + w / 2, y, w, d, h, *(() if f is blok else (R.choice((BIEL_N, ZLO, (.2, .6, 1))) if R.random() < .35 else None,)))
                if f is blok and R.random() < szyldy: szyld(x + w / 2, y - d / 2 + .3, h + 1.2, U(9, 12), HI[(hs * 3 + 1) % len(HI)]); hs += 1
            x += w + krok * U(.4, 1.6); k += R.choice((1, 3))
    # drugi brzeg Narwi na wprost mola: centrum Warszawy z Pałacem Kultury pośrodku
    with ramka(600, 230, 0, -math.pi / 2):
        for f, x, y, s in ((pkin, 30, 120, .74), (zlota44, 128, 96, .72), (intercontinental, 176, 130, .70), (varso, -92, 128, .70), (marriott, -168, 96, .72), (spire, 258, 128, .72), (skyliner, 338, 150, .70), (unit, 392, 120, .70), (rondo1, -246, 120, .70), (q22, -306, 140, .72), (trade_tower, 452, 140, .72)): f(x, y, s)
        pas(-520, 470, 200, 235, 50, 95, 30, 0); pas(-520, -340, 60, 100, 40, 80, 22); pas(-340, 480, 44, 60, 26, 48, 26, .2, omin=((-20, 80),))
    # za rynkiem: Wola i Śródmieście, daleko, żeby prawdziwe dachy i ratusz rządziły
    with ramka(-60, 40, 28, 0):
        for f, x, y, s in ((q22, -150, 250, .66), (skyliner, -88, 270, .66), (spire, -10, 285, .68), (rondo1, 66, 260, .62)): f(x, y, s)
        pas(-260, 80, 190, 215, 40, 70, 24); pas(-240, 60, 330, 360, 60, 95, 30, 0)
    with ramka(-60, 0, 28, math.pi / 2):
        for f, x, y, s in ((trade_tower, -120, 250, .64), (unit, -58, 275, .64), (varso, 40, 290, .62), (zlota44, 118, 255, .62), (marriott, 170, 290, .62)): f(x, y, s)
        pas(-150, 200, 190, 215, 40, 70, 26); pas(-160, 180, 330, 360, 60, 95, 34, 0)
    with ramka(0, -100, 26, math.pi): marriott(40, 270, .6); rondo1(150, 285, .62); pas(-60, 260, 210, 240, 40, 75, 28)
