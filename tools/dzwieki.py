"""Prawdziwe nagrania do gry: tnie, wyrównuje i zapętla próbki CC0 i CC BY ze zbioru ESC-50 (K. J. Piczak, same klipy na licencjach CC0 / CC BY z freesound.org) oraz Wikimedia Commons.
Użycie: python dzwieki.py <katalog wav ESC> <lic.txt ESC> <katalog Commons> <web/assets>. Wynik: dzwieki.json (mp3 w base64) i dzwieki-autorzy.txt.
Pętla jest okresowa: przed początkiem i za końcem ma kawałek siebie, więc przesunięcie kodeka mp3 niczego nie urywa."""
import sys, re, os, json, base64, subprocess, tempfile, wave, numpy as np
ESC, LIC, COM, WY = sys.argv[1:5]; R = 32000; rng = np.random.default_rng(5); UZ = {}
AUT = {}
for l in open(LIC, errors='ignore'):
    m = re.match(r'- \[(\d-\d+-\w)\.ogg\]: clip derived from (.*?) \((http.*?)\) by (.*?) \[(.*?)\]', l)
    if m: AUT[m.group(1)] = m.groups()[1:]
def wcz(n):
    if '/' in n: p = COM + '/' + n[2:]; UZ[n] = 1
    else: p = f'{ESC}/{n}.wav'; UZ[n.rsplit('-', 1)[0]] = 1; assert AUT[n.rsplit('-', 1)[0]][3] in ('CC0', 'CC-BY'), n
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(R), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).astype(float)
def pas(x, lo=None, hi=None):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / R)
    if lo: X *= 1 / (1 + (lo / np.maximum(f, 1)) ** 6)
    if hi: X *= 1 / (1 + (f / hi) ** 6)
    return np.fft.irfft(X, len(x))
def ciecie(n, a, b, wej=.004, wyj=.08, lo=60, hi=None, gl=.9):
    x = pas(wcz(n), lo, hi)[int(a * R):int(b * R)]; t = np.arange(len(x)) / R; x = x * np.minimum(1, t / wej) * np.minimum(1, t[::-1] / wyj); return x * gl / abs(x).max()
def petla(x, a=0, b=None, zs=.4, rms=.13):
    x = x[int(a * R):int(b * R) if b else None]; z = int(zs * R); L = len(x) - z; w = np.linspace(0, 1, z); y = x[:L].copy(); y[:z] = x[:z] * np.sqrt(w) + x[L:L + z] * np.sqrt(1 - w); y *= rms / np.sqrt((y ** 2).mean()); return np.tanh(y / .95) * .95
def okres(x, lo, hi):      # częstość zapłonów: autokorelacja obwiedni
    e = np.abs(x); k = R // 400; e = e[:len(e) // k * k].reshape(-1, k).mean(1); e = e - e.mean(); A = np.correlate(e, e, 'full')[len(e) - 1:]; r = np.arange(int(400 / hi), int(400 / lo)); return 400 / r[np.argmax(A[r])]
def mp3(x):
    with tempfile.TemporaryDirectory() as d:
        w = wave.open(d + '/a.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes()); w.close(); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', d + '/a.wav', '-b:a', '72k', d + '/a.mp3'], check=True); return base64.b64encode(open(d + '/a.mp3', 'rb').read()).decode()
W = {}
def raz(n, *v): W[n] = dict(v=[mp3(x) for x in v]); print(n, len(v), sum(len(q) for q in W[n]['v']) // 1000, 'k')
def pet(n, x, **k): z = int(.15 * R); W[n] = dict(v=[mp3(np.concatenate([x[-z:], x, x[:z]]))], L=len(x) / R, **k); print(n, 'pętla', round(len(x) / R, 2), k, len(W[n]['v'][0]) // 1000, 'k')
raz('klakson', ciecie('4-178402-A-43', .06, .74), ciecie('4-178402-A-43', .80, 2.05), ciecie('2-125520-A-43', 3.74, 4.75), ciecie('3-174840-A-43', 0, 1.5, wyj=.4), ciecie('2-54086-A-43', 1.02, 2.2), ciecie('4-175855-A-43', .15, .95, wyj=.3))
raz('dzwon', ciecie('2-59565-A-46', .98, 2.74, wyj=.5), ciecie('5-219044-A-46', 1.55, 4.95, wyj=1.2, lo=90))
raz('kot', ciecie('2-110010-A-5', 0, .62), ciecie('2-110011-A-5', 0, 1.35), ciecie('5-256452-A-5', 0, 1.1), ciecie('5-177614-A-5', .2, .95))
raz('zaba', ciecie('5-237499-A-4', .55, 2.75, wej=.1, lo=300), ciecie('5-237499-A-4', 3.75, 4.75, wej=.05, lo=300))
raz('plusk', ciecie('3-164594-A-15', .05, .75), ciecie('3-164592-A-15', .03, .7), ciecie('3-160119-A-15', 0, .6))
raz('wrobel', ciecie('3-181132-A-14', .35, .85, lo=1200, wej=.03), ciecie('3-181132-A-14', 1.0, 1.6, lo=1200, wej=.03), ciecie('3-181132-A-14', 4.0, 4.75, lo=1200, wej=.03), ciecie('2-108761-A-14', .02, .66, lo=1500, wej=.03), ciecie('2-108761-A-14', 3.55, 4.5, lo=1500, wej=.05))
raz('stuk', *[ciecie('1-103999-A-30', a, a + .19, lo=80, wyj=.05) for a in (.0, .23, .45, .68)])
for n, f, a, b, lo in [('ptaki', '3-155583-A-14', 0, 5, 900), ('ptaki2', '2-108761-A-14', .7, 5, 1200), ('szpaki', '4-223125-A-14', 0, 5, 900), ('noc', '4-202749-A-13', 0, 5, 1200), ('swierszcz', '2-80844-A-13', 0, 5, 2200), ('molo', '1-39901-A-11', 0, 5, 60), ('brzeg', '1-43760-A-11', 0, 5, 90), ('opony', '3-143929-A-10', 0, 5, 110), ('wiatr', '1-51036-A-16', 0, 5, 60)]: pet(n, petla(pas(wcz(f), lo), a, b, .7, .11))
pet('deszcz', petla(pas(wcz('5-188655-A-10'), 200) * 2 + pas(wcz('1-54958-A-10'), 150) * .35, 0, 4.9, .7, .11))
for n, f, a, b, lo, hi in [('mot0', '2-107228-A-44', .1, 4.9, 5, 12), ('mot1', '3-119455-A-44', 0, 4.9, 8, 40), ('auto', '5-243783-A-44', 0, 4.9, 8, 60), ('auto2', '5-235507-A-44', 0, 4.9, 8, 60)]:
    x = pas(wcz(f), 45); f0 = okres(x, lo, hi); per = R / f0; k = int((4.3 * R) // per); L = int(k * per); y = x[int(a * R):]; z = int(min(per, len(y) - L - 1)); pet(n, petla(y[:L + z], zs=z / R, rms=.17), f0=round(f0, 2))
def grad(probki, ile, sek, roz, lo, hi):      # koło tocząc się trafia raz za razem w krawędź: prawdziwe stuknięcia rozłożone na drodze
    n = int(sek * R); y = np.zeros(n * 2)
    for i in range(ile): p = probki[rng.integers(len(probki))]; j = int((i + rng.normal(0, roz)) / ile * n) % n; y[j:j + len(p)] += p * rng.uniform(.35, 1)
    return pas(y[:n] + y[n:], lo, hi)
kn = [ciecie('1-103999-A-30', a, a + .12, lo=80, wyj=.05) for a in (.0, .23, .45, .68)]; dr = [ciecie('4-198962-A-25', a, a + .22, lo=70, wyj=.1) for a in (.21, .87, 1.65, 2.32, 2.9)]
def rown(y, rms=.13): y = y * rms / np.sqrt((y ** 2).mean()); return np.tanh(y / .9) * .9
pet('bruk', rown(grad(kn, 74, 2.4, .22, 70, 1500)), v0=8); pet('deski', rown(grad(dr + kn, 40, 2.4, .08, 60, 2600)), v0=8)
g = pas(wcz('5-243025-A-25'), 250); g2 = pas(wcz('3-94344-A-25'), 250); n = min(len(g), len(g2)); s = sum(np.roll(g[:n], int(R * q)) * m for q, m in ((0, 1), (.37, .9), (.71, 1), (1.13, .8), (1.9, .9))) * 3 + sum(np.roll(g2[:n], int(R * q)) for q in (0, .29, .83)) * .4; pet('zwir', petla(s, zs=.6), v0=8)
o1, o2 = pas(wcz('4-181563-A-12'), 90), pas(wcz('4-182369-A-12'), 90); n = min(len(o1), len(o2)); pet('ogien', petla(o1[:n] + np.roll(o2[:n], int(R * 1.7)) * .8, 0, 4.9, .7, .13))      # trzask płonącej choinki
# tryby gry: odliczanie, publiczność, fajerwerki, puszka, tykanie, szum poduszkowca i syrena robotów
raz('pik', ciecie('3-148297-A-37', .15, .32, wyj=.03)); raz('brawa', ciecie('5-221567-A-22', 0, 3.8, wej=.05, wyj=1.6), ciecie('5-221568-A-22', 0, 3.4, wej=.05, wyj=1.4))
raz('fajerwerk', ciecie('2-117615-C-48', 3.32, 3.95, wyj=.3), ciecie('2-117615-B-48', .28, .60, wyj=.2), ciecie('1-115545-B-48', .18, 1.3, wyj=.6))
raz('puszka', ciecie('1-69165-A-34', .68, 1.0), ciecie('1-43764-A-34', .58, .75), ciecie('3-147343-A-34', 0, .14), ciecie('3-147343-A-34', .52, .70)); raz('tik', ciecie('4-181035-A-38', .09, .27), ciecie('4-181035-A-38', 1.18, 1.34))
pet('hum', petla(pas(wcz('1-60460-A-36'), 120, 5200), 0, 4.9, .6, .12)); pet('syrena', petla(pas(wcz('5-117122-A-42'), 200), 1.4, 4.9, .5, .12))
json.dump(W, open(WY + '/dzwieki.json', 'w')); T = ['Nagrania użyte w grze (skrócone, wyrównane i zapętlone). Klipy pochodzą ze zbioru ESC-50 (Karol J. Piczak), oryginały z freesound.org.', '']
for n in sorted(UZ): a = AUT[n]; T.append(f'„{a[0]}", {a[2]}, {a[1]}, licencja {"CC0" if a[3] == "CC0" else "CC BY 3.0"}')
open(WY + '/dzwieki-autorzy.txt', 'w').write('\n'.join(T) + '\n'); print(os.path.getsize(WY + '/dzwieki.json') // 1000, 'kB')
