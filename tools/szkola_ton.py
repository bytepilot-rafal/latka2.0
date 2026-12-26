"""Przygasza jasne światło we wnętrzu szkoły (noc), żeby ściany nie były prześwietlone. Uruchomić raz po każdym wypaleniu, przed pogodna_koniec.py.
Użycie: python szkola_ton.py <roboczy>  (oryginał zostaje w lm-org.npy)"""
import sys, shutil, numpy as np
from pathlib import Path
W = Path(sys.argv[1]); o = W / 'lm-org.npy'
if not o.exists() or o.stat().st_mtime < (W / 'lm.npy').stat().st_mtime - 5 and '--nowe' in sys.argv: shutil.copy(W / 'lm.npy', o)
L = np.load(o); g = np.load(W / 'geo.npz'); R, C, N = g['rect'], g['co'], g['n']
c = C.mean(1) + N * .12; pion = 1 if C[:, :, 1].std() < C[:, :, 2].std() else 2      # która oś jest wysokością
h = c[:, pion]; x = c[:, 0]; y = np.abs(c[:, 3 - pion])
POK = [(-138.45, -124.3, 1545.2, 1579.5, 17.8), (-138.45, -131, 1545.2, 1558.2, 17.8), (-124.4, -117.05, 1551, 1561.8, 17.8), (-124.4, -116.6, 1571.5, 1574.9, 17.8), (-116.8, -105.05, 1562.2, 1588.8, 21.7)]
w = np.zeros(len(R), bool)
for a, b, d, e, t in POK: w |= (x > a) & (x < b) & (y > d) & (y < e) & (h > 14.2) & (h < t)
M = np.zeros(L.shape[:2], bool)
for i, j, a, b in R[w]: M[j:j + b, i:i + a] = True
v = L[M].max(1); print('ćwiartek', w.sum(), 'procentyle', np.percentile(v, [5, 25, 50, 75, 95, 99]).round(2))
K, S = .28, .42; q = np.where(v > K, K + (v - K) * S / (1 + (v - K) * .25), v) / np.maximum(v, 1e-6); L[M] *= q[:, None]
print('po', np.percentile(L[M].max(1), [5, 25, 50, 75, 95, 99]).round(2)); np.save(W / 'lm.npy', L)
