"""own sounds and music of Episode 13, all synthesised (no licence needed) -> assets/sfx_own/NAME.wav"""
import os, sys, numpy as np
sys.dont_write_bytecode = True; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, H + "/lib"]
import sounds11 as B, sounds12 as C, sound_kit as K
from sounds11 import buf, st, nz, tone, tray_clang
from sound_kit import _t, _n, _rng, filt, noise, modes, fades, put, hz, saw, reverb, chirp, TAU, SR
R = _rng("ep13"); PENTA = (0, 2, 4, 7, 9)


def gong():      # big bronze gong: a soft strike, then the shimmer blooms
    d = 3.2; t = _t(d); y = np.zeros(len(t))
    for f, a, tau, rise in ((82, 1., 1.6, .004), (131, .8, 1.4, .01), (197, .7, 1.2, .03), (268, .6, 1.1, .06), (391, .5, .9, .12), (563, .42, .8, .18), (811, .34, .7, .24), (1240, .24, .55, .28), (1873, .16, .45, .3)):
        for k in (1, 1.007): y += a * .5 * np.sin(TAU * f * k * t + R.uniform(0, 6)) * np.minimum(1, t / rise) * np.exp(-t / tau)
    out = buf(d); put(out, st(fades(y, .002, .3)), 0); put(out, st(nz(.12, .025, ("lp", 900)) * 1.6), 0); return reverb(out, .22, 2.2)


def freezer_creak():      # heavy door: latch, a groaning hinge in stick and slip, cold air
    d = 1.5; y = buf(d); t = _t(1.1); n = len(t); f = 62 + 46 * t / 1.1 + 14 * K.slow(R, n, 7)
    x = np.tanh(3 * saw(f)) * (.5 + .5 * K.slow(R, n, 22, 0, 1)); x = filt(x, ("bp", 620, 1.6)) + .6 * filt(x, ("bp", 1480, 3.)); put(y, st(fades(x * np.minimum(1, t / .1), .01, .15)), .12)
    put(y, latch_clack() * .5, 0); q = _t(1.2); put(y, st(filt(noise(R, len(q)), ("bp", 1900, .5)) * np.minimum(1, q / .5) * np.exp(-np.maximum(0, q - .5) / .3) * .35), .25); return reverb(y, .18, 1.2)


def latch_clack():
    y = buf(.55); put(y, st(modes([(230, .05, 1.3), (610, .04, 1), (1480, .03, .7), (2700, .015, .5)], .3, R)), 0); put(y, st(nz(.04, .006, ("bp", 2000, .6)) * 1.3), 0)
    put(y, st(modes([(150, .09, 1.6), (380, .06, 1), (960, .03, .6)], .35, R)), .13); put(y, st(nz(.05, .01, ("lp", 1400)) * 1.4), .13); return reverb(y, .12, .7)


def laptop_beep():
    y = buf(.5)
    for t in (0, .14): put(y, st(tone(1046, .10, .4, .25)), t)
    return y


def drumhit(m, v, d=.5): t = _t(d); return (chirp(hz(m) * (1 + .5 * np.exp(-t / .02))) * np.exp(-t / .16) * 1.4 + filt(noise(R, len(t)), ("lp", 1300)) * np.exp(-t / .02) * 1.2) * v


def cymbal(v, d=.3): t = _t(d); return filt(noise(R, len(t)) * np.exp(-t / (d * .3)) + .5 * sum(np.sign(np.sin(TAU * f * t)) for f in (3170, 4230, 5410)) * np.exp(-t / (d * .22)), ("hp", 2600)) * .55 * v


def lion_drum(d=6.0, bpm=152):      # lion dance: big drum, rim clicks and clashing cymbals
    b = 60 / bpm; y = buf(d + .6); pat = (1, 0, .6, .7, 1, 0, .8, 0, 1, .6, .7, .6, 1, 0, 1, 0); k = 0
    while k * b / 4 < d:
        t = k * b / 4; s = k % 16
        if pat[s]: put(y, st(drumhit(38 if s % 4 == 0 else 43, pat[s])), t)
        if s % 4 == 2: put(y, st(modes([(1900, .012, 1), (980, .015, .8)], .08, R) * .5), t)
        if s % 4 == 0 or s in (6, 14): put(y, st(cymbal(1. if s % 8 == 0 else .6)), t)
        k += 1
    return reverb(y, .14, .9)


def tiptoe(d=1.3):      # sneaking pizzicato, one low note per step
    y = buf(d + .4)
    for i, m in enumerate((48, 51, 54, 57)): put(y, st(K.pluck(m, .35, 1.)), i * .27); put(y, st(K.pluck(m + 12, .25, .5)), i * .27 + .012)
    return reverb(y, .10, .5)


def envelope_rustle():
    y = buf(.6); s = 0.
    while s < .45: put(y, st(nz(.05, .010, ("bp", R.uniform(2400, 7000), .7)) * R.uniform(.2, 1.) * np.sin(np.pi * min(1, s / .45 + .1))), s); s += R.uniform(.008, .035)
    return y


def plates_clatter():
    y = buf(1.0)
    for t, a in ((0, 1.), (.09, .6), (.21, .8), (.30, .5), (.42, .35)): f = R.uniform(1500, 2300); put(y, st(modes([(f, .07, 1), (f * 1.9, .05, .7), (f * 3.1, .03, .5), (420, .02, .5)], .3, R) * a), t)
    return reverb(y, .12, .6)


def keyboard(d=3.6):      # fast typing: every key a click down and a softer one up
    y = buf(d); s = .02
    while s < d - .15:
        g = R.uniform(.6, 1.); put(y, st(modes([(R.uniform(1500, 2400), .007, 1), (R.uniform(3300, 4800), .004, .7), (R.uniform(220, 320), .014, .9)], .06, R) * g), s)
        put(y, st(nz(.02, .003, ("hp", 2600)) * .4 * g), s + .055); s += R.uniform(.07, .125) + (.12 if R.random() < .08 else 0)
    return y


def gasp():      # sharp breath in: air through the mouth, rising
    d = .55; t = _t(d); e = np.minimum(1, t / .30) ** 1.6 * np.minimum(1, (d - t) / .06); w = noise(R, len(t)); u = t / d
    return st(fades((filt(w, ("bp", 1100, 1.4)) * (1 - .5 * u) + filt(w, ("bp", 2300, 1.6)) * (.4 + .6 * u) + .25 * filt(w, ("hp", 4500))) * e, .01, .03))


def tray_crash():      # metal tray, plates and a wet thump
    y = buf(1.9); put(y, tray_clang(), 0)
    for i in range(16): t = .02 + R.exponential(.16); f = R.uniform(1700, 5200); t < 1.2 and put(y, st(modes([(f, .05, 1), (f * 1.7, .03, .7), (f * 2.6, .02, .4)], .25, R) * R.uniform(.25, .8)), t)
    put(y, st(nz(.25, .05, ("lp", 700)) * 2.2), .01); return reverb(y, .14, .8)


def bass_drop():      # slow motion: the floor falls away
    d = 1.6; t = _t(d); f = 28 + 120 * np.exp(-t / .38); return st(fades(np.tanh(2.2 * chirp(f)) * np.minimum(1, t / .02) * np.exp(-np.maximum(0, t - .5) / .45), .005, .2))


def ice_thud():      # heavy frozen block caught against the body
    y = buf(.8); t = _t(.5); put(y, st(fades(chirp(58 + 110 * np.exp(-t / .025)) * np.exp(-t / .11) * 1.8, .001, .12)), 0); put(y, st(nz(.12, .018, ("lp", 1200)) * 2.), 0)
    for i in range(7): put(y, st(modes([(R.uniform(2200, 6000), .014, 1)], .06, R) * R.uniform(.2, .5)), .02 + i * .03)
    return reverb(y, .10, .5)


def tape_rip():
    d = .55; t = _t(d); f = 900 + 1900 * t / d; x = filt(noise(R, len(t)), ("bp", 2700, .6)) * (.35 + .65 * (saw(np.linspace(85, 160, len(t))) > .1)) + .35 * filt(saw(f) * noise(R, len(t)), ("hp", 1500))
    y = buf(d + .15); put(y, st(fades(x * (.5 + .7 * t / d), .003, .01)), 0); put(y, st(nz(.03, .004, ("bp", 3000, .5)) * 2.), d - .01); return y


def zheng(m, d, v=1., bend=0.):      # plucked steel string, bright, with a slide into the note
    t = _t(d); f = hz(m) * 2 ** (-bend / 12 * np.exp(-t / .05)) * (1 + .004 * np.sin(TAU * 5.5 * t) * np.minimum(1, t / .3)); p = TAU * np.cumsum(f) / SR
    y = sum(np.sin(p * k * (1 + .0004 * k * k)) * np.exp(-t * (2.0 + 1.3 * k)) / k ** .9 for k in range(1, 11)); return fades(y * .32 * v + .15 * v * filt(noise(R, len(t)) * np.exp(-t / .006), ("hp", 2000)), .001, .04)


def trap_guzheng(d=6.0, bpm=150):      # D pentatonic riff over trap drums
    b = 60 / bpm; y = buf(d + .8); riff = (0, 3, 4, 5, 4, 3, 2, 3, 0, 2, 3, 5, 7, 5, 4, 3); note = lambda i, o=62: o + PENTA[i % 5] + 12 * (i // 5); k = 0
    while k * b / 4 < d:
        t = k * b / 4; s = k % 16
        if k % 2 == 0: put(y, st(zheng(note(riff[k // 2 % 16]), .7, .9 if s % 4 == 0 else .7, 2. if s in (0, 8) else 0)), t)
        if s in (0, 6, 10): put(y, st(K.kick(1.15, False, R)), t); u = _t(b * .9); f = hz((38, 35, 31, 33)[k // 16 % 4]); put(y, st(fades(np.tanh(2 * np.sin(TAU * np.cumsum(f * (1 + .8 * np.exp(-u / .03))) / SR)) * np.exp(-u * 3) * .75, .003, .03)), t)
        if s == 8: put(y, st(K.snare(1.1, "soft", R)), t); put(y, st(nz(.12, .03, ("bp", 1700, .6)) * 1.3), t)
        put(y, st(K.hat(.42 if s % 2 == 0 else .25, .03, R)), t)
        if s in (13, 14, 15): put(y, st(K.hat(.28, .02, R)), t + b / 8)
        k += 1
    return y


def guzheng_chord(d=8.0):      # calm glissando chords after closing time
    y = buf(d + 1.5)
    for i, o in enumerate((50, 47, 43, 50)):
        for j in range(8): t = i * 2.0 + j * .055 * (1 + .06 * j); t < d and put(y, st(zheng((62 if i % 2 == 0 else 59) + (PENTA if i % 2 == 0 else (0, 3, 5, 7, 10))[j % 5] + 12 * (j // 5), 1.9, .55 + .05 * j, .5)), t)
        put(y, st(K.strings((o, o + 7, o + 12), 2.1, .4, R, attack=.35)), i * 2.0)
    return reverb(y, .24, 1.8)


ALL = (gong, freezer_creak, latch_clack, laptop_beep, lion_drum, tiptoe, envelope_rustle, plates_clatter, keyboard, gasp, tray_crash, bass_drop, ice_thud, tape_rip, trap_guzheng, guzheng_chord)
if __name__ == "__main__": C.save(ALL)
