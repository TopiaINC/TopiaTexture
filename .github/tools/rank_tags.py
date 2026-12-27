#!/usr/bin/env python3
"""Makes the rank tags of the chat colourable. Run from the pack root.

    python3 .github/tools/rank_tags.py

A tag is two characters on top of each other: tag_back.png is white with a grey letter shadow and gets its colour from the server,
tag_text.png is the white letters. The space characters in default.json pull the letters back over the background, so each of them is
minus (width of the tag + 1); a tag that changes its width needs a new number there. BadgeManager.tag() puts the three together.
"""
from PIL import Image
OUT = 'assets/minecraft/textures/clubtopia/titles'
TAGS = ['ADMIN', 'MANAGER', 'MODERATOR', 'PLAYER', 'PREMIUM']
FONT = dict(A='.###. #...# ##### #...# #...#', D='####. #...# #...# #...# ####.', E='##### #.... ####. #.... #####', G='.#### #.... #..## #...# .###.', I='##### ..#.. ..#.. ..#.. #####',
            L='#.... #.... #.... #.... #####', M='#...# ##.## #.#.# #...# #...#', N='#...# ##..# #.#.# #..## #...#', O='.###. #...# #...# #...# .###.', P='####. #...# ####. #.... #....',
            R='####. #...# ####. #...# #...#', T='##### ..#.. ..#.. ..#.. ..#..', U='#...# #...# #...# #...# .###.', Y='#...# #...# .###. ..#.. ..#..')
def main():
    wide = max(len(t) for t in TAGS) * 6 + 5; back = Image.new('RGBA', (wide, 7 * len(TAGS))); text = back.copy()
    for n, tag in enumerate(TAGS):
        w = len(tag) * 6 + 5; back.paste((255, 255, 255, 255), (0, n * 7, w, n * 7 + 7))
        for i, ch in enumerate(tag):
            for y, row in enumerate(FONT[ch].split()):
                for x, v in enumerate(row):
                    if v != '#': continue
                    px, py = 3 + i * 6 + x, n * 7 + 1 + y; text.putpixel((px, py), (255, 255, 255, 255))
                    if x == 4 or row[x + 1] != '#': back.putpixel((px + 1, py), (184, 184, 184, 255))
        print(tag, w)
    back.save(OUT + '/tag_back.png', optimize=True); text.save(OUT + '/tag_text.png', optimize=True)
if __name__ == '__main__': main()
