#!/usr/bin/env python3
"""Draws the pictures of the framed chat messages. Run from the pack root.

    python3 .github/tools/chat_icons.py [folder]

notifications.png is 5 x 5 cells of 40 x 40 with the picture on 4-35; announce_frame.png goes around it, 40 x 40 too. The font shows both 40 high, so one
pixel here is one pixel in the chat. Column 35 must stay filled: it sets the width of the character, and with it where the text starts.
The guests come from esc_people.py. Cells without a message of their own show the star.
"""
import os, sys
from PIL import Image
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shop_backdrop as W, esc_people
c, cs, mix = W.c, W.cs, W.mix
INK, WHITE, N = c('150a2c'), c('ffffff'), 32
PEOPLE = esc_people.people()
CALM = esc_people.people({n: 'down' for n in PEOPLE if n != 'star'})                     # no arm in front of a neighbour's face
def sky(ramp, stars=()):
    im = Image.new('RGBA', (W.W, W.H)); p = im.load(); f = cs(ramp)
    for y in range(N):
        for x in range(N):
            v = y / N * len(f); i = int(v); p[x, y] = f[min(len(f) - 1, i + (v - i > .7 and (x + y) % 2))]
    for x, y in stars: p[x, y] = mix(p[x, y], WHITE, .75)
    return im
def put(im, fn, ink=True):
    L = W.Layer(); fn(L); W.put(im, L.ink(INK) if ink else L)
def who(im, name, x, y, flip=False, people=PEOPLE):
    """x, y: where the upper left corner of the face lands. The face is at 16, 12 in the 48 x 48 field."""
    q = people[name]; q = q.transpose(Image.FLIP_LEFT_RIGHT) if flip else q; t = Image.new('RGBA', im.size)
    dx, dy = x - (18 if flip else 16), y - 12; t.paste(q.crop((max(0, -dx), max(0, -dy), 48, 48)), (max(0, dx), max(0, dy))); im.alpha_composite(t)
def ground(im, y, top, face):
    p = im.load()
    for x in range(N):
        for j in range(y, N): p[x, j] = c(top) if j == y else c(face)
GOLD = dict(l=c('fff09a'), y=c('ffc838'), o=c('dd8f1e'), d=c('8c4a14'))
COIN = ['...llllll...', '..lyyyyyyo..', '.lyyyddyyyo.', 'lyyyddddyyyo', 'lyyddyyddyyo', 'lyyddyyyyyyo', 'lyyddyyyyyyo', 'lyyddyyddyyo', 'lyyyddddyyyo', '.lyyyddyyyo.', '..lyyyyyyo..', '...oooooo...']
SMALL = ['.lyy.', 'lyoyo', 'yyoyo', 'yyoyo', '.yoo.']
def coin(im, x, y, rows=SMALL): put(im, lambda L: L.rows(x, y, rows, GOLD))
def bubble(im, x, y, w, h, tail):
    """A speech bubble; tail is the column its point hangs from."""
    def draw(L):
        L.rect(x + 1, y, x + w - 2, y + h - 1, WHITE); L.rect(x, y + 1, x + w - 1, y + h - 2, WHITE); L.rect(x + 1, y + h - 1, x + w - 2, y + h - 1, c('c4c8f4'))
        L.rows(tail, y + h, ['www', 'ww.', 'w..'], dict(w=c('c4c8f4')))
    put(im, draw)

def welcome():                                                       # the star with the balloon, in front of the evening sky
    im = sky('24104c 3c1878 6428a8 9c3cd0 dc64dc', ((3, 4), (9, 2), (2, 11), (14, 6))); who(im, 'star', 5, 11); return im
def link():                                                          # our Discord robot with its headset, the same one as on the website
    im = sky('140c48 28187c 4c2cb4 8050e0 c090ff', ((3, 5), (9, 9), (5, 14), (28, 14)))
    col = dict(b=c('5f6bf5'), B=c('8c98ff'), d=c('3b43b8'), s=c('15152c'), S=c('2c2c58'), e=c('9ff3ff'), o=c('ff8cc8'), w=c('ffffff'), v=c('b4b8e0'), p=c('f0418f'), P=c('ff84bc'), q=c('a82060'), g=c('ffc83c'), G=c('d98a1e'))
    put(im, lambda L: (L.rect(9, 28, 22, 31, col['b']), L.rect(9, 28, 22, 28, col['d']), L.rect(5, 29, 7, 31, col['b']), L.rect(24, 29, 26, 31, col['b']), L.rows(14, 29, ['.gg.', 'gggg', '.gg.'], col)))
    put(im, lambda L: (L.rect(15, 8, 16, 10, col['d']), L.rows(12, 1, ['...gg...', '...gg...', 'gggggggg', '.ggggGG.', '..gggG..', '.ggGGgG.', '.gG..GG.'], col)))
    put(im, lambda L: (L.rect(6, 10, 25, 11, col['w']), L.rect(6, 12, 25, 12, col['v']), L.rect(5, 11, 6, 16, col['v']), L.rect(25, 11, 26, 16, col['v'])))
    put(im, lambda L: L.rows(7, 13, ['.BBBBBBBBBBBBBBBB.', 'BbbbbbbbbbbbbbbbbB', 'bbssssssssssssssbb', 'bsSSSSSSSSSSSSSSsb', 'bssssssssssssss' + 'ssb', 'bssseesssssseesssb', 'bssseesssssseesssb', 'bssseesssssseesssb', 'bsssssssssssss' + 'sssb', 'bssosssessesssossb', 'bsssssseeeessssssb', 'bbssssssssssssssbb', 'dbbbbbbbbbbbbbbbbd', '.dddddddddddddddd.'], col))
    cup = ['.PP.', 'PwwP', 'PwwP', 'pwwp', 'pwwp', 'pppp', '.qq.']
    put(im, lambda L: (L.rows(3, 16, cup, col), L.rows(25, 16, cup, col)))
    put(im, lambda L: (L.rect(4, 24, 4, 26, col['v']), L.rect(5, 26, 8, 26, col['v']), L.rect(9, 25, 11, 27, col['p']), L.px(9, 25, col['P'])))
    return im
def earn():                                                          # two players side by side, coins raining on them
    im = sky('0c3c50 0c6470 109488 30c898 90f0a8'); who(im, 'climber', 1, 17, people=CALM); who(im, 'dj', 17, 17, True, CALM)
    for x, y in ((3, 2), (13, 5), (24, 1)): coin(im, x, y)
    return im
PIG = ['....PP.......PP......', '...PppP.....PppP.....', '...PppPPPPPPPppP.....', '...PpPPPPPPPPPpPP....', '..PPPPPPPPPPPPPPPPP..', '.PPPPPPPPPPPPPPPPPPP.', '.PPKPPPPPPKPPPPPPPPPt', '.PPKPPPPPPKPPPPPPPPPt', '.cPPrrrrrrPPcPPPPPPt.', '.cPrRRRRRRrPcPPPPPPP.', '.PPrRnRRnRrPPPPPPPPP.', '.PPrRnRRnRrPPPPPPPPp.', '.pPPrrrrrrPPPPPPPPPp.', '..pPPPPPPPPPPPPPPPp..', '..ppppppppppppppppp..', '...ppp..ppp..ppp.....', '...ddd..ddd..ddd.....']
def balance():                                                       # a piggy bank, our coin on its way in
    im = sky('10205c 183c94 2468c8 48a0ec a0dcff', ((3, 4), (28, 6), (4, 12), (25, 12)))
    coin(im, 11, 1, COIN)
    put(im, lambda L: L.rows(5, 13, PIG, dict(P=c('ff9ccc'), p=c('e0609c'), d=c('983468'), r=c('e0609c'), R=c('ffc4e0'), n=c('983468'), c=c('ff6cac'), t=c('e0609c'), K=INK)))
    return im
HEART = ['.rr.rr.', 'rwrrrrr', 'rrrrrrd', '.rrrrd.', '..rrd..', '...d...']
def heart(im, x, y): put(im, lambda L: L.rows(x, y, HEART, dict(r=c('ff4c78'), w=c('ffd0dc'), d=c('c02450'))))
def friend():                                                        # two friends and a heart
    im = sky('5c1050 901c70 c83490 f060a8 ffa0c4', ((3, 3), (27, 4), (6, 9))); who(im, 'astro', 1, 17, people=CALM); who(im, 'party', 17, 17, True, CALM); heart(im, 13, 3); return im
def discord():                                                       # someone with a headset is talking
    im = sky('20247c 3038a8 444cd0 5c68f0 7c8cff', ((2, 4), (5, 12))); who(im, 'dj', 3, 17); bubble(im, 13, 2, 17, 9, 16)
    put(im, lambda L: [L.rect(x, 5, x + 1, 6, c('5c68f0')) for x in (16, 20, 24)] and None, False); return im
def trade():                                                         # a present one way, a coin the other way
    im = sky('0c1c5c 143c94 1c68c8 38a0ec 90dcff')
    put(im, lambda L: L.rows(2, 3, ['.......gg...', '.......ggg..', 'gggggggGggg.', 'GGGGGGGGGGGG', 'dddddddGGGd.', '.......GGd..', '.......dd...'], dict(g=c('a8f0a0'), G=c('58cc60'), d=c('2c9450'))))
    put(im, lambda L: L.rows(18, 22, ['.......gg...', '.......ggg..', 'gggggggGggg.', 'GGGGGGGGGGGG', 'dddddddGGGd.', '.......GGd..', '.......dd...'], dict(g=c('ffe08c'), G=c('ffb030'), d=c('c86c14')), True))
    coin(im, 18, 4, COIN)
    def present(L):
        L.rect(3, 19, 13, 28, c('ff70b8')); L.rect(11, 19, 13, 28, c('d83c90')); L.rect(2, 16, 14, 19, c('ffa8d8')); L.rect(2, 19, 14, 19, c('d83c90')); L.rect(7, 16, 9, 28, c('ffe05c')); L.rows(5, 13, ['yy...yy', 'y.y.y.y', '.yyyyy.'], dict(y=c('ffe05c')))
    put(im, present); return im
def party():                                                         # the guest of honour below a string of flags
    im = sky('48085c 740c8c a81cb8 dc48d8 ff94ec', ((3, 13), (28, 14), (26, 20))); who(im, 'froggy', 9, 16)
    def flags(L):
        for x in range(N): L.px(x, 1, c('f4e8ff'))
        for n, x in enumerate(range(1, 30, 6)): L.rows(x, 2, ['ccccc', '.ccc.', '..c..'], dict(c=c(('ffd23c', '34d8e0', 'ff4c78', '7ce078', 'ff9430')[n])))
    put(im, flags); return im
def duel():                                                          # the board of Tic Tac Toe
    im = sky('082c5c 0c4c90 1078c0 28a8e8 80dcff'); X, O, line = c('ff9cd8'), c('5ce0ff'), c('7c5ce8')
    put(im, lambda L: (L.rect(3, 3, 28, 28, c('241858')), L.rect(3, 3, 28, 3, c('9c80ff')), L.rect(3, 3, 3, 28, c('7c5ce8')), [(L.rect(a, 5, a, 27, line), L.rect(5, a, 27, a, line)) for a in (11, 20)]))
    x, o = ['x...x', 'xx.xx', '.xxx.', 'xx.xx', 'x...x'], ['.ooo.', 'o...o', 'o...o', 'o...o', '.ooo.']
    put(im, lambda L: [L.rows((5, 13, 22)[i], (5, 13, 22)[j], r, dict(x=X, o=O)) for i, j, r in ((0, 0, x), (1, 0, o), (1, 1, x), (0, 2, o), (2, 2, x), (2, 0, o))] and None, False); return im
STAR = ['...........ll...........', '..........lyyo..........', '..........lyyo..........', '.........lyyyyo.........', '.........lyyyyo.........', '........lyyyyyyo........', '........lyyyyyyo........', 'llllllllyyyyyyyyoooooooo', 'lyyyyyyyyyyyyyyyyyyyyyyo', '.lyyyyyyyyyyyyyyyyyyyyo.', '..lyyyyyKyyyyyyKyyyyyo..', '...lyyyyKyyyyyyKyyyyo...', '....lyyyKyyyyyyKyyyo....',
        '.....lyppyKyyKyppyo.....', '.....lyyyyyKKyyyyyo.....', '....lyyyyyyyyyyyyyyo....', '....lyyyyyyyyyyyyyyo....', '...lyyyyyyyyyyyyyyyyo...', '...lyyyyyyyooyyyyyyyo...', '..lyyyyyyoo..ooyyyyyyo..', '..lyyyyoo......ooyyyyo..', '.lyyyoo..........ooyyyo.', '.oooo..............oooo.']
def star():                                                          # for cells nothing uses yet
    im = sky('24104c 3c1878 6428a8 9c3cd0 dc64dc', ((3, 4), (28, 6), (16, 28), (6, 9)))
    put(im, lambda L: L.rows(4, 5, STAR, dict(l=c('fff09a'), y=c('ffc838'), o=c('dd8f1e'), p=c('ff8c70'), K=INK))); return im
CELLS = [welcome, link, earn, balance, friend, discord, trade, party, duel]                # the number in sendNotification and in broadcasts.messages

def main():
    out = sys.argv[1] if len(sys.argv) > 1 else 'assets/minecraft/textures/clubtopia/images/notifications'; os.makedirs(out, exist_ok=True)
    sheet = Image.new('RGBA', (200, 200))
    for n in range(25):
        im = (CELLS[n] if n < len(CELLS) else star)().crop((0, 0, N, N))
        for x, y in ((0, 0), (1, 0), (0, 1)):                             # room for the corners of the frame
            for a in (x, N - 1 - x):
                for b in (y, N - 1 - y): im.putpixel((a, b), (0, 0, 0, 0))
        sheet.paste(im, (n % 5 * 40 + 4, n // 5 * 40 + 4))
    sheet.save(out + '/notifications.png', optimize=True)
if __name__ == '__main__': main()
