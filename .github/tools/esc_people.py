"""The guests on the ESC menu: small players with a cube head, all drawn here. Everyone is drawn looking to the right in a 48 x 48 field:
head at 16-29 / 12-23, body at 18-26 / 24-30, feet down to row 36. people() gives name: (picture, left, top) of the cut out figure in that field."""
import os, sys
from PIL import Image
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shop_backdrop as W
c, cs, mix = W.c, W.cs, W.mix
INKY = c('150a2c')
SKIN = {'light': cs('a05a54 d48a74 fcc4a0'), 'tan': cs('8a4a44 bc7458 e8a27c'), 'brown': cs('4c242c 7c4034 a8644a'), 'gold': cs('b8641a f0a024 ffd444')}
FRINGE = ['SSSShHHHHHhhhh', 'SSSShhHHHHhhhh', 'SSSShhhhhhhhhh', 'SSSShhhhhhhhhh', 'sSSShhhfhhhhfh', 'sSSshhffhhffff', 'ssddhfffffffff', '.dddfKffffffKf', '.dddfKffffffKf', '..ddffffffffff', '..ddfpffffffpf', '...ggggggggggg']
SIDE   = ['SSSShhhHHHHhhh', 'SSSShhHHHHhhhh', 'SSSShhhhhhhhhh', 'SSSShhhhhhhhhf', 'sSSShhhhhhffff', 'sSSShhhhffffff', 'sSSshhffffffff', 'sSddhKffffffKf', 'sSddfKffffffKf', 'ssddffffffffff', 'ss.dfpffffffpf', 's..ggggggggggg']
HOODED = ['.' * 14] * 2 + ['...' + r + '..' for r in ('hhhhhhhhh', 'hHHhhhhhh', 'hhhfhhhfh', 'hffffffff', 'ffKffffKf', 'ffKffffKf', 'fpffffffp', 'fffffffff')] + ['.' * 14] * 2
SPIKES = ['..S.HH..H..h..', '.SSSHHhHHhhhh.', 'SSSShHHhhhhhhh', 'SSSShhhhhhhhhh', 'sSSShhfhhfhhfh', 'sSSsfhffhffhff', 'ssddffffffffff', '.dddfKffffffKf', '.dddfKffffffKf', '..ddffffffffff', '..ddfpffffffpf', '...ggggggggggg']
def limb(L, pts, w, ramp, end, at):
    path, cells = [], {}
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        n = max(abs(bx - ax), abs(by - ay)); path += [(round(ax + (bx - ax) * i / n), round(ay + (by - ay) * i / n)) for i in range(n)]
    path.append(pts[-1])
    for i, (x, y) in enumerate(path):
        for a in range(w):
            for b in range(w): cells[x + a, y + b] = end if i >= len(path) * at else ramp
    for (x, y), q in cells.items(): L.px(x, y, q[2 if (x, y - 1) not in cells else 0 if (x, y + 1) not in cells else 1])
# Arms: straight pieces, 3 thick, with a hand of 3 x 3 at the end. The left arm on the picture, then the right one. One free
# column stays between arm and body for the dark line, so nothing covers an arm and both are equally thick.
DOWN, UP, OUT = ((0, 24), (0, 29)), ((0, 25), (4, 25), (4, 19)), ((0, 24), (5, 24))
HOLD = ((0, 25), (2, 25), (2, 21))                                                     # holds a balloon
def sides(a, b): return tuple((14 - x, y) for x, y in a), tuple((28 + x, y) for x, y in b)
POSES = {'down': sides(DOWN, DOWN), 'wave': sides(DOWN, UP), 'cheer': sides(UP, UP), 'open': sides(OUT, OUT), 'point': sides(DOWN, OUT), 'hold': sides(DOWN, HOLD)}
def arm(L, pts, ramp, hand, bare=None):
    """bare: from here on the arm has the colour of the skin, for short sleeves."""
    path, cells = [pts[0]], {}
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        n = max(abs(bx - ax), abs(by - ay)); path += [(ax + (bx - ax) * i // n, ay + (by - ay) * i // n) for i in range(1, n + 1)]
    for i, (x, y) in enumerate(path):
        for a in range(3):
            for b in range(3): cells[x + a, y + b] = hand if i == len(path) - 1 or (bare and i >= bare) else ramp
    for (x, y), q in cells.items():
        up, low = cells.get((x, y - 1)), cells.get((x, y + 1)); L.px(x, y, q[2 if up is not q else 0 if low is not q else 1])
# Expressions: drawn over the face. x of the two eyes, y of the eyes, y of the mouth; the mouth is 4 wide and starts at m.
MOUTH, TONGUE, TEETH = c('5c1028'), c('ff6c84'), c('ffffff')
def expression(L, name, skin, eyes=(21, 28), y=19, m=23, my=21):
    dot = lambda *q: [L.px(a, b, INKY) for a, b in q]
    for e in eyes: L.rect(e, y, e, y + 1, skin)
    def open_eye(e, tall=0): L.rect(e, y - tall, e, y + 1, INKY)
    def happy_eye(e): dot((e, y - 1), (e - 1, y), (e + 1, y))
    def laugh(): L.rect(m, my, m + 3, my, TEETH); L.rect(m, my + 1, m + 3, my + 1, MOUTH); L.rect(m + 1, my + 1, m + 2, my + 1, TONGUE)
    def smile(): dot((m, my), (m + 1, my + 1), (m + 2, my + 1), (m + 3, my))
    a, b = eyes
    if name == 'laugh': happy_eye(a); happy_eye(b); laugh()
    elif name == 'grin': open_eye(a); open_eye(b); laugh()
    elif name == 'smile': happy_eye(a); happy_eye(b); smile()
    elif name == 'wink': open_eye(a); L.rect(b - 1, y + 1, b + (b < 28), y + 1, INKY); laugh()
    elif name == 'wow': open_eye(a, 1); open_eye(b, 1); L.rect(m + 1, my, m + 2, my + 1, TONGUE)
def person(head, hair, skin, body, sleeve, leg, shoe, near, far, legs, back=None, front=None, cuff=.6, hand=None, hood=False, pose=None, mood=None, face_at={}):
    F = Image.new('RGBA', (W.W, W.H)); s = SKIN[skin]; h = cs(hair); hand = cs(hand) if hand else s
    def layer(fn):
        if fn: L = W.Layer(); fn(L); W.put(F, L.ink(INKY))
    if not (pose and back is tank): layer(back)                                               # the arm would hide all of the tank but a stripe
    if not pose: layer(lambda L: limb(L, far, 2, cs(sleeve), hand, cuff))
    def mid(L):
        for g in legs: limb(L, g, 3, cs(leg), cs(shoe), .62)
        rows, pal = body; L.rows(18, 24, rows, {k: c(v) for k, v in pal.items()})
    if pose:
        for q in POSES[pose]: layer(lambda L: arm(L, q, cs(sleeve), hand, 2 if cuff < .5 else None))
    layer(mid)
    def face(L):
        L.rows(16, 12, head, dict(s=h[0], S=h[1], h=h[2], H=h[3], d=s[1], f=s[2], g=s[1], p=mix(s[2], c('ff5a8c'), .45), K=INKY))
        if mood: expression(L, mood, s[2], **face_at)
    if hood: layer(lambda L: (face(L), front(L)))                                             # a hood is one piece with the face, so no dark edge covers the eyes
    else: layer(face); layer(front)
    if not pose: layer(lambda L: limb(L, near, 3, cs(sleeve), hand, cuff))
    return F.crop((0, 0, 48, 48))
STAND = (((18, 31), (18, 34)), ((23, 31), (23, 34))); SWING = (((18, 31), (16, 35)), ((23, 30), (28, 33))); STEP = (((18, 31), (16, 34)), ((23, 31), (25, 34)))
JACKET = ['nnnmmwwmm', 'nnnmMwwMm', 'nnnmMwwMm', 'nnnmmwwmm', 'nnnmmwwmm', 'kkktttttt', 'kkktttttt']
SHIRT = ['nnnmMMMMm', 'nnnmmMMmm', 'nnnmyyymm', 'nnnmmymmm', 'nnnmmmmmm', 'kkktttttt', 'kkktttttt']
SUIT = ['nnnmwrwmm', 'nnnmMwMmm', 'nnnmmwmmm', 'nnnmmymmm', 'nnnmmmmmm', 'kkktttttt', 'kkktttttt']
SPACE = ['nnnmmmmmm', 'nnnwwwwww', 'nnnwwbrww', 'nnnwwwwww', 'oooOOyOOO', 'nnnwwwwww', 'nnnmmmmmm']
def headphones(L): L.rect(18, 11, 28, 11, c('e8ecff')); L.rect(18, 12, 28, 12, c('9ca4d0')); L.rect(18, 12, 18, 16, c('9ca4d0')); L.rows(16, 16, ['pPPp', 'PwPp', 'PPPq', 'pPPq', '.qq.'], dict(p=c('e83c90'), P=c('ff70b8'), w=c('ffe0f4'), q=c('981c64')))
def bow(L): L.rows(12, 9, ['yy...yy', 'Yyy.yyo', 'YyyRyyo', 'yyy.yyo', 'oo...oo'], dict(y=c('ffc838'), Y=c('fff09a'), o=c('dd8f1e'), R=c('ff5a8c')))
def ponytail(L): limb(L, ((14, 15), (11, 18), (10, 24), (7, 28)), 4, cs('6a2098 9c3cd8 c878ff'), cs('8430c0 b45cf0 e0a8ff'), .6)
def cap(L): L.rows(14, 9, ['..ggGGGGGGGGgg..', '.gggGGGGGGGGGggg', '.gggGGGwwGGGGggg', 'dgggGGGGGGGGGggg', 'dddddddddddddddd'], dict(g=c('1c9c8c'), G=c('34d0b4'), w=c('ffffff'), d=c('106a6c')))
def frog_hood(L):
    """The hood goes all the way round the face, under the chin too."""
    L.rows(14, 6, ['..aaa.....aaa...', '.aWWWa...aWWWa..', '.aWKWa...aWKWa..', '.aaaaaggaaaaaag.', 'dgggaaGGGGGGGGgg', 'dgggGGGGGGGGGGGg', 'dgggGGGGGGGGGGGg', 'dggGGGGGGGGGGGGg', 'dggGGd.......dGg', 'dggGd.........dg', 'dggGd.........dg', 'dggGd.........dg', 'dggGd.........dg', 'dggGd.........dg', 'dggGd.........dg', 'dggGGd.......dGg', '.dgGGGGGGGGGGGg.', '..ddgggggggggg..'],
           dict(a=c('58cc60'), g=c('2c9450'), G=c('48b85c'), d=c('1c6848'), W=c('ffffff'), K=INKY))
def helmet(L):
    L.rows(14, 9, ['....wwwwwwwwwww...', '..mmWWWWWWWWWWww..', '.mmmwwwwwwwwwwwww.', 'nmmmw...........w.', 'nmmmw...........w.', 'nmmmw...........w.', 'nmmmw...........w.', 'nmmmw...........w.', 'nmmmw...........w.', 'nmmmw...........w.', 'nmmmw...........w.', 'nmmmw...........w.', 'nnmmw...........w.', '.nnmwwwwwwwwwwwww.', '..nnmmmmmmmmmmmm..'],
           dict(w=c('d8dcf0'), W=c('ffffff'), m=c('a4a8cc'), n=c('6c70a0')))
    L.line(((17, 9), (17, 5)), c('a4a8cc')); L.rect(16, 3, 18, 5, c('ff5a8c')); L.px(16, 3, c('ffc0d8'))
def tank(L): L.rect(13, 24, 17, 31, c('f08428')); L.rect(13, 24, 17, 25, c('ffc05c')); L.rect(13, 28, 17, 28, c('a84818'))
STARHEAD = ['......l.......', '.....lyy......', '.....lyyo.....', '....lyyyo.....', 'lllllyyyyyoooo', '.lyyyyyyyyyyo.', '..lyKyyyyKyo..', '..lyKyyyyKyo..', '..lypWWWWpyo..', '.llyyMTTMyyo..', '.lyyyo..oyyoo.', '.lyo......oyo.']
def balloon(L):
    L.ball(35.5, 9, 5.5, 6.5, cs('8c1c78 d83cb0 ff70d0 ffc0f0')); L.rect(35, 16, 36, 16, c('8c1c78')); L.line(((35, 17), (32, 20), (31, 23)), c('e8dcff'))
WHO = {
 'dj':     dict(head=SPIKES, hair='0c4c7c 1674b0 28b0e4 80e8ff', skin='tan', body=(JACKET, dict(n='7a1460', m='c42c90', M='f060bc', w='fff0fa', k='1c1c48', t='34347c')), sleeve='8c1c70 c42c90 f060bc', leg='1c1c48 34347c 4c4ca4', shoe='b0b4d0 e4e8f8 ffffff',
                near=((16, 25), (13, 27), (13, 29)), far=((27, 25), (31, 23), (32, 19)), legs=STAND, front=headphones),
 'party':  dict(head=SIDE, hair='5a1a88 8430c0 b45cf0 e0a8ff', skin='light', body=(SHIRT, dict(n='b06014', m='f0a024', M='ffd860', y='ffffff', k='b06014', t='ffc838')), sleeve='d88018 ffc838 ffe88c', leg='c87460 f4b090 fcc4a0', shoe='981c64 e83c90 ff70b8',
                near=((16, 25), (12, 24), (11, 20)), far=((27, 25), (30, 27), (31, 29)), legs=STEP, back=ponytail, front=bow, cuff=.4),
 'climber':dict(head=FRINGE, hair='6c2410 a8441c e87830 ffb468', skin='light', body=(SHIRT, dict(n='14645c', m='22a07c', M='48cc94', y='e8fff0', k='1c2c60', t='2c4894')), sleeve='14645c 22a07c 48cc94', leg='1c2c60 2c4894 4468bc', shoe='b83040 f05060 ff9890',
                near=((16, 25), (12, 27), (9, 24)), far=((27, 25), (30, 22), (33, 20)), legs=SWING, front=cap),
 'astro':  dict(head=SIDE, hair='1c1430 34284c 54446c 7c6c98', skin='brown', body=(SPACE, dict(n='7478a4', m='a8acd0', w='e4e8f8', b='38b4f0', r='ff5a8c', o='a84818', O='f08428', y='ffe070')), sleeve='8488b0 d0d4ec ffffff', leg='8488b0 d0d4ec ffffff', shoe='a84818 f08428 ffc05c', hand='a84818 f08428 ffc05c',
                near=((16, 25), (12, 28), (9, 29)), far=((27, 25), (30, 21), (33, 19)), legs=SWING, back=tank, front=helmet, hood=True),
 'froggy': dict(head=HOODED, hair='180c14 2c1820 3c2028 5c3438', skin='brown', body=(SHIRT, dict(n='1c6848', m='48b85c', M='7ce078', y='bfe88c', k='3c2470', t='6440b0')), sleeve='1c7848 48b85c 7ce078', leg='3c2470 6440b0 8c64dc', shoe='b06014 f0a024 ffd860',
                near=((16, 25), (14, 26), (13, 28)), far=((27, 26), (31, 24), (32, 21)), legs=STAND, front=frog_hood, cuff=.78, hood=True, face_at=dict(eyes=(21, 26), y=18, m=22, my=20)),
 'star':   dict(hair='000000 000000 000000 000000', skin='gold', body=(SUIT, dict(n='34186c', m='5c30a8', M='8450dc', w='ffffff', r='ff5a8c', y='ffc838', k='24124c', t='3c2080')), sleeve='34186c 5c30a8 8450dc', leg='24124c 3c2080 5c30a8', shoe='14102c 2c2850 50488c', hand='c0c0e0 e8e8ff ffffff',
                near=((16, 25), (12, 25), (11, 21)), far=((27, 25), (31, 27), (34, 26)), legs=SWING, back=balloon),
}
# Everyone has an own gesture and an own expression.
LIFE = {'dj': ('wave', 'laugh'), 'party': ('cheer', 'smile'), 'climber': ('point', 'wink'), 'astro': ('wave', 'wow'), 'froggy': ('cheer', 'grin'), 'star': ('hold', None)}
def people(poses=None):
    out = {}
    for n, q in WHO.items():
        q = dict(q, pose=(poses or {}).get(n, LIFE[n][0]), mood=LIFE[n][1])                 # the star holds a balloon
        if n == 'star':
            blank = dict(q, head=['.'] * 12); im = person(**blank); L = W.Layer(); L.rows(15, 11, STARHEAD, dict(l=c('fff09a'), y=c('ffcc3c'), o=c('e08c1c'), p=c('ff8c70'), W=TEETH, M=MOUTH, T=TONGUE, K=INKY)); im.alpha_composite(L.ink(INKY).im.crop((0, 0, 48, 48)))
        else: im = person(**q)
        out[n] = im
    return out
if __name__ == '__main__':
    o = Image.new('RGBA', (48 * 6, 48), (70, 60, 120, 255))
    for k, im in enumerate(people().values()): o.alpha_composite(im, (48 * k, 0))
    o.resize((o.width * 6, o.height * 6), 0).save(sys.argv[1])
