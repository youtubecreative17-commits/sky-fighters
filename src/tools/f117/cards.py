"""Pictures for the shop: 2 x 4 cells of 256 x 128 without a background. So far the plane itself (skins come later).
python3 cards.py <out dir>  ->  cards.png   (the order is PlaneConfig.Planes.F117.Cards)"""
import sys, json, subprocess, pathlib
from PIL import Image
OUT = sys.argv[1]; HERE = pathlib.Path(__file__).resolve().parent
ORDER = ['black', 'canopy']
VIEW = dict(cam=[-25, 25, 20], look=[0, 2.2, 0], lens=37, gear=0, scene='studio', clear=1, size=[1024, 560], samples=20, exp=1.3)          # brighter than it is: the cards of the shop are black
sheet = Image.new('RGBA', (512, 512))
box = None
for i, k in enumerate(ORDER):
    pic = f'{OUT}/card_{k}.png'
    subprocess.run([sys.executable, str(HERE / 'render.py'), OUT, pic, json.dumps(VIEW | ({'skin': 'black', 'gold': 1, 'cam': [-13, 25, 9], 'look': [0, 9.3, 1.5], 'lens': 62} if k == 'canopy' else {'skin': k}))], check=True, stdout=subprocess.DEVNULL)
    im = Image.open(pic); box = box or im.getbbox(); im = im.crop(box if k != 'canopy' else im.getbbox())      # the same frame for every skin
    f = min(248 / im.width, 124 / im.height); im = im.resize((round(im.width * f), round(im.height * f)), Image.LANCZOS)
    sheet.alpha_composite(im, (i % 2 * 256 + (256 - im.width) // 2, i // 2 * 128 + (128 - im.height) // 2))
sheet.save(f'{OUT}/cards.png')
