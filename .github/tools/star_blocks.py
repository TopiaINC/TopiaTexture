#!/usr/bin/env python3
"""The star blocks, all our own: python3 .github/tools/star_blocks.py, then own_blocks.py, which puts them in note_block.json.
Every block has several pictures and the game picks one by place, so a roof does not repeat. Each may be turned any way. Previews:
Clubtopia/Models/star_roof (the lobby's real roof, moving)."""
import json, os, random
from PIL import Image
KINDS = ('cyan', 'light_gray', 'orange', 'light_blue', 'yellow', 'brown', 'lime', 'magenta', 'purple')
rgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)); mix = lambda a, b, t: tuple(round(p + (q - p) * t) for p, q in zip(a, b))
def star(p, x, y, kind, col, glow, t=1.):
    """dot, pair (two pixels), gem (2x2 with a soft rim), spark (slim four points), cross (diagonal), bloom (big, round middle)"""
    def px(a, b, c, k):
        if 0 <= x + a < 16 and 0 <= y + b < 16: p[x + a, y + b] = mix(p[x + a, y + b], c, k * t if (a or b) else .55 + .45 * t)
    px(0, 0, col, 1)
    if kind == 'pair': px(1, 1, glow, .7)
    if kind == 'gem':
        for a, b in ((1, 0), (0, 1), (1, 1)): px(a, b, col, .9)
        for a, b in ((-1, 0), (-1, 1), (2, 0), (2, 1), (0, -1), (1, -1), (0, 2), (1, 2)): px(a, b, glow, .5)
    if kind == 'cross':
        for a, b in ((-1, -1), (1, -1), (-1, 1), (1, 1)): px(a, b, glow, .75)
    if kind == 'spark':
        for a, b in ((0, -1), (0, 1)): px(a, b, glow, .95)
        for a, b in ((0, -2), (0, 2), (-1, 0), (1, 0)): px(a, b, glow, .55)
    if kind == 'small':
        for a, b in ((-1, 0), (1, 0), (0, -1), (0, 1)): px(a, b, glow, .9)
        for a, b in ((-2, 0), (2, 0), (0, -2), (0, 2)): px(a, b, glow, .4)
    if kind == 'bloom':
        for a, b in ((-1, 0), (1, 0), (0, -1), (0, 1)): px(a, b, col, .85)
        for a, b in ((-1, -1), (1, -1), (-1, 1), (1, 1)): px(a, b, glow, .6)
        for a, b in ((-2, 0), (2, 0), (0, -2), (0, 2)): px(a, b, glow, .85)
        for a, b in ((-3, 0), (3, 0), (0, -3), (0, 3)): px(a, b, glow, .4)
def specks(im, seed, cols, n):
    r = random.Random(seed); p = im.load()
    for _ in range(n): p[r.randrange(16), r.randrange(16)] = r.choice(cols)
# The chosen mix: B's sky, B's stars and the purple, pink and blue ones of A. Each block has several pictures; the game picks one by place
# (a list in note_block.json, as for lava), so nothing in the world changes and the pattern does not repeat. (weight, stars)
d_ = lambda x, y, c: (x, y, 'dot', c, '')
BLUE, PINK, PURPLE = ('small', 'f6fbff', '48b4f0'), ('small', 'fff0fb', 'f06ac8'), ('bloom', 'fff6ff', 'b25cf0'); CROSS, SPARK, WHITE = ('cross', 'ffffff', '5a74c8'), ('spark', 'ffffff', '6e8ae0'), ('bloom', 'ffffff', '5a74c8')
MIX = {
 'cyan': [(1, [d_(11, 4, 'dfe6ff'), d_(3, 9, '3c4a78'), d_(7, 14, '2a3358')]), (1, [d_(4, 12, 'dfe6ff'), d_(12, 9, '46548c')]), (1, [d_(8, 7, '8c9ad0'), d_(2, 2, '3c4a78'), d_(13, 13, '2a3358')])],
 'orange': [(1, [(4, 3, 'pair', 'e6ecff', '46548c'), d_(12, 11, '3c4a78')]), (1, [d_(10, 12, 'aebbe8'), d_(5, 6, '3c4a78')]), (1, [(11, 5, 'pair', 'f6ecff', '7a54b8'), d_(3, 12, '2a3358')])],
 'light_gray': [(3, [(5, 10, *CROSS), d_(12, 6, 'aebbe8')]), (2, [(10, 5, *BLUE), d_(4, 11, '46548c')]), (2, [(11, 11, *SPARK), d_(3, 4, '8c9ad0')])],
 'light_blue': [(3, [(10, 11, *PINK), d_(4, 5, '46548c')]), (2, [(5, 5, *SPARK), d_(12, 10, '46548c')]), (1, [(4, 9, *PINK), d_(12, 3, 'aebbe8')])],
 'yellow': [(2, [(8, 6, *PURPLE), d_(3, 13, '46548c')]), (1, [(7, 9, *WHITE), d_(13, 2, '46548c')])],
 'brown': [(1, [(6, 4, *CROSS), d_(12, 12, '46548c')]), (1, [(11, 9, *BLUE)])], 'lime': [(1, [(11, 10, *BLUE), (4, 4, *CROSS)]), (1, [(4, 11, *PINK), (11, 4, *SPARK)])],
 'magenta': [(1, [(4, 12, *PINK), d_(11, 4, '8c9ad0')]), (1, [(10, 6, *SPARK)])], 'purple': [(1, [(9, 9, *PURPLE)]), (1, [(12, 12, *CROSS), d_(5, 7, '46548c')])]}
STEPS = [1, 1, 1, .6, .15, .6]      # one twinkle: mostly lit, then it sinks softly to a faint point and comes back; the game blends between the steps
TICKS = (11, 13, 9, 15, 12, 10, 14)  # every picture has its own speed, so the roof never blinks as one
def mixed():
    """{block: [(weight, ticks per step, [frames]), ...]}; stars in one picture take turns, the sky stands still"""
    out, n = {}, 0
    for s, k in enumerate(KINDS):
        out[k] = []
        for v, (weight, S) in enumerate(MIX[k]):
          for late in (0, 4, 8) if k in ('light_gray', 'light_blue', 'yellow') else (0, 6):   # the same picture with another start
            fr = []
            for f in range(12):
                im = Image.new('RGB', (16, 16), rgb('05060f')); specks(im, s * 7 + v + 5, [rgb('080a18'), rgb('0a0e20'), rgb('04050b')], 46); p = im.load()
                for i, (x, y, kind, col, glow) in enumerate(S):
                    g = f + late + v * 5 + i * 7; t = STEPS[g % 6] if g % 12 < 6 else 1   # each star rests every second round
                    bg = p[x, y]; c = rgb(col)
                    if kind == 'dot': p[x, y] = mix(bg, c, .25 + .75 * t)
                    else: star(p, x, y, kind, c, rgb(glow or col), t)
                fr.append(im)
            out[k].append((weight, TICKS[n % 7], fr)); n += 1
    return out
def names(kind):
    """[(weight, name), ...]; the first is called as the block and is what it looks like in the hand"""
    late = 3 if kind in ('light_gray', 'light_blue', 'yellow') else 2
    return [(w, f'stars_{kind}' + (f'_{i}' if i else '')) for i, w in enumerate(w for w, _ in MIX[kind] for _ in range(late))]
if __name__ == '__main__':
    T, M = 'assets/clubtopia/textures/block/stars/', 'assets/clubtopia/models/block/stars/'
    for d in (T, M):
        os.makedirs(d, exist_ok=True)
        for f in os.listdir(d): os.remove(d + f)
    for kind, pics in mixed().items():
        for (_, name), (_, ticks, frames) in zip(names(kind), pics, strict=True):
            sheet = Image.new('RGB', (16, 16 * len(frames))); [sheet.paste(f, (0, 16 * i)) for i, f in enumerate(frames)]; sheet.save(T + name + '.png', optimize=True)
            json.dump({'animation': {'frametime': ticks, 'interpolate': True}}, open(T + name + '.png.mcmeta', 'w')); tex = 'clubtopia:block/stars/' + name
            json.dump({'parent': 'minecraft:block/template_glazed_terracotta', 'textures': {'pattern': tex, 'particle': tex}}, open(M + name + '.json', 'w'), indent=2)
