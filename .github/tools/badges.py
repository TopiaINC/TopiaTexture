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
STEEL = dict(w='ffffff', s='c0cbdc', S='8b9bb4', k='000000')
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
 # from here on: things
 ('torch', dict(r='e43b44', o='f77622', y='feae34', w='fff6b0', b='c8844c', B='8a5030', d='5c3020', g='8b9bb4'), """
  .......r.... ......rro... ......roor.r .....rrooorr .....royyoor .....royyyor ....gryywyor ...bBgyyyor. ..bBBdggoo.. .bBBd....... bBBd........ BBd........."""),
 ('sunglasses', dict(P='ff9cd0', p='f0418f', q='a82060', v='5a34c0', V='34187c', w='ffffff', a='ff9430', A='fec85c'), """
  ............ ............ PPPPPPPPPPPq pvwwvppvwwvq pvwvvqqvwvvq pvvvVqpvvvVq pvaaq..pvaaq paaAq..paaAq .qqq....qqq. ............ ............ ............"""),
 ('block', dict(w='ffffff', t='f0d0ff', T='d0a0f8', L='b468f0', l='c884ff', R='6c34c0', r='8a4ce0', y='fee761'), """
  .....tt..... ...wttttT... .wttttttttT. ttttttttTTTT LttttttttTTR LLLttttTTRRR lLLLLttRRRRR lLLyLLRRRRRR lLyyyLRRRrRR lLLyLLRRrrrR .LLLLLRRRrR. ...LLLRRR..."""),
 ('guitar', dict(P='ff9cd0', p='f0418f', q='a82060', w='ffffff', k='1c1030', n='c8844c', N='7c4828', h='c0cbdc', H='8b9bb4'), """
  ....hhHH.... ....hhHH.... .....nN..... .....nN..... .PP..nN..pq. .Ppp.nN.ppq. .PpppnNpppq. ..Pppkkppq.. .Pppwkkwppq. Pppppkkppppq Ppppwwwwpppq .qqqqqqqqqq."""),
 ('ring', dict(w='ffffff', y='fee761', o='feae34', d='c8641c', c='9cf4ff', b='2ccdf4', B='0c78c0'), """
  ...cccbb.... ..cwwcbbB... ..ccccbbB... ...ccbBB.... ..yyybBooo.. .ywyo..yood. .yyo....ood. wyo......ood wyo......ood .yyo....ood. .yyyo..oodd. ..oooooddd.."""),
 ('swords', dict(w='ffffff', b='9cf4ff', B='2c9ce8', p='ffc4e4', P='ff6cb4', q='c02878', y='fee761', o='f77622', h='8a4a30'), """
  wb........pp bwB......pPq .bwB....pPq. ..bwB..pPq.. ...bwBpPq... ....bwPq.... ....pPwB.... y..pPqbwB..o yypPq..bwBoo .yyq....Boo. .hyyy..oooh. hh.yy..oo.hh"""),
 ('moon', dict(w='ffffff', y='dce4ff', o='a4b0ec', d='6c74c4', f='fee761', k='2c2c5c'), """
  ....wyyo.... ..wwyyo..... .wwyyo..f... .wyyo..fff.. wyyyo...f... wyyyo....... wyyyyo...... yyokyyo....o yyyyyyyyyyoo .yyoyyyyyod. .ooyyyyood.. ...ooddd...."""),
 ('disco', None, None),
 ('boombox', dict(STEEL, P='ff9cd0', p='f0418f', q='a82060', b='2ce8f5', B='0095e9'), """
  ..sssssssS.. .ss......SS. PPPPPPPPPPPp PpbbbBBBpwpq PpbbBBBBpwpq Pppppppppppq PsSspppsSspq sSkSSpsSkSSq SkwkSpSkwkSq sSkSSpsSkSSq pSSSpppSSSpq qqqqqqqqqqqq"""),
 ('console', dict(L='d0a8ff', u='9a5cf4', U='5c34b0', k='000000', g='3e8948', G='63c74d', w='ffffff', r='ff4c78', p='feae34'), """
  .LLLLLLLLLu. LuuuuuuuuuuU LukkkkkkkkuU LukGGGGGGkuU LukGwGGGGkuU LukGGGwGGkuU LukggggggkuU LukkkkkkkkuU LuuuuuuuurrU LukuuuuuurrU LkkkuuppuuUU .UkUUUppUUU."""),
]
# The beta badge is older than this list: icon 84 of title_ico_tab.png, and at the same place in item/title_ico_model.png. Number and colours stay, players wear it.
# The owner wants the star person there (2026-12-31), the same picture as the starman badge.
BETA = (168, 56, *BADGES[0][1:])
# The Laser Tag teams, the last four places of badges.png (\uEC5C-\uEC5F, LaserTagTeam in TopiaCore). Chat and tab list only: nobody owns one, so no item.
TEAMS = [
 ('ruby', dict(w='ffffff', a='ffc8c0', b='ff8494', c='f83c5c', d='c81c4c', e='8c1044', f='500c34'), """
  ............ ..bbbaaccc.. .awbaaaaccd. awbaaaaaacdd bbbbbbbccccd cccwbbcccdee .ccwbbcccde. ..cbbbccde.. ...cbbcce... ....bbce.... .....ce..... ............"""),
 ('lapis', dict(w='ffffff', a='b8ecff', b='6cb0ff', c='3c74f4', d='2448c4', e='1c2c8c', f='141c58', y='ffd048'), """
  .....bc..... ...aaabcc... .aaaabbcccc. baaawwbccccd bbbbwbbccydd bbbbbbbcyydd bbbbbccyyddd bbbcccyycddd beecccyccffd .eeeecccfff. ...eeefff... .....ef....."""),
 ('emerald', dict(w='ffffff', a='dcffb8', b='84f088', c='34c868', d='149058', e='0c6050', f='0c3c3c'), """
  .abbbbbbbbc. abbbbbbbbccd bbccccccccdd bbcaaaaabcdd bbcawwabbcdd bbcawabbbcdd bbcaabbbbcdd bbcabbbbwcdd bbcbbbbbbcdd bccdddddddde cdddddddddee .deeeeeeeee."""),
 ('amethyst', dict(w='ffffff', a='ffd4fc', b='e09cff', c='b064f8', d='7c38d0', e='50209c', f='2c1460'), """
  .....aa..... ....aabb.... ...aabbcc... ..waabbccd.. .waaabbcccd. waaaabbccccd wbaaabbcccde bbbaabbccdde .bbbabbcdde. ..bbbbbdde.. ...cccdde... ....ccde...."""),
]
# The team bar of Laser Tag (\uEC64-\uEC66, LaserTagTeamBar): a head and a skull that take the team's colour, and the gem of a team that is gone.
BAR = [
 ('head', dict(w='ffffff', g='b0b0b0', k='181818', h='6c6c6c'), """
  ..wwwwwwww.. .wwwwwwwwwg. wwwwwwwwwwgg wwwwwwwwwwgg wkkkkkkkkkkg wkhhkkkkkkkg wkhkkkkkkkkg wkkkkkkkkkkg wwwwwwwwwwgg .wwwggggwwg. .wwwwwwwwgg. ..gggggggg.."""),
 ('skull', dict(w='ffffff', g='b0b0b0', k='181818'), """
  ..wwwwwwww.. .wwwwwwwwwg. wwwwwwwwwwgg wwkkkwwkkkgg wwkkkwwkkkgg wwkkkwwkkkgg wwwwwkkwwwgg .wwwwwwwwgg. ..wwwwwwgg.. ..wkwkwkwg.. ..wkwkwkwg.. ...wwwwgg..."""),
 ('gone', dict(w='c8c8d0', a='a8a8b4', b='8c8c98', c='70707c', d='585864', e='40404a', f='303038', k='101014'), """
  ............ ..bbbaakcc.. .awbaakaccd. awbaaakaacdd bbbbbbbkcccd cccwbbckcdee .ccwbbkccde. ..cbbkccde.. ...cbbkce... ....bbce.... .....ce..... ............"""),
]
SHEETS, TITLES, GAME = 'assets/clubtopia/textures/cosmetics/badges/', 'assets/clubtopia/textures/interface/titles/', 'assets/clubtopia/textures/games/lasertag/'
def disco():
    """A mirror ball: 2 x 2 mirrors, some of them with the light of a lamp in them."""
    im = Image.new('RGBA', (12, 12)); p = im.load(); grey = ['3a4466', '5a6988', '8b9bb4', 'c0cbdc', 'ffffff']; lamp = {(1, 3): 'f0418f', (3, 1): '2ce8f5', (4, 3): '9a5cf4', (3, 4): 'f0418f', (0, 2): '2ce8f5', (2, 4): '0095e9', (4, 1): 'ff84bc', (2, 2): 'ff9cd0'}
    for y in range(12):
        for x in range(12):
            if (x - 5.5) ** 2 + (y - 5.5) ** 2 > 36: continue
            t = (x // 2, y // 2); v = 4.4 - (t[0] + t[1]) * .48 + (.5 if sum(t) % 2 else -.3); p[x, y] = rgb(lamp.get(t, grey[max(0, min(4, round(v)))]))
    for x, y in ((3, 2), (2, 3), (3, 3), (2, 2)): p[x, y] = rgb('ffffff')
    return im
def rgb(h): return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
def icon(pal, rows):
    im = Image.new('RGBA', (14, 14))
    if rows is None: im.paste(disco(), (1, 1))
    rows = (rows or '............ ' * 12).split(); assert len(rows) == 12 and all(len(r) == 12 for r in rows), [r for r in rows if len(r) != 12]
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
    tab, item = Image.new('RGBA', (14 * 16, 28)), Image.new('RGBA', (128, 128)); base = json.load(open('assets/clubtopia/models/item/cosmetics/badges/beta.json'))
    for n, (name, pal, rows) in enumerate(BADGES):
        im = icon(pal, rows); assert im.getbbox()[2] == 14, name + ' is narrower, that pulls the title to the left'; tab.paste(im, (n % 16 * 14, n // 16 * 14)); x, y = n % 8 * 16 + 1, n // 8 * 16 + 1; item.paste(im, (x, y))
        m = json.loads(json.dumps(base)); m['textures']['1'] = 'clubtopia:item/cosmetics/badges/badges'
        for f in m['elements'][1]['faces'].values(): f['uv'] = [x / 8, y / 8, (x + 14) / 8, (y + 14) / 8]
        json.dump(m, open(f'assets/clubtopia/models/item/cosmetics/badges/{name}.json', 'w'), indent=2)
        json.dump(dict(model=dict(type='minecraft:model', model='clubtopia:item/cosmetics/badges/' + name, tints=[dict(type='minecraft:dye', default=-1)])), open(f'assets/clubtopia/items/titles/{name}.json', 'w'), indent=2)
    assert len(BADGES) <= 28, 'the last four places are the Laser Tag teams'
    for n, (name, pal, rows) in enumerate(TEAMS):
        im = icon(pal, rows); assert im.getbbox()[2] == 14, name; tab.paste(im, ((12 + n) * 14, 14))
    bar = Image.new('RGBA', (14 * len(BAR), 14))
    for n, (name, pal, rows) in enumerate(BAR):
        im = icon(pal, rows); assert im.getbbox()[2] == 14, name; bar.paste(im, (n * 14, 0))
    bar.save(GAME + 'lasertag_bar.png', optimize=True)
    for sheet in (SHEETS + 'title_ico_tab.png', 'assets/clubtopia/textures/item/cosmetics/badges/title_ico_model.png'):
        im = Image.open(sheet).convert('RGBA'); im.paste(icon(*BETA[2:]), BETA[:2]); im.save(sheet, optimize=True)
    tab.save(SHEETS + 'badges.png', optimize=True); item.save('assets/clubtopia/textures/item/cosmetics/badges/badges.png', optimize=True)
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
def popup():
    """What comes up on the screen when somebody puts a badge on (font badge_popup, BadgePopup in TopiaCore): the badge, big, sparkles around it and the name under
    it. It is the title of the game, which draws every pixel of a font four times as big. The sparkles have half that size: 60 x 32, shown 16 high."""
    rays, hearts = Image.new('RGBA', (60, 32)), Image.new('RGBA', (60, 32)); white = (255, 255, 255, 255)
    for x, y, r in ((7, 8, 2), (51, 6, 2), (11, 24, 1), (48, 23, 1)):
        for k in range(1, r + 1):
            for q in ((x + k, y), (x - k, y), (x, y + k), (x, y - k)): rays.putpixel(q, white)
        hearts.putpixel((x, y), white)
    for im in (rays, hearts):                                         # nearly invisible corners: the game measures how wide a picture is, and both must be 60
        im.putpixel((59, 0), (255, 255, 255, 1))
    sheet = Image.new('RGBA', (60, 64)); sheet.paste(rays, (0, 0)); sheet.paste(hearts, (0, 32)); sheet.save(SHEETS + 'popup_sparkles.png', optimize=True)
    spaces = {chr(0xE000 + i): 2 ** i for i in range(9)} | {chr(0xE010 + i): -2 ** i for i in range(9)} | {' ': 4}
    chat = [p for p in json.load(open('assets/minecraft/font/default.json'))['providers'] if p.get('file') in ('clubtopia:cosmetics/badges/title_ico_tab.png', 'clubtopia:cosmetics/badges/badges.png')]; assert len(chat) == 2
    json.dump(dict(providers=[dict(type='space', advances=spaces), *(p | dict(ascent=1, height=14) for p in chat),
        dict(type='bitmap', file='clubtopia:cosmetics/badges/popup_sparkles.png', ascent=2, height=16, chars=['\ue100', '\ue101']),
        dict(type='bitmap', file='clubtopia:interface/titles/title_letters.png', ascent=-15, height=7, chars=[''.join(sorted(FONT))])]), open('assets/clubtopia/font/badge_popup.json', 'w'), indent=2)
if __name__ == '__main__': main(); popup()
