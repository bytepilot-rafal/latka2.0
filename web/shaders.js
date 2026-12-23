// Wszystkie shadery próbki. Światło stałe pochodzi z lightmapy wypalonej w Blenderze,
// odbicia z sond (env) i z kamery lustrzanej (jezdnia), a reflektor motoru liczony jest na żywo.
export const COMMON = /* glsl */`
precision highp float; precision highp int;
#define NSON 22
#include "gammaPS"
#include "tonemappingPS"
uniform vec3 view_position;
uniform sampler2D uEnvS; uniform sampler2D uEnvB;
uniform float uTime; uniform vec3 uHeadPos; uniform vec3 uHeadDir; uniform vec3 uTrike; uniform vec2 uTrikeDir; uniform float uBrake; uniform float uCof; uniform vec4 uOgien; uniform vec4 uStrumien; // błysk z rur i łuna silników wodnych: położenie i moc
float h11(float p){ p = fract(p*.1031); p *= p+33.33; p *= p+p; return fract(p); }
float h21(vec2 p){ vec3 q = fract(vec3(p.xyx)*.1031); q += dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
vec2 h22(vec2 p){ vec3 q = fract(vec3(p.xyx)*vec3(.1031,.1030,.0973)); q += dot(q,q.yzx+33.33); return fract((q.xx+q.yz)*q.zy); }
float vn(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y); }
const float ENVR = 6.; uniform vec4 uSon[NSON]; uniform vec4 uSonD[NSON]; uniform float uSonS[NSON]; // pozycja i lewa szerokość, kierunek i prawa szerokość, droga
float gS; // położenie wzdłuż trasy, ustawiane na początku każdego shadera
vec3 envTap(sampler2D s, vec3 d, int k, float pad){
  vec2 uv = vec2(.5+atan(d.x,-d.z)*.15915494, clamp(.5+asin(clamp(d.y,-1.,1.))*.31830989, pad, 1.-pad));
  vec3 c = textureLod(s, vec2(uv.x,(uv.y+float(k))/float(NSON)), 0.).rgb; return c*c*ENVR; }
// odbicie z korektą perspektywy: ulica to korytarz o szerokości zmierzonej przy każdej sondzie
vec3 envDir(vec3 p, vec3 d, int k){ vec4 C = uSon[k], D = uSonD[k]; vec3 f = vec3(D.x,0.,D.y), rt = vec3(-D.y,0.,D.x), q = p-C.xyz; vec3 pl = vec3(dot(q,rt),q.y,dot(q,f)), dl = vec3(dot(d,rt),d.y,dot(d,f));
  vec3 b = (vec3(dl.x>0.?max(D.w,pl.x+.5):min(-C.w,pl.x-.5), d.y>0.?max(15.,pl.y+4.):min(-1.6,pl.y-.05), pl.z+sign(dl.z)*32.)-pl)/(dl+vec3(1e-5)); float t = min(max(b.x,.2),min(max(b.y,.2),max(b.z,.2))); return normalize(q+d*t); }
void sonda(out int k, out float w){ k = 0; for (int i=1;i<NSON-1;i++) if (gS>uSonS[i]) k = i; w = clamp((gS-uSonS[k])/(uSonS[k+1]-uSonS[k]),0.,1.); }
vec3 env(vec3 p, vec3 d, float rough){
  int k; float w; sonda(k,w); vec3 d0 = envDir(p,d,k), d1 = envDir(p,d,k+1);
  vec3 b = mix(envTap(uEnvB,d0,k,.02),envTap(uEnvB,d1,k+1,.02),w);
  if (rough > .6) return b;
  vec3 s = mix(envTap(uEnvS,d0,k,.003),envTap(uEnvS,d1,k+1,.003),w);
  return mix(s,b,smoothstep(.05,.6,rough)); }
vec3 envDiff(vec3 p, vec3 n){ int k; float w; sonda(k,w); return mix(envTap(uEnvB,n,k,.1),envTap(uEnvB,n,k+1,.1),w); }
vec3 fog(vec3 c, vec3 p){
  vec3 v = p-view_position; float d = length(v); v /= d;
  float dens = 1.-exp(-d*(.0034+.0034*exp(-max(p.y-view_position.y+2.,0.)*.10)));
  vec3 fc = vec3(.026,.034,.058)+vec3(.085,.052,.062)*exp(-abs(v.y-.04)*7.)*(.6+.4*sin(p.z*.05));
  return mix(c,fc,dens); }
float gW = .12; // jak szeroko światło reflektora zawija się na powierzchni
vec3 head(vec3 p, vec3 n, vec3 v, float gloss, vec3 alb, float f0){
  vec3 l = uHeadPos-p; float d2 = dot(l,l); l /= sqrt(d2); float c = dot(-l,uHeadDir); float spot = smoothstep(.80,.985,c);
  vec3 h = normalize(l+v); float nd = dot(n,l), nl = pow(clamp((nd+gW)/(1.+gW),0.,1.),1.+gW*1.3); float sp = pow(max(dot(n,h),0.),gloss)*(gloss+8.)*.04*f0*smoothstep(-.05,.15,nd); // reflektor ma swoją szerokość: światło miękko zawija się na krzywiznach
  return vec3(1.,.95,.86)*spot*nl*(alb+sp)*30./(8.+d2*.22)*smoothstep(.02,1.3,d2); }
vec3 trikeGlow(vec3 p, vec3 n, vec3 alb){
  vec3 f = vec3(uTrikeDir.x,0.,uTrikeDir.y); vec3 l = uTrike+f*.1+vec3(0,.25,0)-p; float d2 = dot(l,l); vec3 c = vec3(.03,.75,1.)*.55*max(dot(n,normalize(l)),0.)/(.12+d2*2.2);
  l = uTrike-f*1.05+vec3(0,.7,0)-p; d2 = dot(l,l); c += vec3(1.,.015,.02)*(.5+2.2*uBrake)*max(dot(n,normalize(l)),0.)/(.3+d2*1.6);
  if (uCof>0.){ l = uTrike-f*1.0+vec3(0,.74,0)-p; d2 = dot(l,l); l /= sqrt(d2); c += uCof*vec3(1.,.96,.88)*7.*smoothstep(.15,.75,dot(l,f))*max(dot(n,l),0.)/(.5+d2*.55); }
  if (uOgien.w>0.){ l = uOgien.xyz-p; d2 = dot(l,l); c += vec3(1.,.42,.10)*uOgien.w*(.25+.75*max(dot(n,normalize(l)),0.))/(.25+d2*.5); } if (uStrumien.w>0.){ l = uStrumien.xyz-p; d2 = dot(l,l); c += vec3(.05,.70,1.)*uStrumien.w*(.3+.7*max(dot(n,normalize(l)),0.))/(.4+d2*.6); } return c*alb; }
void outC(vec3 c){ gl_FragColor = vec4(gammaCorrectOutput(toneMap(max(c,vec3(0.)))),1.); }
`;
export const VS = /* glsl */`
attribute vec3 aPosition; attribute vec3 aNormal; attribute vec2 aUv0; attribute vec2 aUv1; attribute vec4 aColor; attribute vec3 aR;
uniform mat4 matrix_model; uniform mat4 matrix_viewProjection;
varying vec3 vP; varying vec3 vN; varying vec2 vUv; varying vec2 vLm; varying vec4 vC; varying vec3 vR;
void main(void){ vR = aR; vec4 p = matrix_model*vec4(aPosition,1.); vP = p.xyz; vN = aNormal; vUv = aUv0; vLm = aUv1; vC = aColor*2.; gl_Position = matrix_viewProjection*p; }`;
// ruchome części: przekształcenie obiektu w teksturze uDyn (kolumna = numer): 0 oś i rodzaj, 1 obrót albo kierunek i kąt zgięcia, 2 przesunięcie i jasność
const DYN_ = glow => VS.replace('uniform mat4 matrix_model;', 'attribute float aI; uniform highp sampler2D uDyn; vec3 obr(vec4 q, vec3 v){ return v+2.*cross(q.xyz,cross(q.xyz,v)+q.w*v); }\nuniform mat4 matrix_model;').replace('vP = p.xyz; vN = aNormal;', `int k = int(aI+.5); vec4 a = texelFetch(uDyn,ivec2(k,0),0), b = texelFetch(uDyn,ivec2(k,1),0), c = texelFetch(uDyn,ivec2(k,2),0); vec3 nn = aNormal;
  if (a.w<.5) { p.xyz = a.xyz+c.xyz+obr(b,p.xyz-a.xyz); nn = obr(b,nn); }
  else if (b.w!=0.) { float h = p.y-a.y, t = b.w*smoothstep(.10,1.25,h)+b.w*.35*smoothstep(1.,4.5,h); vec3 os = vec3(b.z,0.,-b.x); vec4 q = vec4(os*sin(t*.5),cos(t*.5)); vec3 o = a.xyz+vec3(0.,.62,0.); p.xyz = o+obr(q,p.xyz-o); nn = obr(q,nn); }
  vP = p.xyz; vN = nn;`).replace('vC = aColor*2.;', glow ? 'vC = aColor*2.; vC.rgb *= sqrt(c.w);' : 'vC = aColor*2.;');
export const VSD = DYN_(false), VSDG = DYN_(true);
// pływająca kładka i oba trapy: to samo wzór co w ruchome.js
export const VSM = VS.replace('uniform mat4 matrix_model;', 'uniform vec4 uMostA; uniform vec4 uMostB; float plyw(vec2 q){ float d = (q.y-uMostB.x)/2.4; return uMostA.x+uMostA.y*(q.y-209.)+uMostA.z*(q.x-306.5)-uMostA.w*exp(-d*d); }\nuniform mat4 matrix_model;').replace('vP = p.xyz; vN = aNormal;', 'vec2 q = vec2(p.x,-p.z); float t = clamp((224.-q.y)/6.,0.,1.), u = clamp((q.y-194.)/6.,0.,1.); p.y += q.y>218. ? plyw(vec2(q.x,218.))*t-uMostB.y*sin(3.14159*t) : q.y<200. ? plyw(vec2(q.x,200.))*u-uMostB.z*sin(3.14159*u) : plyw(q); vP = p.xyz; vN = normalize(aNormal+vec3(-uMostA.z*aNormal.y,0.,uMostA.y*aNormal.y));');
const VARY = `varying vec3 vP; varying vec3 vN; varying vec2 vUv; varying vec2 vLm; varying vec4 vC; varying vec3 vR;\n`;
const SURF = /* glsl */`
uniform sampler2D uTex; uniform sampler2D uNrm; uniform sampler2D uLm; uniform float uLmR; uniform float uBump;
uniform vec4 uLat[8]; // zepsute latarnie: x, z, jasność, promień plamy światła
float lat(){ float f = 1.; for (int i=0;i<8;i++) if (uLat[i].w>0.){ float d = distance(vP.xz,uLat[i].xy)/uLat[i].w; if (d<1.25) f *= mix(1.,mix(.20,uLat[i].z,smoothstep(.62,.30,d)),smoothstep(1.25,.75,d)); } return f; }
vec3 lm(){ vec3 c = texture2D(uLm,vLm).rgb; return c*c*uLmR*lat()+vec3(.075,.080,.105); }
vec3 nmap(vec3 n, vec3 t){ vec3 q1=dFdx(vP),q2=dFdy(vP); vec2 a=dFdx(vUv),b=dFdy(vUv); float s = sign(a.x*b.y-b.x*a.y);
  vec3 T = (q1*b.y-q2*a.y)*s, B = (q2*a.x-q1*b.x)*s; T = normalize(T+1e-9-n*dot(n,T)); B = normalize(B+1e-9-n*dot(n,B)); vec2 m=(t.xy*2.-1.)*uBump; return normalize(n+T*m.x+B*m.y); }
`;
export const WALL = COMMON + VARY + SURF + /* glsl */`
uniform float uWear;
void main(void){
  vec2 uv = vec2(vUv.x,-vUv.y); vec3 t = texture2D(uTex,uv).rgb; vec3 nr = texture2D(uNrm,uv).rgb; vec3 alb = pow(t,vec3(2.2))*vC.rgb;
  gS = vR.x; float ht = max(vP.y-vR.z,0.); vec3 g = normalize(vN); vec3 n = nmap(g,nr); vec3 v = normalize(view_position-vP);
  float wet = clamp(.45+.5*vn(vec2(vP.z*1.7+vP.x*1.3,vP.y*.35))-.03*ht+max(g.y,0.)*.5,0.,1.);
  if (uWear>0. && abs(g.y)<.5){ // zużycie: zacieki, brud od ziemi, rysy, odpadający tynk
    vec2 h = vec2(dot(vP.xz,vec2(g.z,-g.x)),ht); float dl = 1.-smoothstep(30.,70.,length(view_position-vP));
    float zc = smoothstep(.52,.88,vn(vec2(h.x*6.,h.y*.35+7.))*.6+vn(vec2(h.x*17.,h.y*.6))*.4)*(.3+.7*vn(vec2(h.x*.45,h.y*.22))); alb *= 1.-.44*zc*uWear;
    float bz = exp(-ht*1.7)*(.45+.55*vn(h*vec2(2.2,3.))); alb = mix(alb,alb*vec3(.40,.39,.32),bz*.85*uWear); alb *= .88+.24*vn(h*.55+3.);
    float rs = smoothstep(.012,0.,abs(vn(h*vec2(.9,.7))+.35*vn(h*3.7)-.68))*smoothstep(.48,.66,vn(h*.31+9.))*dl; alb *= 1.-.6*rs*uWear;
    float od = smoothstep(.700,.722,vn(h*.8+31.)*.72+vn(h*4.3)*.28)*smoothstep(3.2,.6,ht)*uWear; alb = mix(alb,vec3(.17,.125,.10)*(.7+.6*vn(h*9.)),od*.8); }
  alb *= mix(1.,.62,wet); float r = clamp(nr.b*mix(1.,.5,wet),.08,1.);
  vec3 L = lm(); L *= clamp(1.+1.1*(dot(n,normalize(v+vec3(0,.35,0)))-dot(g,normalize(v+vec3(0,.35,0)))),.45,1.7);
  float F = .04+(1.-r)*.75*pow(1.-max(dot(n,v),0.),5.); vec3 c = alb*L;
  float lum = dot(L,vec3(.3,.6,.1));
  c += env(vP,reflect(-v,n),r)*F*(1.-r*.75)*clamp(lum*2.+.25,0.,1.);
  c += head(vP,n,v,24.,alb,.25*(1.-r))+trikeGlow(vP,n,alb);
  outC(fog(c,vP)); }`;
// kępy liści: alfa z atlasu, światło (pierwiastek) w kolorze wierzchołka, lekkie kołysanie na wietrze
export const LEAFV = VS.replace('vP = p.xyz;', 'float fz = dot(p.xyz,vec3(.7,.9,.5)); p.xyz += vec3(sin(uTime*1.5+fz),.4*sin(uTime*2.3+fz*1.7),cos(uTime*1.2+fz*1.3))*.022; vP = p.xyz;').replace('uniform mat4 matrix_model;', 'uniform float uTime; uniform mat4 matrix_model;');
export const LEAF = COMMON + VARY + /* glsl */`
uniform sampler2D uTex;
void main(void){ vec4 t = texture2D(uTex,vUv); vec2 dx = dFdx(vUv)*vec2(1536.,512.), dy = dFdy(vUv)*vec2(1536.,512.); float lod = max(0.,.5*log2(max(dot(dx,dx),dot(dy,dy)))); if (t.a*(1.+.28*lod) < .46) discard;
  gS = vR.x; vec3 n = normalize(vN), v = normalize(view_position-vP); vec3 a = pow(t.rgb,vec3(2.2)); vec3 lc = vC.rgb*vC.rgb; lc = mix(vec3(dot(lc,vec3(.3,.6,.1))),lc,.84); lc /= 1.+1.9*max(lc.r,max(lc.g,lc.b)); float jas = dot(a,vec3(.33)); vec3 c = lc*a*4.6;
  vec3 alb = lc/(max(lc.r,max(lc.g,lc.b))+1e-4)*a*.32; float fr = pow(1.-abs(dot(n,v)),3.);
  float L = max(lc.r,max(lc.g,lc.b)); c += env(vP,reflect(-v,normalize(n+(a-.4)*.5)),.7)*(.02+.10*fr)*smoothstep(.25,.7,jas)*clamp(L*20.+.25,0.,1.); // mokry połysk
  c += head(vP,n*sign(dot(n,uHeadPos-vP)+1e-5),v,18.,alb,.12)+trikeGlow(vP,n,alb);
  outC(fog(c,vP)); }`;
export const ROAD = COMMON + VARY + SURF + /* glsl */`
uniform sampler2D uPud; uniform sampler2D uRefl; uniform mat4 uReflVP; uniform float uPave; uniform vec4 uMir; uniform float uZeb[5]; uniform vec4 uStu[7];
vec2 rip(vec2 p, float t){ vec2 i=floor(p), f=fract(p)-.5; vec2 r = h22(i+floor(t+h21(i))*7.13); float ph = fract(t+h21(i)); vec2 o = f-(r-.5)*.55; float d = length(o); float w = d-ph*.42; float a = sin(w*62.)*smoothstep(.075,0.,abs(w))*(1.-ph)*(1.-ph); return o/(d+.001)*a; }
void main(void){
  vec2 uv = vec2(vUv.x,-vUv.y); vec3 t = texture2D(uTex,uv).rgb; vec3 nr = texture2D(uNrm,uv).rgb; vec3 alb = pow(t,vec3(2.2))*vC.rgb;
  gS = vR.x; vec3 g = normalize(vN); vec3 n = nmap(g,nr); vec3 toV = view_position-vP; float dist = length(toV); vec3 v = toV/dist; vec2 w = vP.xz; float up = step(.7,g.y);
  float ph = texture2D(uPud,w*.052).r+.22*(texture2D(uPud,w*.19+.3).r-.5);
  float edge = mix((smoothstep(3.1,4.5,abs(vR.y))*.10+.05*exp(-pow((abs(vR.y)-1.6)*1.7,2.)))*step(abs(vR.y),4.6),0.,uPave);
  float water = smoothstep(.565,.68,ph+edge-uPave*.02)*up; float damp = smoothstep(.30,.58,ph+edge+uPave*.06);
  if (uPave<.5) { // pasy, przejście dla pieszych
    float wear = smoothstep(.30,.62,vn(w*9.)*.45+vn(w*2.3)*.55); float dash = step(abs(vR.y),.09)*step(fract(vR.x/6.),.5); float zb = 0.; for (int i=0;i<5;i++) zb += step(abs(vR.x-uZeb[i]),1.5); zb = min(zb,1.); dash *= 1.-zb; zb *= step(fract(vR.y/1.25+.25),.5)*step(abs(vR.y),4.3);
    alb = mix(alb,vec3(.52,.5,.46),clamp(dash+zb,0.,1.)*step(abs(vR.y),4.6)*wear*.8); }
  float lisc = 0.;
  if (up>.5 && dist<70.) { float da = 1.-smoothstep(35.,70.,dist), kr = uPave<.5 ? smoothstep(3.55,4.45,abs(vR.y))*step(abs(vR.y),4.65) : .30*smoothstep(.52,.78,vn(w*.42+40.)); float wl = 0.;
    if (uPave<.5 && abs(vR.y)<4.65) { // łaty w asfalcie ze smołowanym brzegiem, spękania, włazy
      float c0 = floor(vR.x/17.); vec2 hh = h22(vec2(c0,3.7)), pc = vec2((c0+.3+.4*hh.x)*17.,(hh.y-.5)*5.2), hs = vec2(.9+2.8*h21(vec2(c0,1.)),.45+.95*h21(vec2(c0,2.))); vec2 e = abs(vR.xy-pc)-hs+(vn(w*7.)-.5)*.06; float sd = max(e.x,e.y), jest = step(.3,h21(vec2(c0,9.))); float in1 = smoothstep(.02,-.02,sd)*jest;
      alb *= mix(1.,.62+.36*h21(vec2(c0,5.))+.12*(vn(w*24.)-.5),in1*da); float sm = exp(-abs(sd)*34.)*jest*da; alb *= 1.-.72*sm; n = normalize(mix(n,g,sm*.7));
      float pk = smoothstep(.018,0.,abs(vn(w*1.15)+.5*vn(w*3.4)-.76))*smoothstep(.46,.64,vn(w*.23+17.))*(1.-in1)*da; alb *= 1.-.66*pk; ph -= .05*in1;
      for (int i=0;i<7;i++){ vec2 q = w-uStu[i].xy; float d = length(q); if (d<.62){ float zl = smoothstep(.335,.325,d); vec2 q2 = q*15.; vec2 f2 = fract(q2)-.5; float gu = smoothstep(.40,.30,max(abs(f2.x),abs(f2.y)))*step(d,.27); float ob = smoothstep(.022,.0,abs(d-.33)); alb = mix(alb,vec3(.05,.047,.045)*(1.+.9*gu),zl); alb *= 1.-.85*ob; alb = mix(alb,vec3(.045,.045,.044),smoothstep(.62,.55,d)*(1.-zl)*.55); n = normalize(n+vec3(f2.x,0.,f2.y)*gu*.5*zl); wl = max(wl,zl); } } }
    alb = mix(alb,vec3(.050,.040,.026),kr*(.30+.55*vn(w*4.6))*da); // muł przy krawężniku i w fugach
    float gl = 1.-smoothstep(16.,34.,dist); if (gl>0.) for (int k=0;k<2;k++){ // mokre liście
      vec2 c = w*(6.2+float(k)*2.6)+float(k)*13.7, i = floor(c); float gest = (uPave<.5?.02+.50*kr*kr:.035+.30*kr)*(.35+1.3*vn(w*.8+float(k)*5.)); if (h21(i+11.)<gest){ vec2 o = h22(i+3.); float a = o.x*6.28; vec2 f = fract(c)-.5-(o-.5)*.45; f = mat2(cos(a),-sin(a),sin(a),cos(a))*f; f.y += f.x*f.x*.8; float l = length(f*vec2(2.5,5.2+2.*o.y)); float m = smoothstep(1.,.86,l+.10*sin(atan(f.y,f.x)*7.))*gl; vec3 kl = mix(mix(vec3(.17,.082,.018),vec3(.19,.125,.026),o.y),vec3(.085,.04,.018),step(.62,h21(i+29.))); kl *= .75+.5*smoothstep(.0,.10,abs(f.y)); alb = mix(alb,kl/mix(1.55,.72,uPave)*1.35,m*(1.-wl)); lisc = max(lisc,m); } }
    water *= 1.-.75*lisc; }
  alb *= mix(.95,.55,damp)*mix(1.55,.72,uPave);
  float near = 1.-smoothstep(9.,26.,dist); vec2 rp = near>0. ? (rip(w*2.6,uTime*1.25)+rip(w*4.1+7.7,uTime*1.55)+.6*rip(w*6.7+3.1,uTime*1.8))*near : vec2(0.);
  vec2 wob = (vec2(vn(w*3.+uTime*.7),vn(w*3.-uTime*.6+9.))-.5)*.012;
  vec3 nw = normalize(vec3(rp.x*.12+wob.x,1.,rp.y*.12+wob.y));
  vec3 nd = normalize(mix(n,g,.35)+vec3(rp.x*.05,0.,rp.y*.05)); n = normalize(mix(nd,nw,water)); float r = mix(mix(.42,.24,damp),.02,water);
  // odbicie z kamery lustrzanej, rozmyte i rozciągnięte w pionie zależnie od szorstkości
  vec4 q = uReflVP*vec4(vP,1.); vec2 ruv = q.xy/q.w*.5+.5; float persp = 1./(1.+dist*.09);
  vec2 bk = normalize(v.xz+1e-5), dn = n.xz-g.xz; ruv += vec2(dot(dn,vec2(bk.y,-bk.x)),dot(dn,bk))*vec2(.55,.75)*mix(.42,1.,water)*persp; vec3 R = vec3(0.); float lod = mix(log2(1.+r*42.),0.,water); float st = r*.62*(.35+persp); float j = h21(gl_FragCoord.xy)-.5; float ws = 0.;
  for (int i=0;i<6;i++){ float k = (float(i)+j*.9)/5.*2.-1.; float a = exp(-k*k*1.6); vec2 u2 = ruv+vec2(0.,k*st); vec3 s = textureLod(uRefl,clamp(u2,.002,.998),lod).rgb; R += min(s,vec3(14.))*a; ws += a; }
  R /= ws; float mw = 1.-smoothstep(.10,.55,abs(dot(vP,uMir.xyz)+uMir.w)); if (mw<.999) R = mix(env(vP,reflect(-v,normalize(mix(g,n,.6))),max(r,.05)),R,mw); float nv = max(dot(n,v),0.); float F = mix(.085,.06,water)+(1.-r*.75)*pow(1.-nv,3.4)*1.05;
  vec3 L = lm(); float occ = 1.; { vec3 d3 = vP-uTrike; vec2 f = uTrikeDir; vec2 lp = vec2(d3.x*f.y-d3.z*f.x, dot(d3.xz,f)); vec2 e = abs(lp-vec2(0.,.1))-vec2(.34,.85); float sd = length(max(e,0.))+min(max(e.x,e.y),0.); occ = mix(.12,1.,smoothstep(-.25,.42,sd)); }
  vec3 c = alb*L*occ*clamp(.55+.75*dot(n,normalize(v+vec3(0,1.2,0))),.3,1.4);
  c += R*F*(up>.5?1.:.25)*mix(occ,1.,.6);
  c += head(vP,n,v,mix(30.,260.,water),alb*1.6,mix(.35,.5,water))+trikeGlow(vP,n,alb*1.7+.012);
  outC(fog(c,vP)); }`;
export const GLASS = COMMON + VARY + /* glsl */`
uniform sampler2D uRooms; uniform sampler2D uGl; uniform vec4 uStl[8]; uniform vec4 uStlW[8]; // wybite witryny: środek i pół szerokości; pół wysokości, miejsce trafienia, czas
const vec2 AT = vec2(4.,3.);
void main(void){
  gS = vR.x; vec3 n = normalize(vN); vec3 T = vec3(-n.z,0.,n.x); vec3 zy = vec3(dot(vP,T),vP.y,0.); float odl = length(vP-view_position); vec3 d = (vP-view_position)/odl; vec3 rd = vec3(dot(d,T),d.y,max(dot(d,-n),.02)); vec2 S = vLm; float shop = step(.5,vC.a); float dp = mix(3.0,3.2,shop);
  float ext = mix(1.,.55,shop); vec3 lo = vec3(-ext,mix(-.95,-.45,shop),0.), hi = vec3(S.x+ext,S.y+mix(.35,.55,shop),dp); vec3 o = vec3(vUv,0.);
  vec3 t3 = (mix(lo,hi,step(vec3(0.),rd))-o)/rd; float t = min(t3.x,min(t3.y,t3.z));
  float seed = h21(floor(vC.rg*97.)+floor(S*3.)); float k = floor(vC.g*16.); vec2 cell = vec2(mod(k,4.),floor(k/4.)); vec3 roz = hi-lo; vec3 c;
  // pokój narysowany z jednego punktu; promień idzie w głąb, aż schowa się za tym, co zapisano w mapie głębi
  float N = odl<14.?22.:odl<32.?12.:6.; float j0 = h21(gl_FragCoord.xy), ta = 0., tb = t; vec2 uv = vec2(.5); bool traf = false; float por = 0.;
  #define RZUT(h) (.5+((h).xy-.5)*vec2(1.,-1.)*(1.35/(1.35+(h).z*.9)))
  for (float i=0.;i<22.;i+=1.){ if (i>=N) break; float q = t*min(1.,(i+.35+.65*j0)/N); vec3 h = (o+rd*q-lo)/roz; vec2 w = RZUT(h); float g = textureLod(uGl,(cell+clamp(w,.004,.996))/AT,0.).r; if (h.z>g+.004){ tb = q; traf = true; break; } ta = q; }
  if (traf) for (int i=0;i<4;i++){ float q = (ta+tb)*.5; vec3 h = (o+rd*q-lo)/roz; vec2 w = RZUT(h); float g = textureLod(uGl,(cell+clamp(w,.004,.996))/AT,0.).r; if (h.z>g+.004) tb = q; else ta = q; }
  vec3 h = (o+rd*tb-lo)/roz; uv = clamp(RZUT(h),.004,.996); float lod = clamp(log2(odl*.075*3.6/max(roz.x,1.)),0.,5.); c = pow(textureLod(uRooms,(cell+uv)/AT,lod).rgb,vec3(2.2))*1.9;
  vec3 tint = mix(vec3(.82,.92,1.),vec3(1.,.80,.58),vC.b); float depth = 1.-.35*clamp(h.z,0.,1.); c *= mix(tint,vec3(1.),shop*.55)*vC.r*depth*mix(1.1,1.35,shop);
  if (shop<.5){ float e = min(vUv.x,S.x-vUv.x)/S.x; float cw = .13+.22*seed; float f = smoothstep(cw+.02,cw,e+.012*sin(vUv.y*9.)); float fold = .55+.45*sin(vUv.x*62.+sin(vUv.y*3.)); c = mix(c,mix(vec3(.75,.62,.42),vec3(.6,.25,.2),step(.55,seed))*tint*vC.r*fold*.62,f*.92); }
  // odbicie ulicy i krople
  vec3 rn = normalize(n+vec3(0.,(vn(zy.xy*2.)-.5)*.02,0.)+T*(vn(zy.xy*2.+5.)-.5)*.03); float F = .05+.85*pow(1.-max(dot(-d,n),0.),5.); float drops = smoothstep(.80,.95,vn(zy.xy*vec2(34.,26.)))*.35; float szklo = 1., ryski = 0.;
  if (shop>.5) for (int i=0;i<8;i++) if (uStlW[i].w>.5){ vec3 q = vP-uStl[i].xyz; vec2 l = vec2(dot(q,T),q.y), H = vec2(uStl[i].w,uStlW[i].x); if (abs(l.x)<H.x+.02 && abs(l.y)<H.y+.02 && abs(dot(q,n))<.2){
      vec2 tr = vec2(uStlW[i].y,-H.y*.35), w = l-tr; float a = atan(w.y,w.x), r = length(w), sek = 15., ia = floor(a/6.2832*sek), fa = fract(a/6.2832*sek), hh = h11(ia+float(i)*17.); // promieniste pęknięcia od miejsca trafienia
      vec2 b = H-abs(l); float br = min(b.x,b.y), zab = .035+.30*pow(hh,1.6)*(1.-abs(fa-.5)*1.7)+.05*h11(ia*3.+7.); szklo = step(br,zab); ryski = szklo*(smoothstep(.03,.0,abs(br-zab))*.9+smoothstep(.05,.0,min(fa,1.-fa))*.35+smoothstep(.012,.0,abs(br-zab*.55))*.3); } }
  c = szklo>.5 ? c*(1.-F)*(1.-drops*.4)+env(vP,reflect(d,rn),.05)*(F+drops*.15)+ryski*(vec3(.30,.36,.36)+env(vP,reflect(d,normalize(n+T*(ryski-.5))),.1)*.6) : c*1.12;
  outC(fog(c,vP)); }`;
export const SIGN = COMMON + VARY + /* glsl */`
uniform sampler2D uTex;
void main(void){ gS = vR.x; vec3 t = texture2D(uTex,vUv).rgb; vec3 c = pow(t,vec3(2.1)); float s = vC.g; float fl = 1.; if (s>.86) { float k = floor(uTime*14.); fl = mix(1.,.25,step(.80,h11(k+s*91.))*step(.55,h11(floor(uTime*.7)+s*13.))); }
  float l = max(c.r,max(c.g,c.b)); vec3 v = normalize(view_position-vP); vec3 n = normalize(vN); c = c*(1.6+4.6*l*l)*fl; c += env(vP,reflect(-v,n),.15)*(.04+.5*pow(1.-max(dot(n,v),0.),5.)); outC(fog(c,vP)); }`;
export const GLOW = COMMON + VARY + /* glsl */`
void main(void){ vec3 v = normalize(view_position-vP); float f = max(dot(normalize(vN),v),0.); vec3 c = vC.rgb*vC.rgb*vC.a*mix(2.2,6.5,f*f); c += vC.a*f*f*f*.9*max(vC.r,max(vC.g,vC.b)); outC(fog(c,vP)); }`;
// drugi plan (tools/miasto.py): vC.a = 0 goła ściana, .5 neon, 1 elewacja, 1.5 lampa ostrzegawcza; vUv = metry, vLm = wymiary ściany
export const TOWER = COMMON + VARY + /* glsl */`
float box1(float f, float a, float b, float p){ return clamp((f-a)/p+.5,0.,1.)*clamp((b-f)/p+.5,0.,1.); }
vec3 dusk(vec3 n){ // łuna ulicy od dołu, chłodne niebo od góry, jaśniejsza strona zwrócona ku ulicy
  float side = max(dot(n,normalize(view_position-vP)),0.); float low = exp(-max(vP.y-12.,0.)*.030);
  return vec3(.42,.22,.26)*low*(.22+.60*side)+vec3(.10,.15,.34)*(.30+.35*side+.5*max(n.y,0.))+vec3(.30,.12,.10)*max(-n.y,0.)*low; }
void main(void){
  vec3 n = normalize(vN); vec3 amb = dusk(n); vec3 c; float k = floor(vC.a*2.+.5);
  if (k<.5) c = vC.rgb*amb*(.85+.3*vn(vP.xy*.8+vP.z));
  else if (k<1.5) c = vC.rgb*vC.rgb*5.+vC.rgb*.4;
  else if (k>2.5) c = vec3(1.,.05,.03)*(.25+5.*smoothstep(.55,.95,sin(uTime*2.4+vC.r*6.28)));
  else {
    float seed = floor(vC.r*127.+.5), st = floor(vC.g*5.); float kam = step(4.5,st), bal = step(3.5,st)*(1.-kam), klat = step(2.5,st)*(1.-bal)*(1.-kam), szk = step(1.5,st)*step(st,2.5), biu = step(.5,st)*step(st,1.5);
    vec2 cs = kam>.5?vec2(2.6,4.6):biu>.5?vec2(1.9,3.7):szk>.5?vec2(1.5,3.5):klat>.5?vec2(2.3,2.8):bal>.5?vec2(3.,2.9):vec2(2.9,2.9);
    vec2 g = vUv/vLm*max(floor(vLm/cs+.5),1.); vec2 i = floor(g), f = fract(g), p = max(fwidth(g),.02); float id = seed*3.7+floor(vN.x+.5)*17.;
    float r = h21(i+id), r2 = h21(i*1.7+id+31.), r3 = h21(i+id*2.+57.), fl = h21(vec2(i.y,id));
    // tynk, zacieki, spoiny płyt i linie stropów
    vec3 alb = seed<38.?vec3(.23,.19,.18):seed<70.?vec3(.17,.19,.23):seed<100.?vec3(.25,.14,.11):vec3(.14,.20,.20); alb = mix(alb,vec3(.07,.09,.13),szk); alb = mix(alb,vec3(.52,.44,.35),kam);
    alb *= (.72+.4*vn(vec2(vUv.x*.9,vUv.y*.10)+seed))*(.9+.25*h21(floor(i/vec2(2.,1.))+id+5.)*klat);
    alb *= 1.-.45*box1(f.y,-.1,.06,p.y)*(1.-bal)-.25*box1(f.x,-.1,.03,p.x)*(1.-biu)*(1.-bal);
    c = alb*amb;
    if (kam>.5) c += alb*vec3(1.,.86,.72)*(.16+.55*exp(-fract(vUv.y/40.)*3.2))*(.75+.35*box1(f.x,.0,.18,p.x)); // piaskowiec w świetle reflektorów
    // okno: osobny kształt dla każdego stylu
    vec2 lo = vec2(.24,.30), hi = vec2(.76,.80);
    if (kam>.5) { lo = vec2(.36,.10); hi = vec2(.70,.84); } else if (biu>.5) { lo = vec2(.04,.34); hi = vec2(.96,.84); } else if (szk>.5) { lo = vec2(.07,.10); hi = vec2(.93,.93); } else if (klat>.5) { lo = vec2(.14+.22*r2,.28); hi = vec2(.62+.28*r3,.62+.22*r2); } else if (bal>.5) { lo = vec2(.06,.36); hi = vec2(.94,.95); }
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
  float d = length(vP-view_position); if (k>.5) c *= 1.+1.6*smoothstep(60.,220.,d); float hz = (1.-exp(-max(d-160.,0.)*.0016))*exp(-max(vP.y-20.,0.)*.009); c = mix(c,vec3(.058,.046,.074),hz*(k>.5&&k<1.5||k>2.5?.35:.75));
  outC(fog(c,vP)); }`;
export const SKYV = `attribute vec3 aPosition; uniform mat4 matrix_model; uniform mat4 matrix_viewProjection; uniform vec3 view_position; varying vec3 vD; void main(void){ vD = aPosition; vec4 p = matrix_viewProjection*vec4(view_position+aPosition*400.,1.); gl_Position = vec4(p.xy,p.w*.99999,p.w); }`;
export const SKY = COMMON + /* glsl */`varying vec3 vD;
void main(void){ vec3 d = normalize(vD); vec2 q = d.xz/(abs(d.y)+.12); float n = vn(q*1.4+uTime*.012)*.55+vn(q*3.1-uTime*.02)*.3+vn(q*7.)*.15; float hz = exp(-max(d.y,0.)*3.6);
  vec3 c = mix(vec3(.011,.014,.028),vec3(.075,.058,.066),hz*.85); c *= .80+.45*n; c += vec3(.02,.05,.07)*hz*smoothstep(.5,.9,n); outC(c); }`;
// ---- motor i Łatka ----
export const RV = /* glsl */`
attribute vec3 aPosition; attribute vec3 aNormal; attribute vec4 aColor; uniform mat4 matrix_model; uniform mat4 matrix_viewProjection; uniform float uWave; uniform float uTime; uniform vec2 uGiecie;
varying vec3 vP; varying vec3 vN; varying vec4 vC; varying vec3 vO;
void main(void){ vec3 o = aPosition; if (uWave>0.) { float k = max(o.z,0.); o.y += sin(uTime*17.-k*13.)*k*.14*uWave; o.x += sin(uTime*11.-k*9.+1.)*k*.20*uWave; }
  if (uWave<0.) { float k = max(o.z,0.)+max(o.y,0.)*.8; o.x += uGiecie.x*k*k; o.y += uGiecie.y*k*k*.6; } // miękki ogon
  vec4 p = matrix_model*vec4(o,1.); vP = p.xyz; vN = mat3(matrix_model)*aNormal; vC = vec4(aColor.rgb*aColor.rgb,aColor.a); vO = aPosition; gl_Position = matrix_viewProjection*p; }`;
export const RIDER = COMMON + /* glsl */`
varying vec3 vP; varying vec3 vN; varying vec4 vC; varying vec3 vO; uniform vec4 uM; // szorstkość, metal, lakier, futro
uniform float uS; uniform float uFill;
void main(void){ gS = uS+dot(vP.xz-uTrike.xz,uTrikeDir); vec3 n = normalize(vN); if (!gl_FrontFacing) n = -n; vec3 v = normalize(view_position-vP); vec3 alb = vC.rgb; float ao = vC.a*vC.a*.8+vC.a*.2; float r = uM.x;
  if (uM.z>.5){ // krople na lakierze
    vec3 a = abs(n); vec2 p = (a.y>a.x&&a.y>a.z?vO.xz:a.x>a.z?vO.zy:vO.xy)*46.; vec2 i = floor(p), f = fract(p)-.5; vec2 o = (h22(i)-.5)*.5; float s = .10+.20*h21(i+3.); vec2 e = f-o; float dd = length(e); float m = smoothstep(s,s*.7,dd)*step(.45,h21(i+9.)); n = normalize(n+(a.y>a.x&&a.y>a.z?vec3(e.x,0.,e.y):a.x>a.z?vec3(0.,e.y,e.x):vec3(e,0.))*m*3.2); }
  if (uM.w>.5){ float k = vn(vO.xy*vec2(210.,60.)+vO.z*90.)+vn(vO.zy*vec2(230.,70.)); alb *= .80+.2*k; n = normalize(n+(vec3(vn(vO.zy*170.),vn(vO.xz*150.),vn(vO.xy*160.))-.5)*.34); }
  float nv = max(dot(n,v),0.); vec3 D = envDiff(vP,n)*2.3+envDiff(vP,vec3(0,1,0))*.35*max(n.y,0.)+.012; D += uFill*vec3(1.,.88,.74)*max(dot(n,normalize(v+vec3(0.,.7,0.))),0.); vec3 c = alb*D*ao*(1.-uM.y); vec3 rf = reflect(-v,n); float so = mix(ao,1.,.25);
  vec3 F = mix(vec3(.04),alb,uM.y); F += (1.-F)*pow(1.-nv,5.)*(1.-r*.8); c += env(vP,rf,r)*F*so*(1.-uM.w*.7);
  if (uM.z>.5) c += env(vP,rf,.03)*(.045+.9*pow(1.-nv,5.))*so;
  if (uM.w>.5) c += envDiff(vP,normalize(n-v*.6))*pow(1.-nv,2.4)*.55*(alb+.05)*so;
  // światło latarni z góry: miękka krawędź
  float lp = pow(.5+.5*cos((gS-7.)*.4488),6.); vec3 lc = vec3(1.,.80,.56)*lp; vec3 ld = normalize(vec3(.15,1.,.12)); c += alb*(1.-uM.y)*lc*max(dot(n,ld),0.)*ao*.75+lc*pow(max(dot(n,normalize(ld+v)),0.),mix(16.,220.,1.-r))*(1.-r)*.9*so;
  if (uM.w<.5){ // łuna miasta i neonów z kół na metalu, gumie i lakierze: bez niej silnik ginie w czerni
    float hh = vP.y-uTrike.y; vec3 cy = vec3(.16,.72,.85)*smoothstep(1.0,.05,hh); vec3 sd = normalize(vec3(-uTrikeDir.y,.45,uTrikeDir.x)); float b1 = smoothstep(.55,.98,dot(rf,sd)), b2 = smoothstep(.55,.98,dot(rf,vec3(-sd.x,sd.y,-sd.z)));
    c += F*so*(vec3(.34,.40,.62)*smoothstep(-.1,.8,rf.y)*.34+vec3(1.,.72,.45)*b1*.7+vec3(.62,.66,1.)*b2*.7+cy*smoothstep(.35,-.7,rf.y)*.6)+alb*(1.-uM.y)*ao*(cy*max(.25-n.y,0.)*.5+vec3(.05,.055,.08)*(.6+.4*n.y)); }
  outC(fog(c,vP)); }`;
// ślad na wodzie za masztem e-foila
export const SLADV = `attribute vec3 aPosition; attribute vec2 aUv0; uniform mat4 matrix_model; uniform mat4 matrix_viewProjection; varying vec3 vP; varying vec2 vUv; varying vec3 vO; void main(void){ vec4 p = matrix_model*vec4(aPosition,1.); vP = p.xyz; vO = aPosition; vUv = aUv0; gl_Position = matrix_viewProjection*p; }`;
export const SLAD = COMMON + `varying vec3 vP; varying vec2 vUv; varying vec3 vO; void main(void){ float x = abs(vUv.x-.5)*2.; float n = vn(vP.xz*7.)*.6+vn(vP.xz*17.)*.4; float b = smoothstep(.55,.9,x)*(1.-smoothstep(.93,1.,x))+.8*(1.-smoothstep(.0,.35,x)); float a = b*smoothstep(.30,.75,n)*pow(1.-vUv.y,1.6)*.55+.7*exp(-vUv.y*28.)*(1.-x); vec3 l = envDiff(vP,vec3(0.,1.,0.))*2.+vec3(.05,.06,.085); outC(fog(l,vP)); gl_FragColor.a = a; }`;
export const RGLOW = COMMON + `varying vec3 vP; varying vec3 vN; varying vec4 vC; varying vec3 vO; void main(void){ vec3 c = vC.rgb; float red = step(c.g,.2)*step(.5,c.r); float cof = step(.9,vO.z)*step(.3,c.g); outC(c*mix(mix(5.,2.6+7.*uBrake,red),.35+16.*uCof,cof)); }`;
// ---- deszcz i rozbryzgi ----
export const RAINV = /* glsl */`
attribute vec3 aPosition; attribute vec2 aUv0; uniform mat4 matrix_viewProjection; uniform vec3 view_position; uniform vec3 uRainC; uniform vec3 uRainVel; uniform float uTime; uniform float uSplash; uniform vec3 uTrike; uniform vec4 uRoad; varying vec2 vUv; varying vec3 vP; varying float vA;
float h(float p){ p = fract(p*.1031); p *= p+33.33; p *= p+p; return fract(p); }
void main(void){ vUv = aUv0; vec3 p; if (uSplash<.5){ vec3 B = vec3(22.,9.,22.); vec3 s = aPosition; float sp = .85+.3*fract(s.x*17.3); p = s*B+vec3(.35,-10.5*sp,.0)*uTime; vec3 o = uRainC+vec3(uRoad.x*6.,0.,uRoad.y*6.)-vec3(B.x*.5,B.y*.42,B.z*.5); p = o+mod(p-o,B);
    vec3 dir = normalize(vec3(.35,-10.5*sp,0.)-uRainVel*.55); vec3 v = view_position-p; vec3 side = normalize(cross(dir,v)); p += dir*(aUv0.y-.5)*.42+side*(aUv0.x-.5)*.0075*(1.+length(v)*.09); vA = smoothstep(.4,1.6,length(v)); }
  else { float id = aPosition.x*997.; float t = uTime*3.2+aPosition.y; float k = floor(t); float f = fract(t); vec2 r = vec2(h(id+k*3.1),h(id*1.7+k*5.3)); float a = r.y*21.-4., b = (r.x-.5)*2.*(uRoad.w+1.6); p = vec3(uTrike.x+uRoad.x*a-uRoad.y*b,uTrike.y+uRoad.z*a+(abs(b)>uRoad.w?.135:.005),uTrike.z+uRoad.y*a+uRoad.x*b); vec3 v = view_position-p; vec3 side = normalize(vec3(v.z,0.,-v.x)); float sz = .05+.07*f; p += side*(aUv0.x-.5)*sz*1.6+vec3(0,aUv0.y*sz,0); vA = (1.-f)*(1.-f); }
  vP = p; gl_Position = matrix_viewProjection*vec4(p,1.); }`;
export const RAIN = COMMON + /* glsl */`varying vec2 vUv; varying vec3 vP; varying float vA; uniform float uSplash; uniform float uS;
void main(void){ gS = uS; vec3 l = envDiff(vP,normalize(vP-view_position))*1.3+envDiff(vP,vec3(0,1,0))*.6+.03; vec3 hl = uHeadPos-vP; float d2 = dot(hl,hl); l += vec3(1.,.95,.86)*smoothstep(.86,.98,dot(normalize(-hl),uHeadDir))*9./(2.+d2); float a;
  if (uSplash<.5) a = (1.-abs(vUv.x*2.-1.))*smoothstep(0.,.3,vUv.y)*smoothstep(1.,.7,vUv.y)*.17; else { vec2 q = vec2(vUv.x*2.-1.,vUv.y); float d = length(q*vec2(1.,1.1)); a = (smoothstep(.16,0.,abs(d-.75))*.5+smoothstep(.12,0.,abs(q.x-.15*sin(vP.x*90.)))*step(q.y,.8)*.4)*(1.-q.y*.6)*.33; }
  gl_FragColor = vec4(gammaCorrectOutput(toneMap(l))*a*vA,1.); }`;

// Narew: drobna fala, odbicie z kamery lustrzanej na molo, dalej z sond
export const WATER = COMMON + VARY + /* glsl */`
uniform sampler2D uRefl; uniform mat4 uReflVP; uniform vec4 uMir; uniform vec4 uWod; // moc podmuchu, prędkość, skręt
void main(void){ gS = vR.x; vec3 toV = view_position-vP; float dist = length(toV); vec3 v = toV/dist; vec2 w = vP.xz; float a = uTime;
  vec2 e = vec2(.05,0.); 
#define FALA(q) (vn((q)*vec2(.9,1.6)+a*vec2(.5,.3))*.5+vn((q)*vec2(2.7,3.7)-a*vec2(.7,.9))*.22+vn((q)*9.+a*1.7)*.07)
  float f0 = FALA(w); vec2 gr = vec2(FALA(w+e.xy)-f0,FALA(w+e.yx)-f0)/e.x*.16; gr /= 1.+dist*.018; float pi = 0.; if (uWod.x>.0){ vec2 q0 = w-uTrike.xz; float al = dot(q0,uTrikeDir), bo = dot(q0,vec2(-uTrikeDir.y,uTrikeDir.x)), rr = length(vec2(al*.72,bo)); vec2 kr = q0/(rr+.05); float fr = exp(-rr*.30)*smoothstep(.2,1.4,rr); gr += kr*sin(rr*7.5-a*13.)*.17*fr*uWod.x; gr += kr*(vn(w*11.+a*3.)-.5)*.5*exp(-rr*rr*.35)*uWod.x; // piana płynie na zewnątrz: dwie fazy przesunięcia przenikają się, więc wzór się nie rozciąga
    vec2 fz = fract(vec2(a*.45,a*.45+.5)); float wz = abs(fz.x*2.-1.); vec2 w1 = w-kr*fz.x*1.7, w2 = w-kr*fz.y*1.7+7.3; float pn = mix(vn(w1*5.)*.5+vn(w1*13.)*.32+vn(w1*31.)*.18,vn(w2*5.)*.5+vn(w2*13.)*.32+vn(w2*31.)*.18,wz);
    pi = uWod.x*smoothstep(.46,.74,pn+.24*exp(-abs(rr-1.45)*2.6)-.05*rr)*smoothstep(3.6,1.2,rr)*.9; } vec3 n = normalize(vec3(-gr.x,1.,-gr.y));
  vec2 bk = normalize(v.xz+1e-5); vec4 q = uReflVP*vec4(vP,1.); vec2 ruv = q.xy/q.w*.5+.5; ruv += vec2(dot(n.xz,vec2(bk.y,-bk.x))*.30,dot(n.xz,bk)*.55)/(1.+dist*.03);
  vec3 R = vec3(0.); float ws = 0.; float j = h21(gl_FragCoord.xy)-.5; for (int i=0;i<5;i++){ float k = (float(i)+j)/4.*2.-1.; float g = exp(-k*k); R += min(textureLod(uRefl,clamp(ruv+vec2(0.,k*.05),.002,.998),1.5).rgb,vec3(14.))*g; ws += g; } R /= ws;
  float mw = 1.-smoothstep(.05,.4,abs(dot(vP,uMir.xyz)+uMir.w)); vec3 r = reflect(-v,n); r.y = abs(r.y); if (mw<.999) { int k; float wk; sonda(k,wk); R = mix(mix(envTap(uEnvS,r,k,.003),envTap(uEnvS,r,k+1,.003),wk),R,mw); }
  float F = .03+.97*pow(1.-max(dot(n,v),0.),4.); F = mix(F,.6,.25*smoothstep(20.,120.,dist)); vec3 c = vec3(.004,.010,.014)+envDiff(vP,vec3(0.,1.,0.))*vec3(.010,.022,.022)+R*F; c += head(vP,n,v,180.,vec3(.02,.03,.03),.4)*.5; c += trikeGlow(vP,n,vec3(.10,.13,.14)+pi*.5); c = mix(c,envDiff(vP,vec3(0.,1.,0.))*2.2+vec3(.07,.085,.11)+trikeGlow(vP,vec3(0.,1.,0.),vec3(.55)),clamp(pi,0.,.85)); outC(fog(c,vP)); }`;

// ---- modele stawiane w mieście: auta, łódki, przechodnie; numer materiału w uv, światło policzone w miejscu obiektu ----
export const OBJV = `attribute vec3 aPosition; attribute vec3 aNormal; attribute vec2 aUv0; attribute vec4 aColor; uniform mat4 matrix_model; uniform mat4 matrix_viewProjection; varying vec3 vP; varying vec3 vN; varying vec4 vC; varying vec3 vO; varying vec3 vNo; varying float vM; varying float vW; uniform vec4 uWg[5];
void main(void){ vec3 o = aPosition; vW = 0.; for (int i=0;i<5;i++) if (uWg[i].w>0.){ vec3 d = o-uWg[i].xyz; float r = .30+uWg[i].w*2.2, q = length(d*vec3(1.,.85,1.))/r; if (q<1.){ float f = (1.-q*q); f *= f; vec3 s = normalize(vec3(-uWg[i].x,.12,-uWg[i].z)*vec3(1.,1.,.55)); float z = sin(d.y*23.+uWg[i].x*9.)*sin(d.z*19.+d.x*21.); o += s*uWg[i].w*f*(1.+.28*z); vW = max(vW,f*min(1.,uWg[i].w*9.)); } }
  vec4 p = matrix_model*vec4(o,1.); vP = p.xyz; vN = mat3(matrix_model)*aNormal; vNo = aNormal; vC = vec4(aColor.rgb*aColor.rgb,aColor.a); vO = aPosition; vM = aUv0.x; gl_Position = matrix_viewProjection*p; }`;
export const OBJ = COMMON + /* glsl */`
varying vec3 vP; varying vec3 vN; varying vec4 vC; varying vec3 vO; varying vec3 vNo; varying float vM; varying float vW;
uniform sampler2D uAtlas; uniform vec3 uKol; uniform vec3 uKol2; uniform float uAuto; uniform float uGS; uniform vec3 uE; uniform vec3 uK; uniform vec3 uD; uniform float uSw;
void main(void){ gS = uGS; gW = .62; vec3 n = normalize(vN), v = normalize(view_position-vP); if (dot(n,v)<-.2) n = -n; float id = floor(vM+.5), ao = vC.a*vC.a*.75+vC.a*.25; vec3 alb = vC.rgb, em = vec3(0.); float r = .5, me = 0., lak = 0., szk = 0.;
  if (id<.5){ r = .32; lak = 1.; alb *= uAuto<-.5 ? (abs(uKol2.r-uKol.r)+abs(uKol2.b-uKol.b)>0.&&vO.y>1.7?uKol2:uKol) : uKol; } else if (id<1.5){ r = .22; me = 1.; } else if (id<2.5) r = .62; else if (id<3.5) r = .48; else if (id<4.5){ r = .82; alb *= uAuto<-1.5?uKol2:uKol; } else if (id<5.5){ r = .3; lak = .6; } else if (id<6.5) r = .85; else { r = .05; szk = 1.; }
  if (uAuto>-.5 && id<.5){ // maski: szyby, listwy, lampy
    vec3 no = normalize(vNo); float y = -vO.z, z = vO.y; vec2 px; float s = 213.33; if (abs(no.x)>.55 || (abs(no.x)>.42&&abs(no.y)<.5)) px = vec2((y+2.4)*s,400.-z*s); else if (no.y>(no.z<0.?.5:.74)) px = vec2((y+2.4)*s,620.+vO.x*s); else px = vec2((vO.x+1.15)*s+(no.z<0.?0.:512.),1240.-z*s);
    vec2 R = vec2(3072.,1240.), uv = (px+vec2(uAuto*1024.,0.))/R; vec3 a = textureLod(uAtlas,uv,clamp(log2(length(view_position-vP)*.16),0.,4.)).rgb; float cz = a.g;
    alb = mix(alb,vec3(.010,.010,.011),smoothstep(.45,.75,cz)); alb *= 1.-.85*smoothstep(.12,.32,cz)*(1.-smoothstep(.45,.75,cz)); lak *= 1.-.85*smoothstep(.5,.8,cz); r = mix(r,.55,smoothstep(.5,.8,cz)*(1.-a.r));
    szk = smoothstep(.4,.6,a.r); if (szk>.0){ r = mix(r,.04,szk); alb = mix(alb,vec3(.006,.007,.008),szk); float d = smoothstep(.0,.35,z-1.)*.5; alb += szk*vec3(.010,.010,.011)*d*vn(vO.zy*vec2(5.,4.)); }
    float l = smoothstep(.35,.6,a.b); if (l>0.){ bool tyl = vO.z>0.; vec2 q = vO.xy*vec2(26.,26.)+vO.zz*vec2(20.,0.); float zb = .55+.45*smoothstep(.1,.45,abs(fract(q.x)-.5)); alb = mix(alb,tyl?vec3(.22,.006,.008)*zb:vec3(.30,.32,.34)*zb,l); r = mix(r,.08,l); lak = mix(lak,1.,l); em = l*uSw*(tyl?vec3(1.6,.03,.02):vec3(3.2,2.9,2.4)*smoothstep(.10,.0,abs(fract(abs(vO.x)*4.2)-.5)-.2)); }
    if (szk<.5){ alb = mix(alb,vec3(.045,.038,.028),(1.-smoothstep(.22,.62,z))*.55*(.6+.6*vn(vO.zy*vec2(5.,9.)))); } } // błoto na progach
  if (vW>.02){ vec3 g = normalize(cross(dFdx(vP),dFdy(vP))); if (dot(g,v)<0.) g = -g; n = normalize(mix(n,g,min(1.,vW*1.6))); float rs = smoothstep(.60,.80,vn(vO.zy*vec2(6.,75.)+vO.x*31.))*smoothstep(.12,.5,vW)*(1.-szk); alb = mix(alb,vec3(.20,.20,.205),rs*.75); lak *= 1.-rs*.8; r = mix(r,.55,rs*.7); if (szk>.5) alb += vec3(.12)*smoothstep(.05,.0,abs(vn(vO.zy*14.)-.5))*smoothstep(.1,.4,vW); } // pogięta blacha: płaskie załamania i zdarty lakier
  float mok = uAuto>-.5||lak>.5||szk>.5 ? 1. : .0; if (mok>.5 && id!=2.){ // krople i strużki na mokrej blasze
    vec3 a = abs(vNo); vec2 p = (a.y>a.x&&a.y>a.z?vO.xz:a.x>a.z?vO.zy:vO.xy)*38.; float ds = 1.-smoothstep(7.,16.,length(view_position-vP)); if (ds>0.){ vec2 i = floor(p), f = fract(p)-.5, o = (h22(i)-.5)*.5, e = f-o; float s = .10+.20*h21(i+3.), m = smoothstep(s,s*.7,length(e))*step(.40,h21(i+9.))*ds; n = normalize(n+(a.y>a.x&&a.y>a.z?vec3(e.x,0.,e.y):a.x>a.z?vec3(n.z*e.x,e.y,-n.x*e.x):vec3(e.x,e.y,0.))*m*2.4); } }
  if (id>3.5&&id<4.5||id>5.5&&id<6.5) n = normalize(n+(vec3(vn(vO.zy*26.),vn(vO.xz*26.),vn(vO.xy*26.))-.5)*.35); // fałdy materiału
  float nv = max(dot(n,v),0.), kd = dot(n,uD); vec3 dif = uE*(.72+.38*n.y)+uK*(clamp(kd*.85+.15,0.,1.)); vec3 c = alb*(1.-me)*dif*ao;
  if (vO.y>1.7&&id<.5&&uAuto<-.5) c += alb*uK*max(-kd,0.)*.55; // światło prześwieca przez parasol
  vec3 rf = reflect(-v,n); float so = mix(ao,1.,.3), sw = clamp(dot(uE+uK,vec3(.5))*2.2+.25,.3,1.25); vec3 F = mix(vec3(.04),alb,me); F += (1.-F)*pow(1.-nv,5.)*(1.-r*.8); c += env(vP,rf,r)*F*so*sw; if (lak>0.||szk>.5) c += env(vP,rf,.03)*(.04+.85*pow(1.-nv,4.6))*so*sw*max(lak,szk);
  float sp = pow(max(dot(n,normalize(uD+v)),0.),mix(12.,260.,1.-r))*(1.-r)*(lak>0.||szk>.5||me>.5?1.6:.25); c += uK*sp*so;
  vec3 hl = head(vP,n,v,mix(18.,160.,1.-r),alb,.5*(1.-r)); hl /= 1.+1.5*dot(hl,vec3(.333)); // jasny lakier nie przepala się w reflektorze
  c += hl+trikeGlow(vP,n,alb+.01)+em; outC(fog(c,vP)); }`;
export const CIEN = COMMON + `varying vec3 vP; varying vec2 vUv; varying vec3 vO; uniform float uMoc; void main(void){ vec2 q = abs(vUv-.5)*2.; float d = pow(pow(q.x,3.)+pow(q.y,3.),.3333); gl_FragColor = vec4(0.,0.,0.,uMoc*smoothstep(1.,.45,d)); }`;
export const PARAV = `attribute vec3 aPosition; attribute vec2 aUv0; attribute vec3 aNormal; uniform mat4 matrix_viewProjection; uniform vec3 view_position; uniform float uTime; uniform float uIle; varying vec2 vUv; varying vec3 vP; varying vec4 vK; varying float vS;
void main(void){ float k = floor(aUv0.x), s = fract(k*.618+aPosition.x*.13); float f = fract(uTime*.16+k/uIle); vec2 q = vec2(fract(aUv0.x)*2.,aUv0.y); vec3 p = vec3(aPosition.x,aPosition.y-k/uIle+.05,aPosition.z); p += vec3(f*f*1.5+sin(uTime*.7+k)*.14*f,f*2.9*(.8+.4*s),sin(k*2.4)*.35*f+cos(uTime*.5+k)*.12*f);
  vec3 v = normalize(view_position-p), sd = normalize(vec3(v.z,0.,-v.x)); float r = .20+1.05*f; p += sd*(q.x-.5)*2.*r+vec3(0.,1.,0.)*(q.y-.5)*2.*r; vUv = q; vS = s; vK = vec4(aNormal,smoothstep(0.,.10,f)*pow(1.-f,1.4)*smoothstep(1.2,4.,length(view_position-p))); vP = p; gl_Position = matrix_viewProjection*vec4(p,1.); }`;
export const PARA = COMMON + `varying vec2 vUv; varying vec3 vP; varying vec4 vK; varying float vS; void main(void){ vec2 q = vUv-.5; float d = length(q)*2.; float a = vS*6.28+uTime*.12; vec2 u = mat2(cos(a),-sin(a),sin(a),cos(a))*q; float n = vn(u*4.+vS*40.)*.6+vn(u*9.-uTime*.3+vS*9.)*.4; float al = smoothstep(1.,.15,d)*smoothstep(.18,.70,n)*vK.a*.62; outC(fog(vK.rgb+vec3(.02,.02,.03),vP)); gl_FragColor.a = al; }`;
export const KROPV = `attribute vec3 aPosition; attribute vec3 aNormal; attribute vec2 aUv0; uniform mat4 matrix_viewProjection; uniform vec3 view_position; varying vec2 vUv; varying vec3 vP; varying vec2 vA; void main(void){ vec3 v = normalize(view_position-aPosition), s = normalize(vec3(v.z,0.,-v.x)), u = cross(v,s); vec3 p = aPosition+(s*(aUv0.x-.5)+u*(aUv0.y-.5))*2.*aNormal.x; vUv = aUv0; vA = aNormal.yz; vP = p; gl_Position = matrix_viewProjection*vec4(p,1.); }`;
export const KROP = COMMON + `varying vec2 vUv; varying vec3 vP; varying vec2 vA; void main(void){ float d = length(vUv-.5)*2.; gS = dot(vP.xz-uTrike.xz,uTrikeDir); vec3 b = vec3(.24,.25,.30); vec3 l = uTrike-vec3(uTrikeDir.x,0.,uTrikeDir.y)*1.05+vec3(0.,.7,0.)-vP; b += vec3(1.,.03,.03)*(.05+.35*uBrake)/(.3+dot(l,l)*1.6)+uCof*vec3(.5)/(.5+dot(l,l)); float a = vA.x; if (vA.y<.5) a *= smoothstep(1.,.0,d)*(.35+.65*vn(vP.xz*7.+vP.y*9.))*.60; else if (vA.y<1.5) a *= smoothstep(1.,.55,d)*.75; else if (vA.y<2.5) { a *= smoothstep(1.,.6,d)*.9; b *= vec3(1.1,.8,.5); } else if (vA.y<3.5) { vec2 q = (vUv-.5)*3.; float m = vn(q+vP.xz*1.7+vP.y)*.6+vn(q*2.3-vP.xz*2.)*.4; a *= smoothstep(1.,.1,d)*smoothstep(.15,.75,m)*.62; b = b*.42+vec3(.05,.05,.055); } else if (vA.y<4.5) { a *= smoothstep(1.,.2,d); b = mix(vec3(9.,2.2,.35),vec3(14.,9.,4.),smoothstep(.6,.0,d)); } else { vec2 q = vUv-.5; float w = h21(floor(vP.xz*30.)); if (q.x*1.3+q.y*(.6+w)>.32||q.y<-.38+w*.2) discard; a = min(1.,a*3.)*.75; b = b*.8+envTap(uEnvS,normalize(vec3(sin(uTime*17.+w*60.),.4,cos(uTime*13.+w*40.))),0,.01)*1.6; } outC(fog(b,vP)); gl_FragColor.a = a; }`;

// ---- wstęgi: mokry ślad opon, guma po poślizgu i piana za poduszkowcem; vN.x = czas powstania, vN.y = siła ----
export const WSTV = `attribute vec3 aPosition; attribute vec3 aNormal; attribute vec2 aUv0; uniform mat4 matrix_viewProjection; uniform float uTime; uniform float uRodz; varying vec3 vP; varying vec2 vUv; varying vec2 vW; void main(void){ vUv = aUv0; vW = vec2(uTime-aNormal.x,aNormal.y); if (vW.x<-.5) vW.x += 1000.; vP = aPosition; gl_Position = matrix_viewProjection*vec4(aPosition,1.); gl_Position.z -= uRodz<1.5 ? .0009*gl_Position.w/(1.+gl_Position.w*.05) : .0; }`;
export const WST = COMMON + `varying vec3 vP; varying vec2 vUv; varying vec2 vW; uniform float uRodz; void main(void){ gS = dot(vP.xz-uTrike.xz,uTrikeDir); float x = abs(vUv.x-.5)*2., a; vec3 c;
  if (uRodz<.5){ float b = fract(vUv.y*11.+abs(vUv.x-.5)*1.6), bi = smoothstep(.0,.12,b)*smoothstep(.62,.5,b); float z = 1.-smoothstep(1.5,6.,vW.x); a = vW.y*z*(.17*smoothstep(1.,.80,x)*(.55+.45*bi)+.26*smoothstep(.10,.0,abs(x-.90))*(.4+.6*vn(vP.xz*31.))); c = envDiff(vP,vec3(0.,1.,0.))*1.5+vec3(.045,.05,.062); }
  else if (uRodz<1.5){ float r = smoothstep(.10,.22,abs(fract(vUv.x*4.)-.5)); a = vW.y*(1.-smoothstep(18.,45.,vW.x))*smoothstep(1.,.86,x)*(.45+.55*r)*(.60+.55*vn(vP.xz*vec2(23.,19.))); a = min(a,.78); c = vec3(.006,.006,.007); }
  else { float w = vW.x*.35, n = vn(vP.xz*2.3+w)*.40+vn(vP.xz*6.-w)*.34+vn(vP.xz*17.+w)*.26, z = 1.-smoothstep(.0,5.5,vW.x); a = vW.y*z*smoothstep(.40+.30*(1.-z),.72+.12*(1.-z),n)*smoothstep(1.,.35,x+(n-.5)*.7)*.75; c = envDiff(vP,vec3(0.,1.,0.))*2.+vec3(.06,.07,.095); }
  if (a<.004) discard; outC(fog(c,vP)); gl_FragColor.a = a; }`;
// ---- ogień z rur i strumienie silników: stożek zwrócony ku kamerze, y = wzdłuż płomienia ----
export const PLOV = `attribute vec3 aPosition; attribute vec2 aUv0; uniform mat4 matrix_model; uniform mat4 matrix_viewProjection; uniform vec3 view_position; uniform vec4 uPlo; varying vec2 vUv; varying vec3 vP; void main(void){ vec3 o = matrix_model[3].xyz, os = normalize(mat3(matrix_model)*vec3(0.,0.,1.)); vec3 p = o+os*aUv0.y*uPlo.x; vec3 b = normalize(cross(os,view_position-p)); p += b*(aUv0.x-.5)*2.*uPlo.y; vUv = aUv0; vP = p; gl_Position = matrix_viewProjection*vec4(p,1.); }`;
export const PLO = COMMON + `varying vec2 vUv; varying vec3 vP; uniform vec4 uPlo; uniform vec3 uKo1; uniform vec3 uKo2; void main(void){ float y = vUv.y, f = uTime*7.+uPlo.w*13.; float n = vn(vec2(vUv.x*4.+uPlo.w*7.,y*5.-f*1.6))*.6+vn(vec2(vUv.x*9.,y*11.-f*2.7))*.4; float x = abs(vUv.x-.5)*2.+(n-.5)*.55*y; float sz = .34+.50*sqrt(y)*(1.-y*.75); float r = smoothstep(sz,sz*.15,x); float m = r*smoothstep(1.,.35,y+(n-.5)*.8)*smoothstep(.0,.04,y); float rd = smoothstep(.30,.0,x)*smoothstep(.55,.0,y); vec3 c = mix(uKo2,uKo1,clamp(m*1.3-.2*y,0.,1.))*m*3.+vec3(1.,.95,.85)*rd*5.; c *= .75+.25*sin(y*38.-f*9.)*step(.5,uKo1.b); gl_FragColor = vec4(gammaCorrectOutput(toneMap(c*uPlo.z*3.2)),1.); }`;
