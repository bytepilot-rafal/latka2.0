// Kod do węzłów Custom, przeniesiony z web/shaders.js. Sekcje //@ czyta zbuduj_poziom.py.
// Układ: W = położenie z Unreala w metrach, (x, z, y), czyli dokładnie układ wersji przeglądarkowej (Y w górę).
//@ WSPOLNE
float h21(float2 p){ float3 q = frac(p.xyx*.1031); q += dot(q,q.yzx+33.33); return frac((q.x+q.y)*q.z); }
float h11(float p){ p = frac(p*.1031); p *= p+33.33; p *= p+p; return frac(p); }
float2 h22(float2 p){ float3 q = frac(p.xyx*float3(.1031,.1030,.0973)); q += dot(q,q.yzx+33.33); return frac((q.xx+q.yz)*q.zy); }
float vn(float2 p){ float2 i=floor(p),f=frac(p); f=f*f*(3.-2.*f); return lerp(lerp(h21(i),h21(i+float2(1,0)),f.x),lerp(h21(i+float2(0,1)),h21(i+float2(1,1)),f.x),f.y); }
float md(float a, float b){ return a-b*floor(a/b); }
float3 lin(float3 c){ return pow(max(c,0.),2.2); }   // import zapisuje kolory wierzchołków w sRGB
float2 rip(float2 p, float t){ float2 i=floor(p), f=frac(p)-.5; float2 r = h22(i+floor(t+h21(i))*7.13); float ph = frac(t+h21(i)); float2 o = f-(r-.5)*.55; float d = length(o); float w = d-ph*.42; float a = sin(w*62.)*smoothstep(.075,0.,abs(w))*(1.-ph)*(1.-ph); return o/(d+.001)*a; }
//@ SCIANA
float3 W = WP.xzy/100.; float3 g = normalize(VN).xzy;
float wet = clamp(.45+.5*vn(float2(W.z*1.7+W.x,W.y*.35))-.03*W.y+max(g.y,0.)*.5,0.,1.);
Rough = clamp(R*lerp(1.,.5,wet),.08,1.); Norm = N; return C*lin(VC)*lerp(1.,.62,wet);
//@ JEZDNIA
float3 W = WP.xzy/100.; float3 g = normalize(VN).xzy; float2 w = W.xz; float up = step(.7,g.y); float dist = length(Cam-WP)/100.; float3 alb = C*lin(VC);
float ph = Texture2DSample(Pud,PudSampler,w*.052).r+.22*(Texture2DSample(Pud,PudSampler,w*.19+.3).r-.5);
float edge = lerp(smoothstep(3.1,4.5,abs(w.x))*.10+.05*exp(-pow(abs((abs(w.x)-1.6)*1.7),2.)),0.,PAVE);
float water = smoothstep(.565,.68,ph+edge-PAVE*.02)*up; float damp = smoothstep(.30,.58,ph+edge+PAVE*.06);
if (PAVE<.5) { float wear = smoothstep(.30,.62,vn(w*9.)*.45+vn(w*2.3)*.55); float dash = step(abs(w.x),.07)*step(frac(-w.y/6.),.5); float ed = step(abs(abs(w.x)-4.12),.06);
  float zb = step(frac(w.x+.25),.5)*step(abs(w.x),3.9)*(step(abs(w.y+52.),1.7)+step(abs(w.y+104.),1.7)); alb = lerp(alb,float3(.52,.5,.46),clamp(dash+ed+zb,0.,1.)*wear*.8); }
alb *= lerp(.95,.55,damp)*lerp(1.,.55,PAVE);
float nr = 1.-smoothstep(9.,26.,dist); float2 rp = (rip(w*2.6,T*1.25)+rip(w*4.1+7.7,T*1.55)+.6*rip(w*6.7+3.1,T*1.8))*nr;
float2 wob = (float2(vn(w*3.+T*.7),vn(w*3.-T*.6+9.))-.5)*.012;
Rough = lerp(lerp(.42,.24,damp),.02,water); Norm = normalize(lerp(normalize(float3(N.xy*BUMP*.65+rp*.05,1.)),normalize(float3(rp*.12+wob,1.)),water)); return alb;
//@ SZYBA
float3 n = normalize(VN).xzy; float3 d = normalize(WP-Cam).xzy; float3 rd = float3(-d.z,d.y,max(dot(d,-n),.02)); float2 uv = float2(UV0.x,1.-UV0.y); float2 S = float2(UV1.x,1.-UV1.y); float3 W = WP.xzy/100.; float3 vc = lin(VC); float shop = step(.5,VA); float dp = lerp(3.0,2.3,shop);
float ext = lerp(1.,1.9,shop); float3 lo = float3(-ext,lerp(-.95,-.45,shop),0.), hi = float3(S.x+ext,S.y+.35,dp); float3 o = float3(uv,0.); rd += (abs(rd)<1e-5)*1e-5;
float3 t3 = (lerp(lo,hi,step(0.,rd))-o)/rd; float t = min(t3.x,min(t3.y,t3.z)); float3 h = o+rd*t; float2 q = (h.xy-lo.xy)/(hi.xy-lo.xy);
float seed = h21(floor(W.yz*.35)+vc.rg*9.); float3 wall = lerp(float3(.55,.42,.30),float3(.40,.48,.46),step(.6,seed)); float3 c;
if (t3.z<=t+1e-4){ float k = floor(vc.g*8.); float2 cell = float2(md(k,4.),floor(k/4.)); float2 a = float2(q.x*lerp(1.,min(1.,(hi.x-lo.x)/3.6),shop),1.-q.y); c = Texture2DSampleLevel(Rooms,RoomsSampler,(cell+clamp(a,.01,.99))/float2(4.,2.),0).rgb*1.25; }
else if (t3.y<=t+1e-4){ if (rd.y>0.) { float lamp = smoothstep(.16,.10,abs(q.x-.5))*step(.15,h.z/dp)*step(h.z/dp,.85); c = float3(.5,.46,.4)+lamp*5.; } else { float2 f = floor(h.xz*2.5); c = lerp(float3(.10,.07,.05),float3(.17,.12,.09),md(f.x+f.y,2.)); } }
else { c = wall*.7; float sh = step(frac(h.y*2.4),.08); c = lerp(c,float3(.09,.06,.04),sh*shop); float fd = shop*(1.-sh)*.5*(1.-smoothstep(8.,26.,length(WP-Cam)/100.)); float2 hk = floor(h.zy*float2(6.,2.4)); float3 hc = float3(h21(hk),h21(hk+3.),h21(hk+7.)); c = lerp(c,hc*hc*float3(.75,.5,.38)*step(frac(h.y*2.4),.35+.55*hc.x),fd*1.8*step(.15,frac(h.z*6.))); }
float3 tint = lerp(float3(.55,.8,1.),float3(1.,.66,.36),vc.b); float dep = 1.-.5*h.z/dp; c *= tint*vc.r*dep*lerp(1.3,1.5,shop);
if (shop<.5){ float e = min(uv.x,S.x-uv.x)/S.x; float cw = .13+.22*seed; float f = smoothstep(cw+.02,cw,e+.012*sin(uv.y*9.)); float fold = .55+.45*sin(uv.x*62.+sin(uv.y*3.)); c = lerp(c,lerp(float3(.75,.62,.42),float3(.6,.25,.2),step(.55,seed))*tint*vc.r*fold*.62,f*.92); }
float F = .05+.85*pow(1.-max(dot(-d,n),0.),5.); return c*(1.-F);
//@ SZYLD
float s = lin(VC).g; float fl = 1.; if (s>.86) { float k = floor(T*14.); fl = lerp(1.,.25,step(.80,h11(k+s*91.))*step(.55,h11(floor(T*.7)+s*13.))); }
float3 c = Texture2DSample(Tex,TexSampler,float2(UV0.x,1.-UV0.y)).rgb; float l = max(c.r,max(c.g,c.b)); return c*(1.6+4.6*l*l)*fl;
//@ NEON
float f = max(dot(normalize(VN),normalize(Cam-WP)),0.); float3 c = lin(VC); return c*c*VA*lerp(2.2,6.5,f*f)+VA*f*f*f*.9*max(c.r,max(c.g,c.b));
//@ NEON_MOTORU
return lin(VC)*5.;
//@ WIEZOWIEC
float3 n = normalize(VN).xzy; float3 vc = lin(VC); float2 uv = float2(UV0.x,1.-UV0.y); float3 c = float3(.012,.014,.026); if (n.y<.5){ float2 g = float2(uv.x/2.6,uv.y/3.2); float2 i = floor(g), f = frac(g); float s = vc.r*37.+vc.g*11.; float r = h21(i+s); float w = step(.18,f.x)*step(f.x,.82)*step(.25,f.y)*step(f.y,.78);
  float on = step(.66+.2*vc.b*.5,r); float3 k = lerp(float3(1.,.62,.3),float3(.45,.75,1.),step(.7,h21(i*1.7+s))); c += w*(on*k*(.25+.9*h21(i+3.))+float3(.008,.012,.02));
  float ns = step(.982,h21(float2(floor(uv.x/5.2),s*3.)))*step(abs(f.x-.5),.12); c += ns*lerp(float3(1.,.05,.3),float3(.05,.7,1.),step(.5,vc.g))*2.2; }
return c;
//@ NIEBO
float3 d = normalize(WP-Cam).xzy; float2 q = d.xz/(abs(d.y)+.12); float n = vn(q*1.4+T*.012)*.55+vn(q*3.1-T*.02)*.3+vn(q*7.)*.15; float hz = exp(-max(d.y,0.)*3.6);
float3 c = lerp(float3(.010,.014,.034),float3(.115,.055,.125),hz*.85); c *= .55+.95*n; return c+float3(.02,.05,.07)*hz*smoothstep(.5,.9,n);
//@ DESZCZ
return float3(0.,0.,-frac(T*(1.05+.35*frac(RND*17.3))+RND*31.7)*900.);
