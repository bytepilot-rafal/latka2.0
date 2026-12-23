"""Dzienne niebo gry: czyste niebo z Blendera (rozpraszanie w atmosferze), chmury z niebo.c. Zapisuje niebo.npy (do wypalania) i web/assets/niebo.webp.
Użycie: python niebo.py <roboczy> [szerokość] [pokrycie]"""
import sys, subprocess, numpy as np
from pathlib import Path
from PIL import Image
W_ = Path(sys.argv[1]); W = int(sys.argv[2]) if len(sys.argv) > 2 else 4096; H = W // 4; KR = sys.argv[3] if len(sys.argv) > 3 else '.52'; T = Path(__file__).parent; PRZ = sys.argv[4:6] or ['0', '0']
SL = np.array((.55, -.55, .62)); SL /= np.linalg.norm(SL)      # wschód, północ, góra: słońce od rzeki, przed południem
if not (W_ / f'czyste{W}.npy').exists():
    import bpy, math
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; t = w.node_tree; s = t.nodes.new('ShaderNodeTexSky')
    s.sky_type = 'MULTIPLE_SCATTERING' if 'MULTIPLE_SCATTERING' in [e.identifier for e in s.bl_rna.properties['sky_type'].enum_items] else 'NISHITA'
    s.sun_disc = False; s.sun_elevation = math.asin(SL[2]); s.sun_rotation = math.atan2(SL[0], SL[1]); s.altitude = 80; s.aerosol_density = 1.0; s.air_density = 1.0; s.ozone_density = 1.6
    t.links.new(s.outputs[0], t.nodes['Background'].inputs[0]); t.nodes['Background'].inputs[1].default_value = 1
    c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); sc.collection.objects.link(o); sc.camera = o; o.rotation_euler = (math.pi / 2, 0, 0); c.type = 'PANO'; c.panorama_type = 'EQUIRECTANGULAR'
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 4; sc.cycles.use_denoising = False; sc.render.resolution_x, sc.render.resolution_y = 1024, 512; sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_depth = '32'; sc.render.filepath = str(W_ / 'czyste.exr'); bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(str(W_ / 'czyste.exr')); e = np.empty(1024 * 512 * 4, np.float32); im.pixels.foreach_get(e); e = e.reshape(512, 1024, 4)[256:, :, :3]
    from scipy.ndimage import zoom
    e = np.stack([zoom(np.pad(e[..., k], ((0, 0), (8, 8)), 'wrap'), (H / 256, W / 1024), order=1) for k in range(3)], -1)[:, 8 * W // 1024:8 * W // 1024 + W]; np.save(W_ / f'czyste{W}.npy', e.astype(np.float32))
e = np.load(W_ / f'czyste{W}.npy'); el = (np.arange(H) + .5) / H * np.pi / 2; wg = (np.sin(el) * np.cos(el))[:, None, None]
e = e / ((e * wg).sum((0, 1)) @ (.25, .6, .15) / (wg.sum() * W)) * .62      # średnie światło nieba na poziomej powierzchni
l = (e @ (.25, .6, .15))[..., None]; e = l + (e - l) * 1.06; e = np.minimum(e, 3.2)
e.astype(np.float32).tofile(W_ / 'we.raw'); subprocess.run(['gcc', '-O3', '-march=native', '-ffast-math', '-fopenmp', str(T / 'niebo.c'), '-lm', '-o', str(W_ / 'niebo')], check=True)
subprocess.run([str(W_ / 'niebo'), str(W_ / 'we.raw'), str(W_ / 'wy.raw'), str(W), str(H), *map(str, SL), KR, *PRZ], check=True); q = np.fromfile(W_ / 'wy.raw', np.float32).reshape(H, W, 3); print('niebo L', (q * wg).sum((0, 1)) / (wg.sum() * W), 'max', q.max(), flush=True)
np.save(W_ / 'niebo.npy', q); R = 6.0; b = (np.sqrt(np.clip(q / R, 0, 1)) * 255 + np.random.default_rng(1).random(q.shape) ).clip(0, 255).astype('uint8'); Image.fromarray(b).save(T.parent / 'web/assets/niebo.webp', quality=88, method=6)
def aces(x): x = x * .9; return np.clip((x * (2.51 * x + .03)) / (x * (2.43 * x + .59) + .14), 0, 1)
Image.fromarray((aces(q[::-1]) ** (1 / 2.2) * 255).astype('uint8')).save(W_ / 'niebo.jpg', quality=90)
