"""Prawdziwe szczekanie: krótkie próbki z nagrań CC0 (domena publiczna), wybranych ze zbioru ESC-10 (Karol J. Piczak). Użycie: python szczek.py <katalog z wav> <web/assets>
4-191687: "Dog Barks", UnderlinedDesigns (freesound 191687); 3-180977: "Barking Dog", Suprasummun (180977); 3-170015: "one bark of a poodle dog", fabiopx (170015)."""
import sys, io, json, base64, wave, numpy as np
CIE = [('l', '4-191687-A', .29, .60), ('l', '4-191687-A', 1.78, 2.08), ('l', '4-191687-A', 2.87, 3.18), ('m', '3-180977-A', .41, .70), ('m', '3-180977-A', 1.07, 1.38), ('m', '3-170015-A', 1.22, 1.52)]; o = {'l': [], 'm': []}
for g, n, a, b in CIE:
    w = wave.open(f'{sys.argv[1]}/{n}-0.wav'); r = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), '<i2').astype(float)[int(a * r):int(b * r)] / 32768; x = x[:len(x) // 2 * 2].reshape(-1, 2).mean(1); r //= 2
    k = np.minimum(1, np.arange(len(x)) / (.004 * r)) * np.minimum(1, np.arange(len(x))[::-1] / (.07 * r)); x = x * k; x *= .92 / abs(x).max(); f = io.BytesIO(); v = wave.open(f, 'wb'); v.setnchannels(1); v.setsampwidth(2); v.setframerate(r); v.writeframes((x * 32767).astype('<i2').tobytes()); v.close(); o[g].append(base64.b64encode(f.getvalue()).decode())
json.dump(o, open(sys.argv[2] + '/szczek.json', 'w'))
