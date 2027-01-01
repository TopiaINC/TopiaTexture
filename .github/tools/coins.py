"""The five coins (1, 100, 1K, 100K, 1M), 16 x 16, the value written on them. Our own drawing, chosen by the owner on 2027-01-01.
python3 coins.py writes them to textures/item/currency/. The small coin with the C (HUD, shop) is not made here."""
import os
from PIL import Image
OUT = os.path.join(os.path.dirname(__file__), '../../assets/clubtopia/textures/item/currency/')
HALF = (3, 5, 6, 6, 6, 6, 6, 6, 6, 5, 3)                          # half the width of the face, row by row
DIGITS = {'1': ('.#', '##', '.#', '.#', '.#'), '0': ('###', '#.#', '#.#', '#.#', '###'), 'K': ('#.#', '#.#', '##.', '#.#', '#.#'), 'M': ('#...#', '##.##', '#.#.#', '#...#', '#...#')}
#                file       value    light  face   dark   side   outline shadow of the number
COINS = (('coin', '1', 'ffe08c f0ac40 d4882c 94542c 3c1c2c a85c1c'), ('coin100', '100', 'a8c4fc 5078d4 3c60b4 2c4488 141c40 203880'),
         ('coin1k', '1K', 'd0b0fc 9460e0 7844c0 50288c 1c0c40 3c1c78'), ('coin100k', '100K', 'ffb4e4 e058ac c03c90 842468 380c38 5c1450'),
         ('coin1m', '1M', 'ffd0ff - 98a8f0 6c68c8 2c1c50 6c1c94'))
GRADIENT = ('ffd0ff', 'ffa0f6', 'f450e4', 'ec5ce8', 'e46cec', 'd87cf0', 'cc8cf4', 'c09cf8', 'b4acfc', 'b0bcff', 'a8c8ff')      # 1M, top to bottom
def rgb(h): return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
def coin(value, colours):
    light, face, dark, side, ink, shadow = colours.split(); im = Image.new('RGBA', (16, 16)); wide = value == '100K'   # one pixel wider, or the number does not fit inside the outline
    def put(points, colour):
        for x, y in points: im.putpixel((x, y), rgb(colour))
    m = {(x, 1 + y) for y, h in enumerate(HALF) for x in range(7 - h, 8 + h + wide)}
    for down in (2, 1): put({(x, y + down) for x, y in m}, side)
    for x, y in m: im.putpixel((x, y), rgb(GRADIENT[y - 1] if face == '-' else face))
    put({(x, y) for x, y in m if (x, y + 1) not in m}, dark); put({(x, y) for x, y in m if (x, y - 1) not in m or (x, y - 2) not in m}, light)
    solid = {(x, y) for x in range(16) for y in range(16) if im.getpixel((x, y))[3]}
    border = {(x + a, y + b) for x, y in solid for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))} - solid; put(border, ink)
    width = sum(len(DIGITS[k][0]) + 1 for k in value) - 1; x = (15 + wide - width) // 2; number = set()
    for k in value: number |= {(x + i, 4 + j) for j, row in enumerate(DIGITS[k]) for i, on in enumerate(row) if on == '#'}; x += len(DIGITS[k][0]) + 1
    near = [(a, b) for a in (-1, 0, 1) for b in (0, 1)] if wide else [(1, 0), (0, 1), (1, 1)]
    put({(x + a, y + b) for x, y in number for a, b in near} - number - (border if wide else set()), shadow); put(number, 'ffffff')
    return im
if __name__ == '__main__':
    for name, value, colours in COINS: coin(value, colours).save(OUT + name + '.png', optimize=True)
