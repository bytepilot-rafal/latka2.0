"""Poprawki po zgłoszeniach: łódki, które stały kadłubem na brzegu, wracają na wodę; przy plaży stoi i jeździ mniej aut; na Pogodnej nie ma ruchu i zostają tylko i20 oraz Pacifica. Uruchamiać po przebudowie danych: tools/auta_lodzie.py web/assets"""
import sys, json, math
from pathlib import Path
A = Path(sys.argv[1]); wcz = lambda n: json.load(open(A / n)); zap = lambda n, d: json.dump(d, open(A / n, 'w'), separators=(',', ':'), ensure_ascii=False)
LODZ = ('lodka', 'lodkap', 'zagl'); AUTO = ('hatch', 'kombi', 'suv')
# skąd → dokąd (x, y): najbliższe miejsce, gdzie cały kadłub z zapasem na dryf leży na wodzie i nie styka się z inną łódką
MIASTO = {(309.9, 212.5): (312.4, 212.5), (310, 204.4): (312, 204.4), (302.6, 206.5): (301.91, 206.21), (298, 171): (303, 171), (301, 157): (302.75, 157), (301, 140.4): (303.25, 140.4), (300.4, 146.6): (303.15, 146.6), (299.6, 151.6): (303.1, 151.6)}
ZATOKA = {(103.92, 1969.15): (105.34, 1976.26), (104.74, 1938.83): (105.43, 1937.79), (103.97, 1907.59): (103.97, 1901.84), (103.8, 1917): (106.58, 1921.16), (103.8, 1923.6): (106.74, 1924.19), (103.8, 1930.2): (107.05, 1930.2), (103.8, 1953.3): (107.3, 1953.3), (150, 2001.5): (150, 1996.25), (165, 2002): (165, 1994.5), (178, 2001): (178, 1993.75)}
ZNIKA = [(217.5, 202.7), (220.4, 202.7), (226.1, 202.7), (188.52, 248.47), (188.09, 255.46), (274.6, 119.0), (282.35, 147.2)]      # z dwunastu aut przy plaży zostaje pięć
def przestaw(L, T, iy, zn):
    n = 0
    for o in L:
        if o['t'] not in LODZ: continue
        for (x, y), c in T.items():
            if math.hypot(o['p'][0] - x, zn * o['p'][iy] - y) < .05: o['p'][0], o['p'][iy] = c[0], zn * c[1]; n += 1; break
    return n
S = wcz('street.json'); L = S['zycie']['obiekty']; n = przestaw(L, MIASTO, 1, 1); przed = len(L)
S['zycie']['obiekty'] = [o for o in L if not (o['t'] in AUTO and any(math.hypot(o['p'][0] - x, o['p'][1] - y) < .1 for x, y in ZNIKA))]; print('miasto: łódki', n, 'auta usunięte', przed - len(S['zycie']['obiekty'])); zap('street.json', S)
Z = wcz('zatoka.json'); print('zatoka: łódki', przestaw(Z['obiekty'], ZATOKA, 2, -1)); zap('zatoka.json', Z)
P = wcz('pogodna.json'); przed = len(P['obiekty']); P['obiekty'] = [o for o in P['obiekty'] if not (o['t'] in AUTO and -o['p'][2] > 1190 and o['p'][0] < -215)]; P['brama2'] = dict(a=[-315.504, 1245.780], b=[-317.956, 1246.647]); print('Pogodna: auta usunięte', przed - len(P['obiekty'])); zap('pogodna.json', P)
R = wcz('ruch.json'); przed = len(R['e']); R['e'] = [e for e in R['e'] if e['n'] not in ('Pogodna', 'Wiosenna', 'Słoneczna')]      # całe osiedle bez ruchu: Wiosenna odchodzi tylko od Pogodnej, a Słoneczna to ślepa uliczka tuż za domami
for e in R['e']:
    if e['n'] in ('Brukowa', 'Piaskowa', 'Niska', 'Wąska'): e['m'] = 1      # okolica plaży: najwyżej jedno auto naraz
print('ruch: odcinki usunięte', przed - len(R['e']), 'spokojne', sum(e.get('m', 0) for e in R['e'])); zap('ruch.json', R)
