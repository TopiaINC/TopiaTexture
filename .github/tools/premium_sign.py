#!/usr/bin/env python3
"""The sparkle after the name of a premium player: chat, tab list and above the head. Run from the pack root.

    python3 .github/tools/premium_sign.py

One glyph, U+E153 in default.json, one pixel for one pixel of the letters. The first column is empty: the room after the name.
BadgeManager.premiumSign adds it. No star (staff), no gem (Laser Tag teams), no yellow."""
from PIL import Image
OUT = 'assets/minecraft/textures/clubtopia/titles/premium_sign.png'
rgb = lambda s: tuple(bytes.fromhex(s)) + (255,)
PAL = dict(k=rgb('1c0f38'), s=rgb('ffffff'), c=rgb('b8f4ff'), d=rgb('35c4f5'), e=rgb('2272d0'), p=rgb('ffb4ec'), q=rgb('ff62cf'))
ROWS = """
....k......
...ksk..k..
...kck.kpk.
.kkcsdkkqk.
kccsssddkk.
.kkdsdkk...
...kdk.kk..
...kek.kqk.
....k...k..""".split()
def main():
    im = Image.new('RGBA', (11, 9))
    for y, row in enumerate(ROWS):
        for x, v in enumerate(row):
            if v != '.': im.putpixel((x + 1, y), PAL[v])
    im.save(OUT, optimize=True); print(OUT, im.size, im.getbbox())
if __name__ == '__main__': main()
