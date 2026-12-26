#!/usr/bin/env python3
"""Draws the backdrop on the wall behind the shopkeeper: a market somewhere in space, in our own world.

    python3 shop_backdrop.py [preview folder]

252 x 140, 28 px per block, with a stepped top. It is a font glyph, and those stop at 256 px.
Light comes from the upper left, where the big planet is. Everything is drawn back to front; each thing is
its own layer that gets a 1px dark outline.
In the game the shopkeeper hides x 103-149 from y 66, their yellow name sits at x 83-171, y 52-79 (keep
that dark and calm), and the planters hide x 0-27 and 224-251 from y 57.
"""
import math
import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw

W, H = 252, 140
OUT_FILE = Path(__file__).resolve().parents[2] / "assets/minecraft/textures/clubtopia/images/signs/shop_backdrop.png"


def c(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


def cs(s):
    return [c(h) for h in s.split()]


INK = c("120b26")
# Every ramp runs from dark to light.
FELT = cs("332a6c 4a3e94 6a5cc0 a096f4")
ORANGE = cs("8a3420 c4551f ee8429 ffb347")
GOLD = cs("a45a18 dd8f1e ffc53a fff09a")
CREAM = cs("a2809c d3b3ae f5dfc0 fff6e0")
WOOD = cs("5a2838 98483a d07c4a f6b878")
PLUM = cs("45208c 6c34c0 8c50e4 b484ff")
PINK = cs("7d1f6b b8327f ea5595 ff97b6")
TEAL = cs("123c5c 176a7c 27a08f 74dba8")
LEAF = cs("0c5c5c 16905c 40c860 b0f468")
STONE = cs("34488c 5c74b4 90a8dc d8e8ff")
BLUE = cs("1d2a78 2c4bb5 4a80e6 95c4ff")
RED = cs("7a1a3c b52a3f e84c4c ff9180")
MINT = cs("127c84 20b09c 58e0b4 b8ffdc")
LIME = cs("0e7068 22b060 7ce850 e0ff80")
AQUA = cs("1470b8 20a4e4 5cdcff b8f8ff")
VIOLET = cs("4a1f8c 7434c4 a45cf0 d9a8ff")
GLOW = cs("d9702c f79a3c ffc85a ffeb9c")


def h(*a):
    """A steady pseudo-random number 0..1 for a place, so the picture is the same every time."""
    n = 2166136261
    for v in a:
        n = ((n ^ (int(v) & 0xFFFF)) * 16777619) & 0xFFFFFFFF
        n ^= n >> 13
    return (n * 2654435761 & 0xFFFFFFFF) / 2 ** 32


class Layer:
    def __init__(self):
        self.im = Image.new("RGBA", (W, H))
        self.p = self.im.load()
        self.d = ImageDraw.Draw(self.im)

    def px(self, x, y, col):
        if 0 <= x < W and 0 <= y < H:
            self.p[x, y] = col

    def dots(self, col, *pts):
        for x, y in pts:
            self.px(x, y, col)

    def rect(self, x0, y0, x1, y1, col):
        self.d.rectangle((x0, y0, x1, y1), fill=col)

    def line(self, pts, col):
        self.d.line(pts, fill=col)

    def poly(self, pts, col):
        self.d.polygon(pts, fill=col)

    def tex(self, pts, fn):
        """Fills a polygon with fn(x, y)."""
        m = Image.new("1", (W, H))
        ImageDraw.Draw(m).polygon(pts, fill=1)
        m = m.load()
        for y in range(H):
            for x in range(W):
                if m[x, y]:
                    self.p[x, y] = fn(x, y)

    def box(self, x0, y0, x1, y1, fn):
        self.tex([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], fn)

    def rows(self, x, y, rows, pal, flip=False):
        for j, r in enumerate(rows):
            for i, ch in enumerate(reversed(r) if flip else r):
                if ch in pal:
                    self.px(x + i, y + j, pal[ch])

    def ball(self, cx, cy, rx, ry, ramp, cut=(-0.35, 0.2, 0.72)):
        edge = 1 - .5 / max(rx, ry)  # no single pixels sticking out at the four ends
        for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
            for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
                u, v = (x - cx) / rx, (y - cy) / ry
                if u * u + v * v <= edge:
                    s = -0.62 * u - 0.68 * v + 0.35 * math.sqrt(max(0, 1 - u * u - v * v))
                    self.px(x, y, ramp[sum(s > k for k in cut)])

    def ink(self, col=INK):
        src = self.im.copy().load()
        for y in range(H):
            for x in range(W):
                if not src[x, y][3] and any(0 <= i < W and 0 <= j < H and src[i, j][3]
                                            for i, j in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))):
                    self.p[x, y] = col
        return self


def put(im, layer):
    im.alpha_composite(layer.im)


def mix(o, col, a):
    return tuple(round(o[i] + (col[i] - o[i]) * a) for i in range(3)) + (255,)


def glow(im, cx, cy, rings, col, squash=1.0, only=None):
    """Light in hard rings: (radius, strength) from the outside in."""
    p = im.load()
    for y in range(H):
        for x in range(W):
            d = math.hypot(x - cx, (y - cy) / squash)
            if d <= rings[0][0] and (only is None or only(x, y)):
                p[x, y] = mix(p[x, y], col, [s for r, s in rings if d <= r][-1])


# --- materials -------------------------------------------------------------------------------------

def bricks(r, w=8, hh=4, seed=0):
    def fn(x, y):
        row = y // hh
        xx = x + (row % 2) * (w // 2)
        if y % hh == hh - 1 or xx % w == w - 1:
            return r[0]
        k = h(row, xx // w, seed)
        return r[2] if k > .86 or (y % hh == 0 and k > .45) else r[1]
    return fn


def planks(r, w=6, seed=0):
    def fn(x, y):
        k = h(x // w, seed)
        if x % w == w - 1:
            return r[0]
        if x % w == 0:
            return r[2]
        if h(x, y // 5, seed) > .9:
            return r[0] if k > .5 else r[2]
        return r[1]
    return fn


def boards(r, w=5, seed=0):
    f = planks(r, w, seed)
    return lambda x, y: f(y, x)


def shingles(r, w=6, hh=4, slope=0.0, y0=0, seed=0):
    """Roof tiles with a rounded lower edge."""
    def fn(x, y):
        x = x + slope * (y - y0)
        row = (y - y0) // hh
        xx = int(x + (row % 2) * (w // 2))
        i, j = xx % w, (y - y0) % hh
        k = h(row, xx // w, seed)
        if j == hh - 1 or i == w - 1 or (j == hh - 2 and i in (0, w - 2)):
            return r[0]
        if j == 0 and k > .3:
            return r[3] if k > .8 else r[2]
        return r[2] if k > .7 else r[1]
    return fn


def awning(im, x0, x1, y0, y1, inset, n, a, b):
    """A striped cloth roof: the lower edge hangs in rounded flaps."""
    L = Layer()
    for y in range(y0, y1 + 1):
        t = (y - y0) / (y1 - y0)
        l, r = x0 + inset * (1 - t), x1 - inset * (1 - t)
        for x in range(math.ceil(l), int(r) + 1):
            q = (x - l) / (r - l + .001) * n
            tone = 3 if y <= y0 + 1 else 2 if t < .72 else 1
            if tone == 2 and q % 1 > .82:
                tone = 1
            L.px(x, y, (a, b)[int(q) % 2][tone])
    step = (x1 - x0 + 1) / n
    for s in range(n):
        ramp = (a, b)[s % 2]
        l, r = round(x0 + s * step), round(x0 + (s + 1) * step) - 1
        L.rect(l, y1 + 1, r, y1 + 1, ramp[0])
        L.rect(l, y1 + 2, r, y1 + 3, ramp[2])
        L.rect(r, y1 + 2, r, y1 + 3, ramp[1])
        L.rect(l + 1, y1 + 4, r - 1, y1 + 4, ramp[1])
    L.ink()
    p = im.load()  # the shadow it throws on what is behind
    for x in range(x0 + 2, x1 - 1):
        for y in range(y1 + 5, y1 + 9):
            o = p[x, y]
            p[x, y] = (o[0] * 8 // 10, o[1] * 6 // 10, o[2] * 7 // 10, 255)
    put(im, L)


# --- small things ----------------------------------------------------------------------------------

K = INK
SPR = {
    "tophat": (["..3221..", "..2221..", "..2221..", "..rrrs..", "..2211..", "32222211"],
               {"3": FELT[3], "2": FELT[2], "1": FELT[1], "r": RED[2], "s": RED[1]}),
    "crown": (["g...g...g", "gg.ggg.gh", "ggggggggh", "gRggBggRh", "ghhhhhhhh"],
              {"g": GOLD[2], "h": GOLD[1], "R": RED[2], "B": BLUE[2]}),
    "party": (["....w....", "...www...", "....p....", "...ppo...", "...pyo...", "..yppoo..", "..ppyoo..", ".ppppooo.",
               ".yywwyyw."],
              {"w": CREAM[3], "p": PINK[2], "o": PINK[1], "y": GOLD[2]}),
    "cowboy": (["...ll.mm...", "...lmmmd...", "...mmmmd...", "...yyyyo...", "l..mmmdd..m", "lmmmmmmmmdd", "..mmmmddd.."],
               {"l": WOOD[3], "m": WOOD[2], "d": WOOD[1], "y": GOLD[2], "o": GOLD[1]}),
    "wizard": ([".....bb..", "....bbcc.", "....bbc..", "...bbyc..", "...bbbc..", "..byybcc.", "..bybbcc.", "ooooooooo"],
               {"b": VIOLET[2], "c": VIOLET[1], "y": GOLD[3], "o": VIOLET[1]}),
    "beanie": (["...ww...", "..tttu..", ".tttttu.", ".ttttuu.", "wvwvwvwv", "wvwvwvwv"],
               {"w": CREAM[3], "v": CREAM[1], "t": TEAL[2], "u": TEAL[1]}),
    "star": ([".....l.....", "....lyo....", "....lyo....", "llyyyyyyyyo", ".yyKyyyKyo.", "..yprrpyo..", "..yyyyyyo..",
              ".lyyyyyyyo.", ".lyo...yyo.", ".oo.....oo."],
             {"l": GOLD[3], "y": GOLD[2], "o": GOLD[1], "K": K, "p": PINK[3], "r": WOOD[1]}),
    "bunny": ([".ww..ww.", ".wp..pv.", ".wp..pv.", ".wwwwwv.", "wwwwwwwv", "wKwwwKwv", "wpwKwpvv", ".wwwwvv.", "wwppppwv",
               "wwppppvv", ".wwwwvv.", "www..wvv"],
              {"w": CREAM[3], "v": CREAM[1], "p": PINK[3], "K": K}),
    "bear": ([".mm....mm.", "mlmmmmmmdm", ".mmmmmmmd.", ".mKmmmKmd.", ".mmllllmd.", ".mmlKKlmd.", "..mmlldd..",
              ".mmmmmmmd.", "mmmllllmdd", "mmmllllmdd", ".mmmlldmd.", ".mmd..mmd."],
             {"m": c("c07a48"), "l": c("f2c088"), "d": WOOD[1], "K": K}),
    "octo": (["..vvvv...", ".vwvvvvx.", "vvvvvvvvx", "vvKvvKvvx", "vpvvvvpvx", ".vvvvvxx.", "vvxvvxvvx", "vx.vx.vxx"],
             {"v": VIOLET[2], "w": VIOLET[3], "x": VIOLET[1], "p": PINK[3], "K": K}),
    "cat": (["g.....g.......", "gg...gg.......", "gfgggfg.......", "ggggggg.......", "gYggYgg.......", "ggppggh.......",
             ".gggggh.......", "..rrrrr.......", "..gygggh......", ".gggggggh.....", ".ggggggghh....", ".gwgggggghh...",
             ".gwgwggghhh...", "wwwwwhhhhhhhh.", "...........hhh", "............hh", "............gh", "...........gg."],
            {"g": c("5a78b8"), "h": c("34488a"), "f": PINK[3], "Y": GOLD[2], "p": PINK[2], "w": CREAM[2], "r": RED[2],
             "y": GOLD[2]}),
    "frog": (["....FFFFFF....", "....FFFFFE....", "....oooooo....", "....FFFFEE....", "..FFFFFFFFEE..", "..aaa....aad..",
              ".aWWaa..aWWad.", ".aWKaggggWKgd.", ".aaaggggggggd.", "agggggggggggdd", "aggnggggggngdd", "gpKgggggggKpdd",
              "ggpKKKKKKKpgdd", ".gllllllllldd.", "..gllllllldd..", "...wwRrRwww...", "..vwwwRwwwvu..", ".vvvwwwwwvvuu.",
              "gvvvvwywvvvugd", "ggvvvwwwvvuugd", ".gvvvwywvvuud."],
             {"F": FELT[2], "E": FELT[1], "o": ORANGE[2], "a": TEAL[3], "g": c("48b85c"), "d": c("20734f"),
              "l": c("bfe88c"), "n": c("20734f"), "W": CREAM[3], "K": K, "p": PINK[3], "w": CREAM[2], "R": RED[2],
              "r": RED[1], "v": ORANGE[1], "u": ORANGE[0], "y": GOLD[2]}),
    "hog": (["........s..s....", ".....s.sS.sS.s..", "...s.sSssSssSs..", "...sSssSssSssSs.", "..ffsSssSssSsss.",
             ".fffffsSssSssSss", ".fWKffsSssSssSs.", "nffKffssSssSssSs", "nfffffsSssSssSss", ".fppfesSssSssSs.",
             "..feeessSssSssSs", "..rrrrrrSssSss..", "..rrRRRRRSssSss.", "..bbbbRRcSssSs..", ".fbbbbRRcsSss...",
             ".ffbbbbccsss....", "..bbbbbcc.......", "..ff..fe........", ".fff.ffe........"],
            {"s": c("5a3357"), "S": c("a5698a"), "f": c("f2c595"), "e": c("c98a6a"), "K": K, "W": CREAM[3], "n": K, "p": PINK[2],
             "r": RED[2], "R": RED[1], "b": BLUE[2], "c": BLUE[1]}),
    "coon": ([".a.......b.", "aAa.....aAb", "aaaaaaaaaab", "awwwaaawwwb", "wKKKwawKKKv", "KKWKKwKKWKK", "aKKKwwwKKKb",
              ".wwwwKwwwv.", "..wwwwwvv..", "..aawwabb.."],
             {"a": c("8f8db8"), "A": PINK[3], "b": c("5e5a90"), "w": CREAM[3], "v": CREAM[1], "K": c("2a2145"),
              "W": CREAM[3]}),
    "jar": ([".wwwwwwww.", ".bWWWWWWc.", "..bWbbbc..", ".bWbbbbbc.", "bWbbbbybbc", "bWbyGyyobc", "bWyyoyGyoc",
             "bGyoyyyoyc", "byyGyyoyoc", "bwyyoyyyoc", ".byoyyoyc."],
            {"w": WOOD[3], "W": c("e4f4ff"), "b": c("7fb4e6"), "c": c("4a72c0"), "y": GOLD[2], "G": GOLD[3], "o": GOLD[1]}),
    "lantern": (["...d...", "..ddd..", ".rrrrs.", "rGWGrrs", "rGWGgrs", "rGWGgrs", "rrGgrss", ".rrrss.", "..ddd..",
                 "...y...", "...y..."],
                {"d": GOLD[1], "r": ORANGE[2], "s": ORANGE[1], "G": GLOW[2], "W": GLOW[3], "g": GLOW[1], "y": RED[2]}),
    "mouse": (["pp..pp..", "pwwwpw..", ".wKwKv..", ".wwnwv..", "..wwvv.p", ".wwwwv.p", ".wwwwvpp"],
              {"p": PINK[3], "w": CREAM[2], "v": CREAM[0], "K": K, "n": PINK[2]}),
    "bird": (["..yyy...", ".yyKyy..", "ooyyyy..", "..yyyyo.", "..wyyoyo", "..wwyoo.", "...o.o.."],
             {"y": GOLD[2], "o": GOLD[1], "w": GOLD[3], "K": K}),
    "gift": (["..yy.yo..", "...yyo...", "tttyyottu", "tttyyottu", "uuuyyouuu", ".ttyyotu.", ".ttyyotu.", ".ttyyotu."],
             {"t": TEAL[3], "u": TEAL[2], "y": GOLD[2], "o": GOLD[1]}),
    "pot": ([".p.Y..p..", "pyp.l.yy.", ".pl.lPl..", "..l.lPPP.", ".rrrrrrs.", ".rRRRRss.", "..rrrrs..", "..rrrss.."],
            {"p": PINK[3], "y": GOLD[2], "Y": GOLD[3], "P": VIOLET[2], "l": LEAF[3], "r": ORANGE[1], "R": ORANGE[2],
             "s": ORANGE[0]}),
}


def spr(im, name, x, y, flip=False):
    L = Layer()
    L.rows(x, y, *SPR[name], flip=flip)
    put(im, L.ink())


def balloon(im, cx, cy, r, ramp, tail=12, sway=1, to=None):
    """A party balloon with its string; `to` ties the string to a point."""
    L = Layer()
    y0 = int(cy + r * 1.2) + 2
    if to:
        n = max(1, to[1] - y0)
        pts = [(round(cx + (to[0] - cx) * (i / n) ** 1.5), y0 + i) for i in range(n + 1)]
    else:
        pts = [(round(cx + sway * 1.6 * math.sin(i / 3.2)), y0 + i) for i in range(tail)]
    L.dots(CREAM[0], *pts)
    put(im, L)
    L = Layer()
    L.ball(cx, cy, r, r * 1.2, ramp)
    L.rect(cx - 1, y0 - 1, cx + 1, y0 - 1, ramp[1])
    L.px(cx, y0 - 2, ramp[1])
    s = max(1, round(r / 4))
    x, y = round(cx - r * .5), round(cy - r * .6)
    L.rect(x, y, x + s - 1, y + s, CREAM[3])
    put(im, L.ink())


def leaves(im, blobs, ramp, seed=1):
    """A crown of leaves: a dark mass first, then small tufts, lit from the upper left."""
    L = Layer()
    for x, y, r in blobs:
        L.ball(x, y, r, r * .85, [ramp[0], ramp[0], ramp[1], ramp[1]], (-.3, .1, .6))
    solid = L.im.copy().load()
    rnd = random.Random(seed)
    for x, y, r in blobs:
        for _ in range(int(r * r * .42)):
            a, d = rnd.random() * 6.283, r * math.sqrt(rnd.random())
            i, j = round(x + d * math.cos(a)), round(y + d * .85 * math.sin(a))
            s = -((i - x) + (j - y) * 1.2) / r
            tone = 3 if s > .75 else 2 if s > .05 else 1
            for u, v, t in ((0, 0, tone), (1, 0, tone), (2, 0, tone), (0, 1, tone - 1), (1, -1, tone), (2, 1, max(0, tone - 2))):
                if 0 <= i + u < W and 0 <= j + v < H and solid[i + u, j + v][3]:
                    L.px(i + u, j + v, ramp[t])
    put(im, L.ink())


def crate(im, x, y, w, hh, seed=0):
    L = Layer()
    r, b = x + w - 1, y + hh - 1
    L.box(x, y, r, b, boards(WOOD, 4, seed))
    L.rect(x, y, x + 1, b, WOOD[2])
    L.rect(r - 1, y, r, b, WOOD[1])
    L.rect(x, y, r, y, WOOD[3])
    L.rect(x + 2, y + 1, r - 2, y + 1, WOOD[0])
    L.dots(GOLD[2], (x + 1, y + 2), (r - 1, y + 2), (x + 1, b - 1), (r - 1, b - 1))
    put(im, L.ink())


def lit_window(im, x, y, w, hh, arch=False):
    L = Layer()
    L.rect(x - 1, y - 1, x + w, y + hh, WOOD[2])
    L.rect(x + w, y, x + w, y + hh, WOOD[1])
    L.rect(x - 2, y + hh, x + w + 1, y + hh + 1, WOOD[3])
    L.rect(x - 2, y + hh + 1, x + w + 1, y + hh + 1, WOOD[1])
    if arch:
        L.rect(x + 1, y - 2, x + w - 2, y - 2, WOOD[3])
    for j in range(hh):
        for i in range(w):
            k = i + j * .7
            L.px(x + i, y + j, GLOW[3 if k < w * .55 else 2 if k < w * 1.15 else 1])
    L.rect(x + w // 2, y, x + w // 2, y + hh - 1, WOOD[1])
    L.rect(x, y + hh // 2, x + w - 1, y + hh // 2, WOOD[1])
    put(im, L.ink())


# --- the scene -------------------------------------------------------------------------------------

SKY = cs("8cffe0 45e6dc 1fb9d8 0f86c0 0c559c 0c2c6c 10164a 1f0c4c 3a0f70 5e129a 8a16b8 bc28c8 ea4cdc ff8cec")
LILAC = cs("4426a0 7a5ae0 a994ff e2d4ff")
ICE = cs("1078b8 4cc0e8 a4ecf8 f4ffff")
ROSE = cs("9c1cb0 e044c8 ff84dc ffd0f0")
DUSK = cs("30127a 5424a8 7a40d0 a870f0")

# Clouds are slabs from top to bottom: left, right, height.
CLOUDS = [
    [(14, 23, 3), (6, 29, 4), (0, 38, 5), (8, 31, 3)],
    [(7, 17, 2), (3, 26, 3), (0, 30, 3)],
    [(16, 27, 3), (9, 34, 3), (3, 37, 3), (0, 46, 4), (12, 40, 2)],
]


def cloud(im, x, y, kind, ramp, flip=False):
    """A flat chunky cloud: light on top of every slab, dark underneath."""
    L = Layer()
    slabs = CLOUDS[kind]
    wide = max(b for _, b, _ in slabs)
    for k, (a, b, hh) in enumerate(slabs):
        if flip:
            a, b = wide - b, wide - a
        last = k == len(slabs) - 1
        L.rect(x + a, y, x + b, y + hh - 1, ramp[1 if last else 2])
        if not last:
            L.rect(x + b - (b - a) // 4, y, x + b, y + hh - 1, ramp[1])
            L.rect(x + a, y, x + b - 2, y, ramp[3])
        y += hh
    put(im, L.ink(ramp[0]))


def bank(im, steps, ramp, fold=5):
    """A hill or cloud bank of flat steps [(x, top), ...]: light edge, body, and darker folds that follow it."""
    L = Layer()
    tops = []
    for (a, t), (b, _) in zip(steps, steps[1:] + [(W, 0)]):
        tops += [t] * (b - a)
    x0 = steps[0][0]
    for i, t in enumerate(tops):
        if t >= H:
            continue
        x = x0 + i
        low = tops[max(0, i - 7)]
        for y in range(t, H):
            d = y - t
            k = 3 if d == 0 else 2 if d < fold else 1
            if y > low + fold * 3 + (i // 19 % 3) * 2:
                k = 0
            L.px(x, y, ramp[k])
    put(im, L.ink(mix(ramp[0], INK, .45)))


def stripes(L, cx, cy, r, rows, tilt):
    """A planet with weather bands, shaded away from the light in hard steps."""
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            u, v = (x - cx) / r, (y - cy) / r
            if u * u + v * v > 1 - .5 / r:
                continue
            q = v + tilt * u + .12 * math.sin(u * 4) * (1 - v * v)
            ramp = rows[min(len(rows) - 1, int((q + 1) / 2 * len(rows)))]
            s = -.62 * u - .68 * v + .35 * math.sqrt(1 - u * u - v * v)
            L.px(x, y, ramp[3 if s > .72 else 2 if s > .15 else 1 if s > -.38 else 0])


def sky(im):
    """Space in large hard bands: mint on the left, navy and violet in the middle, pink on the right."""
    L = Layer()
    base = [9, 24, 40, 55, 70, 86, 108, 136, 163, 181, 199, 217, 236]
    cuts = []
    for b, x in enumerate(base):
        rnd = random.Random(70 + b)
        knots = [x + 9 + rnd.randint(-3, 3), x + rnd.randint(-8, 8), x + rnd.randint(-8, 8), x + rnd.randint(-7, 7), x - 5, x - 9]
        at = [0, 22, 44, 66, 92, H]
        row = []
        for (y0, y1), (k0, k1) in zip(zip(at, at[1:]), zip(knots, knots[1:])):
            row += [k0 + (k1 - k0) * (y - y0) / (y1 - y0) for y in range(y0, y1)]
        cuts.append(row)
    for y in range(H):
        for x in range(W):
            L.px(x, y, SKY[sum(x > row[y] for row in cuts)])
    rnd = random.Random(12)
    p = L.p
    for _ in range(90):
        x, y = rnd.randrange(4, W - 4), rnd.randrange(4, 66)
        L.px(x, y, mix(p[x, y], c("f4e6ff"), rnd.choice((.3, .5, .85))))
    for x, y, big in ((90, 8, 0), (128, 33, 1), (161, 10, 1), (64, 21, 0), (190, 20, 1), (48, 33, 0), (172, 46, 1), (196, 38, 0),
                      (241, 36, 1), (152, 45, 0), (30, 34, 1)):
        o = p[x, y]
        L.dots(c("ffffff"), (x, y))
        L.dots(mix(o, c("ffffff"), .6), (x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))
        if big:
            L.dots(mix(o, c("ffffff"), .3), (x + 2, y), (x - 2, y), (x, y + 2), (x, y - 2))
    put(im, L)
    # comet
    L = Layer()
    tail = cs("3c2a9c 5a48d0 8c86f4 d8e4ff")
    for i in range(24):
        w = 3 - i // 7
        for j in range(-(w // 2), w - w // 2):
            L.px(136 + i, 48 - i // 3 + j, tail[max(0, 3 - i // 6 - (j != 0))])
    L.rows(132, 45, [".www.", "wwwwb", "wwwbb", "wwbbb", ".bbb."], {"w": c("ffffff"), "b": c("a4ecff")})
    put(im, L)
    # a warm giant with weather bands, and its two moons
    L = Layer()
    a, b, d = cs("7a1f58 c4483c ff8a3c ffc470"), cs("8a3050 e07a4c ffc06c fff0b0"), cs("6a1650 a83048 e85a48 ff9870")
    stripes(L, 105, 21, 13, [b, a, b, d, b, a, d], .32)
    L.dots(c("fff0b0"), (110, 24), (111, 24), (112, 24), (111, 23))
    put(im, L.ink())
    L = Layer()
    L.ball(125, 13, 4, 4, cs("1a6aa8 2fb4d8 84f0ec e8ffff"))
    put(im, L.ink())
    L = Layer()
    L.ball(213, 40, 5.4, 5.4, cs("3a1f9c 5a48e0 86a0ff d0f0ff"))
    L.dots(c("5a48e0"), (212, 39), (213, 39), (215, 42), (211, 42))
    put(im, L.ink())
    cloud(im, 58, 26, 1, ICE)
    cloud(im, 4, 62, 2, ICE)
    cloud(im, 88, 33, 0, LILAC)
    cloud(im, 136, 27, 1, DUSK)
    cloud(im, 168, 22, 0, LILAC, True)
    cloud(im, 207, 46, 0, ROSE)
    cloud(im, 212, 58, 2, ROSE, True)


def far(im):
    """Cloud banks and ledges. The one behind the name stays deep violet."""
    bank(im, [(0, 74), (16, 70), (34, 66), (60, 70), (90, 76)], cs("0c55a4 1484cc 2cb4e4 9cf4ff"))
    bank(im, [(78, 66), (90, 60), (102, 56), (116, 52), (134, 55), (148, 59), (160, 62), (176, 66)], cs("1c0c54 280f66 34147a 50229c"), 4)
    bank(im, [(90, 74), (100, 70), (116, 67), (128, 70), (144, 73), (156, 76), (168, 80)], cs("261066 34157c 42208e 5c30ac"), 4)
    bank(im, [(150, 82), (160, 79), (172, 70), (190, 62), (214, 66), (228, 62), (244, 58)], cs("7414a4 a41cb8 d43acc ff86e4"))
    bank(im, [(96, 86), (108, 83), (124, 81), (140, 84), (156, 88)], cs("4c1490 6c1ca8 8c2cc0 c050e0"), 3)
    bank(im, [(96, 91), (112, 94), (122, 90), (138, 93), (150, 97)], cs("a41cb0 cc34bc f05ccc ff9ce4"), 3)
    bank(im, [(96, 101), (106, 99), (120, 102), (134, 99), (146, 103)], cs("e04cbc ff78c8 ffa4d4 ffdcec"), 3)


SEA = cs("1636a0 1f56d0 3c8cf4 a4e0ff")
CYAN = cs("0f7cc0 18acd8 4cdcec d4ffff")
DEEP = cs("142880 1c3cac 2c60d8 74b8ff")


def ledges(im):
    """Blue terraces with colourful houses."""
    bank(im, [(98, 113), (128, 110), (154, 113)], SEA, 3)
    house(im, 104, 104, 9, 9, 7, ORANGE, BLUE, 2)
    house(im, 139, 101, 9, 9, 7, RED, VIOLET, 6)
    house(im, 122, 104, 8, 6, 5, ORANGE, PINK, 4)
    for x, y in ((107, 104), (142, 101), (125, 104)):
        L = Layer()
        L.rect(x, y, x + 2, y + 3, GLOW[3])
        L.rect(x + 2, y + 2, x + 2, y + 3, GLOW[2])
        put(im, L.ink())
    bank(im, [(166, 84), (171, 78), (176, 74), (212, 78), (222, 84), (252, 84)], SEA)
    leaves(im, [(214, 68, 7), (217, 61, 6), (212, 60, 6), (215, 55, 5)], LIME, 3)
    house(im, 177, 54, 18, 20, 13, ORANGE, MINT, 1)
    lit_window(im, 183, 55, 6, 8, arch=True)
    chimney(im, 198, 37)
    bank(im, [(210, 108), (222, 104), (236, 107)], CYAN)
    house(im, 226, 84, 16, 20, 12, ORANGE, AQUA, 3)
    lit_window(im, 231, 87, 6, 8)


def island(im):
    """A small house on a floating rock."""
    L = Layer()
    for y in range(53, 66):
        d = y - 53
        l, r = 5 + d * 2 // 3 + (d > 6) * 2, 27 - d - (d > 4) * 2
        for x in range(l, r + 1):
            L.px(x, y, SEA[3 if d == 0 else 2 if d < 3 else 1 if x < 14 - d // 3 else 0])
    put(im, L.ink())
    house(im, 9, 43, 11, 9, 7, ORANGE, PINK, 2)
    L = Layer()
    L.rect(13, 44, 16, 48, GLOW[3])
    L.rect(15, 46, 16, 48, GLOW[2])
    L.line([(12, 49), (17, 49)], CREAM[3])
    put(im, L.ink())


def ground(im):
    """Blue ground that flows to the front in light and dark steps."""
    bank(im, [(0, 116), (30, 119), (100, 117), (132, 119), (160, 116), (206, 118)], SEA, 3)
    bank(im, [(0, 124), (22, 126), (96, 124), (112, 122), (130, 124), (146, 127), (160, 129), (204, 126), (226, 123)], CYAN, 3)
    bank(im, [(0, 133), (26, 131), (70, 133), (98, 130), (114, 128), (124, 130), (138, 133), (156, 135), (200, 132), (220, 130)], DEEP, 2)
    L = Layer()
    for x, y, n in ((102, 126, 8), (134, 128, 7), (116, 121, 9), (145, 122, 8), (104, 134, 11), (128, 136, 9), (24, 129, 9), (208, 129, 9), (148, 131, 6)):
        L.rect(x, y, x + n, y, c("a4e0ff"))
        L.rect(x + 3, y + 1, x + n + 3, y + 1, c("3c8cf4"))
    put(im, L)


def house(im, x, y, w, hh, ridge, roof, wall, seed=0):
    """Gable to the front on the left, the long side of the roof runs to the right."""
    m, t = x + w // 2, y - w // 2 - 2
    L = Layer()
    L.box(x + w, y, x + w + ridge - 4, y + hh, planks([wall[0], wall[0], wall[1], wall[1]], 4, seed))
    L.tex([(x, y), (m, t), (x + w, y), (x + w, y + hh), (x, y + hh)], planks(wall, 5, seed))
    L.rect(x, y, x + 1, y + hh, WOOD[3])
    L.rect(x + w - 1, y, x + w, y + hh, WOOD[1])
    L.rect(x, y + hh - 2, x + w, y + hh, STONE[2])
    L.rect(x + w, y + hh - 2, x + w + ridge - 4, y + hh, STONE[1])
    put(im, L.ink())
    L = Layer()
    L.tex([(m, t - 1), (m + ridge, t - 1), (x + w + ridge + 3, y + 3), (x + w + 3, y + 3)], shingles(roof, 6, 4, -.9, t - 1, seed))
    L.line([(m, t - 1), (m + ridge, t - 1)], roof[3])
    put(im, L.ink())
    L = Layer()
    for i in range(3):
        L.line([(x - 4, y + 3 + i), (m, t - 2 + i)], WOOD[3 - i])
        L.line([(m, t - 2 + i), (x + w + 4, y + 3 + i)], WOOD[2 - i])
    put(im, L.ink())


def chimney(im, x, y):
    L = Layer()
    L.box(x, y + 2, x + 5, y + 11, bricks(RED, 4, 3, 6))
    L.rect(x - 1, y, x + 6, y + 1, STONE[3])
    L.rect(x + 4, y + 1, x + 6, y + 1, STONE[2])
    put(im, L.ink())


def hot_air(im, cx, cy, r=13):
    L = Layer()
    low = cy + r + 3
    for y in range(cy - r + 1, low):
        v = (y - cy) / r
        half = r * math.sqrt(max(0, .95 - v * v)) if v < .35 else r * .91 * (1 - (v - .35) * .78)
        for x in range(math.ceil(cx - half), int(cx + half) + 1):
            u = (x - cx) / max(half, 1)
            s = int((math.asin(max(-1, min(1, u))) / math.pi + .5) * 6.99)
            ramp = ((VIOLET, GOLD) if -.12 < v < .2 else (ORANGE, CREAM))[s % 2]
            lum = -.62 * u - .55 * v
            L.px(x, y, ramp[3 if lum > .55 else 2 if lum > -.12 else 1 if lum > -.6 else 0])
    put(im, L.ink())
    L = Layer()
    for a in (-3, 0, 3):
        L.line([(cx + a, low), (cx + a, low + 4)], WOOD[1])
    for y in range(low + 4, low + 10):
        for x in range(cx - 4, cx + 5):
            L.px(x, y, WOOD[3 if y == low + 4 else 1 + (x + y) % 2])
    L.dots(GLOW[2], (cx, low + 1), (cx, low + 2))
    put(im, L.ink())


def hat_shop(im):
    """Our shop: a purple house that wears the shopkeeper's felt hat as its roof."""
    L = Layer()
    L.box(30, 62, 102, 131, bricks(PLUM, 8, 4, 2))
    L.box(30, 123, 102, 131, bricks(STONE, 10, 5, 4))
    for x in (30, 99):
        L.rect(x, 62, x + 3, 131, WOOD[2])
        L.rect(x, 62, x, 131, WOOD[3])
        L.rect(x + 3, 62, x + 3, 131, WOOD[1])
        L.dots(WOOD[0], (x + 1, 82), (x + 2, 83), (x + 1, 111), (x + 2, 100), (x + 1, 124))
    put(im, L.ink())
    shop_window(im)
    shop_door(im)
    awning(im, 27, 84, 73, 81, 4, 9, ORANGE, CREAM)
    # brim, seen a little from below
    L = Layer()
    L.poly([(20, 58), (110, 58), (111, 65), (100, 69), (80, 71), (50, 71), (32, 69), (21, 65)], FELT[0])
    L.poly([(15, 54), (21, 55), (36, 60), (65, 63), (94, 60), (110, 55), (116, 53), (113, 60), (98, 65), (66, 67), (34, 65), (18, 61)], FELT[1])
    L.line([(16, 56), (35, 62), (65, 65), (92, 62)], FELT[2])
    L.line([(15, 54), (21, 55), (36, 60), (65, 63), (94, 60), (110, 55), (116, 53)], FELT[3])
    put(im, L.ink())
    # crown, tipped to one side: the right half stands higher than the left
    L = Layer()
    top = [(40, 41), (45, 36), (54, 34), (61, 35), (66, 34), (72, 28), (80, 25), (87, 27)]
    crown = [(35, 59), (37, 48)] + top + [(91, 39), (95, 59), (80, 62), (65, 63), (50, 62)]

    def felt(x, y):
        s = (x - 37) / 56 + (y - 40) * .004
        k = 3 if s < .1 else 2 if s < .5 else 1 if s < .84 else 0
        if h(x // 2, y, 7) > .93:
            k = max(0, k - 1)
        return FELT[k]
    L.tex(crown, felt)
    L.line(top, FELT[3])
    L.poly([(62, 36), (67, 35), (74, 29), (73, 35), (69, 42), (66, 46), (64, 41)], FELT[0])
    L.line([(75, 30), (74, 36), (70, 42), (67, 46)], FELT[3])
    L.tex([(36, 50), (50, 53), (65, 54), (80, 53), (93, 50), (95, 58), (80, 61), (65, 62), (50, 61), (35, 58)],
          lambda x, y: ORANGE[2 if x < 68 and h(x // 3, y // 3, 3) < .9 else 1])
    L.line([(36, 50), (50, 53), (65, 54), (80, 53), (93, 50)], ORANGE[3])
    L.line([(35, 58), (50, 61), (65, 62), (80, 61), (95, 58)], ORANGE[0])
    L.line([(36, 49), (50, 52), (65, 53), (80, 52), (93, 49)], INK)
    put(im, L.ink())
    # buckle
    L = Layer()
    L.rect(70, 52, 78, 61, GOLD[2])
    L.rect(70, 52, 78, 52, GOLD[3])
    L.rect(70, 52, 70, 61, GOLD[3])
    L.rect(78, 53, 78, 61, GOLD[1])
    L.rect(72, 54, 76, 59, ORANGE[0])
    L.rect(74, 55, 74, 58, GOLD[1])
    put(im, L.ink())
    lit_window(im, 49, 39, 8, 8, arch=True)
    # the yellow feather
    L = Layer()
    for i in range(21):
        cx = 41 - round(9 * (i / 20) ** 1.6)
        w = round(3 * math.sin(math.pi * (.12 + .86 * i / 21)))
        for x in range(cx - w, cx + w + 1):
            L.px(x, 56 - i, GOLD[3 if x < cx else 2 if x > cx else 1])
        if i % 5 == 3:
            L.px(cx + w, 56 - i, GOLD[1])
    put(im, L.ink())


def shop_window(im):
    x0, x1, y0, y1 = 37, 80, 88, 118
    L = Layer()
    L.rect(x0 - 2, y0 - 2, x1 + 2, y1 + 2, WOOD[2])
    L.rect(x0 - 2, y0 - 2, x0 - 2, y1 + 2, WOOD[3])
    L.rect(x1 + 2, y0 - 2, x1 + 2, y1 + 2, WOOD[1])

    def warm(x, y):
        d = math.hypot((x - 58) * .8, y - 93)
        return GLOW[3 if d < 9 else 2 if d < 17 else 1 if d < 25 else 0]
    L.box(x0, y0, x1, y1, warm)
    for y in (104, 118):
        L.rect(x0, y, x1, y, WOOD[2])
        L.rect(x0, y + 1, x1, y + 1, WOOD[0])
    put(im, L.ink())
    for n, x, y in (("tophat", 38, 98), ("crown", 48, 99), ("wizard", 59, 96), ("cowboy", 70, 97)):
        spr(im, n, x, y)
    for n, x, y in (("star", 37, 108), ("bunny", 50, 106), ("octo", 60, 110), ("bear", 71, 106)):
        spr(im, n, x, y)
    L = Layer()
    L.rect(33, 120, 84, 122, WOOD[3])
    L.rect(33, 122, 84, 122, WOOD[1])
    put(im, L.ink())


def shop_door(im):
    L = Layer()
    L.poly([(86, 130), (86, 88), (88, 85), (95, 85), (97, 88), (97, 130)], WOOD[3])
    L.tex([(88, 130), (88, 89), (89, 87), (94, 87), (95, 89), (95, 130)], planks(TEAL, 4, 3))
    L.rect(88, 90, 94, 101, WOOD[1])
    L.rect(89, 91, 93, 100, GLOW[2])
    L.rect(89, 91, 90, 95, GLOW[3])
    L.rect(91, 91, 91, 100, WOOD[1])
    L.rect(88, 105, 94, 105, TEAL[0])
    L.rect(88, 118, 94, 118, TEAL[0])
    L.dots(GOLD[3], (94, 110))
    L.dots(GOLD[1], (94, 111))
    put(im, L.ink())
    L = Layer()
    L.rect(84, 129, 99, 132, STONE[2])
    L.rect(84, 129, 99, 129, STONE[3])
    put(im, L.ink())


def stall(im):
    """The plushie stall with its keeper, a frog in a felt hat."""
    x0, x1 = 157, 205
    L = Layer()
    L.box(x0 + 2, 80, x1 - 2, 113, planks(cs("2c1a68 40268c 5434a8 6c48c8"), 5, 8))
    put(im, L.ink())
    glow(im, 181, 95, [(24, .14), (16, .22), (9, .3)], c("ff9a4a"), only=lambda x, y: x0 + 2 < x < x1 - 2 and 80 < y < 113)
    L = Layer()
    for a, b in ((x0 + 3, 172), (191, x1 - 3)):
        L.rect(a, 101, b, 102, WOOD[2])
        L.rect(a, 101, b, 101, WOOD[3])
    put(im, L.ink())
    spr(im, "octo", 162, 93)
    spr(im, "beanie", 193, 95)
    spr(im, "frog", 174, 91)
    L = Layer()
    for x in (x0, x1 - 3):
        L.rect(x, 80, x + 3, 133, WOOD[2])
        L.rect(x, 80, x, 133, WOOD[3])
        L.rect(x + 3, 80, x + 3, 133, WOOD[1])
    L.box(x0 - 1, 116, x1 + 1, 134, planks(WOOD, 6, 5))
    L.rect(x0 - 3, 112, x1 + 3, 115, WOOD[3])
    L.rect(x0 - 3, 115, x1 + 3, 115, WOOD[1])
    put(im, L.ink())
    L = Layer()
    edge = [(163, 123), (169, 128), (175, 123), (181, 130), (187, 123), (193, 128), (199, 123)]
    L.poly([(163, 114)] + edge + [(199, 114)], BLUE[1])
    L.line(edge, GOLD[2])
    L.line([(163, 114), (199, 114)], BLUE[3])
    L.rows(178, 117, ["...g...", "ggggggg", ".ggggg.", ".gg.gg."], {"g": GOLD[2]})
    for x in (168, 194):
        L.dots(GOLD[2], (x, 119), (x + 1, 120), (x, 121), (x - 1, 120))
    put(im, L.ink())
    spr(im, "jar", 190, 101)
    spr(im, "star", 160, 102)
    awning(im, x0 - 5, x1 + 5, 73, 81, 5, 9, PINK, CREAM)
    spr(im, "bird", 194, 65)


def balloon_stand(im):
    """Balloons tied to a barrel."""
    bunch = ((228, 91, 6, BLUE), (216, 90, 6, RED), (227, 79, 5, GOLD), (218, 78, 5, VIOLET))
    for back in (bunch[2:], bunch[:2]):
        for x, y, r, ramp in back:
            balloon(im, x, y, r, ramp, to=(222, 114))
    L = Layer()
    for y in range(112, 132):
        b = round(1.6 * math.sin((y - 112) / 19 * math.pi))
        for x in range(215 - b, 230 + b):
            s = (x - 215 + b) / (15 + 2 * b)
            if y in (115, 116, 126, 127):
                L.px(x, y, STONE[3 if s < .2 else 2 if s < .6 else 1])
            else:
                L.px(x, y, WOOD[0 if (x - 215) % 4 == 3 else 3 if s < .12 else 2 if s < .5 else 1])
    L.rect(216, 112, 228, 113, WOOD[0])
    put(im, L.ink())


def front(im):
    leaves(im, [(5, 126, 9), (15, 125, 9), (24, 129, 7)], LEAF, 5)
    leaves(im, [(247, 110, 10), (238, 116, 8), (244, 126, 11), (233, 129, 7)], LEAF, 6)
    crate(im, 27, 120, 14, 13, 1)
    crate(im, 42, 123, 12, 10, 2)
    spr(im, "party", 27, 111)
    spr(im, "pot", 87, 122)
    spr(im, "gift", 43, 115)
    spr(im, "hog", 64, 117)
    spr(im, "coon", 207, 115)
    crate(im, 205, 125, 15, 9, 3)


def frame(im):
    """Cuts the stepped shape and lays the 3px frame on its edge."""
    def inside(x, y):
        return 0 <= x < W and 0 <= y < H and (y >= 28 or (y >= 14 and 56 <= x <= 195) or 84 <= x <= 167)
    p = im.load()
    a, b = c("6a7a9e"), c("3e4968")
    for y in range(H):
        for x in range(W):
            if not inside(x, y):
                p[x, y] = (0, 0, 0, 0)
                continue
            for d in range(1, 5):
                if not all(inside(x + i, y + j) for i in (-d, 0, d) for j in (-d, 0, d)):
                    p[x, y] = (a, a, b, INK)[d - 1]
                    break


def scene():
    im = Image.new("RGBA", (W, H), INK)
    sky(im)
    far(im)
    hot_air(im, 234, 45, 11)
    ledges(im)
    ground(im)
    island(im)
    leaves(im, [(6, 92, 9), (20, 94, 9), (13, 82, 10), (8, 108, 9), (21, 110, 9)], LEAF, 4)
    hat_shop(im)
    spr(im, "cat", 59, 20)
    balloon_stand(im)
    stall(im)
    spr(im, "lantern", 153, 88)
    spr(im, "lantern", 203, 88)
    front(im)
    for x, y, r, ramp in ((147, 14, 6, RED), (136, 12, 5, GOLD), (158, 27, 5, TEAL), (180, 24, 5, VIOLET)):
        balloon(im, x, y, r, ramp, 10, 1 if x % 2 else -1)
    spr(im, "mouse", 175, 38)  # it holds on to the violet balloon
    frame(im)
    return im


def main():
    im = scene()
    assert im.size == (W, H) and set(im.getchannel("A").tobytes()) == {0, 255}
    if len(sys.argv) > 1:
        big = Image.new("RGBA", (W + 16, H + 16), (8, 8, 14, 255))
        big.alpha_composite(im, (8, 8))
        big.resize((big.width * 5, big.height * 5), Image.NEAREST).convert("RGB").save(Path(sys.argv[1]) / "backdrop.png")
    im.save(OUT_FILE)


if __name__ == "__main__":
    main()
