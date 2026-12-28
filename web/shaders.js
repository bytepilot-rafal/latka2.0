// Wszystkie shadery próbki. Światło stałe pochodzi z lightmapy wypalonej w Blenderze,
// odbicia z sond (env) i z kamery lustrzanej (jezdnia), a reflektor motoru liczony jest na żywo.
import { FALE } from './fale.js';
export const COMMON = /* glsl */`
precision highp float; precision highp int;
#define NSON 22
#include "gammaPS"
#include "tonemappingPS"
uniform vec3 view_position;
uniform sampler2D uEnvS; uniform sampler2D uEnvB;
uniform float uTime; uniform vec3 uHeadPos; uniform vec3 uHeadDir; uniform vec3 uTrike; uniform vec2 uTrikeDir; uniform float uBrake; uniform vec3 uNeon; uniform float uCof; uniform vec4 uWiatr; uniform vec4 uOgien; uniform vec4 uStrumien; uniform vec4 uSwG[5]; uniform vec4 uSwK[5]; uniform float uSwN; // błysk z rur i łuna silników wodnych: położenie i moc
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
#ifdef ZYWE
uniform mediump samplerCube uEnvZ; uniform vec4 uEnvZc[6]; // ulica fotografowana na żywo wokół motoru; każda ściana pamięta, skąd ją zrobiono
vec4 zywe(vec3 p, vec3 d, float r){ vec3 a = abs(d); int f = a.x>=a.y&&a.x>=a.z?(d.x>0.?1:0):a.y>=a.z?(d.y>0.?2:3):(d.z>0.?4:5); vec4 C = uEnvZc[f]; vec3 q = p-C.xyz; float w = C.w*smoothstep(34.,15.,length(q)); if (w<=0.) return vec4(0.); float b = dot(q,d); vec3 e = q+d*(-b+sqrt(max(b*b-dot(q,q)+625.,0.))); return vec4(min(textureLod(uEnvZ,vec3(-e.x,e.yz),r*7.).rgb,vec3(9.)),w); }
#endif
vec3 env(vec3 p, vec3 d, float rough){
  vec4 z_ = vec4(0.);
#ifdef ZYWE
  if (rough<.45) { z_ = zywe(p,d,rough); z_.a *= smoothstep(.45,.25,rough); if (z_.a>.995) return z_.rgb; }
#endif
  int k; float w; sonda(k,w); vec3 d0 = envDir(p,d,k), d1 = envDir(p,d,k+1);
  vec3 b = mix(envTap(uEnvB,d0,k,.02),envTap(uEnvB,d1,k+1,.02),w);
  if (rough > .6) return b;
  vec3 s = mix(envTap(uEnvS,d0,k,.003),envTap(uEnvS,d1,k+1,.003),w);
  return mix(mix(s,b,smoothstep(.05,.6,rough)),z_.rgb,z_.a); }
vec3 envDiff(vec3 p, vec3 n){ int k; float w; sonda(k,w); return mix(envTap(uEnvB,n,k,.1),envTap(uEnvB,n,k+1,.1),w); }
vec3 fog(vec3 c, vec3 p){
  vec3 v = p-view_position; float d = length(v); v /= d;
  float dens = 1.-exp(-d*(.0034+.0034*exp(-max(p.y-view_position.y+2.,0.)*.10)));
  vec3 fc = vec3(.026,.034,.058)+vec3(.085,.052,.062)*exp(-abs(v.y-.04)*7.)*(.6+.4*sin(p.z*.05));
  float mg = exp(-max(min(p.y,view_position.y),0.)*.40)*(1.-exp(-d*.0085))*(.45+.75*vn(p.xz*.040+uTime*.06)); c = mix(c,vec3(.070,.082,.115)+vec3(.05,.035,.03)*exp(-abs(v.y-.02)*9.),clamp(mg*.62,0.,.7)); // opar nisko nad rzeką
  return mix(c,fc,dens); }
// cienie na żywo: uCieM motor w świetle najbliższej latarni, uCieR ruchome rzeczy w reflektorze motoru
uniform highp sampler2D uCieM; uniform highp sampler2D uCieR; uniform mat4 uCieMV; uniform mat4 uCieRV; uniform float uCieMK; uniform float uCieRK;
float cieProb(highp sampler2D s, vec3 q, float r, int n){ float a = h21(gl_FragCoord.xy)*6.283, w = 0.; for (int i=0;i<n;i++){ float k = (float(i)+.5)/float(n); float b = a+float(i)*2.4; w += step(q.z,textureLod(s,q.xy+vec2(cos(b),sin(b))*sqrt(k)*r,0.).r); } return w/float(n); }
float cienM(vec3 p){ if (uCieMK<.02) return 1.; vec3 e = p-uTrike; if (dot(e,e)>42.) return 1.; vec4 q = uCieMV*vec4(p,1.); if (q.w<=0.) return 1.; vec3 u = q.xyz/q.w*.5+.5; u.z -= .0012; vec2 g = abs(u.xy-.5); if (max(g.x,g.y)>.49||u.z>=1.) return 1.; return 1.-uCieMK*smoothstep(.5,.40,max(g.x,g.y))*(1.-cieProb(uCieM,u,.0035+.0022*length(e),9)); }
float cienR(vec3 p, vec3 l){ if (uCieRK<.5) return 1.; vec4 q = uCieRV*vec4(p+l*(.05+.004*distance(p,uHeadPos)),1.); if (q.w<=.4||q.w>45.) return 1.; vec3 u = q.xyz/q.w*.5+.5; vec2 g = abs(u.xy-.5); if (max(g.x,g.y)>.495) return 1.; return cieProb(uCieR,u,.0030,5); }
float gW = .12; // jak szeroko światło reflektora zawija się na powierzchni
vec3 head(vec3 p, vec3 n, vec3 v, float gloss, vec3 alb, float f0){
  vec3 l = uHeadPos-p; float d2 = dot(l,l); l /= sqrt(d2); float c = dot(-l,uHeadDir); float spot = smoothstep(.80,.985,c);
  vec3 h = normalize(l+v); float nd = dot(n,l), nl = pow(clamp((nd+gW)/(1.+gW),0.,1.),1.+gW*1.3); float sp = pow(max(dot(n,h),0.),gloss)*(gloss+8.)*.04*f0*smoothstep(-.05,.15,nd); // reflektor ma swoją szerokość: światło miękko zawija się na krzywiznach
  if (spot<.004) return vec3(0.); vec3 k = vec3(1.,.95,.86)*spot*nl*(alb+sp)*30./(8.+d2*.22)*smoothstep(.02,1.3,d2)*cienR(p,l); return k/(1.+.42*max(k.r,max(k.g,k.b))); } // miękkie światła: nic tuż przed reflektorem nie robi się białą plamą
vec3 trikeGlow(vec3 p, vec3 n, vec3 alb){
  vec3 f = vec3(uTrikeDir.x,0.,uTrikeDir.y); vec3 l = uTrike+f*.1+vec3(0,.25,0)-p; float d2 = dot(l,l); vec3 c = uNeon*.55*max(dot(n,normalize(l)),0.)/(.12+d2*2.2);
  l = uTrike-f*1.05+vec3(0,.7,0)-p; d2 = dot(l,l); c += vec3(1.,.015,.02)*(.5+2.2*uBrake)*max(dot(n,normalize(l)),0.)/(.3+d2*1.6);
  if (uCof>0.){ l = uTrike-f*1.0+vec3(0,.74,0)-p; d2 = dot(l,l); l /= sqrt(d2); c += uCof*vec3(1.,.96,.88)*7.*smoothstep(.15,.75,dot(l,f))*max(dot(n,l),0.)/(.5+d2*.55); }
  if (uOgien.w>0.){ l = uOgien.xyz-p; d2 = dot(l,l); c += vec3(1.,.42,.10)*uOgien.w*(.25+.75*max(dot(n,normalize(l)),0.))/(.25+d2*.5); } if (uStrumien.w>0.){ l = uStrumien.xyz-p; d2 = dot(l,l); c += vec3(.05,.70,1.)*uStrumien.w*(.3+.7*max(dot(n,normalize(l)),0.))/(.4+d2*.6); }
  if (uSwN>.5) for (int i=0;i<5;i++){ l = uSwG[i].xyz-p; d2 = dot(l,l); float zs = uSwG[i].w; if (d2<zs*zs){ float f_ = 1.-d2/(zs*zs); c += uSwK[i].rgb*f_*f_*(.30+.70*max(dot(n,normalize(l)),0.))/(1.+d2*.10); } } // światła trybów gry: łuki, roboty, znaczniki
  return c*alb; }
void outC(vec3 c){ float su = c.x+c.y+c.z; if (!(su<3e5&&su>-3e5)) c = vec3(0.); gl_FragColor = vec4(gammaCorrectOutput(toneMap(min(max(vec3(0.),c),vec3(400.)))),1.); } // nieliczba w jednym pikselu rozlewała się w białą plamę
`;
export const CIENV = `attribute vec3 aPosition; uniform mat4 matrix_model; uniform mat4 matrix_viewProjection; void main(void){ gl_Position = matrix_viewProjection*(matrix_model*vec4(aPosition,1.)); }`;
export const VS = /* glsl */`
attribute vec3 aPosition; attribute vec3 aNormal; attribute vec2 aUv0; attribute vec2 aUv1; attribute vec4 aColor; attribute vec3 aR;
uniform mat4 matrix_model; uniform mat4 matrix_viewProjection;
varying vec3 vP; varying vec3 vN; varying vec2 vUv; varying vec2 vLm; varying vec4 vC; varying vec3 vR;
void main(void){ vR = aR; vec4 p = matrix_model*vec4(aPosition,1.); vP = p.xyz; vN = aNormal; vUv = aUv0; vLm = aUv1; vC = aColor*2.; gl_Position = matrix_viewProjection*p; }`;
// ruchome części: przekształcenie obiektu w teksturze uDyn (kolumna = numer): 0 oś i rodzaj, 1 obrót albo kierunek i kąt zgięcia, 2 przesunięcie i jasność
const DYN_ = glow => VS.replace('uniform mat4 matrix_model;', 'attribute float aI; uniform highp sampler2D uDyn; vec3 obr(vec4 q, vec3 v){ return v+2.*cross(q.xyz,cross(q.xyz,v)+q.w*v); }\nuniform mat4 matrix_model;').replace('vP = p.xyz; vN = aNormal;', `int k = int(aI+.5); vec4 a = texelFetch(uDyn,ivec2(k,0),0), b = texelFetch(uDyn,ivec2(k,1),0), c = texelFetch(uDyn,ivec2(k,2),0); vec3 nn = aNormal;
  if (a.w<.5) { p.xyz = a.xyz+c.xyz+obr(b,p.xyz-a.xyz); nn = obr(b,nn); }
  else if (a.w>1.5) { float h = max(p.y-a.y,0.); vec2 d = p.xz-b.xy; float l = length(b.zw), th = l*exp(-dot(d,d)*.34); if (th>.002) { vec2 os = b.zw/l; float s = sin(th), c_ = cos(th); vec4 q = vec4(vec3(os.y,0.,-os.x)*sin(th*.5),cos(th*.5)); nn = obr(q,nn); p.xz += os*h*s; p.y -= h*(1.-c_); } } // siatka i pręty: ukłon od miejsca trafienia
  else if (b.w!=0.) { float h = p.y-a.y, t = b.w*smoothstep(.46,.80,h)+b.w*.12*smoothstep(1.,4.5,h); vec3 os = vec3(b.z,0.,-b.x); vec4 q = vec4(os*sin(t*.5),cos(t*.5)); vec3 o = a.xyz+vec3(0.,.62,0.); p.xyz = o+obr(q,p.xyz-o); nn = obr(q,nn); }
  vP = p.xyz; vN = nn;`).replace('vC = aColor*2.;', glow ? 'vC = aColor*2.; vC.rgb *= sqrt(c.w);' : 'vC = aColor*2.;');
export const VSD = DYN_(false), VSDG = DYN_(true);
// pływająca kładka i oba trapy: to samo wzór co w ruchome.js
export const VSM = VS.replace('uniform mat4 matrix_model;', 'uniform vec4 uMostA; uniform vec4 uMostB; uniform vec4 uMostC; float plyw(vec2 q){ float d = (q.y-uMostB.x)/2.4; return uMostA.x+uMostA.y*(q.y-209.)+uMostA.z*(q.x-306.5)-uMostA.w*exp(-d*d); }\nuniform mat4 matrix_model;').replace('vP = p.xyz; vN = aNormal;', 'vec2 q = vec2(p.x,-p.z); bool tr = q.x<304.97&&q.y>211.4&&q.y<214.9&&p.y<.46; /* tratwa z pływaków: osobna, z własnym ruchem */ float t = clamp((224.-q.y)/6.,0.,1.), u = clamp((q.y-194.)/6.,0.,1.); if (tr){ vec2 d = q-vec2(303.3,213.15); p.y += uMostC.x+uMostC.y*d.x+uMostC.z*d.y-.13; p.x += -.95-.10*d.y+uMostC.w; p.z -= .10*d.x; } else p.y += q.y>218. ? plyw(vec2(q.x,218.))*t-uMostB.y*sin(3.14159*t) : q.y<200. ? plyw(vec2(q.x,200.))*u-uMostB.z*sin(3.14159*u) : plyw(q); vP = p.xyz; vN = normalize(aNormal+(tr?vec3(-uMostC.y*aNormal.y,0.,uMostC.z*aNormal.y):vec3(-uMostA.z*aNormal.y,0.,uMostA.y*aNormal.y)));');
export const VARY = `varying vec3 vP; varying vec3 vN; varying vec2 vUv; varying vec2 vLm; varying vec4 vC; varying vec3 vR;\n`;
const SURF = /* glsl */`
uniform sampler2D uTex; uniform sampler2D uNrm; uniform sampler2D uLm; uniform float uLmR; uniform float uBump;
uniform vec4 uLat[8]; // zepsute latarnie: x, z, jasność, promień plamy światła
float lat(){ float f = 1.; for (int i=0;i<8;i++) if (uLat[i].w>0.){ float d = distance(vP.xz,uLat[i].xy)/uLat[i].w; if (d<1.25) f *= mix(1.,mix(.20,uLat[i].z,smoothstep(.62,.30,d)),smoothstep(1.25,.75,d)); } return f; }
vec3 lm(){ vec3 c = texture2D(uLm,vLm).rgb; return c*c*uLmR*lat()+vec3(.075,.080,.105); }
vec3 nmap(vec3 n, vec3 t){ vec3 q1=dFdx(vP),q2=dFdy(vP); vec2 a=dFdx(vUv),b=dFdy(vUv); float s = sign(a.x*b.y-b.x*a.y);
  vec3 T = (q1*b.y-q2*a.y)*s, B = (q2*a.x-q1*b.x)*s; T = normalize(T+1e-9-n*dot(n,T)); B = normalize(B+1e-9-n*dot(n,B)); vec2 m=(t.xy*2.-1.)*uBump; return normalize(n+T*m.x+B*m.y); }
// głębia kostki, cegieł, dachówek i desek: wysokość z alfy mapy normalnych; uGle: głębokość w metrach, próbki, drobny detal: powtórzenia na kafel, siła
uniform sampler2D uDet; uniform vec4 uGle; float gWys = 1., gBli = 0.; vec3 gT, gB; vec2 gDx, gDy;
vec2 glebia(vec2 uv, vec3 g, vec3 v, float od){ gDx = dFdx(uv); gDy = dFdy(uv); if (uGle.x<=0.) return uv; float k = 1.-smoothstep(11.,24.,od); vec3 q1 = dFdx(vP), q2 = dFdy(vP); float d = gDx.x*gDy.y-gDx.y*gDy.x; if (abs(d)<1e-14) return uv; gT = (q1*gDy.y-q2*gDx.y)/d; gB = (q2*gDx.x-q1*gDy.x)/d; gT /= max(dot(gT,gT),1e-6); gB /= max(dot(gB,gB),1e-6);
  gBli = k; if (k<=0.) { gWys = textureGrad(uNrm,uv,gDx,gDy).a*2.-1.; return uv; } float nv = max(dot(g,v),.16), n = ceil(uGle.y*mix(1.,.5,nv)), kr = 1./n; vec2 st = -vec2(dot(v,gT),dot(v,gB))/nv*uGle.x*k*kr; float h = 1., w = textureGrad(uNrm,uv,gDx,gDy).a*2.-1., hp = h, wp = w;
  for (int i=0;i<18;i++){ if (w>=h||float(i)>=n) break; hp = h; wp = w; h -= kr; uv += st; w = textureGrad(uNrm,uv,gDx,gDy).a*2.-1.; } float a = w-h, b = hp-wp; uv -= st*clamp(a/(a+b+1e-5),0.,1.); gWys = clamp(mix(w,wp,clamp(a/(a+b+1e-5),0.,1.)),0.,1.); return uv; }
/** cień rzucany przez krawędzie kamieni w kierunku światła l */
float gleCien(vec2 uv, vec3 g, vec3 l){ if (uGle.x<=0.||gBli<=.01||uGle.y<9.) return 1.; float nl = max(dot(g,l),.10); vec2 st = vec2(dot(l,gT),dot(l,gB))/nl*uGle.x; float m = 0.; for (int i=1;i<5;i++){ float k = float(i)*.21*(1.-gWys); m = max(m,(textureGrad(uNrm,uv+st*k,gDx,gDy).a*2.-1.-gWys-k)*(1.25-.2*float(i))); } return 1.-gBli*clamp(m*4.5,0.,.85); }
/** detal widoczny z metra: ziarno, pory i rysy; z daleka mipmapy same go wygaszają */
void detal(vec2 uv, float od, inout vec3 nr, inout vec3 alb){ float k = 1.-smoothstep(10.,26.,od); if (k<=0.||uGle.w<=0.) return; vec3 d = texture2D(uDet,uv*uGle.z).rgb-.5; nr.xy += d.xy*uGle.w*k; alb *= 1.+d.b*1.5*uGle.w*k; }
`;
export const WALL = COMMON + VARY + SURF + /* glsl */`
uniform float uWear; uniform float uPia;
float stopa(vec2 w, float sk, float s){ vec2 q = w*sk; float r = floor(q.y); q.x += h11(r+s)*.7; vec2 i = vec2(floor(q.x),r); vec2 f = fract(q)-.5; float h = h21(i+s); if (h<.52) return 0.; f -= (h22(i+s)-.5)*vec2(.4,.5); float a = h*6.28+s; f = mat2(cos(a),-sin(a),sin(a),cos(a))*f/sk; float l = length(f*vec2(1.,2.5)); return (-smoothstep(.150,.07,l)*.62+.13*smoothstep(.06,.0,abs(l-.16)))*(.55+.45*h21(i+s+2.)); } // odcisk z wypchniętym brzegiem
float piach(vec2 w){ float z = vn(w*.35); return vn(w*1.3)*1.6+vn(w*3.7+9.)*.55+vn(w*11.)*.16+(sin(dot(w,vec2(4.,13.))+vn(w*1.4)*5.)*.5+.5)*.22*smoothstep(.40,.70,z)+stopa(w,1.15,3.)*.55+stopa(w+31.,.85,17.)*.6; }
void main(void){
  vec3 g = normalize(vN), toV = view_position-vP; float dl_ = length(toV); vec3 v = toV/dl_; vec2 uv = glebia(vec2(vUv.x,-vUv.y),g,v,dl_); vec3 t = textureGrad(uTex,uv,gDx,gDy).rgb; vec3 nr = textureGrad(uNrm,uv,gDx,gDy).rgb; vec3 alb = pow(t,vec3(2.2))*vC.rgb; detal(uv,dl_,nr,alb);
  gS = vR.x; float ht = max(vP.y-vR.z,0.); vec3 n = nmap(g,nr); if (uGle.x>0.) alb *= .72+.40*gWys;
  float wet = clamp(.45+.5*vn(vec2(vP.z*1.7+vP.x*1.3,vP.y*.35))-.03*ht+max(g.y,0.)*.5,0.,1.);
  if (uPia>.5 && g.y>.7 && vP.y<7. && vC.r>1.3*vC.b){ // plaża: nierówności, ślady stóp, ziarno, mokry pas przy wodzie
    vec2 w = vP.xz; float od = length(view_position-vP), bl = 1.-smoothstep(25.,60.,od), e = .035+od*.0025; float h0 = piach(w); vec2 gr = vec2(piach(w+vec2(e,0.))-h0,piach(w+vec2(0.,e))-h0)/e; float mo = smoothstep(1.05,.20,vP.y+.25*vn(w*.6)); n = normalize(g+vec3(-gr.x,0.,-gr.y)*.105*bl*mix(1.,.35,mo));
    float zi = h21(floor(w*420.)); alb = vec3(.235,.170,.098)*(.80+.13*h0*.6+.25*vn(w*.21))*(.86+.28*mix(.5,zi,1.-smoothstep(3.,11.,od))); alb *= mix(1.,.40,mo); alb = mix(alb,vec3(.05,.045,.03),.6*smoothstep(.72,.80,vn(w*2.3+50.)*.7+vn(w*9.)*.3));
    vec3 L = lm()*cienM(vP); L *= clamp(1.+1.7*(dot(n,normalize(v+vec3(.3,.45,0)))-dot(g,normalize(v+vec3(.3,.45,0)))),.30,1.9); vec3 c = alb*L+env(vP,reflect(-v,n),mix(.7,.12,mo))*(.02+.5*pow(1.-clamp(dot(n,v),0.,1.),4.))*mix(.25,1.,mo)*clamp(dot(L,vec3(.33))*2.+.2,0.,1.); c += head(vP,n,v,mix(10.,60.,mo),alb,.10*mo)+trikeGlow(vP,n,alb); outC(fog(c,vP)); return; }
  if (uPia<-.5 && g.y>.6){ vec2 w = vP.xz; float od = length(view_position-vP); float dl = smoothstep(4.,30.,od); vec3 t2 = pow(texture2D(uTex,mat2(.80,.60,-.60,.80)*w*.31+.37,dl*6.).rgb,vec3(2.2)); alb = mix(alb,t2*vC.rgb*(1.+dl*vec3(.62,.50,.30)),max(.45,dl*.94))*(.60+.40*vn(mat2(.83,.56,-.56,.83)*w*.037+7.)+.30*vn(mat2(.47,.88,-.88,.47)*w*.16)+.20*vn(mat2(.96,-.29,.29,.96)*w*.63)+.25*(vn(w*4.3)-.5)); alb *= mix(vec3(1.),vec3(1.18,1.02,.70),smoothstep(.42,.80,vn(mat2(.62,.78,-.78,.62)*w*.09+13.)*.55+vn(mat2(.90,.44,-.44,.90)*w*.71+5.)*.45)); } // trawnik: kępy, żółknące miejsca, bez powtórek kafla
  if (uWear>0. && abs(g.y)<.5){ // zużycie: zacieki, brud od ziemi, rysy, odpadający tynk
    vec2 h = vec2(dot(vP.xz,vec2(g.z,-g.x)),ht); float dl = 1.-smoothstep(30.,70.,length(view_position-vP));
    float zc = smoothstep(.52,.88,vn(vec2(h.x*6.,h.y*.35+7.))*.6+vn(vec2(h.x*17.,h.y*.6))*.4)*(.3+.7*vn(vec2(h.x*.45,h.y*.22))); alb *= 1.-.44*zc*uWear;
    float bz = exp(-ht*1.7)*(.45+.55*vn(h*vec2(2.2,3.))); alb = mix(alb,alb*vec3(.40,.39,.32),bz*.85*uWear); alb *= .88+.24*vn(h*.55+3.);
    float rs = smoothstep(.012,0.,abs(vn(h*vec2(.9,.7))+.35*vn(h*3.7)-.68))*smoothstep(.48,.66,vn(h*.31+9.))*dl; alb *= 1.-.6*rs*uWear;
    float od = smoothstep(.735,.752,vn(h*.8+31.)*.72+vn(h*4.3)*.28)*smoothstep(2.6,.7,ht)*smoothstep(.20,.42,ht)*uWear*step(2.6,vP.y-ht); float o2 = smoothstep(.735,.752,vn((h+vec2(.0,.02))*.8+31.)*.72+vn((h+vec2(0.,.02))*4.3)*.28)*smoothstep(2.6,.7,ht)*smoothstep(.20,.42,ht)*uWear*step(2.6,vP.y-ht); vec2 ce = h*vec2(3.85,12.5); ce.x += .5*mod(floor(ce.y),2.); vec2 cf = abs(fract(ce)-.5); float fu = smoothstep(.44,.48,cf.x)+smoothstep(.38,.46,cf.y); vec3 ceg = mix(vec3(.20,.075,.045)*(.7+.6*h21(floor(ce))),vec3(.17,.155,.135),clamp(fu,0.,1.)); alb = mix(alb,ceg,clamp(od*1.7,0.,1.)); alb *= 1.-.65*clamp(o2-od,0.,1.); n = normalize(n+vec3(0.,1.,0.)*(od-o2)*.8); // spod tynku wychodzi mur
    vec2 pc = vec2(floor(h.x/6.5),1.); float ph = h11(pc.x*3.7+floor(vP.y*.1)); if (ph>.80 && dl>0.){ vec2 q = vec2(fract(h.x/6.5)*6.5-3.25-(ph-.9)*9.,ht-1.55-(ph-.9)*2.); vec2 hs = vec2(.21,.30); vec2 e = abs(q)-hs+(vn(h*13.)-.5)*.05*step(.5,vn(h*2.1)); if (max(e.x,e.y)<0.){ float k = h11(ph*91.); vec3 pl = mix(vec3(.42,.40,.34),k<.33?vec3(.50,.06,.05):k<.66?vec3(.05,.16,.36):vec3(.48,.36,.05),step(.05,q.y)*step(vn(floor(q*vec2(26.,17.))),.62)); pl = mix(pl,vec3(.04),step(q.y,-.02)*step(.45,h21(floor(q*vec2(60.,26.))))*step(abs(q.x),.17)*step(.4,fract(q.y*26.))); alb = mix(alb,pl*.75*(.6+.5*vn(h*7.)),.85*dl); } } }
  alb *= mix(1.,.62,wet); float r = clamp(nr.b*mix(1.,.5,wet),.08,1.);
  vec3 L = lm()*cienM(vP); L *= clamp(1.+1.1*(dot(n,normalize(v+vec3(0,.35,0)))-dot(g,normalize(v+vec3(0,.35,0)))),.45,1.7);
  float F = .04+(1.-r)*.75*pow(1.-clamp(dot(n,v),0.,1.),5.); vec3 c = alb*L;
  float lum = dot(L,vec3(.3,.6,.1));
  c += env(vP,reflect(-v,n),r)*F*(1.-r*.75)*clamp(lum*2.+.25,0.,1.);
  c += head(vP,n,v,24.,alb,.25*(1.-r))+trikeGlow(vP,n,alb);
  outC(fog(c,vP)); }`;
// kępy liści: alfa z atlasu, światło (pierwiastek) w kolorze wierzchołka, lekkie kołysanie na wietrze
export const LEAFV = VS.replace('vP = p.xyz;', 'float fz = dot(p.xyz,vec3(.7,.9,.5)); p.xyz += vec3(sin(uTime*1.5+fz),.4*sin(uTime*2.3+fz*1.7),cos(uTime*1.2+fz*1.3))*.022; p.xyz += vec3(uWiatr.x,-.12,uWiatr.y)*uWiatr.z*(.045+.045*sin(uTime*1.9+p.x*.45+p.z*.38)+.018*sin(uTime*6.1+fz*5.)); vP = p.xyz;').replace('uniform mat4 matrix_model;', 'uniform float uTime; uniform vec4 uWiatr; uniform mat4 matrix_model;');
export const LEAF = COMMON + VARY + /* glsl */`
uniform sampler2D uTex;
void main(void){ vec4 t = texture2D(uTex,vUv); vec2 dx = dFdx(vUv)*vec2(1536.,512.), dy = dFdy(vUv)*vec2(1536.,512.); float lod = max(0.,.5*log2(max(dot(dx,dx),dot(dy,dy)))); if (t.a*(1.+.28*lod) < .46) discard;
  gS = vR.x; vec3 n = normalize(vN), v = normalize(view_position-vP); vec3 a = pow(t.rgb,vec3(2.2)); vec3 lc = vC.rgb*vC.rgb; lc = mix(vec3(dot(lc,vec3(.3,.6,.1))),lc,.84); lc /= 1.+1.9*max(lc.r,max(lc.g,lc.b)); float jas = dot(a,vec3(.33)), prz = pow(1.-min(abs(dot(n,v)),1.),1.5); vec3 c = lc*a*4.6*(.80+.45*h21(floor(vUv*vec2(96.,32.))))*mix(vec3(1.),vec3(1.30,1.22,.55),prz*.75); // listki pod światło są jaśniejsze i żółtsze
  vec3 alb = lc/(max(lc.r,max(lc.g,lc.b))+1e-4)*a*.32; float fr = pow(1.-min(abs(dot(n,v)),1.),3.);
  float L = max(lc.r,max(lc.g,lc.b)); c += env(vP,reflect(-v,normalize(n+(a-.4)*.5)),.7)*(.02+.10*fr)*smoothstep(.25,.7,jas)*clamp(L*20.+.25,0.,1.); // mokry połysk
  c += head(vP,n*sign(dot(n,uHeadPos-vP)+1e-5),v,18.,alb,.12)+trikeGlow(vP,n,alb);
  outC(fog(c,vP)); }`;
// trzciny: łodyga i liść prześwitują pod światło, kolba jest matowa; vUv.x: 0 łodyga, 1..2 liść z nerwem, 2 kolba
export const TRZ = COMMON + VARY + SURF + /* glsl */`
void main(void){ gS = vR.x; vec3 n = normalize(vN), v = normalize(view_position-vP); if (dot(n,v)<0.) n = -n; vec3 alb = vC.rgb; float li = step(.99,vUv.x)*step(vUv.x,1.9999), ko = step(1.99999,vUv.x); float x = fract(vUv.x);
  if (ko>.5) alb *= .75+.5*vn(vec2(vP.x*500.+vP.z*430.,vP.y*600.)); else alb *= .80+.35*vn(vec2(vP.y*9.,vP.x*40.+vP.z*40.)); if (li>.5) alb *= 1.-.25*smoothstep(.10,.0,abs(x-.5)), alb = mix(alb,vec3(.42,.31,.12),smoothstep(.65,1.,vUv.y)*.7);
  float h = clamp(vUv.x<.5?vUv.y*.7:.7,.25,1.); vec3 L = lm(); vec3 c = alb*L*1.5*h*(.7+.3*n.y+.35*li); float fr = pow(1.-clamp(dot(n,v),0.,1.),4.); c += env(vP,reflect(-v,n),.45)*(.03+.30*fr)*(1.-ko*.8)*clamp(dot(L,vec3(.5))+.15,0.,1.);
  vec3 l = normalize(uHeadPos-vP); c += head(vP,n,v,22.,alb*1.2,.10)+head(vP,-n,v,8.,alb*vec3(.8,1.,.45)*.7*li,.0)+trikeGlow(vP,n,alb); outC(fog(c,vP)); }`;
export const ROAD = COMMON + VARY + SURF + /* glsl */`
uniform sampler2D uPud; uniform sampler2D uRefl; uniform mat4 uReflVP; uniform float uPave; uniform vec4 uMir; uniform float uZeb[5]; uniform vec4 uStu[7]; uniform float uSplyw;
vec2 rip(vec2 p, float t){ vec2 i=floor(p), f=fract(p)-.5; vec2 r = h22(i+floor(t+h21(i))*7.13); float ph = fract(t+h21(i)); vec2 o = f-(r-.5)*.55; float d = length(o); float w = d-ph*.42; float a = sin(w*62.)*smoothstep(.075,0.,abs(w))*(1.-ph)*(1.-ph); return o/(d+.001)*a; }
void main(void){
  vec3 g = normalize(vN); vec3 toV = view_position-vP; float dist = length(toV); vec3 v = toV/dist; vec2 uv = glebia(vec2(vUv.x,-vUv.y),g,v,dist); vec3 t = textureGrad(uTex,uv,gDx,gDy).rgb; vec3 nr = textureGrad(uNrm,uv,gDx,gDy).rgb; vec3 alb = pow(t,vec3(2.2))*vC.rgb; detal(uv,dist,nr,alb);
  gS = vR.x; vec3 n = nmap(g,nr); vec2 w = vP.xz; float up = step(.7,g.y);
  float ph = texture2D(uPud,w*.052).r+.22*(texture2D(uPud,w*.19+.3).r-.5);
  float edge = mix((smoothstep(3.1,4.5,abs(vR.y))*.10+.05*exp(-pow((abs(vR.y)-1.6)*1.7,2.)))*step(abs(vR.y),4.6),0.,uPave);
  float szc = uGle.x>0. ? .62-gWys : 0.; if (uGle.x>0.) alb *= .66+.48*gWys; float water = smoothstep(.565,.68,ph+edge-uPave*.02+szc*.16)*up; float damp = smoothstep(.30,.58,ph+edge+uPave*.06);
  if (vR.y>90.) { // piaszczysta droga: ubite koleiny, jaśniejszy luźny piasek środkiem i po bokach, żwir
    float o = vR.y-100.+(vn(w*.23)-.5)*.55+(vn(w*1.7)-.5)*.22, k1 = exp(-pow((abs(o)-1.28)/.40,2.)), zn = vn(w*.31+4.)*.6+vn(w*2.9)*.4; float zw = smoothstep(.62,.80,vn(w*13.)*.55+vn(w*29.)*.45);
    alb *= mix(1.,.74+.12*zn,k1)*(1.+.13*exp(-o*o*5.)+.10*smoothstep(1.7,2.6,abs(o)))*(.84+.30*zn); alb *= mix(1.,.80+.45*h21(floor(w*31.)),zw*.55); alb = mix(alb,alb*vec3(.92,1.,.80),.5*exp(-o*o*6.)*smoothstep(.45,.7,vn(w*.6+21.))); }
  if (uPave<.5) { // pasy, przejście dla pieszych
    float wear = smoothstep(.30,.62,vn(w*9.)*.45+vn(w*2.3)*.55); float dash = step(abs(vR.y),.09)*step(fract(vR.x/6.),.5); float zb = 0.; for (int i=0;i<5;i++) zb += step(abs(vR.x-uZeb[i]),1.5); zb = min(zb,1.); dash *= 1.-zb; zb *= step(fract(vR.y/1.25+.25),.5)*step(abs(vR.y),4.3);
    alb = mix(alb,vec3(.52,.5,.46),clamp(dash+zb,0.,1.)*step(abs(vR.y),4.6)*wear*.8); }
  float lisc = 0., nurt = 0., olej = 0.; vec2 fala2 = vec2(0.);
  if (uPave<.5 && up>.5){ float ry = abs(vR.y), gu = smoothstep(3.55,4.40,ry)*step(ry,4.66); if (gu>0.){ float q = vR.x*1.5+uSplyw, a1 = vn(vec2(q,vR.y*8.)), a2 = vn(vec2(q*2.1+uSplyw*.6,vR.y*19.)); nurt = gu*smoothstep(.28,.62,a1*.6+a2*.4+gu*.25); fala2 = (vec2(a1,a2)-.5)*.10*gu; water = max(water,nurt*.92); damp = max(damp,gu*.9); } } // woda spływa rynsztokiem
  { float o1 = smoothstep(.655,.74,vn(w*.33+70.)*.8+vn(w*2.1)*.2); olej = o1*water*(1.-uPave); alb *= 1.-.45*o1*(1.-water); }
  if (up>.5 && dist<70.) { float da = 1.-smoothstep(35.,70.,dist), kr = uPave<.5 ? smoothstep(3.55,4.45,abs(vR.y))*step(abs(vR.y),4.65) : .30*smoothstep(.52,.78,vn(w*.42+40.)); float wl = 0.;
    if (uPave<.5 && abs(vR.y)<4.65) { // łaty w asfalcie ze smołowanym brzegiem, spękania, włazy
      float c0 = floor(vR.x/17.); vec2 hh = h22(vec2(c0,3.7)), pc = vec2((c0+.3+.4*hh.x)*17.,(hh.y-.5)*5.2), hs = vec2(.9+2.8*h21(vec2(c0,1.)),.45+.95*h21(vec2(c0,2.))); vec2 e = abs(vR.xy-pc)-hs+(vn(w*7.)-.5)*.06; float sd = max(e.x,e.y), jest = step(.3,h21(vec2(c0,9.))); float in1 = smoothstep(.02,-.02,sd)*jest;
      alb *= mix(1.,.62+.36*h21(vec2(c0,5.))+.12*(vn(w*24.)-.5),in1*da); float sm = exp(-abs(sd)*34.)*jest*da; alb *= 1.-.72*sm; n = normalize(mix(n,g,sm*.7));
      float pk = smoothstep(.018,0.,abs(vn(w*1.15)+.5*vn(w*3.4)-.76))*smoothstep(.46,.64,vn(w*.23+17.))*(1.-in1)*da; alb *= 1.-.66*pk; ph -= .05*in1;
      for (int i=0;i<7;i++){ vec2 q = w-uStu[i].xy; float d = length(q); if (d<.62){ float zl = smoothstep(.335,.325,d); vec2 q2 = q*15.; vec2 f2 = fract(q2)-.5; float gu = smoothstep(.40,.30,max(abs(f2.x),abs(f2.y)))*step(d,.27); float ob = smoothstep(.022,.0,abs(d-.33)); alb = mix(alb,vec3(.05,.047,.045)*(1.+.9*gu),zl); alb *= 1.-.85*ob; alb = mix(alb,vec3(.045,.045,.044),smoothstep(.62,.55,d)*(1.-zl)*.55); n = normalize(n+vec3(f2.x,0.,f2.y)*gu*.5*zl); wl = max(wl,zl); } } }
    alb = mix(alb,vec3(.050,.040,.026),kr*(.30+.55*vn(w*4.6))*da); // muł przy krawężniku i w fugach
    float gl = 1.-smoothstep(16.,34.,dist); if (gl>0.) for (int k=0;k<2;k++){ // mokre liście
      vec2 c = w*(6.2+float(k)*2.6)+float(k)*13.7, i = floor(c); float gest = (uPave<.5?.02+.50*kr*kr:.035+.30*kr)*(.35+1.3*vn(w*.8+float(k)*5.)); if (h21(i+11.)<gest){ vec2 o = h22(i+3.); float a = o.x*6.28; vec2 f = fract(c)-.5-(o-.5)*.45; f = mat2(cos(a),-sin(a),sin(a),cos(a))*f; f.y += f.x*f.x*.8; float l = length(f*vec2(2.5,5.2+2.*o.y)); float m = smoothstep(1.,.86,l+.10*sin(atan(f.y,f.x)*7.))*gl; vec3 kl = mix(mix(vec3(.17,.082,.018),vec3(.19,.125,.026),o.y),vec3(.085,.04,.018),step(.62,h21(i+29.))); kl *= .75+.5*smoothstep(.0,.10,abs(f.y)); alb = mix(alb,kl/mix(1.55,.72,uPave)*1.35,m*(1.-wl)); lisc = max(lisc,m); } }
    if (gl>0.) { vec2 c = w*1.9, i = floor(c); vec2 hh = h22(i+77.); float h = h21(i+5.); vec2 f = (fract(c)-.5-(hh-.5)*.7)/1.9; if (h<.16*uPave) alb = mix(alb,vec3(.035),smoothstep(.016+.012*hh.x,.012,length(f*vec2(1.,1.2)))*.7*gl); // wdeptnięta guma
      else if (h>.955){ float a = hh.x*6.28; f = mat2(cos(a),-sin(a),sin(a),cos(a))*f; if (hh.y<.6) { vec2 e = abs(f)-vec2(.022,.0042); alb = mix(alb,f.x>.010?vec3(.42,.20,.06):vec3(.55),step(max(e.x,e.y),0.)*gl); } else { vec2 e = abs(f+(vn(w*31.)-.5)*.012)-vec2(.045,.030); float m = step(max(e.x,e.y),0.)*gl; alb = mix(alb,vec3(.50,.49,.45)*(.7+.5*vn(w*60.)),m); lisc = max(lisc,m); } } } // niedopałki i mokry papierek
    water *= 1.-.75*lisc; }
  alb *= mix(.95,.55,damp)*mix(1.55,.72,uPave);
  float near = 1.-smoothstep(9.,26.,dist); vec2 rp = near>0. ? (1.25*rip(w*1.7+4.4,uTime*.95)+rip(w*2.6,uTime*1.25)+rip(w*4.1+7.7,uTime*1.55)+.6*rip(w*6.7+3.1,uTime*1.8))*near : vec2(0.);
  vec2 wob = (vec2(vn(w*3.+uTime*.7),vn(w*3.-uTime*.6+9.))-.5)*.012+fala2;
  vec3 nw = normalize(vec3(rp.x*.16+wob.x,1.,rp.y*.16+wob.y));
  vec3 nd = normalize(mix(n,g,.35)+vec3(rp.x*.05,0.,rp.y*.05)); n = normalize(mix(nd,nw,water)); float r = mix(mix(.42,.24,damp),.02,water);
  // odbicie z kamery lustrzanej, rozmyte i rozciągnięte w pionie zależnie od szorstkości
  vec4 q = uReflVP*vec4(vP,1.); vec2 ruv = q.xy/q.w*.5+.5; float persp = 1./(1.+dist*.09);
  vec2 bk = normalize(v.xz+1e-5), dn = n.xz-g.xz; ruv += vec2(dot(dn,vec2(bk.y,-bk.x)),dot(dn,bk))*vec2(.55,.75)*mix(.42,1.,water)*persp; vec3 R = vec3(0.); float lod = mix(log2(1.+r*42.),0.,water); float st = r*.62*(.35+persp); float j = h21(gl_FragCoord.xy)-.5; float ws = 0.;
  for (int i=0;i<6;i++){ float k = (float(i)+j*.9)/5.*2.-1.; float a = exp(-k*k*1.6); vec2 u2 = ruv+vec2(0.,k*st); vec3 s = textureLod(uRefl,clamp(u2,.002,.998),lod).rgb; R += min(s,vec3(14.))*a; ws += a; }
  R /= ws; float mw = 1.-smoothstep(.10,.55,abs(dot(vP,uMir.xyz)+uMir.w)); if (mw<.999) R = mix(env(vP,reflect(-v,normalize(mix(g,n,.6))),max(r,.05)),R,mw); float nv = clamp(dot(n,v),0.,1.); float F = mix(.085,.06,water)+(1.-r*.75)*pow(1.-nv,3.4)*1.05;
  if (olej>.01) R *= mix(vec3(1.),.80+.26*cos(6.283*(vn(w*1.5+uTime*.015)*2.2+nv*1.5+vec3(0.,.33,.67))),olej*.75); // tęczowa plama oleju
  vec3 L = lm()*cienM(vP); float occ = 1.; { vec3 d3 = vP-uTrike; vec2 f = uTrikeDir; vec2 lp = vec2(d3.x*f.y-d3.z*f.x, dot(d3.xz,f)); vec2 e = abs(lp-vec2(0.,.1))-vec2(.34,.85); float sd = length(max(e,0.))+min(max(e.x,e.y),0.); occ = mix(.12,1.,smoothstep(-.25,.42,sd)); }
  vec3 c = alb*L*occ*clamp(.55+.75*dot(n,normalize(v+vec3(0,1.2,0))),.3,1.4);
  c += R*F*(up>.5?1.:.25)*mix(occ,1.,.6);
  c += head(vP,n,v,mix(30.,260.,water),alb*1.6,mix(.35,.5,water))+trikeGlow(vP,n,alb*1.7+.012);
  outC(fog(c,vP)); }`;
export const GLASS = COMMON + VARY + /* glsl */`
uniform sampler2D uRooms; uniform sampler2D uGl; uniform vec4 uStl[8]; uniform vec4 uStlW[8]; uniform sampler2D uSzy; uniform mat4 uSzyVP; uniform vec4 uSzyP;
vec3 lustroSz(vec3 p, vec3 rn, vec3 n, vec3 c){ float w = uSzyP.w*step(abs(dot(p.xz,uSzyP.xy)+uSzyP.z),.05)*step(.98,dot(n.xz,uSzyP.xy)); if (w<=0.) return c; vec4 q = uSzyVP*vec4(p,1.); vec2 u = q.xy/q.w*.5+.5+(rn-n).xz*.35; return mix(c,min(texture2D(uSzy,vec2(u.x,u.y)).rgb,vec3(9.)),w); }
 // wybite witryny: środek i pół szerokości; pół wysokości, miejsce trafienia, czas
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
  float zyje = 1.; if (shop<.5&&zyje>.5){ // życie za firanką: światła gasną i zapalają się, w części okien miga telewizor, czasem ktoś przejdzie
    vec3 ow = vP-T*vUv.x-vec3(0.,vUv.y,0.); vec3 oi = floor(ow*1.6+.37); float hs = h21(oi.xz*.731+oi.y*17.13), hq = h21(oi.zx*1.37+oi.y*5.71), okr = 45.+140.*hq, ph = uTime/okr+hs*37., sl = floor(ph), fz = fract(ph)*okr; float on1 = step(h11(sl+hs*913.),hs<.25?.45:.86), on0 = step(h11(sl-1.+hs*913.),hs<.25?.45:.86), on = mix(on0,on1,smoothstep(.0,.25,fz));
    float tv = step(.70,hq)*step(.35,h11(sl*3.+hs*51.)); float kr = floor(uTime*(1.1+hs)+hs*90.), ks = fract(uTime*(1.1+hs)+hs*90.); float mi = mix(h11(kr-1.+hs*70.),h11(kr+hs*70.),smoothstep(0.,.12,ks)); mi = .30+.85*mi+.12*sin(uTime*21.+hs*40.)*step(.7,mi); vec3 ek = mix(vec3(.26,.46,1.),vec3(.85,.80,1.),h11(kr*1.7+hs*31.))*mi;
    float lum = max(vC.r,.03), jas = lum>.35?1.:min(.62/lum,9.); vec3 c1 = lum>.35?c:c*mix(1.,jas,step(h11(sl*7.+hs*77.),.22)); float wd = clamp(vUv.y/max(S.y,.4),0.,1.); vec3 ct = c/lum*.62*ek*(.55+.75*(1.-wd)); c = mix(mix(c*.045,c1,on),ct,tv);
    float os = step(.62,h11(sl*5.+hs*19.)); if (os>.5){ float px = S.x*.5+S.x*.75*sin(uTime*(.13+.11*hq)+hs*30.)+S.x*.25*sin(uTime*.41+hs*9.); vec2 q = vec2(vUv.x-px,vUv.y-S.y*.52); float glo = length(q*vec2(1.,.85))-.125, tu = max(abs(q.x)-.235+.10*smoothstep(-.35,-.10,q.y),q.y+.13); float cs = 1.-smoothstep(-.03,.07,min(glo,tu)); c *= 1.-.72*cs*max(on,tv); } }
  // odbicie ulicy i krople
  vec3 rn = normalize(n+vec3(0.,(vn(zy.xy*2.)-.5)*.02,0.)+T*(vn(zy.xy*2.+5.)-.5)*.03); float F = .05+.85*pow(1.-clamp(dot(-d,n),0.,1.),5.); float drops = smoothstep(.80,.95,vn(zy.xy*vec2(34.,26.)))*.35; float szklo = 1., ryski = 0.;
  if (shop>.5) for (int i=0;i<8;i++) if (uStlW[i].w>.5){ vec3 q = vP-uStl[i].xyz; vec2 l = vec2(dot(q,T),q.y), H = vec2(uStl[i].w,uStlW[i].x); if (abs(l.x)<H.x+.02 && abs(l.y)<H.y+.02 && abs(dot(q,n))<.2){
      vec2 tr = vec2(uStlW[i].y,-H.y*.35), w = l-tr; float a = atan(w.y,w.x), r = length(w), sek = 15., ia = floor(a/6.2832*sek), fa = fract(a/6.2832*sek), hh = h11(ia+float(i)*17.); // promieniste pęknięcia od miejsca trafienia
      vec2 b = H-abs(l); float br = min(b.x,b.y), zab = .035+.30*pow(hh,1.6)*(1.-abs(fa-.5)*1.7)+.05*h11(ia*3.+7.); szklo = step(br,zab); ryski = szklo*(smoothstep(.03,.0,abs(br-zab))*.9+smoothstep(.05,.0,min(fa,1.-fa))*.35+smoothstep(.012,.0,abs(br-zab*.55))*.3); } }
  c = szklo>.5 ? c*(1.-F)*(1.-drops*.4)+lustroSz(vP,rn,n,env(vP,reflect(d,rn),.05))*(F+drops*.15)+ryski*(vec3(.30,.36,.36)+env(vP,reflect(d,normalize(n+T*(ryski-.5))),.1)*.6) : c*1.12;
  outC(fog(c,vP)); }`;
export const SIGN = COMMON + VARY + /* glsl */`
uniform sampler2D uTex;
void main(void){ gS = vR.x; vec3 t = texture2D(uTex,vUv).rgb; vec3 c = pow(t,vec3(2.1)); float s = vC.g; float fl = 1.; if (s>.86) { float k = floor(uTime*14.); fl = mix(1.,.25,step(.80,h11(k+s*91.))*step(.55,h11(floor(uTime*.7)+s*13.))); }
  float l = max(c.r,max(c.g,c.b)); vec3 v = normalize(view_position-vP); vec3 n = normalize(vN); c = c*(1.6+4.6*l*l)*fl; c += env(vP,reflect(-v,n),.15)*(.04+.5*pow(1.-clamp(dot(n,v),0.,1.),5.)); outC(fog(c,vP)); }`;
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
// niebo to jeden trójkąt na cały ekran: kopuła z wielu trójkątów zostawiała na stykach czarne kreski
export const SKYV = `attribute vec3 aPosition; uniform mat4 matrix_projection; uniform mat4 matrix_viewInverse; varying vec3 vD; void main(void){ vD = mat3(matrix_viewInverse)*vec3((aPosition.xy+vec2(matrix_projection[2][0],matrix_projection[2][1]))/vec2(matrix_projection[0][0],matrix_projection[1][1]),-1.); gl_Position = vec4(aPosition.xy,.99999,1.); }`;
export const SKY = COMMON + /* glsl */`varying vec3 vD;
void main(void){ vec3 d = normalize(vD); vec2 q = d.xz/(abs(d.y)+.12); float n = vn(q*1.4+uTime*.012)*.55+vn(q*3.1-uTime*.02)*.3+vn(q*7.)*.15; float hz = exp(-max(d.y,0.)*3.6);
  vec3 c = mix(vec3(.011,.014,.028),vec3(.075,.058,.066),hz*.85); c *= .80+.45*n; c += vec3(.02,.05,.07)*hz*smoothstep(.5,.9,n);
  c = mix(c,vec3(.026,.034,.058)+vec3(.085,.052,.062)*exp(-abs(d.y-.04)*7.)*.6,smoothstep(.03,-.05,d.y)); outC(c); }`; // pod horyzontem kolor mgły: z lotu nie widać, gdzie kończy się mapa
// ---- motor i Łatka ----
export const RV = /* glsl */`
attribute vec3 aPosition; attribute vec3 aNormal; attribute vec4 aColor; uniform mat4 matrix_model; uniform mat4 matrix_viewProjection; uniform float uWave; uniform float uTime; uniform vec2 uGiecie; uniform vec2 uFut; uniform float uMrug; uniform vec4 uUszy;
varying vec3 vP; varying vec3 vN; varying vec4 vC; varying vec3 vO;
void main(void){ vec3 o = aPosition; if (uWave>0.) { float k = max(o.z,0.); o.y += sin(uTime*17.-k*13.)*k*.14*uWave; o.x += sin(uTime*11.-k*9.+1.)*k*.20*uWave+uGiecie.x*k*k; }
  if (uWave<0.) { float k = max(o.z,0.)+max(o.y,0.)*.8; o.x += uGiecie.x*k*k; o.y += uGiecie.y*k*k*.6; } // miękki ogon
  if (uMrug>0. && abs(aColor.r-.2196)<.008 && abs(aColor.g-.1412)<.008) { vec3 e = vec3(0.,.216,-.151), q = o-e; float a = uMrug*1.35, c = cos(a), n = sin(a); o = vec3(o.x,e.y+q.y*c+q.z*n,e.z-q.y*n+q.z*c); } // powieka
  if (uUszy.w>0.) { float k = smoothstep(.095,.165,abs(o.x))*smoothstep(-.02,.10,o.z+.10); k *= smoothstep(.30,.05,o.y); o.x += sign(o.x)*k*uUszy.x*.10+k*uUszy.z*.05; o.z += k*uUszy.y*.10; o.y += k*uUszy.x*.07; } // uszy
  if (uFut.x>0.) o += normalize(aNormal+vec3(0.,-.35,.25))*uFut.x*uFut.y;
  vec4 p = matrix_model*vec4(o,1.); vP = p.xyz; vN = mat3(matrix_model)*aNormal; vC = vec4(aColor.rgb*aColor.rgb,aColor.a); vO = aPosition; gl_Position = matrix_viewProjection*p; }`;
export const RIDER = COMMON + /* glsl */`
varying vec3 vP; varying vec3 vN; varying vec4 vC; varying vec3 vO; uniform vec4 uM; // szorstkość, metal, lakier, futro
uniform float uS; uniform float uFill; uniform vec2 uFut; uniform float uOko; uniform vec4 uBrud; uniform vec4 uBarwa; // rgb i włącznik: przemalowuje tylko to, co czerwone
void main(void){ float kry = 1.; if (uFut.x>0.) { vec3 q = vO*980., i = floor(q), f = fract(q)-.5, w = fwidth(q); float h = h21(i.xy+i.z*17.3), kl = .55+.65*vn(vO.xy*75.+vO.z*50.), da = smoothstep(.55,1.3,max(w.x,max(w.y,w.z))*.7); kry = mix(smoothstep(.10,-.10,uFut.x-(.30+.70*h)*kl)*smoothstep(.62,.40,dot(f,f)/(1.2-uFut.x)),pow(1.-uFut.x*.92,1.4)*kl,da); if (kry<.06) discard; }
  gS = uS+dot(vP.xz-uTrike.xz,uTrikeDir); vec3 n = normalize(vN); if (!gl_FrontFacing) n = -n; vec3 v = normalize(view_position-vP); vec3 alb = vC.rgb; if (uBarwa.w>.5) alb = mix(alb,uBarwa.rgb*clamp(alb.r*(uBarwa.w>1.5?1.:2.),.0,1.4),uBarwa.w>1.5?1.:smoothstep(2.2,4.,alb.r/(max(alb.g,alb.b)+.004))); float ao = vC.a*vC.a*.8+vC.a*.2; float r = uM.x, szkl = 0.; if (uOko>.5){ vec3 e = vO-vec3(sign(vO.x)*.0645,.216,-.151); if (dot(e,e)<.00082 && !(abs(alb.r-.0482)<.004&&abs(alb.g-.0199)<.003)){ szkl = 1.; r = .04; ao = 1.; if (alb.r>.3){ vec3 d = normalize(vec3(sign(vO.x)*.33,.06,-.94)); vec3 q = e-d*dot(e,d); float ro = length(q)/.0176, an = atan(q.y,dot(q,normalize(vec3(d.z,0.,-d.x)))); float pr = vn(vec2(an*9.,ro*2.))*.6+vn(vec2(an*23.,ro*3.+5.))*.4; alb = mix(vec3(.62,.27,.045),vec3(.30,.105,.018),smoothstep(.55,.98,ro))*(.62+.85*pr); alb *= 1.-.8*smoothstep(.88,1.,ro); } } // tęczówka z promieniami i ciemną obwódką
    else if (vO.z<-.285){ r = .20; vec2 q = vO.xy*620.+vec2(vn(vO.xy*160.),vn(vO.yx*160.+7.))*1.1, g0 = floor(q), d0 = vec2(0.), sr = vec2(0.); float b1 = 9., b2 = 9.;
      for (int j=-1;j<2;j++) for (int i=-1;i<2;i++){ vec2 g = g0+vec2(float(i),float(j)), d = g+.5+(h22(g)-.5)*.75-q; float k = dot(d,d); if (k<b1){ b2 = b1; b1 = k; d0 = d; sr = g; } else if (k<b2) b2 = k; } // kostkowana skóra nosa
      float ost = 1.-smoothstep(.45,1.3,max(fwidth(q.x),fwidth(q.y))), row = smoothstep(.02,.28,sqrt(b2)-sqrt(b1)), mok = .45+.55*smoothstep(.30,.62,vn(vO.xy*34.+3.)); // wilgoć leży nierówno
      n = normalize(n-vec3(d0,0.)*.36*ost*(.4+.6*row)); alb *= mix(1.,.62+.38*row,ost)*(.90+.14*h21(sr))*vec3(.86,.74,.70); szkl = .42*mok*mix(1.,.35+.65*row,ost); } } // mokry, chropawy nos
  if (uM.z>.5){ // krople na lakierze
    vec3 a = abs(n); vec2 p = (a.y>a.x&&a.y>a.z?vO.xz:a.x>a.z?vO.zy:vO.xy)*46.; vec2 i = floor(p), f = fract(p)-.5; vec2 o = (h22(i)-.5)*.5; float s = .10+.20*h21(i+3.); vec2 e = f-o; float dd = length(e); float m = smoothstep(s,s*.7,dd)*step(.45,h21(i+9.)); n = normalize(n+(a.y>a.x&&a.y>a.z?vec3(e.x,0.,e.y):a.x>a.z?vec3(0.,e.y,e.x):vec3(e,0.))*m*3.2); }
  if (uM.z<-2.5){ // kłębek wełny: nitki nawinięte w kilku kierunkach
    vec3 q = normalize(vO), a1 = vec3(.36,.8,.48), a2 = vec3(-.8,.36,.48), a3 = vec3(.6,-.48,.64); float o_ = vn(q.xy*2.6+q.z*1.7), w = o_<.42?dot(q,a1):o_<.58?dot(q,a2):dot(q,a3), s = sin(w*72.); alb *= .45+.55*smoothstep(-.9,.6,s); n = normalize(n+(o_<.42?a1:o_<.58?a2:a3)*cos(w*72.)*.55); }
  else if (uM.z<-.5){ // kamień i kora: szczegół z szumu w układzie przedmiotu
    vec3 q = vO; float zb = smoothstep(26.,8.,distance(view_position,vP)), a = vn(q.xy*3.1+q.z*2.7)*.5+vn(q.zy*3.4+q.x*2.1)*.5, b = vn(q.xz*13.+q.y*9.)*.5+vn(q.yz*17.+q.x*11.)*.5, d_ = vn(q.xy*61.+q.z*43.), ry = smoothstep(.035,.0,abs(a-.5))*.6+smoothstep(.05,.0,abs(b-.47))*.35;
    alb *= (.55+.55*a+.40*b)*(1.-ry*.75)*(1.+(d_-.5)*.7*zb); if (uM.z>-1.5) alb = mix(alb,vec3(.30,.29,.24),smoothstep(.62,.72,b)*smoothstep(.45,.7,a)*.45*smoothstep(.55,.9,q.z+a*.3));
    n = normalize(n+(vec3(vn(q.zy*4.),vn(q.xz*4.3),vn(q.xy*3.7))-.5)*.75+(vec3(vn(q.zy*15.),vn(q.xz*17.),vn(q.xy*14.))-.5)*.62+(vec3(vn(q.zy*58.),vn(q.xz*64.),vn(q.xy*61.))-.5)*.40*zb); }
  if (uM.w>.5){ float k = vn(vO.xy*vec2(210.,60.)+vO.z*90.)+vn(vO.zy*vec2(230.,70.)); alb *= .80+.2*k; n = normalize(n+(vec3(vn(vO.zy*170.),vn(vO.xz*150.),vn(vO.xy*160.))-.5)*.34); alb *= mix(1.,.90+.16*uFut.x,step(.001,uFut.y)); }
  float bl = 0.; vec3 blK = vec3(0.); float pies = step(.5,uM.w); if (uBrud.x+uBrud.y+uBrud.z>.004){ // błoto i piach: najwięcej nisko, bryzgi kończą się pojedynczymi kroplami
    float hb = vP.y-uTrike.y, il = mix(uBrud.x,uBrud.y,pies), gd = mix(smoothstep(1.25,.05,hb),smoothstep(1.75,.45,hb),pies); float sa = vn(vO.xy*13.+vO.z*11.), sb = vn(vO.zy*47.+vO.x*31.), sc = vn(vO.xz*150.+vO.y*97.), s = sa*.45+sb*.33+sc*.22; bl = smoothstep(-.03,.13,il*(.30+.85*gd)-s*1.02)*smoothstep(0.,.05,il); blK = mix(vec3(.115,.072,.040),vec3(.40,.30,.185),uBrud.w)*(.62+.45*sb+.35*sc); r = mix(r,.9,bl); if (uM.z>.5) n = normalize(n+(vec3(sb,sc,sa)-.5)*.5*bl); alb *= mix(1.,.50,uBrud.z*pies); r = mix(r,.38,uBrud.z*pies*(1.-bl)); }
  float nv = clamp(dot(n,v),0.,1.); vec3 D = envDiff(vP,n)*2.3+envDiff(vP,vec3(0,1,0))*.35*max(n.y,0.)+.012; D += uFill*vec3(1.,.88,.74)*max(dot(n,normalize(v+vec3(0.,.7,0.))),0.); vec3 c = alb*D*ao*(1.-uM.y); vec3 rf = reflect(-v,n); float so = mix(ao,1.,.25);
  vec3 F = mix(vec3(.04),alb,uM.y); F += (1.-F)*pow(1.-nv,5.)*(1.-r*.8); c += env(vP,rf,r)*F*so*(1.-uM.w*.7);
  if (uM.z>.5) c += env(vP,rf,.03)*(.045+.9*pow(1.-nv,5.))*so; if (szkl>0.) c += (env(vP,rf,.03)*(.07+.9*pow(1.-nv,4.))+pow(max(dot(rf,normalize(vec3(.25,.75,0.)+v*.5)),0.),90.)*vec3(1.,.93,.82)*.8)*szkl;
  if (uM.w>.5) c += envDiff(vP,normalize(n-v*.6))*pow(1.-nv,2.4)*.55*(alb+.05)*so;
  // światło latarni z góry: miękka krawędź
  n = normalize(n); float lp = pow(.5+.5*cos((gS-7.)*.4488),6.); vec3 lc = vec3(1.,.80,.56)*lp; vec3 ld = normalize(vec3(.15,1.,.12)); c += alb*(1.-uM.y)*lc*max(dot(n,ld),0.)*ao*.75+lc*pow(max(dot(n,normalize(ld+v)),0.),mix(16.,220.,1.-r))*(1.-r)*.9*so;
  if (uM.w<.5){ // łuna miasta i neonów z kół na metalu, gumie i lakierze: bez niej silnik ginie w czerni
    float hh = vP.y-uTrike.y; vec3 cy = (uNeon*.80+vec3(.136,.12,.05))*smoothstep(1.0,.05,hh); vec3 sd = normalize(vec3(-uTrikeDir.y,.45,uTrikeDir.x)); float b1 = smoothstep(.55,.98,dot(rf,sd)), b2 = smoothstep(.55,.98,dot(rf,vec3(-sd.x,sd.y,-sd.z)));
    c += F*so*(vec3(.34,.40,.62)*smoothstep(-.1,.8,rf.y)*.34+vec3(1.,.72,.45)*b1*.7+vec3(.62,.66,1.)*b2*.7+cy*smoothstep(.35,-.7,rf.y)*.6)+alb*(1.-uM.y)*ao*(cy*max(.25-n.y,0.)*.5+vec3(.05,.055,.08)*(.6+.4*n.y)); }
  if (bl>.0) c = mix(c,blK*(D+lc*max(dot(n,ld),0.)*.75)*(ao*.6+.4)+c*.06,bl*.95);
  outC(fog(c,vP)); if (uFut.x>0.) gl_FragColor.a = clamp(kry,0.,1.); }`;
// ślad na wodzie za masztem e-foila
export const SLADV = `attribute vec3 aPosition; attribute vec2 aUv0; uniform mat4 matrix_model; uniform mat4 matrix_viewProjection; varying vec3 vP; varying vec2 vUv; varying vec3 vO; void main(void){ vec4 p = matrix_model*vec4(aPosition,1.); vP = p.xyz; vO = aPosition; vUv = aUv0; gl_Position = matrix_viewProjection*p; }`;
export const SLAD = COMMON + `varying vec3 vP; varying vec2 vUv; varying vec3 vO; void main(void){ float x = abs(vUv.x-.5)*2.; float n = vn(vP.xz*7.)*.6+vn(vP.xz*17.)*.4; float b = smoothstep(.55,.9,x)*(1.-smoothstep(.93,1.,x))+.8*(1.-smoothstep(.0,.35,x)); float a = b*smoothstep(.30,.75,n)*pow(1.-vUv.y,1.6)*.55+.7*exp(-vUv.y*28.)*(1.-x); vec3 l = envDiff(vP,vec3(0.,1.,0.))*2.+vec3(.05,.06,.085); outC(fog(l,vP)); gl_FragColor.a = a; }`;
export const RGLOW = COMMON + `varying vec3 vP; varying vec3 vN; varying vec4 vC; varying vec3 vO; uniform vec4 uBarwa; void main(void){ vec3 c = vC.rgb; c = mix(c,uNeon*max(c.g,c.b),step(c.r*2.,c.b)); if (uBarwa.w>.5) c = uBarwa.rgb*max(c.r,max(c.g,c.b)); float red = step(c.g,.2)*step(.5,c.r); float cof = step(.9,vO.z)*step(.3,c.g); outC(c*mix(mix(5.,2.6+7.*uBrake,red),.35+16.*uCof,cof)); }`;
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
export const WATER = COMMON + VARY + FALE + /* glsl */`
uniform sampler2D uRefl; uniform mat4 uReflVP; uniform vec4 uMir; uniform vec4 uWod; uniform highp sampler2D uTeH; uniform vec4 uTe; uniform vec4 uKre[8]; // moc podmuchu, prędkość, skręt; kręgi: x, z, wiek, siła
/** dno pod falą: piasek w zmarszczkach, otoczaki, kępy glonów; k: ile widać szczegółu */
vec3 dnoK(vec2 q, float k){ float z = vn(q*.33+4.), f = sin(dot(q,vec2(2.6,8.4))+vn(q*.9)*6.+vn(q*3.)*1.5); vec3 a = mix(vec3(.36,.30,.20),vec3(.27,.23,.16),vn(q*.7+9.))*(1.+.16*f*k*smoothstep(.62,.35,z)); a *= .88+.24*vn(q*23.)*k+.12*(1.-k);
  float km = smoothstep(.46,.66,z); if (km>0.&&k>0.) for (int s=0;s<2;s++){ vec2 p = q*(s==0?3.1:7.3), c = floor(p), b = vec2(0.); float m = 9.; for (int i=0;i<9;i++){ vec2 g = c+vec2(float(i%3)-1.,float(i/3)-1.), h = h22(g+float(s)*31.); vec2 d = p-g-.5-(h-.5)*.7; float l = dot(d,d)/(.05+.13*h.x); if (l<m) { m = l; b = g; } } float o = h21(b+5.); if (o<.30+.62*km){ float r = smoothstep(1.,.72,m); a = mix(a*(1.-.45*k*smoothstep(1.9,1.,m)),mix(vec3(.30,.28,.25),vec3(.17,.14,.11),o*1.4)*(.75+.5*sqrt(max(1.-m,0.))),r*k); } }
  return mix(a,vec3(.075,.095,.040)*(.7+.6*vn(q*9.)),smoothstep(.60,.80,vn(q*.55+60.)*.75+vn(q*3.1)*.25)*.65); }
vec3 zalam(vec3 v, vec3 n, vec2 w, float gd, out float dr){ vec3 r = refract(-v,normalize(n+vec3(0.,1.6,0.)),.752); float gl = clamp(-gd,.02,2.6); dr = gl/max(-r.y,.35); return vec3(w.x+r.x*dr,-gl,w.y+r.z*dr); }
float dno(vec2 q){ vec2 a = (q-uTe.xy)*.5; if (a.x<0.||a.y<0.||a.x>uTe.z-2.||a.y>uTe.w-2.) return -3.; ivec2 i = ivec2(a); vec2 f = fract(a); return mix(mix(texelFetch(uTeH,i,0).r,texelFetch(uTeH,i+ivec2(1,0),0).r,f.x),mix(texelFetch(uTeH,i+ivec2(0,1),0).r,texelFetch(uTeH,i+ivec2(1,1),0).r,f.x),f.y); }
void main(void){ gS = vR.x; vec3 toV = view_position-vP; float dist = length(toV); vec3 v = toV/dist; vec2 w = vP.xz; float a = uTime; if (uFal.w>0.) { if (distance(w,uFal.xy)<uFal.z*.985) discard; }
  vec2 e = vec2(.05,0.); 
#define FALA(q) (vn((q)*vec2(.9,1.6)+a*vec2(.5,.3))*.5+vn((q)*vec2(2.7,3.7)-a*vec2(.7,.9))*.22+vn((q)*9.+a*1.7)*.07)
  float f0 = FALA(w); vec2 gr = vec2(FALA(w+e.xy)-f0,FALA(w+e.yx)-f0)/e.x*.16; { vec2 wd = normalize(uWiatr.xy+1e-4); vec2 b = vec2(-wd.y,wd.x); float g = .35+uWiatr.z; for (int k=0;k<4;k++){ float f = float(k), kt = (f-1.5)*.42, dl = 1.25+f*1.15; vec2 di = wd*cos(kt)+b*sin(kt); float ph = dot(w,di)*dl-a*sqrt(9.8*dl)*.62+vn(w*.21+f*7.)*5.; float s = .5+.5*sin(ph); gr += di*cos(ph)*(.35+.65*s*s)*(.060-.010*f)*g; } gr *= .55+.9*vn(w*.05-a*wd*.16); } // fale od wiatru i ciemniejsze plamy szkwałów
  float kp = 0.; for (int i=0;i<8;i++){ vec4 q = uKre[i]; if (q.w<=0.) continue; vec2 d = w-q.xy; float r = length(d), T = q.z, fr = 2.5*T+.8*(1.-exp(-T*5.)); if (r>fr+2.) continue; float sz = .7+.60*T, s = (r-fr+sz*.9)/sz, ob = exp(-s*s), k = 5.2/(1.+.13*T), f = (r-fr)*k, zn = q.w*exp(-T*.38)*smoothstep(9.,6.,T)/(1.+r*.07); vec2 n_ = d/(r+.02);
    gr += n_*cos(f)*ob*zn*1.35; kp = max(kp,ob*zn*smoothstep(.45,.95,sin(f))*(.35+.65*vn(w*5.+a*.4))*exp(-T*.30)); float sr = smoothstep(1.5,.1,r-T*.4)*exp(-T*1.3)*q.w; kp = max(kp,sr*smoothstep(.38,.62,vn(w*3.1+a*.5)*.6+vn(w*9.)*.4)); }
  if (uFal.w>0.) { gr += fale(w).yz; } gr /= 1.+dist*.018; float pi = 0., gd = dno(vec2(w.x,-w.y)); if (gd>-1.5 && dist<160.) { float fr = sin(gd*7.+a*.9+vn(w*.7)*3.), nn = vn(w*4.+vec2(a*.25,-a*.2))*.55+vn(w*11.-a*.3)*.30+vn(w*27.)*.15; pi = smoothstep(.50,.70,nn+.22*fr*smoothstep(-1.2,-.2,gd)-.30*(1.-smoothstep(-.75,-.08,gd)))*smoothstep(-.8,-.15,gd)*.24*(.4+.6*smoothstep(.25,.75,vn(w*.55+a*.1))); } if (uWod.x>.0){ vec2 q0 = w-uTrike.xz; float al = dot(q0,uTrikeDir), bo = dot(q0,vec2(-uTrikeDir.y,uTrikeDir.x)), rr = length(vec2(al*.72,bo)); vec2 kr = q0/(rr+.05); float fr = exp(-rr*.30)*smoothstep(.2,1.4,rr); gr += kr*sin(rr*7.5-a*13.)*.17*fr*uWod.x; gr += kr*(vn(w*11.+a*3.)-.5)*.5*exp(-rr*rr*.35)*uWod.x; // piana płynie na zewnątrz: dwie fazy przesunięcia przenikają się, więc wzór się nie rozciąga
    vec2 fz = fract(vec2(a*.45,a*.45+.5)); float wz = abs(fz.x*2.-1.); vec2 w1 = w-kr*fz.x*1.7, w2 = w-kr*fz.y*1.7+7.3; float pn = mix(vn(w1*5.)*.5+vn(w1*13.)*.32+vn(w1*31.)*.18,vn(w2*5.)*.5+vn(w2*13.)*.32+vn(w2*31.)*.18,wz);
    pi = pi*(1.-uWod.x*smoothstep(4.,2.,rr))+uWod.x*smoothstep(.46,.74,pn+.24*exp(-abs(rr-1.45)*2.6)-.05*rr)*smoothstep(3.6,1.2,rr)*.9; } pi = max(pi,min(kp,1.)*.8); vec3 n = normalize(vec3(-gr.x,1.,-gr.y));
  vec2 bk = normalize(v.xz+1e-5); vec4 q = uReflVP*vec4(vP,1.); vec2 ruv = q.xy/q.w*.5+.5; ruv += vec2(dot(n.xz,vec2(bk.y,-bk.x))*.30,dot(n.xz,bk)*.55)/(1.+dist*.03);
  vec3 R = vec3(0.); float ws = 0.; float j = h21(gl_FragCoord.xy)-.5; for (int i=0;i<5;i++){ float k = (float(i)+j)/4.*2.-1.; float g = exp(-k*k); R += min(textureLod(uRefl,clamp(ruv+vec2(0.,k*.05),.002,.998),1.5).rgb,vec3(14.))*g; ws += g; } R /= ws;
  float mw = step(.99995,uMir.y)*(1.-smoothstep(.05,.4,abs(dot(vP,uMir.xyz)+uMir.w))); vec3 r = reflect(-v,n); r.y = abs(r.y); // lustro przechylone na stoku przecinałoby taflę ciemną kreską if (mw<.999) { int k; float wk; sonda(k,wk); R = mix(mix(envTap(uEnvS,r,k,.003),envTap(uEnvS,r,k+1,.003),wk),R,mw); }
  float F = .03+.97*pow(1.-clamp(dot(n,v),0.,1.),4.); F = mix(F,.6,.25*smoothstep(20.,120.,dist)); vec3 c = vec3(.004,.010,.014)+envDiff(vP,vec3(0.,1.,0.))*vec3(.010,.022,.022)+R*F; if (gd>-1.7&&dist<34.) { float dr; vec3 b = zalam(v,n,w,gd,dr), al = dnoK(b.xz,1.-smoothstep(8.,24.,dist)), tr = exp(dr*vec3(-2.1,-1.2,-1.5)*1.6)*(1.-F)*smoothstep(-1.7,-1.2,gd); c += (al*envDiff(vP,vec3(0.,1.,0.))*1.1+head(b,vec3(0.,1.,0.),v,20.,al,0.))*tr; } c += head(vP,n,v,180.,vec3(.02,.03,.03),.4)*.5; c += trikeGlow(vP,n,vec3(.10,.13,.14)+pi*.5); c = mix(c,mix(envDiff(vP,vec3(0.,1.,0.))*1.1+vec3(.022,.027,.036),envDiff(vP,vec3(0.,1.,0.))*2.2+vec3(.07,.085,.11),clamp(uWod.x*smoothstep(6.,3.,distance(w,uTrike.xz)),0.,1.))+trikeGlow(vP,vec3(0.,1.,0.),vec3(.55)),clamp(pi,0.,.85)); outC(fog(c,vP)); }`;

// ---- modele stawiane w mieście: auta, łódki, przechodnie; numer materiału w uv, światło policzone w miejscu obiektu ----
export const OBJV = `attribute vec3 aPosition; attribute vec3 aNormal; attribute vec2 aUv0; attribute vec4 aColor; uniform mat4 matrix_model; uniform mat4 matrix_viewProjection; varying vec3 vP; varying vec3 vN; varying vec4 vC; varying vec3 vO; varying vec3 vNo; varying float vM; varying float vW; varying vec3 vKam; uniform vec3 view_position; uniform vec4 uWg[5]; uniform float uAuto; uniform vec2 uRam; uniform vec4 uWiatr; uniform float uTime; uniform vec4 uKr;
void main(void){ vec3 o = aPosition, nO = aNormal; vW = 0.; if (uKr.z!=0.&&aUv0.x>.5&&aUv0.x<2.5&&abs(o.x)>.5){ float zc = o.z<0.?uKr.z:uKr.w; vec2 d = vec2(o.y-.32,o.z-zc); if (dot(d,d)<.118){ float c = cos(uKr.x), s = sin(uKr.x); o.y = .32+d.x*c-d.y*s; o.z = d.x*s+d.y*c; nO.yz = vec2(nO.y*c-nO.z*s,nO.y*s+nO.z*c); if (zc<0.){ c = cos(uKr.y); s = sin(uKr.y); float px = sign(o.x)*.72, x = o.x-px, z = o.z; o.x = px+x*c+z*s; o.z = -x*s+z*c; nO.xz = vec2(nO.x*c+nO.z*s,-nO.x*s+nO.z*c); } o.z += zc; } } // koła toczą się, a przednie skręcają
  for (int i=0;i<5;i++) if (uWg[i].w>0.){ vec3 d = o-uWg[i].xyz; float r = .30+uWg[i].w*2.2, q = length(d*vec3(1.,.85,1.))/r; if (q<1.){ float f = (1.-q*q); f *= f; vec3 s = normalize(vec3(-uWg[i].x,.12,-uWg[i].z)*vec3(1.,1.,.55)); float z = sin(d.y*23.+uWg[i].x*9.)*sin(d.z*19.+d.x*21.); o += s*uWg[i].w*f*(1.+.28*z); vW = max(vW,f*min(1.,uWg[i].w*9.)); } }
  if (uAuto>-1.5&&uAuto<-.5&&aUv0.x>2.5&&aUv0.x<4.5){ float k = smoothstep(.19,.25,abs(o.x))*smoothstep(1.37,1.22,o.y)*step(.78,o.y); float a = (o.x<0.?uRam.x:uRam.y)*k; vec2 q = vec2(o.z,o.y-1.37); float c = cos(a), n = sin(a); o.z = q.x*c-q.y*n; o.y = 1.37+q.x*n+q.y*c; } // ręce w rytm kroku
  vec4 p = matrix_model*vec4(o,1.); if (uAuto>-1.5&&uAuto<-.5&&aUv0.x<1.5&&o.y>1.25){ float g = uWiatr.z*(.7+.3*sin(uTime*1.7+matrix_model[3].x))+uWiatr.w*exp(-length(matrix_model[3].xz-uWiatr.xy)*0.)*.0; float h = o.y-1.25; p.xz += uWiatr.xy*h*g*.16; float br = length(o.xz-vec2(.10,-.16)); p.y += sin(uTime*9.+o.x*8.+matrix_model[3].z)*br*br*.05*g+br*dot(normalize((mat3(matrix_model)*vec3(o.x-.10,0.,o.z+.16)).xz+1e-4),-uWiatr.xy)*.16*g; } // parasol w podmuchach
  { mat3 m = mat3(matrix_model); vKam = (view_position-matrix_model[3].xyz)*m/dot(m[0],m[0]); }
  vP = p.xyz; vN = mat3(matrix_model)*nO; vNo = aNormal; vC = vec4(aColor.rgb*aColor.rgb,aColor.a); vO = aPosition; vM = aUv0.x; gl_Position = matrix_viewProjection*p; }`;
export const OBJ = COMMON + /* glsl */`
varying vec3 vP; varying vec3 vN; varying vec4 vC; varying vec3 vO; varying vec3 vNo; varying float vM; varying float vW; varying vec3 vKam; uniform vec4 uPek; uniform vec2 uZde;
float kost(vec3 o, vec3 d, vec3 c, vec3 h){ vec3 a = (c-h-o)/d, b = (c+h-o)/d; vec3 m = min(a,b), M = max(a,b); float t0 = max(m.x,max(m.y,m.z)), t1 = min(M.x,min(M.y,M.z)); return t1>max(t0,0.)?max(t0,0.):99.; }
// wnętrze auta widziane przez szybę: fotele, zagłówki, kanapa, deska, kierownica
uniform vec4 uAut;
vec3 kabina(vec3 o, vec3 d, float wy, vec3 sw){ d += vec3(1e-4); float t = 99.; vec3 k = vec3(.0); for (int i=0;i<2;i++){ float s = i==0?-.36:.36; float a = min(kost(o,d,vec3(s,.80+wy,.36),vec3(.23,.31,.075)),kost(o,d,vec3(s,1.19+wy,.41),vec3(.12,.075,.045))); if (a<t){ t = a; k = vec3(.060,.056,.052); } }
  float b = min(kost(o,d,vec3(0.,.76+wy,1.16),vec3(.60,.27,.09)),kost(o,d,vec3(0.,.56+wy,.55),vec3(.70,.05,.9))); if (b<t){ t = b; k = vec3(.050,.047,.045); } b = kost(o,d,vec3(0.,.86+wy,-.62),vec3(.70,.10,.20)); if (b<t){ t = b; k = vec3(.022,.022,.025); }
  vec3 ko = vec3(-.36,1.00+wy,-.30), kn = normalize(vec3(0.,.45,1.)); float tk = dot(ko-o,kn)/dot(d,kn); if (tk>0.&&tk<t){ float ro = length(o+d*tk-ko); if (abs(ro-.175)<.016||ro<.05||(abs((o+d*tk-ko).x)<.018&&ro<.175)){ t = tk; k = vec3(.02); } }
  if (uAut.w>.5){ vec3 gl = (vec3(-.36,1.21+wy,.16)-o)/vec3(.095,.125,.11); vec3 dd = d/vec3(.095,.125,.11); float A = dot(dd,dd), B = dot(gl,dd), C = dot(gl,gl)-1., D = B*B-A*C; if (D>0.){ float q = (B-sqrt(D))/A; if (q>0.&&q<t){ t = q; k = (o+d*q).y>1.25+wy?vec3(.035,.025,.018):vec3(.33,.20,.14); } } gl = (vec3(-.36,.88+wy,.24)-o)/vec3(.23,.26,.15); dd = d/vec3(.23,.26,.15); A = dot(dd,dd); B = dot(gl,dd); C = dot(gl,gl)-1.; D = B*B-A*C; if (D>0.){ float q = (B-sqrt(D))/A; if (q>0.&&q<t){ t = q; k = vec3(.05,.07,.12); } } } // kierowca
  if (t>50.) return sw*.020; vec3 h = o+d*t; return k*sw*(.55+.9*smoothstep(.5,1.35,h.y-wy))*(.8+.4*vn(h.xy*30.+h.z*17.)); }
uniform sampler2D uAtlas; uniform vec3 uKol; uniform vec3 uKol2; uniform float uSuchy; uniform float uAuto; uniform float uGS; uniform vec3 uE; uniform vec3 uK; uniform vec3 uD; uniform float uSw;
uniform float uDl; // hamulec, kierunkowskazy, kierowca
void main(void){ gS = uGS; gW = .62; vec3 n = normalize(vN), v = normalize(view_position-vP); if (dot(n,v)<-.2) n = -n; float id = floor(vM+.5), ao = vC.a*vC.a*.75+vC.a*.25; vec3 alb = vC.rgb, em = vec3(0.); float r = .5, me = 0., lak = 0., szk = 0.;
  if (id<.5){ r = .32; lak = 1.; alb *= uAuto<-.5 ? (abs(uKol2.r-uKol.r)+abs(uKol2.b-uKol.b)>0.&&vO.y>1.7?uKol2:uKol) : uKol; } else if (id<1.5){ r = .22; me = 1.; } else if (id<2.5) r = .62; else if (id<3.5) r = .48; else if (id<4.5){ r = .82; alb *= uAuto<-2.5?vec3(1.):uAuto<-1.5?uKol2:uKol; } else if (id<5.5){ r = .3; lak = .6; } else if (id<6.5) r = .85; else if (id<7.5) { r = .05; szk = 1.; } else { r = .93; // beton lotniskowy: szczotkowana faktura, kruszywo, pory, rysy i zalane dylatacje płyt
    vec2 q = vO.xz; float fa = vn(q*vec2(1.6,2.1))*.5+vn(q*5.3)*.3+vn(q*17.)*.2, z1 = h21(floor(q*vec2(210.,210.))), od = length(view_position-vP), bl = 1.-smoothstep(5.,22.,od); float sz = vn(vec2(q.x*7.,q.y*160.)); alb *= .80+.34*fa; alb *= 1.+bl*((z1-.5)*.30+(sz-.5)*.22); float por = smoothstep(.84,.92,vn(q*120.)); alb *= 1.-.40*por*bl;
    vec2 d = vec2(abs(abs(q.x)-1.92),abs(fract((q.y+39.)/4.875+.5)-.5)*4.875); float sp = min(d.x,d.y); alb *= 1.-.72*smoothstep(.022,.010,sp); alb *= 1.-.16*smoothstep(.22,.0,sp); vec2 pl = floor(vec2((q.x+1.92)/3.84+8.,(q.y+39.)/4.875)); alb *= .92+.14*h21(pl+3.);
    float ry = abs(vn(q*.9+7.*h21(pl))+.35*vn(q*4.3)-.67); alb *= 1.-.50*smoothstep(.010,.002,ry)*step(.62,h21(pl+11.)); n = normalize(n+vec3((sz-.5)*.10,0.,(z1-.5)*.16)*bl); }
  if (uAuto<-2.5&&id>3.5&&id<4.5){ vec3 q = vO; float w = vn(vec2(q.x*190.+q.y*60.,q.z*34.+q.y*50.))*.6+vn(vec2(q.x*420.+q.y*130.,q.z*90.+q.y*120.))*.4; float g = smoothstep(.30,.70,vC.g+(w-.5)*.55); alb = mix(uKol,uKol2,g)*vC.r*(.62+.70*w); r = .72; n = normalize(n+(vec3(w)-.5)*vec3(.45,.30,.45)); } // sierść psa: r jasność, g łata drugiego koloru
  if (uAuto<-1.5&&uAuto>-2.5&&id>2.5&&id<3.5&&vC.r>vC.b*1.9){ r = .66; alb *= 1.22; em += alb*vec3(.95,.42,.28)*(uE*.34+uK*.20*(.5+.5*dot(n,uD)))*ao; } // skóra: światło przenika i jest cieplejsza w cieniu
  if (uAuto<-1.5&&uAuto>-2.5&&id>1.5&&id<2.5&&vO.y>1.3){ r = .78; } // włosy
  if (uAuto<-3.5&&id>6.5){ float mr = vO.x<0.?uAut.y:uAut.z; em += vO.z>0. ? (vC.g>.03?vec3(2.8,.95,.03)*mr:vec3(2.3,.03,.015)*(uSw*.30+uAut.x)) : vec3(3.0,2.7,2.2)*uSw*smoothstep(.16,.0,abs(abs(vO.x)-.72))+vec3(2.8,.95,.03)*mr*step(.80,abs(vO.x)); } else if (uAuto<-.5&&id>6.5&&id<7.5) em += vC.rgb*uSw; // świecące szkło rekwizytów, lampy furgonetki
  if (uAuto>-.5 && id<.5){ // maski: szyby, listwy, lampy
    vec3 no = normalize(vNo); float y = -vO.z/(1.+uDl), z = vO.y; vec2 px; float s = 213.33; if (abs(no.x)>.55 || (abs(no.x)>.42&&abs(no.y)<.5)) px = vec2((y+2.4)*s,400.-z*s); else if (no.y>(no.z<0.?.5:.74)) px = vec2((y+2.4)*s,620.+vO.x*s); else px = vec2((vO.x+1.15)*s+(no.z<0.?0.:512.),1240.-z*s);
    vec2 R = vec2(textureSize(uAtlas,0)); R = vec2(1240.*R.x/R.y,1240.); vec2 uv = (px+vec2(uAuto*1024.,0.))/R; vec3 a = textureLod(uAtlas,uv,clamp(log2(length(view_position-vP)*.16),0.,4.)).rgb; float cz = a.g;
    alb = mix(alb,vec3(.010,.010,.011),smoothstep(.45,.75,cz)); alb *= 1.-.85*smoothstep(.12,.32,cz)*(1.-smoothstep(.45,.75,cz)); lak *= 1.-.85*smoothstep(.5,.8,cz); r = mix(r,.55,smoothstep(.5,.8,cz)*(1.-a.r));
    szk = smoothstep(.4,.6,a.r); if (szk>.0){ r = mix(r,.04,szk); alb = mix(alb,vec3(.006,.007,.008),szk); float d = smoothstep(.0,.35,z-1.)*.5; alb += szk*vec3(.010,.010,.011)*d*vn(vO.zy*vec2(5.,4.)); }
    if (szk>.4) em += kabina(vO,normalize(vO-vKam),uAuto>1.5?.14:0.,uE+uK*.8)*szk*1.5;
    { float zd = vO.z<0.?uZde.x:uZde.y; if (zd>.5){ float m = smoothstep(1.72,1.80,abs(vO.z))*smoothstep(.55,.53,z)*step(.18,z); alb = mix(alb,vec3(.018)+vec3(.10)*step(.8,vn(vec2(vO.x*9.,z*14.)))*step(abs(z-.40),.05),m); lak *= 1.-m; r = mix(r,.7,m); } } // po zderzaku zostaje belka i dziury
    float l = smoothstep(.35,.6,a.b); if (l>0.){ bool tyl = vO.z>0.; float pk = tyl?(vO.x<0.?uPek.z:uPek.w):(vO.x<0.?uPek.x:uPek.y); vec2 q = vO.xy*vec2(26.,26.)+vO.zz*vec2(20.,0.); float zb = .55+.45*smoothstep(.1,.45,abs(fract(q.x)-.5)); alb = mix(alb,tyl?vec3(.22,.006,.008)*zb:vec3(.30,.32,.34)*zb,l); r = mix(r,.08,l); lak = mix(lak,1.,l); vec2 zk = fract(vec2(abs(vO.x)*7.5,vO.y*9.))-.5; float zar = exp(-dot(zk,zk)*16.); if (!tyl) { vec3 dv = normalize(vO-vKam); vec2 gla = vec2(abs(vO.x),vO.y)+dv.xy/max(abs(dv.z),.25)*.05; vec2 zz = fract(gla*vec2(6.5,8.))-.5; float od = length(zz); alb = mix(alb,mix(vec3(.05),vec3(.62,.64,.66),smoothstep(.46,.30,od)*(.5+.5*sin(od*60.))),l*.8); zar = exp(-od*od*22.); }
      em = l*uSw*(1.-pk)*(tyl?vec3(1.9,.03,.02)*(.45+zar):vec3(3.6,3.2,2.6)*(.12+1.3*zar)); if (tyl) em += l*uAut.x*(1.-pk)*vec3(2.6,.03,.015)*(.35+zar); em += l*step(.60,abs(vO.x))*(vO.x<0.?uAut.y:uAut.z)*vec3(3.0,1.05,.04)*(.35+zar); if (pk>.5){ vec2 q3 = vO.xy*55.+vO.z*40.; float pe = smoothstep(.10,.0,abs(vn(q3)-.5)); alb = mix(alb*.35,vec3(.30,.32,.33),pe); r = .35; } }
    if (szk<.5){ alb = mix(alb,vec3(.045,.038,.028),(1.-smoothstep(.22,.62,z))*.55*(.6+.6*vn(vO.zy*vec2(5.,9.)))); } } // błoto na progach
  if (vW>.02){ vec3 g = normalize(cross(dFdx(vP),dFdy(vP))); if (dot(g,v)<0.) g = -g; n = normalize(mix(n,g,min(1.,vW*1.6))); float rs = smoothstep(.60,.80,vn(vO.zy*vec2(6.,75.)+vO.x*31.))*smoothstep(.12,.5,vW)*(1.-szk); alb = mix(alb,vec3(.20,.20,.205),rs*.75); lak *= 1.-rs*.8; r = mix(r,.55,rs*.7); if (szk>.5) alb += vec3(.12)*smoothstep(.05,.0,abs(vn(vO.zy*14.)-.5))*smoothstep(.1,.4,vW); } // pogięta blacha: płaskie załamania i zdarty lakier
  float mok = uSuchy<.5&&(uAuto>-.5||lak>.5||szk>.5) ? 1. : .0; if (mok>.5 && id!=2.){ // krople i strużki na mokrej blasze
    vec3 a = abs(vNo); vec2 p = (a.y>a.x&&a.y>a.z?vO.xz:a.x>a.z?vO.zy:vO.xy)*38.; float ds = 1.-smoothstep(7.,16.,length(view_position-vP)); if (ds>0.){ vec2 i = floor(p), f = fract(p)-.5, o = (h22(i)-.5)*.5, e = f-o; float s = .10+.20*h21(i+3.), m = smoothstep(s,s*.7,length(e))*step(.40,h21(i+9.))*ds; n = normalize(n+(a.y>a.x&&a.y>a.z?vec3(e.x,0.,e.y):a.x>a.z?vec3(n.z*e.x,e.y,-n.x*e.x):vec3(e.x,e.y,0.))*m*2.4); } }
  if (uAuto>-1.5&&uAuto<-.5&&id>3.5&&id<4.5&&vO.y>.5&&vO.y<1.5){ // krój płaszcza: zapięcie, guziki, kieszenie, klapy, splot
    vec2 q = vO.xy; float ci = 0., fr = step(vNo.z,-.25); ci += smoothstep(.006,.002,abs(q.x-.012))*fr*step(q.y,1.36); vec2 gz = vec2(q.x-.034,(fract((q.y-.62)/.135)-.5)*.135); float gu = smoothstep(.0115,.0095,length(gz))*fr*step(q.y,1.27)*step(.66,q.y); ci += .7*smoothstep(.004,.0,abs(length(gz)-.012))*fr*step(q.y,1.27)*step(.66,q.y);
    ci += smoothstep(.005,.001,abs(q.y-.985+abs(q.x)*.10))*step(abs(abs(q.x)-.115),.052)*fr; float kp = q.y-1.27, kx = .012+kp*.42; ci += smoothstep(.007,.002,abs(abs(q.x)-kx))*step(0.,kp)*step(kp,.17)*fr; ci += smoothstep(.006,.001,abs(abs(q.x)-.182))*step(1.0,q.y)*step(q.y,1.36)*.6; ci += smoothstep(.005,.001,abs(q.y-.60))*.5;
    alb *= 1.-.55*clamp(ci,0.,1.); alb *= .90+.20*step(.5,fract((vO.x+vO.y)*260.))*step(.5,fract((vO.z-vO.y)*260.)); alb = mix(alb,vec3(.05,.045,.04)+alb*.4,gu); r = mix(r,.25,gu); lak = max(lak,gu*.5); n = normalize(n+vec3(0.,sin(q.y*31.+sin(q.x*17.)*2.)*.10,0.)*smoothstep(.17,.27,abs(q.x))); }
  if (id>3.5&&id<4.5||id>5.5&&id<6.5) n = normalize(n+(vec3(vn(vO.zy*26.),vn(vO.xz*26.),vn(vO.xy*26.))-.5)*.35); // fałdy materiału
  float nv = clamp(dot(n,v),0.,1.), kd = dot(n,uD); vec3 dif = uE*(.72+.38*n.y)+uK*(clamp(kd*.85+.15,0.,1.)); vec3 c = alb*(1.-me)*dif*ao;
  if (vO.y>1.7&&id<.5&&uAuto<-.5&&uAuto>-1.5) c += alb*uK*max(-kd,0.)*.55; // światło prześwieca przez parasol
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
export const KROP = COMMON + `varying vec2 vUv; varying vec3 vP; varying vec2 vA; void main(void){ float d = length(vUv-.5)*2.; gS = dot(vP.xz-uTrike.xz,uTrikeDir); vec3 b = vec3(.24,.25,.30); vec3 l = uTrike-vec3(uTrikeDir.x,0.,uTrikeDir.y)*1.05+vec3(0.,.7,0.)-vP; b += vec3(1.,.03,.03)*(.05+.35*uBrake)/(.3+dot(l,l)*1.6)+uCof*vec3(.5)/(.5+dot(l,l)); float a = vA.x; if (vA.y<.5) a *= smoothstep(1.,.0,d)*(.35+.65*vn(vP.xz*7.+vP.y*9.))*.42; else if (vA.y<1.5) a *= smoothstep(1.,.55,d)*.75; else if (vA.y<2.5) { a *= smoothstep(1.,.6,d)*.9; b *= vec3(1.1,.8,.5); } else if (vA.y<3.5) { vec2 q = (vUv-.5)*3.; float m = vn(q+vP.xz*1.7+vP.y)*.6+vn(q*2.3-vP.xz*2.)*.4; a *= smoothstep(1.,.1,d)*smoothstep(.15,.75,m)*.62; b = b*.42+vec3(.05,.05,.055); } else if (vA.y<4.5) { a *= smoothstep(1.,.2,d); b = mix(vec3(9.,2.2,.35),vec3(14.,9.,4.),smoothstep(.6,.0,d)); } else { vec2 q = vUv-.5; float w = h21(floor(vP.xz*30.)); if (q.x*1.3+q.y*(.6+w)>.32||q.y<-.38+w*.2) discard; a = min(1.,a*3.)*.75; b = b*.8+envTap(uEnvS,normalize(vec3(sin(uTime*17.+w*60.),.4,cos(uTime*13.+w*40.))),0,.01)*1.6; } outC(fog(b,vP)); gl_FragColor.a = a; }`;

// ---- wstęgi: mokry ślad opon, guma po poślizgu i piana za poduszkowcem; vN.x = czas powstania, vN.y = siła ----
export const WSTV = `attribute vec3 aPosition; attribute vec3 aNormal; attribute vec2 aUv0; uniform mat4 matrix_viewProjection; uniform float uTime; uniform float uRodz; varying vec3 vP; varying vec2 vUv; varying vec2 vW; void main(void){ vUv = aUv0; vW = vec2(uTime-aNormal.x,aNormal.y); if (vW.x<-.5) vW.x += 1000.; vP = aPosition; gl_Position = matrix_viewProjection*vec4(aPosition,1.); gl_Position.z -= uRodz<1.5 ? .0009*gl_Position.w/(1.+gl_Position.w*.05) : .0; }`;
export const WST = COMMON + `varying vec3 vP; varying vec2 vUv; varying vec2 vW; uniform float uRodz; void main(void){ gS = dot(vP.xz-uTrike.xz,uTrikeDir); float x = abs(vUv.x-.5)*2., a; vec3 c;
  if (uRodz<.5){ float w = x*.36, ta = max(vW.x,0.), cz = .055+.105*ta, kol = 0.; for (int k=0;k<3;k++){ float f = cz-float(k)*.055; if (f>.02) kol += smoothstep(.024+.010*ta,.0,abs(w-f+(vn(vec2(vUv.y*5.,float(k)*9.))-.5)*.03))*(1.-.3*float(k)); }
    float z = exp(-ta*1.15)*(1.-smoothstep(1.6,2.6,ta)); a = vW.y*z*(kol*.085+.045*smoothstep(.075,.03,w))*(.45+.55*vn(vP.xz*6.))*smoothstep(1.,.8,x); c = envDiff(vP,vec3(0.,1.,0.))*1.6+vec3(.05,.055,.066); } // ledwo widoczne kręgi rozchodzące się po wodzie
  else if (uRodz<1.5){ float r = smoothstep(.10,.22,abs(fract(vUv.x*4.)-.5)); a = vW.y*(1.-smoothstep(18.,45.,vW.x))*smoothstep(1.,.86,x)*(.45+.55*r)*(.60+.55*vn(vP.xz*vec2(23.,19.))); a = min(a,.78); c = vec3(.006,.006,.007); }
  else { float w = vW.x*.35, n = vn(vP.xz*2.3+w)*.40+vn(vP.xz*6.-w)*.34+vn(vP.xz*17.+w)*.26, z = 1.-smoothstep(.0,5.5,vW.x); a = vW.y*z*smoothstep(.40+.30*(1.-z),.72+.12*(1.-z),n)*smoothstep(1.,.35,x+(n-.5)*.7)*.75; c = envDiff(vP,vec3(0.,1.,0.))*2.+vec3(.06,.07,.095); }
  if (a<.004) discard; outC(fog(c,vP)); gl_FragColor.a = a; }`;
// ---- ogień z rur i strumienie silników: stożek zwrócony ku kamerze, y = wzdłuż płomienia ----
export const PLOV = `attribute vec3 aPosition; attribute vec2 aUv0; uniform mat4 matrix_model; uniform mat4 matrix_viewProjection; uniform vec3 view_position; uniform vec4 uPlo; varying vec2 vUv; varying vec3 vP; void main(void){ vec3 o = matrix_model[3].xyz, os = normalize(mat3(matrix_model)*vec3(0.,0.,1.)); vec3 p = o+os*aUv0.y*uPlo.x; vec3 b = normalize(cross(os,view_position-p)); p += b*(aUv0.x-.5)*2.*uPlo.y; vUv = aUv0; vP = p; gl_Position = matrix_viewProjection*vec4(p,1.); }`;
export const PLO = COMMON + `varying vec2 vUv; varying vec3 vP; uniform vec4 uPlo; uniform vec3 uKo1; uniform vec3 uKo2; void main(void){ float y = vUv.y, f = uTime*7.+uPlo.w*13.; float n = vn(vec2(vUv.x*4.+uPlo.w*7.,y*5.-f*1.6))*.6+vn(vec2(vUv.x*9.,y*11.-f*2.7))*.4; float x = abs(vUv.x-.5)*2.+(n-.5)*.55*y; float sz = .34+.50*sqrt(y)*(1.-y*.75); float r = smoothstep(sz,sz*.15,x); float m = r*smoothstep(1.,.35,y+(n-.5)*.8)*smoothstep(.0,.04,y); float rd = smoothstep(.30,.0,x)*smoothstep(.55,.0,y); vec3 c = mix(uKo2,uKo1,clamp(m*1.3-.2*y,0.,1.))*m*3.+vec3(1.,.95,.85)*rd*5.; c *= .75+.25*sin(y*38.-f*9.)*step(.5,uKo1.b); gl_FragColor = vec4(gammaCorrectOutput(toneMap(c*uPlo.z*3.2)),1.); }`;
