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
SKIN = dict(s='f6ca9f', S='e0986c', k='000000', w='ffffff', m='9e3a44')
# 12 x 12, and a black outline comes around it. The owner wants people: a head and the shoulders, so every badge is somebody. Big areas in three or four strong
# shades, light from the upper left, eyes 1 x 2 far apart. The shoulders reach both edges, which also keeps every icon equally wide.
BADGES = [
 ('starman', dict(w='ffffff', y='fee761', o='feae34', d='f77622', k='000000', u='7c4ce0', U='4a2898', p='f0418f'), """
  .....wy..... ....wyyo.... wyyyyyyyyyod .yyyyyyyyod. ..ykyyyyko.. ..ykyyyyko.. .yyyyyyyyod. .yyooooooodd ..uuwwwwUU.. .uuuwppwUUU. uuuuuppUUUUU uuUuuppUUuUU"""),
 ('dj', dict(SKIN, b='2ccdf4', c='9cf4ff', B='0c86c8', v='b4b8e0', P='ff9cd0', p='f0418f', q='a82060'), """
  ...wwwwww... ..wbbbbbBv.. .wbccbbbbBv. .wbcbbbbBBv. PPbsbssbsBqq PpsksssskSpq PpsksssskSpq qqsssssssSqq ..SssmmsSS.. .pppwsswqqq. pPppwwwwpqqq ppqpwwwwqpqq"""),
 ('froggy', dict(SKIN, L='b4f07c', g='63c74d', G='3e8948', D='265c42', y='e8f8b8'), """
  .LLg....Lgg. LwkgggggwkgG LwkgggggwkgG .LggggggggG. .LgssssssgG. .LskssssksG. .gskssssksG. .ggssmmssGG. ..GGGGGGGG.. .LggyyyygGG. LgggyyyyggGG LgGgyyyygDGD"""),
 ('party', dict(SKIN, y='fee761', o='feae34', P='ff84bc', p='f0418f', c='2ce8f5', C='0c9cc8', h='9a5cf4', H='5c34b0'), """
  .....yo..... .....Pc..... ....PPcc.... ...PPccpp... ..hhhhhhhH.. ..hssssshH.. ..skssssks.. ..skssssks.. ..ssmwwmsS.. .cccpsspCCC. cccyccccCpCC ccCccpcCyCCC"""),
 ('astro', dict(SKIN, v='c0cbdc', V='8b9bb4', c='9cf4ff', b='2c6cc8', r='ff5c70', R='a82844', h='6c2c18'), """
  ...wwwwvv... ..wwwwwvvv.. .wwkkkkkkvv. .wkcchhhhkV. rwkchhhhhkVR rwksksskskVR .wkskssksk V. .wwkkkkkkVV. ..wvvvvvVV.. .wwwrrrrvVV. wwwwvbbvvVVV wwvwvbbvVvVV""".replace('k V.', 'kV.')),
 ('gamer', dict(SKIN, L='d0a8ff', u='9a5cf4', U='5c34b0', g='9cf45c', G='3e8948', b='2ce8f5', K='4c5878', D='2c3450', h='6b3420'), """
  ...uuuuuu... ..LLuuuuUU.. .LLuuwwuuUU. .LuuuwwuuUU. .UUUUUUUUUU. ggkssssssSGG ggbbbssbbbGG ggbwbkkbwbGG ..ssssssSS.. .KKgssSGDDD. KKKKggGGDDDD KKDKKDDDDKDD"""),
 ('champion', dict(SKIN, h='c86c2c', H='8a4020', i='f4a04c', r='ff4c5c', R='a82844', v='b4c0dc', y='fee761', o='f7a022'), """
  ...hhhhhh... ..hiihhhhH.. .hihhhhhhHH. .hhshhhshhH. .rrrrrrrrRR. ..skssssksRR ..skssssks.R ..ssssssSS.. ..SsmmmmSS.. .wwrsssSRvv. wwwwryyRvvvv wwvwwyyovvwv"""),
 ('rockstar', dict(SKIN, P='ff9cd0', p='f0418f', q='a82060', K='5a6488', D='30385c', h='8a5440', y='fee761'), """
  .....Pp..... ....PPpq.... ....PPpq.... ..hhPPpqhh.. ..ssPPpqsS.. ..ssssssSS.. .kkkkkkkkkk. ..kwkssKwk.. ..sssmmsSS.. .KKKsssSDDD. KyKKwwwwDyDD KKDKwwwwDKDD""".replace('ssKwk', 'sskwk')),
 ('bughunter', dict(SKIN, t='f0d49c', T='b88c54', g='3e8948', G='265c42', h='8a4a2c', H='5c2c1c', u='b070ff', U='6c34c8'), """
  ...ttttTT... ..ttttttTT.. ..gggggggG.. tttttttttTTT ..TTTTTTTT.. ..hssssssH.. ..skssssks.. ..skssssks.. ..hhhmmhhH.. .ttgssSgTTT. ttttkuUkTTTT ttTtkuUkTtTT"""),
 ('groovy', dict(SKIN, h='8a4a30', H='54281c', i='b46c44', n='c88454', N='9c5c38', P='ff84bc', p='f0418f', o='f77622', O='fee761', v='2ce8f5', V='0c8cc0', y='fee761'), """
  ..hhhhhhhh.. .hiihhhhhHH. hhihhhhhhhHH hhhhhhhhhHHH hhPPPPppppHH hhnnnnnnnNHH hhoOonnoOoHH .hoOonnoOoH. ..nnnwwnNN.. .vvvnnnNVVV. vvyvvnnVVyVV vyvyvvVVyVyV"""),
]
TITLES = 'assets/minecraft/textures/clubtopia/titles/'
def rgb(h): return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
def icon(pal, rows):
    im = Image.new('RGBA', (14, 14))
    rows = rows.split(); assert len(rows) == 12 and all(len(r) == 12 for r in rows), [r for r in rows if len(r) != 12]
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
