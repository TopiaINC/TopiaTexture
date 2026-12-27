#!/usr/bin/env python3
"""The big words of a Laser Tag round: 3, 2, 1 and FIGHT!. Own letters in bands from cyan to pink with a solid edge behind.

    python3 .github/tools/lasertag_titles.py"""
import os
from PIL import Image
OUT = 'assets/minecraft/textures/clubtopia/lasertag/'
rgb = lambda s: tuple(bytes.fromhex(s)) + (255,)
H = 24
GLYPHS = {   # width, boxes (x0, y0, x1, y1)
    'F': (13, [(0, 0, 13, 5), (0, 0, 5, 24), (0, 9, 10, 14)]),
    'I': (5, [(0, 0, 5, 24)]),
    'G': (15, [(0, 0, 15, 5), (0, 0, 5, 24), (0, 19, 15, 24), (10, 11, 15, 24), (8, 11, 15, 15)]),
    'H': (15, [(0, 0, 5, 24), (10, 0, 15, 24), (0, 9, 15, 14)]),
    'T': (15, [(0, 0, 15, 5), (5, 0, 10, 24)]),
    '!': (5, [(0, 0, 5, 15), (0, 19, 5, 24)]),
    '3': (15, [(0, 0, 15, 5), (10, 0, 15, 24), (4, 9, 15, 14), (0, 19, 15, 24)]),
    '2': (15, [(0, 0, 15, 5), (10, 0, 15, 14), (0, 9, 15, 14), (0, 9, 5, 24), (0, 19, 15, 24)]),
    '1': (13, [(4, 0, 9, 24), (0, 3, 9, 8), (0, 19, 13, 24)]),
}
CUT = {'F': 'a', 'G': 'abc', 'H': '', 'T': '', 'I': '', '!': '', '3': 'bd', '2': 'b', '1': ''}   # outer corners taken off: a top left, b top right, c bottom left, d bottom right
BANDS = ['d8fcff'] + ['74f0ff'] * 4 + ['3cd0ff'] * 4 + ['4c9cff'] * 4 + ['7c70ff'] * 4 + ['b450f8'] * 4 + ['ff5cd0', '8c2090', '8c2090']
INK, SIDE_TOP, SIDE_LOW = rgb('120828'), rgb('2c2f8c'), rgb('5a1a78')
def word(text, depth=2):
    cells = set(); x = 0
    for ch in text:
        w, boxes = GLYPHS[ch]
        for x0, y0, x1, y1 in boxes:
            for yy in range(y0, y1):
                for xx in range(x0, x1): cells.add((x + xx, yy))
        for c in CUT[ch]:
            cx = x if c in 'ac' else x + w - 1; cy = 0 if c in 'ab' else H - 1
            cells.discard((cx, cy))
        x += w + 5
    side = {(a + d, b + d) for a, b in cells for d in range(1, depth + 1)} - cells
    solid = cells | side
    edge = {(a + i, b + j) for a, b in solid for i in (-1, 0, 1) for j in (-1, 0, 1)} - solid
    rim = {(a, b) for a, b in side if (a - 1, b) in cells or (a, b - 1) in cells or (a - 1, b - 1) in cells}   # a dark line between face and edge
    w = max(a for a, _ in edge) + 2; h = max(b for _, b in edge) + 2
    im = Image.new('RGBA', (w, h)); p = im.load()
    for a, b in edge: p[a + 1, b + 1] = INK
    for a, b in side: p[a + 1, b + 1] = INK if (a, b) in rim else SIDE_TOP if b < 14 else SIDE_LOW
    for a, b in cells: p[a + 1, b + 1] = rgb(BANDS[b])
    return im
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for name, text in (('title_fight', 'FIGHT!'), ('title_3', '3'), ('title_2', '2'), ('title_1', '1')):
        im = word(text); im.save(OUT + name + '.png', optimize=True); print(name, im.size)
