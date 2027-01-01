#!/usr/bin/env python3
"""Draws what stands around the boards of Connect Four and Tic Tac Toe: the frame with the name, the city behind it and the floor.

    python3 .github/tools/board_scene.py preview <folder>

Everything is 32 px to a block, like the tiles (c4_*, ttt_*) from blocks.py that fill the frame. Letters, people and towers
come from the signs of the selector, so the games look like the lobby.
"""
import os, sys
from PIL import Image
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import selector_wall as X
S, C, W, c, cs, mix, INK, WHITE = X.S, X.C, X.W, X.c, X.cs, X.mix, X.INK, X.WHITE
S.FAT.update({'F': '####### ####### ##..... ######. ######. ##..... ##..... ##.....', 'U': '##...## ##...## ##...## ##...## ##...## ##...## ####### .#####.'})
N, HEAD, WING, TEX = 32, 64, 16, 'assets/clubtopia/textures/block/'
SKY_W, SKY_H, GROUND = 24 * N, 15 * N, 14 * N            # one of the four equal walls of the city: size, and the row its street starts
# columns, rows, pixels to a cell, the colours of the frame (dark to light), letters, their side, the bulbs
GAMES = {
    'connectfour': ('CONNECT FOUR', 7, 6, 32, '2b1a78 4a35c0 5540d0 9a86ff', 'ffffff fff4b8 ffd84c ffae2c', '8c2410 d0501c', ('ffd84c', 'ff5a78')),
    'tictactoe': ('TIC TAC TOE', 3, 3, 64, '1c2040 343c6c 444e88 98a4d8', 'ffffff d4f8ff 70e4ff 2cb0f4', '14407c 1c6cb0', ('5cdcff', 'ff9a30')),
}
def canvas(w, h):
    S.BW, S.BH = C.BW, C.BH = w, h; X.G.BW = w; C.F = None; W.W, W.H = w + 36, h + 92
    return Image.new('RGBA', (W.W, W.H))

def frame(game):
    """The case of the board. The cells stay open: the tiles are behind it."""
    name, cols, rows, cell, ramp, letters, side, bulbs = GAMES[game]; w, h = cols * cell + 2 * N, rows * cell + 2 * N + HEAD
    im = canvas(w + 2 * WING, h); q = cs(ramp); L = W.Layer()
    def box(x0, y0, x1, y1):
        L.rect(x0 + 2, y0, x1 - 2, y1, INK); L.rect(x0, y0 + 2, x1, y1 - 2, INK)
        L.rect(x0 + 2, y0 + 2, x1 - 2, y1 - 2, q[1]); L.rect(x0 + 2, y0 + 2, x1 - 2, y0 + 4, q[3]); L.rect(x0 + 2, y0 + 2, x0 + 4, y1 - 2, q[2])
        L.rect(x0 + 2, y1 - 5, x1 - 2, y1 - 2, q[0]); L.rect(x1 - 4, y0 + 5, x1 - 2, y1 - 2, q[0])
    o = WING; box(o, HEAD, o + w - 1, h - 1); box(0, 0, w + 2 * o - 1, HEAD + 3)
    L.rect(9, 9, w + 2 * o - 10, HEAD - 7, INK); L.rect(11, 11, w + 2 * o - 12, HEAD - 9, c('140c34'))              # the dark plate of the name
    def bulb(x, y, col):
        L.rect(x - 4, y - 3, x + 3, y + 2, INK); L.rect(x - 3, y - 4, x + 2, y + 3, INK)
        L.rect(x - 3, y - 2, x + 2, y + 1, c(col)); L.rect(x - 2, y - 3, x + 1, y + 2, c(col)); L.rect(x - 2, y - 2, x - 1, y - 1, WHITE)
    n = 0
    for x in range(o + N + 16, o + w - N, N): bulb(x, HEAD + 17, bulbs[n % 2]); bulb(x, h - 17, bulbs[(n + 1) % 2]); n += 1
    for k, y in enumerate(range(HEAD + N + 16, h - N, N)): bulb(o + 16, y, bulbs[k % 2]); bulb(o + w - 17, y, bulbs[(k + 1) % 2])
    L.rect(o + N - 3, HEAD + N - 3, o + w - N + 2, h - N + 2, INK)
    W.put(im, L); S.title(im, name, 3, letters, side, 4, (HEAD - h) // 2 + 2)
    im = im.crop((0, 0, w + 2 * o, h)); im.paste((0, 0, 0, 0), (o + N, HEAD + N, o + w - N, h - N)); return im

def towers(im, seed, ramp, tall, lit):
    """A row of wide towers from edge to edge. Calm on purpose: a few purple windows, and none on the row at the back."""
    q = cs(ramp); L = W.Layer(); x = n = 0
    while x < SKY_W:
        w = 40 + int(W.h(seed, n, 3) * 5) * 8; w = SKY_W - x if SKY_W - x - w < 40 else w; h = round((tall[0] + W.h(seed, n, 4) * (tall[1] - tall[0])) / 8) * 8; t = GROUND - h; e = x + w - 1
        L.rect(x, t, e, GROUND, q[1]); L.rect(x, t, e, t + 1, q[2]); L.rect(e - 4, t + 2, e, GROUND, q[0])
        k = int(W.h(seed, n, 5) * 3)
        if k == 0: L.rect(x + 8, t - 8, e - 8, t - 1, q[1]); L.rect(x + 8, t - 8, e - 8, t - 7, q[2])
        elif k == 1: L.rect(x + w // 2, t - 22, x + w // 2 + 1, t - 1, q[2])
        if lit:
            for yy in range(t + 10, GROUND - 12, 14):
                for xx in range(x + 7, e - 10, 11):
                    on = W.h(xx, yy, seed); L.rect(xx, yy, xx + 4, yy + 6, c(lit[int(on * 30) % len(lit)]) if on < .22 else q[0])
        x += w; n += 1
    W.put(im, L)

def city(planets=True):
    im = canvas(SKY_W, SKY_H); p = im.load(); f = cs('0c0a30 120e40 1c1458 2a1a74 40229a 5c2cb8 8038cc a84cdc')
    for y in range(SKY_H):
        for x in range(SKY_W):
            v = y / GROUND * (len(f) - 1); i = min(len(f) - 1, int(v)); p[x, y] = f[min(len(f) - 1, i + (v - i > .55 + (.2 if (x // 2 + y // 2) % 2 else 0)))]
    for n in range(170):
        x, y = int(W.h(7, n, 1) * (SKY_W - 4)) + 2, int(W.h(7, n, 2) * 250) + 2; p[x, y] = mix(p[x, y], WHITE, .7)
        if n % 8 == 0:
            p[x, y] = WHITE
            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)): p[x + a, y + b] = mix(p[x + a, y + b], WHITE, .5)
    if planets: C.planet(im, 92, 92, 24, ('14407c 1c84c0 34b8f0 a4ecf8', '1c2c84 3c5cd8 74a0ff d8e8ff', '14407c 28a0d8 5cdcff d4ffff'))
    if planets: C.planet(im, 676, 120, 17, ('a4481c e08c1c ffb048 ffe0a0', '8c2c14 d0601c ff9038 ffd090', 'a4481c e08c1c ffc060 fff0b8'))
    towers(im, 5, '3a2290 44289c 5836b4', (150, 250), None)
    towers(im, 12, '1e1260 281874 4c34a8', (70, 160), ('b48cff', 'e08cf8', '8c6cf0'))
    L = W.Layer(); q = cs('1c1058 2c1a7c 4a2ca8 9c70f0')
    L.rect(0, GROUND, SKY_W - 1, SKY_H - 1, q[1]); L.rect(0, GROUND, SKY_W - 1, GROUND + 2, q[3]); L.rect(0, GROUND + 3, SKY_W - 1, GROUND + 7, q[2]); W.put(im, L)
    for y in range(72):                                          # the top thins out into the real night sky
        for x in range(SKY_W):
            if (x // 2 * 5 + y // 2 * 3) % 8 / 8 > y / 72: p[x, y] = (0, 0, 0, 0)
    return im.crop((0, 0, SKY_W, SKY_H))

def floor():
    """One block, seamless: a tile with a light edge, in the colours of the street."""
    im = Image.new('RGBA', (N, N)); p = im.load(); q = cs('1c1058 2a1a74 34208a 4a2ca8')
    for y in range(N):
        for x in range(N):
            d = min(x, y, N - 1 - x, N - 1 - y)
            p[x, y] = q[0] if d == 0 else q[3] if d == 1 and (x == 1 or y == 1) else q[1]
    return im

def board(game, cells):
    """The frame with its tiles, as in the game. cells: rows from the top, a letter for each cell."""
    _, cols, rows, cell, *_ = GAMES[game]; im = frame(game); back = Image.new('RGBA', im.size); tile = lambda n: Image.open(f'{TEX}{n}.png').convert('RGBA')
    for r, row in enumerate(cells):
        for k, v in enumerate(row):
            x, y = WING + N + k * cell, HEAD + N + r * cell
            if game == 'connectfour': back.paste(tile({'.': 'c4_empty', 'r': 'c4_red', 'y': 'c4_yellow'}[v]), (x, y))
            else:
                for q, (a, b) in dict(tl=(0, 0), tr=(1, 0), bl=(0, 1), br=(1, 1)).items(): back.paste(tile(f"ttt_{'tile' if v == '.' else v}_{q}"), (x + a * N, y + b * N))
    back.alpha_composite(im); return back

def view(game, cells, pitch=8, w=1280, h=800):
    """What a player sees, 70 degrees high: the city 5 blocks behind the board, the board on the floor, the player on a stand."""
    import numpy as np
    im, sky, plain, fl = (np.asarray(i.convert('RGBA')).astype(float) for i in (board(game, cells), city(), city(False), floor()))
    eye = np.array([-1.5 if game else 0, 2 + 1.62, 9.0]); t = np.tan(np.radians(35)); X_, Y_ = np.meshgrid((np.arange(w) + .5 - w / 2) / (h / 2) * t, -(np.arange(h) + .5 - h / 2) / (h / 2) * t)
    a = np.radians(pitch); D = np.stack([X_ + .0, Y_ * np.cos(a) + np.sin(a), -np.cos(a) + Y_ * np.sin(a)], -1); out = np.zeros((h, w, 3)) + np.array([9, 8, 32]); near = np.full((h, w), 1e9)
    def lay(s, mask, col):
        k = mask & (s > 0) & (s < near) & (col[..., 3] > 0); out[k] = col[k][:, :3]; near[k] = s[k]
    def wall(z, tex, x0, y1, dark=1):
        with np.errstate(all='ignore'): s = (z - eye[2]) / D[..., 2]
        u, v = eye[0] + s * D[..., 0] - x0, y1 - (eye[1] + s * D[..., 1]); i, j = np.nan_to_num(u * N).astype(int), np.nan_to_num(v * N).astype(int); ok = (i >= 0) & (j >= 0) & (i < tex.shape[1]) & (j < tex.shape[0])
        lay(s, ok, tex[np.clip(j, 0, tex.shape[0] - 1), np.clip(i, 0, tex.shape[1] - 1)] * [dark, dark, dark, 1])
    def side(x, tex, z0, y1, dark=.86):
        with np.errstate(all='ignore'): s = (x - eye[0]) / D[..., 0]
        u, v = eye[2] + s * D[..., 2] - z0, y1 - (eye[1] + s * D[..., 1]); i, j = np.nan_to_num(u * N).astype(int), np.nan_to_num(v * N).astype(int); ok = (i >= 0) & (j >= 0) & (i < tex.shape[1]) & (j < tex.shape[0])
        lay(s, ok, tex[np.clip(j, 0, tex.shape[0] - 1), np.clip(i, 0, tex.shape[1] - 1)] * [dark, dark, dark, 1])
    def ground(y, x0, x1, z0, z1, dark=1):
        with np.errstate(all='ignore'): s = (y - eye[1]) / D[..., 1]
        u, v = eye[0] + s * D[..., 0], eye[2] + s * D[..., 2]; ok = (u >= x0) & (u < x1) & (v >= z0) & (v < z1)
        lay(s, ok, fl[(np.nan_to_num(v * N).astype(int)) % N, (np.nan_to_num(u * N).astype(int)) % N] * [dark, dark, dark, 1])
    bw, bh = im.shape[1] / N, im.shape[0] / N
    wall(-5, sky, -12, 14); side(-12, plain, -5, 14); side(12, plain, -5, 14); ground(0, -12, 12, -5, 19); wall(0, im, -bw / 2, bh); ground(2, -4, 4, 7.5, 12, 1.25)
    return Image.fromarray(out.clip(0, 255).astype('uint8'))

if __name__ == '__main__':
    to = sys.argv[2]; os.makedirs(to, exist_ok=True)
    city().save(to + '/city.png')
    view('connectfour', ['.......', '.......', '...y...', '...r.r.', '..yryy.', '.yrryr.']).save(to + '/connectfour.png')
    view('tictactoe', ['xo.', '.x.', 'o.x']).save(to + '/tictactoe.png')
