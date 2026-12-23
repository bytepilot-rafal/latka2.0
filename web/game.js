import * as pc from 'playcanvas';
import { PlanarRenderer } from './lib/planar-renderer.mjs';
import * as S from './shaders.js';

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
let done = 0; const FILES = 21, tick = r => { $('bar').firstChild.style.width = 100 * ++done / FILES + '%'; return r; };
const get = async (f, kind) => { const r = await fetch('./assets/' + f); if (!r.ok) throw Error(f + ' ' + r.status); return tick(await r[kind]()); };
// siatki jako base64 w JSON: publiczny link nie udostępnia plików .bin
const mesh = async f => { const s = atob((await get(f, 'json'))[0]), u = new Uint8Array(s.length); for (let i = 0; i < u.length; i++) u[i] = s.charCodeAt(i); return u.buffer; };
async function tex(f, { repeat = true, mips = true, aniso = 4 } = {}) {
  const b = await createImageBitmap(await get(f, 'blob'), { premultiplyAlpha: 'none', colorSpaceConversion: 'none' });
  const m = repeat ? pc.ADDRESS_REPEAT : pc.ADDRESS_CLAMP_TO_EDGE;
  const t = new pc.Texture(dev, { name: f, width: b.width, height: b.height, format: pc.PIXELFORMAT_RGBA8, mipmaps: mips, addressU: m, addressV: m, minFilter: mips ? pc.FILTER_LINEAR_MIPMAP_LINEAR : pc.FILTER_LINEAR, magFilter: pc.FILTER_LINEAR, anisotropy: aniso, flipY: false });
  t.setSource(b); return t; }
const TILES = ['asphalt', 'paving', 'plaster', 'brick', 'metal'];
const [info, bin, rinfo, rbin, lmT, envS, envB, pud, rooms, signs, bake, ...tl] = await Promise.all([get('street.json', 'json'), mesh('street-mesh.json'), get('rider.json', 'json'), mesh('rider-mesh.json'),
  tex('lightmap.webp', { repeat: false, mips: false, aniso: 1 }), tex('env_s.webp', { mips: false, aniso: 1 }), tex('env_b.webp', { mips: false, aniso: 1 }), tex('puddle.webp'), tex('rooms.webp', { repeat: false }), tex('signs.webp', { repeat: false }), get('bake.json', 'json'),
  ...TILES.flatMap(t => [tex(t + '_c.webp', { aniso: 8 }), tex(t + '_n.webp', { aniso: 8 })])]);
const T = Object.fromEntries(TILES.map((t, i) => [t, [tl[i * 2], tl[i * 2 + 1]]]));

// ---------- materiały i siatki ----------
const mats = [], set = (n, v) => { for (const m of mats) m.setParameter(n, v); };
function mat(name, vs, fs, attrs, params = {}, st = {}) {
  const m = new pc.ShaderMaterial({ uniqueName: name, attributes: attrs, vertexGLSL: vs, fragmentGLSL: fs });
  m.setParameter('uEnvS', envS); m.setParameter('uEnvB', envB); for (const k in params) m.setParameter(k, params[k]); Object.assign(m, st); m.update(); mats.push(m); return m; }
const A = { aPosition: pc.SEMANTIC_POSITION, aNormal: pc.SEMANTIC_NORMAL, aUv0: pc.SEMANTIC_TEXCOORD0, aUv1: pc.SEMANTIC_TEXCOORD1, aColor: pc.SEMANTIC_COLOR }, AR = { aPosition: pc.SEMANTIC_POSITION, aNormal: pc.SEMANTIC_NORMAL, aColor: pc.SEMANTIC_COLOR };
const surf = t => ({ uTex: T[t][0], uNrm: T[t][1], uLm: lmT, uLmR: bake.range * 1.75, uBump: t === 'asphalt' ? .7 : 1 });
const M = { asphalt: mat('road', S.VS, S.ROAD, A, { ...surf('asphalt'), uPud: pud, uPave: 0 }), paving: mat('pave', S.VS, S.ROAD, A, { ...surf('paving'), uPud: pud, uPave: 1 }), glow: mat('glow', S.VS, S.GLOW, A), glass: mat('glass', S.VS, S.GLASS, A, { uRooms: rooms }), sign: mat('sign', S.VS, S.SIGN, A, { uTex: signs }), tower: mat('tower', S.VS, S.TOWER, A) };
for (const t of ['plaster', 'brick', 'metal']) M[t] = mat('wall_' + t, S.VS, S.WALL, A, surf(t));

const L_WET = new pc.Layer({ name: 'Wet' }), L_FX = new pc.Layer({ name: 'Fx', opaqueSortMode: pc.SORTMODE_NONE }), LC = app.scene.layers, world = LC.getLayerByName('World');
LC.insertOpaque(L_WET, LC.getOpaqueIndex(world) + 1); LC.pushTransparent(L_FX);
function add(parent, mesh, material, layers, cull = true) { const e = new pc.Entity(); e.addComponent('render', { meshInstances: [new pc.MeshInstance(mesh, material)], layers, castShadows: false, receiveShadows: false }); e.render.meshInstances[0].cull = cull; parent.addChild(e); return e; }
for (const p of info.parts) {
  const n = p.quads * 4; let k = p.offset; const f = (c, C, w) => { const a = new C(bin, k, n * c); k += n * c * w; return a; };
  const pos = f(3, Float32Array, 4), u0 = f(2, Float32Array, 4), u1 = f(2, Float32Array, 4), nr = Float32Array.from(f(3, Int8Array, 1), v => v / 127); k = (k + 3) & ~3; const col = f(4, Uint8Array, 1);
  const idx = new Uint32Array(p.quads * 6); for (let i = 0; i < p.quads; i++) { const a = i * 4; idx.set([a, a + 1, a + 2, a, a + 2, a + 3], i * 6); }
  const m = new pc.Mesh(dev); m.setPositions(pos); m.setNormals(nr); m.setUvs(0, u0); m.setUvs(1, u1); m.setColors32(col); m.setIndices(idx); m.update(); add(app.root, m, M[p.mat], [p.mat === 'asphalt' || p.mat === 'paving' ? L_WET.id : world.id], false); }
{ const s = pc.Mesh.fromGeometry(dev, new pc.SphereGeometry({ latitudeBands: 16, longitudeBands: 24 })); add(app.root, s, mat('sky', S.SKYV, S.SKY, { aPosition: pc.SEMANTIC_POSITION }, {}, { cull: pc.CULLFACE_NONE, depthWrite: false }), [world.id], false); }

// motor i Łatka
const RM = { paint: [.3, 0, 1, 0], chrome: [.16, 1, 0, 0], rubber: [.62, 0, 0, 0], leather: [.4, 0, 0, 0], fur: [.85, 0, 0, 1], cloth: [.95, 0, 0, 0] }, N = {}, trike = new pc.Entity(), lean = new pc.Entity(); app.root.addChild(trike); trike.addChild(lean);
for (const k in RM) RM[k] = mat('r_' + k, S.RV, S.RIDER, AR, { uM: RM[k], uWave: 0 }, { cull: k === 'cloth' ? pc.CULLFACE_NONE : pc.CULLFACE_BACK });
RM.scarf = mat('r_scarf', S.RV, S.RIDER, AR, { uM: [.95, 0, 0, 0], uWave: 1 }, { cull: pc.CULLFACE_NONE }); RM.glow = mat('r_glow', S.RV, S.RGLOW, AR, { uWave: 0 });
for (const n in rinfo.pivots) { N[n] = new pc.Entity(n); N[n].setLocalPosition(...rinfo.pivots[n]); lean.addChild(N[n]); }
for (const n of ['wheelL', 'wheelR']) trike.addChild(N[n]);
{ const p = rinfo.pivots, w = p.wheelF, f = p.fork; N.fork.addChild(N.wheelF); N.wheelF.setLocalPosition(w[0] - f[0], w[1] - f[1], w[2] - f[2]); const d = p.dog; for (const n of ['head', 'tail', 'scarf']) { N.dog.addChild(N[n]); N[n].setLocalPosition(p[n][0] - d[0], p[n][1] - d[1], p[n][2] - d[2]); } }
for (const p of rinfo.parts) { let k = p.offset; const pos = Float32Array.from(new Uint16Array(rbin, k, p.verts * 3), (v, i) => v * p.sk + p.p0[i % 3]); k = (k + p.verts * 6 + 3) & ~3; const nr = Float32Array.from(new Int8Array(rbin, k, p.verts * 3), v => v / 127); k = (k + p.verts * 3 + 3) & ~3; const col = new Uint8Array(rbin, k, p.verts * 4); k += p.verts * 4;
  const m = new pc.Mesh(dev); m.setPositions(pos); m.setNormals(nr); m.setColors32(col); m.setIndices(new Uint16Array(rbin, k, p.idx)); m.update(); add(N[p.node], m, p.node === 'scarf' ? RM.scarf : RM[p.mat], [world.id]); }

// deszcz
function quads(n) { const p = [], u = [], i = []; for (let k = 0; k < n; k++) { const a = [Math.random(), Math.random(), Math.random()]; for (const q of [[0, 0], [1, 0], [1, 1], [0, 1]]) { p.push(...a); u.push(...q); } i.push(k * 4, k * 4 + 1, k * 4 + 2, k * 4, k * 4 + 2, k * 4 + 3); } const m = new pc.Mesh(dev); m.setPositions(p); m.setUvs(0, u); m.setIndices(i); m.update(); return m; }
const fx = { blendType: pc.BLEND_ADDITIVE, depthWrite: false, cull: pc.CULLFACE_NONE }, AF = { aPosition: pc.SEMANTIC_POSITION, aUv0: pc.SEMANTIC_TEXCOORD0 };
add(app.root, quads(touch ? 1500 : 2600), mat('rain', S.RAINV, S.RAIN, AF, { uSplash: 0 }, fx), [L_FX.id], false); add(app.root, quads(touch ? 260 : 420), mat('splash', S.RAINV, S.RAIN, AF, { uSplash: 1 }, fx), [L_FX.id], false);

// ---------- kamery ----------
const cam = new pc.Entity('cam'); cam.addComponent('camera', { nearClip: .12, farClip: 600, fov: 55, clearColor: new pc.Color(.01, .012, .03), layers: [world.id, L_WET.id, L_FX.id], priority: 1 }); app.root.addChild(cam);
const rc = new pc.Entity('lustro'); rc.addComponent('camera', { layers: [world.id], clearColor: new pc.Color(.02, .02, .05), priority: -1 }); rc.addComponent('script'); app.root.addChild(rc);
const planar = rc.script.create(PlanarRenderer, { properties: { sceneCameraEntity: cam, mode: 'reflection', hdr: true, mipmaps: true, scale: touch ? .4 : .5, planePoint: new pc.Vec3(0, 0, 0), planeNormal: new pc.Vec3(0, 1, 0) } });
const cf = new pc.CameraFrame(app, cam.camera); cf.rendering.toneMapping = pc.TONEMAP_ACES2; cf.rendering.samples = Q.has('msaa') ? +Q.get('msaa') : 4;
cf.bloom.intensity = .055; cf.bloom.blurLevel = 7; cf.vignette.intensity = .55; cf.vignette.inner = .45; cf.vignette.outer = 1.25; cf.vignette.curvature = .6; cf.grading.enabled = true; cf.grading.saturation = 1.08; cf.grading.contrast = 1.1; cf.grading.brightness = 1.25; cf.update();
app.scene.exposure = 1;

// ---------- sterowanie ----------
const key = {}, pt = new Map(); let brk = false;
addEventListener('keydown', e => { key[e.code] = 1; if (/Arrow|Space/.test(e.code)) e.preventDefault(); if ((e.code === 'Enter' || e.code === 'Space') && mode === 'menu' && !$('go').disabled && document.activeElement !== $('go')) start(); }); addEventListener('keyup', e => key[e.code] = 0); addEventListener('blur', () => { for (const k in key) key[k] = 0; pt.clear(); });
canvas.addEventListener('pointerdown', e => pt.set(e.pointerId, e.clientX)); canvas.addEventListener('pointermove', e => pt.has(e.pointerId) && pt.set(e.pointerId, e.clientX)); for (const t of ['pointerup', 'pointercancel']) addEventListener(t, e => pt.delete(e.pointerId));
const B = $('brk'), setB = v => { brk = v; B.classList.toggle('on', v); }; B.addEventListener('pointerdown', e => { setB(true); e.stopPropagation(); }); for (const t of ['pointerup', 'pointercancel', 'pointerleave']) B.addEventListener(t, () => setB(false));

// ---------- dźwięk: silnik i deszcz ----------
let ac, eng, engF, engG, wind; function sound() { if (ac) return ac.resume(); try { ac = new AudioContext(); const out = ac.createDynamicsCompressor(); out.connect(ac.destination);
  const b = ac.createBuffer(1, ac.sampleRate * 3, ac.sampleRate), d = b.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; const noise = (type, f, g) => { const s = ac.createBufferSource(), q = ac.createBiquadFilter(), a = ac.createGain(); s.buffer = b; s.loop = true; q.type = type; q.frequency.value = f; a.gain.value = g; s.connect(q).connect(a).connect(out); s.start(); return a; };
  noise('highpass', 2600, .035); noise('lowpass', 420, .05); wind = noise('bandpass', 900, 0); eng = [ac.createOscillator(), ac.createOscillator(), ac.createOscillator()]; engF = ac.createBiquadFilter(); engF.type = 'lowpass'; engF.frequency.value = 300; engG = ac.createGain(); engG.gain.value = 0; eng.forEach((x, i) => { x.type = i ? 'sawtooth' : 'square'; x.connect(engF); x.start(); }); engF.connect(engG).connect(out); } catch (e) { ac = null; } }

// ---------- jazda ----------
const START = 6, END = -117, LIM = 3.75; let mode = 'menu', x = 0, z = START, yaw = 0, v = 0, steer = 0, time = 0, wait = 0, t = 0, roll = 0, shake = 0, camP = new pc.Vec3(), look = new pc.Vec3(), first = true, orbit = 0;
let best = 0; try { best = +localStorage.getItem('serock-best') || 0; } catch {} const fmt = s => s.toFixed(2).replace('.', ',') + ' s', showBest = () => $('best').textContent = best ? 'Rekord ' + fmt(best) : '';
function start() { sound(); x = 0; z = START; yaw = v = steer = time = 0; wait = 3; mode = 'count'; first = true; document.body.classList.add('ride'); showBest(); $('go').blur(); }
$('go').onclick = start;
function finish() { mode = 'end'; const rec = !best || time < best; if (rec) { best = time; try { localStorage.setItem('serock-best', time); } catch {} } $('big').textContent = fmt(time);
  setTimeout(() => { $('big').textContent = ''; $('msg').textContent = rec ? 'Nowy rekord: ' + fmt(time) + '!' : 'Czas: ' + fmt(time) + '. Rekord: ' + fmt(best) + '.'; $('go').textContent = 'Jeszcze raz'; document.body.classList.remove('ride'); mode = 'menu'; orbit = 0; first = true; x = 0; z = -40; yaw = v = 0; }, 2600); }
const lerp = pc.math.lerp, clamp = pc.math.clamp, damp = (a, b, k, dt) => lerp(a, b, 1 - Math.exp(-k * dt)), tmp = new pc.Vec3();
const menuA = () => Q.has('a') ? +Q.get('a') : 1.75 + Math.sin(orbit * .13) * .75;
function step(dt) {
  t += dt; let s = (key.ArrowRight || key.KeyD ? 1 : 0) - (key.ArrowLeft || key.KeyA ? 1 : 0), br = brk || key.ArrowDown || key.KeyS || key.Space; for (const px of pt.values()) s += px > innerWidth / 2 ? 1 : -1; s = clamp(s, -1, 1);
  if (mode === 'count') { const a = Math.ceil(wait); wait -= dt; $('big').textContent = wait > 0 ? Math.ceil(wait) : 'Jazda!'; if (wait <= 0) { mode = 'ride'; setTimeout(() => $('big').textContent = '', 700); } s = 0; br = 0; }
  if (mode === 'ride') { time += dt; v += (br ? -16 : (17.5 - v) * .62) * dt; v = Math.max(v, br ? 0 : 0); if (z < END) finish(); } else if (mode === 'end') { v = Math.max(0, v - 9 * dt); s = 0; br = 1; } else if (mode === 'count') v = 0; else v = 0;
  steer = damp(steer, s, 6, dt); const tgt = steer * .34 * clamp(v / 6, 0, 1); yaw = damp(yaw, tgt, 5, dt); x += Math.sin(yaw) * v * dt; z -= Math.cos(yaw) * v * dt;
  if (Math.abs(x) > LIM) { const hit = Math.abs(Math.sin(yaw)) * v; x = Math.sign(x) * LIM; yaw *= -.25; v *= 1 - clamp(hit * .06, 0, .4); shake = Math.min(1, hit * .25); } shake = damp(shake, 0, 5, dt);
  const bump = (Math.sin(z * 3.1) * .5 + Math.sin(z * 7.7 + x * 3) * .3) * Math.min(1, v / 8), idle = Math.sin(t * 46) * .0016;
  trike.setLocalPosition(x, 0, z); trike.setLocalEulerAngles(0, -yaw * 57.3, 0); lean.setLocalPosition(0, bump * .008 + idle, 0); lean.setLocalEulerAngles(bump * .35 + (br && v > 1 ? -1.6 : 0), 0, steer * 3.4 * Math.min(1, v / 8));
  roll -= v * dt * 57.3; N.wheelF.setLocalEulerAngles(roll / .32, 0, 0); N.wheelL.setLocalEulerAngles(roll / .34, 0, 0); N.wheelR.setLocalEulerAngles(roll / .34, 0, 0); N.fork.setLocalEulerAngles(0, -steer * 11, 0);
  const menu = mode === 'menu', ma = menu ? menuA() : 0, gaze = menu ? clamp((Math.PI - ma) * 57.3 * .8, -74, 74) + Math.sin(t * .5) * 5 : 0, tilt = menu ? 15 * Math.max(0, Math.sin(t * .42)) ** 2 : 0; N.dog.setLocalEulerAngles(-Math.min(v, 14) * .35 + Math.sin(t * 2.1) * .5, 0, -steer * 7); N.head.setLocalEulerAngles(Math.sin(t * 1.3) * 1.5 + bump * 1.5 - (menu ? 7 : 0), -steer * 17 - gaze, steer * 5 + tilt); N.tail.setLocalEulerAngles(0, 0, Math.sin(t * (mode === 'menu' || mode === 'end' ? 11 : 7)) * 13); N.scarf.setLocalEulerAngles(-8 + 14 * Math.min(1, v / 12) - 6, steer * 14, 0); RM.scarf.setParameter('uWave', .25 + .75 * Math.min(1, v / 10));
  // kamera: menu krąży wokół Łatki, w jeździe goni motor
  const port = innerHeight > innerWidth; let fov;
  if (mode === 'menu') { orbit += dt; const a = menuA(), r = port ? 4.9 : 3.9; camP.set(x + Math.sin(a) * r, 1.15 + .35 * Math.sin(orbit * .21), z + Math.cos(a) * r); look.set(x - (port ? 0 : Math.cos(a) * .7), port ? .75 : 1.02, z); fov = port ? 62 : 44; first = true; }
  else { const d = port ? 4.5 : 3.7, h = port ? 2.05 : 1.72; tmp.set(x * .82 - Math.sin(yaw) * d * .5, h, z + d + v * .035); if (first) { camP.copy(tmp); first = false; } camP.x = damp(camP.x, tmp.x, 6, dt); camP.y = damp(camP.y, tmp.y, 5, dt); camP.z = tmp.z; look.set(x * .9 + Math.sin(yaw) * 3, port ? 1.45 : 1.5, z - 7); fov = (port ? 66 : 52) + v * .75; }
  cam.camera.fov = damp(cam.camera.fov, fov, 6, dt); const j = shake * .05 + v * .0002; cam.setPosition(camP.x + (Math.random() - .5) * j, camP.y + (Math.random() - .5) * j, camP.z); cam.lookAt(look); cam.rotateLocal(0, 0, -steer * 1.6 * Math.min(1, v / 8));
  const f = [Math.sin(yaw), -Math.cos(yaw)]; set('uTime', t % 1000); set('uTrike', [x, 0, z]); set('uTrikeDir', f); set('uHeadPos', [x + f[0] * .95, .97, z + f[1] * .95]); { const l = Math.hypot(1, .10); set('uHeadDir', [f[0] / l, -.10 / l, f[1] / l]); } set('uBrake', br && mode !== 'count' ? 1 : 0); set('uRainC', [camP.x, camP.y, camP.z]); set('uRainVel', [f[0] * v, 0, f[1] * v]);
  if (mode !== 'menu') { $('time').textContent = fmt(time); $('speed').firstChild.data = Math.round(v * 3.6); }
  if (engG) { const on = mode === 'menu' ? .012 : .045, hz = 34 + v * 5.2 + (v % 6) * 3, T0 = ac.currentTime; eng.forEach((q, i) => q.frequency.setTargetAtTime(hz * [1, 2.01, .5][i], T0, .06)); engF.frequency.setTargetAtTime(180 + v * 55, T0, .1); engG.gain.setTargetAtTime(on, T0, .2); wind.gain.setTargetAtTime(v * .0035, T0, .2); } }
function mirror() { const r = planar.frameUpdate(); for (const m of [M.asphalt, M.paving]) { m.setParameter('uRefl', r); m.setParameter('uReflVP', planar.viewProjectionMatrix.data); } }

// ---------- dopasowanie jakości do telefonu ----------
let acc = 0, cnt = 0, scale = 1; const auto = !Q.has('dpr');
function adapt(dt) { if (dt > .25) return; acc += dt; if (++cnt < 45) return; const ms = acc / cnt * 1000; acc = cnt = 0; const s = ms > 24 ? scale - .1 : ms < 14 ? scale + .05 : scale, n = clamp(s, .5, 1); if (n !== scale) { scale = n; dev.maxPixelRatio = dprMax * scale; fit(); } window.__ms = ms; }
addEventListener('pagehide', () => ac?.suspend()); document.addEventListener('visibilitychange', () => ac && (document.hidden ? ac.suspend() : ac.resume()));
if (Q.has('z')) z = +Q.get('z'); else z = -22;
const shot = Q.has('shot'); if (shot) { t = 12.3; window.__step = (n, dt = 1 / 30) => { for (let i = 0; i < n; i++) step(dt); mirror(); app.renderNextFrame = true; }; window.__go = (zz, vv, st = 0) => { document.body.classList.add('ride'); mode = 'ride'; z = zz; v = vv; first = true; key.ArrowRight = st > 0; key.ArrowLeft = st < 0; }; app.autoRender = false; }
app.on('update', dt => { if (shot) return; step(Math.min(dt, .05)); mirror(); if (auto) adapt(dt); });
step(1 / 60); mirror(); app.start(); $('bar').remove(); $('go').disabled = false; $('go').textContent = 'Jedź'; $('fade').style.opacity = 0; window.__ready = true;
