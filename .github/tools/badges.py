#!/usr/bin/env python3
"""Draws our badges and the letters of the chat titles, and writes their models. Run from the pack root.

    python3 .github/tools/badges.py

Badge n of BADGES has icon-index 1008 + n in badges.yml of TopiaCore (character \\uEC40 + n). Only add at the end: players' profiles keep the number.
The letters: a title such as BETA is white background cells, which the server colours, with the white letters put back over them. Every letter
is 5 x 5 in a 6 x 7 cell, so any word of A-Z works without a new picture. BadgeManager.title() builds it.
"""
import json
from PIL import Image
FONT = dict(A='.###. #...# ##### #...# #...#', B='####. #...# ####. #...# ####.', C='.#### #.... #.... #.... .####', D='####. #...# #...# #...# ####.', E='##### #.... ####. #.... #####',
            F='##### #.... ####. #.... #....', G='.#### #.... #..## #...# .###.', H='#...# #...# ##### #...# #...#', I='##### ..#.. ..#.. ..#.. #####', J='..### ....# ....# #...# .###.',
            K='#...# #..#. ###.. #..#. #...#', L='#.... #.... #.... #.... #####', M='#...# ##.## #.#.# #...# #...#', N='#...# ##..# #.#.# #..## #...#', O='.###. #...# #...# #...# .###.',
            P='####. #...# ####. #.... #....', Q='.###. #...# #.#.# #..#. .##.#', R='####. #...# ####. #...# #...#', S='.#### #.... .###. ....# ####.', T='##### ..#.. ..#.. ..#.. ..#..',
            U='#...# #...# #...# #...# .###.', V='#...# #...# #...# .#.#. ..#..', W='#...# #...# #.#.# ##.## #...#', X='#...# .#.#. ..#.. .#.#. #...#', Y='#...# #...# .###. ..#.. ..#..',
            Z='##### ...#. ..#.. .#... #####')
GOLD = dict(w='ffffff', y='fee761', o='feae34', d='f77622', r='9e2835', R='6b1c2c', k='000000')
STEEL = dict(w='ffffff', s='c0cbdc', S='8b9bb4', k='000000')
# 12 x 12, and a black outline comes around it. Fill the square with big areas in three or four strong shades, light from the upper left, one white shine.
BADGES = [
 ('starman', dict(GOLD, b='8b9bb4'), '.....wo..... ....wyyo.... ....wyyo.... wwyyyyyyyood yyyyyyyyyood .yykyyykood. ..ykyyykod.. ..yyyyyyod.. .yyyyyyyood. .yyyooooodd. .yyo....odd. .oo......dd.'),
 ('dj', dict(STEEL, P='ff9cd0', p='f0418f', q='a82060', b='2ce8f5', B='0095e9', g='63c74d'), '..sssssssS.. .ss......SS. PPPPPPPPPPPp PpbbbBBBpwpq PpbbBBBBpwpq PppppppppppQ PsSspppsSspq sSkSSpsSkSSq SkwkSpSkwkSq sSkSSpsSkSSq pSSSpppSSSpq qqqqqqqqqqqq'.replace('Q', 'q')),
 ('froggy', dict(L='b4f07c', g='63c74d', G='3e8948', D='265c42', w='ffffff', k='000000', m='6b1c3c', t='ff6c90'), '.LLg....Lgg. LwwwL..gwwwG LwwkgLggwwkG LwwkggggwwkG LLgggggggggG LggggggggggG gkmmmmmmmmkG gkmmttttmmkG ggkkttttkkGG GggggttggGGD .GGGGttGGGD. ..DDDDDDDD..'),
 ('party', None, None),
 ('astro', dict(STEEL, b='124e89', B='223078', c='44d7ff', r='ff5c70', R='a82844'), '...wwwwss... .wwwwwwwsss. .wwwwwwwwss. wwkkkkkkkkss wkbccbbbbbkS rkcwwcbbbbkR rkcwcbbbBBkR wkbcbbbBBBkS wskkkkkkkkSS .wssssssSSS. ..rrrrrRRR.. ..ssssSSSS..'),
 ('gamer', dict(L='d0a8ff', u='9a5cf4', U='5c34b0', k='000000', g='3e8948', G='63c74d', w='ffffff', r='ff4c78', p='feae34'), '.LLLLLLLLLu. LuuuuuuuuuuU LukkkkkkkkuU LukGGGGGGkuU LukGwGGGGkuU LukGGGwGGkuU LukggggggkuU LukkkkkkkkuU LuuuuuuuurrU LukuuuuuurrU LkkkuuppuuUU .UkUUUppUUU.'),
 ('champion', GOLD, '.yyyyyyyyyo. wywwyyyyyood y.wwyyyyoo.d y.wyyyyyoo.d yywyyyyyoodd .oyyyyyyood. ...yyyyoo... ....yood.... .....od..... ...yyoood... ..rrrrrRRR.. ..RRRRRRRR..'),
 ('builder', dict(w='ffffff', y='ffc05c', o='f77622', d='b8441c', s='f6ca9f', S='d8956c', k='000000', m='8a3c34', h='6b3420'), '....wyyo.... ..yywyyooo.. .yyywyyoood. yyyywyyooood wyyyyyyyyood oooooooooddd .hssssssssh. .hskssssksS. .sskssssksS. .sssssssssS. .sssmmmmsSS. ..sssssSSS..'),
 ('bughunter', dict(L='b4a0ff', w='ffffff', u='7c5cf0', U='4830a8', k='000000', p='ff84bc', P='f0418f'), '..k......k.. ...kkkkkk... ..kwwkkwwk.. .LwLukkuuuU. LwLuukkuuuUU LLpPukkupPUU LuPPukkuPPUU LuuuukkuuuUU uupPukkupPUU .uPPukkuPPU. .UuuukkuuUU. ..UUUkkUUU..'),
 ('groovy', dict(STEEL, D='5a6988', c='e4c8ff', u='7038c8', U='48208c', p='ffb8dc', P='ff4fa4', q='c02878'), '....wsSD.... ...wssSSD... ...cuuuuU... ..cuupPuuU.. ..cuuPquuU.. ..cuuuuuuU.. ..cupPPuuU.. ..cuPPPquU.. ..cuuPqpuU.. ...cPPPqU... ..wsssSSSD.. wssssssSSSDD'),
]
def disco():
    """The mirror ball of PARTY: 2 x 2 mirrors, some of them with the light of a lamp in them."""
    im = Image.new('RGBA', (12, 12)); p = im.load(); grey = ['3a4466', '5a6988', '8b9bb4', 'c0cbdc', 'ffffff']; lamp = {(1, 3): 'f0418f', (3, 1): '2ce8f5', (2, 2): 'ff9cd0', (4, 3): '9a5cf4', (3, 4): 'f0418f', (0, 2): '2ce8f5', (2, 4): '0095e9', (4, 1): 'ff84bc'}
    for y in range(12):
        for x in range(12):
            if (x - 5.5) ** 2 + (y - 5.5) ** 2 > 36: continue
            t = (x // 2, y // 2); v = 4.4 - (t[0] + t[1]) * .48 + (.5 if sum(t) % 2 else -.3)
            p[x, y] = rgb(lamp.get(t, grey[max(0, min(4, round(v)))]))
    for x, y in ((3, 2), (2, 3), (3, 3), (2, 2)): p[x, y] = rgb('ffffff')
    return im
TITLES = 'assets/minecraft/textures/clubtopia/titles/'
def rgb(h): return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
def icon(pal, rows):
    im = Image.new('RGBA', (14, 14))
    if rows is None: im.paste(disco(), (1, 1))
    else:
        rows = rows.split(); assert len(rows) == 12 and all(len(r) == 12 for r in rows), [(r, len(r)) for r in rows if len(r) != 12]
        for y, r in enumerate(rows):
            for x, v in enumerate(r):
                if v != '.': im.putpixel((x + 1, y + 1), rgb(pal[v]))
    p = im.load()
    o = im.copy(); q = o.load()                                       # the black outline every picture of ours has
    for y in range(14):
        for x in range(14):
            if not p[x, y][3] and any(0 <= x + a < 14 and 0 <= y + b < 14 and p[x + a, y + b][3] for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))): q[x, y] = (0, 0, 0, 255)
    return o
def main():
    tab, item = Image.new('RGBA', (14 * 16, 14)), Image.new('RGBA', (64, 64)); base = json.load(open('assets/clubtopia/models/titles/beta.json'))
    for n, (name, pal, rows) in enumerate(BADGES):
        im = icon(pal, rows); assert im.getbbox()[2] == 14, name + ' is narrower, that pulls the title to the left'; tab.paste(im, (n * 14, 0)); x, y = n % 4 * 16 + 1, n // 4 * 16 + 1; item.paste(im, (x, y))
        m = json.loads(json.dumps(base)); m['textures']['1'] = 'clubtopia:item/badges'
        for f in m['elements'][1]['faces'].values(): f['uv'] = [x / 4, y / 4, (x + 14) / 4, (y + 14) / 4]
        json.dump(m, open(f'assets/clubtopia/models/titles/{name}.json', 'w'), indent=2)
        json.dump(dict(model=dict(type='minecraft:model', model='clubtopia:titles/' + name, tints=[dict(type='minecraft:dye', default=-1)])), open(f'assets/clubtopia/items/titles/{name}.json', 'w'), indent=2)
    tab.save(TITLES + 'badges.png', optimize=True); item.save('assets/clubtopia/textures/item/badges.png', optimize=True)
    letters, cells = Image.new('RGBA', (26 * 5, 7)), Image.new('RGBA', (29 * 6, 7))
    for n, ch in enumerate(sorted(FONT)):
        cells.paste((255, 255, 255, 255), (n * 6, 0, n * 6 + 6, 7))
        for y, row in enumerate(FONT[ch].split()):
            for x, v in enumerate(row):
                if v != '#': continue
                letters.putpixel((n * 5 + x, y + 1), (255, 255, 255, 255))
                if x == 4 or row[x + 1] != '#': cells.putpixel((n * 6 + x + 1, y + 1), (184, 184, 184, 255))
    for n, w in ((26, 6), (27, 3), (28, 2)): cells.paste((255, 255, 255, 255), (n * 6, 0, n * 6 + w, 7))      # a space, the left and the right end
    letters.save(TITLES + 'title_letters.png', optimize=True); cells.save(TITLES + 'title_cells.png', optimize=True)
if __name__ == '__main__': main()
