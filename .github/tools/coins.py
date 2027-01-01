"""The five coins (1, 100, 1K, 100K, 1M), 16 x 16: a whole coin with a raised rim, a thick side and the C. Our own drawing, the owner's "J" (2027-01-01).
coin_price_*: the same coins with the value in place of the C, for the price buttons in the marketplace.
python3 coins.py writes them to textures/item/currency/, with model and item definition for the price buttons. The small coin in the HUD and the shop is not made here."""
import json, os
from PIL import Image
ASSETS = os.path.join(os.path.dirname(__file__), '../../assets/clubtopia/'); OUT = ASSETS + 'textures/item/currency/'
HALF = (2, 4, 5, 6, 6, 6, 6, 6, 6, 5, 4, 2)                       # half the width of the coin, row by row
C = ('.###.', '##.##', '##...', '##...', '##.##', '.###.')
DIGITS = {'1': ('.#', '##', '.#', '.#', '.#'), '0': ('###', '#.#', '#.#', '#.#', '###'), 'K': ('#.#', '#.#', '##.', '#.#', '#.#'), 'M': ('#...#', '##.##', '#.#.#', '#...#', '#...#')}
VALUES = {'coin': '1', 'coin100': '100', 'coin1k': '1K', 'coin100k': '100K', 'coin1m': '1M'}
#         light  rim    face   shade  side   bottom outline C      shadow of the C
COINS = {'coin': 'ffec94 ffc448 f4a830 cc7c20 b06420 84441c 3c1c14 fff2b4 a85c18', 'coin100': 'c4dcff 84a8f0 5078cc 38589c 34509c 283c78 10183c e8f2ff 283c78',
         'coin1k': 'e0c8ff ac80f0 7c4ccc 5c34a0 54309c 3c2074 180a38 f4e8ff 3c2074', 'coin100k': 'ffc8ec f47cc4 d0489c 9c2c78 90286c 681c50 30082c ffe8f8 681c50',
         'coin1m': 'ffffff f0e0ff - - a890dc 7c64b8 2c1850 7c1c94 ffe4ff'}
GRADIENT = ('ff4cf4', 'ff5cf6', 'ff78f8', 'ff94fa', 'ffb0fb', 'ffc8fc', 'f4d8ff', 'dcdcff', 'c4daff', 'b0d4ff')                # the face of the 1M, top to bottom
def rgb(h): return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
def coin(colours, value=None):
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
    if not value: put({(x, y + 1) for x, y in c if (x, y + 1) in inner}, low); put(c, letter)
    put({(4, 2), (5, 2), (3, 3)}, 'ffffff')
    solid = {(x, y) for x in range(16) for y in range(16) if im.getpixel((x, y))[3]}
    put({(x + a, y + b) for x, y in solid for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))} - solid, ink)
    if value:
        wide = value == '100K'
        if wide:                                                  # one column more in the middle, or the number does not fit inside the outline
            narrow, im = im, Image.new('RGBA', (16, 16)); [im.putpixel((x, y), narrow.getpixel((x - (x > 7), y))) for x in range(16) for y in range(16)]
        width = sum(len(DIGITS[k][0]) + 1 for k in value) - 1; x = 1 if wide else (14 - width) // 2; number = set()
        for k in value: number |= {(x + a, 4 + b) for b, row in enumerate(DIGITS[k]) for a, on in enumerate(row) if on == '#'}; x += len(DIGITS[k][0]) + 1
        near = [(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1)] if wide else [(1, 0), (0, 1), (1, 1)] + ([(-1, 0), (-1, 1)] if width > 8 else [])     # long numbers reach the light rim: also dark on the left, the 100K all around
        put({(x + a, y + b) for x, y in number for a, b in near} - number - {(x, y) for x in (0, 15) for y in range(16)}, low); put(number, letter)
    return im
if __name__ == '__main__':
    for name, colours in COINS.items():
        coin(colours).save(OUT + name + '.png', optimize=True); value = VALUES[name]; button = 'coin_price_' + value.lower(); coin(colours, value).save(OUT + button + '.png', optimize=True)
        with open(ASSETS + f'models/item/currency/{button}.json', 'w') as f: f.write(json.dumps({'parent': 'item/generated', 'textures': {'layer0': 'clubtopia:item/currency/' + button}}, indent=2) + '\n')
        with open(ASSETS + f'items/{button}.json', 'w') as f: f.write(json.dumps({'model': {'type': 'minecraft:model', 'model': 'clubtopia:item/currency/' + button}}, indent=2) + '\n')
