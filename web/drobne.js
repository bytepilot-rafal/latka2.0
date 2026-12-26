// Rzeczy mniejsze od paru pikseli nie są rysowane: śmietnik widziany z pół kilometra kosztuje tyle samo co widziany z bliska. Światła, szyldy i woda zostają zawsze.
const ZOSTAJE = /glow|sign|obraz|water|niebo|sky|cien/i;
export function drobne({ pc, app, touch, wOdbiciu }) {
  const pr = pc.MeshInstance.prototype, znane = new WeakMap(); let ost = null, X = 0, Y = 0, Z = 0, prog = 0, cienB = 0, dal = 0, bl = 0, tafla = 0, on = true;
  const pomin = m => { let v = znane.get(m); if (v === undefined) znane.set(m, v = ZOSTAJE.test(m.nazwa || m.name || '')); return v; };
  app.scene.on('precull', () => { ost = null; });
  pr._isVisible = function (c) { if (!this.visible) return false; if (this.isVisibleFunc) return this.isVisibleFunc(c); const a = this.aabb;
    if (c !== ost) { ost = c; prog = 0; dal = bl = 0; cienB = on && c.node?.name === 'slB' ? .45 : 0; if (on && c.projection === 0 && c.node) { const p = c.node.getPosition(); X = p.x; Y = p.y; Z = p.z; prog = wOdbiciu(c) ? .028 : c.node.name === 'lustro' ? .009 : c.node.name === 'lustroSzyby' ? .016 : touch ? .0032 : .0019; prog *= prog; if (c.node.name === 'lustro' && tafla > 0) { bl = tafla; prog = Math.max(prog, tafla > 120 ? .004 : 0); } dal = wOdbiciu(c) ? 200 : c.node.name === 'lustroSzyby' ? 150 : 0; } }
    if (cienB && a.halfExtents.lengthSq() < cienB * cienB) return false;      // dalszy cień: jeden piksel mapy to 17 cm
    if (prog > 0 && this.material) { const h = a.halfExtents, s = a.center, dx = s.x - X, dy = s.y - Y, dz = s.z - Z, r2 = h.x * h.x + h.y * h.y + h.z * h.z, d2 = dx * dx + dy * dy + dz * dz; if ((r2 < prog * d2 || dal && d2 > (dal + Math.sqrt(r2)) ** 2) && !pomin(this.material)) return false; }
    if (bl && this.material) { const h = a.halfExtents, s = a.center; if (Math.hypot(s.x - X, s.z - Z) + Math.hypot(h.x, h.z) < bl && !/water|niebo|sky/.test(this.material.nazwa || this.material.name || '')) return false; }      // promień odbity od dalekiej wody biegnie od kamery, więc bliższe rzeczy nie mają w niej odbicia
    return c.frustum.containsAabb(a); };
  return { /** odległość pozioma od najbliższej widocznej wody, 0 = nieznana */ set tafla(v) { tafla = v; }, get tafla() { return tafla; }, set on(v) { on = v; }, get on() { return on; } }; }
