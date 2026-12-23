// Ruchome i niszczone części miasta: płoty, słupki, znaki, ławki, latarnie, pływająca kładka, ślady opon i wybijane witryny.
import * as pc from 'playcanvas';
import * as S from './shaders.js';
import * as F from './fizyka.js';
const TYP = { plot: { m: .9, gr: .05 }, znak: { m: .8, gr: .06 }, slupek: { m: .7, gr: .06 }, lawka: { m: 2.2, gr: .25 }, kosz: { m: 1.6, gr: .25 }, rower: { m: 1.1, gr: .12 } };
const clamp = (v, a, b) => Math.min(Math.max(v, a), b);

export function ruchome({ dev, info, set, grunt, twarde, huk, iskry }) {
  const D = info.dyn, N = D.length + 2, tex = new pc.Texture(dev, { name: 'dyn', width: N, height: 3, format: pc.PIXELFORMAT_RGBA32F, mipmaps: false, addressU: pc.ADDRESS_CLAMP_TO_EDGE, addressV: pc.ADDRESS_CLAMP_TO_EDGE, minFilter: pc.FILTER_NEAREST, magFilter: pc.FILTER_NEAREST, flipY: false }), T = tex.lock(); let brudna = true;
  const pisz = (r, i, a, b, c, d) => { const k = (r * N + i) * 4; T[k] = a; T[k + 1] = b; T[k + 2] = c; T[k + 3] = d; }; tex.unlock();
  const siatka = new Map(), klucz = (x, z) => Math.floor(x / 8) + ',' + Math.floor(z / 8), O = [], ruch = new Set(), q0 = new pc.Quat(), q1 = new pc.Quat();
  D.forEach((d, i) => { const n = i + 2, a = d.a, b = d.b, lamp = d.t === 'lampa', c = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2], L = Math.hypot(b[0] - a[0], b[2] - a[2]), o = { ...d, n, lamp, c, L, zl: false }; O.push(o);
    if (lamp) { pisz(0, n, a[0], a[1], a[2], 1); pisz(1, n, 0, 0, 0, 0); pisz(2, n, 0, 0, 0, 1); o.kat = new F.Sprezyna(9, .13); o.cel = 0; }
    else { const t = TYP[d.t], gr = t.gr, w = d.w || .1, A = L > .05 ? Math.atan2(-(b[2] - a[2]), b[0] - a[0]) : 0, pol = [Math.max(L / 2, gr), d.h / 2, Math.max(gr, w / 2 * .6)], p0 = [c[0], c[1] + d.h / 2, c[2]]; o.p0 = p0; pisz(0, n, ...p0, 0); pisz(1, n, 0, 0, 0, 1); pisz(2, n, 0, 0, 0, 1); q0.setFromEulerAngles(0, A * 57.29578, 0); const odw = q0.clone().invert();
      const e = { setLocalPosition(p) { pisz(2, n, p.x - p0[0], p.y - p0[1], p.z - p0[2], 1); brudna = true; }, setLocalRotation(q) { q1.mul2(q, odw); pisz(1, n, q1.x, q1.y, q1.z, q1.w); } };
      const r = o.r = new F.Rzecz(e, pc, pol, false, t.m); r.lezy = d.t === 'slupek' || d.t === 'znak' ? [0, 2] : d.t === 'lawka' || d.t === 'kosz' ? null : [2]; r.ustaw(c[0], c[1], c[2], A * 57.29578); r.twarde = twarde; }
    const X = [a[0], b[0], c[0]], Z = [a[2], b[2], c[2]], s = new Set(X.map((x, k) => klucz(x, Z[k]))); for (const k of s) (siatka.get(k) || siatka.set(k, []).get(k)).push(o); });
  const bliskie = (x, z) => { const s = new Set(); for (let i = -1; i < 2; i++) for (let j = -1; j < 2; j++) for (const o of siatka.get((Math.floor(x / 8) + i) + ',' + (Math.floor(z / 8) + j)) || []) s.add(o); return s; };
  // ---- pogięte latarnie: osiem ostatnich gaśnie i miga, ich plama światła na ziemi maleje ----
  const zepsute = [], uLat = new Float32Array(32);
  /** motor kontra ruchome części. Zwraca listę zderzeń: {o, u, nx, nz, stale} */
  function uderz(x, z, hd, vx, vz) { const W = [], f = [Math.sin(hd), -Math.cos(hd)];
    for (const o of bliskie(x, z)) {
      if (o.lamp) { const dx = o.a[0] - x, dz = o.a[2] - z, l = dx * f[0] + dz * f[1], b = -dx * f[1] + dz * f[0]; if (Math.abs(l) > 1.7 || Math.abs(b) > .9) continue; const cl = clamp(l, -.85, 1.12), pr = cl > .45 ? .24 : .60, ex = l - cl, e = Math.hypot(ex, b), R = pr + .13; if (e >= R) continue; let nx = e > .01 ? -(f[0] * ex - f[1] * b) / e : -f[0], nz = e > .01 ? -(f[1] * ex + f[0] * b) / e : -f[1]; W.push({ o, d: R - e, nx, nz, stale: true, u: -(vx * nx + vz * nz) }); continue; }
      if (o.zl) { if (o.r.spi || o.r.v.lengthSq() < 9) { const u = o.r.uderz(x, z, hd, vx, vz); if (u > .4) { ruch.add(o); W.push({ o, u: u * .4, m: o.r.m * .5 }); } } continue; }
      // najbliższy punkt odcinka w układzie motoru
      const a = o.a, b = o.b, F_ = p => { const dx = p[0] - x, dz = p[2] - z; return [dx * f[0] + dz * f[1], -dx * f[1] + dz * f[0]]; }, A = F_(a), B = F_(b); let traf = null; for (let k = 0, n = Math.max(1, Math.ceil(o.L / .15)); k <= n; k++) { const t = k / n, l = A[0] + (B[0] - A[0]) * t, w = A[1] + (B[1] - A[1]) * t, g = o.r.pol[2] + .02, sz = l > .45 ? .22 : .62; if (l < 1.32 + g && l > -1.02 - g && Math.abs(w) < sz + g) { traf = [l, w, t]; break; } } if (!traf) continue;
      const v = Math.hypot(vx, vz); if (v < .25) { W.push({ o, d: .02, nx: -f[0] * Math.sign(traf[0]), nz: -f[1] * Math.sign(traf[0]), stale: true, u: 0 }); continue; }
      const r = o.r, s = Math.sign(traf[1]) || (Math.random() < .5 ? 1 : -1), bx = -f[1] * s, bz = f[0] * s, k = clamp(v / 9, .25, 1.6), l = o.t === 'plot' ? 1 : .8; o.zl = true; ruch.add(o); r.spi = false; r.cisza = 0; r.v.set(vx * .62 * l + bx * (1.2 + v * .26), 1.1 + v * .20, vz * .62 * l + bz * (1.2 + v * .26)); r.w.set(vz * .34 + (Math.random() - .5) * k * 2, (traf[2] - .5) * -7 * k * (o.L > .5 ? 1 : 0) + (Math.random() - .5) * 3 * k, -vx * .34 + (Math.random() - .5) * k * 2); r.p.y += .03; W.push({ o, u: v * r.m, m: r.m, pierwszy: true }); }
    return W; }
  /** uderzenie w latarnię: gnie się od miejsca trafienia, klosz zaczyna migać */
  function zegnij(o, nx, nz, u) { if (u < 1.2) return; const k = clamp(u * .032, .03, .30); if (!o.kier) o.kier = [-nx, -nz]; else { const s = Math.hypot(o.kier[0] - nx * .5, o.kier[1] - nz * .5) || 1; o.kier = [(o.kier[0] - nx * .5) / s, (o.kier[1] - nz * .5) / s]; } o.cel = Math.min(.40, o.cel + k); o.kat.v += u * .16; ruch.add(o); if (!o.zep && u > 2) { o.zep = 1 + Math.random() * 50; zepsute.push(o); if (zepsute.length > 8) { const s = zepsute.shift(); s.zep = 0; pisz(2, s.n, 0, 0, 0, .0); } iskry(o.a[0] + (o.sw ? o.sw[0] - o.a[0] : 0), o.a[1] + o.h - .8, o.a[2] + (o.sw ? o.sw[2] - o.a[2] : 0), 26); } }
  const mig = (o, t) => { const s = o.zep, a = Math.sin(t * 31 + s) * Math.sin(t * 47.3 + s * 2) * Math.sin(t * 5.1 + s * 3), w = Math.sin(t * .9 + s) + Math.sin(t * 2.3 + s * 1.7); return w > 1.15 ? .02 : a > .10 ? 1 : a > -.25 ? .55 : .10; };
  // ---- kładka: pływak na wodzie z obciążeniem i dwa uginające się trapy ----
  const M = { A: new F.Sprezyna(2.6, .10), B: new F.Sprezyna(2.9, .09), C: new F.Sprezyna(3.6, .10), S1: new F.Sprezyna(11, .16), S2: new F.Sprezyna(11, .16), D: new F.Sprezyna(9, .30), y: 209, a: [0, 0, 0, 0], b: [209, 0, 0, 0] };
  const plyw = (x, y) => M.a[0] + M.a[1] * (y - 209) + M.a[2] * (x - 306.5) - M.a[3] * Math.exp(-(((y - M.b[0]) / 2.4) ** 2));
  function kladka(x, y) { if (x < 304.4 || x > 308.6 || y < 194 || y > 224) return 0; if (y > 218) { const t = (224 - y) / 6; return plyw(x, 218) * t - M.b[1] * Math.sin(3.14159 * t); } if (y < 200) { const t = (y - 194) / 6; return plyw(x, 200) * t - M.b[2] * Math.sin(3.14159 * t); } return plyw(x, y); }
  let pop = 0;
  function mosty(dt, t, x, y, v) { const na = x > 304.4 && x < 308.6 && y > 193.6 && y < 224.4, wp = na && y > 199 && y < 219 ? 1 : na ? .5 : 0, a = Math.abs(v);
    if (na && !pop) { M.A.v -= .10 + a * .035; M.B.v += (y > 209 ? -1 : 1) * a * .0035; } pop = na;
    M.A.krok(-.085 * wp + .012 * Math.sin(t * 1.05) + .006 * Math.sin(t * 1.9 + 1), dt); M.B.krok(-.0105 * wp * clamp((y - 209) / 10, -1, 1) + .0012 * Math.sin(t * .8), dt); M.C.krok(-.050 * wp * clamp(x - 306.5, -1.3, 1.3) + .007 * Math.sin(t * 1.3 + 2), dt); M.D.krok(na && y > 200 && y < 218 ? .022 : 0, dt);
    const g1 = na && y > 217.6, g2 = na && y < 200.4, tr = a * .010 * Math.sin(y * 7.5); M.S1.krok(g1 ? (.115 + tr) * Math.sin(3.14159 * clamp((224 - y) / 6, .06, .94)) : 0, dt); M.S2.krok(g2 ? (.115 + tr) * Math.sin(3.14159 * clamp((y - 194) / 6, .06, .94)) : 0, dt);
    if (na) M.y += (y - M.y) * Math.min(1, dt * 14); M.a = [M.A.x, clamp(M.B.x, -.03, .03), clamp(M.C.x, -.12, .12), M.D.x]; M.b = [M.y, clamp(M.S1.x, -.1, .2), clamp(M.S2.x, -.1, .2), 0]; set('uMostA', M.a); set('uMostB', M.b); }
  function krok(dt, t, ziemia) { for (const o of ruch) { if (o.lamp) { const a = o.kat.krok(o.cel, dt); pisz(1, o.n, o.kier[0], 0, o.kier[1], a); brudna = true; if (Math.abs(a - o.cel) < .001 && Math.abs(o.kat.v) < .003) ruch.delete(o); } else { o.r.krok(dt, ziemia); if (o.r.spi) ruch.delete(o); } }
    uLat.fill(0); zepsute.forEach((o, i) => { const m = mig(o, t); pisz(2, o.n, 0, 0, 0, m); const s = o.sw || o.a; uLat.set([s[0], s[2], .06 + .72 * m, 6.5], i * 4); brudna = true; }); set('uLat[0]', uLat);
    if (brudna) { const d = tex.lock(); if (d !== T) d.set(T); tex.unlock(); brudna = false; } }
  function reset() { for (const o of O) { if (o.lamp) { if (o.cel || o.zep) { o.cel = o.zep = 0; o.kier = null; o.kat.zero(); pisz(1, o.n, 0, 0, 0, 0); pisz(2, o.n, 0, 0, 0, 1); } } else if (o.zl) { o.r.reset(); pisz(1, o.n, 0, 0, 0, 1); pisz(2, o.n, 0, 0, 0, 1); o.zl = false; } } zepsute.length = 0; ruch.clear(); brudna = true; }
  set('uDyn', tex); set('uMostA', M.a); set('uMostB', M.b); set('uLat[0]', uLat); return { uderz, zegnij, kladka, mosty, krok, reset, O, M, ruch, zepsute }; }

/** Wstęgi śladów w pierścieniowym buforze: punkt = lewa i prawa krawędź z czasem powstania; gaśnięcie liczy shader. */
export class Slady {
  constructor({ dev, add, parent, mat, layers }, n) { this.n = n; this.i = 0; this.pos = new Float32Array(n * 12); this.uv = new Float32Array(n * 8); this.nr = new Float32Array(n * 12); const idx = []; for (let k = 0; k < n; k++) idx.push(k * 4, k * 4 + 1, k * 4 + 3, k * 4, k * 4 + 3, k * 4 + 2); this.pos.fill(-99); const m = this.m = new pc.Mesh(dev); m.setPositions(this.pos); m.setNormals(this.nr); m.setUvs(0, this.uv); m.setIndices(idx); m.update(); this.e = add(parent, m, mat, layers, false); this.ost = {}; this.brud = false; }
  /** klucz = które koło; punkt (x, y, z) z wektorem w bok i siłą śladu */
  punkt(kl, x, y, z, bx, bz, t, sila, min = .16) { const o = this.ost[kl]; if (!sila) { this.ost[kl] = null; return; } if (o && Math.hypot(x - o.x, z - o.z) < min) return; const c = { x, y, z, bx, bz, t, sila, d: o ? o.d + Math.hypot(x - o.x, z - o.z) : 0 }; if (o && Math.hypot(x - o.x, z - o.z) < 2.5) { const k = this.i = (this.i + 1) % this.n; [o, c].forEach((q, j) => { for (const s of [0, 1]) { const v = k * 4 + j * 2 + s, w = s * 2 - 1; this.pos.set([q.x + q.bx * w, q.y, q.z + q.bz * w], v * 3); this.uv.set([s, q.d], v * 2); this.nr.set([q.t, q.sila, 0], v * 3); } }); this.brud = true; } this.ost[kl] = c; }
  wyslij() { if (!this.brud) return; this.brud = false; this.m.setPositions(this.pos); this.m.setNormals(this.nr); this.m.setUvs(0, this.uv); this.m.update(); }
  czysc() { this.pos.fill(-99); this.ost = {}; this.brud = true; }
}
/** Witryny: znajduje szybę, w którą uderzył motor, i zapamiętuje cztery ostatnio wybite */
export class Witryny {
  constructor(set) { this.szyby = []; this.set = set; this.u = new Float32Array(32); this.w = new Float32Array(32); this.k = 0; set('uStl[0]', this.u); set('uStlW[0]', this.w); }
  dodaj(pos, nr, col, lm, n) { for (let i = 0; i < n; i += 4) { if (col[i * 4 + 3] < 60) continue; const c = [0, 1, 2].map(j => (pos[i * 3 + j] + pos[(i + 1) * 3 + j] + pos[(i + 2) * 3 + j] + pos[(i + 3) * 3 + j]) / 4); this.szyby.push({ c, n: [nr[i * 3], nr[i * 3 + 2]], w: lm[i * 2] / 2, h: lm[i * 2 + 1] / 2 }); } }
  traf(x, y, z, f, u, t) { let b = null, bd = 1.9; for (const s of this.szyby) { const dx = x - s.c[0], dz = z - s.c[2]; if (dx * dx + dz * dz > 16 || Math.abs(s.c[1] - y - 1.4) > 1.6) continue; const d = dx * s.n[0] + dz * s.n[1], l = Math.abs(-dx * s.n[1] + dz * s.n[0]); if (d > -.5 && d < bd && l < s.w + .35 && f[0] * s.n[0] + f[1] * s.n[1] < -.25) { bd = d; b = s; } } if (!b || b.zb) return null; b.zb = true; const k = this.k++ % 8; const st = this.szyby.find(s => s.nr === k && s !== b); if (st) { st.zb = false; st.nr = -1; } b.nr = k; const lx = -(x - b.c[0]) * b.n[1] + (z - b.c[2]) * b.n[0]; this.u.set([b.c[0], b.c[1], b.c[2], b.w], k * 4); this.w.set([b.h, clamp(lx, -b.w, b.w), t % 1000, 1], k * 4); this.set('uStl[0]', this.u); this.set('uStlW[0]', this.w); return b; }
  reset() { for (const s of this.szyby) s.zb = false; this.u.fill(0); this.w.fill(0); this.k = 0; this.set('uStl[0]', this.u); this.set('uStlW[0]', this.w); }
}
