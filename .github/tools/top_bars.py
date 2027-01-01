#!/usr/bin/env python3
"""The boxes on top of the screen: GAME STARTING IN with a line that runs down, SPECTATING, and the plate behind the heads of a party.

    python3 .github/tools/top_bars.py

Font clubtopia:top_bars, used by TopBars in TopiaCore. Same boxes and letters as the VANISHED banner. Each picture is one glyph at its own size;
the server puts the digits and the real heads on top, at the places that main() prints."""
import json, os, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from badges import FONT
from vanish_banner import D_LOW, D_MID, D_TOP, H, INK, SOFT, WHITE, rgb
OUT, JSON = 'assets/clubtopia/textures/interface/hud/top_bars/', 'assets/clubtopia/font/top_bars.json'
STEPS, PARTY = 40, 8
CYAN, BLUE, BLUE_LOW, NAVY, STEEL, VIOLET, ORANGE = map(rgb, ('7ff0ff', '2f8fe0', '2468b4', '173a78', 'b8d8f4', 'be54fa', 'ff9d2e'))
KEEP = (0, 0, 0, 1)          # too faint to be drawn, but the game counts it for the width
DIGITS = ('.###. #..## #.#.# ##..# .###.', '.##.. ..#.. ..#.. ..#.. .###.', '####. ....# .###. #.... #####', '####. ....# .###. ....# ####.', '#..#. #..#. ##### ...#. ...#.',
          '##### #.... ####. ....# ####.', '.###. #.... ####. #...# .###.', '##### ....# ...#. ..#.. ..#..', '.###. #...# .###. #...# .###.', '.###. #...# .#### ....# .###.')
BINOCULARS = '''..##...##..
..#s...#s..
.###s.###s.
####ss####s
####ss####s
#lll#.#lll#
#llb#.#llb#
#lbb#.#lbb#
.###...###.'''.split()
size = lambda text: sum(4 if c == ' ' else 6 for c in text) - 1
def words(im, x, y, text, colour, shade):
    for ch in text:
        if ch == ' ': x += 4; continue
        on = [(i, j) for j, row in enumerate(FONT[ch].split()) for i, v in enumerate(row) if v == '#']
        for i, j in on: im.putpixel((x + i + 1, y + j + 1), shade)
        for i, j in on: im.putpixel((x + i, y + j), colour)
        x += 6
def box(w, blue=0):
    """A box; the first {blue} columns are the blue tag."""
    im = Image.new('RGBA', (w, H), INK); d = ImageDraw.Draw(im)
    for x0, x1, (top, mid, low) in ((1, min(blue, w - 1) - 1, (CYAN, BLUE, BLUE_LOW)), (blue + 1, w - 2, (D_TOP, D_MID, D_LOW))):
        if x1 < x0: continue
        d.rectangle((x0, 1, x1, H - 2), mid); d.line((x0, 1, x1, 1), top); d.rectangle((x0, H - 3, x1, H - 2), low)
    for x, y in ((0, 0), (w - 1, 0), (0, H - 1), (w - 1, H - 1)): im.putpixel((x, y), (0, 0, 0, 0))
    for x, y in ((1, 1), (w - 2, 1), (1, H - 2), (w - 2, H - 2)): im.putpixel((x, y), INK)
    return im
def spectating(back):
    text = 'SPECTATING'; cut = 21 + size(text) + 5; w = cut + 6 + size('BACK IN') + 4 + 5 + 6 if back else cut + 1
    im = box(w, cut)
    for d in (1, 0):
        for y, row in enumerate(BINOCULARS):
            for x, v in enumerate(row):
                if v != '.': im.putpixel((5 + x + d, 3 + y + d), NAVY if d else {'#': WHITE, 's': STEEL, 'l': CYAN, 'b': BLUE}[v])
    words(im, 21, 5, text, WHITE, NAVY)
    if back: words(im, cut + 6, 5, 'BACK IN', SOFT, INK)
    return im, cut + 6 + size('BACK IN') + 4
def main():
    os.makedirs(OUT, exist_ok=True); providers = []
    def save(im, name, chars, ascent, height):
        im.save(OUT + name + '.png', optimize=True)
        providers.append(dict(type='bitmap', file=f'clubtopia:interface/hud/top_bars/{name}.png', ascent=ascent, height=height, chars=chars))
    text = 'GAME STARTING IN'; time = 7 + size(text) + 9; w = time + 5 * 6 - 5 + 6     # five characters, the colon is 2 wide
    im = box(w); words(im, 7, 5, text, WHITE, INK); save(im, 'countdown', ['\ue000'], 8, H)
    full = w - 8; sheet = Image.new('RGBA', (w, 4 * (STEPS + 1))); d = ImageDraw.Draw(sheet)         # the line hangs under the box, one row of the sheet for each step
    for n in range(STEPS + 1):
        y = 4 * n; d.rectangle((3, y, w - 4, y + 3), INK); lit = round(full * n / STEPS)
        for i in range(full):
            c = tuple(round(a + (b - a) * i / full) for a, b in zip(CYAN, VIOLET)) if i < lit else D_MID
            sheet.putpixel((4 + i, y + 1), c); sheet.putpixel((4 + i, y + 2), tuple(round(v * .78) for v in c[:3]) + (255,) if i < lit else D_LOW)
    save(sheet, 'line', [chr(0xe100 + n) for n in range(STEPS + 1)], 8 - H + 1, 4)
    a, _ = spectating(False); save(a, 'spectating', ['\ue001'], 8, H)
    b, number = spectating(True); save(b, 'spectating_back', ['\ue002'], 8, H)
    sheet = Image.new('RGBA', (60, 5))
    for n, art in enumerate(DIGITS):
        for y, row in enumerate(art.split()):
            for x, v in enumerate(row):
                if v == '#': sheet.putpixel((6 * n + x, y), WHITE)
        if not any(row[4] == '#' for row in art.split()): sheet.putpixel((6 * n + 4, 4), KEEP)          # all digits advance 6
    save(sheet, 'digits', ['0123456789'], 3, 5)
    colon = Image.new('RGBA', (1, 5)); colon.putpixel((0, 1), WHITE); colon.putpixel((0, 3), WHITE); save(colon, 'colon', [':'], 3, 5)
    for n in range(1, PARTY + 1):
        im = box(9 + 11 * n); d = ImageDraw.Draw(im)
        for k in range(n): d.rectangle((5 + 11 * k, 3, 14 + 11 * k, 12), ORANGE if k == 0 else INK)
        save(im, f'party_{n}', [chr(0xe010 + n)], 8, H)
    # The same with PARTY in front. The plates above stay for servers with a plugin from before 2027
    text = 'PARTY'; at = 7 + size(text) + 5
    for n in range(1, PARTY + 1):
        im = box(at + 4 + 11 * n); d = ImageDraw.Draw(im); words(im, 7, 5, text, WHITE, INK)
        for k in range(n): d.rectangle((at + 11 * k, 3, at + 9 + 11 * k, 12), ORANGE if k == 0 else INK)
        save(im, f'party_text_{n}', [chr(0xe020 + n)], 8, H)
    json.dump({'providers': providers}, open(JSON, 'w'), indent=2); open(JSON, 'a').write('\n')
    print('countdown', w, 'time at', time, '| spectating', a.width, '| back', b.width, 'number at', number, f'| party {at + 4} + 11 n, heads at {at + 1} + 11 k')
if __name__ == '__main__': main()
