#!/usr/bin/env python3
"""Draws the shop menu art and writes its fonts. Run from the pack root.

    python3 .github/tools/shop_art.py

The look follows the pack's other menus (grey title plate, steel frame, bright tiles with a
white shelf, dark text plates), but every pixel is drawn here. Needs Pillow. Lives in
.github so it is left out of the published pack. Positions are shared with
ShopScreen.java in TopiaCore.
"""
import json, os, sys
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
def awning(im):
    """Hangs from just under the title plate, in front of the frame."""
    d = ImageDraw.Draw(im)
    for i in range(12):
        x = 4 + i * 14; pink = i % 2 == 0
        a, hi, lo = ('#e0509f', '#ff86c4', '#a82a78') if pink else ('#ffffff', '#ffffff', '#b9c6dc')
        rect(d, x, 16, x + 13, 22, BLACK); rect(d, x + 1, 23, x + 12, 23, BLACK); rect(d, x + 3, 24, x + 10, 24, BLACK)
        rect(d, x, 17, x + 13, 21, a); rect(d, x, 17, x + 13, 17, hi); rect(d, x, 20, x + 13, 21, lo)
        rect(d, x + 1, 22, x + 12, 22, lo); rect(d, x + 3, 23, x + 10, 23, lo)
        rect(d, x + 13, 17, x + 13, 21, BLACK) if i < 11 else None
    rect(d, 3, 17, 3, 21, BLACK); rect(d, 172, 17, 172, 21, BLACK)

# -- browse
im, d = window('MARKETPLACE')
for g in range(3):
    for y in (41, 77): slot(d, 8 + 54 * g, y, 59 + 54 * g, y + 32)
balance_plates(im)
awning(im); im.save(TEX + 'panel.png')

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
awning(im); im.save(TEX + 'confirm.png')
im, d = new(54, 16); button(im, 0, 0, 53, 15, GREY, 'NOT YET'); im.save(TEX + 'buy_off.png')

# -- marketplace: main menu, listing an item, own listings
W = world
LILAC = ('#cdb0ff', '#7f4fe0', '#9366ee', '#43249c', '#2d1670', '#a783f6', '#c9b0ff')
LIME = ('#c8f58a', '#46ad3c', '#5cc148', '#1c6b3f', '#0d4430', '#7fd65a', '#b4f07a')
AMBER = ('#ffe89a', '#f29a1c', '#ffae30', '#a8481a', '#742a12', '#ffc648', '#ffe48a')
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
 # the raccoon of the backdrop, here on its feet with both paws up
 'porter': (['aa.........bb', 'aaa.......bbb', 'tuAa.....aAtu', 'tuaaaaaaaaatu', 'tuwwwaaawwwtu', 'twKKKwawKKKvu', 'tKKWKKwKKWKKu', 'taKKKwwwKKKbu',
             'ttwwwwKwwwvuu', '.ttwwwwwvvuu.', '..ttttttuuu..', '..ttttttuuu..', '..tttttuuuu..', '..tttttuuuu..', '..aaa..bbb...', '..aaa..bbb...'],
            W.SPR['coon'][1] | {'t': W.PINK[2], 'u': W.PINK[1]}),
}
W.SPR.update(GOODS)
def on(im, name, x, y, flip=False): W.spr(im, name, x, y, flip)
TINY = {'V': '#.# #.# #.# #.# .#.', 'I': '# # # # #', 'P': '##. #.# ##. #.. #..', 'R': '##. #.# ##. #.# #.#', 'O': '### #.# #.# #.# ###',
        'G': '### #.. #.# #.# ###'}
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
def banner(im, x, y, word, ramp):
    """A title on a cloth banner with folded tails."""
    n = sum(len(TINY[c].split()[0]) + 1 for c in word) + 3
    L = W.Layer()
    for a, s in ((x - 3, 1), (x + n + 2, -1)):
        L.rect(min(a, a + 3 * s), y + 3, max(a, a + 3 * s), y + 9, ramp[1]); L.rect(a + 3 * s, y + 3, a + 3 * s, y + 9, ramp[0])
        L.dots((0, 0, 0, 0), (a, y + 5), (a, y + 6), (a, y + 7), (a + s, y + 6))
    W.put(im, L.ink()); L = W.Layer()
    L.rect(x, y, x + n - 1, y + 7, ramp[1]); L.rect(x, y, x + n - 1, y, ramp[3]); L.rect(x, y + 1, x + n - 1, y + 1, ramp[2])
    i = x + 2
    for c in word:
        rows = TINY[c].split()
        for j, r in enumerate(rows):
            for k, v in enumerate(r):
                if v == '#': L.px(i + k, y + 2 + j, W.c('ffffff'))
        i += len(rows[0]) + 1
    W.put(im, L.ink())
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

def sell_scene():
    """Our hat stall: the frog buys, the others bring their things. 87 x 84."""
    im = Image.new('RGBA', (W.W, W.H), W.INK); L = W.Layer()
    sky = W.cs('1c74cc 1f86da 2a9ce6 44b6f0 6cd0f8 a4e8fc')
    for y in range(84):
        for x in range(87): L.px(x, y, sky[max(0, min(5, (y + abs(x // 6 * 6 - 42) // -5 + 2) // 11))])
    for x, y in ((8, 15), (81, 14), (20, 20), (4, 9), (78, 21)): L.dots(W.c('d4f6ff'), (x, y))
    W.put(im, L)
    W.cloud(im, -14, 20, 0, W.ICE); W.cloud(im, 62, 26, 0, W.ICE, True)
    W.bank(im, [(0, 60), (12, 57), (30, 55), (60, 57), (76, 54)], W.CYAN, 3)
    W.leaves(im, [(3, 55, 5), (9, 57, 4)], W.LIME, 3)
    # inside of the stall
    L = W.Layer(); L.box(24, 32, 62, 58, W.planks(W.cs('2c1a68 40268c 5434a8 6c48c8'), 5, 8)); W.put(im, L.ink())
    W.glow(im, 43, 45, [(20, .2), (14, .32), (8, .42)], W.c('ffa050'), only=lambda x, y: 24 <= x <= 62 and 32 <= y <= 58)
    L = W.Layer()
    for x in (22, 62):
        L.rect(x, 32, x + 2, 74, W.WOOD[2]); L.rect(x, 32, x, 74, W.WOOD[3]); L.rect(x + 2, 32, x + 2, 74, W.WOOD[1])
    W.put(im, L.ink())
    on(im, 'frog', 36, 36)
    # counter with the blue cloth
    L = W.Layer(); L.box(20, 57, 66, 75, W.planks(W.WOOD, 6, 5)); L.rect(18, 55, 68, 57, W.WOOD[3]); L.rect(18, 57, 68, 57, W.WOOD[1]); W.put(im, L.ink())
    L = W.Layer(); edge = [(28, 64), (33, 69), (38, 64), (43, 71), (48, 64), (53, 69), (58, 64)]
    L.poly([(28, 57)] + edge + [(58, 57)], W.BLUE[1]); L.line(edge, W.GOLD[2]); L.rect(28, 57, 58, 57, W.BLUE[3])
    L.rows(40, 60, ['...g...', 'ggggggg', '.ggggg.', '.gg.gg.'], {'g': W.GOLD[2]}); W.put(im, L.ink())
    on(im, 'jar', 52, 44); on(im, 'bunny', 25, 43)
    # the hat that is its roof
    L = W.Layer()
    L.poly([(14, 25), (24, 28), (43, 30), (62, 28), (72, 25), (69, 32), (60, 35), (43, 36), (26, 35), (17, 32)], W.FELT[1])
    L.line([(16, 28), (26, 31), (43, 33), (58, 31)], W.FELT[2]); L.line([(14, 25), (24, 28), (43, 30), (62, 28), (72, 25)], W.FELT[3])
    W.put(im, L.ink())
    L = W.Layer()
    L.tex([(26, 29), (27, 18), (31, 14), (39, 13), (47, 12), (54, 14), (57, 20), (59, 29), (43, 31)],
          lambda x, y: W.FELT[3 if x < 30 else 2 if x < 42 else 1 if x < 53 else 0])
    L.poly([(26, 23), (43, 25), (58, 23), (59, 28), (43, 30), (26, 28)], W.ORANGE[2]); L.line([(26, 23), (43, 25), (58, 23)], W.ORANGE[3])
    L.line([(44, 14), (46, 17), (45, 21)], W.FELT[0]); L.line([(45, 14), (47, 17), (46, 21)], W.FELT[3])
    L.line([(26, 28), (43, 30), (59, 28)], W.ORANGE[0]); L.rect(45, 23, 51, 29, W.GOLD[2]); L.rect(45, 23, 51, 23, W.GOLD[3]); L.rect(47, 25, 49, 27, W.ORANGE[0])
    W.put(im, L.ink())
    L = W.Layer()                                             # the yellow feather
    for i in range(15):
        cx, w = 29 - round(8 * (i / 14) ** 1.6), (0, 1, 1, 1, 2, 2, 2, 2, 1, 1, 1, 1, 1, 0, 0)[i]
        for x in range(cx - w, cx + w + 1): L.px(x, 27 - i, W.GOLD[3 if x < cx else 2 if x > cx else 1])
    W.put(im, L.ink())
    on(im, 'cat', 56, 11)
    # ground and the ones who sell
    W.bank(im, [(0, 74), (16, 72), (34, 75), (58, 74), (72, 71)], W.SEA, 3)
    W.bank(im, [(0, 82), (20, 80), (46, 81), (70, 79)], W.CYAN, 3)
    L = W.Layer()
    for a, b, y in ((5, 26, 80), (71, 86, 80), (47, 60, 81)): L.rect(a, y, b, y, W.SEA[0]); L.rect(a + 2, y + 1, b + 2, y + 1, W.CYAN[0])
    W.put(im, L)
    on(im, 'hog', 2, 61, True); on(im, 'gift', 18, 68)
    on(im, 'porter', 71, 64); on(im, 'king', 71, 55)
    on(im, 'star', 46, 71)
    return im.crop((0, 0, 87, 84))

im, d = window('MARKETPLACE')
tile(im, 8, 24, 96, 112, BLUE); im.paste(sell_scene(), (9, 26))
text(im, 53 - width('SELL ITEMS') // 2, 29, 'SELL ITEMS', WHITE, BLUE[3])
button(im, 8, 114, 96, 129, RED, 'MY LISTINGS')
y = goods_tile(im, 24, 58, LIME, 'HATS')
on(im, 'felt', 102, y - 11); on(im, 'king', 126, y - 10); on(im, 'cone', 148, y - 13)
y = goods_tile(im, 60, 94, LILAC, 'ITEMS')
on(im, 'plush', 104, y - 13); saber(im, 123, y - 1); on(im, 'mug', 149, y - 12)
y = goods_tile(im, 96, 129, AMBER, 'TITLES')
banner(im, 104, y - 11, 'VIP', W.RED); banner(im, 126, y - 11, 'PRO', W.VIOLET); banner(im, 150, y - 11, 'GG', W.TEAL)
im.save(TEX + 'market.png')

def coin_strip(im, x, pal, plus):
    """The badge in row 0 and the five coins below it. x is the left edge of the column's item place."""
    d = ImageDraw.Draw(im)
    rect(d, x - 1, 35, x + 16, 129, BLACK); rect(d, x, 36, x + 15, 128, NAVY); rect(d, x, 36, x + 15, 36, STEEL_L); rect(d, x, 36, x, 128, STEEL_D); rect(d, x, 128, x + 15, 128, NAVY_D)
    clear_pts = ((x - 1, 35), (x + 16, 35), (x - 1, 129), (x + 16, 129))
    for p in clear_pts: d.point(p, STEEL)
    for k, name in enumerate(('coin', 'coin100', 'coin1k', 'coin100k', 'coin1m')):
        y = 42 + 18 * k
        if k: rect(d, x, y - 2, x + 15, y - 2, NAVY_D); rect(d, x, y - 1, x + 15, y - 1, STEEL_D)
        coin = Image.open(f'assets/clubtopia/textures/item/{name}.png').convert('RGBA'); im.alpha_composite(coin, (x, y))
    L = W.Layer(); L.ball(x + 7.5, 31.5, 7.5, 7.5, W.cs(pal)); W.put(im, L.ink())
    d = ImageDraw.Draw(im)
    for col, o in ((W.cs(pal)[0], 1), (WHITE, 0)):
        rect(d, x + 4, 31 + o, x + 11, 32 + o, col)
        if plus: rect(d, x + 7, 28 + o, x + 8, 35 + o, col)

def night_scene():
    """Our village at night. A cloud carries the item. 120 x 67."""
    im = Image.new('RGBA', (W.W, W.H), W.INK); L = W.Layer()
    sky = W.cs('10164a 1f0c4c 3a0f70 5e129a 8a16b8 bc28c8 ea4cdc')
    for y in range(68):
        for x in range(122): L.px(x, y, sky[max(0, min(6, (y + (x // 8 * 8 - 60) // 7) // 9))])
    for x, y in ((42, 5), (40, 20), (114, 8), (74, 6), (6, 38), (113, 33), (80, 27), (58, 9)):
        o = L.p[x, y]; L.dots(W.c('ffffff'), (x, y)); L.dots(W.mix(o, W.c('ffffff'), .45), (x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
    W.put(im, L)
    L = W.Layer(); W.stripes(L, 98, 17, 10, [W.cs(r) for r in ('7a1f58 c4483c ff8a3c ffc470', '8a3050 e07a4c ffc06c fff0b0', '6a1650 a83048 e85a48 ff9870', '8a3050 e07a4c ffc06c fff0b0')], .32); W.put(im, L.ink())
    W.cloud(im, 30, 9, 1, W.DUSK); W.cloud(im, 84, 22, 1, W.ROSE); W.cloud(im, 0, 27, 0, W.LILAC)
    W.hot_air(im, 17, 13, 9); W.cloud(im, 37, 33, 2, W.LILAC)
    W.bank(im, [(0, 52), (20, 49), (44, 52), (76, 50), (100, 47)], W.cs('8c1cac b428bc e44cc8 ff9ce4'), 3)
    W.bank(im, [(0, 60), (26, 58), (56, 60), (88, 58)], W.SEA, 3)
    W.leaves(im, [(3, 54, 4), (33, 56, 4)], W.LIME, 7); W.leaves(im, [(86, 54, 5), (80, 57, 3)], W.AUTUMN, 8)
    W.house(im, 10, 50, 11, 9, 8, W.ORANGE, W.MINT, 1); W.pane(im, 14, 51, 4, 4)
    W.house(im, 45, 54, 9, 6, 7, W.RED, W.VIOLET, 3); W.pane(im, 48, 55)
    on(im, 'bunny', 70, 51)
    W.house(im, 96, 49, 11, 10, 8, W.ORANGE, W.BLUE, 5); W.pane(im, 100, 50, 4, 4)
    return im.crop((0, 0, 120, 67))

im, d = window('LIST MY ITEM')
rect(d, 7, 22, 168, 129, STEEL); rect(d, 7, 22, 168, 22, STEEL_XL); rect(d, 7, 129, 168, 129, STEEL_D)
plate(im, 27, 23, 148, 42)
rect(d, 27, 44, 148, 111, BLACK); im.paste(night_scene().crop((0, 0, 120, 66)), (28, 45))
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
awning(im); im.save(TEX + 'listings.png')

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
