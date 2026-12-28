// Wujek Artur na skuterze wodnym. Szkielet, sprężyny i pozę prowadzi foil.js (ta sama postać do skórowania), tutaj są malowanie skutera, kanapa, maty, zegary i bryzgi.
// Model: tools/artur.py. Układ przedmiotu: x w prawo, y w górę, przód -z; uv: normalna w górę i odległość od osi w połowach szerokości.
const zam = (s, ...p) => { for (const [a, b] of p) { const n = s.replace(a, b); if (n === s) console.error('artur.js: brak w shaderze: ' + a); s = n; } return s; };
const SKUTER = /* glsl */`
  else if (k==10){ float f = -o.z, hh = o.y, ax = abs(o.x), nz = vU.x, u = vU.y, w = ax/max(u,.02), bu = .215+.0605*pow(max(f+.4,0.),2.), e = .0012+px*.7; vec3 zo = vec3(.74,.47,.004), cz = vec3(.012,.013,.015), sz = vec3(.045,.048,.054); float cr = 0.;
    float tk = (step(.5,fract((o.x+f)*105.))+step(.5,fract((hh*1.3-f)*105.)))*.5; vec3 wegl = mix(vec3(.020),mix(vec3(.010),vec3(.038),tk),smoothstep(.006,.002,px)); // tkanina węglowa pod lakierem
    if (alb.r>.2) {
      if (f<-.3) w = .588-.0228*min(-.3-f,1.2)-pow(max(-1.42-f,0.),2.);
      bool wn = hh>.05&&f<.80&&ax<w-.076; // wnętrze rynny, a nie burta
      if (hh<bu-.004&&!wn) { float s = f-(hh-bu)*.85; float cd = smoothstep(-e,e,s-.36); for (int i=0;i<3;i++) cd = max(cd,smoothstep(-e,e,.030-float(i)*.007-abs(s-(.27-float(i)*.085)))); alb = mix(zo,cz,cd); float li = smoothstep(e,-e,abs(s-.36+.016)-.0045); alb = mix(alb,vec3(.62),li); alb = mix(alb,vec3(.62),smoothstep(e,-e,abs(hh-bu+.052)-.0035)*step(.36,s)); }
      else if (nz>.72&&hh<bu+.030&&(f<-1.12||ax<w-.085)&&ax<w-.030&&f<.80&&(ax>.232||f<-1.12)&&hh<.34) { // maty z pianki: jodełka i brzeg
        cr = 1.; float d = min(w-.045-ax,f<-1.12?min(-1.135-f,f+1.625):min(ax-.262,.70-f)); if (f<-1.12) d = min(d,length(vec2(ax-.30,f+1.36))-.045); float ma = smoothstep(-e,e,d); vec2 q = vec2(o.x,f)*34.; float j = abs(fract(q.y+abs(fract(q.x*.5)-.5)*1.6)-.5)*2., g = smoothstep(.18,.42,j); alb = mix(cz,mix(vec3(.030),sz*1.35,g),ma); alb = mix(alb,zo*.8,smoothstep(e,-e,abs(d-.012)-.0022)); h += (.0016*g*zn+.0022)*ma; }
      else if (ax<.30&&nz<.6&&f<.36&&hh>.09) { float b = .455-.27*smoothstep(-1.12,.36,f); alb = mix(zo,wegl,smoothstep(e,-e,hh-b)); alb = mix(alb,vec3(.62),smoothstep(e,-e,abs(hh-b-.010)-.0028)); } // boki pod kanapą
      else if (f>.30) { float sr = .36-.10*smoothstep(.75,1.6,f); float a = (u-sr)*w; if (f>.56) { alb = mix(zo,wegl,smoothstep(e,-e,a)); alb = mix(alb,vec3(.62),smoothstep(e,-e,abs(a-.011)-.0034)); } float b = (u-.86)*w; if (f>.80) alb = mix(alb,cz,smoothstep(-e,e,b)); }
      // szczeliny klap: schowek w dziobie, podział maski i pokładu
      float s1 = max(max((u-.60)*w,.865-f),f-1.44), sc = smoothstep(.0030+px,.0012,abs(s1))*step(bu,hh)*step(.6,f); float s2 = abs(f-.50-.25*ax), s3 = smoothstep(.0030+px,.0012,s2)*step(bu+.05,hh)*step(.09,ax); sc = max(sc,s3); alb *= 1.-.88*sc; h -= .0022*sc; ao *= 1.-.5*sc;
    } else { alb = mix(alb,vec3(.02),smoothstep(.02,-.02,hh+.13)*.5); }
    float pl = vn(o.xy*900.+o.z*700.); alb *= .97+.06*pl; r = mix(mix(.20,.30,tk*step(alb.r,.06)),.78,cr); r += .10*uCia.x*(vn(o.xz*22.+o.y*17.)-.5); }
  else if (k==11){ float f = -o.z, u = vU.y, ax = abs(o.x), sw = abs(u-.62)*.19; float g = vn(o.xz*950.+o.y*700.), g2 = vn(o.xz*330.+o.y*210.); h += (.00016*g+.00010*g2)*zn; alb *= .86+.28*g;
    bool sr = u<.62&&vU.x>.5; if (sr){ vec2 q = vec2(o.x*1.2,f)*30.; float x = abs(sin((q.x+q.y)*3.14159)*sin((q.x-q.y)*3.14159)); h += .0012*smoothstep(0.,.35,x)*zn; alb *= .78+.4*smoothstep(0.,.3,x); r = .62; } else { alb = mix(alb,vec3(.50,.32,.004),smoothstep(.0012+px,-px,abs(o.y-.525+.03*f)-.012)); r = .48; }
    float d = min(sw,abs(f+.575)); h -= .0016*gau(d,.0028); float st_ = step(.35,fract((sw<abs(f+.575)?f:o.x)/.0085)); float ni = smoothstep(.0011,.0004,abs(d-.0065))*st_*zn; alb = mix(alb,vec3(.66,.44,.02),ni); h += .0005*ni; }
  else if (k==12){ vec2 q = vU; alb = vec3(.006,.008,.010); if (vU.x!=0.||vU.y!=0.){ float wy = 0.; vec2 c = q-vec2(-.18,-.06); float R = length(c*vec2(1.53,1.)), an = atan(c.x*1.53,c.y); wy += smoothstep(.030,.018,abs(R-.36))*step(abs(an),2.2)*mix(.25,1.,step(an,.75)); wy += smoothstep(.012,.006,abs(R-.30))*step(abs(an),2.2)*step(.6,fract(an*2.6));
      for (int i=0;i<2;i++){ vec2 z = (c-vec2(-.055+float(i)*.115,-.01))/vec2(.040,.085); vec2 b = abs(z); float seg = step(max(b.x,b.y),1.)*step(.62,max(b.x*1.0,b.y)); seg = max(seg,step(b.x,1.)*step(b.y,.16)); if (i==0) seg *= 1.-step(z.y,-.1)*step(z.x,-.6); wy += seg; } // „98”: dziewiątka i ósemka
      for (int i=0;i<4;i++){ vec2 z = q-vec2(.33,.27-float(i)*.17); wy += step(abs(z.x+.07-.02*float(i)),.09-.02*float(i))*step(abs(z.y),.030)*.8; } emi = 0.; alb = vec3(.006,.008,.010)+wy*vec3(.10,.55,.75); emi = 2.2*min(wy,1.); } r = .08; }`;
/** dopisuje rodzaje 10–12 i siwiejący zarost do szczegółów z foil.js */
const detal = D => zam(D, ['\n  else { alb *= .94+.12*vn(o.xz*38.+o.y*31.); }', SKUTER + '\n  else { alb *= .94+.12*vn(o.xz*38.+o.y*31.); }'], ['vec3(.125,.075,.046),br', 'vec3(.120,.110,.104),br'], ['vec3(.135,.083,.048)', 'vec3(.062,.054,.048)']);
const los = Math.random; let ile = 0;
/** woda spod kadłuba: strumień z dyszy bije w górę za rufą, spod burt idą na boki dwa wachlarze */
detal.bryzgi = (dt, X, nd, f, krop, chlap, skret) => { ile += dt * Math.min(X.v, 20) * 4.2; if (ile > 9) ile = 9; const b = [-f[1], f[0]], m = Math.min(1, X.v / 14); while (ile > 1) { ile--; const r = los();
  if (r < .42) { const p = nd([(los() - .5) * .12, .02, 1.85]); chlap([p[0], .06, p[2]], [-f[0] * (.5 + los() * 1.5) + f[0] * X.v * .30 + (los() - .5) * .9, (2.0 + los() * 2.6) * m, -f[1] * (.5 + los() * 1.5) + f[1] * X.v * .30 + (los() - .5) * .9], .55 + los() * .45, los() < .55 ? .16 + los() * .16 : .03 + los() * .04, los() < .55 ? 0 : 1); }
  else { const s = los() < .5 + .3 * skret ? 1 : -1, p = nd([s * .52, 0, -.35 + los() * .8]), k = 1.6 + los() * 2.2; chlap([p[0], .05, p[2]], [b[0] * s * k * m + f[0] * X.v * .45, (.7 + los() * 1.3) * m, b[1] * s * k * m + f[1] * X.v * .45], .40 + los() * .3, los() < .4 ? .10 + los() * .10 : .022 + los() * .035, los() < .4 ? 0 : 1); } } };
export default detal;
