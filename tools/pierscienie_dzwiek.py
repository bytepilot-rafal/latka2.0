"""Dźwięki Pierścieni nad Narwią z nagrań CC0 (OpenGameArt): dzwonek bramki, świst przelotu i pękający słup. Dokłada je do web/assets/dzwieki.json.
Użycie: python pierscienie_dzwiek.py <web/assets> <katalog z pbell.wav, whoosh.wav, whoosh2.wav, windw.ogg, pop.ogg, st1.wav, st2.wav>"""
import sys; from pathlib import Path
_n = (Path(__file__).parent / 'nos_dzwiek.py').read_text(); exec(_n[_n.index('import sys'):_n.index("s = wcz('sniff.wav')")])
def razem(*w):
    n = max(int(o * R) + len(x) for x, o, _ in w); y = np.zeros(n)
    for x, o, g in w: i = int(o * R); y[i:i + len(x)] += x / np.abs(x).max() * g
    return y
okno = lambda x, a, b: x * np.minimum(1, np.minimum(np.arange(len(x)) / (a * R), np.arange(len(x))[::-1] / (b * R)))
J['pierscien'] = {'v': [mp3(tnij(wcz('pbell.wav'), .01), .7, '96k')]}
w = wcz('windw.ogg'); J['swist'] = {'v': [mp3(razem((wolniej(tnij(wcz(f)), .55), .10, 1), (okno(w[int(p * R):int((p + 1.1) * R)], .35, .6), 0, .75)), .8) for f, p in (('whoosh.wav', .6), ('whoosh2.wav', 2.4))]}
J['pek'] = {'v': [mp3(razem((wolniej(tnij(wcz('pop.ogg')), .45), 0, 1), (okno(tnij(wcz(f))[:int(1.5 * R)], .01, 1.1), .03, .6)), .85) for f in ('st1.wav', 'st2.wav')]}
json.dump(J, open(f'{WY}/dzwieki.json', 'w'), separators=(',', ':')); print({k: [len(q) // 1024 for q in J[k]['v']] for k in ('pierscien', 'swist', 'pek')}, len(J))
