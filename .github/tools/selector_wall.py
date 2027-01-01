#!/usr/bin/env python3
"""Draws the signs of the game selector's wall. Run from the pack root.

    python3 .github/tools/selector_wall.py [preview.png]

Every picture is a font of its own, clubtopia:selector/<picture>, with four letters: a = normal, b = with the lit frame,
c = under maintenance, d = the same with the lit frame. TopiaCore shows a sign by the name of its picture, so a new game is
one function here plus its name in ALL. The maintenance looks are made from the picture by themselves.
People, letters and props come from selector.py and games_wall.py.
"""
import json, math, os, sys
from PIL import Image, ImageDraw
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import selector as S, games_wall as G
C = G.C; W = S.W; c, cs, mix = S.c, S.cs, S.mix; INK, WHITE = S.INK, S.WHITE
BW, BH = 216, 88
S.FAT.update({'K': '##..### ##.###. #####.. ####... ####... #####.. ##.###. ##..###', ' ': '... ... ... ... ... ... ... ...',
              'D': '######. ####### ##..### ##...## ##...## ##..### ####### ######.',
              'B': '######. ####### ##...## ######. ######. ##...## ####### ######.', 'X': '##...## ###.### .#####. ..###.. ..###.. .#####. ###.### ##...##'})
def new():
    S.BW, S.BH = C.BW, C.BH = BW, BH; G.BW = BW; C.F = None; W.W, W.H = 252, 180
    return Image.new('RGBA', (W.W, W.H))
def out(im): q = Image.new('RGBA', (BW, BH)); q.paste(im.crop((0, 0, BW, BH))); return q
def who(im, n, x, y, f=False, pose=None): C.who(im, n, x, y, f, pose) if pose else C.who(im, n, x, y, f)
def put(im, fn, *a, at): S.stick(im, S.part(fn, *a), *at)

def place():
    im=new(); S.sky(im,'3c0454 5c0878 840ca0 ac18c4 d838dc',12); S.hills(im,76,2,19,'8c0ca4 b014c4 dc30e4 ff90fc',2)
    N,M=44,13; g=[['w']*N for _ in range(M)]
    def st(x,y,rows):
        for j,r in enumerate(rows):
            for i,v in enumerate(r):
                if v!='.' and 0<=x+i<N and 0<=y+j<M: g[y+j][x+i]=v
    st(0,0,['ppp.bbb','pp.bbbb','p...bb.']); st(9,1,['.rr.rr.','rrrrrrr','rrrrrrr','.rrrrr.','..rrr..','...r...']); st(18,3,['.gg..gg.','gGgggGgg','gggggggg','gGGGGGGg','.gggggg.']); st(28,1,['...y...','..yyy..','yyyyyyy','.yyyyy.','.yy.yy.']); st(37,0,['ooo.vvv','oo...vv','o.....v'])
    st(0,8,['cc.....','cccc...','ccccc..','cccccc.','ccccccc']); st(9,9,['.bbb..','bbbbb.','bbbbbbb','bbbbbbb']); st(17,10,['ppppp','pppppp','ppppppp']); st(26,8,['..ggg..','.ggggg.','..ggg..','...n...','...n...']); st(35,8,['...oo..rr','..oooorrr','.ooooorrr','oooooorrr','ooooorrrr'])
    col=dict(w='ece6ff',b='3c9cf4',y='ffd23c',r='ff4c78',g='4cc85c',G='1c1438',p='ff8ae0',o='ff9430',v='9c50f0',c='34d8e0',n='98483a')
    L=W.Layer(); x,y=(BW-N*3)//2,33; w,h=N*3,M*3
    for a in (18,w-21): L.rect(x+a,y+h,x+a+3,83,c('98483a'))
    L.rect(x-2,y-2,x+w+1,y+h+1,c('d07c4a')); L.rect(x-2,y-2,x+w+1,y-2,c('f6b878')); L.rect(x-2,y+h+1,x+w+1,y+h+1,c('98483a'))
    for j,r in enumerate(g):
        for i,v in enumerate(r): L.rect(x+i*3,y+j*3,x+i*3+2,y+j*3+2,c(col[v]))
    W.put(im,L.ink(INK)); S.title(im,'PLACE',2,'ffffff c8f8ff 6ce4ff 2cb4f0','14407c 1c6cb0',3,-28)
    for a,k in ((70,'ff4c78'),(84,'ffd23c'),(124,'4cc85c'),(138,'34d8e0')): S.bucket(im,a,78,k)
    who(im,'dj',24,85,False,'point'); who(im,'party',192,86,True); S.brush(im,174,60,'ffd23c',True); who(im,'climber',108,87,False,'cheer'); return out(im)
def lasertag():
    im=new(); S.sky(im,'0c0c3c 181458 281c7c 4028a4 5c38c8',5)
    C.planet(im,200,22,9,('14407c 1c84c0 34b8f0 a4ecf8','1c2c84 3c5cd8 74a0ff d8e8ff','14407c 28a0d8 5cdcff d4ffff'))
    C.city(im,78,3,'1c1058 2c1c7c 4430a4 7c60e0',('ff70c8','60e0ff'),18,34,0,BW,.4)
    S.hills(im,79,0,20,'241470 341c90 4c30b8 60e0ff',0)
    for x,y,k in ((2,66,'ff4ca8'),(202,66,'50dcfc')): G.cover(im,x,y,k)
    G.target(im,102,64); G.laser(im,49,101,70,'ff4ca8',0); G.laser(im,115,163,70,'50dcfc',0)
    who(im,'astro',24,85,False,'point'); G.blaster(im,38,68,'ff4ca8'); who(im,'winter',188,85,True,'point'); G.blaster(im,164,68,'50dcfc',True)
    S.title(im,'LASER TAG',2,'ffffff ffd0f4 ff80d8 ff4cb0','6c0c5c a81c88',3,-28); return out(im)
RUBY, LAPIS = ('7c1030', 'c8243c', 'f04858', 'ff9ca0'), ('1c2c94', '2c54d8', '4c84ff', 'a4ccff')
def block(L, x, y, n, team):
    """A block of a team's colour, n wide: a light edge on top, a dark one below, two stitches."""
    k = [c(v) for v in team]
    L.rect(x, y, x+n-1, y+n-1, k[2]); L.rect(x, y, x+n-1, y+1, k[3]); L.rect(x, y+n-2, x+n-1, y+n-1, k[1]); L.rect(x+n-1, y+2, x+n-1, y+n-1, k[1])
    L.rect(x+3, y+4, x+5, y+4, k[1]); L.rect(x+n-6, y+n-5, x+n-4, y+n-5, k[1])
def carried(im, x, y, n, team): C.draw(im, lambda L: block(L, x, y, n, team))
def battlebox():
    """Two teams and the 3 x 3 box both want to fill."""
    im=new(); red=new(); S.sky(im,'0c1458 142484 1c38b0 2850d4 4478f0',9); S.sky(red,'480820 74102c a01c38 cc3048 ec5060',22)
    S.hills(im,79,0,20,'14206c 1c309c 2c4ccc 8cb8ff',0); S.hills(red,79,0,20,'5c0c28 88183c b82c4c ff9cac',0)
    p,q=im.load(),red.load()
    for y in range(BH):
        for x in range(BW):
            if x<108+(44-y)//4: p[x,y]=q[x,y]                                                 # leans like the letters
    L=W.Layer(); x0,y0=86,38; x1,y1=x0+42,y0+42                                              # blocks of 13 with 2 between them
    L.rect(x0-5,y0-5,x1+5,y1+5,c('5a6488')); L.rect(x0-5,y0-5,x1+5,y0-4,c('c0cbe4')); L.rect(x0-5,y1+4,x1+5,y1+5,c('3a4466')); L.rect(x0-2,y0-2,x1+2,y1+2,c('140c34'))
    for j,row in enumerate(('r.b','rbb','rrb')):
        for i,v in enumerate(row):
            if v!='.': block(L,x0+i*15,y0+j*15,13,RUBY if v=='r' else LAPIS)
    W.put(im,L.ink(INK))
    who(im,'party',22,86,False,'cheer'); carried(im,18,47,11,RUBY); who(im,'dj',60,86,False,'point')
    who(im,'mage',156,86,True,'point'); who(im,'climber',194,86,True,'cheer'); carried(im,188,46,11,LAPIS)
    S.title(im,'BATTLE BOX',2,'ffffff fff4ff e8d4ff c4a4ff','2c1060 5424a0',3,-29); return out(im)
def soon1():
    im=new(); S.sky(im,'40041c 640828 900c3c b8144c e02c60',21); p=im.load()
    for y in range(BH):
        for x in range(BW):
            if abs(x-108)<26+y*.6: p[x,y]=mix(p[x,y],c('ffb0c8'),.2)
    S.hills(im,78,1.5,23,'9c0c48 c41458 f03078 ffa0c4',1); L=W.Layer()
    for x in range(BW):
        side=min(x,BW-1-x); e=7+round(3*abs(math.sin(x/BW*math.pi*5))) if side>12 else 72-side*2
        for y in range(e): L.px(x,y,c(('8c0c34','c01c4c','e8386c')[(x//3)%3]) if y<e-2 else c('ffc838'))
    W.put(im,L.ink(INK)); S.title(im,'COMING SOON',2,'ffffff ffe4ee ffb4d0 ff84b4','6c0834 a8145c',3,-22)
    who(im,'star',36,85); S.box(im,68,71,'ffc838','dd8f1e','ff4c98'); S.box(im,100,66,'34d0e8','1c84c0','ffe05c'); S.box(im,132,71,'b484ff','6c34c0','ffe05c'); who(im,'king',180,85,True); return out(im)
def soon2():
    im=new(); S.sky(im,'02302c 044c44 067060 0c9478 1cbc94',30); S.hills(im,78,2,20,'087c68 0ca084 18cca4 8cffdc'); L=W.Layer()
    for x in range(BW):
        for y in (2,8): L.px(x,y,c('ffc838')); L.px(x,y+1,c('dd8f1e'))
        v=x%12; L.px(x,4+(v if v<6 else 11-v)*2//3,c('ffc838'))
    L.rect(16,10,17,24,c('c0c4dc')); W.put(im,L.ink(INK)); S.box(im,8,29,'ff70b8','c83088','ffe05c')
    S.title(im,'COMING SOON',2,'ffffff e0fff4 a0ffdc 5cf0c0','044c48 088070',3,-22)
    who(im,'climber',46,85); put(im,W.crate,40,40,17,14,at=(66,72)); put(im,W.crate,40,40,17,14,at=(75,58)); S.fence(im,102,71,44); who(im,'astro',178,85,True); return out(im)
def spawn():
    im=new(); S.sky(im,'1c1040 2c1868 442490 6434b8 9448d8',8); W.cloud(im,70,6,1,W.DUSK); W.cloud(im,150,64,1,W.DUSK); put(im,W.island,at=(6,2)); put(im,W.hot_air,60,60,13,at=(180,2)); S.hills(im,79,2,21,'3c1c84 5428ac 7840d8 c090ff',1)
    S.title(im,'SPAWN',3,'ffffff f0dcff d8a8ff b878ff','34107c 5c20b8',4,-14)
    for n,x,f in (('astro',22,0),('climber',62,0),('froggy',106,0),('dj',150,1),('star',190,0)): who(im,n,x,87,bool(f))
    return out(im)
def cabinet(im,x,y,col,scr):
    a=c(col); C.draw(im,lambda L:(L.rect(x,y,x+19,y+36,mix(a,INK,.35)),L.rect(x,y,x+16,y+36,a),L.rect(x,y,x+16,y+5,mix(a,WHITE,.65)),L.rect(x+2,y+8,x+14,y+18,c('140c34')),
      L.rows(x+4,y+10,scr,dict(a=c('ffe070'),b=c('50dcfc'),r=c('ff4ca8'),g=c('7ce850'))),L.rect(x-2,y+21,x+17,y+24,mix(a,WHITE,.3)),L.rect(x+3,y+18,x+3,y+21,c('e4e8f8')),L.rect(x+2,y+17,x+4,y+18,c('ff4c78')),L.rect(x+9,y+21,x+10,y+21,c('ffe070')),L.rect(x+13,y+21,x+14,y+21,c('50dcfc')),L.rect(x+6,y+28,x+10,y+32,mix(a,INK,.5))))
def arcade():
    im=new(); S.sky(im,'04204c 08387c 0c5cac 1488cc 30b8e4',14); S.hills(im,79,0,20,'0c3c7c 1458a4 1c80cc a0f0ff',0); C.lights(im,0,BW,2)
    cabinet(im,8,45,'e83c90',['.........','.aa...b..','aa..b....','.aa...b..','.........','rrrr..rrr']); cabinet(im,34,45,'7c40d8',['..g...g..','...ggg...','..ggggg..','.........','....b....','...bbb...'])
    G.tictac(im,172,43); who(im,'froggy',76,86); G.dice(im,96,73,'ff4c78','b02c50',5); who(im,'mage',150,86,True,'point')
    S.title(im,'ARCADE',3,'ffffff d4f8ff 80e8ff 38c0f8','0c2c6c 1454a0',4,-20); return out(im)
def store():
    im=new(); S.sky(im,'0a1c5c 0e2c84 1240ac 1c5cd0 3484e8',3); L=W.Layer()
    for x in range(-2,BW+2):
        n=(x+2)//13; a=cs('c23c8c ec6cb0 ffa0d0') if n%2 else cs('c8b4c0 f4e4e4 ffffff'); v=(x+2)%13; e=13+(3 if 2<v<10 else 2 if 0<v<12 else 0)
        for y in range(e): L.px(x,y,a[2] if y<3 else a[1] if y<11 else a[0])
    W.put(im,L.ink(INK)); L=W.Layer(); L.rect(0,80,BW,BH,c('98483a')); L.rect(0,78,BW,80,c('f6b878')); L.rect(0,80,BW,80,c('d07c4a'))
    for x in range(5,BW,12): L.rect(x,82,x,BH,c('5a2838'))
    for n,x in (('star',46),('bear',66),('octo',118),('bunny',136),('cat',154)): W.spr(im,n,x,78-len(W.SPR[n][0]))
    S.stick(im,S.part(W.spr,'frog',40,40),90,60); W.put(im,L.ink(INK)); who(im,'party',22,88); who(im,'king',194,88,True)
    S.title(im,'STORE',3,'fff6b0 ffe05c ffc030 ff9a28','7a2c10 b8501c',4,-7); return out(im)
def market():
    im=new(); S.sky(im,'3c1408 6c240c a03c10 d4641c f89030',17); S.hills(im,78,2,24,'8c3410 b04c14 e07824 ffd080',1)
    L=W.Layer()
    for x0,a,b in ((6,'22a07c','ffffff'),(150,'7434c4','ffffff')):
        for q in (x0+2,x0+56): L.rect(q,44,q+2,86,c('98483a'))
        for x in range(60):
            k=c(a) if x//10%2==0 else c('f4e4e4')
            for y in range(12+(2 if 2<x%10<8 else 0)): L.px(x0+x,38+y,mix(k,WHITE,.35) if y<2 else k if y<10 else mix(k,INK,.2))
        L.rect(x0,72,x0+59,75,c('f6b878')); L.rect(x0,75,x0+59,87,c('d07c4a'))
        for x in range(x0+6,x0+59,12): L.rect(x,76,x,87,c('98483a'))
    W.put(im,L.ink(INK))
    for n,x in (('crown',12),('lantern',52),('gift',154),('tophat',192)): W.spr(im,n,x,72-len(W.SPR[n][0]))
    who(im,'climber',88,86,False,'point'); who(im,'dj',128,86,True,'point'); S.coin(im,106,58); S.coin(im,106,68)
    S.title(im,'MARKET',3,'ffffff fff0c0 ffd860 ffac30','7a2008 b84010',4,-24); return out(im)

def dark(im, a, grey=0):
    """The same picture with less light, and a little greyer."""
    o = im.copy(); p = o.load()
    for y in range(o.height):
        for x in range(o.width):
            r, g, b, _ = p[x, y]; m = (r * 3 + g * 5 + b * 2) // 10
            p[x, y] = tuple(round((v + (m - v) * grey) * a) for v in (r, g, b)) + (255,)
    return o
def maintenance(pic):
    """Any picture, closed: dark, two bands of tape and the word on a plate, under the name of the game."""
    im = new(); im.paste(dark(pic, .6, .45), (0, 0)); L = W.Layer(); mid = 66
    for y0, slope in ((mid - 5, .13), (mid - 5, -.13)):
        for x in range(BW):
            top = y0 + round((x - BW / 2) * slope)
            for j in range(9): L.px(x, top + j, c('34284c') if (x + j) // 8 % 2 else c('ffe07c') if j == 0 else c('dd8f1e') if j > 6 else c('ffc838'))
    W.put(im, L.ink(INK)); L = W.Layer()
    L.rect(16, mid - 14, BW - 17, mid + 13, c('ffc838')); L.rect(16, mid - 14, BW - 17, mid - 14, c('fff09a')); L.rect(16, mid + 12, BW - 17, mid + 13, c('dd8f1e')); L.rect(19, mid - 11, BW - 20, mid + 10, c('241640'))
    W.put(im, L.ink(INK)); S.title(im, 'MAINTENANCE', 2, 'ffffff fff0b0 ffd84c ffac28', '7a2c10 b8501c', 3, mid - 44)
    return out(im)
def framed(pic, lit):
    """224 x 96: the picture in the frame the signs always had."""
    o = Image.new('RGBA', (BW + 8, BH + 8), (12, 12, 24, 255)); d = ImageDraw.Draw(o); w, h = o.size
    if lit: d.rectangle((1, 1, w - 2, h - 2), fill=(166, 206, 222, 255)); d.rectangle((1, 1, w - 2, 3), fill=WHITE); d.rectangle((1, h - 4, w - 2, h - 2), fill=WHITE)
    else: d.rectangle((1, 1, w - 2, h - 2), fill=(74, 88, 120, 255)); d.rectangle((3, 3, w - 4, h - 4), fill=(38, 46, 78, 255))
    o.paste(pic, (4, 4)); return o
ALL = dict(spawn=spawn, place=place, lasertag=lasertag, battlebox=battlebox, store=store, arcade=arcade, soon1=soon1, soon2=soon2, market=market)
def main():
    os.makedirs('assets/clubtopia/textures/lobby/selector_wall', exist_ok=True); os.makedirs('assets/clubtopia/font/selector', exist_ok=True); sheets = []
    for name, draw in ALL.items():
        pic = draw(); shut = maintenance(pic); pic = dark(pic, .8) if name.startswith('soon') else pic       # real games stand out from COMING SOON
        sheet = Image.new('RGBA', (2 * (BW + 8), 2 * (BH + 8)))
        for n, (p, lit) in enumerate(((pic, False), (pic, True), (shut, False), (shut, True))): sheet.paste(framed(p, lit), (n % 2 * (BW + 8), n // 2 * (BH + 8)))
        sheet.save(f'assets/clubtopia/textures/lobby/selector_wall/{name}.png', optimize=True); sheets.append(sheet)
        # An ascent of half the height minus 2 puts the middle of the picture on the point of the display.
        json.dump({'providers': [{'type': 'bitmap', 'file': f'clubtopia:lobby/selector_wall/{name}.png', 'ascent': (BH + 8) // 2 - 2, 'height': BH + 8, 'chars': ['ab', 'cd']}]}, open(f'assets/clubtopia/font/selector/{name}.json', 'w'), indent=2)
    if len(sys.argv) > 1:
        o = Image.new('RGB', (sheets[0].width * 2 + 20, (sheets[0].height + 10) * ((len(sheets) + 1) // 2)), (16, 16, 24))
        for n, q in enumerate(sheets): o.paste(q, (n % 2 * (q.width + 20), n // 2 * (q.height + 10)))
        o.resize((o.width * 2, o.height * 2), 0).save(sys.argv[1])
if __name__ == '__main__': main()
