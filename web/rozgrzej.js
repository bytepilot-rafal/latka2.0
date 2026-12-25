// Rozgrzewka karty graficznej. Rzecz widziana pierwszy raz kosztuje trzy razy: kompilację shadera, złożenie potoku (Metal robi to dopiero przy rysowaniu) i wysłanie tekstur.
// Tu każdy materiał przechodzi to po kolei, po kawałku na klatkę: shader kompiluje się w tle, tekstury idą po jednej, a na koniec raz rysuje się jeden trójkąt tej rzeczy.
export function rozgrzej({ pc, app }) {
  const dev = app.graphicsDevice, pr = pc.MeshInstance.prototype, org = pr.getShaderInstance; let W = null, C = null, kol = null, byly = new Set(), pod = false, czek = 0, ile = 0; const probki = [];
  /** brakujący shader kompiluje się w tle, a rzecz dochodzi po kilku klatkach; cienie i efekty całego ekranu czekają jak dawniej */
  let tlo = 0; const us = dev.setShader; dev.setShader = function (s, a) { return us.call(this, s, a || a === false && tlo > 40 && !/^cien/.test(s?.name || '')); };
  const cien = m => /^cien/.test(m?.nazwa || m?.name || '');
  // argumenty prawdziwego rysowania: osobno dla obrazu i dla map cieni
  const podglad = () => { if (pod) return; pod = true; pr.getShaderInstance = function (...a) { if (cien(this.material)) C = a; else W = a; return org.apply(this, a); }; }, koniec = () => { pod = false; pr.getShaderInstance = org; };
  const klucz = mi => mi.material.id + '/' + (mi.mesh?.vertexBuffer?.format?.batchingHash ?? 0) + (mi.instancingData ? 'i' : '') + (mi.skinInstance ? 's' : '');
  const zbierz = () => { kol = []; for (const r of app.root.findComponents('render')) for (const mi of r.meshInstances || []) { if (!mi.material || !mi.mesh?.vertexBuffer) continue; const k = klucz(mi); if (byly.has(k)) continue; byly.add(k); kol.push({ mi, w: r.layers.slice(), gotowe: mi.visibleThisFrame && r.enabled && r.entity.enabled }); } kol = kol.filter(q => !q.gotowe); };
  const kopia = new Map();
  /** ta sama siatka, ale tylko pierwszy trójkąt */
  const trojkat = m => { let k = kopia.get(m); if (!k) { k = new pc.Mesh(dev); k.vertexBuffer = m.vertexBuffer; k.indexBuffer = m.indexBuffer; k.primitive = [{ ...m.primitive[0], count: 3 }]; k.aabb = m.aabb; k.incRefCount(); kopia.set(m, k); } return k; };
  const probka = q => { const { mi } = q; if (!mi.mesh?.vertexBuffer || !mi.node) return; const k = new pc.MeshInstance(trojkat(mi.mesh), mi.material, mi.node); k.cull = false; k.mask = mi.mask; k.castShadow = false; for (const [n, p] of mi.parameters) k.setParameter(n, p.data, p.passFlags); if (mi.instancingData?.vertexBuffer) { k.setInstancing(mi.instancingData.vertexBuffer); k.instancingCount = 1; } if (mi.skinInstance) k.skinInstance = mi.skinInstance;
    const L = q.w.map(i => app.scene.layers.getLayerById(i)).filter(Boolean); for (const l of L) l.addMeshInstances([k]); probki.push({ k, L, n: 0, m: mi.mesh }); ile++; };
  const sprzatnij = () => { for (let i = probki.length; i--;) { const p = probki[i]; p.n++; if (!p.k.visibleThisFrame && p.n < 12 || p.n < 2) continue; for (const l of p.L) l.removeMeshInstances([p.k]); p.k.skinInstance = null; p.k.instancingData = null; p.k.destroy(); probki.splice(i, 1); if (!probki.some(q => q.m === p.m)) { const t = kopia.get(p.m); kopia.delete(p.m); if (t) { t.vertexBuffer = null; t.indexBuffer = [null]; } } } };
  const tekstury = m => { for (const n in m.parameters) { const t = m.parameters[n]?.data; if (t instanceof pc.Texture && t._needsUpload && t.getSource?.()) { t.upload(); return true; } } return false; };
  return { get zostalo() { return kol ? kol.length + probki.length : probki.length || -1; }, get ile() { return ile; },
    /** nowa pora albo nowe miejsce: czysc=true, gdy shadery zmieniły się wszystkim */
    start(czysc) { if (czysc) { byly = new Set(); tlo = 0; } W = C = null; kol = null; czek = 3; podglad(); },
    krok(n = 2) { sprzatnij(); if (dev.extParallelShaderCompile) tlo++; if (czek > 0) { if (--czek === 0) { koniec(); if (W) zbierz(); } return; } if (!kol) return; const t0 = performance.now();
      // najpierw zlecenia kompilacji (sterownik robi je w tle), kilka naprzód
      let z = 0; for (const q of kol) { if (z >= n + 6) break; if (q.sh) { z++; continue; } const a = cien(q.mi.material) ? C || W : W; try { q.sh = org.apply(q.mi, a).shader || true; } catch (e) { q.zle = true; console.warn('Rozgrzewka shadera: ' + e.message); } z++; if (performance.now() - t0 > 3) break; }
      for (let i = 0; i < kol.length && n > 0; i++) { const q = kol[i]; if (q.zle) { kol.splice(i--, 1); continue; } if (!q.sh) break; if (q.sh !== true && !q.sh.ready && !q.sh.failed && q.sh.impl?.isLinked && !q.sh.impl.isLinked(dev)) continue; if (tekstury(q.mi.material)) return; kol.splice(i--, 1); try { probka(q); } catch (e) { console.warn('Rozgrzewka: ' + e.message); } n--; }
      if (!kol.length) kol = null; } }; }
