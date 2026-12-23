// Fizyka trójkołowca: nawierzchnie, zawieszenie na sprężynach, poślizg, silnik z biegami, przewracane przedmioty.
export const G = 9.81;
// mu: przyczepność na mokrym, op: opór toczenia, am/dl: wysokość i długość nierówności, sz: głośność opon, pyl: rodzaj rozbryzgu (0 woda, 1 piasek)
export const NAW = [
  { mu: .80, op: .02, am: .003, dl: 1.6, sz: .5, pyl: 0 }, { mu: .82, op: .02, am: .0035, dl: 1.7, sz: .5, pyl: 0 }, { mu: .78, op: .03, am: .0035, dl: .9, sz: .7, pyl: 0 }, { mu: .70, op: .05, am: .009, dl: .42, sz: 1.4, pyl: 0 },
  { mu: .60, op: .04, am: .0055, dl: .55, sz: 1.2, pyl: 0 }, { mu: .50, op: .17, am: .020, dl: 1.5, sz: .35, pyl: 0 }, { mu: .52, op: .46, am: .016, dl: 2.1, sz: .3, pyl: 1 }];
const h2 = (i, j) => { const s = Math.sin(i * 127.1 + j * 311.7) * 43758.5453; return s - Math.floor(s); };
export const szum = (x, y) => { const i = Math.floor(x), j = Math.floor(y), u = x - i, w = y - j, a = u * u * (3 - 2 * u), b = w * w * (3 - 2 * w); return (h2(i, j) * (1 - a) + h2(i + 1, j) * a) * (1 - b) + (h2(i, j + 1) * (1 - a) + h2(i + 1, j + 1) * a) * b; };
export const nierownosc = (n, x, z) => { const q = NAW[n] || NAW[1]; return q.am * ((szum(x / q.dl, z / q.dl) - .5) * 1.5 + (szum(x / q.dl * 2.7 + 9, z / q.dl * 2.7) - .5)); };
/** sprężyna z tłumieniem: w = częstość, d = tłumienie */
export class Sprezyna { constructor(w, d) { this.w = w; this.d = d; this.x = this.v = 0; } krok(cel, dt) { const n = Math.max(1, Math.ceil(dt / .008)), h = dt / n; for (let i = 0; i < n; i++) { this.v += ((cel - this.x) * this.w * this.w - 2 * this.d * this.w * this.v) * h; this.x += this.v * h; } return this.x; } zero() { this.x = this.v = 0; } }

/** Nadwozie na trzech kołach: góra-dół, nurkowanie i przechył z przeciążeń oraz nierówności pod każdym kołem. */
export class Zawieszenie {
  constructor() { this.y = new Sprezyna(17, .30); this.p = new Sprezyna(12.5, .34); this.q = new Sprezyna(11.5, .36); this.kF = this.kL = this.kR = 0; this.Y = null; this.VY = 0; this.lot = 0; }
  zero() { this.y.zero(); this.p.zero(); this.q.zero(); this.Y = null; this.VY = 0; }
  /** wysokość środka nad ziemią z grawitacją: na szczycie górki motor może się oderwać */
  ziemia(g, dt) { if (this.Y === null || Math.abs(g - this.Y) > 2.5) { this.Y = this.g0 = g; this.VY = 0; return g; } const vg = Math.min(Math.max((g - this.g0) / Math.max(dt, 1e-3), -9), 9); this.g0 = g; this.VY -= G * dt; this.Y += this.VY * dt;
    if (this.Y <= g + .004) { const ud = vg - this.VY; if (this.lot > .06) { this.y.v -= Math.min(ud * .55, 2.2); this.ud = Math.min(1, ud * .3); } this.lot = 0; this.Y = g; this.VY = Math.min(vg, 4); } else this.lot += dt; return this.Y; }
  krok(dt, wF, wL, wR, ax, ay) { this.kF = wF; this.kL = wL; this.kR = wR; const t = (wL + wR) / 2;
    return { y: Math.min(Math.max(this.y.krok(wF * .4 + t * .6, dt), -.07), .07), p: Math.min(Math.max(this.p.krok((wF - t) / 1.58 + ax * .0062, dt), -.13), .13), q: Math.min(Math.max(this.q.krok((wR - wL) / 1.1 + ay * .0085, dt), -.13), .13) }; }
}
/** Skrzynia: obroty wynikają z prędkości i biegu, przy zmianie na chwilę znika napęd. */
export class Silnik {
  constructor() { this.b = 0; this.obr = 1300; this.zm = 0; this.gaz = 0; } static MAX = [5.2, 8.6, 12, 15.2, 19.5];
  krok(dt, v, gaz) { const M = Silnik.MAX, a = Math.abs(v); this.zm = Math.max(0, this.zm - dt); if (this.zm <= 0) { if (a > M[this.b] * .93 && this.b < 4) { this.b++; this.zm = .17; } else if (this.b > 0 && a < M[this.b - 1] * .66) { this.b--; this.zm = .12; } }
    const cel = Math.max(1250 + gaz * 700 * (a < 1 ? 1 : 0), 7400 * a / M[this.b]); this.obr += (cel - this.obr) * (1 - Math.exp(-(this.zm > 0 ? 9 : 14) * dt)); this.gaz += ((this.zm > 0 ? .1 : gaz) - this.gaz) * (1 - Math.exp(-9 * dt)); return this.zm > 0 ? .15 : 1; }
}
/** Jazda swobodna: wektor prędkości osobno od kierunku motoru. Opony obracają go z siłą ograniczoną przyczepnością, reszta to poślizg. */
export class Pojazd {
  constructor() { this.x = this.z = this.hd = this.vx = this.vz = 0; this.v = this.vs = this.ax = this.ay = 0; this.sat = 0; this.buks = 0; }
  ustaw(x, z, hd) { this.x = x; this.z = z; this.hd = hd; this.vx = this.vz = this.v = this.vs = this.ax = this.ay = this.sat = this.buks = 0; }
  krok(dt, { st, gaz, ham, mu, op, naped, stok, woda = 0, turbo = 0 }) {
    if (dt <= 0) return;
    let f = [Math.sin(this.hd), -Math.cos(this.hd)], vl = this.vx * f[0] + this.vz * f[1]; const gr = mu * G, v0 = vl;
    if (woda) {      // poduszkowiec: mocny ciąg, prawie bez tarcia w bok, więc rufa ucieka w zakrętach
      this.obr = (this.obr || 0) + (st * (1.45 + Math.min(.5, Math.abs(vl) * .06)) * (vl < -.5 ? -1 : 1) - (this.obr || 0)) * (1 - Math.exp(-3.2 * dt)); this.hd += this.obr * Math.min(1, .35 + Math.abs(vl) / 7 + (gaz ? .3 : 0)) * dt; f = [Math.sin(this.hd), -Math.cos(this.hd)]; vl = this.vx * f[0] + this.vz * f[1]; let vs = -this.vx * f[1] + this.vz * f[0];
      const a = ham ? (vl > .3 ? -6.5 : (-5 - vl) * .9) : gaz || turbo ? Math.min(9 + turbo * 12, ((turbo ? 31 : 22) - vl) * (.62 + turbo * .5)) : -vl * .28, k = -vs * (1.05 + .5 * (ham ? 1 : 0)); vl += a * dt; vs += k * dt; this.sat += (Math.min(1, Math.abs(vs) / 7) - this.sat) * (1 - Math.exp(-6 * dt)); this.buks = 0; this.ay += (-k - this.ay) * (1 - Math.exp(-6 * dt)); this.ax += (a - this.ax) * (1 - Math.exp(-8 * dt)); this.vx = f[0] * vl - f[1] * vs; this.vz = f[1] * vl + f[0] * vs; this.v = vl; this.vs = vs; return; }
    this.obr = 0;
    this.hd += st * vl / (3.2 + vl * vl * .062) * (1 - .30 * this.sat) * (1 - .45 * turbo) * dt; f = [Math.sin(this.hd), -Math.cos(this.hd)]; vl = this.vx * f[0] + this.vz * f[1]; let vs = -this.vx * f[1] + this.vz * f[0];
    let a = 0; this.buks = 0; if (turbo && !ham) { a = Math.min((29 - vl) * 2.2, 13.5); this.buks = vl < 14 ? .5 : 0; } else if (gaz && !ham && vl < 18.5) { a = (17.8 - vl) * .78 * naped; const lim = gr * .72; if (a > lim) { this.buks = Math.min(1, (a - lim) / 5); a = lim; } } else if (ham) a = vl > .25 ? -gr * 1.02 : (-4.6 - vl) * 1.6; else a = -vl * .55 - Math.sign(vl) * Math.min(.5, Math.abs(vl) * 4);
    a -= op * vl + G * stok; if (!gaz && !ham && !turbo && Math.abs(vl) < .35) { a = 0; vl *= Math.exp(-9 * dt); }
    const wz = ham && vl > .25 ? .45 : 1, lim = gr * wz, k = Math.min(Math.max(-vs / dt, -lim), lim); const pot = Math.abs(vs / dt) / lim; this.sat += (Math.min(1, Math.max(0, pot - 1) * .7) - this.sat) * (1 - Math.exp(-10 * dt));
    vs += k * dt; vl += a * dt; this.ay += (-k - this.ay) * (1 - Math.exp(-14 * dt)); this.ax += (a - this.ax) * (1 - Math.exp(-16 * dt)); this.vx = f[0] * vl - f[1] * vs; this.vz = f[1] * vl + f[0] * vs; this.v = vl; this.vs = vs; }
  /** odbicie od przeszkody o normalnej (nx, nz): traci się głównie składowa prosto w ścianę, motor ześlizguje się wzdłuż */
  odbij(nx, nz, spr = .28) { const vn = this.vx * nx + this.vz * nz; if (vn >= 0) return 0; this.vx -= (1 + spr) * vn * nx; this.vz -= (1 + spr) * vn * nz; const tr = Math.max(0, 1 + vn * .035); this.vx *= tr; this.vz *= tr; const f = [Math.sin(this.hd), -Math.cos(this.hd)], s = f[0] * nz - f[1] * nx; this.hd += Math.sign(s) * Math.min(.05, -vn * .012 + .002) * (this.v >= 0 ? 1 : -1); this.v = this.vx * f[0] + this.vz * f[1]; this.ax += -vn * 2; return -vn; }
}
/** Przedmiot, który można potrącić: leci, koziołkuje, odbija się i kładzie na boku. pol = połowy wymiarów, kula = toczy się */
export class Rzecz {
  constructor(e, pc, pol, kula, m = 1) { this.e = e; this.pc = pc; this.pol = pol; this.kula = kula; this.m = m; this.v = new pc.Vec3(); this.w = new pc.Vec3(); this.q = new pc.Quat(); this.p = new pc.Vec3(); this.r = Math.hypot(pol[0], pol[2]); this.spi = true; }
  ustaw(x, y, z, a) { this.d = [x, y, z, a]; this.reset(); } reset() { const [x, y, z, a] = this.d; this.p.set(x, y + this.pol[1], z); this.q.setFromEulerAngles(0, a, 0); this.v.set(0, 0, 0); this.w.set(0, 0, 0); this.spi = true; this.e.setLocalPosition(this.p); this.e.setLocalRotation(this.q); }
  /** motor to prostokąt; zwraca siłę uderzenia */
  uderz(x, z, hd, vx, vz) { const dx = this.p.x - x, dz = this.p.z - z; if (dx * dx + dz * dz > 6) return 0; const fx = Math.sin(hd), fz = -Math.cos(hd), l = dx * fx + dz * fz, b = -dx * fz + dz * fx, el = Math.max(Math.abs(l - .2) - 1.12, 0), eb = Math.max(Math.abs(b) - .60, 0); if (Math.hypot(el, eb) > this.r || this.p.y - this.pol[1] > this.d[1] + 1.2) return 0;
    let nx = fx * Math.sign(l) * (el >= eb ? 1 : .25) - fz * Math.sign(b) * (eb > el ? 1 : .25), nz = fz * Math.sign(l) * (el >= eb ? 1 : .25) + fx * Math.sign(b) * (eb > el ? 1 : .25); const n = Math.hypot(nx, nz) || 1; nx /= n; nz /= n; const wz = (vx - this.v.x) * nx + (vz - this.v.z) * nz; this.p.x += nx * .03; this.p.z += nz * .03; if (wz <= .05) return 0;
    const J = wz * 1.25; this.v.x += nx * J + vx * .10; this.v.z += nz * J + vz * .10; this.v.y += Math.min(3.4, wz * .26); const s = .8 / Math.max(.25, this.pol[1] * 2); this.w.set(nz * J * s, (Math.random() - .5) * J * .9, -nx * J * s); this.spi = false; this.cisza = 0; return wz * this.m; }
  krok(dt, ziemia) { if (this.spi) return; const { p, v, w, q, pc } = this; v.y -= G * dt; if (this.twarde && (v.x || v.z)) { if (this.twarde(p.x + v.x * dt * 2, p.z)) v.x *= -.38; if (this.twarde(p.x, p.z + v.z * dt * 2)) v.z *= -.38; } p.x += v.x * dt; p.y += v.y * dt; p.z += v.z * dt; const om = w.length(); if (om > .01) { this.dq = this.dq || new pc.Quat(); this.dq.setFromAxisAngle(this.os = (this.os || new pc.Vec3()).copy(w).normalize(), om * dt * 57.3); q.copy(this.dq.mul(q)).normalize(); }
    const O = this.O = this.O || [new pc.Vec3(), new pc.Vec3(), new pc.Vec3()]; q.transformVector(pc.Vec3.RIGHT, O[0]); q.transformVector(pc.Vec3.UP, O[1]); q.transformVector(pc.Vec3.BACK, O[2]); const pod = this.kula ? this.pol[0] : Math.abs(O[0].y) * this.pol[0] + Math.abs(O[1].y) * this.pol[1] + Math.abs(O[2].y) * this.pol[2], g = ziemia(p.x, p.z);
    if (p.y < g + pod) { p.y = g + pod; if (v.y < 0) v.y = v.y < -.7 ? -v.y * (this.kula ? .62 : .30) : 0; const t = Math.exp(-(this.kula ? .5 : 3.4) * dt); v.x *= t; v.z *= t;
      if (this.kula) w.set(v.z / this.pol[0], 0, -v.x / this.pol[0]); else { w.x += (v.z / .3 - w.x) * 2 * dt; w.z += (-v.x / .3 - w.z) * 2 * dt; w.mulScalar(Math.exp(-2.6 * dt)); const le = this.lezy || [0, 1, 2]; let k = le[0]; for (const i of le) if (Math.abs(O[i].y) > Math.abs(O[k].y)) k = i; if (this.lezy && Math.abs(O[k].y) < .12) w.x += .6; const s = Math.sign(O[k].y) || 1, a = O[k]; w.x += -a.z * s * 26 * dt; w.z += a.x * s * 26 * dt; }      // moment, który kładzie na najbliższej ściance
      this.cisza = v.lengthSq() + w.lengthSq() < .02 ? this.cisza + dt : 0; if (this.cisza > .4) this.spi = true; }
    this.e.setLocalPosition(p); this.e.setLocalRotation(q); }
}
