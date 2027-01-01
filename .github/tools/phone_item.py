#!/usr/bin/env python3
"""Draws the phone item: 16 x 16 like every item of the game, only the outline moves. Our own design. Run from the pack root.

    python3 .github/tools/phone_item.py

The owner chose the chat bubble on 2026-12-31, and wants it simple: a purple body, a dark screen and one clear picture on it. Not the light frame with the diagonal colours of the first phone.
"""
import json
from PIL import Image
c = lambda h: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
mix = lambda a, b, t: tuple(round(x + (y - x) * t) for x, y in zip(a, b))
PAL = {k: c(v) for k, v in dict(x='c9a8ff', w='9a63f2', v='7440cc', u='4c2a94', n='1e1450', N='2c1f70', s='ffffff', p='ffa4e4', q='ff4cc4', r='c02c9c', c='b0f4ff', d='35c4f5', e='2278d8').items()}
BODY = """
................
...oooooooooo...
..oxxxxxxxxxwo..
..oxNNNNNNNNvo..
..oxNnnnnnnnvo..
..oxnnnnnnnnvo..
..oxnnnnnnnnvo..
..oxnnnnnnnnvo..
..oxnnnnnnnnvo..
..oxnnnnnnnnvo..
..oxnnnnnnnnvo..
..oxnnnnnnnnvo..
..owwwwwwwwwvo..
..ovuuuuuuuuuo..
...oooooooooo...
................""".split()
CHAT = ['.ssssss.', 'ssssssss', 'sqsqqsqs', 'ssssssss', '.ssssss.', '.ss.....']
INK, WHITE = c('14102a'), c('ffffff')
OUTLINE = [(0, 16), (.5, 2), (1, 12), (.5, 2)]                       # how white, for how many ticks: 1.6 s in all
def frame(t):
    im = Image.new('RGBA', (16, 16))
    for y, r in enumerate(BODY):
        assert len(r) == 16, r
        for x, v in enumerate(r):
            if v != '.': im.putpixel((x, y), mix(INK, WHITE, t) if v == 'o' else PAL[v])
    for y, r in enumerate(CHAT):
        assert len(r) == 8, r
        for x, v in enumerate(r):
            if v != '.': im.putpixel((4 + x, 5 + y), PAL[v])
    return im
def main():
    steps = sorted({t for t, _ in OUTLINE}); sheet = Image.new('RGBA', (16, 16 * len(steps)))
    for n, t in enumerate(steps): sheet.paste(frame(t), (0, n * 16))
    p = 'assets/clubtopia/textures/item/interface/mobile_phone.png'
    sheet.save(p, optimize=True); json.dump({'animation': {'frames': [dict(index=steps.index(t), time=n) for t, n in OUTLINE]}}, open(p + '.mcmeta', 'w')); print('phone', len(steps), 'pictures')
if __name__ == '__main__': main()
