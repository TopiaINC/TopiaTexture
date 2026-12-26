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

TEX = 'assets/clubtopia/textures/ui/shop/'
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
BLUE = ('#8fe6ff', '#2f9fe0', '#4bb4ec', '#125a9e', '#0b3a70', '#7ad2f7', '#c4f0ff')
GOLD = ('#ffe08a', '#f59a1f', '#ffb13b', '#a8481a', '#742a12', '#ffc95c', '#ffeaa8')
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
 '?':'####. ....# .###. ..... .#...',':':'. # . # .',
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
    im = Image.open(f'assets/minecraft/textures/clubtopia/font/{name}_hud_backdrop.png').convert('RGBA').crop((33, 0, 45, 12))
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
# -- browse
im, d = window('MARKETPLACE')
for g in range(3):
    for y in (41, 77): slot(d, 8 + 54 * g, y, 59 + 54 * g, y + 32)
balance_plates(im)
im.save(TEX + 'panel.png')

# -- one tab and one card per tab colour
for n, pal in enumerate((PINK, BLUE, GOLD)):
    im, d = new(52, 15); tile(im, 0, 0, 51, 14, pal); im.save(TEX + f'tab_{n}.png')
    im, d = new(52, 34); tile(im, 0, 0, 51, 33, pal)
    for y in range(2, 18):                                   # stepped glow behind the item
        for x in range(2, 50):
            sx, sy = x // 2 * 2 - 25, y // 2 * 2 - 13
            r = sx * sx + sy * sy * 1.4
            if r < 110: d.point((x, y), pal[6])
            elif r < 260: d.point((x, y), pal[5])
    rect(d, 1, 18, 50, 18, WHITE); rect(d, 1, 18, 4, 18, WINDOW)          # the shelf the item stands on
    rect(d, 1, 19, 50, 32, pal[3]); rect(d, 3, 19, 48, 32, PLATE); rect(d, 3, 19, 48, 19, BLACK)
    im.save(TEX + f'card_{n}.png')
im, d = new(52, 15); tile(im, 0, 0, 51, 14, ('#8b9bb4', '#4a5679', '#525f84', '#2e3654', '#262b44')); im.save(TEX + 'tab_off.png')
for name, flip in (('prev', False), ('next', True)):
    im, d = new(16, 15); rect(d, 0, 0, 15, 14, BLACK); rect(d, 1, 1, 14, 13, STEEL_D); rect(d, 1, 1, 14, 1, STEEL_L); rect(d, 1, 12, 14, 13, NAVY)
    clear(im, (0, 0), (15, 0), (0, 14), (15, 14))
    for i in range(4): d.line((6 + i, 6 - i, 6 + i, 6 + i), WHITE); d.point((6 + i, 7 + i), NAVY_D)
    (im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im).save(TEX + name + '.png')

# -- confirm: inside the stall at night
im, d = window('BUY ITEM')
rect(d, 7, 22, 168, 129, STEEL); rect(d, 7, 129, 168, 129, STEEL_D); rect(d, 168, 24, 168, 129, STEEL_D); rect(d, 7, 24, 7, 128, STEEL_XL)
rect(d, 9, 24, 166, 127, BLACK)
bands = ['#8d6bff', '#7450e0', '#5d3bc2', '#4a2ca3', '#3a2286', '#2d1a6b']
for y in range(25, 94):
    for x in range(10, 166):
        sx, sy = abs(x // 4 * 4 + 2 + (y // 4 % 2) * 2 - 88), abs(y // 4 * 4 + 2 - 50)
        d.point((x, y), bands[min(5, int((sx * sx + sy * sy * 2.2) ** .5 / 14))])
for x, y in ((24, 31), (47, 44), (62, 29), (118, 30), (133, 41), (152, 33), (70, 40), (108, 47)):
    d.point((x, y), WHITE)
    for p in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)): d.point(p, '#b59cff')
# back wall, stepped like the scenery in the other menus
for x0, h in ((10, 34), (18, 28), (26, 20), (34, 14), (42, 8)):
    for a, b in ((x0, x0 + 7), (175 - x0 - 7, 175 - x0)):
        rect(d, a, 94 - h, b, 93, '#23486b'); rect(d, a, 94 - h, b, 94 - h, '#3d86a8'); rect(d, a, 94 - h - 1, b, 94 - h - 1, BLACK)
for x, y in ((12, 66), (20, 74), (29, 80), (13, 82), (148, 80), (157, 70), (160, 84)): rect(d, x, y, x + 4, y + 1, '#1a3654')
# posts
for x in (11, 160):
    rect(d, x - 1, 24, x + 5, 94, BLACK); rect(d, x, 24, x + 4, 93, '#a85a32'); rect(d, x, 24, x, 93, '#d98a4e'); rect(d, x + 4, 24, x + 4, 93, '#6e3322')
    for y in range(34, 92, 14): rect(d, x + 1, y, x + 3, y, '#7d3f28')
# counter
rect(d, 10, 92, 165, 126, BLACK); rect(d, 10, 93, 165, 96, '#ffb13b'); rect(d, 10, 93, 165, 93, '#ffe08a'); rect(d, 10, 97, 165, 126, '#a84a2a'); rect(d, 10, 97, 165, 98, '#6e2a22')
for x in range(10, 166, 26): rect(d, x, 99, x, 126, '#7d3424'); rect(d, x + 1, 99, x + 1, 126, '#c2623a')
# goods on two shelves
shelf(d, 20, 66, 58); shelf(d, 110, 156, 58)
K = {'#': BLACK, 'r': '#e0504f', 'R': '#8f1540', 'p': '#ff9a98', 'y': '#ffc83d', 'Y': '#fff1a8', 'g': '#4fb53c', 'G': '#1c6b3f', 'l': '#b4f07a',
     'o': '#d98a4e', 'O': '#a85a32', 'c': '#f3c79a', 'w': WHITE, 'b': '#2f9fe0', 'B': '#125a9e', 'h': '#8fe6ff', 'v': '#7a4fe0', 'V': '#47289c', 's': '#c0cbdc'}
gift = ['...##...##...','..#yy#.#yy#..','..#y##y##y#..','.####yYy####.','#hbbbbyybbbb#','#bbbbbyybbbB#','#############','.#bbbbyybbB#.','.#hbbbyybbB#.','.#bbbbyybbB#.','.#bbbbyybbB#.','.#BBBByyBBB#.','.###########.']
bear = ['.##.....##.','#oo#####oo#','#oOoooooOo#','.#ooooooo#.','.#o#ooo#o#.','.#occ#cco#.','..#ccccc#..','.##ooooo##.','#oo#ccc#oo#','#oo#ccc#oo#','.##ooooo##.','#OOo###oOO#','.###...###.']
plant = ['...#...#...','..#l#.#g#..','.#lg###gg#.','.#ggGgGgg#.','#lg#gGg#gg#','#g##gGg##G#','.#.#gGg#.#.','..#######..','..#prrrR#..','..#rrrrR#..','...#rrR#...','...#rrR#...','...#####...']
mug = ['.........','.######..','#wwwwws#.','#wwwwws##','#wpwpws.#','#wpppws##','#wwpwws#.','.######..']
hat = ['......####...','.....#vvV#...','....#vvvV#...','....#vvV#....','...#vvvV#....','..#vvvvV#....','..#yyyyyy#...','.##yyyyyy##..','#vvvvvvvvvV#.','.##########..']
sprite(im, 22, 46, gift, K); sprite(im, 38, 46, bear, K); sprite(im, 53, 46, plant, K)
sprite(im, 112, 49, hat, K); sprite(im, 127, 51, mug, K)
stack = ['...#####...','..#ooyys#..','..#yyyyo#..','.#########.','.#oyyyyyo#.','.#yyyyyyo#.','###########','#oyyyyyyyo#','#yyyyyyyyo#','###########']
sprite(im, 142, 48, [r.replace('s', 'o').replace('o', 'z') for r in stack], K | {'z': '#e8982a'})
# item slot, name, price, buttons, balance
rect(d, 76, 38, 99, 61, BLACK); rect(d, 77, 39, 98, 60, STEEL); rect(d, 77, 39, 98, 39, STEEL_XL); rect(d, 77, 60, 98, 60, STEEL_D); rect(d, 78, 40, 97, 59, BLACK); rect(d, 79, 41, 96, 58, '#8b8b8b')
clear_pts = ((76, 38), (99, 38), (76, 61), (99, 61))
for p in clear_pts: d.point(p, bands[1])
plate(im, 17, 62, 158, 74); plate(im, 50, 76, 125, 93)
button(im, 25, 95, 78, 110, RED, 'CANCEL'); button(im, 97, 95, 150, 110, GREEN, 'BUY')
balance_plates(im)
im.save(TEX + 'confirm.png')
im, d = new(54, 16); button(im, 0, 0, 53, 15, GREY, 'NOT YET'); im.save(TEX + 'buy_off.png')

# -- marketplace: main menu, listing an item, own listings
W = world
LILAC = ('#cdb0ff', '#7f4fe0', '#9366ee', '#43249c', '#2d1670', '#a783f6', '#c9b0ff')
LIME = ('#c8f58a', '#46ad3c', '#5cc148', '#1c6b3f', '#0d4430', '#7fd65a', '#b4f07a')
AMBER = ('#ffe89a', '#f29a1c', '#ffae30', '#a8481a', '#742a12', '#ffc648', '#ffe48a')
ORBIT = ('#ff8ae6', '#3d1078', '#5c149a', '#a81c92', '#5e0f62')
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

# -- the space both selling screens look out on
SPACE = W.cs('0d0726 170a3a 260d56 3d1078 5c149a 8a1cb4 bb2cc0 ea4cc8')
NEON_C, NEON_P = W.cs('0c4c8c 149cd8 48e4ff d8ffff'), W.cs('6a1080 c022b4 ff4cd0 ffc4f4')
HULL = W.cs('120c30 221a50 3a3078 6a5cb4')
DUST = W.cs('3c0c64 7a1a94 c83cb8 ff8cd4')
def space(w, h, bands, stars):
    """Deep violet with bands of nebula (height at the left edge, slope, half width, brightness) and stars (x, y, big)."""
    im = Image.new('RGBA', (W.W, W.H), W.INK); L = W.Layer()
    for y in range(h):
        for x in range(w):
            X = x // 2 * 2; k = .9 + (y - X * .3 + 5 * math.sin(X * .07)) / h * 2.6
            for y0, slope, half, bright in bands:
                mid = y0 + slope * X + 3 * math.sin(X * .11 + y0) + 1.6 * math.sin(X * .31)
                k = max(k, bright - abs(y - mid) / half * bright * (.8 if y < mid else 1.2))
            L.px(x, y, SPACE[max(0, min(7, int(k)))])
    for x, y, big in stars:
        o = L.p[x, y]; L.dots(W.c('ffffff') if big else W.mix(o, W.c('ffd8ff'), .65), (x, y))
        if big: L.dots(W.mix(o, W.c('ffb4f4'), .55), (x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
    W.put(im, L)
    return im
def oval(L, cx, cy, rx, ry, tilt, part, col):
    """A thin orbit. part(angle) picks the stretch that is drawn, col(angle) its colour."""
    for i in range(1440):
        a = i * math.pi / 720
        if part(a):
            u, v = rx * math.cos(a), ry * math.sin(a)
            L.px(round(cx + u * math.cos(tilt) - v * math.sin(tilt)), round(cy + u * math.sin(tilt) + v * math.cos(tilt)), col(a))
def planet(im, cx, cy, r, tilt, light):
    """A banded magenta giant with a dark night side and a dust ring. light points to the sun."""
    bands = [W.cs(q) for q in ('46187a 7c1a94 e03cb4 ff9cdc', '541c84 98208c ff5cb8 ffc4e4', '3a126a 661690 bc30b4 f474d0', '541c84 b02c8c ff7cb4 ffdcd8')]
    def ring(front):
        L = W.Layer()
        for k, t in ((1.45, 1), (1.53, 2), (1.61, 3), (1.69, 2), (1.85, 1), (1.93, 0)):
            oval(L, cx, cy, r * k, r * k * .27, tilt, lambda a: (math.sin(a) > 0) == front, lambda a: DUST[max(0, t - (math.cos(a) < -.35))])
        W.put(im, L)
    ring(False); L = W.Layer()
    for y in range(int(cy - r), int(cy + r) + 1):
        for x in range(int(cx - r), int(cx + r) + 1):
            u, v = (x - cx) / r, (y - cy) / r
            if u * u + v * v > 1 - .5 / r: continue
            q = v * math.cos(tilt) - u * math.sin(tilt) + .05 * math.sin(u * 5 + v * 9)
            lum = u * light[0] + v * light[1] + .35 * math.sqrt(1 - u * u - v * v)
            k = 3 if lum > .82 else 2 if lum > .3 else 1 if lum > -.08 else 0
            if abs(q - .36) < .06: k = max(0, k - 1)           # the shadow of the ring
            L.px(x, y, bands[int((q + 1.1) * 4.4) * 3 % 4][k])
    W.put(im, L.ink(SPACE[0])); ring(True)
def deck(im, cx, cy, rx, ry, depth):
    """A round floating platform: rim lit cyan to pink, windows, a hull that narrows down to its engine."""
    foot = cy + depth
    W.glow(im, cx, foot + 2, [(rx * .5, .25), (rx * .36, .45), (rx * .2, .7)], NEON_P[2], .45)
    L = W.Layer()
    for y in range(cy, foot + 1):
        t = (y - cy) / depth
        half = rx * (1 - .1 * t if t < .35 else .965 - (t - .35) * 1.15)
        for x in range(math.ceil(cx - half), int(cx + half) + 1):
            u = (x - cx) / half
            low = round(y + ry * math.sqrt(max(0, 1 - u * u)) * (1 - t * .7))
            L.rect(x, low - 1, x, low, HULL[3 if u < -.7 else 2 if u < -.1 else 1 if u < .6 else 0])
    W.put(im, L.ink()); L = W.Layer()
    for x in range(cx - rx, cx + rx + 1):
        hh = ry * math.sqrt(1 - ((x - cx) / rx) ** 2)
        L.rect(x, round(cy - hh), x, round(cy + hh), HULL[1])
    oval(L, cx, cy, rx * .72, ry * .7, 0, lambda a: True, lambda a: HULL[2])
    for o in (1, 0):
        oval(L, cx, cy + o, rx, ry, 0, lambda a: o == 0 or math.sin(a) > 0, lambda a: (NEON_C if math.cos(a) < .15 else NEON_P)[2 - o])
    for i in range(-3, 4):
        x = round(cx + i * rx * .23); y = round(cy + ry * math.sqrt(1 - (i * .23) ** 2)) + 4
        L.rect(x - 1, y, x + 1, y, W.GOLD[3 if i < 1 else 2])
    W.put(im, L)
def beam(im, cx, y0, y1, w0, w1):
    """Light that stands on the deck, brighter in the middle, and its lamp."""
    p = im.load()
    for y in range(y0, y1 + 1):
        half = w0 + (w1 - w0) * (y - y0) / (y1 - y0)
        for x in range(math.ceil(cx - half), int(cx + half) + 1):
            u = abs(x - cx) / half; p[x, y] = W.mix(p[x, y], NEON_C[2], .55 if u < .35 else .36 if u < .7 else .2)
    L = W.Layer(); oval(L, cx, y1, w1, w1 / 4.5, 0, lambda a: True, lambda a: NEON_C[3]); W.put(im, L)

def tower(im, x, y):
    """The station's control tower: lit deck window, aerial."""
    L = W.Layer()
    L.rect(x + 1, y + 6, x + 5, y + 17, HULL[2]); L.rect(x + 1, y + 6, x + 1, y + 17, HULL[3]); L.rect(x + 5, y + 6, x + 5, y + 17, HULL[1])
    L.rect(x - 1, y, x + 7, y + 5, HULL[2]); L.rect(x - 1, y, x + 7, y, HULL[3]); L.rect(x - 1, y + 2, x + 7, y + 3, NEON_C[2]); L.rect(x - 1, y + 2, x + 1, y + 3, NEON_C[3])
    L.rect(x + 3, y - 5, x + 3, y - 1, HULL[3]); L.px(x + 3, y - 6, NEON_P[2])
    L.dots(W.GOLD[2], (x + 3, y + 8), (x + 3, y + 11), (x + 3, y + 14))
    W.put(im, L.ink())
def cargo(im, x, y):
    """Two containers with a neon strip, ready to be sold."""
    for a, b, ramp in ((x, y + 6, NEON_C), (x + 1, y, NEON_P)):
        L = W.Layer()
        L.rect(a, b, a + 5, b + 4, HULL[2]); L.rect(a, b, a + 5, b, HULL[3]); L.rect(a, b + 2, a + 5, b + 2, ramp[2]); L.rect(a + 5, b + 1, a + 5, b + 4, HULL[1])
        W.put(im, L.ink())

def sell_scene():
    """A trading post in orbit: goods circle the deck, the best one stands in the light. 87 x 84."""
    im = space(87, 84, ((70, -.45, 26, 7.6), (100, -.3, 18, 6.4)), ((6, 15, 0), (15, 22, 1), (30, 14, 0), (4, 32, 0), (82, 60, 0), (24, 33, 0), (80, 13, 0), (72, 68, 0)))
    planet(im, 60, 33, 19, -.38, (.72, -.6))
    path = (43, 57, 40, 20, -.12)
    L = W.Layer(); oval(L, *path, lambda a: math.sin(a) < 0, lambda a: NEON_C[1]); W.put(im, L)
    deck(im, 41, 62, 27, 6, 13)
    tower(im, 22, 43); cargo(im, 56, 47)
    beam(im, 41, 36, 62, 9, 13)
    L = W.Layer(); oval(L, *path, lambda a: math.sin(a) > 0, lambda a: NEON_C[2]); W.put(im, L)
    for x, y, r in ((41, 42, 11), (9, 68, 11), (77, 50, 10), (14, 42, 9)): W.glow(im, x, y, [(r, .22), (r * .75, .4)], NEON_P[2])
    on(im, 'king', 35, 38); on(im, 'felt', 1, 64); saber(im, 69, 56)
    im.alpha_composite(hud_icon('coin'), (8, 36))
    return im.crop((0, 0, 87, 84))

im, d = window('MARKETPLACE')
tile(im, 8, 24, 96, 112, ORBIT); im.paste(sell_scene(), (9, 26))
text(im, 53 - width('SELL ITEMS') // 2, 29, 'SELL ITEMS', WHITE, ORBIT[3])
button(im, 8, 114, 96, 129, RED, 'MY LISTINGS')
y = goods_tile(im, 24, 58, LIME, 'HATS')
on(im, 'felt', 102, y - 11); on(im, 'king', 126, y - 10); on(im, 'cone', 148, y - 13)
y = goods_tile(im, 60, 94, LILAC, 'ITEMS')
on(im, 'plush', 104, y - 13); saber(im, 123, y - 1); on(im, 'mug', 149, y - 12)
y = goods_tile(im, 96, 129, AMBER, 'TITLES')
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

def pad_scene():
    """A quiet landing pad in orbit; its light carries the item. 120 x 66."""
    im = space(120, 66, ((66, -.36, 23, 6.8), (84, -.16, 16, 6.2)), ((8, 6, 0), (40, 7, 1), (33, 38, 0), (80, 8, 0), (112, 6, 1), (88, 36, 0), (6, 44, 0), (114, 46, 0)))
    planet(im, 21, 21, 11, -.38, (.72, -.6))
    for x, y, r in ((98, 17, 5), (109, 32, 3)):
        L = W.Layer(); L.ball(x, y, r, r, W.cs('2a0a54 5a2ca8 9c68e8 e8ccff')); W.put(im, L.ink(SPACE[0]))
    deck(im, 60, 48, 38, 7, 10)
    beam(im, 60, 33, 48, 12, 19)
    return im.crop((0, 0, 120, 66))

im, d = window('LIST MY ITEM')
rect(d, 7, 22, 168, 129, STEEL); rect(d, 7, 22, 168, 22, STEEL_XL); rect(d, 7, 129, 168, 129, STEEL_D)
plate(im, 27, 23, 148, 42)
rect(d, 27, 44, 148, 111, BLACK); im.paste(pad_scene(), (28, 45))
d = ImageDraw.Draw(im)
rect(d, 77, 57, 98, 78, BLACK); rect(d, 76, 58, 99, 77, BLACK); rect(d, 77, 58, 98, 77, WHITE); rect(d, 78, 78, 97, 78, STEEL_XL); rect(d, 77, 77, 98, 77, STEEL_XL)
rect(d, 77, 79, 98, 79, BLACK)
rect(d, 79, 59, 96, 76, '#5b5b66'); rect(d, 80, 60, 96, 76, '#b4b4bc'); rect(d, 80, 60, 95, 75, '#8b8b8b')
coin_strip(im, 8, '0d5c34 2f9c3c 58c84a b4f07a', True); coin_strip(im, 152, '7a1238 c22f42 ee5450 ff9a98', False)
button(im, 42, 113, 59, 129, RED, 'X'); button(im, 62, 113, 133, 129, GREEN, 'CONFIRM')
im.save(TEX + 'sell.png')
im, d = new(72, 17); button(im, 0, 0, 71, 16, GREY, 'CONFIRM'); im.save(TEX + 'sell_off.png')

im, d = window('MY LISTINGS')
for g in range(3):
    for y in (41, 77): slot(d, 8 + 54 * g, y, 59 + 54 * g, y + 32)
plate(im, 8, 25, 167, 39); balance_plates(im)
im.save(TEX + 'listings.png')

# -- text sheet: white, tinted by the component's colour, with a see-through shadow that suits any tile
chars = list(GLYPHS); COLS = 8
while len(chars) % COLS: chars.append('\0')
sheet, _ = new(COLS * 6, len(chars) // COLS * 6)
for i, c in enumerate(chars):
    if c != '\0': text(sheet, i % COLS * 6, i // COLS * 6, c, WHITE, (0, 0, 0, 130))
sheet.save(TEX + 'text.png')
for name in ('coin', 'star'): hud_icon(name).save(TEX + name + '.png')
text_rows = [''.join(chars[i:i + COLS]) for i in range(0, len(chars), COLS)]

# -- fonts. 19 is the ascent that puts a glyph's top edge on the panel's top edge
SPACES = {chr(0xE000 + i): 2 ** i for i in range(9)} | {chr(0xE010 + i): -2 ** i for i in range(9)}
def bitmap(f, y, h, *ch): return {'type': 'bitmap', 'file': f'clubtopia:ui/shop/{f}.png', 'ascent': 19 - y, 'height': h, 'chars': list(ch)}
def write(name, providers):
    json.dump({'providers': [{'type': 'space', 'advances': SPACES | {' ': 4}}] + providers}, open(FONT + name + '.json', 'w'), indent=2)
write('shop', [bitmap('panel', 0, 133, '\uE100'), bitmap('confirm', 0, 133, '\uE101'),
    *(bitmap(f'card_{n}', y, 34, chr(0xE110 + n + 4 * r)) for n in range(3) for r, y in enumerate((41, 77))),
    *(bitmap(f'tab_{n}', 25, 15, chr(0xE120 + n)) for n in range(3)), bitmap('tab_off', 25, 15, '\uE123'),
    bitmap('prev', 114, 15, '\uE102'), bitmap('next', 114, 15, '\uE103'), bitmap('buy_off', 95, 16, '\uE104'),
    bitmap('market', 0, 133, '\uE140'), bitmap('sell', 0, 133, '\uE141'), bitmap('listings', 0, 133, '\uE142'), bitmap('sell_off', 113, 17, '\uE145')])
for y in (30, 64, 66, 74, 82, 100, 118):
    write(f'shop_{y}', [bitmap('text', y, 6, *text_rows), bitmap('coin', y - 3, 12, '\uE130'), bitmap('star', y - 3, 12, '\uE131')])
print('narrow glyphs:', {c: len(g.split()[0]) for c, g in GLYPHS.items() if len(g.split()[0]) != 5})
