"""Usuwa z siatki miasta tymczasowy, powiększony Narvil na drugim brzegu (prawdziwy stoi w swoim miejscu: sektor_narvil.py), a las, który stał za nim, przesuwa nad wodę.
Użycie: python bez_starego_narvilu.py <web/assets>. Bezpieczny przy ponownym uruchomieniu; po nowym wypaleniu miasta trzeba puścić go jeszcze raz."""
import sys, json, zlib, base64, numpy as np
from pathlib import Path
A = Path(sys.argv[1]); D = json.load(open(A / 'street.json')); S = json.load(open(A / 'street-mesh.json')); raw = np.frombuffer(zlib.decompress(base64.b64decode(S[0])), 'u1').copy(); us = prz = 0
for p in D['parts']:
    if p['mat'] not in ('glow', 'tower', 'sign', 'lisc'): continue
    n = p['quads'] * 4; h, k = p['p']; P = np.empty((n, 3))
    for j in range(3): b = raw[p['off'] + 2 * n * j:p['off'] + 2 * n * (j + 1)].reshape(2, n); P[:, j] = h[j] + (np.cumsum(b[0].astype(int) + (b[1].astype(int) << 8)) & 65535) * k[j]
    Q = P.reshape(-1, 4, 3); c = Q.mean(1); hot = (c[:, 0] > 462) & (c[:, 2] < -110) & (c[:, 2] > -360)
    if p['mat'] in ('glow', 'sign'): wyt, las = hot, np.zeros(len(Q), bool)
    else:      # pnie i liście stoją głębiej, x około 548 i 560; reszta ciemnych ścian to hotel
        rozm = np.ptp(Q, 1).max(1); las = hot & (c[:, 0] > 538) & (c[:, 0] < 578) & ((rozm < 13) if p['mat'] == 'lisc' else (np.ptp(Q[:, :, 0], 1) < 1) & (np.ptp(Q[:, :, 2], 1) < 1)); wyt = hot & ~las if p['mat'] == 'tower' else np.zeros(len(Q), bool); wyt &= c[:, 0] > 462
        if p['mat'] == 'tower': wyt &= ~((np.ptp(Q[:, :, 0], 1) < .8) & (np.ptp(Q[:, :, 2], 1) < .8))
    if not (wyt.any() or las.any()): continue
    us += wyt.sum(); prz += las.sum(); Q = Q.copy(); Q[las, :, 0] -= 55; Q[wyt] = Q[~wyt][0, 0] if (~wyt).any() else Q[0, 0]; P = Q.reshape(-1, 3); lo, hi = P.min(0), P.max(0); kk = np.maximum((hi - lo) / 65535, 1e-9); p['p'] = [[float(f'{v:.9g}') for v in lo], [float(f'{v:.7g}') for v in kk]]
    v = np.clip(np.rint((P - np.array(p['p'][0])) / np.array(p['p'][1])), 0, 65535).astype(int)
    for j in range(3): d = np.diff(v[:, j], prepend=0) & 65535; o = p['off'] + 2 * n * j; raw[o:o + n] = d & 255; raw[o + n:o + 2 * n] = d >> 8
print('usunięte czworokąty', us, 'przesunięte', prz)
if us + prz: S[0] = base64.b64encode(zlib.compress(raw.tobytes(), 9)).decode(); json.dump(S, open(A / 'street-mesh.json', 'w')); json.dump(D, open(A / 'street.json', 'w'), separators=(',', ':'))
