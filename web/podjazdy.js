// Rampy, po których się jeździ (skatepark, odskocznia w szkole), oraz salta w locie. Kształty zgadzają się z tools/sektor_park.py i tools/sektor_szkola_srodek.py.
const cwierc = (x, y, a, w, h, r) => { const X1 = r * Math.sin(Math.acos(1 - h / r)); return { typ: 'cwierc', x, y, a, w, h, X1, L: X1 + 1.2, f: u => u < 0 ? 0 : u < X1 ? r - Math.sqrt(r * r - u * u) : h }; };
const LEJ = { typ: 'lej', x: -121.5, y: 191.4, a: 0, w: 2, h: .5, L: 3.8, f: u => .5 * Math.min(1, u / 1.3, (3.8 - u) / 1.3) }, RURA = { typ: 'rura', x: -121.9, y: 187.3, a: 0, w: .56, h: .37, L: 4.5, f: () => .37 };
const KLIN = { typ: 'klin', x: -111, y: 1579.2, a: Math.PI / 2, w: 2.6, h: 1.15, L: 3.8, X1: 3.8, z: 14.3, f: u => { const t = Math.min(1, Math.max(0, u / 3.8)); return 1.15 * t * t * (1.6 - .6 * t); } };
const RAMPY = [cwierc(-114.6, 189.4, 0, 3.6, 1.75, 2.3), cwierc(-124.6, 189.4, Math.PI, 3, 1.3, 2), LEJ, RURA, KLIN];
for (const r of RAMPY) { r.c = Math.cos(r.a); r.s = Math.sin(r.a); }
const PI2 = Math.PI * 2, clamp = (v, a, b) => Math.min(b, Math.max(a, v));
export function podjazdy({ FIZ, ZAW, teren, wolno }) {
  const lok = (r, x, z) => { const dx = x - r.x, dy = -z - r.y; return [dx * r.c + dy * r.s, -dx * r.s + dy * r.c]; };
  /** podstawa rampy: teren pod jej początkiem, tak jak w generatorze */
  const baza = r => r.b ??= r.z ?? teren(r.x + (r.typ === 'lej' ? 1.9 : r.typ === 'rura' ? 2.3 : 0), -(r.y + (r.typ === 'rura' ? .1 : 0))) + .05;
  const blisko = (x, z) => x > -132 && x < -100 && (z < -183 && z > -197 || z < -1574 && z > -1588);
  function rampa(x, z, m = 0, t = 0) { if (!blisko(x, z)) return null; for (const r of RAMPY) { const [u, v] = lok(r, x, z); if (u >= -m && u <= r.L + t && Math.abs(v) <= r.w / 2 + t * .3) return { r, u, v, h: baza(r) + r.f(u) }; } return null; }
  /** motor wjeżdża na rampę od właściwej strony, więc jej stroma część nie jest dla niego ścianą */
  function ciagla(r, Y) { if (r.typ === 'lej' || r.typ === 'rura') return true; const [u, v] = lok(r, FIZ.x, FIZ.z); return u < r.L + .3 && Math.abs(v) < r.w / 2 + .15 && Y > baza(r) + r.f(Math.min(u, r.X1)) - 1.6; }
  const P = {
    nad(x, z, Y) { const q = rampa(x, z); return q && (q.h <= Y + .6 || ciagla(q.r, Y)) ? q.h : -99; },
    /** undefined: to nie jest rampa; inaczej czy punkt zatrzymuje motor */
    blok(x, z, Y) { const q = rampa(x, z, 1.3, .4); return q ? q.h > Y + .6 && !ciagla(q.r, Y) : undefined; },
    na: (x, z) => rampa(x, z, 1)?.r || null, S: { k: 0, w: 0, wol: 0, n: 0, lot: 0, gaz0: true }, wejscie: 0, ost: null };
  /** wybicie na krawędzi: pęd z podjazdu idzie w górę. Zwraca rampę, z której motor właśnie wyskoczył */
  P.krok = dt => { const q = rampa(FIZ.x, FIZ.z), r = q?.r, o = P.ost; P.ost = q && ZAW.lot < .3 ? { r, u: q.u } : null; if (!r || r.typ === 'lej' || ZAW.lot > .3) { if (!q) P.wejscie = Math.hypot(FIZ.vx, FIZ.vz); if (!(o && !q && o.r.typ === 'klin' && ZAW.lot <= .3)) return null; }
    const R = r || o.r; if (R.typ === 'rura' || R.typ === 'lej') return null; const fx = R.c, fz = -R.s, vu = FIZ.vx * fx + FIZ.vz * fz; P.wejscie = Math.max(P.wejscie * Math.exp(-.5 * dt), Math.hypot(FIZ.vx, FIZ.vz)); const kr = R.typ === 'klin' ? 3.45 : R.X1 * .84; if (vu < 2 || !o || o.r !== R || o.u >= kr || q && q.u < kr) return null;
    const v = P.wejscie, d = R.typ === 'klin'; ZAW.VY = d ? clamp(1.8 + v * .42, 3.4, 6.6) : clamp(2.4 + v * .62, 5, 10.5); const m = d ? .92 : clamp(3.3 / vu, .35, 1); FIZ.vx *= m; FIZ.vz *= m; ZAW.Y = Math.max(ZAW.Y, baza(R) + R.h) + .05; ZAW.lot = .061; ZAW.skok = 1; P.ost = null; return R; };
  /** salto: hamulec w locie kręci do tyłu, świeżo wciśnięty gaz do przodu; po puszczeniu motor sam domyka obrót. Zwraca wynik lądowania */
  P.salto = (dt, ham, gaz, wys) => { const S = P.S; if (!wolno()) { S.k = S.w = S.wol = 0; S.lot = 0; S.gaz0 = true; return null; } const pow = ZAW.lot > .1;
    if (pow) { S.lot += dt; if (!gaz) S.gaz0 = false; const T = (ZAW.VY + Math.sqrt(Math.max(0, ZAW.VY * ZAW.VY + 19.6 * Math.max(0, wys)))) / 9.8, kr = ham ? 1 : gaz && !S.gaz0 ? -1 : 0, mozna = wys > .55 || Math.abs(S.k) > .3; let cel;
      if (kr && mozna && !(T < .30 && Math.abs(S.k - Math.round(S.k / PI2) * PI2) < 1.1)) cel = kr * 7.9; else { const n = S.k / PI2, z = Math.sign(S.k) || 1, m = Math.abs(n) % 1 > .38 ? Math.ceil(Math.abs(n)) : Math.floor(Math.abs(n)); cel = clamp((z * m * PI2 - S.k) * 6, -8.6, 8.6); }
      S.w += (cel - S.w) * (1 - Math.exp(-(Math.abs(cel) > Math.abs(S.w) ? 9 : 14) * dt)); S.k += S.w * dt; S.wol += ((Math.abs(S.w) > 3 && wys > .8 ? 1 : 0) - S.wol) * (1 - Math.exp(-6 * dt)); return null; }
    S.gaz0 = true; S.wol *= Math.exp(-5 * dt); if (!S.lot) { S.k *= Math.exp(-14 * dt); if (Math.abs(S.k) < .004) S.k = 0; S.w = 0; return null; } S.lot = 0; const n = Math.round(S.k / PI2), re = S.k - n * PI2; S.w = 0; if (Math.abs(re) > 1.0) { S.k = 0; return { gleba: true, re }; } S.k = re; return n ? { n, re } : null; };
  P.zeruj = () => { Object.assign(P.S, { k: 0, w: 0, wol: 0, lot: 0, gaz0: true }); P.ost = null; };
  return P; }
export const NAZWY_SALT = (n, a = Math.abs(n)) => (a === 1 ? '' : a === 2 ? 'Podwójny ' : a === 3 ? 'Potrójny ' : a + '× ') + (n > 0 ? a === 1 ? 'Backflip' : 'backflip' : a === 1 ? 'Frontflip' : 'frontflip');
