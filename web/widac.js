// Czy na ekranie widać choć kawałek tafli? Karta graficzna sama liczy piksele, które przeszły test głębi, więc rzeka zasłonięta domami nie kosztuje osobnego obrazu odbicia.
export function widac({ pc, app, dev, kam, drugaKam, czy, pamiec = 24 }) {
  const gl = dev.gl, ma = !!gl?.createQuery, wolne = [], lec = []; let k = 0, ost = 0, glowna = false, traf = false; if (!ma) return { krok() {}, get jest() { return true; } };
  const MP = pc.MeshInstance.prototype, sp = MP.setParameters, rys = dev.draw;
  app.scene.on('prerender', c => { glowna = c === kam || !!drugaKam && c === drugaKam(); }); app.scene.on('postrender', () => { glowna = false; });
  MP.setParameters = function (a, b) { traf = glowna && czy(this.material); return sp.call(this, a, b); };
  dev.draw = function (...a) { if (!traf || lec.length > 60) return rys.apply(this, a); traf = false; const q = wolne.pop() || gl.createQuery(); gl.beginQuery(gl.ANY_SAMPLES_PASSED_CONSERVATIVE, q); const r = rys.apply(this, a); gl.endQuery(gl.ANY_SAMPLES_PASSED_CONSERVATIVE); lec.push(q); return r; };
  dev.on('devicerestored', () => { lec.length = wolne.length = 0; ost = k; });
  return { /** raz na klatkę; wynik przychodzi klatkę lub dwie później, a odbicie gaśnie dopiero po chwili bez wody */ krok() { k++; while (lec.length && gl.getQueryParameter(lec[0], gl.QUERY_RESULT_AVAILABLE)) { const q = lec.shift(); if (gl.getQueryParameter(q, gl.QUERY_RESULT)) ost = k; wolne.push(q); } },
    /** skok w inne miejsce: nie czekaj na wynik */ skok() { ost = k; }, get jest() { return k - ost < pamiec; }, get stan() { return [k, ost, lec.length, wolne.length]; } }; }
