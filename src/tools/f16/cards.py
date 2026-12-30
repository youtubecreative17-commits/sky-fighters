"""Small pictures of the skins for the shop: 2 x 5 cells of 256 x 128 without a background.
python3 cards.py <out dir>  ->  cards.png   (the order is PlaneConfig.Planes.F16.Cards)"""
import sys, json, subprocess, pathlib
from PIL import Image
OUT = sys.argv[1]; HERE = pathlib.Path(__file__).resolve().parent
ORDER = ['crimson', 'arctic', 'neon', 'tiger', 'storm', 'shark', 'desert', 'digital', 'blackout', 'grey']
VIEW = dict(cam=[-28, 25, 14], look=[0, -.5, 0], lens=62, gear=0, scene='studio', clear=1, size=[1024, 560], samples=20, exp=0)
sheet = Image.new('RGBA', (512, 640))
box = None
for i, k in enumerate(ORDER):
    pic = f'{OUT}/card_{k}.png'
    subprocess.run([sys.executable, str(HERE / 'render.py'), OUT, pic, json.dumps(VIEW | {'skin': k})], check=True, stdout=subprocess.DEVNULL)
    im = Image.open(pic); box = box or im.getbbox(); im = im.crop(box)      # the same frame for every skin
    f = min(248 / im.width, 124 / im.height); im = im.resize((round(im.width * f), round(im.height * f)), Image.LANCZOS)
    sheet.alpha_composite(im, (i % 2 * 256 + (256 - im.width) // 2, i // 2 * 128 + (128 - im.height) // 2))
sheet.save(f'{OUT}/cards.png')
