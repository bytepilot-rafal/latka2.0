"""Odszumia lightmapę i sondy sektora Pogodna (finish_bake.py) i zapisuje je pod nazwami sektora. Użycie: python pogodna_koniec.py <roboczy> <web/assets> [nazwa sektora]"""
import sys, subprocess, tempfile, shutil
from pathlib import Path
from PIL import Image
W, A = Path(sys.argv[1]), Path(sys.argv[2]); N = sys.argv[3] if len(sys.argv) > 3 else 'pogodna'
with tempfile.TemporaryDirectory() as t:
    subprocess.run([sys.executable, str(Path(__file__).parent / 'finish_bake.py'), str(W), t], check=True); T = Path(t)
    Image.open(T / 'lightmap.webp').save(A / f'{N}-lm.webp', quality=91, method=6)
    for a, b in (('env_s', f'{N}-os'), ('env_b', f'{N}-ob')): shutil.copy(T / f'{a}.webp', A / f'{b}.webp')
for f in sorted(A.glob(f'{N}*')): print(f.name, f.stat().st_size // 1024, 'KB')
