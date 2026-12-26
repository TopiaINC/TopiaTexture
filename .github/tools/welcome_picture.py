#!/usr/bin/env python3
"""The picture on the wall behind the entrance: 5 x 4 blocks, 160 x 128 (the four corners, 32 x 16, sit behind half blocks).

    python3 .github/tools/welcome_picture.py [file.png]
"""
import json, math, sys
from PIL import Image
import selector as S
W, c, cs, mix, INK, WHITE = S.W, S.c, S.cs, S.mix, S.INK, S.WHITE
BW, BH = S.BW, S.BH = 160, 128; CX, BY = 79.5, 17
def ball(im):
    L = W.Layer(); r = 13
    for y in range(-r, r + 1):
        for x in range(-r, r + 1):
            if x * x + y * y <= r * r + 4:
                j = (y + r) // 4; half = max(1, math.sqrt(max(1, r * r - (j * 4 + 2 - r) ** 2))); t = math.asin(max(-1, min(1, x / (half + 1)))) / math.pi * 8; i = math.floor(t)
                t2 = math.asin(max(-1, min(1, (x + 1) / (half + 1)))) / math.pi * 8; v = .66 - .3 * (x + y) / r + .55 * (W.h(5, i + 20, j + 20) - .5); q = cs('6a34b8 9450e0 c890ff f0d0ff ffffff')[max(0, min(4, int(v * 5)))]
                L.px(80 + x, BY + y, mix(q, c('4c1c90'), .6) if (y + r) % 4 == 3 or math.floor(t2) != i else q)
    L.rect(79, 0, 80, BY - r, c('8c78c0')); W.put(im, L.ink(INK))
    p = im.load()
    for x, y, k in ((72, 11, 3), (87, 21, 2)):
        for d in range(-k, k + 1): p[x + d, y] = WHITE; p[x, y + d] = WHITE
def lamp(im, x, y):
    import tall_blocks as T
    q = T.lava(.62)[0].resize((16, 48), Image.BOX); L = W.Layer(); L.rect(x, y, x + 15, y + 47, INK); W.put(im, L.ink(INK)); S.stick(im, q.convert('RGBA'), x, y)
def speaker(im, x, y):
    import tall_blocks as T
    q = T.speaker(.55)[0].crop((0, 32, 32, 96)).resize((22, 44), Image.BOX); L = W.Layer(); L.rect(x, y, x + 21, y + 43, INK); W.put(im, L.ink(INK)); S.stick(im, q.convert('RGBA'), x, y)
def draw():
    im = Image.new('RGBA', (W.W, W.H)); p = im.load(); ray = cs('4c1494 7c1cb4 b428c0 e044b8'); dark = cs('34107c 5c18a0 9420b0 c434ac'); hz = 88
    for y in range(BH):
        for x in range(BW):
            if y < hz:                                                 # rays from the ball
                a = (math.atan2(y - BY, x - CX) / math.pi * 12) % 2 < 1; t = math.hypot(x - CX, (y - BY) * 1.1) / 88 * 3.2 + (.25 if (x + y) % 2 else 0); p[x, y] = (ray if a else dark)[max(0, 3 - min(3, int(t)))]
            else:                                                      # dance floor
                k = (y - hz + 5) / 5; u, v = (x - CX) / k / 4.4, 26 / k; t = (math.floor(u + .5) + math.floor(v)) % 3; near = (y - hz) / (BH - hz)
                p[x, y] = mix(mix((c('ff5cc8'), c('8c38f0'), c('38c4f4'))[t], c('24084c'), .5 - .28 * near), INK, .12 if y == hz else 0)
    for n in range(46):                                                # confetti
        x, y = int(W.h(77, n, 1) * BW), int(W.h(77, n, 2) * 84); q = cs('ffe05c 5cf0ff ff8ce0 ffffff 7cff9c')[n % 5]
        for a, b in (((0, 0), (1, 0)), ((0, 0), (0, 1)), ((0, 0),))[n % 3]:
            if x + a < BW: p[x + a, y + b] = q
    ball(im); speaker(im, 2, 54); speaker(im, BW - 24, 54); lamp(im, 31, 44); lamp(im, BW - 47, 44)
    S.title(im, 'WELCOME', 2, 'ffffff fff4b0 ffd84c ffa428', '7a1c5c b82c84', 4, -22)
    for n, x, g, fl in (('climber', 68, 101, False), ('dj', 116, 102, True), ('astro', 20, 109, False), ('froggy', 141, 110, True), ('party', 48, 119, False), ('star', 97, 121, True)): S.who(im, n, x, g, fl)
    q = Image.new('RGBA', (BW, BH)); q.paste(im.crop((0, 0, BW, BH))); return q
def main():
    q = draw()
    if len(sys.argv) > 1: return q.save(sys.argv[1])
    A = 'assets/clubtopia/'; q.save(A + 'textures/item/welcome_picture.png', optimize=True); f = lambda u: {'uv': u, 'texture': '#0'}
    json.dump({'textures': {'0': 'clubtopia:item/welcome_picture', 'particle': 'clubtopia:item/welcome_picture'}, 'elements': [{'from': [-12, -8, 8], 'to': [28, 24, 8], 'faces': {'south': f([0, 0, 16, 16]), 'north': f([0, 0, 16, 16])}}]}, open(A + 'models/item/welcome_picture.json', 'w'), indent=2)
    json.dump({'model': {'type': 'minecraft:model', 'model': 'clubtopia:item/welcome_picture'}}, open(A + 'items/welcome_picture.json', 'w'), indent=2)
if __name__ == '__main__': main()
