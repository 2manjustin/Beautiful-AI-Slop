"""own sounds and music of The Voice Note, all synthesised (no licence needed) -> assets/sfx_own/NAME.wav"""
import os, sys, numpy as np
sys.dont_write_bytecode = True; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, H + "/lib"]
import sounds11 as B, sound_kit as K
from sounds11 import buf, st, nz
from sound_kit import _t, _rng, filt, noise, modes, fades, put, hz, saw, reverb, chirp, TAU, SR
from sounds14 import bell
R = _rng("epvn")
def kick(a=1.): t = _t(.22); return st(chirp(48 + 120 * np.exp(-t / .02)) * np.exp(-t / .08) * a)
def clap(a=1.): y = buf(.2); [put(y, st(nz(.08, .014 if i < 2 else .035, ("bp", 1700, .9)) * a), i * .011) for i in range(3)]; return y
def hat(a=.3): return st(nz(.04, .008, ("hp", 7500)) * a)
def bass(m, d, a=1.): t = _t(d); f = hz(m); return st(fades(np.tanh((np.sin(TAU * f * t) + .4 * np.sin(TAU * 2 * f * t)) * 1.6) * np.exp(-t * 3), .004, .03) * a)
def pluck(m, d=.22, a=.4): t = _t(d); return st(fades(filt(saw(np.full(len(t), hz(m))), ("lp", 2600)) * np.exp(-t * 14), .003, .02) * a)
def beat(bpm, bars, line, melody, four=True):
    q = 60 / bpm / 4; y = buf(bars * 16 * q + .4)
    for i in range(bars * 16):
        s = i * q; k = i % 16
        if (k % 4 == 0) if four else k in (0, 6, 8, 11): put(y, kick(1.1), s)
        if k in (4, 12): put(y, clap(.8), s)
        put(y, hat(.34 if i % 4 == 2 else .16), s)
        if line[i % len(line)]: put(y, bass(line[i % len(line)], q * 1.8, .7), s)
        if melody[i % len(melody)]: put(y, pluck(melody[i % len(melody)]), s)
    return reverb(y, .07, .5)
def panic_beat(): return beat(164, 6, [33, 0, 33, 33, 0, 33, 34, 0, 33, 0, 33, 33, 0, 36, 34, 32], [69, 0, 70, 0, 69, 0, 72, 0, 69, 0, 70, 0, 75, 74, 72, 70])
def hype_beat(): return beat(142, 6, [29, 0, 0, 29, 0, 0, 32, 0, 29, 0, 0, 36, 0, 34, 32, 0], [0, 0, 72, 0, 0, 72, 0, 75, 0, 0, 77, 0, 75, 0, 72, 0], False)
def send_whoosh():      # a message leaves: rising air, then a short soft pop
    y = buf(.62); d = .36; t = _t(d); x = noise(R, len(t)); z = sum(filt(x, ("bp", f, 1.4)) * np.exp(-((t / d - c) / .22) ** 2) for f, c in ((700, .2), (1500, .5), (3200, .8), (5200, 1.))); put(y, st(fades(z, .01, .03) * 1.4), 0); u = _t(.16); put(y, st(fades(chirp(420 + 700 * (u / .16)) * np.exp(-u * 16), .003, .02) * 1.1), .34); return reverb(y, .08, .4)
def ping(m, a=1.): t = _t(.30); return st(fades(sum(np.sin(TAU * hz(m + k) * t) * g * np.exp(-t * d) for k, g, d in ((0, 1, 14), (12, .5, 22), (19, .25, 30))), .002, .03) * a)
def ping_rain():      # read receipts come in faster and faster
    y = buf(3.4); s, i, g = 0., 0, .30
    while s < 3.0: put(y, ping(76 + (0, 3, 7, 12)[i % 4] + 2 * (i // 8), R.uniform(.6, 1.)), s); s += g; g = max(.065, g * .86); i += 1
    return reverb(y, .12, .6)
def phone_beep(): t = _t(.20); y = buf(.36); put(y, st(fades(np.sin(TAU * 880 * t) + .3 * np.sin(TAU * 1760 * t), .004, .02)), 0); return y
def slap(a=1.): y = buf(.16); put(y, st(nz(.05, .010, ("bp", R.uniform(1400, 2600), .8)) * 1.6 * a), 0); put(y, st(nz(.09, .022, ("hp", 3600)) * .5 * a), .004); t = _t(.08); put(y, st(chirp(110 + 90 * np.exp(-t / .01)) * np.exp(-t / .02) * .7 * a), 0); return y
def pop_rain():      # pictures slap onto the chat like cards on a table, thumbs tap on glass in between
    y = buf(3.4); s = 0.
    while s < 3.1: put(y, slap(R.uniform(.6, 1.)), s); put(y, st(modes([(1900, .008, 1), (3300, .005, .5)], .04, R) * .35), s + .045); s += R.uniform(.085, .14)
    return y
def tack_thwack(): y = buf(.8); put(y, st(nz(.05, .007, ("bp", 2300, .6)) * 3), 0); put(y, kick(1.7), 0); put(y, st(modes([(620, .05, 1), (1480, .06, .7), (2950, .09, .8), (4700, .06, .5)], .4, R) * 1.3), .004); t = _t(.45); put(y, st(np.sin(TAU * (180 + 14 * np.sin(TAU * 27 * t)) * t) * np.exp(-t * 9) * .5), .02); return reverb(y, .12, .6)
def locker_creak():
    d = .75; y = buf(1.3); s = 0.
    while s < d: put(y, st(modes([(520 + 260 * s / d, .010, 1), (1340 + 500 * s / d, .008, .8), (2500, .006, .5)], .06, R) * R.uniform(.5, 1.)), s); s += R.uniform(.011, .020)
    put(y, st(modes([(210, .09, 1), (540, .10, .8), (1130, .07, .6), (2350, .04, .4)], .4, R) * 1.8), d + .03); return reverb(y, .20, .9)
def sneaker_squeak():
    y = buf(.7)
    for s, d, f in ((0, .20, 2100), (.24, .11, 2600)): t = _t(d); x = np.sin(np.cumsum(TAU * (f + 500 * np.sin(np.pi * t / d) + 45 * np.sin(TAU * 71 * t)) / SR)); put(y, st(fades(np.tanh(x * 2) * .6 + .2 * filt(noise(R, len(t)), ("bp", f, 3.)), .012, .04)), s)
    return reverb(y, .18, .8)
def crowd_laugh():      # nine voices, everyone "ha ha ha" at an own speed
    y = buf(3.6)
    for v in range(9):
        s, p, f0, a = R.uniform(0, .45), R.uniform(.15, .85), R.uniform(150, 360), R.uniform(.5, 1.); per = R.uniform(.165, .215)
        for k in range(int((3.1 - s) / per)):
            if R.uniform() < .12: continue
            d = per * .66; t = _t(d); f = f0 * (1.12 - .05 * (k % 6)); x = saw(f * (1 + .06 * np.exp(-t * 30))) * .8 + noise(R, len(t)) * .35 * np.exp(-t * 26); x = filt(x, ("bp", 850 + 250 * (v % 3), 1.5)) + .55 * filt(x, ("bp", 1350 + 200 * (v % 4), 2.2)) + .2 * filt(x, ("bp", 2800, 2.)); x = fades(x, .014, .05) * a * (.8 + .2 * np.cos(k)); put(y, np.stack([x * (1 - p), x * p], 1), s + k * per)
    return reverb(y, .22, 1.)
def chop_bang():      # forty kids drum with chopsticks, all together
    y = buf(4.); q = .20
    for i in range(18):
        for v in range(8): p = R.uniform(.15, .85); x = modes([(R.uniform(900, 1300), .022, 1), (R.uniform(1900, 2700), .014, .7), (R.uniform(3300, 4500), .009, .4)], .12, R) * R.uniform(.4, .9); put(y, np.stack([x * (1 - p), x * p], 1), i * q + R.uniform(0, .018))
        if i % 2 == 0: put(y, kick(1.), i * q); put(y, st(modes([(165, .06, 1), (330, .05, .6)], .25, R) * 1.4), i * q)
    return reverb(y, .20, .8)
if __name__ == "__main__":
    for n in "send_whoosh ping_rain phone_beep panic_beat pop_rain tack_thwack locker_creak hype_beat sneaker_squeak crowd_laugh chop_bang".split(): y = globals()[n](); y = y / max(1e-6, np.abs(y).max()) * .9; K.save(f"{B.O}/{n}.wav", y); print(n, round(len(y) / SR, 2), round(20 * np.log10(np.sqrt((y ** 2).mean())), 1), "nan" if np.isnan(y).any() else "")
