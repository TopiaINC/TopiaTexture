#!/usr/bin/env python3
"""Makes Clubtopia's own sounds: a spaceship in deep space, everything synthesized here. Needs numpy and ffmpeg. Run from the pack root.

    python3 .github/tools/sounds.py [folder for wav files]

Dark and huge: things bend, pull in and burst. Layers of shaped noise, metal that rings, engines and a big room. No tunes and no
beeps: the owner turned down two versions made of notes (the first hurt, the second sounded like an old game).
Writes assets/clubtopia/sounds/*.ogg and sounds.json. The names are used by Sounds.java in TopiaCore.
"""
import json, os, subprocess, sys, zlib
from concurrent.futures import ProcessPoolExecutor
import numpy as np
R=44100; TAU=2*np.pi
def T(d): return np.arange(int(R*d))/R
def rng(s): return np.random.default_rng(zlib.crc32(s.encode()))
def tf(x,mask,N=1024):
    """Shape a stereo sound over time and pitch. mask(t,f) gets a column of times and a row of pitches."""
    H=N//4; w=np.hanning(N+1)[:-1]; L=x.shape[1]; y=np.pad(x,((0,0),(N,N+H))); n=(y.shape[1]-N)//H+1; ix=np.arange(N)[None]+H*np.arange(n)[:,None]
    m=mask(((np.arange(n)*H-N/2)/R)[:,None],np.fft.rfftfreq(N,1/R)[None]+1.); o=np.zeros_like(y)
    for c in range(2):
        g=np.fft.irfft(np.fft.rfft(y[c][ix]*w,axis=1)*m,N,axis=1)*w
        for k in range(4): z=g[k::4]; b=z.reshape(-1); s=k*H; o[c,s:s+len(b)]+=b
    return o[:,N:N+L]/1.5
def noise(s,d,width=.7): n=rng(s).standard_normal((3,int(R*d))); return width*n[:2]+(1-width)*n[2]
def band(c,w): return lambda t,f: np.exp(-(np.log2(f/(c(t) if callable(c) else c))/w)**2)
def low(c,k=4): return lambda t,f: 1/np.sqrt(1+(f/(c(t) if callable(c) else c))**(2*k))
def st(m,pan=0.): return np.stack([m*np.sqrt(.5-pan/2),m*np.sqrt(.5+pan/2)])*1.414
def E(d,a,r,p=1.): t=T(d); return np.minimum(1,t/a)**1.5*np.exp(-np.maximum(0,t-a)/r)**p*np.minimum(1,(d-t)/min(.05,d/4))
def curve(d,*pts): t=T(d); return np.interp(t,[p[0] for p in pts],[p[1] for p in pts])
def engine(s,d,f,cut,voices=9,spread=.012,k=3):
    """Many slightly different motors at once."""
    g=rng(s); f=np.broadcast_to(f,(int(R*d),)); o=np.zeros((2,len(f)))
    for i in range(voices):
        drift=1+spread*g.uniform(-1,1)+.003*np.sin(TAU*g.uniform(.3,2)*T(d)+g.uniform(0,6)); p=np.cumsum(f*drift)/R+g.random(); o+=st(2*(p%1)-1,g.uniform(-.8,.8))
    m=low(cut,k); return tf(o/voices**.5,lambda t,q:m(t,q)*np.minimum(1.,(q/260)**.8))*1.5
def sub(d,f0,f1,r,a=.008): t=T(d); f=f1+(f0-f1)*np.exp(-t/(r*.35)); return .4*st(np.sin(TAU*np.cumsum(f)/R)*E(d,a,r))
def metal(s,f0,d,ring=.12,n=26,hard=.5):
    """A piece of the ship is struck: many unrelated tones that die at different speeds, the high ones first."""
    g=rng(s); t=T(d); o=np.zeros((2,len(t)))
    for i in range(n):
        f=f0*(1+i*.83+g.uniform(-.35,.35)*i**.7); 
        if f>7000: break
        o+=st(np.sin(TAU*f*t+g.uniform(0,6))*np.exp(-t/(ring/(1+i*.22)*g.uniform(.5,1.3))),g.uniform(-.6,.6))*(1+i)**-(1.3-hard)
    k=np.minimum(1,t/.002); return o*k/3+tf(noise(s+'n',d),band(f0*4,1.3))*E(d,.001,.012)*.5
def servo(s,d,f0,f1):
    """An electric motor moving something heavy."""
    f=f0+(f1-f0)*np.sin(np.pi/2*np.minimum(1,T(d)/(d*.4)))*np.minimum(1,(d-T(d))/(d*.25))**.5; x=engine(s,d,f,1500,3,.006); g=tf(noise(s,d),band(1700,.5))*(.6+.4*np.sin(TAU*np.cumsum(f/2)/R)); return (x*.6+g*.35)*E(d,.04,9)
def mix(*p):
    n=max(int(s*R)+x.shape[1] for s,x in p); o=np.zeros((2,n))
    for s,x in p: i=int(s*R); o[:,i:i+x.shape[1]]+=x
    return o
def room(x,size=1.2,wet=.35,dark=2500,pre=.012,metal=0.):
    n=int(size*R*1.2); t=np.arange(n)/R; ir=noise('room%s'%size,size*1.2,1.)[:,:n]
    ir=tf(ir,lambda t,f:np.exp(-6.9*np.maximum(t,0)/size*(1+f/dark))*(f>60)); ir=np.pad(ir,((0,0),(int(pre*R),0)))
    for i,q in enumerate((.011,.019,.031,.043)): ir[i%2,int(q*R)]+=.6*np.abs(ir).max()*(1+metal*4)
    ir/=np.sqrt((ir**2).sum()/2); N=x.shape[1]+ir.shape[1]; W=2**int(np.ceil(np.log2(N))); y=np.fft.irfft(np.fft.rfft(x,W)*np.fft.rfft(ir,W),W)[:,:N]; y[:,:x.shape[1]]+=x/max(wet,1e-6); return y*wet
def back(x): return x[:,::-1]

# --- The sounds ---
def ui_click(): return room(mix((0,tf(back(noise('cc',.09))*curve(.09,(0,0),(.085,1),(.09,0))**2,band(1500,.9))*.5),(.085,sub(.25,135,48,.07)*1.),(.085,tf(noise('cc2',.08),band(1100,.8))*E(.08,.001,.014)*.5)),1.3,.35,2400)
def ui_open(): d=.9; return room(mix((0,tf(back(metal('co',210,d,.3,24,.5)),low(3000))*.9),(0,tf(noise('co',d),band(lambda t:300+1500*np.clip(t/.85,0,1)**2,.8))*curve(d,(0,0),(.86,1),(.9,0))**2*.7),(.86,sub(.9,88,36,.3)*1.2)),1.4,.4,2200)
def ui_deny(): d=.6; return room(mix((0,engine('cd',d,curve(d,(0,74),(.6,49)),lambda t:750*np.exp(-np.maximum(t,0)/.25)+110,11,.045)*E(d,.012,.22)*1.1),(0,sub(d,80,38,.2))),1.4,.32,1400)
def teleport():
    d=1.5; x=engine('ct',d,curve(d,(0,150),(1.45,31)),lambda t:300+1900*np.sin(np.pi*np.clip(t/1.5,0,1))**2,13,.03)*curve(d,(0,0),(.9,.8),(1.4,1),(1.5,0)); w=tf(noise('ct',d),lambda t,f:(.5+.5*np.cos(TAU*f*(.0004+.0035*np.clip(1-t/1.5,0,1))))*np.exp(-(np.log2(f/(500+1700*np.clip(t/1.5,0,1)))/1.3)**2))*curve(d,(0,0),(1.42,1),(1.5,0))**1.7
    return room(mix((0,x*.8),(0,w*1.3),(1.56,sub(2.,95,27,.8)*1.9),(1.56,tf(noise('ct2',2.),band(lambda t:1100*np.exp(-np.maximum(t,0)/.5)+100,1.5))*E(2.,.01,.6)*.9)),3.4,.5,1900)
def laser(): d=.45; return room(mix((0,tf(noise('cl',d),lambda t,f:(.5+.5*np.cos(TAU*f*(.0006+.004*np.clip(t/.3,0,1))))*np.exp(-(np.log2(f/(2600*np.exp(-np.maximum(t,0)/.12)+240))/1.1)**2))*E(d,.003,.12)*1.3),(0,engine('cl',d,130*np.exp(-T(d)/.1)+41,1200,9,.05)*E(d,.003,.13)),(0,sub(d,180,36,.13)*1.1)),1.1,.3,2300)
def pull(s,d,c0,c1,w=.9,p=2.): return tf(noise(s,d),band(lambda t:c0+(c1-c0)*np.clip(t/d,0,1)**2,w))*curve(d,(0,0),(d*.94,1),(d,0))**p
def burst(s,d,c0,r,w=1.3): return tf(noise(s,d),band(lambda t:c0*np.exp(-np.maximum(t,0)/r)+110,w))*E(d,.003,r)
def bent(s,d,slow0,slow1,c0,c1,w=1.1):
    """Noise mixed with a moving copy of itself: hollow, like something passing through metal."""
    return tf(noise(s,d),lambda t,f:(.5+.5*np.cos(TAU*f*(slow0+(slow1-slow0)*np.clip(t/d,0,1))))*np.exp(-(np.log2(f/(c0+(c1-c0)*np.clip(t/d,0,1)))/w)**2))
def choir(s,d,notes,cut,a,r): return sum(engine(s+str(f),d,f,cut,7,.01)*E(d,a,r) for f in notes)/len(notes)**.6
def ui_hover(): return room(mix((0,pull('h',.05,900,1500)*.5),(.045,sub(.08,170,90,.03)*.6),(.045,burst('h2',.05,1200,.012)*.4)),.5,.25,2000)
def ui_success(): return room(mix((0,pull('s',.28,400,1700)*.6),(.26,choir('s',1.3,(110,164.8,220,277.2),lambda t:250+1500*np.exp(-np.maximum(t-.15,0)/.4),.05,.4)),(.26,sub(.7,95,45,.25)),(.26,metal('s',420,.6,.12,14,.2)*.25)),1.8,.42,2400)
def equip(): return room(mix((0,bent('e',.2,.0035,.0006,500,1500)*curve(.2,(0,0),(.17,1),(.2,.2))*.7),(.18,metal('e',230,.25,.045,20,.4)*.8),(.18,sub(.2,120,55,.07))),1.,.32,2200)
def message(): return room(mix((0,metal('m',392,.5,.13,9,.05)*.7),(0,burst('m',.1,1300,.02)*.25),(.16,metal('m2',523,.7,.17,9,.05)*.7),(.16,sub(.3,110,65,.1)*.6)),1.9,.45,2300)
def coins(): return room(mix((0,pull('c',.14,700,2000)*.4),*((.12+.045*i,metal('c%d'%i,f,.3,.05,10,.25)*(.6-.05*i)) for i,f in enumerate((510,640,560,770,690))),(.12,sub(.3,130,60,.09)*.8)),1.4,.36,2600)
def notice(): return room(mix((0,pull('n',.5,250,1100,1.2)*.5),(.45,choir('n',1.9,(55,82.4,110,164.8),lambda t:180+1300*np.sin(np.pi*np.clip((t+.2)/1.8,0,1)),.12,.8)*1.1),(.45,sub(1.2,90,38,.45)*1.2),(.45,metal('n',150,.9,.2,18,.2)*.4)),2.6,.45,2100)
def closed(): d=1.; return room(mix((0,engine('cl',d,curve(d,(0,120),(1,24)),lambda t:1500*np.exp(-np.maximum(t,0)/.3)+130,11,.02)*curve(d,(0,0),(.02,1),(.8,.5),(1,0))),(.05,bent('cl2',.8,.0006,.005,1600,260)*curve(.8,(0,0),(.05,.6),(.8,0))),(.9,sub(.6,80,33,.2)*1.2),(.9,metal('cl',110,.4,.08,18,.3)*.5)),1.7,.38,1800)
def count(): return room(mix((0,metal('k',165,.3,.06,16,.25)),(0,sub(.3,125,50,.09)*1.2),(0,burst('k',.08,900,.018)*.4)),1.1,.34,2000)
def count_last(): return room(mix((0,metal('k',220,.4,.09,18,.35)),(0,sub(.4,150,48,.12)*1.4),(0,burst('kl',.16,1700,.035)*.6),(0,engine('kl',.35,82,900,7)*E(.35,.006,.09)*.7)),1.4,.38,2300)
def go(): return room(mix((0,sub(1.4,130,29,.5)*1.9),(0,burst('g',1.5,2300,.35,1.5)*.9),(0,choir('g',1.5,(55,82.4,110,164.8),lambda t:2200*np.exp(-np.maximum(t,0)/.35)+200,.008,.45)*1.2)),2.6,.44,2300)
def turn(): return room(mix((0,pull('t',.16,500,1400)*.6),(.15,metal('t',330,.6,.13,10,.1)*.8),(.15,sub(.35,115,55,.12))),1.5,.4,2300)
def mark_x(): d=.24; return room(mix((0,bent('x',d,.0005,.004,2300,350)*E(d,.003,.08)*1.1),(0,sub(.2,170,55,.07)),(.02,metal('x',260,.2,.035,16,.4)*.5)),.8,.28,2200)
def mark_o(): d=.28; return room(mix((0,bent('o',d,.004,.0006,350,1500)*curve(d,(0,0),(.2,1),(.28,0))),(0,engine('o',d,curve(d,(0,48),(.28,95)),900,7,.03)*curve(d,(0,0),(.2,1),(.28,0))*.7),(.21,sub(.25,110,60,.08))),.8,.28,2000)
def draw(): d=1.1; return room(mix((0,engine('d1',d,curve(d,(0,98),(.8,73.4)),700,7,.01)*E(d,.06,.5)),(0,engine('d2',d,curve(d,(0,55),(.8,73.4)),700,7,.01)*E(d,.06,.5)),(.8,sub(.6,80,40,.2)*.8)),1.9,.4,1900)
def lose(): d=2.; f=curve(d,(0,1),(.4,.97),(2,.5)); return room(mix((0,sub(.8,100,40,.3)*1.2),*((0,engine('l%d'%i,d,q*f,lambda t:1200*np.exp(-np.maximum(t,0)/.6)+140,9,.014)*E(d,.03,.8)*.55) for i,q in enumerate((55,65.4,82.4,110))),(.1,bent('l',1.7,.0006,.006,1200,180)*curve(1.7,(0,0),(.1,.5),(1.7,0)))),2.4,.42,1800)
def laser_hit(): return room(mix((0,metal('lh',520,.1,.016,18,.6)*.9),(0,sub(.12,190,80,.04)*1.1),(0,burst('lh',.05,1900,.01)*.5)),.4,.22,2500)
def laser_hurt(): d=.3; return room(mix((0,burst('lu',d,1900,.07)*1.1),(0,bent('lu2',d,.0005,.0045,1700,260)*E(d,.003,.09)*.9),(0,sub(.35,170,38,.11)*1.7),(0,metal('lu',170,.25,.045,18,.4)*.6)),.9,.28,1900)
def blade(): d=.26; return room(mix((0,bent('b',d,.003,.0007,450,2100,.8)*curve(d,(0,0),(.13,1),(.26,0))),(.13,metal('b',360,.35,.07,18,.4)*.6),(.13,sub(.2,150,55,.07)*1.2)),.8,.26,2300)
def base_hit(): return room(mix((0,metal('bh',95,.9,.17,26,.4)*1.2),(0,sub(.5,120,40,.17)*1.6),(0,burst('bh',.3,1500,.07)*.7)),1.5,.36,1900,metal=.5)
def base_down():
    d=2.4; return room(mix((0,pull('bd',.32,1500,300,1.3,1.5)*.7),(.3,sub(d,110,25,.9)*2.2),(.3,burst('bd2',d,1900,.6,1.7)*1.4),(.3,engine('bd',d,curve(d,(0,90),(2.4,20)),lambda t:1700*np.exp(-np.maximum(t,0)/.6)+110,11,.05)*E(d,.005,.7)*1.1),(.34,metal('bd',70,1.4,.3,28,.5)*.7),(.75,metal('bd3',130,.9,.18,22,.5)*.4),(1.15,metal('bd4',105,.9,.18,22,.5)*.3)),3.2,.44,1900,metal=.4)
def takedown(): return room(mix((0,pull('td',.12,1700,500,1.,1.5)*.6),(.11,sub(.8,140,34,.25)*1.7),(.11,burst('td2',.6,1300,.12)*.8),(.11,choir('td',.8,(73.4,110,146.8),lambda t:1300*np.exp(-np.maximum(t,0)/.25)+160,.008,.22)*.8)),1.6,.38,2000)
def headshot(): return room(mix((0,metal('hs',480,.3,.06,20,.6)),(0,burst('hs0',.1,2300,.018)*.5),(.03,pull('hs',.14,2000,500,1.,1.5)*.6),(.16,sub(1.,150,30,.32)*2.),(.16,burst('hs2',.8,1700,.16)*.9),(.16,choir('hs',1.,(73.4,110,146.8,220),lambda t:1800*np.exp(-np.maximum(t,0)/.3)+170,.008,.3)*.9)),1.9,.4,2100)

# How loud each sound is made: the loudest 50 ms as an ear hears it (A-weighted dB). The names are the list of all sounds.
LEVEL = dict(ui_hover=-34, ui_click=-28, ui_open=-25, ui_deny=-26, ui_success=-24, equip=-27, message=-25, coins=-26, notice=-22, teleport=-21, closed=-25,
             count=-26, count_last=-24, go=-21, turn=-25, mark_x=-25, mark_o=-25, draw=-24, lose=-22,
             laser=-24, laser_hit=-25, laser_hurt=-23, blade=-25, base_hit=-22, base_down=-20, takedown=-23, headshot=-21)
PLACED = {'mark_x', 'mark_o', 'laser', 'laser_hurt', 'blade', 'base_hit'}  # heard from a place in the world: only mono has a direction
def ear(f): q=np.maximum(f,1.)**2; a=12194.**2*q**2/((q+20.6**2)*np.sqrt((q+107.7**2)*(q+737.9**2))*(q+12194.**2)); return a*1.2589
def loud(x): n=int(.05*R); L=x.shape[1]+R; y=np.fft.irfft(np.fft.rfft(x,L)*ear(np.fft.rfftfreq(L,1/R)),L); e=np.cumsum(np.r_[0,(y**2).mean(0)]); return 10*np.log10((e[n:]-e[:-n]).max()/n)
def finish(n, x):
    if n in PLACED: x = np.repeat(x.mean(0, keepdims=True), 2, 0)
    L = x.shape[1] + R; f = np.fft.rfftfreq(L, 1 / R); x = np.fft.irfft(np.fft.rfft(x, L) * f ** 2 / (f ** 2 + 45 ** 2) / np.sqrt(1 + (f / 6500) ** 4), L)  # no rumble, no hiss
    x *= min(10 ** ((LEVEL[n] - loud(x)) / 20), .8 / np.abs(x).max()); m = np.abs(x).max(0) > .0006; x = x[:, :np.nonzero(m)[0][-1] + 1]
    a = int(.002 * R); x[:, :a] *= np.linspace(0, 1, a); k = min(int(.12 * R), x.shape[1] // 3); x[:, -k:] *= np.linspace(1, 0, k) ** 2; return x
def make(n):
    x = finish(n, globals()[n]()); ch = 1 if n in PLACED else 2; pcm = (x[:ch].T * 32767).astype('<i2').tobytes(); raw = ['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(R), '-ac', str(ch), '-i', '-']
    subprocess.run(raw + ['-map_metadata', '-1', '-fflags', '+bitexact', '-flags:a', '+bitexact', '-c:a', 'libvorbis', '-q:a', '4', f'assets/clubtopia/sounds/{n}.ogg'], input=pcm, check=True)
    if len(sys.argv) > 1: os.makedirs(sys.argv[1], exist_ok=True); subprocess.run(raw + [f'{sys.argv[1]}/{n}.wav'], input=pcm, check=True)
    p = (np.abs(np.fft.rfft(x)) ** 2).sum(0); f = np.fft.rfftfreq(x.shape[1], 1 / R); p /= p.sum(); s = lambda a, b: p[(f >= a) & (f < b)].sum()
    return f'{n:11}{x.shape[1] / R:5.2f}s  peak {np.abs(x).max():.2f}  ear {loud(x):6.1f} (wanted {LEVEL[n]})  under 250 Hz {s(0, 250):.2f}  250-2000 {s(250, 2000):.2f}  over 2000 {s(2000, 2e4):.3f}'
def main():
    os.makedirs('assets/clubtopia/sounds', exist_ok=True)
    with ProcessPoolExecutor(6) as jobs: print(*jobs.map(make, LEVEL), sep='\n')
    json.dump({n: {'sounds': [f'clubtopia:{n}']} for n in LEVEL}, open('assets/clubtopia/sounds.json', 'w'), indent=2)
if __name__ == '__main__': main()
