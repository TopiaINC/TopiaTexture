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
PAL = dict(l='fff09a', y='ffc838', o='dd8f1e', d='8c4a14', w='ffffff', v='b4b8e0', V='8488b8', P='ff84bc', p='f0418f', q='a82060', g='8ce05c', G='4cb040', D='2c7838', k='1c1030',
           b='2468c8', B='7cd4ff', r='e8344c', R='a01c3c', u='8050e0', U='5c34b0', n='b8784c', N='7c4828', s='d8dcf4', c='48c8f0', m='b070ff', M='7038c8')
BADGES = [
 ('starman', '.....ll..... .....ly..... ....lyyo.... lllllyyyyooo .lyyyyyyyyo. ..lykyykyo.. ..lykyykyo.. ..lyyyyyyo.. .lyyyyyyyyo. .lyyyooyyyo. .lyo....oyo. .oo......oo.'),
 ('dj', '...wwwwww... ..wwvvvvww.. .wwv....vvw. .wv......vw. .wv......vw. .wv......vw. PPpq....qPPp PwPq....qPwP PPpq....qPPp Pppq....qPpp pppq....qppp .pq......qp.'),
 ('froggy', '.gg......gg. gwwg....gwwg gwkg....gkwg gggGggggGggg gggggggggggg ggggGggGgggg gPggggggggPg gkgggggggGkG gGkkkkkkkkGG GGGGGGGGGGGG .GDDDDDDDDG. ..DDDDDDDD..'),
 ('party', '.....ly..... ....lyyo.... .....yo..... .....Pp..... ....cPpp.... ....cccp.... ...PPccpp... ...PPPccp... ..cPPPpccp.. ..cccPPppq.. .wwwwwwwwww. wvwvwvwvwvwv'),
 ('astro', '.....rr..... ....rrRR.... ....wwvv.... ...wwwvvv... ...wBBbbv... ...wBbbbv... ...wwwvvv... ..rwwwvvvR.. .rrwwwvvvRR. .rr.VVVV.RR. ....lyoo.... .....yo.....'),
 ('gamer', '............ .uuu....uuu. uuuuuuuuuuuu uuwuuuuuuyuu uwwwuuuugurU uuwuuuuuucuU uuuukuukuuuU uuuuuuuuuuUU uuuUUUUUUuUU uuU......UUU .UU......UU. ............'),
 ('champion', '..llyyyyyy.. yylyyyyyyoyo y.lyywyyyo.o y.lywwwyyo.o .ylyywyyyoo. ...lyyyyo... ....lyyo.... .....yo..... .....yo..... ....lyyo.... ...nnnnnn... ..NNNNNNNN..'),
 ('builder', '..wsssssss.. .wsssssssvv. .ssssssssvV. .VVVVVVVVV.. .....nN..... .....nN..... .....nN..... .....nN..... .....nN..... .....nN..... .....rR..... .....rR.....'),
 ('bughunter', '..k......k.. ...k.kk.k... ....kwwk.... k..mmkkmm..k .kmwmkkmmMk. ..mmmkkmmM.. kkmkmkkmkMkk ..mmmkkmmM.. .kmmmkkmmMk. k.mkmkkmkM.k ...mmkkMM... ....MkkM....'),
 ('rich', '...llllll... ..lyyyyyyo.. .lyyyddyyyo. lyyyddddyyyo lyyddyyddyyo lyyddyyyyyyo lyyddyyyyyyo lyyddyyddyyo lyyyddddyyyo .lyyyddyyyo. ..lyyyyyyo.. ...oooooo...'),
]
TITLES = 'assets/minecraft/textures/clubtopia/titles/'
def rgb(h): return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
def icon(rows):
    rows = rows.split(); assert len(rows) == 12 and all(len(r) == 12 for r in rows), rows
    im = Image.new('RGBA', (14, 14)); p = im.load()
    for y, r in enumerate(rows):
        for x, v in enumerate(r):
            if v != '.': p[x + 1, y + 1] = rgb(PAL[v])
    o = im.copy(); q = o.load()                                       # the black outline every picture of ours has
    for y in range(14):
        for x in range(14):
            if not p[x, y][3] and any(0 <= x + a < 14 and 0 <= y + b < 14 and p[x + a, y + b][3] for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))): q[x, y] = (0, 0, 0, 255)
    return o
def main():
    tab, item = Image.new('RGBA', (14 * 16, 14)), Image.new('RGBA', (64, 64)); base = json.load(open('assets/clubtopia/models/titles/beta.json'))
    for n, (name, rows) in enumerate(BADGES):
        im = icon(rows); tab.paste(im, (n * 14, 0)); x, y = n % 4 * 16 + 1, n // 4 * 16 + 1; item.paste(im, (x, y))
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
