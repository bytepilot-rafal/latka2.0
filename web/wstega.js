// Świetlna smuga ciągnąca się za kimś, kto biegnie albo płynie: pasek zwrócony do kamery, gasnący z drogą. Jedno narysowanie na smugę.
import * as pc from 'playcanvas';
/** n: liczba węzłów, co: odstęp w metrach, sz: połowa szerokości, kolor liniowy (może przekraczać 1) */
export function wstega(G, { n = 48, co = .35, sz = .10, kolor = [2.4, .25, 1.5], blisko = 4.2, rodzic = null } = {}) {
  const { app, dev, mat, add, fx, COMMON } = G, pos = new Float32Array(n * 6), nor = new Float32Array(n * 6), uv = new Float32Array(n * 4), idx = [], me = new pc.Mesh(dev), L = [];
  for (let i = 1; i < n; i++) { const a = i * 2; idx.push(a - 2, a - 1, a + 1, a - 2, a + 1, a); }
  const M = mat('smugaS', `precision highp float; attribute vec3 aPosition; attribute vec3 aNormal; attribute vec2 aUv0; uniform mat4 matrix_viewProjection; uniform vec3 view_position; uniform vec4 uWs; varying vec3 vP; varying vec2 vUv;
void main(void){ vec3 V = view_position-aPosition, S = cross(aNormal,V); S /= length(S)+1e-3; float w = uWs.x*(.25+.75*aUv0.y); vP = aPosition+S*aUv0.x*max(w,length(V)*.0035); vUv = aUv0; gl_Position = matrix_viewProjection*vec4(vP,1.); }`,
    COMMON + `varying vec3 vP; varying vec2 vUv; uniform vec4 uWs; uniform vec4 uKw; void main(void){ float x = vUv.x, m = vUv.y, d = length(view_position-vP); float a = (exp(-x*x*22.)*1.6+exp(-x*x*3.2)*.42)*(1.-smoothstep(.75,1.,abs(x)))*m*m*(3.-2.*m)*uWs.y; a *= smoothstep(uWs.z,uWs.z*1.67,d); vec3 c = mix(uKw.rgb,vec3(2.2),.35*exp(-x*x*60.)*m); gl_FragColor = vec4(gammaCorrectOutput(toneMap(c*a)),1.); }`,
    { aPosition: pc.SEMANTIC_POSITION, aNormal: pc.SEMANTIC_NORMAL, aUv0: pc.SEMANTIC_TEXCOORD0 }, { uWs: [sz, 1, blisko, 0], uKw: [...kolor, 1] }, { blendType: pc.BLEND_ADDITIVE, depthWrite: false, cull: pc.CULLFACE_NONE });
  me.setPositions(pos); me.setNormals(nor); me.setUvs(0, uv); me.setIndices(idx); me.update(); const e = add(rodzic || app.root, me, M, [fx], false), mi = e.render.meshInstances[0]; mi.setCustomAabb(new pc.BoundingBox(new pc.Vec3(), new pc.Vec3(9e3, 9e3, 9e3))); e.enabled = false;
  let moc = 1; mi.setParameter('uWs', [sz, 1, blisko, 0]); mi.setParameter('uKw', [...kolor, 1]);
  return { e, kolor: k => mi.setParameter('uKw', [...k, 1]), czysc() { L.length = 0; e.enabled = false; },
    /** głowa smugi w tej klatce; m: jasność */
    krok(x, y, z, m = 1) { const o = L[0]; if (o && Math.hypot(x - o[0], y - o[1], z - o[2]) > 12) L.length = 0; if (L.length < 2) { L.unshift([x, y, z]); if (L.length < 2) L.unshift([x, y, z]); } else { L[0] = [x, y, z]; if (Math.hypot(x - L[1][0], y - L[1][1], z - L[1][2]) > co) { L.unshift([x, y, z]); if (L.length > n) L.pop(); } }
      if (m !== moc) mi.setParameter('uWs', [sz, moc = m, blisko, 0]); e.enabled = m > .01; const N = L.length; for (let i = 0; i < n; i++) { const k = Math.min(i, N - 1), p = L[k], a = L[Math.max(0, k - 1)], b = L[Math.min(N - 1, k + 1)], tx = a[0] - b[0], ty = a[1] - b[1], tz = a[2] - b[2], l = Math.hypot(tx, ty, tz) || 1, w = i >= N ? 0 : 1 - i / (n - 1); for (let s = 0; s < 2; s++) { const j = (i * 2 + s) * 3, q = (i * 2 + s) * 2; pos[j] = p[0]; pos[j + 1] = p[1]; pos[j + 2] = p[2]; nor[j] = tx / l; nor[j + 1] = ty / l; nor[j + 2] = tz / l; uv[q] = s ? 1 : -1; uv[q + 1] = w; } }
      me.setPositions(pos); me.setNormals(nor); me.setUvs(0, uv); me.update(); } }; }
