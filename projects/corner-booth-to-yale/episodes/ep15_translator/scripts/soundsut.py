"""own sounds and music of The Unpaid Translator, all synthesised (no licence needed) -> assets/sfx_own/NAME.wav"""
import os, sys, numpy as np
sys.dont_write_bytecode = True; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, H + "/lib"]
import sounds11 as B, sound_kit as K
from sounds11 import buf, st, nz
from sound_kit import _t, _rng, filt, noise, modes, fades, put, hz, saw, reverb, chirp, TAU, SR
import soundsvn as VN      # drums, bass and pluck of Episode 14
R = _rng("eput")
def _bell(d, a=1.): return modes([(1180, .30, 1), (1480, .26, .8), (2360, .16, .5), (3550, .10, .3)], d, R) * a
def landline_ring():      # an old desk phone: two bells struck 24 times a second, twice
    y = buf(3.2)
    for s in (0., 1.25):
        for i in range(20): put(y, st(_bell(.35, .8 + .2 * (i % 2))), s + i * .042)
        put(y, st(modes([(190, .05, 1), (420, .04, .6)], .2, R) * .8), s)
    return reverb(y, .10, .6)
def robot_ding():      # the phone goes to speaker: a click and two cheerful digital notes
    y = buf(.9); put(y, st(nz(.02, .004, ("bp", 3000, .8)) * 1.2), 0)
    for s, m in ((.03, 79), (.14, 86)): t = _t(.4); f = hz(m); put(y, st(fades((np.sin(TAU * f * t) + .25 * np.sign(np.sin(TAU * f * t))) * np.exp(-t * 9), .003, .03)), s)
    return reverb(y, .08, .4)
def donkey_bray():      # hee (breathed in, high) - haw (out, low and rough), twice, then a snort
    y = buf(2.7)
    for s, d, f0, f1, a, v in ((0, .36, 560, 760, .8, 1500), (.38, .52, 330, 215, 1., 850), (.98, .32, 580, 790, .8, 1500), (1.32, .74, 320, 185, 1., 780)):
        t = _t(d); f = f0 + (f1 - f0) * (t / d) ** .8; f = f * (1 + .035 * np.sin(TAU * 31 * t)); x = saw(f) * (1 + .45 * np.sin(TAU * 47 * t)) + noise(R, len(t)) * (.7 if f0 > 500 else .3)
        x = np.tanh((filt(x, ("bp", v, 1.3)) * 1.3 + .6 * filt(x, ("bp", v * 1.9, 2.)) + .3 * filt(x, ("bp", 380, 1.))) * 1.8); put(y, st(fades(x, .03, .09) * a), s)
    t = _t(.28); put(y, st(fades(filt(noise(R, len(t)), ("bp", 700, .7)) * (.6 + .4 * np.sign(np.sin(TAU * 26 * t))), .02, .12) * .8), 2.15); return reverb(y, .10, .5)
def deadline_tick():      # a wall clock, very close, over a held low note
    y = buf(8.); t = _t(7.8); put(y, st(fades((np.sin(TAU * hz(33) * t) + .4 * np.sin(TAU * hz(45) * t)) * (.55 + .45 * t / 7.8), .1, .3) * .35), 0)
    for i in range(24): put(y, st(modes([((2300, 1750)[i % 2], .012, 1), ((3900, 3100)[i % 2], .008, .6), (420, .03, .7)], .12, R) * (1 if i % 2 == 0 else .75)), i * .32)
    return reverb(y, .12, .6)
def court_drop():      # falling air, then a deep hit: "wait, he knows the law"
    y = buf(2.2); d = .55; t = _t(d); put(y, st(fades(filt(noise(R, len(t)), ("bp", 1800, .6)) * (t / d) ** 2, .02, .01) * .9), 0)
    t = _t(1.4); put(y, st(np.sin(TAU * np.cumsum(38 + 70 * np.exp(-t / .07)) / SR) * np.exp(-t * 3) * 1.6), d); put(y, st(nz(.12, .02, ("lp", 900)) * 2), d); return reverb(y, .18, 1.)
def court_beat(): return VN.beat(126, 6, [33, 0, 0, 33, 0, 0, 33, 0, 29, 0, 0, 29, 0, 31, 32, 0], [57, 0, 64, 0, 60, 0, 64, 69, 57, 0, 65, 0, 60, 68, 64, 0], False)
def paper_flip(): y = buf(.6); [put(y, st(nz(d, d / 3, ("bp", f, .7)) * a), s) for s, d, f, a in ((0, .10, 2600, .8), (.07, .14, 4200, 1.), (.17, .05, 1500, .9))]; return y
def gavel():      # hard wood on wood, a big room answers
    y = buf(1.6)
    for s, a in ((0, 1.), (.17, .45)): put(y, st(modes([(310, .07, 1), (690, .05, .9), (1320, .03, .7), (2650, .015, .5)], .5, R) * 2 * a), s); put(y, st(nz(.02, .004, ("hp", 2200)) * 1.5 * a), s); put(y, VN.kick(.9 * a), s)
    return reverb(y, .28, 1.2)
def gulp():      # throat: a low bubble that bends down, then up
    y = buf(.6); put(y, st(nz(.02, .006, ("lp", 1200)) * .8), 0)
    for s, d, a, b in ((.02, .15, 330, 120), (.19, .11, 140, 420)): t = _t(d); put(y, st(fades(chirp(a + (b - a) * (t / d) ** .7), .012, .03)), s)
    return y
def phone_click(): y = buf(.7); [put(y, st(modes([(240, .04, 1), (870, .025, .8), (2100, .012, .6)], .2, R) * a), s) for s, a in ((0, 1.), (.055, .6))]; put(y, st(_bell(.5, .10)), .01); return reverb(y, .08, .4)
def napkin_thwap(): y = buf(.6); put(y, st(nz(.10, .016, ("bp", 1100, .5)) * 2.4), 0); put(y, st(nz(.05, .008, ("hp", 2600)) * .8), 0); put(y, VN.kick(.8), 0); put(y, st(nz(.14, .04, ("bp", 3600, .8)) * .5), .06); return reverb(y, .06, .4)
if __name__ == "__main__":
    for n in "landline_ring robot_ding donkey_bray deadline_tick court_drop court_beat paper_flip gavel gulp phone_click napkin_thwap".split(): y = globals()[n](); y = y / max(1e-6, np.abs(y).max()); y = np.tanh(y * 4) if n in ("gavel", "phone_click", "napkin_thwap", "paper_flip") else y; y = y / max(1e-6, np.abs(y).max()) * .9; K.save(f"{B.O}/{n}.wav", y); print(n, round(len(y) / SR, 2), round(20 * np.log10(np.sqrt((y ** 2).mean())), 1), "nan" if np.isnan(y).any() else "")
