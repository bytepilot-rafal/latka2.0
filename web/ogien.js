// Pożar jednej rzeczy (choinka u szwagra): zwęglanie i znikanie materiału, języki ognia, iskry, dym pod sufitem i światło na ścianach.
import * as pc from 'playcanvas';
/** materiał, który czernieje, żarzy się na brzegach i znika; uSpal: ile ubyło 0..1, ile sczerniało 0..1; uSpS: środek rzeczy i jej wysokość */
export const spalany = fs => fs.replace('void main(void)', () => `uniform vec4 uSpal; uniform vec4 uSpS;
void rysuj_(void);
void main(void){ vec3 q = vP-uSpS.xyz; float n = vn(q.xy*7.+q.z*5.)*.5+vn(q.zy*17.+q.x*9.)*.32+vn(q.xz*41.+q.y*23.)*.18; n = clamp((n-.22)*1.75,0.,1.); float s = uSpal.x*1.12-.06-n; if (uSpal.x>0. && s>0.) discard;
  rysuj_(); float zw = clamp((uSpal.y*1.5-n*.5)*1.4,0.,1.); vec3 c = gl_FragColor.rgb; c = mix(c,vec3(dot(c,vec3(.3,.5,.2)))*vec3(.20,.15,.12),zw); float zar = zw*smoothstep(.55,.95,vn(q.xy*19.+q.z*13.+vec2(0.,uTime*.9)))*(.4+.6*uSpal.z)+(uSpal.x>0.?smoothstep(-.16,-.01,s):0.); c += vec3(1.,.27,.03)*zar*(.55+.45*uSpal.z); gl_FragColor.rgb = c; }
void rysuj_(void)`);      // główna funkcja stoi przed starą: podmiana na dzień ucina koniec shadera liści
const VS = `attribute vec3 aPosition; attribute vec3 aNormal; attribute vec2 aUv0; uniform mat4 matrix_viewProjection; uniform vec3 view_position; uniform float uTime; uniform vec4 uPzS; uniform vec4 uPzO; uniform vec4 uPzD; varying vec2 vUv; varying vec4 vD;
void main(void){ vec3 r = aPosition; float typ = aNormal.x, k = aNormal.y, tr = typ<.5?.55+.35*r.y:typ<1.5?1.9+r.y:1.1+.8*r.y, f = fract(uTime/tr+k), m = typ<1.5&&typ>.5?uPzD.y:uPzD.x; float a = r.z*6.283+k*40.;
  float al = r.x*2.-1.; vec3 os = uPzO.xyz, bok = vec3(cos(a),0.,sin(a)); vec3 p = uPzS.xyz+os*al*.92; float sz = uPzO.w*(.62-.42*al)*(abs(normalize(os+1e-5).y)>.6?1.:.8); p += bok*sz*(.25+.75*r.y); p.y = max(p.y,uPzS.w+.03); float w, h;
  if (typ<.5) { p.y += f*(.30+.75*k)*(.5+.5*m); p += bok*-.10*f; w = (.15+.20*r.y)*(.55+.45*m)*smoothstep(0.,.12,f)*(1.-.35*f); h = w*(2.1+1.2*k); }
  else if (typ<1.5) { p.y += .5+f*2.6; p.x += sin(uTime*.7+k*30.)*.25*f; w = h = .22+.75*f; }
  else { p.y += f*2.1; p.x += sin(uTime*3.1+k*50.)*.22*f; p.z += cos(uTime*2.7+k*70.)*.22*f; w = h = .006+.008*r.y; }
  float nad = max(p.y+h*.4-uPzD.z,0.); p.y -= nad; p.xz += bok.xz*nad*1.5; w += nad*(typ<1.5?.35:0.);
  vec3 z = view_position-p; float dl = length(z); z /= dl; vec3 b = normalize(cross(vec3(0.,1.,0.),z)), u = typ<.5?vec3(0.,1.,0.):cross(z,b); vec2 q = aUv0*2.-1.; p += b*q.x*w+u*(q.y+(typ<.5?.55:0.))*h; if (typ<.5) p += z*.05; vUv = aUv0; vD = vec4(typ,f,k,m); gl_Position = matrix_viewProjection*vec4(p,1.); }`;
const FS = C => C + `varying vec2 vUv; varying vec4 vD; uniform vec4 uPzD; void main(void){ vec2 q = vUv*2.-1.; float f = vD.y, k = vD.z, m = vD.w; if (m<.01) discard;
  if (vD.x<.5) { float y = vUv.y, n = vn(vec2(vUv.x*3.2+k*19.,y*2.6-uTime*3.6+k*7.))*.62+vn(vec2(vUv.x*8.+k*5.,y*6.5-uTime*7.5))*.38; float x = abs(q.x+(vn(vec2(k*31.,y*2.-uTime*2.6))-.5)*.9*y)+(n-.5)*.75; float sz = .62*sqrt(max(1.-y,0.))*smoothstep(-.02,.22,y); float r = smoothstep(sz,sz*.25-.02,x)*smoothstep(1.,.62,y+(n-.5)*.7)*(1.-smoothstep(.55,1.,f))*smoothstep(0.,.10,f); if (r<.01) discard;
    float g = r*(1.15-.70*y)*(1.-.45*f); vec3 c = mix(vec3(.75,.05,.004),mix(vec3(1.7,.42,.035),vec3(2.4,1.45,.46),smoothstep(.55,1.05,g)),smoothstep(.08,.50,g))*r; gl_FragColor = vec4(gammaCorrectOutput(toneMap(c*2.3)),r*.34); return; }
  if (vD.x<1.5) { float n = vn(q*1.7+k*23.+uTime*vec2(.12,-.35))*.6+vn(q*4.1-k*11.+uTime*vec2(-.2,-.5))*.4, a = smoothstep(1.,.15,length(q)+(n-.5)*1.1)*(1.-smoothstep(.45,1.,f))*smoothstep(0.,.18,f)*.42*m; if (a<.005) discard; vec3 c = mix(vec3(.10,.045,.015)*uPzD.x,vec3(.030,.029,.030),smoothstep(0.,.35,f)); gl_FragColor = vec4(gammaCorrectOutput(toneMap(c*1.6))*a,a); return; }
  float r = smoothstep(1.,.2,length(q))*(1.-f)*step(.25,m); if (r<.02) discard; gl_FragColor = vec4(vec3(1.,.52,.14)*r*1.5,0.); }`;
/** T: ile sekund mija od zapłonu do zupełnego zniknięcia */
export function pozar({ dev, app, add, mat, S, warstwa, touch, mats, T = 10 }) {
  const N = touch ? [26, 10, 16] : [58, 20, 44], n = N[0] + N[1] + N[2], P = new Float32Array(n * 12), D = new Float32Array(n * 12), U = new Float32Array(n * 8), ix = new Uint16Array(n * 6); let z = 77; const los = () => (z = z * 16807 % 2147483647) / 2147483647;
  for (let i = 0; i < n; i++) { const j = i < N[1] ? 1 : i < N[1] + N[0] ? 0 : 2, s = [los(), los(), los()], k = los(); for (let v = 0; v < 4; v++) { P.set(s, (i * 4 + v) * 3); D.set([j, k, 0], (i * 4 + v) * 3); U.set([[0, 0], [1, 0], [1, 1], [0, 1]][v], (i * 4 + v) * 2); } ix.set([0, 1, 2, 0, 2, 3].map(q => q + i * 4), i * 6); }      // dym rysuje się pierwszy, za płomieniami
  const m = new pc.Mesh(dev); m.setPositions(P); m.setNormals(D); m.setUvs(0, U); m.setIndices(ix); m.update();
  const M = mat('pozar', VS, FS(S.COMMON), { aPosition: pc.SEMANTIC_POSITION, aNormal: pc.SEMANTIC_NORMAL, aUv0: pc.SEMANTIC_TEXCOORD0 }, {}, { blendType: pc.BLEND_PREMULTIPLIED, depthWrite: false, cull: pc.CULLFACE_NONE }), e = add(app.root, m, M, [warstwa], false); e.render.meshInstances[0].cull = false; e.enabled = false;
  const O = { t: -1, swiatlo: null, glos: 0, pali: false }, gl = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); }, u = (a, b, c) => { for (const q of mats) q.setParameter('uSpal', [a, b, c, 0]); }, V = new pc.Vec3(); u(0, 0, 0); for (const q of mats) q.setParameter('uSpS', [0, 0, 0, 1]);
  O.zapal = () => { if (O.t >= 0) return false; O.t = 0; O.pali = true; return true; }; O.zgas = () => { O.t = -1; O.pali = false; O.swiatlo = null; O.glos = 0; e.enabled = false; u(0, 0, 0); };
  /** r: rzecz z fizyki, podl: podłoga, suf: sufit; zwraca prawdę w chwili, gdy nic już nie zostało */
  O.krok = (dt, t, r, podl, suf) => { if (O.t < 0) return false; const t0 = O.t, x = O.t += dt * 10 / T; if (x > 13) { O.t = 99; O.swiatlo = null; O.glos = 0; e.enabled = false; O.pali = false; return false; }
    const moc = gl(0, 1.7, x) * (1 - gl(7.4, 10, x)), dym = gl(.7, 3, x) * (1 - gl(9.6, 13, x)); if (x < 10) { r.q.transformVector(pc.Vec3.UP, V); O.c = [r.p.x, r.p.y, r.p.z]; O.o = [V.x * r.pol[1], V.y * r.pol[1], V.z * r.pol[1]]; u(gl(3.6, 9.9, x), gl(.3, 4.2, x), .55 + .45 * Math.sin(t * 17) * Math.sin(t * 11.3)); for (const q of mats) q.setParameter('uSpS', [...O.c, r.pol[1]]); }
    e.enabled = true; M.setParameter('uPzS', [...O.c, podl]); M.setParameter('uPzO', [...O.o, .62 * (1 - .5 * gl(6, 10, x))]); M.setParameter('uPzD', [moc, dym, suf, 0]);
    const mg = .80 + .11 * Math.sin(t * 11.1) + .08 * Math.sin(t * 17.7 + 1.3) + .06 * Math.sin(t * 29.3 + 2); O.swiatlo = moc > .02 ? [O.c[0] + .06 * Math.sin(t * 9), Math.max(O.c[1], podl + .55) + .25, O.c[2] + .06 * Math.cos(t * 7.3), moc * mg] : null; O.glos = moc; return t0 < 10 && x >= 10; };
  return O; }
