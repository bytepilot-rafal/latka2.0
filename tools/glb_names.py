"""Przywraca nazwy materiałów w plikach .glb dla Unreala, dopasowując je po liczbie trójkątów. Użycie: python glb_names.py <web/assets> <unreal/Zrodla>"""
import sys, json, struct
from pathlib import Path
A, U = Path(sys.argv[1]), Path(sys.argv[2])
want = {'ulica': {p['mat']: p['quads'] * 2 for p in json.load(open(A / 'street.json'))['parts']}, 'latka': {}}
for p in json.load(open(A / 'rider.json'))['parts']: want['latka']['r_' + p['mat']] = want['latka'].get('r_' + p['mat'], 0) + p['idx'] // 3
for n, w in want.items():
    f = U / f'{n}.glb'; b = f.read_bytes(); L = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + L]); rest = b[20 + L:]; by = {v: k for k, v in w.items()}; assert len(by) == len(w)
    prims = j['meshes'][0]['primitives']; names = [by[j['accessors'][p['indices']]['count'] // 3] for p in prims]; assert sorted(names) == sorted(w), names
    j['materials'] = [dict(name=k, pbrMetallicRoughness={}) for k in names]
    for i, p in enumerate(prims): p['material'] = i
    d = json.dumps(j, separators=(',', ':')).encode(); d += b' ' * (-len(d) % 4); body = struct.pack('<I4s', len(d), b'JSON') + d + rest; f.write_bytes(struct.pack('<4sII', b'glTF', 2, 12 + len(body)) + body); print(n, names)
