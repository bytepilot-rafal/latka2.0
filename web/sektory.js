// Sektory poza miastem: Pogodna, Hotel Narvil i Cicha Zatoka. Każdy ma własne światło, teren i zderzenia (pogodna.js); ten plik mówi grze, w którym jest Łatka.
import { pogodna } from './pogodna.js';
/** drogi pokazywane na mapce: wszystkie przejezdne po asfalcie, w skali 1:1 */
export const DROGI = {
  pogodna: [[70, -102], [60, -48], [54, -38], [46, -36], [-36, -50], [-42, -44], [-56, 28], [-64, 34], [-230, 30], [-238, 32], [-242, 40], [-210, 1214], [-236, 1220], [-324, 1252]],
  marina: [[-210, 1180], [-124, 1160], [-80, 1150], [-49, 1147], [-33, 1174], [-9, 1189], [11, 1209], [36, 1262]],
  retmanska: [[189, 218], [180, 441], [182, 497], [160, 728], [166, 767], [186, 819], [190, 843], [169, 904], [159, 1002], [33, 1000], [7, 1010], [-54, 1018], [-172, 1050], [-214, 1055]],
  netto: [[-46, -52], [-80, -56], [-128, -59], [-190, -63], [-243, -66], [-246, -140], [-248, -210], [-251, -262], [-262, -323], [-284, -367], [-304, -399]], pultuska: [[-242, 40], [-243, -66]],
  warszawska: [[-304, -399], [-345, -462], [-392, -537], [-436, -607], [-474, -667], [-520, -738], [-565, -798], [-610, -868], [-655, -943], [-688, -992]],
  wlad: [[-242, 40], [-300, 57], [-347, 70], [-407, 80], [-480, 104], [-560, 129], [-630, 151], [-684, 168]], lotnisko: [[-324, 1252], [-359, 1264], [-393, 1304]],
  narvil: [[177, -261], [131, -417], [121, -445], [92, -549], [89, -592], [84, -643], [52, -782], [-15, -953], [-78, -1336], [-138, -1476], [-139, -1489], [-170, -1542], [-179, -1566], [-189, -1612], [-194, -1627], [-220, -1617], [-231, -1604], [-255, -1619], [-277, -1623], [-308, -1613], [-388, -1586], [-404, -1639], [-414, -1665], [-425, -1700], [-431, -1716]],
  zatoka: [[-210, 1214], [-203, 1424], [-198, 1576], [-193, 1628], [-190, 1711], [-185, 1879], [-180, 1933], [-158, 1968], [-115, 2002], [-73, 2017], [57, 2050], [62, 2030]] };
/** cele na mapce: środek i podpis */
export const CELE = { marina: ['Marina', 20, 1250], retmanska: ['Stanica PZW', 218, 688], odwiert: ['Odwiert', -188, 1250], pogodna: ['Pogodna', -332, 1250], lotnisko: ['Lądowisko', -363, 1520], szkola: ['Budowa szkoły', -60, 1850], wlad: ['U Włada', -647, 122], netto: ['Netto', -290, -258], warszawska: ['Biedronka', -500, -665], dino: ['Dino', -733, -901], narvil: ['Hotel Narvil', -424, -1727], zatoka: ['Cicha Zatoka', 70, 2020] };
/** odcinki, wokół których wolno latać, z promieniem */
export const KORYTARZE = { narvil: [[165, 10, 110, -700, 340], [110, -700, -20, -1350, 340], [-20, -1350, -380, -1740, 330]], zatoka: [[250, 60, 200, 1000, 300], [200, 1000, 90, 1980, 330], [-221, 1100, -190, 1900, 260]] };
const pros = (x0, y0, x1, y1) => ({ pr: [x0, y0, x1, y1], wSekt: (x, z) => x >= x0 && x < x1 && -z >= y0 && -z < y1, blisko: c => c.x > x0 - 430 && c.x < x1 + 430 && -c.z > y0 - 430 && -c.z < y1 + 430, kamera: () => true, usun: () => false,
  kiedy: (x, z, leci, czek, touch) => !touch && czek > 1 || Math.hypot(Math.max(x0 - x, 0, x - x1), Math.max(y0 + z, 0, -z - y1)) < (leci ? 700 : 330) });
/** nakładki: mniejsze sektory w miejscu wyciętym z większego (tools/wytnij.py); [sektory, bez których nie mają sensu] */
const NAK = { odwiert: ['pogodna'], marina: ['zatoka'], retmanska: ['zatoka'], szkola: ['zatoka'], lotnisko: ['pogodna'], wlad: ['pogodna'], netto: [], warszawska: ['netto'] };
const OPIS = {
  marina: { nazwa: 'marina', pomosty: .55, pl: 'Marinę Serock', miejsce: ['Marina Serock', [-36, 1155, .5]], ...pros(-126, 980, 196, 1424), gdzie: (x, z) => -z < 1030 ? 'Retmańska' : x < -45 ? 'Czeska' : x > 34 && x < 112 && -z > 1180 && -z < 1283 ? 'Dawny cmentarz' : x > 95 ? 'Brzeg Narwi' : 'Marina Serock' },
  retmanska: { nazwa: 'retmanska', pomosty: .55, pl: 'Retmańską', miejsce: ['Stanica PZW', [172, 687, 1.55]], ...pros(-126, 308, 290, 980), gdzie: (x, z) => x > 198 && -z > 655 && -z < 710 ? 'Stanica PZW' : x < 120 && -z < 470 ? 'Zdrojowa' : x > 200 ? 'Brzeg Narwi' : 'Retmańska' },
  szkola: { nazwa: 'szkola', pl: 'budowę szkoły', miejsce: ['Budowa szkoły', [-164, 1873.4, 1.606]], ...pros(-172, 1812, 60, 1918), gdzie: () => 'Budowa szkoły' },
  lotnisko: { nazwa: 'lotnisko', pl: 'lądowisko', miejsce: ['Lotnisko', [-393, 1303.5, .349]], ...pros(-640, 1300, -346, 1770), gdzie: (x, z) => -z < 1345 && x < -403 ? 'Pogodna' : 'Lądowisko' },
  wlad: { nazwa: 'wlad', pl: 'sklep U Włada', miejsce: ['U Włada', [-596, 141, 4.328]], ...pros(-700, 34, -250, 214), gdzie: x => x < -590 ? 'U Włada' : 'Nasielska' },
  netto: { nazwa: 'netto', pl: 'Netto', miejsce: ['Netto', [-272, -257.5, 4.712]], ...pros(-430, -400, -126, 4), gdzie: (x, z) => 'Pułtuska' },
  warszawska: { nazwa: 'warszawska', pl: 'Warszawską', miejsce: ['Biedronka', [-489, -677, 5.061]], ...pros(-870, -1000, -270, -400), gdzie: () => 'Warszawska' },
  odwiert: { nazwa: 'odwiert', pl: 'budowę odwiertu', miejsce: ['Odwiert', [-205.6, 1271.4, 1.571]], wSekt: (x, z) => x < -126 && x >= -200 && z <= -1212 && z > -1380, kamera: () => true, blisko: c => Math.abs(c.x + 170) < 420 && Math.abs(-c.z - 1290) < 620,
    kiedy: (x, z, leci, czek, touch) => x < 40 && Math.abs(z) < 1700 || leci || !touch && czek > 2, usun: () => false, gdzie: () => 'Odwiert geotermalny' },
  zatoka: { nazwa: 'zatoka', pomosty: .55, pomaranczowe: true, rzekaDo: 480, pl: 'Cichą Zatokę', miejsce: ['Cicha Zatoka', [61, 2034, 3.107]], wSekt: (x, z) => x < 462 && x >= -260 && (z <= -1424 || z <= -308 && x >= -126) && z > -2170, kamera: c => c.z < -300, blisko: c => c.z < -100,
    kiedy: (x, z, leci) => -z > (leci ? 420 : x > -120 ? 150 : 780), usun: (x, z) => z < -315 && x > -126, gdzie: (x, z) => -z > 1900 ? x < -120 ? 'Rondo Pileckiego' : -z > 2040 && x > 75 ? 'Most na Narwi' : 'Cicha Zatoka' : x < -120 ? 'Pułtuska' : 'Brzeg Narwi' },
  pogodna: { nazwa: 'pogodna', pl: 'Pogodną', miejsce: ['Pogodna', [-324.5, 1252.2, -1.257]], wSekt: (x, z) => x < -126 && x >= -480 && z < -4, kamera: c => c.x < -118, blisko: c => c.x < 130 && Math.abs(c.x + 230) < 480 && -c.z > -260 && -c.z < 1900, mapaDo: -130,
    kiedy: (x, z, leci, czek, touch) => x < 40 && Math.abs(z) < 1500 || leci || !touch && czek > 2, usun: (x, z, w, d) => w <= -129.5 && x >= -560 && -z >= -12 && d(x, z) <= 62, gdzie: (x, z) => -z > 1206 ? x < -353 && -z > 1275 ? 'Wiosenna' : 'Pogodna' : -z < 45 && x > -232 ? '11 Listopada' : 'Pułtuska' },
  narvil: { nazwa: 'narvil', rzekaDo: 480, pl: 'Hotel Narvil', miejsce: ['Hotel Narvil', [-431, -1704, 3.281]], wSekt: (x, z) => z >= 290 && z < 1960 && x >= -600 && x < 462, kamera: c => c.z > 278, blisko: c => c.z > 60,
    kiedy: (x, z, leci) => z > (leci ? 60 : 205), usun: (x, z, w, d) => z > 285, gdzie: (x, z) => z > 1590 && x < -300 ? 'Hotel Narvil' : z > 1600 && x < -190 ? 'Czesława Miłosza' : 'Rybaki' } };
export function sektory(G) {
  const wsp = {}, S = {}, L = [...Object.keys(NAK), 'zatoka', 'pogodna', 'narvil'].map(n => S[n] = pogodna({ ...G, wsp }, { ...OPIS[n], gotowy: n === 'narvil' ? G.otworzPoludnie : n === 'netto' ? G.otworzZachod : n === 'retmanska' ? G.otworzPolnoc : null })), P = S.pogodna, gdzie = (x, z) => { for (const s of L) if (s.wSekt(x, z)) return s; return null; };
  for (const n in NAK) { const s = S[n], sam = s.laduj, R = NAK[n].map(q => S[q]); s.nakladka = true; s.brakuje = () => R.some(q => !q.gotowe); s.pr = OPIS[n].pr; s.laduj = () => Promise.all(R.map(q => q.laduj())).then(sam); }
  const Z = { S, L, leci: false, pilne: false, miejsca: [S.pogodna, S.lotnisko, S.odwiert, S.marina, S.retmanska, S.zatoka, S.szkola, S.wlad, S.netto, S.warszawska, S.narvil].map(s => s.miejsce), sektor: gdzie, zMiejsca: m => L.find(s => s.miejsce === m), get gotowe() { return P.gotowe; }, get CE() { return P.CE; }, get dom_() { return P.dom_; }, get brama() { return P.brama; }, get mats() { return P.mats; }, get lampy() { return P.lampy; }, get samolot() { return P.samolot; }, get postep() { return P.postep; }, laduj: () => P.laduj(), obrys: () => P.obrys(), trojkaty: () => L.map(s => s.trojkaty()), odTrasy: (...a) => P.odTrasy(...a),
    wSekt: (x, z) => gdzie(x, z) !== null, opis: s => OPIS[s.nazwaS].pl, get wczytywany() { return L.find(s => !s.gotowe && s.pilne) || null; } };
  for (const [n, brak] of [['grunt', 0], ['maska', 3], ['naw', 1], ['deski', false], ['stale', true], ['s', 0], ['krzak', 0], ['plot', 0], ['nazwa', '']]) Z[n] = (x, z) => { const s = gdzie(x, z); return s ? s[n](x, z) : brak; };
  Z.bit = (x, z, v) => { const s = gdzie(x, z); return s ? s.bit(x, z, v) : 1; }; Z.rysuj = (...a) => { for (const s of L) s.rysuj(...a); };
  Object.defineProperty(Z, 'dzwiekBramy', { set: f => { P.dzwiekBramy = f; }, get: () => P.dzwiekBramy });
  let nr = 0, akt = null, otw = false; Z.krok = (dt, t, camP, x, z, hd) => { if (!otw && P.gotowe && S.zatoka.gotowe) { otw = true; P.otworz(-216, 1400, -188, 1424); } const a = L.find(s => s.czynny(x, z, camP)) || null; if (a !== akt) { akt?.wlacz(false); a?.wlacz(true); akt = a; }
    for (const s of L) { s.leci = Z.leci; if (s !== P && s.gotowe !== true && !s.pilne && L.some(q => q !== s && q.pilne && !q.gotowe)) continue; if (s.nakladka && s.brakuje() && !s.pilne) continue; s.krok(dt, t, camP, x, z, hd); if (s.gotowe) s.pilne = false; }
    // telefon: miejsce, do którego jest ponad pół kilometra, oddaje pamięć
    if (G.touch && nr++ % 60 === 0) for (const s of [S.narvil, S.zatoka]) if (s.gotowe && !s.trzymaj && !s.wSekt(x, z) && (s === S.narvil ? z < -350 : -z < 100 || x < -126 && -z < 700)) s.zwolnij(); if (G.touch && nr % 60 === 30) for (const s of L) if (s.pr && s.gotowe && !s.trzymaj && !s.wSekt(x, z) && Math.hypot(Math.max(s.pr[0] - x, 0, x - s.pr[2]), Math.max(s.pr[1] + z, 0, -z - s.pr[3])) > 520) s.zwolnij(); };
  /** tekst dla kogoś, kto dojeżdża do miejsca, które jeszcze się wczytuje */
  Z.czekaj = (x, z) => { const s = P.gotowe && !S.odwiert.gotowe && x > -215 && x < -120 && -z > 1200 && -z < 1400 ? S.odwiert : x < -95 && z < -15 && !P.gotowe ? P : z > 225 && !S.narvil.gotowe ? S.narvil : (x < -126 ? -z > 1250 : -z > 250) && !S.zatoka.gotowe ? S.zatoka : L.find(q => q.pr && !q.gotowe && OPIS[q.nazwaS].wSekt(x, z)) || null; if (s) s.pilne = true; return s; };
  return Z; }
