#!/usr/bin/env python3
"""Draws the results screen after a match and writes its font. Run from the pack root, after shop_art.py.

    python3 .github/tools/results_screen.py

Letters, colours and boxes come out of shop_art.py. That script clears pack folders when it runs, so only its functions and
colours are taken. Window, buttons and text lines are shop_art.py's own. Positions are shared with ResultsPicture.java in TopiaCore.
"""
import ast, json, os, sys
from PIL import Image, ImageDraw
sys.dont_write_bytecode = True
from badges import TEAMS
from lasertag_card import TEAM
TEX, FONT = 'assets/clubtopia/textures/games/results/', 'assets/clubtopia/font/results.json'
wanted = {'BLACK', 'NAVY', 'PLATE', 'GLYPHS', 'SPACES'}
def names(node): return {n.id for t in node.targets for n in ast.walk(t) if isinstance(n, ast.Name)}
tools = {'Image': Image, 'ImageDraw': ImageDraw}
tree = ast.parse(open('.github/tools/shop_art.py').read())
tree.body = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in ('width', 'text', 'new', 'rect', 'tile') or isinstance(n, ast.Assign) and names(n) & wanted]
exec(compile(tree, 'shop_art.py', 'exec'), tools)
BLACK, WHITE, PLATE, NAVY, NAVY_D, GLYPHS, SPACES, width, text, new, rect, tile = (tools[n] for n in 'BLACK WHITE PLATE NAVY NAVY_D GLYPHS SPACES width text new rect tile'.split())
SHADOW = (0, 0, 0, 130)                                                               # as in text.png

def blend(a, b, t): return '#' + ''.join(f'{round(int(a[i:i + 2], 16) * (1 - t) + int(b[i:i + 2], 16) * t):02x}' for i in (0, 2, 4))
# A team as button colours: highlight, base, facet, lip, lip end. The base is a little darker than the card's, so that white text reads on it.
TILES = [('#' + l, blend(m, d, .25), blend(m, d, .08), '#' + d, '#' + p) for l, m, d, p in TEAM]

# The gems of the teams in 9 x 9, for where the 14 x 14 ones do not fit. o is the outline, the rest the colours of badges.py
SMALL = ['.ooooooo. oawbbccdo owabbccdo obbbcccdo occbbcdeo .occbcdo. ..ocbdo.. ...oco... ....o....',
         '...ooo... .ooabcoo. oaawbccco oawbbcydo obbbcycdo obbcycddo oeccddefo .ooedfoo. ...ooo...',
         '.ooooooo. oabbbbbco obbcccddo obcawbddo obcwbbddo obcbbbddo obcccddeo ocddddeeo .ooooooo.',
         '....o.... ...oao... ..oaaco.. .owabcco. owaabccdo .obabcdo. ..obcdo.. ...odo... ....o....']
def small(team):
    im, _ = new(9, 9); colours = TEAMS[team][1] | {'o': '000000'}
    for y, row in enumerate(SMALL[team].split()):
        for x, c in enumerate(row):
            if c != '.': im.putpixel((x, y), tuple(bytes.fromhex(colours[c])) + (255,))
    return im
# The place, 1ST to 16TH: 2 px strokes, 10 high, one pixel cut off every outer corner
BIG = {
 '0': '.######. ######## ##....## ##....## ##....## ##....## ##....## ##....## ######## .######.',
 '1': '..##.. .###.. ####.. ####.. ..##.. ..##.. ..##.. ..##.. ###### ######',
 '2': '#######. ######## ......## ......## .####### #######. ##...... ##...... ######## ########',
 '3': '#######. ######## ......## ......## ..#####. ..#####. ......## ......## ######## #######.',
 '4': '##....## ##....## ##....## ##....## ######## .####### ......## ......## ......## ......##',
 '5': '######## ######## ##...... ##...... #######. ######## ......## ......## ######## #######.',
 '6': '.####### ######## ##...... ##...... #######. ######## ##....## ##....## ######## .######.',
 '7': '######## ######## ......## ......## .....##. .....##. ....##.. ....##.. ....##.. ....##..',
 '8': '.######. ######## ##....## ##....## .######. .######. ##....## ##....## ######## .######.',
 '9': '.######. ######## ##....## ##....## ######## .####### ......## ......## ######## #######.',
 'S': '.####### ######## ##...... ##...... #######. .####### ......## ......## ######## #######.',
 'T': '######## ######## ...##... ...##... ...##... ...##... ...##... ...##... ...##... ...##...',
 'N': '##....## ###...## ####..## ####..## ##.##.## ##.##.## ##..#### ##..#### ##...### ##....##',
 'D': '#######. ######## ##....## ##....## ##....## ##....## ##....## ##....## ######## #######.',
 'R': '#######. ######## ##....## ##....## ######## #######. ##..##.. ##..###. ##...### ##....##',
 'H': '##....## ##....## ##....## ##....## ######## ######## ##....## ##....## ##....## ##....##',
}
def big(word):
    im, d = new(sum(len(BIG[c].split()[0]) + 2 for c in word) - 2, 12)
    for dy, colour in ((2, SHADOW), (1, SHADOW), (0, WHITE)):
        x = 0
        for c in word:
            rows = BIG[c].split()
            for j, r in enumerate(rows):
                for i, v in enumerate(r):
                    if v == '#': d.point((x + i, j + dy), colour)
            x += len(rows[0]) + 2
    return im
def ordinal(n): return f'{n}' + ('TH' if 10 < n < 20 else {1: 'ST', 2: 'ND', 3: 'RD'}.get(n % 10, 'TH'))

def plate(w, h): im, d = new(w, h); rect(d, 0, 0, w - 1, h - 1, BLACK); rect(d, 1, 1, w - 2, h - 2, PLATE); rect(d, 1, h - 2, w - 2, h - 2, NAVY_D); return im
def slab(w, h, colours, lip=3): im, _ = new(w, h); tile(im, 0, 0, w - 1, h - 1, colours, lip); return im

# -- the pictures, each with its glyph and the y of its top edge
os.makedirs(TEX, exist_ok=True)
providers = [{'type': 'space', 'advances': SPACES}]
def add(name, im, y, glyph):
    im.save(TEX + name + '.png')
    providers.append({'type': 'bitmap', 'file': f'clubtopia:games/results/{name}.png', 'ascent': 19 - y, 'height': im.height, 'chars': [chr(glyph)]})
WIDTHS = (80, 79, 53, 52, 39, 40)                                                      # two teams, three, four
for t, (team, *_) in enumerate(TEAMS):
    key = team.lower(); hi, base, facet, lip, _ = TILES[t]; word = team.upper() + ' WINS'
    im, d = new(128, 16)                                                               # lower than the plate: a glyph may not reach higher than it is tall
    rect(d, 0, 0, 127, 10, base); rect(d, 0, 0, 127, 0, hi); rect(d, 0, 9, 127, 10, lip); text(im, 64 - width(word) // 2, 3, word, WHITE, lip)
    add('wins_' + key, im, 3, 0xE100 + t)
    for w, size in enumerate(WIDTHS): add(f'team_{key}_{size}', slab(size, 17, TILES[t]), 24, 0xE110 + 8 * t + w)
    add('gem_' + key, small(t), 27, 0xE150 + t)
    card = slab(160, 53, TILES[t]); card.alpha_composite(plate(103, 46), (54, 2)); add('you_' + key, card, 42, 0xE160 + t)
for w, size in enumerate(WIDTHS): add(f'team_{size}', plate(size, 17), 24, 0xE130 + w)
for n in range(1, 17): add(f'place_{n}', big(ordinal(n)), 60, 0xE170 + n - 1)
im = plate(160, 17); d = ImageDraw.Draw(im); rect(d, 17, 0, 17, 16, BLACK); rect(d, 1, 1, 16, 15, NAVY); add('best', im, 96, 0xE180)
json.dump({'providers': providers}, open(FONT, 'w'), indent=2)
print('place widths:', [big(ordinal(n)).width for n in range(1, 17)], 'team colours on dark:', ['#' + t[0] for t in TEAM])
