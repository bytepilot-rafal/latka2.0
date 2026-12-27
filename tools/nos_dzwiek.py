"""Dźwięki trybu Nocny Nos z nagrań CC0 (OpenGameArt): dokłada je do web/assets/dzwieki.json, nie ruszając pozostałych.
Użycie: python nos_dzwiek.py <web/assets> <katalog z sniff.wav, k1..k3.ogg, sand.ogg, bl.wav, clear.ogg>"""
import sys, json, base64, subprocess, numpy as np
R = 44100; WY, Z = sys.argv[1:3]; J = json.load(open(f'{WY}/dzwieki.json'))
def wcz(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{Z}/{f}', '-ac', '1', '-ar', str(R), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).astype(float)
def tnij(x, p=.02): m = np.abs(x); i = np.where(m > m.max() * p)[0]; return x[max(0, i[0] - 200):i[-1] + 900]
def mp3(x, sz=.7, br='64k'):
    x = x / np.abs(x).max() * sz; n = min(len(x) // 6, 1300); x[:200] *= np.linspace(0, 1, 200); x[-n:] *= np.linspace(1, 0, n)
    return base64.b64encode(subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(R), '-ac', '1', '-i', '-', '-c:a', 'libmp3lame', '-b:a', br, '-f', 'mp3', '-'], input=x.astype('<f4').tobytes(), capture_output=True).stdout).decode()
def wolniej(x, w): return np.interp(np.arange(0, len(x) - 1, w), np.arange(len(x)), x)
s = wcz('sniff.wav'); o = np.sqrt(np.convolve(s ** 2, np.ones(882) / 882, 'same')); print('pociągnięcie:', [round(float(o[i]), 3) for i in range(0, len(o), len(o) // 24)])
s = tnij(s, .06); ps = lambda *w: np.concatenate([np.concatenate([wolniej(s, q)[:int(R * d)] * np.r_[np.ones(max(1, min(len(wolniej(s, q)), int(R * d)) - 900)), np.linspace(1, 0, min(900, min(len(wolniej(s, q)), int(R * d)) - 1))][:min(len(wolniej(s, q)), int(R * d))], np.zeros(int(R * p))]) for q, d, p in w])
# pies węszy krótkimi, szybkimi wdechami, wyższymi niż człowiek; na końcu jeden dłuższy
J['wachanie'] = {'v': [mp3(ps((1.55, .17, .05), (1.7, .15, .06), (1.6, .16, .05), (1.4, .30, .0))), mp3(ps((1.65, .15, .06), (1.5, .17, .07), (1.75, .14, .0))), mp3(ps((1.45, .20, .08), (1.6, .16, .05), (1.7, .15, .05), (1.55, .17, .06), (1.35, .34, .0)))]}
J['klucze'] = {'v': [mp3(tnij(wcz(f'k{i}.ogg'))) for i in (1, 2, 3)]}
g = tnij(wcz('sand.ogg'), .03); J['kopanie'] = {'v': [mp3(wolniej(g, w), .8) for w in (.92, 1.05, 1.2)]}
b = tnij(wcz('bl.wav'), .04); J['szelest'] = {'v': [mp3(b[:int(R * .9)], .6)]}
J['sprawa'] = {'v': [mp3(wcz('clear.ogg'), .75, '96k')]}
json.dump(J, open(f'{WY}/dzwieki.json', 'w'), separators=(',', ':')); print({k: [len(q) // 1024 for q in J[k]['v']] for k in ('wachanie', 'klucze', 'kopanie', 'szelest', 'sprawa')})
