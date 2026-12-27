// Tor wyścigu: gładkie barierki z listwą LED po obu stronach trasy. Odbijają motor z powrotem na jezdnię, a wszystko, co stoi między nimi
// (latarnie, słupki, ławki, znaki), na czas wyścigu znika. Poza wyścigami miasto wygląda jak zawsze.
const cl = (v, a, b) => Math.min(Math.max(v, a), b), kat = a => Math.atan2(Math.sin(a), Math.cos(a));
const POL = 4.7, MIN = 3.15, ZAP = .42; // docelowa i najmniejsza połowa szerokości toru, odstęp barierki od przeszkody
/** przekrój barierki: [odległość od lica na zewnątrz, wysokość, barwa]; B beton, L listwa */
const PROFIL = [[0, 0, 0], [.02, .10, 0], [.10, .30, 0], [.13, .62, 1], [.14, .74, 1], [.17, .80, 1], [.23, .80, 1], [.26, .74, 1], [.27, .30, 0], [.36, .10, 0], [.38, 0, 0]];
/** od, do: czy w tym miejscu stoi barierka (żywioły mają ją tylko na lądzie); slupy: nogi bram i łuków */
export function tor(G, MO, P, TR, { slupy = [], nr = '' } = {}) {
  const n = TR.n, NIE = new Uint8Array(n), lad = i => (!TR.med || TR.med[i] === 0) && !NIE[i], A = new Float32Array(n), B = new Float32Array(n), o = {}, { app, pc } = G, RU = G.RU(), chowaj = new Set();
  const miekkie = RU.O.map(d => ({ d, x: d.c[0], z: d.c[2], L: d.L, a: d.a, b: d.b })), S = new Map(), kl = (x, z) => (Math.floor(x / 10) + 500) * 1000 + Math.floor(z / 10) + 500; for (const m of miekkie) (S.get(kl(m.x, m.z)) || S.set(kl(m.x, m.z), []).get(kl(m.x, m.z))).push(m);
  const okolo = (x, z) => { const W = []; for (let i = -1; i < 2; i++) for (let j = -1; j < 2; j++) W.push(...S.get(kl(x + i * 10, z + j * 10)) || []); return W; };
  // słupek płotu albo znaku ma też swój ślad w siatce przeszkód; skoro słupek znika, jego ślad nie może zostać niewidzialną przeszkodą
  const sl2 = new Map(), k4 = (x, z) => Math.floor(x * 4) * 65536 + Math.floor(z * 4); for (const m of miekkie) for (const p of m.L < .05 ? [m.a] : [m.a, m.b]) for (let i = -2; i < 3; i++) for (let j = -2; j < 3; j++) if (Math.hypot(i, j) < 2.3) { const k = k4(p[0] + i * .25, p[2] + j * .25); (sl2.get(k) || sl2.set(k, []).get(k)).push(m.d); }
  const zajete = (x, z) => G.maska(x, z) || G.twarde(x, z) && !sl2.has(k4(x, z));
  // najszerszy wolny pas: mury, woda i drzewa są nie do ruszenia, latarnie i słupki poza środkiem tylko go zwężają
  for (let i = 0; i < n; i++) { if (!lad(i)) { A[i] = -POL; B[i] = POL; continue; } const c = Math.cos(TR.H[i]), s = Math.sin(TR.H[i]), X = TR.X[i], Z = TR.Z[i], y0 = G.grunt(X, Z);
    const dlugo = zn => { let y = y0; for (let q = .2; q <= 7.6; q += .2) { for (const f of [-.7, 0, .7]) { const x = X + c * q * zn + s * f, z = Z + s * q * zn - c * f; if (zajete(x, z)) return q - .2; } const h = G.grunt(X + c * q * zn, Z + s * q * zn); if (Math.abs(h - y) > .34) return q - .2; y = h; } return 7.6; };
    const zapas = v => Math.max(Math.min(v, 2.6), v - .4); let a = zapas(dlugo(-1)), b = zapas(dlugo(1)); for (const m of okolo(X, Z)) for (const p of [m.a, m.b]) { const dx = p[0] - X, dz = p[2] - Z, f = dx * s - dz * c, q = dx * c + dz * s; if (Math.abs(f) > 1.6 || Math.abs(p[1] - y0) > 2.5) continue; if (q > MIN + ZAP) b = Math.min(b, q - ZAP); else if (q < -MIN - ZAP) a = Math.min(a, -q - ZAP); }
    for (const [x, z] of slupy) { const dx = x - X, dz = z - Z, f = dx * s - dz * c, q = dx * c + dz * s; if (Math.abs(f) < 3 && Math.abs(q) < 8) { if (q > 0) b = Math.min(b, q - ZAP); else a = Math.min(a, -q - ZAP); } }
    if (a + b < 3.9) { NIE[i] = 1; A[i] = -POL; B[i] = POL; continue; } // kładka i zjazd do wody zostają bez barierek
    if (a < MIN) b = Math.min(b, POL + MIN - a); else b = Math.min(b, POL); if (b < MIN) a = Math.min(a, POL + MIN - b); else a = Math.min(a, POL); A[i] = -Math.max(a, .3); B[i] = Math.max(b, .3); }
  // dwa odcinki biegnące tym samym kawałkiem ulicy (start i meta) dzielą jedne barierki
  const WSP = new Int32Array(n).fill(-1); if (!TR.petla) for (let i = 0; i < n; i++) { if (!lad(i)) continue; for (let j = 0; j < i - 40; j++) if (lad(j) && Math.abs(TR.X[i] - TR.X[j]) + Math.abs(TR.Z[i] - TR.Z[j]) < 3 && Math.abs(kat(TR.H[i] - TR.H[j])) < .5) { const d = (TR.X[j] - TR.X[i]) * Math.cos(TR.H[i]) + (TR.Z[j] - TR.Z[i]) * Math.sin(TR.H[i]); if (WSP[i] < 0 || Math.hypot(TR.X[j] - TR.X[i], TR.Z[j] - TR.Z[i]) < 1.2) WSP[i] = j; const a = Math.max(A[i], A[j] + d), b = Math.min(B[i], B[j] + d); A[i] = a; B[i] = b; A[j] = a - d; B[j] = b - d; } }
  // brzegi zmieniają się łagodnie i zawsze do środka, a potem są wygładzone
  const kr = .16 * TR.d; for (let p = 0; p < 2; p++) for (let u = 0; u < 2 * n; u++) { const i = TR.i_(p ? 2 * n - u : u), j = TR.i_(i + (p ? 1 : -1)); if (i === j) continue; A[i] = Math.max(A[i], A[j] - kr); B[i] = Math.min(B[i], B[j] + kr); }
  for (let r = 0; r < 3; r++) for (const [Q, zn] of [[A, -1], [B, 1]]) { const k = Float32Array.from(Q); for (let i = 0; i < n; i++) { const m = (k[TR.i_(i - 1)] + 2 * k[i] + k[TR.i_(i + 1)]) / 4; Q[i] = zn > 0 ? Math.min(k[i], m) : Math.max(k[i], m); } }
  // w ostrym łuku wewnętrzny brzeg nie może przejść przez środek krzywizny
  for (let i = 0; i < n; i++) { const k = TR.K[i]; if (k > .02) B[i] = Math.min(B[i], .82 / k); if (k < -.02) A[i] = Math.max(A[i], .82 / k); }
  const w = (Q, s) => { let u = s / TR.d; u = TR.petla ? (u % n + n) % n : cl(u, 0, n - 1.001); const i = Math.floor(u), t = u - i; return Q[i] + (Q[TR.i_(i + 1)] - Q[i]) * t; };
  // co znika na czas wyścigu
  const naTorze = (x, z, r, m = .5) => { const p = TR.rzut(x, z, undefined, 0, 0, o), i = p.i; return lad(i) && Math.abs(p.od - Math.abs(p.q)) < 2.2 && p.q > A[i] - m - r && p.q < B[i] + m + r; };
  for (const m of miekkie) if ([m.a, m.b, m.d.c].some(p => naTorze(p[0], p[2], .1) && Math.abs(p[1] - TR.Y[o.i]) < 2.6)) chowaj.add(m.d);
  // to, co należy do tej samej ławki, płotu albo straganu, znika razem
  for (const d of [...chowaj]) if (d.g && d.t !== 'plot') for (const q of RU.O) if (q.g === d.g) chowaj.add(q);
  const puste = new Set(); for (const [k, L] of sl2) if (L.some(d => chowaj.has(d))) puste.add(k);
  // ---------- siatka: ciągły profil wzdłuż trasy, kawałki po 40 m ----------
  const KOL = { b0: [58, 62, 72], b1: [92, 97, 110], cz: [214, 34, 40], bi: [232, 232, 236] }, siatki = [], KAW = 20, y_ = (x, z) => Math.max(G.grunt(x, z), TR.med ? 0 : -9);
  const wolny = (x, z, i) => { for (let j = 0; j < n; j++) { let d = Math.abs(j - i); if (TR.petla) d = Math.min(d, n - d); if (d < 9 || !lad(j) || Math.abs(kat(TR.H[j] - TR.H[i])) < .5 && Math.hypot(TR.X[j] - TR.X[i], TR.Z[j] - TR.Z[i]) < 4) continue; const dx = x - TR.X[j], dz = z - TR.Z[j]; if (Math.abs(dx) + Math.abs(dz) > 12) continue; const c = Math.cos(TR.H[j]), s = Math.sin(TR.H[j]), q = dx * c + dz * s, f = dx * s - dz * c; if (Math.abs(f) < 1.6 && q > A[j] - .2 && q < B[j] + .2) return false; } return true; }, JEST = [new Uint8Array(n), new Uint8Array(n)];
  for (let i = 0; i < n; i++) for (const [k, Q] of [[0, A], [1, B]]) { const c = Math.cos(TR.H[i]), s = Math.sin(TR.H[i]); JEST[k][i] = lad(i) && wolny(TR.X[i] + c * Q[i], TR.Z[i] + s * Q[i], i) ? 1 : 0; }
  for (const [k, Q, zn] of [[0, A, -1], [1, B, 1]]) for (let a = 0; a < n - (TR.petla ? 0 : 1); a += KAW) { const g = { pos: [], nr: [], col: [], idx: [] }, l = { pos: [], nr: [], col: [], idx: [] }; let popr = -1, poprL = -1; const m = PROFIL.length, e = Math.min(n - (TR.petla ? 0 : 1), a + KAW), DZ = 2;
    for (let u = a * DZ; u <= e * DZ; u++) { const s = u / DZ * TR.d, i = TR.i_(Math.floor(u / DZ)), j = TR.i_(i + (u % DZ ? 1 : 0)); if (!JEST[k][i] || !JEST[k][j] || WSP[i] >= 0 && WSP[j] >= 0) { popr = poprL = -1; continue; } const q0 = w(Q, s), b = TR.pt(s, q0), c = Math.cos(b.hd) * zn, z_ = Math.sin(b.hd) * zn, q1 = (w(Q, s + 1) - w(Q, s - 1)) / 2, k1 = Math.abs(TR.pt(s, 0).k), zakr = Math.max(k1, Math.abs(TR.pt(s + 6).k), Math.abs(TR.pt(s - 6).k)) > .035, pas = Math.floor(u / 2) % 2, y = y_(b.x, b.z) - .05; void q1;
      for (const [dlu, wezel] of [[u, 0]]) { void dlu; void wezel; const v0 = g.pos.length / 3; for (let p = 0; p < m; p++) { const [d, h, cz] = PROFIL[p], P0 = PROFIL[Math.max(0, p - 1)], P1 = PROFIL[Math.min(m - 1, p + 1)], tx = P1[0] - P0[0], ty = P1[1] - P0[1], L = Math.hypot(tx, ty) || 1, nd = -ty / L, ny = tx / L, kol = cz ? zakr ? pas ? KOL.cz : KOL.bi : KOL.b1 : KOL.b0, ao = h < .05 ? 120 : h < .2 ? 190 : 255; g.pos.push(b.x + c * d, y + h, b.z + z_ * d); g.nr.push(c * nd, ny, z_ * nd); g.col.push(...kol, ao); }
        if (popr >= 0) for (let p = 0; p < m - 1; p++) { const A0 = popr + p, A1 = popr + p + 1, B0 = v0 + p, B1 = v0 + p + 1; if (zn > 0) g.idx.push(A0, A1, B0, A1, B1, B0); else g.idx.push(A0, B0, A1, A1, B0, B1); } popr = v0; }
      // świecąca listwa na licu i druga, cieńsza, na grzbiecie
      const kl_ = zn < 0 ? [57, 228, 255] : [255, 72, 189], v1 = l.pos.length / 3; for (const [d, h, nx, ny] of [[.094, .455, -1, 0], [.106, .515, -1, 0], [.185, .806, 0, 1], [.215, .806, 0, 1]]) { l.pos.push(b.x + c * d, y + h, b.z + z_ * d); l.nr.push(c * nx, ny, z_ * nx); l.col.push(...kl_, 255); } if (poprL >= 0) for (const p of [0, 2]) { const A0 = poprL + p, A1 = A0 + 1, B0 = v1 + p, B1 = B0 + 1; if (zn > 0) l.idx.push(A0, A1, B0, A1, B1, B0); else l.idx.push(A0, B0, A1, A1, B0, B1); } poprL = v1; }
    const T_ = q => ({ pos: Float32Array.from(q.pos), nr: Float32Array.from(q.nr), col: Uint8Array.from(q.col), idx: Uint16Array.from(q.idx) }); if (g.idx.length) siatki.push([{ m: 'leather', d: T_(g) }, { m: 'glow', d: T_(l) }]); }
  const E = new pc.Entity('tor'); app.root.addChild(E); siatki.forEach((s, i) => { const naz = 'tor' + nr + i; MO.wiele({ [naz]: s }, naz, [[0, 0, 0, 0]], { rodzic: E }); }); E.enabled = false;
  // ---------- zderzenie: cztery rogi pojazdu nie wychodzą poza lico barierki ----------
  const r_ = {};
  /** F: x, z, hd, vx, vz; rogi: [przód, bok]; oddaje siłę uderzenia i stronę */
  function odbij(F, s0, rogi, dt, r = .24) { let mx = 0, str = 0, nx = 0, nz = 0, th = 0, sty = null; const f = [Math.sin(F.hd), -Math.cos(F.hd)];
    for (const [a, b] of rogi) { const x = F.x + f[0] * a - f[1] * b, z = F.z + f[1] * a + f[0] * b, p = TR.rzut(x, z, s0, 24, 24, r_), i = p.i; if (!lad(i) || p.od > 14) continue; const L = w(A, p.s), R = w(B, p.s), k = p.q < L ? 0 : p.q > R ? 1 : -1; if (k < 0 || !JEST[k][i]) continue; const g = k ? p.q - R : L - p.q; if (g > mx) { mx = g; str = k ? 1 : -1; const q1 = (w(k ? B : A, p.s + 1) - w(k ? B : A, p.s - 1)) / 2, hd = p.hd + Math.atan(q1); th = hd; nx = -Math.cos(hd) * str; nz = -Math.sin(hd) * str; sty = [x, z, a]; } }
    if (!mx) return null; F.x += nx * mx; F.z += nz * mx; const u = -(F.vx * nx + F.vz * nz); if (u > 0) { F.vx += nx * u * (1 + r); F.vz += nz * u * (1 + r); 
      // zderzenie niemal na wprost nie zatrzymuje w miejscu: część pędu idzie dalej wzdłuż toru
      const tx = Math.sin(th), tz = -Math.cos(th), vt = F.vx * tx + F.vz * tz, ch = Math.hypot(u, vt) * .58; if (vt > -u * .35 && vt < ch) { F.vx += tx * (ch - vt); F.vz += tz * (ch - vt); } else { const t = Math.exp(-u * .010); F.vx *= t; F.vz *= t; } }
    // motor ustawia się wzdłuż barierki, zamiast wbijać się w nią przodem
    const v = Math.hypot(F.vx, F.vz), d = kat(th - F.hd); if (Math.abs(d) < 1.9) { const do_ = Math.sin(d) * -str > 0 ? 1 : .25; F.hd += cl(d, -.9, .9) * Math.min(1, (u * .055 + dt * (4 + v * .2)) * do_); } return { u: Math.max(0, u), x: sty[0], z: sty[1], nx, nz, str }; }
  let rze = []; const widoczny = on => { E.enabled = on; RU.schowaj(chowaj, on); if (on) { rze = (G.RZ || []).filter(r => !r.zb && naTorze(r.p.x, r.p.z, r.r || .3)); for (const r of rze) { r.zb = r.spi = true; r.e.setLocalPosition(new pc.Vec3(r.p.x, r.p.y - 400, r.p.z)); } } else { for (const r of rze) { r.zb = false; r.reset(); } rze = []; } };
  return { A, B, E, pusto: (x, z) => puste.has(k4(x, z)), odbij, widoczny, chowaj, JEST, sz: (s, k) => w(k ? B : A, s), K: { A: Float32Array.from(A, v => Math.min(v + 1, -.1)), B: Float32Array.from(B, v => Math.max(v - 1, .1)) } };
}
