"""Pictures of the bundles for the shop: the tail with skin, emblem and trail, 2 x 2 cells of 512 x 256 without a background.
python3 sets.py <out dir> <folder with tex_emblem_*.png and fx_*.png>  ->  sets.png   (the order is the Cell of set_* in ShopCatalog)"""
import sys, json, subprocess, pathlib
import numpy as np
from PIL import Image
OUT, TEX = sys.argv[1:3]; HERE = pathlib.Path(__file__).resolve().parent
SETS = [('crimson', 'phoenix', 'fff3b0 ff9a1f e02a10', None, 0), ('arctic', 'falcon', 'ffffff a9e4ff 5bb6ee', 'fx_flake', 13),
        ('neon', 'dragon', 'ffd9ff b065ff 5a2bd0', 'fx_star', 13), ('tiger', 'crown', 'fff8d0 ffd04a d08a10', 'fx_star', 13)]
VIEW = dict(cam=[38, -24, 18], look=[0, -11.5, 1.6], lens=60, gear=0, scene='studio', clear=1, size=[1024, 512], samples=32, exp=0, sunrot=[42, 14, 60], where=OUT + '/where.json')
W, H = 1024, 512


def trail(X, Y, colors, seed):
    """soft balls from the nozzle to the left edge, wider and fainter on the way"""
    r = np.random.default_rng(seed); c = [np.array([int(q[i:i + 2], 16) for i in (0, 2, 4)], float) for q in colors.split()]
    rgb, al = np.zeros((H, W, 3)), np.zeros((H, W)); yy, xx = np.mgrid[:H, :W]
    for t in np.sort(r.random(260))[::-1]:
        wide = 20 + 58 * t**.8; R = wide * (.5 + .5 * r.random()); x = X * (1 - t) - 24 * t; y = Y + 44 * t * t + 20 * t + (r.random() - .5) * wide * .7
        col = c[0] + (c[1] - c[0]) * t / .35 if t < .35 else c[1] + (c[2] - c[1]) * (t - .35) / .65
        a = np.clip(1 - np.hypot(xx - x, yy - y) / R, 0, 1) * .38 * (1 - .5 * t)
        rgb = rgb * (1 - a[..., None]) + col * a[..., None]; al = al + a * (1 - al)
    return Image.fromarray(np.dstack([np.clip(rgb / np.maximum(al, 1e-4)[..., None], 0, 255), al * 255]).astype('uint8'), 'RGBA')


sheet = Image.new('RGBA', (1024, 512))
for i, (skin, emblem, colors, bit, many) in enumerate(SETS):
    pic = f'{OUT}/set_{skin}.png'
    subprocess.run([sys.executable, str(HERE / 'render.py'), OUT, pic, json.dumps(VIEW | {'skin': skin, 'emblem': f'{TEX}/tex_emblem_{emblem}.png'})], check=True, stdout=subprocess.DEVNULL)
    near, far = json.load(open(VIEW['where'])); cell = Image.new('RGBA', (W, H)); r = np.random.default_rng(5 + i)
    cell.alpha_composite(trail(far[0] * W, far[1] * H, colors, 1)); cell.alpha_composite(Image.open(pic).convert('RGBA')); cell.alpha_composite(trail(near[0] * W, near[1] * H, colors, 2))
    for _ in range(many):
        t = .08 + .85 * r.random(); z = int(28 + 26 * r.random()); s = Image.open(f'{TEX}/{bit}.png').convert('RGBA').resize((z, z), Image.LANCZOS)
        cell.alpha_composite(s, (max(0, int(near[0] * W * (1 - t) - z / 2)), int(near[1] * H + 44 * t * t + 20 * t + (r.random() - .5) * (40 + 90 * t) - z / 2)))
    a = np.array(cell); f = np.minimum(np.arange(W) / 40, (W - 1 - np.arange(W)) / 70).clip(0, 1); a[..., 3] = a[..., 3] * f       # soft left and right ends
    sheet.alpha_composite(Image.fromarray(a, 'RGBA').resize((510, 255), Image.LANCZOS), (i % 2 * 512 + 1, i // 2 * 256))
sheet.save(f'{OUT}/sets.png')
