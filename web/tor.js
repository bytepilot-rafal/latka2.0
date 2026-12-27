// Tor wyścigu biegnie między prawdziwymi latarniami i słupkami: nic nie znika, trasa je omija (tools/trasy.py). Barierki z listwą LED stoją
// na zewnątrz zakrętów i wzdłuż latarni, na które wynosi z łuku albo po przyspieszaczu; odbijają motor z powrotem na jezdnię.
const cl = (v, a, b) => Math.min(Math.max(v, a), b), kat = a => Math.atan2(Math.sin(a), Math.cos(a));
const POL = 4.7, ZAP = .42, LEKKIE = new Set(['smiec', 'owoc', 'worek', 'drobne', 'lampion']); // największa połowa szerokości toru, odstęp barierki od przeszkody, drobiazgi bez znaczenia
/** przekrój barierki: [odległość od lica na zewnątrz, wysokość, barwa]; B beton, L listwa */
const PROFIL = [[0, 0, 0], [.02, .10, 0], [.10, .30, 0], [.13, .62, 1], [.14, .74, 1], [.17, .80, 1], [.23, .80, 1], [.26, .74, 1], [.27, .30, 0], [.36, .10, 0], [.38, 0, 0]];
/** od, do: czy w tym miejscu stoi barierka (żywioły mają ją tylko na lądzie); slupy: nogi bram i łuków */
export function tor(G, MO, P, TR, { slupy = [], nr = '', pola = [] } = {}) {
  const n = TR.n, lad = i => !TR.med || TR.med[i] === 0, A = new Float32Array(n), B = new Float32Array(n), { app, pc } = G, RU = G.RU();
  const miekkie = RU.O.map(d => ({ d, x: d.c[0], z: d.c[2], L: d.L, a: d.a, b: d.b })), S = new Map(), kl = (x, z) => (Math.floor(x / 10) + 500) * 1000 + Math.floor(z / 10) + 500; for (const m of miekkie) (S.get(kl(m.x, m.z)) || S.set(kl(m.x, m.z), []).get(kl(m.x, m.z))).push(m);
  const okolo = (x, z) => { const W = []; for (let i = -1; i < 2; i++) for (let j = -1; j < 2; j++) W.push(...S.get(kl(x + i * 10, z + j * 10)) || []); return W; };
  // wolny pas po obu stronach środka: mury, woda, drzewa i wszystko, co stoi przy drodze (nic nie znika, świat wyścigu jest tym samym światem)
  for (const r of G.RZ || []) if (!r.zb) { const m = { x: r.p.x, z: r.p.z, a: [r.p.x, r.p.y, r.p.z], ro: r.r || .3, d: { t: 'rz' } }; m.b = m.a; (S.get(kl(m.x, m.z)) || S.set(kl(m.x, m.z), []).get(kl(m.x, m.z))).push(m); }
  const BLI = [new Int32Array(n), new Int32Array(n)], SLUP = new Set(['lampa', 'slupek', 'znak', 'szyld', 'lawka', 'brama']); // przy której stronie stoi coś twardego
  for (let i = 0; i < n; i++) { if (!lad(i)) { A[i] = -POL; B[i] = POL; continue; } const c = Math.cos(TR.H[i]), s = Math.sin(TR.H[i]), X = TR.X[i], Z = TR.Z[i], y0 = G.grunt(X, Z);
    const dlugo = zn => { let y = y0; for (let q = .2; q <= 7.6; q += .2) { for (const f of [-.7, 0, .7]) { const x = X + c * q * zn + s * f, z = Z + s * q * zn - c * f; if (G.maska(x, z) || G.twarde(x, z)) return q - .2; } const h = G.grunt(X + c * q * zn, Z + s * q * zn); if (Math.abs(h - y) > .34) return q - .2; y = h; } return 7.6; };
    let a = Math.min(POL, Math.max(dlugo(-1) - .2, .3)), b = Math.min(POL, Math.max(dlugo(1) - .2, .3)); const bok = (q, t, ro) => { if (q > 0) { b = Math.min(b, Math.max(.3, q - ro)); if (q < 4.6 && SLUP.has(t)) BLI[1][i] = Math.max(BLI[1][i], t === 'lampa' ? 2 : 1); } else { a = Math.min(a, Math.max(.3, -q - ro)); if (q > -4.6 && SLUP.has(t)) BLI[0][i] = Math.max(BLI[0][i], t === 'lampa' ? 2 : 1); } };
    for (const m of okolo(X, Z)) if (!LEKKIE.has(m.d.t)) for (const p of [m.a, m.b]) { const dx = p[0] - X, dz = p[2] - Z, f = dx * s - dz * c; if (Math.abs(f) < 1.6 && Math.abs(p[1] - y0) < 2.5) bok(dx * c + dz * s, m.d.t, (m.ro || .1) + .3); }
    for (const [x, z] of slupy) { const dx = x - X, dz = z - Z, f = dx * s - dz * c, q = dx * c + dz * s; if (Math.abs(f) < 3 && Math.abs(q) < 8) bok(q, 'noga', ZAP); }
    A[i] = -a; B[i] = b; }
  // brzegi zmieniają się łagodnie i zawsze do środka
  const kr = .16 * TR.d; for (let p = 0; p < 2; p++) for (let u = 0; u < 2 * n; u++) { const i = TR.i_(p ? 2 * n - u : u), j = TR.i_(i + (p ? 1 : -1)); if (i === j) continue; A[i] = Math.max(A[i], A[j] - kr); B[i] = Math.min(B[i], B[j] + kr); }
  for (let i = 0; i < n; i++) { const k = TR.K[i]; if (k > .02) B[i] = Math.min(B[i], .82 / k); if (k < -.02) A[i] = Math.max(A[i], .82 / k); }
  const w = (Q, s) => { let u = s / TR.d; u = TR.petla ? (u % n + n) % n : cl(u, 0, n - 1.001); const i = Math.floor(u), t = u - i; return Q[i] + (Q[TR.i_(i + 1)] - Q[i]) * t; };
  // ---------- zakręty: [początek, koniec, znak], znak > 0 = w prawo; jeden łuk to jeden wpis, więc wszystkie tablice przy nim pokazują tę samą stronę ----------
  const Kg = new Float32Array(n), LUKI = []; for (let i = 0; i < n; i++) { let q = 0; for (let j = -2; j < 3; j++) q += TR.K[TR.i_(i + j)] / 5; Kg[i] = q; }
  { let i0 = 0; if (TR.petla) while (i0 < n - 1 && Math.abs(Kg[i0]) > .022) i0++; for (let u = 0; u < n; u++) { const i = i0 + u, z = Math.sign(Kg[TR.i_(i)]); if (Math.abs(Kg[TR.i_(i)]) < .026 || !lad(TR.i_(i))) continue; let e = i, kt = 0; while (e - i0 < n && Math.sign(Kg[TR.i_(e)]) === z && Math.abs(Kg[TR.i_(e)]) > .016) { kt += Math.abs(Kg[TR.i_(e)]) * TR.d; e++; } if (kt > .42) LUKI.push([i, e - 1, z, kt]); u += e - i - 1; } }
  for (let u = LUKI.length - 1; u >= 0; u--) { const [a, e, z, kt] = LUKI[u]; if (kt < .9 && LUKI.some(([a2, e2, z2, k2]) => z2 !== z && k2 > kt && Math.min(Math.abs(a2 - e), Math.abs(a - e2)) * TR.d < 14)) LUKI.splice(u, 1); } // drobny odgięty kawałek tuż przy większym zakręcie tylko myli
  // ---------- barierki: długie, na zewnątrz zakrętów i wzdłuż latarni, na które wynosi z łuku albo po przyspieszaczu ----------
  const JEST = [new Uint8Array(n), new Uint8Array(n)], bl = i => { for (let j = 0; j < i - 40; j++) if (Math.abs(TR.X[i] - TR.X[j]) + Math.abs(TR.Z[i] - TR.Z[j]) < 5) return true; return false; };
  const wolno = (j, k) => { if (!TR.petla && (j < 20 || j > n - 20 || bl(j))) return false; const q = TR.i_(j); return lad(q) && (k ? B[q] : -A[q]) >= 1.5; };
  /** od, do w próbkach wokół środka i; kończy się tam, gdzie brakuje miejsca */
  const postaw = (i, k, od, do_) => { if (!wolno(i, k)) return; for (let j = i; j <= i + do_ && wolno(j, k); j++) JEST[k][TR.i_(j)] = 1; for (let j = i; j >= i - od && wolno(j, k); j--) JEST[k][TR.i_(j)] = 1; };
  const m_ = q => Math.round(q / TR.d); for (const [a, e, z] of LUKI) { const k = z > 0 ? 0 : 1, sr = (a + e) >> 1, pol = cl((e - a) / 2 + m_(5), m_(17), m_(26)); postaw(sr, k, pol, pol); }
  const poPolu = i => pola.some(([s]) => { let d = i * TR.d - s; if (TR.petla) d = (d % TR.dl + TR.dl) % TR.dl; return d > 4 && d < 46; });
  for (let i = 0; i < n; i++) for (const k of [0, 1]) if (BLI[k][i] === 2 && BLI[k][TR.i_(i - 1)] !== 2) { let z = 0; for (let j = -m_(14); j <= m_(10); j++) z = Math.max(z, Math.abs(Kg[TR.i_(i + j)])); if (z > .040 || poPolu(i) && z > .008) postaw(i, k, m_(20), m_(12)); }
  // krótkie przerwy znikają, a samotne kikuty też
  const ciagi = (T, v) => { const W = []; let i0 = 0; if (TR.petla) while (i0 < n && T[i0] === v) i0++; for (let u = 0; u < n; u++) { const a = i0 + u; if (T[TR.i_(a)] !== v || !TR.petla && a >= n) continue; let e = a; while (e + 1 - i0 < n && (TR.petla || e + 1 < n) && T[TR.i_(e + 1)] === v) e++; W.push([a, e]); u += e - a; } return W; };
  const ODC = []; for (const k of [0, 1]) { for (const [a, e] of ciagi(JEST[k], 0)) if (e - a < m_(6)) { let ok = true; for (let j = a; j <= e; j++) ok &&= wolno(j, k); if (ok) for (let j = a; j <= e; j++) JEST[k][TR.i_(j)] = 1; } for (const [a, e] of ciagi(JEST[k], 1)) if (e - a < m_(16)) for (let j = a; j <= e; j++) JEST[k][TR.i_(j)] = 0; else ODC.push([a, e, k]); }
  // lico biegnie gładko: najpierw najwęższe miejsce w okolicy, potem średnia, więc nigdy nie wchodzi w przeszkodę
  for (const [a, e, k] of ODC) { const Q = k ? B : A, zn = k ? 1 : -1, v = j => Math.abs(Q[TR.i_(j)]), M1 = [], g_ = m_(5); for (let j = a - g_; j <= e + g_; j++) { let q = 9; for (let u = -g_; u <= g_; u++) q = Math.min(q, v(j + u)); M1.push(q); } for (let j = a; j <= e; j++) { let q = 0; for (let u = -g_; u <= g_; u++) q += M1[cl(j - a + g_ + u, 0, M1.length - 1)]; Q[TR.i_(j)] = zn * Math.min(v(j), q / (2 * g_ + 1)); } }
  // ---------- siatka: ciągły profil wzdłuż trasy, kawałki po 40 m ----------
  const KOL = { b0: [58, 62, 72], cz: [214, 34, 40], bi: [232, 232, 236] }, g = { pos: [], nr: [], col: [], idx: [] }, l = { pos: [], nr: [], col: [], idx: [] }, m = PROFIL.length;
  for (const [a, e, k] of ODC) { const Q = k ? B : A, zn = k ? 1 : -1, dl = (e - a) * TR.d, N = Math.round((e - a) * TR.d * 2.5); let popr = -1, poprL = -1;
    for (let u = 0; u <= N; u++) { const s = a * TR.d + u / N * dl, b = TR.pt(s, w(Q, s)), c = Math.cos(b.hd) * zn, z_ = Math.sin(b.hd) * zn, kon = Math.min(u, N - u) / 2.5, x = cl(kon / 1.1, 0, 1), wy = .22 + .78 * x * x * (3 - 2 * x), pas = Math.floor(u / 2) % 2, y = G.grunt(b.x, b.z) - .05, v0 = g.pos.length / 3;
      for (let p = 0; p < m; p++) { const [d, h, cz] = PROFIL[p], P0 = PROFIL[Math.max(0, p - 1)], P1 = PROFIL[Math.min(m - 1, p + 1)], tx = P1[0] - P0[0], ty = P1[1] - P0[1], L = Math.hypot(tx, ty) || 1, nd = -ty / L, ny = tx / L; g.pos.push(b.x + c * d, y + h * wy, b.z + z_ * d); g.nr.push(c * nd, ny, z_ * nd); g.col.push(...(cz ? pas ? KOL.cz : KOL.bi : KOL.b0), h < .05 ? 120 : h < .2 ? 190 : 255); }
      if (popr >= 0) for (let p = 0; p < m - 1; p++) { const A0 = popr + p, A1 = A0 + 1, B0 = v0 + p, B1 = B0 + 1; if (zn > 0) g.idx.push(A0, A1, B0, A1, B1, B0); else g.idx.push(A0, B0, A1, A1, B0, B1); } popr = v0;
      if (!u || u === N) for (let p = 1; p < m - 1; p++) { if ((zn > 0) === !u) g.idx.push(v0, v0 + p + 1, v0 + p); else g.idx.push(v0, v0 + p, v0 + p + 1); } // zaślepki na końcach
      if (kon < .45) { poprL = -1; continue; } // świecąca listwa na licu i druga, cieńsza, na grzbiecie
      const kl_ = zn < 0 ? [57, 228, 255] : [255, 72, 189], v1 = l.pos.length / 3; for (const [d, h, nx, ny] of [[.094, .455, -1, 0], [.106, .515, -1, 0], [.185, .806, 0, 1], [.215, .806, 0, 1]]) { l.pos.push(b.x + c * d, y + h * wy, b.z + z_ * d); l.nr.push(c * nx, ny, z_ * nx); l.col.push(...kl_, 255); } if (poprL >= 0) for (const p of [0, 2]) { const A0 = poprL + p, A1 = A0 + 1, B0 = v1 + p, B1 = B0 + 1; if (zn > 0) l.idx.push(A0, A1, B0, A1, B1, B0); else l.idx.push(A0, B0, A1, A1, B0, B1); } poprL = v1; } }
  const T_ = q => ({ pos: Float32Array.from(q.pos), nr: Float32Array.from(q.nr), col: Uint8Array.from(q.col), idx: Uint16Array.from(q.idx) }), siatki = g.idx.length ? [[{ m: 'leather', d: T_(g) }, { m: 'glow', d: T_(l) }]] : [];
  const E = new pc.Entity('tor'); app.root.addChild(E); siatki.forEach((s, i) => { const naz = 'tor' + nr + i; MO.wiele({ [naz]: s }, naz, [[0, 0, 0, 0]], { rodzic: E }); }); E.enabled = false;
  // ---------- zderzenie: cztery rogi pojazdu nie wychodzą poza lico barierki ----------
  const r_ = {};
  /** F: x, z, hd, vx, vz; rogi: [przód, bok]; oddaje siłę uderzenia i stronę */
  function odbij(F, s0, rogi, dt, r = .24) { let mx = 0, str = 0, nx = 0, nz = 0, th = 0, sty = null; const f = [Math.sin(F.hd), -Math.cos(F.hd)];
    for (const [a, b] of rogi) { const x = F.x + f[0] * a - f[1] * b, z = F.z + f[1] * a + f[0] * b, p = TR.rzut(x, z, s0, 24, 24, r_), i = p.i; if (!lad(i) || p.od > 14) continue; const L = w(A, p.s), R = w(B, p.s), k = p.q < L ? 0 : p.q > R ? 1 : -1; if (k < 0 || !JEST[k][i]) continue; const g = k ? p.q - R : L - p.q; if (g > mx && g < .9) { mx = g; str = k ? 1 : -1; const q1 = (w(k ? B : A, p.s + 1) - w(k ? B : A, p.s - 1)) / 2, hd = p.hd + Math.atan(q1); th = hd; nx = -Math.cos(hd) * str; nz = -Math.sin(hd) * str; sty = [x, z, a]; } }
    if (!mx) return null; F.x += nx * mx; F.z += nz * mx; const u = -(F.vx * nx + F.vz * nz); if (u > 0) { F.vx += nx * u * (1 + r); F.vz += nz * u * (1 + r); 
      // zderzenie niemal na wprost nie zatrzymuje w miejscu: część pędu idzie dalej wzdłuż toru
      const tx = Math.sin(th), tz = -Math.cos(th), vt = F.vx * tx + F.vz * tz, ch = Math.hypot(u, vt) * .58; if (vt > -u * .35 && vt < ch) { F.vx += tx * (ch - vt); F.vz += tz * (ch - vt); } else { const t = Math.exp(-u * .010); F.vx *= t; F.vz *= t; } }
    // motor ustawia się wzdłuż barierki, zamiast wbijać się w nią przodem
    const v = Math.hypot(F.vx, F.vz), d = kat(th - F.hd); if (Math.abs(d) < 1.9) { const do_ = Math.sin(d) * -str > 0 ? 1 : .25; F.hd += cl(d, -.9, .9) * Math.min(1, (u * .055 + dt * (4 + v * .2)) * do_); } return { u: Math.max(0, u), x: sty[0], z: sty[1], nx, nz, str }; }
  return { A, B, E, LUKI, odbij, widoczny: on => { E.enabled = on; }, JEST, ODC, sz: (s, k) => w(k ? B : A, s), K: { A: Float32Array.from(A, v => Math.min(v + 1, -.1)), B: Float32Array.from(B, v => Math.max(v - 1, .1)) } };
}
