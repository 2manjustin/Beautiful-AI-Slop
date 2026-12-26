"""own sounds and music of Episode 16, all synthesised (no licence needed) -> assets/sfx_own/NAME.wav"""
import os, sys, numpy as np
sys.dont_write_bytecode = True; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, H + "/lib"]
import sounds11 as B, sound_kit as K
from sounds11 import buf, st, nz
from sound_kit import _t, _rng, filt, noise, modes, fades, put, hz, saw, reverb, chirp, TAU, SR
from sounds14 import pad, bell
R = _rng("ep16")
def snip(a=1., f=1.):      # two blades slide, then lock
    y = buf(.34); t = _t(.09); put(y, st(filt(noise(R, len(t)), ("bp", 5200 * f, 1.2)) * (t / .09) ** 1.5 * 1.1), 0); put(y, st(modes([(2350 * f, .05, 1), (3900 * f, .04, .9), (6100 * f, .025, .7), (1150 * f, .03, .5)], .22, R) * 1.6), .088); put(y, st(nz(.03, .005, ("hp", 3000)) * 2), .088); return y * a
def big_snip(): y = buf(.7); put(y, snip(1.2, .62), 0); put(y, st(chirp(90 + 160 * np.exp(-_t(.2) / .02)) * np.exp(-_t(.2) / .05)), .088); return reverb(y, .14, .6)
def snip_frenzy():
    y = buf(3.); s = 0.
    while s < 2.6: put(y, snip(R.uniform(.6, 1.1), R.uniform(1.05, 1.35)), s); s += R.uniform(.105, .15)
    return y
def bus_horn():
    y = buf(1.2)
    for s, d in ((0, .26), (.36, .55)): t = _t(d); x = sum(saw(np.full(len(t), f)) for f in (311., 392., 466.)); put(y, st(fades(filt(np.tanh(x * .8), ("bp", 900, .5)), .012, .05)), s)
    return reverb(y, .2, .9)
def spy_bass():      # sneaking: plucked bass on tiptoe with finger clicks
    q = 60 / 112 / 2; y = buf(11.); L = [40, None, 43, None, 45, 46, 45, 43, 40, None, 38, None, 39, 40, None, None]
    for i in range(int(10.4 / q)):
        m = L[i % 16]; s = i * q
        if m: t = _t(.42); f = hz(m); x = (np.sin(TAU * f * t) + .55 * np.sin(TAU * 2 * f * t) * np.exp(-t * 7) + .25 * np.sin(TAU * 3 * f * t) * np.exp(-t * 14)) * np.exp(-t * 6); put(y, st(fades(x, .004, .05)) * 1.3, s)
        if i % 4 == 2: put(y, st(nz(.05, .008, ("bp", 2400, 2.)) * 1.2), s)
        put(y, st(nz(.03, .006, ("hp", 8000)) * (.22 if i % 2 else .12)), s)
        if i % 16 == 12: put(y, st(sum(np.sin(TAU * hz(n) * _t(.5)) for n in (64, 70, 75)) * np.exp(-_t(.5) * 7) * .16), s)
    return reverb(y, .12, .7)
def hoodie_zip():
    d = .34; y = buf(.5); s = 0.
    while s < d: put(y, st(nz(.012, .003, ("bp", 1800 + 3800 * s / d, 1.6)) * (1 + s / d)), s); s += .0085 - .004 * s / d
    t = _t(d); return y + np.pad(st(filt(noise(R, len(t)), ("bp", 3600, .8)) * (t / d) * .35), ((0, len(y) - len(t)), (0, 0)))
def coach_whistle():      # pea whistle, one sharp blow
    t = _t(.62); tr = .5 + .5 * np.sin(TAU * 38 * t); f = 2750 + 130 * tr; x = np.sin(np.cumsum(TAU * f / SR)) * (.45 + .55 * tr) + filt(noise(R, len(t)), ("bp", 2900, 3.)) * .5; return reverb(st(fades(x, .012, .06)), .16, .7)
def door_bang(): y = buf(1.2); t = _t(.5); put(y, st(chirp(48 + 150 * np.exp(-t / .025)) * np.exp(-t / .12) * 1.8), 0); put(y, st(modes([(180, .10, 1), (290, .08, .8), (640, .05, .6), (1220, .03, .5)], .5, R) * 1.2), 0); put(y, st(nz(.12, .02, ("lp", 2600)) * 2), 0); put(y, st(modes([(880, .06, .6), (1730, .05, .5)], .3, R) * .5), .13); return reverb(y, .28, 1.1)
def scanner_beep(): y = buf(.32); t = _t(.15); put(y, st(fades(np.sin(TAU * 2020 * t) + .35 * np.sin(TAU * 4040 * t) + .15 * np.sin(TAU * 6060 * t), .002, .006)), 0); return y
def awkward_strings():      # high tremolo cluster that never resolves
    y = buf(9.5); t = _t(9.2); tr = .72 + .28 * np.sin(TAU * 9.5 * t)
    for m, a in ((76, .5), (77, .45), (83, .22)): f = hz(m) * (1 + .003 * np.sin(TAU * 5.2 * t + m)); y[:len(t)] += st(filt(saw(f), ("lp", 3200)) * tr * a * np.minimum(1, t / .8) * np.minimum(1, (9.2 - t) / .4))
    for i in range(9): put(y, st(np.sin(TAU * hz(40) * _t(.5)) * np.exp(-_t(.5) * 6) * .8), .3 + i * 1.0)
    return reverb(y, .25, 1.5)
def heart_thump():
    y = buf(3.2)
    for i in range(4):
        for d, a in ((0, 1.), (.17, .7)): t = _t(.22); put(y, st(chirp(46 + 50 * np.exp(-t / .02)) * np.exp(-t / .06) * a * 1.6), i * .72 + d)
    return y
def one_gulp(): t = _t(.24); y = buf(.4); put(y, st(fades(chirp(np.linspace(150, 390, len(t)) * (1 + .5 * (t / .24) ** 4)) * np.sin(np.pi * t / .24), .01, .03) * 1.3), 0); put(y, st(nz(.05, .012, ("lp", 800)) * 1.3), .20); return y
def warm_chord():
    y = buf(5.4); put(y, pad((48, 55, 60, 64, 67), 5., 1700, .002, .12), 0)
    for i, m in enumerate((72, 76, 79, 84, 88)): put(y, bell(m, 1.8, 2.6, .3), .04 + i * .075)
    return reverb(y, .25, 1.6)
def book_smack(): y = buf(.6); put(y, st(nz(.09, .016, ("bp", 1500, .5)) * 3), 0); put(y, st(nz(.03, .004, ("hp", 3500)) * 2), 0); t = _t(.2); put(y, st(chirp(80 + 170 * np.exp(-t / .02)) * np.exp(-t / .05) * 1.5), 0); [put(y, st(nz(.04, .010, ("hp", 2500)) * .4), .10 + .05 * i) for i in range(5)]; return reverb(y, .14, .6)
def crowd_gasp():      # many quick breaths in, not quite together
    y = buf(.95)
    for i in range(11): d = R.uniform(.34, .52); t = _t(d); a, b = R.uniform(700, 1300), R.uniform(2200, 3400); x = filt(noise(R, len(t)), ("bp", a, 1.6)) + .6 * filt(noise(R, len(t)), ("bp", b, 1.8)); x *= np.sin(np.pi * np.minimum(1, t / d) ** .55) ** 1.4; p = R.uniform(.2, .8); put(y, np.stack([x * (1 - p), x * p], 1), R.uniform(0, .13))
    return reverb(y, .25, 1.)
if __name__ == "__main__":
    for n in "big_snip snip_frenzy bus_horn spy_bass hoodie_zip coach_whistle door_bang scanner_beep awkward_strings heart_thump one_gulp warm_chord book_smack crowd_gasp".split(): y = globals()[n](); y = y / max(1e-6, np.abs(y).max()) * .9; K.save(f"{B.O}/{n}.wav", y); print(n, round(len(y) / SR, 2), round(20 * np.log10(np.sqrt((y ** 2).mean())), 1))
