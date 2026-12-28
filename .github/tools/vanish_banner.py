#!/usr/bin/env python3
"""The picture on top of a vanished player's screen: a ghost, VANISHED, and who can still see them.

    python3 .github/tools/vanish_banner.py

One glyph, U+E152 in default.json, shown at its own size. VanishManager puts it in a white boss bar, which the pack draws without a bar.
Purple like the VANISHED tag in the tab list, the rest dark and plain."""
import os, sys
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from badges import FONT
OUT = 'assets/minecraft/textures/clubtopia/titles/vanish_banner.png'
rgb = lambda s: tuple(bytes.fromhex(s)) + (255,)
H = 15
INK, LIGHT, MID, LOW, SHADE = map(rgb, ('12122a', 'b994ff', '8657d8', '5c35a0', '3a2068'))
D_TOP, D_MID, D_LOW, SOFT, GREY, WHITE = map(rgb, ('434c7c', '23274a', '1a1c38', 'd5dcf2', 'c4b8ec', 'ffffff'))
# # white, s its shaded right side, e the eyes
GHOST = '''..#####..
.######s.
########s
##e##e##s
##e##e##s
########s
########s
##.##.##s
#...#..s.'''.split()

def words(im, x, y, text, colour, shade):
    for ch in text:
        if ch == ' ': x += 4; continue
        on = [(i, j) for j, row in enumerate(FONT[ch].split()) for i, v in enumerate(row) if v == '#']
        for i, j in on: im.putpixel((x + i + 1, y + j + 1), shade)
        for i, j in on: im.putpixel((x + i, y + j), colour)
        x += 6
    return x

def main():
    size = lambda t: sum(4 if c == ' ' else 6 for c in t) - 1
    left, right = 'VANISHED', 'ONLY STAFF SEE YOU'
    cut = 5 + 9 + 5 + size(left) + 5; w = cut + 5 + size(right) + 6
    im = Image.new('RGBA', (w, H), INK)
    for x in range(1, w - 1):
        top, mid, low = (LIGHT, MID, LOW) if x < cut else (D_TOP, D_MID, D_LOW)
        for y in range(1, H - 1): im.putpixel((x, y), top if y == 1 else low if y >= H - 3 else mid)
    for y in range(1, H - 1): im.putpixel((cut, y), INK)
    for x, y in ((0, 0), (w - 1, 0), (0, H - 1), (w - 1, H - 1)): im.putpixel((x, y), (0, 0, 0, 0))
    for x, y in ((1, 1), (w - 2, 1), (1, H - 2), (w - 2, H - 2)): im.putpixel((x, y), INK)
    for d in (1, 0):
        for y, row in enumerate(GHOST):
            for x, v in enumerate(row):
                if v != '.': im.putpixel((5 + x + d, 3 + y + d), SHADE if d else {'#': WHITE, 's': GREY, 'e': SHADE}[v])
    words(im, 19, 5, left, WHITE, SHADE); words(im, cut + 6, 5, right, SOFT, INK)
    im.save(OUT, optimize=True); print(im.size)
if __name__ == '__main__': main()
