// Zamawianie siatek u osobnego wątku (siatka_w.js). Bez niego to samo liczy się na miejscu.
import { pobierzSiatke, czesc } from './siatka_w.js';
let W = null, nr = 0, zle = false, idS = 0; const czeka = new Map();
function watek() { if (W || zle) return W; try { W = new Worker(new URL('./siatka_w.js', import.meta.url), { type: 'module' }); W.onmessage = ({ data: q }) => { const c = czeka.get(q.nr); if (!c) return; czeka.delete(q.nr); q.zle ? c[1](Error(q.zle)) : c[0](q.ok); };
  W.onerror = e => { e.preventDefault?.(); zle = true; W = null; for (const c of czeka.values()) c[1](Error('brak osobnego wątku')); czeka.clear(); }; } catch { zle = true; W = null; } return W; }
const zapytaj = q => new Promise((ok, nie) => { const w = watek(); if (!w) return nie(Error('brak osobnego wątku')); q.nr = ++nr; czeka.set(nr, [ok, nie]); w.postMessage(q); });
/** daje obiekt z czesc(p, dziel) i koniec(); wynik czesc: { d: [6 tablic], n, g, m, gora } */
export async function siatka(url) { const s = ++idS, adres = new URL(url, document.baseURI).href;
  try { await zapytaj({ url: adres, s }); return { osobno: true, czesc: (p, dziel) => zapytaj({ s, dziel, p: { quads: p.quads, off: p.off, p: p.p, u: p.u, l: p.l, r: p.r } }), koniec: () => W?.postMessage({ koniec: true, s }) }; }
  catch (e) { if (!zle) throw e; let raw = await pobierzSiatke(adres); return { osobno: false, czesc: async (p, dziel) => czesc(raw, p, dziel), koniec: () => { raw = null; } }; } }
