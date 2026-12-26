#!/usr/bin/env python3
"""Glowing blocks that join on every side: lava, music bars and party lights. tall_blocks.py writes the files.

One face is 32 x 32 and repeats without a seam to the left, right, up and down, so walls, corners and cubes of any
size work. A frame is drawn from f, 0..1 through the loop.
"""
import math, random; from PIL import Image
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
GLOW = [OFF, hx('3c1260'), hx('561490')] + RISE
N = 4                                                                                         # the party lights picture is 4 x 4 blocks
def party(f, tiles=N * 8):
    """Party lights: one stream of glow over 32 x 32 lights, that is 4 x 4 blocks. It repeats without a seam. A block shows the piece
    that belongs to its place in the world, so the stream runs on over any wall and around corners. (picture of 128 x 128)"""
    im = Image.new('RGB', (S * N, S * N), DARK); p = im.load(); si, t = math.sin, T * f
    def wave(x, y):
        a, b = T * x / tiles, T * y / tiles
        u = a + .55 * si(b + t) + .30 * si(2 * b - a + t + 1.3) + .16 * si(3 * a + b - 2 * t + 4)            # the stream bends slowly
        v = b + .50 * si(a - t + 2.1) + .28 * si(2 * a + b + t + .4) + .16 * si(3 * b - a + 2 * t)
        return si(2 * u + v - 2 * t) + .75 * si(u - 2 * v + t + 1.7) + .55 * si(3 * u + 2 * v - 3 * t + .6), si(u + v + t + 2)
    for y in range(tiles):
        for x in range(tiles):
            w, glow = wave(x, y); slope = math.hypot(wave(x + .5, y)[0] - wave(x - .5, y)[0], wave(x, y + .5)[0] - wave(x, y - .5)[0])
            far = abs(w) / max(slope, .13)                                                                     # lights to the middle of the ribbon, so it is equally wide everywhere
            h = (.44 + .26 * glow) * math.exp(-(far / 1.8) ** 2) + .42 * math.exp(-far / 3.2); q = GLOW[int(max(0, min(.999, h)) * len(GLOW))]
            for i in range(3):
                for j in range(3): p[x * 4 + i, y * 4 + j] = q
    return im
