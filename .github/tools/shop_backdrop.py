#!/usr/bin/env python3
"""Draws the backdrop on the wall behind the shopkeeper: a market somewhere in space, in our own world.

    python3 shop_backdrop.py [preview folder]

252 x 180, 36 px per block, with one step at the top. It is a font glyph, and those stop at 256 px.
Light comes from the upper left. Everything is drawn back to front; each thing is its own layer that
gets a 1px dark outline.
In the game the shopkeeper hides x 89-158 from y 125, their yellow name sits at x 89-169, y 105-117:
keep x 84-174, y 98-122 plain violet.
"""
import math
import random
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

W, H = 252, 180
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
AUTUMN = cs("b04428 ec8028 ffc838 fff48c")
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
        """An outline: every clear pixel beside a drawn one (not diagonally)."""
        solid = self.im.getchannel("A").point(lambda v: 255 if v else 0)
        near = Image.new("L", (W, H))
        for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            t = Image.new("L", (W, H))
            t.paste(solid, d)
            near = ImageChops.lighter(near, t)
        self.im.paste(col, (0, 0, W, H), ImageChops.subtract(near, solid))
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
    "wizard": ([".....bb..", "....bbcc.", "....bbc..", "...bbyc..", "...bbbc..", "..byybcc.", "..bybbcc.", "ooooooooo"],
               {"b": VIOLET[2], "c": VIOLET[1], "y": GOLD[3], "o": VIOLET[1]}),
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
    base = [20, 35, 50, 64, 78, 92, 110, 134, 152, 170, 187, 205, 226]
    cuts = []
    for b, x in enumerate(base):
        rnd = random.Random(70 + b)
        knots = [x + 11 + rnd.randint(-3, 3)] + [x + rnd.randint(-7, 7) for _ in range(3)] + [x - 6, x - 9]
        at = [0, 22, 46, 70, 96, H]
        row = []
        for (y0, y1), (k0, k1) in zip(zip(at, at[1:]), zip(knots, knots[1:])):
            row += [k0 + (k1 - k0) * (y - y0) / (y1 - y0) for y in range(y0, y1)]
        cuts.append(row)
    for y in range(H):
        for x in range(W):
            L.px(x, y, SKY[sum(x > row[y] for row in cuts)])
    rnd = random.Random(12)
    p = L.p
    for _ in range(100):
        x, y = rnd.randrange(4, W - 4), rnd.randrange(4, 84)
        L.px(x, y, mix(p[x, y], c("f4e6ff"), rnd.choice((.3, .5, .85))))
    for x, y, big in ((43, 9, 0), (84, 8, 1), (124, 9, 0), (134, 27, 1), (204, 11, 1), (38, 28, 0), (80, 40, 0), (118, 40, 0), (190, 34, 0),
                      (152, 57, 1), (92, 73, 1), (241, 52, 1), (172, 72, 0), (128, 76, 0)):
        o = p[x, y]
        L.dots(c("ffffff"), (x, y))
        L.dots(mix(o, c("ffffff"), .6), (x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))
        if big:
            L.dots(mix(o, c("ffffff"), .3), (x + 2, y), (x - 2, y), (x, y + 2), (x, y - 2))
    put(im, L)
    # comet
    L = Layer()
    tail = cs("3c2a9c 5a48d0 8c86f4 d8e4ff")
    for i in range(27):
        w = 3 - i // 8
        for j in range(-(w // 2), w - w // 2):
            L.px(97 + i, 33 - i // 2 + j, tail[max(0, 3 - i // 7 - (j != 0))])
    L.rows(93, 31, [".www.", "wwwwb", "wwwbb", "wwbbb", ".bbb."], {"w": c("ffffff"), "b": c("a4ecff")})
    put(im, L)
    # a warm giant with weather bands, and the small moons
    L = Layer()
    a, b, d = cs("7a1f58 c4483c ff8a3c ffc470"), cs("8a3050 e07a4c ffc06c fff0b0"), cs("6a1650 a83048 e85a48 ff9870")
    stripes(L, 160, 29, 16, [b, a, b, d, a, b, d, a], .32)
    L.dots(c("fff0b0"), *[(x, 34) for x in range(163, 168)], *[(x, 33) for x in range(164, 167)])
    put(im, L.ink())
    for x, y, r, ramp in ((185, 13, 4, cs("1a6aa8 2fb4d8 84f0ec e8ffff")), (207, 37, 6.4, cs("3a1f9c 5a48e0 86a0ff d0f0ff"))):
        L = Layer()
        L.ball(x, y, r, r, ramp)
        if r > 5:
            L.dots(ramp[1], (205, 36), (206, 36), (205, 37), (209, 39), (210, 39), (206, 41))
        put(im, L.ink())
    cloud(im, 40, 9, 1, ICE)
    cloud(im, 58, 46, 0, ICE, True)
    cloud(im, 0, 64, 2, ICE)
    cloud(im, 92, 13, 1, DUSK)
    cloud(im, 126, 39, 0, LILAC)
    cloud(im, 100, 60, 1, DUSK, True)
    cloud(im, 176, 45, 1, ROSE)
    cloud(im, 217, 27, 0, ROSE, True)
    cloud(im, 154, 66, 2, LILAC, True)


def far(im):
    """Cloud banks. Behind the name lies one plain violet hill."""
    bank(im, [(0, 88), (12, 84), (60, 86), (74, 82), (88, 86), (100, 92)], cs("0c55a4 1484cc 2cb4e4 9cf4ff"))
    bank(im, [(92, 86), (104, 81), (118, 77), (138, 80), (152, 84), (164, 87)], cs("4c1490 6c1ca8 8c2cc0 c050e0"), 4)
    bank(im, [(158, 90), (166, 84), (176, 79), (190, 74), (210, 78), (224, 72), (240, 68)], cs("7414a4 a41cb8 d43acc ff86e4"))
    bank(im, [(66, 100), (74, 96), (86, 92), (104, 89), (126, 91), (144, 88), (160, 92), (174, 95), (184, 99)], cs("2a0f6a 2a0f6a 38188a 6a3cc8"), 4)
    bank(im, [(70, 131), (84, 127), (100, 124), (126, 126), (150, 124), (170, 128)], cs("8c1cac b428bc e44cc8 ff9ce4"), 3)
    bank(im, [(70, 136), (90, 132), (112, 130), (134, 132), (152, 130), (172, 134)], cs("e04cbc ff78c8 ffa4d4 ffdcec"), 3)


SEA = cs("1636a0 1f56d0 3c8cf4 a4e0ff")
CYAN = cs("0f7cc0 18acd8 4cdcec d4ffff")
DEEP = cs("142880 1c3cac 2c60d8 74b8ff")


def pane(im, x, y, w=3, hh=4):
    """A small lit window."""
    L = Layer()
    L.rect(x, y, x + w - 1, y + hh - 1, GLOW[2])
    L.rect(x, y, x + w - 2, y + hh // 2, GLOW[3])
    put(im, L.ink())


def lighthouse(im, cx, y0, y1):
    """A striped tower that leans a little and wears a violet cap."""
    L = Layer()
    for y in range(y0, y1 + 1):
        t = (y - y0) / (y1 - y0)
        half = 5 + 3 * t
        for x in range(math.ceil(cx - half), int(cx + half) + 1):
            u = (x - cx) / half
            ramp = (CREAM, PINK)[int((y - y0 + 2 - 2 * u * u) // 8) % 2]
            L.px(x, y, ramp[3 if u < -.55 else 2 if u < .15 else 1 if u < .7 else 0])
    put(im, L.ink())
    pane(im, cx - 2, y0 + 12)
    pane(im, cx, y0 + 30)
    L = Layer()
    L.rect(cx - 7, y0 - 2, cx + 7, y0, WOOD[2])
    L.rect(cx - 7, y0 - 2, cx + 7, y0 - 2, WOOD[3])
    L.rect(cx - 4, y0 - 9, cx + 4, y0 - 3, GLOW[2])
    L.rect(cx - 3, y0 - 9, cx - 1, y0 - 3, GLOW[3])
    L.rect(cx + 3, y0 - 9, cx + 4, y0 - 3, GLOW[1])
    L.rect(cx + 1, y0 - 9, cx + 1, y0 - 3, WOOD[1])
    put(im, L.ink())
    L = Layer()
    for i, w in enumerate((0, 1, 2, 4, 5, 6)):
        y = y0 - 15 + i
        L.rect(cx - w, y, cx + w, y, VIOLET[2])
        L.rect(cx - w, y, cx - w // 2, y, VIOLET[3])
        L.line([(cx + (w + 1) // 2, y), (cx + w, y)], VIOLET[1])
    L.rect(cx, y0 - 18, cx, y0 - 16, GOLD[2])
    put(im, L.ink())


def ledges(im):
    """Terraces with colourful houses, from far to near."""
    bank(im, [(176, 100), (179, 92), (184, 87), (222, 90), (230, 94)], SEA)
    leaves(im, [(181, 80, 6), (179, 73, 5), (184, 74, 5)], LIME, 3)
    house(im, 189, 66, 17, 20, 13, ORANGE, MINT, 1)
    lit_window(im, 195, 67, 5, 8, arch=True)
    chimney(im, 210, 50)
    bank(im, [(216, 113), (224, 109), (246, 111)], DEEP)
    lighthouse(im, 236, 67, 110)
    # a hamlet across the plain, beside the shopkeeper
    bank(im, [(66, 139), (92, 136), (110, 134), (128, 137), (152, 133), (184, 137)], SEA, 3)
    leaves(im, [(95, 132, 4), (99, 134, 3)], LIME, 7)
    house(im, 114, 132, 7, 5, 5, ORANGE, MINT, 5)
    house(im, 101, 129, 9, 8, 6, ORANGE, BLUE, 1)
    leaves(im, [(136, 133, 4), (140, 129, 5), (143, 133, 4)], AUTUMN, 8)
    house(im, 160, 130, 9, 8, 7, RED, VIOLET, 3)
    house(im, 149, 133, 7, 7, 5, ORANGE, PINK, 4)
    for x, y in ((104, 130), (163, 131), (151, 134)):
        pane(im, x, y)
    bank(im, [(222, 143), (232, 139)], CYAN)
    house(im, 233, 121, 13, 17, 12, ORANGE, AQUA, 3)
    pane(im, 237, 123, 5, 6)


def island(im):
    """A small house on a floating rock."""
    L = Layer()
    for y in range(47, 60):
        d = y - 47
        l, r = 6 + d * 2 // 3 + (d > 6) * 2, 31 - d - (d > 4) * 2
        for x in range(l, r + 1):
            L.px(x, y, SEA[3 if d == 0 else 2 if d < 3 else 1 if x < 17 - d // 3 else 0])
    put(im, L.ink())
    house(im, 10, 37, 11, 9, 7, ORANGE, PINK, 2)
    pane(im, 14, 38, 4, 5)


def flow(im, spans):
    """Short ripples: a light line with a darker one under it."""
    L = Layer()
    for x, y, n in spans:
        L.rect(x, y, x + n, y, c("d4f6ff"))
        L.rect(x + 3, y + 1, x + n + 4, y + 1, c("5cb4ff"))
    put(im, L)


def ground_back(im):
    bank(im, [(0, 142), (20, 139), (70, 141), (92, 143), (116, 141), (146, 143), (170, 141), (186, 138), (232, 142)], SEA, 3)


def ground(im):
    """Blue ground that flows to the front in light and dark steps."""
    bank(im, [(0, 152), (14, 150), (72, 149), (80, 147), (94, 149), (118, 147), (136, 149), (156, 151), (172, 149), (182, 147), (230, 149), (240, 151)],
         CYAN, 3)
    bank(im, [(0, 164), (22, 162), (40, 160), (58, 158), (78, 156), (100, 154), (122, 152), (142, 154), (154, 157), (168, 159), (196, 161), (222, 163),
              (238, 161)], SEA, 4)
    bank(im, [(0, 168), (30, 170), (62, 172), (96, 170), (112, 167), (128, 165), (150, 163), (172, 165), (188, 168), (206, 170), (234, 168)], CYAN, 4)
    bank(im, [(0, 173), (24, 171), (48, 174), (92, 176), (126, 174), (146, 171), (164, 173), (190, 175), (216, 173), (236, 171)], DEEP, 2)
    flow(im, ((46, 165, 7), (84, 151, 8), (104, 160, 9), (156, 168, 9), (92, 165, 6), (160, 154, 7), (202, 154, 6), (198, 165, 7), (6, 158, 5)))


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
    L.box(18, 90, 73, 149, bricks(PLUM, 8, 4, 2))
    L.box(18, 142, 73, 149, bricks(STONE, 9, 4, 4))
    for x in (18, 71):
        L.rect(x, 90, x + 2, 149, WOOD[2])
        L.rect(x, 90, x, 149, WOOD[3])
        L.rect(x + 2, 90, x + 2, 149, WOOD[1])
        L.dots(WOOD[0], (x + 1, 112), (x + 1, 129), (x + 1, 144))
    put(im, L.ink())
    shop_window(im)
    shop_door(im)
    awning(im, 16, 57, 98, 104, 3, 7, ORANGE, CREAM)
    # brim, seen a little from below
    L = Layer()
    L.poly([(16, 87), (76, 87), (75, 92), (67, 95), (57, 97), (35, 97), (25, 95), (17, 92)], FELT[0])
    L.poly([(12, 83), (16, 84), (26, 88), (46, 91), (66, 88), (76, 84), (80, 82), (78, 88), (68, 92), (46, 94), (24, 92), (14, 88)], FELT[1])
    L.line([(13, 85), (26, 90), (46, 93), (64, 90)], FELT[2])
    L.line([(12, 83), (16, 84), (26, 88), (46, 91), (66, 88), (76, 84), (80, 82)], FELT[3])
    put(im, L.ink())
    # crown, tipped to one side: the right half stands higher than the left
    L = Layer()
    top = [(27, 70), (31, 66), (37, 64), (43, 65), (46, 64), (51, 60), (57, 58), (62, 60)]
    crown = [(24, 88), (25, 78)] + top + [(65, 70), (68, 88), (57, 90), (46, 91), (35, 90)]

    def felt(x, y):
        s = (x - 26) / 41 + (y - 68) * .004
        k = 3 if s < .1 else 2 if s < .5 else 1 if s < .84 else 0
        if h(x // 2, y, 7) > .94:
            k = max(0, k - 1)
        return FELT[k]
    L.tex(crown, felt)
    L.line(top, FELT[3])
    L.poly([(44, 66), (48, 64), (52, 62), (51, 67), (48, 73), (46, 75), (44, 71)], FELT[0])
    L.line([(53, 62), (52, 67), (49, 72), (47, 75)], FELT[3])
    L.tex([(24, 80), (35, 82), (46, 83), (57, 82), (67, 80), (68, 86), (57, 89), (46, 90), (35, 89), (24, 86)],
          lambda x, y: ORANGE[2 if x < 48 else 1])
    L.line([(24, 80), (35, 82), (46, 83), (57, 82), (67, 80)], ORANGE[3])
    L.line([(24, 86), (35, 89), (46, 90), (57, 89), (68, 86)], ORANGE[0])
    L.line([(25, 79), (35, 81), (46, 82), (57, 81), (66, 79)], INK)
    put(im, L.ink())
    L = Layer()
    L.rect(50, 81, 57, 89, GOLD[2])
    L.rect(50, 81, 57, 81, GOLD[3])
    L.rect(50, 81, 50, 89, GOLD[3])
    L.rect(57, 82, 57, 89, GOLD[1])
    L.rect(52, 83, 55, 87, ORANGE[0])
    put(im, L.ink())
    lit_window(im, 34, 69, 6, 7, arch=True)
    # the yellow feather
    L = Layer()
    for i in range(19):
        cx = 28 - round(9 * (i / 18) ** 1.6)
        w = round(2.6 * math.sin(math.pi * (.12 + .86 * i / 19)))
        for x in range(cx - w, cx + w + 1):
            L.px(x, 85 - i, GOLD[3 if x < cx else 2 if x > cx else 1])
    put(im, L.ink())


def shop_window(im):
    x0, x1, y0, y1 = 23, 54, 108, 137
    L = Layer()
    L.rect(x0 - 1, y0 - 1, x1 + 1, y1 + 1, WOOD[2])
    L.rect(x1 + 1, y0 - 1, x1 + 1, y1 + 1, WOOD[1])

    def warm(x, y):
        d = math.hypot((x - 38) * .9, y - 112)
        return GLOW[3 if d < 8 else 2 if d < 15 else 1 if d < 22 else 0]
    L.box(x0, y0, x1, y1, warm)
    L.rect(x0, 122, x1, 122, WOOD[2])
    L.rect(x0, 123, x1, 123, WOOD[0])
    put(im, L.ink())
    for n, x, y in (("tophat", 24, 116), ("crown", 34, 117), ("wizard", 45, 114)):
        spr(im, n, x, y)
    for n, x, y in (("star", 23, 128), ("bunny", 35, 126), ("bear", 45, 126)):
        spr(im, n, x, y)
    L = Layer()
    L.rect(20, 139, 57, 141, WOOD[3])
    L.rect(20, 141, 57, 141, WOOD[1])
    put(im, L.ink())


def shop_door(im):
    L = Layer()
    L.poly([(59, 148), (59, 108), (61, 105), (67, 105), (69, 108), (69, 148)], WOOD[3])
    L.tex([(61, 148), (61, 109), (62, 107), (66, 107), (67, 109), (67, 148)], planks(TEAL, 3, 3))
    L.rect(61, 111, 67, 121, WOOD[1])
    L.rect(62, 112, 66, 120, GLOW[2])
    L.rect(62, 112, 63, 116, GLOW[3])
    L.rect(64, 112, 64, 120, WOOD[1])
    L.rect(61, 125, 67, 125, TEAL[0])
    L.rect(61, 138, 67, 138, TEAL[0])
    L.dots(GOLD[3], (66, 130))
    put(im, L.ink())
    L = Layer()
    L.rect(57, 148, 72, 151, STONE[2])
    L.rect(57, 148, 72, 148, STONE[3])
    put(im, L.ink())


def stall(im):
    """The plushie stall with its keeper, a frog in a felt hat."""
    x0, x1 = 184, 226
    L = Layer()
    L.box(x0 + 2, 100, x1 - 2, 126, planks(cs("2c1a68 40268c 5434a8 6c48c8"), 5, 8))
    put(im, L.ink())
    glow(im, 205, 112, [(22, .14), (15, .22), (9, .3)], c("ff9a4a"), only=lambda x, y: x0 + 2 < x < x1 - 2 and 100 < y < 126)
    spr(im, "frog", 198, 106)
    L = Layer()
    for x in (x0, x1 - 2):
        L.rect(x, 100, x + 2, 146, WOOD[2])
        L.rect(x, 100, x, 146, WOOD[3])
        L.rect(x + 2, 100, x + 2, 146, WOOD[1])
    L.box(x0 - 1, 128, x1 + 1, 146, planks(WOOD, 6, 5))
    L.rect(x0 - 2, 125, x1 + 2, 128, WOOD[3])
    L.rect(x0 - 2, 128, x1 + 2, 128, WOOD[1])
    put(im, L.ink())
    L = Layer()
    edge = [(190, 135), (195, 140), (200, 135), (205, 142), (210, 135), (215, 140), (220, 135)]
    L.poly([(190, 127)] + edge + [(220, 127)], BLUE[1])
    L.line(edge, GOLD[2])
    L.line([(190, 127), (220, 127)], BLUE[3])
    L.rows(202, 130, ["...g...", "ggggggg", ".ggggg.", ".gg.gg."], {"g": GOLD[2]})
    for x in (195, 215):
        L.dots(GOLD[2], (x, 131), (x + 1, 132), (x, 133), (x - 1, 132))
    put(im, L.ink())
    spr(im, "octo", 188, 117)
    spr(im, "jar", 213, 114)
    awning(im, x0 - 4, x1 + 4, 93, 100, 4, 7, PINK, CREAM)
    spr(im, "lantern", 179, 106)
    spr(im, "bird", 212, 85)


def shade(im, x0, x1, y):
    """The shadow of something that stands on the ground, longer on the right."""
    p = im.load()
    for j, (a, b) in enumerate(((0, 2), (-1, 5), (0, 6), (3, 5))):
        for x in range(x0 + a, x1 + b + 1):
            if 0 <= x < W:
                p[x, y - 1 + j] = mix(p[x, y - 1 + j], c("0c1450"), .55)


def front(im):
    leaves(im, [(12, 150, 6), (5, 146, 7), (5, 154, 5)], LEAF, 5)
    leaves(im, [(238, 151, 5), (246, 146, 7), (246, 153, 6)], LEAF, 11)
    for a, b, y in ((13, 25, 163), (28, 39, 166), (45, 51, 153), (66, 77, 170), (178, 192, 170), (214, 226, 167), (233, 240, 170)):
        shade(im, a, b, y)
    crate(im, 13, 151, 13, 12, 1)
    crate(im, 28, 155, 12, 11, 2)
    spr(im, "party", 15, 141)
    spr(im, "gift", 29, 146)
    spr(im, "pot", 44, 145)
    balloon(im, 81, 131, 5, RED, to=(65, 164))
    spr(im, "hog", 63, 152)
    spr(im, "coon", 180, 150)
    crate(im, 178, 160, 15, 11, 3)
    crate(im, 214, 157, 13, 11, 4)
    spr(im, "star", 215, 147)
    spr(im, "bunny", 233, 158)


def frame(im):
    """Cuts the stepped shape and lays the 3px frame on its edge."""
    def inside(x, y):
        return 0 <= x < W and 0 <= y < H and (y >= 18 or 36 <= x <= 215)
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
    hot_air(im, 62, 28, 11)
    ledges(im)
    ground_back(im)
    island(im)
    L = Layer()
    L.poly([(7, 146), (8, 124), (11, 124), (12, 146)], WOOD[1])
    L.line([(8, 146), (9, 124)], WOOD[3])
    put(im, L.ink())
    leaves(im, [(6, 122, 6), (14, 122, 5), (10, 113, 7), (8, 106, 5)], AUTUMN, 4)
    hat_shop(im)
    spr(im, "cat", 36, 51)
    stall(im)
    ground(im)
    front(im)
    for x, y, r, ramp in ((112, 47, 6, RED), (122, 60, 5, GOLD), (99, 60, 5, TEAL), (143, 66, 5, VIOLET)):
        balloon(im, x, y, r, ramp, 10, 1 if x % 2 else -1)
    spr(im, "mouse", 138, 80)  # it holds on to the violet balloon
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
