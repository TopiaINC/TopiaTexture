#!/usr/bin/env python3
"""Draws the pictures on the wall with the plants, on the far side of the GAMES tower in the lobby, in the style of the banner in spawn. Run from the pack root.

    python3 .github/tools/plant_walls.py [file.png]

Beside the plants: floating islands without a frame, 4 x 6 blocks. In the middle: the party, 4 x 5 blocks with a frame and half a block of wall round it.
Writes the pictures, their models and items for item displays; with a file name only a picture of all three.
"""
from places import item
import json, os, random, sys
from PIL import Image
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import games_wall as G, lobby_corners as C, welcome_picture as V
S, W, c, cs, mix, INK, WHITE = C.S, C.W, C.c, C.cs, C.mix, C.INK, C.WHITE
def size(w,h):
    for m in (S,C,V): m.BW,m.BH=w,h
    W.W,W.H=w,h
BW, BH, MW, MH = 128, 192, 128, 160
def sky(im,lo,hi,seed):
    L=W.Layer(); n=hi-lo; cuts=[]
    for b in range(1,n+1):
        r=random.Random(seed+b); x=W.W*b/(n+1); at=(0,30,60,90,W.H); k=[x+12+r.randint(-3,3)]+[x+4+r.randint(-4,4),x-2+r.randint(-4,4)]+[x-9,x-11]; row=[]
        for (y0,y1),k0,k1 in zip(zip(at,at[1:]),k,k[1:]): row+=[k0+(k1-k0)*(y-y0)/(y1-y0) for y in range(y0,y1)]
        cuts.append(row)
    for y in range(W.H):
        for x in range(W.W): L.px(x,y,W.SKY[lo+sum(x>q[y] for q in cuts)])
    p=L.p; r=random.Random(seed)
    for _ in range(60): x,y=r.randrange(4,W.W-4),r.randrange(4,100); L.px(x,y,mix(p[x,y],c('f4e6ff'),r.choice((.3,.5,.85))))
    for _ in range(8):
        x,y=r.randrange(8,W.W-8),r.randrange(8,90); o=p[x,y]; L.dots(WHITE,(x,y)); L.dots(mix(o,WHITE,.6),(x+1,y),(x-1,y),(x,y+1),(x,y-1))
    W.put(im,L)
def people(im,ps):
    for n,x,g,fl,pose in ps: W.shade(im,x-7,x+5,g); C.who(im,n,x,g,fl,pose)
def club(im,x,y):
    W.house(im,x,y,25,32,16,W.ORANGE,W.PLUM,3); L=W.Layer()
    L.rect(x+7,y+15,x+18,y+32,W.WOOD[2]); L.rect(x+9,y+17,x+16,y+32,W.GLOW[2]); L.rect(x+9,y+17,x+12,y+24,W.GLOW[3]); L.rect(x+13,y+17,x+13,y+32,W.WOOD[1]); W.put(im,L.ink())
    W.awning(im,x+2,x+23,y+6,y+11,2,5,W.PINK,W.CREAM); L=W.Layer(); L.rows(x+9,y-7,['...y...','..yyy..','yyyyyyy','.yyyyy.','.yy.yy.'],dict(y=W.GOLD[2])); W.put(im,L.ink()); W.pane(im,x+30,y+11,5,6)
def hut(im,x,y):
    W.house(im,x,y,21,30,17,W.RED,W.MINT,1); W.pane(im,x+7,y+5,7,8); L=W.Layer(); L.rect(x+6,y+19,x+14,y+30,W.WOOD[2]); L.rect(x+8,y+21,x+12,y+30,W.WOOD[1]); L.px(x+11,y+26,W.GOLD[3]); W.put(im,L.ink()); W.pane(im,x+26,y+11,5,6)
def islands(left):
    """No frame and no sky: islands that float on the dark wall. The plants hide the outer half below row 96."""
    size(BW, BH); im=Image.new('RGBA',(128,192)); 
    if left:
        W.cloud(im,58,20,1,W.ICE); W.cloud(im,4,50,0,W.ICE); W.hot_air(im,32,26,12); W.balloon(im,82,44,5,W.RED,8,1); W.balloon(im,93,52,4,W.GOLD,7,1)
        G.rock(im,8,104,90); club(im,45,58); people(im,(('mage',24,91,False,'wave'),('king',90,91,True,'cheer')))
        G.rock(im,57,99,149); people(im,(('party',78,150,False,'cheer'),))
    else:
        W.cloud(im,36,16,1,W.LILAC); W.cloud(im,84,44,0,W.ROSE); S.stick(im,S.part(W.island),76,8); W.balloon(im,34,42,5,W.TEAL,8,1); W.balloon(im,24,52,4,W.PINK,7,1)
        G.rock(im,23,119,90,grass=W.AQUA); W.lighthouse(im,102,50,90); hut(im,42,60); people(im,(('winter',34,91,False,'wave'),('astro',85,91,True,'wave')))
        G.rock(im,28,70,149,grass=W.AQUA); people(im,(('froggy',50,150,True,'cheer'),))
    return im
def middle():
    """The party, framed like the banner."""
    size(MW, MH); im=Image.new('RGBA',(MW,MH),INK); sky(im,0,13,90)
    for a in ((4,20,1,W.ICE),(92,14,1,W.ROSE,True),(82,54,0,W.LILAC,True),(12,56,0,W.DUSK)): W.cloud(im,*a)
    C.LOW=80; C.fireworks(im,25,42,8,'ffe070'); C.fireworks(im,104,40,8,'60e0ff')
    C.city(im,100,5,'1c1c74 2c34a0 4458cc 84a0f4',('8ce8ff','ffe490'),18,34,0,64,.5); C.city(im,100,8,'7c1c98 a030b8 c44cd4 f08cf4',('ffc0f0','ffe490'),18,34,64,MW,.5)
    C.city(im,106,14,'10104c 1c1c70 2c3498 5068d0',('ffe070','ff9ce0','8ce8ff'),8,17,0,64,.7); C.city(im,106,26,'3c0c60 5c1c88 7c30ac b060dc',('ffe070','ff9ce0','8ce8ff'),8,17,64,MW,.7)
    for x0,x1,k in ((50,14,'ff9ce0'),(58,44,'8ce8ff'),(70,84,'ffe490'),(78,114,'8ce8ff')): C.beam(im,x0,52,x1,124,13,k,.2)
    size(160,128); t=Image.new('RGBA',(160,128)); V.ball(t); size(MW,MH); im.alpha_composite(t.crop((16,0,144,128)),(0,8)); C.draw(im,lambda L:L.rect(63,0,64,18,c('8c78c0')),False)
    # the stage: speakers, table and dance floor
    C.floor(im,0,MW,108,'34187c','4c24a0',('ff70d0','60e0ff','ffe070','a880f4'))
    C.draw(im,lambda L:(C.speaker(L,8,78),C.speaker(L,101,78)))
    people(im,(('dj',64,106,False,'cheer'),))
    def desk(L):
        L.rect(42,94,85,111,c('3c2c74')); L.rect(42,94,85,95,c('b8a4f4')); L.rect(84,96,85,111,c('241a4c'))
        for x in(52,75): L.ball(x,92,6,2.4,cs('150a2c 241a4c 3c2c74 8c74d8'))
        L.rows(60,99,['...y...','..yyy..','yyyyyyy','.yyyyy.','.yy.yy.'],dict(y=c('ffd84c')))
        for i,h in enumerate((3,6,4,7)): L.rect(46+i*3,108-h,47+i*3,108,c(('50dcfc','ff70d0')[i%2])); L.rect(72+i*3,108-(10-h),73+i*3,108,c(('ff70d0','50dcfc')[i%2]))
    C.draw(im,desk)
    for q in ((20,66,5,W.RED),(29,72,4,W.GOLD),(108,66,5,W.TEAL)): W.balloon(im,*q,8,1)
    people(im,(('star',32,134,False,'cheer'),('climber',97,134,True,'cheer')))
    p=im.load(); a,b=c('6a7a9e'),c('3e4968'); ins=lambda x,y:0<=x<MW and 0<=y<MH and (16<=y<MH-16 or 16<=x<MW-16)
    for y in range(MH):
        for x in range(MW):
            if not ins(x,y): p[x,y]=(0,0,0,0); continue
            for d in(1,2,3):
                if not all(ins(x+i,y+j) for i in(-d,0,d) for j in(-d,0,d)): p[x,y]=(a,b,INK)[d-1]; break
    return im
def model(name, w, h):
    """One flat piece on the wall. The item display stands in the middle, half a block in front of the wall, scale h, yaw 180."""
    m = lambda v: round(8 + v * 16 / h, 4)
    return {'textures': {'0': f'clubtopia:{item(name)}', 'particle': f'clubtopia:{item(name)}'}, 'elements': [{'from': [m(-w / 2), 0, m(-.48)], 'to': [m(w / 2), 16, m(-.48)], 'shade': False, 'shade_direction_override': 'up', 'light_emission': 15, 'faces': {'south': {'uv': [0, 0, 16, 16], 'texture': '#0', 'tintindex': 0}}}]}
def main():
    pics = {'plant_wall_left': islands(True), 'plant_wall_middle': middle(), 'plant_wall_right': islands(False)}
    if len(sys.argv) > 1:
        o = Image.new('RGBA', (BW * 3 + 32, BH)); [o.paste(q, (i * (BW + 16), (BH - q.height) // 2)) for i, q in enumerate(pics.values())]; o.save(sys.argv[1]); return
    for name, q in pics.items():
        q.save(f'{C.A}textures/{item(name)}.png', optimize=True); json.dump(model(name, q.width // 32, q.height // 32), open(f'{C.A}models/{item(name)}.json', 'w'), indent=2)
        json.dump({'model': {'type': 'minecraft:model', 'model': f'clubtopia:{item(name)}', 'tints': [{'type': 'minecraft:constant', 'value': 0xFDFEFD}]}}, open(f'{C.A}items/{name}.json', 'w'), indent=2)   # the tint gives full light, see lobby_corners.py
if __name__ == '__main__': main()
