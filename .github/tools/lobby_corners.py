#!/usr/bin/env python3
"""Draws the two pictures for the wood corners beside the glass tower in the lobby, 8 x 2 blocks with 32 px to a block. Run from the pack root.

    python3 .github/tools/lobby_corners.py [file.png]

One sheet of four letters of the font, 128 x 64 each: the party left and right of the corner, then the outside. The game shows them at full brightness.

Each picture bends round the corner of the wall in its middle (4 + 4 blocks), so nothing stands on the bend.
"""
import math, os, random, sys
from PIL import Image
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import esc_people as E, selector as S, ttt_banner as T
W, c, cs, mix, INK, WHITE = S.W, S.c, S.cs, S.mix, S.INK, S.WHITE; BW, BH = 256, 64
# three more guests
def crown(L): L.rows(16, 6, ['y...y....y..y', 'yy.yyy..yyy.y', 'yyyyyyyyyyyyy', 'yRyyyByyyRyyo', 'ooooooooooooo'], dict(y=c('ffd444'), o=c('dd8f1e'), R=c('ff4c78'), B=c('34b8f0')))
def wizard(L): L.rows(13, 1, ['..........bb.....', '........bbbB.....', '.......bbbB......', '......bbybbB.....', '......bbbbbB.....', '.....bbbbybBB....', '.....byybbbbB....', '....bbbbbbbbBB...', '....yyyyyyyyyy...', 'BbbbbbbbbbbbbbbbB', '.BBBBBBBBBBBBBBB.'], dict(b=c('7c4cf0'), B=c('5428b4'), y=c('ffd860')))
def beanie(L): L.rows(15, 7, ['......www......', '......wwv......', '..rrrrrrrrrrr..', '.rRRRrrrrrrrrr.', 'rrRRrrrrrrrrrrq', 'wwwwwwwwwwwwwwv'], dict(w=c('ffffff'), v=c('b8c4e8'), r=c('f04868'), R=c('ff90a4'), q=c('b02c50')))
def add(n, head, hair, skin, coat, sleeve, leg, shoe, front, life):
    E.WHO[n] = dict(head=head, hair=hair, skin=skin, body=(E.JACKET, dict(zip('nmMwkt', coat.split()))), sleeve=sleeve, leg=leg, shoe=shoe, near=((16, 25), (13, 27)), far=((27, 25), (30, 27)), legs=E.STAND, front=front); E.LIFE[n] = life
add('king', E.FRINGE, '7c4c14 b87820 f0b040 ffe08c', 'light', '7c1c3c d03458 ff7088 fff6e0 24184c 443080', '8c1c44 d03458 ff7088', '24184c 443080 6048a8', 'b06014 f0a024 ffd860', crown, ('cheer', 'laugh'))
add('mage', E.SIDE, '9ca4d0 c4ccec e8ecff ffffff', 'tan', '2c1870 5030b8 8060f0 ffd860 1c1048 34207c', '2c1870 5030b8 8060f0', '1c1048 34207c 5030b8', '14102c 2c2850 50488c', wizard, ('point', 'grin'))
add('winter', E.SPIKES, '3c1c14 6c3420 a05430 d08850', 'brown', '0c5470 1890b0 48d0e4 ffffff 28204c 483c80', '0c5470 1890b0 48d0e4', '28204c 483c80 6858a8', 'b83040 f05060 ff9890', beanie, ('wave', 'smile'))
ISLAND, HOT = S.part(W.island), S.part(W.hot_air, 60, 60, 11)
W.W, W.H = BW, BH

def who(im, name, x, ground=59, flip=False, pose=None):
    keep = S.PEOPLE.get(name); S.PEOPLE[name] = E.people({name: pose or E.LIFE[name][0]})[name]; S.who(im, name, x, ground, flip)
    if keep: S.PEOPLE[name] = keep
def draw(im, fn, ink=True): L = W.Layer(); fn(L); W.put(im, L.ink(INK) if ink else L)
def sky(lo, hi, seed):
    """Diagonal bands of the shop picture's night sky, from colour lo to colour hi."""
    im = Image.new('RGBA', (BW, BH), INK); p = im.load(); n = abs(hi - lo) + 1; d = 1 if hi > lo else -1; r = random.Random(seed); cuts = []
    for b in range(1, n): x = BW * b / n; k = [x + 12 - i * 8 + r.randint(-5, 5) for i in range(5)]; cuts.append(k)
    for y in range(BH):
        for x in range(BW): p[x, y] = W.SKY[lo + d * sum(x > k[min(4, y // 13)] for k in cuts)]
    for _ in range(70): x, y = r.randrange(6, BW - 6), r.randrange(6, 46); p[x, y] = mix(p[x, y], c('f4e6ff'), r.choice((.3, .5, .85)))
    for _ in range(8):
        x, y = r.randrange(8, BW - 8), r.randrange(8, 34); o = p[x, y]; p[x, y] = WHITE
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)): p[x + a, y + b] = mix(o, WHITE, .6)
    return im
def beam(im, x0, y0, x1, y1, w, col, a=.22):
    p = im.load(); col = c(col)
    for y in range(min(y0, y1), max(y0, y1)):
        t = (y - y0) / (y1 - y0); m = x0 + (x1 - x0) * t; q = 1 + w * t
        for x in range(round(m - q), round(m + q) + 1):
            if 0 <= x < BW and 0 <= y < BH: p[x, y] = mix(p[x, y], col, a)
def lights(im, x0, x1, y, sag=5, step=9):
    """A string of coloured bulbs."""
    L = W.Layer(); at = lambda x: round(y + sag * (1 - ((x - x0) / (x1 - x0) * 2 - 1) ** 2))
    for x in range(x0, x1 + 1): L.px(x, at(x), INK)
    for n, x in enumerate(range(x0 + 5, x1 - 3, step)): L.rect(x, at(x) + 1, x + 1, at(x) + 3, c(('ffd84c', 'ff6cc8', '50dcfc', '8cf07c')[n % 4])); L.px(x, at(x) + 1, WHITE)
    W.put(im, L)
def floor(im, x0, x1, y, a, b, lit):
    """A dance floor of tiles."""
    L = W.Layer()
    for yy in range(y, BH):
        for x in range(x0, x1):
            k = ((x - x0) // 12, (yy - y) // 5); e = (x - x0) % 12 == 0 or (yy - y) % 5 == 0; f = W.h(k[0], k[1], 77)
            q = c(lit[int(f * 40) % len(lit)]) if f > .55 else c(a if sum(k) % 2 else b); L.px(x, yy, mix(q, WHITE, .35) if e else q)
    L.rect(x0, y - 1, x1 - 1, y - 1, c('ffb8f4')); W.put(im, L)
def speaker(L, x, y, w=19, h=30):
    L.rect(x, y, x + w - 1, y + h - 1, c('3c2c74')); L.rect(x, y, x + w - 1, y, c('8c74d8')); L.rect(x, y, x, y + h - 1, c('6450b0')); L.rect(x + w - 1, y + 1, x + w - 1, y + h - 1, c('241a4c'))
    for cy, r in ((y + 7, 4), (y + 20, 7)): L.ball(x + w / 2 - .5, cy, r, r, cs('d83cb0 ff70d0 ff9ce0 ffd0f4')); L.ball(x + w / 2 - .5, cy, r - 2, r - 2, cs('150a2c 241a4c 3c2c74 5444a0')); L.rect(x + w // 2 - 1, cy - 1, x + w // 2, cy, c('50dcfc'))
def sofa(im, x, y, w, ramp):
    q = cs(ramp)
    def f(L):
        L.rect(x, y, x + w - 1, y + 12, q[1]); L.rect(x, y, x + w - 1, y + 1, q[3]); L.rect(x + 3, y + 10, x + w - 4, y + 16, q[2]); L.rect(x + 3, y + 10, x + w - 4, y + 10, q[3]); L.rect(x + 3, y + 17, x + w - 4, y + 18, q[0])
        for i in range(x + w // 3, x + w - 5, w // 3): L.rect(i, y + 2, i, y + 16, q[0])
        for i in (x - 3, x + w - 3): L.rect(i, y + 6, i + 5, y + 18, q[2]); L.rect(i, y + 6, i + 5, y + 6, q[3]); L.rect(i + 5, y + 7, i + 5, y + 18, q[0])
    draw(im, f)
def lamp(im, x, y0, y1):
    W.glow(im, x, y0 + 4, [(13, .14), (9, .24), (6, .36)], c('ffc85a'))
    draw(im, lambda L: (L.rect(x, y0 + 8, x + 1, y1, c('8c74d8')), L.rect(x - 2, y1 - 1, x + 3, y1, c('6450b0')), L.rect(x - 3, y0, x + 4, y0 + 7, c('ffc85a')), L.rect(x - 1, y0 + 1, x + 2, y0 + 6, c('ffeb9c')), L.rect(x - 4, y0 - 1, x + 5, y0, c('8c74d8'))))
def frame(im):
    p = im.load()
    for y in range(BH):
        for x in range(BW):
            d = min(x, y, BW - 1 - x, BH - 1 - y)
            if d < 4: p[x, y] = INK if d in (0, 3) else c('b8a4f4') if d == 1 else c('6c4cc8')
    return im
def city(im, y, seed, ramp, lit, lo=14, hi=30, x0=0, x1=BW, dens=.6):
    """A row of towers with lit windows, standing on row y."""
    r = random.Random(seed); q = cs(ramp); L = W.Layer(); x = x0
    while x < x1:
        w = r.choice((11, 13, 15, 17)); h = r.randint(lo, hi); t = y - h; e = min(x + w - 1, x1 - 1)
        if e - x < 9: break
        L.rect(x, t, e, y, q[1]); L.rect(x, t, e, t, q[3]); L.rect(x, t, x, y, q[2]); L.rect(e - 1, t + 1, e, y, q[0])
        k = r.randrange(4)
        if k == 0: L.rect(x + w // 2, t - 6, x + w // 2, t - 1, q[2]); L.px(x + w // 2, t - 7, c('ff5a8c'))
        elif k == 1: L.rect(x + 2, t - 3, e - 3, t - 1, q[1]); L.rect(x + 2, t - 3, e - 3, t - 3, q[3])
        elif k == 2:
            for i in range(1, w // 2): L.rect(x + i, t - i, e - i, t - i, q[2 if i % 2 else 1])
        for yy in range(t + 3, y - 2, 5):
            for xx in range(x + 2, e - 3, 4):
                on = r.random() < dens; L.rect(xx, yy, xx + 1, yy + 2, c(r.choice(lit)) if on else q[0])
        x += w
    W.put(im, L)
def planet(im, x, y, r, rows, ring=None):
    L = W.Layer(); W.stripes(L, x, y, r, [cs(k) for k in rows], .3); W.put(im, L.ink(INK))
    if ring:
        L = W.Layer(); q = cs(ring)
        for i in range(-r - 9, r + 10):
            j = round(-i * .28); back = abs(i) < r - 1
            if not back: L.rect(x + i, y + j, x + i, y + j + 1, q[1]); L.px(x + i, y + j, q[2])
            else: L.px(x + i, y + j + 3, q[2]); L.px(x + i, y + j + 4, q[1])
        W.put(im, L)
def fireworks(im, x, y, r, col):
    p = im.load(); col = c(col)
    for k in range(12):
        a = math.pi * k / 6
        for d in range(2, r + 1, 2): i, j = round(x + d * math.cos(a)), round(y + d * math.sin(a)); p[i, j] = mix(col, WHITE, .7 if d > r - 2 else .15)
    p[x, y] = WHITE
def tree(im, x, y, rr, ramp=None): draw(im, lambda L: (L.rect(x - 1, y, x + 1, 57, c('98483a')), L.rect(x - 1, y, x - 1, 57, c('d07c4a')))); W.leaves(im, [(x, y - 6, rr), (x - rr + 3, y - 1, rr - 3), (x + rr - 3, y - 1, rr - 3)], ramp or W.LEAF, x)
def party():
    im = sky(13, 4, 21); planet(im, 219, 17, 11, ('7a1f58 c4483c ff8a3c ffc470', '8a3050 e07a4c ffc06c fff0b0', '6a1650 a83048 e85a48 ff9870', '8a3050 e07a4c ffc06c fff0b0'), '7a5ae0 a994ff e2d4ff')
    fireworks(im, 24, 13, 8, 'ffe070'); fireworks(im, 112, 14, 7, '60e0ff'); fireworks(im, 146, 12, 6, 'ff70d0')
    W.cloud(im, 160, 6, 1, W.DUSK); W.cloud(im, -8, 21, 1, W.ROSE); W.cloud(im, 96, 20, 1, W.ROSE, True)
    city(im, 50, 3, '7c1c98 a030b8 c44cd4 f08cf4', ('ffc0f0', 'ffe490'), 16, 30, 0, 128, .45); city(im, 50, 9, '1c1c74 2c34a0 4458cc 84a0f4', ('8ce8ff', 'ffe490'), 14, 28, 128, BW, .45)
    city(im, 54, 14, '3c0c60 5c1c88 7c30ac b060dc', ('ffe070', 'ff9ce0', '8ce8ff'), 10, 20, 0, 128, .7); city(im, 54, 26, '10104c 1c1c70 2c3498 5068d0', ('ffe070', 'ff9ce0', '8ce8ff'), 9, 17, 128, BW, .7)
    # the stage
    def truss(L):
        L.rect(26, 7, 102, 8, c('8c74d8')); L.rect(26, 12, 102, 13, c('6450b0'))
        for x in range(26, 102, 6): L.line(((x, 9), (x + 3, 11)), c('b8a4f4')); L.line(((x + 3, 11), (x + 5, 9)), c('b8a4f4'))
        for x in (26, 100): L.rect(x, 7, x + 2, 56, c('8c74d8')); L.rect(x + 2, 9, x + 2, 56, c('4c3890'))
    for x0, x1, k in ((38, 22, 'ff9ce0'), (52, 58, '8ce8ff'), (76, 70, 'ffe490'), (90, 106, '8ce8ff')): beam(im, x0, 16, x1, 54, 12, k, .25)
    L = W.Layer()
    for n, x in enumerate(range(31, 98, 5)):
        t = 10 + int(W.h(n, 5) * 14) + 5 * (abs(n - 6) < 4)
        for y in range(48 - t, 48): L.rect(x, y, x + 3, y, c(('ffe070', 'ff8cd8', 'd05cf4', '7c5cf8', '38b8f4')[min(4, (y - 48 + t) // 5)]) if y % 3 else INK)
    W.put(im, L); draw(im, truss)
    for x, k in ((38, 'ff70d0'), (52, '50dcfc'), (76, 'ffd84c'), (90, '50dcfc')): draw(im, lambda L: (L.rect(x - 2, 14, x + 2, 16, c('3c2c74')), L.rect(x - 1, 17, x + 1, 17, c(k))))
    floor(im, 4, 128, 51, '7a1f9c', '541880', ('ff70d0', '50dcfc', 'ffd84c', 'a45cf0'))
    draw(im, lambda L: (speaker(L, 32, 27, 15, 29), speaker(L, 82, 27, 15, 29))); W.spr(im, 'cat', 35, 9); W.spr(im, 'octo', 85, 19)
    who(im, 'dj', 64, 47, pose='cheer')
    def booth(L):
        L.rect(46, 43, 83, 58, c('5428ac')); L.rect(44, 40, 85, 43, c('d8b8ff')); L.rect(44, 43, 85, 43, c('8c50e4')); L.rect(46, 57, 83, 58, c('30127a'))
        for x in (50, 78): L.ball(x, 40, 5, 2, cs('150a2c 241c3c 3c3260 5c5090')); L.px(x, 40, c('ff70d0'))
        for n, x in enumerate(range(49, 81, 4)): t = 2 + int(W.h(n, 9) * 8); L.rect(x, 55 - t, x + 2, 55, c(('ff70d0', '50dcfc', 'ffd84c')[n % 3]))
    draw(im, booth); who(im, 'party', 18); who(im, 'froggy', 114, 60)
    # the street with the stall
    draw(im, lambda L: L.box(128, 52, BW, BH, W.bricks(cs('1c1c74 2c3ca4 4058c8 6c8cf0'), 10, 4, 3)) or L.rect(128, 52, BW, 52, c('84a8ff')))
    draw(im, lambda L: (L.rect(164, 20, 212, 46, c('2c1a6c')), L.rect(165, 20, 166, 46, c('98483a')), L.rect(210, 20, 211, 46, c('98483a')))); draw(im, lambda L: (L.rect(168, 32, 208, 33, c('d07c4a'))))
    for n, x in (('wizard', 170), ('crown', 182), ('star', 195)): W.spr(im, n, x, 32 - len(W.SPR[n][0]))
    W.awning(im, 160, 216, 12, 19, 4, 7, W.PINK, W.CREAM); draw(im, lambda L: (L.box(162, 47, 214, 58, W.planks(W.WOOD, 8, 4)), L.rect(160, 45, 216, 47, c('f6b878')), L.rect(160, 47, 216, 47, c('98483a'))))
    for n, x in (('bear', 165), ('jar', 178), ('bunny', 191), ('coon', 202)): W.spr(im, n, x, 45 - len(W.SPR[n][0]))
    lights(im, 130, 162, 22, 4, 7); lights(im, 214, 251, 25, 4, 7); lamp(im, 222, 32, 58); who(im, 'astro', 146, 60); who(im, 'king', 240, 60, True)
    r = random.Random(3)
    for _ in range(46): x, y = r.randrange(6, 126), r.randrange(5, 44); im.putpixel((x, y), c(r.choice(('ffe070', 'ff70d0', '60e0ff', 'ffffff'))))
    return frame(im)
def outside():
    im = sky(9, 0, 33); r = random.Random(5); planet(im, 26, 17, 11, ('14407c 1c84c0 34b8f0 a4ecf8', '1c2c84 3c5cd8 74a0ff d8e8ff', '14407c 28a0d8 5cdcff d4ffff'), 'c83088 ff70b8 ffd0f0')
    stick = S.stick; W.cloud(im, 48, 7, 1, W.DUSK); W.cloud(im, 92, 20, 1, W.LILAC); W.cloud(im, 214, 6, 0, W.ICE, True); W.cloud(im, 128, 15, 1, W.ICE)
    city(im, 52, 31, '30127a 4c24a0 6c40c8 a880f4', ('ffe490', 'ff9ce0'), 14, 27, 0, 128, .5)
    W.bank(im, [(96, 44), (112, 38), (132, 33), (150, 37), (170, 31), (190, 36), (214, 32), (236, 37), (256, 40)], cs('0c4c94 1470b8 209cd8 7ce4ff'), 6)
    W.bank(im, [(0, 47), (22, 44), (46, 46), (78, 43), (104, 45), (128, 42), (156, 45), (188, 41), (222, 44), (256, 47)], cs('0c4478 0c6c8c 14949c 5ce0c8'), 5)
    for x, y, ro, wa in HOUSES: W.house(im, x, y, 9, 8, 7, ro, wa, x)
    W.lighthouse(im, 146, 26, 47)
    W.bank(im, [(0, 54), (50, 53), (128, 54)], cs('3c1c84 5428ac 7840d8 c090ff'), 3); W.bank(im, [(128, 53), (180, 52), (256, 53)], W.LEAF, 3)
    p = im.load(); q = cs('30127a 3c1c84 5428ac 7840d8')
    draw(im, lambda L: (L.rect(44, 54, 84, 57, c('8488b0')), L.rect(44, 54, 84, 54, c('e4e8f8')), L.rect(40, 58, 88, 60, c('5c6090'))))
    def gantry(L):
        for x in (82, 88): L.rect(x, 12, x + 1, 54, c('f08428'))
        for y in range(12, 54, 6): L.rect(82, y, 89, y, c('ffc05c')); L.line(((83, y + 1), (88, y + 5)), c('a84818'))
        L.rect(73, 24, 82, 25, c('ffc05c'))
    draw(im, gantry)
    def rocket(L):
        X = 63
        for y in range(7, 49):
            k = min(9, 1 + (y - 7) * 8 // 11)
            for x in range(X - k, X + k + 1): u = (x - X) / k; L.px(x, y, c('ff5a8c' if u < .4 else 'c83068') if y < 17 else c('ffffff') if u < -.5 else c('e4e8f8') if u < .3 else c('a8acd0') if u < .75 else c('7478a4'))
        L.rect(X - 9, 41, X + 9, 43, c('f08428')); L.rect(X - 9, 41, X + 9, 41, c('ffc05c'))
        L.poly(((X - 10, 35), (X - 17, 44), (X - 17, 52), (X - 10, 48)), c('ff5a8c')); L.poly(((X + 10, 35), (X + 17, 44), (X + 17, 52), (X + 10, 48)), c('c83068')); L.rect(X - 5, 49, X + 5, 52, c('5c6090'))
        L.ball(X, 28, 5.5, 5.5, cs('5c6090 8488b0 a8acd0 ffffff')); L.ball(X, 28, 3.6, 3.6, cs('1c84c0 34b8f0 8ce8ff ffffff'))
    draw(im, rocket); W.spr(im, 'coon', 11, 48); who(im, 'astro', 31, 60); who(im, 'star', 111, 60, True); S.stick(im, S.part(W.crate, 40, 40, 11, 9), 92, 50)
    # the campfire
    stick(im, HOT, 172, 4); tree(im, 247, 30, 12); tree(im, 139, 43, 6)
    def tent(L):
        for y in range(28, 60):
            k = (y - 28) * 17 // 31 + 1
            for x in range(232 - k, 232 + k + 1): a = abs(x - 232); L.px(x, y, c('150a2c') if a < (y - 37) * 7 // 22 else c('ffc53a') if a == k else c('ff8a3c') if x < 232 else c('d8602c'))
        L.rect(232, 24, 232, 28, c('98483a')); L.poly(((233, 23), (239, 25), (233, 27)), c('ff5a8c'))
    draw(im, tent); W.glow(im, 185, 51, [(30, .10), (22, .16), (15, .26)], c('ffb850'))
    def fire(L):
        L.rows(177, 40, ['.......r.........', '......rr..r......', '.....rrr..rr.....', '..r..rrrr.rr..r..', '..rr.roorrrr.rr..', '..rrroooorrrrrr..', '.rrrooooooorrrr..', '.rroooyyooooorrr.', '.rrooyyyyoyoorrr.', '.rrooyyyyyyyorrr.', '..rooyyWWyyyorr..', '..rroyWWWWyyorr..', '...rooWWWWyorr...', '....rrooooorr....'], dict(r=c('f0482c'), o=c('ff9430'), y=c('ffd84c'), W=c('fff6d0')))
        L.poly(((174, 54), (194, 58), (194, 60), (174, 56)), c('98483a')); L.poly(((196, 54), (176, 58), (176, 60), (196, 56)), c('d07c4a'))
    draw(im, fire); who(im, 'winter', 159, 60, pose='cheer'); who(im, 'climber', 210, 60, True, 'wave'); W.spr(im, 'hog', 229, 43, True)
    for _ in range(8): x, y = r.randrange(175, 196), r.randrange(28, 39); im.putpixel((x, y), c('ffc85a'))
    return frame(im)
HOUSES = [(6, 34, W.ORANGE, W.VIOLET), (96, 33, W.TEAL, W.PINK), (116, 31, W.ORANGE, W.BLUE), (160, 33, W.RED, W.CREAM), (202, 31, W.PLUM, W.MINT), (222, 33, W.ORANGE, W.PINK)]
def main():
    o = Image.new('RGBA', (BW, 2 * BH)); o.paste(party(), (0, 0)); o.paste(outside(), (0, BH))
    o.save(sys.argv[1] if len(sys.argv) > 1 else 'assets/minecraft/textures/clubtopia/images/signs/lobby_corners.png', optimize=True)
if __name__ == '__main__': main()
