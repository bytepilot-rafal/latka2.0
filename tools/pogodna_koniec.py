"""Odszumia lightmapę i sondy sektora Pogodna (finish_bake.py) i zapisuje je pod nazwami sektora. Użycie: python pogodna_koniec.py <roboczy> <web/assets>"""
import sys, subprocess, tempfile, shutil
from pathlib import Path
from PIL import Image
W, A = Path(sys.argv[1]), Path(sys.argv[2])
with tempfile.TemporaryDirectory() as t:
    subprocess.run([sys.executable, str(Path(__file__).parent / 'finish_bake.py'), str(W), t], check=True); T = Path(t)
    Image.open(T / 'lightmap.webp').save(A / 'pogodna-lm.webp', quality=91, method=6)
    for a, b in (('env_s', 'pogodna-os'), ('env_b', 'pogodna-ob')): shutil.copy(T / f'{a}.webp', A / f'{b}.webp')
for f in sorted(A.glob('pogodna*')): print(f.name, f.stat().st_size // 1024, 'KB')
