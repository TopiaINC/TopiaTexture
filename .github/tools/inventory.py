#!/usr/bin/env python3
"""Draws the player's own inventory (E) with a banner per command on both sides. Run from the pack root.

    python3 .github/tools/inventory.py

inventory.png replaces the window of the game. The player, the items and the slots stay the game's own, so nothing here may move:
the player stands in 26-74 / 8-77, the slots are in SLOTS. Our picture covers the crafting grid, which still works underneath.
The banners cannot be part of that picture, the game cuts it at the window. They are two characters in the title the game writes over the
crafting grid ("container.crafting" in the language file, at 97, 6 in the window). A crafting table has the same title.
Only commands that do something when typed alone get a banner.
"""
import json, math, os, sys
from PIL import Image
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import shop_backdrop as W, esc_people, chat_icons as I
c, cs, mix = W.c, W.cs, W.mix
INK, WHITE = c('150a2c'), c('ffffff')
PEOPLE, CALM = I.PEOPLE, I.CALM
SLOTS = [(8, 8 + 18 * i) for i in range(4)] + [(8 + 18 * i, 84 + 18 * j) for j in range(3) for i in range(9)] + [(8 + 18 * i, 142) for i in range(9)] + [(77, 62)]
BLACK, WINDOW, SHADE, NAVY, CELL, DEEP, EDGE = c('000000'), c('c6c6c6'), c('555555'), c('c6c6c6'), c('8b8b8b'), c('373737'), c('ffffff')    # the usual greys of the game: the owner wants them
PLATES = (98, 116)                                                    # the lower two crafting slots, 98 and 116 / 36: the server puts the Discord and Twitter item there
GUI = 'assets/minecraft/textures/gui/'; IMG = 'assets/clubtopia/textures/interface/inventory/'

def blank(w=W.W, h=W.H): return Image.new('RGBA', (w, h))
def put(im, fn, ink=True):
    L = W.Layer(); fn(L); W.put(im, L.ink(INK) if ink else L)
def part(fn, *a, crop=None): t = blank(); fn(t, *a); return t.crop(crop or t.getbbox())
def stick(im, q, x, y): t = blank(*im.size); t.paste(q, (x, y)); im.alpha_composite(t)
def who(im, name, x, y, flip=False, people=PEOPLE):
    """x, y: the upper left corner of the face."""
    q = people[name]; q = q.transpose(Image.FLIP_LEFT_RIGHT) if flip else q; stick(im, q, x - (18 if flip else 16), y - 12)
def sky(im, box, ramp, seed=1, stars=14):
    x0, y0, x1, y1 = box; p = im.load(); f = cs(ramp)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            v = (y - y0) / (y1 - y0 + 1) * len(f); k = int(v); p[x, y] = f[min(len(f) - 1, k + (v - k > .7 and (x + y) % 2))]
    for n in range(stars): x, y = x0 + int(W.h(seed, n, 1) * (x1 - x0)), y0 + int(W.h(seed, n, 2) * (y1 - y0) * .6); p[x, y] = mix(p[x, y], WHITE, .7)

# the logo, small (number 1 of Models/inventory_logo, 2027-01-02): every stroke is 3 thick, every letter 11 high, the walls under them 3, those of the star 2
LOGO = dict(C='.####### ######## ######## ###..... ###..... ###..... ###..... ###..... ######## ######## .#######', L='###.... ###.... ###.... ###.... ###.... ###.... ###.... ###.... ####### ####### #######',
 U='###..### ###..### ###..### ###..### ###..### ###..### ###..### ###..### ######## ######## .######.', B='#######. ######## ######## ###..### ######## ######## ######## ###..### ######## ######## #######.',
 T='######### ######### ######### ...###... ...###... ...###... ...###... ...###... ...###... ...###... ...###...', P='#######. ######## ######## ###..### ###..### ######## ######## #######. ###..... ###..... ###.....',
 I='### ### ### ### ### ### ### ### ### ### ###', A='.######. ######## ######## ###..### ###..### ######## ######## ######## ###..### ###..### ###..###')
STAR = '......#...... ......#...... .....###..... .....###..... ############# .###########. ..#########.. ...#######... ...#######... ..#########.. ..####.####.. .###.....###.'.split()
VIOLET, PINK = (cs('e2a4ff d486ff c668ff b64cff a632f8 9624ec'), cs('5a1a9c 3c0e70')), (cs('ffb0d8 ff90c4 ff70b0 ff529e ff388e f42480'), cs('a0185c 6e0c40'))
def logo(im, x, y):
    """Faces over their walls: a white line along the top, a light one on the left, and a dark outline around it all."""
    px = {}; on = lambda rows, a, b: 0 <= b < len(rows) and 0 <= a < len(rows[0]) and rows[b][a] == '#'
    for n, ch in enumerate('CLUBT*PIA'):
        rows = STAR if ch == '*' else LOGO[ch].split(); cells = [(a, b) for b in range(len(rows)) for a in range(len(rows[0])) if on(rows, a, b)]
        ramp, wall = VIOLET if n < 4 else PINK; top = y - (ch == '*')
        for d in (1, 2) if ch == '*' else (1, 2, 3):
            for a, b in cells: px.setdefault((x + a, top + b + d), c('a8540f') if ch == '*' else wall[d == 3])
        for a, b in cells:
            if ch == '*':
                shade = not on(rows, a + 1, b) or a > 6 and not (on(rows, a + 1, b + 1) and on(rows, a, b + 1)); light = a <= 6 and not (on(rows, a - 1, b) and on(rows, a, b - 1))
                col = c('fff0a4' if light else 'f09a22' if shade else 'ffcc3c')
            else:
                col = ramp[b * 6 // 11]
                if not on(rows, a, b - 1) and (b < 2 or not on(rows, a, b - 2)): col = WHITE if b < 2 else mix(col, WHITE, .5)
                elif a == 0 and b < 10: col = mix(col, WHITE, .4)
            px[x + a, top + b] = col
        x += len(rows[0]) + 1
    p = im.load()
    for a, b in px:
        for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, 1)):
            if (a + i, b + j) not in px: p[a + i, b + j] = c('1a0c2c')
    for q, col in px.items(): p[q] = col

def window():
    im = blank(); L = W.Layer()
    L.rect(1, 1, 174, 164, WINDOW); L.rect(1, 1, 173, 2, WHITE); L.rect(1, 1, 2, 163, WHITE); L.rect(2, 163, 174, 164, SHADE); L.rect(173, 2, 174, 164, SHADE); L.px(174, 1, WINDOW); L.px(1, 164, WINDOW)
    W.put(im, L.ink(BLACK)); p = im.load()
    for x, y in ((0, 0), (1, 0), (0, 1), (175, 0), (174, 0), (175, 1), (0, 165), (0, 164), (1, 165), (175, 165), (174, 165), (175, 164)): p[x, y] = (0, 0, 0, 0)
    for x, y in ((1, 1), (174, 1), (1, 164), (174, 164)): p[x, y] = BLACK
    def tray(x0, y0, x1, y1):
        for y in range(y0 - 1, y1 + 2):
            for x in range(x0 - 1, x1 + 2):
                rim = x in (x0 - 1, x1 + 1) or y in (y0 - 1, y1 + 1); corner = x in (x0 - 1, x1 + 1) and y in (y0 - 1, y1 + 1)
                if not corner: p[x, y] = NAVY
    tray(7, 83, 168, 136); tray(7, 141, 168, 158); tray(7, 7, 24, 78)
    def slot(x, y):
        for b in range(16):
            for a in range(16):
                p[x + a, y + b] = CELL
        for a in range(-1, 17):                                       # dark above and left, bright below and right
            p[x + a, y - 1] = p[x - 1, y + a] = DEEP
        for a in range(0, 17): p[x + a, y + 16] = p[x + 16, y + a] = EDGE
        p[x + 16, y - 1] = p[x - 1, y + 16] = CELL
    for x, y in SLOTS[:-1]: slot(x, y)
    # the player: a dark night, so every skin stands out
    for y in range(7, 79):
        for x in range(25, 76): p[x, y] = DEEP
    sky(im, (26, 8, 74, 77), '2c1c6c 40288c 5c38b0 8450cc', 5, 22)
    for x in range(26, 75):
        for y in range(73, 78): p[x, y] = c('f0a0f4') if y == 73 else c('a850cc')
    # our world, where the crafting grid was
    for y in range(7, 79):
        for x in range(77, 170): p[x, y] = DEEP
    sky(im, (78, 8, 168, 25), '34207c 482ca0 6440c4', 3, 10); logo(im, 83, 10)
    sky(im, (78, 27, 168, 77), '34207c 5030a4 7844cc a85ce4 e084f0', 9, 18)
    q = blank()
    W.cloud(q, 92, 29, 0, W.DUSK); W.cloud(q, 128, 36, 1, W.DUSK)
    for x in range(78, 169):                                         # hills, like on the signs
        far, near = round(64 + 2.4 * math.sin(x / 9)), round(70 + 1.6 * math.sin(x / 13 + 2))
        for y in range(far, 78): q.putpixel((x, y), c('c878ff') if y == far else c('7a38c8'))
        for y in range(near, 78): q.putpixel((x, y), c('ff9cf0') if y == near else c('b440c4'))
    who(q, 'star', 143, 49); who(q, 'dj', 107, 62, people=CALM)
    for x in PLATES:                                                 # what the two link items stand on
        put(q, lambda L: (L.rect(x, 53, x + 15, 53, WHITE), L.rect(x, 54, x + 15, 54, c('b4a8e0'))))
    im.paste(q.crop((78, 27, 169, 78)), (78, 27), q.crop((78, 27, 169, 78)))
    for y in range(60, 79):                                          # the slot of the other hand stands in the corner
        for x in range(76, 95): p[x, y] = DEEP if y == 60 or x == 94 or x == 76 or y == 78 else NAVY
    slot(77, 62)
    for x in range(77, 94): p[x, 61] = NAVY
    return im.crop((0, 0, 176, 166))

BW, BH, STEP = 104, 31, 34
# lower case, 8 rows: two for the tall letters, five for the body, one below the line
LOWER = {'/': '...# ...# ..#. ..#. .#.. .#.. #... #...', 'a': '..... ..... .###. ....# .#### #...# .#### .....', 'c': '..... ..... .###. #...# #.... #...# .###. .....', 'd': '....# ....# .##.# #..## #...# #...# .#### .....',
         'e': '..... ..... .###. #...# ##### #.... .#### .....', 'f': '..## .#.. #### .#.. .#.. .#.. .#.. ....', 'i': '# . # # # # # .', 'k': '#... #... #..# #.#. ##.. #.#. #..# ....', 'l': '#. #. #. #. #. #. .# ..',
         'm': '..... ..... ##.#. #.#.# #.#.# #...# #...# .....', 'n': '..... ..... ####. #...# #...# #...# #...# .....', 'o': '..... ..... .###. #...# #...# #...# .###. .....', 'p': '..... ..... #.##. ##..# #...# ####. #.... #....',
         'r': '..... ..... #.##. ##..# #.... #.... #.... .....', 's': '..... ..... .#### #.... .###. ....# ####. .....', 't': '.#. .#. ### .#. .#. .#. ..# ...', 'v': '..... ..... #...# #...# #...# .#.#. ..#.. .....',
         'w': '..... ..... #...# #...# #.#.# #.#.# .#### .....', 'y': '..... ..... #...# #...# #...# .#### ....# ####.'}
def word(im, x, y, s, ramp):
    """Bright letters with a dark one of the same colour behind them, one pixel down and right, and a black line around both."""
    light, dark = cs(ramp); dots = []
    for ch in s.lower():
        rows = LOWER[ch].split(); dots += [(x + i, y + j) for j, r in enumerate(rows) for i, v in enumerate(r) if v == '#']; x += len(rows[0]) + 1
    L = W.Layer()
    for a, b in dots: L.px(a + 1, b + 1, mix(dark, c('30082c'), .55))
    for a, b in dots: L.px(a, b, light)
    W.put(im, L.ink(BLACK))
def word_width(s): return sum(len(LOWER[ch].split()[0]) + 1 for ch in s.lower())
def small(im, x, y, rows, pal): put(im, lambda L: L.rows(x, y, rows, {k: c(v) for k, v in pal.items()}))
# 11 x 11 at most, next to the word
ICONS = {
 '/SPAWN': (['.....r.....', '....rRr....', '...rRRRr...', '..rRRRRRr..', '.rRRRRRRRr.', '..wwwwwww..', '..wwkkwyw..', '..wwkkwyw..', '..wwkkwww..', '..vvkkvvv..'], dict(r='c42c4c', R='ff5c70', w='fff0d8', v='d8b89c', k='8a4a2c', y='ffd23c')),
 '/MARKET': (['.pwpwpwpwp.', 'ppwwppwwppp', 'ppwwppwwppp', '.p.w.p.w.p.', '.b.......b.', '.b..rr.g.b.', 'BBBBBBBBBBB', 'bbbbbbbbbbb', 'bbbbbbbbbbb', 'bb.......bb'], dict(p='f060a8', w='ffffff', b='a85a34', B='f0b070', r='ff5a5a', g='7ce078')),
 '/DISCORD': (['.wwwwwwwww.', 'wwwwwwwwwww', 'wwbbwbbwbbw', 'wwbbwbbwbbw', 'wwwwwwwwwww', '.vvvvvvvvv.', '...vv......', '...v.......'], dict(w='ffffff', v='b4b8f0', b='5f6bf5')),
 '/LINK': (['..bbbb.....', '.b....b....', 'bb...pppp..', 'b...pb..pp.', 'b...pb...p.', 'bb..pb..bp.', '.bbbpbbb.p.', '....pp..pp.', '.....pppp..'], dict(b='6cc8ff', p='ff8cd0')),
 '/COINS': (['...lllll...', '.llyyyyyoo.', '.lyyddyyyo.', 'lyyddddyyyo', 'lyydyyyyyyo', 'lyydyyyyyyo', 'lyyddddyyyo', '.lyyddyyyo.', '.lyyyyyyoo.', '...ooooo...'], dict(l='fff09a', y='ffc838', o='dd8f1e', d='8c4a14')),
 '/PROFILE': (['hhhhhhhhh', 'hHHHHhhhh', 'hhhhhhhhh', 'hffffffhf', 'fffffffff', 'fKffffKff', 'fKffffKff', 'fffffffff', 'ggggggggg'], dict(h='6c2410', H='a8441c', f='fcc4a0', g='d48a74', K='150a2c')),
 '/FRIEND': (['.rr...rr.', 'rRRr.rrrr', 'rRrrrrrrr', 'rrrrrrrrr', '.rrrrrrd.', '..rrrrd..', '...rrd...', '....d....'], dict(r='ff4c78', R='ffd0dc', d='c02450')),
 '/PARTY': (['....y....', '...yyy...', '....p....', '...ppb...', '...bpp...', '..ppbpp..', '..bppbp..', '.ppbpppb.', '.bpppbpp.', 'wwwwwwwww'], dict(y='ffd23c', p='e23cc0', b='5ce0ff', w='ffffff')),
 '/SERVERS': (['..gbbbb..', '.gggbbbb.', 'gggggbbgb', 'ggggbbbgg', 'bggbbbggg', 'bbgbbbbgg', 'bbbbggbbb', '.bbgggbb.', '..bbgbb..'], dict(b='3c9cf4', g='58d068')),
 '/SIT': (['r........', 'rr.......', 'rr.......', 'rr.......', 'rrrrrrrrr', 'rRRRRRRRR', 'rrrrrrrrr', 'b.......b', 'b.......b'], dict(r='c44c2c', R='ff9460', b='8a4a2c'))}
def scene(name, im, X):
    """The right part of a banner, X to X + 45; the ground is at the lower edge, 26."""
    if name == '/SPAWN': stick(im, part(W.island), X + 14, -1); who(im, 'climber', X + 2, 12)
    elif name == '/MARKET':
        who(im, 'party', X + 20, 13, people=CALM)
        put(im, lambda L: ([L.rect(x, 3, x + 5, 8 + (n % 2 == 0), (c('f4e4e4'), c('ec6cb0'))[n % 2]) for n, x in enumerate(range(X + 8, X + 44, 6))], L.rect(X + 8, 3, X + 43, 4, c('ffc4e4')), L.rect(X + 9, 24, X + 43, 27, c('98483a')), L.rect(X + 8, 23, X + 43, 23, c('f6b878'))))
    elif name == '/DISCORD': stick(im, I.link().crop((3, 0, 29, 27)), X + 17, 2)
    elif name == '/LINK': who(im, 'dj', X + 24, 12, people=CALM); put(im, lambda L: (L.rect(X + 8, 8, X + 16, 25, c('3c3560')), L.rect(X + 9, 10, X + 15, 21, c('5c68f0')), L.rows(X + 10, 13, ['w.w.w', '.....', 'www..'], dict(w=WHITE)), L.rect(X + 11, 23, X + 13, 23, c('a096f4'))))
    elif name == '/COINS': I.put(im, lambda L: L.rows(X + 20, 11, I.PIG, dict(P=c('ff9ccc'), p=c('e0609c'), d=c('983468'), r=c('e0609c'), R=c('ffc4e0'), n=c('983468'), c=c('ff6cac'), t=c('e0609c'), K=INK))); [I.coin(im, X + a, b) for a, b in ((9, 19), (15, 5), (28, 3), (38, 5))]
    elif name == '/PROFILE': who(im, 'astro', X + 15, 11, people=CALM); put(im, lambda L: (L.rect(X + 2, 8, X + 10, 20, c('e8ecff')), L.rect(X + 4, 10, X + 8, 11, c('4fb53c')), L.rect(X + 4, 13, X + 8, 13, c('8b9bb4')), L.rect(X + 4, 15, X + 7, 15, c('8b9bb4')), L.rect(X + 4, 17, X + 8, 17, c('8b9bb4'))))
    elif name == '/FRIEND': who(im, 'climber', X + 2, 12, people=CALM); who(im, 'dj', X + 18, 12, True, CALM)
    elif name == '/PARTY':
        who(im, 'froggy', X + 3, 13, people=CALM)
        put(im, lambda L: (L.rect(X + 23, 15, X + 38, 26, c('ffe0f0')), L.rect(X + 23, 15, X + 38, 17, c('ff84c8')), [L.rect(x, 18, x + 1, 19, c('ff84c8')) for x in range(X + 24, X + 38, 4)], L.rect(X + 23, 22, X + 38, 23, c('b484ff')), [(L.rect(x, 9, x + 1, 14, c('5ce0ff')), L.px(x, 7, c('ffd23c')), L.px(x + 1, 8, c('ff9430'))) for x in (X + 26, X + 31, X + 35)]))
    elif name == '/SERVERS':
        put(im, lambda L: L.ball(X + 7, 12, 6, 6, cs('b84c18 e87c2c ffac54 ffe0a0'))); put(im, lambda L: L.line(((X + 0, 15), (X + 14, 9)), c('ffe8c8'))); who(im, 'party', X + 16, 12, people=CALM)
    elif name == '/SIT':
        who(im, 'star', X + 20, 7); put(im, lambda L: (L.rect(X + 9, 22, X + 44, 24, c('d07c4a')), L.rect(X + 9, 22, X + 44, 22, c('f6b878')), L.rect(X + 12, 25, X + 14, 27, c('98483a')), L.rect(X + 38, 25, X + 40, 27, c('98483a'))))
LEFT = [('/SPAWN', 'ffd86c ffb030', '34187c 6428a8 b04cd8 f08ce8'), ('/MARKET', 'ffb0e0 ff6cc0', '5c1050 a02c80 e060a8 ffa8d0'), ('/DISCORD', 'c0c8ff 8c98ff', '20247c 3c44c0 6474f4 a0b0ff'),
        ('/LINK', '9ce4ff 5cc0ff', '0c3c6c 1468a8 28a0e0 80dcff'), ('/COINS', 'fff0a0 ffc838', '6c2c0c a8500c e88c1c ffc85c')]
RIGHT = [('/PROFILE', 'c4ff9c 7ce060', '0c4c34 1c7c44 40b858 98ec88'), ('/FRIEND', 'ffb0c4 ff6c90', '5c1040 a02050 e0486c ff94a0'), ('/PARTY', 'f0b8ff d480ff', '48085c 8018a0 c03cd4 f490f8'),
         ('/SERVERS', 'a4d8ff 64b0ff', '10184c 1c3484 3468c8 7cb8f4'), ('/SIT', 'ffd0a0 ff9c5c', '301454 6c2470 c04c78 ff9c70')]
def banner(name, text, ramp, right):
    """30 high: steel frame, dark plate, the scene at the outer end behind steps, the word and its icon. The right column is the mirror image."""
    im = blank(); w, h, f = BW, BH, 5; iw_, ih_ = w - 2 * f, h - 2 * f; p = im.load()
    for y in range(h):                                                # the frame: black, three of steel with the light from above, black
        for x in range(w):
            d = min(x, y, w - 1 - x, h - 1 - y)
            if d == 0 or d == 4: p[x, y] = BLACK
            elif d < 4:
                top, low = y == d, y == h - 1 - d
                p[x, y] = c('e4ecfc') if d == 1 and top else c('5c6890') if (d == 1 and low) or (d == 3 and top) else c('b4c0dc') if d == 3 and low else c('8c9cc4')
    for q in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)): p[q] = (0, 0, 0, 0)
    inner = blank(iw_, ih_); pi = inner.load(); s = blank(); sw = 45; X = 0 if right else iw_ - sw
    sky(s, (0, 0, w, 27), ramp, len(name), 26); scene(name, s, X); s = s.crop((0, 3, w, 27))
    for y in range(ih_):
        for x in range(iw_):
            d = (sw - 1 - x) if right else x - X                      # how far the scene reaches in: steps of 3 px
            k = (ih_ - 1 - y) // 4 * 3; pi[x, y] = s.getpixel((x, y)) if d >= k else BLACK if d == k - 1 else c('2c2840') if y == 0 else c('1e1b2c')
    b = blank(); b.paste(inner, (0, 0)); rows, pal = ICONS[name]; iw = len(rows[0]); ih = len(rows); tw = word_width(name); y = (ih_ - 8) // 2
    if right: small(b, iw_ - 3 - 11 + (11 - iw) // 2, (ih_ - ih) // 2, rows, pal); word(b, iw_ - 17 - tw, y, name, text)
    else: small(b, 3 + (11 - iw) // 2, (ih_ - ih) // 2, rows, pal); word(b, 17, y, name, text)
    im.paste(b.crop((0, 0, iw_, ih_)), (f, f))
    return im.crop((0, 0, w, h))
def column(names, right):
    im = blank(BW, STEP * 4 + BH)
    for n, q in enumerate(names): im.paste(banner(*q, right), (0, n * STEP))
    return im
# In default.json: \ueba4 goes back to the left column (6 px beside the window), \ueba5 on to the right one, \ueba6 and \ueba7 are the columns.
def links():
    """The two items that open a page, 16 x 16: our Discord robot and a small blue bird of our own."""
    d = blank(); put(d, lambda L: L.rows(1, 1, ROBOT, {k: c(v) for k, v in dict(w='ffffff', v='b4b8e0', b='8c98ff', B='5f6bf5', s='15152c', e='9ff3ff', p='f0418f', P='ff84bc', o='ff8cc8', d='3b43b8').items()}))
    t = blank(); put(t, lambda L: L.rows(1, 2, BIRD, {k: c(v) for k, v in dict(l='a8ecff', b='38b4ff', B='1c84dc', d='1058a8', w='ffffff', k='150a2c', o='ffb030').items()}))
    return d.crop((0, 0, 16, 16)), t.crop((0, 0, 16, 16))
ROBOT = ['...wwwwwwww...', '..wvvvvvvvvw..', '..wbbbbbbbbw..', '.vbbssssssbbv.', 'PPbssssssssbPP', 'PpbseesseesbpP', 'PpbseesseesbpP', 'PpbssssssssbpP', '.pbosseessobp.', '..BbssssssbB..', '..dBBBBBBBBd..', '....BbbbbB....', '...BBbbbbBB...', '...dddddddd...']
BIRD = ['.......lll....', '......lbbbl...', '.....lbwkbbl..', '.....bbkkbbooo', 'l....bbbbbboo.', 'll...bbbbbbb..', 'blllbbbbbbbb..', '.bblllbbbbwb..', '.bbbbllbbbwwb.', '..Bbbbbbbwwwb.', '..BBbbbbbwwB..', '...BBBBBBBB...', '.....o..o.....']
def main():
    for d in (GUI + 'container', GUI + 'sprites/recipe_book', IMG): os.makedirs(d, exist_ok=True)
    full = blank(256, 256); full.paste(window(), (0, 0)); full.save(GUI + 'container/inventory.png', optimize=True)
    column(LEFT, False).save(IMG + 'left.png', optimize=True); column(RIGHT, True).save(IMG + 'right.png', optimize=True)
    for n, im in zip(('discord', 'twitter'), links()):
        im.save(f'assets/clubtopia/textures/item/interface/link_{n}.png', optimize=True)
        json.dump(dict(parent='minecraft:item/generated', textures=dict(layer0=f'clubtopia:item/interface/link_{n}')), open(f'assets/clubtopia/models/item/interface/link_{n}.json', 'w'), indent=2)
        json.dump(dict(model=dict(type='minecraft:model', model=f'clubtopia:item/interface/link_{n}')), open(f'assets/clubtopia/items/link_{n}.json', 'w'), indent=2)
    for n in ('button', 'button_highlighted'): blank(20, 18).save(GUI + f'sprites/recipe_book/{n}.png')    # the recipe book button would lie on our picture
if __name__ == '__main__': main()
