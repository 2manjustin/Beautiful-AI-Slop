"""own sounds and music of Question One, all synthesised (no licence needed) -> assets/sfx_own/NAME.wav (class_awe and paper_snatch come from soundspg.py)"""
import os, sys, numpy as np
sys.dont_write_bytecode = True; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, H + "/lib"]
import sounds11 as B, sound_kit as K
from sounds11 import buf, st, nz
from sound_kit import _t, _rng, filt, noise, modes, fades, put, hz, saw, reverb, chirp, TAU, SR
import soundsvn as VN      # drums, bass and pluck of Episode 14
R = _rng("epqo")
def gasp_one(): d = .55; t = _t(d); x = noise(R, len(t)); y = buf(.9); put(y, st(fades((filt(x, ("bp", 1300, .9)) + .8 * filt(x, ("bp", 2500, 1.2))) * (t / d) ** 1.4, .02, .04)), 0); return reverb(y, .15, .6)
def page_flip():
    y = buf(.7)
    for s, d, f, a in ((0, .20, 2300, .7), (.16, .14, 4200, 1.), (.29, .06, 1300, 1.1)): t = _t(d); put(y, st(fades(filt(noise(R, len(t)), ("bp", f, .7)) * np.sin(np.pi * t / d) ** .8, .004, .02) * a), s)
    return y
def horror_drone():      # low strings a half tone apart and a thin beating whistle
    t = _t(5.); y = buf(5.6); z = sum(saw(np.full(len(t), hz(m) * k)) for m in (33, 34, 40) for k in (.997, 1.003)) / 6; z = filt(z, ("lp", 520)) * (.7 + .3 * np.sin(TAU * 3.1 * t)); w = (np.sin(TAU * 1244 * t) + np.sin(TAU * 1251 * t)) * .06 * np.minimum(1, t / 1.5); put(y, st(fades(z + w, .15, .5)), 0); return reverb(y, .35, 2.)
def _scratch(y, s0, s1, a, lo=2600, hi=5200, p=None):
    s = s0
    while s < s1: d = R.uniform(.035, .075); t = _t(d); x = fades(filt(noise(R, len(t)), ("bp", R.uniform(lo, hi), 1.4)) * np.sin(np.pi * t / d), .003, .006) * a * R.uniform(.5, 1.); q = .5 if p is None else p; put(y, np.stack([x * (1 - q), x * q], 1) * 1.4, s); s += d + R.uniform(.004, .05)
def pencils_30(): y = buf(3.2); [_scratch(y, R.uniform(0, .1), 3.0, R.uniform(.3, 1.), p=R.uniform(.05, .95)) for _ in range(22)]; return reverb(y, .15, .6)
def pencil_fast(): y = buf(3.4); _scratch(y, 0, 3.2, 1., 2000, 4200); [put(y, st(modes([(1900, .006, 1), (900, .010, .8)], .05, R) * .8), i * .19) for i in range(17)]; return y
def blink_pop(): y = buf(.4); [put(y, st(fades(chirp(f + g * t / .07) * np.exp(-t * 30), .002, .01)), s) for t in (_t(.07),) for s, f, g in ((0, 700, -350), (.11, 420, 500))]; return y
def tense_tick():      # a light clock beat with one plucked, climbing line
    q = 60 / 132 / 2; y = buf(24 * q + .5)
    for i in range(24): put(y, st(modes([((2600, 2000)[i % 2], .008, 1), (5200, .004, .5)], .06, R) * .8), i * q); i % 4 == 0 and put(y, VN.bass(38, q * 1.6, .7), i * q); m = (62, 0, 65, 0, 64, 0, 67, 0, 65, 0, 69, 0)[i % 12]; m and put(y, VN.pluck(m, .25, .5), i * q)
    return reverb(y, .12, .6)
def cash_rustle(): y = buf(.8); [put(y, st(fades(filt(noise(R, len(t)), ("bp", R.uniform(3000, 6000), .9)), .004, .02) * R.uniform(.4, 1.)), s) for s in np.cumsum(R.uniform(.03, .09, 9)) for t in (_t(R.uniform(.03, .07)),)]; return y
def bluff_beat(): return VN.beat(150, 6, [36, 0, 36, 0, 0, 36, 0, 39, 41, 0, 41, 0, 0, 43, 41, 39], [72, 0, 75, 77, 0, 75, 0, 72, 0, 70, 72, 0, 79, 77, 75, 0])
def squint_creak(): d = .6; t = _t(d); y = buf(.8); f = 380 + 320 * (t / d) ** 1.5 + 40 * np.sin(TAU * 23 * t); put(y, st(fades(filt(saw(f), ("bp", 1500, 1.4)) * (.6 + .4 * np.sin(TAU * 31 * t)), .02, .06)), 0); return y
def fist_thump(): y = buf(.6); put(y, VN.kick(1.8), 0); put(y, st(nz(.05, .010, ("bp", 800, .6)) * 2.6), 0); put(y, st(nz(.03, .005, ("hp", 2500)) * .6), 0); return reverb(y, .08, .4)
def projector_on(): y = buf(1.4); [put(y, st(modes([(1500, .012, 1), (3100, .008, .8), (420, .03, 1)], .1, R) * a), s) for s, a in ((0, 1.), (.05, .7))]; t = _t(1.1); put(y, st(fades((np.sin(np.cumsum(TAU * (60 + 60 * np.minimum(1, t / .5)) / SR)) + .5 * filt(noise(R, len(t)), ("bp", 900, .6))) * np.minimum(1, t / .3), .02, .4) * .5), .07); return y
def projector_hum(): t = _t(8.); y = buf(8.2); put(y, st(fades(np.sin(TAU * 120 * t) + .5 * np.sin(TAU * 240 * t) + .7 * filt(noise(R, len(t)), ("bp", 850, .6)) + .15 * np.sin(TAU * 24 * t) * filt(noise(R, len(t)), ("bp", 2600, 1.)), .15, .3)), 0); return y
if __name__ == "__main__":
    for n in "gasp_one page_flip horror_drone pencils_30 pencil_fast blink_pop tense_tick cash_rustle bluff_beat squint_creak fist_thump projector_on projector_hum".split(): y = globals()[n](); y = y / max(1e-6, np.abs(y).max()); y = np.tanh(y * 3) if n in ("fist_thump", "projector_on") else y; y = y / max(1e-6, np.abs(y).max()) * .9; K.save(f"{B.O}/{n}.wav", y); print(n, round(len(y) / SR, 2), round(20 * np.log10(np.sqrt((y ** 2).mean())), 1), "nan" if np.isnan(y).any() else "")
