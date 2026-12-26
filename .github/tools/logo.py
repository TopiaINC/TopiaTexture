#!/usr/bin/env python3
"""Draws the Clubtopia logo in several looks: 255 x 157 like logo.png, and in one line, 224 x 40, like
esc_logo.png. Run from the pack root.

    python3 .github/tools/logo.py <folder>

Block letters on a grid, seen in perspective: CLUB comes down to the middle, TOPIA comes up to it.
The players, planets and sky are those of the marketplace pictures (shop_art.py).
"""
import math, os, random, sys, tempfile, shutil
from PIL import Image, ImageDraw
sys.dont_write_bytecode = True
OUT = os.path.abspath(sys.argv[1]); HERE = os.getcwd()
# shop_art draws its menus when imported: let it do that in a copy
tmp = tempfile.mkdtemp(); shutil.copytree('assets', tmp + '/assets'); sys.path.insert(0, HERE + '/.github/tools'); os.chdir(tmp)
sys.stdout = open(os.devnull, 'w'); import shop_art as A; sys.stdout = sys.__stdout__; os.chdir(HERE); shutil.rmtree(tmp)
W = A.W; c = W.c; cs = W.cs; mix = W.mix
F, S = '########', '###..###'
LET = {'C': [F]*3 + ['###.....']*4 + [F]*3, 'L': ['###....']*7 + ['#######']*3, 'U': [S]*7 + [F]*3,
 'B': ['#######.', F, F, S, '#######.', '#######.', S, F, F, '#######.'], 'T': [F]*3 + ['..####..']*7, 'O': [F]*3 + [S]*4 + [F]*3,
 'P': [F]*3 + [S] + [F]*3 + ['###.....']*3, 'I': ['####']*10, 'A': [F]*3 + [S] + [F]*3 + [S]*3}
class Row:
    """A word between y0 and y1. top and bottom are its width there; it is as deep as depth, upwards if negative."""
    def __init__(s, word, y0, y1, top, bottom, depth, gap=.7, cx=127.5):
        s.word, s.y0, s.y1, s.top, s.bottom, s.depth, s.cx = word, y0, y1, top, bottom, depth, cx
        s.at, x = [], 0
        for ch in word: s.at.append((ch, x)); x += len(LET[ch][0]) + gap
        s.units = x - gap
    def hit(s, x, y):
        """The letter's number and the place in its grid, or None."""
        if not s.y0 <= y < s.y1: return None
        t = (y - s.y0) / (s.y1 - s.y0); w = s.top + (s.bottom - s.top) * t
        u, v = ((x + .5 - s.cx) / w + .5) * s.units, t * 10
        for n, (ch, at) in enumerate(s.at):
            if at <= u < at + len(LET[ch][0]) and LET[ch][int(v)][int(u - at)] == '#': return n, u - at, v
        return None
    def side(s, x, y):
        """How deep the wall is at this pixel, 1 to depth, or 0."""
        for k in range(1, abs(s.depth) + 1):
            f = 1 - k * .0022; h = s.hit(s.cx + (x - s.cx) / f, y - (k if s.depth > 0 else -k))
            if h: return k, h[0]
        return None
def build(rows, face, wall, outline=4, ink='17101f', skip=(), size=(255, 157)):
    im = Image.new('RGBA', size); px = im.load(); solid = set()
    for r in rows:
        for y in range(size[1]):
            for x in range(size[0]):
                h = r.hit(x, y)
                if h and (r.word, h[0]) in skip: h = None
                if h:
                    up, down = (any(r.hit(x + i, y + j) for i in (-1, 0, 1)) for j in (-1, 1)); up2, left = r.hit(x, y - 2), r.hit(x - 1, y)
                    px[x, y] = face(r, x, y, h, 'top' if not up else 'top2' if not up2 else 'bottom' if not down else 'left' if not left else '')
                    solid.add((x, y)); continue
                w = r.side(x, y)
                if w and (r.word, w[1]) not in skip and (x, y) not in solid: px[x, y] = wall(r, x, y, *w); solid.add((x, y))
    ring(im, outline, c(ink)); return im
def ring(im, n, col):
    """An outline of n px around everything, corners cut."""
    a = im.getchannel('A').load(); w, h = im.size; on = [(x, y) for x in range(w) for y in range(h) if a[x, y]]
    px = im.load()
    for x, y in on:
        for i in range(-n, n + 1):
            for j in range(-n, n + 1):
                if abs(i) + abs(j) <= n + n // 2 and 0 <= x + i < w and 0 <= y + j < h and not px[x + i, y + j][3]: px[x + i, y + j] = col
def paste(im, draw):
    """Draws on the big canvas of the pictures, then puts it on the logo."""
    B = Image.new('RGBA', (max(255, W.W), max(157, W.H))); draw(B); im.alpha_composite(B.crop((0, 0, 255, 157)))
def big(im, x, y, k, draw):
    F = Image.new('RGBA', (W.W, W.H)); draw(F); F = F.crop(F.getbbox()); im.alpha_composite(F.resize((F.width * k, F.height * k), 0), (x, y))
def plus(im, x, y, n, col):
    d = ImageDraw.Draw(im); d.line((x - n, y, x + n, y), col); d.line((x, y - n, x, y + n), col); d.point((x, y), c('ffffff'))
def ramp(cols, t): return cols[max(0, min(len(cols) - 1, int(t * len(cols))))]
def wave(x, a, l, t): return a * math.sin(x / l + t) + a * .5 * math.sin(x / l * 2.3 + t)

ROWS = lambda: [Row('CLUB', 6, 73, 236, 245, 20), Row('TOPIA', 107, 150, 245, 222, -17)]
VIO, MAG = cs('6a1fd0 8a35ea ab4ff6 cc72ff e79bff'), cs('ff7ad0 ff4fb4 f0359c d8248c b81a7c')
def walls(club, topia):
    def wall(r, x, y, k, n):
        q = club if r.depth > 0 else topia
        return q[min(len(q) - 1, (k - 1) * len(q) // abs(r.depth))]
    return wall

def orbit():
    """The space sky inside the letters, and a ringed planet for the O."""
    clouds = cs('2f6fd8 4a4fd0 7a45dc b454ea ea74ea ffa8ee')
    def face(r, x, y, h, edge):
        t = (y - r.y0) / (r.y1 - r.y0)
        n = sum(t > b + wave(x, .05, l, p) for b, l, p in ((.16, 21, .3), (.33, 27, 2.1), (.5, 24, 4.4), (.67, 29, 1.2), (.84, 22, 3.3)))
        q = clouds if r.depth > 0 else cs('ff9a4a ff7a6a ff5c8c f8459c e034a4 c42aa8')
        col = q[n]
        return mix(col, c('ffffff'), .75) if edge == 'top' else mix(col, c('ffffff'), .35) if edge == 'top2' else mix(col, c('200840'), .35) if edge == 'bottom' else col
    im = build(ROWS(), face, walls(cs('4a1f9c 3c1884 30126c 240e54'), cs('8c1660 74104f 5c0c40 460a32')), skip={('TOPIA', 1)})
    r = random.Random(5)
    for _ in range(300):
        x, y = r.randrange(6, 249), r.randrange(10, 148); row = ROWS()[0 if y < 90 else 1]
        n = r.choice((1, 1, 2))
        if not (y > 90 and 48 < x < 124) and all(row.hit(x + a, y + b) for a in (-n - 1, 0, n + 1) for b in (-n - 1, 0, n + 1)) and all(im.getpixel((x + a, y + b)) != c('ffffff') for a in range(-9, 10) for b in range(-9, 10) if 0 <= x + a < 255 and 0 <= y + b < 157):
            plus(im, x, y, n, mix(im.getpixel((x, y)), c('ffffff'), .5))
    planet(im, 87, 124, 22)
    return im
def planet(im, cx, cy, r, q=None, ink=4):
    q = q or cs('8a2a10 d8581c ff9a30 ffd05c fff0a4'); L = Image.new('RGBA', im.size); p = L.load(); t = -.42
    def band(front):
        for f, col in ((1.62, 'f4f7ff'), (1.55, 'c4d4e8'), (1.48, 'c4d4e8'), (1.41, '8c9cc0'), (1.34, '6878a0')):
            for i in range(1440):
                a = i * math.pi / 720
                if (math.sin(a) > 0) != front: continue
                u, v = r * f * math.cos(a), r * f * .24 * math.sin(a); x, y = round(cx + u * math.cos(t) - v * math.sin(t)), round(cy + u * math.sin(t) + v * math.cos(t))
                if 0 <= x < im.width and 0 <= y < im.height: p[x, y] = c(col)
    band(False)
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            if (x - cx) ** 2 + (y - cy) ** 2 > r * r + r * .6: continue
            s = math.hypot(x - cx + r * .35, y - cy + r * .4) / r + (.12 if (y + round(wave(x, 1.5, 6, 0))) % 11 < 3 else 0)
            p[x, y] = q[4 if s < .32 else 3 if s < .68 else 2 if s < 1.02 else 1 if s < 1.32 else 0]
    band(True); ring(L, ink, c('17101f'))
    im.alpha_composite(L)

def blocks():
    """Built from blocks: purple stone with glowing pink growth on top, like a grass block."""
    r0 = random.Random(3); tone = {}
    def face(r, x, y, h, edge):
        n, u, v = h; a, b = int(u), int(v); g = LET[r.word[n]]
        t = tone.setdefault((r.word, n, a, b), r0.choice((0, 0, 1, 1, 2))); fu, fv = u - a, v - b
        stone = (cs('6636b8 7440cc 8450de') if r.depth > 0 else cs('3c50b4 465fc8 5470dc'))[t]
        col = mix(stone, c('ffffff'), .28) if fv < .2 or fu < .14 else mix(stone, c('180a38'), .35) if fv > .84 or fu > .87 else stone
        speck = W.h(int(u * 3), int(v * 3), n + (7 if r.depth > 0 else 31))
        if .2 < fv < .84 and .14 < fu < .87 and speck > .8: col = mix(stone, c('180a38'), .2)
        # growth: hangs down unevenly from every open top
        top = b
        while top > 0 and g[top - 1][a] == '#': top -= 1
        deep = v - top; k = int(u * 2.5)
        hang = 1.0 + 1.1 * W.h(k, n, top + (3 if r.depth > 0 else 9))
        if deep < hang:
            q = cs('ffd0f8 ff96ea f667d6 d83cbc') if r.depth > 0 else cs('d6fff4 8cf5e0 48d8cc 20a8b4')
            col = q[0] if deep < .22 else q[3] if deep > hang - .28 else q[1] if W.h(int(u * 4), int(v * 4), n) > .55 else q[2]
        return col
    return build(ROWS(), face, walls(cs('3a1c78 2e1662 24114e 1a0c3c'), cs('1c2a78 172264 121b50 0e143c')))

def crew():
    """Today's colours, cleaned up, with the two friends from the menus in it."""
    def face(r, x, y, h, edge):
        t = (y - r.y0) / (r.y1 - r.y0); col = ramp(VIO if r.depth > 0 else MAG, t + wave(x, .035, 19, r.y0))
        return c('ffe6ff') if edge == 'top' else mix(col, c('ffffff'), .4) if edge == 'top2' else mix(col, c('2a0848'), .4) if edge == 'bottom' else col
    im = build(ROWS(), face, walls(cs('46189c 38127e 2a0e62 1e0a48'), cs('86124e 6c0e40 540a32 3e0826')))
    # one looks out of the C, one stands on the foot of the L
    F = Image.new('RGBA', (W.W, W.H)); A.player(F, 0, 45, 'astro', ((17, 27), (12, 28), (10, 31)), ((27, 27), (32, 23), (35, 16)), A.STAND, True)
    F = F.crop(F.getbbox()); im.alpha_composite(F.crop((0, 0, F.width, 25)), (30, 28))
    big(im, 91, 23, 1, lambda F: A.player(F, 0, 45, 'phones', ((17, 27), (12, 28), (10, 31)), ((27, 27), (32, 23), (35, 16)), A.STAND))
    return im

def island():
    """Bright letters on a sky badge, everything framed as one piece."""
    def face(r, x, y, h, edge):
        t = (y - r.y0) / (r.y1 - r.y0)
        q = cs('ffffff ffffff f4eaff e6d2ff d4b4ff') if r.depth > 0 else cs('fff2b0 ffe078 ffc848 ffac34 f88c2c')
        col = ramp(q, t); return c('ffffff') if edge == 'top' else mix(col, c('6a2a90'), .3) if edge == 'bottom' else col
    letters = build([Row('CLUB', 24, 80, 196, 204, 15), Row('TOPIA', 104, 141, 204, 188, -10)], face, walls(cs('b048f0 9034d8 7026b8 541c94'), cs('e0486c c03468 9c2860 781e54')), 3, '1c1038')
    im = Image.new('RGBA', (255, 157)); p = im.load(); bg = cs('17408a 1c2b5e 40296f 7642ba c062dc ffb6f0')
    for y in range(157):
        for x in range(255):
            a, b = abs(x - 127) / 127, abs(y - 78) / 78
            if a ** 3.2 + b ** 3.2 > .985: continue
            t = y / 157; n = sum(t > q + wave(x, .035, l, s) for q, l, s in ((.12, 21, .3), (.3, 27, 2.1), (.47, 24, 4.4), (.64, 29, 1.2), (.83, 22, 3.3)))
            e = a ** 3.2 + b ** 3.2
            p[x, y] = c('17101f') if e > .92 else c('ffd0f8') if e > .86 and y < 78 else c('e271e4') if e > .86 else c('17101f') if e > .83 else bg[n]
    for x, y, n in ((22, 60, 2), (30, 96, 1), (233, 92, 2), (60, 13, 1), (190, 14, 2), (127, 11, 1), (226, 50, 1), (100, 148, 1), (160, 149, 1)): plus(im, x, y, n, c('ffaef0'))
    im.alpha_composite(letters)
    planet(im, 228, 24, 12, cs('0c3a98 1a62cc 48a0f4 9ce4ff e0f8ff')); planet(im, 25, 128, 11, cs('0c5058 1c8a5c 48b854 a4e464 e4ffb0')); return im

# In one line. The game draws esc_logo.png as two halves of 112 px, so the size has to stay.
LINE = lambda y0=2, y1=29, top=203, bottom=212, depth=8: [Row('CLUBTOPIA', y0, y1, top, bottom, depth, .75, 111.5)]
def two(a, b): return lambda n: a if n < 4 else b
def line(face, wall, rows=None, **k):
    return build(rows or LINE(), face, lambda r, x, y, d, n: wall(n)[min(len(wall(n)) - 1, (d - 1) * len(wall(n)) // r.depth)], 2, size=(224, 40), **k)
def bevel(col, edge): return mix(col, c('ffffff'), .7) if edge == 'top' else mix(col, c('200840'), .3) if edge == 'bottom' else col
WALL = two(cs('46189c 34107a 260a5a'), cs('86124e 660e3e 4a0a30'))

def line_space():
    a, b = cs('2f6fd8 4a4fd0 7a45dc b454ea ea74ea ffa8ee'), cs('ff9a4a ff7a6a ff5c8c f8459c e034a4 c42aa8')
    def face(r, x, y, h, edge):
        t = (y - r.y0) / (r.y1 - r.y0); n = sum(t > q + wave(x, .05, l, p) for q, l, p in ((.16, 13, .3), (.33, 17, 2.1), (.5, 15, 4.4), (.67, 18, 1.2), (.84, 14, 3.3)))
        return bevel(two(a, b)(h[0])[n], edge)
    im = line(face, WALL, skip={('CLUBTOPIA', 5)}); r, row, used = random.Random(4), LINE()[0], []
    for _ in range(4000):
        x, y = r.randrange(6, 218), r.randrange(5, 28)
        if 122 < x < 164 or any(abs(x - i) + abs(y - j) < 13 for i, j in used): continue
        if all(row.hit(x + i, y + j) for i in (-2, 0, 2) for j in (-2, 0, 2)): used.append((x, y)); plus(im, x, y, 1, mix(im.getpixel((x, y)), c('ffffff'), .5))
    row = LINE()[0]; mid = 111.5 + ((row.at[5][1] + 4) / row.units - .5) * 208
    planet(im, round(mid), 19, 12, ink=2); return im

def line_blocks():
    """Cells of the grid are the blocks, too small for brick lines: tones only."""
    def face(r, x, y, h, edge):
        n, u, v = h; a, b = int(u), int(v); g = LET[r.word[n]]; purple = n < 4
        col = (cs('7a46d2 8450de 8c5ae6 9664ee') if purple else cs('4e6cdc 5878e6 6082ee 6a8cf4'))[int(W.h(a, b, n + 3) * 3.99)]
        top = b
        while top > 0 and g[top - 1][a] == '#': top -= 1
        deep, hang = v - top, 1.5 + 1.5 * W.h(int(u * 1.4), n, top)
        if deep < hang:
            q = cs('ffd0f8 ff96ea f667d6 d83cbc') if purple else cs('d6fff4 8cf5e0 48d8cc 20a8b4')
            return q[0] if deep < .37 else q[3] if deep > hang - .4 else q[1] if W.h(x, y, n) > .6 else q[2]
        return bevel(col, edge if edge == 'bottom' else '')
    return line(face, two(cs('32186a 26124e 1a0c3a'), cs('18246a 121b50 0c1236')))

def line_classic():
    """Today's colours with clear light: a bright band on top, a wave through the middle."""
    a, b = cs('c86cff a63cf6 8a24e0 7016c4'), cs('ff86cc ff4aae ec2890 c81874')
    def face(r, x, y, h, edge):
        t = (y - r.y0) / (r.y1 - r.y0); n = 0 if t < .16 else 1 if t < .5 + wave(x, .06, 11, 0) else 2 if t < .84 else 3
        return bevel(two(a, b)(h[0])[n], edge)
    return line(face, WALL)

def line_badge():
    """White and gold on a strip of night sky."""
    im = Image.new('RGBA', (224, 40)); p = im.load(); bg = cs('17408a 1c2b5e 40296f 7642ba c062dc')
    for y in range(40):
        for x in range(224):
            cut = max(0, 8 - min(x, 223 - x) - min(y, 39 - y)); e = min(x, 223 - x, y, 39 - y)
            if cut > 0: continue
            if min(x, 223 - x) + min(y, 39 - y) < 11: e = min(e, min(x, 223 - x) + min(y, 39 - y) - 8)
            t = y / 40; n = sum(t > q + wave(x, .06, l, s) for q, l, s in ((.2, 21, .3), (.42, 27, 2.1), (.62, 24, 4.4), (.82, 29, 1.2)))
            p[x, y] = c('17101f') if e < 1 else (c('ffd0f8') if y < 20 else c('e271e4')) if e < 2 else bg[n]
    a, b = cs('ffffff f4eaff dcc4ff b894ff'), cs('fff2b0 ffd860 ffb83c f4882c')
    def face(r, x, y, h, edge): return bevel(ramp(two(a, b)(h[0]), (y - r.y0) / (r.y1 - r.y0) + wave(x, .04, 12, 0)), edge)
    letters = line(face, two(cs('9034d8 6a22ac'), cs('c03468 8c2454')), [Row('CLUBTOPIA', 7, 29, 172, 178, 5, .8, 111.5)], ink='1c1038')
    for x, y, n in ((13, 11, 1), (207, 30, 1), (17, 32, 1), (212, 17, 1)): plus(im, x, y, n, c('ffaef0'))
    im.alpha_composite(letters); return im

os.makedirs(OUT, exist_ok=True)
for f in (orbit, blocks, crew, island, line_space, line_blocks, line_classic, line_badge): f().save(f'{OUT}/{f.__name__}.png')
