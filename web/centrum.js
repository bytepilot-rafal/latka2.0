// Centrum Warszawy za Narwią w wersji do latania (tools/centrum.py): wieżowce ze wszystkich stron, dachy, aleje z autami i światłami.
// Wczytuje się dopiero dla trybów z lotem; wtedy znika płaski drugi plan, który stoi w tym samym miejscu.
import * as pc from 'playcanvas';
import { COMMON, VARY } from './shaders.js'; import { MIA, DZIEN_SZKLO } from './szklo.js'; import { miastoFx } from './miasto_fx.js';
/** ulice, chodniki, trawniki i auta liczone z położenia: jezdnie w obu kierunkach, przecznice między wieżowcami */
export const FS = COMMON + VARY + MIA + /* glsl */`
const float PRZ[8] = float[8](506.,437.,360.,265.,133.,30.,-84.,-192.);
float pasC(float x, float a, float p){ return clamp((a-abs(x))/p+.5,0.,1.); }
/** auta na pasie: x w poprzek pasa, s wzdłuż, kier: w którą stronę jadą; zwraca barwę dachu i świateł */
void auta(float x, float s, float kier, float nr, float px, inout vec3 alb, inout vec3 sw){ float v = 9.+4.*h11(nr*7.1), u = (s*kier-uTime*v)/19., i = floor(u), f = (u-i)*19.; float r = h21(vec2(i,nr)); if (r<.42) return; f -= 4.+r*7.; vec2 e = vec2(abs(x)-.92,abs(f)-2.2);
  float ca = clamp(.5-max(e.x,e.y)/px,0.,1.); float r2 = h21(vec2(i,nr+31.)); vec3 k = r2<.3?vec3(.55):r2<.5?vec3(.04):r2<.65?vec3(.20):r2<.78?vec3(.35,.03,.03):r2<.9?vec3(.05,.10,.28):vec3(.55,.40,.05); float szy = clamp(.5-(max(abs(x)-.70,abs(abs(f)-.95)-.32))/px,0.,1.); alb = mix(alb,mix(k,vec3(.015),szy*.8),ca);
  float b = max(.18,px*.55); vec2 g = vec2(abs(abs(x)-.62),f); float prz = exp(-pow(length(vec2(g.x,g.y-2.25))/b,2.)), tyl = exp(-pow(length(vec2(g.x,g.y+2.25))/b,2.)); sw += vec3(1.,.93,.78)*prz*5.+vec3(1.,.03,.015)*tyl*2.2; if (f>2.) sw += vec3(1.,.90,.72)*.32*exp(-(f-2.)*.22)*exp(-x*x*.55); }
void main(void){ vec2 w = vP.xz*vec2(1.,-1.); float d = length(vP-view_position), px = max(max(length(dFdx(w)),length(dFdy(w))),.03);
  float br = max(max(596.-w.x,w.x-972.)*.06,max(-300.-w.y,w.y-752.)*.05); if (br+vn(w*.05)*.8>.55) discard; vec3 v = normalize(view_position-vP), n = vec3(0.,1.,0.);
  // trawniki i place
  vec3 alb = mix(vec3(.050,.075,.026),vec3(.078,.092,.036),vn(w*.05))*(.7+.6*vn(w*.9)*step(px,1.5)+.3*step(1.5,px)), sw = vec3(0.); float bet = max(pasC(w.x-725.,34.,px),pasC(w.x-822.,20.,px)); bet = max(bet,pasC(w.x-654.,9.,px)); float plac = pasC(w.x-692.,16.,px)*pasC(w.y-200.,62.,px); bet = max(bet,plac);
  vec2 pl = abs(fract(w/2.)-.5); vec3 plyta = mix(vec3(.165,.16,.155),vec3(.125,.12,.12),step(.5,h21(floor(w/2.))))*(1.-.35*step(.47,max(pl.x,pl.y))*step(px,.25)); alb = mix(alb,plyta,bet);
  // osie jezdni: aleje z południa na północ i przecznice
  float A[3]; A[0] = w.x-682.; A[1] = w.x-783.; A[2] = w.x-606.; float hw[3]; hw[0] = 9.; hw[1] = 11.; hw[2] = 5.; float q = 1e3, qs = w.y, qh = 7., nr = 0.; for (int i=0;i<3;i++) if (abs(A[i])-hw[i]<abs(q)-qh) { q = A[i]; qh = hw[i]; nr = float(i); }
  float p = 1e3; for (int i=0;i<8;i++) if (abs(w.y-PRZ[i])<abs(p)) { p = w.y-PRZ[i]; if (abs(p)<8.) nr += 0.; } bool skrz = abs(q)<qh+1.&&abs(p)<7.; if (abs(p)-6.<abs(q)-qh) { q = p; qs = w.x; qh = 6.; nr = 5.+floor((w.y+300.)/50.); }
  float ch = pasC(q,qh+3.2,px), as_ = pasC(q,qh,px); alb = mix(alb,plyta*.95,ch); alb = mix(alb,vec3(.040,.041,.045)*(.85+.3*vn(w*.6)),as_);
  if (as_>.5) { float pas = 3.1, l = abs(q); float lin = (1.-smoothstep(.09,.09+px,abs(mod(l+pas*.5,pas)-pas*.5)))*step(pas*.5,l)*step(l,qh-1.)*step(.45,fract(qs/8.)); lin = max(lin,1.-smoothstep(.12,.12+px,abs(l-.18))); if (skrz) lin = 0.; else { float pp = nr<4.5?abs(p)-6.:abs(min(min(abs(w.x-682.)-9.,abs(w.x-783.)-11.),1e3)); if (pp>1.2&&pp<4.6) lin = max(lin,step(.5,fract(q/1.0))*clamp(1.4-px,0.,1.)); } alb = mix(alb,vec3(.42),lin*min(1.,.35/px)*.85);
    float kier = q>0.?1.:-1., pas_ = floor(l/pas); if (pas_<floor(qh/pas)) auta(l-(pas_+.5)*pas,qs,nr<4.5?kier:-kier,nr*13.+pas_*3.+kier,px,alb,sw); }
  // plamy światła latarni co 17 m po obu stronach alei
  float la = 0.; for (int i=0;i<2;i++) for (int j=0;j<2;j++) { float lx = i==0?(j==0?668.:696.):(j==0?768.:798.); vec2 e = vec2(w.x-lx,mod(w.y+260.-8.+8.5,17.)-8.5); la += exp(-dot(e,e)*.030); }
  vec3 L = vec3(.10,.085,.12)+vec3(1.,.66,.34)*la*1.15+vec3(.30,.16,.34)*.25; vec3 c = alb*L*1.6+sw; { float mo = as_*.8+.2; vec3 r = reflect(-v,n); float ka = smoothstep(.42,.60,vn(w*.10)*.7+vn(w*.41)*.3)*mo; vec3 nr_ = normalize(vec3((vn(w*2.3)-.5)*.05*(1.-ka),1.,(vn(w*2.3+9.)-.5)*.05*(1.-ka))); r = reflect(-v,nr_); float F = .03+.97*pow(1.-clamp(v.y,0.,1.),5.); c = mix(c,c*.55,ka); c += odb(vP,r,mix(3.6,.6,ka))*clamp(F*mix(.9,1.5,ka)+mix(.10,.22,ka)*mo,0.,1.); } //NOC
  { float kq = abs(abs(q)-qh-.35); vec3 bn = nr<.5?vec3(1.,.04,.38):nr<1.5?vec3(.03,.55,1.):vec3(.42,.08,1.); float wl = max(.10,px*.6); if (!skrz&&br<0.) c += bn*NOCY*((1.-smoothstep(wl*.6,wl*1.4,kq))*min(1.,.2/wl)*4.5+exp(-kq*1.1)*.10); } c = luna(c,vP,.8);
  outC(fog(c,vP)); }`;
/** odmiana dzienna: słońce, niebo i cienie chmur; światła aut tylko po zmroku */
export const DZIEN_CENTRUM = [[...DZIEN_SZKLO[0]], [/vec3 L = vec3\(\.10,\.085,\.12\)[^\n]*\/\/NOC/, 'float ch_ = cienC(vP), sz = uNoc.x; vec3 L = vec3(.62,.78,1.02)*.80*uNieb+SLK*ch_*SLO.y+vec3(1.,.66,.34)*la*1.1*sz; vec3 c = alb*1.35*L+sw*mix(.04,1.,sz); c += odb(vP,reflect(-v,n),3.)*(.02+.5*pow(1.-clamp(v.y,0.,1.),5.))*as_;']];
export async function centrum({ OM, dev, add, mat, app, S, kat = './assets/' }) {
  const r = await fetch(kat + 'centrum.json'); if (!r.ok) throw Error('centrum ' + r.status); const D = await r.json(), u = Uint8Array.from(atob(D.b), c => c.charCodeAt(0)), B = await new Response(new Blob([u]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer(); const n = D.n, v = n * 4; let o = 0;
  const pq = new Uint16Array(B.slice(o, o += v * 6)), nq = new Int8Array(B, o, v * 3); o += v * 3; const col = new Uint8Array(B, o, v * 4); o += v * 4; const uq = new Uint16Array(B.slice(o, o += v * 4)), sq = new Uint16Array(B.slice(o, o += n * 4)), [X0, Y0, W, H, K] = D.siatka, wys_ = new Uint8Array(B, o, W * H);
  // co kilkadziesiąt metrów osobna siatka: poza kadrem nic się nie rysuje
  const KAF = new Map(); for (let i = 0; i < n; i++) { let y = 0; for (let k = 0; k < 4; k++) y += pq[(i * 4 + k) * 3 + 1]; const k = Math.floor((y / 4 * D.sk) / 150); (KAF.get(k) || KAF.set(k, []).get(k)).push(i); }
  const root = new pc.Entity('centrum'); app.root.addChild(root); const M = S.tower;
  for (const L of KAF.values()) { const m = L.length, pos = new Float32Array(m * 12), nr = new Float32Array(m * 12), u0 = new Float32Array(m * 8), u1 = new Float32Array(m * 8), ar = new Float32Array(m * 12), cc = new Uint8Array(m * 16), idx = new Uint32Array(m * 6);
    L.forEach((i, j) => { for (let k = 0; k < 4; k++) { const a = i * 4 + k, b = j * 4 + k; pos[b * 3] = pq[a * 3] * D.sk + D.p0[0]; pos[b * 3 + 1] = pq[a * 3 + 2] * D.sk + D.p0[2]; pos[b * 3 + 2] = -(pq[a * 3 + 1] * D.sk + D.p0[1]); nr[b * 3] = nq[a * 3] / 127; nr[b * 3 + 1] = nq[a * 3 + 2] / 127; nr[b * 3 + 2] = -nq[a * 3 + 1] / 127; u0[b * 2] = uq[a * 2] * D.sk; u0[b * 2 + 1] = uq[a * 2 + 1] * D.sk; u1[b * 2] = sq[i * 2] * D.sk; u1[b * 2 + 1] = sq[i * 2 + 1] * D.sk; for (let q = 0; q < 4; q++) cc[b * 4 + q] = col[a * 4 + q]; } idx.set([j * 4, j * 4 + 1, j * 4 + 2, j * 4, j * 4 + 2, j * 4 + 3], j * 6); });
    const me = new pc.Mesh(dev); me.setPositions(pos); me.setNormals(nr); me.setUvs(0, u0); me.setUvs(1, u1); me.setVertexStream(pc.SEMANTIC_TEXCOORD2, ar, 3); me.setColors32(cc); me.setIndices(idx); me.update(); add(root, me, M, [S.warstwa]); }
  { const x0 = 560, x1 = 1000, z0 = -790, z1 = 330, y = 2.75, me = new pc.Mesh(dev); me.setPositions([x0, y, z1, x1, y, z1, x1, y, z0, x0, y, z0]); me.setNormals([0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0]); me.setUvs(0, [0, 0, 1, 0, 1, 1, 0, 1]); me.setUvs(1, [0, 0, 0, 0, 0, 0, 0, 0]); me.setVertexStream(pc.SEMANTIC_TEXCOORD2, new Float32Array(12), 3); me.setColors32(new Uint8Array(16)); me.setIndices([0, 1, 2, 0, 2, 3]); me.update(); add(root, me, mat, [S.warstwa]); }
  /** wysokość dachu w punkcie albo 0 */
  const wys = (x, z) => { const i = Math.floor((x - X0) / K), j = Math.floor((-z - Y0) / K); return i < 0 || j < 0 || i >= W || j >= H ? 0 : wys_[j * W + i] / .9; };
  app.on('update', () => OM.krok(root.enabled)); miastoFx({ dev, add, mat: S.nowy, root, world: S.warstwa, fx: S.fx, touch: S.touch, ekr: D.ekr || [] }); return { root, wys, pokaz: on => { root.enabled = on; } , ekr: D.ekr }; }
