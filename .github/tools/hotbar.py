#!/usr/bin/env python3
"""The hotbar: nine flat slots, the selected slot with its corners taken off, and the slot for the other hand. Only the selected slot has a colour.

    python3 .github/tools/hotbar.py

One pixel per unit. The spacing was measured in a picture from the owner: a slot every 20 units with ONE dark line between two slots, 17 units of
field inside, a thicker lower edge, the top row left empty. The item of slot n is at x 3 + 20n, y 3 (16 x 16). The selected slot starts one unit left
of and above the bar. Also writes the empty pictures that hide the hearts and the experience bar (Laser Tag has its own health bar)."""
import os
from PIL import Image
OUT = 'assets/minecraft/textures/gui/sprites/hud/'
rgb = lambda s, a=255: tuple(bytes.fromhex(s)) + (a,)
INK, RIM, UPPER, LOWER, SHADE, ACCENT = map(rgb, ('150c28', '5f4f9c', '43377a', '352a64', '251c48', 'a68cf0'))
ROUND = (1,)                                          # how far each row is cut in at a rounded corner
def cut(x, y, w, h, steps):
    """Outside of a w x h box whose corners are cut in by steps."""
    a, b = min(x, w - 1 - x), min(y, h - 1 - y)
    return a < 0 or b < 0 or (b < len(steps) and a < steps[b])
def bar(slots):
    """Rows 1 to 21 of the bar; row 0 stays empty."""
    w = 20 * slots + 1; im = Image.new('RGBA', (w + 1, 22)); p = im.load()
    for y in range(21):
        for x in range(w):
            if cut(x, y, w, 21, (2, 1)): continue
            u = x % 20
            if y in (0, 20) or u == 0 or cut(x, y, w, 21, (3, 2, 1)): c = INK
            elif y == 19: c = SHADE
            elif u in (1, 19) or y in (1, 18): c = RIM
            else: c = UPPER if y < 10 else LOWER
            p[x, y + 1] = c
    for x, y in [(3, 1), (4, 1), (5, 1), (6, 1), (2, 2), (1, 3), (1, 4), (1, 5), (1, 6), (3, 18), (4, 18), (5, 18), (6, 18), (2, 17), (1, 16), (1, 15), (1, 14), (1, 13)]:
        p[x, y + 1] = p[w - 1 - x, y + 1] = ACCENT     # the corners at both ends
    return im
def offhand(left):
    im = Image.new('RGBA', (29, 24)); im.paste(bar(1), (0 if left else 7, 1)); return im
def selection():
    im = Image.new('RGBA', (24, 23)); p = im.load()
    out, light, up, low, side, lip = map(rgb, ('4a0a40', 'ffb8f0', 'f45ccc', 'e244b8', 'ff86dc', 'a82488'))
    for y in range(23):
        for x in range(22):
            if cut(x, y, 22, 23, ROUND): continue
            if cut(x - 1, y - 1, 20, 21, ROUND): c = out
            elif y >= 20: c = lip
            elif cut(x - 2, y - 2, 18, 18, (1,)): c = light if y < 3 else side
            else: c = up if y < 11 else low
            p[x + 1, y] = c
    return im
def hide():
    names = [k + h + s + b for k in ('', 'poisoned_', 'withered_', 'absorbing_', 'frozen_') for h in ('', 'hardcore_') for s in ('full', 'half') for b in ('', '_blinking')]
    names += ['container' + h + b for h in ('', '_hardcore') for b in ('', '_blinking')]
    for n in names: Image.new('RGBA', (9, 9)).save(OUT + f'heart/{n}.png', optimize=True)
    for n in ('experience_bar_background', 'experience_bar_progress'): Image.new('RGBA', (182, 5)).save(OUT + n + '.png', optimize=True)
if __name__ == '__main__':
    bar(9).save(OUT + 'hotbar.png', optimize=True); selection().save(OUT + 'hotbar_selection.png', optimize=True); hide()
    for left, name in ((True, 'left'), (False, 'right')): offhand(left).save(OUT + f'hotbar_offhand_{name}.png', optimize=True)
