// Pola za granicą mapy, widoczne z powietrza: długie zagony, miedze, zagajniki i pojedyncze światła domów. Wysokość łączy się z krawędzią terenu.
import * as pc from 'playcanvas';
const VS = `attribute vec3 aPosition; attribute vec3 aNormal; uniform mat4 matrix_viewProjection; varying vec3 vP; varying vec3 vN; void main(void){ vP = aPosition; vN = aNormal; gl_Position = matrix_viewProjection*vec4(aPosition,1.); }`;
const FS = `varying vec3 vP; varying vec3 vN;
float h1(vec2 p){ return fract(sin(dot(p,vec2(41.3,289.1)))*43758.5453); }
void main(void){ gS = 0.; vec3 v = normalize(view_position-vP), n = normalize(vN); float d = distance(view_position,vP), px = max(length(fwidth(vP.xz)),.02);
  vec2 p = vP.xz, q = vec2(p.x*.978+p.y*.208,-p.x*.208+p.y*.978); q.y += 9.*vn(q*.006); float rz = floor(q.x/210.), wx = 34.+26.*h1(vec2(rz,3.)); vec2 id = vec2(rz,floor(q.y/wx)); float a = h1(id), b = h1(id+7.7);
  vec3 alb = a<.34?vec3(.030,.044,.014):a<.58?vec3(.060,.046,.028):a<.8?vec3(.085,.070,.034):vec3(.020,.032,.012); alb *= .75+.5*b;
  float br = .5+.5*sin((b>.5?q.y:q.x)*7.); alb *= mix(1.,.72+.56*br,(1.-smoothstep(.12,.45,px))*step(a,.8)); alb *= .70+.6*vn(p*.05)*vn(p*.31)*1.6;
  vec2 e = min(vec2(fract(q.x/210.),fract(q.y/wx)),1.-vec2(fract(q.x/210.),fract(q.y/wx)))*vec2(210.,wx); float mi = 1.-smoothstep(.5,1.6+px,e.y); alb = mix(alb,vec3(.022,.034,.012),mi*.8); float dr = 1.-smoothstep(1.6,2.2+px,e.x); alb = mix(alb,vec3(.10,.085,.062),dr*.8);
  float ga = smoothstep(.60,.66,vn(p*.011+3.7)+.16*vn(p*.09)-.08); vec2 dk = floor(p/6.5); vec2 dd = fract(p/6.5)-.5-(vec2(h1(dk),h1(dk+3.1))-.5)*.5; float ko = 1.-smoothstep(.12,.55,length(dd)); float zyw = (1.-smoothstep(1.5,5.5,e.y))*step(.62,h1(id+2.2)); float las = max(ga,zyw*.9); alb = mix(alb,vec3(.010,.019,.008)*(.35+1.5*ko),las);
  vec3 c = alb*(vec3(.075,.080,.105)*4.6+envDiff(vP,n)*1.1); c += head(vP,n,v,22.,alb,.04); c += env(vP,reflect(-v,n),.7)*.02*(1.-las);
  // światła: okna i lampy przy zagrodach
  vec2 lk = floor(p/88.); if (h1(lk+.5)>.60) { vec2 lc = (lk+.25+.5*vec2(h1(lk+1.),h1(lk+2.)))*88.; float r = length(p-lc), t = h1(lk+5.); vec3 k = t<.7?vec3(1.,.62,.28):vec3(.75,.88,1.); c += k*(alb*26./(1.+r*r*.055)+1.5*exp(-r*r/max(.45,px*px*.9))*min(1.,.8/px)); }
  outC(fog(c,vP)); }`;
/** pr: prostokąty prawdziwego terenu [x0, y0, x1, y1, wysokość(x, y)]; tam pól nie ma */
export function okolica({ app, dev, mat, add, S, AR, warstwa, pr }) {
  const lin = (a, b, k, ex) => { const s = new Set(ex); for (let v = a; v <= b; v += k) if (!ex.some(e => Math.abs(e - v) < k * .3)) s.add(v); return [...s].sort((p, q) => p - q); };
  const X = lin(-1500, 1000, 50, pr.flatMap(p => [p[0], p[2]])), Y = lin(-1000, 2500, 50, pr.flatMap(p => [p[1], p[3]])), H = (x, y) => { let b = 1e9, h = 0; for (const [x0, y0, x1, y1, f] of pr) { const a = Math.min(Math.max(x, x0 + 1), x1 - 1), c = Math.min(Math.max(y, y0 + 1), y1 - 1), d = Math.hypot(a - x, c - y); if (d < b) { b = d; h = f(a, c); } } const k = Math.min(1, b / 500); return [h < 6 ? h : h * (1 - k) + 22 * k - Math.min(.25, b), b]; };
  const pos = [], no = [], id = [], w = Y.map(y => X.map(x => H(x, y)[0])); Y.forEach((y, j) => X.forEach((x, i) => { pos.push(x, w[j][i], -y); const a = w[j][Math.max(0, i - 1)], b = w[j][Math.min(X.length - 1, i + 1)], c = w[Math.max(0, j - 1)][i], d = w[Math.min(Y.length - 1, j + 1)][i], l = Math.hypot((a - b) / 100, 1, (d - c) / 100); no.push((a - b) / 100 / l, 1 / l, (d - c) / 100 / l); }));
  for (let j = 0; j < Y.length - 1; j++) for (let i = 0; i < X.length - 1; i++) { const x = (X[i] + X[i + 1]) / 2, y = (Y[j] + Y[j + 1]) / 2; if (pr.some(p => x > p[0] && x < p[2] && y > p[1] && y < p[3]) || Math.min(w[j][i], w[j][i + 1], w[j + 1][i], w[j + 1][i + 1]) < 4) continue; const a = j * X.length + i, b = a + X.length; id.push(a, a + 1, b + 1, a, b + 1, b); }
  const m = new pc.Mesh(dev); m.setPositions(pos); m.setNormals(no); m.setIndices(id); m.update(); const e = add(app.root, m, mat('okolica', VS, S.COMMON + FS, { aPosition: pc.SEMANTIC_POSITION, aNormal: pc.SEMANTIC_NORMAL }), [warstwa]); e.name = 'okolica'; e.enabled = false; return e; }
