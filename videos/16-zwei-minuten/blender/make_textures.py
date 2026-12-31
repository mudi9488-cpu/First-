"""System python3 with Pillow.  Draws the small masks and dials into tex/."""
import math, os
from PIL import Image, ImageDraw, ImageFont
T = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tex')
os.makedirs(T, exist_ok=True)
INTER = '/usr/share/fonts/opentype/inter/Inter-%s.otf'
LIB = '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'


def word(txt, fn, cap=820, track=0.02, pad=40, squeeze=1.0, font=INTER % 'Black'):
    f = ImageFont.truetype(font, 1200)
    b = f.getbbox('H')
    f = ImageFont.truetype(font, int(1200 * cap / (b[3] - b[1])))
    b = f.getbbox('H')
    xs, x = [], 0
    for c in txt:
        xs.append(x)
        x += f.getlength(c) + track * cap
    w = int(x - track * cap)
    im = Image.new('L', (w + 2 * pad, cap + 2 * pad), 0)
    d = ImageDraw.Draw(im)
    for c, x in zip(txt, xs):
        d.text((pad + x, pad - b[1]), c, font=f, fill=255)
    if squeeze != 1:
        im = im.resize((int(im.width * squeeze), im.height), Image.LANCZOS)
    im.save(f'{T}/{fn}.png', optimize=True)
    print(fn, im.size, 'cap fraction', cap / im.height, 'aspect', im.width / im.height)


def plate(txt, fn):
    W, H = 1560, 330
    im = Image.new('RGB', (W, H), (238, 238, 232))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((3, 3, W - 4, H - 4), 26, outline=(12, 12, 12), width=11)
    d.rectangle((14, 14, 132, H - 15), fill=(14, 40, 140))
    for i in range(12):
        a = i * math.pi / 6
        x, y = 73 + 36 * math.cos(a), 92 + 36 * math.sin(a)
        p = []
        for k in range(10):
            r = 9 if k % 2 == 0 else 3.8
            p.append((x + r * math.sin(k * math.pi / 5), y - r * math.cos(k * math.pi / 5)))
        d.polygon(p, fill=(250, 210, 30))
    f = ImageFont.truetype(LIB, 100)
    d.text((73, 240), 'D', font=f, fill=(245, 245, 245), anchor='mm')
    a, rest = txt.split(' ', 1)
    f = ImageFont.truetype(LIB, 268)

    def put(s, x):
        t = Image.new('L', (int(f.getlength(s)) + 20, 330), 0)
        ImageDraw.Draw(t).text((10, 165), s, font=f, fill=255, anchor='lm')
        t = t.resize((int(t.width * .82), 330), Image.LANCZOS)
        im.paste((14, 14, 16), (int(x), 0), t)
        return x + t.width
    wid = f.getlength(a) * .82 + 120 + f.getlength(rest) * .82
    x = 132 + (W - 132 - wid) / 2 - 6
    x = put(a, x) + 14
    for cy, col in ((112, (200, 120, 40)), (222, (190, 200, 205))):
        d.ellipse((x + 4, cy - 40, x + 84, cy + 40), fill=col)
        d.ellipse((x + 16, cy - 28, x + 72, cy + 28), outline=(245, 245, 245), width=4)
        d.line((x + 44, cy - 14, x + 44, cy + 14), fill=(245, 245, 245), width=4)
    put(rest, x + 94)
    im.save(f'{T}/{fn}.png', optimize=True)


def dial(fn, mx, step, minor, unit, red=None, val=0.3, size=512, fmt='%d', div=1):
    im = Image.new('RGB', (size * 2, size * 2), (9, 9, 10))
    d = ImageDraw.Draw(im)
    c, R = size, size * .94
    f = ImageFont.truetype(INTER % 'SemiBold', int(size * .155))
    a0, a1 = math.radians(225), math.radians(-45)

    def pt(r, v):
        a = a0 + (a1 - a0) * v / mx
        return c + r * math.cos(a), c - r * math.sin(a)
    v = 0
    while v <= mx + 1e-6:
        maj = abs(v / step - round(v / step)) < 1e-6
        col = (235, 60, 40) if red is not None and v >= red else (238, 236, 228)
        d.line((*pt(R, v), *pt(R - size * (.14 if maj else .08), v)), fill=col, width=12 if maj else 6)
        if maj:
            d.text(pt(R - size * .27, v), fmt % (v / div), font=f, fill=col, anchor='mm')
        v += minor
    d.text((c, c + size * .42), unit, font=ImageFont.truetype(INTER % 'Medium', int(size * .1)), fill=(200, 198, 190), anchor='mm')
    im.resize((size, size), Image.LANCZOS).save(f'{T}/{fn}.png', optimize=True)


def screen():
    W, H = 1280, 760
    im = Image.new('RGB', (W, H), (16, 20, 26))
    d = ImageDraw.Draw(im)
    for i in range(-3, 12):
        d.line((420 + i * 95, 0, 300 + i * 110, H), fill=(34, 42, 52), width=9 if i % 3 else 22)
        d.line((420, i * 80, W, i * 80 + 60), fill=(34, 42, 52), width=9 if i % 4 else 20)
    d.line([(560, 740), (610, 560), (760, 520), (800, 330), (980, 290), (1030, 120)], fill=(66, 140, 255), width=20, joint='curve')
    d.ellipse((1005, 92, 1055, 142), fill=(255, 255, 255))
    d.polygon([(560, 690), (536, 752), (560, 738), (584, 752)], fill=(255, 255, 255))
    d.rectangle((0, 0, 400, H), fill=(10, 12, 15))
    d.text((40, 40), '142', font=ImageFont.truetype(INTER % 'SemiBold', 150), fill=(245, 245, 245))
    d.text((44, 215), 'km/h', font=ImageFont.truetype(INTER % 'Medium', 40), fill=(150, 156, 165))
    d.rounded_rectangle((40, 310, 360, 326), 8, fill=(50, 56, 64))
    d.rounded_rectangle((40, 310, 250, 326), 8, fill=(80, 210, 120))
    d.rounded_rectangle((40, 380, 360, 700), 24, fill=(24, 28, 34))
    d.text((66, 404), 'Ziel in 2 min', font=ImageFont.truetype(INTER % 'SemiBold', 40), fill=(245, 245, 245))
    d.text((66, 470), '3,4 km', font=ImageFont.truetype(INTER % 'Medium', 38), fill=(150, 156, 165))
    d.rectangle((400, H - 70, W, H), fill=(10, 12, 15))
    for i in range(6):
        d.rounded_rectangle((470 + i * 130, H - 56, 512 + i * 130, H - 14), 10, fill=(70, 78, 90))
    im.save(f'{T}/uber_screen.png', optimize=True)


def taxameter():
    W, H = 640, 260
    im = Image.new('RGB', (W, H), (14, 3, 2))
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf', 190)
    d.text((W / 2 + 10, H / 2 + 14), '08,40', font=f, fill=(255, 60, 20), anchor='mm')
    d.text((30, 26), 'EUR', font=ImageFont.truetype(INTER % 'Bold', 32), fill=(255, 90, 40))
    im.save(f'{T}/taxameter.png', optimize=True)


word('UBER', 'word_uber', track=.045)
word('MINICAR', 'word_minicar', track=.03, squeeze=.86)
plate('K UW 498E', 'plate_uber')
plate('HH MA 611', 'plate_minicar')
plate('S PF 911', 'plate_sport')
dial('dial_speed', 220, 20, 10, 'km/h')
dial('dial_rpm', 8000, 1000, 500, 'x1000', red=6500, div=1000)
dial('dial_fuel', 4, 4, 1, 'TANK', fmt='%d', div=4, size=256)
dial('dial_temp', 4, 4, 1, '°C', red=4, fmt='%d', div=.0333, size=256)
screen()
taxameter()
