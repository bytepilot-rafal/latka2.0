// Rzeczy mniejsze od paru pikseli nie są rysowane: śmietnik widziany z pół kilometra kosztuje tyle samo co widziany z bliska. Światła, szyldy i woda zostają zawsze.
const ZOSTAJE = /glow|sign|obraz|water|niebo|sky|cien/i;
export function drobne({ pc, app, touch, wOdbiciu }) {
  const pr = pc.MeshInstance.prototype, znane = new WeakMap(); let ost = null, X = 0, Y = 0, Z = 0, prog = 0, on = true;
  const pomin = m => { let v = znane.get(m); if (v === undefined) znane.set(m, v = ZOSTAJE.test(m.nazwa || m.name || '')); return v; };
  app.scene.on('precull', () => { ost = null; });
  pr._isVisible = function (c) { if (!this.visible) return false; if (this.isVisibleFunc) return this.isVisibleFunc(c); const a = this.aabb;
    if (c !== ost) { ost = c; prog = 0; if (on && c.projection === 0 && c.node) { const p = c.node.getPosition(); X = p.x; Y = p.y; Z = p.z; prog = wOdbiciu(c) ? .010 : c.node.name === 'lustro' ? .009 : touch ? .0032 : .0019; prog *= prog; } }
    if (prog > 0 && this.material) { const h = a.halfExtents, s = a.center, dx = s.x - X, dy = s.y - Y, dz = s.z - Z; if (h.x * h.x + h.y * h.y + h.z * h.z < prog * (dx * dx + dy * dy + dz * dz) && !pomin(this.material)) return false; }
    return c.frustum.containsAabb(a); };
  return { set on(v) { on = v; }, get on() { return on; } }; }
