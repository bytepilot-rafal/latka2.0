"""Dźwięki Duchów z Narwi z nagrań CC0 (OpenGameArt): głosy duchów, śmiech, zniknięcie i wycie do księżyca.
Użycie: python duchy_dzwiek.py <web/assets> <katalog z gh.wav, gl.wav, gn.ogg, gg.ogg, gb.ogg, how.ogg>"""
import sys; from pathlib import Path
_n = (Path(__file__).parent / 'nos_dzwiek.py').read_text(); exec(_n[_n.index('import sys'):_n.index("s = wcz('sniff.wav')")])
def echo(x, d=.19, k=.42, n=5):      # pogłos znad wody
    y = np.zeros(len(x) + int(R * d * n)); 
    for i in range(n): a = int(R * d * i * (1 + .07 * i)); m = min(len(x), len(y) - a); y[a:a + m] += x[:m] * k ** i
    return y
J['duchG'] = {'v': [mp3(echo(wolniej(tnij(wcz('gh.wav')), w)), .7) for w in (.95, 1.12)]}
J['duchL'] = {'v': [mp3(echo(tnij(wcz('gl.wav'))[:int(R * 2.6)]), .75)]}
J['duchS'] = {'v': [mp3(echo(tnij(wcz(f)), .15, .35, 4), .7) for f in ('gn.ogg', 'gg.ogg')]}
J['duchP'] = {'v': [mp3(echo(tnij(wcz('gb.ogg')), .11, .5, 5), .8)]}
J['wycie'] = {'v': [mp3(echo(wolniej(tnij(wcz('how.ogg')), .50), .26, .45, 6), .9)]}
json.dump(J, open(f'{WY}/dzwieki.json', 'w'), separators=(',', ':')); print({k: [len(q) // 1024 for q in J[k]['v']] for k in ('duchG', 'duchL', 'duchS', 'duchP', 'wycie')}, len(J))
