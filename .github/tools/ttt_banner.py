#!/usr/bin/env python3
"""Draws the banner above the Tic Tac Toe boards: 192 x 64 in the middle of a 224 x 64 picture. Run from the pack root.

    python3 .github/tools/ttt_banner.py <file.png>

Same colours and guests as the shop banner and the game selector. Pink plays X, blue plays O, and pink has three in a row.
"""
import math, os, random, sys
from PIL import Image
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import selector as S
W, c, cs, mix, INK, WHITE = S.W, S.c, S.cs, S.mix, S.INK, S.WHITE; BW, BH = 192, 64
RED, BLUE, CREAM = cs('ffd0f0 ff9ce0 ff68c8 f040a8'), cs('d8fcff 98f0ff 50d4fc 28a8f0'), cs('ffffff fff6d8 ffe490 ffc848')
def name(im, y, k=2, depth=3):
    """TIC TAC TOE in fat letters, one colour to a word."""
    L, x = W.Layer(), 0; cells = {}
    for w, word in enumerate(('TIC', 'TAC', 'TOE')):
        for ch in word:
            rows = S.FAT[ch].split()
            for j, r in enumerate(rows):
                for i, v in enumerate(r):
                    if v == '#':
                        for a in range(k):
                            for b in range(k): cells[x + i * k + a, j * k + b] = w
            x += len(rows[0]) * k + 2
        x += 5
    x0 = (BW - (x - 7)) // 2; wall = (cs('a01c74 6c1054'), cs('b8641c 7c3c14'), cs('1c64b4 14407c')); h = 8 * k
    for d in range(depth, 0, -1):
        for (a, b), w in cells.items(): L.px(x0 + a, y + b + d, wall[w][d > 1])
    for (a, b), w in cells.items():
        t = (RED, CREAM, BLUE)[w][min(3, b * 4 // h)]; no = lambda i, j: (a + i, b + j) not in cells
        L.px(x0 + a, y + b, mix(t, WHITE, .8) if no(0, -1) else mix(t, WHITE, .35) if no(-1, 0) else mix(t, INK, .2) if no(0, 1) or no(1, 0) else t)
    L.ink(INK); L.ink(INK); W.put(im, L)
X_, O_ = ['##....##', '###..###', '.######.', '..####..', '..####..', '.######.', '###..###', '##....##'], ['.######.', '########', '###..###', '##....##', '##....##', '###..###', '########', '.######.']
def sign(L, x, y, rows, f, wall):
    on = {(i, j) for j, r in enumerate(rows) for i, v in enumerate(r) if v == '#'}
    for i, j in on: L.px(x + i, y + j + 1, wall)
    for i, j in on: L.px(x + i, y + j, f[0] if (i, j - 1) not in on else f[1] if j < 4 else f[2])
def tile(im, x, y, kind, lit=False):
    """One square of the board, 16 x 16, with a front edge of 3."""
    L = W.Layer(); q = cs('fff2a8 ffd040 e89820 8c4c14') if lit else cs('b8a4f4 6c4cc8 4c30a0 2c1a6c')
    L.rect(x, y + 16, x + 15, y + 18, q[3]); L.rect(x, y, x + 15, y + 15, q[1]); L.rect(x, y, x + 15, y, q[0]); L.rect(x, y, x, y + 15, q[0]); L.rect(x, y + 15, x + 15, y + 15, q[2]); L.rect(x + 15, y + 1, x + 15, y + 15, q[2])
    L.rect(x + 2, y + 2, x + 13, y + 13, c('401c70') if lit else c('38207c')); sign(L, x + 4, y + 3, X_ if kind == 'x' else O_, RED if kind == 'x' else BLUE, c('901868') if kind == 'x' else c('1858a8')); W.put(im, L.ink(INK))
def token(im, x, y, kind):
    """A big X or O, 16 x 16, to hang in the sky."""
    L = W.Layer(); rows = [''.join(v * 2 for v in r) for r in (X_ if kind == 'x' else O_) for _ in (0, 1)]; f = RED if kind == 'x' else BLUE; on = {(i, j) for j, r in enumerate(rows) for i, v in enumerate(r) if v == '#'}
    for d in (3, 2, 1):
        for i, j in on: L.px(x + i, y + j + d, c('901868') if kind == 'x' else c('1858a8'))
    for i, j in on: L.px(x + i, y + j, mix(f[0], WHITE, .5) if (i, j - 1) not in on else f[min(3, j // 4)])
    W.put(im, L.ink(INK))
def banner():
    S.BW, S.BH = BW, BH; im = Image.new('RGBA', (W.W, W.H), INK); L = W.Layer(); cuts = []
    for b, x in enumerate((10, 22, 34, 48, 62, 76, 92, 108, 124, 138, 152, 166, 180)):
        r = random.Random(410 + b); k0, k1 = x + 6 + r.randint(-2, 2), x - 6 + r.randint(-2, 2); cuts.append([k0 + (k1 - k0) * y / BH for y in range(BH)])
    for y in range(BH):
        for x in range(BW): L.px(BW - 1 - x, y, W.SKY[sum(x > q[y] for q in cuts)])                 # pink side left, blue side right
    p = L.p; r = random.Random(9)
    for _ in range(40): x, y = r.randrange(6, BW - 6), r.randrange(6, 44); L.px(x, y, mix(p[x, y], c('f4e6ff'), r.choice((.3, .5, .85))))
    W.put(im, L); W.cloud(im, 6, 27, 1, W.ROSE); W.cloud(im, 142, 26, 1, W.ICE, True)
    W.bank(im, [(0, 46), (30, 43), (62, 46), (96, 48)], cs('7414a4 a41cb8 d43acc ff86e4'), 3); W.bank(im, [(96, 48), (128, 45), (160, 43), (191, 46)], cs('0c55a4 1484cc 2cb4e4 9cf4ff'), 3)
    W.bank(im, [(0, 56), (40, 55), (96, 56), (150, 55)], W.SEA, 3)
    for n in range(24):                                                                                 # the shine behind the winning row
        a = math.pi * (1 + (n + .5) / 24); q = im.load()
        if n % 2:
            for d in range(10, 46):
                for w in range(-(d // 14), d // 14 + 1):
                    x, y = round(96 + d * math.cos(a) * 1.5 - w * math.sin(a)), round(54 + d * math.sin(a) + w * math.cos(a))
                    if 3 < x < BW - 4 and 4 < y < 56: q[x, y] = mix(q[x, y], c('ffe490'), .10)
    name(im, 9)
    for x, k in ((51, 'o'), (125, 'o')): tile(im, x, 40, k)
    for x in (69, 88, 107): tile(im, x, 37, 'x', True)
    for n, x, flip in (('party', 18, False), ('dj', 37, False), ('climber', 154, True), ('froggy', 173, True)):
        S.who(im, n, x, 58, flip)
    L = W.Layer(); r = random.Random(3)
    for _ in range(22):                                                                                 # confetti
        x, y = r.randrange(46, 146), r.randrange(31, 36); L.rect(x, y, x + r.randint(0, 1), y, c(r.choice(('ffe070', 'ff70d0', '60e0ff', '90f090', 'ffffff'))))
    W.put(im, L)
    p = im.load(); f = cs('241c3c 3c3260 241c3c')
    for y in range(BH):
        for x in range(BW):
            d = min(x, y, BW - 1 - x, BH - 1 - y); up = d == y or d == x
            if d < 6: p[x, y] = INK if d in (0, 5) else c('3a2e64') if d == 1 else c('2a2048') if d == 2 else c('ffe878' if up else 'ffc030') if d == 3 else c('ffb028' if up else 'd87c1c')
    out = Image.new('RGBA', (224, BH)); out.paste(im.crop((0, 0, BW, BH)), (16, 0)); return out
if __name__ == '__main__': banner().save(sys.argv[1], optimize=True)
