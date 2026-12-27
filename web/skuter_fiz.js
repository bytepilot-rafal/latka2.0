// Lewitujący skuter prowadzony przez człowieka: lekki, zwrotny, na prostej wolniejszy od trójkołowca. Unosi się na poduszce powietrza,
// więc w zakręcie płynie bokiem, a nad wodą, trawą i krawężnikami jedzie tak samo jak po asfalcie.
import { kwat, mnoz } from './modele.js';
const cl = (v, a, b) => Math.min(Math.max(v, a), b), wyg = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt)), kat = a => Math.atan2(Math.sin(a), Math.cos(a)), q1 = [0, 0, 0, 1], q2 = [0, 0, 0, 1];
export const VMAX = 16.9;
export function skuterFiz(G) {
  const { maska, twarde } = G, F = { x: 0, z: 0, hd: 0, v: 0, vs: 0, vx: 0, vz: 0, r: 0, y: null, vy: 0, lot: 0, ph: 0, prz: 0, st: 0, gaz: 0, tur: 0, turC: 0, sat: 0, ud: 0, ug: 0, up: 0, fx: 0, fz: 1, t: 0 };
  const ziem = (x, z) => { const m = maska(x, z); return m === 2 ? Math.max(G.grunt(x, z), .02) : G.grunt(x, z); };
  /** czy w tym miejscu stoi coś, przez co skuter nie przeleci */
  const blok = (x, z) => { const m = maska(x, z); if (m === 3) return true; if (m !== 2 && twarde(x, z)) return true; return G.grunt(x, z) > F.y + .42; };
  F.ustaw = (x, z, hd) => { Object.assign(F, { x, z, hd, v: 0, vs: 0, vx: 0, vz: 0, r: 0, vy: 0, lot: 0, ph: 0, prz: 0, st: 0, gaz: 0, tur: 0, turC: 0, sat: 0, ud: 0, ug: 0, kr: 0, spin: 0 }); F.y = ziem(x, z) + .17; };
  F.turbo = s => { F.tur = Math.max(F.tur, s); };
  /** wej: {s skręt, gaz, ham, rec drift}, m: mnożnik prędkości */
  F.krok = (dt, wej, m = 1) => { if (dt <= 0) return; F.t += dt; F.ud = 0; if (F.turC > 0) F.turC -= dt; if (F.tur > 0) F.tur -= dt; const tu = F.tur > 0, n = Math.max(1, Math.ceil(dt / .012)), h = dt / n, g0 = Math.max(ziem(F.x + F.fx * .8, F.z + F.fz * .8), ziem(F.x, F.z)), g1 = ziem(F.x - F.fx * .8, F.z - F.fz * .8), nach = Math.atan2(g0 - g1, 1.6), wL = F.lot > .05; F.gaz = wyg(F.gaz, tu ? 1 : wej.gaz ? 1 : 0, 7, dt);
    for (let i = 0; i < n; i++) { const c = Math.sin(F.hd), s = -Math.cos(F.hd); let u = F.vx * c + F.vz * s, w = -F.vx * s + F.vz * c; const vm = VMAX * m * (tu ? 1.36 : 1); let a = 0; if (F.kr > 0) a = -u * 1.4; else if (wej.ham && !tu) a = u > .4 ? -15 : u > -4 ? -5 : 0; else if (tu || wej.gaz) a = (tu ? 19 : 10.5) * (u > vm ? -cl((u - vm) * .22, 0, .8) : 1 - Math.pow(cl(u / vm, 0, 1), 3)); else a = -cl(u, -1, 1) * (1.6 + Math.abs(u) * .12); if (!wL) a -= 9.8 * Math.sin(cl(nach, -.6, .6)) * .55; u += a * h;
      const zw = 2.75 - 1.15 * cl(Math.abs(u) / VMAX, 0, 1.2), om = F.kr > 0 ? 0 : wej.s * zw * cl(Math.abs(u) / 2.6, 0, 1) * (u < -.3 ? -1 : 1) * (wL ? .55 : 1) * (wej.rec && u > 5 ? 1.55 : wej.ham && u > 6 ? 1.35 : 1); F.r = wyg(F.r, om, 8.5, h); F.hd += F.r * h; w *= Math.exp(-(wL ? .3 : wej.rec && u > 4 ? 1.05 : wej.ham && u > 5 ? 1.7 : 3.9) * h);
      const c2 = Math.sin(F.hd), s2 = -Math.cos(F.hd); // część pędu boki oddają od razu: skuter wchodzi w łuk, zamiast sunąć prosto
      const vx = c * u - s * w, vz = s * u + c * w; F.vx = vx; F.vz = vz; if (!wL) { const u2 = vx * c2 + vz * s2, w2 = -vx * s2 + vz * c2, e = Math.exp(-(wej.rec ? .45 : .8) * h); F.vx = c2 * (u2 + Math.abs(w2) * (1 - e) * .5) - s2 * w2 * e; F.vz = s2 * (u2 + Math.abs(w2) * (1 - e) * .5) + c2 * w2 * e; }
      F.x += F.vx * h; F.z += F.vz * h; F.brzeg?.(h); zderz(); }
    F.fx = Math.sin(F.hd); F.fz = -Math.cos(F.hd); F.v = F.vx * F.fx + F.vz * F.fz; F.vs = -F.vx * F.fz + F.vz * F.fx; F.sat = wyg(F.sat, cl(Math.abs(F.vs) / 4.5 - .15, 0, 1), 6, dt); if (F.kr > 0) F.kr -= dt;
    // poduszka powietrzna: nad ziemią sprężyna, nad skarpą wolny lot
    const a = ziem(F.x + F.fx * .8, F.z + F.fz * .8), b = ziem(F.x - F.fx * .8, F.z - F.fz * .8), gy = Math.max((a + b) / 2, ziem(F.x, F.z)) + .17 + .022 * Math.sin(F.t * 3.1); if (F.y > gy + .07) { F.vy -= 11.5 * dt; F.y += F.vy * dt; F.lot += dt; if (F.y < gy) { F.ud = cl(-F.vy * .12, 0, 1); F.y = gy; F.vy = 0; F.ug = .05 + F.ud * .16; } } else { if (F.lot > .12) F.ud = cl(-F.vy * .12, 0, 1); F.lot = 0; F.vy = Math.max(cl((gy - F.y) * 14, -5, 8), F.vy - 12 * dt); F.y += F.vy * dt; if (F.y < gy - .12) F.y = gy - .12; } F.ug = wyg(F.ug, 0, 7, dt);
    F.up = Math.tan(cl(Math.atan2(a - b, 1.6), -.7, .7)); F.ph = wyg(F.ph, F.lot > .1 ? cl(F.vy * .05, -.4, .3) : Math.atan2(a - b, 1.6) + (F.gaz - .4) * .05 - (wej.ham && F.v > 3 ? .07 : 0), 9, dt); F.prz = wyg(F.prz, cl(F.r * Math.max(F.v, 0) / 21 + F.vs * .02, -1, 1), 7, dt); F.st = wyg(F.st, wej.s, 9, dt); };
  /** ściana: skuter ślizga się po niej i lekko odbija; badamy cztery rogi kadłuba */
  function zderz() { const c = Math.sin(F.hd), s = -Math.cos(F.hd); let nx = 0, nz = 0, k = 0; for (const [l, b] of [[.95, 0], [.7, .34], [.7, -.34], [-.85, .40], [-.85, -.40], [0, .42], [0, -.42]]) { const X = F.x + c * l - s * b, Z = F.z + s * l + c * b; if (!blok(X, Z)) continue; k++; let gx = 0, gz = 0; for (let i = 0; i < 8; i++) { const a = i * .7854, ex = Math.cos(a), ez = Math.sin(a); if (!blok(X + ex * .45, Z + ez * .45)) { gx += ex; gz += ez; } } if (!gx && !gz) { gx = F.x - X; gz = F.z - Z; } const q = Math.hypot(gx, gz) || 1; nx += gx / q; nz += gz / q; F.r += (l * (gx * -s + gz * c) - b * (gx * c + gz * s)) / q * .10; }
    if (!k) { F.dx = F.x; F.dz = F.z; F.dh = F.hd; return; } const q = Math.hypot(nx, nz); if (q < .01) { if (F.dx !== undefined) { F.x = F.dx; F.z = F.dz; F.hd = F.dh; } F.vx *= -.3; F.vz *= -.3; return; } nx /= q; nz /= q; F.x += nx * .055; F.z += nz * .055; const w = F.vx * nx + F.vz * nz; if (w < 0) { F.vx -= nx * w * 1.25; F.vz -= nz * w * 1.25; const t = Math.exp(w * .02); F.vx *= t; F.vz *= t; if (-w > (F.hit || 0)) F.hit = -w; } }
  /** położenie i obrót bryły w świecie */
  F.uloz = e => { const kr = F.kr > 0 ? F.krK * (1 - Math.cos(cl(F.kr, 0, 1) * Math.PI)) * .5 * 6.283 : 0; e.setLocalPosition(F.x, F.y - F.ug, F.z); mnoz(mnoz(kwat(0, -F.hd - kr, 0, q1), kwat(F.ph, 0, 0, q2), q1), kwat(0, 0, -F.prz * .36 + Math.sin(F.t * 2.3) * .012, q2), q1); e.setLocalRotation(q1[0], q1[1], q1[2], q1[3]); };
  return F;
}
export { kat };
