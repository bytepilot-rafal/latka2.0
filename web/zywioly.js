// Trzy żywioły: wyposażenie wody i nieba do wyścigu z przemianami. Bramki z boi na Zalewie, świetlna rampa z bramą LOT, pierścienie między wieżowcami,
// brama WODA na końcu lotu, skrzydła skuterów rywalek. Pilnuje też, kiedy Łatka ma wystartować i kiedy siąść na wodzie.
const cl = (v, a, b) => Math.min(Math.max(v, a), b), los = Math.random;
import { swiatelka } from './swiatelka.js';
export const ZYWIOLY = ['Ląd', 'Woda', 'Powietrze'];
/** odległości, w których zmienia się żywioł */
export const granice = TR => { const L = []; for (let i = 1; i < TR.n; i++) if (TR.med[i] !== TR.med[i - 1]) L.push(i * TR.d); return L; };
export function zywioly(G, T, { TR, P, LAT, rywale }) {
  const { app, pc, FIZ, ZY } = G, MO = T.MO, E = new pc.Entity('zywioly'), [sP, sW, sK, sL] = granice(TR), M = { E, sP, sW, sK, sL, pier: [], bramki: [], stop: [] }, o = {}; app.root.addChild(E); let t = 0;
  const KOL = [[.05, .85, 1], [1, .10, .60], [1, .62, .08]];
  // Zalew: pary boi, między którymi rośnie prędkość; idą zakosami
  let nr = 0; const BO = [[], []]; for (let s = sP + 46; s < sW - 60; s += 62) { const q = 3.4 * Math.sin(nr * 1.9), w = 5.6; for (const b of [-1, 1]) { const p = TR.pt(s, q + b * w, {}); BO[b > 0 ? 1 : 0].push({ x: p.x, z: p.z, f: los() * 6, tr: 0 }); } const p = TR.pt(s, q, {}); M.bramki.push({ s, q, x: p.x, z: p.z, w, bl: 0, i: nr++ }); }
  M.boje = BO.flatMap((L, k) => L.map(b => { b.e = MO.postaw(P, 'boja', { x: b.x, y: 0, z: b.z, rodzic: E, cien: false, neon: KOL[k], barwa: [.9, .35, .03] }); return b; }));
  // malutkie świetlne bojki między dużymi słupami pokazują tor tak samo jak neony na ulicy
  const SW = [], kor = s => { const u = cl((s - sP - 46) / 62, 0, nr - 1), i = Math.floor(u), a = 3.4 * Math.sin(i * 1.9), b = 3.4 * Math.sin((i + 1) * 1.9), t_ = u - i; return a + (b - a) * t_ * t_ * (3 - 2 * t_); };
  for (let s = sP + 15, k = 0; s < sW - 30; s += 15.5, k++) { if (M.bramki.some(b => Math.abs(b.s - s) < 5)) continue; for (const b of [-1, 1]) { const p = TR.pt(s, kor(s) + b * 5.6, {}); SW.push([p.x, .10, p.z, b, s, 1]); } }
  for (let s = sW + 62; s < sK - 40; s += 30) for (const b of [-1, 1]) { const p = TR.pt(s, b * 9, {}), h = TR.lot(s).h - 1.5; if ((G.CEN?.wys(p.x, p.z) || 0) < h - 1.5) SW.push([p.x, h, p.z, b, s, 0]); }
  for (let s = sK + 14; s < sL - 12; s += 15.5) for (const b of [-1, 1]) { const p = TR.pt(s, b * 5.6, {}); SW.push([p.x, .10, p.z, b, s, 1]); }
  M.swiatelka = swiatelka(G, SW, { rodzic: E });
  // brama LOT z rampą światła i brama WODA
  const brama = (n, s) => { const p = TR.pt(s, 0, {}), e = MO.postaw(P, n, { x: p.x, y: -.12, z: p.z, a: p.hd, rodzic: E, cien: false, barwa: [.9, .35, .03] }); return { e, x: p.x, z: p.z, hd: p.hd }; }; M.wyb = brama('wyb', sW - 6); M.plusk = brama('plusk', sK - 4);
  for (let i = 0; i < 11; i++) { const s = sW - 24 + i * 5.2, p = TR.pt(s, 0, {}), h0 = s < sW ? 0 : TR.lot(s).h, h1 = s < sW - 3 ? 0 : TR.lot(s + 3).h, e = MO.postaw(P, 'stop', { x: p.x, y: h0 + .12, z: p.z, a: p.hd, rodzic: E, cien: false }); e.setLocalEulerAngles(Math.atan2(h1 - h0, 3) * 57.3, -p.hd * 57.3, 0); M.stop.push(e); }
  // pierścienie: co kilka sekund lotu, trochę obok linii, żeby trzeba było do nich sterować
  nr = 0; for (let s = sW + 175; s < sK - 170; s += 138) { TR.pt(s, 0, o); const q = Math.abs(o.k) > .012 ? 0 : [-5, 4, 0, 6, -4][nr % 5], dy = Math.abs(o.k) > .012 ? 0 : [2, -2, 3, 0, -3][nr % 5], p = TR.pt(s, q, {}), w = TR.lot(s), w1 = TR.lot(s + 4), e = MO.postaw(P, 'pier', { x: p.x, y: w.h + dy, z: p.z, a: p.hd, rodzic: E, cien: false, neon: KOL[nr % 3], neon2: KOL[(nr + 1) % 3] }); e.setLocalEulerAngles(Math.atan2(w1.h - w.h, 4) * 57.3 * .6, -p.hd * 57.3, 0); M.pier.push({ e, s, q, x: p.x, y: w.h + dy, z: p.z, fx: Math.sin(p.hd), fz: -Math.cos(p.hd), bl: 0, i: nr++, zal: false }); }
  for (const r of rywale) if (!r.skrzydla) { r.skrzydla = MO.postaw(P, 'sklot', { rodzic: r.e, y: .52, z: .12, cien: false, barwa: r.lak || r.kol, neon: r.kol }); r.skrzydla.enabled = false; }
  // ---------- przemiany gracza ----------
  const TL = { TR, moc: G.touch ? 1 : .8, get s() { return LAT.s; }, get q() { return LAT.q; }, gotowy: () => { M.podp = 4.5; LAT.H.powiedz('Leć!', 1.2, '#5fe3ff'); }, wodowal: () => LAT.H.powiedz('Woda!', 1, '#5fe3ff'), rozbity: () => { const L = G.LOT().L; G.huk(1); G.graj('szyba', [L.x, L.y, L.z], .9, 1); G.wstrzas(1); G.puls(1); for (let i = 0; i < 40; i++) ZY.chlap([L.x, L.y, L.z], [(los() - .5) * 18, los() * 9, (los() - .5) * 18], .8, .03, 4); LAT.H.powiedz('Ups! Wieżowiec', 1.4, '#ff6a6a'); M.wypadki++; } };
  M.zero = () => { M.zal = M.wypadki = 0; M.podp = 0; for (const p of M.pier) { p.bl = 0; p.zal = p.min = false; } for (const b of M.bramki) b.bl = 0; };
  M.zero(); M.widoczne = on => { E.enabled = on; }; const popS = { v: 0 }; let jas = 0;
  /** jeden krok: zwraca nazwę żywiołu, w którym jest gracz */
  M.krok = (dt, gra) => { t += dt; const LO = G.LOT(), L = LO.L, s0 = popS.v, s = LAT.s, dz = G.dzien() ? 1.5 : 1, cam = G.cam; popS.v = s; if (jas !== dz) M.swiatelka.jasno((jas = dz) > 1 ? 2.8 : 1);
    for (const b of M.boje) { const d = Math.hypot(b.x - FIZ.x, b.z - FIZ.z); b.e.enabled = Math.hypot(b.x - cam.x, b.z - cam.z) < 420; if (!b.e.enabled) continue; if (d < 1.5 && !LO.on && !b.tr) { b.tr = 1; b.kx = (b.x - FIZ.x) / d; b.kz = (b.z - FIZ.z) / d; FIZ.vx *= .82; FIZ.vz *= .82; G.huk(.4, 1); G.blacha(b.x, 1, b.z, .5); G.wstrzas(.4); } b.tr = Math.max(0, b.tr - dt * .7); const k = b.tr * b.tr * 62 * Math.cos((1 - b.tr) * 11); b.e.setLocalPosition(b.x, -.05 + .10 * Math.sin(t * 1.3 + b.f), b.z); b.e.setLocalEulerAngles(3 * Math.sin(t * .9 + b.f) + (b.kz || 0) * k, 0, 3 * Math.cos(t * 1.1 + b.f) - (b.kx || 0) * k); }
    M.stop.forEach((e, i) => e.glow.setParameter('uSw', [(1.6 + 5 * Math.max(0, Math.sin(t * 7 - i * .75)) ** 3) * dz, 1, 0, 0])); for (const b of [M.wyb, M.plusk]) b.e.setLocalPosition(b.x, -.12 + .06 * Math.sin(t * 1.1 + b.x), b.z);
    for (const p of M.pier) { const d = Math.hypot(p.x - cam.x, p.y - cam.y, p.z - cam.z), on = d < 900; if (p.e.enabled !== on) p.e.enabled = on; p.bl = Math.max(0, p.bl - dt * 1.6); if (on) { p.e.glow.setParameter('uSw', [(p.zal ? .5 : 2.6 + .9 * Math.sin(t * 4 - p.i)) * dz + p.bl * 9, 1, 0, 0]); const w = 1 + p.bl * .16; p.e.setLocalScale(w, w, w); } }
    if (!gra || LAT.meta) return TR.med[TR.pt(s, 0, o).i];
    if (!LO.on) { for (const b of M.bramki) if (s0 < b.s && s >= b.s && s - s0 < 9) { if (Math.abs(LAT.q - b.q) < b.w) { b.bl = 1; LAT.turbo(1.15); G.zbierz(); const k = Math.min(1.25, Math.max(1, (FIZ.v + 4) / Math.max(4, FIZ.v))); FIZ.vx *= k; FIZ.vz *= k; } } if (s >= sW - 5 && s < sK && FIZ.v > 2) { LO.wybij(TL); LAT.H.powiedz('Przemiana!', 1.4, '#ff8a1e'); } }
    else { if (L.st === 'lot') { for (const p of M.pier) { if (p.zal || p.min || s < p.s - 12 || s > p.s + 40) continue; const dx = L.x - p.x, dy = L.y - p.y, dz_ = L.z - p.z, w = dx * p.fx + dz_ * p.fz; if (w < 0) continue; p.min = true; const r = Math.hypot(dx - p.fx * w, dy, dz_ - p.fz * w); if (r < 8.4) { p.zal = true; p.bl = 1; M.zal++; L.V = Math.min(74, L.V + 13); L.dop = 1.6; G.zbierz(); G.szumy(500, 3000, .5, .35, .5); G.wstrzas(.3); LAT.H.powiedz(M.zal === M.pier.length ? 'Komplet pierścieni!' : `Pierścień ${M.zal}`, .8, '#5fe3ff'); } } if (s >= sK - 78) LO.woduj(); } if (M.podp > 0) M.podp -= dt; }
    return LO.on ? 2 : TR.med[TR.pt(s, 0, o).i]; };
  return M; }
