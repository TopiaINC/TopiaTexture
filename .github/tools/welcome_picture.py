#!/usr/bin/env python3
"""The banner on the wall behind the entrance, in the style of the shop banner: 5 x 4 blocks, 160 x 128, the four
corners (32 x 16) are cut out because half blocks sit there. It is a letter of the font, so the game shows it at full brightness.

    python3 .github/tools/welcome_picture.py [file.png]
"""
import math, random, sys
from PIL import Image
import selector as S
W, c, cs, mix, INK, WHITE = S.W, S.c, S.cs, S.mix, S.INK, S.WHITE
BW, BH = S.BW, S.BH = 160, 128; BY = 29
def ball(im):
    L = W.Layer(); r = 18
    for y in range(-r, r + 1):
        for x in range(-r, r + 1):
            if x * x + y * y <= r * r + 4:
                j = (y + r) // 4; half = max(1, math.sqrt(max(1, r * r - (j * 4 + 2 - r) ** 2))); t = math.asin(max(-1, min(1, x / (half + 1)))) / math.pi * 10; i = math.floor(t)
                t2 = math.asin(max(-1, min(1, (x + 1) / (half + 1)))) / math.pi * 10; v = .66 - .3 * (x + y) / r + .55 * (W.h(5, i + 20, j + 20) - .5); q = cs('6a34b8 9450e0 c890ff f0d0ff ffffff')[max(0, min(4, int(v * 5)))]
                L.px(80 + x, BY + y, mix(q, c('4c1c90'), .6) if (y + r) % 4 == 3 or math.floor(t2) != i else q)
    L.rect(79, 0, 80, BY - r, c('8c78c0')); W.put(im, L.ink(INK))
    p = im.load()
    for x, y, k in ((71, 20, 3), (90, 35, 2)):
        for d in range(-k, k + 1): p[x + d, y] = WHITE; p[x, y + d] = WHITE
def sky(im):
    """Large hard bands from mint over navy and violet to pink, like the shop banner."""
    L = W.Layer(); cuts = []
    for b, x in enumerate((9, 19, 28, 37, 46, 55, 68, 84, 97, 109, 121, 132, 145)):
        rnd = random.Random(170 + b); kn = [x + 7 + rnd.randint(-2, 2)] + [x + rnd.randint(-4, 4) for _ in range(2)] + [x - 5]; at = (0, 24, 48, 72, BH); row = []
        for (y0, y1), k0, k1 in zip(zip(at, at[1:]), kn, kn[1:] + [x - 6]): row += [k0 + (k1 - k0) * (y - y0) / (y1 - y0) for y in range(y0, y1)]
        cuts.append(row)
    for y in range(BH):
        for x in range(BW): L.px(x, y, W.SKY[sum(x > r[y] for r in cuts)])
    p = L.p; rnd = random.Random(8)
    for _ in range(60): x, y = rnd.randrange(4, BW - 4), rnd.randrange(4, 74); L.px(x, y, mix(p[x, y], c('f4e6ff'), rnd.choice((.3, .5, .85))))
    for x, y in ((50, 9), (105, 8), (120, 25), (29, 60), (131, 62), (60, 28), (98, 63), (70, 66)):
        o = p[x, y]; L.dots(WHITE, (x, y)); L.dots(mix(o, WHITE, .6), (x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))
    W.put(im, L)
    L = W.Layer(); tail = cs('3c2a9c 5a48d0 8c86f4 d8e4ff')
    for i in range(20):
        for j in range(-1, 2 - i // 8): L.px(37 + i, 52 - i // 2 + j, tail[max(0, 3 - i // 5 - (j != 0))])
    L.rows(33, 50, ['.www.', 'wwwwb', 'wwwbb', 'wwbbb', '.bbb.'], dict(w=WHITE, b=c('a4ecff'))); W.put(im, L)
    L = W.Layer(); L.ball(107, 24, 5.4, 5.4, cs('3a1f9c 5a48e0 86a0ff d0f0ff')); W.put(im, L.ink())
    for a in ((30, 20, 1, W.ICE), (98, 6, 1, W.DUSK, True), (118, 56, 0, W.ROSE, True), (44, 58, 1, W.DUSK), (84, 50, 0, W.LILAC, True)): W.cloud(im, *a)
def inside(x, y): return 0 <= x < BW and 0 <= y < BH and (16 <= y < BH - 16 or 32 <= x < BW - 32)
def frame(im):
    p = im.load(); a, b = c('6a7a9e'), c('3e4968')
    for y in range(BH):
        for x in range(BW):
            if not inside(x, y): p[x, y] = (0, 0, 0, 0); continue
            for d in range(1, 4):
                if not all(inside(x + i, y + j) for i in (-d, 0, d) for j in (-d, 0, d)): p[x, y] = (a, b, INK)[d - 1]; break
def club(im):
    """The club: a violet house with a big lit door, a striped awning and a neon star."""
    W.house(im, 9, 71, 25, 30, 15, W.ORANGE, W.PLUM, 3); L = W.Layer()
    L.rect(16, 84, 27, 101, W.WOOD[2]); L.rect(18, 86, 25, 101, W.GLOW[2]); L.rect(18, 86, 21, 93, W.GLOW[3]); L.rect(22, 86, 22, 101, W.WOOD[1]); W.put(im, L.ink())
    W.awning(im, 11, 32, 76, 81, 2, 5, W.PINK, W.CREAM); L = W.Layer(); L.rows(18, 64, ['...y...', '..yyy..', 'yyyyyyy', '.yyyyy.', '.yy.yy.'], dict(y=W.GOLD[2])); W.put(im, L.ink()); W.pane(im, 39, 82, 4, 5)
def draw():
    im = Image.new('RGBA', (W.W, W.H), INK); sky(im); ball(im); W.hot_air(im, 17, 31, 9); q = S.part(W.island); S.stick(im, q, 124, 22)
    W.bank(im, [(0, 74), (10, 70), (36, 73), (52, 78), (64, 82)], cs('0c55a4 1484cc 2cb4e4 9cf4ff'), 4)
    W.bank(im, [(48, 81), (58, 76), (74, 73), (92, 75), (106, 79)], cs('4c1490 6c1ca8 8c2cc0 c050e0'), 4)
    W.bank(im, [(100, 80), (110, 75), (126, 71), (142, 67)], cs('7414a4 a41cb8 d43acc ff86e4'), 4)
    W.bank(im, [(40, 92), (52, 88), (78, 86), (104, 89), (120, 92)], cs('e04cbc ff78c8 ffa4d4 ffdcec'), 3)
    W.lighthouse(im, 147, 69, 104); W.house(im, 107, 78, 13, 18, 11, W.RED, W.MINT, 1); W.pane(im, 111, 80, 5, 6)
    W.leaves(im, [(4, 92, 6), (3, 83, 5), (8, 99, 5)], W.AUTUMN, 4); club(im)
    W.bank(im, [(0, 100), (22, 98), (50, 96), (84, 95), (112, 97), (138, 99)], W.SEA, 3)
    W.bank(im, [(0, 107), (20, 105), (46, 103), (76, 102), (102, 104), (128, 106), (146, 108)], W.CYAN, 3); W.bank(im, [(0, 116), (30, 113), (58, 111), (88, 110), (112, 112), (136, 115)], W.SEA, 4); W.bank(im, [(0, 124), (40, 122), (70, 120), (100, 121), (120, 123)], W.CYAN, 3)
    W.flow(im, ((38, 108, 7), (70, 106, 6), (112, 109, 7), (60, 117, 8), (112, 119, 6)))
    for x, y, r, ramp in ((59, 58, 5, W.RED), (68, 66, 5, W.GOLD), (110, 58, 5, W.TEAL)): W.balloon(im, x, y, r, ramp, 7, 1)
    for n, x, g, fl in (('dj', 63, 106, False), ('star', 96, 106, True), ('astro', 128, 107, True), ('party', 50, 119, False), ('climber', 80, 121, False), ('froggy', 110, 120, True)): W.shade(im, x - 7, x + 5, g); S.who(im, n, x, g, fl, False)
    q = Image.new('RGBA', (BW, BH)); q.paste(im.crop((0, 0, BW, BH))); frame(q); return q
def main(): draw().save(sys.argv[1] if len(sys.argv) > 1 else 'assets/minecraft/textures/clubtopia/images/signs/welcome.png', optimize=True)
if __name__ == '__main__': main()
