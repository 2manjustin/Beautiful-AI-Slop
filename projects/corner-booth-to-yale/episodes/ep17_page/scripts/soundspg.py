"""own sounds and music of What Page Are We On?, all synthesised (no licence needed) -> assets/sfx_own/NAME.wav"""
import os, sys, numpy as np
sys.dont_write_bytecode = True; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, H + "/lib"]
import sounds11 as B, sound_kit as K
from sounds11 import buf, st, nz
from sound_kit import _t, _rng, filt, noise, modes, fades, put, hz, saw, reverb, chirp, TAU, SR
import soundsvn as VN      # drums, bass and pluck of Episode 14
R = _rng("eppg")
def slow_clap():      # one person, big hands, a quiet room
    y = buf(5.2)
    for i in range(12): a = R.uniform(.8, 1.); put(y, st(nz(.09, .016, ("bp", 1250 + R.uniform(-120, 120), .7)) * 2.4 * a), i * .40); put(y, st(nz(.05, .006, ("hp", 2600)) * .7 * a), i * .40)
    return reverb(y, .22, .9)
def radar_ping(): t = _t(1.1); f = 1180; y = buf(1.8); put(y, st(fades((np.sin(TAU * f * t) + .35 * np.sin(TAU * f * 2.01 * t)) * np.exp(-t * 4.2), .003, .05)), 0); return reverb(y, .30, 1.4)
def class_clock(): y = buf(6.); [put(y, st(modes([((1900, 1500)[i % 2], .010, 1), ((3300, 2700)[i % 2], .007, .6), (520, .02, .5)], .1, R)), i * .5) for i in range(12)]; return reverb(y, .25, .9)
def hands_up():      # three sleeves shoot up, one after the other
    y = buf(.9)
    for i in range(3): d = .20; t = _t(d); put(y, st(fades(filt(noise(R, len(t)), ("bp", 1100 + 500 * i, .8)) * np.sin(np.pi * t / d) ** 2, .01, .03)), i * .08)
    return reverb(y, .12, .5)
def spy_bass():      # sneaking: a walking bass, finger snaps, a brushed cymbal
    q = 60 / 124 / 2; y = buf(32 * q + .5)
    for i, m in enumerate([33, 0, 36, 0, 38, 39, 40, 0, 33, 0, 36, 0, 43, 40, 39, 38] * 2):
        if m: put(y, VN.bass(m, q * 1.7, .9), i * q)
        if i % 4 == 2: put(y, st(modes([(2100, .012, 1), (3400, .008, .7)], .1, R) * .7), i * q)
        put(y, VN.hat(.10 if i % 2 else .16), i * q)
        if i % 16 in (7, 15): put(y, VN.pluck(69 + (i % 16 == 15) * 3, .3, .4), i * q)
    return reverb(y, .14, .7)
def pen_scratch():      # fast zig-zags, pressed hard
    y = buf(3.4); s = 0.
    while s < 3.2: d = R.uniform(.045, .075); t = _t(d); put(y, st(fades(filt(noise(R, len(t)), ("bp", R.uniform(2300, 4300), 1.2)) * np.sin(np.pi * t / d) ** .7, .003, .008) * R.uniform(.6, 1.)), s); s += d + R.uniform(.002, .014)
    return y
def heart_fast(): y = buf(4.6); [(put(y, st(modes([(58, .07, 1), (96, .05, .6)], .3, R) * 1.6), i * .40), put(y, st(modes([(70, .06, 1), (118, .04, .5)], .25, R) * 1.1), i * .40 + .14)) for i in range(11)]; return y
def paper_snatch(): y = buf(.6); put(y, st(nz(.05, .012, ("hp", 2400)) * 1.6), 0); d = .24; t = _t(d); put(y, st(fades(filt(noise(R, len(t)), ("bp", 3000, .7)) * (.5 + .5 * np.sin(TAU * 38 * t)) * np.exp(-t * 7), .004, .05) * 1.3), .02); return y
def paper_rustle():
    y = buf(1.8); s = 0.
    while s < 1.5: d = R.uniform(.03, .10); t = _t(d); put(y, st(fades(filt(noise(R, len(t)), ("bp", R.uniform(2200, 5200), .8)), .006, .02) * R.uniform(.2, .8)), s); s += R.uniform(.05, .16)
    return y
def _str(m, d, a=1.):      # five detuned bows
    t = _t(d); f = hz(m); v = 1 + .006 * np.sin(TAU * 5.4 * t) * np.minimum(1, t * 2); x = sum(saw(f * k * v) for k in (.996, .999, 1., 1.002, 1.005)); return st(fades(filt(x, ("lp", 2600)) * a / 5, .16, .28))
def sad_strings():      # the drama of a takeout receipt, D minor
    y = buf(9.4)
    for i, (ch, top) in enumerate((((38, 57, 62, 65), 74), ((34, 58, 62, 65), 77), ((41, 57, 60, 65), 76), ((33, 57, 61, 64), 73))): [put(y, _str(m, 2.4, .7 if m > 50 else 1.), i * 2.2) for m in ch]; put(y, _str(top, 1.25, .9), i * 2.2); put(y, _str(top - 2 + (i == 1) * 1, 1.2, .8), i * 2.2 + 1.1)
    return reverb(y, .30, 1.8)
def marker_write():      # felt tip: three squeaky strokes, then two short ones for the plus
    y = buf(1.1)
    for s, d, f in ((.0, .18, 1500), (.19, .16, 1900), (.44, .10, 2100), (.64, .11, 1700), (.82, .10, 2000)): t = _t(d); put(y, st(fades(.45 * np.sin(np.cumsum(TAU * (f + 260 * t / d + 30 * np.sin(TAU * 60 * t)) / SR)) + filt(noise(R, len(t)), ("bp", f * 1.6, 1.)) * .9, .01, .02)), s)
    return y
def class_awe():      # a class says "ooh", softly, twelve voices
    y = buf(2.6)
    for v in range(12): d = R.uniform(1.5, 2.1); t = _t(d); f = R.uniform(140, 340) * (1 + .10 * np.sin(np.pi * t / d)) * (1 + .008 * np.sin(TAU * 5 * t)); x = filt(saw(f), ("bp", 420, 1.6)) + .5 * filt(saw(f), ("bp", 800, 2.)) + .12 * filt(noise(R, len(t)), ("bp", 1500, .7)); p = R.uniform(.1, .9); x = fades(x, .25, .5) * .5; put(y, np.stack([x * (1 - p), x * p], 1), R.uniform(0, .25))
    return reverb(y, .30, 1.2)
def phone_buzz():      # hard on a wooden desk: bzz-bzz
    y = buf(1.5)
    for s in (0, .36, .84): d = .28; t = _t(d); x = np.sign(np.sin(TAU * 158 * t)) * .5 + saw(np.full(len(t), 158.)) * .5; put(y, st(fades((filt(x, ("bp", 640, .8)) + .8 * filt(x, ("lp", 330)) + .3 * filt(noise(R, len(t)), ("bp", 2400, 1.)) * (np.sin(TAU * 158 * t) > 0)), .008, .03)), s)
    return y
def door_bang(): y = buf(1.7); put(y, VN.kick(2.2), 0); put(y, st(nz(.10, .02, ("lp", 1500)) * 3), 0); put(y, st(modes([(120, .12, 1), (245, .10, .8), (520, .06, .6), (1300, .03, .5)], .6, R) * 2.4), 0); put(y, st(modes([(2300, .05, .6), (3700, .04, .4)], .3, R) * .6), .03); put(y, VN.kick(.7), .16); return reverb(y, .28, 1.2)
if __name__ == "__main__":
    for n in "slow_clap radar_ping class_clock hands_up spy_bass pen_scratch heart_fast paper_snatch paper_rustle sad_strings marker_write class_awe phone_buzz door_bang".split(): y = globals()[n](); y = y / max(1e-6, np.abs(y).max()); y = np.tanh(y * 3.5) if n in ("slow_clap", "door_bang", "paper_snatch", "class_clock") else y; y = y / max(1e-6, np.abs(y).max()) * .9; K.save(f"{B.O}/{n}.wav", y); print(n, round(len(y) / SR, 2), round(20 * np.log10(np.sqrt((y ** 2).mean())), 1), "nan" if np.isnan(y).any() else "")
