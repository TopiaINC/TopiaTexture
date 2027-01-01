#!/usr/bin/env python3
"""Builds the shop's own hats: model, texture and item definition for each.

    python3 .github/tools/shop_hats.py [preview.png]

Run from the pack root; needs Pillow. In these models one unit is one skin pixel on a
worn hat: the head is x 4-12, z 4-12, its top is y 8, and north (low z) is the face.
"""
from places import item
import json, math, sys
from PIL import Image

HATS = {}
def hat(name, colours, parts, gui=(0, -2, .8)): HATS[name] = (colours, parts, gui)
def b(c, x0, y0, z0, x1, y1, z1, rot=None): return (c, (x0, y0, z0), (x1, y1, z1), rot)

hat('hat_party', {'a': '#ff4fa3', 'b': '#ffd23f', 'c': '#36c5f0', 'w': '#ffffff'}, [
    b('w', 3.8, 7.4, 3.8, 12.2, 8.2, 12.2), b('a', 4.5, 8.2, 4.5, 11.5, 10, 11.5), b('b', 5.1, 10, 5.1, 10.9, 11.6, 10.9),
    b('c', 5.7, 11.6, 5.7, 10.3, 13.2, 10.3), b('a', 6.3, 13.2, 6.3, 9.7, 14.8, 9.7), b('b', 6.9, 14.8, 6.9, 9.1, 16.2, 9.1),
    b('w', 6.6, 16.2, 6.6, 9.4, 18.4, 9.4)], (0, -3.4, .8))
hat('hat_wizard', {'p': '#4b2a8c', 'd': '#38206b', 'g': '#ffc83d'}, [
    b('p', 0.5, 7.4, 0.5, 15.5, 8.4, 15.5), b('g', 3.4, 8.4, 3.4, 12.6, 10, 12.6), b('d', 7, 8.2, 3, 9, 10.2, 3.5),
    b('p', 3.8, 10, 3.8, 12.2, 12.4, 12.2), b('p', 4.8, 12.4, 5, 11.2, 14.8, 11.6), b('d', 5.8, 14.8, 6.4, 10.2, 17, 11.4),
    b('p', 6.7, 17, 8, 9.3, 18.8, 11.8), b('d', 7.2, 18, 10.6, 8.8, 19.4, 13.4),
    b('g', 5, 10.8, 3.6, 6.2, 12, 3.9), b('g', 9.8, 13, 4.8, 10.8, 14, 5.1)], (0, -3.1, .66))
hat('hat_chef', {'w': '#f7f7fb', 's': '#dfe1ec'}, [
    b('s', 3.5, 7, 3.5, 12.5, 11, 12.5), b('w', 2.4, 11, 2.4, 13.6, 14.6, 13.6), b('w', 3.4, 14.6, 3.4, 8.4, 16.4, 8.6),
    b('s', 7.6, 14.6, 4, 12.8, 16, 9), b('w', 4, 14.6, 7.6, 12, 16.8, 12.8)], (0, -2.4, .7))
hat('hat_headphones', {'k': '#23263a', 'c': '#c72bed', 'g': '#5a6988', 'p': '#e88bff'}, [
    b('k', 2.6, 8.6, 7, 13.4, 9.8, 9), b('g', 4.5, 8.1, 7.2, 11.5, 8.6, 8.8), b('k', 2.6, 5.6, 7.2, 3.4, 8.6, 8.8), b('k', 12.6, 5.6, 7.2, 13.4, 8.6, 8.8),
    b('g', 2.7, 1.6, 5.6, 3.5, 6.2, 10.4), b('g', 12.5, 1.6, 5.6, 13.3, 6.2, 10.4),
    b('c', 1.3, 1, 5, 2.7, 6.8, 11), b('c', 13.3, 1, 5, 14.7, 6.8, 11), b('p', .9, 2.6, 6.6, 1.3, 5.2, 9.4), b('p', 14.7, 2.6, 6.6, 15.1, 5.2, 9.4)], (0, 1.5, .8))
hat('hat_halo', {'g': '#ffe27a', 'l': '#fff6cf'}, [
    b('g', 4, 11.5, 2.5, 12, 12.7, 4), b('g', 4, 11.5, 12, 12, 12.7, 13.5), b('l', 2.5, 11.5, 4, 4, 12.7, 12), b('l', 12, 11.5, 4, 13.5, 12.7, 12)], (0, -2.9, .8))
hat('hat_viking', {'i': '#9aa3b5', 'd': '#6b7387', 'g': '#d99a2b', 'h': '#f3e6c8', 't': '#cdb98f'}, [
    b('d', 3.4, 6.2, 3.4, 12.6, 8, 12.6), b('i', 3.8, 8, 3.8, 12.2, 10, 12.2), b('i', 5, 10, 5, 11, 11.2, 11),
    b('g', 7.2, 6.2, 3, 8.8, 11.6, 3.8), b('g', 7.2, 10.2, 3.8, 8.8, 11.6, 12.4), b('d', 7.4, 3.4, 3, 8.6, 6.2, 3.5),
    b('t', 1.6, 7, 6.8, 3.4, 9.4, 9.2), b('t', 12.6, 7, 6.8, 14.4, 9.4, 9.2), b('h', .4, 8.4, 7, 1.8, 11.6, 9), b('h', 14.2, 8.4, 7, 15.6, 11.6, 9),
    b('h', .8, 11.6, 7.4, 1.8, 13.4, 8.6), b('h', 14.2, 11.6, 7.4, 15.2, 13.4, 8.6)], (0, -.4, .75))

def rgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
def shade(c, f): return tuple(max(0, min(255, round(v * f))) for v in c)
def texture(colours):
    """32x32, one 8x8 swatch per colour: lit top edge, darker bottom edge, a little grain."""
    im = Image.new('RGBA', (32, 32))
    for i, h in enumerate(colours.values()):
        ox, oy = i % 4 * 8, i // 4 * 8
        for y in range(8):
            for x in range(8):
                f = 1.1 if y == 0 else .84 if y == 7 else 1 + (((x * 7 + y * 13) % 5) - 2) * .018
                im.putpixel((ox + x, oy + y), shade(rgb(h), f) + (255,))
    return im
def model(name, colours, parts, gui):
    keys, els = list(colours), []
    for c, lo, hi, _ in parts:
        i = keys.index(c); u, v = i % 4 * 4, i // 4 * 4     # uv runs 0-16 over the sheet
        els.append({'from': list(lo), 'to': list(hi), 'faces': {f: {'uv': [u, v, u + 4, v + 4], 'texture': '#particle'}
                    for f in ('north', 'east', 'south', 'west', 'up', 'down')}})
    gx, gy, gs = gui
    return {'textures': {'particle': f'clubtopia:{item(name)}'}, 'elements': els, 'display': {
        'thirdperson_righthand': {'rotation': [75, 45, 0], 'translation': [0, 2.5, -.25], 'scale': [.55] * 3},
        'firstperson_righthand': {'rotation': [0, 45, 0], 'translation': [1, 2.5, .5], 'scale': [.4] * 3},
        'ground': {'translation': [0, 1, 0], 'scale': [.6] * 3},
        'gui': {'rotation': [30, 225, 0], 'translation': [gx, gy, 0], 'scale': [gs] * 3},
        'head': {'translation': [0, 6.45, 0], 'scale': [1.61] * 3},
        'fixed': {'rotation': [-90, 90, 0], 'translation': [0, 0, -2], 'scale': [1.6] * 3}}}

for name, (colours, parts, gui) in HATS.items():
    texture(colours).save(f'assets/clubtopia/textures/{item(name)}.png')
    json.dump(model(name, colours, parts, gui), open(f'assets/clubtopia/models/{item(name)}.json', 'w'), indent=1)
    json.dump({'model': {'type': 'minecraft:model', 'model': f'clubtopia:{item(name)}'}}, open(f'assets/clubtopia/items/{name}.json', 'w'), indent=2)
