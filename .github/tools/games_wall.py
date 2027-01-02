#!/usr/bin/env python3
"""Draws the picture behind the GAMES sign in the lobby: a trophy over the city. The niche is 11 x 7 blocks, 32 px to a block and there are three versions to choose from. Run from the pack root.

    python3 .github/tools/games_wall.py [file.png [moment 0..1]]

It follows the round, stepped wall of the niche: one item model with a piece for every block and for the sides of the steps.
Without a file name it writes the moving picture, the model and the item for the pack.
"""
from places import item
import math, os, random, sys
from PIL import Image
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lobby_corners as C
C.LOW = 200
S, W, c, cs, mix, INK, WHITE = C.S, C.W, C.c, C.cs, C.mix, C.INK, C.WHITE
BW, BH = 352, 224; MX, MY = 176, 104                          # MX, MY: the middle of the light, behind the trophy
draw, wave, sway = C.draw, C.wave, C.sway
RINGS = cs('ffb0f0 f070e0 cc3cd0 a424bc 7c18a4 5c1494 420f7c 2e0f66 1e1054 141044 0f0e38')
def hop(k=6, at=0): return 0 if C.F is None else int(wave(k, at) > .3)

def sky():
    """Rings of light round the trophy in hard steps, with slowly turning rays."""
    im = Image.new('RGBA', (BW, BH), INK); p = im.load(); turn = 0 if C.F is None else C.F * 2 * math.pi / 9   # one light and one dark ray per loop
    for y in range(BH):
        for x in range(BW):
            a, b = (x // 4 * 4 + 2 - MX), (y // 4 * 4 + 2 - MY) * 1.25; d = math.hypot(a, b); i = min(len(RINGS) - 1, int((d / 15.5) ** .95))
            ray = int((math.atan2(y - MY, x - MX) + turn) / (math.pi / 9) + 40) % 2
            p[x, y] = mix(RINGS[i], RINGS[max(0, i - 1)], .8) if ray and i > 1 else RINGS[i]
    r = random.Random(8)
    for n in range(150):
        x, y = r.randrange(3, BW - 3), r.randrange(3, 180)
        if math.hypot(x - MX, y - MY) < 62: continue
        p[x, y] = mix(p[x, y], c('f4e6ff'), r.choice((.35, .55, .9)) * (1 if C.on(1 + n % 3, W.h(x, y, 1), .75) else .25))
        if n % 11 == 0:
            p[x, y] = WHITE
            for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)): p[x + i, y + j] = mix(p[x + i, y + j], WHITE, .6 if C.on(2, W.h(x, y, 2), .6) else .1)
    return im
def trophy(im, y):
    W.glow(im, MX, y + 22, [(38, .16), (30, .22), (22, .3)], c('fff0b0')); g = cs('a4481c e08c1c ffc838 fff09a')
    def f(L):
        X = MX
        for s in (-1, 1):                                          # the handles
            for a in range(0, 181, 4):
                for r in (8, 9, 10): i = X + s * (15 + r * math.sin(math.radians(a))); j = y + 13 - r * math.cos(math.radians(a)); L.px(round(i), round(j), g[3 if r == 10 and s < 0 else 2 if s < 0 else 1])
        for j in range(0, 31):                                     # the cup
            k = 18 if j < 4 else 17 if j < 14 else round(17 * math.sqrt(max(0, 1 - ((j - 14) / 17.5) ** 2))) + 1
            for i in range(-k, k + 1): u = i / k; L.px(X + i, y + j, g[3] if j == 0 or -.72 < u < -.5 else g[2] if u < .2 else g[1] if u < .72 else g[0])
        L.rect(X - 18, y + 4, X + 18, y + 4, g[1])
        L.rect(X - 3, y + 31, X + 3, y + 37, g[1]); L.rect(X - 3, y + 31, X - 1, y + 37, g[2]); L.rect(X - 6, y + 34, X + 6, y + 35, g[2]); L.rect(X - 9, y + 38, X + 9, y + 40, g[2]); L.rect(X - 9, y + 38, X + 9, y + 38, g[3])
        L.rect(X - 14, y + 41, X + 14, y + 49, c('5428ac')); L.rect(X - 14, y + 41, X + 14, y + 41, c('b484ff')); L.rect(X + 10, y + 42, X + 14, y + 49, c('34187c')); L.rect(X - 6, y + 43, X + 5, y + 47, g[2]); L.rect(X - 6, y + 47, X + 5, y + 47, g[1])
    draw(im, f)
    def star(L):                                                   # the Clubtopia star on the cup
        pts = [(MX + r * math.sin(math.pi * n / 5), y + 15 - r * math.cos(math.pi * n / 5)) for n in range(10) for r in ((9.5, 4.3)[n % 2],)]
        L.poly(pts, c('ff4ca8')); L.poly([(a - 1 if a > MX else a, b - 1) for a, b in pts], c('ff8cd0'))
    q = W.Layer(); star(q); W.put(im, q.ink(c('8c1c6c')))
    for n, (a, b) in enumerate(((-13, 5), (12, 18), (-20, 30))):
        if C.on(2, n / 3, .5): p = im.load(); [p.__setitem__((MX + a + i, y + b + j), WHITE) for i, j in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (2, 0), (-2, 0), (0, 2), (0, -2))]
def rock(im, x0, x1, y, ramp=None, grass=None):
    """The floating ground of an island: a flat top, a ragged point underneath."""
    q, g = ramp or cs('30127a 4c24a0 6c40c8 a880f4'), grass or W.LIME; L = W.Layer(); m = (x0 + x1) / 2; w = (x1 - x0) / 2
    for x in range(x0, x1 + 1):
        u = 1 - abs(x - m) / w; deep = int(5 + 17 * u ** .8) // 3 * 3 + (x // 4 % 3) * 2
        for d in range(deep):
            k = (x - x0) / (x1 - x0); L.px(x, y + d, g[3] if d == 0 else g[2] if d < 3 else g[1] if d < 4 + x // 3 % 3 else q[2 if k < .3 else 1 if k < .68 else 0] if (x // 5 + d // 4) % 5 else q[3 if k < .3 else 2])
    W.put(im, L.ink(INK))
def easel(im, x, y):
    """The wall everyone paints on, 3 px to a square."""
    A = ['ppwbbwyywwwroorww', 'pwwwbbyywggwrrrwv', 'wwrwrwwwgGgGwwwvv', 'wrrrrrwwggggwyywv', 'wwrrrwwwwggwyyyyw', 'cwwrwwbbwwwwwyyww', 'ccwwwbbbbwpppwwoo', 'cccwwwbbwpppppwoo']
    col = dict(w='ece6ff', b='3c9cf4', y='ffd23c', r='ff4c78', g='4cc85c', G='1c1438', p='ff8ae0', o='ff9430', v='9c50f0', c='34d8e0')
    def f(L):
        w, h = 51, 24
        for i in (6, w - 8): L.rect(x + i, y + h, x + i + 2, y + h + 9, c('98483a'))
        L.rect(x - 2, y - 2, x + w + 1, y + h + 1, c('d07c4a')); L.rect(x - 2, y - 2, x + w + 1, y - 2, c('f6b878')); L.rect(x - 2, y + h + 1, x + w + 1, y + h + 1, c('98483a'))
        for j, r in enumerate(A):
            for i, ch in enumerate(r): L.rect(x + i * 3, y + j * 3, x + i * 3 + 2, y + j * 3 + 2, c(col[ch]))
    draw(im, f)
def tictac(im, x, y):
    """Tic tac toe on a big board, X wins."""
    def f(L):
        L.rect(x + 8, y + 36, x + 10, y + 41, c('4c3890')); L.rect(x + 25, y + 36, x + 27, y + 41, c('4c3890'))
        L.rect(x, y, x + 35, y + 35, c('6c4cc8')); L.rect(x, y, x + 35, y, c('b8a4f4')); L.rect(x, y, x, y + 35, c('b8a4f4')); L.rect(x + 2, y + 2, x + 33, y + 33, c('1c1454'))
        for i in (12, 23): L.rect(x + i, y + 3, x + i, y + 32, c('7c5cf8')); L.rect(x + 3, y + i, x + 32, y + i, c('7c5cf8'))
        for n, ch in enumerate('XO.OX.O.X'):
            a, b = x + 4 + n % 3 * 11, y + 4 + n // 3 * 11
            if ch == 'X': lit = n % 4 == 0 and C.on(8, 0, .5); L.rows(a, b, ['xx...xx', 'xxx.xxx', '.xxxxx.', '..xxx..', '.xxxxx.', 'xxx.xxx', 'xx...xx'], dict(x=c('ffb0e0' if lit else 'ff4ca8')))
            if ch == 'O': L.rows(a, b, ['.ooooo.', 'ooooooo', 'oo...oo', 'oo...oo', 'oo...oo', 'ooooooo', '.ooooo.'], dict(o=c('50dcfc')))
    draw(im, f)
def blaster(im, x, y, col, flip=False):
    draw(im, lambda L: L.rows(x, y, ['...ww......', 'ggggggggggl', 'gGGGccccGGl', '.gggggggg..', '..gg.g.....', '..gg.......'], dict(w=c('ffffff'), g=c('8488b0'), G=c('e4e8f8'), c=c(col), l=c(col)), flip))
def laser(im, x0, x1, y, col, at):
    p = im.load(); col = c(col); a, b = (x0, x1) if C.F is None else (None, None)
    if a is None:
        t = (4 * C.F + at) % 1; m = x0 + (x1 - x0) * t * 1.3; s = 1 if x1 > x0 else -1; a, b = sorted((max(min(x0, x1), min(max(x0, x1), m - 12 * s)), max(min(x0, x1), min(max(x0, x1), m))))
    for x in range(int(min(a, b)), int(max(a, b))):
        for j, v in ((-2, .25), (-1, .7), (0, 1), (1, .7), (2, .25)): p[x, y + j] = mix(p[x, y + j], WHITE if j == 0 else col, v)
def cover(im, x, y, col):
    """A lasertag wall with a glowing edge."""
    a = c(col); draw(im, lambda L: (L.rect(x, y, x + 11, y + 15, c('2c1a6c')), L.rect(x, y, x + 11, y + 1, a), L.rect(x, y, x + 1, y + 15, a), L.rect(x + 10, y, x + 11, y + 15, mix(a, INK, .35)), L.rect(x + 4, y + 5, x + 7, y + 6, a), L.rect(x + 4, y + 9, x + 7, y + 10, a)))
def dice(im, x, y, face, side, n):
    a, b = c(face), c(side); P = {5: ((3, 3), (9, 3), (6, 6), (3, 9), (9, 9)), 3: ((3, 3), (6, 6), (9, 9))}[n]
    draw(im, lambda L: (L.rect(x, y, x + 13, y + 13, a), L.rect(x, y, x + 13, y, mix(a, WHITE, .6)), L.rect(x, y + 12, x + 13, y + 13, b), L.rect(x + 12, y, x + 13, y + 13, b), [L.rect(x + i - 1, y + j - 1, x + i, y + j, WHITE) for i, j in P]))
def target(im, x, y):
    draw(im, lambda L: (L.rect(x + 5, y + 12, x + 6, y + 21, c('6c4cc8')), [L.ball(x + 5.5, y + 5.5, r, r, [c(k)] * 4) for r, k in ((6, 'ff4ca8'), (4.4, 'ffffff'), (3, 'ff4ca8'), (1.4, 'ffe070'))]))
def confetti(im):
    r = random.Random(3); col = ('ffe070', 'ff70d0', '60e0ff', 'ffffff', '8cf07c')
    for n in range(90):
        x, y = r.randrange(4, BW - 4), r.randrange(4, 196)
        if C.F is not None: x, y = x + sway(2, 2, x * .13), int(y + 196 * C.F) % 196
        k = c(r.choice(col)); im.putpixel((max(0, min(BW - 1, x)), y), k)
        if n % 3 == 0: im.putpixel((max(0, min(BW - 1, x + 1)), y), k)
def scene(full=False, things=True):
    """The picture, and the same without the trophy and things. Only x 96 to 256 is shown; nothing important crosses the folds at 128 and 224 in the lowest row."""
    C.BW, C.BH = S.BW, S.BH = W.W, W.H = BW, BH
    im = sky()
    for x, y, k, ramp, fl, at in ((40, 72, 1, W.DUSK, 0, 0), (100, 62, 2, W.ROSE, 0, .3), (206, 58, 2, W.ROSE, 1, .6), (282, 74, 1, W.DUSK, 1, .5), (150, 10, 1, W.LILAC, 0, .1)): W.cloud(im, x + sway(4, 1, at), y, k, ramp, bool(fl))
    for x, y, r, k, at in ((80, 82, 7, 'ffe070', .1), (272, 84, 7, '60e0ff', .6), (150, 44, 8, 'ff70d0', .35), (204, 42, 8, 'ffe070', .85)): C.fireworks(im, x, y, r, k, at)
    C.city(im, 190, 3, '2c1470 3c1c90 5830b8 9c74f0', ('ff9ce0', 'ffe490'), 24, 46, 0, 176, .4); C.city(im, 190, 12, '2c1470 3c1c90 5830b8 9c74f0', ('8ce8ff', 'ffe490'), 24, 46, 176, BW, .4)
    C.city(im, 200, 14, '1c0c54 2c1474 442498 7c50d8', ('ffe070', 'ff9ce0', '8ce8ff'), 14, 28, 0, BW, .6)
    W.bank(im, [(0, 200), (34, 198), (84, 201), (128, 204), (224, 203), (268, 200), (318, 198), (BW, 200)], cs('3c1c84 5428ac 7840d8 c090ff'), 4)
    back = im.copy(); confetti(back)
    if full:                                                       # both islands, and the guests on the ground
        C.planet(im, 16, 108, 11, ('14407c 1c84c0 34b8f0 a4ecf8', '1c2c84 3c5cd8 74a0ff d8e8ff', '14407c 28a0d8 5cdcff d4ffff')); C.planet(im, 336, 112, 10, ('7a1f58 c4483c ff8a3c ffc470', '8a3050 e07a4c ffc06c fff0b0', '6a1650 a83048 e85a48 ff9870'))
        # the islands: painting on the left, tic tac toe on the right
        a = sway(1, 2); b = sway(1, 2, .5)
        rock(im, 34, 93, 133 + a); easel(im, 37, 98 + a); C.who(im, 'dj', 79, 133 + a, True, pose='point')
        rock(im, 258, 317, 133 + b, grass=W.AQUA); tictac(im, 259, 92 + b); C.who(im, 'climber', 306, 133 + b, True, 'cheer' if C.on(4, 0, .5) else 'point')
        u = hop(6); C.who(im, 'winter', 15, 213 - hop(6, .5), pose='cheer'); target(im, 83, 192); laser(im, 73, 84, 198 - u, 'ff4ca8', 0); C.who(im, 'astro', 47, 214 - u, pose='point'); blaster(im, 61, 196 - u, 'ff4ca8')
        C.who(im, 'froggy', 272, 214 - hop(8)); C.who(im, 'star', 304, 213 - hop(6, .3), True); C.who(im, 'king', 336, 213 - hop(8, .5), True)
        for n, x in enumerate((262, 274, 286, 298, 310)): S.coin(im, x, 166 - round(6 * math.sin(math.pi * n / 4)) + sway(1, 4, n / 5))
    trophy(im, 72 + sway(1, 2, .25))
    if things: dice(im, 105, 206 - hop(4), 'ff4c78', 'b02c50', 5); S.box(im, 231, 207, 'ffc838', 'dd8f1e', 'ff4c98')
    confetti(im)
    return im.convert('RGB'), back.convert('RGB')

# --- the shape of the wall: how deep (z) every block of the round niche stands, from the left (x -3) to the right (x -13), y 14 down to 8; None = wood of the arch
DEEP = [[int(v) if v != '.' else None for v in r.split()] for r in ('. . . . 42 42 42 . . . .', '. . . 43 43 43 43 43 . . .', '42 42 43 43 44 44 44 43 43 42 42',
        '42 43 43 44 44 44 44 44 43 43 42', '42 43 43 44 44 44 44 44 43 43 42', '42 43 43 44 44 44 44 44 43 43 42', '42 43 43 43 44 44 44 43 43 43 42')]
# Three versions with the same place and size, so the display on the server only needs another item: the deep middle (5 x 6 blocks), only the flat back wall in the shape of the round (the owner's choice), the whole wall
KEEPS = {'games_wall': {(k, r) for r in range(1, 7) for k in range(3, 8)}, 'games_wall_round': {(k, r) for r in range(2, 7) for k in range(3, 8)}, 'games_wall_full': {(k, r) for r in range(7) for k in range(11) if DEEP[r][k]}}
def sides(KEEP):
    """The faces between two blocks of different depth: (column, row of the deep block, towards which side the other one stands out)."""
    out = []
    for r in range(7):
        for k in range(11):
            for a, b in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                i, j = k + a, r + b
                if (k, r) in KEEP and 0 <= i < 11 and 0 <= j < 7 and DEEP[j][i] and DEEP[j][i] < DEEP[r][k]: assert DEEP[r][k] - DEEP[j][i] == 1; out.append((k, r, (a, b)))
    return out
def layout(name):
    """What to show: the blocks, the faces of the steps, their pieces in the sheet, and the cut-out of the picture."""
    keep = KEEPS[name]; side = [] if name.endswith('round') else sides(keep);   # round: only the flat back wall, nothing on the steps around it
    tiles = sorted({q[:2] for q in side}); xs, ys = [k for k, _ in keep], [r for _, r in keep]
    x0, y0, w, h = min(xs) * 32, min(ys) * 32, (max(xs) - min(xs) + 1) * 32, (max(ys) - min(ys) + 1) * 32; n = w // 32
    return keep, side, tiles, x0, y0, w, h, h + 32 * -(-len(tiles) // n), n
def sheet(a):
    """The picture; below it the pieces for the sides of the steps: what is next to them, without the trophy and a bit darker."""
    name, C.F = a; _, _, TILES, X0, Y0, SW, PH, SH, N = layout(name); im, back = scene(name.endswith('full'), not name.endswith('round')); o = Image.new('RGB', (SW, SH)); o.paste(im.crop((X0, Y0, X0 + SW, Y0 + PH)), (0, 0)); back = back.point(lambda v: round(v * .74))
    for n, (k, r) in enumerate(TILES): o.paste(back.crop((k * 32, r * 32, k * 32 + 32, r * 32 + 32)), (n % N * 32, PH + n // N * 32))
    return o
GAP, SCALE, POS = .02, 4, (-7.5, 11.5, 42.5)                       # in front of the blocks; the item display: size and place, yaw 180
def model(name):
    KEEP, SIDES, TILES, X0, Y0, SW, PH, SH, N = layout(name)
    m = lambda p: [round(8 + (v - o) * 16 / SCALE, 4) for v, o in zip(p, POS)]
    uv = lambda x0, y0, x1, y1: [round(v * 16 / s, 4) for v, s in zip((x0, y0, x1, y1), (SW, SH, SW, SH))]
    el = []; add = lambda lo, hi, face, q: el.append({'from': m(lo), 'to': m(hi), 'shade': False, 'shade_direction_override': 'up', 'light_emission': 15, 'faces': {face: {'uv': q, 'texture': '#0', 'tintindex': 0}}})
    for r in range(7):
        for k in range(11):
            d = 44 if name.endswith('round') else DEEP[r][k]             # the corners of the round are stairs: the back wall shows through their steps
            if (k, r) not in KEEP: continue
            x, y = -3 - k, 14 - r; g = lambda a, b: GAP if (k + a, r + b) in {(i, j) for i, j, (p, q) in SIDES if (i + p, j + q) == (k, r)} else 0
            add((x - g(1, 0), y - g(0, 1), d - GAP), (x + 1 + g(-1, 0), y + 1 + g(0, -1), d - GAP), 'north', uv(k * 32 - X0, r * 32 - Y0, k * 32 + 32 - X0, r * 32 + 32 - Y0))
    for k, r, (a, b) in SIDES:
        n = TILES.index((k, r)); u, v = n % N * 32, PH + n // N * 32; q = uv(u + 32, v, u, v + 32); x, y, d = -3 - k, 14 - r, DEEP[r][k] - GAP
        e = lambda i, j: 0 if (k + i, r + j, (a, b)) in {(*p[:2], p[2]) for p in SIDES} else GAP   # a bit longer at its ends, or a dark line shows where two steps meet
        if a: X = x + 1 - GAP if a < 0 else x + GAP; add((X, y - e(0, 1), d - 1), (X, y + 1 + e(0, -1), d), 'west' if a < 0 else 'east', q)
        else: Y = y + 1 - GAP if b < 0 else y + GAP; add((x - e(1, 0), Y, d - 1), (x + 1 + e(-1, 0), Y, d), 'down' if b < 0 else 'up', q)
    return {'textures': {'0': f'clubtopia:{item(name)}', 'particle': f'clubtopia:{item(name)}'}, 'elements': el}
def main():
    """Writes the moving picture, the model in the shape of the niche and the item; the tint gives full light, see lobby_corners.py."""
    A = C.A; dump = lambda q, f: C.json.dump(q, open(A + f, 'w'), indent=2)
    with C.Pool() as pool:
        for name in KEEPS:
            fr = pool.map(sheet, [(name, i / C.FRAMES) for i in range(C.FRAMES)], 2); w, h = fr[0].size; o = Image.new('RGB', (w, h * C.FRAMES))
            for i, q in enumerate(fr): o.paste(q, (0, h * i))
            o.save(f'{A}textures/{item(name)}.png', optimize=True); dump({'animation': {'width': w, 'height': h, 'frametime': C.TICKS}}, f'textures/{item(name)}.png.mcmeta'); dump(model(name), f'models/{item(name)}.json')
            dump({'model': {'type': 'minecraft:model', 'model': f'clubtopia:{item(name)}', 'tints': [{'type': 'minecraft:constant', 'value': 0xFDFEFD}]}}, f'items/{name}.json')
if __name__ == '__main__':
    if len(sys.argv) > 1: C.F = float(sys.argv[2]) if len(sys.argv) > 2 else None; scene()[0].save(sys.argv[1], optimize=True)
    else: main()
