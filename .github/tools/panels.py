#!/usr/bin/env python3
"""Ten block pictures of our own in place of Mineclub's, and the navy panel (origin unknown): python3 .github/tools/panels.py. Slabs, stairs, trapdoors, carpet and glass sheets use the
same pictures. Chosen by the owner on 2027-01-01 from Clubtopia/Models/own_panels: fine grain without a visible pattern for the dark ones, clean
plates for the light ones. All go on at their edges."""
import json, math, random
from PIL import Image
from places import block
c = lambda h, a=255: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (a,)
def make(fn):
    im = Image.new('RGBA', (16, 16)); p = im.load()
    for y in range(16):
        for x in range(16): q = fn(x, y); p[x, y] = q if isinstance(q, tuple) else c(q)
    return im
edge = lambda x, y: min(x, 15 - x, y, 15 - y)
gap = lambda a, b: min(abs(a - b), 16 - abs(a - b))   # over the border
def grain(seed, base, tones):
    """tones: [(colour, how many)], each spread evenly for itself, so nothing lumps"""
    r = random.Random(seed); g = {}
    for col, n in tones:
        P = []; far = lambda q: min([math.hypot(gap(q[0], a), gap(q[1], b)) for a, b in P] or [9])
        while len(P) < n: q = max(((r.randrange(16), r.randrange(16)) for _ in range(7)), key=lambda q: far(q) - 9 * (q in g)); P.append(q); g[q] = col; r.random()
    return make(lambda x, y: g.get((x, y), base))
def carbon():
    """dashes of three, every other row moved by two; some catch the light"""
    r = random.Random(9); lit = set()
    while len(lit) < 11: lit.add((r.randrange(4), r.randrange(16)))
    def fn(x, y):
        k = (x - y * 2) % 16; i, a = k // 4, k % 4
        return '08090d' if a == 3 else ('27282e' if (i, y) in lit else '1e1f24') if a == 0 else '17181d'
    return make(fn)
def stripes():
    """a brushed plate with two streaks of light"""
    def fn(x, y):
        s = x + y
        if x == 15 or y == 15: return '7c7e83' if s % 2 and s < 30 else '66686c'
        if x == 0 or y == 0: return 'eceef0'
        for at, w in ((9, 2), (21, 1)):
            if at <= s < at + w: return 'dcdee0' if s > at else 'eceef0'
            if s == at + w: return 'aeb0b4'
        if x == 14 or y == 14: return 'aeb0b4'
        return 'cacccf' if s % 2 or (x // 2 + y) % 3 == 0 else 'c1c3c6'
    return make(fn)
def white():
    def fn(x, y):
        if edge(x, y) == 0 or (x in (1, 14) and y in (1, 14)): return 'b4b8c0'
        return 'f2f3f5' if y == 1 else 'c6cad1' if y == 14 else 'd6d9de' if y > 10 else 'dfe1e5'
    return make(fn)
def night():
    """the floor: fine grain, half of the middle tone goes halfway, so the steps are soft"""
    g = grain(8, '02050c', [('010409', 30), ('030711', 50), ('040916', 16)]).load(); mid = [(x, y) for x in range(16) for y in range(16) if g[x, y] == c('030711')]
    t = {c('02050c'): '040813', c('010409'): '02050d', c('030711'): '070d1d', c('040916'): '0c1630'}
    return make(lambda x, y: '050a18' if (x, y) in mid[1::2] else t[g[x, y]])
def knit():
    """purple carpet: a fine even knit, every other pair of columns half a loop lower"""
    a, b = ('6224a0', '561e90', '4f1a86', '561e90'), ('6828a8', '5c2198', '4f1a86', '5c2198')
    return make(lambda x, y: (b if x % 2 else a)[(y + x // 2 % 2 * 2) % 4])
def navy():
    """one plate per block in the floor's blues, joint right and below, light along the top and left"""
    def fn(x, y):
        if x == 15 or y == 15: return '02040a'
        if y == 0: return '12204a' if 3 <= x <= 11 else '0e1a3c'
        if x == 0: return '0c1530'
        if y == 14 or x == 14: return '060b18'
        return '0a1226' if y < 6 else '080f20'
    return make(fn)
def warning():
    def fn(x, y):
        h, w = y - 3, abs(x - 7.5)
        if edge(x, y) == 0: return '7a2a08'
        if 0 <= h <= 9 and w < 1 + (h + 1) // 2: return '7a2a08' if w < 1 and (3 <= h <= 5 or h == 7) else 'ffe3a8'
        return 'f08a3a' if y == 1 else 'd9580e'
    return make(fn)
def cracks(t):
    """t: 0 dim to 1 bright, the cracks glow slowly"""
    r = random.Random(4); P = []
    while len(P) < 5:
        q = (r.uniform(0, 16), r.uniform(0, 16))
        if all(math.hypot(gap(q[0], a), gap(q[1], b)) > 16 / math.sqrt(5) * .72 for a, b in P): P.append(q)
    mix = lambda a, b: tuple(round(u + (v - u) * t) for u, v in zip(c(a), c(b)))
    def fn(x, y):
        d = sorted((math.hypot(gap(x + .5, a), gap(y + .5, b)), (y + .5 - b + 8) % 16 - 8) for a, b in P)
        if d[2][0] - d[0][0] < 1.875: return mix('7a2fc0', '9a4ae0')
        if d[1][0] - d[0][0] < 1.5: return mix('5a189c', '7a28cc')
        return '150f33' if d[0][1] > 1 else '1b1440'
    return make(fn)
GLOW = {'glow_panel': ('561a70', 'b03cc6', 'e088ea', 'd06cde', '9030a6', '78248c'), 'glow_panel_purple': ('3c1c74', '8448d6', 'b488f4', 'a672f0', '6c38bc', '5a2ba0'),
        'glow_panel_violet': ('4a1a78', '9c40d0', 'cc86f0', 'be6ee8', '8030b0', '6a2498'), 'glow_panel_magenta': ('5c1858', 'c03cb4', 'ee8ade', 'de6ccc', '9c2e92', '822478')}
def glow(name, t):
    """smooth plate that shines: bright on top, light left, dark right, darkest below. t: 1 as drawn, a little less or more for the slow pulse"""
    frame, face, top, left, right, below = GLOW[name]
    k = lambda h: tuple(min(255, round(v * t)) for v in c(h)[:3]) + (255,)
    def fn(x, y):
        if edge(x, y) == 0 or (x in (1, 14) and y in (1, 14)): return c(frame)
        return k(top if y == 1 else below if y == 14 else left if x == 1 else right if x == 14 else face)
    return make(fn)
def glass(col, glint, body, rim): return make(lambda x, y: c(col, rim) if edge(x, y) == 0 else c(glint, 90) if (x, y) in ((2, 2), (3, 2), (2, 3)) else c(col, body))
def all_():
    return {'night_floor': night(), 'dark_weave': grain(17, '0a0b0f', [('07080b', 44), ('0e1014', 56), ('111318', 14)]),
            'dark_speckle': grain(28, '11131b', [('0e1016', 44), ('151821', 52), ('1a1e2a', 16)]), 'carbon': carbon(), 'light_stripes': stripes(), 'white_panel': white(), 'navy_panel': navy(), 'purple_knit': knit(), 'warning': warning(),
            'glass_black': glass('17171c', '8f93a6', 54, 96), 'glass_purple': glass('4b1f86', 'b79af0', 100, 168)}
if __name__ == '__main__':
    T = 'assets/clubtopia/textures/'
    for n, im in all_().items(): (im if 'glass' in n else im.convert('RGB')).save(f'{T}{block(n)}.png', optimize=True)
    s = Image.new('RGB', (16, 48)); [s.paste(cracks(t).convert('RGB'), (0, 16 * i)) for i, t in enumerate((.5, 1, 0))]; s.save(f'{T}{block("purple_cracks")}.png', optimize=True)
    json.dump({'animation': {'frametime': 30, 'interpolate': True, 'frames': [0, 1, 0, 2]}}, open(f'{T}{block("purple_cracks")}.png.mcmeta', 'w'))
    for n in GLOW:
        s = Image.new('RGB', (16, 48)); [s.paste(glow(n, t).convert('RGB'), (0, 16 * i)) for i, t in enumerate((1, .94, 1.06))]; s.save(f'{T}{block(n)}.png', optimize=True)
        json.dump({'animation': {'frametime': 30, 'interpolate': True, 'frames': [0, 1, 0, 2]}}, open(f'{T}{block(n)}.png.mcmeta', 'w'))
