// Odczyt siatek miejsc poza wątkiem gry: pobranie, rozpakowanie i rozkodowanie części dzieją się tutaj, a gra dostaje gotowe tablice. Te same funkcje działają też wprost, gdy przeglądarka nie pozwala na osobny wątek.
import { podziel } from './plotki.js';
export async function rozpakuj(s) { const a = atob(s), u = new Uint8Array(a.length); for (let i = 0; i < u.length; i++) u[i] = a.charCodeAt(i); return new Uint8Array(await new Response(new Blob([u]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer()); }
export async function pobierzSiatke(url) { const r = await fetch(url); if (!r.ok) throw Error(url.split('/').pop() + ' ' + r.status); return rozpakuj((await r.json())[0]); }
const LICZ = [3, 2, 2, 3, 3, 4];
/** jedna część: [położenie, uv, uv światła, parametry, normalne, kolor], n wierzchołków i (dla płotów) bezpieczne wierzchołki po podziale */
export function czesc(raw, p, dziel) {
  const n = p.quads * 4; let k = p.off; const u16 = (h, c) => { const a = new Float32Array(n * c); for (let j = 0; j < c; j++) { let v = 0; for (let i = 0; i < n; i++) { v = (v + raw[k + i] + (raw[k + n + i] << 8)) & 65535; a[i * c + j] = h[0][j] + v * h[1][j]; } k += 2 * n; } return a; };
  const pos = u16(p.p, 3), u0 = u16(p.u, 2), u1 = u16(p.l, 2), ar = u16(p.r, 3), nr = new Float32Array(n * 3), col = new Uint8Array(n * 4); for (let j = 0; j < 3; j++, k += n) for (let i = 0; i < n; i++) nr[i * 3 + j] = (raw[k + i] << 24 >> 24) / 127; for (let j = 0; j < 4; j++, k += n) for (let i = 0; i < n; i++) col[i * 4 + j] = raw[k + i];
  const d = [pos, u0, u1, ar, nr, col]; return dziel ? { d, n, ...plot(d, n) } : { d, n }; }
/** płot: górne krawędzie (dla kotów i ptaków) oraz siatka gęsta na tyle, żeby się gięła */
export function plot(d, n) { const pos = d[0], gora = []; for (let i = 0; i < n; i += 4) { const V = [0, 1, 2, 3].map(k => [pos[(i + k) * 3], pos[(i + k) * 3 + 1], pos[(i + k) * 3 + 2]]).sort((a, b) => b[1] - a[1]), l = Math.hypot(V[0][0] - V[1][0], V[0][2] - V[1][2]); if (l > 1.6 && V[0][1] - V[1][1] < .15 && V[1][1] - V[2][1] > .4) gora.push([(V[0][0] + V[1][0]) / 2, (V[0][2] + V[1][2]) / 2, V[1][1], Math.atan2(V[1][0] - V[0][0], -(V[1][2] - V[0][2])), l / 2 - .3]); }
  const [m, w] = podziel(d.map((a, i) => [a, LICZ[i]]), n); return { gora, g: w.map((a, i) => i === 5 ? new Uint8Array(a) : new Float32Array(a)), m }; }
if (typeof WorkerGlobalScope !== 'undefined' && self instanceof WorkerGlobalScope) { const R = new Map();
  self.onmessage = async ({ data: q }) => { try {
    if (q.url) { const r = await pobierzSiatke(q.url); R.set(q.s, r); self.postMessage({ nr: q.nr, ok: r.length }); return; }
    if (q.koniec) { R.delete(q.s); return; }
    const o = czesc(R.get(q.s), q.p, q.dziel); self.postMessage({ nr: q.nr, ok: o }, [...o.d, ...(o.g || [])].map(a => a.buffer));
  } catch (e) { self.postMessage({ nr: q.nr, zle: String(e.message || e) }); } }; }
