// Wszystkie shadery próbki. Światło stałe pochodzi z lightmapy wypalonej w Blenderze,
// odbicia z sond (env) i z kamery lustrzanej (jezdnia), a reflektor motoru liczony jest na żywo.
export const COMMON = /* glsl */`
precision highp float;
#include "gammaPS"
#include "tonemappingPS"
uniform vec3 view_position;
uniform sampler2D uEnvS; uniform sampler2D uEnvB;
uniform float uTime; uniform vec3 uHeadPos; uniform vec3 uHeadDir; uniform vec3 uTrike; uniform vec2 uTrikeDir; uniform float uBrake;
float h11(float p){ p = fract(p*.1031); p *= p+33.33; p *= p+p; return fract(p); }
float h21(vec2 p){ vec3 q = fract(vec3(p.xyx)*.1031); q += dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
vec2 h22(vec2 p){ vec3 q = fract(vec3(p.xyx)*vec3(.1031,.1030,.0973)); q += dot(q,q.yzx+33.33); return fract((q.xx+q.yz)*q.zy); }
float vn(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y); }
const float ENVN = 6.; const float ENVD = 24.; const float ENVR = 6.;
vec3 envTap(sampler2D s, vec3 d, float k, float pad){
  vec2 uv = vec2(.5+atan(d.x,-d.z)*.15915494, clamp(.5+asin(clamp(d.y,-1.,1.))*.31830989, pad, 1.-pad));
  vec3 c = textureLod(s, vec2(uv.x,(uv.y+k)/ENVN), 0.).rgb; return c*c*ENVR; }
// odbicie z korektą perspektywy: ulica to korytarz 15 m szeroki
vec3 envDir(vec3 p, vec3 d, float k){ vec3 c = vec3(0.,1.6,-k*ENVD); vec3 b = (vec3(sign(d.x)*7.5, d.y>0.?16.:0., p.z+sign(d.z)*30.)-p)/(d+vec3(1e-5)); float t = min(max(b.x,.2),min(max(b.y,.2),max(b.z,.2))); return normalize(p+d*t-c); }
vec3 env(vec3 p, vec3 d, float rough){
  float f = clamp(-p.z/ENVD,0.,ENVN-1.001); float k = floor(f); float w = f-k;
  vec3 d0 = envDir(p,d,k), d1 = envDir(p,d,k+1.);
  vec3 b = mix(envTap(uEnvB,d0,k,.02),envTap(uEnvB,d1,k+1.,.02),w);
  if (rough > .6) return b;
  vec3 s = mix(envTap(uEnvS,d0,k,.003),envTap(uEnvS,d1,k+1.,.003),w);
  return mix(s,b,smoothstep(.05,.6,rough)); }
vec3 envDiff(vec3 p, vec3 n){ float f = clamp(-p.z/ENVD,0.,ENVN-1.001); float k = floor(f); return mix(envTap(uEnvB,n,k,.1),envTap(uEnvB,n,k+1.,.1),f-k); }
vec3 fog(vec3 c, vec3 p){
  vec3 v = p-view_position; float d = length(v); v /= d;
  float dens = 1.-exp(-d*(.0065+.004*exp(-max(p.y,0.)*.12)));
  vec3 fc = vec3(.040,.055,.110)+vec3(.17,.070,.15)*exp(-abs(v.y-.04)*7.)*(.6+.4*sin(p.z*.05));
  return mix(c,fc,dens); }
vec3 head(vec3 p, vec3 n, vec3 v, float gloss, vec3 alb, float f0){
  vec3 l = uHeadPos-p; float d2 = dot(l,l); l /= sqrt(d2); float c = dot(-l,uHeadDir); float spot = smoothstep(.80,.985,c);
  vec3 h = normalize(l+v); float nl = max(dot(n,l),0.); float sp = pow(max(dot(n,h),0.),gloss)*(gloss+8.)*.04*f0;
  return vec3(1.,.95,.86)*spot*nl*(alb+sp)*60./(1.+d2*.35); }
vec3 trikeGlow(vec3 p, vec3 n, vec3 alb){
  vec3 f = vec3(uTrikeDir.x,0.,uTrikeDir.y); vec3 l = uTrike+f*.1+vec3(0,.25,0)-p; float d2 = dot(l,l); vec3 c = vec3(.03,.75,1.)*.55*max(dot(n,normalize(l)),0.)/(.12+d2*2.2);
  l = uTrike-f*1.05+vec3(0,.7,0)-p; d2 = dot(l,l); c += vec3(1.,.015,.02)*(.5+2.2*uBrake)*max(dot(n,normalize(l)),0.)/(.3+d2*1.6); return c*alb; }
void outC(vec3 c){ gl_FragColor = vec4(gammaCorrectOutput(toneMap(max(c,vec3(0.)))),1.); }
`;
export const VS = /* glsl */`
attribute vec3 aPosition; attribute vec3 aNormal; attribute vec2 aUv0; attribute vec2 aUv1; attribute vec4 aColor;
uniform mat4 matrix_model; uniform mat4 matrix_viewProjection;
varying vec3 vP; varying vec3 vN; varying vec2 vUv; varying vec2 vLm; varying vec4 vC;
void main(void){ vec4 p = matrix_model*vec4(aPosition,1.); vP = p.xyz; vN = aNormal; vUv = aUv0; vLm = aUv1; vC = aColor*2.; gl_Position = matrix_viewProjection*p; }`;
const VARY = `varying vec3 vP; varying vec3 vN; varying vec2 vUv; varying vec2 vLm; varying vec4 vC;\n`;
const SURF = /* glsl */`
uniform sampler2D uTex; uniform sampler2D uNrm; uniform sampler2D uLm; uniform float uLmR; uniform float uBump;
vec3 lm(){ vec3 c = texture2D(uLm,vLm).rgb; return c*c*uLmR; }
vec3 nmap(vec3 n, vec3 t){ vec3 q1=dFdx(vP),q2=dFdy(vP); vec2 a=dFdx(vUv),b=dFdy(vUv); float s = sign(a.x*b.y-b.x*a.y);
  vec3 T = (q1*b.y-q2*a.y)*s, B = (q2*a.x-q1*b.x)*s; T = normalize(T+1e-9-n*dot(n,T)); B = normalize(B+1e-9-n*dot(n,B)); vec2 m=(t.xy*2.-1.)*uBump; return normalize(n+T*m.x+B*m.y); }
`;
export const WALL = COMMON + VARY + SURF + /* glsl */`
void main(void){
  vec2 uv = vec2(vUv.x,-vUv.y); vec3 t = texture2D(uTex,uv).rgb; vec3 nr = texture2D(uNrm,uv).rgb; vec3 alb = pow(t,vec3(2.2))*vC.rgb;
  vec3 g = normalize(vN); vec3 n = nmap(g,nr); vec3 v = normalize(view_position-vP);
  float wet = clamp(.45+.5*vn(vec2(vP.z*1.7+vP.x,vP.y*.35))-.03*vP.y+max(g.y,0.)*.5,0.,1.);
  alb *= mix(1.,.62,wet); float r = clamp(nr.b*mix(1.,.5,wet),.08,1.);
  vec3 L = lm(); L *= clamp(1.+1.1*(dot(n,normalize(v+vec3(0,.35,0)))-dot(g,normalize(v+vec3(0,.35,0)))),.45,1.7);
  float F = .04+(1.-r)*.75*pow(1.-max(dot(n,v),0.),5.); vec3 c = alb*L;
  float lum = dot(L,vec3(.3,.6,.1));
  c += env(vP,reflect(-v,n),r)*F*(1.-r*.75)*clamp(lum*2.+.25,0.,1.);
  c += head(vP,n,v,24.,alb,.25*(1.-r))+trikeGlow(vP,n,alb);
  outC(fog(c,vP)); }`;
export const ROAD = COMMON + VARY + SURF + /* glsl */`
uniform sampler2D uPud; uniform sampler2D uRefl; uniform mat4 uReflVP; uniform float uPave;
vec2 rip(vec2 p, float t){ vec2 i=floor(p), f=fract(p)-.5; vec2 r = h22(i+floor(t+h21(i))*7.13); float ph = fract(t+h21(i)); vec2 o = f-(r-.5)*.55; float d = length(o); float w = d-ph*.42; float a = sin(w*62.)*smoothstep(.075,0.,abs(w))*(1.-ph)*(1.-ph); return o/(d+.001)*a; }
void main(void){
  vec2 uv = vec2(vUv.x,-vUv.y); vec3 t = texture2D(uTex,uv).rgb; vec3 nr = texture2D(uNrm,uv).rgb; vec3 alb = pow(t,vec3(2.2))*vC.rgb;
  vec3 g = normalize(vN); vec3 n = nmap(g,nr); vec3 toV = view_position-vP; float dist = length(toV); vec3 v = toV/dist; vec2 w = vP.xz; float up = step(.7,g.y);
  float ph = texture2D(uPud,w*.052).r+.22*(texture2D(uPud,w*.19+.3).r-.5);
  float edge = mix(smoothstep(3.1,4.5,abs(w.x))*.10+.05*exp(-pow((abs(w.x)-1.6)*1.7,2.)),0.,uPave);
  float water = smoothstep(.565,.68,ph+edge-uPave*.02)*up; float damp = smoothstep(.30,.58,ph+edge+uPave*.06);
  if (uPave<.5) { // pasy, przejście dla pieszych
    float wear = smoothstep(.30,.62,vn(w*9.)*.45+vn(w*2.3)*.55); float dash = step(abs(w.x),.07)*step(fract(-w.y/6.),.5); float ed = step(abs(abs(w.x)-4.12),.06);
    float zb = step(fract(w.x/1.0+.25),.5)*step(abs(w.x),3.9)*(step(abs(w.y+52.),1.7)+step(abs(w.y+104.),1.7)); alb = mix(alb,vec3(.52,.5,.46),clamp(dash+ed+zb,0.,1.)*wear*.8); }
  alb *= mix(.95,.55,damp)*mix(1.,.55,uPave);
  float near = 1.-smoothstep(9.,26.,dist); vec2 rp = near>0. ? (rip(w*2.6,uTime*1.25)+rip(w*4.1+7.7,uTime*1.55)+.6*rip(w*6.7+3.1,uTime*1.8))*near : vec2(0.);
  vec2 wob = (vec2(vn(w*3.+uTime*.7),vn(w*3.-uTime*.6+9.))-.5)*.012;
  vec3 nw = normalize(vec3(rp.x*.12+wob.x,1.,rp.y*.12+wob.y));
  vec3 nd = normalize(mix(n,g,.35)+vec3(rp.x*.05,0.,rp.y*.05)); n = normalize(mix(nd,nw,water)); float r = mix(mix(.42,.24,damp),.02,water);
  // odbicie z kamery lustrzanej, rozmyte i rozciągnięte w pionie zależnie od szorstkości
  vec4 q = uReflVP*vec4(vP,1.); vec2 ruv = q.xy/q.w*.5+.5; float persp = 1./(1.+dist*.09);
  ruv += (n.xz-g.xz)*vec2(.55,.75)*mix(.42,1.,water)*persp; vec3 R = vec3(0.); float lod = mix(log2(1.+r*42.),0.,water); float st = r*.62*(.35+persp); float j = h21(gl_FragCoord.xy)-.5; float ws = 0.;
  for (int i=0;i<6;i++){ float k = (float(i)+j*.9)/5.*2.-1.; float a = exp(-k*k*1.6); vec2 u2 = ruv+vec2(0.,k*st); vec3 s = textureLod(uRefl,clamp(u2,.002,.998),lod).rgb; R += min(s,vec3(14.))*a; ws += a; }
  R /= ws; float nv = max(dot(n,v),0.); float F = mix(.085,.06,water)+(1.-r*.75)*pow(1.-nv,3.4)*1.05;
  vec3 L = lm(); float occ = 1.; { vec3 d3 = vP-uTrike; vec2 f = uTrikeDir; vec2 lp = vec2(d3.x*f.y-d3.z*f.x, dot(d3.xz,f)); vec2 e = abs(lp-vec2(0.,.1))-vec2(.34,.85); float sd = length(max(e,0.))+min(max(e.x,e.y),0.); occ = mix(.12,1.,smoothstep(-.25,.42,sd)); }
  vec3 c = alb*L*occ*clamp(.55+.75*dot(n,normalize(v+vec3(0,1.2,0))),.3,1.4);
  c += R*F*(up>.5?1.:.25)*mix(occ,1.,.6);
  c += head(vP,n,v,mix(30.,260.,water),alb*1.6,mix(.35,.5,water))+trikeGlow(vP,n,alb*1.7+.012);
  outC(fog(c,vP)); }`;
export const GLASS = COMMON + VARY + /* glsl */`
uniform sampler2D uRooms;
void main(void){
  vec3 n = normalize(vN); vec3 d = normalize(vP-view_position); vec3 rd = vec3(-d.z,d.y,max(dot(d,-n),.02)); vec2 S = vLm; float shop = step(.5,vC.a); float dp = mix(3.0,2.3,shop);
  float ext = mix(1.,1.9,shop); vec3 lo = vec3(-ext,mix(-.95,-.45,shop),0.), hi = vec3(S.x+ext,S.y+.35,dp); vec3 o = vec3(vUv,0.);
  vec3 t3 = (mix(lo,hi,step(vec3(0.),rd))-o)/rd; float t = min(t3.x,min(t3.y,t3.z)); vec3 h = o+rd*t; vec2 q = (h.xy-lo.xy)/(hi.xy-lo.xy);
  float seed = h21(floor(vP.yz*.35)+vC.rg*9.); vec3 wall = mix(vec3(.55,.42,.30),vec3(.40,.48,.46),step(.6,seed)); vec3 c;
  if (t3.z<=t+1e-4){ float k = floor(vC.g*8.); vec2 cell = vec2(mod(k,4.),floor(k/4.)); vec2 a = vec2(q.x*mix(1.,min(1.,(hi.x-lo.x)/3.6),shop),1.-q.y); c = pow(texture2D(uRooms,(cell+clamp(a,.01,.99))/vec2(4.,2.)).rgb,vec3(2.2))*1.25; }
  else if (t3.y<=t+1e-4){ if (rd.y>0.) { float lamp = smoothstep(.16,.10,abs(q.x-.5))*step(.15,h.z/dp)*step(h.z/dp,.85); c = vec3(.5,.46,.4)+lamp*vec3(5.); } else { vec2 f = floor(h.xz*2.5); c = mix(vec3(.10,.07,.05),vec3(.17,.12,.09),mod(f.x+f.y,2.)); } }
  else { c = wall*.7; float sh = step(fract(h.y*2.4),.08); c = mix(c,vec3(.09,.06,.04),sh*shop); float fd = shop*(1.-sh)*.5*(1.-smoothstep(8.,26.,length(vP-view_position))); vec3 hc = vec3(h21(floor(h.zy*vec2(6.,2.4))),h21(floor(h.zy*vec2(6.,2.4))+3.),h21(floor(h.zy*vec2(6.,2.4))+7.)); c = mix(c,hc*hc*vec3(.75,.5,.38)*step(fract(h.y*2.4),.35+.55*hc.x),fd*1.8*step(.15,fract(h.z*6.))); }
  vec3 tint = mix(vec3(.55,.8,1.),vec3(1.,.66,.36),vC.b); float depth = 1.-.5*h.z/dp; c *= tint*vC.r*depth*mix(1.3,1.5,shop);
  if (shop<.5){ float e = min(vUv.x,S.x-vUv.x)/S.x; float cw = .13+.22*seed; float f = smoothstep(cw+.02,cw,e+.012*sin(vUv.y*9.)); float fold = .55+.45*sin(vUv.x*62.+sin(vUv.y*3.)); c = mix(c,mix(vec3(.75,.62,.42),vec3(.6,.25,.2),step(.55,seed))*tint*vC.r*fold*.62,f*.92); }
  // plakaty na szybie i odbicie ulicy
  vec3 r = reflect(d,normalize(n+vec3(0.,(vn(vP.zy*2.)-.5)*.02,(vn(vP.zy*2.+5.)-.5)*.03))); float F = .05+.85*pow(1.-max(dot(-d,n),0.),5.);
  float drops = smoothstep(.80,.95,vn(vP.zy*vec2(34.,26.)))*.35; c = c*(1.-F)*(1.-drops*.4)+env(vP,r,.05)*(F+drops*.15);
  outC(fog(c,vP)); }`;
export const SIGN = COMMON + VARY + /* glsl */`
uniform sampler2D uTex;
void main(void){ vec3 t = texture2D(uTex,vUv).rgb; vec3 c = pow(t,vec3(2.1)); float s = vC.g; float fl = 1.; if (s>.86) { float k = floor(uTime*14.); fl = mix(1.,.25,step(.80,h11(k+s*91.))*step(.55,h11(floor(uTime*.7)+s*13.))); }
  float l = max(c.r,max(c.g,c.b)); vec3 v = normalize(view_position-vP); vec3 n = normalize(vN); c = c*(1.6+4.6*l*l)*fl; c += env(vP,reflect(-v,n),.15)*(.04+.5*pow(1.-max(dot(n,v),0.),5.)); outC(fog(c,vP)); }`;
export const GLOW = COMMON + VARY + /* glsl */`
void main(void){ vec3 v = normalize(view_position-vP); float f = max(dot(normalize(vN),v),0.); vec3 c = vC.rgb*vC.rgb*vC.a*mix(2.2,6.5,f*f); c += vC.a*f*f*f*.9*max(vC.r,max(vC.g,vC.b)); outC(fog(c,vP)); }`;
// drugi plan (tools/miasto.py): vC.a = 0 goła ściana, .5 neon, 1 elewacja, 1.5 lampa ostrzegawcza; vUv = metry, vLm = wymiary ściany
export const TOWER = COMMON + VARY + /* glsl */`
float box1(float f, float a, float b, float p){ return clamp((f-a)/p+.5,0.,1.)*clamp((b-f)/p+.5,0.,1.); }
vec3 dusk(vec3 n){ // łuna ulicy od dołu, chłodne niebo od góry, jaśniejsza strona zwrócona ku ulicy
  float side = max(-n.x*sign(vP.x),0.); float low = exp(-max(vP.y-12.,0.)*.030);
  return vec3(.62,.20,.46)*low*(.22+.60*side)+vec3(.10,.15,.34)*(.30+.35*side+.5*max(n.y,0.))+vec3(.30,.12,.10)*max(-n.y,0.)*low; }
void main(void){
  vec3 n = normalize(vN); vec3 amb = dusk(n); vec3 c; float k = floor(vC.a*2.+.5);
  if (k<.5) c = vC.rgb*amb*(.85+.3*vn(vP.xy*.8+vP.z));
  else if (k<1.5) c = vC.rgb*vC.rgb*5.+vC.rgb*.4;
  else if (k>2.5) c = vec3(1.,.05,.03)*(.25+5.*smoothstep(.55,.95,sin(uTime*2.4+vC.r*6.28)));
  else {
    float seed = floor(vC.r*127.+.5), st = floor(vC.g*5.); float bal = step(3.5,st), klat = step(2.5,st)*(1.-bal), szk = step(1.5,st)*step(st,2.5), biu = step(.5,st)*step(st,1.5);
    vec2 cs = biu>.5?vec2(1.9,3.7):szk>.5?vec2(1.5,3.5):klat>.5?vec2(2.3,2.8):bal>.5?vec2(3.,2.9):vec2(2.9,2.9);
    vec2 g = vUv/vLm*max(floor(vLm/cs+.5),1.); vec2 i = floor(g), f = fract(g), p = max(fwidth(g),.02); float id = seed*3.7+floor(vN.x+.5)*17.;
    float r = h21(i+id), r2 = h21(i*1.7+id+31.), r3 = h21(i+id*2.+57.), fl = h21(vec2(i.y,id));
    // tynk, zacieki, spoiny płyt i linie stropów
    vec3 alb = seed<38.?vec3(.23,.19,.18):seed<70.?vec3(.17,.19,.23):seed<100.?vec3(.25,.14,.11):vec3(.14,.20,.20); alb = mix(alb,vec3(.07,.09,.13),szk);
    alb *= (.72+.4*vn(vec2(vUv.x*.9,vUv.y*.10)+seed))*(.9+.25*h21(floor(i/vec2(2.,1.))+id+5.)*klat);
    alb *= 1.-.45*box1(f.y,-.1,.06,p.y)*(1.-bal)-.25*box1(f.x,-.1,.03,p.x)*(1.-biu)*(1.-bal);
    c = alb*amb;
    // okno: osobny kształt dla każdego stylu
    vec2 lo = vec2(.24,.30), hi = vec2(.76,.80);
    if (biu>.5) { lo = vec2(.04,.34); hi = vec2(.96,.84); } else if (szk>.5) { lo = vec2(.07,.10); hi = vec2(.93,.93); } else if (klat>.5) { lo = vec2(.14+.22*r2,.28); hi = vec2(.62+.28*r3,.62+.22*r2); } else if (bal>.5) { lo = vec2(.06,.36); hi = vec2(.94,.95); }
    float w = box1(f.x,lo.x,hi.x,p.x)*box1(f.y,lo.y,hi.y,p.y); vec2 q = clamp((f-lo)/(hi-lo),0.,1.);
    // które okna świecą: biura całymi piętrami, mieszkania osobno
    float dens = vC.b*mix(1.,.35+1.3*step(.55,fl)*step(.25,h21(vec2(floor(i.x/4.),i.y+id))),max(biu,szk*.8)); float on = step(1.-dens,r);
    vec3 warm = mix(vec3(1.,.42,.12),vec3(1.,.66,.32),r2), cold = mix(vec3(.50,.76,1.),vec3(.72,.95,.92),r2); float cool = mix(step(.78,r3),step(.35,h21(vec2(floor(i.y/3.),seed))),max(biu,szk)); vec3 lc = mix(warm,cold,cool); lc = mix(lc,vec3(1.,.16,.45),step(.965,r3)*(1.-biu)); 
    float dim = .16+.85*r2*r2; float tv = step(.93,r2)*(1.-biu)*(1.-szk); dim *= 1.-tv*.45*h11(floor(uTime*5.)+r*50.);
    // zasłony, żaluzje, sufit jaśniejszy od podłogi, słupek okienny
    float blind = step(q.y,1.-.75*step(.55,r3)*fract(r3*7.)); float cur = 1.-.55*step(.5,r)*step(q.x,.28); float inside = (.55+.55*q.y)*mix(.42,1.,blind)*cur; float mul = 1.-.75*box1(q.x,.47,.53,p.x/(hi.x-lo.x))*(1.-szk)*(1.-biu);
    vec3 gl = vec3(.010,.014,.026)+amb*.05; gl = mix(gl,lc*dim*inside*1.5,on);
    c = mix(c,gl*mul,w); c += lc*on*dim*.05*(1.-w)*(1.-szk); // poświata wokół okna
    if (bal>.5) { float rail = box1(f.y,.02,.34,p.y); c = mix(c,alb*amb*1.5+vec3(.004),rail); c *= 1.-.5*box1(f.y,.34,.37,p.y); }
    // świecący pion klatki schodowej na blokach
    if (st<.5) { float col = floor(max(floor(vLm.x/cs.x+.5),1.)*.5); float s1 = box1(g.x,col+.30,col+.70,p.x); c = mix(c,vec3(.85,.80,.55)*(.12+.20*step(.25,fl))*box1(f.y,.12,.88,p.y),s1*step(8.,vLm.x)); }
  }
  // dodatkowa mgła deszczowa rozdziela plany: gęstsza dalej i niżej
  float d = length(vP-view_position); if (k>.5) c *= 1.+1.6*smoothstep(60.,220.,d); float hz = (1.-exp(-max(d-90.,0.)*.0030))*exp(-max(vP.y,0.)*.011); c = mix(c,vec3(.085,.045,.125),hz*(k>.5&&k<1.5||k>2.5?.35:.75));
  outC(fog(c,vP)); }`;
export const SKYV = `attribute vec3 aPosition; uniform mat4 matrix_model; uniform mat4 matrix_viewProjection; uniform vec3 view_position; varying vec3 vD; void main(void){ vD = aPosition; vec4 p = matrix_viewProjection*vec4(view_position+aPosition*400.,1.); gl_Position = vec4(p.xy,p.w*.99999,p.w); }`;
export const SKY = COMMON + /* glsl */`varying vec3 vD;
void main(void){ vec3 d = normalize(vD); vec2 q = d.xz/(abs(d.y)+.12); float n = vn(q*1.4+uTime*.012)*.55+vn(q*3.1-uTime*.02)*.3+vn(q*7.)*.15; float hz = exp(-max(d.y,0.)*3.6);
  vec3 c = mix(vec3(.010,.014,.034),vec3(.115,.055,.125),hz*.85); c *= .55+.95*n; c += vec3(.02,.05,.07)*hz*smoothstep(.5,.9,n); outC(c); }`;
// ---- motor i Łatka ----
export const RV = /* glsl */`
attribute vec3 aPosition; attribute vec3 aNormal; attribute vec4 aColor; uniform mat4 matrix_model; uniform mat4 matrix_viewProjection; uniform float uWave; uniform float uTime;
varying vec3 vP; varying vec3 vN; varying vec4 vC; varying vec3 vO;
void main(void){ vec3 o = aPosition; if (uWave>0.) { float k = max(o.z,0.); o.y += sin(uTime*17.-k*13.)*k*.14*uWave; o.x += sin(uTime*11.-k*9.+1.)*k*.20*uWave; }
  vec4 p = matrix_model*vec4(o,1.); vP = p.xyz; vN = mat3(matrix_model)*aNormal; vC = vec4(aColor.rgb*aColor.rgb,aColor.a); vO = aPosition; gl_Position = matrix_viewProjection*p; }`;
export const RIDER = COMMON + /* glsl */`
varying vec3 vP; varying vec3 vN; varying vec4 vC; varying vec3 vO; uniform vec4 uM; // szorstkość, metal, lakier, futro
void main(void){ vec3 n = normalize(vN); if (!gl_FrontFacing) n = -n; vec3 v = normalize(view_position-vP); vec3 alb = vC.rgb; float ao = vC.a*vC.a*.8+vC.a*.2; float r = uM.x;
  if (uM.z>.5){ // krople na lakierze
    vec3 a = abs(n); vec2 p = (a.y>a.x&&a.y>a.z?vO.xz:a.x>a.z?vO.zy:vO.xy)*46.; vec2 i = floor(p), f = fract(p)-.5; vec2 o = (h22(i)-.5)*.5; float s = .10+.20*h21(i+3.); vec2 e = f-o; float dd = length(e); float m = smoothstep(s,s*.7,dd)*step(.45,h21(i+9.)); n = normalize(n+(a.y>a.x&&a.y>a.z?vec3(e.x,0.,e.y):a.x>a.z?vec3(0.,e.y,e.x):vec3(e,0.))*m*3.2); }
  if (uM.w>.5){ float k = vn(vO.xy*vec2(210.,60.)+vO.z*90.)+vn(vO.zy*vec2(230.,70.)); alb *= .80+.2*k; n = normalize(n+(vec3(vn(vO.zy*170.),vn(vO.xz*150.),vn(vO.xy*160.))-.5)*.34); }
  float nv = max(dot(n,v),0.); vec3 D = envDiff(vP,n)*2.3+envDiff(vP,vec3(0,1,0))*.35*max(n.y,0.)+.012; vec3 c = alb*D*ao*(1.-uM.y); vec3 rf = reflect(-v,n); float so = mix(ao,1.,.25);
  vec3 F = mix(vec3(.04),alb,uM.y); F += (1.-F)*pow(1.-nv,5.)*(1.-r*.8); c += env(vP,rf,r)*F*so*(1.-uM.w*.7);
  if (uM.z>.5) c += env(vP,rf,.03)*(.045+.9*pow(1.-nv,5.))*so;
  if (uM.w>.5) c += envDiff(vP,normalize(n-v*.6))*pow(1.-nv,2.4)*.55*(alb+.05)*so;
  // światło latarni z góry: miękka krawędź
  float lp = pow(.5+.5*cos((vP.z-4.)*.4488),6.); vec3 lc = vec3(.6,.82,1.)*lp; vec3 ld = normalize(vec3(.15,1.,.12)); c += alb*(1.-uM.y)*lc*max(dot(n,ld),0.)*ao*.75+lc*pow(max(dot(n,normalize(ld+v)),0.),mix(16.,220.,1.-r))*(1.-r)*.9*so;
  outC(fog(c,vP)); }`;
export const RGLOW = COMMON + `varying vec3 vP; varying vec3 vN; varying vec4 vC; varying vec3 vO; void main(void){ vec3 c = vC.rgb; float red = step(c.g,.2)*step(.5,c.r); outC(c*mix(5.,2.6+7.*uBrake,red)); }`;
// ---- deszcz i rozbryzgi ----
export const RAINV = /* glsl */`
attribute vec3 aPosition; attribute vec2 aUv0; uniform mat4 matrix_viewProjection; uniform vec3 view_position; uniform vec3 uRainC; uniform vec3 uRainVel; uniform float uTime; uniform float uSplash; varying vec2 vUv; varying vec3 vP; varying float vA;
float h(float p){ p = fract(p*.1031); p *= p+33.33; p *= p+p; return fract(p); }
void main(void){ vUv = aUv0; vec3 p; if (uSplash<.5){ vec3 B = vec3(15.,9.,24.); vec3 s = aPosition; float sp = .85+.3*fract(s.x*17.3); p = s*B+vec3(.35,-10.5*sp,.0)*uTime; vec3 o = uRainC-vec3(B.x*.5,B.y*.42,B.z*.72); p = o+mod(p-o,B);
    vec3 dir = normalize(vec3(.35,-10.5*sp,0.)-uRainVel*.55); vec3 v = view_position-p; vec3 side = normalize(cross(dir,v)); p += dir*(aUv0.y-.5)*.42+side*(aUv0.x-.5)*.0075*(1.+length(v)*.09); vA = smoothstep(.4,1.6,length(v)); }
  else { float id = aPosition.x*997.; float t = uTime*3.2+aPosition.y; float k = floor(t); float f = fract(t); vec2 r = vec2(h(id+k*3.1),h(id*1.7+k*5.3)); p = vec3((r.x-.5)*14.6,0.,uRainC.z+3.-r.y*20.); p.y = abs(p.x)>4.6?.15:.005; vec3 v = view_position-p; vec3 side = normalize(vec3(v.z,0.,-v.x)); float sz = .05+.07*f; p += side*(aUv0.x-.5)*sz*1.6+vec3(0,aUv0.y*sz,0); vA = (1.-f)*(1.-f); }
  vP = p; gl_Position = matrix_viewProjection*vec4(p,1.); }`;
export const RAIN = COMMON + /* glsl */`varying vec2 vUv; varying vec3 vP; varying float vA; uniform float uSplash;
void main(void){ vec3 l = envDiff(vP,normalize(vP-view_position))*1.3+envDiff(vP,vec3(0,1,0))*.6+.03; vec3 hl = uHeadPos-vP; float d2 = dot(hl,hl); l += vec3(1.,.95,.86)*smoothstep(.86,.98,dot(normalize(-hl),uHeadDir))*9./(2.+d2); float a;
  if (uSplash<.5) a = (1.-abs(vUv.x*2.-1.))*smoothstep(0.,.3,vUv.y)*smoothstep(1.,.7,vUv.y)*.17; else { vec2 q = vec2(vUv.x*2.-1.,vUv.y); float d = length(q*vec2(1.,1.1)); a = (smoothstep(.16,0.,abs(d-.75))*.5+smoothstep(.12,0.,abs(q.x-.15*sin(vP.x*90.)))*step(q.y,.8)*.4)*(1.-q.y*.6)*.33; }
  gl_FragColor = vec4(gammaCorrectOutput(toneMap(l))*a*vA,1.); }`;
