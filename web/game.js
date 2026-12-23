import * as pc from 'playcanvas';
import { PlanarRenderer } from './lib/planar-renderer.mjs';
import * as S from './shaders.js';
import * as F from './fizyka.js';
import { zycie } from './zycie.js';

const $ = id => document.getElementById(id), canvas = $('c'), Q = new URLSearchParams(location.search);
const touch = matchMedia('(pointer: coarse)').matches; document.body.classList.toggle('touch', touch);
$('how').textContent = touch ? 'Trzymaj lewą lub prawą stronę ekranu, żeby skręcać. Gaz działa sam.' : 'Skręcasz strzałkami lub A i D, hamujesz strzałką w dół. Gaz działa sam.';
const fail = m => { $('msg').textContent = m; $('go').textContent = 'Nie udało się'; $('bar').remove(); console.error(m); };
addEventListener('unhandledrejection', e => fail('Gra się nie wczytała: ' + (e.reason?.message || e.reason)));

const dev = await pc.createGraphicsDevice(canvas, { deviceTypes: ['webgl2'], antialias: false, powerPreference: 'high-performance' });
const app = new pc.AppBase(canvas), o = new pc.AppOptions();
o.graphicsDevice = dev; o.componentSystems = [pc.RenderComponentSystem, pc.CameraComponentSystem, pc.ScriptComponentSystem]; o.resourceHandlers = [pc.TextureHandler]; app.init(o);
app.setCanvasFillMode(pc.FILLMODE_NONE); app.setCanvasResolution(pc.RESOLUTION_AUTO);
const dprMax = Math.min(devicePixelRatio || 1, touch ? 2 : 1.5); dev.maxPixelRatio = Q.has('dpr') ? +Q.get('dpr') : dprMax;
const fit = () => app.resizeCanvas(innerWidth, innerHeight); addEventListener('resize', fit); fit();

// ---------- wczytywanie ----------
let done = 0; const FILES = 35, tick = r => { $('bar').firstChild.style.width = 100 * ++done / FILES + '%'; return r; };
const get = async (f, kind) => { const r = await fetch('./assets/' + f); if (!r.ok) throw Error(f + ' ' + r.status); return tick(await r[kind]()); };
// siatki jako base64 w JSON: publiczny link nie udostępnia plików .bin
const mesh = async (f, zip) => { const s = atob((await get(f, 'json'))[0]), u = new Uint8Array(s.length); for (let i = 0; i < u.length; i++) u[i] = s.charCodeAt(i); return zip ? new Response(new Blob([u]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer() : u.buffer; };
async function tex(f, { repeat = true, mips = true, aniso = 4 } = {}) {
  const b = await createImageBitmap(await get(f, 'blob'), { premultiplyAlpha: 'none', colorSpaceConversion: 'none' });
  const m = repeat ? pc.ADDRESS_REPEAT : pc.ADDRESS_CLAMP_TO_EDGE;
  const t = new pc.Texture(dev, { name: f, width: b.width, height: b.height, format: pc.PIXELFORMAT_RGBA8, mipmaps: mips, addressU: m, addressV: m, minFilter: mips ? pc.FILTER_LINEAR_MIPMAP_LINEAR : pc.FILTER_LINEAR, magFilter: pc.FILTER_LINEAR, anisotropy: aniso, flipY: false });
  t.setSource(b); return t; }
const TILES = ['asphalt', 'paving', 'plaster', 'brick', 'metal', 'grass', 'deck', 'roof', 'cobble'];
const [ter, info, bin, rinfo, rbin, lmT, envS, envB, pud, rooms, signs, lis, bake, finfo, fbin, minfo, mbin, atlas, ...tl] = await Promise.all([mesh('teren.json', true), get('street.json', 'json'), mesh('street-mesh.json', true), get('rider.json', 'json'), mesh('rider-mesh.json'),
  tex('lightmap.webp', { repeat: false, mips: false, aniso: 1 }), tex('env_s.webp', { mips: false, aniso: 1 }), tex('env_b.webp', { mips: false, aniso: 1 }), tex('puddle.webp'), tex('rooms.webp', { repeat: false }), tex('signs.webp', { repeat: false }), tex('lisc.webp', { repeat: false }), get('bake.json', 'json'), get('foil.json', 'json'), mesh('foil-mesh.json'), get('modele.json', 'json'), mesh('modele-mesh.json'), tex('auta.webp', { repeat: false }),
  ...TILES.flatMap(t => [tex(t + '_c.webp', { aniso: 8 }), tex(t + '_n.webp', { aniso: 8 })])]);
const T = Object.fromEntries(TILES.map((t, i) => [t, [tl[i * 2], tl[i * 2 + 1]]]));

// ---------- trasa: droga s wzdłuż osi, x w prawo od osi ----------
const TR = info.trasa, NT = TR.x.length - 1;
function trasa(s, x = 0) { const q = Math.min(Math.max(s / TR.d, 0), NT - .001), i = Math.floor(q), w = q - i, m = a => a[i] + (a[i + 1] - a[i]) * w, T = (a, k) => a[Math.min(NT, k + 1)] - a[Math.max(0, k - 1)], D = a => T(a, i) + (T(a, i + 1) - T(a, i)) * w;
  let fx = D(TR.x), fz = D(TR.z); const l = Math.hypot(fx, fz), up = D(TR.y) / l, e = s - Math.min(Math.max(s, 0), TR.len); fx /= l; fz /= l; return { x: m(TR.x) - fz * x + fx * e, y: m(TR.y) + up * e, z: m(TR.z) + fx * x + fz * e, fx, fz, up, k: m(TR.k), hw: m(TR.hw) }; }
// bezpieczna prędkość na łukach: hamowanie liczone wstecz od zakrętu
const VL = TR.k.map(k => Math.min(17.5, Math.sqrt(10 / Math.max(Math.abs(k), .001)))); for (let i = NT - 1; i >= 0; i--) VL[i] = Math.min(VL[i], Math.sqrt(VL[i + 1] ** 2 + 2 * 7 * TR.d));

// ---------- teren do jazdy swobodnej: wysokość i maska (1 dom, 2 woda, 3 poza mapą) ----------
const TE = info.teren, teB = new Uint8Array(ter), teN = TE.nx * TE.ny, teH = new Float32Array(teN), teM = teB.subarray(teN * 2), teW = 2 * (TE.nx - 1), teL = 2 * (TE.ny - 1);
for (let j = 0; j < TE.ny; j++) { let a = 0; for (let i = 0; i < TE.nx; i++) { const k = j * TE.nx + i; a = (a + teB[k] + (teB[teN + k] << 8)) & 65535; teH[k] = a / 200 - 5; } }
const grunt = (px, pz) => { const a = Math.min(Math.max((px - TE.x) / 2, 0), TE.nx - 1.001), b = Math.min(Math.max((-pz - TE.y) / 2, 0), TE.ny - 1.001), i = a | 0, j = b | 0, u = a - i, w = b - j, k = j * TE.nx + i; return (teH[k] * (1 - u) + teH[k + 1] * u) * (1 - w) + (teH[k + TE.nx] * (1 - u) + teH[k + TE.nx + 1] * u) * w; };
const maska = (px, pz) => { const i = Math.floor(px - TE.x), j = Math.floor(-pz - TE.y); return i < 0 || j < 0 || i >= teW || j >= teL ? 3 : teM[j * teW + i] & 3; }, naw = (px, pz) => { const i = Math.floor(px - TE.x), j = Math.floor(-pz - TE.y); return i < 0 || j < 0 || i >= teW || j >= teL ? 1 : teM[j * teW + i] >> 4 || 1; };
// te same kałuże, które rysuje shader jezdni: spowalniają i chlapią
const pudP = (() => { const b = pud.getSource(), c = document.createElement('canvas'), n = 256; c.width = c.height = n; const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(b, 0, 0, n, n); const d = g.getImageData(0, 0, n, n).data; return (u, w) => d[(Math.floor((w - Math.floor(w)) * n) * n + Math.floor((u - Math.floor(u)) * n)) * 4] / 255; })();
const kaluza = (px, pz) => { const n = naw(px, pz); if (n > 4) return 0; const h = pudP(px * .052, pz * .052) + .22 * (pudP(px * .19 + .3, pz * .19 + .3) - .5) - (n > 1 ? .02 : 0), k = Math.min(Math.max((h - .565) / .115, 0), 1); return k * k * (3 - 2 * k); };

// ---------- materiały i siatki ----------
const mats = [], set = (n, v) => { for (const m of mats) m.setParameter(n, v); };
function mat(name, vs, fs, attrs, params = {}, st = {}) {
  const m = new pc.ShaderMaterial({ uniqueName: name, attributes: attrs, vertexGLSL: vs, fragmentGLSL: fs });
  m.setParameter('uEnvS', envS); m.setParameter('uEnvB', envB); for (const k in params) m.setParameter(k, params[k]); Object.assign(m, st); m.update(); mats.push(m); return m; }
const A = { aPosition: pc.SEMANTIC_POSITION, aNormal: pc.SEMANTIC_NORMAL, aUv0: pc.SEMANTIC_TEXCOORD0, aUv1: pc.SEMANTIC_TEXCOORD1, aColor: pc.SEMANTIC_COLOR, aR: pc.SEMANTIC_TEXCOORD2 }, AR = { aPosition: pc.SEMANTIC_POSITION, aNormal: pc.SEMANTIC_NORMAL, aColor: pc.SEMANTIC_COLOR };
const surf = t => ({ uTex: T[t][0], uNrm: T[t][1], uLm: lmT, uLmR: bake.range * 2.2, uBump: t === 'asphalt' ? .7 : 1 });
const M = { asphalt: mat('road', S.VS, S.ROAD, A, { ...surf('asphalt'), uPud: pud, uPave: 0 }), paving: mat('pave', S.VS, S.ROAD, A, { ...surf('paving'), uPud: pud, uPave: 1 }), glow: mat('glow', S.VS, S.GLOW, A), glass: mat('glass', S.VS, S.GLASS, A, { uRooms: rooms }), sign: mat('sign', S.VS, S.SIGN, A, { uTex: signs }), tower: mat('tower', S.VS, S.TOWER, A) };
M.lisc = mat('lisc', S.LEAFV, S.LEAF, A, { uTex: lis }, { cull: pc.CULLFACE_NONE });
for (const t of ['plaster', 'brick', 'metal', 'grass', 'roof']) M[t] = mat('wall_' + t, S.VS, S.WALL, A, { ...surf(t), uWear: { plaster: .55, brick: .45 }[t] || 0 });

for (const t of ['deck', 'cobble']) M[t] = mat(t, S.VS, S.ROAD, A, { ...surf(t), uPud: pud, uPave: 1 }); M.water = mat('water', S.VS, S.WATER, A);
const WET = [M.asphalt, M.paving, M.deck, M.cobble, M.water]; set('uZeb[0]', new Float32Array(info.zebry)); M.asphalt.setParameter('uStu[0]', new Float32Array(info.zycie.studzienki.flatMap(s => [s[0], s[1], 0, 0])));
{ const so = info.sondy, n = so.length, a = new Float32Array(n * 4), b = new Float32Array(n * 4); so.forEach((q, i) => { const e = trasa(q.s); a.set([...q.p, q.w[0]], i * 4); b.set([e.fx, e.fz, 0, q.w[1]], i * 4); }); set('uSon[0]', a); set('uSonD[0]', b); set('uSonS[0]', new Float32Array(so.map(q => q.s))); }
const L_WET = new pc.Layer({ name: 'Wet' }), L_FX = new pc.Layer({ name: 'Fx', opaqueSortMode: pc.SORTMODE_NONE }), LC = app.scene.layers, world = LC.getLayerByName('World');
LC.insertOpaque(L_WET, LC.getOpaqueIndex(world) + 1); LC.pushTransparent(L_FX);
function add(parent, mesh, material, layers, cull = true) { const e = new pc.Entity(); e.addComponent('render', { meshInstances: [new pc.MeshInstance(mesh, material)], layers, castShadows: false, receiveShadows: false }); e.render.meshInstances[0].cull = cull; parent.addChild(e); return e; }
const kaw = [], raw = new Uint8Array(bin);
for (const p of info.parts) {
  const n = p.quads * 4; let k = p.off;
  const u16 = (h, c) => { const a = new Float32Array(n * c); for (let j = 0; j < c; j++) { let v = 0; for (let i = 0; i < n; i++) { v = (v + raw[k + i] + (raw[k + n + i] << 8)) & 65535; a[i * c + j] = h[0][j] + v * h[1][j]; } k += 2 * n; } return a; };
  const pos = u16(p.p, 3), u0 = u16(p.u, 2), u1 = u16(p.l, 2), ar = u16(p.r, 3), nr = new Float32Array(n * 3), col = new Uint8Array(n * 4);
  for (let j = 0; j < 3; j++, k += n) for (let i = 0; i < n; i++) nr[i * 3 + j] = (raw[k + i] << 24 >> 24) / 127; for (let j = 0; j < 4; j++, k += n) for (let i = 0; i < n; i++) col[i * 4 + j] = raw[k + i];
  const idx = new Uint32Array(p.quads * 6); for (let i = 0; i < p.quads; i++) { const a = i * 4; idx.set([a, a + 1, a + 2, a, a + 2, a + 3], i * 6); }
  const m = new pc.Mesh(dev); m.setPositions(pos); m.setNormals(nr); m.setUvs(0, u0); m.setUvs(1, u1); m.setVertexStream(pc.SEMANTIC_TEXCOORD2, ar, 3); m.setColors32(col); m.setIndices(idx); m.update();
  const e = add(app.root, m, M[p.mat], [WET.includes(M[p.mat]) ? L_WET.id : world.id]), c = m.aabb.center, r = Math.hypot(m.aabb.halfExtents.x, m.aabb.halfExtents.z); if (!['tower', 'water'].includes(p.mat)) kaw.push([e, c.x, c.z, r + (p.mat === 'glow' || p.mat === 'sign' || c.x > 420 ? 700 : touch ? 190 : 250)]); }
{ const s = pc.Mesh.fromGeometry(dev, new pc.SphereGeometry({ latitudeBands: 16, longitudeBands: 24 })); add(app.root, s, mat('sky', S.SKYV, S.SKY, { aPosition: pc.SEMANTIC_POSITION }, {}, { cull: pc.CULLFACE_NONE, depthWrite: false }), [world.id], false); }

// motor i Łatka
const RM = { paint: [.3, 0, 1, 0], chrome: [.16, 1, 0, 0], rubber: [.62, 0, 0, 0], leather: [.4, 0, 0, 0], fur: [.85, 0, 0, 1], cloth: [.95, 0, 0, 0] }, N = {}, trike = new pc.Entity(), lean = new pc.Entity(); app.root.addChild(trike); trike.addChild(lean);
for (const k in RM) RM[k] = mat('r_' + k, S.RV, S.RIDER, AR, { uM: RM[k], uWave: 0 }, { cull: k === 'cloth' ? pc.CULLFACE_NONE : pc.CULLFACE_BACK });
RM.scarf = mat('r_scarf', S.RV, S.RIDER, AR, { uM: [.95, 0, 0, 0], uWave: 1 }, { cull: pc.CULLFACE_NONE }); RM.glow = mat('r_glow', S.RV, S.RGLOW, AR, { uWave: 0 });
for (const n in rinfo.pivots) { N[n] = new pc.Entity(n); N[n].setLocalPosition(...rinfo.pivots[n]); lean.addChild(N[n]); }
for (const n of ['wheelL', 'wheelR']) trike.addChild(N[n]);
{ const p = rinfo.pivots, w = p.wheelF, f = p.fork; N.fork.addChild(N.wheelF); N.wheelF.setLocalPosition(w[0] - f[0], w[1] - f[1], w[2] - f[2]); const d = p.dog; for (const n of ['head', 'tail', 'scarf']) { N.dog.addChild(N[n]); N[n].setLocalPosition(p[n][0] - d[0], p[n][1] - d[1], p[n][2] - d[2]); } }
const czesci = (info_, rbin, wezel, mt) => { for (const p of info_.parts) { let k = p.offset; const pos = Float32Array.from(new Uint16Array(rbin, k, p.verts * 3), (v, i) => v * p.sk + p.p0[i % 3]); k = (k + p.verts * 6 + 3) & ~3; const nr = Float32Array.from(new Int8Array(rbin, k, p.verts * 3), v => v / 127); k = (k + p.verts * 3 + 3) & ~3; const col = new Uint8Array(rbin, k, p.verts * 4); k += p.verts * 4;
  const m = new pc.Mesh(dev); m.setPositions(pos); m.setNormals(nr); m.setColors32(col); m.setIndices(new Uint16Array(rbin, k, p.idx)); m.update(); add(wezel[p.node], m, mt(p), [world.id]); } };
RM.ogon = mat('r_ogon', S.RV, S.RIDER, AR, { uM: [.85, 0, 0, 1], uWave: -1, uGiecie: [0, 0] }); czesci(rinfo, rbin, N, p => p.node === 'scarf' ? RM.scarf : p.node === 'tail' ? RM.ogon : RM[p.mat]);
// tło: pływający na e-foilu krąży po Narwi za molem
const FO = new pc.Entity('foil'), FN = {}, FM = { glow: RM.glow }; app.root.addChild(FO); for (const n of ['deska', 'postac', 'glowa']) { FN[n] = new pc.Entity(n); (n === 'glowa' ? FN.postac : FO).addChild(FN[n]); const a = finfo.pivots[n], b = n === 'glowa' ? finfo.pivots.postac : [0, 0, 0]; FN[n].setLocalPosition(a[0] - b[0], a[1] - b[1], a[2] - b[2]); }
for (const [k, u] of Object.entries({ paint: [.35, 0, 1, 0], chrome: [.25, 1, 0, 0], rubber: [.55, 0, 0, 0], leather: [.5, 0, 0, 0], cloth: [.9, 0, 0, 0] })) FM[k] = mat('f_' + k, S.RV, S.RIDER, AR, { uM: u, uWave: 0, uFill: .10 }, { cull: pc.CULLFACE_NONE }); czesci(finfo, fbin, FN, p => FM[p.mat]);
{ const n = 24, p = [], u = [], i = []; for (let k = 0; k <= n; k++) { const t = k / n, w = .05 + .62 * Math.sqrt(t); p.push(-w, .02, .35 + 13 * t, w, .02, .35 + 13 * t); u.push(0, t, 1, t); if (k < n) i.push(k * 2, k * 2 + 1, k * 2 + 3, k * 2, k * 2 + 3, k * 2 + 2); }
  const m = new pc.Mesh(dev); m.setPositions(p); m.setUvs(0, u); m.setIndices(i); m.update(); FN.slad = new pc.Entity('slad'); app.root.addChild(FN.slad); add(FN.slad, m, mat('slad', S.SLADV, S.SLAD, { aPosition: pc.SEMANTIC_POSITION, aUv0: pc.SEMANTIC_TEXCOORD0 }, {}, { blendType: pc.BLEND_NORMAL, depthWrite: false, cull: pc.CULLFACE_NONE }), [L_FX.id], false); }
function foil(t) { const a = t * .105, f = a => [352 + 30 * Math.sin(a) + 9 * Math.sin(2 * a + 1), 196 + 92 * Math.cos(a)], p = f(a), q = f(a + .01), r = f(a + .02), h = Math.atan2(q[0] - p[0], q[1] - p[1]), dh = Math.atan2(r[0] - q[0], r[1] - q[1]) - h, sk = Math.atan2(Math.sin(dh), Math.cos(dh)) * 900 / 57.3;
  const y = .05 * Math.sin(t * 1.3) + .03 * Math.sin(t * 2.9); FO.setLocalPosition(p[0], y, -p[1]); FO.setLocalEulerAngles(1.5 * Math.sin(t * 1.3 + 1), -h * 57.3, -sk * 34 + 2 * Math.sin(t * .9)); FN.postac.setLocalEulerAngles(1.6 * Math.sin(t * 1.1), 3 * Math.sin(t * .5), sk * 10 - 1.6 * Math.sin(t * .9)); FN.glowa.setLocalEulerAngles(0, 9 * Math.sin(t * .31), 0); FN.slad.setLocalPosition(p[0], 0, -p[1]); FN.slad.setLocalEulerAngles(0, -h * 57.3, 0); }

// deszcz
function quads(n) { const p = [], u = [], i = []; for (let k = 0; k < n; k++) { const a = [Math.random(), Math.random(), Math.random()]; for (const q of [[0, 0], [1, 0], [1, 1], [0, 1]]) { p.push(...a); u.push(...q); } i.push(k * 4, k * 4 + 1, k * 4 + 2, k * 4, k * 4 + 2, k * 4 + 3); } const m = new pc.Mesh(dev); m.setPositions(p); m.setUvs(0, u); m.setIndices(i); m.update(); return m; }
const fx = { blendType: pc.BLEND_ADDITIVE, depthWrite: false, cull: pc.CULLFACE_NONE }, AF = { aPosition: pc.SEMANTIC_POSITION, aUv0: pc.SEMANTIC_TEXCOORD0 };
add(app.root, quads(touch ? 1500 : 2600), mat('rain', S.RAINV, S.RAIN, AF, { uSplash: 0 }, fx), [L_FX.id], false); add(app.root, quads(touch ? 260 : 420), mat('splash', S.RAINV, S.RAIN, AF, { uSplash: 1 }, fx), [L_FX.id], false);

// ---------- kamery ----------
const cam = new pc.Entity('cam'); cam.addComponent('camera', { nearClip: .12, farClip: 1500, fov: 55, clearColor: new pc.Color(.01, .012, .03), layers: [world.id, L_WET.id, L_FX.id], priority: 1 }); app.root.addChild(cam);
const rc = new pc.Entity('lustro'); rc.addComponent('camera', { layers: [world.id], clearColor: new pc.Color(.02, .02, .05), priority: -1 }); rc.addComponent('script'); app.root.addChild(rc);
const planar = rc.script.create(PlanarRenderer, { properties: { sceneCameraEntity: cam, mode: 'reflection', hdr: true, mipmaps: true, scale: touch ? .4 : .5, planePoint: new pc.Vec3(0, 0, 0), planeNormal: new pc.Vec3(0, 1, 0) } });
const cf = new pc.CameraFrame(app, cam.camera); cf.rendering.toneMapping = pc.TONEMAP_ACES2; cf.rendering.samples = Q.has('msaa') ? +Q.get('msaa') : 4;
cf.bloom.intensity = .055; cf.bloom.blurLevel = 7; cf.vignette.intensity = .55; cf.vignette.inner = .45; cf.vignette.outer = 1.25; cf.vignette.curvature = .6; cf.grading.enabled = true; cf.grading.saturation = 1.08; cf.grading.contrast = 1.1; cf.grading.brightness = 1.25; cf.update();
app.scene.exposure = 1;

// ---------- sterowanie ----------
const key = {}, pt = new Map(); let brk = false;
addEventListener('keydown', e => { key[e.code] = 1; if (/Arrow|Space/.test(e.code)) e.preventDefault(); if ((e.code === 'Enter' || e.code === 'Space') && mode === 'menu' && !$('go').disabled && document.activeElement !== $('go')) start(); }); addEventListener('keyup', e => key[e.code] = 0); addEventListener('blur', () => { for (const k in key) key[k] = 0; pt.clear(); });
const pt0 = new Map(); let gaz = false, obrot = 0, pochyl = 0;      // w jeździe swobodnej: lewy kciuk skręca, przeciąganie po prawej (albo myszą) obraca kamerę
canvas.addEventListener('pointerdown', e => { pt.set(e.pointerId, e.clientX); pt0.set(e.pointerId, [e.clientX, e.clientY, e.pointerType !== 'mouse' && e.clientX < innerWidth / 2]); });
canvas.addEventListener('pointermove', e => { if (!pt.has(e.pointerId)) return; const o = pt0.get(e.pointerId); if (mode === 'wolna' && o && !o[2]) { obrot += (e.clientX - pt.get(e.pointerId)) * .006; pochyl = Math.min(Math.max(pochyl + (e.clientY - o[1]) * .012, -.8), 5); o[1] = e.clientY; } pt.set(e.pointerId, e.clientX); }); for (const t of ['pointerup', 'pointercancel']) addEventListener(t, e => pt.delete(e.pointerId));
const B = $('brk'), setB = v => { brk = v; B.classList.toggle('on', v); }; B.addEventListener('pointerdown', e => { setB(true); e.stopPropagation(); }); for (const t of ['pointerup', 'pointercancel', 'pointerleave']) B.addEventListener(t, () => setB(false));

{ const G = $('gaz'), f = w => { gaz = w; G.classList.toggle('on', w); }; G.addEventListener('pointerdown', e => { f(true); e.stopPropagation(); }); for (const t of ['pointerup', 'pointercancel', 'pointerleave']) G.addEventListener(t, () => f(false)); }

// ---------- żyroskop: przechylanie telefonu jak kierownicy ----------
let zyro = false, zyS = 0, zyT = 0; const zyB = $('zyro'); if (!touch || !('DeviceOrientationEvent' in window)) zyB.hidden = true;
function przechyl(e) { if (e.beta === null && e.gamma === null) return; zyT = performance.now(); const b = e.beta * Math.PI / 180, g = e.gamma * Math.PI / 180, gx = Math.cos(b) * Math.sin(g), gy = -Math.sin(b), a = (screen.orientation?.angle ?? window.orientation ?? 0) * Math.PI / 180, k = Math.asin(clamp(gx * Math.cos(a) - gy * Math.sin(a), -1, 1)) * 57.3; zyS = Math.abs(k) < 2 ? 0 : clamp((k - Math.sign(k) * 2) / 22, -1, 1); }
async function zyroskop(w) { if (w) { try { if (DeviceOrientationEvent.requestPermission && await DeviceOrientationEvent.requestPermission() !== 'granted') throw 0; } catch { $('msg').textContent = 'Telefon nie dał dostępu do żyroskopu. Skręcaj dotykiem.'; return; } addEventListener('deviceorientation', przechyl); zyT = 0; setTimeout(() => { if (zyro && !zyT) { zyroskop(false); $('msg').textContent = 'W tym widoku żyroskop nie działa. Otwórz grę bezpośrednio w Safari lub Chrome.'; } }, 1800); } else removeEventListener('deviceorientation', przechyl); zyro = w; zyS = 0; zyB.textContent = w ? 'Żyroskop: włączony' : 'Żyroskop: wyłączony'; zyB.setAttribute('aria-pressed', w); if (touch) $('how').textContent = w ? 'Przechylaj telefon w lewo i w prawo, żeby skręcać. Gaz działa sam.' : 'Trzymaj lewą lub prawą stronę ekranu, żeby skręcać. Gaz działa sam.'; }
zyB.onclick = () => zyroskop(!zyro);
for (const n of ['orientationchange', 'pageshow']) addEventListener(n, () => { setTimeout(fit, 120); setTimeout(fit, 500); }); visualViewport?.addEventListener('resize', fit); screen.orientation?.addEventListener?.('change', () => setTimeout(fit, 120));

// ---------- dźwięk: silnik i deszcz ----------
let ac, eng, engF, engG, wind, opony, pisk, chlup, szB; function huk(m, l) { if (!ac || m < .02) return; const T0 = ac.currentTime, s = ac.createBufferSource(), f = ac.createBiquadFilter(), g = ac.createGain(); s.buffer = szB; f.type = 'lowpass'; f.frequency.setValueAtTime(l ? 1500 : 520, T0); f.frequency.exponentialRampToValueAtTime(l ? 300 : 70, T0 + .16); g.gain.setValueAtTime(m * .9, T0); g.gain.exponentialRampToValueAtTime(.001, T0 + .26); s.connect(f).connect(g).connect(ac.destination); s.start(T0, Math.random() * 2, .3); }
 function sound() { if (ac) return ac.resume(); try { ac = new AudioContext(); const out = ac.createDynamicsCompressor(); out.connect(ac.destination);
  const b = ac.createBuffer(1, ac.sampleRate * 3, ac.sampleRate), d = b.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; const noise = (type, f, g) => { const s = ac.createBufferSource(), q = ac.createBiquadFilter(), a = ac.createGain(); s.buffer = b; s.loop = true; q.type = type; q.frequency.value = f; a.gain.value = g; s.connect(q).connect(a).connect(out); s.start(); return a; };
  noise('highpass', 2600, .035); noise('lowpass', 420, .05); szB = b; wind = noise('bandpass', 900, 0); opony = noise('lowpass', 700, 0); pisk = noise('bandpass', 1900, 0); chlup = noise('highpass', 1200, 0); eng = [ac.createOscillator(), ac.createOscillator(), ac.createOscillator()]; engF = ac.createBiquadFilter(); engF.type = 'lowpass'; engF.frequency.value = 300; engG = ac.createGain(); engG.gain.value = 0; eng.forEach((x, i) => { x.type = i ? 'sawtooth' : 'square'; x.connect(engF); x.start(); }); engF.connect(engG).connect(out); } catch (e) { ac = null; } }

// ---------- jazda ----------
const SP = { dp: new F.Sprezyna(8, .38), dr: new F.Sprezyna(8, .42), gp: new F.Sprezyna(11, .28), gr: new F.Sprezyna(10, .30), ox: new F.Sprezyna(13, .22), oy: new F.Sprezyna(10, .25) };
const START = 10, END = TR.len - 7; let mode = 'menu', x = 0, z = START, yaw = 0, v = 0, steer = 0, time = 0, wait = 0, t = 0, roll = [0, 0, 0], pv = 0, zarzut = 0, cof = false, cofA = 0, cofG = 0, shake = 0, camP = new pc.Vec3(), look = new pc.Vec3(), first = true, orbit = 0, wid = null, kx = 0, kl = 0; // z = droga wzdłuż trasy
let best = 0; try { best = +localStorage.getItem('serock-best') || 0; } catch {} const fmt = s => s.toFixed(2).replace('.', ',') + ' s', showBest = () => $('best').textContent = best ? 'Rekord ' + fmt(best) : '';
function start() { sound(); pelny(); FIZ.ustaw(0, 0, 0); ZAW.zero(); pv = 0; for (const r of RZ) r.reset(); x = 0; z = START; yaw = v = steer = time = 0; wait = 3; mode = 'count'; first = true; document.body.classList.add('ride'); showBest(); $('go').blur(); }
$('go').onclick = start;
// ---------- jazda swobodna ----------
let podp = 0, wx = 0, wz = 0, hd = 0, kh = 0, gdzie = 0; const MIEJSCA = [['Kościół', START, 0], ['Rynek', 215, 62], ['Brukowa', 410, 352], ['Niska', 640, 590], ['Bulwar', TR.sbu + 25, TR.sbu], ['Bulwar', TR.sbu + 230, TR.sbu], ['Plaża', TR.sm - 45, TR.sm - 60], ['Molo', TR.sm + 8, TR.sm], ['Kładka', [306.6, 221, Math.PI], 1e9]];
// mapka w rogu: północ u góry, dotknięcie powiększa, N wyłącza
const mapC = $('mapka'), mapG = mapC.getContext('2d'), mapI = new Image(); mapI.src = 'assets/mapka.webp'; let mapT = 0, OST = { x: 0, y: 0, z: 0 };
mapC.onclick = () => { mapC.classList.toggle('duza'); mapT = 0; };
function mapka(R, H, dt) { OST = R; mapT -= dt; if (mapT > 0 || !mapI.complete || !mapI.naturalWidth || document.body.classList.contains('bezmapy')) return; mapT = .05;
  const w = mapC.clientWidth, h = mapC.clientHeight, r = Math.min(2, devicePixelRatio || 1), duza = mapC.classList.contains('duza'), m = duza ? w / 520 : w / 170, g = mapG; if (!w) return; if (mapC.width !== Math.round(w * r) || mapC.height !== Math.round(h * r)) { mapC.width = Math.round(w * r); mapC.height = Math.round(h * r); }
  g.setTransform(r, 0, 0, r, 0, 0); g.imageSmoothingQuality = 'high'; g.fillStyle = '#15181b'; g.fillRect(0, 0, w, h); const s = m / 2; g.drawImage(mapI, w / 2 - (R.x + 340) * m, h / 2 - (520 + R.z) * m, mapI.naturalWidth * s, mapI.naturalHeight * s);
  g.save(); g.translate(w / 2, h / 2); g.rotate(H); g.beginPath(); g.moveTo(0, -11); g.lineTo(7.5, 8); g.lineTo(0, 4); g.lineTo(-7.5, 8); g.closePath(); g.fillStyle = '#ffe14d'; g.strokeStyle = '#101216'; g.lineWidth = 2.5; g.stroke(); g.fill(); g.restore();
  g.font = '700 15px "Saira Condensed",sans-serif'; g.textAlign = 'center'; g.lineWidth = 3; g.strokeText('N', w - 13, 18); g.fillStyle = '#fff'; g.fillText('N', w - 13, 18); }
addEventListener('keydown', e => { if (e.code === 'KeyN' && !e.repeat) { document.body.classList.toggle('bezmapy'); mapT = 0; } });
function postaw(s) { if (s.length) { wx = s[0]; wz = -s[1]; hd = kh = s[2]; } else { const e = trasa(s); wx = e.x; wz = e.z; hd = kh = Math.atan2(e.fx, -e.fz); } FIZ.ustaw(wx, wz, hd); ZAW.zero(); v = pv = steer = 0; obrot = pochyl = 0; first = true; }
function pelny() { if (touch && !document.fullscreenElement) try { document.documentElement.requestFullscreen?.({ navigationUI: 'hide' })?.catch(() => {}); } catch {} }
function swobodna() { sound(); pelny(); for (const r of RZ) r.reset(); gdzie = 0; postaw(START); time = yaw = x = 0; mode = 'wolna'; $('msg').textContent = ''; document.body.classList.add('ride', 'wolna'); $('best').textContent = document.body.classList.contains('touch') ? zyro ? 'Przechylaj telefon, żeby skręcać. Palec po prawej: rozglądanie.' : 'Lewy kciuk: przesuń w bok, żeby skręcić. Palec po prawej: rozglądanie.' : 'Strzałki: jazda. Mysz: rozglądanie. M: następne miejsce. N: mapka.'; clearTimeout(podp); podp = setTimeout(() => mode === 'wolna' && ($('best').textContent = ''), 9000); $('brk').textContent = 'Wstecz'; $('wol').blur(); }
function doMenu() { mode = 'menu'; document.body.classList.remove('ride', 'wolna'); $('brk').textContent = 'Hamuj'; $('big').textContent = ''; orbit = 0; first = true; x = 0; z = START; yaw = v = steer = 0; $('doMenu').blur(); }
$('wol').onclick = swobodna; $('doMenu').onclick = doMenu; $('dalej').onclick = () => { gdzie = (gdzie + 1) % MIEJSCA.length; postaw(MIEJSCA[gdzie][1]); $('dalej').blur(); };
addEventListener('keydown', e => { if (mode === 'wolna' && e.code === 'Escape') doMenu(); if (mode === 'wolna' && e.code === 'KeyM') $('dalej').click(); });
function najblizej(px, pz) { let b = 1e9, k = 0; for (let i = 0; i <= NT; i++) { const d = (TR.x[i] - px) ** 2 + (TR.z[i] - pz) ** 2; if (d < b) { b = d; k = i; } } return k * TR.d; }
const FIZ = new F.Pojazd(), ZAW = new F.Zawieszenie(), SIL = new F.Silnik();
const PKT = [[1.12, 0], [1.0, .24], [1.0, -.24], [.2, .48], [.2, -.48], [-.8, .54], [-.8, -.54], [-1.0, 0]];
function sciana(px, pz) {      // przeszkoda pod którymś z punktów obrysu: kierunek od niej
  const f = [Math.sin(FIZ.hd), -Math.cos(FIZ.hd)]; let nx = 0, nz = 0, k = 0; for (const [a, b] of PKT) { const X = px + f[0] * a - f[1] * b, Z = pz + f[1] * a + f[0] * b; if (!maska(X, Z)) continue; k++; for (let i = 0; i < 12; i++) { const c = Math.cos(i * .5236), d = Math.sin(i * .5236); if (!maska(X + c * .9, Z + d * .9)) { nx += c; nz += d; } } }
  if (!k) return null; const n = Math.hypot(nx, nz); return n > .01 ? [nx / n, nz / n] : [-f[0] * Math.sign(FIZ.v || 1), -f[1] * Math.sign(FIZ.v || 1)]; }
function wolna(dt, s, br) {
  for (const [id, px] of pt) { const o = pt0.get(id); if (o && o[2]) s = clamp((px - o[0]) / 55, -1, 1); }
  const g = gaz || key.ArrowUp || key.KeyW; steer = damp(steer, s, Math.abs(s) > Math.abs(steer) ? 5.5 : 8, dt); const nw = F.NAW[naw(FIZ.x, FIZ.z)] || F.NAW[1], kal = kaluza(FIZ.x, FIZ.z), naped = SIL.krok(dt, FIZ.v, g && !br ? 1 : 0), n = Math.max(1, Math.ceil(dt / .009)), h = dt / n, lx = FIZ.x, lz = FIZ.z; let sl = [Math.sin(FIZ.hd), -Math.cos(FIZ.hd)]; const stok = ZAW.lot > .05 ? 0 : clamp((grunt(lx + sl[0], lz + sl[1]) - grunt(lx - sl[0], lz - sl[1])) / 2, -.4, .4);
  for (let i = 0; i < n; i++) { const hdS = FIZ.hd; FIZ.krok(h, { st: steer, gaz: g, ham: br, mu: nw.mu * (1 - .28 * kal) * (ZAW.lot > .08 ? .05 : 1), op: nw.op + .10 * kal, naped, stok }); const ox = FIZ.x, oz = FIZ.z; FIZ.x += FIZ.vx * h; FIZ.z += FIZ.vz * h;
    const w = sciana(FIZ.x, FIZ.z); if (w) { const byl = sciana(ox, oz); if (!byl) { if (FIZ.vx * w[0] + FIZ.vz * w[1] > -.2 * Math.hypot(FIZ.vx, FIZ.vz)) { const dx = FIZ.vx * h, dz = FIZ.vz * h; if (!sciana(ox + dx, oz)) { w[0] = 0; w[1] = -Math.sign(dz); } else if (!sciana(ox, oz + dz)) { w[0] = -Math.sign(dx); w[1] = 0; } else { const m = Math.hypot(dx, dz) || 1; w[0] = -dx / m; w[1] = -dz / m; } } FIZ.x = ox; FIZ.z = oz; } else { let ok = 0; for (const d of [.03, .07, .13, .2]) if (!sciana(ox + w[0] * d, oz + w[1] * d)) { FIZ.x = ox + w[0] * d; FIZ.z = oz + w[1] * d; ok = 1; break; } if (!ok) { const b = FIZ.hd; FIZ.hd = hdS; if (sciana(FIZ.x, FIZ.z)) { FIZ.hd = b; FIZ.x += w[0] * 1.2 * h; FIZ.z += w[1] * 1.2 * h; } } } const u = FIZ.odbij(w[0], w[1]); if (u > .8) uderzenie(u); if (!byl) { const tx = -w[1], tz = w[0], q = (FIZ.vx * tx + FIZ.vz * tz) * h; if (!sciana(ox + tx * q, oz + tz * q)) { FIZ.x = ox + tx * q; FIZ.z = oz + tz * q; } } }
    for (const a of [.62, -.5]) { const f = [Math.sin(FIZ.hd), -Math.cos(FIZ.hd)], q = ZY.zAutem(FIZ.x + f[0] * a, FIZ.z + f[1] * a, a > 0 ? .42 : .62); if (q) { if (!sciana(FIZ.x + q.nx * q.d, FIZ.z + q.nz * q.d)) { FIZ.x += q.nx * q.d; FIZ.z += q.nz * q.d; } const u = FIZ.odbij(q.nx, q.nz, .22); if (u > .8) { uderzenie(u); const A = q.a; A.bu ||= new F.Sprezyna(9, .09); A.bv ||= new F.Sprezyna(10, .10); A.bu.v += clamp(u * .05, 0, .4) * (Math.random() < .5 ? -1 : 1); A.bv.v += u * .02; if (u > 4.5) A.alarm = 7; } } } }
  const e_ = [Math.sin(FIZ.hd), -Math.cos(FIZ.hd)]; wx = FIZ.x; wz = FIZ.z; hd = FIZ.hd; v = FIZ.v; const [fx, fz] = e_;
  if (ML && wx > ML[0] - .4 && wx < ML[1] + .4) { const o = -wz - ML[2]; if (Math.abs(o) < .62) { wz = FIZ.z = -(ML[2] + Math.sign(o || 1) * .62); } schody(wx, -wz, dt); }
  z = najblizej(wx, wz); const e = trasa(z); x = (wx - e.x) * -e.fz + (wz - e.z) * e.fx; if (Math.abs(v) > 2 && !pt.size) { obrot = damp(obrot, 0, 1.2, dt); pochyl = damp(pochyl, 0, 1.2, dt); }
  const w = (a, b) => grunt(wx + fx * a - fz * b, wz + fz * a + fx * b), up = (w(.98, 0) - w(-.6, 0)) / 1.58, bok = (w(-.6, .55) - w(-.6, -.55)) / 1.1; return { x: wx, y: w(-.6, 0) + up * .6, z: wz, fx, fz, up, bok, k: 0, hw: 4 }; }
let hukT = 0; function uderzenie(u) { shake = Math.max(shake, Math.min(1, u * .10)); if (t - hukT > .12) { hukT = t; huk(Math.min(1, u / 9)); } if (navigator.vibrate && touch) try { navigator.vibrate(Math.min(60, u * 7)); } catch {} }
// wejście na molo: poręcz dzieli schody (trzęsie) i podjazd (gładko)
const ML = TR.molo, schody = (px, py) => { if (px > ML[0] && px < ML[1] && py > ML[2]) shake = Math.max(shake, Math.min(.9, Math.abs(v) * .09)); };
function finish() { mode = 'end'; const rec = !best || time < best; if (rec) { best = time; try { localStorage.setItem('serock-best', time); } catch {} } $('big').textContent = fmt(time);
  setTimeout(() => { $('big').textContent = ''; $('msg').textContent = rec ? 'Nowy rekord: ' + fmt(time) + '!' : 'Czas: ' + fmt(time) + '. Rekord: ' + fmt(best) + '.'; $('go').textContent = 'Jeszcze raz'; document.body.classList.remove('ride'); mode = 'menu'; orbit = 0; first = true; x = 0; z = START; yaw = v = 0; }, 2600); }
// ---------- przedmioty na trasie, rozbryzgi, życie w mieście ----------
const SPK = new F.Sprezyna(7, .75), grunt2 = (a, b) => { const g = grunt(a, b); return naw(a, b) === 1 && g < -1 ? 0 : g; }; let mokro = 0, chT = 0;
const ZY = zycie({ app, dev, info, minfo, mbin, atlas, mat, add, world, fx: [L_FX.id], maska, grunt, najblizej, touch });
const RZ = []; { const W = { pacholek: [[.17, .355, .17], .5], kosz: [[.22, .39, .22], 1.2], karton: [[.23, .17, .18], .4], skrzynka: [[.20, .135, .15], .5], pilka: [[.19, .19, .19], .2] };
  const st = (n, px, py, pz, a) => { const o = ZY.obiekt(n, [px, py + W[n][0][1], pz], 0, [1, 1, 1]), r = new F.Rzecz(o.e, pc, W[n][0], n === 'pilka', W[n][1]); r.o = o; r.ustaw(px, py, pz, a); RZ.push(r); };
  const przy = (n, s, b, a = 0) => { const e = trasa(s), k = b * (e.hw - .32), p = trasa(s, k); st(n, p.x, p.y, p.z, a); };
  przy('pacholek', 58, 1); przy('pacholek', 61, 1); przy('pacholek', 64, 1); przy('karton', 118, -1, 20); przy('karton', 118.7, -1.02, 60); przy('skrzynka', 176, 1, 10); przy('skrzynka', 176.6, 1, 35); przy('kosz', 205, -1); przy('pacholek', 292, -1); przy('pacholek', 295, -1); przy('pacholek', 298, -1); przy('karton', 372, 1, 15); przy('kosz', 455, 1); przy('skrzynka', 520, -1, 40); przy('pacholek', 600, 1); przy('pacholek', 603, 1); { const g = (a, b, n, k) => st(n, a, grunt(a, -b), -b, k); g(262, 218, 'pilka', 0); g(258, 224, 'pilka', 70); } }
/** woda, piasek i mgiełka spod kół */
function slady(dt, R, H, nn, br, fx, fz) { const a = Math.abs(v), N_ = F.NAW[nn] || F.NAW[1], rL = Math.random; mokro = damp(mokro, N_.pyl || nn === 5 ? 0 : .22 + .78 * kaluza(R.x - fx * .6, R.z - fz * .6), 9, dt); if (ZAW.lot > .05 || a < 1.2 && FIZ.buks < .2) return; chT += dt * (a * (N_.pyl ? 2.4 : 2.2 + 7 * mokro) + FIZ.sat * 40 + FIZ.buks * 50) * (touch ? .6 : 1);
  let q = 0; while (chT > 1 && q++ < 14) { chT -= 1; const s = rL() < .5 ? -1 : 1, prz = rL() < .22, l = prz ? .98 : -.72, b = prz ? 0 : s * .54, X = R.x + fx * l - fz * b, Z = R.z + fz * l + fx * b, ty = N_.pyl ? 2 : rL() < .30 + .45 * mokro ? 1 : 0, w = N_.pyl ? .35 : .25 + .5 * mokro, kier = v >= 0 ? 1 : -1, bs = (rL() - .5) * 1.2 + (mokro > .5 || prz ? s * (1 + a * .16) * mokro : 0);
    ZY.chlap([X, R.y + .06 + rL() * .1, Z], [fx * v * .42 - fz * bs - fx * kier * rL() * a * .15, .5 + rL() * (1 + a * w * .55), fz * v * .42 + fx * bs - fz * kier * rL() * a * .15], ty === 0 ? .55 + rL() * .4 : .35 + rL() * .35, ty === 0 ? .13 + a * .010 : .010 + rL() * .014, ty); } }
const lerp = pc.math.lerp, clamp = pc.math.clamp, damp = (a, b, k, dt) => lerp(a, b, 1 - Math.exp(-k * dt)), tmp = new pc.Vec3(), qA = new pc.Quat(), qB = new pc.Quat();
const menuA = () => Q.has('a') ? +Q.get('a') : -1.75 + Math.sin(orbit * .13) * .75;
function step(dt) {
  t += dt; let s = (key.ArrowRight || key.KeyD ? 1 : 0) - (key.ArrowLeft || key.KeyA ? 1 : 0), br = brk || key.ArrowDown || key.KeyS || key.Space; if (!zyro || mode === 'wolna') for (const px of pt.values()) if (mode !== 'wolna') s += px > innerWidth / 2 ? 1 : -1; if (zyro && zyT) s += zyS; s = clamp(s, -1, 1);
  if (mode === 'count') { const a = Math.ceil(wait); wait -= dt; $('big').textContent = wait > 0 ? Math.ceil(wait) : 'Jazda!'; if (wait <= 0) { mode = 'ride'; setTimeout(() => $('big').textContent = '', 700); } s = 0; br = 0; }
  if (mode === 'ride') { time += dt; v += (br ? -16 : (Math.max(VL[Math.min(NT, Math.round(z / TR.d))], 5) - v) * 1.1) * dt; v = Math.max(v, 0); if (z > END) finish(); } else if (mode === 'end') { v = Math.max(0, v - 9 * dt); s = 0; br = 1; } else if (mode !== 'wolna') v = 0;
  const wol = mode === 'wolna'; let R, H; if (wol) { R = wolna(dt, s, br); H = hd; yaw = 0; shake = damp(shake, 0, 5, dt); } else {
  steer = damp(steer, s, 6, dt); const tgt = steer * .34 * clamp(v / 6, 0, 1); yaw = damp(yaw, tgt, 5, dt); { const e = trasa(z); x += (Math.sin(yaw) * v + .095 * e.k * v * v) * dt; z = Math.min(z + Math.cos(yaw) * v * dt / Math.max(.4, 1 + e.k * x), TR.len - 2.5); } R = trasa(z, x); if (ML && z > TR.sm - 8 && R.x > ML[0] - .4 && R.x < ML[1] + .4) { const o = -R.z - ML[2]; if (Math.abs(o) < .62) { x -= Math.sign(o || 1) * .62 - o; R = trasa(z, x); } schody(R.x, -R.z); } const LIM = R.hw - .75; H = Math.atan2(R.fx, -R.fz) + yaw;
  if (Math.abs(x) > LIM) { const hit = Math.abs(Math.sin(yaw)) * v; x = Math.sign(x) * LIM; yaw *= -.25; v *= 1 - clamp(hit * .06, 0, .4); shake = Math.min(1, hit * .25); } shake = damp(shake, 0, 5, dt); }
  // nadwozie: ziemia, nierówności pod każdym kołem, przeciążenia
  const jedzie = mode !== 'menu', bx = -R.fz, bz = R.fx, gl = R.y; R.y = ZAW.ziemia(gl, dt); const wPow = R.y - gl, NN = F.NAW[naw(R.x, R.z)] ? naw(R.x, R.z) : 1, hF = Math.sin(H), hG = -Math.cos(H), kolo = (a, b) => { const X = R.x + hF * a - hG * b, Z = R.z + hG * a + hF * b; return wPow > .02 ? -.05 : F.nierownosc(naw(X, Z), X, Z) * Math.min(1, Math.abs(v) / 3 + .3); };
  if (!wol) { const a = (v - pv) / Math.max(dt, 1e-3); FIZ.ax += (clamp(a, -16, 10) - FIZ.ax) * (1 - Math.exp(-12 * dt)); FIZ.ay += (clamp(steer * 5.5 * clamp(v / 12, 0, 1) - (R.k || 0) * v * v, -9, 9) - FIZ.ay) * (1 - Math.exp(-10 * dt)); SIL.krok(dt, v, mode === 'ride' && !br ? clamp(.35 + a * .12, .2, 1) : 0); FIZ.sat = damp(FIZ.sat, clamp(Math.abs(FIZ.ay) / (F.NAW[NN].mu * F.G) - .85, 0, 1), 6, dt); zarzut = damp(zarzut, -steer * .10 * clamp((v - 7) / 9, 0, 1) * (1.5 - F.NAW[NN].mu), 4, dt); } else zarzut = 0; pv = v;
  const wF = kolo(.98, 0), wL = kolo(-.6, -.54), wR = kolo(-.6, .54), Zs = ZAW.krok(dt, wF, wL, wR, FIZ.ax, FIZ.ay), idle = Math.sin(t * SIL.obr * .06) * .0007 * (jedzie ? 1 : 1.6); if (ZAW.ud) { shake = Math.max(shake, ZAW.ud); if (jedzie) huk(ZAW.ud * .5); ZAW.ud = 0; }
  const KS = br && Math.abs(v) > 6 ? .25 : 1; trike.setLocalPosition(R.x, R.y, R.z); qA.setFromEulerAngles(0, -(H - zarzut) * 57.3, 0); qA.mul(qB.setFromEulerAngles(Math.atan(R.up) * 57.3, 0, 0)).mul(qB.setFromEulerAngles(0, 0, Math.atan(R.bok || 0) * 57.3)); trike.setLocalRotation(qA); lean.setLocalPosition(0, Zs.y + idle, 0); lean.setLocalEulerAngles(Zs.p * 57.3, 0, Zs.q * 57.3);
  const PV = rinfo.pivots, sk = Zs.y + Zs.p * PV.fork[2] * -1; N.fork.setLocalPosition(PV.fork[0], PV.fork[1], PV.fork[2]); N.wheelF.setLocalPosition(PV.wheelF[0] - PV.fork[0], PV.wheelF[1] - PV.fork[1] + clamp(wF - sk, -.09, .09), PV.wheelF[2] - PV.fork[2]); N.wheelL.setLocalPosition(PV.wheelL[0], PV.wheelL[1] + wL, PV.wheelL[2]); N.wheelR.setLocalPosition(PV.wheelR[0], PV.wheelR[1] + wR, PV.wheelR[2]);
  const promien = Math.abs(steer) > .02 && Math.abs(v) > .3 ? .54 * steer / (3.2 + v * v * .062) : 0; roll[0] -= v * dt * 57.3 / .32 * KS; roll[1] -= (v * (1 + promien) + FIZ.buks * 9) * dt * 57.3 / .34 * KS; roll[2] -= (v * (1 - promien) + FIZ.buks * 9) * dt * 57.3 / .34 * KS; N.wheelF.setLocalEulerAngles(roll[0], 0, 0); N.wheelL.setLocalEulerAngles(roll[1], 0, 0); N.wheelR.setLocalEulerAngles(roll[2], 0, 0); N.fork.setLocalEulerAngles(0, -steer * lerp(24, 7, clamp(Math.abs(v) / 14, 0, 1)) - zarzut * 60, 0);
  // Łatka: tułów, głowa, uszy i ogon na sprężynach reagują na gaz, hamowanie, zakręty i dziury
  const menu = mode === 'menu', ma = menu ? menuA() : 0, gaze = menu ? clamp((Math.sign(ma) * Math.PI - ma) * 57.3 * .8, -74, 74) + Math.sin(t * .5) * 5 : 0, tilt = menu ? 15 * Math.max(0, Math.sin(t * .42)) ** 2 : 0, av = Math.min(Math.abs(v), 14), yy = ZAW.y.v;
  const dP = SP.dp.krok(-av * .30 + FIZ.ax * .55 - yy * 5, dt), dR = SP.dr.krok(-steer * 6 + FIZ.ay * .35, dt), gP = SP.gp.krok(-FIZ.ax * .55 + yy * 11, dt), gR = SP.gr.krok(FIZ.ay * .5, dt), ogB = SP.ox.krok(-FIZ.ay * .055 + Math.sin(t * (menu || mode === 'end' ? 11 : 7)) * (menu || mode === 'end' ? .55 : .24), dt), ogP = SP.oy.krok(-av * .035 - yy * .35, dt);
  N.dog.setLocalEulerAngles(clamp(dP, -11, 9) + Math.sin(t * 2.1) * .5, 0, clamp(dR, -10, 10)); N.head.setLocalEulerAngles(Math.sin(t * 1.3) * 1.5 + clamp(gP, -10, 10) - (menu ? 7 : 0) + (cof ? -4 : 0), -steer * 17 - gaze + cofG * 62, steer * 5 + tilt + clamp(gR, -8, 8)); N.tail.setLocalEulerAngles(0, 0, Math.sin(t * (menu || mode === 'end' ? 11 : 7)) * 7); RM.ogon.setParameter('uGiecie', [clamp(ogB, -1.1, 1.1), clamp(ogP, -.9, .5)]); N.scarf.setLocalEulerAngles(-8 + 14 * Math.min(1, av / 12) - 6, steer * 14, 0); RM.scarf.setParameter('uWave', .25 + .75 * Math.min(1, av / 10));
  cof = wol && (v < -.12 || br && v < .3); cofA = damp(cofA, cof ? 1 : 0, 14, dt); cofG = damp(cofG, cof && !pt.size ? 1 : 0, 3, dt); set('uCof', cofA);
  if (jedzie) slady(dt, R, H, NN, br, hF, hG); for (const r of RZ) { if (jedzie) { const u = r.uderz(R.x, R.z, H, hF * v, hG * v); if (u > .6) { huk(Math.min(.5, u * .05), 1); if (wol) { FIZ.vx *= .97; FIZ.vz *= .97; } else v *= .97; shake = Math.max(shake, .15); } } r.krok(dt, grunt2); } ZY.krok(dt, t, camP, jedzie ? R.x : 1e5, R.z, v);
  // kamera: menu krąży wokół Łatki, w jeździe goni motor
  const port = innerHeight > innerWidth; let fov;
  if (mode === 'menu') { orbit += dt; const a = menuA(), r = port ? 4.9 : 3.9; const sa = Math.sin(a) * r, ca = Math.cos(a) * r, q = port ? 0 : .7 * Math.cos(a); camP.set(R.x - R.fz * sa - R.fx * ca, R.y + 1.15 + .35 * Math.sin(orbit * .21), R.z + R.fx * sa - R.fz * ca); look.set(R.x + R.fz * q, R.y + (port ? .75 : 1.02), R.z - R.fx * q); fov = port ? 62 : 44; first = true; }
  else if (wol) { if (first) { kh = hd; first = false; } kh += Math.atan2(Math.sin(hd - kh), Math.cos(hd - kh)) * (1 - Math.exp(-4 * dt)); const a = kh + obrot, sx = Math.sin(a), sz = -Math.cos(a); const kd = SPK.krok(FIZ.ax * .055, dt); let d = (port ? 4.6 : 4.0) + pochyl * .8 + clamp(kd, -.7, .6); while (d > 1.4 && maska(R.x - sx * d, R.z - sz * d) === 1) d -= .4; const cx = R.x - sx * d, cz = R.z - sz * d;
    camP.set(cx, Math.max(R.y + (port ? 2.05 : 1.75) + pochyl, grunt(cx, cz) + .9), cz); look.set(R.x + sx * 5, R.y + 1.45 - pochyl * .6, R.z + sz * 5); fov = (port ? 66 : 54) + Math.max(0, v) * .6; }
  else { const d = (port ? 4.5 : 3.7) + clamp(SPK.krok(FIZ.ax * .045, dt), -.6, .5), h = port ? 2.05 : 1.72; const tx = x * .82 - Math.sin(yaw) * d * .5, tl = x * .9 + Math.sin(yaw) * 3; if (first) { kx = tx; kl = tl; first = false; } kx = damp(kx, tx, 6, dt); kl = damp(kl, tl, 9, dt);
    const c = trasa(z - d - v * .035, kx), l = trasa(z + 6.5, kl); camP.set(c.x, c.y + h, c.z); look.set(l.x, l.y + (port ? 1.45 : 1.5), l.z); fov = (port ? 66 : 52) + v * .75; }
  cam.camera.fov = damp(cam.camera.fov, fov, 6, dt); const j = shake * .05 + v * .0002; cam.setPosition(camP.x + (Math.random() - .5) * j, camP.y + (Math.random() - .5) * j, camP.z); cam.lookAt(look); if (wid) { cam.setPosition(wid[0], wid[2], -wid[1]); cam.lookAt(new pc.Vec3(wid[3], wid[5], -wid[4])); cam.camera.fov = wid[6] || 55; camP.copy(cam.getPosition()); } cam.rotateLocal(0, 0, -steer * 1.6 * Math.min(1, v / 8));
  foil(Q.has('foil') ? +Q.get('foil') + t * .0001 : t); if (!wol) R.bok = 0; const f = [Math.sin(H), -Math.cos(H)], up = R.up * Math.cos(yaw); set('uTime', t % 1000); set('uTrike', [R.x, R.y, R.z]); set('uS', z); set('uFill', mode === 'menu' ? .16 : .06); set('uRoad', [R.fx, R.fz, R.up, R.hw]); set('uTrikeDir', f); set('uHeadPos', [R.x + f[0] * .95, R.y + .97 + up * .95, R.z + f[1] * .95]); { const l = Math.hypot(1, up - .10); set('uHeadDir', [f[0] / l, (up - .10) / l, f[1] / l]); } set('uBrake', br && mode !== 'count' ? 1 : 0); set('uRainC', [camP.x, camP.y, camP.z]); set('uRainVel', [f[0] * v, 0, f[1] * v]);
  if (mode !== 'menu') mapka(R, H, dt); lustro(R); if (mode !== 'menu') { $('time').textContent = wol ? `${R.x > 290 && R.z > -223 ? 'Kładka' : MIEJSCA.reduce((a, m) => z >= m[2] ? m : a, MIEJSCA[0])[0]} · ${Math.round(R.x)}, ${Math.round(-R.z)}` : fmt(time); $('speed').firstChild.data = Math.round(Math.abs(v) * 3.6); }
  if (engG) { const on = mode === 'menu' ? .010 : .022 + .030 * SIL.gaz, hz = SIL.obr / 60 * .92, T0 = ac.currentTime, a = Math.abs(v), nn = F.NAW[naw(R.x, R.z)] || F.NAW[1]; eng.forEach((q, i) => q.frequency.setTargetAtTime(hz * [1, 2.01, .5][i], T0, .03)); engF.frequency.setTargetAtTime(170 + SIL.obr * .10 + SIL.gaz * 520, T0, .05); engG.gain.setTargetAtTime(on, T0, .06); wind.gain.setTargetAtTime(a * .0032, T0, .2); opony.gain.setTargetAtTime(Math.min(.09, a * .006 * nn.sz), T0, .1); pisk.gain.setTargetAtTime(mode === 'menu' ? 0 : Math.min(.07, FIZ.sat * .09 + FIZ.buks * .05) * (nn.pyl ? .2 : 1), T0, .05); chlup.gain.setTargetAtTime(mode === 'menu' ? 0 : Math.min(.12, mokro * a * .011), T0, .05); } }
// lustro leży w płaszczyźnie jezdni pod motorem; na molo przechodzi na taflę Narwi
let mt = 0; function lustro(R) { const wo = z > TR.sm - 4 && Math.abs(x) < 9 || R.x > 289 && R.z < -186, l = Math.hypot(R.up, 1), n = wo ? [0, 1, 0] : [-R.fx * R.up / l, 1 / l, -R.fz * R.up / l], p = wo ? [0, 0, 0] : [R.x, R.y, R.z]; planar.planePoint.set(...p); planar.planeNormal.set(...n); set('uMir', [...n, -(n[0] * p[0] + n[1] * p[1] + n[2] * p[2])]);
  if (mt++ % 12 === 0) for (const [e, a, b, r] of kaw) { const on = Math.hypot(a - camP.x, b - camP.z) < r; if (e.enabled !== on) e.enabled = on; } }
function mirror() { const r = planar.frameUpdate(); for (const m of WET) { m.setParameter('uRefl', r); m.setParameter('uReflVP', planar.viewProjectionMatrix.data); } }

// ---------- licznik klatek (tymczasowy) ----------
let fA = performance.now(), fN = 0, fT = fA, fJ = [], fMin = 0, fTryb = ''; const fpsEl = $('fps');
function klatki() {      // mierzone zegarem przeglądarki, niezależnie od silnika
  const n = performance.now(), ms = n - fT; fT = n; if (mode !== fTryb) { if (mode === 'ride' || mode === 'wolna') { fJ = []; fMin = 0; fA = n; fN = 0; } else if ((mode === 'end' || fTryb === 'wolna') && fJ.length > 60) { const s = [...fJ].sort((a, b) => b - a), k = Math.ceil(s.length / 100), sr = fJ.length / fJ.reduce((a, b) => a + b, 0) * 1000, z1 = 1000 / (s.slice(0, k).reduce((a, b) => a + b, 0) / k); fpsEl.dataset.w = `\nOstatni przejazd: średnio ${sr.toFixed(0)}, najgorszy 1% klatek ${z1.toFixed(0)}`; } fTryb = mode; }
  if (ms > 1000) { fA = n; fN = 0; return; } if (mode === 'ride' || mode === 'wolna') fJ.push(ms); fN++;
  if (n - fA > 500) { const f = fN * 1000 / (n - fA); if (mode !== 'menu') fMin = fMin ? Math.min(fMin, f) : f; fpsEl.textContent = `FPS ${f.toFixed(0)}${mode !== 'menu' ? `, najniżej ${fMin.toFixed(0)}` : ''}\nOstrość obrazu ${Math.round(scale * 100)}%${mode !== 'menu' ? '' : fpsEl.dataset.w || ''}`; fA = n; fN = 0; }
}
// ---------- dopasowanie jakości do telefonu ----------
let acc = 0, cnt = 0, scale = 1; const auto = !Q.has('dpr');
function adapt(dt) { if (dt > .25) return; acc += dt; if (++cnt < 45) return; const ms = acc / cnt * 1000; acc = cnt = 0; const s = ms > 24 ? scale - .1 : ms < 14 ? scale + .05 : scale, n = clamp(s, .5, 1); if (n !== scale) { scale = n; dev.maxPixelRatio = dprMax * scale; fit(); } window.__ms = ms; }
addEventListener('pagehide', () => ac?.suspend()); document.addEventListener('visibilitychange', () => ac && (document.hidden ? ac.suspend() : ac.resume()));
if (Q.has('z')) z = +Q.get('z'); 
const shot = Q.has('shot'); if (shot) { t = 12.3; window.__step = (n, dt = 1 / 30) => { for (let i = 0; i < n; i++) step(dt); mirror(); app.renderNextFrame = true; }; window.__go = (zz, vv, st = 0) => { document.body.classList.add('ride'); mode = 'ride'; z = zz; v = pv = vv; first = true; mt = 0; key.ArrowRight = st > 0; key.ArrowLeft = st < 0; }; window.__wolna = (a, b, h) => { swobodna(); wx = a; wz = -b; hd = kh = h; FIZ.ustaw(a, -b, h); }; window.__f = { sciana, FIZ, ZAW, SIL, RZ, ZY, naw, kaluza, maska, info }; window.__zy = (a, b, g, k) => { zyro = true; Object.defineProperty(screen, 'orientation', { value: { angle: k }, configurable: true }); przechyl({ beta: b, gamma: g, alpha: 0 }); return zyS; }; window.__st = () => ({ ry: OST.y, wx, wy: -wz, hd, mode, x, z, v, yaw, time, hw: trasa(z).hw, cam: camP.toArray(), y: trasa(z).y }); window.__wid = w => { wid = w; mt = 0; step(0); mt = 0; document.body.classList.add('ride'); }; app.autoRender = false; }
app.on('update', dt => { if (shot) return; klatki(); step(Math.min(dt, .05)); mirror(); if (auto) adapt(dt); });
step(1 / 60); mirror(); app.start(); $('bar').remove(); $('go').disabled = false; $('go').textContent = 'Jedź'; $('wol').disabled = false; $('fade').style.opacity = 0; window.__ready = true;
