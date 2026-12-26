#!/usr/bin/env python3
"""Two glowing blocks that join on every side: lava and music bars. tall_blocks.py writes the files.

One face is 32 x 32 and repeats without a seam to the left, right, up and down, so walls, corners and cubes of any
size work. A frame is drawn from f, 0..1 through the loop.
"""
import math; from PIL import Image
S, T = 32, 2 * math.pi
def hx(s): return tuple(int(s[i:i+2], 16) for i in (0, 2, 4))
def mix(a, b, t): t = max(0, min(1, t)); return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))
LIQ = [hx(q) for q in ('66179e', '7418ac', '821cb8')]; BLOB = [hx(q) for q in ('d83cd0', 'f064e0', 'fc98f0', 'ffdcfa')]
#        x, y, size, how far sideways, how far up and down, rounds sideways, rounds up and down, start
MIXES = (((11, 17, 6.2, 2, 6, 1, 1, .0), (23, 13, 3.6, 3, 7, 1, 1, .45), (22, 25, 2.2, 5, 2, 1, 2, .7)),
         ((20, 12, 5.4, 4, 3, 1, 1, .3), (9, 21, 4.4, 2, 4, 1, 1, .75), (25, 24, 2.6, 2, 3, 2, 1, .1)),
         ((16, 18, 4.6, 6, 6, 1, 1, .6), (8, 9, 2.6, 2, 2, 1, 2, .2), (25, 8, 2.0, 1, 2, 1, 1, .9)),
         ((22, 20, 6.0, 2, 3, 1, 1, .85), (10, 10, 4.0, 3, 3, 1, 1, .4), (9, 25, 2.2, 3, 1, 2, 1, .55)))
def lava(f, mix_of=0):
    """The liquid runs on from block to block, the blobs stay in theirs: so the four mixes fit next to each other."""
    B = [(x + a * math.sin(T * (f * k + ph)), y + b * math.cos(T * (f * m + ph)), r) for x, y, r, a, b, k, m, ph in MIXES[mix_of]]
    im = Image.new('RGB', (S, S)); p = im.load()
    for y in range(S):
        for x in range(S):
            v = sum(r * r / ((x - a) ** 2 + (y - b) ** 2 + .01) for a, b, r in B) if 0 < x < S - 1 and 0 < y < S - 1 else 0
            w = math.sin(T * (x / S + f)) + math.sin(T * (y / S - x / S + f)); p[x, y] = BLOB[min(3, int((v - 1.15) * 2.0))] if v > 1.15 else LIQ[0 if w < -.7 else 2 if w > .8 else 1]
    return im
def lava2(f): return lava(f, 1)
def lava3(f): return lava(f, 2)
def lava4(f): return lava(f, 3)
RISE = [hx(q) for q in ('7418ac', '7c1ab4', '9020c4', 'b430d4', 'd83cd0', 'f064e0', 'fc98f0', 'ffdcfa')]; DARK, OFF = hx('120a1c'), hx('2a1240')
def bars(f):
    """Eight bars a block, each eight lights high."""
    im = Image.new('RGB', (S, S), DARK); p = im.load()
    for n in range(8):
        h = .52 + .27 * math.sin(T * (f * 2 - n / 8)) + .24 * math.sin(T * (f * 3 + n * 3 / 8 + .2)); top = max(1, min(8, round(h * 8)))
        for k in range(8):
            for i in range(3):
                for j in range(3): p[n * 4 + i, 28 - k * 4 + j] = RISE[k] if k < top else OFF
    return im
def lights(f):
    """The top and bottom of the music block: the same lights, with waves running across."""
    im = Image.new('RGB', (S, S), DARK); p = im.load()
    for n in range(8):
        for k in range(8):
            h = .5 + .25 * math.sin(T * (f * 2 - n / 8)) + .25 * math.sin(T * (f * 2 - k / 8)); q = int(h * 9) - 1
            for i in range(3):
                for j in range(3): p[n * 4 + i, k * 4 + j] = RISE[min(7, q)] if q >= 1 else OFF
    return im
