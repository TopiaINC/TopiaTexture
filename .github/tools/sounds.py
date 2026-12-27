#!/usr/bin/env python3
"""Makes Clubtopia's own sounds: soft science fiction, everything synthesized here. Needs numpy and ffmpeg. Run from the pack root.

    python3 .github/tools/sounds.py [folder for wav files]

All tones come from one scale (E major pentatonic), so sounds that play together fit. Glass bells for good news, a warm
low synth for no, rushing air for travel, short zaps for LaserTag. Writes assets/clubtopia/sounds/*.ogg (mono: only mono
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
def tone(f, d, idx=0., ratio=2., **e): p = phase(f, d); return np.sin(p + idx * env(d, .001, 9) * np.sin(ratio * p)) * env(d, **e)
def bell(n, d, v=1., k=7.):
    """A glass bell: a clean tone, a quick bright attack and a faint partner that beats slowly against it."""
    f = hz(n) if isinstance(n, str) else n; return v * (.75 * tone(f, d, 1.6, 3.01, k=k) + .3 * tone(f * 1.003, d, .6, 2, k=k * .8) + .16 * tone(f * 2.005, d, 0, k=k * 2.2))
def saw(f, d, cut, parts=24, **e):
    """A soft saw: overtones up to cut (number or curve, in Hz) with a round edge."""
    p = phase(f, d); fr = np.broadcast_to(f, p.shape); o = np.zeros_like(p)
    for n in range(1, parts + 1): o += np.sin(n * p) / n / (1 + (n * fr / cut) ** 4) * (n * fr < 18000)
    return o * env(d, **e) * .7
def pad(notes, d, cut, **e): return sum(saw(hz(n) * m, d, cut, 16, **e) for n in notes for m in (.997, 1.003)) / (2 * len(notes)) ** .7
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
def hit(d=.05, f0=400, f1=90, v=1.): return v * np.sin(phase(glide(f0, f1, d, 7), d)) * env(d, .001, 5)

# --- The sounds: name -> samples ---
def ui_hover(): return space(.5 * bell('B5', .07, k=5), .12, .12)
def ui_click(): return space(at((0, hit(.035, 900, 300, .5)), (.004, .7 * bell('E5', .09, k=6)), (.03, .35 * bell('B5', .08, k=6))), .18, .15)
def ui_open(): return space(at((0, .25 * air('open', .22, glide(500, 3800, .22, 2.5)) * np.sin(np.pi * t(.22) / .22)), *((.045 * i, (.5 + .1 * i) * bell(n, .22)) for i, n in enumerate(('E4', 'B4', 'E5')))), .35, .22)
def ui_deny(): return space(at((0, .8 * saw(hz('E3'), .13, 900, k=2.5)), (.11, .9 * saw(glide(hz('C#3'), hz('B2'), .22, 2), .22, 700, k=4))), .2, .12)
def ui_success(): return space(at(*((.07 * i, .7 * bell(n, .5)) for i, n in enumerate(('E5', 'G#5', 'B5', 'E6'))), (0, .22 * pad(('E4', 'B4'), .5, 1600, a=.02, k=5))), .7, .28, .14)
def equip(): return space(at((0, hit(.05, 300, 110, .7)), (0, .3 * air('equip', .09, 2600)) , (.05, .5 * bell('F#5', .16)), (.10, .5 * bell('B5', .22))), .3, .2)
def message(): return space(at((0, .75 * bell('B5', .3)), (.095, .85 * bell('E6', .45))), .6, .3, .16)
def coins(): return space(at((0, .7 * bell('B5', .12, k=5)), (.055, .8 * bell('E6', .4)), (.06, .18 * bell('G#6', .3))), .4, .2)
def notice(): return space(at((0, .3 * pad(('E3', 'B3', 'F#4'), 1.1, glide(400, 2600, 1.1, 2), a=.12, k=3)), (.10, .5 * bell('F#5', .5)), (.26, .6 * bell('B5', .8))), .9, .3, .2)
def teleport():
    d = .95; x = t(d) / d; swell = np.sin(np.pi * x ** .7) ** 1.5
    return space(at((0, .55 * air('tele', d, 250 + 4200 * np.sin(np.pi * x ** 1.3) ** 2) * swell), (0, .5 * np.sin(phase(70 + 560 * x ** 2.2, d) + 1.5 * np.sin(phase(9., d))) * swell), (.08, .16 * pad(('E4', 'B4', 'F#5'), .85, 2600, a=.3, k=2)), (.72, .5 * bell('E6', .4)), (.70, hit(.2, 160, 45, .8))), .9, .3)
def closed(): d = .55; return space(at((0, .7 * saw(glide(hz('E4'), hz('E2'), d, 3), d, glide(2600, 260, d, 4), k=2.5) * (1 - .25 * (np.sin(phase(glide(26, 9, d), d)) > 0))), (.42, hit(.12, 120, 50, .6))), .35, .18)
def count(): return space(.8 * tone(hz('E5'), .11, .8, 2, k=4), .25, .18)
def count_last(): return space(at((0, .75 * tone(hz('B5'), .15, 1.1, 2, k=4)), (0, hit(.07, 220, 70, .6))), .3, .2)
def go(): return space(at((0, .8 * pad(('E4', 'B4', 'E5', 'G#5'), .7, glide(6000, 900, .7, 3), k=4)), (0, hit(.22, 190, 42, 1.)), (0, .3 * air('go', .4, glide(6500, 900, .4)) * env(.4, k=5)), (0, .4 * bell('E6', .6))), .8, .28)
def turn(): return space(at((0, .6 * bell('G#5', .22)), (.09, .7 * bell('B5', .35))), .4, .24)
def mark_x(): return space(at((0, .8 * tone(glide(1500, hz('B4'), .12), .12, 2.2, 1.5, k=4)), (0, hit(.05, 380, 120, .6))), .25, .18)
def mark_o(): return space(at((0, .85 * tone(glide(260, hz('E4'), .16, 6), .16, 1.0, 2, k=3.5)), (.01, .35 * bell('E5', .16))), .25, .18)
def draw(): return space(at((0, .6 * bell('F#4', .3)), (.16, .6 * bell('F#4', .45))), .5, .25)
def win():
    run = [(.09 * i, .55 * bell(n, .6)) for i, n in enumerate(('E5', 'F#5', 'G#5', 'B5', 'E6'))]
    return space(at(*run, (.45, .8 * pad(('E3', 'B3', 'E4', 'G#4', 'B4'), 1.7, glide(5200, 900, 1.7, 2.5), a=.02, k=4)), (.45, hit(.3, 170, 41, .9)), (.45, .22 * air('win', .9, glide(7000, 2500, .9)) * env(.9, k=5)), (.62, .4 * bell('B6', .7)), (.78, .35 * bell('E7', .8))), 1.4, .3, .18)
def lose(): return space(at(*((.17 * i, .65 * pad((n,), .42, 1100, a=.01, k=3.5)) for i, n in enumerate(('E4', 'C#4', 'B3'))), (.5, .6 * saw(glide(hz('B2'), hz('E2'), .6, 3), .6, 500, k=4))), .7, .25)
def laser(): d = .2; return space(at((0, .8 * np.sin(phase(glide(3400, 260, d, 6), d) + 1.8 * np.sin(phase(glide(1700, 390, d, 6), d))) * env(d, .001, 5)), (0, .22 * air('laser', .06, 5200) * env(.06, .001, 5)), (0, hit(.06, 260, 80, .5))), .28, .16)
def laser_hit(): return space(at((0, .7 * bell('E6', .1, k=5)), (.03, .5 * bell('B6', .12, k=5))), .12, .1)
def laser_hurt(): d = .22; return space(at((0, hit(.1, 260, 60, .9)), (0, .5 * saw(glide(700, 120, d, 5), d, 2400, k=5) * np.sign(np.sin(phase(47., d)) + .4)), (0, .35 * air('hurt', .12, 3000) * env(.12, .001, 5))), .2, .12)
def blade(): d = .24; return space(at((0, .7 * air('blade', d, 900 + 5200 * np.sin(np.pi * t(d) / d)) * np.sin(np.pi * t(d) / d) ** 2), (.05, .4 * saw(glide(330, 170, .18), .18, 1800, k=4)), (.10, hit(.08, 240, 70, .8))), .2, .14)
def base_hit(): return space(at((0, hit(.12, 300, 70, .9)), (0, .4 * tone(hz('B3') * 1.02, .3, 3.5, 1.414, k=5)), (0, .35 * air('base', .14, 2200) * env(.14, .001, 5))), .35, .2)
def base_down(): d = 1.3; return space(at((0, .8 * saw(glide(420, 38, d, 3), d, glide(3800, 180, d, 3), k=3)), (0, .7 * air('down', d, glide(3800, 160, d, 4), .8) * env(d, .002, 5)), (0, hit(.45, 150, 32, 1.2)), (.2, .3 * tone(hz('E3') * 1.01, .8, 4, 1.414, k=5))), 1.2, .32)
def takedown(): return space(at((0, hit(.08, 260, 80, .5)), (0, .7 * bell('E5', .14)), (.07, .75 * bell('B5', .18)), (.14, .8 * bell('E6', .4))), .45, .24)
def headshot(): return space(at((0, .5 * tone(glide(4200, 1300, .08), .08, 2, 1.5, k=4)), (0, hit(.09, 320, 75, .7)), (.05, .7 * bell('B5', .14)), (.11, .8 * bell('E6', .2)), (.17, .8 * bell('G#6', .5))), .5, .26)

# How loud (peak) each one is made; the plugin turns them down further.
QUIET = {'ui_hover': .45, 'ui_click': .6, 'count': .7, 'laser_hit': .6}
NAMES = '''ui_hover ui_click ui_open ui_deny ui_success equip message coins notice teleport closed count count_last go turn mark_x mark_o draw win lose
           laser laser_hit laser_hurt blade base_hit base_down takedown headshot'''.split()
def finish(name, x):
    x = x - x.mean(); x = np.tanh(1.3 * x / np.abs(x).max()) / np.tanh(1.3)
    loud = np.abs(x) > .0015; x = x[:np.nonzero(loud)[0][-1] + 1]; f = min(len(x), int(.03 * R)); x[-f:] *= np.linspace(1, 0, f); return x * QUIET.get(name, .85)
def main():
    folder = 'assets/clubtopia/sounds'; os.makedirs(folder, exist_ok=True); wav = sys.argv[1] if len(sys.argv) > 1 else None
    for n in NAMES:
        x = finish(n, globals()[n]()); pcm = (x * 32767).astype('<i2').tobytes(); raw = ['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(R), '-ac', '1', '-i', '-']
        subprocess.run(raw + ['-map_metadata', '-1', '-fflags', '+bitexact', '-flags:a', '+bitexact', '-c:a', 'libvorbis', '-q:a', '4', f'{folder}/{n}.ogg'], input=pcm, check=True)
        if wav: os.makedirs(wav, exist_ok=True); subprocess.run(raw + [f'{wav}/{n}.wav'], input=pcm, check=True)
    json.dump({n: {'sounds': [f'clubtopia:{n}']} for n in NAMES}, open('assets/clubtopia/sounds.json', 'w'), indent=2)
if __name__ == '__main__': main()
