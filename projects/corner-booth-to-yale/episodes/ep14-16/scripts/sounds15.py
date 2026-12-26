"""own sounds and music of Episode 15, all synthesised (no licence needed) -> assets/sfx_own/NAME.wav"""
import os, sys, numpy as np
sys.dont_write_bytecode = True; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, H + "/lib"]
import sounds11 as B, sound_kit as K
from sounds11 import buf, st, nz
from sound_kit import _t, _rng, filt, noise, modes, fades, put, hz, saw, reverb, chirp, TAU, SR
R = _rng("ep15")
def can_crack():      # tab snaps, then the fizz rushes out
    y = buf(1.3); put(y, st(modes([(1450, .03, 1), (2900, .02, .9), (5200, .012, .8)], .2, R) * 1.6), 0); put(y, st(nz(.04, .006, ("hp", 2500)) * 2.2), .0); put(y, st(nz(.05, .012, ("bp", 1900, .8)) * 1.6), .075)
    t = _t(1.1); put(y, st(filt(noise(R, len(t)), ("hp", 3800)) * np.minimum(1, t / .015) * (np.exp(-t / .12) * 1.1 + np.exp(-t / .5) * .22)), .08); return y
def electric_buzz():
    d = 3.; t = _t(d); x = np.sign(np.sin(TAU * 60 * t)) * .4 + saw(np.full(len(t), 120.4)) * .5; x = filt(x, ("bp", 1700, .5)) * (.8 + .5 * np.abs(K.slow(R, len(t), .05))); y = st(x); s = 0.
    while s < d - .1: put(y, st(nz(.03, R.uniform(.002, .008), ("hp", 3000)) * R.uniform(.5, 1.8)), s); s += R.exponential(.05) + .01
    return y * np.minimum(1, (d - t) / .1)[:, None]
def phase_zap():      # falls through the floor of the sound and comes back
    t = _t(.7); f = 2400 * np.exp(-t / .13) + 140; x = np.sin(np.cumsum(TAU * f / SR) + 2.5 * np.sin(TAU * 47 * t)) * np.exp(-t / .22); y = buf(.9); put(y, st(fades(x, .002, .1)), 0); put(y, st(fades(filt(noise(R, len(t)), ("bp", 5200, .8)) * np.exp(-t / .10), .002, .1)), 0); return reverb(y, .18, .7)
def key_beep():
    y = buf(.13); t = _t(.09); put(y, st(fades(np.sin(TAU * 1480 * t) + .3 * np.sin(TAU * 2960 * t), .002, .02)), 0); return y
def siren_pulse():
    d = 4.2; t = _t(d); f = 620 + 240 * np.sin(TAU * 1.1 * t); x = filt(saw(f) * .5 + saw(f * 1.006) * .5, ("bp", 1100, .7)) * (.55 + .45 * np.sign(np.sin(TAU * 4.4 * t))); return reverb(st(fades(x, .03, .3)), .15, .8)
def buildup():      # rises and gets denser, no resolution
    d = 3.2; t = _t(d); u = t / d; x = filt(saw(110 * 2 ** (u * 2)) * .4 + saw(111 * 2 ** (u * 2)) * .4, ("lp", 3000)) * u; y = st(x + filt(noise(R, len(t)), ("hp", 2200)) * u ** 2 * .5); s = 0.
    while s < d - .05: put(y, st(nz(.06, .02, ("bp", 1500 + 1500 * s / d, .8)) * (.5 + s / d)), s); s += .24 * (1 - .75 * s / d)
    return y
def phonk():      # 130 bpm, dark cowbell line, hard drums, distorted bass: written for this episode
    q = 60 / 130 / 4; bars = 8; n = bars * 16; y = buf(n * q + .6); L = [57, 57, 60, 57, 64, 62, 60, 57, 57, 57, 60, 57, 55, 57, 53, 55]; on = [1, 0, 0, 1, 0, 0, 1, 0, 1, 0, 1, 0, 0, 1, 1, 0]
    def cow(m, a): t = _t(.32); f = hz(m + 12); return st(fades(filt(np.sign(np.sin(TAU * f * t)) + np.sign(np.sin(TAU * f * 1.48 * t)), ("bp", f * 1.7, .9)) * np.exp(-t / .085) * a, .001, .04))
    tk = _t(.34); kick = st(np.tanh(chirp(44 + 150 * np.exp(-tk / .03)) * np.exp(-tk / .13) * 3)); clap = nz(.2, .05, ("bp", 1700, .7)) * 2.
    for i in range(n):
        s = i * q; b = i % 16
        if on[b]: put(y, cow(L[(i // 2 + 8 * (i // 32)) % 16], .55), s)
        if b in (0, 3, 6, 10): put(y, kick * .95, s)
        if b in (4, 12): put(y, st(clap), s)
        put(y, st(nz(.05, .012 if b % 4 != 2 else .03, ("hp", 7000)) * (.45 if b % 2 == 0 else .25)), s)
        if b in (0, 6, 10): t = _t(q * 4); m = (33, 33, 29, 31)[(i // 16) % 4]; put(y, st(fades(np.tanh(3.5 * np.sin(TAU * hz(m) * t)) * .5, .004, .05)), s)
    return np.tanh(y * .9)
if __name__ == "__main__":
    for n in "can_crack electric_buzz phase_zap key_beep siren_pulse buildup phonk".split(): y = globals()[n](); y = y / max(1e-6, np.abs(y).max()) * .9; K.save(f"{B.O}/{n}.wav", y); print(n, round(len(y) / SR, 2), round(20 * np.log10(np.sqrt((y ** 2).mean())), 1))
