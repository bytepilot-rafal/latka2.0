// Kompilacja shaderów na zapas: karta graficzna dostaje je po kilka na klatkę zaraz po wczytaniu miejsca i po zmianie pory, a nie dopiero wtedy, gdy rzecz pierwszy raz wjedzie w kadr (to dawało szarpnięcia).
export function rozgrzej({ pc, app }) {
  const pr = pc.MeshInstance.prototype, org = pr.getShaderInstance; let W = null, C = null, kol = null, byly = new Set(), pod = false, czek = 0, ile = 0;
  const cien = m => /^cien/.test(m?.nazwa || m?.name || '');
  // argumenty prawdziwego rysowania: osobno dla obrazu i dla map cieni
  const podglad = () => { if (pod) return; pod = true; pr.getShaderInstance = function (...a) { if (cien(this.material)) C = a; else W = a; return org.apply(this, a); }; }, koniec = () => { pod = false; pr.getShaderInstance = org; };
  const zbierz = () => { kol = []; for (const r of app.root.findComponents('render')) for (const mi of r.meshInstances || []) { const k = mi.material && mi.material.id + (mi.instancingData ? 'i' : '') + (mi.skinInstance ? 's' : ''); if (!k || byly.has(k)) continue; byly.add(k); kol.push(mi); } };
  return { get zostalo() { return kol ? kol.length : -1; }, get ile() { return ile; },
    /** nowa pora albo nowe miejsce: czysc=true, gdy shadery zmieniły się wszystkim */
    start(czysc) { if (czysc) byly = new Set(); W = C = null; kol = null; czek = 3; podglad(); },
    krok(n = 2) { if (czek > 0) { if (--czek === 0) { koniec(); if (W) zbierz(); } return; } if (!kol) return; while (n-- > 0 && kol.length) { const mi = kol.pop(), a = cien(mi.material) ? C : W; if (!a || !mi.mesh?.vertexBuffer) continue; try { org.apply(mi, a); ile++; } catch (e) { console.warn('Rozgrzewka shadera: ' + e.message); } } if (!kol.length) kol = null; } }; }
