#!/usr/bin/env python3
"""The player card of Laser Tag (LaserTagScoreboard): one panel per team and the icons in front of the numbers;
and the health bars over the heads and above the hotbar (LaserTagHealth).

    python3 .github/tools/lasertag_card.py

150 x 75 units, two pixels per unit. The game draws on top of it, in units from the corner of the panel: the name at
y 6-13, the numbers and icons at y 21, 40 and 59 (10 high, icons at x 66, numbers end at x 138), the figure at x 14-52, y 22-72."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from badges import TEAMS, icon
from PIL import Image
OUT = 'assets/minecraft/textures/clubtopia/lasertag/'
rgb = lambda s, a=255: tuple(bytes.fromhex(s)) + (a,)
mix = lambda a, b, t: tuple(round(x + (y - x) * t) for x, y in zip(a[:3], b[:3])) + (255,)
INK, BODY, BODY2, SLOT = rgb('0c0618'), rgb('241a3c'), rgb('1a122e'), rgb('0e081c')
# light, main, dark, deep
TEAM = [('ff9c98', 'f0464c', 'a81c34', '4a0c20'), ('9cbcff', '4c7cff', '2444b8', '101c58'), ('8cf0a0', '2eb85c', '187848', '08341f'), ('dcb0ff', 'a45cf4', '6828b4', '2c1058')]
STAT = [('9cf08c', '3cb048', '1c6c34'), ('ff9c88', 'e04838', '901c28'), ('ffe884', 'f0a820', 'a85c10')]
def rect(p, x0, y0, x1, y1, c):
    for y in range(y0, y1):
        for x in range(x0, x1): p[x, y] = c
def box(p, x0, y0, x1, y1, fill, top, bottom, edge=INK):
    """A box with an edge of one unit, cut corners, a light line on top and a dark one below. fill is a colour or f(x, y)."""
    for y in range(y0, y1, 2):
        for x in range(x0, x1, 2):
            ex, ey = x in (x0, x1 - 2), y in (y0, y1 - 2)
            if ex and ey: continue
            c = edge if ex or ey else top if y == y0 + 2 else bottom if y == y1 - 4 else fill(x, y) if callable(fill) else fill
            rect(p, x, y, x + 2, y + 2, c)
def panel(n):
    light, main, dark, deep = map(rgb, TEAM[n]); im = Image.new('RGBA', (300, 150)); p = im.load()
    box(p, 0, 0, 300, 150, lambda x, y: mix(BODY, BODY2, y / 150), rgb('4a3a70'), rgb('100a20'))
    # header in the team's colour, with a slanted end behind the gem
    def head(x, y): return mix(main, dark, max(0, min(1, (x + y * .5 - 60) / 200))) if x + y * .5 < 262 else mix(dark, deep, .35)
    box(p, 4, 4, 296, 32, head, light, deep)
    # the window behind the figure: light beams in the team's colour, and a floor
    def window(x, y):
        t = (y - 36) / 106; c = mix(deep, SLOT, t * .55)
        for a, w in ((30, 9), (74, 12), (112, 7)):
            if abs(x - a - (y - 36) * .28) < w: c = mix(c, main, .34 * (1 - t * .8))
        if y > 130: c = mix(dark, SLOT, .35) if (x // 8 + y // 4) % 2 else mix(deep, SLOT, .3)
        return c
    box(p, 10, 36, 120, 144, window, mix(deep, main, .45), deep, edge=INK)
    for x in range(12, 118, 2): rect(p, x, 142, x + 2, 144, mix(main, dark, .3))
    for k, (l, m, d) in enumerate(STAT):
        l, m, d = map(rgb, (l, m, d)); y = 37 + 38 * k
        y -= y % 2
        box(p, 126, y, 290, y + 32, SLOT, rgb('080412'), rgb('2c2248'))
        box(p, 126, y, 158, y + 32, lambda x, v, y=y: mix(m, d, (v - y) / 32), l, mix(d, INK, .35))
    gem = icon(*TEAMS[n][1:3]) if len(TEAMS[n]) > 2 else None
    g = gem.resize((gem.width, gem.height), 0); im.alpha_composite(g, (290 - 6 - g.width, 4 + (28 - g.height) // 2)); return im
W, S = rgb('ffffff'), rgb('d8d0ec')
ICONS = [  # 20 x 20 each, drawn as 10 x 10: a crosshair, a skull, a star
 None,
 '..wwwwww.. .wwwwwwww. wwwwwwwwww wkkwwwwkkw wkkkwwkkkw wwwwkkwwww .wwwwwwww. ..wwwwww.. ..wkwwkw.. ..wkwwkw..',
 '....ww.... ....ww.... ...wwww... wwwwwwwwww .wwwwwwww. ..wwwwww.. ..wwwwww.. .wwwwwwww. .www..www. .w......w.']
def icons():
    im = Image.new('RGBA', (60, 20)); p = im.load()
    for y in range(20):                                  # the crosshair, round, so drawn in single pixels
        for x in range(20):
            a, b = abs(x - 9.5), abs(y - 9.5); d = (a * a + b * b) ** .5
            if 5 < d < 7.6 or d < 2 or (min(a, b) < 1 and 4 < max(a, b)): p[x, y] = W if y < 13 else S
    for n, rows in enumerate(ICONS):
        if not rows: continue
        g = rows.split(); c = {'w': W, 'k': INK, 'r': W}
        for y in range(10):
            for x in range(10):
                if g[y][x] != '.': rect(p, n * 20 + x * 2, y * 2, n * 20 + x * 2 + 2, y * 2 + 2, c[g[y][x]] if y < 7 or g[y][x] == 'k' else S)
    return im
STEPS = 40
def bar(w, h, x0, x1, y0, y1, step, px, heart=False):
    """A health bar with step of STEPS filled, on a dark plate with cut corners. px is one drawn pixel."""
    im = Image.new('RGBA', (w, h)); p = im.load(); full = x0 + (x1 - x0) * step // STEPS; low = step <= STEPS // 4
    top, main, dark = map(rgb, ('ff8a94', 'f04c60', 'c02c44') if not low else ('ff7070', 'e02828', '8c1024'))
    for y in range(h):
        for x in range(w):
            u, v = x // px, y // px; W2, H2 = w // px, h // px
            if u in (0, W2 - 1) and v in (0, H2 - 1): continue
            c = INK if u in (0, W2 - 1) or v in (0, H2 - 1) else BODY2
            if heart and v == 1 and 0 < u < W2 - 1: c = rgb('4a3a70')
            if x0 <= x < x1 and y0 <= y < y1:
                t = (y - y0) // px; n = (y1 - y0) // px
                if x < full: c = top if t == 0 else dark if t >= n - max(1, n // 3) else main
                else: c = rgb('3a1420') if t else rgb('240a14')
                if heart and (x - x0) % ((x1 - x0) // 10) == 0 and x > x0: c = mix(c, INK, .55)
            p[x, y] = c
    if heart:
        for y, r in enumerate('.oo...oo. owwo.oaao owaaoaaao oaaaaaabo oaaaaabbo .oaaabbo. ..oabbo.. ...obo... ....o....'.split()):
            for x, v in enumerate(r):
                if v != '.': p[5 + x, 4 + y] = dict(o=INK, w=rgb('ffffff'), a=main if step else rgb('504864'), b=dark if step else rgb('383048'))[v]
    return im
def bars(name, w, h, *a, **k):
    """One picture per step, under each other, from empty to full."""
    o = Image.new('RGBA', (w, h * (STEPS + 1)))
    for n in range(STEPS + 1): o.paste(bar(w, h, *a, n, **k), (0, h * n))
    o.save(OUT + name, optimize=True)
HEART = '.oo...oo. oaao.oaao owwaoaaao owaaaaaao oaaaaaabo .oaaabbo. ..oabbo.. ...obo... ....o....'.split()
def own():
    """The player's own health: a heart, without a box around it, and a line in eleven parts over the hotbar.
    It stops where the straight top edge of the hotbar stops (x 178), not at its outermost pixel: that looked too long."""
    o = Image.new('RGBA', (182, 9 * (STEPS + 1)))
    ink, empty = rgb('3a0818'), rgb('5c2034')
    for n in range(STEPS + 1):
        a, b = map(rgb, ('ff6c7c', 'ee4058') if n > STEPS // 4 else ('ff4848', 'c81c30'))
        for y in range(6):
            for x in range(166):
                if x in (0, 165) and y in (0, 5): continue
                line = y in (0, 5) or x % 15 == 0
                o.putpixel((13 + x, 9 * n + 2 + y), ink if line else (a if y < 3 else b) if (x - 1) * STEPS < 164 * n else empty)
        o.putpixel((180, 9 * n), (0, 0, 0, 1))            # not visible; keeps the width, and with it the centre
        for y, r in enumerate(HEART):
            for x, v in enumerate(r):
                if v != '.': o.putpixel((1 + x, 9 * n + y), dict(o=ink, a=a if n else empty, b=b if n else empty, w=rgb('ffc4cc') if n else empty)[v])
    o.save(OUT + 'health_hud.png', optimize=True)
if __name__ == '__main__':
    bars('health_head.png', 88, 14, 4, 84, 4, 10, px=2)              # over a player's head, 44 x 7 units
    own()
    o = Image.new('RGBA', (300, 600))
    for n in range(4): o.paste(panel(n), (0, 150 * n))
    o.save(OUT + 'cards.png', optimize=True); icons().save(OUT + 'card_icons.png', optimize=True)
