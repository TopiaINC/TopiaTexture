#!/usr/bin/env python3
"""Draws the games corner: the event banner (256x32) and the GAMES sign (195x62). Original Clubtopia art.

    python3 .github/tools/signs.py [preview folder]

Needs Pillow. Writes every frame of both into the pack, as font clubtopia:signs: banner U+E100 on, GAMES
U+E200 on. TopiaCore shows them one by one (SignAnimation.java has the same numbers). With a folder it
also writes a preview there.
"""
import json, math, os, sys
from PIL import Image

FRAMES = 40
def rgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) if isinstance(h, str) else h[:3]
def mix(a, b, t): a, b, t = rgb(a), rgb(b), min(1, max(0, t)); return tuple(round(x + (y - x) * t) for x, y in zip(a, b))
def grad(cols, t):
    t = min(.9999, max(0, t)) * (len(cols) - 1); i = int(t); return mix(cols[i], cols[i + 1], t - i)
DARK = rgb('#0d0718')
def put(im, x, y, c):
    if 0 <= x < im.width and 0 <= y < im.height: im.putpixel((x, y), rgb(c) + (255,))

# -- GAMES: chunky square letters with hard colour steps, a sibling of the CLUBTOPIA logo
LET = {'G': [(0, 0, 11, 46), (0, 0, 35, 11), (0, 35, 35, 46), (24, 22, 35, 46), (17, 22, 35, 30)],
       'A': [(0, 0, 11, 46), (24, 0, 35, 46), (0, 0, 35, 11), (0, 24, 35, 33)],
       'M': [(0, 0, 9, 46), (26, 0, 35, 46), (0, 0, 35, 10), (13, 0, 22, 31)],
       'E': [(0, 0, 11, 46), (0, 0, 35, 11), (0, 18, 29, 28), (0, 35, 35, 46)],
       'S': [(0, 0, 35, 11), (0, 0, 11, 28), (0, 18, 35, 28), (24, 18, 35, 46), (0, 35, 35, 46)]}
BANDS = ('#ff6ad8', '#ee3fd6', '#c235ee', '#8a3cf6', '#5b55f8', '#3f86fa', '#3fc0f8')
W, H, TOP, DEEP = 195, 62, 4, 8
def flow(cols, i): c = cols + cols[-2:0:-1]; return c[math.floor(i) % len(c)]        # there and back, so it loops
def cell(x, y):
    """Which letter covers this pixel, and where in it. The word is a little narrower at the top."""
    y -= TOP
    if not 0 <= y < 46: return None
    X = (x + .5 - W / 2) / (.935 + .065 * y / 45) + 97.5 - 2; i, lx = int(X // 39), X % 39
    if X < 0 or i > 4 or lx >= 35: return None
    return (i, lx, y) if any(a <= lx < c and b <= y < d for a, b, c, d in LET['GAMES'[i]]) else None
CELL = [[cell(x, y) for x in range(W)] for y in range(H)]
def games(f):
    im = Image.new('RGBA', (W, H)); t = f / FRAMES
    hop = [(0, 1, 2, 2, 1)[k] if 0 <= (k := f - 2 - i * 3) < 5 else 0 for i in range(5)]       # a small wave, letter by letter, then a rest
    def at(x, y):
        if not 0 <= x < W: return None
        for h in (0, 1, 2):
            c = CELL[y + h][x] if 0 <= y + h < H else None
            if c and hop[c[0]] == h: return c
    for y in range(H):
        for x in range(W):
            c = at(x, y); up = next((k for k in range(1, DEEP + 1) if at(x, y - k)), 0)
            if c:
                i, lx, ly = c; step = (0, 2, 4, 2)[int(lx // 9) % 4]               # the colour steps jump sideways
                col = rgb(BANDS[min(6, max(0, int((ly + step - 2) * 7 // 47)))])
                if lx + ly * .8 < 25: col = mix(col, '#ffffff', .2)               # a lighter corner on every letter
                if not at(x, y - 1): col = mix(col, '#ffffff', .55)
                elif not at(x - 1, y): col = mix(col, '#ffffff', .25)
                elif not at(x + 1, y): col = mix(col, '#2a0a5e', .25)
                s = x + ly * .6 - ((t - .5) * 3 * 250 - 20)                       # one glint after the wave
                if 0 <= s < 12: col = mix(col, '#ffffff', .22)
                put(im, x, y, col)
            elif up: put(im, x, y, '#a01f8e' if up == 1 else '#6a1470' if up < DEEP - 2 else '#4a0d58')
            elif any(at(x + a, y - k + b) for k in (0, DEEP) for a in (-2, -1, 0, 1, 2) for b in (-2, -1, 0, 1, 2) if abs(a) + abs(b) < 4) or any(at(x + a, y - k) for k in range(DEEP) for a in (-2, -1, 1, 2)): put(im, x, y, '#25082f')
    return im

# -- the banner: dark sign, clean colour frame, balloons and falling coins on both sides
HEAVY = {k: v.split() for k, v in dict(A='.#####. ####### ###.### ###.### ####### ####### ###.### ###.###', B='######. ####### ###.### ######. ######. ###.### ####### ######.', C='.###### ####### ###.... ###.... ###.... ###.... ####### .######',
    E='####### ####### ###.... ######. ######. ###.... ####### #######', I='### ### ### ### ### ### ### ###', L='###.... ###.... ###.... ###.... ###.... ###.... ####### #######', N='###..## ####.## ####.## ####### ####### ##.#### ##.#### ##..###',
    O='.#####. ####### ###.### ###.### ###.### ###.### ####### .#####.', P='######. ####### ###.### ###.### ####### ######. ###.... ###....', T='####### ####### ..###.. ..###.. ..###.. ..###.. ..###.. ..###..',
    U='###.### ###.### ###.### ###.### ###.### ###.### ####### .#####.', V='###.### ###.### ###.### ###.### ###.### .#####. ..###.. ...#...').items()}
HEAVY['!'] = '### ### ### ### ### ... ### ###'.split(); HEAVY[' '] = ['...'] * 8
THIN = {k: v.split() for k, v in dict(A='.###. #...# #...# ##### #...#', B='####. #...# ####. #...# ####.', C='.#### #.... #.... #.... .####', D='####. #...# #...# #...# ####.', E='##### #.... ####. #.... #####', I='##### ..#.. ..#.. ..#.. #####',
    L='#.... #.... #.... #.... #####', M='#...# ##.## #.#.# #...# #...#', N='#...# ##..# #.#.# #..## #...#', O='.###. #...# #...# #...# .###.', P='####. #...# ####. #.... #....', R='####. #...# ####. #..#. #...#', T='##### ..#.. ..#.. ..#.. ..#..',
    U='#...# #...# #...# #...# .###.', V='#...# #...# #...# .#.#. ..#..', Y='#...# .#.#. ..#.. ..#.. ..#..').items()}
THIN['!'] = '# # # . #'.split(); THIN[' '] = ['...'] * 5
def text(im, parts, y, font):
    """parts: words with their shine, upper, lower and edge colour."""
    x = 128 - (sum(len(font[c][0]) + 1 for w, _ in parts for c in w) - 1) // 2
    for word, (shine, up, low, edge) in parts:
        for c in word:
            g = font[c]; h = len(g)
            for j, row in enumerate(g):
                for i, v in enumerate(row):
                    if v != '#': continue
                    put(im, x + i, y + j, up if h < 8 else shine if j == 0 else up if j < 4 else low)
                    if j == h - 1 or g[j + 1][i] != '#': put(im, x + i, y + j + 1, edge)
            x += len(g[0]) + 1
WHITE, BLUE, GOLD = ('#ffffff', '#ffffff', '#c9c4ec', '#56507e'), ('#d2f8ff', '#5fdcff', '#4a9cfa', '#2a3f9e'), ('#fff6c8', '#ffd84a', '#ffab2e', '#9a4a14')
def balloon(im, cx, cy, cols, sway, star=False):
    hi, base, lo = cols; r = 7
    def inside(x, y):
        dx, dy = x + .5 - cx, y + .5 - cy
        if not star: return math.hypot(dx / r, dy / (r * 1.12)) <= 1
        a = math.atan2(dx, -dy) % (2 * math.pi / 5); a = min(a, 2 * math.pi / 5 - a); return math.hypot(dx, dy) <= r * 1.35 * (1 - .5 * (a / (math.pi / 5)) ** .75)
    for k in range(9): put(im, cx + round(1.2 * math.sin(k * .8 + sway)), cy + r + (1 if star else 3) + k, '#e8e0f8')
    for y in range(cy - r - 4, cy + r + 5):
        for x in range(cx - r - 4, cx + r + 5):
            if inside(x, y):
                s = (x + .5 - cx + y + .5 - cy) / r; put(im, x, y, hi if s < -.8 else lo if s > .65 else base)
            elif any(inside(x + i, y + j) for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))): put(im, x, y, '#14081f')
    if not star:
        for i in (-1, 0, 1): put(im, cx + i, cy + r + 2, lo)
    k = 2 if star else 4
    for i, j in ((0, 0), (1, 0), (0, 1)): put(im, cx - k + i, cy - k + j, '#ffffff')
def coin(im, x, y, k):
    w = (2, 1, 0, 1)[k % 4]
    for j in range(-2, 3):
        for i in range(-w, w + 1):
            if abs(i) + abs(j) < 4: put(im, x + i, y + j, '#fff2a8' if i == -w and j < 1 else '#c97a16' if j == 2 or (i == w and w) else '#ffc832')
X0, X1 = 38, 217
FRAME = ('#35d0f5', '#3fa6fa', '#5b7cf8', '#8a5cf6', '#b452f2', '#dc4fe4', '#ff62cc')
def banner(f):
    im = Image.new('RGBA', (256, 32)); t = f / FRAMES
    for i, (x, p) in enumerate(((3, 0), (19, .62), (35, .3), (220, .45), (237, .1), (253, .78))): coin(im, x, int((p + 2 * t) % 1 * 44) - 6, f // 2 + i)
    for cx, cy, p, cols, star in ((10, 11, 0, ('#ff9ae6', '#f03cc8', '#9a1f9a'), False), (27, 12, .35, ('#fff0a0', '#ffc02e', '#e07a1c'), True), (228, 12, .6, ('#b8f4ff', '#35c4f5', '#2272d0'), True), (245, 11, .2, ('#cba6ff', '#8a4cf6', '#5426a8'), False)):
        balloon(im, cx, cy + round(1.4 * math.sin(2 * math.pi * (t + p))), cols, 2 * math.pi * (t + p), star)
    for y in range(32):
        for x in range(X0, X1 + 1):
            d = min(x - X0, X1 - x, y, 31 - y); c = flow(FRAME, (x - X0) * 7 / (X1 - X0 + 1) - t * 12)
            put(im, x, y, '#14081f' if d in (0, 4) else mix(c, '#ffffff', .4) if d == 1 and y < 16 else c if d in (1, 2) else mix(c, '#14081f', .55) if d == 3 else '#17131f')
    text(im, [('CLUBTOPIA ', WHITE), ('BETA EVENT!', BLUE)], 7, HEAVY); text(im, [('COIN DROP ', WHITE), ('EVERY MINUTE', GOLD)], 19, THIN)
    return im

def pack():
    """One tall sheet per sign, a glyph per frame. Ascent and height are those of the still signs in default.json."""
    providers = []
    for name, draw, first, ascent, height in (('banner', banner, 0xE100, 40, 120), ('games', games, 0xE200, 32, 80)):
        fr = [draw(f) for f in range(FRAMES)]; w, h = fr[0].size; sheet = Image.new('RGBA', (w, h * FRAMES))
        for f, im in enumerate(fr):
            # The game measures a glyph up to its last pixel that is not fully clear. This one is too faint to be drawn, and
            # keeps every frame equally wide, so the sign does not shake.
            if im.getpixel((w - 1, 0))[3] == 0: im.putpixel((w - 1, 0), (0, 0, 0, 1))
            sheet.paste(im, (0, f * h))
        sheet.save(f'assets/clubtopia/textures/lobby/signs/signs_{name}.png', optimize=True)
        providers.append({'type': 'bitmap', 'file': f'clubtopia:lobby/signs/signs_{name}.png', 'ascent': ascent, 'height': height, 'chars': [chr(first + f) for f in range(FRAMES)]})
    json.dump({'providers': providers}, open('assets/clubtopia/font/signs.json', 'w'), indent=2)

if __name__ == '__main__':
    os.makedirs('assets/clubtopia/textures/lobby/signs', exist_ok=True); pack()
    if len(sys.argv) > 1:
        out = sys.argv[1]; fr = []
        for f in range(FRAMES):
            o = Image.new('RGBA', (272, 116), '#07080c'); o.alpha_composite(banner(f), (8, 8)); o.alpha_composite(games(f), ((272 - W) // 2, 47))
            fr.append(o.convert('RGB').resize((272 * 5, 116 * 5), 0))
        fr[7].save(out + '/signs.png'); fr[0].save(out + '/signs.gif', save_all=True, append_images=fr[1:], duration=100, loop=0)
