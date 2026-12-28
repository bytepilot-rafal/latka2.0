// Szklane miasto za Narwią: fasady ze szkła, w których odbija się prawdziwe miasto (dwa sześciany fotografowane z alei), pokoje z głębią za szybami, światło neonów i ekrany LED na ścianach.
import * as pc from 'playcanvas';
import { COMMON, VARY } from './shaders.js';
/** odbicie miasta z korektą położenia: z przodu widać rzekę i Serock, w alei drugą pierzeję */
export const MIA = /* glsl */`
//WARIANT
uniform samplerCube uMiaA; uniform samplerCube uMiaB; uniform vec4 uMia;
#ifdef DZIENNA
#define NOCY uNoc.x
vec3 nieboP(vec3 r){ return mix(mix(vec3(.10,.12,.14),vec3(.62,.72,.84),smoothstep(-.12,.10,r.y)),vec3(.20,.36,.66),clamp(r.y*1.7,0.,1.))*uNieb; }
vec3 swiat(vec3 n){ return vec3(.60,.76,1.02)*uNieb*(.52+.40*n.y)+uZorza*.35+SLK*cienC(vP)*max(dot(n,SLO),0.)*.92+vec3(.5,.25,.4)*exp(-max(vP.y-8.,0.)*.05)*.4*uNoc.x; }
#else
#define NOCY 1.
vec3 nieboP(vec3 r){ return vec3(.016,.022,.050)+vec3(.13,.05,.11)*exp(-abs(r.y+.02)*6.); }
vec3 swiat(vec3 n){ float low = exp(-max(vP.y-8.,0.)*.032), k = vn(vP.xz*.017+7.); return mix(vec3(.62,.12,.42),vec3(.10,.40,.62),smoothstep(.3,.7,k))*low*.55+vec3(.09,.13,.30)*(.42+.5*max(n.y,0.)); }
#endif
vec3 odb(vec3 p, vec3 r, float lod){ if (uMia.x<.5) return nieboP(r); bool a = p.x<770.&&r.x<0.; vec3 C = a?vec3(650.,40.,-230.):vec3(783.,45.,-230.), lo = a?vec3(150.,2.7,-760.):vec3(738.,2.7,-760.), hi = a?vec3(1200.,800.,330.):vec3(822.,800.,330.), iv = 1./(r+vec3(1e-4)), t = max((lo-p)*iv,(hi-p)*iv); float k = min(min(t.x,t.y),t.z); if (k<=1.) k = 260.; vec3 d = p+r*k-C; d.x = -d.x; return min(a?textureLod(uMiaA,d,lod).rgb:textureLod(uMiaB,d,lod).rgb,vec3(14.)); }
/** łuna i mgiełka nad ulicami: barwna, gęsta przy ziemi */
vec3 luna(vec3 c, vec3 p, float moc){ float d = length(p-view_position), h = exp(-max(min(p.y,view_position.y)*.5+p.y*.5-6.,0.)*.017), g = (1.-exp(-max(d-30.,0.)*.0030))*h*NOCY*moc; return mix(c,mix(vec3(.125,.030,.095),vec3(.020,.080,.130),smoothstep(.32,.68,vn(p.xz*.011+3.))),clamp(g,0.,.80)); }
`;
export const FS_SZKLO = COMMON + VARY + MIA + /* glsl */`
float bx(float f, float a, float b, float p){ return clamp((f-a)/p+.5,0.,1.)*clamp((b-f)/p+.5,0.,1.); }
vec3 bar(float a){ return a<.5?vec3(.03,.55,1.):a<1.5?vec3(1.,.035,.36):a<2.5?vec3(.42,.08,1.):a<3.5?vec3(1.,.16,.03):a<4.5?vec3(1.,.50,.12):vec3(.03,1.,.52); }
/** pokój za szybą: promień wpada do pudełka o ścianach, suficie z panelami i podłodze; przed nim biurka i ekrany */
vec3 pokoj(vec2 q, vec2 rs, vec3 d, float id, vec3 lc, float on, vec3 dz){ float gl = 4.5+3.5*h11(id*1.3+.7); vec3 o = vec3(clamp(q,vec2(.01),rs-.01),0.); float tx = (d.x>0.?rs.x-o.x:-o.x)/(abs(d.x)<1e-4?1e-4:d.x), ty = (d.y>0.?rs.y-o.y:-o.y)/(abs(d.y)<1e-4?1e-4:d.y), tz = gl/max(d.z,.02), t = min(tx,min(ty,tz)); vec3 h = o+d*t; float gleb = exp(-h.z*.15); vec3 a, e = vec3(0.);
  float ka = h11(id*2.1+3.); vec3 sc = mix(vec3(.62,.60,.56),ka<.2?vec3(.42,.20,.14):ka<.4?vec3(.16,.26,.36):vec3(.55,.56,.58),.6);
  if (t==ty) { if (d.y>0.) { a = vec3(.62); vec2 m = vec2(fract(h.x/1.5),fract(h.z/2.2+.2)); float s = max(length(fwidth(h.xz)),.02); e = lc*2.6*bx(m.x,.30,.70,s/1.5)*bx(m.y,.2,.8,s/2.2); } else a = mix(vec3(.16,.15,.15),vec3(.20,.13,.08),step(.6,ka)); }
  else if (t==tz) { a = sc; vec2 m = vec2(h.x/rs.x,h.y); a *= 1.-.7*bx(fract(m.x*2.+ka),.55,.88,.02)*bx(m.y,.9,2.1,.03)*step(.4,ka); a *= 1.-.55*bx(m.x,.06,.26,.01)*step(m.y,2.1); } else a = sc*.82;
  vec3 c = a*(lc*on*(.30+.55*gleb*(.55+.45*h.y/rs.y))+dz*gleb*.30)+e*on;
  float tc = (1.0+1.5*h11(id+5.))/max(d.z,.02); if (tc<t) { vec2 m = o.xy+d.xy*tc; float kol = floor(m.x/1.6), r = h11(kol+id*3.), x = fract(m.x/1.6)*1.6; float blat = step(m.y,.76)*step(.70,m.y)+step(m.y,.76)*step(abs(x-.1),.04)*1., mon = bx(x,.45,1.10,.03)*bx(m.y,.84,1.24,.03)*step(.35,r), glo = step(.55,r)*step(length((vec2(x,m.y)-vec2(1.32,1.22))*vec2(1.,.85)),.13), tul = step(.55,r)*step(abs(x-1.32),.23)*step(m.y,1.08); float m_ = max(max(blat,mon),max(glo,tul)); c = mix(c,vec3(.030,.030,.036)*(lc*on*1.6+dz*.5)+mon*vec3(.10,.32,.60)*on*step(.7,r)*.8,clamp(m_,0.,1.)); }
  return c; }
/** ekran LED na elewacji: światło w punktach co 80 cm, przez które widać szkło */
vec3 ekran(vec2 m, vec2 wym, float rodz, vec3 b, float s){ vec2 q = floor(m/.8); vec3 b2 = mix(b.zxy,vec3(.05,.5,1.),.35); float a = 0.; vec3 c = b;
  if (rodz<1.5) { float kol = floor(m.x/2.4), h = (.18+.75*vn(vec2(kol*.83+s,uTime*.85)))*wym.y; a = step(q.y*.8,h)*bx(fract(m.x/2.4),.10,.90,.05)*(.35+.9*exp(-(h-m.y)*.10))+1.6*exp(-abs(m.y-h-1.4)*2.2); c = mix(b2,b,clamp(m.y/wym.y*1.3,0.,1.)); }
  else if (rodz<2.5) { vec2 u = q*.8*.055; float w = sin(u.x*2.3+uTime*.5+3.*vn(u*1.2+uTime*.13))+sin(u.y*1.7-uTime*.42+2.*vn(u.yx+4.)); a = pow(.5+.5*cos(w*3.6),5.)*1.25+.10; c = mix(b,b2,.5+.5*sin(w*1.4+uTime*.2)); }
  else { float kol = q.x, v = 5.+9.*h11(kol*3.1+s), y = m.y+uTime*v+97.*h11(kol+s), L = 26.+30.*h11(kol*1.7); float f = fract(y/L); a = pow(1.-f,3.5)*1.5*step(.28,h11(kol*7.3+s))*(.4+.6*step(.4,h21(q+floor(uTime*3.)))); c = mix(b,vec3(.8,1.,1.),pow(1.-f,14.)*.8); }
  return c*a; }
void main(void){ vec3 n = normalize(vN), v = normalize(view_position-vP); float ds = length(view_position-vP), k = floor(vC.a*2.+.5); vec3 am = swiat(n), c;
  if (k<.5) { if (vLm.x>6.) { float li = vn(vP.xz*2.3+vP.y*1.7)*.6+vn(vP.zy*5.1+vP.x*3.)*.4; c = vC.rgb*vec3(1.,.95,.8)*mix(.35,1.35,li)*(am+vec3(1.,.66,.34)*.35*exp(-abs(vP.y-9.)*.22)*NOCY); }
    else { float r_ = n.y>.6?.25:.5; vec3 al = pow(vC.rgb,vec3(1.25))*(.75+.4*vn(vP.xz*.7+vP.y*.8)); c = al*am*1.25; float F = pow(1.-max(dot(n,v),0.),4.); c += odb(vP,reflect(-v,n),3.5)*(.05+.30*F)*r_; if (n.y>.6) c += al*vec3(1.,.4,.5)*.25*NOCY; } }
  else if (k<1.5) c = vC.rgb*vC.rgb*mix(.9,6.5,NOCY)+vC.rgb*mix(.35,.5,NOCY);
  else if (k>2.5) c = vec3(1.,.05,.03)*(.25+mix(1.5,6.,NOCY)*smoothstep(.55,.95,sin(uTime*2.4+vC.r*6.28)));
  else { float kod = floor(vC.a*127.5+.5)-96., ak = floor(kod/8.), led = floor(mod(kod,8.)*.5), kr = mod(kod,2.), st = floor(vC.g*5.), id = floor(vC.r*127.5+.5)*3.7+floor(n.x*3.+.5)*17.+floor(n.z*3.+.5)*5.; vec3 bn = bar(ak); float los = h11(id*.37+ak);
    vec3 T = normalize(vec3(n.z,0.,-n.x)); T *= sign(dot(dFdx(vP),T)*dFdx(vUv.x)+dot(dFdy(vP),T)*dFdy(vUv.x)+1e-9); float mie = st<.5||st>2.5&&st<4.5?1.:0., kam = step(4.5,st), szk = step(1.5,st)*step(st,2.5);
    vec2 cs = kam>.5?vec2(2.6,4.6):mie>.5?vec2(3.2,3.1):szk>.5?vec2(1.55,3.7):vec2(2.7,3.7); vec2 N = max(floor(vLm/cs+.5),1.), ce = vLm/N, g = vUv/ce, i = floor(g), f = fract(g), p = max(fwidth(g),1e-3), m = f*ce, pm = p*ce; float bli = 1.-smoothstep(.35,1.1,max(p.x,p.y));
    // szyba po szybie minimalnie inaczej ustawiona: odbicie pęka na taflach jak na prawdziwej elewacji
    vec3 np = n+(T*(h21(i+id)-.5)+vec3(0.,1.,0.)*(h21(i+id+31.)-.5))*mix(.004,.020,bli)+T*(vn(vec2(vUv.x*.16,vUv.y*.10)+id)-.5)*.012; np = normalize(np); vec3 r = reflect(-v,np); float nv = clamp(dot(np,v),0.,1.), F5 = pow(1.-nv,5.);
    if (kam>.5) { // Pałac: piaskowiec, pilastry i światło reflektorów od każdego uskoku
      vec2 lo = vec2(.34,.10), hi = vec2(.68,.84); float w = bx(f.x,lo.x,hi.x,p.x)*bx(f.y,lo.y,hi.y,p.y), rel = bx(f.x,.30,.36,p.x)-bx(f.x,.68,.74,p.x); vec3 nk = normalize(n+T*rel*.7*bli), al = vec3(.56,.47,.36)*(.78+.3*vn(vUv*vec2(.9,.12))+.12*vn(vP.xy*3.+vP.z*3.)*bli); al *= 1.-.35*bx(f.y,.86,.97,p.y);
      float od = fract(vUv.y/40.); c = al*swiat(nk)*1.15; vec3 re = mix(vec3(1.,.70,.42),mix(vec3(1.,.18,.55),vec3(.30,.30,1.),smoothstep(30.,130.,vP.y)),smoothstep(10.,95.,vP.y)*.75); c += al*re*NOCY*(.30+2.1*exp(-od*3.4))*(1.+rel*.5*bli)*(.6+.4*bx(f.x,.72,1.3,p.x));
      float on = step(.55,h21(i+id+3.)); vec3 wn = mix(vec3(.012,.014,.020)+am*.03,vec3(1.,.62,.30)*(.35+.8*h21(i+id+8.)),on*NOCY); wn += odb(vP,r,1.5)*(.05+.8*F5); c = mix(c,wn,w*(1.-.75*bx(fract(f.x*6.),.0,.12,p.x*6.)*bli)); }
    else {
      float par = step(vP.y,9.)*(1.-mie); // parter: wysokie witryny
      float sp = mie>.5?.16:szk>.5?.55:1.05, hs = max(m.y-sp,0.), okn = bx(m.y,sp,ce.y+1.,pm.y); float dl = mie>.5?1.:szk>.5?4.:3.; vec2 ro = vec2(ce.x*dl,ce.y-sp); float ix = floor(i.x/dl); vec2 qr = vec2((g.x-ix*dl)*ce.x,hs); float rid = h21(vec2(ix,i.y)+id)*97.+id*.1;
      // które piętra pracują po zmroku: całe strefy, nie pojedyncze szyby
      float str = h21(vec2(floor(ix/3.),i.y)+id+57.), den = clamp(vC.b*1.05,.12,.75), on = mie>.5?step(1.-den*.9,h21(vec2(ix,i.y)*1.3+id)):step(1.-den,str*.72+h21(vec2(ix,i.y)+id+3.)*.28+.06); on = max(on,par)*mix(0.,1.,NOCY); float lt = h21(vec2(ix,floor(i.y/2.))+id+71.);
      vec3 lc = mie>.5?mix(vec3(1.,.55,.22),vec3(1.,.76,.48),lt):lt<.45?vec3(1.,.80,.54):vec3(.74,.90,1.); lc = mix(lc,bn*1.5,step(.955,h21(vec2(ix,i.y)+id+11.))); lc *= .55+.75*h21(vec2(ix,i.y)+id+19.);
      #ifdef DZIENNA
      vec3 dz = vec3(.62,.78,1.02)*.40*uNieb+SLK*.16*max(dot(n,SLO),0.);
      #else
      vec3 dz = vec3(.012,.016,.030);
      #endif
      vec3 tin = szk>.5?mix(vec3(.70,.90,.96),vec3(.62,.80,.74),step(.5,los)):mix(vec3(.80,.86,.90),vec3(.92,.80,.64),step(.7,los)); vec3 wn, sr = lc*on*.42+dz*.10; // z daleka średnia jasność pokoju
      if (bli>.01) { vec3 d = -v; vec3 dl_ = vec3(dot(d,T),d.y,max(dot(d,-n),.02)); wn = mix(sr,pokoj(qr,ro,dl_,rid,lc,on,dz),bli); float zal = h21(i+id+23.), zs = step(.80,zal)*step(1.-fract(zal*7.)*.7,hs/ro.y); wn = mix(wn,sr*1.1+dz*.25,zs*.85*bli*(1.-par)); } else wn = sr;
      wn *= tin; vec3 sza = mix(vec3(.050,.060,.072),vec3(.11,.09,.075),step(.7,los))*am*.9; vec3 pod = mix(sza,wn,okn);
      float R0 = szk>.5?.20:.13; R0 = mix(R0,R0*.75,NOCY); vec3 rc = odb(vP,r,mix(1.2,.0,bli)); vec3 rt = mix(vec3(1.),szk>.5?mix(vec3(.78,.95,1.08),vec3(.86,1.02,.94),step(.5,los)):mix(vec3(.95,.98,1.),vec3(1.12,.92,.72),step(.7,los)),1.-F5); float F = R0+(1.-R0)*F5; c = pod*(1.-F)+rc*rt*F*mix(1.55,1.25,NOCY);
      #ifdef DZIENNA
      c += SLK*cienC(vP)*(26.*smoothstep(.9988,.9998,dot(r,SLO))+.9*pow(max(dot(r,SLO),0.),70.))*F;
      #endif
      // aluminium: słupki, pasy międzykondygnacyjne, żyletki przeciwsłoneczne
      float sl = mie>.5?0.:1.-bx(m.x,.035,ce.x-.035,max(pm.x,.01)), ry = 1.-bx(m.y,.05,ce.y-.03,max(pm.y,.01)), zy = szk<.5&&mie<.5&&los>.35?1.-bx(m.x,.13,ce.x-.13,max(pm.x,.02)):0.; float me = max(max(sl,ry*.85),zy)*min(1.,.16/max(pm.x,.04)+.25); vec3 al = mix(vec3(.30,.32,.35),vec3(.36,.29,.22),step(.7,los)); vec3 cm = al*am*1.1+rc*.07; cm += al*NOCY*lc*on*.05; c = mix(c,cm,me);
      if (mie>.5) { // apartamenty: płyty balkonów i szklane balustrady
        float pl = bx(m.y,-.1,.24,pm.y), ba = bx(m.y,.24,1.22,pm.y)*step(.30,h21(vec2(i.x,id))), po = bx(m.x,ce.x-.12,ce.x+.1,pm.x)+bx(m.x,-.1,.12,pm.x); vec3 be = vec3(.58,.57,.55); c = mix(c,be*am*.62,clamp(po,0.,1.)*step(.5,h21(vec2(floor(i.x*.5),id)))); c = mix(c,c*.60+rc*(.10+.7*F5)+vec3(.01,.02,.02)*am,ba); c = mix(c,be*am*1.05+lc*on*.10,pl); c = mix(c,al*am*1.6,bx(m.y,1.19,1.26,pm.y)*step(.30,h21(vec2(i.x,id)))); }
      if (par>.5) { float na = bx(vP.y,6.6,7.9,fwidth(vP.y)), od = step(.42,h11(floor(vUv.x/7.)+id)); vec3 bs = bar(floor(h11(floor(vUv.x/7.)*1.7+id)*5.99)); float zn = step(.38,h21(floor(vec2(vUv.x/.42,vP.y/.43))+id))*bx(fract(vUv.x/7.),.12,.88,.02); c = mix(c,vec3(.02)*am,na*.8); c += bs*na*od*mix(.25,3.2*mix(.5,zn,bli),NOCY); }
    }
    // ekrany na ścianach i neonowe krawędzie
    vec2 w = vLm; if (led>.5&&kam<.5) { vec2 e0 = vec2(w.x*.12,14.), e1 = vec2(w.x*.88,w.y*.93); vec2 q = vUv; float mk = bx(q.x,e0.x,e1.x,.1)*bx(q.y,e0.y,e1.y,.1); if (mk>0.) { float px = max(fwidth(vUv.x),fwidth(vUv.y))/.8; vec2 d2 = fract(vUv/.8)-.5; float kp = mix(smoothstep(.40,.22,length(d2)),.38,smoothstep(.25,.9,px)); c += ekran(q-e0,e1-e0,led,bn,id)*mk*kp*mix(.22,2.6,NOCY); } }
    if (kr>.5&&kam<.5) { float wl = max(.13,fwidth(vUv.x)*.75), e = min(vUv.x,w.x-vUv.x), sil = min(1.,.13/wl*2.); float on = step(.30,h11(ak*3.3+floor(vC.r*127.5)*.11)); float im = .55+.45*smoothstep(.0,.25,fract(vUv.y*.012-uTime*.11+los))*smoothstep(1.,.3,fract(vUv.y*.012-uTime*.11+los)); c += bn*on*(1.-smoothstep(wl*.6,wl*1.4,e))*sil*mix(.7,7.,NOCY)*im; c += bn*on*exp(-e*.85)*.12*NOCY; }
    if (kam<.5&&mie<.5) { float co = 6.+floor(los*5.), pi = step(.5,1.-abs(mod(i.y,co)-1.)), wl = max(.09,pm.y*.7); c += bn*pi*step(.45,h11(los*9.+ak))*(1.-smoothstep(wl*.5,wl*1.3,abs(m.y-.12)))*min(1.,.18/wl)*mix(.3,3.6,NOCY); float gora = w.y-vUv.y; if (kr>.5) c += bn*exp(-max(gora,0.)*.16)*.30*NOCY; }
  }
  if (k>.5) c *= 1.+1.1*smoothstep(60.,260.,ds)*NOCY; c = luna(c,vP,k<1.5&&k>.5||k>2.5?.45:.85); outC(fog(c,vP)); }`;
export const DZIEN_SZKLO = [['//WARIANT', '#define DZIENNA']];
/** dwa sześciany odbić: przed miastem od strony rzeki i pośrodku alei; ściany odświeżają się po kolei, więc widać w nich ruch i porę dnia */
export function odbiciaMiasta({ app, dev, set, touch, warstwy }) {
  const N = touch ? 128 : 384, KATY = [[0, 90, 0], [0, -90, 0], [-90, 0, 180], [90, 0, 180], [0, 180, 0], [0, 0, 0]], P = [[650, 40, -230], [783, 45, -230]], K = [], T = [], CE = new Set();
  const pusty = new pc.Texture(dev, { name: 'pusteMiasto', width: 1, height: 1, cubemap: true, format: pc.PIXELFORMAT_RGBA8, mipmaps: false }); set('uMiaA', pusty); set('uMiaB', pusty); set('uMia', [0, 0, 0, 0]);
  P.forEach((p, j) => { const t = new pc.Texture(dev, { name: 'miasto' + j, width: N, height: N, cubemap: true, format: dev.textureHalfFloatRenderable ? pc.PIXELFORMAT_RGBA16F : pc.PIXELFORMAT_RGBA8, mipmaps: true, minFilter: pc.FILTER_LINEAR_MIPMAP_LINEAR, magFilter: pc.FILTER_LINEAR, addressU: pc.ADDRESS_CLAMP_TO_EDGE, addressV: pc.ADDRESS_CLAMP_TO_EDGE }); T.push(t);
    KATY.forEach((q, i) => { const e = new pc.Entity('mia' + j + i); e.addComponent('camera', { layers: warstwy, clearColor: new pc.Color(.02, .02, .05), fov: 90, aspectRatioMode: pc.ASPECT_MANUAL, aspectRatio: 1, nearClip: 1.5, farClip: 1400, priority: -4, toneMapping: pc.TONEMAP_NONE, gammaCorrection: pc.GAMMA_NONE }); e.camera.renderTarget = new pc.RenderTarget({ name: 'mia' + j + i, colorBuffer: t, face: i, depth: true, flipY: true }); e.setPosition(...p); e.setEulerAngles(...q); e.camera.enabled = false; app.root.addChild(e); K.push(e); CE.add(e.camera); }); });
  let nr = 0, kl = 0, got = false; const daj = on => { set('uMiaA', on ? T[0] : pusty); set('uMiaB', on ? T[1] : pusty); set('uMia', [on ? 1 : 0, 0, 0, 0]); };
  app.scene.on('prerender', c => { if (CE.has(c)) daj(false); }); app.scene.on('postrender', c => { if (CE.has(c)) daj(got); });
  return { T, K, krok(on) { for (const e of K) e.camera.enabled = false; if (!on) return; if (nr >= 12 && !got) { got = true; daj(true); } if (nr < 24 || ++kl % (touch ? 45 : 9) === 0) { K[nr % 12].camera.enabled = true; nr++; } }, odNowa() { nr = 0; } }; }
