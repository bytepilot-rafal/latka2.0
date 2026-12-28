// Duże fale na Narwi w trybie Spływ: jeden wzór dla karty graficznej i dla fizyki. Poza tym trybem amplituda wynosi zero i nic się nie liczy.
/** kierunek x, z; długość; wysokość; faza. Grzbiety są ostrzejsze od dolin, jak na prawdziwej wodzie */
const FAL = [[0, 1, 26, .50, 0], [.47, .883, 17, .28, 1.7], [-.56, .828, 11.5, .16, 4.1], [.30, .954, 7.3, .075, 2.3]].map(([x, z, l, a, f]) => { const k = 6.28318 / l; return { x, z, k, a, f, w: Math.sqrt(9.81 * k) * .85 }; });
export const NG = 8, NW = 4, NS = 12;
const n_ = v => { const s = v.toFixed(5); return s.includes('.') ? s : s + '.'; };
/** uFal: środek płata, promień, wysokość fal; uFaP: czas, przesunięcie nurtu, ile białej wody; uPra: kierunek nurtu, poziom wody */
export const FALE = /* glsl */`uniform vec4 uFal; uniform vec4 uFaP; uniform vec4 uPra;
vec3 fale(vec2 p){ float t = uFaP.x, g = (.72+.28*sin(dot(p,vec2(.043,.037))-.3*t))*uFal.w, f, s; vec3 r = vec3(0.);
${FAL.map(q => `  f = dot(p,vec2(${n_(q.x * q.k)},${n_(q.z * q.k)}))-t*${n_(q.w)}+${n_(q.f)}; s = 2.*exp(sin(f)-1.)*${n_(q.a)}; r += vec3(s-${n_(.9316 * q.a)},vec2(${n_(q.x * q.k)},${n_(q.z * q.k)})*cos(f)*s);`).join('\n')}
  return r*g; }\n`;
/** wiry, garb suma, poduszki wody przed skałami i pierścień po wielkim plusku */
export const MIEJSCA = /* glsl */`uniform vec4 uWir[${NW}]; uniform vec4 uGla[${NG}]; uniform vec4 uKrg;
float miejsca(vec2 p){ float h = 0.; for (int i=0;i<${NW};i++){ vec4 q = uWir[i]; if (q.w==0.) continue; float d = distance(p,q.xy)/q.z; h -= q.w>0.?q.w/(1.+d*d*9.8)*smoothstep(1.6,.7,d):q.w*exp(-d*d); }
  for (int i=0;i<${NG};i++){ vec4 q = uGla[i]; if (q.w<=0.) continue; vec2 d = (p-q.xy)/q.z; float u = dot(d,uPra.xy), v = dot(d,vec2(-uPra.y,uPra.x)); h += q.w*(.34*exp(-(u+1.15)*(u+1.15)*3.-v*v*1.4)-.28*exp(-(u-1.35)*(u-1.35)*1.2-v*v*2.)); }
  if (uKrg.w>0.) { float d = (distance(p,uKrg.xy)-6.5*uKrg.z)/1.7; h += uKrg.w*exp(-d*d-uKrg.z*.45); } return h; }\n`;
/** ta sama woda dla fizyki; st: { x, z, R, moc, t, px, pz, wir, gla, krg } */
export function wysokosc(st, x, z) {
  const e = Math.hypot(x - st.x, z - st.z) / st.R; let g = e < .55 ? 1 : e > .97 ? 0 : 1 - ((e - .55) / .42) ** 2 * (3 - 2 * (e - .55) / .42), h = 0; if (g <= 0) return 0; if (st.moc > 0) { for (const q of FAL) h += (2 * Math.exp(Math.sin((x * q.x + z * q.z) * q.k - st.t * q.w + q.f) - 1) - .9316) * q.a; h *= (.72 + .28 * Math.sin(x * .043 + z * .037 - .3 * st.t)) * st.moc; }
  const W = st.wir, L = st.gla, K = st.krg; for (let i = 0; i < NW * 4; i += 4) { const m = W[i + 3]; if (!m) continue; const d = Math.hypot(x - W[i], z - W[i + 1]) / W[i + 2]; if (d > 2.6) continue; if (m > 0) { const u = Math.min(Math.max((1.6 - d) / .9, 0), 1); h -= m / (1 + d * d * 9.8) * u * u * (3 - 2 * u); } else h -= m * Math.exp(-d * d); }
  for (let i = 0; i < NG * 4; i += 4) { const m = L[i + 3]; if (m <= 0) continue; const a = (x - L[i]) / L[i + 2], b = (z - L[i + 1]) / L[i + 2]; if (a * a + b * b > 12) continue; const u = a * st.px + b * st.pz, v = -a * st.pz + b * st.px; h += m * (.34 * Math.exp(-((u + 1.15) ** 2) * 3 - v * v * 1.4) - .28 * Math.exp(-((u - 1.35) ** 2) * 1.2 - v * v * 2)); }
  if (K[3] > 0) { const d = (Math.hypot(x - K[0], z - K[1]) - 6.5 * K[2]) / 1.7; if (Math.abs(d) < 3) h += K[3] * Math.exp(-d * d - K[2] * .45); } return h * g; }
const zast = (s, L) => { for (const [a, b] of L) { if (s.split(a).length !== 2) throw Error('fale: ' + a.slice(0, 40)); s = s.replace(a, () => b); } return s; };
/** woda płata wokół pontonu: ten sam shader Narwi plus grzbiety, piana i światło przechodzące przez falę */
export const wodaFal = S => ({
  vs: /* glsl */`#define dno_ 1
precision highp float; attribute vec3 aPosition; uniform mat4 matrix_viewProjection; uniform highp sampler2D uTeH; uniform vec4 uTe; varying vec3 vP; varying vec3 vN; varying vec2 vUv; varying vec2 vLm; varying vec4 vC; varying vec3 vR; varying vec4 vFa;
${FALE}${MIEJSCA}
float gle(vec2 q){ vec2 a = (q-uTe.xy)*.5; if (a.x<0.||a.y<0.||a.x>uTe.z-2.||a.y>uTe.w-2.) return -3.; ivec2 i = ivec2(a); vec2 f = fract(a); return mix(mix(texelFetch(uTeH,i,0).r,texelFetch(uTeH,i+ivec2(1,0),0).r,f.x),mix(texelFetch(uTeH,i+ivec2(0,1),0).r,texelFetch(uTeH,i+ivec2(1,1),0).r,f.x),f.y); }
void main(void){ vec2 p = uFal.xy+aPosition.xz*uFal.z; float g = (1.-smoothstep(.55,.97,length(aPosition.xz)))*smoothstep(-.4,-2.2,gle(vec2(p.x,-p.y))); vec3 f = fale(p); float m = miejsca(p), e = .3; vec2 d = vec2(miejsca(p+vec2(e,0.))-m,miejsca(p+vec2(0.,e))-m)/e; vFa = vec4(f.x+m,f.yz+d,m)*g;
  vP = vec3(p.x,uPra.z+vFa.x,p.y); vN = vec3(0.,1.,0.); vUv = vLm = vec2(0.); vC = vec4(1.); vR = vec3(0.); gl_Position = matrix_viewProjection*vec4(vP,1.); }`,
  fs: zast(S.WATER, [['if (uFal.w>0.) { if (distance(w,uFal.xy)<uFal.z*.985) discard; }', ''], ['gr += fale(w).yz;', ''], ['void main(void){ gS = vR.x;', /* glsl */`varying vec4 vFa; uniform vec4 uWir[${NW}]; uniform vec4 uGla[${NG}]; uniform vec4 uSla[${NS}]; uniform vec4 uKrg;
//WARIANT
/** ile piany: grzbiety, skały z warkoczem, wiry i ślad za pontonem */
float piana(vec2 w, float a, inout vec2 gr){ vec2 u_ = w-uFaP.yz, pr = uPra.xy, bo = vec2(-pr.y,pr.x); float ns = vn(u_*1.3)*.42+vn(u_*3.7+a*.3)*.34+vn(u_*10.5)*.24, fa = max(uFal.w,.06), p = 0.;
  { float g = smoothstep(.34,1.0,vFa.x/fa+(vn(u_*.33+3.)-.5)*.7)*uFaP.w; p = g*smoothstep(.44,.70,ns+g*.16); vec2 s = vec2(dot(u_,pr)*.30,dot(u_,bo)*2.6); float zy = smoothstep(.60,.80,vn(s*1.3)*.6+vn(s*3.1+7.)*.4); p = max(p,zy*.13*uFaP.w*smoothstep(.35,.6,ns)); } // grzbiety i smugi z nurtem
  for (int i=0;i<${NG};i++){ vec4 k = uGla[i]; if (k.w<=0.) continue; vec2 d = w-k.xy; float r = length(d)/k.z; if (r>14.) continue; float u = dot(d,pr)/k.z, b = abs(dot(d,bo))/k.z, sz = .85+.13*max(u,0.), wr = smoothstep(sz,sz*.25,b)*smoothstep(-.2,.6,u)*exp(-u*.17), v = smoothstep(.34,.05,abs(b-.95-u*.30))*smoothstep(-1.1,-.6,u)*exp(-max(u,0.)*.24), o = smoothstep(1.75,1.05,r); vec2 s = vec2(dot(u_,pr)*.9,dot(u_,bo)*3.2); float nn = vn(s)*.30+vn(u_*2.1)*.22+vn(u_*6.3+a*.4)*.32+vn(u_*17.)*.22; p = max(p,min(k.w,1.)*.9*smoothstep(.46,.78,nn+max(max(o*.40,wr*.16),v*.20)-.06)*max(max(o,wr*.8),v)); gr += bo*sign(dot(d,bo))*v*.28*sin(b*16.-a*6.); }
  for (int i=0;i<${NW};i++){ vec4 k = uWir[i]; if (k.w<=0.) continue; vec2 d = w-k.xy; float r = length(d)/k.z; if (r>1.7) continue; float q = atan(d.y,d.x)+3.6*log(r+.08)+a*2.6, z = pow(.5+.5*sin(q*3.+vn(d*.7)*1.6),2.); float nz = vn(u_*1.9+d*.6)*.30+vn(vec2(q*2.4,r*11.))*.34+vn(d*7.+a)*.36; p = max(p,smoothstep(1.5,.35,r)*smoothstep(.50,.98,z*.42+nz*.78)*.85); gr += vec2(-d.y,d.x)/(length(d)+.1)*cos(q*3.)*.30*smoothstep(1.6,.6,r); }
  for (int i=0;i<${NS - 1};i++){ vec4 A = uSla[i], B = uSla[i+1]; if (A.w<=0.||B.w<=0.) continue; vec2 s = B.xy-A.xy, d = w-A.xy; float h0 = dot(d,s)/(dot(s,s)+1e-4), h = clamp(h0,0.,1.), l = length(d-s*h), T = mix(A.z,B.z,h), sz = .42+T*.55; if (l>max(sz*1.1,1.05+T*1.15)) continue; float m = mix(A.w,B.w,h)*exp(-T*.55); float nd = vn(u_*2.6)*.3+vn(u_*7.3+a*.5)*.36+vn(u_*19.)*.34; p = max(p,m*.86*smoothstep(sz*1.1,sz*.1,l)*smoothstep(.40,.74,nd+.13*exp(-T*2.))); float v = smoothstep(.30,.04,abs(l-.75-T*1.15))*smoothstep(.75,.25,abs(h0-.5)-.2); gr += normalize(d-s*h+1e-4)*v*m*.45; p = max(p,v*m*.42*smoothstep(.44,.72,nd)); }
  if (uKrg.w>0.) { float r = distance(w,uKrg.xy), d = abs(r-6.5*uKrg.z)/1.5; p = max(p,exp(-d*d)*exp(-uKrg.z*.5)*smoothstep(.34,.6,ns)); p = max(p,smoothstep(4.5,1.,r)*exp(-uKrg.z*.9)*smoothstep(.3,.55,ns)); }
  return p; }
void main(void){ gS = vR.x;`], ['vec3 n = normalize(vec3(-gr.x,1.,-gr.y));', 'gr = gr*.85+vFa.yz; pi = max(pi,piana(w,a,gr)); vec3 n = normalize(vec3(-gr.x,1.,-gr.y));'], ['uReflVP*vec4(vP,1.)', 'uReflVP*vec4(vP.x,uPra.z,vP.z,1.)'], ['abs(dot(vP,uMir.xyz)+uMir.w)', 'abs(dot(vec3(vP.x,uPra.z,vP.z),uMir.xyz)+uMir.w)'],
    ['clamp(pi,0.,.85)); outC(fog(c,vP));', /* glsl */`clamp(pi,0.,.92)); { float fa = max(uFal.w,.3), gz = smoothstep(-.15,1.1,vFa.x/fa), bk_ = pow(1.-clamp(v.y,0.,1.),2.); vec3 pr_ = envDiff(vP,vec3(0.,1.,0.))*vec3(.010,.060,.046)*gz*(.35+bk_);
#ifdef DZIENNA
      pr_ = (envDiff(vP,vec3(0.,1.,0.))*.9+SLK*slonce(vP,vec3(0.,1.,0.))*(.35+1.5*pow(max(dot(-v,normalize(SLO*vec3(1.,.25,1.))),0.),3.)))*vec3(.018,.082,.056)*gz*(.30+bk_);
#endif
      c += pr_*(1.-clamp(pi,0.,1.)); } outC(fog(c,vP));`]]) });
/** okrągły płat siatki: gęsty przy pontonie, rzadszy dalej */
export function plat(pc, dev, N = 96, K = 144) { const P = [0, 0, 0], I = []; for (let i = 1; i <= N; i++) { const r = (i / N) ** 1.85; for (let j = 0; j < K; j++) { const a = (j + (i & 1) * .5) / K * 6.283185; P.push(Math.cos(a) * r, 0, Math.sin(a) * r); } } for (let j = 0; j < K; j++) I.push(0, 1 + (j + 1) % K, 1 + j); for (let i = 1; i < N; i++) for (let j = 0; j < K; j++) { const a = 1 + (i - 1) * K + j, b = 1 + (i - 1) * K + (j + 1) % K, c = 1 + i * K + j, d = 1 + i * K + (j + 1) % K; I.push(a, b, c, b, d, c); } const m = new pc.Mesh(dev); m.setPositions(new Float32Array(P)); m.setIndices(I); m.update(); return m; }
