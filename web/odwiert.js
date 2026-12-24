// Budowa odwiertu geotermalnego: wiertnica pracuje (głowica schodzi, żerdź się obraca, węże idą za głowicą), ludzie przy robocie, para znad ciepłej płuczki.
export const MODELE = ['wiert', 'koparka', 'rob1', 'rob2', 'rob3'];
const DOL = 2.75, GORA = 10.9, CYKL = 74, WAZ = 7.18, SUMA = 6.3;      // skrajne położenia głowicy, czas jednej żerdzi, punkt mocowania i długość pętli węży
const gl = k => { k = Math.min(1, Math.max(0, k)); return k * k * (3 - 2 * k); };
/** wysokość głowicy i prędkość żerdzi: wiercenie w dół, przerwa na dokręcenie, szybki powrót */
export function praca(t) { const c = t % CYKL; if (c < 50) { const k = c / 50; return [GORA + (DOL - GORA) * (k + .010 * Math.sin(k * 44)), 6.1 * gl(c / 1.5) * gl((50.5 - c) / 1.5)]; } if (c < 56) return [DOL, 0]; if (c < 68) return [DOL + (GORA - DOL) * gl((c - 56) / 12), 0]; return [GORA, c > 71 ? 1.4 : 0]; }
export function odwiert({ ZY, Z, info, obiekty, swiatlo, DN, touch }) {
  const W = obiekty.find(o => o.t === 'wiert'), C = W.cz, mi = k => C[k]?.render.meshInstances[0], p = W.p, B = info, L = obiekty.filter(o => o.t.startsWith('rob')), OD = { W, obr: 0, d: 1e9 }; let kat = 0, nr = 0;
  const swiec = (m, x, y, z) => { if (!m) return; const s = swiatlo(x, y, z); m.setParameter('uE', s.E); m.setParameter('uK', s.K); m.setParameter('uD', s.D); };
  for (const o of obiekty) { o.ust('uAuto', -2); o.ust('uKol', [1, 1, 1]); o.ust('uKol2', [1, 1, 1]); o.zas = o.t === 'wiert' ? 1400 : o.t === 'koparka' ? touch ? 120 : 260 : touch ? 90 : 170; }
  // każda część wiertnicy bierze światło z miejsca, w którym jest: maszt z góry, kabina z dołu
  swiec(mi('b'), p[0], p[1] + 1.6, p[2] + 1); for (const [k, h] of [['maszt', 5], ['lin', 5], ['zer', 2.5], ['ha', 4], ['hb', 4], ['hc', 4]]) swiec(mi(k), B.x + 1.2, p[1] + h, B.z + .9);
  if (ZY.para) { const k = [.36, .39, .43]; ZY.para([[B.x - 10.6, B.z + .2, p[1] + 1.2], [B.x - 14.4, B.z, p[1] + 1.2], [B.x - 13.2, B.z - 10.6, p[1] - .9], [B.x + .2, B.z - 2.0, p[1] - .9]], k); }
  /** twarde bryły modeli: rama i kabina, podpory, koparka, ludzie */
  OD.przeszkody = () => { const P = (x0, x1, z0, z1) => { for (let x = x0; x < x1; x += .2) for (let z = z0; z < z1; z += .2) Z.bit(x, z, 1); }; P(B.x - 1.3, B.x + 1.3, B.z - 1.7, B.z + 10.4); for (const s of [-1, 1]) for (const d of [1.17, 7.93]) P(B.x + s * 1.47 - .4, B.x + s * 1.47 + .4, B.z + d - .4, B.z + d + .4); P(B.x + 1.2, B.x + 1.8, B.z - .9, B.z + .1); for (const o of obiekty) if (o !== W) { const r = o.t === 'koparka' ? 1.25 : .3; for (let a = -r; a <= r; a += .2) for (let b = -r; b <= r; b += .2) if (a * a + b * b <= r * r * 1.3) Z.bit(o.p[0] + a, o.p[2] + b, 1); } };
  OD.przeszkody();
  OD.krok = (dt, t, kam) => { const d = OD.d = Math.hypot(kam.x - B.x, kam.y - p[1] - 4, kam.z - B.z); if (d > 1400) return; const [h, v] = praca(t); OD.obr += (v - OD.obr) * Math.min(1, dt * 2); kat = (kat + OD.obr * dt) % 6.2832;
    const x = z => z.getLocalPosition(), zh = h + .5, zb = (WAZ + zh - SUMA) / 2, wy = (e, y, s) => { if (!e) return; const q = x(e); e.setLocalPosition(q.x, y, q.z); if (s) e.setLocalScale(1, s, 1); };
    wy(C.glow, h); wy(C.zer, h); C.zer?.setLocalEulerAngles(0, kat * 57.3, 0); wy(C.ha, WAZ, WAZ - zb); wy(C.hb, zh, zh - zb); wy(C.hc, zb);
    if (nr++ % 20 === 0) { swiec(mi('glow'), B.x + .9, p[1] + h, B.z - .7); mi('lam')?.setParameter('uSw', DN.on ? .5 : 7); }
    for (const [i, o] of L.entries()) { const a = Math.sin(t * (1.1 + i * .23) + i * 2), b = Math.sin(t * .37 + i * 1.7); o.e.setLocalEulerAngles(a * .5, (o.a + b * .07) * 57.3, b * .8); } };
  return OD; }
