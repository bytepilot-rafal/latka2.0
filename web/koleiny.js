// Koleiny: koła wgniatają piach i trawę na stałe. Głębokość siedzi w komórkach 20 cm, rysunek to wstęgi ułożone w kawałkach, więc odświeża się tylko ostatni.
import * as pc from 'playcanvas';
import { Slady } from './ruchome.js';
export const KOLV = `attribute vec3 aPosition; attribute vec3 aNormal; attribute vec2 aUv0; uniform mat4 matrix_viewProjection; varying vec3 vP; varying vec2 vUv; varying vec2 vW; void main(void){ vUv = aUv0; vW = vec2(aNormal.y,aNormal.z); vP = aPosition; gl_Position = matrix_viewProjection*vec4(aPosition,1.); gl_Position.z -= .0009*gl_Position.w/(1.+gl_Position.w*.05); }`;
// przekrój: wgłębienie z odciskiem bieżnika i wypchnięte wałki po bokach; światło liczone z nachylenia ścianek
export const KOL = c => c + `varying vec3 vP; varying vec2 vUv; varying vec2 vW; void main(void){ gS = dot(vP.xz-uTrike.xz,uTrikeDir); float x = vUv.x*2.-1., r = abs(x), n = vn(vP.xz*9.), m = vn(vP.xz*31.), sd = vW.y; r += (n-.5)*.22;
  vec2 dx = dFdx(vUv), dy = dFdy(vUv); vec3 T = dFdx(vP)*dy.y-dFdy(vP)*dx.y; T = length(T)>1e-9 ? normalize(T) : vec3(1.,0.,0.);
  float sc = smoothstep(.40,.58,r)*(1.-smoothstep(.58,.72,r)), wa = smoothstep(.62,.74,r)-smoothstep(.80,.98,r), dno = 1.-smoothstep(.40,.60,r); float zeb = (smoothstep(.25,.45,abs(fract(vUv.y*7.+abs(x)*.55)-.5))-.4)*dno;
  float na = -sign(x)*(sc*1.35-smoothstep(.76,.96,r)*(1.-smoothstep(.96,1.05,r))*.8); vec3 N = normalize(vec3(0.,1.,0.)+T*na*vW.x+vec3((m-.5)*.5,0.,(n-.5)*.4));
  vec3 a = mix(vec3(.46,.38,.26),vec3(.115,.080,.050),sd); a *= (1.-dno*(.34+.14*sd))*(1.+wa*.16)*(.82+.36*m)*(1.+zeb*.16);
  vec3 c = a*(envDiff(vP,N)*1.9+vec3(.045,.05,.066)); float kr = 1.-smoothstep(.80,1.,r); float al = vW.x*kr*mix(.80,(.30+.70*smoothstep(.30,.62,n*.6+m*.4))*.92,sd); if (al<.01) discard; outC(fog(c,vP)); gl_FragColor.a = min(al,.94); }`;
export class Koleiny {
  constructor({ dev, add, parent, mat, layers, touch }) { this.IL = 200; this.K = Array.from({ length: touch ? 10 : 24 }, () => new Slady({ dev, add, parent, mat, layers }, this.IL)); this.a = 0; this.ost = {}; this.M = new Map(); this.max = touch ? 12000 : 30000; for (const k of this.K) k.e.enabled = false; }
  static kl(x, z) { return Math.floor(x * 5) * 65536 + Math.floor(z * 5); }
  /** głębokość koleiny w metrach */
  w(x, z) { return this.M.get(Koleiny.kl(x, z)) || 0; }
  /** koło wciska grunt: pierwszy przejazd najbardziej, kolejne coraz mniej */
  wcisk(x, z, ile, naj) { const k = Koleiny.kl(x, z), d = this.M.get(k) || 0; if (d >= naj) return d; const n = d + (naj - d) * Math.min(1, ile); if (!d && this.M.size > this.max) this.M.delete(this.M.keys().next().value); this.M.set(k, n); return n; }
  punkt(kl, x, y, z, bx, bz, sila, rodz) { const o = this.ost[kl]; if (!sila) { this.ost[kl] = null; return; } if (o && Math.hypot(x - o.x, z - o.z) < .24) return; let S = this.K[this.a]; const c = { x, y, z, bx, bz, t: 0, sila, r: rodz, d: o ? o.d + Math.hypot(x - o.x, z - o.z) : 0 };
    if (o && Math.hypot(x - o.x, z - o.z) < 2.2) { if (S.i >= this.IL - 1) { S.wyslij(); this.a = (this.a + 1) % this.K.length; S = this.K[this.a]; S.czysc(); S.i = -1; } if (!S.e.enabled) { S.e.enabled = true; S.i = -1; } const k = ++S.i; [o, c].forEach((q, j) => { for (const s of [0, 1]) { const v = k * 4 + j * 2 + s, w = s * 2 - 1; S.pos.set([q.x + q.bx * w, q.y, q.z + q.bz * w], v * 3); S.uv.set([s, q.d], v * 2); S.nr.set([0, q.sila, q.r], v * 3); } }); S.brud = true; } this.ost[kl] = c; }
  wyslij() { this.K[this.a].wyslij(); }
  przerwij() { this.ost = {}; }
  czysc() { for (const k of this.K) { k.czysc(); k.wyslij(); k.e.enabled = false; k.i = -1; } this.M.clear(); this.a = 0; this.ost = {}; } }
