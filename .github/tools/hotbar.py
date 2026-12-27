#!/usr/bin/env python3
"""The hotbar: nine flat square slots, the selected slot, and the slot for the other hand. Simple on purpose: only the selected slot has a colour.

    python3 .github/tools/hotbar.py [--filled]

One pixel per unit, like the game's own. The item of slot n is at x 3 + 20n, y 3 (16 x 16); the selected slot starts one unit left of and above the bar.
--filled makes the selected slot a full pink tile instead of a frame whose colours run around."""
import json, math, os, sys
from PIL import Image
OUT = 'assets/minecraft/textures/gui/sprites/hud/'
rgb = lambda s, a=255: tuple(bytes.fromhex(s)) + (a,)
mix = lambda a, b, t: tuple(round(x + (y - x) * t) for x, y in zip(a, b))
INK, RIM, UPPER, LOWER = rgb('120a22'), rgb('54468a'), rgb('2c2350'), rgb('3a2f66')
def slot(p, x0, y0):
    """20 x 20: a thin light rim and two flat halves."""
    for y in range(20):
        for x in range(20):
            edge = x in (0, 19) or y in (0, 19)
            p[x0 + x, y0 + y] = RIM if edge else UPPER if y < 10 else LOWER
def hotbar():
    im = Image.new('RGBA', (182, 22), INK); p = im.load()
    for n in range(9): slot(p, 1 + 20 * n, 1)
    for n in range(1, 9):                                   # one dark line between two slots
        for y in range(1, 21): p[20 * n, y] = p[20 * n + 1, y] = INK
    return im
def offhand(left):
    s = Image.new('RGBA', (22, 22), INK); slot(s.load(), 1, 1)
    im = Image.new('RGBA', (29, 24)); im.paste(s, (0 if left else 7, 1)); return im
RING = [rgb(c) for c in ('ff9cec', 'ff5cd8', 'b45cff', '5ca8ff', '7cf0ff', '5ca8ff', 'b45cff', 'ff5cd8')]
FRAMES = 16
def selection(f, filled):
    im = Image.new('RGBA', (24, 23)); p = im.load()
    for y in range(23):
        for x in range(24):
            d = min(x, 23 - x, y, 22 - y)
            if filled:
                p[x, y] = INK if d == 0 else rgb('ffa4ec') if y == 1 else rgb('b0288c') if y == 21 else rgb('f04cc4') if y < 12 else rgb('dc38b0')
            elif d < 4:
                t = ((math.atan2(y - 11, x - 11.5) / math.tau + f / FRAMES) % 1) * 8; c = mix(RING[int(t) % 8], RING[(int(t) + 1) % 8], round(t % 1 * 2) / 2)
                p[x, y] = INK if d in (0, 3) else c
    return im
if __name__ == '__main__':
    filled = '--filled' in sys.argv; n = 1 if filled else FRAMES
    hotbar().save(OUT + 'hotbar.png', optimize=True)
    for left, name in ((True, 'left'), (False, 'right')): offhand(left).save(OUT + f'hotbar_offhand_{name}.png', optimize=True)
    o = Image.new('RGBA', (24, 23 * n))
    for f in range(n): o.paste(selection(f, filled), (0, 23 * f))
    o.save(OUT + 'hotbar_selection.png', optimize=True); meta = OUT + 'hotbar_selection.png.mcmeta'
    if filled: os.path.exists(meta) and os.remove(meta)
    else: json.dump({'animation': {'width': 24, 'height': 23, 'frametime': 3}}, open(meta, 'w'), indent=2)
