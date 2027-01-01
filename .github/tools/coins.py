"""The five coins (1, 100, 1K, 100K, 1M), 16 x 16: a whole coin with a raised rim, a thick side and the C. Our own drawing, the owner's "J" (2027-01-01).
python3 coins.py writes them to textures/item/currency/. The small coin in the HUD and the shop is not made here."""
import os
from PIL import Image
OUT = os.path.join(os.path.dirname(__file__), '../../assets/clubtopia/textures/item/currency/')
HALF = (2, 4, 5, 6, 6, 6, 6, 6, 6, 5, 4, 2)                       # half the width of the coin, row by row
C = ('.###.', '##.##', '##...', '##...', '##.##', '.###.')
#         light  rim    face   shade  side   bottom outline C      shadow of the C
COINS = {'coin': 'ffec94 ffc448 f4a830 cc7c20 b06420 84441c 3c1c14 fff2b4 a85c18', 'coin100': 'c4dcff 84a8f0 5078cc 38589c 34509c 283c78 10183c e8f2ff 283c78',
         'coin1k': 'e0c8ff ac80f0 7c4ccc 5c34a0 54309c 3c2074 180a38 f4e8ff 3c2074', 'coin100k': 'ffc8ec f47cc4 d0489c 9c2c78 90286c 681c50 30082c ffe8f8 681c50',
         'coin1m': 'ffffff f0e0ff - - a890dc 7c64b8 2c1850 7c1c94 ffe4ff'}
GRADIENT = ('ff4cf4', 'ff5cf6', 'ff78f8', 'ff94fa', 'ffb0fb', 'ffc8fc', 'f4d8ff', 'dcdcff', 'c4daff', 'b0d4ff')                # the face of the 1M, top to bottom
def rgb(h): return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
def coin(colours):
    light, rim, face, shade, side, bottom, ink, letter, low = colours.split(); im = Image.new('RGBA', (16, 16))
    def put(points, colour):
        for x, y in points: im.putpixel((x, y), rgb(colour))
    m = {(x, 1 + y) for y, h in enumerate(HALF) for x in range(7 - h, 8 + h)}; inner = {(x, y) for x, y in m if all((x + a, y + b) in m for a in (-1, 0, 1) for b in (-1, 0, 1))}
    put({(x, y + 2) for x, y in m}, bottom); put({(x, y + 1) for x, y in m}, side); put(m, rim); put({(x, y) for x, y in m - inner if x + y < 12}, light)
    dark = {(x, y) for x, y in inner if (x, y - 1) not in inner or (x - 1, y) not in inner and y < 7}
    for x, y in inner:
        if face == '-': im.putpixel((x, y), rgb(('d838d8' if y < 6 else 'd88cf0') if (x, y) in dark else GRADIENT[min(y - 2, 9)]))
        else: im.putpixel((x, y), rgb(shade if (x, y) in dark else face))
    c = {(5 + x, 4 + y) for y, row in enumerate(C) for x, on in enumerate(row) if on == '#'}
    put({(x, y + 1) for x, y in c if (x, y + 1) in inner}, low); put(c, letter); put({(4, 2), (5, 2), (3, 3)}, 'ffffff')
    solid = {(x, y) for x in range(16) for y in range(16) if im.getpixel((x, y))[3]}
    put({(x + a, y + b) for x, y in solid for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))} - solid, ink); return im
if __name__ == '__main__':
    for name, colours in COINS.items(): coin(colours).save(OUT + name + '.png', optimize=True)
