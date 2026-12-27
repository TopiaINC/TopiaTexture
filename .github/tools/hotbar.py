#!/usr/bin/env python3
"""The hotbar: nine rounded dance floor tiles from cyan to pink, the selected slot, and the slot for the other hand.

    python3 .github/tools/hotbar.py

Two pixels per unit. The game puts the item of slot n at x 3 + 20n, y 3 (16 x 16), and the selected slot from one unit left of and above it."""
import json, sys
from PIL import Image
OUT = 'assets/minecraft/textures/gui/sprites/hud/'
rgb = lambda s, a=255: tuple(bytes.fromhex(s)) + (a,)
mix = lambda a, b, t: tuple(round(x + (y - x) * t) for x, y in zip(a, b))
INK, BODY, LINE, DEEP = rgb('0c0618'), rgb('2a1f48'), rgb('5a4890'), rgb('150d28')
HUES = ['30d0f8', '3ca4fc', '5480ff', '7468ff', '9458fc', 'b44cf4', 'd446e4', 'f044cc', 'ff50ac']
def inside(x, y, x0, y0, x1, y1, r):
    """In a box with corners cut in steps of r."""
    a, b = min(x - x0, x1 - 1 - x), min(y - y0, y1 - 1 - y)
    return a >= 0 and b >= 0 and a + b >= r
def tile(p, x0, y0, hue):
    """One slot, 18 x 18 units: a coloured rim that is light on top, and a dark middle with a soft checker, so that items stay clear."""
    c = rgb(hue); light, dark = mix(c, rgb('ffffff'), .55), mix(c, INK, .55)
    for y in range(y0, y0 + 36):
        for x in range(x0, x0 + 36):
            if not inside(x, y, x0, y0, x0 + 36, y0 + 36, 4): continue
            v = (y - y0) / 36
            if not inside(x, y, x0 + 2, y0 + 2, x0 + 34, y0 + 34, 4): k = light if y < y0 + 2 else mix(c, dark, v)
            else:
                k = mix(DEEP, c, .10 + .16 * v)
                if ((x - x0 - 2) // 8 + (y - y0 - 2) // 8) % 2: k = mix(k, c, .07)
                if y < y0 + 4: k = mix(INK, k, .4)
            p[x, y] = k[:3] + (255,)
    for x in range(x0 + 12, x0 + 24):                    # the light of the tile, on its lower rim
        for y in (y0 + 34, y0 + 35): p[x, y] = light if y == y0 + 34 else c
def plate(p, w, h):
    for y in range(h):
        for x in range(w):
            if not inside(x, y, 0, 0, w, h, 6): continue
            if not inside(x, y, 2, 2, w - 2, h - 2, 5): c = INK
            elif not inside(x, y, 4, 4, w - 4, h - 4, 4): c = LINE if y < 4 else mix(LINE, INK, .3 + .5 * y / h)
            else: c = BODY
            p[x, y] = c[:3] + (255,)
def hotbar():
    im = Image.new('RGBA', (364, 44)); p = im.load(); plate(p, 364, 44)
    for n, hue in enumerate(HUES): tile(p, 4 + 40 * n, 4, hue)
    return im
def offhand(left):
    """29 x 24 units; the slot starts at x 0 on the left side and x 7 on the right side, one unit down."""
    s = Image.new('RGBA', (44, 44)); p = s.load(); plate(p, 44, 44); tile(p, 4, 4, HUES[0 if left else 8])
    im = Image.new('RGBA', (58, 48)); im.paste(s, (0 if left else 14, 2)); return im
RING = [rgb(c) for c in ('fff4ff', 'ff9cec', 'ff5cd8', 'b45cff', '5ca8ff', '7cf0ff', 'b45cff', 'ff5cd8', 'ff9cec')]
FRAMES = 12
def selection(f):
    """A bright frame, two units wide, whose colours run around; sparkles take turns at the corners."""
    im = Image.new('RGBA', (48, 46)); p = im.load()
    import math
    for y in range(46):
        for x in range(48):
            if not inside(x, y, 0, 0, 48, 46, 6) or inside(x, y, 8, 8, 40, 40, 6): continue
            if not inside(x, y, 2, 2, 46, 44, 6) or inside(x, y, 6, 6, 42, 42, 7): p[x, y] = INK; continue
            t = ((math.atan2(y - 23, x - 24) / math.tau + f / FRAMES) % 1) * len(RING); a = RING[int(t) % len(RING)]; b = RING[(int(t) + 1) % len(RING)]
            c = mix(a, b, round(t % 1 * 3) / 3)
            if not inside(x, y, 4, 4, 44, 42, 5) and y < 23: c = mix(c, rgb('ffffff'), .45)
            p[x, y] = c[:3] + (255,)
    for k, (cx, cy) in enumerate(((5, 5), (42, 40), (42, 5), (5, 40))):
        s = (f - k * 3) % FRAMES
        if s < 3:
            r = (2, 4, 2)[s]
            for d in range(-r, r + 1):
                for q in ((cx + d, cy), (cx, cy + d)):
                    if 0 <= q[0] < 48 and 0 <= q[1] < 46: p[q] = rgb('ffffff')
    return im
if __name__ == '__main__':
    hotbar().save(OUT + 'hotbar.png', optimize=True)
    offhand(True).save(OUT + 'hotbar_offhand_left.png', optimize=True); offhand(False).save(OUT + 'hotbar_offhand_right.png', optimize=True)
    o = Image.new('RGBA', (48, 46 * FRAMES))
    for f in range(FRAMES): o.paste(selection(f), (0, 46 * f))
    o.save(OUT + 'hotbar_selection.png', optimize=True)
    json.dump({'animation': {'width': 48, 'height': 46, 'frametime': 3}}, open(OUT + 'hotbar_selection.png.mcmeta', 'w'), indent=2)
