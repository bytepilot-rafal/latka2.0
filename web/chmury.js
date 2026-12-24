// Przestrzenne chmury: karta liczy je promień po promieniu do panoramy nieba, po kawałku na klatkę, a gotowe panoramy przenikają się. Wiatr przesuwa niebo między odświeżeniami,
// a ta sama chmura rzuca cień na ziemię (uChC: mapa gęstości całego pola). Dzięki temu koszt na klatkę jest mały i stały.
import * as pc from 'playcanvas';
const Z0 = 1100, Z1 = 2700, SR = 1700, POLE = 14400, N = 96, KAF = 98, NA = 980;
const VS = 'attribute vec2 aPosition; varying vec2 vU; void main(void){ vU = aPosition*.5+.5; gl_Position = vec4(aPosition,0.,1.); }';
// okresowy szum 3D: R kłęby (Perlin z Worleyem), G drobne kłaczki; warstwy z ułożone kafelkami z marginesem
const SZUM = /* glsl */`precision highp float; precision highp int; varying vec2 vU;
uint hs(ivec3 p, int s){ uint h = uint(p.x)*374761393u+uint(p.y)*668265263u+uint(p.z)*2147483647u*3u+uint(s)*1274126177u; h = (h^(h>>13))*1274126177u; h ^= h>>16; h = (h^(h>>13))*2654435761u; return h^(h>>15); }
float r1(ivec3 p, int s){ return float(hs(p,s)&0xffffffu)/16777216.; }
ivec3 md(ivec3 a, int p){ return ivec3(((a.x%p)+p)%p,((a.y%p)+p)%p,((a.z%p)+p)%p); }
float gr(ivec3 p, int s, vec3 f){ float a = r1(p,s)*6.2831853, b = r1(p,s+7)*2.-1., q = sqrt(1.-b*b); return dot(vec3(cos(a)*q,sin(a)*q,b),f); }
float perl(vec3 x, int p, int s){ ivec3 i = ivec3(floor(x)); vec3 f = fract(x), u = f*f*f*(f*(f*6.-15.)+10.); float r = 0.; for (int k=0;k<8;k++){ ivec3 o = ivec3(k&1,(k>>1)&1,k>>2); vec3 w = mix(1.-u,u,vec3(o)); r += w.x*w.y*w.z*gr(md(i+o,p),s,f-vec3(o)); } return r; }
float worl(vec3 x, int p, int s){ ivec3 i = ivec3(floor(x)); float m = 9.; for (int a=-1;a<2;a++) for (int b=-1;b<2;b++) for (int c=-1;c<2;c++){ ivec3 q = i+ivec3(a,b,c), Q = md(q,p); vec3 d = vec3(q)+vec3(r1(Q,s),r1(Q,s+1),r1(Q,s+2))-x; m = min(m,dot(d,d)); } return 1.-min(1.,sqrt(m)); }
void main(void){ vec2 px = floor(vU*${NA}.), k = floor(px/${KAF}.); float z = k.x+k.y*10.; if (z>=${N}.) { gl_FragColor = vec4(0.); return; } vec3 x = vec3(mod(px-k*${KAF}.-1.+${N}.,${N}.),z)/${N}.;
  float p = 0., am = 1.; int q = 4; for (int o=0;o<4;o++){ p += perl(x*float(q),q,o*31)*am; am *= .5; q *= 2; } p = p*.62+.5; float w = worl(x*4.,4,201)*.625+worl(x*8.,8,202)*.25+worl(x*16.,16,203)*.125;
  gl_FragColor = vec4(clamp(p+(w-.45)*.55,0.,1.),worl(x*6.,6,301)*.55+worl(x*12.,12,302)*.3+worl(x*24.,24,303)*.15,0.,1.); }`;
const GEST = /* glsl */`precision highp float; varying vec2 vU; uniform sampler2D uChS;
vec2 s3(vec3 p){ p = fract(p)*${N}.; float z = floor(p.z), w = p.z-z, z2 = z>${N - 2}.5?0.:z+1.; vec2 a = vec2(mod(z,10.),floor(z/10.))*${KAF}., b = vec2(mod(z2,10.),floor(z2/10.))*${KAF}.; return mix(textureLod(uChS,(a+p.xy+1.5)/${NA}.,0.).rg,textureLod(uChS,(b+p.xy+1.5)/${NA}.,0.).rg,w); }
float gest(vec3 q, float dokl){ float h = (q.z-${Z0}.)/${Z1 - Z0}.; if (h<=0.||h>=1.) return 0.; vec2 r = q.xy/${POLE}.;
  float pk = s3(vec3(r+vec2(.13,.37),.31)).r*.65+s3(vec3(r*3.+vec2(.6,.2),.77)).r*.35, wys = .16+.95*smoothstep(.45,.80,pk), prof = smoothstep(0.,.07,h)*smoothstep(wys,wys*.35,h); if (prof<=0.) return 0.;
  float b = s3(vec3(r*4.,q.z/3600.)).r, cov = smoothstep(.44,.74,pk), d = b*prof-(1.-cov*.60)*.62; if (d<=0.) return 0.;
  if (dokl>.5){ float e = s3(vec3(r*12.,q.z/1200.+.4)).g*.44+s3(vec3(r*40.,q.z/360.)).g*.33; e += (dokl>1.5?s3(vec3(r*120.+e*.35,q.z/120.)).g:.42)*.23; float k = h<.18?1.-e:e; d -= (1.-k)*.30*(1.-.60*smoothstep(0.,.38,d)); } return clamp(d*3.6,0.,1.); }
`;
const PANO = GEST + /* glsl */`uniform vec3 uChO; uniform vec3 uSlo; uniform vec4 uChM; // skąd patrzymy, słońce, kroki
float hg(float c, float g){ return (1.-g*g)/pow(1.+g*g-2.*g*c,1.5)*.0795775; }
void main(void){ float el = vU.y*1.5707963, az = (vU.x-.5)*6.2831853; vec3 D = vec3(sin(az)*cos(el),cos(az)*cos(el),sin(el)), S = vec3(uSlo.x,-uSlo.z,uSlo.y); gl_FragColor = vec4(0.); if (D.z<.012) return;
  const float R = 6371000.; float b = R*D.z, a0 = ${Z0}.-uChO.z, a1 = ${Z1}.-uChO.z, t0 = -b+sqrt(b*b+2.*R*a0+a0*a0), t1 = -b+sqrt(b*b+2.*R*a1+a1*a1); if (t0>70000.) return; float c = dot(D,S), ph = (hg(c,.62)*.55+hg(c,-.15)*.45)*3.4+.18, dt = (t1-t0)/uChM.x, tr = 1., sl = 0., ot = 0., tw = 0., ws = 0.; vec3 q3 = fract(vec3(gl_FragCoord.xyx)*.1031); q3 += dot(q3,q3.yzx+33.33); float jit = fract((q3.x+q3.y)*q3.z);
  for (int k=0;k<160;k++){ if (float(k)>=uChM.x||tr<.01) break; float t = t0+(float(k)+jit)*dt; vec3 x = D*t+vec3(uChO.xy,uChO.z+t*t*(1.-D.z*D.z)/(2.*R)); float d = gest(x,t<14000.?2.:1.); if (d<=0.) continue;
    float od = gest(x+S*25.,1.)*50.+gest(x+S*80.,1.)*60.+gest(x+S*160.,0.)*110.+gest(x+S*300.,0.)*170.+gest(x+S*520.,0.)*270.+gest(x+S*900.,0.)*480.; float h = (x.z-${Z0}.)/${Z1 - Z0}.;
    float be = exp(-od*.0165)*.72+exp(-od*.0036)*.28, pr = 1.-.60*exp(-d*9.)*(c<.3?1.:.4), al = 1.-exp(-d*.033*dt); sl += tr*al*be*pr*ph*1.55; ot += tr*al*(.75+.8*smoothstep(0.,.6,h))*(.55+.45*exp(-d*1.5)); tw += tr*al*t; ws += tr*al; tr *= 1.-al; }
  if (ws<=0.) return; float za = exp(-tw/ws/42000.); gl_FragColor = vec4(sqrt(clamp(sl*za/4.,0.,1.)),clamp(ot*za*.5,0.,1.),clamp(tw/ws/40000.,0.,1.),(1.-tr)*za); }`;
const CIEN = GEST + `void main(void){ float s = 0.; for (int i=0;i<20;i++) s += gest(vec3(vU*${POLE}.,${Z0}.+(float(i)+.5)*70.),i<12?1.:0.)*70.; gl_FragColor = vec4(1.-exp(-s*.011),0.,0.,1.); }`;
/** kod wspólny dla shaderów dziennych: niebo z chmurami i cień chmur */
export const CHM_GL = /* glsl */`uniform sampler2D uNiebo; uniform sampler2D uChA; uniform sampler2D uChB; uniform sampler2D uChC; uniform vec4 uChP; uniform vec4 uChR; uniform vec4 uChW; // przesunięcie panoramy A i B, przenikanie, wiatr xy, siła cienia
float cienC(vec3 p){ if (uChW.w<.01) return 1.; float t = (${SR}.-p.y)/max(uSlo.y,.12); vec2 q = p.xz+uSlo.xz*t; return 1.-uChW.w*smoothstep(.10,.85,textureLod(uChC,vec2(q.x,-q.y)/${POLE}.+uChW.yz,0.).r); }
vec2 kier2(vec3 d){ return vec2(.5+atan(d.x,-d.z)*.15915494,clamp(asin(clamp(d.y,0.,1.))*.63661977,.0015,.998)); }
vec3 czyste(vec3 d){ vec3 c = textureLod(uNiebo,kier2(d)+vec2(uNoc.y,0.),0.).rgb; return c*c*6.*uNieb; }
vec4 chmury(vec3 d){ vec3 e = d*(uChP.w/max(d.y,.02)); return mix(textureLod(uChA,kier2(normalize(e+uChP.xyz)),0.),textureLod(uChB,kier2(normalize(e+uChR.xyz)),0.),uChW.x); }
vec3 niebo(vec3 d){ vec3 c = czyste(d); vec4 k = chmury(d); vec3 am = vec3(.20,.27,.40)*uNieb+vec3(.10,.09,.075)*uChm+uZorza*.22; c = c*(1.-k.a)+k.r*k.r*4.*vec3(5.2,4.75,4.15)*uChm+k.g*2.*am; float s = .5+.5*dot(d.xz/(length(d.xz)+1e-4),uZaz); return c+uZorza*exp(-max(d.y,0.)*5.5)*(.22+.78*s*s*s); }
`;
export function chmury({ dev, app, set, touch, maly }) {
  const W = maly ? 1024 : touch ? 2048 : 4096, H = W / 4, KX = maly ? 4 : touch ? 8 : 16, KY = maly ? 2 : touch ? 4 : 8, ILE = KX * KY, KROK = touch ? 72 : 112;
  const cel = (n, w, h, u, v) => { const t = new pc.Texture(dev, { name: n, width: w, height: h, format: pc.PIXELFORMAT_RGBA8, mipmaps: false, addressU: u, addressV: v, minFilter: pc.FILTER_LINEAR, magFilter: pc.FILTER_LINEAR }); return { t, rt: new pc.RenderTarget({ name: n, colorBuffer: t, depth: false }), o: [0, 0, 0], w: [0, 0] }; }, R = pc.ADDRESS_REPEAT, C = pc.ADDRESS_CLAMP_TO_EDGE;
  const sh = (n, f) => pc.ShaderUtils.createShader(dev, { uniqueName: 'chm' + n, attributes: { aPosition: pc.SEMANTIC_POSITION }, vertexGLSL: VS, fragmentGLSL: f }), szum = cel('chSzum', NA, NA, C, C), cien = cel('chCien', 512, 512, R, R), P = [cel('chA', W, H, R, C), cel('chB', W, H, R, C)];
  const rys = (c, s, r) => { dev.setBlendState(pc.BlendState.NOBLEND); dev.setDepthState(pc.DepthState.NODEPTH); dev.setCullMode(pc.CULLFACE_NONE); pc.drawQuadWithShader(dev, c.rt, s, r && new pc.Vec4(0, 0, W, H), r); };
  let sP = null, kaf = 0, cel_ = 0, mie = 0, wid = 0, pelne = 0, start = false; const wi = [0, 0], cam = [0, 0, 60], VX = 9, VY = 4;
  set('uChA', P[0].t); set('uChB', P[1].t); set('uChC', cien.t); set('uChP', [0, 0, 0, SR]); set('uChR', [0, 0, 0, SR]); set('uChW', [0, 0, 0, 0]);
  const kawalek = () => { const c = P[cel_]; if (!kaf) { c.o = [cam[0] + wi[0], cam[1] + wi[1], cam[2]]; set('uChO', c.o); } set('uChS', szum.t); set('uChM', [KROK, 0, 0, 0]); const x = kaf % KX, y = Math.floor(kaf / KX); rys(c, sP, new pc.Vec4(x * W / KX, y * H / KY, W / KX, H / KY)); if (++kaf >= ILE) { kaf = 0; pelne++; c.gotowe = true; mie = 1; wid = cel_; cel_ = 1 - cel_; } };
  const Z = { on: false, P, cam, wi, get pelne() { return pelne; }, /** wszystko naraz (zdjęcia, skok pory) */ calosc() { do kawalek(); while (kaf); Z.prz = wid; Z.krok(0, null); },
    prz: 0, krok(dt, p) { wi[0] -= VX * dt; wi[1] -= VY * dt; if (p) { cam[0] = p.x; cam[1] = -p.z; cam[2] = Math.min(900, Math.max(0, p.y)); } const d = wid - Z.prz; Z.prz += Math.sign(d) * Math.min(Math.abs(d), dt * 1.4); if (!pelne) Z.prz = 0; if (Z.prz === wid) mie = 0;
      const pr = c => [cam[0] + wi[0] - c.o[0], cam[2] - c.o[2], -(cam[1] + wi[1] - c.o[1]), SR - cam[2]]; set('uChP', pr(P[0])); set('uChR', pr(P[1])); set('uChW', [Z.prz, ((wi[0] / POLE) % 1 + 1) % 1, ((wi[1] / POLE) % 1 + 1) % 1, start ? .72 : 0]); } };
  app.on('prerender', () => { if (!Z.on) return; if (!start) { start = true; rys(szum, sh('Sz', SZUM)); set('uChS', szum.t); rys(cien, sh('Ci', CIEN)); sP = sh('Pa', PANO); if (maly) { Z.calosc(); return; } } if (mie && pelne) return; for (let i = pelne ? 1 : touch ? 2 : 8; i--;) { kawalek(); if (!kaf) break; } });
  return Z; }
