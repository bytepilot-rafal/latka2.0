"""Dźwięki Spływu Narwią z nagrań CC0 (OpenGameArt): pętla rwącej rzeki (nagranie Wisły „Sea and river wave sounds" i „40 CC0 water splash SFX") oraz duże pluski.
Użycie: python splyw_dzwiek.py <web/assets> <katalog z wisla.mp3, lw1..lw3.ogg, sp1, sp5, sp7, sp11.ogg>"""
import sys; from pathlib import Path
_n = (Path(__file__).parent / 'nos_dzwiek.py').read_text(); exec(_n[_n.index('import sys'):_n.index("s = wcz('sniff.wav')")])
L, P, Q = 7.2, .15, .9
def petla(x, L=L):      # zawinięta na zakładkę, z kawałkiem samej siebie przed i po
    n, q = int(L * R), int(Q * R); y = x[:n].copy(); u = np.sin(np.linspace(0, np.pi / 2, q)); y[:q] = y[:q] * u + x[n:n + q] * np.cos(np.linspace(0, np.pi / 2, q)); return y
def dlugi(f, w, s):      # krótkie nagranie wody jako długi szum: kawałki z losowych miejsc na zakładkę
    x = wolniej(wcz(f), w); rr = np.random.default_rng(s); y = np.zeros(int((L + 3) * R)); k = int(1.6 * R); w_ = np.sin(np.linspace(0, np.pi, k)) ** 2
    for i in range(0, len(y) - k, k // 2): j = rr.integers(0, len(x) - k); y[i:i + k] += x[j:j + k] * w_
    return y / np.sqrt((y ** 2).mean())
w = wcz('wisla.mp3'); m = int((L + 1) * R); e = [(np.std([np.sqrt((w[i + j * R:i + (j + 1) * R] ** 2).mean()) for j in range(8)]) / np.sqrt((w[i:i + m] ** 2).mean()), i) for i in range(0, len(w) - m, 4 * R)]; i = min(e)[1]; v = w[i:i + m]; v = v / np.sqrt((v ** 2).mean()); print('Wisła od', i / R, 's')
y = petla(v[:m] * .7 + dlugi('lw2.ogg', .72, 1)[:m] * .8 + dlugi('lw1.ogg', .55, 2)[:m] * .55); p = int(P * R); y = np.concatenate([y[-p:], y, y[:p * 3]]); y = y / np.abs(y).max() * .85
J['rzeka'] = {'v': [base64.b64encode(subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(R), '-ac', '1', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '64k', '-f', 'mp3', '-'], input=y.astype('<f4').tobytes(), capture_output=True).stdout).decode()], 'L': L}
J['chlup'] = {'v': [mp3(wolniej(tnij(wcz(f'{k}.ogg')), q), .85) for k, q in (('sp1', .72), ('sp5', .8), ('sp7', .7), ('sp11', .78))]}
json.dump(J, open(f'{WY}/dzwieki.json', 'w'), separators=(',', ':')); print({k: [len(q) // 1024 for q in J[k]['v']] for k in ('rzeka', 'chlup')}, len(J))
