#!/usr/bin/env python3
"""Draws the shop menu art and writes its fonts. Run from the pack root.

    python3 .github/tools/shop_art.py

The look follows the pack's other menus (grey title plate, steel frame, bright tiles with a
white shelf, dark text plates), but every pixel is drawn here. Needs Pillow. Lives in
.github so it is left out of the published pack. Positions are shared with
ShopScreen.java in TopiaCore.
"""
import json, os
from PIL import Image, ImageDraw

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
im, d = window('SHOP')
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
    bitmap('prev', 114, 15, '\uE102'), bitmap('next', 114, 15, '\uE103'), bitmap('buy_off', 95, 16, '\uE104')])
for y in (30, 64, 66, 82, 100, 118):
    write(f'shop_{y}', [bitmap('text', y, 6, *text_rows), bitmap('coin', y - 3, 12, '\uE130'), bitmap('star', y - 3, 12, '\uE131')])
print('narrow glyphs:', {c: len(g.split()[0]) for c, g in GLYPHS.items() if len(g.split()[0]) != 5})
