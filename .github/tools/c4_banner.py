#!/usr/bin/env python3
"""Draws the banner above the Connect Four boards: 216 x 64 in the middle of a 248 x 64 picture. Run from the pack root.

    python3 .github/tools/c4_banner.py <file.png>

The sister of ttt_banner.py: the same sky, letters, guests and golden frame. The pieces are those of blocks.py (c4_*), and red
has four in a row.
"""
import math, random, sys
import ttt_banner as T
from PIL import Image
S, W, c, cs, mix, INK, WHITE = T.S, T.W, T.c, T.cs, T.mix, T.INK, T.WHITE; BW, BH = 216, 64; MID = BW // 2
S.FAT['F'] = '####### ####### ##..... ######. ######. ##..... ##..... ##.....'; S.FAT['U'] = '##...## ##...## ##...## ##...## ##...## ##...## ####### .#####.'
RED, GOLD = cs('ffd8dc ffa4ac ff6478 f0405e'), cs('ffffff fff6d0 ffe484 ffc42e')
def name(im, y, k=2, depth=3):
    L, x = W.Layer(), 0; cells = {}
    for w, word in enumerate(('CONNECT', 'FOUR')):
        for ch in word:
            rows = S.FAT[ch].split()
            for j, r in enumerate(rows):
                for i, v in enumerate(r):
                    if v == '#':
                        for a in range(k):
                            for b in range(k): cells[x + i * k + a, j * k + b] = w
            x += len(rows[0]) * k + 2
        x += 5
    x0 = (BW - (x - 7)) // 2; wall = (cs('a0203c 6c1030'), cs('b8641c 7c3c14')); h = 8 * k
    for d in range(depth, 0, -1):
        for (a, b), w in cells.items(): L.px(x0 + a, y + b + d, wall[w][d > 1])
    for (a, b), w in cells.items():
        t = (RED, GOLD)[w][min(3, b * 4 // h)]; no = lambda i, j: (a + i, b + j) not in cells
        L.px(x0 + a, y + b, mix(t, WHITE, .8) if no(0, -1) else mix(t, WHITE, .35) if no(-1, 0) else mix(t, INK, .2) if no(0, 1) or no(1, 0) else t)
    L.ink(INK); L.ink(INK); W.put(im, L)
def piece(im, x, y, kind, lit=False):
    """One hole of the board with its piece, 16 x 16, with a front edge of 3 like the squares of Tic Tac Toe."""
    L = W.Layer(); q = cs('fff2a8 ffd040 e89820 8c4c14') if lit else cs('b8a4f4 6c4cc8 4c30a0 2c1a6c'); f = cs('ff9aa8 f0405e c8284c 8a1540') if kind == 'r' else cs('fff1a0 ffc42e ea9a1c a85a10')
    L.rect(x, y + 16, x + 15, y + 18, q[3]); L.rect(x, y, x + 15, y + 15, q[1]); L.rect(x, y, x + 15, y, q[0]); L.rect(x, y, x, y + 15, q[0]); L.rect(x, y + 15, x + 15, y + 15, q[2]); L.rect(x + 15, y + 1, x + 15, y + 15, q[2])
    star = ['...##...', '...##...', '########', '.######.', '..####..', '.##..##.']
    for j in range(16):
        for i in range(16):
            a, b = i - 7.5, j - 7.5; d = math.hypot(a, b)
            if d < 6.9: L.px(x + i, y + j, INK if d > 5.9 else (f[0] if a + b < -4 else f[3] if a + b > 4 else f[1]) if d > 4.6 else f[2])
    for j, r in enumerate(star):
        for i, v in enumerate(r):
            if v == '#': L.px(x + 4 + i, y + 5 + j, f[0])
    W.put(im, L.ink(INK))
def banner():
    S.BW, S.BH = BW, BH; W.W = max(W.W, BW + 36); im = Image.new('RGBA', (W.W, W.H), INK); L = W.Layer(); cuts = []
    for b, x in enumerate((10, 24, 38, 54, 70, 86, 103, 121, 138, 154, 170, 187, 203)):
        r = random.Random(410 + b); k0, k1 = x + 6 + r.randint(-2, 2), x - 6 + r.randint(-2, 2); cuts.append([k0 + (k1 - k0) * y / BH for y in range(BH)])
    for y in range(BH):
        for x in range(BW): L.px(BW - 1 - x, y, W.SKY[sum(x > q[y] for q in cuts)])
    p = L.p; r = random.Random(9)
    for _ in range(46): x, y = r.randrange(6, BW - 6), r.randrange(6, 44); L.px(x, y, mix(p[x, y], c('f4e6ff'), r.choice((.3, .5, .85))))
    W.put(im, L); W.cloud(im, 6, 27, 1, W.ROSE); W.cloud(im, BW - 50, 26, 1, W.ICE, True)
    W.bank(im, [(0, 46), (34, 43), (70, 46), (MID, 48)], cs('7414a4 a41cb8 d43acc ff86e4'), 3); W.bank(im, [(MID, 48), (144, 45), (180, 43), (BW - 1, 46)], cs('0c55a4 1484cc 2cb4e4 9cf4ff'), 3)
    W.bank(im, [(0, 56), (45, 55), (MID, 56), (169, 55), (BW - 1, 56)], W.SEA, 3)
    for n in range(24):                                                     # the shine behind the winning row
        a = math.pi * (1 + (n + .5) / 24); q = im.load()
        if n % 2:
            for d in range(10, 46):
                for w in range(-(d // 14), d // 14 + 1):
                    x, y = round(MID + d * math.cos(a) * 1.5 - w * math.sin(a)), round(54 + d * math.sin(a) + w * math.cos(a))
                    if 3 < x < BW - 4 and 4 < y < 56: q[x, y] = mix(q[x, y], c('ffe490'), .10)
    name(im, 9)
    for x in (MID - 55, MID + 39): piece(im, x, 40, 'y')
    for n in range(4): piece(im, MID - 36 + 18 * n, 37, 'r', True)
    for n, x, flip in (('party', 18, False), ('dj', 38, False), ('climber', BW - 39, True), ('froggy', BW - 19, True)): S.who(im, n, x, 58, flip)
    L = W.Layer(); r = random.Random(3)
    for _ in range(24): x, y = r.randrange(50, BW - 50), r.randrange(31, 36); L.rect(x, y, x + r.randint(0, 1), y, c(r.choice(('ffe070', 'ff70d0', '60e0ff', '90f090', 'ffffff'))))
    W.put(im, L); p = im.load()
    for y in range(BH):
        for x in range(BW):
            d = min(x, y, BW - 1 - x, BH - 1 - y); up = d == y or d == x
            if d < 6: p[x, y] = INK if d in (0, 5) else c('3a2e64') if d == 1 else c('2a2048') if d == 2 else c('ffe878' if up else 'ffc030') if d == 3 else c('ffb028' if up else 'd87c1c')
    out = Image.new('RGBA', (248, BH)); out.paste(im.crop((0, 0, BW, BH)), (16, 0)); return out
if __name__ == '__main__': banner().save(sys.argv[1], optimize=True)
