#!/usr/bin/env python3
"""Draws the small coin (coin counter, shop, "Worth" in the text of a coin), the star next to it and the numbers of the counter. Run from the pack root, then
shop_art.py: it takes the coin and the star out of the counters for the shop and the profile page.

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
# the star: the same thick side and soft shine as the coin, with steps between the tones as small as there
STAR_COLOURS = dict(o='34144c', W='ffffff', L='f0c0ff', m='dc94f8', f='cc7cf0', s='8038b4')
STAR = '''.....oo.....
....osWo....
...osLfLo...
.ooosLffooo.
osWLLfffmmfo
ossLfffmmfso
.ossLfmmfso.
..osLmmffo..
.osLmmffffo.
.osLmsssLfo.
.osssoossso.
..ooo..ooo..'''.split()
# the coin for a line of the chat, which is 9 high: one for every value. Characters U+E995 to U+E999, CoinMessages.java
CHAT = '''..ooooo..
.oWWLLmo.
oWeeemfmo
oLefmmfmo
oLfmmffmo
oLfmfffmo
osfffffmo
.osmmmmo.
..ooooo..'''.split()
CHAT_COLOURS = ('ffec94 ffc448 f4a830 cc7c20 b06420 3c1c14', 'c4dcff 84a8f0 5078cc 38589c 34509c 10183c', 'd8c0ff ac80f0 7c4ccc 5c349c 50308c 20103c', 'ffc8e8 f47cc4 d04898 a03070 8c2860 3c0c28', 'ffffff e8d8ff d88cf0 d838d8 a088d8 2c1850')
CHARS = '\u2080\u2081\u2082\u2083\u2084\u2085\u2086\u2087\u2088\u2089.\u1d0b\u1d0d\u0299'      # 0 to 9 . K M B
NUMBERS = ('.##. #..# #..# #..# .##.', '.#. ##. .#. .#. ###', '.##. #..# ..#. .#.. ####', '.##. #..# ..#. #..# .##.', '#..# #..# #### ...# ...#', '#### #... ###. ...# ###.', '.##. #... ###. #..# .##.',
           '#### ...# ..#. .#.. .#..', '.##. #..# .##. #..# .##.', '.##. #..# .### ...# .##.', '. . . . #', '#..# #.#. ##.. #.#. #..#', '#...# ##.## #.#.# #...# #...#', '###. #..# ###. #..# ###.')
def picture(art, colours):
    im = Image.new('RGBA', (12, 12))
    for y, row in enumerate(art):
        for x, k in enumerate(row):
            if k != '.': im.putpixel((x, y), tuple(bytes.fromhex(colours[k])) + (255,))
    return im
def counter(name, icon):
    """Puts the picture at the end of its dark bar."""
    file = TEX + f'interface/hud/{name}_hud_backdrop.png'; bar = Image.open(file).convert('RGBA'); bar.paste((0, 0, 0, 0), (33, 0, 45, 12))
    bar.paste((0, 0, 0, 128), (33, 2, 36, 11)); bar.alpha_composite(icon, (33, 0)); bar.save(file, optimize=True)
if __name__ == '__main__':
    c = picture(COIN, COLOURS); counter('coin', c); counter('star', picture(STAR, STAR_COLOURS)); c.save(TEX + 'interface/icons/coin.png', optimize=True)
    chat = Image.new('RGBA', (9 * len(CHAT_COLOURS), 9))
    for n, colours in enumerate(CHAT_COLOURS):
        palette = dict(zip('Lmfeso', colours.split()), W='ffffff')
        for y, row in enumerate(CHAT):
            for x, k in enumerate(row):
                if k != '.': chat.putpixel((n * 9 + x, y), tuple(bytes.fromhex(palette[k])) + (255,))
    chat.save(TEX + 'interface/icons/chat_coins.png', optimize=True)
    sheet = Image.new('RGBA', (5 * len(CHARS), 5))                       # the game measures every letter itself, so each one starts at the left of its cell
    for n, art in enumerate(NUMBERS):
        for y, row in enumerate(art.split()):
            for x, on in enumerate(row):
                if on == '#': sheet.putpixel((n * 5 + x, y), (255, 255, 255, 255))
    sheet.save(TEX + 'fonts/counter.png', optimize=True)
    font = json.load(open(FONT)); keep = [p for p in font['providers'] if 'subscript' not in p.get('file', '') and 'counter' not in p.get('file', '')]; keep[0]['advances']['\ue807'] = 1
    font['providers'] = keep + [{'type': 'bitmap', 'file': 'clubtopia:fonts/counter.png', 'ascent': -32, 'height': 5, 'chars': [CHARS]}]
    with open(FONT, 'w') as f: f.write(json.dumps(font, indent=2) + '\n')
