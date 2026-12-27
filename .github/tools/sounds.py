#!/usr/bin/env python3
"""Makes Clubtopia's own sounds: soft science fiction, everything synthesized here. Needs numpy and ffmpeg. Run from the pack root.

    python3 .github/tools/sounds.py [folder for wav files]

All tones come from one scale (E major pentatonic), so sounds that play together fit. Filter sweeps, hologram chirps,
hums and portals; soft starts and low tones, because the owner found bright, loud ones painful. Writes assets/clubtopia/sounds/*.ogg (mono: only mono
sounds have a direction in the game) and assets/clubtopia/sounds.json. The names are used by Sounds.java in TopiaCore.
"""
import json, os, subprocess, sys, zlib
import numpy as np
R = 44100; TAU = 2 * np.pi
NOTE = {n: i for i, n in enumerate(('C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B'))}
def hz(n): return 440 * 2 ** ((NOTE[n[:-1]] + 12 * (int(n[-1]) + 1) - 69) / 12)
def t(d): return np.arange(int(R * d)) / R
def rng(name): return np.random.default_rng(zlib.crc32(name.encode()))
def env(d, a=.003, k=6., hold=0.):
    """Up in a seconds, down so that e^-k is left at the end, then a short clean fade."""
    x = t(d); e = np.minimum(1, x / a) * np.exp(-k * np.maximum(0, x - a - hold) / d); f = min(len(x), int(.02 * R)); e[-f:] *= np.linspace(1, 0, f); return e
def glide(f0, f1, d, k=5.): return f1 + (f0 - f1) * np.exp(-k * t(d) / d)
def phase(f, d): return TAU * np.cumsum(np.broadcast_to(f, t(d).shape)) / R
def air(name, d, f, q=1.2):
    """Noise through a band whose middle follows f: rushing air."""
    x = rng(name).standard_normal(len(t(d))); g = np.tan(np.pi * np.minimum(np.broadcast_to(f, x.shape), 9000) / R); k = 1 / q; o = np.zeros_like(x); a = b = 0.
    for i in range(len(x)): v = (x[i] - (g[i] + k) * a - b) / (1 + g[i] * (g[i] + k)); m = a + g[i] * v; a = m + g[i] * v; l = b + g[i] * m; b = l + g[i] * m; o[i] = m
    return o / (np.abs(o).max() + 1e-9)
def at(*parts):
    n = max(int(s * R) + len(x) for s, x in parts); o = np.zeros(n)
    for s, x in parts: i = int(s * R); o[i:i + len(x)] += x
    return o
def space(x, size=.5, wet=.22, echo=0.):
    """A room of size seconds, darker towards the end, and one soft echo if wanted."""
    n = int(size * R); ir = rng('room').standard_normal(n) * np.exp(-6.5 * np.arange(n) / n); ir[:int(.008 * R)] = 0; ir = np.convolve(ir, np.ones(6) / 6, 'same'); ir /= np.sqrt((ir ** 2).sum())
    if echo: x = at((0, x), (echo, .28 * x), (2 * echo, .09 * x))
    m = len(x) + n; w = np.fft.irfft(np.fft.rfft(x, 2 * m) * np.fft.rfft(ir, 2 * m), 2 * m)[:m]; o = np.zeros(m); o[:len(x)] = x; return o + wet * w
# --- Science fiction parts ---
def synth(f, d, cut, res=1.2, parts=30, **e):
    """A soft saw through a filter that rings at cut (number or curve): the sweep is what makes it sound like a machine."""
    e.setdefault('a', .012); o = 0
    for m, v in ((.996, .5), (1.004, .5)):
        p = phase(f * m, d); fr = np.broadcast_to(f, p.shape) * m
        for n in range(1, parts + 1): r = n * fr / cut; o = o + v * np.sin(n * p) / n * (1 / (1 + r ** 4) + res * np.exp(-((r - 1) / .22) ** 2)) * (n * fr < 9000)
    return o * env(d, **e)
def chirp(f0, f1, d, wob=0., idx=.8, k=3., bend=4., a=.01):
    """A hologram blip: a sine that slides, with a little metal in it."""
    p = phase(glide(f0, f1, d, bend) * (1 + wob * np.sin(TAU * 28 * t(d))), d); return np.sin(p + idx * np.exp(-5 * t(d) / d) * np.sin(1.5 * p)) * env(d, a=a, k=k)
def data(name, n, step, lo=300, hi=800, v=.4):
    """A computer thinking: n short blips on random steps of the scale."""
    s = [hz(a + str(o)) for o in (4, 5) for a in ('E', 'F#', 'G#', 'B')]; s = [x for x in s if lo <= x <= hi]; g = rng(name); return at(*((i * step, v * (.6 + .4 * g.random()) * chirp(x * 1.2, x, step * 1.5, idx=.5, k=4, a=.006)) for i, x in enumerate(g.choice(s, n))))
def hum(f, d, rate=7., k=2., a=.05): return np.sin(phase(f, d) + 1.3 * np.sin(phase(f * .5, d))) * (1 - .35 * np.sin(phase(rate, d)) ** 2) * env(d, a=a, k=k)
def flange(x, slow=.9, deep=.004, v=.6):
    """Mixed with itself a moving moment later: the hollow whoosh of a jet or a portal."""
    n = np.arange(len(x)); back = n - R * (.0008 + deep * (.5 + .5 * np.cos(TAU * slow * n / R))); return x + v * np.interp(back, n, x, left=0)
def swell(d, top=.6): x = t(d) / d; return np.where(x < top, np.sin(np.pi / 2 * x / top) ** 2, np.cos(np.pi / 2 * (x - top) / (1 - top)) ** 2)
def thump(f0=130, f1=48, d=.16, v=.8): return v * np.sin(phase(glide(f0, f1, d, 5), d)) * env(d, a=.006, k=5)

# --- The sounds: name -> samples. Tones stay under about 900 Hz; above that they hurt. ---
def ui_hover(): return space(chirp(420, 560, .06, idx=.4), .1, .12)
def ui_click(): return space(at((0, chirp(760, 380, .07, idx=1.2)), (.035, .5 * chirp(494, 660, .06, idx=.4))), .16, .16)
def ui_open(): return space(at((0, synth(hz('E3'), .34, glide(260, 2100, .34, 3), 1.6, a=.05, k=3)), (.06, .5 * data('open', 5, .045))), .35, .24)
def ui_deny(): return space(at((0, synth(hz('E3'), .11, 700, .8, k=2)), (.13, synth(glide(hz('C#3'), hz('B2'), .2, 3), .2, glide(700, 260, .2), .8, k=3))), .18, .12)
def ui_success(): return space(at((0, .8 * synth(hz('E3'), .6, glide(350, 1900, .6, 5), 1.4, a=.03, k=4)), *((.08 * i, .55 * chirp(hz(n) * .8, hz(n), .22, idx=.6)) for i, n in enumerate(('E4', 'B4', 'E5')))), .6, .28, .15)
def equip(): return space(at((0, .8 * synth(glide(90, 210, .16, 3), .16, glide(500, 1500, .16), 1.5, k=2)), (.15, thump(170, 70, .08, .6)), (.16, .6 * chirp(400, 494, .14, idx=1))), .3, .2)
def message(): return space(at((0, .8 * chirp(330, 494, .14, .02)), (.13, .9 * chirp(494, 660, .22, .02))), .5, .3, .17)
def coins(): return space(at((0, data('coins', 6, .04, 480, 800, .6)), (.24, .8 * chirp(494, 660, .25, idx=.8))), .35, .22)
def notice(): return space(at((0, .8 * flange(synth(hz('E3'), 1.1, glide(260, 1700, 1.1, 2.5), 1.6, a=.15, k=3))), (.18, .5 * chirp(hz('F#4') * .8, hz('F#4'), .3, .015)), (.38, .55 * chirp(hz('B4') * .8, hz('B4'), .5, .015))), .9, .3, .2)
def teleport():
    d = 1.15; x = t(d) / d; up = 180 + 1500 * x ** 2
    return space(at((0, .55 * flange(air('tele', d, up, 2.2), 1.4, .005) * swell(d, .75)), (0, .5 * flange(synth(60 + 105 * x ** 2, d, up * 1.2, 2, a=.2, k=.3)) * swell(d, .75)), (1.0, thump(140, 40, .3, .9)), (1.02, .35 * chirp(660, 330, .5, .03))), .9, .3)
def closed(): d = .75; return space(at((0, synth(glide(165, 52, d, 2.5), d, glide(1500, 160, d, 3), 1.6, k=2)), (.6, thump(90, 40, .18, .7))), .4, .2)
def count(): return space(chirp(350, 330, .13, idx=1.1, k=3), .25, .2)
def count_last(): return space(at((0, chirp(520, 494, .17, idx=1.3, k=3)), (0, thump(120, 60, .12, .5))), .3, .22)
def go(): return space(at((0, flange(synth(hz('E3'), .8, glide(2600, 350, .8, 3.5), 1.8, a=.015, k=3.5))), (0, .5 * synth(hz('B3'), .7, glide(2200, 400, .7), 1.2, a=.015, k=4)), (0, thump(150, 41, .3, .9))), .8, .28)
def turn(): return space(at((0, .7 * chirp(330, 415, .1)), (.11, .8 * chirp(415, 494, .2, .015))), .4, .24)
def mark_x(): return space(at((0, chirp(900, 247, .15, idx=1.8, bend=5)), (0, thump(180, 80, .07, .4))), .25, .2)
def mark_o(): return space(chirp(190, 330, .2, .02, .9), .25, .2)
def draw(): return space(at((0, .8 * synth(hz('F#3'), .28, 900, 1, k=3)), (.24, .8 * synth(hz('F#3'), .4, glide(900, 300, .4), 1, k=3))), .5, .25)
def win():
    run = [(.11 * i, .55 * synth(hz(n), .3, glide(1900, 700, .3), 1.2, 12, k=3)) for i, n in enumerate(('E3', 'G#3', 'B3', 'E4'))]
    big = sum(synth(hz(n), 1.8, glide(500, 2300, 1.8, 6) * np.exp(-1.1 * t(1.8)), 1.3, 16, a=.02, k=3.2) for n in ('E3', 'B3', 'E4', 'G#4')) / 2.4
    return space(at(*run, (.46, flange(big, .5)), (.46, thump(140, 41, .4, .9)), (.7, .35 * data('win', 9, .075, 480, 900, .6))), 1.3, .3, .2)
def lose(): return space(at(*((.2 * i, .8 * synth(hz(n), .34, 750 - 130 * i, 1.1, 14, k=3)) for i, n in enumerate(('E4', 'C#4', 'B3'))), (.6, synth(glide(hz('B2'), hz('E2') * .97, .9, 3), .9, glide(700, 150, .9, 3), 1.6, k=3))), .7, .25)
def laser(): d = .2; return space(at((0, np.sin(phase(glide(1500, 170, d, 5), d) + 1.6 * np.sin(phase(glide(750, 255, d, 5), d))) * env(d, a=.004, k=4)), (0, thump(160, 70, .08, .5))), .25, .16)
def laser_hit(): return space(chirp(620, 780, .07, idx=1.6, k=3, a=.005), .12, .12)
def laser_hurt(): d = .24; return space(at((0, synth(glide(260, 80, d), d, glide(1500, 300, d), 1.5, a=.005, k=4) * (1 - .6 * (np.sin(phase(38., d)) > 0))), (0, thump(150, 55, .12, .7))), .2, .14)
def blade(): d = .3; h = np.sin(np.pi * t(d) / d); return space(at((0, .8 * flange(synth(95 + 60 * h, d, 350 + 1300 * h, 1.8, a=.03, k=1) * h, 3.)), (.05, .3 * air('blade', .22, 1300, 1.5) * swell(.22, .4))), .25, .16)
def base_hit(): return space(at((0, thump(170, 60, .16, .9)), (0, .6 * synth(hz('E2'), .35, glide(1500, 250, .35), 1.7, a=.005, k=4)), (.02, .4 * chirp(440, 233, .3, .05, 2.))), .35, .22)
def base_down(): d = 1.6; return space(at((0, .8 * flange(synth(glide(210, 34, d, 3), d, glide(2000, 130, d, 3), 1.8, a=.008, k=2.5))), (0, .6 * air('down', d, glide(1300, 110, d, 4), .9) * env(d, a=.008, k=4)), (0, thump(120, 32, .6, 1.1)), (.3, .35 * hum(82, 1.2, 11.))), 1.2, .3)
def takedown(): return space(at((0, thump(150, 60, .12, .6)), (0, .7 * chirp(330, 415, .1)), (.09, .8 * chirp(415, 660, .28, .02))), .4, .24)
def headshot(): return space(at((0, thump(170, 50, .18, .9)), (0, .7 * chirp(1000, 330, .12, idx=2)), (.1, .7 * chirp(415, 494, .1)), (.19, .85 * chirp(494, 740, .35, .025))), .5, .26)

NAMES = '''ui_hover ui_click ui_open ui_deny ui_success equip message coins notice teleport closed count count_last go turn mark_x mark_o draw win lose
           laser laser_hit laser_hurt blade base_hit base_down takedown headshot'''.split()
# Every sound is made equally loud to an ear, not to a meter: LEVEL is the loudest 50 ms in dB after the ear's own curve
# (A-weighting). It leaves room, so nothing is squeezed. How loud each one plays is decided in Sounds.java.
LEVEL = -24; TOP = .6
def ear(f): f2 = np.maximum(f, 1.) ** 2; a = 12194. ** 2 * f2 ** 2 / ((f2 + 20.6 ** 2) * np.sqrt((f2 + 107.7 ** 2) * (f2 + 737.9 ** 2)) * (f2 + 12194. ** 2)); return a * 1.2589
def loudness(x):
    n = int(.05 * R); y = np.fft.irfft(np.fft.rfft(x, len(x) + R) * ear(np.fft.rfftfreq(len(x) + R, 1 / R)), len(x) + R); e = np.cumsum(np.r_[0, y ** 2]); return 10 * np.log10((e[n:] - e[:-n]).max() / n)
def finish(name, x):
    n = len(x) + R // 4; fr = np.fft.rfftfreq(n, 1 / R); x = np.fft.irfft(np.fft.rfft(x, n) * (1 / np.sqrt(1 + (fr / 3000) ** 4)) * (fr ** 2 / (fr ** 2 + 40 ** 2)), n)  # no hiss, no rumble
    x *= min(10 ** ((LEVEL - loudness(x)) / 20), TOP / np.abs(x).max())
    loud = np.abs(x) > .0004; x = x[:np.nonzero(loud)[0][-1] + 1]; a = int(.003 * R); x[:a] *= np.linspace(0, 1, a); f = min(len(x), int(.03 * R)); x[-f:] *= np.linspace(1, 0, f); return x
def main():
    folder = 'assets/clubtopia/sounds'; os.makedirs(folder, exist_ok=True); wav = sys.argv[1] if len(sys.argv) > 1 else None
    for n in NAMES:
        x = finish(n, globals()[n]()); pcm = (x * 32767).astype('<i2').tobytes(); raw = ['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(R), '-ac', '1', '-i', '-']
        subprocess.run(raw + ['-map_metadata', '-1', '-fflags', '+bitexact', '-flags:a', '+bitexact', '-c:a', 'libvorbis', '-q:a', '4', f'{folder}/{n}.ogg'], input=pcm, check=True)
        if wav: os.makedirs(wav, exist_ok=True); subprocess.run(raw + [f'{wav}/{n}.wav'], input=pcm, check=True)
    json.dump({n: {'sounds': [f'clubtopia:{n}']} for n in NAMES}, open('assets/clubtopia/sounds.json', 'w'), indent=2)
if __name__ == '__main__': main()
