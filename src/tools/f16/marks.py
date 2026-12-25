"""Own signs of the game (no real air force): falcon, roundel, number, checks, small warning stencils. White on black masks."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, glob
FONT = [f for f in glob.glob('/usr/share/fonts/**/*.ttf', recursive=True) if 'Bold' in f and 'Sans' in f and 'Oblique' not in f and 'Italic' not in f]
FONT = sorted(FONT, key=lambda f: ('Condensed' not in f and 'Narrow' not in f, len(f)))[0]


def canvas(w, h):
    im = Image.new('L', (w * 3, h * 3))
    return im, ImageDraw.Draw(im)


def done(im):
    return np.asarray(im.resize((im.width // 3, im.height // 3), Image.LANCZOS), np.float32) / 255


def text(t, h=100, pad=4):
    f = ImageFont.truetype(FONT, h * 3)
    b = f.getbbox(t)
    im = Image.new('L', (b[2] - b[0] + pad * 6, b[3] - b[1] + pad * 6))
    ImageDraw.Draw(im).text((pad * 3 - b[0], pad * 3 - b[1]), t, 255, font=f)
    return done(im)


def falcon():
    """a diving falcon with raised wings, seen from the front; 300 x 300"""
    im, d = canvas(300, 300)
    half = [(150, 62), (163, 72), (168, 88), (163, 100), (176, 112), (196, 104), (222, 78), (240, 46), (252, 12), (264, 40), (266, 66), (284, 48), (284, 80), (274, 102),
            (290, 94), (284, 122), (266, 140), (280, 138), (268, 160), (246, 170), (256, 174), (238, 188), (212, 188), (190, 180), (180, 198), (190, 236), (204, 262), (184, 254), (178, 278), (164, 258), (150, 290)]
    pts = half + [(300 - x, y) for x, y in reversed(half)]
    d.polygon([(x * 3, y * 3) for x, y in pts], fill=255)
    for e in (1, -1):    # feathers and the breast are cut out with thin lines
        q = lambda x, y: ((150 + e * (x - 150)) * 3, y * 3)
        for a, b in (((250, 60), (196, 128)), ((266, 100), (204, 146)), ((258, 142), (206, 164))):
            d.line([q(*a), q(*b)], fill=0, width=9)
        d.line([q(166, 116), q(170, 150), q(160, 190), q(152, 214)], fill=0, width=9)
        d.polygon([q(154, 80), q(163, 84), q(157, 89)], fill=0)
    d.polygon([(146 * 3, 92 * 3), (154 * 3, 92 * 3), (150 * 3, 106 * 3)], fill=0)
    return done(im)


def roundel():
    """ring with a delta (a jet from above) and two bars; 420 x 220"""
    im, d = canvas(420, 220)
    c = (210, 110)
    d.ellipse([(c[0] - 96) * 3, (c[1] - 96) * 3, (c[0] + 96) * 3, (c[1] + 96) * 3], fill=255)
    d.ellipse([(c[0] - 80) * 3, (c[1] - 80) * 3, (c[0] + 80) * 3, (c[1] + 80) * 3], fill=0)
    d.polygon([(x * 3, y * 3) for x, y in ((210, 38), (222, 84), (272, 136), (272, 150), (226, 138), (222, 158), (238, 174), (238, 182), (210, 174), (182, 182), (182, 174), (198, 158), (194, 138), (148, 150), (148, 136), (198, 84))], fill=255)
    for e in (1, -1):
        for y in (92, 118):
            a, b = 210 + e * 110, 210 + e * (196 if y == 92 else 176)
            d.rectangle([min(a, b) * 3, y * 3, max(a, b) * 3, (y + 13) * 3], fill=255)
    return done(im)


def checks(n=9, m=3, c=24):
    a = np.indices((m, n)).sum(0) % 2
    return np.kron(a, np.ones((c, c))).astype(np.float32)


def triangle():
    im, d = canvas(60, 54)
    d.polygon([(90, 6), (174, 156), (6, 156)], fill=255)
    d.polygon([(90, 44), (142, 138), (38, 138)], fill=0)
    d.rectangle([84, 72, 96, 108], fill=255)
    d.rectangle([84, 116, 96, 128], fill=255)
    return done(im)


if __name__ == '__main__':
    W = Image.new('L', (1100, 330), 60)
    x = 5
    for a in (falcon(), roundel(), checks(), triangle(), text('27', 90)):
        W.paste(Image.fromarray((a * 255).astype(np.uint8)), (x, 5)); x += a.shape[1] + 8
    W.save('/tmp/marks.png')
