#!/usr/bin/env python3
"""Tall glowing blocks, three high: lava lamp, speaker and arrows; and the blue and pink lines, two high and still; purple lines going up, one block. Run from the pack root.

    python3 .github/tools/tall_blocks.py

One face is 32 x 96; every block gets its third, all frames under each other. The whole block is drawn at full
brightness, so the dark parts stay as dark as they are painted. A frame is drawn from f, 0..1 through the loop.
"""
from places import block
import json, os
import math; from PIL import Image
def hx(s): return tuple(int(s[i:i+2],16) for i in (0,2,4))
def mix(a,b,t): t=max(0,min(1,t)); return tuple(round(a[i]+(b[i]-a[i])*t) for i in range(3))
W,H=32,96
def ramp(cs,t): t=max(0,min(.9999,t))*(len(cs)-1); i=int(t); return cs[i] if t-i<.5 else cs[i+1]
NEON=[hx(c) for c in ('6a18c8','9a30f0','d050ff','ff8cf4','ffd8ff')]
def frame(p,g,x,y,box=hx('1b1230')):
    c=box
    if x in(0,31): c=hx('3a2866') if x==0 else hx('0d0818')
    if y in(0,95): c=hx('4c3488') if y==0 else hx('0d0818')
    p[x,y]=c; g[x,y]=0
def speaker(f):
    im,gl=Image.new('RGB',(W,H)),Image.new('L',(W,H)); p,g=im.load(),gl.load(); kick=max(0,1-((f*2)%1)*2.2)
    for y in range(H):
        for x in range(W):
            frame(p,g,x,y); d=hx('1b1230')
            if y in(31,63): p[x,y]=hx('0d0818')
            if y in(32,64) and 0<x<31: p[x,y]=hx('3a2866')
            for cy,r in ((48,13.2),(80,13.2),(20,8.2)):
                q=math.hypot(x-15.5,y-cy+.5); a=math.atan2(y-cy,x-15.5)
                if q<=r:
                    big=r>10; k=q/r
                    if k>.86: p[x,y]=ramp(NEON,.35+.45*kick+.2*(a<-1.2 and a>-2.6)); g[x,y]=255
                    elif k>.74: p[x,y]=hx('0d0818')
                    elif k>(.36+.06*kick if big else .4): p[x,y]=mix(hx('30224e'),hx('5a4590'),(.5-(y-cy)/r*.6)*(.6+.4*(int(q)%3>0)))
                    else: p[x,y]=mix(hx('7c5cc8'),hx('d8c4ff'),.55-(x-15.5+y-cy)/r*1.1) if big else mix(hx('ff70d8'),hx('ffe0ff'),.4-(y-cy)/r); g[x,y]=0 if big else 255
            if 4<=y<=8 and 4<=x<=27:                                   # little level lights
                n=(x-4)//4; on=n<2+round(4*(.35+.65*kick)); 
                if (x-4)%4<3: p[x,y]=(NEON[min(4,1+n//2)] if on else hx('2c1c50')); g[x,y]=255 if on else 0
            if (x,y) in((3,34),(28,34),(3,61),(28,61),(3,66),(28,66),(3,92),(28,92)): p[x,y]=hx('8c78c0')
    return im,gl
def lava(f):
    im,gl=Image.new('RGB',(W,H)),Image.new('L',(W,H)); p,g=im.load(),gl.load(); T=2*math.pi
    B=[(15+6*math.sin(T*(f+i*.37)),48+31*math.cos(T*(f+i*.29)),r) for i,r in enumerate((6,4.8,4,3.4,5.2))]+[(16,90,7),(16,6,5)]
    for y in range(H):
        for x in range(W):
            frame(p,g,x,y); p[x,y]=hx('5c2080') if y==0 or x==0 else hx('0d0714') if y==95 or x==31 else hx('1a1024')
            if 10<=y<=85 and 4<=x<=27:
                v=sum(r*r/((x-a)**2+(y-b)**2+.01) for a,b,r in B); edge=min(x-4,27-x); c=ramp([hx(q) for q in('5c1690','7418ac','9020c4')],y/95)
                if v>1: c=ramp([hx(q) for q in('d83cd0','f064e0','fc98f0','ffdcfa')],(v-1)*.4)
                if edge==0: c=mix(c,hx('2c0c44'),.55)
                if x in(7,8) and 14<y<70 and v<=1: c=mix(c,hx('d8a8f4'),.3)
                p[x,y]=c; g[x,y]=255
            elif y in(8,9,86,87) and 2<=x<=29: p[x,y]=hx('c860e8') if y in(8,86) else hx('7a2ca0')
            elif 3<=x<=28 and (y==4 or y==91): p[x,y]=hx('5c2080')
    return im,gl
def arrows(f):
    im,gl=Image.new('RGB',(W,H)),Image.new('L',(W,H)); p,g=im.load(),gl.load()
    for y in range(H):
        for x in range(W):
            frame(p,g,x,y); 
            if 2<=x<=29 and 2<=y<=93: p[x,y]=hx('120b22')
            for n in range(6):
                y0=6+n*15; d=y-y0-abs(x-15.5)*.62
                if 4<=x<=27 and 0<=d<6: t=(math.cos(2*math.pi*(f*2+n/6*2))+1)/2; e=d<1 or d>=5; p[x,y]=mix(hx('3c1480'),ramp(NEON,.25+.75*t),.25+.75*t) if not e else mix(hx('28105c'),NEON[1],t); g[x,y]=255
    return im,gl

def lines(f, C):
    """Two high and still: four glowing lines, C from top to bottom (glint, line, edge). They run on to the next block."""
    im,gl=Image.new('RGB',(W,64)),Image.new('L',(W,64)); p,g=im.load(),gl.load()
    for y in range(64):
        n,k=divmod(y,16); q=[hx(v) for v in C[n]]; d=mix(hx('17112a'),hx('0c0a1c'),(k-9)/6) if k>9 else mix(hx('0a0818'),hx('110d22'),k/5)
        c=q[0] if k==6 else q[1] if k in(7,8) else q[2] if k==9 else mix(d,q[1],.30) if k in(5,10) else mix(d,q[1],.12) if k in(4,11) else d
        for x in range(W): p[x,y]=c
    return im,gl
BLUE=[('9ce8ff','3cc4f4','1c94d8'),('74c4ff','2494f0','1468c4'),('5c9cff','1c64e0','0c40a4'),('4474e4','1a40b4','0c2478')]
PINK=[('ffd0f4','ff70d0','d83cb0'),('ff9cf0','ec48dc','b028b4'),('d88cff','a848f4','7c28c8'),('a07cf4','6c38d8','4a209c')]

def upright(f, C):
    """One block and still: lines() turned a quarter, so two lines go straight up with the same spacing, glow and dark between them. They run on
    to the block above and below. The first try had both lines close together in one tone on a flat panel; next to the blue lines that looked wrong."""
    im,gl=lines(f, C+C); box=(0,0,32,32); return im.crop(box).transpose(Image.Transpose.TRANSPOSE),gl.crop(box).transpose(Image.Transpose.TRANSPOSE)

def pillar(f, edges=False):
    """One block and still: a neon pillar that stands alone. Two tubes near the middle with light between them, dark at the edges; or a tube along both edges, dark in the middle. The same from both sides."""
    dark,body=hx('0c0a1c'),hx('a848f4'); g=lambda t: mix(dark,body,t); light,deep=hx('d88cff'),hx('7c28c8'); im,gl=Image.new('RGB',(W,32)),Image.new('L',(W,32)); p=im.load()
    row=[hx('0a0818')]*2+[dark,g(.05),g(.05),g(.12),g(.12),g(.24),deep,body,light,body,deep,g(.40),g(.32),g(.32)]
    if edges: row=[hx('0a0818'),g(.12),g(.32),deep,body,light,body,deep,g(.36),g(.24),g(.14),g(.14),g(.06),g(.06),dark,dark]
    for x in range(W):
        for y in range(32): p[x,y]=(row+row[::-1])[x]
    return im,gl

PAD = ('nw', 'n', 'ne', 'w', 'c', 'e', 'sw', 's', 'se'); PAD_FRAMES = 32
def pad(f):
    """The teleport pad, 3 x 3 blocks from above: three squares with the profile, spacing and colours of the blue lines. Light runs out from the
    middle and makes each line glow. Kept this simple on purpose: the owner turned down a pad with a portal, metal and arrows."""
    n, h = 96, 48; im = Image.new('RGB', (n, n)); p = im.load(); R = f * (h + 14) - 6; line = lines(0, BLUE)[0].load(); off = line[0, 0]
    for y in range(n):
        for x in range(n):
            e = max(x - h if x >= h else h - 1 - x, y - h if y >= h else h - 1 - y); i, k = divmod(e, 16); k = 15 - k; w = int(max(0, 1 - abs(e - R) / 12) * 5 + .5) / 5; c = line[0, i * 16 + k]
            if 4 <= k <= 11: c = mix(off, c, .45 + .55 * w)
            p[x, y] = mix(c, hx(BLUE[i][0]), .45 * w) if 6 <= k <= 9 else mix(c, hx(BLUE[i][1]), .30 * w)
    return im

#        name: (drawing, frames, ticks per frame, blend, note block instrument and notes of bottom, middle, top)
BLOCKS = {'lava_lamp': (lava, 48, 5, True, 'bit', (9, 10, 11)),
          'speaker': (speaker, 16, 2, False, 'bit', (3, 4, 5)),
          'arrows': (arrows, 16, 3, False, 'bit', (6, 7, 8)),
          'blue_lines': (lambda f: lines(f, BLUE), 1, 1, False, 'bit', (14, 15)),          # two high: bottom and top
          'pink_lines': (lambda f: lines(f, PINK), 1, 1, False, 'bit', (16, 17)),
          'purple_lines_up': (lambda f: upright(f, PINK[2:]), 1, 1, False, 'bit', (18,)),
          'neon_pillar': (pillar, 1, 1, False, 'bit', (19,)),
          'neon_pillar_edges': (lambda f: pillar(f, True), 1, 1, False, 'bit', (20,))}              # one block, stack as high as you like
# One block that joins on every side (seamless_blocks.py): side, top, frames, ticks, note block instrument and note.
SEAMLESS = {'music_bars': ('bars', 'lights', 32, 2, 'bit', 12), 'lava': ('lava', 'lava', 64, 4, 'bit', 13),
            'lava2': ('lava2', 'lava2', 64, 4, 'bit', 13), 'lava3': ('lava3', 'lava3', 64, 4, 'bit', 13), 'lava4': ('lava4', 'lava4', 64, 4, 'bit', 13)}
A = 'assets/clubtopia/'
def picture(q, tiles, ticks, blend):
    o = Image.new('RGB', (32, 32 * len(tiles)))
    for i, t in enumerate(tiles): o.paste(t, (0, 32 * i))
    o.quantize(255, dither=Image.Dither.NONE).convert('RGB').save(f'{A}textures/{block(q)}.png', optimize=True)
    if len(tiles) > 1: json.dump({'animation': {'frametime': ticks, 'interpolate': blend}}, open(f'{A}textures/{block(q)}.png.mcmeta', 'w'), indent=2)
def write(q, tiles, ticks, blend, inst, note, d, top=None):
    picture(q, tiles, ticks, blend); lit = {'shade': False, 'shade_direction_override': 'up', 'light_emission': 15} if top else {}
    side = {s: {'uv': [0, 0, 16, 16], 'texture': '#side', 'cullface': s} for s in ('north', 'south', 'east', 'west')}; end = {s: {'uv': [0, 0, 16, 16], 'texture': '#end', 'cullface': s} for s in ('up', 'down')}
    json.dump({'parent': 'minecraft:block/block', 'ambientocclusion': False, 'textures': {'particle': '#end', 'side': f'clubtopia:{block(q)}', 'end': top or 'minecraft:block/black_concrete'},
               'elements': [{'from': [0, 0, 0], 'to': [16, 16, 16], 'shade': False, 'shade_direction_override': 'up', 'light_emission': 15, 'faces': side}, {'from': [0, 0, 0], 'to': [16, 16, 16], **lit, 'faces': end}]}, open(f'{A}models/{block(q)}.json', 'w'), indent=2)
    json.dump({'model': {'type': 'minecraft:model', 'model': f'clubtopia:{block(q)}'}}, open(f'{A}items/{q}.json', 'w'), indent=2)
    d['variants'][f'instrument={inst},note={note},powered=true'] = {'model': f'clubtopia:{block(q)}'}
def teleport_pad(d):
    pics = [pad(i / PAD_FRAMES) for i in range(PAD_FRAMES)]; black = 'minecraft:block/black_concrete'
    for i, part in enumerate(PAD):
        q, x, y = f'teleport_pad_{part}', i % 3 * 32, i // 3 * 32; picture(q, [o.crop((x, y, x + 32, y + 32)) for o in pics], 2, False)
        face = lambda s, t: {'uv': [0, 0, 16, 16], 'texture': t, 'cullface': s}
        json.dump({'parent': 'minecraft:block/block', 'ambientocclusion': False, 'textures': {'particle': f'clubtopia:{block(q)}', 'top': f'clubtopia:{block(q)}', 'side': black},
                   'elements': [{'from': [0, 0, 0], 'to': [16, 16, 16], 'shade': False, 'shade_direction_override': 'up', 'light_emission': 15, 'faces': {'up': face('up', '#top')}},
                                {'from': [0, 0, 0], 'to': [16, 16, 16], 'faces': {s: face(s, '#side') for s in ('north', 'south', 'east', 'west', 'down')}}]}, open(f'{A}models/{block(q)}.json', 'w'), indent=2)
        json.dump({'model': {'type': 'minecraft:model', 'model': f'clubtopia:{block(q)}'}}, open(f'{A}items/{q}.json', 'w'), indent=2)
        d['variants'][f'instrument=didgeridoo,note={14 + i},powered=true'] = {'model': f'clubtopia:{block(q)}'}
def party(P, d, n=64, ticks=3):
    """Party lights: one picture over 4 x 4 blocks, cut in 16. There is a block for every place (x, y, z counted to 4), 64 in all; the plugin
    sets the right one (pattern: 4 in blocks.yml, CustomBlock.patternIndex must count the same way). On the walls the picture runs along x - z:
    that goes on around a corner. North and west look at it from behind, so those are mirrored."""
    pics = [P.party(i / n) for i in range(n)]; T = 'clubtopia:block/party_lights/'
    for q in ('textures', 'models'): os.makedirs(f'{A}{q}/block/party_lights', exist_ok=True)
    for u in range(4):
        for v in range(4): picture(f'party_lights/t{u}{v}', [q.crop((u * 32, v * 32, u * 32 + 32, v * 32 + 32)) for q in pics], ticks, False)
    for i in range(64):
        x, z, y = i % 4, i // 4 % 4, i // 16; wall = 3 - y; t = lambda u, v: T + f't{u % 4}{v % 4}'
        faces = {s: {'uv': [16, 0, 0, 16] if s in ('north', 'west') else [0, 0, 16, 16], 'texture': '#' + s, 'cullface': s} for s in ('north', 'south', 'east', 'west', 'up', 'down')}
        json.dump({'parent': 'minecraft:block/block', 'ambientocclusion': False,
                   'textures': {'particle': t(0, 0), 'north': t(x - z, wall), 'east': t(x - z, wall), 'south': t(x - z - 1, wall), 'west': t(x - z - 1, wall), 'up': t(x, z), 'down': t(x, 3 - z)},
                   'elements': [{'from': [0, 0, 0], 'to': [16, 16, 16], 'shade': False, 'shade_direction_override': 'up', 'light_emission': 15, 'faces': faces}]}, open(f'{A}models/block/party_lights/{i}.json', 'w'), indent=2)
        d['variants'][f"instrument={('pling', 'cow_bell', 'didgeridoo')[i // 25]},note={i % 25},powered=true"] = {'model': T + str(i)}
    json.dump({'model': {'type': 'minecraft:model', 'model': T + '0'}}, open(f'{A}items/party_lights.json', 'w'), indent=2)
def main():
    import seamless_blocks as P
    bs = 'assets/minecraft/blockstates/note_block.json'; d = json.load(open(bs))
    for name, (fn, n, ticks, blend, inst, notes) in BLOCKS.items():
        pics = [fn(i / n)[0] for i in range(n)]
        h = len(notes)
        for k, (part, note) in enumerate(zip({3: ('_bottom', '_middle', '_top'), 2: ('_bottom', '_top'), 1: ('',)}[h], notes)): write(name + part, [p.crop((0, 32 * (h - 1 - k), 32, 32 * (h - k))) for p in pics], ticks, blend, inst, note, d)
    for name, (fn, up, n, ticks, inst, note) in SEAMLESS.items():
        if up != fn: picture(name + '_top', [getattr(P, up)(i / n) for i in range(n)], ticks, False)
        write(name, [getattr(P, fn)(i / n) for i in range(n)], ticks, False, inst, note, d, 'clubtopia:' + block(name + ('_top' if up != fn else '')))
    d['variants']['instrument=bit,note=13,powered=true'] = [{'model': f'clubtopia:{block(q)}'} for q in ('lava', 'lava2', 'lava3', 'lava4')]   # the game picks one by place
    party(P, d); teleport_pad(d)
    json.dump(d, open(bs, 'w'), separators=(',', ':'))
if __name__ == '__main__': main()
