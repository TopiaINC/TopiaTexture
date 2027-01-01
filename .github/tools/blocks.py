#!/usr/bin/env python3
"""Draws every custom block: walls, lights, bubbles and game boards. Original Clubtopia art.

    python3 .github/tools/blocks.py

Run from the pack root; needs Pillow. Bubbles and game boards are 32x32 per block, the rest 16x16. Walls and lights tile
sideways, bubbles in every direction, and every animation loops.
"""
from places import block
import json, math
from PIL import Image

N = 32
TEX, MODEL = 'assets/clubtopia/textures/', 'assets/clubtopia/models/'
def rgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) if isinstance(h, str) else h
def mix(a, b, t): a, b, t = rgb(a), rgb(b), min(1, max(0, t)); return tuple(round(x + (y - x) * t) for x, y in zip(a, b))
def ramp(cols, t):
    """Stepped, so it stays pixel art."""
    return rgb(cols[min(len(cols) - 1, max(0, int(t * len(cols) + 1e-6)))])
def loop(cols, t):
    t = t % 1 * len(cols); i = int(t); return mix(cols[i % len(cols)], cols[(i + 1) % len(cols)], round((t - i) * 6) / 6)
def grain(x, y, s=0): return ((x * 73 + y * 151 + x * y * 31 + s * 97) % 17) / 16
OUT = {}
def save(name, frames, time=None): OUT[name] = (frames if isinstance(frames, list) else [frames], time)
def image(fn, w=N, h=N):
    im = Image.new('RGB', (w, h))
    for y in range(h):
        for x in range(w): im.putpixel((x, y), rgb(fn(x, y)))
    return im

# -- line blocks: a coloured line on a black concrete wall. The model takes the wall part straight from the
# game's own black concrete, so it blends in with the blocks around it and the pack holds no copy of it.
LINES = {'062up': ('line_purple', 0), '062middle': ('line_purple', 5), '062down': ('line_purple', 11), '063up': ('line_blue', 0)}     # texture, height of the line's lower edge
def line(top, body, core, dash, low):
    return image(lambda x, y: (top, body, dash if 5 <= x <= 10 else core, body, low)[y % 5], 16, 16)
save('line_purple', line('#c964f5', '#9a3ce2', '#6424c0', '#7431cf', '#ab45de'))
save('line_blue', line('#4deaf2', '#16b4ee', '#0a7fe0', '#1590ee', '#12c8e0'))
def line_model(tex, low):
    def box(y0, y1, t, v0):
        f = {s: {'uv': [0, v0, 16, v0 + y1 - y0], 'texture': t, 'cullface': s} for s in ('north', 'south', 'east', 'west')}
        if y0 == 0: f['down'] = {'texture': '#wall', 'cullface': 'down'}
        if y1 == 16: f['up'] = {'texture': '#wall', 'cullface': 'up'}
        return {'from': [0, y0, 0], 'to': [16, y1, 16], 'faces': f}
    parts = [box(low, low + 5, '#line', 0)]
    if low: parts.append(box(0, low, '#wall', 16 - low))
    if low + 5 < 16: parts.append(box(low + 5, 16, '#wall', 0))
    return {'parent': 'minecraft:block/block', 'textures': {'particle': '#wall', 'wall': 'minecraft:block/black_concrete', 'line': f'clubtopia:{block(tex)}'}, 'elements': parts}

# -- light bars: two bars on black that fade between pink, violet and blue, with a soft ripple along them
GLOW = ('#f01fc0', '#e01fd8', '#a02cf5', '#5a3cff', '#1f7dff', '#1f9dff', '#1f7dff', '#5a3cff', '#a02cf5', '#e01fd8')
def bars(t):
    def f(x, y):
        r = {4: 0, 5: 1, 6: 2, 9: 0, 10: 1, 11: 2}.get(y)
        if r is None: return mix('#050507', '#0e0e13', grain(x, y, 4)) if y not in (3, 7, 8, 12) else '#040406'
        return mix(loop(GLOW, t + .07 * math.sin(2 * math.pi * x / 16)), ('#ffffff', '#000000', '#1a0b38')[r], (.28, 0, .22)[r])
    return image(f, 16, 16)
save('lightbars', [bars(t / 20) for t in range(20)], 2)

# -- equalizer: five bars on a screen, with faders, a display and lamps underneath
LEVEL = ('#1b3fc4', '#1f6cf0', '#22a4f5', '#38dcee', '#a08bf0', '#d42cc0')
PANEL = ["mmmmmmmmmmmmmmmm", "m.s.s.s.s.dDdDdm", "m.s.k.s.k.DdDdDm", "m.k.s.s.s......m", "m.s.s.k.s.a.b.c.", "m.s.s.s.s......m", "mmmmmmmmmmmmmmmm"]
def equal(t, T=12):
    hs = [min(6, max(1, round(3.4 + 1.6 * math.sin(2 * math.pi * (t / T + b * .27)) + 1.4 * math.sin(2 * math.pi * (2 * t / T + b * .39))))) for b in range(5)]
    def f(x, y):
        if y < 9:
            if x in (0, 15): return '#15151b'
            b, i = divmod(x - 1, 3); lv = 7 - y
            if i == 2 or not 0 <= lv < 6: return '#050508'
            if lv >= hs[b]: return '#0b0c16'
            return mix(LEVEL[lv], '#ffffff', .22 if i == 0 else 0)
        c = PANEL[y - 9][x]
        if c in 'abc': return ('#38dcee', '#a08bf0', '#d42cc0')['abc'.index(c)] if (t // 2 + 'abc'.index(c)) % 3 == 0 else '#3a3c48'
        return {'m': '#1b1b22', '.': '#111116', 's': '#050508', 'k': '#a9afbd', 'd': '#2d7f94', 'D': '#1c5568'}[c]
    return image(f, 16, 16)
save('equalizer', [equal(t) for t in range(12)], 2)

# -- bubbles: solid blue bubbles packed on dark blue, all rising together so they never touch
WATER = ('#160d58', '#1a1066', '#1f1474', '#251a86')
BUBBLES = [(7, 9, 9), (5, 24, 19), (4, 25, 5), (4.5, 8.5, 24.5), (2.5, 16.5, 28.5), (2, 16, 18), (2, 30, 28), (1.5, 17.5, 2.5), (1.5, 1.5, 17.5), (1.5, 31.5, 12.5)]      # radius, centre
def apart(a, b): return math.hypot(*(min(abs(p - q), N - abs(p - q)) for p, q in zip(a[1:], b[1:]))) - a[0] - b[0]
assert all(apart(a, b) > .5 for i, a in enumerate(BUBBLES) for b in BUBBLES[:i]), 'bubbles touch'
def bubbles(t):
    im = image(lambda x, y: ramp(WATER, (math.sin(2 * math.pi * ((x + y) / N - t)) + .6 * math.sin(2 * math.pi * ((x - 2 * y) / N + t)) + 1.6) / 3.2)); px = im.load()
    for r, cx, cy in BUBBLES:
        cx += round(math.sin(2 * math.pi * t)); cy -= round(N * t)
        for Y in range(math.floor(cy - r) - 1, math.ceil(cy + r) + 1):
            for X in range(math.floor(cx - r) - 1, math.ceil(cx + r) + 1):
                dx, dy = X + .5 - cx, Y + .5 - cy; d = math.hypot(dx, dy)
                if d > r: continue
                lit = -(dx + dy) / (r * 1.42); a = math.atan2(dx - dy, -dx - dy)      # a: angle from the top left
                c = '#08bdf5' if lit > -.35 else '#0aa2e2'
                if r > 2 and d > r - 1.1: c = '#5fdcff' if lit > .45 else '#0a7cc0' if lit < -.45 else c
                if r > 3 and r * .5 < d < r * .8 and abs(a) < .5: c = '#d6f7ff'
                if r > 6 and r * .55 < d < r * .75 and abs(abs(a) - math.pi) < .45: c = '#5fdcff'
                if r <= 3 and dx < 0 and dy < 0 and d < r * .75: c = '#8be8ff'
                px[X % N, Y % N] = rgb(c)
    return im
save('bubbles', [bubbles(t / 64) for t in range(64)], 2)

# -- tic tac toe: 2x2 blocks per tile. Chunky glossy pieces on dark slate
def rbox(x, y, cx, cy, hw, r):
    qx, qy = abs(x - cx) - hw + r, abs(y - cy) - hw + r
    return math.hypot(max(qx, 0), max(qy, 0)) + min(max(qx, qy), 0) - r
def tile(sign=None, frame=('#c3cbe2', '#8590b4', '#5a648c'), piece=None):
    """sign: distance to the piece's edge, negative inside. frame: light, base, dark. piece: shine, light, base, side, deep side."""
    def f(x, y):
        X, Y = x + .5, y + .5; e = rbox(X, Y, 32, 32, 32, 6)
        if e > -1: return '#0c0d18'
        if e > -4.2:                                           # frame, lit from the top left
            if e > -2.1: return frame[0] if X + Y < 58 else frame[2] if X + Y > 78 else frame[1]
            return frame[1] if X + Y < 78 else frame[2]
        if e > -5.2: return '#14162a'
        c = mix('#353b5e', '#262a48', round(Y / 64 * 5) / 5)
        if 40 < X + Y < 50 or 54 < X + Y < 57: c = mix(c, '#6f7aa8', .2)      # diagonal gloss
        if e > -6.3: c = mix(c, '#0c0d18', .4) if X + Y < 64 else mix(c, '#6f7aa8', .3)
        if sign:
            D = 4                                              # the piece is this thick, seen from slightly above
            face, body = sign(X, Y), min(sign(X, Y - k) for k in range(D + 1))
            if face <= 0:
                up = sign(X - .9, Y - .9)
                if face > -1.3 and up > face + .5: return piece[0]
                if face > -2.6 and up > face + .5: return piece[1]
                return piece[2]
            if body <= 0: return piece[3] if sign(X, Y - 2) <= 0 else piece[4]
            if body <= 1.1: return '#0c0d18'
            if min(sign(X - 2, Y - k) for k in range(D + 3)) <= 1: c = mix(c, '#0c0d18', .4)
        return c
    return image(f, 64, 64)
def cross(x, y):
    """Four rounded arms that get wider towards the ends."""
    u, v = (x - 32 + y - 30) / math.sqrt(2), (x - 32 - y + 30) / math.sqrt(2)
    arm = lambda a, b: max(abs(b) - 3.6 - abs(a) * .11, abs(a) - 18) if abs(a) < 15 else math.hypot(abs(a) - 14.6, max(0, abs(b) - 2)) - 3.6
    return min(arm(u, v), arm(v, u))
def ring(x, y): return abs(math.hypot(x - 32, y - 30) - 12.6) - 4.6
TILES = {'tile': tile(), 'x': tile(cross, ('#7fe9ff', '#25b4e6', '#1a6cb4'), ('#ffffff', '#b4f4ff', '#5fd6f2', '#2485cc', '#1b5fa6')),
         'o': tile(ring, ('#ffc56b', '#f98a2b', '#c94a24'), ('#fff6c8', '#ffd45e', '#ffae2b', '#e0632a', '#b03c24'))}
for k, im in TILES.items():
    for q, (a, b) in dict(tl=(0, 0), tr=(1, 0), bl=(0, 1), br=(1, 1)).items(): save(f'ttt_{k}_{q}', im.crop((a * N, b * N, a * N + N, b * N + N)))

# -- connect four: one block per hole
def star(dx, dy, R):
    a = math.atan2(dx, -dy) % (2 * math.pi / 5); a = min(a, 2 * math.pi / 5 - a); d = math.hypot(dx, dy)
    x, y = d * math.sin(a), d * math.cos(a); r = R * .48; ix, iy = r * math.sin(math.pi / 5), r * math.cos(math.pi / 5)
    return (x * (iy - R) - (y - R) * ix) > 0          # inside the edge from the tip to the inner corner
def cell(disc=None):
    def f(x, y):
        dx, dy = x + .5 - 16, y + .5 - 16; d = math.hypot(dx, dy)
        if d > 14:
            if d < 15.2: return '#2b1a78' if dy < 0 else '#9a86ff'
            c = mix('#4a35c0', '#5540d0', grain(x // 2, y // 2, 5))
            return mix(c, '#7f6cf0', .6) if y == 0 or x == 0 else mix(c, '#2b1a78', .5) if y == 31 or x == 31 else c
        if not disc: return '#07060f' if math.hypot(dx, dy - 3.5) > 13.6 and dy < 0 else mix('#120e26', '#1c1638', (y - 6) / 22)
        hi, base, lo, dk = disc
        if d > 13: return '#0b0914'
        if d > 9.6: return hi if dx + dy < -9 else dk if dx + dy > 9 else base
        if d > 8.6: return dk if dx + dy < 0 else hi
        if star(dx, dy - .3, 7.4): return hi if dy < 1 else mix(hi, base, .5)
        return lo
    return image(f)
save('c4_empty', cell()); save('c4_red', cell(('#ff9aa8', '#f0405e', '#c8284c', '#8a1540'))); save('c4_yellow', cell(('#fff1a0', '#ffc42e', '#ea9a1c', '#a85a10')))

def write():
    for n, (fs, time) in OUT.items():
        w, h = fs[0].size; o = Image.new('RGB', (w, h * len(fs)))
        for i, f in enumerate(fs): o.paste(f, (0, h * i))
        o.save(TEX + block(n) + '.png', optimize=True)
        if time: json.dump({'animation': {'frametime': time, 'interpolate': n == 'lightbars'}}, open(TEX + block(n) + '.png.mcmeta', 'w'), indent=2)
        if n[:5] == 'line_': continue
        side, cap = f'clubtopia:{block(n)}', 'minecraft:block/granite' if n in ('equalizer', 'lightbars') else f'clubtopia:{block(n)}'
        json.dump({'parent': 'minecraft:block/cube', 'textures': {'particle': side, **{s: side for s in ('north', 'south', 'east', 'west')}, 'up': cap, 'down': cap}}, open(MODEL + block(n) + '.json', 'w'), indent=2)
    for n, l in LINES.items(): json.dump(line_model(*l), open(MODEL + block(n) + '.json', 'w'), indent=2)
if __name__ == '__main__':
    assert bubbles(1.0).tobytes() == OUT['bubbles'][0][0].tobytes() and bars(1.0).tobytes() == OUT['lightbars'][0][0].tobytes() and equal(12).tobytes() == OUT['equalizer'][0][0].tobytes(), 'an animation does not loop'
    write(); print(len(OUT) - 2 + len(LINES), 'blocks')
