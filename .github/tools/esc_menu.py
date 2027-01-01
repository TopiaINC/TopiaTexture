#!/usr/bin/env python3
"""Draws the ESC menu: buttons, our own characters on them, and the box under the last button. Run from the pack root.

    python3 .github/tools/esc_menu.py

The characters and the box are letters in the text of the buttons (en_us.json), moved into place with exact spaces
that add up to nothing, so the words stay in the middle. A button draws over the ones above it, so characters stick
out upwards or sideways, never down onto the next button. The guests come from esc_people.py.
"""
import json, os, sys
from PIL import Image, ImageDraw
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shop_backdrop as W
import esc_people
PEOPLE = esc_people.people()
c, cs, mix = W.c, W.cs, W.mix
GUI = 'assets/minecraft/textures/gui/sprites/widget/'
LOGO = 'assets/clubtopia/textures/interface/pause_menu/esc_logo.png'
IMG = 'assets/clubtopia/textures/interface/pause_menu/scene/'
INK = c('150a2c')

# ---- buttons, 200 x 20, stretched by the game with a border of 3 ----
def plate(w, h, top, face, low, rim, ink=INK):
    im = Image.new('RGBA', (w, h), ink); d = ImageDraw.Draw(im)
    d.rectangle((1, 1, w - 2, h - 2), rim); d.rectangle((2, 2, w - 3, h - 3), face)
    d.line((2, 2, w - 3, 2), top); d.rectangle((1, h - 3, w - 2, h - 2), low)
    for x, y in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)): im.putpixel((x, y), (0, 0, 0, 0))
    return im
def meta(w, h, b): return {'gui': {'scaling': {'type': 'nine_slice', 'width': w, 'height': h, 'border': b}}}
WIDGETS = {
    'button':                    (200, 20, 3, (c('a68cf0'), c('5a45a8'), c('33226e'), c('7a62cc'))),
    'button_highlighted':        (200, 20, 3, (c('ffc4f4'), c('8a48cc'), c('5a1c94'), c('ff8ae6'))),
    'button_disabled':           (200, 20, 3, (c('453a68'), c('2e2648'), c('1e1834'), c('3a3058'))),
    'slider':                    (200, 20, 3, (c('2a1d58'), c('2e2160'), c('3c2c7c'), c('46358c'))),
    'slider_highlighted':        (200, 20, 3, (c('2a1d58'), c('2e2160'), c('3c2c7c'), c('ff8ae6'))),
    'slider_handle':             (8, 20, 2, (c('c4b0ff'), c('8468dc'), c('4c3898'), c('a68cf0'))),
    'slider_handle_highlighted': (8, 20, 2, (c('ffe0fa'), c('e060d0'), c('8a1f9c'), c('ffa8f0'))),
}

# ---- small things ----
FONT = None
def write(im, x, y, s, col, shade):
    import ast, re
    global FONT
    if FONT is None:                                                         # the menus' own 5 x 5 letters
        t = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'shop_art.py')).read(); i = t.index('GLYPHS = {'); FONT = ast.literal_eval(t[i + 9:t.index('\n}', i) + 2])
    for dy, k in ((1, shade), (0, col)):
        q = x
        for ch in s:
            if ch == ' ': q += 4; continue
            rows = FONT[ch].split()
            for j, r in enumerate(rows):
                for i, v in enumerate(r):
                    if v == '#': im.putpixel((q + i, y + j + dy), k)
            q += len(rows[0]) + 1
    return q - 1

def guest(name, x, y=-17, flip=False):
    """A guest as (name, picture, left, top); x and y are where the 48 x 48 field of esc_people.py starts on the button."""
    im = PEOPLE[name].transpose(Image.FLIP_LEFT_RIGHT) if flip else PEOPLE[name]; b = im.getbbox(); return name, im.crop(b), x + b[0], y + b[1]
def scene(w, h):
    """The picture in the box: the star in front of a night sky."""
    im = Image.new('RGBA', (w, h)); p = im.load(); sky = cs('1c1450 2e1a78 4a2098 7428b4 a832c0 e04cc4')
    for y in range(h):
        for x in range(w): p[x, y] = sky[min(5, int((y + (x // 9 % 2)) / h * 7))]
    for x, y in ((5, 4), (15, 9), (24, 3), (3, 16), (22, 13), (17, 3), (40, 26)): p[x, y] = c('ffffff')
    d = ImageDraw.Draw(im); d.rectangle((0, h - 6, w, h), c('2c1868')); d.rectangle((0, h - 6, w, h - 6), c('ff8ae6'))
    for x in range(2, w, 9): d.rectangle((x, h - 3, x + 3, h - 3), c('6c3cc4'))
    for n, x in (('star', -4),): t = Image.new('RGBA', (w + 40, h + 40)); t.alpha_composite(PEOPLE[n], (x + 20, h - 40 + 20)); im.alpha_composite(t.crop((20, 20, 20 + w, 20 + h)))
    return im

def box():
    w, h = 204, 48; im = Image.new('RGBA', (w, h)); steel = (c('a68cf0'), c('7a62cc'), c('46358c'))
    def frame(x0, x1, face):
        d = ImageDraw.Draw(im); d.rectangle((x0, 0, x1, h - 1), INK); d.rectangle((x0 + 1, 1, x1 - 1, h - 2), steel[1]); d.line((x0 + 1, 1, x1 - 1, 1), steel[0]); d.line((x0 + 1, 1, x0 + 1, h - 2), steel[0])
        d.line((x0 + 1, h - 2, x1 - 1, h - 2), steel[2]); d.line((x1 - 1, 2, x1 - 1, h - 2), steel[2]); d.rectangle((x0 + 3, 3, x1 - 3, h - 4), INK); d.rectangle((x0 + 4, 4, x1 - 4, h - 5), face)
        for a in (x0, x1):
            for y in (0, h - 1): im.putpixel((a, y), (0, 0, 0, 0))
    frame(0, 50, INK); im.alpha_composite(scene(43, h - 8), (4, 4)); frame(53, w - 1, c('241a4c'))
    y = 9
    for s, a, b in TEXT: write(im, 61, y, s, c(a), c(b)); y += 8 if s != TEXT[0][0] else 9
    return im
TEXT = (('THANKS FOR PLAYING!', 'ff8ae6', '7a1c80'), ('TELL YOUR FRIENDS AND', 'ffffff', '4c3c84'), ('SEE YOU IN THE CLUB!', 'ffffff', '4c3c84'), ('PLAY.CLUBTOPIA.EU', '6ce4ff', '1c5c94'))

# ---- where everything goes: picture, left and top edge on its button (small buttons are 98 wide, big ones 204) ----
PLACED = {
    'menu.returnToGame':  ('Back to Clubtopia', '', 204, (guest('dj', -20), guest('party', 176, flip=True))),
    'menu.sendFeedback':  ('Give Feedback', '', 98, (guest('climber', -31),)),
    'menu.reportBugs':    ('Report Bugs', '', 98, (guest('astro', 81, flip=True),)),
    'menu.disconnect':    ('Come Back Soon!', '\u00a7e', 204, (guest('froggy', -20), guest('star', 176), ('box', box(), 0, 24))),
}
WIDTHS = {' ': 4, 'i': 2, 'l': 3, 't': 4, 'k': 5, 'f': 5, 'I': 4, '!': 2, '.': 2}         # every other letter is 6 wide
def width(s): return sum(WIDTHS.get(k, 6) for k in s)
def advance(im): return im.getbbox()[2] + 1
TEXT_Y = 6                                                                                 # where the game starts the words of a 20 high button
def main():
    os.makedirs(GUI, exist_ok=True); os.makedirs(IMG, exist_ok=True)
    for old in os.listdir(IMG): os.remove(IMG + old)
    for n, (w, h, b, col) in WIDGETS.items():
        plate(w, h, *col).save(GUI + n + '.png'); json.dump(meta(w, h, b), open(GUI + n + '.png.mcmeta', 'w'), indent=2)
    F = 'assets/minecraft/font/default.json'; font = json.load(open(F)); L = 'assets/minecraft/lang/en_us.json'; lang = json.load(open(L))
    font['providers'] = [p for p in font['providers'] if not p.get('file', '').startswith('clubtopia:interface/pause_menu/scene/') and '\ue134' not in ''.join(p.get('chars', [])) and '\ue140' not in p.get('advances', {})]
    spaces, new, count = {}, [], 0
    def space(n):
        if n not in spaces: spaces[n] = chr(0xE140 + len(spaces))
        return spaces[n]
    for key, (label, colour, w, things) in PLACED.items():
        start = (w - width(label)) // 2; at, out = start, ''
        if key == 'menu.returnToGame':                                                      # the logo, two letters of 98; on the title it would slide behind the button on small screens
            half = [Image.open(LOGO).convert('RGBA').crop((224 * k, 0, 224 * k + 224, 80)) for k in (0, 1)]; chars = [chr(0xE120 + 20 + k) for k in (0, 1)]
            tall = Image.new('RGBA', (448, 128)); tall.paste(Image.open(LOGO).convert('RGBA'), (0, 0)); tall.save(IMG + 'logo.png')     # the game refuses the whole font if a picture sits higher than it is tall, so there is empty space under the logo
            new.append({'type': 'bitmap', 'file': 'clubtopia:interface/pause_menu/scene/logo.png', 'ascent': 56, 'height': 56, 'chars': [''.join(chars)]})
            for k in (0, 1): x = 4 + 98 * k; out += space(x - at) + chars[k]; at = x + int(.5 + half[k].getbbox()[2] * 35 / 80) + 1
        for name, im, x, y in things:
            ch = chr(0xE120 + count); count += 1; im.save(IMG + name + '.png'); new.append({'type': 'bitmap', 'file': f'clubtopia:interface/pause_menu/scene/{name}.png', 'ascent': TEXT_Y + 7 - y, 'height': im.height, 'chars': [ch]})
            out += space(x - at) + ch; at = x + advance(im)
        lang[key] = out + space(start - at) + colour + label
    lang['menu.game'] = ' '
    i = next(k for k, p in enumerate(font['providers']) if p['type'] == 'reference')         # before the game's own letters, like the other pictures
    font['providers'][i:i] = new + [{'type': 'space', 'advances': {ch: n for n, ch in spaces.items()}}]
    assert all(p['ascent'] <= p.get('height', 8) for p in font['providers'] if p['type'] == 'bitmap'), 'the game would refuse this font'
    json.dump(font, open(F, 'w'), indent=2); json.dump(lang, open(L, 'w'), indent=2); open(L, 'a').write('\n')
if __name__ == '__main__': main()
