#!/usr/bin/env python3
"""The big words of a Laser Tag round: 3, 2, 1 and FIGHT!. Own heavy letters that lean forward, in bands from cyan to pink with a deep edge.

    python3 .github/tools/lasertag_titles.py

The owner chose the lean and the depth, in the colours of the pictures before (2026-12-31). No speed lines behind the word: taken off on request."""
import os
from PIL import Image
OUT = 'assets/minecraft/textures/clubtopia/lasertag/'
rgb = lambda s: tuple(bytes.fromhex(s)) + (255,)
mix = lambda a, b, t: tuple(round(x + (y - x) * t) for x, y in zip(a, b))
H = 30
GLYPHS = {   # width, boxes (x0, y0, x1, y1)
    'F': (18, [(0, 0, 18, 7), (0, 0, 7, 30), (0, 12, 14, 18)]),
    'I': (7, [(0, 0, 7, 30)]),
    'G': (20, [(0, 0, 20, 7), (0, 0, 7, 30), (0, 23, 20, 30), (13, 14, 20, 30), (10, 14, 20, 20)]),
    'H': (20, [(0, 0, 7, 30), (13, 0, 20, 30), (0, 12, 20, 18)]),
    'T': (19, [(0, 0, 19, 7), (6, 0, 13, 30)]),
    '!': (7, [(0, 0, 7, 19), (0, 23, 7, 30)]),
    '3': (20, [(0, 0, 20, 7), (13, 0, 20, 30), (5, 12, 20, 18), (0, 23, 20, 30)]),
    '2': (20, [(0, 0, 20, 7), (13, 0, 20, 18), (0, 12, 20, 18), (0, 12, 7, 30), (0, 23, 20, 30)]),
    '1': (17, [(5, 0, 12, 30), (0, 4, 12, 10), (0, 23, 17, 30)]),
}
CUT = {'F': 'ad', 'G': 'abc', '3': 'bd', '2': 'bc'}   # outer corners taken off: a top left, b top right, c bottom left, d bottom right
BANDS = [rgb(c) for c, n in (('e4fdff', 2), ('74f0ff', 5), ('3cd0ff', 5), ('4c9cff', 5), ('7c70ff', 4), ('b450f8', 4), ('ff5cd0', 2), ('a02aa8', 3)) for _ in range(n)]
INK, SIDE_TOP, SIDE_LOW, WHITE = map(rgb, ('120828', '3038a0', '6a1c88', 'ffffff'))
NEAR = [(i, j) for i in (-1, 0, 1) for j in (-1, 0, 1)]
def word(text, depth=4, lean=.26, gap=4):
    face = set(); x = 0
    for ch in text:
        w, boxes = GLYPHS[ch]
        cells = {(i, j) for x0, y0, x1, y1 in boxes for j in range(y0, y1) for i in range(x0, x1)}
        for c in CUT.get(ch, ''):
            for i, j in ((0, 0), (0, 1), (1, 0)): cells.discard((i if c in 'ac' else w - 1 - i, j if c in 'ab' else H - 1 - j))
        face |= {(x + i + round((H - 1 - j) * lean), j) for i, j in cells}
        x += w + gap
    side = {(a + d, b + d) for a, b in face for d in range(1, depth + 1)} - face
    rim = {(a, b) for a, b in side if {(a - 1, b), (a, b - 1), (a - 1, b - 1)} & face}   # a dark line between face and edge
    solid = face | side; edge = solid
    for _ in range(2): edge = {(a + i, b + j) for a, b in edge for i, j in NEAR}
    edge -= solid
    left, top = min(a for a, _ in edge), min(b for _, b in edge)
    top -= 1; im = Image.new('RGBA', (max(a for a, _ in edge) - left + 1, 40)); p = im.load()       # 40 high, so the font can show it at a half and at three quarters
    for a, b in edge: p[a - left, b - top] = INK
    for a, b in side: p[a - left, b - top] = INK if (a, b) in rim else mix(SIDE_TOP, SIDE_LOW, min(1, max(0, (b - 6) // 6 * 6 / 22)))
    for a, b in face: p[a - left, b - top] = mix(BANDS[b], WHITE, .5) if (a - 1, b) not in face and 2 <= b < 25 else BANDS[b]
    return im
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for name, text in (('title_fight', 'FIGHT!'), ('title_3', '3'), ('title_2', '2'), ('title_1', '1')):
        im = word(text); im.save(OUT + name + '.png', optimize=True); print(name, im.size)
