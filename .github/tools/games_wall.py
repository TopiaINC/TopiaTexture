#!/usr/bin/env python3
"""Draws the picture behind the GAMES sign in the lobby: a trophy over the city. The niche is 11 x 7 blocks, 32 px to a block; the picture fills the middle 5 x 6. Run from the pack root.

    python3 .github/tools/games_wall.py [file.png [moment 0..1]]

It follows the round, stepped wall of the niche: one item model with a piece for every block and for the sides of the steps.
Without a file name it writes the moving picture, the model and the item for the pack.
"""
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
def dice(im, x, y, face, side, n):
    a, b = c(face), c(side); P = {5: ((3, 3), (9, 3), (6, 6), (3, 9), (9, 9)), 3: ((3, 3), (6, 6), (9, 9))}[n]
    draw(im, lambda L: (L.rect(x, y, x + 13, y + 13, a), L.rect(x, y, x + 13, y, mix(a, WHITE, .6)), L.rect(x, y + 12, x + 13, y + 13, b), L.rect(x + 12, y, x + 13, y + 13, b), [L.rect(x + i - 1, y + j - 1, x + i, y + j, WHITE) for i, j in P]))
def confetti(im):
    r = random.Random(3); col = ('ffe070', 'ff70d0', '60e0ff', 'ffffff', '8cf07c')
    for n in range(90):
        x, y = r.randrange(4, BW - 4), r.randrange(4, 196)
        if C.F is not None: x, y = x + sway(2, 2, x * .13), int(y + 196 * C.F) % 196
        k = c(r.choice(col)); im.putpixel((max(0, min(BW - 1, x)), y), k)
        if n % 3 == 0: im.putpixel((max(0, min(BW - 1, x + 1)), y), k)
def scene():
    """The picture, and the same without the trophy and things. Only x 96 to 256 is shown; nothing important crosses the folds at 128 and 224 in the lowest row."""
    C.BW, C.BH = S.BW, S.BH = W.W, W.H = BW, BH
    im = sky()
    for x, y, k, ramp, fl, at in ((40, 72, 1, W.DUSK, 0, 0), (100, 62, 2, W.ROSE, 0, .3), (206, 58, 2, W.ROSE, 1, .6), (282, 74, 1, W.DUSK, 1, .5), (150, 10, 1, W.LILAC, 0, .1)): W.cloud(im, x + sway(4, 1, at), y, k, ramp, bool(fl))
    for x, y, r, k, at in ((80, 82, 7, 'ffe070', .1), (272, 84, 7, '60e0ff', .6), (150, 44, 8, 'ff70d0', .35), (204, 42, 8, 'ffe070', .85)): C.fireworks(im, x, y, r, k, at)
    C.city(im, 190, 3, '2c1470 3c1c90 5830b8 9c74f0', ('ff9ce0', 'ffe490'), 24, 46, 0, 176, .4); C.city(im, 190, 12, '2c1470 3c1c90 5830b8 9c74f0', ('8ce8ff', 'ffe490'), 24, 46, 176, BW, .4)
    C.city(im, 200, 14, '1c0c54 2c1474 442498 7c50d8', ('ffe070', 'ff9ce0', '8ce8ff'), 14, 28, 0, BW, .6)
    W.bank(im, [(0, 200), (34, 198), (84, 201), (128, 204), (224, 203), (268, 200), (318, 198), (BW, 200)], cs('3c1c84 5428ac 7840d8 c090ff'), 4)
    back = im.copy(); confetti(back)
    trophy(im, 72 + sway(1, 2, .25))
    dice(im, 105, 206 - hop(4), 'ff4c78', 'b02c50', 5); S.box(im, 231, 207, 'ffc838', 'dd8f1e', 'ff4c98')
    confetti(im)
    return im.convert('RGB'), back.convert('RGB')

# --- the shape of the wall: how deep (z) every block of the round niche stands, from the left (x -3) to the right (x -13), y 14 down to 8; None = wood of the arch
DEEP = [[int(v) if v != '.' else None for v in r.split()] for r in ('. . . . 42 42 42 . . . .', '. . . 43 43 43 43 43 . . .', '42 42 43 43 44 44 44 43 43 42 42',
        '42 43 43 44 44 44 44 44 43 43 42', '42 43 43 44 44 44 44 44 43 43 42', '42 43 43 44 44 44 44 44 43 43 42', '42 43 43 43 44 44 44 43 43 43 42')]
KEEP = {(k, r) for r in range(1, 7) for k in range(3, 8)}          # only the deep middle, 5 x 6 blocks: the owner wants the rest of the wall plain
def sides():
    """The faces between two blocks of different depth: (column, row of the deep block, towards which side the other one stands out)."""
    out = []
    for r in range(7):
        for k in range(11):
            for a, b in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                i, j = k + a, r + b
                if (k, r) in KEEP and 0 <= i < 11 and 0 <= j < 7 and DEEP[j][i] and DEEP[j][i] < DEEP[r][k]: assert DEEP[r][k] - DEEP[j][i] == 1; out.append((k, r, (a, b)))
    return out
SIDES = sides(); TILES = sorted({q[:2] for q in SIDES}); X0, Y0, SW, PH = 96, 32, 160, 192; SH = PH + 32 * -(-len(TILES) // 5)
def sheet(f):
    """The picture; below it the pieces for the sides of the steps: what is next to them, without the trophy and a bit darker."""
    C.F = f; im, back = scene(); o = Image.new('RGB', (SW, SH)); o.paste(im.crop((X0, Y0, X0 + SW, BH)), (0, 0)); back = back.point(lambda v: round(v * .74))
    for n, (k, r) in enumerate(TILES): o.paste(back.crop((k * 32, r * 32, k * 32 + 32, r * 32 + 32)), (n % 5 * 32, PH + n // 5 * 32))
    return o
GAP, SCALE, POS = .02, 4, (-7.5, 11.5, 42.5)                       # in front of the blocks; the item display: size and place, yaw 180
def model():
    m = lambda p: [round(8 + (v - o) * 16 / SCALE, 4) for v, o in zip(p, POS)]
    uv = lambda x0, y0, x1, y1: [round(v * 16 / s, 4) for v, s in zip((x0, y0, x1, y1), (SW, SH, SW, SH))]
    el = []; add = lambda lo, hi, face, q: el.append({'from': m(lo), 'to': m(hi), 'shade': False, 'light_emission': 15, 'faces': {face: {'uv': q, 'texture': '#0', 'tintindex': 0}}})
    for r in range(7):
        for k in range(11):
            d = DEEP[r][k]
            if (k, r) not in KEEP: continue
            x, y = -3 - k, 14 - r; g = lambda a, b: GAP if (k + a, r + b) in {(i, j) for i, j, (p, q) in SIDES if (i + p, j + q) == (k, r)} else 0
            add((x - g(1, 0), y - g(0, 1), d - GAP), (x + 1 + g(-1, 0), y + 1 + g(0, -1), d - GAP), 'north', uv(k * 32 - X0, r * 32 - Y0, k * 32 + 32 - X0, r * 32 + 32 - Y0))
    for k, r, (a, b) in SIDES:
        n = TILES.index((k, r)); u, v = n % 5 * 32, PH + n // 5 * 32; q = uv(u + 32, v, u, v + 32); x, y, d = -3 - k, 14 - r, DEEP[r][k] - GAP
        if a: X = x + 1 - GAP if a < 0 else x + GAP; add((X, y, d - 1), (X, y + 1, d), 'west' if a < 0 else 'east', q)
        else: Y = y + 1 - GAP if b < 0 else y + GAP; add((x, Y, d - 1), (x + 1, Y, d), 'down' if b < 0 else 'up', q)
    return {'textures': {'0': 'clubtopia:item/games_wall', 'particle': 'clubtopia:item/games_wall'}, 'elements': el}
def main():
    """Writes the moving picture, the model in the shape of the niche and the item; the tint gives full light, see lobby_corners.py."""
    with C.Pool() as pool: fr = pool.map(sheet, [i / C.FRAMES for i in range(C.FRAMES)], 2)
    o = Image.new('RGB', (SW, SH * C.FRAMES)); A = C.A
    for i, q in enumerate(fr): o.paste(q, (0, SH * i))
    o.save(f'{A}textures/item/games_wall.png', optimize=True); dump = lambda q, f: C.json.dump(q, open(A + f, 'w'), indent=2)
    dump({'animation': {'width': SW, 'height': SH, 'frametime': C.TICKS}}, 'textures/item/games_wall.png.mcmeta'); dump(model(), 'models/item/games_wall.json')
    dump({'model': {'type': 'minecraft:model', 'model': 'clubtopia:item/games_wall', 'tints': [{'type': 'minecraft:constant', 'value': 0xFDFEFD}]}}, 'items/games_wall.json')
if __name__ == '__main__':
    if len(sys.argv) > 1: C.F = float(sys.argv[2]) if len(sys.argv) > 2 else None; scene()[0].save(sys.argv[1], optimize=True)
    else: main()
