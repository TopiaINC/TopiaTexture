#!/usr/bin/env python3
"""The door that takes a waiting player back to the lobby (LeaveItem in TopiaCore): python3 .github/tools/leave_item.py"""
import json
from PIL import Image
from places import item, ready
P = {'.': None, 'k': '1b1030', 'f': '4a2a80', 'F': '6c42b4', 'd': '8a5ad8', 'D': 'a87cf0', 'L': 'd6bcfc', 'r': 'a81e3c', 'R': 'e0405a', 'P': 'ff8a98', 'w': 'f4eefe', 'b': '0d0820', 'n': '120a24'}
DOOR = ['................','..kkkkkkkkk.....','..kFFFFFFFk.....','..kFbbbbbFk.....','..kFbbbbbFk.....','..kFbbbbbFk.k...','..kFbbbbbFkkRk..','..kFbbkkkkkkRRk.','..kFbkPPPPPPPRRk','..kFbkRRRRRRRRRk','..kFbbkkkkkkRrk.','..kFbbbbbFkkrk..','..kFbbbbbFk.k...','..kfbbbbbfk.....','..kkkkkkkkk.....','................']
im = Image.new('RGBA', (16, 16))
for y, row in enumerate(DOOR):
    for x, c in enumerate(row):
        if P[c]: im.putpixel((x, y), tuple(int(P[c][k:k + 2], 16) for k in (0, 2, 4)) + (255,))
A = 'assets/clubtopia/'; n = item('leave_game')
im.save(ready(f'{A}textures/{n}.png'), optimize=True)
for path, d in ((f'models/{n}.json', {'parent': 'minecraft:item/generated', 'textures': {'layer0': 'clubtopia:' + n}}), ('items/leave_game.json', {'model': {'type': 'minecraft:model', 'model': 'clubtopia:' + n}})):
    open(ready(A + path), 'w').write(json.dumps(d, indent=2) + '\n')
