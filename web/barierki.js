// Drewniane poręcze kładek: pękają pod motorem wzdłuż słojów i zostają połamane aż do ponownego wczytania strony.
// Belki wyjmuje z płotów tools/barierki.py: [pierwszy czworokąt, ile, rodzaj (0 poręcz, 1 słupek), a, b, szerokość, wysokość].
const ZLAM = new Map();      // sektor -> numery połamanych belek; przeżywa zwolnienie sektora z pamięci
export function barierki(nazwa, B, m, idx) {
  const Z = ZLAM.get(nazwa) || ZLAM.set(nazwa, new Set()).get(nazwa); let x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9; for (const b of B) for (const k of [3, 6]) { x0 = Math.min(x0, b[k]); x1 = Math.max(x1, b[k]); z0 = Math.min(z0, b[k + 2]); z1 = Math.max(z1, b[k + 2]); }
  const zniknij = i => idx.fill(B[i][0] * 4, B[i][0] * 6, (B[i][0] + B[i][1]) * 6); for (const i of Z) zniknij(i);
  const blis = (x, z, b, r) => Math.hypot(b[3] - x, b[5] - z) < r || Math.hypot(b[6] - x, b[8] - z) < r, O = { B, get zlamane() { return Z.size; } };
  /** motor w (x, z) skierowany wzdłuż f; zwraca belki, które właśnie pękły: { a, b, w, h, typ, tr, sama } (sama: nie trafiona, tylko straciła oparcie) */
  O.uderz = (x, z, y, f, v) => { if (x < x0 - 2 || x > x1 + 2 || z < z0 - 2 || z > z1 + 2 || Math.abs(v) < .35) return null; const T = new Map();
    for (let i = 0; i < B.length; i++) { if (Z.has(i)) continue; const b = B[i], ax = b[3] - x, az = b[5] - z, dx = b[6] - b[3], dz = b[8] - b[5]; if (Math.min(Math.hypot(ax, az), Math.hypot(ax + dx, az + dz)) > 4) continue; const gora = Math.max(b[4], b[7]), dol = Math.min(b[4], b[7]); if (gora < y - .15 || dol > y + 1.5) continue; const n = Math.max(1, Math.ceil(Math.hypot(dx, dz) / .12)); let s = 0, ile = 0; for (let k = 0; k <= n; k++) { const p = ax + dx * k / n, q = az + dz * k / n, l = p * f[0] + q * f[1], o = -p * f[1] + q * f[0]; if (l > -1.05 && l < 1.36 && Math.abs(o) < (l > .45 ? .30 : .64)) { s += k / n; ile++; } } if (ile) T.set(i, { tr: s / ile, sama: false }); }
    if (!T.size) return null;
    // cała rozpiętość pęka razem, a poręcze złamanego słupka tracą oparcie
    for (const i of [...T.keys()]) { const b = B[i]; if (b[2] === 0) { const { tr } = T.get(i); B.forEach((c, j) => { if (c[2] === 0 && !Z.has(j) && !T.has(j) && Math.hypot(c[3] - b[3], c[5] - b[5]) < .3 && Math.hypot(c[6] - b[6], c[8] - b[8]) < .3) T.set(j, { tr, sama: false }); }); } }
    for (const i of [...T.keys()]) { const b = B[i]; if (b[2] !== 0) B.forEach((c, j) => { if (!Z.has(j) && !T.has(j) && (c[2] === 0 ? blis(b[3], b[5], c, .28) : Math.hypot(c[3] - b[3], c[5] - b[5]) < .30)) T.set(j, { tr: .5, sama: true }); }); }
    const W = []; for (const [i, q] of T) { Z.add(i); zniknij(i); const b = B[i]; W.push({ a: b.slice(3, 6), b: b.slice(6, 9), w: b[9], h: b[10], typ: b[2], ...q }); } m.setIndices(idx); m.update(); return W; };
  return O; }
