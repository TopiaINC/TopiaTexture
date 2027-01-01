#!/usr/bin/env python3
"""Draws the small coin (coin counter, shop, "Worth" in the text of a coin) and the numbers of the counter. Run from the pack root, then shop_art.py:
it takes the coin out of the counter for the shop and the profile page.

    python3 .github/tools/counter.py

The widths of the numbers are also in HudManager.java in TopiaCore."""
import json
from PIL import Image
TEX = 'assets/clubtopia/textures/'; FONT = 'assets/clubtopia/font/hud.json'
# the colours of the big gold coin (coins.py): light from the upper left, a soft shine over the face
COLOURS = dict(o='3c1c14', W='ffffff', L='ffec94', m='ffc448', f='f4a830', e='cc7c20', s='b06420')
COIN = '''..oooooooo..
.oosWWLLLoo.
oosWeeeeemoo
osWefffmmfmo
osLefffmmfmo
osLfffmmffmo
osLffmmfffmo
osLfmmffffmo
osLfmmffffmo
oosmfffffmoo
.oosmmmmmoo.
..oooooooo..'''.split()
CHARS = '\u2080\u2081\u2082\u2083\u2084\u2085\u2086\u2087\u2088\u2089.\u1d0b\u1d0d\u0299'      # 0 to 9 . K M B
NUMBERS = ('.##. #..# #..# #..# .##.', '.#. ##. .#. .#. ###', '.##. #..# ..#. .#.. ####', '.##. #..# ..#. #..# .##.', '#..# #..# #### ...# ...#', '#### #... ###. ...# ###.', '.##. #... ###. #..# .##.',
           '#### ...# ..#. .#.. .#..', '.##. #..# .##. #..# .##.', '.##. #..# .### ...# .##.', '. . . . #', '#..# #.#. ##.. #.#. #..#', '#...# ##.## #.#.# #...# #...#', '###. #..# ###. #..# ###.')
def coin():
    im = Image.new('RGBA', (12, 12))
    for y, row in enumerate(COIN):
        for x, k in enumerate(row):
            if k != '.': im.putpixel((x, y), tuple(bytes.fromhex(COLOURS[k])) + (255,))
    return im
if __name__ == '__main__':
    c = coin(); bar = Image.open(TEX + 'interface/hud/coin_hud_backdrop.png').convert('RGBA'); bar.paste(c, (33, 0), c); bar.save(TEX + 'interface/hud/coin_hud_backdrop.png', optimize=True); c.save(TEX + 'interface/icons/coin.png', optimize=True)
    sheet = Image.new('RGBA', (5 * len(CHARS), 5))                       # the game measures every letter itself, so each one starts at the left of its cell
    for n, art in enumerate(NUMBERS):
        for y, row in enumerate(art.split()):
            for x, on in enumerate(row):
                if on == '#': sheet.putpixel((n * 5 + x, y), (255, 255, 255, 255))
    sheet.save(TEX + 'fonts/counter.png', optimize=True)
    font = json.load(open(FONT)); keep = [p for p in font['providers'] if 'subscript' not in p.get('file', '') and 'counter' not in p.get('file', '')]; keep[0]['advances']['\ue807'] = 1
    font['providers'] = keep + [{'type': 'bitmap', 'file': 'clubtopia:fonts/counter.png', 'ascent': -32, 'height': 5, 'chars': [CHARS]}]
    with open(FONT, 'w') as f: f.write(json.dumps(font, indent=2) + '\n')
