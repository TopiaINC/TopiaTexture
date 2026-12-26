#!/usr/bin/env python3
"""Draws the five pictures of the game selector, 152 x 88 like before. Run from the pack root.

    python3 .github/tools/selector.py [folder]

Same colours per picture as always; the guests come from esc_people.py, the stall, crates and islands from shop_backdrop.py.
"""
import math, os, re, sys
from PIL import Image, ImageDraw
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import shop_backdrop as W, esc_people
c, cs, mix = W.c, W.cs, W.mix
PEOPLE = esc_people.people(); INK = c('150a2c'); BW, BH = 152, 88; WHITE = c('ffffff')
OUT = sys.argv[1] if len(sys.argv) > 1 else 'assets/minecraft/textures/clubtopia/images/selector'
FAT = {'A': '.#####. ####### ##...## ##...## ####### ####### ##...## ##...##', 'C': '.###### ####### ###.... ##..... ##..... ###.... ####### .######', 'E': '####### ####### ##..... ######. ######. ##..... ####### #######',
       'G': '.###### ####### ##..... ##.#### ##.#### ##...## ####### .#####.', 'I': '### ### ### ### ### ### ### ###', 'L': '##..... ##..... ##..... ##..... ##..... ##..... ####### #######',
       'M': '##...## ###.### ####### ####### ##.#.## ##...## ##...## ##...##', 'N': '##...## ###..## ####.## ####### ##.#### ##..### ##...## ##...##', 'O': '.#####. ####### ##...## ##...## ##...## ##...## ####### .#####.',
       'P': '######. ####### ##...## ##...## ####### ######. ##..... ##.....', 'R': '######. ####### ##...## ##...## ######. ####### ##..### ##...##', 'S': '.###### ####### ##..... ######. .###### .....## ####### ######.',
       'T': '####### ####### ..###.. ..###.. ..###.. ..###.. ..###.. ..###..', 'W': '##...## ##...## ##...## ##.#.## ####### ####### ###.### ##...##'}
def title(im, s, k, ramp, wall, depth=4, dy=0):
    """Fat letters, k px to a square, leaning a little like the logo, with their middle in the middle of the picture (dy lower)."""
    x, on = 0, set()
    for ch in s:
        rows = FAT[ch].split()
        for j, r in enumerate(rows):
            for i, v in enumerate(r):
                if v == '#': on |= {(x + i * k + a, j * k + b) for a in range(k) for b in range(k)}
        x += len(rows[0]) * k + max(2, k - 1)
    w, h = x - max(2, k - 1), 8 * k; on = {(a + (h - 1 - b) // 6 - h // 12, b) for a, b in on}; lo, hi = min(a for a, _ in on), max(a for a, _ in on) + 1; x0 = (BW - lo - hi) // 2; y = (BH - h - depth) // 2 + dy; L = W.Layer(); f, q = cs(ramp), cs(wall)
    for d in range(depth, 0, -1):
        for a, b in on: L.px(x0 + a, y + b + d, q[0 if d > depth / 2 else 1])
    for a, b in on:
        t = f[min(len(f) - 1, b * len(f) // h)]; no = lambda i, j: (a + i, b + j) not in on
        L.px(x0 + a, y + b, mix(t, WHITE, .75) if no(0, -1) else mix(t, WHITE, .3) if no(-1, 0) else mix(t, INK, .22) if no(0, 1) or no(1, 0) else t)
    L.ink(INK); e = L.im.copy(); L.ink(INK); W.put(im, L)
def sky(im, ramp, seed):
    p = im.load(); f = cs(ramp)
    for y in range(BH):
        for x in range(BW):
            v = y / 66 * (len(f) - 1); i = min(len(f) - 1, int(v)); p[x, y] = f[min(len(f) - 1, i + (v - i > .5 + (.25 if (x + y) % 2 else -.0)))]
    for n in range(26):
        x, y = int(W.h(seed, n, 1) * BW), int(W.h(seed, n, 2) * 56)
        if 14 < x < 138 and 18 < y < 66: continue                             # not between the letters
        p[x, y] = mix(p[x, y], WHITE, .75)
        if n < 6 and 2 < x < BW - 3 and y > 2:
            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)): p[x + a, y + b] = mix(p[x + a, y + b], WHITE, .6)
            p[x, y] = WHITE
def hills(im, base, a, l, ramp, t=0):
    f = cs(ramp); p = im.load()
    for x in range(BW):
        top = round(base + a * math.sin(x / l + t) + a * .4 * math.sin(x / l * 2.3 + t))
        for y in range(top, BH): p[x, y] = f[3] if y == top else f[2] if y < top + 3 else f[1] if y < top + 9 + (x // 6 % 2) else f[0]
def who(im, name, x, ground, flip=False, shade=True):
    """A guest whose middle is at x, standing on row ground."""
    q = PEOPLE[name]; q = q.transpose(Image.FLIP_LEFT_RIGHT) if flip else q; left = x - (25 if flip else 22)
    if shade:
        p = im.load()
        for i in range(-8, 9):
            for j in range(2 if abs(i) < 7 else 1):
                if 0 <= x + i < BW and ground + j < BH: p[x + i, ground + j] = mix(p[x + i, ground + j], INK, .5)
    t = Image.new('RGBA', im.size); t.paste(q, (left, ground - 37)); im.alpha_composite(t)
def part(fn, *a, crop=None):
    t = Image.new('RGBA', (W.W, W.H)); fn(t, *a); return t.crop(crop or t.getbbox())
def stick(im, q, x, y): t = Image.new('RGBA', im.size); t.paste(q, (x, y)); im.alpha_composite(t)
def coin(im, x, y): L = W.Layer(); L.rows(x, y, ['.lyy.', 'lyoyo', 'yyoyo', 'yyoyo', '.yoo.'], dict(l=c('fff09a'), y=c('ffc838'), o=c('dd8f1e'))); W.put(im, L.ink(INK))
def box(im, x, y, face, side, bow):
    """A present with a question mark, 17 x 15."""
    L = W.Layer(); a, b, d = c(face), c(side), c(bow); L.rect(x, y + 3, x + 16, y + 14, a); L.rect(x + 13, y + 3, x + 16, y + 14, b); L.rect(x - 1, y, x + 17, y + 3, mix(a, WHITE, .3)); L.rect(x + 14, y, x + 17, y + 3, a); L.rect(x, y + 4, x + 16, y + 4, b)
    L.rows(x + 4, y - 4, ['dd...dd', 'd.d.d.d', 'ddddddd', '..ddd..'], dict(d=d)); L.rows(x + 5, y + 6, ['.ww.', 'w..w', '..w.', '.w..', '....', '.w..'], dict(w=WHITE)); W.put(im, L.ink(INK))
def fence(im, x, y, w):
    L = W.Layer()
    for q in (x + 3, x + w - 6): L.rect(q, y, q + 2, y + 15, c('c0c4dc')); L.rect(q + 2, y, q + 2, y + 15, c('7c80a8'))
    for r in (2, 8):
        for i in range(w):
            for j in range(4): L.px(x + i, y + r + j, c('ffc838') if (i + j) // 5 % 2 else c('34284c'))
    for q in (x + 4, x + w - 5): L.rect(q - 1, y - 3, q + 1, y - 1, c('ff7a3c')); L.px(q - 1, y - 3, c('ffd0a0'))
    W.put(im, L.ink(INK))

def store(im):                                                       # the inside of a shop: awning on top, the counter with our goods below
    sky(im, '0a1c5c 0e2c84 1240ac 1c5cd0 3484e8', 3); L = W.Layer()
    for x in range(-2, BW + 2):
        n = (x + 2) // 13; a = cs('c23c8c ec6cb0 ffa0d0') if n % 2 else cs('c8b4c0 f4e4e4 ffffff'); e = 15 + (3 if 2 < (x + 2) % 13 < 10 else 2 if 0 < (x + 2) % 13 < 12 else 0)
        for y in range(e): L.px(x, y, a[2] if y < 3 else a[1] if y < 13 else a[0])
    W.put(im, L.ink(INK)); L = W.Layer(); L.rect(0, 80, BW, BH, c('98483a')); L.rect(0, 78, BW, 80, c('f6b878')); L.rect(0, 80, BW, 80, c('d07c4a'))
    for x in range(5, BW, 12): L.rect(x, 82, x, BH, c('5a2838'))
    for n, x in (('star', 32), ('bear', 50), ('octo', 90), ('bunny', 107)): W.spr(im, n, x, 78 - len(W.SPR[n][0]))
    stick(im, part(W.spr, 'frog', 40, 40), 68, 60); W.put(im, L.ink(INK)); who(im, 'party', 14, 87, shade=False); who(im, 'froggy', 139, 93, True, False)
    title(im, 'STORE', 3, 'fff6b0 ffe05c ffc030 ff9a28', '7a2c10 b8501c')
def spawn(im):
    sky(im, '1c1040 2c1868 442490 6434b8 9448d8', 8); W.cloud(im, 52, 9, 1, W.DUSK); stick(im, part(W.island), 2, 0); stick(im, part(W.hot_air, 60, 60, 11), 126, 0); hills(im, 79, 2, 21, '3c1c84 5428ac 7840d8 c090ff', 1)
    title(im, 'SPAWN', 3, 'ffffff f0dcff d8a8ff b878ff', '34107c 5c20b8')
    who(im, 'astro', 14, 86); who(im, 'climber', 50, 88); who(im, 'dj', 91, 88, True); who(im, 'star', 129, 86)
def canvas(im, x, y):
    """The big wall everyone paints on, 3 px to a square; the middle stays free for the name."""
    A = ['ppwwbbwwyyywwwwwwwwwwwwwwoowwwwwwrrwrrwww', 'pwwwwbbwwyywwggwwggwwwwoooowwwwwrRrrrrrww', 'wwwbbbwwwwwwwgGggGgwwwwwwwwwwwwwrrrrrrrww', 'wyywwwwwwwwwwgggggg.wwwwwwwwwwwwwrrrrrwwc'] + ['w' * 41] * 9 + ['vvwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwpp', 'vvvwwcccwwwyywwwwwbbbwwwwggwwwoowwwwvvwwp', 'wvwwccccccwwyyywwwwbbwwwgggwwooowwwvvvwww']
    col = dict(w='ece6ff', b='3c9cf4', y='ffd23c', r='ff4c78', R='ffc0d0', g='4cc85c', G='1c1438', p='ff8ae0', o='ff9430', v='9c50f0', c='34d8e0')
    L = W.Layer(); w, h = 41 * 3, len(A) * 3; L.rect(x + 20, y + h, x + 23, BH - 5, c('98483a')); L.rect(x + w - 24, y + h, x + w - 21, BH - 5, c('98483a')); L.rect(x - 2, y - 2, x + w + 1, y + h + 1, c('d07c4a')); L.rect(x - 2, y - 2, x + w + 1, y - 2, c('f6b878')); L.rect(x - 2, y + h + 1, x + w + 1, y + h + 1, c('98483a'))
    for j, r in enumerate(A):
        for i, ch in enumerate(r): L.rect(x + i * 3, y + j * 3, x + i * 3 + 2, y + j * 3 + 2, c(col.get(ch, 'ece6ff')))
    W.put(im, L.ink(INK))
def brush(im, x, y, col, flip=False):
    L = W.Layer(); L.rows(x, y, ['...pp', '..ppp', '..ppp', '..gg.', '.ww..', '.ww..', 'ww...', 'ww...'], dict(p=c(col), g=c('c0c4dc'), w=c('d07c4a')), flip); W.put(im, L.ink(INK))
def bucket(im, x, y, col):
    L = W.Layer(); L.rows(x, y, ['pppppppp', 'pppppppp', 'gpgggggd', 'gpggggdd', 'gggggggd', '.gggggd.', '.gggggd.'], dict(p=c(col), g=c('c0c4dc'), d=c('7c80a8'))); W.put(im, L.ink(INK))
def place(im):
    sky(im, '3c0454 5c0878 840ca0 ac18c4 d838dc', 12); hills(im, 77, 2, 19, '8c0ca4 b014c4 dc30e4 ff90fc', 2); canvas(im, 14, 20); title(im, 'PLACE', 3, 'ffffff c8f8ff 6ce4ff 2cb4f0', '14407c 1c6cb0')
    bucket(im, 46, 77, 'ff4c78'); bucket(im, 60, 79, 'ffd23c'); bucket(im, 88, 78, '4cc85c'); who(im, 'dj', 13, 86); brush(im, 23, 61, '34d8e0'); who(im, 'party', 134, 87, True); brush(im, 119, 72, 'ffd23c', True)
def soon(im, ramp, wall): title(im, 'COMING', 2, ramp, wall, 3, -11); title(im, 'SOON', 2, ramp, wall, 3, 11)
def soon1(im):                                                       # red: a stage with presents
    sky(im, '40041c 640828 900c3c b8144c e02c60', 21); p = im.load()
    for y in range(BH):
        for x in range(BW):
            if abs(x - 76) < 22 + y * .5: p[x, y] = mix(p[x, y], c('ffb0c8'), .2)
    hills(im, 78, 1.5, 23, '9c0c48 c41458 f03078 ffa0c4', 1); L = W.Layer()
    for x in range(BW):                                              # the curtain
        e = 9 + round(3 * abs(math.sin(x / 152 * math.pi * 4)))
        for y in range(e): L.px(x, y, c(('8c0c34', 'c01c4c', 'e8386c')[(x // 3) % 3]) if y < e - 2 else c('ffc838'))
    W.put(im, L.ink(INK)); soon(im, 'ffffff ffe4ee ffb4d0 ff84b4', '6c0834 a8145c')
    who(im, 'star', 14, 84); box(im, 47, 71, 'ffc838', 'dd8f1e', 'ff4c98'); box(im, 86, 71, '34d0e8', '1c84c0', 'ffe05c'); who(im, 'dj', 137, 84, True)
def soon2(im):                                                       # teal: still being built
    sky(im, '02302c 044c44 067060 0c9478 1cbc94', 30); hills(im, 78, 2, 20, '087c68 0ca084 18cca4 8cffdc'); L = W.Layer()
    for x in range(BW):                                              # a crane arm with a present on its hook
        for y in (3, 9): L.px(x, y, c('ffc838')); L.px(x, y + 1, c('dd8f1e'))
        if x % 12 < 6: L.px(x, 5 + x % 12 * 2 // 3, c('ffc838'))
        else: L.px(x, 5 + (11 - x % 12) * 2 // 3, c('ffc838'))
    L.rect(14, 11, 15, 25, c('c0c4dc')); W.put(im, L.ink(INK)); box(im, 6, 30, 'ff70b8', 'c83088', 'ffe05c')
    soon(im, 'ffffff e0fff4 a0ffdc 5cf0c0', '044c48 088070'); who(im, 'climber', 17, 84); stick(im, part(W.crate, 40, 40, 17, 14), 38, 72); fence(im, 74, 71, 38); who(im, 'astro', 134, 84, True)
CL = (1, W.ICE)
PICTURES = {'store': store, 'spawn': spawn, 'game1': place, 'game2': soon1, 'game3': soon2}
def main():
    os.makedirs(OUT, exist_ok=True)
    for n, fn in PICTURES.items():
        im = Image.new('RGBA', (W.W, W.H)); q = Image.new('RGBA', (BW, BH)); fn(im); q.paste(im.crop((0, 0, BW, BH))); q.save(f'{OUT}/{n}.png')
if __name__ == '__main__': main()
