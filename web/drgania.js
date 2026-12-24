// Wibracje telefonu: na Androidzie zwykły wibrator, na iPhonie stuknięcia silniczka haptycznego (przełącznik systemowy klikany z kodu, iOS 18 i nowszy).
// Siła 0..1. Lekka przeszkoda to jedno krótkie stuknięcie, ciężka to gęsta seria.
export function drgania(touch) {
  const wib = touch && typeof navigator.vibrate === 'function', ios = touch && !wib && /iPhone|iPad|Macintosh/.test(navigator.userAgent); let lab = null; const kol = []; let od = 0, zaj = 0, cisza = 0;
  if (ios) { lab = document.createElement('label'); const p = document.createElement('input'); p.type = 'checkbox'; p.setAttribute('switch', ''); p.tabIndex = -1; lab.setAttribute('aria-hidden', 'true'); lab.style.cssText = 'position:fixed;left:-99px;top:-99px;opacity:0;pointer-events:none'; lab.append(p); document.body.append(lab); }
  const stuk = () => { D.n++; if (lab) lab.click(); }, buzz = ms => { D.n++; try { navigator.vibrate(ms); } catch {} }, zegar = () => performance.now() / 1000;
  const D = { n: 0, wl: true, sila: 0, dziala: wib || ios, ost: 0,
    /** pojedyncze zdarzenie: uderzenie, krawężnik, lądowanie */
    puls(s) { if (!D.wl || s < .05) return; s = Math.min(1, s); D.ost = s; const T = zegar(); if (T < zaj && s <= cisza) return; cisza = s; if (wib) { const ms = Math.round(9 + 95 * s * s); zaj = T + ms / 1000 + .03; buzz(s > .72 ? [ms, 28, Math.round(ms * .6)] : ms); } else if (ios) { const n = 1 + Math.round(5 * s * s); kol.length = 0; for (let i = 0; i < n; i++) kol.push(T + i * .034); zaj = T + n * .034 + .03; } else zaj = T + .08; },
    /** ciągłe: krzaki, piach, bruk; im cięższa przeszkoda, tym gęściej i mocniej */
    krok(dt, s) { D.sila = s; const T = zegar(); while (kol.length && kol[0] <= T) { kol.shift(); stuk(); } if (!D.wl || !D.dziala || s < .04) { od = 0; return; } if (T < zaj) return; od -= dt; if (od > 0) return; s = Math.min(1, s); od = .30 - .235 * Math.sqrt(s); od *= .75 + Math.random() * .5; if (wib) buzz(Math.round(4 + 34 * s)); else if (ios) stuk(); },
    stop() { kol.length = 0; od = 0; if (wib) try { navigator.vibrate(0); } catch {} } };
  return D; }
