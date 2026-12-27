#!/usr/bin/env python3
"""Draws the two pictures on the walls beside the plants, on the far side of the GAMES tower in the lobby, in the style of the banner in spawn. Run from the pack root.

    python3 .github/tools/plant_walls.py [file.png]

Each is 4 x 6 blocks, 32 px to a block, without the two corners towards the middle of the tower: stairs stand in front there.
Writes the pictures, their models and items for item displays; with a file name only a picture of both.
"""
import json, os, random, sys
from PIL import Image
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lobby_corners as C, welcome_picture as V
S, W, c, cs, mix, INK, WHITE = C.S, C.W, C.c, C.cs, C.mix, C.INK, C.WHITE
def size(w,h):
    for m in (S,C,V): m.BW,m.BH=w,h
    W.W,W.H=w,h
BW,BH=128,192
# 4 x 6 blocks without the two corners on the side of the tower's middle, where stairs stand in front
def inside(x,y,left): 
    if not(0<=x<BW and 0<=y<BH): return False
    return not((x>=96 if left else x<32) and (y<32 or y>=160))
def frame(im,left):
    p=im.load(); a,b=c('6a7a9e'),c('3e4968')
    for y in range(BH):
        for x in range(BW):
            if not inside(x,y,left): p[x,y]=(0,0,0,0); continue
            for d in range(1,4):
                if not all(inside(x+i,y+j,left) for i in(-d,0,d) for j in(-d,0,d)): p[x,y]=(a,b,INK)[d-1]; break
def sky(im,lo,hi,seed):
    L=W.Layer(); n=hi-lo; cuts=[]
    for b in range(1,n+1):
        r=random.Random(seed+b); x=BW*b/(n+1); at=(0,30,60,90,BH); k=[x+12+r.randint(-3,3)]+[x+4+r.randint(-4,4),x-2+r.randint(-4,4)]+[x-9,x-11]; row=[]
        for (y0,y1),k0,k1 in zip(zip(at,at[1:]),k,k[1:]): row+=[k0+(k1-k0)*(y-y0)/(y1-y0) for y in range(y0,y1)]
        cuts.append(row)
    for y in range(BH):
        for x in range(BW): L.px(x,y,W.SKY[lo+sum(x>q[y] for q in cuts)])
    p=L.p; r=random.Random(seed)
    for _ in range(60): x,y=r.randrange(4,BW-4),r.randrange(4,100); L.px(x,y,mix(p[x,y],c('f4e6ff'),r.choice((.3,.5,.85))))
    for _ in range(8):
        x,y=r.randrange(8,BW-8),r.randrange(8,90); o=p[x,y]; L.dots(WHITE,(x,y)); L.dots(mix(o,WHITE,.6),(x+1,y),(x-1,y),(x,y+1),(x,y-1))
    W.put(im,L)
def people(im,ps):
    for n,x,g,fl,pose in ps: W.shade(im,x-7,x+5,g); C.who(im,n,x,g,fl,pose)
def water(im,y):
    W.bank(im,[(0,y+2),(24,y),(52,y-2),(84,y-1),(108,y+1)],W.SEA,3); W.bank(im,[(0,y+11),(30,y+9),(60,y+8),(92,y+10)],W.CYAN,3)
    W.bank(im,[(0,y+23),(34,y+21),(66,y+20),(100,y+22)],W.SEA,4); W.bank(im,[(0,y+36),(40,y+34),(74,y+33),(104,y+35)],W.CYAN,3); W.bank(im,[(0,y+48),(40,y+46),(80,y+47)],W.SEA,4)
    W.flow(im,((40,y+14,7),(76,y+12,6),(64,y+27,8),(94,y+28,6),(70,y+41,7)))
def left():
    im=Image.new('RGBA',(BW,BH),INK); sky(im,0,7,31)
    for a in ((50,16,1,W.ICE),(-6,70,1,W.ICE),(76,62,0,W.DUSK,True),(6,8,0,W.ICE)): W.cloud(im,*a)
    L=W.Layer(); L.ball(84,44,6,6,cs('3a1f9c 5a48e0 86a0ff d0f0ff')); W.put(im,L.ink())
    W.hot_air(im,36,38,15)
    W.bank(im,[(0,96),(14,91),(40,94),(62,99),(84,103)],cs('0c55a4 1484cc 2cb4e4 9cf4ff'),4)
    W.bank(im,[(52,104),(66,97),(90,93),(112,96)],cs('4c1490 6c1ca8 8c2cc0 c050e0'),4)
    W.leaves(im,[(8,112,9),(20,118,8),(4,126,8)],W.AUTUMN,4)
    # the club from the banner, seen a bit closer to the middle
    x,y=51,100; W.house(im,x,y,25,32,16,W.ORANGE,W.PLUM,3); L=W.Layer()
    L.rect(x+7,y+15,x+18,y+32,W.WOOD[2]); L.rect(x+9,y+17,x+16,y+32,W.GLOW[2]); L.rect(x+9,y+17,x+12,y+24,W.GLOW[3]); L.rect(x+13,y+17,x+13,y+32,W.WOOD[1]); W.put(im,L.ink())
    W.awning(im,x+2,x+23,y+6,y+11,2,5,W.PINK,W.CREAM); L=W.Layer(); L.rows(x+9,y-7,['...y...','..yyy..','yyyyyyy','.yyyyy.','.yy.yy.'],dict(y=W.GOLD[2])); W.put(im,L.ink()); W.pane(im,x+30,y+11,5,6)
    water(im,134)
    for q in ((70,66,6,W.RED),(82,76,5,W.GOLD),(8,60,5,W.TEAL)): W.balloon(im,*q,9,1)
    people(im,(('king',84,157,True,'cheer'),('mage',26,166,False,'wave'),('party',73,184,False,'cheer')))
    frame(im,True); return im
def right():
    im=Image.new('RGBA',(BW,BH),INK); sky(im,6,13,57)
    for a in ((40,10,1,W.DUSK,True),(84,60,1,W.ROSE,True),(4,64,0,W.LILAC),(100,14,0,W.ROSE,True)): W.cloud(im,*a)
    q=S.part(W.island); S.stick(im,q,46,22)
    L=W.Layer(); L.ball(22,48,6,6,cs('7a1f58 c4483c ff8a3c ffc470')); W.put(im,L.ink())
    W.bank(im,[(0,100),(16,95),(40,92),(64,96),(84,101)],cs('4c1490 6c1ca8 8c2cc0 c050e0'),4)
    W.bank(im,[(56,104),(74,98),(96,93),(114,89)],cs('7414a4 a41cb8 d43acc ff86e4'),4)
    W.lighthouse(im,99,76,140)
    x,y=30,102; W.house(im,x,y,21,30,17,W.RED,W.MINT,1); W.pane(im,x+7,y+5,7,8); L=W.Layer(); L.rect(x+6,y+19,x+14,y+30,W.WOOD[2]); L.rect(x+8,y+21,x+12,y+30,W.WOOD[1]); L.px(x+11,y+26,W.GOLD[3]); W.put(im,L.ink()); W.pane(im,x+26,y+11,5,6)
    water(im,134)
    for q in ((32,70,6,W.TEAL),(44,80,5,W.PINK),(118,40,5,W.GOLD)): W.balloon(im,*q,9,1)
    people(im,(('winter',42,157,False,'wave'),('astro',102,166,True,'wave'),('froggy',54,184,True,'cheer')))
    frame(im,False); return im
def model(name, left):
    """Three flat pieces on the wall. The item display stands in the middle of the picture, half a block in front of the wall, scale 6, yaw 180."""
    el = []; m = lambda v: round(8 + v * 16 / 6, 4)
    for r0, r1 in ((0, 1), (1, 5), (5, 6)):
        x0, x1 = (0, 4) if r1 - r0 == 4 else (0, 3) if left else (1, 4); z = m(-.48)
        el.append({'from': [m(x0 - 2), m(3 - r1), z], 'to': [m(x1 - 2), m(3 - r0), z], 'shade': False, 'light_emission': 15, 'faces': {'south': {'uv': [x0 * 4, round(r0 * 16 / 6, 4), x1 * 4, round(r1 * 16 / 6, 4)], 'texture': '#0', 'tintindex': 0}}})
    return {'textures': {'0': f'clubtopia:item/{name}', 'particle': f'clubtopia:item/{name}'}, 'elements': el}
def main():
    size(BW, BH); pics = {'plant_wall_left': left(), 'plant_wall_right': right()}
    if len(sys.argv) > 1:
        o = Image.new('RGBA', (BW * 2 + 16, BH)); [o.paste(q, (i * (BW + 16), 0)) for i, q in enumerate(pics.values())]; o.save(sys.argv[1]); return
    for name, q in pics.items():
        q.save(f'{C.A}textures/item/{name}.png', optimize=True)
        json.dump(model(name, name.endswith('left')), open(f'{C.A}models/item/{name}.json', 'w'), indent=2)
        json.dump({'model': {'type': 'minecraft:model', 'model': f'clubtopia:item/{name}', 'tints': [{'type': 'minecraft:constant', 'value': 0xFDFEFD}]}}, open(f'{C.A}items/{name}.json', 'w'), indent=2)   # the tint gives full light, see lobby_corners.py
if __name__ == '__main__': main()
