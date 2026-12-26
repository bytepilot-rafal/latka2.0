"""Stąpnięcia łap: pojedyncze kroki wycięte z nagrań CC0 ze zbioru ESC-50 (te same, które wymienia dzwieki-autorzy.txt), lżejsze i krótsze niż ludzki but.
Użycie: python lapy.py <katalog wav ESC> <web/assets>. Dopisuje do dzwieki.json klipy lapT (twarde), lapZ (żwir, ziemia), lapD (deski)."""
import sys, json, base64, subprocess, tempfile, wave, numpy as np
ESC, WY = sys.argv[1:3]; R = 32000
def wcz(n): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{ESC}/{n}.wav', '-ac', '1', '-ar', str(R), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).astype(float)
def pas(x, lo, hi): X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / R); return np.fft.irfft(X / (1 + (lo / np.maximum(f, 1)) ** 6) / (1 + (f / hi) ** 6), len(x))
def mp3(x):
    with tempfile.TemporaryDirectory() as d:
        w = wave.open(d + '/a.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes()); w.close(); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', d + '/a.wav', '-b:a', '64k', d + '/a.mp3'], check=True); return base64.b64encode(open(d + '/a.mp3', 'rb').read()).decode()
def kroki(n, ile, dl, lo, hi, tempo):
    x = pas(wcz(n), lo, hi); e = np.convolve(np.abs(x), np.ones(320) / 320, 'same'); W = []; m = e.copy()
    while len(W) < ile:      # najgłośniejsze, osobno stojące kroki
        i = int(m.argmax()); assert m[i] > 0, n
        m[max(0, i - R // 4):i + R // 4] = 0
        a = max(0, i - int(.030 * R)); j = a + int(np.argmax(e[a:i + 1] > e[i] * .18)) - 60; q = x[max(0, j):j + int(dl * tempo * R)]
        if len(q) < dl * tempo * R * .9: continue
        q = np.interp(np.arange(0, len(q) - 1, tempo), np.arange(len(q)), q); t = np.arange(len(q)) / R; q = q * np.minimum(1, t / .002) * np.exp(-t / dl * 2.2) * np.minimum(1, t[::-1] / .03); W.append(mp3(np.concatenate([q * .8 / abs(q).max(), np.zeros(R // 50)])))
    return W
P = WY + '/dzwieki.json'; J = json.load(open(P))
J['lapT'] = dict(v=kroki('1-155858-A-25', 4, .085, 420, 9000, 1.35)); J['lapZ'] = dict(v=kroki('4-117627-A-25', 4, .13, 500, 8000, 1.15) + kroki('3-94344-A-25', 2, .13, 500, 8000, 1.15)); J['lapD'] = dict(v=kroki('4-198962-A-25', 4, .11, 160, 6000, 1.25))
json.dump(J, open(P, 'w'), separators=(',', ':')); print({k: [len(q) // 1000 for q in J[k]['v']] for k in ('lapT', 'lapZ', 'lapD')})
