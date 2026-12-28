// Duże fale i wiry na Narwi w trybie Spływ: jeden wzór dla karty graficznej i dla fizyki. Poza tym trybem amplituda wynosi zero i nic się nie liczy.
/** kierunek x, z; długość; wysokość; faza. Grzbiety są ostrzejsze od dolin, jak na prawdziwej wodzie */
const FAL = [[0, 1, 26, .50, 0], [.47, .883, 17, .28, 1.7], [-.56, .828, 11.5, .16, 4.1], [.30, .954, 7.3, .075, 2.3]].map(([x, z, l, a, f]) => { const k = 6.28318 / l; return { x, z, k, a, f, w: Math.sqrt(9.81 * k) * .85 }; });
export const NG = 8, NW = 3, NS = 12;
const n_ = v => { const s = v.toFixed(5); return s.includes('.') ? s : s + '.'; };
/** uFal: środek płata, promień, wysokość fal; uFaP: czas, przesunięcie nurtu, ile białej wody; uPra: kierunek nurtu, poziom wody */
export const FALE = /* glsl */`uniform vec4 uFal; uniform vec4 uFaP; uniform vec4 uPra;
vec3 fale(vec2 p){ float t = uFaP.x, g = (.72+.28*sin(dot(p,vec2(.043,.037))-.3*t))*uFal.w, f, s; vec3 r = vec3(0.);
${FAL.map(q => `  f = dot(p,vec2(${n_(q.x * q.k)},${n_(q.z * q.k)}))-t*${n_(q.w)}+${n_(q.f)}; s = 2.*exp(sin(f)-1.)*${n_(q.a)}; r += vec3(s-${n_(.9316 * q.a)},vec2(${n_(q.x * q.k)},${n_(q.z * q.k)})*cos(f)*s);`).join('\n')}
  return r*g; }\n`;
/** lej wiru: szeroka misa i stroma gardziel; d to ułamek promienia */
const LEJ = d => { const u = Math.min(Math.max((d - .8) / .8, 0), 1); return (.30 * Math.exp(-d * d * 1.9) + .70 / (1 + 26 * d * d)) * (1 - u * u * (3 - 2 * u)); };
const LEJG = /* glsl */`float lej(float d){ return (.30*exp(-d*d*1.9)+.70/(1.+26.*d*d))*(1.-smoothstep(.8,1.6,d)); }\n`;
/** wiry (znak promienia to kierunek obrotu), garb suma, poduszki wody przed skałami i pierścień po wielkim plusku; x: wysokość, yz: nachylenie bez leja, w: sam lej */
export const MIEJSCA = /* glsl */`uniform vec4 uWir[${NW}]; uniform vec4 uGla[${NG}]; uniform vec4 uKrg;
${LEJG}vec4 miejsca(vec2 p){ vec4 h = vec4(0.); vec2 pr = uPra.xy, bo = vec2(-pr.y,pr.x);
  for (int i=0;i<${NW};i++){ vec4 q = uWir[i]; if (q.w==0.) continue; vec2 e = (p-q.xy)/q.z; float d2 = dot(e,e); if (d2>6.) continue; if (q.w>0.) { float l = q.w*lej(sqrt(d2)); h.x -= l; h.w += l; } else { float g = -q.w*exp(-d2); h.x += g; h.yz -= 2.*g*e/q.z; } }
  for (int i=0;i<${NG};i++){ vec4 q = uGla[i]; if (q.w<=0.) continue; vec2 d = (p-q.xy)/q.z; if (dot(d,d)>12.) continue; float u = dot(d,pr), v = dot(d,bo), a = .34*exp(-(u+1.15)*(u+1.15)*3.-v*v*1.4), b = .28*exp(-(u-1.35)*(u-1.35)*1.2-v*v*2.); h.x += q.w*(a-b); h.yz += (pr*(2.4*(u-1.35)*b-6.*(u+1.15)*a)+bo*(4.*b-2.8*a)*v)*q.w/q.z; }
  if (uKrg.w>0.) { vec2 e = p-uKrg.xy; float l = length(e), d = (l-6.5*uKrg.z)/1.7, g = uKrg.w*exp(-d*d-uKrg.z*.45); h.x += g; h.yz -= e/(l+.01)*d*g*1.18; } return h; }\n`;
/** ta sama woda dla fizyki; st: { x, z, R, moc, t, px, pz, wir, gla, krg } */
export function wysokosc(st, x, z) {
  const e = Math.hypot(x - st.x, z - st.z) / st.R; let g = e < .55 ? 1 : e > .97 ? 0 : 1 - ((e - .55) / .42) ** 2 * (3 - 2 * (e - .55) / .42), h = 0; if (g <= 0) return 0; if (st.moc > 0) { for (const q of FAL) h += (2 * Math.exp(Math.sin((x * q.x + z * q.z) * q.k - st.t * q.w + q.f) - 1) - .9316) * q.a; h *= (.72 + .28 * Math.sin(x * .043 + z * .037 - .3 * st.t)) * st.moc; }
  const W = st.wir, L = st.gla, K = st.krg; for (let i = 0; i < NW * 4; i += 4) { const m = W[i + 3]; if (!m) continue; const d = Math.hypot(x - W[i], z - W[i + 1]) / Math.abs(W[i + 2]); if (d > 2.45) continue; if (m > 0) h -= m * LEJ(d); else h -= m * Math.exp(-d * d); }
  for (let i = 0; i < NG * 4; i += 4) { const m = L[i + 3]; if (m <= 0) continue; const a = (x - L[i]) / L[i + 2], b = (z - L[i + 1]) / L[i + 2]; if (a * a + b * b > 12) continue; const u = a * st.px + b * st.pz, v = -a * st.pz + b * st.px; h += m * (.34 * Math.exp(-((u + 1.15) ** 2) * 3 - v * v * 1.4) - .28 * Math.exp(-((u - 1.35) ** 2) * 1.2 - v * v * 2)); }
  if (K[3] > 0) { const d = (Math.hypot(x - K[0], z - K[1]) - 6.5 * K[2]) / 1.7; if (Math.abs(d) < 3) h += K[3] * Math.exp(-d * d - K[2] * .45); } return h * g; }
const zast = (s, L) => { for (const [a, b] of L) { if (s.split(a).length !== 2) throw Error('fale: ' + a.slice(0, 40)); s = s.replace(a, () => b); } return s; };
/** woda płata wokół pontonu: ten sam shader Narwi plus grzbiety, piana i światło przechodzące przez falę */
export const wodaFal = S => ({
  vs: /* glsl */`#define dno_ 1
precision highp float; attribute vec3 aPosition; uniform mat4 matrix_viewProjection; uniform highp sampler2D uTeH; uniform vec4 uTe; varying vec3 vP; varying vec3 vN; varying vec2 vUv; varying vec2 vLm; varying vec4 vC; varying vec3 vR; varying vec4 vFa;
${FALE}${MIEJSCA}
float gle(vec2 q){ vec2 a = (q-uTe.xy)*.5; if (a.x<0.||a.y<0.||a.x>uTe.z-2.||a.y>uTe.w-2.) return -3.; ivec2 i = ivec2(a); vec2 f = fract(a); return mix(mix(texelFetch(uTeH,i,0).r,texelFetch(uTeH,i+ivec2(1,0),0).r,f.x),mix(texelFetch(uTeH,i+ivec2(0,1),0).r,texelFetch(uTeH,i+ivec2(1,1),0).r,f.x),f.y); }
void main(void){ vec2 p = uFal.xy+aPosition.xz*uFal.z; float g = (1.-smoothstep(.55,.97,length(aPosition.xz)))*smoothstep(-.4,-2.2,gle(vec2(p.x,-p.y))); vec3 f = fale(p); vec4 m = miejsca(p); vFa = vec4(f.x+m.x,f.yz+m.yz,m.x+m.w)*g;
  vP = vec3(p.x,uPra.z+vFa.x,p.y); vN = vec3(0.,1.,0.); vUv = vLm = vec2(0.); vC = vec4(1.); vR = vec3(0.); gl_Position = matrix_viewProjection*vec4(vP,1.); }`,
  fs: zast(S.WATER, [['if (uFal.w>0.) { if (distance(w,uFal.xy)<uFal.z*.985) discard; }', ''], ['gr += fale(w).yz;', ''], ['void main(void){ gS = vR.x;', /* glsl */`varying vec4 vFa; uniform vec4 uWir[${NW}]; uniform vec4 uGla[${NG}]; uniform vec4 uSla[${NS}]; uniform vec4 uKrg;
//WARIANT
${LEJG}float gWir;
/** ile piany: grzbiety, skały z warkoczem, wiry i ślad za pontonem. Szum liczy się raz na piksel, a pętle zbierają tylko, gdzie piana ma być */
float piana(vec2 w, float a, inout vec2 gr){ vec2 u_ = w-uFaP.yz, pr = uPra.xy, bo = vec2(-pr.y,pr.x); float od = distance(w,uFal.xy), bl = 1.-smoothstep(38.,62.,od), nA = vn(u_*1.3), nB = vn(u_*3.7+a*.3), nC = bl>0.?mix(.5,vn(u_*10.5),bl):.5, ns = nA*.42+nB*.34+nC*.24, fa = max(uFal.w,.06), p = 0.; gWir = 0.;
  { float g = smoothstep(.34,1.0,vFa.x/fa+(vn(u_*.33+3.)-.5)*.7)*uFaP.w; p = g*smoothstep(.44,.70,ns+g*.16); if (bl>0.) { vec2 s = vec2(dot(u_,pr)*.30,dot(u_,bo)*2.6); p = max(p,smoothstep(.60,.80,vn(s*1.3)*.6+nB*.4)*.13*uFaP.w*smoothstep(.35,.6,ns)*bl); } } // grzbiety i smugi z nurtem
  { float mk = 0., mo = 0.; for (int i=0;i<${NG};i++){ vec4 k = uGla[i]; if (k.w<=0.) continue; vec2 d = (w-k.xy)/k.z; float u = dot(d,pr), b_ = dot(d,bo), b = abs(b_); if (u<-1.8||u>14.||b>3.2+u*.3) continue; float r = length(d), sz = .85+.13*max(u,0.), wr = (1.-smoothstep(sz*.25,sz,b))*smoothstep(-.2,.6,u)*exp(-u*.17), v = (1.-smoothstep(.05,.34,abs(b-.95-u*.30)))*smoothstep(-1.1,-.6,u)*exp(-max(u,0.)*.24), o = 1.-smoothstep(1.05,1.75,r); mk = max(mk,min(k.w,1.)*max(max(o,wr*.8),v)); mo = max(mo,max(max(o*.40,wr*.16),v*.20)); gr += bo*sign(b_)*v*.28*sin(b*16.-a*6.); }
    if (mk>.01) { float nn = vn(vec2(dot(u_,pr)*.9,dot(u_,bo)*3.2))*.30+nA*.20+nB*.26+nC*.24; p = max(p,mk*.9*smoothstep(.46,.78,nn+mo-.06)); } }
  for (int i=0;i<${NW};i++){ vec4 k = uWir[i]; if (k.w<=0.) continue; vec2 d = w-k.xy; float R = abs(k.z), l = length(d), r = l/R; if (r>1.6) continue; vec2 n = d/(l+.01), tn = vec2(-n.y,n.x)*sign(k.z); gr -= n*(lej(r+.015)-lej(r-.015))/.03/R*k.w; // stroma ściana leja
    // woda zwija się w spiralę logarytmiczną: obrót wzoru wygląda jak zasysanie ku gardzieli
    float f = sign(k.z)*(-2.7*log(r+.06)-a*1.9), c = cos(f), s = sin(f); vec2 e = vec2(d.x*c+d.y*s,d.y*c-d.x*s); float m1 = vn(e*.75+4.), m2 = vn(e*2.3), m3 = vn(e*6.5), nz = m1*.42+m2*.34+m3*.24, ar = .5+.5*sin(3.*atan(e.y,e.x)+m1*2.2), z = 1.-smoothstep(1.05,1.55,r), gar = smoothstep(.07,.15,r);
    float pa = smoothstep(.50,.74,nz+ar*ar*.20*(1.25-r)-.05)*z*gar, kr_ = exp(-pow((r-.19)*13.,2.))*smoothstep(.30,.58,nz+.08); p = max(p,max(pa*.85,kr_*.92)); gr += (tn*(m2-.5)*.55+n*(ar-.5)*.42*smoothstep(.1,.35,r))*z; gWir = max(gWir,(1.-smoothstep(.03,.75,r))*min(k.w,1.)); }
  if (uFal.w>0.&&od<34.) { float mv = 0., mb = 0., tt = 9.; for (int i=0;i<${NS - 1};i++){ vec4 A = uSla[i], B = uSla[i+1]; if (A.w<=0.||B.w<=0.) continue; vec2 s = B.xy-A.xy, d = w-A.xy; float h0 = dot(d,s)/(dot(s,s)+1e-4), h = clamp(h0,0.,1.), T = mix(A.z,B.z,h), sz = .42+T*.55; d -= s*h; float l = length(d); if (l>max(sz*1.1,1.05+T*1.15)) continue; float m = mix(A.w,B.w,h)*exp(-T*.55), v = (1.-smoothstep(.04,.30,abs(l-.75-T*1.15)))*(1.-smoothstep(.25,.75,abs(h0-.5)-.2)), q = m*.86*(1.-smoothstep(sz*.1,sz*1.1,l)); if (q>mv) { mv = q; tt = T; } mb = max(mb,v*m*.42); gr += d/(l+1e-4)*v*m*.45; }
    if (mv+mb>.01) { float nd = nA*.24+nB*.30+nC*.20+vn(u_*19.)*.26; p = max(p,max(mv*smoothstep(.40,.74,nd+.13*exp(-tt*2.)),mb*smoothstep(.44,.72,nd))); } }
  if (uKrg.w>0.) { float r = distance(w,uKrg.xy), d = abs(r-6.5*uKrg.z)/1.5; p = max(p,exp(-d*d)*exp(-uKrg.z*.5)*smoothstep(.34,.6,ns)); p = max(p,(1.-smoothstep(1.,4.5,r))*exp(-uKrg.z*.9)*smoothstep(.3,.55,ns)); }
  return p; }
void main(void){ gS = vR.x;`], ['vec3 n = normalize(vec3(-gr.x,1.,-gr.y));', 'gr = gr*.85+vFa.yz; pi = max(pi,piana(w,a,gr)); vec3 n = normalize(vec3(-gr.x,1.,-gr.y));'], ['uReflVP*vec4(vP,1.)', 'uReflVP*vec4(vP.x,uPra.z,vP.z,1.)'], ['abs(dot(vP,uMir.xyz)+uMir.w)', 'abs(dot(vec3(vP.x,uPra.z,vP.z),uMir.xyz)+uMir.w)'],
    ['clamp(pi,0.,.85)); outC(fog(c,vP));', /* glsl */`clamp(pi,0.,.92)); { c *= 1.-.72*gWir*gWir*(1.-pi); float fa = max(uFal.w,.3), gz = smoothstep(-.15,1.1,vFa.x/fa), bk_ = pow(1.-clamp(v.y,0.,1.),2.); vec3 pr_ = envDiff(vP,vec3(0.,1.,0.))*vec3(.010,.060,.046)*gz*(.35+bk_);
#ifdef DZIENNA
      pr_ = (envDiff(vP,vec3(0.,1.,0.))*.9+SLK*slonce(vP,vec3(0.,1.,0.))*(.35+1.5*pow(max(dot(-v,normalize(SLO*vec3(1.,.25,1.))),0.),3.)))*vec3(.018,.082,.056)*gz*(.30+bk_);
#endif
      c += pr_*(1.-clamp(pi,0.,1.)); } outC(fog(c,vP));`]]) });
/** okrągły płat siatki: gęsty przy pontonie, rzadszy dalej */
export function plat(pc, dev, N = 96, K = 144) { const P = [0, 0, 0], I = []; for (let i = 1; i <= N; i++) { const r = (i / N) ** 1.85; for (let j = 0; j < K; j++) { const a = (j + (i & 1) * .5) / K * 6.283185; P.push(Math.cos(a) * r, 0, Math.sin(a) * r); } } for (let j = 0; j < K; j++) I.push(0, 1 + (j + 1) % K, 1 + j); for (let i = 1; i < N; i++) for (let j = 0; j < K; j++) { const a = 1 + (i - 1) * K + j, b = 1 + (i - 1) * K + (j + 1) % K, c = 1 + i * K + j, d = 1 + i * K + (j + 1) % K; I.push(a, b, c, b, d, c); } const m = new pc.Mesh(dev); m.setPositions(new Float32Array(P)); m.setIndices(I); m.update(); return m; }
