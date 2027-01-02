#!/usr/bin/env python3
"""Draws the shop menu art and writes its fonts. Run from the pack root.

    python3 .github/tools/shop_art.py

The look follows the pack's other menus (grey title plate, steel frame, bright tiles with a
white shelf, dark text plates), but every pixel is drawn here. Needs Pillow. Lives in
.github so it is left out of the published pack. Positions are shared with
ShopScreen.java in TopiaCore.
"""
import json, math, os, sys
from PIL import Image, ImageDraw
sys.dont_write_bytecode = True
import shop_backdrop as world       # our own characters, houses and clouds, from the wall behind the shopkeeper

TEX = 'assets/clubtopia/textures/interface/shop/'
FONT = 'assets/clubtopia/font/'
os.makedirs(TEX, exist_ok=True)
for old in os.listdir(TEX): os.remove(TEX + old)
for old in os.listdir(FONT):
    if old.startswith('shop'): os.remove(FONT + old)

BLACK, WHITE, WINDOW, WINDOW_D, TITLE = '#000000', '#ffffff', '#c6c6c6', '#7e7e7e', '#2e2e2e'
NAVY_D, NAVY, STEEL_D, STEEL, STEEL_L, STEEL_XL = '#262b44', '#3a4466', '#5a6988', '#8b9bb4', '#778fb5', '#c0cbdc'
PLATE = '#2c2b38'
# highlight, base, facet, lip, lip end, glow, glow centre
PINK = ('#ff9bf0', '#d653d9', '#e271e4', '#8a1f9c', '#5d0f73', '#ee8cf0', '#ffc2fb')
RED = ('#ff9a98', '#e0504f', '#f56a66', '#8f1540', '#5a0330')
GREEN = ('#b4f07a', '#4fb53c', '#6fcb4d', '#1c6b3f', '#0d4430')
GREY = ('#a9b4c8', '#6b7690', '#7b87a2', '#414a63', '#2b3247')

# The menus' own 5x5 font: these are the shapes of the letters in the other menus' titles. J, Z and the
# signs do not occur there and are drawn to match. ShopScreen.glyphWidth has to know the widths.
GLYPHS = {
 'A':'.###. #...# ##### #...# #...#','B':'####. #...# ####. #...# ####.','C':'.###. #...# #.... #...# .###.',
 'D':'####. #...# #...# #...# ####.','E':'##### #.... ####. #.... #####','F':'##### #.... ####. #.... #....',
 'G':'.###. #.... #.### #...# .###.','H':'#...# #...# ##### #...# #...#','I':'##### ..#.. ..#.. ..#.. #####',
 'J':'##### ...#. ...#. #..#. .##..','K':'#...# #..#. ###.. #..#. #...#','L':'#.... #.... #.... #.... #####',
 'M':'##.## #.#.# #.#.# #...# #...#','N':'##..# #.#.# #..## #...# #...#','O':'.###. #...# #...# #...# .###.',
 'P':'####. #...# #...# ####. #....','Q':'.###. #...# #.#.# #..#. .##.#','R':'####. #...# ####. #...# #...#',
 'S':'.#### #.... .###. ....# ####.','T':'##### ..#.. ..#.. ..#.. ..#..','U':'#...# #...# #...# #...# .###.',
 'V':'#...# #...# .#.#. .#.#. ..#..','W':'#...# #.#.# #.#.# #.#.# .#.#.','X':'#...# .#.#. ..#.. .#.#. #...#',
 'Y':'#...# #...# .#### ....# .###.','Z':'##### ...#. ..#.. .#... #####',
 '0':'.###. #...# #...# #...# .###.','1':'..#.. ###.. ..#.. ..#.. #####','2':'####. ....# .###. #.... #####',
 '3':'####. ....# .###. ....# ####.','4':'..##. .#.#. #..#. ##### ...#.','5':'##### #.... ####. ....# ####.',
 '6':'.#### #.... ####. #...# .###.','7':'##### ....# ...#. ..#.. ..#..','8':'.###. #...# .###. #...# .###.',
 '9':'.###. #...# .#### ....# ####.',',':'.. .. .. .# #.','.':'. . . . #','!':'# # # . #',"'":'# # . . .',
 '-':'... ... ### ... ...','+':'... .#. ### .#. ...','&':'.##.. #..#. .##.# #..#. .##.#','/':'..# ..# .#. #.. #..',
 '_':'..... ..... ..... ..... #####','?':'####. ....# .###. ..... .#...',':':'. # . # .',
}
def width(s): return sum(4 if c == ' ' else len(GLYPHS[c].split()[0]) + 1 for c in s) - 1
def text(im, x, y, s, col, shadow=None):
    if shadow: text(im, x, y + 1, s, shadow)
    d = ImageDraw.Draw(im)
    for c in s:
        if c == ' ': x += 4; continue
        rows = GLYPHS[c].split()
        for j, r in enumerate(rows):
            for i, v in enumerate(r):
                if v == '#': d.point((x + i, y + j), col)
        x += len(rows[0]) + 1
def new(w, h): im = Image.new('RGBA', (w, h)); return im, ImageDraw.Draw(im)
def clear(im, *pts):
    for p in pts: im.putpixel(p, (0, 0, 0, 0))
def rect(d, x0, y0, x1, y1, c): d.rectangle((x0, y0, x1, y1), c)
def sprite(im, x, y, rows, pal):
    d = ImageDraw.Draw(im)
    for j, r in enumerate(rows):
        for i, c in enumerate(r):
            if c != '.': d.point((x + i, y + j), pal[c])

def hud_icon(name):
    """The HUD's own icon: the last 12 columns of its counter bar, without the see-through bar."""
    im = Image.open(f'assets/clubtopia/textures/interface/hud/{name}_hud_backdrop.png').convert('RGBA').crop((33, 0, 45, 12))
    im.putalpha(im.getchannel('A').point(lambda a: 255 if a == 255 else 0))
    return im

# -- building blocks in the style of the other menus
def tile(im, x0, y0, x1, y1, pal, lip=2):
    """Coloured slab: black outline, light top edge, diagonal facets, dark lip."""
    d = ImageDraw.Draw(im); hi, base, facet, dark, dark2 = pal[:5]
    rect(d, x0, y0, x1, y1, BLACK); rect(d, x0 + 1, y0 + 1, x1 - 1, y1 - 1, base)
    for y in range(y0 + 2, y1 - lip):
        k = (y1 - lip - y) // 2 * 2
        for x in range(x0 + 1, x1):
            if x - x0 < (y1 - y0) // 2 - k + 2 or 0 < x1 - x < (y1 - y0) // 2 + 6 - k: d.point((x, y), facet)
    rect(d, x0 + 1, y0 + 1, x1 - 1, y0 + 1, hi); rect(d, x0 + 3, y0 + 1, x0 + 6, y0 + 1, WHITE)
    rect(d, x0 + 1, y1 - lip, x1 - 1, y1 - 1, dark); rect(d, x0 + 1, y1 - 1, x0 + 2, y1 - 1, dark2); rect(d, x1 - 2, y1 - 1, x1 - 1, y1 - 1, dark2)
def button(im, x0, y0, x1, y1, pal, label):
    tile(im, x0, y0, x1, y1, pal, 3)
    text(im, (x0 + x1 + 1 - width(label)) // 2, y0 + (y1 - y0 - 5) // 2, label, WHITE, pal[3])
def plate(im, x0, y0, x1, y1):
    """Dark text plate in a steel rim."""
    d = ImageDraw.Draw(im)
    rect(d, x0, y0, x1, y1, BLACK); rect(d, x0 + 1, y0 + 1, x1 - 1, y1 - 1, STEEL); rect(d, x0 + 1, y0 + 1, x1 - 1, y0 + 1, STEEL_XL)
    rect(d, x0 + 1, y1 - 1, x1 - 1, y1 - 1, STEEL_D); rect(d, x0 + 2, y0 + 2, x1 - 2, y1 - 2, BLACK); rect(d, x0 + 3, y0 + 3, x1 - 3, y1 - 3, PLATE)
def balance_plates(im):
    """Coins and stars. 14 px clear inside, for the 12 px HUD icons."""
    plate(im, 27, 112, 86, 129); plate(im, 89, 112, 148, 129)
def shelf(d, x0, x1, y):
    rect(d, x0, y, x1, y + 3, BLACK); rect(d, x0 + 1, y + 1, x1 - 1, y + 2, WHITE); rect(d, x0 + 1, y + 1, x0 + 4, y + 2, WINDOW)
def slot(d, x0, y0, x1, y1):
    """Empty rounded slot, as in the friends menu."""
    rect(d, x0, y0, x1, y1, NAVY_D)
    for p in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)): d.point(p, NAVY)
    rect(d, x0 + 1, y1 + 1, x1 - 1, y1 + 1, STEEL_D); rect(d, x0 + 3, y1 + 1, x0 + 4, y1 + 1, STEEL_L)

def window(title):
    im, d = new(176, 133)
    rect(d, 2, 6, 173, 132, BLACK); rect(d, 1, 7, 174, 132, BLACK); rect(d, 0, 8, 175, 132, BLACK)
    rect(d, 2, 7, 172, 132, WINDOW); rect(d, 1, 8, 174, 132, WINDOW)
    rect(d, 2, 7, 171, 8, WHITE); rect(d, 1, 8, 2, 132, WHITE); d.point((3, 9), WHITE); rect(d, 5, 9, 171, 9, WINDOW_D); d.point((4, 10), WINDOW_D)
    rect(d, 173, 10, 174, 132, '#555555'); d.point((172, 10), WINDOW_D)
    # title plate, the size and place every menu has
    rect(d, 22, 0, 153, 15, BLACK); rect(d, 21, 1, 154, 14, BLACK); rect(d, 22, 1, 153, 14, WHITE); rect(d, 22, 8, 23, 14, WINDOW); rect(d, 152, 8, 153, 14, WINDOW)
    rect(d, 23, 2, 152, 13, WINDOW_D); rect(d, 24, 3, 151, 13, WINDOW); rect(d, 25, 14, 151, 14, WHITE); rect(d, 23, 14, 24, 14, WINDOW)
    text(im, 88 - width(title) // 2, 6, title, TITLE)
    # steel frame
    rect(d, 7, 20, 168, 131, BLACK); rect(d, 6, 21, 169, 130, BLACK); rect(d, 5, 22, 170, 129, BLACK)
    rect(d, 7, 21, 168, 130, NAVY); rect(d, 6, 22, 169, 129, NAVY); rect(d, 169, 24, 169, 129, NAVY_D); rect(d, 8, 130, 168, 130, NAVY_D)
    return im, d
# -- the lists: 5 rows of 2, the item in its slot and the price beside it, a scroll bar in the last column
LILAC = ('#cdb0ff', '#7f4fe0', '#9366ee', '#43249c', '#2d1670', '#a783f6', '#c9b0ff')
LIME = ('#c8f58a', '#46ad3c', '#5cc148', '#1c6b3f', '#0d4430', '#7fd65a', '#b4f07a')
AMBER = ('#ffe89a', '#f29a1c', '#ffae30', '#a8481a', '#742a12', '#ffc648', '#ffe48a')
ROWS, CARD_W = 5, 72
def flat_plate(d, x0, x1):
    """Text plate under a list. No steel rim: the last row ends right above it."""
    rect(d, x0, 113, x1, 128, BLACK); rect(d, x0 + 1, 114, x1 - 1, 127, PLATE); rect(d, x0 + 1, 128, x1 - 1, 128, STEEL_D)
def list_panel(title):
    im, d = window(title)
    for r in range(ROWS):
        for g in range(2):
            x, y = 7 + CARD_W * g, 23 + 18 * r
            slot(d, x + 1, y + 1, x + 71, y + 16)
    # scroll bar, as in the friends menu: arrows in the first and last row, the handle runs between them
    rect(d, 153, 23, 168, 112, BLACK); rect(d, 154, 24, 167, 111, STEEL_D); rect(d, 154, 24, 167, 24, STEEL_L); rect(d, 154, 111, 167, 111, NAVY)
    rect(d, 155, 34, 166, 101, NAVY_D); rect(d, 155, 34, 166, 34, BLACK)
    for i in range(4):
        d.line((160 - i, 27 + i, 161 + i, 27 + i), WHITE); d.line((160 - i, 108 - i, 161 + i, 108 - i), WHITE)
    d.line((157, 31, 164, 31), NAVY); d.line((160, 109, 161, 109), NAVY)
    return im, d
for name, title in (('hats', 'HATS'), ('items', 'ITEMS'), ('titles', 'BADGES')):
    im, d = list_panel(title); flat_plate(d, 27, 86); flat_plate(d, 89, 148); im.save(TEX + f'list_{name}.png')
im, d = list_panel('MY LISTINGS'); flat_plate(d, 27, 148); im.save(TEX + 'listings.png')

# one card per list, in the colour of its button on the start menu
for name, pal in (('hats', LIME), ('items', LILAC), ('titles', AMBER), ('own', PINK)):
    im, d = new(73, 19); rect(d, 0, 0, 72, 18, BLACK)
    for y in range(1, 18):
        for x in range(1, 18):
            r = (x // 2 * 2 - 8) ** 2 + (y // 2 * 2 - 8) ** 2
            d.point((x, y), pal[6] if r < 24 else pal[5] if r < 62 else pal[1])
    rect(d, 1, 1, 17, 1, pal[0]); rect(d, 1, 17, 17, 17, pal[3])
    rect(d, 19, 1, 71, 17, pal[3]); rect(d, 19, 1, 71, 1, pal[1]); rect(d, 20, 2, 70, 16, PLATE)
    im.save(TEX + f'card_{name}.png')
im, d = new(12, 9); rect(d, 0, 0, 11, 8, BLACK); rect(d, 0, 0, 11, 7, STEEL); rect(d, 0, 0, 11, 0, STEEL_XL); rect(d, 0, 7, 11, 7, STEEL_D); rect(d, 3, 2, 8, 5, STEEL_D); rect(d, 4, 3, 7, 4, STEEL_XL)
im.save(TEX + 'handle.png')
im, d = new(16, 15); rect(d, 0, 0, 15, 14, BLACK); rect(d, 1, 1, 14, 13, STEEL_D); rect(d, 1, 1, 14, 1, STEEL_L); rect(d, 1, 12, 14, 13, NAVY)
clear(im, (0, 0), (15, 0), (0, 14), (15, 14))
for i in range(4): d.line((6 + i, 6 - i, 6 + i, 6 + i), WHITE); d.point((6 + i, 7 + i), NAVY_D)
im.save(TEX + 'back.png')

# -- the world of the marketplace scenes: wavy clouds, ringed planets, platforms and blocky players
W, INKY = world, (0, 0, 0, 255)
GOODS = {
 'felt': (['......3222.......', '.w...322221......', '.yw..3222211.....', '..ww.3222211.....', '..yw322222111....', '...ywOOOYYYo.....',
           '...oyOOOYbYoo....', '3...oOOOYYYoo..22', '332.oooooooo.2221', '.332222222222211.', '...22221111111...'],
          {'3': W.FELT[3], '2': W.FELT[2], '1': W.FELT[1], 'O': W.ORANGE[2], 'o': W.ORANGE[1], 'Y': W.GOLD[2], 'b': W.ORANGE[0], 'w': W.GOLD[3], 'y': W.GOLD[2]}),
 'king': (['......l......', '.....lgh.....', 'l....lgh....g', 'lg..lgggh..gh', 'lgg.lgggh.ggh', 'lggglgggggggh', 'lgRRggBBggRRh',
           'lgRrggBeggRrh', 'lgggggggggghh', 'ohhhhhhhhhhho'],
          {'l': W.GOLD[3], 'g': W.GOLD[2], 'h': W.GOLD[1], 'o': W.GOLD[0], 'R': W.RED[2], 'r': W.RED[1], 'B': W.AQUA[2], 'e': W.AQUA[1]}),
 'cone': (['....wv.....', '...wwwv....', '....wv.....', '....pq.....', '...lpqq....', '...yypq....', '..lppyyq...', '..lpppqq...', '.lyyppqqq..',
           '.lppyyyqq..', 'lpppppqyyq.', 'wwvwwvwwvwv', '.wv.wv.wv..'],
          {'w': W.CREAM[3], 'v': W.CREAM[1], 'l': W.PINK[3], 'p': W.PINK[2], 'q': W.PINK[1], 'y': W.GOLD[2]}),
 'plush': (['.ll.......bb.', 'lbbb.....bbd.', 'lbbbbbbbbbbd.', '.lbbbbbbbbd..', 'lbbbbbbbbbbd.', 'lbKbbbbbKbbd.', 'lbKbbKbbKbbd.', 'ppbbKbKbbppd.',
            '.lbcccccbbd..', 'bbccccccccbdd', 'bbccccccccbdd', '.bbccccccbdd.', '.bbbd..bbbd..'],
           {'l': W.BLUE[3], 'b': W.c('6f8df2'), 'd': W.c('4a55c4'), 'c': W.STONE[3], 'p': W.PINK[3], 'K': W.INK}),
 'mug': (['..s...s....', '..ss..ss...', '...s...s...', '...........', 'wwwwwwwwv..', 'wkkkkkkkv..', 'wwwwwwwwvvv', 'wrrwrrwwv.v', 'wrrrrrwwv.v', 'wwrrrwwwvvv',
          'wwwrwwwwv..', '.wwwwwvv...'],
         {'w': W.CREAM[3], 'v': W.CREAM[1], 'k': W.WOOD[1], 'r': W.RED[2], 's': W.c('e2d0ff')}),
}
W.SPR.update(GOODS)
SKY = W.cs('17408a 1c2b5e 40296f 7642ba c062dc ffb6f0')
STARS = W.cs('1f6cb0 2f5490 7442b0 a868e4 ffaef0 ffecfc')          # each a little lighter than its cloud
def sky(w, h, start, clouds=None):
    """The one sky of all scenes: six flat cloud layers in long waves with plus-shaped stars. start is where the window begins.
    clouds are the six colours of another planet's sky."""
    SKY, STARS = (clouds, [W.mix(q, W.c('ffffff'), .28) for q in clouds]) if clouds else (globals()['SKY'], globals()['STARS'])
    im = Image.new('RGBA', (W.W, W.H), INKY); L = W.Layer()
    waves = ((.10, .10, 21, .3, 9), (.26, .08, 27, 2.1, 12), (.41, .09, 24, 4.4, 10), (.58, .10, 29, 1.2, 13), (.79, .08, 22, 3.3, 11))
    def layer(x, y):
        n = 0
        for base, amp, length, turn, short in waves:
            a = x + start
            n += y > h * (base + amp * math.sin(a / length + turn) + amp * .45 * math.sin(a / short + turn))
        return n
    for y in range(h):
        for x in range(w): L.px(x, y, SKY[layer(x, y)])
    for j in range(h // 13 + 1):
        for i in range(w // 15 + 1):
            if W.h(i, j, start) < .3: continue
            x, y = i * 15 + 3 + int(W.h(i, j, start + 1) * 10), j * 13 + 3 + int(W.h(i, j, start + 2) * 8)
            col, big = STARS[layer(x, y)], W.h(i, j, start + 3) > .6
            for k in range(-2 if big else -1, 3 if big else 2): L.dots(col, (x + k, y), (x, y + k))
            if big: L.px(x, y, W.mix(col, W.c('ffffff'), .5))
    W.put(im, L)
    return im
def ringed(im, cx, cy, r, ramp, ring=True):
    """A small round planet: one bright spot, a dark side, a grey ring laid across."""
    L, t = W.Layer(), -.62
    def band(front):
        for i in range(720):
            a = i * math.pi / 360
            if (math.sin(a) > 0) != front: continue
            u, v = r * 1.75 * math.cos(a), r * .3 * math.sin(a)
            x, y = round(cx + u * math.cos(t) - v * math.sin(t)), round(cy + u * math.sin(t) + v * math.cos(t))
            L.px(x, y + 1, W.c('6878a0')); L.px(x, y, W.c('c4d4e4'))
    if ring: band(False)
    L.ball(cx, cy, r, r, ramp); s = round(r * .4)
    L.rect(round(cx) - s, round(cy) - s, round(cx) - s + (r > 6), round(cy) - s, W.mix(ramp[3], W.c('ffffff'), .6))
    if ring: band(True)
    W.put(im, L.ink(INKY))
MINTY, FIRE, OCEAN, BERRY = W.cs('0c5058 1c8a5c 48b854 a4e464'), W.cs('8a3030 c85a30 f09a38 ffd060'), W.cs('0c3a98 1a62cc 48a0f4 9ce4ff'), W.cs('6a0a40 a81e60 d84888 ff94bc')
SLATE = W.cs('35355c 53557e 6c7298 93a4c0')
def platform(im, x0, x1, y, edge, steel=6, foot=None, bottom=0):
    """A chunky platform: bright top edge, a steel slab, and a brick foot (x0, x1) down to bottom."""
    if foot:
        L = W.Layer(); L.box(foot[0], y + steel, foot[1], bottom, W.bricks(SLATE, 8, 4, 3))
        for x in range(foot[1] - 4, foot[1] + 1):
            for j in range(y + steel, bottom + 1): L.px(x, j, W.mix(L.p[x, j], W.c('201c40'), .45))
        W.put(im, L.ink(INKY))
    L = W.Layer()
    L.rect(x0, y, x1, y, edge[3]); L.rect(x0, y + 1, x1, y + 2, edge[2]); L.rect(x1 - 5, y, x1, y + 2, edge[1]); L.rect(x1 - 5, y, x1, y, edge[2])
    W.put(im, L.ink(INKY)); L = W.Layer()
    L.rect(x0 + 2, y + 4, x1 - 2, y + 3 + steel, W.c('3c3c50')); L.rect(x0 + 2, y + 4, x1 - 2, y + 4, W.c('56566e'))
    for a, b in ((.42, .46), (.5, .53), (.57, .65), (.7, .82)): L.rect(round(x0 + (x1 - x0) * a), y + 4, round(x0 + (x1 - x0) * b), y + 3 + steel, W.c('56566e'))
    W.put(im, L.ink(INKY))

# Players, all drawn looking to the right. A head is 17 wide and 14 high, the body under it 11 wide and 14 high.
# The first five columns of a head are its dark side; the eyes sit at the two ends of the face.
def pal(**k): return {a: W.c(b) for a, b in k.items()}
SKINS = {'tan': W.cs('8a4a44 bc7458 e8a27c'), 'brown': W.cs('5c2c30 8a4838 b06a4c'), 'light': W.cs('9a5450 cc7c68 f8b494')}
HEADS = {
 'keeper': ['.sSSShhhhhhhhhhhh', '.sSSShhhhhhhhhhhh', '.sSSShhhhdddhhhhh', '.sSddhhdffffffdhh', '.sSddhdfffffffffd', '.sdddffffffffffff', '..dddfKffffffffKf', '..dddffffffffffff', '..dddffffffffffff', '...ddgggggggggggg'],
 'phones': ['........HH.......', '..SSSHHHLLHHHHHH.', '.SSSShhHHhhhhHHHh', '.SSSShHHhhhhHHhhh', 'sSSSShhhhhhhHhhhh', 'sSSSShhhhhhhhhhhh', 'sSSSShhhhhhhhhhhh', 'sSSSShhhhhhhddddh',
    'sSSSSShhhhddffffd', 'sSSSSShhddfffffff', 'sSSSddfKffffffffK', 'ssSSddfffffffffff', '.ssSddfffffffffff', '..ssdgggggggggggg'],
 'astro': ['...wwwwwwwwwwwwww..', '..mWWWWWWWWWWWWWWw.', '.mmmwvvVVvvvvvvvvvv', 'mmmmwvVVvvvvvvvvvu', 'nmmmwuuuuuuuuuuuuu', 'nmmmwShhHHhhhhhhh.', 'nmmmwShHhhhhhhhhh.', 'nnmmwShhhhhhddddh.',
    'nnmmwSShhhddfffff.', 'nnmmwddSddfffffff.', 'nnnmwddfKfffffffK.', 'nnnmwddffffffffff.', '.nnnwddffffffffff.', '..nnnwggggggggggg.'],
}
BODIES = {
 'keeper': ['nnnwWoooWwm', 'nnnmwWoWwmm', 'nnnmmwowmmm', 'nnnmmMomMmm', 'nnnmMMgMMmm', 'nnnmmmmmgmm', 'nnnnnnnnnnn', 'kkktttttttt', 'kkktttttttt'],
 'phones': ['nnnmmddddmm', 'nnnMMMddMMm', 'nnnMMwMMwMm', 'nnnmMwMMwmm', 'nnnmmmmmmmm', 'nnnmnnnnnmm', 'nnnnnnnnnnn', 'kkktttttttt', 'kkktttttttt'],
 'astro': ['nnnmmmmmmmm', 'nnnwwwwwwww', 'nnnwwwwwvpw', 'nnnwwwwwuqw', 'nnnmmmmmmmm', 'ooOOOOyOOOO', 'nnnmmmmmmmm', 'nnnwwwwwwww', 'nnnwwwwwwww'],
}
SUIT, BOOT = W.cs('5c6088 9094b4 c4c8dc f4f6ff'), W.cs('803410 b04c1c f08428 ffb858')
LOOKS = {   # clothes and colours; cuff is how much of the arm the sleeve covers
 'keeper': dict(skin='tan', hair=W.cs('2a1a20 40261f 5a3828 7c5238'), body=pal(n='1f2850', m='2f3f7c', M='3f56a0', w='c8c4d8', W='ffffff', o='e0852c', g='ffc83c', k='3c3850', t='5c5870'),
                sleeve=W.cs('8c88a8 bcb8d0 e4e2ee ffffff'), leg=W.cs('2c2a40 3c3850 5c5870 78748c'), shoe=W.cs('241418 3a2424 54342c 6e4838'), cuff=.55),
 'phones': dict(skin='light', hair=W.cs('5a2418 8c3c1e c0602a ee9444'), body=pal(n='14645c', m='22a07c', M='48cc94', w='e8fff0', k='1c2c60', t='2c4894'),
                sleeve=W.cs('14645c 1c8870 30b888 70e4ac'), leg=W.cs('1c2c60 1c2c60 2c4894 4468bc'), shoe=W.cs('8088a8 b4b8d0 e8e8f4 ffffff'), cuff=.7),
 'astro': dict(skin='brown', hair=W.cs('7a1850 a82468 e04890 ff90c0'), body=pal(n='7c80a4', m='b0b4cc', w='e4e8f4', v='ffd84c', p='ffd84c', u='e8a020', q='e8a020', o='b04c1c', O='f08428', y='ffe070'),
               sleeve=SUIT, leg=SUIT, shoe=BOOT, glove=BOOT, cuff=.72),
}
def limb(L, pts, w, ramp, end, at):
    """An arm or leg along pts, w px thick; from the share at on it has the colours of end."""
    path, cells = [], {}
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        n = max(abs(bx - ax), abs(by - ay)); path += [(round(ax + (bx - ax) * i / n), round(ay + (by - ay) * i / n)) for i in range(n)]
    path.append(pts[-1])
    for i, (x, y) in enumerate(path):
        for a in range(w):
            for b in range(w): cells[x + a, y + b] = end if i >= len(path) * at else ramp
    for (x, y), q in cells.items(): L.px(x, y, q[min(len(q) - 1, 3 if (x, y - 1) not in cells else 1 if (x, y + 1) not in cells or w > 3 and (x - 1, y) not in cells else 2)])
def player(im, x, y, who, near, far, legs, flip=False, held=None):
    """Draws a player with the feet on row y. x is the left edge of a 48 px wide field with the head at 14-30.
    near and far are the arms from the shoulder out, legs the two legs. held draws what the far hand holds."""
    q = LOOKS[who]; skin = SKINS[q['skin']]; glove = q.get('glove') or skin; h = q['hair']
    F, top = Image.new('RGBA', (W.W, W.H)), 26
    if held: held(F)
    if who == 'astro':                                        # the air on the back
        L = W.Layer(); L.rect(13, top + 1, 17, top + 8, W.c('9094b4')); L.rect(13, top + 1, 17, top + 1, W.c('e4e8f4')); L.rect(13, top + 3, 17, top + 4, W.c('f08428')); W.put(F, L.ink(INKY))
    L = W.Layer(); limb(L, far, 3, q['sleeve'], glove, q['cuff']); W.put(F, L.ink(INKY))
    L = W.Layer()
    for leg in legs: limb(L, leg, 4, q['leg'], q['shoe'], .6)
    L.rows(18, top, BODIES[who], q['body'] | {'d': skin[1]})
    face = dict(s=h[0], S=h[1], h=h[2], H=h[3], L=W.mix(h[3], W.c('ffffff'), .4), d=skin[1], f=skin[2], g=skin[1], K=INKY)
    if who == 'astro': face |= pal(w='ffffff', W='dce0f0', m='a8acc8', n='74789c', v='38b4f0', V='c0f4ff', u='1868b0')
    L.rows(14, top - len(HEADS[who]), HEADS[who], face); W.put(F, L.ink(INKY)); L = W.Layer()
    if who == 'keeper':
        L.rows(11, top - 18, ['......ccCCCC..CCC......', '.....bccCCCCCCCCCC.....', '.....bbcccccCCCCCC.....', '.....bbccccccccccc.....', '..Y..bbccccccccccc.....', '..YY.oOOOOOOOOOOOO.....', '...YYoOOOOOOOOOOOO.....', 'CCCCCCCCCCCCCCCCCCCCCCC', '.bbbbbbbbccccccccccccb.'],
               pal(b='3a3050', c='5a5070', C='7c7296', o='a8541c', O='e8892c', Y='ffe07c'))
    if who == 'phones':
        L.rows(14, top - 9, ['.pPp.', 'pPPPq', 'pPwPq', 'pPPPq', 'pPPPq', '.pqq.'], pal(p='e83c90', P='ff70b8', w='ffd0ec', q='981c64'))
        L.rect(16, top - 14, 17, top - 10, W.c('9094b4')); L.rect(17, top - 15, 29, top - 14, W.c('c4c8dc')); L.rect(17, top - 15, 29, top - 15, W.c('ffffff'))
    W.put(F, L.ink(INKY)); L = W.Layer(); limb(L, near, 3, q['sleeve'], glove, q['cuff']); W.put(F, L.ink(INKY))
    F = F.crop((0, 0, 48, 41))
    if flip: F = F.transpose(Image.FLIP_LEFT_RIGHT)
    im.alpha_composite(F, (max(0, x), y - 39), (max(0, -x), 0))
STAND = (((19, 33), (19, 36)), ((25, 33), (25, 36)))
STRIDE = (((19, 33), (16, 36)), ((25, 33), (28, 36)))
KNEE = (((19, 33), (18, 36)), ((25, 32), (30, 31), (30, 34)))
def crown(im, x, y): L = W.Layer(); L.rows(x, y, *GOODS['king']); W.put(im, L.ink(INKY))

def cargo(im, x, y, w, h, ramp):
    """A cargo crate: light top edge, dark right side, a band with a lock."""
    L = W.Layer(); r, b = x + w - 1, y + h - 1
    L.rect(x, y, r, b, ramp[2]); L.rect(r - 3, y, r, b, ramp[1]); L.rect(x, y, r, y, ramp[3]); L.rect(x, b, r, b, ramp[1]); L.rect(x, y + 3, r, y + 3, ramp[1])
    for a in (x + 3, r - 8) if w > 18 else (): L.rect(a, y + 4, a + 1, b - 1, ramp[3]); L.rect(a + 2, y + 4, a + 2, b - 1, ramp[1])
    m = x + (w - 4) // 2; L.rect(m - 1, y + 2, m + 1, y + 5, W.GOLD[2]); L.rect(m - 1, y + 2, m + 1, y + 2, W.GOLD[3]); L.px(m, y + 4, W.GOLD[0])
    W.put(im, L.ink(INKY))
def open_slots(im, x, y, n):
    """n open item slots in one white frame. x, y is the first item place, the next ones are 18 px apart."""
    d = ImageDraw.Draw(im); r = x + 18 * n - 4
    rect(d, x - 3, y - 4, r + 3, y + 20, BLACK); rect(d, x - 4, y - 3, r + 4, y + 19, BLACK)
    rect(d, x - 3, y - 3, r + 3, y + 18, WHITE); rect(d, x - 3, y + 18, r + 3, y + 18, STEEL_XL); rect(d, x - 2, y + 19, r + 2, y + 19, STEEL_XL); rect(d, x - 3, y + 20, r + 3, y + 20, BLACK)
    for a in range(x, x + 18 * n, 18): rect(d, a - 1, y - 1, a + 15, y + 15, '#5b5b66'); rect(d, a, y, a + 15, y + 15, '#8b8b8b'); rect(d, a, y + 16, a + 15, y + 16, '#b4b4bc')

def sell_scene():
    """Two sellers below the three slots: one lifts a crown up to them, one waves from the cargo. 87 x 84."""
    im = sky(87, 84, 0)
    ringed(im, 78, 33, 6, MINTY, False); ringed(im, 6, 27, 3.6, FIRE, False)
    platform(im, 3, 83, 76, OCEAN, 5)
    cargo(im, 34, 62, 22, 13, BERRY)
    L = W.Layer()                                             # the heap of coins in the open upper crate
    for x, y, n in ((44, 47, 3), (41, 49, 9), (40, 51, 12)):
        L.rect(x, y, x + n, y + 1, W.GOLD[2]); L.rect(x, y, x + n, y, W.GOLD[3])
        for a in range(x + 2, x + n, 3): L.rect(a, y, a, y + 1, W.GOLD[1])
    W.put(im, L.ink(INKY))
    cargo(im, 39, 53, 15, 8, MINTY)
    player(im, -6, 75, 'phones', ((17, 27), (12, 27), (10, 24)), ((27, 27), (34, 23), (36, 14)), KNEE, False, lambda F: crown(F, 32, 4))
    player(im, 43, 75, 'astro', ((17, 27), (11, 25), (8, 17)), ((27, 27), (31, 29), (34, 29)), STRIDE, True)
    return im.crop((0, 0, 87, 84))

def list_scene():
    """Two players look at what lies on the pedestal. 120 x 66."""
    im = sky(120, 66, 40)
    ringed(im, 13, 14, 6, FIRE); ringed(im, 107, 13, 5, OCEAN); ringed(im, 92, 8, 2.6, BERRY, False)
    platform(im, 12, 107, 53, OCEAN, 5, (28, 91), 70)
    platform(im, 49, 70, 36, BERRY, 3, (54, 65), 51)
    player(im, 6, 52, 'phones', ((17, 27), (12, 28), (11, 31)), ((27, 27), (32, 25), (35, 22)), STRIDE)
    player(im, 66, 52, 'astro', ((17, 27), (12, 30), (15, 33)), ((27, 27), (32, 25), (36, 21)), STAND, True)
    return im.crop((0, 0, 120, 66))

def buy_scene():
    """The shopkeeper hands it over, the buyer cheers. 156 x 102; the plates and buttons lie on top."""
    im = sky(156, 92, 90)
    ringed(im, 12, 14, 6, OCEAN); ringed(im, 143, 16, 6, MINTY)
    platform(im, 6, 149, 34, OCEAN, 8)
    platform(im, 0, 155, 70, FIRE, 5, (0, 155), 102)
    player(im, 14, 33, 'keeper', ((17, 27), (12, 28), (13, 31)), ((27, 27), (32, 26), (36, 24)), STAND)
    player(im, 94, 33, 'phones', ((17, 27), (12, 22), (10, 17)), ((27, 27), (32, 22), (33, 17)), STRIDE, True)
    return im.crop((0, 0, 156, 102))

# -- confirm
im, d = window('BUY ITEM')
rect(d, 7, 22, 168, 129, STEEL); rect(d, 7, 129, 168, 129, STEEL_D); rect(d, 168, 24, 168, 129, STEEL_D); rect(d, 7, 24, 7, 128, STEEL_XL)
rect(d, 9, 24, 166, 127, BLACK)
im.paste(buy_scene(), (10, 25))
d = ImageDraw.Draw(im)
# item slot, name, price, buttons, balance
corners = {p: im.getpixel(p) for p in ((76, 38), (99, 38), (76, 61), (99, 61))}
rect(d, 76, 38, 99, 61, BLACK); rect(d, 77, 39, 98, 60, STEEL); rect(d, 77, 39, 98, 39, STEEL_XL); rect(d, 77, 60, 98, 60, STEEL_D); rect(d, 78, 40, 97, 59, BLACK); rect(d, 79, 41, 96, 58, '#8b8b8b')
for p, col in corners.items(): d.point(p, col)
plate(im, 17, 62, 158, 74); plate(im, 50, 76, 125, 93)
button(im, 25, 95, 78, 110, RED, 'CANCEL'); button(im, 97, 95, 150, 110, GREEN, 'BUY')
balance_plates(im)
im.save(TEX + 'confirm.png')
im, d = new(54, 16); button(im, 0, 0, 53, 15, GREY, 'NOT YET'); im.save(TEX + 'buy_off.png')

# -- marketplace: main menu, listing an item, own listings
ORBIT = ('#ff8ae6', '#3d1078', '#5c149a', '#a81c92', '#5e0f62')
def on(im, name, x, y): W.spr(im, name, x, y)
def saber(im, x, y, n=13):
    """Leans against the wall: a steel grip and a beam in three tones."""
    L = W.Layer()
    for i in range(n):
        beam = i > 4
        for k, col in enumerate((W.AQUA[2], W.c('ffffff'), W.AQUA[1]) if beam else (W.STONE[3], W.STONE[1], W.STONE[0])):
            L.px(x + i + k, y - i, col)
    L.dots(W.RED[2], (x + 3, y - 2))
    L.rect(x + 3, y - 5, x + 4, y - 5, W.GOLD[2]); L.rect(x + 6, y - 4, x + 7, y - 4, W.GOLD[1])
    W.put(im, L.ink())
ICONS = {   # what a title shows: an icon, like the real ones
    'heart': (['.oo.oo.', 'owrorro', 'orrrrro', '.orrro.', '..oro..', '...o...'], {'r': '#ff5a6e', 'w': '#ffd0d6'}),
    'bolt': (['...ooo.', '..oyyo.', '.oyyoo.', 'oywyyo.', '.ooyo..', '..oo...'], {'y': '#ffc832', 'w': '#fff4b8'}),
    'clover': (['.oo.oo.', 'oggoggo', 'oglgggo', '.oggoo.', '..ogo..', '...oo..'], {'g': '#4fc84a', 'l': '#b4f08a'}),
}

def banner(im, x, y, icon, ramp):
    """A title on a cloth banner with folded tails. 11 px wide without the tails."""
    n, L = 11, W.Layer()
    for a, s in ((x - 3, 1), (x + n + 2, -1)):
        L.rect(min(a, a + 3 * s), y + 3, max(a, a + 3 * s), y + 9, ramp[1]); L.rect(a + 3 * s, y + 3, a + 3 * s, y + 9, ramp[0])
        L.dots((0, 0, 0, 0), (a, y + 5), (a, y + 6), (a, y + 7), (a + s, y + 6))
    W.put(im, L.ink()); L = W.Layer()
    L.rect(x, y - 1, x + n - 1, y + 8, ramp[1]); L.rect(x, y - 1, x + n - 1, y - 1, ramp[3]); L.rect(x, y + 8, x + n - 1, y + 8, ramp[0])
    W.put(im, L.ink())
    rows, pal = ICONS[icon]; sprite(im, x + 2, y + 1, rows, {'o': BLACK, **pal})

def goods_tile(im, y0, y1, pal, label):
    """Label, stepped glow and the white shelf. Returns the y the goods stand on."""
    d = ImageDraw.Draw(im); x0, x1 = 98, 167
    tile(im, x0, y0, x1, y1, pal)
    for y in range(y0 + 9, y1 - 2):
        for x in range(x0 + 3, x1 - 2):
            r = abs(x // 2 * 2 - 132) ** 2 * .32 + ((y - y0) // 2 * 2 - 22) ** 2
            if r < 70: d.point((x, y), pal[6])
            elif r < 190: d.point((x, y), pal[5])
    shelf(d, x0 + 3, x1 - 3, y1 - 7)
    text(im, (x0 + x1 + 1 - width(label)) // 2, y0 + 4, label, WHITE, pal[3])
    return y1 - 7

im, d = window('MARKETPLACE')
tile(im, 8, 24, 96, 112, ORBIT); im.paste(sell_scene(), (9, 26)); open_slots(im, 26, 42, 3)
text(im, 53 - width('SELL ITEMS') // 2, 29, 'SELL ITEMS', WHITE, '#0c1a48')
button(im, 8, 114, 96, 129, RED, 'MY LISTINGS')
y = goods_tile(im, 24, 58, LIME, 'HATS')
on(im, 'felt', 102, y - 11); on(im, 'king', 126, y - 10); on(im, 'cone', 148, y - 13)
y = goods_tile(im, 60, 94, LILAC, 'ITEMS')
on(im, 'plush', 104, y - 13); saber(im, 123, y - 1); on(im, 'mug', 149, y - 12)
y = goods_tile(im, 96, 129, AMBER, 'BADGES')
banner(im, 106, y - 11, 'heart', W.BLUE); banner(im, 128, y - 11, 'bolt', W.VIOLET); banner(im, 149, y - 11, 'clover', W.RED)
im.save(TEX + 'market.png')

def coin_strip(im, x, pal, plus):
    """The badge in row 0 and five empty cells below it; the plugin puts the coin models there. x is the left edge of the column's item place."""
    d = ImageDraw.Draw(im)
    rect(d, x - 1, 35, x + 16, 129, BLACK); rect(d, x, 36, x + 15, 128, NAVY); rect(d, x, 36, x + 15, 36, STEEL_L); rect(d, x, 36, x, 128, STEEL_D); rect(d, x, 128, x + 15, 128, NAVY_D)
    clear_pts = ((x - 1, 35), (x + 16, 35), (x - 1, 129), (x + 16, 129))
    for p in clear_pts: d.point(p, STEEL)
    for y in range(60, 132, 18): rect(d, x, y - 2, x + 15, y - 2, NAVY_D); rect(d, x, y - 1, x + 15, y - 1, STEEL_D)
    L = W.Layer(); L.ball(x + 7.5, 31.5, 7.5, 7.5, W.cs(pal)); W.put(im, L.ink())
    d = ImageDraw.Draw(im)
    for col, o in ((W.cs(pal)[0], 1), (WHITE, 0)):
        rect(d, x + 4, 31 + o, x + 11, 32 + o, col)
        if plus: rect(d, x + 7, 28 + o, x + 8, 35 + o, col)

im, d = window('LIST MY ITEM')
rect(d, 7, 22, 168, 129, STEEL); rect(d, 7, 22, 168, 22, STEEL_XL); rect(d, 7, 129, 168, 129, STEEL_D)
plate(im, 27, 23, 148, 42)
rect(d, 27, 44, 148, 111, BLACK); im.paste(list_scene(), (28, 45))
d = ImageDraw.Draw(im)
rect(d, 77, 57, 98, 78, BLACK); rect(d, 76, 58, 99, 77, BLACK); rect(d, 77, 58, 98, 77, WHITE); rect(d, 78, 78, 97, 78, STEEL_XL); rect(d, 77, 77, 98, 77, STEEL_XL)
rect(d, 77, 79, 98, 79, BLACK)
rect(d, 79, 59, 96, 76, '#5b5b66'); rect(d, 80, 60, 96, 76, '#b4b4bc'); rect(d, 80, 60, 95, 75, '#8b8b8b')
coin_strip(im, 8, '0d5c34 2f9c3c 58c84a b4f07a', True); coin_strip(im, 152, '7a1238 c22f42 ee5450 ff9a98', False)
button(im, 42, 113, 59, 129, RED, 'X'); button(im, 62, 113, 133, 129, GREEN, 'CONFIRM')
im.save(TEX + 'sell.png')
im, d = new(72, 17); button(im, 0, 0, 71, 16, GREY, 'CONFIRM'); im.save(TEX + 'sell_off.png')


# -- the phone: laid out like the marketplace menu, a scene on the left, three tiles on the right, a button
SKYBLUE = ('#b4f0ff', '#2c86dc', '#3c9cec', '#164c9c', '#0c3070', '#64b8f4', '#a4e0ff')
W.SPR.update({
 'gift': (['..pp...pp..', '.pPqp.pPqp.', '..qqpPpqq..', 'llllpPpllll', 'bbbbpPpbbbc', 'cccccqccccc', 'bbbbpPpbbbc', 'bbbbpPpbbbc', 'bbbbpPpbbbc', 'bbbbpPpbbbc', 'ccccqpqcccc'],
          {'p': W.GOLD[2], 'P': W.GOLD[3], 'q': W.GOLD[1], 'l': W.AQUA[3], 'b': W.AQUA[2], 'c': W.AQUA[1]}),
 'cake': (['...y....y....y..', '...w....w....w..', '...w....w....w..', '.WWWWWWWWWWWWWW.', 'WWWWWWWWWWWWWWWv', 'pWWpWWWpWWpWWWpq', 'pppppppppppppppq', 'WWWWWWWWWWWWWWWv', 'pppppppppppppppq', 'pppppppppppppppq', 'qqqqqqqqqqqqqqqq'],
          {'y': W.GOLD[3], 'w': W.AQUA[2], 'W': W.CREAM[3], 'v': W.CREAM[1], 'p': W.PINK[2], 'q': W.PINK[1]}),
 'pad': (['...wwwww......wwwww...', '..wmmmmmmmmmmmmmmmmw..', '.wmmmkkmmmmmmmmyymmmw.', 'wmmmmkkmmmmmmmmyymmmmw', 'mmmkkkkkkmppmrrmmggmmm', 'mmmkkkkkkmppmrrmmggmmm', 'mmmmmkkmmmmmmmmbbmmmmm',
          'mmmmmkkmmmmmmmmbbmmmmm', 'mmmmmmmmmmmmmmmmmmmmmm', 'mmmmmmnnnnnnnnnnmmmmmm', '.nnnnn..........nnnnn.'],
         {a: W.c(b) for a, b in dict(w='ffffff', m='d4dcec', n='8c98b8', k='2c3450', p='e271e4', y='ffc83c', r='f0504f', g='4fc84a', b='3c9cec').items()}),
})
def mark(im, x, y, kind):
    """A game stone, 13 x 13: a red cross or a yellow ring on a dark tile."""
    L = W.Layer(); L.rect(x, y, x + 12, y + 12, W.c('3a4466')); L.rect(x, y, x + 12, y, W.c('778fb5')); L.rect(x, y + 11, x + 12, y + 12, W.c('262b44')); W.put(im, L.ink(INKY))
    d = ImageDraw.Draw(im)
    if kind == 'x':
        for i in range(7):
            for a in (i, 6 - i): rect(d, x + 2 + a, y + 2 + i, x + 4 + a, y + 2 + i, '#ff5a5e' if i < 5 else '#c22f42')
    else:
        rect(d, x + 3, y + 2, x + 9, y + 8, '#ffc83c'); rect(d, x + 2, y + 3, x + 10, y + 7, '#ffc83c'); rect(d, x + 3, y + 8, x + 9, y + 8, '#e0852c'); rect(d, x + 3, y + 2, x + 9, y + 2, '#ffe07c'); rect(d, x + 5, y + 4, x + 7, y + 6, '#3a4466')
def bare_head(im, x, y, who):
    """Only the head, 17 x 14."""
    q = LOOKS[who]; h, skin = q['hair'], SKINS[q['skin']]; L = W.Layer()
    L.rows(x, y, HEADS[who], dict(s=h[0], S=h[1], h=h[2], H=h[3], L=W.mix(h[3], W.c('ffffff'), .4), d=skin[1], f=skin[2], g=skin[1], K=INKY)); W.put(im, L.ink(INKY))
def friends_scene(h):
    """Two friends jump towards each other and wave. 87 wide; the planets are left out where there is no room for them."""
    low = h < 84; h += 3 * low; im = sky(87, h, 130)
    if h < 60: ringed(im, 43, 16, 2.6, MINTY, False)
    elif low: ringed(im, 7, 20, 3.6, FIRE); ringed(im, 80, 18, 3.6, OCEAN); ringed(im, 43, 20, 2.6, MINTY, False)
    else: ringed(im, 14, 23, 6, FIRE); ringed(im, 72, 25, 7, OCEAN); ringed(im, 43, 30, 3, MINTY, False)
    floor = 45 if h < 60 else 56 if low else 71
    platform(im, 4, 82, floor, BERRY, 5, (18, 68), h)
    player(im, 1, floor - 1, 'phones', ((17, 27), (12, 28), (10, 31)), ((27, 27), (32, 23), (35, 16)), STRIDE)
    player(im, 38, floor - 1, 'astro', ((17, 27), (12, 29), (11, 32)), ((27, 27), (32, 23), (35, 16)), STRIDE, True)
    return im.crop((0, 0, 87, h))
# phone.png is for servers whose plugin has no server menu yet; remove it when none is left
# phone_staff.png is what staff see: the same phone with one button more
for name, h in (('phone', 84), ('phone_servers', 66), ('phone_staff', 48)):
    im, d = window('PHONE')
    if h < 84: rect(d, 8, 24, 96, h + 28, BLACK); im.paste(friends_scene(h), (9, 25))    # the scene fills the frame, no coloured edges
    else: tile(im, 8, 24, 96, h + 28, ORBIT); im.paste(friends_scene(h), (9, 26))
    text(im, 53 - width('FRIENDS') // 2, 29, 'FRIENDS', WHITE, '#0c1a48')
    if h < 84: button(im, 8, 96, 96, 112, SKYBLUE, 'SERVERS'); ringed(im, 19, 103, 3.6, FIRE); ringed(im, 86, 103, 3.6, BERRY)
    if h < 60: button(im, 8, 78, 96, 94, LILAC, 'STAFF')
    button(im, 8, 114, 96, 129, GREY, 'SETTINGS')
    y = goods_tile(im, 24, 58, PINK, 'PARTY')
    on(im, 'gift', 103, y - 11); on(im, 'cone', 125, y - 13); on(im, 'cake', 144, y - 11)
    y = goods_tile(im, 60, 94, SKYBLUE, 'GAMES')
    mark(im, 103, y - 13, 'x'); on(im, 'pad', 121, y - 11); mark(im, 149, y - 13, 'o')
    y = goods_tile(im, 96, 129, LIME, 'PROFILE')
    bare_head(im, 104, y - 10, 'keeper'); plate(im, 125, y - 14, 162, y - 1); d = ImageDraw.Draw(im)
    rect(d, 129, y - 10, 147, y - 9, WHITE); rect(d, 129, y - 7, 141, y - 6, STEEL); sprite(im, 151, y - 11, ICONS['heart'][0], {'o': BLACK, **ICONS['heart'][1]})
    im.save(TEX + f'{name}.png')

# -- trade: both faces and the scene in the first two rows, 4 x 4 slots each, accept and cancel between them
def trade_scene():
    """Two players hold out what they trade. 162 x 36; the two faces lie on top at the sides."""
    im = sky(162, 36, 60)
    ringed(im, 9, 13, 4.4, FIRE); ringed(im, 152, 12, 4.4, MINTY)
    platform(im, 41, 120, 30, OCEAN, 3)
    player(im, 28, 29, 'phones', ((17, 27), (12, 28), (10, 31)), ((27, 27), (32, 29), (35, 29)), STAND, False, lambda F: crown(F, 32, 18))
    F = Image.new('RGBA', (W.W, W.H)); W.spr(F, 'gift', 91, 8); im.alpha_composite(F)
    player(im, 86, 29, 'astro', ((17, 27), (12, 28), (10, 31)), ((27, 27), (32, 29), (35, 29)), STAND, True)
    return im.crop((0, 0, 162, 36))
def face_frame(d, x, y, colours):
    """The frame around a head in the item place x, y."""
    hi, mid, low, inside = colours
    rect(d, x - 4, y - 3, x + 19, y + 18, BLACK); rect(d, x - 3, y - 4, x + 18, y + 19, BLACK)
    rect(d, x - 3, y - 3, x + 18, y + 18, mid); rect(d, x - 3, y - 3, x + 18, y - 3, hi); rect(d, x - 3, y + 18, x + 18, y + 18, low)
    rect(d, x - 1, y - 1, x + 16, y + 16, BLACK); rect(d, x, y, x + 15, y + 15, inside)
FACE_X, FACE_Y = (26, 134), 24
im, d = window('TRADE OFFER')
rect(d, 7, 21, 168, 57, BLACK); im.paste(trade_scene(), (7, 21)); d = ImageDraw.Draw(im)
rect(d, 7, 57, 168, 57, BLACK); rect(d, 7, 58, 168, 58, STEEL_XL)
for x in FACE_X:
    face_frame(d, x, FACE_Y, (WHITE, STEEL_L, STEEL_D, NAVY_D))
    for i in range(6): rect(d, x + 1 + i, 43 + i, x + 14 - i, 43 + i, BLACK)          # points down at this player's slots
    for i in range(5): rect(d, x + 2 + i, 42 + i, x + 13 - i, 42 + i, STEEL_L if i < 2 else STEEL)
for r in range(2, 6):
    for c in (0, 1, 2, 3, 5, 6, 7, 8): slot(d, 8 + 18 * c, 24 + 18 * r, 23 + 18 * c, 39 + 18 * r)
def big_button(im, y0, y1, colours, points):
    tile(im, 79, y0, 96, y1, colours, 3); L = W.Layer(); m = (y0 + y1) // 2 - 5
    for dy, col in ((1, W.c(colours[3][1:])), (0, W.c('ffffff'))):
        for a, b in points: L.rect(83 + a, m + b + dy, 84 + a, m + b + 1 + dy, col)
    W.put(im, L)
big_button(im, 60, 93, GREEN, ((0, 4), (1, 5), (2, 6), (3, 7), (4, 6), (5, 5), (6, 4), (7, 3), (8, 2)))
big_button(im, 95, 129, RED, [(i, i) for i in range(9)] + [(8 - i, i) for i in range(9)])
# One whole picture per state: the plugin can then swap the title of an open window, which takes a single glyph.
def trade_state(name, ready, title=None):
    out = im.copy()
    if title: out.paste(window(title)[0].crop((21, 0, 155, 16)), (21, 0))
    for x in ready: face_frame(ImageDraw.Draw(out), x, FACE_Y, (GREEN[0], GREEN[1], GREEN[3], '#1c4a34'))
    out.save(TEX + name + '.png')
trade_state('trade', ()); trade_state('trade_left', FACE_X[:1]); trade_state('trade_right', FACE_X[1:])
for n in (1, 2, 3): trade_state(f'trade_in_{n}', FACE_X, f'TRADING IN {n}')

# -- server selector: cards of two rows, a player beside the plate the plugin writes on.
# Players see wide cards with the lobbies; staff see narrower ones and three tabs.
def server_card(w, who, start, ramp, colours, off=False):
    im, d = new(w, 35); tile(im, 0, 0, w - 1, 34, colours); wide = w > 120; right = 66 if wide else 27
    scene = sky(w - 4, 30, start)
    if wide: ringed(scene, w - 60, 12, 5, OCEAN if ramp is not OCEAN else FIRE); ringed(scene, w - 13, 21, 3, MINTY, False)
    # down to the waist, so the head fits
    player(scene, w - 57 if wide else 66, 37, who, ((17, 27), (12, 28), (10, 31)), ((27, 27), (32, 23), (35, 16)) if wide else ((27, 27), (30, 30), (30, 33)), STAND)
    scene = scene.crop((0, 0, w - 4, 30))
    if off:
        grey = scene.convert('L').point(lambda v: 24 + v * 5 // 12); scene = Image.merge('RGBA', (grey, grey, grey.point(lambda v: min(255, v + 14)), scene.getchannel('A')))
    im.paste(scene, (2, 2)); d = ImageDraw.Draw(im); e = w - right - 5
    rect(d, 5, 5, e, 28, BLACK); rect(d, 6, 6, e - 1, 27, PLATE); rect(d, 6, 27, e - 1, 27, NAVY_D)
    return im
SERVER_KINDS = {'lobby': ('phones', 130, OCEAN, SKYBLUE), 'game': ('astro', 40, BERRY, PINK), 'dev': ('keeper', 90, FIRE, AMBER)}
for size, w in (('wide', 160), ('narrow', 106)):
    for kind, (who, start, ramp, colours) in SERVER_KINDS.items():
        if size == 'wide' and kind != 'lobby': continue
        for state, c in (('on', colours), ('here', GREEN), ('off', GREY)): server_card(w, who, start, ramp, c, state == 'off').save(TEX + f'server_{size}_{kind}_{state}.png')
    im, d = new(w, 35); tile(im, 0, 0, w - 1, 34, GREY); rect(d, 5, 5, w - 6, 28, BLACK); rect(d, 6, 6, w - 7, 27, PLATE); im.save(TEX + f'server_{size}_more.png')
def server_tab(im, y0, y1, colours, label):
    tile(im, 116, y0, 167, y1, colours); d = ImageDraw.Draw(im)
    for y in range(y0 + 9, y1 - 2):
        for x in range(119, 166):
            r = abs(x // 2 * 2 - 142) ** 2 * .4 + ((y - y0) // 2 * 2 - 22) ** 2
            if r < 70: d.point((x, y), colours[6])
            elif r < 190: d.point((x, y), colours[5])
    shelf(d, 119, 164, y1 - 7); text(im, 142 - width(label) // 2, y0 + 4, label, WHITE, colours[3]); return y1 - 7
im, d = window('SERVERS'); im.save(TEX + 'servers.png')
im, d = window('SERVERS')
y = server_tab(im, 24, 58, SKYBLUE, 'LOBBIES'); ringed(im, 142, y - 7, 5, FIRE)
y = server_tab(im, 60, 94, PINK, 'GAMES'); on(im, 'pad', 131, y - 11)
y = server_tab(im, 96, 129, AMBER, 'DEV'); cargo(im, 123, y - 9, 20, 9, SLATE); cargo(im, 146, y - 11, 13, 11, OCEAN)
im.save(TEX + 'servers_staff.png')
im, d = new(52, 35)                                          # laid over the chosen tab
rect(d, 0, 0, 51, 34, WHITE); rect(d, 1, 1, 50, 33, BLACK); rect(d, 2, 2, 49, 32, (0, 0, 0, 0)); im.save(TEX + 'server_tab.png')

# -- profiles: your own is one wide scene with your numbers under it, someone else's a tall scene and what you can
# do together. The scene is one of BACKGROUNDS, rolled by the plugin. The real head is an item, 16 x 16, right above the suit.
def suit(im, x, y):
    """A space suit from the front, 16 x 13, without a head: that is the player's own."""
    L = W.Layer()
    L.rows(x, y, ['..nmmmmmmmmmmn..', '.wwwwwwwwwwwwww.', 'wwwwwwwwwwwwwwww', 'wwmwwwkkkkwwwmww', 'wwmwwwkgrkwwwmww', 'mwmwwwwwwwwwwmwm', 'OOmOOOOyyOOOOmOO', 'oO.mwwwwwwwwm.Oo',
                  '...wwwwmmwwww...', '...wwwm..mwww...', '...mwwm..mwwm...', '...OOOo..oOOO...', '...oOOo..oOOo...'],
           pal(n='7c80a4', m='b0b4cc', w='eef0fa', k='2c3450', g='5cf07c', r='ff5a6e', O='f08428', o='b04c1c', y='ffe070'))
    W.put(im, L.ink(INKY))
def ground(im, w, h, top, ramp, wave=3, seed=0, spots=True):
    """Rolling land up to the lower edge: a light rim, the soil, darker patches."""
    L = W.Layer()
    for x in range(w):
        t = round(top + wave * math.sin(x / 19 + seed) + wave * .5 * math.sin(x / 8 + seed * 2))
        for y in range(t, h): L.px(x, y, ramp[3] if y < t + 2 else ramp[2] if y < t + 7 + 2 * math.sin(x / 6 + seed) else ramp[1])
    if spots:
        for i in range(w // 13):
            x, y, r = int(W.h(i, 7, seed) * w), top + 9 + int(W.h(i, 8, seed) * max(1, h - top - 11)), 2 + int(W.h(i, 9, seed) * 3)
            L.rect(x - r, y, x + r, y + 1, ramp[0]); L.rect(x - r + 1, y - 1, x + r - 1, y - 1, ramp[0]); L.rect(x - r + 1, y + 2, x + r - 1, y + 2, ramp[2])
    W.put(im, L)
def cone_hill(im, cx, base, half, high, ramp, glow=None):
    """A stepped mountain, its right side in shade. glow makes it a volcano."""
    L = W.Layer()
    for j in range(high):
        a = round(half * (1 - j / high * .72) / 2) * 2
        L.rect(cx - a, base - j, cx + a, base - j, ramp[2]); L.rect(cx + a // 3, base - j, cx + a, base - j, ramp[1]); L.rect(cx - a, base - j, cx - a + 1, base - j, ramp[3])
    if glow:
        a = round(half * .28 / 2) * 2
        L.rect(cx - a, base - high + 1, cx + a, base - high + 2, glow[3])
        for k, n in ((-a + 1, high // 2), (0, high * 2 // 3), (a - 2, high // 3)): L.rect(cx + k, base - high + 2, cx + k + 1, base - high + n, glow[2])
    W.put(im, L.ink(INKY))
def crystal(im, x, base, high, ramp):
    L = W.Layer()
    for j in range(high):
        a = 0 if j > high - 2 else 1 if j > high - 4 else 2 if j > high - 6 or j < 2 else 3
        L.rect(x - a, base - j, x + a, base - j, ramp[2]); L.rect(x + 1, base - j, x + max(a, 1), base - j, ramp[1]); L.px(x - a, base - j, ramp[3])
    W.put(im, L.ink(INKY))
def mushroom(im, x, base, high, ramp):
    L = W.Layer(); L.rect(x - 1, base - high, x + 1, base, W.CREAM[2]); L.rect(x + 1, base - high, x + 1, base, W.CREAM[1])
    for j, a in enumerate((7, 7, 6, 5, 3)): L.rect(x - a, base - high - j, x + a, base - high - j, ramp[2] if j else ramp[1]); L.rect(x + a - 2, base - high - j, x + a, base - high - j, ramp[1])
    for a, b in ((-4, 2), (1, 3), (3, 1)): L.rect(x + a, base - high - b, x + a + 1, base - high - b, W.CREAM[3])
    W.put(im, L.ink(INKY))
def cactus(im, x, base, high):
    L = W.Layer(); g = MINTY
    for a, b, c, e in ((-1, 1, high, 0), (-6, -4, high * 3 // 4, high // 3), (4, 6, high - 3, high // 2)): L.rect(x + a, base - c, x + b, base - e, g[2]); L.rect(x + b, base - c, x + b, base - e, g[1]); L.rect(x + a, base - c, x + a, base - e, g[3])
    L.rect(x - 6, base - high // 3 - 1, x, base - high // 3 + 1, g[2]); L.rect(x, base - high // 2 - 1, x + 6, base - high // 2 + 1, g[2])
    W.put(im, L.ink(INKY))
def bg_orbit(im, w, h, cx, f):
    a = w // 2 - (12 if w < 100 else 18)
    ringed(im, cx - a, f - (36 if w < 100 else 31), 6, FIRE); ringed(im, cx + a, f - 30, 7, OCEAN); ringed(im, cx - a + 8, f - 12, 3, MINTY, False)
    if w > 100: ringed(im, cx + a - 12, f - 12, 4, BERRY)
    platform(im, cx - 36, cx + 36, f, BERRY, 5, (cx - 22, cx + 22), h)
def bg_moon(im, w, h, cx, f):
    r = 10 if w > 100 else 8; ex = cx + (62 if w > 100 else 29); L = W.Layer(); L.ball(ex, f - 32, r, r, OCEAN)
    for a, b, n in ((-5, -4, 5), (-6, -3, 6), (-4, -2, 4), (1, 1, 5), (2, 2, 4), (-3, 5, 4)): L.rect(ex + a, f - 32 + b, ex + a + n, f - 32 + b, MINTY[2])
    W.put(im, L.ink(INKY)); ground(im, w, h, f, W.cs('6c7298 93a4c0 c0cbdc eef2fc'), 2, 1.2)
    x = cx - (44 if w > 100 else 28); L = W.Layer(); L.rect(x, f - 22, x + 1, f + 3, W.c('c4c8dc')); L.rect(x + 2, f - 22, x + 12, f - 15, W.PINK[2]); L.rect(x + 2, f - 22, x + 12, f - 22, W.PINK[3]); L.rect(x + 2, f - 15, x + 12, f - 15, W.PINK[1])
    L.dots(W.c('ffffff'), (x + 7, f - 20), (x + 6, f - 19), (x + 7, f - 19), (x + 8, f - 19), (x + 5, f - 18), (x + 6, f - 18), (x + 7, f - 18), (x + 8, f - 18), (x + 9, f - 18), (x + 6, f - 17), (x + 8, f - 17)); W.put(im, L.ink(INKY))
def bg_lava(im, w, h, cx, f):
    rock = W.cs('2c1828 44243a 643450 8c4c64')
    cone_hill(im, cx - (46 if w > 100 else 30), f + 6, 24, 36, rock, FIRE); cone_hill(im, cx + (54 if w > 100 else 34), f + 6, 18, 24, rock, FIRE)
    ground(im, w, h, f, rock, 2, .4, False); L = W.Layer()
    for i, (a, n) in enumerate(((-w // 2 + 4, 20), (14, 26), (-26, 18), (w // 2 - 34, 28))):
        y = f + 9 + i % 2 * 6
        L.rect(cx + a, y, cx + a + n, y + 2, FIRE[2]); L.rect(cx + a + 2, y - 1, cx + a + n - 2, y - 1, FIRE[1]); L.rect(cx + a + 3, y + 1, cx + a + n - 6, y + 1, FIRE[3])
    W.put(im, L)
def bg_ice(im, w, h, cx, f):
    ice = W.cs('2c5ca8 4c94dc 8cd0f8 e8fcff')
    for a, n in ((-34, 22), (-27, 14), (30, 17), (36, 26)) if w < 100 else ((-66, 16), (-58, 28), (-50, 18), (-34, 11), (36, 13), (52, 24), (60, 15), (70, 20)): crystal(im, cx + a, f + 5, n, ice)
    ground(im, w, h, f, W.cs('84b4e8 b0d8f8 dcf4ff ffffff'), 2, 2.2)
def bg_station(im, w, h, cx, f):
    F = im.copy(); d = ImageDraw.Draw(im); rect(d, 0, 0, w, h, NAVY); 
    for x in range(-2, w, 20): rect(d, x, 0, x, f, NAVY_D); rect(d, x + 1, 0, x + 1, f, STEEL_D)
    for x0, x1 in ((cx - 34, cx + 33),) if w < 100 else ((cx - 74, cx - 38), (cx - 32, cx + 31), (cx + 37, cx + 73)):
        y0, y1 = f - 47, f - 11
        rect(d, x0 + 2, y0, x1 - 2, y1, BLACK); rect(d, x0, y0 + 2, x1, y1 - 2, BLACK); rect(d, x0 + 2, y0 + 1, x1 - 2, y1 - 1, STEEL); rect(d, x0 + 1, y0 + 2, x1 - 1, y1 - 2, STEEL); rect(d, x0 + 2, y0 + 1, x1 - 2, y0 + 1, STEEL_XL)
        rect(d, x0 + 3, y0 + 3, x1 - 3, y1 - 3, BLACK); im.paste(F.crop((x0 + 4, y0 + 4, x1 - 3, y1 - 3)), (x0 + 4, y0 + 4))
    if w > 100: ringed(im, cx - 56, f - 30, 6, FIRE); ringed(im, cx + 55, f - 27, 7, MINTY); ringed(im, cx + 21, f - 34, 3, BERRY, False); ringed(im, cx - 22, f - 22, 3, OCEAN, False)
    else: ringed(im, cx - 23, f - 30, 4, FIRE); ringed(im, cx + 22, f - 26, 4, MINTY)
    d = ImageDraw.Draw(im); rect(d, 0, f - 6, w, f - 1, STEEL_D); rect(d, 0, f - 6, w, f - 6, STEEL_L)
    for x in range(cx % 12, w, 12): rect(d, x, f - 4, x + 5, f - 3, SKYBLUE[6])
    rect(d, 0, f, w, h, SLATE_[1]); rect(d, 0, f, w, f, SLATE_[3])
    for j, y in enumerate(range(f + 1, h, 7)):
        rect(d, 0, y + 6, w, y + 6, SLATE_[0])
        for x in range(j % 2 * 9 - 4, w, 18): rect(d, x, y, x, y + 6, SLATE_[0]); rect(d, x + 1, y, x + 16, y, SLATE_[2])
def bg_garden(im, w, h, cx, f):
    ringed(im, cx + (60 if w > 100 else 28), f - 36, 5, BERRY)
    for a, n, q in ((-32, 20, BERRY), (31, 14, FIRE)) if w < 100 else ((-64, 24, BERRY), (-42, 13, FIRE), (40, 17, OCEAN), (63, 26, BERRY)): mushroom(im, cx + a, f + 4, n, q)
    ground(im, w, h, f, W.cs('14645c 1c8a5c 48b854 a4e464'), 2, 3.1)
def bg_party(im, w, h, cx, f):
    F = Image.new('RGBA', im.size); d = ImageDraw.Draw(F)
    for a, col in ((-60, W.AQUA[2]), (-32, W.PINK[2]), (32, W.GOLD[2]), (60, W.AQUA[2])) if w > 100 else ((-34, W.AQUA[2]), (34, W.GOLD[2])):
        for y in range(0, f):
            c, r = cx + a - round(a * y / f * .55), 1 + y // 2 * 2 // 9; d.line((c - r, y, c + r, y), tuple(col[:3]) + (90,))
    im.alpha_composite(F); L = W.Layer()
    for i in range(w // 10 + 1):                                 # tiles in four colours, wider towards the viewer
        for j in range((h - f) // 6 + 1):
            q = (W.PINK, W.AQUA, W.GOLD, W.VIOLET)[(i + j * 2) % 4]; L.rect(i * 10, f + j * 6, i * 10 + 9, f + j * 6 + 5, q[1]); L.rect(i * 10, f + j * 6, i * 10 + 8, f + j * 6 + 4, q[2]); L.rect(i * 10, f + j * 6, i * 10 + 8, f + j * 6, q[3])
    W.put(im, L); d = ImageDraw.Draw(im); rect(d, 0, f - 1, w, f - 1, BLACK)
    for a in (-1, 1):
        x = cx + a * (62 if w > 100 else 33); L = W.Layer(); L.rect(x - 7, f - 24, x + 7, f - 2, SLATE[0]); L.rect(x - 7, f - 24, x + 7, f - 24, SLATE[2]); L.ball(x, f - 9, 5, 5, SLATE); L.ball(x, f - 9, 2, 2, W.PINK); L.ball(x, f - 19, 3, 3, SLATE); W.put(im, L.ink(INKY))
def bg_desert(im, w, h, cx, f):
    L = W.Layer(); a, b, e = (64, 46, 24) if w > 100 else (26, 9, 41)
    L.ball(cx + a, f - 33, 8, 8, W.cs('f8a040 ffc858 ffe890 fff8d0')); L.ball(cx + b, f - e, 3, 3, W.cs('f8a040 ffc858 ffe890 fff8d0')); W.put(im, L)
    ground(im, w, h, f - 8, W.cs('b0502c d0743c e8984c f8b868'), 4, 5.3, False)
    for a, n in ((-31, 24),) if w < 100 else ((-56, 26), (62, 19)): cactus(im, cx + a, f + 5, n)
    ground(im, w, h, f, W.cs('c87038 e89848 f8c068 ffe49c'), 2, .9)
SLATE_ = ('#35355c', '#53557e', '#6c7298', '#93a4c0')
BACKGROUNDS = ((bg_orbit, 130, None), (bg_moon, 60, '0a1030 101a48 182a68 24408c 3460b0 5c90d8'), (bg_lava, 20, '30103c 581848 8c2448 c83c40 f07038 ffb050'),
    (bg_ice, 170, '101c50 143c78 1c6c94 28a49c 58d0a4 b4f4c0'), (bg_station, 95, None), (bg_garden, 210, '14406c 1c6890 2c94ac 58bcc0 98dccc dcf8dc'),
    (bg_party, 150, '180c38 24104c 341464 4a1c80 64289c 8038b8'), (bg_desert, 40, '5c2c78 943c84 d05480 f47c6c ffa860 ffd880'))
def scene(n, w, h, cx, floor):
    draw, start, clouds = BACKGROUNDS[n]; im = sky(w, h, start, W.cs(clouds) if clouds else None); draw(im, w, h, cx, floor)
    suit(im, cx - 8, floor - 13); return im.crop((0, 0, w, h))
for n in range(len(BACKGROUNDS)):
    im = Image.new('RGBA', (160, 71), BLACK); im.paste(scene(n, 158, 69, 79, 46), (1, 1)); im.save(TEX + f'profile_own_{n}.png')
    im = Image.new('RGBA', (89, 89), BLACK); im.paste(scene(n, 87, 87, 43, 64), (1, 1)); im.save(TEX + f'profile_view_{n}.png')
def number_card(im, x0, y0, x1, y1, pal, icon):
    """An icon in the colour of the card and a dark plate for the number."""
    d = ImageDraw.Draw(im); rect(d, x0, y0, x1, y1, BLACK)
    for y in range(y0 + 1, y1):
        for x in range(x0 + 1, x0 + 19):
            r = ((x - x0) // 2 * 2 - 9) ** 2 + ((y - y0) // 2 * 2 - 8) ** 2; d.point((x, y), pal[6] if r < 24 else pal[5] if r < 62 else pal[1])
    rect(d, x0 + 1, y0 + 1, x0 + 18, y0 + 1, pal[0]); rect(d, x0 + 1, y1 - 1, x0 + 18, y1 - 1, pal[3])
    rect(d, x0 + 20, y0 + 1, x1 - 1, y1 - 1, pal[3]); rect(d, x0 + 20, y0 + 1, x1 - 1, y0 + 1, pal[1]); rect(d, x0 + 21, y0 + 2, x1 - 2, y1 - 2, PLATE)
    im.alpha_composite(icon, (x0 + 4, y0 + (y1 - y0 - 11) // 2))
# the worn badge in the upper right corner of the scene. The server lays three pictures on each other: a white square in the colour of the badge, the frame with
# the light and the shade, and the badge itself (14 x 14, the same picture as in chat). Without a badge: a grey slot with the outline of the star person.
im, d = new(16, 16); rect(d, 0, 0, 15, 15, WHITE); im.save(TEX + 'profile_badge_plate.png')
def badge_frame(): im, d = new(18, 18); rect(d, 0, 0, 17, 17, BLACK); rect(d, 1, 1, 16, 16, (0, 0, 0, 0)); return im, d
im, d = badge_frame(); dark, light = (0x14, 0x0c, 0x30), (255, 255, 255)
rect(d, 1, 1, 16, 16, dark + (38,)); rect(d, 1, 1, 16, 1, light + (128,)); rect(d, 1, 2, 1, 16, light + (77,)); rect(d, 1, 16, 16, 16, dark + (128,)); rect(d, 16, 2, 16, 15, dark + (102,))
im.save(TEX + 'profile_badge_frame.png')
im, d = badge_frame(); rect(d, 1, 1, 16, 16, '#8b8b8b'); who = Image.open('assets/clubtopia/textures/cosmetics/badges/badges.png').convert('RGBA').crop((0, 0, 14, 14)).getchannel('A')
inside = lambda x, y: 0 <= x < 14 and 0 <= y < 14 and who.getpixel((x, y)) > 0
for y in range(14):
    for x in range(14):
        if inside(x, y): d.point((x + 2, y + 2), '#7c7c7c' if all(inside(x + a, y + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))) else '#5c5c5c')
im.save(TEX + 'profile_badge_none.png')
clock, d = new(12, 12); L = W.Layer(); L.ball(5.5, 5.5, 4.6, 4.6, W.cs('c4d4e4 ffffff ffffff ffffff')); W.put(clock, L.ink(INKY)); d = ImageDraw.Draw(clock); d.line((5, 3, 5, 6), BLACK); d.line((5, 6, 8, 6), BLACK)
heart, _ = new(12, 12); sprite(heart, 1, 1, ['.ooo..ooo.', 'orrrooRrro', 'orwrrrrrRo', 'orrrrrrrRo', 'orrrrrrrRo', '.orrrrrRo.', '..orrrRo..', '...orRo...', '....oo....'], {'o': BLACK, 'r': '#ff5a6e', 'R': '#c83058', 'w': '#ffd0d6'})
im, d = window('MY PROFILE')
number_card(im, 8, 96, 87, 112, AMBER, hud_icon('coin')); number_card(im, 89, 96, 167, 112, LILAC, hud_icon('star'))
number_card(im, 8, 114, 87, 129, SKYBLUE, clock); number_card(im, 89, 114, 167, 129, LIME, heart)
im.save(TEX + 'profile_own.png')
def swap(im, x, y):
    d = ImageDraw.Draw(im)
    for a, col in ((1, PINK[3]), (0, WHITE)):
        for s, yy in ((1, y), (-1, y + 5)):
            x0 = x if s > 0 else x + 9; d.line((x0, yy + a, x0 + 9 * s, yy + a), col); d.line((x0 + 7 * s, yy - 1 + a, x0 + 7 * s, yy + 1 + a), col); d.line((x0 + 6 * s, yy - 2 + a, x0 + 6 * s, yy + 2 + a), col)
for friend in (0, 1):
    for party in (0, 1):
        im, d = window('')
        y = goods_tile(im, 24, 58, LIME if party else PINK, 'IN PARTY' if party else 'PARTY')
        on(im, 'gift', 103, y - 11); on(im, 'cone', 125, y - 13); on(im, 'cake', 144, y - 11)
        y = goods_tile(im, 60, 94, SKYBLUE, 'GAMES')
        mark(im, 103, y - 13, 'x'); on(im, 'pad', 121, y - 11); mark(im, 149, y - 13, 'o')
        y = goods_tile(im, 96, 129, AMBER, 'TRADE')
        on(im, 'plush', 104, y - 13); swap(im, 126, y - 9); on(im, 'king', 146, y - 10)
        button(im, 8, 114, 96, 129, RED if friend else GREEN, 'REMOVE FRIEND' if friend else 'ADD FRIEND')
        im.save(TEX + f'profile_view{"_friend" if friend else ""}{"_party" if party else ""}.png')

# -- party and table games (font shop_social): one empty panel, and what the plugin lays on it. Rows 0 to 3 hold a scene, game
# cards or eight players with their real heads as items (left column 0, right column 8); rows 4 and 5 hold a plate and buttons.
def party_scene():
    """Three friends with a cake and presents. 158 x 69."""
    im = sky(158, 69, 150); ringed(im, 18, 14, 6, FIRE); ringed(im, 141, 16, 5, OCEAN); ringed(im, 56, 12, 2.6, MINTY, False); ringed(im, 104, 10, 2.6, BERRY, False)
    platform(im, 8, 149, 57, BERRY, 5, (40, 118), 69)
    on(im, 'gift', 14, 46); on(im, 'cake', 128, 46)
    player(im, 18, 56, 'phones', ((17, 27), (12, 28), (10, 31)), ((27, 27), (32, 23), (35, 16)), STRIDE)
    player(im, 57, 56, 'keeper', ((17, 27), (12, 23), (9, 16)), ((27, 27), (32, 23), (35, 16)), STAND)
    player(im, 92, 56, 'astro', ((17, 27), (12, 29), (11, 32)), ((27, 27), (32, 23), (35, 16)), STRIDE, True)
    return im.crop((0, 0, 158, 69))
def game_card(colours, start, off, goods):
    """As wide as the panel: a plate for the name on the left, the game on the right."""
    im, d = new(160, 35); tile(im, 0, 0, 159, 34, colours); s = sky(156, 30, start); goods(s); s = s.crop((0, 0, 156, 30))
    if off:
        grey = s.convert('L').point(lambda v: 24 + v * 5 // 12); s = Image.merge('RGBA', (grey, grey, grey.point(lambda v: min(255, v + 14)), s.getchannel('A')))
    im.paste(s, (2, 2)); d = ImageDraw.Draw(im); rect(d, 5, 5, 89, 28, BLACK); rect(d, 6, 6, 88, 27, PLATE); rect(d, 6, 27, 88, 27, NAVY_D); return im
def tictactoe_goods(im):
    mark(im, 96, 9, 'x'); mark(im, 113, 9, 'o'); mark(im, 130, 9, 'x')
def connect_goods(im):
    """A blue wall with round holes, four in a row."""
    L = W.Layer(); L.rect(98, 3, 145, 27, W.c('2c6cd8')); L.rect(98, 3, 145, 3, W.c('8cc8ff')); L.rect(98, 26, 145, 27, W.c('184090')); W.put(im, L.ink(INKY)); d = ImageDraw.Draw(im)
    for r, row in enumerate(('......', '..yr..', '.yrrry'[:6])):
        for c, k in enumerate(row):
            x, y = 100 + 8 * c, 5 + 7 * r; col = {'.': '#122a66', 'r': '#ff5a5e', 'y': '#ffc83c'}[k]; rect(d, x + 1, y, x + 3, y + 4, col); rect(d, x, y + 1, x + 4, y + 3, col)
im, d = window(''); im.save(TEX + 'social.png')
im = Image.new('RGBA', (160, 71), BLACK); im.paste(party_scene(), (1, 1)); im.save(TEX + 'social_party.png')
game_card(SKYBLUE, 130, False, tictactoe_goods).save(TEX + 'social_tictactoe.png'); game_card(SKYBLUE, 40, False, connect_goods).save(TEX + 'social_connect.png')
SOCIAL_COLOURS = {'blue': SKYBLUE, 'amber': AMBER, 'red': RED, 'grey': GREY, 'green': GREEN}
def player_card(w, colours, right):
    """A coloured end for the head and a dark plate for the name."""
    im, d = new(w, 17); tile(im, 0, 0, w - 1, 16, colours); x0, x1 = (2, w - 20) if right else (17, w - 3)
    rect(d, x0, 2, x1, 13, BLACK); rect(d, x0 + 1, 3, x1 - 1, 12, PLATE); return im
for n in ('blue', 'amber', 'red', 'grey'):
    for side, w in (('left', 80), ('right', 79)): player_card(w, SOCIAL_COLOURS[n], side == 'right').save(TEX + f'social_{side}_{n}.png')
SOCIAL_WIDTHS = {'half': 89, 'rest': 70, 'full': 160}
EVEN_WIDTHS = {'even_left': 80, 'even_right': 79}  # two buttons of the same width, in line with the player cards
for size, w in (SOCIAL_WIDTHS | EVEN_WIDTHS).items():
    for n, colours in SOCIAL_COLOURS.items():
        for r, h in enumerate((17, 16)): im, d = new(w, h); tile(im, 0, 0, w - 1, h - 1, colours, 3); im.save(TEX + f'social_{size}_{n}_{r}.png')
# the settings (font shop_settings): one dark list of four lines, and what stands at the end of a line
im, d = new(160, 71); rect(d, 0, 0, 159, 70, BLACK); rect(d, 1, 1, 158, 69, PLATE)
for y in (17, 35, 53): rect(d, 8, y, 151, y, NAVY)
im.save(TEX + 'settings_list.png')
for name, x, back, edge in (('on', 11, GREEN[1], GREEN[3]), ('off', 0, STEEL_D, NAVY)):
    im, d = new(20, 9); rect(d, 1, 0, 18, 8, BLACK); rect(d, 0, 1, 19, 7, BLACK); rect(d, 1, 1, 18, 7, back); rect(d, 1, 1, 18, 1, edge)
    rect(d, x, 0, x + 8, 8, BLACK); rect(d, x + 1, 1, x + 7, 7, WHITE); rect(d, x + 1, 7, x + 7, 7, STEEL_XL); im.save(TEX + f'settings_{name}.png')
for name, dot in (('picked', GREEN[1]), ('free', None)):
    im, d = new(9, 9); rect(d, 2, 0, 6, 8, BLACK); rect(d, 0, 2, 8, 6, BLACK); rect(d, 1, 1, 7, 7, BLACK); rect(d, 2, 1, 6, 7, STEEL); rect(d, 1, 2, 7, 6, STEEL); rect(d, 2, 2, 6, 6, PLATE)
    if dot: rect(d, 3, 3, 5, 5, dot); rect(d, 3, 2, 5, 6, dot); rect(d, 2, 3, 6, 5, dot)
    im.save(TEX + f'settings_{name}.png')
im, d = new(4, 7)
for i in range(7): d.point((3 - abs(3 - i), i), STEEL_L)
im.save(TEX + 'settings_more.png')
im, d = new(160, 17); rect(d, 0, 0, 159, 16, BLACK); rect(d, 1, 1, 158, 15, PLATE); rect(d, 1, 15, 158, 15, NAVY_D); im.save(TEX + 'social_plate.png')

# the friends menu (font shop_friends, FriendsMenu in TopiaCore). Tabs are the social buttons. Row 1 to 4: nine friends each, or one request; row 5: the arrows
im, d = new(160, 71)
for r in range(4):
    for c in range(9): rect(d, 18 * c, 18 * r, 18 * c + 15, 18 * r + 15, PLATE); rect(d, 18 * c, 18 * r, 18 * c + 15, 18 * r, NAVY_D)
im.save(TEX + 'friends_grid.png')
def friends_sign(im, x, y, points, low):
    d = ImageDraw.Draw(im)
    for col, down in ((low, 1), (WHITE, 0)):
        for a, b in points: rect(d, x + a, y + b + down, x + a + 1, y + b + down, col)
im, d = new(160, 17); rect(d, 0, 0, 123, 16, BLACK); rect(d, 1, 1, 122, 15, PLATE); rect(d, 1, 15, 122, 15, NAVY_D); rect(d, 16, 0, 17, 16, BLACK)
tile(im, 124, 0, 141, 16, RED, 3); friends_sign(im, 129, 4, [(i, i) for i in range(7)] + [(6 - i, i) for i in range(7)], RED[3])
tile(im, 142, 0, 159, 16, GREEN, 3); friends_sign(im, 146, 4, ((0, 3), (1, 4), (2, 5), (3, 6), (4, 5), (5, 4), (6, 3), (7, 2), (8, 1)), GREEN[3]); im.save(TEX + 'friends_request.png')
for side, x, way in (('left', 16, 1), ('right', 19, -1)):
    for state, colours in (('on', SKYBLUE), ('off', GREY)):
        im, d = new(36, 16); tile(im, 0, 0, 35, 15, colours, 3)
        for i in range(4): rect(d, x + way * i, 7 - i, x + way * i, 7 + i, WHITE)
        im.save(TEX + f'friends_{side}_{state}.png')
im, d = new(88, 16); rect(d, 0, 0, 87, 15, BLACK); rect(d, 1, 1, 86, 14, PLATE); im.save(TEX + 'friends_plate.png')
im = sky(158, 69, 190); ringed(im, 18, 14, 6, FIRE); ringed(im, 141, 16, 5, OCEAN); platform(im, 22, 135, 57, BERRY, 5, (40, 118), 69)      # when the page is empty
player(im, 34, 56, 'phones', ((17, 27), (12, 28), (10, 31)), ((27, 27), (32, 23), (35, 16)), STAND); player(im, 76, 56, 'keeper', ((17, 27), (12, 28), (10, 31)), ((27, 27), (32, 23), (35, 16)), STAND, True); im.alpha_composite(heart, (73, 22))
frame = Image.new('RGBA', (160, 71), BLACK); frame.paste(im.crop((0, 0, 158, 69)), (1, 1)); frame.save(TEX + 'friends_empty.png')
COUNTS = [str(n) for n in range(1, 10)] + ['9+']                     # how many requests wait, in red over the corner of the tab; all end at the right edge
im, _ = new(18 * len(COUNTS), 10)
for n, t in enumerate(COUNTS):
    d = ImageDraw.Draw(im); x1 = 18 * n + 17; x0 = x1 - width(t) - 5; rect(d, x0, 0, x1, 9, BLACK); rect(d, x0 + 1, 1, x1 - 1, 8, RED[1]); text(im, x0 + 3, 2, t, WHITE)
im.save(TEX + 'friends_count.png')
# the dot on a friend's head, online or not: an item of its own on top of the head (items/friend_*.json)
for state, col in (('online', GREEN[1]), ('offline', STEEL)):
    im, d = new(16, 16); rect(d, 10, 10, 15, 15, BLACK); rect(d, 11, 11, 14, 14, col); im.save(f'assets/clubtopia/textures/item/interface/friend_{state}.png')
    json.dump({'parent': 'minecraft:item/generated', 'gui_light': 'front', 'textures': {'layer0': f'clubtopia:item/interface/friend_{state}'}, 'display': {'gui': {'translation': [0, 0, 40]}}}, open(f'assets/clubtopia/models/item/interface/friend_{state}.json', 'w'), indent=2)
    flat = json.load(open('assets/clubtopia/items/head_2d.json'))['model']
    json.dump({'model': {'type': 'minecraft:composite', 'models': [flat, {'type': 'minecraft:model', 'model': f'clubtopia:item/interface/friend_{state}'}]}}, open(f'assets/clubtopia/items/friend_{state}.json', 'w'), indent=2)

# -- text sheet: white, tinted by the component's colour, with a see-through shadow that suits any tile
chars = list(GLYPHS); COLS = 8
while len(chars) % COLS: chars.append('\0')
sheet, _ = new(COLS * 6, len(chars) // COLS * 6)
for i, c in enumerate(chars):
    if c != '\0': text(sheet, i % COLS * 6, i // COLS * 6, c, WHITE, (0, 0, 0, 130))
sheet.save(TEX + 'text.png')
TALL = 13                                                        # a font may not reach higher than its cells are tall
plain, _ = new(sheet.width, len(chars) // COLS * TALL)              # for dark text on the title plate
for i, c in enumerate(chars):
    if c != '\0': text(plain, i % COLS * 6, i // COLS * TALL, c, WHITE)
plain.save(TEX + 'text_plain.png')
for name in ('coin', 'star'): hud_icon(name).save(TEX + name + '.png')
text_rows = [''.join(chars[i:i + COLS]) for i in range(0, len(chars), COLS)]

# -- fonts. 19 is the ascent that puts a glyph's top edge on the panel's top edge
SPACES = {chr(0xE000 + i): 2 ** i for i in range(9)} | {chr(0xE010 + i): -2 ** i for i in range(9)}
def bitmap(f, y, h, *ch): return {'type': 'bitmap', 'file': f'clubtopia:interface/shop/{f}.png', 'ascent': 19 - y, 'height': h, 'chars': list(ch)}
def badge_sheets(y):
    """All badges in their real size, with the characters they have in chat."""
    chat = json.load(open('assets/minecraft/font/default.json'))['providers']
    return [p | {'ascent': 19 - y, 'height': 14} for p in chat if p.get('file') in ('clubtopia:cosmetics/badges/title_ico_tab.png', 'clubtopia:cosmetics/badges/badges.png')]
def write(name, providers):
    json.dump({'providers': [{'type': 'space', 'advances': SPACES | {' ': 4}}] + providers}, open(FONT + name + '.json', 'w'), indent=2)
write('shop', [bitmap('list_hats', 0, 133, '\uE100'), bitmap('list_items', 0, 133, '\uE105'), bitmap('list_titles', 0, 133, '\uE106'),
    bitmap('listings', 0, 133, '\uE142'), bitmap('confirm', 0, 133, '\uE101'),
    *(bitmap(f'card_{name}', 23 + 18 * r, 19, chr(0xE110 + 4 * r + n)) for n, name in enumerate(('hats', 'items', 'titles', 'own')) for r in range(ROWS)),
    *(bitmap('handle', 35 + round(i * 57 / 14), 9, chr(0xE170 + i)) for i in range(15)),
    bitmap('back', 114, 15, '\uE102'), bitmap('buy_off', 95, 16, '\uE104'),
    bitmap('market', 0, 133, '\uE140'), bitmap('phone', 0, 133, '\uE143'), bitmap('phone_servers', 0, 133, '\uE144'), bitmap('phone_staff', 0, 133, '\uE146'), bitmap('sell', 0, 133, '\uE141'), bitmap('sell_off', 113, 17, '\uE145')])
write('shop_profile', [bitmap('profile_own', 0, 133, '\uE100'), *(bitmap('profile_view' + n, 0, 133, chr(0xE101 + i)) for i, n in enumerate(('', '_party', '_friend', '_friend_party'))),
    *(bitmap(f'profile_own_{n}', 24, 71, chr(0xE110 + n)) for n in range(len(BACKGROUNDS))), *(bitmap(f'profile_view_{n}', 24, 89, chr(0xE120 + n)) for n in range(len(BACKGROUNDS))),
    bitmap('profile_badge_frame', 25, 18, '\uE130'), bitmap('profile_badge_plate', 26, 16, '\uE131'), bitmap('profile_badge_none', 25, 18, '\uE132'), *badge_sheets(27)])
write('shop_title', [bitmap('text_plain', 6, TALL, *text_rows)])
write('shop_friends', [bitmap('friends_grid', 42, 71, '\uE100'), bitmap('friends_empty', 42, 71, '\uE101'), *(bitmap('friends_request', 42 + 18 * r, 17, chr(0xE110 + r)) for r in range(4)),
    *(bitmap(f'friends_{n}', 114, 16, chr(0xE120 + i)) for i, n in enumerate(('left_off', 'left_on', 'right_off', 'right_on', 'plate'))), bitmap('friends_count', 21, 10, ''.join(chr(0xE130 + n) for n in range(len(COUNTS))))])
SERVER_TOPS = (24, 60, 96)
server_cards = [f'{size}_{n}' for size in ('wide', 'narrow') for n in [f'{k}_{t}' for k in SERVER_KINDS if size == 'narrow' or k == 'lobby' for t in ('on', 'here', 'off')] + ['more']]
write('shop_servers', [bitmap('servers', 0, 133, '\uE100'), bitmap('servers_staff', 0, 133, '\uE101')]
    + [bitmap('server_tab', y, 35, chr(0xE102 + r)) for r, y in enumerate(SERVER_TOPS)]
    + [bitmap('server_' + n, y, 35, chr(0xE110 + 16 * r + i)) for r, y in enumerate(SERVER_TOPS) for i, n in enumerate(server_cards)])
print('server cards:', server_cards)
write('shop_social', [bitmap('social', 0, 133, '\uE100'), bitmap('social_party', 24, 71, '\uE101'), bitmap('social_tictactoe', 24, 35, '\uE102'), bitmap('social_connect', 60, 35, '\uE103'), bitmap('social_plate', 96, 17, '\uE104')]
    + [bitmap(f'social_{side}_{n}', 24 + 18 * r, 17, chr(0xE110 + 8 * r + 4 * s + i)) for r in range(4) for s, side in enumerate(('left', 'right')) for i, n in enumerate(('blue', 'amber', 'red', 'grey'))]
    + [bitmap(f'social_{size}_{n}_{r}', (96, 114)[r], (17, 16)[r], chr(0xE130 + 16 * r + 5 * s + i)) for r in (0, 1) for s, size in enumerate(SOCIAL_WIDTHS) for i, n in enumerate(SOCIAL_COLOURS)]
    # the staff menu has buttons in every row: E150, E160, E170 and E180 for rows 0 to 3
    + [bitmap(f'social_{size}_{n}_0', 24 + 18 * r, 17, chr(0xE150 + 16 * r + 5 * s + i)) for r in range(4) for s, size in enumerate(SOCIAL_WIDTHS) for i, n in enumerate(SOCIAL_COLOURS)]
    # E190 to E1E0: the two even halves, rows 0 to 5
    + [bitmap(f'social_{size}_{n}_{int(r == 5)}', 24 + 18 * r, 17 - (r == 5), chr(0xE190 + 16 * r + 5 * s + i)) for r in range(6) for s, size in enumerate(EVEN_WIDTHS) for i, n in enumerate(SOCIAL_COLOURS)])
SETTINGS_ENDS = (('on', 4, 9), ('off', 4, 9), ('picked', 4, 9), ('free', 4, 9), ('more', 5, 7))
write('shop_settings', [bitmap('settings_list', 42, 71, '\uE100')]
    + [bitmap('settings_' + n, 42 + 18 * r + dy, h, chr(0xE110 + 8 * r + i)) for r in range(4) for i, (n, dy, h) in enumerate(SETTINGS_ENDS)])
for y in (29, 30, 47, 48, 49, 59, 65, 66, 78, 79, 83, 82, 84, 98, 101, 102, 118, 119, *(t + o for t in SERVER_TOPS for o in (9, 20))):
    write(f'shop_{y}', [bitmap('text', y, 6, *text_rows), bitmap('coin', y - 3, 12, '\uE130'), bitmap('star', y - 3, 12, '\uE131')])
print('narrow glyphs:', {c: len(g.split()[0]) for c, g in GLYPHS.items() if len(g.split()[0]) != 5})
