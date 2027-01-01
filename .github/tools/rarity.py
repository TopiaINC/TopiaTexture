#!/usr/bin/env python3
"""Draws the rarity tags of the items (Rarity.java in TopiaCore): a gem over the end of a dark label with a coloured edge. Run from the pack root.

    python3 .github/tools/rarity.py

One row for every step, 9 high, because a line of text has room for 10. Characters U+E99A to U+E99F in minecraft:default.
The letters come from the chat titles (title_letters.png)."""
from PIL import Image
TEX = 'assets/clubtopia/textures/interface/'; WIDTH = 80
#        edge left  right     the gem: glint W, light l, middle m, dark d, darkest s
STEPS = (('PEBBLE', '7c88b4', 'a0a8cc', 'f0f0fc c0c8e0 949cc0 6c7498 505878', '......... ..WWlll.. .WWlllmm. lWlllmmmm lllmmmmmd llmmmmmdd .mmmmddd. ..ddddd.. .........'),
         ('JADE', '28b47c', '30b8d8', 'd8fff0 7cecb8 38c48c 1c9478 106c60', '..WWlll.. .WWllmmm. WWlllmmmm lll...mmd lll...mdd lmm...ddd mmmmmddds .mmdddds. ..dddds..'),
         ('SAPPHIRE', '3888f0', '7c5cf0', 'e0f4ff 90c8ff 4890f4 3460cc 243c94', '......... .WWWllll. WWlllllmm lllmmmddd .llmmmdd. ..lmmmd.. ...lmd... ....m.... .........'),
         ('AMETHYST', '8c48e8', 'e850c0', 'f8e4ff d49cff a85cf0 7c38c4 582498', '....W.... ...Wlm... ..Wllmd.. ..Wllmd.. l.Wllmd.d WlWllmdmd llWllmdmd llWllmdmd .lllmmdd.'),
         ('SUNSTONE', 'f08030', 'ec4088', 'fff4cc ffc45c f88c38 e45858 b83c60', '....l.... .l.....m. ...Wll... ..WWllm.. l.Wllmm.d ..llmmd.. ...mmd... .m.....d. ....d....'),
         ('LIMITED', '18b8f0', 'f040b0', 'ffffff 70dcff c090f0 f060c0 f060c0', '.WWWWWWW. ..l...l.. ..lsssl.. ...lsl... ....s.... ...l.l... ..l.s.l.. ..lsssl.. .WWWWWWW.'))
RIM = (22, 10, 34, 255)                                  # around the gem, where it lies over the label
h = lambda c: tuple(bytes.fromhex(c))
dim = lambda c, f: tuple(round(v * f) for v in c)
def letters(word, sheet):
    out = []; x = 0
    for ch in word:
        g = {(a, b - 1) for a in range(5) for b in range(7) if sheet.getpixel(((ord(ch) - 65) * 5 + a, b))}; l = min(a for a, _ in g)
        out += [(x + a - l, b) for a, b in g]; x += max(a for a, _ in g) - l + 2
    return out, x - 1
def tag(word, left, right, colours, gem, sheet):
    ink, tw = letters(word, sheet); w = tw + 16; im = Image.new('RGBA', (w, 9)); start = 4
    label = {(x, y) for y in range(9) for x in range(start, w)} - {(x, y) for x in (start, w - 1) for y in (0, 8)}
    def fade(x, over): return tuple(round(a * (1 - x / over) + b * x / over) for a, b in zip(h(left), h(right)))
    for x, y in label:
        edge = any(p not in label for p in ((x, y - 1), (x, y + 1), (x - 1, y), (x + 1, y)))
        im.putpixel((x, y), dim(fade(x - start, w - 1 - start), 1 if edge else .34) + (255,))
    rows = gem.split(); on = {(x, y) for y in range(9) for x in range(9) if rows[y][x] != '.'}; palette = dict(zip('Wlmds', colours.split()))
    assert all((8 - x, y) in on for x, y in on), word + ' is not the same left and right'
    rim = {(x + a, y + b) for x, y in on for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))} - on
    if word == 'JADE': rim.add((4, 4))                   # the middle of the hole
    for p in rim & label: im.putpixel(p, RIM)
    for x, y in on: im.putpixel((x, y), h(palette[rows[y][x]]) + (255,))
    for a, b in ink: im.putpixel((a + 12, b + 3), dim(fade(a + 12, w), .42) + (255,))
    for a, b in ink: im.putpixel((a + 12, b + 2), (255, 255, 255, 255))
    return im
if __name__ == '__main__':
    sheet = Image.open(TEX + 'titles/title_letters.png').convert('RGBA').getchannel('A'); out = Image.new('RGBA', (WIDTH, 9 * len(STEPS)))
    for n, step in enumerate(STEPS):
        im = tag(*step, sheet); assert im.width <= WIDTH; out.paste(im, (0, n * 9))
    out.save(TEX + 'icons/rarity.png', optimize=True)
